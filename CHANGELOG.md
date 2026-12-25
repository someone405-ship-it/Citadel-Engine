# Changelog

## 1.2.5 (main)

### Agent modes
- **Effort**: Low / Medium / High / XHigh / Max (Claude-style thoroughness budgets)
- **Run modes**: Once / Continuous / Debug / Research (Continuous keeps iterating until `[[DONE]]` or loop limit)
- Local Chat UI selectors for effort + run mode

### Local self-train
- Episode memory under `data/local_memory/episodes/`
- **Train from run** synthesizes Markdown skills under `data/local_memory/skills/`
- Future chats recall matching skills into the prompt (Voyager-style skill library — **not** GPU weight fine-tuning)

### Polyglot
- Language packs: Luau, Lua, Python, C++, JS/TS, HTML/CSS, SQL, GLSL, shell
- Skills: `polyglot-coding-languages.md`, `continuous-agent-loop.md`, `local-self-train-memory.md`

### Files
- `agent_modes.py`, `polyglot_langs.py`, `citadel_local_runtime.py`, updated `local-chat.js`, `launch_desktop.py`

## 1.2.4
- Version sync, agent bar Single/Dual, package selftest

## 1.2.2
- Portable ZIP VBS-first release
