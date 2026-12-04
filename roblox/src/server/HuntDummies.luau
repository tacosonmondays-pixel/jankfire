--!strict
-- THE HOUSE's training dummies (3 Dec 2026; main for the owner: "a training dummies corner in the back yard: 3-4
-- dummies, all moves land and ragdoll like a player, then reset to their spot"). In the lobby only: the house's map def
-- strips Hunt/Dummies from a round's copy (HuntConfig), and only lobby players' moves reach them (Hunt.luau's
-- HuntMoves.extra). The markers are the layout's (tools/roblox/hunt_house_layout.py DUMMIES, HuntBuild):
--   Map.<HOUSE>.Hunt.Dummies.Spot   where a dummy stands, its LookVector the way it faces; attributes Platform (the
--                                   low platform's height, 0 = the lawn), PlatformW, Move, Index
--   Map.<HOUSE>.Hunt.Dummies.Mark   a key cap on the lawn in front (attribute Move): HuntDummyMarks.client draws it
-- Each Spot gets an R15 body (the training hall's dummy: tan, slate legs, a ring on the chest, no face, no name) and a
-- Rules fighter of kind "dummy": never a player, so no score, no kill feed, nothing in a round's counts. It never dies
-- (every hurt is healed back at once). A move downs it through HuntRagdoll's stand-in physics, and it gets up by
-- itself; once it has lain still or stood off its spot for RESET s it is put back on its spot, facing the way it was.
--   HuntDummies.start()        build them (Hunt.start)
--   HuntDummies.fighters()     their fighters (for HuntMoves.extra and the lobby's weapons)
--   HuntDummies.isDummy(f)
--   HuntDummies.reset(i?)      put one (or all) back now (tests)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
local Fight = require(script.Parent:WaitForChild("Fight")) :: any
local Rules = require(script.Parent:WaitForChild("Rules")) :: any
local HuntRagdoll = require(script.Parent:WaitForChild("HuntRagdoll")) :: any

local HuntDummies = {}

local RESET = 2.5        -- s still (or standing) off its spot before it goes back
local OFF = 1.5          -- studs from its spot that count as off it
local FELL = 30          -- studs under its spot: gone off the map, back at once
local HP = 10000         -- its fighter's HP (see make)
local TAN, LEGS = Color3.fromRGB(180, 154, 122), Color3.fromRGB(74, 78, 87) -- (server/Dummies: the hall's dummies)
local RED, PALE = Color3.fromRGB(200, 70, 60), Color3.fromRGB(236, 234, 228)
local WOOD, WOOD_TOP = Color3.fromRGB(104, 86, 70), Color3.fromRGB(126, 106, 86)

type D = { i: number, f: any, m: Model, home: CFrame, offT: number?, platform: Instance? }
local list: { D } = {}
local byF: { [any]: D } = {}
local folder: Instance? = nil

local function now(): number return workspace:GetServerTimeNow() end

local function body(name: string): Model?
	local ok, m = pcall(function()
		local d = Instance.new("HumanoidDescription")
		d.HeadColor, d.TorsoColor = TAN, TAN
		d.LeftArmColor, d.RightArmColor, d.LeftLegColor, d.RightLegColor = TAN, TAN, LEGS, LEGS
		return Players:CreateHumanoidModelFromDescription(d, Enum.HumanoidRigType.R15)
	end)
	if not ok or not m then return nil end
	local model = m :: Model
	model.Name = name
	-- no face, no clothes: a dummy
	-- (Studio: the face came back after the body went into the world: it's taken off then too, and whenever it reappears)
	local head = model:FindFirstChild("Head")
	if head then
		for _, x in head:GetChildren() do if x:IsA("Decal") then x:Destroy() end end
		head.ChildAdded:Connect(function(x) if x:IsA("Decal") then task.defer(function() x:Destroy() end) end end)
	end
	for _, x in model:GetChildren() do if x:IsA("Shirt") or x:IsA("Pants") or x:IsA("ShirtGraphic") or x:IsA("Accessory") then x:Destroy() end end
	-- the ring on the chest (the hall's dummies)
	local torso = model:FindFirstChild("UpperTorso") :: BasePart?
	if torso then
		for i, r in { { 1.7, PALE }, { 0.8, RED } } do
			local disc = Instance.new("Part")
			disc.Name = "Ring"; disc.Shape = Enum.PartType.Cylinder; disc.Size = Vector3.new(0.12, r[1], r[1])
			disc.Color = r[2]; disc.Material = Enum.Material.SmoothPlastic; disc.CanCollide = false; disc.CanQuery = false
			disc.CanTouch = false; disc.Massless = true; disc.CastShadow = false
			disc.CFrame = torso.CFrame * CFrame.new(0, 0.15, -(torso.Size.Z / 2 + 0.04 + 0.05 * i)) * CFrame.Angles(0, math.pi / 2, 0)
			local w = Instance.new("WeldConstraint"); w.Part0 = torso; w.Part1 = disc; w.Parent = disc
			disc.Parent = model
		end
	end
	local hum = model:FindFirstChildOfClass("Humanoid")
	if hum then
		hum.BreakJointsOnDeath = false
		hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
		hum.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
		hum.WalkSpeed = 0; hum.JumpPower = 0; hum.UseJumpPower = true
		hum.AutoRotate = false
		-- (3 Dec, Studio: a jab's light knock tipped one over; a player stays up, so it does too: only a real down, the
		-- HuntRagdoll, lays it flat)
		hum:SetStateEnabled(Enum.HumanoidStateType.FallingDown, false)
		hum:SetStateEnabled(Enum.HumanoidStateType.Ragdoll, false)
	end
	local hs = model:FindFirstChild("Health")
	if hs then hs:Destroy() end
	model:SetAttribute("Dummy", true)
	model:SetAttribute("HuntDummy", true)
	return model
end

-- the low platform: a deck-wood block with a lighter top board, its top at the spot's height
local function platform(spot: BasePart, h: number, w: number, into: Instance): Instance
	local m = Instance.new("Model"); m.Name = "Platform"
	local function block(name: string, size: Vector3, cf: CFrame, col: Color3)
		local p = Instance.new("Part")
		p.Name = name; p.Anchored = true; p.Size = size; p.CFrame = cf; p.Color = col
		p.Material = Enum.Material.Wood; p.CanCollide = true; p.CanQuery = true; p.CanTouch = false
		p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
		p:SetAttribute("Mat", "wood")
		p.Parent = m
	end
	-- (spot sits on the lawn: the platform's body from the lawn up to h - 0.3, then a 0.3 top board a touch narrower)
	block("Body", Vector3.new(w, h - 0.3, w), spot.CFrame * CFrame.new(0, (h - 0.3) / 2, 0), WOOD)
	block("Top", Vector3.new(w - 0.4, 0.3, w - 0.4), spot.CFrame * CFrame.new(0, h - 0.15, 0), WOOD_TOP)
	m.Parent = into
	return m
end

local function place(d: D)
	local root = d.m:FindFirstChild("HumanoidRootPart") :: BasePart?
	local hum = d.m:FindFirstChildOfClass("Humanoid")
	if HuntRagdoll.isDown(d.f) and HuntRagdoll.up then pcall(HuntRagdoll.up, d.f) end
	for _, p in d.m:GetDescendants() do
		if p:IsA("BasePart") then p.AssemblyLinearVelocity = Vector3.zero; p.AssemblyAngularVelocity = Vector3.zero end
	end
	if hum then
		hum.PlatformStand = false
		hum:ChangeState(Enum.HumanoidStateType.GettingUp)
		hum.Health = hum.MaxHealth
	end
	local hip = if hum then hum.HipHeight else 2
	local half = if root then root.Size.Y / 2 else 1
	d.m:PivotTo(d.home * CFrame.new(0, hip + half + 0.05, 0))
	if root then pcall(function() root:SetNetworkOwner(nil) end) end
	d.f.hp = d.f.maxHp or HP
	d.offT = nil
end

local function make(i: number, spot: BasePart, into: Instance): D?
	local h = tonumber(spot:GetAttribute("Platform")) or 0
	local w = tonumber(spot:GetAttribute("PlatformW")) or 7
	local plat = if h > 0 then platform(spot, h, w, into) else nil
	local m = body("Dummy" .. i)
	if not m then return nil end
	-- (home: the spot raised to the platform's top, facing the spot's way)
	local home = spot.CFrame * CFrame.new(0, h, 0)
	m.Parent = into
	local f = Rules.newFighter("dummy", "Dummy", m)
	Rules.spawn(f, now())
	-- (never dies: a death would hand it to Fight.spawn, which swaps the body for the hall's dummy; a deep pool, healed
	-- after every hit, so even a sniper's headshot only shows its number)
	f.maxHp = HP; f.hp = HP
	f.huntDummy = true
	Fight.byModel[m] = f
	table.insert(Fight.all, f)
	local d: D = { i = i, f = f, m = m, home = home, offT = nil, platform = plat }
	place(d)
	task.delay(1, function()
		local head = m:FindFirstChild("Head")
		if head then for _, x in head:GetChildren() do if x:IsA("Decal") then x:Destroy() end end end
	end)
	return d
end

function HuntDummies.fighters(): { any }
	local out = {}
	for _, d in list do if d.f.alive and d.m.Parent then table.insert(out, d.f) end end
	return out
end
function HuntDummies.isDummy(f: any): boolean return f ~= nil and byF[f] ~= nil end
function HuntDummies.reset(i: number?)
	for _, d in list do if i == nil or d.i == i then place(d) end end
end

local started = false
function HuntDummies.start()
	if started then return end
	started = true
	task.spawn(function()
		local map = workspace:WaitForChild("Map", 60)
		local h = map and map:WaitForChild(HC.HOUSE, 60)
		local hf = h and h:WaitForChild("Hunt", 60)
		local mk = hf and hf:WaitForChild("Dummies", 30)
		if not mk then return end
		local spots = {}
		for _, s in mk:GetChildren() do if s:IsA("BasePart") and s.Name == "Spot" then table.insert(spots, s) end end
		table.sort(spots, function(a, b) return (tonumber(a:GetAttribute("Index")) or 0) < (tonumber(b:GetAttribute("Index")) or 0) end)
		local into = Instance.new("Folder"); into.Name = "Bodies"; into.Parent = mk
		folder = into
		for i, s in spots do
			local d = make(i, s :: BasePart, into)
			if d then table.insert(list, d); byF[d.f] = d end
		end
		-- never dies: a hurt is healed back at once (the lobby's moves and weapons hit, nothing counts)
		Fight.onHurt(function(t: any)
			local d = byF[t]
			if not d then return end
			t.hp = t.maxHp or HP
			local hum = d.m:FindFirstChildOfClass("Humanoid")
			if hum then hum.Health = hum.MaxHealth end
		end)
	end)
	-- back on its spot: when it has lain or stood off it for RESET s (or fell off the map), or it died somehow
	local acc = 0
	RunService.Heartbeat:Connect(function(dt)
		acc += dt
		if acc < 0.2 then return end
		acc = 0
		local t = os.clock()
		for _, d in list do
			if not d.m.Parent then continue end
			if not d.f.alive then Rules.spawn(d.f, now()); place(d); continue end
			local root = d.m:FindFirstChild("HumanoidRootPart") :: BasePart?
			if not root then continue end
			local hum = d.m:FindFirstChildOfClass("Humanoid")
			if hum and hum.Health < hum.MaxHealth then hum.Health = hum.MaxHealth end
			local at = root.Position
			if at.Y < d.home.Position.Y - FELL then place(d); continue end
			local flat = Vector3.new(at.X - d.home.Position.X, 0, at.Z - d.home.Position.Z).Magnitude
			local still = root.AssemblyLinearVelocity.Magnitude < 1.5
			if flat > OFF and still and not HuntRagdoll.isDown(d.f) then
				d.offT = d.offT or t
				if t - (d.offT :: number) >= RESET then place(d) end
			elseif flat <= OFF and not HuntRagdoll.isDown(d.f) then
				d.offT = nil
				-- (a nudge turned it: face its way again)
				local lv = root.CFrame.LookVector
				if lv:Dot(d.home.LookVector) < 0.95 and still then
					root.CFrame = CFrame.lookAt(root.Position, root.Position + d.home.LookVector)
				end
			else
				d.offT = nil
			end
		end
	end)
end

return HuntDummies
