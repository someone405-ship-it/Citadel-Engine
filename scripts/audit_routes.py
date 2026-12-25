# SPDX-License-Identifier: GPL-3.0-or-later
"""Strict HTTP route audit for a running Citadel Engine.

``selftest_ui.py`` checks the routes statically - it reads the source and
compares it with the routes the UI calls. This script does the same check
against a *running* engine: it calls every API path the web UI uses and
verifies that the answer is real JSON and not a broken connection.

A broken connection means the request handler raised, which used to happen
silently: the browser only saw "Failed to fetch" and never told anybody
which endpoint was broken.

Usage::

    python app.py --no-window          # in one terminal
    python scripts/audit_routes.py     # in another

The script skips ``/api/quit`` because calling it would shut the engine
down - it is exercised by hand instead.
"""
from __future__ import annotations

import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_BASE = "http://127.0.0.1:17614"

#: Paths that must not be called by an automated audit.
SKIP = {"/api/quit"}


def ui_api_paths() -> list[str]:
    """Every ``/api/...`` path the web UI talks to."""
    paths: set[str] = set()
    for js in sorted((ROOT / "app_ui").glob("*.js")):
        text = js.read_text(encoding="utf-8", errors="replace")
        for match in re.findall(r"['\"`](/api/[A-Za-z0-9_\-/\.]*)", text):
            if match not in SKIP:
                paths.add(match)
    return sorted(paths)


def request(base: str, path: str, method: str) -> tuple[int, bytes]:
    data = b"{}" if method == "POST" else None
    req = urllib.request.Request(base + path, data=data, method=method)
    if data:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()
    except Exception as exc:
        return 0, str(exc).encode()


def main() -> int:
    base = (sys.argv[1] if len(sys.argv) > 1 else DEFAULT_BASE).rstrip("/")
    paths = ui_api_paths()
    broken: list[tuple[str, str, int, str, bytes]] = []

    for path in paths:
        for method in ("GET", "POST"):
            status, body = request(base, path, method)
            if status == 0:
                broken.append((method, path, status, "connection broken - the handler raised", body))
                continue
            if not body:
                broken.append((method, path, status, "empty body", body))
                continue
            try:
                json.loads(body.decode("utf-8", "replace"))
            except Exception:
                broken.append((method, path, status, "body is not JSON", body[:160]))

    print(f"audited {len(paths)} UI API paths (GET + POST) against {base}")
    if not broken:
        print("OK - every path answers with JSON")
        return 0
    for method, path, status, note, body in broken:
        print(f"  !! {method:4s} {path:38s} status={status} {note} :: {body[:160]!r}")
    print(f"{len(broken)} broken answer(s)")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
