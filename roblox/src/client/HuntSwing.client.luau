--!strict
-- THE HOUSE's swings, the player's side (29 Nov, the owner: "can you also swing from them?"; main: hold forward / back to
-- pump it up to about 60 degrees, let go to slow it to a stop, the rider and the seat together, others see it, jump to
-- hop off with no fling, a recorded chain creak that follows the swing's speed).
-- Every client moves each swing's anchored seat itself, each frame, from the server's pendulum (HuntSwing: the Swing
-- model's Th / W / T / Pump), integrating the same equation between its updates; the rider is welded to the seat, so
-- they go with it on every screen. Sitting on one, forward or back pumps it: W / S or the arrows, a pad's left stick, or
-- a finger held on a phone's screen (a seated body's move vector reads zero, so the keys themselves are read).
-- Hopping off clears your speed. Every swing creaks with its own speed.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UIS = game:GetService("UserInputService")

local me = Players.LocalPlayer
local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
local S = HC.SWING or {}
local K, PUMP = S.k or 5.8, S.pump or 1.7
local CAP, STOP, WMAX = math.rad(S.capDeg or 60), math.rad(75), S.wMax or 3.0
local DRIDE, DFREE = S.dampRide or 0.12, S.dampFree or 0.55
local remote = ReplicatedStorage:WaitForChild("JankfireRemotes"):WaitForChild("HuntSwing", 30) :: RemoteEvent?

type Sw = { m: Model, seat: Seat, pivot: BasePart, len: number, th: number, w: number, t: number, creak: Sound? }
local swings: { [Model]: Sw } = {}

local function find()
	local map = workspace:FindFirstChild("Map")
	local house = map and map:FindFirstChild(HC.HOUSE)
	if not house then return end
	for _, d in house:GetDescendants() do
		if d:IsA("Model") and d.Name == "Swing" and not swings[d] then
			local seat = d:FindFirstChild("SwingSeat")
			local pivot = d:FindFirstChild("Pivot")
			if seat and seat:IsA("Seat") and pivot and pivot:IsA("BasePart") then
				local len = (pivot.Position - seat.Position).Magnitude
				local sw: Sw = { m = d, seat = seat, pivot = pivot, len = len, th = 0, w = 0, t = 0, creak = nil }
				if S.creak then
					local s = Instance.new("Sound")
					s.Name = "Creak"; s.SoundId = "rbxassetid://" .. S.creak; s.Looped = true; s.Volume = 0
					s.RollOffMode = Enum.RollOffMode.InverseTapered; s.RollOffMinDistance = 8; s.RollOffMaxDistance = 50
					s.Parent = seat
					sw.creak = s
				end
				swings[d] = sw
				-- the server's word: snap to it, carried on to now
				d:GetAttributeChangedSignal("T"):Connect(function()
					local th, w, t = tonumber(d:GetAttribute("Th")), tonumber(d:GetAttribute("W")), tonumber(d:GetAttribute("T"))
					if th and w and t then sw.th, sw.w, sw.t = th, w, t end
				end)
			end
		end
	end
end

local function step(sw: Sw, dt: number, pumping: boolean, ridden: boolean)
	local a = -K * math.sin(sw.th) - (if ridden then DRIDE else DFREE) * sw.w
	if pumping and math.abs(sw.th) < CAP then a += (if math.abs(sw.w) > 0.05 then math.sign(sw.w) else 1) * PUMP end
	sw.w = math.clamp(sw.w + a * dt, -WMAX, WMAX)
	sw.th += sw.w * dt
	if sw.th > STOP then sw.th = STOP; sw.w = math.min(sw.w, 0) elseif sw.th < -STOP then sw.th = -STOP; sw.w = math.max(sw.w, 0) end
end

-- my pumping: the keys, a pad's left stick, a finger on the screen
local touchHeld = 0
UIS.TouchStarted:Connect(function(_, gp) if not gp then touchHeld += 1 end end)
UIS.TouchEnded:Connect(function() touchHeld = math.max(0, touchHeld - 1) end)
local function pumpingNow(): boolean
	if UIS:GetFocusedTextBox() then return false end
	if UIS:IsKeyDown(Enum.KeyCode.W) or UIS:IsKeyDown(Enum.KeyCode.S) or UIS:IsKeyDown(Enum.KeyCode.Up) or UIS:IsKeyDown(Enum.KeyCode.Down) then return true end
	for _, st in UIS:GetGamepadState(Enum.UserInputType.Gamepad1) do
		if st.KeyCode == Enum.KeyCode.Thumbstick1 and math.abs(st.Position.Y) > 0.35 then return true end
	end
	return touchHeld > 0
end
local sent = false

local lastFind = -math.huge
RunService.RenderStepped:Connect(function(dt: number)
	if os.clock() - lastFind > 5 then lastFind = os.clock(); find() end -- (the house's swings: a look every few seconds)
	local ch = me.Character
	local hum = ch and ch:FindFirstChildOfClass("Humanoid")
	local mine = hum and hum.SeatPart
	local now = workspace:GetServerTimeNow()
	for m, sw in swings do
		if not m.Parent then swings[m] = nil; continue end
		local ridden = sw.seat.Occupant ~= nil
		local pumping = m:GetAttribute("Pump") == true
		if mine == sw.seat then
			local p = pumpingNow()
			if p ~= sent and remote then remote:FireServer(p); sent = p end
			pumping = p
		end
		-- (carried on from the server's last word to now, then frame by frame)
		local lag = now - sw.t
		if lag > dt and lag < 0.5 then
			local n = math.min(30, math.ceil(lag / (1 / 60)))
			for _ = 1, n do step(sw, lag / n, pumping, ridden) end
			sw.t = now
		else
			step(sw, dt, pumping, ridden)
			sw.t = now
		end
		sw.seat.CFrame = sw.pivot.CFrame * CFrame.Angles(sw.th, 0, 0) * CFrame.new(0, -sw.len, 0)
		if sw.creak then
			local k = math.clamp(math.abs(sw.w) / 2.4, 0, 1)
			sw.creak.Volume = (S.creakVol or 0.3) * k
			sw.creak.PlaybackSpeed = 0.85 + 0.3 * k
			if k > 0.04 and not sw.creak.IsPlaying then sw.creak:Play() elseif k <= 0.02 and sw.creak.IsPlaying then sw.creak:Pause() end
		end
	end
	if not (mine and mine:GetAttribute("Swing") == true) and sent and remote then remote:FireServer(false); sent = false end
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
