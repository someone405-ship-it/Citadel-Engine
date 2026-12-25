# Citadel Engine — Design Notes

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
