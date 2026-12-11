--!strict
-- HOUSE HUNT's wounds on your screen (10 Dec 2026; server/HuntWounds has the rules):
--   * slower when hurt: the server's HuntWound attribute (1 - a share of your missing health) is your run speed's
--     multiplier (Body.wound: Move multiplies it in, the crouch and the crawl too); 1 outside a round
--   * "apply" from the server (a bandage or a medkit going on, HuntItems): the apply clip (HuntConfig WOUNDS.anims: mocap,
--     upper body) plays on your body, stretched to the item's time, so every screen sees it; in first person copies of
--     your own hands and the item show, small and low like an item viewmodel. ("apply", nil) stops it: a hit spoilt it
--   * "wrap" (anyone's bandage): a white band winds up their left forearm, a strip running from the roll (every screen)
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
-- (10 Dec, the Studio films: in first person the camera hides your body and layered clothing keeps the hands under it
-- hidden even when they're shown. So while the clip plays in first person, copies of your own hand and forearm meshes
-- (and what the hand holds, HuntItems' HuntHeld) follow the animated limbs, framed like an item-use viewmodel (main,
-- 10 Dec: "smaller and lower ... bottom third of the screen"): FP_SCALE of their size, the hands' middle held at FP_AT
-- (camera space, studs; eased, so the clip's moves still show), the roll FP_ROLL bigger again so it reads)
local AvatarArms = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("AvatarArms")) :: any
local FP_SCALE, FP_ROLL = 0.6, 1.3
local FP_AT = Vector3.new(0.12, -1.0, -2.1)
local FP_PARTS = { "RightHand", "RightLowerArm", "LeftHand", "LeftLowerArm", "Right Arm", "Left Arm" }
local copies: { [BasePart]: BasePart } = {}
local anchor: Vector3? = nil
local function firstPerson(ch: Model): boolean
	local cam = workspace.CurrentCamera
	local head = ch:FindFirstChild("Head") :: BasePart?
	return cam ~= nil and head ~= nil and (cam.CFrame.Position - head.Position).Magnitude < 1.6
end
local function clearCopies()
	for _, c in copies do c:Destroy() end
	table.clear(copies)
	anchor = nil
end
local function copyOf(src: BasePart, body: boolean): BasePart
	local c = copies[src]
	if c and c.Parent then return c end
	local p = src:Clone() :: BasePart
	local k = if body then FP_SCALE else FP_SCALE * FP_ROLL
	for _, d in p:GetChildren() do
		if d:IsA("SpecialMesh") then d.Scale *= k; d.Offset *= k
		elseif not (d:IsA("SurfaceAppearance") or d:IsA("Decal") or d:IsA("Texture")) then d:Destroy() end
	end
	p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.CastShadow = false; p.Massless = true
	p.Size = src.Size * k
	if body then p.Color = AvatarArms.skin(src.Color) end -- (the gun view's skin, eased for this close to the eye)
	p.Parent = workspace.CurrentCamera
	copies[src] = p
	return p
end
-- the first-person frame: the copies of `ch`'s limbs and its held item put in front of the camera
local function frameCopies(ch: Model, dt: number)
	local cf = (workspace.CurrentCamera :: Camera).CFrame
	local rh = (ch:FindFirstChild("RightHand") or ch:FindFirstChild("Right Arm")) :: BasePart?
	local lh = (ch:FindFirstChild("LeftHand") or ch:FindFirstChild("Left Arm")) :: BasePart?
	if not (rh and lh) then return end
	local mid = cf:PointToObjectSpace((rh.Position + lh.Position) / 2)
	local a = if anchor then anchor:Lerp(mid, math.min(1, dt * 3)) else mid
	anchor = a
	local seen: { [BasePart]: boolean } = {}
	local function place(src: BasePart, body: boolean)
		local cs = cf:ToObjectSpace(src.CFrame)
		copyOf(src, body).CFrame = cf * (CFrame.new(FP_AT + (cs.Position - a) * FP_SCALE) * cs.Rotation)
		seen[src] = true
	end
	for _, n in FP_PARTS do
		local src = ch:FindFirstChild(n)
		if src and src:IsA("BasePart") then place(src, true) end
	end
	local held = ch:FindFirstChild("HuntHeld")
	if held then
		for _, d in held:GetDescendants() do
			if d:IsA("BasePart") and d.Transparency < 1 then place(d, false) end
		end
	end
	for src, c in copies do if not seen[src] then c:Destroy(); copies[src] = nil end end
end

-- ------------------------------------------------------------------ the bandage going on, on every screen
-- (main, 10 Dec: "show a wrap strip winding"; the third person read too subtly on a layered avatar) ("wrap", who,
-- secs) from the server as anyone's bandage starts: a white band grows up their left forearm from the wrist over
-- secs, and a strip runs from the roll in their right hand to the band's end, which winds WRAP_TURNS times round the
-- arm. On the real arm for everyone else (and you in third person); on your copies in first person. Made on each
-- screen, nothing sent on. ("wrap", who, nil): a hit spoilt it
local STRIP = Color3.fromRGB(236, 234, 228)
-- (the band's thickness: WRAP_FAT x the forearm part's; a layered jacket's sleeve stands off the arm, so a little
-- fatter there (1.5 sits just over a puffy sleeve in the 10 Dec front film; 1.9 read as a cast))
local WRAP_TURNS, WRAP_FAT, WRAP_FAT_LAYERED = 3, 1.3, 1.5
type Wrap = { t0: number, secs: number, band: Part, strip: Part, layered: boolean }
local wraps: { [Player]: Wrap } = {}
local function endWrap(p: Player)
	local w = wraps[p]
	if not w then return end
	wraps[p] = nil
	w.band:Destroy(); w.strip:Destroy()
end
local function piece(name: string): Part
	local x = Instance.new("Part")
	x.Name = name; x.Anchored = true; x.CanCollide = false; x.CanQuery = false; x.CanTouch = false; x.CastShadow = false
	x.Material = Enum.Material.SmoothPlastic; x.Color = STRIP; x.Transparency = 1
	x.TopSurface = Enum.SurfaceType.Smooth; x.BottomSurface = Enum.SurfaceType.Smooth
	x.Size = Vector3.new(0.1, 0.1, 0.1)
	x.Parent = workspace.CurrentCamera
	return x
end
local function startWrap(p: Player, secs: number)
	endWrap(p)
	local band = piece("HuntWrapBand")
	band.Shape = Enum.PartType.Cylinder
	local c = p.Character
	wraps[p] = { t0 = os.clock(), secs = math.max(0.3, secs), band = band, strip = piece("HuntWrapStrip"),
		layered = c ~= nil and c:FindFirstChildWhichIsA("WrapLayer", true) ~= nil }
end
-- the band on `arm` (a forearm, or an R6 arm: its lower half), the strip from `roll`
local function placeWrap(w: Wrap, arm: BasePart?, roll: BasePart?, fatK: number)
	if not arm then w.band.Transparency = 1; w.strip.Transparency = 1; return end
	local r6 = arm.Name == "Left Arm"
	local s = arm.Size
	local wrist = arm.CFrame * Vector3.new(0, -s.Y / 2 + (if r6 then s.Y * 0.25 else 0), 0)
	local elbow = arm.CFrame * Vector3.new(0, if r6 then 0 else s.Y / 2, 0)
	local along = elbow - wrist
	local reach = along.Magnitude
	if reach < 1e-3 then return end
	local dir = along / reach
	local u = math.clamp((os.clock() - w.t0) / w.secs, 0, 1)
	local e = 1 - (1 - u) * (1 - u)
	local len = reach * (0.12 + 0.72 * e)
	local fat = math.max(s.X, s.Z) * fatK
	local side = if math.abs(dir.Y) < 0.9 then Vector3.yAxis else Vector3.xAxis
	local y = (side - dir * dir:Dot(side)).Unit
	local z = dir:Cross(y)
	w.band.Size = Vector3.new(len, fat, fat)
	w.band.CFrame = CFrame.fromMatrix(wrist + dir * (len / 2), dir, y)
	w.band.Transparency = 0
	-- the strip: from the roll to the band's leading edge, which goes round the arm as it's wound on
	local ang = u * WRAP_TURNS * 2 * math.pi
	local edge = wrist + dir * len + (y * math.cos(ang) + z * math.sin(ang)) * (fat / 2)
	local from = if roll then roll.Position else nil
	local d = if from then edge - from else nil
	-- (never a long ribbon across the screen while the hands are still coming together: two forearms' length at most)
	if from and d and d.Magnitude > 0.05 and d.Magnitude < reach * 2.2 and u < 1 then
		w.strip.Size = Vector3.new(fat * 0.55, 0.03, d.Magnitude)
		w.strip.CFrame = CFrame.lookAt(from + d / 2, edge)
		w.strip.Transparency = 0
	else
		w.strip.Transparency = 1
	end
end
-- the held item's biggest piece: the roll
local function rollOf(held: Instance?, copied: boolean): BasePart?
	if not held then return nil end
	local best: BasePart?, bv = nil, 0
	for _, d in held:GetDescendants() do
		if d:IsA("BasePart") and d.Transparency < 1 then
			local v = d.Size.X * d.Size.Y * d.Size.Z
			if v > bv then best, bv = d, v end
		end
	end
	if best and copied then return copies[best] end
	return best
end
Players.PlayerRemoving:Connect(endWrap)

RunService:BindToRenderStep("JankHuntWoundsArms", Enum.RenderPriority.Last.Value + 3, function(dt: number)
	local ch = me.Character
	local fp = track ~= nil and ch ~= nil and firstPerson(ch)
	if fp then frameCopies(ch :: Model, dt) elseif next(copies) then clearCopies() end
	local now = os.clock()
	for p, w in wraps do
		local c = p.Character
		if not c or now - w.t0 > w.secs + 0.35 then endWrap(p); continue end
		local armName = if c:FindFirstChild("LeftLowerArm") then "LeftLowerArm" else "Left Arm"
		local real = c:FindFirstChild(armName) :: BasePart?
		if p == me and fp then
			placeWrap(w, if real then copies[real] else nil, rollOf(c:FindFirstChild("HuntHeld"), true), WRAP_FAT) -- (copies: no sleeve)
		elseif p == me and ch and firstPerson(ch) then
			placeWrap(w, nil, nil, WRAP_FAT) -- (your own real arm, right in the camera: not shown)
		else
			placeWrap(w, real, rollOf(c:FindFirstChild("HuntHeld"), false), if w.layered then WRAP_FAT_LAYERED else WRAP_FAT)
		end
	end
end)
Remote.OnClientEvent:Connect(function(op: string, a: any, b: any)
	if op ~= "wrap" or typeof(a) ~= "Instance" or not a:IsA("Player") then return end
	if type(b) == "number" and b > 0 then startWrap(a :: Player, b) else endWrap(a :: Player) end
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
