--!strict
-- THE HOUSE's fun props (owner, 28 Nov: "Can certain like props be fun little things like you can enter the washing
-- machine and see your character spin others see it, enter the oven people will see you come out blacked out, coffee
-- maker works and you can get a cup of coffee etc.. ... You can fire on the grill open and close it"). Server-checked,
-- seen by everyone, none of them a hiding spot:
--   washer       GET IN: you shrink into a glass dome on the drum's front and spin (every client spins you, HuntFun
--                client); jump, a hit, a round starting or 20 s puts you out in front of it
--   stove        CLIMB IN: in for a moment (the door, a whoosh) and straight back out, sooty: a dark tint for a few
--                seconds and a puff of smoke (nothing burnt, nothing hurt)
--   coffeemaker  BREW: it brews (glugs, a wisp of steam) and a plain mug is in your right hand; jump, any move, a hit
--                or a round puts it down
--   grill        LID (it opens and shuts) and FIRE (a flame, its light and smoke, on and off)
--   toaster      TOAST: two slices pop up
--   shower       RUN: water and its sound (when the house has one)
-- Anchors: Map.<house>.Hunt.Fun parts with a Kind (studio-tools/HuntBuild, from the layout's fun list; the part's +z is
-- the prop's front). Sounds are the library's recordings (ReplicatedStorage.JankfireSounds). In a round only a hider may
-- use them (never the hunter).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local TweenService = game:GetService("TweenService")

local Fight = require(script.Parent:WaitForChild("Fight")) :: any

local HuntFun = {}
local Sounds = ReplicatedStorage:FindFirstChild("JankfireSounds")
local DOT = "rbxassetid://107753175681578" -- (the VFX library's soft round glow)

local function sfx(name: string, at: Instance, vol: number?, loop: boolean?, speed: number?): Sound?
	local s = Sounds and Sounds:FindFirstChild(name)
	if not (s and s:IsA("Sound")) then return nil end
	local c = s:Clone()
	c.RollOffMode = Enum.RollOffMode.InverseTapered; c.RollOffMinDistance = 8; c.RollOffMaxDistance = 60
	if vol then c.Volume = vol end
	if speed then c.PlaybackSpeed = speed end
	c.Looped = loop == true
	c.Parent = at
	c:Play()
	if not loop then task.delay(math.max(2, c.TimeLength / math.max(0.1, c.PlaybackSpeed) + 0.5), function() c:Destroy() end) end
	return c
end

local function prompt(at: BasePart, action: string, dist: number?, hold: number?): ProximityPrompt
	local p = Instance.new("ProximityPrompt")
	p.ActionText = action; p.ObjectText = ""
	p.KeyboardKeyCode = Enum.KeyCode.F; p.GamepadKeyCode = Enum.KeyCode.ButtonX
	p.HoldDuration = hold or 0; p.MaxActivationDistance = dist or 7; p.RequiresLineOfSight = false
	p.Exclusivity = Enum.ProximityPromptExclusivity.OnePerButton
	p:SetAttribute("HuntWired", true) -- (10 Dec: a round's copy strips these before it's wired: HuntProps.wire)
	p.Parent = at
	return p
end

-- (29 Nov, for Studio tests and photos: JankHuntTest "fun") each prompt's handler by its anchor and action, so a test
-- can press it for a player (HuntFun.test)
local TEST: { [Instance]: { [string]: (Player) -> () } } = {}
local function wireFor(pr: ProximityPrompt, fn: (Player) -> ())
	pr.Triggered:Connect(fn)
	local a = pr.Parent :: Instance
	TEST[a] = TEST[a] or {}
	TEST[a][pr.ActionText] = fn
end

local function part(props: { [string]: any }, parent: Instance): Part
	local p = Instance.new("Part")
	p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.CastShadow = false
	p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
	for k, v in props do (p :: any)[k] = v end
	p.Parent = parent
	return p
end

local function kp(t: number, v: number, e: number?): NumberSequenceKeypoint return NumberSequenceKeypoint.new(t, v, e or 0) end
local function puff(at: BasePart, col: Color3, n: number, size: number?, rise: number?)
	local e = Instance.new("ParticleEmitter")
	e.Texture = DOT; e.Color = ColorSequence.new(col); e.LightInfluence = 1
	e.Size = NumberSequence.new({ kp(0, (size or 1) * 0.6), kp(1, (size or 1) * 2.2) })
	e.Transparency = NumberSequence.new({ kp(0, 0.4), kp(1, 1) })
	e.Lifetime = NumberRange.new(0.8, 1.6); e.Speed = NumberRange.new(1, 3); e.SpreadAngle = Vector2.new(50, 50)
	e.Acceleration = Vector3.new(0, rise or 2.5, 0); e.Drag = 1.5; e.Rate = 0
	e.Parent = at
	e:Emit(n)
	task.delay(2, function() e:Destroy() end)
end

-- may this player use a fun prop now? (alive, not in a film, not the hunter in a round)
local function free(p: Player): boolean
	local ch = p.Character
	local hum = ch and ch:FindFirstChildOfClass("Humanoid")
	if not hum or hum.Health <= 0 then return false end
	if p:GetAttribute("HuntRole") == "gunman" then return false end
	if p:GetAttribute("HuntIntro") or p:GetAttribute("HuntOutro") or p:GetAttribute("HuntFun") then return false end
	if p:GetAttribute("HuntRag") then return false end
	return true
end
local function rootOf(p: Player): BasePart?
	local ch = p.Character
	return ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
end
-- out in front of a prop (its +z), feet on the floor
local function outFront(p: Player, anchor: BasePart, gap: number?)
	local ch = p.Character
	local r = rootOf(p)
	local hum = ch and ch:FindFirstChildOfClass("Humanoid")
	if not (ch and r and hum) then return end
	local f = anchor.CFrame
	local at = f.Position + f.LookVector * -(anchor.Size.Z / 2 + (gap or 2.6))
	local floorY = f.Position.Y - anchor.Size.Y / 2
	p:SetAttribute("TeleportT", os.clock())
	ch:PivotTo(CFrame.lookAt(Vector3.new(at.X, floorY + hum.HipHeight + r.Size.Y / 2, at.Z), Vector3.new(f.Position.X, floorY + hum.HipHeight + r.Size.Y / 2, f.Position.Z)) * CFrame.Angles(0, math.pi, 0))
end

-- ---------------------------------------------------------------------------------------------------- the washer
type Wash = { anchor: BasePart, dome: BasePart, who: Player?, loop: Sound?, scale: number, saved: { [BasePart]: boolean }, t: number }
local washes: { [BasePart]: Wash } = {}
local inWasher: { [Player]: Wash } = {}

-- (29 Nov) the washer's own door (HuntBuild: WasherDoor, a hinged model; HuntProps swings it on its Open attribute)
local function washerDoor(anchor: BasePart): Instance?
	local house = anchor:FindFirstAncestorWhichIsA("Model")
	local best, bd = nil, 6.0
	for _, d in (if house then house:GetDescendants() else {}) do
		if d:IsA("Model") and d.Name == "WasherDoor" and d.PrimaryPart then
			local dd = (d.PrimaryPart.Position - anchor.Position).Magnitude
			if dd < bd then best, bd = d, dd end
		end
	end
	return best
end
local function washOut(w: Wash)
	local p = w.who
	if not p then return end
	w.who = nil
	inWasher[p] = nil
	if w.loop then w.loop:Destroy(); w.loop = nil end
	w.anchor:SetAttribute("Occupant", nil)
	p:SetAttribute("HuntFun", nil); p:SetAttribute("HuntSpin", nil)
	local ch = p.Character
	if ch and ch.Parent then
		local r = rootOf(p)
		pcall(function() (ch :: Model):ScaleTo(w.scale) end)
		for bp, cc in w.saved do if bp.Parent then bp.CanCollide = cc end end
		if r then r.Anchored = false end
		local hum = ch:FindFirstChildOfClass("Humanoid")
		if hum then hum.PlatformStand = false end
		outFront(p, w.anchor)
	end
	local door = washerDoor(w.anchor)
	if door then door:SetAttribute("Open", true); task.delay(1.2, function() if not w.who then door:SetAttribute("Open", false) end end)
	else sfx("hunt_door_open", w.anchor, 0.5) end
	table.clear(w.saved)
end

local function washIn(w: Wash, p: Player)
	if w.who or not free(p) then return end
	local ch = p.Character :: Model
	local r = rootOf(p)
	local hum = ch and ch:FindFirstChildOfClass("Humanoid")
	if not (ch and r and hum) then return end
	w.who = p; w.t = os.clock()
	inWasher[p] = w
	p:SetAttribute("HuntFun", "washer")
	w.scale = (ch :: any):GetScale()
	for _, d in ch:GetDescendants() do
		if d:IsA("BasePart") then w.saved[d] = d.CanCollide; d.CanCollide = false end
	end
	hum.PlatformStand = true
	pcall(function() ch:ScaleTo(w.scale * 0.55) end) -- (29 Nov: props3's drum, 3.2 across: curled up inside it)
	local door = washerDoor(w.anchor)
	if door then door:SetAttribute("Open", true); task.delay(0.45, function() if w.who == p then door:SetAttribute("Open", false) end end) end
	r.Anchored = true
	p:SetAttribute("TeleportT", os.clock())
	ch:PivotTo(w.dome.CFrame)
	-- every client spins this body round the dome's axis (its +z, out of the machine)
	p:SetAttribute("HuntSpin", w.dome.CFrame)
	w.anchor:SetAttribute("Occupant", p.UserId)
	if not door then sfx("hunt_door_shut", w.anchor, 0.5) end
	w.loop = sfx("minigun_spin", w.anchor, 0.18, true, 0.55) -- (a motor's whirr, slowed: the drum)
end

local function setupWasher(anchor: BasePart)
	local f = anchor.CFrame
	-- the glass dome on the drum's front (+z), where you're seen spinning. (28 Nov: the vehicles session's washer at the
	-- avatar's 3.3 has the door ring itself, outer radius 1.4, its middle 1.75 up = the anchor's middle + 0.1: our own
	-- ring sat on it, and the dome is 2.4 across to sit inside it)
	-- (29 Nov, the owner: the washer looked cramped; props3's real hollow drum: you curl up INSIDE it, 2 up and 0.3 out from
	-- the piece's middle, behind its own round glass door; this part is only where you spin, its +z the drum's axis)
	local dome = part({ Name = "WasherDome", Shape = Enum.PartType.Ball, Size = Vector3.new(2.4, 2.4, 2.4),
		CFrame = f * CFrame.new(0, 2.0 - anchor.Size.Y / 2, 0.3) * CFrame.Angles(0, math.pi, 0), Color = Color3.fromRGB(196, 216, 226),
		Material = Enum.Material.Glass, Transparency = 1 }, anchor)
	local w: Wash = { anchor = anchor, dome = dome, who = nil, loop = nil, scale = 1, saved = {}, t = 0 }
	washes[anchor] = w
	local pr = prompt(anchor, "GET IN", 7, 0.3)
	wireFor(pr, function(p: Player) washIn(w, p) end)
	anchor:GetAttributeChangedSignal("Occupant"):Connect(function() pr.Enabled = anchor:GetAttribute("Occupant") == nil end)
end

-- ------------------------------------------------------------------------------------------------------- the oven
local function setupOven(anchor: BasePart)
	local busy = false
	wireFor(prompt(anchor, "CLIMB IN", 7, 0.3), function(p: Player)
		if busy or not free(p) then return end
		local ch = p.Character :: Model
		local r = rootOf(p)
		if not (ch and r) then return end
		busy = true
		p:SetAttribute("HuntFun", "oven")
		-- (29 Nov, the owner: "oven doesnt open") props3's door, hinged on its bottom edge, drops open for it (HuntProps)
		local door: Instance? = nil
		local house = anchor:FindFirstAncestorWhichIsA("Model")
		local bd = 8.0
		for _, d in (if house then house:GetDescendants() else {}) do
			if d:IsA("Model") and d.Name == "OvenDoor" and d.PrimaryPart then
				local dd = (d.PrimaryPart.Position - anchor.Position).Magnitude
				if dd < bd then door, bd = d, dd end
			end
		end
		if door then door:SetAttribute("Open", true) else sfx("hunt_door_open", anchor, 0.5) end
		-- in: hidden inside the cabinet a moment (not a hiding spot: straight back out)
		local saved: { [BasePart]: number } = {}
		for _, d in ch:GetDescendants() do
			if d:IsA("BasePart") or d:IsA("Decal") then saved[d :: any] = (d :: any).Transparency; (d :: any).Transparency = 1 end
		end
		r.Anchored = true
		task.wait(0.4)
		sfx("flame_burn", anchor, 0.45)
		task.wait(1.1)
		for d, v in saved do if d.Parent then (d :: any).Transparency = v end end
		r.Anchored = false
		outFront(p, anchor, 2.2)
		if door then task.delay(0.6, function() if door and door.Parent then door:SetAttribute("Open", false) end end) else sfx("hunt_door_shut", anchor, 0.5) end
		puff(anchor, Color3.fromRGB(70, 66, 62), 14, 1.2)
		-- sooty: a dark cartoon tint everyone sees for a few seconds (Occluded: never through walls)
		local hl = Instance.new("Highlight")
		hl.Name = "HuntSoot"; hl.FillColor = Color3.fromRGB(34, 30, 28); hl.FillTransparency = 0.25
		hl.OutlineTransparency = 1; hl.DepthMode = Enum.HighlightDepthMode.Occluded
		hl.Parent = ch
		local up = rootOf(p)
		if up then puff(up, Color3.fromRGB(80, 76, 72), 10, 0.8, 3) end
		task.delay(6, function()
			if hl.Parent then
				TweenService:Create(hl, TweenInfo.new(1.5), { FillTransparency = 1 }):Play()
				task.delay(1.6, function() hl:Destroy() end)
			end
		end)
		p:SetAttribute("HuntFun", nil)
		busy = false
	end)
end

-- ------------------------------------------------------------------------------------------ the coffee maker + mug
local mugs: { [Player]: Model } = {}
function HuntFun.dropMug(p: Player)
	local m = mugs[p]
	if not m then return end
	mugs[p] = nil
	m:Destroy()
	p:SetAttribute("HuntMug", nil)
end
local function giveMug(p: Player)
	HuntFun.dropMug(p)
	local ch = p.Character
	local hand = ch and (ch:FindFirstChild("RightHand") or ch:FindFirstChild("Right Arm")) :: BasePart?
	if not hand then return end
	local m = Instance.new("Model"); m.Name = "HuntMug"
	-- (28 Nov: the vehicles session's mug, HuntBuild's templates: upright in the hand, its handle toward the palm)
	local tf = ServerStorage:FindFirstChild("HuntTemplates")
	local tpl = tf and tf:FindFirstChild("hx_mug")
	if tpl then
		local at = hand.CFrame * CFrame.new(0, -0.7, -0.25) * CFrame.Angles(0, -math.pi / 2, 0)
		for _, d in tpl:GetDescendants() do
			if d:IsA("BasePart") then
				local c = d:Clone()
				c.CFrame = at * d.CFrame
				c.Anchored = false; c.Massless = true; c.CanCollide = false; c.CanQuery = false; c.CanTouch = false
				c.Parent = m
				local wc = Instance.new("WeldConstraint"); wc.Part0 = hand; wc.Part1 = c; wc.Parent = c
			end
		end
		m.Parent = ch
		mugs[p] = m
		p:SetAttribute("HuntMug", true)
		task.delay(120, function() if mugs[p] == m then HuntFun.dropMug(p) end end)
		return
	end
	local cup = part({ Name = "Cup", Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.7, 0.55, 0.55), Color = Color3.fromRGB(236, 232, 224),
		Material = Enum.Material.SmoothPlastic, Anchored = false, Massless = true }, m)
	local coffee = part({ Name = "Coffee", Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.05, 0.46, 0.46), Color = Color3.fromRGB(70, 46, 32),
		Anchored = false, Massless = true }, m)
	local handle = part({ Name = "Handle", Size = Vector3.new(0.12, 0.36, 0.1), Color = Color3.fromRGB(236, 232, 224), Anchored = false, Massless = true }, m)
	local at = hand.CFrame * CFrame.new(0, -0.35, -0.25) * CFrame.Angles(0, 0, math.pi / 2)
	cup.CFrame = at
	coffee.CFrame = at * CFrame.new(0.33, 0, 0)
	handle.CFrame = at * CFrame.new(0, 0, 0.36)
	for _, x in { cup, coffee, handle } do
		local wc = Instance.new("WeldConstraint"); wc.Part0 = hand; wc.Part1 = x; wc.Parent = x
	end
	m.Parent = ch
	mugs[p] = m
	p:SetAttribute("HuntMug", true)
	-- (any action puts it down: the client tells us on a jump or a move; a hit or a round, here)
	task.delay(120, function() if mugs[p] == m then HuntFun.dropMug(p) end end)
end
-- (29 Nov, the owner: "when you brew coffee it fills up then says like grab or something, and same with the toast") a
-- slice of toast in the right hand, held like the mug (any action puts it down)
local function giveToast(p: Player)
	HuntFun.dropMug(p)
	local ch = p.Character
	local hand = ch and (ch:FindFirstChild("RightHand") or ch:FindFirstChild("Right Arm")) :: BasePart?
	if not hand then return end
	local m = Instance.new("Model"); m.Name = "HuntToast"
	local at = hand.CFrame * CFrame.new(0, -0.55, -0.3) * CFrame.Angles(math.rad(-20), 0, 0)
	local tf = ServerStorage:FindFirstChild("HuntTemplates")
	local tpl = tf and tf:FindFirstChild("hx_toast")
	if tpl then
		for _, d in tpl:GetDescendants() do
			if d:IsA("BasePart") then
				local c = d:Clone()
				c.CFrame = at * d.CFrame
				c.Anchored = false; c.Massless = true; c.CanCollide = false; c.CanQuery = false; c.CanTouch = false
				c.Parent = m
				local wc = Instance.new("WeldConstraint"); wc.Part0 = hand; wc.Part1 = c; wc.Parent = c
			end
		end
	else
		local sl = part({ Name = "Slice", Size = Vector3.new(0.22, 0.85, 0.8), Color = Color3.fromRGB(196, 146, 88), Material = Enum.Material.SmoothPlastic,
			Anchored = false, Massless = true }, m)
		sl.CFrame = at
		local cr = part({ Name = "Crust", Size = Vector3.new(0.24, 0.12, 0.82), Color = Color3.fromRGB(150, 98, 52), Anchored = false, Massless = true }, m)
		cr.CFrame = at * CFrame.new(0, 0.42, 0)
		for _, x in { sl, cr } do local wc = Instance.new("WeldConstraint"); wc.Part0 = hand; wc.Part1 = x; wc.Parent = x end
	end
	m.Parent = ch
	mugs[p] = m
	p:SetAttribute("HuntMug", true) -- (the same "something in hand" flag: the client puts it down on any action)
	task.delay(120, function() if mugs[p] == m then HuntFun.dropMug(p) end end)
end
local function setupCoffee(anchor: BasePart)
	local busy = false
	local steam = part({ Name = "Steam", Size = Vector3.new(0.4, 0.4, 0.4), Transparency = 1, CFrame = anchor.CFrame * CFrame.new(0, anchor.Size.Y / 2, 0) }, anchor)
	local pr = prompt(anchor, "BREW", 6, 0.2)
	wireFor(pr, function(p: Player)
		if busy or not free(p) then return end
		if pr:GetAttribute("Ready") then -- (a full mug waiting: Take puts it in the hand that took it)
			pr:SetAttribute("Ready", nil); pr.ActionText = "BREW"
			giveMug(p)
			sfx("loot_tick", anchor, 0.3)
			return
		end
		busy = true; pr.Enabled = false
		sfx("glug", anchor, 0.5)
		local e = Instance.new("ParticleEmitter")
		e.Texture = DOT; e.Color = ColorSequence.new(Color3.fromRGB(236, 236, 236)); e.LightInfluence = 1
		e.Size = NumberSequence.new({ kp(0, 0.15), kp(1, 0.7) }); e.Transparency = NumberSequence.new({ kp(0, 0.6), kp(1, 1) })
		e.Lifetime = NumberRange.new(1, 1.6); e.Speed = NumberRange.new(0.4, 0.8); e.Rate = 6; e.SpreadAngle = Vector2.new(15, 15)
		e.Acceleration = Vector3.new(0, 0.8, 0); e.Parent = steam
		task.wait(2.4)
		e.Enabled = false
		task.delay(2, function() e:Destroy() end)
		-- (29 Nov: ready: the prompt says Take, and taking it puts the mug in that player's hand)
		sfx("loot_tick", anchor, 0.4)
		pr.ActionText = "Take"; pr:SetAttribute("Ready", true); pr.Enabled = true
		busy = false
	end)
end

-- --------------------------------------------------------------------------------------------------------- the grill
local function setupGrill(anchor: BasePart)
	local f = anchor.CFrame
	local top = anchor.Size.Y / 2
	-- (28 Nov, the vehicles session's barrel grill: HuntBuild hangs its lid, "Lid", on the lid's own hinge line and its
	-- coals, "Ember", hidden in the grill's frame; hunt_house_props2 GRILL: hinge (-0.4, 3.0, -1.2), fire (-0.4, 2.65, 0)
	-- from the piece's foot. The anchor is centred on the piece's box, so its foot is the anchor less half its height)
	local piece = f * CFrame.new(0, -top, 0)
	local lidM = anchor:FindFirstChild("Lid") :: Model?
	local ember = anchor:FindFirstChild("Ember") :: Model?
	local setLid: (boolean) -> ()
	if lidM and lidM:IsA("Model") then
		local shut = lidM:GetPivot()
		local open = shut * CFrame.Angles(math.rad(-100), 0, 0) -- (the front lifts up and back about the hinge)
		local cv = Instance.new("CFrameValue"); cv.Value = shut; cv.Parent = lidM
		cv.Changed:Connect(function(v: CFrame) lidM:PivotTo(v) end)
		setLid = function(o: boolean)
			TweenService:Create(cv, TweenInfo.new(0.5, Enum.EasingStyle.Quad), { Value = if o then open else shut }):Play()
		end
	else
		-- (no lid piece: a plain slab, hinged at the back edge)
		local hinge = f * CFrame.new(0, top, -anchor.Size.Z / 2)
		local lid = part({ Name = "GrillLid", Size = Vector3.new(anchor.Size.X * 0.9, 0.5, anchor.Size.Z * 0.9), Color = Color3.fromRGB(46, 48, 52),
			Material = Enum.Material.SmoothPlastic, CanCollide = false }, anchor)
		local shut = hinge * CFrame.new(0, 0.25, anchor.Size.Z * 0.45)
		local open = hinge * CFrame.Angles(math.rad(-100), 0, 0) * CFrame.new(0, 0.25, anchor.Size.Z * 0.45)
		lid.CFrame = shut
		setLid = function(o: boolean)
			TweenService:Create(lid, TweenInfo.new(0.45, Enum.EasingStyle.Quad), { CFrame = if o then open else shut }):Play()
		end
	end
	local isOpen = false
	local lidPr = prompt(anchor, "LID", 7)
	lidPr.Exclusivity = Enum.ProximityPromptExclusivity.AlwaysShow
	wireFor(lidPr, function()
		isOpen = not isOpen
		setLid(isOpen)
		sfx("hunt_door_open", anchor, 0.35)
	end)
	-- the fire: a low flame over the coal bed, its light, smoke; the coals glow while it's on
	local fireAt = if lidM then piece * CFrame.new(-0.4, 2.65, 0) else f * CFrame.new(0, top - 0.3, 0)
	local grate = part({ Name = "Grate", Size = if lidM then Vector3.new(3.2, 0.2, 1.4) else Vector3.new(anchor.Size.X * 0.7, 0.2, anchor.Size.Z * 0.6),
		Transparency = 1, CFrame = fireAt }, anchor)
	local function glowCoals(o: boolean)
		if not ember then return end
		for _, d in ember:GetDescendants() do
			if d:IsA("BasePart") then d.Transparency = if o then (d:GetAttribute("Seen") or 0) :: number else 1 end
		end
	end
	local fl = Instance.new("ParticleEmitter")
	fl.Texture = DOT; fl.LightEmission = 1; fl.LightInfluence = 0
	fl.Color = ColorSequence.new(Color3.fromRGB(255, 196, 92), Color3.fromRGB(255, 96, 36))
	fl.Size = NumberSequence.new({ kp(0, 0.5), kp(1, 0.1) }); fl.Transparency = NumberSequence.new({ kp(0, 0.2), kp(1, 1) })
	fl.Lifetime = NumberRange.new(0.3, 0.6); fl.Speed = NumberRange.new(1.5, 3); fl.Rate = 40; fl.SpreadAngle = Vector2.new(12, 12)
	fl.Shape = Enum.ParticleEmitterShape.Box; fl.Enabled = false; fl.Parent = grate
	local sm = Instance.new("ParticleEmitter")
	sm.Texture = DOT; sm.Color = ColorSequence.new(Color3.fromRGB(150, 146, 140)); sm.LightInfluence = 1
	sm.Size = NumberSequence.new({ kp(0, 0.6), kp(1, 2.4) }); sm.Transparency = NumberSequence.new({ kp(0, 0.7), kp(1, 1) })
	sm.Lifetime = NumberRange.new(2, 3.5); sm.Speed = NumberRange.new(1, 2); sm.Rate = 5; sm.Acceleration = Vector3.new(0.4, 1.2, 0)
	sm.Shape = Enum.ParticleEmitterShape.Box; sm.Enabled = false; sm.Parent = grate
	local glow = Instance.new("PointLight"); glow.Color = Color3.fromRGB(255, 150, 80); glow.Range = 10; glow.Brightness = 1.4; glow.Enabled = false
	glow.Parent = grate
	local on, loop = false, nil :: Sound?
	local firePr = prompt(anchor, "FIRE", 7)
	-- (two prompts on one grill: FIRE on its own key, R / Y (no reload in the house), both shown)
	firePr.KeyboardKeyCode = Enum.KeyCode.R; firePr.GamepadKeyCode = Enum.KeyCode.ButtonY
	firePr.Exclusivity = Enum.ProximityPromptExclusivity.AlwaysShow
	firePr.UIOffset = Vector2.new(0, 64)
	wireFor(firePr, function()
		on = not on
		fl.Enabled = on; sm.Enabled = on; glow.Enabled = on; glowCoals(on)
		if on then loop = sfx("flame_burn", anchor, 0.25, true, 0.8) elseif loop then loop:Destroy(); loop = nil end
	end)
end

-- ------------------------------------------------------------------------------------------------------- the toaster
local function setupToaster(anchor: BasePart)
	local f = anchor.CFrame
	-- (29 Nov, props3) the slices: HuntBuild's two hx_toast models in the slots (Toast1, Toast2), else two plain ones;
	-- every part of them pops up together
	local slices: { BasePart } = {}
	for i = 1, 2 do
		local t = anchor:FindFirstChild("Toast" .. i)
		if t and t:IsA("Model") then for _, d in t:GetDescendants() do if d:IsA("BasePart") then table.insert(slices, d) end end end
	end
	if #slices == 0 then
		for _, x in { -0.4, 0.4 } do
			local s = part({ Name = "Toast", Size = Vector3.new(0.25, 0.8, 0.8), Color = Color3.fromRGB(196, 146, 88),
				CFrame = f * CFrame.new(x, anchor.Size.Y / 2 - 0.45, 0) }, anchor)
			table.insert(slices, s)
		end
	end
	-- (10 Dec, the owner's own toaster) its lever (HuntBuild's Lever model): pushed down while it toasts, up with the pop
	local lever: { BasePart } = {}
	local lv = anchor:FindFirstChild("Lever")
	if lv then for _, d in lv:GetDescendants() do if d:IsA("BasePart") then table.insert(lever, d) end end end
	local ups = {}
	for i, l in lever do ups[i] = l.CFrame end
	local busy = false
	local downs = {}
	for i, sl in slices do downs[i] = sl.CFrame end
	local tp = prompt(anchor, "TOAST", 6, 0.2)
	wireFor(tp, function(p: Player)
		if busy or not free(p) then return end
		if tp:GetAttribute("Ready") then -- (29 Nov: popped: Take puts a slice in the hand that took it, the rest go back down)
			tp:SetAttribute("Ready", nil); tp.ActionText = "TOAST"
			for i, sl in slices do TweenService:Create(sl, TweenInfo.new(0.25), { CFrame = downs[i] }):Play() end
			giveToast(p)
			sfx("loot_tick", anchor, 0.3)
			return
		end
		busy = true; tp.Enabled = false
		sfx("loot_tick", anchor, 0.35)
		for i, l in lever do TweenService:Create(l, TweenInfo.new(0.15, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { CFrame = ups[i] - f.UpVector * 0.42 }):Play() end
		task.wait(2)
		sfx("loot_pop", anchor, 0.5)
		for i, l in lever do TweenService:Create(l, TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { CFrame = ups[i] }):Play() end
		for i, sl in slices do
			TweenService:Create(sl, TweenInfo.new(0.18, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { CFrame = downs[i] + f.UpVector * 0.5 }):Play()
		end
		tp.ActionText = "Take"; tp:SetAttribute("Ready", true); tp.Enabled = true
		busy = false
	end)
end

-- --------------------------------------------------------------------------------------------------------- the shower
local function setupShower(anchor: BasePart)
	local f = anchor.CFrame
	local head = part({ Name = "ShowerHead", Size = Vector3.new(0.6, 0.6, 0.6), Transparency = 1, CFrame = f * CFrame.new(0, anchor.Size.Y / 2 - 2.5, 0) }, anchor)
	local e = Instance.new("ParticleEmitter")
	e.Texture = DOT; e.Color = ColorSequence.new(Color3.fromRGB(200, 222, 236)); e.LightInfluence = 1
	e.Size = NumberSequence.new(0.12); e.Transparency = NumberSequence.new({ kp(0, 0.3), kp(1, 0.8) })
	e.Lifetime = NumberRange.new(0.6, 0.8); e.Speed = NumberRange.new(10, 12); e.SpreadAngle = Vector2.new(12, 12); e.Rate = 70
	e.EmissionDirection = Enum.NormalId.Bottom; e.Enabled = false; e.Parent = head
	local on, loop = false, nil :: Sound?
	wireFor(prompt(anchor, "SHOWER", 7), function()
		on = not on
		e.Enabled = on
		if on then loop = sfx("hunt_tap", anchor, 0.4, true) elseif loop then loop:Destroy(); loop = nil end
	end)
end

-- ----------------------------------------------------------------------------------------------------- wiring
local SETUP = { washer = setupWasher, stove = setupOven, coffeemaker = setupCoffee, grill = setupGrill, toaster = setupToaster, shower = setupShower }
local wired: { [Instance]: boolean } = {}
function HuntFun.wire(ff: Instance): number
	if wired[ff] then return 0 end
	wired[ff] = true
	local n = 0
	for _, a in ff:GetChildren() do
		local fn = a:IsA("BasePart") and SETUP[a:GetAttribute("Kind") or ""]
		if fn then local ok, err = pcall(fn, a); if ok then n += 1 else warn("[HuntFun] " .. tostring(err)) end end
	end
	return n
end

-- (Studio tests) press a fun prop's prompt for p: the nearest anchor of that kind ("washer", "stove", "coffeemaker",
-- "grill", "toaster", "shower") and its action ("GET IN", "CLIMB IN", "BREW", "LID", "FIRE", "TOAST", "SHOWER")
function HuntFun.test(p: Player, kind: string, action: string): string
	local r = rootOf(p)
	local best, bd = nil, math.huge
	for a in TEST do
		if a.Parent and a:GetAttribute("Kind") == kind and a:IsA("BasePart") then
			local d = if r then (a.Position - r.Position).Magnitude else 0
			if d < bd then best, bd = a, d end
		end
	end
	if not best then return "no " .. kind end
	local fn = TEST[best][action]
	if not fn then return "no action " .. action .. " on " .. kind end
	task.spawn(fn, p)
	return ("%s %s at %.0f studs"):format(kind, action, bd)
end

-- the client's word: "funexit" (a jump in the washer), "fundrop" (any action with a mug)
function HuntFun.handle(p: Player, op: string): boolean
	if op == "funexit" then local w = inWasher[p]; if w then washOut(w) end; return true end
	if op == "fundrop" then HuntFun.dropMug(p); return true end
	return false
end

-- a hit pops you out of the washer and puts the mug down; so does a round's start (HuntRole set) or 20 s
Fight.onHurt(function(v: any)
	if v and v.kind == "player" then
		local p = v.ref :: Player
		local w = inWasher[p]
		if w then washOut(w) end
		HuntFun.dropMug(p)
	end
end)
task.spawn(function()
	while true do
		task.wait(1)
		for p, w in inWasher do
			if not p.Parent or not p.Character or os.clock() - w.t > 20 or p:GetAttribute("HuntRole") ~= nil then washOut(w) end
		end
		for p in mugs do
			if not p.Parent or p:GetAttribute("HuntRole") ~= nil then HuntFun.dropMug(p) end
		end
	end
end)
Players.PlayerRemoving:Connect(function(p)
	local w = inWasher[p]; if w then washOut(w) end
	HuntFun.dropMug(p)
end)

return HuntFun
