---
id: ui-craftsmanship
name: "UI Hierarchy, Framing & Polish"
category: "UI"
tagline: "Clean HUD/menu hierarchy, UIStroke borders, UIGradient glass surfaces, 9-slice framing, and crisp anti-slop typography."
mode: always
builtin: true
enabled: true
---
# UI Hierarchy, Framing & Polish

## Core Rules
- Build responsive GUIs using **Scale** (`UDim2.fromScale`) paired with `UIAspectRatioConstraint`, `UISizeConstraint`, and `UIPadding` so desktop (`1920x1080`) and phone (`390x844`) match proportions.
- Separate primary focal controls from secondary HUD pills using clear size contrast (hero CTA >= 2x badge scale), aligned spacing grids (`8`/`12`/`16`px), and `UIListLayout` / `UIGridLayout`.
- Style panels cleanly with `UICorner`, subtle `UIStroke` (`Thickness = 1..1.5`, muted contrast alpha `0.35..0.65`), and directional `UIGradient` layers rather than flat boxy rects or harsh rainbow neon.
- Keep `ScreenGui.IgnoreGuiInset = false` for HUD containers respecting the topbar; reserve `ScreenInsets.DeviceSafeInsets` for corner buttons.
- Animate modals via `CanvasGroup.GroupTransparency` + `TweenService` (`0.14s..0.22s` `Quad`/`Quint.Out`), cancelling prior tweens cleanly on toggle.

## Anti-Slop Rejection Gates
- Zero clipped text: inspect live with `StudioProbe` (`TextFits == true`), enable `TextWrapped = true` on body copy, and avoid cramped `TextScaled` pills.
- Zero overlapping stacked buttons, orphaned center boxes, or low-contrast pale-on-pale text (keep >= 4.5:1 contrast).
- Zero unrequested Roblox `Terrain` or noisy built-in `Enum.Material` overrides inside 3D UI scenes.

## Citadel Engine execution standard

Apply this playbook against the user's actual project, not an imagined clean-room project. Before changing anything, inspect the exact script, asset, instance, service, and relevant callers. Preserve existing naming, hierarchy, APIs, and saved data unless the request explicitly authorizes a migration. Extend an existing subsystem when it already owns the behavior; do not create a second manager, controller, datastore, event bus, or UI state source by accident.

Use the smallest complete change that satisfies the request. Define the authoritative owner of every mutable value and validate untrusted inputs at that boundary. Give asynchronous work a timeout/cancellation/cleanup path where applicable. Make retries safe against duplicate effects. Keep expensive loops, queues, caches, NPC updates, and generated content bounded. Keep secrets and private player data out of prompts and logs.

Verify more than file existence: inspect the final source, check references and syntax, exercise the relevant runtime path when available, and inspect output/errors. For Studio edits, read the exact target before editing and verify the resulting script after the edit. For generated assets, inspect scale, hierarchy, naming, and runtime integration. For UI, test all meaningful input methods and responsive states. For networked features, test malformed input, repeated requests, latency, disconnect, rejoin, and server authority.

Do not claim a change, test, build, connection, or deployment succeeded unless a tool result or reproducible check proves it. Separate completed checks from checks that could not be run. When blocked, state the precise missing capability and provide the safest next action.

## Category-specific quality gate

For **UI/UX & Design**, Confirm real handlers, keyboard/touch/gamepad reachability, safe areas, long text, focus restoration, and empty/error/loading states.
