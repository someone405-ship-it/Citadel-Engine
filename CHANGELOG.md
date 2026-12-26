# Changelog

## 2.4.0

- **Built-in Voice Studio** (`voice_studio.py`, 🎙 panel) — original-code
  speech studio with three engine backends, auto-selected: **Piper**
  (offline neural; drop `.onnx` voices into `AudioLab/Voices`), **Edge TTS**
  (`pip install edge-tts`), and the **system voice** (Windows SAPI, macOS
  `say`, Linux espeak-ng/festival/flite). Character presets (Narrator,
  Goblin, Villain, Robot, Kid…), rate/pitch controls, and
  **describe-a-voice** ("fast squeaky goblin" → matching preset).
- **Make your own audio** — microphone recording (MediaRecorder) and file
  import land in the same parts library as TTS output: play, rename, tag
  (VO/NPC/SFX/Music/System), delete.
- **Batch narration** — one line = one part, numbered, for stories/quests.
- **AI-accessible** — `citadel_voice_list_engines`, `citadel_voice_generate`
  (text or lines, preset/voice/engine/rate/pitch, `actor` name) and
  `citadel_voice_list_parts` MCP tools, so OpenCode/browser agents (e.g.
  Antigravity via MCP) can create audio parts themselves.
- **Named activity log** — every generate/batch/record/import/rename/tag/
  delete/design action writes a journal line naming the part, engine,
  voice, word count and duration (e.g. "🎙 generated part 'GoblinWarning' —
  🤖 AI (antigravity) · system (goblin) · 3 words…"), shown live in the
  panel and in AI Preview activity.
- New badge "Smooth Talker" for the first voice part. Version 2.4.0.

Feature ideas were gathered from the upstream VoiceStudio project
(AGPL-3.0); no upstream code, models or binaries are included — see
REBRAND-NOTES.md.

## 2.3.0

- **Builder Badges** — 17 achievements (First Forge, Master Smith, Production
  Line, Token Spender, Panel Explorer, Secret Keeper…) with confetti toasts,
  a badge case in Advanced Hub, and a Konami-code easter egg.
- **UI sound synth** — click blips, task chimes, forge sparkles and badge
  fanfares generated live with WebAudio (zero audio files), toggle in Advanced Hub.
- **Forge Daily Challenge** — `GET /api/forge/daily`: deterministic quest +
  palette + zones + title + loot-luck combo for the date, weekday-scaled
  difficulty, plus a rotating dev tip. Daily card on the Dashboard strip and
  a 🎲 button in the Forge.
- **Forge → Vault** — save any generated result straight into OpenSidian as a note.
- **Studio snapshots in AI Preview** — capture the Studio viewport into a
  click-to-download gallery (also from Advanced Hub).
- **Session report export** — `GET /api/report/session` builds a Markdown
  report (task, activity, Sculta projects, vault stats, Studio/OpenCode,
  badges); 📄 Export in AI Preview downloads it.
- **Capture to vault** — clipboard (or paste prompt) saved as a dated
  OpenSidian note from AI Preview.
- **Dashboard usage chart** — 7-day AI token spark-bars next to the KPIs.

## 2.2.0

- **OpenCode AI connects both ways** — new OpenCode panel + `opencode_bridge.py`:
  health/binary discovery for a local `opencode serve`, Start/Stop the server
  from the panel, sessions, chat with Build/Plan/Ask modes, a Think depth
  selector, image attach (file/paste), animated thinking with Cancel, and a
  usage readout. One-click merge-safe install writes Citadel's MCP server
  (`citadel_mcp_server.py`) and the Roblox Studio MCP server into your
  `opencode.json` (backup kept, your other servers untouched).
- **Wait for Roblox Studio MCP** — `POST /api/studio/wait` blocks until Studio
  and its MCP port answer (with a plain-language hint on timeout); buttons in
  the OpenCode panel, Connection Doctor flow, AI Preview and the welcome tour.
- **AI Preview drawer** — live view of what agents are building: Sculta
  (built-in 3D) projects with instant script preview, an OpenSidian
  connection graph (notes, Luau script modules, missing links) where every
  node shows its purpose/frontmatter description, tags and neighbours, plus
  live activity, current task and Studio status. Polls every 3s while open.
- **Vault connections API** — `GET /api/vault/connections` (`citadel_graph.py`):
  frontmatter purpose, wikilink edges, "uses module" edges, dangling-link nodes.
- **Thinking animation + usage** — richer local-model thinking steps,
  OpenCode thinking indicator with elapsed time, per-day token counter
  (Dashboard strip) and a "Task completed" banner.
- **Welcome tour** — 5-step first-run walkthrough with live Studio check;
  replay from Advanced Hub.
- **Looks** — aurora panel borders, rainbow composer, preview/tour styling,
  custom scrollbars, optional snow theme toggle (Advanced Hub).
- **Template search** — filter Game Templates by title/genre/focus.
- **Update check** — `GET /api/update/check` compares VERSION with the latest
  GitHub release (downloads nothing).
- Ideas adapted (own implementations) from the ZeroScript-Free v2.3.0 release
  notes: Build/Plan/Ask + Think slider, image context, usage dashboard,
  welcome tutorial, task-completed banner, reasoning animation, update check.
  Blender itself was NOT duplicated — Sculta already covers built-in 3D.

## 2.1.0

- **Citadel Forge** — new seeded procedural generators (`citadel_forge.py`):
  harmonious palettes with swatch preview, quest briefs, weighted loot
  tables, wave + economy difficulty curves, zone names, budget-built enemy
  archetypes, game-title ideas. `GET /api/forge/catalog`,
  `POST /api/forge/generate`. Same seed = same output, every run.
- **Deep health** — `GET /api/health/deep` (`citadel_health.py`): Python,
  required files, VERSION, UI asset sanity, disk space, loopback bind,
  cinematic-intro presence, skills count, optional Ollama/LM Studio probes.
- **Real panels** — dashboard, game templates, knowledge vault, memory
  vault, skill health, unified modules and connection doctor were empty
  stubs (`{ready:true}`); they are now working panels wired to their APIs.
- **Boot & animation fixes** — splash minimum 5.0s → 1.5s (failsafe 4s,
  click-to-skip, `<noscript>` fallback); cinematic intro probes first and
  finishes instantly when no video is installed (6s hard cap, Skip button);
  background VFX is now a reduced-motion-aware animated aurora that pauses
  when the tab is hidden.
- **New engines** — Citadel Forge (integrated), Defold, Construct 3 and
  Bevy (launch). Env vars are now `CITADEL_*` (legacy `LUMA_*`/`ZS_*`
  aliases still honoured for upgrades).
- **Original-code rebrand** — every legacy-branded file rewritten/
  renamed to Citadel Engine identifiers (`ce-splash`, `CitadelWorkspace`,
  `CE_LOGOS`, skill-playbook headings, launcher/docs). Removed the copied
  obfuscation block from `citadel_kit.py`. Boundaries and kept third-party
  licences are documented in `REBRAND-NOTES.md`; enforced by
  `tests/test_rebrand.py`.
- **Dev preview** — `preview_server.py` serves the real backend UI on
  0.0.0.0 for live preview while the backend itself stays loopback-only.
- Version unified at 2.1.0 (VERSION file, app, branding, selftest).

## 2.0.0

- App version follows the VERSION file (desktop launch + branding)
- HTTP patches bind AppHandler directly
- Local effort presets pass temperature and num_predict into Ollama
- Auto-train condition is explicit
- Startup HTML injects owner bubble, agent bar, local chat, Advanced Hub, hotkeys
- Advanced Hub no longer sits on top of the owner bubble
- Local Chat shows auto-train results
- Package gate includes local chat, hub, and capability bridge

## 1.3.0

- Advanced Hub, capability bridge, continuous runtime, polyglot skills

## 1.2.4

- Agent bar Single/Dual, package selftest, version sync
