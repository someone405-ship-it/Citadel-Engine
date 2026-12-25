# third_party

Vendored third-party material that ships with Citadel Engine.

| Folder | What it is | Needed at runtime? |
| --- | --- | --- |
| `python/` | Vendored pure-Python **websockets 16.0** client (plus its licence/notice). The local MCP bridge uses it so a fresh install works without `pip install`. | **Yes** |
| `opensidian-source/` | Upstream source of [OpenSidian](https://github.com/) (the Tauri/Rust Markdown studio used for the vault graph). Reference material only - the app runs the packaged `extras/opensidian/OpenSidian.exe`. | No |
| `sculta-source/` | Upstream source of **Sculta** (the Rust/WASM 3D studio). Reference material only - the app runs the packaged `tools/sculta/sculta.exe`. | No |
| `novascript-generic-adapter/` | Licence and attribution for the generic NovaScript adapter. | No |

Only `third_party/python` is copied into the released portable ZIP, which keeps
the download ~63 MB smaller. The remaining folders stay in the repository for
provenance and licence compliance.
