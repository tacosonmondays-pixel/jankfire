--!strict
-- The hub's top bar (28 Nov 2026, HubLook; 3 Dec: coins and tickets only, the owner's Rivals-structured counters):
-- the coins and tickets counters (on nothing since 11 Dec: the trapezoid read muddy), and on a computer the settings gear, all live. On a
-- computer it sits top right; on a phone top left, without the gear (the touch row has SETTINGS). It takes the place of
-- the LV chip (UnlockClient), the wallet (QuestClient) and the SETTINGS reminder (JankSettings): it sets the LocalPlayer
-- attribute TopBar, and they hide while it's set. Until HubLook's art is uploaded it isn't built and the old ones stay.
-- It stays up in THE HOUSE too (the owner, 3 Dec: "coins and tickets don't get absorbed, they're always active unless
-- you hide it in settings"): the HUD tab's SHOW COINS & TICKETS (hud.coins, on by default) hides it everywhere.
-- (a ModuleScript HubStack starts once, with the hub's first button: Bar.start())
local Bar = {}
Bar.hold = nil :: Frame?
local started = false
function Bar.start()
if started then return end
started = true
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local me = Players.LocalPlayer
local pg = me:WaitForChild("PlayerGui")
local Look = require(script.Parent:WaitForChild("HubLook")) :: any
if not Look.ready() then return end -- (HubStack starts it only once the art is in, but to be sure)
local T = require(script.Parent:WaitForChild("Theme")) :: any
local Keys = require(script.Parent:WaitForChild("Keys")) :: any
local okS, ShopUI = pcall(function() return require(script.Parent:WaitForChild("ShopUI", 10) :: ModuleScript) :: any end)
local okQ, QuestUI = pcall(function() return require(script.Parent:WaitForChild("QuestUI", 10) :: ModuleScript) :: any end)
local okSet, Settings = pcall(function() return require(script.Parent:WaitForChild("Settings", 10) :: ModuleScript) :: any end)

local function comma(n: number): string
	local s = tostring(math.floor(n))
	while true do
		local k
		s, k = string.gsub(s, "^(%d+)(%d%d%d)", "%1,%2")
		if k == 0 then return s end
	end
end

local gui = T.new("ScreenGui", { Name = "JankTopBar", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 6,
	ZIndexBehavior = Enum.ZIndexBehavior.Sibling }, pg)
local root = T.scaled(gui)
local phone = Look.dock()

-- the bar (3 Dec 2026, the owner: "I am not liking that xp bar very much.. just show your coins and tickets! reference
-- rivals! ... they have an opaque bar, with their icons in opaque circles over it ... a small opaque bar with the number
-- ... and a rounded square with a green gradient and a plus on it to the right of the mini bar the bottom one is like a
-- soft rounded trapezoid". The structure in our own kit: a soft rounded trapezoid hanging from the screen's top edge,
-- on it two counters, each the currency's icon in the kit's opaque disc over the left end of a dark count bar, then a
-- rounded "+" square (HubLook.PLUS: the kit's purple, or green). The level is on the profile and the player card.
local TH = 58 -- (the trapezoid's height; the counters' disc 42, count bar 30, + square 30)
local D, PH, PW_MIN, SQ = 42, 30, 62, 30 -- (a lone 0 no longer sits in a long empty bar, live critics)
-- (29 Nov 2026, the owner: "can the level bar and stuff be smaller on the top right by a bit?" the bar and its gear are
-- drawn as one through a UIScale)
local K = if phone then 0.8 else 0.83
local hold = T.new("Frame", { Name = "Bar", BackgroundTransparency = 1, AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, TH) }, root)
T.new("UIScale", { Name = "Size", Scale = K }, hold)
Bar.hold = hold
if phone then
	-- (clear of Roblox's own buttons at the top left: GuiService.TopbarInset is the free strip right of them, in screen
	-- points; the root's own UIScale turns that into this frame's offsets)
	hold.AnchorPoint = Vector2.new(0, 0)
	local GS = game:GetService("GuiService")
	local rs = root:FindFirstChildOfClass("UIScale")
	local function place()
		local k = if rs and rs.Scale > 0 then rs.Scale else 1
		hold.Position = UDim2.fromOffset(math.max(118, math.ceil((GS.TopbarInset.Min.X + 8) / k)), 0)
	end
	-- (a Studio test's phone-sized box, TouchControls' "fake:WxH", moves this whole Scaled frame into the box already)
	GS:GetPropertyChangedSignal("TopbarInset"):Connect(place)
	if rs then rs:GetPropertyChangedSignal("Scale"):Connect(place) end
	place()
else
	-- (3 Dec, live critics: docked to the corner, its right end running off the screen; the gear is inside it, round 2)
	hold.AnchorPoint = Vector2.new(1, 0); hold.Position = UDim2.new(1, 40, 0, 0)
end
-- (11 Dec 2026, the owner: "where the coins and tickets are, can you just remove the gray like back thingy I think it
-- just ends up looking muddy": no trapezoid behind the counters any more. Each counter keeps its opaque disc and its
-- dark count bar, and the number its stroke, so they read on the bright sky without a panel)
local row = T.new("Frame", { Name = "Row", BackgroundTransparency = 1, AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, TH - 4), ZIndex = 2 }, hold)
T.new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0, 16) }, row)
T.new("UIPadding", { PaddingLeft = UDim.new(0, 46), PaddingRight = UDim.new(0, if phone then 46 else 46 + 40) }, row) -- (the 40 off the screen's edge on a computer)

-- a counter. coins: the whole thing is one button (the shop's COINS page), a touch bigger under the pointer, with the
-- "+" (main, 3 Dec: a + only on what it buys, as in the owner's reference); tickets come from quests and the Crate, so
-- theirs is the disc and the count alone
local function counter(name: string, icon: string, order: number, buy: boolean): TextLabel
	local f = T.new(if buy then "TextButton" else "Frame", { Name = name, BackgroundTransparency = 1, AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromOffset(0, D), LayoutOrder = order, ZIndex = 2 }, row) :: GuiObject
	if f:IsA("TextButton") then f.Text = ""; f.AutoButtonColor = false end
	if buy then T.new("UIPadding", { PaddingRight = UDim.new(0, 6 + SQ) }, f) end -- (room for the +, which hangs off the count bar)
	-- (round 2, both critics: the count bar fits its number, so a short one doesn't float in an empty bar; never shorter
	-- than PW_MIN)
	local pill = Look.nine(f, "bar", { Name = "Count", Position = UDim2.fromOffset(D // 2, (D - PH) // 2), Size = UDim2.fromOffset(0, PH),
		AutomaticSize = Enum.AutomaticSize.X, SliceScale = PH / 100, ZIndex = 2 })
	T.new("UISizeConstraint", { MinSize = Vector2.new(PW_MIN, PH) }, pill)
	T.new("UIPadding", { PaddingLeft = UDim.new(0, D // 2 + 7), PaddingRight = UDim.new(0, 14) }, pill)
	local disc = Look.cell(f, "disc", { Name = "Disc", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(D // 2, D // 2), Size = UDim2.fromOffset(D, D), ZIndex = 3 })
	local isz = if icon == "ticket" then 0.74 else 0.62 -- (the ticket is wide: a bigger box fills its well like the coin)
	Look.cell(disc, icon, { Name = "Icon", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(isz, isz), ZIndex = 4 })
	local t = Look.word(pill, "Text", "0", 19, { AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, PH), ZIndex = 4 })
	T.new("UIStroke", { Color = Look.STROKE, Thickness = 1.5 }, t) -- (one text treatment with the dock's words, round 2)
	if buy then
		local plus = Look.cell(pill, Look.PLUS, { Name = "Plus", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(1, 14 + 6 + SQ // 2, 0.5, 0), Size = UDim2.fromOffset(SQ, SQ),
			ScaleType = Enum.ScaleType.Stretch, ZIndex = 3 })
		-- (the "+" drawn live, two bars, nothing written into a picture)
		for _, sz in { UDim2.fromOffset(14, 3), UDim2.fromOffset(3, 14) } do
			T.new("Frame", { BackgroundColor3 = Color3.new(1, 1, 1), BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
				Size = sz, ZIndex = 4 }, plus)
		end
		local b = f :: TextButton
		-- (3 Dec 2026, the owner's hover grow: the coin disc and the + grow ~10% round their centres, HubLook.hoverable)
		Look.hoverable(b, { disc, plus })
		b.Activated:Connect(function() if okS and type(ShopUI) == "table" and ShopUI.open then ShopUI.open("coins") end end)
	end
	return t
end
local coins = counter("Coins", "coin", 1, true)
local tickets = counter("Tickets", "ticket", 2, false)

-- the gear: settings (the settings page listens through Keys, as the touch row's SETTINGS does). on a computer it's the
-- bar's last piece, centred on the counters (round 2, both critics: on its own it sat low and hung past the bar)
local gear: GuiButton? = nil
if not phone then
	local g = T.new("ImageButton", { Name = "Settings", BackgroundTransparency = 1, AutoButtonColor = false, LayoutOrder = 3,
		Size = UDim2.fromOffset(52, D), Image = "", ZIndex = 2 }, row) :: ImageButton
	local skin = Look.cell(g, "plate", { Name = "Skin", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1), ScaleType = Enum.ScaleType.Stretch, ZIndex = 2 })
	local gi = Look.cell(g, "gear", { Name = "Icon", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.7, 0.7), ZIndex = 3 })
	-- (the owner's hover grow round its centre, the lit plate: HubLook.hoverable; the bar beside it never moves)
	Look.hoverable(g, { skin, gi }, function(on: boolean) Look.setCell(skin, if on then "plate_lit" else "plate") end)
	g.Activated:Connect(function() Keys.tap(Enum.KeyCode.P) end)
	gear = g
end

local function draw()
	coins.Text = comma(tonumber(me:GetAttribute("Brass")) or 0)
	tickets.Text = comma(tonumber(me:GetAttribute("CrateTickets")) or 0)
end
for _, a in { "Brass", "CrateTickets" } do me:GetAttributeChangedSignal(a):Connect(draw) end
draw()

me:SetAttribute("TopBar", true) -- (UnlockClient's LV chip, QuestClient's wallet and JankSettings' reminder hide while it's set)
RunService.Heartbeat:Connect(function()
	local menu = (okS and type(ShopUI) == "table" and ShopUI.isOpen and ShopUI.isOpen()) or (okQ and type(QuestUI) == "table" and QuestUI.isOpen and QuestUI.isOpen())
	local lo = me:GetAttribute("LoadoutOpen")
	local show = me:GetAttribute("Zone") ~= "match" and (lo == nil or lo == false) and not menu
		and not (okSet and type(Settings) == "table" and Settings.get("hud.coins") == false) -- (3 Dec 2026: SHOW COINS & TICKETS)
	if hold.Visible ~= show then hold.Visible = show end
	if gear and gear.Visible ~= show then gear.Visible = show end
end)
end

return Bar
