--!strict
-- THE HOUSE's basketball (29 Nov, the owner: "there's a basketball can it be textured and picked up? for a mini game").
-- The ball by the garage's hoop (HuntBuild: the vehicles session's textured hx_bball on a physics sphere, marked
-- Basketball; the hoop's backboard and a ring of rim parts it can hit, and RimZone at the rim's centre):
--   PICK UP (its prompt) holds it in front of you; FIRE (a click, a tap on FIRE, a pad's RT) shoots it: the camera's
--   aim raised for an arc, harder the longer you held (HuntBall.client sends the aim and the hold). E drops it.
--   A basket counts when the ball comes down through the rim: a sound, a puff of the net, and the shooter's streak goes
--   up (their attribute HuntHoops; HuntBall.client shows it to them by the hoop). A shot that doesn't score within 4 s
--   ends the streak.
--   Anyone can grab a loose ball, never one in the air (server-checked). It goes home after HuntConfig.BALL.idle
--   seconds lying still away from home, or the moment it leaves the lot. The lobby only (Hunt == "lobby").
--   JankfireRemotes.HuntBall (RemoteEvent): "shoot" (aim, power 0..1) | "drop"
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
local B = HC.BALL or {}
local Remotes = ReplicatedStorage:WaitForChild("JankfireRemotes")
local remote = Remotes:FindFirstChild("HuntBall") :: RemoteEvent?
if not remote then
	local r = Instance.new("RemoteEvent"); r.Name = "HuntBall"; r.Parent = Remotes
	remote = r
end
local R = remote :: RemoteEvent

local ball: BasePart? = nil
local zone: BasePart? = nil
local home = Vector3.zero
local holder: Player? = nil
local weld: WeldConstraint? = nil
local pick: ProximityPrompt? = nil
local shotBy: Player? = nil
local shotT, scored = 0, false
local lastMove, lastPos, lastBounce = os.clock(), Vector3.zero, 0
local prevY: number? = nil

local function sfx(id: number?, at: BasePart, vol: number)
	if not id then return end
	local s = Instance.new("Sound")
	s.SoundId = "rbxassetid://" .. id; s.Volume = vol
	s.RollOffMode = Enum.RollOffMode.InverseTapered; s.RollOffMinDistance = 8; s.RollOffMaxDistance = 80
	s.Parent = at
	s:Play()
	task.delay(4, function() s:Destroy() end)
end
local function rootOf(p: Player): BasePart?
	local ch = p.Character
	local hum = ch and ch:FindFirstChildOfClass("Humanoid")
	if not hum or hum.Health <= 0 then return nil end
	return ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
end
local function release()
	if weld then weld:Destroy(); weld = nil end
	local b = ball
	if b then b:SetAttribute("Held", nil); b.Massless = false; b.CanCollide = true end
	if holder then holder:SetAttribute("HuntBallHeld", nil) end
	holder = nil
	if pick then pick.Enabled = true end
end
local function goHome()
	release()
	local b = ball
	if not b then return end
	b.AssemblyLinearVelocity = Vector3.zero; b.AssemblyAngularVelocity = Vector3.zero
	b.CFrame = CFrame.new(home)
	pcall(function() b:SetNetworkOwner(nil) end)
	shotBy = nil
	lastMove = os.clock()
end
local function pickUp(p: Player)
	local b = ball
	if not b or holder then return end
	if p:GetAttribute("Hunt") ~= "lobby" then return end
	if os.clock() - shotT < 0.7 or b.AssemblyLinearVelocity.Magnitude > 16 then return end -- (never in the air)
	local root = rootOf(p)
	if not root or (root.Position - b.Position).Magnitude > 10 then return end
	b.CanCollide = false; b.Massless = true
	b.AssemblyLinearVelocity = Vector3.zero; b.AssemblyAngularVelocity = Vector3.zero
	b.CFrame = root.CFrame * CFrame.new(0, 0.5, -1.7)
	local w = Instance.new("WeldConstraint"); w.Part0 = root; w.Part1 = b; w.Parent = b
	weld = w
	holder = p
	p:SetAttribute("HuntBallHeld", true)
	b:SetAttribute("Held", true)
	if pick then pick.Enabled = false end
end

R.OnServerEvent:Connect(function(p: Player, op: any, aim: any, power: any)
	if holder ~= p then return end
	local b = ball
	if not b then return end
	if op == "drop" then
		local root = rootOf(p)
		release()
		if root then b.CFrame = CFrame.new(root.Position + root.CFrame.LookVector * 2 + Vector3.new(0, 0.5, 0)) end
		return
	end
	if op ~= "shoot" or typeof(aim) ~= "Vector3" or aim.Magnitude < 0.5 then return end
	local root = rootOf(p)
	if not root then release(); return end
	local d = aim.Unit
	local k = math.clamp(tonumber(power) or 0.5, 0, 1)
	local flat = Vector3.new(d.X, 0, d.Z)
	flat = if flat.Magnitude > 1e-3 then flat.Unit else root.CFrame.LookVector
	-- the arc: the aim raised a little, its speed from the hold
	local pitch = math.clamp(math.asin(math.clamp(d.Y, -1, 1)) + math.rad(B.arcDeg or 14), math.rad(-10), math.rad(72))
	local dir = flat * math.cos(pitch) + Vector3.yAxis * math.sin(pitch)
	local speed = (B.speedMin or 28) + ((B.speedMax or 62) - (B.speedMin or 28)) * k
	release()
	b.CFrame = CFrame.new(root.Position + Vector3.new(0, 1.8, 0) + flat * 1.8)
	pcall(function() b:SetNetworkOwner(nil) end)
	b.AssemblyLinearVelocity = dir * speed
	b.AssemblyAngularVelocity = flat:Cross(Vector3.yAxis) * 5 -- (a backspin)
	shotBy = p; shotT = os.clock(); scored = false
	prevY = b.Position.Y
end)

local function setup(b: BasePart)
	ball = b
	home = (b:GetAttribute("Home") :: Vector3?) or b.Position
	b.Anchored = false
	pcall(function() b:SetNetworkOwner(nil) end)
	local hoop = b.Parent and b.Parent:FindFirstChild("Hoop")
	zone = hoop and hoop:FindFirstChild("RimZone") :: BasePart?
	local pr = Instance.new("ProximityPrompt")
	pr.ActionText = "PICK UP"; pr.ObjectText = ""; pr.HoldDuration = 0
	pr.KeyboardKeyCode = Enum.KeyCode.F; pr.GamepadKeyCode = Enum.KeyCode.ButtonX
	pr.MaxActivationDistance = 8; pr.RequiresLineOfSight = false
	pr.Exclusivity = Enum.ProximityPromptExclusivity.OnePerButton
	pr.Parent = b
	pr.Triggered:Connect(pickUp)
	pick = pr
	b.Touched:Connect(function(hit: BasePart)
		if holder or hit:IsDescendantOf(b) then return end
		local v = b.AssemblyLinearVelocity.Magnitude
		if v > 8 and os.clock() - lastBounce > 0.18 then
			lastBounce = os.clock()
			sfx(B.bounce, b, math.clamp(v / 40, 0.15, 0.7))
		end
	end)
end

task.spawn(function()
	local map = workspace:WaitForChild("Map")
	local house = map:WaitForChild(HC.HOUSE, 60)
	if not house then return end
	for _, d in house:GetDescendants() do
		if d:IsA("BasePart") and d:GetAttribute("Basketball") == true then setup(d); break end
	end
end)

Players.PlayerRemoving:Connect(function(p: Player)
	if holder == p then release() end
	if shotBy == p then shotBy = nil end
end)

RunService.Heartbeat:Connect(function()
	local b = ball
	if not b or not b.Parent then return end
	local now = os.clock()
	-- the holder gone, down or out of the lobby: dropped where they are
	if holder then
		if holder.Parent == nil or holder:GetAttribute("Hunt") ~= "lobby" or rootOf(holder) == nil then release() end
		prevY = nil
		lastMove = now
		return
	end
	local pos = b.Position
	-- a basket: down through the rim, inside it
	local z = zone
	if z and prevY and shotBy then
		local rimY = z.Position.Y
		local flat = Vector3.new(pos.X - z.Position.X, 0, pos.Z - z.Position.Z).Magnitude
		local rr = (tonumber(z:GetAttribute("R")) or 1.45) - 0.2
		if not scored and prevY > rimY and pos.Y <= rimY and b.AssemblyLinearVelocity.Y < 0 and flat < rr then
			scored = true
			local who = shotBy
			if who and now - shotT < 6 then
				local n = (tonumber(who:GetAttribute("HuntHoops")) or 0) + 1
				who:SetAttribute("HuntHoops", n)
			end
			sfx(B.swish, z, 0.7)
			local fx = Instance.new("ParticleEmitter")
			fx.Rate = 0; fx.Lifetime = NumberRange.new(0.25, 0.45); fx.Speed = NumberRange.new(3, 6)
			fx.SpreadAngle = Vector2.new(180, 30); fx.Size = NumberSequence.new(0.25, 0)
			fx.Color = ColorSequence.new(Color3.fromRGB(239, 234, 224)); fx.Transparency = NumberSequence.new(0.2, 1)
			fx.Parent = z
			fx:Emit(14)
			task.delay(1, function() fx:Destroy() end)
		end
	end
	prevY = pos.Y
	-- a shot that didn't score: the streak ends
	if shotBy and not scored and now - shotT > 4 then
		shotBy:SetAttribute("HuntHoops", nil)
		shotBy = nil
	elseif shotBy and scored and now - shotT > 4 then
		shotBy = nil
	end
	-- home: left the lot, or lying still away from home
	if (pos - home).Magnitude > (B.reach or 170) or pos.Y < home.Y - 30 then goHome(); return end
	if (pos - lastPos).Magnitude > 0.3 then lastMove = now; lastPos = pos end
	if now - lastMove > (B.idle or 20) and (pos - home).Magnitude > 3 then goHome() end
end)
