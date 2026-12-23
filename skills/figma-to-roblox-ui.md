# Skill: Figma → Roblox Studio UI (Citadel Engine)

Use this skill whenever the user wants UI designed in Figma, refined by the agent, and built inside Roblox Studio.

## Goal

1. Connect to **Figma Dev Mode MCP** (remote preferred: `https://mcp.figma.com/mcp`).
2. Read design context (frames, components, variables, layout, screenshots).
3. Optionally write / refine designs on the Figma canvas.
4. Materialize an equivalent **Roblox GuiObject tree** in the open Studio place via Studio MCP (`execute_luau`, instance create/edit tools).
5. Prefer Scale-only layouts so UI survives every screen size.

## Prerequisites

- Figma MCP connected in the host agent (Cursor / Claude Code / Codex):
  - Remote: add HTTP server `https://mcp.figma.com/mcp` and complete OAuth.
  - Desktop fallback: Figma Desktop → Dev Mode → Enable desktop MCP server → `http://127.0.0.1:3845/mcp`.
- Roblox Studio open with place loaded and **Studio MCP enabled** (Assistant → Manage MCP Servers).
- Citadel Engine running (optional but recommended for dual-agent orchestration and skills routing).

## Hard rules for Roblox output (do not violate)

- **Scale only, Offset = 0** for Size, Position, UIPadding, list/grid padding where possible.
- Default **AnchorPoint = (0.5, 0.5)** unless edge-pinned HUD or fill bars need a different anchor (state the reason).
- **UIStroke**: `StrokeSizingMode = Enum.StrokeSizingMode.ScaledSize`; thickness relative to min(w,h).
- **UICorner**: use Scale (radius / min(w,h)); 0.5 ≈ pill/circle.
- Text: prefer `TextScaled = true` + `UITextSizeConstraint` with sensible Min/Max.
- Complex art / non-rectangular shapes → export as **ImageLabel / ImageButton** (upload or placeholder asset id); keep structural layout as native Frames.
- Map Auto Layout → `UIListLayout` / `UIGridLayout` + `UIPadding`.
- Name instances clearly (`HudRoot`, `PlayButton`, `CurrencyLabel`) for later scripting.

## Recommended agent workflow

### A. Design exists in Figma

1. Ask for the Figma file/frame link or node id.
2. Call Figma MCP tools: design context / variables / screenshot for the selected frame.
3. Summarize hierarchy, tokens (colors, spacing, type), and interactive elements (buttons, lists, inputs).
4. Propose a Roblox tree (ScreenGui → Frames → …).
5. With Studio MCP, create the tree under `StarterGui` (or player PlayerGui for playtest).
6. Apply styles from tokens (Color3, Font, transparency).
7. Playtest + `screen_capture` / console; fix layout issues.

### B. Design does not exist yet

1. Clarify screen purpose (HUD, shop, inventory, menu), resolution target, and style (match existing Citadel/game theme if any).
2. Use Figma MCP **write** tools (when available on remote + Full seat) to create frames/components/variables, **or** describe the layout and build straight in Studio if the user prefers speed.
3. Iterate: screenshot from Figma or Studio → adjust.

### C. High-fidelity import plugins (optional accelerators)

If the user has them installed, agents can coordinate rather than hand-build every pixel:

- **FigBloxUI** — Figma plugin + Studio plugin; agent-friendly Send.
- **UILint** — Smart Sync + agent MCP import (paid plans).

Still apply the Scale-only rules and validate after import.

## Token mapping cheat sheet

| Figma | Roblox |
|-------|--------|
| Frame / Auto Layout | Frame + UIListLayout / UIGridLayout |
| Text | TextLabel / TextButton / TextBox |
| Rectangle + image fill | ImageLabel / ImageButton |
| Corner radius | UICorner (Scale) |
| Stroke | UIStroke (ScaledSize) |
| Color styles / variables | Color3 / ColorSequence |
| Spacing variables | UIPadding + layout Padding |
| Component instances | Replicated Module or cloned template under a folder |

## Example prompts the agent should accept

- “Connect Figma MCP and rebuild this shop frame in StarterGui as Scale-only Roblox UI.”
- “Create a dark HUD in Figma matching Citadel gray/black, then export the tree to Studio.”
- “Read variables from this Figma design system and generate a Settings menu in Roblox.”

## Safety / limits

- Figma remote MCP has **plan/seat rate limits** (very low on free/View seats). Prefer batched reads.
- Never overwrite user scripts without confirmation; put new UI under a dedicated `ScreenGui` name (e.g. `CitadelImportedUI`).
- Image uploads to Roblox may need Open Cloud / Asset Manager; use placeholders when credentials are missing.

## Related Citadel pieces

- `advanced_integrations.export_mcp_json(include=["figma-mcp", ...])`
- Studio tools catalog in `studio_access.py`
- Dual agents (Architect designs structure; Builder implements Luau + instances)
