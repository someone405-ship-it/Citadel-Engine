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
    """Folder the user launched from: next to the EXE, or the source tree."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


_WRITABLE_ROOT: str | None = None


def writable_root() -> str:
    """Folder the app may write state (logs/settings) into.

    Normally the install root next to the EXE. If that folder is read-only
    (e.g. the EXE lives in Program Files), fall back to
    %LOCALAPPDATA%\\CitadelEngine so startup never dies on a log/settings
    write. In source runs this is the repo root, exactly as before.
    """
    global _WRITABLE_ROOT
    if _WRITABLE_ROOT is not None:
        return _WRITABLE_ROOT
    root = install_root()
    try:
        probe = os.path.join(root, ".citadel-write-test")
        with open(probe, "w", encoding="utf-8") as handle:
            handle.write("ok")
        os.unlink(probe)
        _WRITABLE_ROOT = root
        return root
    except Exception:
        pass
    base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    fallback = os.path.join(base, "CitadelEngine")
    try:
        os.makedirs(fallback, exist_ok=True)
    except Exception:
        fallback = root
    _WRITABLE_ROOT = fallback
    return fallback


def logs_dir() -> str:
    """Writable logs folder (created on demand)."""
    path = os.path.join(writable_root(), "logs")
    try:
        os.makedirs(path, exist_ok=True)
    except Exception:
        pass
    return path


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
