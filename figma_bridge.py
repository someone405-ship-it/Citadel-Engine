# SPDX-License-Identifier: GPL-3.0-or-later
"""Citadel Engine — Figma MCP bridge helpers."""
from __future__ import annotations

from typing import Any

FIGMA_REMOTE_URL = "https://mcp.figma.com/mcp"
FIGMA_DESKTOP_URL = "http://127.0.0.1:3845/mcp"

PLAYBOOK = {
    "id": "figma-to-roblox-ui",
    "title": "Figma → Roblox Studio UI",
    "summary": "Use Figma Dev Mode MCP for design context, then materialize Scale-only GuiObjects in Studio.",
    "steps": [
        "Ensure Figma MCP is configured (remote URL + OAuth).",
        "Open the target place in Roblox Studio; enable Studio MCP.",
        "Load Citadel skill figma-to-roblox-ui (Scale-only rules).",
        "Agent: get design context / variables / screenshot from Figma frame.",
        "Agent: propose ScreenGui tree; execute_luau / instance tools to build it.",
        "Playtest + screen_capture; fix offsets, anchors, text constraints.",
    ],
    "mcp": {"figma_remote": FIGMA_REMOTE_URL, "figma_desktop": FIGMA_DESKTOP_URL},
}

def status() -> dict[str, Any]:
    return {
        "ok": True,
        "product": "Citadel Engine",
        "module": "figma_bridge",
        "remote_url": FIGMA_REMOTE_URL,
        "desktop_url": FIGMA_DESKTOP_URL,
        "skill": "skills/figma-to-roblox-ui.md",
        "playbook": PLAYBOOK,
    }

def mcp_server_fragment(prefer_desktop: bool = False) -> dict[str, Any]:
    if prefer_desktop:
        return {"figma-desktop": {"url": FIGMA_DESKTOP_URL, "_transport": "http"}}
    return {"figma": {"url": FIGMA_REMOTE_URL, "_transport": "http"}}

def recommended_flow() -> dict[str, Any]:
    return {"ok": True, "flow": ["Figma MCP", "Citadel skill", "Studio MCP", "Playtest"], "playbook": PLAYBOOK}

if __name__ == "__main__":
    import json
    print(json.dumps(status(), indent=2))
