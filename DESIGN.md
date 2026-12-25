# Citadel Engine — Design Notes

## Desktop window (no WebView2)

The app must start on a clean Windows machine with nothing but Python
installed. That rules out the Microsoft Edge **WebView2 Runtime**, which is a
separate ~130 MB system component.

`desktop_window.py` owns the window and picks the first strategy that works:

1. **`qt`** — a real embedded window rendered by the Chromium that ships
   inside the `PyQt6-WebEngine` wheel. No separate runtime, no Edge, no
   Chrome, no WebView2.
2. **`browser`** — the operating system's default browser. Always available,
   requires no extra software, and is the guaranteed fallback.
3. **`none`** — headless. The UI is still served on `127.0.0.1` and can be
   opened by hand.

`auto` (the default) tries `qt` first and falls back to `browser`. The engine
never fails to start because a window runtime is missing, and the mode can be
changed at runtime from *Settings → Window mode* or with `--window=`.

The embedded window and the system tray share one `QApplication`
(`desktop_window.ensure_qapplication()`), so both can be shown at once.

## UI module loading

Every stylesheet and script under `app_ui/` is declared exactly once in
`app_ui/index.html`, with the `id` attributes that the legacy bootstrap shims
(`citadel.js`, `citadel-branding.js`) look for. The shims therefore become
no-ops instead of loading a second copy of every module.

`patch_static_routes.py` stays as a compatibility net for custom
`index.html` files, and `ui_static.try_serve_ui_static()` serves any other
file under `app_ui/` so a stylesheet can never 404.

## Figma status (important)

- Working file (created earlier): https://www.figma.com/design/nl8PdoiyRymGbOAmfjmw8D
- Luma redesign reference (user-supplied, **not accessible** to the connected Figma account `ultrakillplayer`):
  https://www.figma.com/design/rBAY8eqiyyGNJ6Qm28kbY5/Luma-Infinite-Castle-%E2%80%94-Desktop-App-Redesign
- **Share that Luma file** with the connected Figma user, or paste a duplicate into the team, before agent edits can land there.
- Starter plan MCP rate limit may block further Figma tool calls until reset / upgrade:
  https://www.figma.com/files/team/1687103190904450559/all-projects?upgrade=mcp_rate_limit_paywall

## Direction

- App name: **Citadel Engine** (not Luma)
- Palette: black / charcoal / cool gray HUD (no green-gold live-build clone)
- Mood: restrained technical instrumentation, not game overlay chrome

## Screens implemented in the live app (code)

These match the intended Figma frames and already run in the VBS app:

### 1. Sculta Live 3D Studio (`app_ui/sculta-studio.js`)

- Fullscreen studio overlay from **VIEW SCULTA STUDIO** / engine card
- Orbit viewport (drag), zoom (scroll), auto-rotate, wireframe
- Model stats, live build log, recent exports, Quick Live Build presets
- Shows geometry the agent / user builds (procedural stand-ins for OBJ exports)

### 2. OpenSidian Studio graph (`app_ui/opensidian-graph.js`)

- Opened from **OPEN OPENSIDIAN STUDIO** / OpenSidian engine card
- Force-directed graph: notes, systems, tasks, agents
- Click a node → side panel lists **what connects to what** and link kinds

### 3. CRT / cinematic startup

- `crt-startup.js` + optional `app_ui/media/citadel-cinematic-intro.mp4`

## When Figma is writable again

Rebuild these three frames in the Citadel design file using the same black/gray tokens, then sync tokens into `citadel-engine-theme.css`.
