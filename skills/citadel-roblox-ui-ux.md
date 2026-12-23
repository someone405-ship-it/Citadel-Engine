---
id: citadel-roblox-ui-ux
name: "Roblox UI UX and Accessibility"
category: "UI/UX"
tagline: "Create responsive Roblox interfaces with robust state and input support."
enabled: true
mode: always
builtin: true
---
# Roblox UI UX and Accessibility

## Interface system
Inspect the current GUI hierarchy and reuse design tokens/components. Define a consistent type scale, spacing system, focus states, error states, loading states and disabled states. Avoid overlapping dialogs and multiple competing sources of truth.

## Device support
Support mouse, touch and gamepad. Respect safe areas, text scaling, variable aspect ratios and small mobile screens. Keep buttons sufficiently large and preserve focus/selection. Avoid requiring hover for essential actions.

## Runtime
Use event-driven updates where possible. Disconnect events when panels close or objects are destroyed. Debounce only where it preserves intent; never mask duplicate purchase or gameplay requests on the client without server checks.

## Verification
Inspect screenshots on representative aspect ratios, test keyboard/gamepad focus, text overflow, localization expansion, modal escape/back behavior and input spam. Record evidence.
