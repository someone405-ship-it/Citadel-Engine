# SPDX-License-Identifier: GPL-3.0-or-later
"""Build CitadelEngine.exe with PyInstaller.

Run after the portable package is assembled, for example:
  python scripts/build_exe.py --src dist/CitadelEngine --icon CitadelEngine.ico --out dist-exe

Layout produced (onedir, the default):
  dist-exe/CitadelEngine/CitadelEngine.exe
  dist-exe/CitadelEngine/_internal/   (Python runtime + bundled data)
  dist-exe/CitadelEngine/config.json  (sidecar copy, editable)
  dist-exe/CitadelEngine/VERSION      (sidecar copy)

Onedir is deliberate: --onefile extracts ~90 MB (5200+ skill files) into
%TEMP% on *every* launch, which looks like a hang and trips antivirus
heuristics. Onedir starts immediately and matches citadel_paths.py's
documented frozen layout. Zip the whole CitadelEngine folder to ship it.

pywebview loads its Windows GUI ("edgechromium" -> winforms -> pythonnet's
clr) dynamically by name, so PyInstaller cannot see those modules by static
analysis. They are passed as --hidden-import below; without them the frozen
app dies the moment it tries to open its window.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys

SKIP = {"__pycache__", "logs", "build", "dist", "dist-exe", "CitadelEngine.exe", "CitadelEngine"}

HIDDEN_IMPORTS = [
    # App modules imported dynamically / lazily.
    "launch_desktop",
    "ensure_media",
    "patch_static_routes",
    "local_agent",
    "citadel_local_runtime",
    "capability_bridge",
    # pywebview + its dynamically-loaded platform backends.
    "webview",
    "webview.platforms.win32",
]
if sys.platform == "win32":
    HIDDEN_IMPORTS += [
        "webview.platforms.winforms",
        "webview.platforms.edgechromium",
        "webview.platforms.mshtml",
        "clr",
        "pythonnet",
    ]
elif sys.platform == "darwin":
    HIDDEN_IMPORTS += ["webview.platforms.cocoa"]
else:
    HIDDEN_IMPORTS += ["webview.platforms.gtk"]


def _add_data_args(src: str, cmd: list[str]) -> None:
    for entry_name in sorted(os.listdir(src)):
        if entry_name in SKIP or entry_name.startswith("."):
            continue
        full = os.path.join(src, entry_name)
        if os.path.isdir(full):
            cmd += ["--add-data", f"{full}{os.pathsep}{entry_name}"]
        else:
            cmd += ["--add-data", f"{full}{os.pathsep}."]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="assembled package folder (contains exe_entry.py)")
    ap.add_argument("--out", default="dist-exe", help="output folder for the CitadelEngine build")
    ap.add_argument("--icon", default="", help="optional .ico/.icns file")
    ap.add_argument("--onefile", action="store_true", help="build a single-file exe instead of onedir (slow first launch)")
    args = ap.parse_args()

    src = os.path.abspath(args.src)
    entry = os.path.join(src, "exe_entry.py")
    if not os.path.isfile(entry):
        print(f"FATAL: {entry} not found", file=sys.stderr)
        return 2
    for required in ("app.py", "launch_desktop.py", "app_ui"):
        if not os.path.exists(os.path.join(src, required)):
            print(f"FATAL: {os.path.join(src, required)} not found in --src", file=sys.stderr)
            return 2

    out = os.path.abspath(args.out)
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm", "--clean",
        "--name", "CitadelEngine",
        "--distpath", out,
        "--workpath", os.path.abspath("build/pyinstaller"),
        "--specpath", os.path.abspath("build"),
        "--paths", src,
        "--collect-all", "webview",
        "--exclude-module", "PyQt6",
        "--exclude-module", "PyQt5",
        "--exclude-module", "PySide6",
        "--exclude-module", "PySide2",
        "--exclude-module", "tkinter",
    ]
    if args.onefile:
        cmd.append("--onefile")
    if sys.platform == "win32":
        cmd.append("--windowed")
    if args.icon and os.path.isfile(args.icon):
        cmd += ["--icon", os.path.abspath(args.icon)]
    for mod in HIDDEN_IMPORTS:
        cmd += ["--hidden-import", mod]
    _add_data_args(src, cmd)
    cmd.append(entry)

    print("Running PyInstaller for", src)
    rc = subprocess.call(cmd)
    if rc != 0:
        return rc

    exe_name = "CitadelEngine.exe" if sys.platform == "win32" else "CitadelEngine"
    app_dir = os.path.join(out, "CitadelEngine") if not args.onefile else out
    exe_path = os.path.join(app_dir, exe_name)
    if not os.path.isfile(exe_path):
        print(f"FATAL: expected build output missing: {exe_path}", file=sys.stderr)
        return 3

    # Sidecar copies next to the exe: config.json stays user-editable and
    # VERSION stays readable even though both are also bundled as data.
    for name in ("config.json", "VERSION"):
        side = os.path.join(src, name)
        if os.path.isfile(side):
            shutil.copy2(side, os.path.join(app_dir, name))

    print(f"Built {exe_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
