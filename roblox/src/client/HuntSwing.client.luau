--!strict
-- THE HOUSE's swings, the player's side (29 Nov, the owner: "can you also swing from them?"; main: hold forward/back to
-- pump it up to about 60 degrees, let go to slow it to a stop, the rider and the seat together, others see it, jump to
-- hop off at any point and land with no fling, a recorded chain creak that follows the swing's speed). Sitting on a
-- swing (a Seat with the attribute Swing) you own its physics (HuntSwing); forward or back (W / S, a stick, a phone's
-- thumbstick) adds swing along the way it is already going, nothing past HuntConfig.SWING.capDeg; let go and it slows.
-- Hopping off clears your speed. Every swing creaks with its own speed, for everyone near.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local me = Players.LocalPlayer
local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
local S = HC.SWING or {}
local PUMP, DAMP, CAP, WMAX = S.pump or 1.7, S.damp or 0.35, S.capDeg or 60, S.wMax or 3.0

local controls: any = nil
task.spawn(function()
	local ok, pm = pcall(function() return require(me:WaitForChild("PlayerScripts"):WaitForChild("PlayerModule", 20)) end)
	if ok and pm then controls = pm:GetControls() end
end)

-- the rider: pumping and slowing
RunService.Heartbeat:Connect(function(dt: number)
	local ch = me.Character
	local hum = ch and ch:FindFirstChildOfClass("Humanoid")
	local seat = hum and hum.SeatPart
	if not (seat and seat:GetAttribute("Swing") == true) then return end
	local model = seat.Parent
	local pivot = model and model:FindFirstChild("Pivot") :: BasePart?
	local hinge = model and model:FindFirstChildOfClass("HingeConstraint")
	if not (pivot and hinge) then return end
	local axis = pivot.CFrame.RightVector
	local w = seat.AssemblyAngularVelocity:Dot(axis)
	local mv = if controls then controls:GetMoveVector() else Vector3.zero
	if math.abs(mv.Z) > 0.25 or math.abs(mv.X) > 0.25 then
		if math.abs(hinge.CurrentAngle) < CAP then
			local dir = if math.abs(w) > 0.05 then math.sign(w) else (if mv.Z < 0 then 1 else -1)
			w += dir * PUMP * dt
		end
	else
		w *= math.max(0, 1 - DAMP * dt)
	end
	w = math.clamp(w, -WMAX, WMAX)
	seat.AssemblyAngularVelocity = axis * w
end)

-- hopping off: no fling
local function watch(ch: Model)
	local hum = ch:WaitForChild("Humanoid", 10) :: Humanoid?
	if not hum then return end
	local onSwing = false
	hum.Seated:Connect(function(active: boolean, part: BasePart?)
		if active then
			onSwing = part ~= nil and part:GetAttribute("Swing") == true
		elseif onSwing then
			onSwing = false
			task.defer(function()
				local root = ch:FindFirstChild("HumanoidRootPart") :: BasePart?
				if root then
					local v = root.AssemblyLinearVelocity
					root.AssemblyLinearVelocity = Vector3.new(0, math.max(0, math.min(v.Y, 20)), 0)
					root.AssemblyAngularVelocity = Vector3.zero
				end
			end)
		end
	end)
end
if me.Character then task.spawn(watch, me.Character) end
me.CharacterAdded:Connect(watch)

-- every swing creaks with its speed
local creaks: { [BasePart]: Sound } = {}
RunService.RenderStepped:Connect(function()
	local map = workspace:FindFirstChild("Map")
	local house = map and map:FindFirstChild(HC.HOUSE)
	if not house then return end
	if next(creaks) == nil then
		for _, d in house:GetDescendants() do
			if d:IsA("Seat") and d:GetAttribute("Swing") == true and S.creak then
				local s = Instance.new("Sound")
				s.Name = "Creak"; s.SoundId = "rbxassetid://" .. S.creak; s.Looped = true; s.Volume = 0
				s.RollOffMode = Enum.RollOffMode.InverseTapered; s.RollOffMinDistance = 8; s.RollOffMaxDistance = 50
				s.Parent = d
				creaks[d] = s
			end
		end
		if next(creaks) == nil then creaks[house :: any] = Instance.new("Sound") end -- (none: don't look every frame)
	end
	for seat, s in creaks do
		if not seat:IsA("Seat") then continue end
		local w = seat.AssemblyAngularVelocity.Magnitude
		local k = math.clamp(w / 2.4, 0, 1)
		s.Volume = (S.creakVol or 0.3) * k
		s.PlaybackSpeed = 0.85 + 0.3 * k
		if k > 0.04 and not s.IsPlaying then s:Play() elseif k <= 0.02 and s.IsPlaying then s:Pause() end
	end
end)
