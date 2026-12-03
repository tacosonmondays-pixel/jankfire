--!strict
-- ZOMBIES: the terminal's ORDERS panel and your SUPPLY (3 Dec 2026; server/ZombieOrders.luau, numbers in ZM.ORDERS).
-- The panel opens when you hold Q on the lobby terminal in a round ({k = "ordersOpen"} on the Zm remote): a row an item,
-- its price, - count +, the total, your credits, ORDER. What you ordered arrives beside the terminal next round. It
-- closes on CLOSE, after an order, or when you walk away. The supply counter sits right of the infection meter (MEDS n,
-- ANTIBODIES n, the key that uses one: the grapple's, off in a game); a phone gets a USE button. Names and numbers only.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local RunService = game:GetService("RunService")
local me = Players.LocalPlayer
local Shared = ReplicatedStorage:WaitForChild("Jankfire")
local ZM = require(Shared:WaitForChild("ZM"))
local T = require(script.Parent:WaitForChild("Theme")) :: any
local Keys = require(script.Parent:WaitForChild("Keys")) :: any
local Binds = require(script.Parent:WaitForChild("Binds")) :: any
local okSfx, Sfx = pcall(require, script.Parent:WaitForChild("Sfx"))
local zr = ReplicatedStorage:WaitForChild("JankfireRemotes"):WaitForChild("Zm") :: RemoteEvent

local function inGame(): boolean return me:GetAttribute("ZmOn") == true end
local function credits(): number return tonumber(me:GetAttribute("ZmC")) or 0 end

-- ------------------------------------------------------------ the panel
local gui = T.new("ScreenGui", { Name = "JankZmOrders", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 8, Enabled = false }, me:WaitForChild("PlayerGui"))
local hud = T.scaled(gui)
local panel = T.new("Frame", { Name = "Panel", BackgroundColor3 = T.BG, BackgroundTransparency = 0.08, BorderSizePixel = 0,
	AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(440, 360) }, hud)
T.corner(panel, 10)
T.new("UIStroke", { Thickness = 1, Color = T.EDGE, Transparency = T.EDGE_A }, panel)
local function label(parent: Instance, text: string, pos: UDim2, size: UDim2, sz: number, col: Color3?, align: Enum.TextXAlignment?): TextLabel
	local l = T.new("TextLabel", { BackgroundTransparency = 1, Position = pos, Size = size, Text = text, TextSize = sz,
		TextColor3 = col or T.TEXT, Font = Enum.Font.GothamBold, TextXAlignment = align or Enum.TextXAlignment.Left }, parent)
	pcall(function() (l :: any).FontFace = T.FONT_BOLD end)
	return l
end
local function button(parent: Instance, text: string, pos: UDim2, size: UDim2, accent: boolean?): TextButton
	local b = T.new("TextButton", { BackgroundColor3 = if accent then T.ACCENT else T.CARD, BorderSizePixel = 0, Position = pos, Size = size,
		Text = text, TextSize = 16, TextColor3 = if accent then T.INK else T.TEXT, Font = Enum.Font.GothamBold, AutoButtonColor = true }, parent)
	pcall(function() (b :: any).FontFace = T.FONT_HEAVY end)
	T.corner(b, 6)
	return b
end
label(panel, "SUPPLIES", UDim2.fromOffset(22, 14), UDim2.new(1, -44, 0, 30), 22, T.TEXT)
label(panel, "ARRIVES NEXT ROUND", UDim2.fromOffset(22, 42), UDim2.new(1, -44, 0, 18), 13, T.MUTED)
local want: { [string]: number } = {}
local rows: { [string]: { n: TextLabel, minus: TextButton, plus: TextButton } } = {}
for i, k in ZM.ORDER_LIST do
	local def = ZM.ORDERS[k]
	local y = 70 + (i - 1) * 52
	local row = T.new("Frame", { BackgroundColor3 = T.CARD, BorderSizePixel = 0, Position = UDim2.fromOffset(16, y), Size = UDim2.new(1, -32, 0, 44) }, panel)
	T.corner(row, 6)
	label(row, def.name, UDim2.fromOffset(14, 0), UDim2.new(0, 170, 1, 0), 17, T.TEXT)
	label(row, tostring(def.price), UDim2.fromOffset(186, 0), UDim2.new(0, 70, 1, 0), 16, T.ACCENT)
	local minus = button(row, "-", UDim2.new(1, -128, 0, 6), UDim2.fromOffset(32, 32))
	local n = label(row, "0", UDim2.new(1, -92, 0, 0), UDim2.new(0, 48, 1, 0), 18, T.TEXT, Enum.TextXAlignment.Center)
	local plus = button(row, "+", UDim2.new(1, -44, 0, 6), UDim2.fromOffset(32, 32))
	rows[k] = { n = n, minus = minus, plus = plus }
end
local totalL = label(panel, "", UDim2.fromOffset(22, 280), UDim2.new(0.5, -22, 0, 24), 16, T.TEXT)
local creditL = label(panel, "", UDim2.fromOffset(22, 302), UDim2.new(0.5, -22, 0, 20), 14, T.MUTED)
local orderB = button(panel, "ORDER", UDim2.new(1, -212, 0, 288), UDim2.fromOffset(110, 44), true)
local closeB = button(panel, "CLOSE", UDim2.new(1, -94, 0, 288), UDim2.fromOffset(78, 44))
local waitL = label(panel, "", UDim2.fromOffset(22, 330), UDim2.new(1, -44, 0, 18), 13, T.MUTED)
closeB.Modal = true -- (frees the mouse in first person while the panel is up)

local function pending(): { [string]: number }
	local out = {}
	local s = me:GetAttribute("ZmOrder")
	if type(s) == "string" then for k, n in string.gmatch(s, "(%a+):(%d+)") do out[k] = tonumber(n) :: number end end
	return out
end
local function refresh()
	local pend = pending()
	local total, n, had = 0, 0, 0
	for _, k in ZM.ORDER_LIST do
		total += (want[k] or 0) * ZM.ORDERS[k].price
		n += want[k] or 0
		had += pend[k] or 0
	end
	for _, k in ZM.ORDER_LIST do
		local r = rows[k]
		local c = want[k] or 0
		r.n.Text = tostring(c)
		local canMore = c + (pend[k] or 0) < ZM.ORDERS[k].max and n + had < ZM.ORDER_MAX
		r.plus.AutoButtonColor = canMore
		r.plus.TextTransparency = if canMore then 0 else 0.6
		r.minus.TextTransparency = if c > 0 then 0 else 0.6
	end
	totalL.Text = "TOTAL " .. total
	creditL.Text = "CREDITS " .. credits()
	local ok = n > 0 and total <= credits()
	orderB.BackgroundColor3 = if ok then T.ACCENT else T.TRACK
	orderB.TextColor3 = if ok then T.INK else T.DIM
	local w = {}
	for _, k in ZM.ORDER_LIST do if (pend[k] or 0) > 0 then table.insert(w, ZM.ORDERS[k].name .. " " .. pend[k]) end end
	waitL.Text = if #w > 0 then "ORDERED: " .. table.concat(w, "  ") else ""
end
for k, r in rows do
	r.plus.Activated:Connect(function()
		local pend = pending()
		local n, had = 0, 0
		for _, kk in ZM.ORDER_LIST do n += want[kk] or 0; had += pend[kk] or 0 end
		if (want[k] or 0) + (pend[k] or 0) < ZM.ORDERS[k].max and n + had < ZM.ORDER_MAX then want[k] = (want[k] or 0) + 1 end
		refresh()
	end)
	r.minus.Activated:Connect(function()
		if (want[k] or 0) > 0 then want[k] -= 1 end
		refresh()
	end)
end
local openAt: Vector3? = nil
local function close()
	gui.Enabled = false
	openAt = nil
	table.clear(want)
end
local function open()
	table.clear(want)
	local r = me.Character and me.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	openAt = if r then r.Position else nil
	refresh()
	gui.Enabled = true
end
orderB.Activated:Connect(function()
	local n = 0
	for _, k in ZM.ORDER_LIST do n += want[k] or 0 end
	if n == 0 then return end
	zr:FireServer({ k = "order", items = table.clone(want) })
end)
closeB.Activated:Connect(close)
me:GetAttributeChangedSignal("ZmC"):Connect(function() if gui.Enabled then refresh() end end)
me:GetAttributeChangedSignal("ZmOrder"):Connect(function() if gui.Enabled then refresh() end end)
RunService.Heartbeat:Connect(function()
	if not gui.Enabled then return end
	if not inGame() or me:GetAttribute("ZmDown") ~= nil then close(); return end
	local r = me.Character and me.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if r and openAt and (r.Position - openAt).Magnitude > 14 then close() end
end)

-- ------------------------------------------------------------ your supply: the counter, E, a phone's button
local sg = T.new("ScreenGui", { Name = "JankZmSupply", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 2, Enabled = false }, me:WaitForChild("PlayerGui"))
local sh = T.scaled(sg)
-- (right of the infection meter: FightHud's HP bar at 40..240, the meter at 252..338)
local plate = T.new("Frame", { Name = "Supply", BackgroundColor3 = T.BG, BackgroundTransparency = T.BG_A, BorderSizePixel = 0,
	AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 346, 1, -37), Size = UDim2.fromOffset(196, 30) }, sh)
T.corner(plate, 15)
local supL = label(plate, "", UDim2.fromOffset(12, 0), UDim2.new(1, -46, 1, 0), 14, T.TEXT)
local keyL = label(plate, "", UDim2.new(1, -34, 0, 4), UDim2.fromOffset(26, 22), 13, T.INK, Enum.TextXAlignment.Center)
keyL.BackgroundTransparency = 0; keyL.BackgroundColor3 = T.ACCENT
T.corner(keyL, 4)
local touch = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
local useB = button(sh, "USE", UDim2.new(1, -150, 1, -300), UDim2.fromOffset(70, 70), true)
useB.Visible = false
T.corner(useB, 35)
local function supUpdate()
	local meds = tonumber(me:GetAttribute("ZmMeds")) or 0
	local anti = tonumber(me:GetAttribute("ZmAnti")) or 0
	local on = inGame() and (meds > 0 or anti > 0) and me:GetAttribute("ZmFilm") ~= true and me:GetAttribute("ZmHudOff") ~= true
	sg.Enabled = on
	local t = {}
	if meds > 0 then table.insert(t, "MEDS " .. meds) end
	if anti > 0 then table.insert(t, "ANTIBODIES " .. anti) end
	supL.Text = table.concat(t, "   ")
	keyL.Text = Binds.label("grapple")
	keyL.Visible = not touch
	useB.Visible = touch
end
for _, a in { "ZmOn", "ZmMeds", "ZmAnti", "ZmFilm", "ZmHudOff" } do me:GetAttributeChangedSignal(a):Connect(supUpdate) end
supUpdate()
local function use()
	if not inGame() or me:GetAttribute("ZmDown") ~= nil then return end
	zr:FireServer({ k = "supply" })
end
useB.Activated:Connect(use)
Keys.began(function(io: any, gp: boolean)
	if gp or not inGame() or me:GetAttribute("NoGrapple") ~= true or gui.Enabled then return end
	if Binds.is("grapple", io) then use() end
end)

zr.OnClientEvent:Connect(function(x: any)
	if type(x) ~= "table" then return end
	if x.k == "ordersOpen" then open()
	elseif x.k == "orderDone" then
		if x.ok then
			if okSfx and Sfx then pcall((Sfx :: any).play, "zm_buy", nil, 0.7) end
			close()
		else
			refresh()
			waitL.Text = if x.m == "credits" then "NOT ENOUGH CREDITS" else ""
		end
	elseif x.k == "supplyUsed" then
		if okSfx and Sfx then pcall((Sfx :: any).play, "zm_medkit", nil, 0.8) end
	end
end)
