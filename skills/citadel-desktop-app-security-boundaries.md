---
id: "desktop-app-security-boundaries"
name: "Desktop app security boundaries"
category: "Desktop Engineering"
tagline: "When adding local APIs, file access, IPC, external links or embedded services."
description: "When adding local APIs, file access, IPC, external links or embedded services."
keywords: "desktop, app, security, boundaries"
mode: "always"
enabled: true
builtin: true
---

# Desktop app security boundaries

## Trigger
When adding local APIs, file access, IPC, external links or embedded services.

## Required inputs
- Current task, acceptance criteria and owner constraints.
- Relevant project source, runtime state and matching Obsidian notes.
- Required permissions, provider/tool availability and target environment.

## Procedure
1. Read the current Citadel task, dashboard and live `Vault-Index.md`; refresh the vault index before resuming work.
2. Search the exact task subject and read the full relevant notes. Inspect the current code/config/runtime before proposing changes.
3. Map trust boundaries; bind local services to loopback; verify Origin/Host; use explicit path allowlists; reject traversal/symlinks; validate request bodies; restrict external links; audit child process lifecycle.
4. Implement in small, reversible steps. Keep changes inside the assigned project area and communicate ownership through the shared task/handoff.
5. Validate with narrow tests first, then the relevant regression suite. Record exact commands, outputs and environment limitations.
6. Save a dated Obsidian note with task ID, sources, decisions, changed paths, evidence, risks and next step. Update agent/task status and refresh the vault index.

## Acceptance gates
- Loopback only; invalid Origin rejected; path escapes tested; child exits with parent; secrets never returned to UI.
- No unrelated source files or user data are changed.
- Every material claim is traceable to code, a test, a source note or an observed runtime result.

## Security and failure handling
- Do not expose unrestricted shell or filesystem APIs to model-callable tools.
- If a required tool or environment is unavailable, stop that branch safely, record it as BLOCKED, and do not invent a successful result.
- Preserve the last known-good artifact and explain how to roll back. Never expose credentials, tokens, cookies or secrets in notes or logs.
