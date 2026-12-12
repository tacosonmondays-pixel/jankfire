--!strict
-- weapons batch E: the Shopping Cart Cannon (WEAPONS.md "Shopping Cart Cannon"; traced spec weapons-batchE-spec.md,
-- web server/primaries.js + shared/physics.js stepCart). the cart is the SERVER's: an anchored model it flies, rolls and
-- parks itself (box casts against the map, a 0.6 m step-up, wall bounce, friction, a drop's speed carried on), that runs
-- people over (min(80, 3 x speed) and a shove along it, once a person every 0.7 s) and, parked, is solid cover (in the
-- map, so shots, projectiles and players stop on it). 25 s each, 3 a player, 6 a server.
-- (owner, 12 Dec 2026: "you can't ride the carts and they show grow after being shot that's the gimmick for ground carts
-- if you aim at the air, they shoot mini ones that start slow then speed up and get larger and they have rockets
-- attached and they home in") no riding any more (CartRide.client is gone). a PARKED cart grows: swell.delay s after it
-- stops, up to swell.max x its size over swell.time s, a step at a time, each step only if swell.gap studs stay clear of
-- the map round the bigger box (so it never shuts a doorway or a corridor) and nobody stands where it would grow. a shot
-- aimed more than rocket.pitch degrees up is the other gun: a mini cart on rockets that homes in, flown by WeaponProj
-- (ServerStorage.JankCartRocket) like every other projectile
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Jankfire")
local Weapons = require(Shared:WaitForChild("Weapons"))
local Rules = require(script.Parent:WaitForChild("Rules"))
local Fight = require(script.Parent:WaitForChild("Fight"))
local Remotes = ReplicatedStorage:WaitForChild("JankfireRemotes")
local FxR = Remotes:WaitForChild("Fx") :: RemoteEvent
local CartR = Remotes:FindFirstChild("Cart") :: RemoteEvent?
if not CartR then
	local r = Instance.new("RemoteEvent")
	r.Name = "Cart"
	r.Parent = Remotes
	CartR = r
end

local S = Weapons.S
local now = os.clock
type Fighter = Rules.Fighter

local CART = {
	L = 0.95 * S, W = 0.6 * S, H = 1.0 * S, grav = 26 * S, fric = 6 * S, wallBounce = 0.35, restSp = 0.5 * S, restT = 0.25,
	dropBoost = 0.35, dropMin = 6 * S, step = 0.6 * S, life = 25, perPlayer = 3, perServer = 6,
	-- (26 Nov 2026, flying players) pad 0.12 -> 0.35 m: a cart grazing someone in the air still runs them over
	minSp = 4 * S, maxDmg = 80, dmgPerSp = 3, kbPerSp = 1.3, kbUp = 7 * S, pad = 0.35 * S, hitCd = 0.7, slow = 0.75,
	ownerSafe = 0.4, ownerSafeFly = 0.8,
}
local SWELL = (Weapons.list.cart :: any).swell or { delay = 1.5, time = 12, max = 1.7, gap = 3.5 }

type Cart = {
	id: number, owner: Fighter, p: Vector3, v: Vector3, yaw: number, state: string, t0: number, rest: number,
	hitT: { [Fighter]: number }, model: Model, box: BasePart, ground: boolean,
	k: number, restAt: number?, swT: number, -- (12 Dec 2026: its size now, x the cart's; when it parked; the next growth check)
}
local carts: { Cart } = {}
local nextId = 0

-- ------------------------------------------------------------------ the model: the kit's (w_pj_cart, metres) or a stand-in
local function folder(): Instance
	local map = workspace:FindFirstChild("Map") or workspace
	local f = map:FindFirstChild("JankfireCarts")
	if not f then
		f = Instance.new("Folder")
		f.Name = "JankfireCarts"
		f.Parent = map
	end
	return f :: Instance
end
local function build(id: number): (Model, BasePart)
	local m = Instance.new("Model")
	m.Name = "Cart" .. id
	-- the solid box (what stops shots and people when it's parked): the cart's own size, its bottom at the origin
	local box = Instance.new("Part")
	box.Name = "Box"
	box.Size = Vector3.new(CART.W, CART.H, CART.L)
	box.Transparency = 1
	box.Anchored = true; box.CanCollide = false; box.CanQuery = false; box.CanTouch = false; box.CastShadow = false
	box.Parent = m
	m.PrimaryPart = box
	local lib = ReplicatedStorage:FindFirstChild("JankfireWeapons")
	local t = lib and lib:FindFirstChild("w_pj_cart")
	if t and t:IsA("Model") then
		local k = t:Clone()
		k:ScaleTo(k:GetScale() * S)
		for _, d in k:GetDescendants() do
			if d:IsA("BasePart") then d.Anchored = false; d.CanCollide = false; d.CanQuery = false; d.CanTouch = false; d.Massless = true end
		end
		-- (the kit's origin is the floor under the middle: lift it so it sits on the box's bottom)
		k:PivotTo(box.CFrame * CFrame.new(0, -CART.H / 2, 0))
		for _, d in k:GetDescendants() do
			if d:IsA("BasePart") then
				local w = Instance.new("WeldConstraint"); w.Part0 = box; w.Part1 = d; w.Parent = d
			end
		end
		k.Parent = m
	else
		-- a stand-in basket on wheels
		local function bit(size: Vector3, off: Vector3, color: Color3)
			local p = Instance.new("Part")
			p.Size = size; p.Color = color; p.Material = Enum.Material.Metal
			p.Anchored = false; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.Massless = true
			p.CFrame = box.CFrame * CFrame.new(off)
			local w = Instance.new("WeldConstraint"); w.Part0 = box; w.Part1 = p; w.Parent = p
			p.Parent = m
		end
		local grey, accent = Color3.fromRGB(150, 155, 162), Color3.fromRGB(155, 92, 255)
		bit(Vector3.new(CART.W, 0.08 * S, CART.L), Vector3.new(0, -0.1 * S, 0), grey)
		bit(Vector3.new(0.04 * S, 0.5 * S, CART.L), Vector3.new(-CART.W / 2, 0.15 * S, 0), grey)
		bit(Vector3.new(0.04 * S, 0.5 * S, CART.L), Vector3.new(CART.W / 2, 0.15 * S, 0), grey)
		bit(Vector3.new(CART.W, 0.5 * S, 0.04 * S), Vector3.new(0, 0.15 * S, -CART.L / 2), grey)
		bit(Vector3.new(CART.W, 0.5 * S, 0.04 * S), Vector3.new(0, 0.15 * S, CART.L / 2), grey)
		bit(Vector3.new(CART.W, 0.05 * S, 0.05 * S), Vector3.new(0, 0.45 * S, CART.L / 2 + 0.08 * S), accent)
		for _, x in { -1, 1 } do for _, z in { -1, 1 } do
			bit(Vector3.new(0.05 * S, 0.12 * S, 0.12 * S), Vector3.new(x * CART.W * 0.4, -0.44 * S, z * CART.L * 0.4), Color3.fromRGB(30, 32, 36))
		end end
	end
	m:SetAttribute("CartId", id)
	m.Parent = folder()
	return m, box
end

-- ------------------------------------------------------------------ moving it
-- (3 Dec 2026, the owner: projectiles "go through the floor rather than glide off it") what a cart meets is
-- Shared.Solid's: every game's map (the ZOMBIES and HOUSE HUNT copies too, which workspace.Map alone missed) and what
-- players collide with
local Solid = require(Shared:WaitForChild("Solid"))
local function cast(cf: CFrame, size: Vector3, dir: Vector3): RaycastResult?
	if dir.Magnitude < 1e-5 then return nil end
	return workspace:Blockcast(cf, size, dir, Solid.params())
end
local function boxCF(c: Cart, p: Vector3?): CFrame return CFrame.new((p or c.p) + Vector3.new(0, CART.H * c.k / 2, 0)) * CFrame.Angles(0, c.yaw, 0) end
local SIZE0 = Vector3.new(CART.W, CART.H, CART.L) * 0.94 -- (a hair inside the box: a cast from touching a wall still moves)
local SIZE = SIZE0 -- (a cart's own: sizeOf, grown)
local function sizeOf(c: Cart): Vector3 return SIZE0 * c.k end
local function solid(c: Cart, on: boolean)
	c.box.CanCollide = on
	c.box.CanQuery = on
end
local function place(c: Cart)
	c.box.CFrame = boxCF(c)
	c.model:SetAttribute("CartState", c.state)
	c.model:SetAttribute("CartV", c.v)
end
local function remove(c: Cart, why: string)
	local i = table.find(carts, c)
	if i then table.remove(carts, i) end
	FxR:FireAllClients({ k = "cartx", id = c.id, p = c.p, why = why })
	c.model:Destroy()
end

local function stepFree(c: Cart, dt: number)
	c.v -= Vector3.new(0, CART.grav * dt, 0)
	local move = c.v * dt
	-- across: a wall bounces it back; a step up to 0.6 m it climbs
	local h = Vector3.new(move.X, 0, move.Z)
	if h.Magnitude > 1e-5 then
		local hit = cast(boxCF(c), sizeOf(c), h)
		if hit then
			-- a step up to 0.6 m, only off the floor (in the air it would climb any wall a step a frame), then down onto it
			local up = Vector3.new(0, CART.step, 0)
			if c.ground and not cast(boxCF(c), sizeOf(c), up) and not cast(boxCF(c, c.p + up), sizeOf(c), h) then
				c.p += up + h
				local land = cast(boxCF(c), sizeOf(c), -up)
				if land then c.p -= Vector3.new(0, math.max(0, land.Distance - 0.02), 0) end
			else
				c.p += h.Unit * math.max(0, hit.Distance - 0.02)
				local n = Vector3.new(hit.Normal.X, 0, hit.Normal.Z)
				if n.Magnitude > 1e-3 then
					n = n.Unit
					local vh = Vector3.new(c.v.X, 0, c.v.Z)
					local vn = vh:Dot(n)
					if vn < 0 then vh -= n * vn * (1 + CART.wallBounce) end
					c.v = Vector3.new(vh.X, c.v.Y, vh.Z)
				end
			end
		else
			c.p += h
		end
	end
	-- down / up
	c.ground = false
	local vy = Vector3.new(0, move.Y, 0)
	local hit = cast(boxCF(c), sizeOf(c), vy)
	if hit then
		c.p += vy.Unit * math.max(0, hit.Distance - 0.02)
		if move.Y < 0 then
			c.ground = true
			local fall = -c.v.Y
			if fall > CART.dropMin then -- (a drop's speed carried on along its roll)
				local hv = Vector3.new(c.v.X, 0, c.v.Z)
				local dir = if hv.Magnitude > 0.1 then hv.Unit else Vector3.new(-math.sin(c.yaw), 0, -math.cos(c.yaw))
				c.v += dir * fall * CART.dropBoost
			end
		end
		c.v = Vector3.new(c.v.X, 0, c.v.Z)
	else
		c.p += vy
	end
	-- (3 Dec 2026) sunk into a floor (a box cast can't see what it starts inside: a seam, a step, a mesh floor's edge):
	-- back up where it rests on it (the cast box's bottom is 0.03 of the height above c.p), rolling on
	if not c.ground and c.v.Y <= 0 then
		local probe = Solid.ray(c.p + Vector3.new(0, CART.H * 0.5, 0), Vector3.new(0, -CART.H * 0.5, 0))
		if probe and probe.Normal.Y > 0.6 then
			c.p = Vector3.new(c.p.X, probe.Position.Y - 0.03 * CART.H * c.k + 0.02, c.p.Z)
			c.ground = true
			c.v = Vector3.new(c.v.X, 0, c.v.Z)
		end
	end
	-- the floor's friction, and it turns to face where it rolls
	local hv = Vector3.new(c.v.X, 0, c.v.Z)
	local sp = hv.Magnitude
	if c.ground then
		local ns = math.max(0, sp - CART.fric * dt)
		hv = if sp > 1e-3 then hv * (ns / sp) else Vector3.zero
		c.v = Vector3.new(hv.X, c.v.Y, hv.Z)
		sp = ns
		if c.state == "fly" then c.state = "roll" end
	end
	if sp > 1 * S then c.yaw = math.atan2(-hv.X, -hv.Z) end
	-- parked: still for a moment on the floor
	if c.ground and sp < CART.restSp then
		c.rest += dt
		if c.rest >= CART.restT then c.state = "rest"; c.v = Vector3.zero end
	else
		c.rest = 0
	end
end

-- who it runs over: the box (its turned footprint) and a body, pad round it
local function plough(c: Cart)
	local sp = Vector3.new(c.v.X, 0.5 * c.v.Y, c.v.Z).Magnitude
	if sp < CART.minSp then return end
	local by = c.owner
	local n = now()
	local cs, sn = math.abs(math.cos(c.yaw)), math.abs(math.sin(c.yaw))
	local hx = (cs * CART.W / 2 + sn * CART.L / 2) * c.k + 0.4 * S + CART.pad
	local hz = (sn * CART.W / 2 + cs * CART.L / 2) * c.k + 0.4 * S + CART.pad
	local hv = Vector3.new(c.v.X, 0, c.v.Z)
	local dir = if hv.Magnitude > 1e-3 then hv.Unit else Vector3.zero
	for _, t in Fight.all do
		if not t.alive then continue end
		if t == c.owner and n - c.t0 < (if c.state == "fly" then CART.ownerSafeFly else CART.ownerSafe) then continue end
		if (c.hitT[t] or -math.huge) > n - CART.hitCd then continue end
		local ft = Fight.feet(t)
		if not ft then continue end
		local d = ft - c.p
		if math.abs(d.X) > hx or math.abs(d.Z) > hz or d.Y < -1.8 * S or d.Y > CART.H * c.k + CART.pad then continue end
		c.hitT[t] = n
		local kb = dir * CART.kbPerSp * sp + Vector3.new(0, CART.kbUp, 0)
		local dmg = math.min(CART.maxDmg, CART.dmgPerSp * sp / S)
		-- (your own cart on you, or one whose shooter has left: only the shove)
		if t == by or not table.find(Fight.all, by) or not Fight.allow(by, t) then Fight.knock(t, kb, "cart")
		else
			Fight.hurt(t, dmg, by, "cart", false, kb, ft + Vector3.new(0, 1 * S, 0))
			-- (26 Nov 2026) run over while hanging on a grapple rope: the rope goes (as WeaponProj's direct hits)
			if t.kind == "player" then
				local rp = t.ref :: Player
				local rope = workspace.Terrain:FindFirstChild("Rope_" .. rp.UserId)
				local gr = Remotes:FindFirstChild("Grapple")
				if rope then rope:Destroy(); if gr and gr:IsA("RemoteEvent") then gr:FireClient(rp, "cut", "shot") end end
			end
		end
		FxR:FireAllClients({ k = "carthit", id = c.id, p = ft + Vector3.new(0, 1 * S, 0) })
		c.v = Vector3.new(c.v.X * CART.slow, c.v.Y, c.v.Z * CART.slow)
	end
end

-- somebody standing in a parked cart's box: it isn't solid till they're out (no one is shut inside it)
local function occupied(c: Cart): boolean
	for _, t in Fight.all do
		local ft = t.alive and Fight.feet(t)
		if ft then
			local d = ft - c.p
			if math.abs(d.X) < CART.L * c.k / 2 + 0.4 * S and math.abs(d.Z) < CART.L * c.k / 2 + 0.4 * S and d.Y > -1.8 * S and d.Y < CART.H * c.k - 0.2 * S then return true end
		end
	end
	return false
end

-- (owner, 12 Dec 2026) a parked cart grows: a step every 0.25 s toward where its time says it should be by now, each only
-- if the bigger box with swell.gap studs round it (its bottom lifted off the floor it stands on) meets nothing of the
-- map (other carts are in the map too: two never grow into one wall) and no one is standing in it. a step that's
-- refused waits; it never shrinks
local function grow(c: Cart, n: number)
	if not c.restAt or n < c.swT then return end
	c.swT = n + 0.25
	local age = n - (c.restAt :: number) - SWELL.delay
	if age <= 0 or c.k >= SWELL.max then return end
	local k = math.min(SWELL.max, 1 + (SWELL.max - 1) * age / SWELL.time)
	if k < c.k + 0.015 then return end
	local g = SWELL.gap
	local size = Vector3.new(CART.W * k + 2 * g, CART.H * k - 0.6, CART.L * k + 2 * g)
	local cf = CFrame.new(c.p + Vector3.new(0, 0.6 + size.Y / 2, 0)) * CFrame.Angles(0, c.yaw, 0)
	local op = OverlapParams.new()
	op.FilterType = Enum.RaycastFilterType.Include
	op.FilterDescendantsInstances = Solid.roots()
	for _, part in workspace:GetPartBoundsInBox(cf, size, op) do
		if part:IsA("BasePart") and part.CanCollide and not part:IsDescendantOf(c.model) then return end
	end
	local was = c.k
	c.k = k
	if occupied(c) then c.k = was; return end
	c.model:ScaleTo(k)
	c.model:SetAttribute("CartK", k)
end

RunService.Heartbeat:Connect(function(dt: number)
	local n = now()
	for i = #carts, 1, -1 do
		local c = carts[i]
		if n - c.t0 > CART.life then remove(c, "gone"); continue end
		if c.p.Y < workspace.FallenPartsDestroyHeight + 20 then remove(c, "gone"); continue end
		if c.state == "rest" then
			-- the floor gone from under it: it rolls again
			if not cast(boxCF(c), sizeOf(c), Vector3.new(0, -0.35 * S, 0)) then c.state = "roll"; c.rest = 0; c.restAt = nil
			else
				c.restAt = c.restAt or n
				local open = not occupied(c)
				solid(c, open)
				if open then grow(c, n) end
			end
		end
		if c.state == "fly" or c.state == "roll" then
			solid(c, false)
			stepFree(c, dt)
			plough(c)
		end
		place(c)
	end
end)

-- ------------------------------------------------------------------ the shot
local function fire(p: Player, eye: Vector3, look: Vector3)
	local f = Fight.byPlayer[p]
	local w = Weapons.list.cart :: any
	if not f or not w or not f.alive or f.held ~= "cart" or not table.find(Rules.loadoutOf(f), "cart") then return end
	local n = now()
	if n < f.staggerUntil then return end
	if not Rules.gate(f, "cart", n, w.cd / 0.9 * 0.75) then return end
	local seye = Fight.eye(f)
	if not seye then return end
	if (eye - seye).Magnitude > 4 * S then eye = seye end
	-- (owner, 12 Dec 2026) aimed up past rocket.pitch degrees: the rocket cart (WeaponProj flies it), nothing on the floor
	local rk = w.rocket
	if rk and look.Y > math.sin(math.rad(rk.pitch)) then
		local b = game:GetService("ServerStorage"):FindFirstChild("JankCartRocket")
		if b and b:IsA("BindableEvent") then b:Fire(p, eye, look) end
		Fight.shot(f, "cart")
		return
	end
	-- your oldest past 3, the server's oldest past 6
	local mine = {}
	for _, c in carts do if c.owner == f then table.insert(mine, c) end end
	while #mine >= CART.perPlayer do remove(table.remove(mine, 1) :: Cart, "gone") end
	while #carts >= CART.perServer do remove(carts[1], "gone") end
	-- 1 m out in front of your eye (short of a wall), 0.75 m lower; inside the map: at your feet
	local out = 1.0 * S
	local wall = Solid.ray(eye, look * 1.3 * S)
	if wall then out = math.max(0, wall.Distance - 0.7 * S) end
	local at = eye + look * out - Vector3.new(0, 0.75 * S, 0) - Vector3.new(0, CART.H / 2, 0)
	local root = Fight.root(f)
	local inherit = if root then root.AssemblyLinearVelocity * 0.3 else Vector3.zero
	inherit = Vector3.new(inherit.X, math.max(0, inherit.Y), inherit.Z)
	nextId += 1
	local id = nextId
	local m, box = build(id)
	local c: Cart = {
		id = id, owner = f, p = at, v = look * w.speed + inherit + Vector3.new(0, w.up, 0), yaw = math.atan2(-look.X, -look.Z),
		state = "fly", t0 = n, rest = 0, hitT = {}, model = m, box = box, ground = false, k = 1, restAt = nil, swT = 0,
	}
	-- (inside the map there, a shot down at the floor: lifted clear, or at your feet. a cast can't see what it starts in)
	local function inside(): boolean
		local op = OverlapParams.new()
		op.FilterType = Enum.RaycastFilterType.Include
		op.FilterDescendantsInstances = Solid.roots()
		for _, part in workspace:GetPartBoundsInBox(boxCF(c), SIZE, op) do
			if part:IsA("BasePart") and part.CanCollide and part ~= c.box then return true end
		end
		return false
	end
	local tries = 0
	while inside() and tries < 6 do tries += 1; c.p += Vector3.new(0, 0.5 * S, 0) end
	if inside() then
		local ft = Fight.feet(f)
		if ft then c.p = ft end
	end
	table.insert(carts, c)
	place(c)
	Fight.shot(f, "cart")
	FxR:FireAllClients({ k = "cart", id = id, by = p.UserId, p = c.p })
end
;(CartR :: RemoteEvent).OnServerEvent:Connect(function(p: Player, op: unknown, a: unknown, b: unknown)
	if op == "fire" then
		if (p:GetAttribute("Zone") == "hub" and p:GetAttribute("DevArms") ~= true) or typeof(a) ~= "Vector3" or typeof(b) ~= "Vector3" then return end
		local lk = b :: Vector3
		if lk.Magnitude < 0.5 or lk.Magnitude > 1.5 then return end
		fire(p, a :: Vector3, lk.Unit)
	end
end)
