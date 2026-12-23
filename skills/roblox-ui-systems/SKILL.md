---
id: "roblox-ui-systems"
name: "Roblox UI Systems and Responsive UX"
category: "UI"
tagline: "Build scalable Roblox interfaces with clear state, responsive layouts, accessibility, and predictable interaction flows."
description: "Use for Roblox menus, HUDs, inventory, shops, settings, onboarding, responsive ScreenGui design, UI state architecture, and polished UX."
keywords: "Roblox UI, ScreenGui, HUD, responsive, UIListLayout, UIGridLayout, UIScale, inventory, shop, menu, accessibility, interaction state"
enabled: true
mode: always
builtin: false
---
# Roblox UI systems and responsive UX

## Inspect and plan

Read the current UI hierarchy, scripts, theme conventions, and target devices before changing anything. Identify the primary task, entry state, navigation model, empty/loading/error/success states, and which data is authoritative on the server. Keep UI presentation separate from game rules and persistence.

## Layout and interaction standards

- Prefer constraints and layout objects (`UIListLayout`, `UIGridLayout`, `UIPadding`, `UIAspectRatioConstraint`, `UISizeConstraint`) over many hard-coded pixel offsets. Test phone, tablet, desktop, and ultrawide aspect ratios.
- Use readable type scale, consistent spacing, contrast, focus/selection states, and touch targets. Do not rely on color alone to communicate status.
- Use a single state owner for each screen flow. Explicitly model closed/loading/ready/error/submitting states and prevent duplicate submissions while requests are in flight.
- Keep reusable components and theme tokens centralized. Avoid copy-pasting slightly different versions of the same modal, button, or notification.
- Use TweenService for short, cancellable transitions. Cancel previous tweens when state changes; never let decorative animation block an important action.
- Respect user settings, reduced motion where applicable, text scaling, localization, and safe areas. Provide keyboard/gamepad navigation for critical menus.

## Data and security

Render server-confirmed data. Treat button visibility as UX, not authorization. The server must still validate purchases, trades, inventory operations, moderation actions, and privileged settings. Sanitize player-provided text and bound list sizes before rendering.

## Verification

Test every route through the UI, including back/cancel, repeated clicks, slow responses, disconnects, empty data, long text, and small screens. Inspect layout in actual device emulation and read back changed scripts. Report visual checks separately from server behavior checks; a polished mockup is not proof of a functioning flow.
