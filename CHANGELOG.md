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
- Deleted the vendored upstream source trees in `third_party/` that nothing in
  Citadel Engine reads (OpenSidian ~42 MB, Sculta ~20 MB, the NovaScript
  adapter and the ZeroScript mod pack). Only the vendored `websockets`
  client is needed at runtime; the history still has the other trees.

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
  numbers. The UI reads it from `/api/status`.
- The system tray icon actually works now - `minimizeToTray` was a setting
  with no implementation behind it.
- The custom title bar works: `/api/window` used to ignore the requested
  action and always answered `"maximized": false`, so minimise, maximise,
  close and drag did nothing. `desktop_window.perform_action()` implements
  them, and closing honours `minimizeToTray`.
- The app_ui static fallback called `try_serve_ui_static()` with two
  arguments instead of three. Every request that was not on the explicit
  whitelist raised a `TypeError` and the connection was dropped without an
  answer - the 404 JSON never arrived.
- An exception inside a request handler now answers with a JSON 500 and is
  written to `logs/app_error.log` instead of silently breaking the
  connection.
- The HTTP server binds with `SO_REUSEADDR` again. Without it the engine
  could not re-bind its port right after a restart and silently drifted to a
  fallback port on every start.
- `citadel_kit_patch` was never imported, so the extra toolkit content
  (12 gates, 10 Luau modules, 4 genre rules) never reached the toolkit.
- The Engine Hub told the user to set `CITADEL_UNITY` & friends, but the
  engine registry reads `LUMA_UNITY` & friends, and the Feature Tree card
  did nothing when it was clicked.
- The bridge re-spawned a broken MCP server every 5-15 seconds with a wall
  of log lines. Restarts are backed off and the log is throttled to one line
  per minute.
- `CitadelEngine.cmd` runs whatever `python` resolves to. It now checks the
  Python version like the VBS and BAT launchers do.
- `selftest_ui.py` now checks that every `app_ui` asset is referenced, that
  every `/api/...` route the UI calls exists in the backend, and that no
  shipped file depends on the removed webview stack.

### Added

- `scripts/audit_routes.py` calls every API path the web UI uses against a
  running engine and fails when an answer is not valid JSON. The static
  selftest only compares source code, which is how the `TypeError` above
  survived.
- A **Desktop window mode** selector in Settings (`auto`, `qt`, `browser`,
  `none`) with `app_ui/window-mode.js` and the `/api/window/mode` endpoint.

### Changed

- The released ZIP no longer bundles the ~63 MB of vendored upstream sources
  in `third_party/`; only the vendored `websockets` client is required at
  runtime.
- CI verifies the JavaScript syntax, asserts there is no WebView2 dependency
  and packs the new sources. The release tag, the release body and the
  `START-HERE.txt` are all derived from the `VERSION` file.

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
