# SPDX-License-Identifier: GPL-3.0-or-later
"""Starts the desktop app window. Does not open Firefox."""
from __future__ import annotations

import os
import runpy
import sys


def main() -> int:
    root = os.path.dirname(os.path.abspath(__file__))
    os.chdir(root)
    sys.argv = [os.path.join(root, "launch_desktop.py")]
    runpy.run_path(os.path.join(root, "launch_desktop.py"), run_name="__main__")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
