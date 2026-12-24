# SPDX-License-Identifier: GPL-3.0-or-later
"""Runtime patch: serve all app_ui assets + inject CRT startup into index.html."""
from __future__ import annotations

_APPLIED = False


def apply() -> None:
    global _APPLIED
    if _APPLIED:
        return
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
    if getattr(handler, "_citadel_static_patched", False):
        _APPLIED = True
        return

    orig_get = handler.do_GET
    orig_serve = handler._serve_file

    def _serve_file(self, path):
        try:
            path_s = str(path).replace("\\", "/")
            if path_s.endswith("index.html") and os_path_isfile(path):
                with open(path, "rb") as f:
                    data = f.read()
                text = data.decode("utf-8", errors="replace")
                changed = False
                if "crt-startup.css" not in text:
                    # Prefer connection-theme anchor; fall back to last stylesheet.
                    if '<link rel="stylesheet" href="/connection-theme.css">' in text:
                        text = text.replace(
                            '<link rel="stylesheet" href="/connection-theme.css">',
                            '<link rel="stylesheet" href="/connection-theme.css">\n  <link rel="stylesheet" href="/crt-startup.css">',
                            1,
                        )
                        changed = True
                    elif "</head>" in text:
                        text = text.replace(
                            "</head>",
                            '  <link rel="stylesheet" href="/crt-startup.css">\n</head>',
                            1,
                        )
                        changed = True
                if "crt-startup.js" not in text:
                    if '<script src="/app.js"></script>' in text:
                        text = text.replace(
                            '<script src="/app.js"></script>',
                            '<script src="/crt-startup.js"></script>\n  <script src="/app.js"></script>',
                            1,
                        )
                        changed = True
                    elif "</body>" in text:
                        text = text.replace(
                            "</body>",
                            '<script src="/crt-startup.js"></script>\n</body>',
                            1,
                        )
                        changed = True
                if changed:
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
    handler._citadel_static_patched = True
    _APPLIED = True


def os_path_isfile(path) -> bool:
    try:
        import os

        return os.path.isfile(path)
    except Exception:
        return False
