--!nonstrict
-- the LOADOUT's frame (11 Dec 2026). the owner: "new loadout menu looks so ai its not even funny.. can you make it look
-- like the rivals one. Large gun, buttons on the bottom for skins and stuff, mastery on the side, on the left you can
-- search through the other guns and your profile at the top". their reference's LAYOUT (a screenshot in the vault,
-- owner-refs-11dec; never in git), drawn in our own kit (the owner's 29 Nov README: charcoal, purple, white, Gotham):
--   left    your profile (headshot, name, level), a search box, every weapon in one list under its slot
--   centre  the weapon you're looking at, big, over the blurred room
--   right   its name and what it does, its mastery, STATS and BREAKDOWN, the EQUIP button
--   bottom  round buttons: Back, Skin, Wrap, Hat, Effects. Skin / Wrap / Hat open their strip over the bar
-- LoadoutUI keeps every rule (what you own, what it costs, the server's picks, the previews): this module only places
-- and dresses its pieces and adds the list, the profile, the search and the round buttons. a phone gets the same
-- layout on a smaller canvas (560 tall), and a strip open on a phone takes the whole width (the columns step aside)
local Players = game:GetService("Players")
local UIS = game:GetService("UserInputService")
local TweenService = game:GetService("TweenService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Jankfire")
local Roster = require(Shared:WaitForChild("Roster")) :: any
local Theme = require(script.Parent:WaitForChild("Theme")) :: any
local Mastery = require(Shared:WaitForChild("Mastery")) :: any

local me = Players.LocalPlayer
local F: any = { ok = false }

-- the kit's colours: flat charcoal plates, white words, one purple for what you press (and the bar fills), red to leave
local C = {
	-- (11 Dec 2026, the owner: "everything is still purple": plain charcoals, and the one accent the dock PLAY's red)
	panel = Color3.fromRGB(22, 22, 25),
	row = Color3.fromRGB(37, 37, 41),
	rowHi = Color3.fromRGB(52, 52, 57),
	rowOn = Color3.fromRGB(44, 44, 49), -- (a row you carry)
	pick = Color3.fromRGB(80, 80, 86),
	line = Color3.fromRGB(62, 62, 68),
	white = Color3.fromRGB(244, 244, 246),
	grey = Color3.fromRGB(172, 172, 178),
	dim = Color3.fromRGB(114, 114, 120),
	accent = Color3.fromRGB(226, 36, 44),
	accentText = Color3.fromRGB(255, 92, 92), -- (the red, light enough to read as words and rims on the dark)
	red = Color3.fromRGB(226, 36, 44),
	ink = Color3.fromRGB(10, 10, 14),
}
local PANEL_T = 0.08
-- (11 Dec 2026, the owner: "look at how the rivals ones look": names, titles and button words in one heavy round face
-- with a thick dark edge (ink, below); the reading lines stay in the plain medium)
local HEAVY = Font.fromEnum(Enum.Font.FredokaOne)
local BOLD = HEAVY
local MED = Font.fromEnum(Enum.Font.GothamMedium)
local SLOTWORD = { primary = "PRIMARY", secondary = "SECONDARY", melee = "MELEE", utility = "GADGET" }

-- the two canvases: a desktop's 1080 tall, a phone's 560 (its words and buttons a size up for a thumb)
local DD = { H = 1080, minW = 1600, pad = 28, gap = 16, LW = 430, RW = 430, PROF = 104, AV = 80, SEARCH = 58, ROW = 70, HDR = 40,
	BARH = 136, RB = 96, SP = 128, name = 54, line = 17, desc = 21, rowTxt = 28, cap = 17, hdr = 22, word = 26, prof = 26, lvl = 17,
	search = 20, card = 16, EQ = 68, eqTxt = 30, act = 58, actT = 22, actS = 21, key = 30 }
local DP = { H = 560, minW = 980, pad = 12, gap = 10, LW = 296, RW = 296, PROF = 66, AV = 50, SEARCH = 64, ROW = 66, HDR = 30,
	BARH = 104, RB = 76, SP = 92, name = 34, line = 18, desc = 18, rowTxt = 21, cap = 18, hdr = 19, word = 24, prof = 20, lvl = 18,
	search = 18, card = 11, EQ = 62, eqTxt = 26, act = 60, actT = 19, actS = 20, key = 24 }
-- (a phone's canvas shows at about 0.73: 60 points = a thumb's 44 px, 16 points = 12 px, the smallest words it has)

local X: any = nil -- (LoadoutUI's pieces and helpers: F.build's argument)
local S: any = { W = 0, H = 0, phone = false, top = 0, tab = "", stats = nil, built = false, iw = {} }

local function new(class: string, props: { [string]: any }, parent: Instance?): any
	local o = Instance.new(class)
	for k, v in props do (o :: any)[k] = v end
	if parent then o.Parent = parent end
	return o
end
local function corner(o: Instance, r: number): UICorner
	local c = o:FindFirstChildOfClass("UICorner") or new("UICorner", {}, o)
	c.CornerRadius = if r <= 1 then UDim.new(r, 0) else UDim.new(0, r)
	return c
end
local function text(parent: Instance, name: string, s: string, font: Font, color: Color3, align: Enum.TextXAlignment?): TextLabel
	return new("TextLabel", { Name = name, BackgroundTransparency = 1, Text = s, FontFace = font, TextColor3 = color, TextSize = 16,
		TextXAlignment = align or Enum.TextXAlignment.Left, TextYAlignment = Enum.TextYAlignment.Center, TextWrapped = false }, parent)
end
local function plate(parent: Instance, name: string): Frame
	local f = new("Frame", { Name = name, BackgroundColor3 = C.panel, BackgroundTransparency = PANEL_T, BorderSizePixel = 0 }, parent)
	corner(f, 10)
	return f
end
local function bar(parent: Instance, name: string, color: Color3, size: UDim2, rot: number, pos: UDim2?, z: number?): Frame
	local f = new("Frame", { Name = name, BackgroundColor3 = color, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = pos or UDim2.fromScale(0.5, 0.5), Size = size, Rotation = rot, ZIndex = z or 1 }, parent)
	return f
end
local function tween(o: Instance, t: number, props: { [string]: any })
	TweenService:Create(o, TweenInfo.new(t, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), props):Play()
end
local function setZ(root: Instance, z: number)
	if root:IsA("GuiObject") then root.ZIndex = z end
	for _, d in root:GetDescendants() do if d:IsA("GuiObject") then d.ZIndex = z end end
end

-- ------------------------------------------------------------------ the pieces (built once in F.build)
local left, right, barRoot, barPlate, tryL
local prof: any = {}
local search: any = {}
local list, listPlate, noMatch
local rows: { any } = {}
local heads: { [string]: any } = {}
local card: any = {}
local rb: { [string]: any } = {}
local order = { "back", "skin", "wrap", "hat", "effects" }
local WORD = { back = "BACK", skin = "SKIN", wrap = "WRAP", sight = "SIGHT", hat = "HAT", effects = "EFFECTS" }
local TRAYS = { skin = "skins", wrap = "wraps", hat = "hats", sight = "sights" } -- (sight: only with the sights data, LoadoutSights)

local function touch(): boolean -- (a touch screen: no keys to name)
	return (UIS.TouchEnabled and not UIS.KeyboardEnabled) or me:GetAttribute("TouchOn") == true
end
local function phone(v: Vector2): boolean
	local touch = (UIS.TouchEnabled and not UIS.KeyboardEnabled) or me:GetAttribute("TouchOn") == true
	return touch and math.min(v.X, v.Y) < 600
end

-- a word's thick dark edge, unless it has its own
local function ink(o: Instance)
	for _, c in o:GetChildren() do
		if c:IsA("UIStroke") and c.ApplyStrokeMode == Enum.ApplyStrokeMode.Contextual then return end
	end
	new("UIStroke", { Name = "Ink", Color = C.ink, Transparency = 0.05,
		Thickness = if (o :: any).TextScaled then 1.8 else math.clamp((o :: any).TextSize / 9, 1.3, 2.6) }, o)
end

-- the shown item's name over the stage (11 Dec 2026, the owner: "look at how the rivals ones look"): a dark pill with
-- the item's rarity tile and its name, a white pill under it with one short line (its rarity and kind, where it's from)
local function pillBuild(stage: Instance)
	local p = new("Frame", { Name = "ItemPill", BackgroundColor3 = C.panel, BackgroundTransparency = 0.12, BorderSizePixel = 0,
		AnchorPoint = Vector2.new(0.5, 0), AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, 66), ZIndex = 8, Visible = false }, stage)
	corner(p, 14)
	new("UIPadding", { PaddingLeft = UDim.new(0, 10), PaddingRight = UDim.new(0, 20) }, p)
	new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center,
		Padding = UDim.new(0, 12), SortOrder = Enum.SortOrder.LayoutOrder }, p)
	local sw = new("Frame", { Name = "Swatch", BorderSizePixel = 0, Size = UDim2.fromOffset(46, 46), ZIndex = 9, LayoutOrder = 1 }, p)
	corner(sw, 8)
	-- (12 Dec, the comparer: the item's icon in the pill: a copy of its own tile from the strip, words and locks taken off)
	local ic = new("Frame", { Name = "ItemIcon", BackgroundTransparency = 1, Size = UDim2.fromOffset(60, 60), ZIndex = 9, LayoutOrder = 0, Visible = false }, p)
	local nm = new("TextLabel", { Name = "Name", BackgroundTransparency = 1, AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, 54),
		FontFace = HEAVY, TextSize = 46, TextColor3 = C.white, Text = "", ZIndex = 9, LayoutOrder = 2 }, p)
	ink(nm)
	local sub = new("TextLabel", { Name = "ItemLine", BackgroundColor3 = C.white, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0),
		AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, 40), FontFace = HEAVY, TextSize = 25, TextColor3 = C.ink,
		Text = "", ZIndex = 8, Visible = false }, stage)
	corner(sub, 9)
	new("UIPadding", { PaddingLeft = UDim.new(0, 16), PaddingRight = UDim.new(0, 16) }, sub)
	new("UIStroke", { Name = "Ink", Transparency = 1 }, sub) -- (dark words on the white: no edge)
	S.pill = { p = p, sw = sw, nm = nm, sub = sub, ic = ic, icKey = "" }
end

-- a weapon's picture in its own looks (as the old armory cards drew it), into a frame
local function gunPic(holder: Frame, id: string, tilt: number, fill: number, asp: number)
	for _, d in holder:GetChildren() do if d:IsA("ViewportFrame") then d:Destroy() end end
	local e = Roster.byId[id]
	if not e or not e.live then return end
	local pv, pc = X.viewport(holder, { Name = "Pic", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = holder.ZIndex,
		Ambient = Color3.fromRGB(196, 198, 206), LightColor = Color3.new(1, 1, 1) }) -- (12 Dec: brighter, dark guns read as smudges on the panel)
	pc.FieldOfView = 30
	local m, rel = X.previewModel(id, X.hatOf(id), X.skinOf(id))
	if not m then return end
	local wid, md = X.wrapOf(id)
	pcall(X.WeaponModels.wrap, m, wid, md)
	m:PivotTo(CFrame.Angles(0.16, math.pi / 2, 0) * rel:Inverse())
	m.Parent = pv
	local cf, sz = m:GetBoundingBox()
	local r = math.max(math.max(sz.X, sz.Z) / 2 / asp, sz.Y / 2) / fill
	pc.CFrame = CFrame.lookAt(cf.Position + Vector3.new(0, 0, r / math.tan(math.rad(15))), cf.Position) * CFrame.Angles(0, 0, math.rad(tilt))
end

-- ------------------------------------------------------------------ the list (left)
-- (the old armory's words, the owner's 18 Nov rule: the key it's on when you carry it, COMING SOON, a price, or what
-- unlocks it; nothing else. returns the words, their colour, and whether you can use it now)
local function rowCaption(r: any, p: any): (string, Color3, boolean)
	local e = r.e
	local N = X.News
	if p[e.slot] == e.id then return X.onKey(e.slot), C.white, true end
	if not e.live then return "COMING SOON", C.dim, false end
	local U = require(Shared:WaitForChild("Unlocks")) :: any
	local okU, whyU = U.forPlayer(me, e.id)
	if okU or X.trying() then return "", C.grey, true end
	local o = if U.robux(e.id) then N.weaponOffer(e.id) else nil
	if o then return (if N.coinsOnly() then N.digits(o.coins) .. " COINS" else N.digits(o.robux) .. " ROBUX"), C.accentText, false end
	if type(whyU) == "string" and string.sub(whyU, 1, 6) == "LEVEL " then
		local ep = N.earlyPrice(e.id)
		if ep then return "LV " .. string.sub(whyU, 7) .. " · or " .. N.digits(ep) .. " COINS", C.accentText, false end
	end
	return whyU or "LOCKED", C.grey, false
end

local function filter()
	local q = string.lower(search.box and search.box.Text or "")
	q = string.gsub(q, "^%s+", ""); q = string.gsub(q, "%s+$", "")
	local any = false
	local seen: { [string]: boolean } = {}
	for _, r in rows do
		local hit = q == "" or string.find(string.lower(r.e.name), q, 1, true) ~= nil
			or string.find(string.lower(SLOTWORD[r.e.slot] or ""), q, 1, true) == 1
		r.btn.Visible = hit
		if hit then seen[r.e.slot] = true; any = true end
	end
	for slot, h in heads do h.Visible = seen[slot] == true end
	noMatch.Visible = not any
	if search.clear then search.clear.Visible = q ~= "" end
end

-- the pictures of the rows in sight (and a row's again when its looks change)
local function pics()
	if not list or not list.Parent then return end
	local top, h = list.AbsolutePosition.Y, list.AbsoluteWindowSize.Y
	for _, r in rows do
		if not r.btn.Visible or not r.e.live then continue end
		local y = r.btn.AbsolutePosition.Y
		if y + r.btn.AbsoluteSize.Y < top - 80 or y > top + h + 80 then continue end
		local k = X.News.armLooks(r.e.id)
		if r.looks ~= k then
			r.looks = k
			local sz = r.pic.Size
			X.News.guard("list picture " .. r.e.id, gunPic, r.pic, r.e.id, 14, 0.95, sz.X.Offset / math.max(1, sz.Y.Offset))
		end
	end
end

local function buildList()
	local slots = Roster.SLOTS
	for si, slot in slots do
		local h = new("Frame", { Name = "Head_" .. slot, BackgroundTransparency = 1, LayoutOrder = si * 1000 }, list)
		local t = text(h, "Word", SLOTWORD[slot] or string.upper(slot), HEAVY, C.grey)
		t.Size = UDim2.new(1, -16, 1, -4); t.Position = UDim2.fromOffset(14, 0) -- (in line with the names)
		new("Frame", { Name = "Rule", BackgroundColor3 = C.line, BorderSizePixel = 0, AnchorPoint = Vector2.new(0, 1),
			Position = UDim2.new(0, 4, 1, 0), Size = UDim2.new(1, -8, 0, 2) }, h)
		heads[slot] = h
		-- live weapons first, in the roster's order, then the ones still coming
		local mine = {}
		for i, e in Roster.list do if e.slot == slot then table.insert(mine, { e = e, i = i }) end end
		table.sort(mine, function(a, b)
			if (a.e.live == true) ~= (b.e.live == true) then return a.e.live == true end
			return a.i < b.i
		end)
		for n, it in mine do
			local e = it.e
			local btn = new("TextButton", { Name = "Row_" .. e.id, Text = "", AutoButtonColor = false, BackgroundColor3 = C.row,
				BorderSizePixel = 0, LayoutOrder = si * 1000 + n, Selectable = true }, list)
			corner(btn, 8)
			local st = new("UIStroke", { Color = C.white, Thickness = 2, Transparency = 1, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, btn)
			local nm = text(btn, "Name", e.name, HEAVY, if e.live then C.white else C.dim)
			nm.TextTruncate = Enum.TextTruncate.AtEnd; nm.ZIndex = 3
			ink(nm) -- (a name over its weapon: a dark edge to read on it)
			local cap = text(btn, "Cap", "", BOLD, C.grey)
			cap.ZIndex = 3
			-- (11 Dec: no box round a row, the weapon big and spilling past it, its name over it, as the reference's list)
			local pic = new("Frame", { Name = "PicBox", BackgroundTransparency = 1, AnchorPoint = Vector2.new(1, 0.5), ZIndex = 1 }, btn)
			btn.ClipsDescendants = false
			-- (carried: the key it's on, as the right column's key cap)
			local key = new("Frame", { Name = "Key", BackgroundColor3 = C.accent, BorderSizePixel = 0, AnchorPoint = Vector2.new(1, 0.5), Visible = false, ZIndex = 3 }, btn)
			corner(key, 6)
			local keyT = text(key, "Cap", "", HEAVY, C.white, Enum.TextXAlignment.Center)
			keyT.Size = UDim2.fromScale(1, 1); keyT.ZIndex = 3
			local r = { e = e, btn = btn, st = st, name = nm, cap = cap, pic = pic, key = key, keyT = keyT, looks = "", hover = false, on = false }
			table.insert(rows, r)
			local function look()
				local focused = X.state.focus == e.id
				btn.BackgroundColor3 = if focused then C.pick elseif r.hover then C.rowHi elseif r.on then C.rowOn else C.row
				btn.BackgroundTransparency = if focused then 0.4 elseif r.hover then 0.62 else 1
			end
			r.look = look
			btn.MouseEnter:Connect(function() r.hover = true; look() end)
			btn.MouseLeave:Connect(function() r.hover = false; look() end)
			btn.SelectionGained:Connect(function() r.hover = true; look() end)
			btn.SelectionLost:Connect(function() r.hover = false; look() end)
			btn.MouseButton1Click:Connect(function()
				X.state.slot = e.slot
				X.state.focus = e.id
				X.play("click")
				X.refresh()
			end)
		end
	end
	list:GetPropertyChangedSignal("CanvasPosition"):Connect(pics)
end

-- ------------------------------------------------------------------ the round buttons (bottom)
local function glyphX(parent: Instance, color: Color3, k: number, z: number)
	bar(parent, "X1", color, UDim2.fromScale(0.5 * k, 0.12 * k), 45, nil, z)
	bar(parent, "X2", color, UDim2.fromScale(0.5 * k, 0.12 * k), -45, nil, z)
end
local DISC_OFF, DISC_ON = Color3.fromRGB(74, 74, 82), Color3.fromRGB(112, 112, 122) -- (the disc's tint: charcoal, lighter when its strip is open)
local function roundButton(id: string, i: number)
	local btn = new("TextButton", { Name = "Round_" .. id, Text = "", AutoButtonColor = false, AnchorPoint = Vector2.new(0.5, 0.5),
		BackgroundColor3 = C.row, BorderSizePixel = 0, ZIndex = 7, Selectable = true }, barRoot)
	corner(btn, 1)
	local ring = new("UIStroke", { Color = C.white, Thickness = 2, Transparency = 0.82, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, btn)
	-- (12 Dec: the body is the pack's glossy disc (KitStyle.piece), tinted; its own lip is the shadow, so no slab under it)
	btn.BackgroundTransparency = 1
	local disc = X.News.KS.piece(btn, "gloss", { Name = "Disc", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(1.06, 1.06), ZIndex = 7, ImageColor3 = DISC_OFF })
	local shade = new("Frame", { Name = "Shade_" .. id, BackgroundColor3 = C.ink, BackgroundTransparency = 0.3, BorderSizePixel = 0,
		AnchorPoint = Vector2.new(0.5, 0.5), ZIndex = 6, Visible = false }, barRoot)
	corner(shade, 1)
	local thumb = new("Frame", { Name = "Thumb", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 8 }, btn)
	if id ~= "back" then -- (12 Dec, the comparer: an item's picture big, breaking out over the circle's top)
		local k = if id == "effects" then 1.15 elseif id == "skin" then 1.34 elseif id == "wrap" then 1.5 elseif id == "sight" then 0.62 else 1.6
		thumb.AnchorPoint = Vector2.new(0.5, 0.5); thumb.Position = UDim2.fromScale(0.5, if id == "effects" or id == "sight" then 0.5 else 0.36)
		thumb.Size = UDim2.fromScale(k, k)
	end
	local grow = new("UIScale", {}, btn)
	local word = text(barRoot, "Word_" .. id, WORD[id], BOLD, C.white, Enum.TextXAlignment.Center)
	word.ZIndex = 10; word.AnchorPoint = Vector2.new(0.5, 0)
	new("UIStroke", { Color = C.ink, Thickness = 2, Transparency = 0.15 }, word)
	local b = { id = id, btn = btn, ring = ring, thumb = thumb, word = word, key = "", grow = grow, i = i, shade = shade, disc = disc }
	rb[id] = b
	if id == "back" then
		-- (a chevron pointing back, white on the charcoal)
		bar(thumb, "C1", C.white, UDim2.fromScale(0.26, 0.08), -45, UDim2.fromScale(0.47, 0.408), 9)
		bar(thumb, "C2", C.white, UDim2.fromScale(0.26, 0.08), 45, UDim2.fromScale(0.47, 0.592), 9)
	elseif id == "effects" then
		-- (12 Dec: a solid eight-point star, two squares crossed, a hit's flash as one shape; the eight thin rays round an
		-- open middle read as a loading spinner to both critics)
		for k = 0, 1 do
			local sq = new("Frame", { Name = "Star" .. k, BackgroundColor3 = C.white, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5),
				Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.34, 0.34), Rotation = k * 45 + 22.5, ZIndex = 9 }, thumb)
			corner(sq, 3)
		end
	end
	local function hov(on: boolean) tween(grow, 0.12, { Scale = if on then 1.08 else 1 }) end
	btn.MouseEnter:Connect(function() hov(true) end)
	btn.MouseLeave:Connect(function() hov(false) end)
	btn.SelectionGained:Connect(function() hov(true) end)
	btn.SelectionLost:Connect(function() hov(false) end)
	btn.MouseButton1Click:Connect(function()
		if id == "back" then
			-- (a phone's open strip covers the screen: Back closes it first)
			if S.phone and X.getTab() ~= "armory" then X.play("click"); X.setTab("armory"); X.refresh(); return end
			X.setOpen(false); return
		end
		if id == "effects" then if X.News.flair then X.News.flair() end; return end
		local t = TRAYS[id]
		X.play("click")
		X.setTab(if X.getTab() == t then "armory" else t)
		X.refresh()
	end)
end

-- what each round button shows: the weapon as it is (Skin), its wrap (Wrap), its hat (Hat)
local function thumbs(e: any)
	if not e then return end
	local live = e.live == true
	local wid, md = X.wrapOf(e.id)
	-- Skin: the weapon in its looks
	local sk = rb.skin
	local k = e.id .. "|" .. X.News.armLooks(e.id)
	if sk.key ~= k then
		sk.key = k
		X.News.guard("skin button", gunPic, sk.thumb, e.id, 24, 0.86, 1)
	end
	-- Wrap: a disc of it (factory paint: an empty ring)
	local wr = rb.wrap
	if wr.key ~= wid .. tostring(S.phone) then
		wr.key = wid .. tostring(S.phone)
		for _, d in wr.thumb:GetChildren() do d:Destroy() end
		-- (12 Dec, the critics: the real item, not a stand-in: a copy of the worn wrap's tile, tipped, over the circle)
		local tile: GuiObject? = nil
		for _, d in (X.bars.wraps or wr.thumb):GetDescendants() do
			if d:IsA("GuiObject") and d:GetAttribute("WrapId") == wid then tile = d; break end
		end
		if tile then
			local c = tile:Clone()
			for _, d in c:GetDescendants() do
				if d:IsA("TextLabel") or d:IsA("TextButton") or d.Name == "Lock" or d.Name == "Padlock" or d.Name == "New" then d:Destroy() end
			end
			-- (round 2 critics: the whole tile read as a pasted thumbnail: only the folded sheet and its shadow, no square)
			c.BackgroundTransparency = 1
			for _, d in c:GetChildren() do
				if d:IsA("UIStroke") or d:IsA("UIGradient") or d.Name == "KitRim" or d.Name == "KitGloss" or d.Name == "KitWell" then d:Destroy() end
			end
			c.AnchorPoint = Vector2.new(0.5, 0.5); c.Position = UDim2.fromScale(0.56, 0.44); c.Rotation = -6; c.Active = false
			local rbd = if S.phone then 76 else 96
			new("UIScale", { Scale = rbd * 1.5 * 0.82 / math.max(1, c.Size.Y.Offset) }, c)
			for _, d in c:GetDescendants() do if d:IsA("GuiObject") then d.ZIndex = 9 end end
			c.ZIndex = 9
			c.Parent = wr.thumb
		end
		if not tile then -- (no tile to copy yet: the drawn disc, as before, and try again next time)
		wr.key = ""
		local disc = new("Frame", { Name = "Disc", BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.fromScale(0.6, 0.6), BackgroundColor3 = C.row, ZIndex = 9 }, wr.thumb)
		corner(disc, 1)
		if wid == "default" then
			-- (factory paint: three paint chips fanned out, in the steel greys)
			disc.BackgroundTransparency = 1
			for i, q in { { -20, Color3.fromRGB(92, 96, 110), -0.09 }, { 0, Color3.fromRGB(128, 132, 146), 0 }, { 20, Color3.fromRGB(176, 180, 194), 0.09 } } do
				local ch = bar(wr.thumb, "Chip" .. i, q[2], UDim2.fromScale(0.22, 0.4), q[1], UDim2.fromScale(0.5 + q[3], 0.5 + math.abs(q[3]) * 0.25), 9 + i)
				corner(ch, 4)
				new("UIStroke", { Color = C.ink, Thickness = 1.5, Transparency = 0.4 }, ch)
			end
		else
			X.News.guard("wrap button", function()
				X.News.MUI.paint(disc, wid)
				for _, d in disc:GetDescendants() do
					if d:IsA("UICorner") then d.CornerRadius = UDim.new(0.5, 0) end
					if d:IsA("GuiObject") then d.ZIndex = 9 end
				end
			end)
			new("UIStroke", { Color = C.white, Thickness = 2, Transparency = 0.3 }, disc)
		end
		end
	end
	-- Hat: the hat, turning a little (none: a plus)
	local ht = rb.hat
	local hid = X.hatOf(e.id)
	if ht.key ~= hid then
		ht.key = hid
		for _, d in ht.thumb:GetChildren() do d:Destroy() end
		if hid == "none" then
			-- (no hat on it: a plain hat's shape, crown and brim, in grey)
			corner(bar(ht.thumb, "Crown", C.grey, UDim2.fromScale(0.36, 0.26), 0, UDim2.fromScale(0.5, 0.45), 9), 7)
			corner(bar(ht.thumb, "Brim", C.grey, UDim2.fromScale(0.6, 0.085), 0, UDim2.fromScale(0.5, 0.6), 9), 1)
		else
			X.News.guard("hat button", function()
				local hv, hcam = X.viewport(ht.thumb, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 9, Ambient = Color3.fromRGB(170, 173, 182) })
				hcam.FieldOfView = 30
				local turn = if hid == "eyes" or hid == "halo" then math.pi else 0
				local hm = X.GunHats.make(hid, CFrame.Angles(0, turn, 0), 3, nil)
				if hm then
					local _, sz = hm:GetBoundingBox()
					local r = math.max(sz.Magnitude / 2, 0.5)
					hm.Parent = hv
					hcam.CFrame = CFrame.lookAt(Vector3.new(-r * 1.7, r * 1.4, -r * 2.3), Vector3.new(0, r * 0.62, 0))
				end
			end)
		end
	end
	-- what can't be used on this one is dimmed (its strip still opens and says why)
	local function dim(b: any, off: boolean)
		b.word.TextTransparency = if off then 0.5 else 0
		for _, d in b.thumb:GetDescendants() do
			if d:IsA("ViewportFrame") then d.ImageTransparency = if off then 0.6 else 0 end
		end
	end
	dim(rb.skin, not live)
	dim(rb.wrap, not live)
	dim(rb.hat, not live or e.slot == "utility")
	-- Sight: the worn one's picture (LoadoutSights)
	local sg, SX = rb.sight, X.News.sights
	if sg and SX then
		local k2 = SX.key(e) .. tostring(S.phone)
		if sg.key ~= k2 then sg.key = k2; X.News.guard("sight button", SX.thumb, sg.thumb, e) end
		sg.word.TextTransparency = if SX.has(e) then 0 else 0.5
	end
	-- the open strip's button: a purple ring
	local tab = X.getTab()
	for id, b in rb do
		local on = TRAYS[id] ~= nil and TRAYS[id] == tab
		b.ring.Color = C.white -- (11 Dec round 2, both critics: rings white, red only as a fill)
		b.ring.Transparency = if on then 0 else 0.82
		b.ring.Thickness = if on then 3 else 2
		b.disc.ImageColor3 = if b.id == "back" then C.red elseif on then DISC_ON else DISC_OFF -- (11 Dec: Back in the red, as the reference's)
	end
end

-- ------------------------------------------------------------------ the right column
-- the mastery rewards: the four camos (Mastery.CAMOS), each a swatch with its level under it; not reached yet: dark,
-- with a padlock. a camo whose picture isn't in the place yet isn't shown
local function rewards(e: any)
	if not card.tiles or not e then return end
	local xp = Mastery.decode(me:GetAttribute("Mastery"))[e.id] or 0
	local level = Mastery.progress(xp)
	for _, r in card.tiles do
		local live = Mastery.live(r.c.id)
		r.t.Visible = live; r.lbl.Visible = live
		local got = level >= r.c.level
		r.shade.Visible = not got
		r.st.Transparency = if got then 0.15 else 1
		r.lbl.TextColor3 = if got then C.white else C.grey
		if live and not r.painted then
			r.painted = true
			X.News.guard("reward swatch", X.News.MUI.paint, r.sw, r.c.id)
			for _, d in r.sw:GetDescendants() do if d:IsA("UICorner") then d.CornerRadius = UDim.new(0, 8) end end
		end
	end
end
-- STATS / BREAKDOWN: two plain buttons side by side, a glyph and a word (purple stays EQUIP's); on: a purple outline
local function actionRow(parent: Instance, name: string, order: number, title: string): any
	local b = new("TextButton", { Name = name, Text = "", AutoButtonColor = false, BackgroundColor3 = C.row, BorderSizePixel = 0,
		LayoutOrder = order, Selectable = true }, parent)
	corner(b, 8)
	local st = new("UIStroke", { Color = C.white, Thickness = 1, Transparency = 0.85, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, b)
	local g = new("Frame", { Name = "Glyph", BackgroundTransparency = 1 }, b)
	local t = text(b, "Title", title, HEAVY, C.white)
	b.MouseEnter:Connect(function() b.BackgroundColor3 = C.rowHi end)
	b.MouseLeave:Connect(function() b.BackgroundColor3 = C.row end)
	b.SelectionGained:Connect(function() b.BackgroundColor3 = C.rowHi end)
	b.SelectionLost:Connect(function() b.BackgroundColor3 = C.row end)
	return { row = b, title = t, btn = b, glyph = g, st = st }
end
local function glyphStats(g: Frame)
	for i, hgt in { 0.45, 0.7, 1 } do
		new("Frame", { Name = "B" .. i, BackgroundColor3 = C.white, BorderSizePixel = 0, AnchorPoint = Vector2.new(0, 1),
			Position = UDim2.fromScale((i - 1) * 0.37, 1), Size = UDim2.fromScale(0.26, hgt) }, g)
	end
end
local function glyphParts(g: Frame)
	for i = 0, 3 do
		new("Frame", { Name = "Q" .. i, BackgroundColor3 = C.white, BorderSizePixel = 0,
			Position = UDim2.fromScale((i % 2) * 0.6, (i // 2) * 0.6), Size = UDim2.fromScale(0.4, 0.4) }, g)
	end
end
local function lit(a: any, on: boolean)
	a.st.Color = C.white
	a.st.Transparency = if on then 0 else 0.85
	a.st.Thickness = if on then 2 else 1
	for _, d in a.glyph:GetChildren() do if d:IsA("Frame") then d.BackgroundColor3 = C.white end end
end

-- a list row's words: the name alone sits in the middle; with its line under it, the two together do
local function rowText(r: any)
	-- (a name with nothing under it may take two lines rather than be cut short; it gives a carried row's key cap its room)
	local R = r.btn.Size.Y.Offset
	local nx = math.floor(r.pic.Size.X.Offset * 0.42) -- (12 Dec: over the weapon's right half, which sits on the left)
	local w = -nx - 10 - (if r.key.Visible then math.floor(R * 0.38) + 8 else 0)
	local two = not r.cap.Visible
	r.name.TextWrapped = two
	if two then
		r.name.Position = UDim2.fromOffset(nx, R * 0.08); r.name.Size = UDim2.new(1, w, 0, R * 0.84)
	else
		r.name.Position = UDim2.fromOffset(nx, R * 0.14); r.name.Size = UDim2.new(1, w, 0, R * 0.42)
	end
end

-- an open strip (skins, wraps, hats) is LoadoutUI's own, drawn at its own size and scaled up: as wide as its cards
-- need (the wraps: its filters, 1000), never past the room between the columns, centred over the buttons
local function stripRow(h: Instance): ScrollingFrame?
	for _, d in h:GetDescendants() do
		if d:IsA("ScrollingFrame") and d.ScrollingDirection == Enum.ScrollingDirection.X then return d end
	end
	return nil
end
local function stripWidth(t: string, h: Frame): number
	if t == "wraps" or true then return 1000 end -- (12 Dec: every strip 1000 wide, as the wraps', so it doesn't jump between tabs)
	local row = stripRow(h)
	local lay = row and row:FindFirstChildOfClass("UIListLayout")
	if not lay then return 1260 end
	local sc0 = h:FindFirstChild("FrameScale") :: UIScale?
	local k = math.max(0.01, X.uiScale.Scale * (if sc0 then sc0.Scale else 1))
	return math.floor(math.clamp(lay.AbsoluteContentSize.X / k + 24 + 18, 240, 1260))
end
local function fitStrip(t: string, h: Frame): number
	local g = S.strip
	if not g then return 0 end
	local iw = stripWidth(t, h)
	S.iw[t] = iw
	local s = math.min(g.cap, (g.x1 - g.x0) / iw)
	h.AnchorPoint = Vector2.new(0.5, 1)
	h.Position = UDim2.fromOffset((g.x0 + g.x1) / 2, g.bottom)
	h.Size = UDim2.fromOffset(iw, 188)
	local hv = S.hdr and S.hdr[t]
	if hv and t ~= "wraps" then hv.Size = UDim2.fromOffset(math.max(60, iw - hv.Position.X.Offset - 14), 26) end
	local sc = h:FindFirstChild("FrameScale") or new("UIScale", { Name = "FrameScale" }, h)
	sc.Scale = s
	local row = stripRow(h) -- (12 Dec, both critics: one width left skins half empty: its tiles in the middle)
	local lay = row and row:FindFirstChildOfClass("UIListLayout")
	if lay and row then -- (only when they all fit: a longer row starts at its first tile)
		lay.HorizontalAlignment = if lay.AbsoluteContentSize.X <= row.AbsoluteWindowSize.X then Enum.HorizontalAlignment.Center else Enum.HorizontalAlignment.Left
	end
	return 188 * s
end

-- ------------------------------------------------------------------ layout
local function topClear(k: number, H: number): number
	-- (clear of Roblox's own buttons at the top: where the stage's top lands on the screen, worked out rather than read
	-- back, as its AbsolutePosition lags a frame behind a new size)
	local inset = game:GetService("GuiService"):GetGuiInset().Y
	local cam = workspace.CurrentCamera
	local vy = if cam then cam.ViewportSize.Y else H * k
	local _, t, _, b = Theme.insets()
	local stageTop = vy / 2 + (t - b) / 2 - H * k / 2
	return math.max(0, (inset - stageTop) / k)
end

-- the weapon framed on its own outline (round 5, the critics: "make the gun the hero"): its resting pose's every part
-- corner seen from the camera, so it fills the room between the columns (a phone's open strip: the width) and the
-- height over the buttons or the strip, as far as its own shape allows. never past 1.45 of the old fixed framing, so a
-- short weapon isn't blown up into a cannon
local CORN = { -1, 1 }
local function gunDist(): number?
	local fr, N = S.fr, X.News
	local sh = N.shown
	if not (fr and sh and sh.model and sh.model.Parent and sh.rel) then return nil end
	local T = CFrame.new(0, N.lift or -0.3, 0) * CFrame.Angles(0, 0, S.rollT or N.roll or 0)
		* CFrame.Angles(0.12, math.pi / 2 + (N.yaw0 or 0.45), 0) * sh.rel:Inverse()
	local piv = sh.model:GetPivot()
	local rot = CFrame.lookAt(Vector3.new(0, 0.1, 1), Vector3.zero).Rotation
	local t15 = math.tan(math.rad(15))
	local ax, ay = t15 * fr.roomW / fr.boxH * fr.fw, t15 * fr.fh
	local dd = 0
	for _, p in sh.model:GetDescendants() do
		if not p:IsA("BasePart") or p.Transparency >= 0.98 then continue end
		local c = T * piv:ToObjectSpace(p.CFrame)
		local hs = p.Size / 2
		for _, sx in CORN do for _, sy in CORN do for _, sz in CORN do
			local v = rot:PointToObjectSpace(c:PointToWorldSpace(Vector3.new(sx * hs.X, sy * hs.Y, sz * hs.Z)))
			dd = math.max(dd, math.abs(v.X) / ax + v.Z, math.abs(v.Y) / ay + v.Z)
		end end end
	end
	if dd <= 0 then return nil end
	return math.max(dd * 1.05, fr.dmin)
end

local function place()
	local d = if S.phone then DP else DD
	local W, H = S.W, S.H
	local pad, gap = d.pad, d.gap
	local top = math.max(pad, S.top + 6)
	local tray = S.tabId == "skins" or S.tabId == "wraps" or S.tabId == "hats" or S.tabId == "sights"
	local sideOff = S.phone and tray -- (a phone's open strip takes the width: the columns step aside)
	-- left
	left.Visible = not sideOff
	left.Position = UDim2.fromOffset(pad, top); left.Size = UDim2.fromOffset(d.LW, H - top - pad)
	local colH = H - top - pad
	prof.box.Size = UDim2.new(1, 0, 0, d.PROF)
	prof.av.Size = UDim2.fromOffset(d.AV, d.AV); prof.av.Position = UDim2.fromOffset((d.PROF - d.AV) // 2, (d.PROF - d.AV) // 2)
	local tx = d.PROF
	-- (name, level, and the level's bar under them, all well inside the card: the bar on a track you can see)
	local py = if S.phone then d.PROF * 0.09 else d.PROF * 0.16
	local pg = if S.phone then 2 else 8
	prof.name.Position = UDim2.fromOffset(tx, py); prof.name.Size = UDim2.new(1, -tx - 12, 0, d.prof + 4); prof.name.TextSize = d.prof
	prof.lvl.Position = UDim2.fromOffset(tx, py + d.prof + pg); prof.lvl.Size = UDim2.new(1, -tx - 12, 0, d.lvl + 2); prof.lvl.TextSize = d.lvl
	prof.track.Position = UDim2.fromOffset(tx, py + d.prof + pg + d.lvl + (if S.phone then 5 else 10)); prof.track.Size = UDim2.new(1, -tx - 18, 0, if S.phone then 6 else 8)
	prof.track.BackgroundColor3 = Color3.fromRGB(58, 58, 63)
	search.box.Parent.Position = UDim2.fromOffset(0, d.PROF + gap); search.box.Parent.Size = UDim2.new(1, 0, 0, d.SEARCH)
	local ic = d.SEARCH * 0.36
	search.icon.Size = UDim2.fromOffset(ic, ic); search.icon.Position = UDim2.fromOffset(d.SEARCH * 0.32, d.SEARCH * 0.27)
	search.box.Position = UDim2.fromOffset(d.SEARCH * 0.9, 0); search.box.Size = UDim2.new(1, -d.SEARCH * 1.8, 1, 0); search.box.TextSize = d.search
	search.clear.Size = UDim2.fromOffset(d.SEARCH * 0.6, d.SEARCH * 0.6); search.clear.Position = UDim2.new(1, -d.SEARCH * 0.2, 0.5, 0)
	local ly = d.PROF + gap + d.SEARCH + gap
	listPlate.Position = UDim2.fromOffset(0, ly); listPlate.Size = UDim2.new(1, 0, 0, colH - ly)
	local lp = listPlate:FindFirstChildOfClass("UIPadding")
	local ip = if S.phone then 8 else 12
	lp.PaddingTop = UDim.new(0, ip); lp.PaddingBottom = UDim.new(0, ip); lp.PaddingLeft = UDim.new(0, ip); lp.PaddingRight = UDim.new(0, ip)
	list:FindFirstChildOfClass("UIListLayout").Padding = UDim.new(0, if S.phone then 5 else 6)
	list:FindFirstChildOfClass("UIPadding").PaddingRight = UDim.new(0, if S.phone then 6 else 10)
	list.ScrollBarThickness = if S.phone then 3 else 4
	noMatch.TextSize = d.cap + 2
	for _, h in heads do
		h.Size = UDim2.new(1, 0, 0, d.HDR)
		local w = h:FindFirstChild("Word") :: TextLabel
		w.TextSize = d.hdr
	end
	local picW = math.floor(d.ROW * 2.6)
	local ks = math.floor(d.ROW * 0.38)
	for _, r in rows do
		r.btn.Size = UDim2.new(1, 0, 0, d.ROW)
		r.name.TextSize = d.rowTxt
		-- (12 Dec, the comparer: the weapon on the left, bigger, its name laid over its right half, as a game's list)
		local nx = math.floor(picW * 1.35 * 0.42)
		r.cap.TextSize = d.cap; r.cap.Position = UDim2.fromOffset(nx, d.ROW * 0.58); r.cap.Size = UDim2.new(1, -nx - 10, 0, d.ROW * 0.28)
		r.key.Size = UDim2.fromOffset(ks, ks); r.key.Position = UDim2.new(1, -8, 0.5, 0); r.keyT.TextSize = math.floor(ks * 0.56)
		r.pic.AnchorPoint = Vector2.new(0, 0.5); r.pic.Position = UDim2.new(0, 0, 0.5, 0); r.pic.Size = UDim2.fromOffset(math.floor(picW * 1.35), d.ROW - 2) -- (12 Dec: inside its own row, not hanging into the next)
		r.looks = "" -- (framed again at the new size)
		rowText(r)
	end
	-- right
	right.Visible = not sideOff
	right.Position = UDim2.fromOffset(W - pad - d.RW, top); right.Size = UDim2.fromOffset(d.RW, H - top - pad)
	card.col.Size = UDim2.new(1, 0, 1, -(d.EQ + gap))
	card.col:FindFirstChildOfClass("UIListLayout").Padding = UDim.new(0, gap)
	local q = if S.phone then 12 else 17
	for _, c in { card.info, card.stats } do
		local p = c:FindFirstChildOfClass("UIPadding")
		p.PaddingTop = UDim.new(0, q); p.PaddingBottom = UDim.new(0, q); p.PaddingLeft = UDim.new(0, q); p.PaddingRight = UDim.new(0, q)
	end
	for _, r in { card.ruleM, card.ruleA } do r.Size = UDim2.new(1, 0, 0, if S.phone then 17 else 29) end
	local cons = X.infoName:FindFirstChildOfClass("UITextSizeConstraint")
	if cons then cons.MaxTextSize = d.name end
	local kh = d.key
	card.lineRow.Size = UDim2.new(1, 0, 0, kh)
	card.key.Size = UDim2.fromOffset(kh, kh); card.keyT.TextSize = math.floor(kh * 0.56)
	local tk = touch() -- (a touch screen has no keys: no key cap)
	card.key.Visible = not tk
	local lx = if tk then 0 else kh + 10
	card.line.Position = UDim2.fromOffset(lx, 0); card.line.Size = UDim2.new(1, -lx, 1, 0); card.line.TextSize = d.line
	X.gimText.TextSize = d.desc
	if S.phone then -- (a phone: three lines of it at most)
		X.gimText.AutomaticSize = Enum.AutomaticSize.None; X.gimText.Size = UDim2.new(1, 0, 0, 3 * d.desc + 6)
		X.gimText.TextTruncate = Enum.TextTruncate.AtEnd
	else
		X.gimText.AutomaticSize = Enum.AutomaticSize.Y; X.gimText.Size = UDim2.new(1, 0, 0, 0)
		X.gimText.TextTruncate = Enum.TextTruncate.None
	end
	-- mastery
	local mb = card.mbox
	if mb then
		local th0 = if S.phone then 12 else 18
		local tileH, lblH = (if S.phone then 38 else 58), d.actS + 4
		local ry = d.actT + 12 + th0 + (if S.phone then 10 else 14)
		mb.Size = UDim2.new(1, 0, 0, ry + tileH + 4 + lblH)
		if card.rew then
			card.rew.Position = UDim2.fromOffset(0, ry); card.rew.Size = UDim2.new(1, 0, 0, tileH + 4 + lblH)
			local g = if S.phone then 6 else 10
			for _, r in card.tiles do
				local x = UDim2.new((r.i - 1) * 0.25, (r.i - 1) * g / 4, 0, 0)
				r.t.Position = x; r.t.Size = UDim2.new(0.25, -g * 0.75, 0, tileH)
				r.lbl.Position = x + UDim2.fromOffset(0, tileH + 4); r.lbl.Size = UDim2.new(0.25, -g * 0.75, 0, lblH); r.lbl.TextSize = d.actS
			end
		end
		local lv, xp, tr = mb:FindFirstChild("Level"), mb:FindFirstChild("Xp"), mb:FindFirstChild("Track")
		local th = if S.phone then 12 else 18
		if lv then lv.Position = UDim2.fromOffset(0, 0); lv.Size = UDim2.new(0.55, 0, 0, d.actT + 6); lv.TextSize = d.actT + 2; lv.FontFace = HEAVY; lv.TextColor3 = C.white end
		if xp then xp.Position = UDim2.new(0.45, 0, 0, 0); xp.Size = UDim2.new(0.55, 0, 0, d.actT + 6); xp.TextSize = d.actS; xp.FontFace = BOLD
			xp.TextXAlignment = Enum.TextXAlignment.Right; xp.TextColor3 = C.grey end
		if tr then tr.Position = UDim2.fromOffset(0, d.actT + 12); tr.Size = UDim2.new(1, 0, 0, th); tr.BackgroundColor3 = Color3.fromRGB(58, 58, 63); corner(tr, 1)
			local fl = tr:FindFirstChild("Fill"); if fl then corner(fl, 1) end end
	end
	-- STATS / BREAKDOWN: side by side (one alone: the width); a desktop's glyph beside its word, a phone's over it
	card.acts.Size = UDim2.new(1, 0, 0, d.act)
	local two = card.partsRow.row.Visible
	local gs = math.floor(d.act * (if S.phone then 0.3 else 0.34))
	for _, a in { card.statsRow, card.partsRow } do
		a.btn.Size = if two or a == card.partsRow then UDim2.new(0.5, -5, 1, 0) else UDim2.fromScale(1, 1)
		a.glyph.Size = UDim2.fromOffset(gs, gs)
		a.title.TextSize = d.actT
		if S.phone then
			a.glyph.AnchorPoint = Vector2.new(0.5, 0); a.glyph.Position = UDim2.new(0.5, 0, 0, 9)
			a.title.TextXAlignment = Enum.TextXAlignment.Center
			a.title.Position = UDim2.fromOffset(0, 9 + gs + 4); a.title.Size = UDim2.new(1, 0, 0, d.actT + 4)
		else
			a.glyph.AnchorPoint = Vector2.new(0, 0.5); a.glyph.Position = UDim2.new(0, 16, 0.5, 0)
			a.title.TextXAlignment = Enum.TextXAlignment.Left
			a.title.Position = UDim2.fromOffset(16 + gs + 12, 0); a.title.Size = UDim2.new(1, -(16 + gs + 16), 1, 0)
		end
	end
	-- the stats: in the column on a desktop, shown from the start (they fill it); on a phone they float left of it,
	-- over the weapon, when asked for
	if S.stats == nil then S.stats = not S.phone end
	local st = card.stats
	st.Visible = S.stats and not sideOff -- (round 5: a phone's open strip hides them with the columns, never over the strip)
	if S.phone then
		st.Parent = X.stage
		st.AnchorPoint = Vector2.new(1, 1)
		st.Position = UDim2.fromOffset(W - pad - d.RW - gap, H - pad - d.BARH - gap)
		st.Size = UDim2.fromOffset(250, 0)
		st.ZIndex = 8
	else
		st.Parent = card.col
		st.AnchorPoint = Vector2.new(0, 0); st.Position = UDim2.new(); st.Size = UDim2.new(1, 0, 0, 0)
	end
	for _, row in X.statRows do
		local f = row.name.Parent :: Frame
		f.Size = UDim2.new(1, 0, 0, if S.phone then 36 else 54)
		row.name.FontFace = BOLD; row.name.TextSize = d.actS; row.name.TextColor3 = C.grey
		row.name.Position = UDim2.fromOffset(0, 2); row.name.Size = UDim2.new(0.6, 0, 0, d.actS + 6)
		row.val.FontFace = HEAVY; row.val.TextSize = d.actT + 2; row.val.Position = UDim2.new(0.4, 0, 0, 0); row.val.Size = UDim2.new(0.6, 0, 0, d.actT + 6)
		local track = row.fill.Parent :: Frame
		track.BackgroundColor3 = Color3.fromRGB(40, 40, 45); track.Position = UDim2.fromOffset(0, if S.phone then 22 else 34); track.Size = UDim2.new(1, 0, 0, if S.phone then 8 else 12)
		corner(track, 1); corner(row.fill, 1)
		row.fill.BackgroundColor3 = C.white
		-- (12 Dec, the critics: "bars with no scale": each bar in five steps, four dark cuts across it)
		if not track:FindFirstChild("Step1") then
			for i = 1, 4 do
				new("Frame", { Name = "Step" .. i, BackgroundColor3 = Color3.fromRGB(26, 26, 30), BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0),
					Position = UDim2.fromScale(i / 5, 0), Size = UDim2.new(0, 3, 1, 0), ZIndex = row.fill.ZIndex + 1 }, track)
			end
		end
	end
	-- EQUIP
	card.eq.Size = UDim2.new(1, 0, 0, d.EQ)
	X.equipBtn.face.TextSize = d.eqTxt
	X.brassBtn.face.TextSize = d.eqTxt - 2
	-- the centre and the bottom
	local cx0 = pad + d.LW + gap
	local cx1 = W - pad - d.RW - gap
	local mid = (cx0 + cx1) / 2
	local apart = d.gap * 2 -- (Back leaves the screen; the other four dress the weapon: a gap between)
	-- (a phone's open strip hides the columns: the buttons take the whole width, so six keep their size: 12 Dec)
	local sp = math.min(d.SP, ((if sideOff then W - 2 * pad else cx1 - cx0) - 20 - apart) / #order)
	local wsz = if sp < 80 then d.word - 2 else d.word -- (six on a phone between its columns: EFFECTS clear of HAT)
	local barW = sp * #order + 16 + apart
	local barTop = H - pad - d.BARH
	barRoot.Position = UDim2.fromOffset(mid - barW / 2, barTop); barRoot.Size = UDim2.fromOffset(barW, d.BARH)
	barPlate.Visible = false -- (no tray: the circles stand on their own, each word under its circle)
	local rbD = math.min(d.RB, sp - 8)
	for _, id in order do
		local b = rb[id]
		local x = 8 + sp * (b.i - 0.5) + (if id == "back" then 0 else apart)
		b.btn.Size = UDim2.fromOffset(rbD, rbD); b.btn.Position = UDim2.fromOffset(x, rbD / 2)
		b.shade.Size = UDim2.fromOffset(rbD, rbD); b.shade.Position = UDim2.fromOffset(x, rbD / 2 + (if S.phone then 3 else 5))
		b.word.Position = UDim2.fromOffset(x, rbD - math.floor(d.word * 0.5)); b.word.Size = UDim2.fromOffset(sp, wsz + 4); b.word.TextSize = wsz -- (12 Dec: on the circle's foot)
		if TRAYS[id] then
			local dot = X.News.tabDots and X.News.tabDots[TRAYS[id]]
			if dot then
				dot.Parent = b.btn; dot.AnchorPoint = Vector2.new(1, 0); dot.Position = UDim2.new(1, -2, 0, 2); dot.ZIndex = 11
				dot.Size = UDim2.fromOffset(14, 14); corner(dot, 1)
			end
		end
	end
	local circleTop = barTop
	-- the open strip: over the buttons, between the columns, clear of them (a phone: the whole width)
	S.strip = { x0 = if sideOff then pad else cx0 + 8, x1 = if sideOff then W - pad else cx1 - 8,
		bottom = circleTop - (if S.phone then 16 else 22), cap = if S.phone then 1.35 else 1.3 } -- (12 Dec: phone 1.1 -> 1.35, the critics: half the width empty)
	local trayTop = S.strip.bottom
	-- (a phone's touch sizes in the wraps strip: its filters and mode words reach up or down into the empty half of
	-- the header row, so each takes a thumb; the page arrows wider)
	if S.tap then
		local ph = S.phone
		for _, b in S.tap.filters do
			b.Position = UDim2.fromOffset(b.Position.X.Offset, if ph then 4 else 45)
			b.Size = UDim2.fromOffset(b.Size.X.Offset, if ph then 64 else 22)
			b.TextYAlignment = if ph then Enum.TextYAlignment.Bottom else Enum.TextYAlignment.Center
			local up = b:FindFirstChild("TapPad") :: UIPadding?
			if up then up.PaddingBottom = UDim.new(0, if ph then 4 else 0) end
		end
		for _, f in S.tap.modes do
			local holder = f.Parent :: Frame
			holder.Size = UDim2.fromOffset(148, if ph then 40 else 30) -- (12 Dec: a switch, words centred; a phone's a little taller)
			f.TextYAlignment = Enum.TextYAlignment.Center
			local mk = f:FindFirstChild("Mark") :: Frame?
			if mk then mk.Position = if ph then UDim2.new(0.5, 0, 0, 27) else UDim2.new(0.5, 0, 1, -3) end
		end
		for _, a in S.tap.arrows do a.Size = UDim2.fromOffset(32, if ph then 80 else 64) end -- (12 Dec: in its gutter beside the cards, never over them)
	end
	for t, h in X.bars do
		local hh = fitStrip(t, h)
		if t == S.tabId then
			trayTop = S.strip.bottom - hh
		end
		for _, dd in h:GetDescendants() do
			if dd:IsA("TextLabel") and string.sub(dd.Text, 1, 6) == "Hover " then dd.Visible = false end -- (how-to lines: the strip is narrower now)
		end
	end
	-- the weapon: big in the room between the columns, above the buttons (or the open strip). its box runs on under
	-- the columns, so a long weapon passes behind them rather than being cut off at an edge
	local py0 = if S.phone then pad else top
	if S.tName then
		S.tName.Visible = sideOff and not S.pill -- (12 Dec, both critics: a phone's strip shows the item's pill, as a desktop)
		if sideOff then
			local ts = math.floor(d.name * 0.9) -- (12 Dec: was 0.62, "a debug label")
			S.tName.TextSize = ts
			S.tName.Position = UDim2.fromOffset(W / 2, pad); S.tName.Size = UDim2.fromOffset(W - 2 * pad, ts + 6)
			py0 = pad + (if S.pill then math.floor(66 * 0.7 * 0.8) else math.floor(ts * 0.55)) -- (the weapon gets the height)
		end
	end
	local py1 = (if tray then trayTop else circleTop) - gap
	local ix0, ix1 = if sideOff then pad else cx0, if sideOff then W - pad else cx1
	if S.pill then -- (the shown item's pill: the top of the room between the columns, over the weapon; a desktop's)
		local inRow = S.phone and sideOff -- (a phone: one row, the white line inside the dark pill, smaller)
		S.pill.sub.Parent = if inRow then S.pill.p else S.pill.p.Parent
		S.pill.sub.LayoutOrder = 3
		local pk = S.pill.p:FindFirstChild("PillScale") or new("UIScale", { Name = "PillScale" }, S.pill.p)
		pk.Scale = if inRow then 0.7 else 1
		S.pill.p.Position = UDim2.fromOffset((ix0 + ix1) / 2, if inRow then pad else py0 + 2)
		S.pill.sub.Position = UDim2.fromOffset((ix0 + ix1) / 2, py0 + 76)
		if not tray then S.pill.p.Visible = false; S.pill.sub.Visible = false end
		for _, hv in S.hdr or {} do hv.Visible = S.phone == true end -- (a strip's own name line: the pill says it)
	end
	local half = math.min(mid, W - mid)
	X.previewBox.Position = UDim2.fromOffset(mid - half, py0); X.previewBox.Size = UDim2.fromOffset(2 * half, py1 - py0)
	-- (framed on the room's width, or on its height when a strip makes it short, so the weapon is never cut off)
	local span = math.max(1, math.min(ix1 - ix0, (py1 - py0) * (if S.phone then 1.6 else 1.35)))
	local old = math.clamp((if S.phone then 6 else 6.6) * (py1 - py0) / (2 * math.tan(math.rad(15)) * span), 5, 30)
	-- (round 5: then filled to the weapon's own outline, gunDist; a phone's open strip lays it flatter, so it's wider)
	S.fr = { roomW = ix1 - ix0, boxH = math.max(1, py1 - py0), fw = if sideOff then 0.84 elseif S.phone then 1 else 0.94,
		fh = if sideOff then 0.97 elseif tray then 0.92 else 0.86, dmin = old / (if sideOff then 2.4 else 1.45) } -- (a phone's open strip: let it come closer)
	S.rollT = if sideOff then -0.1 elseif tray then -0.24 else -0.42 -- (12 Dec: flatter over an open strip, so it's framed bigger)
	S.distT = gunDist() or old
	if not S.dist then
		S.dist = S.distT
		X.vcam.CFrame = CFrame.lookAt(Vector3.new(0, 0.1, 1).Unit * S.dist, Vector3.zero)
	end
	-- the training line and the save line, top middle / top right
	tryL.Position = UDim2.fromOffset(W / 2, top); tryL.Size = UDim2.fromOffset(900, d.line + 8); tryL.TextSize = d.line + 3
	X.saveLbl.AnchorPoint = Vector2.new(1, 0); X.saveLbl.Position = UDim2.fromOffset(W - pad, top); X.saveLbl.Size = UDim2.fromOffset(500, d.line + 6)
	X.saveLbl.TextSize = d.line
	task.defer(pics)
end

-- the canvas for this screen: 1080 (a phone 560) points tall, as wide as the screen's safe area, centred in it
function F.fit()
	if not F.ok then return end
	local v = Theme.view()
	local ph = phone(v)
	local d = if ph then DP else DD
	local k = v.Y / d.H
	if v.X / k < d.minW then k = v.X / d.minW end
	local W, H = math.floor(v.X / k + 0.5), math.floor(v.Y / k + 0.5)
	local l, t, r, b = Theme.insets()
	X.uiScale.Scale = k
	X.stage.Size = UDim2.fromOffset(W, H)
	X.stage.Position = UDim2.new(0.5, (l - r) / 2, 0.5, (t - b) / 2)
	local tab = X.getTab()
	local top = topClear(k, H)
	if W ~= S.W or H ~= S.H or ph ~= S.phone or tab ~= S.tabId or math.abs(top - S.top) > 1 then
		S.W, S.H, S.phone, S.tabId, S.top = W, H, ph, tab, top
		X.News.guard("frame place", place)
	end
end

-- after each of LoadoutUI's refreshes
local function tidyStats()
	-- (the bars alone: no slot-average ticks or their footnote; a weapon that never reloads says so, with no bar)
	if X.News.avgNote then X.News.avgNote.Visible = false end
	for _, row in X.statRows do
		if row.tick then row.tick.Visible = false end
		row.fill.Parent.Visible = true
		if row.val.Text == "no reload" then tween(row.fill, 0.2, { Size = UDim2.fromScale(1, 1) }) end -- (round 5: never reloads, the full bar)
	end
end
function F.refresh()
	if not F.ok then return end
	X.News.guard("stats tidy", tidyStats)
	local p = X.pick()
	for _, r in rows do
		X.News.guard("list row " .. r.e.id, function()
			local focused = X.state.focus == r.e.id
			r.st.Transparency = if focused then 0 else 1
			r.look()
			local s, col, usable = rowCaption(r, p)
			-- (carried: a desktop shows the key cap, a touch screen the word)
			r.on = p[r.e.slot] == r.e.id
			r.key.Visible = r.on and not touch()
			if r.on then
				r.keyT.Text = string.match(s, "(%w+)$") or ""
				s = "EQUIPPED" -- (round 5: on a desktop too, beside its key cap)
				col = C.accentText
			end
			r.look()
			r.cap.Text = s; r.cap.TextColor3 = col
			r.name.TextColor3 = if usable then C.white elseif r.e.live then C.grey else C.dim
			for _, d in r.pic:GetChildren() do if d:IsA("ViewportFrame") then d.ImageTransparency = if usable then 0 else 0.45 end end
			r.cap.Visible = s ~= ""
			rowText(r)
		end)
	end
	if S.tName then
		for _, r in rows do if r.e.id == X.state.focus then S.tName.Text = r.e.name end end
	end
	if S.focus ~= X.state.focus then
		S.focus = X.state.focus
		task.defer(function()
			for _, r in rows do
				if r.e.id ~= S.focus or not r.btn.Visible then continue end
				-- (screen pixels to the canvas's own: the stage's UIScale)
				local k = math.max(0.01, X.uiScale.Scale)
				local y = (r.btn.AbsolutePosition.Y - list.AbsolutePosition.Y) / k + list.CanvasPosition.Y
				local h, wh = r.btn.AbsoluteSize.Y / k, list.AbsoluteWindowSize.Y / k
				local cy = list.CanvasPosition.Y
				if y < cy then list.CanvasPosition = Vector2.new(0, math.max(0, y - h))
				elseif y + h > cy + wh then list.CanvasPosition = Vector2.new(0, y + 2 * h - wh) end
			end
			pics()
		end)
	end
	pics()
	local e = Roster.byId[X.state.focus] or Roster.byId[p[X.state.slot]]
	if e then
		card.line.Text = (SLOTWORD[e.slot] or "") .. (if e.live then "" else "     COMING SOON")
		card.keyT.Text = if e.slot == "utility" then "G" else tostring(X.keyOf(e.slot))
		X.News.guard("round buttons", thumbs, e)
		X.News.guard("rewards", rewards, e)
	end
	-- the profile's level
	X.News.guard("profile", function()
		local Ranks = require(Shared:WaitForChild("Ranks")) :: any
		local xp = tonumber(me:GetAttribute("Xp")) or 0
		local lv = tonumber(me:GetAttribute("Level")) or Ranks.levelOf(xp)
		prof.lvl.Text = "LEVEL " .. lv
		local a, b = Ranks.xpForLevel(lv), Ranks.xpForLevel(lv + 1)
		prof.fill.Size = UDim2.fromScale(math.clamp((xp - a) / math.max(1, b - a), 0, 1), 1)
	end)
	-- EQUIP: the whole row, or halves with the coins button
	local half = X.brassBtn.holder.Visible
	X.equipBtn.holder.Position = UDim2.new()
	X.equipBtn.holder.Size = if half then UDim2.new(0.5, -5, 1, 0) else UDim2.fromScale(1, 1)
	X.brassBtn.holder.Position = UDim2.new(0.5, 5, 0, 0); X.brassBtn.holder.Size = UDim2.new(0.5, -5, 1, 0)
	if touch() then -- (no keys to name on a touch screen)
		local f = X.equipBtn.face
		local t2 = string.gsub(string.gsub(f.Text, " ON KEY %w+$", ""), " ON G$", "")
		if t2 ~= f.Text then f.Text = t2 end
	end
	-- (EQUIP with nothing to do - it's on already, or can't be: outlined, quiet)
	local off = not X.equipBtn.enabled
	-- (11 Dec: on already = a filled dark button with a tick, not an empty outline that reads as broken)
	if off then
		X.equipBtn.base = C.rowHi; X.equipBtn.face.BackgroundColor3 = C.rowHi; X.equipBtn.face.TextColor3 = C.white
		local f = X.equipBtn.face
		if string.sub(f.Text, 1, 8) == "EQUIPPED" then f.Text = "\u{2713}  " .. f.Text end
	end
	local offLine = X.equipBtn.face:FindFirstChild("Off") :: UIStroke?
	if offLine then offLine.Transparency = 1 end
	card.mast.Visible = card.mbox ~= nil and card.mbox.Visible
	card.ruleM.Visible = card.mast.Visible
	-- (the name big: on two lines if it needs them, a size down only past that)
	X.News.guard("name fit", function()
		local d = if S.phone then DP else DD
		local w = d.RW - 2 * (if S.phone then 12 else 17)
		local TS = game:GetService("TextService")
		local n = X.infoName
		n.TextScaled = false; n.TextWrapped = true
		n.TextXAlignment = Enum.TextXAlignment.Left; n.TextYAlignment = Enum.TextYAlignment.Top
		local size, b = d.name, Vector2.zero
		while size > 12 do
			b = TS:GetTextSize(n.Text, size, Enum.Font.GothamBlack, Vector2.new(w, 4000))
			if b.X <= w and b.Y <= size * 2.6 then break end
			size -= 1
		end
		n.TextSize = size
		n.Size = UDim2.new(1, 0, 0, math.ceil(b.Y) + 2)
	end)
	tryL.Text = X.subtitle.Text; tryL.Visible = X.subtitle.Text ~= ""; tryL.TextColor3 = C.white
	lit(card.statsRow, S.stats)
end

-- ------------------------------------------------------------------ build
function F.build(ctx: any)
	X = ctx
	local N = ctx.News
	local stage = ctx.stage
	-- the old screen's own pieces that this layout replaces
	ctx.titleBox.Visible = false
	ctx.done.holder.Visible = false
	ctx.flairBtn.holder.Visible = false
	for _, c in ctx.cards do c.holder.Visible = false end
	ctx.armHolder.Visible = false
	for _, b in ctx.tabBtns do b.holder.Visible = false end
	table.clear(ctx.panelsIn) -- (its slide-in: ours below)
	-- the look behind: the room alive, softly blurred, a little darker (the weapon reads over it)
	N.dim, N.sat = 0.5, -0.3
	-- (the weapon a little less flat: less fill light, so its key light gives it shape)
	local hv = ctx.vcam and ctx.vcam.Parent
	if hv and hv:IsA("ViewportFrame") then hv.Ambient = Color3.fromRGB(118, 121, 132); hv.LightColor = Color3.fromRGB(255, 247, 236) end
	-- the weapon: big, lying on a slant, its muzzle up to the left, barely swaying (the owner's reference)
	N.roll, N.lift, N.yaw0, N.sway = -0.42, -0.2, 0.18, 0.09

	-- the left column
	left = new("Frame", { Name = "FrameLeft", BackgroundTransparency = 1, ZIndex = 5 }, stage)
	prof.box = plate(left, "Profile")
	prof.av = new("ImageLabel", { Name = "Headshot", BackgroundColor3 = C.row, BorderSizePixel = 0, ScaleType = Enum.ScaleType.Crop }, prof.box)
	corner(prof.av, 10)
	prof.name = text(prof.box, "Name", me.DisplayName, HEAVY, C.white)
	prof.name.TextTruncate = Enum.TextTruncate.AtEnd
	prof.lvl = text(prof.box, "Level", "", BOLD, C.grey)
	prof.track = new("Frame", { Name = "Track", BackgroundColor3 = C.row, BorderSizePixel = 0 }, prof.box)
	corner(prof.track, 1)
	prof.fill = new("Frame", { Name = "Fill", BackgroundColor3 = C.white, BorderSizePixel = 0, Size = UDim2.fromScale(0, 1) }, prof.track)
	corner(prof.fill, 1)
	task.spawn(function()
		local ok, img = pcall(function()
			return Players:GetUserThumbnailAsync(math.max(1, me.UserId), Enum.ThumbnailType.HeadShot, Enum.ThumbnailSize.Size150x150)
		end)
		if ok and type(img) == "string" and me.UserId > 0 then prof.av.Image = img end
	end)
	local sp = plate(left, "Search")
	search.icon = new("Frame", { Name = "Glass", BackgroundTransparency = 1 }, sp)
	local ring = new("Frame", { Name = "Ring", BackgroundTransparency = 1, Size = UDim2.fromScale(0.78, 0.78) }, search.icon)
	corner(ring, 1)
	new("UIStroke", { Color = C.grey, Thickness = 2.5 }, ring)
	bar(search.icon, "Handle", C.grey, UDim2.fromScale(0.42, 0.13), 45, UDim2.fromScale(0.86, 0.86))
	search.box = new("TextBox", { Name = "Box", BackgroundTransparency = 1, Text = "", PlaceholderText = "Search weapons",
		PlaceholderColor3 = C.dim, TextColor3 = C.white, FontFace = MED, ClearTextOnFocus = false, TextXAlignment = Enum.TextXAlignment.Left,
		TextTruncate = Enum.TextTruncate.AtEnd, Selectable = true }, sp)
	search.clear = new("TextButton", { Name = "Clear", Text = "", AutoButtonColor = false, BackgroundColor3 = C.row, AnchorPoint = Vector2.new(1, 0.5),
		Visible = false, BorderSizePixel = 0 }, sp)
	corner(search.clear, 1)
	glyphX(search.clear, C.grey, 1.1, 1)
	search.clear.MouseButton1Click:Connect(function() search.box.Text = "" end)
	search.box:GetPropertyChangedSignal("Text"):Connect(function() filter(); task.defer(pics) end)
	listPlate = plate(left, "ListPlate")
	new("UIPadding", {}, listPlate)
	list = new("ScrollingFrame", { Name = "List", BackgroundTransparency = 1, BorderSizePixel = 0, Size = UDim2.fromScale(1, 1),
		CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y, ScrollingDirection = Enum.ScrollingDirection.Y,
		ScrollBarImageColor3 = C.dim, VerticalScrollBarInset = Enum.ScrollBarInset.None, Selectable = false }, listPlate)
	new("UIListLayout", { SortOrder = Enum.SortOrder.LayoutOrder }, list)
	new("UIPadding", {}, list)
	noMatch = text(listPlate, "NoMatch", "No weapon by that name", MED, C.grey, Enum.TextXAlignment.Center)
	noMatch.Size = UDim2.new(1, 0, 0, 40); noMatch.Visible = false
	buildList()

	-- the right column: one block from the top (the name, its slot and key, what it does; mastery; STATS and
	-- BREAKDOWN), the stats under it when asked for, EQUIP at the foot
	right = new("Frame", { Name = "FrameRight", BackgroundTransparency = 1, ZIndex = 5 }, stage)
	card.col = new("Frame", { Name = "Stack", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, right)
	new("UIListLayout", { SortOrder = Enum.SortOrder.LayoutOrder }, card.col)
	local function auto(f: Frame) f.Size = UDim2.new(1, 0, 0, 0); f.AutomaticSize = Enum.AutomaticSize.Y end
	card.info = plate(card.col, "InfoCard"); card.info.LayoutOrder = 1; auto(card.info)
	new("UIPadding", {}, card.info)
	new("UIListLayout", { SortOrder = Enum.SortOrder.LayoutOrder }, card.info)
	local function section(name: string, order: number): Frame
		local f = new("Frame", { Name = name, BackgroundTransparency = 1, LayoutOrder = order }, card.info)
		auto(f)
		new("UIListLayout", { SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0, 8) }, f)
		return f
	end
	local function rule(name: string, order: number): Frame
		local f = new("Frame", { Name = name, BackgroundTransparency = 1, LayoutOrder = order, Size = UDim2.new(1, 0, 0, 29) }, card.info)
		new("Frame", { Name = "Line", BackgroundColor3 = C.line, BorderSizePixel = 0, AnchorPoint = Vector2.new(0, 0.5),
			Position = UDim2.fromScale(0, 0.5), Size = UDim2.new(1, 0, 0, 1) }, f)
		return f
	end
	card.name = section("Name", 1)
	ctx.infoName.Parent = card.name; ctx.infoName.LayoutOrder = 1; ctx.infoName.Position = UDim2.new()
	ctx.infoName.FontFace = HEAVY; ctx.infoName.TextColor3 = C.white
	-- (its slot, and the key it's on as a key cap)
	card.lineRow = new("Frame", { Name = "SlotLine", BackgroundTransparency = 1, LayoutOrder = 2 }, card.name)
	card.key = new("Frame", { Name = "Key", BackgroundColor3 = C.row, BorderSizePixel = 0 }, card.lineRow)
	corner(card.key, 6)
	new("UIStroke", { Color = C.white, Thickness = 1, Transparency = 0.6, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, card.key)
	card.keyT = text(card.key, "Cap", "", HEAVY, C.white, Enum.TextXAlignment.Center)
	card.keyT.Size = UDim2.fromScale(1, 1)
	card.line = text(card.lineRow, "Slot", "", BOLD, C.grey)
	ctx.gimText.Parent = card.name; ctx.gimText.LayoutOrder = 3; ctx.gimText.FontFace = MED; ctx.gimText.TextColor3 = Color3.fromRGB(216, 216, 220)
	ctx.gimText.Size = UDim2.new(1, 0, 0, 0)
	card.ruleM = rule("RuleM", 2)
	card.mast = section("Mastery", 3)
	card.mbox = ctx.info:FindFirstChild("Mastery")
	if card.mbox then
		card.mbox.Parent = card.mast; card.mbox.Position = UDim2.new()
		local fl = card.mbox:FindFirstChild("Track") and card.mbox.Track:FindFirstChild("Fill")
		if fl then
			local function purple() if fl.BackgroundColor3 ~= C.white then fl.BackgroundColor3 = C.white end end -- (white like the stats bars, 11 Dec)
			fl:GetPropertyChangedSignal("BackgroundColor3"):Connect(purple); purple()
		end
		card.mbox:GetPropertyChangedSignal("Visible"):Connect(function() card.mast.Visible = card.mbox.Visible; card.ruleM.Visible = card.mbox.Visible end)
		-- (its one-camo "next" line gives way to all four rewards)
		local park = new("Frame", { Name = "Parked", Visible = false }, card.mbox)
		for _, n in { "Camo", "Next" } do local o = card.mbox:FindFirstChild(n); if o then o.Parent = park end end
		card.rew = new("Frame", { Name = "Rewards", BackgroundTransparency = 1 }, card.mbox)
		card.tiles = {}
		for i, c in Mastery.CAMOS do
			local t = new("Frame", { Name = "R" .. i, BackgroundTransparency = 1 }, card.rew)
			local sw = new("Frame", { Name = "Swatch", BorderSizePixel = 0, BackgroundColor3 = C.row, Size = UDim2.fromScale(1, 1) }, t)
			corner(sw, 8)
			local st = new("UIStroke", { Color = C.white, Thickness = 2, Transparency = 1, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, sw)
			local shade = new("Frame", { Name = "Shade", BorderSizePixel = 0, BackgroundColor3 = C.ink, BackgroundTransparency = 0.38,
				Size = UDim2.fromScale(1, 1), ZIndex = 2 }, t)
			corner(shade, 8)
			local lk = new("Frame", { Name = "Lock", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
				Size = UDim2.fromScale(0.5, 0.5), ZIndex = 3 }, shade)
			new("UIAspectRatioConstraint", { AspectRatio = 1 }, lk)
			local ring = new("Frame", { Name = "Shackle", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.02),
				Size = UDim2.fromScale(0.5, 0.62), ZIndex = 3 }, lk)
			corner(ring, 1)
			new("UIStroke", { Color = C.white, Thickness = 2.5 }, ring)
			local body = new("Frame", { Name = "Body", BorderSizePixel = 0, BackgroundColor3 = C.white, AnchorPoint = Vector2.new(0.5, 1),
				Position = UDim2.fromScale(0.5, 1), Size = UDim2.fromScale(0.8, 0.56), ZIndex = 4 }, lk)
			corner(body, 3)
			local lbl = text(card.rew, "L" .. i, "LV " .. c.level, BOLD, C.grey, Enum.TextXAlignment.Center)
			table.insert(card.tiles, { t = t, sw = sw, st = st, shade = shade, lbl = lbl, c = c, i = i, painted = false })
		end
		me:GetAttributeChangedSignal("Mastery"):Connect(function()
			local e = Roster.byId[X.state.focus]
			if e then rewards(e) end
		end)
	end
	card.ruleA = rule("RuleA", 4)
	card.acts = new("Frame", { Name = "Actions", BackgroundTransparency = 1, LayoutOrder = 5 }, card.info)
	new("UIListLayout", { SortOrder = Enum.SortOrder.LayoutOrder, FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0, 10) }, card.acts)
	card.statsRow = actionRow(card.acts, "Stats", 1, "Stats") -- (12 Dec, the comparer: title case, as a game's labels)
	glyphStats(card.statsRow.glyph)
	card.partsRow = actionRow(card.acts, "Breakdown", 2, "Breakdown")
	glyphParts(card.partsRow.glyph)
	card.stats = plate(card.col, "StatsCard"); card.stats.LayoutOrder = 2; auto(card.stats)
	new("UIPadding", {}, card.stats)
	new("UIListLayout", { SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0, 6) }, card.stats)
	card.stats.Visible = false
	ctx.words.Parent = card.stats; ctx.words.Position = UDim2.new(); ctx.words.Size = UDim2.new(1, 0, 0, 0); ctx.words.AutomaticSize = Enum.AutomaticSize.Y
	ctx.gimBox.Visible = false
	if N.avgNote then N.avgNote.FontFace = MED; N.avgNote.TextSize = 13 end
	local function statsToggle()
		S.stats = not S.stats
		card.stats.Visible = S.stats
		ctx.play("click")
		lit(card.statsRow, S.stats)
	end
	card.statsRow.btn.MouseButton1Click:Connect(statsToggle)
	card.partsRow.btn.MouseButton1Click:Connect(function()
		local xv = N.xv
		if xv and xv.plan then xv.toggle() end
	end)
	-- (gun-models' BREAKDOWN button: its X / pad Y still work; ours is the row's)
	if N.xv and N.xv.btn then
		local park = new("Frame", { Name = "Parked", Visible = false }, ctx.previewBox)
		N.xv.btn.Parent = park
	end
	card.eq = new("Frame", { Name = "EquipRow", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1) }, right)
	for _, b in { ctx.equipBtn, ctx.brassBtn } do
		b.holder.Parent = card.eq
		for _, c in b.holder:GetChildren() do if c ~= b.face then c:Destroy() end end -- (the old slanted ends)
		corner(b.face, 10)
		b.face.FontFace = HEAVY
		new("UIStroke", { Name = "Off", Color = C.white, Thickness = 1.5, Transparency = 1, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, b.face)
	end
	ctx.info.Parent.Visible = false

	-- the weapon's box sits under the columns (it runs on behind them)
	ctx.previewBox.ZIndex = math.min(ctx.previewBox.ZIndex, 2)

	-- the bottom: the round buttons, each with its word under it
	barRoot = new("Frame", { Name = "FrameBar", BackgroundTransparency = 1, ZIndex = 6 }, stage)
	barPlate = plate(barRoot, "Plate")
	corner(barPlate, 14)
	if ctx.bars.sights then table.insert(order, 4, "sight") end -- (12 Dec: SIGHT after WRAP, once the sights data is in the place)
	for i, id in order do roundButton(id, i) end

	-- the strips (skins, wraps, hats): the kit's plate, round corners
	for _, h in ctx.bars do
		local body = h:FindFirstChild("Body")
		if body then body.BackgroundColor3 = C.panel; body.BackgroundTransparency = PANEL_T; corner(body, 12) end
		h.ZIndex = 6
	end
	N.guard("strip dress", function()
		local TS = game:GetService("TextService")
		-- (the wraps strip is drawn 1000 wide: its filters evenly spaced by their words, the shown wrap's name short of
		-- the mode chips)
		local wb = ctx.bars.wraps
		local fl = {}
		for _, d in wb:GetDescendants() do
			if d:IsA("TextButton") and d.Position.Y.Offset == 45 and d.Position.X.Scale == 0 then table.insert(fl, d) end
			if d:IsA("TextLabel") and d.Position.X.Offset == 130 and d.Size.X.Offset == 420 then d.Size = UDim2.fromOffset(370, 26) end
		end
		table.sort(fl, function(x, y) return x.Position.X.Offset < y.Position.X.Offset end)
		local fx = 22
		for _, d in fl do
			local words = string.gsub(d.Text, "<[^>]+>", "")
			local w = TS:GetTextSize(words, d.TextSize, Enum.Font.GothamBold, Vector2.new(1000, 100)).X + 8
			d.Position = UDim2.fromOffset(fx, 45); d.Size = UDim2.fromOffset(w, 22)
			fx += w + 26
		end
		-- (round 5: the touch refs, for place(): filters, mode words, page arrows)
		S.tap = { filters = fl, modes = {}, arrows = {} }
		for _, d in fl do new("UIPadding", { Name = "TapPad" }, d) end
		for _, d in wb:GetDescendants() do
			if d:IsA("TextButton") and d.Parent and d.Parent:IsA("Frame") and d.Parent.Size.X.Offset == 148 and d.Parent.Size.Y.Offset == 30 then
				-- (12 Dec: the three are one switch: LoadoutUI fills the worn one light, the others dark)
				table.insert(S.tap.modes, d)
			end
		end
		for _, h in ctx.bars do
			for _, d in h:GetDescendants() do
				if d:IsA("TextButton") and (d.Text == "\u{2039}" or d.Text == "\u{203A}") then table.insert(S.tap.arrows, d) end
				-- (no stray bar under a strip; 12 Dec: at thickness 0 the bar still drew a 1 px hairline under the tiles, both
				-- critics' "a row taken out": its picture goes too)
				if d:IsA("ScrollingFrame") then d.ScrollBarThickness = 0; d.ScrollBarImageTransparency = 1 end
			end
		end
		-- (each strip's shown name just after its title, not at a fixed 130; cut short with dots in a narrow strip)
		S.hdr = {}
		for t, h in ctx.bars do
			local title, val = nil, nil
			for _, d in h:GetDescendants() do
				if d:IsA("TextLabel") and d.Position.Y.Offset == 12 and d.Position.X.Scale == 0 then
					if d.Position.X.Offset == 20 then title = d elseif d.Position.X.Offset == 130 then val = d end
				end
			end
			-- (12 Dec: over the first card, which starts past the left arrow's gutter)
			if title then title.TextSize = 25; title.Size = UDim2.fromOffset(160, 30); title.Position = UDim2.fromOffset(12 + 32 + 6, 12) end
			if title and val then
				local w = TS:GetTextSize(title.Text, title.TextSize, Enum.Font.GothamBlack, Vector2.new(1000, 100)).X
				val.Position = UDim2.fromOffset(12 + 32 + 6 + math.ceil(w) + 16, 12)
				val.TextTruncate = Enum.TextTruncate.AtEnd
				S.hdr[t] = val
			end
		end
		-- (the mode chips: their words alone, the little two-block pictures go)
		for _, d in wb:GetDescendants() do
			if d:IsA("Frame") and d.Size.X.Offset == 8 and (d.Size.Y.Offset == 10 or d.Size.Y.Offset == 6) then d.Visible = false end
			if d:IsA("UIPadding") and d.PaddingLeft.Offset == 16 and d.Parent and d.Parent:IsA("TextButton") then d.PaddingLeft = UDim.new(0, 0) end
		end
		-- (every card's words on one line, cut short with dots rather than broken in two; the mastery camos by their
		-- own names, their level badge says the rest; the factory card a steel chip and the factory skin the weapon
		-- itself, not a word on a blank; the worn one's tick a round purple badge)
		for t, h in ctx.bars do
			local row = stripRow(h)
			if not row then continue end
			row.ScrollBarThickness = 0; row.ScrollBarImageTransparency = 1 -- (its arrows page it; no hairline either)
			local function one(d: Instance)
				if d:IsA("UICorner") and d.CornerRadius.Scale == 0 and d.CornerRadius.Offset >= 3 and d.CornerRadius.Offset <= 8 then
					d.CornerRadius = UDim.new(0, 6) -- (every card the same corner)
					return
				end
				if not d:IsA("TextLabel") or d.Parent == row then return end
				if d.TextWrapped then d.TextWrapped = false; d.TextTruncate = Enum.TextTruncate.AtEnd end
				if t ~= "wraps" and d.Position.Y.Offset >= 90 and d.Size.Y.Offset <= 20 then
					-- (a skin's or hat's name under its card: two lines rather than cut short)
					d.TextScaled = false; d.TextSize = 13; d.TextWrapped = true; d.TextTruncate = Enum.TextTruncate.AtEnd
					d.Size = UDim2.fromOffset(d.Size.X.Offset, 34)
				end
				if string.sub(d.Text, 1, 8) == "Mastery " then d.Text = string.sub(d.Text, 9) end
				if d.Text == "\u{2713}" then
					d.BackgroundColor3 = C.white; d.BackgroundTransparency = 0; corner(d, 1); d.TextColor3 = C.ink
					d.TextSize = 18; d.TextStrokeTransparency = 1; d.FontFace = HEAVY
					d.AnchorPoint = Vector2.new(1, 0); d.Position = UDim2.new(1, -5, 0, 5); d.Size = UDim2.fromOffset(26, 26); d.ZIndex = 12
				elseif d.Text == "OG" and t == "wraps" then
					d.Visible = false
					local chip = d.Parent :: GuiObject
					if chip:IsA("GuiObject") then chip.BackgroundColor3 = Color3.fromRGB(128, 132, 146) end
				elseif d.Text == "DEFAULT" and t == "skins" then
					d.Visible = false
					local chip = d.Parent :: GuiObject
					local id = ctx.state.focus
					N.guard("default skin card", function()
						local sv, scam = ctx.viewport(chip, { Size = UDim2.new(1, 0, 1, -20), BackgroundTransparency = 1, ZIndex = 6, Ambient = Color3.fromRGB(170, 173, 182) })
						local m, rel = ctx.previewModel(id, nil, "default")
						if m then
							local wid, md = ctx.wrapOf(id)
							pcall(ctx.WeaponModels.wrap, m, wid, md)
							N.KS.lay(m, rel) -- (11 Dec: on the tiles' slant, framed to fit, as every skin tile)
							m.Parent = sv
							N.KS.fit(sv, scam, m, 0.03)
						end
					end)
				end
			end
			for _, d in row:GetDescendants() do one(d) end
			row.DescendantAdded:Connect(function(d) task.defer(one, d) end)
			-- (a strip as wide as its cards: placed again when they change)
			local lay = row:FindFirstChildOfClass("UIListLayout")
			if lay and t ~= "wraps" then
				lay:GetPropertyChangedSignal("AbsoluteContentSize"):Connect(function()
					if not ctx.gui.Enabled or not S.strip then return end
					if math.abs(stripWidth(t, h) - (S.iw[t] or 0)) > 2 then S.W = 0; F.fit() end
				end)
			end
		end
	end)

	-- the training line (TRY ANYTHING HERE) and the save line
	-- (round 5: a phone's open strip hides the columns: the weapon's name stays, over it)
	S.tName = text(stage, "StripWeapon", "", HEAVY, C.white, Enum.TextXAlignment.Center)
	S.tName.AnchorPoint = Vector2.new(0.5, 0); S.tName.ZIndex = 6; S.tName.Visible = false
	pillBuild(stage)
	X.News.pill = function(kind: string, name: string, rar: string?, line: string, id: string?)
		local P = S.pill
		-- (12 Dec, both critics: a big "Default" over the stage, or floating by a phone strip's title, read as a placeholder:
		-- a default (no rarity) has nothing to name, the weapon's own name is on the right)
		local hv = S.hdr and S.hdr[kind]
		if hv then
			hv.TextTransparency = if rar == nil then 1 else 0
			for _, c in hv:GetChildren() do if c:IsA("UIStroke") then c.Enabled = rar ~= nil end end
		end
		if not P or X.getTab() ~= kind then return end
		if rar == nil then -- (a default: the weapon's own name, its line says which default)
			local e = Roster.byId[X.state.focus]
			name = if e then e.name else name
			line = if kind == "skins" then "Default skin" elseif kind == "wraps" then "Default paint" elseif kind == "hats" then "No hat" else line
		end
		P.nm.Text = name
		local got = false
		X.News.guard("pill icon", function()
			local key = kind .. "|" .. tostring(id) .. "|" .. tostring(X.state.focus)
			if P.icKey == key then got = P.ic.Visible; return end
			for _, c in P.ic:GetChildren() do c:Destroy() end
			local attr = if kind == "skins" then "SkinId" elseif kind == "wraps" then "WrapId" elseif kind == "sights" then "SightId" else "HatId"
			local barF = X.bars[kind]
			local src: GuiObject? = nil
			if barF and id then
				for _, d in barF:GetDescendants() do
					if d:IsA("GuiObject") and d:GetAttribute(attr) == id and d.Visible then src = d; break end
				end
			end
			local chip = if src and src:IsA("TextButton") then src elseif src then src:FindFirstChildWhichIsA("TextButton") else nil
			if not chip or chip.AbsoluteSize.Y < 1 then P.icKey = ""; return end
			local c = chip:Clone()
			for _, d in c:GetDescendants() do
				if d:IsA("TextLabel") or d:IsA("TextButton") or d.Name == "Lock" or d.Name == "Padlock" or d.Name == "New" then d:Destroy() end
			end
			c.AnchorPoint = Vector2.new(0.5, 0.5); c.Position = UDim2.fromScale(0.5, 0.5); c.Active = false
			new("UIScale", { Scale = 60 / math.max(1, c.Size.Y.Offset) }, c)
			c.Parent = P.ic
			-- (a skin's picture is added a moment after its tile: try again next time until it's there)
			P.icKey = if kind ~= "skins" or c:FindFirstChildWhichIsA("ViewportFrame", true) then key else ""
			got = true
		end)
		P.ic.Visible = got
		P.sw.Visible = rar ~= nil and not got -- (a default has no rarity: no empty square; an icon says it all)
		local pd = P.p:FindFirstChildOfClass("UIPadding")
		if pd then pd.PaddingLeft = UDim.new(0, if rar or got then 10 else 20) end
		if rar then X.News.KS.tile(P.sw, X.News.KS.RARITY[rar] or "grey") end
		P.sub.Text = line
		P.p.Visible = true; P.sub.Visible = line ~= ""
	end
	new("UIStroke", { Color = C.ink, Thickness = 2, Transparency = 0.4 }, S.tName)
	-- (round 5: the weapon eases to its framing and its slant, and is framed again when it changes)
	game:GetService("RunService").Heartbeat:Connect(function(dt)
		if not ctx.gui.Enabled or not S.fr then return end
		if S.rollT and N.roll ~= S.rollT then
			N.roll += (S.rollT - N.roll) * math.min(1, dt * 7)
			if math.abs(S.rollT - N.roll) < 0.002 then N.roll = S.rollT end
		end
		local sh = N.shown
		local m = sh and sh.model
		if m ~= S.fm then S.fm = m; S.distT = gunDist() or S.distT end
		local to = S.distT
		if to and to ~= S.dist then
			local now = S.dist or to
			now += (to - now) * math.min(1, dt * 9)
			if math.abs(to - now) < 0.005 then now = to end
			S.dist = now
			X.vcam.CFrame = CFrame.lookAt(Vector3.new(0, 0.1, 1).Unit * now, Vector3.zero)
		end
	end)
	tryL = text(stage, "TryLine", "", BOLD, C.white, Enum.TextXAlignment.Center)
	tryL.AnchorPoint = Vector2.new(0.5, 0); tryL.ZIndex = 6
	new("UIStroke", { Color = C.ink, Thickness = 2, Transparency = 0.4 }, tryL)
	ctx.saveLbl.TextXAlignment = Enum.TextXAlignment.Right

	-- one family of words over the whole screen (11 Dec: every name, title and button word in the heavy round face with
	-- its dark edge; a reading line in the plain medium)
	local function face(o: Instance)
		if not (o:IsA("TextLabel") or o:IsA("TextButton") or o:IsA("TextBox")) then return end
		local f = (o :: any).FontFace :: Font
		local fam = f.Family
		local heavy = string.find(fam, "Oswald", 1, true) or string.find(fam, "BuilderExtended", 1, true) or string.find(fam, "Fredoka", 1, true)
		if heavy or f.Weight.Value >= Enum.FontWeight.SemiBold.Value then
			(o :: any).FontFace = HEAVY
			if not o:IsA("TextBox") then ink(o) end
		else
			(o :: any).FontFace = MED
		end
	end
	for _, d in ctx.gui:GetDescendants() do face(d) end
	ctx.gui.DescendantAdded:Connect(function(d) task.defer(face, d) end) -- (after its builder has set its own face)

	-- the slide-in: the columns from their sides, the bar from below
	ctx.gui:GetPropertyChangedSignal("Enabled"):Connect(function()
		if not ctx.gui.Enabled then return end
		S.W = 0 -- (placed again for this screen)
		F.fit()
		for _, it in { { left, -36, 0 }, { right, 36, 0 }, { barRoot, 0, 28 } } do
			local o, dx, dy = it[1], it[2], it[3]
			local to = o.Position
			o.Position = to + UDim2.fromOffset(dx, dy)
			tween(o, 0.24, { Position = to })
		end
		task.delay(0.3, pics)
		if search.box.Text ~= "" then search.box.Text = "" end
	end)
	-- BREAKDOWN's row is there while the weapon can come apart; its button white while it's apart
	game:GetService("RunService").Heartbeat:Connect(function()
		if not ctx.gui.Enabled then return end
		local xv = N.xv
		local can = xv ~= nil and xv.plan ~= nil
		if card.partsRow.row.Visible ~= can then card.partsRow.row.Visible = can; S.W = 0; F.fit() end
		local open = can and xv.isOpen()
		if card.partsRow.on ~= open then card.partsRow.on = open; lit(card.partsRow, open) end
	end)
	-- (Studio tests: the player attribute FrameTest = "tab:<skins|wraps|hats|sights|armory>" / "search:<words>" / "focus:<id>" /
	-- "stats" / "parts")
	if game:GetService("RunService"):IsStudio() then
		me:GetAttributeChangedSignal("FrameTest"):Connect(function()
			local v = me:GetAttribute("FrameTest")
			if type(v) ~= "string" then return end
			me:SetAttribute("FrameTest", nil)
			if string.sub(v, 1, 4) == "tab:" then ctx.setTab(string.sub(v, 5)); ctx.refresh()
			elseif string.sub(v, 1, 7) == "search:" then search.box.Text = string.sub(v, 8)
			elseif string.sub(v, 1, 6) == "focus:" then
				local e = Roster.byId[string.sub(v, 7)]
				if e then ctx.state.slot = e.slot; ctx.state.focus = e.id; ctx.refresh() end
			elseif v == "stats" then statsToggle()
			elseif v == "parts" and N.xv and N.xv.plan then N.xv.toggle() end
		end)
	end
	filter()
	F.ok = true
end

return F
