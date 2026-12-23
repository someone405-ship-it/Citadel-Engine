---
id: roblox-testing
name: "Advanced Debugging & Playtest Checks"
category: "Scripting"
tagline: "Root-cause bug hunting via analyze_luau, live Studio console inspection, assert unit checks & playtest loops."
mode: always
builtin: true
enabled: false
---
# Advanced Debugging & Playtest Checks

## Core Rules
- Run `analyze_luau` (passing any console `runtime_error`) on every modified script to diagnose runtime crashes, trace `require`/Remote dependencies, detect security vectors, and apply fixes.
- Verify runtime health via `start_stop_play` -> `get_console_output` -> `StudioProbe` so zero unhandled errors or "Infinite yield possible" warnings appear.
- Keep deterministic assertions (`assert(...)`) for economy, trade, and combat math in `ReplicatedStorage.Tests`.

## Anti-Slop Rejection Gates
- Never ignore red console stack traces or silence errors with empty `pcall` blocks.

## Citadel Engine execution standard

Apply this playbook against the user's actual project, not an imagined clean-room project. Before changing anything, inspect the exact script, asset, instance, service, and relevant callers. Preserve existing naming, hierarchy, APIs, and saved data unless the request explicitly authorizes a migration. Extend an existing subsystem when it already owns the behavior; do not create a second manager, controller, datastore, event bus, or UI state source by accident.

Use the smallest complete change that satisfies the request. Define the authoritative owner of every mutable value and validate untrusted inputs at that boundary. Give asynchronous work a timeout/cancellation/cleanup path where applicable. Make retries safe against duplicate effects. Keep expensive loops, queues, caches, NPC updates, and generated content bounded. Keep secrets and private player data out of prompts and logs.

Verify more than file existence: inspect the final source, check references and syntax, exercise the relevant runtime path when available, and inspect output/errors. For Studio edits, read the exact target before editing and verify the resulting script after the edit. For generated assets, inspect scale, hierarchy, naming, and runtime integration. For UI, test all meaningful input methods and responsive states. For networked features, test malformed input, repeated requests, latency, disconnect, rejoin, and server authority.

Do not claim a change, test, build, connection, or deployment succeeded unless a tool result or reproducible check proves it. Separate completed checks from checks that could not be run. When blocked, state the precise missing capability and provide the safest next action.

## Category-specific quality gate

For **Scripting & Engineering**, Confirm type contracts, input validation, concurrency behavior, cleanup, failure semantics, and static/runtime diagnostics.
