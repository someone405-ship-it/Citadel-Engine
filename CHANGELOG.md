# Changelog

## 3.0.0

- Sculta Live 3D Studio: real WebGL viewer (three.js) with orbit, pan, zoom and fit controls
- Sculta: open a Sculta build's model.glb by picker or drag-and-drop, with an Original finish that keeps the model's own materials
- Sculta: material and texture finishes applied to the 3D model (steel, gunmetal, carbon, checker, grid, hazard, matte, x-ray)
- Black and gray HUD theme across the shell, AI workspace tab bar above the chatbox, and owner shout-out bubble
- App icon (app_icon/citadel-engine-256.png) used in the browser tab, splash, sidebar, home hero, and studio headers
- Symbol glyphs replaced with line icons so no emoji render
- Fixed: chat, Advanced Hub, hotkeys, CRT startup, and base stylesheet were not served to the UI
- Fixed: engines.js and nexus-branding.js were not served
- Added: API endpoints for capabilities, diagnostics ping, feature tree, Windows install status, and local model status; actions not available in this build return a clear error
- Added: RunReleaseWorkflow.vbs starts the Build Windows Release workflow from Windows

## 2.0.0

- App version follows the VERSION file (desktop launch + branding)
- HTTP patches bind AppHandler directly
- Local effort presets pass temperature and num_predict into Ollama
- Auto-train condition is explicit
- Startup HTML injects owner bubble, agent bar, local chat, Advanced Hub, hotkeys
- Advanced Hub no longer sits on top of the owner bubble
- Local Chat shows auto-train results
- Package gate includes local chat, hub, and capability bridge

## 1.3.0

- Advanced Hub, capability bridge, continuous runtime, polyglot skills

## 1.2.4

- Agent bar Single/Dual, package selftest, version sync
