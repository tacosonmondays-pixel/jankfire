--!strict
-- HOLLOWFRAME's saves (roblox/docs/HOLLOWFRAME.md section 6): each player's build and paint, as part ids and colours,
-- never models. One DataStore key a player ("u<userId>") in JankHollowframe_v1 (_studio in Studio).
--   value = { v = 1, build = { [slot] = partId }, paint = { [channel] = "rrggbb" } }
-- A saved build that no longer passes the validator (a part renamed or retuned since) falls back to the default build,
-- so a stale save never spawns a broken machine.
--   HollowSave.load(p)   reads p's save into HollowMechs.builds / paints (on join; a miss keeps the defaults)
--   HollowSave.mark(p)   p changed something: written a few seconds later (one write per burst of changes)
--   HollowSave.flush(p)  write now (leaving, the server closing)
local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Jankfire")
local HC = require(Shared:WaitForChild("HollowConfig")) :: any
local Parts = require(Shared:WaitForChild("HollowParts")) :: any
local Stats = require(Shared:WaitForChild("HollowStats")) :: any
local M = require(script.Parent:WaitForChild("HollowMechs")) :: any

local S = {}
local STORE = if RunService:IsStudio() then "JankHollowframe_v1_studio" else "JankHollowframe_v1"
local store: DataStore? = nil
pcall(function() store = DataStoreService:GetDataStore(STORE) end)

local dirty: { [Player]: number } = {}
local loaded: { [Player]: boolean } = {}

local function hex(c: Color3): string return c:ToHex() end
local function color(s: any): Color3?
	if type(s) ~= "string" or #s ~= 6 then return nil end
	local ok, c = pcall(Color3.fromHex, s)
	return if ok then c else nil
end

-- a build from a save: every slot a known part of the right kind, and the whole thing valid, or nil
function S.cleanBuild(b: any): { [string]: string }?
	if type(b) ~= "table" then return nil end
	local out = {}
	for _, slot in HC.SLOTS do
		local id = b[slot]
		local def = type(id) == "string" and Parts.byId[id] or nil
		if not def or def.kind ~= HC.SLOT_KIND[slot] then return nil end
		out[slot] = id
	end
	local v = Stats.validate(out, Parts)
	return if v.ok then out else nil
end

function S.cleanPaint(t: any): { [string]: Color3 }?
	if type(t) ~= "table" then return nil end
	local out = table.clone(HC.DEFAULT_PAINT)
	for _, ch in HC.CHANNELS do
		local c = color(t[ch])
		if c then out[ch] = c end
	end
	return out
end

function S.load(p: Player)
	if not store then loaded[p] = true; return end
	local ok, v = pcall(function() return (store :: DataStore):GetAsync("u" .. p.UserId) end)
	if not p.Parent then return end
	loaded[p] = ok -- (a failed read never overwrites the save: nothing is written for p this visit)
	if ok and type(v) == "table" then
		local b = S.cleanBuild(v.build)
		if b then M.builds[p] = b end
		local pt = S.cleanPaint(v.paint)
		if pt then M.paints[p] = pt end
	end
end

function S.flush(p: Player)
	dirty[p] = nil
	if not (store and loaded[p]) then return end
	local paint = {}
	for ch, c in M.paintOf(p) do paint[ch] = hex(c) end
	local value = { v = 1, build = M.buildOf(p), paint = paint }
	pcall(function() (store :: DataStore):SetAsync("u" .. p.UserId, value, { p.UserId }) end)
end

function S.mark(p: Player)
	dirty[p] = os.clock()
end

task.spawn(function()
	while true do
		task.wait(2)
		for p, t in dirty do
			if os.clock() - t > 5 then task.spawn(S.flush, p) end
		end
	end
end)

Players.PlayerAdded:Connect(function(p) S.load(p) end)
for _, p in Players:GetPlayers() do task.spawn(S.load, p) end
Players.PlayerRemoving:Connect(function(p)
	if dirty[p] then S.flush(p) end
	dirty[p] = nil
	loaded[p] = nil
end)
game:BindToClose(function()
	for p in dirty do S.flush(p) end
end)

return S
