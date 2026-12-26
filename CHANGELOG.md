# Changelog

## 3.0.1

- Fixed the standalone `CitadelEngine.exe` not opening: the pywebview
  Windows GUI (`edgechromium`/WinForms + pythonnet `clr`) is now explicitly
  bundled via hidden imports, and the exe is built as onedir (no slow
  onefile extraction to `%TEMP%` on every launch).
- The app now always opens: if the native WebView2 window cannot start,
  the UI opens in the default browser and the app keeps running instead of
  exiting. `ZS_WINDOW_MODE=browser|native|none` overrides the window mode.
- Single-instance is enforced properly: launching again focuses the
  already-running app (native window or browser) and exits cleanly, even
  while the first copy is still starting or running on a fallback port.
  The instance lock is released on shutdown so a closed app never blocks
  the next launch.
- Frozen builds exit cleanly after the window closes (no zombie process
  holding the lock/ports), and logs/settings fall back to
  `%LOCALAPPDATA%\CitadelEngine` when the exe folder is read-only.
- URL-only MCP servers (e.g. hosted Figma) are skipped instead of crashing
  the bridge start with a `None` command; embedded bridge restart now
  hot-reloads instead of re-exec'ing the desktop app.
- Release workflow builds `CitadelEngine-win64.zip` (exe + `_internal`)
  and smoke-tests the real launch paths, including a second-instance
  launch while the first is running. Supersedes the broken 3.0.0 exe.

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
