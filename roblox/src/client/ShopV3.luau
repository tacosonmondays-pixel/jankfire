--!strict
-- THE SHOP, V3 (3 Dec 2026). The owner: "notice how they structure their shop" (side-session-notes/owner-refs-03dec
-- 09-11); the mock the owner approved ("shop redesign looking really nice"): side-session-notes/local_f6d4e505.../
-- shop-v3-mock (mock.py + four 1920x1080 frames). The structure is the reference's, everything else ours: the owner's V3
-- kit (charcoal #1A1B24, purple #6332C8 to #B58AFF, Fredoka One on the tabs, Montserrat Black Italic for names and
-- numbers, Builder Sans for small words), our tab names, our own 3D previews, our prices and rules.
-- MATCHED TO THE MOCK (3 Dec, the owner: "I swear the other one was better", "Overlay it until it matches the mock
-- one!!"): every size and place below is the mock's CSS, in mock pixels through px() (the mock is 1920x1080, where the
-- shop's own scale is 1.5: px(n) = n / 1.5 shop units). On a PC the shop's units are 1280 x 720 at 16:9, the content
-- column 840 wide (the mock's 1260 px), centred.
-- ON TOP OF THE MOCK, deliberately (the owner's later notes, 3 Dec): dark panels see-through (KitStyle.PANEL_T, agreed
-- with ui-mocks; Studio attribute ReplicatedStorage.ShopV3Opaque = true turns it off for the overlay check), the item
-- previews sway round slowly, an item grows 9% under the mouse (a press on a phone, a pad's selection), glossy coloured
-- boxes (KitStyle.gloss), and the HOUSE HUNT tab (main's call) between CRATES and COINS.
--   M.theme()        the shop's Theme in V3's colours (ShopUI reads it once: every old panel follows)
--   M.build(C, X)    the tab row, the wallet and the pages, on ShopUI's helpers (C, as ShopBundles gets them); adds
--                    X.v3alias(tab), X.v3fill(tab), X.v3layout(topL, topY, side), X.v3paint, X.v3head
-- The switch: M.ON; in Studio ReplicatedStorage's attribute ShopV3Off = true (before the shop is first built) brings the
-- old shop back.
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local M = {}
M.ON = true

local rgb = Color3.fromRGB
local function hex(s: string): Color3 return Color3.fromHex(s) end
-- mock pixels to shop units (the mock is 1920x1080; the shop's scale there is 1.5)
local function px(n: number): number return n / 1.5 end
M.px = px

-- the owner's V3 kit, and the mock's own colours
local K: any = {
	-- (11 Dec 2026, the owner: "everything is still purple": the kit's purple and its violet greys go; the accent is the
	-- PLAY button's red (P1 its light, for words and rims; P2/PMID the fill; PLIP its lip), everything else plain charcoal)
	CHAR = rgb(24, 24, 27), CARD = rgb(35, 35, 39), CARD2 = rgb(46, 46, 51), HI = rgb(56, 56, 62),
	P1 = rgb(255, 92, 92), P2 = rgb(198, 16, 24), PMID = rgb(226, 36, 44), PLIP = rgb(110, 10, 16),
	WHITE = rgb(244, 244, 246), MUTED = rgb(170, 170, 176), SOFT = rgb(214, 214, 220), DIM = rgb(118, 118, 124),
	GOLD1 = rgb(253, 231, 154), GOLD2 = rgb(235, 185, 76), GOLDINK = rgb(58, 42, 8), GOLDLIP = rgb(169, 124, 30),
	LIGHT1 = rgb(255, 255, 255), LIGHT2 = rgb(222, 222, 226), INK = rgb(24, 24, 27), INK2 = rgb(94, 94, 100),
	OUTLINE = rgb(20, 20, 23), TAB1 = hex("2E2E33"), TAB2 = hex("1B1B1F"), CHIPINK = hex("6E0A10"), WAS = hex("8E8E96"),
	PILLIC = hex("26262B"), LAV = hex("E6E6EA"), INKSUB = hex("5E5E66"),
}
K.RAR = { legendary = hex("E2BC5C"), epic = hex("A877FF"), rare = hex("4E96E2"), common = hex("7AB268"), exotic = hex("E2566E") }
-- the banners' washes (the mock's 110deg gradients: dark, mid at `m`, bright)
K.WASH = {
	purple = { hex("1C1C1F"), hex("2E2E33"), hex("4A4A52"), 0.45 }, -- (11 Dec: a plain charcoal wash now; the name stays for the rows that ask for it)
	teal = { hex("141F22"), hex("173A37"), hex("1F6157"), 0.5 },
	ember = { hex("1E1616"), hex("4A2117"), hex("9A4A1E"), 0.5 },
	gold = { hex("1E1B14"), hex("4A3A15"), hex("8E6B1E"), 0.5 },
	night = { hex("121626"), hex("1B2A55"), hex("2B4CA8"), 0.55 },
}
M.K = K
M.ROUND = Font.fromEnum(Enum.Font.FredokaOne)
M.BLACK = Font.new("rbxasset://fonts/families/Montserrat.json", Enum.FontWeight.Heavy, Enum.FontStyle.Italic) -- (900: Montserrat Black)
M.DISPLAY = M.BLACK
M.SANS = Font.new("rbxasset://fonts/families/BuilderSans.json", Enum.FontWeight.Bold)
M.SANSX = Font.new("rbxasset://fonts/families/BuilderSans.json", Enum.FontWeight.ExtraBold)

function M.on(): boolean
	if not M.ON then return false end
	if RunService:IsStudio() and ReplicatedStorage:GetAttribute("ShopV3Off") == true then return false end
	return true
end

-- ======================================================================== the theme
local theme: any = nil
function M.theme(): any
	if not M.on() then return (require(script.Parent:WaitForChild("UiKit")) :: any).themeA() end
	if theme then return theme end
	local Theme = require(script.Parent:WaitForChild("Theme")) :: any
	local P: any = {
		-- (CARD and ACCENT a step lighter than the kit's flat ones: the gloss below darkens their bottoms to the kit's)
		BG = K.CHAR, BG_A = 0.22, CARD = rgb(46, 46, 51), CARD_HI = rgb(60, 60, 66), TRACK = rgb(70, 70, 76),
		EDGE = rgb(255, 255, 255), EDGE_A = 0.9, TEXT = K.WHITE, MUTED = K.MUTED, SOFT = K.SOFT, DIM = K.DIM,
		ACCENT = rgb(226, 36, 44), INK = K.WHITE, DANGER = rgb(235, 90, 96), RADIUS = 10, MARK = K.P1,
		FONT_TITLE = M.DISPLAY, FONT_SHOUT = M.DISPLAY,
	}
	-- the owner's 3 Dec rule on ShopUI's own buttons and cards (ShopUI calls these from button() and card()): a
	-- multiplying gradient, the colour itself at the top and darker at the bottom, so every colour the old code sets
	-- (ACCENT, TRACK, CARD, the hover's lighter one) still shows, glossy. a button's words move to a child label: a
	-- gradient on a button tints its own text
	local GLOSS = ColorSequence.new(Color3.new(1, 1, 1), rgb(160, 160, 166))
	P.v3button = function(b: any)
		if b.kind == "tab" then return end
		local face = b.face :: TextButton
		local l = Instance.new("TextLabel")
		l.Name = "V3Words"; l.BackgroundTransparency = 1; l.Size = UDim2.fromScale(1, 1)
		local busy = false
		local function copy()
			if busy then return end
			busy = true
			l.Text = face.Text; l.TextColor3 = face.TextColor3; l.TextSize = face.TextSize; l.FontFace = face.FontFace; l.RichText = face.RichText
			l.TextXAlignment = face.TextXAlignment; l.TextYAlignment = face.TextYAlignment; l.TextScaled = face.TextScaled
			l.TextWrapped = face.TextWrapped; l.TextTruncate = face.TextTruncate; l.ZIndex = face.ZIndex
			if face.TextTransparency < 1 then l.TextTransparency = face.TextTransparency; face.TextTransparency = 1 end
			busy = false
		end
		copy()
		for _, p in { "Text", "TextColor3", "TextSize", "FontFace", "TextXAlignment", "TextScaled", "TextTransparency", "ZIndex", "RichText" } do
			face:GetPropertyChangedSignal(p):Connect(copy)
		end
		l.Parent = face
		local g = Instance.new("UIGradient")
		g.Name = "V3Gloss"; g.Rotation = 90; g.Color = GLOSS
		g.Parent = face
	end
	P.v3card = function(c: GuiObject, _st: UIStroke?, r: string?)
		c.BackgroundTransparency = 0.34 -- (see-through, like the kit's panels: the owner, 3 Dec)
		-- (rarity, the shop's one way: no strip (the owner: "No color under the grey. I think this is a common thing ai
		-- does"); the card's own gradient takes a low tint of its rarity, more at the foot. ShopUI adds its strip after
		-- this hook: it's hidden as it comes)
		local rc = if r then K.RAR[r] else nil
		local top, foot = Color3.new(1, 1, 1), rgb(154, 154, 160)
		if rc then top, foot = top:Lerp(rc, 0.18), foot:Lerp(rc, 0.38) end
		local g = Instance.new("UIGradient")
		g.Name = "V3Gloss"; g.Rotation = 90; g.Color = ColorSequence.new(top, foot)
		g.Parent = c
		c.ChildAdded:Connect(function(ch) if ch.Name == "Rarity" and ch:IsA("GuiObject") then ch.Visible = false end end)
	end
	P.corner = function(o: Instance, r: number?): UICorner return Theme.corner(o, r or 10) end
	P.edge = function(o: Instance, color: Color3?, alpha: number?, thick: number?): UIStroke
		return Theme.edge(o, color or P.EDGE, alpha or P.EDGE_A, thick)
	end
	P.text = function(parent: Instance, name: string, text: string, size: number, color: Color3?, font: Font?, align: Enum.TextXAlignment?, shadow: boolean?): TextLabel
		return Theme.text(parent, name, text, size, color or P.TEXT, font, align, shadow)
	end
	P.plate = function(parent: Instance, name: string, pos: UDim2, size: UDim2): Frame
		local f = Theme.new("Frame", { Name = name, BackgroundColor3 = P.BG, BackgroundTransparency = P.BG_A, BorderSizePixel = 0, Position = pos, Size = size }, parent)
		P.corner(f)
		Theme.edge(f, P.EDGE, 1) -- (kept, invisible: code that finds a plate's stroke still finds one)
		return f
	end
	P.key = function(parent: Instance, letter: string, pos: UDim2): Frame
		local f = Theme.key(parent, letter, pos)
		f.BackgroundColor3 = P.TRACK
		return f
	end
	theme = setmetatable(P, { __index = Theme })
	return theme
end

-- ======================================================================== the tabs and pages
function M.build(C: any, X: any)
	if not M.on() then return end
	local UI, S, V, Shop, Till, Purse, ShopUI = C.UI, C.S, C.V, C.Shop, C.Till, C.Purse, C.ShopUI
	local new, play, commas, me, ROBUX = C.new, C.play, C.commas, C.me, C.ROBUX
	local rarityColor = C.rarityColor
	local T = C.T
	local Look = require(script.Parent:WaitForChild("HubLook")) :: any

	-- ---------------------------------------------------------------- small parts
	local KS: any = nil
	do
		local m = script.Parent:FindFirstChild("KitStyle")
		if m and m:IsA("ModuleScript") then
			local ok, r = pcall(require, m)
			if ok and type(r) == "table" then KS = r end
		end
	end
	local function corner(o: Instance, r: number) new("UICorner", { CornerRadius = UDim.new(0, r) }, o) end
	local function grad(o: Instance, a: Color3, b: Color3, rot: number?): UIGradient
		return new("UIGradient", { Name = "V3Fill", Color = ColorSequence.new(a, b), Rotation = rot or 90 }, o)
	end
	local function stroke(o: Instance, col: Color3, a: number, th: number?): UIStroke
		return new("UIStroke", { Color = col, Transparency = a, Thickness = th or 1.5, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, o)
	end
	-- how see-through the dark panels are: KitStyle's agreed value (the owner: "Can the black or like dark gray parts be
	-- more transparent"); opaque, as mocked, while Studio's ShopV3Opaque is on (the overlay check)
	local function see(): number
		if RunService:IsStudio() and ReplicatedStorage:GetAttribute("ShopV3Opaque") == true then return 0 end
		return if KS and type(KS.PANEL_T) == "number" then KS.PANEL_T else 0.4
	end
	-- a dark kit panel (the mock's linear-gradient(#2E2F3C, #1A1B24) and its faint inset rim), see-through
	local function dark(o: GuiObject, alpha: number?, rim: number?)
		o.BackgroundColor3 = Color3.new(1, 1, 1)
		o.BackgroundTransparency = alpha or see()
		local g = o:FindFirstChild("V3Fill")
		if g then g:Destroy() end
		grad(o, K.TAB1, K.TAB2)
		local st = o:FindFirstChild("V3Rim")
		if not st then
			st = stroke(o, Color3.new(1, 1, 1), 1 - (rim or 0.06) * 0.6, px(2)) -- (the mock's inset rim: barely there)
			st.Name = "V3Rim"
		end
	end
	-- a coloured box: the mock's gradients, and the owner's gloss band on top (KitStyle.gloss)
	local FILL = { purple = { hex("F22C2C"), hex("C61018") }, gold = { hex("FDE79A"), hex("EBB94C") }, light = { hex("FFFFFF"), hex("DEDEE2") }, slab = { hex("55555D"), hex("34343A") } } -- ("purple": the PLAY red since 11 Dec; "slab": the Robux prices)
	local function fill(o: GuiObject, color: string)
		local c = FILL[color] or FILL.purple
		o.BackgroundColor3 = Color3.new(1, 1, 1)
		o.BackgroundTransparency = 0
		local g = o:FindFirstChild("V3Fill")
		if g then g:Destroy() end
		grad(o, c[1], c[2])
		if KS and type(KS.gloss) == "function" and color ~= "light" then pcall(KS.gloss, o) end
	end
	-- (Roblox draws these fonts smaller than the mock's browser did at the same size: "1,200" at 50 came out 108 px wide
	-- against the mock's 137. so the mock's sizes are scaled up to look the mock's size)
	local FS = { [M.BLACK] = 1.2, [M.SANS] = 1.08, [M.SANSX] = 1.08 }
	local function label(parent: Instance, text: string, size: number, col: Color3, font: Font, align: Enum.TextXAlignment?): TextLabel
		return new("TextLabel", { BackgroundTransparency = 1, Text = text, TextSize = size * (FS[font] or 1), TextColor3 = col, FontFace = font, RichText = true,
			TextXAlignment = align or Enum.TextXAlignment.Left, TextYAlignment = Enum.TextYAlignment.Center, TextTruncate = Enum.TextTruncate.AtEnd }, parent)
	end
	-- a soft dark edge so words read over the see-through panels (KitStyle.shadow when it's there)
	local function edge(l: TextLabel)
		if KS and type(KS.shadow) == "function" then pcall(KS.shadow, l); return end
		new("UIStroke", { Color = rgb(10, 8, 16), Thickness = 1.4, Transparency = 0.5 }, l)
	end
	-- the mock's banner-name shadow (0 3px 0 rgba(0,0,0,.35)): a dark copy 3 px under it
	local function drop(l: TextLabel)
		local d = l:Clone()
		d.Name = l.Name .. "Drop"
		d.TextColor3 = Color3.new(0, 0, 0); d.TextTransparency = 0.65
		d.Position = l.Position + UDim2.fromOffset(0, px(3)); d.ZIndex = l.ZIndex - 1
		for _, c in d:GetChildren() do if c:IsA("UIStroke") then c:Destroy() end end
		d.Parent = l.Parent
		l:GetPropertyChangedSignal("Text"):Connect(function() d.Text = l.Text end)
	end
	local MARGIN = px(60)
	local CLIP = 0 -- (v3layout sets it: how far a page's top reaches up under the tab row, for the heroes)
	local function scroller(page: Instance): ScrollingFrame
		for _, c in page:GetChildren() do if c:IsA("GuiObject") then c:Destroy() end end
		-- (wider than the column by MARGIN each side, the column padded back in: a hero breaking out past a banner's
		-- left edge isn't cut off, as in the mock; the scroll bar sits outside the column)
		local f = new("ScrollingFrame", { Name = "V3Scroll", BackgroundTransparency = 1, BorderSizePixel = 0, Position = UDim2.fromOffset(-MARGIN, 0),
			Size = UDim2.new(1, 2 * MARGIN, 1, 0), CanvasSize = UDim2.new(),
			ScrollBarThickness = if S.compact then 3 else 0, ScrollBarImageColor3 = K.MUTED, ScrollBarImageTransparency = if S.compact then 0.5 else 1, ScrollingDirection = Enum.ScrollingDirection.Y, ClipsDescendants = true }, page)
		new("UIPadding", { PaddingLeft = UDim.new(0, MARGIN), PaddingRight = UDim.new(0, MARGIN) }, f)
		-- (scrolled, the page clips just under the tab row, so nothing slides under the see-through tabs; at the very top
		-- it reaches up under them, so the first hero can break out over its banner (the owner, 3 Dec). the swap keeps
		-- the content still: the frame's top moves down by g as the canvas moves on by g)
		local g = CLIP
		if g > 1 then
			local cut, busy = false, false
			f:GetPropertyChangedSignal("CanvasPosition"):Connect(function()
				if busy then return end
				local y = f.CanvasPosition.Y
				if not cut and y > 0.5 then
					busy = true; cut = true
					f.Position = UDim2.fromOffset(-MARGIN, g); f.Size = UDim2.new(1, 2 * MARGIN, 1, -g)
					f.CanvasPosition = Vector2.new(0, y + g)
					busy = false
				elseif cut and y < g - 0.5 then
					busy = true; cut = false
					f.Position = UDim2.fromOffset(-MARGIN, 0); f.Size = UDim2.new(1, 2 * MARGIN, 1, 0)
					f.CanvasPosition = Vector2.new(0, math.max(0, y - g))
					busy = false
				end
			end)
		end
		return f
	end
	-- (the owner, 3 Dec: "will the guns still rotate? And get larger if you hover over it, just a bit!!": every item
	-- preview sways round slowly, and the hovered card's item grows 9% on a quick ease and settles back; a press on a
	-- phone and a pad's selection do the same)
	local SPIN = "slow"
	local GROW = TweenInfo.new(0.14, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	local function grow(card: GuiObject, item: GuiObject)
		local sc = new("UIScale", { Name = "V3Grow", Scale = 1 }, item)
		local function to(s: number) TweenService:Create(sc, GROW, { Scale = s }):Play() end
		card.MouseEnter:Connect(function() to(1.09) end)
		card.MouseLeave:Connect(function() to(1) end)
		card.SelectionGained:Connect(function() to(1.09) end)
		card.SelectionLost:Connect(function() to(1) end)
		card.InputBegan:Connect(function(i: InputObject) if i.UserInputType == Enum.UserInputType.Touch then to(1.09) end end)
		card.InputEnded:Connect(function(i: InputObject) if i.UserInputType == Enum.UserInputType.Touch then to(1) end end)
	end

	-- a price you press, the mock's .buy: the kit's purple (Robux), gold (coins) or the dark slab, its lip under it, as
	-- wide as its words. o: h (height), fs (text size), pad, r (corner), lip, pos, anchor, z
	local LIPC = { robux = hex("17171A"), coins = hex("A97C1E"), dark = hex("0B0B0D") }
	local function buy(parent: Instance, kind: string, words: string, o: any): TextButton
		local zz = o.z or 6
		local h, fs = o.h or px(50), o.fs or px(22)
		local holder = new("Frame", { Name = "Price", BackgroundTransparency = 1, Size = UDim2.fromOffset(0, h), AutomaticSize = Enum.AutomaticSize.X,
			Position = o.pos or UDim2.new(), AnchorPoint = o.anchor or Vector2.new(1, 1), ZIndex = zz }, parent)
		local lip = new("Frame", { Name = "Lip", BorderSizePixel = 0, Position = UDim2.fromOffset(0, o.lip or px(4)), Size = UDim2.fromScale(1, 1), ZIndex = zz,
			BackgroundColor3 = LIPC[kind] or LIPC.dark }, holder)
		corner(lip, o.r or px(14))
		local b = new("TextButton", { Name = "Face", AutoButtonColor = false, Text = "", BorderSizePixel = 0, BackgroundColor3 = Color3.new(1, 1, 1),
			Size = UDim2.fromOffset(0, h), AutomaticSize = Enum.AutomaticSize.X, ZIndex = zz + 1 }, holder)
		corner(b, o.r or px(14))
		if kind == "robux" then fill(b, "slab") elseif kind == "coins" then fill(b, "gold") else b.BackgroundColor3 = K.TAB2 end
		stroke(b, Color3.new(1, 1, 1), if kind == "coins" then 0.65 elseif kind == "robux" then 0.8 else 0.85, px(2))
		local row = new("Frame", { Name = "Row", BackgroundTransparency = 1, Size = UDim2.fromOffset(0, h), AutomaticSize = Enum.AutomaticSize.X, ZIndex = zz + 2 }, b)
		new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center,
			Padding = UDim.new(0, px(8)), SortOrder = Enum.SortOrder.LayoutOrder }, row)
		local pad = o.pad or px(22)
		new("UIPadding", { PaddingLeft = UDim.new(0, pad), PaddingRight = UDim.new(0, pad) }, row)
		local col = if kind == "coins" then K.GOLDINK else K.WHITE
		if kind == "robux" and words ~= "CLAIM" and words ~= "OWNED" and words ~= "YOURS" then
			local r = label(row, ROBUX, fs * 0.92, col, T.FONT_BOLD, Enum.TextXAlignment.Center)
			r.Size = UDim2.fromOffset(fs, h); r.LayoutOrder = 1; r.ZIndex = zz + 3; r.TextTruncate = Enum.TextTruncate.None
		elseif kind == "coins" then
			local ic = Look.cell(row, "coin", { Size = UDim2.fromOffset(fs * 1.1, fs * 1.1), LayoutOrder = 1, ZIndex = zz + 3 })
			ic.ZIndex = zz + 3
		end
		local l = label(row, words, fs, col, M.BLACK, Enum.TextXAlignment.Center)
		l.AutomaticSize = Enum.AutomaticSize.X; l.Size = UDim2.fromOffset(0, h); l.LayoutOrder = 2; l.ZIndex = zz + 3; l.TextTruncate = Enum.TextTruncate.None
		local pos = holder.Position
		b.MouseEnter:Connect(function() holder.Position = pos - UDim2.fromOffset(0, 1) end)
		b.MouseLeave:Connect(function() holder.Position = pos end)
		return b
	end
	-- the mock's white NEW / -25% chip
	local function chip(parent: Instance, words: string, light: boolean, pos: UDim2, anchor: Vector2?, z: number?, fs: number?, padX: number?, padY: number?): Frame
		local zz = z or 6
		local f = new("Frame", { Name = "Chip", BorderSizePixel = 0, BackgroundColor3 = if light then K.WHITE else K.CHAR, Position = pos, AnchorPoint = anchor or Vector2.new(0, 0),
			Size = UDim2.fromOffset(0, 0), AutomaticSize = Enum.AutomaticSize.XY, ZIndex = zz }, parent)
		corner(f, px(10))
		new("UIPadding", { PaddingLeft = UDim.new(0, padX or px(16)), PaddingRight = UDim.new(0, padX or px(16)), PaddingTop = UDim.new(0, padY or px(7)),
			PaddingBottom = UDim.new(0, padY or px(7)) }, f)
		local s = fs or px(18)
		local l = label(f, words, s, if light then K.CHIPINK else K.WHITE, M.BLACK, Enum.TextXAlignment.Center)
		l.AutomaticSize = Enum.AutomaticSize.X; l.Size = UDim2.fromOffset(0, s * 1.2); l.ZIndex = zz + 1; l.TextTruncate = Enum.TextTruncate.None
		return f
	end
	-- the mock's .strip: a dark bar, a title at the left, words at the right (the right one is returned)
	local function strip(parent: Instance, title: string, x: number, y: number, w: number, h: number, ts: number): (Frame, Frame)
		local f = new("Frame", { Name = "Strip", BorderSizePixel = 0, Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(w, h) }, parent)
		corner(f, px(16))
		dark(f, nil, 0.05)
		local t = label(f, title, ts, K.WHITE, M.BLACK)
		edge(t)
		t.Position = UDim2.fromOffset(px(22), 0); t.Size = UDim2.new(0.5, 0, 1, 0)
		local r = new("Frame", { Name = "Right", BackgroundTransparency = 1, AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -px(22), 0, 0),
			Size = UDim2.new(0.6, 0, 1, 0) }, f)
		new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Right,
			VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, px(12)), SortOrder = Enum.SortOrder.LayoutOrder }, r)
		return f, r
	end
	local function words(parent: Instance, text: string, size: number, col: Color3, font: Font, order: number): TextLabel
		local l = label(parent, text, size, col, font, Enum.TextXAlignment.Center)
		l.AutomaticSize = Enum.AutomaticSize.X; l.Size = UDim2.fromScale(0, 1); l.LayoutOrder = order; l.TextTruncate = Enum.TextTruncate.None
		return l
	end
	-- the mock's .h heading: an icon, the title, a small grey line. returns the y under it
	local function heading(parent: Instance, title: string, sub: string, y: number, cell: string?): number
		local row = new("Frame", { Name = "Heading", BackgroundTransparency = 1, Position = UDim2.fromOffset(px(2), y), Size = UDim2.new(1, -px(4), 0, px(34)) }, parent)
		new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, px(12)),
			SortOrder = Enum.SortOrder.LayoutOrder }, row)
		if cell then Look.cell(row, cell, { Size = UDim2.fromOffset(px(34), px(34)), LayoutOrder = 1 }) end
		local t = words(row, title, px(26), K.WHITE, M.BLACK, 2)
		edge(t)
		local s = words(row, sub, px(15), K.MUTED, M.SANS, 3)
		new("UIPadding", { PaddingLeft = UDim.new(0, px(6)) }, s)
		return y + px(34) + px(14)
	end
	local function rarityCol(r: string?): Color3 return K.RAR[r or ""] or rarityColor(r or "common") end
	-- rarity, ONE way everywhere (the owner, 3 Dec, on the coloured strip under a tile: "No color under the grey. I think
	-- this is a common thing ai does"): no strip; the tile's own gradient takes a low tint of its rarity, a touch at the
	-- top and more at the foot (KitStyle's dark-to-light, kept quiet). a light card: its foot only
	local function tint(o: GuiObject, r: string?, light: boolean?)
		local g = o:FindFirstChild("V3Fill")
		if not (g and g:IsA("UIGradient")) then return end
		local c = rarityCol(r)
		g.Color = if light then ColorSequence.new(FILL.light[1], FILL.light[2]:Lerp(c, 0.16))
			else ColorSequence.new(K.TAB1:Lerp(c, 0.07), K.TAB2:Lerp(c, 0.15))
	end
	-- a wrap on its own shows on the default rifle, turning like everything else (the owner, 3 Dec: never a flat swatch)
	local function onRifle(it: any): any
		if it.kind == "wrap" then return { kind = "wrap", id = it.item or it.id, weapon = "ar" } end
		return nil
	end
	-- what an item shows in its tile or card: a hat on its own (on a gun it's a speck), a wrap on the rifle, a kill
	-- effect or an emote as its still picture, playing only while the mouse is on its card (the live one can be empty
	-- between its loops: a black box. main, 3 Dec), anything else in 3D
	local function preview(card: GuiObject, view: GuiObject, kind: string, id: string, o: any?, it: any?, zoom: number)
		if kind == "hat" then V.show(view, V.hat(id), SPIN, zoom * 1.05); return end
		if Shop.isFlair(kind) then
			-- (its still on a lighter kit-purple backdrop: on near-black, a pale streak read as an empty box. main, 3 Dec.
			-- the picture redraws when its size changes, so each new one is recoloured as it comes)
			view.DescendantAdded:Connect(function(d)
				if d.Name == "FlairPic" and d:IsA("GuiObject") then
					d.BackgroundColor3 = Color3.new(1, 1, 1)
					new("UIGradient", { Rotation = 90, Color = ColorSequence.new(rgb(112, 112, 120), rgb(58, 58, 64)) }, d)
				end
			end)
			pcall(V.flair, view, kind, id, false)
			card.MouseEnter:Connect(function() pcall(V.flair, view, kind, id, true) end)
			card.MouseLeave:Connect(function() pcall(V.flair, view, kind, id, false) end)
			return
		end
		if kind == "wrap" then V.put(view, nil, { kind = "wrap", id = id, weapon = "ar" }, SPIN, zoom); return end
		V.put(view, o, it, SPIN, zoom)
	end

	-- ---------------------------------------------------------------- previews built as they come near the view
	local lazyQ: { any } = {}
	local function lazy(frame: GuiObject, fn: () -> ()) table.insert(lazyQ, { f = frame, fn = fn }) end
	local function shown(f: GuiObject): boolean
		local a: Instance? = f
		while a and a ~= UI.body do
			if a:IsA("GuiObject") and not a.Visible then return false end
			a = a.Parent
		end
		return a == UI.body
	end
	RunService.Heartbeat:Connect(function()
		if #lazyQ == 0 or not S.open then return end
		local cam = workspace.CurrentCamera
		local vh = if cam then cam.ViewportSize.Y else 1000
		local keep, made = {}, 0
		for _, e in lazyQ do
			if not e.f.Parent then continue end
			local y = e.f.AbsolutePosition.Y
			if made < 4 and y < vh + 240 and y + e.f.AbsoluteSize.Y > -240 and shown(e.f) then
				made += 1
				local ok, err = pcall(e.fn)
				if not ok then warn("[jankfire] shop v3 preview: " .. tostring(err)) end
			else
				table.insert(keep, e)
			end
		end
		lazyQ = keep
	end)
	-- countdowns that tick while the shop is up ("13h 42m" on HOME, "13h 42m 07s" on DAILY)
	local clocks: { any } = {}
	local function clockText(sec: number, long: boolean): string
		local h, m, s = math.floor(sec / 3600), math.floor(sec % 3600 / 60), math.floor(sec % 60)
		return if long then string.format("%dh %02dm %02ds", h, m, s) else string.format("%dh %02dm", h, m)
	end
	local tick0 = 0
	RunService.Heartbeat:Connect(function()
		if not S.open or os.clock() - tick0 < 1 then return end
		tick0 = os.clock()
		local keep = {}
		for _, c in clocks do
			if c.l.Parent then c.l.Text = clockText(Shop.secondsLeft(), c.long); table.insert(keep, c) end
		end
		clocks = keep
	end)

	-- ---------------------------------------------------------------- what an offer costs you now
	-- kind: "owned" | "claim" | "robux" | "coins" | "none", and the amount
	local function costOf(o: any): (string, number?)
		local miss = if o.type == "bundle" then Till.missing(o) else (if o.type == "single" and Till.owns(o.kind, o.item, o.weapon) then 0 else 1)
		if miss == 0 then return "owned", nil end
		if Shop.free() then return "claim", nil end
		if Shop.robuxFor(o) then
			local r = if o.set then Shop.setPrice(o, miss) else o.robux
			if r and r > 0 then return "robux", r end
		end
		local cp = Shop.coinPrice(o, nil, if o.set then miss else nil)
		if cp and cp > 0 then return "coins", cp end
		return "none", nil
	end
	local function priceFor(parent: Instance, o: any, opts: any): TextButton
		local kind, n = costOf(o)
		local b
		if kind == "owned" then b = buy(parent, "dark", "OWNED", opts)
		elseif kind == "claim" then b = buy(parent, "robux", "CLAIM", opts)
		elseif kind == "robux" then b = buy(parent, "robux", commas(n :: number), opts)
		elseif kind == "coins" then b = buy(parent, "coins", commas(n :: number), opts)
		else b = buy(parent, "dark", "SOON", opts) end
		b.MouseButton1Click:Connect(function() ShopUI.inspect(o.id) end)
		return b
	end
	-- a bundle's line under its name: "SKIN SET  ·  5 WEAPON SKINS  ·  FINISHER", "BUNDLE  ·  4 WRAPS AND A HAT"
	local Fins: any = nil
	local function finOf(skin: string?): (string?, any)
		if Fins == nil then
			local m = ReplicatedStorage:WaitForChild("Jankfire"):FindFirstChild("Finishers")
			local ok, F = pcall(require, m)
			Fins = if ok and type(F) == "table" then F else false
		end
		if not Fins or type(skin) ~= "string" then return nil, nil end
		return Fins.forSkin(skin)
	end
	local function lineOf(o: any): string
		local n: { [string]: number } = {}
		local fin = false
		for _, it in o.items or {} do
			local k = if Shop.isCard(it.kind) then "card" else it.kind
			n[k] = (n[k] or 0) + 1
			if it.kind == "skin" and finOf(it.id) then fin = true end
		end
		local parts = {}
		local function add(k: string, one: string, many: string)
			local c = n[k] or 0
			if c == 1 then table.insert(parts, "A " .. one) elseif c > 1 then table.insert(parts, c .. " " .. many) end
		end
		add("skin", "WEAPON SKIN", "WEAPON SKINS"); add("wrap", "WRAP", "WRAPS"); add("hat", "HAT", "HATS"); add("card", "CARD LOOK", "CARD LOOKS")
		add("kill", "KILL EFFECT", "KILL EFFECTS"); add("emote", "EMOTE", "EMOTES")
		local what = if #parts <= 1 then (parts[1] or "") else table.concat(parts, ", ", 1, #parts - 1) .. " AND " .. parts[#parts]
		return (if o.set then "SKIN SET" else "BUNDLE") .. (if what ~= "" then "  ·  " .. what else "") .. (if fin then "  ·  FINISHER" else "")
	end
	-- a banner's wash: the mock's five (its sets purple; the bundles by their own colour, Tea House teal, Machine Shop
	-- ember, Deep Space gold, Night Shift night, as mocked)
	local WASH_OF: { [string]: string } = { bundle_teahouse = "teal", bundle_machineshop = "ember", bundle_deepspace = "gold", bundle_nightshift = "night",
		bundle_quarry = "teal", bundle_fieldissue = "ember", bundle_cards = "purple" }
	local function washOf(o: any): any
		if WASH_OF[o.id] then return K.WASH[WASH_OF[o.id]] end
		local c = if typeof(o.colour) == "Color3" then o.colour elseif typeof(o.accent) == "Color3" then o.accent else nil
		if not c or o.set then return K.WASH.purple end
		local h, s = (c :: Color3):ToHSV()
		if s < 0.25 then return K.WASH.purple end
		if h < 0.11 or h >= 0.94 then return K.WASH.ember elseif h < 0.2 then return K.WASH.gold elseif h < 0.55 then return K.WASH.teal
		elseif h < 0.7 then return K.WASH.night else return K.WASH.purple end
	end

	-- ---------------------------------------------------------------- a bundle banner, the mock's .ban: the wash with its
	-- diagonal stripes (a CanvasGroup cuts them to the round corners), ONE hero gun breaking out of the top, the pieces as
	-- tiles, the name with its sub line, NEW / FEATURED, the price. s: hero = { x, y, w, h }, tiles = { x, y, cols, size,
	-- max } or nil, name (text size), sub, tag, top (price at the top right: a small banner)
	local function banner(parent: Instance, o: any, x: number, y: number, w: number, h: number, s: any): TextButton
		local f = new("TextButton", { Name = "B_" .. o.id, AutoButtonColor = false, Text = "", BorderSizePixel = 0, BackgroundTransparency = 1,
			Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(w, h), ClipsDescendants = false, ZIndex = 1 }, parent)
		corner(f, px(22))
		stroke(f, Color3.new(1, 1, 1), 0.92, px(2))
		local bg = new("CanvasGroup", { Name = "Bg", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 1,
			GroupTransparency = see() * 0.45 }, f)
		corner(bg, px(22))
		local wash = washOf(o)
		local wf = new("Frame", { Name = "Wash", BorderSizePixel = 0, BackgroundColor3 = Color3.new(1, 1, 1), Size = UDim2.fromScale(1, 1), ZIndex = 1 }, bg)
		new("UIGradient", { Rotation = 20, Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, wash[1]), ColorSequenceKeypoint.new(wash[4], wash[2]),
			ColorSequenceKeypoint.new(1, wash[3]) }) }, wf)
		-- (repeating-linear-gradient(115deg, white .035 0 26px, clear 26px 52px): bars 26 px wide every 52 px, leaning 25
		-- degrees, "/")
		local step = px(52) / math.cos(math.rad(25))
		local bw = px(26) / math.cos(math.rad(25))
		local n = math.ceil((w + h) / step) + 1
		for i = 0, n do
			new("Frame", { Name = "Stripe", BorderSizePixel = 0, BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = 0.965, Rotation = 25,
				AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(i * step - h * 0.47 + bw / 2, h / 2), Size = UDim2.fromOffset(bw * math.cos(math.rad(25)), h * 1.25),
				ZIndex = 2 }, bg)
		end
		-- the hero: one gun (the set's best skin; a bundle's gun in its wrap and hat), over the banner's top edge
		local hs = s.hero
		local hero = new("Frame", { Name = "Hero", BackgroundTransparency = 1, Position = UDim2.fromOffset(hs[1], hs[2]), Size = UDim2.fromOffset(hs[3], hs[4]), ZIndex = 3 }, f)
		local hh = o.hero
		lazy(hero, function()
			if hh then V.show(hero, V.gun(hh.weapon or "ar", hh.wrap, hh.hat, nil, hh.skin), SPIN, s.zoom or 1.0) else V.put(hero, o, nil, SPIN, 1.1) end
		end)
		grow(f, hero)
		-- the pieces: everything but the hero's own skin or wrap
		local ts = s.tiles
		if ts then
			local list = {}
			for _, it in o.items or {} do
				local isHero = hh and ((it.kind == "skin" and it.id == hh.skin) or (it.kind == "wrap" and it.id == hh.wrap and it.weapon == hh.weapon))
				if not isHero then table.insert(list, it) end
			end
			local nT = math.min(ts[5] or 4, #list)
			local g = px(10)
			for i = 1, nT do
				local it = list[i]
				local col, row = (i - 1) % ts[3], math.floor((i - 1) / ts[3])
				local tl = new("Frame", { Name = "Tile" .. i, BorderSizePixel = 0, ZIndex = 4,
					Position = UDim2.fromOffset(ts[1] + col * (ts[4] + g), ts[2] + row * (ts[4] + g)), Size = UDim2.fromOffset(ts[4], ts[4]) }, f)
				corner(tl, px(12))
				dark(tl, 0, 0.07) -- (solid: the hero stands behind these)
				local _, r = Shop.itemInfo(it.kind, it.id)
				tint(tl, r)
				local view = new("Frame", { BackgroundTransparency = 1, Position = UDim2.fromScale(0.07, 0.12), Size = UDim2.fromScale(0.86, 0.72), ZIndex = 5 }, tl)
				lazy(view, function() preview(f, view, it.kind, it.id, nil, it, 0.86) end)
				if i == nT and #list > nT then chip(tl, "+" .. (#list - nT), false, UDim2.new(1, -px(5), 0, px(5)), Vector2.new(1, 0), 7, px(14), px(8), px(3)) end
			end
		end
		-- the name (Montserrat Black Italic, its 3 px shadow) and the sub line under it, 34 px in, 26 px up
		local sub = label(f, s.sub, px(16), K.WHITE, M.SANS)
		sub.TextTransparency = 0.25; sub.ZIndex = 6
		sub.Position = UDim2.new(0, px(34), 1, -(px(26) + px(19))); sub.Size = UDim2.new(0.66, 0, 0, px(19))
		local name = label(f, string.upper(o.name), s.name, K.WHITE, M.BLACK)
		name.TextScaled = true; name.TextTruncate = Enum.TextTruncate.None
		new("UITextSizeConstraint", { MaxTextSize = s.name, MinTextSize = 14 }, name)
		name.TextYAlignment = Enum.TextYAlignment.Bottom
		name.ZIndex = 6; name.Position = UDim2.new(0, px(34), 1, -(px(26) + px(19) + px(2) + s.name * 1.25)); name.Size = UDim2.new(0.66, 0, 0, s.name * 1.25)
		drop(name)
		if s.tag then chip(f, s.tag, true, UDim2.new(1, -px(26), 0, px(22)), Vector2.new(1, 0), 8) end
		priceFor(f, o, if s.top then { pos = UDim2.new(1, -px(22), 0, px(20)), anchor = Vector2.new(1, 0), z = 7 }
			else { pos = UDim2.new(1, -px(26), 1, -px(24)), anchor = Vector2.new(1, 1), z = 7 })
		f.MouseButton1Click:Connect(function() ShopUI.inspect(o.id) end)
		return f
	end

	-- ---------------------------------------------------------------- the pages
	local pages = {}
	for _, id in { "home", "sets", "daily", "hunt", "packs", "xmas" } do -- (xmas: the Christmas event's tab, 4 Dec 2026)
		if not UI.pages[id] then
			UI.pages[id] = new("Frame", { Name = id, BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), Visible = false }, UI.body)
		end
		pages[id] = UI.pages[id]
	end
	local TOP = px(84) -- (room above the first row inside the page, for a hero breaking out over it, as the mock's; the page sits under the tabs)
	local function bw(): number return S.bw or 840 end
	local function bh(): number return S.bh or 560 end
	local function dealsRemote(): RemoteFunction?
		local f = ReplicatedStorage:FindFirstChild("JankfireRemotes")
		local r = f and f:FindFirstChild("Deals")
		return if r and r:IsA("RemoteFunction") then r else nil
	end
	local function getDeals(cb: (any) -> ())
		task.spawn(function()
			local r = dealsRemote()
			local ok, res = false, nil
			if r then ok, res = pcall(function() return (r :: RemoteFunction):InvokeServer("get") end) end
			cb(if ok and type(res) == "table" and res.ok and type(res.deals) == "table" then res.deals else nil)
		end)
	end

	-- one of today's six, the mock's .dc: the kit's light card, the item over its top edge, the coin chip half over the
	-- bottom (or OWNED)
	local function dailyCard(parent: Instance, so: any, x: number, y: number, w: number, h: number)
		local c = new("TextButton", { Name = "D_" .. so.id, AutoButtonColor = false, Text = "", BorderSizePixel = 0,
			Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(w, h), ClipsDescendants = false }, parent)
		corner(c, px(18))
		fill(c, "light")
		local u = h / px(236)
		-- (a flat thing (a kill effect, a card look) sits inside the card in a dark well: a viewport doesn't draw in a
		-- CanvasGroup)
		local flat = Shop.isFlair(so.kind) or Shop.isCard(so.kind)
		local art: Frame
		if flat then
			local well = new("Frame", { Name = "Well", BorderSizePixel = 0, BackgroundColor3 = rgb(58, 58, 64), Position = UDim2.fromOffset(px(12), px(10) * u),
				Size = UDim2.new(1, -px(24), 0, px(112) * u), ZIndex = 3 }, c)
			corner(well, px(12))
			art = new("Frame", { Name = "Art", BackgroundTransparency = 1, Position = UDim2.fromOffset(4, 4), Size = UDim2.new(1, -8, 1, -8), ZIndex = 3 }, well)
		else
			art = new("Frame", { Name = "Art", BackgroundTransparency = 1, Position = UDim2.fromOffset(px(10), -px(22) * u), Size = UDim2.new(1, -px(20), 0, px(140) * u), ZIndex = 3 }, c)
		end
		lazy(art, function() preview(c, art, so.kind, so.item, so, nil, 0.7) end)
		grow(c, art)
		local nm = label(c, so.name, px(17) * math.min(u, 1), K.INK, M.SANSX)
		nm.ZIndex = 4; nm.Position = UDim2.new(0, px(14), 0, px(132) * u); nm.Size = UDim2.new(1, -px(28), 0, px(22) * u)
		local kind = Shop.KIND_NAMES[so.kind] or so.kind
		local sb = label(c, string.upper(tostring(so.rarity) .. "  ·  " .. kind), px(12) * math.min(u, 1), K.INKSUB, M.SANS)
		sb.ZIndex = 4; sb.Position = UDim2.new(0, px(14), 0, px(156) * u); sb.Size = UDim2.new(1, -px(28), 0, px(15) * u)
		tint(c, so.rarity, true)
		local kd, n = costOf(so)
		local o = { h = px(40), fs = px(19), pad = px(16), r = px(12), lip = px(3), pos = UDim2.new(0.5, 0, 1, px(16)), anchor = Vector2.new(0.5, 1), z = 6 }
		local b = if kd == "owned" then buy(c, "dark", "OWNED", o)
			elseif kd == "robux" then buy(c, "robux", commas(n :: number), o)
			elseif kd == "coins" then buy(c, "coins", commas(n :: number), o)
			else buy(c, "robux", "CLAIM", o)
		b.MouseButton1Click:Connect(function() ShopUI.inspect(so.id) end)
		c.MouseButton1Click:Connect(function() ShopUI.inspect(so.id) end)
	end
	-- a crate on HOME, the mock's .dl row: the crate, its name and what's in it, its price
	local function crateRow(parent: Instance, o: any, x: number, y: number, w: number, h: number)
		local r = new("TextButton", { Name = "C_" .. o.id, AutoButtonColor = false, Text = "", BorderSizePixel = 0,
			Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(w, h) }, parent)
		corner(r, px(16))
		dark(r)
		local view = new("Frame", { BackgroundTransparency = 1, Position = UDim2.fromOffset(px(14), px(20) * h / px(150)), Size = UDim2.fromOffset(px(150), px(110) * h / px(150)), ZIndex = 2 }, r)
		-- (the tall Spray Can sits further back so its button and nozzle stay in the frame: 3 Dec)
		lazy(view, function() V.show(view, V.container(o.id), SPIN, if o.spray == true then 0.96 else 0.74) end)
		grow(r, view)
		local isSpray = o.spray == true
		local name = label(r, if isSpray then "Spray Can" else o.name, px(18), K.WHITE, M.SANSX)
		name.Position = UDim2.fromOffset(px(180), px(30) * h / px(150)); name.Size = UDim2.new(1, -px(194), 0, px(22))
		local what = ({ crate = "one weapon skin", bag = "one hat or card look" } :: any)[o.id] or "one wrap  ·  six sets"
		local sub = label(r, what, px(15), K.WAS, M.SANS)
		sub.Position = UDim2.fromOffset(px(180), px(58) * h / px(150)); sub.Size = UDim2.new(1, -px(194), 0, px(18))
		local function go() if isSpray then ShopUI.tab("containers") else ShopUI.ask(o.id) end end
		buy(r, "robux", if Shop.free() then "CLAIM" else commas(o.robux or 0), { h = px(40), fs = px(18), pad = px(14), pos = UDim2.new(1, -px(14), 1, -px(16)), z = 4 })
			.MouseButton1Click:Connect(go)
		r.MouseButton1Click:Connect(go)
	end

	-- HOME: the day's featured set or bundle, today's six and your deals beside it, the crates under it
	local function fillHome()
		local sc = scroller(pages.home)
		local W, k = bw(), S.compact
		local gap = px(14)
		local rot = Shop.rotation()
		local feat = Shop.offer(rot.hero)
		local fx = W / px(1260)
		local leftW = if k then W else W * 820 / 1260
		local fh = if k then math.min(px(240), bh() - 20) else px(420) -- (a phone: low enough that TODAY shows on the first screen)
		local y = TOP
		if feat then
			local hu = fh / px(420)
			banner(sc, feat, 0, y, leftW, fh, { hero = { px(-60) * fx, px(-112) * hu, px(760) * fx * hu, px(410) * hu }, zoom = 0.92,
				tiles = { if k then W * 0.56 else px(430) * fx, px(96) * hu, 2, px(118) * hu, 4 }, name = px(84) * hu,
				sub = "TODAY'S FEATURED " .. (if feat.set then "SET" else "BUNDLE"), tag = "FEATURED" })
		end
		-- today and your deals, beside it (under it on a phone)
		local rx, ry = if k then 0 else leftW + gap, if k then y + fh + gap else y
		local rw = if k then W else W - leftW - gap
		local _, right = strip(sc, "TODAY", rx, ry, rw, px(56), px(22))
		local tl = words(right, clockText(Shop.secondsLeft(), false), px(22), K.WHITE, M.BLACK, 2)
		table.insert(clocks, { l = tl, long = false })
		local cols = if k then 6 else 3
		local tw = (rw - (cols - 1) * px(12)) / cols
		local th = if k then tw else px(120)
		for i, id in rot.daily do
			local so = Shop.offer(id)
			if not so then continue end
			local cx, cy = ((i - 1) % cols) * (tw + px(12)), ry + px(56) + px(14) + math.floor((i - 1) / cols) * (th + px(12))
			local t = new("TextButton", { Name = "T_" .. id, AutoButtonColor = false, Text = "", BorderSizePixel = 0,
				Position = UDim2.fromOffset(rx + cx, cy), Size = UDim2.fromOffset(tw, th) }, sc)
			corner(t, px(12))
			dark(t, nil, 0.07)
			tint(t, so.rarity)
			local view = new("Frame", { BackgroundTransparency = 1, Position = UDim2.fromScale(0.07, 0.12), Size = UDim2.fromScale(0.86, 0.72), ZIndex = 2 }, t)
			-- (a hat on its own, big: on a gun it was a speck. critics, 3 Dec)
			lazy(view, function() preview(t, view, so.kind, so.item, so, nil, 0.86) end)
			grow(t, view)
			if Till.owns(so.kind, so.item, so.weapon) then chip(t, "OWNED", false, UDim2.new(0, px(6), 0, px(6)), nil, 4, px(12), px(8), px(3)) end
			t.MouseButton1Click:Connect(function() ShopUI.inspect(id) end)
		end
		local rows = math.ceil(#rot.daily / cols)
		local dy = ry + px(56) + px(14) + rows * (th + px(12)) + px(2)
		local deals, dr = strip(sc, "YOUR DEALS", rx, dy, rw, px(56), px(22))
		local left = words(dr, "", px(15), K.MUTED, M.SANS, 1)
		getDeals(function(list)
			if not left.Parent then return end
			local n = 0
			for _, d in list or {} do if not d.bought and not d.owned then n += 1 end end
			left.Text = if list then (n .. " left today") else ""
		end)
		local db = new("TextButton", { BackgroundTransparency = 1, Text = "", Size = UDim2.fromScale(1, 1), ZIndex = 3 }, deals)
		db.MouseButton1Click:Connect(function() ShopUI.tab("daily") end)
		-- the crates
		y = math.max(y + fh, dy + px(56)) + px(34)
		y = heading(sc, "CRATES", "coins and tickets too", y, "shop")
		local boxes = {}
		for _, o in Shop.containers do if not o.legacy and (not o.spray or #boxes < 3) then table.insert(boxes, o) end end
		local per = if k then 1 else 3
		local cw = (W - (per - 1) * gap) / per
		local ch = if k then px(130) else px(150)
		for i, o in boxes do
			if i > 3 then break end
			local col = (i - 1) % per
			if i > 1 and col == 0 then y += ch + gap end
			crateRow(sc, o, col * (cw + gap), y, cw, ch)
		end
		y += ch + px(30)
		sc.CanvasSize = UDim2.fromOffset(0, y)
	end

	-- BUNDLES: every bundle and skin set as a banner: the featured one full width, then two a row, then three
	local function fillSets()
		local sc = scroller(pages.sets)
		local W, k = bw(), S.compact
		local fx = W / px(1260)
		local list = {}
		local rot = Shop.rotation()
		local feat = Shop.offer(rot.hero)
		if feat then table.insert(list, feat) end
		-- (the mock's order first: Tea House, Machine Shop, Deep Space, Night Shift, Quarry; then the rest as the shop lists them)
		local FIRST = { bundle_teahouse = 1, bundle_machineshop = 2, bundle_deepspace = 3, bundle_nightshift = 4, bundle_quarry = 5 }
		local rest = {}
		for _, b in Shop.shown(true) do if not feat or b.id ~= feat.id then table.insert(rest, b) end end
		local order = {}
		for i2, b in rest do order[b] = FIRST[b.id] or (100 + i2) end
		table.sort(rest, function(a, b) return order[a] < order[b] end)
		for _, b in rest do table.insert(list, b) end
		local y = TOP
		local i, band = 1, 0
		while i <= #list do
			local per = if i == 1 then 1 elseif k then (if band % 2 == 0 then 1 else 2) else (if band % 2 == 0 then 2 else 3)
			per = math.min(per, #list - i + 1)
			local g = if per == 3 then px(15) else px(14)
			local w = (W - (per - 1) * g) / per
			local h = if per == 1 then px(300) elseif per == 2 then px(270) else px(250)
			if k then h = h * 0.8 end
			for j = 0, per - 1 do
				local o = list[i + j]
				local spec
				if per == 1 then
					spec = { hero = { px(-50) * fx, px(-100), px(740) * fx, px(380) }, zoom = 0.92, tiles = if k then { W * 0.44, px(30), 4, px(92), 4 } else { px(660) * fx, px(40), 4, px(132) * math.min(fx, 1), 4 },
						name = px(72), sub = lineOf(o), tag = if i + j == 1 then "FEATURED" else nil }
				elseif per == 2 then
					spec = { hero = { if j > 0 then px(10) else px(-34), px(-70), w * 0.72, w * 0.44 }, zoom = 0.82, tiles = if k then nil else { w * 245 / 623, px(22), 4, px(82), 4 },
						name = px(44), sub = lineOf(o) }
				else
					spec = { hero = { px(-26), px(-70), w * 0.95, w * 0.56 }, zoom = 0.82, name = px(40), sub = if o.set then "SKIN SET" else "BUNDLE", top = true }
				end
				banner(sc, o, j * (w + g), y, w, h, spec)
			end
			y += h + px(44)
			i += per
			if i > 2 then band += 1 end
		end
		sc.CanvasSize = UDim2.fromOffset(0, y)
	end

	-- DAILY: today's six with the countdown, your deals, the finishers
	local dealGen = 0
	local function finPreview(skin: string)
		local id = finOf(skin)
		local m = script.Parent:FindFirstChild("Finisher")
		if not id or not (m and m:IsA("ModuleScript")) then return end
		local ok, F = pcall(require, m)
		if not ok or type(F) ~= "table" or type((F :: any).preview) ~= "function" then return end
		play("click")
		UI.blur.Enabled = false; UI.tint.Enabled = false
		task.spawn(function()
			pcall((F :: any).preview, id, { skin = skin })
			local t0 = os.clock()
			repeat task.wait(0.1) until os.clock() - t0 > 10 or type((F :: any).isPlaying) ~= "function" or not (F :: any).isPlaying()
			if S.open then UI.blur.Enabled = true; UI.tint.Enabled = true end
		end)
	end
	local function fillDaily()
		local sc = scroller(pages.daily)
		local W, k = bw(), S.compact
		local gap = px(14)
		local y = TOP
		local sh = if k then px(56) else px(64)
		local _, right = strip(sc, "TODAY", 0, y, W, sh, px(26))
		words(right, "new items in", px(17), K.MUTED, M.SANS, 1)
		local tl = words(right, clockText(Shop.secondsLeft(), true), px(28), K.WHITE, M.BLACK, 2)
		table.insert(clocks, { l = tl, long = true })
		y += sh + px(40)
		local rot = Shop.rotation()
		local per = if k then 3 else 6
		local cw = (W - (per - 1) * gap) / per
		local ch = if k then px(200) else px(236)
		for i, id in rot.daily do
			local so = Shop.offer(id)
			if not so then continue end
			local col = (i - 1) % per
			if i > 1 and col == 0 then y += ch + px(40) end
			dailyCard(sc, so, col * (cw + gap), y, cw, ch)
		end
		y += ch + px(46)
		-- your deals (the Deals remote; the buy is ShopUI.askDeal's)
		y = heading(sc, "YOUR DEALS", "three a day, one each", y)
		local dealsY = y
		local dh = px(130)
		y += dh + px(30)
		dealGen += 1
		local gen = dealGen
		local note = label(sc, "loading your deals", px(15), K.MUTED, M.SANS, Enum.TextXAlignment.Center)
		note.Position = UDim2.fromOffset(0, dealsY); note.Size = UDim2.new(1, 0, 0, dh)
		getDeals(function(list)
			if gen ~= dealGen or not sc.Parent then return end
			if not list then note.Text = "can't load your deals right now"; return end
			if #list == 0 then note.Text = "you have every skin that's on sale"; return end
			note.Visible = false
			local dw = (W - 2 * gap) / 3
			for i, d in list do
				if i > 3 then break end
				local c = new("TextButton", { Name = "Deal" .. i, AutoButtonColor = false, Text = "", BorderSizePixel = 0,
					Position = UDim2.fromOffset((i - 1) * (dw + gap), dealsY), Size = UDim2.fromOffset(dw, dh) }, sc)
				corner(c, px(16))
				dark(c)
				local view = new("Frame", { BackgroundTransparency = 1, Position = UDim2.fromOffset(px(14), px(18)), Size = UDim2.fromOffset(px(200), px(94)), ZIndex = 2 }, c)
				lazy(view, function()
					local m = V.gun(d.weapon, nil, nil, nil, d.skin)
					if m then m:SetAttribute("ShopFit", "box") end -- (fitted by its box: a knife or a calculator fills the picture too)
					V.show(view, m, SPIN, 1.0)
				end)
				grow(c, view)
				chip(c, "-" .. tostring(d.pct) .. "%", true, UDim2.fromOffset(px(14), px(12)), nil, 4, px(16), px(10), px(4))
				local nm = label(c, tostring(d.name), px(18), K.WHITE, M.SANSX)
				nm.Position = UDim2.fromOffset(px(232), px(18)); nm.Size = UDim2.new(1, -px(246), 0, px(22))
				local coinsD = Shop.coinsOnly() and not Shop.free()
				local was = if coinsD then commas(Shop.coinPrice({ type = "single", kind = "skin", rarity = d.rarity }) or 0) else commas(d.was or 0)
				local wl = label(c, "<s>" .. was .. "</s>", px(15), K.WAS, M.SANS)
				wl.Position = UDim2.fromOffset(px(232), px(46)); wl.Size = UDim2.new(1, -px(246), 0, px(18))
				local o = { h = px(42), fs = px(19), pad = px(16), pos = UDim2.new(1, -px(14), 1, -px(14)), z = 4 }
				local b
				if d.bought then b = buy(c, "dark", "YOURS", o)
				elseif d.owned then b = buy(c, "dark", "OWNED", o)
				elseif Shop.free() then b = buy(c, "robux", "CLAIM", o)
				elseif coinsD then b = buy(c, "coins", commas(Shop.coinDealPrice(d.skin, d.pct)), o)
				else b = buy(c, "robux", commas(d.price or 0), o) end
				local can = not d.bought and not d.owned
				b.MouseButton1Click:Connect(function() if can then ShopUI.askDeal(d.skin) end end)
				c.MouseButton1Click:Connect(function() if can then ShopUI.askDeal(d.skin) end end)
			end
		end)
		-- the finishers: the skins that have one, each with its set's price (a set's piece isn't sold alone)
		if finOf("") == nil and Fins then
			local ids = Fins.ordered()
			local tiles = {}
			for _, fid in ids do
				local row = Fins.LIST[fid]
				if row and row.built and type(row.skins) == "table" and row.skins[1] then table.insert(tiles, { id = fid, row = row, skin = row.skins[1] }) end
			end
			if #tiles > 0 then
				y = heading(sc, "FINISHERS", "skins with their own finisher", y, "play")
				-- (every finisher in one row on a PC, narrower when there are more than the mock's seven; a phone: even rows
				-- of four. never a half-empty last row: main, 3 Dec)
				local fper = if k then 4 else math.clamp(#tiles, 7, 9)
				local fw = (W - (fper - 1) * gap) / fper
				local fh = if k then px(140) else px(168)
				for i, e in tiles do
					local col = (i - 1) % fper
					if i > 1 and col == 0 then y += fh + px(30) end
					local setO = if type(e.row.set) == "string" and e.row.set ~= "" then Shop.offer(e.row.set) else nil
					local c = new("TextButton", { Name = "F_" .. e.id, AutoButtonColor = false, Text = "", BorderSizePixel = 0, BackgroundColor3 = Color3.new(1, 1, 1),
						BackgroundTransparency = see() * 0.6, Position = UDim2.fromOffset(col * (fw + gap), y), Size = UDim2.fromOffset(fw, fh), ClipsDescendants = false }, sc)
					corner(c, px(16))
					new("UIGradient", { Rotation = 90, Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, hex("3A3A40")), ColorSequenceKeypoint.new(0.85, K.TAB2),
						ColorSequenceKeypoint.new(1, K.TAB2) }) }, c)
					stroke(c, K.P1, 0.75, px(2))
					local view = new("Frame", { BackgroundTransparency = 1, Position = UDim2.fromOffset(px(10), px(20)), Size = UDim2.new(1, -px(20), 0, px(86)), ZIndex = 2 }, c)
					local wid = Shop.skinWeapon(e.skin)
					lazy(view, function() V.show(view, V.gun(wid or "ar", nil, nil, nil, e.skin), SPIN, 0.8) end)
					grow(c, view)
					local pv = new("TextButton", { Name = "Play", AutoButtonColor = false, Text = "", BorderSizePixel = 0, BackgroundColor3 = K.TAB2,
						BackgroundTransparency = 0.15, Position = UDim2.fromOffset(px(10), px(10)), Size = UDim2.fromOffset(px(30), px(30)), ZIndex = 4 }, c)
					corner(pv, px(9))
					Look.cell(pv, "play", { Position = UDim2.fromOffset(px(7), px(7)), Size = UDim2.fromOffset(px(16), px(16)), ZIndex = 5 })
					pv.MouseButton1Click:Connect(function() finPreview(e.skin) end)
					local owned = Till.owns("skin", e.skin)
					local o = { h = px(34), fs = px(16), pad = px(12), r = px(12), lip = px(3), pos = UDim2.new(0.5, 0, 1, px(12)), anchor = Vector2.new(0.5, 1), z = 5 }
					local b
					if owned then b = buy(c, "dark", "OWNED", o)
					elseif setO then
						local kd, n = costOf(setO)
						b = buy(c, if kd == "coins" then "coins" else "robux", if n then commas(n) else (if kd == "owned" then "OWNED" else "SET"), o)
					else b = buy(c, "dark", "VIP", o) end
					local function go()
						if setO then ShopUI.inspect(setO.id)
						elseif ShopUI.viewOffer("view:skin:" .. e.skin) then ShopUI.inspect("view:skin:" .. e.skin) end
					end
					b.MouseButton1Click:Connect(go)
					c.MouseButton1Click:Connect(go)
				end
				y += fh + px(34)
			end
		end
		sc.CanvasSize = UDim2.fromOffset(0, y)
	end

	-- HOUSE HUNT: its own tab (main's call, 3 Dec): ShopBundles' cards, three to a row (two on a phone)
	local function fillHunt()
		local sc = scroller(pages.hunt)
		local W, k = bw(), S.compact
		local gap = px(14)
		local y = TOP
		local sh = if k then px(56) else px(64)
		local _, right = strip(sc, "HOUSE HUNT", 0, y, W, sh, px(26))
		words(right, "yours to keep  ·  Robux or coins", px(17), K.MUTED, M.SANS, 1)
		y += sh + px(24)
		for _, hnd in X.huntMounts or {} do pcall(hnd.destroy) end
		if X.huntMounts then table.clear(X.huntMounts) end
		if type(Shop.hunt) == "table" and X.huntCard then
			local per = if k then 2 else 3
			local hw = (W - (per - 1) * gap) / per
			local hh = if k then 240 else 320
			for i, o in Shop.hunt do
				local col = (i - 1) % per
				if i > 1 and col == 0 then y += hh + gap end
				local c = X.huntCard(sc, o, hw, hh)
				dark(c)
				c.Position = UDim2.fromOffset(col * (hw + gap), y); c.Size = UDim2.fromOffset(hw, hh)
				local pic = c:FindFirstChild("Pic")
				if pic and pic:IsA("GuiObject") then
					grow(c, pic)
					-- (the well in the card's own tone, not the renders' grey: the picture multiplied down to the kit's
					-- charcoal-violet, the panel behind it the same. main, 3 Dec)
					pic.BackgroundColor3 = rgb(46, 46, 51)
					for _, d in pic:GetDescendants() do
						if d:IsA("ImageLabel") then d.ImageColor3 = rgb(206, 206, 212) end
					end
				end
			end
			y += hh + gap
		end
		sc.CanvasSize = UDim2.fromOffset(0, y)
	end

	-- COINS, the mock's .pk: the packs as big cards (the amount, the bonus, the Robux button), and VIP
	local function fillPacks()
		local sc = scroller(pages.packs)
		local W, k = bw(), S.compact
		local gap = px(18)
		local packs = Shop.coinPacks()
		local sell = Shop.ROBUX == true and not Shop.free()
		local function card(name: string, x: number, y: number, w: number, h: number, bgc: Color3?, big: boolean): (Frame, CanvasGroup)
			local c = new("Frame", { Name = name, BorderSizePixel = 0, BackgroundTransparency = 1, Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(w, h) }, sc)
			corner(c, px(22))
			stroke(c, Color3.new(1, 1, 1), 0.92, px(2))
			-- (the picture and its shade in a CanvasGroup: cut to the card's round corners)
			local art = new("CanvasGroup", { Name = "Art", BorderSizePixel = 0, BackgroundColor3 = bgc or hex("26262B"), BackgroundTransparency = see() * 0.6,
				Size = UDim2.fromScale(1, 1), ZIndex = 1 }, c)
			corner(art, px(22))
			return c, art
		end
		local function texts(c: Frame, amount: string, small: string, bonus: string?, big: boolean, h: number)
			local ts = if big then px(64) else px(50)
			if k then ts *= 0.72 end
			local amt = label(c, amount, ts, K.WHITE, M.BLACK)
			edge(amt)
			amt.ZIndex = 3; amt.Position = UDim2.fromOffset(px(26), px(24)); amt.Size = UDim2.new(0.7, 0, 0, ts * 1.15)
			local sl = label(c, small, px(20), K.LAV, M.BLACK)
			sl.ZIndex = 3; sl.Position = UDim2.fromOffset(px(26), px(24) + ts * 1.15 + px(4)); sl.Size = UDim2.fromOffset(px(300), px(24))
			if bonus and bonus ~= "" then
				local b = new("Frame", { Name = "Bonus", BorderSizePixel = 0, BackgroundColor3 = K.WHITE, BackgroundTransparency = 0.88,
					Position = UDim2.fromOffset(px(26), if big then px(146) else px(120)), Size = UDim2.fromOffset(0, 0), AutomaticSize = Enum.AutomaticSize.XY, ZIndex = 3 }, c)
				corner(b, px(9))
				new("UIPadding", { PaddingLeft = UDim.new(0, px(12)), PaddingRight = UDim.new(0, px(12)), PaddingTop = UDim.new(0, px(5)), PaddingBottom = UDim.new(0, px(5)) }, b)
				local bl = label(b, bonus, px(15), K.LAV, M.SANS)
				bl.AutomaticSize = Enum.AutomaticSize.X; bl.Size = UDim2.fromOffset(0, px(18)); bl.ZIndex = 4; bl.TextTruncate = Enum.TextTruncate.None
			end
		end
		local function pack(o: any, x: number, y: number, w: number, h: number, big: boolean)
			local c, art = card("P_" .. o.id, x, y, w, h, if big then hex("3A2A12") else nil, big)
			if type(o.image) == "string" and o.image ~= "" then
				local ih = if big then px(340) else px(300)
				if k then ih *= 0.72 end
				local img = new("ImageLabel", { Name = "Pic", BackgroundTransparency = 1, Image = o.image, ScaleType = Enum.ScaleType.Fit, ImageTransparency = 0.05,
					AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, px(40), 0, -px(10)), Size = UDim2.fromOffset(ih, ih), ZIndex = 1 }, art)
				grow(c, img)
			end
			local shade = new("Frame", { BorderSizePixel = 0, BackgroundColor3 = K.CHAR, Size = UDim2.fromScale(1, 1), ZIndex = 2 }, art)
			new("UIGradient", { Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.04), NumberSequenceKeypoint.new(0.34, 0.04),
				NumberSequenceKeypoint.new(0.7, 0.8), NumberSequenceKeypoint.new(1, 1) }) }, shade)
			texts(c, commas(o.amount), "COINS", if (tonumber(o.bonus) or 0) > 0 then commas(o.bonus) .. " of them bonus" else nil, big, h)
			local b = buy(c, "robux", commas(o.robux), { pos = UDim2.new(0, px(26), 1, -px(24)), anchor = Vector2.new(0, 1), z = 4 })
			b.MouseButton1Click:Connect(function() if sell then ShopUI.prompt(o) end end)
		end
		local y = TOP
		local per = if k then 2 else 3
		local cw = (W - (per - 1) * gap) / per
		local ch = if k then px(200) else px(262)
		for i = 1, math.min(3, #packs) do
			local col = (i - 1) % per
			if i > 1 and col == 0 then y += ch + gap end
			pack(packs[i], col * (cw + gap), y, cw, ch, false)
		end
		y += ch + gap
		local bw2 = (W - gap) / 2
		local bh2 = if k then px(240) else px(300)
		if packs[4] then pack(packs[4], 0, y, bw2, bh2, true) end
		-- VIP: the game pass, yours for good; GIFT gives it to someone (VIP's own product)
		local v, vart = card("VIP", bw2 + gap, y, bw2, bh2, Color3.new(1, 1, 1), true)
		new("UIGradient", { Rotation = 20, Color = ColorSequence.new(hex("1C1C1F"), hex("4A4A52")) }, vart)
		local dh = if k then px(220) else px(300)
		local view = new("Frame", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -px(10), 0, -px(6)), Size = UDim2.fromOffset(dh, dh), ZIndex = 2 }, v)
		lazy(view, function() V.show(view, V.hat("royalduck"), SPIN, 0.7) end)
		grow(v, view)
		texts(v, "VIP", "FOR GOOD", string.lower(string.sub(Shop.vip.blurb or "", 1, 1)) .. string.sub(string.gsub(Shop.vip.blurb or "", "%.$", ""), 2), true, bh2)
		local mine = me:GetAttribute("VIP") == true
		local vb = buy(v, if mine then "dark" else "robux", if mine then "YOURS" else commas(Shop.MONEY.vip or 399), { pos = UDim2.new(0, px(26), 1, -px(24)), anchor = Vector2.new(0, 1), z = 4 })
		vb.MouseButton1Click:Connect(function() if not mine then ShopUI.getVip() end end)
		if Shop.giftsOn() and sell then
			local gb = buy(v, "dark", "GIFT", { pos = UDim2.new(1, -px(26), 1, -px(24)), anchor = Vector2.new(1, 1), z = 4 })
			gb.MouseButton1Click:Connect(function() ShopUI.showGift("vipgift") end)
		end
		y += bh2 + px(30)
		sc.CanvasSize = UDim2.fromOffset(0, y)
	end

	-- ---------------------------------------------------------------- CHRISTMAS (4 Dec 2026; Shared.EventConfig, the plan
	-- side-session-notes .../event-xmas/PLAN.md). the owner: "Christmas skin bundle, custom case and spray and duffel bag
	-- stuff for an event shop! You earn candy canes as an extra currency?". the tab is in the row only while the event
	-- is on. its own look inside the kit: a night-blue wash with a light snowfall over the header, the cane chip in the
	-- event's red; then the Christmas set, the three containers (canes or Robux; the case Robux only), and how canes
	-- are earned with today's three event quests. canes never go in the top bar (the owner's rule: coins and tickets)
	local XR = rgb(200, 44, 52) -- (the event's red: the cane chip, the containers' band)
	local NIGHT = { rgb(34, 52, 96), rgb(14, 20, 44) }
	-- a small candy cane drawn from frames (no picture yet): a red and white striped round tag
	local function caneIcon(parent: Instance, size: number, z: number): Frame
		local f = new("Frame", { Name = "Cane", BorderSizePixel = 0, BackgroundColor3 = Color3.new(1, 1, 1), Size = UDim2.fromOffset(size, size), ZIndex = z }, parent)
		corner(f, size / 2)
		local ks = {}
		local n = 7
		for i = 0, n - 1 do
			local c = if i % 2 == 0 then XR else rgb(250, 246, 240)
			table.insert(ks, ColorSequenceKeypoint.new(i / n, c))
			table.insert(ks, ColorSequenceKeypoint.new(math.min(1, (i + 1) / n - 0.001), c))
		end
		ks[#ks] = ColorSequenceKeypoint.new(1, ks[#ks].Value)
		new("UIGradient", { Rotation = 45, Color = ColorSequence.new(ks) }, f)
		stroke(f, Color3.new(1, 1, 1), 0.55, math.max(1, size / 14))
		return f
	end
	X.caneIcon = caneIcon
	-- a light snowfall inside a frame (stops when the frame leaves the screen)
	local function snow(host: GuiObject, count: number)
		local flakes = {}
		local rng = Random.new(7)
		for i = 1, count do
			local s = rng:NextNumber(px(3), px(7))
			local fl = new("Frame", { Name = "Flake", BorderSizePixel = 0, BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = rng:NextNumber(0.35, 0.75),
				AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(s, s), ZIndex = host.ZIndex + 1 }, host)
			corner(fl, s / 2)
			table.insert(flakes, { f = fl, x = rng:NextNumber(), y = rng:NextNumber(), v = rng:NextNumber(0.05, 0.12), w = rng:NextNumber(0, math.pi * 2) })
		end
		local con: RBXScriptConnection? = nil
		con = RunService.RenderStepped:Connect(function(dt)
			if not host.Parent then if con then con:Disconnect() end; return end
			if not host.Visible then return end
			local t = os.clock()
			for _, e in flakes do
				e.y += e.v * dt
				if e.y > 1.05 then e.y = -0.05; e.x = rng:NextNumber() end
				e.f.Position = UDim2.fromScale(e.x + math.sin(t * 0.6 + e.w) * 0.01, e.y)
			end
		end)
	end
	local function questsRemote(): RemoteFunction?
		local f = ReplicatedStorage:FindFirstChild("JankfireRemotes")
		local r = f and f:FindFirstChild("Quests")
		return if r and r:IsA("RemoteFunction") then r else nil
	end
	local xmasGen = 0
	local function fillXmas()
		xmasGen += 1
		local gen = xmasGen
		local sc = scroller(pages.xmas)
		local W, k = bw(), S.compact
		local EVC = Shop.Event
		local cfg = EVC and EVC.get("xmas")
		local y = TOP
		-- the header: the event's name, how canes come and the time left; the canes you have
		local hh = if k then px(110) else px(132)
		local head = new("Frame", { Name = "XmasHead", BorderSizePixel = 0, Position = UDim2.fromOffset(0, y), Size = UDim2.fromOffset(W, hh), ClipsDescendants = true }, sc)
		corner(head, px(22))
		head.BackgroundColor3 = Color3.new(1, 1, 1)
		head.BackgroundTransparency = see() * 0.7
		grad(head, NIGHT[1], NIGHT[2], 100)
		stroke(head, Color3.new(1, 1, 1), 0.9, px(2))
		snow(head, if k then 16 else 26)
		local title = label(head, "CHRISTMAS", if k then px(34) else px(46), K.WHITE, M.BLACK)
		edge(title)
		title.Position = UDim2.fromOffset(px(30), px(18)); title.Size = UDim2.new(0.6, 0, 0, px(52)); title.ZIndex = 4
		local sub = label(head, "", px(17), rgb(206, 216, 240), M.SANS)
		sub.Position = UDim2.fromOffset(px(32), hh - px(48)); sub.Size = UDim2.new(0.62, 0, 0, px(26)); sub.ZIndex = 4
		local function subText()
			if not (EVC and EVC.live("xmas")) then return "the event is over" end
			return "earn Candy Canes by playing  ·  ends in " .. EVC.leftText("xmas")
		end
		sub.Text = subText()
		-- the cane chip (right)
		local cc = new("Frame", { Name = "Canes", BorderSizePixel = 0, AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -px(26), 0.5, 0),
			Size = UDim2.fromOffset(0, px(64)), AutomaticSize = Enum.AutomaticSize.X, ZIndex = 4 }, head)
		corner(cc, px(32))
		cc.BackgroundColor3 = rgb(20, 24, 44); cc.BackgroundTransparency = 0.25
		stroke(cc, Color3.new(1, 1, 1), 0.8, px(2))
		new("UIPadding", { PaddingLeft = UDim.new(0, px(10)), PaddingRight = UDim.new(0, px(24)) }, cc)
		new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, px(12)),
			SortOrder = Enum.SortOrder.LayoutOrder }, cc)
		local ic = caneIcon(cc, px(44), 5); ic.LayoutOrder = 1
		local cn = label(cc, commas(tonumber(me:GetAttribute("Canes")) or 0), px(32), K.WHITE, M.BLACK)
		cn.AutomaticSize = Enum.AutomaticSize.X; cn.Size = UDim2.fromOffset(0, px(64)); cn.LayoutOrder = 2; cn.ZIndex = 5; cn.TextTruncate = Enum.TextTruncate.None
		local cw = label(cc, "CANDY CANES", px(15), rgb(206, 216, 240), M.BLACK)
		cw.AutomaticSize = Enum.AutomaticSize.X; cw.Size = UDim2.fromOffset(0, px(64)); cw.LayoutOrder = 3; cw.ZIndex = 5; cw.TextTruncate = Enum.TextTruncate.None
		y += hh + px(30)

		-- the Christmas skins (guns-remodel; the owner, 4 Dec: "various skins instead of a set"): the Legendary ones take
		-- turns in a big showcase (the Epics till there's a Legendary); then every one as a tile, each its own Robux buy
		local skins = if type(Shop.eventSkins) == "function" then Shop.eventSkins("xmas") else {}
		local legs = {}
		for _, o in skins do if o.rarity == "legendary" then table.insert(legs, o) end end
		if #legs == 0 then for _, o in skins do if o.rarity == "epic" then table.insert(legs, o) end end end
		if #legs == 0 then for _, o in skins do table.insert(legs, o) end end -- (12 Dec: the launch's two are rares)
		-- (12 Dec 2026, the launch: main, "anything not finished stays hidden, no coming soon items and no empty tiles":
		-- no showcase till there's a Christmas skin to show)
		if #legs > 0 then
		local fx = W / px(1260)
		local hh2 = if k then px(230) else px(300)
		local hero = new("TextButton", { Name = "XmasHero", AutoButtonColor = false, Text = "", BorderSizePixel = 0, Position = UDim2.fromOffset(0, y),
			Size = UDim2.fromOffset(W, hh2) }, sc)
		corner(hero, px(22))
		hero.BackgroundColor3 = Color3.new(1, 1, 1); hero.BackgroundTransparency = see() * 0.6
		grad(hero, rgb(118, 30, 40), rgb(38, 12, 22), 20)
		stroke(hero, Color3.new(1, 1, 1), 0.9, px(2))
		snow(hero, if k then 10 else 16)
		local stage = new("Frame", { Name = "Gun", BackgroundTransparency = 1, Position = UDim2.fromOffset(-px(30) * fx, -px(80)), Size = UDim2.fromOffset(W * 0.64, hh2 + px(110)), ZIndex = 3 }, hero)
		grow(hero, stage)
		local hn = label(hero, "", if k then px(40) else px(58), K.WHITE, M.BLACK, Enum.TextXAlignment.Right)
		edge(hn)
		hn.AnchorPoint = Vector2.new(1, 0); hn.Position = UDim2.new(1, -px(30), 0, px(30)); hn.Size = UDim2.new(0.52, 0, 0, px(70)); hn.ZIndex = 4
		local hs = label(hero, "", px(17), rgb(240, 210, 214), M.BLACK, Enum.TextXAlignment.Right)
		hs.AnchorPoint = Vector2.new(1, 0); hs.Position = UDim2.new(1, -px(32), 0, px(100)); hs.Size = UDim2.new(0.52, 0, 0, px(24)); hs.ZIndex = 4
		local dots = new("Frame", { Name = "Dots", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, px(30), 1, -px(24)),
			Size = UDim2.fromOffset(px(200), px(12)), ZIndex = 4 }, hero)
		new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0, px(8)), SortOrder = Enum.SortOrder.LayoutOrder }, dots)
		local dl = {}
		for i = 1, if #legs > 1 then #legs else 0 do
			local d = new("Frame", { BorderSizePixel = 0, BackgroundColor3 = K.WHITE, Size = UDim2.fromOffset(px(10), px(10)), LayoutOrder = i, ZIndex = 5 }, dots)
			corner(d, px(5))
			dl[i] = d
		end
		local heroBtn: TextButton? = nil
		local cur = 0
		local function showHero(i: number)
			cur = i
			local o = legs[i]
			if heroBtn and heroBtn.Parent then (heroBtn.Parent :: Instance):Destroy() end
			heroBtn = nil
			for j, d in dl do d.BackgroundTransparency = if j == i then 0 else 0.7 end
			if not o then return end
			hn.Text = string.upper(o.name)
			hs.Text = string.upper(o.rarity) .. "  ·  " .. string.upper(Shop.weaponName(o.weapon))
			V.show(stage, V.gun(o.weapon or "ar", nil, nil, nil, o.item), SPIN, 0.95)
			heroBtn = priceFor(hero, o, { pos = UDim2.new(1, -px(30), 1, -px(26)), anchor = Vector2.new(1, 1), z = 6 })
		end
		showHero(1)
		hero.MouseButton1Click:Connect(function() local o = legs[cur]; if o then ShopUI.inspect(o.id) end end)
		if #legs > 1 then
			task.spawn(function()
				while gen == xmasGen and hero.Parent do
					task.wait(5)
					if gen ~= xmasGen or not hero.Parent then break end
					if hero.Visible and pages.xmas.Visible then showHero(cur % #legs + 1) end
				end
			end)
		end
		y += hh2 + px(44)
		end
		if #skins > 0 then
			y = heading(sc, "CHRISTMAS SKINS", "each one on its own  ·  they're in the case too", y)
			local per = if k then 3 else 4
			local g2 = px(14)
			local tw = (W - (per - 1) * g2) / per
			local th = if k then px(200) else px(236)
			for i, o in skins do
				local col = (i - 1) % per
				if i > 1 and col == 0 then y += th + g2 end
				local c = new("TextButton", { Name = "S_" .. o.item, AutoButtonColor = false, Text = "", BorderSizePixel = 0, Position = UDim2.fromOffset(col * (tw + g2), y),
					Size = UDim2.fromOffset(tw, th) }, sc)
				corner(c, px(18))
				dark(c)
				tint(c, o.rarity)
				local view = new("Frame", { Name = "View", BackgroundTransparency = 1, Position = UDim2.fromOffset(px(8), px(6)), Size = UDim2.new(1, -px(16), 0, th * 0.56), ZIndex = 2 }, c)
				lazy(view, function() V.show(view, V.gun(o.weapon or "ar", nil, nil, nil, o.item), SPIN, 0.9) end)
				grow(c, view)
				local nm2 = label(c, string.upper(o.name), px(18), K.WHITE, M.BLACK)
				edge(nm2)
				nm2.Position = UDim2.fromOffset(px(16), th * 0.58); nm2.Size = UDim2.new(1, -px(32), 0, px(24)); nm2.ZIndex = 3
				local r2 = label(c, string.upper(o.rarity), px(13), rarityCol(o.rarity), M.BLACK)
				r2.Position = UDim2.fromOffset(px(16), th * 0.58 + px(26)); r2.Size = UDim2.new(1, -px(32), 0, px(18)); r2.ZIndex = 3
				priceFor(c, o, { h = px(40), fs = px(17), pad = px(14), pos = UDim2.new(1, -px(14), 1, -px(14)), anchor = Vector2.new(1, 1), z = 5 })
				c.MouseButton1Click:Connect(function() ShopUI.inspect(o.id) end)
			end
			y += th + px(40)
		end

		-- the three containers (12 Dec 2026, the launch: only the ones that can be had now; a box with nothing in it on
		-- Roblox yet (the Christmas Case till its skins are in) or no way to pay isn't shown at all, never COMING SOON)
		local list = {}
		local caseIn = false
		for _, o in (Shop.eventBoxes and Shop.eventBoxes.xmas or {}) :: { any } do
			if not Shop.soon(o.id) and (o.canes or (o.robux and Shop.containerProduct(o.id))) then
				table.insert(list, o)
				if not o.canes then caseIn = true end
			end
		end
		if #list > 0 then
		y = heading(sc, "CHRISTMAS CRATES", if caseIn then "candy canes or Robux  ·  the case Robux only" else "candy canes or Robux", y, "shop")
		local gap = px(14)
		local per = math.max(1, #list)
		local cwid = (W - (per - 1) * gap) / per
		local ch = if k then px(300) else px(380)
		for i, o in list do
			local x = (i - 1) * (cwid + gap)
			local c = new("TextButton", { Name = "X_" .. o.id, AutoButtonColor = false, Text = "", BorderSizePixel = 0, Position = UDim2.fromOffset(x, y),
				Size = UDim2.fromOffset(cwid, ch) }, sc)
			corner(c, px(20))
			dark(c)
			tint(c, o.rarity)
			local view = new("Frame", { Name = "View", BackgroundTransparency = 1, Position = UDim2.fromOffset(px(10), px(12)), Size = UDim2.new(1, -px(20), 0, ch * 0.46), ZIndex = 2 }, c)
			lazy(view, function() V.show(view, V.container(o.id), SPIN, if o.spray then 0.96 else 0.8) end)
			grow(c, view)
			local soon = Shop.soon(o.id)
			local nm = label(c, string.upper(o.name), if k then px(20) else px(24), K.WHITE, M.BLACK)
			edge(nm)
			nm.Position = UDim2.fromOffset(px(20), ch * 0.46 + px(16)); nm.Size = UDim2.new(1, -px(40), 0, px(30)); nm.ZIndex = 3
			local bl = label(c, o.blurb or "", px(15), K.MUTED, M.SANS)
			bl.Position = UDim2.fromOffset(px(20), ch * 0.46 + px(50)); bl.Size = UDim2.new(1, -px(40), 0, px(40)); bl.ZIndex = 3
			bl.TextWrapped = true; bl.TextYAlignment = Enum.TextYAlignment.Top; bl.TextTruncate = Enum.TextTruncate.None
			if soon then
				chip(c, "COMING SOON", true, UDim2.new(0, px(20), 1, -px(24)), Vector2.new(0, 1), 6)
			else
				local od = buy(c, "dark", "ODDS", { h = px(42), fs = px(17), pad = px(16), pos = UDim2.new(0, px(20), 1, -px(22)), anchor = Vector2.new(0, 1), z = 5 })
				od.MouseButton1Click:Connect(function() ShopUI.odds(o.id) end)
				local rx = px(20)
				if o.robux and Shop.containerProduct(o.id) then
					local rb = buy(c, "robux", commas(o.robux), { h = px(42), fs = px(17), pad = px(16), pos = UDim2.new(1, -rx, 1, -px(22)), z = 5 })
					rb.MouseButton1Click:Connect(function() ShopUI.ask(o.id) end)
					rx += px(120)
				end
				if o.canes then
					local have = (tonumber(me:GetAttribute("Canes")) or 0) >= o.canes
					local cb = buy(c, "dark", commas(o.canes), { h = px(42), fs = px(17), pad = px(16), pos = UDim2.new(1, -rx, 1, -px(22)), z = 5 })
					local row = cb:FindFirstChild("Row")
					if row then local ci = caneIcon(row, px(22), 8); ci.LayoutOrder = 0 end
					if not have then cb.BackgroundTransparency = 0.35 end
					cb.MouseButton1Click:Connect(function() ShopUI.ask(o.id) end)
				elseif not o.robux then
					chip(c, "ROBUX SOON", false, UDim2.new(1, -px(20), 1, -px(24)), Vector2.new(1, 1), 6)
				end
			end
			c.MouseButton1Click:Connect(function() if not soon then ShopUI.ask(o.id) end end)
		end
		y += ch + px(40)
		end

		-- how canes are earned, and today's event quests
		y = heading(sc, "EARN CANDY CANES", "while the event is on", y)
		local ph = if k then px(300) else px(330)
		local panel = new("Frame", { Name = "Earn", BorderSizePixel = 0, Position = UDim2.fromOffset(0, y), Size = UDim2.fromOffset(W, ph) }, sc)
		corner(panel, px(20))
		dark(panel)
		local earn = cfg and cfg.earn or {}
		local z = cfg and cfg.zombies or {}
		local rows = {
			{ "WIN A MATCH", (earn.play or 0) + (earn.win or 0) }, { "LOSE A MATCH", earn.play or 0 }, { "ELIMINATION", earn.kill or 0 },
			{ "HOUSE HUNT ROUND", earn.huntplay or 0 }, { "ZOMBIES ROUND", z.round or 0 }, { "ZOMBIES EXTRACTION", z.extract or 0 },
		}
		local colW = (W - px(60)) / 2
		local ry = px(22)
		local rh = if k then px(30) else px(34)
		for _, r in rows do
			local a = label(panel, r[1], px(17), K.WHITE, M.BLACK)
			a.Position = UDim2.fromOffset(px(26), ry); a.Size = UDim2.fromOffset(colW * 0.7, rh); a.ZIndex = 3
			local b = label(panel, "+" .. r[2], px(17), rgb(255, 170, 170), M.BLACK, Enum.TextXAlignment.Right)
			b.Position = UDim2.fromOffset(px(26) + colW * 0.7, ry); b.Size = UDim2.fromOffset(colW * 0.3 - px(10), rh); b.ZIndex = 3
			ry += rh
		end
		local capL = label(panel, "", px(15), K.MUTED, M.SANS)
		capL.Position = UDim2.fromOffset(px(26), ry + px(6)); capL.Size = UDim2.fromOffset(colW, px(22)); capL.ZIndex = 3
		-- today's event quests (right): from the quests server
		local qx = px(40) + colW
		local qt = label(panel, "TODAY'S EVENT QUESTS", px(17), K.WHITE, M.BLACK)
		qt.Position = UDim2.fromOffset(qx, px(22)); qt.Size = UDim2.fromOffset(colW, rh); qt.ZIndex = 3
		local qbox = new("Frame", { Name = "Quests", BackgroundTransparency = 1, Position = UDim2.fromOffset(qx, px(22) + rh + px(6)), Size = UDim2.fromOffset(colW - px(10), ph - px(120)), ZIndex = 3 }, panel)
		new("UIListLayout", { Padding = UDim.new(0, px(10)), SortOrder = Enum.SortOrder.LayoutOrder }, qbox)
		local conv = label(panel, ("when the event ends, canes left turn into coins: 1 cane = %d coin%s"):format(cfg and cfg.convert or 1, if (cfg and cfg.convert or 1) == 1 then "" else "s"),
			px(14), K.MUTED, M.SANS)
		conv.Position = UDim2.fromOffset(px(26), ph - px(34)); conv.Size = UDim2.new(1, -px(52), 0, px(22)); conv.ZIndex = 3
		local function quests(ev: any)
			for _, ch2 in qbox:GetChildren() do if ch2:IsA("GuiObject") then ch2:Destroy() end end
			if type(ev) ~= "table" then return end
			capL.Text = ("from games today: %d / %d"):format(math.floor(tonumber(ev.play) or 0), math.floor(tonumber(ev.cap) or 0))
			for i, q in (if type(ev.list) == "table" then ev.list else {}) :: { any } do
				local r = new("Frame", { Name = "Q" .. i, BorderSizePixel = 0, BackgroundColor3 = K.TAB2, BackgroundTransparency = 0.3, Size = UDim2.new(1, 0, 0, px(52)), LayoutOrder = i, ZIndex = 3 }, qbox)
				corner(r, px(12))
				local t1 = label(r, tostring(q.text), px(16), if q.done then K.MUTED else K.WHITE, M.BLACK)
				t1.Position = UDim2.fromOffset(px(14), px(4)); t1.Size = UDim2.new(0.7, 0, 0, px(24)); t1.ZIndex = 4
				local t2 = label(r, if q.done then "DONE" else (tostring(q.n) .. " / " .. tostring(q.goal)), px(14), K.MUTED, M.SANS)
				t2.Position = UDim2.fromOffset(px(14), px(26)); t2.Size = UDim2.new(0.7, 0, 0, px(20)); t2.ZIndex = 4
				local t3 = label(r, "+" .. tostring(q.canes or 0), px(18), if q.done then K.MUTED else rgb(255, 170, 170), M.BLACK, Enum.TextXAlignment.Right)
				t3.AnchorPoint = Vector2.new(1, 0); t3.Position = UDim2.new(1, -px(14), 0, 0); t3.Size = UDim2.new(0.3, 0, 1, 0); t3.ZIndex = 4
			end
		end
		task.spawn(function()
			local rf = questsRemote()
			if not rf then return end
			local ok, st = pcall(function() return (rf :: RemoteFunction):InvokeServer("state") end)
			if gen ~= xmasGen or not panel.Parent then return end
			if ok and type(st) == "table" and st.ok then quests(st.ev) end
		end)
		y += ph + px(30)
		sc.CanvasSize = UDim2.fromOffset(0, y)
		-- the numbers keep up: the canes as they're paid, the countdown each 20 s
		local con = me:GetAttributeChangedSignal("Canes"):Connect(function() cn.Text = commas(tonumber(me:GetAttribute("Canes")) or 0) end)
		task.spawn(function()
			while gen == xmasGen and head.Parent do
				sub.Text = subText()
				task.wait(20)
			end
			con:Disconnect()
		end)
	end

	-- ---------------------------------------------------------------- the tab row, the wallet, the close button
	local TABS3 = {
		{ id = "home", word = "HOME" }, { id = "sets", word = "BUNDLES" }, { id = "daily", word = "DAILY" }, { id = "containers", word = "CRATES" },
		{ id = "hunt", word = "HOUSE HUNT" }, { id = "packs", word = "COINS" }, { id = "inventory", word = "MORE" },
	}
	-- (4 Dec 2026) the event's tab, second, while it's on
	if Shop.Event and Shop.Event.live("xmas") then table.insert(TABS3, 2, { id = "xmas", word = "CHRISTMAS" }) end
	local row = new("Frame", { Name = "V3Tabs", BackgroundTransparency = 1, ZIndex = 5 }, UI.stage)
	-- the open tab's glow (the mock's 0 0 22px rgba(150,112,255,.55)): two soft rims round it
	local glow1 = new("Frame", { Name = "Glow1", BackgroundTransparency = 1, ZIndex = 4, Visible = false }, row)
	corner(glow1, px(14))
	stroke(glow1, rgb(226, 36, 44), 0.72, px(4))
	local glow2 = new("Frame", { Name = "Glow2", BackgroundTransparency = 1, ZIndex = 4, Visible = false }, row)
	corner(glow2, px(18))
	stroke(glow2, rgb(226, 36, 44), 0.9, px(12))
	local tabs: { [string]: any } = {}
	local artDone = false
	for i, d in TABS3 do
		local b = new("TextButton", { Name = d.id, AutoButtonColor = false, Text = "", BorderSizePixel = 0, BackgroundColor3 = Color3.new(1, 1, 1), ZIndex = 5 }, row)
		corner(b, px(14))
		local g = grad(b, K.TAB1, K.TAB2)
		local st = stroke(b, Color3.new(1, 1, 1), 0.95, px(2))
		local art = new("Frame", { Name = "Art", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 1), ZIndex = 6 }, b)
		local w = new("TextLabel", { Name = "Word", BackgroundTransparency = 1, Text = d.word, FontFace = M.ROUND, TextColor3 = K.WHITE, TextSize = px(24), ZIndex = 8,
			AnchorPoint = Vector2.new(0, 1), TextYAlignment = Enum.TextYAlignment.Bottom }, b)
		new("UIStroke", { Color = K.OUTLINE, Thickness = px(1.2) * 1.6 }, w)
		b.MouseButton1Click:Connect(function() ShopUI.tab(d.id) end)
		b.MouseEnter:Connect(function() if S.tab ~= d.id then st.Transparency = 0.6 end end)
		b.MouseLeave:Connect(function() if S.tab ~= d.id then st.Transparency = 0.95 end end)
		tabs[d.id] = { b = b, g = g, st = st, art = art, word = w, order = i }
	end
	local function paintTabs(t: string)
		for id, tb in tabs do
			local on = id == t
			tb.b.BackgroundTransparency = if on then 0 else see() * 0.8
			tb.g.Color = if on then ColorSequence.new(FILL.purple[1], FILL.purple[2]) else ColorSequence.new(K.TAB1, K.TAB2)
			tb.st.Transparency = if on then 0.75 else 0.95
			local gl = tb.b:FindFirstChild("KitGloss")
			if gl then gl:Destroy() end
			-- (the open tab: flat lavender, as mocked; no gloss band on it)
			if on then
				glow1.Visible = true; glow2.Visible = true
				glow1.Position = tb.b.Position; glow1.Size = tb.b.Size
				glow2.Position = tb.b.Position; glow2.Size = tb.b.Size
			end
		end
	end
	-- each tab's own art over its pill: the kit's cart, the Seraph rifle, the Star Tricorne, the crate, the prop gun, a
	-- coin, the kit's grid
	local function drawArt()
		if artDone then return end
		artDone = true
		local function view(id: string, m: Model?)
			if m then V.show(tabs[id].art, m, "none", 0.78) end
		end
		local function icon(id: string, cell: string, size: number, lift: number)
			Look.cell(tabs[id].art, cell, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -px(lift)), Size = UDim2.fromOffset(px(size), px(size)),
				ZIndex = 7, ScaleType = Enum.ScaleType.Fit })
		end
		pcall(icon, "home", "shop", 56, 14)
		pcall(function() view("sets", V.gun("ar", nil, nil, nil, "ar_seraph_tripo")) end)
		pcall(function() view("daily", V.hat("tricorne")) end)
		pcall(function() view("containers", V.container("crate")) end)
		pcall(function()
			local kit = ReplicatedStorage:FindFirstChild("JankfireHuntIntro")
			local pg = kit and kit:FindFirstChild("hiT_propgun")
			if pg and pg:IsA("Model") then view("hunt", pg:Clone()) end
		end)
		pcall(icon, "packs", "coin", 52, 10)
		pcall(icon, "inventory", "grid", 46, 16)
		pcall(function() if tabs.xmas then view("xmas", V.container(if Shop.soon("cratexmas") then "bagxmas" else "cratexmas")) end end) -- (the Christmas Case once it sells, else the bag)
	end
	-- the wallet: the kit's dark pills (coins with a "+" to COINS, tickets), the mock's sizes
	local wallet = new("Frame", { Name = "V3Wallet", BackgroundTransparency = 1, AnchorPoint = Vector2.new(1, 0), Size = UDim2.fromOffset(0, px(46)),
		AutomaticSize = Enum.AutomaticSize.X, ZIndex = 5 }, UI.stage)
	new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0, px(14)), HorizontalAlignment = Enum.HorizontalAlignment.Right,
		VerticalAlignment = Enum.VerticalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder }, wallet)
	local function pill(order: number, cell: string, plus: boolean): (TextLabel, Frame, TextButton?)
		local p = new("Frame", { BorderSizePixel = 0, Size = UDim2.fromOffset(0, px(46)), AutomaticSize = Enum.AutomaticSize.X, LayoutOrder = order, ZIndex = 5 }, wallet)
		corner(p, px(23))
		p.BackgroundColor3 = K.TAB2
		stroke(p, Color3.new(1, 1, 1), 0.94, px(2))
		new("UIPadding", { PaddingLeft = UDim.new(0, px(6)), PaddingRight = UDim.new(0, px(18)) }, p)
		new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0, px(10)), VerticalAlignment = Enum.VerticalAlignment.Center,
			SortOrder = Enum.SortOrder.LayoutOrder }, p)
		local ic = new("Frame", { BorderSizePixel = 0, BackgroundColor3 = K.PILLIC, Size = UDim2.fromOffset(px(36), px(36)), LayoutOrder = 1, ZIndex = 6 }, p)
		corner(ic, px(18))
		Look.cell(ic, cell, { Position = UDim2.fromOffset(px(5), px(5)), Size = UDim2.fromOffset(px(26), px(26)), ZIndex = 7 })
		local n = label(p, "0", px(22), K.WHITE, M.BLACK)
		n.AutomaticSize = Enum.AutomaticSize.X; n.Size = UDim2.fromOffset(0, px(46)); n.LayoutOrder = 2; n.ZIndex = 6; n.TextTruncate = Enum.TextTruncate.None
		local pb: TextButton? = nil
		if plus then
			local b = new("TextButton", { AutoButtonColor = false, Text = "", BorderSizePixel = 0, Size = UDim2.fromOffset(px(30), px(30)), LayoutOrder = 3, ZIndex = 6 }, p)
			corner(b, px(8))
			fill(b, "purple")
			-- (the "+" on its own label: a button's gradient tints its own text)
			local pl = label(b, "+", px(22), K.WHITE, M.BLACK, Enum.TextXAlignment.Center)
			pl.Size = UDim2.fromScale(1, 1); pl.ZIndex = 8
			b.MouseButton1Click:Connect(function() ShopUI.tab("packs") end)
			pb = b
		end
		return n, p, pb
	end
	local coinsL, coinsP, coinsPlus = pill(1, "coin", true)
	local tixL, tixP = pill(2, "ticket", false)
	local function paintWallet()
		coinsL.Text = commas(Purse.of("brass"))
		tixL.Text = tostring(Purse.of("tix"))
		coinsP.BackgroundTransparency = see() * 0.7
		tixP.BackgroundTransparency = see() * 0.7
	end
	me:GetAttributeChangedSignal("Brass"):Connect(paintWallet)
	me:GetAttributeChangedSignal("CrateTickets"):Connect(paintWallet)

	-- ---------------------------------------------------------------- what ShopUI and ShopBundles call
	local ALIAS = { featured = "home", bundles = "sets", deals = "daily", coins = "packs", weapons = "home" }
	function X.v3alias(t: string): string return ALIAS[t] or t end
	-- ShopBundles' priceBtn (HOUSE HUNT's cards): the mock's buy look, gold for coins and purple for Robux; short of it:
	-- a dark slab, the price still readable. its old lip is hidden (a child: it drew over the face)
	function X.v3paint(b: TextButton, w: TextLabel, icon: string?, ok: boolean)
		local lip = b:FindFirstChild("Lip")
		if lip and lip:IsA("GuiObject") then lip.Visible = false end
		local cr = b:FindFirstChildOfClass("UICorner")
		if cr then cr.CornerRadius = UDim.new(0, px(14)) end
		if ok then
			fill(b, if icon == "brass" then "gold" else "purple")
			w.TextColor3 = if icon == "brass" then K.GOLDINK else K.WHITE
		else
			dark(b, see() * 0.5)
			w.TextColor3 = K.SOFT
		end
		w.TextTransparency = 0
		w.FontFace = M.BLACK
	end
	-- ShopBundles' CRATES headings ("CRATES AND BAGS", "SPRAY SETS"): the mock's heading. returns the y under it
	function X.v3head(parent: Instance, text: string, y: number, _w: number): number
		local u = string.upper(text)
		if u == "CRATES AND BAGS" then return heading(parent, "CRATES", "one random thing each", y, "shop") end
		if u == "SPRAY SETS" then return heading(parent, "SPRAY SETS", "a wrap from each set", y) end
		return heading(parent, u, "", y)
	end
	function X.v3fill(t: string): boolean
		paintTabs(t)
		paintWallet()
		if t == "home" then fillHome(); return true end
		if t == "sets" then fillSets(); return true end
		if t == "daily" then fillDaily(); return true end
		if t == "hunt" then fillHunt(); return true end
		if t == "packs" then fillPacks(); return true end
		if t == "xmas" then fillXmas(); return true end
		return false
	end
	function X.v3layout(topL: number, topY: number, side: number)
		drawArt()
		local k = S.compact
		local W, H = S.W, S.H
		UI.title.Visible = false; UI.rule.Visible = false; UI.sub.Visible = false; UI.tabRow.Visible = false; UI.wallet.Visible = false
		if UI.purse then UI.purse.Visible = false end
		-- the mock: the content column 1260 px wide (840 units at 16:9), centred; the tabs 96 px down, 60 tall; the
		-- pages from 214 px down. a phone: the row keeps clear of Roblox's own top-left buttons
		local cw = if k then W - topL - side else math.min(W - 2 * side, px(1260))
		local cx = if k then topL else (W - cw) / 2
		local pillH = if k then 40 else px(60)
		local rowY = if k then topY + 20 else px(96)
		local closeW = if k then 46 else px(76)
		local gap = if k then 5 else px(14)
		local n = #TABS3
		-- (a phone: the coins sit in the tab row by the close button; tickets and the "+" off there)
		local walletW = if k then 106 else 0
		local tw = (cw - closeW - walletW - gap * (n + (if k then 1 else 0))) / n
		row.Position = UDim2.fromOffset(cx, rowY); row.Size = UDim2.fromOffset(cw, pillH)
		-- (every tab's word one size, the mock's 24 px where it fits; a phone says HUNT for HOUSE HUNT)
		local ws = math.floor(math.min(if k then 16 else px(24) * 1.15, (tw - 8) / ((if k then 7 else 10) * 0.52))) -- (Fredoka draws small too)
		for _, d in TABS3 do
			local tb = tabs[d.id]
			tb.b.Position = UDim2.fromOffset((tb.order - 1) * (tw + gap), 0); tb.b.Size = UDim2.fromOffset(tw, pillH)
			local ah = if k then 34 else px(84)
			tb.art.Size = UDim2.fromOffset(math.min(tw * 0.9, if k then 60 else px(160)), ah); tb.art.Position = UDim2.new(0.5, 0, 1, -(if k then 16 else px(22)))
			tb.word.Position = UDim2.new(0, 0, 1, -(if k then 3 else px(6))); tb.word.Size = UDim2.new(1, 0, 0, ws * 1.3)
			tb.word.TextSize = ws
			tb.word.Text = if k and d.id == "hunt" then "HUNT" elseif k and d.id == "xmas" then "XMAS" else d.word
		end
		local cf = UI.close.face
		cf.Parent = row
		cf.AnchorPoint = Vector2.new(1, 0); cf.Position = UDim2.new(1, 0, 0, 0); cf.Size = UDim2.fromOffset(closeW, pillH)
		cf.Text = ""
		if not cf:FindFirstChild("V3Close") then
			local x = Look.cell(cf, "close", { Name = "V3Close", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
				Size = UDim2.fromOffset(px(16), px(16)), ZIndex = cf.ZIndex + 2 })
			x.Name = "V3Close"
		end
		local cp = cf:FindFirstChildOfClass("UIPadding"); if cp then cp.PaddingLeft = UDim.new(0, 0) end
		UI.closeKey.Visible = false
		wallet.Visible = true
		tixP.Visible = not k
		if coinsPlus then coinsPlus.Visible = not k end
		wallet.Position = if k then UDim2.fromOffset(cx + cw - closeW - gap, rowY + (pillH - px(46)) / 2) else UDim2.fromOffset(W - px(64), px(26))
		-- (the dark sheet over the hub behind the shop: lighter, so the see-through panels show the hub. was 0.2; a tween,
		-- so it takes over open()'s own fade)
		if UI.catcher and S.open then T.tween(UI.catcher, 0.3, { BackgroundTransparency = if see() > 0 then 0.36 else 0.2 }) end
		-- the pages: from the mock's 214 px (less the room kept above the first row)
		local by = if k then rowY + pillH + 10 - TOP * 0.5 else px(214) - TOP
		CLIP = math.max(0, rowY + pillH - by)
		local bottom = if k then 8 else 0 -- (the mock's pages run to the screen's foot)
		local bx, bwid = if k then side else cx, if k then W - 2 * side else cw
		UI.body.Position = UDim2.fromOffset(bx, by)
		UI.body.Size = UDim2.fromOffset(bwid, H - by - bottom)
		-- (ShopUI's own pages, CRATES and MORE, padded TOP down: the body reaches up under the tabs for the heroes. a
		-- padding, not a move: ShopUI slides its pages back to 0 when a tab opens)
		for id, pg in UI.pages do
			if not pages[id] and pg:IsA("GuiObject") then
				local pd = pg:FindFirstChild("V3Top") :: UIPadding?
				if not pd then pd = new("UIPadding", { Name = "V3Top" }, pg) end
				(pd :: UIPadding).PaddingTop = UDim.new(0, TOP)
			end
		end
		S.bw, S.bh = bwid, H - by - bottom
		UI.insp.Position = UDim2.new(0.5, 0, 0, by + TOP)
		UI.insp.Size = UDim2.fromOffset(math.min(bwid, 1100), math.min(S.bh - TOP, 600))
		-- (MORE: ShopUI sized its cards and filters for its own, wider page: re-fit them to this one)
		if UI.invScroll then
			local icols = math.max(3, math.floor((bwid + 10) / (if k then 150 else 160)))
			local iw = math.floor((bwid - 16 - (icols - 1) * 10) / icols)
			S.invCell = UDim2.fromOffset(iw, math.floor(iw * 1.12))
			for _, g in UI.invScroll:GetDescendants() do if g:IsA("UIGridLayout") then g.CellSize = S.invCell end end
		end
		if not k and UI.invBtns then
			local nb = 0
			for _ in UI.invBtns do nb += 1 end
			local fw = math.floor((bwid - 110 - (nb - 1) * 8) / math.max(nb, 1))
			for _, m in UI.invMins or {} do m.MinSize = Vector2.new(math.min(fw, 120), 0) end
			for _, b in UI.invBtns do b.face.Size = UDim2.fromOffset(fw, 40); b.face.TextSize = if fw < 100 then 11 else 13 end
		end
		paintTabs(S.tab)
		paintWallet()
	end
	X.v3pages = pages
end

return M
