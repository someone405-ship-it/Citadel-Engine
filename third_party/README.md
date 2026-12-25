# third_party

Runtime code that ships with Citadel Engine. Everything in here has a
licence that allows redistribution, and nothing in here needs a separate
system install.

## `python/` — vendored `websockets`

The local MCP bridge (`bridge.py`) speaks WebSocket to the browser
extension and to Roblox Studio. Instead of asking the user to run
`pip install websockets`, the pure-Python `websockets` package (16.0) is
vendored here and put on `sys.path` at start-up.

- Upstream: https://github.com/python-websockets/websockets
- Licence: BSD 3-Clause (`python/WEBSOCKETS-LICENSE.txt`,
  `python/WEBSOCKETS-NOTICE.md`)
- Runtime requirement: **yes** - the bridge does not start without it.

`third_party/python` is the only folder copied into the release ZIP.

## Removed reference trees

Earlier revisions vendored the full upstream source trees of OpenSidian
(~42 MB), Sculta (~20 MB), the NovaScript generic adapter and the
ZeroScript mod specialist pack. None of them are imported, read or executed
by Citadel Engine at runtime, and bundling them made every clone and every
release needlessly heavy.

If a future feature needs to port code from those projects, fetch the
upstream repository directly instead of vendoring it:

- OpenSidian - https://github.com/opensidian/opensidian
- Sculta - https://github.com/sculta/sculta
