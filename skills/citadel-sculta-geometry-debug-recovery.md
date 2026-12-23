---
id: "sculta-geometry-debug-recovery"
name: "Sculta geometry debugging and recovery"
category: "3D / CAD Engineering"
tagline: "When a geometry operation fails, topology is invalid or an export is malformed."
description: "When a geometry operation fails, topology is invalid or an export is malformed."
keywords: "sculta, geometry, debug, recovery"
mode: "always"
enabled: true
builtin: true
---

# Sculta geometry debugging and recovery

## Trigger
When a geometry operation fails, topology is invalid or an export is malformed.

## Required inputs
- Current task, acceptance criteria and owner constraints.
- Relevant project source, runtime state and matching Obsidian notes.
- Required permissions, provider/tool availability and target environment.

## Procedure
1. Read the current Citadel task, dashboard and live `Vault-Index.md`; refresh the vault index before resuming work.
2. Search the exact task subject and read the full relevant notes. Inspect the current code/config/runtime before proposing changes.
3. Reproduce in smallest model; checkpoint; inspect affected parts; isolate operation; compare parameters; rollback one step; rebuild; export and inspect result.
4. Implement in small, reversible steps. Keep changes inside the assigned project area and communicate ownership through the shared task/handoff.
5. Validate with narrow tests first, then the relevant regression suite. Record exact commands, outputs and environment limitations.
6. Save a dated Obsidian note with task ID, sources, decisions, changed paths, evidence, risks and next step. Update agent/task status and refresh the vault index.

## Acceptance gates
- Minimal reproduction retained; failing operation identified; rollback tested; final mesh passes strict validation.
- No unrelated source files or user data are changed.
- Every material claim is traceable to code, a test, a source note or an observed runtime result.

## Security and failure handling
- Do not overwrite last known-good artifact until final export is independently inspected.
- If a required tool or environment is unavailable, stop that branch safely, record it as BLOCKED, and do not invent a successful result.
- Preserve the last known-good artifact and explain how to roll back. Never expose credentials, tokens, cookies or secrets in notes or logs.
