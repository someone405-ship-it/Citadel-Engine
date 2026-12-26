---
id: "blender-asset-pipeline"
name: "Blender Asset Pipeline"
category: "Building"
tagline: "Professional Blender modeling, procedural asset generation, clean topology, PBR materials, and Roblox-ready export workflows."
description: "Use when designing or producing 3D assets in Blender, writing Blender Python automation, preparing meshes/materials/UVs, creating modular environment kits, or exporting optimized assets for Roblox Studio."
keywords: "Blender, bpy, Python, 3D modeling, procedural mesh, topology, UV, PBR, texture, FBX, glTF, GLB, Roblox, asset pipeline, collision mesh, LOD"
enabled: true
mode: always
builtin: false
---
# Blender Asset Pipeline — production workflow

## Operating principles

- Treat Blender as the authoring application for the 3D asset, not as the runtime for Roblox game logic. The Citadel Engine desktop application is a separate Python/web/native application; do not claim its source code was made in Blender.
- Before generating or modifying a `.blend` project, inspect the installed Blender version and the existing scene. Preserve unrelated collections, objects, materials, cameras, render settings, and user work.
- Prefer a reusable, non-destructive modifier stack until final export. Apply modifiers only to a duplicate/export collection unless the user explicitly requests destructive changes.
- Use meaningful object, collection, material, and texture names. Avoid default names such as `Cube.001` in final deliverables.

## Modeling and scene standards

1. Establish real-world units, object scale, origin/pivot, intended use, and target platform before modeling.
2. Use clean quad topology where deformation or subdivision requires it. Use weighted normals/bevels deliberately; do not add geometry that does not improve the silhouette or shading.
3. Keep modular environment pieces grid-aligned and dimensionally consistent. Name collision meshes explicitly, for example `UCX_Wall_A` only when the target importer supports that naming convention.
4. Use packed or clearly linked textures. Set sensible texture dimensions and avoid huge textures on small props.
5. Prefer Principled BSDF PBR materials, coherent roughness/metallic values, explicit UVs, and documented texture dependencies.
6. Separate render-only elements from game-ready geometry. Cameras, lights, guides, rigs, and reference images must not accidentally enter the export selection.

## Blender Python automation

- Use `bpy` and query the active Blender version before relying on newer operators or properties.
- Run background automation with a deterministic file path and explicit output directory; emit clear errors and save a backup before replacing a project file.
- Prefer data API operations over fragile context-sensitive UI operators. When operators are unavoidable, set and validate the required context.
- Make scripts idempotent where possible: re-running a build should update the intended collection rather than duplicating objects each time.
- Validate object count, dimensions, transforms, material assignments, missing textures, and export-file existence after generation.

## Roblox export checklist

- Apply or explicitly preserve transforms; confirm intended scale (Roblox studs) and pivot orientation.
- Export only selected game-ready meshes. Exclude lights, cameras, helper empties, and hidden reference geometry.
- Prefer FBX for common mesh workflows or glTF/GLB when the receiving pipeline supports it. Confirm the receiving importer supports the chosen format and material features.
- Verify normals, smoothing, UVs, material slots, texture paths, and collision proxies after import into Studio. Test large or multipart models for draw calls, mesh count, texture memory, and collision cost.
- Do not claim an asset is imported or verified in Roblox Studio unless the live Studio session or actual exported file was inspected.

## Deliverable contract

Provide the `.blend` source when requested, exported files, a concise asset manifest, required texture dependencies, scale/pivot notes, and reproducible build instructions. If Blender is unavailable, provide a Blender Python script and clearly state it was not executed in Blender.
