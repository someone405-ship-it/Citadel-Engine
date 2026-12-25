# SPDX-License-Identifier: GPL-3.0-or-later
"""Citadel Engine Advanced Integrations Pack — curated tools that make the AI stack stronger.

These are companion products (not bundled binaries). Citadel Engine can export
MCP client configs so Claude Code / Cursor / Codex can talk to Studio + extras.
"""
from __future__ import annotations

from typing import Any

import citadel_paths

def _app_version() -> str:
    """Version of the running Citadel Engine build."""
    try:
        return citadel_paths.app_version()
    except Exception:
        return "2.0.0"


# Curated 2026 stack — researched for Roblox Studio + agent depth
INTEGRATIONS: list[dict[str, Any]] = [
    {
        "id": "roblox-builtin-mcp",
        "name": "Roblox Studio MCP (built-in)",
        "tier": "required",
        "category": "studio",
        "license": "Roblox",
        "why": "Official path: scripts, Luau eval, DataModel, playtest, screenshots, input. Prefer this over archived studio-rust-mcp-server.",
        "setup": "Studio → Assistant → … → Manage MCP Servers → Enable Studio as MCP server → Quick connect",
        "docs": "https://create.roblox.com/docs/studio/mcp",
        "github": None,
        "combine": "Always on. Citadel Engine already bridges StudioMCP.exe when present.",
    },
    {
        "id": "chrrxs-robloxstudio-mcp",
        "name": "Chrrxs robloxstudio-mcp",
        "tier": "recommended",
        "category": "studio",
        "license": "MIT",
        "why": "Deep live debugging: server/client Luau, multiplayer playtests, profiler/memory captures, monetization helpers.",
        "setup": "npx -y @chrrxs/robloxstudio-mcp@latest --auto-install-plugin",
        "docs": "https://github.com/Chrrxs/robloxstudio-mcp",
        "github": "https://github.com/Chrrxs/robloxstudio-mcp",
        "combine": "Add as second MCP server alongside Citadel dual-agent + built-in Studio MCP.",
    },
    {
        "id": "el4cteo-rbx-studio-mcp",
        "name": "EL4CTEO rbx-studio-mcp",
        "tier": "recommended",
        "category": "studio",
        "license": "MIT",
        "why": "Safe script edits (editor-aware), batched undo, real playtest input, multi-agent one Studio.",
        "setup": "npx -y @el4cteo/rbx-studio-mcp --install-plugin",
        "docs": "https://github.com/EL4CTEO/rbx-studio-mcp",
        "github": "https://github.com/EL4CTEO/rbx-studio-mcp",
        "combine": "Best when agents must not clobber unsaved editor buffers.",
    },
    {
        "id": "playwright-mcp",
        "name": "Microsoft Playwright MCP",
        "tier": "power",
        "category": "browser",
        "license": "Apache-2.0",
        "why": "Structured browser automation for AI (accessibility snapshots). Stronger than raw CDP for form-heavy provider sites.",
        "setup": "npx -y @playwright/mcp@latest",
        "docs": "https://github.com/microsoft/playwright-mcp",
        "github": "https://github.com/microsoft/playwright-mcp",
        "combine": "Pairs with Citadel direct_browser: CDP opens tabs; Playwright MCP drives complex UI flows.",
    },
    {
        "id": "chrome-devtools-mcp",
        "name": "Chrome DevTools MCP",
        "tier": "power",
        "category": "browser",
        "license": "Apache-2.0",
        "why": "Agent-level control of Chrome debugging surfaces — network, DOM, performance.",
        "setup": "See Chrome for Developers MCP docs / npm chrome-devtools-mcp packages",
        "docs": "https://github.com/ChromeDevTools/chrome-devtools-mcp",
        "github": "https://github.com/ChromeDevTools/chrome-devtools-mcp",
        "combine": "Use when diagnosing provider pages or Studio web dashboards.",
    },
    {
        "id": "mem0",
        "name": "Mem0",
        "tier": "power",
        "category": "memory",
        "license": "Apache-2.0",
        "why": "Persistent agent memory across sessions — remembers architecture decisions and past task outcomes.",
        "setup": "pip install mem0ai  (or Mem0 MCP bridge if you use one)",
        "docs": "https://github.com/mem0ai/mem0",
        "github": "https://github.com/mem0ai/mem0",
        "combine": "Store Citadel task handoffs + vault notes embeddings for long projects.",
    },
    {
        "id": "weppy-roblox-mcp",
        "name": "WEPPY Roblox MCP",
        "tier": "optional",
        "category": "studio",
        "license": "Proprietary + free tier",
        "why": "Dashboard, multi-place Pro sync, asset workflows.",
        "setup": "npx -y @weppy/roblox-mcp@latest",
        "docs": "https://github.com/hope1026/weppy-roblox-mcp",
        "github": "https://github.com/hope1026/weppy-roblox-mcp",
        "combine": "When you need multi-place orchestration beyond one Studio window.",
    },
    {
        "id": "tufan-blox-bridge",
        "name": "Tufan-Blox-Bridge",
        "tier": "optional",
        "category": "studio",
        "license": "MIT",
        "why": "Disk mirror + git history + snapshots + backdoor scanner + Luau lint — safer long agent runs.",
        "setup": "See Tufan Studio comparisons / project README",
        "docs": "https://www.tufanstudio.net/roblox-studio-mcp/best-servers",
        "github": None,
        "combine": "Add when agents write a lot of scripts and you want recoverable history.",
    },
    {
        "id": "rojo",
        "name": "Rojo",
        "tier": "recommended",
        "category": "toolchain",
        "license": "MPL-2.0",
        "why": "Filesystem ↔ Studio sync. Agents edit files; Rojo pushes into Studio cleanly.",
        "setup": "https://rojo.space/docs",
        "docs": "https://rojo.space/",
        "github": "https://github.com/rojo-rbx/rojo",
        "combine": "Citadel skills + external agents edit repo; Rojo keeps Studio live.",
    },
    {
        "id": "cursor",
        "name": "Cursor / Claude Code",
        "tier": "recommended",
        "category": "ide",
        "license": "Commercial",
        "why": "Best MCP hosts for Studio + Playwright + memory servers in one agent loop.",
        "setup": "Install Cursor or Claude Code; import mcp.json from Citadel export below",
        "docs": "https://cursor.com/",
        "github": None,
        "combine": "Citadel launches dual browser agents; Cursor drives Studio MCP tools.",
    },
    {
        "id": "context7",
        "name": "Context7 (Upstash)",
        "tier": "power",
        "category": "docs",
        "license": "MIT",
        "why": "Injects live, version-specific library docs and examples into the agent. Stops stale API hallucinations for Luau, Rojo, and web libraries.",
        "setup": "npx -y @upstash/context7-mcp@latest  (or remote HTTP endpoint)",
        "docs": "https://github.com/upstash/context7",
        "github": "https://github.com/upstash/context7",
        "combine": "Always pair with Cursor/Claude Code when writing systems that touch external APIs or packages.",
    },
    {
        "id": "github-mcp",
        "name": "Official GitHub MCP Server",
        "tier": "power",
        "category": "repo",
        "license": "MIT",
        "why": "Repos, issues, PRs, Actions logs, code search, Dependabot. Agent can open PRs and fix failed CI without copy-paste.",
        "setup": "Hosted remote (OAuth) recommended, or local with PAT",
        "docs": "https://github.com/github/github-mcp-server",
        "github": "https://github.com/github/github-mcp-server",
        "combine": "Citadel skills + GitHub MCP = agent that ships features and opens reviewable PRs.",
    },
    {
        "id": "superbullet",
        "name": "SuperbulletAI",
        "tier": "optional",
        "category": "studio",
        "license": "Commercial (free tier)",
        "why": "Marketplace systems, animation/UI generation, whole-feature installs into the open place. Complements Citadel agents.",
        "setup": "Desktop app or MCP server (Pro for agent calls)",
        "docs": "https://superbullet.ai/",
        "github": None,
        "combine": "Use Citadel dual agents for architecture + Superbullet for rapid system drops.",
    },
    {
        "id": "rocode",
        "name": "RoCode",
        "tier": "optional",
        "category": "studio",
        "license": "Commercial (daily free credit)",
        "why": "In-Studio agent + plugin that builds scripts, maps, UI and custom 3D, then playtests.",
        "setup": "Creator Store plugin + web chat",
        "docs": "https://www.rocode.app/",
        "github": None,
        "combine": "Good companion for visual prototyping while Citadel handles multi-provider orchestration.",
    },
    {
        "id": "figma-mcp",
        "name": "Figma Dev Mode MCP (official remote)",
        "tier": "power",
        "category": "design",
        "license": "Figma (rate limits by plan/seat)",
        "why": (
            "Official remote MCP at https://mcp.figma.com/mcp. Agents read design context "
            "(components, variables, layout, screenshots) and can write frames/components back "
            "to the canvas. Primary source of truth for design-to-Roblox UI."
        ),
        "setup": (
            "Cursor: /add-plugin figma then Connect. "
            "Claude Code: claude mcp add --transport http figma https://mcp.figma.com/mcp then /mcp Authenticate. "
            "Or paste url https://mcp.figma.com/mcp as HTTP MCP server. OAuth required."
        ),
        "docs": "https://developers.figma.com/docs/figma-mcp-server/",
        "github": None,
        "endpoint": "https://mcp.figma.com/mcp",
        "combine": (
            "Citadel dual agents + Studio MCP: Figma provides structure/tokens; "
            "Studio MCP builds ScreenGui/Frame/TextLabel tree with Scale-only rules from the skill."
        ),
    },
    {
        "id": "figma-desktop-mcp",
        "name": "Figma Desktop MCP",
        "tier": "optional",
        "category": "design",
        "license": "Figma (Dev/Full seat on paid plan)",
        "why": "Local server at http://127.0.0.1:3845/mcp when Dev Mode is enabled in the desktop app. Useful for org/enterprise locked-down environments.",
        "setup": "Figma Desktop → open Design file → Dev Mode (Shift+D) → Enable desktop MCP server",
        "docs": "https://developers.figma.com/docs/figma-mcp-server/",
        "github": None,
        "endpoint": "http://127.0.0.1:3845/mcp",
        "combine": "Same pipeline as remote; prefer remote unless policy forces desktop.",
    },
    {
        "id": "figbloxui",
        "name": "FigBloxUI (Figma → Roblox plugin)",
        "tier": "recommended",
        "category": "design",
        "license": "Commercial (trial + paid)",
        "why": "High-fidelity Figma frame → native Roblox instances (UIListLayout, UICorner, UIStroke, images). AI-agent send support.",
        "setup": "Install Figma community plugin + Studio plugin; link Roblox account",
        "docs": "https://figbloxui.dev/",
        "github": None,
        "combine": "Agent designs/refines in Figma via MCP, then FigBloxUI (or skill+Studio MCP) materializes the tree in Studio.",
    },
    {
        "id": "uilint",
        "name": "UILint (Figma ↔ Roblox + MCP)",
        "tier": "optional",
        "category": "design",
        "license": "Commercial (free tier limited)",
        "why": "Smart Sync, lint, agent MCP import of Figma frames into Studio with review/fix.",
        "setup": "UILint Figma plugin Agent mode + Studio plugin + paid plan for agent MCP",
        "docs": "https://uilint.dev/docs/agents",
        "github": None,
        "combine": "Alternative materializer when you want agent-driven import with lint rules.",
    },
]



def list_integrations(tier: str | None = None) -> list[dict[str, Any]]:
    if not tier:
        return list(INTEGRATIONS)
    t = tier.lower().strip()
    return [i for i in INTEGRATIONS if i.get("tier") == t]


def recommended_stack() -> dict[str, Any]:
    """Neural Stack — the 2026 researched combination that makes Citadel agents significantly smarter."""
    return {
        "ok": True,
        "product": "Citadel Engine",
        "version": _app_version(),
        "codename": "Neural Stack",
        "core": [
            f"Citadel Engine {_app_version()} (direct CDP browser, dual agents, 60+ skills, no extension)",
            "Roblox Studio built-in MCP (scripts, Luau, playtest, screenshots, input)",
        ],
        "neural_layer": [
            "Context7 — live library docs (kills stale API hallucinations)",
            "Official GitHub MCP — PRs, Actions, code search",
            "Microsoft Playwright MCP — structured browser automation",
            "Mem0 — persistent cross-session project memory",
        ],
        "studio_depth": [
            "Chrrxs robloxstudio-mcp or EL4CTEO rbx-studio-mcp (deeper live debugging)",
            "Rojo (file-based Script Sync)",
        ],
        "design_layer": [
            "Figma Dev Mode MCP (remote https://mcp.figma.com/mcp) — read + write design",
            "Citadel skill: figma-to-roblox-ui (Scale-only, UICorner/UIStroke rules)",
            "FigBloxUI or Studio MCP execute_luau to materialize GuiObjects",
        ],
        "optional_boosters": [
            "SuperbulletAI marketplace systems",
            "RoCode visual agent",
            "UILint agent MCP import",
        ],
        "ide_hosts": ["Cursor", "Claude Code", "Codex CLI", "Gemini CLI", "Antigravity"],
        "why_this_stack": (
            "Citadel already owns dual-provider orchestration + Roblox connectivity. "
            "Context7 + GitHub MCP + Playwright give the agents current knowledge, "
            "repo power, and reliable browser control. Memory keeps long projects coherent."
        ),
        "integrations": list_integrations(),
    }


def export_mcp_json(include: list[str] | None = None) -> dict[str, Any]:
    """Export a starter MCP config fragment for Cursor / Claude Desktop (Neural Stack).

    Does not invent binary paths for StudioMCP.exe (machine-specific).
    """
    want = set(include or ["playwright-mcp", "chrrxs-robloxstudio-mcp", "context7", "github-mcp", "figma-mcp"])
    servers: dict[str, Any] = {}
    if "playwright-mcp" in want:
        servers["playwright"] = {
            "command": "npx",
            "args": ["-y", "@playwright/mcp@latest"],
        }
    if "chrrxs-robloxstudio-mcp" in want:
        servers["robloxstudio-community"] = {
            "command": "npx",
            "args": ["-y", "@chrrxs/robloxstudio-mcp@latest"],
        }
    if "el4cteo-rbx-studio-mcp" in want:
        servers["rbx-studio-mcp"] = {
            "command": "npx",
            "args": ["-y", "@el4cteo/rbx-studio-mcp"],
        }
    if "context7" in want:
        servers["context7"] = {
            "command": "npx",
            "args": ["-y", "@upstash/context7-mcp@latest"],
        }
    if "github-mcp" in want:
        servers["github"] = {
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-github"],
            "_comment": "Set GITHUB_PERSONAL_ACCESS_TOKEN env, or use the hosted remote GitHub MCP with OAuth",
        }
    if "figma-mcp" in want:
        servers["figma"] = {
            "url": "https://mcp.figma.com/mcp",
            "_transport": "http",
            "_comment": "Official Figma remote MCP. Authenticate via OAuth in Cursor/Claude Code. No local binary.",
        }
    if "figma-desktop-mcp" in want:
        servers["figma-desktop"] = {
            "url": "http://127.0.0.1:3845/mcp",
            "_transport": "http",
            "_comment": "Requires Figma Desktop Dev Mode MCP enabled.",
        }
    # Official Studio MCP must be pointed at local StudioMCP.exe by the user
    servers["roblox-studio-builtin"] = {
        "command": "REPLACE_WITH_StudioMCP_exe_path",
        "args": ["--stdio"],
        "_comment": "Windows: %LOCALAPPDATA%\\Roblox\\Versions\\<version>\\StudioMCP.exe",
    }
    return {
        "ok": True,
        "format": "mcpServers",
        "product": "Citadel Engine Neural Stack",
        "version": _app_version(),
        "mcpServers": servers,
        "note": "Paste under mcpServers in Claude Desktop / Cursor MCP settings. Fix StudioMCP path. Add GITHUB_PERSONAL_ACCESS_TOKEN for GitHub MCP. Figma uses OAuth on first connect (https://mcp.figma.com/mcp).",
    }
