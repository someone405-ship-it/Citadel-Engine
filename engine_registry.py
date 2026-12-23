# SPDX-License-Identifier: GPL-3.0-or-later
"""Citadel Engine registry of engines and capabilities."""
from __future__ import annotations

from typing import Any

ENGINES = [
    {"id": "citadel_kit", "name": "Citadel Luau Kit", "category": "audit"},
    {"id": "studio_mcp", "name": "Studio MCP", "category": "studio"},
    {"id": "direct_browser", "name": "Direct CDP Browser", "category": "browser"},
    {"id": "figma", "name": "Figma Bridge", "category": "design"},
]

def list_engines() -> dict[str, Any]:
    return {"ok": True, "product": "Citadel Engine", "engines": ENGINES}

def get_engine(engine_id: str) -> dict[str, Any]:
    for e in ENGINES:
        if e["id"] == engine_id:
            return {"ok": True, "engine": e}
    return {"ok": False, "error": "not found"}

if __name__ == "__main__":
    import json
    print(json.dumps(list_engines(), indent=2))
