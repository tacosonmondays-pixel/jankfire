--!strict
-- THE HOUSE's swings (29 Nov, the owner: "sitting on the swings you don't really sit on them can you also swing from
-- them?"). Each swing (HuntBuild: an anchored Seat under its Pivot, the ropes and plank welded to it) swings as a
-- pendulum the server works out: its angle and speed, the rider's pumping (HuntSwing.client says when they hold forward
-- or back), slowing when nobody pumps, pumping stops past HuntConfig.SWING.capDeg and it can't pass 75 degrees. The
-- server publishes the state ten times a second (attributes Th, W, T, Pump on the Swing model) and every client moves
-- the seat itself from it each frame: a rider welded to the seat goes with it on every screen. (Studio v1706: a
-- HingeConstraint with the rider owning its physics never simulated there; this needs no physics at all.)
--   JankfireRemotes.HuntSwing (RemoteEvent): client -> server pump on / off (only the swing's own rider)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
local S = HC.SWING or {}
local Remotes = ReplicatedStorage:WaitForChild("JankfireRemotes")
local remote = Remotes:FindFirstChild("HuntSwing") :: RemoteEvent?
if not remote then
	local r = Instance.new("RemoteEvent"); r.Name = "HuntSwing"; r.Parent = Remotes
	remote = r
end
local R = remote :: RemoteEvent

type Sw = { m: Model, seat: Seat, th: number, w: number, pump: boolean, rider: Player?, pub: number }
local swings: { Sw } = {}
local K, PUMP = S.k or 5.8, S.pump or 1.7
local CAP, STOP, WMAX = math.rad(S.capDeg or 60), math.rad(75), S.wMax or 3.0
local DRIDE, DFREE = S.dampRide or 0.12, S.dampFree or 0.55

local function setup(m: Model)
	local seat = m:FindFirstChild("SwingSeat")
	if not (seat and seat:IsA("Seat")) then return end
	for _, s in swings do if s.m == m then return end end
	local sw: Sw = { m = m, seat = seat, th = 0, w = 0, pump = false, rider = nil, pub = 0 }
	table.insert(swings, sw)
	seat:GetPropertyChangedSignal("Occupant"):Connect(function()
		local hum = seat.Occupant
		sw.rider = if hum then Players:GetPlayerFromCharacter(hum.Parent) else nil
		sw.pump = false
	end)
end

task.spawn(function()
	local map = workspace:WaitForChild("Map")
	local house = map:WaitForChild(HC.HOUSE, 60)
	if not house then return end
	for _, d in house:GetDescendants() do if d:IsA("Model") and d.Name == "Swing" then setup(d) end end
	house.DescendantAdded:Connect(function(d) if d:IsA("Model") and d.Name == "Swing" then task.defer(setup, d) end end)
end)

R.OnServerEvent:Connect(function(p: Player, on: any)
	for _, sw in swings do
		if sw.rider == p then sw.pump = on == true end
	end
end)

RunService.Heartbeat:Connect(function(dt: number)
	local now = workspace:GetServerTimeNow()
	for _, sw in swings do
		if not sw.m.Parent then continue end
		local a = -K * math.sin(sw.th) - (if sw.rider then DRIDE else DFREE) * sw.w
		if sw.pump and sw.rider and math.abs(sw.th) < CAP then
			a += (if math.abs(sw.w) > 0.05 then math.sign(sw.w) else 1) * PUMP
		end
		sw.w = math.clamp(sw.w + a * dt, -WMAX, WMAX)
		sw.th += sw.w * dt
		if sw.th > STOP then sw.th = STOP; sw.w = math.min(sw.w, 0) elseif sw.th < -STOP then sw.th = -STOP; sw.w = math.max(sw.w, 0) end
		if not sw.rider and math.abs(sw.th) < 0.002 and math.abs(sw.w) < 0.01 then sw.th = 0; sw.w = 0 end
		if now - sw.pub > 0.1 then
			sw.pub = now
			sw.m:SetAttribute("Th", sw.th); sw.m:SetAttribute("W", sw.w); sw.m:SetAttribute("T", now)
			sw.m:SetAttribute("Pump", if sw.pump then true else nil)
		end
	end
end)
