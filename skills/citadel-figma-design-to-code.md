---
id: citadel-figma-design-to-code
name: "Citadel Figma UI and Design-to-Code"
category: "Design Systems"
tagline: "Translate the red/blue Citadel design system into functional application UI."
enabled: true
mode: always
builtin: true
---
# Citadel Figma UI and Design-to-Code

## Design intent
Use a high-density engineering-tool layout: left navigation, central work surface and right-side status/context. Prioritize readable hierarchy, task visibility, agent status, tool traces and responsive panels over decorative cards.

## Visual system
Primary identity is blood red with tactical blue secondary accents, dark graphite backgrounds, restrained borders, high-contrast type and subtle controlled motion. Support blood-red, blue-steel, carbon and owner-defined colors/background. Maintain visible keyboard focus, reduced-motion support and accessible contrast.

## Functional mapping
Every Figma control must map to a real state transition or be clearly static. Use the existing UI tokens and components; avoid duplicate design systems. Test loading, empty, error, success, narrow-screen and keyboard states.

## Handoff
Document frames, tokens, components, responsive behavior and mappings to source files. Do not claim Figma canvas edits completed when the connected Figma plan quota blocks writes; deliver a handoff document as the fallback.
