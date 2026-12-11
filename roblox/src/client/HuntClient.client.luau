--!strict
-- HOLDOUT on your screen (26 Nov 2026; roblox/docs/HUNT.md section 8). Stage 1, THE HOUSE:
--   * the round board on the hall wall (a SurfaceGui on the house's Hunt.Board part): the state of the next round and
--     how many are in the house (ReplicatedStorage attributes HuntPhase, HuntPlayers, HuntNext)
--   * the moves' keys, a quiet strip at the bottom: for a few seconds after you walk in, and while KEYS (H) is held
--   * arriving from the PLAY screen's HOLDOUT card closes the PLAY screen
-- No flavour text: the board says the state of play, the strip says the keys.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UIS = game:GetService("UserInputService")
local RunService = game:GetService("RunService")

local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
local T = require(script.Parent:WaitForChild("Theme")) :: any
local Binds = require(script.Parent:WaitForChild("Binds")) :: any

local me = Players.LocalPlayer
local pg = me:WaitForChild("PlayerGui")

local function new(cls: string, props: { [string]: any }, parent: Instance?): any
	local o = Instance.new(cls)
	for k, v in props do (o :: any)[k] = v end
	if parent then o.Parent = parent end
	return o
end
local function label(parent: Instance, text: string, size: number, color: Color3, font: Font, align: Enum.TextXAlignment?): TextLabel
	return new("TextLabel", { BackgroundTransparency = 1, Text = text, TextSize = size, TextColor3 = color, FontFace = font,
		TextXAlignment = align or Enum.TextXAlignment.Left, TextYAlignment = Enum.TextYAlignment.Center }, parent)
end

-- ------------------------------------------------------------------ the board
local board: SurfaceGui? = nil
local bigLine: TextLabel? = nil
local subLine: TextLabel? = nil
local function buildBoard(part: BasePart)
	if board then board:Destroy() end
	local g = new("SurfaceGui", { Name = "HuntBoard", Face = Enum.NormalId.Front, Adornee = part, PixelsPerStud = 60,
		SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud, LightInfluence = 0.15, Brightness = 1.4, ResetOnSpawn = false,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling }, pg)
	local plate = new("Frame", { BackgroundColor3 = T.BG, BackgroundTransparency = 0, BorderSizePixel = 0, Size = UDim2.fromScale(1, 1) }, g)
	local pad = new("UIPadding", { PaddingLeft = UDim.new(0, 34), PaddingRight = UDim.new(0, 34), PaddingTop = UDim.new(0, 26), PaddingBottom = UDim.new(0, 26) }, plate)
	local top = label(plate, HC.TITLE, 30, T.MUTED, T.FONT_TITLE)
	top.Size = UDim2.new(1, 0, 0, 40)
	new("Frame", { BackgroundColor3 = T.ACCENT, BorderSizePixel = 0, Position = UDim2.fromOffset(0, 48), Size = UDim2.fromOffset(56, 4) }, plate)
	local big = label(plate, "", 50, T.TEXT, T.FONT_TITLE)
	big.Position = UDim2.fromOffset(0, 96); big.Size = UDim2.new(1, 0, 0, 120); big.TextWrapped = true
	local sub = label(plate, "", 30, T.SOFT, T.FONT_BOLD)
	sub.AnchorPoint = Vector2.new(0, 1); sub.Position = UDim2.new(0, 0, 1, 0); sub.Size = UDim2.new(1, 0, 0, 44)
	board, bigLine, subLine = g, big, sub
	_ = pad
end
local function refreshBoard()
	if not (bigLine and subLine) then return end
	local n = tonumber(ReplicatedStorage:GetAttribute("HuntPlayers")) or 0
	local phase = ReplicatedStorage:GetAttribute("HuntPhase")
	local nextT = ReplicatedStorage:GetAttribute("HuntNext")
	local need = HC.ROUND.minPlayers
	if phase == "starting" and type(nextT) == "number" then
		bigLine.Text = ("NEXT ROUND IN %d"):format(math.max(0, math.ceil(nextT - workspace:GetServerTimeNow())))
	elseif phase == "round" then
		-- (owner, 28 Nov: "If one is currently active you walk around the house buying time") the running round's
		-- state for those waiting: its phase, the time left, the survivors left (numbers, no flavour text)
		local rp = ReplicatedStorage:GetAttribute("HuntRoundPhase")
		local re = ReplicatedStorage:GetAttribute("HuntRoundEnd")
		local left = ReplicatedStorage:GetAttribute("HuntLeft")
		local name = if rp == "hide" then "HIDE" elseif rp == "hunt" then (if ReplicatedStorage:GetAttribute("HuntFightBack") then "FIGHT BACK" else "HUNT") else "ROUND IN PLAY"
		local clock = ""
		if type(re) == "number" then
			local s = math.max(0, math.ceil(re - workspace:GetServerTimeNow()))
			clock = ("  %d:%02d"):format(s // 60, s % 60)
		end
		bigLine.Text = name .. clock
		subLine.Text = (if type(left) == "number" then ("%d SURVIVORS LEFT · "):format(left) else "") .. ("%d WAITING · NEXT ROUND AFTER"):format(n)
		return
	else
		bigLine.Text = "WAITING FOR PLAYERS"
	end
	subLine.Text = if n >= need then ("%d IN THE HOUSE"):format(n) else ("%d IN THE HOUSE · %d TO START"):format(n, need)
end
task.spawn(function()
	local map = workspace:WaitForChild("Map")
	local house = map:WaitForChild(HC.HOUSE, 120)
	local hf = house and house:WaitForChild("Hunt", 60)
	local b = hf and hf:WaitForChild("Board", 30)
	if b and b:IsA("BasePart") then buildBoard(b); refreshBoard() end
end)
ReplicatedStorage:GetAttributeChangedSignal("HuntPlayers"):Connect(refreshBoard)
ReplicatedStorage:GetAttributeChangedSignal("HuntPhase"):Connect(refreshBoard)
ReplicatedStorage:GetAttributeChangedSignal("HuntLeft"):Connect(refreshBoard)
local acc = 0
RunService.Heartbeat:Connect(function(dt)
	acc += dt
	if acc < 0.5 then return end
	acc = 0
	local ph = ReplicatedStorage:GetAttribute("HuntPhase")
	if ph == "starting" or ph == "round" then refreshBoard() end -- (a running round's clock ticks too)
end)

-- (29 Nov) HOUSE HUNT's loadout menu, loaded now so the back yard tables' LOADOUT prompts open it (the dock's LOADOUT
-- reaches it through ui-mocks' LoadoutRoute)
task.defer(function()
	local m = script.Parent:FindFirstChild("HuntLoadout")
	if m and m:IsA("ModuleScript") then pcall(require, m) end
end)

-- ------------------------------------------------------------------ the keys strip
local strip = new("ScreenGui", { Name = "HuntKeys", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 4, Enabled = false }, pg)
local row = new("Frame", { BackgroundColor3 = T.BG, BackgroundTransparency = T.BG_A, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 1),
	Position = UDim2.new(0.5, 0, 1, -28), Size = UDim2.fromOffset(10, 40), AutomaticSize = Enum.AutomaticSize.X }, strip)
new("UICorner", { CornerRadius = UDim.new(0, T.RADIUS) }, row)
new("UIPadding", { PaddingLeft = UDim.new(0, 14), PaddingRight = UDim.new(0, 14) }, row)
new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, 16),
	SortOrder = Enum.SortOrder.LayoutOrder }, row)
-- (29 Nov: the owner's unlocks) a drawn padlock, and a price chip: coins (a drawn coin) or Robux (the font's glyph)
local function padlock(parent: Instance, order: number, col: Color3)
	local f = new("Frame", { BackgroundTransparency = 1, Size = UDim2.fromOffset(14, 18), LayoutOrder = order }, parent)
	local body = new("Frame", { BackgroundColor3 = col, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -1),
		Size = UDim2.fromOffset(12, 9) }, f)
	new("UICorner", { CornerRadius = UDim.new(0, 2) }, body)
	local sh = new("Frame", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 1), Size = UDim2.fromOffset(8, 11) }, f)
	new("UICorner", { CornerRadius = UDim.new(1, 0) }, sh)
	new("UIStroke", { Color = col, Thickness = 2 }, sh)
	return f
end
local function priceChip(parent: Instance, order: number, coins: number?, robux: number?)
	local f = new("Frame", { BackgroundTransparency = 1, Size = UDim2.fromOffset(10, 24), AutomaticSize = Enum.AutomaticSize.X, LayoutOrder = order }, parent)
	new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, 4) }, f)
	if coins then
		local c = new("Frame", { BackgroundColor3 = Color3.fromRGB(226, 188, 92), BorderSizePixel = 0, Size = UDim2.fromOffset(13, 13), LayoutOrder = 1 }, f)
		new("UICorner", { CornerRadius = UDim.new(1, 0) }, c)
		new("UIStroke", { Color = Color3.fromRGB(150, 116, 46), Thickness = 1.5 }, c)
		local t = label(f, tostring(coins), 14, Color3.fromRGB(240, 206, 112), T.FONT_BOLD)
		t.Size = UDim2.fromOffset(10, 24); t.AutomaticSize = Enum.AutomaticSize.X; t.LayoutOrder = 2
	elseif robux then
		local t = label(f, utf8.char(0xE002) .. " " .. tostring(robux), 14, Color3.fromRGB(236, 238, 242), T.FONT_BOLD)
		t.Size = UDim2.fromOffset(10, 24); t.AutomaticSize = Enum.AutomaticSize.X; t.LayoutOrder = 2
	end
	return f
end
-- (shop-gui's prices: Shop.MONEY.hunt) -> coins (a coin unlock), robux (to own), perRound (a paid pick's coins a round)
local function shopPrice(id: string?): (number?, number?, number?)
	if not id then return nil, nil, nil end
	local ok, Shop = pcall(function() return require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("Shop", 2)) end)
	local row = ok and Shop and Shop.MONEY and Shop.MONEY.hunt and Shop.MONEY.hunt[id]
	if not row then return nil, nil, nil end
	return tonumber(row.coins), tonumber(row.robux), tonumber(row.perRound)
end
-- the move bar (29 Nov, the owner: "Currently I don't even know if I have it!"; main: the bar everywhere in HOUSE HUNT):
-- each move with its key cap; `need` = the unlock it needs (HuntConfig.SHOP), `cd` = its cooldown (HuntMoves.client's
-- HuntNext_<cd> / HuntCdLen_<cd>, drained over the cap). In THE HOUSE's lobby every move is yours to try (a paid one
-- you don't own wears TRY); in a round one you don't own is dimmed under a padlock (no price, no prompt)
local cds: { { ov: Frame, key: string } } = {}
local function item(i: number, key: string, what: string, need: string?, cd: string?)
	local f = new("Frame", { BackgroundTransparency = 1, Size = UDim2.fromOffset(10, 26), AutomaticSize = Enum.AutomaticSize.X, LayoutOrder = i }, row)
	new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, 7) }, f)
	local inLobby = me:GetAttribute("Hunt") == "lobby"
	local owned = need == nil or HC.ownsAttr(me, need)
	local locked = not owned and not inLobby
	local cap = new("TextLabel", { BackgroundColor3 = T.CARD, BorderSizePixel = 0, Text = key, TextSize = 13, TextColor3 = T.TEXT, FontFace = T.FONT_BOLD,
		Size = UDim2.fromOffset(10, 24), AutomaticSize = Enum.AutomaticSize.X, LayoutOrder = 1, ClipsDescendants = true,
		TextTransparency = if locked then 0.6 else 0, BackgroundTransparency = if locked then 0.5 else 0 }, f)
	new("UICorner", { CornerRadius = UDim.new(0, 4) }, cap)
	new("UIPadding", { PaddingLeft = UDim.new(0, 7), PaddingRight = UDim.new(0, 7) }, cap)
	if cd and not locked then
		-- (its cooldown: a shade over the cap that drains down as it comes back)
		local ov = new("Frame", { BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = 0.4, BorderSizePixel = 0, AnchorPoint = Vector2.new(0, 1),
			Position = UDim2.new(0, -7, 1, 0), Size = UDim2.new(1, 14, 0, 0), ZIndex = 3 }, cap)
		table.insert(cds, { ov = ov, key = cd })
	end
	local w = label(f, what, 14, T.SOFT, T.FONT_BOLD)
	w.Size = UDim2.fromOffset(10, 24); w.AutomaticSize = Enum.AutomaticSize.X; w.LayoutOrder = 2
	if locked then
		w.TextTransparency = 0.5
		padlock(f, 3, T.SOFT)
	elseif not owned and need then
		local t = new("TextLabel", { BackgroundColor3 = Color3.fromRGB(226, 188, 92), BorderSizePixel = 0, Text = "TRY", TextSize = 11,
			TextColor3 = Color3.fromRGB(34, 28, 18), FontFace = T.FONT_BOLD, Size = UDim2.fromOffset(32, 17), LayoutOrder = 3 }, f)
		new("UICorner", { CornerRadius = UDim.new(0, 3) }, t)
	end
end
local function keyOf(id: string, fallback: string): string
	local ok, l = pcall(function() return Binds.label(id) end)
	return if ok and type(l) == "string" and l ~= "" then l else fallback
end
local PICKNAME: { [string]: string } = {}
for _, it in (HC.PICKS and HC.PICKS.items or {}) do PICKNAME[it.id] = it.name end
local function fillStrip()
	for _, c in row:GetChildren() do if c:IsA("Frame") then c:Destroy() end end
	cds = {}
	local SM = HC.SHOP and HC.SHOP.on ~= nil and HC.SHOP.moves or nil
	if SM and HC.shopOn() then
		-- (29 Nov: each move on its own, locked or owned)
		item(1, keyOf("fire", "CLICK"), "PUNCH", SM.punch, "punch")
		item(2, keyOf("grapple", "E"), "PUSH", SM.push, "push")
		item(3, keyOf("superpush", "Q"), "SUPER PUSH", SM.super, "super") -- (3 Dec: its own key)
		item(4, keyOf("reel", "X"), "LIE DOWN")
	else
		item(1, keyOf("fire", "CLICK"), "PUNCH · HOLD TO WIND UP", nil, "punch")
		item(2, keyOf("grapple", "E"), "PUSH", nil, "push")
		item(3, keyOf("superpush", "Q"), "SUPER PUSH", nil, "super")
		item(4, keyOf("reel", "X"), "LIE DOWN")
	end
	-- (the round: the item you took for it, on its key)
	local picked = me:GetAttribute("HuntPicked")
	if type(picked) == "string" and me:GetAttribute("Hunt") == "round" then
		item(6, keyOf("slot1", "1"), PICKNAME[picked] or string.upper(picked))
	end
end
local showUntil = 0
local KeysMod: any = nil
do
	local m = script.Parent:FindFirstChild("Keys")
	if m and m:IsA("ModuleScript") then local ok, r = pcall(require, m); if ok then KeysMod = r end end
end
local function touchNow(): boolean return KeysMod ~= nil and KeysMod.isTouch() end
-- (29 Nov, Studio v1696: in the house's lobby the hub's dock sat over the strip) the strip rides above the dock's
-- buttons (HubStack marks them Docked) while they show; a second's look, only while the strip is up
local dockAt = 0
local function overDock()
	if os.clock() - dockAt < 1 then return end
	dockAt = os.clock()
	local inset = game:GetService("GuiService"):GetGuiInset().Y
	local top = math.huge
	for _, d in pg:GetDescendants() do
		if d:IsA("GuiObject") and d:GetAttribute("Docked") and d.AbsoluteSize.Y > 0 then
			local shown, a = true, d :: Instance?
			while a and a:IsA("GuiObject") do
				if not (a :: GuiObject).Visible then shown = false; break end
				a = a.Parent
			end
			local sg = d:FindFirstAncestorOfClass("ScreenGui")
			if shown and sg and sg.Enabled then
				top = math.min(top, d.AbsolutePosition.Y + (if sg.IgnoreGuiInset then 0 else inset))
			end
		end
	end
	local vh = strip.AbsoluteSize.Y
	local off = -28
	if top < math.huge and vh > 0 then off = math.min(-28, -(vh - top) - 10) end
	if row.Position.Y.Offset ~= off then row.Position = UDim2.new(0.5, 0, 1, off) end
end
local function update()
	local inMode = me:GetAttribute("Hunt") ~= nil and me:GetAttribute("HuntRole") ~= "gunman"
	-- (29 Nov: the move bar stays up in the house, the lobby and a round; the loadout menu and a seat at the piano hide it)
	-- (ui-mocks, v1705: a phone has its own PUNCH / PUSH / SUPER PUSH buttons, so the keyboard's strip stays off there)
	-- (3 Dec, the owner: "remove the punch push etc tool tip": the hotbar's move caps carry the keys, HuntHotbar.client)
	strip.Enabled = false
	_ = inMode
	if strip.Enabled then
		overDock()
		local now = os.clock()
		for _, c in cds do
			local t, len = tonumber(me:GetAttribute("HuntNext_" .. c.key)), tonumber(me:GetAttribute("HuntCdLen_" .. c.key))
			local k = if t and len and len > 0 then math.clamp((t - now) / len, 0, 1) else 0
			c.ov.Size = UDim2.new(1, 14, k, 0)
		end
	end
end
-- (an owned move or a locked tap: the strip again, as it is now)
me:GetAttributeChangedSignal("HuntOwn"):Connect(function() if me:GetAttribute("Hunt") ~= nil then fillStrip() end end)
me:GetAttributeChangedSignal("HuntPicked"):Connect(function() if me:GetAttribute("Hunt") ~= nil then fillStrip() end end)
me:GetAttributeChangedSignal("HuntLockedTap"):Connect(function() fillStrip(); showUntil = os.clock() + 4 end)
me:GetAttributeChangedSignal("Hunt"):Connect(function()
	if me:GetAttribute("Hunt") ~= nil then
		fillStrip()
		showUntil = os.clock() + 12
		-- (arrived from the PLAY screen's HOLDOUT card: close it)
		task.spawn(function()
			local m = script.Parent:FindFirstChild("PlayUI")
			if m then
				local ok, PlayUI = pcall(require, m)
				if ok and PlayUI and PlayUI.isOpen and PlayUI.isOpen() then pcall(PlayUI.close) end
			end
		end)
	end
	update()
end)
RunService.RenderStepped:Connect(update)
_ = UIS

-- ------------------------------------------------------------------ the pick tables' price / owned badges (29 Nov)
-- (HuntConfig.SHOP on) over each paid pick, on the lobby's tables and a round's, for you: owned for good = a tick; else
-- its coins a round and its Robux to own. Icons and numbers only (the owner: no flavour text)
local badges: { [BasePart]: BillboardGui } = {}
-- (29 Nov, the owner: "use like dummies that repeat the motion") each move on the lobby's moves table shows two dummies
-- doing it, its real clip on a loop (client/HuntMovePreview)
local previews: { [BasePart]: { gui: BillboardGui, h: any } } = {}
local MOVE_OF = { hunt_push = "push", hunt_superpush = "superpush", hunt_punch = "punch" }
local function movePic(pt: BasePart, move: string)
	if previews[pt] then return end
	local mv = MOVE_OF[move]
	local pm = script.Parent:FindFirstChild("HuntMovePreview")
	if not (mv and pm) then return end
	local ok, Prev = pcall(require, pm)
	if not ok or not Prev then return end
	local pb = new("BillboardGui", { Name = "HuntMovePic", Adornee = pt, Size = UDim2.fromOffset(150, 110), StudsOffset = Vector3.new(0, 2.1, 0),
		LightInfluence = 0, MaxDistance = 30, ResetOnSpawn = false }, pg)
	previews[pt] = { gui = pb, h = (Prev :: any).mount(pb, mv) }
end
local function tickMark(parent: Instance, order: number)
	local f = new("Frame", { BackgroundTransparency = 1, Size = UDim2.fromOffset(18, 18), LayoutOrder = order }, parent)
	local col = Color3.fromRGB(132, 214, 150)
	new("Frame", { BackgroundColor3 = col, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(6, 11),
		Size = UDim2.fromOffset(7, 3), Rotation = 45 }, f)
	new("Frame", { BackgroundColor3 = col, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(11, 9),
		Size = UDim2.fromOffset(12, 3), Rotation = -52 }, f)
	return f
end
local function badgeFor(pt: BasePart)
	local old = badges[pt]
	if old then old:Destroy(); badges[pt] = nil end
	local id = pt:GetAttribute("HuntItem")
	local own = if type(id) == "string" then HC.SHOP.items[id] else nil
	local move = pt:GetAttribute("HuntOwnId") -- (the lobby's moves table)
	if type(move) == "string" then own = move end
	if not own or not HC.shopOn() or not pt:IsDescendantOf(workspace) then return end
	-- (a buy prompt you own already hides, for you: the F one for the item or move, the R one for its "+")
	for _, pr in pt:GetChildren() do
		if pr:IsA("ProximityPrompt") and type(pr:GetAttribute("HuntBuy")) == "string" then
			pr.Enabled = not HC.ownsAttr(me, pr:GetAttribute("HuntBuy"), false) and not HC.ownsAttr(me, (pr:GetAttribute("HuntBuy") :: string) .. "_plus", false)
		end
	end
	if type(move) == "string" then movePic(pt, move) end
	local bb = new("BillboardGui", { Name = "HuntPrice", Adornee = pt, Size = UDim2.fromOffset(160, 30), StudsOffset = Vector3.new(0, if type(move) == "string" then 4.1 else 3.3, 0),
		LightInfluence = 0, MaxDistance = 40, ResetOnSpawn = false }, pg)
	local f = new("Frame", { BackgroundColor3 = Color3.fromRGB(16, 17, 21), BackgroundTransparency = 0.18, BorderSizePixel = 0,
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(10, 28), AutomaticSize = Enum.AutomaticSize.X }, bb)
	new("UICorner", { CornerRadius = UDim.new(1, 0) }, f)
	new("UIPadding", { PaddingLeft = UDim.new(0, 10), PaddingRight = UDim.new(0, 10) }, f)
	new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, 10) }, f)
	local coins, rbx, perRound = shopPrice(own)
	if HC.ownsAttr(me, own, true) then
		tickMark(f, 1)
	else
		if perRound then priceChip(f, 1, perRound, nil) end -- (a pick: its coins a round)
		if coins then priceChip(f, 2, coins, nil) end -- (a coin unlock: PUSH)
		if rbx then priceChip(f, 3, nil, rbx) end
	end
	if move == nil and not HC.ownsAttr(me, own .. "_plus", false) then -- (an item's "+": its own Robux price)
		local _, prbx = shopPrice(own .. "_plus")
		if prbx then
			local pl = label(f, "+", 16, Color3.fromRGB(240, 206, 112), T.FONT_BOLD)
			pl.Size = UDim2.fromOffset(10, 24); pl.AutomaticSize = Enum.AutomaticSize.X; pl.LayoutOrder = 4
			priceChip(f, 5, nil, prbx)
		end
	end
	badges[pt] = bb
end
local function badgeAll()
	for pt in badges do badgeFor(pt) end
	local map = workspace:FindFirstChild("Map")
	if map then
		for _, d in map:GetDescendants() do
			if d:IsA("BasePart") and (d:GetAttribute("HuntItem") ~= nil or d:GetAttribute("HuntOwnId") ~= nil) and not badges[d] then badgeFor(d) end
		end
	end
end
-- the lobby's buy prompts: Robux through shop-gui's ShopBuy (the server checks it's on sale and not owned, then Roblox's
-- purchase dialog), coins through its Purchases remote ({ ok, why }); a refusal shows its why
local ProximityPromptService = game:GetService("ProximityPromptService")
ProximityPromptService.PromptTriggered:Connect(function(pr: ProximityPrompt)
	local id = pr:GetAttribute("HuntBuy")
	if type(id) ~= "string" or not HC.shopOn() then return end
	local coins, rbx = shopPrice(id)
	local rf = ReplicatedStorage:FindFirstChild("JankfireRemotes")
	local function say(t: string)
		local hm = script.Parent:FindFirstChild("Hud")
		local ok, Hud = pcall(function() return if hm then require(hm) else nil end)
		if ok and Hud and Hud.note then pcall(Hud.note, string.upper(t), 2.5) end
	end
	if coins and not rbx then
		local r = rf and rf:FindFirstChild("Purchases")
		if not (r and r:IsA("RemoteFunction")) then say("not open yet"); return end
		local ok, res = pcall(function() return (r :: RemoteFunction):InvokeServer("hunt", id) end)
		if not ok or type(res) ~= "table" then say("try again"); return end
		if not res.ok then say(tostring(res.why or "no")) end
	elseif rbx then
		local r = rf and rf:FindFirstChild("ShopBuy")
		if not (r and r:IsA("RemoteEvent")) then say("not open yet"); return end
		(r :: RemoteEvent):FireServer(id)
	end
end)
workspace.DescendantAdded:Connect(function(d)
	if d:IsA("BasePart") and (d.Name:sub(1, 5) == "Pick_" or d.Name:sub(1, 5) == "Move_") then
		task.defer(function() if d.Parent and (d:GetAttribute("HuntItem") ~= nil or d:GetAttribute("HuntOwnId") ~= nil) then badgeFor(d) end end)
	end
end)
workspace.DescendantRemoving:Connect(function(d)
	local bb = badges[d :: any]
	if bb then bb:Destroy(); badges[d :: any] = nil end
	local pv = previews[d :: any]
	if pv then pcall(pv.h.destroy); pv.gui:Destroy(); previews[d :: any] = nil end
end)
me:GetAttributeChangedSignal("HuntOwn"):Connect(badgeAll)
ReplicatedStorage:GetAttributeChangedSignal("HuntShopTest"):Connect(function() badgeAll(); if me:GetAttribute("Hunt") ~= nil then fillStrip() end end)
task.delay(5, badgeAll)

-- ------------------------------------------------------------------ the round (stage 2)
-- top centre: the phase and its clock; under it your role (the gunman's gun by name) and his two passives, which
-- everyone sees. the gunman, sealed in while they hide, sees a dark screen with the count. the end: the result card
local Weapons = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("Weapons")) :: any
local Remote = ReplicatedStorage:WaitForChild("JankfireRemotes"):WaitForChild("Hunt") :: RemoteEvent
local rg = new("ScreenGui", { Name = "HuntRound", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 5, Enabled = false }, pg)
local top = new("Frame", { BackgroundColor3 = T.BG, BackgroundTransparency = T.BG_A, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0),
	Position = UDim2.new(0.5, 0, 0, 62), Size = UDim2.fromOffset(300, 92) }, rg)
new("UICorner", { CornerRadius = UDim.new(0, T.RADIUS) }, top)
local phaseL = label(top, "", 13, T.MUTED, T.FONT_BOLD, Enum.TextXAlignment.Center)
phaseL.Position = UDim2.fromOffset(0, 8); phaseL.Size = UDim2.new(1, 0, 0, 16)
local clockL = label(top, "", 30, T.TEXT, T.FONT_TITLE, Enum.TextXAlignment.Center)
clockL.Position = UDim2.fromOffset(0, 24); clockL.Size = UDim2.new(1, 0, 0, 34)
local roleL = label(top, "", 13, T.SOFT, T.FONT_BOLD, Enum.TextXAlignment.Center)
roleL.Position = UDim2.fromOffset(0, 58); roleL.Size = UDim2.new(1, 0, 0, 16)
local passL = label(top, "", 11, T.MUTED, T.FONT, Enum.TextXAlignment.Center)
passL.Position = UDim2.fromOffset(0, 74); passL.Size = UDim2.new(1, 0, 0, 14)
local shade = new("Frame", { BackgroundColor3 = Color3.fromRGB(8, 9, 11), BackgroundTransparency = 0.08, BorderSizePixel = 0,
	Size = UDim2.fromScale(1, 1), Visible = false, ZIndex = 0 }, rg)
local shadeL = label(shade, "THE SURVIVORS ARE HIDING", 22, T.SOFT, T.FONT_TITLE, Enum.TextXAlignment.Center) -- (owner: HUNTER / SURVIVOR on screen)
shadeL.AnchorPoint = Vector2.new(0.5, 0.5); shadeL.Position = UDim2.fromScale(0.5, 0.55); shadeL.Size = UDim2.fromOffset(600, 30)
local card = new("Frame", { BackgroundColor3 = T.BG, BackgroundTransparency = 0.08, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5),
	Position = UDim2.fromScale(0.5, 0.42), Size = UDim2.fromOffset(420, 150), Visible = false }, rg)
new("UICorner", { CornerRadius = UDim.new(0, T.RADIUS) }, card)
new("Frame", { BackgroundColor3 = T.ACCENT, BorderSizePixel = 0, Position = UDim2.fromOffset(28, 26), Size = UDim2.fromOffset(40, 3) }, card)
local cardBig = label(card, "", 32, T.TEXT, T.FONT_TITLE)
cardBig.Position = UDim2.fromOffset(28, 38); cardBig.Size = UDim2.new(1, -56, 0, 40)
local cardA = label(card, "", 15, T.SOFT, T.FONT_BOLD)
cardA.Position = UDim2.fromOffset(28, 84); cardA.Size = UDim2.new(1, -56, 0, 20); cardA.TextTruncate = Enum.TextTruncate.AtEnd
local cardB = label(card, "", 14, T.MUTED, T.FONT)
cardB.Position = UDim2.fromOffset(28, 108); cardB.Size = UDim2.new(1, -56, 0, 20); cardB.TextTruncate = Enum.TextTruncate.AtEnd

local function passivesText(): string
	local ids = ReplicatedStorage:GetAttribute("HuntPassives")
	if type(ids) ~= "string" or ids == "" then return "" end
	local names = {}
	for id in string.gmatch(ids, "[^,]+") do
		for _, pv in HC.PASSIVES do if pv.id == id then table.insert(names, pv.name) end end
	end
	return "HUNTER: " .. table.concat(names, " · ")
end
local function gunName(): string
	local id = ReplicatedStorage:GetAttribute("HuntGun")
	local w = type(id) == "string" and Weapons.list and Weapons.list[id]
	return if w then string.upper(w.name) else ""
end
local cardUntil = 0
RunService.RenderStepped:Connect(function()
	local inRound = me:GetAttribute("Hunt") == "round"
	local ph = ReplicatedStorage:GetAttribute("HuntRoundPhase")
	-- (the gunman's intro owns the screen while it plays: no board, no hide shade; HuntIntro)
	rg.Enabled = me:GetAttribute("HuntIntro") == nil and me:GetAttribute("HuntOutro") == nil and (inRound and ph ~= nil or os.clock() < cardUntil)
	card.Visible = os.clock() < cardUntil
	if not (inRound and ph) then shade.Visible = false; top.Visible = false; return end
	top.Visible = ph ~= "end"
	local ends = ReplicatedStorage:GetAttribute("HuntRoundEnd")
	local left = if type(ends) == "number" then math.max(0, ends - workspace:GetServerTimeNow()) else 0
	clockL.Text = ("%d:%02d"):format(math.floor(left / 60), math.floor(left % 60))
	local role = me:GetAttribute("HuntRole")
	phaseL.Text = if ph == "hide" then "HIDE" elseif ReplicatedStorage:GetAttribute("HuntFightBack") then "FIGHT BACK" else "HUNT"
	roleL.Text = if role == "gunman" then ("HUNTER · %s"):format(gunName()) else "SURVIVOR"
	passL.Text = passivesText()
	shade.Visible = ph == "hide" and role == "gunman" and left > 0.5 -- (v7: no one-frame flash as the intro hands over)
	if shade.Visible then shadeL.Text = ("THE SURVIVORS ARE HIDING · %d"):format(math.ceil(left)) end
end)
-- ------------------------------------------------------------------ stage 3: points, the two trap slots, the trap menu
-- bottom right: your points and the two traps you carry (keys of the PRIMARY / SECONDARY slots use them). UTILITY (G)
-- opens the trap menu: six tiles, each with its key (1-6 buys while the menu is up), its price and one plain line
local TRAPS = {} -- (the trap menu: what's for sale; the tables' own items aren't, shop = false)
for _, tr in HC.TRAPS do if tr.shop ~= false then table.insert(TRAPS, tr) end end
local CollectionService = game:GetService("CollectionService")
local inv = new("Frame", { BackgroundColor3 = T.BG, BackgroundTransparency = T.BG_A, BorderSizePixel = 0, AnchorPoint = Vector2.new(1, 1),
	Position = UDim2.new(1, -24, 1, -24), Size = UDim2.fromOffset(250, 96), Visible = false }, rg)
new("UICorner", { CornerRadius = UDim.new(0, T.RADIUS) }, inv)
local ptsL = label(inv, "", 24, T.TEXT, T.FONT_TITLE, Enum.TextXAlignment.Right)
ptsL.Position = UDim2.new(0, 12, 0, 6); ptsL.Size = UDim2.new(1, -24, 0, 28)
local ptsCap = label(inv, "CASH", 11, T.MUTED, T.FONT_BOLD) -- (the owner: the round's points are money)
ptsCap.Position = UDim2.fromOffset(12, 12); ptsCap.Size = UDim2.fromOffset(80, 16)
local slotL = {}
for i = 1, 2 do
	local s = new("Frame", { BackgroundColor3 = T.CARD, BorderSizePixel = 0, Position = UDim2.new(0, 12 + (i - 1) * 116, 0, 44), Size = UDim2.fromOffset(110, 42), Visible = false }, inv) -- (3 Dec: the hotbar shows the items now)
	new("UICorner", { CornerRadius = UDim.new(0, 4) }, s)
	local k = label(s, tostring(i), 11, T.MUTED, T.FONT_BOLD); k.Position = UDim2.fromOffset(8, 4); k.Size = UDim2.fromOffset(20, 14)
	local n = label(s, "", 13, T.TEXT, T.FONT_BOLD); n.Position = UDim2.fromOffset(8, 18); n.Size = UDim2.new(1, -14, 0, 18); n.TextTruncate = Enum.TextTruncate.AtEnd
	slotL[i] = { k = k, n = n }
end
local menu = new("Frame", { BackgroundColor3 = T.BG, BackgroundTransparency = 0.12, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 1),
	Position = UDim2.new(0.5, 0, 1, -140), Size = UDim2.fromOffset(640, 196), Visible = false }, rg)
new("UICorner", { CornerRadius = UDim.new(0, T.RADIUS) }, menu)
local mTitle = label(menu, "TRAPS", 13, T.MUTED, T.FONT_BOLD); mTitle.Position = UDim2.fromOffset(16, 10); mTitle.Size = UDim2.fromOffset(200, 16)
local tiles = {}
for i, tr in TRAPS do
	local col, row2 = (i - 1) % 3, math.floor((i - 1) / 3)
	local tile = new("TextButton", { AutoButtonColor = false, Text = "", BackgroundColor3 = T.CARD, BorderSizePixel = 0,
		Position = UDim2.fromOffset(16 + col * 204, 34 + row2 * 78), Size = UDim2.fromOffset(196, 72) }, menu)
	new("UICorner", { CornerRadius = UDim.new(0, 4) }, tile)
	local k = label(tile, tostring(i), 11, T.MUTED, T.FONT_BOLD); k.Position = UDim2.fromOffset(10, 6); k.Size = UDim2.fromOffset(16, 14)
	local n = label(tile, tr.name, 14, T.TEXT, T.FONT_BOLD); n.Position = UDim2.fromOffset(26, 5); n.Size = UDim2.fromOffset(120, 16)
	local c = label(tile, tostring(tr.cost), 14, T.ACCENT, T.FONT_BOLD, Enum.TextXAlignment.Right); c.Position = UDim2.new(1, -60, 0, 5); c.Size = UDim2.fromOffset(50, 16)
	local d = label(tile, tr.say, 12, T.SOFT, T.FONT); d.Position = UDim2.fromOffset(10, 26); d.Size = UDim2.new(1, -20, 0, 38); d.TextWrapped = true
	d.TextYAlignment = Enum.TextYAlignment.Top
	tile.MouseButton1Click:Connect(function() Remote:FireServer("buy", tr.id) end)
	tiles[i] = { tile = tile, cost = tr.cost }
end
local trapName: { [string]: string } = {}
for _, tr in HC.TRAPS do trapName[tr.id] = tr.name end
local found = label(rg, "", 18, T.TEXT, T.FONT_TITLE, Enum.TextXAlignment.Center)
found.AnchorPoint = Vector2.new(0.5, 0.5); found.Position = UDim2.fromScale(0.5, 0.66); found.Size = UDim2.fromOffset(500, 26); found.Visible = false
local foundUntil = 0
local function hiderInRound(): boolean -- (the hide too: the item you took from the tables is in your slots)
	local ph = ReplicatedStorage:GetAttribute("HuntRoundPhase")
	return me:GetAttribute("Hunt") == "round" and me:GetAttribute("HuntRole") == "hider" and (ph == "hunt" or ph == "hide")
end
local function inHunt(): boolean return ReplicatedStorage:GetAttribute("HuntRoundPhase") == "hunt" end
local nextPickSync = 0
RunService.RenderStepped:Connect(function()
	local on = hiderInRound()
	inv.Visible = on
	if not on then menu.Visible = false end
	if not menu.Visible and me:GetAttribute("HuntTrapMenu") then me:SetAttribute("HuntTrapMenu", nil) end
	found.Visible = os.clock() < foundUntil
	-- the tables' prompts: live in the hide, gone for you once you've taken one
	if os.clock() >= nextPickSync then
		nextPickSync = os.clock() + 0.25
		local can = me:GetAttribute("HuntRole") == "hider" and me:GetAttribute("HuntPicked") == nil
		for _, pr in CollectionService:GetTagged("HuntPick") do
			if pr:IsA("ProximityPrompt") then
				local want = can and pr:GetAttribute("Live") == true
				if pr.Enabled ~= want then pr.Enabled = want end
			end
		end
	end
	if not on then return end
	if not inHunt() then menu.Visible = false end
	local pts = tonumber(me:GetAttribute("HuntPoints")) or 0
	ptsL.Text = "$" .. tostring(pts)
	local items = {}
	local raw = me:GetAttribute("HuntItems")
	if type(raw) == "string" then
		for id, uses in string.gmatch(raw, "([%w_]+):(%d+)") do table.insert(items, { id = id, uses = tonumber(uses) or 1 }) end
	end
	for i = 1, 2 do
		local it = items[i]
		slotL[i].n.Text = if it then (trapName[it.id] or it.id) .. (if it.uses > 1 then (" ×%d"):format(it.uses) else "") else "—"
		slotL[i].n.TextColor3 = if it then T.TEXT else T.DIM
	end
	local wpn = me:GetAttribute("HuntWeapon")
	ptsCap.Text = if type(wpn) == "string" and HC.WEAPONS[wpn] then HC.WEAPONS[wpn].name else "CASH"
	for _, tl in tiles do tl.tile.BackgroundColor3 = if pts >= tl.cost and #items < HC.POINTS.carry then T.CARD_HI else T.CARD end
end)
UIS.InputBegan:Connect(function(io: InputObject, gp: boolean)
	if gp or not hiderInRound() then return end
	if Binds.is("item", io) then
		-- (3 Dec: on a pad LB is the hotbar's too: a tap picks its next slot, a hold of 0.35 s opens this menu)
		if io.KeyCode == Enum.KeyCode.ButtonL1 then
			local t0 = os.clock()
			task.delay(0.35, function()
				if UIS:IsGamepadButtonDown(Enum.UserInputType.Gamepad1, Enum.KeyCode.ButtonL1) and os.clock() - t0 >= 0.34 then
					menu.Visible = inHunt() and not menu.Visible
					me:SetAttribute("HuntTrapMenu", if menu.Visible then true else nil)
				end
			end)
			return
		end
		menu.Visible = inHunt() and not menu.Visible
		me:SetAttribute("HuntTrapMenu", if menu.Visible then true else nil)
		return
	end -- (the trap menu: the hunt only)
	if menu.Visible then
		local k = io.KeyCode.Value - Enum.KeyCode.One.Value + 1
		if io.UserInputType == Enum.UserInputType.Keyboard and k >= 1 and k <= #TRAPS then Remote:FireServer("buy", TRAPS[k].id) end
		return
	end
	-- (3 Dec: the number keys use items through the hotbar now, HuntHotbar.client: 1-9)
end)

Remote.OnClientEvent:Connect(function(op: string, a: any)
	if op == "found" then
		found.Text = if type(a) == "string" and HC.WEAPONS[a] then HC.WEAPONS[a].name else "NOTHING HERE"
		foundUntil = os.clock() + 1.6
		return
	end
	if op == "round" then -- (main on v1533: the last round's card was still up under the SURVIVOR card: a new round clears it)
		cardUntil = 0
		card.Visible = false
		return
	end
	if op ~= "results" or type(a) ~= "table" then return end
	if me:GetAttribute("Hunt") ~= "round" then return end
	cardBig.Text = if a.winner == "gunman" then "HUNTER WINS" elseif a.winner == "hiders" then "SURVIVORS WIN" else "ROUND OVER"
	local n = if type(a.survivors) == "table" then #a.survivors else 0
	cardA.Text = if a.winner == "hiders" and a.why == "the gunman is down" then "HUNTER DOWN" -- (27 Nov: plain facts, no lowercase whisper)
		elseif n > 0 then ("%d SURVIVED: %s"):format(n, table.concat(a.survivors, ", ")) else "NO SURVIVORS"
	cardB.Text = ("HUNTER %s · %d KILLS"):format(tostring(a.gunman or "-"), tonumber(a.kills) or 0)
	cardUntil = os.clock() + HC.ROUND.results
end)

-- ------------------------------------------------------------------ the house's match timer (owner, 29 Nov: "can you
-- also add a counter at the top for house hunt to know how long the current match is? if there is only 1 player it says
-- waiting for players"). Top centre for everyone in THE HOUSE (the lobby and a round), in dock A's top bar style (its
-- charcoal pill, the white display face): a round running = its time left (m:ss) and the survivors left beside a
-- figure; a round starting = the countdown to it; else WAITING FOR PLAYERS. Gone outside the house. It keeps clear of
-- the top-right bar (below it when they'd meet, a phone) and sits under Roblox's top buttons' row
do
	local Look: any = nil
	local lm = script.Parent:FindFirstChild("HubLook")
	if lm and lm:IsA("ModuleScript") then
		local ok, r = pcall(require, lm)
		if ok then Look = r end
	end
	local H = 40
	local tg = new("ScreenGui", { Name = "HuntTimer", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 6 }, pg)
	local hold = new("Frame", { Name = "Pill", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 12),
		Size = UDim2.fromOffset(10, H), AutomaticSize = Enum.AutomaticSize.X, Visible = false }, tg)
	local skinned = false
	if Look and Look.ready and Look.ready() and Look.nine then
		local ok = pcall(function() Look.nine(hold, "bar", { Name = "Skin", Size = UDim2.fromScale(1, 1), SliceScale = H / 100 }) end)
		skinned = ok
	end
	if not skinned then
		hold.BackgroundTransparency = 0.12; hold.BackgroundColor3 = Color3.fromRGB(24, 25, 30); hold.BorderSizePixel = 0
		new("UICorner", { CornerRadius = UDim.new(1, 0) }, hold)
	end
	local row = new("Frame", { Name = "Row", BackgroundTransparency = 1, Size = UDim2.fromOffset(10, H), AutomaticSize = Enum.AutomaticSize.X, ZIndex = 2 }, hold)
	new("UIPadding", { PaddingLeft = UDim.new(0, 22), PaddingRight = UDim.new(0, 22) }, row)
	new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center,
		Padding = UDim.new(0, 10), SortOrder = Enum.SortOrder.LayoutOrder }, row)
	local function word(name: string, size: number, order: number): TextLabel
		local t: TextLabel
		if Look and Look.word then
			t = Look.word(row, name, "", size, { AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, H), LayoutOrder = order, ZIndex = 3 })
		else
			t = label(row, "", size, Color3.new(1, 1, 1), T.FONT_TITLE)
			t.AutomaticSize = Enum.AutomaticSize.X; t.Size = UDim2.fromOffset(0, H); t.LayoutOrder = order; t.ZIndex = 3
		end
		return t
	end
	local timeL = word("Time", 22, 1)
	local div = new("Frame", { Name = "Div", BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = 0.55, BorderSizePixel = 0,
		Size = UDim2.fromOffset(2, 22), LayoutOrder = 2, ZIndex = 3 }, row)
	local fig: GuiObject
	if Look and Look.cell then
		local ok, c = pcall(function() return Look.cell(row, "profile", { Size = UDim2.fromOffset(22, 22), LayoutOrder = 3, ZIndex = 3 }) end)
		fig = if ok and c then c else new("Frame", { Size = UDim2.fromOffset(0, 0), LayoutOrder = 3 }, row)
	else
		-- (a drawn figure: a head and shoulders)
		fig = new("Frame", { BackgroundTransparency = 1, Size = UDim2.fromOffset(18, 22), LayoutOrder = 3, ZIndex = 3 }, row)
		local hd = new("Frame", { BackgroundColor3 = Color3.new(1, 1, 1), BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 1),
			Size = UDim2.fromOffset(9, 9), ZIndex = 3 }, fig)
		new("UICorner", { CornerRadius = UDim.new(1, 0) }, hd)
		local sh = new("Frame", { BackgroundColor3 = Color3.new(1, 1, 1), BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, 0),
			Size = UDim2.fromOffset(16, 9), ZIndex = 3 }, fig)
		new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, sh)
	end
	local leftL = word("Left", 22, 4)
	local function mss(s: number): string
		s = math.max(0, math.ceil(s))
		return ("%d:%02d"):format(s // 60, s % 60)
	end
	-- the round's own box (role, the hunter's passives) moves under the pill and drops its clock while the pill shows
	local TOP0, PH0, CL0, RO0, PA0 = top.Position, phaseL.Visible, clockL.Visible, roleL.Position, passL.Position
	local function placeTop(under: number?)
		if under then
			top.Position = UDim2.new(0.5, 0, 0, under); top.Size = UDim2.fromOffset(300, 42)
			phaseL.Visible = false; clockL.Visible = false
			roleL.Position = UDim2.fromOffset(0, 6); passL.Position = UDim2.fromOffset(0, 23)
		else
			top.Position = TOP0; top.Size = UDim2.fromOffset(300, 92)
			phaseL.Visible = PH0; clockL.Visible = CL0
			roleL.Position = RO0; passL.Position = PA0
		end
	end
	local was = false
	local function tick()
		local lo = me:GetAttribute("LoadoutOpen") -- (10 Dec: a menu closed with false is closed: the bar shows at once)
		local inHouse = me:GetAttribute("Hunt") ~= nil and (lo == nil or lo == false)
		if not inHouse then
			if hold.Visible then hold.Visible = false end
			if was then placeTop(nil); was = false end
			return
		end
		local now = workspace:GetServerTimeNow()
		local ph = ReplicatedStorage:GetAttribute("HuntPhase")
		local text, showLeft = "WAITING FOR PLAYERS", false
		if ph == "round" then
			local e = tonumber(ReplicatedStorage:GetAttribute("HuntRoundEnd"))
			text = if e then mss(e - now) else "0:00"
			showLeft = ReplicatedStorage:GetAttribute("HuntLeft") ~= nil
		elseif ph == "starting" then
			local n = tonumber(ReplicatedStorage:GetAttribute("HuntNext"))
			if n then text = mss(n - now) end
		end
		if timeL.Text ~= text then timeL.Text = text end
		div.Visible = showLeft; fig.Visible = showLeft; leftL.Visible = showLeft
		if showLeft then
			local l = tostring(tonumber(ReplicatedStorage:GetAttribute("HuntLeft")) or 0)
			if leftL.Text ~= l then leftL.Text = l end
		end
		-- clear of the hub's top bar wherever it sits (top right on a PC, top left on a phone: ui-mocks, v1705): below it
		-- when their spans across the screen meet
		local y = 12
		local bar = pg:FindFirstChild("JankTopBar")
		local b = bar and bar:FindFirstChild("Bar", true) :: GuiObject?
		if b and b.AbsoluteSize.X > 0 and b.Visible and (bar :: ScreenGui).Enabled then
			-- (in this gui's own frame, which ignores the top inset: the bar's gui may not, ui-mocks v1710 on a phone)
			local inset = if (bar :: ScreenGui).IgnoreGuiInset then 0 else game:GetService("GuiService"):GetGuiInset().Y
			local px0 = tg.AbsoluteSize.X / 2 - hold.AbsoluteSize.X / 2
			local px1 = px0 + hold.AbsoluteSize.X
			local bx0, bx1 = b.AbsolutePosition.X - 8, b.AbsolutePosition.X + b.AbsoluteSize.X + 8
			if px1 > bx0 and px0 < bx1 then y = b.AbsolutePosition.Y + inset + b.AbsoluteSize.Y + 8 end
		end
		if hold.Position.Y.Offset ~= y then hold.Position = UDim2.new(0.5, 0, 0, y) end
		if not hold.Visible then hold.Visible = true end
		if me:GetAttribute("Hunt") == "round" then
			placeTop(y + H + 8); was = true
		elseif was then
			placeTop(nil); was = false
		end
	end
	local acc = 0
	RunService.Heartbeat:Connect(function(dt)
		acc += dt
		if acc < 0.2 then return end
		acc = 0
		tick()
	end)
end
