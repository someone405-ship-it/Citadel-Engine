# SPDX-License-Identifier: GPL-3.0-or-later
"""Game feature tree — what was added, what connects to what, synced to OpenSidian.

Stores a hierarchical feature map in the Citadel workspace and writes Markdown
notes with [[wikilinks]] so OpenSidian's graph shows connections.
"""
from __future__ import annotations

import json
import re
import time
import uuid
from pathlib import Path
from typing import Any, Optional

import citadel_paths

_STATE_NAME = "feature_tree.json"
_VAULT_NOTE = "Systems-Map.md"
_FEATURES_DIR = "Features"


def _workspace() -> Path:
    try:
        import citadel_workspace as cw

        return Path(cw.workspace_dir())
    except Exception:
        p = Path(citadel_paths.install_root()) / "workspace"
        p.mkdir(parents=True, exist_ok=True)
        return p


def _state_path() -> Path:
    return _workspace() / _STATE_NAME


def _empty_tree() -> dict[str, Any]:
    return {
        "version": 1,
        "updated_at": time.time(),
        "features": [],
        "edges": [],
    }


def _load() -> dict[str, Any]:
    path = _state_path()
    if not path.is_file():
        return _empty_tree()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return _empty_tree()
        data.setdefault("features", [])
        data.setdefault("edges", [])
        return data
    except Exception:
        return _empty_tree()


def _save(data: dict[str, Any]) -> None:
    data["updated_at"] = time.time()
    path = _state_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def _slug(name: str) -> str:
    s = re.sub(r"[^A-Za-z0-9]+", "-", (name or "feature").strip()).strip("-")
    return (s or "feature")[:60]


def get_tree() -> dict[str, Any]:
    data = _load()
    features = data.get("features") or []
    edges = data.get("edges") or []
    # Build nested tree view for UI
    by_id = {f["id"]: {**f, "children": []} for f in features if f.get("id")}
    roots = []
    for f in features:
        fid = f.get("id")
        parent = f.get("parent_id")
        if not fid or fid not in by_id:
            continue
        if parent and parent in by_id:
            by_id[parent]["children"].append(by_id[fid])
        else:
            roots.append(by_id[fid])
    return {
        "ok": True,
        "product": "Citadel Engine",
        "updated_at": data.get("updated_at"),
        "feature_count": len(features),
        "edge_count": len(edges),
        "features": features,
        "edges": edges,
        "tree": roots,
        "vault_note": _VAULT_NOTE,
    }


def add_feature(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    payload = payload or {}
    name = str(payload.get("name") or payload.get("feature") or "").strip()
    if not name:
        return {"ok": False, "error": "name required"}
    data = _load()
    fid = str(payload.get("id") or uuid.uuid4())[:12]
    parent_id = payload.get("parent_id") or payload.get("parent") or None
    if parent_id:
        parent_id = str(parent_id)
        if not any(f.get("id") == parent_id for f in data["features"]):
            parent_id = None
    feature = {
        "id": fid,
        "name": name,
        "slug": _slug(name),
        "parent_id": parent_id,
        "category": str(payload.get("category") or "system").strip() or "system",
        "status": str(payload.get("status") or "added").strip() or "added",
        "description": str(payload.get("description") or "").strip(),
        "studio_paths": payload.get("studio_paths") if isinstance(payload.get("studio_paths"), list) else [],
        "added_at": time.time(),
        "added_by": str(payload.get("added_by") or "user"),
    }
    # replace if same id
    data["features"] = [f for f in data["features"] if f.get("id") != fid]
    data["features"].append(feature)
    _save(data)
    sync = sync_to_opensidian()
    return {"ok": True, "feature": feature, "vault": sync}


def connect_features(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    payload = payload or {}
    src = str(payload.get("from") or payload.get("source") or "").strip()
    dst = str(payload.get("to") or payload.get("target") or "").strip()
    relation = str(payload.get("relation") or payload.get("type") or "depends_on").strip() or "depends_on"
    if not src or not dst:
        return {"ok": False, "error": "from and to required (feature ids or names)"}
    data = _load()

    def resolve(key: str) -> Optional[str]:
        for f in data["features"]:
            if f.get("id") == key or f.get("name") == key or f.get("slug") == key:
                return f.get("id")
        return None

    sid, tid = resolve(src), resolve(dst)
    if not sid or not tid:
        return {"ok": False, "error": "Unknown feature id/name for connection"}
    edge = {
        "id": str(uuid.uuid4())[:10],
        "from": sid,
        "to": tid,
        "relation": relation,
        "created_at": time.time(),
    }
    # dedupe
    data["edges"] = [
        e
        for e in data["edges"]
        if not (e.get("from") == sid and e.get("to") == tid and e.get("relation") == relation)
    ]
    data["edges"].append(edge)
    _save(data)
    sync = sync_to_opensidian()
    return {"ok": True, "edge": edge, "vault": sync}


def _render_ascii_tree(features: list[dict], edges: list[dict]) -> str:
    by_id = {f["id"]: f for f in features if f.get("id")}
    children: dict[str, list[str]] = {}
    roots = []
    for f in features:
        fid = f.get("id")
        parent = f.get("parent_id")
        if not fid:
            continue
        if parent and parent in by_id:
            children.setdefault(parent, []).append(fid)
        else:
            roots.append(fid)

    lines: list[str] = []

    def walk(fid: str, prefix: str, last: bool) -> None:
        f = by_id.get(fid) or {}
        branch = "└── " if last else "├── "
        status = f.get("status") or "added"
        cat = f.get("category") or "system"
        lines.append(f"{prefix}{branch}{f.get('name')} [{cat} · {status}]")
        kids = children.get(fid) or []
        next_prefix = prefix + ("    " if last else "│   ")
        for i, kid in enumerate(kids):
            walk(kid, next_prefix, i == len(kids) - 1)

    lines.append("Game / Experience")
    for i, rid in enumerate(roots):
        walk(rid, "", i == len(roots) - 1)

    if edges:
        lines.append("")
        lines.append("Connections")
        name_of = lambda i: (by_id.get(i) or {}).get("name") or i
        for e in edges:
            lines.append(f"  {name_of(e.get('from'))} —{e.get('relation')}→ {name_of(e.get('to'))}")
    return "\n".join(lines)


def sync_to_opensidian() -> dict[str, Any]:
    """Write Systems-Map.md + per-feature notes with [[wikilinks]] for OpenSidian graph."""
    data = _load()
    features = data.get("features") or []
    edges = data.get("edges") or []
    by_id = {f["id"]: f for f in features if f.get("id")}

    tree_text = _render_ascii_tree(features, edges)
    link_lines = []
    for f in features:
        link_lines.append(f"- [[{f.get('name')}]] — {f.get('category')} · {f.get('status')}")

    edge_lines = []
    for e in edges:
        a = (by_id.get(e.get("from")) or {}).get("name") or e.get("from")
        b = (by_id.get(e.get("to")) or {}).get("name") or e.get("to")
        edge_lines.append(f"- [[{a}]] `{e.get('relation')}` [[{b}]]")

    body = "\n".join(
        [
            "# Systems Map",
            "",
            "> Auto-generated by Citadel Engine feature tree. Edit via the app or MCP tools.",
            "",
            f"Updated: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(data.get('updated_at') or time.time()))}",
            f"Features: **{len(features)}** · Connections: **{len(edges)}**",
            "",
            "## Tree",
            "```",
            tree_text,
            "```",
            "",
            "## Features",
            *(link_lines or ["_No features yet._"]),
            "",
            "## Connections",
            *(edge_lines or ["_No connections yet._"]),
            "",
            "## How to use",
            "- Add a feature when you ship a system (Combat, Inventory, UI…).",
            "- Connect features (depends_on, uses, feeds).",
            "- Open this vault in OpenSidian and use **Graph view** to see links.",
            "",
        ]
    )

    written = []
    try:
        import citadel_workspace as cw

        cw.vault_write(_VAULT_NOTE, body, "citadel-feature-tree")
        written.append(_VAULT_NOTE)
        for f in features:
            fname = f.get("name") or f.get("slug") or "Feature"
            paths = f.get("studio_paths") or []
            related = []
            for e in edges:
                if e.get("from") == f.get("id"):
                    other = (by_id.get(e.get("to")) or {}).get("name")
                    if other:
                        related.append(f"- {e.get('relation')} → [[{other}]]")
                if e.get("to") == f.get("id"):
                    other = (by_id.get(e.get("from")) or {}).get("name")
                    if other:
                        related.append(f"- ← {e.get('relation')} [[{other}]]")
            note = "\n".join(
                [
                    f"# {fname}",
                    "",
                    f"Category: `{f.get('category')}`  ",
                    f"Status: `{f.get('status')}`  ",
                    f"Added by: `{f.get('added_by')}`",
                    "",
                    f.get("description") or "_No description._",
                    "",
                    "## Studio paths",
                    *( [f"- `{p}`" for p in paths] if paths else ["_None listed._"] ),
                    "",
                    "## Connected to",
                    *(related or ["_No links yet._"]),
                    "",
                    f"Parent: {('[['+(by_id.get(f.get('parent_id') or '') or {}).get('name','')+']]') if f.get('parent_id') else '_root_'}",
                    "",
                    "See also: [[Systems-Map]]",
                    "",
                ]
            )
            rel = f"{_FEATURES_DIR}/{_slug(fname)}.md"
            try:
                cw.vault_write(rel, note, "citadel-feature-tree")
                written.append(rel)
            except Exception:
                pass
        return {"ok": True, "written": written, "vault": "opensidian"}
    except Exception as exc:
        # Fallback: write under workspace/vault
        vault = _workspace() / "vault"
        vault.mkdir(parents=True, exist_ok=True)
        (vault / _VAULT_NOTE).write_text(body, encoding="utf-8")
        written.append(str(vault / _VAULT_NOTE))
        return {"ok": True, "written": written, "vault": "workspace-fallback", "note": str(exc)}
