# SPDX-License-Identifier: GPL-3.0-or-later
"""Citadel Engine desktop app — local HTTP shell + pywebview + MCP bridge."""
from __future__ import annotations

import json
import mimetypes
import os
import sys
import threading
import time
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

APP_VERSION = "1.0.0"
APP_NAME = "Citadel Engine"
HOST = "127.0.0.1"
PORT = int(os.environ.get("CITADEL_PORT", "8765"))

def _root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    return Path(__file__).resolve().parent

def _ui_dir() -> Path:
    p = _root() / "app_ui"
    if p.is_dir():
        return p
    return Path(__file__).resolve().parent / "app_ui"

def _read_version() -> str:
    try:
        return (_root() / "VERSION").read_text(encoding="utf-8").strip() or APP_VERSION
    except Exception:
        return APP_VERSION

def _safe_import(name: str):
    try:
        return __import__(name)
    except Exception as e:
        print(f"[citadel] optional import {name}: {e}")
        return None

direct_browser = _safe_import("direct_browser")
bridge = _safe_import("bridge")
studio_access = _safe_import("studio_access")
citadel_kit = _safe_import("citadel_kit")
figma_bridge = _safe_import("figma_bridge")
advanced_integrations = _safe_import("advanced_integrations")

class CitadelHandler(BaseHTTPRequestHandler):
    server_version = f"CitadelEngine/{APP_VERSION}"

    def log_message(self, fmt: str, *args) -> None:
        sys.stderr.write("[%s] %s\n" % (self.log_date_time_string(), fmt % args))

    def _cors(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _json(self, code: int, payload: Any) -> None:
        body = json.dumps(payload, ensure_ascii=False, default=str).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self._cors()
        self.end_headers()
        self.wfile.write(body)

    def _file(self, path: Path) -> None:
        if not path.is_file():
            self.send_error(404, "Not found")
            return
        data = path.read_bytes()
        ctype, _ = mimetypes.guess_type(str(path))
        self.send_response(200)
        self.send_header("Content-Type", ctype or "application/octet-stream")
        self.send_header("Content-Length", str(len(data)))
        self._cors()
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path.rstrip("/") or "/"
        try:
            if path in ("/", "/index.html"):
                ui = _ui_dir() / "index.html"
                if ui.is_file():
                    return self._file(ui)
                self._json(200, {"app": APP_NAME, "version": _read_version(), "ok": True})
                return
            if path.startswith("/app_ui/") or path.startswith("/static/"):
                rel = path.split("/", 2)[-1]
                return self._file(_ui_dir() / rel)
            if path == "/api/health":
                db = {}
                if direct_browser and hasattr(direct_browser, "status"):
                    try:
                        db = direct_browser.status()
                    except Exception as e:
                        db = {"error": str(e)}
                self._json(200, {
                    "ok": True,
                    "app": APP_NAME,
                    "version": _read_version(),
                    "direct_browser": db,
                    "modules": {
                        "bridge": bridge is not None,
                        "studio_access": studio_access is not None,
                        "citadel_kit": citadel_kit is not None,
                        "figma_bridge": figma_bridge is not None,
                    },
                })
                return
            if path == "/api/status":
                payload = {"app": APP_NAME, "version": _read_version(), "ok": True}
                if studio_access and hasattr(studio_access, "capability_report"):
                    try:
                        payload["studio"] = studio_access.capability_report()
                    except Exception as e:
                        payload["studio_error"] = str(e)
                if figma_bridge and hasattr(figma_bridge, "status"):
                    try:
                        payload["figma"] = figma_bridge.status()
                    except Exception as e:
                        payload["figma_error"] = str(e)
                self._json(200, payload)
                return
            if path == "/api/kit":
                if citadel_kit and hasattr(citadel_kit, "toolkit_data"):
                    self._json(200, citadel_kit.toolkit_data())
                else:
                    self._json(200, {"ok": True, "kit": "unavailable"})
                return
            candidate = _ui_dir() / path.lstrip("/")
            if candidate.is_file():
                return self._file(candidate)
            self._json(404, {"error": "not found", "path": path})
        except Exception as e:
            self._json(500, {"error": str(e), "trace": traceback.format_exc()})

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path.rstrip("/") or "/"
        length = int(self.headers.get("Content-Length", 0) or 0)
        raw = self.rfile.read(length) if length else b"{}"
        try:
            body = json.loads(raw.decode("utf-8") or "{}")
        except Exception:
            body = {}
        try:
            if path == "/api/direct_browser/open":
                url = body.get("url") or body.get("target") or "https://www.roblox.com/home"
                if direct_browser and hasattr(direct_browser, "open_url"):
                    result = direct_browser.open_url(url)
                    self._json(200, result if isinstance(result, dict) else {"ok": True, "result": result})
                else:
                    self._json(200, {"ok": False, "error": "direct_browser unavailable"})
                return
            if path == "/api/direct_browser/status":
                if direct_browser and hasattr(direct_browser, "status"):
                    self._json(200, direct_browser.status())
                else:
                    self._json(200, {"ok": False})
                return
            if path == "/api/bridge/status":
                if bridge and hasattr(bridge, "status"):
                    self._json(200, bridge.status())
                else:
                    self._json(200, {"ok": True, "bridge": "shim", "message": "MCP bridge module present" if bridge else "not loaded"})
                return
            self._json(404, {"error": "unknown endpoint", "path": path})
        except Exception as e:
            self._json(500, {"error": str(e), "trace": traceback.format_exc()})

def run_server() -> ThreadingHTTPServer:
    server = ThreadingHTTPServer((HOST, PORT), CitadelHandler)
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    print(f"[citadel] {APP_NAME} v{_read_version()} listening on http://{HOST}:{PORT}")
    return server

def main() -> None:
    os.chdir(_root())
    server = run_server()
    try:
        import webview  # type: ignore
        url = f"http://{HOST}:{PORT}/"
        webview.create_window(APP_NAME, url, width=1280, height=800, background_color="#0d0d0f")
        webview.start(debug=False)
    except Exception as e:
        print(f"[citadel] pywebview unavailable ({e}); server running — open http://{HOST}:{PORT}/")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            pass
    finally:
        try:
            server.shutdown()
        except Exception:
            pass

if __name__ == "__main__":
    main()
