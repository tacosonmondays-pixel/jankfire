--!strict
-- HOUSE HUNT's wounds on your screen (10 Dec 2026; server/HuntWounds has the rules):
--   * slower when hurt: the server's HuntWound attribute (1 - a share of your missing health) is your run speed's
--     multiplier (Body.wound: Move multiplies it in, the crouch and the crawl too); 1 outside a round
--   * "apply" from the server (a bandage or a medkit going on, HuntItems): the apply clip (HuntConfig WOUNDS.anims: mocap,
--     upper body) plays on your body, stretched to the item's time, so every screen sees it; in first person your own
--     arms show while it plays (HuntMoveFx, HuntMv = "bandage" / "medkit"). ("apply", nil) stops it: a hit spoilt it
--   * while you bleed (the attribute HuntBleeding): the word BLEEDING over your health, so you know to use the bandage
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
local Body = require(script.Parent:WaitForChild("Body")) :: any
local Remote = ReplicatedStorage:WaitForChild("JankfireRemotes"):WaitForChild("Hunt") :: RemoteEvent

local me = Players.LocalPlayer
local W = HC.WOUNDS or {}
local COL = (HC.SPLAT and HC.SPLAT.color) or Color3.fromRGB(252, 0, 224)

-- ------------------------------------------------------------------ slower when hurt
local function wound()
	local v = me:GetAttribute("HuntWound")
	local k = if me:GetAttribute("Hunt") ~= nil and type(v) == "number" then math.clamp(v, 0.3, 1) else 1
	-- (10 Dec: holding someone in a stealth grab, slower again: HuntGrab)
	if me:GetAttribute("HuntHolding") ~= nil then k *= (HC.GRAB and HC.GRAB.slow) or 0.6 end
	if Body.wound ~= k then Body.wound = k end
end
me:GetAttributeChangedSignal("HuntWound"):Connect(wound)
me:GetAttributeChangedSignal("HuntHolding"):Connect(wound)
me:GetAttributeChangedSignal("Hunt"):Connect(wound)
wound()

-- ------------------------------------------------------------------ the apply clip
local track: AnimationTrack? = nil
local stopAt = 0
local function stopApply(fade: number?)
	local t = track
	track = nil
	if t and t.IsPlaying then t:Stop(fade or 0.2) end
end
local function apply(kind: string?, secs: number)
	stopApply(0.15)
	if not kind then return end
	local ch = me.Character
	local hum = ch and ch:FindFirstChildOfClass("Humanoid")
	if not hum then return end
	local rig = if hum.RigType == Enum.HumanoidRigType.R6 then "R6" else "R15"
	local set = W.anims and W.anims[kind]
	local id = set and set[rig]
	if type(id) ~= "number" then return end
	local animator = hum:FindFirstChildOfClass("Animator") or Instance.new("Animator", hum)
	local a = Instance.new("Animation")
	a.AnimationId = "rbxassetid://" .. tostring(id)
	local ok, t = pcall(function() return (animator :: Animator):LoadAnimation(a) end)
	if not ok or not t then return end
	local tr = t :: AnimationTrack
	tr.Priority = Enum.AnimationPriority.Action2
	tr.Looped = false
	-- (10 Dec, the Studio films: the whole clip squeezed into the item's time twisted the body about at 3x, and its own
	-- pace showed only the lead-in; the set's from..to stretch is played, paced to fill the item's time)
	local from = tonumber(set.from) or 0
	local to = tonumber(set.to)
	local speed = if to and secs > 0 then math.clamp((to - from) / secs, 0.5, 2) else 1
	tr:Play(0.15, 1, speed)
	tr.TimePosition = from
	track = tr
	stopAt = os.clock() + secs
	if from > 0 then
		task.spawn(function() -- (a clip still loading ignores the jump: again once it has its length)
			local t0 = os.clock()
			while tr.Length <= 0 and os.clock() - t0 < 2 do task.wait() end
			if track == tr and tr.TimePosition < from then tr.TimePosition = from end
		end)
	end
end
-- (the clips fetched as a round starts, so an apply never waits on a download: the film's first one began 0.8 s late)
local fetched = false
me:GetAttributeChangedSignal("Hunt"):Connect(function()
	if fetched or me:GetAttribute("Hunt") ~= "round" then return end
	fetched = true
	local list: { Instance } = {}
	for _, set in (W.anims or {}) :: any do
		for _, rig in { "R15", "R6" } do
			local id = set[rig]
			if type(id) == "number" then
				local a = Instance.new("Animation"); a.AnimationId = "rbxassetid://" .. tostring(id); table.insert(list, a)
			end
		end
	end
	task.spawn(function() pcall(function() game:GetService("ContentProvider"):PreloadAsync(list) end) end)
end)
Remote.OnClientEvent:Connect(function(op: string, a: any, b: any)
	if op ~= "apply" then return end
	apply(if type(a) == "string" then a else nil, tonumber(b) or 1.6)
end)
RunService.Heartbeat:Connect(function()
	if track and os.clock() >= stopAt then stopApply(0.25) end
end)
me.CharacterAdded:Connect(function() track = nil end)

-- ------------------------------------------------------------------ your arms in first person while it goes on
-- (10 Dec, the Studio films: in first person the camera hides your body, layered clothing keeps the hands under it
-- hidden even when they're shown, and the clip holds them at eye height, filling the view. So while the clip plays in
-- first person, copies of your own hand and forearm meshes (and what the hand holds, HuntItems' HuntHeld) ride on the
-- animated limbs, and on your screen only your shoulders tip down FP_DROP rad so the hands sit low in the view.
-- Everyone else sees the clip as it is: a joint's Transform isn't sent anywhere)
local AvatarArms = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("AvatarArms")) :: any
local FP_DROP = 0.5
local FP_PARTS = { "RightHand", "RightLowerArm", "LeftHand", "LeftLowerArm", "Right Arm", "Left Arm" }
local copies: { [BasePart]: BasePart } = {}
local tilt = 0
local function firstPerson(ch: Model): boolean
	local cam = workspace.CurrentCamera
	local head = ch:FindFirstChild("Head") :: BasePart?
	return cam ~= nil and head ~= nil and (cam.CFrame.Position - head.Position).Magnitude < 1.6
end
local function clearCopies()
	for _, c in copies do c:Destroy() end
	table.clear(copies)
end
local function copyOf(src: BasePart, body: boolean): BasePart
	local c = copies[src]
	if c and c.Parent then return c end
	c = src:Clone()
	for _, d in (c :: BasePart):GetChildren() do
		if not (d:IsA("SurfaceAppearance") or d:IsA("SpecialMesh") or d:IsA("Decal") or d:IsA("Texture")) then d:Destroy() end
	end
	local p = c :: BasePart
	p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.CastShadow = false; p.Massless = true
	if body then p.Color = AvatarArms.skin(src.Color) end -- (the gun view's skin, eased for this close to the eye)
	p.Parent = workspace.CurrentCamera
	copies[src] = p
	return p
end
local function shoulders(ch: Model): { Motor6D }
	local out = {}
	for _, path in { { "RightUpperArm", "RightShoulder" }, { "LeftUpperArm", "LeftShoulder" }, { "Torso", "Right Shoulder" }, { "Torso", "Left Shoulder" } } do
		local part = ch:FindFirstChild(path[1])
		local j = part and part:FindFirstChild(path[2])
		if j and j:IsA("Motor6D") then table.insert(out, j) end
	end
	return out
end
RunService.PreSimulation:Connect(function(dt: number)
	local ch = me.Character
	local want = if track ~= nil and ch ~= nil and firstPerson(ch) then FP_DROP else 0
	tilt += (want - tilt) * math.min(1, dt * 10)
	if tilt < 1e-3 or not ch then return end
	-- (after the clip has set the joints: tipped about the shoulder in the torso's own axes, whatever the joint's)
	local rt = CFrame.Angles(-tilt, 0, 0)
	for _, j in shoulders(ch) do
		local r = j.C0.Rotation
		j.Transform = (r:Inverse() * rt * r) * j.Transform
	end
end)
RunService:BindToRenderStep("JankHuntWoundsArms", Enum.RenderPriority.Last.Value + 3, function()
	local ch = me.Character
	if not (track ~= nil and ch ~= nil and firstPerson(ch)) then
		if next(copies) then clearCopies() end
		return
	end
	local seen: { [BasePart]: boolean } = {}
	for _, n in FP_PARTS do
		local src = ch:FindFirstChild(n)
		if src and src:IsA("BasePart") then copyOf(src, true).CFrame = src.CFrame; seen[src] = true end
	end
	local held = ch:FindFirstChild("HuntHeld")
	if held then
		for _, d in held:GetDescendants() do
			if d:IsA("BasePart") and d.Transparency < 1 then copyOf(d, false).CFrame = d.CFrame; seen[d] = true end
		end
	end
	for src, c in copies do if not seen[src] then c:Destroy(); copies[src] = nil end end
end)

-- ------------------------------------------------------------------ BLEEDING over your health
local gui = Instance.new("ScreenGui")
gui.Name = "HuntBleeding"; gui.ResetOnSpawn = false; gui.IgnoreGuiInset = true; gui.DisplayOrder = 8; gui.Enabled = false
local plate = Instance.new("Frame")
plate.AnchorPoint = Vector2.new(0, 1); plate.Position = UDim2.new(0, 44, 1, -150); plate.Size = UDim2.fromOffset(132, 28)
plate.BackgroundColor3 = Color3.fromRGB(29, 31, 35); plate.BackgroundTransparency = 0.25; plate.BorderSizePixel = 0
plate.Parent = gui
Instance.new("UICorner", plate).CornerRadius = UDim.new(0, 3)
local dot = Instance.new("Frame")
dot.AnchorPoint = Vector2.new(0, 0.5); dot.Position = UDim2.new(0, 9, 0.5, 0); dot.Size = UDim2.fromOffset(10, 10)
dot.BackgroundColor3 = COL; dot.BorderSizePixel = 0; dot.Parent = plate
local word = Instance.new("TextLabel")
word.BackgroundTransparency = 1; word.Position = UDim2.fromOffset(26, 0); word.Size = UDim2.new(1, -30, 1, 0)
word.Font = Enum.Font.GothamBlack; word.TextSize = 15; word.TextXAlignment = Enum.TextXAlignment.Left
word.TextColor3 = Color3.fromRGB(229, 226, 219); word.Text = W.label or "BLEEDING"; word.Parent = plate
gui.Parent = me:WaitForChild("PlayerGui")
RunService.RenderStepped:Connect(function()
	local on = me:GetAttribute("HuntBleeding") == true and me:GetAttribute("Hunt") ~= nil
	if gui.Enabled ~= on then gui.Enabled = on end
	if on then dot.BackgroundTransparency = 0.5 - 0.5 * math.cos(os.clock() * 5) * 0.8 end -- (a slow pulse on the square)
end)
