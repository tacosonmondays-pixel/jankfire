--!strict
-- ZOMBIES stage 4's specials (3 Dec 2026, the owner: "more bosses like ones that spit throw bombs charge etc"; numbers in
-- ZM.TYPES.spitter / bomber / charger, roblox/docs/ZOMBIES.md 4.25). ZombieSpecial picks them from the special roll and
-- sets their HP, speed, size and colour (ZM.TYPE_ORDER); this gives them their dress, their distance and their attack,
-- every one with a tell you can read and a way out:
--   SPITTER (the lunch lady, a ladle): keeps 18-45 studs off; every 6 s it rears back 0.6 s (its mouth glows) and lobs a
--     glob (60 studs/s, a little arc) at you. A hit: 18 and +6% infection. Where it lands, a puddle for 6 s: 6 HP a second,
--     +2% infection a second, 30% slower (ZmSlowT: ZombiesClient). Step out of it.
--   BOMBER (the chem teacher, a bandolier of flasks): keeps 25-60 off; every 8 s a 1 s wind-up, then a flask on an arc;
--     a red ring marks where it lands 1.2 s before it does. 45 at the middle to 15 at the edge (radius 10), a shove;
--     zombies in it take half. Leave the ring.
--   CHARGER (the linebacker, helmet and pads): 15-60 off with a clear line: 1 s wind-up (red, a lane on the floor), then
--     straight down that lane for up to 1.6 s at 48 studs/s. A hit: 30, +5% infection, knocked flat (the marbles slip),
--     no down. Into a wall: stunned 2 s and it takes 1.5x. Sidestep: the lane is set when the wind-up ends.
-- LOOKS: each wears its own kit pieces (ReplicatedStorage.JankfireZmKit.Specials.<type>: MeshParts with attributes
-- Attach = the R15 part, Off = the piece's CFrame in that part's space at scale 1; ZmKit.importSpecials), welded on at
-- its scale; without the kit, a plain placeholder dress. A piece on a limb that's shot off goes with it.
-- SOUNDS (creature and prop recordings, ZombieSpecial2.client): one wind-up and one attack each, positional, through
-- the ZmSp2 remote: zm_spit_wind / zm_spit (where the glob lands), zm_bomb_wind / zm_bomb, zm_charge_wind / zm_charge.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")
local ZM = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("ZM"))
local Remotes = ReplicatedStorage:WaitForChild("JankfireRemotes")
local ZombieInfect = require(script.Parent:WaitForChild("ZombieInfect"))
local SfxR = Remotes:FindFirstChild("ZmSp2") :: RemoteEvent?
if not SfxR then
	local r = Instance.new("RemoteEvent")
	r.Name = "ZmSp2"
	r.Parent = Remotes
	SfxR = r
end
local function sfx(name: string, at: Vector3) (SfxR :: RemoteEvent):FireAllClients(name, at) end
-- (4 Dec 2026) the Spitter's attack is drawn on every screen (client/ZombieSpecialFx.luau, the owner: "When spitter zombie
-- throws can it have vfx? ... liquid physics so it's not just a green circle?"): "spitwind" (its model, the wind-up's
-- length), "spitthrow" (from, to, secs, arc, the server time it left), "spitland" (where, radius, life, small); and the
-- Bomber's ("Same with the zombie that threw an explosive?"): "bombwind" (its model, the wind-up's length), "bombthrow"
-- (its model, from, to, secs, arc, the time it left), "bombland" (where, radius)
local function fx(kind: string, ...: any) (SfxR :: RemoteEvent):FireAllClients("fx", kind, ...) end
local GROUP = "JFZombies"

local ZombieSpecial2 = {}

type St = { ty: string, t: number, wind: number?, aim: Vector3?, lane: BasePart?, glow: Instance?,
	rush: { dir: Vector3, go: number, untilT: number, hit: { [any]: boolean } }?, stunT: number,
	worn: { { p: BasePart, on: BasePart } } }
local ST: { [any]: St } = {}
local PUD: { { at: Vector3, r: number, untilT: number, part: BasePart?, tickT: number } } = {}
local X: any, Z: any = nil, nil
local function now(): number return Workspace:GetServerTimeNow() end
local function flat(v: Vector3): Vector3 return Vector3.new(v.X, 0, v.Z) end
local MINE = { spitter = true, bomber = true, charger = true }

local function plain(parent: Instance, size: Vector3, cf: CFrame, col: Color3, shape: Enum.PartType?, mat: Enum.Material?): Part
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = false, false, false, false
	p.Massless = true
	p.Size = size
	p.Color = col
	p.Material = mat or Enum.Material.SmoothPlastic
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	if shape then p.Shape = shape end
	p.CFrame = cf
	p.CollisionGroup = GROUP
	p.Parent = parent
	return p
end
local function weld(a: BasePart, b: BasePart)
	local w = Instance.new("WeldConstraint")
	w.Part0, w.Part1 = a, b
	w.Parent = b
end
-- the kit's pieces (JankfireZmKit.Specials.<type>), welded on at the zombie's scale; true if it had them
local function wear(z: any, ty: string, f: Folder, worn: { { p: BasePart, on: BasePart } }): boolean
	local kit = ReplicatedStorage:FindFirstChild("JankfireZmKit")
	local set = kit and kit:FindFirstChild("Specials")
	set = set and set:FindFirstChild(ty)
	if not set then return false end
	local k = z.k or 1
	local n = 0
	for _, src in set:GetChildren() do
		if not src:IsA("BasePart") then continue end
		local on = z.m:FindFirstChild(tostring(src:GetAttribute("Attach") or "")) :: BasePart?
		local off = src:GetAttribute("Off")
		if not on or not on:IsA("BasePart") or typeof(off) ~= "CFrame" then continue end
		local p = src:Clone()
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.Massless = false, false, false, false, true
		p.CastShadow = true
		p.CollisionGroup = GROUP
		p.Size = src.Size * k
		p.CFrame = on.CFrame * (off - off.Position + off.Position * k)
		if src.Name == "sp_skin" then -- (4 Dec 2026: the Spitter's goitre in the body's own skin)
			local hd = z.m:FindFirstChild("Head")
			if hd and hd:IsA("BasePart") then p.Color = hd.Color end
		end
		p.Parent = f
		weld(on, p)
		table.insert(worn, { p = p, on = on })
		n += 1
	end
	return n > 0
end
-- the dress: the kit's pieces, else a plain placeholder (chunky pieces on the rig)
local function dress(z: any, ty: string, worn: { { p: BasePart, on: BasePart } })
	local m = z.m
	local k = z.k or 1
	local head = m:FindFirstChild("Head") :: BasePart?
	local torso = (m:FindFirstChild("UpperTorso") or m:FindFirstChild("Torso")) :: BasePart?
	local hand = (m:FindFirstChild("RightHand") or m:FindFirstChild("Right Arm")) :: BasePart?
	local f = Instance.new("Folder")
	f.Name = "ZmDress"
	f.Parent = m
	if wear(z, ty, f, worn) then return end
	if ty == "spitter" and head and torso then
		local cheek = plain(f, Vector3.new(1.5, 1.0, 1.1) * k, head.CFrame * CFrame.new(0, -0.35 * k, -0.35 * k), Color3.fromHex("9fc46a"), Enum.PartType.Ball)
		weld(head, cheek)
		local apron = plain(f, Vector3.new(1.7, 1.9, 0.15) * k, torso.CFrame * CFrame.new(0, -0.6 * k, -0.55 * k), Color3.fromHex("e8e2d0"))
		weld(torso, apron)
		local cap = plain(f, Vector3.new(1.3, 0.35, 1.3) * k, head.CFrame * CFrame.new(0, 0.62 * k, 0), Color3.fromHex("e8e2d0"))
		weld(head, cap)
		if hand then
			local ladle = plain(f, Vector3.new(0.18, 2.4, 0.18) * k, hand.CFrame * CFrame.new(0, -1.1 * k, 0), Color3.fromHex("9aa0a6"))
			weld(hand, ladle)
			local cup = plain(f, Vector3.new(0.8, 0.8, 0.8) * k, hand.CFrame * CFrame.new(0, -2.3 * k, 0), Color3.fromHex("9aa0a6"), Enum.PartType.Ball)
			weld(hand, cup)
		end
	elseif ty == "bomber" and torso then
		local coat = plain(f, Vector3.new(2.15, 2.2, 1.15) * k, torso.CFrame * CFrame.new(0, -0.15 * k, 0), Color3.fromHex("e6e4dc"))
		weld(torso, coat)
		local strap = plain(f, Vector3.new(0.35, 2.8, 1.22) * k, torso.CFrame * CFrame.Angles(0, 0, math.rad(35)), Color3.fromHex("5a4636"))
		weld(torso, strap)
		for i = -1, 1 do
			local fl = plain(f, Vector3.new(0.5, 0.75, 0.5) * k, torso.CFrame * CFrame.Angles(0, 0, math.rad(35)) * CFrame.new(0, i * 0.85 * k, -0.7 * k),
				ZM.TYPES.bomber.color, Enum.PartType.Cylinder, Enum.Material.Neon)
			fl.CFrame = fl.CFrame * CFrame.Angles(0, 0, math.rad(90))
			weld(torso, fl)
		end
		if head then
			local goggles = plain(f, Vector3.new(1.25, 0.35, 0.3) * k, head.CFrame * CFrame.new(0, 0.15 * k, -0.6 * k), Color3.fromHex("2d3133"))
			weld(head, goggles)
		end
	elseif ty == "charger" and head and torso then
		local helm = plain(f, Vector3.new(1.55, 1.45, 1.6) * k, head.CFrame * CFrame.new(0, 0.12 * k, 0.05 * k), Color3.fromHex("2f3d64"), Enum.PartType.Ball)
		weld(head, helm)
		local mask = plain(f, Vector3.new(1.0, 0.12, 0.12) * k, head.CFrame * CFrame.new(0, -0.25 * k, -0.78 * k), Color3.fromHex("d9d2c2"))
		weld(head, mask)
		local pads = plain(f, Vector3.new(3.1, 0.7, 1.5) * k, torso.CFrame * CFrame.new(0, 0.75 * k, 0), Color3.fromHex("2f3d64"))
		weld(torso, pads)
		local num = plain(f, Vector3.new(1.0, 0.9, 0.05) * k, torso.CFrame * CFrame.new(0, -0.2 * k, -0.56 * k), Color3.fromHex("d9d2c2"))
		weld(torso, num)
	end
end

local function glow(z: any, col: Color3): Instance?
	local head = z.m:FindFirstChild("Head") :: BasePart?
	if not head then return nil end
	local k = z.k or 1
	local b = plain(z.m, Vector3.new(0.7, 0.7, 0.7) * k, head.CFrame * CFrame.new(0, -0.3 * k, -0.6 * k), col, Enum.PartType.Ball, Enum.Material.Neon)
	b.Name = "ZmTell"
	weld(head, b)
	local l = Instance.new("PointLight")
	l.Color = col; l.Range = 8; l.Brightness = 2.5
	l.Parent = b
	return b
end
local function ringAt(parent: Instance, at: Vector3, r: number, col: Color3, secs: number, alpha: number): BasePart
	local p = Instance.new("Part")
	p.Name = "ZmRing"
	p.Shape = Enum.PartType.Cylinder
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Material = Enum.Material.Neon
	p.Color = col
	p.Transparency = alpha
	p.Size = Vector3.new(0.12, r * 2, r * 2)
	p.CFrame = CFrame.new(at + Vector3.new(0, 0.08, 0)) * CFrame.Angles(0, 0, math.rad(90))
	p.Parent = parent
	Debris:AddItem(p, secs)
	return p
end

-- a lobbed thing: flies from `from` to `to` in `secs` on an arc `up` studs high, then calls land(at). quiet: nothing
-- drawn here (the clients draw it: the Spitter's glob)
local function lob(g: any, from: Vector3, to: Vector3, secs: number, up: number, col: Color3, size: number, land: (Vector3) -> (), quiet: boolean?)
	if quiet then
		task.delay(secs, function()
			if Z.game() == g and g.st ~= "over" then land(to) end
		end)
		return
	end
	local b = Instance.new("Part")
	b.Name = "ZmLob"
	b.Shape = Enum.PartType.Ball
	b.Anchored, b.CanCollide, b.CanQuery, b.CanTouch = true, false, false, false
	b.Material = Enum.Material.Neon
	b.Color = col
	b.Size = Vector3.new(size, size, size)
	b.CFrame = CFrame.new(from)
	b.Parent = g.model
	local t0 = now()
	task.spawn(function()
		while b.Parent do
			local u = math.clamp((now() - t0) / secs, 0, 1)
			local p = from:Lerp(to, u) + Vector3.new(0, 4 * up * u * (1 - u), 0)
			b.CFrame = CFrame.new(p)
			if u >= 1 then break end
			task.wait()
		end
		b:Destroy()
		if Z.game() == g and g.st ~= "over" then land(to) end
	end)
end

local function floorUnder(g: any, at: Vector3): Vector3
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { g.model:FindFirstChild("Solid") or g.model }
	local h = Workspace:Raycast(at + Vector3.new(0, 2, 0), Vector3.new(0, -12, 0), params)
	return if h then h.Position else at
end

local function members(g: any): { { m: any, r: BasePart } }
	local Fight = X.fight()
	local out = {}
	for _, m in g.members do
		local r = m.f.alive and Fight.root(m.f)
		if r then table.insert(out, { m = m, r = r }) end
	end
	return out
end

local function spit(g: any, z: any, at: Vector3)
	local D = ZM.TYPES.spitter.spit
	local from = z.root.Position + Vector3.new(0, 1.6 * (z.k or 1), 0)
	local to = floorUnder(g, at)
	local secs = math.clamp((to - from).Magnitude / D.speed, 0.2, 1.2)
	local Fight = X.fight()
	fx("spitthrow", from, to, secs, 2.5, now())
	lob(g, from, to, secs, 2.5, ZM.TYPES.spitter.color, 1.0, function(land: Vector3)
		for _, e in members(g) do
			if (e.r.Position - Vector3.new(0, 1.5, 0) - land).Magnitude <= D.hitR then
				Fight.hurt(e.m.f, D.dmg, z.f.alive and z.f or nil, "claw", false, Vector3.new(0, 6, 0), e.r.Position)
				ZombieInfect.add(e.m, D.inf)
			end
		end
		sfx("zm_spit", land)
		local P = D.puddle
		fx("spitland", land, P.r, P.secs, false)
		table.insert(PUD, { at = land, r = P.r, untilT = now() + P.secs, part = nil, tickT = 0 })
	end, true)
end

local function bomb(g: any, z: any, at: Vector3)
	local B = ZM.TYPES.bomber.bomb
	local from = z.root.Position + Vector3.new(0, 2.2 * (z.k or 1), 0)
	local to = floorUnder(g, at)
	-- (4 Dec 2026, the owner: "I don't like the red marker where the explosion goes, I'd rather a sound cue": no ring. The
	-- tell is now its sounds at the landing spot and the flask's shadow there, drawn by the clients: ZombieSpecialFx)
	local Fight = X.fight()
	fx("bombthrow", z.m, from, to, B.flight, 9, now())
	lob(g, from, to, B.flight, 9, ZM.TYPES.bomber.color, 0.9, function(land: Vector3)
		sfx("zm_bomb", land)
		fx("bombland", land, B.r) -- (the frag's blast on every screen: ZombieSpecialFx)
		for _, e in members(g) do
			local d = flat(e.r.Position - land)
			if d.Magnitude > B.r or math.abs(e.r.Position.Y - land.Y) > 8 then continue end
			local u = d.Magnitude / B.r
			local kb = (if d.Magnitude > 1e-3 then d.Unit else Vector3.zero) * 30 * (1 - u) + Vector3.new(0, 18 * (1 - u), 0)
			Fight.hurt(e.m.f, B.dmg + (B.edge - B.dmg) * u, z.f.alive and z.f or nil, "chicken", false, kb, e.r.Position)
		end
		for _, o in table.clone(g.mobs) do
			if not o.f.alive or o == z then continue end
			local d = flat(o.root.Position - land)
			if d.Magnitude > B.r or math.abs(o.root.Position.Y - land.Y) > 8 then continue end
			local u = d.Magnitude / B.r
			Fight.hurt(o.f, (B.dmg + (B.edge - B.dmg) * u) * B.zMul, nil, "chicken", false, Vector3.zero, o.root.Position)
		end
	end, true)
end

-- in sight (4 Dec 2026): the nav's rays skip the bodies that were there when the game began. A body you came back in
-- since isn't on that list, and a ray to your middle would stop on your own chest: your own body never blocks
local function sees(g: any, from: Vector3, tr: BasePart): boolean
	local h = Workspace:Raycast(from, tr.Position - from, g.nav.params)
	if not h then return true end
	local ch = tr.Parent
	return ch ~= nil and h.Instance:IsDescendantOf(ch)
end

local function tick(g: any, dt: number)
	local n = now()
	local Fight = X.fight()
	-- puddles
	for i = #PUD, 1, -1 do
		local p = PUD[i]
		if n >= p.untilT or (p.part ~= nil and not p.part.Parent) then table.remove(PUD, i); continue end
		local P = ZM.TYPES.spitter.spit.puddle
		local due = n >= p.tickT
		if due then p.tickT = n + 0.5 end
		for _, e in members(g) do
			local feet = e.r.Position - Vector3.new(0, 3, 0)
			if flat(feet - p.at).Magnitude <= p.r and math.abs(feet.Y - p.at.Y) < 2.5 then
				if e.m.p then e.m.p:SetAttribute("ZmSlowT", n + 0.4) end
				if due then
					Fight.hurt(e.m.f, P.dps * 0.5, nil, "claw", false, Vector3.zero, e.r.Position)
					ZombieInfect.add(e.m, P.inf * 0.5)
				end
			end
		end
	end
	if g.st == "over" then return end
	for _, z in g.mobs do
		local s = ST[z]
		if not s or not z.f.alive then continue end
		for _, w in s.worn do -- (a limb shot off: ZombieSpecial hides it; its pieces go with it)
			if w.p.Transparency < 1 and w.on.Transparency >= 0.99 then w.p.Transparency = 1 end
		end
		if z.ph ~= "hunt" then continue end
		local def = ZM.TYPES[s.ty]
		local t = z.target
		local tr = t and t.f.alive and Fight.root(t.f)
		-- the Charger's rush: anyone in its way goes flat
		local ru = s.rush
		if ru and n >= ru.go and n < ru.untilT then
			local C = def.rush
			-- into a wall: it stops, stunned
			local ahead = Workspace:Raycast(z.root.Position, ru.dir * (C.reach + 1.5), g.nav.params)
			if ahead and math.abs(ahead.Normal.Y) < 0.5 then
				s.rush = nil
				s.stunT = n + C.wallStun
				sfx("zm_charge", ahead.Position)
				if s.lane then s.lane:Destroy(); s.lane = nil end
				continue
			end
			local SlipR = Remotes:FindFirstChild("Slip")
			for _, e in members(g) do
				if ru.hit[e.m] then continue end
				if flat(e.r.Position - z.root.Position).Magnitude > C.reach or math.abs(e.r.Position.Y - z.root.Position.Y) > 6 then continue end
				ru.hit[e.m] = true
				sfx("zm_charge", e.r.Position)
				Fight.hurt(e.m.f, C.dmg, z.f, "claw", false, ru.dir * 30 + Vector3.new(0, 16, 0), e.r.Position)
				ZombieInfect.add(e.m, C.inf)
				if e.m.p and e.m.f.alive and SlipR and SlipR:IsA("RemoteEvent") then
					e.m.f.slipT = os.clock()
					SlipR:FireClient(e.m.p, "marbles")
				end
			end
		end
		if ru and n >= ru.untilT then
			s.rush = nil
			if s.lane then s.lane:Destroy(); s.lane = nil end
			local hl = z.m:FindFirstChild("ZmRush")
			if hl then hl:Destroy() end
		end
		-- a wind-up ending: the attack
		if s.wind and n >= s.wind then
			s.wind = nil
			if s.glow then s.glow:Destroy(); s.glow = nil end
			if s.aim then
				if s.ty == "spitter" then spit(g, z, s.aim) elseif s.ty == "bomber" then bomb(g, z, s.aim) end
			end
			s.aim = nil
		end
		if s.wind or s.rush or n < s.stunT or not tr then continue end
		local dv = tr.Position - z.root.Position
		local d, dy = flat(dv).Magnitude, math.abs(dv.Y)
		local from = z.root.Position + Vector3.new(0, 1.5, 0)
		local clear = sees(g, from, tr)
		if s.ty == "spitter" then
			local D = def.spit
			if n >= s.t and d >= D.min * 0.6 and d <= D.max and dy < 10 and clear then
				s.t = n + D.every * (0.85 + math.random() * 0.3)
				s.wind = n + D.windup
				s.aim = tr.Position - Vector3.new(0, 3, 0)
				fx("spitwind", z.m, D.windup) -- (its tell on every screen: the veins and drool glow, drips from the jaw)
				sfx("zm_spit_wind", z.root.Position)
			end
		elseif s.ty == "bomber" then
			local B = def.bomb
			if n >= s.t and d >= B.min * 0.6 and d <= B.max and dy < 12 and clear then
				s.t = n + B.every * (0.85 + math.random() * 0.3)
				s.wind = n + B.windup
				s.aim = tr.Position - Vector3.new(0, 3, 0) + flat(tr.AssemblyLinearVelocity) * (B.windup + B.flight) * 0.35 -- (a little lead)
				fx("bombwind", z.m, B.windup) -- (its tell on every screen: the brew glows, the cork sputters)
				sfx("zm_bomb_wind", z.root.Position)
			end
		elseif s.ty == "charger" then
			local C = def.rush
			if n >= s.t and d > C.min and d < C.max and dy < 4.5 and clear then
				s.t = n + C.every * (0.85 + math.random() * 0.3)
				local dir = flat(dv).Unit
				s.rush = { dir = dir, go = n + C.windup, untilT = n + C.windup + C.secs, hit = {} }
				local hl = Instance.new("Highlight")
				hl.Name = "ZmRush"; hl.FillColor = Color3.fromHex("ff3a2e"); hl.OutlineColor = Color3.new(1, 1, 1); hl.FillTransparency = 0.45
				hl.Parent = z.m
				sfx("zm_charge_wind", z.root.Position)
				-- the lane on the floor, as long as the rush can go
				local len = C.speed * C.secs
				local feet = floorUnder(g, z.root.Position)
				local lane = Instance.new("Part")
				lane.Name = "ZmLane"
				lane.Anchored, lane.CanCollide, lane.CanQuery, lane.CanTouch, lane.CastShadow = true, false, false, false, false
				lane.Material = Enum.Material.Neon; lane.Color = Color3.fromHex("ff3a2e"); lane.Transparency = 0.55
				lane.Size = Vector3.new(C.reach * 1.6, 0.1, len)
				lane.CFrame = CFrame.lookAt(feet + Vector3.new(0, 0.1, 0) + dir * len / 2, feet + Vector3.new(0, 0.1, 0) + dir * len)
				lane.Parent = g.model
				s.lane = lane
				Debris:AddItem(lane, C.windup + C.secs + 0.2)
			end
		end
	end
	local _ = dt
end

function ZombieSpecial2.install(zombies: any)
	Z = zombies
	X = zombies.X
	local ext = zombies.ext
	local function chain(name: string, fn: (...any) -> any)
		local prev = ext[name]
		ext[name] = function(...)
			local r = if prev then prev(...) else nil
			local mine = fn(r, ...)
			if mine ~= nil then return mine end
			return r
		end
	end
	chain("spawned", function(_r: any, _g: any, z: any)
		local ty = z.m:GetAttribute("ZmType")
		if type(ty) == "string" and MINE[ty] then
			local s: St = { ty = ty, t = now() + 3 + math.random() * 2, stunT = 0, worn = {} }
			ST[z] = s
			dress(z, ty, s.worn)
		end
		return nil
	end)
	chain("tick", function(_r: any, g: any, dt: number) tick(g, dt); return nil end)
	chain("killed", function(_r: any, _g: any, z: any)
		local s = ST[z]
		if s then
			if s.lane then s.lane:Destroy() end
			if s.glow then s.glow:Destroy() end
			local dressF = z.m:FindFirstChild("ZmDress")
			if dressF then -- (the ragdoll turns every part solid and heavy: the dress stays light and goes through things)
				task.defer(function()
					for _, d in dressF:GetDescendants() do
						if d:IsA("BasePart") then d.CanCollide = false; d.Massless = true end
					end
				end)
			end
			if s.ty == "spitter" then -- (it goes: a small puddle where it fell)
				local g = Z.game()
				if g then
					local P = ZM.TYPES.spitter.spit.puddle
					local at = floorUnder(g, z.root.Position)
					fx("spitland", at, P.r * 0.6, P.secs * 0.5, true)
					table.insert(PUD, { at = at, r = P.r * 0.6, untilT = now() + P.secs * 0.5, part = nil, tickT = 0 })
				end
			end
			ST[z] = nil
		end
		return nil
	end)
	chain("stop", function(_r: any, _g: any)
		for _, p in PUD do if p.part then p.part:Destroy() end end
		table.clear(PUD)
		table.clear(ST)
		return nil
	end)
	-- keep their distance; the Charger's rush and its stun
	chain("steer", function(r: any, _g: any, z: any)
		if typeof(r) == "Vector3" then return nil end
		local s = ST[z]
		if not s then return nil end
		if s.rush then return s.rush.dir end
		local t = z.target
		local tr = t and t.f.alive and X.fight().root(t.f)
		if not tr then return nil end
		local def = ZM.TYPES[s.ty]
		local keep = if s.ty == "spitter" then def.spit.min elseif s.ty == "bomber" then def.bomb.min else nil
		if keep then
			local dv = flat(z.root.Position - tr.Position)
			if dv.Magnitude < keep and dv.Magnitude > 1e-3 then return dv.Unit end -- (too close: back off)
		end
		return nil
	end)
	local prevSpeed = ext.zombieSpeed
	ext.zombieSpeed = function(g: any, z: any): number?
		local a = if prevSpeed then prevSpeed(g, z) else nil
		local s = ST[z]
		if not s then return a end
		local n = now()
		local b: number? = nil
		if s.wind or n < s.stunT then b = 0
		elseif s.rush then b = if n < s.rush.go then 0 else ZM.TYPES.charger.rush.speed / math.max(1, z.speed)
		else
			local t = z.target
			local tr = t and t.f.alive and X.fight().root(t.f)
			local def = ZM.TYPES[s.ty]
			local hold = if s.ty == "spitter" then def.spit.max * 0.8 elseif s.ty == "bomber" then def.bomb.max * 0.6 else nil
			if hold and tr then
				local d = flat(z.root.Position - tr.Position).Magnitude
				local from = z.root.Position + Vector3.new(0, 1.5, 0)
				if d > (if s.ty == "spitter" then def.spit.min else def.bomb.min) and d < hold and sees(g, from, tr) then b = 0.15 end -- (in range and in sight: it hangs back)
			end
		end
		if type(a) ~= "number" then return b end
		if type(b) ~= "number" then return a end
		return a * b
	end
	-- stunned against a wall: it takes more
	chain("hitZombie", function(r: any, _g: any, z: any, amt: number)
		local s = ST[z]
		if s and now() < s.stunT then return (if type(r) == "number" then r else amt) * ZM.TYPES.charger.rush.wallMul end
		return nil
	end)
	-- Studio test op (JankZombies): "sp2" -> each of these specials' state (spawn one with ZombieSpecial's "type" <kind>)
	-- "sp2hunt": one moved in from outside (a test's staging) still thinks it's at its window; this lets it hunt
	chain("test", function(_r: any, op: string)
		if op ~= "sp2" and op ~= "sp2hunt" then return nil end
		local out = {}
		local n = now()
		local g = Z.game()
		for z, s in ST do
			if op == "sp2hunt" and z.f.alive and z.ph ~= "hunt" then
				z.ph = "hunt"
				z.root.Anchored = false
				pcall(function() z.root:SetNetworkOwner(nil) end)
				z.chk, z.chkPos, z.seen = n, z.root.Position, n
			end
			local t = z.target
			local tr = t and t.f.alive and X.fight().root(t.f)
			local d, dy, sight = -1, -1, "-"
			if tr and g then
				local dv = tr.Position - z.root.Position
				d, dy = flat(dv).Magnitude, math.abs(dv.Y)
				local from = z.root.Position + Vector3.new(0, 1.5, 0)
				sight = string.format("%s (nav ray clear %s)", tostring(sees(g, from, tr)), tostring(Workspace:Raycast(from, tr.Position - from, g.nav.params) == nil))
			end
			table.insert(out, string.format("%s ph %s target %s d %.1f dy %.1f sees %s hp %.0f wind %s rush %s stun %s next %.1f",
				s.ty, tostring(z.ph), if t then tostring(t.name) else "none", d, dy, sight, z.f.hp, tostring(s.wind ~= nil),
				tostring(s.rush ~= nil), tostring(n < s.stunT), s.t - n))
		end
		table.insert(out, "puddles " .. #PUD)
		return out
	end)
end

return ZombieSpecial2
