--!nonstrict
-- ROUND 4 (11 Dec 2026): the comic look on LOADOUT, the PLAY page, the hub dock, the top bar and the HUD, from the
-- ui-mocks sheets the owner picked from (side-session-notes ui_round4_11dec.jpg; the plan ui-round3-build-plan.md).
-- OFF until the owner flips KitStyle.ROUND4. A Play test turns it on with ReplicatedStorage's attribute UiRound4 = true.
--
-- The rules:
--   colours  INK edges, shadows and words on white; PAPER the picked thing, words on dark and a dark box's 1 px rim;
--            CHAR reading panels; CHAR2 buttons and tiles; RED the screen's one action (DONE, the dock's PLAY, the
--            PLAY word's shadow) and danger on the HUD. No gold, purple or lilac; no gradients, corners or gloss
--   a box    a 3 px ink edge, a hard ink shadow 5 px down-right (8 under a picked picture card)
--   lean     what holds words leans a constant 12 px "/" (buttons, tabs, slot rows, DONE, the team bar); pictures,
--            picture cards and reading panels stay square; the words themselves stay level
--   picked   PAPER fill and INK words; a picked picture card gets a 3 px white frame all round
--   text     the comic face (Rubik Heavy Italic) only on display words at 16 px+ on screen, with an ink edge and a
--            hard ink shadow; smaller labels upright bold caps; sentences Medium in sentence case; 12 px at least on
--            screen, and a caption that can't be is dropped
--
-- How it sits on a screen: the screen draws itself as always, then asks for a pass (Round4.queue). A pass dresses what
-- it finds. Every property it sets goes through own(), which remembers the screen's value: a later pass sees when the
-- screen has set something itself (that value is the screen's now), and whatever a pass stops setting goes back to the
-- screen's value. The boxes are extra Frames (R4_*), never over a thing's words and never in its list layout: inside
-- a plain frame, else in the nearest ancestor that has no layout. They are placed in screen pixels and follow their
-- thing every frame (a sliding panel, a hover grow, a scrolled tile)
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local me = Players.LocalPlayer
local R = {}
local KS = require(script.Parent:WaitForChild("KitStyle"))
local Theme: any = nil
local function theme(): any
	if not Theme then Theme = require(script.Parent:WaitForChild("Theme")) end
	return Theme
end

R.INK = Color3.fromRGB(6, 6, 8)
R.PAPER = Color3.fromRGB(246, 244, 238)
R.CHAR = Color3.fromRGB(31, 31, 31)
R.CHAR2 = Color3.fromRGB(45, 44, 43)
R.RED = Color3.fromRGB(214, 30, 40)
R.GREY = Color3.fromRGB(160, 158, 154)
R.COMIC = Font.new("rbxassetid://12187365977", Enum.FontWeight.Heavy, Enum.FontStyle.Italic)
R.BODY = Font.new("rbxassetid://12187372847", Enum.FontWeight.Medium)
R.BOLD = Font.new("rbxassetid://12187372847", Enum.FontWeight.Bold)
R.LEAN, R.EDGE, R.DROP = 12, 3, 5 -- (screen pixels)
local HIDE = 0.999 -- (a pass hides with this: no screen sets it, so a screen's own 1 still reads as its own)
local WELL = "rbxassetid://109211333559410"
local GLYPHS = { ["‹"] = true, ["›"] = true, ["+"] = true, ["✓"] = true, ["✕"] = true, ["×"] = true, ["-"] = true }
R.changed = Instance.new("BindableEvent") -- (fires true / false when the look goes on or off)

function R.on(): boolean
	return KS.round4 ~= nil and KS.round4() == true
end
-- a phone's screen (or a test's phone box, TouchControls' fake:)
function R.phone(): boolean
	local ok, v = pcall(function() return theme().view() end)
	if not ok or typeof(v) ~= "Vector2" then v = workspace.CurrentCamera.ViewportSize end
	return math.min(v.X, v.Y) < 560
end

-- ---------------------------------------------------------------- small helpers
local function luma(c: Color3): number return 0.2126 * c.R + 0.7152 * c.G + 0.0722 * c.B end
-- a colour that's an accent (purple, gold, amber, green, red, pink), not a grey or a dark
local function accent(c: Color3): boolean
	local h, s, v = c:ToHSV()
	if s < 0.3 or v < 0.3 then return false end
	return (h >= 0.66 and h <= 0.88) or (h >= 0.07 and h <= 0.18) or (h >= 0.24 and h <= 0.45) or h >= 0.95 or h <= 0.02
end
R.accent, R.luma = accent, luma
local function isText(o: Instance): boolean return o:IsA("TextLabel") or o:IsA("TextButton") end
local function ours(o: Instance): boolean return o:GetAttribute("R4") == true end
local function shown(d: Instance, top: Instance?): boolean
	local p: Instance? = d
	while p and p ~= top do
		if p:IsA("GuiObject") then
			if not p.Visible then return false end
		elseif p:IsA("LayerCollector") then
			return p.Enabled
		end
		p = p.Parent
	end
	return true
end
R.shown = shown
-- screen pixels per design pixel at a thing (its UIScale and the like)
local function kOf(d: Instance): number
	local o: Instance? = d
	while o and o:IsA("GuiObject") do
		if o.Size.X.Scale == 0 and o.Size.X.Offset > 0 and o.AbsoluteSize.X > 0 then return o.AbsoluteSize.X / o.Size.X.Offset end
		o = o.Parent
	end
	return 1
end
R.kOf = kOf
local function hasLayout(o: Instance): boolean return o:FindFirstChildWhichIsA("UIGridStyleLayout") ~= nil end
local function zmin(o: Instance): number
	local z = 1
	for _, c in o:GetChildren() do
		if c:IsA("GuiObject") and not ours(c) and c.ZIndex < z then z = c.ZIndex end
	end
	return z
end
local function set(o: Instance, p: string, v: any)
	if (o :: any)[p] ~= v then (o :: any)[p] = v end
end

-- ---------------------------------------------------------------- own: a property set by a pass, the screen's kept
local ORIG: { [Instance]: { [string]: any } } = {}
local MINE: { [Instance]: { [string]: any } } = {}
local SEEN: { [Instance]: { [string]: number } } = {}
local passN = 0
local function own(o: Instance, prop: string, v: any)
	local m = MINE[o]
	if not m then
		m = {}; MINE[o] = m; ORIG[o] = {}; SEEN[o] = {}
	end
	local cur = (o :: any)[prop]
	if m[prop] == nil or cur ~= m[prop] then (ORIG[o] :: any)[prop] = cur end
	if cur ~= v then (o :: any)[prop] = v end
	m[prop] = (o :: any)[prop]; -- (as stored: a float property reads back rounded, 0.999 as 0.99900001)
	(SEEN[o] :: any)[prop] = passN
end
-- the screen's own value of a property (what it is, or was before a pass set it)
local function orig(o: Instance, prop: string): any
	local m = MINE[o]
	if m and m[prop] ~= nil then
		local cur = (o :: any)[prop]
		if cur ~= m[prop] then return cur end
		return (ORIG[o] :: any)[prop]
	end
	return (o :: any)[prop]
end
local function release(o: Instance, prop: string)
	local m = MINE[o]
	if not m or m[prop] == nil then return end
	if (o :: any)[prop] == m[prop] then pcall(function() (o :: any)[prop] = (ORIG[o] :: any)[prop] end) end
	m[prop] = nil;
	(ORIG[o] :: any)[prop] = nil;
	(SEEN[o] :: any)[prop] = nil
end
R.own, R.orig = own, orig
-- shown as the screen has it (what a pass hid itself still counts as shown)
local function shownO(d: Instance, top: Instance?): boolean
	local p: Instance? = d
	while p and p ~= top do
		if p:IsA("GuiObject") then
			if not orig(p, "Visible") then return false end
		elseif p:IsA("LayerCollector") then
			return p.Enabled
		end
		p = p.Parent
	end
	return true
end

-- ---------------------------------------------------------------- the boxes
-- a box item: a Frame (the middle rect) and, leaning, a triangle each side (a hard UIGradient step on the true
-- diagonal: UiKit.tri's angle fixed, atan2(w, h))
local STEP = NumberSequence.new({
	NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.5, 1), NumberSequenceKeypoint.new(0.502, 0), NumberSequenceKeypoint.new(1, 0),
})
local function mkItem(parent: Instance, z: number, color: Color3, lean: boolean, name: string): any
	local f = Instance.new("Frame")
	f.Name = "R4_" .. name; f.BackgroundTransparency = 1; f.BorderSizePixel = 0; f.ZIndex = z; f:SetAttribute("R4", true)
	local c = Instance.new("Frame")
	c.Name = "C"; c.BorderSizePixel = 0; c.BackgroundColor3 = color; c.Size = UDim2.fromScale(1, 1); c.ZIndex = z; c:SetAttribute("R4", true); c.Parent = f
	local it: any = { f = f, c = c }
	if lean then
		for _, side in { "l", "r" } do
			local t = Instance.new("Frame")
			t.Name = side; t.BorderSizePixel = 0; t.BackgroundColor3 = color; t.ZIndex = z; t:SetAttribute("R4", true)
			local g = Instance.new("UIGradient"); g.Transparency = STEP; g.Parent = t
			t.Parent = f
			it[side] = t
		end
	end
	f.Parent = parent
	return it
end
local function paint(it: any, col: Color3)
	it.c.BackgroundColor3 = col
	if it.l then it.l.BackgroundColor3 = col; it.r.BackgroundColor3 = col end
end
-- an absolute rect as Position/Size inside `a` (a frame with no padding: the boxes' own holder)
local function toLocal(a: GuiBase2d, x: number, y: number, w: number, h: number): (UDim2, UDim2)
	local AP, AS = a.AbsolutePosition, a.AbsoluteSize
	local cw, ch = math.max(1, AS.X), math.max(1, AS.Y)
	return UDim2.fromScale((x - AP.X) / cw, (y - AP.Y) / ch), UDim2.fromScale(w / cw, h / ch)
end
-- the nearest ancestor with no list, no auto size and no scrolling, its child on the way down, and a scroller passed
local function anchorOf(host: Instance): (Instance?, GuiObject, ScrollingFrame?)
	local c: GuiObject, a: Instance? = host :: GuiObject, host.Parent
	local sc: ScrollingFrame? = nil
	while a and a:IsA("GuiObject") and (hasLayout(a) or a.AutomaticSize ~= Enum.AutomaticSize.None or a:IsA("ScrollingFrame")) do
		if a:IsA("ScrollingFrame") then sc = a end
		c, a = a, a.Parent
	end
	return a, c, sc
end
-- where a thing's boxes go: inside it when it's a plain frame, else beside it one level up; a holder Frame there (the
-- whole of its parent, under everything else of the thing)
local DECO: { [GuiObject]: any } = {}
local function holderFor(d: GuiObject): (Frame?, ScrollingFrame?, number)
	local gui = d:FindFirstAncestorWhichIsA("LayerCollector")
	local global = gui ~= nil and (gui :: any).ZIndexBehavior == Enum.ZIndexBehavior.Global
	local parent: Instance?, z: number, clip: ScrollingFrame? = d, 0, nil
	if hasLayout(d) or d.AutomaticSize ~= Enum.AutomaticSize.None or d.ClipsDescendants or (isText(d) and orig(d, "Text") ~= "") then
		local a, c, sc = anchorOf(d)
		if not (a and a:IsA("GuiBase2d")) then return nil, nil, 0 end
		parent, z, clip = a, c.ZIndex - 1, sc
	else
		z = zmin(d) - 1
	end
	if global then z = d.ZIndex - 1 end
	local h = Instance.new("Frame")
	h.Name = "R4_holder"; h.BackgroundTransparency = 1; h.BorderSizePixel = 0; h.Size = UDim2.fromScale(1, 1); h.ZIndex = z
	h:SetAttribute("R4", true)
	h.Parent = parent
	return h, clip, if global then d.ZIndex - 7 else 0 -- (a Global screen: every item's z counts on its own)
end
local function dropDeco(d: GuiObject)
	local rec = DECO[d]
	if not rec then return end
	DECO[d] = nil
	if rec.holder then rec.holder:Destroy() end
end
R.drop = dropDeco
-- place a thing's boxes where it is now (hidden while it is)
local function place(host: GuiObject, rec: any)
	local P, S = host.AbsolutePosition, host.AbsoluteSize
	local vis = S.X >= 1 and S.Y >= 1 and (rec.holder.Parent == host or shown(host))
	if vis and rec.clip then
		local cp, cs = rec.clip.AbsolutePosition, rec.clip.AbsoluteSize
		if P.X < cp.X - 6 or P.Y < cp.Y - 6 or P.X + S.X > cp.X + cs.X + 6 or P.Y + S.Y > cp.Y + cs.Y + 6 then vis = false end
	end
	rec.lp, rec.ls, rec.lv = P, S, vis
	if rec.holder.Visible ~= vis then rec.holder.Visible = vis end
	if not vis then return end
	for _, e in rec.items do
		local f = e.it.f
		local x, y, w, h, base
		if e.rect then x, y, w, h, base = e.rect() else
			x, y, w, h, base = P.X + e.dx - e.grow, P.Y + e.dy - e.grow, S.X + 2 * e.grow, S.Y + 2 * e.grow, S.Y
		end
		if not x or w < 1 or h < 1 then set(f, "Visible", false); continue end
		local pos, size = toLocal(rec.holder, x, y, w, h)
		set(f, "Position", pos); set(f, "Size", size); set(f, "Visible", true)
		if e.rot then set(f, "Rotation", e.rot(h)) end
		if e.it.l then
			local lean = (e.lean or 0) * h / math.max(1, base or h)
			local lw = lean / w
			set(e.it.l, "Position", UDim2.fromScale(-lw, 0)); set(e.it.l, "Size", UDim2.fromScale(lw, 1))
			set(e.it.r, "Position", UDim2.fromScale(1, 0)); set(e.it.r, "Size", UDim2.fromScale(lw, 1))
			local a = math.deg(math.atan2(lean, h))
			set(e.it.l:FindFirstChildOfClass("UIGradient") :: UIGradient, "Rotation", a)
			set(e.it.r:FindFirstChildOfClass("UIGradient") :: UIGradient, "Rotation", -(180 - a))
		end
	end
end
-- a thing's own look off: its background, border edge, gloss, cut corner, rounding, soft well, gradient fill
local function strip(d: GuiObject)
	own(d, "BackgroundTransparency", HIDE)
	for _, c in d:GetChildren() do
		if ours(c) then continue end
		if c:IsA("UIStroke") and c.ApplyStrokeMode == Enum.ApplyStrokeMode.Border then own(c, "Transparency", HIDE)
		elseif c:IsA("UICorner") then own(c, "CornerRadius", UDim.new(0, 0))
		elseif c:IsA("UIGradient") and c.Name == "KitFill" then own(c, "Enabled", false)
		elseif (c.Name == "KitGloss" or c.Name == "Cut" or c.Name == "KitWell") and c:IsA("GuiObject") then own(c, "Visible", false)
		elseif c:IsA("ImageLabel") and c.Image == WELL then own(c, "Visible", false) end
	end
end
R.strip = strip
-- dress a thing: kind "press" (leans), "read" (square), "flat" (a fill only, inside another box). frame: a picked
-- picture card's white frame (px). Kept as it is when nothing about it changed
local function dress(d: GuiObject, kind: string, fill: Color3, frame: number?, opt: any?)
	strip(d)
	local fr = frame or 0
	local lean = if kind == "press" then R.LEAN else 0
	local key = kind .. fill:ToHex() .. fr
	local rec = DECO[d]
	if rec and rec.key == key and rec.holder.Parent then rec.n = passN; return rec end
	dropDeco(d)
	local holder, clip, zb = holderFor(d)
	if not holder then return nil end
	rec = { key = key, holder = holder, clip = clip, items = {}, n = passN, kind = kind, fill = fill }
	local function add(zk: number, col: Color3, grow: number, dx: number, dy: number, name: string)
		local it = mkItem(holder, zb + zk, col, lean > 0, name)
		table.insert(rec.items, { it = it, dx = dx, dy = dy, grow = grow, lean = lean, name = name })
		return it
	end
	if kind ~= "flat" then
		local drop = if fr > 0 then 8 else R.DROP
		if not (opt and opt.noShadow) then add(1, R.INK, fr, drop, drop, "shadow") end
		add(2, R.INK, fr + R.EDGE, 0, 0, "ink")
		if fill ~= R.PAPER and fill ~= R.RED then
			add(3, R.PAPER, fr, 0, 0, "rim")
			rec.face = add(4, fill, fr - 1, 0, 0, "face")
		else
			rec.face = add(4, if fr > 0 then R.PAPER else fill, fr, 0, 0, "face")
		end
	else
		rec.face = add(4, fill, 0, 0, 0, "face")
	end
	DECO[d] = rec
	place(d, rec)
	-- (a pressable thing lights a step on hover: the face only)
	if kind == "press" and d:IsA("GuiButton") and not d:GetAttribute("R4Hover") then
		d:SetAttribute("R4Hover", true)
		d.MouseEnter:Connect(function()
			local r = DECO[d]
			if r and r.face and r.kind == "press" then paint(r.face, r.fill:Lerp(Color3.new(1, 1, 1), if r.fill == R.PAPER then 0 else 0.12)) end
		end)
		d.MouseLeave:Connect(function()
			local r = DECO[d]
			if r and r.face then paint(r.face, r.fill) end
		end)
	end
	return rec
end
R.dress = dress
-- a box drawn from a rect function (screen pixels): a joined bar over several things, its dividers
local function custom(host: GuiObject, key: string, build: (add: any) -> ())
	local rec = DECO[host]
	if rec and rec.key == key and rec.holder.Parent then rec.n = passN; return rec end
	dropDeco(host)
	local holder, clip, zb = holderFor(host)
	if not holder then return nil end
	rec = { key = key, holder = holder, clip = clip, items = {}, n = passN, kind = "custom", fill = R.CHAR2 }
	build(function(zk: number, col: Color3, lean: number, rect: () -> (number?, number, number, number, number), name: string, rot: ((number) -> number)?)
		local it = mkItem(holder, zb + zk, col, lean > 0, name)
		table.insert(rec.items, { it = it, rect = rect, lean = lean, rot = rot, name = name })
		return it
	end)
	DECO[host] = rec
	place(host, rec)
	return rec
end

-- every frame: the boxes follow their things (only the ones that moved or showed / hid)
local function follow()
	for host, rec in DECO do
		if not host.Parent or not rec.holder.Parent then dropDeco(host); continue end
		local P, S = host.AbsolutePosition, host.AbsoluteSize
		local vis = rec.holder.Parent == host or shown(host)
		local moved = P ~= rec.lp or S ~= rec.ls or vis ~= rec.lv
		if not moved and rec.clip then moved = rec.clip.AbsolutePosition ~= rec.cp; rec.cp = rec.clip.AbsolutePosition end
		if not moved and rec.items[1] and rec.items[1].rect then moved = true end -- (a joined bar: its pieces move on their own)
		if moved then place(host, rec) end
	end
end

-- ---------------------------------------------------------------- words
-- the comic face on a display word: a shadow and a face over the word (the word itself hidden), both with an ink edge
local function comicOn(t: TextLabel, eff: number, k: number)
	own(t, "TextTransparency", HIDE)
	for _, c in t:GetChildren() do
		if c:IsA("UIStroke") and not ours(c) then own(c, "Transparency", HIDE) end
	end
	local tt = orig(t, "TextTransparency")
	local col = orig(t, "TextColor3")
	if luma(col) < 0.35 then col = R.PAPER end
	local px = math.clamp(math.floor(eff * 0.11 + 0.5), 2, 6) / k
	for i, kind in { "shadow", "face" } do
		local m = t:FindFirstChild("R4_" .. kind) :: TextLabel?
		if not m then
			local n = Instance.new("TextLabel")
			n.Name = "R4_" .. kind; n.BackgroundTransparency = 1; n.BorderSizePixel = 0; n.FontFace = R.COMIC; n.Size = UDim2.fromScale(1, 1)
			n:SetAttribute("R4", true)
			local s = Instance.new("UIStroke"); s.Color = R.INK; s.LineJoinMode = Enum.LineJoinMode.Round; s:SetAttribute("R4", true); s.Parent = n
			n.Parent = t
			m = n
		end
		local l = m :: TextLabel
		set(l, "Text", t.Text); set(l, "RichText", t.RichText); set(l, "TextScaled", t.TextScaled); set(l, "TextSize", t.TextSize)
		set(l, "TextWrapped", t.TextWrapped); set(l, "TextXAlignment", t.TextXAlignment); set(l, "TextYAlignment", t.TextYAlignment)
		set(l, "TextTruncate", t.TextTruncate); set(l, "LineHeight", t.LineHeight)
		set(l, "Position", if kind == "shadow" then UDim2.fromOffset(px, px) else UDim2.new())
		set(l, "TextColor3", if kind == "shadow" then R.INK else col)
		set(l, "TextTransparency", tt); set(l, "ZIndex", t.ZIndex + i); set(l, "Visible", true)
		local s = l:FindFirstChildOfClass("UIStroke")
		if s then set(s, "Thickness", if eff < 22 then 1.5 else math.clamp(math.floor(eff * 0.09 + 0.5), 2, 3)); set(s, "Enabled", true) end
	end
end
local function comicOff(t: Instance)
	for _, c in t:GetChildren() do
		if c.Name == "R4_face" or c.Name == "R4_shadow" then c:Destroy() end
	end
end
-- a word's size on screen
local function eff(t: TextLabel): number
	return if t.TextScaled then t.AbsoluteSize.Y * 0.8 else t.TextSize * kOf(t)
end
-- what kind of words: "comic" (a display word at 16 px+), "caps" (a label) or "body" (a sentence)
local BIGFONT = { Extended = true, Oswald = true, Montserrat = true }
local function bigFont(t: TextLabel): boolean
	local b = t:GetAttribute("R4Big")
	if b == nil then
		local fam = orig(t, "FontFace").Family
		b = false
		for w in BIGFONT do if string.find(fam, w, 1, true) then b = true end end
		t:SetAttribute("R4Big", b)
	end
	return b == true or orig(t, "TextSize") >= 22
end
local function sentence(s: string): boolean
	local words = select(2, s:gsub("%S+", ""))
	local lower = s:find("%l") ~= nil
	return s:find("%. ") ~= nil or s:sub(-1) == "." or (words >= 4 and lower) or (words >= 3 and s:find(",") ~= nil)
end
R.sentence = sentence
-- the text rule over a screen
local function textPass(root: Instance, skip: { [Instance]: boolean }?)
	for _, d in root:GetDescendants() do
		if not isText(d) or ours(d) or (skip and skip[d]) then continue end
		local t = d :: TextLabel
		if t.Text == "" or GLYPHS[t.Text] or orig(t, "TextTransparency") >= 0.99 or not shown(t, root) then comicOff(t); continue end
		local k = kOf(t)
		local e = eff(t)
		local s = t.Text
		if bigFont(t) and e >= 16 and not sentence(s) then
			comicOn(t, e, k)
		else
			comicOff(t)
			if sentence(s) then
				own(t, "FontFace", R.BODY)
				if not s:find("%l") and not t.RichText then own(t, "Text", s:sub(1, 1) .. string.lower(s:sub(2))) end
			else
				own(t, "FontFace", R.BOLD)
				-- (words of two letters or more upper case; lone unit letters, 10/s and 300 m, stay)
				if not t.RichText then
					local up = s:gsub("%a%a+", string.upper)
					if up ~= s then own(t, "Text", up) end
				end
			end
		end
	end
end
R.textPass = textPass
-- captions under 11 px on screen: dropped (the extras) or raised to 12 px (moving up, a 2 px gap over what's under)
local function captions(root: Instance, drops: { string })
	for _, d in root:GetDescendants() do
		if not isText(d) or ours(d) then continue end
		local t = d :: TextLabel
		if t.Text == "" or not shown(t.Parent :: Instance, root) or orig(t, "TextTransparency") >= 0.99 or not orig(t, "Visible") then continue end
		local k = kOf(t)
		local e = if orig(t, "TextScaled") then t.AbsoluteSize.Y * 0.8 else orig(t, "TextSize") * k
		if e >= 11 then continue end
		local low = string.lower(t.Text)
		local drop = false
		for _, p in drops do if low:find(p) then drop = true; break end end
		if drop then own(t, "Visible", false); continue end
		local ts = math.ceil(12 / k)
		if orig(t, "TextScaled") then own(t, "TextScaled", false); own(t, "TextWrapped", true) end
		own(t, "TextSize", ts)
		local sz, pos = orig(t, "Size"), orig(t, "Position")
		if sz.Y.Scale == 0 and sz.Y.Offset < ts * 1.2 then
			local grow = math.ceil(ts * 1.2) - sz.Y.Offset
			own(t, "Size", UDim2.new(sz.X, UDim.new(0, sz.Y.Offset + grow)))
			own(t, "Position", pos - UDim2.fromOffset(0, grow + 2))
		end
	end
end
R.captions = captions
-- picked: ink words on the white
local function inkWords(root: Instance)
	local list = root:GetDescendants()
	table.insert(list, root)
	for _, t in list do
		if not isText(t) then continue end
		if t.Name == "R4_face" then set(t, "TextColor3", R.INK); local s = t:FindFirstChildOfClass("UIStroke"); if s then set(s, "Enabled", false) end
		elseif t.Name == "R4_shadow" then set(t, "Visible", false)
		elseif not ours(t) and orig(t, "TextTransparency") < 0.99 then
			own(t, "TextColor3", R.INK)
			for _, c in t:GetChildren() do if c:IsA("UIStroke") and not ours(c) then own(c, "Transparency", HIDE) end end
		end
	end
end
R.inkWords = inkWords

-- ---------------------------------------------------------------- the shape rule over a screen
local function fillOf(d: GuiObject): Color3
	local kf = d:FindFirstChild("KitFill")
	if kf and kf:IsA("UIGradient") then
		local k = kf.Color.Keypoints
		return k[1].Value:Lerp(k[#k].Value, 0.5)
	end
	return orig(d, "BackgroundColor3")
end
local function outlined(d: Instance): boolean
	for _, c in d:GetChildren() do
		if c:IsA("UIStroke") and not ours(c) and c.Enabled and c.ApplyStrokeMode == Enum.ApplyStrokeMode.Border and orig(c, "Transparency") < 0.85 and c.Thickness >= 1 then return true end
	end
	return false
end
-- a picked thing's own sign: a 1.5 px+ accent edge
local function accentEdge(d: Instance): boolean
	for _, c in d:GetChildren() do
		if c:IsA("UIStroke") and not ours(c) and c.Enabled and c.ApplyStrokeMode == Enum.ApplyStrokeMode.Border and orig(c, "Transparency") < 0.85 and c.Thickness >= 1.5 and accent(c.Color) then return true end
	end
	return false
end
-- opts: skip (things left alone), dark (names never picked), noBars, read (names kept square)
local SKIPNAME = { Tri = true, Cut = true, KitGloss = true, Fade = true, BundlesRow = true, Flash = true, Floor = true, Sky = true }
function R.shapes(root: Instance, opts: any?): { [GuiObject]: boolean }
	local o = opts or {}
	local vp = workspace.CurrentCamera.ViewportSize
	local sel: { [Instance]: boolean } = {}
	local done: { [GuiObject]: boolean } = {}
	local all = root:GetDescendants()
	-- thin accent bars (tab underlines, card bands, slivers) go; their box counts as picked
	if not o.noBars then
		for _, d in all do
			if (d:IsA("Frame") or d:IsA("ImageLabel")) and not ours(d) and shown(d, root) and not d:FindFirstAncestorWhichIsA("ScrollingFrame") then
				local s = d.AbsoluteSize
				if s.Y <= 6 or s.X <= 6 then
					local f = d:IsA("Frame") and orig(d, "BackgroundTransparency") < 0.9 and accent(d.BackgroundColor3)
					local im = d:IsA("ImageLabel") and orig(d, "ImageTransparency") < 0.9 and accent((d :: ImageLabel).ImageColor3)
					if f or im then
						own(d, if f then "BackgroundTransparency" else "ImageTransparency", HIDE)
						if d.Parent then sel[d.Parent] = true end
					end
				end
			end
		end
	end
	for _, d in all do
		if (d:IsA("Frame") or d:IsA("TextButton")) and not ours(d) and accentEdge(d) then sel[d] = true end
	end
	local holders: { [GuiObject]: GuiObject } = {}
	for _, d in all do
		if not (d:IsA("Frame") or d:IsA("TextButton")) or ours(d) or (o.skip and o.skip[d]) or SKIPNAME[d.Name] or not shown(d, root) then continue end
		local g = d :: GuiObject
		local par = g.Parent
		if par and par:IsA("GuiObject") and par:FindFirstChild("Tri") and not (o.skip and o.skip[par]) then holders[par] = g; continue end
		local bt = orig(g, "BackgroundTransparency")
		local p, s = g.AbsolutePosition, g.AbsoluteSize
		local ol = outlined(g)
		if not ((bt <= 0.2 or ol) and s.X >= 26 and s.Y >= 14 and s.Y < vp.Y * 0.8 and s.X < vp.X * 0.9 and p.Y + s.Y <= vp.Y + 2 and p.X + s.X <= vp.X + 2
			and p.X >= -2 and p.Y >= -60 and not (par and par:IsA("ScrollingFrame") and s.Y > (par :: GuiObject).AbsoluteSize.Y + 4)) then
			if DECO[g] and DECO[g].kind ~= "custom" then dropDeco(g) end
			continue
		end
		local f0 = fillOf(g)
		local inside: GuiObject? = nil
		local q = g.Parent
		while q and q ~= root do
			if q:IsA("GuiObject") and done[q] then inside = q; break end
			q = q.Parent
		end
		local dark = o.dark and o.dark[g.Name]
		local picked = not dark and (sel[g] == true or (par ~= nil and sel[par] == true) or (bt <= 0.2 and (accent(f0) or luma(f0) > 0.75)))
		local pic = false
		for _, c in g:GetChildren() do
			if (c:IsA("ImageLabel") or c:IsA("ViewportFrame")) and not ours(c) and c.AbsoluteSize.X * c.AbsoluteSize.Y > s.X * s.Y * 0.35 then pic = true end
			if sel[c] and c:IsA("GuiObject") and c.AbsoluteSize.Y < s.Y * 0.6 then picked = picked or not dark end
		end
		local kind
		if inside and not g:IsA("TextButton") and not ol then kind = "flat"
		elseif g:IsA("TextButton") and not pic and not (s.X / s.Y < 2.6 and s.Y >= 55) and not (o.read and o.read[g.Name]) then kind = "press"
		else kind = "read" end
		local fill = if picked then R.PAPER
			elseif inside and DECO[inside] and DECO[inside].fill == R.PAPER and not dark then R.PAPER
			elseif kind == "read" and not ol and luma(f0) > 0.3 and not accent(f0) then f0
			elseif kind == "read" then R.CHAR else R.CHAR2
		dress(g, kind, fill, if pic and fill == R.PAPER then 3 else nil)
		done[g] = true
		if fill == R.PAPER then inkWords(g) end
	end
	-- small accent squares and pictures: charcoal / white
	for _, d in all do
		if d:IsA("GuiObject") and not ours(d) and shown(d, root) and d.AbsoluteSize.X <= 32 and d.AbsoluteSize.Y <= 32 then
			if d:IsA("Frame") and orig(d, "BackgroundTransparency") < 0.9 and accent(orig(d, "BackgroundColor3")) and d.AbsoluteSize.Y > 6 and d.AbsoluteSize.X > 6 and d.Name ~= "New" then
				own(d, "BackgroundColor3", R.CHAR2); own(d, "BackgroundTransparency", 0)
			end
			if (d:IsA("ImageLabel") or d:IsA("ImageButton")) and accent(orig(d, "ImageColor3")) then own(d, "ImageColor3", R.PAPER) end
		end
	end
	-- the skew buttons (DONE, EQUIP, the rail tabs): the same lean, ink edge, shadow; the screen's action red
	for holder, face in holders do
		local f0 = fillOf(face)
		local picked = sel[face] == true or sel[holder] == true
		local fill = if picked then R.PAPER elseif accent(f0) then R.RED elseif luma(f0) > 0.75 then R.PAPER else R.CHAR2
		own(face, "BackgroundTransparency", HIDE)
		for _, c in face:GetChildren() do
			if ours(c) then continue end
			if c:IsA("UICorner") then own(c, "CornerRadius", UDim.new(0, 0))
			elseif c.Name == "KitGloss" and c:IsA("GuiObject") then own(c, "Visible", false)
			elseif c:IsA("UIGradient") and c.Name == "KitFill" then own(c, "Enabled", false)
			elseif c:IsA("UIStroke") and c.ApplyStrokeMode == Enum.ApplyStrokeMode.Border then own(c, "Transparency", HIDE) end
		end
		for _, t in holder:GetChildren() do
			if t.Name == "Tri" and t:IsA("GuiObject") then own(t, "Visible", false) end
		end
		local rec = dress(holder, "press", fill)
		if rec and face:IsA("GuiButton") and not face:GetAttribute("R4Hover") then
			face:SetAttribute("R4Hover", true)
			face.MouseEnter:Connect(function() local r = DECO[holder]; if r and r.face and r.fill ~= R.PAPER then paint(r.face, r.fill:Lerp(Color3.new(1, 1, 1), 0.12)) end end)
			face.MouseLeave:Connect(function() local r = DECO[holder]; if r and r.face then paint(r.face, r.fill) end end)
		end
		if fill == R.PAPER then inkWords(face) end
		done[holder] = true
	end
	return done
end

-- a row of choices (the team size, the HUD's weapons) as ONE leaning bar: charcoal, slanted ink dividers, the picked
-- one a white segment
function R.bar(row: GuiObject, chips: { GuiObject }, isLit: (GuiObject) -> boolean)
	if #chips == 0 then return end
	table.sort(chips, function(x, y) return x.AbsolutePosition.X < y.AbsolutePosition.X end)
	strip(row)
	local lay = row:FindFirstChildWhichIsA("UIListLayout")
	if lay then own(lay, "Padding", UDim.new(0, 0)) end
	local lit: GuiObject? = nil
	for _, c in chips do
		strip(c)
		if isLit(c) and not lit then lit = c end
		local list = c:GetDescendants(); table.insert(list, c)
		for _, t in list do
			if isText(t) and not ours(t) then
				own(t, "FontFace", R.BOLD)
				own(t, "TextColor3", if c == lit then R.INK else R.PAPER)
				for _, s in t:GetChildren() do if s:IsA("UIStroke") and not ours(s) then own(s, "Transparency", HIDE) end end
			end
		end
	end
	local n = #chips
	local function span(): (number?, number, number, number, number)
		local first, last = chips[1], chips[n]
		if not first.Parent then return nil, 0, 0, 0, 0 end
		local y0, h = first.AbsolutePosition.Y, first.AbsoluteSize.Y
		for _, c in chips do y0 = math.min(y0, c.AbsolutePosition.Y); h = math.max(h, c.AbsoluteSize.Y) end
		local x0, x1 = first.AbsolutePosition.X, last.AbsolutePosition.X + last.AbsoluteSize.X
		return x0, y0, x1 - x0, h, h
	end
	local key = "bar" .. n .. (if lit then lit.Name else "-")
	custom(row, key, function(add)
		add(1, R.INK, R.LEAN, function() local x, y, w, h, b = span(); if not x then return nil, 0, 0, 0, 0 end; return x + R.DROP, y + R.DROP, w, h, b end, "shadow")
		add(2, R.INK, R.LEAN, function() local x, y, w, h, b = span(); if not x then return nil, 0, 0, 0, 0 end; return x - R.EDGE, y - R.EDGE, w + 2 * R.EDGE, h + 2 * R.EDGE, b end, "ink")
		add(3, R.PAPER, R.LEAN, function() return span() end, "rim")
		add(4, R.CHAR2, R.LEAN, function() local x, y, w, h, b = span(); if not x then return nil, 0, 0, 0, 0 end; return x + 1, y + 1, w - 2, h - 2, b end, "face")
		if lit then
			local L = lit
			add(5, R.PAPER, R.LEAN, function()
				local x, y, _, h, b = span()
				if not x or not L.Parent then return nil, 0, 0, 0, 0 end
				return L.AbsolutePosition.X + R.LEAN / 2, y, L.AbsoluteSize.X - R.LEAN, h, b
			end, "lit")
		end
		for i = 1, n - 1 do
			local a, b2 = chips[i], chips[i + 1]
			add(6, R.INK, 0, function()
				local _, y, _, h = span()
				if not a.Parent or not b2.Parent then return nil, 0, 0, 0, 0 end
				local xb = (a.AbsolutePosition.X + a.AbsoluteSize.X + b2.AbsolutePosition.X) / 2
				return xb - 1, y - 1, R.EDGE, h + 2, h
			end, "div", function(h: number) return math.deg(math.atan2(R.LEAN, h)) end)
		end
	end)
end

-- ---------------------------------------------------------------- passes: queued after a screen draws
local WATCH: { [string]: { root: Instance?, fn: (Instance) -> (), busy: boolean, again: boolean } } = {}
local started = false
local function sweep(root: Instance)
	for o, seen in SEEN do
		if not o.Parent then MINE[o] = nil; ORIG[o] = nil; SEEN[o] = nil; continue end
		if o == root or o:IsDescendantOf(root) then
			for prop, n in seen do if n ~= passN then release(o, prop) end end
		end
	end
	for host, rec in DECO do
		if (host == root or host:IsDescendantOf(root)) and rec.n ~= passN then dropDeco(host) end
	end
end
-- everything a pass did on a root, undone
local function undress(root: Instance)
	passN += 1
	sweep(root)
	for _, d in root:GetDescendants() do
		if d.Name == "R4_face" or d.Name == "R4_shadow" or d.Name == "R4_tag" or d.Name == "R4_holder" or d.Name == "R4_extra" then d:Destroy() end
	end
end
R.undress = undress
local function run(name: string)
	local w = WATCH[name]
	if not w or not w.root or not w.root.Parent then return end
	if w.busy then w.again = true; return end
	w.busy = true
	task.spawn(function()
		repeat
			w.again = false
			RunService.Heartbeat:Wait() -- (the screen's layout settles first)
			local root = w.root
			if root and root.Parent and R.on() then
				passN += 1
				local ok, err = pcall(w.fn, root)
				if not ok then warn("[jankfire] round4 " .. name .. ": " .. tostring(err)) end
				sweep(root)
			end
		until not w.again
		w.busy = false
	end)
end
-- a screen hands over its root and its pass; queue(name) runs the pass (once per frame at most)
function R.watch(name: string, root: Instance, fn: (Instance) -> ())
	local w = WATCH[name]
	if w and w.root and w.root ~= root then undress(w.root) end
	if not w then w = { busy = false, again = false } :: any; WATCH[name] = w end
	w.root, w.fn = root, fn
	R.start()
end
function R.queue(name: string)
	if not R.on() then return end
	run(name)
end

-- ---------------------------------------------------------------- start: the switch, the follow loop
function R.start()
	if started then return end
	started = true
	RunService:BindToRenderStep("JankRound4", Enum.RenderPriority.Last.Value, function()
		if next(DECO) then follow() end
	end)
	local was = R.on()
	ReplicatedStorage:GetAttributeChangedSignal("UiRound4"):Connect(function()
		local now = R.on()
		if now == was then return end
		was = now
		if now then
			for name in WATCH do run(name) end
		else
			for _, w in WATCH do if w.root then undress(w.root) end end
		end
		R.changed:Fire(now)
	end)
	-- (the screens that draw once and change little: the top bar, the fight HUD; a pass when something on them changed)
	local pg = me:WaitForChild("PlayerGui")
	local AUTO = { { "topbar", "JankTopBar", R.topbar }, { "hud", "JankfireFight", R.hud }, { "emote", "JankEmoteButton", R.emoteBtn },
		{ "touchtop", "JankTouch", R.touchTop } }
	local last: { [string]: number } = {}
	local function signature(g: Instance): number
		local h = 0
		for i, d in g:GetDescendants() do
			if not d:IsA("GuiObject") or ours(d) then continue end
			h = (h * 31 + i + (if orig(d, "Visible") then 1 else 0)) % 2147483647
			if isText(d) and not string.find(d.Text, "^[%d%s,./:]*$") then h = (h * 31 + #d.Text + (string.byte(d.Text, 1) or 0)) % 2147483647 end
			local c = orig(d, "BackgroundColor3")
			h = (h * 31 + math.floor(c.R * 255 + c.G * 7) + math.floor(orig(d, "BackgroundTransparency") * 100)) % 2147483647
		end
		return h
	end
	task.spawn(function()
		while true do
			task.wait(0.5)
			if not R.on() then table.clear(last); continue end
			for _, a in AUTO do
				local g = pg:FindFirstChild(a[2])
				if not g then continue end
				local w = WATCH[a[1]]
				if not w or w.root ~= g then R.watch(a[1], g, a[3]) end
				local sig = signature(g)
				if sig ~= last[a[1]] then last[a[1]] = sig; R.queue(a[1]) end
			end
		end
	end)
	-- (a phone test's box, a resized window: lay out again)
	me:GetAttributeChangedSignal("FakeScreen"):Connect(function() task.delay(0.3, function() for name in WATCH do R.queue(name) end end) end)
	workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(function() for name in WATCH do R.queue(name) end end)
end

-- ---------------------------------------------------------------- the screens
-- display words at 10.5-16 px on a phone go up to 16 px when they still fit (slot names, tabs)
local function up16(root: Instance)
	for _, d in root:GetDescendants() do
		if not isText(d) or ours(d) then continue end
		local t = d :: TextLabel
		if t.Text == "" or orig(t, "TextScaled") or not shown(t, root) or orig(t, "TextTransparency") >= 0.99 or sentence(t.Text) or not bigFont(t) then continue end
		local k = kOf(t)
		local e0 = orig(t, "TextSize") * k
		if e0 < 10.5 or e0 >= 16 then continue end
		own(t, "TextSize", math.ceil(16 / k))
		local fits = t.TextFits
		if fits then
			for _, sib in (t.Parent :: Instance):GetChildren() do
				if (sib:IsA("ImageLabel") or sib:IsA("ViewportFrame")) and sib.Visible and sib.AbsolutePosition.X > t.AbsolutePosition.X then
					local tx = t.AbsolutePosition.X + (if t.TextXAlignment == Enum.TextXAlignment.Left then t.TextBounds.X else t.AbsoluteSize.X)
					if tx > sib.AbsolutePosition.X - 4 and sib.AbsolutePosition.Y < t.AbsolutePosition.Y + t.AbsoluteSize.Y and sib.AbsolutePosition.Y + sib.AbsoluteSize.Y > t.AbsolutePosition.Y then fits = false end
				end
			end
		end
		if not fits then release(t, "TextSize") end
	end
end
-- the detail panel's PRIMARY tag onto the title line, right side, 12 px (a phone: gone); MASTERY gets its room back
local function prim(root: Instance, phone: boolean)
	local tag: TextLabel? = nil
	for _, d in root:GetDescendants() do
		if d:IsA("TextLabel") and not ours(d) and string.upper(d.Text) == "PRIMARY" and shownO(d, root) then tag = d; break end
	end
	if not tag then return end
	local title: TextLabel? = nil
	local panel: Instance? = tag.Parent
	while panel and panel ~= root and not title do
		local best, bs = nil, 0
		for _, e in panel:GetDescendants() do
			if e:IsA("TextLabel") and e ~= tag and not ours(e) and e.Text ~= "" and orig(e, "TextSize") > bs and e.AbsolutePosition.Y < tag.AbsolutePosition.Y then best, bs = e, orig(e, "TextSize") end
		end
		if best and bs >= orig(tag, "TextSize") * 1.5 then title = best else panel = panel.Parent end
	end
	if not title then return end
	own(tag, "Visible", false)
	local holder = tag.Parent
	if holder and holder:IsA("Frame") then
		local others = 0
		for _, c in holder:GetChildren() do if c:IsA("GuiObject") and c ~= tag and not ours(c) and orig(c, "Visible") then others += 1 end end
		if others == 0 then own(holder, "Visible", false) end
	end
	local pp = panel :: GuiObject
	for _, e in pp:GetDescendants() do
		if e:IsA("TextLabel") and not ours(e) and string.upper(e.Text):sub(1, 7) == "MASTERY" then own(e, "Position", orig(e, "Position") - UDim2.fromOffset(0, math.floor(7 / kOf(e)))) end
	end
	local t = title :: TextLabel
	local ex = t:FindFirstChild("R4_tag") :: TextLabel?
	if phone then if ex then ex:Destroy() end; return end
	local k = kOf(t)
	local right = pp.AbsolutePosition.X + pp.AbsoluteSize.X - 14 * k
	local w = 140 * k
	local P, S = t.AbsolutePosition, t.AbsoluteSize
	local l = ex or Instance.new("TextLabel")
	l.Name = "R4_tag"; l:SetAttribute("R4", true)
	l.Text = "PRIMARY"; l.FontFace = R.BOLD; l.TextSize = math.ceil(12 / k); l.TextColor3 = R.GREY
	l.TextXAlignment = Enum.TextXAlignment.Right; l.TextYAlignment = Enum.TextYAlignment.Center; l.BackgroundTransparency = 1
	l.Position = UDim2.fromScale((right - w - P.X) / math.max(1, S.X), 0); l.Size = UDim2.fromScale(w / math.max(1, S.X), 1)
	l.ZIndex = t.ZIndex + 3
	l.Parent = t
end
R.DROPS = { "paint$", "skin$", " wrap ", "charges", "average", "weapons$", "gold at", "xp$", "^on key", "^on g" }
function R.loadout(gui: Instance)
	if gui:IsA("LayerCollector") and not gui.Enabled then return end
	local phone = R.phone()
	for _, d in gui:GetDescendants() do
		if d.Name == "Fade" and d:IsA("GuiObject") and not ours(d) then own(d, "Visible", false) end
	end
	if phone then up16(gui) end
	textPass(gui)
	captions(gui, R.DROPS)
	prim(gui, phone)
	R.shapes(gui)
	-- the tray's › / ‹: charcoal, leaning
	for _, d in gui:GetDescendants() do
		if d:IsA("TextButton") and not ours(d) and (d.Text == "›" or d.Text == "‹") and shown(d, gui) then
			dress(d, "press", R.CHAR2); own(d, "TextColor3", R.PAPER)
		end
	end
	if R.extra.loadout then R.extra.loadout(gui, phone) end
end
R.extra = {} :: { [string]: (Instance, boolean) -> () } -- (a screen's own fixes, below)
R.extra.loadout = function(gui: Instance, phone: boolean)
	for _, d in gui:GetDescendants() do
		if ours(d) then continue end
		-- the mastery's gold-camo swatch (locked): a charcoal square, its padlock white
		if d.Name == "Camo" and d:IsA("Frame") then
			own(d, "BackgroundColor3", R.CHAR2)
			for _, x in d:GetDescendants() do
				if ours(x) then continue end
				if x:IsA("ImageLabel") then own(x, "ImageTransparency", HIDE)
				elseif x.Name == "Shade" and x:IsA("Frame") then own(x, "BackgroundTransparency", HIDE)
				elseif x:IsA("Frame") and orig(x, "BackgroundTransparency") < 0.9 then own(x, "BackgroundColor3", R.PAPER)
				elseif x:IsA("UIStroke") then own(x, "Color", R.PAPER) end
			end
		-- BREAKDOWN: its lean and shadow clear of the detail panel
		elseif d:IsA("TextButton") and d.Name == "Breakdown" then
			own(d, "Position", orig(d, "Position") - UDim2.fromOffset(math.floor(26 / kOf(d) + 0.5), 0))
		end
	end
end

-- the PLAY word: the comic face only, PAPER with a hard RED shadow, an ink edge on both; no box. hover grows it 1.10,
-- a press dips it to 0.96 (its UIScale)
function R.playWord(box: GuiButton, big: TextLabel, size: number)
	big.TextTransparency = 1
	for _, kind in { "R4_pshadow", "R4_pface" } do
		local old = big:FindFirstChild(kind); if old then old:Destroy() end
	end
	local drop = math.max(4, math.floor(size * 0.075 + 0.5))
	for i, kind in { "R4_pshadow", "R4_pface" } do
		local l = Instance.new("TextLabel")
		l.Name = kind; l:SetAttribute("R4", true); l.BackgroundTransparency = 1; l.FontFace = R.COMIC; l.Text = big.Text; l.TextSize = size
		l.TextXAlignment = big.TextXAlignment; l.TextYAlignment = big.TextYAlignment; l.Size = UDim2.fromScale(1, 1)
		l.Position = if i == 1 then UDim2.fromOffset(drop, drop) else UDim2.new()
		l.TextColor3 = if i == 1 then R.RED else R.PAPER; l.ZIndex = big.ZIndex + i
		local s = Instance.new("UIStroke"); s.Color = R.INK; s.Thickness = 3; s.LineJoinMode = Enum.LineJoinMode.Round; s.Parent = l
		l.Parent = big
	end
	if box:GetAttribute("R4Hover") then return end
	box:SetAttribute("R4Hover", true)
	local sc = box:FindFirstChildOfClass("UIScale")
	if not sc then return end
	local TS = game:GetService("TweenService")
	local function to(k: number, t: number) TS:Create(sc, TweenInfo.new(t, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Scale = k }):Play() end
	local over = false
	box.MouseEnter:Connect(function() over = true; to(1.1, 0.12) end)
	box.MouseLeave:Connect(function() over = false; to(1, 0.15) end)
	box.SelectionGained:Connect(function() over = true; to(1.1, 0.12) end)
	box.SelectionLost:Connect(function() over = false; to(1, 0.15) end)
	box.MouseButton1Down:Connect(function() to(0.96, 0.06) end)
	box.MouseButton1Up:Connect(function() to(if over then 1.1 else 1, 0.12) end)
end

-- the PLAY page (PlayCards.draw's root): the mode cards square (the picked one white all round), the team size one
-- leaning bar, BACK / MORE / INVITE leaning charcoal, the party panel square
function R.play(root: Instance)
	local skip: { [Instance]: boolean } = {}
	local b = root:FindFirstChild("PlayButton")
	if b then skip[b] = true; for _, d in b:GetDescendants() do skip[d] = true end end
	local row = root:FindFirstChild("Options") :: GuiObject?
	local chips: { GuiObject } = {}
	if row then
		for _, c in row:GetChildren() do
			if c:IsA("TextButton") and c.Text ~= "" and c.Visible then table.insert(chips, c) end
		end
		if #chips >= 2 then
			skip[row] = true
			for _, c in chips do skip[c] = true end
		end
	end
	textPass(root, skip)
	R.shapes(root, { skip = skip, dark = { Invite = true } })
	if #chips >= 2 and row then
		R.bar(row, chips, function(c) return orig(c, "BackgroundTransparency") < 0.5 end)
	end
end

-- the dock: every tile leans 12 px, charcoal with a rim, ink and a shadow, its icon white; PLAY the red one with a white
-- chevron and no icon; the words under the tiles upright bold caps. one pass per tile (its own root)
local function dockTile(face: Instance)
	local skin = face:FindFirstChild("Skin") :: ImageLabel?
	if not skin then return end
	local isPlay = face:GetAttribute("R4Dock") == "Play"
	if isPlay or not skin:IsA("ImageLabel") then return end -- (11 Dec: PLAY is the owner's rounded red plate, left as it is)
	own(skin, "ImageTransparency", HIDE)
	local shine = face:FindFirstChild("Shine") :: ImageLabel?
	if shine then own(shine, "Visible", false) end
	local icon = face:FindFirstChild("Icon") :: ImageLabel?
	if icon and isPlay then own(icon, "Visible", false) end
	local plate = skin:FindFirstChild("R4_extra") :: Frame?
	if not plate then
		local p = Instance.new("Frame")
		p.Name = "R4_extra"; p:SetAttribute("R4", true); p.BackgroundTransparency = 1; p.AnchorPoint = Vector2.new(0.5, 0.5)
		p.Position = UDim2.fromScale(0.5, 0.5); p.ZIndex = skin.ZIndex
		p.Parent = skin
		plate = p
	end
	local pl = plate :: Frame
	-- (PLAY's skin is drawn bigger than its button by the glow's margin: the plate is the button's own size)
	local fx = if isPlay and face:IsA("GuiObject") and skin.AbsoluteSize.X > 0 then (face :: GuiObject).AbsoluteSize.X / skin.AbsoluteSize.X else 1
	local fy = if isPlay and face:IsA("GuiObject") and skin.AbsoluteSize.Y > 0 then (face :: GuiObject).AbsoluteSize.Y / skin.AbsoluteSize.Y else 1
	-- (the lean's 12 px stay inside the button: the plate is narrower by them)
	local sw = skin.AbsoluteSize.X * fx
	pl.Size = UDim2.fromScale(fx * (if sw > 40 then 1 - 2 * R.LEAN / sw else 0.72), fy)
	dress(pl, "press", if isPlay then R.RED else R.CHAR2)
	if isPlay then
		if not pl:FindFirstChild("Chev") then
			local ch = Instance.new("Frame")
			ch.Name = "Chev"; ch:SetAttribute("R4", true); ch.BackgroundTransparency = 1; ch.AnchorPoint = Vector2.new(0.5, 0.5)
			ch.Position = UDim2.fromScale(0.5, 0.5); ch.Size = UDim2.fromScale(1, 1); ch.ZIndex = pl.ZIndex + 5
			local ar = Instance.new("UIAspectRatioConstraint"); ar.AspectRatio = 1; ar.Parent = ch
			ch.Parent = pl
			-- a ">" from two arms meeting square at the point (each runs half its thickness past it); the ink is the same
			-- shape grown, drawn under both, so no edge crosses the joint
			local T, L, E = 0.17, 0.453, 0.07
			for layer = 1, 2 do
				for i, arm in { { 0.52, 0.40, 45 }, { 0.52, 0.60, -45 } } do
					local bar = Instance.new("Frame")
					bar.Name = (if layer == 1 then "Ink" else "Arm") .. i; bar:SetAttribute("R4", true); bar.BorderSizePixel = 0
					bar.BackgroundColor3 = if layer == 1 then R.INK else R.PAPER; bar.AnchorPoint = Vector2.new(0.5, 0.5)
					bar.Position = UDim2.fromScale(arm[1], arm[2]); bar.Rotation = arm[3]
					bar.Size = UDim2.fromScale(L + (if layer == 1 then E else 0), T + (if layer == 1 then E else 0))
					bar.ZIndex = pl.ZIndex + 5 + layer
					bar.Parent = ch
				end
			end
		end
	end
	if icon and not isPlay then own(icon, "ImageColor3", Color3.new(1, 1, 1)) end
	local w = face:FindFirstChild("Label") :: TextLabel?
	if w then
		own(w, "FontFace", R.BOLD)
		own(w, "Text", string.upper(orig(w, "Text")))
		for _, s in w:GetChildren() do if s:IsA("UIStroke") and not ours(s) then own(s, "Color", R.INK); own(s, "Thickness", 2) end end
	end
	-- (PLAY drawn over its neighbours: no shadow notch from PARTY)
	local hb = face.Parent
	if isPlay and hb and hb:IsA("GuiObject") and hb:GetAttribute("Docked") then own(hb, "ZIndex", 10) end
end
function R.dockTile(face: Instance, id: string)
	face:SetAttribute("R4Dock", id)
	local hb = face.Parent
	local root = if hb and hb:IsA("GuiObject") and hb:GetAttribute("Docked") then hb else face
	R.watch("dock:" .. id, root, function() dockTile(face) end)
	R.queue("dock:" .. id)
end

-- the top strip (HubTopBar): the count bars square charcoal boxes, the coins' + a white square with an ink +, the
-- gear a square charcoal box; EMOTE (a computer's, FlairClient) a leaning charcoal button; a phone's top row
-- (TouchControls' Top: EMOTE, SETTINGS) square charcoal boxes
function R.topbar(gui: Instance)
	textPass(gui)
	for _, nm in { "Coins", "Tickets" } do
		local f = gui:FindFirstChild(nm, true)
		local count = f and f:FindFirstChild("Count")
		if not (count and count:IsA("GuiObject")) then continue end
		if count:IsA("ImageLabel") then own(count, "ImageTransparency", HIDE) end
		dress(count, "read", R.CHAR)
		local plus = count:FindFirstChild("Plus")
		if plus and plus:IsA("GuiObject") then
			if plus:IsA("ImageLabel") then own(plus, "ImageTransparency", HIDE) end
			dress(plus, "read", R.PAPER, nil, { noShadow = true })
			for _, b in plus:GetChildren() do
				if b:IsA("Frame") and not ours(b) then own(b, "BackgroundColor3", R.INK) end
			end
		end
	end
	local g = gui:FindFirstChild("Settings", true)
	if g and g:IsA("GuiObject") then
		local skin = g:FindFirstChild("Skin")
		if skin and skin:IsA("ImageLabel") then own(skin, "ImageTransparency", HIDE) end
		dress(g, "read", R.CHAR2)
	end
end
function R.emoteBtn(gui: Instance)
	local e = gui:FindFirstChild("Emote", true)
	if not (e and e:IsA("GuiObject")) then return end
	textPass(gui)
	dress(e, "press", R.CHAR2)
end
function R.touchTop(gui: Instance)
	local top = gui:FindFirstChild("Top", true)
	if not top then return end
	textPass(top)
	for _, c in top:GetChildren() do
		if c:IsA("GuiButton") and not ours(c) and shown(c, gui) then dress(c, "read", R.CHAR2) end
	end
end

-- the fight HUD: the big numbers a bit smaller (x0.78, the owner's "if the ammo count and hp were a bit smaller"),
-- small labels raised to 12 px
R.HUD_K = 0.78
function R.hud(gui: Instance)
	captions(gui, {})
	for _, nm in { "Hp", "Ammo" } do
		local plate = gui:FindFirstChild(nm, true)
		if not plate then continue end
		for _, d in plate:GetDescendants() do
			if ours(d) then continue end
			if d:IsA("Frame") and (d.Name == "Value" or d.Name == "Count") and orig(d, "Size").Y.Offset >= 40 then
				local sz = orig(d, "Size")
				local s0 = sz.Y.Offset
				local s1 = math.floor(s0 * R.HUD_K + 0.5)
				own(d, "Size", UDim2.new(sz.X.Scale, sz.X.Offset, 0, s1))
				if nm == "Hp" then own(d, "Position", orig(d, "Position") + UDim2.fromOffset(0, s0 - s1)) end
				for _, t in d:GetChildren() do
					if t:IsA("TextLabel") then
						own(t, "TextSize", s1)
						local ts = orig(t, "Size")
						own(t, "Size", UDim2.new(ts.X.Scale, ts.X.Offset, 0, s1))
						if t.Name == "Shadow" then own(t, "Position", UDim2.fromOffset(0, math.max(1, math.floor(s1 / 28 + 0.5)))) end
					end
				end
			elseif d:IsA("TextLabel") and d.Name == "Mag" then
				own(d, "TextSize", math.floor(orig(d, "TextSize") * R.HUD_K + 0.5))
			end
		end
	end
	if R.extra.hud then R.extra.hud(gui, R.phone()) end
end

return R
