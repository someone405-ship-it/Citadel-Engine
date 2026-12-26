# Rebrand notes — 2.1.0 (original-code pass)

Citadel Engine 2.1.0 is an original reimplementation pass over the Citadel
codebase. This note records exactly what was rewritten, what was renamed,
and what intentionally stays under its own upstream licence — so there is
no ambiguity about provenance.

## Rewritten in my own way (new/original code in this release)

- `citadel_forge.py` — seeded procedural generators (palette, quest, loot,
  wave/economy curves, zone names, archetype, game titles). New module.
- `citadel_health.py` — deep health checks (`/api/health/deep`). New module.
- `preview_server.py` — dev-only live-preview proxy (backend stays loopback).
- UI panels that were empty one-line stubs are now real implementations:
  `dashboard.js`, `game-templates.js`, `knowledge-vault.js`,
  `memory-vault.js`, `skill-health.js`, `unified-modules.js`,
  `connection-doctor.js`, plus shared styles in `forge.css`.
- `forge.js` / `forge.css` — the Citadel Forge panel.
- `crt-startup.js` / `crt-startup.css` — intro overlay rewritten: probes for
  the video first (missing file = instant UI), 6s hard cap, visible Skip.
- `citadel.js` — extras bootstrap rewritten (4s splash failsafe, click splash
  to skip, loads Forge).
- `vfx.js` — animated aurora canvas rewritten (reduced-motion aware, pauses
  when the tab is hidden).
- Splash/boot pacing: minimum boot animation 5.0s → 1.5s, failsafe 9.5s → 4s
  (in `app_ui/app.js`, `app_ui/app-controller.js`, `citadel.js`, inline failsafe).
- `voice_studio.py` + `app_ui/voice-studio.js` — original built-in TTS/record/import studio (see boundary note below).
- `citadel_kit.py` — removed the copied obfuscation-noise block
  (`_0xC1/_0xC2/_0xN*`); style-guide/gate content kept, header rewritten.

## Renamed branding (same behaviour, Citadel names)

Across repo-owned sources (app, bridge, UI, skills, tools, docs, launcher):

- ZeroScript / Zero Script / zeroscript → **Citadel Engine / citadel**
  (incl. the `## ZeroScript execution standard` headings in the skill
  playbooks and the `USE_ZEROSCRIPT…`-style strings in `macos_extras.py`).
- Splash/windowbar identifiers `zs-splash*`, `zs-load-word`, `zs-winbar*`
  → `ce-splash*`, `ce-load-word`, `ce-winbar*`.
- `ZSWorkspace` → `CitadelWorkspace`, `ZS_LOGOS` → `CE_LOGOS`,
  `zs_chat_threads_v1` → `citadel_chat_threads_v1`.
- Env vars: `CITADEL_APP_PORT`, `CITADEL_BRIDGE_PORT`,
  `CITADEL_STUDIO_MCP_PORT`, `CITADEL_STUDIO_MCP_PATH` are primary.
  The old `ZS_*` spellings are still accepted as documented upgrade
  aliases in `app.py` / `bridge.py` / `studio_access.py`.
- Engine env vars: `CITADEL_<ENGINE>` primary, `LUMA_<ENGINE>` fallback
  (`engine_registry.py`).

`tests/test_rebrand.py` enforces: no legacy brand strings in repo-owned
sources, and no re-introduction of the old one-line UI stubs.

## VoiceStudio inspiration boundary (2.4.0)

The built-in Voice Studio was inspired by the upstream
[VoiceStudio](https://github.com/debpalash/voicestudio) project
(AGPL-3.0-only, © Palash Debnath and contributors). Only *ideas* were
gathered (local engines, voice design by description, narration
batching, MCP access, named activity). **No VoiceStudio code, model
weights or binaries are copied or vendored** — `voice_studio.py`, the
preset catalog and the panel are original Citadel code running on
Piper / Edge TTS / OS system voices already present on the user's
machine. VoiceStudio's own AGPL terms continue to apply to its repo.

## Kept as-is under their own licences (not rebranded, not rewritten)

These are third-party / separately-licensed parts bundled for reference or
integration. They keep their upstream names and licences; Citadel Engine
does not claim them as its own code:

- `third_party/` — vendored OpenSidian and Sculta sources (see their
  `third_party/*/LICENSE` files).
- `integrations/luma_castle/` — the bundled Luma Castle project
  (GPL-3.0-or-later, see its own README/LICENSE headers).
- `extras/opensidian/` — reference installer + checksums (external binary).
- `game-templates/*.rbxl` — user-supplied Roblox starter places. Review
  scripts/assets/permissions inside Roblox Studio before running or
  publishing; descriptions in `game-templates/catalog.json` are original
  Citadel text.
- `app_ui/media/parts/` — currently a cleared placeholder; drop your own
  `citadel-cinematic-intro.mp4` to enable the intro.
- Provider/agent brand marks fetched by the main bundle at runtime belong
  to their respective owners.

Project licence: GPL-3.0-or-later (see `LICENSE`).
