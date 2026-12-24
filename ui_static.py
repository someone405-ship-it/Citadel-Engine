# SPDX-License-Identifier: GPL-3.0-or-later
"""Safe static file serving from app_ui for paths not on the explicit whitelist."""
from __future__ import annotations

import mimetypes
import os


def try_serve_ui_static(handler, path: str, ui_dir: str) -> bool:
    """Return True if a response was sent for a file under ui_dir."""
    if not path or not path.startswith("/") or path.startswith("/api/"):
        return False
    if path in ("/", "/index.html"):
        return False

    rel = path.lstrip("/").replace("\\", "/")
    parts = [p for p in rel.split("/") if p]
    if not parts or any(p == ".." for p in parts):
        return False

    ui_root = os.path.abspath(ui_dir)
    candidate = os.path.abspath(os.path.join(ui_root, *parts))
    try:
        common = os.path.commonpath([ui_root, candidate])
    except ValueError:
        return False
    if common != ui_root:
        return False
    if not os.path.isfile(candidate):
        return False

    # Prefer handler._serve_file so MIME rules stay consistent.
    serve = getattr(handler, "_serve_file", None)
    if callable(serve):
        serve(candidate)
        return True

    ctype, _ = mimetypes.guess_type(candidate)
    if candidate.endswith(".js"):
        ctype = "application/javascript; charset=utf-8"
    elif candidate.endswith(".css"):
        ctype = "text/css; charset=utf-8"
    elif candidate.endswith(".html"):
        ctype = "text/html; charset=utf-8"
    elif candidate.endswith(".mp4"):
        ctype = "video/mp4"
    elif not ctype:
        ctype = "application/octet-stream"
    with open(candidate, "rb") as f:
        data = f.read()
    send = getattr(handler, "_send_bytes", None)
    if callable(send):
        send(200, data, ctype)
        return True
    return False
