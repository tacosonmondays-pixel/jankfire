--!strict
-- ArenaStore (3 Dec 2026, join-load phase 2; the owner: "It takes quite a long time to load in!"). The arenas leave the
-- join: when the server starts, before anyone is in, every arena named in workspace.Map's ArenaPool (and the default,
-- Map.Arena) moves from Workspace to ServerStorage.ArenaStore, and a stub takes its place in Map: an empty Model with
-- the same name, attributes and pivot, attribute Stored = true. Arena.pool, the titles, the map cards, KillY / CentreX
-- for the training dummies and Main's sky line all read only those. The default arena's stub also gets a copy of its
-- Spawns folder (Fight.spawnPoints, where the training dummies go home without a DummySpots entry).
-- Matches then plays EVERY match in a copy of the stored arena (Matches' claimSite): the path a match always took when
-- another match already held its arena. A pad takes its site when its countdown starts, the copy reaches every screen
-- while the players are held at their spawns (holdSpawns), and it is cleared after the match as before.
--   * Switch: workspace.Map's attribute ArenaStore = false (set in Edit, then save) keeps every arena in Workspace.
--   * Edit mode is untouched: the arenas stay in Map in Studio's Edit (builders, Clip, ZFight work as before); the move
--     happens in a running server only, Studio Play included.
--   * ArenaStore.template(name): the real arena to clone (the stored one, or the one in Map when it isn't stored).
--     Anything else that clones an arena by name must clone this, not Map.<name> (a stub is empty): HuntRound's
--     copyMap (HOUSE HUNT's Backrooms / Suburb rounds, test-only since rounds are locked to THE HOUSE on 3 Dec).
--   * JankWater: a pool's water parts are untagged while the arena moves and tagged again after, so no Terrain water is
--     left where the stored arena was (a move inside the DataModel fires no tag signals); copies fill their own.
--   * Measuring: ArenaStore.report (a string, set by init) and the stub's attribute Stored.
local ServerStorage = game:GetService("ServerStorage")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local CollectionService = game:GetService("CollectionService")
local Arena = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("Arena"))

local ArenaStore = {}
ArenaStore.report = "not run"
local stored: { [string]: Model } = {}
local started = false

local function storeFolder(): Folder
	local f = ServerStorage:FindFirstChild("ArenaStore")
	if not f then
		f = Instance.new("Folder")
		f.Name = "ArenaStore"
		f:SetAttribute("Note", "Arenas kept out of the join while the server runs (ArenaStore.luau); Edit mode has them in Map.")
		f.Parent = ServerStorage
	end
	return f :: Folder
end

-- the arenas to store: every name in ArenaPool (switched on or not) and the default arena
local function names(map: Instance): { string }
	local out = {}
	local s = map:GetAttribute("ArenaPool")
	if type(s) == "string" then
		for n in string.gmatch(s, "[^,%s]+") do if not table.find(out, n) then table.insert(out, n) end end
	end
	local def = map:GetAttribute("Arena")
	if type(def) == "string" and not table.find(out, def) then table.insert(out, def) end
	return out
end

function ArenaStore.init(): string
	if started then return ArenaStore.report end
	started = true
	local map = workspace:FindFirstChild("Map")
	if not map then ArenaStore.report = "no workspace.Map"; return ArenaStore.report end
	if map:GetAttribute("ArenaStore") == false then ArenaStore.report = "off (Map.ArenaStore = false)"; return ArenaStore.report end
	local def = map:GetAttribute("Arena")
	local done, total = {}, 0
	local store = storeFolder()
	for _, name in names(map) do
		local real = map:FindFirstChild(name)
		if not (real and real:IsA("Model")) or real:GetAttribute("Stored") ~= nil or Arena.NO_COPY[name] then continue end
		local stub = Instance.new("Model")
		stub.Name = name
		for k, v in real:GetAttributes() do stub:SetAttribute(k, v) end
		stub:SetAttribute("Stored", true)
		stub.WorldPivot = real:GetPivot()
		for _, t in CollectionService:GetTags(real) do CollectionService:AddTag(stub, t) end
		if name == def then
			local sp = real:FindFirstChild("Spawns")
			if sp then sp:Clone().Parent = stub end
		end
		local water = {}
		for _, d in real:GetDescendants() do
			if CollectionService:HasTag(d, "JankWater") then
				table.insert(water, d)
				CollectionService:RemoveTag(d, "JankWater")
			end
		end
		total += #real:GetDescendants() + 1
		real.Parent = store
		for _, d in water do CollectionService:AddTag(d, "JankWater") end
		stub.Parent = map
		stored[name] = real :: Model
		table.insert(done, name)
	end
	ArenaStore.report = ("stored %d arenas (%d instances): %s"):format(#done, total, table.concat(done, ", "))
	map:SetAttribute("ArenaStoreReport", ArenaStore.report)
	return ArenaStore.report
end

-- the real arena to clone: the stored one, or the one in Map when it isn't stored (nil for a stub without a store)
function ArenaStore.template(name: string): Model?
	local m = stored[name]
	if m then return m end
	local map = workspace:FindFirstChild("Map")
	local a = map and map:FindFirstChild(name)
	return if a and a:IsA("Model") and a:GetAttribute("Stored") == nil then a else nil
end

function ArenaStore.isStored(name: string): boolean
	return stored[name] ~= nil
end

ArenaStore.init() -- (on the first require: Matches, early in Main.server, before anyone has joined)
return ArenaStore
