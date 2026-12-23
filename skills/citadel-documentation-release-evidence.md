---
id: "documentation-release-evidence"
name: "Documentation and release evidence"
category: "Release Engineering"
tagline: "When preparing a source archive, installable release, migration or handoff."
description: "When preparing a source archive, installable release, migration or handoff."
keywords: "documentation, release, evidence"
mode: "always"
enabled: true
builtin: true
---

# Documentation and release evidence

## Trigger
When preparing a source archive, installable release, migration or handoff.

## Required inputs
- Current task, acceptance criteria and owner constraints.
- Relevant project source, runtime state and matching Obsidian notes.
- Required permissions, provider/tool availability and target environment.

## Procedure
1. Read the current Citadel task, dashboard and live `Vault-Index.md`; refresh the vault index before resuming work.
2. Search the exact task subject and read the full relevant notes. Inspect the current code/config/runtime before proposing changes.
3. Inventory artifacts; write exact prerequisites; clean-install into empty folder; run verifier; calculate checksums; inspect archive; list tested/untested integrations and migration/rollback steps.
4. Implement in small, reversible steps. Keep changes inside the assigned project area and communicate ownership through the shared task/handoff.
5. Validate with narrow tests first, then the relevant regression suite. Record exact commands, outputs and environment limitations.
6. Save a dated Obsidian note with task ID, sources, decisions, changed paths, evidence, risks and next step. Update agent/task status and refresh the vault index.

## Acceptance gates
- Archive extracts; install scripts parse; tests recorded with exact scope; hashes verify; no secrets or caches included.
- No unrelated source files or user data are changed.
- Every material claim is traceable to code, a test, a source note or an observed runtime result.

## Security and failure handling
- Never state Windows, provider, browser, Figma or Roblox tests passed unless executed in that environment.
- If a required tool or environment is unavailable, stop that branch safely, record it as BLOCKED, and do not invent a successful result.
- Preserve the last known-good artifact and explain how to roll back. Never expose credentials, tokens, cookies or secrets in notes or logs.
