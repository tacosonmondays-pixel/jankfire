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
--   KitStyle.COLORS[name] = { top, bottom }, KitStyle.PANEL_TOP / PANEL_BOTTOM, KitStyle.PANEL_T (see-through)
local K = {}

-- the colours: each a top (lighter, glossy) and a bottom (darker). purple is the kit's (#6332C8 to #B58AFF), its top
-- lifted a step for the shine; gold, green, pink (Exotic) and blue the other kit fills, the same way
K.COLORS = {
	purple = { top = Color3.fromRGB(196, 164, 255), bottom = Color3.fromRGB(110, 62, 210) }, -- (round 2: the bottom keeps ~2/3 of the top's light)
	gold = { top = Color3.fromRGB(255, 233, 150), bottom = Color3.fromRGB(206, 140, 34) },
	green = { top = Color3.fromRGB(150, 240, 172), bottom = Color3.fromRGB(28, 142, 76) },
	pink = { top = Color3.fromRGB(255, 168, 190), bottom = Color3.fromRGB(196, 46, 92) },
	blue = { top = Color3.fromRGB(168, 210, 255), bottom = Color3.fromRGB(40, 102, 214) },
	light = { top = Color3.fromRGB(250, 250, 255), bottom = Color3.fromRGB(206, 204, 220) },
} :: { [string]: { top: Color3, bottom: Color3 } }

-- the panels: a cool charcoal (the kit's #1A1B24, a touch cooler), a little lighter at the top; see-through 0.2 (was
-- about 0.05: "a little more transparent", the owner; round 2 critics: more than that and the floor tints the panel)
K.PANEL_TOP = Color3.fromRGB(44, 42, 58)
K.PANEL_BOTTOM = Color3.fromRGB(22, 20, 30)
K.PANEL_T = 0.2
K.EDGE = Color3.fromRGB(181, 138, 255) -- (a panel's faint rim: the kit's lavender)
K.EDGE_T = 0.78
K.GLOSS_T = 0.62 -- (the top strip's see-through: a crisp strip along the top edge, round 2)

local function clear(o: Instance, name: string)
	local old = o:FindFirstChild(name)
	if old then old:Destroy() end
end
local function apply(o: Instance, props: { [string]: any }?)
	if props then for k, v in props do if k ~= "alpha" and k ~= "gloss" then (o :: any)[k] = v end end end
end

-- the top highlight band: a white strip over the top third, fading down, the box's own corners
function K.gloss(o: GuiObject, strength: number?)
	clear(o, "KitGloss")
	local g = Instance.new("Frame")
	g.Name = "KitGloss"
	g.BackgroundColor3 = Color3.new(1, 1, 1)
	g.BorderSizePixel = 0
	g.Size = UDim2.new(1, 0, 0.16, 0)
	g.ZIndex = o.ZIndex
	local c = o:FindFirstChildOfClass("UICorner")
	if c then (c:Clone()).Parent = g end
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
