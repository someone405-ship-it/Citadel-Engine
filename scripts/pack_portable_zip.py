"""Pack dist/CitadelEngine into a standard ZIP and verify required files."""
from __future__ import annotations

import os
import sys
import zipfile
from pathlib import Path


REQUIRED = [
    "CitadelEngine.exe",
    "windows_install.py",
    "start_localhost.py",
    "CitadelEngine.vbs",
    "app_ui/install-panel.js",
    "scripts/Install-CitadelEngine.ps1",
    "scripts/Uninstall-CitadelEngine.ps1",
]


def main() -> int:
    root = Path("dist/CitadelEngine").resolve()
    out = Path("Citadel-Engine-portable.zip").resolve()
    if not root.is_dir():
        print(f"FATAL: package root missing: {root}", file=sys.stderr)
        return 2

    missing = [p for p in REQUIRED if not (root / p).exists()]
    if missing:
        print("FATAL: required files missing from package root:", file=sys.stderr)
        for m in missing:
            print(f"  - {m}", file=sys.stderr)
        return 2

    if out.exists():
        out.unlink()

    count = 0
    with zipfile.ZipFile(
        out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True
    ) as zf:
        for dirpath, _dirnames, filenames in os.walk(root):
            for name in filenames:
                full = Path(dirpath) / name
                rel = full.relative_to(root).as_posix()
                zf.write(full, rel)
                count += 1

    print(f"Wrote {count} files into {out}")

    with zipfile.ZipFile(out, "r") as zf:
        names = set(zf.namelist())
        print("ZIP entries:", len(names))
        for req in REQUIRED:
            if req not in names and not any(n.endswith("/" + req) for n in names):
                print(f"FATAL: {req} is NOT inside the zip", file=sys.stderr)
                return 3
        print("OK: install/uninstall + EXE present in the zip")

    size = out.stat().st_size
    print(f"ZIP bytes: {size}")
    if size < 25_000_000:
        print(f"FATAL: zip too small ({size} bytes)", file=sys.stderr)
        return 4
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
