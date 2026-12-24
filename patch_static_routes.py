# SPDX-License-Identifier: GPL-3.0-or-later
"""Runtime patch: safe static UI assets + inject cinematic startup into index.html."""
from __future__ import annotations


def apply() -> None:
    try:
        import app as app_mod
    except Exception:
        return

    handler = None
    for name in dir(app_mod):
        obj = getattr(app_mod, name)
        if isinstance(obj, type) and hasattr(obj, "do_GET") and hasattr(obj, "_serve_file"):
            handler = obj
            break
    if handler is None:
        return

    orig_get = handler.do_GET
    orig_serve = handler._serve_file

    def _serve_file(self, path):
        try:
            path_s = str(path).replace("\\", "/")
            if path_s.endswith("index.html"):
                with open(path, "rb") as f:
                    data = f.read()
                text = data.decode("utf-8", errors="replace")
                if "crt-startup.css" not in text:
                    text = text.replace(
                        '<link rel="stylesheet" href="/connection-theme.css">',
                        '<link rel="stylesheet" href="/connection-theme.css">\n  <link rel="stylesheet" href="/crt-startup.css">',
                    )
                if "crt-startup.js" not in text:
                    text = text.replace(
                        '<script src="/app.js"></script>',
                        '<script src="/crt-startup.js"></script>\n  <script src="/app.js"></script>',
                    )
                data = text.encode("utf-8")
                self._send_bytes(200, data, "text/html; charset=utf-8")
                return
        except Exception:
            pass
        return orig_serve(self, path)

    def do_GET(self):
        try:
            from urllib.parse import urlparse
            from ui_static import try_serve_ui_static
            path = urlparse(self.path).path
            ui_dir = getattr(app_mod, "UI_DIR", None)
            if ui_dir and try_serve_ui_static(self, path, ui_dir):
                return
        except Exception:
            pass
        return orig_get(self)

    handler._serve_file = _serve_file
    handler.do_GET = do_GET
