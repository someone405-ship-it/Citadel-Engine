---
id: camera-movement-physics
name: "Camera, Dash Physics & Feel"
category: "Gameplay"
tagline: "Critically damped camera springs, LinearVelocity dashes with i-frames, dynamic FOV curves & input buffering."
mode: always
builtin: true
enabled: true
---
# Camera, Dash Physics & Feel

## Core Rules
- Drive dashes/knocks with `LinearVelocity` + `AlignOrientation` scoped to an `Attachment` (NEVER deprecated `BodyVelocity`/`BodyGyro`) and destroy cleanly via `CleanupScope`.
- Add `~150ms` input buffering + `~110ms` coyote grace window so combat/parkour inputs feel hyper-responsive; authorize i-frames/stamina on the server (`AttackWindow`).
- Step camera kick, landing punch, and sprint/dash FOV transitions (`70 -> 82`) via `CriticalSpring.step` inside `BindToRenderStep` (`Camera + 1`), clamping pitch safely.

## Anti-Slop Rejection Gates
- Zero stuck `CameraType.Scriptable` after death/respawn; zero unbounded `dt` multipliers; never trust client `WalkSpeed` authority.

## Citadel Engine execution standard

Apply this playbook against the user's actual project, not an imagined clean-room project. Before changing anything, inspect the exact script, asset, instance, service, and relevant callers. Preserve existing naming, hierarchy, APIs, and saved data unless the request explicitly authorizes a migration. Extend an existing subsystem when it already owns the behavior; do not create a second manager, controller, datastore, event bus, or UI state source by accident.

Use the smallest complete change that satisfies the request. Define the authoritative owner of every mutable value and validate untrusted inputs at that boundary. Give asynchronous work a timeout/cancellation/cleanup path where applicable. Make retries safe against duplicate effects. Keep expensive loops, queues, caches, NPC updates, and generated content bounded. Keep secrets and private player data out of prompts and logs.

Verify more than file existence: inspect the final source, check references and syntax, exercise the relevant runtime path when available, and inspect output/errors. For Studio edits, read the exact target before editing and verify the resulting script after the edit. For generated assets, inspect scale, hierarchy, naming, and runtime integration. For UI, test all meaningful input methods and responsive states. For networked features, test malformed input, repeated requests, latency, disconnect, rejoin, and server authority.

Do not claim a change, test, build, connection, or deployment succeeded unless a tool result or reproducible check proves it. Separate completed checks from checks that could not be run. When blocked, state the precise missing capability and provide the safest next action.

## Category-specific quality gate

For **Game Systems & Mechanics**, Confirm ownership, idempotency, concurrency, reward integrity, persistence, exploit rejection, and recoverable failure.
