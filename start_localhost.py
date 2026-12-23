# SPDX-License-Identifier: GPL-3.0-or-later
"""Start Citadel Engine on localhost and open the system browser (no WebView2 window)."""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.request
import webbrowser
from urllib.parse import urlparse


INJECT_SNIPPET = (
    b'\n<link rel="stylesheet" href="/citadel-engine-theme.css" />\n'
    b'<script src="/citadel-branding.js" defer></script>\n'
    b'<script src="/agent-mode-bar.js" defer></script>\n'
    b'<script src="/voicestudio-panel.js" defer></script>\n'
)


def _json_response(handler, payload: dict, status: int = 200) -> None:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    handler.wfile.write(body)


def _read_json_body(handler) -> dict:
    try:
        length = int(handler.headers.get("Content-Length") or 0)
    except Exception:
        length = 0
    if length <= 0:
        return {}
    raw = handler.rfile.read(min(length, 1_000_000))
    try:
        data = json.loads(raw.decode("utf-8", errors="replace") or "{}")
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _patch_voicestudio_api(citadel_app) -> None:
    handler_cls = None
    for name in dir(citadel_app):
        obj = getattr(citadel_app, name)
        if isinstance(obj, type) and name.endswith("Handler"):
            handler_cls = obj
            break
    if handler_cls is None:
        return

    try:
        import voice_studio_bridge as vs
    except Exception:
        vs = None  # type: ignore

    orig_get = getattr(handler_cls, "do_GET", None)
    orig_post = getattr(handler_cls, "do_POST", None)

    def do_GET(self):  # type: ignore[no-untyped-def]
        path = urlparse(getattr(self, "path", "") or "").path
        if path == "/api/voicestudio/status":
            if vs is None:
                return _json_response(self, {"ok": False, "error": "voice_studio_bridge missing"}, 500)
            return _json_response(self, vs.status())
        if path in ("/", "/index.html", "/app", "/ui") and orig_get:
            buf: list[bytes] = []
            real_wfile = self.wfile

            class _Buf:
                def write(self, data):
                    buf.append(data if isinstance(data, bytes) else bytes(data))

                def flush(self):
                    return None

            self.wfile = _Buf()  # type: ignore[assignment]
            try:
                orig_get(self)
            finally:
                self.wfile = real_wfile  # type: ignore[assignment]
            body = b"".join(buf)
            if b"</body>" in body and b"voicestudio-panel.js" not in body:
                body = body.replace(b"</body>", INJECT_SNIPPET + b"</body>", 1)
            elif b"</body>" in body and b"agent-mode-bar.js" not in body:
                body = body.replace(b"</body>", INJECT_SNIPPET + b"</body>", 1)
            try:
                real_wfile.write(body)
            except Exception:
                pass
            return
        if orig_get:
            return orig_get(self)
        self.send_error(404)

    def do_POST(self):  # type: ignore[no-untyped-def]
        path = urlparse(getattr(self, "path", "") or "").path
        if path.startswith("/api/voicestudio/"):
            if vs is None:
                return _json_response(self, {"ok": False, "error": "voice_studio_bridge missing"}, 500)
            body = _read_json_body(self)
            try:
                if path == "/api/voicestudio/launch":
                    return _json_response(self, vs.launch_app())
                if path == "/api/voicestudio/speech":
                    return _json_response(
                        self,
                        vs.generate_speech(
                            body.get("text") or "",
                            voice=body.get("voice") or "alloy",
                            format=body.get("format") or "mp3",
                            filename=body.get("filename"),
                        ),
                    )
                if path == "/api/voicestudio/sfx":
                    return _json_response(
                        self,
                        vs.generate_sfx(
                            body.get("description") or body.get("text") or "",
                            intensity=body.get("intensity") or "medium",
                            filename=body.get("filename"),
                        ),
                    )
            except Exception as exc:
                return _json_response(self, {"ok": False, "error": str(exc)}, 500)
            return _json_response(self, {"ok": False, "error": "Unknown voicestudio route"}, 404)
        if orig_post:
            return orig_post(self)
        self.send_error(404)

    handler_cls.do_GET = do_GET  # type: ignore[method-assign]
    handler_cls.do_POST = do_POST  # type: ignore[method-assign]


def main() -> int:
    root = os.path.dirname(os.path.abspath(__file__))
    os.chdir(root)
    if root not in sys.path:
        sys.path.insert(0, root)

    if "--no-window" not in sys.argv:
        sys.argv.append("--no-window")
    os.environ.setdefault("CITADEL_UI_MODE", "browser")

    port = int(os.environ.get("ZS_APP_PORT") or os.environ.get("CITADEL_APP_PORT") or "17614")
    url = f"http://127.0.0.1:{port}"

    import app as citadel_app  # noqa: WPS433

    _patch_voicestudio_api(citadel_app)

    if citadel_app._existing_instance_alive(port):
        webbrowser.open(url)
        return 0

    def _open_when_ready() -> None:
        for _ in range(80):
            time.sleep(0.25)
            try:
                with urllib.request.urlopen(url + "/", timeout=1.0) as resp:
                    if 200 <= getattr(resp, "status", 200) < 500:
                        webbrowser.open(url)
                        return
            except Exception:
                continue

    import threading

    threading.Thread(target=_open_when_ready, name="CitadelBrowserOpen", daemon=True).start()
    citadel_app.main()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
