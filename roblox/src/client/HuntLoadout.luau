--!strict
-- HOUSE HUNT's LOADOUT (29 Nov, the owner: "med kit bear trap etc should all be purchasable from before the match not
-- after! when you press loadout, it should pull up a different loadout menu depending on whether you're at the house
-- hunt area"). In THE HOUSE's lobby the dock's LOADOUT (ui-mocks' LoadoutRoute), L, a pad's A, a phone's tap and the
-- back yard's tables (their LOADOUT prompt) open this instead of the game's loadout:
--   ITEM   the one thing you take into the next round: bandages, bat, pepper spray, bear trap free; medkit, taser and
--          prop gun free if you own them for good, else their coins a round (charged when the round starts, given back
--          if it stops before the hunt). The choice is kept for the rounds after, until you change it. Owned "+" ones
--          give the upgrade.
--   MOVES  PUNCH, PUSH and SUPER PUSH, each with its two dummies doing it (HuntMovePreview), owned or locked.
-- An unowned one's OWN opens the shop on it (no pop-up purchase here). The hunter never sees it (a round's gun is his).
--   HuntLoadout.open(player?) / HuntLoadout.close() / HuntLoadout.isOpen()
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UIS = game:GetService("UserInputService")
local ProximityPromptService = game:GetService("ProximityPromptService")

local HuntLoadout = {}

local me = Players.LocalPlayer
local pg = me:WaitForChild("PlayerGui")
local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
local Remote = ReplicatedStorage:WaitForChild("JankfireRemotes"):WaitForChild("Hunt") :: RemoteEvent
local function shopRow(id: string?): any
	if not id then return nil end
	local ok, Shop = pcall(function() return require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("Shop", 2)) end)
	return if ok and Shop and Shop.huntPrice then Shop.huntPrice(id) else nil
end
local function sibling(name: string): any
	local m = script.Parent:FindFirstChild(name)
	if not (m and m:IsA("ModuleScript")) then return nil end
	local ok, r = pcall(require, m)
	return if ok then r else nil
end

-- the dock's look (the owner's purple / charcoal kit): plain colours, one accent
local BG, CARD, CARD_HI = Color3.fromRGB(22, 23, 28), Color3.fromRGB(36, 37, 45), Color3.fromRGB(48, 49, 60)
local TEXT, SOFT, DIM = Color3.fromRGB(240, 241, 245), Color3.fromRGB(176, 178, 190), Color3.fromRGB(110, 112, 124)
local ACCENT, GOLD = Color3.fromRGB(150, 112, 255), Color3.fromRGB(226, 188, 92)
local FONT, FONT_B = Font.fromEnum(Enum.Font.GothamMedium), Font.fromEnum(Enum.Font.GothamBlack)

local function new(class: string, props: { [string]: any }, parent: Instance?): any
	local o = Instance.new(class)
	for k, v in props do (o :: any)[k] = v end
	if parent then o.Parent = parent end
	return o
end
local function text(parent: Instance, t: string, size: number, col: Color3, font: Font?, props: { [string]: any }?): TextLabel
	local l = new("TextLabel", { BackgroundTransparency = 1, Text = t, TextSize = size, TextColor3 = col, FontFace = font or FONT_B,
		TextXAlignment = Enum.TextXAlignment.Left, Size = UDim2.fromOffset(10, size + 6), AutomaticSize = Enum.AutomaticSize.X }, parent)
	for k, v in (props or {}) do (l :: any)[k] = v end
	return l
end
local function corner(o: Instance, r: number) new("UICorner", { CornerRadius = UDim.new(0, r) }, o) end
local function coin(parent: Instance, order: number)
	local c = new("Frame", { BackgroundColor3 = GOLD, BorderSizePixel = 0, Size = UDim2.fromOffset(12, 12), LayoutOrder = order }, parent)
	new("UICorner", { CornerRadius = UDim.new(1, 0) }, c)
	new("UIStroke", { Color = Color3.fromRGB(150, 116, 46), Thickness = 1.5 }, c)
end
local function padlock(parent: Instance, order: number)
	local f = new("Frame", { BackgroundTransparency = 1, Size = UDim2.fromOffset(12, 15), LayoutOrder = order }, parent)
	local b = new("Frame", { BackgroundColor3 = SOFT, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, 0), Size = UDim2.fromOffset(11, 8) }, f)
	corner(b, 2)
	local sh = new("Frame", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 0), Size = UDim2.fromOffset(7, 10) }, f)
	new("UICorner", { CornerRadius = UDim.new(1, 0) }, sh)
	new("UIStroke", { Color = SOFT, Thickness = 2 }, sh)
end

local gui: ScreenGui? = nil
local previews: { any } = {}
local conns: { RBXScriptConnection } = {}

function HuntLoadout.isOpen(): boolean return gui ~= nil end

function HuntLoadout.close()
	for _, h in previews do pcall(function() h.destroy() end) end
	previews = {}
	for _, c in conns do c:Disconnect() end
	conns = {}
	if gui then gui:Destroy() end
	gui = nil
	if me:GetAttribute("LoadoutOpen") == "hunt" then me:SetAttribute("LoadoutOpen", nil) end
end

local function ownsAttr(id: string?): boolean
	if not id then return true end
	return HC.ownsAttr(me, id)
end

local function build(focus: string?)
	local SH = HC.SHOP or {}
	local shopOn = HC.shopOn and HC.shopOn()
	local sg = new("ScreenGui", { Name = "HuntLoadout", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 30 }, nil)
	local dim = new("TextButton", { Name = "Dim", Text = "", AutoButtonColor = false, BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = 0.45,
		BorderSizePixel = 0, Size = UDim2.fromScale(1, 1) }, sg)
	dim.MouseButton1Click:Connect(HuntLoadout.close)
	local panel = new("Frame", { Name = "Panel", BackgroundColor3 = BG, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(820, 500), Active = true }, sg)
	corner(panel, 14)
	new("UIStroke", { Color = Color3.fromRGB(64, 62, 84), Thickness = 1.5 }, panel)
	new("UIPadding", { PaddingLeft = UDim.new(0, 22), PaddingRight = UDim.new(0, 22), PaddingTop = UDim.new(0, 16), PaddingBottom = UDim.new(0, 18) }, panel)
	-- (a phone: the same panel, smaller, fitted to the screen this gui really has, again whenever it changes; ui-mocks,
	-- v1710: the camera's viewport read the Studio window, not the phone)
	local us = new("UIScale", { Scale = 1 }, panel)
	local function fit()
		local vs = sg.AbsoluteSize
		if vs.X < 2 then vs = workspace.CurrentCamera and workspace.CurrentCamera.ViewportSize or Vector2.new(1280, 720) end
		us.Scale = math.min(1, (vs.X - 24) / 820, (vs.Y - 24) / 500)
	end
	sg:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	task.defer(fit)
	text(panel, "LOADOUT", 24, TEXT, FONT_B, { Position = UDim2.fromOffset(0, 0) })
	local x = new("TextButton", { Name = "Close", Text = "×", TextSize = 28, TextColor3 = SOFT, FontFace = FONT_B, BackgroundColor3 = CARD,
		BorderSizePixel = 0, AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, 0, 0, -2), Size = UDim2.fromOffset(36, 36) }, panel)
	corner(x, 8)
	x.MouseButton1Click:Connect(HuntLoadout.close)

	-- ITEM
	-- (3 Dec, the owner: "you can bring in as many of the items that you purchased") owned ones are all in (a tap leaves
	-- one out: HuntSkip), the FREE picks keep HuntConfig.PICKS.freeMost, rented ones as many as you can pay for; the
	-- server (HuntItems.setLoadout) keeps it, this only shows it at once
	local freeMost = (HC.PICKS and (HC.PICKS.freeMost or HC.PICKS.most)) or 2
	text(panel, ("ITEMS  ·  FREE %d"):format(freeMost), 14, SOFT, FONT_B, { Position = UDim2.fromOffset(0, 48) })
	local function isFree(id: string): boolean return not (SH.items and SH.items[id]) end
	local function ownsItem(id: string): boolean
		local own = SH.items and SH.items[id]
		return own ~= nil and shopOn == true and HC.ownsAttr(me, own, true)
	end
	local function listOf(attr: string): { string }
		local out = {}
		for x in string.gmatch(tostring(me:GetAttribute(attr) or ""), "[^,]+") do table.insert(out, x) end
		return out
	end
	local grid = new("Frame", { Name = "Items", BackgroundTransparency = 1, Position = UDim2.fromOffset(0, 72), Size = UDim2.new(1, 0, 0, 208) }, panel)
	new("UIGridLayout", { CellSize = UDim2.fromOffset(182, 96), CellPadding = UDim2.fromOffset(10, 12), SortOrder = Enum.SortOrder.LayoutOrder }, grid)
	local tiles: { [string]: { stroke: UIStroke, tick: GuiObject } } = {}
	local function mark()
		local set, out = {}, {}
		for _, id in listOf("HuntChoice") do set[id] = true end
		for _, id in listOf("HuntSkip") do out[id] = true end
		for id, t in tiles do
			local on = if ownsItem(id) then not out[id] else set[id] == true
			t.stroke.Color = if on then ACCENT else Color3.fromRGB(56, 56, 70)
			t.stroke.Thickness = if on then 2.5 else 1
			t.tick.Visible = on
		end
	end
	for i, it in (HC.PICKS and HC.PICKS.items or {}) do
		local unlock = if shopOn then (SH.items and SH.items[it.id]) else nil
		local owned = unlock == nil or ownsAttr(unlock)
		local plus = unlock ~= nil and ownsAttr(unlock .. "_plus")
		local t = new("TextButton", { Name = it.id, Text = "", AutoButtonColor = false, BackgroundColor3 = CARD, BorderSizePixel = 0, LayoutOrder = i }, grid)
		corner(t, 10)
		local st = new("UIStroke", { Color = Color3.fromRGB(56, 56, 70), Thickness = 1, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, t)
		new("UIPadding", { PaddingLeft = UDim.new(0, 12), PaddingRight = UDim.new(0, 10), PaddingTop = UDim.new(0, 10), PaddingBottom = UDim.new(0, 10) }, t)
		text(t, if plus then it.name .. "+" else it.name, 15, TEXT, FONT_B, { Position = UDim2.fromOffset(0, 0) })
		local line = new("Frame", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 0, 1, 0), Size = UDim2.new(1, 0, 0, 22) }, t)
		new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, 5), SortOrder = Enum.SortOrder.LayoutOrder }, line)
		if unlock == nil then
			text(line, "FREE", 13, SOFT, FONT_B, { LayoutOrder = 1 })
		elseif owned then
			text(line, "OWNED", 13, ACCENT, FONT_B, { LayoutOrder = 1 })
		else
			local row = shopRow(unlock)
			local per = row and tonumber(row.perRound)
			if per then coin(line, 1); text(line, tostring(per) .. " A ROUND", 13, GOLD, FONT_B, { LayoutOrder = 2 }) end
			if row and row.robux then
				local own = new("TextButton", { Text = "OWN", TextSize = 12, TextColor3 = TEXT, FontFace = FONT_B, BackgroundColor3 = CARD_HI,
					BorderSizePixel = 0, Size = UDim2.fromOffset(46, 22), LayoutOrder = 3 }, line)
				corner(own, 6)
				own.MouseButton1Click:Connect(function()
					HuntLoadout.close()
					local Shop = sibling("ShopUI")
					if Shop and Shop.open then pcall(Shop.open, nil, unlock) end
				end)
			end
		end
		local tick = new("Frame", { Name = "Tick", BackgroundColor3 = ACCENT, BorderSizePixel = 0, AnchorPoint = Vector2.new(1, 0),
			Position = UDim2.new(1, 0, 0, 0), Size = UDim2.fromOffset(12, 12), Visible = false }, t)
		new("UICorner", { CornerRadius = UDim.new(1, 0) }, tick)
		tiles[it.id] = { stroke = st, tick = tick }
		local id = it.id
		t.MouseButton1Click:Connect(function()
			-- (at once here, the same way the server does it; the server keeps it)
			if ownsItem(id) then
				local sk = listOf("HuntSkip")
				local at = table.find(sk, id)
				if at then table.remove(sk, at) else table.insert(sk, id) end
				table.sort(sk)
				me:SetAttribute("HuntSkip", if #sk > 0 then table.concat(sk, ",") else nil)
			else
				local list = listOf("HuntChoice")
				local at = table.find(list, id)
				if at then table.remove(list, at) else
					table.insert(list, id)
					if isFree(id) then
						local frees = 0
						for _, x in list do if isFree(x) then frees += 1 end end
						while frees > freeMost do
							for i, x in list do if isFree(x) then table.remove(list, i); frees -= 1; break end end
						end
					end
				end
				me:SetAttribute("HuntChoice", if #list > 0 then table.concat(list, ",") else nil)
			end
			Remote:FireServer("loadout", id)
			mark()
		end)
	end
	mark()
	table.insert(conns, me:GetAttributeChangedSignal("HuntChoice"):Connect(mark))
	table.insert(conns, me:GetAttributeChangedSignal("HuntSkip"):Connect(mark))

	-- MOVES
	text(panel, "MOVES", 14, SOFT, FONT_B, { Position = UDim2.fromOffset(0, 296) })
	local mv = new("Frame", { Name = "Moves", BackgroundTransparency = 1, Position = UDim2.fromOffset(0, 320), Size = UDim2.new(1, 0, 0, 146) }, panel)
	new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0, 12), SortOrder = Enum.SortOrder.LayoutOrder }, mv)
	local Prev = sibling("HuntMovePreview")
	local MOVES = { { "punch", SH.moves and SH.moves.punch, "PUNCH" }, { "push", SH.moves and SH.moves.push, "PUSH" }, { "superpush", SH.moves and SH.moves.super, "SUPER PUSH" } }
	for i, m in MOVES do
		local unlock = if shopOn then m[2] else nil
		local owned = unlock == nil or ownsAttr(unlock)
		local card = new("Frame", { BackgroundColor3 = CARD, BorderSizePixel = 0, Size = UDim2.fromOffset(248, 146), LayoutOrder = i }, mv)
		corner(card, 10)
		local stage = new("Frame", { Name = "Stage", BackgroundTransparency = 1, Position = UDim2.fromOffset(8, 8), Size = UDim2.new(1, -16, 0, 98), ClipsDescendants = true }, card)
		corner(stage, 8)
		if Prev and Prev.mount then
			local ok, h = pcall(Prev.mount, stage, m[1], { bg = CARD_HI })
			if ok and h then table.insert(previews, h) end
		end
		local line = new("Frame", { BackgroundTransparency = 1, Position = UDim2.new(0, 12, 1, -34), Size = UDim2.new(1, -24, 0, 26) }, card)
		new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, 6), SortOrder = Enum.SortOrder.LayoutOrder }, line)
		text(line, m[3], 15, if owned then TEXT else SOFT, FONT_B, { LayoutOrder = 1 })
		if unlock and owned then
			text(line, "OWNED", 12, ACCENT, FONT_B, { LayoutOrder = 2 })
		elseif unlock then
			padlock(line, 2)
			local row = shopRow(unlock)
			if row and (row.robux or row.coins) then
				local own = new("TextButton", { Text = "OWN", TextSize = 12, TextColor3 = TEXT, FontFace = FONT_B, BackgroundColor3 = CARD_HI,
					BorderSizePixel = 0, Size = UDim2.fromOffset(46, 22), LayoutOrder = 3 }, line)
				corner(own, 6)
				local id = unlock
				own.MouseButton1Click:Connect(function()
					HuntLoadout.close()
					local Shop = sibling("ShopUI")
					if Shop and Shop.open then pcall(Shop.open, nil, id) end
				end)
			end
		end
	end
	if focus == "moves" then panel.Position = UDim2.fromScale(0.5, 0.5) end
	sg.Parent = pg
	return sg
end

-- open it (the dock's LOADOUT in THE HOUSE's lobby; focus = an item's id or "moves", from a table's prompt)
function HuntLoadout.open(_p: Player?, focus: string?)
	if gui then HuntLoadout.close(); return end -- (a second press closes it)
	if me:GetAttribute("Hunt") ~= "lobby" then return end -- (the lobby only: a round has its item and the hunter his gun)
	me:SetAttribute("LoadoutOpen", "hunt")
	gui = build(focus)
end

-- the back yard's tables: their LOADOUT prompt opens it (on that item, or the moves)
ProximityPromptService.PromptTriggered:Connect(function(pr: ProximityPrompt)
	local f = pr:GetAttribute("HuntLoadout")
	if f == nil then return end
	if gui then return end
	HuntLoadout.open(me, if type(f) == "string" then f else nil)
end)
UIS.InputBegan:Connect(function(io: InputObject, gp: boolean)
	if gp or not gui then return end
	if io.KeyCode == Enum.KeyCode.Escape or io.KeyCode == Enum.KeyCode.ButtonB then HuntLoadout.close() end
end)
-- leaving the lobby (a round starting, the house left) closes it
me:GetAttributeChangedSignal("Hunt"):Connect(function() if me:GetAttribute("Hunt") ~= "lobby" then HuntLoadout.close() end end)

return HuntLoadout
