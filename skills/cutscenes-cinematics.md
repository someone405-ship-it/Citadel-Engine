---
id: cutscenes-cinematics
name: "Cinematics & Spline Cameras"
category: "Animations"
tagline: "Catmull-Rom camera paths, DepthOfField focus pulls, 2.35:1 letterbox bars, typewriter beats & guaranteed Skip teardown."
mode: always
builtin: true
enabled: true
---
# Cinematics & Spline Cameras

## Core Rules
- Interpolate camera rigs along Catmull-Rom / Bezier splines in `RenderStepped` paired with `DepthOfFieldEffect` + subtle `ColorCorrectionEffect` pulls.
- Sink player movement cleanly via `ContextActionService`, mount clean `2.35:1` black letterbox bars, crisp subtitle typewriter beats, and a top-right **Skip** button.
- Wrap the entire sequence in one idempotent `cleanup()` function restoring `Camera.CameraType = Custom`, FOV, Lighting, HUD, and controls on end, Skip, OR character death.

## Anti-Slop Rejection Gates
- Never softlock player input on rapid Skip spam or respawn; destroy temporary Lighting effects in `cleanup()`.

## Citadel Engine execution standard

Apply this playbook against the user's actual project, not an imagined clean-room project. Before changing anything, inspect the exact script, asset, instance, service, and relevant callers. Preserve existing naming, hierarchy, APIs, and saved data unless the request explicitly authorizes a migration. Extend an existing subsystem when it already owns the behavior; do not create a second manager, controller, datastore, event bus, or UI state source by accident.

Use the smallest complete change that satisfies the request. Define the authoritative owner of every mutable value and validate untrusted inputs at that boundary. Give asynchronous work a timeout/cancellation/cleanup path where applicable. Make retries safe against duplicate effects. Keep expensive loops, queues, caches, NPC updates, and generated content bounded. Keep secrets and private player data out of prompts and logs.

Verify more than file existence: inspect the final source, check references and syntax, exercise the relevant runtime path when available, and inspect output/errors. For Studio edits, read the exact target before editing and verify the resulting script after the edit. For generated assets, inspect scale, hierarchy, naming, and runtime integration. For UI, test all meaningful input methods and responsive states. For networked features, test malformed input, repeated requests, latency, disconnect, rejoin, and server authority.

Do not claim a change, test, build, connection, or deployment succeeded unless a tool result or reproducible check proves it. Separate completed checks from checks that could not be run. When blocked, state the precise missing capability and provide the safest next action.

## Category-specific quality gate

For **Animation & VFX**, Confirm rig support, animation priority, cancellation, marker semantics, pooling reset, cleanup, and visual readability.
