---
id: "roblox-release-canary-rollback"
name: "Roblox release canary and rollback"
category: "Roblox Engineering"
tagline: "When preparing major game updates, feature flags or schema changes."
description: "When preparing major game updates, feature flags or schema changes."
keywords: "roblox, release, canary, rollback"
mode: "always"
enabled: true
builtin: true
---

# Roblox release canary and rollback

## Trigger
When preparing major game updates, feature flags or schema changes.

## Required inputs
- Current task, acceptance criteria and owner constraints.
- Relevant project source, runtime state and matching Obsidian notes.
- Required permissions, provider/tool availability and target environment.

## Procedure
1. Read the current Citadel task, dashboard and live `Vault-Index.md`; refresh the vault index before resuming work.
2. Search the exact task subject and read the full relevant notes. Inspect the current code/config/runtime before proposing changes.
3. Build release manifest; validate place/version/config; publish to private test; canary cohort if available; monitor crash/performance/economy indicators; rollback reversible changes promptly.
4. Implement in small, reversible steps. Keep changes inside the assigned project area and communicate ownership through the shared task/handoff.
5. Validate with narrow tests first, then the relevant regression suite. Record exact commands, outputs and environment limitations.
6. Save a dated Obsidian note with task ID, sources, decisions, changed paths, evidence, risks and next step. Update agent/task status and refresh the vault index.

## Acceptance gates
- Release notes, version IDs, smoke tests, monitoring windows and rollback steps exist.
- No unrelated source files or user data are changed.
- Every material claim is traceable to code, a test, a source note or an observed runtime result.

## Security and failure handling
- Do not publish to production or change live place settings without owner authorization.
- If a required tool or environment is unavailable, stop that branch safely, record it as BLOCKED, and do not invent a successful result.
- Preserve the last known-good artifact and explain how to roll back. Never expose credentials, tokens, cookies or secrets in notes or logs.
