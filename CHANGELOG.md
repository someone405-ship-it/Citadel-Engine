# Changelog

## 2.0.1

### Removed

- **Microsoft Edge WebView2 Runtime is no longer required.** The launcher no
  longer installs or imports `pywebview`, and nothing asks the user to repair
  the WebView2 runtime. `desktop_window.py` replaces it with a layered window
  strategy: the Chromium bundled in `PyQt6-WebEngine` (native window), the
  operating system's default browser, or headless.
- Deleted dead UI files that were never loaded: `app_ui/app-controller.js`
  (an outdated duplicate of the built `app.js`) and
  `app_ui/citadel-ui-boot.js`.

### Fixed

- Every UI module is now declared once in `app_ui/index.html`. The old mix of
  runtime injection and dynamic loading executed eight scripts twice
  (`crt-startup`, `sculta-studio`, `opensidian-graph`, `owner-bubble`,
  `agent-mode-bar`, `local-chat`, `advanced-hub`, `ce-hotkeys`).
- The engine no longer depends on the launcher: `python app.py` now applies
  the same runtime patches as `CitadelEngine.vbs`, so `/engines.js`,
  `/nexus-branding.js`, `/api/local/*`, `/api/capabilities` and
  `/api/diagnostics/ping` no longer return 404.
- The runtime patches bind to the *running* app module. Started with
  `python app.py` they used to patch a second, unused copy of the module.
- Missing backend routes for two shipped UI panels: `/api/feature-tree*`
  (Feature Tree) and `/api/windows-install/*` (Start Menu installer).
- The `figma` entry in `config.json` is a remote MCP server. The stdio bridge
  tried to spawn it as `command: None` and crash-looped forever. Remote
  servers now live in `remoteMcpServers` and are skipped with a clear log.
- The version is read from the single `VERSION` file everywhere (app, bridge,
  MCP server info, installer registry, CI release) instead of four different
  numbers.
- The system tray icon actually works now - `minimizeToTray` was a setting
  with no implementation behind it.
- `selftest_ui.py` now checks that every `app_ui` asset is referenced, that
  every `/api/...` route the UI calls exists in the backend, and that no
  shipped file depends on the removed webview stack.

### Changed

- The released ZIP no longer bundles the ~63 MB of vendored upstream sources
  in `third_party/`; only the vendored `websockets` client is required at
  runtime.
- CI verifies the JavaScript syntax, asserts there is no WebView2 dependency
  and packs the new sources.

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
