# SPDX-License-Identifier: GPL-3.0-or-later
"""Start Citadel Engine on localhost and open the system browser (no WebView2 window)."""
from __future__ import annotations

import os
import sys
import time
import urllib.request
import webbrowser


INJECT_SNIPPET = (
    b'\n<link rel="stylesheet" href="/citadel-engine-theme.css" />\n'
    b'<script src="/citadel-branding.js" defer></script>\n'
    b'<script src="/agent-mode-bar.js" defer></script>\n'
)


def _patch_html_injection(citadel_app) -> None:
    """Ensure Single/Dual agent bar scripts are present in served HTML."""
    handler_cls = None
    for name in dir(citadel_app):
        obj = getattr(citadel_app, name)
        if isinstance(obj, type) and name.endswith("Handler"):
            handler_cls = obj
            break
    if handler_cls is None:
        return

    orig_end = getattr(handler_cls, "end_headers", None)
    orig_wfile_write = None

    # Prefer wrapping do_GET if present
    if hasattr(handler_cls, "do_GET"):
        orig_get = handler_cls.do_GET

        def do_GET(self):  # type: ignore[no-untyped-def]
            path = getattr(self, "path", "") or ""
            # Let normal handler run; for index responses we post-filter via wfile
            if path in ("/", "/index.html", "/app", "/ui"):
                buf: list[bytes] = []
                real_wfile = self.wfile

                class _Buf:
                    def write(self, data):
                        if isinstance(data, bytes):
                            buf.append(data)
                        else:
                            buf.append(bytes(data))

                    def flush(self):
                        return None

                self.wfile = _Buf()  # type: ignore[assignment]
                try:
                    orig_get(self)
                finally:
                    self.wfile = real_wfile  # type: ignore[assignment]
                body = b"".join(buf)
                if b"</body>" in body and b"agent-mode-bar.js" not in body:
                    body = body.replace(b"</body>", INJECT_SNIPPET + b"</body>", 1)
                try:
                    real_wfile.write(body)
                except Exception:
                    pass
                return
            return orig_get(self)

        handler_cls.do_GET = do_GET  # type: ignore[method-assign]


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

    _patch_html_injection(citadel_app)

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
