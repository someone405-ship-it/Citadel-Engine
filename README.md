# Citadel Engine 1.2.0

Local AI command center for **Roblox Studio**.

## Features

- **Direct browser** — opens Claude / ChatGPT (and other providers) via CDP; no extension required
- **Dual agents** — Architect + Builder orchestration
- **Studio MCP bridge** — scripts, Luau, playtest, hierarchy
- **Skill library** — Luau, UI, networking, monetization, Figma → Roblox UI, and more
- **Sculta + OpenSidian** — bundled beside the Windows EXE in the portable ZIP
- **Neural Stack** — Figma MCP, Context7, GitHub MCP, Playwright (export ready for Cursor / Claude Code)
- **Windows EXE** — GitHub Actions builds `CitadelEngine.exe` + portable ZIP

## Run (Windows desktop release)

1. Download **Citadel-Engine-portable.zip** from [Releases](../../releases) (expect ~100 MB, not ~12 MB).
2. **Extract the whole ZIP** to a folder (do not run the EXE from inside the ZIP viewer).
3. Install [Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/) if Windows does not already have it.
4. Double-click **`CitadelEngine.exe`** (or `CitadelEngine.cmd`, which launches the EXE when present).
5. If nothing appears, open `logs\app_error.log` next to the EXE and read the MessageBox error.

The folder should contain `CitadelEngine.exe`, `_internal\`, `app_ui\`, `skills\`, `tools\sculta\`, and `extras\opensidian\`.

## Run (source)

```bat
CitadelEngine.cmd
```

Requires Python 3.11+, `pip install -r requirements-desktop.txt`, and Edge WebView2. Chrome or Edge recommended for direct tab launch.

## Direct browser (no extension)

1. Start Citadel Engine  
2. Mission Control → pick Architect / Builder providers → launch  
3. Or use **Open Claude / Open ChatGPT** on the home connection banner  

## Figma → Roblox UI

1. Connect official Figma MCP (`https://mcp.figma.com/mcp`) in Cursor or Claude Code (OAuth)  
2. Enable Studio MCP in Roblox Studio  
3. Use skill `skills/figma-to-roblox-ui.md`  

## Build Windows release

Actions → **Build Windows Release**, or tag `v*`.

## License

GPL-3.0-or-later. Third-party services keep their own terms.
