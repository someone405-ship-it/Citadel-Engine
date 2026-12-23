# Citadel Engine — Advanced Integrations (Neural Stack + Figma)

Version **1.1.0**.

## Figma MCP (design → Roblox UI)

Official remote server:

```
https://mcp.figma.com/mcp
```

1. Add as HTTP MCP in Cursor (`/add-plugin figma`) or Claude Code (`claude mcp add --transport http figma https://mcp.figma.com/mcp`).
2. Complete Figma OAuth.
3. Load skill `skills/figma-to-roblox-ui.md`.
4. Agent reads design context → builds Scale-only GuiObjects via Studio MCP.

Helpers:

- `figma_bridge.status()` / `figma_bridge.mcp_server_fragment()`
- `advanced_integrations.export_mcp_json()` includes `figma` by default
- Partners: FigBloxUI, UILint

## Export MCP config

```python
from advanced_integrations import export_mcp_json, recommended_stack
print(export_mcp_json())
print(recommended_stack()["design_layer"])
```

## Core stack

- Citadel Engine (direct CDP, dual agents, skills)
- Roblox Studio built-in MCP
- Context7, GitHub MCP, Playwright MCP
- **Figma Dev Mode MCP**
- Optional: Chrrxs / EL4CTEO Studio MCP, Mem0, Rojo
