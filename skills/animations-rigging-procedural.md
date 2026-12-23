---
id: animations-rigging-procedural
name: "KeyframeSequence, Rigging & Motion"
category: "Animations"
tagline: "Code-authored KeyframeSequence arcs, Pose curves, Motor6D C0/C1 preservation, keyframe markers & Studio playback."
mode: always
builtin: true
enabled: true
---
# KeyframeSequence, Rigging & Motion

## Core Rules
- Author multi-beat `KeyframeSequence` + `Keyframe` + `Pose` animations with anticipation, fast active strike (`Cubic`/`Quad`), follow-through, and settle�never flat 2-keyframe snaps.
- Place `KeyframeMarker` events (`HitStart`, `HitEnd`, `Footstep`, `VFX`) and listen via `Track:GetMarkerReachedSignal(name)` instead of guessed `task.wait()` delays.
- Inspect R6/R15 joints with `RigMap` first; preserve rest `Motor6D.C0`/`C1` offsets and drive spring sway/bob/tilt via `CriticalSpring` smoothly.

## Anti-Slop Rejection Gates
- Zero robotic constant-speed swings, zero foot sliding (tie walk cycle cadence to horizontal speed), and full track teardown on unequip/death.

## Citadel Engine execution standard

Apply this playbook against the user's actual project, not an imagined clean-room project. Before changing anything, inspect the exact script, asset, instance, service, and relevant callers. Preserve existing naming, hierarchy, APIs, and saved data unless the request explicitly authorizes a migration. Extend an existing subsystem when it already owns the behavior; do not create a second manager, controller, datastore, event bus, or UI state source by accident.

Use the smallest complete change that satisfies the request. Define the authoritative owner of every mutable value and validate untrusted inputs at that boundary. Give asynchronous work a timeout/cancellation/cleanup path where applicable. Make retries safe against duplicate effects. Keep expensive loops, queues, caches, NPC updates, and generated content bounded. Keep secrets and private player data out of prompts and logs.

Verify more than file existence: inspect the final source, check references and syntax, exercise the relevant runtime path when available, and inspect output/errors. For Studio edits, read the exact target before editing and verify the resulting script after the edit. For generated assets, inspect scale, hierarchy, naming, and runtime integration. For UI, test all meaningful input methods and responsive states. For networked features, test malformed input, repeated requests, latency, disconnect, rejoin, and server authority.

Do not claim a change, test, build, connection, or deployment succeeded unless a tool result or reproducible check proves it. Separate completed checks from checks that could not be run. When blocked, state the precise missing capability and provide the safest next action.

## Category-specific quality gate

For **Animation & VFX**, Confirm rig support, animation priority, cancellation, marker semantics, pooling reset, cleanup, and visual readability.
