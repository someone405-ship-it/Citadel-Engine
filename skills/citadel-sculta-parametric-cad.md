---
id: citadel-sculta-parametric-cad
name: "Sculta Parametric CAD Engineering"
category: "3D Modeling"
tagline: "Use Sculta MCP for structured parametric geometry and validated exports."
enabled: true
mode: always
builtin: true
---
# Sculta Parametric CAD Engineering

## Workflow
Confirm the Sculta MCP server is connected and inspect its actual tool schemas. Work only under the configured `Sculta-Projects` root. Begin with a short design brief including dimensions, coordinate system, units, tolerances, material assumptions and intended export formats.

## Safe modeling
Use parametric construction and named operations. Inspect existing project geometry before changing it. Create a transaction/checkpoint before destructive edits. Prefer small reversible operations over a monolithic regeneration. Inspect topology, non-manifold edges, wall thickness, normals, units and clearances before export.

## Export and review
Export only requested formats. Re-import or inspect exported artifacts where possible; record the exact path, format, dimensions and inspection result in a vault note. Blender-specific `.blend` output requires a local Blender runtime/bridge and must not be promised when unavailable. Sculta is a headless geometry engine, not an embedded visual CAD viewport.
