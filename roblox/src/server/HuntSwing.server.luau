--!strict
-- THE HOUSE's swings (29 Nov, the owner: "sitting on the swings you don't really sit on them can you also swing from
-- them?"). Each swing (HuntBuild: a Seat hung on a hinge under the beam, stopped at 75 degrees) is its rider's to move
-- while they sit: the rider's client simulates it (network owner) and pumps it (HuntSwing.client), so it is smooth for
-- the rider and replicated to everyone. Free, the server owns it again and lets it come to rest.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any

local free: { [Seat]: boolean } = {}
local function setup(seat: Seat)
	if free[seat] ~= nil then return end
	free[seat] = true
	pcall(function() seat:SetNetworkOwner(nil) end)
	seat:GetPropertyChangedSignal("Occupant"):Connect(function()
		local hum = seat.Occupant
		local p = if hum then Players:GetPlayerFromCharacter(hum.Parent) else nil
		pcall(function() seat:SetNetworkOwner(p) end)
		free[seat] = p == nil
	end)
end

task.spawn(function()
	local map = workspace:WaitForChild("Map")
	local house = map:WaitForChild(HC.HOUSE, 60)
	if not house then return end
	for _, d in house:GetDescendants() do
		if d:IsA("Seat") and d:GetAttribute("Swing") == true then setup(d) end
	end
	house.DescendantAdded:Connect(function(d)
		if d:IsA("Seat") and d:GetAttribute("Swing") == true then task.defer(setup, d) end
	end)
end)

-- a free swing slows to a stop
RunService.Heartbeat:Connect(function(dt: number)
	for seat, f in free do
		if not seat.Parent then free[seat] = nil; continue end
		if f then
			local w = seat.AssemblyAngularVelocity
			if w.Magnitude > 0.01 then seat.AssemblyAngularVelocity = w * math.max(0, 1 - 0.9 * dt) end
		end
	end
end)
