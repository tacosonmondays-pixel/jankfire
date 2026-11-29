--!strict
-- THE HOUSE's basketball, the player's side (29 Nov, the owner: "can it be textured and picked up? for a mini game").
-- Holding the ball (HuntBallHeld): FIRE (a click, a tap on FIRE, a pad's RT) held and let go shoots it along the camera's
-- aim, harder the longer the hold (a small bar under the crosshair while it builds, no text); E drops it. Your streak
-- of baskets (HuntHoops) shows as a number by the hoop, to you only.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local me = Players.LocalPlayer
local pg = me:WaitForChild("PlayerGui")
local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
local remote = ReplicatedStorage:WaitForChild("JankfireRemotes"):WaitForChild("HuntBall", 30) :: RemoteEvent?
local Keys = require(script.Parent:WaitForChild("Keys")) :: any
local Binds = require(script.Parent:WaitForChild("Binds")) :: any

local FULL = 0.9 -- (seconds of hold for a full-power shot)
local charging, t0 = false, 0

-- the hold's bar
local sg = Instance.new("ScreenGui")
sg.Name = "HuntBallShot"; sg.ResetOnSpawn = false; sg.IgnoreGuiInset = true; sg.DisplayOrder = 5; sg.Enabled = false
local back = Instance.new("Frame")
back.AnchorPoint = Vector2.new(0.5, 0); back.Position = UDim2.new(0.5, 0, 0.5, 26); back.Size = UDim2.fromOffset(84, 6)
back.BackgroundColor3 = Color3.fromRGB(20, 21, 26); back.BackgroundTransparency = 0.3; back.BorderSizePixel = 0; back.Parent = sg
local fill = Instance.new("Frame")
fill.Size = UDim2.fromScale(0, 1); fill.BackgroundColor3 = Color3.fromRGB(236, 238, 242); fill.BorderSizePixel = 0; fill.Parent = back
for _, f in { back, fill } do local c = Instance.new("UICorner"); c.CornerRadius = UDim.new(1, 0); c.Parent = f end
sg.Parent = pg

local function holding(): boolean return me:GetAttribute("HuntBallHeld") == true end

Keys.began(function(io: any, gp: boolean)
	if gp or not holding() or not remote then return end
	if Binds.is("fire", io) or io.KeyCode == Enum.KeyCode.ButtonR2 then
		charging, t0 = true, os.clock()
	elseif Binds.is("grapple", io) then
		remote:FireServer("drop")
	end
end)
Keys.ended(function(io: any)
	if not charging then return end
	if Binds.is("fire", io) or io.KeyCode == Enum.KeyCode.ButtonR2 then
		charging = false
		if holding() and remote then
			local k = math.clamp((os.clock() - t0) / FULL, 0, 1)
			remote:FireServer("shoot", workspace.CurrentCamera.CFrame.LookVector, k)
		end
	end
end)
me:GetAttributeChangedSignal("HuntBallHeld"):Connect(function() if not holding() then charging = false end end)

-- the streak by the hoop, to you only
local tag: BillboardGui? = nil
local num: TextLabel? = nil
local function streakTag()
	local n = tonumber(me:GetAttribute("HuntHoops")) or 0
	if n <= 0 then if tag then tag.Enabled = false end; return end
	if not tag then
		local map = workspace:FindFirstChild("Map")
		local house = map and map:FindFirstChild(HC.HOUSE)
		local z = house and house:FindFirstChild("RimZone", true)
		if not (z and z:IsA("BasePart")) then return end
		local bb = Instance.new("BillboardGui")
		bb.Name = "HuntHoops"; bb.Size = UDim2.fromOffset(90, 60); bb.StudsOffset = Vector3.new(0, 4.6, 0)
		bb.AlwaysOnTop = false; bb.LightInfluence = 0; bb.MaxDistance = 90; bb.Adornee = z
		local t = Instance.new("TextLabel")
		t.BackgroundTransparency = 1; t.Size = UDim2.fromScale(1, 1); t.Font = Enum.Font.GothamBlack; t.TextScaled = true
		t.TextColor3 = Color3.fromRGB(240, 241, 245); t.TextStrokeTransparency = 0.5; t.Parent = bb
		bb.Parent = pg
		tag = bb; num = t
	end
	if tag and num then num.Text = tostring(n); tag.Enabled = true end
end
me:GetAttributeChangedSignal("HuntHoops"):Connect(streakTag)

RunService.RenderStepped:Connect(function()
	sg.Enabled = charging and holding()
	if charging then fill.Size = UDim2.fromScale(math.clamp((os.clock() - t0) / FULL, 0, 1), 1) end
end)
