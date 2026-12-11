--!strict
-- HOLLOWFRAME's pilot side (roblox/docs/HOLLOWFRAME.md section 4): input, the pilot's own machine's movement (shared/
-- HollowMove: the pilot owns its physics) and the camera. Started by HollowClient when the server hands you a machine.
--   keys      WASD move, mouse aims, Shift: a tap is a quick boost, held is the ground boost (and a glide in the air),
--             Space hops and lifts while held, Ctrl / C descends, Alt frees the cursor
--   pad       left stick move, right stick aim, LB boost (tap / hold as Shift), A lift, B descend
--   camera    over the right shoulder at the machine's own scale; the follow lags by weight (a heavy machine's view
--             trails it), landings shake it by impact and weight, boosts widen the view
-- The camera is ours while you drive: the player attribute Finishing = "hollow" tells the game's own cameras (the
-- shoulder camera's watchdog, the pad look, the death camera) that something has it, as a cutscene does.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UIS = game:GetService("UserInputService")
local CAS = game:GetService("ContextActionService")
local HttpService = game:GetService("HttpService")

local me = Players.LocalPlayer
local Shared = ReplicatedStorage:WaitForChild("Jankfire")
local HC = require(Shared:WaitForChild("HollowConfig")) :: any
local Move = require(Shared:WaitForChild("HollowMove")) :: any
local Stats = require(Shared:WaitForChild("HollowStats")) :: any
local Parts = require(Shared:WaitForChild("HollowParts")) :: any

local D = {}
D.active = false
D.model = nil :: Model?
D.root = nil :: BasePart?
D.stats = nil :: any
D.s = nil :: any
D.aim = Vector3.zero -- where the crosshair's ray lands (world)
D.aimPart = nil :: BasePart? -- what it landed on
D.yaw, D.pitch = 0, 0
D.events = {} :: { any } -- this frame's movement events (land, qb, hop, enOut, overheat, cooled) for the HUD
D.fire = nil :: ((dt: number) -> ())? -- (HollowClient's weapons: run each frame after the movement)
D.freeCursor = false
D.hold = false -- (the assembly screen is up: no moving, firing or looking; the cursor is free)
D.speed = 0

local HOLD = 0.2 -- s Shift is held before it's a boost and not a quick boost
local inp = { boostDown = false, boostT = 0, qb = false, up = false, down = false, padMove = Vector3.zero, padLook = Vector2.zero }
local conns: { RBXScriptConnection } = {}
local groundParams = RaycastParams.new()
groundParams.FilterType = Enum.RaycastFilterType.Include
local aimParams = RaycastParams.new()
aimParams.FilterType = Enum.RaycastFilterType.Exclude
local camParams = RaycastParams.new()
camParams.FilterType = Enum.RaycastFilterType.Include

-- the follow and the shake
local follow: Vector3? = nil
local shake, shakeT = 0, 0
local fovKick = 0
local lift: VectorForce? = nil
local face: AlignOrientation? = nil
local baseFov = 70 -- (the player's own field of view, from their settings: put back on the way out)
local fovNow = 70 -- (kept here, not read back from the camera: Arsenal writes the camera's FOV every frame at
-- Camera+2, so easing from cam.FieldOfView never got past a fraction of the boost's widening; step 3 Play, 11 Dec)

local function mapFolder(): Instance?
	local map = workspace:FindFirstChild("Map")
	return map and map:FindFirstChild(HC.MAP)
end

-- ------------------------------------------------------------------ input
local function onBoost(_, state: Enum.UserInputState): Enum.ContextActionResult
	if state == Enum.UserInputState.Begin then
		inp.boostDown = true
		inp.boostT = os.clock()
		inp.qb = true -- (the press is a quick boost; held past HOLD it's the boost)
	elseif state == Enum.UserInputState.End or state == Enum.UserInputState.Cancel then
		inp.boostDown = false
	end
	return Enum.ContextActionResult.Sink
end
local function onUp(_, state: Enum.UserInputState): Enum.ContextActionResult
	inp.up = state == Enum.UserInputState.Begin or state == Enum.UserInputState.Change
	return Enum.ContextActionResult.Sink
end
local function onDown(_, state: Enum.UserInputState): Enum.ContextActionResult
	inp.down = state == Enum.UserInputState.Begin or state == Enum.UserInputState.Change
	return Enum.ContextActionResult.Sink
end
local function onFree(_, state: Enum.UserInputState): Enum.ContextActionResult
	D.freeCursor = state == Enum.UserInputState.Begin
	return Enum.ContextActionResult.Sink
end
-- touch (client/HollowTouch): the same inputs from the on-screen controls
D.touchMove = Vector3.zero -- (like the pad's left stick: x right, z back, length up to 1)
function D.press(name: string, down: boolean)
	local st = if down then Enum.UserInputState.Begin else Enum.UserInputState.End
	if name == "boost" then onBoost(nil, st) elseif name == "up" then onUp(nil, st) elseif name == "down" then onDown(nil, st) end
end
function D.look(dx: number, dy: number) -- (a drag on the screen, in pixels)
	if D.hold then return end
	local sens = 0.0055 * UserSettings():GetService("UserGameSettings").MouseSensitivity
	D.yaw -= dx * sens
	D.pitch = math.clamp(D.pitch - dy * sens, -1.1, 1.2)
end
local function onPad(_, state: Enum.UserInputState, io: InputObject): Enum.ContextActionResult
	if io.KeyCode == Enum.KeyCode.Thumbstick1 then
		local p = io.Position
		inp.padMove = if p.Magnitude > 0.15 then Vector3.new(p.X, 0, -p.Y) else Vector3.zero
	elseif io.KeyCode == Enum.KeyCode.Thumbstick2 then
		local p = io.Position
		inp.padLook = if p.Magnitude > 0.15 then Vector2.new(p.X, p.Y) else Vector2.zero
	end
	if state == Enum.UserInputState.End or state == Enum.UserInputState.Cancel then
		if io.KeyCode == Enum.KeyCode.Thumbstick1 then inp.padMove = Vector3.zero else inp.padLook = Vector2.zero end
	end
	return Enum.ContextActionResult.Sink
end

local function moveInput(): Vector3
	-- keys and the pad's stick, turned to the camera's yaw
	local x, z = 0, 0
	if not UIS:GetFocusedTextBox() then
		if UIS:IsKeyDown(Enum.KeyCode.W) then z -= 1 end
		if UIS:IsKeyDown(Enum.KeyCode.S) then z += 1 end
		if UIS:IsKeyDown(Enum.KeyCode.A) then x -= 1 end
		if UIS:IsKeyDown(Enum.KeyCode.D) then x += 1 end
	end
	local local3 = Vector3.new(x, 0, z) + inp.padMove + D.touchMove
	if local3.Magnitude < 0.05 then return Vector3.zero end
	if local3.Magnitude > 1 then local3 = local3.Unit end
	local fwd = Vector3.new(-math.sin(D.yaw), 0, -math.cos(D.yaw))
	local right = Vector3.new(math.cos(D.yaw), 0, -math.sin(D.yaw))
	return right * local3.X - fwd * local3.Z
end

-- ------------------------------------------------------------------ the frame
local function physics(dt: number)
	local model, root = D.model, D.root
	if not (model and root and root.Parent) then return end
	local dead = model:GetAttribute("Dead") == true or D.hold
	local standH = (model:GetAttribute("StandH") :: number?) or 13
	local pos, vel = root.Position, root.AssemblyLinearVelocity
	local gy = Move.ground(pos, standH, groundParams)
	local held = inp.boostDown and os.clock() - inp.boostT >= HOLD
	local i = {
		move = if dead then Vector3.zero else moveInput(),
		boost = held and not dead, qb = inp.qb and not dead, up = inp.up and not dead, down = inp.down,
		yaw = D.yaw, staggered = model:GetAttribute("Staggered") == true,
	}
	inp.qb = false
	local v, ev = Move.step(D.s, i, D.stats, dt, pos, vel, standH, gy)
	-- (the arena's lid: no lifting past it)
	if pos.Y > HC.ORIGIN.Y + 300 and v.Y > 0 then v = Vector3.new(v.X, 0, v.Z) end
	root.AssemblyLinearVelocity = v
	if face then face.CFrame = CFrame.Angles(0, D.s.yaw, 0) end
	if lift then
		local f = root.AssemblyMass * workspace.Gravity
		if math.abs(lift.Force.Y - f) > 1 then lift.Force = Vector3.new(0, f, 0) end
	end
	D.speed = Vector3.new(v.X, 0, v.Z).Magnitude
	if next(ev) then table.insert(D.events, ev) end
	-- camera reactions (heavier: harder, slower to settle)
	local wf = math.clamp((D.stats.weight - 6000) / 6000, 0, 1)
	if ev.land then
		shake = math.max(shake, math.clamp(ev.land / 120, 0.1, 1) * (0.5 + wf))
		shakeT = 0
	end
	if ev.qb then fovKick = 7 end
	if D.fire then D.fire(dt) end
end

local function camera(dt: number)
	local model, root = D.model, D.root
	local cam = workspace.CurrentCamera
	if not (model and root and root.Parent) then return end
	if cam.CameraType ~= Enum.CameraType.Scriptable then cam.CameraType = Enum.CameraType.Scriptable end
	-- the look: mouse (locked) and the pad's right stick
	if not D.freeCursor and not D.hold and UIS.MouseEnabled then
		UIS.MouseBehavior = Enum.MouseBehavior.LockCenter
		local delta = UIS:GetMouseDelta()
		local sens = 0.0042 * UserSettings():GetService("UserGameSettings").MouseSensitivity
		D.yaw -= delta.X * sens
		D.pitch -= delta.Y * sens
	else
		UIS.MouseBehavior = Enum.MouseBehavior.Default
	end
	if inp.padLook.Magnitude > 0 then
		D.yaw -= inp.padLook.X * 3.2 * dt
		D.pitch += inp.padLook.Y * 2.2 * dt
	end
	D.pitch = math.clamp(D.pitch, -1.1, 1.2)
	-- the follow point: the machine's head height, trailing by weight
	local h = (model:GetAttribute("Height") :: number?) or 23
	local standH = (model:GetAttribute("StandH") :: number?) or 13
	local want = root.Position + Vector3.new(0, h * 0.9 - standH, 0)
	local wf = math.clamp((D.stats.weight - 6000) / 6000, 0, 1)
	local k = 20 - 10 * wf
	follow = if follow then follow:Lerp(want, 1 - math.exp(-k * dt)) else want
	if (follow :: Vector3 - want).Magnitude > 40 then follow = want end
	local pivot = follow :: Vector3
	local rot = CFrame.Angles(0, D.yaw, 0) * CFrame.Angles(D.pitch, 0, 0)
	local off = Vector3.new(h * 0.34, h * 0.08, h * 1.3)
	local wantPos = (CFrame.new(pivot) * rot * CFrame.new(off)).Position
	-- (pulled in by walls, never inside one)
	local map = mapFolder()
	if map then
		camParams.FilterDescendantsInstances = { map }
		local d = wantPos - pivot
		local hit = workspace:Raycast(pivot, d, camParams)
		if hit then wantPos = pivot + d.Unit * math.max(hit.Distance - 1.5, 2) end
	end
	-- shake (landing) and the boost's wider view
	shakeT += dt
	shake = math.max(0, shake - dt * (2.4 - 1.2 * wf))
	local jitter = Vector3.zero
	if shake > 0 then
		local a = shake * 0.9
		jitter = Vector3.new(math.noise(shakeT * 18, 1) * a, math.noise(shakeT * 18, 2) * a, 0)
	end
	fovKick = math.max(0, fovKick - dt * 28)
	local boostFov = if D.s and D.s.boosting then 6 else 0
	fovNow += ((baseFov + boostFov + fovKick) - fovNow) * math.min(1, dt * 8)
	cam.FieldOfView = fovNow
	cam.CFrame = CFrame.new(wantPos) * rot * CFrame.new(jitter)
	-- the aim: from the camera through the crosshair, starting past the machine so it can't hit itself
	aimParams.FilterDescendantsInstances = { model }
	local look = cam.CFrame.LookVector
	local start = cam.CFrame.Position + look * (off.Z * 0.9)
	local r = workspace:Raycast(start, look * 1500, aimParams)
	D.aim = if r then r.Position else start + look * 1500
	D.aimPart = if r then r.Instance else nil
end

-- ------------------------------------------------------------------ start and stop
function D.start(model: Model)
	if D.active then D.stop() end
	local root = model.PrimaryPart
	if not root then return end
	local ok, build = pcall(function() return HttpService:JSONDecode(model:GetAttribute("Build") :: string) end)
	if not ok or type(build) ~= "table" then build = HC.DEFAULT_BUILD end
	D.model, D.root = model, root
	D.stats = Stats.calc(build, Parts)
	local look = root.CFrame.LookVector
	D.yaw = math.atan2(-look.X, -look.Z)
	D.pitch = -0.08
	D.s = Move.new(D.stats, D.yaw)
	D.active = true
	follow = nil
	lift = root:FindFirstChild("Lift") :: VectorForce?
	face = root:FindFirstChild("Face") :: AlignOrientation?
	local map = mapFolder()
	groundParams.FilterDescendantsInstances = if map then { map } else {}
	me:SetAttribute("Finishing", "hollow")
	local bf = me:GetAttribute("BaseFov")
	baseFov = if type(bf) == "number" then bf else workspace.CurrentCamera.FieldOfView
	fovNow = baseFov
	local P = Enum.ContextActionPriority.High.Value + 50
	CAS:BindActionAtPriority("HollowBoost", onBoost, false, P, Enum.KeyCode.LeftShift, Enum.KeyCode.RightShift, Enum.KeyCode.ButtonL1)
	CAS:BindActionAtPriority("HollowUp", onUp, false, P, Enum.KeyCode.Space, Enum.KeyCode.ButtonA)
	CAS:BindActionAtPriority("HollowDown", onDown, false, P, Enum.KeyCode.LeftControl, Enum.KeyCode.C, Enum.KeyCode.ButtonB)
	CAS:BindActionAtPriority("HollowFree", onFree, false, P, Enum.KeyCode.LeftAlt)
	CAS:BindActionAtPriority("HollowPad", onPad, false, P, Enum.KeyCode.Thumbstick1, Enum.KeyCode.Thumbstick2)
	table.insert(conns, RunService.PreSimulation:Connect(physics))
	RunService:BindToRenderStep("HollowCam", Enum.RenderPriority.Last.Value + 95, camera)
end

-- keepCam: between machines (destroyed, the next one on its way): input stops, the camera holds still where it is
function D.stop(keepCam: boolean?)
	if not D.active then return end
	D.active = false
	for _, c in conns do c:Disconnect() end
	table.clear(conns)
	pcall(function() RunService:UnbindFromRenderStep("HollowCam") end)
	for _, n in { "HollowBoost", "HollowUp", "HollowDown", "HollowFree", "HollowPad" } do CAS:UnbindAction(n) end
	inp.boostDown, inp.qb, inp.up, inp.down = false, false, false, false
	D.touchMove = Vector3.zero
	inp.padMove, inp.padLook = Vector3.zero, Vector2.zero
	D.model, D.root = nil, nil
	if keepCam then return end
	if me:GetAttribute("Finishing") == "hollow" then me:SetAttribute("Finishing", nil) end
	local cam = workspace.CurrentCamera
	cam.FieldOfView = baseFov
	cam.CameraType = Enum.CameraType.Custom
	local ch = me.Character
	local hum = ch and ch:FindFirstChildOfClass("Humanoid")
	if hum then cam.CameraSubject = hum end
	UIS.MouseBehavior = Enum.MouseBehavior.Default
end

return D
