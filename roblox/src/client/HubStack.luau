--!strict
-- the hub's menu stack on the left, top to bottom: PLAY, QUESTS, PARTY, PROFILE, SHOP, LOADOUT (owner, 18 Nov: "M play
-- should be at the top of the menus on the left in the main hub"). each button's own script asks here for its spot, so
-- the order lives in one place. design pixels in the HUD's scaled frame, from the bottom left; the stack ends just over
-- the health plate (FightHud, y -88). a phone (TouchControls: the same stack on the right) and a controller (PadNav: top
-- to bottom by position) follow these positions, so they need nothing of their own
-- 27 Nov 2026, the owner's pick from the ui-mocks sheet: the hub menu is direction A PLATE (UiKit.luau). PLAY is the one
-- ink block with the stencil slit through the word; under it the main four (QUESTS, PARTY, LOADOUT, SHOP) as white words
-- straight on the world, then the two smaller ones (HUBS, PROFILE). each button's script calls HubStack.style once, after
-- it is made: the look lives here, next to the order
local HubStack = {}

HubStack.ORDER = { "Play", "Quests", "Party", "Loadout", "Shop", "Hubs", "Profile" } -- (Hubs: travel between the hubs, HubTravelUI, 20 Nov)
HubStack.HEIGHT = { Play = 84, Hubs = 28, Profile = 28 } :: { [string]: number } -- (the rest 34)
HubStack.WIDTH = { Play = 300 } :: { [string]: number } -- (the rest 200)
HubStack.SMALL = { Hubs = true, Profile = true } :: { [string]: boolean } -- (the second, quieter group)
HubStack.GAP_AFTER = { Play = 14, Shop = 12 } :: { [string]: number } -- (the rest 2)
local X, PLAY_X, BOTTOM, GAP, H = 46, 16, -40, 2, 34

-- ---------------------------------------------------------------- the owner's dock (28-29 Nov 2026): HubLook
-- the hub's menu is one row of round icon buttons at the bottom, on a computer and a phone alike (the owner: "We also
-- only really need the button icons, the left ones aren't needed anymore!!"), in the mock's order with the big glowing
-- PLAY in the middle. each button is made once by its own script, so its own script still drives it (its key, its click,
-- when it shows); HubStack only places and draws it. the dock shows in the hub (THE HOUSE counts as hub): in a fight
-- zone (training) it would sit on the HUD, and the menus' keys still open them there
local Look = require(script.Parent:WaitForChild("HubLook"))
HubStack.DOCK_ORDER = { "Loadout", "Shop", "Quests", "Play", "Party", "Hubs", "Profile" }
-- the owner's slanted backplates (5:4): a tile's width and height, PLAY's, the gap, the feet over the screen's bottom.
-- a phone's are smaller so the row clears the stick at the left and JUMP / SLIDE / GRAPPLE at the right on 780 points
local function dims(): (number, number, number, number, number, number)
	if Look.dock() then return 58, 46, 76, 61, 6, 26 end
	return 76, 61, 98, 78, 12, 38 -- (29 Nov: a touch bigger, the owner; 3 Dec: 8 higher, the words clear of the screen's edge)
end
local function dockSize(id: string): UDim2
	local tw, th, pw, ph = dims()
	return if id == "Play" then UDim2.fromOffset(pw, ph) else UDim2.fromOffset(tw, th)
end
local function dockPos(id: string): UDim2
	-- (centred; every tile's foot `foot` over the screen's bottom, its word under it)
	local tw, th, pw, ph, gap, foot = dims()
	local total = (#HubStack.DOCK_ORDER - 1) * tw + pw + (#HubStack.DOCK_ORDER - 1) * gap
	local x = -total / 2
	for _, n in HubStack.DOCK_ORDER do
		local w = if n == "Play" then pw else tw
		local h = if n == "Play" then ph else th
		if n == id then return UDim2.new(0.5, x, 1, -foot - h) end
		x += w + gap
	end
	return UDim2.new(0.5, 0, 1, -foot - th)
end

function HubStack.pos(id: string): UDim2
	if Look.ready() then return dockPos(id) end
	local y = BOTTOM
	for i = #HubStack.ORDER, 1, -1 do
		local n = HubStack.ORDER[i]
		y -= HubStack.HEIGHT[n] or H
		if n == id then return UDim2.new(0, if n == "Play" then PLAY_X else X, 1, y) end
		local above = HubStack.ORDER[i - 1]
		y -= if above then (HubStack.GAP_AFTER[above] or GAP) else GAP
	end
	return UDim2.new(0, X, 1, y)
end
function HubStack.size(id: string): UDim2
	if Look.ready() then return dockSize(id) end
	return UDim2.fromOffset(HubStack.WIDTH[id] or 200, HubStack.HEIGHT[id] or H)
end

-- the dock's look for one button: the owner's slanted plate (PLAY's purple and glowing), its icon, its word under it, live.
-- its key still works; its cap isn't drawn (the mock has none). under the pointer or a pad's selection the plate lights purple
local barStarted = false
local docked: { GuiObject } = {}

-- THE HOUSE's tuck (3 Dec 2026, the owner: "can you move the level bar to the bottom and have the icons disappear in
-- house hunt, and then have like a toggle to bring that back so it's not so messy"): in HOUSE HUNT's lobby the dock and
-- the top bar tuck behind one small button at the bottom left (tucked as you arrive); a tap brings them back (the button
-- purple, an X), another tucks them. the player attribute HubTuck: true tucked, false out, nil outside the house
-- (HubTopBar reads it too; a pad's VIEW brings them out, PadNav). the moves and the HOUSE HUNT timer aren't touched
local function tuckButton(me: Player): ScreenGui
	local gui = Instance.new("ScreenGui")
	gui.Name = "JankHubTuck"; gui.ResetOnSpawn = false; gui.IgnoreGuiInset = true; gui.DisplayOrder = 6; gui.Enabled = false
	gui.ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets
	local small = Look.dock()
	local w, h = if small then 50 else 62, if small then 40 else 50
	local b = Instance.new("ImageButton")
	b.Name = "Tuck"; b.BackgroundTransparency = 1; b.AutoButtonColor = false; b.Image = ""
	-- (its centre on the dock plates' centre line: the dock's feet 38 / 26 over the bottom, plates 61 / 46 tall)
	b.AnchorPoint = Vector2.new(0, 0.5); b.Position = UDim2.new(0, if small then 10 else 24, 1, if small then -(26 + 23) else -(38 + 30)); b.Size = UDim2.fromOffset(w, h)
	b:SetAttribute("HubLook", "dock") -- (in a pad's VIEW row, PadNav)
	b.Parent = gui
	local skin = Look.cell(b, "plate", { Name = "Skin", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1), ScaleType = Enum.ScaleType.Stretch })
	local icon = Look.cell(b, "grid", { Name = "Icon", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.55, 0.55), ZIndex = 2 })
	-- (3 Dec, live critics: a dark plate like the dock's, its icon saying what it does, and its word under it like theirs;
	-- PLAY stays the only purple button)
	local word = Instance.new("TextLabel")
	word.Name = "Label"; word.BackgroundTransparency = 1; word.FontFace = Look.ROUND; word.TextSize = if small then 12 else 14
	word.TextColor3 = Color3.new(1, 1, 1); word.AnchorPoint = Vector2.new(0.5, 0); word.Position = UDim2.new(0.5, 0, 1, 1); word.Size = UDim2.new(1.8, 0, 0, 21)
	word.TextYAlignment = Enum.TextYAlignment.Bottom; word.ZIndex = 2
	local wst = Instance.new("UIStroke"); wst.Color = Look.STROKE; wst.Thickness = 1.5; wst.Parent = word
	word.Parent = b
	local ring = Instance.new("ImageLabel")
	ring.Name = "SelectRing"; ring.BackgroundTransparency = 1; ring.ScaleType = Enum.ScaleType.Stretch
	ring.AnchorPoint = Vector2.new(0.5, 0.5); ring.Position = UDim2.fromScale(0.5, 0.5); ring.Size = UDim2.fromScale(Look.OUTLINE.X, Look.OUTLINE.Y)
	Look.setCell(ring, "outline")
	b.SelectionImageObject = ring
	local hover = false
	local function look()
		local out = me:GetAttribute("HubTuck") == false
		Look.setCell(skin, if hover then "plate_lit" else "plate")
		Look.setCell(icon, if out then "close" else "grid")
		word.Text = if out then "Hide" else "Menu"
		local k = if hover then 1.05 else 1
		skin.Size = UDim2.fromScale(k, k); icon.Size = UDim2.fromScale(0.55 * k, 0.55 * k)
	end
	b.MouseEnter:Connect(function() hover = true; look() end)
	b.MouseLeave:Connect(function() hover = false; look() end)
	b.SelectionGained:Connect(function() hover = true; look() end)
	b.SelectionLost:Connect(function() hover = false; look() end)
	b.Activated:Connect(function() me:SetAttribute("HubTuck", me:GetAttribute("HubTuck") ~= true) end)
	me:GetAttributeChangedSignal("HubTuck"):Connect(look)
	look()
	gui.Parent = me:WaitForChild("PlayerGui")
	return gui
end

local function dockStyle(face: TextButton, id: string, sized: GuiObject?)
	if not barStarted then -- (once, with the first button: the top bar, and the dock's zone watch)
		barStarted = true
		task.spawn(function()
			local ok, Bar = pcall(require, script.Parent:WaitForChild("HubTopBar"))
			if ok and type(Bar) == "table" then (Bar :: any).start() end
		end)
		local me = game:GetService("Players").LocalPlayer
		local tuck = tuckButton(me)
		game:GetService("RunService").Heartbeat:Connect(function()
			local z = me:GetAttribute("Zone")
			local hunt = me:GetAttribute("Hunt")
			-- (THE HOUSE: tucked as you arrive, nothing once you leave)
			if hunt ~= nil and me:GetAttribute("HubTuck") == nil then me:SetAttribute("HubTuck", true) end
			if hunt == nil and me:GetAttribute("HubTuck") ~= nil then me:SetAttribute("HubTuck", nil) end
			local lobby = hunt == "lobby"
			if tuck.Enabled ~= lobby then tuck.Enabled = lobby end
			local here = (z == nil or z == "hub") and me:GetAttribute("HubTuck") ~= true
			for _, b in docked do
				local holder = b.Parent
				if holder and holder:IsA("GuiObject") and holder.Visible ~= here then holder.Visible = here end
			end
		end)
	end
	local box = sized or face
	table.insert(docked, box)
	box.Size = dockSize(id)
	box.Position = dockPos(id)
	box:SetAttribute("HubLook", "dock")
	box:SetAttribute("Docked", true) -- (TouchControls leaves a docked button where it is in the hub)
	for _, c in face:GetChildren() do
		if c:IsA("UICorner") or c:IsA("UIStroke") then c:Destroy() end
	end
	if sized then
		for _, c in sized:GetChildren() do
			if c:IsA("UICorner") or c:IsA("UIStroke") then c:Destroy() end
		end
		sized.BackgroundTransparency = 1
	end
	local key = face:FindFirstChild("Key") :: GuiObject?
	if key then
		key.Visible = false
		key:GetPropertyChangedSignal("Visible"):Connect(function() if key.Visible then key.Visible = false end end)
	end
	local pad = face:FindFirstChildOfClass("UIPadding")
	if pad then pad.PaddingLeft = UDim.new(0, 0) end
	face.AutoButtonColor = false
	face.BackgroundTransparency = 1
	face.TextTransparency = 1
	face.TextStrokeTransparency = 1
	local z = face.ZIndex
	local isPlay = id == "Play"
	-- (the dark plate; PLAY's purple one with its glow round it, drawn bigger than the button by the glow's margin)
	local skin = Look.cell(face, if isPlay then "plate_play" else "plate", { Name = "Skin", ZIndex = z, ScaleType = Enum.ScaleType.Stretch,
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = if isPlay then UDim2.fromScale(Look.PLAY_GLOW.X, Look.PLAY_GLOW.Y) else UDim2.fromScale(1, 1) })
	if Look.ICON[id] then
		-- (fitted into 70% of the tile each way: the owner scaled them up to their 29 Nov picture, then "Actually make the icons smaller a bit")
		Look.cell(face, Look.ICON[id], { Name = "Icon", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(if isPlay then 0.53 else 0.5, 0.5),
			Size = UDim2.fromScale(0.66, 0.66), ZIndex = z + 1 }) -- (3 Dec, round 2: inset a step more from the slanted edges; PLAY's triangle centred by eye)
	end
	if isPlay then
		-- (29 Nov 2026, the owner: "For the play can it have shine go across the button?" a white cut of the plate's own
		-- shape over the plate and its icon, seen only through a narrow slanted band (a UIGradient) that sweeps left to
		-- right every few seconds: the light stays on the plate, never on the glow round it)
		local shine = Look.cell(face, "shine", { Name = "Shine", ScaleType = Enum.ScaleType.Stretch, AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1), ZIndex = z + 2 })
		local g = Instance.new("UIGradient")
		g.Rotation = 18 -- (the band leans like the plate's sides)
		g.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.4, 1), NumberSequenceKeypoint.new(0.46, 0.62),
			NumberSequenceKeypoint.new(0.49, 0.3), NumberSequenceKeypoint.new(0.52, 0.62), NumberSequenceKeypoint.new(0.56, 1),
			NumberSequenceKeypoint.new(0.6, 1), NumberSequenceKeypoint.new(0.62, 0.7), NumberSequenceKeypoint.new(0.64, 1),
			NumberSequenceKeypoint.new(1, 1),
		})
		g.Offset = Vector2.new(-1, 0)
		g.Parent = shine
		local TS = game:GetService("TweenService")
		local sweep = TweenInfo.new(0.75, Enum.EasingStyle.Quad, Enum.EasingDirection.InOut)
		task.spawn(function()
			task.wait(1)
			while face.Parent do
				if face.Visible and (box.Parent == nil or not box.Parent:IsA("GuiObject") or (box.Parent :: GuiObject).Visible) then
					g.Offset = Vector2.new(-1, 0)
					local t = TS:Create(g, sweep, { Offset = Vector2.new(1, 0) })
					t:Play(); t.Completed:Wait()
				end
				task.wait(2.4)
			end
		end)
	end
	-- (its word under it, in the mock's round bold face with a dark edge)
	local w = Instance.new("TextLabel")
	w.Name = "Label"; w.BackgroundTransparency = 1; w.FontFace = Look.ROUND; w.Text = Look.DOCKWORD[id] or id
	w.TextSize = if isPlay then 18 else 14; w.TextColor3 = Color3.new(1, 1, 1)
	-- (round 2: every word on one baseline, PLAY's bigger word too; the kit's charcoal-purple edge)
	w.AnchorPoint = Vector2.new(0.5, 0); w.Position = UDim2.new(0.5, 0, 1, 1); w.Size = UDim2.new(1.8, 0, 0, 21); w.ZIndex = z + 1
	w.TextYAlignment = Enum.TextYAlignment.Bottom
	local st = Instance.new("UIStroke"); st.Color = Look.STROKE; st.Thickness = 1.5; st.Parent = w
	w.Parent = face
	if id == "Shop" then
		-- (29 Nov 2026: a live "!" while the shop has something new: the player attribute ShopNew, set and cleared by
		-- shop-gui's Deals.luau and ShopUI.open; nil while the save loads = no badge. Quests' "!" is QuestClient's)
		local me = game:GetService("Players").LocalPlayer
		local badge = Look.badge(face, 22, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, 2, 0, -8), ZIndex = z + 3 })
		local function news() badge.Visible = me:GetAttribute("ShopNew") == true end
		me:GetAttributeChangedSignal("ShopNew"):Connect(news)
		news()
	end
	-- lit: the purple plate (PLAY's is purple already), the plate and its icon a touch bigger round their centre (3 Dec,
	-- live critics: the whole button grew from its corner and its word dropped off the row)
	local skin0, icon = skin.Size, face:FindFirstChild("Icon") :: ImageLabel?
	local function lit(on: boolean)
		local k = if on then 1.05 else 1
		skin.Size = UDim2.fromScale(skin0.X.Scale * k, skin0.Y.Scale * k)
		if icon then icon.Size = UDim2.fromScale(0.66 * k, 0.66 * k) end
		if not isPlay then Look.setCell(skin, if on then "plate_lit" else "plate") end
	end
	-- (a pad's selection: the plate's own slanted ring, not Roblox's upright box)
	local ring = Instance.new("ImageLabel")
	ring.Name = "SelectRing"; ring.BackgroundTransparency = 1; ring.ScaleType = Enum.ScaleType.Stretch
	ring.AnchorPoint = Vector2.new(0.5, 0.5); ring.Position = UDim2.fromScale(0.5, 0.5); ring.Size = UDim2.fromScale(Look.OUTLINE.X, Look.OUTLINE.Y)
	Look.setCell(ring, "outline")
	face.SelectionImageObject = ring
	face.MouseEnter:Connect(function() lit(true) end)
	face.MouseLeave:Connect(function() lit(false) end)
	face.SelectionGained:Connect(function() lit(true) end)
	face.SelectionLost:Connect(function() lit(false) end)
end

-- the look of one button (A). `sized` is what carries the size when the face fills a holder (LoadoutUI's button)
function HubStack.style(face: TextButton, id: string, sized: GuiObject?)
	if Look.ready() then dockStyle(face, id, sized); return end -- (the owner's dock, once its art is uploaded)
	local T = require(script.Parent:WaitForChild("Theme")) :: any
	local K = require(script.Parent:WaitForChild("UiKit")) :: any
	local box = sized or face
	box.Size = HubStack.size(id)
	box.Position = HubStack.pos(id)
	for _, c in face:GetChildren() do
		if c:IsA("UICorner") or c:IsA("UIStroke") then c:Destroy() end
	end
	if sized then
		for _, c in sized:GetChildren() do
			if c:IsA("UIStroke") then c:Destroy() end
		end
	end
	face.AutoButtonColor = false
	local key = face:FindFirstChild("Key") :: Frame?
	local pad = face:FindFirstChildOfClass("UIPadding")
	-- a key cap in A's look: a small bone square, the letter in ink
	local function cap(k: Frame, s: number)
		k.BackgroundColor3 = K.A.BONE
		k.BackgroundTransparency = 0
		k.Size = UDim2.fromOffset(s, s)
		local st = k:FindFirstChildOfClass("UIStroke")
		if st then st.Enabled = false end
		local cr = k:FindFirstChildOfClass("UICorner")
		if cr then cr.CornerRadius = UDim.new(0, 4) end
		local l = k:FindFirstChild("Letter") :: TextLabel?
		if l then l.TextColor3 = K.A.INK; l.FontFace = T.FONT_HEAVY; l.TextSize = math.floor(s * 0.62) end
	end
	local alt = K.alt()
	if id == "Play" and alt then
		-- (the all-B alternative: a Butter slab, PLAY in Oswald, square)
		face.Text = ""
		face.BackgroundColor3 = K.B.BUTTER; face.BackgroundTransparency = 0
		if pad then pad.PaddingLeft = UDim.new(0, 0) end
		local w = K.text(face, "Word", "PLAY", 60, K.B.INK, K.COND)
		w.Position = UDim2.fromOffset(24, 8); w.Size = UDim2.new(1, -80, 1, -16)
		if key then
			cap(key, 24)
			key.BackgroundColor3 = K.B.INK
			local l = key:FindFirstChild("Letter") :: TextLabel?
			if l then l.TextColor3 = K.B.BUTTER end
			key.AnchorPoint = Vector2.new(1, 0.5); key.Position = UDim2.new(1, -20, 0.5, 0)
		end
		face.MouseEnter:Connect(function() face.BackgroundColor3 = K.B.BUTTER:Lerp(Color3.new(1, 1, 1), 0.2) end)
		face.MouseLeave:Connect(function() face.BackgroundColor3 = K.B.BUTTER end)
		return
	end
	if id == "Play" then
		-- the ink block: PLAY big with the slit, its key in a bone cap at the right
		face.Text = ""
		face.BackgroundColor3 = K.A.INK
		face.BackgroundTransparency = 0.04
		K.new("UICorner", { CornerRadius = UDim.new(0, 3) }, face)
		if pad then pad.PaddingLeft = UDim.new(0, 0) end
		local hb, _, setWord = K.hero(face, "Word", 58, T.FONT_HEAVY, K.A.BONE, false)
		hb.Position = UDim2.fromOffset(22, 13)
		setWord("PLAY")
		if key then
			cap(key, 24)
			key.AnchorPoint = Vector2.new(1, 0.5)
			key.Position = UDim2.new(1, -20, 0.5, 0)
		end
		face.MouseEnter:Connect(function() face.BackgroundColor3 = K.A.INK:Lerp(Color3.new(1, 1, 1), 0.08) end)
		face.MouseLeave:Connect(function() face.BackgroundColor3 = K.A.INK end)
		-- (round 3: a soft dark fade up the left side, behind the whole menu, shown with PLAY)
		-- (its own ScreenGui under the menu's (DisplayOrder 6): in the PLAY button's own gui it dimmed the other buttons)
		local pg = game:GetService("Players").LocalPlayer:FindFirstChildOfClass("PlayerGui")
		local sg = pg and (pg:FindFirstChild("JankHubShade") or K.new("ScreenGui", { Name = "JankHubShade", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 5 }, pg))
		local holder = if sg then (sg:FindFirstChild("Scaled") or T.scaled(sg)) else nil
		if holder and not holder:FindFirstChild("MenuShade") then
			local shade = K.new("Frame", { Name = "MenuShade", BackgroundColor3 = Color3.new(0, 0, 0), BorderSizePixel = 0, Size = UDim2.new(0, 460, 1, 0), ZIndex = 0 }, holder)
			shade.Size = UDim2.new(0, 520, 1, 0) -- (round 6: wider and darker: the words sat bare on a light floor)
			K.new("UIGradient", { Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.28), NumberSequenceKeypoint.new(0.5, 0.6), NumberSequenceKeypoint.new(1, 1) }) }, shade)
			shade.Visible = face.Visible
			face:GetPropertyChangedSignal("Visible"):Connect(function() shade.Visible = face.Visible end)
		end
		return
	end
	-- the rest: white words on the world, a bone line under the one the pointer is on
	local small = HubStack.SMALL[id] == true
	face.BackgroundTransparency = 1
	face.TextColor3 = K.A.WORLD
	face.FontFace = if alt then K.COND else T.FONT_HEAVY
	face.TextSize = if small then 16 else (if alt then 24 else 19) -- (round 9: the small rows a size up)
	face.TextStrokeColor3 = Color3.new(0, 0, 0)
	face.TextStrokeTransparency = 0.55 -- (round 7: firmer on the light floor)
	face.TextXAlignment = Enum.TextXAlignment.Left
	if pad then pad.PaddingLeft = UDim.new(0, 0) end
	if key then
		local s = if small then 16 else 20
		cap(key, s)
		key.AnchorPoint = Vector2.new(0, 0.5)
		key.Position = UDim2.new(0, -s - 10, 0.5, 0)
	end
	local line = K.new("Frame", { Name = "Hover", BackgroundColor3 = K.A.BONE, BorderSizePixel = 0, Position = UDim2.new(0, 0, 1, -3), Size = UDim2.fromOffset(28, 3), Visible = false }, face)
	face.MouseEnter:Connect(function() line.Visible = true end)
	face.MouseLeave:Connect(function() line.Visible = false end)
	face.SelectionGained:Connect(function() line.Visible = true end)
	face.SelectionLost:Connect(function() line.Visible = false end)
end

return HubStack
