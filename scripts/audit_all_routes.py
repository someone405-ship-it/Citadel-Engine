"""Audit *every* backend route, not only the ones the UI uses.

Finds the routes that raise at runtime even though the UI never calls them.
"""
from __future__ import annotations

import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path("/home/user/Citadel-Engine")
SKIP = {"/api/quit"}


def backend_routes() -> list[str]:
    routes: set[str] = set()
    for py in sorted(ROOT.glob("*.py")):
        text = py.read_text(encoding="utf-8", errors="replace")
        for match in re.findall(r"[\"'`](/api/[A-Za-z0-9_\-/\.]*)", text):
            routes.add(match)
    return sorted(routes)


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
    base = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:17614").rstrip("/")
    routes = [r for r in backend_routes() if r not in SKIP]
    broken = []
    for path in routes:
        for method in ("GET", "POST"):
            status, body = request(base, path, method)
            if status == 0:
                broken.append((method, path, status, "connection broken", body))
            elif not body:
                broken.append((method, path, status, "empty body", body))
            else:
                try:
                    json.loads(body.decode("utf-8", "replace"))
                except Exception:
                    broken.append((method, path, status, "not JSON", body[:160]))
    print(f"audited {len(routes)} backend routes (GET + POST) against {base}")
    for method, path, status, note, body in broken:
        print(f"  !! {method:4s} {path:42s} status={status} {note} :: {body[:160]!r}")
    print("OK - every route answers with JSON" if not broken else f"{len(broken)} broken answer(s)")
    return 0 if not broken else 1


if __name__ == "__main__":
    raise SystemExit(main())
