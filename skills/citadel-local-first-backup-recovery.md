---
id: "local-first-backup-recovery"
name: "Local-first backup and recovery"
category: "Release Engineering"
tagline: "When the app stores vault, tasks, Sculta projects, Castle DB or credentials."
description: "When the app stores vault, tasks, Sculta projects, Castle DB or credentials."
keywords: "local, first, backup, recovery"
mode: "always"
enabled: true
builtin: true
---

# Local-first backup and recovery

## Trigger
When the app stores vault, tasks, Sculta projects, Castle DB or credentials.

## Required inputs
- Current task, acceptance criteria and owner constraints.
- Relevant project source, runtime state and matching Obsidian notes.
- Required permissions, provider/tool availability and target environment.

## Procedure
1. Read the current Citadel task, dashboard and live `Vault-Index.md`; refresh the vault index before resuming work.
2. Search the exact task subject and read the full relevant notes. Inspect the current code/config/runtime before proposing changes.
3. Inventory data roots; define backup inclusion/exclusion; create timestamped archive; checksum; test restore to an isolated path; keep secrets excluded or separately secured.
4. Implement in small, reversible steps. Keep changes inside the assigned project area and communicate ownership through the shared task/handoff.
5. Validate with narrow tests first, then the relevant regression suite. Record exact commands, outputs and environment limitations.
6. Save a dated Obsidian note with task ID, sources, decisions, changed paths, evidence, risks and next step. Update agent/task status and refresh the vault index.

## Acceptance gates
- Backup can be listed and restored in test; source/secret separation is documented; data deletion requires explicit choice.
- No unrelated source files or user data are changed.
- Every material claim is traceable to code, a test, a source note or an observed runtime result.

## Security and failure handling
- Never include API credentials or browser profile data in an exported workspace backup.
- If a required tool or environment is unavailable, stop that branch safely, record it as BLOCKED, and do not invent a successful result.
- Preserve the last known-good artifact and explain how to roll back. Never expose credentials, tokens, cookies or secrets in notes or logs.
