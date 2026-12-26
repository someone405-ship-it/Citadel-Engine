---
id: maps-biomes-atmosphere
name: "Map Layout, Landmarks & Sightlines"
category: "Building"
tagline: "Landmark-first arenas, 3-lane flow, sculpted Part/Wedge ground (NO Terrain / NO Materials unless user asks)."
mode: always
builtin: true
enabled: true
---
# Map Layout, Landmarks & Sightlines

## HARD ENVIRONMENT RESTRICTIONS (NON-NEGOTIABLE)
1. **NO ROBLOX TERRAIN:** Do NOT use `workspace.Terrain` (`FillBlock`, `FillBall`, `WriteVoxels`, Terrain water) unless the user EXPLICITLY says "use Terrain". Build all slopes, cliffs, rivers, boulders, and ground levels cleanly out of anchored `Part` / `WedgePart` geometry.
2. **NO ROBLOX MATERIALS:** Do NOT assign built-in Roblox `Enum.Material` textures (`Grass`, `Slate`, `Wood`, `Cobblestone`, `Sand`, `Granite`, etc.) unless the user EXPLICITLY requests Roblox Materials. Keep surfaces clean `Enum.Material.SmoothPlastic` separated by purposeful `Color3` palettes and elevation steps.

## Level Design Rules
- **Hero Landmark First:** Place an unmistakable vertical centerpiece visible right from `SpawnLocation`.
- **Combat & Traversal Scale:** Avatar `~5.5h x 2w` studs; walkways `10..14` studs wide; chest-high cover `3.6..4.2` studs; full cover `6.5..8` studs; arena court `160..280` studs.
- **3-Lane & Elevation Flow:** Build distinct height tiers (ramps, bridges, sunken courts) and grounded prop clusters (`GetBoundingBox()` bottom flush on ground).

## Anti-Slop Rejection Gates
- Inspect with `screen_capture` from overview & spawn eye-height; eliminate floating props, spawn obstructions, and empty flat squares.

## Citadel Engine execution standard

Apply this playbook against the user's actual project, not an imagined clean-room project. Before changing anything, inspect the exact script, asset, instance, service, and relevant callers. Preserve existing naming, hierarchy, APIs, and saved data unless the request explicitly authorizes a migration. Extend an existing subsystem when it already owns the behavior; do not create a second manager, controller, datastore, event bus, or UI state source by accident.

Use the smallest complete change that satisfies the request. Define the authoritative owner of every mutable value and validate untrusted inputs at that boundary. Give asynchronous work a timeout/cancellation/cleanup path where applicable. Make retries safe against duplicate effects. Keep expensive loops, queues, caches, NPC updates, and generated content bounded. Keep secrets and private player data out of prompts and logs.

Verify more than file existence: inspect the final source, check references and syntax, exercise the relevant runtime path when available, and inspect output/errors. For Studio edits, read the exact target before editing and verify the resulting script after the edit. For generated assets, inspect scale, hierarchy, naming, and runtime integration. For UI, test all meaningful input methods and responsive states. For networked features, test malformed input, repeated requests, latency, disconnect, rejoin, and server authority.

Do not claim a change, test, build, connection, or deployment succeeded unless a tool result or reproducible check proves it. Separate completed checks from checks that could not be run. When blocked, state the precise missing capability and provide the safest next action.

## Category-specific quality gate

For **World Building**, Confirm traversal, landmarks, collision, camera clearance, spawn safety, streaming, and representative-device performance.
