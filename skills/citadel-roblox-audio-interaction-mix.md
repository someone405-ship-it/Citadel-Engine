---
id: "roblox-audio-interaction-mix"
name: "Roblox audio interaction and mix"
category: "Roblox Engineering"
tagline: "When adding spatial audio, UI feedback, ambience or combat mix."
description: "When adding spatial audio, UI feedback, ambience or combat mix."
keywords: "roblox, audio, interaction, mix"
mode: "always"
enabled: true
builtin: true
---

# Roblox audio interaction and mix

## Trigger
When adding spatial audio, UI feedback, ambience or combat mix.

## Required inputs
- Current task, acceptance criteria and owner constraints.
- Relevant project source, runtime state and matching Obsidian notes.
- Required permissions, provider/tool availability and target environment.

## Procedure
1. Read the current Citadel task, dashboard and live `Vault-Index.md`; refresh the vault index before resuming work.
2. Search the exact task subject and read the full relevant notes. Inspect the current code/config/runtime before proposing changes.
3. Define priority groups; use spatial settings intentionally; duck competing layers; normalize loudness; pool and stop transient sounds; support subtitles/visual cues for important audio events.
4. Implement in small, reversible steps. Keep changes inside the assigned project area and communicate ownership through the shared task/handoff.
5. Validate with narrow tests first, then the relevant regression suite. Record exact commands, outputs and environment limitations.
6. Save a dated Obsidian note with task ID, sources, decisions, changed paths, evidence, risks and next step. Update agent/task status and refresh the vault index.

## Acceptance gates
- No runaway loops; lifecycle cleanup verified; critical cues have non-audio alternative; mix remains intelligible under load.
- No unrelated source files or user data are changed.
- Every material claim is traceable to code, a test, a source note or an observed runtime result.

## Security and failure handling
- Do not use unlicensed music/audio. Avoid sudden extreme loudness.
- If a required tool or environment is unavailable, stop that branch safely, record it as BLOCKED, and do not invent a successful result.
- Preserve the last known-good artifact and explain how to roll back. Never expose credentials, tokens, cookies or secrets in notes or logs.
