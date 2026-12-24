# SPDX-License-Identifier: GPL-3.0-or-later
"""Citadel Engine runtime hardening for ``app.py``.

Importing this module installs the media/streaming and liveness behaviour that
the desktop app needs, without touching the large ``app.py`` body. It is loaded
by ``launch_desktop.py`` before the HTTP server starts, so every change below is
in effect for the real desktop application.

What this fixes
---------------
1. Byte-range streaming. ``app.AppHandler._serve_file`` used to read the whole
   file into memory and never advertised ``Accept-Ranges``. Chromium requires
   HTTP 206 partial content to seek or progressively play ``<video>``, so the
   help video could not work at all.
2. Media routing. ``/media/*`` had no route, and a real asset such as
   ``runtime.js`` returned 404 simply because it was not in an explicit map.
3. UI liveness. Browser app-mode windows can hand the window to an
   already-running browser process and exit immediately, so the launcher cannot
   tell "window still open" from "browser process gone". The UI now pings
   ``/api/ui/heartbeat`` and the launcher reads it.
4. Runtime wiring. ``index.html`` is not rewritten here; the runtime script and
   the help-video dialog are injected when the page is served.
"""
from __future__ import annotations

import mimetypes
import os
import threading
import time
from urllib.parse import urlparse

MEDIA_PREFIX = "/media/"
MEDIA_EXTENSIONS = (".mp4", ".webm", ".ogv", ".mov", ".m4v")
STREAM_THRESHOLD = 512 * 1024
CHUNK_SIZE = 64 * 1024
HEARTBEAT_TIMEOUT = 15.0

RUNTIME_SNIPPET = (
    '<dialog id="citadel-help-video" aria-label="Citadel Engine help video">'
    '<div class="chv-body"><video controls preload="metadata" playsinline></video>'
    '<p id="citadel-help-video-error" role="alert" style="display:none"></p></div>'
    '<menu class="chv-menu"><button type="button" id="btn-close-help-video">Close</button></menu>'
    "</dialog>"
    '<script src="/runtime.js"></script>'
)

_last_seen = 0.0
_seen_lock = threading.Lock()


def note_ui_alive() -> None:
    """Record that the desktop UI page is still open and running."""
    global _last_seen
    with _seen_lock:
        _last_seen = time.time()


def ui_client_alive() -> bool:
    """True while the UI heartbeat is fresh; False once the window is closed."""
    with _seen_lock:
        last = _last_seen
    if not last:
        return False
    return (time.time() - last) < HEARTBEAT_TIMEOUT


def _content_type_for(path: str) -> str:
    ctype, _ = mimetypes.guess_type(path)
    if path.endswith(".js"):
        return "application/javascript; charset=utf-8"
    if path.endswith(".css"):
        return "text/css; charset=utf-8"
    if path.endswith(".html"):
        return "text/html; charset=utf-8"
    if path.endswith(".wasm"):
        return "application/wasm"
    return ctype or "application/octet-stream"


def parse_range_header(raw, size):
    """Parse one ``bytes`` range against a known file size.

    Returns ``(start, end)`` inclusive, ``None`` to ignore the header, or ``-1``
    when unsatisfiable (HTTP 416). Multipart ranges are out of scope for video
    playback and are ignored.
    """
    try:
        unit, _, spec = (raw or "").partition("=")
        if unit.strip().lower() != "bytes" or "," in spec:
            return None
        start_s, _, end_s = spec.strip().partition("-")
        start_s, end_s = start_s.strip(), end_s.strip()
        if not start_s and not end_s:
            return None
        if not start_s:  # suffix form: bytes=-500 means the last 500 bytes
            suffix = int(end_s)
            if suffix <= 0:
                return -1
            return (max(0, size - suffix), size - 1)
        start = int(start_s)
        end = int(end_s) if end_s else size - 1
        if start >= size:
            return -1
        return (start, min(end, size - 1))
    except (TypeError, ValueError):
        return None


def _inject_runtime(body: bytes) -> bytes:
    """Insert the runtime snippet before ``</body>`` so the DOM already exists."""
    if b"/runtime.js" in body:
        return body
    snippet = RUNTIME_SNIPPET.encode("utf-8")
    index = body.lower().rfind(b"</body>")
    if index == -1:
        return body + snippet
    return body[:index] + snippet + body[index:]


def install(app) -> None:
    """Patch the already-imported ``app`` module in place. Idempotent."""
    handler = app.AppHandler
    if getattr(handler, "_citadel_hardened", False):
        return None

    handler._content_type_for = staticmethod(_content_type_for)
    handler._parse_range_header = staticmethod(parse_range_header)

    app.ui_client_alive = ui_client_alive
    app.note_ui_alive = note_ui_alive

    original_do_GET = handler.do_GET

    def _resolve_asset_path(self, path):
        if path in ("/", "/index.html"):
            return os.path.join(app.UI_DIR, "index.html")
        if path == "/styles.css":
            return os.path.join(app.UI_DIR, "styles.css")
        if path == "/brand.png":
            return app.ICON_PATH if os.path.isfile(app.ICON_PATH) else None
        leaf = os.path.basename(path)
        if leaf and path == "/" + leaf and ".." not in path:
            candidate = os.path.join(app.UI_DIR, leaf)
            if os.path.isfile(candidate):
                return candidate
        if path.startswith(MEDIA_PREFIX):
            root = app.citadel_paths.data_dir("media")
            rel = os.path.normpath(path[len(MEDIA_PREFIX):]).replace("\\", "/")
            if rel.startswith("..") or os.path.isabs(rel):
                return None
            candidate = os.path.join(root, rel)
            if os.path.isfile(candidate):
                return candidate
        return None

    handler._resolve_asset_path = _resolve_asset_path

    def _send_static(self, path, body):
        self.send_response(200)
        self.send_header("Content-Type", _content_type_for(path))
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, OSError):
            self.close_connection = True

    def _serve_file(self, path, head_only=False):
        if not os.path.isfile(path):
            self._send_json(404, {"ok": False, "error": "not found"})
            return
        try:
            size = os.path.getsize(path)
        except OSError:
            self._send_json(404, {"ok": False, "error": "not found"})
            return

        # HTML is the app shell: small, never cached, and needs the runtime
        # snippet injected so the heartbeat and help video actually load.
        if path.endswith(".html"):
            with open(path, "rb") as handle:
                body = _inject_runtime(handle.read())
            if head_only:
                self.send_response(200)
                self.send_header("Content-Type", _content_type_for(path))
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                return
            return _send_static(self, path, body)

        ctype = _content_type_for(path)
        start, end = 0, max(size - 1, 0)
        is_range = False
        range_header = self.headers.get("Range")
        if range_header:
            parsed = parse_range_header(range_header, size)
            if parsed == -1:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{size}")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            if parsed is not None:
                start, end = parsed
                is_range = True
        length = (end - start + 1) if size else 0

        self.send_response(206 if is_range else 200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(length))
        self.send_header("Accept-Ranges", "bytes")
        if is_range:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        if size > STREAM_THRESHOLD or path.endswith(MEDIA_EXTENSIONS):
            self.send_header("Cache-Control", "public, max-age=3600")
        else:
            self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        self.end_headers()
        if head_only or length == 0:
            return
        # Stream in chunks so a large video never buffers fully into RAM.
        try:
            with open(path, "rb") as handle:
                handle.seek(start)
                remaining = length
                while remaining > 0:
                    chunk = handle.read(min(CHUNK_SIZE, remaining))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    remaining -= len(chunk)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, OSError):
            self.close_connection = True

    handler._serve_file = _serve_file

    def do_HEAD(self):
        if not self._require_local_request():
            return
        target = self._resolve_asset_path(urlparse(self.path).path)
        if target is None:
            self.send_response(404)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        self._serve_file(target, head_only=True)

    def do_GET(self):
        path = urlparse(self.path).path

        if path == "/api/ui/heartbeat":
            note_ui_alive()
            if not self._require_local_request():
                return
            return self._send_json(200, {"ok": True})

        if path.startswith(MEDIA_PREFIX):
            if not self._require_local_request():
                return
            target = self._resolve_asset_path(path)
            if target is not None:
                return self._serve_file(target)
            return self._send_json(404, {"ok": False, "error": "media not found"})

        resolved = None
        if not path.startswith("/api/") and ".." not in path:
            resolved = self._resolve_asset_path(path)
            if resolved is not None:
                if not self._require_local_request():
                    return
                return self._serve_file(resolved)

        return original_do_GET(self)

    handler.do_HEAD = do_HEAD
    handler.do_GET = do_GET
    handler._citadel_hardened = True
    return None


__all__ = ["install", "parse_range_header", "ui_client_alive", "note_ui_alive"]
