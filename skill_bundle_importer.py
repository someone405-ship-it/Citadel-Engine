# SPDX-License-Identifier: GPL-3.0-or-later
"""Safe importer for Agent Skill ZIP bundles.

Only Markdown/text/JSON skill instructions and approved resource folders are
copied. Executables, scripts, images, symlinks, and arbitrary repository files
are never installed into the live skill library.
"""
from __future__ import annotations

import os
import pathlib
import shutil
import stat
import tempfile
import zipfile
from typing import Any

import skills_manager

MAX_ARCHIVE_BYTES = 5 * 1024 * 1024
MAX_ENTRIES = 250
MAX_ENTRY_BYTES = 2 * 1024 * 1024
MAX_TOTAL_BYTES = 20 * 1024 * 1024
ALLOWED_DIRS = {"references", "workflows", "templates", "docs", "examples", "evals", "agents"}
ALLOWED_SUFFIXES = {".md", ".markdown", ".txt", ".json", ".yaml", ".yml"}


def infer_category(skill_id: str, name: str, description: str, body: str) -> str:
    """Infer one of the ten screenshot categories; Custom remains user-authored."""
    import re

    blob = " ".join((skill_id, name, description, body[:3000])).lower().replace("_", " ").replace("-", " ")
    rules = [
        ("Cutscenes", r"\b(cutscene|cutscenes|cinematic|storyboard|sequencer|camera choreography)\b"),
        ("Combat & VFX", r"\b(combat|vfx|particle|hit effect|impact effect|projectile|ability effect|explosion)\b"),
        ("UI", r"\b(ui|ux|interface|hud|menu|accessibility|screen design)\b"),
        ("Building", r"\b(building|world|environment|terrain|map|level design|3d model|mesh|architecture|modular kit)\b"),
        ("Animations", r"\b(animation|animator|rigging|motor6d|keyframe|motion capture)\b"),
        ("Scripting", r"\b(luau|lua|script|scripting|module|remote event|networking|datastore|security|mcp|tooling|api)\b"),
        ("Gameplay", r"\b(gameplay|npc|pathfinding|ai|game system|mechanic|economy|progression|quest|inventory|combat system|matchmaking)\b"),
        ("Optimization", r"\b(optimization|performance|profiling|memory budget|frame time|scalability|streaming enabled)\b"),
        ("Polish", r"\b(audio|music|sound|testing|test plan|qa|release|project management|localization|accessibility audit|quality)\b"),
        ("Game Cloning", r"\b(clone|cloning|recreation|reverse engineering|game analysis|game replication)\b"),
    ]
    for category, pattern in rules:
        if re.search(pattern, blob):
            return category
    return "Game Cloning"


def _safe_member_path(raw_name: str) -> pathlib.PurePosixPath | None:
    name = str(raw_name or "").replace("\\", "/")
    path = pathlib.PurePosixPath(name)
    if not name or path.is_absolute() or any(part in ("", ".", "..") for part in path.parts):
        return None
    if path.parts and (":" in path.parts[0] or path.parts[0].startswith("~")):
        return None
    return path


def _is_regular_or_directory(info: zipfile.ZipInfo) -> bool:
    mode = (info.external_attr >> 16) & 0xFFFF
    file_type = stat.S_IFMT(mode)
    return file_type in (0, stat.S_IFREG, stat.S_IFDIR)


def _skill_info(zf: zipfile.ZipFile, entry: zipfile.ZipInfo, tmp_root: str) -> dict[str, Any]:
    raw = zf.read(entry)
    if len(raw) > MAX_ENTRY_BYTES:
        raise ValueError(f"Skill entry exceeds the per-file limit: {entry.filename}")
    content = raw.decode("utf-8-sig", errors="strict").replace("\r\n", "\n").replace("\r", "\n")
    if "\x00" in content or len(content.strip()) < 40:
        raise ValueError(f"Not a valid skill document: {entry.filename}")
    folder = os.path.join(tmp_root, "parse", str(len(os.listdir(os.path.join(tmp_root, "parse")))))
    os.makedirs(folder, exist_ok=True)
    skill_path = os.path.join(folder, "SKILL.md")
    with open(skill_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(content)
    parsed = skills_manager._parse_skill_file(skill_path, include_content=True)
    # Agent Skills commonly provide `name` but no Citadel Engine-specific `id`.
    # Use that stable name before falling back to the folder containing SKILL.md.
    skill_folder = entry.filename.replace("\\", "/").split("/")[-2] if "/" in entry.filename else "imported-roblox-skill"
    parsed["id"] = skills_manager._slugify(parsed.get("name") or skill_folder)
    if parsed["id"] in ("skill", ""):
        parsed["id"] = skills_manager._slugify(skill_folder)
    if parsed.get("category") == "Custom":
        parsed["category"] = infer_category(parsed["id"], parsed["name"], parsed.get("description", ""), parsed.get("content", ""))
    return parsed


def import_skill_zip_bytes(data: bytes, source_label: str = "uploaded ZIP", skills_dir: str | None = None) -> dict[str, Any]:
    """Safely import one or more SKILL.md bundles from a ZIP archive."""
    if not isinstance(data, (bytes, bytearray)) or not data:
        raise ValueError("Choose a non-empty Agent Skills ZIP file.")
    if len(data) > MAX_ARCHIVE_BYTES:
        raise ValueError(f"ZIP exceeds the {MAX_ARCHIVE_BYTES // (1024 * 1024)} MiB upload limit.")
    target_root = os.path.abspath(skills_dir or skills_manager.SKILLS_DIR)
    os.makedirs(target_root, exist_ok=True)

    try:
        zf_context = zipfile.ZipFile(__import__("io").BytesIO(data), "r")
    except (zipfile.BadZipFile, OSError) as exc:
        raise ValueError("The uploaded file is not a valid ZIP archive.") from exc

    with zf_context as zf:
        infos = zf.infolist()
        if not infos or len(infos) > MAX_ENTRIES:
            raise ValueError(f"ZIP must contain between 1 and {MAX_ENTRIES} entries.")
        total_size = 0
        safe_entries: dict[str, zipfile.ZipInfo] = {}
        skill_entries: list[zipfile.ZipInfo] = []
        for info in infos:
            path = _safe_member_path(info.filename)
            if path is None or not _is_regular_or_directory(info):
                raise ValueError(f"Unsafe ZIP entry rejected: {info.filename}")
            if info.is_dir():
                continue
            if info.file_size < 0 or info.file_size > MAX_ENTRY_BYTES:
                raise ValueError(f"ZIP entry is too large: {info.filename}")
            total_size += info.file_size
            if total_size > MAX_TOTAL_BYTES:
                raise ValueError("ZIP expands beyond the 20 MiB safety limit.")
            normalized = path.as_posix()
            if normalized in safe_entries:
                raise ValueError(f"ZIP contains a duplicate path: {normalized}")
            safe_entries[normalized] = info
            if path.name.lower() == "skill.md":
                skill_entries.append(info)
        if not skill_entries:
            raise ValueError("No SKILL.md entrypoint was found in the ZIP. Expected Agent Skills folder(s).")
        if len(skill_entries) > 80:
            raise ValueError("A single ZIP may import at most 80 skills.")

        with tempfile.TemporaryDirectory(prefix="citadel-skill-import-") as temp_root:
            parse_root = os.path.join(temp_root, "parse")
            os.makedirs(parse_root)
            parsed_skills = [_skill_info(zf, entry, temp_root) for entry in skill_entries]
            ids = [skills_manager._slugify(item.get("id") or item.get("name")) for item in parsed_skills]
            if len(set(ids)) != len(ids):
                raise ValueError("The ZIP contains multiple skills with the same ID. Rename their IDs before importing.")

            existing_ids = {skill["id"] for skill in skills_manager.list_skills(include_content=False)} if skills_dir is None or os.path.abspath(skills_manager.SKILLS_DIR) == target_root else set()
            if skills_dir is not None and target_root != os.path.abspath(skills_manager.SKILLS_DIR):
                for current, dirs, names in os.walk(target_root):
                    for name in names:
                        if name.lower() == "skill.md" or name.lower().endswith((".md", ".markdown")):
                            try:
                                existing_ids.add(skills_manager._parse_skill_file(os.path.join(current, name), include_content=False)["id"])
                            except Exception:
                                pass

            imported, duplicates = [], []
            # Keep all files inside a hidden staging directory until the whole ZIP
            # has been validated. Each skill directory is then atomically moved.
            staging = tempfile.mkdtemp(prefix=".import-staging-", dir=target_root)
            try:
                common_licenses = [
                    (path, info) for path, info in safe_entries.items()
                    if pathlib.PurePosixPath(path).name.lower() in ("license", "license.txt", "notice", "notice.txt")
                ]
                for entry, parsed in zip(skill_entries, parsed_skills):
                    sid = skills_manager._slugify(parsed["id"])
                    parsed["id"] = sid
                    if sid in existing_ids:
                        duplicates.append({"id": sid, "name": parsed["name"]})
                        continue
                    bundle_root = pathlib.PurePosixPath(entry.filename).parent
                    staged_dir = os.path.join(staging, sid)
                    os.makedirs(staged_dir, exist_ok=True)
                    parsed["enabled"] = True
                    parsed["builtin"] = False
                    parsed["mode"] = "always"
                    skill_markdown = skills_manager._serialize_skill(parsed)
                    with open(os.path.join(staged_dir, "SKILL.md"), "w", encoding="utf-8", newline="\n") as handle:
                        handle.write(skill_markdown)

                    copied = 0
                    for archive_path, info in safe_entries.items():
                        p = pathlib.PurePosixPath(archive_path)
                        try:
                            rel = p.relative_to(bundle_root)
                        except ValueError:
                            continue
                        if not rel.parts or rel.parts[0].lower() not in ALLOWED_DIRS:
                            continue
                        if p.suffix.lower() not in ALLOWED_SUFFIXES or any(part.startswith(".") for part in rel.parts):
                            continue
                        rel_text = rel.as_posix()
                        if len(rel_text) > 220:
                            continue
                        raw = zf.read(info)
                        text = raw.decode("utf-8-sig", errors="strict").replace("\r\n", "\n").replace("\r", "\n")
                        if "\x00" in text:
                            continue
                        out_path = os.path.join(staged_dir, *rel.parts)
                        os.makedirs(os.path.dirname(out_path), exist_ok=True)
                        with open(out_path, "w", encoding="utf-8", newline="\n") as handle:
                            handle.write(text)
                        copied += 1

                    # Preserve a per-skill licence/notice where present, or retain
                    # the repository's top-level licence as a documented resource.
                    local_licences = []
                    for archive_path, info in safe_entries.items():
                        p = pathlib.PurePosixPath(archive_path)
                        try:
                            rel = p.relative_to(bundle_root)
                        except ValueError:
                            continue
                        if len(rel.parts) == 1 and rel.name.lower() in ("license", "license.txt", "notice", "notice.txt"):
                            local_licences.append((rel.name, info))
                    licences = local_licences or [(pathlib.PurePosixPath(path).name, info) for path, info in common_licenses[:1]]
                    if licences:
                        docs_dir = os.path.join(staged_dir, "docs")
                        os.makedirs(docs_dir, exist_ok=True)
                        for license_name, info in licences:
                            raw = zf.read(info)
                            license_text = raw.decode("utf-8-sig", errors="replace")
                            if len(license_text) <= 100_000 and "\x00" not in license_text:
                                with open(os.path.join(docs_dir, "UPSTREAM-LICENSE.md"), "w", encoding="utf-8") as handle:
                                    handle.write(f"# Upstream {license_name}\n\nSource archive: {source_label}\n\n```text\n{license_text}\n```\n")
                                break
                    docs_dir = os.path.join(staged_dir, "docs")
                    os.makedirs(docs_dir, exist_ok=True)
                    with open(os.path.join(docs_dir, "SOURCE.md"), "w", encoding="utf-8") as handle:
                        handle.write(f"# Source and import notes\n\nImported from `{source_label}`.\n\nOnly the skill entrypoint and safe text resources were copied. Executable files, scripts, binaries, images, and arbitrary repository files were not installed.\n")
                    imported.append({"id": sid, "name": parsed["name"], "category": parsed["category"], "resources": copied})
                    existing_ids.add(sid)

                # Atomic per-skill moves; no existing skill is overwritten.
                for item in imported:
                    staged_dir = os.path.join(staging, item["id"])
                    target_dir = os.path.join(target_root, item["id"])
                    if os.path.exists(target_dir):
                        duplicates.append({"id": item["id"], "name": item["name"]})
                        continue
                    os.replace(staged_dir, target_dir)
                imported = [item for item in imported if os.path.isdir(os.path.join(target_root, item["id"]))]
            finally:
                shutil.rmtree(staging, ignore_errors=True)

    return {
        "source": source_label,
        "imported": imported,
        "duplicates": duplicates,
        "imported_count": len(imported),
        "duplicate_count": len(duplicates),
    }
