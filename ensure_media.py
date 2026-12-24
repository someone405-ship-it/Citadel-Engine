# SPDX-License-Identifier: GPL-3.0-or-later
"""Decode packaged cinematic intro into app_ui/media if missing."""
from __future__ import annotations

import base64
from pathlib import Path


def ensure_cinematic_intro(root: Path | None = None) -> Path | None:
    root = Path(root or Path(__file__).resolve().parent)
    media_dir = root / "app_ui" / "media"
    target = media_dir / "citadel-cinematic-intro.mp4"
    if target.is_file() and target.stat().st_size > 1000:
        return target

    parts_dir = media_dir / "parts"
    b64_single = media_dir / "citadel-cinematic-intro.mp4.b64"
    chunks: list[str] = []
    if parts_dir.is_dir():
        part_files = sorted(parts_dir.glob("intro.part*.b64"))
        for pf in part_files:
            chunks.append(pf.read_text(encoding="utf-8", errors="ignore").strip())
    elif b64_single.is_file():
        chunks.append(b64_single.read_text(encoding="utf-8", errors="ignore").replace("\n", "").strip())

    if not chunks:
        return None

    try:
        media_dir.mkdir(parents=True, exist_ok=True)
        raw = base64.b64decode("".join(chunks), validate=False)
        target.write_bytes(raw)
        return target
    except Exception:
        return None


if __name__ == "__main__":
    p = ensure_cinematic_intro(Path(__file__).resolve().parent)
    print(p or "missing")
