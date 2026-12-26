# SPDX-License-Identifier: GPL-3.0-or-later
"""Runtime patch: serve all app_ui assets + inject CRT / studio scripts into index.html."""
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

    handler = getattr(app_mod, "AppHandler", None)
    if not (isinstance(handler, type) and hasattr(handler, "do_GET") and hasattr(handler, "_serve_file")):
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
            if path_s.endswith("index.html") and _isfile(path):
                with open(path, "rb") as f:
                    data = f.read()
                text = data.decode("utf-8", errors="replace")
                changed = False

                def ensure_css(href: str) -> None:
                    nonlocal text, changed
                    if href in text:
                        return
                    tag = f'<link rel="stylesheet" href="{href}">'
                    if '<link rel="stylesheet" href="/connection-theme.css">' in text:
                        text = text.replace(
                            '<link rel="stylesheet" href="/connection-theme.css">',
                            '<link rel="stylesheet" href="/connection-theme.css">\n  ' + tag,
                            1,
                        )
                        changed = True
                    elif "</head>" in text:
                        text = text.replace("</head>", "  " + tag + "\n</head>", 1)
                        changed = True

                def ensure_js(src: str) -> None:
                    nonlocal text, changed
                    if src in text:
                        return
                    tag = f'<script src="{src}"></script>'
                    if '<script src="/app.js"></script>' in text:
                        text = text.replace(
                            '<script src="/app.js"></script>',
                            tag + '\n  <script src="/app.js"></script>',
                            1,
                        )
                        changed = True
                    elif "</body>" in text:
                        text = text.replace("</body>", tag + "\n</body>", 1)
                        changed = True

                ensure_css("/crt-startup.css")
                ensure_css("/sculta-studio.css")
                ensure_css("/opensidian-graph.css")
                ensure_css("/owner-bubble.css")
                ensure_css("/citadel-engine-theme.css")
                ensure_js("/crt-startup.js")
                ensure_js("/sculta-studio.js")
                ensure_js("/opensidian-graph.js")
                ensure_js("/owner-bubble.js")
                ensure_js("/agent-mode-bar.js")
                ensure_js("/local-chat.js")
                ensure_js("/advanced-hub.js")
                ensure_js("/ce-hotkeys.js")
                ensure_css("/forge.css")
                ensure_js("/forge.js")
                ensure_css("/citadel-polish.css")
                ensure_js("/opencode-panel.js")
                ensure_js("/ai-preview.js")
                ensure_js("/welcome-tour.js")
                ensure_js("/thinking-anim.js")
                ensure_js("/sounds.js")
                ensure_js("/achievements.js")
                ensure_js("/voice-studio.js")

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


def _isfile(path) -> bool:
    try:
        import os

        return os.path.isfile(path)
    except Exception:
        return False
