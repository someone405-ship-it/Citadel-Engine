---
id: building-architecture
name: "3D Architecture, Proportions & Trim"
category: "Building"
tagline: "Architectural silhouette, clean Part/Wedge/MeshPart trims, flush grounding, NO Terrain & NO unrequested Roblox Materials."
mode: always
builtin: true
enabled: true
---
# 3D Architecture, Proportions & Trim

## HARD ENVIRONMENT RESTRICTIONS (NON-NEGOTIABLE)
1. **NO ROBLOX TERRAIN:** NEVER generate or edit `workspace.Terrain` (`FillBlock`, `FillBall`, `FillRegion`, `WriteVoxels`, Terrain water) unless the user EXPLICITLY asks for Terrain. Sculpt ground, plateaus, steps, water planes, and hills using crisp anchored `Part` / `WedgePart` / `MeshPart` geometry.
2. **NO ROBLOX MATERIALS:** NEVER apply noisy built-in Roblox `Enum.Material` overrides (`Cobblestone`, `Slate`, `Wood`, `WoodPlanks`, `Brick`, `Granite`, `Pebble`, `Grass`, `Concrete`, `Foil`, `CorrodedMetal`, etc.) unless the user EXPLICITLY asks to use Roblox Materials. Default strictly to `Enum.Material.SmoothPlastic` with deliberate `Color3` contrast, layered moldings, bevels, and calibrated lighting.

## Structural Craft Rules
- **Silhouette First:** Frame plinths, columns, cornices, window frames, eaves, and door trims at human/Roblox scale (doorways `7w x 10h` studs, floor height `14..18` studs, stairs rise `<= 1.0` / tread `>= 1.5`).
- **Clean Joinery:** `Anchored = true` on all static parts, snapped cleanly to `0.25`/`0.5` stud grid with zero Z-fighting (`>= 0.02` stud trim offset) and `Model.PrimaryPart` flush at base.

## Anti-Slop Rejection Gates
- Zero hollow single-cube rooms, floating props, misaligned stairs, or noisy default Roblox Material spam.

## Citadel Engine execution standard

Apply this playbook against the user's actual project, not an imagined clean-room project. Before changing anything, inspect the exact script, asset, instance, service, and relevant callers. Preserve existing naming, hierarchy, APIs, and saved data unless the request explicitly authorizes a migration. Extend an existing subsystem when it already owns the behavior; do not create a second manager, controller, datastore, event bus, or UI state source by accident.

Use the smallest complete change that satisfies the request. Define the authoritative owner of every mutable value and validate untrusted inputs at that boundary. Give asynchronous work a timeout/cancellation/cleanup path where applicable. Make retries safe against duplicate effects. Keep expensive loops, queues, caches, NPC updates, and generated content bounded. Keep secrets and private player data out of prompts and logs.

Verify more than file existence: inspect the final source, check references and syntax, exercise the relevant runtime path when available, and inspect output/errors. For Studio edits, read the exact target before editing and verify the resulting script after the edit. For generated assets, inspect scale, hierarchy, naming, and runtime integration. For UI, test all meaningful input methods and responsive states. For networked features, test malformed input, repeated requests, latency, disconnect, rejoin, and server authority.

Do not claim a change, test, build, connection, or deployment succeeded unless a tool result or reproducible check proves it. Separate completed checks from checks that could not be run. When blocked, state the precise missing capability and provide the safest next action.

## Category-specific quality gate

For **World Building**, Confirm traversal, landmarks, collision, camera clearance, spawn safety, streaming, and representative-device performance.
