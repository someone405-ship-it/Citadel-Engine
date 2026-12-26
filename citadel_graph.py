# SPDX-License-Identifier: GPL-3.0-or-later
"""Vault connection graph with purposes (2.2.0) — original code.

Builds the "what is connected to what, and why" map the OpenSidian preview
shows: every vault note becomes a node whose *purpose* is read from its
frontmatter (purpose/description) or first paragraph; edges come from
[[wikilinks]], from notes mentioning a Luau toolkit module, and to
dangling targets that do not exist yet (so missing links are visible,
not silently dropped). Read-only and symlink-safe.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

_WIKILINK = re.compile(r"\[\[([^\]]{1,500})\]\]")
_TAG = re.compile(r"(?<![\w/])#([A-Za-z0-9_][A-Za-z0-9_/-]{0,63})")
_MAX_BYTES = 1_000_000


def _frontmatter(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    if not text.startswith("---"):
        return out
    end = text.find("\n---", 3)
    if end < 0:
        return out
    for line in text[3:end].splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip().lower()
        value = value.strip().strip('"').strip("'")
        if key and value and not value.startswith(("[", "{")):
            out[key] = value[:400]
    return out


def _first_paragraph(body: str) -> str:
    for block in re.split(r"\n\s*\n", body):
        text = " ".join(block.split())
        if not text or text.startswith(("#", "!", "|", "-", ">", "```")):
            continue
        # Strip inline markdown for a readable one-liner.
        text = re.sub(r"\[\[([^\]|]+)(\|[^\]]+)?\]\]", r"\1", text)
        text = re.sub(r"[*_`>#]", "", text).strip()
        if text:
            return text[:280]
    return ""


def _purpose(fm: dict[str, str], body: str, rel: str) -> str:
    for key in ("purpose", "description", "desc", "summary", "about"):
        if fm.get(key):
            return fm[key]
    para = _first_paragraph(body)
    if para:
        return para
    folder = Path(rel).parent.name
    return f"Vault note in {folder}/ — no description yet." if folder not in ("", ".") else "Vault note — no description yet."


def build_connections(vault_dir: Path, modules: list[dict[str, Any]] | None = None,
                      max_notes: int = 300) -> dict[str, Any]:
    vault_dir = Path(vault_dir)
    notes: dict[str, dict[str, Any]] = {}   # rel path -> node
    by_stem: dict[str, str] = {}
    if vault_dir.is_dir():
        files = sorted((p for p in vault_dir.rglob("*.md")
                        if p.is_file() and not p.is_symlink() and p.stat().st_size <= _MAX_BYTES),
                       key=lambda p: str(p.relative_to(vault_dir)).casefold())
    else:
        files = []
    bodies: dict[str, str] = {}
    for path in files[: max(1, min(500, int(max_notes or 300)))]:
        rel = path.relative_to(vault_dir).as_posix()
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        bodies[rel] = text
        body = text.split("\n---", 1)[-1] if text.startswith("---") else text
        fm = _frontmatter(text)
        title = fm.get("title") or next((ln.lstrip("# ").strip() for ln in body.splitlines()
                                         if ln.startswith("# ")), "") or path.stem
        tags = sorted({t.casefold() for t in _TAG.findall(body)})
        fm_tags = fm.get("tags", "")
        if fm_tags:
            tags = sorted(set(tags) | {t.strip().strip("[]\"'").casefold() for t in fm_tags.split(",") if t.strip()})
        notes[rel] = {
            "id": rel, "type": "note", "title": title,
            "purpose": _purpose(fm, body, rel),
            "tags": tags, "links_out": 0, "links_in": 0,
        }
        by_stem.setdefault(path.stem.casefold(), rel)

    edges: list[dict[str, Any]] = []
    seen: set[tuple[str, str, str]] = set()

    def add_edge(source: str, target: str, kind: str, label: str = "") -> None:
        key = (source, target, kind)
        if key in seen or source == target:
            return
        seen.add(key)
        edges.append({"source": source, "target": target, "kind": kind, "label": label})
        if source in notes:
            notes[source]["links_out"] += 1
        if target in notes:
            notes[target]["links_in"] += 1

    for rel, text in bodies.items():
        for raw in _WIKILINK.findall(text):
            target_text = raw.split("|", 1)[0].split("#", 1)[0].strip().replace("\\", "/").strip("/")
            if not target_text:
                continue
            stem = Path(target_text).stem.casefold()
            dest = None
            for cand in (target_text, target_text + ".md"):
                if cand in notes:
                    dest = cand
                    break
            if dest is None:
                dest = by_stem.get(stem)
            if dest is None:
                dangling_id = f"missing:{stem}"
                if dangling_id not in notes:
                    notes[dangling_id] = {
                        "id": dangling_id, "type": "missing", "title": Path(target_text).stem,
                        "purpose": "Linked from the vault but this note does not exist yet — create it to close the loop.",
                        "tags": [], "links_out": 0, "links_in": 0,
                    }
                dest = dangling_id
                add_edge(rel, dest, "missing_link", target_text)
            else:
                add_edge(rel, dest, "links", target_text)

    # Luau toolkit modules as first-class nodes; a note mentioning a module
    # id/name gets a "uses" edge, which is how scripts connect to systems.
    for mod in modules or []:
        mid = str(mod.get("id") or "")
        if not mid:
            continue
        nid = f"module:{mid}"
        notes[nid] = {
            "id": nid, "type": "module", "title": str(mod.get("name") or mid),
            "purpose": str(mod.get("description") or "Luau toolkit module."),
            "tags": [str(mod.get("category") or "module")], "links_out": 0, "links_in": 0,
        }
        needles = {mid.casefold(), str(mod.get("name") or "").casefold()}
        for rel, text in bodies.items():
            hay = text.casefold()
            if any(n and n in hay for n in needles):
                add_edge(rel, nid, "uses_module", mid)

    node_list = sorted(notes.values(), key=lambda n: (n["type"], n["title"].casefold()))
    return {
        "ok": True, "vault": str(vault_dir),
        "nodes": node_list, "edges": edges,
        "stats": {
            "notes": sum(1 for n in node_list if n["type"] == "note"),
            "modules": sum(1 for n in node_list if n["type"] == "module"),
            "missing": sum(1 for n in node_list if n["type"] == "missing"),
            "edges": len(edges),
        },
    }
