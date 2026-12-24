# Citadel Engine 1.2.0

Local AI command center for **Roblox Studio**.

## Features

- **Direct browser** — opens Claude / ChatGPT (and other providers) via CDP; no extension required
- **Dual agents** — Architect + Builder orchestration
- **Studio MCP bridge** — scripts, Luau, playtest, hierarchy (28 tools catalogued)
- **Skills** — Luau, UI, networking, monetization, Figma → Roblox UI, and more
- **Neural Stack** — Figma MCP, Context7, GitHub MCP, Playwright (export ready for Cursor / Claude Code)
- **Desktop launch** — `CitadelEngine.vbs` (pythonw, no console) modeled on a clean standalone contract
- **CRT startup** — original TV power-on animation (CSS/JS); skip with Escape / click; respects reduced motion

## Run (portable / source)

1. Extract the full folder (do not run from inside a ZIP).
2. Install **Python 3.11+** and ensure it is on PATH.
3. Double-click **`CitadelEngine.vbs`** (preferred) or `CitadelEngine.cmd`.
4. A dedicated app window opens the local UI. Use **Install** in-app for Start Menu / Apps list entries.

Requires Edge WebView2 or a Chromium browser for app chrome. Chrome or Edge recommended for direct tab launch.

## Direct browser (no extension)

1. Start Citadel Engine  
2. Mission Control → pick Architect / Builder providers → launch  
3. Or use **Open Claude / Open ChatGPT** on the home connection banner  

## Figma design source

Application design system (foundations + overview) lives in the connected Figma workspace:

**Citadel Engine — Application Design System**  
https://www.figma.com/design/nl8PdoiyRymGbOAmfjmw8D

Implement tokens (bg-0…bg-2, border, text, muted, accent, status colors) and components from that file into `app_ui/`.

## Figma → Roblox UI

1. Connect official Figma MCP (`https://mcp.figma.com/mcp`) in Cursor or Claude Code (OAuth)  
2. Enable Studio MCP in Roblox Studio  
3. Use skill `skills/figma-to-roblox-ui.md`  

## Build Windows release

Push to GitHub and run **Actions → Build Windows Release**, or tag `v*`.

Primary artifact: `Citadel-Engine-portable.zip` with **`CitadelEngine.vbs`** as the launcher (not a frozen .exe in the current workflow).

## License

GPL-3.0-or-later. Third-party services keep their own terms. Vecteezy HUD reference assets: see license PDF bundled with any derived decorative elements; do not redistribute the raw EPS beyond license terms.
