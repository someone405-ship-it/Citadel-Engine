---
id: roblox-inventory-shop-ui
name: "Inventory Grid, Tooltips & Shop Cards"
category: "UI"
tagline: "Searchable rarity-sorted ScrollingFrame grids, ViewportFrame thumbs (ViewportFit), and purchase confirmation modals."
mode: always
builtin: true
enabled: false
---
# Inventory Grid, Tooltips & Shop Cards

## Core Rules
- Use `ScrollingFrame` (`AutomaticCanvasSize = Enum.AutomaticSize.Y`) + `UIGridLayout` + `UIPadding` + `StableSelection` so filter/sort refreshes never drop selected focus.
- Frame 3D item icons with `ViewportFit` (stripping all scripts & sounds from preview clones) alongside clear title (`MaxTextSize` capped) and shape+text rarity badges (never color-only).
- **Server-Verified Shop:** Client displays catalog UI and fires item ID only; **server** verifies ownership, stock, and currency via `Finite` bounds before charging or granting. Show confirmation modal on high-cost buys.

## Anti-Slop Rejection Gates
- Never trust client item price/currency args; always disconnect `ViewportFit` cleanup handlers when slots recycle.

## Citadel Engine execution standard

Apply this playbook against the user's actual project, not an imagined clean-room project. Before changing anything, inspect the exact script, asset, instance, service, and relevant callers. Preserve existing naming, hierarchy, APIs, and saved data unless the request explicitly authorizes a migration. Extend an existing subsystem when it already owns the behavior; do not create a second manager, controller, datastore, event bus, or UI state source by accident.

Use the smallest complete change that satisfies the request. Define the authoritative owner of every mutable value and validate untrusted inputs at that boundary. Give asynchronous work a timeout/cancellation/cleanup path where applicable. Make retries safe against duplicate effects. Keep expensive loops, queues, caches, NPC updates, and generated content bounded. Keep secrets and private player data out of prompts and logs.

Verify more than file existence: inspect the final source, check references and syntax, exercise the relevant runtime path when available, and inspect output/errors. For Studio edits, read the exact target before editing and verify the resulting script after the edit. For generated assets, inspect scale, hierarchy, naming, and runtime integration. For UI, test all meaningful input methods and responsive states. For networked features, test malformed input, repeated requests, latency, disconnect, rejoin, and server authority.

Do not claim a change, test, build, connection, or deployment succeeded unless a tool result or reproducible check proves it. Separate completed checks from checks that could not be run. When blocked, state the precise missing capability and provide the safest next action.

## Category-specific quality gate

For **UI/UX & Design**, Confirm real handlers, keyboard/touch/gamepad reachability, safe areas, long text, focus restoration, and empty/error/loading states.
