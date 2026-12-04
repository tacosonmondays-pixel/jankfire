--!strict
-- WINGS OF FREEDOM (4 Dec 2026, the owner: "If you win a match only using a katana and maybe chicken launcher, you get
-- an AoT reference title, because ODM gear plus the explosive rockets"): a hidden title (CardStyles "wings", rarity
-- "secret": not in the card's picker until you have it). A nod through a generic phrase only: never the show's name,
-- its people or its emblem, and no text in any picture.
-- EARNED by winning a match (any standard mode, ranked too; not a private party match) where, that match:
--   * every bit of damage you did to anyone else and every kill came from ALLOWED: the katana (any skin; its slash
--     wave and its perfect parry's sent-back bullets too), the Chicken Rocket, or the grapple itself (its drop kick and
--     yank: the gear). anything else (another gun, a grenade, an item) spoils it for the match;
--   * at least one kill;
--   * your rope went on at least HOOKS times (a hook on a wall or a person: the server's own rope, Main.server's
--     "Rope_<UserId>" beam).
-- the server's own count (Fight.onHurt / onKill by weapon, the rope beams), checked at Matches.onEnd for the winning
-- team. granted like the other found titles (Loot.grant "egg:title:wings", one receipt each, so once ever): a big
-- line WINGS OF FREEDOM and the small NEW TITLE · line (Hud).
-- Studio tests: ServerStorage.WingsTest (BindableFunction): "state" (p) -> the tally; "hit" (p, wid, dmg) and
-- "kill" (p, wid) add to it as a real hit or kill would
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")

local Fight = require(script.Parent:WaitForChild("Fight")) :: any
local Matches = require(script.Parent:WaitForChild("Matches")) :: any
local Loot = require(script.Parent:WaitForChild("Loot")) :: any
local CalloutR = ReplicatedStorage:WaitForChild("JankfireRemotes"):WaitForChild("Callout") :: RemoteEvent

local ID, NAME = "wings", "WINGS OF FREEDOM"
local ALLOWED = { katana = true, parry = true, chicken = true, grapple = true }
local HOOKS = 5

type Tally = { key: string, dmg: number, kills: number, hooks: number, bad: string? }
local tally: { [Player]: Tally } = {}

-- this player's tally for the match they're in now (a new match starts a new one); nil out of a match
local function rec(p: Player): Tally?
	local mo = Matches.matchOf(p)
	if not mo then return nil end
	local r = tally[p]
	if not r or r.key ~= mo.key then
		r = { key = mo.key, dmg = 0, kills = 0, hooks = 0 }
		tally[p] = r
	end
	return r
end
local function playerOf(f: any): Player?
	return if f and f.kind == "player" and typeof(f.ref) == "Instance" and (f.ref :: Instance):IsA("Player") then f.ref :: Player else nil
end
local function hit(p: Player, wid: string, dmg: number)
	local r = rec(p)
	if not r or dmg <= 0 then return end
	if ALLOWED[wid] then r.dmg += dmg elseif not r.bad then r.bad = wid end
end
local function kill(p: Player, wid: string)
	local r = rec(p)
	if not r then return end
	if ALLOWED[wid] then r.kills += 1 elseif not r.bad then r.bad = wid end
end

Fight.onHurt(function(t: any, done: number, by: any, wid: string)
	if not by or by == t then return end -- (your own rocket jumps don't count either way)
	local p = playerOf(by)
	if p then hit(p, tostring(wid), done) end
end)
Fight.onKill(function(info: any)
	local k = info.k
	if not k or k == info.v then return end
	local p = playerOf(k)
	if p then kill(p, tostring(info.w)) end
end)
-- the rope: Main.server's tieRope makes "Rope_<UserId>" (a Beam) in Terrain for every hook that holds
workspace.Terrain.ChildAdded:Connect(function(c: Instance)
	if not c:IsA("Beam") then return end
	local uid = tonumber(string.match(c.Name, "^Rope_(%d+)$"))
	local p = uid and Players:GetPlayerByUserId(uid)
	local r = p and rec(p)
	if r then r.hooks += 1 end
end)

-- the lines: once you're back from the match (the victory scene hides the HUD: Studio, 4 Dec), at most 25 s on
local function announce(p: Player)
	local t0 = os.clock()
	while p.Parent and p:GetAttribute("Zone") == "match" and os.clock() - t0 < 25 do task.wait(0.5) end
	task.wait(1.2)
	if not p.Parent then return end
	CalloutR:FireClient(p, NAME, 3.2) -- (the big line: real news)
	task.delay(0.6, function() if p.Parent then CalloutR:FireClient(p, "NEW TITLE · " .. NAME, 2.6) end end)
end
local function grant(p: Player)
	if not Loot.ready(p) or Loot.owns(p, "title", ID) then return end
	local ok, res = pcall(Loot.grant, p, "egg:title:" .. ID, "wings:" .. tostring(p.UserId))
	if not ok then warn("[jankfire] wings title: " .. tostring(res)); return end
	if res == true and Loot.owns(p, "title", ID) then
		print(("[jankfire] %s earned %s"):format(p.Name, NAME))
		announce(p)
	end
end
-- did p earn it this match? (and why not: for the test hook and the log)
local function why(p: Player, key: string): string?
	local r = tally[p]
	if not r or r.key ~= key then return "no tally" end
	if r.bad then return "used " .. r.bad end
	if r.kills < 1 then return "no kill" end
	if r.hooks < HOOKS then return ("%d hooks"):format(r.hooks) end
	return nil
end
Matches.onEnd(function(m: any, winner: number?)
	if m.private then return end
	local teams = m.teams or {}
	for t, list in teams do
		for _, p in list do
			if t == winner and p.Parent then
				local no = why(p, m.key)
				if no == nil then task.spawn(grant, p)
				elseif RunService:IsStudio() then print(("[jankfire] wings title for %s: no (%s)"):format(p.Name, no)) end
			end
			tally[p] = nil
		end
	end
end)
Players.PlayerRemoving:Connect(function(p: Player) tally[p] = nil end)

if RunService:IsStudio() then
	local old = ServerStorage:FindFirstChild("WingsTest")
	if old then old:Destroy() end
	local fn = Instance.new("BindableFunction")
	fn.Name = "WingsTest"
	fn.OnInvoke = function(op: string, p: Player, a: any, b: any): any
		if op == "state" then
			local r = tally[p]
			return if r then { key = r.key, dmg = r.dmg, kills = r.kills, hooks = r.hooks, bad = r.bad, owned = Loot.owns(p, "title", ID) } else { none = true, owned = Loot.owns(p, "title", ID) }
		elseif op == "hit" then hit(p, tostring(a), tonumber(b) or 10); return true
		elseif op == "kill" then kill(p, tostring(a)); return true
		elseif op == "announce" then task.spawn(announce, p); return true -- (the lines alone, for a photo)
		end
		return nil
	end
	fn.Parent = ServerStorage
end
