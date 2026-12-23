---
id: "provider-routing-budget-governance"
name: "Provider routing and usage governance"
category: "AI Engineering"
tagline: "When selecting providers, models, fallback, retry behavior or multiple AI tabs."
description: "When selecting providers, models, fallback, retry behavior or multiple AI tabs."
keywords: "provider, routing, budget, governance"
mode: "always"
enabled: true
builtin: true
---

# Provider routing and usage governance

## Trigger
When selecting providers, models, fallback, retry behavior or multiple AI tabs.

## Required inputs
- Current task, acceptance criteria and owner constraints.
- Relevant project source, runtime state and matching Obsidian notes.
- Required permissions, provider/tool availability and target environment.

## Procedure
1. Read the current Citadel task, dashboard and live `Vault-Index.md`; refresh the vault index before resuming work.
2. Search the exact task subject and read the full relevant notes. Inspect the current code/config/runtime before proposing changes.
3. Track provider IDs and documented capabilities; separate manual-only web UI from official API integration; store secrets in OS credential storage; apply per-provider budgets/timeouts; respect Retry-After and idempotency.
4. Implement in small, reversible steps. Keep changes inside the assigned project area and communicate ownership through the shared task/handoff.
5. Validate with narrow tests first, then the relevant regression suite. Record exact commands, outputs and environment limitations.
6. Save a dated Obsidian note with task ID, sources, decisions, changed paths, evidence, risks and next step. Update agent/task status and refresh the vault index.

## Acceptance gates
- No automatic account/key rotation; duplicate submissions prevented; user can see provider and mode; failure message actionable.
- No unrelated source files or user data are changed.
- Every material claim is traceable to code, a test, a source note or an observed runtime result.

## Security and failure handling
- No ban bypass, CAPTCHA bypass, proxy rotation or ToS evasion.
- If a required tool or environment is unavailable, stop that branch safely, record it as BLOCKED, and do not invent a successful result.
- Preserve the last known-good artifact and explain how to roll back. Never expose credentials, tokens, cookies or secrets in notes or logs.
