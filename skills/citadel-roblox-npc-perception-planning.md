---
id: "roblox-npc-perception-planning"
name: "Roblox NPC perception and planning"
category: "Roblox Engineering"
tagline: "When building advanced NPC navigation, threat selection, squad behavior or contextual reactions."
description: "When building advanced NPC navigation, threat selection, squad behavior or contextual reactions."
keywords: "roblox, npc, perception, planning"
mode: "always"
enabled: true
builtin: true
---

# Roblox NPC perception and planning

## Trigger
When building advanced NPC navigation, threat selection, squad behavior or contextual reactions.

## Required inputs
- Current task, acceptance criteria and owner constraints.
- Relevant project source, runtime state and matching Obsidian notes.
- Required permissions, provider/tool availability and target environment.

## Procedure
1. Read the current Citadel task, dashboard and live `Vault-Index.md`; refresh the vault index before resuming work.
2. Search the exact task subject and read the full relevant notes. Inspect the current code/config/runtime before proposing changes.
3. Separate sensing, memory, goal selection and action execution; throttle perception; use utility scoring; add path failure recovery; store bounded short-term memory; test crowded/blocked maps.
4. Implement in small, reversible steps. Keep changes inside the assigned project area and communicate ownership through the shared task/handoff.
5. Validate with narrow tests first, then the relevant regression suite. Record exact commands, outputs and environment limitations.
6. Save a dated Obsidian note with task ID, sources, decisions, changed paths, evidence, risks and next step. Update agent/task status and refresh the vault index.

## Acceptance gates
- NPC does not path every frame; stuck recovery works; target selection stable; server perf measured with expected NPC population.
- No unrelated source files or user data are changed.
- Every material claim is traceable to code, a test, a source note or an observed runtime result.

## Security and failure handling
- No external API dependency unless explicitly authorized; avoid storing player personal data in NPC memory.
- If a required tool or environment is unavailable, stop that branch safely, record it as BLOCKED, and do not invent a successful result.
- Preserve the last known-good artifact and explain how to roll back. Never expose credentials, tokens, cookies or secrets in notes or logs.
