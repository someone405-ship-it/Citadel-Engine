# SPDX-License-Identifier: GPL-3.0-or-later
"""Entry point for CitadelEngine.exe (PyInstaller, windowed).

The app starts its helper processes (MCP servers and similar) with
sys.executable and a .py path. In a frozen build that path would open another
copy of the app, so this entry runs those helper scripts directly instead.
Normal launches go to launch_desktop.main().
"""
from __future__ import annotations

import os
import runpy
import sys


def _run_helper(script: str, args: list[str]) -> None:
    folder = os.path.dirname(os.path.abspath(script))
    if folder not in sys.path:
        sys.path.insert(0, folder)
    sys.argv = [script] + args
    runpy.run_path(script, run_name="__main__")


def main() -> int:
    frozen = getattr(sys, "frozen", False)
    if frozen and len(sys.argv) > 1 and sys.argv[1].lower().endswith(".py"):
        _run_helper(sys.argv[1], sys.argv[2:])
        return 0
    import launch_desktop

    return launch_desktop.main()


if __name__ == "__main__":
    raise SystemExit(main())
