# Citadel Engine 2.4.0

Local AI command center for **Roblox Studio** — cloud agents, local Ollama models, Sculta, OpenSidian, skills, and self-train memory.

## Run (Windows)

1. Extract the portable ZIP completely.
2. Install **Python 3.11+** (Add to PATH).
3. Double-click **`CitadelEngine.vbs`**.
4. Optional cinematic intro, then main UI.

Dev live preview (any OS): `python preview_server.py` then open the printed
`http://0.0.0.0:4173` URL. The backend itself stays loopback-only.

For Local Chat: install [Ollama](https://ollama.com), then Pull **Qwen2.5-Coder 1.5B** inside the app.

## Highlights (2.4.0)

- **🎙 Built-in Voice Studio** — Piper/Edge/system TTS, character presets,
  describe-a-voice, batch narration, mic record + import; AI agents create
  parts via MCP tools and every action is logged by part name
- **🎲 Daily Challenge + Forge→Vault** — a deterministic build brief every day
- **🏆 Builder Badges, synthesized UI sounds, Studio snapshots, session report export, clipboard→vault capture** — the surprise layer
- **OpenCode AI** — local `opencode serve` agent panel (Build/Plan/Ask, Think
  depth, image attach); one-click install of Citadel + Roblox Studio MCP into
  `opencode.json` so OpenCode can drive Studio, vault and Sculta
- **AI Preview** — live Sculta builds + OpenSidian connection graph with each
  note/script's purpose, tags and neighbours
- **Wait for Studio MCP** — agents block until Roblox Studio answers, with a
  clear hint when it doesn't
- **Welcome tour, thinking animations, token counter, update check**
- **Citadel Forge** — seeded generators: palettes, quests, loot tables,
  wave/economy curves, zone names, archetypes, title ideas (`/api/forge/*`)
- **Deep Health** — `/api/health/deep` one-shot diagnostics for the Doctor panel
- **Working vault panels** — Dashboard, Game Templates, Knowledge, Memory,
  Skill Health, Unified Modules, Connection Doctor (left sidebar buttons)
- **New engines** — Forge (integrated), Defold, Construct 3, Bevy launch
- **Faster boot** — 1.5s splash, click-to-skip, instant open when no intro video
- **Original-code codebase** — see `REBRAND-NOTES.md`

- **Advanced Hub** — floating button to every feature + diagnostics
- **Single / Dual / Local** agent modes
- **Effort** Low to Max + **Continuous / Debug / Research** loops
- **Self-train** skill library (`data/local_memory/`)
- **Polyglot** language packs (Luau, Python, C++, JS/TS)
- **Sculta Live 3D** + **OpenSidian** graph
- **Capability bridge** `/api/capabilities` + `/api/diagnostics/ping`
- Direct browser CDP (Claude / ChatGPT)

## License

GPL-3.0-or-later.
