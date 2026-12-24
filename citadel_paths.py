# SPDX-License-Identifier: GPL-3.0-or-later
"""Resolve Citadel Engine folders for source runs and PyInstaller builds.

Frozen onedir layout:
  CitadelEngine.exe
  skills/  tools/  extras/  app_ui/  config.json
  _internal/   (Python runtime; may also contain bundled data)
"""
from __future__ import annotations

import os
import sys


def install_root() -> str:
    """Writable folder the user launched: next to the EXE, or the source tree."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


def search_roots() -> list[str]:
    roots: list[str] = []
    primary = install_root()
    roots.append(primary)
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass and meipass not in roots:
        roots.append(meipass)
    internal = os.path.join(primary, "_internal")
    if os.path.isdir(internal) and internal not in roots:
        roots.append(internal)
    return roots


def data_dir(name: str) -> str:
    for root in search_roots():
        candidate = os.path.join(root, name)
        if os.path.isdir(candidate):
            return candidate
    return os.path.join(install_root(), name)


def data_file(name: str) -> str:
    for root in search_roots():
        candidate = os.path.join(root, name)
        if os.path.isfile(candidate):
            return candidate
    return os.path.join(install_root(), name)


# When app imports citadel_paths early, ensure UI static routes + CRT inject are active.
def _deferred_ui_patch() -> None:
    try:
        import patch_static_routes

        patch_static_routes.apply()
    except Exception:
        pass


# Apply after app module finishes defining its handler (import-time may be too early).
# launch_desktop also calls apply(); this is a second safety net via atexit/import hook.
try:
    import atexit

    atexit.register(_deferred_ui_patch)
except Exception:
    pass
