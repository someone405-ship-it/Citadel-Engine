---
id: "gameplay-economy-simulation"
name: "Gameplay economy simulation"
category: "AI Engineering"
tagline: "When balancing rewards, sinks, progression loops or season pacing."
description: "When balancing rewards, sinks, progression loops or season pacing."
keywords: "gameplay, economy, simulation"
mode: "always"
enabled: true
builtin: true
---

# Gameplay economy simulation

## Trigger
When balancing rewards, sinks, progression loops or season pacing.

## Required inputs
- Current task, acceptance criteria and owner constraints.
- Relevant project source, runtime state and matching Obsidian notes.
- Required permissions, provider/tool availability and target environment.

## Procedure
1. Read the current Citadel task, dashboard and live `Vault-Index.md`; refresh the vault index before resuming work.
2. Search the exact task subject and read the full relevant notes. Inspect the current code/config/runtime before proposing changes.
3. Map sources and sinks; model session length/cohort assumptions; simulate player behavior and outliers; compare multiple tuning configurations; stress trading/AFK/farming.
4. Implement in small, reversible steps. Keep changes inside the assigned project area and communicate ownership through the shared task/handoff.
5. Validate with narrow tests first, then the relevant regression suite. Record exact commands, outputs and environment limitations.
6. Save a dated Obsidian note with task ID, sources, decisions, changed paths, evidence, risks and next step. Update agent/task status and refresh the vault index.

## Acceptance gates
- Assumptions explicit; distribution and exploit incentives reviewed; tuning changes testable via config.
- No unrelated source files or user data are changed.
- Every material claim is traceable to code, a test, a source note or an observed runtime result.

## Security and failure handling
- Do not fabricate player analytics or represent simulated metrics as live telemetry.
- If a required tool or environment is unavailable, stop that branch safely, record it as BLOCKED, and do not invent a successful result.
- Preserve the last known-good artifact and explain how to roll back. Never expose credentials, tokens, cookies or secrets in notes or logs.
