# SPDX-License-Identifier: GPL-3.0-or-later
"""Citadel Engine — Figma MCP bridge helpers.

Does not host the Figma server (Figma hosts remote; desktop runs inside Figma app).
Provides status, config fragments, and a documented playbook so dual agents and
Mission Control can connect design → Studio UI.
"""
from __future__ import annotations

from typing import Any

FIGMA_REMOTE_URL = "https://mcp.figma.com/mcp"
FIGMA_DESKTOP_URL = "http://127.0.0.1:3845/mcp"

PLAYBOOK = {
    "id": "figma-to-roblox-ui",
    "title": "Figma → Roblox Studio UI",
    "summary": (
        "Use official Figma Dev Mode MCP for design context (and optional canvas write), "
        "then materialize Scale-only GuiObjects in Studio via Studio MCP or FigBloxUI/UILint."
    ),
    "steps": [
        "Ensure Figma MCP is in the agent host (Cursor/Claude Code): remote URL + OAuth.",
        "Open the target place in Roblox Studio; enable Studio MCP.",
        "Load Citadel skill skills/figma-to-roblox-ui.md (Scale-only rules).",
        "Agent: get_design_context / variables / screenshot from Figma frame.",
        "Agent: propose ScreenGui tree; execute_luau / instance tools to build it.",
        "Playtest + screen_capture; fix offsets, anchors, text constraints.",
    ],
    "mcp": {
        "figma_remote": FIGMA_REMOTE_URL,
        "figma_desktop": FIGMA_DESKTOP_URL,
    },
    "partners": ["figbloxui", "uilint"],
}


def status() -> dict[str, Any]:
    """Informational status — Figma MCP is external; we cannot probe OAuth from here."""
    return {
        "ok": True,
        "product": "Citadel Engine",
        "module": "figma_bridge",
        "remote_url": FIGMA_REMOTE_URL,
        "desktop_url": FIGMA_DESKTOP_URL,
        "note": (
            "Add the remote URL as an HTTP MCP server in Cursor/Claude Code and complete "
            "Figma OAuth. Citadel does not proxy Figma traffic; agents talk to Figma MCP "
            "and Studio MCP directly."
        ),
        "skill": "skills/figma-to-roblox-ui.md",
        "playbook": PLAYBOOK,
    }


def mcp_server_fragment(prefer_desktop: bool = False) -> dict[str, Any]:
    """Fragment suitable for merging into mcpServers configs."""
    if prefer_desktop:
        return {
            "figma-desktop": {
                "url": FIGMA_DESKTOP_URL,
                "_transport": "http",
                "_comment": "Figma Desktop Dev Mode MCP must be enabled.",
            }
        }
    return {
        "figma": {
            "url": FIGMA_REMOTE_URL,
            "_transport": "http",
            "_comment": "Official Figma remote MCP — OAuth on first use.",
        }
    }


def recommended_flow() -> dict[str, Any]:
    return {
        "ok": True,
        "flow": [
            "Figma MCP (read/write design)",
            "Citadel skill figma-to-roblox-ui (rules)",
            "Roblox Studio MCP (create GuiObjects / execute_luau)",
            "Optional: FigBloxUI or UILint for high-fidelity batch import",
        ],
        "playbook": PLAYBOOK,
    }
