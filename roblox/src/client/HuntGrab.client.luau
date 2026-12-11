--!strict
-- HOUSE HUNT's stealth grab on your screen (10 Dec 2026; server/HuntGrab has the rules, HuntConfig.GRAB the numbers):
--   * a survivor in the hunt: Z (a pad's Y; the phone's GRAB button) grabs whoever's right in front of you with their
--     back to you; the same key lets go. Its cooldown shows on the button (and as GRAB 32 s by the key on a PC)
--   * held: you can't move or shoot; SPACE (a pad's A; the phone's big BREAK FREE) again and again breaks you out, the bar
--     showing how close. Your body goes limp in their hands (Body.limp: Move lets go) and the held pose plays
--   * holding: the grab pose plays on your body; you walk slower (HuntWounds.client). The held body (the server's,
--     its root anchored in front of you) is drawn right with you here every frame, so it never trails your walk
-- Both poses are your own clips on your own body, so every screen sees them (a stand-in's held pose is the server's)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UIS = game:GetService("UserInputService")

local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
local Body = require(script.Parent:WaitForChild("Body")) :: any
local Keys = require(script.Parent:WaitForChild("Keys")) :: any
local Remote = ReplicatedStorage:WaitForChild("JankfireRemotes"):WaitForChild("Hunt") :: RemoteEvent

local me = Players.LocalPlayer
local G = HC.GRAB or {}
local GRAB_KEYS = { [Enum.KeyCode.Z] = true, [Enum.KeyCode.ButtonY] = true }
local MASH_KEYS = { [Enum.KeyCode.Space] = true, [Enum.KeyCode.ButtonA] = true }

local function serverNow(): number return workspace:GetServerTimeNow() end
local function survivorInHunt(): boolean
	return me:GetAttribute("Hunt") == "round" and me:GetAttribute("HuntRole") == "hider"
		and ReplicatedStorage:GetAttribute("HuntRoundPhase") == "hunt"
end
local function menuUp(): boolean
	local lo = me:GetAttribute("LoadoutOpen")
	return (lo ~= nil and lo ~= false) or me:GetAttribute("MiniGame") ~= nil
end
local function held(): boolean return me:GetAttribute("HuntHeld") ~= nil end
local function look(): Vector3
	local cam = workspace.CurrentCamera
	return if cam then cam.CFrame.LookVector else Vector3.zAxis
end

-- ------------------------------------------------------------------ the presses
local lastMash = 0
local function mash()
	if not held() then return end
	local t = os.clock()
	if t - lastMash < (G.mashGap or 0.07) then return end
	lastMash = t
	Remote:FireServer("mash")
end
local function tryGrab()
	-- (in a hiding spot pad Y / R is HuntHide's way out: never a grab too)
	if held() or menuUp() or me:GetAttribute("HuntHide") ~= nil then return end
	if me:GetAttribute("HuntHolding") == nil and not survivorInHunt() then return end
	Remote:FireServer("grab", look())
end
Keys.began(function(io: any, gp: boolean)
	if gp or UIS:GetFocusedTextBox() then return end
	local kc = io.KeyCode
	if held() then
		if MASH_KEYS[kc] then mash() end
		return
	end
	if GRAB_KEYS[kc] and me:GetAttribute("Hunt") ~= nil then tryGrab() end
end)
UIS.JumpRequest:Connect(function() if held() then mash() end end) -- (a phone's jump while held: a press too)

-- ------------------------------------------------------------------ the poses
local track: AnimationTrack? = nil
local function stopPose()
	local t = track
	track = nil
	if t and t.IsPlaying then t:Stop(0.2) end
end
local function playPose(which: string)
	stopPose()
	local ch = me.Character
	local hum = ch and ch:FindFirstChildOfClass("Humanoid")
	if not hum then return end
	local set = G.anims and G.anims[which]
	local id = set and (if hum.RigType == Enum.HumanoidRigType.R6 then set.R6 else set.R15)
	if type(id) ~= "number" then return end
	local animator = hum:FindFirstChildOfClass("Animator") or Instance.new("Animator", hum)
	local a = Instance.new("Animation")
	a.AnimationId = "rbxassetid://" .. tostring(id)
	local ok, t = pcall(function() return (animator :: Animator):LoadAnimation(a) end)
	if not ok or not t then return end
	local tr = t :: AnimationTrack
	tr.Priority = Enum.AnimationPriority.Action3
	tr.Looped = true
	tr:Play(0.15)
	track = tr
end
local function onHeld()
	local ch = me.Character
	local hum = ch and ch:FindFirstChildOfClass("Humanoid")
	if held() then
		Body.limp = true -- (Move lets go: the grabber's screen drives the pair)
		if hum then hum.PlatformStand = true end
		playPose("held")
	else
		Body.limp = false
		if hum then hum.PlatformStand = false end
		stopPose()
	end
end
local function onHolding()
	if me:GetAttribute("HuntHolding") ~= nil then playPose("grabber") elseif not held() then stopPose() end
end
-- (the one you hold, in front of you on your own screen at once: the server's copy comes a ping behind)
local follow: BasePart? = nil
Remote.OnClientEvent:Connect(function(op: string, a: any, b: any, c: any)
	if op ~= "grab" or a ~= me then return end
	follow = if c == true and typeof(b) == "Instance" then b:FindFirstChild("HumanoidRootPart") :: BasePart? else nil
end)
RunService:BindToRenderStep("JankGrabFollow", Enum.RenderPriority.Camera.Value - 1, function()
	local f = follow
	if not f then return end
	local ch = me.Character
	local r = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
	if me:GetAttribute("HuntHolding") == nil or not f.Parent or not r then follow = nil; return end
	if f.Anchored then f.CFrame = r.CFrame * CFrame.new(0, 0, -(G.offset or 2.2)) end
end)
me:GetAttributeChangedSignal("HuntHeld"):Connect(onHeld)
me:GetAttributeChangedSignal("HuntHolding"):Connect(onHolding)
me.CharacterAdded:Connect(function() track = nil end)

-- ------------------------------------------------------------------ on screen
local gui = Instance.new("ScreenGui")
gui.Name = "HuntGrab"; gui.ResetOnSpawn = false; gui.IgnoreGuiInset = true; gui.DisplayOrder = 31
local INK, PAPER = Color3.fromRGB(29, 31, 35), Color3.fromRGB(229, 226, 219)
local function plate(parent: Instance, size: UDim2, pos: UDim2, anchor: Vector2): Frame
	local f = Instance.new("Frame")
	f.Size = size; f.Position = pos; f.AnchorPoint = anchor
	f.BackgroundColor3 = INK; f.BackgroundTransparency = 0.2; f.BorderSizePixel = 0
	Instance.new("UICorner", f).CornerRadius = UDim.new(0, 3)
	f.Parent = parent
	return f
end
local function label(parent: Instance, text: string, size: number, x: number): TextLabel
	local l = Instance.new("TextLabel")
	l.BackgroundTransparency = 1; l.Position = UDim2.fromOffset(x, 0); l.Size = UDim2.new(1, -x - 6, 1, 0)
	l.Font = Enum.Font.GothamBlack; l.TextSize = size; l.TextColor3 = PAPER; l.Text = text
	l.TextXAlignment = Enum.TextXAlignment.Left
	l.Parent = parent
	return l
end
-- the held panel: BREAK FREE, the key, the bar (bottom middle, over the move bar)
local freeBox = plate(gui, UDim2.fromOffset(260, 46), UDim2.new(0.5, 0, 1, -200), Vector2.new(0.5, 1))
local freeKey = Instance.new("TextLabel")
freeKey.BackgroundColor3 = PAPER; freeKey.BorderSizePixel = 0; freeKey.Position = UDim2.fromOffset(8, 8)
freeKey.Size = UDim2.fromOffset(64, 22); freeKey.Font = Enum.Font.GothamBold; freeKey.TextSize = 12; freeKey.TextColor3 = INK
freeKey.Text = "SPACE"; freeKey.Parent = freeBox
Instance.new("UICorner", freeKey).CornerRadius = UDim.new(0, 3)
local freeTxt = label(freeBox, "BREAK FREE", 16, 82)
freeTxt.Size = UDim2.new(1, -88, 0, 38)
local barBack = Instance.new("Frame")
barBack.BackgroundColor3 = Color3.fromRGB(60, 62, 68); barBack.BorderSizePixel = 0
barBack.Position = UDim2.new(0, 8, 1, -9); barBack.Size = UDim2.new(1, -16, 0, 4); barBack.Parent = freeBox
local bar = Instance.new("Frame")
bar.BackgroundColor3 = PAPER; bar.BorderSizePixel = 0; bar.Size = UDim2.fromScale(0, 1); bar.Parent = barBack
-- the holding hint (a PC's key; a pad's Y): DROP
local holdBox = plate(gui, UDim2.fromOffset(150, 30), UDim2.new(0.5, 0, 1, -200), Vector2.new(0.5, 1))
local holdKey = Instance.new("TextLabel")
holdKey.BackgroundColor3 = PAPER; holdKey.BorderSizePixel = 0; holdKey.Position = UDim2.fromOffset(6, 5)
holdKey.Size = UDim2.fromOffset(26, 20); holdKey.Font = Enum.Font.GothamBold; holdKey.TextSize = 12; holdKey.TextColor3 = INK
holdKey.Text = "Z"; holdKey.Parent = holdBox
Instance.new("UICorner", holdKey).CornerRadius = UDim.new(0, 3)
label(holdBox, "LET GO", 14, 40)
-- the phone's buttons: GRAB (over the moves) and the big BREAK FREE
local touch = UIS.TouchEnabled and not UIS.KeyboardEnabled
local grabBtn = Instance.new("TextButton")
grabBtn.Name = "Grab"; grabBtn.AnchorPoint = Vector2.new(1, 1); grabBtn.Position = UDim2.new(1, -250, 1, -296)
grabBtn.Size = UDim2.fromOffset(58, 58); grabBtn.BackgroundColor3 = INK; grabBtn.BackgroundTransparency = 0.25
grabBtn.Font = Enum.Font.GothamBlack; grabBtn.TextSize = 13; grabBtn.TextColor3 = PAPER; grabBtn.Text = "GRAB"
grabBtn.AutoButtonColor = true; grabBtn.Parent = gui
Instance.new("UICorner", grabBtn).CornerRadius = UDim.new(1, 0)
local cool = Instance.new("Frame")
cool.AnchorPoint = Vector2.new(0, 1); cool.Position = UDim2.fromScale(0, 1); cool.Size = UDim2.fromScale(1, 0)
cool.BackgroundColor3 = Color3.new(0, 0, 0); cool.BackgroundTransparency = 0.45; cool.BorderSizePixel = 0; cool.Active = false
cool.Parent = grabBtn
Instance.new("UICorner", cool).CornerRadius = UDim.new(1, 0)
grabBtn.Activated:Connect(tryGrab)
local freeBtn = Instance.new("TextButton")
freeBtn.Name = "BreakFree"; freeBtn.AnchorPoint = Vector2.new(1, 1); freeBtn.Position = UDim2.new(1, -60, 1, -60)
freeBtn.Size = UDim2.fromOffset(120, 120); freeBtn.BackgroundColor3 = PAPER; freeBtn.BackgroundTransparency = 0.1
freeBtn.Font = Enum.Font.GothamBlack; freeBtn.TextSize = 16; freeBtn.TextColor3 = INK; freeBtn.Text = "BREAK\nFREE"
freeBtn.Parent = gui
Instance.new("UICorner", freeBtn).CornerRadius = UDim.new(1, 0)
freeBtn.MouseButton1Down:Connect(mash)
-- the PC's cooldown line by the key
local cdBox = plate(gui, UDim2.fromOffset(118, 26), UDim2.new(0.5, 0, 1, -200), Vector2.new(0.5, 1))
local cdTxt = label(cdBox, "", 12, 8)
gui.Parent = me:WaitForChild("PlayerGui")

RunService.RenderStepped:Connect(function()
	local isHeld = held()
	local holding = me:GetAttribute("HuntHolding") ~= nil
	local can = survivorInHunt() and not menuUp()
	freeBox.Visible = isHeld
	freeBtn.Visible = isHeld and touch
	holdBox.Visible = holding and not touch
	grabBtn.Visible = touch and (can or holding) and not isHeld
	grabBtn.Text = if holding then "LET\nGO" else "GRAB"
	if isHeld then
		local k = math.clamp(tonumber(me:GetAttribute("HuntMash")) or 0, 0, 1)
		bar.Size = UDim2.fromScale(k, 1)
		freeKey.Text = if UIS.GamepadEnabled and not UIS.KeyboardEnabled then "A" elseif touch then "TAP" else "SPACE"
	end
	local cd = tonumber(me:GetAttribute("HuntGrabCd")) or 0
	local left = cd - serverNow()
	cool.Size = UDim2.fromScale(1, if left > 0 then math.clamp(left / (G.cd or 45), 0, 1) else 0)
	cdBox.Visible = can and not holding and not isHeld and not touch and left > 0.5
	if cdBox.Visible then cdTxt.Text = ("GRAB  %d s"):format(math.ceil(left)) end
	-- (never left limp by a grab that ended while the attribute change was missed)
	if not isHeld and Body.limp and me:GetAttribute("HuntRag") == nil then Body.limp = false end
end)
