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
--   crack  Jam Pro's ground crack + TerKungTH's stomp order: the crack (barely growing), heat in the cracks, a flat
--          ring, a flash, chips, a radial dust ring, slabs pushed up and sunk again
--   wave   Develuper's directional rock wave: pairs of slabs stepping out along the attack, rolled inward
--   hit    Twist VFX's impact flash + Meta Bella's sparks: a 0.06 s star, a reverse pop, a squashed flare, streak
--          sparks with heavy drag, twinkling specks, a ring, a pinch of light
--   slash  Twist VFX's beam crescent: a semicircle of layered FaceCamera Beams (CurveSize = 2/3 of the diameter), tail
--          Width 0, ends cut by transparency, thin break-away arcs, all on one holder turned through the swing
--   beam   Jam Pro's beam: a scrolling strand + a wide glow copy + a hot core, a boiling source, a start burst along
--          the beam (fade in, random spin, one copy pulled back), streaks, splashes at the end, lights at both ends
local TS = game:GetService("TweenService")
local RS = game:GetService("RunService")
local Players = game:GetService("Players")
local E = Enum

local L = {}

local TEX = {
	crack = "rbxassetid://125319403983798", -- tut_tex.py
	energy = "rbxassetid://85269062755734", -- tut_tex.py (length along u)
	strip = "rbxassetid://111782878534395", -- tut_tex.py (length along u, the outer edge on the top row)
	flash = "rbxassetid://111717218327603", -- Fx: the 16-point star, 4 drawings (2x2)
	hitstar = "rbxassetid://123343427727495", -- the practice loop's hit star (4x4)
	spark = "rbxassetid://73042129135061", -- Fx: a streak along its flight (Size = width x 3.4 x 0.5)
	streak = "rbxassetid://127914373549121", -- Fx: a soft white streak
	sparkle = "rbxassetid://118739981349944", -- Fx: four points
	shock = "rbxassetid://136567724057402", -- Fx: the blast's ring
	chips = "rbxassetid://81145557543325", -- Fx: 4 flakes (2x2)
	dust = "rbxassetid://123624708348895", -- Fx: the impact puff, 16 frames (4x4)
	tracer = "rbxassetid://72229869149513", -- Fx: a Beam core (u along the beam)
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
	function ctx.rock(cf, size, color)
		local r = Instance.new("Part")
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
	ground = true, D = 30, cols = 6, ages = { 0.05, 0.12, 0.25, 0.45, 0.8, 1.4 },
	P = { size = 4.6, life = 1.7, glow = true, rocks = 7, chips = 12, dust = 8, crackC = rgb(70, 66, 62) },
	fire = function(cf, ctx, P, bg)
		local S = P.size
		local _, slabC, dustC = shades(bg)
		local p = ctx.part(cf)
		local a = ctx.att(p, CFrame.new(0, 0.08, 0)) -- (a hair above the floor: ZOffset on flat pieces clips them through it)
		local rot = math.random(0, 359)
		local grow = NS(0, S * 0.93, 0.08, S * 0.99, 1, S) -- (the longer it lives, the less it may grow)
		-- the crack, lying on the floor
		ctx.em(a, { Texture = TEX.crack, Orientation = FLAT, Lifetime = NR(P.life), Size = grow, Rotation = NR(rot),
			Transparency = NS(0, 0.4, 0.03, 0, 0.6, 0, 1, 1), Color = CS(P.crackC) }):Emit(1)
		-- Jam Pro's second layer: bigger, much fainter, turned 180 so the cracks don't line up
		ctx.em(a, { Texture = TEX.crack, Orientation = FLAT, Lifetime = NR(P.life * 1.1), Size = NS(0, S * 1.16, 1, S * 1.2),
			Rotation = NR(rot + 180), Transparency = NS(0, 1, 0.05, 0.72, 0.6, 0.72, 1, 1), Color = CS(P.crackC) }):Emit(1)
		-- the heat in the cracks: the same particle, same life and growth, gone by a third of it
		if P.glow then
			ctx.em(a, { Texture = TEX.crack, Orientation = FLAT, Lifetime = NR(P.life), Size = grow, Rotation = NR(rot),
				LightEmission = 1, Brightness = 3, Transparency = NS(0, 0, 0.08, 0.3, 0.3, 1, 1, 1),
				Color = CS(0, rgb(255, 214, 150), 0.12, rgb(255, 128, 48), 1, rgb(160, 40, 10)) }):Emit(1)
		end
		-- the flat ring racing out
		ctx.em(a, { Texture = TEX.shock, Orientation = FLAT, Lifetime = NR(0.28), Size = NS(0, S * 0.3, 0.35, S * 1.1, 1, S * 1.45),
			Rotation = NR(0, 360), LightEmission = 0.4, Transparency = NS(0, 0.15, 0.5, 0.55, 1, 1), Color = CS(rgb(236, 228, 214)) }):Emit(1)
		-- the flash, and chips thrown up off the floor
		local fa = ctx.att(p, CFrame.new(0, 0.6, 0))
		ctx.em(fa, with(HOLD2, { Texture = TEX.flash, Lifetime = NR(0.07), Size = NS(0, 1.2, 1, 3.2), Rotation = NR(0, 360),
			Transparency = NS(0, 0, 1, 1), LightEmission = 1, Brightness = 2, Color = CS(rgb(255, 232, 196)), ZOffset = 2 })):Emit(1)
		ctx.em(fa, with(HOLD2, { Texture = TEX.chips, SpreadAngle = Vector2.new(38, 38), Speed = NR(18, 30), Drag = 1.2,
			Acceleration = -cf.UpVector * 80, Lifetime = NR(0.55, 0.9), Size = NS(0, 0.3, 0.8, 0.24, 1, 0), Rotation = NR(0, 360),
			RotSpeed = NR(-420, 420), Color = CS(slabC), ZOffset = 0.5 })):Emit(P.chips)
		-- the dust ring: puffs sent out flat along the floor
		for i = 1, P.dust do
			local ang = (i / P.dust) * math.pi * 2 + math.random() * 0.4
			local da = ctx.att(p, CFrame.new(0, 0.35, 0) * CFrame.Angles(0, ang, 0) * CFrame.Angles(0, 0, -math.pi / 2))
			ctx.em(da, with(ONE4, { Texture = TEX.dust, SpreadAngle = Vector2.new(10, 10), Speed = NR(12, 20), Drag = 4,
				Lifetime = NR(0.6, 0.95), Size = NS(0, 0.7, 0.4, 1.5, 1, 1.9), Rotation = NR(0, 360), RotSpeed = NR(-40, 40),
				Transparency = NS(0, 0.5, 0.15, 0.35, 0.6, 0.6, 1, 1), Color = CS(dustC), ZOffset = 0.6 })):Emit(1)
		end
		-- slabs pushed up round the crack, tops leaning out, then sunk again
		for i = 1, P.rocks do
			local ang = (i / P.rocks) * math.pi * 2 + (math.random() - 0.5) * 0.5
			local rr = S * (0.5 + math.random() * 0.25)
			local sz = Vector3.new(0.9 + math.random() * 0.6, 1.2 + math.random() * 0.7, 0.8 + math.random() * 0.5) * (P.rockScale or 1)
			local base = cf * CFrame.Angles(0, ang, 0) * CFrame.new(rr, 0, 0)
			local up = base * CFrame.Angles((math.random() - 0.5) * 0.4, (math.random() - 0.5) * 0.6, -math.rad(22 + math.random() * 22))
				* CFrame.new(0, sz.Y * 0.22, 0)
			local down = up * CFrame.new(0, -sz.Y * 0.95, 0)
			local r = ctx.rock(down, sz, slabC)
			ctx.tween(r, 0.09, { CFrame = up }, E.EasingStyle.Back, E.EasingDirection.Out)
			ctx.after(0.55 + math.random() * 0.2, function()
				ctx.tween(r, 0.5, { CFrame = down, Size = sz * 0.7 }, E.EasingStyle.Quad, E.EasingDirection.In)
			end)
		end
	end,
}

FX.wave = {
	ground = true, D = 40, cols = 3, ages = { 0.05, 0.12, 0.22, 0.35, 0.6, 0.95 },
	P = { steps = 9, len = 2.1, gap = 0.032 },
	fire = function(cf, ctx, P, bg)
		local _, slabC, dustC = shades(bg)
		local n, len = P.steps, P.len
		local start = cf * CFrame.new(-n * len / 2, 0, 0)
		for i = 0, n - 1 do
			ctx.after(i * P.gap, function()
				local k = 0.8 + i / n * 0.6 -- the slabs grow along the run
				local at = start * CFrame.new(i * len + (math.random() - 0.5) * 0.5, 0, 0)
				for _, s in { -1, 1 } do
					local sz = Vector3.new(1.0 + math.random() * 0.5, 1.5 + math.random() * 0.6, 0.9 + math.random() * 0.4) * k
					local side = at * CFrame.new(0, 0, s * (0.55 + 0.05 * i) * k)
					-- rolled inward: the pair lean together, like a real fracture
					local up = side * CFrame.Angles(-s * math.rad(24 + math.random() * 14), (math.random() - 0.5) * 0.5, (math.random() - 0.5) * 0.25)
						* CFrame.new(0, sz.Y * 0.2, 0)
					local down = up * CFrame.new(0, -sz.Y * 0.95, 0)
					local r = ctx.rock(down, sz, slabC)
					ctx.tween(r, 0.08, { CFrame = up }, E.EasingStyle.Back, E.EasingDirection.Out)
					ctx.after(0.32 + i * 0.01, function()
						ctx.tween(r, 0.38, { CFrame = down, Size = sz * 0.65 }, E.EasingStyle.Quad, E.EasingDirection.In)
					end)
				end
				local pp = ctx.part(at)
				local a = ctx.att(pp, CFrame.new(0, 0.4, 0))
				ctx.em(a, with(ONE4, { Texture = TEX.dust, SpreadAngle = Vector2.new(40, 40), Speed = NR(3, 7), Drag = 2,
					Lifetime = NR(0.5, 0.8), Size = NS(0, 0.8 * k, 1, 2.0 * k), Rotation = NR(0, 360),
					Transparency = NS(0, 0.55, 0.3, 0.45, 1, 1), Color = CS(dustC), ZOffset = 0.4 })):Emit(2)
				ctx.em(a, with(HOLD2, { Texture = TEX.chips, SpreadAngle = Vector2.new(30, 30), Speed = NR(12, 20), Drag = 1,
					Acceleration = -cf.UpVector * 70, Lifetime = NR(0.45, 0.7), Size = NS(0, 0.26, 1, 0.1), Rotation = NR(0, 360),
					RotSpeed = NR(-400, 400), Color = CS(slabC), ZOffset = 0.5 })):Emit(2)
			end)
		end
	end,
}

FX.hit = {
	D = 12, cols = 6, ages = { 0.02, 0.05, 0.09, 0.15, 0.25, 0.4 },
	P = { col = rgb(255, 190, 90), sparks = 12, specks = 5, squash = 1.2 },
	fire = function(cf, ctx, P)
		local col = P.col
		local p = ctx.part(cf)
		local a = ctx.att(p)
		-- 1. the star flash: there and gone ("if you can make out the shape, it's lasting too long")
		ctx.em(a, with(HOLD2, { Texture = TEX.flash, Lifetime = NR(0.06), Size = NS(0, 0.7, 1, 1.9), Rotation = NR(0, 360),
			Transparency = NS(0, 0, 0.6, 0.3, 1, 1), LightEmission = 1, Brightness = 3, Color = CS(rgb(255, 248, 232)), ZOffset = 1 })):Emit(1)
		-- 2. the reverse pop: big to small
		ctx.em(a, with(HOLD2, { Texture = TEX.flash, Lifetime = NR(0.1), Size = NS(0, 2.2, 1, 0.2), Rotation = NR(0, 360),
			Transparency = NS(0, 0.35, 1, 0.7), LightEmission = 1, Brightness = 2, Color = CS(col), ZOffset = 0.9 })):Emit(1)
		-- 3. a squashed flare across
		ctx.em(a, with(ONE4, { Texture = TEX.hitstar, Lifetime = NR(0.09), Size = NS(0, 1.2, 1, 2.6), Squash = NS(P.squash),
			Rotation = NR(-15, 15), Transparency = NS(0, 0.1, 1, 1), LightEmission = 1, Brightness = 2, Color = CS(rgb(255, 230, 190)),
			ZOffset = 0.95 })):Emit(1)
		-- 4. streak sparks: fast, heavy drag, a little gravity, white-hot to the tint
		ctx.em(a, { Texture = TEX.spark, Orientation = ALONG, SpreadAngle = Vector2.new(180, 180), Speed = NR(38, 70), Drag = 8,
			Acceleration = Vector3.new(0, -25, 0), Lifetime = NR(0.16, 0.32), Size = NS(0, 0.6, 1, 0.1), LightEmission = 1,
			Brightness = 2.5, Color = CS(0, rgb(255, 242, 210), 1, col), ZOffset = 0.5 }):Emit(P.sparks)
		-- 5. specks that twinkle (two size bumps)
		ctx.em(a, { Texture = TEX.sparkle, SpreadAngle = Vector2.new(180, 180), Speed = NR(10, 22), Drag = 5, Lifetime = NR(0.28, 0.5),
			Size = NSE({ { 0, 0 }, { 0.12, 0.32, 0.06 }, { 0.32, 0.1 }, { 0.55, 0.28, 0.06 }, { 1, 0 } }), Rotation = NR(0, 360),
			LightEmission = 1, Brightness = 2, Color = CS(rgb(255, 238, 200)), ZOffset = 0.6 }):Emit(P.specks)
		-- 6. the ring
		ctx.em(a, { Texture = TEX.shock, Lifetime = NR(0.15), Size = NS(0, 0.3, 0.4, 1.6, 1, 2.1), Rotation = NR(0, 360),
			Transparency = NS(0, 0.25, 1, 1), LightEmission = 1, Color = CS(rgb(255, 236, 206)), ZOffset = 0.8 }):Emit(1)
		-- 7. a pinch of light
		local l = ctx.light(p, col, 4, 9)
		ctx.tween(l, 0.14, { Brightness = 0 })
	end,
}

FX.slash = {
	D = 26, cols = 3, ages = { 0.03, 0.06, 0.1, 0.16, 0.25, 0.4 },
	P = { r = 4.2, tint = rgb(150, 206, 255), dark = rgb(18, 20, 32), roll0 = 75, roll1 = -25, swing = 0.12, fade = 0.2,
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
		local cut = seq(0, 1, 0.3, 0.35, 0.55, 0, 0.92, 0, 1, 0.5) -- the tail fades in, the head is cut a little
		layer(1, { Texture = TEX.strip, Color = CS(P.dark), LightEmission = 0, Transparency = cut, ZOffset = 0 }, P.width * 1.15)
		layer(1, { Texture = TEX.strip, Color = CS(P.tint), LightEmission = 0.6, Brightness = 1.6, Transparency = cut, ZOffset = 0.001 }, P.width)
		layer(1.02, { Texture = TEX.tracer, Color = CS(rgb(255, 255, 255)), LightEmission = 1, Brightness = 3,
			Transparency = seq(0, 1, 0.45, 0.3, 0.7, 0, 0.94, 0, 1, 0.6), ZOffset = 0.002 }, P.width * 0.28)
		layer(1, { Texture = TEX.strip, Color = CS(P.tint), LightEmission = 1, Brightness = 1,
			Transparency = seq(0, 1, 0.4, 0.85, 0.8, 0.78, 1, 0.9), ZOffset = -0.001 }, P.width * 1.9)
		-- break-away arcs: thinner, off the main line, cut at other places
		layer(1.13, { Texture = TEX.strip, Color = CS(P.tint), LightEmission = 1, Brightness = 1.4,
			Transparency = seq(0, 1, 0.5, 1, 0.62, 0.2, 0.8, 0.3, 0.86, 1, 1, 1), ZOffset = 0.003 }, 0.28)
		layer(0.88, { Texture = TEX.strip, Color = CS(P.tint), LightEmission = 1, Brightness = 1.4,
			Transparency = seq(0, 1, 0.3, 1, 0.42, 0.25, 0.58, 0.35, 0.66, 1, 1, 1), ZOffset = 0.003 }, 0.2)
		-- the swing: the whole holder turns
		ctx.tween(holder, P.swing, { CFrame = cf * CFrame.Angles(0, 0, math.rad(P.roll1)) })
		-- specks along the arc
		if P.specks then
			ctx.after(0.03, function()
				for _, d in { -55, -15, 25, 60 } do
					local th = math.rad(d)
					local sa = ctx.att(holder, CFrame.new(r * math.cos(th), r * math.sin(th), 0))
					ctx.em(sa, { Texture = TEX.sparkle, SpreadAngle = Vector2.new(180, 180), Speed = NR(2, 6), Lifetime = NR(0.35, 0.6),
						Size = NSE({ { 0, 0 }, { 0.15, 0.22, 0.05 }, { 0.4, 0.08 }, { 0.6, 0.2, 0.05 }, { 1, 0 } }), Rotation = NR(0, 360),
						LightEmission = 1, Brightness = 2, Color = CS(0, rgb(255, 255, 255), 1, P.tint), ZOffset = 0.5 }):Emit(2)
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
		local function strand(props, w)
			local b = ctx.beam(a0, a1, props)
			b.Segments = 1; b.Width0 = 0; b.Width1 = 0
			ctx.tween(b, 0.08, { Width0 = w, Width1 = w }, E.EasingStyle.Back, E.EasingDirection.Out)
			return b
		end
		strand({ Texture = TEX.energy, TextureMode = E.TextureMode.Wrap, TextureLength = 6, TextureSpeed = 4, LightEmission = 1,
			Brightness = 2, Color = CS(col), Transparency = ends, ZOffset = 0.01 }, 1.3)
		strand({ Texture = TEX.energy, TextureMode = E.TextureMode.Wrap, TextureLength = 9, TextureSpeed = -2.5, LightEmission = 1,
			Brightness = 1.2, Color = CS(col), Transparency = NS(0, 0.85, 0.05, 0.62, 0.95, 0.62, 1, 0.85), ZOffset = 0 }, 3.4)
		strand({ Texture = TEX.tracer, LightEmission = 1, Brightness = 3, Color = CS(rgb(235, 250, 255)), Transparency = ends,
			ZOffset = 0.02 }, 0.32)
		-- the source boils: a flash drawing held at random, re-emitted fast
		ctx.em(a0, with(HOLD2, { Texture = TEX.flash, Enabled = true, Rate = 40, Lifetime = NR(0.14, 0.2), Size = NS(0, 0.9, 1, 1.4),
			Rotation = NR(0, 360), Transparency = NS(0, 0.1, 1, 1), LightEmission = 1, Brightness = 2, Color = CS(col), ZOffset = 1 }))
		-- the start burst along the beam: fades in, random spin; the third copy is pulled back
		local burst = with(ONE4, { Texture = TEX.dust, EmissionDirection = E.NormalId.Right, Lifetime = NR(0.5, 0.7),
			Rotation = NR(-360, 360), RotSpeed = NR(-90, 90), Drag = 2, LightEmission = 1, Brightness = 1.5, Color = CS(col),
			Transparency = NS(0, 1, 0.12, 0.35, 0.6, 0.6, 1, 1), ZOffset = 0.5 })
		ctx.em(a0, with(burst, { SpreadAngle = Vector2.new(35, 35), Speed = NR(20), Size = NS(0, 0.5, 1, 1.2) })):Emit(6)
		ctx.em(a0, with(burst, { SpreadAngle = Vector2.new(70, 70), Speed = NR(14, 18), Size = NS(0, 0.35, 1, 0.8) })):Emit(6)
		ctx.em(a0, with(burst, { SpreadAngle = Vector2.new(20, 20), Speed = NR(30, 40), Acceleration = -cf.RightVector * 200,
			Size = NS(0, 0.4, 1, 0.9) })):Emit(5)
		-- streaks racing along it
		ctx.em(a0, { Texture = TEX.streak, Orientation = ALONG, EmissionDirection = E.NormalId.Right, Enabled = true, Rate = 16,
			SpreadAngle = Vector2.new(4, 4), Speed = NR(55, 85), Lifetime = NR(0.16, 0.24), Size = NS(0, 0.7, 1, 0.3), LightEmission = 1,
			Brightness = 2, Color = CS(0, rgb(240, 252, 255), 1, col), Transparency = NS(0, 0.2, 1, 1), ZOffset = 0.6 })
		-- the far end splashes back off what it hits
		ctx.em(a1, { Texture = TEX.spark, Orientation = ALONG, EmissionDirection = E.NormalId.Left, Enabled = true, Rate = 30,
			SpreadAngle = Vector2.new(70, 70), Speed = NR(18, 34), Drag = 4, Acceleration = Vector3.new(0, -30, 0), Lifetime = NR(0.15, 0.3),
			Size = NS(0, 0.5, 1, 0.1), LightEmission = 1, Brightness = 2.5, Color = CS(0, rgb(240, 252, 255), 1, col), ZOffset = 0.6 })
		ctx.em(a1, with(HOLD2, { Texture = TEX.flash, Enabled = true, Rate = 30, Lifetime = NR(0.1, 0.16), Size = NS(0, 1.1, 1, 1.6),
			Rotation = NR(0, 360), Transparency = NS(0, 0.2, 1, 1), LightEmission = 1, Brightness = 2, Color = CS(col), ZOffset = 1 }))
		ctx.light(a0, col, 3, 10)
		ctx.light(a1, col, 3.5, 10)
	end,
}

-- ---------------------------------------------------------------- the stage
local hidden = {}
function L.done()
	pcall(function() RS:UnbindFromRenderStep("TutCam") end)
	local st = workspace:FindFirstChild("TutStage")
	if st then st:Destroy() end
	for g in hidden do if g.Parent then g.Enabled = true end end
	hidden = {}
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

return L
