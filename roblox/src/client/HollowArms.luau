--!strict
-- HOLLOWFRAME's weapons on the pilot's client (roblox/docs/HOLLOWFRAME.md section 5), plus every machine's shots as
-- the others see them.
--   LMB (pad RT) the right hand's weapon, RMB (pad LT) the left hand's: each weapon on its own, its own ammo and rate
--   R (pad X)    reload the rifle(s)
--   X (pad RB)   lock assist on / off. on: a machine held near the crosshair, in the head's lock range and in sight,
--                locks after the head's lock time (the HUD's box fills); missiles home on it and rifle shots go to
--                its middle. off: both go to the aim point
-- rifle: hitscan from the muzzle to the crosshair's point with spread; this client casts and claims, the server
-- checks (server/HollowWeapons). heat: every shot adds the weapon's heat; an overheated machine can't fire. recoil
-- kicks the view by the arm's recoil.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UIS = game:GetService("UserInputService")
local CAS = game:GetService("ContextActionService")
local Debris = game:GetService("Debris")

local me = Players.LocalPlayer
local Shared = ReplicatedStorage:WaitForChild("Jankfire")
local HC = require(Shared:WaitForChild("HollowConfig")) :: any
local Parts = require(Shared:WaitForChild("HollowParts")) :: any
local Move = require(Shared:WaitForChild("HollowMove")) :: any
local Sfx = require(script.Parent:WaitForChild("Sfx")) :: any

local A = {}
A.ev = nil :: RemoteEvent?
A.lockOn = true
A.lockTarget = nil :: Model?
A.lockK = 0
A.readout = { l = "", r = "" } :: any
A.hits = {} :: { any } -- recent confirmed hits { t, dmg, zone } for the HUD's marker

local D: any = nil -- HollowDrive
local held = { L = false, R = false }
local slots: { [string]: any } = {} -- { def, wp, mag, reserve, lastT, cdUntil, reloadUntil, bloom }
local fx = Instance.new("Folder")
fx.Name = "HollowShots"
fx.Parent = workspace.CurrentCamera

-- ------------------------------------------------------------------ the look of a shot
local function neon(size: Vector3, cf: CFrame, color: Color3, life: number, grow: Vector3?): BasePart
	local p = Instance.new("Part")
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Material = Enum.Material.Neon
	p.Color = color
	p.Size = size
	p.CFrame = cf
	p.Parent = fx
	local TweenService = game:GetService("TweenService")
	TweenService:Create(p, TweenInfo.new(life, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Transparency = 1, Size = grow or size }):Play()
	Debris:AddItem(p, life + 0.05)
	return p
end
local TRACER = Color3.fromRGB(255, 220, 160)
function A.tracer(from: Vector3, to: Vector3, loud: boolean?)
	if loud then Sfx.play("gun_ar", from) end
	local d = to - from
	local len = d.Magnitude
	if len < 0.5 then return end
	neon(Vector3.new(0.25, 0.25, len), CFrame.lookAt(from, to) * CFrame.new(0, 0, -len / 2), TRACER, 0.09)
	neon(Vector3.new(1.6, 1.6, 1.6), CFrame.new(from), Color3.fromRGB(255, 200, 120), 0.06, Vector3.new(2.6, 2.6, 2.6))
	neon(Vector3.new(1, 1, 1), CFrame.new(to), Color3.fromRGB(255, 180, 90), 0.12, Vector3.new(2.4, 2.4, 2.4))
end
function A.boom(at: Vector3, r: number)
	local p = neon(Vector3.one * 2, CFrame.new(at), Color3.fromRGB(255, 170, 80), 0.35, Vector3.one * r * 2)
	p.Shape = Enum.PartType.Ball
	local q = neon(Vector3.one * r * 0.8, CFrame.new(at), Color3.fromRGB(255, 240, 200), 0.15, Vector3.one * r * 1.2)
	q.Shape = Enum.PartType.Ball
end

-- missiles in flight as this client draws them (the server's flight, re-run here from its launch: same homing rule)
type Flying = { id: number, part: BasePart, pos: Vector3, vel: Vector3, target: Model?, aim: Vector3, t: number, wp: any, puffT: number? }
local flying: { [number]: Flying } = {}
function A.launch(id: number, from: Model?, origin: Vector3, v0: Vector3, target: Model?, aim: Vector3)
	local wp = Parts.byId.WP_MISSILE.weapon
	local p = Instance.new("Part")
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.Material = Enum.Material.Neon
	p.Color = Color3.fromRGB(255, 210, 150)
	p.Size = Vector3.new(0.7, 0.7, 2.6)
	p.CFrame = CFrame.lookAt(origin, origin + v0)
	p.Parent = fx
	flying[id] = { id = id, part = p, pos = origin, vel = v0, target = target, aim = aim, t = 0, wp = wp }
	Sfx.play("rig_missile", origin, 0.7)
	local _ = from
end
function A.land(id: number, at: Vector3)
	local f = flying[id]
	if f then
		f.part:Destroy()
		flying[id] = nil
	end
	A.boom(at, Parts.byId.WP_MISSILE.weapon.blast)
	Sfx.play("rig_missile_boom", at)
end
RunService.RenderStepped:Connect(function(dt)
	for id, f in flying do
		f.t += dt
		local wp = f.wp
		local goal = f.aim
		local tr = f.target
		local tr_root = tr and tr.PrimaryPart
		if tr_root and tr.Parent then goal = tr_root.Position + Vector3.new(0, 3, 0) end
		local speed = math.min(wp.speed, f.vel.Magnitude + wp.speed * 1.6 * dt)
		local dir = f.vel.Unit
		if f.t > 0.18 then
			local want = goal - f.pos
			if want.Magnitude > 0.1 then
				local ang = math.acos(math.clamp(dir:Dot(want.Unit), -1, 1))
				if ang > 1e-4 then dir = dir:Lerp(want.Unit, math.min(1, math.rad(wp.turn) * dt / ang)).Unit end
			end
		end
		f.vel = dir * speed
		local last = f.pos
		f.pos += f.vel * dt
		f.part.CFrame = CFrame.lookAt(f.pos, f.pos + dir)
		-- (a smoke puff left behind every few hundredths of a second: grey, growing, fading)
		f.puffT = (f.puffT or 0) + dt
		if f.puffT >= 0.04 then
			f.puffT = 0
			local puff = neon(Vector3.one * 1.2, CFrame.new(last), Color3.fromRGB(150, 150, 150), 0.6, Vector3.one * 3)
			puff.Material = Enum.Material.SmoothPlastic
			puff.Transparency = 0.4
		end
		if f.t > wp.life + 1 then f.part:Destroy(); flying[id] = nil end
	end
end)

-- ------------------------------------------------------------------ the pilot's weapons
local function weaponPart(k: string): BasePart?
	local m = D and D.model
	return m and m:FindFirstChild(if k == "L" then "WeaponL" else "WeaponR") :: BasePart?
end
local function spot(k: string, name: string): Vector3?
	local w = weaponPart(k)
	local a = w and w:FindFirstChild(name) :: Attachment?
	return if a then a.WorldPosition else nil
end

local kickAcc = 0 -- (the recoil the view hasn't taken back yet)
local shotParams = RaycastParams.new()
shotParams.FilterType = Enum.RaycastFilterType.Exclude

local function fireRifle(k: string, s: any)
	local origin = spot(k, "Muzzle")
	if not origin then return end
	local wp = s.wp
	local spread = math.rad(wp.spread + s.bloom)
	-- locked (the box full): the rifle's control system puts the shot on the machine's middle; the spread still
	-- applies, and the lock only holds while that machine stays near the crosshair (A.step), so it's an assist, not a
	-- free hit. free aim: the crosshair's point
	local goal = D.aim
	local lt = A.lockTarget
	if A.lockOn and A.lockK >= 1 and lt and lt.PrimaryPart then goal = lt.PrimaryPart.Position + Vector3.new(0, 3, 0) end
	local base = CFrame.lookAt(origin, goal)
	local dir = (base * CFrame.Angles((math.random() - 0.5) * 2 * spread, (math.random() - 0.5) * 2 * spread, 0)).LookVector
	shotParams.FilterDescendantsInstances = { D.model, fx, workspace.CurrentCamera }
	local r = workspace:Raycast(origin, dir * wp.range, shotParams)
	local hitPos = if r then r.Position else origin + dir * wp.range
	A.tracer(origin, hitPos)
	Sfx.play("gun_ar", nil, 0.8)
	s.mag -= 1
	s.lastT = os.clock()
	s.bloom = math.min(s.bloom + 0.2, 1.6)
	if A.ev then (A.ev :: RemoteEvent):FireServer("shot", k, origin, dir, if r then r.Instance else nil, if r then r.Position else nil) end
	-- heat, and the view's kick (by the arm's recoil: light arms kick more)
	if D.s and Move.addHeat(D.s, D.stats, wp.heat) then table.insert(D.events, { overheat = true }) end
	-- (a kick the view takes back on its own: step 4's Play held the trigger and the old kick climbed the view off the
	-- target and into the sky, 5 hits of 30 and the salvo's lock lost)
	local rc = math.max((if k == "L" then D.stats.recoilL else D.stats.recoilR) or 1, 0.5)
	local kick = math.rad(wp.recoil or 0.6) * 0.35 / rc
	D.pitch += kick
	kickAcc += kick
	D.yaw += (math.random() - 0.5) * math.rad(wp.recoil or 0.6) * 0.25 / rc
end

local function fireSalvo(k: string, s: any)
	local origin = spot(k, "Tube1")
	if not origin then return end
	s.cdUntil = os.clock() + s.wp.cooldown
	s.lastT = os.clock()
	s.mag = math.max(0, s.mag - s.wp.salvo)
	local target = if A.lockOn and A.lockK >= 1 then A.lockTarget else nil
	if A.ev then (A.ev :: RemoteEvent):FireServer("salvo", k, origin, D.aim, target) end
	if D.s and Move.addHeat(D.s, D.stats, s.wp.heat) then table.insert(D.events, { overheat = true }) end
end

local function reload()
	for k, s in slots do
		if s.wp.kind == "rifle" and s.mag < s.wp.mag and s.reserve > 0 and s.reloadUntil < os.clock() then
			s.reloadUntil = os.clock() + s.wp.reload
			if A.ev then (A.ev :: RemoteEvent):FireServer("reload", k) end
		end
	end
end

-- each frame (HollowDrive.fire, after the movement)
local lastCandidate: Model? = nil
local lockParams = RaycastParams.new()
lockParams.FilterType = Enum.RaycastFilterType.Include
function A.step(dt: number)
	if not (D and D.active and D.model and D.s) then return end
	local m = D.model
	local dead = m:GetAttribute("Dead") == true
	local now = os.clock()
	-- the view takes its recoil back (fast: a held trigger bobs the view, it doesn't climb)
	if kickAcc > 0 then
		local back = kickAcc * math.min(1, dt * 7)
		D.pitch -= back
		kickAcc -= back
	end
	-- a reload ends here as the server's does (it fills the mag from the reserve); the server's count is the truth once
	-- the shooting has stopped for a moment
	for k, s in slots do
		if s.reloadUntil > 0 and now >= s.reloadUntil then
			s.reloadUntil = 0
			local take = math.min(s.wp.mag - s.mag, s.reserve)
			s.mag += take
			s.reserve -= take
			s.lastT = now
		end
		if now - s.lastT > 0.6 and s.reloadUntil == 0 then
			local am, rs = m:GetAttribute("Ammo" .. k), m:GetAttribute("Res" .. k)
			if type(am) == "number" then s.mag = am end
			if type(rs) == "number" then s.reserve = rs end
		end
		s.bloom = math.max(0, s.bloom - dt * 2.5)
	end
	-- the lock
	local cam = workspace.CurrentCamera
	local best, bestA = nil, math.rad(7)
	if A.lockOn and not dead then
		local map = workspace:FindFirstChild("Map")
		local hf = map and map:FindFirstChild(HC.MAP)
		lockParams.FilterDescendantsInstances = if hf then { hf } else {}
		local folder = workspace:FindFirstChild(HC.MECHS)
		for _, o in (if folder then folder:GetChildren() else {}) do
			if o == m or not o:IsA("Model") or o:GetAttribute("Dead") == true then continue end
			local r = o.PrimaryPart
			if not r then continue end
			local at = r.Position + Vector3.new(0, 3, 0)
			local d = at - cam.CFrame.Position
			if (at - D.root.Position).Magnitude > D.stats.lockRange then continue end
			local ang = math.acos(math.clamp(cam.CFrame.LookVector:Dot(d.Unit), -1, 1))
			if ang < bestA and not workspace:Raycast(D.root.Position + Vector3.new(0, 6, 0), at - (D.root.Position + Vector3.new(0, 6, 0)), lockParams) then
				best, bestA = o, ang
			end
		end
	end
	if best and best == lastCandidate then
		A.lockK = math.min(1, A.lockK + dt / math.max(D.stats.lockTime, 0.1))
	else
		A.lockK = if best then 0 else math.max(0, A.lockK - dt * 3)
	end
	lastCandidate = best
	A.lockTarget = best or (if A.lockK > 0 then A.lockTarget else nil)
	-- the triggers
	if not dead and not D.hold and not D.s.overheat then
		for k, s in slots do
			if not held[k] then continue end
			if s.wp.kind == "rifle" then
				if s.reloadUntil == 0 and s.mag > 0 and now - s.lastT >= 1 / s.wp.rate then fireRifle(k, s) end
				if s.mag <= 0 and s.reloadUntil == 0 then reload() end
			elseif s.wp.kind == "missile" then
				if now >= s.cdUntil and s.mag > 0 then fireSalvo(k, s) end
			end
		end
	end
	-- the read-out
	local function line(k: string): string
		local s = slots[k]
		if not s then return "" end
		if s.wp.kind == "rifle" then
			if s.reloadUntil > 0 then return s.def.name .. "   RELOADING" end
			return ("%s   %d / %d"):format(s.def.name, s.mag, s.reserve)
		end
		local cd = s.cdUntil - now
		return ("%s   %d%s   %s"):format(s.def.name, s.mag, if cd > 0 then ("   %.1f"):format(cd) else "", if A.lockOn then "LOCK" else "FREE")
	end
	A.readout.l = "L  " .. line("L")
	A.readout.r = "R  " .. line("R")
	local lt = A.lockTarget
	local lr = lt and lt.PrimaryPart
	if lr and A.lockK > 0 then
		local sp, on = cam:WorldToViewportPoint(lr.Position + Vector3.new(0, 3, 0))
		A.readout.lock = if on then Vector2.new(sp.X, sp.Y) else nil
		A.readout.lockK = A.lockK
	else
		A.readout.lock = nil
	end
end

local function onFire(name: string, state: Enum.UserInputState): Enum.ContextActionResult
	local k = if name == "HollowFireL" then "L" else "R"
	held[k] = state == Enum.UserInputState.Begin or state == Enum.UserInputState.Change
	return Enum.ContextActionResult.Sink
end
local function onReload(_, state: Enum.UserInputState): Enum.ContextActionResult
	if state == Enum.UserInputState.Begin then reload() end
	return Enum.ContextActionResult.Sink
end
local function onLock(_, state: Enum.UserInputState): Enum.ContextActionResult
	if state == Enum.UserInputState.Begin then
		A.lockOn = not A.lockOn
		A.lockK = 0
	end
	return Enum.ContextActionResult.Sink
end

function A.start(drive: any, build: { [string]: string })
	D = drive
	table.clear(slots)
	for k, slot in { L = "WEAPON_L", R = "WEAPON_R" } do
		local def = Parts.byId[build[slot]]
		local wp = def and def.weapon
		if wp then
			slots[k] = { def = def, wp = wp, mag = wp.mag or wp.ammo or 0, reserve = wp.reserve or 0, lastT = 0, cdUntil = 0, reloadUntil = 0, bloom = 0 }
		end
	end
	held.L, held.R = false, false
	A.lockK = 0
	A.lockTarget = nil
	local P = Enum.ContextActionPriority.High.Value + 50
	CAS:BindActionAtPriority("HollowFireR", onFire, false, P, Enum.UserInputType.MouseButton1, Enum.KeyCode.ButtonR2)
	CAS:BindActionAtPriority("HollowFireL", onFire, false, P, Enum.UserInputType.MouseButton2, Enum.KeyCode.ButtonL2)
	CAS:BindActionAtPriority("HollowReload", onReload, false, P, Enum.KeyCode.R, Enum.KeyCode.ButtonX)
	CAS:BindActionAtPriority("HollowLock", onLock, false, P, Enum.KeyCode.X, Enum.KeyCode.ButtonR1)
	D.fire = A.step
end

function A.stop()
	for _, n in { "HollowFireR", "HollowFireL", "HollowReload", "HollowLock" } do CAS:UnbindAction(n) end
	held.L, held.R = false, false
	if D then D.fire = nil end
end

-- for touch buttons (step 6): hold a trigger from code
function A.hold(k: string, on: boolean) held[k] = on end
function A.doReload() reload() end
function A.toggleLock() onLock(nil, Enum.UserInputState.Begin) end

return A
