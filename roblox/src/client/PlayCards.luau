--!strict
-- PLAY SCREEN, the cards (4 Dec 2026). The owner: "our play ui needs a revamp ... more organized, less cluttered"; main
-- passed the round-3 mock (notes play_screen_mock_sheet_03dec.jpg) as the one direction. PlayConfig.PLAY_CARDS picks
-- it; false gives back the old screen (PlayUI's modeList / partyPanel / bottomBar), kept whole.
--   * six picture cards along the bottom: QUICK PLAY, DUELS, RANKED, CLASSIC, HOUSE HUNT, ZOMBIES. the pictures are the
--     map cards' renders (MapCards: staged in Studio, no HUD or guns). picking one makes the big PLAY flash; a second tap
--     on the picked card starts it
--   * the picked card's own options one row up: the duel sizes, the ranked sizes and your rank, the classic mode with
--     FILL and PARTY RANKED, the private duel's map
--   * one big glossy PLAY that names what it starts; SEARCHING with CANCEL, MATCH FOUND, or WAITING FOR the leader
--   * MORE (top right): PRIVATE MATCH on/off, LEADERBOARD, WATCH OTHERS PLAY
--   * the party small at the top right: heads, open slots, n/4, INVITE
--   * the live 3D lobby (PlayUI's camera on the party's plinths) stays above PLAY
-- a phone (PlayUI's compact layout): the cards in a 3 x 2 grid on the left, PLAY on the right, the options over the grid
-- every action is the old screen's: PlayUI's ask("mode" / "fill" / "map" / "find" / "cancel" / "leave"), the Hunt
-- remote's "go". KitStyle for the look (the owner's glossy boxes, see-through panels). no fire, no text over pictures
-- without its own dark strip (main, 4 Dec: the old screen's pale rank name and its rule text over the fire)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local Shared = ReplicatedStorage:WaitForChild("Jankfire")
local PlayConfig = require(Shared:WaitForChild("PlayConfig")) :: any
local Ranked = require(Shared:WaitForChild("Ranked")) :: any
local RankedStyle = require(Shared:WaitForChild("RankedStyle")) :: any
local MapCards = require(Shared:WaitForChild("MapCards")) :: any

local me = Players.LocalPlayer
local PlayCards = {}

local WHITE = Color3.fromRGB(244, 244, 250)
local SOFT = Color3.fromRGB(196, 194, 214)
local MUTED = Color3.fromRGB(150, 148, 170)
local INK = Color3.fromRGB(22, 20, 30)
local INK_SOFT = Color3.fromRGB(70, 66, 84)
local LIGHT = Color3.fromRGB(240, 238, 246)

-- the cards: id, name, the line under it, the map card's picture
local function huntTitle(): string
	local ok, H = pcall(function() return require(Shared:WaitForChild("HuntConfig")) :: any end)
	return if ok and H and type(H.TITLE) == "string" then H.TITLE else "HOUSE HUNT"
end
local CARDS = {
	{ id = "quick", name = "QUICK PLAY", sub = "Any mode, fastest start", pic = "Bazaar" },
	{ id = "duels", name = "DUELS", sub = "1V1 to 4V4", pic = "RooftopV3" },
	{ id = "ranked", name = "RANKED", sub = "", pic = "Platform" },
	{ id = "classic", name = "CLASSIC", sub = "", pic = "Crate" },
	{ id = "hunt", name = "", sub = "1 hunter, the rest hide", pic = "SuburbV2" },
	{ id = "zombies", name = "ZOMBIES", sub = "Team up, up to 4", pic = "JankfieldHighV2B" },
}

local root: Frame? = nil
local playBtn: GuiObject? = nil
local lastClassic: string? = nil
local more = false

local function title(s: string): string -- "DIAMOND I" -> "Diamond I"
	return (string.gsub(string.lower(s), "(%a)([%w]*)", function(a: string, b: string)
		if #b <= 2 and string.match(a .. b, "^[ivx]+$") then return string.upper(a .. b) end
		return string.upper(a) .. b
	end))
end

-- which card the party's pick is
local function cardOf(S: any, pt: any): string
	if S.card == "hunt" then return "hunt" end
	local mode = pt and pt.mode
	if mode == PlayConfig.QUICKPLAY then return "quick" end
	if mode == PlayConfig.ZOMBIES then return "zombies" end
	local m: any = mode and PlayConfig.byId[mode]
	if m and m.ladder == "party" then return "classic" end
	if pt and pt.ranked then return "ranked" end
	return "duels"
end
PlayCards.cardOf = cardOf

local function duelFor(n: number): string
	return if n <= 1 then "1v1" elseif n == 2 then "2v2" elseif n == 3 then "3v3" else "4v4"
end
local function privateFor(n: number): string?
	return if n == 2 then "1v1" elseif n == 3 then "1v1v1" elseif n == 4 then "2v2" else nil
end

-- your rank for the RANKED card: the picked ranked mode's, else your best placed one
local function myRank(S: any, pt: any): any
	if pt and pt.ranked and S.ranked[pt.mode] then return S.ranked[pt.mode] end
	local best: any = nil
	for id, v in S.ranked or {} do
		local m: any = PlayConfig.byId[id]
		if type(v) == "table" and m and m.ladder ~= "party" and v.placed == true then
			if not best or (v.rp or 0) + 1000 * (v.step or 0) > (best.rp or 0) + 1000 * (best.step or 0) then best = v end
		end
	end
	if best then return best end
	for id, v in S.ranked or {} do
		local m: any = PlayConfig.byId[id]
		if type(v) == "table" and m and m.ladder ~= "party" then return v end
	end
	return nil
end
local function rankLine(v: any): string
	if not v or v.unranked then return "Unranked" end
	if v.placed ~= true then return ("Placements %d/%d"):format(v.n or 0, v.need or Ranked.PLACEMENTS) end
	return "Your rank: " .. title(RankedStyle.label(v))
end

function PlayCards.hide()
	if root then root.Visible = false end
end

-- ctx (from PlayUI): lobby, S, L, T, ask, notice, lead, leaderName, headshot, modeName, kit, openParty, openBoard,
-- openWatch, invitePanel, refresh
function PlayCards.draw(ctx: any): Frame
	local T, S, L, K = ctx.T, ctx.S, ctx.L, ctx.kit
	local new, text = T.new, T.text
	if not root or not root.Parent then
		root = new("Frame", { Name = "Cards", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 5 }, ctx.lobby)
	end
	local R = root :: Frame
	R.Visible = true
	R:ClearAllChildren()
	playBtn = nil
	-- a dark floor under the cards and a faint one under the top bar, the lineup clear between them
	local floor = new("Frame", { Name = "Floor", BorderSizePixel = 0, BackgroundColor3 = Color3.fromRGB(10, 9, 16), ZIndex = 5,
		AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.fromScale(1, 0.48) }, R)
	new("UIGradient", { Rotation = 270, Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.04), NumberSequenceKeypoint.new(0.5, 0.4), NumberSequenceKeypoint.new(1, 1) }) }, floor)
	local sky = new("Frame", { Name = "Sky", BorderSizePixel = 0, BackgroundColor3 = Color3.fromRGB(10, 9, 16), ZIndex = 5, Size = UDim2.fromScale(1, 0.16) }, R)
	new("UIGradient", { Rotation = 90, Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.55), NumberSequenceKeypoint.new(1, 1) }) }, sky)
	local pt = S.party
	local n = if pt then #pt.members else 1
	local lead = ctx.lead
	local c = L.compact
	local W, H = L.W, L.H
	local pad = if c then 12 else 32
	local card = cardOf(S, pt)
	local mode = pt and pt.mode
	local m: any = mode and PlayConfig.byId[mode]
	if card == "classic" and mode then lastClassic = mode end
	local pon = pt ~= nil and pt.ranked == true and card == "classic" -- (PARTY RANKED: the classic ladder)
	local huntRemote = (ReplicatedStorage:FindFirstChild("JankfireRemotes") :: any)
	huntRemote = huntRemote and huntRemote:FindFirstChild("Hunt")
	local zombiesOpen = ReplicatedStorage:GetAttribute("ZombiesOn") == true

	local function lbl(parent: Instance, name: string, s: string, size: number, color: Color3, font: Font?, align: Enum.TextXAlignment?): TextLabel
		local t = text(parent, name, s, size, color, font or T.FONT_BOLD, align)
		t.ZIndex = (parent :: any).ZIndex + 1
		return t
	end
	local function corner(o: Instance, r: number) local u = Instance.new("UICorner"); u.CornerRadius = UDim.new(0, r); u.Parent = o end
	local function onlyLeader(): boolean
		if lead then return true end
		ctx.notice("only the leader (" .. ctx.leaderName() .. ") picks")
		return false
	end
	local function flash()
		local b = playBtn
		if not b then return end
		local f = b:FindFirstChild("Flash") :: Frame?
		if f then
			f.BackgroundTransparency = 0.25
			TweenService:Create(f, TweenInfo.new(0.55, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { BackgroundTransparency = 1 }):Play()
		end
		local sc = b:FindFirstChildOfClass("UIScale")
		if sc then
			sc.Scale = 1.07
			TweenService:Create(sc, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
		end
	end
	local function start()
		if not pt then return end
		if card == "hunt" then
			if not huntRemote then ctx.notice(huntTitle() .. " isn't open yet"); return end
			(huntRemote :: RemoteEvent):FireServer("go")
			return
		end
		if card == "zombies" and not zombiesOpen then ctx.notice("ZOMBIES isn't open yet"); return end
		if not lead then ctx.notice("only the leader (" .. ctx.leaderName() .. ") starts the search"); return end
		if pt.queue or pt.found then return end
		task.spawn(ctx.ask, "find")
	end
	-- pick a card: the party's mode follows it (the leader's), PLAY flashes; the picked card again starts it
	local function pick(id: string)
		if id == card and id ~= "hunt" then start(); return end
		if id == "hunt" then
			if card == "hunt" then start(); return end
			S.card = "hunt"; ctx.refresh(); flash(); return
		end
		if not onlyLeader() then return end
		S.card = nil
		S.flashNext = true
		if id == "quick" then task.spawn(ctx.ask, "mode", PlayConfig.QUICKPLAY, false)
		elseif id == "duels" then
			local cur: any = mode and PlayConfig.byId[mode]
			local keep = cur and cur.ladder ~= "party" and not cur.quick and mode ~= PlayConfig.ZOMBIES
			task.spawn(ctx.ask, "mode", if keep then mode else duelFor(n), false)
		elseif id == "ranked" then
			local cur: any = mode and PlayConfig.byId[mode]
			local keep = cur and cur.ranked and cur.ladder ~= "party"
			local want = if keep then mode else duelFor(n)
			if not (PlayConfig.byId[want] and PlayConfig.byId[want].ranked) then want = "2v2" end
			task.spawn(ctx.ask, "mode", want, true)
		elseif id == "classic" then
			local classic = PlayConfig.classic()
			local want = lastClassic or (classic[1] and classic[1].id)
			if not want then ctx.notice("no classic modes here yet"); return end
			task.spawn(ctx.ask, "mode", want, false)
		elseif id == "zombies" then
			if not zombiesOpen then ctx.notice("ZOMBIES isn't open yet"); return end
			local zm: any = PlayConfig.byId[PlayConfig.ZOMBIES]
			if zm and n > zm.size then ctx.notice(("ZOMBIES is a squad of %d: your party is %d"):format(zm.size, n)); return end
			task.spawn(ctx.ask, "mode", PlayConfig.ZOMBIES, false)
		end
	end

	-- ---------------------------------------------------------------- the top bar
	local barH = if c then 36 else 42
	local back = new("TextButton", { Name = "Back", AutoButtonColor = false, BorderSizePixel = 0, Text = "", ZIndex = 6,
		Position = UDim2.fromOffset(pad, pad), Size = UDim2.fromOffset(if c then barH else 104, barH) }, R)
	corner(back, 8); if K then K.panel(back, { alpha = 0.3 }) end
	local bl = lbl(back, "Label", if c then "‹" else "‹  BACK", if c then 20 else 14, WHITE, T.FONT_HEAVY, Enum.TextXAlignment.Center)
	bl.Size = UDim2.fromScale(1, 1)
	back.MouseButton1Click:Connect(function() task.spawn(ctx.ask, "leave") end)
	local x = pad + (if c then barH else 104) + 12
	if not c then
		local t = lbl(R, "Title", "PLAY", 22, WHITE, T.FONT_HEAVY); t.ZIndex = 6
		t.Position = UDim2.fromOffset(x, pad); t.Size = UDim2.fromOffset(200, barH)
		if K then K.shadow(t) end
	end
	-- the party, top right: heads, open slots, n/4, INVITE
	local maxN = PlayConfig.PARTY_MAX or 4
	local head = barH - 10
	local invW = if c then 74 else 92
	local partyW = 12 + maxN * (head + 6) + 46 + invW + 10
	local party = new("Frame", { Name = "Party", BorderSizePixel = 0, ZIndex = 6, AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -pad, 0, pad), Size = UDim2.fromOffset(partyW, barH) }, R)
	corner(party, 8); if K then K.panel(party, { alpha = 0.3 }) end
	local function invite()
		if ctx.openParty then ctx.openParty() elseif ctx.invitePanel then ctx.invitePanel(true) end
	end
	for i = 1, maxN do
		local mem = pt and pt.members[i]
		local hx = 12 + (i - 1) * (head + 6)
		if mem then
			local h = ctx.headshot(party, mem.id or 0, mem.display or "?", head)
			h.Position = UDim2.fromOffset(hx, 5); h.ZIndex = 7
			for _, d in h:GetDescendants() do if d:IsA("GuiObject") then d.ZIndex = 8 end end
		else
			local slot = new("TextButton", { Name = "Open" .. i, AutoButtonColor = false, BackgroundTransparency = 1, Text = "+", ZIndex = 7,
				FontFace = T.FONT_HEAVY, TextSize = if c then 14 else 16, TextColor3 = MUTED, Position = UDim2.fromOffset(hx, 5), Size = UDim2.fromOffset(head, head) }, party)
			corner(slot, head // 2)
			local st = Instance.new("UIStroke"); st.Color = MUTED; st.Transparency = 0.35; st.Thickness = 1.5; st.ApplyStrokeMode = Enum.ApplyStrokeMode.Border; st.Parent = slot
			slot.MouseButton1Click:Connect(invite)
		end
	end
	local cnt = lbl(party, "Count", ("%d/%d"):format(n, maxN), if c then 13 else 15, WHITE, T.FONT_HEAVY, Enum.TextXAlignment.Center)
	cnt.Position = UDim2.fromOffset(12 + maxN * (head + 6), 0); cnt.Size = UDim2.fromOffset(46, barH)
	local inv = new("TextButton", { Name = "Invite", AutoButtonColor = false, BackgroundTransparency = 1, Text = "INVITE", ZIndex = 7,
		FontFace = T.FONT_HEAVY, TextSize = if c then 12 else 13, TextColor3 = WHITE, AnchorPoint = Vector2.new(1, 0.5),
		Position = UDim2.new(1, -6, 0.5, 0), Size = UDim2.fromOffset(invW, barH - 10) }, party)
	corner(inv, 6)
	local ist = Instance.new("UIStroke"); ist.Color = WHITE; ist.Transparency = 0.15; ist.Thickness = 1.5; ist.ApplyStrokeMode = Enum.ApplyStrokeMode.Border; ist.Parent = inv
	inv.MouseButton1Click:Connect(invite)
	-- MORE: PRIVATE MATCH, LEADERBOARD, WATCH OTHERS PLAY
	local moreW = if c then 96 else 112
	local moreB = new("TextButton", { Name = "More", AutoButtonColor = false, BorderSizePixel = 0, Text = "", ZIndex = 6,
		Position = if c then UDim2.fromOffset(pad + barH + 8, pad) else UDim2.new(1, -pad - partyW - 10 - moreW, 0, pad),
		Size = UDim2.fromOffset(moreW, barH) }, R)
	corner(moreB, 8); if K then K.panel(moreB, { alpha = if more then 0.1 else 0.3 }) end
	local ml = lbl(moreB, "Label", "MORE  ▾", if c then 12 else 13, WHITE, T.FONT_HEAVY, Enum.TextXAlignment.Center)
	ml.Size = UDim2.fromScale(1, 1)
	moreB.MouseButton1Click:Connect(function() more = not more; ctx.refresh() end)
	if more then
		local rows: { { string } } = { { "private", "PRIVATE MATCH" }, { "board", "LEADERBOARD" } }
		if ctx.openWatch then table.insert(rows, { "watch", "WATCH OTHERS PLAY" }) end
		local rh = if c then 34 else 40
		local mw = if c then 220 else 260
		local menu = new("Frame", { Name = "MoreMenu", BorderSizePixel = 0, ZIndex = 20,
			Position = UDim2.new(0, moreB.Position.X.Offset, moreB.Position.Y.Scale, pad + barH + 6),
			Size = UDim2.fromOffset(mw, #rows * rh + 12) }, R)
		if not c then menu.Position = UDim2.new(1, moreB.Position.X.Offset, 0, pad + barH + 6) end
		corner(menu, 8); if K then K.panel(menu, { alpha = 0.08 }) end
		local priv = m ~= nil and (PlayConfig.private(m, n) or (card == "classic" and not (pt and pt.fill)))
		for i, row in rows do
			local b = new("TextButton", { Name = row[1], AutoButtonColor = false, BackgroundTransparency = 1, Text = "", ZIndex = 21,
				Position = UDim2.fromOffset(6, 6 + (i - 1) * rh), Size = UDim2.new(1, -12, 0, rh) }, menu)
			local t = lbl(b, "Label", row[2], if c then 12 else 13, WHITE, T.FONT_HEAVY); t.ZIndex = 22
			t.Position = UDim2.fromOffset(10, 0); t.Size = UDim2.new(1, -70, 1, 0)
			if i > 1 then
				local ln = new("Frame", { BorderSizePixel = 0, BackgroundColor3 = WHITE, BackgroundTransparency = 0.88, ZIndex = 22, Size = UDim2.new(1, -16, 0, 1), Position = UDim2.fromOffset(8, 0) }, b)
				local _ = ln
			end
			if row[1] == "private" then
				local pill = new("Frame", { Name = "Pill", BorderSizePixel = 0, ZIndex = 22, BackgroundColor3 = if priv then Color3.fromRGB(255, 214, 110) else Color3.fromRGB(70, 68, 86),
					AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -10, 0.5, 0), Size = UDim2.fromOffset(42, 22) }, b)
				corner(pill, 11)
				local knob = new("Frame", { Name = "Knob", BorderSizePixel = 0, ZIndex = 23, BackgroundColor3 = if priv then INK else SOFT,
					AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(if priv then 1 else 0, if priv then -12 else 12, 0.5, 0), Size = UDim2.fromOffset(16, 16) }, pill)
				corner(knob, 8)
				local sub = lbl(b, "Sub", if priv then "your party only, never ranked" else "play only with your party", if c then 9 else 10, MUTED, T.FONT_BOLD)
				sub.ZIndex = 22; sub.Position = UDim2.fromOffset(10, rh - (if c then 13 else 15)); sub.Size = UDim2.new(1, -70, 0, 12)
				t.Position = UDim2.fromOffset(10, -6)
			end
			b.MouseButton1Click:Connect(function()
				if row[1] == "board" then more = false; if ctx.openBoard then ctx.openBoard() end; return end
				if row[1] == "watch" then more = false; if ctx.openWatch then ctx.openWatch() end; return end
				-- PRIVATE MATCH: the duel your party fills by itself (2: 1V1, 3: 1V1V1, 4: 2V2), or a classic mode with no fill
				if not onlyLeader() then return end
				if card == "classic" then task.spawn(ctx.ask, "fill", priv); return end
				if priv then task.spawn(ctx.ask, "mode", duelFor(n), false); return end
				local pm = privateFor(n)
				if not pm then ctx.notice("invite someone first: a private match is your party alone"); return end
				S.card = nil
				task.spawn(ctx.ask, "mode", pm, false)
			end)
		end
	end

	-- ---------------------------------------------------------------- the cards
	local gap = if c then 8 else 12
	local cw, ch, gx, gy, cols: number
	local gridW: number
	if c then
		gridW = math.floor((W - pad * 2) * 0.68)
		cols = 3
		cw = (gridW - gap * 2) / 3
		ch = math.floor(cw * 0.46)
		gx, gy = pad, H - pad - ch * 2 - gap
	else
		gridW = W - pad * 2
		cols = 6
		cw = (gridW - gap * 5) / 6
		ch = math.floor(math.clamp(cw * 0.64, 96, 150))
		gx, gy = pad, H - pad - ch
	end
	local stripH = if c then math.floor(ch * 0.36) else math.floor(ch * 0.36)
	local rank = myRank(S, pt)
	local classic = PlayConfig.classic()
	for i, cd in CARDS do
		local col, row = (i - 1) % cols, (i - 1) // cols
		local on = card == cd.id
		local dim = (cd.id == "zombies" and not zombiesOpen) or (cd.id == "hunt" and not huntRemote)
		local b = new("TextButton", { Name = "Card_" .. cd.id, AutoButtonColor = false, BorderSizePixel = 0, Text = "", ZIndex = 6, ClipsDescendants = true,
			BackgroundColor3 = Color3.fromRGB(20, 19, 28), Position = UDim2.fromOffset(gx + col * (cw + gap), gy + row * (ch + gap)), Size = UDim2.fromOffset(cw, ch) }, R)
		corner(b, 8)
		local pic = new("ImageLabel", { Name = "Pic", BackgroundTransparency = 1, ZIndex = 6, Image = MapCards.thumb(cd.pic), ScaleType = Enum.ScaleType.Crop,
			Size = UDim2.new(1, 0, 1, -stripH), ImageTransparency = if dim then 0.45 else 0 }, b)
		local _ = pic
		local strip = new("Frame", { Name = "Strip", BorderSizePixel = 0, ZIndex = 7, AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1),
			Size = UDim2.new(1, 0, 0, stripH), BackgroundColor3 = if on then LIGHT else Color3.fromRGB(26, 24, 36), BackgroundTransparency = 0 }, b)
		if on and K then K.box(strip, "light", { gloss = false }) end
		local name = if cd.id == "hunt" then huntTitle() else cd.name
		local sub = cd.sub
		if cd.id == "ranked" then sub = rankLine(rank) end
		if cd.id == "classic" then
			local names = {}
			for j, cm in classic do if j <= 2 then table.insert(names, title(cm.name)) end end
			sub = table.concat(names, ", ") .. (if #classic > 2 then (" +%d"):format(#classic - 2) else "")
		end
		if dim then sub = "Opens soon" end
		local nm = lbl(strip, "Name", name, if c then 13 else 16, if on then INK else WHITE, T.FONT_HEAVY)
		nm.ZIndex = 8
		if c then
			nm.Position = UDim2.fromOffset(10, 0); nm.Size = UDim2.new(1, -16, 1, 0)
		else
			nm.Position = UDim2.fromOffset(12, math.floor(stripH * 0.12)); nm.Size = UDim2.new(1, -18, 0, math.floor(stripH * 0.46))
			local sl = lbl(strip, "Sub", sub, 12, if on then INK_SOFT else SOFT, T.FONT_BOLD)
			sl.ZIndex = 8; sl.Position = UDim2.fromOffset(12, math.floor(stripH * 0.56)); sl.Size = UDim2.new(1, -18, 0, math.floor(stripH * 0.34))
			sl.TextTruncate = Enum.TextTruncate.AtEnd
		end
		nm.TextTruncate = Enum.TextTruncate.AtEnd
		if on then
			local st = Instance.new("UIStroke"); st.Color = WHITE; st.Thickness = if c then 2 else 3; st.ApplyStrokeMode = Enum.ApplyStrokeMode.Border; st.Parent = b
		end
		-- RANKED: your emblem on the picture's corner (Pack A)
		if cd.id == "ranked" and rank and rank.placed == true then
			local bs = if c then 34 else 52
			local holder = new("Frame", { Name = "Emblem", BackgroundTransparency = 1, ZIndex = 9, AnchorPoint = Vector2.new(1, 0),
				Position = UDim2.new(1, -6, 0, 4), Size = UDim2.fromOffset(bs, bs) }, b)
			local badge = RankedStyle.badge(holder, bs, rank)
			badge.Position = UDim2.fromOffset(0, 0)
		end
		b.MouseButton1Click:Connect(function() pick(cd.id) end)
	end

	-- ---------------------------------------------------------------- the picked card's options, one row up
	local optH = if c then 32 else 40
	local optY = gy - gap - optH
	local chips: { { id: string, label: string, on: boolean, ok: boolean, why: string?, act: () -> () } } = {}
	local info: string? = nil
	local tail: ((Frame, number) -> number)? = nil
	if card == "duels" then
		for _, dm in PlayConfig.MODES do
			local ok, why = PlayConfig.fits(dm, n, false)
			table.insert(chips, { id = dm.id, label = if dm.id == "1v1v1" then "FREE FOR ALL" else dm.name, on = mode == dm.id and not (pt and pt.ranked),
				ok = ok, why = why, act = function() task.spawn(ctx.ask, "mode", dm.id, false) end })
		end
	elseif card == "ranked" then
		for _, dm in PlayConfig.MODES do
			if dm.ranked then
				local ok, why = PlayConfig.fits(dm, n, true)
				table.insert(chips, { id = dm.id, label = dm.name, on = mode == dm.id, ok = ok, why = why, act = function() task.spawn(ctx.ask, "mode", dm.id, true) end })
			end
		end
		-- your rank in the picked size, right of the sizes: the emblem, the name in white, the points
		tail = function(row: Frame, x0: number): number
			local v = pt and S.ranked[pt.mode]
			if not v then return x0 end
			local bs = optH - 6
			local hb = new("Frame", { Name = "RankBadge", BackgroundTransparency = 1, ZIndex = 9, Position = UDim2.fromOffset(x0 + 10, 3), Size = UDim2.fromOffset(bs, bs) }, row)
			local badge = RankedStyle.badge(hb, bs, v); badge.Position = UDim2.fromOffset(0, 0)
			local _, num = ctx.rankBar(v)
			local t = lbl(row, "Rank", RankedStyle.label(v) .. "   " .. num, if c then 11 else 13, WHITE, T.FONT_HEAVY)
			t.ZIndex = 9; t.Position = UDim2.fromOffset(x0 + 16 + bs, 0); t.Size = UDim2.fromOffset(if c then 130 else 170, optH)
			return x0 + 16 + bs + (if c then 130 else 170)
		end
	elseif card == "classic" then
		if c then
			-- (a phone: ‹ MODE › through the list)
			local idx = 1
			for j, cm in classic do if cm.id == mode then idx = j end end
			local cur = classic[idx]
			table.insert(chips, { id = "prev", label = "‹", on = false, ok = true, act = function() if #classic > 0 then task.spawn(ctx.ask, "mode", classic[(idx - 2) % #classic + 1].id, pon) end end })
			table.insert(chips, { id = "cur", label = if cur then cur.name else "-", on = true, ok = true, act = function() end })
			table.insert(chips, { id = "next", label = "›", on = false, ok = true, act = function() if #classic > 0 then task.spawn(ctx.ask, "mode", classic[idx % #classic + 1].id, pon) end end })
		else
			for _, cm in classic do
				table.insert(chips, { id = cm.id, label = cm.name, on = mode == cm.id, ok = true, act = function()
					task.spawn(ctx.ask, "mode", cm.id, pon and cm.ranked == true)
				end })
			end
		end
		local fillOn = pt ~= nil and pt.fill == true
		table.insert(chips, { id = "fill", label = if fillOn then "FILL: ON" else "FILL: OFF", on = fillOn, ok = true, act = function() task.spawn(ctx.ask, "fill", not fillOn) end })
		table.insert(chips, { id = "pranked", label = if pon then "RANKED: ON" else "RANKED: OFF", on = pon, ok = true, act = function()
			local want = mode
			local cur: any = want and PlayConfig.byId[want]
			if not (cur and cur.ranked) then
				want = nil
				for _, cm in classic do if cm.ranked then want = cm.id; break end end
			end
			if not want then ctx.notice("no ranked classic modes yet"); return end
			task.spawn(ctx.ask, "mode", want, not pon)
		end })
	elseif card == "hunt" then
		info = ("%d IN THE HOUSE  ·  ITS OWN LOBBY"):format(tonumber(ReplicatedStorage:GetAttribute("HuntPlayers")) or 0)
	elseif card == "zombies" then
		info = if zombiesOpen then "1 TO 4 PLAYERS  ·  BOTS FILL THE EMPTY SLOTS" else "OPENS SOON"
	end
	-- a private duel's map: the leader's pick (MAP: name, a tap for the next)
	local privDuel = (card == "duels") and m ~= nil and PlayConfig.private(m, n) and pt and type(pt.maps) == "table" and #pt.maps > 0
	if privDuel then
		local list: { any } = { { id = "random", title = "RANDOM" } }
		for _, mp in pt.maps do table.insert(list, mp) end
		local idx = 1
		for j, mp in list do if mp.id == pt.map then idx = j end end
		table.insert(chips, { id = "map", label = "MAP: " .. string.upper(list[idx].title or list[idx].id), on = false, ok = true, act = function()
			task.spawn(ctx.ask, "map", list[idx % #list + 1].id)
		end })
	end
	if #chips > 0 or info then
		local row = new("Frame", { Name = "Options", BorderSizePixel = 0, ZIndex = 8, Size = UDim2.fromOffset(100, optH) }, R)
		corner(row, 8); if K then K.panel(row, { alpha = 0.25 }) end
		local x0 = 8
		local function chipW(s: string): number
			local w = (#s * (if c then 8 else 9)) + (if c then 18 else 26)
			return math.max(if c then 34 else 52, w)
		end
		if info then
			local t = lbl(row, "Info", info, if c then 11 else 13, WHITE, T.FONT_HEAVY, Enum.TextXAlignment.Center)
			t.ZIndex = 9; t.Position = UDim2.fromOffset(12, 0); t.Size = UDim2.fromOffset(chipW(info) + 30, optH)
			x0 = 12 + chipW(info) + 30 + 4
		end
		for _, chp in chips do
			local w = chipW(chp.label)
			local b = new("TextButton", { Name = chp.id, AutoButtonColor = false, BorderSizePixel = 0, ZIndex = 9, Text = chp.label,
				FontFace = T.FONT_HEAVY, TextSize = if c then 11 else 13, TextColor3 = if chp.on then INK elseif chp.ok then WHITE else MUTED,
				BackgroundColor3 = LIGHT, BackgroundTransparency = if chp.on then 0 else 1,
				Position = UDim2.fromOffset(x0, 4), Size = UDim2.fromOffset(w, optH - 8) }, row)
			corner(b, 6)
			if chp.on and K then K.box(b, "light", { gloss = false }); b.TextColor3 = INK end
			b.MouseButton1Click:Connect(function()
				if not onlyLeader() then return end
				if not chp.ok then ctx.notice(chp.why or "that doesn't fit your party"); return end
				S.flashNext = true
				chp.act()
			end)
			x0 += w + 4
		end
		if tail then x0 = tail(row, x0) end
		local rw = x0 + 8
		row.Size = UDim2.fromOffset(rw, optH)
		row.Position = if c then UDim2.fromOffset(gx, optY) else UDim2.fromOffset(math.floor(W / 2 - rw / 2), optY)
	else
		optY = gy
	end

	-- ---------------------------------------------------------------- PLAY
	local pw, ph: number
	local px, py: number
	if c then
		px = gx + gridW + gap
		pw = W - pad - px
		ph = ch * 2 + gap
		py = gy
	else
		pw, ph = 320, 82
		px = math.floor(W / 2 - pw / 2)
		py = optY - 14 - ph
	end
	-- what it starts
	local what: string
	if card == "quick" then what = "QUICK PLAY"
	elseif card == "hunt" then what = string.upper(huntTitle()) .. "  ·  ITS OWN LOBBY"
	elseif card == "zombies" then what = "ZOMBIES  ·  CO-OP"
	elseif card == "classic" then
		what = "CLASSIC  ·  " .. (if m then string.upper(m.name) else "?") .. (if pon then "  ·  RANKED" elseif pt and not pt.fill then "  ·  YOUR PARTY" else "")
	elseif card == "ranked" then what = "RANKED  ·  " .. (if m then m.name else "?")
	else
		local priv = m ~= nil and PlayConfig.private(m, n)
		what = (if priv then "PRIVATE  ·  " else "DUELS  ·  ") .. (if m then (if m.id == "1v1v1" then "FREE FOR ALL" else m.name) else "?")
	end
	local box = new("TextButton", { Name = "PlayButton", AutoButtonColor = false, BorderSizePixel = 0, Text = "", ZIndex = 10,
		Position = UDim2.fromOffset(px, py), Size = UDim2.fromOffset(pw, ph) }, R)
	corner(box, 12)
	new("UIScale", { Scale = 1 }, box)
	local big = if c then math.floor(math.min(ph * 0.34, pw * 0.2)) else 40
	local small = if c then 12 else 15
	local italic = Font.new(T.FONT_HEAVY.Family, Enum.FontWeight.Heavy, Enum.FontStyle.Italic)
	if pt and pt.found then
		if K then K.box(box, "gold") else box.BackgroundColor3 = Color3.fromRGB(255, 200, 80) end
		local t = lbl(box, "Big", if pt.found.waiting then "WAITING FOR AN ARENA" else "MATCH FOUND", if c then 18 else 26, INK, italic, Enum.TextXAlignment.Center)
		t.ZIndex = 12; t.Size = UDim2.new(1, 0, 0.6, 0)
		local cdl = lbl(box, "Countdown", "", small, INK, T.FONT_HEAVY, Enum.TextXAlignment.Center)
		cdl.ZIndex = 12; cdl.Position = UDim2.fromScale(0, 0.56); cdl.Size = UDim2.new(1, 0, 0.36, 0)
		cdl:SetAttribute("FoundAt", pt.found.at)
	elseif pt and pt.queue then
		if K then K.panel(box, { alpha = 0.12 }) end
		local t = lbl(box, "Clock", "SEARCHING", if c then 18 else 24, WHITE, italic, Enum.TextXAlignment.Center)
		t.ZIndex = 12; t.Size = UDim2.new(1, 0, 0.6, 0); t:SetAttribute("Since", pt.queue.since)
		local s2 = lbl(box, "What", what, small, SOFT, T.FONT_HEAVY, Enum.TextXAlignment.Center)
		s2.ZIndex = 12; s2.Position = UDim2.fromScale(0, 0.56); s2.Size = UDim2.new(1, 0, 0.36, 0); s2.TextTruncate = Enum.TextTruncate.AtEnd
		local track = new("Frame", { Name = "Track", BorderSizePixel = 0, ZIndex = 12, BackgroundColor3 = Color3.fromRGB(70, 68, 86), Position = UDim2.new(0, 16, 1, -7), Size = UDim2.new(1, -32, 0, 2) }, box)
		local dot = new("Frame", { Name = "Dot", BorderSizePixel = 0, ZIndex = 13, BackgroundColor3 = Color3.fromRGB(255, 214, 110), Size = UDim2.new(0.22, 0, 1, 0) }, track)
		local _ = dot
		if lead then
			local cancel = new("TextButton", { Name = "Cancel", AutoButtonColor = false, BorderSizePixel = 0, ZIndex = 10, Text = "CANCEL",
				FontFace = T.FONT_HEAVY, TextSize = if c then 11 else 13, TextColor3 = WHITE,
				Position = if c then UDim2.fromOffset(px, py - 36) else UDim2.fromOffset(px + pw + 10, py + ph // 2 - 20), Size = UDim2.fromOffset(if c then pw else 110, if c then 30 else 40) }, R)
			corner(cancel, 8); if K then K.panel(cancel, { alpha = 0.2 }) end
			cancel.MouseButton1Click:Connect(function() task.spawn(ctx.ask, "cancel") end)
		end
	elseif not lead and card ~= "hunt" then
		if K then K.panel(box, { alpha = 0.2 }) end
		local t = lbl(box, "Big", "WAITING FOR " .. string.upper(ctx.leaderName()), if c then 13 else 17, WHITE, T.FONT_HEAVY, Enum.TextXAlignment.Center)
		t.ZIndex = 12; t.Size = UDim2.new(1, -16, 0.6, 0); t.Position = UDim2.fromOffset(8, 0); t.TextTruncate = Enum.TextTruncate.AtEnd
		local s2 = lbl(box, "What", what, small, SOFT, T.FONT_HEAVY, Enum.TextXAlignment.Center)
		s2.ZIndex = 12; s2.Position = UDim2.fromScale(0, 0.56); s2.Size = UDim2.new(1, 0, 0.36, 0); s2.TextTruncate = Enum.TextTruncate.AtEnd
	else
		if K then K.box(box, "gold") else box.BackgroundColor3 = Color3.fromRGB(255, 200, 80) end
		local t = lbl(box, "Big", "PLAY", big, INK, italic, Enum.TextXAlignment.Center)
		t.ZIndex = 12; t.Size = UDim2.new(1, 0, if c then 0.58 else 0.62, 0); t.Position = UDim2.fromScale(0, if c then 0.1 else 0)
		local s2 = lbl(box, "What", what, small, INK, T.FONT_HEAVY, Enum.TextXAlignment.Center)
		s2.ZIndex = 12; s2.Position = UDim2.new(0, 8, if c then 0.62 else 0.58, 0); s2.Size = UDim2.new(1, -16, if c then 0.26 else 0.34, 0)
		s2.TextWrapped = c; s2.TextTruncate = if c then Enum.TextTruncate.None else Enum.TextTruncate.AtEnd
		box.MouseButton1Click:Connect(start)
	end
	local fl = new("Frame", { Name = "Flash", BorderSizePixel = 0, ZIndex = 14, BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, box)
	corner(fl, 12)
	playBtn = box
	if S.flashNext then S.flashNext = false; task.defer(flash) end
	return R
end

return PlayCards
