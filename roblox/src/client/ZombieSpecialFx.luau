--!strict
-- ZOMBIES: the Spitter's and the Bomber's attacks, drawn on every screen (4 Dec 2026). The Bomber: below, at "the
-- Bomber's flask". The Spitter (the owner: "When spitter zombie throws can it have vfx? The spout should have some glow
-- and can it have liquid physics so it's not just a green circle?"): the server
-- (server/ZombieSpecial2.luau) sends three things over ZmSp2 ("fx", kind, ...) and draws none of it itself:
--   "spitwind" (its model, the wind-up's length)        "spitthrow" (from, to, secs, arc height, the server time it left)
--   "spitland" (where, radius, life, small: its death puddle)
-- All of it is local and painted: the VFX Designer library's water paintings recoloured through a toxic-green ramp
-- (tools/roblox/vfx/goo_tex.py; roblox/assets/vfx/assets.json zm_goo_*), the game's own glow, streak and bubble.
--   the wind-up: its veins and drool go neon green and pulse, a green light and glow at the mouth, drips off the jaw
--   the glob: the painted goo blob on a billboard, stretched along its flight on screen and jiggling, a glowing core
--     and a soft green light, a stringy streak behind it (a Trail), and droplets that fall off it and splat where they
--     land (a pool of 16)
--   the landing: a crown splash, droplets thrown out and falling, a fizz of steam (zm_spit_fizz); the puddle (the
--     painted splat from above, never a circle) spreads out from the hit over 0.3 s, glows faintly, bubbles (and its
--     quiet bubbling, zm_spit_bubble), then shrinks and dries at its end
-- Per frame only the live globs and the falling droplets are written. Settings "gfx.particles" (0.25..1) thins every
-- burst and stream.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")

local me = Players.LocalPlayer
local okSfx, Sfx = pcall(require, script.Parent:WaitForChild("Sfx"))
local okSet, SettingsMod = pcall(function() return require(script.Parent:WaitForChild("Settings", 5) :: ModuleScript) end)

local M = {}

local TEX = {
	drops = "rbxassetid://98000669516690", -- (4x4: beads, drops, streaks, sprays; cell 1 is the glob)
	splash = "rbxassetid://103001304353366", -- (4x4 flipbook: a crown splash rising and falling into drops)
	puddle = "rbxassetid://120701140234480", -- (the splat star from above)
	steam = "rbxassetid://129095038594418", -- (4x4 flipbook: thin wisps curling up)
	bubble = "rbxassetid://127426547666953",
	glow = "rbxassetid://107753175681578",
	streak = "rbxassetid://127914373549121",
	shards = "rbxassetid://133042550606211", -- (4x4: glass shards and splinters, the Bomber's flask)
}
local GREEN = Color3.fromRGB(126, 236, 52)
local DEEP = Color3.fromRGB(46, 128, 18)
local DRIED = Color3.fromRGB(96, 104, 62)

local function amount(): number
	if not okSet or not SettingsMod then return 1 end
	local ok, v = pcall((SettingsMod :: any).get, "gfx.particles")
	return if ok and type(v) == "number" then math.clamp(v, 0.25, 1) else 1
end
local function srv(): number return workspace:GetServerTimeNow() end
local function NS(...: number): NumberSequence
	local a = { ... }
	local k = {}
	for i = 1, #a, 2 do table.insert(k, NumberSequenceKeypoint.new(a[i], a[i + 1])) end
	return NumberSequence.new(k)
end

-- the folder and the shared emitters (one anchored hub part; an attachment per burst kind, moved to each hit)
local folder: Folder? = nil
local hub: Part? = nil
local E: { [string]: ParticleEmitter } = {}
local function root(): Folder
	if folder and folder.Parent then return folder end
	local f = Instance.new("Folder")
	f.Name = "ZmSpitFx"
	f.Parent = workspace
	folder = f
	local h = Instance.new("Part")
	h.Name = "Hub"
	h.Anchored, h.CanCollide, h.CanQuery, h.CanTouch, h.CastShadow = true, false, false, false, false
	h.Transparency = 1
	h.Size = Vector3.new(0.2, 0.2, 0.2)
	h.Parent = f
	hub = h
	local function emitter(name: string, props: { [string]: any }): ParticleEmitter
		local a = Instance.new("Attachment")
		a.Name = name
		a.Parent = h
		local e = Instance.new("ParticleEmitter")
		e.Name = name
		e.Rate = 0
		e.LockedToPart = false
		for k, v in props do (e :: any)[k] = v end
		e.Parent = a
		E[name] = e
		return e
	end
	emitter("splash", { Texture = TEX.splash, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4, FlipbookMode = Enum.ParticleFlipbookMode.OneShot,
		FlipbookBlendFrames = false, Lifetime = NumberRange.new(0.55, 0.6), Speed = NumberRange.new(0), Size = NumberSequence.new(2.4),
		Rotation = NumberRange.new(-8, 8), LightEmission = 0.15, LightInfluence = 0.55, Color = ColorSequence.new(Color3.new(1, 1, 1)),
		ZOffset = 0.4 })
	emitter("drops", { Texture = TEX.drops, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4, FlipbookMode = Enum.ParticleFlipbookMode.Random,
		Lifetime = NumberRange.new(0.5, 0.9), Speed = NumberRange.new(9, 17), SpreadAngle = Vector2.new(55, 55),
		EmissionDirection = Enum.NormalId.Top, Acceleration = Vector3.new(0, -62, 0), Drag = 0.6,
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.42, 0.14), NumberSequenceKeypoint.new(1, 0.24, 0.08) }),
		Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-120, 120), LightEmission = 0.1, LightInfluence = 0.6,
		Transparency = NS(0, 0, 0.8, 0, 1, 1) })
	emitter("steam", { Texture = TEX.steam, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4, FlipbookMode = Enum.ParticleFlipbookMode.OneShot,
		FlipbookBlendFrames = true, Lifetime = NumberRange.new(1.1, 1.5), Speed = NumberRange.new(1.5, 3.2), SpreadAngle = Vector2.new(25, 25),
		EmissionDirection = Enum.NormalId.Top, Size = NS(0, 1.1, 1, 2.6), Rotation = NumberRange.new(-20, 20),
		Transparency = NS(0, 0.25, 0.7, 0.5, 1, 1), LightEmission = 0.35, LightInfluence = 0.4, Color = ColorSequence.new(Color3.fromRGB(214, 240, 200)) })
	emitter("shards", { Texture = TEX.shards, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4, FlipbookMode = Enum.ParticleFlipbookMode.Random,
		Lifetime = NumberRange.new(0.7, 1.2), Speed = NumberRange.new(12, 26), SpreadAngle = Vector2.new(70, 70),
		EmissionDirection = Enum.NormalId.Top, Acceleration = Vector3.new(0, -62, 0), Drag = 0.5, Size = NS(0, 0.45, 1, 0.3),
		Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-500, 500), LightEmission = 0.25, LightInfluence = 0.6,
		Transparency = NS(0, 0, 0.8, 0, 1, 1) })
	emitter("splat", { Texture = TEX.splash, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4, FlipbookMode = Enum.ParticleFlipbookMode.OneShot,
		FlipbookBlendFrames = false, Lifetime = NumberRange.new(0.35, 0.4), Speed = NumberRange.new(0), Size = NumberSequence.new(0.55),
		LightEmission = 0.15, LightInfluence = 0.55 })
	return f
end
local function burst(name: string, at: Vector3, n: number)
	root()
	local e = E[name]
	if not e or n < 1 then return end
	(e.Parent :: Attachment).WorldPosition = at
	e:Emit(n)
end

-- ------------------------------------------------------------------ the wind-up
local DRESS = { sp_veins = true, sp_drool = true, sp_slop = true }
function M.wind(m: Model, dur: number)
	if typeof(m) ~= "Instance" or not m:IsA("Model") then return end
	dur = math.clamp(tonumber(dur) or 0.6, 0.2, 2)
	local head = m:FindFirstChild("Head") :: BasePart?
	if not head then return end
	local k = head.Size.Y / 1.2
	local a = Instance.new("Attachment")
	a.Name = "ZmSpitMouth"
	a.Position = Vector3.new(0, -0.32 * k, -0.55 * k)
	a.Parent = head
	-- the glow at the mouth, growing to the spit, and its light
	local bb = Instance.new("BillboardGui")
	bb.Name = "ZmSpitGlow"
	bb.Adornee = a :: any
	bb.Size = UDim2.fromScale(1.1 * k, 1.1 * k)
	bb.LightInfluence = 0
	bb.Parent = a
	local img = Instance.new("ImageLabel")
	img.BackgroundTransparency = 1
	img.Image = TEX.glow
	img.ImageColor3 = GREEN
	img.ImageTransparency = 0.6
	img.AnchorPoint = Vector2.new(0.5, 0.5)
	img.Position = UDim2.fromScale(0.5, 0.5)
	img.Size = UDim2.fromScale(0.4, 0.4)
	img.Parent = bb
	TweenService:Create(img, TweenInfo.new(dur, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Size = UDim2.fromScale(1.15, 1.15), ImageTransparency = 0.05 }):Play()
	local l = Instance.new("PointLight")
	l.Color = GREEN; l.Range = 4.5; l.Brightness = 0; l.Shadows = false -- (4 Dec film: 9 / 3.2 lit the whole gym green)
	l.Parent = a
	TweenService:Create(l, TweenInfo.new(dur, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Brightness = 1.3 }):Play()
	-- drips off the jaw
	local dr = Instance.new("ParticleEmitter")
	dr.Texture = TEX.drops
	dr.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
	dr.FlipbookMode = Enum.ParticleFlipbookMode.Random
	dr.Rate = 16 * amount()
	dr.Lifetime = NumberRange.new(0.45, 0.7)
	dr.Speed = NumberRange.new(0.4, 1.4)
	dr.EmissionDirection = Enum.NormalId.Bottom
	dr.SpreadAngle = Vector2.new(20, 20)
	dr.Acceleration = Vector3.new(0, -42, 0)
	dr.Size = NumberSequence.new(0.16 * k, 0.06)
	dr.LightEmission = 0.15
	dr.Parent = a
	-- the veins and the drool glow and pulse
	local lit: { { p: BasePart, c: Color3, mat: Enum.Material } } = {}
	local dress = m:FindFirstChild("ZmDress")
	if dress then
		for _, d in dress:GetDescendants() do
			if d:IsA("BasePart") and DRESS[d.Name] then
				table.insert(lit, { p = d, c = d.Color, mat = d.Material })
				d.Material = Enum.Material.Neon
				d.Color = DEEP
			end
		end
	end
	local t0 = os.clock()
	local conn: RBXScriptConnection? = nil
	conn = RunService.RenderStepped:Connect(function()
		local u = (os.clock() - t0) / dur
		if u >= 1 or not head.Parent then
			if conn then conn:Disconnect() end
			for _, x in lit do if x.p.Parent then x.p.Color = x.c; x.p.Material = x.mat end end
			dr.Enabled = false
			TweenService:Create(img, TweenInfo.new(0.15), { ImageTransparency = 1 }):Play()
			TweenService:Create(l, TweenInfo.new(0.2), { Brightness = 0 }):Play()
			Debris:AddItem(a, 0.9)
			return
		end
		local pulse = 0.5 + 0.5 * math.sin(u * math.pi * 2 * (2 + 2 * u)) -- (quicker as it builds)
		local c = DEEP:Lerp(GREEN, math.clamp(0.25 + 0.75 * u * (0.6 + 0.4 * pulse), 0, 1))
		for _, x in lit do x.p.Color = c end
	end)
end

-- ------------------------------------------------------------------ the glob and its droplets
type Drop = { p: BasePart, v: Vector3, last: Vector3, life: number }
local POOL: { BasePart } = {}
local DROPS: { Drop } = {}
local GLOBS: { any } = {}
local ray = RaycastParams.new()
ray.FilterType = Enum.RaycastFilterType.Exclude
local function takeDrop(): BasePart?
	local p = table.remove(POOL)
	if p then return p end
	if #DROPS >= 16 then return nil end
	local d = Instance.new("Part")
	d.Name = "Drop"
	d.Shape = Enum.PartType.Ball
	d.Anchored, d.CanCollide, d.CanQuery, d.CanTouch, d.CastShadow = true, false, false, false, false
	d.Material = Enum.Material.Neon
	d.Color = GREEN
	d.Size = Vector3.new(0.22, 0.22, 0.22)
	return d
end
local function giveDrop(p: BasePart)
	p.Parent = nil
	table.insert(POOL, p)
end

local stepping: RBXScriptConnection? = nil
local function step(dt: number)
	local cam = workspace.CurrentCamera
	local n = srv()
	-- the globs
	for i = #GLOBS, 1, -1 do
		local g = GLOBS[i]
		local u = (n - g.t0) / g.secs
		if u >= 1 or not g.part.Parent then
			g.part:Destroy()
			table.remove(GLOBS, i)
			continue
		end
		u = math.max(u, 0)
		local p = g.from:Lerp(g.to, u) + Vector3.new(0, 4 * g.up * u * (1 - u), 0)
		local v = (g.to - g.from) / g.secs + Vector3.new(0, 4 * g.up * (1 - 2 * u) / g.secs, 0)
		g.part.CFrame = CFrame.new(p)
		-- on screen: the blob lies along its flight, stretched by its speed, and jiggles
		local a0, on0 = cam:WorldToViewportPoint(p)
		local a1 = cam:WorldToViewportPoint(p + v.Unit * 0.5)
		if on0 then
			local dx, dy = a1.X - a0.X, a1.Y - a0.Y
			if dx * dx + dy * dy > 1e-4 then g.img.Rotation = math.deg(math.atan2(dy, dx)) end
		end
		local t = os.clock() - g.c0
		local s = 1 + 0.32 * math.clamp(v.Magnitude / 60, 0, 1)
		local j = 0.09 * math.sin(t * 31) + 0.05 * math.sin(t * 17 + 1.3)
		g.img.Size = UDim2.fromScale(s * (1 + j), (1 / s) * (1 - j))
		g.core.Size = UDim2.fromScale(0.5 * (1 - j), 0.5 * (1 + j))
		-- a droplet off it now and then, falling with gravity
		g.dropT -= dt
		if g.dropT <= 0 then
			g.dropT = 0.06 / math.max(0.25, amount())
			local d = takeDrop()
			if d then
				d.CFrame = CFrame.new(p)
				d.Parent = root()
				local side = Vector3.new(math.random() - 0.5, 0, math.random() - 0.5) * 3
				table.insert(DROPS, { p = d, v = v * 0.22 + side + Vector3.new(0, 2, 0), last = p, life = 1.4 })
			end
		end
	end
	-- the droplets: fall, and splat on what they hit
	if #DROPS > 0 then
		ray.FilterDescendantsInstances = { root(), me.Character :: any }
	end
	for i = #DROPS, 1, -1 do
		local d = DROPS[i]
		d.life -= dt
		d.v += Vector3.new(0, -70 * dt, 0)
		local to = d.last + d.v * dt
		local hit = workspace:Raycast(d.last, to - d.last, ray)
		if hit or d.life <= 0 then
			if hit then burst("splat", hit.Position + hit.Normal * 0.2, 1) end
			giveDrop(d.p)
			table.remove(DROPS, i)
			continue
		end
		d.p.CFrame = CFrame.new(to)
		d.last = to
	end
	if #GLOBS == 0 and #DROPS == 0 and stepping then
		stepping:Disconnect()
		stepping = nil
	end
end

function M.throw(from: Vector3, to: Vector3, secs: number, up: number, t0: number)
	if typeof(from) ~= "Vector3" or typeof(to) ~= "Vector3" then return end
	secs = math.clamp(tonumber(secs) or 0.6, 0.1, 3)
	up = tonumber(up) or 2.5
	t0 = tonumber(t0) or srv()
	local f = root()
	local part = Instance.new("Part")
	part.Name = "Glob"
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = true, false, false, false, false
	part.Transparency = 1
	part.Size = Vector3.new(0.3, 0.3, 0.3)
	part.CFrame = CFrame.new(from)
	-- the painted blob and its glowing core
	local bb = Instance.new("BillboardGui")
	bb.Size = UDim2.fromScale(2.1, 2.1)
	bb.LightInfluence = 0.35
	bb.Parent = part
	local img = Instance.new("ImageLabel")
	img.BackgroundTransparency = 1
	img.Image = TEX.drops
	img.ImageRectOffset = Vector2.new(256, 0)
	img.ImageRectSize = Vector2.new(256, 256)
	img.AnchorPoint = Vector2.new(0.5, 0.5)
	img.Position = UDim2.fromScale(0.5, 0.5)
	img.Size = UDim2.fromScale(1, 1)
	img.Parent = bb
	local core = Instance.new("ImageLabel")
	core.BackgroundTransparency = 1
	core.Image = TEX.glow
	core.ImageColor3 = Color3.fromRGB(214, 255, 150)
	core.ImageTransparency = 0.25
	core.AnchorPoint = Vector2.new(0.5, 0.5)
	core.Position = UDim2.fromScale(0.5, 0.5)
	core.Size = UDim2.fromScale(0.5, 0.5)
	core.ZIndex = 2
	core.Parent = img
	local l = Instance.new("PointLight")
	l.Color = GREEN; l.Range = 6; l.Brightness = 1.1; l.Shadows = false
	l.Parent = part
	-- the stringy streak behind it
	local a0 = Instance.new("Attachment"); a0.Position = Vector3.new(0, 0.22, 0); a0.Parent = part
	local a1 = Instance.new("Attachment"); a1.Position = Vector3.new(0, -0.22, 0); a1.Parent = part
	local tr = Instance.new("Trail")
	tr.Attachment0, tr.Attachment1 = a0, a1
	tr.Texture = TEX.streak
	tr.Color = ColorSequence.new(GREEN, DEEP)
	tr.Transparency = NS(0, 0.35, 1, 1)
	tr.Lifetime = 0.22
	tr.WidthScale = NS(0, 1, 1, 0.15)
	tr.LightEmission = 0.4
	tr.FaceCamera = true
	tr.Parent = part
	part.Parent = f
	table.insert(GLOBS, { part = part, img = img, core = core, from = from, to = to, secs = secs, up = up, t0 = t0, c0 = os.clock(), dropT = 0.03 })
	if not stepping then stepping = RunService.RenderStepped:Connect(step) end
end

-- ------------------------------------------------------------------ the landing and the puddle
local function bubbling(part: BasePart, life: number)
	local lib = ReplicatedStorage:FindFirstChild("JankfireSounds")
	local src = lib and lib:FindFirstChild("zm_spit_bubble")
	if not (src and src:IsA("Sound")) then return end
	local s = src:Clone()
	s.Looped = true
	s.RollOffMode = Enum.RollOffMode.InverseTapered
	s.RollOffMinDistance = 6; s.RollOffMaxDistance = 40
	local v = s.Volume
	s.Volume = 0
	s.Parent = part
	s:Play()
	TweenService:Create(s, TweenInfo.new(0.4), { Volume = v }):Play()
	task.delay(math.max(0, life - 0.9), function() if s.Parent then TweenService:Create(s, TweenInfo.new(0.8), { Volume = 0 }):Play() end end)
end
function M.land(at: Vector3, r: number, life: number, small: boolean?)
	if typeof(at) ~= "Vector3" then return end
	r = math.clamp(tonumber(r) or 6, 1, 20)
	life = math.clamp(tonumber(life) or 6, 0.5, 20)
	local k = amount()
	local f = root()
	if not small then
		burst("splash", at + Vector3.new(0, 2.1, 0), 1)
		burst("drops", at + Vector3.new(0, 0.3, 0), math.floor(16 * k + 0.5))
		burst("steam", at + Vector3.new(0, 0.4, 0), math.max(1, math.floor(3 * k + 0.5)))
		if okSfx and Sfx then pcall((Sfx :: any).play, "zm_spit_fizz", at) end
	else
		burst("drops", at + Vector3.new(0, 0.3, 0), math.floor(6 * k + 0.5))
	end
	-- the puddle: the painted splat from above, spreading out from the hit
	local full = r * 2.3
	local p = Instance.new("Part")
	p.Name = "Puddle"
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency = 1
	p.Size = Vector3.new(full * 0.15, 0.05, full * 0.15)
	p.CFrame = CFrame.new(at + Vector3.new(0, 0.05, 0)) * CFrame.Angles(0, math.random() * math.pi * 2, 0)
	local dc = Instance.new("Decal")
	dc.Face = Enum.NormalId.Top
	dc.Texture = TEX.puddle
	dc.Transparency = 0.04
	dc.Parent = p
	local gl = Instance.new("PointLight")
	gl.Color = GREEN; gl.Range = r * 0.9; gl.Brightness = 0.4; gl.Shadows = false
	gl.Parent = p
	local bub = Instance.new("ParticleEmitter")
	bub.Texture = TEX.bubble
	bub.Color = ColorSequence.new(Color3.fromRGB(170, 250, 110))
	bub.Rate = 5 * k * (r / 6) ^ 2
	bub.Lifetime = NumberRange.new(0.6, 1.1)
	bub.Speed = NumberRange.new(0.2, 0.6)
	bub.EmissionDirection = Enum.NormalId.Top
	bub.Size = NS(0, 0.06, 0.8, 0.26, 1, 0.34)
	bub.Transparency = NS(0, 0.4, 0.8, 0.1, 1, 1)
	bub.LightEmission = 0.25
	bub.Parent = p
	local fz = Instance.new("ParticleEmitter") -- (a thin fizz now and then)
	fz.Texture = TEX.steam
	fz.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
	fz.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
	fz.FlipbookBlendFrames = true
	fz.Rate = 0.9 * k * (r / 6)
	fz.Lifetime = NumberRange.new(1.2, 1.6)
	fz.Speed = NumberRange.new(0.8, 1.6)
	fz.EmissionDirection = Enum.NormalId.Top
	fz.Size = NS(0, 0.7, 1, 1.8)
	fz.Transparency = NS(0, 0.5, 0.7, 0.7, 1, 1)
	fz.LightEmission = 0.3
	fz.Color = ColorSequence.new(Color3.fromRGB(214, 240, 200))
	fz.Parent = p
	p.Parent = f
	TweenService:Create(p, TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = Vector3.new(full, 0.05, full) }):Play()
	bubbling(p, life)
	-- its end: it shrinks and dries out
	task.delay(math.max(0.3, life - 0.8), function()
		if not p.Parent then return end
		bub.Enabled = false; fz.Enabled = false
		local ti = TweenInfo.new(0.8, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		TweenService:Create(p, ti, { Size = Vector3.new(full * 0.72, 0.05, full * 0.72) }):Play()
		TweenService:Create(dc, ti, { Transparency = 1, Color3 = DRIED }):Play()
		TweenService:Create(gl, ti, { Brightness = 0 }):Play()
		Debris:AddItem(p, 1.2)
	end)
end

-- ------------------------------------------------------------------ the Bomber's flask
-- (4 Dec 2026; the owner: "Same with the zombie that threw an explosive? Add vfx like grenade / chicken launcher"). The
-- server: "bombwind" (its model, the wind-up's length), "bombthrow" (its model, from, to, secs, arc height, the time it
-- left), "bombland" (where, radius). The server's red ring still marks where it lands.
--   the wind-up: the flask's brew in its hand glows brighter, its hand lights up, the cork sputters sparks and smoke
--   the flask: its own hand flask (glass, brew, cork) flies, tumbling, a glowing core, a thin smoke streak and sparks
--   the tell where it lands (4 Dec 2026, the owner: no red marker, "I'd rather a sound cue"): a rising fizz there as it's
--     thrown, a falling whistle there before it drops (both heard ~45 studs off), and the flask's own soft shadow on
--     the ground, darker and tighter as it falls (no colour, no ring); the same ~1 s of warning
--   the landing: the frag grenade's blast (Fx.explosion: the flash, the fireball, the shock ring, the debris, the smoke,
--     the scorch) without its feathers (the owner: "it shouldn't be feathers?"), an orange flash and light on top, the
--     flask's glass flying, the "boom", and a light camera shake near it (none with a11y.reduceMotion)
local okFxm, FxMod = pcall(function() return require(script.Parent:WaitForChild("Fx", 5) :: ModuleScript) end)
local ORANGE = Color3.fromRGB(255, 132, 40)
local HOT = Color3.fromRGB(255, 214, 140)
local TEXB = { shards = "rbxassetid://133042550606211", spark = "rbxassetid://73042129135061" }
local FEATHER = "rbxassetid://92745845385867" -- (Fx's TEX.feather: the frag blast's feathers)
local function calm(): boolean
	if not okSet or not SettingsMod then return false end
	local ok, v = pcall((SettingsMod :: any).get, "a11y.reduceMotion")
	return ok and v == true
end
-- the flask in its right hand (the bandolier's are bo_flasks / bo_corks): the glass, the brew, the cork
local function handFlask(m: Model): { BasePart }
	local out = {}
	local dress = m:FindFirstChild("ZmDress")
	local hand = m:FindFirstChild("RightHand") :: BasePart?
	if not dress or not hand then return out end
	for _, d in dress:GetDescendants() do
		if d:IsA("BasePart") and (d.Name == "bo_flask" or d.Name == "bo_cork" or d.Name == "bo_brew")
			and (d.Position - hand.Position).Magnitude < 3 then
			table.insert(out, d)
		end
	end
	return out
end

function M.bombWind(m: Model, dur: number)
	if typeof(m) ~= "Instance" or not m:IsA("Model") then return end
	dur = math.clamp(tonumber(dur) or 1, 0.2, 3)
	local hand = m:FindFirstChild("RightHand") :: BasePart?
	if not hand then return end
	local k = amount()
	local pieces = handFlask(m)
	local cork: BasePart? = nil
	local brew: { { p: BasePart, c: Color3 } } = {}
	for _, p in pieces do
		if p.Name == "bo_cork" then cork = p end
		if p.Name == "bo_brew" then table.insert(brew, { p = p, c = p.Color }) end
	end
	local a = Instance.new("Attachment")
	a.Name = "ZmBombHand"
	a.Parent = hand
	local l = Instance.new("PointLight")
	l.Color = ORANGE; l.Range = 5; l.Brightness = 0; l.Shadows = false
	l.Parent = a
	TweenService:Create(l, TweenInfo.new(dur, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Brightness = 1.6 }):Play()
	-- the cork's sputter: sparks and a thread of smoke
	local c = Instance.new("Attachment")
	c.Name = "ZmBombCork"
	c.Parent = cork or hand
	local sp = Instance.new("ParticleEmitter")
	sp.Texture = TEXB.spark
	sp.Orientation = Enum.ParticleOrientation.VelocityParallel
	sp.Color = ColorSequence.new(HOT, ORANGE)
	sp.LightEmission = 1; sp.LightInfluence = 0
	sp.Rate = 28 * k
	sp.Lifetime = NumberRange.new(0.18, 0.35)
	sp.Speed = NumberRange.new(4, 9)
	sp.SpreadAngle = Vector2.new(28, 28)
	sp.EmissionDirection = Enum.NormalId.Top
	sp.Acceleration = Vector3.new(0, -20, 0)
	sp.Size = NS(0, 0.12, 1, 0.03)
	sp.Parent = c
	local sm = Instance.new("ParticleEmitter")
	sm.Texture = TEX.steam
	sm.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
	sm.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
	sm.FlipbookBlendFrames = true
	sm.Color = ColorSequence.new(Color3.fromRGB(150, 140, 130))
	sm.Rate = 7 * k
	sm.Lifetime = NumberRange.new(0.8, 1.1)
	sm.Speed = NumberRange.new(1.2, 2.2)
	sm.EmissionDirection = Enum.NormalId.Top
	sm.Size = NS(0, 0.4, 1, 1.1)
	sm.Transparency = NS(0, 0.35, 0.7, 0.6, 1, 1)
	sm.LightInfluence = 0.7
	sm.Parent = c
	if okSfx and Sfx then pcall((Sfx :: any).play, "zm_spit_fizz", hand.Position, 0.45) end
	local t0 = os.clock()
	local conn: RBXScriptConnection? = nil
	conn = RunService.RenderStepped:Connect(function()
		local u = (os.clock() - t0) / dur
		if u >= 1 or not hand.Parent then
			if conn then conn:Disconnect() end
			for _, x in brew do if x.p.Parent then x.p.Color = x.c end end
			sp.Enabled = false; sm.Enabled = false
			TweenService:Create(l, TweenInfo.new(0.2), { Brightness = 0 }):Play()
			Debris:AddItem(a, 1.2); Debris:AddItem(c, 1.2)
			return
		end
		local pulse = 0.5 + 0.5 * math.sin(u * math.pi * 2 * (2 + 3 * u))
		for _, x in brew do x.p.Color = x.c:Lerp(HOT, math.clamp(0.3 + 0.6 * u * (0.5 + 0.5 * pulse), 0, 1)) end
	end)
end

local FLASKS: { any } = {}
local flaskStep: RBXScriptConnection? = nil
-- a recording at the landing spot, heard ~45 studs off (a copy of the library's, on a hidden part there)
local function cue(name: string, at: Vector3, vol: number?)
	local lib = ReplicatedStorage:FindFirstChild("JankfireSounds")
	local src = lib and lib:FindFirstChild(name)
	if not (src and src:IsA("Sound")) then return end
	local p = Instance.new("Part")
	p.Name = "Cue"
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
	p.Transparency = 1
	p.Size = Vector3.new(0.2, 0.2, 0.2)
	p.CFrame = CFrame.new(at + Vector3.new(0, 2, 0))
	local s = src:Clone()
	s.Volume = s.Volume * (vol or 1)
	s.RollOffMode = Enum.RollOffMode.InverseTapered
	s.RollOffMinDistance = 8; s.RollOffMaxDistance = 45
	s.Parent = p
	p.Parent = root()
	s:Play()
	Debris:AddItem(p, 4)
end
local function stepFlasks()
	local n = srv()
	for i = #FLASKS, 1, -1 do
		local f = FLASKS[i]
		local u = (n - f.t0) / f.secs
		if u >= 1 or not f.model.Parent then
			f.model:Destroy()
			if f.shadow then f.shadow:Destroy() end
			table.remove(FLASKS, i)
			continue
		end
		u = math.max(u, 0)
		local p = f.from:Lerp(f.to, u) + Vector3.new(0, 4 * f.up * u * (1 - u), 0)
		local t = os.clock() - f.c0
		f.model:PivotTo(CFrame.new(p) * f.axis * CFrame.Angles(t * f.spin, t * f.spin * 0.37, 0))
		-- its shadow where it'll land: wide and faint at the throw, tight and dark as it comes down
		if f.shadow then
			local k = u * u
			local w = 6.5 + (2.2 - 6.5) * k
			f.shadow.Size = Vector3.new(w, 0.05, w)
			f.shadowDecal.Transparency = 0.94 + (0.32 - 0.94) * k
		end
	end
	if #FLASKS == 0 and flaskStep then flaskStep:Disconnect(); flaskStep = nil end
end
function M.bombThrow(m: Model, from: Vector3, to: Vector3, secs: number, up: number, t0: number)
	if typeof(from) ~= "Vector3" or typeof(to) ~= "Vector3" then return end
	secs = math.clamp(tonumber(secs) or 1.2, 0.1, 4)
	up = tonumber(up) or 9
	t0 = tonumber(t0) or srv()
	local f = root()
	local model = Instance.new("Model")
	model.Name = "Flask"
	-- its own hand flask, copied (the one in its hand is hidden on this screen until a fresh one's "in hand")
	local pieces = if typeof(m) == "Instance" and m:IsA("Model") then handFlask(m) else {}
	local mid: BasePart? = nil
	for _, p in pieces do
		local q = p:Clone()
		for _, x in q:GetChildren() do if not x:IsA("SurfaceAppearance") and not x:IsA("SpecialMesh") then x:Destroy() end end
		q.Anchored, q.CanCollide, q.CanQuery, q.CanTouch, q.CastShadow = true, false, false, false, false
		q.Parent = model
		if p.Name == "bo_flask" then mid = q end
		p.LocalTransparencyModifier = 1
		task.delay(secs + 0.9, function() if p.Parent then p.LocalTransparencyModifier = 0 end end)
	end
	if not mid then -- (no dress yet: a plain glowing flask)
		local q = Instance.new("Part")
		q.Shape = Enum.PartType.Ball
		q.Size = Vector3.new(0.8, 0.8, 0.8)
		q.Material = Enum.Material.Neon
		q.Color = ORANGE
		q.Anchored, q.CanCollide, q.CanQuery, q.CanTouch = true, false, false, false
		q.Parent = model
		mid = q
	end
	local core = mid :: BasePart
	model.PrimaryPart = core
	local l = Instance.new("PointLight")
	l.Color = ORANGE; l.Range = 9; l.Brightness = 2.2; l.Shadows = false
	l.Parent = core
	local a0 = Instance.new("Attachment"); a0.Position = Vector3.new(0, 0.18, 0); a0.Parent = core
	local a1 = Instance.new("Attachment"); a1.Position = Vector3.new(0, -0.18, 0); a1.Parent = core
	local tr = Instance.new("Trail") -- (a thin smoke streak)
	tr.Attachment0, tr.Attachment1 = a0, a1
	tr.Texture = TEX.streak
	tr.Color = ColorSequence.new(Color3.fromRGB(150, 142, 134), Color3.fromRGB(90, 86, 82))
	tr.Transparency = NS(0, 0.45, 1, 1)
	tr.Lifetime = 0.45
	tr.WidthScale = NS(0, 1, 1, 2.2)
	tr.FaceCamera = true
	tr.LightInfluence = 0.8
	tr.Parent = core
	local sp = Instance.new("ParticleEmitter") -- (a few sparks off the cork)
	sp.Texture = TEXB.spark
	sp.Orientation = Enum.ParticleOrientation.VelocityParallel
	sp.Color = ColorSequence.new(HOT, ORANGE)
	sp.LightEmission = 1; sp.LightInfluence = 0
	sp.Rate = 16 * amount()
	sp.Lifetime = NumberRange.new(0.2, 0.4)
	sp.Speed = NumberRange.new(2, 6)
	sp.SpreadAngle = Vector2.new(180, 180)
	sp.Acceleration = Vector3.new(0, -24, 0)
	sp.Size = NS(0, 0.1, 1, 0.02)
	sp.Parent = a0
	model:PivotTo(CFrame.new(from))
	model.Parent = f
	-- the tell where it lands: its shadow (a soft dark blot, no colour) and its sounds there
	local sh = Instance.new("Part")
	sh.Name = "FlaskShadow"
	sh.Anchored, sh.CanCollide, sh.CanQuery, sh.CanTouch, sh.CastShadow = true, false, false, false, false
	sh.Transparency = 1
	sh.Size = Vector3.new(6.5, 0.05, 6.5)
	sh.CFrame = CFrame.new(to + Vector3.new(0, 0.06, 0))
	local sd = Instance.new("Decal")
	sd.Face = Enum.NormalId.Top
	sd.Texture = TEX.glow
	sd.Color3 = Color3.new(0, 0, 0)
	sd.Transparency = 0.94
	sd.Parent = sh
	sh.Parent = f
	cue("zm_bomb_fizz", to)
	task.delay(math.max(0, secs - 0.62), function() cue("zm_bomb_fall", to) end)
	local ax = Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5)
	table.insert(FLASKS, { model = model, from = from, to = to, secs = secs, up = up, t0 = t0, c0 = os.clock(), shadow = sh, shadowDecal = sd,
		axis = CFrame.fromAxisAngle(if ax.Magnitude > 1e-3 then ax.Unit else Vector3.xAxis, math.random() * 6), spin = 9 + math.random() * 5 })
	if not flaskStep then flaskStep = RunService.RenderStepped:Connect(stepFlasks) end
end

-- a light shake for a blast near you (after the camera; Custom only: a film's camera is left alone)
local shakeAmp, shakeT0, shakeLen, shaking = 0, 0, 0, false
local function shake(amp: number, len: number)
	if calm() or amp <= 0.02 then return end
	local now = os.clock()
	local left = if now - shakeT0 < shakeLen then shakeAmp * (1 - (now - shakeT0) / shakeLen) else 0
	shakeAmp, shakeT0, shakeLen = math.max(amp, left), now, len
	if shaking then return end
	shaking = true
	RunService:BindToRenderStep("ZmBombShake", Enum.RenderPriority.Camera.Value + 2, function()
		local u = (os.clock() - shakeT0) / shakeLen
		local cam = workspace.CurrentCamera
		if u >= 1 or not cam then RunService:UnbindFromRenderStep("ZmBombShake"); shaking = false; return end
		if cam.CameraType ~= Enum.CameraType.Custom then return end
		local q = shakeAmp * (1 - u) ^ 2
		local t = os.clock() * 38
		cam.CFrame = cam.CFrame * CFrame.Angles(math.rad(q * math.sin(t)), math.rad(q * 0.7 * math.sin(t * 1.3 + 1)), math.rad(q * 0.5 * math.sin(t * 0.9 + 2)))
	end)
end

function M.bombLand(at: Vector3, r: number)
	if typeof(at) ~= "Vector3" then return end
	r = math.clamp(tonumber(r) or 10, 2, 30)
	local k = amount()
	root()
	-- the frag grenade's blast, without its feathers (the owner: "it shouldn't be feathers?"). vfx-pipeline's rework takes
	-- a third argument (tint, shake, feathers: off by default) and the shake here stays ours (ZmBombShake); until that's
	-- live the older Fx.explosion ignores it and throws its 25 feathers on the call, so they're cleared from that blast's
	-- rig at once (Fx's own file untouched; the clear finds nothing once feathers are off)
	if okFxm and FxMod then
		pcall((FxMod :: any).explosion, at, r, { tint = Color3.fromRGB(255, 150, 70), shake = false })
		local fxf = workspace:FindFirstChild("JankfireFx")
		if fxf then
			for _, part in fxf:GetChildren() do
				if part.Name == "FxBlast" and part:IsA("BasePart") and (part.Position - at).Magnitude < r * 0.5 + 2 then
					for _, e in part:GetDescendants() do
						if e:IsA("ParticleEmitter") and e.Texture == FEATHER then e:Clear() end
					end
				end
			end
		end
	end
	-- the Bomber's orange on top: a flash and its light
	local fl = Instance.new("Part")
	fl.Name = "BombFlash"
	fl.Anchored, fl.CanCollide, fl.CanQuery, fl.CanTouch, fl.CastShadow = true, false, false, false, false
	fl.Transparency = 1
	fl.Size = Vector3.new(0.2, 0.2, 0.2)
	fl.CFrame = CFrame.new(at + Vector3.new(0, 1.5, 0))
	local bb = Instance.new("BillboardGui")
	bb.Size = UDim2.fromScale(r * 1.4, r * 1.4)
	bb.LightInfluence = 0
	bb.Parent = fl
	local img = Instance.new("ImageLabel")
	img.BackgroundTransparency = 1
	img.Image = TEX.glow
	img.ImageColor3 = ORANGE
	img.ImageTransparency = 0.1
	img.AnchorPoint = Vector2.new(0.5, 0.5)
	img.Position = UDim2.fromScale(0.5, 0.5)
	img.Size = UDim2.fromScale(0.5, 0.5)
	img.Parent = bb
	local pl = Instance.new("PointLight")
	pl.Color = ORANGE; pl.Range = r * 2.6; pl.Brightness = 6; pl.Shadows = false
	pl.Parent = fl
	fl.Parent = root()
	TweenService:Create(img, TweenInfo.new(0.32, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = UDim2.fromScale(1, 1), ImageTransparency = 1 }):Play()
	TweenService:Create(pl, TweenInfo.new(0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Brightness = 0 }):Play()
	Debris:AddItem(fl, 0.7)
	-- a heat shimmer (the owner: no white swooshes; main: "if anything, a low ground dust ring ... and a brief heat shimmer";
	-- the frag's blast already kicks its dust ring out along the floor): a see-through glass shell swelling out and gone
	local hs = Instance.new("Part")
	hs.Name = "Shimmer"
	hs.Shape = Enum.PartType.Ball
	hs.Anchored, hs.CanCollide, hs.CanQuery, hs.CanTouch, hs.CastShadow = true, false, false, false, false
	hs.Material = Enum.Material.Glass
	hs.Color = Color3.fromRGB(255, 236, 214)
	hs.Transparency = 0.9
	hs.Size = Vector3.new(2, 2, 2)
	hs.CFrame = CFrame.new(at + Vector3.new(0, 1.2, 0))
	hs.Parent = root()
	TweenService:Create(hs, TweenInfo.new(0.38, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = Vector3.one * r * 1.3, Transparency = 1 }):Play()
	Debris:AddItem(hs, 0.45)
	-- the flask's glass
	burst("shards", at + Vector3.new(0, 0.6, 0), math.floor(16 * k + 0.5))
	if okSfx and Sfx then pcall((Sfx :: any).play, "boom", at, 0.85) end
	local cam = workspace.CurrentCamera
	if cam then
		local d = (cam.CFrame.Position - at).Magnitude
		shake(1.3 * math.clamp(1 - d / (r * 4), 0, 1), 0.45)
	end
end

-- the server's messages (ZombieSpecial2.client)
function M.event(kind: string, ...: any)
	if kind == "spitwind" then M.wind(...)
	elseif kind == "spitthrow" then M.throw(...)
	elseif kind == "spitland" then M.land(...)
	elseif kind == "bombwind" then M.bombWind(...)
	elseif kind == "bombthrow" then M.bombThrow(...)
	elseif kind == "bombland" then M.bombLand(...) end
end

return M
