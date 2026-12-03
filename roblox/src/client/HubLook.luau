--!strict
-- The hub's look from the owner (28-29 Nov 2026): the icon dock of the owner's own mock ("We also only really need the
-- button icons, the left ones aren't needed anymore!!") on the owner's slanted backplates with the owner's lavender icons
-- (vault References/UI kit 29 Nov: Jankfire_Separated_Icons; the top bar's pill and XP bar from Jankfire_UI_V3_Blank),
-- packed by tools/roblox/hub_kit_atlas.py. No word, number or badge is in any picture: every text
-- here is live, and the "!" badge is drawn live too. HubStack (the dock), HubTopBar (level, XP, coins, tickets,
-- settings) and QuestClient (the "!" on Quests) draw with it.
--   cell(parent, name, props)  an atlas piece (the backplates, the icons, coin, ticket) as an ImageLabel
--   nine(parent, name, props)  a stretching piece (the top bar, the XP track and fill)
--   ready()                    every image id set: until then the hub keeps its old look (nothing breaks before upload)
--   dock()                     a phone (or a test forcing one): the top bar's phone layout
local L = {}

-- (filled in after the upload; "" = not uploaded yet)
L.IMG = {
	atlas = "rbxassetid://93180605535102", -- (3 Dec 2026: + the selection ring; the dark plates 62% opaque, the owner's "more transparent"; was 109155791530564)
	bar = "rbxassetid://73995473408832", -- (3 Dec 2026: the count bars, 62% opaque; was 92081860580532)
	xp_track = "rbxassetid://136682592897024",
	xp_fill = "rbxassetid://107402431405829",
	trap = "rbxassetid://75548905355527", -- (3 Dec 2026: the top bar's soft rounded trapezoid, 70% opaque; was 121506694930819)
} :: { [string]: string }

-- the atlas map (hub_kit_atlas.py prints it): x, y, w, h. each icon is cut to its own edges, so a box with ScaleType Fit
-- shows wide and tall ones equally big
L.CELLS = {
	plate = { 0, 0, 320, 256 }, plate_lit = { 322, 0, 320, 256 }, shine = { 644, 0, 320, 256 }, plate_play = { 0, 258, 392, 328 },
	loadout = { 394, 258, 128, 70 }, shop = { 524, 258, 128, 108 }, quests = { 654, 258, 112, 128 }, party = { 768, 258, 128, 90 },
	hubs = { 0, 588, 128, 74 }, profile = { 130, 588, 116, 128 }, play = { 248, 588, 117, 128 }, gear = { 367, 588, 128, 126 },
	coin = { 497, 588, 127, 128 }, ticket = { 626, 588, 128, 96 },
	-- (3 Dec 2026: the counters' disc, the "+" squares, THE HOUSE's tuck button icons)
	disc = { 756, 588, 128, 128 }, sq_purple = { 886, 588, 96, 96 }, sq_green = { 0, 718, 96, 96 },
	grid = { 98, 718, 128, 118 }, close = { 228, 718, 128, 126 },
	outline = { 358, 718, 352, 288 }, -- (the plates' selection ring: 16 px of room round a 320 x 256 plate)
} :: { [string]: { number } }
L.OUTLINE = Vector2.new(352 / 320, 288 / 256)
-- the top bar's "+" square: the kit's purple (our accent), or "sq_green" (the colour in the owner's Rivals reference)
L.PLUS = "sq_purple"
-- (plate_play is the purple plate with its glow: 36 px of glow round a 320 x 256 plate; shine is the plate's shape in
-- white, for the light that sweeps across PLAY)
L.PLAY_GLOW = Vector2.new(392 / 320, 328 / 256)
-- the stretching pieces: their size and the centre that stretches (x0, y0, x1, y1)
L.SLICES = {
	trap = { 512, 120, 60, 0, 452, 120 },
	bar = { 768, 100, 50, 0, 718, 100 }, xp_track = { 512, 36, 18, 0, 494, 36 }, xp_fill = { 512, 36, 18, 0, 494, 36 },
} :: { [string]: { number } }

-- the lettering: a heavy italic display face for the top bar's words and numbers (the mock's), a round bold one under
-- the dock's buttons (the mock's dock labels)
L.DISPLAY = Font.new("rbxasset://fonts/families/Montserrat.json", Enum.FontWeight.Heavy, Enum.FontStyle.Italic)
L.ROUND = Font.fromEnum(Enum.Font.FredokaOne)
-- the words' edge: one treatment for the dock's labels and the top bar's numbers, a dark charcoal-purple (3 Dec, round 2
-- critics: the pure black edge was jaggy and outside the palette)
L.STROKE = Color3.fromRGB(34, 22, 52)

-- each dock button's icon and its word under it
L.ICON = { Play = "play", Loadout = "loadout", Shop = "shop", Quests = "quests", Party = "party", Hubs = "hubs", Profile = "profile" } :: { [string]: string }
L.DOCKWORD = { Play = "Play", Loadout = "Loadout", Shop = "Shop", Quests = "Quests", Party = "Party", Hubs = "Hubs", Profile = "Profile" } :: { [string]: string }

function L.ready(): boolean
	for _, v in L.IMG do if v == "" then return false end end
	return true
end

-- a phone: a touch screen (or a test forcing one)
function L.dock(): boolean
	local UIS = game:GetService("UserInputService")
	local me = game:GetService("Players").LocalPlayer
	if (me and me:GetAttribute("TouchForce") == true) or game:GetService("StarterPlayer"):GetAttribute("TouchForce") == true then return true end
	return UIS.TouchEnabled and not UIS.KeyboardEnabled
end

local function apply(o: Instance, props: { [string]: any }?)
	if props then for k, v in props do (o :: any)[k] = v end end
end

-- point an ImageLabel at an atlas piece (the dock swaps its round on hover)
function L.setCell(i: ImageLabel, name: string)
	local c = L.CELLS[name]
	i.Image = L.IMG.atlas
	i.ImageRectOffset = Vector2.new(c[1], c[2])
	i.ImageRectSize = Vector2.new(c[3], c[4])
end

function L.cell(parent: Instance, name: string, props: { [string]: any }?): ImageLabel
	local i = Instance.new("ImageLabel")
	i.Name = name
	i.BackgroundTransparency = 1
	i.ScaleType = Enum.ScaleType.Fit
	L.setCell(i, name)
	apply(i, props)
	i.Parent = parent
	return i
end

function L.nine(parent: Instance, name: string, props: { [string]: any }?): ImageLabel
	local s = L.SLICES[name]
	local i = Instance.new("ImageLabel")
	i.Name = name
	i.BackgroundTransparency = 1
	i.Image = L.IMG[name]
	i.ScaleType = Enum.ScaleType.Slice
	i.SliceCenter = Rect.new(s[3], s[4], s[5], s[6])
	apply(i, props)
	i.Parent = parent
	return i
end

-- a live word in the top bar's lettering
function L.word(parent: Instance, name: string, text: string, size: number, props: { [string]: any }?): TextLabel
	local t = Instance.new("TextLabel")
	t.Name = name
	t.BackgroundTransparency = 1
	t.FontFace = L.DISPLAY
	t.Text = text
	t.TextSize = size
	t.TextColor3 = Color3.new(1, 1, 1)
	t.TextXAlignment = Enum.TextXAlignment.Left
	t.RichText = true
	apply(t, props)
	t.Parent = parent
	return t
end

-- a red round badge with "!", live: shown only while something's new (no badge is ever baked into a picture)
function L.badge(parent: Instance, size: number, props: { [string]: any }?): Frame
	local f = Instance.new("Frame")
	f.Name = "Badge"
	f.BackgroundColor3 = Color3.new(1, 1, 1)
	f.BorderSizePixel = 0
	-- (3 Dec 2026, the owner's gloss rule, live critic: the flat coral broke it) lighter at the top, darker at the bottom
	local gr = Instance.new("UIGradient"); gr.Rotation = 90
	gr.Color = ColorSequence.new(Color3.fromRGB(255, 128, 140), Color3.fromRGB(201, 48, 62)); gr.Parent = f
	f.Size = UDim2.fromOffset(size, size)
	f.Visible = false
	local c = Instance.new("UICorner"); c.CornerRadius = UDim.new(0.5, 0); c.Parent = f
	local s = Instance.new("UIStroke"); s.Color = Color3.fromRGB(255, 160, 172); s.Thickness = math.max(1, size / 12); s.Parent = f
	local t = Instance.new("TextLabel")
	t.Name = "Mark"; t.BackgroundTransparency = 1; t.Size = UDim2.fromScale(1, 1); t.Text = "!"
	t.FontFace = Font.new("rbxasset://fonts/families/Montserrat.json", Enum.FontWeight.Heavy, Enum.FontStyle.Normal)
	t.TextColor3 = Color3.new(1, 1, 1); t.TextScaled = true
	local p = Instance.new("UIPadding"); p.PaddingTop = UDim.new(0.14, 0); p.PaddingBottom = UDim.new(0.14, 0); p.Parent = t
	t.Parent = f
	apply(f, props)
	f.Parent = parent
	return f
end

return L
