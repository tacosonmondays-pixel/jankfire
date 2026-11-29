--!strict
-- HOUSE HUNT's host in the hub (owner, 28 Nov: "There will be an npc in the lobby you can interact with!! He'll take you
-- to house hunt"). A plain body stands at each HuntHostSpot marker under workspace.Map (placed in Studio in a hub: the
-- Grand Rotunda's, a clear spot near PLAY; the marker's front is where he faces). He idles on the vault's mocap; one
-- prompt takes you and your party to THE HOUSE (HuntTravel.goGroup: a teleport once it's its own place, the in-place
-- move until then). No name tag, no lines: the prompt says HOUSE HUNT.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local CollectionService = game:GetService("CollectionService")

local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
local HuntTravel = require(script.Parent:WaitForChild("HuntTravel")) :: any

local built: { [BasePart]: Model } = {}

local function body(): Model?
	local d = Instance.new("HumanoidDescription")
	-- (plain: quiet colours, no clothing pictures, nothing written)
	d.HeadColor = Color3.fromRGB(234, 184, 146); d.LeftArmColor = d.HeadColor; d.RightArmColor = d.HeadColor
	d.TorsoColor = Color3.fromRGB(58, 66, 82); d.LeftLegColor = Color3.fromRGB(70, 72, 78); d.RightLegColor = d.LeftLegColor
	local ok, m = pcall(function() return Players:CreateHumanoidModelFromDescription(d, Enum.HumanoidRigType.R15) end)
	if not ok or not m then warn("[HuntHost] no body: " .. tostring(m)); return nil end
	return m
end

local function build(spot: BasePart)
	if built[spot] and built[spot].Parent then return end
	local m = body()
	if not m then return end
	m.Name = "HuntHost"
	local hum = m:FindFirstChildOfClass("Humanoid") :: Humanoid
	hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	hum.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
	hum.BreakJointsOnDeath = false
	local root = m:FindFirstChild("HumanoidRootPart") :: BasePart
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then d.CanCollide = false; d.CanTouch = false end
		if d:IsA("Script") or d:IsA("LocalScript") then d:Destroy() end
	end
	root.Anchored = true
	-- on the marker, facing its front, feet on its top
	local look = Vector3.new(spot.CFrame.LookVector.X, 0, spot.CFrame.LookVector.Z)
	if look.Magnitude < 1e-3 then look = Vector3.new(0, 0, -1) end
	local feet = spot.Position + Vector3.new(0, spot.Size.Y / 2, 0)
	m:PivotTo(CFrame.lookAt(feet, feet + look.Unit) * CFrame.new(0, hum.HipHeight + root.Size.Y / 2, 0))
	m.Parent = spot.Parent
	-- the idle (the vault's mocap, HuntConfig.ANIMS)
	local idle = HC.ANIMS and HC.ANIMS.R15 and HC.ANIMS.R15.idle
	if idle then
		local an = hum:FindFirstChildOfClass("Animator") or Instance.new("Animator", hum)
		local a = Instance.new("Animation"); a.AnimationId = "rbxassetid://" .. tostring(idle)
		local ok, tr = pcall(function() return (an :: Animator):LoadAnimation(a) end)
		if ok and tr then tr.Looped = true; tr.Priority = Enum.AnimationPriority.Idle; tr:Play(0.3) end
	end
	local pr = Instance.new("ProximityPrompt")
	pr.ActionText = HC.TITLE or "HOUSE HUNT"; pr.ObjectText = ""
	pr.KeyboardKeyCode = Enum.KeyCode.F; pr.GamepadKeyCode = Enum.KeyCode.ButtonX
	pr.HoldDuration = 0.3; pr.MaxActivationDistance = 10; pr.RequiresLineOfSight = false
	pr.Parent = root
	pr.Triggered:Connect(function(p: Player)
		local ok, why = HuntTravel.goGroup(p)
		if not ok and why then warn(("[HuntHost] %s: %s"):format(p.Name, why)) end
	end)
	built[spot] = m
end

local function scan()
	local map = workspace:FindFirstChild("Map")
	if not map then return end
	for _, d in map:GetDescendants() do
		if d:IsA("BasePart") and d.Name == "HuntHostSpot" then build(d) end
	end
end
task.defer(scan)
CollectionService:GetInstanceAddedSignal("HuntHostSpot"):Connect(function(d) if d:IsA("BasePart") then build(d) end end)
-- (hubs are swapped in and out: look again now and then for a new marker)
task.spawn(function()
	while true do task.wait(15); scan() end
end)
