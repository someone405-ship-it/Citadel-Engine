---
id: "roblox-vfx-performance-budget"
name: "Roblox VFX and animation performance"
category: "Roblox Engineering"
tagline: "When creating combat effects, particles, camera shake, post-processing or cinematic animation."
description: "When creating combat effects, particles, camera shake, post-processing or cinematic animation."
keywords: "roblox, vfx, performance, budget"
mode: "always"
enabled: true
builtin: true
---

# Roblox VFX and animation performance

## Trigger
When creating combat effects, particles, camera shake, post-processing or cinematic animation.

## Required inputs
- Current task, acceptance criteria and owner constraints.
- Relevant project source, runtime state and matching Obsidian notes.
- Required permissions, provider/tool availability and target environment.

## Procedure
1. Read the current Citadel task, dashboard and live `Vault-Index.md`; refresh the vault index before resuming work.
2. Search the exact task subject and read the full relevant notes. Inspect the current code/config/runtime before proposing changes.
3. Set particle/light/emitter budgets; pool reusable effects; synchronize visual events to authoritative gameplay states; scale quality by device; implement reduced-motion settings.
4. Implement in small, reversible steps. Keep changes inside the assigned project area and communicate ownership through the shared task/handoff.
5. Validate with narrow tests first, then the relevant regression suite. Record exact commands, outputs and environment limitations.
6. Save a dated Obsidian note with task ID, sources, decisions, changed paths, evidence, risks and next step. Update agent/task status and refresh the vault index.

## Acceptance gates
- VFX cleanup after lifecycle; crowded combat stress test stays within budget; effects do not change game authority.
- No unrelated source files or user data are changed.
- Every material claim is traceable to code, a test, a source note or an observed runtime result.

## Security and failure handling
- Avoid flashing/strobing patterns and excessive camera motion; support user motion settings.
- If a required tool or environment is unavailable, stop that branch safely, record it as BLOCKED, and do not invent a successful result.
- Preserve the last known-good artifact and explain how to roll back. Never expose credentials, tokens, cookies or secrets in notes or logs.
