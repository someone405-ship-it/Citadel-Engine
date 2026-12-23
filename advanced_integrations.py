# SPDX-License-Identifier: GPL-3.0-or-later
"""Citadel Engine curated MCP integration stack."""
from __future__ import annotations

from typing import Any

RECOMMENDED_STACK = [
    {"id": "studio", "name": "Roblox Studio MCP", "required": True},
    {"id": "figma", "name": "Figma Dev Mode MCP", "required": False},
    {"id": "direct_browser", "name": "Chrome CDP", "required": False},
]

def recommended_stack() -> dict[str, Any]:
    return {"ok": True, "product": "Citadel Engine", "stack": RECOMMENDED_STACK}

def export_mcp_json() -> dict[str, Any]:
    return {
        "mcpServers": {
            "figma": {"url": "https://mcp.figma.com/mcp"},
            "studio": {"command": "python", "args": ["-m", "launch_studio_mcp"]},
        }
    }

if __name__ == "__main__":
    import json
    print(json.dumps(recommended_stack(), indent=2))
