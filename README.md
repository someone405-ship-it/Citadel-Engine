# Citadel Engine 2.0.1

Local AI command center for **Roblox Studio** — cloud agents, local Ollama models, Sculta, OpenSidian, skills, and self-train memory.

## Run (Windows)

1. Extract the portable ZIP completely.
2. Install **Python 3.11+** (Add to PATH).
3. Double-click **`CitadelEngine.vbs`**.
4. Optional cinematic intro, then main UI.

For Local Chat: install [Ollama](https://ollama.com), then Pull **Qwen2.5-Coder 1.5B** inside the app.

## No WebView2 required

Citadel Engine **does not need the Microsoft Edge WebView2 Runtime** (or `pywebview`).
The desktop window is opened with one of these strategies, in this order:

| Strategy | What it uses | Extra install |
| --- | --- | --- |
| `qt` | Chromium bundled inside the optional `PyQt6-WebEngine` wheel | `pip install -r requirements-desktop.txt` |
| `browser` | Your operating system's default browser | none |
| `none` | Headless — the UI is still served on `http://127.0.0.1:17614/` | none |

Pick one explicitly with `--window=qt|browser|none`, or set it in *Settings → Window mode*.
The engine never refuses to start because a window runtime is missing.

## Highlights (2.0.1)

- **Advanced Hub** — floating button to every feature + diagnostics
- **Single / Dual / Local** agent modes
- **Effort** Low to Max + **Continuous / Debug / Research** loops
- **Self-train** skill library (`data/local_memory/`)
- **Polyglot** language packs (Luau, Python, C++, JS/TS)
- **Sculta Live 3D** + **OpenSidian** graph
- **Capability bridge** `/api/capabilities` + `/api/diagnostics/ping`
- **Feature tree** `/api/feature-tree` — what was added and how it connects
- Direct browser CDP (Claude / ChatGPT)

## Command line

```
python app.py                  # start the engine and open the UI
python app.py --no-window      # headless (service only)
python app.py --window=browser # force the browser window
python app.py --window=qt      # force the embedded Chromium window
python selftest_ui.py          # offline integrity checks (no server needed)
python scripts/audit_routes.py # live route check against a running engine
```

## License

GPL-3.0-or-later.
