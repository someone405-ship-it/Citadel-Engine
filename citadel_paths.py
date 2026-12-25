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


def app_version(default: str = "2.0.1") -> str:
    """Return the app version from the single ``VERSION`` file.

    Every module (UI payload, bridge handshake, MCP server info, installer
    registry entry, CI release) reads the version from here so the app can
    never advertise two different numbers.
    """
    try:
        path = os.path.join(install_root(), "VERSION")
        with open(path, "r", encoding="utf-8") as handle:
            value = handle.read().strip()
        if value:
            return value
    except OSError:
        pass
    return default


def current_app_module():
    """Return the live Citadel Engine app module.

    The runtime patch modules (``local_agent``, ``capability_bridge``,
    ``citadel_local_runtime``, ``patch_static_routes``) have to find the HTTP
    handler class of the *running* app. A plain ``import app`` is wrong when
    the app was started as ``python app.py``: in that case the running module
    is ``__main__`` and ``import app`` would load a second, independent copy
    whose handler class is never used by the running server.
    """
    import sys

    def _looks_like_app(module) -> bool:
        return bool(module is not None and hasattr(module, "AppHandler"))

    main_mod = sys.modules.get("__main__")
    if _looks_like_app(main_mod):
        return main_mod
    app_mod = sys.modules.get("app")
    if _looks_like_app(app_mod):
        return app_mod
    try:
        import app as imported
    except Exception:
        return None
    return imported if _looks_like_app(imported) else None
