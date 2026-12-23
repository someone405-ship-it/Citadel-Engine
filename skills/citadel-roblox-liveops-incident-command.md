---
id: "roblox-liveops-incident-command"
name: "Roblox live operations incident command"
category: "Roblox Engineering"
tagline: "When a live release has outage, exploit wave, data issue, economy imbalance or severe player-impacting bug."
description: "When a live release has outage, exploit wave, data issue, economy imbalance or severe player-impacting bug."
keywords: "roblox, liveops, incident, command"
mode: "always"
enabled: true
builtin: true
---

# Roblox live operations incident command

## Trigger
When a live release has outage, exploit wave, data issue, economy imbalance or severe player-impacting bug.

## Required inputs
- Current task, acceptance criteria and owner constraints.
- Relevant project source, runtime state and matching Obsidian notes.
- Required permissions, provider/tool availability and target environment.

## Procedure
1. Read the current Citadel task, dashboard and live `Vault-Index.md`; refresh the vault index before resuming work.
2. Search the exact task subject and read the full relevant notes. Inspect the current code/config/runtime before proposing changes.
3. Classify severity and scope; stop risky rollout; preserve logs/metrics; establish timeline; assign incident commander; communicate player impact; apply reversible mitigation; verify recovery; write postmortem.
4. Implement in small, reversible steps. Keep changes inside the assigned project area and communicate ownership through the shared task/handoff.
5. Validate with narrow tests first, then the relevant regression suite. Record exact commands, outputs and environment limitations.
6. Save a dated Obsidian note with task ID, sources, decisions, changed paths, evidence, risks and next step. Update agent/task status and refresh the vault index.

## Acceptance gates
- Timeline and decision log exist; blast radius identified; mitigation verified; follow-up actions have owners and dates.
- No unrelated source files or user data are changed.
- Every material claim is traceable to code, a test, a source note or an observed runtime result.

## Security and failure handling
- Do not silently delete evidence or claim full recovery before monitoring confirms stability.
- If a required tool or environment is unavailable, stop that branch safely, record it as BLOCKED, and do not invent a successful result.
- Preserve the last known-good artifact and explain how to roll back. Never expose credentials, tokens, cookies or secrets in notes or logs.
