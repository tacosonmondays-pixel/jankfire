--!strict
-- ZOMBIES: ORDERS at the lobby terminal (3 Dec 2026, the owner: "At the console pc you can order meds and other resources
-- for the following round?! Flashlights antibodies etc!!"; numbers in ZM.ORDERS, roblox/docs/ZOMBIES.md 4.24).
-- The terminal (ZmTerminal's Desk) gets a prompt, ORDER / SUPPLIES (hold Q), in a round or between rounds: the client's
-- panel (ZombieOrders.client) sends {k = "order", items = {meds = n, ...}}; it's paid in credits now and arrives in a
-- crate with your name beside the terminal when the next round starts (ZM.ORDER_SPOTS, map-local). Hold Q on your
-- crate: MEDS and ANTIBODIES go into your SUPPLY (at most ZM.SUPPLY.carry of each), AMMO fills every gun, FLASHLIGHT+
-- makes your flashlight wider and brighter for ZM.ORDERS.light.rounds rounds (ZmLightPlus, ZombieLight.client).
-- SUPPLY: {k = "supply"} (E in a game: the grapple's key, off here; pad R1; the phone's button) uses ANTIBODIES when
-- infection is at ZM.SUPPLY.antiAt % or more, else MEDS when you're hurt or infected (a full heal, ZM.INF.meds % off),
-- else ANTIBODIES on any infection. Bots: at a round's start one at ZM.SUPPLY.antiAt % with the credits buys antibodies
-- outright. Published: ZmOrder ("meds:1,anti:1", the order waiting), ZmMeds / ZmAnti (carried), ZmLightPlus (rounds).
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")
local ZM = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("ZM"))
local W = require(ReplicatedStorage.Jankfire:WaitForChild("Weapons")).list
local ZombieInfect = require(script.Parent:WaitForChild("ZombieInfect"))

local ZombieOrders = {}

type Pack = { [string]: number }
local PEND: { [any]: Pack } = {} -- member -> the order waiting for the next round
local SUP: { [any]: Pack } = {} -- member -> { meds, anti } carried
local LIGHT: { [any]: number } = {} -- member -> FLASHLIGHT+ rounds left
local CRATE: { [any]: { model: Model, pack: Pack } } = {} -- member -> its crate, till it's taken
local USED: { [any]: number } = {} -- member -> when a supply was last used
local Z: any, X: any = nil, nil

local function now(): number return Workspace:GetServerTimeNow() end
local function packText(p: Pack?): string?
	if not p then return nil end
	local t = {}
	for _, k in ZM.ORDER_LIST do if (p[k] or 0) > 0 then table.insert(t, k .. ":" .. p[k]) end end
	return if #t > 0 then table.concat(t, ",") else nil
end
local function publish(m: any)
	local p = m.p
	if not p or not p.Parent then return end
	local s = SUP[m] or {}
	p:SetAttribute("ZmOrder", packText(PEND[m]))
	p:SetAttribute("ZmMeds", if (s.meds or 0) > 0 then s.meds else nil)
	p:SetAttribute("ZmAnti", if (s.anti or 0) > 0 then s.anti else nil)
	p:SetAttribute("ZmLightPlus", if (LIGHT[m] or 0) > 0 then LIGHT[m] else nil)
end
local function memberOf(g: any, p: Player): any
	for _, m in g.members do if m.p == p then return m end end
	return nil
end
local function cost(items: Pack): (number, number)
	local total, n = 0, 0
	for _, k in ZM.ORDER_LIST do
		local c = items[k] or 0
		total += c * ZM.ORDERS[k].price
		n += c
	end
	return total, n
end

-- every gun full (the FULL AMMO drop's, for one)
local function fillAmmo(m: any)
	for _, wid in m.guns do
		local total, wr = X.maxTotal(m, wid), W[wid]
		if total and wr and wr.mag then
			m.res[wid] = math.max(0, total - wr.mag)
			local a = m.f.ammo and m.f.ammo[wid]
			if a then a.res = m.res[wid] end
		end
	end
	X.pushRes(m)
end

local function take(g: any, m: any)
	local c = CRATE[m]
	if not c then return end
	CRATE[m] = nil
	local pack = c.pack
	c.model:Destroy()
	local s = SUP[m] or {}
	SUP[m] = s
	for _, k in { "meds", "anti" } do
		if (pack[k] or 0) > 0 then s[k] = math.min(ZM.SUPPLY.carry, (s[k] or 0) + pack[k]) end
	end
	if (pack.ammo or 0) > 0 then fillAmmo(m) end
	if (pack.light or 0) > 0 then LIGHT[m] = ZM.ORDERS.light.rounds end
	publish(m)
	X.say(m, { k = "orderTaken", what = packText(pack) })
	local _ = g
end

local function crateAt(g: any, m: any, i: number, pack: Pack)
	local spot = ZM.ORDER_SPOTS[((i - 1) % #ZM.ORDER_SPOTS) + 1]
	local piv = g.model:GetPivot()
	local at = piv * CFrame.new(spot)
	-- on the floor: a ray down from a stud up
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	local solid = g.model:FindFirstChild("Solid")
	params.FilterDescendantsInstances = { solid or g.model }
	local hit = Workspace:Raycast(at.Position + Vector3.new(0, 3, 0), Vector3.new(0, -8, 0), params)
	local base = if hit then hit.Position.Y else at.Position.Y
	local md = Instance.new("Model")
	md.Name = "ZmOrderCrate"
	local function part(name: string, size: Vector3, off: Vector3, col: Color3): Part
		local p = Instance.new("Part")
		p.Name = name
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, name == "Body", true, false, true
		p.Material = Enum.Material.SmoothPlastic
		p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		p.Size = size
		p.Color = col
		p.CFrame = CFrame.new(at.Position.X, base, at.Position.Z) * (at - at.Position) * CFrame.new(off)
		p.Parent = md
		return p
	end
	local CRATEC, BAND, LIDC = Color3.fromRGB(86, 98, 88), Color3.fromRGB(196, 170, 92), Color3.fromRGB(70, 80, 72)
	local body = part("Body", Vector3.new(3, 2.2, 2.4), Vector3.new(0, 1.1, 0), CRATEC)
	part("Lid", Vector3.new(3.2, 0.3, 2.6), Vector3.new(0, 2.35, 0), LIDC)
	part("Band", Vector3.new(3.06, 0.35, 2.46), Vector3.new(0, 1.3, 0), BAND)
	-- whose: the name over it (a name, no other words)
	local bb = Instance.new("BillboardGui")
	bb.Name = "Who"; bb.Size = UDim2.fromOffset(160, 30); bb.StudsOffset = Vector3.new(0, 2.6, 0); bb.AlwaysOnTop = true
	bb.MaxDistance = 60; bb.LightInfluence = 0
	local tl = Instance.new("TextLabel")
	tl.Size = UDim2.fromScale(1, 1); tl.BackgroundTransparency = 1; tl.Font = Enum.Font.GothamBold; tl.TextScaled = true
	tl.TextColor3 = Color3.fromRGB(240, 242, 245); tl.TextStrokeTransparency = 0.4
	tl.Text = if m.p then m.p.DisplayName else m.name
	tl.Parent = bb
	bb.Adornee = body
	bb.Parent = body
	md.PrimaryPart = body
	md.Parent = g.model
	local pr = X.prompt(body, "Take", "SUPPLIES", 0.3)
	pr.Triggered:Connect(function(pl: Player)
		local gg = Z.game()
		if gg ~= g or pl ~= m.p then return end -- (yours only)
		if not m.f.alive then return end
		take(g, m)
	end)
	CRATE[m] = { model = md, pack = pack }
end

-- the round starts: every order waiting comes in a crate; FLASHLIGHT+ counts down; bots cure themselves
local function deliver(g: any)
	local i = 0
	for _, m in g.members do
		if (LIGHT[m] or 0) > 0 then LIGHT[m] -= 1 end
		local pend = PEND[m]
		if pend then
			PEND[m] = nil
			i += 1
			local old = CRATE[m]
			if old then -- (an old crate not taken yet: the new order goes in it)
				for k, n in pend do old.pack[k] = (old.pack[k] or 0) + n end
			else
				crateAt(g, m, i, pend)
			end
		end
		if m.bot and ZombieInfect.get(m) >= ZM.SUPPLY.antiAt and m.c >= ZM.ORDERS.anti.price then
			X.give(m, -ZM.ORDERS.anti.price, "buy")
			ZombieInfect.cure(m)
		end
		publish(m)
	end
end

local function useSupply(g: any, m: any): string?
	if not m.f.alive or m.down then return nil end
	local n = now()
	if n - (USED[m] or -math.huge) < 1 then return nil end
	local s = SUP[m]
	if not s then return nil end
	local inf = ZombieInfect.get(m)
	local f = m.f
	local hurt = f.hp < (f.maxHp or 100) - 0.5
	local what: string? = nil
	if (s.anti or 0) > 0 and inf >= ZM.SUPPLY.antiAt then what = "anti"
	elseif (s.meds or 0) > 0 and (hurt or inf > 0) then what = "meds"
	elseif (s.anti or 0) > 0 and inf > 0 then what = "anti" end
	if not what then return nil end
	USED[m] = n
	s[what] -= 1
	if what == "anti" then
		ZombieInfect.cure(m)
	else
		f.hp = f.maxHp or 100
		X.fight().syncHp(f)
		ZombieInfect.cure(m, ZM.INF.meds)
	end
	publish(m)
	X.say(m, { k = "supplyUsed", what = what })
	local _ = g
	return what
end

local function order(g: any, m: any, items: any): (boolean, string)
	if g.st ~= "live" and g.st ~= "break" then return false, "not now" end
	if type(items) ~= "table" then return false, "bad order" end
	local want: Pack = {}
	for _, k in ZM.ORDER_LIST do
		local c = math.floor(tonumber(items[k]) or 0)
		local had = (PEND[m] and PEND[m][k]) or 0
		if c < 0 or c + had > ZM.ORDERS[k].max then return false, "too many " .. k end
		if c > 0 then want[k] = c end
	end
	local total, n = cost(want)
	local _, had = cost(PEND[m] or {})
	if n == 0 then return false, "nothing" end
	if n + had > ZM.ORDER_MAX then return false, "too many" end
	if not X.pay(m, total) then return false, "credits" end
	local p = PEND[m] or {}
	for k, c in want do p[k] = (p[k] or 0) + c end
	PEND[m] = p
	publish(m)
	return true, packText(p) or ""
end

function ZombieOrders.install(zombies: any)
	Z = zombies
	X = zombies.X
	local ext = zombies.ext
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
	local function clear(m: any)
		PEND[m] = nil; SUP[m] = nil; LIGHT[m] = nil; USED[m] = nil
		local c = CRATE[m]
		if c then c.model:Destroy(); CRATE[m] = nil end
		local p = m.p
		if p and p.Parent then for _, a in { "ZmOrder", "ZmMeds", "ZmAnti", "ZmLightPlus" } do p:SetAttribute(a, nil) end end
	end
	chain("start", function(_r: any, g: any)
		for _, m in g.members do clear(m) end
		local term = g.model:FindFirstChild("ZmTerminal", true)
		local desk = term and (term:FindFirstChild("Desk") or term:FindFirstChildWhichIsA("BasePart"))
		if desk and desk:IsA("BasePart") then
			local pr = X.prompt(desk, "Order", "SUPPLIES", 0.3)
			pr.Name = "ZmOrderPrompt"
			pr.Triggered:Connect(function(pl: Player)
				local gg = Z.game()
				if gg ~= g then return end
				if gg.st ~= "live" and gg.st ~= "break" then return end
				local m = memberOf(gg, pl)
				if m and m.f.alive then X.say(m, { k = "ordersOpen" }) end
			end)
		end
		return nil
	end)
	chain("stop", function(_r: any, g: any)
		for _, m in g.members do clear(m) end
		return nil
	end)
	chain("released", function(_r: any, _g: any, m: any) clear(m); return nil end) -- (out with the helicopter)
	chain("round", function(_r: any, g: any)
		deliver(g)
		return nil
	end)
	zr.OnServerEvent:Connect(function(p: Player, msg: any)
		if type(msg) ~= "table" or (msg.k ~= "order" and msg.k ~= "supply") then return end
		local g = Z.game()
		if not g then return end
		local m = memberOf(g, p)
		if not m then return end
		if msg.k == "order" then
			local ok, why = order(g, m, msg.items)
			X.say(m, { k = "orderDone", ok = ok, m = why })
		else
			useSupply(g, m)
		end
	end)

	-- Studio test ops (JankZombies): "order" <player name> "meds:1,anti:1" -> ok, why; "deliver" -> crates now;
	-- "take" <player name>; "supply" <player name> -> what was used; "sup" <player name> -> carried + order waiting
	chain("test", function(_r: any, op: string, a: any, b: any)
		local g = Z.game()
		if not g then return nil end
		local function find(): any
			for _, m in g.members do if m.name == a or (m.p and m.p.Name == a) then return m end end
			return nil
		end
		if op == "order" then
			local m = find()
			if not m then return "no member" end
			local items = {}
			for k, n in string.gmatch(tostring(b), "(%a+):(%d+)") do items[k] = tonumber(n) end
			local ok, why = order(g, m, items)
			return tostring(ok) .. " " .. tostring(why)
		elseif op == "deliver" then deliver(g); return true
		elseif op == "take" then local m = find(); if m then take(g, m) end; return m ~= nil
		elseif op == "supply" then local m = find(); return if m then useSupply(g, m) or "nothing" else "no member"
		elseif op == "sup" then
			local m = find()
			if not m then return "no member" end
			local s = SUP[m] or {}
			return string.format("meds %d anti %d light %d order %s crate %s c %d", s.meds or 0, s.anti or 0, LIGHT[m] or 0,
				tostring(packText(PEND[m])), tostring(CRATE[m] ~= nil), m.c)
		end
		return nil
	end)
end

return ZombieOrders
