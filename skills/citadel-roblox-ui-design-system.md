---
id: "roblox-ui-design-system"
name: "Roblox UI design system engineering"
category: "Roblox Engineering"
tagline: "When UI expands across multiple screens and styles drift."
description: "When UI expands across multiple screens and styles drift."
keywords: "roblox, ui, design, system"
mode: "always"
enabled: true
builtin: true
---

# Roblox UI design system engineering

## Trigger
When UI expands across multiple screens and styles drift.

## Required inputs
- Current task, acceptance criteria and owner constraints.
- Relevant project source, runtime state and matching Obsidian notes.
- Required permissions, provider/tool availability and target environment.

## Procedure
1. Read the current Citadel task, dashboard and live `Vault-Index.md`; refresh the vault index before resuming work.
2. Search the exact task subject and read the full relevant notes. Inspect the current code/config/runtime before proposing changes.
3. Define tokens for spacing, color, type and states; build reusable components; document variants; implement state-driven binding; support responsive layouts and localization; test empty/loading/error states.
4. Implement in small, reversible steps. Keep changes inside the assigned project area and communicate ownership through the shared task/handoff.
5. Validate with narrow tests first, then the relevant regression suite. Record exact commands, outputs and environment limitations.
6. Save a dated Obsidian note with task ID, sources, decisions, changed paths, evidence, risks and next step. Update agent/task status and refresh the vault index.

## Acceptance gates
- Repeated controls share components/tokens; all interactive states visible; layout tests cover narrow screens and long strings.
- No unrelated source files or user data are changed.
- Every material claim is traceable to code, a test, a source note or an observed runtime result.

## Security and failure handling
- Avoid fake decorative controls and inconsistent one-off styles.
- If a required tool or environment is unavailable, stop that branch safely, record it as BLOCKED, and do not invent a successful result.
- Preserve the last known-good artifact and explain how to roll back. Never expose credentials, tokens, cookies or secrets in notes or logs.
