# Changelog

## 1.0.0 — Citadel Engine (first stable)

### Highlights
- Direct browser connection (CDP) — no browser extension required
- Dual Architect / Builder provider launch from Mission Control
- 60+ Roblox-focused skills including Figma → Roblox UI
- Studio MCP bridge + capability catalog
- Neural Stack integrations: Context7, GitHub MCP, Playwright, Figma MCP
- Windows onedir PyInstaller workflow → CitadelEngine.exe + portable ZIP
- Clean branding (Citadel Engine only)

### Fixed
- Renamed Luau toolkit module to **citadel_kit** (zeroscript_kit kept as compatibility shim)
- Expanded gates/modules, full memory API, genre style guides
- Legacy ZeroScript / Luma / NEXUS user-facing strings in bridge and toolkit
- Extension-required error paths rewritten for direct mode
- Missing branding JS route
- Config no longer points at missing Sculta binary by default
- Version markers aligned to 1.0.0

### Removed / cleaned
- Nested accidental .git objects from package tree
- __pycache__
- Dead extension dependency as a hard requirement
