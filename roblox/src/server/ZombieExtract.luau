--!strict
-- ZOMBIES: extraction and the intro's timing (27 Nov 2026; roblox/docs/ZOMBIES.md section 4). The owner: "cinematic
-- for zombies mode please!!", "In zombies allow a way to extract!! If you extract at higher floors you can leave and
-- gain rewards". Plugs into Zombies.ext like stages 2 and 3 (installed after ZombieBots; each hook chains on).
--   the intro: the round waits for the film (ZombieCine.client): IntroT0 / IntroLen / IntroWin on the arena model, a
--     shambler's body in ReplicatedStorage.JankfireZmCine for the window shot; everyone skipped = round 1 soon after
--   the call (3 Dec 2026, the owner: "after 20 rounds the helicopter shows up for zombies and you can extract or keep
--     going and then keeps coming back every 15 rounds"): at the start of round 20, 35, 50... (ZM.xOffered), no vote;
--     the rounds go on as usual, the doors on the cheapest way to the zone roll up for free. The helicopter is drawn on
--     each client from XT0 (the call's server time) by ZM.heliAt; the HUD counts down to it and to the lift-off
--   the lift-off (ZM.X.hold s after the call): every human in the zone is out: the extraction film (ZmXOut: only
--     theirs) and ZombieRewards, and they leave the game (Zombies.release, home from their stats card). The rest play
--     on and it comes back ZM.X.every rounds later. All the humans out = the game ends; nobody on the pad = it leaves
--     empty. The bots stay with the squad
--   anti-farming: every member's time, time up, time active and damage to zombies (ZombieRewards.track)
-- Test ops (Studio's ServerStorage.JankZombies): "xoffer" (offer now), "xcall" (offer and call now), "xend" (end the
-- hold-out now), "xelig" [false] (the reward checks off/on), "xreal" (grant for real in Studio), "xstate"
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local HttpService = game:GetService("HttpService")

local Shared = ReplicatedStorage:WaitForChild("Jankfire")
local ZM = require(Shared:WaitForChild("ZM"))
local ZR = require(script.Parent:WaitForChild("ZombieRewards"))

local ZombieExtract = {}
local XC = ZM.X
local now = os.clock
local function srv(): number return workspace:GetServerTimeNow() end
local function flat(v: Vector3): Vector3 return Vector3.new(v.X, 0, v.Z) end

function ZombieExtract.install(Z: any)
	local ext, X = Z.ext, Z.X
	local Fight = X.fight()
	local zr = ReplicatedStorage:WaitForChild("JankfireRemotes"):WaitForChild("Zm") :: RemoteEvent

	local function chain(name: string, fn: (...any) -> any)
		local prev = ext[name]
		ext[name] = function(...)
			local r = if prev then prev(...) else nil
			local mine = fn(r, ...)
			if mine ~= nil then return mine end
			return r
		end
	end
	local function humans(g: any): { any }
		local out = {}
		for _, m in g.members do if m.p and m.p.Parent then table.insert(out, m) end end
		return out
	end
	local function attrs(g: any, t: { [string]: any })
		for k, v in t do g.model:SetAttribute(k, v) end
	end
	local function unset(g: any, ...: string)
		for _, k in { ... } do g.model:SetAttribute(k, nil) end
	end
	local function cineFolder(): Folder
		local f = ReplicatedStorage:FindFirstChild("JankfireZmCine")
		if not f then
			f = Instance.new("Folder")
			f.Name = "JankfireZmCine"
			f.Parent = ReplicatedStorage
		end
		return f :: Folder
	end

	-- ------------------------------------------------------------------ the intro
	chain("start", function(_r: any, g: any)
		g.guid = HttpService:GenerateGUID(false)
		g.x = { st = "off", votes = {}, skips = {}, acc = 0 }
		for _, m in g.members do ZR.track(m) end
		local z = XC.zones[g.model.Name]
		if z then g.x.z = z; g.x.pad = ZM.padOf(X.site, z) end
		-- the lobby's first window for the film's second shot, and a shambler's body for it
		local win = nil
		for _, w in g.map.windows do if w.area == g.map.start then win = w.i; break end end
		local f = cineFolder()
		f:ClearAllChildren()
		local tpl = g.templates and g.templates[0]
		if tpl then local c = tpl:Clone(); c.Name = "Zombie"; c.Parent = f end
		g.startT = now()
		-- the extraction film's crew member (27 Nov): a plain R15 in a muted flight suit (no text, no logos); the client
		-- puts a helmet on him and lets him reach out of the door (ZombieCine)
		task.spawn(function()
			local ok, crew = pcall(function()
				local d = Instance.new("HumanoidDescription")
				local suit, glove, skin = Color3.fromRGB(86, 92, 74), Color3.fromRGB(44, 46, 42), Color3.fromRGB(176, 128, 96)
				d.HeadColor = skin
				d.TorsoColor, d.LeftLegColor, d.RightLegColor = suit, suit, suit
				d.LeftArmColor, d.RightArmColor = suit:Lerp(glove, 0.35), suit:Lerp(glove, 0.35)
				return Players:CreateHumanoidModelFromDescription(d, Enum.HumanoidRigType.R15)
			end)
			if not ok or not crew or g.st == "over" then return end
			local m = crew :: Model
			m.Name = "Crew"
			for _, d in m:GetDescendants() do
				if d:IsA("Decal") and d.Name ~= "face" then d:Destroy()
				elseif d:IsA("BasePart") then d.Material = Enum.Material.SmoothPlastic; d.CanCollide = false end
			end
			local hum = m:FindFirstChildOfClass("Humanoid")
			if hum then hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None end
			if f.Parent then m.Parent = f end
		end)
		-- (the film starts LEAD s from now: each client prewarms under black first, ZombieCine; 27 Nov, the owner:
		-- "Things pop in because it renders as the clip plays")
		local LEAD = 1.4
		g.untilT = now() + LEAD + XC.intro + 2.1 -- (+1 s: a client still loading holds its black lead up to 2 s)
		attrs(g, { IntroT0 = srv() + LEAD, IntroLen = XC.intro, IntroWin = win })
		return nil
	end)

	-- ------------------------------------------------------------------ the offer, the call
	local function routeOpen(g: any, area: string): { number }
		-- the cheapest way from the open areas to the zone's: open doors cost nothing, shut ones their price
		local dist: { [string]: number }, via: { [string]: { i: number, from: string } }, done: { [string]: boolean } = {}, {}, {}
		for a in g.areas do dist[a] = 0 end
		while true do
			local best, bd = nil, math.huge
			for a, d in dist do if not done[a] and d < bd then best, bd = a, d end end
			if not best then break end
			done[best] = true
			if best == area then break end
			for i, d in g.map.doors do
				local other = if d.a == best then d.b elseif d.b == best then d.a else nil
				if other and not done[other] then
					local c = bd + (if g.open[i] then 0 else d.price)
					if c < (dist[other] or math.huge) then dist[other] = c; via[other] = { i = i, from = best } end
				end
			end
		end
		local opened = {}
		local a = area
		while via[a] do
			local v = via[a]
			if not g.open[v.i] then X.openDoor(g, v.i, nil); table.insert(opened, v.i) end
			a = v.from
		end
		return opened
	end
	local function callIt(g: any, by: string?)
		local x = g.x
		x.st = "hold"
		x.t0, x.s0 = now(), srv()
		local opened = routeOpen(g, x.z.area)
		attrs(g, { XSt = "hold", XT0 = x.s0, XN = g.n })
		X.sayAll({ k = "xcall", n = g.n, by = by, opened = #opened })
	end
	chain("round", function(_r: any, g: any)
		local x = g.x
		-- (the hook runs before g.n moves on: the round starting is g.n + 1)
		local nn = g.n + 1
		if x and x.st == "off" and x.z and ZM.xOffered(nn) then callIt(g, nil) end -- (its round: on its way)
		-- the round titles (ZM.XR.titles.reach): everyone in it who passes the anti-farm checks
		for _, t in ZM.XR.titles.reach do
			if nn ~= t.at then continue end
			for _, m in humans(g) do
				local ok = ZR.eligible(g, m)
				if ok and ZR.title(m, t.id) then X.say(m, { k = "ztitle", id = t.id, name = t.name }) end
			end
		end
		return nil
	end)

	-- ------------------------------------------------------------------ the anti-farming numbers
	chain("hitZombie", function(r: any, g: any, z: any, amt: number, a: any, wid: string)
		local d = if type(r) == "number" then r else amt
		local x = ZR.track(a)
		local real = math.min(d, math.max(0, z.f.hp))
		x.dmg += real
		x.hitT = now()
		x.wdmg[wid] = (x.wdmg[wid] or 0) + real
		return nil
	end)
	local function sample(g: any)
		if g.st == "pre" or g.st == "over" then return end
		for _, m in g.members do
			local x = ZR.track(m)
			x.t += 1
			local up = m.f.alive and not m.down and not m.dead
			if up then x.up += 1 end
			local r = Fight.root(m.f)
			local moved = false
			if r and x.last then moved = (r.Position - x.last).Magnitude > 1.5 end
			if r then x.last = r.Position end
			if up and (moved or now() - x.hitT < 4) then x.act += 1 end
		end
	end

	-- ------------------------------------------------------------------ the end of the hold-out
	local function inZone(g: any, m: any): boolean
		local x = g.x
		if not m.f.alive or m.down or m.dead then return false end
		local r = Fight.root(m.f)
		if not r then return false end
		local feet = X.feetOf(r)
		local P = (x.pad :: CFrame).Position
		return flat(feet - P).Magnitude <= x.z.r and math.abs(feet.Y - P.Y) < 6
	end
	local function rowsOf(g: any): { any }
		local rows = {}
		for _, m in g.members do table.insert(rows, { m.name, m.kills, m.heads, m.downs, m.revives, m.earned }) end
		table.sort(rows, function(a, b) return a[2] > b[2] end)
		return rows
	end
	local function resolve(g: any)
		local x = g.x
		local out, left = {}, 0
		for _, m in g.members do
			if not m.p then continue end -- (the bots stay with the squad)
			if inZone(g, m) then table.insert(out, m) else left += 1 end
		end
		if #out == 0 then
			-- nobody on the pad: it lifts off empty, and comes back ZM.X.every rounds on
			x.st = "off"
			unset(g, "XSt", "XLift")
			X.sayAll({ k = "xgone", n = g.n })
			return
		end
		x.st = "out"
		local names = {}
		for _, m in out do
			m.extracted = true
			m.iframe = math.huge
			table.insert(names, m.name)
			if m.p then m.p:SetAttribute("ZmXOut", true) end -- (their film: ZombieCine)
		end
		X.saveBest(g)
		local lift = x.s0 + XC.hold + XC.board
		attrs(g, { XSt = "out", XLift = lift })
		X.sayAll({ k = "xout", who = names, n = g.n, left = left })
		X.publish()
		if left == 0 then
			g.st = "over"
			-- (Zombies.stop 12 s after this: the film, then the reveal over the held helicopter shot; 4 Dec 2026: ~30 s of it,
			-- BACK TO LOBBY or the reveal's own close at 28 s ends it sooner)
			g.overT = now() + 28
		end
		-- the bodies go in when the film's first shot ends
		task.delay(XC.board - 0.5, function()
			for _, m in out do
				local mdl = Fight.model(m.f)
				if not mdl or not mdl.Parent then continue end
				local r = Fight.root(m.f)
				if r then r.Anchored = true end
				for _, d in mdl:GetDescendants() do
					if d:IsA("BasePart") then d.Transparency = 1; d.CanCollide = false
					elseif d:IsA("Decal") then d.Transparency = 1 end
				end
			end
		end)
		-- the rewards: the server's own event, once per player (receipt ids)
		x.home = {}
		for _, m in out do
			local ok, res = pcall(ZR.extract, g, m)
			if not ok then warn("[jankfire] zombies rewards: " .. tostring(res)); res = { n = g.n, ok = false, why = "error", rolls = {} } end
			-- the stats card's small numbers (27 Nov, the owner: "boom displays your round and then other small stats")
			res.stats = { kills = m.kills, revives = m.revives, dmg = math.floor(ZR.track(m).dmg + 0.5),
				time = math.floor(now() - (g.startT or now()) + 0.5) }
			X.say(m, { k = "xreward", res = res })
			print(("[jankfire] zombies extraction: %s out at round %d, ok %s (%s), brass %s, xp %s, dry %s, %d play on"):format(
				m.name, g.n, tostring(res.ok), tostring(res.why), tostring(res.brass), tostring(res.xp), tostring(res.dry), left))
		end
		if left > 0 then
			-- the rest play on: the ones out leave the squad now, and go home from their stats card (or 30 s after the film)
			x.leaving = x.leaving or {}
			for _, m in out do
				Z.release(m, false)
				local pl = m.p
				if pl then
					x.leaving[pl] = m
					task.delay(XC.board + XC.outro + 30, function()
						local lv = x.leaving and x.leaving[pl]
						if lv then x.leaving[pl] = nil; Z.release(lv, true) end
					end)
				end
			end
			-- the helicopter's gone for the rest (after the film's own times): the next comes ZM.X.every rounds on
			task.delay(XC.board + XC.outro + 2, function()
				if Z.game() == g and x.st == "out" then x.st = "off"; unset(g, "XSt", "XT0", "XLift") end
			end)
		end
	end

	chain("tick", function(_r: any, g: any, dt: number)
		local x = g.x
		if not x then return nil end
		x.acc += dt
		if x.acc >= 1 then x.acc -= 1; sample(g) end
		if x.st == "hold" then
			if now() >= x.t0 + XC.hold then resolve(g) end
		end
		return nil
	end)
	chain("over", function(_r: any, g: any)
		local x = g.x
		if x and x.st ~= "out" then x.st = "lost"; unset(g, "XSt") end
		for _, m in g.members do
			if not m.p then continue end
			local ok, res = pcall(ZR.over, g, m)
			if ok then X.say(m, { k = "xover", res = res }) end
		end
		return nil
	end)
	chain("stop", function(_r: any, _g: any)
		local f = ReplicatedStorage:FindFirstChild("JankfireZmCine")
		if f then f:ClearAllChildren() end
		return nil
	end)

	-- ------------------------------------------------------------------ what clients say
	zr.OnServerEvent:Connect(function(p: Player, msg: any)
		if type(msg) ~= "table" then return end
		local g = Z.game()
		if not g or not g.x then return end
		local x = g.x
		if msg.k == "xhome" then
			-- back to the lobby from the stats card: one who got out while the rest play on goes home now; when every human
			-- got out, the game ends once they've all asked
			local lv = x.leaving and x.leaving[p]
			if lv then x.leaving[p] = nil; Z.release(lv, true); return end
			if x.st ~= "out" or not x.home then return end
			x.home[p.UserId] = true
			for _, m in humans(g) do
				if m.extracted and not x.home[(m.p :: Player).UserId] then
					-- (4 Dec 2026: the reveal stays up to ~30 s now: whoever's done goes home without waiting for the squad)
					for _, o in humans(g) do if o.p == p then Z.release(o, true); break end end
					return
				end
			end
			Z.stop("home")
			return
		end
		local mine = false
		for _, m in g.members do if m.p == p then mine = true end end
		if not mine then return end
		if msg.k == "xskip" then
			x.skips[p.UserId] = true
			if g.st ~= "pre" then return end
			for _, m in humans(g) do if not x.skips[(m.p :: Player).UserId] then return end end
			-- (27 Nov 2026: the briefing sits between the news and the school (ZombieBrief): everyone skipped the news =
			-- it opens now, not round 1)
			if Z.ext.allSkipped and Z.ext.allSkipped(g) then return end
			g.untilT = math.min(g.untilT, now() + 2.5)
		end
	end)

	-- ------------------------------------------------------------------ Studio test ops
	chain("test", function(r: any, op: string, a: any, _b: any)
		if r ~= nil then return nil end
		local g = Z.game()
		if op == "xelig" then ZR.GATE_OFF = a ~= false; return "reward checks " .. (if ZR.GATE_OFF then "OFF" else "on") end
		if op == "xreal" then ZR.REAL = a ~= false; return "real grants " .. tostring(ZR.REAL) end
		if not g or not g.x then return nil end
		local x = g.x
		if op == "xoffer" or op == "xcall" then
			if not x.z then return "no zone on " .. g.model.Name end
			if x.st == "off" then callIt(g, "test") end -- (the helicopter now, whatever the round)
			return x.st
		elseif op == "xland" then
			-- (a test: the hold-out moved on to the helicopter down on the pad, as at 67 s; xend later plays the film)
			if x.st == "hold" then x.t0 = now() - (XC.land + 1); x.s0 = srv() - (XC.land + 1); attrs(g, { XT0 = x.s0 }) end
			return "landed"
		elseif op == "xend" then
			if x.st == "hold" then x.t0 = now() - XC.hold; x.s0 = srv() - XC.hold; attrs(g, { XT0 = x.s0 }) end
			return x.st
		elseif op == "xstate" then
			local rows = {}
			for _, m in g.members do
				local t = ZR.track(m)
				local ok, why = ZR.eligible(g, m)
				table.insert(rows, string.format("%s t%d up%d act%d dmg%.0f kills%d in%s elig %s %s", m.name, t.t, t.up, t.act, t.dmg,
					m.kills, tostring(x.pad and inZone(g, m)), tostring(ok), tostring(why or "")))
			end
			return { st = x.st, n = g.n, t = if x.t0 then now() - x.t0 else nil, pad = if x.pad then tostring(x.pad.Position) else nil, rows = rows }
		end
		return nil
	end)
end

return ZombieExtract
