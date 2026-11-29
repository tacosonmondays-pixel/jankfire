--!strict
-- The hub's top bar from the owner's mock (28 Nov 2026, HubLook): LV, the XP numbers and bar, coins, tickets, and the
-- settings gear, all live (the mock's numbers were cut out of its art). On a computer it sits top right with the gear;
-- on a phone top left, a size down, without the gear (the touch row has SETTINGS). It takes the place of the LV chip
-- (UnlockClient), the wallet (QuestClient) and the SETTINGS reminder (JankSettings): it sets the LocalPlayer attribute
-- TopBar, and they hide while it's set. Until HubLook's art is uploaded it isn't built and the old ones stay.
-- (a ModuleScript HubStack starts once, with the hub's first button: Bar.start())
local Bar = {}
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
local Ranks = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("Ranks")) :: any
local okS, ShopUI = pcall(function() return require(script.Parent:WaitForChild("ShopUI", 10) :: ModuleScript) :: any end)
local okQ, QuestUI = pcall(function() return require(script.Parent:WaitForChild("QuestUI", 10) :: ModuleScript) :: any end)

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

-- the bar: the cut pill, its contents in a row
local H = 54
-- (29 Nov 2026, the owner after the first Play photos: "can the level bar and stuff be smaller on the top right by a
-- bit?" the bar and its gear are drawn as one, 17% smaller on a computer; a phone's a little smaller than its 0.82 was,
-- no more, so the XP numbers stay readable)
local K = if phone then 0.76 else 0.83
local hold = T.new("Frame", { Name = "Bar", BackgroundTransparency = 1, AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, H) }, root)
T.new("UIScale", { Name = "Size", Scale = K }, hold)
if phone then
	-- (clear of Roblox's own buttons at the top left: GuiService.TopbarInset is the free strip right of them, in screen
	-- points; the root's own UIScale turns that into this frame's offsets)
	hold.AnchorPoint = Vector2.new(0, 0)
	local GS = game:GetService("GuiService")
	local rs = root:FindFirstChildOfClass("UIScale")
	local function place()
		local k = if rs and rs.Scale > 0 then rs.Scale else 1
		hold.Position = UDim2.fromOffset(math.max(118, math.ceil((GS.TopbarInset.Min.X + 8) / k)), 8)
	end
	-- (a Studio test's phone-sized box, TouchControls' "fake:WxH", moves this whole Scaled frame into the box already)
	GS:GetPropertyChangedSignal("TopbarInset"):Connect(place)
	if rs then rs:GetPropertyChangedSignal("Scale"):Connect(place) end
	place()
else
	hold.AnchorPoint = Vector2.new(1, 0); hold.Position = UDim2.new(1, -24 - math.floor(H * 1.25 * K) - 7, 0, 12)
end
Look.nine(hold, "bar", { Name = "Skin", Size = UDim2.fromScale(1, 1), SliceScale = H / 100 }) -- (the round ends kept round at this height)
local row = T.new("Frame", { Name = "Row", BackgroundTransparency = 1, AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, H), ZIndex = 2 }, hold)
T.new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0, 16) }, row)
T.new("UIPadding", { PaddingLeft = UDim.new(0, 26), PaddingRight = UDim.new(0, 28) }, row)

local function auto(name: string, order: number): Frame
	return T.new("Frame", { Name = name, BackgroundTransparency = 1, AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, H), LayoutOrder = order, ZIndex = 2 }, row)
end
-- LV n
local lv = Look.word(auto("Level", 1), "Text", "LV 1", 27, { AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, H), ZIndex = 3 })
-- the XP: its numbers over the bar
local xp = T.new("Frame", { Name = "Xp", BackgroundTransparency = 1, Size = UDim2.fromOffset(196, H), LayoutOrder = 2, ZIndex = 2 }, row)
local xpText = Look.word(xp, "Text", "0 / 0 XP", 13, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -4, 0, 9), Size = UDim2.new(1, 0, 0, 15),
	TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 3 })
local track = Look.nine(xp, "xp_track", { Position = UDim2.fromOffset(0, 28), Size = UDim2.new(1, 0, 0, 13), SliceScale = 13 / 36, ZIndex = 3 })
local fill = Look.nine(track, "xp_fill", { Size = UDim2.fromScale(0.5, 1), SliceScale = 13 / 36, ZIndex = 4 })
-- the slash between the XP and the money, drawn live
local div = auto("Divider", 3)
div.Size = UDim2.fromOffset(10, H); div.AutomaticSize = Enum.AutomaticSize.None
T.new("Frame", { Name = "Slash", BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = 0.55, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5),
	Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(2, 30), Rotation = 16, ZIndex = 3 }, div)
-- coins, tickets: an icon and the number (a click opens the shop's COINS)
local function money(name: string, icon: string, iw: number, ih: number, order: number): TextLabel
	-- (the pill is the button itself: a click-catcher sized 1,1 inside it was laid out by its UIListLayout and fed the
	-- automatic size back into itself, 29 Nov Play test: the bar came out 3,400 px wide)
	local f = T.new("TextButton", { Name = name, BackgroundTransparency = 1, Text = "", AutoButtonColor = false, AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromOffset(0, H), LayoutOrder = order, ZIndex = 2 }, row) :: TextButton
	T.new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0, 8) }, f)
	Look.cell(f, icon, { Size = UDim2.fromOffset(iw, ih), LayoutOrder = 1, ZIndex = 3 })
	local t = Look.word(f, "Text", "0", 25, { AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, H), LayoutOrder = 2, ZIndex = 3 })
	f.Activated:Connect(function() if okS and type(ShopUI) == "table" and ShopUI.open then ShopUI.open("coins") end end)
	return t
end
local coins = money("Coins", "coin", 30, 30, 4) -- (the icons are cut to their edges: these boxes are the icons' own size)
local tickets = money("Tickets", "ticket", 40, 30, 5)

-- the gear: settings (the settings page listens through Keys, as the touch row's SETTINGS does)
local gear: GuiButton? = nil
if not phone then
	local g = T.new("ImageButton", { Name = "Settings", BackgroundTransparency = 1, AutoButtonColor = false, AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -24, 0, 12),
		Size = UDim2.fromOffset(math.floor(H * 1.25), H), Image = "" }, root) :: ImageButton
	local skin = Look.cell(g, "plate", { Name = "Skin", Size = UDim2.fromScale(1, 1), ScaleType = Enum.ScaleType.Stretch })
	Look.cell(g, "gear", { Name = "Icon", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.7, 0.7), ZIndex = 2 })
	local pop = T.new("UIScale", { Scale = K }, g) :: UIScale -- (the bar's size, a touch bigger under the pointer)
	g.MouseEnter:Connect(function() pop.Scale = K * 1.06; Look.setCell(skin, "plate_lit") end)
	g.MouseLeave:Connect(function() pop.Scale = K; Look.setCell(skin, "plate") end)
	g.Activated:Connect(function() Keys.tap(Enum.KeyCode.P) end)
	gear = g
end

local function draw()
	local r = Ranks.of(me:GetAttribute("Xp"))
	local level = me:GetAttribute("Level")
	lv.Text = "LV " .. tostring(if type(level) == "number" then level else r.level)
	xpText.Text = ("%s / %s XP"):format(comma(r.into), comma(r.need))
	fill.Size = UDim2.fromScale(math.clamp(r.progress, 0, 1), 1)
	fill.Visible = r.progress > 0.02
	coins.Text = comma(tonumber(me:GetAttribute("Brass")) or 0)
	tickets.Text = comma(tonumber(me:GetAttribute("CrateTickets")) or 0)
end
for _, a in { "Xp", "Level", "Brass", "CrateTickets" } do me:GetAttributeChangedSignal(a):Connect(draw) end
draw()

me:SetAttribute("TopBar", true) -- (UnlockClient's LV chip, QuestClient's wallet and JankSettings' reminder hide while it's set)
RunService.Heartbeat:Connect(function()
	local menu = (okS and type(ShopUI) == "table" and ShopUI.isOpen and ShopUI.isOpen()) or (okQ and type(QuestUI) == "table" and QuestUI.isOpen and QuestUI.isOpen())
	local show = me:GetAttribute("Zone") ~= "match" and me:GetAttribute("LoadoutOpen") ~= true and not menu
	if hold.Visible ~= show then hold.Visible = show end
	if gear and gear.Visible ~= show then gear.Visible = show end
end)
end

return Bar
