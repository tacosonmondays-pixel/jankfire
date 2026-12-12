--!strict
-- SLAP GOLF, your side (shared/MiniGames.luau MG.GOLF and MG.L.golf; server/MiniGolf runs the round and owns the
-- dummies). MiniGames.client calls this like the other games' screens.
--   world (everyone near the course): the sounds and the juice of every shot from Ev (the slap's whoosh and smack, a
--          dust puff, the golfer's arm swinging the Hand Slapper; a bouncy post's boing, a rail's bonk; the cup's pop
--          with confetti; out of bounds), and the aim line from the dummy whose shot it is
--   your screen: the hole and its par, each golfer's strokes (this hole, and the round against par), whose shot it is,
--          the power meter while you charge, the result of each shot, the card between holes and at the end; in the
--          lobby the golfers and START (the first one in starts the round); AGAIN after a round
--   the camera: behind your dummy along your aim while it's your shot (turn it to aim), chasing a dummy in flight,
--          over the course in the lobby and between holes
--   keys: A / D or the arrow keys (or drag with the right button) aim, hold click or Space to charge, let go to slap.
--          a pad: the left stick aims, hold RT (or A) to charge. a phone: drag to aim, hold SLAP
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local UIS = game:GetService("UserInputService")
local TweenService = game:GetService("TweenService")
local MG = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("MiniGames")) :: any

local M = {}
local me = Players.LocalPlayer
local L = MG.L.golf
local GB = MG.GOLF
local function now(): number return workspace:GetServerTimeNow() end
local function flat(v: Vector3): Vector3 return Vector3.new(v.X, 0, v.Z) end
local function dirOf(yaw: number): Vector3 return Vector3.new(-math.sin(yaw), 0, -math.cos(yaw)) end

-- ------------------------------------------------------------------ reading the course
local function cardOf(model: Model, s: string): { number }
	local c = model:GetAttribute(s .. "_card")
	local out = {}
	if type(c) == "string" then for n in string.gmatch(c, "%-?%d+") do table.insert(out, tonumber(n) or 0) end end
	return out
end
local function orderOf(model: Model): { string }
	local o = model:GetAttribute("Order")
	local out = {}
	if type(o) == "string" then for s in string.gmatch(o, "[A-D]") do table.insert(out, s) end end
	return out
end
local function dummyTorso(model: Model, s: string): BasePart?
	local d = model:FindFirstChild("Dummy_" .. s)
	return d and d:FindFirstChild("UpperTorso") :: BasePart?
end
local function holePart(model: Model, i: number, name: string): BasePart?
	local course = model:FindFirstChild("Course")
	local h = course and course:FindFirstChild("Hole" .. i)
	return h and h:FindFirstChild(name) :: BasePart?
end
-- a golfer's body: a person's character, or a Studio stand-in's
local function golferBody(model: Model, s: string): Model?
	local id = model:GetAttribute("Id")
	for _, p in Players:GetPlayers() do
		if p:GetAttribute("MiniGameId") == id and p:GetAttribute("MiniSide") == s and p.Character then return p.Character end
	end
	for _, c in model:GetChildren() do
		if c:IsA("Model") and c.Name == "StandIn" and c:GetAttribute("MiniSide") == s then return c end
	end
	return nil
end
-- each hole's par: the course's own (the model's Pars, "3,3,4,..."; the wing has nine), else the six-hole bed's
local function parsOf(model: Model): { number }
	local p = model:GetAttribute("Pars")
	local out = {}
	if type(p) == "string" then for n in string.gmatch(p, "%d+") do table.insert(out, tonumber(n) or 3) end end
	if #out == 0 then for _, h in GB.HOLES do table.insert(out, h.par) end end
	return out
end
local function vsPar(model: Model, card: { number }): (number, number)
	local strokes, par = 0, 0
	local pars = parsOf(model)
	for i, n in card do
		if n > 0 then strokes += n; par += pars[i] or 0 end
	end
	return strokes, strokes - par
end
local function parText(d: number): string return if d == 0 then "E" elseif d > 0 then "+" .. d else tostring(d) end

-- ------------------------------------------------------------------ the golfer's arm (the swing everyone sees)
local function joint(ch: Model, partName: string, name: string): (Instance?, CFrame)
	local p = ch:FindFirstChild(partName)
	local j = p and p:FindFirstChild(name)
	if not j then return nil, CFrame.identity end
	if j:IsA("Motor6D") then return j, j.C0 - j.C0.Position end
	if j:IsA("AnimationConstraint") then
		local a0 = (j :: AnimationConstraint).Attachment0
		return j, if a0 then a0.CFrame - a0.CFrame.Position else CFrame.identity
	end
	return nil, CFrame.identity
end
-- the arm's turn (degrees, in the body's frame: +x raises it forward) at a moment of the swing; nil = its own animation
local WIND = { -55, 10, 38 }
local HIT = { 78, -28, 12 }
local FOLLOW = { 100, -45, 8 }
local function lerp3(a: { number }, b: { number }, u: number): { number }
	u = math.clamp(u, 0, 1)
	u = u * u * (3 - 2 * u)
	return { a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u, a[3] + (b[3] - a[3]) * u }
end
local REST = { 0, 0, 0 }
local swings: { [Model]: { t0: number, from: { number } } } = {}
local winds: { [Model]: number } = {} -- (your own charge: the arm goes back as the meter fills)
local function armAt(ch: Model): ({ number }?, number)
	local s = swings[ch]
	if s then
		local t = os.clock() - s.t0
		if t < 0.09 then return lerp3(s.from, HIT, t / 0.09), 0.6 end
		if t < 0.2 then return HIT, 0.6 end
		if t < 0.36 then return lerp3(HIT, FOLLOW, (t - 0.2) / 0.16), 0.3 end
		if t < 0.75 then return lerp3(FOLLOW, REST, (t - 0.36) / 0.39), 0.3 end
		swings[ch] = nil
	end
	local w = winds[ch]
	if w and w > 0 then return lerp3(REST, WIND, w), 0.5 end
	return nil, 0
end
local function applyArm(ch: Model, turn: { number }, elbow: number)
	local hum = ch:FindFirstChildOfClass("Humanoid")
	local r6 = hum ~= nil and hum.RigType == Enum.HumanoidRigType.R6
	local sj, sf = joint(ch, if r6 then "Torso" else "RightUpperArm", if r6 then "Right Shoulder" else "RightShoulder")
	if sj then
		local rot = CFrame.Angles(math.rad(turn[1]), math.rad(turn[2]), math.rad(turn[3]));
		(sj :: any).Transform = sf:Inverse() * rot * sf
	end
	if not r6 then
		local ej, ef = joint(ch, "RightLowerArm", "RightElbow")
		if ej then (ej :: any).Transform = ef:Inverse() * CFrame.Angles(math.rad(elbow * 40), 0, 0) * ef end
	end
end
RunService.Stepped:Connect(function()
	for ch in swings do
		local turn, e = armAt(ch)
		if turn and ch.Parent then applyArm(ch, turn, e) end
	end
	for ch, w in winds do
		if not swings[ch] and w > 0 and ch.Parent then applyArm(ch, lerp3(REST, WIND, w), 0.5) end
	end
end)

-- ------------------------------------------------------------------ the juice
local function burst(at: Vector3, opts: { [string]: any }, n: number, life: number)
	local p = Instance.new("Part")
	p.Name = "GolfFx"; p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.Transparency = 1
	p.Size = Vector3.new(0.2, 0.2, 0.2); p.CFrame = CFrame.new(at)
	local e = Instance.new("ParticleEmitter")
	e.Enabled = false
	for k, v in opts do (e :: any)[k] = v end
	e.Parent = p
	p.Parent = workspace
	e:Emit(n)
	task.delay(life, function() p:Destroy() end)
end
local function dust(at: Vector3)
	burst(at, {
		Texture = "rbxasset://textures/particles/smoke_main.dds",
		Color = ColorSequence.new(Color3.fromRGB(214, 202, 178)),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.8), NumberSequenceKeypoint.new(1, 2.6) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 1) }),
		Lifetime = NumberRange.new(0.45, 0.7), Speed = NumberRange.new(5, 9), SpreadAngle = Vector2.new(180, 25),
		Drag = 5, Acceleration = Vector3.new(0, 2, 0), LightInfluence = 0.6,
	}, 16, 1.2)
end
local function splash(at: Vector3)
	burst(at, {
		Texture = "rbxasset://textures/particles/smoke_main.dds",
		Color = ColorSequence.new(Color3.fromRGB(214, 232, 240)),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.6), NumberSequenceKeypoint.new(1, 1.8) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(1, 1) }),
		Lifetime = NumberRange.new(0.5, 0.8), Speed = NumberRange.new(10, 16), SpreadAngle = Vector2.new(25, 25),
		Acceleration = Vector3.new(0, -50, 0), LightInfluence = 0.5, EmissionDirection = Enum.NormalId.Top,
	}, 28, 1.3)
end
local function confetti(at: Vector3)
	burst(at, {
		Color = ColorSequence.new({
			ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 196, 61)), ColorSequenceKeypoint.new(0.25, Color3.fromRGB(236, 232, 224)),
			ColorSequenceKeypoint.new(0.5, Color3.fromRGB(128, 152, 106)), ColorSequenceKeypoint.new(0.75, Color3.fromRGB(150, 62, 58)),
			ColorSequenceKeypoint.new(1, Color3.fromRGB(58, 84, 140)) }),
		Size = NumberSequence.new(0.32), Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.8, 0), NumberSequenceKeypoint.new(1, 1) }),
		Lifetime = NumberRange.new(1.2, 1.8), Speed = NumberRange.new(22, 34), SpreadAngle = Vector2.new(28, 28),
		Acceleration = Vector3.new(0, -34, 0), Drag = 1.2, Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-260, 260),
		EmissionDirection = Enum.NormalId.Top, LightInfluence = 0.4,
	}, 70, 2.2)
end
-- the flash on a slapped dummy, and the Slapper's hand squashing on the smack
local function flash(model: Model)
	local h = Instance.new("Highlight")
	h.FillColor = Color3.new(1, 1, 1); h.OutlineTransparency = 1; h.FillTransparency = 0.35
	h.DepthMode = Enum.HighlightDepthMode.Occluded
	h.Parent = model
	TweenService:Create(h, TweenInfo.new(0.18, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { FillTransparency = 1 }):Play()
	task.delay(0.2, function() h:Destroy() end)
end
local function squash(ch: Model?)
	local prop = ch and ch:FindFirstChild("MiniSlapper")
	if not prop then return end
	for _, d in prop:GetDescendants() do
		if d:IsA("BasePart") and d.Name ~= "Root" and (string.find(string.lower(d.Name), "hand", 1, true) or string.find(string.lower(d.Name), "palm", 1, true)) then
			local s = d.Size
			local t1 = TweenService:Create(d, TweenInfo.new(0.06, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = Vector3.new(s.X * 1.3, s.Y * 0.6, s.Z * 1.25) })
			t1:Play()
			t1.Completed:Connect(function()
				TweenService:Create(d, TweenInfo.new(0.22, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Size = s }):Play()
			end)
		end
	end
end

-- ------------------------------------------------------------------ the world (everyone)
function M.world(model: Model, api: any): ((number) -> ())?
	local root = model:WaitForChild("Root", 10) :: BasePart?
	if not root then return nil end
	local last: string? = nil
	local function sfx(name: string, at: Vector3?, vol: number?, pitch: number?) api.Sfx.play(name, at, vol, pitch) end
	model:GetAttributeChangedSignal("Ev"):Connect(function()
		local e = model:GetAttribute("Ev")
		if type(e) ~= "string" or e == last then return end
		last = e
		local _, kind, side, x = string.match(e, "^(%d+):(%a+):([^:]+):(.*)$")
		if not kind or not side then return end
		local torso = dummyTorso(model, side)
		local at = if torso then torso.Position else root.Position
		local mine = me:GetAttribute("MiniGameId") == model:GetAttribute("Id")
		if kind == "slap" then
			local power = tonumber(x) or 0.5
			local body = golferBody(model, side)
			if body then
				swings[body] = { t0 = os.clock(), from = WIND }
				winds[body] = nil
				squash(body)
			end
			sfx("slap_whoosh", at, 0.6)
			task.delay(0.07, function() sfx("slap_hit", at, 0.6 + 0.4 * power, 1.05 - 0.15 * power) end)
			local d = model:FindFirstChild("Dummy_" .. side)
			if d and d:IsA("Model") then flash(d) end
			dust(at - Vector3.new(0, 2, 0))
			if mine and side == me:GetAttribute("MiniSide") then api.shake(0.01 + 0.02 * power, 0.22) end
		elseif kind == "boing" then
			sfx("boing", at, 0.7)
		elseif kind == "bonk" then
			sfx("bonk", at, 0.45)
		elseif kind == "cup" then
			local i = model:GetAttribute("Hole") :: number? or 1
			local cup = holePart(model, i, "Cup")
			local c = if cup then cup.Position else at
			sfx("popper", c, 0.8)
			sfx("pop", c, 0.7)
			if model:GetAttribute("Course") == "wing" then sfx("golf_cup", c, 0.8) end
			confetti(c + Vector3.new(0, 0.5, 0))
			local fl = holePart(model, i, "Flag")
			if fl then
				local cf = fl.CFrame
				local t = TweenService:Create(fl, TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, 3, true), { CFrame = cf * CFrame.Angles(0, 0, math.rad(14)) })
				t:Play()
				t.Completed:Connect(function() fl.CFrame = cf end)
			end
		elseif kind == "oob" then
			sfx("whoops", at, 0.6)
		elseif kind == "water" then
			sfx("splash", at, 0.8)
			splash(at)
		elseif kind == "tp" then
			-- (the gate's whoosh where it went in and where it came out: both glows flash)
			sfx("golf_tp", at, 0.8)
			local pair = tonumber(x)
			local course = model:FindFirstChild("Course")
			if course and pair then
				for _, g in course:GetDescendants() do
					if g:IsA("BasePart") and g:GetAttribute("Pair") == pair then
						local t0 = g.Transparency
						g.Transparency = 0
						TweenService:Create(g, TweenInfo.new(0.6), { Transparency = t0 }):Play()
						if g.Name == "GateOutGlow" then sfx("golf_tp", g.Position, 0.6) end
					end
				end
			end
		elseif kind == "done" then
			-- (11 Dec, the owner: "No ai sfx", real recordings only, nothing synthetic: loot_win_rare is a synth tone. A real
			-- party popper, Freesound CC0)
			sfx("popper", root.Position + Vector3.new(0, 8, 0), 0.6)
		end
	end)
	-- the aim line: round dots from the dummy whose shot it is, along the aim, on the lawn, a diamond at the end
	-- (critic round 4: one short solid stick read as a club in the golfer's hand: dots, longer, the flags' amber, the
	-- course's one accent; cream vanished on the stone tee mats)
	local AIM_COL = Color3.fromRGB(255, 196, 61)
	local aimF = Instance.new("Folder")
	aimF.Name = "GolfAimDots"
	local function aimPart(name: string, size: Vector3): Part
		local d = Instance.new("Part")
		d.Name = name; d.Anchored = true; d.CanCollide = false; d.CanQuery = false; d.CanTouch = false
		d.CastShadow = false; d.Material = Enum.Material.SmoothPlastic; d.Color = AIM_COL
		d.Transparency = 1; d.Size = size; d.Parent = aimF
		return d
	end
	local DOT_GAP = 1.25
	local dots: { Part } = {}
	for k = 1, 16 do
		local d = aimPart("GolfAimDot", Vector3.new(0.06, 0.62, 0.62))
		d.Shape = Enum.PartType.Cylinder
		dots[k] = d
	end
	local tip = aimPart("GolfAimTip", Vector3.new(1.0, 0.06, 1.0))
	aimF.Parent = workspace
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	model.Destroying:Connect(function() aimF:Destroy() end)
	-- THE GRAND's wing: what moves while a round runs (the server moves the bars, gates and belts' grip; these are
	-- looks only): the fans under the vents' grilles turn, their streamers stand up and flutter, the belts' chevrons
	-- run, the gates' glows breathe, the fans hum (a looped recording at each vent)
	local wing: any = nil
	local function wingSetup()
		local course = model:FindFirstChild("Course")
		if not course or model:GetAttribute("Course") ~= "wing" then return end
		wing = { fans = {}, streamers = {}, chev = {}, glows = {}, hums = {} }
		local belts = {}
		for _, d in course:GetDescendants() do
			if not d:IsA("BasePart") then continue end
			if d.Name == "Fan" then table.insert(wing.fans, { p = d, cf = d.CFrame })
			elseif d.Name == "Streamer" then
				local r = d:GetAttribute("Root")
				if typeof(r) == "Vector3" then table.insert(wing.streamers, { p = d, root = r, h = d.Size.Y, ph = math.random() * 6 }) end
			elseif d.Name == "Belt" then
				local dir = d:GetAttribute("BeltDir")
				if typeof(dir) == "Vector3" then
					local u = dir.Unit
					local lv = d.CFrame:VectorToObjectSpace(u)
					local len = math.abs(lv.X) * d.Size.X + math.abs(lv.Z) * d.Size.Z
					table.insert(belts, { p = d, dir = u, len = len, start = d.Position - u * len / 2, speed = tonumber(d:GetAttribute("BeltSpeed")) or 8 })
				end
			elseif d.Name == "GateInGlow" or d.Name == "GateOutGlow" then table.insert(wing.glows, { p = d, t0 = d.Transparency })
			elseif d.Name == "Wind" then
				local lib = ReplicatedStorage:FindFirstChild("JankfireSounds")
				local src = lib and lib:FindFirstChild("golf_fan")
				if src and src:IsA("Sound") then
					local snd = src:Clone()
					snd.Looped = true
					snd.RollOffMode = Enum.RollOffMode.InverseTapered; snd.RollOffMinDistance = 8; snd.RollOffMaxDistance = 70
					snd.Parent = d
					table.insert(wing.hums, snd)
				end
			end
		end
		for _, d in course:GetDescendants() do
			if d:IsA("BasePart") and d.Name == "Chevron" then
				local best, bb = math.huge, nil
				for _, b in belts do
					local dd = (d.Position - b.p.Position).Magnitude
					if dd < best then best, bb = dd, b end
				end
				if bb then table.insert(wing.chev, { p = d, b = bb, a0 = (d.Position - bb.start):Dot(bb.dir), cf = d.CFrame }) end
			end
		end
	end
	task.defer(wingSetup)
	local wingT = 0
	local tried = os.clock()
	local function wingStep(dt: number)
		if not wing then
			-- (the course may stream in after the table: look again now and then)
			if os.clock() - tried > 2 then tried = os.clock(); wingSetup() end
			return
		end
		local live = model:GetAttribute("State") == "play" or model:GetAttribute("State") == "between"
		if live then wingT += dt end
		for _, f in wing.fans do f.p.CFrame = f.cf * CFrame.Angles(0, if live then wingT * 14 else 0, 0) end
		for _, st in wing.streamers do
			local lean = if live then 0.18 * math.sin(wingT * 11 + st.ph) else 1.35
			local twist = if live then 0.12 * math.sin(wingT * 7.3 + st.ph * 2) else 0.2
			st.p.CFrame = CFrame.new(st.root) * CFrame.Angles(lean, twist, 0.1 * math.sin(wingT * 9 + st.ph)) * CFrame.new(0, st.h / 2, 0)
		end
		for _, c in wing.chev do
			local b = c.b
			local a = if live then (c.a0 + wingT * b.speed) % b.len else c.a0
			c.p.CFrame = c.cf + b.dir * (a - c.a0)
		end
		for _, g in wing.glows do g.p.Transparency = math.clamp(g.t0 + 0.12 * math.sin(os.clock() * 3), 0, 1) end
		for _, h in wing.hums do
			if live and not h.IsPlaying then h:Play() elseif not live and h.IsPlaying then h:Stop() end
		end
	end
	return function(_dt: number)
		wingStep(_dt)
		local turn = model:GetAttribute("Turn")
		local show = model:GetAttribute("State") == "play" and model:GetAttribute("Phase") == "aim" and type(turn) == "string" and turn ~= ""
		local torso = show and dummyTorso(model, turn :: string)
		if not torso then
			for _, dt in dots do dt.Transparency = 1 end
			tip.Transparency = 1
			return
		end
		local mineTurn = me:GetAttribute("MiniGameId") == model:GetAttribute("Id") and me:GetAttribute("MiniSide") == turn
		local yaw = if mineTurn and M.aimYaw then M.aimYaw else (model:GetAttribute("Aim") :: number? or 0)
		local d = dirOf(yaw)
		params.FilterDescendantsInstances = { model:FindFirstChild("Course") :: Instance }
		local hit = workspace:Raycast(torso.Position + Vector3.new(0, 1, 0), Vector3.new(0, -10, 0), params)
		local y = if hit then hit.Position.Y + 0.06 else torso.Position.Y - 2.5
		-- (critic rounds 3-4: 3 studs hid behind the golfers) 9 studs at rest, out to 18 at full power
		local len = 9 + (if mineTurn then (M.charge or 0) * 9 else 0)
		local from = Vector3.new(torso.Position.X, y, torso.Position.Z) + d * 1.2
		for k, dt in dots do
			local u = (k - 0.5) * DOT_GAP
			if u < len then
				-- (a flat disc: the cylinder's axis up)
				dt.CFrame = CFrame.new(from + d * u) * CFrame.Angles(0, 0, math.rad(90))
				dt.Transparency = 0.1
			else
				dt.Transparency = 1
			end
		end
		tip.CFrame = CFrame.lookAt(from + d * (len + 0.4), from + d * (len + 1.4)) * CFrame.Angles(0, math.rad(45), 0)
		tip.Transparency = 0.1
	end
end

-- ------------------------------------------------------------------ your screen
local S: { [string]: any } = {}
M.aimYaw = nil :: number?
M.charge = nil :: number?

local function send(api: any, d: any) api.send(d) end

local function myTurn(): boolean
	local m = S.model
	return m ~= nil and m:GetAttribute("State") == "play" and m:GetAttribute("Phase") == "aim" and m:GetAttribute("Turn") == S.side
end

local function charge(on: boolean)
	if on then
		if not myTurn() or S.charging then return end
		S.charging = true
		S.chargeT = os.clock()
		S.meter.Visible = true
		return
	end
	if not S.charging then return end
	S.charging = false
	S.meter.Visible = false
	local p = M.charge or 0
	M.charge = nil
	local body = me.Character
	if body then winds[body] = nil end
	if myTurn() then send(S.api, { op = "slap", yaw = M.aimYaw or 0, power = p }) end
end

-- ------------------------------------------------------------------ the camera's view
-- (3 Dec 2026, the owner: "make sure the walls don't obstruct your vision, sometimes the walls block the camera view")
-- while it's a shot and while a dummy flies, the camera frames the dummy and the hole's cup: it pulls back and up, in
-- steps, until both fit (under the wing's roof). a wall, slab or column of the room between the dummy and where the
-- camera wants to be brings the camera in front of it (never inside one); anything else between the camera and the
-- dummy or the cup (a rail, a gate, a bed, a lamp) fades to FADE through LocalTransparencyModifier, eased, and comes
-- back when it's clear
local FADE = 0.8
local fades: { [BasePart]: number } = {}
local function fadeReset()
	for p in fades do if p.Parent then p.LocalTransparencyModifier = 0 end end
	table.clear(fades)
end
local function inView(cf: CFrame, p: Vector3, fov: number, aspect: number): boolean
	local l = cf:PointToObjectSpace(p)
	if l.Z > -0.5 then return false end
	local ty = math.tan(math.rad(fov / 2)) * 0.8
	return math.abs(l.Y / -l.Z) < ty and math.abs(l.X / -l.Z) < ty * aspect
end
-- the room's own big pieces (the hub builders' parts carry Hub): the camera stays in front of them
local function solid(p: BasePart): boolean
	return p:GetAttribute("Hub") ~= nil and (p.Size.Y > 6 or (p.Size.X > 10 and p.Size.Z > 10))
end
local function skipList(model: Model): { Instance }
	local list: { Instance } = {}
	for _, d in model:GetChildren() do
		if d:IsA("Model") and (string.match(d.Name, "^Dummy_") ~= nil or d.Name == "StandIn") then table.insert(list, d) end
	end
	for _, p in Players:GetPlayers() do if p.Character then table.insert(list, p.Character) end end
	for _, n in { "GolfAim", "GolfAimTip", "GolfAimDots", "GolfFx" } do
		local x = workspace:FindFirstChild(n)
		if x then table.insert(list, x) end
	end
	return list
end
-- every part a ray from a to b passes through (up to n), and the first solid one
local function along(a: Vector3, b: Vector3, skip: { Instance }, n: number): ({ BasePart }, RaycastResult?)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.IgnoreWater = true
	local ex = table.clone(skip)
	local hits, firstSolid = {}, nil
	for _ = 1, n do
		params.FilterDescendantsInstances = ex
		local r = workspace:Raycast(a, b - a, params)
		if not r or not r.Instance:IsA("BasePart") then break end
		local part = r.Instance :: BasePart
		if firstSolid == nil and solid(part) then firstSolid = r end
		table.insert(hits, part)
		table.insert(ex, part)
	end
	return hits, firstSolid
end
-- where the camera goes: behind `target` along `dir`, framing the cup too, in front of the room's walls
local function frameShot(model: Model, target: Vector3, cup: Vector3?, dir: Vector3, back: number, up: number, ahead: number, fov: number): CFrame
	local cam = workspace.CurrentCamera
	local aspect = cam.ViewportSize.X / math.max(1, cam.ViewportSize.Y)
	local ceil: number? = nil
	local root = model:FindFirstChild("Root") :: BasePart?
	if model:GetAttribute("Course") == "wing" and root and S.hallH then ceil = root.Position.Y + S.hallH - 3 end
	local focus = target + dir * ahead
	local chosen = CFrame.lookAt(target - dir * back + Vector3.new(0, up, 0), focus)
	for k = 0, 6 do
		local b = back * (1 + 0.28 * k)
		local u = up * (1 + 0.4 * k) + (if cup then math.max(0, cup.Y - target.Y) * 0.8 else 0)
		local pos = target - dir * b + Vector3.new(0, u, 0)
		if ceil then pos = Vector3.new(pos.X, math.min(pos.Y, ceil), pos.Z) end
		local look = target + dir * ahead * math.max(0.25, 1 - 0.1 * k)
		if cup then look = look:Lerp(cup, math.min(0.5, 0.07 * k)) end
		chosen = CFrame.lookAt(pos, look)
		focus = look
		if not cup or (inView(chosen, cup, fov, aspect) and inView(chosen, target, fov, aspect)) then break end
	end
	-- in front of the room's walls: a solid piece between the dummy and the camera brings it in
	local skip = skipList(model)
	local _, hit = along(target, chosen.Position, skip, 6)
	-- (12 Dec: the look was a point 10 ahead of where the camera wanted to be; with the camera pulled back far for the
	-- cup and a hall wall close behind the dummy, that point lay beyond the wall, behind the camera brought in front of
	-- it, and the camera stared into the wall. it looks at the framing's own focus now, wherever the camera ends up)
	local look = focus
	local pos = chosen.Position
	if hit then pos = hit.Position + (target - chosen.Position).Unit * 0.9 end
	-- and off them: a solid face within 4 studs sideways pushes the camera away from it
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = skip
	for _, d in { Vector3.xAxis, -Vector3.xAxis, Vector3.zAxis, -Vector3.zAxis } do
		local r = workspace:Raycast(pos, d * 4, params)
		if r and r.Instance:IsA("BasePart") and solid(r.Instance :: BasePart) then pos -= d * (4 - r.Distance) end
	end
	-- (11 Dec, hole 1: the lane runs beside the hall wall, which filled a third of the frame) a solid face within 12 on
	-- one side and open space on the other: the camera slides toward the open side, still on the dummy and the cup
	local flat = Vector3.new(chosen.LookVector.X, 0, chosen.LookVector.Z)
	if flat.Magnitude > 0.1 then
		local right = flat.Unit:Cross(Vector3.yAxis)
		local SIDE = 12
		local function gap(d: Vector3): number
			local r = workspace:Raycast(pos, d * SIDE, params)
			return if r and r.Instance:IsA("BasePart") and solid(r.Instance :: BasePart) then r.Distance else SIDE
		end
		local gl, gr = gap(-right), gap(right)
		local d = if gl < SIDE and gr >= SIDE then right elseif gr < SIDE and gl >= SIDE then -right else nil
		if d then
			local move = math.min(SIDE - math.min(gl, gr), 7)
			local r = workspace:Raycast(pos, d * (move + 1), params)
			if r then move = math.max(0, r.Distance - 1.5) end
			while move > 1 do
				-- (the look moves with it: turning back toward the dummy turned the view back onto the wall)
				local np, nl = pos + d * move, look + d * move
				local cf = CFrame.lookAt(np, nl)
				if inView(cf, target, fov, aspect) and (not cup or inView(cf, cup, fov, aspect)) then
					pos, look = np, nl
					break
				end
				move *= 0.5
			end
		end
	end
	-- (10 Dec: a tee near a wall left the camera crammed behind the dummy, the golfer filling the screen) no room
	-- behind: up instead, looking down past the dummy
	local flatD = Vector3.new(pos.X - target.X, 0, pos.Z - target.Z).Magnitude
	if flatD < back * 0.75 then
		local want = target.Y + up + (back - flatD) * 1.4
		if ceil then want = math.min(want, ceil) end
		if want > pos.Y then
			local upPos = Vector3.new(pos.X, want, pos.Z)
			local _, over = along(target, upPos, skip, 6)
			pos = if over then over.Position + (target - upPos).Unit * 0.9 else upPos
		end
	end
	if (look - pos).Magnitude < 1 then look = pos + dir end
	-- the dummy always in the frame: if the focus leaves it out, look between them, then at the dummy
	local out = CFrame.lookAt(pos, look)
	if not inView(out, target, fov, aspect) then
		out = CFrame.lookAt(pos, target:Lerp(look, 0.5))
		if not inView(out, target, fov, aspect) and (target - pos).Magnitude > 1 then out = CFrame.lookAt(pos, target) end
	end
	return out
end
-- (12 Dec, the Grove kit's plants in the wing: their meshes are look-only, CanQuery off, so the rays above never see
-- them; a cypress pot stands 6.9 high) a plant whose box the line from the camera to the dummy or the cup crosses fades
-- whole, every mesh of it. Plants are Models with the attribute Grove anywhere under the wing's folder; the list is
-- read again every 5 s (a rebuild or streaming brings new ones)
local groveCache: { model: Instance?, at: number, list: { { cf: CFrame, half: Vector3, parts: { BasePart } } } } =
	{ model = nil, at = -1e9, list = {} }
local function grovePlants(model: Model)
	local t = os.clock()
	if groveCache.model == model and t - groveCache.at < 5 then return groveCache.list end
	local list = {}
	local wing: Instance? = nil
	local node = model.Parent
	while node and node ~= workspace and not wing do
		wing = node:FindFirstChild("GolfWing")
		node = node.Parent
	end
	if wing then
		for _, d in wing:GetDescendants() do
			if d:IsA("Model") and d:GetAttribute("Grove") ~= nil then
				local parts = {}
				for _, c in d:GetChildren() do if c:IsA("MeshPart") then table.insert(parts, c) end end
				if #parts > 0 then
					local cf, size = d:GetBoundingBox()
					table.insert(list, { cf = cf, half = size / 2, parts = parts })
				end
			end
		end
	end
	groveCache.model, groveCache.at, groveCache.list = model, t, list
	return list
end
-- does the segment a..b cross the box (cf, half sizes)? (slab test in the box's frame)
local function crossesBox(a: Vector3, b: Vector3, cf: CFrame, half: Vector3): boolean
	local la, lb = cf:PointToObjectSpace(a), cf:PointToObjectSpace(b)
	local o, d, h = { la.X, la.Y, la.Z }, { lb.X - la.X, lb.Y - la.Y, lb.Z - la.Z }, { half.X, half.Y, half.Z }
	local t0, t1 = 0, 1
	for i = 1, 3 do
		if math.abs(d[i]) < 1e-6 then
			if math.abs(o[i]) > h[i] then return false end
		else
			local u, v = (-h[i] - o[i]) / d[i], (h[i] - o[i]) / d[i]
			if u > v then u, v = v, u end
			t0, t1 = math.max(t0, u), math.min(t1, v)
			if t0 > t1 then return false end
		end
	end
	return true
end
-- each frame: what stands between the camera and the dummy (or the cup) fades; the rest comes back
local function fadeStep(model: Model, camPos: Vector3, targets: { Vector3 }, dt: number)
	local skip = skipList(model)
	local now: { [BasePart]: boolean } = {}
	local plants = grovePlants(model)
	for _, t in targets do
		local hits = along(camPos, t, skip, 8)
		for _, p in hits do now[p] = true end
		for _, g in plants do
			if crossesBox(camPos, t, g.cf, g.half) then for _, p in g.parts do now[p] = true end end
		end
	end
	for p in now do if fades[p] == nil then fades[p] = p.LocalTransparencyModifier end end
	local k = math.min(1, dt * 8)
	for p, v in fades do
		if not p.Parent then fades[p] = nil; continue end
		local goal = if now[p] then FADE else 0
		local nv = v + (goal - v) * k
		if goal == 0 and nv < 0.02 then p.LocalTransparencyModifier = 0; fades[p] = nil
		else p.LocalTransparencyModifier = nv; fades[p] = nv end
	end
end

-- the card: a row per golfer, a column per hole, the round against par
local function buildCard(T: any, parent: Instance): Frame
	local card = T.plate(parent, "Card", UDim2.fromScale(0.5, 0.5), UDim2.fromOffset(640, 60))
	card.AnchorPoint = Vector2.new(0.5, 0.5)
	return card
end
local function fillCard(api: any)
	local T = api.T
	local m = S.model
	local card = S.card :: Frame
	for _, c in card:GetChildren() do if c:IsA("GuiObject") and c.Name ~= "UICorner" and c.Name ~= "UIStroke" then c:Destroy() end end
	local pars = parsOf(m)
	local cols = { 150 }
	for _ = 1, #pars do table.insert(cols, if #pars > 6 then 44 else 52) end
	table.insert(cols, 70); table.insert(cols, 56)
	local width = 32
	for _, w in cols do width += w end
	local muted = {}
	for _ = 1, #cols do table.insert(muted, T.MUTED) end
	local function row(y: number, cells: { string }, colors: { Color3? }?, bold: boolean?)
		local x = 16
		for k, txt in cells do
			local t = T.text(card, "C", txt, if bold then 15 else 14, (colors and colors[k]) or T.TEXT, if bold then T.FONT_TITLE else T.FONT_BOLD,
				if k == 1 then Enum.TextXAlignment.Left else Enum.TextXAlignment.Center)
			t.Position = UDim2.fromOffset(x, y); t.Size = UDim2.fromOffset(cols[k], 22)
			x += cols[k]
		end
	end
	local head = { "HOLE" }
	local parTotal = 0
	local parRow = { "PAR" }
	for i, par in pars do table.insert(head, tostring(i)); table.insert(parRow, tostring(par)); parTotal += par end
	table.insert(head, "TOTAL"); table.insert(head, "")
	table.insert(parRow, tostring(parTotal)); table.insert(parRow, "")
	row(14, head, muted, true)
	row(38, parRow, muted)
	local y = 66
	local hole = (m:GetAttribute("Hole") :: number?) or 1
	for _, s in orderOf(m) do
		local c = cardOf(m, s)
		local cells = { string.upper(tostring(m:GetAttribute(s .. "Name") or s)) }
		local colors: { Color3? } = { if s == S.side then T.ACCENT else T.TEXT }
		for i = 1, #pars do
			local n = c[i] or 0
			table.insert(cells, if n > 0 then tostring(n) else "·")
			table.insert(colors, if n > 0 and n < pars[i] then T.ACCENT elseif i == hole and m:GetAttribute("State") == "play" then T.SOFT else T.TEXT)
		end
		local strokes, d = vsPar(m, c)
		table.insert(cells, tostring(strokes)); table.insert(colors, T.TEXT)
		table.insert(cells, parText(d)); table.insert(colors, if d < 0 then T.ACCENT else T.MUTED)
		row(y, cells, colors)
		local dot = T.new("Frame", { Name = "Dot", BackgroundColor3 = GB.COLORS[s], BorderSizePixel = 0, Position = UDim2.fromOffset(4, y + 7), Size = UDim2.fromOffset(8, 8) }, card)
		T.corner(dot, 4)
		y += 26
	end
	card.Size = UDim2.fromOffset(width, y + 14)
end

local function layout()
	local api = S.api
	local T = api.T
	local m = S.model
	local st = m:GetAttribute("State")
	local host = m:GetAttribute("Host") == S.side
	for _, b in S.panel:GetChildren() do if b:IsA("GuiButton") then b.Visible = false end end
	S.card.Visible = st == "between" or st == "done"
	if S.card.Visible then fillCard(api) end
	S.lobby.Visible = st == "lobby"
	local first: GuiObject? = nil
	if st == "lobby" then
		local names = {}
		for _, s in orderOf(m) do table.insert(names, string.upper(tostring(m:GetAttribute(s .. "Name") or s))) end
		S.lobbyL.Text = table.concat(names, "   ·   ")
		S.lobbySub.Text = if #names < #GB.SIDES then "UP TO 4 GOLFERS" else ""
		if host then S.startB.Visible = true; S.startB.Text = "START"; first = S.startB
		else S.lobbySub.Text = "WAITING FOR " .. string.upper(tostring(m:GetAttribute(tostring(m:GetAttribute("Host")) .. "Name") or "THE HOST")) end
	elseif st == "done" then
		if host then S.startB.Visible = true; S.startB.Text = "AGAIN"; first = S.startB end
	end
	local y = 0
	for _, b in S.panel:GetChildren() do
		if b:IsA("GuiButton") and b.Visible then b.Position = UDim2.fromOffset(y, 0); y += 152 end
	end
	S.panel.Size = UDim2.fromOffset(math.max(0, y - 10), 42)
	api.nav(first ~= nil and api.padOn(), first)
end

-- the result of a shot, under the hole's line for a moment
local function say(text: string, color: Color3?)
	local T = S.api.T
	S.flash.Text = text
	S.flash.TextColor3 = color or T.TEXT
	S.flash.TextTransparency = 0
	local t0 = os.clock()
	S.flashT = t0
	task.delay(1.4, function()
		if S.flashT == t0 and S.flash then T.tween(S.flash, 0.5, { TextTransparency = 1 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In) end
	end)
end

function M.open(api: any, model: Model, side: string)
	local T = api.T
	S = { api = api, model = model, side = side, conns = {}, charging = false }
	M.aimYaw = nil
	M.charge = nil
	local root = api.root
	-- the top: the hole, its par, and each golfer's strokes
	local top = T.plate(root, "Hole", UDim2.new(0.5, -330, 0, 16), UDim2.fromOffset(660, 58))
	S.holeL = T.text(top, "Hole", "", 22, T.TEXT, T.FONT_SHOUT, Enum.TextXAlignment.Left)
	S.holeL.Position = UDim2.fromOffset(18, 6); S.holeL.Size = UDim2.fromOffset(200, 26)
	S.parL = T.text(top, "Par", "", 13, T.MUTED, T.FONT_TITLE, Enum.TextXAlignment.Left)
	S.parL.Position = UDim2.fromOffset(18, 32); S.parL.Size = UDim2.fromOffset(200, 18)
	S.golfers = T.new("Frame", { Name = "Golfers", BackgroundTransparency = 1, Position = UDim2.fromOffset(200, 8), Size = UDim2.fromOffset(450, 42) }, top)
	-- the middle: whose shot, the result
	S.status = T.text(root, "Status", "", 26, T.TEXT, T.FONT_SHOUT, Enum.TextXAlignment.Center, true)
	S.status.AnchorPoint = Vector2.new(0.5, 0); S.status.Position = UDim2.new(0.5, 0, 0, 92); S.status.Size = UDim2.fromOffset(700, 32)
	S.sub = T.text(root, "Sub", "", 14, T.SOFT, T.FONT_BOLD, Enum.TextXAlignment.Center, true)
	S.sub.AnchorPoint = Vector2.new(0.5, 0); S.sub.Position = UDim2.new(0.5, 0, 0, 124); S.sub.Size = UDim2.fromOffset(700, 18)
	S.flash = T.text(root, "Flash", "", 30, T.TEXT, T.FONT_SHOUT, Enum.TextXAlignment.Center, true)
	S.flash.AnchorPoint = Vector2.new(0.5, 0.5); S.flash.Position = UDim2.fromScale(0.5, 0.34); S.flash.Size = UDim2.fromOffset(700, 36)
	S.flash.TextTransparency = 1
	-- the power meter
	local meter = T.plate(root, "Meter", UDim2.new(0.5, -200, 1, -118), UDim2.fromOffset(400, 44))
	meter.Visible = false
	S.meter = meter
	local ml = T.text(meter, "Label", "POWER", 12, T.MUTED, T.FONT_TITLE, Enum.TextXAlignment.Left)
	ml.Position = UDim2.fromOffset(14, 4); ml.Size = UDim2.fromOffset(120, 14)
	local track = T.new("Frame", { Name = "Track", BackgroundColor3 = T.TRACK, BorderSizePixel = 0, Position = UDim2.fromOffset(14, 22), Size = UDim2.new(1, -28, 0, 12) }, meter)
	T.corner(track, 6)
	S.fill = T.new("Frame", { Name = "Fill", BackgroundColor3 = T.ACCENT, BorderSizePixel = 0, Size = UDim2.fromScale(0, 1) }, track)
	T.corner(S.fill, 6)
	-- the lobby, the card, the buttons
	S.lobby = T.new("Frame", { Name = "Lobby", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0.32, 0), Size = UDim2.fromOffset(700, 60) }, root)
	S.lobbyL = T.text(S.lobby, "Names", "", 22, T.TEXT, T.FONT_SHOUT, Enum.TextXAlignment.Center, true)
	S.lobbyL.Size = UDim2.fromOffset(700, 28)
	S.lobbySub = T.text(S.lobby, "Sub", "", 14, T.SOFT, T.FONT_BOLD, Enum.TextXAlignment.Center, true)
	S.lobbySub.Position = UDim2.fromOffset(0, 32); S.lobbySub.Size = UDim2.fromOffset(700, 18)
	S.card = buildCard(T, root)
	S.card.Visible = false
	S.panel = T.new("Frame", { Name = "Panel", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0.32, 70), Size = UDim2.fromOffset(142, 42) }, root)
	S.startB = api.button(S.panel, "Start", "START", UDim2.new(), UDim2.fromOffset(142, 42), true)
	S.startB.Activated:Connect(function() send(api, { op = "start" }) end)
	S.keys = T.text(root, "Keys", "", 13, T.MUTED, T.FONT_BOLD, Enum.TextXAlignment.Center, true)
	S.keys.AnchorPoint = Vector2.new(0.5, 1); S.keys.Position = UDim2.new(0.5, 0, 1, -16); S.keys.Size = UDim2.fromOffset(900, 18)
	-- a phone: SLAP (hold), and dragging anywhere else turns the aim
	if api.isTouch() then
		local b = api.button(root, "Slap", "SLAP", UDim2.new(1, -80, 1, -130), UDim2.fromOffset(100, 100), true)
		b.AnchorPoint = Vector2.new(0.5, 0.5)
		T.corner(b, 50)
		b.MouseButton1Down:Connect(function() charge(true) end)
		b.MouseButton1Up:Connect(function() charge(false) end)
		b.MouseLeave:Connect(function() charge(false) end)
		table.insert(S.conns, UIS.TouchMoved:Connect(function(io: InputObject, gp: boolean)
			if gp or not myTurn() then return end
			M.aimYaw = (M.aimYaw or 0) - io.Delta.X * 0.008
		end))
	end
	-- keys
	table.insert(S.conns, UIS.InputBegan:Connect(function(io: InputObject, gp: boolean)
		if gp then return end
		local k, ut = io.KeyCode, io.UserInputType
		if ut == Enum.UserInputType.MouseButton1 or k == Enum.KeyCode.ButtonR2 then charge(true)
		elseif ut == Enum.UserInputType.MouseButton2 then S.rmb = true end
	end))
	table.insert(S.conns, UIS.InputEnded:Connect(function(io: InputObject)
		local k, ut = io.KeyCode, io.UserInputType
		if ut == Enum.UserInputType.MouseButton1 or k == Enum.KeyCode.ButtonR2 then charge(false)
		elseif ut == Enum.UserInputType.MouseButton2 then S.rmb = false end
	end))
	table.insert(S.conns, UIS.InputChanged:Connect(function(io: InputObject)
		if io.UserInputType == Enum.UserInputType.MouseMovement and S.rmb and myTurn() then
			M.aimYaw = (M.aimYaw or 0) - io.Delta.X * 0.006
		end
	end))
	for _, a in { "State", "Host", "Order", "Hole", "AName", "BName", "CName", "DName", "A_card", "B_card", "C_card", "D_card" } do
		table.insert(S.conns, model:GetAttributeChangedSignal(a):Connect(layout))
	end
	-- each shot's result, said once
	table.insert(S.conns, model:GetAttributeChangedSignal("Ev"):Connect(function()
		local e = model:GetAttribute("Ev")
		local _, kind, who, x = string.match(tostring(e), "^(%d+):(%a+):([^:]+):(.*)$")
		if not kind then return end
		local name = if who == side then "YOU" else string.upper(tostring(model:GetAttribute(tostring(who) .. "Name") or ""))
		local n = tonumber(x) or 0
		if kind == "cup" then
			local i = (model:GetAttribute("Hole") :: number?) or 1
			local par = parsOf(model)[i] or 3
			say((if n == 1 then "HOLE IN ONE" elseif n == par - 1 then "BIRDIE" elseif n == par then "PAR" elseif n < par then "UNDER PAR" else "IN THE CUP")
				.. "  ·  " .. name .. "  ·  " .. n, if n < par then T.ACCENT else T.TEXT)
		elseif kind == "oob" then say("OUT OF BOUNDS  ·  +1", T.DANGER)
		elseif kind == "water" then say("IN THE WATER  ·  +1", T.DANGER)
		elseif kind == "pickup" then say("PICKED UP  ·  " .. name, T.SOFT)
		end
	end))
	-- your aim starts at the cup each time your shot comes round
	table.insert(S.conns, model:GetAttributeChangedSignal("TurnT"):Connect(function()
		if model:GetAttribute("Turn") == side then
			M.aimYaw = model:GetAttribute("Aim") :: number?
			api.Sfx.play("click", nil, 0.5)
		end
	end))
	if model:GetAttribute("Turn") == side then M.aimYaw = model:GetAttribute("Aim") :: number? end
	layout()
	-- the camera
	local c = L.cam
	do -- (the wing's hall height, for the camera's ceiling)
		local okC, GC = pcall(function() return require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("GolfCourse")) end)
		S.hallH = if okC and GC and GC.wing then GC.wing.hall.h else nil
	end
	api.camera = function(): CFrame?
		local st = model:GetAttribute("State")
		local cf = (model:FindFirstChild("Root") :: BasePart?)
		if not cf then return nil end
		local base = cf.CFrame
		local t = os.clock()
		local dt = math.clamp(t - (S.camT or t), 0, 0.1)
		S.camT = t
		if st == "play" then
			local turn = model:GetAttribute("Turn")
			local torso = type(turn) == "string" and dummyTorso(model, turn) or nil
			if torso then
				local i = (model:GetAttribute("Hole") :: number?) or 1
				local cupPart = holePart(model, i, "Cup")
				local cup = cupPart and cupPart.Position or nil
				-- (a cup too far off for one view, through a teleport gate: frame the hole's first way point instead)
				if cup and (cup - torso.Position).Magnitude > 55 then
					local tee = holePart(model, i, "Tee")
					local fr = tee and tee:GetAttribute("Frame")
					cup = if typeof(fr) == "Vector3" then fr else nil
				end
				local p = torso.Position
				local goal: CFrame
				if model:GetAttribute("Phase") == "fly" then
					local v = flat(torso.AssemblyLinearVelocity)
					local d = if v.Magnitude > 3 then v.Unit else dirOf((model:GetAttribute("Aim") :: number?) or 0)
					goal = frameShot(model, p, cup, d, c.chase, c.chaseUp, 2, c.fov)
				else
					local yaw = if turn == side and M.aimYaw then M.aimYaw else ((model:GetAttribute("Aim") :: number?) or 0)
					goal = frameShot(model, p, cup, dirOf(yaw), c.back, c.up, c.ahead, c.fov)
				end
				-- (eased; snapped when the dummy jumps far, a teleport gate or a reset)
				local jumped = S.camTarget and (p - S.camTarget).Magnitude > 18
				S.camTarget = p
				S.camCF = if S.camCF == nil or jumped then goal else (S.camCF :: CFrame):Lerp(goal, 1 - math.exp(-dt * 7))
				local out = S.camCF :: CFrame
				fadeStep(model, out.Position, if cup then { p, p - Vector3.new(0, 1.6, 0), cup } else { p, p - Vector3.new(0, 1.6, 0) }, dt)
				return out
			end
		end
		S.camCF = nil
		if next(fades) then fadeStep(model, base.Position, {}, dt) end
		-- the lobby, between holes, the end: over the course, looking down its length from the front
		local i = (model:GetAttribute("Hole") :: number?) or 1
		local tee = holePart(model, if st == "between" then math.min(#parsOf(model), i + 1) else i, "Tee")
		local at = if tee then tee.Position else base.Position
		local aim = tee and tee:GetAttribute("Aim")
		local look = if typeof(aim) == "Vector3" and aim.Magnitude > 0.1 then aim.Unit else base.LookVector
		local pos = at + look * -16 + Vector3.new(0, 18, 0)
		-- (4 Dec: in a low room, THE GRAND's 18-high golf room, that put the camera above its roof: in under the room's
		-- roof and in front of its walls)
		local from = at + Vector3.new(0, 3, 0)
		local _, hit = along(from, pos, skipList(model), 6)
		if hit then pos = hit.Position + (from - pos).Unit * 1.2 end
		return CFrame.lookAt(pos, at + look * 14)
	end
	api.fov = c.fov
	-- every frame: the top line, whose shot, aiming with keys and stick, the meter
	S.step = RunService.RenderStepped:Connect(function(dt: number)
		local st = model:GetAttribute("State")
		local hole = (model:GetAttribute("Hole") :: number?) or 1
		local pars = parsOf(model)
		S.holeL.Text = if st == "lobby" then "SLAP GOLF" else ("HOLE " .. hole .. " / " .. #pars)
		S.parL.Text = if st == "lobby" then (#pars .. " HOLES") else ("PAR " .. (pars[hole] or 3))
		-- the golfers on the top line: a dot, the name, this hole's strokes, the round against par
		local order = orderOf(model)
		local sig = table.concat(order, ",") .. (st or "")
		for _, s in order do sig ..= tostring(model:GetAttribute(s .. "_card")) .. tostring(model:GetAttribute(s .. "_done")) end
		sig ..= tostring(model:GetAttribute("Turn"))
		if S.topSig ~= sig then
			S.topSig = sig
			for _, ch in S.golfers:GetChildren() do ch:Destroy() end
			local x = 0
			for _, s in order do
				local c2 = cardOf(model, s)
				local _, d = vsPar(model, c2)
				local here = c2[hole] or 0
				local active = model:GetAttribute("Turn") == s and st == "play"
				local f = T.new("Frame", { Name = s, BackgroundColor3 = if active then T.CARD_HI else T.CARD, BorderSizePixel = 0, Position = UDim2.fromOffset(x, 0), Size = UDim2.fromOffset(108, 42) }, S.golfers)
				T.corner(f, 8)
				local dot = T.new("Frame", { BackgroundColor3 = GB.COLORS[s], BorderSizePixel = 0, Position = UDim2.fromOffset(8, 8), Size = UDim2.fromOffset(8, 8) }, f)
				T.corner(dot, 4)
				local nm = T.text(f, "Name", string.upper(tostring(model:GetAttribute(s .. "Name") or s)), 11, if s == side then T.ACCENT else T.SOFT, T.FONT_TITLE, Enum.TextXAlignment.Left)
				nm.Position = UDim2.fromOffset(20, 3); nm.Size = UDim2.fromOffset(84, 16); nm.TextTruncate = Enum.TextTruncate.AtEnd
				local sc = T.text(f, "Score", (if model:GetAttribute(s .. "_done") then "IN " else "") .. here .. "   " .. parText(d), 14, T.TEXT, T.FONT_BOLD, Enum.TextXAlignment.Left)
				sc.Position = UDim2.fromOffset(8, 20); sc.Size = UDim2.fromOffset(96, 18)
				x += 114
			end
		end
		-- whose shot
		local turn = model:GetAttribute("Turn")
		if st == "play" and type(turn) == "string" and turn ~= "" then
			local left = math.max(0, GB.SHOT_TIME - (now() - ((model:GetAttribute("TurnT") :: number?) or now())))
			if turn == side then
				S.status.Text = if model:GetAttribute("Phase") == "fly" then "" else "YOUR SHOT"
				S.status.TextColor3 = T.ACCENT
				S.sub.Text = if model:GetAttribute("Phase") == "aim" and left < 10 then ("%d"):format(math.ceil(left)) else ""
			else
				S.status.Text = if model:GetAttribute("Phase") == "fly" then "" else string.upper(tostring(model:GetAttribute(turn .. "Name") or ""))
				S.status.TextColor3 = T.TEXT
				S.sub.Text = ""
			end
		elseif st == "between" then
			S.status.Text = "HOLE " .. hole .. " DONE"; S.status.TextColor3 = T.TEXT; S.sub.Text = ""
		elseif st == "done" then
			-- the round's best: the fewest strokes
			local best, who = math.huge, nil
			for _, s in order do
				local n = vsPar(model, cardOf(model, s))
				if n < best then best, who = n, s end
			end
			S.status.Text = if who == side then "YOU WIN" elseif who then string.upper(tostring(model:GetAttribute(who .. "Name") or "")) .. " WINS" else "ROUND OVER"
			S.status.TextColor3 = if who == side then T.ACCENT else T.TEXT
			S.sub.Text = if #order == 1 then "" else ""
		else
			S.status.Text = ""; S.sub.Text = ""
		end
		-- aiming: keys and the stick turn it, and tell everyone where you're looking (a few times a second)
		if myTurn() then
			M.aimYaw = M.aimYaw or ((model:GetAttribute("Aim") :: number?) or 0)
			local turnBy = 0
			if not UIS:GetFocusedTextBox() then
				if UIS:IsKeyDown(Enum.KeyCode.A) or UIS:IsKeyDown(Enum.KeyCode.Left) then turnBy += 1 end
				if UIS:IsKeyDown(Enum.KeyCode.D) or UIS:IsKeyDown(Enum.KeyCode.Right) then turnBy -= 1 end
			end
			if api.padOn() then
				local x = api.Pad.stick(1).X
				if math.abs(x) > 0.15 then turnBy -= x end
			end
			M.aimYaw = (M.aimYaw :: number) + turnBy * dt * 1.4
			if os.clock() - (S.aimSent or 0) > 0.12 and S.aimSentYaw ~= M.aimYaw then
				S.aimSent = os.clock(); S.aimSentYaw = M.aimYaw
				send(api, { op = "aim", yaw = M.aimYaw })
			end
		elseif S.charging then
			S.charging = false; S.meter.Visible = false; M.charge = nil
		end
		-- the meter: up to full in CHARGE s, back down, up again: let go where you want it
		if S.charging then
			local u = ((os.clock() - S.chargeT) / GB.CHARGE) % 2
			local p = if u <= 1 then u else 2 - u
			M.charge = p
			S.fill.Size = UDim2.fromScale(math.max(0.02, p), 1)
			local body = me.Character
			if body then winds[body] = p end
		end
		S.keys.Text = if not myTurn() then ""
			elseif api.isTouch() then ""
			elseif api.padOn() then "LS AIM · HOLD RT OR A TO SLAP · LET GO"
			else "A / D AIM · RIGHT DRAG AIM · HOLD CLICK OR SPACE TO SLAP · LET GO"
	end)
end

function M.close()
	fadeReset()
	if S.step then S.step:Disconnect() end
	for _, c in S.conns or {} do c:Disconnect() end
	if S.api then S.api.camera = nil; S.api.fov = nil; S.api.nav(false) end
	local body = me.Character
	if body then winds[body] = nil end
	M.aimYaw = nil
	M.charge = nil
	S = {}
end

function M.remote(_d: any) end

-- Space and a pad's A: hold to charge, let go to slap
function M.space(down: boolean, _io: any): boolean
	if not S.model then return false end
	if down then
		if myTurn() then charge(true); return true end
	else
		if S.charging then charge(false); return true end
	end
	local st = S.model:GetAttribute("State")
	return st == "play" or st == "between"
end

function M.back(): boolean return false end

function M.confirmLeave(): string?
	if not S.model then return nil end
	if S.model:GetAttribute("State") == "play" or S.model:GetAttribute("State") == "between" then return "PRESS AGAIN TO LEAVE THE ROUND" end
	return nil
end

-- Studio test: MiniTest "golf:start", "golf:slap:<power>" (at the cup), "golf:slapyaw:<degrees>:<power>" (degrees off
-- the line to the cup, + to the left), "golf:aim:<degrees>" (turn your aim by that much)
function M.test(v: string): string
	local m = S.model
	if not m then return "not open" end
	if v == "golf:start" then send(S.api, { op = "start" }); return "start" end
	local p = tonumber(string.match(v, "^golf:slap:([%d%.]+)$"))
	if p then send(S.api, { op = "slap", yaw = (m:GetAttribute("Aim") :: number?) or 0, power = p }); return "slap " .. p end
	local deg, p2 = string.match(v, "^golf:slapyaw:(%-?[%d%.]+):([%d%.]+)$")
	if deg then
		send(S.api, { op = "slap", yaw = ((m:GetAttribute("Aim") :: number?) or 0) + math.rad(tonumber(deg) or 0), power = tonumber(p2) or 0.5 })
		return "slapyaw " .. deg
	end
	local a = tonumber(string.match(v, "^golf:aim:(%-?[%d%.]+)$"))
	if a then M.aimYaw = (M.aimYaw or 0) + math.rad(a); return "aim " .. a end
	return game:GetService("HttpService"):JSONEncode({ state = m:GetAttribute("State"), turn = m:GetAttribute("Turn"), phase = m:GetAttribute("Phase") })
end

return M
