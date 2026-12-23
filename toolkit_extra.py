# SPDX-License-Identifier: GPL-3.0-or-later
"""Extra Citadel toolkit modules, gates, and genre rules merged into citadel_kit."""
from __future__ import annotations
from typing import Any

EXTRA_GATES: list[dict[str, Any]] = [
    {"id": "no-infinite-yield", "severity": "warn", "summary": "Prefer :WaitForChild with timeout over bare infinite yields"},
    {"id": "typed-remotes", "severity": "info", "summary": "Document remote payload shapes; validate typeof on server"},
    {"id": "no-global-state", "severity": "warn", "summary": "Avoid shared module mutable globals without locks"},
    {"id": "datastore-budget", "severity": "error", "summary": "Respect DataStore request budgets; batch and cache"},
    {"id": "memory-store-ttl", "severity": "warn", "summary": "Set TTL on MemoryStore keys; clean expired sessions"},
    {"id": "prefer-task-defer", "severity": "info", "summary": "Use task.defer for non-urgent work off the critical path"},
    {"id": "no-findfirstchild-chains", "severity": "warn", "summary": "Long FindFirstChild chains are brittle — use tags or refs"},
    {"id": "client-predict-only", "severity": "error", "summary": "Client may predict VFX/UX only; authority stays on server"},
    {"id": "gui-input-debounce", "severity": "warn", "summary": "Debounce rapid GUI button fires to avoid remote spam"},
    {"id": "sound-pool", "severity": "info", "summary": "Pool short SFX instances instead of creating every play"},
    {"id": "animation-load-once", "severity": "warn", "summary": "Load AnimationTracks once per character, not per attack"},
    {"id": "zone-query-limit", "severity": "warn", "summary": "Cap OverlapParams max parts; avoid full-workspace scans"},
]

EXTRA_MODULES: dict[str, dict[str, Any]] = {
    "object-pool": {
        "id": "object-pool",
        "name": "Instance Object Pool",
        "category": "performance",
        "description": "Reuse Instances instead of Instance.new/Destroy storms",
        "code": '''local Pool = {}
Pool.__index = Pool
function Pool.new(template, parent, size)
\tlocal self = setmetatable({ free = {}, template = template, parent = parent }, Pool)
\tfor _ = 1, size or 8 do
\t\tlocal inst = template:Clone()
\t\tinst.Parent = nil
\t\ttable.insert(self.free, inst)
\tend
\treturn self
end
function Pool:Take()
\tlocal inst = table.remove(self.free)
\tif not inst then inst = self.template:Clone() end
\tinst.Parent = self.parent
\treturn inst
end
function Pool:Give(inst)
\tinst.Parent = nil
\ttable.insert(self.free, inst)
end
return Pool
''',
    },
    "state-machine": {
        "id": "state-machine",
        "name": "Simple State Machine",
        "category": "utility",
        "description": "Finite states with enter/exit hooks for AI or tools",
        "code": '''local SM = {}
SM.__index = SM
function SM.new(initial)
\treturn setmetatable({ state = initial, handlers = {} }, SM)
end
function SM:On(state, enterFn, exitFn)
\tself.handlers[state] = { enter = enterFn, exit = exitFn }
end
function SM:Set(nextState)
\tlocal cur = self.handlers[self.state]
\tif cur and cur.exit then cur.exit() end
\tself.state = nextState
\tlocal nxt = self.handlers[nextState]
\tif nxt and nxt.enter then nxt.enter() end
end
return SM
''',
    },
    "promise-task": {
        "id": "promise-task",
        "name": "Task Promise Helper",
        "category": "utility",
        "description": "Minimal thenable around task.spawn for async flows",
        "code": '''local function Promise(fn)
\tlocal pending, result, err = true, nil, nil
\tlocal waiters = {}
\ttask.spawn(function()
\t\tlocal ok, value = pcall(fn)
\t\tpending = false
\t\tif ok then result = value else err = value end
\t\tfor _, w in waiters do task.spawn(w, ok, value) end
\tend)
\treturn {
\t\tandThen = function(_, onOk, onErr)
\t\t\tlocal function apply(ok, value)
\t\t\t\tif ok and onOk then onOk(value) elseif not ok and onErr then onErr(value) end
\t\t\tend
\t\t\tif pending then table.insert(waiters, apply) else apply(err == nil, result or err) end
\t\tend,
\t}
end
return Promise
''',
    },
    "datastore-queue": {
        "id": "datastore-queue",
        "name": "DataStore Write Queue",
        "category": "data",
        "description": "Serialize saves per key to reduce budget waste",
        "code": '''local Queue = { _busy = {}, _pending = {} }
function Queue.save(store, key, transform)
\tif Queue._busy[key] then
\t\tQueue._pending[key] = transform
\t\treturn
\tend
\tQueue._busy[key] = true
\ttask.spawn(function()
\t\trepeat
\t\t\tlocal fn = transform
\t\t\tQueue._pending[key] = nil
\t\t\tlocal ok, err = pcall(function()
\t\t\t\tstore:UpdateAsync(key, function(old)
\t\t\t\t\treturn fn(old)
\t\t\t\tend)
\t\t\tend)
\t\t\tif not ok then warn("[DataQueue]", key, err) end
\t\t\ttransform = Queue._pending[key]
\t\tuntil not transform
\t\tQueue._busy[key] = nil
\tend)
end
return Queue
''',
    },
    "combat-validate": {
        "id": "combat-validate",
        "name": "Combat Hit Validator",
        "category": "gameplay",
        "description": "Server checks distance/cooldown before applying damage",
        "code": '''local Combat = {}
local lastHit = {}
function Combat.canHit(attacker, target, maxDist, cooldown)
\tif typeof(attacker) ~= "Instance" or typeof(target) ~= "Instance" then return false end
\tlocal char = attacker.Character
\tlocal tchar = target.Character or target
\tif not char or not tchar then return false end
\tlocal hrp, thrp = char:FindFirstChild("HumanoidRootPart"), tchar:FindFirstChild("HumanoidRootPart")
\tif not hrp or not thrp then return false end
\tif (hrp.Position - thrp.Position).Magnitude > (maxDist or 12) then return false end
\tlocal key = attacker.UserId
\tlocal now = os.clock()
\tif lastHit[key] and now - lastHit[key] < (cooldown or 0.35) then return false end
\tlastHit[key] = now
\treturn true
end
return Combat
''',
    },
    "inventory-server": {
        "id": "inventory-server",
        "name": "Server Inventory Table",
        "category": "gameplay",
        "description": "Authoritative bag with grant/consume helpers",
        "code": '''local Inv = { bags = {} }
function Inv.get(player)
\tlocal id = player.UserId
\tInv.bags[id] = Inv.bags[id] or {}
\treturn Inv.bags[id]
end
function Inv.grant(player, itemId, amount)
\tlocal bag = Inv.get(player)
\tbag[itemId] = (bag[itemId] or 0) + (amount or 1)
\treturn bag[itemId]
end
function Inv.consume(player, itemId, amount)
\tlocal bag = Inv.get(player)
\tlocal have = bag[itemId] or 0
\tif have < (amount or 1) then return false end
\tbag[itemId] = have - (amount or 1)
\treturn true
end
return Inv
''',
    },
    "ui-ripple-button": {
        "id": "ui-ripple-button",
        "name": "Safe UI Button Bind",
        "category": "ui",
        "description": "Activated binding with debounce for remotes",
        "code": '''local function BindButton(button, seconds, fn)
\tlocal last = 0
\tbutton.Activated:Connect(function()
\t\tlocal now = os.clock()
\t\tif now - last < (seconds or 0.2) then return end
\t\tlast = now
\t\tfn()
\tend)
end
return BindButton
''',
    },
    "collection-tag-system": {
        "id": "collection-tag-system",
        "name": "CollectionService System Boot",
        "category": "architecture",
        "description": "Watch tags and run setup/cleanup per instance",
        "code": '''local CollectionService = game:GetService("CollectionService")
local function watchTag(tag, setup, cleanup)
\tlocal function on(inst)
\t\tlocal janitor = setup(inst)
\t\tinst.Destroying:Once(function()
\t\t\tif cleanup then cleanup(inst, janitor) elseif typeof(janitor) == "function" then janitor() end
\t\tend)
\tend
\tfor _, inst in CollectionService:GetTagged(tag) do on(inst) end
\tCollectionService:GetInstanceAddedSignal(tag):Connect(on)
end
return watchTag
''',
    },
    "net-packet": {
        "id": "net-packet",
        "name": "Remote Packet Assert",
        "category": "networking",
        "description": "Table schema checks for remote payloads",
        "code": '''local function assertPacket(packet, schema)
\tif typeof(packet) ~= "table" then return false, "not table" end
\tfor key, expected in schema do
\t\tlocal got = typeof(packet[key])
\t\tif got ~= expected then
\t\t\treturn false, key .. " expected " .. expected .. " got " .. got
\t\tend
\tend
\treturn true
end
return assertPacket
''',
    },
    "leaderstats-safe": {
        "id": "leaderstats-safe",
        "name": "Safe Leaderstats",
        "category": "data",
        "description": "Create leaderstats folder + IntValues server-side only",
        "code": '''local function ensureLeaderstats(player, defs)
\tlocal folder = player:FindFirstChild("leaderstats")
\tif not folder then
\t\tfolder = Instance.new("Folder")
\t\tfolder.Name = "leaderstats"
\t\tfolder.Parent = player
\tend
\tfor name, default in defs do
\t\tlocal v = folder:FindFirstChild(name)
\t\tif not v then
\t\t\tv = Instance.new("IntValue")
\t\t\tv.Name = name
\t\t\tv.Value = default or 0
\t\t\tv.Parent = folder
\t\tend
\tend
\treturn folder
end
return ensureLeaderstats
''',
    },
}

EXTRA_GENRES: dict[str, list[str]] = {
    "horror": [
        "Sanity/lighting tricks are client VFX; never hide server threats only on client",
        "Monster AI pathing belongs on server",
        "Limit simultaneous screams/SFX with a pool",
    ],
    "racing": [
        "Vehicle authority: prefer server or network-owner with anti-teleport checks",
        "Checkpoint times recorded server-side",
        "Avoid per-frame Part.Touched win conditions without debounce",
    ],
    "tower-defense": [
        "Wave spawns and cash grants are server-only",
        "Tower target selection can predict on client; damage resolves on server",
        "Pool projectiles and enemies",
    ],
    "sandbox": [
        "Building placement validates ownership and plot bounds on server",
        "Soft-cap parts per player plot",
        "Serialize builds asynchronously; never block the main thread on huge models",
    ],
}
