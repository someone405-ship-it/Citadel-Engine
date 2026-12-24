# SPDX-License-Identifier: GPL-3.0-or-later
"""Decode packaged cinematic intro into app_ui/media if missing."""
from __future__ import annotations

import base64
import os
from pathlib import Path


def ensure_cinematic_intro(root: Path | None = None) -> Path | None:
    root = Path(root or Path(__file__).resolve().parent)
    media_dir = root / "app_ui" / "media"
    target = media_dir / "citadel-cinematic-intro.mp4"
    if target.is_file() and target.stat().st_size > 1000:
        return target

    # Also accept common alternate names placed next to the launcher
    alts = [
        root / "citadel-cinematic-intro.mp4",
        root / "Citadel_Engine_Cinematic_BLACK_GRAY_WITH_USER_SFX.mp4",
        media_dir / "Citadel_Engine_Cinematic_BLACK_GRAY_WITH_USER_SFX.mp4",
        root / "media" / "citadel-cinematic-intro.mp4",
    ]
    for alt in alts:
        try:
            if alt.is_file() and alt.stat().st_size > 1000:
                media_dir.mkdir(parents=True, exist_ok=True)
                if alt.resolve() != target.resolve():
                    target.write_bytes(alt.read_bytes())
                return target
        except Exception:
            continue

    parts_dir = media_dir / "parts"
    b64_single = media_dir / "citadel-cinematic-intro.mp4.b64"
    chunks: list[str] = []
    if parts_dir.is_dir():
        part_files = sorted(parts_dir.glob("intro.part*.b64"))
        for pf in part_files:
            text = pf.read_text(encoding="utf-8", errors="ignore").strip()
            # skip placeholder / comment lines
            if text.startswith("#") or text.lower().startswith("cleared"):
                continue
            chunks.append(text.replace("\n", ""))
    elif b64_single.is_file():
        chunks.append(b64_single.read_text(encoding="utf-8", errors="ignore").replace("\n", "").strip())

    if not chunks:
        return None

    try:
        media_dir.mkdir(parents=True, exist_ok=True)
        raw = base64.b64decode("".join(chunks), validate=False)
        if len(raw) < 1000:
            return None
        target.write_bytes(raw)
        return target
    except Exception:
        return None


if __name__ == "__main__":
    p = ensure_cinematic_intro(Path(__file__).resolve().parent)
    print(p or "missing")
