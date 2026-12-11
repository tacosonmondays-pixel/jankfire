--!strict
-- THE PRE-ROUND PICKER (3 Dec 2026; the match loadout of 17 Nov rebuilt). The owner: "in the clips I sent did you see the
-- loadout selection before rounds from rivals and their ui, can it be more like that". Rivals' structure in our kit's
-- look (KitStyle gloss and see-through panels, HubLook's lettering):
--   a header as wide as the grid: the map, the round and who's ready, the seconds left, READY, and a strip along its
--   bottom edge that drains; four slot squares, each your weapon in your own looks, the open slot ringed; then RANDOM
--   and the slot's weapons as square cards, each in the rarity colour of the skin or wrap it wears (KitStyle.RARITY),
--   the weapon the hero of its card (about 120% of its width, tilted, over its top edge and a side), its name under it,
--   a white ring and a check on the one equipped. A click equips it. A 40% scrim darkens the arena behind it.
-- When: a round-based match (duels and team duels, ranked too; never a classic mode, HOUSE HUNT or ZOMBIES, which keep
-- their own): the countdown before each round and the break between rounds. The SERVER decides it: Matches sets the
-- player attribute LoadoutWindow (the server time it shuts) and clears it the moment the round goes live, and
-- Loadout.luau takes a pick in a match only while it's set. A pick goes to the Loadout remote ("pick"): alive (a
-- countdown) it's in your hands at once, dead (the break) you spawn with it next round.
-- It opens with the window, the mouse free (MenuCursor "matchloadout"). L or Esc folds it to the header and the slots
-- (you can look round); L, a slot, or 1 2 3 4 opens it again. On a phone it stays open, tapped.
-- READY: the header's READY, Space (the "ready" key, Binds) or a tap locks your set for the round. While the window is
-- open the ready key is taken first (ContextActionService priority 3500): Space readies and never jumps. Everyone in:
-- the window shuts early and the round goes live 3 s later (MatchReady remote, Matches.ready; LoadoutReady on you,
-- ReadyTeams for the count).
-- A pad: the cards and slots are selectable, the equipped card selected first.
-- test hook: the LocalPlayer attribute MatchLoadoutTest = "open" | "slot:<slot>" | "close" | "ready" | "pick:<slot>:<weapon>"
-- ("pick" answers on MatchLoadoutResult), "fake:844x390" (laid out in a box that size, as on that screen) | "real"
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local UIS = game:GetService("UserInputService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ContextActionService = game:GetService("ContextActionService")
local GuiService = game:GetService("GuiService")

local Shared = ReplicatedStorage:WaitForChild("Jankfire")
local Roster = require(Shared:WaitForChild("Roster")) :: any
local Arena = require(Shared:WaitForChild("Arena")) :: any
local GunSkins = require(Shared:WaitForChild("GunSkins")) :: any
local WeaponModels = require(Shared:WaitForChild("WeaponModels")) :: any
local okLT, LootTable = pcall(function() return require(Shared:WaitForChild("LootTable", 5) :: ModuleScript) :: any end)
local okSS, SkinSets = pcall(function() return require(Shared:WaitForChild("SkinSets", 5) :: ModuleScript) :: any end)
local UiKit = require(script.Parent:WaitForChild("UiKit")) :: any
local T = UiKit.themeB()
local Look = require(script.Parent:WaitForChild("HubLook")) :: any
local KS = require(script.Parent:WaitForChild("KitStyle")) :: any
local Binds = require(script.Parent:WaitForChild("Binds")) :: any
local Keys = require(script.Parent:WaitForChild("Keys")) :: any
local MenuCursor = require(script.Parent:WaitForChild("MenuCursor")) :: any
local GunPreview = require(script.Parent:WaitForChild("GunPreview")) :: any
local Unlocks = require(Shared:WaitForChild("Unlocks")) :: any -- (weapons open by level, a few are Robux: docs/PROGRESSION.md)
local Remote = ReplicatedStorage:WaitForChild("JankfireRemotes"):WaitForChild("Loadout") :: RemoteFunction

local me = Players.LocalPlayer
local new = T.new
local WHITE = Color3.fromRGB(244, 244, 250)
local MUTED = Color3.fromRGB(200, 196, 220)
local LAV = Color3.fromRGB(255, 92, 92) -- (11 Dec: the purple out, the PLAY red in; the name stays)
local HEAVY = Font.new("rbxasset://fonts/families/Montserrat.json", Enum.FontWeight.Heavy, Enum.FontStyle.Normal)
local BOLD = Font.new("rbxasset://fonts/families/Montserrat.json", Enum.FontWeight.Bold, Enum.FontStyle.Normal)
local TILT = 16 -- (degrees the hero weapon leans up)

local S = {
	open = false, -- the cards are out (the mouse is free while they are)
	slot = "primary",
	fake = nil :: Vector2?,
	asking = nil :: string?,
	note = nil :: string?,
	total = 0,
	shown = false,
	small = nil :: boolean?,
	hover = nil :: string?,
	readying = false,
}
local function isReady(): boolean return me:GetAttribute("LoadoutReady") == true end
-- (shut the moment any of these says so: the server's shut time passing on this clock, the attribute cleared, RoundEnds
-- set. owner, 18 Nov: "your choose loudout stays on screen until you move after the countdown")
local function windowLeft(): number?
	local w = me:GetAttribute("LoadoutWindow")
	if type(w) ~= "number" or me:GetAttribute("RoundEnds") ~= nil then return nil end
	local left = w - workspace:GetServerTimeNow()
	return if left > 0 then left else nil
end
local function picks(): { string }
	local s = me:GetAttribute("LoadoutNext")
	return if type(s) == "string" then string.split(s, ",") else {}
end
local function choices(slot: string): { any }
	local out = {}
	for _, e in Roster.list do if e.slot == slot and e.live then table.insert(out, e) end end
	return out
end
local function touch(): boolean
	return (UIS.TouchEnabled and not UIS.KeyboardEnabled) or game:GetService("StarterPlayer"):GetAttribute("TouchForce") == true
		or me:GetAttribute("TouchForce") == true or S.fake ~= nil
end
local function small(): boolean
	if touch() then return true end
	local sz = T.view() / T.scaleNow() -- (11 Dec 2026: the safe area, clear of a phone's notch and home bar)
	return sz.Y < 560 or sz.X < 900
end
local function current(slot: string): string?
	local i = table.find(Roster.SLOTS, slot)
	return if i then picks()[i] else nil
end
local function alive(): boolean
	local hum = me.Character and me.Character:FindFirstChildOfClass("Humanoid")
	return hum ~= nil and hum.Health > 0
end

-- the rarity a weapon shows: the higher of its skin's and its wrap's (none: free, a plain grey card)
local RANK = { free = 0, common = 1, rare = 2, beta = 2.5, epic = 3, legendary = 4, exotic = 5 } :: { [string]: number } -- (beta: the BETA skins, 11 Dec)
local function skinRarity(id: string): string?
	local row = if okLT and type(LootTable) == "table" and type(LootTable.SKINS) == "table" then LootTable.SKINS[id] else nil
	if not row and okSS and type(SkinSets) == "table" and type(SkinSets.SKINS) == "table" then row = SkinSets.SKINS[id] end
	if type(row) ~= "table" then return nil end
	local r = row.rarity or row[2]
	return if type(r) == "string" then r else nil
end
local function rarityOf(wid: string): string
	local best = "free"
	local s = GunSkins.skinFor(me, wid)
	if type(s) == "string" and s ~= "" and s ~= "default" then
		local r = skinRarity(s)
		if r and RANK[r] and RANK[r] > RANK[best] then best = r end
	end
	local w = WeaponModels.wrapFor(me, wid)
	local wr = if type(w) == "string" then Roster.wrapById[w] else nil
	if wr and RANK[wr.rarity] and RANK[wr.rarity] > RANK[best] then best = wr.rarity end
	return best
end

-- ---------------------------------------------------------------- the screen
local gui = new("ScreenGui", { Name = "JankMatchLoadout", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 18,
	ZIndexBehavior = Enum.ZIndexBehavior.Sibling }, me:WaitForChild("PlayerGui"))
local scrim = new("Frame", { Name = "Scrim", BackgroundColor3 = Color3.fromRGB(10, 8, 16), BackgroundTransparency = 0.6, BorderSizePixel = 0,
	Size = UDim2.fromScale(1, 1), Visible = false }, gui)
local scaled = T.scaled(gui)
-- (everything sits in root: the whole screen, or a phone-sized box in its middle for a fake-screen test)
local root = new("Frame", { Name = "Root", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
	Size = UDim2.fromScale(1, 1), Visible = false }, scaled)

local function corner(o: Instance, r: number) new("UICorner", { CornerRadius = UDim.new(0, r) }, o) end
local function word(parent: Instance, name: string, txt: string, size: number, color: Color3, font: Font, stroke: boolean?): TextLabel
	local t = new("TextLabel", { Name = name, BackgroundTransparency = 1, Text = txt, TextSize = size, TextColor3 = color, FontFace = font }, parent) :: TextLabel
	if stroke then new("UIStroke", { Color = Look.STROKE, Thickness = 1.5 }, t) end
	return t
end

-- the header: the map, the round and who's ready, the seconds, READY, the strip that drains
local head = new("Frame", { Name = "Head", BorderSizePixel = 0 }, root)
corner(head, 12)
KS.panel(head, { alpha = 0.14 })
local titleRow = new("Frame", { Name = "Title", BackgroundTransparency = 1, AutomaticSize = Enum.AutomaticSize.X }, head)
new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, 12),
	SortOrder = Enum.SortOrder.LayoutOrder }, titleRow)
local mapW = word(titleRow, "Map", "", 24, WHITE, Look.DISPLAY)
mapW.AutomaticSize = Enum.AutomaticSize.X; mapW.LayoutOrder = 1
local info = word(titleRow, "Info", "", 13, MUTED, BOLD)
info.AutomaticSize = Enum.AutomaticSize.X; info.LayoutOrder = 2
local secs = word(head, "Secs", "", 26, WHITE, Look.DISPLAY)
secs.TextXAlignment = Enum.TextXAlignment.Right
local readyB = new("TextButton", { Name = "Ready", AutoButtonColor = false, Text = "READY", TextSize = 15, TextColor3 = WHITE, FontFace = HEAVY,
	AnchorPoint = Vector2.new(1, 0.5) }, head) :: TextButton
corner(readyB, 9)
KS.box(readyB, "purple")
local readySt = new("UIStroke", { Color = Look.STROKE, Thickness = 1.5, ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual }, readyB) :: UIStroke
local stripBg = new("Frame", { Name = "Strip", BackgroundColor3 = Color3.fromRGB(14, 12, 20), BackgroundTransparency = 0.2, BorderSizePixel = 0,
	AnchorPoint = Vector2.new(0, 1) }, head)
local stripFill = new("Frame", { Name = "Fill", BackgroundColor3 = LAV, BorderSizePixel = 0, Size = UDim2.fromScale(1, 1) }, stripBg)

-- the slots: four squares, each your weapon in your looks, its slot's name under it
type Tile = { slot: string, btn: TextButton, edge: UIStroke, lab: TextLabel, vp: ViewportFrame, cam: Camera }
local tiles: { Tile } = {}
local setSlot: (string, boolean?) -> ()
local slotRow = new("Frame", { Name = "Slots", BackgroundTransparency = 1 }, root)
for i, slot in Roster.SLOTS do
	local btn = new("TextButton", { Name = "Slot" .. i, Text = "", AutoButtonColor = false, Selectable = true }, slotRow) :: TextButton
	corner(btn, 9)
	KS.panel(btn, { alpha = 0.14 })
	local vp, cam = GunPreview.viewport(btn, { Name = "Picture", Position = UDim2.fromScale(0.06, 0.04), Size = UDim2.fromScale(0.88, 0.7) })
	local lab = word(btn, "Slot", string.upper(Roster.SLOT_NAMES[slot] or slot), 10, WHITE, BOLD)
	lab.AnchorPoint = Vector2.new(0.5, 1); lab.Position = UDim2.new(0.5, 0, 1, -4); lab.Size = UDim2.new(1, -4, 0, 12)
	lab.TextScaled = true
	new("UITextSizeConstraint", { MaxTextSize = 10, MinTextSize = 7 }, lab)
	btn.Activated:Connect(function() setSlot(slot, true) end)
	table.insert(tiles, { slot = slot, btn = btn, edge = btn:FindFirstChild("KitEdge") :: UIStroke, lab = lab, vp = vp, cam = cam })
end

-- the cards: three layers so a hero weapon sits over its neighbours and the names over the weapons
-- (3 Dec 2026, the phone test: four rows ran off a 390-tall screen. the deck scrolls when it's taller than the room
-- under the slots; it's wider than the grid by G.px each side and starts G.up higher, so a weapon rising over its card
-- or past its side isn't clipped)
local deck = new("ScrollingFrame", { Name = "Deck", BackgroundTransparency = 1, BorderSizePixel = 0, ScrollingDirection = Enum.ScrollingDirection.Y,
	ScrollBarThickness = 4, ScrollBarImageColor3 = LAV, ScrollBarImageTransparency = 0.25, CanvasSize = UDim2.new(),
	ElasticBehavior = Enum.ElasticBehavior.Never, VerticalScrollBarInset = Enum.ScrollBarInset.None, Selectable = false }, root)
local cardsL = new("Frame", { Name = "Cards", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 1 }, deck)
local artL = new("Frame", { Name = "Art", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 2 }, deck)
local topL = new("Frame", { Name = "Top", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 3 }, deck)
local foot = word(root, "Foot", "", 13, MUTED, BOLD)
foot.TextWrapped = true

type Card = { id: string, btn: TextButton, sel: UIStroke, vp: ViewportFrame?, cam: Camera?, name: TextLabel, lock: TextLabel, check: Frame, random: boolean,
	vx: number, vy: number, vw: number, vh: number, k: number, ang: number, t0: number }
local cards: { Card } = {}
local cardsFor = ""

-- a check in a white disc, drawn (no picture)
local function checkMark(parent: Instance, size: number): Frame
	local f = new("Frame", { Name = "Check", BackgroundColor3 = WHITE, BorderSizePixel = 0, Size = UDim2.fromOffset(size, size), AnchorPoint = Vector2.new(0.5, 0.5), Visible = false }, parent) :: Frame
	new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, f)
	local ink = Look.STROKE
	new("Frame", { BackgroundColor3 = ink, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.36, 0.58),
		Size = UDim2.new(0.34, 0, 0, math.max(2, size // 8)), Rotation = 45 }, f)
	new("Frame", { BackgroundColor3 = ink, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.58, 0.48),
		Size = UDim2.new(0.56, 0, 0, math.max(2, size // 8)), Rotation = -48 }, f)
	return f
end
-- RANDOM's die, drawn: a rounded outline and five pips
local function die(parent: Instance, size: number)
	local f = new("Frame", { Name = "Die", BackgroundTransparency = 1, Size = UDim2.fromOffset(size, size), AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.36) }, parent)
	corner(f, math.floor(size * 0.2))
	new("UIStroke", { Color = WHITE, Thickness = math.max(2, math.floor(size * 0.08)) }, f)
	for _, p in { { 0.28, 0.28 }, { 0.72, 0.72 }, { 0.5, 0.5 }, { 0.72, 0.28 }, { 0.28, 0.72 } } do
		local d = new("Frame", { BackgroundColor3 = WHITE, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(p[1], p[2]),
			Size = UDim2.fromScale(0.15, 0.15) }, f)
		new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, d)
	end
end

-- ---------------------------------------------------------------- sizes
local G = { cw = 112, gap = 18, hh = 52, ss = 62, cols = 6, top = 64, up = 38, px = 25 }
local function gridWidth(): number return G.cols * G.cw + (G.cols - 1) * G.gap end
local function layout()
	local sm = small()
	S.small = sm
	root.Size = if S.fake then UDim2.fromOffset(S.fake.X, S.fake.Y) else UDim2.fromScale(1, 1)
	if sm then
		G.cw, G.gap, G.hh, G.ss, G.cols, G.top = 84, 12, 48, 58, 6, 44 -- (under Roblox's own buttons)
	else
		G.cw, G.gap, G.hh, G.ss, G.cols, G.top = 112, 18, 52, 62, 6, 64
	end
	G.up = math.floor(G.cw * 0.34) -- (how far a weapon rises over its card)
	G.px = math.ceil(G.cw * 0.22) -- (how far a weapon reaches past its card's side)
	local w = gridWidth()
	head.AnchorPoint = Vector2.new(0.5, 0); head.Position = UDim2.new(0.5, 0, 0, G.top); head.Size = UDim2.fromOffset(w, G.hh)
	titleRow.Position = UDim2.fromOffset(18, 0); titleRow.Size = UDim2.new(0, 0, 1, -3)
	mapW.Size = UDim2.new(0, 0, 1, 0); mapW.TextSize = if sm then 22 else 24
	info.Size = UDim2.new(0, 0, 1, 0); info.TextSize = if sm then 12 else 14
	local rw, rh = 100, if sm then 44 else 40
	readyB.Size = UDim2.fromOffset(rw, rh); readyB.Position = UDim2.new(1, -4 - 0, 0.5, -1)
	secs.AnchorPoint = Vector2.new(1, 0); secs.Position = UDim2.new(1, -rw - 18, 0, 0); secs.Size = UDim2.new(0, 70, 1, -3)
	secs.TextSize = if sm then 24 else 26
	stripBg.Position = UDim2.new(0, 10, 1, -2); stripBg.Size = UDim2.new(1, -20, 0, 3)
	local sx = math.floor((w - (4 * G.ss + 3 * 10)) / 2)
	slotRow.AnchorPoint = Vector2.new(0.5, 0); slotRow.Position = UDim2.new(0.5, 0, 0, G.top + G.hh + (if sm then 8 else 14))
	slotRow.Size = UDim2.fromOffset(w, G.ss)
	for i, tl in tiles do
		tl.btn.Position = UDim2.fromOffset(sx + (i - 1) * (G.ss + 10), 0); tl.btn.Size = UDim2.fromOffset(G.ss, G.ss)
	end
	deck.AnchorPoint = Vector2.new(0.5, 0)
	deck.Position = UDim2.new(0.5, 0, 0, G.top + G.hh + (if sm then 8 else 14) + G.ss + (if sm then 6 else 14))
end

-- ---------------------------------------------------------------- drawing
local function framed(vp: ViewportFrame, cam: Camera, tilt: number, fill: number)
	-- (the model fills the frame's width, then the camera rolls so the weapon leans up)
	local m = vp:FindFirstChildWhichIsA("Model")
	local a = vp.AbsoluteSize
	if not m or a.Y <= 0 then return end
	local cf, sz = m:GetBoundingBox()
	local asp = a.X / a.Y
	local r = math.max(math.max(sz.X, sz.Z) / 2 / asp, sz.Y / 2) / fill
	local dist = r / math.tan(math.rad(cam.FieldOfView / 2))
	cam.CFrame = CFrame.lookAt(cf.Position + Vector3.new(0, 0, dist), cf.Position) * CFrame.Angles(0, 0, math.rad(tilt))
end

local function drawHead()
	mapW.Text = string.upper(tostring(Arena.title(me:GetAttribute("Arena"))))
	local hud = me:GetAttribute("MatchHud")
	local round = if type(hud) == "string" then string.match(hud, "ROUND (%d+)") else nil
	local readyTxt = ""
	local board = me:GetAttribute("ReadyTeams")
	if type(board) == "string" then
		local inN, allN = 0, 0
		for _, part in string.split(board, "|") do
			for _, mark in string.split(part, ",") do if mark ~= "" then allN += 1; if mark == "1" then inN += 1 end end end
		end
		if allN > 0 then readyTxt = ("  ·  %d of %d ready"):format(inN, allN) end
	end
	info.Text = (if round then "ROUND " .. round else "") .. readyTxt
	local r = isReady()
	readyB.Text = if r then "LOCKED IN" else "READY"
	if r then
		KS.panel(readyB, { alpha = 0.1 }); readySt.Enabled = false
		local e = readyB:FindFirstChild("KitEdge") :: UIStroke?; if e then e.Color = LAV; e.Transparency = 0.1; e.Thickness = 2 end
		local g = readyB:FindFirstChild("KitGloss"); if g then g:Destroy() end
	else
		KS.box(readyB, "purple"); readySt.Enabled = true
		local e = readyB:FindFirstChild("KitEdge"); if e then e:Destroy() end
	end
	readyB.TextTransparency = if S.readying then 0.4 else 0
end

local function drawTiles()
	local cur = picks()
	for i, tl in tiles do
		local wid = cur[i]
		local on = S.open and S.slot == tl.slot
		tl.edge.Color = if on then WHITE else KS.EDGE
		tl.edge.Transparency = if on then 0 else KS.EDGE_T
		tl.edge.Thickness = if on then 3 else 1
		if wid and Roster.byId[wid] then
			task.defer(function()
				pcall(GunPreview.put, tl.vp, tl.cam, wid)
				framed(tl.vp, tl.cam, 0, 0.92)
			end)
		else
			GunPreview.clear(tl.vp)
		end
	end
end

local ask: (string, string) -> ()
local function cardAt(i: number): (number, number)
	return G.px + ((i - 1) % G.cols) * (G.cw + G.gap), G.up + math.floor((i - 1) / G.cols) * (G.cw + G.gap + G.up)
end
local function build(slot: string)
	cardsFor = slot
	for _, c in cards do
		c.btn:Destroy(); c.name:Destroy(); c.lock:Destroy(); c.check:Destroy()
		if c.vp then GunPreview.clear(c.vp); c.vp:Destroy() end
	end
	table.clear(cards)
	local list = choices(slot)
	local entries: { any } = { { id = "__random", name = "Random", random = true } }
	for _, e in list do table.insert(entries, e) end
	local fs = if S.small then 12 else 13
	for i, e in entries do
		local x, y = cardAt(i)
		local btn = new("TextButton", { Name = e.id, Text = "", AutoButtonColor = false, Selectable = true, LayoutOrder = i,
			Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(G.cw, G.cw) }, cardsL) :: TextButton
		corner(btn, 10)
		-- (3 Dec 2026, the owner's pick of the four card styles, "Gloss!": A, opaque glossy rarity gradients; KitStyle.card
		-- keeps the light on the top edge and a dark well behind the gun so pale guns read, the name on a dark strip)
		KS.card(btn, if e.random then "dark" else KS.RARITY[rarityOf(e.id)] or "grey", if e.random then { well = false } else nil)
		local sel = new("UIStroke", { Name = "Sel", Color = WHITE, Thickness = 3, Enabled = false, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, btn) :: UIStroke
		local vp, cam = nil, nil
		local vw, vh = math.floor(G.cw * 1.22), math.floor(G.cw * 0.95)
		local vx, vy = x + G.cw // 2 - vw // 2 + math.floor(G.cw * 0.08), y - G.up
		if e.random then
			die(btn, math.floor(G.cw * 0.42))
		else
			local v, c = GunPreview.viewport(artL, { Name = e.id, Size = UDim2.fromOffset(vw, vh), Position = UDim2.fromOffset(vx, vy) })
			vp, cam = v, c
		end
		-- (one line on the card's dark strip, shrunk to fit: style A round 3)
		local name = word(topL, "Name", string.upper(e.name), fs, WHITE, HEAVY, true)
		name.AnchorPoint = Vector2.new(0.5, 0.5); name.Position = UDim2.fromOffset(x + G.cw // 2, y + G.cw - math.floor(G.cw * KS.CARD_STRIP / 2))
		name.Size = UDim2.fromOffset(G.cw - 12, fs + 4); name.TextWrapped = false; name.TextScaled = true
		new("UITextSizeConstraint", { MaxTextSize = fs, MinTextSize = 8 }, name)
		local lock = word(topL, "Lock", "", 10, WHITE, HEAVY, true)
		lock.Position = UDim2.fromOffset(x + 8, y + 6); lock.Size = UDim2.fromOffset(G.cw - 16, 12); lock.TextXAlignment = Enum.TextXAlignment.Left
		local check = checkMark(topL, math.max(18, math.floor(G.cw * 0.2)))
		check.Position = UDim2.fromOffset(x + G.cw - 4, y + 4)
		btn.Activated:Connect(function()
			if e.random then
				local pool = {}
				for _, o in list do
					if o.id ~= current(slot) and Unlocks.forPlayer(me, o.id) then table.insert(pool, o.id) end
				end
				if #pool > 0 then ask(slot, pool[math.random(1, #pool)]) end
			else
				ask(slot, e.id)
			end
		end)
		-- (3 Dec 2026, main for the owner: the gun turns slowly and grows about 9% under the pointer, as the shop's do; on
		-- a phone while it's pressed, on a pad while it's selected)
		btn.MouseEnter:Connect(function() S.hover = e.id end)
		btn.MouseLeave:Connect(function() if S.hover == e.id then S.hover = nil end end)
		btn.SelectionGained:Connect(function() S.hover = e.id end)
		btn.SelectionLost:Connect(function() if S.hover == e.id then S.hover = nil end end)
		btn.InputBegan:Connect(function(io: InputObject) if io.UserInputType == Enum.UserInputType.Touch then S.hover = e.id end end)
		btn.InputEnded:Connect(function(io: InputObject)
			if io.UserInputType == Enum.UserInputType.Touch then task.delay(0.5, function() if S.hover == e.id then S.hover = nil end end) end
		end)
		table.insert(cards, { id = e.id, btn = btn, sel = sel, vp = vp, cam = cam, name = name, lock = lock, check = check, random = e.random == true,
			vx = vx, vy = vy, vw = vw, vh = vh, k = 1, ang = 0, t0 = math.random() * 10 })
	end
	local rows = math.max(1, math.ceil(#entries / G.cols))
	-- (the room left under the slots, the foot's line kept clear; past that it scrolls)
	local content = G.up + rows * G.cw + (rows - 1) * (G.gap + G.up) + 6
	local sc = scaled:FindFirstChildOfClass("UIScale")
	local H = if S.fake then S.fake.Y else T.view().Y / (if sc and sc.Scale > 0 then sc.Scale else 1) -- (11 Dec 2026: the safe area)
	local room = math.max(G.cw + G.up, H - deck.Position.Y.Offset - (if S.small then 30 else 40))
	deck.CanvasSize = UDim2.fromOffset(0, content)
	deck.Size = UDim2.fromOffset(gridWidth() + 2 * G.px, math.min(content, room))
	deck.CanvasPosition = Vector2.zero
end

local function drawCards()
	deck.Visible = S.open
	scrim.Visible = S.shown and S.open
	if not S.open then foot.Visible = false; return end
	if cardsFor ~= S.slot then build(S.slot) end
	local cur = current(S.slot)
	for _, c in cards do
		local on = c.id == cur
		c.sel.Enabled = on
		c.check.Visible = on
		if not c.random then
			local okU, whyU = Unlocks.forPlayer(me, c.id)
			c.lock.Text = if not okU then (whyU or "LOCKED") elseif Unlocks.robux(c.id) then (if Unlocks.robuxFree() then "ROBUX · FREE" else "ROBUX") else ""
			c.btn.BackgroundTransparency = if S.asking == c.id then 0.4 elseif not okU then 0.45 else 0
			local well = c.btn:FindFirstChild("KitWell") :: ImageLabel?
			if well then well.ImageTransparency = if okU and S.asking ~= c.id then KS.WELL_T else 0.75 end
			if c.vp and c.cam then
				local vp, cam = c.vp :: ViewportFrame, c.cam :: Camera
				vp.ImageTransparency = if okU then 0 else 0.55
				task.defer(function()
					pcall(GunPreview.put, vp, cam, c.id)
					framed(vp, cam, TILT, 0.94) -- (a little room: the lean takes the tips toward the corners)
				end)
			end
		end
	end
	foot.Visible = S.note ~= nil
	foot.Text = S.note or ""
	foot.TextColor3 = LAV
	foot.AnchorPoint = Vector2.new(0.5, 0)
	foot.Position = UDim2.new(0.5, 0, 0, deck.Position.Y.Offset + deck.Size.Y.Offset + 4)
	foot.Size = UDim2.fromOffset(gridWidth(), 18)
end

local function draw()
	if not S.shown then return end
	drawHead()
	drawTiles()
	drawCards()
end

ask = function(slot: string, wid: string)
	if S.asking then return end
	if current(slot) == wid then return end
	local okU, whyU = Unlocks.forPlayer(me, wid)
	if not okU then
		S.note = if whyU == "ROBUX" then "A Robux weapon" else (whyU or "Locked") .. " unlocks it"
		draw()
		return
	end
	S.asking = wid
	draw()
	task.spawn(function()
		local ok, r = pcall(function() return Remote:InvokeServer("pick", slot, wid) end)
		S.asking = nil
		if not ok or type(r) ~= "table" then S.note = "No answer, try again"
		elseif not r.ok then S.note = if type(r.why) == "string" then r.why else "Refused"
		else S.note = nil end
		me:SetAttribute("MatchLoadoutResult", if ok and type(r) == "table" then (if r.ok then "ok" else tostring(r.why)) else "error")
		draw()
	end)
end

local function setOpen(v: boolean)
	if v and (not windowLeft() or isReady()) then v = false end -- (locked in: your set is fixed for the round)
	S.open = v
	S.note = nil
	MenuCursor.set("matchloadout", v and not touch(), function() return S.open end)
	draw()
	-- (a pad: the equipped card is where the selection starts)
	if v and UIS:GetLastInputType().Name:sub(1, 7) == "Gamepad" then
		task.defer(function()
			local cur = current(S.slot)
			for _, c in cards do if c.id == cur then GuiService.SelectedObject = c.btn end end
		end)
	end
end
setSlot = function(slot: string, open: boolean?)
	if S.slot ~= slot then S.slot = slot; cardsFor = "" end
	if open then setOpen(true) else draw() end
end

-- the ready key, sunk while the window is open (Space is jump the rest of the time). a mouse button bind is left to
-- the Keys path below
local readyUp: () -> ()
local sinking = false
local function sinkReady(on: boolean)
	if on == sinking then return end
	sinking = on
	if on then
		local codes = {}
		for _, n in Binds.get("ready") do
			if n ~= "" and string.sub(n, 1, 11) ~= "MouseButton" then
				local ok, kc = pcall(function() return (Enum.KeyCode :: any)[n] end)
				if ok and kc then table.insert(codes, kc) end
			end
		end
		if #codes == 0 then sinking = false; return end
		ContextActionService:BindActionAtPriority("JankReadyKey", function(_, state: Enum.UserInputState, _io: InputObject)
			if UIS:GetFocusedTextBox() then return Enum.ContextActionResult.Pass end
			if state == Enum.UserInputState.Begin then readyUp() end
			return Enum.ContextActionResult.Sink
		end, false, 3500, table.unpack(codes))
	else
		pcall(function() ContextActionService:UnbindAction("JankReadyKey") end)
		-- (a jump asked for while you were held doesn't go off as the hold lets go)
		local hum = me.Character and me.Character:FindFirstChildOfClass("Humanoid")
		if hum then hum.Jump = false end
	end
end

local function setShown(v: boolean)
	if v == S.shown then return end
	S.shown = v
	root.Visible = v
	sinkReady(v)
	if v then
		S.total = math.max(windowLeft() or 1, 1)
		S.slot = "primary"
		cardsFor = ""
		layout()
		setOpen(not isReady())
	else
		S.open = false
		MenuCursor.set("matchloadout", false, function() return false end)
		scrim.Visible = false
		for _, tl in tiles do GunPreview.clear(tl.vp) end
		for _, c in cards do
			c.btn:Destroy(); c.name:Destroy(); c.lock:Destroy(); c.check:Destroy()
			if c.vp then GunPreview.clear(c.vp); c.vp:Destroy() end
		end
		table.clear(cards)
		cardsFor = ""
	end
end

-- READY: lock your set in for the round (the server's MatchReady: everyone in, the round goes early)
local readyR: RemoteFunction? = nil
task.spawn(function()
	local r = ReplicatedStorage:WaitForChild("JankfireRemotes"):WaitForChild("MatchReady", 60)
	if r and r:IsA("RemoteFunction") then readyR = r end
end)
readyUp = function()
	if isReady() or S.readying or not windowLeft() or not readyR then return end
	S.readying = true
	setOpen(false)
	task.spawn(function()
		local ok, r = pcall(function() return (readyR :: RemoteFunction):InvokeServer() end)
		S.readying = false
		if not ok or type(r) ~= "table" or not r.ok then S.note = if ok and type(r) == "table" and type(r.why) == "string" then r.why else "No answer, try again" end
		me:SetAttribute("MatchLoadoutResult", if ok and type(r) == "table" and r.ok then "ready" else "not ready")
		draw()
	end)
end
readyB.Activated:Connect(readyUp)

-- ---------------------------------------------------------------- keys
Keys.began(function(io: any, gp: boolean)
	if UIS:GetFocusedTextBox() or not S.shown then return end
	if Binds.is("ready", io) and not gp then
		readyUp()
	elseif Binds.is("loadout", io) then
		if gp and not S.open then return end
		setOpen(not S.open)
	elseif not gp or S.open then
		if io.KeyCode == Enum.KeyCode.Escape and S.open then setOpen(false); return end
		local n = ({ [Enum.KeyCode.One] = 1, [Enum.KeyCode.Two] = 2, [Enum.KeyCode.Three] = 3, [Enum.KeyCode.Four] = 4 } :: any)[io.KeyCode]
		if n and S.open and Roster.SLOTS[n] then setSlot(Roster.SLOTS[n], true) end
	end
end)

me:GetAttributeChangedSignal("LoadoutNext"):Connect(function() if S.shown then draw() end end)
me:GetAttributeChangedSignal("ReadyTeams"):Connect(function() if S.shown then drawHead() end end)
me:GetAttributeChangedSignal("MatchHud"):Connect(function() if S.shown then drawHead() end end)
me:GetAttributeChangedSignal("LoadoutReady"):Connect(function()
	if isReady() then setOpen(false) end
	if S.shown then draw() end
end)
for _, a in { "Wraps", "Hats", "Skins", "Level", "WeaponsKept", "UnlockAll" } do
	me:GetAttributeChangedSignal(a):Connect(function() if S.shown then cardsFor = ""; draw() end end)
end
me.CharacterAdded:Connect(function() if S.shown then task.defer(draw) end end)
workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(function() if S.shown then layout(); cardsFor = ""; draw() end end)

-- shown or not: checked on every change that can shut it, and every frame
local function check()
	setShown(windowLeft() ~= nil and me:GetAttribute("Zone") == "match" and me:GetAttribute("FinisherT") == nil)
end
for _, a in { "LoadoutWindow", "RoundEnds", "Zone", "FinisherT" } do me:GetAttributeChangedSignal(a):Connect(check) end
RunService.Heartbeat:Connect(check)
task.spawn(function()
	local r = ReplicatedStorage:WaitForChild("JankfireRemotes"):WaitForChild("Round", 60)
	if r and r:IsA("RemoteEvent") then
		r.OnClientEvent:Connect(function(m: any) if type(m) == "table" and m.start then setShown(false) end end)
	end
end)

local t0 = os.clock()
RunService.RenderStepped:Connect(function(dt: number)
	check()
	local left = windowLeft()
	if not S.shown or not left then return end
	if left > S.total then S.total = left end
	local s = tostring(math.ceil(left))
	if secs.Text ~= s then secs.Text = s end
	stripFill.Size = UDim2.fromScale(math.clamp(left / S.total, 0, 1), 1)
	if S.small ~= small() then layout(); cardsFor = ""; draw() end
	-- (the weapon under the mouse or the pad's selection turns slowly; the slots sway a little)
	local t = os.clock() - t0
	for i, tl in tiles do GunPreview.turn(tl.vp, math.sin(t * 0.7 + i * 1.3) * 0.3) end
	for _, c in cards do
		local vp = c.vp
		if vp then
			-- (the shop's motion, shop-gui's numbers: every weapon sways slowly, its own phase, the yaw easing toward
			-- sin((t + t0) * 0.45) * 0.6 at 1.5/s; under the pointer, pressed or selected it grows to 1.09, quick, ~0.14 s)
			local on = c.id == S.hover
			c.k += ((if on then 1.09 else 1) - c.k) * math.min(1, dt * 16)
			c.ang += (math.sin((t + c.t0) * 0.45) * 0.6 - c.ang) * math.min(1, dt * 1.5)
			local w, h = math.floor(c.vw * c.k), math.floor(c.vh * c.k)
			vp.Size = UDim2.fromOffset(w, h); vp.Position = UDim2.fromOffset(c.vx - (w - c.vw) // 2, c.vy - (h - c.vh) // 2)
			GunPreview.turn(vp, c.ang)
		end
	end
end)

-- ------------------------------------------------------------------ test hook
me:GetAttributeChangedSignal("MatchLoadoutTest"):Connect(function()
	local v = me:GetAttribute("MatchLoadoutTest")
	if type(v) ~= "string" or v == "" then return end
	me:SetAttribute("MatchLoadoutTest", nil)
	local cmd, a, b = string.match(v, "^(%a+):?([^:]*):?(.*)$")
	if cmd == "open" then setSlot("primary", true); me:SetAttribute("MatchLoadoutResult", if S.open then "open" else "shut")
	elseif cmd == "ready" then readyUp()
	elseif cmd == "slot" then setSlot(if a ~= "" then a else "primary", true)
	elseif cmd == "close" then setOpen(false)
	elseif cmd == "pick" then ask(a or "", b or "")
	elseif cmd == "fake" then
		local w, h = string.match(a or "", "^(%d+)x(%d+)$")
		S.fake = if w then Vector2.new(tonumber(w) :: number, tonumber(h) :: number) else nil
		if S.shown then layout(); cardsFor = ""; draw() end
	elseif cmd == "real" then
		S.fake = nil
		if S.shown then layout(); cardsFor = ""; draw() end
	end
end)
