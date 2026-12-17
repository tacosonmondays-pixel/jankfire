--!strict
-- the fighting HUD (Theme.luau has the look; Hud.luau the speed readout, the announcer line and the controls line):
-- crosshair + the parry ring, the hit marker (white ticks, red on a headshot), floating damage numbers, the hurt rim
-- and screen flashes, health and ammo, the top line (mode, round, score, clock), the kill feed (a chip in each weapon's
-- colour), the death line, the end screen and the scope
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Jankfire")
local Weapons = require(Shared:WaitForChild("Weapons"))
local Items = require(Shared:WaitForChild("Items")) -- (the utility slot: a frag kill in the feed, G on the controls line)

local T = require(script.Parent:WaitForChild("Theme"))
local Settings = require(script.Parent:WaitForChild("Settings")) :: any -- (Settings > CROSSHAIR / HUD: what's shown and how)
local XH = require(script.Parent:WaitForChild("Crosshair")) :: any
-- (27 Nov 2026, the owner's pick from the ui-mocks sheet: the match HUD is direction A PLATE (UiKit.luau): health and
-- ammo bare on the world with the stencil slit through the numbers, the score as pastel tiles with the players inside,
-- ink tabs, bone bars)
local K = require(script.Parent:WaitForChild("UiKit")) :: any
local TeamColors = require(Shared:WaitForChild("TeamColors")) :: any
local WHITE, BLACK = Color3.new(1, 1, 1), Color3.new(0, 0, 0)
local me = Players.LocalPlayer

local H = {}
local gui = Instance.new("ScreenGui")
gui.Name = "JankfireFight"; gui.ResetOnSpawn = false; gui.IgnoreGuiInset = true; gui.DisplayOrder = 2
gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling -- (a card's text is drawn on its card, whatever the card's own ZIndex)
gui.Parent = me:WaitForChild("PlayerGui")

-- put a label where it goes
local function at(o: GuiObject, pos: UDim2, size: UDim2) o.Position = pos; o.Size = size end
-- the plates live in here and grow with the screen (Theme.scaled); the crosshair, hit marker, hurt rim, flash and
-- scope stay straight in the gui, pixel for pixel
local hud = T.scaled(gui)

-- ---------------------------------------------------------------- crosshair, parry ring, hit marker
local cross = Instance.new("Frame")
cross.Name = "Crosshair"; cross.BackgroundTransparency = 1; cross.AnchorPoint = Vector2.new(0.5, 0.5)
cross.Position = UDim2.fromScale(0.5, 0.5); cross.Size = UDim2.fromOffset(40, 40); cross.Parent = gui
-- (its pieces are the player's own design, Settings > CROSSHAIR: Crosshair.luau draws them here every frame. the
-- defaults are the four white bars with a dark outline it always had)
XH.draw(cross, XH.opts(), 0, 0)
-- a dot sight's reticle (the Redline aimed): a small red dot with a soft rim, a little under 1% of the screen's height
local redDot = Instance.new("Frame")
redDot.Name = "RedDot"; redDot.AnchorPoint = Vector2.new(0.5, 0.5); redDot.Position = UDim2.fromScale(0.5, 0.5)
redDot.SizeConstraint = Enum.SizeConstraint.RelativeYY; redDot.Size = UDim2.fromScale(0.0085, 0.0085)
redDot.BackgroundColor3 = Color3.fromRGB(255, 52, 52); redDot.BorderSizePixel = 0; redDot.Visible = false
local rdc = Instance.new("UICorner"); rdc.CornerRadius = UDim.new(0.5, 0); rdc.Parent = redDot
local redGlow = Instance.new("UIStroke"); redGlow.Thickness = 2; redGlow.Color = Color3.fromRGB(255, 120, 110); redGlow.Transparency = 1; redGlow.Parent = redDot
redDot.Parent = gui
local ring = Instance.new("Frame")
ring.Name = "ParryRing"; ring.AnchorPoint = Vector2.new(0.5, 0.5); ring.Position = UDim2.fromScale(0.5, 0.5)
ring.Size = UDim2.fromOffset(54, 54); ring.BackgroundTransparency = 1; ring.Visible = false; ring.Parent = gui
local rc = Instance.new("UICorner"); rc.CornerRadius = UDim.new(0.5, 0); rc.Parent = ring
local rs = Instance.new("UIStroke"); rs.Thickness = 2; rs.Color = T.ACCENT; rs.Parent = ring
local rg = Instance.new("UIGradient"); rg.Parent = rs

-- the hit marker: four short ticks on the diagonals, pointing in at the crosshair
local marker = T.new("Frame", {
	Name = "HitMarker", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
	Size = UDim2.fromOffset(26, 26), Visible = false,
}, gui)
local ticks: { Frame } = {}
for _, d in { Vector2.new(-1, -1), Vector2.new(1, -1), Vector2.new(-1, 1), Vector2.new(1, 1) } do
	local t = T.new("Frame", {
		Name = "Tick", BorderSizePixel = 0, BackgroundColor3 = WHITE, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5 + d.X * 0.33, 0.5 + d.Y * 0.33), Size = UDim2.new(0, 2, 0.36, 0),
		Rotation = if d.X * d.Y > 0 then -45 else 45,
	}, marker)
	T.new("UIStroke", { Thickness = 1, Color = BLACK, Transparency = 0.4 }, t)
	table.insert(ticks, t)
end

local markTok = 0
-- (17 Dec 2026, from the owner's clip: the marker only switched on and off, and a kill looked like any hit. a hit now pops
-- (x1.35 to x1 in 0.07 s); a kill you made throws the ticks outward, thicker, and they fade in 0.3 s)
local markTweens: { Tween } = {}
local killAt = -math.huge
local function markPlay(o: Instance, secs: number, goal: any)
	local tw = TweenService:Create(o, TweenInfo.new(secs, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), goal)
	table.insert(markTweens, tw)
	tw:Play()
end
local function markReset(thick: number)
	for _, tw in markTweens do tw:Cancel() end
	table.clear(markTweens)
	for _, t in ticks do
		t.BackgroundTransparency = 0; t.Size = UDim2.new(0, thick, 0.36, 0)
		local st = t:FindFirstChildOfClass("UIStroke")
		if st then st.Transparency = 0.4 end
	end
end
-- (ks: a kick-shot, 4 Dec 2026 grapple combat: your gun hit on someone your drop kick just sent flying, gold and a size up)
function H.hit(head: boolean, ks: boolean?)
	if Settings.get("hud.hits") == false then return end -- (Settings > HUD: HIT MARKERS)
	for _, t in ticks do t.BackgroundColor3 = if head then T.DANGER elseif ks then T.ACCENT else WHITE end
	if os.clock() - killAt < 0.1 then return end -- (the same shot's other pellets: the kill's burst plays on)
	markTok += 1
	local my = markTok
	local s = (if head then 34 else 26) + (if ks then 6 else 0)
	markReset(2)
	marker.Size = UDim2.fromOffset(s * 1.35, s * 1.35)
	markPlay(marker, 0.07, { Size = UDim2.fromOffset(s, s) })
	marker.Visible = true
	task.delay(0.18, function() if my == markTok then marker.Visible = false end end)
end
-- your kill: the ticks keep the hit's colour (the hit comes first) and fly out
function H.killMark()
	if Settings.get("hud.hits") == false then return end
	killAt = os.clock()
	markTok += 1
	local my = markTok
	markReset(3)
	marker.Size = UDim2.fromOffset(28, 28)
	markPlay(marker, 0.24, { Size = UDim2.fromOffset(64, 64) })
	marker.Visible = true
	task.delay(0.1, function()
		if my ~= markTok then return end
		for _, t in ticks do
			markPlay(t, 0.2, { BackgroundTransparency = 1 })
			local st = t:FindFirstChildOfClass("UIStroke")
			if st then markPlay(st, 0.2, { Transparency = 1 }) end
		end
	end)
	task.delay(0.31, function() if my == markTok then marker.Visible = false end end)
end
task.spawn(function()
	local rs = ReplicatedStorage:WaitForChild("JankfireRemotes", 60)
	local ev = rs and rs:WaitForChild("Kill", 60)
	if not (ev and ev:IsA("RemoteEvent")) then return end
	ev.OnClientEvent:Connect(function(k: any)
		if type(k) == "table" and k.kid == me.UserId and k.vid ~= me.UserId and k.w ~= "void" then H.killMark() end
	end)
end)

-- the parry ring: full while the guard is open, draining over the cooldown, a blink when it's ready again
function H.parryRing(state: string, k: number)
	ring.Visible = state ~= "hidden"
	if state == "open" then rs.Color = T.ACCENT; rs.Transparency = 0; rg.Transparency = NumberSequence.new(0)
	elseif state == "drain" then
		rs.Color = T.MUTED; rs.Transparency = 0.3
		local kk = math.clamp(k, 0.001, 0.999)
		rg.Rotation = -90
		rg.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(kk, 0), NumberSequenceKeypoint.new(math.min(0.9999, kk + 0.001), 1), NumberSequenceKeypoint.new(1, 1) })
	elseif state == "ready" then rs.Color = Color3.new(1, 1, 1); rs.Transparency = 0; rg.Transparency = NumberSequence.new(0) end
end

-- ---------------------------------------------------------------- damage numbers (over the victim, in the world)
function H.dmgNum(at: Vector3, amount: number, head: boolean, model: Instance?)
	if Settings.get("hud.dmg") == false then return end -- (Settings > HUD: DAMAGE NUMBERS)
	-- (4 Dec 2026, the owner: "Could the number above their head be more stylized like persona 5 font normal is white crit
	-- is red?": HitPop draws it over their head, quick hits on one target adding up; this is the plain one if it can't)
	if pcall(function() (require(script.Parent:WaitForChild("HitPop")) :: any).number(at, amount, head, model) end) then return end
	local a = Instance.new("Attachment")
	a.WorldPosition = at + Vector3.new(math.random() - 0.5, 1, math.random() - 0.5)
	a.Parent = workspace.Terrain
	local bb = Instance.new("BillboardGui")
	bb.Size = UDim2.fromOffset(90, 40); bb.AlwaysOnTop = true; bb.LightInfluence = 0; bb.Adornee = a; bb.Parent = a
	-- (a headshot's number is red and a size up)
	local t = T.text(bb, "N", tostring(amount), if head then 28 else 22, if head then T.DANGER else T.TEXT, T.FONT_HEAVY, Enum.TextXAlignment.Center)
	t.Size = UDim2.fromScale(1, 1); t.TextStrokeTransparency = 0.3
	TweenService:Create(a, TweenInfo.new(0.9, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { WorldPosition = a.WorldPosition + Vector3.new(0, 2.4, 0) }):Play()
	TweenService:Create(t, TweenInfo.new(0.9, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { TextTransparency = 1, TextStrokeTransparency = 1 }):Play()
	task.delay(0.95, function() a:Destroy() end)
end

-- ---------------------------------------------------------------- hurt vignette + screen flash
-- the hurt rim: four soft red bands, one along each edge of the screen, fading to nothing towards the middle
local vig = T.new("Frame", { Name = "Hurt", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, gui)
local rims: { Frame } = {}
for _, r in {
	{ UDim2.fromScale(0, 0), UDim2.fromScale(1, 0.24), 90 }, { UDim2.fromScale(0, 0.76), UDim2.fromScale(1, 0.24), -90 },
	{ UDim2.fromScale(0, 0), UDim2.fromScale(0.17, 1), 0 }, { UDim2.fromScale(0.83, 0), UDim2.fromScale(0.17, 1), 180 },
} :: { { any } } do
	local f = T.new("Frame", { Name = "Rim", BorderSizePixel = 0, BackgroundColor3 = T.DANGER, BackgroundTransparency = 1, Position = r[1], Size = r[2] }, vig)
	T.new("UIGradient", {
		Rotation = r[3],
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(0.45, 0.75), NumberSequenceKeypoint.new(1, 1) }),
	}, f)
	table.insert(rims, f)
end
local hurtA = 0
local lowA = 0 -- (a faint steady rim while you are at 25 health or under: H.hp sets it)
function H.hurt(amount: number) hurtA = math.min(0.85, hurtA + amount / 40) end
local flash = Instance.new("Frame")
flash.Name = "Flash"; flash.Size = UDim2.fromScale(1, 1); flash.BackgroundColor3 = Color3.new(1, 1, 1); flash.BackgroundTransparency = 1
flash.BorderSizePixel = 0; flash.ZIndex = 10; flash.Parent = gui
function H.flash(op: number, dur: number, color: Color3?)
	flash.BackgroundColor3 = color or Color3.new(1, 1, 1)
	flash.BackgroundTransparency = 1 - op
	TweenService:Create(flash, TweenInfo.new(dur), { BackgroundTransparency = 1 }):Play()
end

-- ---------------------------------------------------------------- HP, ammo, weapon
-- health, bottom left: the number big and bare on the world (A: the slit through it), a bone bar under it that goes
-- red when you're nearly dead. ("Hp" keeps its name: TouchControls places it on a phone)
local hpPlate = T.new("Frame", { Name = "Hp", BackgroundTransparency = 1, Position = UDim2.new(0, 40, 1, -112), Size = UDim2.fromOffset(220, 84) }, hud)
local hpEdge = T.new("UIStroke", { Transparency = 1, Enabled = false }, hpPlate)
local hpBox, hpText, hpSet = K.hero(hpPlate, "Value", 62, if K.alt() then K.COND else T.FONT_HEAVY, K.A.WORLD, true, false)
hpBox.Position = UDim2.fromOffset(-2, 0)
local hpShown = -1
local hpTrack = T.new("Frame", { Name = "Track", BorderSizePixel = 0, BackgroundColor3 = Color3.fromRGB(20, 20, 24), BackgroundTransparency = 0.25, Position = UDim2.fromOffset(0, 70), Size = UDim2.fromOffset(200, 10) }, hpPlate)
T.corner(hpTrack, 5)
local hpBar = T.new("Frame", { Name = "Bar", BorderSizePixel = 0, BackgroundColor3 = K.A.BONE, Size = UDim2.fromScale(1, 1) }, hpTrack)
T.corner(hpBar, 5)
-- (round 5: a soft dark fade in the two bottom corners behind the bare numbers, so they read on snow and sky; it shows
-- with the health and ammo)
for side = 0, 1 do
	-- (a true corner fade: a CanvasGroup fading across, a frame in it fading up; the two multiply, so no edge shows)
	-- (11 Dec 2026, ui-mocks: in the gui itself, not the safe-area holder, so on a phone with a notch the fade runs on to
	-- the screen's real edge; it stopped at the safe area in a hard line, the owner's 19.5:9 phone)
	local sh = T.new("CanvasGroup", { Name = if side == 0 then "ShadeL" else "ShadeR", BackgroundTransparency = 1, BorderSizePixel = 0,
		AnchorPoint = Vector2.new(side, 1), Position = UDim2.new(side, 0, 1, 0), Size = UDim2.fromScale(0.3, 0.34), ZIndex = 0 }, gui)
	T.new("UIGradient", { Rotation = if side == 0 then 0 else 180,
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.6, 0.3), NumberSequenceKeypoint.new(1, 1) }) }, sh)
	local fill = T.new("Frame", { Name = "Fill", BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = 0.28, BorderSizePixel = 0, Size = UDim2.fromScale(1, 1) }, sh)
	T.new("UIGradient", { Rotation = -90,
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.6, 0.5), NumberSequenceKeypoint.new(1, 1) }) }, fill)
	local function follow() sh.Visible = hpPlate.Visible end
	hpPlate:GetPropertyChangedSignal("Visible"):Connect(follow); follow()
end
-- weapon and ammo, bottom right, bare on the world: its name and what it's doing small on top, the count big (A: the
-- slit through it) with the magazine after it. ("Ammo" keeps its name: TouchControls, Katana and SaucePour use it)
local ammoPlate = T.new("Frame", { Name = "Ammo", BackgroundTransparency = 1, Position = UDim2.new(1, -340, 1, -122), Size = UDim2.fromOffset(300, 96) }, hud)
local wChip = T.new("Frame", { Name = "Chip", BorderSizePixel = 0, Size = UDim2.fromOffset(0, 0), Visible = false }, ammoPlate)
local wName = T.text(ammoPlate, "Weapon", "", 15, K.A.WORLD, T.FONT_HEAVY, Enum.TextXAlignment.Right)
at(wName, UDim2.fromOffset(0, 0), UDim2.fromOffset(300, 18))
wName.TextTruncate = Enum.TextTruncate.AtEnd; wName.TextStrokeTransparency = 0.45 -- (round 10: firmer on bright maps)
local wSub = T.text(ammoPlate, "State", "", 13, T.MUTED, T.FONT_BOLD, Enum.TextXAlignment.Right)
at(wSub, UDim2.fromOffset(0, 18), UDim2.fromOffset(300, 16))
wSub.TextStrokeTransparency = 0.8
local ammoRow = T.new("Frame", { Name = "CountRow", BackgroundTransparency = 1, Position = UDim2.fromOffset(0, 34), Size = UDim2.fromOffset(300, 62) }, ammoPlate)
T.new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Right, VerticalAlignment = Enum.VerticalAlignment.Bottom, SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0, 2) }, ammoRow)
local ammoBox, ammoText, ammoSet = K.hero(ammoRow, "Count", 62, if K.alt() then K.COND else T.FONT_HEAVY, K.A.WORLD, true, false)
ammoBox.LayoutOrder = 1
local ammoMag = T.text(ammoRow, "Mag", "", 27, K.A.WORLD, T.FONT_HEAVY)
ammoMag.AutomaticSize = Enum.AutomaticSize.X; ammoMag.Size = UDim2.fromOffset(0, 40); ammoMag.LayoutOrder = 2
ammoMag.TextTransparency = 0.28; ammoMag.TextStrokeTransparency = 0.85
-- the hub is weapons-free, so it shows no weapon card and no health (owner, 18 Nov: "holstered weapon and hp and m/s
-- should not be visible"); both are back in training, the playground, a map room and a match (Hud.luau: m/s the same)
local function hubBare()
	local bare = me:GetAttribute("Zone") == "hub" and me:GetAttribute("DevArms") ~= true -- (DevArms: the owner's dev weapons)
	-- (3 Dec: THE HOUSE's lobby with its weapons out, HOUSE HUNT's Hunt.arms: nothing hurts there, so no health; it sat
	-- on the house's Menu button)
	local noHp = bare or me:GetAttribute("Hunt") == "lobby"
	if hpPlate.Visible == noHp then hpPlate.Visible = not noHp end
	if ammoPlate.Visible == bare then ammoPlate.Visible = not bare end
end
me:GetAttributeChangedSignal("Zone"):Connect(hubBare); me:GetAttributeChangedSignal("DevArms"):Connect(hubBare); hubBare()
me:GetAttributeChangedSignal("Hunt"):Connect(hubBare)
function H.hp(hp: number)
	local v = math.max(0, math.ceil(hp))
	local low = hp <= 25 -- (nearly dead: the number and the bar turn red, and the screen's rim glows faintly)
	if v ~= hpShown then
		hpShown = v
		hpSet(tostring(v))
	end
	lowA = if low and hp > 0 then 0.3 else 0
	hpText.TextColor3 = if low then T.DANGER else K.A.WORLD
	hpBar.Size = UDim2.fromScale(math.clamp(hp / (tonumber(game:GetService("Players").LocalPlayer:GetAttribute("HpMax")) or 100), 0, 1), 1) -- (HpMax: infection's 200 HP zombies)
	hpBar.BackgroundColor3 = if low then T.DANGER else K.A.BONE
end
-- (the Scythe) the key that switches its form, as bound (Settings > KEYBINDS)
local function formKey(): string
	local ok, B = pcall(require, script.Parent:WaitForChild("Binds"))
	local k = if ok then (B :: any).label("form") else "Q"
	return if k ~= "" then k else "Q"
end
local plateOwn = false
function H.weapon(wid: string, mag: number?, reloading: boolean, kat: number, note: string?, mag2: number?)
	if plateOwn then plateOwn = false; hubBare() end
	local w = Weapons.list[wid]
	if not w then return end
	local count, sub, subColor, countColor = "", "", T.MUTED, T.TEXT
	-- (26 Nov 2026) a duo's count is its left half's (Soak & Shock: the Water Pistol's)
	local magMax = w.mag or (w.duo and ((Weapons.list :: any)[w.duo.left] or {}).mag)
	if note then -- (the Shredder: its heat instead of ammo; HOLSTERED in the hub)
		sub = note
		if note == "OVERHEATED" then subColor = T.DANGER end
	elseif w.kind == "melee" or magMax == nil then -- (and a weapon with no magazine, the Taser: no count)
		-- (right click: the katana parries, the knife stabs, the claw does nothing)
		sub = if kat > 0 then (if kat == 1 then "%d kill · %.1f m" else "%d kills · %.1f m"):format(kat, Weapons.reach(w, kat) / Weapons.S)
			elseif w.heavy then "RMB stab" elseif w.id == "katana" then "RMB parry"
			elseif w.dash then (if w.form then "RMB dash · " .. formKey() .. " rifle" else "RMB dash")
			elseif w.rewind then "LMB pause · RMB rewind" elseif w.gavel then "RMB pillar" -- (weapons batch D)
			elseif w.kind == "bow" then string.upper(tostring(game:GetService("Players").LocalPlayer:GetAttribute("BowTip") or "regular")) .. " TIP"
			elseif w.kind == "cards" then "RMB pick · R new hand" -- (batch E)
			elseif w.kind == "cart" then "aim up: rocket cart"
			elseif w.kind == "lasso" then "hold to spin · let go to throw" else ""
	else
		count = if mag2 then ("%d | %d"):format(mag or 0, mag2) -- (Lefty & Righty: left | right)
			else tostring(mag or 0)
		if reloading then sub = "RELOADING"; subColor = T.ACCENT; countColor = T.DIM
		elseif (mag or 0) <= 0 then countColor = T.DANGER end
		if not reloading and w.formOf then sub = formKey() .. " " .. string.lower((Weapons.list :: any)[w.formOf].name) end -- (the Scythe's rifle: the key back)
		if not reloading and w.duo then sub = "RMB zap" end -- (Soak & Shock: the right half)
	end
	-- (a classic mode's spoon look: the knife is the Spoon, Modes.luau's SpoonLook)
	local shown = if wid == "knife" and game:GetService("Players").LocalPlayer:GetAttribute("SpoonLook") then "Spoon" else w.name
	shown = string.upper(shown) -- (round 4: capitals, like the words on the left)
	if wName.Text ~= shown then wName.Text = shown end
	do -- (the final push: on a phone the picked weapon chip says it; the name over the ammo said it twice)
		local uis = game:GetService("UserInputService")
		wName.Visible = not ((uis.TouchEnabled and not uis.KeyboardEnabled) or me:GetAttribute("TouchForce") == true
			or game:GetService("StarterPlayer"):GetAttribute("TouchForce") == true)
	end
	wChip.BackgroundColor3 = w.color
	ammoSet(count, if countColor == T.TEXT then K.A.WORLD else countColor)
	local magT = if count ~= "" and not mag2 then "/" .. tostring(magMax or 0) else ""
	if ammoMag.Text ~= magT then ammoMag.Text = magT end
	if wSub.Text ~= sub then wSub.Text = sub end
	wSub.TextColor3 = subColor
end

-- (HOUSE HUNT, 27 Nov: a survivor holds no gun: the plate names the weapon they took, or isn't there; never the
-- HOLSTERED rifle) Arsenal calls this for them instead of H.weapon
function H.plate(name: string?, sub: string?)
	plateOwn = true
	local want = name ~= nil and me:GetAttribute("Zone") ~= "hub"
	if ammoPlate.Visible ~= want then ammoPlate.Visible = want end
	if not name then return end
	wChip.Visible = false
	if wName.Text ~= name then wName.Text = name end
	ammoSet("", K.A.WORLD)
	if ammoMag.Text ~= "" then ammoMag.Text = "" end
	if wSub.Text ~= (sub or "") then wSub.Text = sub or "" end
	wSub.TextColor3 = T.MUTED
end

-- ---------------------------------------------------------------- clock + kill target
-- where you are (hub, training, playground): low in the middle, just above the controls line (Hud's "Keys"). it used
-- to sit top centre, then top left: both covered one of the hub's hanging signs in the first view you get. down here
-- it is over the floor, and the top centre is the match scoreboard's alone
local top = T.new("TextLabel", {
	Name = "Round", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -62), Size = UDim2.fromOffset(0, 30),
	AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = T.BG, BackgroundTransparency = T.BG_A, BorderSizePixel = 0,
	FontFace = T.FONT_BOLD, TextSize = 15, TextColor3 = T.TEXT, RichText = true, Text = "", Visible = false,
}, hud)
T.corner(top)
local topEdge = T.edge(top)
-- (16 Nov, owner: "can we hide this?") the where-you-are line is hidden. it shows for a few seconds when you come
-- into a place (the hub, training, the playground) and fades out. a match's scoreboard stays up all match
local TOP_HOLD = 3
local topTok = 0
local function flashTop()
	topTok += 1
	local my = topTok
	if not top.Visible then top.TextTransparency = 1; top.BackgroundTransparency = 1; topEdge.Transparency = 1 end
	top.Visible = true
	T.tween(top, 0.2, { TextTransparency = 0, BackgroundTransparency = T.BG_A })
	T.tween(topEdge, 0.2, { Transparency = T.EDGE_A })
	task.delay(TOP_HOLD, function()
		if my ~= topTok then return end
		T.tween(top, 0.6, { TextTransparency = 1, BackgroundTransparency = 1 })
		T.tween(topEdge, 0.6, { Transparency = 1 })
		task.delay(0.65, function() if my == topTok then top.Visible = false end end)
	end)
end
T.new("UIPadding", { PaddingLeft = UDim.new(0, 16), PaddingRight = UDim.new(0, 16) }, top)
-- a match's scoreboard, in the same spot: mode and round on the left, the score big in the middle (each team's wins in
-- its own colour), the clock on the right. the two sides are the same width, so the score sits on the screen's centre
local score = T.new("Frame", {
	Name = "Score", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 12), Size = UDim2.fromOffset(0, 46),
	AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = T.BG, BackgroundTransparency = 0.14, BorderSizePixel = 0, Visible = false,
}, hud)
T.corner(score); T.edge(score)
T.new("UIListLayout", {
	FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder,
}, score)
-- three cells, each with its words in its middle: mode and round | the score | the clock. a hairline between them
local function scoreCell(order: number, name: string, size: number, color: Color3, font: Font, width: number): TextLabel
	local l = T.text(score, name, "", size, color, font, Enum.TextXAlignment.Center)
	l.LayoutOrder = order; l.Size = UDim2.new(0, width, 1, 0)
	if order < 5 then
		T.new("Frame", { Name = "Rule", LayoutOrder = order + 1, BorderSizePixel = 0, BackgroundColor3 = T.EDGE, BackgroundTransparency = 0.84, Size = UDim2.fromOffset(1, 22) }, score)
	end
	return l
end
score.Name = "ScoreText" -- (27 Nov: kept for a line the tiles can't read, a classic mode's own)
-- A's score (the owner's pick): one flat pastel tile per side, the side's wins big with the slit and its players' heads
-- beside it (struck through while they're down), the round and the clock on an ink tab under the tiles. "Score" is
-- this frame's name: TouchLayout keeps the phone's pills clear of it
local tiles = T.new("Frame", {
	Name = "Score", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 16), Size = UDim2.fromOffset(0, 0),
	AutomaticSize = Enum.AutomaticSize.XY, BackgroundTransparency = 1, Visible = false,
}, hud)
T.new("UIListLayout", { FillDirection = Enum.FillDirection.Vertical, HorizontalAlignment = Enum.HorizontalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0, 7) }, tiles)
local tileRow = T.new("Frame", { Name = "Tiles", BackgroundTransparency = 1, AutomaticSize = Enum.AutomaticSize.XY, Size = UDim2.fromOffset(0, 0), LayoutOrder = 1 }, tiles)
T.new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0, 7) }, tileRow)
local tab = T.new("Frame", { Name = "Tab", BackgroundColor3 = if K.alt() then K.B.SLAB else K.A.INK, BackgroundTransparency = if K.alt() then 0.06 else 0.18, BorderSizePixel = 0, AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, 28), LayoutOrder = 2 }, tiles)
T.corner(tab, if K.alt() then 0 else 6) -- (round 10: rounded like the tiles above it)
T.new("UIPadding", { PaddingLeft = UDim.new(0, 11), PaddingRight = UDim.new(0, 11) }, tab)
T.new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0, 8) }, tab)
local tabRound = T.text(tab, "Round", "", 13, Color3.fromRGB(185, 178, 165), T.FONT_HEAVY) -- (the final push: a size up, it was about 6 pt on a phone)
tabRound.AutomaticSize = Enum.AutomaticSize.X; tabRound.Size = UDim2.fromOffset(0, 28); tabRound.LayoutOrder = 1
local tabClock = T.text(tab, "Clock", "", 22, K.A.BONE, T.FONT_HEAVY) -- (round 8: the clock a size up: it's the number you check)
tabClock.AutomaticSize = Enum.AutomaticSize.X; tabClock.Size = UDim2.fromOffset(0, 28); tabClock.LayoutOrder = 2
type Tile = { f: Frame, set: (string, Color3?) -> (), heads: Frame, shown: string }
local tileList: { Tile } = {}
local function tileFor(i: number): Tile
	local t = tileList[i]
	if t then return t end
	local f = T.new("Frame", { Name = "Side" .. i, BorderSizePixel = 0, Size = UDim2.fromOffset(92, 59), LayoutOrder = i }, tileRow)
	T.corner(f, if K.alt() then 0 else 7)
	-- (round 4: the number centred on the tile; the heads a column at the tile's outer edge)
	local box, _, set = K.hero(f, "Wins", if K.alt() then 46 else 40, if K.alt() then K.COND else T.FONT_HEAVY, K.A.INK, false, false)
	box.AnchorPoint = Vector2.new(0.5, 0.5); box.Position = UDim2.fromScale(0.5, 0.5)
	local heads = T.new("Frame", { Name = "Heads", BackgroundTransparency = 1, AutomaticSize = Enum.AutomaticSize.XY, Size = UDim2.fromOffset(0, 0),
		AnchorPoint = Vector2.new(if i % 2 == 1 then 1 else 0, 0.5), Position = UDim2.new(if i % 2 == 1 then 1 else 0, if i % 2 == 1 then -7 else 7, 0.5, 0) }, f)
	T.new("UIListLayout", { FillDirection = Enum.FillDirection.Vertical, SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0, 3) }, heads)
	t = { f = f, set = set, heads = heads, shown = "" }
	tileList[i] = t
	return t
end
-- the players of side i in my match (same Arena), each up or down
local function sidePlayers(i: number): { { uid: number, down: boolean } }
	local out = {}
	local arena = me:GetAttribute("Arena")
	for _, p in game:GetService("Players"):GetPlayers() do
		if p:GetAttribute("Team") == i and p:GetAttribute("Arena") == arena then
			local h = p.Character and p.Character:FindFirstChildOfClass("Humanoid")
			table.insert(out, { uid = p.UserId, down = h ~= nil and h.Health <= 0 }) -- (no body yet: unknown, shown as up)
		end
	end
	table.sort(out, function(a, b) return a.uid < b.uid end)
	return out
end
local function drawHeads(t: Tile, i: number)
	local list = sidePlayers(i)
	local key = ""
	for _, x in list do key ..= x.uid .. (if x.down then "d" else "u") .. "," end
	if key == t.shown then return end
	t.shown = key
	for _, c in t.heads:GetChildren() do if c:IsA("GuiObject") then c:Destroy() end end
	t.heads.Visible = #list > 0
	-- (more than four: they get smaller so the tile keeps its height)
	local s = if #list <= 2 then 19 elseif #list <= 3 then 15 else 11
	for n, x in list do
		local hb = T.new("Frame", { Name = "Head", BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = 0.82, BorderSizePixel = 0, Size = UDim2.fromOffset(s, s), LayoutOrder = n }, t.heads)
		T.corner(hb, 3)
		T.new("ImageLabel", { BackgroundTransparency = 1, Image = K.head(x.uid), Size = UDim2.fromScale(1, 1), ImageTransparency = if x.down then 0.6 else 0 }, hb)
		if x.down then
			local sl = T.new("Frame", { Name = "Down", BackgroundColor3 = K.A.INK, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(math.floor(s * 1.35), 2), Rotation = -45, ZIndex = 3 }, hb)
			T.new("UIStroke", { Color = Color3.new(1, 1, 1), Thickness = 1, Transparency = 0.3 }, sl)
		end
	end
end
-- the line's score part ('<font color="#hex">2</font> – <font color="#hex">1</font>') into each side's colour and wins
local function sides(rich: string): { any }
	local out = {}
	for hex, n in string.gmatch(rich, '<font color="#(%x%x%x%x%x%x)">(%d+)</font>') do
		local ok, c = pcall(Color3.fromHex, hex)
		table.insert(out, { c = if ok then c else Color3.new(1, 1, 1), n = n })
	end
	return out
end
local function showTiles(parts: { string }): boolean
	local list = sides(parts[3] or "")
	if #list < 2 then return false end
	for i, x in list do
		local t = tileFor(i)
		t.f.Visible = true
		t.f.BackgroundColor3 = x.c
		t.set(x.n)
		drawHeads(t, i)
	end
	for i = #list + 1, #tileList do tileList[i].f.Visible = false end
	-- (round 6: heads on every side or on none: bots and stand-ins have no head, and one side's heads alone read lopsided)
	local every = true
	for i = 1, #list do if #tileFor(i).heads:GetChildren() <= 1 then every = false end end
	for i = 1, #list do tileFor(i).heads.Visible = every end
	do -- (round 9: your side marked: a short bone bar under its tile)
		local mine = me:GetAttribute("Team")
		for i = 1, #list do
			local f = tileFor(i).f
			local bar = f:FindFirstChild("Mine") :: Frame?
			if not bar then
				bar = T.new("Frame", { Name = "Mine", BackgroundColor3 = K.A.INK, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -6), Size = UDim2.new(0.34, 0, 0, 3) }, f) :: any -- (round 10: ink; the final push: inside the tile under the number, clear of the round pill)
			end
			(bar :: Frame).Visible = mine == i
		end
	end
	local rd = parts[2] or ""
	tabRound.Text = string.upper(rd)
	tabClock.Text = parts[4] or ""
	tabClock.Visible = tabClock.Text ~= ""
	tiles.Visible = me:GetAttribute("BoardOpen") ~= true -- (the Tab board has its own score: no second one behind it)
	return true
end
local scoreMode = scoreCell(1, "Mode", 14, T.MUTED, T.FONT_BOLD, 156)
local scoreNum = scoreCell(3, "Wins", 28, T.TEXT, T.FONT_HEAVY, 0)
scoreNum.RichText = true; scoreNum.AutomaticSize = Enum.AutomaticSize.X
T.new("UIPadding", { PaddingLeft = UDim.new(0, 26), PaddingRight = UDim.new(0, 26) }, scoreNum)
local scoreClock = scoreCell(5, "Clock", 18, T.TEXT, T.FONT_BOLD, 156)
local lastScore = "" -- (the end screen shows it under the result)
local topRaw = ""
-- the top line in the hub (where you are) and in a match (mode, round, score, clock): RichText. a where-you-are line
-- ("HUB · weapons away · ...") gets its place in white and the rest quieter; a match's line ("MODE · ROUND n ·
-- score · clock", Matches.hudText + Arsenal's clock) is laid out as the scoreboard
function H.top(text: string)
	text = Settings.cbText(text) -- (the team colours, colour-blind safe if Settings > HUD says so)
	if topRaw == text then return end
	topRaw = text
	local parts = if string.find(text, "<font", 1, true) then string.split(text, " · ") else nil
	if parts and #parts >= 3 then
		scoreMode.Text = parts[1] .. "    " .. parts[2]
		scoreNum.Text = parts[3]; lastScore = parts[3]
		scoreClock.Text = parts[4] or ""
		local okT, tiled = pcall(showTiles, parts)
		score.Visible = not (okT and tiled); top.Visible = false; topTok += 1
		if not (okT and tiled) then tiles.Visible = false end
		return
	end
	score.Visible = false
	tiles.Visible = false
	local cut = string.find(text, " · ", 1, true)
	if cut and not parts then
		top.Text = ('%s<font color="%s">    %s</font>'):format(string.sub(text, 1, cut - 1), T.hex(T.MUTED), string.sub(text, cut + #" · "))
	else
		top.Text = text
	end
	flashTop()
end
function H.round(target: number, left: number, myKills: number)
	local m, s = math.floor(math.max(0, left) / 60), math.floor(math.max(0, left)) % 60
	H.top(("first to %d · %d:%02d · you %d"):format(target, m, s, myKills))
end

-- ---------------------------------------------------------------- kill feed (top right, 6 lines, 7 s)
local feed = Instance.new("Frame")
feed.Name = "Feed"; feed.BackgroundTransparency = 1; feed.AnchorPoint = Vector2.new(1, 0); feed.Position = UDim2.new(1, -40, 0, 66) -- (4 Dec 2026: under the coins and tickets bar, HubTopBar, which it ran over in the hub and training)
feed.Size = UDim2.fromOffset(520, 6 * 31); feed.Parent = hud
local fl = Instance.new("UIListLayout"); fl.HorizontalAlignment = Enum.HorizontalAlignment.Right; fl.Padding = UDim.new(0, 4)
fl.SortOrder = Enum.SortOrder.LayoutOrder; fl.Parent = feed
local feedN = 0
-- a line: who  | weapon  who (your own name in amber). the weapon's colour is the small chip before its name. mk: the
-- kill's marks (4 Dec 2026: NO SCOPE / AIRBORNE icons after the weapon, then the distance: KillMarks)
function H.feed(killer: string?, wid: string, victim: string, suffix: string?, mk: any?)
	if Settings.get("hud.feed") == false then return end -- (Settings > HUD: KILL FEED)
	feedN += 1
	local it = Items.list[wid]
	local w: any = Weapons.list[wid] or (if it then { name = it.name, color = it.feed or it.color } else nil)
	local function mine(name: string): boolean return name == me.DisplayName or name == me.Name end
	-- (A: a dark backing, a lighter one on a line with you in it; names in their side's colour in a match)
	local you = (killer ~= nil and mine(killer)) or mine(victim)
	local row = T.new("Frame", {
		Name = "Line", LayoutOrder = feedN, BackgroundColor3 = if you then Color3.fromRGB(72, 74, 80) else Color3.fromRGB(20, 20, 24),
		BackgroundTransparency = if you then 0.08 else 0.38, BorderSizePixel = 0,
		AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, 27),
	})
	T.corner(row, 2)
	T.new("UIPadding", { PaddingLeft = UDim.new(0, 11), PaddingRight = UDim.new(0, 11) }, row)
	T.new("UIListLayout", {
		FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, 8),
		SortOrder = Enum.SortOrder.LayoutOrder,
	}, row)
	local function cell(order: number, text: string, color: Color3, font: Font, size: number?)
		local l = T.text(row, "Cell", text, size or 14, color, font)
		l.LayoutOrder = order; l.AutomaticSize = Enum.AutomaticSize.X; l.Size = UDim2.fromOffset(0, 27)
	end
	-- a name's colour: its side's in a match (the Team attribute of the player by that name), else white
	local function sideColor(name: string): Color3
		if me:GetAttribute("Zone") ~= "match" then return K.A.WORLD end
		for _, p in game:GetService("Players"):GetPlayers() do
			if p.DisplayName == name or p.Name == name then
				local t = p:GetAttribute("Team")
				if type(t) == "number" then
					local ok, c = pcall(TeamColors.color, t)
					if ok and typeof(c) == "Color3" then return c end
				end
				return K.A.WORLD
			end
		end
		return K.A.WORLD
	end
	if killer then cell(1, killer, sideColor(killer), T.FONT_HEAVY) end
	if w then cell(3, w.name, Color3.fromRGB(214, 214, 214), T.FONT_BOLD, 12) end
	if mk then pcall(function() (require(script.Parent:WaitForChild("KillMarks")) :: any).row(row, mk, 18, 12, 4, Color3.fromRGB(214, 214, 214)) end) end
	cell(10, victim, sideColor(victim), T.FONT_HEAVY)
	if suffix then cell(11, suffix, Color3.fromRGB(214, 214, 214), T.FONT_BOLD, 12) end
	row.Parent = feed
	local lines = {}
	for _, c in feed:GetChildren() do if c:IsA("Frame") then table.insert(lines, c) end end
	table.sort(lines, function(a, b) return a.LayoutOrder < b.LayoutOrder end)
	while #lines > 6 do (table.remove(lines, 1) :: Frame):Destroy() end
	task.delay(7, function() if row.Parent then row:Destroy() end end)
end

-- ---------------------------------------------------------------- death line
-- a band across the middle with a red bar at its left end: who got you in big white letters, how in small grey ones
local deathText = T.new("TextLabel", {
	Name = "Death", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.58), Size = UDim2.fromOffset(0, 52),
	AutomaticSize = Enum.AutomaticSize.X, BackgroundColor3 = T.BG, BackgroundTransparency = 0.14, BorderSizePixel = 0,
	FontFace = T.FONT_BOLD, TextSize = 22, TextColor3 = T.TEXT, RichText = true, Text = "", Visible = false,
}, hud)
T.corner(deathText); T.edge(deathText)
T.new("UIPadding", { PaddingLeft = UDim.new(0, 30), PaddingRight = UDim.new(0, 26) }, deathText)
T.corner(T.new("Frame", { Name = "Bar", BorderSizePixel = 0, BackgroundColor3 = T.DANGER, Position = UDim2.new(0, -18, 0.5, -13), Size = UDim2.fromOffset(3, 26) }, deathText), 2)
local function esc(s: string): string return (s:gsub("&", "&amp;"):gsub("<", "&lt;"):gsub(">", "&gt;")) end
function H.dead(text: string?)
	deathText.Visible = text ~= nil
	if not text then deathText.Text = ""; return end
	-- the words are Arsenal's and are not changed: "killed by NAME  (WEAPON)", "NAME knocked you off the map  (WEAPON)"
	local function quiet(s: string): string return ('<font color="%s" size="15">%s</font>'):format(T.hex(T.MUTED), esc(s)) end
	local who, wpn = string.match(text, "^killed by (.-)  %((.+)%)$")
	if who then deathText.Text = quiet("killed by") .. "   " .. esc(who) .. "   " .. quiet(wpn); return end
	local who2, how, wpn2 = string.match(text, "^(.-) (knocked you off the map)  %((.+)%)$")
	if who2 then deathText.Text = esc(who2) .. "   " .. quiet(how) .. "   " .. quiet(wpn2); return end
	deathText.Text = esc(text)
end

-- ---------------------------------------------------------------- end screen
-- a dimmed screen and one card: who won, the board as a table (place, player, kills, deaths; your row marked), what's next
local endShadow = T.new("Frame", { Name = "EndScrim", BackgroundColor3 = BLACK, BackgroundTransparency = 1, BorderSizePixel = 0, Size = UDim2.fromScale(1, 1), Visible = false, ZIndex = 4 }, hud)
local endPanel = T.new("Frame", {
	Name = "End", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(500, 420),
	BackgroundColor3 = T.BG, BackgroundTransparency = 0.05, BorderSizePixel = 0, Visible = false, ZIndex = 5,
}, hud)
T.corner(endPanel, 8); T.edge(endPanel)
local endScale = T.new("UIScale", {}, endPanel)
local MID = Enum.TextXAlignment.Center
local endKicker = T.text(endPanel, "Kicker", "MATCH OVER", 12, T.MUTED, T.FONT_BOLD, MID)
at(endKicker, UDim2.fromOffset(28, 24), UDim2.new(1, -56, 0, 14))
-- (a match the owner used dev powers in counts for nothing, OwnerDev.server: a small quiet tag says so; MatchDev on you)
local endDev = T.text(endPanel, "DevTag", "DEV", 11, T.DIM, T.FONT_BOLD, Enum.TextXAlignment.Right)
at(endDev, UDim2.new(1, -78, 0, 22), UDim2.fromOffset(50, 14))
endDev.Visible = false
local endTitle = T.text(endPanel, "Title", "", 40, T.TEXT, T.FONT_TITLE, MID)
at(endTitle, UDim2.fromOffset(28, 44), UDim2.new(1, -56, 0, 48))
endTitle.TextScaled = true
T.new("UITextSizeConstraint", { MaxTextSize = 40, MinTextSize = 14 }, endTitle)
-- the final score under the result, each team's wins in its colour (H.top keeps it from the match line)
local endScore = T.text(endPanel, "Score", "", 26, T.TEXT, T.FONT_HEAVY, MID)
at(endScore, UDim2.fromOffset(28, 96), UDim2.new(1, -56, 0, 30))
endScore.RichText = true
local endRule = T.new("Frame", { Name = "Rule", BorderSizePixel = 0, BackgroundColor3 = T.ACCENT, AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 136), Size = UDim2.fromOffset(44, 3) }, endPanel)
-- one row of the board (the heading uses it too): place, player, kills, deaths
local function cells(parent: Instance, texts: { string }, size: number, color: Color3, font: Font, nameColor: Color3?)
	local L, R = Enum.TextXAlignment.Left, Enum.TextXAlignment.Right
	for i, s in { { 14, 26, L }, { 44, 214, L }, { 262, 76, R }, { 346, 86, R } } :: { { any } } do
		local l = T.text(parent, "Cell" .. i, texts[i], size, if i == 2 and nameColor then nameColor else color, font, s[3])
		at(l, UDim2.fromOffset(s[1], 0), UDim2.new(0, s[2], 1, 0))
		l.TextTruncate = Enum.TextTruncate.AtEnd
	end
end
local endHead = T.new("Frame", { Name = "Head", BackgroundTransparency = 1, Position = UDim2.fromOffset(28, 156), Size = UDim2.new(1, -56, 0, 20) }, endPanel)
cells(endHead, { "#", "PLAYER", "KILLS", "DEATHS" }, 11, T.MUTED, T.FONT_BOLD)
local endList = T.new("Frame", { Name = "Board", BackgroundTransparency = 1, Position = UDim2.fromOffset(28, 180), Size = UDim2.new(1, -56, 0, 8 * 40) }, endPanel)
T.new("UIListLayout", { Padding = UDim.new(0, 2), SortOrder = Enum.SortOrder.LayoutOrder }, endList)
local endNext = T.text(endPanel, "Next", "", 14, T.MUTED, T.FONT, Enum.TextXAlignment.Center)
at(endNext, UDim2.new(0, 28, 1, -50), UDim2.new(1, -56, 0, 18))
-- the wait for what's next, as a thin bar that drains
local endTrack = T.new("Frame", { Name = "Wait", BorderSizePixel = 0, BackgroundColor3 = T.TRACK, Position = UDim2.new(0, 28, 1, -22), Size = UDim2.new(1, -56, 0, 3) }, endPanel)
T.corner(endTrack, 2)
local endFill = T.new("Frame", { Name = "Fill", BorderSizePixel = 0, BackgroundColor3 = T.MUTED, Size = UDim2.fromScale(1, 1) }, endTrack)
T.corner(endFill, 2)
local endTok = 0
function H.endScreen(winner: string?, iWon: boolean, board: { { any } }, nextIn: number, nextLabel: string?)
	endTok += 1
	local my = endTok
	for _, c in endList:GetChildren() do if c:IsA("Frame") then c:Destroy() end end
	endTitle.Text = if iWon then "YOU WIN" elseif winner then string.upper(winner .. " wins") else "NOBODY WINS"
	endTitle.TextColor3 = if iWon then T.ACCENT else T.TEXT
	endScore.Text = lastScore
	endDev.Visible = me:GetAttribute("MatchDev") ~= nil
	endRule.BackgroundColor3 = if iWon then T.ACCENT else T.DIM
	local n = 0
	for i, r in board do
		if i > 8 then break end
		n += 1
		local mine = r[4] == me.UserId
		local row = T.new("Frame", {
			Name = "Row", LayoutOrder = i, BorderSizePixel = 0, BackgroundColor3 = if mine then T.CARD_HI else T.CARD,
			BackgroundTransparency = if mine then 0 else 0.4, Size = UDim2.new(1, 0, 0, 38),
		}, endList)
		T.corner(row, 4)
		if mine then
			T.corner(T.new("Frame", { Name = "Mine", BorderSizePixel = 0, BackgroundColor3 = T.ACCENT, Position = UDim2.fromOffset(0, 9), Size = UDim2.fromOffset(3, 20) }, row), 2)
		end
		cells(row, { tostring(i), tostring(r[1]), tostring(r[2]), tostring(r[3]) }, 15, if mine then T.TEXT else T.MUTED, T.FONT_BOLD, if mine then T.ACCENT else T.TEXT)
	end
	endPanel.Size = UDim2.fromOffset(500, 180 + math.max(n, 1) * 40 + 70)
	endFill.Size = UDim2.fromScale(1, 1); T.tween(endFill, nextIn, { Size = UDim2.fromScale(0, 1) }, Enum.EasingStyle.Linear)
	endPanel.Visible = true; endShadow.Visible = true
	endShadow.BackgroundTransparency = 1; T.tween(endShadow, 0.2, { BackgroundTransparency = 0.5 })
	endScale.Scale = 0.96; T.tween(endScale, 0.16, { Scale = 1 })
	task.spawn(function()
		local t0 = os.clock()
		while my == endTok and os.clock() - t0 < nextIn do
			endNext.Text = (nextLabel or "next round in %d"):format(math.ceil(nextIn - (os.clock() - t0)))
			task.wait(0.25)
		end
		if my == endTok then endPanel.Visible = false; endShadow.Visible = false end
	end)
end
function H.hideEnd() endTok += 1; endPanel.Visible = false; endShadow.Visible = false end

-- the per-frame bits
-- the scopes (a scoped gun hides itself behind them: Arsenal). Both black the screen outside a round lens with a soft
-- edge, like looking down a tube (Rivals' and Valorant's snipers: the lens nearly the screen's height, the gun gone).
-- the Sniper's ("full"): a lens 96% of the screen's height and a duplex reticle, thin lines through the middle and thick
-- posts from the rim. the Second Opinion's ("short", the marksman's): a lens 88% high and its own reticle, a red dot
-- with short side lines and a post from below. (16 Nov 2026, owner: "aim down sights should look like the rivals
-- ones", "scopes look bad for the non snipers", later "reference rivals aim down sights and valorant ones".) the black
-- is one ring's very thick outline; the soft edge is a few fainter rings inside it
local scope = Instance.new("Frame")
scope.Name = "Scope"; scope.BackgroundTransparency = 1; scope.Size = UDim2.fromScale(1, 1); scope.Visible = false; scope.ZIndex = 0
scope.ClipsDescendants = true
scope.Parent = gui
local lens = Instance.new("Frame")
lens.Name = "Lens"; lens.AnchorPoint = Vector2.new(0.5, 0.5); lens.Position = UDim2.fromScale(0.5, 0.5)
lens.SizeConstraint = Enum.SizeConstraint.RelativeYY; lens.Size = UDim2.fromScale(0.96, 0.96); lens.BackgroundTransparency = 1
lens.ZIndex = 0 -- (under the panels: HP, ammo and the top line stay readable through the black)
local lensCorner = Instance.new("UICorner"); lensCorner.CornerRadius = UDim.new(0.5, 0); lensCorner.Parent = lens
local lensRim = Instance.new("UIStroke"); lensRim.Thickness = 2400; lensRim.Color = Color3.new(0, 0, 0); lensRim.Parent = lens
lens.Parent = scope
-- a reticle piece: a black bar (or a red dot) in the lens, placed by its anchor, position and size (lens scale + px)
local function bar(parent: Instance, anchor: Vector2, pos: UDim2, size: UDim2, color: Color3?)
	local f = Instance.new("Frame")
	f.BorderSizePixel = 0; f.BackgroundColor3 = color or Color3.new(0, 0, 0); f.AnchorPoint = anchor
	f.Position = pos; f.Size = size; f.ZIndex = 0; f.Parent = parent
	return f
end
local function reticle(name: string): Frame
	local r = Instance.new("Frame")
	r.Name = name; r.BackgroundTransparency = 1; r.Size = UDim2.fromScale(1, 1); r.ZIndex = 0; r.Visible = false; r.Parent = lens
	return r
end
local MID = Vector2.new(0.5, 0.5)
-- the Sniper's: the real bolt rifle's reticle (12 Dec 2026, the owner: "base it off actual aimdown sights"; the AWM /
-- L115A3's Schmidt & Bender P4): thin lines right across, thick posts from the rim on the left, right and top (ending
-- a fifth of the lens from the middle), no post below; short ticks either side of the middle and down the lower line
-- for holding under. no digits
local duplex = reticle("Duplex")
bar(duplex, MID, UDim2.fromScale(0.5, 0.5), UDim2.new(1, 0, 0, 2))
bar(duplex, MID, UDim2.fromScale(0.5, 0.5), UDim2.new(0, 2, 1, 0))
bar(duplex, Vector2.new(0, 0.5), UDim2.fromScale(0, 0.5), UDim2.new(0.3, 0, 0, 6))
bar(duplex, Vector2.new(1, 0.5), UDim2.fromScale(1, 0.5), UDim2.new(0.3, 0, 0, 6))
bar(duplex, Vector2.new(0.5, 0), UDim2.fromScale(0.5, 0), UDim2.new(0, 6, 0.3, 0))
do
	for i = 1, 6 do -- (across: a tick every 2.5% of the lens, inside the posts' gap)
		local h = if i % 2 == 0 then 14 else 9
		bar(duplex, MID, UDim2.fromScale(0.5 - i * 0.025, 0.5), UDim2.new(0, 2, 0, h))
		bar(duplex, MID, UDim2.fromScale(0.5 + i * 0.025, 0.5), UDim2.new(0, 2, 0, h))
	end
	for i = 1, 12 do -- (down: hold-under ticks, every second one longer)
		bar(duplex, MID, UDim2.fromScale(0.5, 0.5 + i * 0.025), UDim2.new(0, if i % 2 == 0 then 16 else 10, 0, 2))
	end
end
-- the Marksman Rifle's (the scythe's rifle form shares it): the real SVD's PSO-1 (12 Dec 2026, the owner: "base it off
-- actual aimdown sights"), its lit aim chevron in red with the tip on the middle, three small chevrons under it for
-- holding over far away, a mil scale either side with a gap round the chevrons, a line up from below, and the range
-- curve over its base line low on the left. no digits
local marks = reticle("Marksman")
do
	local function chevron(y: number, len: number, color: Color3?) -- (a "^" with its tip at (0.5, y), legs 35 degrees out)
		local dx, dy = math.sin(math.rad(35)) * len / 2, math.cos(math.rad(35)) * len / 2
		bar(marks, MID, UDim2.fromScale(0.5 - dx, y + dy), UDim2.new(0, 2, len, 0), color).Rotation = 35
		bar(marks, MID, UDim2.fromScale(0.5 + dx, y + dy), UDim2.new(0, 2, len, 0), color).Rotation = -35
	end
	chevron(0.5, 0.034, Color3.fromRGB(255, 52, 52))
	for i = 1, 3 do chevron(0.5 + 0.022 + i * 0.016, 0.016) end
	local MIL = 0.0095 -- (the PSO-1 sees 6 degrees: about 105 mils across the lens)
	local sy = 0.5 + 0.026
	bar(marks, Vector2.new(1, 0.5), UDim2.fromScale(0.5 - 0.03, sy), UDim2.new(10 * MIL - 0.03 + MIL, 0, 0, 2))
	bar(marks, Vector2.new(0, 0.5), UDim2.fromScale(0.5 + 0.03, sy), UDim2.new(10 * MIL - 0.03 + MIL, 0, 0, 2))
	for i = 4, 11 do
		local h = if i % 5 == 0 then 12 else 6
		bar(marks, Vector2.new(0.5, 1), UDim2.fromScale(0.5 - i * MIL, sy), UDim2.new(0, 2, 0, h))
		bar(marks, Vector2.new(0.5, 1), UDim2.fromScale(0.5 + i * MIL, sy), UDim2.new(0, 2, 0, h))
	end
	bar(marks, Vector2.new(0.5, 0), UDim2.fromScale(0.5, 0.5 + 0.1), UDim2.new(0, 2, 0.4, 0))
	local bx0, bx1, by = 0.5 - 0.3, 0.5 - 0.12, 0.5 + 0.2 -- (the range finder: a base line, a curve rising to the right)
	bar(marks, Vector2.new(0, 0.5), UDim2.fromScale(bx0, by), UDim2.new(bx1 - bx0, 0, 0, 2))
	bar(marks, Vector2.new(0.5, 1), UDim2.fromScale(bx1, by), UDim2.new(0, 2, 0, 10))
	for i = 0, 10 do
		local t = i / 10
		bar(marks, MID, UDim2.fromScale(bx0 + (bx1 - bx0) * t, by - 0.012 - 0.07 * t ^ 1.7), UDim2.new(0, 3, 0, 3))
	end
end
-- the soft edge: rings just inside the lens's rim, darkest at the rim (their width follows the lens's size on screen)
local SOFT = { 0.25, 0.45, 0.62, 0.76, 0.87, 0.94 } -- transparency, rim inward
local softRings = {}
for i, tr in SOFT do
	local r = Instance.new("Frame")
	r.Name = "Soft" .. i; r.BackgroundTransparency = 1; r.AnchorPoint = Vector2.new(0.5, 0.5); r.Position = UDim2.fromScale(0.5, 0.5)
	r.ZIndex = 0
	local c = Instance.new("UICorner"); c.CornerRadius = UDim.new(0.5, 0); c.Parent = r
	local st = Instance.new("UIStroke"); st.Color = Color3.new(0, 0, 0); st.Transparency = tr; st.Parent = r
	r.Parent = lens
	table.insert(softRings, { frame = r, stroke = st, i = i })
end
local function softFit()
	local d = lens.AbsoluteSize.Y
	local w = math.max(1, d * 0.012) -- each ring about 1.2% of the lens across
	for _, r in softRings do
		local inset = (r.i - 0.5) * w * 2
		r.frame.Size = UDim2.new(1, -inset, 1, -inset)
		r.stroke.Thickness = w
	end
end
lens:GetPropertyChangedSignal("AbsoluteSize"):Connect(softFit)
softFit()
local scopeKind = ""
-- (17 Dec 2026, from the owner's clip: the scope opens like an iris as it comes up, the lens from half its size to full in
-- 0.14 s, where it used to be there all at once. the reticle's middle is on the target from the first frame, so a
-- quick-scope loses nothing; coming down is at once, as before)
local opening: Tween? = nil
function H.scope(on: boolean, kind: string?)
	local came = on and not scope.Visible
	if scope.Visible ~= on then scope.Visible = on end
	kind = kind or "full"
	local full = if kind == "short" then 0.88 else 0.96 -- (the lens open, a share of the screen's height)
	if on and kind ~= scopeKind then
		scopeKind = kind
		local short = kind == "short"
		duplex.Visible = not short
		marks.Visible = short
		if not came then lens.Size = UDim2.fromScale(full, full) end
	end
	if came then
		if opening then opening:Cancel() end
		lens.Size = UDim2.fromScale(full * 0.5, full * 0.5)
		local tw = TweenService:Create(lens, TweenInfo.new(0.14, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = UDim2.fromScale(full, full) })
		opening = tw
		tw:Play()
	end
end

-- wid = the weapon in hand, spread = its spread now (radians: Arsenal's own number), for the look speed (Settings.live,
-- SettingsApply) and a crosshair that shows the spread
function H.step(dt: number, aim: number, scopeHide: boolean, wid: string?, spread: number?)
	local L = Settings.live
	L.aim = aim; L.scoped = scopeHide; L.wid = wid or ""; L.spread = spread or 0
	hurtA = math.max(0, hurtA - dt * 0.9)
	local rim = math.max(hurtA, lowA)
	for _, r in rims do r.BackgroundTransparency = 1 - rim end
	-- (no crosshair through the scope, over the end screen, under the settings panel, or in a hub mini-game: at a
	-- table, the cabinet or the boxing ring it sat over the hands and the board. MiniGames.server sets MiniGame)
	local shown = not scopeHide and not endPanel.Visible and me:GetAttribute("SettingsOpen") ~= true
		and me:GetAttribute("MiniGame") == nil
	cross.Visible = shown
	-- aiming down a gun's sights: the sights mark the middle and the crosshair goes (Rivals, Valorant); a dot sight
	-- (Viewmodel's AimSight: the Redline) shows its red dot; a gun with no sights keeps a faint crosshair
	local kind = me:GetAttribute("AimSight")
	local sighted = kind == "iron" or kind == "dot"
	local fade = if sighted then math.clamp((aim - 0.45) / 0.4, 0, 1) else aim * 0.6
	if shown then
		local o = XH.opts()
		if not o.hideAim then fade = 0 end -- (Settings: HIDE WHILE AIMING off keeps it up)
		-- (the weapon in hand's reticle, Settings > CROSSHAIR > WEAPON RETICLES, from its own numbers; else the player's own
		-- crosshair, its gap opening with the spread when DYNAMIC is on. Crosshair.luau)
		XH.drawFor(cross, o, fade, wid, spread or 0, workspace.CurrentCamera)
		cross.Visible = me:GetAttribute("BoardOpen") ~= true -- (27 Nov: not over the Tab board)
	end
	local d = if kind == "dot" and shown then math.clamp((aim - 0.6) / 0.3, 0, 1) else 0
	redDot.Visible = d > 0
	redDot.BackgroundTransparency = 1 - d
	redGlow.Transparency = 1 - d * 0.45
end

-- the controls line (bottom right) for step 2
-- (waited for: Hud.luau may make its gui after this module loads. on 16 Nov a test found the line still in Hud's
-- default words because it wasn't there yet)
task.spawn(function()
local keysHint = gui.Parent and (gui.Parent :: Instance):WaitForChild("JankfireHud", 30)
local hint = keysHint and keysHint:WaitForChild("Keys", 10) :: TextLabel?
if hint then
	-- keys 1 2 3 follow your loadout (Loadout.luau sets it on every arm; L opens the loadout screen)
	local lp = game:GetService("Players").LocalPlayer
	local WL = require(game:GetService("ReplicatedStorage"):WaitForChild("Jankfire"):WaitForChild("Weapons")).list
	local function keysLine()
		local s = lp:GetAttribute("Loadout")
		local ids = if type(s) == "string" then string.split(s, ",") else { "redline", "marbles", "katana" }
		local parts = {}
		-- (each key in white, what it does in grey)
		local function key(k: string, what: string) table.insert(parts, ('<font color="%s"><b>%s</b></font> %s'):format(T.hex(T.TEXT), k, what)) end
		local B0 = require(script.Parent:WaitForChild("Binds")) :: any -- (the keys as the player bound them: Settings > KEYBINDS)
		-- (a controller in your hands: its buttons, and an action with none is left out. Pad.luau)
		local pm = script.Parent:FindFirstChild("Pad")
		local okP, P = false, nil :: any
		if pm then okP, P = pcall(require, pm) end
		local pad = okP and P.on()
		local B = { label = function(id: string): string
			if not pad then return B0.label(id) end
			local b = P.button(id)
			return if b ~= "" then P.short(b) else ""
		end }
		local function key2(k: string, what: string) if k ~= "" and k ~= "hold " then key(k, what) end end
		if pad then key2(B.label("next"), "next weapon"); key2(B.label("slot3"), "melee") else
			for i, id in ids do key(B.label("slot" .. i), if WL[id] then WL[id].name else id) end
		end
		local item = Items.list[lp:GetAttribute("Item") :: any]
		if item and item.live then key2(B.label("item"), string.lower(item.name)) end
		for _, p in { { B.label("loadout"), "loadout" }, { B.label("fire"), "fire" }, { B.label("aim"), "aim / parry" }, { B.label("reload"), "reload" }, { B.label("sprint"), "run" },
			{ B.label("crouch"), "slide" }, { if lp:GetAttribute("NoGrapple") == true then "" else "hold " .. B.label("grapple"), "grapple" }, { B.label("camera"), "camera" }, { "hold " .. B.label("keys"), "show keys" } } do
			key2(p[1], p[2])
		end
		local line = hint :: TextLabel
		line.Text = table.concat(parts, "     ")
	end
	keysLine()
	lp:GetAttributeChangedSignal("Loadout"):Connect(keysLine)
	lp:GetAttributeChangedSignal("Item"):Connect(keysLine)
	lp:GetAttributeChangedSignal("NoGrapple"):Connect(keysLine) -- (3 Dec 2026: zombies and HOUSE HUNT have no grapple)
	Settings.onAny(function(k: string) if string.sub(k, 1, 5) == "bind." then keysLine() end end)
	task.spawn(function() -- (and when a controller is picked up or put down)
		local okP, P = pcall(require, script.Parent:WaitForChild("Pad", 10))
		if okP and type(P) == "table" and P.changed then P.changed.Event:Connect(keysLine) end
	end)
end
end)

return H
