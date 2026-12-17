--!strict
-- THE SIGHTS STRIP (12 Dec 2026; the owner approved it, through main): each gun picks how it aims, IRON, RED DOT or HOLO,
-- the same zoom for all, the better ones unlocked by that gun's own weapon mastery level (never sold for Robux).
-- guns-remodel owns the sights themselves (the data, the models, the equip and the server's check); this module is only
-- the loadout's SIGHTS strip and the SIGHT round button's picture. LoadoutUI builds it (that script is at Luau's
-- 200-local limit) and LoadoutFrame lays it out as the skins / wraps / hats strips: the same panel, title, row and arrows.
-- with no sights data in the place it builds nothing, and the loadout keeps its five buttons.
--   src(): the one place that reads the sights data: guns-remodel's ReplicatedStorage.Jankfire.GunOptics (list, worn,
--   unlocked, fit; the worn ones in the player attribute "Sights", "ar=reddot;smg=holo"; the pick is LoadoutUI's
--   ask("sight", gunId, sightId), the server checks the level). a Studio test stands in while GunOptics isn't there:
--   the StarterPlayer attribute SightTest = true (set in Edit before Play, cleared before a save) gives every gun and
--   pistol the three at levels 0 / 5 / 15 and keeps the pick on this client
local Players = game:GetService("Players")
local StarterPlayer = game:GetService("StarterPlayer")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local me = Players.LocalPlayer

local M = {}

export type Sight = { id: string, name: string, level: number }
type Source = {
	list: (wid: string) -> { Sight }?, -- (nil: this weapon takes no sight)
	worn: (wid: string) -> string, -- (the pick, as saved)
	shows: (wid: string) -> string, -- (what the gun wears: the pick, or iron on a skin with no place for one)
	equip: (wid: string, id: string) -> (boolean, string?),
	unlocked: (wid: string, id: string, level: number) -> boolean?, -- (nil: compare the levels here)
	fits: (wid: string, id: string) -> boolean, -- (its optic can go on that gun in its worn skin: a model to show)
	fitsBase: (wid: string, id: string) -> boolean, -- (its optic goes on that gun's base skin)
	fit: (m: Model, wid: string, id: string) -> (), -- (puts the sight on a built gun; iron leaves it as it is)
	real: boolean, -- (false: the Studio stub, no models: drawn pictures)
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
		shows = function(wid: string): string return picked[wid] or "iron" end,
		equip = function(wid: string, id: string): (boolean, string?)
			picked[wid] = id
			for _, f in cbs do task.spawn(f) end
			return true, nil
		end,
		unlocked = function(): boolean? return nil end,
		fits = function(): boolean return false end,
		fitsBase = function(): boolean return false end,
		fit = function() end,
		real = false,
		changed = function(cb: () -> ()) table.insert(cbs, cb) end,
	}
end

-- (GunOptics is a sibling of Roster in ReplicatedStorage.Jankfire; on a slow join the client can get here before it has
-- arrived, so a game that isn't loaded yet waits for it, at most 4 s. once loaded, it's there or it isn't)
local function optics(): any?
	local J = ReplicatedStorage:FindFirstChild("Jankfire")
	if not J then return nil end
	local m = J:FindFirstChild("GunOptics")
	if not m and not game:IsLoaded() then
		local t0 = os.clock()
		while not game:IsLoaded() and os.clock() - t0 < 4 do task.wait(0.1) end
		m = J:FindFirstChild("GunOptics")
	end
	if not (m and m:IsA("ModuleScript")) then return nil end
	local ok, O = pcall(require, m)
	if not ok then warn("[jankfire] LoadoutSights: GunOptics: " .. tostring(O)); return nil end
	return if type(O) == "table" then O else nil
end

local function src(Roster: any, ask: (...any) -> (boolean, string?), skinOf: (string) -> string): Source?
	local O = optics()
	if O and type(O.list) == "function" then
		return {
			list = function(wid: string): { Sight }?
				local ok, l = pcall(O.list, wid)
				return if ok and type(l) == "table" and #l > 0 then l else nil
			end,
			worn = function(wid: string): string -- (the pick: the Sights attribute, "ar=reddot;smg=holo")
				local a = me:GetAttribute("Sights")
				if type(a) == "string" then
					for w, id in string.gmatch(a, "([%w_]+)=([%w_]+)") do
						if w == wid then
							local ok, v = pcall(O.valid, wid, id)
							return if ok and v == true then id else "iron"
						end
					end
				end
				return "iron"
			end,
			shows = function(wid: string): string -- (in the skin it's worn in: a skin with no place for one reads iron)
				local ok, id = pcall(O.worn, me, wid, skinOf(wid))
				return if ok and type(id) == "string" then id else "iron"
			end,
			equip = function(wid: string, id: string): (boolean, string?) return ask("sight", wid, id) end,
			unlocked = function(wid: string, id: string, level: number): boolean?
				-- (owns: that gun's mastery, or everything open for the owner and Studio tests, UnlockAll; as the server checks)
				local f = if type(O.owns) == "function" then O.owns else nil
				local ok, r
				if f then ok, r = pcall(f, me, wid, id) elseif type(O.unlocked) == "function" then ok, r = pcall(O.unlocked, wid, id, level) end
				return if ok and type(r) == "boolean" then r else nil
			end,
			fits = function(wid: string, id: string): boolean
				if type(O.fits) ~= "function" then return false end
				local ok, r = pcall(O.fits, wid, id, skinOf(wid))
				return ok and r == true
			end,
			fitsBase = function(wid: string, id: string): boolean
				if type(O.fits) ~= "function" then return false end
				local ok, r = pcall(O.fits, wid, id, nil)
				return ok and r == true
			end,
			fit = function(m: Model, wid: string, id: string)
				if type(O.fit) == "function" then pcall(O.fit, m, wid, id) end
			end,
			real = true,
			changed = function(cb: () -> ()) me:GetAttributeChangedSignal("Sights"):Connect(cb) end,
		}
	end
	if StarterPlayer:GetAttribute("SightTest") == true then return stub(Roster) end
	return nil
end

-- a sight's picture, drawn when there's no model for it: what you see through it, on a dark lens
local INK, RED = Color3.fromRGB(26, 27, 31), Color3.fromRGB(255, 52, 46)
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
		-- (the rear notch, one dark shape, and the front post standing in it, white, its top level with the notch's:
		-- 12 Dec, two outlined boxes read as a pair of windows)
		box(holder, "RearL", INK, UDim2.fromScale(0.27, 0.56), UDim2.fromScale(0.34, 0.3), z, 0.1)
		box(holder, "RearR", INK, UDim2.fromScale(0.73, 0.56), UDim2.fromScale(0.34, 0.3), z, 0.1)
		box(holder, "Base", INK, UDim2.fromScale(0.5, 0.73), UDim2.fromScale(0.8, 0.12), z, 0.25)
		ring(box(holder, "Post", Color3.new(1, 1, 1), UDim2.fromScale(0.5, 0.57), UDim2.fromScale(0.07, 0.3), z + 1, 0.3), INK, 1.5)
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

-- the strip. ctx: LoadoutUI's own pieces (its panel, label, viewport, arrows, locks, ask and fonts). nil: no sights data
function M.build(ctx: any): any
	local Roster = ctx.Roster
	local S = src(Roster, ctx.ask, ctx.skinOf)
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

	type Card = { s: Sight, chip: TextButton, st: UIStroke, tick: TextLabel, lock: Frame, dim: Frame, holder: Frame }
	local cards: { Card } = {}
	local builtFor = ""
	local COLOR = { iron = "grey", reddot = "blue", holo = "epic" }
	local function levelOf(wid: string): number
		local ok, lv = pcall(function() return News.MW.levelOf(News.MW.xpOf(me, wid)) end)
		return if ok and type(lv) == "number" then lv else 1
	end
	local function locked(wid: string, s: Sight, lv: number): boolean
		local u = S.unlocked(wid, s.id, lv) -- (GunOptics keeps the levels; the list's level is only for the LV tag)
		if u ~= nil then return not u end
		return lv < s.level
	end

	-- a card's picture: the gun with that sight on, close on the sight (the gun as worn: its skin and wrap). iron has no
	-- part of its own, so it is framed where the sights sit, as found by fitting a red dot to a spare copy
	local function boxOf(parts: { BasePart }): (Vector3, Vector3)
		local lo, hi = Vector3.one * math.huge, -Vector3.one * math.huge
		for _, p in parts do
			local h = p.Size / 2
			for _, c in { Vector3.new(1, 1, 1), Vector3.new(1, 1, -1), Vector3.new(1, -1, 1), Vector3.new(1, -1, -1), Vector3.new(-1, 1, 1), Vector3.new(-1, 1, -1), Vector3.new(-1, -1, 1), Vector3.new(-1, -1, -1) } do
				local w = p.CFrame:PointToWorldSpace(h * c)
				lo = lo:Min(w); hi = hi:Max(w)
			end
		end
		return (lo + hi) / 2, hi - lo
	end
	local function build(wid: string, id: string): (Model?, { BasePart })
		local skin = ctx.skinOf(wid)
		-- (the owner's private look, PrivateLooks, has its own model: passed on as LoadoutUI's previewModel does)
		local look = News.privateLooks and News.privateLooks.model(skin)
		local ok, m = pcall(ctx.WeaponModels.build, wid, 3, if skin ~= "default" then skin else nil, nil, look)
		if not ok or not m then return nil, {} end
		local before: { [Instance]: boolean } = {}
		for _, d in m:GetDescendants() do before[d] = true end
		if id ~= "iron" then S.fit(m, wid, id) end
		local added: { BasePart }, own: { BasePart } = {}, {}
		for _, d in m:GetDescendants() do
			if d:IsA("BasePart") then
				d.Anchored = true; d.CastShadow = false
				if not before[d] and d.Transparency < 0.99 then -- (not GunOptics' hidden anchors)
					table.insert(added, d)
					if string.sub(d.Name, 1, 6) == "optic_" then table.insert(own, d) end
				end
			end
		end
		-- (framed on the optic alone: its mount runs along the rail and pulled the shot down onto the receiver)
		return m, if #own > 0 then own else added
	end
	local spot: { [string]: { c: Vector3, s: Vector3 } } = {} -- (per gun and skin: where its sight sits, in the model's own space)
	local function spotOf(wid: string, m: Model, added: { BasePart }): (Vector3?, Vector3?)
		local key = wid .. "|" .. ctx.skinOf(wid)
		local pv = if m.PrimaryPart then m.PrimaryPart.CFrame else m:GetPivot()
		if #added > 0 then
			local c, sz = boxOf(added)
			spot[key] = { c = pv:PointToObjectSpace(c), s = sz }
		elseif not spot[key] then
			local list = S.list(wid)
			local other = nil
			for _, s in list or {} do if s.id ~= "iron" then other = s.id; break end end
			if other then
				local m2, a2 = build(wid, other)
				if m2 then
					if #a2 > 0 then
						local c, sz = boxOf(a2)
						local pv2 = if m2.PrimaryPart then m2.PrimaryPart.CFrame else m2:GetPivot()
						spot[key] = { c = pv2:PointToObjectSpace(c), s = sz }
					end
					m2:Destroy()
				end
			end
		end
		local sp = spot[key]
		if not sp then return nil, nil end
		return pv:PointToWorldSpace(sp.c), sp.s
	end
	local function closeup(parent: Instance, wid: string, id: string, z: number): boolean
		local m, added = build(wid, id)
		if not m then return false end
		local c, sz = spotOf(wid, m, added)
		if not c or not sz then m:Destroy(); return false end
		local w, md = ctx.wrapOf(wid)
		pcall(ctx.WeaponModels.wrap, m, w, md)
		local vp, cam = ctx.viewport(parent, { Name = "SightPic", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = z,
			Ambient = Color3.fromRGB(196, 198, 206), LightColor = Color3.new(1, 1, 1) })
		cam.FieldOfView = 30
		m.Parent = vp
		-- (from behind (the eye's side: a gun's muzzle is its -Z) and to the side, a little above: the sight's shape and its
		-- window, some of the gun under it)
		local pv = if m.PrimaryPart then m.PrimaryPart.CFrame else m:GetPivot()
		local dir = (pv.RightVector * 0.6 + pv.UpVector * 0.45 + pv.LookVector * -1).Unit
		local dist = math.max(sz.Magnitude, 0.3) * 2.1
		cam.CFrame = CFrame.lookAt(c + dir * dist, c)
		return true
	end
	-- (models only when every optic that gun offers can go on in its skin; else every card drawn, never a mix)
	local function models(wid: string): boolean
		if not (S.real and ctx.WeaponModels) then return false end
		local list = S.list(wid)
		if not list then return false end
		for _, s in list do if s.id ~= "iron" and not S.fits(wid, s.id) then return false end end
		return true
	end
	local function picture(parent: Instance, wid: string, id: string, z: number)
		if models(wid) then
			local ok, done = pcall(closeup, parent, wid, id, z)
			if ok and done then return end
			for _, d in parent:GetChildren() do d:Destroy() end
		end
		M.draw(parent, id, z)
	end

	local hover: string? = nil
	local onPick: (string) -> () = function() end
	-- (the tiles show the gun as worn, so a new skin or wrap redraws them; and a skin with no place for an optic)
	local function keyOf(wid: string): string
		return wid .. "|" .. ctx.skinOf(wid) .. "|" .. table.concat({ ctx.wrapOf(wid) }, "/")
	end
	local function skinIrons(wid: string, id: string): boolean
		return id ~= "iron" and S.fitsBase(wid, id) and not S.fits(wid, id)
	end
	local function rebuild(wid: string, list: { Sight })
		for _, c in cards do c.holder:Destroy() end
		table.clear(cards)
		hover = nil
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
			local m3 = models(wid)
			pic.Position = UDim2.new(0.5, 0, 0, 6); pic.Size = UDim2.new(if m3 then 1 else 0.72, if m3 then -8 else 0, 1, -36); pic.ZIndex = 6; pic.Parent = chip
			picture(pic, wid, s.id, 6)
			local tick = ctx.label(chip, "\u{2713}", 20, UDim2.fromOffset(2, 0), UDim2.fromOffset(22, 22), ctx.WHITE, Enum.TextXAlignment.Center)
			tick.ZIndex = 7; tick.Visible = false; tick.TextStrokeColor3 = Color3.new(0, 0, 0); tick.TextStrokeTransparency = 0.3
			local nm = ctx.label(chip, s.name, 16, UDim2.new(0, 3, 1, -27), UDim2.new(1, -6, 0, 31), ctx.TEXT, Enum.TextXAlignment.Center)
			nm.Name = "TileName"; nm.ZIndex = 10
			News.KS.tileName(nm, 18)
			local lk = ctx.lockOver(chip, 8)
			-- (greyed while the worn skin can't take this optic: that skin keeps its irons. no padlock: nothing to unlock)
			local dim = Instance.new("Frame")
			dim.Name = "SkinIrons"; dim.BackgroundColor3 = Color3.new(0, 0, 0); dim.BackgroundTransparency = 0.28; dim.BorderSizePixel = 0
			dim.Size = UDim2.fromScale(1, 1); dim.ZIndex = 8; dim.Visible = false; dim.Parent = chip
			local dc = Instance.new("UICorner"); dc.CornerRadius = UDim.new(0, 8); dc.Parent = dim
			-- (under the pointer, or a controller's pick: tried on the big gun; click to put it on)
			local function try(on: boolean)
				if on then hover = s.id elseif hover == s.id then hover = nil else return end
				ctx.refresh()
			end
			chip.MouseEnter:Connect(function() try(true) end)
			chip.MouseLeave:Connect(function() try(false) end)
			chip.SelectionGained:Connect(function() try(true) end)
			chip.SelectionLost:Connect(function() try(false) end)
			chip.MouseButton1Click:Connect(function() onPick(s.id) end)
			table.insert(cards, { s = s, chip = chip, st = st, tick = tick, lock = lk, dim = dim, holder = h })
		end
		builtFor = keyOf(wid)
	end

	local strip = { holder = holder }
	local focus: any = nil
	function strip.refresh(e: any)
		focus = e
		if not e then return end
		local list = S.list(e.id)
		none.Visible = list == nil or not e.live
		none.Text = if e.slot == "melee" then "Melee weapons don't take a sight." elseif e.slot == "utility" then "Items don't take a sight." else "This weapon keeps its own sights."
		if not list then
			val.Text = ""
			return
		end
		if builtFor ~= keyOf(e.id) then rebuild(e.id, list) end
		local worn = S.worn(e.id)
		local lv = levelOf(e.id)
		local tr = ctx.trying()
		local wornS: Sight? = nil
		local hoverS: Sight? = nil
		local irons = false
		for _, c in cards do
			local on = c.s.id == worn
			local blocked = skinIrons(e.id, c.s.id)
			c.dim.Visible = blocked
			irons = irons or blocked
			if on then wornS = c.s end
			if c.s.id == hover then hoverS = c.s end
			c.tick.Visible = on
			local shut = locked(e.id, c.s, lv)
			c.lock.Visible = shut
			ctx.lockLook(c.lock)
			local g = c.lock:FindFirstChild("Glyph") :: TextLabel?
			if g and shut and not tr then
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
		local s = hoverS or (if wornS and skinIrons(e.id, wornS.id) then first else wornS) or first -- (what the gun shows)
		local note = if irons then "(irons only on this skin)" elseif hoverS and hoverS ~= wornS then "(trying it on)" else nil
		val.Text = s.name .. (if note then '  <font color="#9ca2ac">' .. note .. "</font>" else "")
		-- (the pill's line is what shows under the header: the frame hides this strip's own val label)
		if News.pill then News.pill("sights", s.name, if s == first then nil else "free", if irons then "Irons only on this skin" else s.name .. " sight", s.id) end
	end
	onPick = function(id: string)
		local e = focus
		if not (e and e.live) then return end
		local list = S.list(e.id)
		if not list then return end
		for _, s in list do
			if s.id == id then
				if s.id == S.worn(e.id) then return end
				if skinIrons(e.id, s.id) then
					ctx.play("empty")
					ctx.say("This skin keeps its iron sights.", ctx.RED)
					return
				end
				if locked(e.id, s, levelOf(e.id)) and not ctx.trying() then
					ctx.play("empty")
					ctx.say(string.format("%s unlocks at %s mastery level %d.", s.name, e.name, s.level), ctx.RED)
					return
				end
				local ok, why = S.equip(e.id, id)
				if ok then ctx.play("click") else ctx.play("empty"); ctx.say(why or "couldn't equip it.", ctx.RED) end
				break
			end
		end
		strip.refresh(e)
		ctx.refresh()
	end
	S.changed(function() if focus then strip.refresh(focus) end; ctx.refresh() end)

	-- for LoadoutUI's gun pictures (previewModel): the sight to show on a gun (the one being tried, else the worn one),
	-- the worn one alone (cache keys), and putting it on a built gun
	function strip.shownFor(wid: string): string?
		if not S.list(wid) then return nil end
		if hover and focus and focus.id == wid and holder.Visible then return hover end
		return S.worn(wid)
	end
	function strip.wornOf(wid: string): string
		return if S.list(wid) then S.worn(wid) else ""
	end
	function strip.fit(m: Model, wid: string, id: string?)
		if id and id ~= "" and id ~= "iron" then S.fit(m, wid, id) end
	end
	-- the SIGHT round button's picture: the worn sight (a key, so the frame redraws it only when it changes)
	function strip.key(e: any): string
		if not e then return "" end
		local list = S.list(e.id)
		return if list then e.id .. "|" .. S.shows(e.id) .. "|" .. ctx.skinOf(e.id) .. "|" .. table.concat({ ctx.wrapOf(e.id) }, "/") else "none"
	end
	function strip.thumb(parent: Instance, e: any)
		for _, d in parent:GetChildren() do d:Destroy() end
		local list = e and S.list(e.id)
		-- (a model fills the circle: a close-up has no outline to break out with; a drawn sight sits inside it)
		if parent:IsA("GuiObject") then parent.Size = if e and models(e.id) then UDim2.fromScale(0.92, 0.92) else UDim2.fromScale(0.62, 0.62) end
		picture(parent, if e then e.id else "", if list then S.shows(e.id) else "iron", 9)
	end
	function strip.has(e: any): boolean
		return e ~= nil and e.live == true and S.list(e.id) ~= nil
	end
	return strip
end

return M
