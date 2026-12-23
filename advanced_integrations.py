# SPDX-License-Identifier: GPL-3.0-or-later
"""Citadel Engine Advanced Integrations Pack."""
from __future__ import annotations
from typing import Any

INTEGRATIONS: list[dict[str, Any]] = [
    {"id": "roblox-builtin-mcp", "name": "Roblox Studio MCP (built-in)", "tier": "required", "category": "studio", "license": "Roblox", "why": "Official scripts, Luau, playtest, screenshots. Prefer over archived studio-rust-mcp-server.", "setup": "Studio → Assistant → Manage MCP Servers → Enable", "docs": "https://create.roblox.com/docs/studio/mcp", "github": None},
    {"id": "chrrxs-robloxstudio-mcp", "name": "Chrrxs robloxstudio-mcp", "tier": "recommended", "category": "studio", "license": "MIT", "why": "Live debugging, multiplayer playtests, profiler captures.", "setup": "npx -y @chrrxs/robloxstudio-mcp@latest --auto-install-plugin", "docs": "https://github.com/Chrrxs/robloxstudio-mcp", "github": "https://github.com/Chrrxs/robloxstudio-mcp"},
    {"id": "el4cteo-rbx-studio-mcp", "name": "EL4CTEO rbx-studio-mcp", "tier": "recommended", "category": "studio", "license": "MIT", "why": "Safe script edits, batched undo, real playtest input.", "setup": "npx -y @el4cteo/rbx-studio-mcp --install-plugin", "docs": "https://github.com/EL4CTEO/rbx-studio-mcp", "github": "https://github.com/EL4CTEO/rbx-studio-mcp"},
    {"id": "playwright-mcp", "name": "Microsoft Playwright MCP", "tier": "power", "category": "browser", "license": "Apache-2.0", "why": "Structured browser automation for AI agents.", "setup": "npx -y @playwright/mcp@latest", "docs": "https://github.com/microsoft/playwright-mcp", "github": "https://github.com/microsoft/playwright-mcp"},
    {"id": "mem0", "name": "Mem0", "tier": "power", "category": "memory", "license": "Apache-2.0", "why": "Persistent agent memory across sessions.", "setup": "pip install mem0ai", "docs": "https://github.com/mem0ai/mem0", "github": "https://github.com/mem0ai/mem0"},
    {"id": "rojo", "name": "Rojo", "tier": "recommended", "category": "toolchain", "license": "MPL-2.0", "why": "Filesystem ↔ Studio sync for agent file edits.", "setup": "https://rojo.space/docs", "docs": "https://rojo.space/", "github": "https://github.com/rojo-rbx/rojo"},
]

def list_integrations(tier: str | None = None) -> list[dict[str, Any]]:
    if not tier:
        return list(INTEGRATIONS)
    t = tier.lower().strip()
    return [i for i in INTEGRATIONS if i.get("tier") == t]

def recommended_stack() -> dict[str, Any]:
    return {"ok": True, "product": "Citadel Engine", "version": "1.0.9", "core": ["Citadel Engine", "Roblox Studio built-in MCP"], "add_next": ["Chrrxs or EL4CTEO Studio MCP", "Playwright MCP", "Rojo", "Mem0"], "ide_hosts": ["Cursor", "Claude Code", "Codex CLI"], "integrations": list_integrations()}

def export_mcp_json(include: list[str] | None = None) -> dict[str, Any]:
    servers = {
        "playwright": {"command": "npx", "args": ["-y", "@playwright/mcp@latest"]},
        "robloxstudio-community": {"command": "npx", "args": ["-y", "@chrrxs/robloxstudio-mcp@latest"]},
        "roblox-studio-builtin": {"command": "REPLACE_WITH_StudioMCP_exe_path", "args": ["--stdio"]},
    }
    return {"ok": True, "format": "mcpServers", "mcpServers": servers, "note": "Fix StudioMCP path for your machine."}
