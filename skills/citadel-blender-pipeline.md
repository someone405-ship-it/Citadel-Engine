---
id: citadel-blender-pipeline
name: "Blender Asset Pipeline and Sculta Handoff"
category: "3D Modeling"
tagline: "Coordinate Blender-created assets with Sculta geometry and Roblox Studio."
enabled: true
mode: always
builtin: true
---
# Blender Asset Pipeline and Sculta Handoff

## Asset workflow
Define scale, units, origin, naming, material slots and export requirements before modeling. Keep source `.blend` files and licensed textures in a dedicated project asset folder. Apply transforms deliberately, maintain clean topology and separate collision/LOD geometry where needed.

## Sculta and Blender
Use Sculta for parametric geometry, inspection, transactions and supported exports. Blender `.blend` workflows require an installed Blender runtime or optional bridge. Do not promise `.blend` generation from the headless Sculta CLI unless the bridge is confirmed.

## Roblox integration
Check triangles, mesh size, UVs, normals, pivots, collision fidelity, texture budgets and scale on import. Use a simple collision hull for complex visual meshes. Test actual Roblox import and runtime performance before claiming success.

## Attribution
Credit Blender as a 3D asset workflow where applicable; never claim the Citadel application itself was made in Blender.
