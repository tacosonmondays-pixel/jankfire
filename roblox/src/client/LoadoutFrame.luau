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
	panel = Color3.fromRGB(22, 23, 31),
	row = Color3.fromRGB(37, 38, 50),
	rowHi = Color3.fromRGB(52, 54, 69),
	pick = Color3.fromRGB(78, 80, 100),
	line = Color3.fromRGB(62, 64, 80),
	white = Color3.fromRGB(244, 244, 250),
	grey = Color3.fromRGB(170, 172, 188),
	dim = Color3.fromRGB(112, 114, 130),
	accent = Color3.fromRGB(124, 77, 236),
	accentText = Color3.fromRGB(181, 150, 255), -- (the purple, light enough to read as words on the dark)
	red = Color3.fromRGB(226, 36, 44),
	ink = Color3.fromRGB(10, 10, 14),
}
local PANEL_T = 0.08
local HEAVY = Font.fromEnum(Enum.Font.GothamBlack)
local BOLD = Font.fromEnum(Enum.Font.GothamBold)
local MED = Font.fromEnum(Enum.Font.GothamMedium)
local SLOTWORD = { primary = "PRIMARY", secondary = "SECONDARY", melee = "MELEE", utility = "GADGET" }

-- the two canvases: a desktop's 1080 tall, a phone's 560 (its words and buttons a size up for a thumb)
local DD = { H = 1080, minW = 1600, pad = 28, gap = 16, LW = 420, RW = 440, PROF = 104, AV = 80, SEARCH = 58, ROW = 70, HDR = 40,
	BARH = 62, RB = 92, SP = 128, name = 40, line = 15, desc = 17, rowTxt = 22, cap = 14, hdr = 18, word = 17, prof = 26, lvl = 15,
	search = 20, card = 16, EQ = 68, eqTxt = 24, act = 64, actT = 18, actS = 14, actB = 96 }
local DP = { H = 560, minW = 980, pad = 12, gap = 10, LW = 292, RW = 300, PROF = 66, AV = 50, SEARCH = 46, ROW = 60, HDR = 30,
	BARH = 46, RB = 66, SP = 88, name = 28, line = 13, desc = 14, rowTxt = 18, cap = 13, hdr = 15, word = 16, prof = 19, lvl = 13,
	search = 17, card = 11, EQ = 62, eqTxt = 21, act = 68, actT = 16, actS = 12, actB = 84 } -- (a thumb's 44 px: act - 8 >= 60 at k 0.73)

local X: any = nil -- (LoadoutUI's pieces and helpers: F.build's argument)
local S = { W = 0, H = 0, phone = false, top = 0, tab = "", stats = false, built = false }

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
local WORD = { back = "Back", skin = "Skin", wrap = "Wrap", hat = "Hat", effects = "Effects" }
local TRAYS = { skin = "skins", wrap = "wraps", hat = "hats" }

local function phone(v: Vector2): boolean
	local touch = (UIS.TouchEnabled and not UIS.KeyboardEnabled) or me:GetAttribute("TouchOn") == true
	return touch and math.min(v.X, v.Y) < 600
end

-- a weapon's picture in its own looks (as the old armory cards drew it), into a frame
local function gunPic(holder: Frame, id: string, tilt: number, fill: number, asp: number)
	for _, d in holder:GetChildren() do if d:IsA("ViewportFrame") then d:Destroy() end end
	local e = Roster.byId[id]
	if not e or not e.live then return end
	local pv, pc = X.viewport(holder, { Name = "Pic", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = holder.ZIndex })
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
		t.Size = UDim2.new(1, -8, 1, -4); t.Position = UDim2.fromOffset(4, 0)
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
			nm.TextTruncate = Enum.TextTruncate.AtEnd
			local cap = text(btn, "Cap", "", BOLD, C.grey)
			local pic = new("Frame", { Name = "PicBox", BackgroundTransparency = 1, AnchorPoint = Vector2.new(1, 0.5) }, btn)
			local r = { e = e, btn = btn, st = st, name = nm, cap = cap, pic = pic, looks = "", hover = false }
			table.insert(rows, r)
			local function look()
				local focused = X.state.focus == e.id
				btn.BackgroundColor3 = if focused then C.pick elseif r.hover then C.rowHi else C.row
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
local function roundButton(id: string, i: number)
	local btn = new("TextButton", { Name = "Round_" .. id, Text = "", AutoButtonColor = false, AnchorPoint = Vector2.new(0.5, 0.5),
		BackgroundColor3 = if id == "back" then C.red else C.row, BorderSizePixel = 0, ZIndex = 7, Selectable = true }, barRoot)
	corner(btn, 1)
	local ring = new("UIStroke", { Color = C.white, Thickness = 2, Transparency = 0.82, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, btn)
	local thumb = new("Frame", { Name = "Thumb", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 8 }, btn)
	local grow = new("UIScale", {}, btn)
	local word = text(barRoot, "Word_" .. id, WORD[id], BOLD, C.white, Enum.TextXAlignment.Center)
	word.ZIndex = 10; word.AnchorPoint = Vector2.new(0.5, 0)
	new("UIStroke", { Color = C.ink, Thickness = 2, Transparency = 0.35 }, word)
	local b = { id = id, btn = btn, ring = ring, thumb = thumb, word = word, key = "", grow = grow, i = i }
	rb[id] = b
	if id == "back" then glyphX(thumb, C.white, 1, 9)
	elseif id == "effects" then
		for k = 0, 3 do bar(thumb, "Ray" .. k, C.white, UDim2.fromScale(0.46, 0.09), k * 45, nil, 9) end
		new("Frame", { Name = "Core", BackgroundColor3 = C.row, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.16, 0.16), ZIndex = 10 }, thumb)
		corner(thumb:FindFirstChild("Core"), 1)
	end
	local function hov(on: boolean) tween(grow, 0.12, { Scale = if on then 1.08 else 1 }) end
	btn.MouseEnter:Connect(function() hov(true) end)
	btn.MouseLeave:Connect(function() hov(false) end)
	btn.SelectionGained:Connect(function() hov(true) end)
	btn.SelectionLost:Connect(function() hov(false) end)
	btn.MouseButton1Click:Connect(function()
		if id == "back" then X.setOpen(false); return end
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
		X.News.guard("skin button", gunPic, sk.thumb, e.id, 24, 1.05, 1)
	end
	-- Wrap: a disc of it (factory paint: an empty ring)
	local wr = rb.wrap
	if wr.key ~= wid then
		wr.key = wid
		for _, d in wr.thumb:GetChildren() do d:Destroy() end
		local disc = new("Frame", { Name = "Disc", BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.fromScale(0.6, 0.6), BackgroundColor3 = C.row, ZIndex = 9 }, wr.thumb)
		corner(disc, 1)
		if wid == "default" then
			new("UIStroke", { Color = C.grey, Thickness = 3 }, disc)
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
	-- Hat: the hat, turning a little (none: a plus)
	local ht = rb.hat
	local hid = X.hatOf(e.id)
	if ht.key ~= hid then
		ht.key = hid
		for _, d in ht.thumb:GetChildren() do d:Destroy() end
		if hid == "none" then
			bar(ht.thumb, "P1", C.grey, UDim2.fromScale(0.36, 0.08), 0, nil, 9)
			bar(ht.thumb, "P2", C.grey, UDim2.fromScale(0.36, 0.08), 90, nil, 9)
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
	-- the open strip's button: a white ring
	local tab = X.getTab()
	for id, b in rb do
		local on = TRAYS[id] ~= nil and TRAYS[id] == tab
		b.ring.Transparency = if on then 0 else 0.82
		b.ring.Thickness = if on then 3 else 2
		if id ~= "back" then b.btn.BackgroundColor3 = if on then C.rowHi else C.row end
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
local function actionRow(parent: Instance, name: string, order: number, title: string, sub: string): any
	local row = new("Frame", { Name = name, BackgroundTransparency = 1, LayoutOrder = order }, parent)
	local t = text(row, "Title", title, HEAVY, C.white)
	local s = text(row, "Sub", sub, MED, C.grey)
	local b = new("TextButton", { Name = "Go", Text = "", AutoButtonColor = false, BackgroundColor3 = C.accent, BorderSizePixel = 0,
		AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, 0, 0.5, 0), Selectable = true }, row)
	corner(b, 8)
	local g = new("Frame", { Name = "Glyph", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(0.5, 0.5) }, b)
	new("UIAspectRatioConstraint", { AspectRatio = 1 }, g)
	return { row = row, title = t, sub = s, btn = b, glyph = g }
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
	a.btn.BackgroundColor3 = if on then C.white else C.accent
	for _, d in a.glyph:GetChildren() do if d:IsA("Frame") then d.BackgroundColor3 = if on then C.accent else C.white end end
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

local function place()
	local d = if S.phone then DP else DD
	local W, H = S.W, S.H
	local pad, gap = d.pad, d.gap
	local top = math.max(pad, S.top + 6)
	local tray = S.tabId == "skins" or S.tabId == "wraps" or S.tabId == "hats"
	local sideOff = S.phone and tray -- (a phone's open strip takes the width: the columns step aside)
	-- left
	left.Visible = not sideOff
	left.Position = UDim2.fromOffset(pad, top); left.Size = UDim2.fromOffset(d.LW, H - top - pad)
	local colH = H - top - pad
	prof.box.Size = UDim2.new(1, 0, 0, d.PROF)
	prof.av.Size = UDim2.fromOffset(d.AV, d.AV); prof.av.Position = UDim2.fromOffset((d.PROF - d.AV) // 2, (d.PROF - d.AV) // 2)
	local tx = d.PROF
	prof.name.Position = UDim2.fromOffset(tx, d.PROF * 0.16); prof.name.Size = UDim2.new(1, -tx - 12, 0, d.prof + 4); prof.name.TextSize = d.prof
	prof.lvl.Position = UDim2.fromOffset(tx, d.PROF * 0.16 + d.prof + 8); prof.lvl.Size = UDim2.new(1, -tx - 12, 0, d.lvl + 2); prof.lvl.TextSize = d.lvl
	prof.track.Position = UDim2.fromOffset(tx, d.PROF * 0.16 + d.prof + 8 + d.lvl + (if S.phone then 6 else 10)); prof.track.Size = UDim2.new(1, -tx - 18, 0, if S.phone then 5 else 8)
	search.box.Parent.Position = UDim2.fromOffset(0, d.PROF + gap); search.box.Parent.Size = UDim2.new(1, 0, 0, d.SEARCH)
	local ic = d.SEARCH * 0.36
	search.icon.Size = UDim2.fromOffset(ic, ic); search.icon.Position = UDim2.fromOffset(d.SEARCH * 0.32, d.SEARCH * 0.27)
	search.box.Position = UDim2.fromOffset(d.SEARCH * 0.9, 0); search.box.Size = UDim2.new(1, -d.SEARCH * 1.8, 1, 0); search.box.TextSize = d.search
	search.clear.Size = UDim2.fromOffset(d.SEARCH * 0.6, d.SEARCH * 0.6); search.clear.Position = UDim2.new(1, -d.SEARCH * 0.2, 0.5, 0)
	local ly = d.PROF + gap + d.SEARCH + gap
	listPlate.Position = UDim2.fromOffset(0, ly); listPlate.Size = UDim2.new(1, 0, 0, colH - ly)
	local lp = listPlate:FindFirstChildOfClass("UIPadding")
	local ip = if S.phone then 6 else 10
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
	local picW = math.floor(d.ROW * 1.75)
	for _, r in rows do
		r.btn.Size = UDim2.new(1, 0, 0, d.ROW)
		r.name.TextSize = d.rowTxt; r.name.Position = UDim2.fromOffset(14, d.ROW * 0.14); r.name.Size = UDim2.new(1, -picW - 22, 0, d.ROW * 0.42)
		r.cap.TextSize = d.cap; r.cap.Position = UDim2.fromOffset(14, d.ROW * 0.58); r.cap.Size = UDim2.new(1, -picW - 22, 0, d.ROW * 0.28)
		r.pic.Position = UDim2.new(1, -4, 0.5, 0); r.pic.Size = UDim2.fromOffset(picW, d.ROW - 6)
		r.looks = "" -- (framed again at the new size)
	end
	-- right
	right.Visible = not sideOff
	right.Position = UDim2.fromOffset(W - pad - d.RW, top); right.Size = UDim2.fromOffset(d.RW, H - top - pad)
	right:FindFirstChildOfClass("UIListLayout").Padding = UDim.new(0, gap)
	for _, c in { card.name, card.stats, card.mast, card.acts } do
		local p = c:FindFirstChildOfClass("UIPadding")
		local q = if S.phone then 10 else 16
		p.PaddingTop = UDim.new(0, q); p.PaddingBottom = UDim.new(0, q); p.PaddingLeft = UDim.new(0, q); p.PaddingRight = UDim.new(0, q)
	end
	X.infoName.Size = UDim2.new(1, 0, 0, d.name + 6)
	local cons = X.infoName:FindFirstChildOfClass("UITextSizeConstraint")
	if cons then cons.MaxTextSize = d.name end
	card.line.TextSize = d.line; card.line.Size = UDim2.new(1, 0, 0, d.line + 4)
	X.gimText.TextSize = d.desc
	-- mastery
	local mb = card.mbox
	if mb then
		local th0 = if S.phone then 10 else 14
		local tileH, lblH = (if S.phone then 34 else 54), d.actS + 4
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
		local th = if S.phone then 10 else 14
		if lv then lv.Position = UDim2.fromOffset(0, 0); lv.Size = UDim2.new(0.55, 0, 0, d.actT + 6); lv.TextSize = d.actT + 2; lv.FontFace = HEAVY; lv.TextColor3 = C.white end
		if xp then xp.Position = UDim2.new(0.45, 0, 0, 0); xp.Size = UDim2.new(0.55, 0, 0, d.actT + 6); xp.TextSize = d.actS; xp.FontFace = BOLD
			xp.TextXAlignment = Enum.TextXAlignment.Right; xp.TextColor3 = C.grey end
		if tr then tr.Position = UDim2.fromOffset(0, d.actT + 12); tr.Size = UDim2.new(1, 0, 0, th); tr.BackgroundColor3 = C.row; corner(tr, 1)
			local fl = tr:FindFirstChild("Fill"); if fl then corner(fl, 1) end end
	end
	-- STATS / BREAKDOWN rows
	for _, a in { card.statsRow, card.partsRow } do
		a.row.Size = UDim2.new(1, 0, 0, d.act)
		a.title.TextSize = d.actT; a.title.Position = UDim2.fromOffset(0, d.act * 0.12); a.title.Size = UDim2.new(1, -d.actB - 12, 0, d.act * 0.42)
		a.sub.TextSize = d.actS; a.sub.Position = UDim2.fromOffset(0, d.act * 0.54); a.sub.Size = UDim2.new(1, -d.actB - 12, 0, d.act * 0.32)
		a.btn.Size = UDim2.fromOffset(d.actB, d.act - 8)
	end
	-- the stats: in the column on a desktop; on a phone they float left of it, over the weapon
	local st = card.stats
	if S.phone then
		st.Parent = X.stage
		st.AnchorPoint = Vector2.new(1, 1)
		st.Position = UDim2.fromOffset(W - pad - d.RW - gap, H - pad - d.BARH - d.RB * 0.6)
		st.Size = UDim2.fromOffset(250, 0)
		st.ZIndex = 8
	else
		st.Parent = right
		st.AnchorPoint = Vector2.new(0, 0); st.Position = UDim2.new(); st.Size = UDim2.new(1, 0, 0, 0)
	end
	for _, row in X.statRows do
		local f = row.name.Parent :: Frame
		f.Size = UDim2.new(1, 0, 0, if S.phone then 34 else 50)
		row.name.FontFace = BOLD; row.name.TextSize = d.actS; row.name.TextColor3 = C.grey
		row.name.Position = UDim2.fromOffset(0, 2); row.name.Size = UDim2.new(0.6, 0, 0, d.actS + 6)
		row.val.FontFace = HEAVY; row.val.TextSize = d.actT + 2; row.val.Position = UDim2.new(0.4, 0, 0, 0); row.val.Size = UDim2.new(0.6, 0, 0, d.actT + 6)
		local track = row.fill.Parent :: Frame
		track.BackgroundColor3 = C.row; track.Position = UDim2.fromOffset(0, if S.phone then 22 else 34); track.Size = UDim2.new(1, 0, 0, if S.phone then 5 else 8)
		corner(track, 1); corner(row.fill, 1)
		row.fill.BackgroundColor3 = C.white
	end
	-- EQUIP
	card.eq.Size = UDim2.new(1, 0, 0, d.EQ)
	X.equipBtn.face.TextSize = d.eqTxt
	X.brassBtn.face.TextSize = d.eqTxt - 2
	-- the centre and the bottom
	local cx0 = pad + d.LW + gap
	local cx1 = W - pad - d.RW - gap
	local mid = (cx0 + cx1) / 2
	local sp = math.min(d.SP, (cx1 - cx0 - 20) / #order)
	local barW = sp * #order + 16
	local barTop = H - pad - d.BARH
	barRoot.Position = UDim2.fromOffset(mid - barW / 2, barTop); barRoot.Size = UDim2.fromOffset(barW, d.BARH)
	barPlate.Size = UDim2.fromScale(1, 1)
	local rbD = math.min(d.RB, sp - 8)
	for _, id in order do
		local b = rb[id]
		local x = 8 + sp * (b.i - 0.5)
		b.btn.Size = UDim2.fromOffset(rbD, rbD); b.btn.Position = UDim2.fromOffset(x, d.BARH * 0.1)
		b.word.Position = UDim2.fromOffset(x, d.BARH - d.word - 10); b.word.Size = UDim2.fromOffset(sp, d.word + 4); b.word.TextSize = d.word
		if TRAYS[id] then
			local dot = X.News.tabDots and X.News.tabDots[TRAYS[id]]
			if dot then
				dot.Parent = b.btn; dot.AnchorPoint = Vector2.new(1, 0); dot.Position = UDim2.new(1, -2, 0, 2); dot.ZIndex = 11
				dot.Size = UDim2.fromOffset(14, 14); corner(dot, 1)
			end
		end
	end
	local circleTop = barTop + d.BARH * 0.1 - rbD / 2
	-- the open strip: over the bar, between the columns (a phone: the whole width)
	local tx0, tx1 = if sideOff then pad else cx0, if sideOff then W - pad else cx1
	local tW = tx1 - tx0
	local s = tW / 1260
	local trayTop = circleTop - 10 - 188 * s
	for t, h in X.bars do
		h.AnchorPoint = Vector2.new(0.5, 1)
		h.Position = UDim2.fromOffset((tx0 + tx1) / 2, circleTop - 10)
		h.Size = UDim2.fromOffset(1260, 188)
		local sc = h:FindFirstChild("FrameScale") or new("UIScale", { Name = "FrameScale" }, h)
		sc.Scale = s
		for _, dd in h:GetDescendants() do
			if dd:IsA("TextLabel") and string.sub(dd.Text, 1, 6) == "Hover " then dd.Visible = false end -- (how-to lines: the strip is narrower now)
		end
	end
	-- the weapon: everything between the columns, above the bar (or the open strip)
	local py0 = if S.phone then pad else top
	local py1 = (if tray then trayTop else circleTop) - gap
	local px0, px1 = if sideOff then pad else cx0, if sideOff then W - pad else cx1
	X.previewBox.Position = UDim2.fromOffset(px0, py0); X.previewBox.Size = UDim2.fromOffset(px1 - px0, py1 - py0)
	local asp = (px1 - px0) / math.max(1, py1 - py0)
	local dist = math.clamp((if S.phone then 6 else 7.6) / (2 * math.tan(math.rad(15)) * asp), 8.5, 17)
	X.vcam.CFrame = CFrame.lookAt(Vector3.new(0, 0.9, dist), Vector3.new(0, 0, 0))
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
function F.refresh()
	if not F.ok then return end
	local p = X.pick()
	for _, r in rows do
		X.News.guard("list row " .. r.e.id, function()
			local focused = X.state.focus == r.e.id
			r.st.Transparency = if focused then 0 else 1
			r.look()
			local s, col, usable = rowCaption(r, p)
			r.cap.Text = s; r.cap.TextColor3 = col
			r.name.TextColor3 = if usable then C.white elseif r.e.live then C.grey else C.dim
			for _, d in r.pic:GetChildren() do if d:IsA("ViewportFrame") then d.ImageTransparency = if usable then 0 else 0.45 end end
			r.cap.Visible = s ~= ""
			local dy = if s == "" then (r.btn.Size.Y.Offset * 0.29) else 0
			r.name.Position = UDim2.fromOffset(14, r.btn.Size.Y.Offset * 0.14 + dy)
		end)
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
		card.line.Text = (SLOTWORD[e.slot] or "") .. "  ·  " .. (if e.slot == "utility" then "KEY G" else "KEY " .. X.keyOf(e.slot))
			.. (if e.live then "" else "  ·  COMING SOON")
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
	if not X.equipBtn.enabled then X.equipBtn.base = C.row; X.equipBtn.face.BackgroundColor3 = C.row; X.equipBtn.face.TextColor3 = C.grey end
	card.mast.Visible = card.mbox ~= nil and card.mbox.Visible
	-- (a long name a size down until it fits its card, not past its edge)
	X.News.guard("name fit", function()
		local d = if S.phone then DP else DD
		local w = d.RW - 2 * (if S.phone then 10 else 16)
		local TS = game:GetService("TextService")
		local n = X.infoName
		n.TextScaled = false
		local size = d.name
		while size > 12 and TS:GetTextSize(n.Text, size, Enum.Font.GothamBlack, Vector2.new(4000, 200)).X > w do size -= 1 end
		n.TextSize = size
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
	N.dim, N.sat = 0.42, -0.3
	-- the weapon: big, lying on a slant, its muzzle up to the left, barely swaying (the owner's reference)
	N.roll, N.lift, N.yaw0, N.sway = -0.42, -0.35, 0.18, 0.09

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
	prof.fill = new("Frame", { Name = "Fill", BackgroundColor3 = C.accent, BorderSizePixel = 0, Size = UDim2.fromScale(0, 1) }, prof.track)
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

	-- the right column, its cards stacked up from the bottom
	right = new("Frame", { Name = "FrameRight", BackgroundTransparency = 1, ZIndex = 5 }, stage)
	new("UIListLayout", { SortOrder = Enum.SortOrder.LayoutOrder, VerticalAlignment = Enum.VerticalAlignment.Bottom }, right)
	local function stack(name: string, order: number): Frame
		local c = plate(right, name)
		c.LayoutOrder = order; c.Size = UDim2.new(1, 0, 0, 0); c.AutomaticSize = Enum.AutomaticSize.Y
		new("UIPadding", {}, c)
		new("UIListLayout", { SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0, 6) }, c)
		return c
	end
	card.name = stack("NameCard", 1)
	ctx.infoName.Parent = card.name; ctx.infoName.LayoutOrder = 1; ctx.infoName.Position = UDim2.new()
	ctx.infoName.FontFace = HEAVY; ctx.infoName.TextColor3 = C.white
	card.line = text(card.name, "Line", "", BOLD, C.grey); card.line.LayoutOrder = 2
	ctx.gimText.Parent = card.name; ctx.gimText.LayoutOrder = 3; ctx.gimText.FontFace = MED; ctx.gimText.TextColor3 = Color3.fromRGB(214, 216, 228)
	ctx.gimText.Size = UDim2.new(1, 0, 0, 0)
	card.stats = stack("StatsCard", 2)
	card.stats.Visible = false
	ctx.words.Parent = card.stats; ctx.words.Position = UDim2.new(); ctx.words.Size = UDim2.new(1, 0, 0, 0); ctx.words.AutomaticSize = Enum.AutomaticSize.Y
	ctx.gimBox.Visible = false
	if N.avgNote then N.avgNote.FontFace = MED; N.avgNote.TextSize = 13 end
	card.mast = stack("MasteryCard", 3)
	card.mbox = ctx.info:FindFirstChild("Mastery")
	if card.mbox then
		card.mbox.Parent = card.mast; card.mbox.Position = UDim2.new()
		local fl = card.mbox:FindFirstChild("Track") and card.mbox.Track:FindFirstChild("Fill")
		if fl then
			local function purple() if fl.BackgroundColor3 ~= C.accent then fl.BackgroundColor3 = C.accent end end
			fl:GetPropertyChangedSignal("BackgroundColor3"):Connect(purple); purple()
		end
		card.mbox:GetPropertyChangedSignal("Visible"):Connect(function() card.mast.Visible = card.mbox.Visible end)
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
	card.acts = stack("Actions", 4)
	card.statsRow = actionRow(card.acts, "Stats", 1, "STATS", "Damage, fire rate, range")
	glyphStats(card.statsRow.glyph)
	card.partsRow = actionRow(card.acts, "Breakdown", 2, "BREAKDOWN", "Every part, laid out")
	glyphParts(card.partsRow.glyph)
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
	card.eq = new("Frame", { Name = "EquipRow", BackgroundTransparency = 1, LayoutOrder = 5 }, right)
	for _, b in { ctx.equipBtn, ctx.brassBtn } do
		b.holder.Parent = card.eq
		for _, c in b.holder:GetChildren() do if c ~= b.face then c:Destroy() end end -- (the old slanted ends)
		corner(b.face, 10)
		b.face.FontFace = HEAVY
	end
	ctx.info.Parent.Visible = false

	-- the bottom: the plate and the round buttons over its top edge
	barRoot = new("Frame", { Name = "FrameBar", BackgroundTransparency = 1, ZIndex = 6 }, stage)
	barPlate = plate(barRoot, "Plate")
	corner(barPlate, 14)
	for i, id in order do roundButton(id, i) end

	-- the strips (skins, wraps, hats): the kit's plate, round corners
	for _, h in ctx.bars do
		local body = h:FindFirstChild("Body")
		if body then body.BackgroundColor3 = C.panel; body.BackgroundTransparency = PANEL_T; corner(body, 12) end
		h.ZIndex = 6
	end

	-- the training line (TRY ANYTHING HERE) and the save line
	tryL = text(stage, "TryLine", "", BOLD, C.white, Enum.TextXAlignment.Center)
	tryL.AnchorPoint = Vector2.new(0.5, 0); tryL.ZIndex = 6
	new("UIStroke", { Color = C.ink, Thickness = 2, Transparency = 0.4 }, tryL)
	ctx.saveLbl.TextXAlignment = Enum.TextXAlignment.Right

	-- one family of words over the whole screen: the kit's Gotham (the old screen's Oswald and Builder go)
	local function face(o: Instance)
		if not (o:IsA("TextLabel") or o:IsA("TextButton") or o:IsA("TextBox")) then return end
		local f = (o :: any).FontFace :: Font
		local fam = f.Family
		if string.find(fam, "Gotham", 1, true) then return end
		local heavy = string.find(fam, "Oswald", 1, true) or string.find(fam, "BuilderExtended", 1, true)
		local w = f.Weight
		;(o :: any).FontFace = if heavy and w.Value >= Enum.FontWeight.Bold.Value then HEAVY
			elseif w.Value >= Enum.FontWeight.ExtraBold.Value then HEAVY
			elseif w.Value >= Enum.FontWeight.SemiBold.Value or heavy then BOLD else MED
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
		if card.partsRow.row.Visible ~= can then card.partsRow.row.Visible = can end
		local open = can and xv.isOpen()
		if card.partsRow.on ~= open then card.partsRow.on = open; lit(card.partsRow, open) end
	end)
	-- (Studio tests: the player attribute FrameTest = "tab:<skins|wraps|hats|armory>" / "search:<words>" / "focus:<id>" /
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
