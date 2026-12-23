---
id: citadel-roblox-cross-platform-input
name: "Roblox Cross-Platform Input and Accessibility"
category: "UX Engineering"
tagline: "Design equivalent, accessible controls for touch, gamepad and keyboard/mouse."
enabled: true
mode: always
builtin: true
---
# Roblox Cross-Platform Input and Accessibility

## Input model
Use `ContextActionService` or a clear input abstraction to map actions rather than hard-coding device-specific behavior throughout gameplay scripts. Respect `PreferredInput`, touch control space, gamepad focus and keyboard/mouse precision. Prevent duplicate action firing when multiple input sources are active.

## Interface adaptation
Design around mobile safe areas, variable aspect ratios, text scaling, readable contrast and controller focus order. Provide clear selected, disabled, pressed, loading and error states. Avoid color-only communication and tiny touch targets. Keep essential gameplay controls reachable without obscuring the playfield.

## Accessibility
Support remappable or configurable bindings where feasible, hold/toggle options, reduced-motion settings for intense effects, captions or visual equivalents for important audio, and readable status feedback. Localize string tables and avoid hardcoded text in UI logic.

## Verification
Test touch, gamepad, keyboard/mouse, controller disconnect/reconnect, safe areas, text scaling and multiple display ratios. Capture screenshots or recordings at representative resolutions and record unresolved parity gaps.
