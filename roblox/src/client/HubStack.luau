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
-- THE HOUSE's column (3 Dec 2026, the owner: "instead of the menu being at the bottom make it unfold and be vertical
-- above the menu button, the open/close closes it"): in HOUSE HUNT's lobby the dock's buttons stand in a column straight
-- up from the Menu button, PLAY nearest it, each word to its right. a phone: two columns of four, smaller, so the top
-- stays under the chat; the HOUSE HUNT hotbar (bottom centre) is never reached. sizes in design pixels; placed from the
-- Menu button's place on screen each frame in the lobby (HubStack's Heartbeat), the row again outside it
HubStack.COL_ORDER = { "Play", "Loadout", "Shop", "Quests", "Party", "Hubs", "Profile" }
-- (11 Dec 2026, the owner: "the bottom theres like a spce from a removed icon": with one hub only, HUBS is hidden
-- (HubTravelUI) and the row and THE HOUSE's column close up over it, even gaps; it was behind round 4 till now)
local function oneHub(): boolean
	local rem = game:GetService("ReplicatedStorage"):FindFirstChild("JankfireRemotes")
	local n = rem and rem:GetAttribute("HubCount")
	return type(n) == "number" and n <= 1
end
local function without(list: { string }): { string }
	if not oneHub() then return list end
	local out = {}
	for _, id in list do if id ~= "Hubs" then table.insert(out, id) end end
	return out
end
local function dockOrder(): { string } return without(HubStack.DOCK_ORDER) end
local function colOrder(): { string } return without(HubStack.COL_ORDER) end
local function colDims(): (number, number, number, number, number, number, number)
	-- tile w, h, PLAY's w, h, the gap, rows in a column, a word's width
	if Look.dock() then return 40, 32, 46, 37, 5, 4, 58 end
	return 57, 46, 74, 59, 7, #colOrder(), 92
end
local function dockPos(id: string): UDim2
	-- (centred; every tile's foot `foot` over the screen's bottom, its word under it)
	local tw, th, pw, ph, gap, foot = dims()
	local order = dockOrder()
	local total = (#order - 1) * tw + pw + (#order - 1) * gap
	local x = -total / 2
	for _, n in order do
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

-- THE TUCK'S FLIGHT (3 Dec 2026, the owner: "when you click on menu the icons like have an animated travel to their
-- location like they're getting absorbed and unabsorbed?"; then "coins and tickets don't get absorbed, they're always
-- active unless you hide it in settings" and the column above). Out: each dock button sets off FROM the Menu button at
-- 30% size and flies to its place in the column along a quick arc that bows to the right (0.3 s, a back-out ease that
-- overshoots a touch), growing and fading in, bottom to top 30 ms apart. In: the same path backwards, top first, each
-- one shrinking into the Menu button, which gulps (a quick squash) as they arrive. A recorded whoosh (the place's
-- card_dash). A press mid-flight turns every piece round where it is. What flies is a copy of each button drawn on its
-- own screen; the real ones stay hidden until their copy lands (so a click only works once it's home); nothing runs
-- once they're still. The top bar (coins, tickets) never flies: HubTopBar, its own setting
local TS = game:GetService("TweenService")
local Fly = {
	dir = nil :: string?, -- "out" | "in" while anything flies
	P = {} :: { [GuiObject]: any }, -- per piece: v (0 at the button, 1 home), delay, ghost
	hide = {} :: { [Instance]: boolean }, -- holders kept hidden while their pieces fly
	conn = nil :: RBXScriptConnection?,
	b = nil :: GuiObject?, -- the Menu button
	DUR = 0.3, STAGGER = 0.03, SMALL = 0.3,
	gulpAt = 0,
	seen = {} :: { [Instance]: { Vector2 } }, -- each piece's last on-screen place and size
	col = {} :: { [Instance]: { Vector2 } }, -- each piece's place and size in THE HOUSE's column (screen pixels)
	ids = {} :: { [Instance]: string },
	faces = {} :: { [Instance]: GuiObject },
	mode = {} :: { [Instance]: string },
}
local function backOut(x: number): number
	local c1 = 1.70158 * 0.75
	local c3 = c1 + 1
	return 1 + c3 * (x - 1) ^ 3 + c1 * (x - 1) ^ 2
end
local function scaleAbove(o: Instance, gui: Instance): number
	local k, p = 1, o.Parent
	while p and p ~= gui do
		local s = p:FindFirstChildOfClass("UIScale")
		if s then k *= s.Scale end
		p = p.Parent
	end
	return k
end
-- the dock's pieces, bottom of the column first
local function flyPieces(): { GuiObject }
	local list: { GuiObject } = {}
	for _, b in docked do if b.Parent and b.Parent:IsA("GuiObject") then table.insert(list, b) end end
	local function at(b: GuiObject): number return table.find(HubStack.COL_ORDER, Fly.ids[b] or "") or 99 end
	table.sort(list, function(a, c) return at(a) < at(c) end)
	return list
end
local function ghostOf(o: GuiObject): any
	local gui = o:FindFirstAncestorOfClass("ScreenGui")
	if not gui then return nil end
	local k = scaleAbove(o, gui)
	local abs, at = o.AbsoluteSize, o.AbsolutePosition
	local col, seen = Fly.col[o], Fly.seen[o]
	if col then at, abs = col[1], col[2] -- (the column: worked out, it may never have been seen there)
	elseif (abs.X < 1 or abs.Y < 1) and seen then abs, at = seen[2], seen[1] end -- (hidden: where it was last seen)
	if abs.X < 1 or abs.Y < 1 then return nil end
	local f = Instance.new("Frame")
	f.Name = "TuckFly"; f.BackgroundTransparency = 1; f.AnchorPoint = Vector2.new(0.5, 0.5); f.ZIndex = 50
	f.Size = UDim2.fromOffset(abs.X / k, abs.Y / k)
	local sc = Instance.new("UIScale"); sc.Scale = k; sc.Parent = f
	local c = o:Clone()
	if not c then f:Destroy(); return nil end
	c.AnchorPoint = Vector2.zero; c.Position = UDim2.fromOffset(0, 0); c.Size = UDim2.fromOffset(abs.X / k, abs.Y / k); c.Visible = true
	local fades = {}
	local function add(x: Instance, prop: string)
		local v = (x :: any)[prop]
		if type(v) == "number" and v < 1 then table.insert(fades, { x, prop, v }) end
	end
	local all = c:GetDescendants(); table.insert(all, c)
	for _, d in all do
		if d:IsA("BaseScript") then d:Destroy(); continue end
		if d:IsA("GuiButton") then d.Selectable = false; d.Active = false end
		if d:IsA("ImageLabel") or d:IsA("ImageButton") then add(d, "ImageTransparency") end
		if d:IsA("TextLabel") or d:IsA("TextButton") then add(d, "TextTransparency"); add(d, "TextStrokeTransparency") end
		if d:IsA("UIStroke") then add(d, "Transparency") end
		if d:IsA("GuiObject") then add(d, "BackgroundTransparency") end
		-- (a picture caught mid-hover flies at its own size)
		if d:IsA("GuiObject") and typeof(d:GetAttribute("GrowBase")) == "UDim2" then d.Size = d:GetAttribute("GrowBase") :: UDim2 end
	end
	c.Parent = f
	local gp = (gui :: any).AbsolutePosition :: Vector2
	local home = at + abs / 2 - gp
	f.Position = UDim2.fromOffset(home.X, home.Y)
	f.Parent = gui
	return { f = f, sc = sc, k = k, gui = gui, home = home, fades = fades, alpha = -1 }
end
local function gulp()
	local b = Fly.b
	if not b or os.clock() - Fly.gulpAt < 0.06 then return end
	Fly.gulpAt = os.clock()
	local sc = b:FindFirstChild("Gulp") :: UIScale?
	if not sc then sc = Instance.new("UIScale"); sc.Name = "Gulp"; sc.Parent = b end
	local s = sc :: UIScale
	s.Scale = 0.86
	TS:Create(s, TweenInfo.new(0.22, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
end
local function whoosh(out: boolean)
	pcall(function()
		local Sfx = require(script.Parent:WaitForChild("Sfx", 2) :: ModuleScript) :: any
		Sfx.play("card_dash", nil, if out then 0.4 else 0.34, if out then 1.12 else 0.84)
	end)
end
local function flyStop()
	if Fly.conn then Fly.conn:Disconnect(); Fly.conn = nil end
	for _, st in Fly.P do if st.g then st.g.f:Destroy() end end
	table.clear(Fly.P); table.clear(Fly.hide)
	Fly.dir = nil
end
local function flyStep(dt: number)
	local b = Fly.b
	if not b then flyStop(); return end
	local bc = b.AbsolutePosition + b.AbsoluteSize / 2
	local out = Fly.dir == "out"
	local busy = false
	for o, st in Fly.P do
		local g = st.g
		if not g then continue end
		if st.delay > 0 then st.delay -= dt; busy = true; continue end
		st.v = math.clamp(st.v + (if out then dt else -dt) / Fly.DUR, 0, 1)
		local S = bc - ((g.gui :: any).AbsolutePosition :: Vector2)
		local E = g.home
		local d = E - S
		local len = d.Magnitude
		-- (the arc bows to the right of the way it goes: up the column, out to the right)
		local side = if len > 1 then Vector2.new(-d.Y, d.X) / len else Vector2.zero
		local C = (S + E) / 2 + side * (0.14 * len + 18)
		local u = backOut(st.v)
		local q = 1 - u
		local p = S * (q * q) + C * (2 * q * u) + E * (u * u)
		g.f.Position = UDim2.fromOffset(p.X, p.Y)
		g.sc.Scale = g.k * (Fly.SMALL + (1 - Fly.SMALL) * u)
		local a = math.clamp(st.v / 0.35, 0, 1)
		if a ~= g.alpha then
			g.alpha = a
			for _, fd in g.fades do (fd[1] :: any)[fd[2]] = fd[3] + (1 - fd[3]) * (1 - a) end
		end
		if out and st.v >= 1 then
			-- home: the real ones take over once every piece sharing their holder is home (PLAY and PARTY share one),
			-- the copies waiting in place till then so nothing blinks
			st.landed = true
			local holder = o.Parent
			local all = true
			for o2, st2 in Fly.P do if o2.Parent == holder and st2.g and not st2.landed then all = false end end
			if all and holder then
				for o2, st2 in Fly.P do if o2.Parent == holder and st2.g then st2.g.f:Destroy(); st2.g = nil end end
				Fly.hide[holder] = nil
				if holder:IsA("GuiObject") then holder.Visible = true end
			end
		elseif not out and st.v <= 0 then
			g.f:Destroy(); st.g = nil
			gulp()
		else
			busy = true
		end
	end
	if not busy then flyStop() end
end
-- set it going: "out" (un-tuck) or "in" (tuck); a press mid-flight turns every piece round where it is. each piece
-- keeps v (0 at the button, 1 home) for the whole run, so a turn-round carries on from where it is
local function flyStart(dir: string)
	if Fly.dir == dir then return end
	Fly.dir = dir
	local out = dir == "out"
	local target = if out then 1 else 0
	local list = flyPieces()
	if not out then
		local r = {}
		for i = #list, 1, -1 do table.insert(r, list[i]) end
		list = r
	end
	local n = 0
	for _, o in list do
		local st = Fly.P[o]
		local v = if st then st.v else 1 - target -- (at rest: where the last run left it)
		if v == target then
			if st and st.g then st.g.f:Destroy(); st.g = nil end
			continue
		end
		if st and st.g then
			st.landed = false
			local mid = v > 0 and v < 1
			st.delay = if mid then 0 else n * Fly.STAGGER
			if not mid then n += 1 end
		else
			local g = ghostOf(o)
			if not g then continue end
			st = { v = v, delay = n * Fly.STAGGER, g = g }
			Fly.P[o] = st
			n += 1
			local a = if v > 0 then 1 else 0
			g.alpha = a
			for _, fd in g.fades do (fd[1] :: any)[fd[2]] = fd[3] + (1 - fd[3]) * (1 - a) end
			if v <= 0 then g.f.Position = UDim2.fromOffset(-9999, -9999) end -- (unseen until its turn)
		end
		local holder = o.Parent :: Instance
		Fly.hide[holder] = true
		if holder:IsA("GuiObject") then holder.Visible = false end
	end
	if out then gulp() end
	whoosh(out)
	if not Fly.conn then Fly.conn = game:GetService("RunService").RenderStepped:Connect(flyStep) end
end
-- a dock button in THE HOUSE's column (on) or the row (off): its place worked out from the Menu button's, its word to
-- its right; set only when something changed
local function placeColumn(b: GuiObject, on: boolean)
	local id = Fly.ids[b]
	if not id then return end
	local holder = b.Parent
	local gui = b:FindFirstAncestorOfClass("ScreenGui")
	local tb = Fly.b
	if on and tb and holder and holder:IsA("GuiObject") and gui then
		local k = scaleAbove(b, gui)
		local tw, th, pw, ph, gap, rows, lw = colDims()
		local order = colOrder()
		local idx = table.find(order, id) or 1
		local col, row = (idx - 1) // rows, (idx - 1) % rows
		local mb = tb.AbsolutePosition
		local y = mb.Y - gap * k
		for r = 0, row do
			local id2 = order[col * rows + r + 1]
			y -= (if id2 == "Play" then ph else th) * k
			if r < row then y -= gap * k end
		end
		local x = mb.X + col * (pw + 6 + lw + 10) * k
		local w, h = if id == "Play" then pw else tw, if id == "Play" then ph else th
		Fly.col[b] = { Vector2.new(x, y), Vector2.new(w * k, h * k) }
		local hp = holder.AbsolutePosition
		local pos, sz = UDim2.fromOffset(math.floor((x - hp.X) / k + 0.5), math.floor((y - hp.Y) / k + 0.5)), UDim2.fromOffset(w, h)
		if b.Position ~= pos then b.Position = pos end
		if b.Size ~= sz then b.Size = sz end
	else
		Fly.col[b] = nil
		if Fly.mode[b] ~= "row" then b.Position = dockPos(id); b.Size = dockSize(id) end
	end
	local want = if on and tb then "col" else "row"
	if Fly.mode[b] == want then return end
	Fly.mode[b] = want
	local face = Fly.faces[b] or b
	local w = face:FindFirstChild("Label") :: TextLabel?
	if not w then return end
	if want == "col" then
		local _, _, _, _, _, _, lw = colDims()
		w.AnchorPoint = Vector2.new(0, 0.5); w.Position = UDim2.new(1, 8, 0.5, 0); w.Size = UDim2.fromOffset(lw, 21)
		w.TextXAlignment = Enum.TextXAlignment.Left; w.TextYAlignment = Enum.TextYAlignment.Center
		w.TextSize = if Look.dock() then 12 else 15
	else
		w.AnchorPoint = Vector2.new(0.5, 0); w.Position = UDim2.new(0.5, 0, 1, 1); w.Size = UDim2.new(1.8, 0, 0, 21)
		w.TextXAlignment = Enum.TextXAlignment.Center; w.TextYAlignment = Enum.TextYAlignment.Bottom
		w.TextSize = if id == "Play" then 18 else 14
	end
end

-- THE HOUSE's tuck (3 Dec 2026, the owner: "can you move the level bar to the bottom and have the icons disappear in
-- house hunt, and then have like a toggle to bring that back so it's not so messy"): in HOUSE HUNT's lobby the dock
-- tucks behind one small button at the bottom left (tucked as you arrive); a press unfolds it into the column above
-- (THE TUCK'S FLIGHT), another folds it back. the player attribute HubTuck: true tucked, false out, nil outside the house
-- (a pad's VIEW brings them out, PadNav). the moves, the HOUSE HUNT timer and the top bar aren't touched. the button
-- sits in the dock's own design pixels (Theme.scaled), so it matches the column at any screen size
local function tuckButton(me: Player): ScreenGui
	local T = require(script.Parent:WaitForChild("Theme")) :: any
	local gui = Instance.new("ScreenGui")
	gui.Name = "JankHubTuck"; gui.ResetOnSpawn = false; gui.IgnoreGuiInset = true; gui.DisplayOrder = 6; gui.Enabled = false
	gui.ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets
	local root = T.scaled(gui)
	local small = Look.dock()
	local w, h = if small then 50 else 62, if small then 40 else 50
	local b = Instance.new("ImageButton")
	b.Name = "Tuck"; b.BackgroundTransparency = 1; b.AutoButtonColor = false; b.Image = ""
	-- (its centre on the dock plates' centre line: the dock's feet 38 / 26 over the bottom, plates 61 / 46 tall)
	b.AnchorPoint = Vector2.new(0, 0.5); b.Position = UDim2.new(0, if small then 10 else 24, 1, if small then -(26 + 23) else -(38 + 30)); b.Size = UDim2.fromOffset(w, h)
	b:SetAttribute("HubLook", "dock") -- (in a pad's VIEW row, PadNav)
	b.Parent = root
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
	end
	-- (the owner's hover grow, the press squash and a finger's pop: HubLook.hoverable)
	Look.hoverable(b, { skin, icon }, function(on: boolean) hover = on; look() end)
	Fly.b = b
	local last = me:GetAttribute("HubTuck")
	b.Activated:Connect(function()
		local tuck = me:GetAttribute("HubTuck") ~= true
		flyStart(if tuck then "in" else "out") -- (before the attribute: the real buttons never show a frame early)
		me:SetAttribute("HubTuck", tuck)
	end)
	me:GetAttributeChangedSignal("HubTuck"):Connect(function()
		local v = me:GetAttribute("HubTuck")
		-- (a pad's VIEW sets it too; arriving and leaving the house don't fly: nil to or from a value)
		if type(v) == "boolean" and type(last) == "boolean" and v ~= last and gui.Enabled then flyStart(if v then "in" else "out")
		elseif v == nil then flyStop() end
		last = v
		look()
	end)
	look()
	gui.Parent = me:WaitForChild("PlayerGui")
	return gui
end

local PLAY_ROUND = 0.26 -- (PLAY's plate: its corners' radius, a share of its height)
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
				placeColumn(b, lobby) -- (THE HOUSE: the column over the Menu button)
				local holder = b.Parent
				local show = here and not (holder and Fly.hide[holder]) -- (the tuck's flight: hidden till its copy lands)
				if holder and holder:IsA("GuiObject") and holder.Visible ~= show then holder.Visible = show end
				if show and holder and (holder :: GuiObject).Visible then
					local sv = Fly.seen[b]
					if not sv then sv = {}; Fly.seen[b] = sv end
					sv[1] = b.AbsolutePosition; sv[2] = b.AbsoluteSize
				end
			end
		end)
	end
	local box = sized or face
	table.insert(docked, box)
	Fly.ids[box] = id; Fly.faces[box] = face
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
	-- (the dark plate. PLAY: 11 Dec 2026, the owner: "id rather it look like the youtube button": a rounded red plate,
	-- upright, with the kit's white play triangle; drawn from frames, no logo picture)
	local skin: any
	if isPlay then
		local f = Instance.new("Frame")
		f.Name = "Skin"; f.BorderSizePixel = 0; f.BackgroundColor3 = Color3.new(1, 1, 1); f.ZIndex = z
		f.AnchorPoint = Vector2.new(0.5, 0.5); f.Position = UDim2.fromScale(0.5, 0.5); f.Size = UDim2.fromScale(1, 1)
		local c = Instance.new("UICorner"); c.CornerRadius = UDim.new(PLAY_ROUND, 0); c.Parent = f
		local g = Instance.new("UIGradient"); g.Rotation = 90
		g.Color = ColorSequence.new(Color3.fromRGB(242, 44, 44), Color3.fromRGB(198, 16, 24)); g.Parent = f
		f.Parent = face
		skin = f
	else
		skin = Look.cell(face, "plate", { Name = "Skin", ZIndex = z, ScaleType = Enum.ScaleType.Stretch,
			AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1) })
	end
	if isPlay then
		-- (a pure white triangle, half the plate's height, its point to the right: a CanvasGroup cut by two gradient
		-- edges (above the lower side, below the upper side), the left side the white square's own edge. no picture)
		local icon = Instance.new("Frame")
		icon.Name = "Icon"; icon.BackgroundTransparency = 1; icon.AnchorPoint = Vector2.new(0.5, 0.5)
		icon.Position = UDim2.fromScale(0.5, 0.5); icon.Size = UDim2.fromScale(0.5, 0.5); icon.ZIndex = z + 1
		local tri = Instance.new("Frame")
		tri.Name = "Tri"; tri.BackgroundTransparency = 1; tri.AnchorPoint = Vector2.new(0.5, 0.5)
		tri.Position = UDim2.fromScale(0.5, 0.5); tri.Size = UDim2.fromScale(1, 1); tri.ZIndex = z + 1
		local ar = Instance.new("UIAspectRatioConstraint"); ar.AspectRatio = 1; ar.Parent = tri
		tri.Parent = icon
		-- in the square: (0.097,0), (0.097,1), (0.963,0.5); each cut's box is square and centred on its side's line
		local function step(): NumberSequence
			return NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.492, 1),
				NumberSequenceKeypoint.new(0.508, 0), NumberSequenceKeypoint.new(1, 0) })
		end
		local cg = Instance.new("CanvasGroup")
		cg.Name = "Cut"; cg.BackgroundTransparency = 1; cg.AnchorPoint = Vector2.new(0.5, 0.5)
		cg.Position = UDim2.fromScale(0.53, 0.75); cg.Size = UDim2.fromScale(1.6, 1.6); cg.ZIndex = z + 1
		local g1 = Instance.new("UIGradient"); g1.Rotation = 240; g1.Transparency = step(); g1.Parent = cg
		local fill = Instance.new("Frame")
		fill.Name = "Fill"; fill.BorderSizePixel = 0; fill.BackgroundColor3 = Color3.new(1, 1, 1); fill.AnchorPoint = Vector2.new(0.5, 0.5)
		fill.Position = UDim2.fromScale(0.6356, 0.2656); fill.Size = UDim2.fromScale(0.8125, 0.8125); fill.ZIndex = z + 1
		local g2 = Instance.new("UIGradient"); g2.Rotation = 120; g2.Transparency = step(); g2.Parent = fill
		fill.Parent = cg
		cg.Parent = tri
		icon.Parent = face
	elseif Look.ICON[id] then
		-- (fitted into 70% of the tile each way: the owner scaled them up to their 29 Nov picture, then "Actually make the icons smaller a bit")
		Look.cell(face, Look.ICON[id], { Name = "Icon", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.fromScale(0.66, 0.66), ZIndex = z + 1 }) -- (3 Dec, round 2: inset a step more from the slanted edges)
	end
	local sweepNow: (() -> ())? = nil -- (PLAY: one sweep of its shine at once, on hover)
	if isPlay then
		-- (29 Nov 2026, the owner: "For the play can it have shine go across the button?" a white cut of the plate's own
		-- shape over the plate and its icon, seen only through a narrow slanted band (a UIGradient) that sweeps left to
		-- right every few seconds: the light stays on the plate, never on the glow round it)
		-- (11 Dec: the plate's own rounded shape in white, the band showing through it)
		local shine = Instance.new("Frame")
		shine.Name = "Shine"; shine.BorderSizePixel = 0; shine.BackgroundColor3 = Color3.new(1, 1, 1); shine.ZIndex = z + 2
		shine.AnchorPoint = Vector2.new(0.5, 0.5); shine.Position = UDim2.fromScale(0.5, 0.5); shine.Size = UDim2.fromScale(1, 1)
		local sc = Instance.new("UICorner"); sc.CornerRadius = UDim.new(PLAY_ROUND, 0); sc.Parent = shine
		shine.Parent = face
		local g = Instance.new("UIGradient")
		g.Rotation = 18 -- (the band leans)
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
		local sweeping = false
		local function once()
			if sweeping then return end
			sweeping = true
			g.Offset = Vector2.new(-1, 0)
			local t = TS:Create(g, sweep, { Offset = Vector2.new(1, 0) })
			t:Play(); t.Completed:Wait()
			sweeping = false
		end
		sweepNow = function() task.spawn(once) end
		task.spawn(function()
			task.wait(1)
			while face.Parent do
				if face.Visible and (box.Parent == nil or not box.Parent:IsA("GuiObject") or (box.Parent :: GuiObject).Visible) then once() end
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
	-- lit: the plate and its icon grow ~10% round their centre (3 Dec 2026, the owner: "also when you hover over an icon
	-- for the menu the button gets larger?"; HubLook.hoverable: the pointer, a pad's pick, a finger's pop, a press's
	-- squash), the gloss brighter: the lit plate, or PLAY's shine sweeping at once. not while it's flying (the tuck)
	local icon = face:FindFirstChild("Icon") :: GuiObject?
	local function lit(on: boolean)
		if not isPlay then Look.setCell(skin, if on then "plate_lit" else "plate")
		elseif on and sweepNow then sweepNow() end
	end
	-- (a pad's selection: the plate's own slanted ring, not Roblox's upright box; PLAY's a rounded one round its plate)
	local ring: GuiObject
	if isPlay then
		local r = Instance.new("Frame")
		r.Name = "SelectRing"; r.BackgroundTransparency = 1; r.AnchorPoint = Vector2.new(0.5, 0.5); r.Position = UDim2.fromScale(0.5, 0.5)
		r.Size = UDim2.new(1, 12, 1, 12)
		local rc = Instance.new("UICorner"); rc.CornerRadius = UDim.new(PLAY_ROUND, 0); rc.Parent = r
		local rs = Instance.new("UIStroke"); rs.Color = Color3.new(1, 1, 1); rs.Thickness = 3; rs.Parent = r
		ring = r
	else
		local r = Instance.new("ImageLabel")
		r.Name = "SelectRing"; r.BackgroundTransparency = 1; r.ScaleType = Enum.ScaleType.Stretch
		r.AnchorPoint = Vector2.new(0.5, 0.5); r.Position = UDim2.fromScale(0.5, 0.5); r.Size = UDim2.fromScale(Look.OUTLINE.X, Look.OUTLINE.Y)
		Look.setCell(r, "outline")
		ring = r
	end
	face.SelectionImageObject = ring
	Look.hoverable(face, { skin, icon, face:FindFirstChild("Shine") :: GuiObject? }, lit, function() return not (box.Parent and Fly.hide[box.Parent]) end)
	-- (11 Dec 2026, round 4: the comic tiles, Round4.dockTile; the row placed again when the look or the hub count changes)
	task.defer(function()
		local R4 = require(script.Parent:WaitForChild("Round4")) :: any
		R4.dockTile(face, id)
		if not Fly.r4 then
			Fly.r4 = true
			local function again()
				for _, b in docked do
					local bid = Fly.ids[b]
					if bid and Fly.mode[b] ~= "col" then b.Position = dockPos(bid) end
				end
			end
			R4.changed.Event:Connect(again)
			local rem = game:GetService("ReplicatedStorage"):WaitForChild("JankfireRemotes")
			rem:GetAttributeChangedSignal("HubCount"):Connect(again)
			again()
		end
	end)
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
