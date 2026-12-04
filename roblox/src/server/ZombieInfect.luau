--!strict
-- ZOMBIES stage 4 (3 Dec 2026, the owner's list via main; roblox/docs/ZOMBIES.md 4.23): INFECTION, no grapple in a
-- game, and the last few zombies outlined. (the orders at the terminal and the new specials come after)
-- INFECTION: a claw hit adds ZM.INF.claw % (a heavy one, from a zombie of size 1.3 or more: ZM.INF.heavy), up to 100.
-- From ZM.INF.from % it bites: ZombiesClient slows your run by ZM.infSlow; this takes HP straight off over time (not a
-- hit: no flinch, no regen delay; never under ZM.INF.floor HP from it alone) and lowers how far regen heals you (like
-- Fallout's radiation: to max x (1 - ZM.INF.cap x the bite), 30% at 100) and how fast. (3 Dec 2026, Studio: with regen's 25
-- a second only slowed, a full bar came straight back and the bite never showed)
-- A down keeps it; a bleed-out comes back at half (the fresh kit); meds and antibodies (ZombieInfect.cure) take it off.
-- The player's ZmInf (a whole %, nil at 0) is the HUD's meter (ZombieInfect.client). Bots catch it too (no meter).
-- THE LAST FEW: with nothing left to spawn and at most ZM.LAST.n alive, each one not hurt for ZM.LAST.quiet s gets a
-- Highlight everyone sees through walls, till it dies or the round ends.
-- NO GRAPPLE: NoGrapple on every player in a game (as HOUSE HUNT: Move.client and Main.server refuse it, FightHud drops
-- its key cap), off when the game stops.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")
local ZM = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("ZM"))

local ZombieInfect = {}

local INF: { [any]: number } = {} -- member -> %
local HIT: { [any]: number } = {} -- mob -> when it was last hurt (or first seen)
local MARK: { [any]: Highlight } = {} -- mob -> its outline
local Fight: any = nil

local function now(): number return Workspace:GetServerTimeNow() end

local function publish(m: any)
	local p = m.p
	if not p or not p.Parent then return end
	local v = INF[m] or 0
	local want = if v > 0 then math.floor(v + 0.5) else nil
	if p:GetAttribute("ZmInf") ~= want then p:SetAttribute("ZmInf", want) end
end

function ZombieInfect.get(m: any): number return INF[m] or 0 end
function ZombieInfect.add(m: any, pct: number)
	if not m then return end
	INF[m] = math.clamp((INF[m] or 0) + pct, 0, 100)
	publish(m)
end
-- take `pct` off (nil: all of it)
function ZombieInfect.cure(m: any, pct: number?)
	if not m then return end
	INF[m] = if pct then math.max(0, (INF[m] or 0) - pct) else 0
	publish(m)
end

local function unmark(z: any)
	local h = MARK[z]
	if h then h:Destroy(); MARK[z] = nil end
end
local function unmarkAll(g: any)
	for z in MARK do if not table.find(g.mobs, z) then unmark(z) end end
end

function ZombieInfect.install(zombies: any)
	local ext = zombies.ext
	Fight = zombies.X.fight()
	local function chain(name: string, fn: (...any) -> any)
		local prev = ext[name]
		ext[name] = function(...)
			local r = if prev then prev(...) else nil
			local mine = fn(r, ...)
			if mine ~= nil then return mine end
			return r
		end
	end

	chain("start", function(_r: any, g: any)
		for _, m in g.members do
			INF[m] = nil
			if m.p then m.p:SetAttribute("ZmInf", nil); m.p:SetAttribute("NoGrapple", true) end
		end
		return nil
	end)
	chain("stop", function(_r: any, g: any)
		for _, m in g.members do
			INF[m] = nil
			local p = m.p
			if p and p.Parent then p:SetAttribute("ZmInf", nil); p:SetAttribute("NoGrapple", nil) end
		end
		for z in MARK do unmark(z) end
		table.clear(HIT)
		return nil
	end)

	-- one out of the game while it runs (the helicopter): their infection and the game's switches go
	chain("released", function(_r: any, _g: any, m: any)
		INF[m] = nil
		local p = m.p
		if p and p.Parent then p:SetAttribute("ZmInf", nil); p:SetAttribute("NoGrapple", nil) end
		return nil
	end)
	-- a claw hit: infection
	chain("clawHit", function(_r: any, _g: any, t: any, z: any)
		if not t or not t.f or not t.f.alive then return nil end
		local ty = z and z.m and z.m:GetAttribute("ZmType") -- (3 Dec 2026: the Charger's claws count as heavy: ZM.TYPES infHeavy)
		local heavy = (z and z.k or 1) >= 1.3 or (type(ty) == "string" and ZM.TYPES[ty] ~= nil and ZM.TYPES[ty].infHeavy == true)
		ZombieInfect.add(t, if heavy then ZM.INF.heavy else ZM.INF.claw)
		return nil
	end)
	-- a bleed-out comes back at half
	chain("fresh", function(_r: any, _g: any, m: any)
		if INF[m] then INF[m] = INF[m] / 2; publish(m) end
		return nil
	end)
	-- regen goes with it: no higher than the ceiling, and slower
	chain("regenMul", function(r: any, _g: any, m: any)
		local k = ZM.infK(INF[m] or 0)
		if k <= 0 then return nil end
		local f = m.f
		if f and f.hp >= (f.maxHp or 100) * (1 - ZM.INF.cap * k) then return 0 end
		return (if type(r) == "number" then r else 1) * (1 - k)
	end)
	-- the last few: when it was last hurt
	chain("hitZombie", function(_r: any, _g: any, z: any)
		HIT[z] = now()
		if MARK[z] then unmark(z) end -- (found: the outline goes, it comes back if they lose it again)
		return nil
	end)
	chain("killed", function(_r: any, _g: any, z: any)
		unmark(z); HIT[z] = nil
		return nil
	end)
	chain("round", function(_r: any, g: any)
		for z in MARK do unmark(z) end
		local _ = g
		return nil
	end)

	chain("tick", function(_r: any, g: any, dt: number)
		-- infection over time
		for _, m in g.members do
			local pct = INF[m]
			if not pct or pct <= 0 or not m.f or not m.f.alive then continue end
			local k = ZM.infK(pct)
			if k <= 0 then continue end
			local f = m.f
			local floor = ZM.INF.floor
			if f.hp > floor then
				f.hp = math.max(floor, f.hp - (ZM.INF.dot0 + (ZM.INF.dot1 - ZM.INF.dot0) * k) * dt)
				Fight.syncHp(f)
			end
		end
		-- the last few
		local n = now()
		local alive = #g.mobs
		if g.st == "live" and (g.toSpawn or 0) <= 0 and alive > 0 and alive <= ZM.LAST.n then
			for _, z in g.mobs do
				if not HIT[z] then HIT[z] = n end
				if not MARK[z] and n - HIT[z] >= ZM.LAST.quiet and z.m and z.m.Parent then
					local h = Instance.new("Highlight")
					h.Name = "ZmLast"
					h.DepthMode = Enum.HighlightDepthMode.AlwaysOnTop
					h.FillTransparency = 0.82
					h.FillColor = ZM.LAST.color
					h.OutlineColor = ZM.LAST.color
					h.OutlineTransparency = 0
					h.Adornee = z.m
					h.Parent = z.m
					MARK[z] = h
				end
			end
		elseif next(MARK) then
			unmarkAll(g)
		end
		return nil
	end)

	-- Studio test ops (JankZombies): "inf" <player name> <% to add, or "cure"> -> the %; "infs" -> every member's %
	chain("test", function(_r: any, op: string, a: any, b: any)
		local g = zombies.game and zombies.game() or nil
		if op == "inf" and g then
			for _, m in g.members do
				if m.name == a or (m.p and m.p.Name == a) then
					if b == "cure" then ZombieInfect.cure(m) else ZombieInfect.add(m, tonumber(b) or 0) end
					return INF[m] or 0
				end
			end
			return "no member " .. tostring(a)
		elseif op == "infs" and g then
			local out = {}
			for _, m in g.members do table.insert(out, string.format("%s %.0f%% hp %.0f", m.name, INF[m] or 0, m.f and m.f.hp or -1)) end
			local marks = 0
			for _ in MARK do marks += 1 end
			table.insert(out, "marked " .. marks .. " of " .. #g.mobs)
			return out
		end
		return nil
	end)
end

return ZombieInfect
