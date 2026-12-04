--!strict
-- THE IMPACT EXPLOSION (the vfx session, 4 Dec 2026; main for the owner: "Like impact explosion vfx?"). Fx.explosion, for
-- the frag, the Chicken Rocket (and its back-blast), the Rig's missiles and the zombies Bomber's flask. It lives here, not
-- in Fx.luau, because a script's Source can't be set past 200,000 characters and Fx.luau is near that; Fx installs it
-- (FxBlast.install(Fx, Fx's own helpers)), so it draws through Fx's emitters, clock and pools as before.
-- R = the blast radius in studs (the frag 22.5). Layered and readable, from the owner's VFX Designer pack (painted, our
-- palette; tools/roblox/vfx/impact_tex.py and blast_smoke.py); no white wind swooshes, no feathers by default:
--   0-0.05 s   the hot white-yellow core flash and a light pulse
--   0.05-0.25  the fireball: ragged painted blooms flung up and out (not a ball)
--   0-0.3      the ground shockwave: a broken ring and a dust ring racing out flat on the floor, dust thrown up at its edge
--              (when there's a floor within R / 2)
--   debris     dark painted chunks and hot sparks on arcs with gravity; for the bigger blasts three real chunks that
--              bounce (they pass through players: JFShredded)
--   0.4-2.6    the smoke: 4-6 lit puffs rising and spreading at their own speeds; for the bigger blasts a low haze
--   a soot mark on the floor fading over 5 s (Fx's step loop); the camera's kick and shake for whoever is near
-- Fx.explosion(at, R, o?): o.tint multiplies the fire (the Bomber's orange); o.shake = false leaves the camera alone (a
-- caller with its own); o.feathers = true adds the old white feathers (only the Chicken Rocket asks). Sounds stay with
-- the callers. Settings "gfx.particles" thins every burst (Fx's emit). Pooled: 3 rigs in turn, nothing written per frame
-- but the short camera shake.
local RunService = game:GetService("RunService")

local M = {}

function M.install(Fx: any, K: any)
	local TEX, emit, grow, ns, nsk, cs, NR = K.TEX, K.emit, K.grow, K.ns, K.nsk, K.cs, K.NR
	local after, lightFlash, floorBelow, rigEmitter, oneshot = K.after, K.lightFlash, K.floorBelow, K.rigEmitter, K.oneshot
	local PARK, folder, S, H = K.PARK, K.folder, K.S, K.H
	local FLIP4, RANDOM, ONESHOT = K.FLIP4, K.RANDOM, K.ONESHOT
	local rigs: { any } = K.rigs
	local clock: () -> number = K.clock
	local rigI = 0
	local DUST = Color3.fromRGB(206, 198, 186)
	local SMOKE = Color3.fromRGB(122, 118, 113) -- (the puffs' baked light runs from this on top to about a third of it below)

	local function newRig(): any
		local p = Instance.new("Part")
		p.Name = "FxBlast"; p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.CastShadow = false
		p.Transparency = 1; p.Size = Vector3.one; p.CFrame = PARK; p.Parent = folder
		local function att(): Attachment local a = Instance.new("Attachment"); a.Parent = p; return a end
		local mid, fl = att(), att()
		local sc = Instance.new("Part")
		sc.Name = "FxScorch"; sc.Anchored = true; sc.CanCollide = false; sc.CanQuery = false; sc.CanTouch = false; sc.CastShadow = false
		sc.Transparency = 1; sc.Size = Vector3.new(1, 0.05, 1); sc.CFrame = PARK; sc.Parent = folder
		local mark = Instance.new("Decal")
		mark.Texture = TEX.impactScorch; mark.Face = Enum.NormalId.Top; mark.Color3 = Color3.fromRGB(0, 0, 0); mark.Transparency = 1; mark.Parent = sc
		local bb = Instance.new("Part")
		bb.Name = "FxBlastBody"; bb.Anchored = true; bb.CanCollide = false; bb.CanQuery = false; bb.CanTouch = false; bb.CastShadow = false
		bb.Transparency = 1; bb.Size = Vector3.one; bb.CFrame = PARK; bb.Parent = folder
		local chunks = {}
		for i = 1, 3 do
			local c = Instance.new("Part")
			c.Name = "FxBlastChunk"; c.Anchored = true; c.CanCollide = false; c.CanQuery = false; c.CanTouch = false; c.CastShadow = false
			c.Material = Enum.Material.Slate; c.Color = Color3.fromRGB(58, 55, 52); c.Size = Vector3.new(0.6, 0.42, 0.5)
			c.CustomPhysicalProperties = PhysicalProperties.new(2, 0.5, 0.45)
			pcall(function() c.CollisionGroup = "JFShredded" end)
			c.CFrame = PARK; c.Parent = folder
			chunks[i] = c
		end
		local rig = { part = p, mid = mid, fl = fl, scorch = sc, mark = mark, markT = -1, bodyBox = bb, chunks = chunks,
			-- the hot core flash: one painted flash popping out over 0.1 s, drawn a little towards the camera
			flash = rigEmitter(mid, { Texture = TEX.impactFlash, LightEmission = 0.6, LightInfluence = 0, Brightness = 1.4, ZOffset = 1.5,
				Lifetime = NR(0.12), Speed = NR(0), Rotation = NR(0, 360), Transparency = ns(0, 0, 0.5, 0.1, 1, 1) }),
			-- the fireball: ragged painted blooms (one-shot, the fire turning to smoke); colour as painted, a tint multiplies
			fire = rigEmitter(bb, { Texture = TEX.impactFire, FlipbookLayout = FLIP4, FlipbookMode = ONESHOT, LightEmission = 0.25, LightInfluence = 0,
				Brightness = 1.2, Lifetime = NR(0.75, 0.95), SpreadAngle = Vector2.new(70, 70), Drag = 3, Rotation = NR(-35, 35),
				RotSpeed = NR(-20, 20), Transparency = ns(0, 0, 0.8, 0.05, 1, 1) }),
			-- the ground shockwave: the broken ring and the dust ring, both laid flat on the floor, racing out
			shock = rigEmitter(fl, { Texture = TEX.impactShock, FlipbookLayout = FLIP4, FlipbookMode = ONESHOT, LightEmission = 0.2, LightInfluence = 0.5,
				Color = cs(Color3.fromRGB(236, 230, 220)), Orientation = Enum.ParticleOrientation.VelocityPerpendicular,
				Lifetime = NR(0.32), Speed = NR(0.01), Rotation = NR(0, 360), Transparency = ns(0, 0.1, 0.7, 0.4, 1, 1) }),
			dring = rigEmitter(fl, { Texture = TEX.impactDustRing, LightEmission = 0, LightInfluence = 0.8, Color = cs(DUST),
				Orientation = Enum.ParticleOrientation.VelocityPerpendicular, Lifetime = NR(0.5), Speed = NR(0.01), Rotation = NR(0, 360),
				Transparency = ns(0, 0.2, 0.5, 0.45, 1, 1) }),
			-- dust thrown up at the ring's edge: out along the floor fast, slowing and rising there
			edust = rigEmitter(fl, { Texture = TEX.impactEdgeDust, FlipbookLayout = FLIP4, FlipbookMode = ONESHOT, LightEmission = 0, LightInfluence = 0.9,
				Color = cs(DUST), Lifetime = NR(0.9, 1.25), SpreadAngle = Vector2.new(84, 84), Drag = 5, Acceleration = Vector3.new(0, 0.6 * S, 0),
				Rotation = NR(-6, 6), Transparency = ns(0, 0.2, 0.6, 0.35, 1, 1) }),
			-- debris: dark painted chunks on arcs (16 kinds, at random), hot sparks, slow cinders
			rubble = rigEmitter(mid, { Texture = TEX.impactRubble, FlipbookLayout = FLIP4, FlipbookMode = RANDOM, FlipbookFramerate = NR(0),
				LightInfluence = 0.8, Color = cs(Color3.fromRGB(96, 90, 84), Color3.fromRGB(66, 62, 58)), Transparency = ns(0, 0, 0.85, 0, 1, 1),
				Lifetime = NR(1.0, 1.6), SpreadAngle = Vector2.new(70, 70), Acceleration = Vector3.new(0, -22 * S, 0), Drag = 0.5,
				Rotation = NR(0, 360), RotSpeed = NR(-360, 360) }),
			sparks = rigEmitter(mid, { Texture = TEX.spark, LightEmission = 1, LightInfluence = 0, Brightness = 3,
				Orientation = Enum.ParticleOrientation.VelocityParallel, Size = ns(0, 0.12 * S * 3.4 * H, 1, 0.05 * S * 3.4 * H),
				Lifetime = NR(0.5, 1), SpreadAngle = Vector2.new(180, 180), Acceleration = Vector3.new(0, -14 * S, 0), Drag = 1.2 }),
			cinders = rigEmitter(mid, { Texture = TEX.glow, LightEmission = 1, LightInfluence = 0, Brightness = 3,
				Color = cs(Color3.fromRGB(255, 170, 80), Color3.fromRGB(255, 96, 30)), Size = ns(0, 0.07 * S * H, 1, 0.03 * S * H),
				Transparency = ns(0, 0, 0.7, 0.2, 1, 1), Lifetime = NR(1.2, 2.2), Speed = NR(2 * S, 7 * S),
				SpreadAngle = Vector2.new(180, 180), Acceleration = Vector3.new(0, 1.5 * S, 0), Drag = 1.5 }),
			-- the smoke: two painted kinds kept near upright (their baked light stays on top)
			puffA = rigEmitter(bb, { Texture = TEX.blastPuffA, FlipbookLayout = FLIP4, FlipbookMode = ONESHOT, LightEmission = 0, LightInfluence = 0.55,
				Brightness = 1, Color = cs(SMOKE), Lifetime = NR(1.6, 2.1), SpreadAngle = Vector2.new(55, 55), Drag = 1.2,
				Rotation = NR(-12, 12), RotSpeed = NR(-8, 8), Transparency = ns(0, 0, 0.7, 0.06, 1, 1) }),
			puffB = rigEmitter(bb, { Texture = TEX.blastPuffB, FlipbookLayout = FLIP4, FlipbookMode = ONESHOT, LightEmission = 0, LightInfluence = 0.55,
				Brightness = 1, Color = cs(SMOKE), Lifetime = NR(1.6, 2.1), SpreadAngle = Vector2.new(55, 55), Drag = 1.2,
				Rotation = NR(-12, 12), RotSpeed = NR(-8, 8), Transparency = ns(0, 0, 0.7, 0.06, 1, 1) }),
			haze = rigEmitter(fl, { Texture = TEX.blastHaze, FlipbookLayout = FLIP4, FlipbookMode = ONESHOT, LightEmission = 0, LightInfluence = 0.8,
				Color = cs(Color3.fromRGB(176, 170, 162)), Lifetime = NR(2.3, 2.9), SpreadAngle = Vector2.new(80, 80), Drag = 1.8,
				Acceleration = Vector3.new(0, -0.15 * S, 0), Rotation = NR(-3, 3), Transparency = ns(0, 0.5, 0.25, 0.35, 0.75, 0.55, 1, 1) }),
			-- the old white feathers, only when asked (the Chicken Rocket's)
			feathers = rigEmitter(mid, { Texture = TEX.feather, LightInfluence = 0.5, Color = cs(Color3.fromRGB(255, 255, 255), Color3.fromRGB(255, 238, 170)),
				Size = ns(0, 0.18 * S * 1.8 * H / 0.88, 1, 0.15 * S * 1.8 * H / 0.88), Transparency = ns(0, 0, 0.6, 0.15, 1, 1),
				Lifetime = NR(1.2, 2.4), Speed = NR(3 * S, 12 * S), SpreadAngle = Vector2.new(60, 60),
				Acceleration = Vector3.new(0, -4 * S, 0), Drag = 2.5, Rotation = NR(0, 360), RotSpeed = NR(-200, 200) }),
		}
		for _, k in { "fire", "shock", "edust", "puffA", "puffB", "haze" } do oneshot(rig[k], 16) end
		return rig
	end

	-- the camera's kick and shake for whoever is near (distance-scaled; none with Settings > SCREEN SHAKE off or reduced
	-- motion): the viewmodel's view punch (Arsenal applies it every frame) and a short decaying wobble
	local settingsMod: any = nil
	local vmMod: any = nil
	local function req(name: string): any
		local m = script.Parent:FindFirstChild(name)
		if not (m and m:IsA("ModuleScript")) then return false end
		local ok, res = pcall(require, m)
		return if ok and type(res) == "table" then res else false
	end
	local function kick(at: Vector3, R: number)
		local cam = workspace.CurrentCamera
		if not cam then return end
		if settingsMod == nil then settingsMod = req("Settings") end
		if settingsMod and type(settingsMod.get) == "function" then
			local okS, sh = pcall(settingsMod.get, "gfx.shake")
			local okR, rm = pcall(settingsMod.get, "a11y.reduceMotion")
			if (okS and sh == false) or (okR and rm == true) then return end
		end
		local f = math.clamp(1 - (cam.CFrame.Position - at).Magnitude / (R * 3.2), 0, 1)
		if f < 0.03 then return end
		if vmMod == nil then vmMod = req("Viewmodel") end
		if vmMod and vmMod.kick then pcall(vmMod.kick, { back = 0.5 * f, up = 1.8 * f, roll = 2.4 * f, side = 0.8 * f, punch = 0.03 * f }, 1, false, 1, 1) end
		local amp, t0, len = 0.9 * f, os.clock(), 0.25 + 0.25 * f
		pcall(function() RunService:UnbindFromRenderStep("JankBlastShake") end)
		RunService:BindToRenderStep("JankBlastShake", Enum.RenderPriority.Camera.Value + 2, function()
			local u = (os.clock() - t0) / len
			local c = workspace.CurrentCamera
			if u >= 1 or not c then RunService:UnbindFromRenderStep("JankBlastShake"); return end
			if c.CameraType ~= Enum.CameraType.Custom then return end
			local q = amp * (1 - u) ^ 2
			local t = os.clock() * 40
			c.CFrame = c.CFrame * CFrame.Angles(math.rad(q * math.sin(t)), math.rad(q * 0.7 * math.sin(t * 1.3 + 1)), math.rad(q * 0.4 * math.sin(t * 0.9 + 2)))
		end)
	end

	function Fx.explosion(at: Vector3, R: number, o: { tint: Color3?, shake: boolean?, feathers: boolean? }?)
		rigI = rigI % 3 + 1
		local rig = rigs[rigI] or newRig()
		rigs[rigI] = rig
		rig.part.Size = Vector3.new(0.8 * R, 0.35 * R, 0.8 * R)
		rig.part.CFrame = CFrame.new(at + Vector3.new(0, 0.175 * R, 0))
		rig.mid.WorldPosition = at
		local tint = o and o.tint
		local white = Color3.new(1, 1, 1)
		local big = R >= 12
		-- the core: the painted flash and a light pulse
		rig.flash.Size = ns(0, 0.14 * R, 0.35, 0.38 * R, 1, 0.44 * R)
		rig.flash.Color = cs(tint or white)
		emit(rig.flash, 1)
		lightFlash(at, if tint then tint:Lerp(white, 0.3) else Color3.fromRGB(255, 206, 150), math.min(60, R * 1.6), 6, 0.22)
		-- the fireball: 6 ragged blooms from a box low over the blast, flung up and out
		local bb = rig.bodyBox
		bb.Size = Vector3.new(0.4 * R, 0.16 * R, 0.4 * R)
		bb.CFrame = CFrame.new(at + Vector3.new(0, 0.2 * R, 0))
		local fire = rig.fire
		fire.Size = grow(0.24 * R, 0.62 * R, 0.1 * R) -- (4 Dec lab: 0.42 R read small beside the old cluster)
		fire.Speed = NR(0.1 * R, 0.45 * R)
		fire.Acceleration = Vector3.new(0, 0.15 * R, 0)
		fire.Color = cs(tint or white)
		after(0.02, function() emit(fire, 3) end)
		after(0.07, function() emit(fire, 3) end)
		-- the ground shockwave, the dust at its edge and the soot mark
		local fl = floorBelow(at, R * 0.5)
		if fl then
			rig.fl.WorldPosition = fl + Vector3.new(0, 0.15, 0)
			rig.shock.Size = ns(0, 0.08 * R, 0.4, 0.9 * R, 1, 1.25 * R)
			emit(rig.shock, 1)
			rig.dring.Size = ns(0, 0.25 * R, 1, 1.05 * R)
			emit(rig.dring, 1)
			local ed = rig.edust
			ed.Size = grow(0.1 * R, 0.26 * R, 0.05 * R)
			ed.Speed = NR(R * 2.4, R * 3.4) -- (with Drag 5 they come to rest about 0.5-0.7 R out: the ring's edge)
			after(0.04, function() emit(ed, 8) end)
			rig.scorch.Size = Vector3.new(R * 0.85, 0.05, R * 0.85)
			rig.scorch.CFrame = CFrame.new(fl + Vector3.new(0, 0.06, 0)) * CFrame.Angles(0, math.random() * 6.28, 0)
			rig.mark.Transparency = 0.4
			rig.markT = clock()
		end
		-- debris: painted chunks and hot sparks on arcs; the bigger blasts throw three real chunks that bounce
		local rb = rig.rubble
		rb.Size = nsk({ { 0, 0.024 * R, 0.008 * R }, { 1, 0.018 * R, 0.006 * R } })
		rb.Speed = NR(1.0 * R, 2.5 * R)
		emit(rb, if big then 12 else 6)
		local spk = rig.sparks
		spk.Speed = NR(0.7 * R, 3.1 * R)
		spk.Color = if tint then cs(tint:Lerp(white, 0.5), tint) else cs(Color3.fromRGB(255, 226, 140), Color3.fromRGB(255, 140, 30))
		emit(spk, if big then 22 else 10)
		emit(rig.cinders, if big then 14 else 6)
		if R >= 8 then
			local k = math.clamp(R / 22.5, 0.5, 1)
			for _, c in rig.chunks do
				c.Size = Vector3.new(0.6, 0.42, 0.5) * k * (0.8 + math.random() * 0.4)
				local a = math.random() * math.pi * 2
				local out = Vector3.new(math.cos(a), 0, math.sin(a))
				c.CFrame = CFrame.new(at + Vector3.new(0, 0.6, 0) + out * 0.4) * CFrame.Angles(math.random() * 6, math.random() * 6, 0)
				c.Anchored = false
				c.CanCollide = true
				c.AssemblyLinearVelocity = out * R * (0.55 + math.random() * 0.5) + Vector3.new(0, R * (0.75 + math.random() * 0.4), 0)
				c.AssemblyAngularVelocity = Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5) * 24
			end
			local mine = rig.chunks
			after(2.3, function()
				for _, c in mine do c.Anchored = true; c.CanCollide = false; c.CFrame = PARK end
			end)
		end
		if o and o.feathers then emit(rig.feathers, 25) end
		-- the smoke: 4-6 puffs (6 for the bigger blasts), each 0.2 R -> 0.5 R across, in three small waves as the fire
		-- turns to smoke; and for the bigger blasts the low haze on the floor
		local pa, pb = rig.puffA, rig.puffB
		local sz = grow(0.14 * R, 0.34 * R, 0.08 * R) -- (4 Dec lab: 0.24 R puffs read pale and thin on the hub)
		pa.Size, pb.Size = sz, sz
		local sp = NR(0.12 * R, 0.35 * R)
		pa.Speed, pb.Speed = sp, sp
		local up = Vector3.new(0, 0.08 * R, 0)
		pa.Acceleration, pb.Acceleration = up, up
		after(0.42, function() emit(pa, 2) end)
		after(0.58, function() emit(pb, if big then 2 else 1) end)
		after(0.78, function() emit(if big then pa else pb, if big then 2 else 1) end)
		if fl and big then
			local hz = rig.haze
			hz.Size = grow(0.22 * R, 0.5 * R, 0.08 * R)
			hz.Speed = NR(0.05 * R, 0.16 * R)
			after(0.3, function() emit(hz, 3) end)
		end
		-- the camera, for whoever is near
		if not (o and o.shake == false) then kick(at, R) end
	end
end

return M
