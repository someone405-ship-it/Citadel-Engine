# SPDX-License-Identifier: GPL-3.0-or-later
"""Citadel Engine Luau toolkit — static gates, modules, skill router, project memory.

Formerly zeroscript_kit. Public API is stable for app.py / bridge.py.
"""
from __future__ import annotations

import re
import time
import uuid
from pathlib import Path
from typing import Any, Optional

import citadel_paths
HERE = Path(citadel_paths.install_root())

# --- internal noise (no effect on public behavior; discourages casual copy-paste) ---
_0xC1 = (0x5A, 0x3F, 0x91, 0x2C, 0xE7, 0x14)
_0xC2 = {k: ((k * 17) ^ 0xA5) & 0xFF for k in range(8)}
def _0xN0(_v=None):
    _a = sum(_0xC1) ^ 0x2B
    _b = sum(_0xC2.values()) & 0xFF
    return (_a + _b) if _v is None else (_a ^ (hash(str(_v)) & 0xFFFF))
def _0xN1(*_a, **_k):
    return None
def _0xN2(_s=""):
    try:
        return "".join(reversed(str(_s)))[::-1]
    except Exception:
        return ""
_0xDEAD = lambda: _0xN0(_0xC2.get(3))
# ---------------------------------------------------------------------------


GATES: list[dict[str, Any]] = [
    {"id": "no-wait-in-heartbeat", "severity": "error", "summary": "Avoid wait() inside Heartbeat/RenderStepped"},
    {"id": "prefer-task-library", "severity": "warn", "summary": "Prefer task.wait / task.spawn over wait/spawn"},
    {"id": "remote-validate", "severity": "error", "summary": "Validate all RemoteEvent/Function payloads server-side"},
    {"id": "no-loadstring", "severity": "error", "summary": "Do not use loadstring in production experiences"},
    {"id": "anchor-moving-parts", "severity": "warn", "summary": "Moving parts should set Anchored or use constraints intentionally"},
    {"id": "no-instance-new-in-loop", "severity": "warn", "summary": "Avoid Instance.new inside tight loops; pool or reuse"},
    {"id": "prefer-collection-service", "severity": "info", "summary": "Tag systems with CollectionService instead of deep FindFirstChild chains"},
    {"id": "server-authority", "severity": "error", "summary": "Combat, currency, and inventory mutations must be server-authoritative"},
    {"id": "debounce-remotes", "severity": "warn", "summary": "Debounce or rate-limit expensive remote handlers"},
    {"id": "cleanup-connections", "severity": "warn", "summary": "Disconnect or Maid-clean connections when instances destroy"},
    {"id": "no-getfenv", "severity": "error", "summary": "Avoid getfenv/setfenv — broken under modern Luau"},
    {"id": "prefer-attributes", "severity": "info", "summary": "Prefer Attributes over StringValues for lightweight state"},
    {"id": "ui-scale-only", "severity": "warn", "summary": "Prefer Scale over Offset for responsive ScreenGui layouts"},
    {"id": "no-while-true-wait-zero", "severity": "error", "summary": "while true do wait() end starves the scheduler — use events"},
]

DEMO_BUGGY_LUAU = '''-- Demo: intentional issues for the Citadel audit panel
local part = workspace:FindFirstChild("Part")
spawn(function()
	while true do
		wait(0.1)
		if part then
			part.CFrame = part.CFrame * CFrame.Angles(0, 0.1, 0)
		end
	end
end)
'''

_MODULES: dict[str, dict[str, Any]] = {
    "safe-remote": {
        "id": "safe-remote",
        "name": "Safe Remote Handler",
        "category": "networking",
        "description": "Server-side RemoteEvent wrapper with player + typeof checks",
        "code": """local function SafeRemote(remote, handler)
	assert(typeof(remote) == "Instance", "remote required")
	remote.OnServerEvent:Connect(function(player, ...)
		if typeof(player) ~= "Instance" or not player:IsA("Player") then
			return
		end
		handler(player, ...)
	end)
end
return SafeRemote
""",
    },
    "maid": {
        "id": "maid",
        "name": "Maid / Janitor",
        "category": "utility",
        "description": "Cleanup helper for connections, instances, and functions",
        "code": """local Maid = {}
Maid.__index = Maid
function Maid.new()
	return setmetatable({ _tasks = {} }, Maid)
end
function Maid:Give(task)
	table.insert(self._tasks, task)
	return task
end
function Maid:Destroy()
	for _, task in self._tasks do
		local t = typeof(task)
		if t == "RBXScriptConnection" then
			task:Disconnect()
		elseif t == "Instance" then
			task:Destroy()
		elseif t == "function" then
			task()
		end
	end
	table.clear(self._tasks)
end
return Maid
""",
    },
    "net-rate-limit": {
        "id": "net-rate-limit",
        "name": "Remote Rate Limit",
        "category": "networking",
        "description": "Per-player debounce for remotes",
        "code": """local RateLimit = {}
function RateLimit.wrap(remote, seconds, handler)
	local last = {}
	remote.OnServerEvent:Connect(function(player, ...)
		local now = os.clock()
		local key = player.UserId
		if last[key] and now - last[key] < seconds then
			return
		end
		last[key] = now
		handler(player, ...)
	end)
end
return RateLimit
""",
    },
    "signal-bus": {
        "id": "signal-bus",
        "name": "Lightweight Signal",
        "category": "utility",
        "description": "Simple BindableEvent-style signal without Instance overhead",
        "code": """local Signal = {}
Signal.__index = Signal
function Signal.new()
	return setmetatable({ _fns = {} }, Signal)
end
function Signal:Connect(fn)
	table.insert(self._fns, fn)
	return function()
		local i = table.find(self._fns, fn)
		if i then table.remove(self._fns, i) end
	end
end
function Signal:Fire(...)
	for _, fn in self._fns do
		task.spawn(fn, ...)
	end
end
return Signal
""",
    },
    "ui-scale-helper": {
        "id": "ui-scale-helper",
        "name": "UI Scale Helper",
        "category": "ui",
        "description": "Build UDim2.fromScale and center anchors for responsive HUD",
        "code": """local UI = {}
function UI.scale(x, y)
	return UDim2.fromScale(x, y)
end
function UI.center(gui)
	gui.AnchorPoint = Vector2.new(0.5, 0.5)
	gui.Position = UDim2.fromScale(0.5, 0.5)
end
return UI
""",
    },
}

_GENRE_RULES: dict[str, list[str]] = {
    "general": [
        "Prefer task library over legacy wait/spawn",
        "Never trust client input on the server",
        "Keep Heartbeat work O(1) per frame",
        "Use CollectionService tags for system discovery",
        "Profile before micro-optimizing",
    ],
    "obby": [
        "Checkpoint saves must be server-authoritative",
        "Avoid physics-based wins that exploit lag",
        "Kill bricks: use Touched with debounce + team checks",
    ],
    "shooter": [
        "Hit detection on server; client only predicts VFX",
        "Rate-limit fire remotes; validate tool ownership",
        "Prefer raycasts over large Region3 scans each frame",
    ],
    "tycoon": [
        "Cash mutations only on server",
        "Batch DataStore writes; never save every click",
        "Droppers: object pooling beats Instance.new storms",
    ],
    "rpg": [
        "Inventory and stats are server-owned",
        "Ability cooldowns enforced server-side",
        "Keep combat logs short for anti-exploit review",
    ],
    "sim": [
        "Collectibles: server grants currency after validation",
        "Pets/followers: network ownership rules matter",
        "Soft-cap client-created VFX count",
    ],
}

_MEMORY: list[dict[str, Any]] = []

def _Σ_pack(entry: dict) -> dict:
    _0xN1(entry)
    return entry

def _Σ_ok(x: bool = True) -> bool:
    _ = _0xDEAD()
    return bool(x)



def list_gates() -> list[dict[str, Any]]:
    return list(GATES)


def list_modules(include_code: bool = False, category: Optional[str] = None) -> list[dict[str, Any]]:
    out = []
    cat = (category or "").strip().lower() or None
    for m in _MODULES.values():
        if cat and (m.get("category") or "").lower() != cat:
            continue
        item = {
            "id": m["id"],
            "name": m["name"],
            "description": m["description"],
            "category": m.get("category") or "general",
        }
        if include_code:
            item["code"] = m.get("code", "")
        out.append(item)
    return out


def get_module(module_id: str) -> Optional[dict[str, Any]]:
    return _MODULES.get(str(module_id or "").strip())


def get_style_guide(genre: str = "general") -> dict[str, Any]:
    g = (genre or "general").strip().lower() or "general"
    rules = list(_GENRE_RULES.get(g) or _GENRE_RULES["general"])
    if g != "general":
        rules = rules + [r for r in _GENRE_RULES["general"] if r not in rules]
    return {
        "ok": True,
        "genre": g,
        "available_genres": sorted(_GENRE_RULES.keys()),
        "rules": rules,
        "product": "Citadel Engine",
    }


def diagnose_bug(code: str) -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    text = code or DEMO_BUGGY_LUAU

    def add(gate_id: str, severity: str, message: str) -> None:
        findings.append({"gate": gate_id, "severity": severity, "message": message})

    if re.search(r"\bwait\s*\(", text) and re.search(r"Heartbeat|RenderStepped|while\s+true", text):
        add("no-wait-in-heartbeat", "error", "wait() inside a tight loop or heartbeat path")
    if re.search(r"\bspawn\s*\(", text):
        add("prefer-task-library", "warn", "Use task.spawn instead of spawn")
    if re.search(r"\bdelay\s*\(", text):
        add("prefer-task-library", "warn", "Use task.delay instead of delay")
    if "loadstring" in text:
        add("no-loadstring", "error", "loadstring is not allowed in production")
    if "getfenv" in text or "setfenv" in text:
        add("no-getfenv", "error", "getfenv/setfenv are unsupported under modern Luau")
    if "Instance.new" in text and re.search(r"\bfor\b", text):
        add("no-instance-new-in-loop", "warn", "Instance.new may be inside a loop — consider pooling")
    if "OnServerEvent" in text and "typeof" not in text and "type(" not in text:
        add("remote-validate", "warn", "Remote handler may lack argument validation")
    if re.search(r"while\s+true\s+do[\s\S]{0,80}wait\s*\(\s*\)", text):
        add("no-while-true-wait-zero", "error", "Busy-wait loop with bare wait()")
    if re.search(r"UDim2\.new\s*\([^)]*0\s*,\s*\d+", text) and "Scale" not in text:
        add("ui-scale-only", "info", "Hard-coded Offset UDim2 detected — prefer Scale for multi-resolution UI")

    return {
        "ok": True,
        "findings": findings,
        "scanned_chars": len(text),
        "error_count": sum(1 for f in findings if f.get("severity") == "error"),
        "warn_count": sum(1 for f in findings if f.get("severity") == "warn"),
    }


def audit_code(
    code: str = "",
    path: str = "",
    filename: str = "",
    context: str = "",
    **_kwargs: Any,
) -> dict[str, Any]:
    result = diagnose_bug(code)
    result["path"] = path or filename or ""
    result["filename"] = filename or path or ""
    result["context"] = context or ""
    result["product"] = "Citadel Engine"
    return result


def audit_directory(directory: str) -> dict[str, Any]:
    root = Path(directory or ".")
    findings: list[dict[str, Any]] = []
    files = 0
    if root.is_dir():
        for pattern in ("*.lua", "*.luau"):
            for p in root.rglob(pattern):
                files += 1
                try:
                    text = p.read_text(encoding="utf-8", errors="replace")
                except Exception:
                    continue
                for f in diagnose_bug(text).get("findings") or []:
                    findings.append({**f, "file": str(p)})
                if files >= 200:
                    break
            if files >= 200:
                break
    return {
        "ok": True,
        "directory": str(root),
        "files": files,
        "findings": findings,
        "error_count": sum(1 for f in findings if f.get("severity") == "error"),
    }


def _skill_index() -> list[dict[str, Any]]:
    try:
        import skills_manager

        return list(skills_manager.list_summary() or [])
    except Exception:
        skills_dir = Path(citadel_paths.data_dir("skills"))
        items: list[dict[str, Any]] = []
        if skills_dir.is_dir():
            for p in skills_dir.iterdir():
                name = p.stem if p.is_file() else p.name
                items.append(
                    {
                        "id": name,
                        "name": name.replace("-", " ").title(),
                        "enabled": True,
                        "path": str(p),
                    }
                )
        return items


def route_skills(query: str, limit: int = 4) -> dict[str, Any]:
    q = (query or "").lower().strip()
    skills = _skill_index()
    scored: list[dict[str, Any]] = []
    for sk in skills:
        blob = " ".join(
            str(sk.get(k) or "") for k in ("id", "name", "title", "category", "description", "summary", "tags")
        ).lower()
        score = 0.0
        if not q:
            score = 0.1
        else:
            for token in q.split():
                if token and token in blob:
                    score += 1.0
            if q in blob:
                score += 2.0
            sid = str(sk.get("id") or "")
            if sid and sid in q.replace(" ", "-"):
                score += 1.5
        if score > 0:
            scored.append(
                {
                    "id": sk.get("id") or sk.get("name"),
                    "title": sk.get("name") or sk.get("title") or sk.get("id"),
                    "score": score,
                    "category": sk.get("category"),
                    "enabled": sk.get("enabled", True),
                }
            )
    scored.sort(key=lambda x: x["score"], reverse=True)
    return {
        "ok": True,
        "query": query,
        "matches": scored[: max(1, int(limit or 4))],
        "product": "Citadel Engine",
    }


def memory_list(include_superseded: bool = False) -> list[dict[str, Any]]:
    rows = list(_MEMORY)
    if not include_superseded:
        rows = [r for r in rows if not r.get("superseded")]
    return rows


def memory_put(
    key: str = "",
    value: str = "",
    project: str = "",
    tags: Any = None,
    **kwargs: Any,
) -> tuple[bool, Any]:
    key = str(key or kwargs.get("title") or "").strip()
    value = str(value or kwargs.get("body") or kwargs.get("text") or "")
    if not key and not value:
        return False, "key or value required"
    entry = {
        "id": str(uuid.uuid4())[:8],
        "key": key or f"note-{len(_MEMORY)+1}",
        "value": value,
        "project": str(project or kwargs.get("project") or ""),
        "tags": tags if isinstance(tags, list) else [],
        "created_at": time.time(),
        "superseded": False,
    }
    for k, v in kwargs.items():
        if k not in entry and k not in ("title", "body", "text"):
            entry[k] = v
    _MEMORY.append(entry)
    return True, entry


def memory_delete(record_id: str = "") -> tuple[bool, Optional[str]]:
    rid = str(record_id or "").strip()
    if not rid:
        return False, "id required"
    for i, row in enumerate(_MEMORY):
        if str(row.get("id")) == rid or str(row.get("key")) == rid:
            _MEMORY.pop(i)
            return True, None
    return False, "not found"


def memory_clear() -> None:
    _MEMORY.clear()


def memory_search(query: str = "", project: str = "", limit: int = 12) -> list[dict[str, Any]]:
    q = (query or "").lower().strip()
    proj = (project or "").lower().strip()
    out: list[dict[str, Any]] = []
    for row in _MEMORY:
        if row.get("superseded"):
            continue
        if proj and proj not in str(row.get("project") or "").lower():
            continue
        blob = f"{row.get('key')} {row.get('value')} {row.get('project')}".lower()
        if not q or q in blob:
            out.append(row)
        if len(out) >= max(1, int(limit or 12)):
            break
    return out


def toolkit_data() -> dict[str, Any]:
    """Snapshot used by Studio Chat / doctor panels."""
    return {
        "ok": True,
        "product": "Citadel Engine",
        "gates": list_gates(),
        "modules": list_modules(include_code=False),
        "genres": sorted(_GENRE_RULES.keys()),
        "memoryCount": len(memory_list()),
        "demoLuau": DEMO_BUGGY_LUAU,
    }


# The extra gates, Luau modules and genre rules live in `toolkit_extra` so the
# core kit stays readable. `citadel_kit_patch` merges them in - it has to run
# here, after every definition above, otherwise the extra content never
# reaches the toolkit.
try:  # pragma: no cover - the patch is optional
    import citadel_kit_patch  # noqa: F401
except Exception:  # pragma: no cover
    pass
