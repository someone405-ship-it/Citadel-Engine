# SPDX-License-Identifier: GPL-3.0-or-later
"""Dev-only live-preview proxy for Citadel Engine (2.1.0).

The real app is loopback-only by design (see AppHandler._is_local_request
in app.py) — that protection stays ON. This preview server is the safe way
to view the UI anywhere else: it binds 0.0.0.0:$PORT (default 4173, or
$CITADEL_PREVIEW_PORT), starts the real backend on 127.0.0.1:17614 +
patch_static_routes, and proxies every request to it with a rewritten
loopback Host and no Origin, so the backend's own checks still pass
unchanged. Run it only for local/dev preview; ship the desktop app.

Usage:  python preview_server.py            # http://0.0.0.0:4173
        CITADEL_PREVIEW_PORT=8080 python preview_server.py
"""
from __future__ import annotations

import http.client
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

BACKEND_HOST = "127.0.0.1"
BACKEND_PORT = int(os.environ.get("CITADEL_APP_PORT") or "17614")


class PreviewHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):  # keep console clean
        return

    def _proxy(self, method: str) -> None:
        parsed = urlparse(self.path)
        path = parsed.path + (("?" + parsed.query) if parsed.query else "")
        length = int(self.headers.get("Content-Length") or "0")
        body = self.rfile.read(length) if length and method in ("POST", "PUT", "PATCH") else None
        headers = {
            "Host": f"{BACKEND_HOST}:{BACKEND_PORT}",
            "Accept": self.headers.get("Accept", "*/*"),
        }
        if self.headers.get("Content-Type"):
            headers["Content-Type"] = self.headers["Content-Type"]
        if body is not None:
            headers["Content-Length"] = str(len(body))
        # Deliberately no Origin / Sec-Fetch-Site: this proxy IS the local
        # desktop origin from the backend's point of view (loopback only).
        try:
            conn = http.client.HTTPConnection(BACKEND_HOST, BACKEND_PORT, timeout=30)
            conn.request(method, path, body=body, headers=headers)
            resp = conn.getresponse()
            data = resp.read()
            self.send_response(resp.status)
            for key, value in resp.getheaders():
                if key.lower() in ("transfer-encoding", "connection", "content-length"):
                    continue
                self.send_header(key, value)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            if method != "HEAD":
                self.wfile.write(data)
            conn.close()
        except Exception as exc:  # backend down etc. — answer, don't hang
            payload = f'{{"ok": false, "error": "preview proxy: backend unreachable ({exc})"}}'.encode()
            self.send_response(502)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

    def do_GET(self):
        self._proxy("GET")

    def do_HEAD(self):
        self._proxy("HEAD")

    def do_POST(self):
        self._proxy("POST")

    def do_PUT(self):
        self._proxy("PUT")

    def do_DELETE(self):
        self._proxy("DELETE")


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    import app as app_mod

    try:
        import patch_static_routes

        patch_static_routes.apply()
    except Exception as exc:
        print(f"[preview] static-route patch skipped: {exc}")

    backend = app_mod.create_http_server(BACKEND_HOST, BACKEND_PORT)
    threading.Thread(target=backend.serve_forever, daemon=True).start()
    print(f"[preview] Citadel backend on http://{BACKEND_HOST}:{BACKEND_PORT} (loopback only)")

    port = int(os.environ.get("CITADEL_PREVIEW_PORT") or os.environ.get("PORT") or "4173")
    server = ThreadingHTTPServer(("0.0.0.0", port), PreviewHandler)
    print(f"[preview] Citadel Engine live preview on http://0.0.0.0:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        backend.shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
