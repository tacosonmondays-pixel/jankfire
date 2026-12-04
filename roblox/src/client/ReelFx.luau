--!strict
-- REEL EFFECTS (the vfx session, 4 Dec 2026; main for the owner: "When you reel in add like a sound to have impact with
-- increased speed lines for vfx to show real speed on super reel in!"). The grapple's reel, felt:
--   your own (Move's rope step calls these):
--     ReelFx.start(kind, hookPoint)   kind "pull" (the rope's own pull-in) or "super" (the held reel, ~120 studs/s)
--     ReelFx.update(speed, hookPoint?) your real speed in studs/s, each rope step (it only stores the numbers; a person's
--                                      chest moves, so pass where the rope's end is now)
--     ReelFx.stop(arrived)            arrived = you got there (the wall point or the person): the arrival thump
--   someone else's (or a body in the lab): ReelFx.watch(character, kind, hookPoint?, dur?) / ReelFx.unwatch(character,
--     arrived?); it lets go by itself after dur (Config.hook.reelMax) or when their rope is gone
-- What it draws:
--   * the screen (yours, first person; at 60 % in third): focus lines, 110 white needles painted toward the rope's end
--     (vfx_reel_lines, two copies at different turns, re-dealt 15 times a second like anime boiling lines), ramping with
--     your real speed: faint on a pull, strong on the super reel. Under the HUD (DisplayOrder -1), over SpeedLines.
--   * the FOV push, the super reel only: up to SUPER_FOV degrees by speed, through the player attribute ReelFov, which
--     SpeedLines adds to its FOV kick and eases (in and out) with it
--   * the body (yours in third person, everyone else's): thin white wind streaks left along the path (the pack's wind
--     streaks, vfx_hunt_speed_streaks, 2x2 random) and a short pale trail; the rope thinner and brighter while it reels
--     (taut), with a little flutter at the start
--   * sounds, recordings only: the rope's snap (ropesnap) and, on the super reel, a zip (slap_whoosh, pitched up) at the
--     start; a wind rush (Pro Sound Effects "Plasma Trails Constant Airy Whooshing Windy 1") rising with your speed; the
--     arrival thump (land), under the kick's own hit when a kick fires there
-- Settings: gfx.speedLines off = no lines and no body streaks; fov.kick off = no FOV push; "gfx.particles" thins the
-- streaks and the lines; a reduce-motion setting (a11y.reduceMotion, when the settings page has it) = neither lines nor
-- FOV push. Cheap: while nothing reels, nothing runs; while one does, one RenderStepped (number maths a frame, the two
-- line labels 15 times a second, the rush's volume, the attribute when it changes); everything is destroyed after.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Sfx: any = nil
pcall(function() Sfx = require(script.Parent:WaitForChild("Sfx", 10)) end)
local Config: any = nil
pcall(function() Config = require(ReplicatedStorage:WaitForChild("Jankfire", 10):WaitForChild("Config", 10)) end)

local ReelFx = {}
local me = Players.LocalPlayer

local LINES = "rbxassetid://93020724078686" -- vfx_reel_lines (tools/roblox/vfx/kick/reel_lines.py)
local STREAKS = "rbxassetid://105765754126014" -- vfx_hunt_speed_streaks: 2x2, drawn upright (VelocityParallel)
local RUSH = "rbxassetid://9125742111" -- PSE "Plasma Trails Constant Airy Whooshing Windy 1" (18 s, constant)
local SUPER_FOV = 9
local TICK = 1 / 15
ReelFx.SUPER_FOV = SUPER_FOV

-- ---------------------------------------------------------------- settings
local SettingsMod: any = nil
local function setting(key: string, default: any): any
	if SettingsMod == nil then
		local m = script.Parent:FindFirstChild("Settings")
		local ok, res = false, nil
		if m and m:IsA("ModuleScript") then ok, res = pcall(require, m) end
		SettingsMod = if ok and type(res) == "table" and type(res.get) == "function" then res else false
	end
	if not SettingsMod then return default end
	local ok, v = pcall(SettingsMod.get, key)
	if ok and v ~= nil then return v end
	return default
end
local function amount(): number
	local k = setting("gfx.particles", 1)
	return if type(k) == "number" then math.clamp(k, 0.25, 1) else 1
end
local function calm(): boolean return setting("a11y.reduceMotion", false) == true end
local function linesOn(): boolean return setting("gfx.speedLines", true) ~= false and not calm() end
local function fovOn(): boolean return setting("fov.kick", true) ~= false and not calm() end

local function NS(...: number): NumberSequence
	local a = { ... }
	local k = {}
	for i = 1, #a, 2 do table.insert(k, NumberSequenceKeypoint.new(a[i], a[i + 1])) end
	return NumberSequence.new(k)
end
local function rootOf(m: Model?): BasePart?
	local r = m and m:FindFirstChild("HumanoidRootPart")
	return if r and r:IsA("BasePart") then r else nil
end
local function sound(name: string, at: Vector3?, vol: number, pitch: number?)
	if Sfx and Sfx.play then pcall(Sfx.play, name, at, vol, pitch) end
end
ReelFx.LAB_FP = false -- (the VFX lab's first-person reel moves the camera itself: it counts as first person)
local function firstPerson(): boolean
	if ReelFx.LAB_FP then return true end
	local cam = workspace.CurrentCamera
	local head = me.Character and me.Character:FindFirstChild("Head") :: BasePart?
	return cam ~= nil and head ~= nil and (cam.CFrame.Position - head.Position).Magnitude < 1.6
end

-- ---------------------------------------------------------------- the screen's lines
local gui = Instance.new("ScreenGui")
gui.Name = "JankReelLines"; gui.ResetOnSpawn = false; gui.IgnoreGuiInset = true; gui.DisplayOrder = -1
gui.Enabled = false
gui.Parent = me:WaitForChild("PlayerGui")
local function lineLabel(name: string): ImageLabel
	local l = Instance.new("ImageLabel")
	l.Name = name; l.BackgroundTransparency = 1; l.BorderSizePixel = 0; l.Image = LINES
	l.ScaleType = Enum.ScaleType.Stretch; l.AnchorPoint = Vector2.new(0.5, 0.5); l.ImageTransparency = 1
	l.Parent = gui
	return l
end
local LA, LB = lineLabel("LinesA"), lineLabel("LinesB")
local rng = Random.new()

-- ---------------------------------------------------------------- a body's streaks, trail and taut rope
type Body = { ch: Model, part: Part, em: ParticleEmitter, trail: Trail, atts: { Attachment }, rope: Beam?,
	ropeWas: { w0: number, w1: number, le: number, seg: number }?, kind: string, flutterT: number, untilT: number,
	rush: Sound?, own: boolean }
local bodies: { [Model]: Body } = {}

-- the rope: yours is Move's (a Beam in Terrain from your hand), anyone else's the server's (Rope_<UserId>)
local function ropeOf(ch: Model): Beam?
	local p = Players:GetPlayerFromCharacter(ch)
	if p and p ~= me then
		local b = workspace.Terrain:FindFirstChild("Rope_" .. p.UserId)
		return if b and b:IsA("Beam") then b else nil
	end
	for _, c in workspace.Terrain:GetChildren() do
		if c:IsA("Beam") and c.Enabled and c.Attachment0 and c.Attachment0:IsDescendantOf(ch) then return c end
	end
	-- (the lab's bodies: their own rope, named so)
	local b = workspace.Terrain:FindFirstChild("ReelLabRope_" .. ch.Name)
	return if b and b:IsA("Beam") then b else nil
end

local function bodyOn(ch: Model, kind: string, toward: Vector3?, own: boolean): Body?
	local root = rootOf(ch)
	if not root then return nil end
	local old = bodies[ch]
	if old then old.kind = kind; return old end
	local travel = if toward and (toward - root.Position).Magnitude > 0.5 then (toward - root.Position).Unit else root.CFrame.LookVector
	-- the streaks: from a box round the body (a massless part welded on), left behind along the path, flying back
	local p = Instance.new("Part")
	p.Name = "ReelStreaks"; p.Massless = true; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false
	p.CastShadow = false; p.Transparency = 1; p.Size = Vector3.new(3, 4.5, 3)
	p.CFrame = CFrame.lookAt(root.Position, root.Position + travel, if math.abs(travel.Y) > 0.97 then Vector3.xAxis else Vector3.yAxis)
	local w = Instance.new("WeldConstraint")
	w.Part0, w.Part1 = root, p
	w.Parent = p
	local em = Instance.new("ParticleEmitter")
	em.Texture = STREAKS
	em.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid2x2; em.FlipbookMode = Enum.ParticleFlipbookMode.Random
	em.FlipbookFramerate = NumberRange.new(0); em.FlipbookStartRandom = true
	pcall(function() (em :: any).FlipbookBlendFrames = false end)
	em.Orientation = Enum.ParticleOrientation.VelocityParallel; em.EmissionDirection = Enum.NormalId.Back
	em.SpreadAngle = Vector2.new(3, 3); em.Speed = NumberRange.new(6, 10); em.Drag = 2
	em.Lifetime = NumberRange.new(0.16, 0.24); em.Size = NS(0, 0.55, 1, 0.35); em.Squash = NumberSequence.new(-1.5)
	em.Transparency = NS(0, 1, 0.15, 0.35, 0.7, 0.55, 1, 1); em.Color = ColorSequence.new(Color3.new(1, 1, 1))
	em.LightEmission = 0.5; em.LightInfluence = 0; em.Brightness = 1; em.LockedToPart = false; em.Rate = 0
	em.Enabled = linesOn()
	em.Parent = p
	p.Parent = ch
	-- the trail: a short pale streak behind the body (as the yank's)
	local t0 = Instance.new("Attachment"); t0.Name = "ReelTrailTop"; t0.Position = Vector3.new(0, 1.2, 0); t0.Parent = root
	local t1 = Instance.new("Attachment"); t1.Name = "ReelTrailLow"; t1.Position = Vector3.new(0, -1, 0); t1.Parent = root
	local tr = Instance.new("Trail")
	tr.Name = "ReelTrail"; tr.Attachment0, tr.Attachment1 = t0, t1
	tr.Color = ColorSequence.new(Color3.fromRGB(246, 248, 252), Color3.fromRGB(188, 196, 208))
	tr.Transparency = NS(0, if kind == "super" then 0.45 else 0.7, 1, 1)
	tr.WidthScale = NS(0, 1, 1, 0.2); tr.Lifetime = if kind == "super" then 0.16 else 0.1; tr.MinLength = 0.1
	tr.LightEmission = 0.4; tr.LightInfluence = 0; tr.FaceCamera = true
	tr.Parent = root
	local b: Body = { ch = ch, part = p, em = em, trail = tr, atts = { t0, t1 }, rope = nil, ropeWas = nil, kind = kind,
		flutterT = os.clock(), untilT = math.huge, rush = nil, own = own }
	-- the rope, taut: thinner and brighter while it reels (put back after), and a flutter at the start (Segments for it)
	local rope = ropeOf(ch)
	if rope then
		b.rope = rope
		b.ropeWas = { w0 = rope.Width0, w1 = rope.Width1, le = rope.LightEmission, seg = rope.Segments }
		rope.Width0, rope.Width1 = rope.Width0 * 0.7, rope.Width1 * 0.7
		rope.LightEmission = math.max(rope.LightEmission, 0.6)
		rope.Segments = 12
	end
	bodies[ch] = b
	return b
end

local function bodyOff(ch: Model)
	local b = bodies[ch]
	if not b then return end
	bodies[ch] = nil
	b.em.Enabled = false
	b.trail.Enabled = false
	local rope, was = b.rope, b.ropeWas
	if rope and was and rope.Parent then
		rope.Width0, rope.Width1, rope.LightEmission = was.w0, was.w1, was.le
		rope.CurveSize0, rope.CurveSize1 = 0, 0
		rope.Segments = was.seg
	end
	local rush = b.rush
	if rush then rush:Destroy() end
	task.delay(0.45, function()
		b.part:Destroy(); b.trail:Destroy()
		for _, a in b.atts do a:Destroy() end
	end)
end

-- ---------------------------------------------------------------- your own reel
type Own = { kind: string, point: Vector3, speed: number, k: number, stopping: boolean, stopT: number, fov: number, updT: number }
local QUIET = 0.6 -- (s: no update for this long and it stops by itself, a missed stop never leaves the lines up; 4 Dec lab)
local own: Own? = nil
local rush: Sound? = nil
local conn: RBXScriptConnection? = nil
local lastTick = 0

local function ownRush(): Sound
	if rush and rush.Parent then return rush end
	local s = Instance.new("Sound")
	s.Name = "ReelRush"; s.SoundId = RUSH; s.Looped = true; s.Volume = 0
	s.Parent = SoundService -- (SettingsApply puts it in EFFECTS)
	rush = s
	return s
end

local function setFov(v: number)
	local r = math.floor(v * 2 + 0.5) / 2
	local cur = me:GetAttribute("ReelFov")
	if r <= 0 then
		if cur ~= nil then me:SetAttribute("ReelFov", nil) end
	elseif cur ~= r then
		me:SetAttribute("ReelFov", r)
	end
end

-- the lines, placed on the rope's end (on screen, held within the middle 70 %), 2 x its distance to the far corner
-- across at full strength (larger, so the lines reach in less, as it fades)
local function drawLines(k: number, point: Vector3)
	local cam = workspace.CurrentCamera
	if not cam or k <= 0.01 or not linesOn() then
		if gui.Enabled then gui.Enabled = false end
		return
	end
	local vp = cam.ViewportSize
	local sp, inFront = cam:WorldToViewportPoint(point)
	local cx, cy = vp.X / 2, vp.Y / 2
	local fx, fy = cx, cy
	if inFront then
		fx = math.clamp(sp.X, vp.X * 0.15, vp.X * 0.85)
		fy = math.clamp(sp.Y, vp.Y * 0.15, vp.Y * 0.85)
	end
	local far = 0
	for _, c in { Vector2.zero, Vector2.new(vp.X, 0), Vector2.new(0, vp.Y), vp } do
		far = math.max(far, (c - Vector2.new(fx, fy)).Magnitude)
	end
	local d = 2 * far * (1 + 0.6 * (1 - k))
	local pos, size = UDim2.fromOffset(fx, fy), UDim2.fromOffset(d, d)
	local a = k * (0.6 + 0.4 * amount()) * (if firstPerson() then 1 else 0.6)
	LA.Position, LB.Position = pos, pos
	LA.Size, LB.Size = size, size
	LA.Rotation = rng:NextNumber(0, 360)
	LB.Rotation = LA.Rotation + rng:NextNumber(4, 9)
	LA.ImageTransparency = 1 - 0.85 * a
	LB.ImageTransparency = 1 - 0.4 * a
	if not gui.Enabled then gui.Enabled = true end
end

local function step(dt: number)
	local now = os.clock()
	-- your own
	local o = own
	if o and not o.stopping and now - o.updT > QUIET then
		o.stopping, o.stopT = true, now
		local ch = me.Character
		if ch then bodyOff(ch) end
	end
	if o then
		local want = 0
		if not o.stopping then
			want = if o.kind == "super" then math.clamp((o.speed - 30) / 80, 0, 1) else math.clamp((o.speed - 30) / 60, 0, 1) * 0.45
		end
		o.k += (want - o.k) * math.min(1, dt * (if o.stopping then 14 else 10))
		if now - lastTick >= TICK then
			lastTick = now
			drawLines(o.k, o.point)
			-- (first person: no streaks round your own body, they'd sit on the lens; the lines are yours there)
			local b = me.Character and bodies[me.Character]
			if b then
				local fp = firstPerson()
				local r = if linesOn() and not fp then 45 * o.k * amount() else 0
				if math.abs(b.em.Rate - r) > 1 then b.em.Rate = r end
				if b.trail.Enabled == fp then b.trail.Enabled = not fp end
			end
		end
		-- the FOV push (the super reel), eased again by SpeedLines
		o.fov = if o.kind == "super" and fovOn() and not o.stopping then SUPER_FOV * math.clamp((o.speed - 30) / 80, 0, 1) else 0
		setFov(o.fov)
		-- the rush: louder and a little faster with your speed
		local s = rush
		if s then
			local kw = if o.stopping then 0 else math.clamp((o.speed - 20) / 100, 0, 1) ^ 1.2
			s.Volume += ((kw * (if o.kind == "super" then 0.55 else 0.3)) - s.Volume) * math.min(1, dt * 8)
			s.PlaybackSpeed = 0.9 + 0.35 * kw
			if o.stopping and s.Volume < 0.01 then s:Stop() end
		end
		if o.stopping and o.k < 0.02 and now - o.stopT > 0.25 then
			own = nil
			gui.Enabled = false
			setFov(0)
			if s then s:Stop(); s.Volume = 0 end
		end
	end
	-- every reeling body: the rope's flutter at the start, someone else's end
	for ch, b in bodies do
		local rope = b.rope
		if rope and rope.Parent then
			local ft = now - b.flutterT
			if ft < 0.35 then
				local amp = (if b.kind == "super" then 1.1 else 0.6) * (1 - ft / 0.35)
				local w = math.sin(ft * 55) * amp
				rope.CurveSize0, rope.CurveSize1 = w, -w * 0.6
			elseif rope.CurveSize0 ~= 0 then
				rope.CurveSize0, rope.CurveSize1 = 0, 0
			end
		end
		if not b.own and (now > b.untilT or not ch.Parent or (b.rope ~= nil and not (b.rope :: Beam).Parent)) then bodyOff(ch) end
	end
	if not own and next(bodies) == nil and conn then
		(conn :: RBXScriptConnection):Disconnect()
		conn = nil
	end
end
local function running()
	if not conn then conn = RunService.RenderStepped:Connect(step) end
end

function ReelFx.start(kind: string, hookPoint: Vector3)
	local k = if kind == "super" then "super" else "pull"
	local o = own
	if o and not o.stopping then
		-- (already reeling: a pull that turns into the super reel gets the super's start)
		if o.kind ~= "super" and k == "super" then
			o.kind = k
			sound("ropesnap", nil, 0.9); sound("slap_whoosh", nil, 0.7, 1.3)
			local b = me.Character and bodies[me.Character]
			if b then b.kind = k; b.flutterT = os.clock() end
		end
		o.point = hookPoint
		o.updT = os.clock()
		return
	end
	own = { kind = k, point = hookPoint, speed = 0, k = if o then o.k else 0, stopping = false, stopT = 0, fov = 0, updT = os.clock() }
	if k == "super" then
		sound("ropesnap", nil, 0.9); sound("slap_whoosh", nil, 0.7, 1.3)
	else
		sound("ropesnap", nil, 0.45)
	end
	local s = ownRush()
	if not s.Playing then s.TimePosition = rng:NextNumber(0, 12); s:Play() end
	local ch = me.Character
	if ch then pcall(bodyOn, ch, k, hookPoint, true) end
	running()
end

function ReelFx.update(speed: number, hookPoint: Vector3?)
	local o = own
	if not o or o.stopping then return end
	o.speed = speed
	o.updT = os.clock()
	if hookPoint then o.point = hookPoint end
end

function ReelFx.stop(arrived: boolean?)
	local o = own
	if not o or o.stopping then return end
	o.stopping, o.stopT = true, os.clock()
	if arrived then sound("land", nil, if o.kind == "super" then 0.9 else 0.55) end
	local ch = me.Character
	if ch then bodyOff(ch) end
end

-- someone else reeling (the server's word), or a body in the lab
function ReelFx.watch(ch: Model, kind: string, hookPoint: Vector3?, dur: number?)
	if ch == me.Character then return end
	local k = if kind == "super" then "super" else "pull"
	local ok, b = pcall(bodyOn, ch, k, hookPoint, false)
	if not ok or not b then return end
	local body = b :: Body
	body.untilT = os.clock() + (dur or (Config and Config.hook and Config.hook.reelMax) or 2.5)
	body.em.Rate = if linesOn() then (if k == "super" then 40 else 14) * amount() else 0
	local root = rootOf(ch)
	if root then
		sound("ropesnap", root.Position, if k == "super" then 0.8 else 0.4)
		if k == "super" then sound("slap_whoosh", root.Position, 0.6, 1.3) end
		if not body.rush then
			local s = Instance.new("Sound")
			s.Name = "ReelRush"; s.SoundId = RUSH; s.Looped = true
			s.Volume = if k == "super" then 0.4 else 0.18
			s.RollOffMode = Enum.RollOffMode.InverseTapered; s.RollOffMinDistance = 10; s.RollOffMaxDistance = 140
			s.Parent = root
			s.TimePosition = rng:NextNumber(0, 12)
			s:Play()
			body.rush = s
		end
	end
	running()
end

function ReelFx.unwatch(ch: Model, arrived: boolean?)
	local b = bodies[ch]
	if not b or b.own then return end
	local root = rootOf(ch)
	if arrived and root then sound("land", root.Position, if b.kind == "super" then 0.8 else 0.5) end
	bodyOff(ch)
end

function ReelFx.active(): boolean return own ~= nil and not (own :: Own).stopping end

return ReelFx
