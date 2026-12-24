# Citadel Engine 1.2.0

Local AI command center for **Roblox Studio**.

## Run on Windows (primary)

1. Extract the portable ZIP completely (do not run from inside the ZIP).
2. Install **Python 3.11+** and tick **Add python.exe to PATH**.
3. Double-click **`CitadelEngine.vbs`** (no console window).
4. Optional: place your cinematic intro at `app_ui/media/citadel-cinematic-intro.mp4` — it plays fullscreen on open, then the main UI appears. Click or press Esc to skip.

Fallback launchers: `CitadelEngine.cmd` or `start_app.bat` (both use `launch_desktop.py`).

## Features

- **Cinematic startup** — black/gray circuit-castle intro video, then main UI
- **Direct browser** — Claude / ChatGPT via CDP (no extension)
- **Dual agents** — Architect + Builder
- **Studio MCP bridge** — scripts, Luau, playtest, hierarchy
- **Skills** — Luau, UI, networking, Figma → Roblox UI, and more
- **Neural Stack** — Figma / Context7 / GitHub / Playwright export for Cursor

## Direct browser

1. Start Citadel Engine  
2. Mission Control → pick providers → launch  
3. Or use **Open Claude / Open ChatGPT** on the home banner  

## Design

Figma design system: https://www.figma.com/design/nl8PdoiyRymGbOAmfjmw8D  
See `DESIGN.md`.

## License

GPL-3.0-or-later. Third-party services keep their own terms.
