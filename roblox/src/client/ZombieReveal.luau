--!strict
-- ZOMBIES: the extraction REVEAL (3 Dec 2026; the owner on the old reward card: "That extracted screen screams ai..";
-- main's brief: a game reward moment, not a form). Over the helicopter leaving (ZombieCine's outro), ~5 s, a tap skips:
--   0.0  a slanted glossy EXTRACTED banner sweeps in from the left, the round number punches in on the right
--   0.9  BACK TO LOBBY is there (the way out, from the start); coins fly into a stamped coin and the count climbs
--   1.9  the XP bar fills over what you had, flashes and rolls over on a level (LEVEL UP, the numbers add up)
--   2.9  what dropped lands one by one, the best last on the big card: the real 3D models turning (a wrap on your
--        gun), the owner's glossy rarity cards (KitStyle.card); a roll that missed gets no card at all
--   then a new title stamps in (only one you didn't have), and kills / revives / time on one line at the bottom
--   OPEN (a container: home, then it opens there), EQUIP (a wrap: on your primary), DROP ODDS (every roll's odds)
-- the mock it follows, critic-rated (anti-AI 7, kid 7/8): side-session-notes/<main>/zombies-extract-reveal-mock-*.
-- Reveal.show(parent, res, cb) -> { skip, close }; res is ZombieRewards.extract's; cb = { home, open?, equip? }.
-- One clock drives everything (like the mock): skip = the clock jumps to the end, nothing half-drawn.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local me = Players.LocalPlayer
local Shared = ReplicatedStorage:WaitForChild("Jankfire")
local ZM = require(Shared:WaitForChild("ZM"))
local Ranks = require(Shared:WaitForChild("Ranks"))
local okR, Roster = pcall(require, Shared:WaitForChild("Roster"))
local okS, Shop = pcall(require, Shared:WaitForChild("Shop"))
local okW, WeaponModels = pcall(require, Shared:WaitForChild("WeaponModels"))
local okC, CardStyles = pcall(require, Shared:WaitForChild("CardStyles"))
local okLT, LootTable = pcall(require, Shared:WaitForChild("LootTable"))
local KS = require(script.Parent:WaitForChild("KitStyle")) :: any
local okSfx, Sfx = pcall(require, script.Parent:WaitForChild("Sfx"))

local Reveal = {}

-- the pictures (uploaded with tools: a white slanted slab for every slanted shape, tinted by a UIGradient; the stamped
-- coin from five sides in a strip of 256 px cells)
Reveal.IMG = {
	slab = "rbxassetid://70989910398624", -- 256 x 128, the slant 32 px, its centre stretches (SLAB_SLICE)
	coins = "rbxassetid://114969347023733", -- 1280 x 256 (kept as 1024 x 205): five coins
	glow = "rbxassetid://122759249545549", -- 256 x 256: a soft white round light (behind a wrap's gun: the planks stand off the card)
}
-- (main, 3 Dec: "Use the same rule for every container card: the angle that says what it is") each item's best view:
-- yaw (round its up axis, from the model's own front), pitch (the camera up from level), zoom (< 1 closer). The slow
-- turn comes back to rest on it. Tuned on Play photos
Reveal.VIEW = {
	wrap = { yaw = math.pi / 2 + 0.06, pitch = 0.1, zoom = 0.68 }, -- the side of the receiver and stock, the planks in the light (4 Dec: closer)
	spray = { yaw = math.pi - 0.55, pitch = 0.85, zoom = 0.85 }, -- well from above (4 Dec: side-on read as a battery; the nozzle is under the cap)
	bag = { yaw = math.pi - 0.55, pitch = 0.42, zoom = 0.95 },
	crate = { yaw = math.pi - 0.55, pitch = 0.42, zoom = 0.95 },
} :: { [string]: { yaw: number, pitch: number, zoom: number } }
local SLAB_SLICE = Rect.new(56, 28, 200, 100)
local SLAB_H = 128

local FONT_NUM = Font.new("rbxasset://fonts/families/Montserrat.json", Enum.FontWeight.Heavy, Enum.FontStyle.Italic)
local FONT_LBL = Font.fromEnum(Enum.Font.FredokaOne)
local WHITE = Color3.new(1, 1, 1)
local LAV = Color3.fromRGB(226, 226, 230) -- (11 Dec: the purple goes, the owner; the accent is the PLAY red)
local PURPLE = { Color3.fromRGB(255, 92, 92), Color3.fromRGB(226, 36, 44), Color3.fromRGB(198, 16, 24) } -- (the PLAY red now)
local GOLD = { Color3.fromRGB(255, 243, 192), Color3.fromRGB(255, 233, 150), Color3.fromRGB(206, 140, 34) }
local WHY = { share = "not enough of the squad's fight", up = "down for too long", active = "not active enough",
	round = "too early", bot = "", error = "something broke" }
local CONTAINER_RARITY = { spray = "common", bag = "rare", crate = "epic" } :: { [string]: string }
local RARITY_ORDER = { free = 0, common = 1, rare = 2, epic = 3, legendary = 4, exotic = 5 } :: { [string]: number }

-- ------------------------------------------------------------------ pieces
local function new(cls: string, props: { [string]: any }, parent: Instance?): any
	local o = Instance.new(cls)
	for k, v in props do (o :: any)[k] = v end
	if parent then o.Parent = parent end
	return o
end
local function grad(o: Instance, cols: { Color3 }, stops: { number }?, rot: number?): UIGradient
	local kp = {}
	for i, c in cols do table.insert(kp, ColorSequenceKeypoint.new(if stops then stops[i] else (i - 1) / math.max(1, #cols - 1), c)) end
	return new("UIGradient", { Rotation = rot or 90, Color = ColorSequence.new(kp) }, o)
end
local function text(parent: Instance, s: string, size: number, font: Font, col: Color3?, align: Enum.TextXAlignment?): TextLabel
	local t = new("TextLabel", { BackgroundTransparency = 1, Text = s, TextSize = size, FontFace = font, TextColor3 = col or WHITE,
		TextXAlignment = align or Enum.TextXAlignment.Left, TextYAlignment = Enum.TextYAlignment.Bottom, AutomaticSize = Enum.AutomaticSize.XY,
		Size = UDim2.fromOffset(0, 0) }, parent)
	return t
end
-- a word with a dark drop under it (the mock's text-shadow: a copy offset down, behind)
local function shadowed(parent: Instance, s: string, size: number, font: Font, drop: number, dropCol: Color3, dropT: number): (Frame, TextLabel, TextLabel)
	local f = new("Frame", { BackgroundTransparency = 1, AutomaticSize = Enum.AutomaticSize.XY, Size = UDim2.fromOffset(0, 0) }, parent)
	local back = text(f, s, size, font, dropCol)
	back.Position = UDim2.fromOffset(0, drop); back.TextTransparency = dropT; back.ZIndex = 1
	local front = text(f, s, size, font)
	front.ZIndex = 2
	return f, front, back
end
-- a slanted plate: the slab picture, 9-sliced so its slant keeps its angle at any width
local function slab(parent: Instance, size: UDim2, pos: UDim2, z: number?): ImageLabel
	local i = new("ImageLabel", { BackgroundTransparency = 1, Image = Reveal.IMG.slab, ScaleType = Enum.ScaleType.Slice,
		SliceCenter = SLAB_SLICE, SliceScale = 1, Size = size, Position = pos, ZIndex = z or 1 }, parent)
	i.SliceScale = size.Y.Offset / SLAB_H
	return i
end
-- a glossy coloured slanted plate (the banner, the main button): the colour top to bottom, a bright band on top
local function glossSlab(parent: Instance, size: UDim2, pos: UDim2, cols: { Color3 }, z: number?): ImageLabel
	local i = slab(parent, size, pos, z)
	grad(i, cols, { 0, 0.38, 1 })
	local h = size.Y.Offset
	local g = slab(i, UDim2.new(1, -20, 0, math.floor(h * 0.34)), UDim2.fromOffset(10, math.floor(h * 0.05)), (z or 1) + 1)
	g.SliceScale = g.Size.Y.Offset / SLAB_H * 0.9
	local gt = new("UIGradient", { Rotation = 90, Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5), NumberSequenceKeypoint.new(1, 0.94) }) }, g)
	local _ = gt
	return i
end
-- a dark secondary slanted button with a lavender rim (OPEN, EQUIP, DROP ODDS)
local function darkButton(parent: Instance, label: string, size: Vector2, pos: UDim2, z: number): (TextButton, TextLabel)
	local b = new("TextButton", { BackgroundTransparency = 1, Text = "", AutoButtonColor = false, Size = UDim2.fromOffset(size.X, size.Y), Position = pos, ZIndex = z }, parent)
	local rim = slab(b, UDim2.fromScale(1, 1), UDim2.fromScale(0, 0), z)
	rim.ImageColor3 = Color3.fromRGB(255, 92, 92)
	rim.SliceScale = size.Y / SLAB_H
	local body = slab(b, UDim2.new(1, -5, 1, -4), UDim2.fromOffset(2, 2), z + 1)
	body.SliceScale = (size.Y - 4) / SLAB_H
	grad(body, { Color3.fromRGB(84, 84, 90), Color3.fromRGB(40, 40, 44) })
	local t = text(b, label, math.floor(size.Y * 0.54), FONT_LBL, WHITE, Enum.TextXAlignment.Center)
	t.AutomaticSize = Enum.AutomaticSize.None; t.Size = UDim2.fromScale(1, 1); t.TextYAlignment = Enum.TextYAlignment.Center; t.ZIndex = z + 2
	b.MouseEnter:Connect(function() rim.ImageColor3 = WHITE end)
	b.MouseLeave:Connect(function() rim.ImageColor3 = Color3.fromRGB(255, 92, 92) end)
	return b, t
end
-- (the strip is 1280 wide: Roblox keeps pictures to 1024, so a cell is 204.8 of its pixels. 256 showed a quarter of the
-- next coin beside it: the Play photo, 4 Dec)
local COIN_CELL = 204.8
local function coinCell(i: ImageLabel, n: number)
	i.Image = Reveal.IMG.coins
	i.ImageRectOffset = Vector2.new(COIN_CELL * (n % 5), 0)
	i.ImageRectSize = Vector2.new(COIN_CELL, COIN_CELL)
end
local function play(name: string)
	if okSfx and Sfx then pcall((Sfx :: any).play, name) end
end
local function commas(n: number): string
	local s = tostring(math.floor(n + 0.5))
	local out = s:reverse():gsub("(%d%d%d)", "%1,"):reverse()
	return (out:gsub("^,", ""))
end

-- ------------------------------------------------------------------ the 3D items
local function settle(m: Model)
	for _, d in m:GetDescendants() do if d:IsA("BasePart") then d.Anchored = true; d.CastShadow = false end end
end
local function yourGun(): string
	local s = me:GetAttribute("LoadoutNext")
	local first = if type(s) == "string" then string.match(s, "^([^,]+)") else nil
	if first and first ~= "shredder" and okR and Roster then
		local e = Roster.byId[first]
		if e and e.live and e.slot == "primary" then return first end
	end
	return "ar"
end
local function itemModel(r: any): (Model?, number)
	if r.k == "wrap" and r.wrap and okW then
		local wid = yourGun()
		local m = WeaponModels.build(wid, 3)
		if not m then return nil, 0 end
		settle(m)
		pcall(WeaponModels.wrap, m, r.wrap, "full")
		settle(m)
		return m, 0
	end
	local lib = ReplicatedStorage:FindFirstChild("JankfireLoot")
	local base = if okS and Shop and Shop.boxBase then Shop.boxBase(r.k) else r.k
	local t = lib and (lib:FindFirstChild(r.k) or lib:FindFirstChild("c_" .. r.k) or lib:FindFirstChild(base))
	if not (t and t:IsA("Model")) then return nil, 0 end
	local m = t:Clone()
	settle(m)
	if okS and Shop and Shop.boxTint then pcall(Shop.boxTint, m, r.k) end
	return m, 0
end
type Spin = { vp: ViewportFrame, cam: Camera, m: Model, rest: number, rel: CFrame, d: number, up: number, pitch: number, t0: number }
local function viewport(parent: Instance, m: Model, kind: string, z: number): Spin
	local view = Reveal.VIEW[kind] or Reveal.VIEW.crate
	local isGun = kind == "wrap"
	-- (a wrap: the light from the camera's side, so the faces you see are lit and the texture reads; brighter ambient)
	local vp = new("ViewportFrame", { BackgroundTransparency = 1, Size = UDim2.fromScale(1, 0.74), Position = UDim2.fromScale(0, 0.02), ZIndex = z,
		Ambient = if isGun then Color3.fromRGB(176, 172, 186) else Color3.fromRGB(160, 160, 172), LightColor = Color3.fromRGB(255, 248, 240),
		LightDirection = if isGun then Vector3.new(-0.35, -0.55, -1).Unit else Vector3.new(-0.5, -1, -0.7) }, parent)
	local cam = new("Camera", { FieldOfView = 30 }, vp)
	vp.CurrentCamera = cam
	local cf, size = m:GetBoundingBox()
	local rel = m:GetPivot():ToObjectSpace(cf)
	m.Parent = vp
	local a = vp.AbsoluteSize
	local aspect = if a.Y > 1 then a.X / a.Y else 1.4
	local v = math.rad(cam.FieldOfView) / 2
	local h = math.atan(math.tan(v) * aspect)
	local across = math.sqrt(size.X * size.X + size.Z * size.Z)
	local d = math.max(across * 0.5 / math.tan(h), size.Y * 0.62 / math.tan(v)) + across * 0.5
	return { vp = vp, cam = cam, m = m, rest = view.yaw, rel = rel, d = d * 1.08 * view.zoom, up = size.Y * 0.06, pitch = view.pitch, t0 = -1 }
end
-- the camera on its pitch round the model's centre; the model turned to yaw
local function turn(s: Spin, yaw: number)
	s.m:PivotTo(CFrame.Angles(0, yaw, 0) * s.rel:Inverse())
	s.cam.CFrame = CFrame.lookAt(Vector3.new(0, s.up + s.d * math.sin(s.pitch), s.d * math.cos(s.pitch)), Vector3.new(0, s.up * 0.5, 0))
end
-- its loop (main: "The slow turn should end its loop on that best angle"): 5.5 s resting on the best view with a
-- breath of sway, then one slow full turn over 2.5 s that lands back on it
local function loopYaw(s: Spin, t: number): number
	if s.t0 < 0 then s.t0 = t end
	local ph = (t - s.t0) % 8
	if ph < 5.5 then return s.rest + 0.06 * math.sin(ph * 1.1) end
	local u = (ph - 5.5) / 2.5
	return s.rest + 0.06 * math.sin(5.5 * 1.1) * (1 - u) + 2 * math.pi * (u * u * (3 - 2 * u))
end

-- ------------------------------------------------------------------ the screen
function Reveal.show(parent: Instance, res: any, cb: { home: () -> (), open: ((string) -> ())?, equip: ((string) -> ())? }): any
	local root = new("Frame", { Name = "ZmReveal", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 50 }, parent)
	-- the shade: dark on the left (the words), clear on the right (the helicopter), darker at the foot
	local sh1 = new("Frame", { BackgroundColor3 = Color3.fromRGB(9, 8, 15), BorderSizePixel = 0, Size = UDim2.fromScale(1, 1), ZIndex = 50 }, root)
	new("UIGradient", { Rotation = 0, Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.16), NumberSequenceKeypoint.new(0.5, 0.36),
		NumberSequenceKeypoint.new(0.78, 0.8), NumberSequenceKeypoint.new(1, 0.7) }) }, sh1)
	local sh2 = new("Frame", { BackgroundColor3 = Color3.fromRGB(9, 8, 15), BorderSizePixel = 0, Size = UDim2.fromScale(1, 1), ZIndex = 50 }, root)
	new("UIGradient", { Rotation = 90, Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.55, 1), NumberSequenceKeypoint.new(1, 0.2) }) }, sh2)
	-- the canvas: 1920 x 1080 design units, scaled to the screen; a phone's short screen lifts the rows (compact)
	local cv = new("Frame", { Name = "Canvas", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(1920, 1080), ZIndex = 51 }, root)
	local sc = new("UIScale", {}, cv)
	local compact = false
	local function fit()
		local a = root.AbsoluteSize
		if a.X < 2 or a.Y < 2 then return end
		local s = math.min(a.X / 1920, a.Y / 1080)
		compact = a.Y < 560
		if compact then s = math.min(a.X / 1920, a.Y / 900) end
		sc.Scale = s
		cv.Size = UDim2.fromOffset(math.floor(a.X / s), math.floor(a.Y / s))
	end
	fit()
	local con0 = root:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	local H = cv.Size.Y.Offset
	-- the rows' heights (full; a phone: the same rows closer together)
	local Y = if compact then { banner = 24, coins = 182, xp = 292, items = 424, title = 196 } else { banner = 100, coins = 296, xp = 426, items = 594, title = 304 }
	local L, R = 150, 110

	-- 1. the banner: one long slab whose left end is never on screen; EXTRACTED on the content column
	local bannerX = -1500
	local banner = glossSlab(cv, UDim2.fromOffset(2675, 168), UDim2.fromOffset(bannerX, Y.banner), { Color3.fromRGB(84, 84, 90), Color3.fromRGB(56, 56, 62), Color3.fromRGB(34, 34, 38) }, 52) -- (a banner: charcoal, never a red panel)
	local bw = shadowed(banner, "EXTRACTED", 136, FONT_NUM, 5, Color3.fromRGB(16, 16, 18), 0.25)
	bw.Position = UDim2.fromOffset(1500 + L + 8, 6)
	for _, d in bw:GetChildren() do if d:IsA("TextLabel") then d.ZIndex = 55 + d.ZIndex end end
	-- 2. the round, right column
	local round = new("Frame", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -R - 4, 0, Y.banner + 26),
		AutomaticSize = Enum.AutomaticSize.XY, Size = UDim2.fromOffset(0, 0), ZIndex = 52 }, cv)
	new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Bottom, Padding = UDim.new(0, 18), SortOrder = Enum.SortOrder.LayoutOrder }, round)
	local rl = text(round, "ROUND", 36, FONT_LBL, LAV); rl.LayoutOrder = 1; rl.ZIndex = 53
	new("UIPadding", { PaddingBottom = UDim.new(0, 26) }, rl)
	local rf, rn = shadowed(round, tostring(res.n or 0), 150, FONT_NUM, 8, Color3.new(0, 0, 0), 0.65)
	rf.LayoutOrder = 2
	for _, d in rf:GetChildren() do if d:IsA("TextLabel") then d.ZIndex = 52 + d.ZIndex end end
	local _ = rn
	local roundScale = new("UIScale", {}, round)

	-- 3. coins and XP (only when the checks passed: else one plain line why)
	local ok = res.ok == true
	local coinRow = new("Frame", { BackgroundTransparency = 1, Position = UDim2.fromOffset(L, Y.coins), Size = UDim2.fromOffset(900, 104), ZIndex = 52 }, cv)
	local coin = new("ImageLabel", { BackgroundTransparency = 1, Size = UDim2.fromOffset(96, 96), Position = UDim2.fromOffset(0, 4), ZIndex = 53 }, coinRow)
	coinCell(coin, 0)
	local cf, cnum = shadowed(coinRow, "+0", 100, FONT_NUM, 5, Color3.fromRGB(70, 40, 0), 0.45)
	cf.Position = UDim2.fromOffset(116, -4)
	for _, d in cf:GetChildren() do if d:IsA("TextLabel") then d.ZIndex = 52 + d.ZIndex end end
	grad(cnum, GOLD, { 0, 0.35, 1 })
	local burst = {}
	for i = 1, 10 do
		local b = new("ImageLabel", { BackgroundTransparency = 1, Size = UDim2.fromOffset(34 + (i % 3) * 12, 34 + (i % 3) * 12), AnchorPoint = Vector2.new(0.5, 0.5),
			Visible = false, ZIndex = 54 }, cv)
		coinCell(b, i)
		table.insert(burst, b)
	end
	local noLine = nil
	if not ok then
		coinRow.Visible = false
		local why = WHY[res.why or ""] or tostring(res.why or "")
		noLine = text(cv, if why ~= "" then ("No rewards: " .. why) else "No rewards", 40, FONT_LBL, LAV)
		noLine.Position = UDim2.fromOffset(L, Y.coins + 30); noLine.ZIndex = 52
	end
	-- the Christmas event's Candy Canes (4 Dec 2026, shop-gui: res.canes = what this run paid, 0 or missing = none; never
	-- in the top bar, the owner's rule): a red-and-white cane chip stamped in beside the coins once their count lands (or
	-- under the "no rewards" line)
	local canes = math.max(0, math.floor(tonumber(res.canes) or 0))
	local caneRow = new("Frame", { BackgroundTransparency = 1, AutomaticSize = Enum.AutomaticSize.XY, Size = UDim2.fromOffset(0, 0),
		AnchorPoint = Vector2.new(0, 0.5), Visible = false, ZIndex = 53 }, if ok then coinRow else cv)
	new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, 12),
		SortOrder = Enum.SortOrder.LayoutOrder }, caneRow)
	local caneIcon = new("Frame", { BorderSizePixel = 0, BackgroundColor3 = Color3.new(1, 1, 1), Size = UDim2.fromOffset(46, 46), LayoutOrder = 1, ZIndex = 54 }, caneRow)
	new("UICorner", { CornerRadius = UDim.new(1, 0) }, caneIcon)
	new("UIStroke", { Color = Color3.fromRGB(120, 20, 30), Thickness = 2.5 }, caneIcon)
	do
		local ks = {}
		for i = 0, 6 do
			local col = if i % 2 == 0 then Color3.fromRGB(200, 44, 52) else Color3.fromRGB(250, 246, 240)
			table.insert(ks, ColorSequenceKeypoint.new(i / 7, col))
			table.insert(ks, ColorSequenceKeypoint.new(if i == 6 then 1 else (i + 1) / 7 - 0.001, col))
		end
		new("UIGradient", { Rotation = 45, Color = ColorSequence.new(ks) }, caneIcon)
	end
	local caneNum = text(caneRow, "+" .. commas(canes), 50, FONT_NUM); caneNum.LayoutOrder = 2; caneNum.ZIndex = 54
	local caneLbl = text(caneRow, "CANDY CANES", 30, FONT_LBL, Color3.fromRGB(255, 216, 216)); caneLbl.LayoutOrder = 3; caneLbl.ZIndex = 54
	new("UIPadding", { PaddingTop = UDim.new(0, 6) }, caneLbl)
	local caneScale = new("UIScale", {}, caneRow)
	-- the XP: what you had, the gain over it, a level up when it rolls over; the numbers add up
	local xpAfter = tonumber(me:GetAttribute("Xp")) or 0
	local gain = tonumber(res.xp) or 0
	if res.dry then xpAfter += gain end -- (a Studio dry run granted nothing: show it as if it had)
	local xp0 = math.max(0, xpAfter - gain)
	local lv0, lv1 = Ranks.levelOf(xp0), Ranks.levelOf(xpAfter)
	local function frac(x: number, l: number): number
		local a, b = Ranks.xpForLevel(l), Ranks.xpForLevel(l + 1)
		return math.clamp((x - a) / math.max(1, b - a), 0, 1)
	end
	local xpBox = new("Frame", { BackgroundTransparency = 1, Position = UDim2.fromOffset(L, Y.xp), Size = UDim2.fromOffset(1004, 150), ZIndex = 52, Visible = ok and gain > 0 }, cv)
	local gl = new("Frame", { BackgroundTransparency = 1, AutomaticSize = Enum.AutomaticSize.XY, Size = UDim2.fromOffset(0, 0), ZIndex = 52 }, xpBox)
	new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Bottom, Padding = UDim.new(0, 8) }, gl)
	local g1 = text(gl, "+" .. commas(gain), 44, FONT_NUM); g1.LayoutOrder = 1; g1.ZIndex = 53
	local g2 = text(gl, "XP", 32, FONT_LBL, LAV); g2.LayoutOrder = 2; g2.ZIndex = 53
	new("UIPadding", { PaddingBottom = UDim.new(0, 4) }, g2)
	local lvRow = new("Frame", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), AutomaticSize = Enum.AutomaticSize.XY,
		Size = UDim2.fromOffset(0, 0), ZIndex = 52 }, xpBox)
	new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Bottom, Padding = UDim.new(0, 10), SortOrder = Enum.SortOrder.LayoutOrder }, lvRow)
	local upChip = new("Frame", { BackgroundTransparency = 1, Size = UDim2.fromOffset(170, 42), LayoutOrder = 1, ZIndex = 53 }, lvRow)
	local upSlab = slab(upChip, UDim2.fromScale(1, 1), UDim2.fromScale(0, 0), 53)
	upSlab.SliceScale = 42 / SLAB_H
	grad(upSlab, GOLD, { 0, 0.4, 1 })
	local upT = text(upChip, "LEVEL UP", 26, FONT_LBL, Color3.fromRGB(58, 36, 5), Enum.TextXAlignment.Center)
	upT.AutomaticSize = Enum.AutomaticSize.None; upT.Size = UDim2.fromScale(1, 1); upT.TextYAlignment = Enum.TextYAlignment.Center; upT.ZIndex = 54
	local upScale = new("UIScale", {}, upChip)
	local lw = text(lvRow, "LEVEL", 32, FONT_LBL, LAV); lw.LayoutOrder = 2; lw.ZIndex = 53
	new("UIPadding", { PaddingBottom = UDim.new(0, 4) }, lw)
	local ln = text(lvRow, tostring(lv0), 44, FONT_NUM); ln.LayoutOrder = 3; ln.ZIndex = 53
	local track = new("Frame", { BackgroundColor3 = WHITE, BorderSizePixel = 0, Position = UDim2.fromOffset(0, 64), Size = UDim2.new(1, 0, 0, 24), ClipsDescendants = true, ZIndex = 52 }, xpBox)
	new("UICorner", { CornerRadius = UDim.new(0, 12) }, track)
	grad(track, { Color3.fromRGB(8, 8, 10), Color3.fromRGB(26, 26, 29) })
	new("UIStroke", { Color = Color3.fromRGB(255, 255, 255), Transparency = 0.7, Thickness = 2 }, track)
	local was = new("Frame", { BackgroundColor3 = WHITE, BorderSizePixel = 0, Size = UDim2.fromScale(0, 1), ZIndex = 53 }, track)
	new("UICorner", { CornerRadius = UDim.new(0, 12) }, was)
	grad(was, { Color3.fromRGB(150, 150, 156), Color3.fromRGB(80, 80, 86) })
	local fill = new("Frame", { BackgroundColor3 = WHITE, BorderSizePixel = 0, Size = UDim2.fromScale(0, 1), ZIndex = 54 }, track)
	new("UICorner", { CornerRadius = UDim.new(0, 12) }, fill)
	grad(fill, { Color3.fromRGB(255, 196, 196), Color3.fromRGB(240, 52, 52), Color3.fromRGB(190, 16, 24) }, { 0, 0.45, 1 })
	local flash = new("Frame", { BackgroundColor3 = WHITE, BorderSizePixel = 0, Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 55 }, track)
	new("UICorner", { CornerRadius = UDim.new(0, 12) }, flash)
	local nums = text(xpBox, "", 24, FONT_LBL, Color3.fromRGB(200, 196, 214), Enum.TextXAlignment.Right)
	nums.AnchorPoint = Vector2.new(1, 0); nums.Position = UDim2.new(1, 0, 0, 96); nums.ZIndex = 53

	-- 4. the cards: what dropped, rarest last (and biggest)
	local hits = {}
	for _, r in (res.rolls or {}) :: { any } do
		if ok and r.hit then
			local rar = if r.k == "wrap" and r.wrap and okR and Roster.wrapById[r.wrap] then Roster.wrapById[r.wrap].rarity else CONTAINER_RARITY[r.k] or "common"
			table.insert(hits, { r = r, rar = rar })
		end
	end
	table.sort(hits, function(a, b) return (RARITY_ORDER[a.rar] or 0) < (RARITY_ORDER[b.rar] or 0) end)
	local nSmall = math.max(0, #hits - 1)
	local smallW = if #hits >= 4 then 230 else 250
	local cards: { any } = {}
	local x = L
	for i, h in hits do
		local hero = i == #hits
		local w, ht = if hero then 440 else smallW, if hero then 286 else 238
		local slot = new("Frame", { BackgroundTransparency = 1, Position = UDim2.fromOffset(x, Y.items + (286 - ht)), Size = UDim2.fromOffset(w, ht), ZIndex = 52 }, cv)
		local card = new("Frame", { Size = UDim2.fromScale(1, 1), ZIndex = 52, ClipsDescendants = true }, slot)
		new("UICorner", { CornerRadius = UDim.new(0, 14) }, card)
		if not pcall(KS.card, card, KS.RARITY[h.rar] or "grey") then pcall(KS.box, card, KS.RARITY[h.rar] or "grey") end
		local m = itemModel(h.r)
		if m and h.r.k == "wrap" then -- (a soft light behind the gun: the planks stand off the card)
			new("ImageLabel", { BackgroundTransparency = 1, Image = Reveal.IMG.glow, ImageTransparency = 0.5, AnchorPoint = Vector2.new(0.5, 0.5),
				Position = UDim2.fromScale(0.5, 0.38), Size = UDim2.fromScale(0.95, 0.85), ZIndex = 53 }, card)
		end
		local spin = if m then viewport(card, m, h.r.k, 54) else nil
		local nm = if h.r.k == "wrap" and h.r.wrap and okR and Roster.wrapById[h.r.wrap] then Roster.wrapById[h.r.wrap].name else (ZM.XR.names[h.r.k] or h.r.k)
		-- (a container: its own name, as the shop and the opening show it; shop-gui, 4 Dec: a spray set's id otherwise showed raw)
		local cont = okLT and LootTable and LootTable.CONTAINERS and LootTable.CONTAINERS[h.r.k]
		if cont and type(cont.name) == "string" then nm = cont.name
		elseif h.r.k == "spray" then nm = "Spray Can" elseif h.r.k == "bag" then nm = "Duffel Bag" elseif h.r.k == "crate" then nm = "Crate" end
		local name = text(card, string.upper(nm), 32, FONT_LBL, WHITE, Enum.TextXAlignment.Center)
		name.AutomaticSize = Enum.AutomaticSize.None; name.Size = UDim2.new(1, -16, 0, 40); name.Position = UDim2.new(0, 8, 1, -60); name.ZIndex = 56
		name.TextScaled = false; name.TextTruncate = Enum.TextTruncate.AtEnd
		if h.r.k == "wrap" then
			local tag = new("Frame", { BackgroundTransparency = 1, Position = UDim2.fromOffset(16, 14), Size = UDim2.fromOffset(98, 34), ZIndex = 56 }, card)
			local ts = slab(tag, UDim2.fromScale(1, 1), UDim2.fromScale(0, 0), 56); ts.SliceScale = 34 / SLAB_H
			ts.ImageColor3 = Color3.fromRGB(20, 12, 30); ts.ImageTransparency = 0.45
			local tt = text(tag, "WRAP", 22, FONT_LBL, WHITE, Enum.TextXAlignment.Center)
			tt.AutomaticSize = Enum.AutomaticSize.None; tt.Size = UDim2.fromScale(1, 1); tt.TextYAlignment = Enum.TextYAlignment.Center; tt.ZIndex = 57
		end
		-- the shine that crosses it as it lands
		local shine = new("Frame", { BackgroundColor3 = WHITE, BorderSizePixel = 0, Size = UDim2.fromScale(1, 1), ZIndex = 57, BackgroundTransparency = 0 }, card)
		local sg = new("UIGradient", { Rotation = 18, Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.42, 1),
			NumberSequenceKeypoint.new(0.5, 0.6), NumberSequenceKeypoint.new(0.58, 1), NumberSequenceKeypoint.new(1, 1) }), Offset = Vector2.new(-1, 0) }, shine)
		-- its action under it: OPEN a container, EQUIP a wrap
		local act: TextButton? = nil
		if h.r.k == "wrap" and h.r.wrap and cb.equip then
			local b, t = darkButton(slot, "EQUIP", Vector2.new(132, 48), UDim2.new(0.5, -66, 1, 8), 56)
			local busy = false
			b.Activated:Connect(function()
				if busy then return end
				busy = true; t.Text = "..."
				local done = (cb.equip :: any)(h.r.wrap) == true
				t.Text = if done then "EQUIPPED" else "EQUIP"
				busy = done
			end)
			act = b
		elseif (h.r.k == "spray" or h.r.k == "bag" or h.r.k == "crate") and cb.open then
			local b, t = darkButton(slot, "OPEN", Vector2.new(132, 48), UDim2.new(0.5, -66, 1, 8), 56)
			b.Activated:Connect(function() t.Text = "OPENING"; (cb.open :: any)(h.r.k) end)
			act = b
		end
		table.insert(cards, { slot = slot, spin = spin, sg = sg, act = act, rar = h.rar, y = Y.items + (286 - ht), hero = hero })
		x += w + 32
	end
	local _ = nSmall

	-- 5. the new title (only one you didn't own: res.titles[i].fresh), in its card colour
	local fresh = nil
	for _, t in (res.titles or {}) :: { any } do if t.fresh then fresh = t end end -- (the highest new one)
	local titleRow = new("Frame", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -R, 0, Y.title), AutomaticSize = Enum.AutomaticSize.XY,
		Size = UDim2.fromOffset(0, 0), ZIndex = 52, Visible = fresh ~= nil }, cv)
	new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Bottom, Padding = UDim.new(0, 16), SortOrder = Enum.SortOrder.LayoutOrder }, titleRow)
	local th = text(titleRow, "NEW TITLE", 32, FONT_LBL, LAV); th.LayoutOrder = 1; th.ZIndex = 53
	new("UIPadding", { PaddingBottom = UDim.new(0, 6) }, th)
	local tcol = Color3.fromRGB(242, 168, 224)
	if okC and CardStyles and CardStyles.RARITY_COLOR then tcol = (CardStyles.RARITY_COLOR.secret :: Color3):Lerp(WHITE, 0.25) end
	local tv = text(titleRow, if fresh then tostring(fresh.name) else "", 50, FONT_NUM, tcol); tv.LayoutOrder = 2; tv.ZIndex = 53
	local titleScale = new("UIScale", {}, titleRow)

	-- 6. the foot: the stats on one line; DROP ODDS and BACK TO LOBBY
	local st = res.stats or {}
	local foot = new("Frame", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, L, 1, -56), AutomaticSize = Enum.AutomaticSize.XY,
		Size = UDim2.fromOffset(0, 0), ZIndex = 52 }, cv)
	new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Bottom, Padding = UDim.new(0, 10), SortOrder = Enum.SortOrder.LayoutOrder }, foot)
	local secs = tonumber(st.time) or 0
	local parts = { { tostring(st.kills or 0), "KILLS" }, { tostring(st.revives or 0), "REVIVES" }, { string.format("%d:%02d", secs // 60, secs % 60), "SURVIVED" } }
	for i, pr in parts do
		local a = text(foot, pr[1], 40, FONT_NUM); a.LayoutOrder = i * 2 - 1; a.ZIndex = 53
		local b = text(foot, pr[2], 28, FONT_LBL, Color3.fromRGB(214, 206, 236)); b.LayoutOrder = i * 2; b.ZIndex = 53
		new("UIPadding", { PaddingBottom = UDim.new(0, 4), PaddingRight = UDim.new(0, if i < #parts then 26 else 0) }, b)
	end
	-- DROP ODDS: every roll this round band had, its odds and whether it hit (the owner's rewards are random: odds shown)
	local oddsBtn = darkButton(cv, "DROP ODDS", Vector2.new(196, 72), UDim2.new(1, -R - 430 - 24 - 196, 1, -46 - 92 + 10), 56)
	local oddsBox = new("Frame", { AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -R - 430 - 24, 1, -46 - 92 - 6), Size = UDim2.fromOffset(420, 0),
		AutomaticSize = Enum.AutomaticSize.Y, Visible = false, ZIndex = 60 }, cv)
	new("UICorner", { CornerRadius = UDim.new(0, 14) }, oddsBox)
	pcall(KS.panel, oddsBox, { alpha = 0.12 })
	new("UIPadding", { PaddingLeft = UDim.new(0, 22), PaddingRight = UDim.new(0, 22), PaddingTop = UDim.new(0, 16), PaddingBottom = UDim.new(0, 16) }, oddsBox)
	new("UIListLayout", { Padding = UDim.new(0, 6), SortOrder = Enum.SortOrder.LayoutOrder }, oddsBox)
	local o = 0
	for _, r in (res.rolls or {}) :: { any } do
		if (r.p or 0) <= 0 then continue end
		o += 1
		local row = new("Frame", { BackgroundTransparency = 1, Size = UDim2.new(1, 0, 0, 32), LayoutOrder = o, ZIndex = 61 }, oddsBox)
		local a = text(row, string.upper(ZM.XR.names[r.k] or r.k), 24, FONT_LBL, if r.hit then WHITE else LAV); a.ZIndex = 62
		local pct = (r.p or 0) * 100
		local b = text(row, (if pct < 1 then string.format("%.1f", pct) else tostring(math.floor(pct + 0.5))) .. "%", 26, FONT_NUM, WHITE, Enum.TextXAlignment.Right)
		b.AnchorPoint = Vector2.new(1, 0); b.Position = UDim2.fromScale(1, 0); b.ZIndex = 62
	end
	local band = text(oddsBox, "Rounds " .. tostring(res.band or res.n or 0) .. " and up", 20, FONT_LBL, Color3.fromRGB(190, 184, 210)); band.LayoutOrder = 99; band.ZIndex = 61
	oddsBtn.Activated:Connect(function() oddsBox.Visible = not oddsBox.Visible end)
	-- BACK TO LOBBY: the way out, there from the start
	local lobby = new("TextButton", { BackgroundTransparency = 1, Text = "", AutoButtonColor = false, AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -R, 1, -46),
		Size = UDim2.fromOffset(430, 92), ZIndex = 56 }, cv)
	local lslab = glossSlab(lobby, UDim2.fromOffset(430, 92), UDim2.fromScale(0, 0), PURPLE, 56)
	local lt = text(lobby, "BACK TO LOBBY", 40, FONT_LBL, WHITE, Enum.TextXAlignment.Center)
	lt.AutomaticSize = Enum.AutomaticSize.None; lt.Size = UDim2.fromScale(1, 1); lt.TextYAlignment = Enum.TextYAlignment.Center; lt.ZIndex = 58
	lobby.MouseEnter:Connect(function() lslab.ImageColor3 = Color3.fromRGB(240, 232, 255) end)
	lobby.MouseLeave:Connect(function() lslab.ImageColor3 = WHITE end)
	lobby.Activated:Connect(function() lt.Text = "LEAVING"; cb.home() end)
	-- Studio's dry run says so (live: nothing)
	if res.dry then
		local d = text(cv, "A Studio test: nothing was granted", 22, FONT_LBL, Color3.fromRGB(200, 196, 214), Enum.TextXAlignment.Center)
		d.AnchorPoint = Vector2.new(0.5, 1); d.Position = UDim2.new(0.5, 0, 1, -14); d.ZIndex = 53
	end

	-- ------------------------------------------------------------------ the clock
	local function cl(v: number): number return math.clamp(v, 0, 1) end
	local function outBack(v: number): number local c = 1.9; return 1 + (c + 1) * (v - 1) ^ 3 + c * (v - 1) ^ 2 end
	local function outCubic(v: number): number return 1 - (1 - v) ^ 3 end
	local T_ITEMS = if ok and gain > 0 then 2.9 else 1.6
	local T_TITLE = T_ITEMS + #hits * 0.45 + 0.55
	local T_FOOT = T_TITLE + (if fresh then 0.35 else 0)
	local END = T_FOOT + 0.4
	local t0 = os.clock()
	local skipped = 0
	local fired: { [string]: any } = {}
	local function once(k: string, at: number, t: number, f: () -> ()) if t >= at and not fired[k] then fired[k] = true; if t - at < 0.4 then f() end end end
	local levelsUp = lv1 - lv0
	local tUp = -1
	local function step()
		local t = os.clock() - t0 + skipped
		local function p(a: number, d: number): number return cl((t - a) / d) end
		-- the banner (0-0.45), the round (0.45-0.8)
		banner.Position = UDim2.fromOffset(bannerX + (1 - outBack(p(0, 0.45))) * -1200, Y.banner)
		once("whoosh", 0, t, function() play("scales_swing") end)
		local r = p(0.45, 0.35)
		round.Visible = r > 0
		roundScale.Scale = 1 + (1 - outCubic(r)) * 0.5
		-- the way out (0.9)
		local f = p(0.9, 0.3)
		lobby.Visible = f > 0
		lobby.Position = UDim2.new(1, -R, 1, -46 + (1 - f) * 20)
		-- coins (0.9-1.9): they fly in from the left and above, into the coin
		local c = p(0.9, 1.0)
		coinRow.Visible = ok and c > 0
		cnum.Text = "+" .. commas((tonumber(res.brass) or 0) * outCubic(c))
		for _, d in cf:GetChildren() do if d:IsA("TextLabel") then d.Text = cnum.Text end end
		for i, b in burst do
			local a = math.pi * (0.62 + 0.9 * (i / 10))
			local k = cl(c * 1.25 - (i % 4) * 0.06)
			local d = 300 * (1 - outCubic(k))
			b.Visible = ok and c > 0 and k < 1
			b.Position = UDim2.fromOffset(L + 48 + math.cos(a) * d * 1.3, Y.coins + 52 + math.sin(a) * d * 0.6)
			b.Rotation = i * 37 + 200 * k
		end
		local tick = math.floor(c * 8)
		if ok and c > 0 and c < 1 and tick ~= (fired.coinTick :: any) then (fired :: any).coinTick = tick; play("zm_credit") end
		-- the canes (2.0): stamped in beside the landed count, a tick
		local cq = p(2.0, 0.28)
		caneRow.Visible = canes > 0 and cq > 0
		caneScale.Scale = 1 + (1 - outBack(cq)) * 0.45
		-- (the heavy italic count draws wider than its TextBounds: room by its characters too, 4 Dec photo)
		caneRow.Position = if ok then UDim2.fromOffset(116 + math.max(cnum.TextBounds.X, 60 * #cnum.Text) + 56, 52) else UDim2.fromOffset(L, Y.coins + 104)
		if canes > 0 then once("canes", 2.0, t, function() play("zm_credit") end) end
		-- XP (1.9): over what you had; each level it passes flashes LEVEL UP
		local xt = p(1.9, 0.5 + 0.35 * math.max(0, levelsUp))
		local xNow = xp0 + gain * outCubic(xt)
		local lvNow = Ranks.levelOf(xNow)
		ln.Text = tostring(lvNow)
		was.Size = UDim2.fromScale(if lvNow == lv0 then frac(xp0, lv0) else 0, 1)
		local a0 = if lvNow == lv0 then frac(xp0, lv0) else 0
		local a1 = frac(xNow, lvNow)
		fill.Position = UDim2.fromScale(a0, 0); fill.Size = UDim2.fromScale(math.max(0, a1 - a0), 1)
		nums.Text = commas(xNow - Ranks.xpForLevel(lvNow)) .. " / " .. commas(Ranks.xpForLevel(lvNow + 1) - Ranks.xpForLevel(lvNow))
		upChip.Visible = lvNow > lv0
		if lvNow > lv0 and tUp < 0 then tUp = t; if xt < 1 then play("loot_win_rare") end end
		upScale.Scale = if tUp >= 0 then 1 + (1 - outCubic(p(tUp, 0.25))) * 0.6 else 1
		-- (the bar flashes as it rolls over)
		flash.BackgroundTransparency = 1 - 0.75 * (if tUp >= 0 then 1 - p(tUp, 0.3) else 0)
		-- the cards (each 0.45 s, rarest last): a drop, a bounce, a glint, a thump
		for i, cd in cards do
			local at = T_ITEMS + (i - 1) * 0.45
			local q = p(at, 0.42)
			cd.slot.Visible = q > 0
			cd.slot.Position = UDim2.fromOffset(cd.slot.Position.X.Offset, cd.y + (1 - outBack(q)) * -140)
			cd.sg.Offset = Vector2.new(-1 + 2 * p(at + 0.3, 0.5), 0)
			once("land" .. i, at + 0.3, t, function() play("loot_land"); if cd.hero then play("loot_win_" .. (if cd.rar == "legendary" or cd.rar == "exotic" then "legendary" elseif cd.rar == "epic" then "epic" else "rare")) end end)
			if cd.spin then turn(cd.spin, if q > 0 then loopYaw(cd.spin, t) else cd.spin.rest) end
		end
		-- the title (stamped: big to its size, a short flash)
		local tq = p(T_TITLE, 0.22)
		titleRow.Visible = fresh ~= nil and tq > 0
		titleScale.Scale = 1 + (1 - outCubic(tq)) * 0.7
		tv.TextColor3 = tcol:Lerp(WHITE, 0.8 * (1 - p(T_TITLE + 0.1, 0.15)) * (if t >= T_TITLE + 0.1 then 1 else 0))
		if fresh then once("title", T_TITLE + 0.15, t, function() play("loot_pop") end) end
		-- the foot
		local fs = p(T_FOOT, 0.3)
		foot.Visible = fs > 0
		oddsBtn.Visible = fs > 0 and o > 0
		return t
	end
	local con: RBXScriptConnection
	con = RunService.RenderStepped:Connect(function()
		if not root.Parent then con:Disconnect(); return end
		step()
	end)
	-- a tap or a click anywhere (not on a button) skips to the end
	local con2 = UserInputService.InputBegan:Connect(function(io: InputObject, gp: boolean)
		if gp then return end
		if io.UserInputType == Enum.UserInputType.MouseButton1 or io.UserInputType == Enum.UserInputType.Touch or io.KeyCode == Enum.KeyCode.Space then
			local t = os.clock() - t0 + skipped
			if t < END then skipped += END - t end
		end
	end)
	local api = {}
	function api.skip() local t = os.clock() - t0 + skipped; if t < END then skipped += END - t end end
	function api.close()
		con:Disconnect(); con2:Disconnect(); con0:Disconnect()
		root:Destroy() -- (the viewports and their models with it: nothing turns after)
	end
	api.root = root
	step()
	return api
end

return Reveal
