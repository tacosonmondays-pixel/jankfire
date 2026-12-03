--!strict
-- HOUSE HUNT's hiding spots, this screen's part (3 Dec 2026; server/HuntHide does the rest). While you're in one (your
-- attribute HuntHide: the look-out frame at the piece's front):
--   * (3 Dec, main: "frame the view as a hiding spot") you peek out through the gap: the camera sits at the door's real
--     gap (its free edge for a door, the front of the lid for a chest), a small field of view, turning only a little
--     (HuntConfig.HIDE.lookYaw / lookPitch, about 35 degrees); the screen is the inside of the piece, dark, with the
--     gap open in it (a tall slit for a door, a low wide one for a lid), soft edges and a dim vignette, the light a
--     touch lower (a colour correction on this screen only)
--   * the piece's own doors are hidden on this screen only (the dark frame stands in for them)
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
local peek: ScreenGui? = nil
local cc: ColorCorrectionEffect? = nil
local savedFov: number? = nil
local eyeAt: CFrame? = nil -- (the look-out moved to the gap, on this screen)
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

-- the inside of the piece: dark panels round the gap, soft at its edges, a vignette over the rest
local INSIDE = Color3.fromRGB(14, 12, 11)
local function panel(parent: Instance, pos: UDim2, size: UDim2, fade: number?, rot: number?, alpha: number?): Frame
	local f = Instance.new("Frame")
	f.BorderSizePixel = 0; f.BackgroundColor3 = INSIDE; f.BackgroundTransparency = 0
	f.Position = pos; f.Size = size
	if fade then
		-- (a gradient: opaque on its outer side, clear on the gap's side)
		local g = Instance.new("UIGradient")
		g.Rotation = rot or 0
		g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, alpha or 0.02), NumberSequenceKeypoint.new(1, 1) })
		g.Parent = f
	end
	f.Parent = parent
	return f
end
local function showPeek(vertical: boolean)
	if peek then peek:Destroy(); peek = nil end
	local sg = Instance.new("ScreenGui")
	sg.Name = "HuntHidePeek"; sg.ResetOnSpawn = false; sg.IgnoreGuiInset = true; sg.DisplayOrder = 5
	local U = UDim2.fromScale
	if vertical then
		-- a tall slit a little off the middle (the door's edge one side, its frame the other)
		local a, b = 0.43, 0.57
		panel(sg, U(0, 0), U(a, 1))
		panel(sg, U(b, 0), U(1 - b, 1))
		panel(sg, U(a, 0), U(0.05, 1), true, 0)            -- (the soft edges, fading into the gap)
		panel(sg, U(b - 0.05, 0), U(0.05, 1), true, 180)
		panel(sg, U(a, 0), U(b - a, 0.22), true, 90, 0.15)   -- (the slit darkens toward its top and bottom)
		panel(sg, U(a, 0.78), U(b - a, 0.22), true, 270, 0.15)
	else
		-- a low wide crack under a lid
		local a, b = 0.42, 0.58
		panel(sg, U(0, 0), U(1, a))
		panel(sg, U(0, b), U(1, 1 - b))
		panel(sg, U(0, a), U(1, 0.05), true, 90)
		panel(sg, U(0, b - 0.05), U(1, 0.05), true, 270)
		panel(sg, U(0, a), U(0.25, b - a), true, 0, 0.15)
		panel(sg, U(0.75, a), U(0.25, b - a), true, 180, 0.15)
	end
	sg.Parent = me:WaitForChild("PlayerGui")
	peek = sg
end

local function stop()
	pcall(function() RunService:UnbindFromRenderStep(BIND) end)
	for _, b in faded do if b.Parent then b.LocalTransparencyModifier = 0 end end
	table.clear(faded)
	showHint(false)
	if peek then peek:Destroy(); peek = nil end
	if cc then cc:Destroy(); cc = nil end
	local cam = workspace.CurrentCamera
	if cam and savedFov then cam.FieldOfView = savedFov end
	savedFov = nil; eyeAt = nil
	PPS.Enabled = true
	if savedMouse then UIS.MouseBehavior = savedMouse; savedMouse = nil end
end

local function start(eye: CFrame)
	stop()
	yaw, pitch = 0, 0
	eyeAt = eye
	local cam = workspace.CurrentCamera
	if cam then savedFov = cam.FieldOfView; cam.FieldOfView = HIDE.fov or 48 end
	local fx = Instance.new("ColorCorrectionEffect")
	fx.Name = "HuntHidePeek"; fx.Brightness = -0.06; fx.Contrast = 0.08; fx.Saturation = -0.2
	fx.TintColor = Color3.fromRGB(236, 232, 226)
	fx.Parent = cam
	cc = fx
	showPeek(true)
	-- the piece and its doors (a moment later: the server marks the spot as it seats you): the doors hidden here, the
	-- gap's shape from them (a lid hinged along x: a low crack; a door: a tall slit at its free edge)
	task.delay(0.1, function()
		local s = mySpot()
		if not s or me:GetAttribute("HuntHide") == nil then return end
		local vertical, free: Vector3? = true, nil
		for _, v in s:GetChildren() do
			if v:IsA("ObjectValue") and v.Name == "Door" and v.Value then
				local m = v.Value :: Instance
				if m:GetAttribute("Axis") == "x" then vertical = false end
				local hinge = m:IsA("Model") and (m :: Model).PrimaryPart
				local leaf = m:FindFirstChild("Leaf") :: BasePart?
				if hinge and leaf and not free then free = hinge.Position + (leaf.Position - hinge.Position) * 2 end
				for _, b in m:GetDescendants() do
					if b:IsA("BasePart") then b.LocalTransparencyModifier = 1; table.insert(faded, b) end
				end
			end
		end
		local e = eyeAt
		if not e then return end
		if typeof(s:GetAttribute("Peek")) == "Vector3" then
			-- (the piece says where its gap is: the server already put the look-out there)
		elseif vertical and free then
			-- along the front to the door's free edge, half a stud in from it
			local half = s.Size.X / 2 - 0.5
			local off = math.clamp((free - e.Position):Dot(e.RightVector), -half, half)
			off -= math.sign(off) * 0.5
			eyeAt = e + e.RightVector * off
		elseif not vertical then
			-- just under the lid, at the front
			eyeAt = e + Vector3.new(0, (s.Position.Y + s.Size.Y / 2 - 0.3) - e.Position.Y, 0)
		end
		showPeek(vertical)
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
		local at = eyeAt or cf
		if cam then cam.CFrame = at * CFrame.Angles(0, yaw, 0) * CFrame.Angles(pitch, 0, 0) end
	end)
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
