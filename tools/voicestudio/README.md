# VoiceStudio companion (Citadel Engine)

Citadel integrates **VoiceStudio** the same way it integrates Sculta / OpenSidian:
as a **companion product**, not by vendoring the entire upstream tree.

| Item | Value |
|------|--------|
| Upstream | https://github.com/debpalash/VoiceStudio (AGPL-3.0) |
| Site / installs | https://voicestudio.sh |
| Local API | `http://127.0.0.1:3900` |
| MCP | `http://127.0.0.1:3900/mcp/` |
| Citadel bridge | `voice_studio_bridge.py` |

## Why not copy every upstream file?

VoiceStudio is a large Electron + Python stack (thousands of files, model downloads).
Bundling it inside Citadel would:
- blow up the release zip massively,
- pull **AGPL-3.0** obligations onto the combined distribution,
- break on every upstream release.

Your private `VoiceStudio-Private` repo is currently a stub README only.
Install the official VoiceStudio app, then use Citadel’s **Voice Studio** button.

## Setup

1. Install VoiceStudio from https://voicestudio.sh
2. Open it once (models may download).
3. In Citadel, open **Voice Studio** in the sidebar (same row as OpenSidian / Sculta).
4. Status should show **API online**. AI tools can then call speech + SFX.

Optional: set `CITADEL_VOICESTUDIO` to the full path of `VoiceStudio.exe`.

## AI / MCP tools (via Citadel)

- `voicestudio_status` — is the app up?
- `voicestudio_launch` — start the desktop app
- `voicestudio_generate_speech` — TTS → workspace file
- `voicestudio_generate_sfx` — Foley-style SFX via VoiceStudio for game audio

Outputs land in the Citadel workspace folder `VoiceStudio-Output/`.
