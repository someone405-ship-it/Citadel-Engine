# SPDX-License-Identifier: GPL-3.0-or-later
"""Citadel Engine direct browser connection (no extension) via CDP."""
from __future__ import annotations

import json
import os
import socket
import subprocess
import time
from pathlib import Path
from typing import Any

DEFAULT_PORTS = (9222, 9229, 9333)
_STATE: dict[str, Any] = {"port": None, "pid": None, "last_url": None}

def _port_open(port: int, host: str = "127.0.0.1") -> bool:
    try:
        with socket.create_connection((host, port), timeout=0.4):
            return True
    except OSError:
        return False

def find_debug_port() -> int | None:
    for p in DEFAULT_PORTS:
        if _port_open(p):
            return p
    return None

def status() -> dict[str, Any]:
    port = find_debug_port()
    return {
        "ok": True,
        "mode": "direct_cdp",
        "extension_required": False,
        "debug_port": port,
        "connected": port is not None,
        "last_url": _STATE.get("last_url"),
        "product": "Citadel Engine",
        "message": "Attach Chrome/Edge with --remote-debugging-port=9222 or use open_url to launch." if port is None else f"CDP listening on {port}",
    }

def ensure_debug_browser(preferred_port: int = 9222) -> dict[str, Any]:
    existing = find_debug_port()
    if existing is not None:
        _STATE["port"] = existing
        return {"ok": True, "port": existing, "launched": False}
    # Try launch Chromium/Chrome/Edge with remote debugging
    candidates = []
    if os.name == "nt":
        pf = os.environ.get("ProgramFiles", r"C:\\Program Files")
        pf86 = os.environ.get("ProgramFiles(x86)", r"C:\\Program Files (x86)")
        local = os.environ.get("LOCALAPPDATA", "")
        candidates = [
            Path(pf) / "Google/Chrome/Application/chrome.exe",
            Path(pf86) / "Google/Chrome/Application/chrome.exe",
            Path(local) / "Google/Chrome/Application/chrome.exe",
            Path(pf) / "Microsoft/Edge/Application/msedge.exe",
            Path(pf86) / "Microsoft/Edge/Application/msedge.exe",
        ]
    else:
        candidates = [Path(p) for p in ("/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser", "/usr/bin/microsoft-edge")]
    exe = next((c for c in candidates if c.is_file()), None)
    if not exe:
        return {"ok": False, "error": "No Chrome/Edge found to launch with CDP"}
    user_data = Path.home() / ".citadel_engine" / "chrome_debug"
    user_data.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(exe),
        f"--remote-debugging-port={preferred_port}",
        f"--user-data-dir={user_data}",
        "--no-first-run",
        "--no-default-browser-check",
        "about:blank",
    ]
    try:
        proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(20):
            time.sleep(0.25)
            if _port_open(preferred_port):
                _STATE["port"] = preferred_port
                _STATE["pid"] = proc.pid
                return {"ok": True, "port": preferred_port, "launched": True, "pid": proc.pid}
        return {"ok": False, "error": "Browser started but CDP port not ready"}
    except Exception as e:
        return {"ok": False, "error": str(e)}

def open_url(url: str) -> dict[str, Any]:
    ensure = ensure_debug_browser()
    _STATE["last_url"] = url
    if not ensure.get("ok"):
        # Fallback: open with default browser
        try:
            import webbrowser
            webbrowser.open(url)
            return {"ok": True, "mode": "webbrowser", "url": url, "note": "CDP launch failed; used system browser"}
        except Exception as e:
            return {"ok": False, "error": str(e), "ensure": ensure}
    # Prefer CDP New tab via HTTP
    port = ensure.get("port") or find_debug_port()
    if port:
        try:
            import urllib.request
            req = urllib.request.Request(
                f"http://127.0.0.1:{port}/json/new?{url}",
                method="PUT",
            )
            with urllib.request.urlopen(req, timeout=3) as resp:
                data = json.loads(resp.read().decode("utf-8", errors="replace") or "{}")
            return {"ok": True, "mode": "cdp", "port": port, "url": url, "target": data}
        except Exception as e:
            try:
                import webbrowser
                webbrowser.open(url)
                return {"ok": True, "mode": "webbrowser_fallback", "url": url, "cdp_error": str(e)}
            except Exception as e2:
                return {"ok": False, "error": str(e2), "cdp_error": str(e)}
    return {"ok": False, "error": "No CDP port"}

def launch_agents() -> dict[str, Any]:
    return {"ok": True, "agents": [], "message": "Agent launch hooks ready in Citadel Engine"}

def build_agent_prompt(task: str = "") -> str:
    return f"Citadel Engine agent task: {task or 'inspect and assist'}"

if __name__ == "__main__":
    print(json.dumps(status(), indent=2))
