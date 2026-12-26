# SPDX-License-Identifier: GPL-3.0-or-later
"""Build CitadelEngine.exe (onefile, windowed) with PyInstaller.

Run after the portable package is assembled, for example:
  python scripts/build_exe.py --src dist/CitadelEngine --icon CitadelEngine.ico --out dist-exe

Every top-level folder and file of --src is bundled inside the exe, so the app
finds its UI, skills and helper scripts at runtime.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys

SKIP = {"__pycache__", "logs", "build", "dist", "dist-exe"}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="assembled package folder (contains exe_entry.py)")
    ap.add_argument("--out", default="dist-exe", help="output folder for CitadelEngine.exe")
    ap.add_argument("--icon", default="", help="optional .ico file")
    args = ap.parse_args()

    src = os.path.abspath(args.src)
    entry = os.path.join(src, "exe_entry.py")
    if not os.path.isfile(entry):
        print(f"FATAL: {entry} not found", file=sys.stderr)
        return 2

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm", "--clean", "--onefile", "--windowed",
        "--name", "CitadelEngine",
        "--distpath", os.path.abspath(args.out),
        "--workpath", os.path.abspath("build/pyinstaller"),
        "--specpath", os.path.abspath("build"),
        "--paths", src,
    ]
    if args.icon and os.path.isfile(args.icon):
        cmd += ["--icon", os.path.abspath(args.icon)]

    for entry_name in sorted(os.listdir(src)):
        if entry_name in SKIP or entry_name.startswith("."):
            continue
        full = os.path.join(src, entry_name)
        target = entry_name if os.path.isdir(full) else "."
        cmd += ["--add-data", f"{full}{os.pathsep}{target}"]

    cmd.append(entry)
    print("Running PyInstaller for", src)
    return subprocess.call(cmd)


if __name__ == "__main__":
    raise SystemExit(main())
