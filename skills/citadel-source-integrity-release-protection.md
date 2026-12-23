---
id: "source-integrity-release-protection"
name: "Source integrity and release protection"
category: "Desktop Engineering"
tagline: "When AI agents, plugins, scripts or updates can modify project source."
description: "When AI agents, plugins, scripts or updates can modify project source."
keywords: "source, integrity, release, protection"
mode: "always"
enabled: true
builtin: true
---

# Source integrity and release protection

## Trigger
When AI agents, plugins, scripts or updates can modify project source.

## Required inputs
- Current task, acceptance criteria and owner constraints.
- Relevant project source, runtime state and matching Obsidian notes.
- Required permissions, provider/tool availability and target environment.

## Procedure
1. Read the current Citadel task, dashboard and live `Vault-Index.md`; refresh the vault index before resuming work.
2. Search the exact task subject and read the full relevant notes. Inspect the current code/config/runtime before proposing changes.
3. Keep source outside agent workspace allowlist; expose only application tools; checksum release files; verify signed/approved update manifests; preserve user data; offer uninstall and backup.
4. Implement in small, reversible steps. Keep changes inside the assigned project area and communicate ownership through the shared task/handoff.
5. Validate with narrow tests first, then the relevant regression suite. Record exact commands, outputs and environment limitations.
6. Save a dated Obsidian note with task ID, sources, decisions, changed paths, evidence, risks and next step. Update agent/task status and refresh the vault index.

## Acceptance gates
- Agent cannot reach protected source through exposed file tools; tamper detection is clear; owner has recovery route.
- No unrelated source files or user data are changed.
- Every material claim is traceable to code, a test, a source note or an observed runtime result.

## Security and failure handling
- Do not claim absolute tamper-proof protection against local administrator access.
- If a required tool or environment is unavailable, stop that branch safely, record it as BLOCKED, and do not invent a successful result.
- Preserve the last known-good artifact and explain how to roll back. Never expose credentials, tokens, cookies or secrets in notes or logs.
