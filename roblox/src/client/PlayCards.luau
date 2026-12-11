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
local TextService = game:GetService("TextService")
local Shared = ReplicatedStorage:WaitForChild("Jankfire")
local PlayConfig = require(Shared:WaitForChild("PlayConfig")) :: any
local Ranked = require(Shared:WaitForChild("Ranked")) :: any
local RankedStyle = require(Shared:WaitForChild("RankedStyle")) :: any
local MapCards = require(Shared:WaitForChild("MapCards")) :: any
local R4 = require(script.Parent:WaitForChild("Round4")) :: any -- (11 Dec 2026, round 4: the comic look, KitStyle.round4())

local me = Players.LocalPlayer
local PlayCards = {}

local WHITE = Color3.fromRGB(244, 244, 250)
local SOFT = Color3.fromRGB(196, 194, 214)
local MUTED = Color3.fromRGB(150, 150, 156)
local INK = Color3.fromRGB(22, 22, 25)
local INK_SOFT = Color3.fromRGB(70, 70, 76)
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

-- (4 Dec 2026, main for the owner: staged shots, no HUD, one camera height: a zombie in the hall, two players
-- mid-round, a 1v1 face-off, a busy arena, the house; RANKED keeps its emblem) uploaded Images, by card id; empty =
-- the map card's render
PlayCards.ART = { quick = "rbxassetid://130547495261770", duels = "rbxassetid://111180423806306", ranked = "", classic = "rbxassetid://134849779531940", hunt = "rbxassetid://121552508689708", zombies = "rbxassetid://131768375371853" } :: { [string]: string }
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
	local best: any = nil
	for id, v in S.ranked or {} do
		local m: any = PlayConfig.byId[id]
		if type(v) == "table" and m and m.ladder ~= "party" and v.placed == true then
			if not best or (v.rp or 0) + 1000 * (v.step or 0) > (best.rp or 0) + 1000 * (best.step or 0) then best = v end
		end
	end
	if best then return best end
	if pt and pt.ranked and S.ranked[pt.mode] then return S.ranked[pt.mode] end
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
	local r4 = R4.on()
	PlayCards.ctx = ctx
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
	local function autoText(parent: Instance, name: string, str: string, color: Color3, order: number, h: number, padX: number?): TextLabel
		local t = new("TextLabel", { Name = name, BackgroundTransparency = 1, ZIndex = (parent :: any).ZIndex + 1, LayoutOrder = order,
			AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, h), FontFace = T.FONT_HEAVY, TextSize = 13, TextColor3 = color, Text = str }, parent)
		local px = padX or 10
		if px > 0 then new("UIPadding", { PaddingLeft = UDim.new(0, px), PaddingRight = UDim.new(0, px) }, t) end
		return t
	end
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
			local want = duelFor(n)
			local best, bestScore = nil, -1
			for rid, v in S.ranked or {} do
				local rm: any = PlayConfig.byId[rid]
				if type(v) == "table" and v.placed == true and rm and rm.ranked and rm.ladder ~= "party" and PlayConfig.fits(rm, n, true) then
					local sc = (v.rp or 0) + 1000 * (v.step or 0)
					if sc > bestScore then best, bestScore = rid, sc end
				end
			end
			if best then want = best end
			if not (PlayConfig.byId[want] and PlayConfig.byId[want].ranked) then want = "2v2" end
			task.spawn(ctx.ask, "mode", want, true)
		elseif id == "classic" then
			local classic = PlayConfig.classic()
			local want = lastClassic or (classic[1] and classic[1].id)
			if not want then ctx.notice("no classic modes here yet"); return end
			task.spawn(function()
				ctx.ask("mode", want, false)
				local lo = PlayConfig.counts(want)
				if pt and not pt.fill and n < lo then ctx.ask("fill", true) end
			end)
		elseif id == "zombies" then
			if not zombiesOpen then ctx.notice("ZOMBIES isn't open yet"); return end
			local zm: any = PlayConfig.byId[PlayConfig.ZOMBIES]
			if zm and n > zm.size then ctx.notice(("ZOMBIES is a squad of %d: your party is %d"):format(zm.size, n)); return end
			task.spawn(ctx.ask, "mode", PlayConfig.ZOMBIES, false)
		end
	end

	-- ---------------------------------------------------------------- the top bar
	local barH = if c then 44 else 44 -- (round 1 critic: tap targets 44 px)
	local back = new("TextButton", { Name = "Back", AutoButtonColor = false, BorderSizePixel = 0, Text = "", ZIndex = 6,
		Position = UDim2.fromOffset(pad, pad), Size = UDim2.fromOffset(if c then barH else 104, barH) }, R)
	corner(back, 8); if K then K.panel(back, { alpha = 0.3 }) end
	local bl = lbl(back, "Label", if c then "‹" else "‹  BACK", if c then 22 else 14, WHITE, T.FONT_HEAVY, Enum.TextXAlignment.Center)
	bl.Size = UDim2.fromScale(1, 1)
	back.MouseButton1Click:Connect(function() task.spawn(ctx.ask, "leave") end)
	local x = pad + (if c then barH else 104) + 12
	if not c and not r4 then -- (round 4: one PLAY per screen, the big word)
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
			for _, o in { h, h:FindFirstChild("Img") } do
				if o then
					local uc = o:FindFirstChildOfClass("UICorner") or Instance.new("UICorner")
					uc.CornerRadius = UDim.new(0.5, 0); uc.Parent = o
				end
			end
		else
			local slot = new("TextButton", { Name = "Open" .. i, AutoButtonColor = false, BackgroundTransparency = 1, Text = "+", ZIndex = 7,
				FontFace = T.FONT_HEAVY, TextSize = if c then 16 else 18, TextColor3 = SOFT, Position = UDim2.fromOffset(hx, 5), Size = UDim2.fromOffset(head, head) }, party)
			corner(slot, head // 2)
			local st = Instance.new("UIStroke"); st.Color = SOFT; st.Transparency = 0.1; st.Thickness = 1.5; st.ApplyStrokeMode = Enum.ApplyStrokeMode.Border; st.Parent = slot
			slot.MouseButton1Click:Connect(invite)
		end
	end
	local cnt = lbl(party, "Count", ("%d/%d"):format(n, maxN), if c then 13 else 15, WHITE, T.FONT_HEAVY, Enum.TextXAlignment.Center)
	cnt.Position = UDim2.fromOffset(12 + maxN * (head + 6), 0); cnt.Size = UDim2.fromOffset(46, barH)
	local inv = new("TextButton", { Name = "Invite", AutoButtonColor = false, BackgroundTransparency = 1, Text = "INVITE", ZIndex = 7,
		FontFace = T.FONT_HEAVY, TextSize = if c then 12 else 13, TextColor3 = WHITE, AnchorPoint = Vector2.new(1, 0.5),
		Position = UDim2.new(1, -6, 0.5, 0), Size = UDim2.fromOffset(invW, barH - 10) }, party)
	corner(inv, 6)
	if r4 then inv.BackgroundTransparency = 0; inv.BackgroundColor3 = R4.CHAR2 -- (round 4: dark like MORE; red is PLAY's)
	elseif K then K.box(inv, "purple") else inv.BackgroundTransparency = 0; inv.BackgroundColor3 = Color3.fromRGB(198, 16, 24) end
	-- (the box's gradient tints the button's own text too: the label is a child, white)
	inv.Text = ""
	local il = lbl(inv, "Label", "INVITE", if c then 12 else 13, WHITE, T.FONT_HEAVY, Enum.TextXAlignment.Center)
	il.Size = UDim2.fromScale(1, 1); il.ZIndex = 9
	if K and K.shadow then K.shadow(il, 0.6) end
	inv.MouseButton1Click:Connect(invite)
	-- MORE: PRIVATE MATCH, LEADERBOARD, WATCH OTHERS PLAY
	local moreW = if c then 96 else 112
	local moreB = new("TextButton", { Name = "More", AutoButtonColor = false, BorderSizePixel = 0, Text = "", ZIndex = 6,
		Position = if c then UDim2.fromOffset(pad + barH + 8, pad) else UDim2.new(1, -pad - partyW - 10 - moreW, 0, pad),
		Size = UDim2.fromOffset(moreW, barH) }, R)
	corner(moreB, 8); if K then K.panel(moreB, { alpha = if more then 0.1 else 0.3 }) end
	local ml = lbl(moreB, "Label", "MORE", if c then 12 else 13, WHITE, T.FONT_HEAVY, Enum.TextXAlignment.Center)
	ml.Size = UDim2.new(1, -14, 1, 0)
	-- (a drawn chevron: the font has no ▾; it turns over while the menu is open)
	local chev = new("Frame", { Name = "Chevron", BackgroundTransparency = 1, ZIndex = 7, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.new(1, -18, 0.5, if more then -1 else 1), Size = UDim2.fromOffset(10, 6), Rotation = if more then 180 else 0 }, moreB)
	for sgn = -1, 1, 2 do
		new("Frame", { BorderSizePixel = 0, BackgroundColor3 = WHITE, ZIndex = 8, AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.new(0.5, sgn * 2.5, 0.5, 0), Size = UDim2.fromOffset(7, 2), Rotation = sgn * -40 }, chev)
	end
	moreB.MouseButton1Click:Connect(function() more = not more; ctx.refresh() end)
	if more then
		local rows: { { string } } = { { "private", "PRIVATE MATCH" }, { "board", "LEADERBOARD" } }
		if ctx.openWatch then table.insert(rows, { "watch", "WATCH OTHERS PLAY" }) end
		local rh = if c then 44 else 46
		local mw = if c then 220 else 260
		local menu = new("Frame", { Name = "MoreMenu", BorderSizePixel = 0, ZIndex = 20,
			Position = UDim2.new(0, moreB.Position.X.Offset, moreB.Position.Y.Scale, pad + barH + 6),
			Size = UDim2.fromOffset(mw, #rows * rh + 12) }, R)
		if not c then menu.AnchorPoint = Vector2.new(1, 0); menu.Position = UDim2.new(1, moreB.Position.X.Offset + moreW, 0, pad + barH + 6) end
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
			if row[1] ~= "private" then
				local ar = lbl(b, "Go", "›", if c then 18 else 20, SOFT, T.FONT_HEAVY, Enum.TextXAlignment.Right); ar.ZIndex = 22
				ar.AnchorPoint = Vector2.new(1, 0); ar.Position = UDim2.new(1, -12, 0, -1); ar.Size = UDim2.fromOffset(20, rh)
			end
			if row[1] == "private" then
				local pill = new("Frame", { Name = "Pill", BorderSizePixel = 0, ZIndex = 22, BackgroundColor3 = if priv then Color3.fromRGB(226, 36, 44) else Color3.fromRGB(70, 70, 76), -- (11 Dec: on = the PLAY red)
					AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -10, 0.5, 0), Size = UDim2.fromOffset(42, 22) }, b)
				corner(pill, 11)
				local knob = new("Frame", { Name = "Knob", BorderSizePixel = 0, ZIndex = 23, BackgroundColor3 = if priv then WHITE else SOFT,
					AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(if priv then 1 else 0, if priv then -12 else 12, 0.5, 0), Size = UDim2.fromOffset(16, 16) }, pill)
				corner(knob, 8)
				local st = lbl(b, "State", if priv then "ON" else "OFF", if c then 11 else 12, if priv then Color3.fromRGB(255, 92, 92) else SOFT, T.FONT_HEAVY, Enum.TextXAlignment.Right)
				st.ZIndex = 22; st.AnchorPoint = Vector2.new(1, 0.5); st.Position = UDim2.new(1, -58, 0.5, 0); st.Size = UDim2.fromOffset(34, 16)
				local sub = lbl(b, "Sub", if priv then "Your party only, never ranked" else "Play only with your party", if c then 11 else 12, SOFT, T.FONT_BOLD)
				sub.ZIndex = 22; sub.Position = UDim2.fromOffset(10, rh - (if c then 16 else 18)); sub.Size = UDim2.new(1, -100, 0, 14)
				t.Position = UDim2.fromOffset(10, -8)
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
		local b = new("TextButton", { Name = "Card_" .. cd.id, AutoButtonColor = false, BorderSizePixel = 0, Text = "", ZIndex = 6, ClipsDescendants = not r4,
			BackgroundColor3 = Color3.fromRGB(20, 20, 23), Position = UDim2.fromOffset(gx + col * (cw + gap), gy + row * (ch + gap)), Size = UDim2.fromOffset(cw, ch) }, R)
		corner(b, 8)
		local art = PlayCards.ART[cd.id]
		local pic = new("ImageLabel", { Name = "Pic", BackgroundTransparency = 1, ZIndex = 6, Image = if art and art ~= "" then art else MapCards.thumb(cd.pic), ScaleType = Enum.ScaleType.Crop,
			Size = UDim2.new(1, 0, 1, -stripH), ImageTransparency = if dim then 0.45 else 0 }, b)
		local _ = pic
		local strip = new("Frame", { Name = "Strip", BorderSizePixel = 0, ZIndex = 7, AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1),
			Size = UDim2.new(1, 0, 0, stripH), BackgroundColor3 = if on then Color3.fromRGB(226, 36, 44) else Color3.fromRGB(26, 26, 29), BackgroundTransparency = 0 }, b)
		if on and K then K.box(strip, "red", { gloss = false }) end -- (11 Dec: the picked mode in the PLAY red, not gold)
		local name = if cd.id == "hunt" then huntTitle() else cd.name
		local sub = cd.sub
		if cd.id == "ranked" then sub = rankLine(rank) end
		if cd.id == "classic" then
			local names = {}
			for j, cm in classic do if j <= 2 then table.insert(names, title(cm.name)) end end
			sub = (if classic[1] then title(classic[1].name) else "") .. (if #classic > 1 then (" and %d more"):format(#classic - 1) else "")
		end
		if dim then sub = "Opens soon" end
		local nm = lbl(strip, "Name", name, if c then 13 else 16, WHITE, T.FONT_HEAVY)
		nm.ZIndex = 8
		if c then
			nm.Position = UDim2.fromOffset(10, 0); nm.Size = UDim2.new(1, -16, 1, 0)
		else
			nm.Position = UDim2.fromOffset(12, math.floor(stripH * 0.12)); nm.Size = UDim2.new(1, -18, 0, math.floor(stripH * 0.46))
			local sl = lbl(strip, "Sub", sub, 13, if on then Color3.fromRGB(255, 228, 228) else Color3.fromRGB(214, 214, 220), T.FONT_BOLD)
			sl.ZIndex = 8; sl.Position = UDim2.fromOffset(12, math.floor(stripH * 0.56)); sl.Size = UDim2.new(1, -18, 0, math.floor(stripH * 0.34))
			sl.TextTruncate = Enum.TextTruncate.AtEnd
		end
		nm.TextTruncate = Enum.TextTruncate.AtEnd
		if on then
			local st = Instance.new("UIStroke"); st.Color = Color3.fromRGB(255, 92, 92); st.Thickness = if c then 2 else 3; st.ApplyStrokeMode = Enum.ApplyStrokeMode.Border; st.Parent = b
		end
		-- RANKED: your emblem on the picture's corner (Pack A)
		if cd.id == "ranked" and rank and rank.placed == true then
			local bs = if c then 34 else 52
			local holder = new("Frame", { Name = "Emblem", BackgroundTransparency = 1, ZIndex = 9, AnchorPoint = Vector2.new(1, 0),
				Position = UDim2.new(1, -10, 0, 8), Size = UDim2.fromOffset(bs, bs) }, b)
			local badge = RankedStyle.badge(holder, bs, { tier = rank.tier, placed = true, n = rank.n, ladder = rank.ladder })
			badge.Position = UDim2.fromOffset(0, 0)
		end
		b.MouseButton1Click:Connect(function() pick(cd.id) end)
	end

	-- ---------------------------------------------------------------- the picked card's options, one row up
	local optH = if c then 44 else 42
	local optY = gy - gap - optH
	local chips: { { id: string, label: string, on: boolean, ok: boolean, why: string?, act: () -> () } } = {}
	local info: string? = nil
	local tail: any = nil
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
		tail = function(row: Frame, nextOrder: () -> number, chipH: number)
			local v = pt and S.ranked[pt.mode]
			if not v then return end
			if v.placed ~= true then
				autoText(row, "Rank", ("PLACEMENTS %d/%d"):format(v.n or 0, v.need or Ranked.PLACEMENTS), WHITE, nextOrder(), chipH)
				return
			end
			local bs = chipH
			local hb = new("Frame", { Name = "RankBadge", BackgroundTransparency = 1, ZIndex = 9, LayoutOrder = nextOrder(), Size = UDim2.fromOffset(bs, bs) }, row)
			local badge = RankedStyle.badge(hb, bs, { tier = v.tier, placed = true, n = v.n, ladder = v.ladder }); badge.Position = UDim2.fromOffset(0, 0)
			local _, num = ctx.rankBar(v)
			autoText(row, "Rank", RankedStyle.label(v) .. "   " .. (if string.find(num, "/") then num .. " RP" else num), WHITE, nextOrder(), chipH, 4)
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
		table.insert(chips, { id = "fill", label = "FILL", on = fillOn, ok = true, act = function() task.spawn(ctx.ask, "fill", not fillOn) end })
		if fillOn then table.insert(chips, { id = "pranked", label = "RANKED", on = pon, ok = true, act = function()
			local want = mode
			local cur: any = want and PlayConfig.byId[want]
			if not (cur and cur.ranked) then
				want = nil
				for _, cm in classic do if cm.ranked then want = cm.id; break end end
			end
			if not want then ctx.notice("no ranked classic modes yet"); return end
			task.spawn(ctx.ask, "mode", want, not pon)
		end }) end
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
		-- (round 2 critics: uneven gaps, the rank reading as a fifth tab) one rule for every row: chips sized by their own
		-- text in a list layout (equal gaps), a divider before the switches and before the rank, ON / OFF on switches
		local row = new("Frame", { Name = "Options", BorderSizePixel = 0, ZIndex = 8, AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, optH) }, R)
		corner(row, 8); if K then K.panel(row, { alpha = 0.25 }) end
		new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center,
			SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0, 4) }, row)
		new("UIPadding", { PaddingLeft = UDim.new(0, 6), PaddingRight = UDim.new(0, 6) }, row)
		local order = 0
		local function nextOrder(): number order += 1; return order end
		local chipH = optH - 8
		local function divider()
			new("Frame", { Name = "Divider", BorderSizePixel = 0, BackgroundColor3 = WHITE, BackgroundTransparency = 0.72, ZIndex = 9,
				LayoutOrder = nextOrder(), Size = UDim2.fromOffset(1, optH - 18) }, row)
		end
		if info then autoText(row, "Info", info, WHITE, nextOrder(), chipH) end
		local divided = false
		for _, chp in chips do
			local toggle = chp.id == "fill" or chp.id == "pranked"
			if toggle and not divided then divided = true; divider() end
			if toggle then
				local on = chp.on
				local tb = new("TextButton", { Name = chp.id, AutoButtonColor = false, BackgroundTransparency = 1, Text = "", ZIndex = 9, LayoutOrder = nextOrder(),
					AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, chipH) }, row)
				new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center,
					SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0, 8) }, tb)
				new("UIPadding", { PaddingLeft = UDim.new(0, 8), PaddingRight = UDim.new(0, 8) }, tb)
				autoText(tb, "Label", if chp.id == "fill" then "FIND PLAYERS" else "RANKED", WHITE, 1, chipH, 0)
				autoText(tb, "State", if on then "ON" else "OFF", if on then Color3.fromRGB(255, 92, 92) else SOFT, 2, chipH, 0)
				local pill = new("Frame", { Name = "Pill", BorderSizePixel = 0, ZIndex = 10, LayoutOrder = 3, Size = UDim2.fromOffset(34, 20),
					BackgroundColor3 = if on then Color3.fromRGB(226, 36, 44) else Color3.fromRGB(70, 70, 76) }, tb)
				corner(pill, 10)
				local knob = new("Frame", { BorderSizePixel = 0, ZIndex = 11, BackgroundColor3 = if on then WHITE else SOFT, AnchorPoint = Vector2.new(0.5, 0.5),
					Position = UDim2.new(if on then 1 else 0, if on then -10 else 10, 0.5, 0), Size = UDim2.fromOffset(14, 14) }, pill)
				corner(knob, 7)
				tb.MouseButton1Click:Connect(function()
					if not onlyLeader() then return end
					chp.act()
				end)
				continue
			end
			local b = new("TextButton", { Name = chp.id, AutoButtonColor = false, BorderSizePixel = 0, ZIndex = 9, Text = chp.label, LayoutOrder = nextOrder(),
				AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, chipH), FontFace = T.FONT_HEAVY, TextSize = 13,
				TextColor3 = if chp.on then INK elseif chp.ok then WHITE else MUTED, BackgroundColor3 = LIGHT, BackgroundTransparency = if chp.on then 0 else 1 }, row)
			new("UIPadding", { PaddingLeft = UDim.new(0, if c then 12 else 16), PaddingRight = UDim.new(0, if c then 12 else 16) }, b)
			corner(b, 6)
			if chp.on then
				if K then K.box(b, "light", { gloss = false }); b.TextColor3 = INK end
			else
				-- (a faint rim, so it's clear each one is a button)
				local st = Instance.new("UIStroke"); st.Color = WHITE; st.Transparency = 0.84; st.ApplyStrokeMode = Enum.ApplyStrokeMode.Border; st.Parent = b
			end
			b.MouseButton1Click:Connect(function()
				if not onlyLeader() then return end
				if not chp.ok then ctx.notice(chp.why or "that doesn't fit your party"); return end
				S.flashNext = true
				chp.act()
			end)
		end
		if tail then divider(); (tail :: any)(row, nextOrder, chipH) end
		row.AnchorPoint = if c or r4 then Vector2.new(0, 0) else Vector2.new(0.5, 0)
		-- (round 4: the team bar starts at the cards' left edge, its lean clear of it)
		row.Position = if c then UDim2.fromOffset(gx, optY) elseif r4 then UDim2.fromOffset(gx + 14, optY) else UDim2.fromOffset(math.floor(W / 2), optY)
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
		local lo = if m then (PlayConfig.counts(m.id)) else 2
		what = "CLASSIC  ·  " .. (if m then string.upper(m.name) else "?") .. (if pon then "  ·  RANKED" elseif pt and not pt.fill and n >= lo then "  ·  PARTY ONLY" else "")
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
		if K then K.box(box, "red") else box.BackgroundColor3 = Color3.fromRGB(226, 36, 44) end -- (11 Dec: the dock PLAY's red, the owner: "play button doesnt match")
		local t = lbl(box, "Big", if pt.found.waiting then "WAITING FOR AN ARENA" else "MATCH FOUND", if c then 18 else 26, WHITE, italic, Enum.TextXAlignment.Center)
		t.ZIndex = 12; t.Size = UDim2.new(1, 0, 0.6, 0)
		local cdl = lbl(box, "Countdown", "", small, WHITE, T.FONT_HEAVY, Enum.TextXAlignment.Center)
		cdl.ZIndex = 12; cdl.Position = UDim2.fromScale(0, 0.56); cdl.Size = UDim2.new(1, 0, 0.36, 0)
		cdl:SetAttribute("FoundAt", pt.found.at)
	elseif pt and pt.queue then
		if K then K.panel(box, { alpha = 0.12 }) end
		local t = lbl(box, "Clock", "SEARCHING", if c then 18 else 24, WHITE, italic, Enum.TextXAlignment.Center)
		t.ZIndex = 12; t.Size = UDim2.new(1, 0, 0.6, 0); t:SetAttribute("Since", pt.queue.since)
		local s2 = lbl(box, "What", what, small, SOFT, T.FONT_HEAVY, Enum.TextXAlignment.Center)
		s2.ZIndex = 12; s2.Position = UDim2.fromScale(0, 0.56); s2.Size = UDim2.new(1, 0, 0.36, 0); s2.TextTruncate = Enum.TextTruncate.AtEnd
		local track = new("Frame", { Name = "Track", BorderSizePixel = 0, ZIndex = 12, BackgroundColor3 = Color3.fromRGB(70, 70, 76), Position = UDim2.new(0, 16, 1, -7), Size = UDim2.new(1, -32, 0, 2) }, box)
		local dot = new("Frame", { Name = "Dot", BorderSizePixel = 0, ZIndex = 13, BackgroundColor3 = Color3.fromRGB(226, 36, 44), Size = UDim2.new(0.22, 0, 1, 0) }, track)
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
	elseif r4 then
		-- (round 4: the PLAY word alone, the comic face with a hard red shadow, no box, no subtext (the owner). a phone:
		-- fitted to its zone, on the card grid's bottom line; a desktop: at the end of the card row, on the team bar's line)
		box.BackgroundTransparency = 1
		local t = lbl(box, "Big", "PLAY", big, INK, italic, Enum.TextXAlignment.Center)
		t.ZIndex = 12; t.Size = UDim2.fromScale(1, 1); t.TextYAlignment = Enum.TextYAlignment.Bottom
		local size: number
		if c then
			size = math.floor(math.min(pw * 0.9 / 2.75, ph * 0.9 / 0.95))
		else
			size = 86
			local bw, bh = math.floor(size * 3.1), math.floor(size * 1.2)
			box.AnchorPoint = Vector2.new(1, 1)
			box.Position = UDim2.fromOffset(W - pad, optY + optH + math.floor(size * 0.2))
			box.Size = UDim2.fromOffset(bw, bh)
			t.TextXAlignment = Enum.TextXAlignment.Right
		end
		R4.playWord(box, t, size)
		box.MouseButton1Click:Connect(start)
	else
		if K then K.box(box, "red") else box.BackgroundColor3 = Color3.fromRGB(226, 36, 44) end -- (11 Dec: the dock PLAY's red, the owner: "play button doesnt match")
		local t = lbl(box, "Big", "PLAY", big, WHITE, italic, Enum.TextXAlignment.Center)
		t.ZIndex = 12
		if c then t.Size = UDim2.new(1, 0, 0, big + 6); t.Position = UDim2.new(0, 0, 0.5, -big + 4)
		else t.Size = UDim2.new(1, 0, 0.62, 0); t.Position = UDim2.fromScale(0, 0) end
		local s2 = lbl(box, "What", what, if c then 13 else small, WHITE, T.FONT_HEAVY, Enum.TextXAlignment.Center)
		s2.ZIndex = 12
		if c then s2.Position = UDim2.new(0, 8, 0.5, 12); s2.Size = UDim2.new(1, -16, 0, 34)
		else s2.Position = UDim2.new(0, 8, 0.58, 0); s2.Size = UDim2.new(1, -16, 0.34, 0) end
		s2.TextWrapped = c; s2.TextTruncate = if c then Enum.TextTruncate.None else Enum.TextTruncate.AtEnd
		if c then s2.TextYAlignment = Enum.TextYAlignment.Top end
		box.MouseButton1Click:Connect(start)
	end
	local fl = new("Frame", { Name = "Flash", BorderSizePixel = 0, ZIndex = 14, BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, box)
	corner(fl, 12)
	if r4 and not (pt and (pt.found or pt.queue)) and (lead or card == "hunt") then fl.Visible = false end -- (round 4: the word has no box to flash)
	playBtn = box
	if S.flashNext then S.flashNext = false; task.defer(flash) end
	if r4 then
		if not PlayCards.r4wired then
			PlayCards.r4wired = true
			R4.changed.Event:Connect(function() if root and root.Visible and PlayCards.ctx then PlayCards.ctx.refresh() end end)
		end
		R4.watch("play", R, R4.play)
		R4.queue("play")
	end
	return R
end

return PlayCards
