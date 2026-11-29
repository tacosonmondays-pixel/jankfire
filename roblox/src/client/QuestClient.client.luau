-- the ways into the QUESTS screen (QuestUI.luau has it): the U key, any ProximityPrompt with the attribute QuestsOpen (the
-- hub's Dune), and the QUESTS button over PLAY (hub only, like the
-- other buttons in that column), the wallet in the top-right corner (Brass and Crate Tickets, from the player
-- attributes Quests.luau keeps), and the toasts the server pushes when a quest finishes or a weekly step pays.
-- a test hook (Play tests driven from Studio, which can't call into this script's modules): set the local player's
-- attribute QuestTest to "open", "close", "toast" (a made-up quest toast), "step" (a made-up weekly toast),
-- "reroll:<slot>", "fake:844x390" (a phone-sized box), "real" or "scroll:<y>"
local Players = game:GetService("Players")
local UIS = game:GetService("UserInputService")
local RunService = game:GetService("RunService")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local QuestUI = require(script.Parent:WaitForChild("QuestUI"))
local T = require(script.Parent:WaitForChild("Theme"))

local me = Players.LocalPlayer
local pg = me:WaitForChild("PlayerGui")

UIS.InputBegan:Connect(function(io, gp)
	if io.KeyCode ~= Enum.KeyCode.U or UIS:GetFocusedTextBox() then return end
	if gp and not QuestUI.isOpen() then return end
	-- (another menu up: the loadout, the shop, a card. only one at a time)
	if not QuestUI.isOpen() and me:GetAttribute("LoadoutOpen") then return end
	QuestUI.toggle()
end)

-- any ProximityPrompt carrying the attribute QuestsOpen (or QuestOpen) = true opens the panel: the hub's Dune ("Dune is
-- the quests guy")
ProximityPromptService.PromptTriggered:Connect(function(prompt, who)
	if who ~= me or (prompt:GetAttribute("QuestsOpen") ~= true and prompt:GetAttribute("QuestOpen") ~= true) then return end
	QuestUI.open()
end)

-- the server's pushes
task.spawn(function()
	local push = ReplicatedStorage:WaitForChild("JankfireRemotes"):WaitForChild("QuestPush", 60) :: RemoteEvent?
	if not push then return end
	push.OnClientEvent:Connect(function(msg: any)
		if type(msg) ~= "table" then return end
		if msg.t == "state" then QuestUI.setState(msg.state)
		else QuestUI.toast(msg) end
	end)
end)

me:GetAttributeChangedSignal("QuestTest"):Connect(function()
	local v = me:GetAttribute("QuestTest")
	if type(v) ~= "string" or v == "" then return end
	me:SetAttribute("QuestTest", nil)
	local cmd, rest = string.match(v, "^(%a+):?(.*)$")
	if cmd == "open" then QuestUI.open()
	elseif cmd == "close" then QuestUI.close()
	elseif cmd == "toast" then QuestUI.toast({ t = "done", text = "Get 10 kills", brass = 30, pts = 1 })
	elseif cmd == "step" then QuestUI.toast({ t = "step", tix = 1 })
	elseif cmd == "reroll" then QuestUI.reroll(tonumber(rest) or 1)
	elseif cmd == "scroll" then QuestUI.scrollTo(tonumber(rest) or 0)
	elseif cmd == "fake" then
		local w, h = string.match(rest or "", "^(%d+)x(%d+)$")
		if w then QuestUI.fakeScreen(Vector2.new(tonumber(w) :: number, tonumber(h) :: number)) end
	elseif cmd == "real" then QuestUI.fakeScreen(nil)
	end
end)

-- ------------------------------------------------------------------ the button, under PLAY (the stack's order: HubStack)
local hud = T.new("ScreenGui", { Name = "JankQuestsButton", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 6, ZIndexBehavior = Enum.ZIndexBehavior.Sibling }, pg)
local root = T.scaled(hud)
local face = T.new("TextButton", {
	Name = "Quests", AutoButtonColor = false, BackgroundColor3 = T.BG, BackgroundTransparency = T.BG_A, BorderSizePixel = 0,
	Position = require(script.Parent:WaitForChild("HubStack")).pos("Quests"), Size = UDim2.fromOffset(136, 36), FontFace = T.FONT_BOLD, TextSize = 13, Text = "QUESTS",
	TextColor3 = T.TEXT, TextXAlignment = Enum.TextXAlignment.Left,
}, root)
T.corner(face); T.edge(face)
T.new("UIPadding", { PaddingLeft = UDim.new(0, 42) }, face)
T.key(face, "U", UDim2.fromOffset(-34, 7))
-- (27 Nov 2026: the look is HubStack.style's: the hub menu in A PLATE, the owner's pick from the ui-mocks sheet)
require(script.Parent:WaitForChild("HubStack")).style(face, "Quests")
-- something new (QuestNews): a small amber dot on the button's top right corner
local dot = T.new("Frame", { Name = "News", BorderSizePixel = 0, BackgroundColor3 = T.ACCENT, AnchorPoint = Vector2.new(0.5, 0.5),
	Position = UDim2.new(1, -2, 0, 2), Size = UDim2.fromOffset(8, 8), Visible = false }, face)
T.corner(dot, 99)
-- today's quests done, 0/3..3/3
local count = T.text(face, "Done", "0/3", 12, T.MUTED, T.FONT_BOLD, Enum.TextXAlignment.Right)
count.Position = UDim2.fromOffset(0, 0)
count.Size = UDim2.new(1, -12, 1, 0)
face.MouseButton1Click:Connect(function() QuestUI.open() end)
count.TextColor3 = Color3.new(1, 1, 1); count.TextTransparency = 0.3; count.TextStrokeTransparency = 0.8; count.FontFace = T.FONT_HEAVY; count.TextSize = 15

-- ------------------------------------------------------------------ the wallet, top right
-- (its own ScreenGui: on a phone TouchControls moves JankQuestsButton.Scaled's one child, the button, into its right-
-- hand stack. the wallet sits at y 58 on every screen: under the touch row of EMOTE / SETTINGS pills on a phone (agreed
-- 17 Nov) and under the settings pill on a computer)
local walletGui = T.new("ScreenGui", { Name = "JankQuestsWallet", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 6, ZIndexBehavior = Enum.ZIndexBehavior.Sibling }, pg)
local wallet = T.plate(T.scaled(walletGui), "Wallet", UDim2.new(1, -24, 0, 47), UDim2.fromOffset(0, 32)) -- (27 Nov, ui-mocks round 10: centred on the XP row's line)
wallet.AnchorPoint = Vector2.new(1, 0)
wallet.AutomaticSize = Enum.AutomaticSize.X
T.new("UIPadding", { PaddingLeft = UDim.new(0, 12), PaddingRight = UDim.new(0, 12) }, wallet)
local line = QuestUI.row(wallet, 0, 4, 24, { { icon = "brass", s = 16 }, { text = "0", size = 14, font = T.FONT_HEAVY }, { gap = 10 },
	{ icon = "tix", s = 16 }, { text = "0", size = 14, font = T.FONT_HEAVY } })
line.Position = UDim2.fromOffset(0, 4)
-- (27 Nov 2026, A PLATE: the wallet's numbers white on a soft dark plate, so a bright sign behind it can't take them)
wallet.BackgroundColor3 = Color3.fromRGB(20, 20, 24); wallet.BackgroundTransparency = 0.45
do local st = wallet:FindFirstChildOfClass("UIStroke"); if st then st.Enabled = false end end
for _, c in line:GetChildren() do
	if c:IsA("TextLabel") then c.TextColor3 = Color3.new(1, 1, 1); c.TextStrokeTransparency = 0.75; c.TextSize = 16 end
end
-- (a click on the wallet opens the shop's COINS tab: the owner, 18 Nov; the shop session)
local walletOpen = T.new("TextButton", { Name = "Open", BackgroundTransparency = 1, Text = "", Size = UDim2.fromScale(1, 1), ZIndex = 5 }, wallet)
walletOpen.MouseButton1Click:Connect(function()
	local ok, S = pcall(require, script.Parent:WaitForChild("ShopUI"))
	if ok and type(S) == "table" and type((S :: any).open) == "function" then (S :: any).open("coins") end
end)
local function texts(): { TextLabel }
	local out = {}
	for _, c in line:GetChildren() do if c:IsA("TextLabel") then table.insert(out, c) end end
	table.sort(out, function(a, b) return a.LayoutOrder < b.LayoutOrder end)
	return out
end
local function refresh()
	local t = texts()
	if t[1] then t[1].Text = QuestUI.comma(tonumber(me:GetAttribute("Brass")) or 0) end
	if t[2] then t[2].Text = QuestUI.comma(tonumber(me:GetAttribute("CrateTickets")) or 0) end
	local news = me:GetAttribute("QuestNews") == true
	count.Text = if news then " NEW " else ("%d/3 DONE"):format(tonumber(me:GetAttribute("QuestsDone")) or 0)
	count.AutomaticSize = Enum.AutomaticSize.X
	count.AnchorPoint = Vector2.new(0, 0.5); count.Size = UDim2.fromOffset(0, 18)
	task.spawn(function() -- (round 6: just after the word QUESTS; the word's width from TextService, free of the HUD's scale)
		local ok, v = pcall(function()
			local p = Instance.new("GetTextBoundsParams")
			p.Text = face.Text; p.Font = face.FontFace; p.Size = face.TextSize; p.Width = 1000
			return game:GetService("TextService"):GetTextBoundsAsync(p)
		end)
		if not face:GetAttribute("HubLook") then count.Position = UDim2.new(0, if ok and v then math.ceil(v.X) + 12 else 110, 0.5, 0) end
	end)
	count.BackgroundColor3 = Color3.fromRGB(245, 221, 138); count.BackgroundTransparency = if news then 0 else 1 -- (round 7: Butter, the one accent; bone read as a debug label)
	do local st = count:FindFirstChildOfClass("UIStroke"); if st then st.Enabled = false end end
	count.TextColor3 = if news then Color3.fromRGB(29, 31, 35) else Color3.new(1, 1, 1)
	count.TextStrokeTransparency = if news then 1 else 0.8
	count.TextTransparency = if (tonumber(me:GetAttribute("QuestsDone")) or 0) >= 3 then 0 else 0.3 -- (A: all three done = full white)
	dot.Visible = false -- (27 Nov: NEW in the count says it)
	local hl = face:GetAttribute("HubLook")
	if hl then -- (28 Nov 2026, the owner's mock (HubLook): the stack's pill has n/3 or NEW at its right end; the dock a live red "!")
		local Look = require(script.Parent:WaitForChild("HubLook")) :: any
		local badge = (face:FindFirstChild("Badge") or Look.badge(face, if hl == "dock" then 22 else 20)) :: Frame
		badge.ZIndex = face.ZIndex + 3
		if hl == "dock" then
			count.Visible = false
			badge.AnchorPoint = Vector2.new(1, 0); badge.Position = UDim2.new(1, 2, 0, -8)
			badge.Visible = news
		else
			badge.Visible = false
			count.Visible = true
			count.Text = if news then " NEW " else ("%d/3"):format(tonumber(me:GetAttribute("QuestsDone")) or 0)
			count.FontFace = Look.DISPLAY; count.TextSize = 15; count.ZIndex = face.ZIndex + 2
			count.AnchorPoint = Vector2.new(1, 0.5); count.Position = UDim2.new(1, -30, 0.5, 0)
		end
	end
end
for _, a in { "Brass", "CrateTickets", "QuestsDone", "QuestNews" } do me:GetAttributeChangedSignal(a):Connect(refresh) end
for _, prop in { "Text", "FontFace", "TextSize" } do face:GetPropertyChangedSignal(prop):Connect(refresh) end -- (HubStack styles the word later)
refresh()

RunService.Heartbeat:Connect(function()
	local ready = me:GetAttribute("QuestSave") ~= nil and me:GetAttribute("QuestSave") ~= "loading"
	local show = ready and not QuestUI.isOpen() and not me:GetAttribute("LoadoutOpen") and me:GetAttribute("Zone") ~= "match"
	if face.Visible ~= show then face.Visible = show end
	local wshow = show and me:GetAttribute("TopBar") ~= true -- (28 Nov 2026: the hub's top bar (HubTopBar) shows the money)
	if wallet.Visible ~= wshow then wallet.Visible = wshow end
end)
