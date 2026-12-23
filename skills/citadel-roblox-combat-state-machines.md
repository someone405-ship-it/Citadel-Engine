---
id: "roblox-combat-state-machines"
name: "Roblox combat state-machine design"
category: "Roblox Engineering"
tagline: "When implementing abilities, combos, stun, blocking, invulnerability or animation-linked attacks."
description: "When implementing abilities, combos, stun, blocking, invulnerability or animation-linked attacks."
keywords: "roblox, combat, state, machines"
mode: "always"
enabled: true
builtin: true
---

# Roblox combat state-machine design

## Trigger
When implementing abilities, combos, stun, blocking, invulnerability or animation-linked attacks.

## Required inputs
- Current task, acceptance criteria and owner constraints.
- Relevant project source, runtime state and matching Obsidian notes.
- Required permissions, provider/tool availability and target environment.

## Procedure
1. Read the current Citadel task, dashboard and live `Vault-Index.md`; refresh the vault index before resuming work.
2. Search the exact task subject and read the full relevant notes. Inspect the current code/config/runtime before proposing changes.
3. Define legal states and transitions; separate client prediction from server resolution; validate cooldown/resource/target; use deterministic hit windows; cancel safely on stun/death/respawn.
4. Implement in small, reversible steps. Keep changes inside the assigned project area and communicate ownership through the shared task/handoff.
5. Validate with narrow tests first, then the relevant regression suite. Record exact commands, outputs and environment limitations.
6. Save a dated Obsidian note with task ID, sources, decisions, changed paths, evidence, risks and next step. Update agent/task status and refresh the vault index.

## Acceptance gates
- Transition table complete; invalid transitions rejected; repeated remote spam cannot duplicate hits; unit tests cover edge transitions.
- No unrelated source files or user data are changed.
- Every material claim is traceable to code, a test, a source note or an observed runtime result.

## Security and failure handling
- Do not let client animation events become authoritative damage events.
- If a required tool or environment is unavailable, stop that branch safely, record it as BLOCKED, and do not invent a successful result.
- Preserve the last known-good artifact and explain how to roll back. Never expose credentials, tokens, cookies or secrets in notes or logs.
