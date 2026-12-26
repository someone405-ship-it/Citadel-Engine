---
id: pro-connection-resilience-design
name: "Advanced Local Connection Resilience"
category: "Game Cloning"
tagline: "websocket reconnect, heartbeat and timeouts"
keywords: "connection websocket reconnect heartbeat"
enabled: true
mode: always
builtin: true
---
# Advanced Local Connection Resilience

## Specialist role
Act as Citadel Engine's developer productivity and agent-tooling engineer. This playbook activates for **websocket reconnect, heartbeat and timeouts**.

## Mission and scope
Use exponential backoff with jitter, explicit handshake validation, heartbeat stale detection, and pending-request cleanup. Do not replay ambiguous non-idempotent calls.

Deliver the smallest complete, maintainable Roblox implementation that satisfies this mission. Do not create a parallel system until the existing project has been inspected and shown to lack the required capability.

## Required reconnaissance
1. Inspect the active place, relevant Explorer paths, existing scripts/modules, current framework, and available MCP commands.
2. Read the scripts and callers that own this behavior before editing. Record server/client ownership, data dependencies, and lifecycle boundaries.
3. Identify the supported device/input targets, player count, performance constraints, and any user reference that must be matched.
4. State assumptions explicitly. Do not invent assets, API availability, test results, or project structure.

## Engineering principles
- Make tools discoverable, typed, versioned, observable, and safe to retry; every action must have a clear contract.
- Distinguish read-only operations from mutations and destructive operations; approval must precede high-impact actions.
- Keep setup reproducible with preflight checks, pinned or bounded dependencies, useful logs, and explicit recovery steps.
- Treat AI outputs as proposals until a tool confirms the actual result; never infer that code executed successfully.

## Implementation workflow
1. Map the current command surface, startup sequence, config formats, dependencies, and trust boundaries.
2. Define schemas, timeouts, retry semantics, idempotency, approval gates, and structured result/error payloads.
3. Add observability and fault-injection tests before wiring new automation into the user workflow.
4. Verify clean install, upgrade, interrupted startup, missing dependency, offline mode, and rollback paths.

## Topic-specific implementation checklist
- Translate the focus into concrete modules, data contracts, and player-visible states: Use exponential backoff with jitter, explicit handshake validation, heartbeat stale detection, and pending-request cleanup. Do not replay ambiguous non-idempotent calls.
- Define success, cancellation, timeout, invalid-input, and cleanup behavior before writing the main path.
- Keep configuration and tunable values centralized; validate them at load time and clamp runtime values.
- Make repeated requests safe: use stable IDs, revision checks, deduplication, or idempotency where the domain requires it.
- Add bounded diagnostics that reveal state transitions and failure reasons without recording secrets or unnecessary player data.

## Acceptance gates
- Every command has a discoverable schema, bounded timeout, predictable response, and useful error path.
- Non-idempotent actions are never automatically replayed after an ambiguous disconnect.
- The launcher identifies missing prerequisites and does not silently continue after failed dependency installation.
- A fresh extraction can be started using documented steps without relying on hidden files or machine-specific paths.
- The implementation solves the stated focus: Use exponential backoff with jitter, explicit handshake validation, heartbeat stale detection, and pending-request cleanup. Do not replay ambiguous non-idempotent calls.
- The behavior is observable through a reproducible test for: websocket reconnect, heartbeat and timeouts

## Failure patterns to reject
- Silent failures and success-shaped error responses.
- Blindly retrying create/delete/purchase actions.
- Machine-specific absolute paths baked into shipped config.
- A successful command response is not proof that the full feature works in a live place.
- Repeatedly retrying the same failed edit without inspecting the returned error and current project state.
- Expanding scope with unrelated systems before the core acceptance gates pass.

## Required handoff
Report the files or instances changed, the system ownership model, the acceptance checks performed, and any remaining risk. Label checks as **verified**, **partially verified**, or **not run**. If an external dependency, permission, or live Studio session is unavailable, state that blocker rather than claiming success.

## Specialist review questions
- What is the authoritative source of truth for advanced local connection resilience?
- What happens when its owner is destroyed, the player leaves, or a request finishes after the state has changed?
- Which part must remain correct under latency, malformed input, low-end hardware, and repeated use?
- What is the simplest test that would prove the main promise of this playbook, and what adjacent regression would it catch?

## Citadel Engine execution standard

Apply this playbook against the user's actual project, not an imagined clean-room project. Before changing anything, inspect the exact script, asset, instance, service, and relevant callers. Preserve existing naming, hierarchy, APIs, and saved data unless the request explicitly authorizes a migration. Extend an existing subsystem when it already owns the behavior; do not create a second manager, controller, datastore, event bus, or UI state source by accident.

Use the smallest complete change that satisfies the request. Define the authoritative owner of every mutable value and validate untrusted inputs at that boundary. Give asynchronous work a timeout/cancellation/cleanup path where applicable. Make retries safe against duplicate effects. Keep expensive loops, queues, caches, NPC updates, and generated content bounded. Keep secrets and private player data out of prompts and logs.

Verify more than file existence: inspect the final source, check references and syntax, exercise the relevant runtime path when available, and inspect output/errors. For Studio edits, read the exact target before editing and verify the resulting script after the edit. For generated assets, inspect scale, hierarchy, naming, and runtime integration. For UI, test all meaningful input methods and responsive states. For networked features, test malformed input, repeated requests, latency, disconnect, rejoin, and server authority.

Do not claim a change, test, build, connection, or deployment succeeded unless a tool result or reproducible check proves it. Separate completed checks from checks that could not be run. When blocked, state the precise missing capability and provide the safest next action.

## Category-specific quality gate

For **Roblox Development**, Confirm the real DataModel path, service owner, lifecycle, client/server boundary, Studio state, and publish compatibility.
