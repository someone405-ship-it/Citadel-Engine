#!/usr/bin/env python3
"""Normalize legacy categories to the 10 visible Skills categories and enrich old playbooks."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"

LEGACY = {
    "UI/UX & Design": "UI", "UI": "UI", "UX & Interface": "UI", "Accessibility": "UI",
    "3D Modeling & Assets": "Building", "World Building": "Building", "Building": "Building", "Worldbuilding": "Building",
    "Roblox Development": "Game Cloning", "Game Cloning": "Game Cloning",
    "Animation & VFX": "Animations", "Animations": "Animations", "Animation": "Animations",
    "Cutscenes": "Cutscenes", "Combat & VFX": "Combat & VFX",
    "Scripting & Engineering": "Scripting", "Scripting": "Scripting", "Luau Engineering": "Scripting",
    "NPC & AI": "Gameplay", "AI & NPC Systems": "Gameplay", "Game Systems & Mechanics": "Gameplay", "Gameplay": "Gameplay", "Game Design": "Gameplay", "Combat & Movement": "Gameplay", "Economy & LiveOps": "Gameplay",
    "Audio & Music": "Polish", "Audio & VFX": "Polish", "Testing & QA": "Polish", "QA & Testing": "Polish", "Project Management": "Polish", "Automation & Tooling": "Polish", "Polish": "Polish",
    "Optimization & Performance": "Optimization", "Optimization": "Optimization", "Performance": "Optimization",
}
VALID = {"UI", "Building", "Game Cloning", "Animations", "Cutscenes", "Combat & VFX", "Scripting", "Gameplay", "Polish", "Optimization", "Custom"}

PROFILE_CHECKS = {
    "Game Cloning": "Confirm the actual game reference, target scope, place structure, legal asset provenance, and behavior parity evidence.",
    "Scripting": "Confirm type contracts, input validation, concurrency behavior, cleanup, failure semantics, and static/runtime diagnostics.",
    "UI": "Confirm real handlers, keyboard/touch/gamepad reachability, safe areas, long text, focus restoration, and empty/error/loading states.",
    "Building": "Confirm source provenance, scale, transforms, pivot, collision, attachments, traversal, and device-tier budget.",
    "Gameplay": "Confirm state transition coverage, target invalidation, navigation failure, server authority, update budget, and despawn cleanup.",
    "Animations": "Confirm rig support, animation priority, cancellation, marker semantics, pooling reset, cleanup, and visual readability.",
    "Cutscenes": "Confirm skip/abort behavior, multiplayer synchronization, restored controls, captions, and gameplay handoff.",
    "Combat & VFX": "Confirm server-confirmed timing, telegraph readability, effect budgets, accessibility controls, and cleanup.",
    "Polish": "Confirm repeatable QA, audio rights/provenance, accessibility, release readiness, and clear handoff evidence.",
    "Optimization": "Capture a baseline, identify the measured hotspot, set a target budget, compare like-for-like workloads, and guard against regressions.",
    "Custom": "Confirm the user-specific rules remain clearly scoped and do not conflict with project safety or explicit requirements.",
}


COMMON = """\n\n## Citadel Engine execution standard\n\nApply this playbook against the user's actual project, not an imagined clean-room project. Before changing anything, inspect the exact script, asset, instance, service, and relevant callers. Preserve existing naming, hierarchy, APIs, and saved data unless the request explicitly authorizes a migration. Extend an existing subsystem when it already owns the behavior; do not create a second manager, controller, datastore, event bus, or UI state source by accident.\n\nUse the smallest complete change that satisfies the request. Define the authoritative owner of every mutable value and validate untrusted inputs at that boundary. Give asynchronous work a timeout/cancellation/cleanup path where applicable. Make retries safe against duplicate effects. Keep expensive loops, queues, caches, NPC updates, and generated content bounded. Keep secrets and private player data out of prompts and logs.\n\nVerify more than file existence: inspect the final source, check references and syntax, exercise the relevant runtime path when available, and inspect output/errors. For Studio edits, read the exact target before editing and verify the resulting script after the edit. For generated assets, inspect scale, hierarchy, naming, and runtime integration. For UI, test all meaningful input methods and responsive states. For networked features, test malformed input, repeated requests, latency, disconnect, rejoin, and server authority.\n\nDo not claim a change, test, build, connection, or deployment succeeded unless a tool result or reproducible check proves it. Separate completed checks from checks that could not be run. When blocked, state the precise missing capability and provide the safest next action.\n"""


def main():
    changed = 0
    preserved_custom = 0
    for path in sorted(SKILLS.glob("*.md")):
        raw = path.read_text(encoding="utf-8", errors="replace")
        if not raw.startswith("---\n"):
            continue
        end = raw.find("\n---\n", 4)
        if end < 0:
            continue
        front, body = raw[4:end], raw[end + 5:]
        meta = {}
        for line in front.splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip().lower()] = v.strip().strip('"\'')
        old_category = meta.get("category", "Custom")
        if path.name.startswith("cat-"):
            continue
        blob = " ".join([path.stem, meta.get("name", ""), meta.get("tagline", ""), body[:2500]]).lower()
        if old_category == "Custom" and path.stem.startswith(("pro-npc-", "x-npc-")):
            target = "Gameplay"
        elif old_category == "Custom":
            target = "Custom"
            preserved_custom += 1
        elif old_category in LEGACY:
            target = LEGACY[old_category]
        elif old_category in VALID:
            target = old_category
        else:
            target = "Custom"
        # Preserve custom category exactly and move old categories into the visible set.
        front = re.sub(r"(?im)^category\s*:\s*.*$", f'category: "{target}"', front, count=1)
        if "category:" not in front:
            front += f'\ncategory: "{target}"'
        changed_body = body
        if "## Citadel Engine execution standard" not in body:
            changed_body = body.rstrip() + COMMON + f"\n## Category-specific quality gate\n\nFor **{target}**, {PROFILE_CHECKS[target]}\n"
        if front + changed_body != raw[4:end] + body:
            path.write_text("---\n" + front + "\n---\n" + changed_body.lstrip("\n"), encoding="utf-8", newline="\n")
            changed += 1
    print({"updated_legacy_playbooks": changed, "custom_playbooks_preserved": preserved_custom})

if __name__ == "__main__":
    main()
