--!strict
-- THE SIGHTS STRIP (12 Dec 2026; the owner approved it, through main): each gun picks how it aims, IRON, RED DOT or HOLO,
-- the same zoom for all, the better ones unlocked by that gun's own weapon mastery level (never sold for Robux).
-- guns-remodel owns the sights themselves (the data, the models, the equip and the server's check); this module is only
-- the loadout's SIGHTS strip and the SIGHT round button's picture. LoadoutUI builds it (that script is at Luau's
-- 200-local limit) and LoadoutFrame lays it out as the skins / wraps / hats strips: the same panel, title, row and arrows.
-- with no sights data in the place it builds nothing, and the loadout keeps its five buttons.
--   src(): the one place that reads the sights data. until guns-remodel's module is in the place, only a Studio test
--   stands in for it: the StarterPlayer attribute SightTest = true (set in Edit before Play, cleared before a save)
--   gives every gun and pistol the three at levels 0 / 5 / 15 and keeps the pick on this client
local Players = game:GetService("Players")
local StarterPlayer = game:GetService("StarterPlayer")
local me = Players.LocalPlayer

local M = {}

export type Sight = { id: string, name: string, level: number }
type Source = {
	list: (wid: string) -> { Sight }?, -- (nil: this weapon takes no sight)
	worn: (wid: string) -> string,
	equip: (wid: string, id: string) -> (),
	model: (wid: string, id: string) -> Model?, -- (the sight to show on its card, or nil: a drawn sight picture)
	changed: (cb: () -> ()) -> (),
}

local function stub(Roster: any): Source
	local picked: { [string]: string } = {}
	local cbs: { () -> () } = {}
	local LIST: { Sight } = { { id = "iron", name = "Iron", level = 0 }, { id = "reddot", name = "Red Dot", level = 5 }, { id = "holo", name = "Holo", level = 15 } }
	return {
		list = function(wid: string): { Sight }?
			local e = Roster.byId[wid]
			if not e or not (e.slot == "primary" or e.slot == "secondary") then return nil end
			return LIST
		end,
		worn = function(wid: string): string return picked[wid] or "iron" end,
		equip = function(wid: string, id: string)
			picked[wid] = id
			for _, f in cbs do task.spawn(f) end
		end,
		model = function(): Model? return nil end,
		changed = function(cb: () -> ()) table.insert(cbs, cb) end,
	}
end

local function src(Roster: any): Source?
	if StarterPlayer:GetAttribute("SightTest") == true then return stub(Roster) end
	return nil
end

-- a sight's picture, drawn when there's no model for it: what you see through it, on a dark lens
local INK, STEEL, RED = Color3.fromRGB(26, 27, 31), Color3.fromRGB(70, 72, 80), Color3.fromRGB(255, 52, 46)
local function box(parent: Instance, name: string, color: Color3, pos: UDim2, size: UDim2, z: number, round: number?): Frame
	local f = Instance.new("Frame")
	f.Name = name; f.BackgroundColor3 = color; f.BorderSizePixel = 0
	f.AnchorPoint = Vector2.new(0.5, 0.5); f.Position = pos; f.Size = size; f.ZIndex = z
	if round then
		local c = Instance.new("UICorner"); c.CornerRadius = UDim.new(round, 0); c.Parent = f
	end
	f.Parent = parent
	return f
end
local function ring(f: GuiObject, color: Color3, thick: number)
	local s = Instance.new("UIStroke")
	s.Color = color; s.Thickness = thick; s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.Parent = f
end
function M.draw(parent: Instance, id: string, z: number)
	local holder = Instance.new("Frame")
	holder.Name = "SightPic"; holder.BackgroundTransparency = 1; holder.Size = UDim2.fromScale(1, 1); holder.ZIndex = z
	local ar = Instance.new("UIAspectRatioConstraint"); ar.AspectRatio = 1; ar.Parent = holder
	holder.AnchorPoint = Vector2.new(0.5, 0.5); holder.Position = UDim2.fromScale(0.5, 0.5)
	holder.Parent = parent
	if id == "iron" then
		-- (the rear notch and the front post, from behind)
		box(holder, "RearL", INK, UDim2.fromScale(0.29, 0.6), UDim2.fromScale(0.3, 0.34), z, 0.12)
		box(holder, "RearR", INK, UDim2.fromScale(0.71, 0.6), UDim2.fromScale(0.3, 0.34), z, 0.12)
		box(holder, "Base", INK, UDim2.fromScale(0.5, 0.72), UDim2.fromScale(0.72, 0.1), z, 0.2)
		box(holder, "Post", STEEL, UDim2.fromScale(0.5, 0.52), UDim2.fromScale(0.08, 0.3), z + 1, 0.3)
		for _, n in { "RearL", "RearR", "Base" } do ring(holder:FindFirstChild(n) :: Frame, Color3.new(1, 1, 1), 1.5) end
	elseif id == "reddot" then
		-- (a round tube, a dot in its glass)
		local lens = box(holder, "Lens", Color3.fromRGB(46, 58, 66), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(0.7, 0.7), z, 0.5)
		ring(lens, INK, 6)
		box(holder, "Dot", RED, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(0.1, 0.1), z + 1, 0.5)
	else
		-- (a square window, a ring round the dot)
		local lens = box(holder, "Lens", Color3.fromRGB(46, 58, 66), UDim2.fromScale(0.5, 0.52), UDim2.fromScale(0.82, 0.62), z, 0.1)
		ring(lens, INK, 6)
		local o = box(holder, "Ring", RED, UDim2.fromScale(0.5, 0.52), UDim2.fromScale(0.34, 0.34), z + 1, 0.5)
		o.BackgroundTransparency = 1; ring(o, RED, 2.5)
		box(holder, "Dot", RED, UDim2.fromScale(0.5, 0.52), UDim2.fromScale(0.06, 0.06), z + 1, 0.5)
	end
end

-- the strip. ctx: LoadoutUI's own pieces (its panel, label, viewport, arrows, locks and fonts). nil: no sights data
function M.build(ctx: any): any
	local Roster = ctx.Roster
	local S = src(Roster)
	if not S then return nil end
	local News, T = ctx.News, ctx.T
	local holder, body = ctx.panel(ctx.stage, UDim2.fromOffset(64, 852), UDim2.fromOffset(1792, 188))
	holder.Name = "Sights"; holder.Visible = false
	local title = ctx.label(body, "SIGHTS", 18, UDim2.fromOffset(20, 12), UDim2.fromOffset(110, 26), ctx.TEXT)
	title.FontFace = ctx.FONT_TITLE
	local val = ctx.label(body, "", 16, UDim2.fromOffset(130, 12), UDim2.fromOffset(520, 26), ctx.TEXT)
	val.FontFace = ctx.FONT_BOLD; val.RichText = true; val.TextWrapped = false
	local row = Instance.new("ScrollingFrame")
	row.BackgroundTransparency = 1; row.BorderSizePixel = 0; row.Position = UDim2.fromOffset(12, 48); row.Size = UDim2.new(1, -24, 0, 136)
	row.CanvasSize = UDim2.new(); row.AutomaticCanvasSize = Enum.AutomaticSize.X; row.ScrollingDirection = Enum.ScrollingDirection.X
	row.ScrollBarThickness = 0; row.ZIndex = 3; row.Parent = body
	local lay = Instance.new("UIListLayout")
	lay.FillDirection = Enum.FillDirection.Horizontal; lay.Padding = UDim.new(0, 8); lay.SortOrder = Enum.SortOrder.LayoutOrder; lay.Parent = row
	local pad = Instance.new("UIPadding"); pad.PaddingLeft = UDim.new(0, 6); pad.PaddingRight = UDim.new(0, 12); pad.Parent = row
	ctx.arrows(row, body)
	local none = ctx.label(body, "", 16, UDim2.fromOffset(12, 48), UDim2.new(1, -24, 0, 132), ctx.GREY, Enum.TextXAlignment.Center)
	none.BackgroundColor3 = ctx.PANEL; none.BackgroundTransparency = 0; none.ZIndex = 10; none.Visible = false; none.Active = true

	type Card = { s: Sight, chip: TextButton, st: UIStroke, tick: TextLabel, lock: Frame, holder: Frame }
	local cards: { Card } = {}
	local builtFor = ""
	local COLOR = { iron = "grey", reddot = "blue", holo = "epic" }
	local function levelOf(wid: string): number
		local ok, lv = pcall(function() return News.MW.levelOf(News.MW.xpOf(me, wid)) end)
		return if ok and type(lv) == "number" then lv else 1
	end
	local function picture(parent: Instance, wid: string, id: string, z: number)
		local m = S.model(wid, id)
		if m then
			local vp, cam = ctx.viewport(parent, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = z, Ambient = Color3.fromRGB(170, 173, 182) })
			cam.FieldOfView = 30
			local _, sz = m:GetBoundingBox()
			local r = math.max(sz.Magnitude / 2, 0.2)
			m:PivotTo(CFrame.new())
			m.Parent = vp
			cam.CFrame = CFrame.lookAt(Vector3.new(-r * 1.6, r * 0.9, -r * 2.4), Vector3.zero)
		else
			M.draw(parent, id, z)
		end
	end
	local onPick: (string) -> () = function() end
	local function rebuild(wid: string, list: { Sight })
		for _, c in cards do c.holder:Destroy() end
		table.clear(cards)
		local CW = 106 -- (the hats' and skins' near-square tiles)
		for i, s in list do
			local h = Instance.new("Frame")
			h.BackgroundTransparency = 1; h.Size = UDim2.fromOffset(CW, 120); h.LayoutOrder = i; h.ZIndex = 4; h.Parent = row
			local chip = Instance.new("TextButton")
			chip.Text = ""; chip.AutoButtonColor = false; chip.BorderSizePixel = 0; chip.Size = UDim2.fromOffset(CW, 112); chip.ZIndex = 5
			chip:SetAttribute("SightId", s.id) -- (the header pill's icon)
			chip.Parent = h
			local cr = Instance.new("UICorner"); cr.CornerRadius = UDim.new(0, 8); cr.Parent = chip
			local st = T.edge(chip, nil, 0.8)
			News.KS.tile(chip, COLOR[s.id] or "grey")
			local pic = Instance.new("Frame")
			pic.Name = "Pic"; pic.BackgroundTransparency = 1; pic.AnchorPoint = Vector2.new(0.5, 0)
			pic.Position = UDim2.new(0.5, 0, 0, 8); pic.Size = UDim2.new(0.72, 0, 1, -40); pic.ZIndex = 6; pic.Parent = chip
			picture(pic, wid, s.id, 6)
			local tick = ctx.label(chip, "\u{2713}", 20, UDim2.fromOffset(2, 0), UDim2.fromOffset(22, 22), ctx.WHITE, Enum.TextXAlignment.Center)
			tick.ZIndex = 7; tick.Visible = false; tick.TextStrokeColor3 = Color3.new(0, 0, 0); tick.TextStrokeTransparency = 0.3
			local nm = ctx.label(chip, s.name, 16, UDim2.new(0, 3, 1, -27), UDim2.new(1, -6, 0, 31), ctx.TEXT, Enum.TextXAlignment.Center)
			nm.Name = "TileName"; nm.ZIndex = 10
			News.KS.tileName(nm, 18)
			local lk = ctx.lockOver(chip, 8)
			chip.MouseButton1Click:Connect(function() onPick(s.id) end)
			table.insert(cards, { s = s, chip = chip, st = st, tick = tick, lock = lk, holder = h })
		end
		builtFor = wid
	end

	local strip = { holder = holder }
	local focus: any = nil
	function strip.refresh(e: any)
		focus = e
		if not e then return end
		local list = S.list(e.id)
		none.Visible = list == nil or not e.live
		none.Text = if e.slot == "melee" then "Melee weapons don't take a sight." elseif e.slot == "utility" then "Items don't take a sight." else "No sights for this weapon yet."
		if not list then
			val.Text = ""
			return
		end
		if builtFor ~= e.id then rebuild(e.id, list) end
		local worn = S.worn(e.id)
		local lv = levelOf(e.id)
		local tr = ctx.trying()
		local shown: Sight? = nil
		for _, c in cards do
			local on = c.s.id == worn
			if on then shown = c.s end
			c.tick.Visible = on
			local locked = lv < c.s.level
			c.lock.Visible = locked
			ctx.lockLook(c.lock)
			local g = c.lock:FindFirstChild("Glyph") :: TextLabel?
			if g and locked and not tr then
				-- (the weapon level that unlocks it top left, the padlock kept top right, as the mastery camos)
				g.Text = string.format("LV %d", c.s.level); g.FontFace = ctx.FONT_BOLD; g.TextSize = 17
				g.Size = UDim2.fromOffset(64, 22); g.Position = UDim2.fromOffset(5, 3); g.TextXAlignment = Enum.TextXAlignment.Left
				local pl = c.lock:FindFirstChild("Padlock") :: GuiObject?
				if pl then pl.Visible = true end
			end
			c.st.Color = ctx.WHITE
			c.st.Transparency = if on then 0 else 0.86
			c.st.Thickness = if on then 3 else 1
		end
		local first = list[1]
		local s = shown or first
		val.Text = s.name
		if News.pill then News.pill("sights", s.name, if s == first then nil else "free", s.name .. " sight", s.id) end
	end
	onPick = function(id: string)
		local e = focus
		if not (e and e.live) then return end
		local list = S.list(e.id)
		if not list then return end
		for _, s in list do
			if s.id == id then
				if levelOf(e.id) < s.level and not ctx.trying() then ctx.play("error"); return end
				ctx.play("click")
				S.equip(e.id, id)
				break
			end
		end
		strip.refresh(e)
		ctx.refresh()
	end
	S.changed(function() if focus then strip.refresh(focus) end end)

	-- the SIGHT round button's picture: the worn sight (a key, so the frame redraws it only when it changes)
	function strip.key(e: any): string
		if not e then return "" end
		local list = S.list(e.id)
		return if list then e.id .. "|" .. S.worn(e.id) else "none"
	end
	function strip.thumb(parent: Instance, e: any)
		for _, d in parent:GetChildren() do d:Destroy() end
		local list = e and S.list(e.id)
		picture(parent, if e then e.id else "", if list then S.worn(e.id) else "iron", 9)
	end
	function strip.has(e: any): boolean
		return e ~= nil and e.live == true and S.list(e.id) ~= nil
	end
	return strip
end

return M
