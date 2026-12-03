--!strict
-- HOUSE HUNT's hiding spots, this screen's part (3 Dec 2026; server/HuntHide does the rest). While you're in one (your
-- attribute HuntHide: the look-out frame at the piece's front):
--   * the camera looks out from the piece's front; the mouse (or the right stick, or a drag) turns it a little
--     (HuntConfig.HIDE.lookYaw / lookPitch degrees)
--   * the piece's own doors are see-through on this screen only (a crack to look through)
--   * jump, or HIDE's key again (R / pad Y), gets you out; no prompts show meanwhile (the piece's own OPEN would give
--     you away)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UIS = game:GetService("UserInputService")
local PPS = game:GetService("ProximityPromptService")

local me = Players.LocalPlayer
local Remote = ReplicatedStorage:WaitForChild("JankfireRemotes"):WaitForChild("Hunt") :: RemoteEvent
local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
local HIDE = HC.HIDE or {}
local YAW, PITCH = math.rad(HIDE.lookYaw or 70), math.rad(HIDE.lookPitch or 35)

local lastAsk = 0
local function out()
	if os.clock() - lastAsk < 0.4 then return end
	lastAsk = os.clock()
	Remote:FireServer("hideexit")
end

local yaw, pitch = 0, 0
local stick = Vector2.zero
local faded: { BasePart } = {}
local hint: ScreenGui? = nil
local savedMouse: Enum.MouseBehavior? = nil
local BIND = "JankHuntHideLook"

-- my spot (the Hides part I'm in) and its doors
local function mySpot(): BasePart?
	local map = workspace:FindFirstChild("Map")
	for _, d in (if map then map:GetDescendants() else {}) do
		if d:IsA("BasePart") and d.Name == "Hide" and d:GetAttribute("Occupant") == me.UserId then return d end
	end
	return nil
end

local function showHint(on: boolean)
	if hint then hint:Destroy(); hint = nil end
	if not on then return end
	local sg = Instance.new("ScreenGui")
	sg.Name = "HuntHideHint"; sg.ResetOnSpawn = false; sg.IgnoreGuiInset = true; sg.DisplayOrder = 6
	local touch = UIS.TouchEnabled and not UIS.KeyboardEnabled
	local pad = UIS.GamepadEnabled and not UIS.KeyboardEnabled
	local t = Instance.new("TextLabel")
	t.AnchorPoint = Vector2.new(0.5, 1); t.Position = UDim2.new(0.5, 0, 1, -150); t.Size = UDim2.fromOffset(0, 30)
	t.AutomaticSize = Enum.AutomaticSize.X; t.BackgroundColor3 = Color3.fromRGB(20, 20, 24); t.BackgroundTransparency = 0.35
	t.Font = Enum.Font.GothamBold; t.TextSize = 14; t.TextColor3 = Color3.fromRGB(236, 236, 240)
	t.Text = (if touch then "JUMP" elseif pad then "A" else "SPACE") .. "   LEAVE"
	local p = Instance.new("UIPadding"); p.PaddingLeft = UDim.new(0, 14); p.PaddingRight = UDim.new(0, 14); p.Parent = t
	local c = Instance.new("UICorner"); c.CornerRadius = UDim.new(0, 8); c.Parent = t
	t.Parent = sg
	sg.Parent = me:WaitForChild("PlayerGui")
	hint = sg
end

local function stop()
	pcall(function() RunService:UnbindFromRenderStep(BIND) end)
	for _, b in faded do if b.Parent then b.LocalTransparencyModifier = 0 end end
	table.clear(faded)
	showHint(false)
	PPS.Enabled = true
	if savedMouse then UIS.MouseBehavior = savedMouse; savedMouse = nil end
end

local function start(eye: CFrame)
	stop()
	yaw, pitch = 0, 0
	-- the piece's doors, see-through here (a moment later: the server marks the spot as it seats you)
	task.delay(0.1, function()
		local s = mySpot()
		if not s or me:GetAttribute("HuntHide") == nil then return end
		for _, v in s:GetChildren() do
			if v:IsA("ObjectValue") and v.Name == "Door" and v.Value then
				for _, b in v.Value:GetDescendants() do
					if b:IsA("BasePart") then b.LocalTransparencyModifier = 0.75; table.insert(faded, b) end
				end
			end
		end
	end)
	showHint(true)
	PPS.Enabled = false
	savedMouse = UIS.MouseBehavior
	RunService:BindToRenderStep(BIND, Enum.RenderPriority.Last.Value + 1, function(dt: number)
		local cf = me:GetAttribute("HuntHide")
		if typeof(cf) ~= "CFrame" then return end
		if not UIS.TouchEnabled or UIS.KeyboardEnabled then UIS.MouseBehavior = Enum.MouseBehavior.LockCenter end
		local m = UIS:GetMouseDelta()
		yaw = math.clamp(yaw - m.X * 0.004 - stick.X * dt * 2.2, -YAW, YAW)
		pitch = math.clamp(pitch - m.Y * 0.004 + stick.Y * dt * 1.6, -PITCH, PITCH)
		local cam = workspace.CurrentCamera
		if cam then cam.CFrame = cf * CFrame.Angles(0, yaw, 0) * CFrame.Angles(pitch, 0, 0) end
	end)
	_ = eye
end

me:GetAttributeChangedSignal("HuntHide"):Connect(function()
	local cf = me:GetAttribute("HuntHide")
	if typeof(cf) == "CFrame" then start(cf) else stop() end
end)
me.CharacterAdded:Connect(function() if me:GetAttribute("HuntHide") == nil then stop() end end)

UIS.JumpRequest:Connect(function()
	if me:GetAttribute("HuntHide") ~= nil then out() end
end)
UIS.InputBegan:Connect(function(io: InputObject, gp: boolean)
	if me:GetAttribute("HuntHide") == nil then return end
	if io.KeyCode == Enum.KeyCode.R or io.KeyCode == Enum.KeyCode.ButtonY then
		if not gp then out() end
	end
end)
UIS.InputChanged:Connect(function(io: InputObject)
	if io.KeyCode == Enum.KeyCode.Thumbstick2 then
		local v = Vector2.new(io.Position.X, io.Position.Y)
		stick = if v.Magnitude > 0.15 then v else Vector2.zero
	elseif io.UserInputType == Enum.UserInputType.Touch and me:GetAttribute("HuntHide") ~= nil then
		-- (a drag on a phone turns the look too)
		yaw = math.clamp(yaw - io.Delta.X * 0.006, -YAW, YAW)
		pitch = math.clamp(pitch - io.Delta.Y * 0.006, -PITCH, PITCH)
	end
end)
