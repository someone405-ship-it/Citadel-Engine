# Changelog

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
