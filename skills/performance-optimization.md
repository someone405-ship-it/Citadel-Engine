---
id: performance-optimization
name: "Streaming, Instancing & Frame Budget"
category: "Optimization"
tagline: "StreamingEnabled setup, CanQuery/CastShadow culling, BoundedPool reuse & allocation-free Heartbeat budgets."
mode: always
builtin: true
enabled: true
---
# Performance Optimization & Frame Budget

## Core Rules
- Disable `CastShadow`, `CanQuery`, and `CanTouch` on small trim, foliage & VFX parts; anchor all static map parts.
- Enable `Workspace.StreamingEnabled = true` for expansive maps, keeping `ModelStreamingMode.Persistent` strictly on critical spawn/core landmarks.
- Never call `GetDescendants()`, pathfinding, or `Instance.new` allocation storms on every `Heartbeat`; pool transient objects cleanly with `BoundedPool`.

## Anti-Slop Rejection Gates
- Zero per-frame string/table churn in `RenderStepped`; verify steady frame times during live combat.

## Citadel Engine execution standard

Apply this playbook against the user's actual project, not an imagined clean-room project. Before changing anything, inspect the exact script, asset, instance, service, and relevant callers. Preserve existing naming, hierarchy, APIs, and saved data unless the request explicitly authorizes a migration. Extend an existing subsystem when it already owns the behavior; do not create a second manager, controller, datastore, event bus, or UI state source by accident.

Use the smallest complete change that satisfies the request. Define the authoritative owner of every mutable value and validate untrusted inputs at that boundary. Give asynchronous work a timeout/cancellation/cleanup path where applicable. Make retries safe against duplicate effects. Keep expensive loops, queues, caches, NPC updates, and generated content bounded. Keep secrets and private player data out of prompts and logs.

Verify more than file existence: inspect the final source, check references and syntax, exercise the relevant runtime path when available, and inspect output/errors. For Studio edits, read the exact target before editing and verify the resulting script after the edit. For generated assets, inspect scale, hierarchy, naming, and runtime integration. For UI, test all meaningful input methods and responsive states. For networked features, test malformed input, repeated requests, latency, disconnect, rejoin, and server authority.

Do not claim a change, test, build, connection, or deployment succeeded unless a tool result or reproducible check proves it. Separate completed checks from checks that could not be run. When blocked, state the precise missing capability and provide the safest next action.

## Category-specific quality gate

For **Optimization & Performance**, Capture a baseline, identify the measured hotspot, set a target budget, compare like-for-like workloads, and guard against regressions.
