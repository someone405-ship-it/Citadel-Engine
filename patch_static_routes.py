# SPDX-License-Identifier: GPL-3.0-or-later
"""Runtime patch: enable safe static serving from app_ui before app.main()."""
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
    orig = handler.do_GET
    def do_GET(self):
        try:
            from urllib.parse import urlparse
            from ui_static import try_serve_ui_static
            import app as am
            path = urlparse(self.path).path
            ui_dir = getattr(am, "UI_DIR", None)
            if ui_dir and try_serve_ui_static(self, path, ui_dir):
                return
        except Exception:
            pass
        return orig(self)
    handler.do_GET = do_GET
