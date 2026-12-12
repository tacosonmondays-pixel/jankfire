--!strict
-- KIT STYLE: one set of values for every menu's boxes (3 Dec 2026). The owner, on the party mock: "For the colored boxes
-- can the gradient go darker to lighter and the lightest being a little lighter to make it shiny, also can you make the
-- back be a little more transparent? Transparent UI also have gradients! look at the rivals ones."
--   * a COLOURED box (a button, a tab, a price chip, a rarity bar): a vertical gradient, darker at the bottom, lighter
--     at the top, the top light enough to read glossy, with a thin bright band along the top edge
--   * a PANEL or CARD behind things: see-through (the scene shows through), and a soft gradient too, a little lighter
--     at the top, darker at the bottom
-- The dock's and top bar's pictures are drawn with the same numbers (tools/roblox/hub_kit_atlas.py style_*), so a
-- Frame styled here and a kit picture sit together. Shop, party and HOUSE HUNT use this module too.
--   KitStyle.box(guiObject, "purple" | "gold" | "green" | "pink" | "blue" | "light", props?)  a glossy coloured box
--   KitStyle.panel(guiObject, props?)   a see-through dark panel or card (props.alpha: its own see-through, 0-1)
--   KitStyle.gloss(guiObject, strength?)   the top highlight band alone (on an ImageLabel or a box of your own)
--   KitStyle.card(guiObject, colour, props?)   an opaque rarity card: glossy top edge, darker body, a dark well behind
--     the gun, a dark name strip along the bottom (the owner's style A, 3 Dec)
--   KitStyle.COLORS[name] = { top, bottom }, KitStyle.PANEL_TOP / PANEL_BOTTOM, KitStyle.PANEL_T (see-through)
local K = {}

-- ROUND 4 (11 Dec 2026): the comic look (Round4.luau) on LOADOUT, the PLAY page, the dock, the top bar and the HUD.
-- OFF: players keep today's look until the owner sets this true and publishes. A Play test turns it on without a save:
-- ReplicatedStorage attribute UiRound4 = true (set it on the server; false takes it off again)
K.ROUND4 = false
function K.round4(): boolean
	return K.ROUND4 == true or game:GetService("ReplicatedStorage"):GetAttribute("UiRound4") == true
end

-- the colours: each a top (lighter, glossy) and a bottom (darker). purple is the kit's (#6332C8 to #B58AFF), its top
-- lifted a step for the shine; gold, green, pink (Exotic) and blue the other kit fills, the same way
K.COLORS = {
	-- (11 Dec 2026, the owner: "everything is still purple": the accent is the dock PLAY's red; "purple" keeps its name
	-- for the boxes that ask for it and is that red now, as is "red")
	purple = { top = Color3.fromRGB(246, 70, 70), bottom = Color3.fromRGB(194, 18, 26) },
	red = { top = Color3.fromRGB(246, 70, 70), bottom = Color3.fromRGB(194, 18, 26) },
	gold = { top = Color3.fromRGB(255, 233, 150), bottom = Color3.fromRGB(206, 140, 34) },
	green = { top = Color3.fromRGB(150, 240, 172), bottom = Color3.fromRGB(28, 142, 76) },
	pink = { top = Color3.fromRGB(255, 168, 190), bottom = Color3.fromRGB(196, 46, 92) },
	blue = { top = Color3.fromRGB(168, 210, 255), bottom = Color3.fromRGB(40, 102, 214) },
	light = { top = Color3.fromRGB(250, 250, 255), bottom = Color3.fromRGB(206, 204, 220) },
	-- (3 Dec 2026, the pre-round picker's rarity cards; critics: Epic off the accent purple, the commons a darker grey)
	grey = { top = Color3.fromRGB(154, 160, 173), bottom = Color3.fromRGB(92, 98, 112) },
	epic = { top = Color3.fromRGB(232, 140, 255), bottom = Color3.fromRGB(124, 30, 166) },
	dark = { top = Color3.fromRGB(56, 56, 61), bottom = Color3.fromRGB(24, 24, 27) }, -- (11 Dec: plain charcoal, no violet)
	-- (11 Dec: the BETA skins' rarity, Roster.RARITY.beta's copper #e08a5c, kept a little quiet)
	copper = { top = Color3.fromRGB(236, 174, 138), bottom = Color3.fromRGB(168, 92, 52) },
} :: { [string]: { top: Color3, bottom: Color3 } }
-- a rarity's box colour (the game's rarities, Roster / LootTable)
K.RARITY = { free = "grey", common = "green", rare = "blue", epic = "epic", legendary = "gold", exotic = "pink", beta = "copper" } :: { [string]: string }

-- the panels: a cool charcoal (the kit's #1A1B24, a touch cooler), a little lighter at the top. see-through 0.4 (the
-- owner, 3 Dec, on the shop: "Can the black or like dark gray parts be more transparent"; it was 0.2, before that about
-- 0.05). words on a panel this clear get KitStyle.shadow
K.PANEL_TOP = Color3.fromRGB(43, 43, 47) -- (11 Dec: a plain charcoal, the violet out)
K.PANEL_BOTTOM = Color3.fromRGB(21, 21, 24)
K.PANEL_T = 0.4 -- (agreed with shop-gui, 3 Dec: the shop's panels and cards are 0.4 too)
K.EDGE = Color3.fromRGB(226, 226, 232) -- (a panel's faint rim: white now, the lavender out, 11 Dec)
K.EDGE_T = 0.78
K.GLOSS_T = 0.62 -- (the top strip's see-through: a crisp strip along the top edge, round 2)

local function clear(o: Instance, name: string)
	local old = o:FindFirstChild(name)
	if old then old:Destroy() end
end
local function apply(o: Instance, props: { [string]: any }?)
	if props then for k, v in props do if k ~= "alpha" and k ~= "gloss" and k ~= "well" and k ~= "strip" then (o :: any)[k] = v end end end
end

-- the top highlight band: a white strip over the top third, fading down, the box's own corners
function K.gloss(o: GuiObject, strength: number?)
	clear(o, "KitGloss")
	local g = Instance.new("Frame")
	g.Name = "KitGloss"
	g.BackgroundColor3 = Color3.new(1, 1, 1)
	g.BorderSizePixel = 0
	g.ZIndex = o.ZIndex
	-- (3 Dec 2026, shop-gui's critics: the box's own corner on a band 16% tall gets clamped to half the band's height, so
	-- its corners came out square and stuck out past the box's round ones, a pale plate behind every button. the band
	-- now sits inside the box's corners, 2 px down, with a small corner of its own)
	local c = o:FindFirstChildOfClass("UICorner")
	local rs, ro = 0, 0
	if c then rs, ro = math.min(0.3, c.CornerRadius.Scale * 0.6), math.ceil(c.CornerRadius.Offset * 0.8) end
	g.Position = UDim2.new(rs, ro, 0, 2)
	g.Size = UDim2.new(1 - 2 * rs, -2 * ro, 0.18, 0)
	local gc = Instance.new("UICorner"); gc.CornerRadius = UDim.new(0, 3); gc.Parent = g
	local gr = Instance.new("UIGradient")
	gr.Rotation = 90
	local top = 1 - (1 - K.GLOSS_T) * (strength or 1)
	gr.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, top), NumberSequenceKeypoint.new(0.6, math.min(1, top + 0.1)), NumberSequenceKeypoint.new(1, 1) })
	gr.Parent = g
	g.Parent = o
end

-- a glossy coloured box (a Frame, a TextButton, anything with a background)
function K.box(o: GuiObject, color: string, props: { [string]: any }?)
	local c = K.COLORS[color] or K.COLORS.purple
	o.BackgroundColor3 = Color3.new(1, 1, 1)
	o.BackgroundTransparency = 0
	clear(o, "KitFill")
	local gr = Instance.new("UIGradient")
	gr.Name = "KitFill"
	gr.Rotation = 90 -- (0 at the top, 1 at the bottom)
	gr.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, c.top), ColorSequenceKeypoint.new(1, c.bottom) })
	gr.Parent = o
	apply(o, props)
	if not (props and props.gloss == false) then K.gloss(o) end
end

-- a RARITY CARD (3 Dec 2026, the owner's pick for the pre-round picker and the LOADOUT cards, "Gloss!": style A, opaque,
-- the rarity's own glossy gradient). The critics' one real defect on A: the gradient's lightest part sat behind the gun,
-- so pale guns faded into it. Now the light is only along the top edge (a thin gloss strip), the body runs from the
-- colour's middle down to its dark end, a soft dark well sits behind the gun, and the bottom K.CARD_STRIP is a dark strip
-- that holds the name. props.well = false leaves the well out, or { cx, cy, w, h } (fractions of the card) moves it
-- (default: under a gun that rises over the card's top edge, as the picker's do); props.strip: the strip's share
K.WELL = "rbxassetid://109211333559410" -- (a soft dark ellipse, full at the middle, nothing at the edge)
K.WELL_T = 0.58 -- (its middle 42% dark: pale guns read, dark guns keep theirs; mock before/after 3 Dec)
K.CARD_STRIP = 0.27
local STRIP_TOP, STRIP_BOTTOM = Color3.fromRGB(26, 26, 29), Color3.fromRGB(18, 18, 20) -- (11 Dec: no violet)
function K.card(o: GuiObject, color: string, props: { [string]: any }?)
	local c = K.COLORS[color] or K.COLORS.grey
	local s0 = 1 - (if props and type(props.strip) == "number" then props.strip else K.CARD_STRIP)
	o.BackgroundColor3 = Color3.new(1, 1, 1)
	o.BackgroundTransparency = 0
	clear(o, "KitFill")
	local gr = Instance.new("UIGradient")
	gr.Name = "KitFill"
	gr.Rotation = 90
	gr.Color = if s0 >= 0.999 then ColorSequence.new({ -- (props.strip = 0: no strip, the name sits outside the card)
		ColorSequenceKeypoint.new(0, c.top),
		ColorSequenceKeypoint.new(0.1, c.top:Lerp(c.bottom, 0.55)),
		ColorSequenceKeypoint.new(1, c.bottom),
	}) else ColorSequence.new({
		ColorSequenceKeypoint.new(0, c.top),
		ColorSequenceKeypoint.new(0.1, c.top:Lerp(c.bottom, 0.55)),
		ColorSequenceKeypoint.new(s0 - 0.002, c.bottom),
		ColorSequenceKeypoint.new(s0, c.bottom:Lerp(STRIP_TOP, 0.62)), -- (the name strip: the dark over the colour, 62% to 78%)
		ColorSequenceKeypoint.new(1, c.bottom:Lerp(STRIP_BOTTOM, 0.78)),
	})
	gr.Parent = o
	K.gloss(o)
	local g = o:FindFirstChild("KitGloss") :: Frame?
	if g then g.Size = UDim2.new(g.Size.X.Scale, g.Size.X.Offset, 0.1, 0) end -- (the light hugs the top edge)
	clear(o, "KitWell")
	local wl = if props then props.well else nil
	if wl ~= false then
		local p = if type(wl) == "table" then wl else { 0.54, 0.24, 1.0, 0.52 }
		local w = Instance.new("ImageLabel")
		w.Name = "KitWell"
		w.BackgroundTransparency = 1
		w.Image = K.WELL
		w.ImageTransparency = K.WELL_T
		w.AnchorPoint = Vector2.new(0.5, 0.5)
		w.Position = UDim2.fromScale(p[1], p[2])
		w.Size = UDim2.fromScale(p[3], p[4])
		w.ZIndex = o.ZIndex
		w.Parent = o
	end
	apply(o, props)
end

-- an item tile (11 Dec 2026, the owner on the skins strip: the guns "dont fit in the squares", "its not even a
-- gradient", and the top light is "an ugle as longated oval shape"): a square in the rarity's colour falling to dark at
-- its foot, a rim of the rarity's own colour just inside its edge, no top light and no dark well. (11 Dec, the owner
-- again: "look at how the rivals ones look": the fill now the rarity's colour sunk dark, falling to near black, and the
-- rim the rarity's bright colour, so the rim says the rarity and the art stands out on the dark)
local INKY = Color3.fromRGB(12, 12, 16)
function K.shade(color: string, y: number): Color3 -- (the tile's fill at a height, 0 top to 1 foot)
	local c = K.COLORS[color] or K.COLORS.grey
	return c.bottom:Lerp(INKY, 0.3 + 0.56 * math.clamp(y, 0, 1)) -- (12 Dec: a lighter top, the critics: the art lost on near black)
end
function K.tile(o: GuiObject, color: string)
	local c = K.COLORS[color] or K.COLORS.grey
	o.BackgroundColor3 = Color3.new(1, 1, 1)
	o.BackgroundTransparency = 0
	clear(o, "KitGloss"); clear(o, "KitWell"); clear(o, "KitFill"); clear(o, "KitRim")
	local gr = Instance.new("UIGradient")
	gr.Name = "KitFill"
	gr.Rotation = 90
	gr.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, K.shade(color, 0)), ColorSequenceKeypoint.new(1, K.shade(color, 1)) })
	gr.Parent = o
	local rim = Instance.new("Frame")
	rim.Name = "KitRim"
	rim.BackgroundTransparency = 1
	rim.BorderSizePixel = 0
	rim.Position = UDim2.fromOffset(1, 1)
	rim.Size = UDim2.new(1, -2, 1, -2)
	rim.ZIndex = o.ZIndex + 1
	local rc = Instance.new("UICorner"); rc.CornerRadius = UDim.new(0, 7); rc.Parent = rim
	local rs = Instance.new("UIStroke")
	rs.Color = if color == "dark" then Color3.fromRGB(92, 92, 100) else c.top:Lerp(Color3.new(1, 1, 1), 0.18) -- (12 Dec: a bright rarity rim)
	rs.Thickness = 3; rs.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	rs.Parent = rim
	rim.Parent = o
end

-- a wrap's swatch as a sheet of it lying in its tile: turned a little, a soft shadow under it, its bottom right corner
-- folded back to show the sheet's pale underside. `paint` lays the wrap on the sheet
local function tri(parent: Instance, pos: UDim2, s: number, col: Color3, corner: string, z: number): Frame
	local f = Instance.new("Frame")
	f.Name = "Fold"; f.BackgroundColor3 = col; f.BorderSizePixel = 0; f.Position = pos; f.Size = UDim2.fromOffset(s, s); f.ZIndex = z
	local g = Instance.new("UIGradient")
	g.Rotation = if corner == "br" then 45 else -135
	g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.5, 1),
		NumberSequenceKeypoint.new(0.502, 0), NumberSequenceKeypoint.new(1, 0) })
	g.Parent = f
	f.Parent = parent
	return f
end
function K.sheet(o: GuiObject, color: string, paint: (Frame) -> ()): Frame
	local z = o.ZIndex + 1
	local function slab(name: string): Frame
		local f = Instance.new("Frame")
		f.Name = name; f.BorderSizePixel = 0; f.AnchorPoint = Vector2.new(0.5, 0.5)
		f.Position = UDim2.fromScale(0.5, 0.4); f.Size = UDim2.fromScale(0.8, 0.58); f.Rotation = -8; f.ZIndex = z
		local c = Instance.new("UICorner"); c.CornerRadius = UDim.new(0, 5); c.Parent = f
		f.Parent = o
		return f
	end
	local sh = slab("SheetShadow")
	sh.BackgroundColor3 = INKY; sh.BackgroundTransparency = 0.45; sh.Position = UDim2.new(0.5, 3, 0.4, 6)
	local f = slab("Sheet")
	f.BackgroundColor3 = Color3.new(1, 1, 1); f.ZIndex = z + 1
	paint(f)
	local s = 17
	tri(f, UDim2.new(1, -s, 1, -s), s, K.shade(color, 0.66), "br", z + 3) -- (the corner turned back: the tile shows there)
	tri(f, UDim2.new(1, -s, 1, -s), s, Color3.fromRGB(226, 228, 236), "tl", z + 3) -- (and the sheet's pale back)
	return f
end

-- a tile's name: heavy, round, white with a thick dark edge, on the tile's dark foot
K.NAME_FONT = Font.fromEnum(Enum.Font.FredokaOne)
function K.tileName(t: TextLabel, size: number?)
	t.FontFace = K.NAME_FONT
	t.TextColor3 = Color3.new(1, 1, 1)
	-- (a long name drops a size or two to fit its tile, never cut with dots. sized here from its own width, not by
	-- TextScaled: a screen's sweep may turn TextScaled off and put the dots back, so any such change is undone)
	local max = size or 16
	local TS = game:GetService("TextService")
	local function fitName()
		-- (12 Dec: measured in the label's own units: AbsoluteSize is after every UIScale above it, TextSize before them,
		-- so a scaled-down menu used to shrink its names more than they needed)
		local k, a = 1, t.Parent
		while a and not a:IsA("LayerCollector") do
			local u = a:FindFirstChildOfClass("UIScale")
			if u then k *= u.Scale end
			a = a.Parent
		end
		local w = t.AbsoluteSize.X / math.max(0.05, k) - 2
		if w <= 0 then return end
		local ts = max
		while ts > 9 and TS:GetTextSize(t.Text, ts, Enum.Font.FredokaOne, Vector2.new(4000, 200)).X > w do ts -= 1 end
		-- (shrunk past three quarters of its size, a name of two or more words goes on two lines instead, if that's bigger)
		local two = false
		if ts < max * 0.75 and string.find(t.Text, " ", 1, true) then
			local h = t.AbsoluteSize.Y / math.max(0.05, k)
			local t2 = max
			while t2 > 9 and TS:GetTextSize(t.Text, t2, Enum.Font.FredokaOne, Vector2.new(w, 4000)).Y > h do t2 -= 1 end
			if t2 > ts then ts = t2; two = true end
		end
		if t.TextScaled then t.TextScaled = false end
		if t.TextWrapped ~= two then t.TextWrapped = two end
		if t.TextTruncate ~= Enum.TextTruncate.None then t.TextTruncate = Enum.TextTruncate.None end
		if t.TextSize ~= ts then t.TextSize = ts end
	end
	for _, p in { "AbsoluteSize", "Text", "TextScaled", "TextWrapped", "TextTruncate", "TextSize" } do
		t:GetPropertyChangedSignal(p):Connect(fitName)
	end
	fitName()
	clear(t, "KitInk")
	local s = Instance.new("UIStroke")
	s.Name = "KitInk"; s.ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual
	s.Color = Color3.fromRGB(12, 12, 16); s.Thickness = 2; s.Transparency = 0
	s.Parent = t
end

-- pieces from a bought-free pack (12 Dec 2026, the owner: "just download assets for ui!"): the Racing UI Kit by Ville
-- Seppänen, CC BY 4.0 (credit: "UI assets by Ville Seppänen https://www.villeseppanen.com"), vault Assets/ui-packs-11dec-b.
-- one row of 128 px cells: two white discs (flat, glossy) to tint, a padlock, a tick box empty and ticked (greyed for the
-- charcoal kit), a red round close
K.PIECES = "rbxassetid://72925804100725"
K.PIECE = { disc = 0, gloss = 1, lock = 2, box = 3, ticked = 4, close = 5 } :: { [string]: number }
function K.setPiece(im: ImageLabel, name: string)
	im.ImageRectOffset = Vector2.new(128 * (K.PIECE[name] or 0), 0)
end
function K.piece(parent: Instance, name: string, props: { [string]: any }?): ImageLabel
	local im = Instance.new("ImageLabel")
	im.Name = "Piece"; im.BackgroundTransparency = 1; im.BorderSizePixel = 0
	im.Image = K.PIECES; im.ImageRectSize = Vector2.new(128, 128); im.ScaleType = Enum.ScaleType.Fit
	K.setPiece(im, name)
	if props then for k, v in props do (im :: any)[k] = v end end
	im.Parent = parent
	return im
end

-- an item's model in its tile: laid on the slant every tile shares (muzzle or blade up to the left, a little of its top
-- showing), then the camera set back until every corner of every part is inside the frame with `pad` of the frame
-- spare on each side, the model centred; again whenever the tile changes size
K.SLANT = math.rad(35)
function K.lay(m: Model, rel: CFrame, slant: number?)
	m:PivotTo(CFrame.Angles(0, 0, -(slant or K.SLANT)) * CFrame.Angles(0.18, math.pi / 2, 0) * rel:Inverse())
end
function K.fit(vp: ViewportFrame, cam: Camera, m: Model, pad: number?)
	local function go()
		local a = vp.AbsoluteSize
		local aspect = if a.X > 4 and a.Y > 4 then a.X / a.Y else 1
		local k = 1 / math.max(0.2, 1 - 2 * (pad or 0.08))
		local tv = math.tan(math.rad(cam.FieldOfView) / 2)
		local th = tv * aspect
		local pts = {}
		local x0, x1, y0, y1 = math.huge, -math.huge, math.huge, -math.huge
		for _, p in m:GetDescendants() do
			if p:IsA("BasePart") and p.Transparency < 0.98 then
				local cf, h = p.CFrame, p.Size / 2
				for i = 0, 7 do
					local w = cf:PointToWorldSpace(Vector3.new(if i % 2 == 0 then -h.X else h.X, if i % 4 < 2 then -h.Y else h.Y, if i < 4 then -h.Z else h.Z))
					table.insert(pts, w)
					x0 = math.min(x0, w.X); x1 = math.max(x1, w.X); y0 = math.min(y0, w.Y); y1 = math.max(y1, w.Y)
				end
			end
		end
		if #pts == 0 then return end
		local cx, cy, z = (x0 + x1) / 2, (y0 + y1) / 2, -math.huge
		for _, w in pts do
			z = math.max(z, w.Z + math.abs(w.X - cx) * k / th, w.Z + math.abs(w.Y - cy) * k / tv)
		end
		cam.CFrame = CFrame.new(cx, cy, z)
	end
	go()
	vp:GetPropertyChangedSignal("AbsoluteSize"):Connect(go)
end

-- a soft shadow round a word (TextLabel / TextButton), so it reads over a see-through panel and the scene behind:
-- a dark contextual stroke, half see-through. a word that already has its own edge keeps it
function K.shadow(t: GuiObject, strength: number?)
	if not (t:IsA("TextLabel") or t:IsA("TextButton") or t:IsA("TextBox")) then return end
	for _, c in t:GetChildren() do
		if c:IsA("UIStroke") and c.ApplyStrokeMode == Enum.ApplyStrokeMode.Contextual then return end
	end
	local s = Instance.new("UIStroke")
	s.Name = "KitShadow"; s.ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual
	s.Color = Color3.fromRGB(10, 8, 16); s.Thickness = 1.4; s.Transparency = 1 - 0.45 * (strength or 1) -- (the shop's big titles: 1.4, 0.55)
	s.Parent = t
end

-- a see-through dark panel or card, a soft gradient, a faint rim
function K.panel(o: GuiObject, props: { [string]: any }?)
	o.BackgroundColor3 = Color3.new(1, 1, 1)
	o.BackgroundTransparency = if props and type(props.alpha) == "number" then props.alpha else K.PANEL_T
	clear(o, "KitFill")
	local gr = Instance.new("UIGradient")
	gr.Name = "KitFill"
	gr.Rotation = 90
	gr.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, K.PANEL_TOP), ColorSequenceKeypoint.new(1, K.PANEL_BOTTOM) })
	gr.Parent = o
	local st = o:FindFirstChild("KitEdge") :: UIStroke?
	if not st then
		local s = Instance.new("UIStroke")
		s.Name = "KitEdge"
		s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
		s.Parent = o
		st = s
	end
	local s = st :: UIStroke
	s.Color = K.EDGE; s.Transparency = K.EDGE_T; s.Thickness = 1
	apply(o, props)
end

return K
