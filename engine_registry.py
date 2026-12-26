# SPDX-License-Identifier: GPL-3.0-or-later
"""Engine discovery and launch — Citadel Engine expanded engine registry."""
from __future__ import annotations
import os
import shutil
import subprocess
import sys
from pathlib import Path

ENGINE_SPECS = [
    {"id": "roblox", "name": "Roblox Studio", "kind": "integrated",
     "description": "Primary target — deep MCP access: scripts, playtest, DataModel, screenshots, Luau eval, dual-agent Studio control.",
     "env": "CITADEL_ROBLOX_STUDIO", "category": "game", "priority": 1},
    {"id": "sculta", "name": "Sculta", "kind": "integrated",
     "description": "Native Sculta 3D / CAD workspace inside Castle.",
     "env": None, "category": "3d", "priority": 2},
    {"id": "opensidian", "name": "OpenSidian", "kind": "integrated",
     "description": "Shared Markdown vault, graph, tags, feature tree, and agent handoffs.",
     "env": None, "category": "knowledge", "priority": 2},
    {"id": "forge", "name": "Citadel Forge", "kind": "integrated",
     "description": "Seeded procedural generators: palettes, quests, loot tables, wave + economy curves, zone names, archetypes. Same seed = same output.",
     "env": None, "category": "generation", "priority": 2},
    {"id": "featuretree", "name": "Feature Tree", "kind": "integrated",
     "description": "Game systems map — what was added, connections, OpenSidian Systems-Map.md.",
     "env": None, "category": "knowledge", "priority": 2},
    {"id": "unity", "name": "Unity", "kind": "external",
     "description": "Launch Unity Editor. Project adapters planned.",
     "env": "CITADEL_UNITY", "category": "game", "priority": 3},
    {"id": "unreal", "name": "Unreal Engine", "kind": "external",
     "description": "Launch Unreal Editor. Project adapters planned.",
     "env": "CITADEL_UNREAL", "category": "game", "priority": 3},
    {"id": "godot", "name": "Godot", "kind": "external",
     "description": "Launch Godot. GDScript skill packs available.",
     "env": "CITADEL_GODOT", "category": "game", "priority": 3},
    {"id": "gamemaker", "name": "GameMaker", "kind": "external",
     "description": "Launch GameMaker IDE.",
     "env": "CITADEL_GAMEMAKER", "category": "game", "priority": 4},
    {"id": "o3de", "name": "Open 3D Engine", "kind": "external",
     "description": "Launch O3DE editor.",
     "env": "CITADEL_O3DE", "category": "game", "priority": 4},
    {"id": "blender", "name": "Blender", "kind": "external",
     "description": "Launch Blender for mesh / animation pipeline.",
     "env": "CITADEL_BLENDER", "category": "3d", "priority": 3},
    {"id": "maya", "name": "Autodesk Maya", "kind": "external",
     "description": "Launch Maya for advanced animation / modeling.",
     "env": "CITADEL_MAYA", "category": "3d", "priority": 4},
    {"id": "houdini", "name": "Houdini", "kind": "external",
     "description": "Launch SideFX Houdini for procedural VFX.",
     "env": "CITADEL_HOUDINI", "category": "3d", "priority": 4},
    {"id": "cinema4d", "name": "Cinema 4D", "kind": "external",
     "description": "Launch Maxon Cinema 4D.",
     "env": "CITADEL_C4D", "category": "3d", "priority": 5},
    {"id": "vscode", "name": "VS Code / Cursor", "kind": "external",
     "description": "Open project folder in VS Code or Cursor.",
     "env": "CITADEL_VSCODE", "category": "dev", "priority": 3},
    {"id": "defold", "name": "Defold", "kind": "external",
     "description": "Launch Defold editor (2D / Lua). Project adapters planned.",
     "env": "CITADEL_DEFOLD", "category": "game", "priority": 4},
    {"id": "construct", "name": "Construct 3", "kind": "external",
     "description": "Launch Construct 3 (event-sheet / web games).",
     "env": "CITADEL_CONSTRUCT", "category": "game", "priority": 5},
    {"id": "bevy", "name": "Bevy (Rust)", "kind": "external",
     "description": "Launch a Bevy project via the bevy CLI / cargo bin if installed.",
     "env": "CITADEL_BEVY", "category": "game", "priority": 5},
    {"id": "opencode", "name": "OpenCode AI", "kind": "service",
     "description": "OpenCode coding agent (opencode serve) wired to Citadel MCP + Roblox Studio MCP. Start it from the OpenCode panel.",
     "env": "CITADEL_OPENCODE_URL", "category": "ai", "priority": 2},
    {"id": "voicestudio", "name": "Voice Studio (built-in)", "kind": "integrated",
     "description": "Built-in speech studio: Piper / Edge / system TTS, character presets, describe-a-voice, batch narration, record + import. AI agents reach it via citadel_voice_* MCP tools; every action is logged by part name.",
     "env": None, "category": "audio", "priority": 2},
    {"id": "ollama", "name": "Ollama (Local AI)", "kind": "service",
     "description": "Local OpenAI-compatible endpoint at localhost:11434.",
     "env": "CITADEL_OLLAMA_URL", "category": "ai", "priority": 2},
]


def _candidate_paths(engine_id: str):
    env_key = next((x["env"] for x in ENGINE_SPECS if x["id"] == engine_id), None)
    configured = os.environ.get(env_key or "", "").strip()
    if not configured and env_key and env_key.startswith("CITADEL_"):
        # Legacy pre-2.1 installs used LUMA_* names; honour them for upgrades.
        configured = os.environ.get("LUMA_" + env_key[len("CITADEL_"):], "").strip()
    if configured:
        yield configured
    names = {
        "roblox": ["RobloxStudioBeta.exe", "RobloxStudio.exe"],
        "unity": ["Unity.exe", "Unity"],
        "unreal": ["UnrealEditor.exe", "UnrealEditor"],
        "godot": ["Godot_v4.4-stable_win64.exe", "Godot_v4.3-stable_win64.exe", "godot", "Godot.exe"],
        "blender": ["blender.exe", "blender"],
        "gamemaker": ["GameMaker.exe", "GameMaker"],
        "o3de": ["O3DE.exe", "o3de"],
        "maya": ["maya.exe", "Maya"],
        "houdini": ["houdini.exe", "houdinifx.exe"],
        "cinema4d": ["Cinema 4D.exe", "c4d"],
        "vscode": ["Code.exe", "code", "Cursor.exe", "cursor"],
        "defold": ["defold.exe", "Defold.exe", "defold"],
        "construct": ["Construct3.exe", "Construct3"],
        "bevy": ["bevy.exe", "bevy"],
        "opencode": ["opencode.exe", "opencode"],
    }.get(engine_id, [])
    for name in names:
        found = shutil.which(name)
        if found:
            yield found
    if sys.platform == "win32":
        roots = [
            Path(os.environ.get("ProgramFiles", r"C:\\Program Files")),
            Path(os.environ.get("ProgramFiles(x86)", r"C:\\Program Files (x86)")),
            Path(os.environ.get("LOCALAPPDATA", "")) / "Programs",
        ]
        patterns = {
            "unity": ["Unity/Hub/Editor/*/Editor/Unity.exe"],
            "unreal": ["Epic Games/UE_*/Engine/Binaries/Win64/UnrealEditor.exe"],
            "blender": ["Blender Foundation/Blender */blender.exe"],
            "gamemaker": ["GameMaker*/GameMaker.exe"],
            "o3de": ["O3DE*/bin/O3DE.exe"],
            "maya": ["Autodesk/Maya*/bin/maya.exe"],
            "houdini": ["Side Effects Software/Houdini */bin/houdini.exe"],
            "cinema4d": ["Maxon Cinema 4D */Cinema 4D.exe"],
            "vscode": ["Microsoft VS Code/Code.exe", "cursor/Cursor.exe"],
            "roblox": ["Roblox/Versions/*/RobloxStudioBeta.exe"],
        }.get(engine_id, [])
        for root in roots:
            if not root or not root.exists():
                continue
            for pattern in patterns:
                yield from (str(p) for p in root.glob(pattern))
    elif sys.platform == "darwin":
        apps = {
            "unity": "Unity/Hub/Editor/*/Unity.app/Contents/MacOS/Unity",
            "unreal": "Epic Games/UE_*/Engine/Binaries/Mac/UnrealEditor",
            "blender": "Blender.app/Contents/MacOS/Blender",
            "godot": "Godot.app/Contents/MacOS/Godot",
            "vscode": "Visual Studio Code.app/Contents/Resources/app/bin/code",
        }.get(engine_id)
        if apps:
            for base in (Path("/Applications"), Path.home() / "Applications"):
                yield from (str(p) for p in base.glob(apps))


def discover_engines():
    result = []
    for spec in sorted(ENGINE_SPECS, key=lambda x: x.get("priority", 99)):
        item = dict(spec)
        need_exe = spec["kind"] in ("external",) or spec["id"] == "roblox"
        executable = None
        if need_exe:
            executable = next(
                (str(Path(p).expanduser().resolve()) for p in _candidate_paths(spec["id"]) if Path(p).expanduser().is_file()),
                None,
            )
        if spec["id"] == "opencode":
            binary = next((str(Path(x).expanduser()) for x in _candidate_paths("opencode") if Path(x).expanduser().is_file()), None)
            url = os.environ.get("CITADEL_OPENCODE_URL") or os.environ.get("OPENCODE_SERVER_URL") or "http://127.0.0.1:4096"
            item["available"] = bool(binary)
            item["executable"] = binary or url
            item["capability"] = "OpenCode agent server" if binary else "Install OpenCode to enable"
        elif spec["id"] == "ollama":
            item["available"] = True
            item["executable"] = os.environ.get("CITADEL_OLLAMA_URL") or os.environ.get("LUMA_OLLAMA_URL") or "http://localhost:11434/v1"
            item["capability"] = "Local AI endpoint"
        else:
            item["available"] = bool(executable) if need_exe else True
            item["executable"] = executable
            item["capability"] = "Integrated workspace" if spec["kind"] == "integrated" else "Launch only"
        result.append(item)
    return result


def launch_engine(engine_id: str, project_path: str | None = None):
    spec = next((x for x in ENGINE_SPECS if x["id"] == engine_id), None)
    if not spec:
        raise ValueError("Unknown engine.")
    if spec["kind"] == "service":
        return {"ok": True, "engine": engine_id, "url": os.environ.get("CITADEL_OLLAMA_URL") or os.environ.get("LUMA_OLLAMA_URL") or "http://localhost:11434/v1"}
    if spec["kind"] != "external" and engine_id != "roblox":
        raise ValueError("This engine opens inside Citadel Engine and does not have an external launcher.")
    executable = next(
        (str(Path(p).expanduser().resolve()) for p in _candidate_paths(engine_id) if Path(p).expanduser().is_file()),
        None,
    )
    if not executable:
        raise FileNotFoundError(
            f"{spec['name']} was not found. Set {spec.get('env')} to its executable path and restart Citadel Engine."
        )
    args = [executable]
    if project_path and Path(project_path).exists():
        args.append(project_path)
    subprocess.Popen(args, shell=False, close_fds=(os.name != "nt"), cwd=str(Path(executable).parent))
    return {"ok": True, "engine": engine_id, "executable": executable}
