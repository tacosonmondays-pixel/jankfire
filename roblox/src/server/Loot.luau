--!strict
-- LOOT: what you own (wraps, hats, skins), how many Crates / Duffel Bags / Spray Cans you have, and opening them.
-- a wrap or a hat is owned for ONE gun (the owner, 16 Nov: "spray cans should give you a wrap for only one gun at a
-- time! some with the charms/hats"): keys "<id>@<weapon>" (LootTable.key); a weapon skin is already one gun's.
-- a shop bundle's wrap is every gun's (18 Nov: everyWraps, data.every.wrap).
-- the server owns all of it: rolls happen here only, with the web game's weights (Shared.LootTable.roll), and every
-- player's things live in one session-locked save (Profiles.luau: one server writes it at a time).
--
-- the remote ReplicatedStorage.JankfireRemotes.Loot (RemoteFunction), always answers a table { ok, why?, ... }:
--   ("inventory")          -> { free, robux, restricted, stock, owned = { wrap = {"id@gun"}, hat = {"id@gun"}, skin = {ids} },
--                               left = { kind = n }, soon = { kind = bool }, save = "loading"|"cloud"|"off"|"lost", dev }
--   ("buy", offerId, n?)   -> a shop offer (Shared.Shop): "crate" / "bag" / "spray" = n containers into your stock;
--                             "bundle_<name>" = its items; "wrap:<id>" / "hat:<id>" = one item from today's rotation.
--                             free while Config.LOOT_FREE. paid (Config.LOOT_ROBUX, off for now) goes through the
--                             shop's prompt and receipt instead (ShopReceipts.server.luau -> Loot.grant)
--   ("claim", offerId)     -> the same as buy (the shop's word for it while everything is free)
--   ("open", kind, n?)     -> n = 1 to 10 at once (the shop's x1/x5/x10, the inventory's how-many panel): { prize, item, strip, stop (the first), prizes, items, strips, stops,
--                             n, stock }: uses stock first, or opens free (Config.LOOT_FREE). others nearby see it
--                             (the LootShow event) unless you turned that off: ("setting", "showOpenings", false)
--   ("seen", type, keys)   -> the loadout showed these NEW ones (or you picked one): their NEW dots go (18 Nov).
--                             "inventory" also sends order = { type = keys, oldest first } and fresh = { type = { key = n } }
--   ("dev", what)          -> Studio + the place's owner only: "unlock" (wear anything, this session only, nothing
--                             saved), "lock" (back to what you own), "reset" (own nothing, no stock: saved), "stock" (+5 each),
--                             "set", { wrap = {ids}, hat = {ids} } (an inventory back as it was before a test: saved)
-- player attributes for the clients: LootStock ("bag=0;crate=1;spray=2"), LootOwned (a number that goes up whenever
-- what you own changes: ask "inventory" again), LootSave.
-- the loadout asks Loot.owns() before it takes a wrap or a hat (Loadout.luau) and listens to Loot.changed.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local PolicyService = game:GetService("PolicyService")

local Shared = ReplicatedStorage:WaitForChild("Jankfire")
local Config = require(Shared:WaitForChild("Config"))
local LootTable = require(Shared:WaitForChild("LootTable"))
local LootFloor = require(Shared:WaitForChild("LootFloor"))
-- (weapon mastery's camos, 18 Nov: granted here only through "mastery:<camo>@<gun>", never sold or gifted. docs/MASTERY.md)
local Mastery = require(Shared:WaitForChild("Mastery"))
local PlayConfig = require(Shared:WaitForChild("PlayConfig"))
local BetaSkins = require(Shared:WaitForChild("BetaSkins")) -- (11 Dec 2026: the BETA set, betaSkins below)
local Profiles = require(script.Parent:WaitForChild("Profiles"))
local Remotes = ReplicatedStorage:WaitForChild("JankfireRemotes")
local Remote = Remotes:WaitForChild("Loot") :: RemoteFunction
-- the openings others see (LootShow.client.luau draws them): made here if the place doesn't have it yet
local Show = Remotes:FindFirstChild("LootShow") :: RemoteEvent?
if not Show then
	local e = Instance.new("RemoteEvent")
	e.Name = "LootShow"
	e.Parent = Remotes
	Show = e
end
local SHOW_RANGE = 160 -- studs: players further away than this don't get the event

local Loot = {}
local CATALOG = "Shop" -- the shop's catalog in ReplicatedStorage.Jankfire (Shop.luau: offers, prices, product ids, rotation)
local function TYPES(): { string } return LootTable.ownTypes() end -- what can be owned on Roblox today
local BUY_MAX = 10

local changed = Instance.new("BindableEvent")
Loot.changed = changed.Event -- (player): what they own changed (the loadout republishes)
local loadedE = Instance.new("BindableEvent")
Loot.loaded = loadedE.Event -- (player): their save has just loaded (Trading.luau finishes a trade the save missed)

local store = Profiles.new("JankfireLoot_v1", function()
	-- (v 2: wraps and hats are "<id>@<weapon>" pairs; v 1 had bare ids, owned on every gun: migrate() below)
	return { v = 2, inv = { wrap = {}, hat = {}, skin = {} }, stock = { crate = 0, bag = 0, spray = 0 },
		opened = { crate = 0, bag = 0, spray = 0 }, receipts = {}, since = os.time(),
		settings = { showOpenings = true } } -- (others see your openings: Settings [P])
end)

type State = { prof: Profiles.Profile?, owned: { [string]: { [string]: boolean } }, ready: boolean, rev: number,
	saveAt: number?, restricted: boolean, lastOpen: number, budget: number, budgetT: number, devAll: boolean }
local st: { [Player]: State } = {}
local rng = Random.new()

-- ------------------------------------------------------------------ what you own
-- (wraps and hats are owned one gun at a time: their keys are "<id>@<weapon>"; a skin's key is its id)
local function sets(data: any): { [string]: { [string]: boolean } }
	local out = {}
	for _, t in TYPES() do
		out[t] = {}
		local list = data.inv[t]
		if type(list) == "table" then
			for _, k in list do
				local i = LootTable.pairInfo(t, k)
				if i then out[t][i.key] = true end
			end
		end
	end
	return out
end

-- a save from before wraps and hats were won one gun at a time (v 1: bare ids, worn on every gun) becomes pairs on
-- every gun that takes it, so nobody loses anything (16 Nov 2026: only that day's test saves had v 1)
local function migrate(data: any)
	if (tonumber(data.v) or 1) >= 2 then return end
	for _, t in { "wrap", "hat" } do
		local out, seen = {}, {}
		for _, k in (if type(data.inv[t]) == "table" then data.inv[t] else {}) do
			local id, w = LootTable.split(k)
			local guns = if w then { w } else LootTable.weapons(t)
			for _, g in guns do
				local i = LootTable.pairInfo(t, LootTable.key(t, id :: string, g))
				if i and not seen[i.key] then seen[i.key] = true; table.insert(out, i.key) end
			end
		end
		data.inv[t] = out
	end
	data.v = 2
end

-- does this player own this cosmetic on this gun? free things: yes, everywhere. no gun given: on any gun
function Loot.owns(p: Player, t: string, id: string, weapon: string?): boolean
	if LootTable.isFree(t, id) then return true end
	local s = st[p]
	if not s then return false end
	if s.devAll and LootTable.info(t, id) then return true end -- (the owner's Studio "unlock": every pair, this session only)
	-- (a shop bundle's wrap is every gun's: data.every.wrap, 18 Nov)
	local ev = s.prof and type(s.prof.data.every) == "table" and s.prof.data.every.wrap
	if t == "wrap" and type(ev) == "table" and ev[id] == true then return true end
	local set = s.owned[t]
	if not set then return false end
	if t == "skin" then return set[LootTable.key(t, id, weapon)] == true end
	-- (a VIP wrap or hat is worn on every gun: owning it on one is owning it, guns added later too)
	-- (and so is the VIP daily reward's exclusive wrap or hat: VipDailyData, "worn on every gun, like the VIP pack's")
	if weapon and not LootTable.vipOnly(t, id) and not LootTable.exclusive(t, id) then return set[LootTable.key(t, id, weapon)] == true end
	for k in set do if LootTable.split(k) == id then return true end end
	return false
end
function Loot.ready(p: Player): boolean
	local s = st[p]
	return s ~= nil and s.ready
end
function Loot.ownedOf(p: Player): { [string]: { [string]: boolean } }
	local s = st[p]
	return if s then s.owned else {}
end

local function stockOf(s: State): { [string]: number }
	local out = {}
	local d = s.prof and s.prof.data
	for _, k in LootTable.KINDS do out[k] = if d then math.max(0, math.floor(tonumber(d.stock[k]) or 0)) else 0 end
	return out
end

local function publish(p: Player)
	local s = st[p]
	if not s or not p.Parent then return end
	local stock = stockOf(s)
	local bits = {}
	for k, n in stock do table.insert(bits, k .. "=" .. n) end
	table.sort(bits)
	p:SetAttribute("LootStock", table.concat(bits, ";")) -- ("bag=0;crate=1;spray=2;spraycosmic=0;...": every kind, 20 Nov)
	p:SetAttribute("LootOwned", s.rev)
	p:SetAttribute("LootSave", if not s.ready then "loading" elseif s.prof then s.prof.state else "off")
	local set = s.prof and s.prof.data.settings
	p:SetAttribute("LootShowOpenings", not (type(set) == "table" and set.showOpenings == false))
end

local function touch(p: Player, s: State, saveIn: number?)
	s.rev += 1
	if s.prof then s.prof.dirty = true end
	if saveIn then s.saveAt = math.min(s.saveAt or math.huge, os.clock() + saveIn) end
	publish(p)
	changed:Fire(p)
end

-- (the owner, 18 Nov 2026: "if you unlock a spray it should be placed at the start of the scroll"): a new thing goes on
-- the END of data.inv[type], so that list is the order things were got in (the loadout sorts newest first; no times
-- needed, and everything owned before has its place already). and it's fresh (data.fresh[type][key] = a running count,
-- data.freshN) until the player has seen it in the loadout ("seen"): the NEW dot. quiet = not new to them (applyOld)
-- (the owner, 18 Nov 2026: "the wraps in the bundle are given to all guns, if a bundle has a wrap its for all guns"):
-- a shop bundle's wrap (Shop's W(): every = true) is owned on every gun that takes a wrap, the gadgets too: all its
-- pairs, and data.every.wrap[id], so Loot.owns says yes on any gun and a gun added later gets its pair when the save
-- loads (everyWraps). a container's wrap stays one gun's; a VIP wrap was every gun's already
local function everyOf(d: any): { [string]: boolean }
	d.every = if type(d.every) == "table" then d.every else {}
	if type(d.every.wrap) ~= "table" then d.every.wrap = {} end
	return d.every.wrap
end
local FRESH_MAX = 300 -- (per type: past it, the oldest fresh marks go)
local function give(s: State, it: LootTable.Item, quiet: boolean?)
	local d = (s.prof :: Profiles.Profile).data
	local key = LootTable.key(it.type, it.id, it.weapon)
	d.inv[it.type] = d.inv[it.type] or {}
	table.insert(d.inv[it.type], key)
	s.owned[it.type] = s.owned[it.type] or {}
	s.owned[it.type][key] = true
	if not quiet then
		d.fresh = if type(d.fresh) == "table" then d.fresh else {}
		local f = d.fresh[it.type]
		if type(f) ~= "table" then f = {}; d.fresh[it.type] = f end
		d.freshN = (tonumber(d.freshN) or 0) + 1
		f[key] = d.freshN
	end
end
-- the pairs a shop item stands for: { kind, id, weapon } is one pair; with no weapon (an old-style bundle) every gun
local function pairsOf(it: any): { LootTable.Item }
	local out = {}
	if type(it) ~= "table" or type(it.kind) ~= "string" or type(it.id) ~= "string" then return out end
	-- (a shop bundle's wrap, every = true: every gun's. 18 Nov)
	local guns = if it.kind == "skin" then { "" } elseif it.kind == "wrap" and it.every == true then LootTable.weapons("wrap")
		elseif type(it.weapon) == "string" then { it.weapon } else LootTable.weapons(it.kind)
	for _, g in guns do
		local i = LootTable.pairInfo(it.kind, LootTable.key(it.kind, it.id, if g ~= "" then g else nil))
		if i then table.insert(out, i) end
	end
	return out
end

-- the place's owner, in Studio only (the test tools)
local function isDev(p: Player): boolean
	if not RunService:IsStudio() then return false end
	if game.CreatorType == Enum.CreatorType.User then return p.UserId == game.CreatorId end
	local ok, rank = pcall(function() return p:GetRankInGroup(game.CreatorId) end)
	return ok and rank == 255
end

local function catalog(): any
	local m = Shared:FindFirstChild(CATALOG)
	if not m or not m:IsA("ModuleScript") then return nil end
	local ok, c = pcall(require, m)
	return if ok and type(c) == "table" then c else nil
end

local function addStock(s: State, grant: { [string]: number }, uncapped: boolean?)
	local d = (s.prof :: Profiles.Profile).data
	for kind, n in grant do
		if LootTable.CONTAINERS[kind] and type(n) == "number" and n > 0 then
			local have = (tonumber(d.stock[kind]) or 0) + math.floor(n)
			-- while containers are free (LOOT_FREE) a "buy" costs nothing: keep that stock small, or a script spamming
			-- "buy" builds a saved hoard that still opens once they cost robux (the anti-cheat audit, 17 Nov 2026)
			-- (uncapped: a server grant with a count, the owner's GIFT: OwnerDev.server. never a client's "buy")
			if Config.LOOT_FREE and not uncapped then have = math.min(have, BUY_MAX) end
			d.stock[kind] = have
		end
	end
end

-- a shop offer, given: a container = one more in stock (n of them), a bundle / single = its items (the ones you lack).
-- returns the items it gave
local function grantOffer(s: State, o: any, n: number?, uncapped: boolean?): { LootTable.Item }
	local got = {}
	if o.type == "container" then
		local c = LootTable.CONTAINERS[o.id]
		if c and c.legacy then
			-- (the first Spray Can, from anything that still gives "spray": the VIP daily reward, the lore NPCs, a gift or a
			-- receipt from before the sets. each one a spray set at random instead, LootTable.fresh. 20 Nov)
			local g = {}
			for _ = 1, n or 1 do local id = LootTable.fresh(o.id, rng); g[id] = (g[id] or 0) + 1 end
			addStock(s, g, uncapped)
		elseif c then
			addStock(s, { [o.id] = n or 1 }, uncapped)
		end
		return got
	end
	local c = catalog()
	local items = if o.type == "mastery" then o.items elseif c and type(c.contents) == "function" then c.contents(o) else {}
	local d = (s.prof :: Profiles.Profile).data
	for _, it in items do
		-- (a bundle's wrap, every = true: every gun's pair, and kept for guns added later. NEW only on the gun it's shown
		-- on, and that pair is the one the buyer is told they got)
		local every = type(it) == "table" and it.kind == "wrap" and it.every == true
		if every then everyOf(d)[it.id] = true end
		local shown, first = false, nil
		for _, i in pairsOf(it) do
			if i.rarity ~= "free" and not (s.owned[i.type] and s.owned[i.type][i.key]) then
				give(s, i, every and i.weapon ~= it.weapon)
				if not every or i.weapon == it.weapon then table.insert(got, i); shown = true elseif not first then first = i end
			end
		end
		if every and not shown and first then table.insert(got, first) end
	end
	return got
end

-- a save's bundle wraps on every gun, when it loads. once: a bundle bought before 18 Nov (its wraps were one named gun's
-- each then, and no purchase was written down) counts as bought when every one of its pairs is owned as it was, and its
-- wraps get marked every gun's. then every gun that takes a wrap gets the pair it lacks (a gun added since), quietly
local function everyWraps(s: State)
	local prof = s.prof
	if not prof then return end
	local d = prof.data
	local ev = everyOf(d)
	if d.everyV ~= 1 then
		local c = catalog()
		for _, b in (if c and type(c.bundles) == "table" then c.bundles else {}) :: { any } do
			if b.set or type(b.items) ~= "table" then continue end
			local all, wraps = true, {}
			for _, it in b.items do
				if it.kind == "wrap" and it.every == true then table.insert(wraps, it.id) end
				local set = s.owned[it.kind]
				if not (set and set[LootTable.key(it.kind, it.id, it.weapon)]) then all = false end
			end
			if all then for _, id in wraps do ev[id] = true end end
		end
		d.everyV = 1
		prof.dirty = true
	end
	local guns = LootTable.weapons("wrap")
	for id in ev do
		for _, g in guns do
			local i = LootTable.pairInfo("wrap", LootTable.key("wrap", id, g))
			if i and i.rarity ~= "free" and not (s.owned.wrap and s.owned.wrap[i.key]) then give(s, i, true); prof.dirty = true end
		end
	end
end

-- ------------------------------------------------------------------ others see your openings
-- the owner, 16 Nov: "when they're on the ground, other people can see it and what you get! you can disable that
-- option in the settings like hide it from other people". after an open, everyone else within SHOW_RANGE studs gets
-- one small event: where the containers land (round you, as the server sees you: Shared.LootFloor.layout, the same
-- ring your own client drops them in), what they were and what came out. their client draws the containers, the pops
-- and every prize over its container (no reel). off in Settings = nothing is sent.
-- (`ahead` / `side` move the middle of the ring: a test from the side)
local function spotOf(p: Player, kind: string, n: number, ahead: number?, side: number?): any
	local ch = p.Character
	local root = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not ch or not root then return nil end
	local look = root.CFrame.LookVector
	local flat = Vector3.new(look.X, 0, look.Z)
	flat = if flat.Magnitude > 1e-3 then flat.Unit else Vector3.new(0, 0, -1)
	local right = flat:Cross(Vector3.yAxis)
	local at = if ahead or side then root.Position + flat * (ahead or 0) + right * (side or 0) else nil
	local ok, lay = pcall(LootFloor.layout, ch, flat, kind, math.clamp(n, 1, 10), at)
	if not ok or type(lay) ~= "table" or #lay.cfs == 0 then
		warn("[jankfire] loot layout: " .. tostring(lay))
		return nil
	end
	return lay
end
local function showData(p: Player, kind: string, prizes: { any }, lay: any): any
	local list = {}
	for i, q in prizes do
		if i > 10 then break end
		list[i] = { type = q.type, id = q.id, weapon = q.weapon, name = q.name, rarity = q.rarity }
	end
	return { uid = p.UserId, who = p.DisplayName, kind = kind, cf = lay.cfs[1], cfs = lay.cfs, k = lay.k, prizes = list, n = #prizes }
end
local function broadcast(p: Player, s: State, kind: string, prizes: { any })
	local set = s.prof and s.prof.data.settings
	if type(set) == "table" and set.showOpenings == false then return end
	if not Show then return end
	local lay = spotOf(p, kind, #prizes)
	if not lay then return end
	local cf = lay.cfs[1] :: CFrame
	local data = showData(p, kind, prizes, lay)
	for _, q in Players:GetPlayers() do
		if q ~= p then
			local qr = q.Character and q.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
			if qr and (qr.Position - cf.Position).Magnitude <= SHOW_RANGE then (Show :: RemoteEvent):FireClient(q, data) end
		end
	end
end

-- ------------------------------------------------------------------ the remote
local function spend(s: State): boolean
	local t = os.clock()
	s.budget = math.min(20, s.budget + (t - s.budgetT) * 4); s.budgetT = t
	if s.budget < 1 then return false end
	s.budget -= 1
	return true
end

local function inventory(p: Player, s: State): any
	local owned = {}
	for _, t in TYPES() do
		local ids = {}
		for id in s.owned[t] or {} do table.insert(ids, id) end
		table.sort(ids)
		owned[t] = ids
	end
	-- (the order things were got in, oldest first, and the fresh ones with their count: the loadout's newest-first strips
	-- and NEW dots. a fresh mark on something not owned any more goes, and past FRESH_MAX a type keeps its newest)
	local order, fresh = {}, {}
	local d = s.prof and s.prof.data
	for _, t in TYPES() do
		local list, seen = {}, {}
		for _, k in (if d and type(d.inv[t]) == "table" then d.inv[t] else {}) do
			local i = LootTable.pairInfo(t, k)
			if i and not seen[i.key] and s.owned[t] and s.owned[t][i.key] then seen[i.key] = true; table.insert(list, i.key) end
		end
		order[t] = list
		local f = if d and type(d.fresh) == "table" then d.fresh[t] else nil
		local nf = {}
		if type(f) == "table" then
			local keep, drop = {}, {}
			for k, n in f do
				if type(k) == "string" and seen[k] then table.insert(keep, { k = k, n = tonumber(n) or 0 }) else table.insert(drop, k) end
			end
			table.sort(keep, function(x, y) return x.n > y.n end)
			for j, x in keep do if j <= FRESH_MAX then nf[x.k] = x.n else table.insert(drop, x.k) end end
			for _, k in drop do f[k] = nil end
			if #drop > 0 and s.prof then s.prof.dirty = true end
		end
		fresh[t] = nf
	end
	local everyList = {} -- (the bundle wraps you have on every gun)
	if d and type(d.every) == "table" and type(d.every.wrap) == "table" then for id in d.every.wrap do table.insert(everyList, id) end end
	table.sort(everyList)
	local left, soon = {}, {}
	for _, k in LootTable.KINDS do
		local o = LootTable.odds(k, s.owned)
		left[k], soon[k] = o.left, o.soon
	end
	return { ok = true, free = Config.LOOT_FREE == true, robux = Config.LOOT_ROBUX == true, restricted = s.restricted,
		stock = stockOf(s), owned = owned, left = left, soon = soon, order = order, fresh = fresh, every = everyList,
		inv = { wrap = owned.wrap, hat = owned.hat, skin = owned.skin, stock = stockOf(s) },
		save = if not s.ready then "loading" elseif s.prof then s.prof.state else "off", dev = isDev(p), devAll = s.devAll,
		showOpenings = not (s.prof ~= nil and type(s.prof.data.settings) == "table" and s.prof.data.settings.showOpenings == false) }
end

local function handle(p: Player, op: unknown, a: unknown, b: unknown): any
	local s = st[p]
	if not s then return { ok = false, why = "still loading" } end
	if not spend(s) then return { ok = false, why = "slow down" } end
	if op == "inventory" then return inventory(p, s) end
	if not s.ready or not s.prof then return { ok = false, why = "your items are still loading" } end
	if s.prof.state == "lost" then return { ok = false, why = "your items opened in another server" } end
	local d = s.prof.data

	if op == "buy" or op == "claim" then
		-- a shop offer by id: "crate" / "bag" / "spray" (a container into your stock; count 1..10), "bundle_<name>"
		-- (a fixed set of items), "wrap:<id>" / "hat:<id>" (a single, only while it is in today's rotation)
		local c = catalog()
		local o = if c and type(c.offer) == "function" and type(a) == "string" then c.offer(a) else nil
		if not o and type(a) == "string" and LootTable.CONTAINERS[a] then o = { id = a, type = "container", robux = 0 } end
		if type(o) ~= "table" then return { ok = false, why = "that isn't for sale" } end
		-- (a game pass's pack, the VIP one: only the shop's Vip module gives it, through Loot.grant)
		if o.type == "pass" then return { ok = false, why = "comes with VIP" } end
		if o.type == "container" and LootTable.CONTAINERS[o.id] and LootTable.CONTAINERS[o.id].legacy then return { ok = false, why = "not sold any more" } end
		if o.type == "single" and c and type(c.onSale) == "function" and not c.onSale(a) then return { ok = false, why = "that one's not in today's shop" } end
		local n = if o.type == "container" and type(b) == "number" and b == math.floor(b) then b else 1
		if n < 1 or n > BUY_MAX then return { ok = false, why = ("1 to %d at a time"):format(BUY_MAX) } end
		if Config.LOOT_ROBUX and (o.robux or 0) > 0 then
			-- (paid: the shop's prompt and receipt, ShopReceipts.server.luau -> Loot.grant)
			return { ok = false, why = "that one costs robux now" }
		end
		if not Config.LOOT_FREE and (o.robux or 0) > 0 then return { ok = false, why = "the shop is closed" } end
		if o.type ~= "container" and c and type(c.contents) == "function" then
			-- (a weapon mastery camo is never for sale: it comes from levelling its gun)
			for _, it in c.contents(o) do
				if type(it) == "table" and Mastery.masteryOnly(it.kind, it.id) then return { ok = false, why = "unlocked by weapon level" } end
			end
			local missing = 0
			for _, it in c.contents(o) do
				for _, i in pairsOf(it) do if i.rarity ~= "free" and not (s.owned[i.type] and s.owned[i.type][i.key]) then missing += 1 end end
			end
			if missing == 0 then return { ok = false, why = "you have all of that already" } end
		end
		local got = grantOffer(s, o, n)
		touch(p, s, if o.type == "container" then 10 else 3)
		local items = {}
		for _, i in got do table.insert(items, { kind = i.type, type = i.type, id = i.id, weapon = i.weapon, key = i.key, name = i.name, rarity = i.rarity }) end
		return { ok = true, stock = stockOf(s), items = items }

	elseif op == "open" then
		-- ("open", kind, n): n = 1, 5 or 10 at once, rolled one after another in this one request (the same odds, and
		-- never a pair twice: each prize is yours before the next roll). fewer left than n: as many as there are
		if type(a) ~= "string" or not LootTable.CONTAINERS[a] then return { ok = false, why = "no such container" } end
		local n = if type(b) == "number" and b == math.floor(b) then math.clamp(b, 1, BUY_MAX) else 1 -- (any count to ten, 19 Nov)
		local now = os.clock()
		if now - s.lastOpen < (if n > 1 then 1.2 else 0.6) then return { ok = false, why = "slow down" } end
		local have = math.floor(tonumber(d.stock[a]) or 0)
		-- (the first Spray Can opens only from stock, even while containers are free: it isn't given any more. 20 Nov)
		if LootTable.CONTAINERS[a].legacy then
			if have <= 0 then return { ok = false, why = "no spray cans left" } end
			n = math.min(n, have)
		end
		if have < n and not Config.LOOT_FREE then
			return { ok = false, why = if have <= 0 then ("no %s left"):format(string.lower(LootTable.CONTAINERS[a].plural)) else ("you only have %d"):format(have) }
		end
		local prizes = {}
		for i = 1, n do
			local prize, why = LootTable.roll(a, s.owned, rng)
			if not prize then
				if i == 1 then
					return { ok = false, why = if why == "soon" then "coming soon: nothing in it is on roblox yet" else "you own everything in it already" }
				end
				break
			end
			give(s, prize)
			table.insert(prizes, prize)
		end
		s.lastOpen = now
		local used = math.min(have, #prizes)
		d.stock[a] = have - used
		d.opened[a] = (tonumber(d.opened[a]) or 0) + #prizes
		touch(p, s, 3)
		local function slim(c: any): any
			return { type = c.type, id = c.id, weapon = c.weapon, key = c.key, name = c.name, rarity = c.rarity }
		end
		local strips, stops, list, items = {}, {}, {}, {}
		for i, q in prizes do
			local cards, stop = LootTable.strip(a, q, rng, if #prizes > 1 then LootTable.STRIP_QUICK else nil)
			local strip = table.create(#cards)
			for j, c in cards do strip[j] = slim(c) end
			strips[i], stops[i] = strip, stop
			list[i] = slim(q)
			items[i] = { kind = q.type, id = q.id, weapon = q.weapon, key = q.key, name = q.name, rarity = q.rarity }
		end
		broadcast(p, s, a, prizes)
		local first = prizes[1]
		return { ok = true, n = #prizes, short = #prizes < n,
			prize = { type = first.type, id = first.id, weapon = first.weapon, key = first.key, name = first.name, rarity = first.rarity, kind = a },
			item = items[1], strip = strips[1], stop = stops[1],
			prizes = list, items = items, strips = strips, stops = stops,
			stock = stockOf(s), usedStock = used > 0, used = used }

	elseif op == "seen" then
		-- ("seen", type, { keys }): the loadout showed these NEW ones, or you picked one: no NEW dot on them from now on.
		-- nothing else changes, so LootOwned stays (no client asks again); written with the next save
		if type(a) ~= "string" or type(b) ~= "table" then return { ok = false, why = "something broke. try again" } end
		local f = if type(d.fresh) == "table" then d.fresh[a] else nil
		local n = 0
		if type(f) == "table" then
			for i, k in ipairs(b :: { any }) do
				if i > 200 then break end
				if type(k) == "string" and f[k] ~= nil then f[k] = nil; n += 1 end
			end
		end
		if n > 0 then
			(s.prof :: Profiles.Profile).dirty = true
			s.saveAt = math.min(s.saveAt or math.huge, os.clock() + 20)
		end
		return { ok = true, n = n }

	elseif op == "setting" then
		-- ("setting", "showOpenings", on): others see your openings or not (Settings [P]); saved with your things
		if a ~= "showOpenings" or type(b) ~= "boolean" then return { ok = false, why = "something broke. try again" } end
		d.settings = if type(d.settings) == "table" then d.settings else {}
		d.settings.showOpenings = b
		touch(p, s, 5)
		return { ok = true, showOpenings = b }

	elseif op == "dev" then
		if not isDev(p) then return { ok = false, why = "something broke. try again" } end
		if a == "unlock" then
			-- (wear anything, this session only: nothing is saved, and containers still roll on what you really own)
			s.devAll = true
		elseif a == "lock" then
			s.devAll = false
		elseif a == "reset" then
			d.inv = {}
			for _, t in TYPES() do d.inv[t] = {} end
			d.stock = {}
			for _, k in LootTable.KINDS do d.stock[k] = 0 end
			d.fresh = {}
			d.every = {}
			s.owned = sets(d)
		elseif a == "stock" then
			local g = {}
			for _, k in LootTable.KINDS do g[k] = 5 end -- (every kind: the spray sets and the first Spray Can too)
			addStock(s, g)
		elseif a == "setstock" and type(b) == "table" then
			-- (a test's containers put back as they were: { kind = n }, every kind not named 0. saved. 20 Nov)
			d.stock = {}
			for _, k in LootTable.KINDS do d.stock[k] = math.max(0, math.floor(tonumber((b :: any)[k]) or 0)) end
		elseif a == "restricted" then
			-- (Studio tests: act as a player Roblox's policy keeps from paid random items, or not; this session only)
			s.restricted = b == true
		elseif a == "show" then
			-- (what others see when you open, sent to you yourself, a few studs to the side: nothing is given.
			-- ("dev", "show", { kind = "spray", n = 1, ahead = 9, side = 6 }))
			local o = if type(b) == "table" then b :: any else {}
			local kind = if type(o.kind) == "string" and LootTable.CONTAINERS[o.kind] then o.kind else "spray"
			local pool = LootTable.pool(kind)
			if #pool == 0 or not Show then return { ok = false, why = "nothing to show" } end
			local count = math.clamp(math.floor(tonumber(o.n) or 1), 1, 10)
			-- (one: beside you, as before; a ring: round you, unless asked to move it)
			local lay = if count == 1 then spotOf(p, kind, 1, tonumber(o.ahead) or 9, tonumber(o.side) or 6)
				else spotOf(p, kind, count, tonumber(o.ahead), tonumber(o.side))
			if not lay then return { ok = false, why = "no character" } end
			local prizes = {}
			for i = 1, count do
				local q = pool[rng:NextInteger(1, #pool)]
				if type(o.rarity) == "string" and i == 1 then
					for _, x in pool do if x.rarity == o.rarity then q = x; break end end
				end
				prizes[i] = q
			end
			(Show :: RemoteEvent):FireClient(p, showData(p, kind, prizes, lay))
			return { ok = true }
		elseif a == "set" and type(b) == "table" then
			-- (put an inventory back as it was before a test: { wrap = {keys}, hat = {keys}, skin = {ids} })
			local inv = {}
			for _, t in TYPES() do inv[t] = {} end -- (every owned type: the card looks too)
			for _, t in TYPES() do
				local list = (b :: any)[t]
				if type(list) == "table" then
					for _, k in list do
						local i = LootTable.pairInfo(t, k)
						if i and not table.find(inv[t], i.key) then table.insert(inv[t], i.key) end
					end
				end
			end
			d.inv = inv
			-- (and the bundle wraps' every-gun marks, if given: { every = { ids } })
			if type((b :: any).every) == "table" then
				local ev = {}
				for _, id in (b :: any).every do if type(id) == "string" then ev[id] = true end end
				d.every = { wrap = ev }
			end
			s.owned = sets(d)
		else
			return { ok = false, why = "unlock, lock, reset, stock, set or show" }
		end
		touch(p, s, 2)
		return inventory(p, s)
	end
	return { ok = false, why = "something broke. try again" }
end

Remote.OnServerInvoke = function(p: Player, op: unknown, a: unknown, b: unknown)
	local ok, res = pcall(handle, p, op, a, b)
	if not ok then
		warn("[jankfire] loot: " .. tostring(res))
		return { ok = false, why = "something broke. try again" }
	end
	return res
end

-- ------------------------------------------------------------------ Robux (Config.LOOT_ROBUX; off while testing)
-- the shop's ShopReceipts.server.luau owns Roblox's prompt and ProcessReceipt (one script may set it); when a receipt
-- comes it calls Loot.grant. a purchase only counts once it is written: the purchase id is saved with what it gave, so
-- a receipt Roblox sends twice (a crash before it heard back) gives once. false = not written: Roblox asks again later
-- (n, 18 Nov 2026, the owner's GIFT tab: that many of a container in one write under the one receipt, past the free
-- mode's stock cap; 1 to 999. ignored for anything else. Loot.GRANT_COUNT says this module takes it)
Loot.GRANT_COUNT = true
function Loot.grant(p: Player, offerId: string, purchaseId: any, n: number?): boolean
	local s = st[p]
	if not s or not s.ready or not s.prof or (s.prof.state ~= "cloud" and s.prof.state ~= "off") then return false end
	local prof = s.prof :: Profiles.Profile
	local d = prof.data
	local id = tostring(purchaseId)
	if table.find(d.receipts, id) then return true end
	local c = catalog()
	local o: any = nil
	-- (a weapon mastery camo, "mastery:<camo>@<gun>": only MasteryXp asks, when that gun reaches the camo's level. it
	-- isn't in the catalog: no offer can be bought, rolled or gifted into one)
	local mid, mw = string.match(tostring(offerId), "^mastery:([%w_]+)@([%w_]+)$")
	if mid and mw then
		if not Mastery.isCamo(mid) or not LootTable.takes("wrap", mw) then
			warn(("[jankfire] loot: grant of %s: no such camo or gun"):format(tostring(offerId)))
			return false
		end
		o = { id = offerId, type = "mastery", items = { { kind = "wrap", id = mid, weapon = mw } } }
	elseif string.match(tostring(offerId), "^zmwrap:") then
		-- (27 Nov 2026, ZOMBIES: an extraction's zombies-only wrap, "zmwrap:<wrap>": only ZombieRewards asks, on the
		-- server's extraction. never in the catalog: only a wrap the Roster marks earned = "zombies" (Roster.EARNED). on
		-- every gun, kept for guns added later, as a shop bundle's wrap (data.every.wrap; the wraps session's call)
		local zid = string.match(tostring(offerId), "^zmwrap:([%w_]+)$")
		local Roster = require(Shared:WaitForChild("Roster")) :: any
		local row = zid and Roster.wrapById and Roster.wrapById[zid]
		if not zid or not row or row.earned ~= "zombies" then
			warn(("[jankfire] loot: grant of %s: no such zombies wrap"):format(tostring(offerId)))
			return false
		end
		o = { id = offerId, type = "mastery", items = { { kind = "wrap", id = zid, every = true } } } -- (granted the mastery way: no catalog)
	else
		o = if c and type(c.offer) == "function" and type(offerId) == "string" then c.offer(offerId) else nil
		if not o and type(offerId) == "string" and LootTable.CONTAINERS[offerId] then o = { id = offerId, type = "container" } end
		if type(o) ~= "table" then
			warn(("[jankfire] loot: grant of %s: no such offer"):format(tostring(offerId)))
			return false
		end
		-- (never gifted or bought: a gift or a pack with a mastery camo in it is refused whole)
		if o.type ~= "container" and c and type(c.contents) == "function" then
			for _, it in c.contents(o) do
				if type(it) == "table" and Mastery.masteryOnly(it.kind, it.id) then
					warn(("[jankfire] loot: grant of %s: a mastery camo comes only from weapon level"):format(tostring(offerId)))
					return false
				end
			end
		end
	end
	local before = { stock = table.clone(d.stock), inv = {} :: any,
		every = if type(d.every) == "table" and type(d.every.wrap) == "table" then table.clone(d.every.wrap) else nil }
	for t, list in d.inv do before.inv[t] = table.clone(list) end
	local count = if type(n) == "number" and n == n then math.clamp(math.floor(n), 1, 999) else nil
	grantOffer(s, o, count or 1, count ~= nil)
	table.insert(d.receipts, id)
	while #d.receipts > 100 do table.remove(d.receipts, 1) end
	prof.dirty = true
	if not Profiles.save(store, prof) then
		-- not written: take it back
		d.stock, d.inv = before.stock, before.inv
		if type(d.every) == "table" then d.every.wrap = before.every or {} end
		s.owned = sets(d)
		local i = table.find(d.receipts, id)
		if i then table.remove(d.receipts, i) end
		return false
	end
	touch(p, s)
	return true
end

-- has this player's save taken this receipt id already? (the owner's gift-everyone events: a second delivery of one
-- event id gives nothing and shows no second present. a save not loaded here answers false)
function Loot.hasReceipt(p: Player, id: string): boolean
	local s = st[p]
	local d = s and s.prof and s.prof.data
	return d ~= nil and type(d.receipts) == "table" and table.find(d.receipts, tostring(id)) ~= nil
end

-- (Studio tests only: every pair pred(type, key) says yes to comes off this player's save, its NEW mark too, and the
-- receipts rcpt(id) says yes to. a test's grants undone (MasteryXp's "drop"). returns how many pairs went)
function Loot.testDrop(p: Player, pred: (string, string) -> boolean, rcpt: ((string) -> boolean)?): number
	if not RunService:IsStudio() then return 0 end
	local s = st[p]
	if not s or not s.ready or not s.prof then return 0 end
	local d = s.prof.data
	local n = 0
	for t, list in d.inv do
		if type(list) == "table" then
			local keep = {}
			for _, k in list do
				if type(k) == "string" and pred(t, k) then n += 1 else table.insert(keep, k) end
			end
			d.inv[t] = keep
		end
	end
	if type(d.fresh) == "table" then
		for t, f in d.fresh do
			if type(f) == "table" then for k in f do if type(k) == "string" and pred(t, k) then f[k] = nil end end end
		end
	end
	if rcpt then
		local keep = {}
		for _, r in d.receipts do if not rcpt(tostring(r)) then table.insert(keep, r) end end
		d.receipts = keep
	end
	s.owned = sets(d)
	touch(p, s, 1)
	return n
end

-- may this player buy random items with Robux? (Roblox's PolicyService: false for some ages and countries)
function Loot.restricted(p: Player): boolean
	local s = st[p]
	return s == nil or s.restricted
end

-- ------------------------------------------------------------------ what you wore before
-- wraps and hats were free to wear before they had to be won: whatever is in your saved loadout (Loadout.luau hands it
-- over when it loads) becomes yours, once per player (data.migrated), so turning ownership on took nothing off anyone.
-- after that the loadout only saves what you own, so this can never give anything new
local oldPicks: { [Player]: { { type: string, id: string, weapon: string? } } } = {}
local function applyOld(p: Player, s: State)
	local items = oldPicks[p]
	local prof = s.prof
	if not items or not prof then return end
	oldPicks[p] = nil
	if prof.data.migrated then return end
	for _, x in items do
		local i = LootTable.pairInfo(x.type, LootTable.key(x.type, x.id, x.weapon))
		if i and i.rarity ~= "free" and not (s.owned[i.type] and s.owned[i.type][i.key]) then give(s, i, true) end -- (quiet: not new to them)
	end
	prof.data.migrated = true
	touch(p, s, 5)
end
function Loot.grandfather(p: Player, items: { { type: string, id: string, weapon: string? } })
	oldPicks[p] = items
	local s = st[p]
	if s and s.ready then applyOld(p, s) end
end

-- a skin retired for another (LootTable.REPLACED, 18 Nov: the Seraph set's rifle is the owner's Tripo one): an owned old
-- one becomes the new one in its place in the list (so its order holds), its NEW mark too. nobody loses anything.
-- true = the save changed
local function replaced(d: any): boolean
	local map = LootTable.REPLACED
	local list = if type(d.inv) == "table" then d.inv.skin else nil
	if type(list) ~= "table" or next(map) == nil then return false end
	local out, seen, n = {}, {}, 0
	for _, k in list do
		local to = if type(k) == "string" then map[k] else nil
		if to then n += 1 end
		local key = to or k
		if not seen[key] then seen[key] = true; table.insert(out, key) end
	end
	if n == 0 then return false end
	d.inv.skin = out
	local f = if type(d.fresh) == "table" then d.fresh.skin else nil
	if type(f) == "table" then
		for old, new in map do if f[old] ~= nil then f[new] = f[new] or f[old]; f[old] = nil end end
	end
	return true
end

-- a skin dropped from the game (LootTable.RETIRED, 18 Nov: the Fat Cigar, tobacco): an owned one goes, and its owner
-- gets the container named in its place (a Duffel Bag). true = the save changed
local function retired(d: any): boolean
	local map = LootTable.RETIRED
	local list = if type(d.inv) == "table" then d.inv.skin else nil
	if type(list) ~= "table" or type(map) ~= "table" or next(map) == nil then return false end
	local out, n = {}, 0
	for _, k in list do
		local kind = if type(k) == "string" then map[k] else nil
		if kind then
			n += 1
			d.stock = if type(d.stock) == "table" then d.stock else {}
			d.stock[kind] = (tonumber(d.stock[kind]) or 0) + 1
		else
			table.insert(out, k)
		end
	end
	if n == 0 then return false end
	d.inv.skin = out
	return true
end

-- ------------------------------------------------------------------ trading (server/Trading.luau, 18 Nov 2026)
-- the trade module moves things between two saves itself (docs/TRADING.md: a ledger decides, each save keeps a receipt,
-- a save that missed a trade finishes it when it loads). here: a handle on one side's save, the same shape for a player
-- and for a Studio test's stand-in. { id, data (the save's table: inv, stock, fresh, every, trades...), save() -> written?,
-- done() (what they own was changed in data: recount it, tell the loadout, flair and card), state() -> "cloud" | "off" | ... }
function Loot.tradeHandle(p: Player): any?
	local s = st[p]
	if not s or not s.ready or not s.prof then return nil end
	local prof = s.prof :: Profiles.Profile
	return {
		id = p.UserId, data = prof.data,
		save = function(): boolean prof.dirty = true; return Profiles.save(store, prof) end,
		done = function() s.owned = sets(prof.data); touch(p, s) end,
		state = function(): string return prof.state end,
	}
end
-- (Studio tests) a stand-in's own save in this store ("u<id>", id < 0), loaded and locked like a player's. how = true:
-- let go of it, written (the stand-in left); how = "drop": forget it UNWRITTEN, the lock left behind (a server dying
-- mid-trade). either way the next call loads it again from the store, the way a rejoin does
local testProfs: { [number]: Profiles.Profile } = {}
function Loot.testHandle(id: number, how: any?): any?
	if not RunService:IsStudio() or type(id) ~= "number" or id >= 0 then return nil end
	if how then
		local old = testProfs[id]
		testProfs[id] = nil
		if old and how == "drop" then
			old.state = "dropped"
			store.live[old] = nil
		elseif old then
			Profiles.release(store, old)
		end
		return nil
	end
	local prof = testProfs[id]
	if not prof then
		prof = Profiles.load(store, "u" .. id, function() return true end)
		if not prof then return nil end
		migrate(prof.data)
		testProfs[id] = prof
	end
	local pr = prof :: Profiles.Profile
	return {
		id = id, data = pr.data,
		save = function(): boolean pr.dirty = true; return Profiles.save(store, pr) end,
		done = function() end,
		state = function(): string return pr.state end,
	}
end

-- ------------------------------------------------------------------ the BETA skins
-- (11 Dec 2026, the owner: "keep the old gun skins as skins for realy beta players") each gun's look from before its MIX
-- build (Shared.BetaSkins, SkinSets set_beta) for beta players: a save from before this (data.beta unset, and not made
-- just now: a new save's since is this load's) and any save loaded while PlayConfig.BETA_SKINS_GRANT is on. a save made
-- while it's off is marked no (data.beta = false). a beta save gets pieces added later (wave 2) once their models are in
-- the place and it next loads. NEW to them, like a thing won
local function betaSkins(p: Player, s: State)
	local prof = s.prof
	if not prof then return end
	local d = prof.data
	if d.beta ~= true then
		local new = type(d.since) == "number" and os.time() - d.since < 600
		local yes = PlayConfig.BETA_SKINS_GRANT == true or (d.beta == nil and not new)
		if d.beta ~= yes then d.beta = yes; prof.dirty = true end
		if not yes then return end
	end
	local lib = ReplicatedStorage:FindFirstChild("JankfireSkins")
	local n = 0
	for _, id in BetaSkins.IDS do
		local i = LootTable.pairInfo("skin", id)
		if i and lib and lib:FindFirstChild(id) and not (s.owned.skin and s.owned.skin[i.key]) then give(s, i); n += 1 end
	end
	if n > 0 then touch(p, s, 5) end
end

-- ------------------------------------------------------------------ players
local function added(p: Player)
	if st[p] then return end
	local s: State = { prof = nil, owned = { wrap = {}, hat = {}, skin = {} }, ready = false, rev = 0, saveAt = nil,
		restricted = true, lastOpen = 0, budget = 20, budgetT = os.clock(), devAll = false } -- (restricted until Roblox says otherwise)
	st[p] = s
	publish(p)
	task.spawn(function()
		local ok, pol = pcall(function() return PolicyService:GetPolicyInfoForPlayerAsync(p) end)
		if ok and type(pol) == "table" then s.restricted = pol.ArePaidRandomItemsRestricted == true end
	end)
	local prof = Profiles.load(store, "u" .. p.UserId, function() return p.Parent ~= nil and st[p] == s end)
	if not prof then return end
	if st[p] ~= s then Profiles.release(store, prof); return end
	s.prof = prof
	migrate(prof.data)
	if replaced(prof.data) then prof.dirty = true end -- (the old Seraph Rifle is the Tripo one now: 18 Nov)
	if retired(prof.data) then prof.dirty = true end -- (the Fat Cigar is a Duffel Bag now: 18 Nov)
	s.owned = sets(prof.data)
	everyWraps(s) -- (a shop bundle's wraps on every gun, new guns too: 18 Nov)
	s.ready = true
	prof.onLost.Event:Connect(function()
		if p.Parent then p:Kick("your JANKFIRE save was opened in another server. rejoin to carry on") end
	end)
	s.rev += 1
	publish(p)
	changed:Fire(p)
	applyOld(p, s)
	betaSkins(p, s) -- (the BETA set: 11 Dec)
	loadedE:Fire(p) -- (Trading: a trade this save missed is finished now)
end

function Loot.init()
	for _, p in Players:GetPlayers() do task.spawn(added, p) end
	Players.PlayerAdded:Connect(added)
	Players.PlayerRemoving:Connect(function(p)
		local s = st[p]
		st[p] = nil
		oldPicks[p] = nil
		if s and s.prof then Profiles.release(store, s.prof) end
	end)
	-- an open is saved a few seconds after it lands (a burst of opens is one write)
	local acc = 0
	RunService.Heartbeat:Connect(function(dt)
		acc += dt
		if acc < 1 then return end
		acc = 0
		local t = os.clock()
		for p, s in st do
			if s.saveAt and t >= s.saveAt and s.prof and s.prof.state == "cloud" then
				s.saveAt = nil
				task.spawn(Profiles.save, store, s.prof)
			end
		end
	end)
end

return Loot
