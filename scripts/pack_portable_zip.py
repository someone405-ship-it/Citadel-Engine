"""Pack dist/CitadelEngine into a standard ZIP and verify CitadelEngine.exe is inside."""
from __future__ import annotations

import os
import sys
import zipfile
from pathlib import Path


def main() -> int:
    root = Path("dist/CitadelEngine").resolve()
    out = Path("Citadel-Engine-portable.zip").resolve()
    if not root.is_dir():
        print(f"FATAL: package root missing: {root}", file=sys.stderr)
        return 2
    if not (root / "CitadelEngine.exe").is_file():
        print(f"FATAL: CitadelEngine.exe missing under {root}", file=sys.stderr)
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
        names = zf.namelist()
        print("ZIP entries:", len(names))
        top = sorted({n.split("/")[0] for n in names if n})
        print("Top-level names:", ", ".join(top[:40]))
        has_exe = "CitadelEngine.exe" in names or any(
            n.endswith("/CitadelEngine.exe") for n in names
        )
        if not has_exe:
            print("FATAL: CitadelEngine.exe is NOT inside the zip", file=sys.stderr)
            return 3
        print("OK: CitadelEngine.exe is present in the zip")

    size = out.stat().st_size
    print(f"ZIP bytes: {size}")
    if size < 25_000_000:
        print(f"FATAL: zip too small ({size} bytes)", file=sys.stderr)
        return 4
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
