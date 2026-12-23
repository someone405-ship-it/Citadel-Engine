# SPDX-License-Identifier: GPL-3.0-or-later
"""Read-only quality checks for Citadel Engine skill playbooks and bundle resources."""
from __future__ import annotations

import os
import re
import time
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import unquote, urlsplit

import skills_manager

_LINK_RE = re.compile(r"!?\[[^\]]*\]\(\s*(?:<([^>]+)>|([^\s)]+))")
_FRONTMATTER_MODE_RE = re.compile(r"^mode\s*:\s*([^\s#]+)", re.IGNORECASE | re.MULTILINE)
_FENCE_RE = re.compile(r"```.*?```|~~~.*?~~~", re.DOTALL)


def audit_skill_library(root: str | os.PathLike | None = None, max_issues: int = 300) -> dict:
    """Audit the skill catalog without changing any files or loading executables.

    Checks canonical skill entrypoints only: root-level markdown and nested
    SKILL.md files. Local markdown links are resolved relative to their skill
    directory and are never followed outside the skill library root.
    """
    root_path = Path(root or skills_manager.SKILLS_DIR).resolve()
    issues: list[dict] = []
    seen_ids: dict[str, str] = {}
    seen_names: dict[str, str] = {}
    category_counts: Counter[str] = Counter()
    total = 0
    enabled = 0
    bytes_total = 0
    files: list[Path] = []

    def add(severity: str, code: str, path: Path, message: str, skill_id: str = "") -> None:
        issues.append({
            "severity": severity,
            "code": code,
            "file": path.relative_to(root_path).as_posix(),
            "skill_id": skill_id,
            "message": message,
        })

    if not root_path.is_dir():
        return {
            "ok": False, "status": "fail", "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "summary": {"total": 0, "enabled": 0, "errors": 1, "warnings": 0, "info": 0},
            "categories": {}, "issues": [{"severity": "error", "code": "skills-root-missing", "file": "", "skill_id": "", "message": "The skills directory does not exist."}],
            "truncated": False,
        }

    for current, dirs, names in os.walk(root_path, followlinks=False):
        current_path = Path(current)
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d != "__pycache__" and not (current_path / d).is_symlink())
        depth = len(current_path.relative_to(root_path).parts)
        for name in sorted(names):
            low = name.lower()
            if not low.endswith((".md", ".markdown")) or low in {"readme.md", "readme.markdown"}:
                continue
            # Match the app's indexer: top-level Markdown and nested SKILL.md only.
            if depth == 0 or low == "skill.md":
                candidate = current_path / name
                if candidate.is_symlink() or not candidate.is_file():
                    add("error", "unsafe-skill-entry", candidate, "Skill entrypoint must be a regular file, not a symlink.")
                    continue
                files.append(candidate)

    for path in sorted(files, key=lambda p: p.relative_to(root_path).as_posix().lower()):
        total += 1
        rel = path.relative_to(root_path).as_posix()
        try:
            raw_bytes = path.read_bytes()
            bytes_total += len(raw_bytes)
            raw = raw_bytes.decode("utf-8-sig", errors="strict").replace("\r\n", "\n").replace("\r", "\n")
            parsed = skills_manager._parse_skill_file(str(path), include_content=True)
        except UnicodeDecodeError:
            add("error", "invalid-utf8", path, "Skill file is not valid UTF-8.")
            continue
        except Exception as exc:
            add("error", "parse-error", path, f"Skill could not be parsed: {type(exc).__name__}: {exc}")
            continue

        sid = parsed.get("id", "")
        name_key = re.sub(r"[^a-z0-9]+", "", str(parsed.get("name", "")).lower())
        category = parsed.get("category", "Custom")
        category_counts[category] += 1
        enabled += int(bool(parsed.get("enabled", True)))

        nested_agent_skill = path.name.lower() == "skill.md" and path.parent != root_path
        if sid in seen_ids:
            duplicate_message = f"Duplicate skill ID '{sid}' also appears in {seen_ids[sid]} and is indexed once."
            # Imported Agent Skills may also have a flat Citadel Engine compatibility
            # copy. Keep that visible as informational rather than a false failure.
            add("info", "duplicate-id-indexed-once", path, duplicate_message, sid)
        else:
            seen_ids[sid] = rel
        if name_key and name_key in seen_names:
            add("info", "duplicate-title", path, f"The same display title is also used by {seen_names[name_key]}; titles may be reused across categories.", sid)
        elif name_key:
            seen_names[name_key] = rel

        if not raw.startswith("---\n"):
            add("warning", "missing-frontmatter", path, "Skill has no YAML-style frontmatter; add discoverable name and description metadata.", sid)
        else:
            end = raw.find("\n---\n", 4)
            if end < 0:
                add("error", "unclosed-frontmatter", path, "Frontmatter starts with --- but has no closing delimiter.", sid)
            else:
                fm = raw[4:end]
                mode_match = _FRONTMATTER_MODE_RE.search(fm)
                if not mode_match and not nested_agent_skill:
                    add("warning", "missing-mode", path, "Frontmatter does not explicitly declare mode: always.", sid)
                elif mode_match and mode_match.group(1).strip().strip('"\'').lower() != "always":
                    add("error", "non-always-mode", path, "Skill metadata must use mode: always.", sid)
                required_fields = ("name", "description") if nested_agent_skill else ("id", "name", "category")
                for required in required_fields:
                    if not re.search(rf"^{required}\s*:\s*\S", fm, re.IGNORECASE | re.MULTILINE):
                        add("warning", f"missing-{required}", path, f"Frontmatter is missing '{required}'.", sid)

        body = parsed.get("content", "")
        body_chars = len(body.strip())
        if body_chars < 120:
            add("warning", "thin-playbook", path, f"Playbook has only {body_chars} body characters; add actionable steps, constraints and verification.", sid)
        elif body_chars > 100_000:
            add("warning", "oversized-playbook", path, f"Playbook is {body_chars:,} characters; split long reference material into linked resources.", sid)
        if len(raw_bytes) > 2 * 1024 * 1024:
            add("warning", "large-file", path, "Skill entrypoint exceeds 2 MiB; move supporting material into separate references.", sid)

        # Exclude fenced code to avoid interpreting sample Luau strings as links.
        link_scan = _FENCE_RE.sub("", body)
        skill_dir = path.parent.resolve()
        for match in _LINK_RE.finditer(link_scan):
            target = (match.group(1) or match.group(2) or "").strip()
            if not target or target.startswith("#"):
                continue
            if target.startswith(("//", "\\\\")):
                continue
            parsed_url = urlsplit(target)
            if parsed_url.scheme or parsed_url.netloc:
                continue
            local_target = unquote(parsed_url.path)
            if not local_target:
                continue
            resolved = (skill_dir / local_target).resolve()
            try:
                resolved.relative_to(root_path)
            except ValueError:
                add("error", "link-escapes-library", path, f"Local reference '{target}' resolves outside the skills directory.", sid)
                continue
            if not resolved.is_file():
                add("warning", "broken-local-link", path, f"Local reference '{target}' does not exist.", sid)

    counts = Counter(issue["severity"] for issue in issues)
    status = "fail" if counts["error"] else "warn" if counts["warning"] else "healthy"
    limited = issues[:max(1, min(int(max_issues or 300), 1000))]
    return {
        "ok": True,
        "status": status,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "summary": {
            "total": total,
            "enabled": enabled,
            "errors": counts["error"],
            "warnings": counts["warning"],
            "info": counts["info"],
            "bytes": bytes_total,
        },
        "categories": dict(sorted(category_counts.items(), key=lambda item: item[0].lower())),
        "issues": limited,
        "truncated": len(issues) > len(limited),
    }
