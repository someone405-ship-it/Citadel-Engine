# Citadel Engine 1.0.0

Local AI command center for **Roblox Studio**.

## Features

- **Direct browser** — opens Claude / ChatGPT via CDP; no extension required
- **Dual agents** — Architect + Builder orchestration
- **Studio MCP bridge** — scripts, Luau, playtest, hierarchy
- **60+ skills** — Luau, UI, networking, Figma → Roblox UI, and more
- **Neural Stack** — Figma MCP, Context7, GitHub MCP, Playwright
- **Windows EXE** — GitHub Actions builds `CitadelEngine.exe` + portable ZIP

## Run (source)

```bat
CitadelEngine.cmd
```

Requires Python 3.11+ and Edge WebView2.

## Direct browser (no extension)

1. Start Citadel Engine
2. Mission Control → pick Architect / Builder providers → launch
3. Or use **Open Claude / Open ChatGPT** on the home connection banner

## Figma → Roblox UI

1. Connect official Figma MCP (`https://mcp.figma.com/mcp`) in Cursor or Claude Code (OAuth)
2. Enable Studio MCP in Roblox Studio
3. Use skill `skills/figma-to-roblox-ui.md`

## Build Windows release

Actions → **Build Windows Release** → Run workflow, or tag `v1.0.0`.

## License

GPL-3.0-or-later.
