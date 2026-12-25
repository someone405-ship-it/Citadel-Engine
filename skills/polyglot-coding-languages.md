# Polyglot Coding Languages (Citadel Local + Cloud Agents)

Use this skill whenever the user asks for code in any language or multi-language systems.

## Supported focus languages
- **Luau / Roblox** — primary for Studio MCP work
- **Lua** — general Lua 5.x
- **Python** — tooling, bridges, data, AI scripts
- **C++** — native plugins, performance cores
- **JavaScript / TypeScript** — web UI, tooling
- **HTML / CSS** — panels and HUD
- **SQL** — data stores and analytics
- **GLSL** — shaders / VFX
- **Shell** — automation

## Rules of engagement
1. Detect the language from the user request; default to Luau for Studio tasks.
2. Produce **runnable** code, not pseudocode, unless asked.
3. Call out security boundaries (especially Roblox client vs server).
4. When unsure of an API, say so and propose a verification step (Studio playtest / unit check).
5. For multi-file projects, list files and responsibilities first.

## Continuous / Max effort
When Continuous or Max effort is on: implement → test mentally → list residual risks → iterate until `[[DONE]]`.
