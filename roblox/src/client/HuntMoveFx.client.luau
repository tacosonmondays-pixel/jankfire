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

-- an air ring off the palms: particles born on a disc's rim (its normal along the move) flying outward
-- (placeholder shapes from our own puff/glow until the VFX session's painted ring sheets land)
local function ring(at: Vector3, look: Vector3, size: number, speed: number, n: number, col: Color3, own: boolean)
	local fwd = if look.Magnitude > 1e-3 then look.Unit else Vector3.zAxis
	local right = fwd:Cross(Vector3.yAxis)
	if right.Magnitude < 1e-3 then right = Vector3.xAxis end
	right = right.Unit
	local up = right:Cross(fwd)
	-- (the disc lies in the part's XZ plane: its Y is the move's direction)
	local cf = CFrame.fromMatrix(at, right, fwd, -up)
	local p = holder(cf, Vector3.new(size * 0.35, 0.1, size * 0.35))
	for i, tex in { DOT, PUFF } do
		local e = Instance.new("ParticleEmitter")
		e.Texture = tex; e.Color = ColorSequence.new(col)
		e.Shape = Enum.ParticleEmitterShape.Disc; e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
		e.ShapeInOut = Enum.ParticleEmitterShapeInOut.Outward
		e.Speed = NumberRange.new(speed * 0.8, speed); e.Drag = 6
		e.Lifetime = NumberRange.new(0.22, 0.32)
		e.Size = if i == 1 then NS(0, size * 0.18, 1, size * 0.32) else NS(0, size * 0.22, 1, size * 0.45)
		e.Transparency = if i == 1 then NS(0, if own then 0.55 else 0.35, 1, 1) else NS(0, if own then 0.6 else 0.45, 1, 1)
		e.LightEmission = if i == 1 then 0.35 else 0; e.LightInfluence = if i == 1 then 0 else 1
		e.Rate = 0; e.ZOffset = 0.2
		if i == 2 then
			pcall(function() (e :: any).FlipbookBlendFrames = false end)
			e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4; e.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
			e.FlipbookFramerate = NumberRange.new(16 / 0.3)
		end
		e.Parent = p
		e:Emit(if i == 1 then n else math.ceil(n * 0.6))
	end
	task.delay(0.6, function() p:Destroy() end)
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
	if kind == "jab" or kind == "hay" then
		streak(hand(ch, "Right"), if kind == "hay" then 0.28 else 0.18, own)
		if own then punchIn(if kind == "hay" then 0.9 else 0.45) end
	elseif kind == "push" then
		task.delay(0.12, function() ring(chest + flat * 2.6, flat, 4.0, 16, 12, AIR, own) end)
		streak(hand(ch, "Right"), 0.18, own); streak(hand(ch, "Left"), 0.18, own)
		if own then punchIn(0.5) end
	elseif kind == "super" then
		task.delay(0.12, function()
			ring(chest + flat * 3.0, flat, 8.5, 30, 22, AIR, own)
			ring(chest + flat * 4.5, flat, 5.5, 22, 12, Color3.fromRGB(255, 250, 240), own)
			-- (the dust kicked up at the feet)
			local feet = root.Position - Vector3.new(0, 2.6, 0)
			puff(feet + flat * 1.5, DUST, if own then 8 else 12, 3.2, 2.5, 0.7)
		end)
		streak(hand(ch, "Right"), 0.22, own); streak(hand(ch, "Left"), 0.22, own)
		if own then punchIn(1.0) end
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
		puff(floor + Vector3.new(0, 0.3, 0), DUST, 7, 2.6, 2, 0.6)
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
	end
end)
Players.PlayerRemoving:Connect(glowOff)
_ = TweenService
