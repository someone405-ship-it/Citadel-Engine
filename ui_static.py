# SPDX-License-Identifier: GPL-3.0-or-later
"""Safe static file serving from app_ui for paths not on the explicit whitelist."""
from __future__ import annotations

import os


def try_serve_ui_static(handler, path: str, ui_dir: str) -> bool:
    """Return True if a response was sent."""
    if not path.startswith("/") or path in ("/", "/index.html") or path.startswith("/api/"):
        return False
    rel = path.lstrip("/")
    if ".." in rel.replace("\\", "/").split("/"):
        return False
    candidate = os.path.normpath(os.path.join(ui_dir, rel.replace("/", os.sep)))
    ui_root = os.path.abspath(ui_dir)
    if not candidate.startswith(ui_root) or not os.path.isfile(candidate):
        return False
    handler._serve_file(candidate)
    return True
