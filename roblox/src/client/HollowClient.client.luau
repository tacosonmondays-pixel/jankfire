--!strict
-- HOLLOWFRAME on every client (roblox/docs/HOLLOWFRAME.md): every machine's animation (clips played here: a client's
-- clips on a model that isn't a character don't replicate, so each client animates every machine itself from what
-- does replicate: the root's motion and the pilot's Aim / Mv attributes), the thruster flames, and your own machine:
-- HollowDrive (input, movement, camera), HollowHud, and the game's own screens put away while you drive.
-- Off (ReplicatedStorage HollowOn false) the server never hands anyone a machine, so this only waits.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local me = Players.LocalPlayer
local Shared = ReplicatedStorage:WaitForChild("Jankfire")
local HC = require(Shared:WaitForChild("HollowConfig")) :: any
local Pose = require(Shared:WaitForChild("HollowPose")) :: any
local Drive = require(script.Parent:WaitForChild("HollowDrive")) :: any
local Hud = require(script.Parent:WaitForChild("HollowHud")) :: any
local Arms = require(script.Parent:WaitForChild("HollowArms")) :: any
local Sfx = require(script.Parent:WaitForChild("Sfx")) :: any
local Garage = require(script.Parent:WaitForChild("HollowGarage")) :: any
local Touch = require(script.Parent:WaitForChild("HollowTouch")) :: any
local CAS = game:GetService("ContextActionService")
local HttpService = game:GetService("HttpService")
local Lighting = game:GetService("Lighting")
local TweenService = game:GetService("TweenService")

-- Roblox's own R15 locomotion until HOLLOWFRAME has its own mocap set (owner's rule: bodies move by mocap; aim and lean
-- are system motion, shared/HollowPose)
local CLIPS = { idle = 507766388, walk = 913402848, jump = 507765000, fall = 507767968 }

local Remotes = ReplicatedStorage:WaitForChild("JankfireRemotes")
local ev: RemoteEvent? = nil
local aimEv: UnreliableRemoteEvent? = nil
task.spawn(function()
	ev = Remotes:WaitForChild("Hollow", 60) :: RemoteEvent?
	aimEv = Remotes:WaitForChild("HollowAim", 60) :: UnreliableRemoteEvent?
	Arms.ev = ev
	if ev then
		ev.OnClientEvent:Connect(function(op: string, ok: any, why: any, dmg: any)
			if (op == "went" or op == "back" or op == "build") and ok == false then
				print("[hollowframe] " .. op .. " refused: " .. tostring(why))
			elseif op == "hit" and type(why) == "number" then
				Hud.hit(why)
				Sfx.play("rig_punch_hit", nil, 0.35)
			end
		end)
	end
	-- everyone's shots: tracers (your own are drawn when you fire), missiles, blasts
	local fxEv = Remotes:WaitForChild("HollowFx", 60) :: UnreliableRemoteEvent?
	if fxEv then
		fxEv.OnClientEvent:Connect(function(op: string, a: any, b: any, c: any, d: any, e: any, f: any)
			if op == "tr" then
				if a ~= Drive.model and typeof(c) == "Vector3" and typeof(d) == "Vector3" then Arms.tracer(c, d, true) end
			elseif op == "mis" then
				if type(a) == "number" and typeof(c) == "Vector3" and typeof(d) == "Vector3" then Arms.launch(a, b, c, d, e, if typeof(f) == "Vector3" then f else c + d) end
			elseif op == "boom" then
				if type(a) == "number" and typeof(b) == "Vector3" then Arms.land(a, b) end
			end
		end)
	end
end)

local groundParams = RaycastParams.new()
groundParams.FilterType = Enum.RaycastFilterType.Include
local function mapFolder(): Instance?
	local map = workspace:FindFirstChild("Map")
	return map and map:FindFirstChild(HC.MAP)
end

-- ------------------------------------------------------------------ every machine's look
type Rec = { model: Model, root: BasePart, J: any, tracks: { [string]: AnimationTrack }, cur: string?, lean: Vector3,
	hs: number, standH: number, flames: { { a: Attachment, p: BasePart } }, mine: boolean, roar: Sound?, roarBase: number,
	roarK: number }
local recs: { [Model]: Rec } = {}
local fx = Instance.new("Folder")
fx.Name = "HollowFx"
fx.Parent = workspace.CurrentCamera

local function flamePart(color: Color3): BasePart
	local p = Instance.new("Part")
	p.Shape = Enum.PartType.Cylinder
	p.Material = Enum.Material.Neon
	p.Color = color
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Transparency = 1
	p.Size = Vector3.new(1, 1, 1)
	p.Parent = fx
	return p
end
-- (a thruster's plume: a thin hot core inside a wider, fainter sleeve, so it tapers. off at rest: step 3's Play showed
-- the old idle pilot light as two solid yellow blocks on a machine's back)
local CORE, SLEEVE = Color3.fromRGB(226, 238, 255), Color3.fromRGB(128, 172, 255)

local function setup(model: Model)
	if recs[model] then return end
	local root = model:WaitForChild("HumanoidRootPart", 5) :: BasePart?
	local ac = model:WaitForChild("AnimationController", 5)
	local animator = ac and ac:FindFirstChildOfClass("Animator")
	if not (root and animator) then return end
	local tracks: { [string]: AnimationTrack } = {}
	for name, id in CLIPS do
		local a = Instance.new("Animation")
		a.AnimationId = "rbxassetid://" .. id
		local ok, t = pcall(function() return (animator :: Animator):LoadAnimation(a) end)
		if ok and t then
			t.Looped = name ~= "jump"
			t.Priority = if name == "idle" then Enum.AnimationPriority.Idle else Enum.AnimationPriority.Movement
			tracks[name] = t
		end
	end
	local flames = {}
	for _, d in model:GetDescendants() do
		if d:IsA("Attachment") and string.sub(d.Name, 1, 6) == "Nozzle" then table.insert(flames, { a = d, p = flamePart(CORE), q = flamePart(SLEEVE) }) end
	end
	local standH = (model:GetAttribute("StandH") :: number?) or 13
	-- the thrusters' roar: the library's flame recording (Fire Sheet 3, Pro Sound Effects) looped on the machine,
	-- silent at rest, up with the flames (and a little higher pitched on a quick boost)
	local roar: Sound? = nil
	local lib = ReplicatedStorage:FindFirstChild("JankfireSounds")
	local src = lib and lib:FindFirstChild("flame_burn")
	if src and src:IsA("Sound") and #flames > 0 then
		local c = src:Clone()
		c.Name = "HollowRoar"
		c.Looped = true
		c.Volume = 0
		c.RollOffMinDistance = 30
		c.RollOffMaxDistance = 600
		c.Parent = root
		c:Play()
		roar = c
	end
	recs[model] = {
		model = model, root = root, J = Pose.joints(model), tracks = tracks, cur = nil, lean = Vector3.zero,
		hs = standH / 3, standH = standH, flames = flames, mine = model:GetAttribute("PilotId") == me.UserId,
		roar = roar, roarBase = if src and src:IsA("Sound") then src.Volume else 0.5, roarK = 0,
	}
end
local function drop(model: Model)
	local r = recs[model]
	if not r then return end
	recs[model] = nil
	for _, t in r.tracks do pcall(function() t:Stop(0) end) end
	for _, f in r.flames do f.p:Destroy(); f.q:Destroy() end
	if r.roar then r.roar:Destroy() end
end

local function play(r: Rec, name: string, speed: number)
	if r.cur ~= name then
		local old = r.cur and r.tracks[r.cur]
		if old then old:Stop(0.25) end
		local t = r.tracks[name]
		if t then t:Play(0.25) end
		r.cur = name
	end
	local t = r.tracks[name]
	if t then t:AdjustSpeed(speed) end
end

local function animate(dt: number)
	local map = mapFolder()
	groundParams.FilterDescendantsInstances = if map then { map } else {}
	for model, r in recs do
		if not model.Parent then drop(model); continue end
		local root = r.root
		local v = root.AssemblyLinearVelocity
		local flat = Vector3.new(v.X, 0, v.Z).Magnitude
		local hit = workspace:Raycast(root.Position, Vector3.new(0, -(r.standH + 2), 0), groundParams)
		local grounded = hit ~= nil and v.Y < 8
		local dead = model:GetAttribute("Dead") == true
		local mv = (model:GetAttribute("Mv") :: number?) or 0
		local boosting, lifting, qb = false, false, false
		if r.mine and Drive.active and Drive.model == model and Drive.s then
			boosting, lifting, qb = Drive.s.boosting, Drive.s.lifting or Drive.s.hovering, Drive.s.qbT > 0
		else
			boosting, lifting, qb = bit32.btest(mv, 1), bit32.btest(mv, 2), bit32.btest(mv, 4)
		end
		-- the sounds (library recordings, roblox/docs/SOUNDS.md: the Overdrive Rig's Pro Sound Effects takes): a quick
		-- boost's thruster blast, a hard landing's metal clank, the wreck
		if qb and not r.qb0 then Sfx.play("rig_punch", root.Position, if r.mine then 0.55 else 0.8) end
		if grounded and not r.gr0 and (r.vy0 or 0) < -55 then Sfx.play("rig_punch_hit", root.Position, math.clamp(-(r.vy0 or 0) / 150, 0.3, 1)) end
		if dead and not r.dead0 then Sfx.play("rig_break", root.Position, 1) end
		r.qb0, r.gr0, r.dead0 = qb, grounded, dead
		r.vy0 = if grounded then 0 else v.Y
		-- the clip
		if dead then
			play(r, "fall", 0.2)
		elseif not grounded then
			if v.Y > 10 then play(r, "jump", 0.6) else play(r, "fall", 0.7) end
		elseif flat < 1.5 or boosting or qb then
			-- (a boost glides on its thrusters: legs still, the lean does the rest. no human run cycle on a machine: step
			-- 1's sweep found Roblox's run kicks a heavy leg 0.5 studs into the waist)
			play(r, "idle", if flat < 1.5 then 1 else 0.5)
		else
			play(r, "walk", math.clamp(flat / (7 * r.hs), 0.25, 1.6))
		end
		-- system motion: the lean (into a boost harder than a walk), the aim
		local lv = root.CFrame:VectorToObjectSpace(v)
		local want = Vector3.new(lv.X, 0, lv.Z) * (if boosting or qb then 1 elseif grounded then 0.35 else 0.6)
		r.lean = r.lean:Lerp(want, 1 - math.exp(-6 * dt))
		local aim: Vector3
		if r.mine and Drive.active and Drive.model == model then
			aim = Drive.aim
		else
			local a = model:GetAttribute("Aim")
			aim = if typeof(a) == "Vector3" then a else root.Position + root.CFrame.LookVector * 300
		end
		if not dead then Pose.apply(r.J, root.CFrame, aim, { lean = r.lean }) end
		-- the flames: long and bright on a quick boost, steady on a boost or lift, nothing at rest
		local k = if dead then 0 elseif qb then 1 elseif boosting or lifting then 0.7 else 0
		if r.roar then
			r.roarK += (k - r.roarK) * math.min(1, dt * (if k > r.roarK then 14 else 5)) -- (fast up, eases off)
			r.roar.Volume = r.roarBase * 1.3 * r.roarK
			r.roar.PlaybackSpeed = 0.78 + 0.3 * r.roarK
		end
		for _, f in r.flames do
			local a = f.a
			if not a.Parent then continue end
			if k <= 0 then
				f.p.Transparency, f.q.Transparency = 1, 1
				continue
			end
			local len = (2 + k * 7) * (0.85 + 0.3 * math.random())
			local wcf = a.WorldCFrame
			-- (along the spot's -Y, the cylinder's own X)
			local turn = CFrame.Angles(0, 0, math.rad(90))
			f.p.Size = Vector3.new(len * 0.7, 0.45 + k * 0.25, 0.45 + k * 0.25)
			f.p.CFrame = wcf * CFrame.new(0, -len * 0.35, 0) * turn
			f.p.Transparency = 0.1 + (1 - k) * 0.3
			f.q.Size = Vector3.new(len * 0.45, 1.1 + k * 0.5, 1.1 + k * 0.5)
			f.q.CFrame = wcf * CFrame.new(0, -len * 0.22, 0) * turn
			f.q.Transparency = 0.55 + (1 - k) * 0.25
		end
	end
end
RunService.PreSimulation:Connect(animate)

-- ------------------------------------------------------------------ your machine
local hidden: { ScreenGui } = {}
local function hideGame(on: boolean)
	local pg = me:FindFirstChildOfClass("PlayerGui")
	if not pg then return end
	if on then
		for _, g in pg:GetChildren() do
			if g:IsA("ScreenGui") and g.Name ~= "HollowHud" and g.Enabled then
				g.Enabled = false
				table.insert(hidden, g)
			end
		end
	else
		for _, g in hidden do if g.Parent then g.Enabled = true end end
		table.clear(hidden)
	end
end

-- the arena's light while you drive: Lighting is one global thing and the hub's look (HubLife, by zone) is indoor and
-- dark; the zone stays "hub", so this client sets the arena's own look and puts back exactly what it changed. HubLife
-- leaves the light alone while Finishing is set (HollowDrive sets it). (step 3 Play, 11 Dec: the arena under the
-- hub's look was black)
local LOOK: { [string]: { [string]: any } } = {
	Lighting = {
		ClockTime = 15.2, Brightness = 2.4, Ambient = Color3.fromRGB(74, 76, 84), OutdoorAmbient = Color3.fromRGB(126, 128, 136),
		ExposureCompensation = 0, EnvironmentDiffuseScale = 0.45, EnvironmentSpecularScale = 0.5,
	},
	Atmosphere = { Density = 0.27, Offset = 0.1, Haze = 1.4, Glare = 0.15, Color = Color3.fromRGB(196, 200, 208), Decay = Color3.fromRGB(118, 122, 132) },
	Bloom = { Intensity = 0.3, Size = 20, Threshold = 2.2 },
	ColorCorrection = { Brightness = 0, Contrast = 0.08, Saturation = -0.08, TintColor = Color3.fromRGB(255, 255, 255) },
	SunRays = { Intensity = 0.03 },
}
local lookSaved: { { inst: Instance, prop: string, v: any } }? = nil
local function lookTarget(name: string): Instance?
	if name == "Lighting" then return Lighting end
	return Lighting:FindFirstChildOfClass(name :: any)
end
local function arenaLook(on: boolean)
	if on then
		if lookSaved then return end
		local saved = {}
		for name, props in LOOK do
			local inst = lookTarget(name)
			if not inst then continue end
			for k, v in props do table.insert(saved, { inst = inst, prop = k, v = (inst :: any)[k] }) end
			TweenService:Create(inst, TweenInfo.new(0.6, Enum.EasingStyle.Sine), props):Play()
		end
		lookSaved = saved
	elseif lookSaved then
		for _, x in lookSaved do
			if x.inst.Parent or x.inst == Lighting then pcall(function() (x.inst :: any)[x.prop] = x.v end) end
		end
		lookSaved = nil
	end
end

local driving: Model? = nil
local onGarageKey: any = nil -- (below: the assembly screen's key)
local function take(model: Model)
	if driving == model then return end
	driving = model
	Drive.start(model)
	local okB, build = pcall(function() return HttpService:JSONDecode(model:GetAttribute("Build") :: string) end)
	Arms.start(Drive, if okB and type(build) == "table" then build else HC.DEFAULT_BUILD)
	Hud.show(true)
	if #hidden == 0 then hideGame(true) end
	arenaLook(true)
	CAS:BindActionAtPriority("HollowGarage", onGarageKey, false, Enum.ContextActionPriority.High.Value + 50, Enum.KeyCode.G, Enum.KeyCode.ButtonY)
	Touch.start(Drive, Arms)
	Hud.touchLayout(Touch.wanted())
end
local function release()
	driving = nil
	CAS:UnbindAction("HollowGarage")
	Touch.stop()
	if Garage.isOpen() then Garage.close() end
	Drive.hold = false
	Arms.stop()
	arenaLook(false)
	Drive.stop()
	Hud.show(false)
	hideGame(false)
end
Hud.onLeave = function()
	if Garage.isOpen() then Garage.close() end
	if ev then ev:FireServer("back") end
end
Garage.onLeave = Hud.onLeave

-- the assembly screen (G, the pad's Y, the HUD's button): your machine holds still while it's up
local function garage(open: boolean)
	if open and driving then
		local okB, b = pcall(function() return HttpService:JSONDecode((driving :: Model):GetAttribute("Build") :: string) end)
		local paint = {}
		for _, d in (driving :: Model):GetDescendants() do
			if d:IsA("BasePart") and type(d:GetAttribute("Ch")) == "string" and not paint[d:GetAttribute("Ch")] then paint[d:GetAttribute("Ch")] = d.Color end
		end
		Drive.hold = true
		Touch.stop()
		Garage.open(if okB and type(b) == "table" then b else nil, paint)
	else
		Garage.close() -- (the rest in Garage.onClose, which every way out runs)
	end
end
Garage.onClose = function()
	Drive.hold = false
	if driving then
		Touch.start(Drive, Arms)
		Hud.touchLayout(Touch.wanted())
	end
end
Hud.onGarage = function() garage(not Garage.isOpen()) end
Garage.onApply = function(b, paint)
	if not ev then return end
	local hexes = {}
	for ch, c in paint do hexes[ch] = c:ToHex() end
	ev:FireServer("paint", hexes)
	ev:FireServer("build", b)
	-- (APPLY closes the screen: the rebuilt machine is ready to drive; step 5 Play, 11 Dec, left it open and the
	-- machine held still under it)
	garage(false)
end
onGarageKey = function(_, state: Enum.UserInputState): Enum.ContextActionResult
	if state == Enum.UserInputState.Begin and driving then garage(not Garage.isOpen()) end
	return Enum.ContextActionResult.Sink
end

local function watch(folder: Instance)
	local function added(m: Instance)
		if not m:IsA("Model") then return end
		task.spawn(function()
			setup(m)
			if m:GetAttribute("PilotId") == me.UserId then take(m) end
		end)
	end
	for _, m in folder:GetChildren() do added(m) end
	folder.ChildAdded:Connect(added)
	folder.ChildRemoved:Connect(function(m)
		if m:IsA("Model") then
			drop(m)
			if driving == m then
				driving = nil
				if me:GetAttribute("Hollow") == nil then
					release()
				else
					Arms.stop()
					Drive.stop(true) -- (destroyed: the camera holds where it is until the next machine; the HUD stays up)
				end
			end
		end
	end)
end
-- (the folder appears with the first machine: no WaitForChild, so no "infinite yield" line in everyone's Play tests)
do
	local f = workspace:FindFirstChild(HC.MECHS)
	if f then
		watch(f)
	else
		local c: RBXScriptConnection? = nil
		c = workspace.ChildAdded:Connect(function(i)
			if i.Name == HC.MECHS and c then
				c:Disconnect()
				c = nil
				watch(i)
			end
		end)
	end
end
me:GetAttributeChangedSignal("Hollow"):Connect(function()
	if me:GetAttribute("Hollow") == nil and (driving or Hud.gui and Hud.gui.Enabled) then release() end
end)

-- the HUD and the aim the server passes on, each frame / ~10 a second
local sendT = 0
RunService.RenderStepped:Connect(function(dt)
	if not Drive.active then return end
	Hud.update(Drive, Arms.readout)
	sendT += dt
	if sendT >= 1 / HC.AIM_HZ and aimEv and Drive.s then
		sendT = 0
		local s = Drive.s
		local mv = (if s.boosting then 1 else 0) + (if s.lifting or s.hovering then 2 else 0) + (if s.qbT > 0 then 4 else 0) + (if s.grounded then 8 else 0)
		aimEv:FireServer(Drive.aim, mv)
	end
end)
