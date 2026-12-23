# Citadel Engine 1.0.0

Local AI command center for **Roblox Studio**.

## Features

- **Direct browser** — opens Claude / ChatGPT (and other providers) via CDP; no extension required
- **Dual agents** — Architect + Builder orchestration
- **Studio MCP bridge** — scripts, Luau, playtest, hierarchy
- **60+ skills** — Luau, UI, networking, monetization, Figma → Roblox UI, and more
- **Neural Stack** — Figma MCP, Context7, GitHub MCP, Playwright (export ready for Cursor / Claude Code)
- **Windows EXE** — GitHub Actions builds `CitadelEngine.exe` + portable ZIP

## Run (source)

```bat
CitadelEngine.cmd
```

Requires Python 3.11+ and Edge WebView2. Chrome or Edge recommended for direct tab launch.

## Direct browser (no extension)

1. Start Citadel Engine  
2. Mission Control → pick Architect / Builder providers → launch  
3. Or use **Open Claude / Open ChatGPT** on the home connection banner  

## Figma → Roblox UI

1. Connect official Figma MCP (`https://mcp.figma.com/mcp`) in Cursor or Claude Code (OAuth)  
2. Enable Studio MCP in Roblox Studio  
3. Use skill `skills/figma-to-roblox-ui.md`  

## Build Windows release

Push to GitHub and run **Actions → Build Windows Release**, or tag `v1.0.0`.

## License

GPL-3.0-or-later. Third-party services keep their own terms.
