--!strict
-- THE SHOP, V3 (3 Dec 2026). The owner: "notice how they structure their shop" (side-session-notes/owner-refs-03dec
-- 09-11); the mock main passed: side-session-notes/local_f6d4e505.../shop-v3-mock. The structure is the reference's,
-- everything else ours: the owner's V3 kit (charcoal #1A1B24, purple #6332C8 to #B58AFF, Fredoka One on the tabs,
-- Montserrat Heavy Italic for names and numbers), our tab names, our own 3D previews, our prices and rules.
--   M.theme()        the shop's Theme in V3's colours (ShopUI reads it once: every old panel follows: the inspect page,
--                    the confirm and odds panels, CRATES' cards, INVENTORY)
--   M.build(C, X)    the tab row, the wallet and the new pages, on ShopUI's helpers (C, as ShopBundles gets them); adds
--                    X.v3alias(tab), X.v3fill(tab) and X.v3layout(topL, topY, side), which ShopUI's tab() and layout() call
-- The tabs: HOME (was FEATURED), BUNDLES (banners), DAILY (today's six with the countdown, YOUR DEALS, FINISHERS),
-- CRATES (ShopBundles' containers page), HOUSE HUNT (its own tab: main's call), COINS (the packs and VIP), MORE
-- (INVENTORY). The old tab names still open the right page (ShopOpen prompts, ShopTest "open:<tab>").
-- The switch: M.ON; in Studio ReplicatedStorage's attribute ShopV3Off = true (set before the shop is first built)
-- brings the old shop back.
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local M = {}
M.ON = true

local rgb = Color3.fromRGB
-- the owner's V3 kit
local K = {
	CHAR = rgb(26, 27, 36), CARD = rgb(36, 37, 46), CARD2 = rgb(46, 47, 60), HI = rgb(54, 55, 70),
	P1 = rgb(181, 138, 255), P2 = rgb(99, 50, 200), PMID = rgb(126, 84, 228), PLIP = rgb(61, 31, 134),
	WHITE = rgb(244, 244, 250), MUTED = rgb(169, 166, 196), SOFT = rgb(214, 212, 230), DIM = rgb(118, 116, 138),
	GOLD1 = rgb(253, 231, 154), GOLD2 = rgb(235, 185, 76), GOLDINK = rgb(58, 42, 8), GOLDLIP = rgb(169, 124, 30),
	LIGHT1 = rgb(255, 255, 255), LIGHT2 = rgb(220, 216, 232), INK = rgb(26, 27, 36), INK2 = rgb(93, 90, 114),
	OUTLINE = rgb(20, 20, 28),
}
M.K = K
M.ROUND = Font.fromEnum(Enum.Font.FredokaOne)
M.DISPLAY = Font.new("rbxasset://fonts/families/Montserrat.json", Enum.FontWeight.Heavy, Enum.FontStyle.Italic)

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
		BG = K.CHAR, BG_A = 0.03, CARD = K.CARD, CARD_HI = K.HI, TRACK = rgb(64, 65, 82),
		EDGE = rgb(255, 255, 255), EDGE_A = 0.9, TEXT = K.WHITE, MUTED = K.MUTED, SOFT = K.SOFT, DIM = K.DIM,
		ACCENT = K.PMID, INK = K.WHITE, DANGER = rgb(235, 90, 96), RADIUS = 10, MARK = K.P1,
		FONT_TITLE = M.DISPLAY, FONT_SHOUT = M.DISPLAY,
	}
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
	local function corner(o: Instance, r: number) new("UICorner", { CornerRadius = UDim.new(0, r) }, o) end
	local function grad(o: Instance, a: Color3, b: Color3, rot: number?): UIGradient
		return new("UIGradient", { Color = ColorSequence.new(a, b), Rotation = rot or 90 }, o)
	end
	local function stroke(o: Instance, col: Color3, a: number, th: number?): UIStroke
		return new("UIStroke", { Color = col, Transparency = a, Thickness = th or 1.5, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, o)
	end
	-- the owner's style rule (3 Dec, ui-mocks' KitStyle.luau): coloured boxes glossy, darker at the bottom; panels and
	-- cards see-through with a soft gradient and a faint lavender rim. this file's own gradients while KitStyle isn't in
	-- the place
	local KS: any = nil
	do
		local m = script.Parent:FindFirstChild("KitStyle")
		if m and m:IsA("ModuleScript") then
			local ok, r = pcall(require, m)
			if ok and type(r) == "table" then KS = r end
		end
	end
	local function dark(o: GuiObject, alpha: number?)
		if KS then KS.panel(o, { alpha = alpha }) else grad(o, K.CARD2, K.CHAR); stroke(o, Color3.new(1, 1, 1), 0.92, 1.5) end
	end
	local function fill(o: GuiObject, color: string)
		if KS then KS.box(o, color); return end
		if color == "purple" then grad(o, K.P1, K.P2) elseif color == "gold" then grad(o, K.GOLD1, K.GOLD2) else grad(o, K.LIGHT1, K.LIGHT2) end
	end
	local function label(parent: Instance, text: string, size: number, col: Color3, font: Font, align: Enum.TextXAlignment?): TextLabel
		return new("TextLabel", { BackgroundTransparency = 1, Text = text, TextSize = size, TextColor3 = col, FontFace = font, RichText = true,
			TextXAlignment = align or Enum.TextXAlignment.Left, TextYAlignment = Enum.TextYAlignment.Center, TextTruncate = Enum.TextTruncate.AtEnd }, parent)
	end
	local function scroller(page: Instance): ScrollingFrame
		for _, c in page:GetChildren() do if c:IsA("GuiObject") then c:Destroy() end end
		return new("ScrollingFrame", { Name = "V3Scroll", BackgroundTransparency = 1, BorderSizePixel = 0, Size = UDim2.fromScale(1, 1), CanvasSize = UDim2.new(),
			ScrollBarThickness = 4, ScrollBarImageColor3 = K.MUTED, ScrollingDirection = Enum.ScrollingDirection.Y, ClipsDescendants = true }, page)
	end
	-- a price you press: the kit's purple (Robux), gold (coins) or dark slab, with its lip. anchored by `anchor` at `pos`
	local function priceButton(parent: Instance, kind: string, words: string, w: number, h: number, pos: UDim2, anchor: Vector2?, z: number?): TextButton
		local zz = z or 6
		local holder = new("Frame", { Name = "Price", BackgroundTransparency = 1, Size = UDim2.fromOffset(w, h), Position = pos, AnchorPoint = anchor or Vector2.new(1, 1), ZIndex = zz }, parent)
		local lip = new("Frame", { Name = "Lip", BorderSizePixel = 0, Position = UDim2.fromOffset(0, 3), Size = UDim2.fromScale(1, 1), ZIndex = zz,
			BackgroundColor3 = if kind == "robux" then K.PLIP elseif kind == "coins" then K.GOLDLIP else rgb(10, 10, 14) }, holder)
		corner(lip, 12)
		local b = new("TextButton", { Name = "Face", AutoButtonColor = false, Text = "", BorderSizePixel = 0, BackgroundColor3 = Color3.new(1, 1, 1),
			Size = UDim2.fromScale(1, 1), ZIndex = zz + 1 }, holder)
		corner(b, 12)
		if kind == "robux" then fill(b, "purple") elseif kind == "coins" then fill(b, "gold") else dark(b, 0.06) end
		local row = new("Frame", { BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = zz + 2 }, b)
		new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center,
			VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, 6), SortOrder = Enum.SortOrder.LayoutOrder }, row)
		local col = if kind == "coins" then K.GOLDINK else K.WHITE
		local ts = math.floor(h * 0.46)
		if kind == "robux" and string.sub(words, 1, 1) ~= "C" and words ~= "OWNED" and words ~= "YOURS" then
			local r = label(row, ROBUX, ts, col, T.FONT_BOLD, Enum.TextXAlignment.Center)
			r.Size = UDim2.fromOffset(ts + 2, h); r.LayoutOrder = 1; r.ZIndex = zz + 3
		elseif kind == "coins" then
			local ic = Look.cell(row, "coin", { Size = UDim2.fromOffset(ts + 4, ts + 4), LayoutOrder = 1, ZIndex = zz + 3 })
			ic.ZIndex = zz + 3
		end
		local l = label(row, words, ts, col, M.DISPLAY, Enum.TextXAlignment.Center)
		l.AutomaticSize = Enum.AutomaticSize.X; l.Size = UDim2.fromOffset(0, h); l.LayoutOrder = 2; l.ZIndex = zz + 3; l.TextTruncate = Enum.TextTruncate.None
		b.MouseEnter:Connect(function() holder.Position = pos - UDim2.fromOffset(0, 1) end)
		b.MouseLeave:Connect(function() holder.Position = pos end)
		return b
	end
	local function chip(parent: Instance, words: string, light: boolean, pos: UDim2, anchor: Vector2?, z: number?): Frame
		local zz = z or 6
		local f = new("Frame", { Name = "Chip", BorderSizePixel = 0, BackgroundColor3 = if light then K.WHITE else K.CHAR, Position = pos, AnchorPoint = anchor or Vector2.new(0, 0),
			Size = UDim2.fromOffset(0, 28), AutomaticSize = Enum.AutomaticSize.X, ZIndex = zz }, parent)
		corner(f, 9)
		new("UIPadding", { PaddingLeft = UDim.new(0, 12), PaddingRight = UDim.new(0, 12) }, f)
		local l = label(f, words, 15, if light then rgb(74, 42, 154) else K.WHITE, M.DISPLAY, Enum.TextXAlignment.Center)
		l.AutomaticSize = Enum.AutomaticSize.X; l.Size = UDim2.fromOffset(0, 28); l.ZIndex = zz + 1; l.TextTruncate = Enum.TextTruncate.None
		return f
	end
	local function strip(parent: Instance, title: string, y: number, w: number, h: number, x: number?): (Frame, TextLabel)
		local f = new("Frame", { Name = "Strip", BackgroundColor3 = K.CHAR, BorderSizePixel = 0, Position = UDim2.fromOffset(x or 0, y), Size = UDim2.fromOffset(w, h) }, parent)
		corner(f, 14)
		dark(f)
		local t = label(f, title, math.floor(h * 0.42), K.WHITE, M.DISPLAY)
		t.Position = UDim2.fromOffset(18, 0); t.Size = UDim2.new(0.5, 0, 1, 0)
		local r = label(f, "", math.floor(h * 0.3), K.MUTED, T.FONT_BOLD, Enum.TextXAlignment.Right)
		r.Position = UDim2.new(0.4, 0, 0, 0); r.Size = UDim2.new(0.6, -18, 1, 0)
		return f, r
	end
	local function heading(parent: Instance, title: string, sub: string, y: number): number
		local l = label(parent, title .. '  <font size="14" color="#A9A6C4" face="BuilderSans">' .. sub .. "</font>", 24, K.WHITE, M.DISPLAY)
		l.Position = UDim2.fromOffset(2, y); l.Size = UDim2.new(1, -4, 0, 32)
		return y + 42
	end
	local function rarityBar(parent: Instance, r: string?, pos: UDim2, size: UDim2, z: number?)
		local f = new("Frame", { Name = "Rarity", BorderSizePixel = 0, BackgroundColor3 = rarityColor(r or "common"), Position = pos, Size = size, ZIndex = z or 4 }, parent)
		corner(f, 2)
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
	-- a countdown that ticks while the shop is up
	local clocks: { TextLabel } = {}
	local function clockText(sec: number): string
		local h, m, s = math.floor(sec / 3600), math.floor(sec % 3600 / 60), math.floor(sec % 60)
		return string.format('<font color="#A9A6C4" size="15" face="BuilderSans">new items in</font>  %dh %02dm %02ds', h, m, s)
	end
	local tick0 = 0
	RunService.Heartbeat:Connect(function()
		if not S.open or os.clock() - tick0 < 1 then return end
		tick0 = os.clock()
		local keep = {}
		for _, l in clocks do
			if l.Parent then l.Text = clockText(Shop.secondsLeft()); table.insert(keep, l) end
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
	local function priceFor(parent: Instance, o: any, w: number, h: number, pos: UDim2, anchor: Vector2?, z: number?): TextButton
		local kind, n = costOf(o)
		local b
		if kind == "owned" then b = priceButton(parent, "dark", "OWNED", w, h, pos, anchor, z)
		elseif kind == "claim" then b = priceButton(parent, "robux", "CLAIM", w, h, pos, anchor, z)
		elseif kind == "robux" then b = priceButton(parent, "robux", commas(n :: number), w, h, pos, anchor, z)
		elseif kind == "coins" then b = priceButton(parent, "coins", commas(n :: number), w, h, pos, anchor, z)
		else b = priceButton(parent, "dark", "SOON", w, h, pos, anchor, z) end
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
	local function washOf(o: any): Color3
		local c = if typeof(o.colour) == "Color3" then o.colour elseif typeof(o.accent) == "Color3" then o.accent else rarityColor(o.rarity or "rare")
		-- (quiet: the colour's own hue, never bright; a white or grey set gets the kit's purple, low)
		local hh, ss, vv = (c :: Color3):ToHSV()
		if ss < 0.22 then hh, ss = 0.72, 0.42 end
		return Color3.fromHSV(hh, math.min(ss, 0.5), math.min(vv, 0.36))
	end

	-- ---------------------------------------------------------------- a bundle banner: a colour wash on charcoal, the hero
	-- breaking out of the top, the pieces as tiles, the name, the price. `tiles` = how many pieces show (0..4)
	local function banner(parent: Instance, o: any, x: number, y: number, w: number, h: number, nTiles: number, tag: string?): TextButton
		local f = new("TextButton", { Name = "B_" .. o.id, AutoButtonColor = false, Text = "", BorderSizePixel = 0, BackgroundColor3 = Color3.new(1, 1, 1),
			Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(w, h), ClipsDescendants = false, ZIndex = 1 }, parent)
		corner(f, 20)
		grad(f, rgb(22, 21, 32), washOf(o), 0)
		stroke(f, Color3.new(1, 1, 1), 0.9, 1.5)
		-- the hero, bigger than its half of the banner and lifted over its top edge
		local hero = new("Frame", { Name = "Hero", BackgroundTransparency = 1, Position = UDim2.fromOffset(-w * 0.02, -h * 0.16), Size = UDim2.fromOffset(w * 0.6, h * 1.02), ZIndex = 3 }, f)
		lazy(hero, function() V.put(hero, o, nil, "none", 0.86) end)
		-- the pieces
		local items = o.items or {}
		local n = math.min(nTiles, #items)
		if n > 0 then
			-- (four pieces on a tall banner: two by two, bigger; else one row)
			local two = n == 4 and h >= 240
			local ts = if two then math.floor(math.min((h - 96) / 2, (w * 0.4 - 8) / 2)) else math.floor(math.min(h * 0.42, (w * 0.42 - (n - 1) * 8) / n))
			for i = 1, n do
				local it = items[i]
				local px = if two then w - 20 - (1 - (i - 1) % 2) * (ts + 8) else w - 20 - (n - i) * (ts + 8)
				local py = if two then 18 + math.floor((i - 1) / 2) * (ts + 8) else 18
				local tl = new("Frame", { Name = "Tile" .. i, BorderSizePixel = 0, BackgroundColor3 = Color3.new(1, 1, 1), ZIndex = 4,
					AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromOffset(px, py), Size = UDim2.fromOffset(ts, ts) }, f)
				corner(tl, 10)
				dark(tl, 0.18)
				local _, r = Shop.itemInfo(it.kind, it.id)
				rarityBar(tl, r, UDim2.new(0, 0, 1, -4), UDim2.new(1, 0, 0, 4), 6)
				local view = new("Frame", { BackgroundTransparency = 1, Position = UDim2.fromOffset(4, 4), Size = UDim2.new(1, -8, 1, -12), ZIndex = 5 }, tl)
				lazy(view, function() if it.kind == "hat" then V.chip(view, it) else V.put(view, nil, it, "none", 1.0) end end)
			end
		end
		local big = math.floor(math.clamp(h * 0.24, 26, 68))
		local name = label(f, string.upper(o.name), big, K.WHITE, M.DISPLAY)
		name.TextScaled = true; name.TextTruncate = Enum.TextTruncate.None -- (a long name shrinks to fit, never "...")
		new("UITextSizeConstraint", { MaxTextSize = big, MinTextSize = 14 }, name)
		name.ZIndex = 6;name.Position = UDim2.new(0, 22, 1, -(big + 40)); name.Size = UDim2.new(0.62, 0, 0, big + 4)
		local sub = label(f, lineOf(o), math.clamp(math.floor(h * 0.05), 11, 15), K.SOFT, T.FONT_BOLD)
		sub.ZIndex = 6; sub.Position = UDim2.new(0, 24, 1, -34); sub.Size = UDim2.new(0.62, 0, 0, 18)
		local small = w < 520
		priceFor(f, o, if small then 110 else 130, if small then 40 else 46, if small and n > 0 then UDim2.new(1, -16, 1, -14) else UDim2.new(1, -20, 1, -18), nil, 7)
		if tag then chip(f, tag, true, UDim2.fromOffset(20, 16), nil, 7) end
		f.MouseButton1Click:Connect(function() ShopUI.inspect(o.id) end)
		return f
	end

	-- ---------------------------------------------------------------- the pages
	local pages = {}
	for _, id in { "home", "sets", "daily", "hunt", "packs" } do
		if not UI.pages[id] then
			UI.pages[id] = new("Frame", { Name = id, BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), Visible = false }, UI.body)
		end
		pages[id] = UI.pages[id]
	end
	local function bw(): number return S.bw or 1100 end
	local function bh(): number return S.bh or 560 end

	-- one of today's six: the kit's light card, the thing popping over its top edge, its price chip half over the bottom
	local function dailyCard(parent: Instance, so: any, x: number, y: number, w: number, h: number)
		local c = new("TextButton", { Name = "D_" .. so.id, AutoButtonColor = false, Text = "", BorderSizePixel = 0, BackgroundColor3 = Color3.new(1, 1, 1),
			Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(w, h), ClipsDescendants = false }, parent)
		corner(c, 16)
		fill(c, "light")
		local art = new("Frame", { Name = "Art", BackgroundTransparency = 1, Position = UDim2.fromOffset(6, -h * 0.1), Size = UDim2.new(1, -12, 0, h * 0.6), ZIndex = 3 }, c)
		lazy(art, function() V.put(art, so, nil, "none", 0.95) end)
		local name = label(c, so.name, math.clamp(math.floor(w * 0.085), 13, 18), K.INK, T.FONT_HEAVY)
		name.ZIndex = 4; name.Position = UDim2.new(0, 12, 0, h * 0.55); name.Size = UDim2.new(1, -24, 0, 22)
		local kind = Shop.KIND_NAMES[so.kind] or so.kind
		local sub = label(c, string.upper(tostring(so.rarity) .. "  ·  " .. kind), 11, K.INK2, T.FONT_BOLD)
		sub.ZIndex = 4; sub.Position = UDim2.new(0, 12, 0, h * 0.55 + 22); sub.Size = UDim2.new(1, -24, 0, 14)
		rarityBar(c, so.rarity, UDim2.new(0, 12, 0, h * 0.55 + 40), UDim2.new(1, -24, 0, 4), 4)
		local kd, n = costOf(so)
		local bwid = math.min(w - 24, 130)
		local b = if kd == "owned" then priceButton(c, "dark", "OWNED", bwid, 38, UDim2.new(0.5, 0, 1, 14), Vector2.new(0.5, 1), 6)
			elseif kd == "robux" then priceButton(c, "robux", commas(n :: number), bwid, 38, UDim2.new(0.5, 0, 1, 14), Vector2.new(0.5, 1), 6)
			elseif kd == "coins" then priceButton(c, "coins", commas(n :: number), bwid, 38, UDim2.new(0.5, 0, 1, 14), Vector2.new(0.5, 1), 6)
			else priceButton(c, "robux", "CLAIM", bwid, 38, UDim2.new(0.5, 0, 1, 14), Vector2.new(0.5, 1), 6)
		b.MouseButton1Click:Connect(function() ShopUI.inspect(so.id) end)
		c.MouseButton1Click:Connect(function() ShopUI.inspect(so.id) end)
	end
	local function crateRow(parent: Instance, o: any, x: number, y: number, w: number, h: number)
		local r = new("TextButton", { Name = "C_" .. o.id, AutoButtonColor = false, Text = "", BorderSizePixel = 0, BackgroundColor3 = Color3.new(1, 1, 1),
			Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(w, h) }, parent)
		corner(r, 14)
		dark(r)
		local view = new("Frame", { BackgroundTransparency = 1, Position = UDim2.fromOffset(8, 6), Size = UDim2.fromOffset(h * 1.15, h - 12), ZIndex = 2 }, r)
		lazy(view, function() V.show(view, V.container(o.id), "none", 1.0) end)
		local isSpray = o.spray == true
		local name = label(r, if isSpray then "Spray Can" else o.name, 18, K.WHITE, T.FONT_HEAVY)
		name.Position = UDim2.fromOffset(h * 1.15 + 18, h * 0.2); name.Size = UDim2.new(1, -(h * 1.15 + 30), 0, 22) -- (the price sits under the words)
		local what = ({ crate = "one weapon skin", bag = "one hat or card look" } :: any)[o.id] or "one wrap  ·  six sets"
		local sub = label(r, what, 13, K.MUTED, T.FONT_BOLD)
		sub.Position = UDim2.fromOffset(h * 1.15 + 18, h * 0.2 + 24); sub.Size = UDim2.new(1, -(h * 1.15 + 30), 0, 16)
		local function go() if isSpray then ShopUI.tab("containers") else ShopUI.ask(o.id) end end
		local kind = if Shop.free() then "robux" else "robux"
		priceButton(r, kind, if Shop.free() then "CLAIM" else commas(o.robux or 0), 96, 38, UDim2.new(1, -14, 1, -14), nil, 4).MouseButton1Click:Connect(go)
		r.MouseButton1Click:Connect(go)
	end

	-- HOME: the day's featured set or bundle, today's six, your deals, the crates
	local function fillHome()
		local sc = scroller(pages.home)
		local W, k = bw() - 8, S.compact
		local gap = if k then 10 else 14
		local rot = Shop.rotation()
		local feat = Shop.offer(rot.hero)
		local leftW = if k then W else math.floor(W * 0.64)
		local fh = if k then math.min(230, bh() - 20) else math.min(400, bh() - 190)
		local y = if k then 14 else 26
		if feat then banner(sc, feat, 0, y, leftW, fh, 4, "FEATURED") end
		-- today, beside it (under it on a phone)
		local rx, ry, rw = if k then 0 else leftW + gap, if k then y + fh + gap else y, if k then W else W - leftW - gap
		local _, right = strip(sc, "TODAY", ry, rw, 50, rx)
		right.Text = clockText(Shop.secondsLeft()); table.insert(clocks, right)
		local cols = if k then 6 else 3
		local tw = (rw - (cols - 1) * 10) / cols
		local th = if k then tw * 1.0 else math.min(tw * 0.9, (fh - 50 - 10 - 56 - 10 - 10) / 2)
		for i, id in rot.daily do
			local so = Shop.offer(id)
			if not so then continue end
			local cx, cy = ((i - 1) % cols) * (tw + 10), ry + 60 + math.floor((i - 1) / cols) * (th + 10)
			local t = new("TextButton", { Name = "T_" .. id, AutoButtonColor = false, Text = "", BorderSizePixel = 0, BackgroundColor3 = Color3.new(1, 1, 1),
				Position = UDim2.fromOffset(rx + cx, cy), Size = UDim2.fromOffset(tw, th) }, sc)
			corner(t, 12)
			dark(t, 0.18)
			rarityBar(t, so.rarity, UDim2.new(0, 0, 1, -4), UDim2.new(1, 0, 0, 4), 3)
			local view = new("Frame", { BackgroundTransparency = 1, Position = UDim2.fromOffset(4, 4), Size = UDim2.new(1, -8, 1, -12), ZIndex = 2 }, t)
			lazy(view, function() V.put(view, so, nil, "none", 1.0) end)
			if Till.owns(so.kind, so.item, so.weapon) then chip(t, "OWNED", false, UDim2.new(0, 6, 0, 6), nil, 4) end
			t.MouseButton1Click:Connect(function() ShopUI.inspect(id) end)
		end
		local rows = math.ceil(#rot.daily / cols)
		local dy = ry + 60 + rows * (th + 10)
		local deals, dr = strip(sc, "YOUR DEALS", dy, rw, 50, rx)
		dr.Text = '<font face="BuilderSans">three a day, on DAILY</font>'
		local db = new("TextButton", { BackgroundTransparency = 1, Text = "", Size = UDim2.fromScale(1, 1), ZIndex = 3 }, deals)
		db.MouseButton1Click:Connect(function() ShopUI.tab("daily") end)
		-- the crates
		y = math.max(y + fh, dy + 50) + (if k then 16 else 30)
		y = heading(sc, "CRATES", "coins and tickets too", y)
		local boxes = {}
		for _, o in Shop.containers do if not o.legacy and (not o.spray or #boxes < 3) then table.insert(boxes, o) end end
		local per = if k then 1 else 3
		local cw = (W - (per - 1) * gap) / per
		local ch = if k then 96 else 120
		for i, o in boxes do
			if i > 3 then break end
			local col = (i - 1) % per
			if i > 1 and col == 0 then y += ch + gap end
			crateRow(sc, o, col * (cw + gap), y, cw, ch)
		end
		y += ch + 20
		sc.CanvasSize = UDim2.fromOffset(0, y)
	end

	-- BUNDLES: every bundle and skin set as a banner: the featured one full width, then two a row, then three
	local function fillSets()
		local sc = scroller(pages.sets)
		local W, k = bw() - 8, S.compact
		local gap = if k then 10 else 16
		local list = {}
		local rot = Shop.rotation()
		local feat = Shop.offer(rot.hero)
		if feat then table.insert(list, feat) end
		for _, b in Shop.shown(true) do if not feat or b.id ~= feat.id then table.insert(list, b) end end
		local y = if k then 30 else 50
		local i = 1
		local band = 0
		while i <= #list do
			local per = if i == 1 then 1 elseif k then (if band % 2 == 0 then 1 else 2) else (if band % 2 == 0 then 2 else 3)
			per = math.min(per, #list - i + 1)
			local h = if per == 1 then (if k then 190 else 290) elseif per == 2 then (if k then 170 else 250) else 220
			local w = (W - (per - 1) * gap) / per
			for j = 0, per - 1 do
				local o = list[i + j]
				banner(sc, o, j * (w + gap), y, w, h, if per == 1 then 4 elseif per == 2 then (if k then 2 else 4) else 2, if i + j == 1 then "FEATURED" else nil)
			end
			y += h + (if k then 30 else 48)
			i += per
			if i > 2 then band += 1 end
		end
		sc.CanvasSize = UDim2.fromOffset(0, y)
	end

	-- DAILY: today's six with the countdown, your deals, the finishers
	local dealGen = 0
	local function dealsRemote(): RemoteFunction?
		local f = ReplicatedStorage:FindFirstChild("JankfireRemotes")
		local r = f and f:FindFirstChild("Deals")
		return if r and r:IsA("RemoteFunction") then r else nil
	end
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
		local W, k = bw() - 8, S.compact
		local gap = if k then 10 else 14
		local y = 4
		local _, right = strip(sc, "TODAY", y, W, if k then 46 else 58)
		right.Text = clockText(Shop.secondsLeft()); table.insert(clocks, right)
		y += (if k then 46 else 58) + (if k then 34 else 50)
		local rot = Shop.rotation()
		local per = if k then 3 else 6
		local cw = (W - (per - 1) * gap) / per
		local ch = if k then 170 else 236
		for i, id in rot.daily do
			local so = Shop.offer(id)
			if not so then continue end
			local col = (i - 1) % per
			if i > 1 and col == 0 then y += ch + 40 end
			dailyCard(sc, so, col * (cw + gap), y, cw, ch)
		end
		y += ch + (if k then 34 else 44)
		-- your deals (the Deals remote; the buy is ShopUI.askDeal's)
		y = heading(sc, "YOUR DEALS", "three a day, one each", y)
		local dealsY = y
		local dh = if k then 110 else 130
		y += dh + (if k then 24 else 34)
		dealGen += 1
		local gen = dealGen
		local note = label(sc, "loading your deals", 15, K.MUTED, T.FONT_BOLD, Enum.TextXAlignment.Center)
		note.Position = UDim2.fromOffset(0, dealsY); note.Size = UDim2.new(1, 0, 0, dh)
		task.spawn(function()
			local r = dealsRemote()
			local ok, res = false, nil
			if r then ok, res = pcall(function() return (r :: RemoteFunction):InvokeServer("get") end) end
			if gen ~= dealGen or not sc.Parent then return end
			local list = if ok and type(res) == "table" and res.ok and type(res.deals) == "table" then res.deals else nil
			if not list then note.Text = "can't load your deals right now"; return end
			if #list == 0 then note.Text = "you have every skin that's on sale"; return end
			note.Visible = false
			local dw = (W - 2 * gap) / 3
			for i, d in list do
				if i > 3 then break end
				local c = new("TextButton", { Name = "Deal" .. i, AutoButtonColor = false, Text = "", BorderSizePixel = 0, BackgroundColor3 = Color3.new(1, 1, 1),
					Position = UDim2.fromOffset((i - 1) * (dw + gap), dealsY), Size = UDim2.fromOffset(dw, dh) }, sc)
				corner(c, 16)
				dark(c)
				local view = new("Frame", { BackgroundTransparency = 1, Position = UDim2.fromOffset(8, 10), Size = UDim2.new(0.5, -8, 1, -20), ZIndex = 2 }, c)
				lazy(view, function()
					local m = V.gun(d.weapon, nil, nil, nil, d.skin)
					if m then m:SetAttribute("ShopFit", "box") end -- (fitted by its box: a knife or a calculator fills the picture too)
					V.show(view, m, "none", 1.0)
				end)
				chip(c, "-" .. tostring(d.pct) .. "%", true, UDim2.fromOffset(10, 10), nil, 4)
				local nm = label(c, tostring(d.name), if k then 15 else 18, K.WHITE, T.FONT_HEAVY)
				nm.Position = UDim2.new(0.5, 8, 0, 14); nm.Size = UDim2.new(0.5, -18, 0, 22)
				local coinsD = Shop.coinsOnly() and not Shop.free()
				local was = if coinsD then commas(Shop.coinPrice({ type = "single", kind = "skin", rarity = d.rarity }) or 0) else commas(d.was or 0)
				local wl = label(c, "<s>" .. was .. "</s>", 14, K.MUTED, T.FONT_BOLD)
				wl.Position = UDim2.new(0.5, 8, 0, 40); wl.Size = UDim2.new(0.5, -18, 0, 16)
				local b
				if d.bought then b = priceButton(c, "dark", "YOURS", 110, 40, UDim2.new(1, -12, 1, -12), nil, 4)
				elseif d.owned then b = priceButton(c, "dark", "OWNED", 110, 40, UDim2.new(1, -12, 1, -12), nil, 4)
				elseif Shop.free() then b = priceButton(c, "robux", "CLAIM", 110, 40, UDim2.new(1, -12, 1, -12), nil, 4)
				elseif coinsD then b = priceButton(c, "coins", commas(Shop.coinDealPrice(d.skin, d.pct)), 120, 40, UDim2.new(1, -12, 1, -12), nil, 4)
				else b = priceButton(c, "robux", commas(d.price or 0), 110, 40, UDim2.new(1, -12, 1, -12), nil, 4) end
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
				y = heading(sc, "FINISHERS", "skins with their own finisher", y)
				local fper = if k then 4 else 7
				local fw = (W - (fper - 1) * gap) / fper
				local fh = if k then 130 else 168
				for i, e in tiles do
					local col = (i - 1) % fper
					if i > 1 and col == 0 then y += fh + 30 end
					local setO = if type(e.row.set) == "string" and e.row.set ~= "" then Shop.offer(e.row.set) else nil
					local c = new("TextButton", { Name = "F_" .. e.id, AutoButtonColor = false, Text = "", BorderSizePixel = 0, BackgroundColor3 = Color3.new(1, 1, 1),
						Position = UDim2.fromOffset(col * (fw + gap), y), Size = UDim2.fromOffset(fw, fh), ClipsDescendants = false }, sc)
					corner(c, 14)
					grad(c, rgb(59, 42, 110), K.CHAR)
					stroke(c, K.P1, 0.75, 1.5)
					local view = new("Frame", { BackgroundTransparency = 1, Position = UDim2.fromOffset(6, 26), Size = UDim2.new(1, -12, 0.5, 0), ZIndex = 2 }, c)
					local wid = Shop.skinWeapon(e.skin)
					lazy(view, function() V.show(view, V.gun(wid or "ar", nil, nil, nil, e.skin), "none", 1.0) end)
					local nm = label(c, string.upper(tostring(e.row.name)), 12, K.SOFT, T.FONT_BOLD, Enum.TextXAlignment.Center)
					nm.Position = UDim2.new(0, 6, 1, -48); nm.Size = UDim2.new(1, -12, 0, 14)
					local pv = new("TextButton", { Name = "Play", AutoButtonColor = false, Text = "", BorderSizePixel = 0, BackgroundColor3 = K.CHAR,
						BackgroundTransparency = 0.1, Position = UDim2.fromOffset(8, 8), Size = UDim2.fromOffset(28, 28), ZIndex = 4 }, c)
					corner(pv, 8)
					Look.cell(pv, "play", { Position = UDim2.fromOffset(6, 6), Size = UDim2.fromOffset(16, 16), ZIndex = 5 })
					pv.MouseButton1Click:Connect(function() finPreview(e.skin) end)
					local owned = Till.owns("skin", e.skin)
					local b
					if owned then b = priceButton(c, "dark", "OWNED", math.min(fw - 16, 110), 34, UDim2.new(0.5, 0, 1, 12), Vector2.new(0.5, 1), 5)
					elseif setO then
						local kd, n = costOf(setO)
						b = priceButton(c, if kd == "coins" then "coins" else "robux", if n then commas(n) else (if kd == "owned" then "OWNED" else "SET"),
							math.min(fw - 16, 110), 34, UDim2.new(0.5, 0, 1, 12), Vector2.new(0.5, 1), 5)
					else b = priceButton(c, "dark", "VIP", math.min(fw - 16, 110), 34, UDim2.new(0.5, 0, 1, 12), Vector2.new(0.5, 1), 5) end
					local function go()
						if setO then ShopUI.inspect(setO.id)
						elseif ShopUI.viewOffer("view:skin:" .. e.skin) then ShopUI.inspect("view:skin:" .. e.skin) end
					end
					b.MouseButton1Click:Connect(go)
					c.MouseButton1Click:Connect(go)
				end
				y += fh + 34
			end
		end
		sc.CanvasSize = UDim2.fromOffset(0, y)
	end

	-- HOUSE HUNT: its own tab (main's call, 3 Dec): ShopBundles' cards, three to a row (two on a phone)
	local function fillHunt()
		local sc = scroller(pages.hunt)
		local W, k = bw() - 8, S.compact
		local gap = if k then 10 else 14
		local y = 4
		local _, right = strip(sc, "HOUSE HUNT", y, W, if k then 46 else 58)
		right.Text = '<font face="BuilderSans">yours to keep  ·  Robux or coins</font>'
		y += (if k then 46 else 58) + gap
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
				dark(c, 0.12)
				c.Position = UDim2.fromOffset(col * (hw + gap), y); c.Size = UDim2.fromOffset(hw, hh)
			end
			y += hh + gap
		end
		sc.CanvasSize = UDim2.fromOffset(0, y)
	end

	-- COINS: the packs as big cards (the amount, the bonus, the Robux button), and VIP
	local function fillPacks()
		local sc = scroller(pages.packs)
		local W, k = bw() - 8, S.compact
		local gap = if k then 10 else 18
		local packs = Shop.coinPacks()
		local sell = Shop.ROBUX == true and not Shop.free()
		local function card(o: any, x: number, y: number, w: number, h: number, big: boolean)
			local c = new("Frame", { Name = "P_" .. o.id, BorderSizePixel = 0, BackgroundTransparency = 1, Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(w, h) }, sc)
			corner(c, 20)
			stroke(c, Color3.new(1, 1, 1), 0.9, 1.5)
			-- (the picture and its shade in a CanvasGroup: cut to the card's round corners)
			local art = new("CanvasGroup", { Name = "Art", BorderSizePixel = 0, BackgroundColor3 = rgb(42, 33, 64), Size = UDim2.fromScale(1, 1), ZIndex = 1 }, c)
			corner(art, 20)
			if type(o.image) == "string" and o.image ~= "" then
				new("ImageLabel", { BackgroundTransparency = 1, Image = o.image, ScaleType = Enum.ScaleType.Crop, AnchorPoint = Vector2.new(1, 0.5),
					Position = UDim2.new(1, 20, 0.5, 0), Size = UDim2.fromOffset(h * 1.15, h * 1.15) }, art)
			end
			local shade = new("Frame", { BorderSizePixel = 0, BackgroundColor3 = K.CHAR, Size = UDim2.fromScale(1, 1), ZIndex = 2 }, art)
			new("UIGradient", { Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.04), NumberSequenceKeypoint.new(0.36, 0.1),
				NumberSequenceKeypoint.new(0.72, 0.85), NumberSequenceKeypoint.new(1, 1) }) }, shade)
			local ts = if big then (if k then 40 else 62) else (if k then 30 else 46)
			local amt = label(c, commas(o.amount), ts, K.WHITE, M.DISPLAY)
			amt.ZIndex = 3; amt.Position = UDim2.fromOffset(22, 16); amt.Size = UDim2.new(0.7, 0, 0, ts + 6)
			local cl = label(c, "COINS", if k then 14 else 18, rgb(232, 223, 255), M.DISPLAY)
			cl.ZIndex = 3; cl.Position = UDim2.fromOffset(24, 16 + ts + 2); cl.Size = UDim2.fromOffset(200, 22)
			if (tonumber(o.bonus) or 0) > 0 then
				local bp = chip(c, commas(o.bonus) .. " of them bonus", false, UDim2.fromOffset(22, 16 + ts + 32), nil, 3)
				bp.BackgroundTransparency = 0.25
			end
			local b = priceButton(c, "robux", commas(o.robux), if k then 104 else 130, if k then 40 else 48, UDim2.new(0, 22, 1, -20), Vector2.new(0, 1), 4)
			b.MouseButton1Click:Connect(function() if sell then ShopUI.prompt(o) end end)
		end
		local y = 4
		local per = if k then 2 else 3
		local cw = (W - (per - 1) * gap) / per
		local ch = if k then 150 else 250
		for i = 1, math.min(3, #packs) do
			local col = (i - 1) % per
			if i > 1 and col == 0 then y += ch + gap end
			card(packs[i], col * (cw + gap), y, cw, ch, false)
		end
		y += ch + gap
		local bw2 = (W - gap) / 2
		local bh2 = if k then 170 else 290
		if packs[4] then card(packs[4], 0, y, bw2, bh2, true) end
		-- VIP: the game pass, yours for good; GIFT gives it to someone (VIP's own product)
		local v = new("Frame", { Name = "VIP", BorderSizePixel = 0, BackgroundColor3 = Color3.new(1, 1, 1), Position = UDim2.fromOffset(bw2 + gap, y),
			Size = UDim2.fromOffset(bw2, bh2), ClipsDescendants = false }, sc)
		corner(v, 20)
		grad(v, rgb(30, 23, 51), K.P2, 0)
		stroke(v, K.P1, 0.6, 1.5)
		local view = new("Frame", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -10, 0.5, -6), Size = UDim2.fromOffset(bh2 * 0.95, bh2 * 0.95), ZIndex = 2 }, v)
		lazy(view, function() V.show(view, V.hat("royalduck"), "none", 1.0) end)
		local ts = if k then 40 else 62
		local vl = label(v, "VIP", ts, K.WHITE, M.DISPLAY); vl.ZIndex = 3; vl.Position = UDim2.fromOffset(22, 16); vl.Size = UDim2.fromOffset(240, ts + 6)
		local fl = label(v, "FOR GOOD", if k then 14 else 18, rgb(232, 223, 255), M.DISPLAY); fl.ZIndex = 3; fl.Position = UDim2.fromOffset(24, 16 + ts + 2); fl.Size = UDim2.fromOffset(240, 22)
		local mine = me:GetAttribute("VIP") == true
		local vb = priceButton(v, if mine then "dark" else "robux", if mine then "YOURS" else commas(Shop.MONEY.vip or 399), if k then 104 else 130, if k then 40 else 48,
			UDim2.new(0, 22, 1, -20), Vector2.new(0, 1), 4)
		vb.MouseButton1Click:Connect(function() if not mine then ShopUI.getVip() end end)
		if Shop.giftsOn() and sell then
			local gb = priceButton(v, "dark", "GIFT", if k then 84 else 100, if k then 40 else 48, UDim2.new(0, 22 + (if k then 112 else 142), 1, -20), Vector2.new(0, 1), 4)
			gb.MouseButton1Click:Connect(function() ShopUI.showGift("vipgift") end)
		end
		y += bh2 + 20
		sc.CanvasSize = UDim2.fromOffset(0, y)
	end

	-- ---------------------------------------------------------------- the tab row, the wallet, the close button
	local TABS3 = {
		{ id = "home", word = "HOME" }, { id = "sets", word = "BUNDLES" }, { id = "daily", word = "DAILY" }, { id = "containers", word = "CRATES" },
		{ id = "hunt", word = "HOUSE HUNT" }, { id = "packs", word = "COINS" }, { id = "inventory", word = "MORE" },
	}
	local row = new("Frame", { Name = "V3Tabs", BackgroundTransparency = 1, ZIndex = 5 }, UI.stage)
	local tabs: { [string]: any } = {}
	local artDone = false
	for i, d in TABS3 do
		local b = new("TextButton", { Name = d.id, AutoButtonColor = false, Text = "", BorderSizePixel = 0, BackgroundColor3 = Color3.new(1, 1, 1), ZIndex = 5 }, row)
		corner(b, 14)
		local g = if KS then nil else grad(b, K.CARD2, K.CHAR)
		local st = stroke(b, Color3.new(1, 1, 1), 0.92, 1.5)
		st.Name = "KitEdge" -- (KitStyle.panel reuses it: one stroke per tab)
		local art = new("Frame", { Name = "Art", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 1), ZIndex = 6 }, b)
		local w = new("TextLabel", { Name = "Word", BackgroundTransparency = 1, Text = d.word, FontFace = M.ROUND, TextColor3 = K.WHITE, TextScaled = true, ZIndex = 8 }, b)
		new("UITextSizeConstraint", { MaxTextSize = 24, MinTextSize = 9 }, w)
		new("UIStroke", { Color = K.OUTLINE, Thickness = 1.4 }, w)
		b.MouseButton1Click:Connect(function() ShopUI.tab(d.id) end)
		b.MouseEnter:Connect(function() if S.tab ~= d.id then st.Transparency = 0.35 end end)
		b.MouseLeave:Connect(function() if S.tab ~= d.id then st.Transparency = if KS then KS.EDGE_T else 0.92 end end)
		tabs[d.id] = { b = b, g = g, st = st, art = art, word = w, order = i }
	end
	local function paintTabs(t: string)
		for id, tb in tabs do
			local on = id == t
			if KS then
				if on then
					KS.box(tb.b, "purple")
				else
					local gl = tb.b:FindFirstChild("KitGloss")
					if gl then gl:Destroy() end
					KS.panel(tb.b, { alpha = 0.2 })
				end
			else
				tb.g.Color = if on then ColorSequence.new(K.P1, K.P2) else ColorSequence.new(K.CARD2, K.CHAR)
			end
			tb.st.Color = if on then K.P1 elseif KS then KS.EDGE else Color3.new(1, 1, 1)
			tb.st.Transparency = if on then 0.1 elseif KS then KS.EDGE_T else 0.92
			tb.st.Thickness = if on then 2.5 else 1.2
		end
	end
	-- each tab's own art over its pill: the kit's cart, a set's hero gun, a hat, a crate, the prop gun, a coin, a grid
	local function drawArt()
		if artDone then return end
		artDone = true
		local function view(id: string, m: Model?)
			if m then V.show(tabs[id].art, m, "none", 0.95) end
		end
		pcall(function() Look.cell(tabs.home.art, "shop", { Size = UDim2.fromScale(1, 1), ZIndex = 7 }) end)
		pcall(function() view("sets", V.gun("ar", nil, nil, nil, "ar_seraph_tripo")) end)
		pcall(function() view("daily", V.hat("tophat")) end)
		pcall(function() view("containers", V.container("crate")) end)
		pcall(function()
			local kit = ReplicatedStorage:FindFirstChild("JankfireHuntIntro")
			local pg = kit and kit:FindFirstChild("hiT_propgun")
			if pg and pg:IsA("Model") then view("hunt", pg:Clone()) end
		end)
		pcall(function() Look.cell(tabs.packs.art, "coin", { Size = UDim2.fromScale(1, 1), ZIndex = 7 }) end)
		-- (MORE: four small lavender squares)
		local grid = new("Frame", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.62, 0.62),
			ZIndex = 7 }, tabs.inventory.art)
		new("UIAspectRatioConstraint", {}, grid)
		new("UIGridLayout", { CellSize = UDim2.new(0.5, -3, 0.5, -3), CellPadding = UDim2.fromOffset(6, 6) }, grid)
		for _ = 1, 4 do
			local sq = new("Frame", { BorderSizePixel = 0, BackgroundColor3 = Color3.new(1, 1, 1), ZIndex = 7 }, grid)
			corner(sq, 4)
			grad(sq, rgb(236, 226, 255), rgb(190, 160, 250))
			new("UIStroke", { Color = K.OUTLINE, Thickness = 1.4, Transparency = 0.1 }, sq) -- (reads on the lit purple pill too)
		end
	end
	-- the wallet: the kit's dark pills (coins with a "+" to COINS, tickets)
	local wallet = new("Frame", { Name = "V3Wallet", BackgroundTransparency = 1, AnchorPoint = Vector2.new(1, 0), Size = UDim2.fromOffset(0, 40),
		AutomaticSize = Enum.AutomaticSize.X, ZIndex = 5 }, UI.stage)
	new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0, 10), HorizontalAlignment = Enum.HorizontalAlignment.Right,
		VerticalAlignment = Enum.VerticalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder }, wallet)
	local function pill(order: number, cell: string, plus: boolean): TextLabel
		local p = new("Frame", { BorderSizePixel = 0, BackgroundColor3 = K.CHAR, Size = UDim2.fromOffset(0, 40), AutomaticSize = Enum.AutomaticSize.X, LayoutOrder = order, ZIndex = 5 }, wallet)
		corner(p, 20)
		dark(p, 0.15)
		new("UIPadding", { PaddingLeft = UDim.new(0, 5), PaddingRight = UDim.new(0, 14) }, p)
		new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0, 8), VerticalAlignment = Enum.VerticalAlignment.Center,
			SortOrder = Enum.SortOrder.LayoutOrder }, p)
		local ic = new("Frame", { BorderSizePixel = 0, BackgroundColor3 = rgb(38, 39, 52), Size = UDim2.fromOffset(30, 30), LayoutOrder = 1, ZIndex = 6 }, p)
		corner(ic, 15)
		Look.cell(ic, cell, { Position = UDim2.fromOffset(4, 4), Size = UDim2.fromOffset(22, 22), ZIndex = 7 })
		local n = label(p, "0", 19, K.WHITE, M.DISPLAY)
		n.AutomaticSize = Enum.AutomaticSize.X; n.Size = UDim2.fromOffset(0, 40); n.LayoutOrder = 2; n.ZIndex = 6; n.TextTruncate = Enum.TextTruncate.None
		if plus then
			local pb = new("TextButton", { AutoButtonColor = false, Text = "", BorderSizePixel = 0,
				BackgroundColor3 = Color3.new(1, 1, 1), Size = UDim2.fromOffset(26, 26), LayoutOrder = 3, ZIndex = 6 }, p)
			corner(pb, 7)
			fill(pb, "purple")
			-- (the "+" on its own label: a button's gradient tints its own text, and white went lavender on lavender)
			local pl = label(pb, "+", 20, K.WHITE, M.DISPLAY, Enum.TextXAlignment.Center)
			pl.Size = UDim2.fromScale(1, 1); pl.ZIndex = 8
			new("UIStroke", { Color = K.PLIP, Thickness = 1.2 }, pl)
			pb.MouseButton1Click:Connect(function() ShopUI.tab("packs") end)
		end
		return n
	end
	local coinsL = pill(1, "coin", true)
	local tixL = pill(2, "ticket", false)
	local function paintWallet()
		coinsL.Text = commas(Purse.of("brass"))
		tixL.Text = tostring(Purse.of("tix"))
	end
	me:GetAttributeChangedSignal("Brass"):Connect(paintWallet)
	me:GetAttributeChangedSignal("CrateTickets"):Connect(paintWallet)

	-- ---------------------------------------------------------------- what ShopUI calls
	local ALIAS = { featured = "home", bundles = "sets", deals = "daily", coins = "packs", weapons = "home" }
	function X.v3alias(t: string): string return ALIAS[t] or t end
	-- ShopBundles' priceBtn (HOUSE HUNT's cards): the kit's glossy fill, gold for coins and purple for Robux; short of
	-- it: a dark slab, the price still readable. its old lip is hidden (a child: it drew over the face)
	function X.v3paint(b: TextButton, words: TextLabel, icon: string?, ok: boolean)
		local lip = b:FindFirstChild("Lip")
		if lip and lip:IsA("GuiObject") then lip.Visible = false end
		local cr = b:FindFirstChildOfClass("UICorner")
		if cr then cr.CornerRadius = UDim.new(0, 10) end
		if ok then
			fill(b, if icon == "brass" then "gold" else "purple")
			words.TextColor3 = if icon == "brass" then K.GOLDINK else K.WHITE
		else
			dark(b, 0.1)
			words.TextColor3 = K.SOFT
		end
		words.TextTransparency = 0
		words.FontFace = M.DISPLAY
	end
	function X.v3fill(t: string): boolean
		paintTabs(t)
		paintWallet()
		if t == "home" then fillHome(); return true end
		if t == "sets" then fillSets(); return true end
		if t == "daily" then fillDaily(); return true end
		if t == "hunt" then fillHunt(); return true end
		if t == "packs" then fillPacks(); return true end
		return false
	end
	function X.v3layout(topL: number, topY: number, side: number)
		drawArt()
		local k = S.compact
		local W, H = S.W, S.H
		UI.title.Visible = false; UI.rule.Visible = false; UI.sub.Visible = false; UI.tabRow.Visible = false; UI.wallet.Visible = false
		if UI.purse then UI.purse.Visible = false end
		local cw = if k then W - topL - side else math.min(W - 2 * side, 1120)
		local cx = if k then topL else (W - cw) / 2
		local walletH = if k then 0 else 44
		local artH = if k then 20 else 38
		local pillH = if k then 40 else 52
		local rowY = topY + walletH + artH
		local closeW = if k then 46 else 64
		local gap = if k then 5 else 12
		local n = #TABS3
		local tw = (cw - closeW - gap * n) / n
		row.Position = UDim2.fromOffset(cx, rowY); row.Size = UDim2.fromOffset(cw, pillH)
		for _, d in TABS3 do
			local tb = tabs[d.id]
			tb.b.Position = UDim2.fromOffset((tb.order - 1) * (tw + gap), 0); tb.b.Size = UDim2.fromOffset(tw, pillH)
			local ah = artH + pillH * 0.42
			tb.art.Size = UDim2.fromOffset(math.min(tw * 0.86, ah * 1.9), ah); tb.art.Position = UDim2.new(0.5, 0, 0, pillH * 0.44)
			tb.word.Position = UDim2.new(0, 4, 1, -(pillH * 0.56)); tb.word.Size = UDim2.new(1, -8, 0, pillH * 0.5)
		end
		local cf = UI.close.face
		cf.Parent = row
		cf.AnchorPoint = Vector2.new(1, 0); cf.Position = UDim2.new(1, 0, 0, 0); cf.Size = UDim2.fromOffset(closeW, pillH)
		cf.Text = "×"; cf.TextSize = if k then 26 else 32; cf.TextXAlignment = Enum.TextXAlignment.Center; cf.FontFace = T.FONT_BOLD
		local cp = cf:FindFirstChildOfClass("UIPadding"); if cp then cp.PaddingLeft = UDim.new(0, 0) end
		UI.closeKey.Visible = false
		wallet.Visible = not k
		wallet.Position = UDim2.fromOffset(cx + cw, topY)
		local by = rowY + pillH + (if k then 10 else 18)
		local bottom = if k then 8 else 22
		UI.body.Position = UDim2.fromOffset(cx, by)
		UI.body.Size = UDim2.fromOffset(cw, H - by - bottom)
		S.bw, S.bh = cw, H - by - bottom
		UI.insp.Position = UDim2.new(0.5, 0, 0, by)
		UI.insp.Size = UDim2.fromOffset(math.min(cw, 1100), math.min(S.bh, 600))
		paintTabs(S.tab)
		paintWallet()
	end
	X.v3pages = pages
end

return M
