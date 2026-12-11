--!nocheck
-- TUTORIAL FOLLOW-ALONGS (10 Dec 2026). The owner: "research YouTube videos and follow tutorials on how to create
-- proper Roblox vfx ... Attempt to create it". Five effects rebuilt from the tutorials' methods (notes in the owner's
-- vault, VFX Tutorials/), with our own textures only (tools/roblox/vfx/tutorials/tut_tex.py + Fx's library). A capture
-- lab, not game code: Client, in a Play test, loaded from a packed model (tools/roblox/vfx/lab_pack.mjs), never shipped.
--   local L = require(pack.TutFx)
--   L.shoot("crack", { bg = "grey" | "dark", ages = {...}, P = { overrides } }) -> string;  L.done()
-- shoot() fires copies of one effect so that at the freeze each is ages[k] seconds old, freezes them together
-- (emitters' TimeScale 0, tweens paused, beams' scroll stopped) and holds the camera on them, left to right, top row
-- first. A ParticleEmitter's Size is HALF the particle's width (measured 16 Nov).
--   crack  Jam Pro's ground crack + TerKungTH's stomp order: a soft flash, the crack dark at once (barely growing) with
--          a fainter turned layer, plates of the floor tipped up round it and sunk again, a thin ring, chips, dust
--   wave   Develuper's directional rock wave: pairs of rocks stepping out along the attack, leaning inward, sinking
--          behind the front
--   hit    Twist VFX's impact flash + Meta Bella's sparks: a 0.06 s soft star, a reverse copy, a hot orb core, thin
--          streak sparks on top with drag, a few late twinkles, a pinch of light
-- Rounds 2-4 (11 Dec) apply the critics' fixes; see the vault's VFX Tutorials/Logs/Studio follow-alongs.
--   slash  Twist VFX's beam crescent: a semicircle of layered FaceCamera Beams (CurveSize = 2/3 of the diameter), tail
--          Width 0, ends cut by transparency, thin break-away arcs, all on one holder turned through the swing
--   beam   Jam Pro's beam: a scrolling strand + a soft wide glow copy + a thin hot core, a boiling source (orbs), a
--          start pulse pulled back in, streaks along it, a smaller orb and splash streaks at the end, lights at both ends
-- Round 6 (11 Dec) applied the last notes; crack 7, beam 7, wave 6 did not move, so the rounds stopped there.
--   l4 / livepop / livering  the four-layer test (11 Dec, see below): four white sheets tinted in game vs the live hits
local TS = game:GetService("TweenService")
local RS = game:GetService("RunService")
local Players = game:GetService("Players")
local E = Enum

local L = {}

local TEX = {
	crack = "rbxassetid://125319403983798", -- tut_tex.py
	-- BEAM TEXTURES: Roblox runs a Beam texture's image Y (top to bottom) along the beam and image X across its width
	-- (tested 11 Dec: a band soft across Y drew as stripes ACROSS the beam). Draw a beam's length down the image.
	energy = "rbxassetid://89315375853227", -- tut_tex.py (length down the image)
	strip = "rbxassetid://116634528041229", -- tut_tex.py (length down the image, the hard outer edge on the left column)
	glow = "rbxassetid://105150078816068", -- tut_tex.py: white, soft across X, alpha 0 at both edges
	orb = "rbxassetid://105905862135249", -- tut_tex.py: a round soft glow, hot centre
	flash = "rbxassetid://111717218327603", -- Fx: the 16-point star, 4 drawings (2x2)
	hitstar = "rbxassetid://123343427727495", -- the practice loop's hit star (4x4)
	spark = "rbxassetid://73042129135061", -- Fx: a streak along its flight (Size = width x 3.4 x 0.5); PAINTED WARM (avg 255,213,151), not white: tints go cream
	streak = "rbxassetid://127914373549121", -- Fx: a soft white streak
	sparkle = "rbxassetid://118739981349944", -- Fx: four points
	shock = "rbxassetid://136567724057402", -- Fx: the blast's ring
	chips = "rbxassetid://81145557543325", -- Fx: 4 flakes (2x2)
	dust = "rbxassetid://123624708348895", -- Fx: the impact puff, 16 frames (4x4)
	tracer = "rbxassetid://72229869149513", -- Fx: a Beam core
}
L.TEX = TEX

local NR = NumberRange.new
local rgb = Color3.fromRGB
local function NS(...)
	local a = { ... }
	if #a == 1 then return NumberSequence.new(a[1]) end
	local k = {}
	for i = 1, #a, 2 do table.insert(k, NumberSequenceKeypoint.new(a[i], a[i + 1])) end
	return NumberSequence.new(k)
end
local function NSE(list)
	local k = {}
	for _, q in list do table.insert(k, NumberSequenceKeypoint.new(q[1], q[2], q[3] or 0)) end
	return NumberSequence.new(k)
end
local function CS(...)
	local a = { ... }
	if #a == 1 then return ColorSequence.new(a[1]) end
	local k = {}
	for i = 1, #a, 2 do table.insert(k, ColorSequenceKeypoint.new(a[i], a[i + 1])) end
	return ColorSequence.new(k)
end
local function with(t, extra)
	local o = table.clone(t)
	for k, v in extra do o[k] = v end
	return o
end
L.NS, L.NSE, L.CS, L.with = NS, NSE, CS, with
-- a flash holds one random drawing (StartRandom + framerate 0)
local HOLD2 = { FlipbookLayout = E.ParticleFlipbookLayout.Grid2x2, FlipbookMode = E.ParticleFlipbookMode.Loop,
	FlipbookFramerate = NR(0), FlipbookStartRandom = true }
local ONE4 = { FlipbookLayout = E.ParticleFlipbookLayout.Grid4x4, FlipbookMode = E.ParticleFlipbookMode.OneShot }
local FLAT = E.ParticleOrientation.VelocityPerpendicular
local ALONG = E.ParticleOrientation.VelocityParallel

-- ---------------------------------------------------------------- the clock and the freeze
local function newCtx(stage: Instance)
	local ctx = { frozen = false, tweens = {}, emitters = {}, beams = {}, stage = stage }
	function ctx.tween(o, t, props, style, dir)
		if ctx.frozen then return nil end
		local tw = TS:Create(o, TweenInfo.new(t, style or E.EasingStyle.Quad, dir or E.EasingDirection.Out), props)
		table.insert(ctx.tweens, tw)
		tw:Play()
		return tw
	end
	function ctx.after(t, fn)
		task.delay(t, function() if not ctx.frozen then fn() end end)
	end
	function ctx.part(cf, size)
		local p = Instance.new("Part")
		p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.CastShadow = false
		p.Transparency = 1; p.Size = size or Vector3.one; p.CFrame = cf; p.Parent = stage
		return p
	end
	function ctx.att(p, cf)
		local a = Instance.new("Attachment")
		a.CFrame = cf or CFrame.identity
		a.Parent = p
		return a
	end
	function ctx.em(parent, props)
		local e = Instance.new("ParticleEmitter")
		e.Enabled = false; e.Rate = 0; e.LightInfluence = 0; e.Speed = NR(0.01); e.SpreadAngle = Vector2.zero
		e.Lifetime = NR(1); e.Transparency = NS(0); e.Size = NS(1); e.Rotation = NR(0); e.RotSpeed = NR(0)
		e.Drag = 0; e.Acceleration = Vector3.zero; e.ZOffset = 0; e.LightEmission = 0; e.Brightness = 1
		for k, v in props do e[k] = v end
		e.Parent = parent
		table.insert(ctx.emitters, e)
		return e
	end
	function ctx.beam(a0, a1, props)
		local b = Instance.new("Beam")
		b.Attachment0 = a0; b.Attachment1 = a1; b.LightInfluence = 0; b.FaceCamera = true; b.Segments = 10
		for k, v in props do b[k] = v end
		b.Parent = a0.Parent
		table.insert(ctx.beams, b)
		return b
	end
	function ctx.light(parent, color, brightness, range)
		local l = Instance.new("PointLight")
		l.Color = color; l.Brightness = brightness; l.Range = range; l.Shadows = false
		l.Parent = parent
		return l
	end
	function ctx.rock(cf, size, color, class)
		local r = Instance.new(class or "Part")
		r.Anchored = true; r.CanCollide = false; r.CanQuery = false; r.CanTouch = false; r.CastShadow = false
		r.Material = E.Material.Slate; r.Color = color; r.Size = size; r.CFrame = cf; r.Parent = stage
		return r
	end
	function ctx.freeze()
		ctx.frozen = true
		for _, tw in ctx.tweens do tw:Pause() end
		for _, e in ctx.emitters do e.TimeScale = 0; e.Enabled = false end
		for _, b in ctx.beams do b.TextureSpeed = 0 end
	end
	return ctx
end

local function shades(bg: string)
	if bg == "grey" then
		return rgb(118, 116, 112), rgb(94, 92, 88), rgb(198, 192, 182) -- floor, slabs, dust
	end
	return rgb(36, 37, 41), rgb(56, 56, 60), rgb(118, 114, 108)
end

-- ---------------------------------------------------------------- the effects
local FX = {}
L.FX = FX

FX.crack = {
	ground = true, D = 24, cols = 3, ages = { 0.06, 0.12, 0.25, 0.45, 0.8, 1.4 },
	P = { size = 4.6, life = 2.0, glow = false, rocks = 6, chips = 12, crackC = rgb(52, 44, 38) }, -- (round 5: near-black read as ink)
	fire = function(cf, ctx, P, bg)
		local S = P.size
		local floorC, _, dustC = shades(bg)
		local p = ctx.part(cf)
		local a = ctx.att(p, CFrame.new(0, 0.08, 0)) -- (a hair above the floor: ZOffset on flat pieces clips them through it)
		local rot = math.random(0, 359)
		-- the crack, lying on the floor: fully dark on frame 1, barely growing, fading from 1.0 s to 1.5 s
		ctx.em(a, { Texture = TEX.crack, Orientation = FLAT, Lifetime = NR(P.life), Size = NS(0, S * 0.95, 0.08, S * 0.99, 1, S),
			Rotation = NR(rot), Transparency = NS(0, 0.1, 0.5, 0.15, 0.75, 1, 1, 1), Color = CS(P.crackC) }):Emit(1)
		-- Jam Pro's second layer: 0.7x, same centre, turned 35-60 degrees, faint, and gone before the main one
		ctx.em(a, { Texture = TEX.crack, Orientation = FLAT, Lifetime = NR(P.life), Size = NS(S * 0.7), Rotation = NR(rot + 35 + math.random() * 25),
			Transparency = NS(0, 0.65, 0.25, 0.65, 0.45, 1, 1, 1), Color = CS(P.crackC) }):Emit(1) -- (gone by 0.9 s, round 4)
		if P.glow then -- heat, if wanted: the centre only, gone in 0.06 s
			ctx.em(a, { Texture = TEX.crack, Orientation = FLAT, Lifetime = NR(0.06), Size = NS(S * 0.4), Rotation = NR(rot),
				LightEmission = 1, Brightness = 2, Transparency = NS(0, 0.2, 1, 1), Color = CS(rgb(255, 150, 70)) }):Emit(1)
		end
		-- the ring: a thin band racing out from the plates, fast then slowing, gone by 0.3 s (rounds 1-3: a disc;
		-- round 4: too faint to see it travel)
		ctx.em(a, { Texture = TEX.shock, Orientation = FLAT, Lifetime = NR(0.2), Size = NS(0, S * 0.6, 0.4, S * 1.8, 1, S * 2.4),
			Rotation = NR(0, 360), LightEmission = 0, Transparency = NS(0, 0.3, 1, 1), Color = CS(floorC:Lerp(rgb(60, 54, 46), 0.45)) }):Emit(1)
		-- the flash: a soft round glow, no spikes (round 3: a 16-point starburst read as clip art)
		local fa = ctx.att(p, CFrame.new(0, 0.6, 0))
		ctx.em(fa, { Texture = TEX.orb, Lifetime = NR(0.08), Size = NS(0, 2, 1, 4.5), Transparency = NS(0, 0.2, 1, 1),
			LightEmission = 1, Brightness = 1.5, Color = CS(rgb(255, 236, 205)), ZOffset = 2 }):Emit(1)
		-- chips: low and heavy, fading at the end (round 2: hanging far above the slam)
		ctx.em(fa, with(HOLD2, { Texture = TEX.chips, SpreadAngle = Vector2.new(40, 40), Speed = NR(12, 22), Drag = 1,
			Acceleration = -cf.UpVector * 90, Lifetime = NR(0.4, 0.6), Size = NSE({ { 0, 0.3, 0.12 }, { 0.8, 0.24, 0.1 }, { 1, 0 } }),
			Transparency = NS(0, 0, 0.75, 0, 1, 1), Rotation = NR(0, 360), RotSpeed = NR(-420, 420), Color = CS(floorC), ZOffset = 0.5,
			LightInfluence = 1 })):Emit(P.chips) -- (lit like the floor: round 5, unlit grey read blue on a warm floor)
		-- dust: floor-tinted puffs rising round the plates, big and thin (round 2: flat discs that read as stains)
		local puffC = floorC:Lerp(dustC, 0.5)
		for i = 1, 7 do
			local ang = (i / 7) * math.pi * 2 + math.random() * 0.5
			local da = ctx.att(p, CFrame.new(math.cos(ang) * S * 0.7, 0.4, math.sin(ang) * S * 0.7))
			ctx.em(da, with(ONE4, { Texture = TEX.dust, EmissionDirection = E.NormalId.Top, SpreadAngle = Vector2.new(30, 30), Speed = NR(3, 5),
				Drag = 3, Lifetime = NR(0.7, 1.1), Size = NS(0, 1.5, 1, 4.5), Rotation = NR(0, 360), RotSpeed = NR(-30, 30),
				Transparency = NS(0, 0.5, 0.3, 0.6, 1, 1), Color = CS(puffC), ZOffset = 0.6, LightInfluence = 1 })):Emit(2)
		end
		-- plates: thin slabs of the floor itself (its colour and material) on radial lines, the outer edge lifted
		-- 25-45 degrees, about half buried, the crack's centre left clear (rounds 2-3: loose boxes dropped round it);
		-- up in 0.06 s, down from 0.45 s, fading over the last part, then removed (no lids left level with the floor)
		local centre = cf.Position
		for i = 1, P.rocks do
			-- uneven: gaps, sizes 0.7-1.3, turned +-20 degrees, tipped 25-50, a few buried deeper (round 4: a fence)
			local ang = (i / P.rocks) * math.pi * 2 + (math.random() - 0.5) * 0.8
			local rr = S * (0.6 + math.random() * 0.25)
			local k = (0.7 + math.random() * 0.6) * (P.rockScale or 1)
			local sz = Vector3.new(2.6 + math.random() * 0.6, 0.6 + math.random() * 0.2, 1.8 + math.random() * 0.6) * k
			local pos = (cf * CFrame.new(math.cos(ang) * rr, 0, math.sin(ang) * rr)).Position
			local th = math.rad(25 + math.random() * 25)
			local face = CFrame.lookAt(pos, pos + (pos - centre).Unit, cf.UpVector) * CFrame.Angles(0, math.rad((math.random() - 0.5) * 40), 0)
			local deep = if math.random() < 0.3 then sz.Z * 0.25 else 0
			local up = face * CFrame.Angles(th, 0, (math.random() - 0.5) * 0.2) * CFrame.new(0, -sz.Y * 0.3, deep)
			local down = up - cf.UpVector * (sz.Z * math.sin(th) + sz.Y + 0.3)
			local r = ctx.rock(down, sz, floorC)
			r.Material = E.Material.Concrete; r.Reflectance = 0
			ctx.tween(r, 0.06, { CFrame = up }, E.EasingStyle.Quad, E.EasingDirection.Out) -- (Back overshot: plates hung clear, round 5)
			ctx.after(0.45, function()
				ctx.tween(r, 0.4, { CFrame = down }, E.EasingStyle.Quad, E.EasingDirection.In)
			end)
			ctx.after(0.73, function() ctx.tween(r, 0.12, { Transparency = 1 }) end)
			ctx.after(0.9, function() r:Destroy() end)
		end
	end,
}

FX.wave = {
	ground = true, D = 40, cols = 3, ages = { 0.05, 0.15, 0.25, 0.35, 0.5, 0.8 },
	P = { steps = 8, len = 3.4, gap = 0.05, yaw = 55, hold = 0.1, spread = 2.6 },
	fire = function(cf, ctx, P, bg)
		local floorC, _, dustC = shades(bg)
		local puffC = floorC:Lerp(dustC, 0.5)
		local n, len = P.steps, P.len
		-- turned off the camera's axis (P.yaw) so the pairs' inward lean shows (round 1: side-on, the lean was invisible)
		local run = cf * CFrame.Angles(0, math.rad(P.yaw), 0)
		local start = run * CFrame.new(-n * len / 2, 0, 0)
		local function step(i)
			local k = 0.85 + i / n * 0.5 -- the slabs grow along the run
			local at = start * CFrame.new(i * len, 0, 0) -- (a fixed step: round 5, uneven gaps)
			for _, s in { -1, 1 } do
				-- tall slabs (2 along the run, 3 high, 1.5 thick), the floor's colour and material (round 4: tumbling
				-- near-cubes piled up and read as dice)
				local sz = Vector3.new(2.0 + math.random() * 0.4, 3.8 + math.random() * 0.6, 1.6 + math.random() * 0.3) * k * (0.9 + math.random() * 0.2)
				local side = at * CFrame.new(0, 0, s * (P.spread + 0.05 * i) * k)
				-- leaning 25-35 degrees in toward the centre line, +-8 degrees of jitter only, about 30% buried
				local up = side * CFrame.Angles(-s * math.rad(25 + math.random() * 10), math.rad((math.random() - 0.5) * 16), math.rad((math.random() - 0.5) * 16))
					* CFrame.new(0, sz.Y * 0.1, 0) -- (40% buried: round 5, a rock floated)
				local down = up - cf.UpVector * (sz.Y + 0.3)
				-- blocks only, a shade lighter than the floor so faces turned from the light stay grey-brown (round 5: black)
				local r = ctx.rock(down, sz, floorC:Lerp(rgb(255, 255, 255), 0.12))
				r.Material = E.Material.Concrete; r.Reflectance = 0
				ctx.tween(r, 0.06, { CFrame = up }, E.EasingStyle.Back, E.EasingDirection.Out)
				-- each pair goes back down fast and is removed, so only the front 3-4 pairs stand (round 2: 8 up at once)
				ctx.after(0.06 + P.hold + math.random() * 0.03, function()
					ctx.tween(r, 0.14, { CFrame = down }, E.EasingStyle.Quad, E.EasingDirection.In)
					ctx.after(0.15, function() r:Destroy() end)
				end)
			end
			local pp = ctx.part(at)
			local a = ctx.att(pp, CFrame.new(0, 0.5, 0))
			ctx.em(a, with(ONE4, { Texture = TEX.dust, EmissionDirection = E.NormalId.Top, SpreadAngle = Vector2.new(50, 50), Speed = NR(4, 8),
				Drag = 2, Lifetime = NR(0.4, 0.6), Size = NS(0, 1.0 * k, 1, 3.2 * k), Rotation = NR(0, 360), RotSpeed = NR(-40, 40),
				Transparency = NS(0, 0.5, 0.4, 0.62, 1, 1), Color = CS(puffC), ZOffset = 0.4, LightInfluence = 1 })):Emit(6)
			ctx.em(a, with(HOLD2, { Texture = TEX.chips, SpreadAngle = Vector2.new(55, 55), Speed = NR(12, 22), Drag = 1,
				Acceleration = -cf.UpVector * 60, Lifetime = NR(0.2, 0.3), Size = NSE({ { 0, 0.3, 0.12 }, { 1, 0.1 } }),
				Transparency = NS(0, 0, 0.75, 0, 1, 1), Rotation = NR(0, 360), RotSpeed = NR(-300, 300), Color = CS(floorC), ZOffset = 0.5,
				LightInfluence = 1 })):Emit(3)
		end
		step(0) -- the first pair on the frame of the hit (round 4: nothing at 0.05 s)
		for i = 1, n - 1 do
			ctx.after(i * P.gap, function() step(i) end)
		end
	end,
}

FX.hit = {
	D = 12, cols = 6, ages = { 0.02, 0.04, 0.07, 0.15, 0.25, 0.4 },
	P = { col = rgb(255, 170, 80), sparks = 12, specks = 3, squash = 1.2 },
	fire = function(cf, ctx, P)
		local col = P.col
		local p = ctx.part(cf)
		local a = ctx.att(p)
		-- 1. the burst: the soft uneven hit star, popping open in 0.03 s and gone by 0.06 ("if you can make out the
		-- shape, it's lasting too long"). Round 1: the Fx 16-point star held its size and read as clip art.
		ctx.em(a, with(ONE4, { Texture = TEX.hitstar, Lifetime = NR(0.06), Size = NS(0, 0.3, 0.5, 1.4, 1, 1.6), Rotation = NR(0, 360),
			Transparency = NS(0, 0, 0.5, 0.25, 1, 1), LightEmission = 1, Brightness = 3, Color = CS(rgb(255, 240, 215)), ZOffset = 1 })):Emit(1)
		-- 2. the reverse copy: big to nothing in 0.05 s, warm
		ctx.em(a, with(ONE4, { Texture = TEX.hitstar, Lifetime = NR(0.05), Size = NS(0, 2.0, 1, 0), Rotation = NR(0, 360),
			Transparency = NS(0, 0.3, 1, 0.8), LightEmission = 1, Brightness = 2, Color = CS(rgb(255, 196, 120)), ZOffset = 0.9 })):Emit(1)
		-- 3. a hot soft core under it (the orb), gone fast
		ctx.em(a, { Texture = TEX.orb, Lifetime = NR(0.05), Size = NS(0, 0.9, 1, 1.3), Transparency = NS(0, 0, 0.7, 1, 1, 1),
			LightEmission = 1, Brightness = 2.5, Color = CS(rgb(255, 228, 190)), ZOffset = 0.95 }):Emit(1)
		-- 4. streak sparks: thin, on top of the flash from the first frame, fast, heavy drag, white-hot to orange
		-- (the spark picture is drawn across: VelocityParallel needs Rotation 90 or every spark flies side-on, a ring of dashes)
		ctx.em(a, { Texture = TEX.spark, Orientation = ALONG, Rotation = NR(90), SpreadAngle = Vector2.new(180, 180), Speed = NR(15, 55), Drag = 5,
			Acceleration = Vector3.new(0, -25, 0), Lifetime = NR(0.12, 0.3), Size = NS(0, 0.34, 1, 0.06), LightEmission = 1,
			Brightness = 2.5, Color = CS(0, rgb(255, 214, 150), 1, rgb(255, 140, 60)), ZOffset = 1.2 }):Emit(P.sparks)
		-- 5. a few specks that twinkle, a beat later
		ctx.after(0.06, function()
			ctx.em(a, { Texture = TEX.sparkle, SpreadAngle = Vector2.new(180, 180), Speed = NR(8, 16), Drag = 5, Lifetime = NR(0.25, 0.35),
				Size = NSE({ { 0, 0 }, { 0.15, 0.22, 0.04 }, { 0.35, 0.08 }, { 0.6, 0.18, 0.04 }, { 1, 0 } }), Rotation = NR(0, 360),
				LightEmission = 1, Brightness = 2, Color = CS(rgb(255, 236, 205)), ZOffset = 0.6 }):Emit(P.specks)
		end)
		-- (no ring: in round 2 it still read as a bubble; the flash and the light carry the pop)
		-- 7. a pinch of light
		local l = ctx.light(p, col, 4, 9)
		ctx.tween(l, 0.14, { Brightness = 0 })
	end,
}

FX.slash = {
	D = 26, cols = 3, ages = { 0.03, 0.06, 0.1, 0.16, 0.25, 0.4 },
	P = { r = 4.2, tint = rgb(150, 206, 255), dark = rgb(40, 55, 70), roll0 = 75, roll1 = -25, swing = 0.12, fade = 0.18,
		width = 2.2, flip = false, specks = true },
	fire = function(cf, ctx, P)
		local r = P.r
		local holder = ctx.part(cf * CFrame.Angles(0, 0, math.rad(P.roll0)))
		-- the semicircle: the tip (tail, where the swing began) on top, the head below; the curve bulges to +X.
		-- P.flip swaps the beam's direction, so the strip's top row (its hard edge) changes side
		local function ends(k)
			if P.flip then
				local head = ctx.att(holder, CFrame.new(0, -r * k, 0))
				local tail = ctx.att(holder, CFrame.new(0, r * k, 0) * CFrame.Angles(0, math.pi, 0))
				return head, tail
			end
			local tail = ctx.att(holder, CFrame.new(0, r * k, 0))
			local head = ctx.att(holder, CFrame.new(0, -r * k, 0) * CFrame.Angles(0, math.pi, 0))
			return tail, head
		end
		local function seq(...) -- keypoints from the tail (0) to the head (1)
			local a = { ... }
			local k = {}
			for i = 1, #a, 2 do
				table.insert(k, NumberSequenceKeypoint.new(if P.flip then 1 - a[i] else a[i], a[i + 1]))
			end
			table.sort(k, function(x, y) return x.Time < y.Time end)
			return NumberSequence.new(k)
		end
		local function layer(k, props, w)
			local a0, a1 = ends(k)
			local b = ctx.beam(a0, a1, props)
			b.CurveSize0 = r * k * 4 / 3; b.CurveSize1 = r * k * 4 / 3; b.Segments = 48
			local w0, w1 = 0, w
			if P.flip then w0, w1 = w, 0 end
			b.Width0 = w0 * 0.15; b.Width1 = w1 * 0.15
			ctx.tween(b, P.swing * 0.8, { Width0 = w0, Width1 = w1 })
			ctx.after(P.swing, function()
				ctx.tween(b, P.fade, { Width0 = 0, Width1 = 0 }, E.EasingStyle.Quad, E.EasingDirection.In)
			end)
			return b
		end
		-- the tail fades in; the leading third (the head) stays solid, cut only at the very end (round 1: cut at both
		-- ends, it read as a crescent moon, not a cut)
		local cut = seq(0, 1, 0.3, 0.4, 0.55, 0, 0.97, 0, 1, 0.3)
		layer(1, { Texture = TEX.strip, Color = CS(P.dark), LightEmission = 0, Transparency = seq(0, 1, 0.3, 0.55, 0.55, 0.3, 0.97, 0.3, 1, 0.5),
			ZOffset = 0 }, P.width * 1.15)
		layer(1, { Texture = TEX.strip, Color = CS(P.tint), LightEmission = 0.6, Brightness = 1.6, Transparency = cut, ZOffset = 0.001 }, P.width)
		-- the core: a third of the width, not a broad white band
		layer(1.02, { Texture = TEX.tracer, Color = CS(rgb(255, 255, 255)), LightEmission = 1, Brightness = 2.2,
			Transparency = seq(0, 1, 0.45, 0.35, 0.7, 0, 0.96, 0, 1, 0.5), ZOffset = 0.002 }, P.width * 0.22)
		layer(1, { Texture = TEX.strip, Color = CS(P.tint), LightEmission = 1, Brightness = 1,
			Transparency = seq(0, 1, 0.4, 0.9, 0.8, 0.86, 1, 0.92), ZOffset = -0.001 }, P.width * 1.9)
		-- break-away arcs: thinner, on circles of their own (same centre), short, cut at other places
		layer(1.13, { Texture = TEX.strip, Color = CS(P.tint), LightEmission = 1, Brightness = 1.4,
			Transparency = seq(0, 1, 0.5, 1, 0.62, 0.2, 0.8, 0.3, 0.86, 1, 1, 1), ZOffset = 0.003 }, 0.28)
		layer(0.88, { Texture = TEX.strip, Color = CS(P.tint), LightEmission = 1, Brightness = 1.4,
			Transparency = seq(0, 1, 0.44, 1, 0.5, 0.3, 0.6, 0.4, 0.66, 1, 1, 1), ZOffset = 0.003 }, 0.18)
		-- the swing: the whole holder turns
		ctx.tween(holder, P.swing, { CFrame = cf * CFrame.Angles(0, 0, math.rad(P.roll1)) })
		-- specks along the arc
		if P.specks then
			ctx.after(0.03, function()
				-- 3-4 specks a little bigger, drifting on along the swing (round 1: lone dots)
				for _, d in { -50, -5, 40 } do
					local th = math.rad(d)
					local sa = ctx.att(holder, CFrame.new(r * math.cos(th), r * math.sin(th), 0) * CFrame.Angles(0, 0, th))
					ctx.em(sa, { Texture = TEX.sparkle, EmissionDirection = E.NormalId.Bottom, SpreadAngle = Vector2.new(25, 25),
						Speed = NR(4, 9), Drag = 3, Lifetime = NR(0.22, 0.32),
						Size = NSE({ { 0, 0 }, { 0.15, 0.3, 0.05 }, { 0.45, 0.12 }, { 0.65, 0.26, 0.04 }, { 1, 0 } }), Rotation = NR(0, 360),
						LightEmission = 1, Brightness = 2, Color = CS(0, rgb(255, 255, 255), 1, P.tint), ZOffset = 0.5 }):Emit(1)
				end
			end)
		end
	end,
}

FX.beam = {
	D = 30, cols = 3, ages = { 0.03, 0.07, 0.14, 0.3, 0.6, 1.0 },
	P = { len = 13, col = rgb(120, 214, 255) },
	fire = function(cf, ctx, P)
		local len, col = P.len, P.col
		local p = ctx.part(cf)
		local a0 = ctx.att(p, CFrame.new(-len / 2, 0, 0))
		local a1 = ctx.att(p, CFrame.new(len / 2, 0, 0))
		local ends = NS(0, 0.5, 0.05, 0, 0.95, 0, 1, 0.35)
		local function strand(props, w, now)
			local b = ctx.beam(a0, a1, props)
			-- (Segments 1 evaluates Transparency at the two ends only: a glow fading out at both ends drew nothing)
			b.Segments = 20; b.Width0 = if now then w else 0; b.Width1 = b.Width0
			if not now then ctx.tween(b, 0.04, { Width0 = w, Width1 = w }, E.EasingStyle.Back, E.EasingDirection.Out) end
			return b
		end
		-- two strands, different lengths and opposite speeds (round 2: one even coil read as a spring)
		strand({ Texture = TEX.energy, TextureMode = E.TextureMode.Wrap, TextureLength = 5.5, TextureSpeed = 3, LightEmission = 1,
			Brightness = 1.5, Color = CS(col), Transparency = NS(0, 1, 0.06, 0.1, 0.94, 0.1, 1, 1), ZOffset = 0.01 }, 1.9)
		strand({ Texture = TEX.energy, TextureMode = E.TextureMode.Wrap, TextureLength = 3, TextureSpeed = -1.3, LightEmission = 1,
			Brightness = 1.2, Color = CS(col), Transparency = NS(0, 1, 0.08, 0.3, 0.92, 0.3, 1, 1), ZOffset = 0.01 }, 1.5)
		-- the wide glow copy: a band soft to alpha 0 at both edges, stretched once (round 1: the strand texture made a box)
		strand({ Texture = TEX.glow, TextureMode = E.TextureMode.Stretch, TextureLength = 1, TextureSpeed = 0, LightEmission = 1,
			Brightness = 1.2, Color = CS(col), Transparency = NS(0, 1, 0.05, 0.45, 0.95, 0.45, 1, 1), ZOffset = 0 }, 3.4)
		strand({ Texture = TEX.tracer, LightEmission = 1, Brightness = 3, Color = CS(rgb(235, 250, 255)), Transparency = ends,
			ZOffset = 0.02 }, 0.18, true) -- the core is there on frame 1
		local soft = Color3.fromRGB(200, 240, 255)
		-- the source boils: soft orbs re-emitted fast, spinning; one at once so it is there from the first frame
		local boil = ctx.em(a0, { Texture = TEX.orb, Enabled = true, Rate = 20, Lifetime = NR(0.15, 0.25), Size = NS(0, 0.8, 1, 1.4),
			Rotation = NR(0, 360), RotSpeed = NR(-200, 200), Transparency = NS(0, 0.5, 1, 1), LightEmission = 1, Brightness = 1.2,
			Color = CS(0, rgb(225, 245, 255), 1, rgb(110, 200, 255)), ZOffset = 1 })
		boil:Emit(1)
		-- the start burst: one big soft pulse pulled back in (4 -> 1.5 in 0.12 s), no bubbles
		ctx.em(a0, { Texture = TEX.orb, Lifetime = NR(0.12), Size = NS(0, 4, 1, 1.5), Transparency = NS(0, 0.25, 1, 1),
			LightEmission = 1, Brightness = 2, Color = CS(soft), ZOffset = 0.9 }):Emit(1)
		-- streaks racing along it, thin and cyan-white
		ctx.em(a0, { Texture = TEX.streak, Orientation = ALONG, Rotation = NR(90), EmissionDirection = E.NormalId.Right, Enabled = true, Rate = 25,
			SpreadAngle = Vector2.new(5, 5), Speed = NR(55, 80), Lifetime = NR(0.1, 0.16), Size = NS(0, 0.15, 1, 0.08), LightEmission = 1,
			Brightness = 2, Color = CS(0, rgb(240, 252, 255), 1, col), Transparency = NS(0, 0.2, 1, 1), ZOffset = 0.6 })
		-- sparks of energy all along it, from a box the length of the beam (round 4: streaks only showed near the end)
		local along = ctx.part(cf, Vector3.new(len * 0.9, 0.2, 0.2))
		ctx.em(along, { Texture = TEX.streak, Orientation = ALONG, Rotation = NR(90), EmissionDirection = E.NormalId.Right, Enabled = true,
			Rate = 35, Speed = NR(6, 10), Lifetime = NR(0.15, 0.3), Size = NS(0, 0.3, 1, 0.1), LightEmission = 1, Brightness = 3,
			Color = CS(0, rgb(240, 252, 255), 1, col), Transparency = NS(0, 0.15, 1, 1), ZOffset = 0.6 })
		-- the far end: a smaller orb (0.6x) and a few cyan-white splash streaks back off what it hits
		ctx.em(a1, { Texture = TEX.streak, Orientation = ALONG, Rotation = NR(90), EmissionDirection = E.NormalId.Left, Enabled = true, Rate = 20,
			SpreadAngle = Vector2.new(60, 60), Speed = NR(18, 30), Drag = 4, Acceleration = Vector3.new(0, -30, 0), Lifetime = NR(0.12, 0.22),
			Size = NS(0, 0.3, 1, 0.06), LightEmission = 1, Brightness = 2.5, Color = CS(0, rgb(240, 252, 255), 1, col), ZOffset = 0.6 })
		local hitEnd = ctx.em(a1, { Texture = TEX.orb, Enabled = true, Rate = 20, Lifetime = NR(0.12, 0.2), Size = NS(0, 0.45, 1, 0.8),
			Rotation = NR(0, 360), RotSpeed = NR(-200, 200), Transparency = NS(0, 0.5, 1, 1), LightEmission = 1, Brightness = 1.2,
			Color = CS(0, rgb(225, 245, 255), 1, rgb(110, 200, 255)), ZOffset = 1 })
		hitEnd:Emit(1)
		ctx.light(a0, col, 3, 10)
		ctx.light(a1, col, 3.5, 10)
	end,
}

-- ---------------------------------------------------------------- the four-layer test (11 Dec)
-- A method the owner sent (a TikTok tip): draw an effect as four WHITE 16-frame sheets (a soft glow, a rim, a mid, a
-- hard core), put four emitters on one attachment, tint each in game and Emit all four on the same frame, so one white
-- set serves every skin colour. Sheets: tools/roblox/vfx/tutorials/layer4_tex.py. Compared here with the live gun pop
-- (Fx popAt) and the live Star Drover hit (Fx setImpact "ring"), rebuilt from Fx's numbers (S = 3).
local L4 = {
	glow = "rbxassetid://78880938428459", rim = "rbxassetid://86825483309167",
	mid = "rbxassetid://127526472096496", core = "rbxassetid://113574058716435",
}
L.L4 = L4
local L4TINT = { -- glow, rim, mid, core
	warm = { rgb(255, 120, 50), rgb(255, 196, 120), rgb(255, 236, 205), rgb(255, 255, 255) },
	teal = { rgb(30, 150, 170), rgb(110, 235, 235), rgb(214, 255, 250), rgb(255, 255, 255) },
	gold = { rgb(210, 150, 50), rgb(255, 214, 130), rgb(255, 236, 180), rgb(255, 255, 255) },
}
L.L4TINT = L4TINT
local L4AGES = { 0.02, 0.05, 0.09, 0.14, 0.2, 0.28 }
local function sheet(ctx, a, tex, size, life, props)
	local e = ctx.em(a, with({ Texture = tex, FlipbookLayout = E.ParticleFlipbookLayout.Grid4x4,
		FlipbookMode = E.ParticleFlipbookMode.OneShot, Lifetime = NR(life), Size = NS(size) }, props or {}))
	pcall(function() (e :: any).FlipbookBlendFrames = false end)
	return e
end
-- the stack as first shot: one attachment, the four layers on the same frame, glow/rim/mid additive, core mostly lit
FX.l4 = { D = 12, cols = 6, ages = L4AGES, P = { tint = "warm", s = 1, life = 0.26 },
	fire = function(cf, ctx, P)
		local T, s, life = L4TINT[P.tint] or P.tint, P.s, P.life
		local a = ctx.att(ctx.part(cf))
		local r = math.random(0, 359)
		local spec = { -- texture, size, LightEmission, Brightness, ZOffset, turn
			{ L4.glow, 1.6, 1, 1.5, 0, 0 }, { L4.rim, 1.4, 1, 2, 0.1, 0 }, { L4.mid, 1.7, 0.8, 2, 0.2, 40 }, { L4.core, 0.8, 0.3, 3, 0.3, 0 },
		}
		for i, q in spec do
			sheet(ctx, a, q[1], q[2] * s, life, { LightEmission = q[3], Brightness = q[4], ZOffset = q[5],
				Rotation = NR(r + q[6]), Color = CS(T[i]) }):Emit(1)
		end
	end,
}
-- Refine round for SPECIAL-SKIN hits (main, 11 Dec; the first stack lost to the live pop 4-7 but beat the live Star
-- Drover hit 6-5). The critic's notes: the spiked rim + thin ring read as a reticle and hung on 230 ms; additive tints
-- went white, muddy brown (warm) or cream (gold). So: about 110 ms, no ring (a broken shard burst instead), the rim's
-- spikes as real sparks off the surface, and a row per skin with its own colour, Brightness and LightEmission per layer.
local L4S = "rbxassetid://103098827528402" -- layer4_tex.py l4_shards.png: 9 uneven streaks thrown outward, no ring
L.L4S = L4S
local L4SKIN = { -- layer = { colour, Brightness, LightEmission }; spark = { hot, cool, Brightness, LightEmission }
	teal = { glow = { rgb(30, 150, 170), 1.5, 1 }, shards = { rgb(110, 235, 235), 2, 1 }, core = { rgb(225, 255, 252), 2.5, 0.6 },
		spark = { rgb(214, 255, 250), rgb(110, 235, 235), 3, 1 } },
	warm = { glow = { rgb(255, 110, 40), 1.2, 1 }, shards = { rgb(255, 180, 90), 1.6, 0.8 }, core = { rgb(255, 240, 215), 2, 0.5 },
		spark = { rgb(255, 230, 190), rgb(255, 140, 60), 2.5, 1 } },
	gold = { glow = { rgb(220, 150, 40), 1, 0.8 }, shards = { rgb(255, 200, 90), 1.3, 0.5 }, core = { rgb(255, 240, 200), 1.6, 0.4 },
		spark = { rgb(255, 236, 170), rgb(230, 170, 60), 2, 0.7 } },
}
L.L4SKIN = L4SKIN
FX.l4s = { D = 12, cols = 6, ages = { 0.015, 0.03, 0.05, 0.07, 0.09, 0.11 }, P = { tint = "teal", s = 1, life = 0.11, sparks = 6 },
	fire = function(cf, ctx, P)
		local T, s, life = L4SKIN[P.tint] or P.tint, P.s, P.life
		local a = ctx.att(ctx.part(cf))
		local r = math.random(0, 359)
		-- 1. glow: wide and soft, gone by 60% of the life (a dim tail read as a coin)
		sheet(ctx, a, L4.glow, 1.4 * s, life, { Color = CS(T.glow[1]), Brightness = T.glow[2], LightEmission = T.glow[3],
			Transparency = NS(0, 0, 0.5, 0.35, 1, 1), Rotation = NR(r) }):Emit(1)
		-- 2. shards: the broken burst thrown outward (in place of the spiked rim and the thin ring)
		sheet(ctx, a, L4S, 1.6 * s, life, { Color = CS(T.shards[1]), Brightness = T.shards[2], LightEmission = T.shards[3],
			Rotation = NR(r + math.random(0, 40)), ZOffset = 0.1 }):Emit(1)
		-- 3. core: the small hot centre, gone by half the life
		sheet(ctx, a, L4.core, 0.7 * s, life, { Color = CS(T.core[1]), Brightness = T.core[2], LightEmission = T.core[3],
			Rotation = NR(r), ZOffset = 0.3 }):Emit(1)
		-- 4. the rim's spikes as real sparks off the surface: along the normal (Back = toward the shooter here), splayed,
		-- heavy drag (the spark picture is drawn across: Rotation 90 with VelocityParallel)
		local sp = T.spark
		ctx.em(a, { Texture = TEX.spark, Orientation = ALONG, Rotation = NR(90), EmissionDirection = E.NormalId.Back,
			SpreadAngle = Vector2.new(70, 70), Speed = NR(10, 22), Drag = 8, Lifetime = NR(0.08, 0.14), Size = NS(0, 0.26 * s, 1, 0.04),
			LightEmission = sp[4], Brightness = sp[3], Color = CS(0, sp[1], 1, sp[2]), ZOffset = 0.2 }):Emit(P.sparks)
	end,
}
-- the live gun pop (Fx popAt): the painted anime pop, one emitter, 0.32 s, size 0.5 S
FX.livepop = { D = 12, cols = 6, ages = L4AGES, P = {}, fire = function(cf, ctx, P)
	local a = ctx.att(ctx.part(cf))
	sheet(ctx, a, "rbxassetid://117121815346472", 1.3, 0.32, { LightEmission = 0, Rotation = NR(math.random(-20, 20)) }):Emit(1)
end }
-- the live Star Drover hit (Fx setImpact "ring"): a teal ring flat on the wall, a teal glow, thin teal sparks
FX.livering = { D = 12, cols = 6, ages = L4AGES, P = {}, fire = function(cf, ctx, P)
	local col = rgb(110, 235, 235)
	local a = ctx.att(ctx.part(cf))
	ctx.em(a, { Texture = TEX.shock, Orientation = E.ParticleOrientation.VelocityPerpendicular, EmissionDirection = E.NormalId.Back,
		Speed = NR(0.01), Lifetime = NR(0.24), Size = NS(0, 0.24, 1, 1.95), Transparency = NS(0, 0.1, 1, 1), LightEmission = 1,
		Brightness = 2, Color = CS(col) }):Emit(1)
	ctx.em(a, { Texture = "rbxassetid://107753175681578", Lifetime = NR(0.14), Size = NS(0, 0.5, 0.3, 0.84, 1, 0.34),
		Transparency = NS(0, 0.1, 1, 1), LightEmission = 1, Brightness = 2, Color = CS(col) }):Emit(1)
	ctx.em(a, { Texture = TEX.spark, Orientation = E.ParticleOrientation.VelocityParallel, EmissionDirection = E.NormalId.Back,
		SpreadAngle = Vector2.new(55, 55), Speed = NR(3, 7.8), Drag = 2, Lifetime = NR(0.1, 0.3), Size = NS(0, 0.36, 1, 0.03),
		LightEmission = 1, Brightness = 3, Color = CS(0, rgb(214, 255, 250), 1, col) }):Emit(4)
end }

-- ---------------------------------------------------------------- the stage
local hidden = {}
-- the stage sits high above the player, where the hub's indoor Lighting (Brightness 0, contrast grading, bloom, depth
-- of field) turns floors and dark layers black: light it plainly while shooting, on this client only, and put it back
local lit = nil
local function plainLight()
	if lit then return end
	local Lg = game:GetService("Lighting")
	lit = { fx = {}, props = {} }
	for _, d in Lg:GetChildren() do
		if d:IsA("PostEffect") and d.Enabled then d.Enabled = false; table.insert(lit.fx, d) end
	end
	for _, d in workspace.CurrentCamera:GetChildren() do
		if d:IsA("PostEffect") and d.Enabled then d.Enabled = false; table.insert(lit.fx, d) end
	end
	local want = { Ambient = rgb(110, 110, 110), OutdoorAmbient = rgb(140, 140, 140), Brightness = 2.5, ClockTime = 13.5,
		ExposureCompensation = 0 }
	for k, v in want do
		pcall(function() lit.props[k] = (Lg :: any)[k]; (Lg :: any)[k] = v end)
	end
end
local function restoreLight()
	if not lit then return end
	local Lg = game:GetService("Lighting")
	for _, d in lit.fx do if d.Parent then d.Enabled = true end end
	for k, v in lit.props do pcall(function() (Lg :: any)[k] = v end) end
	lit = nil
end
function L.done()
	pcall(function() RS:UnbindFromRenderStep("TutCam") end)
	local st = workspace:FindFirstChild("TutStage")
	if st then st:Destroy() end
	for g in hidden do if g.Parent then g.Enabled = true end end
	hidden = {}
	restoreLight()
end

function L.shoot(name: string, spec: any?): string
	spec = spec or {}
	local fx = FX[name]
	assert(fx, "no effect " .. tostring(name))
	local P = setmetatable(table.clone(spec.P or {}), { __index = fx.P or {} })
	local AGES = spec.ages or fx.ages
	local D = spec.D or fx.D
	local cols = spec.cols or fx.cols or #AGES
	local rows = math.ceil(#AGES / cols)
	local bg = spec.bg or "grey"
	local me = Players.LocalPlayer
	local cam = workspace.CurrentCamera
	local base = me:GetAttribute("TutBase")
	if typeof(base) ~= "CFrame" then
		local hrp = me.Character and me.Character:FindFirstChild("HumanoidRootPart")
		base = CFrame.new((if hrp then hrp.Position else Vector3.zero) + Vector3.new(0, 900, 0))
		me:SetAttribute("TutBase", base)
	end
	local B = base :: CFrame
	local stage = workspace:FindFirstChild("TutStage") or Instance.new("Folder")
	stage.Name = "TutStage"
	stage.Parent = workspace
	stage:ClearAllChildren()
	local wall = Instance.new("Part")
	wall.Name = "Wall"; wall.Anchored = true; wall.CanCollide = false; wall.CanQuery = false
	wall.Size = Vector3.new(D * 6, D * 4, 1)
	if bg == "grey" then wall.Color = rgb(92, 92, 92); wall.Material = E.Material.Neon
	else wall.Color = rgb(18, 19, 23); wall.Material = E.Material.SmoothPlastic end
	wall.CFrame = B * CFrame.new(0, 0, -D * 1.9)
	wall.Parent = stage
	pcall(function() RS:UnbindFromRenderStep("TutCam") end)
	RS:BindToRenderStep("TutCam", E.RenderPriority.Last.Value + 90, function() cam.CFrame = B; cam.FieldOfView = 70 end)
	for _, g in me.PlayerGui:GetChildren() do
		if g:IsA("ScreenGui") and g.Enabled then g.Enabled = false; hidden[g] = true end
	end
	plainLight()
	local W, H = 2.49 * D, 1.4 * D
	local ctx = newCtx(stage)
	local floorC = shades(bg)
	local T = 0
	for _, a in AGES do T = math.max(T, a) end
	T += 0.05
	local t0 = os.clock()
	for k, age in AGES do
		local c = (k - 1) % cols + 1
		local r = (k - 1) // cols + 1
		local x = (c - (cols + 1) / 2) * (W / cols)
		local y = if rows == 1 then 0 else ((rows + 1) / 2 - r) * (H * 0.46)
		local pos = (B * CFrame.new(x, y, -D)).Position
		local cf
		if fx.ground then
			-- the floor seen from 35 degrees above (a row above the camera's axis is seen from lower down: it tilts more)
			cf = CFrame.new(pos) * CFrame.Angles(math.rad(35) + math.atan(y / D), 0, 0)
			local s = W / cols * 0.96
			local tile = ctx.part(cf * CFrame.new(0, -0.25, 0), Vector3.new(s, 0.5, s))
			tile.Transparency = 0; tile.Material = E.Material.Concrete; tile.Color = floorC
		else
			cf = CFrame.new(pos)
		end
		if spec.spin then cf = cf * CFrame.Angles(0, 0, math.rad(spec.spin)) end
		task.delay(math.max(0, T - age), function()
			if not ctx.frozen then fx.fire(cf, ctx, P, bg) end
		end)
	end
	task.wait(math.max(0, T - (os.clock() - t0)))
	ctx.freeze()
	task.wait()
	for _, e in ctx.emitters do e.TimeScale = 0 end
	return ("%s/%s: %d copies, %d emitters, %d beams, %d tweens, froze at T=%.2f (%.3f late)"):format(name, bg, #AGES,
		#ctx.emitters, #ctx.beams, #ctx.tweens, T, os.clock() - t0 - T)
end

-- Real time, for clips (start video_capture first): two effects side by side, fired on the same frame every gap s.
--   L.duel({ { left = { "livering" }, right = { "l4s", { tint = "teal" } }, n = 6 }, ... }, { bg = "dark", gap = 0.5 })
-- A row may leave out left or right. Blocks until the last fire; L.done() clears it.
function L.duel(rows, spec)
	spec = spec or {}
	local bg = spec.bg or "dark"
	L.shoot("hit", { bg = bg, ages = {} }) -- the wall, camera hold and plain light only
	local stage = workspace:FindFirstChild("TutStage")
	local B = Players.LocalPlayer:GetAttribute("TutBase") :: CFrame
	local D, sep = spec.D or 12, spec.sep or 4.5
	local ctx = newCtx(stage)
	local n = 0
	task.wait(spec.lead or 0.4)
	for _, row in rows do
		for _ = 1, row.n or 6 do
			for _, q in { { -1, row.left }, { 1, row.right } } do
				local s = q[2]
				if s then
					local fx = FX[s[1]]
					local P = setmetatable(table.clone(s[2] or {}), { __index = fx.P or {} })
					fx.fire(CFrame.new((B * CFrame.new(q[1] * sep, 0, -D)).Position), ctx, P, bg)
					n += 1
				end
			end
			task.wait(spec.gap or 0.5)
		end
	end
	task.wait(spec.tail or 0.4)
	return ("duel/%s: %d fires, %d emitters"):format(bg, n, #ctx.emitters)
end

return L
