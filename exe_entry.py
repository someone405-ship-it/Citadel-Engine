# SPDX-License-Identifier: GPL-3.0-or-later
"""Entry point for CitadelEngine.exe (PyInstaller, windowed onedir).

The bridge starts its helper processes (MCP servers and similar) with
``[sys.executable, "some_script.py", ...]``. In a frozen build sys.executable
is this EXE, so without this shim every helper would try to launch another
copy of the desktop app. When the first argument is a .py path we run that
script directly instead; normal launches go to launch_desktop.main().

This file must stay tiny and dependency-free: it runs before anything else.
"""
from __future__ import annotations

import os
import runpy
import sys


def _bootstrap_paths() -> str:
    """Put the install root and the bundled _internal folder on sys.path."""
    if getattr(sys, "frozen", False):
        root = os.path.dirname(os.path.abspath(sys.executable))
    else:
        root = os.path.dirname(os.path.abspath(__file__))
    for candidate in (root, os.path.join(root, "_internal"), getattr(sys, "_MEIPASS", "")):
        if candidate and os.path.isdir(candidate) and candidate not in sys.path:
            sys.path.insert(0, candidate)
    return root


def _run_helper(script: str, args: list[str]) -> None:
    folder = os.path.dirname(os.path.abspath(script))
    if folder and folder not in sys.path:
        sys.path.insert(0, folder)
    sys.argv = [script] + args
    runpy.run_path(script, run_name="__main__")


def main() -> int:
    _bootstrap_paths()
    try:
        import multiprocessing

        multiprocessing.freeze_support()
    except Exception:
        pass

    # Helper mode: the bridge spawned us as [CitadelEngine.exe, helper.py, ...]
    # to run an MCP server (or similar) script. Never take the single-instance
    # mutex or open the desktop window in this mode.
    if getattr(sys, "frozen", False) and len(sys.argv) > 1 and sys.argv[1].lower().endswith(".py"):
        _run_helper(sys.argv[1], sys.argv[2:])
        return 0

    import launch_desktop

    return launch_desktop.main()


if __name__ == "__main__":
    raise SystemExit(main())
