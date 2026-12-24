# Citadel Engine — Design Notes

## Figma

- File: [Citadel Engine — Application Design System](https://www.figma.com/design/nl8PdoiyRymGbOAmfjmw8D)
- Pages started: Project Overview (color tokens, mission copy)
- Direction: dark gray / black technical HUD; restrained instrumentation, not game overlay

## CRT startup (implemented in app)

Source: `app_ui/crt-startup.js` + `app_ui/crt-startup.css`

Phases (approx total ~2.8s):
1. line
2. expand
3. stabilize
4. reveal (logo + wordmark)
5. exit → live UI

- Original implementation; does **not** embed third-party video
- Reference loading video (if present in session attachments) is visual inspiration only
- Skip: Escape / Enter / Space / click; `localStorage citadel.skipStartup=1`; `prefers-reduced-motion`

## Launcher

- Primary: `CitadelEngine.vbs` (pythonw, window style 0)
- Fallback: `start_app.bat` / `CitadelEngine.cmd`
- Looks for `launch_desktop.py` + `app.py` next to the VBS

## Vecteezy

HUD element pack supplied for optional decorative framing / corners / progress motifs.
Read the included Vecteezy license before shipping derived assets. Prefer original CSS/SVG over embedding the full JPG collage.
