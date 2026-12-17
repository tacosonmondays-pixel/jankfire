--!strict
-- HOUSE HUNT's moves, seen (3 Dec 2026; the owner: "also add first person animation for punches pushes etc! not only do
-- other people have to see it, you have to as well, can you add some vfx for it too?"). Client-side, cheap, every
-- screen draws everyone's moves:
--   * FIRST PERSON: while your own PUNCH (wind-up and release), PUSH or SUPER PUSH plays, your avatar's own forearms and
--     hands show in first person (the same mocap the others see: HuntAnims' haymaker / jab / shove on your body;
--     roblox-own-hands: never a hand model, never hand-posed), and the camera kicks: a punch-in on the release, a little
--     shake when it lands
--   * VFX (the anime style, AnimeFx): the wind-up's faint glow on the fist; the release's speed streaks off the hand; the
--     hit's starburst, burst lines and sparks at the contact (AnimeFx.hit; the impact frame for your own heavy one) and a
--     dust puff on the floor if they go down; the push's air ring off the palms; the super push's bigger shockwave ring
--     and a dust kick-up. Yours a touch quieter in your own view
--   * sounds: a recorded whoosh for others' moves at their body (yours plays in HuntMoves.client); the impacts are the
--     server's (HuntMoves)
-- Your own moves start here at once (HuntMoves.client sets your attribute HuntMv = "<kind>@<clock>"); everyone else's
-- come from the server ("mv", kind, who, from, look) and ("mvhit", kind, who, at, from, downed)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local me = Players.LocalPlayer
local Remote = ReplicatedStorage:WaitForChild("JankfireRemotes"):WaitForChild("Hunt") :: RemoteEvent
local AnimeFx: any = nil
pcall(function() AnimeFx = require(script.Parent:WaitForChild("AnimeFx", 10)) end)
local FightHud: any, Sfx: any = nil, nil -- (3 Dec: the lobby weapons' spar marker)
pcall(function() FightHud = require(script.Parent:WaitForChild("FightHud", 10)) end)
pcall(function() Sfx = require(script.Parent:WaitForChild("Sfx", 10)) end)
local Sfx: any = nil
pcall(function() Sfx = require(script.Parent:WaitForChild("Sfx", 10)) end)

local DOT = "rbxassetid://107753175681578"   -- (the VFX library's soft round glow)
local PUFF = "rbxassetid://72278630370185"   -- (the anime cel puff, 4x4 one-shot: puff2d.py)
local AIR = Color3.fromRGB(226, 236, 244)
local WARM = Color3.fromRGB(255, 226, 180)
local DUST = Color3.fromRGB(176, 164, 146)
local TINT = Color3.fromRGB(255, 246, 232)

local folder = Instance.new("Folder")
folder.Name = "HuntMoveFx"
folder.Parent = workspace

local function NS(...: number): NumberSequence
	local a = { ... }
	local k = {}
	for i = 1, #a, 2 do table.insert(k, NumberSequenceKeypoint.new(a[i], a[i + 1])) end
	return NumberSequence.new(k)
end

local function holder(cf: CFrame, size: Vector3?): Part
	local p = Instance.new("Part")
	p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.CastShadow = false
	p.Transparency = 1; p.Size = size or Vector3.new(0.2, 0.2, 0.2); p.CFrame = cf
	p.Parent = folder
	return p
end

local function hand(ch: Model, side: string): BasePart?
	local p = ch:FindFirstChild(side .. "Hand") or ch:FindFirstChild(side .. " Arm")
	return if p and p:IsA("BasePart") then p else nil
end

-- ------------------------------------------------------------------ the pieces
-- a puff of the cel sheet (dust, air): n of them round `at`
local function puff(at: Vector3, col: Color3, n: number, size: number, rise: number, life: number?)
	local p = holder(CFrame.new(at), Vector3.new(size * 0.8, 0.2, size * 0.8))
	local e = Instance.new("ParticleEmitter")
	e.Texture = PUFF; e.Color = ColorSequence.new(col); e.LightInfluence = 1; e.LightEmission = 0
	pcall(function() (e :: any).FlipbookBlendFrames = false end)
	e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4; e.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
	local l = life or 0.6
	e.FlipbookFramerate = NumberRange.new(16 / l)
	e.Lifetime = NumberRange.new(l * 0.9, l); e.Size = NS(0, size * 0.6, 1, size * 1.2)
	e.Transparency = NS(0, 0.1, 0.7, 0.35, 1, 1); e.Speed = NumberRange.new(2, 5); e.SpreadAngle = Vector2.new(70, 70)
	e.Acceleration = Vector3.new(0, rise, 0); e.Drag = 3; e.Rotation = NumberRange.new(-10, 10); e.Rate = 0
	e.EmissionDirection = Enum.NormalId.Top
	e.Parent = p
	e:Emit(n)
	task.delay(l + 0.3, function() p:Destroy() end)
end

-- (3 Dec, the vfx-pipeline session: painted textures from the owner's VFX Designer pack, white, tinted here; every
-- emitter LightInfluence 0, Brightness 1, off, then Emit(n); a flat ring is one Attachment looking along the push, the
-- texture's up the attachment's up)
local TEX = {
	ring = "rbxassetid://76896935657259",      -- the push's ripple ring
	shock = "rbxassetid://132440673960374",    -- the super push's spiky shockwave
	streak = "rbxassetid://105765754126014",   -- speed streaks, a 2x2 sheet of 4 variants, drawn upright
	dust = "rbxassetid://140326618775163",     -- dust kicked up, a 4x4 one-shot (rises, then thins)
}
local function emitter(at: Attachment, o: { [string]: any }): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.LightInfluence = 0; e.Brightness = 1; e.Enabled = false; e.Rate = 0
	for k, v in o do (e :: any)[k] = v end
	e.Parent = at
	return e
end
local function spot(cf: CFrame, life: number): Attachment
	local p = holder(cf)
	local a = Instance.new("Attachment"); a.Parent = p
	task.delay(life, function() p:Destroy() end)
	return a
end
local function fade(own: boolean, a0: number): number return if own then math.min(0.9, a0 + 0.3) else a0 end

-- the push's ripple ring off the palms (big: the super push's shockwave, then the ring inside it)
local function pushRing(at: Vector3, dir: Vector3, big: boolean, own: boolean)
	local a = spot(CFrame.lookAt(at, at + dir), 1.0)
	local ringO = {
		Texture = TEX.ring, Orientation = Enum.ParticleOrientation.VelocityPerpendicular, EmissionDirection = Enum.NormalId.Front,
		Speed = NumberRange.new(16), Drag = 6, SpreadAngle = Vector2.zero, Lifetime = NumberRange.new(0.28),
		Size = NS(0, 1.2, 0.35, 3.2, 1, 4.2), Transparency = NS(0, fade(own, 0.15), 0.6, fade(own, 0.35), 1, 1),
		Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-40, 40), Color = ColorSequence.new(Color3.fromRGB(220, 236, 255)),
		LightEmission = 0.35, ZOffset = 0.5,
	}
	if big then
		local e = emitter(a, {
			Texture = TEX.shock, Orientation = Enum.ParticleOrientation.VelocityPerpendicular, EmissionDirection = Enum.NormalId.Front,
			Speed = NumberRange.new(22), Drag = 5, SpreadAngle = Vector2.zero, Lifetime = NumberRange.new(0.38),
			Size = NS(0, 1.6, 0.3, 5.5, 1, 8), Transparency = NS(0, fade(own, 0), 0.55, fade(own, 0.25), 1, 1),
			Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-40, 40), Color = ColorSequence.new(Color3.fromRGB(255, 244, 225)),
			LightEmission = 0.45, ZOffset = 0.5,
		})
		e:Emit(1)
		local inner = emitter(a, ringO)
		task.delay(0.06, function() inner:Emit(1) end)
	else
		local e = emitter(a, ringO)
		e:Emit(1)
		local o2 = table.clone(ringO)
		o2.Size = NS(0, 1.2 * 0.7, 0.35, 3.2 * 0.7, 1, 4.2 * 0.7)
		local e2 = emitter(a, o2)
		task.delay(0.05, function() e2:Emit(1) end)
	end
end
-- the super push's brief white ring on the ground (not a floor mark: gone in half a second)
local function groundRing(feet: Vector3, own: boolean)
	local a = spot(CFrame.new(feet + Vector3.new(0, 0.15, 0)), 1.0)
	emitter(a, {
		Texture = TEX.shock, Orientation = Enum.ParticleOrientation.VelocityPerpendicular, EmissionDirection = Enum.NormalId.Top,
		Speed = NumberRange.new(0.01), Lifetime = NumberRange.new(0.45), Size = NS(0, 2, 1, 10),
		Transparency = NS(0, fade(own, 0.1), 0.6, fade(own, 0.4), 1, 1), Rotation = NumberRange.new(0, 360),
		Color = ColorSequence.new(Color3.fromRGB(255, 244, 225)), LightEmission = 0.45,
	}):Emit(1)
end
-- speed streaks off a hand along the move
local function streaks(h: BasePart?, dir: Vector3, n: number, own: boolean)
	if not h then return end
	local a = spot(CFrame.lookAt(h.Position, h.Position + dir), 0.6)
	local e = emitter(a, {
		Texture = TEX.streak, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid2x2, FlipbookFramerate = NumberRange.new(0),
		FlipbookStartRandom = true, Orientation = Enum.ParticleOrientation.VelocityParallel, EmissionDirection = Enum.NormalId.Front,
		SpreadAngle = Vector2.new(8, 8), Speed = NumberRange.new(28, 40), Drag = 8, Lifetime = NumberRange.new(0.12, 0.2),
		Size = NS(0, 0.9, 1, 0.4), Transparency = NS(0, fade(own, 0.1), 1, 1), Color = ColorSequence.new(Color3.fromRGB(240, 244, 255)),
		LightEmission = 0.6,
	})
	pcall(function() (e :: any).FlipbookBlendFrames = false end)
	e:Emit(if own then math.max(3, n - 3) else n)
end
-- dust kicked up at the feet (a push-off, a body landing)
local function dust(at: Vector3, n: number, col: Color3?)
	local a = spot(CFrame.lookAt(at, at + Vector3.yAxis), 1.2)
	local e = emitter(a, {
		Texture = TEX.dust, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4, FlipbookMode = Enum.ParticleFlipbookMode.OneShot,
		Lifetime = NumberRange.new(0.6, 0.75), Orientation = Enum.ParticleOrientation.FacingCamera, Speed = NumberRange.new(1.5, 3),
		EmissionDirection = Enum.NormalId.Front, SpreadAngle = Vector2.new(60, 60), Size = NS(0, 1.6, 1, 2.6),
		Rotation = NumberRange.new(-15, 15), Color = ColorSequence.new(col or Color3.fromRGB(214, 204, 188)),
		Transparency = NS(0, 0.1, 1, 0.3),
	})
	e.LightInfluence = 0.6; e.LightEmission = 0
	pcall(function() (e :: any).FlipbookBlendFrames = true end) -- (soft dust)
	e:Emit(n)
end

-- speed streaks off a hand: a short trail while the fist drives
local function streak(h: BasePart?, dur: number, own: boolean)
	if not h then return end
	local a0 = Instance.new("Attachment"); a0.Position = Vector3.new(0, 0.18, 0); a0.Parent = h
	local a1 = Instance.new("Attachment"); a1.Position = Vector3.new(0, -0.18, 0); a1.Parent = h
	local t = Instance.new("Trail")
	t.Attachment0 = a0; t.Attachment1 = a1
	t.Lifetime = 0.14; t.MinLength = 0.05; t.FaceCamera = true; t.LightEmission = 0.4
	t.Color = ColorSequence.new(TINT); t.Transparency = NS(0, if own then 0.55 else 0.3, 1, 1)
	t.WidthScale = NS(0, 1, 1, 0.1)
	t.Parent = h
	task.delay(dur, function() t.Enabled = false end)
	task.delay(dur + 0.3, function() t:Destroy(); a0:Destroy(); a1:Destroy() end)
end

-- the wind-up's glow on the fist (until the release, or the wind-up stops)
local glows: { [Player]: { Instance } } = {}
local function glowOff(p: Player)
	for _, x in (glows[p] or {}) do x:Destroy() end
	glows[p] = nil
end
local function glowOn(p: Player, own: boolean)
	glowOff(p)
	local ch = p.Character
	local h = ch and hand(ch :: Model, "Right")
	if not h then return end
	local a = Instance.new("Attachment"); a.Parent = h
	local e = Instance.new("ParticleEmitter")
	e.Texture = DOT; e.Color = ColorSequence.new(WARM); e.LightEmission = 0.7; e.LightInfluence = 0
	e.Size = NS(0, 0.9, 1, 0.1); e.Transparency = NS(0, if own then 0.75 else 0.5, 1, 1)
	e.Lifetime = NumberRange.new(0.25, 0.35); e.Rate = if own then 8 else 16; e.Speed = NumberRange.new(0.2, 0.8)
	e.SpreadAngle = Vector2.new(180, 180); e.LockedToPart = true
	e.Parent = a
	local l = Instance.new("PointLight")
	l.Color = WARM; l.Range = 4; l.Brightness = if own then 0.5 else 0.9; l.Shadows = false
	l.Parent = a
	glows[p] = { a }
	task.delay(4, function() if glows[p] and glows[p][1] == a then glowOff(p) end end) -- (never left on)
end

-- ------------------------------------------------------------------ your own view: the arms, the camera's kick
local armsUntil = 0
local kick, kickT = 0, 0       -- (the punch-in: studs forward, eased back)
local shake, shakeT = 0, 0     -- (the hit's shake: radians, fading)
local ARMS_R15 = { "RightLowerArm", "RightHand", "LeftLowerArm", "LeftHand" }
local ARMS_R6 = { "Right Arm", "Left Arm" }
local function firstPerson(ch: Model): boolean
	local cam = workspace.CurrentCamera
	local head = ch:FindFirstChild("Head") :: BasePart?
	return cam ~= nil and head ~= nil and (cam.CFrame.Position - head.Position).Magnitude < 1.6
end
RunService:BindToRenderStep("JankHuntMoveFx", Enum.RenderPriority.Last.Value + 2, function(dt: number)
	local cam = workspace.CurrentCamera
	local ch = me.Character
	if not (cam and ch) then return end
	-- (the camera module hides the whole body in first person each frame: this runs after it)
	if os.clock() < armsUntil and not me:GetAttribute("HuntWeapon") and me:GetAttribute("HuntHide") == nil and firstPerson(ch) then
		for _, n in (if ch:FindFirstChild("RightHand") then ARMS_R15 else ARMS_R6) do
			local p = ch:FindFirstChild(n)
			if p and p:IsA("BasePart") then p.LocalTransparencyModifier = 0 end
		end
	end
end)
-- (17 Dec 2026: the camera's kick and shake used to run up there, after the gun was already placed at Camera + 2, so the gun
-- slid against the view for their length; camera movers go before it, at Camera + 1)
RunService:BindToRenderStep("JankHuntMoveCam", Enum.RenderPriority.Camera.Value + 1, function(dt: number)
	local cam = workspace.CurrentCamera
	if not (cam and me.Character) then return end
	if kick > 0 then
		kickT += dt
		local a = math.clamp(kickT / 0.2, 0, 1)
		local k = kick * (1 - a * a * (3 - 2 * a))
		cam.CFrame = cam.CFrame * CFrame.new(0, 0, -k)
		if a >= 1 then kick = 0 end
	end
	if shake > 0 then
		shakeT += dt
		local a = math.clamp(shakeT / 0.18, 0, 1)
		local s = shake * (1 - a)
		cam.CFrame = cam.CFrame * CFrame.Angles((math.random() - 0.5) * s, (math.random() - 0.5) * s, 0)
		if a >= 1 then shake = 0 end
	end
end)
local function punchIn(studs: number) kick, kickT = studs, 0 end
local function shakeCam(rad: number) shake, shakeT = math.max(shake, rad), 0 end

-- ------------------------------------------------------------------ a move, on any body
local function move(p: Player, kind: string, look: Vector3?)
	local ch = p.Character :: Model?
	local root = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not (ch and root) then return end
	local own = p == me
	local lk = if look and look.Magnitude > 0.1 then look.Unit else root.CFrame.LookVector
	local flat = Vector3.new(lk.X, 0, lk.Z)
	flat = if flat.Magnitude > 1e-3 then flat.Unit else root.CFrame.LookVector
	if own then
		-- (how long your arms show in first person: the move's own length)
		local len = ({ wind = 4.0, hold = 1.4, jab = 0.55, hay = 0.75, push = 0.75, super = 1.0 } :: any)[kind] or 0.6
		armsUntil = math.max(if kind == "unwind" then 0 else armsUntil, os.clock() + (if kind == "unwind" then 0 else len))
	elseif Sfx then
		if kind == "jab" or kind == "hay" then Sfx.play("swing", root.Position, if kind == "hay" then 0.8 else 0.5)
		elseif kind == "push" then Sfx.play("hunt_shove", root.Position, 0.6)
		elseif kind == "super" then Sfx.play("hunt_shove", root.Position, 1.0, 0.82) end
	end
	if kind == "wind" then glowOn(p, own); return end
	if kind == "unwind" then glowOff(p); return end
	if kind == "hold" then return end
	glowOff(p)
	local chest = root.Position + Vector3.new(0, 0.9, 0)
	local feet = root.Position - Vector3.new(0, 2.6, 0)
	local rh, lh = hand(ch, "Right"), hand(ch, "Left")
	if kind == "jab" or kind == "hay" then
		streak(rh, if kind == "hay" then 0.28 else 0.18, own)
		task.delay(0.06, function() streaks(rh, lk, if kind == "hay" then 9 else 6, own) end)
		if own then punchIn(if kind == "hay" then 0.9 else 0.45) end
	elseif kind == "push" or kind == "super" then
		local big = kind == "super"
		task.delay(0.12, function()
			-- (from between the palms, along the push)
			local at = if rh and lh then (rh.Position + lh.Position) / 2 + flat * 0.6 else chest + flat * 2.0
			pushRing(at, flat, big, own)
			streaks(rh, flat, if big then 9 else 6, own); streaks(lh, flat, if big then 9 else 6, own)
			dust(feet + flat * 0.8, if big then 3 else 2)
			if big then groundRing(feet, own) end
		end)
		streak(rh, if big then 0.22 else 0.18, own); streak(lh, if big then 0.22 else 0.18, own)
		if own then punchIn(if big then 1.0 else 0.5) end
	end
end

local function hitAt(kind: string, who: Player?, at: Vector3, from: Vector3, downed: boolean)
	local own = who == me
	if AnimeFx and AnimeFx.hit then
		pcall(AnimeFx.hit, at, from, TINT, kind == "superpush", own, true)
	end
	if own then shakeCam(if kind == "superpush" then 0.05 else 0.03) end
	if downed then
		-- (a dust puff where they land)
		local q = RaycastParams.new(); q.FilterType = Enum.RaycastFilterType.Exclude; q.FilterDescendantsInstances = { folder }
		local r = workspace:Raycast(at + Vector3.new(0, 1, 0), Vector3.new(0, -9, 0), q)
		local floor = if r then r.Position else at - Vector3.new(0, 3, 0)
		dust(floor + Vector3.new(0, 0.2, 0), 3)
	end
end

-- yours, at once
me:GetAttributeChangedSignal("HuntMv"):Connect(function()
	local v = me:GetAttribute("HuntMv")
	if type(v) ~= "string" then return end
	local kind = string.match(v, "^(%a+)")
	local cam = workspace.CurrentCamera
	if kind then move(me, kind, if cam then cam.CFrame.LookVector else nil) end
end)
-- everyone else's, from the server; every hit (yours included)
Remote.OnClientEvent:Connect(function(op: string, a: any, b: any, c: any, d: any, e: any)
	if op == "mv" then
		if typeof(b) == "Instance" and b:IsA("Player") and b ~= me and type(a) == "string" then
			move(b, a, if typeof(d) == "Vector3" then d else nil)
		end
	elseif op == "mvhit" then
		if type(a) == "string" and typeof(c) == "Vector3" and typeof(d) == "Vector3" then
			-- (a punch that downs them is the heavy one: the impact frame for the puncher)
			local kind = if a == "punch" and e == true then "superpush" else a
			hitAt(kind, if typeof(b) == "Instance" and b:IsA("Player") then b else nil, c, d, e == true)
		end
	elseif op == "spar" then
		-- (3 Dec: the lobby's weapons, Hunt.arms) a hit on another lobby player, no damage: the shooter's hit marker and
		-- its sound, a small impact for everyone (a, b, c = the shooter's UserId, where, headshot)
		if typeof(b) == "Vector3" then
			local own = a == me.UserId
			local by = if type(a) == "number" then Players:GetPlayerByUserId(a) else nil
			local ch = by and by.Character
			local br = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
			local cam = workspace.CurrentCamera
			local from = if br then br.Position elseif cam then cam.CFrame.Position else b + Vector3.new(0, 0, 1)
			if AnimeFx and AnimeFx.hit then pcall(AnimeFx.hit, b, from, TINT, false, own, false) end
			if own then
				if FightHud and FightHud.hit then pcall(FightHud.hit, c == true) end
				if Sfx and Sfx.play then pcall(Sfx.play, "hit") end
			end
		end
	end
end)
Players.PlayerRemoving:Connect(glowOff)
_ = TweenService
