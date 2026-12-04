--!strict
-- PARTY UI: the PARTY panel. Rebuilt 3 Dec 2026 to the owner's pick (side-session-notes party_ui_mock_03dec.png: "Their
-- party system is more streamlined", the owner on a reference; the structure only, our own look and words) in the V3
-- kit with the shared KitStyle (glossy coloured boxes darker at the bottom, see-through panels with a soft gradient: the
-- owner on the mock, 3 Dec). Opened by the dock's PARTY (key J) in the hub and by PARTY on the Play screen.
--   * left: PARTY n / 4. your card first (LEADER), then the members (the leader sees LEAD and KICK on each), the open
--     slots, LEAVE PARTY
--   * right: search (name or @handle), the tabs ALL (this server) / FRIENDS (online in any JANKFIRE server) / THIS HUB,
--     each with its count, and the close button
--   * a card per player: head shot, display name, their platform (PC, controller, phone: the Device attribute their own
--     client reports), @handle; 1V1 (a duel challenge: Party's challenge, a private 1V1 once they say yes) and INVITE.
--     in a match: no buttons. an invite out: SENT and its clock. a friend in another server: INVITE only (it reaches
--     them there and their JOIN brings them here). a click on the card: their player card (ProfileUI; REPORT is there)
-- Studio: LocalPlayer attribute PartySample = true fills the grid with sample players for photos (no calls made)
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local UIS = game:GetService("UserInputService")
local GuiService = game:GetService("GuiService")

local T = require(script.Parent:WaitForChild("UiKit")).themeA()
local MenuCursor = require(script.Parent:WaitForChild("MenuCursor")) :: any
local PlayUI = require(script.Parent:WaitForChild("PlayUI"))
local Look = require(script.Parent:WaitForChild("HubLook")) :: any
local PlayConfig = require(game:GetService("ReplicatedStorage"):WaitForChild("Jankfire"):WaitForChild("PlayConfig"))

local me = Players.LocalPlayer
local pg = me:WaitForChild("PlayerGui")
local new, text = T.new, T.text
local ask, notice = PlayUI.ask, PlayUI.notice

local PartyUI = {}
local S: any = { open = false, list = {}, friends = {}, friendsT = -math.huge, tab = "all", query = "", fake = nil }

-- ------------------------------------------------------------------ the look
local WHITE = Color3.fromRGB(244, 244, 250)
local MUTED = Color3.fromRGB(160, 160, 178)
local DIM = Color3.fromRGB(112, 112, 130)
local INK = Color3.fromRGB(26, 27, 36)
local LAV = Color3.fromRGB(181, 138, 255)
-- one row height and one gap for the party column, the grid and the header (3 Dec 2026, the critic: the columns drifted)
local ROW, GAP = 80, 10
local function bs(w: Enum.FontWeight): Font return Font.new("rbxasset://fonts/families/BuilderSans.json", w) end
local F_NAME = bs(Enum.FontWeight.ExtraBold)
local F_BOLD = bs(Enum.FontWeight.Bold)
local F_MED = bs(Enum.FontWeight.Medium)
-- KitStyle (ui-mocks' shared module: the owner's gradients). until it's in the place, flat stand-ins in its colours
local kitMod: any = false
local function kit(): any
	if kitMod == false then
		local m = script.Parent:FindFirstChild("KitStyle")
		if m and m:IsA("ModuleScript") then
			local ok, r = pcall(require, m)
			kitMod = if ok then r else nil
		end
	end
	return if kitMod == false then nil else kitMod
end
local FLAT = { purple = Color3.fromRGB(118, 74, 214), gold = Color3.fromRGB(240, 196, 92), light = Color3.fromRGB(226, 226, 236) }
local function box(o: GuiObject, color: string)
	local K = kit()
	if K then K.box(o, color) else o.BackgroundColor3 = FLAT[color] or FLAT.purple; o.BackgroundTransparency = 0 end
end
local function panelStyle(o: GuiObject, alpha: number?)
	local K = kit()
	if K then K.panel(o, if alpha then { alpha = alpha } else nil) else o.BackgroundColor3 = Color3.fromRGB(26, 27, 36); o.BackgroundTransparency = alpha or 0.42 end
end
-- (3 Dec 2026, the owner: "Can the black or like dark gray parts be more transparent": KitStyle.PANEL_T 0.42, and its
-- shadow on light words so they read over the clearer panels. dark words on a gold or white box go without)
local plainText = text
text = function(...: any): TextLabel
	local t = plainText(...)
	local K = kit()
	local c = t.TextColor3
	if K and type(K.shadow) == "function" and (c.R + c.G + c.B) / 3 > 0.5 then pcall(K.shadow, t) end
	return t
end

-- a platform glyph drawn from frames (no picture to upload): pc, pad, phone (console = pad, vr = pc)
local function glyph(parent: Instance, kind: string?, x: number, y: number, s: number): Frame?
	if kind ~= "pc" and kind ~= "pad" and kind ~= "phone" and kind ~= "console" and kind ~= "vr" then return nil end
	local g = new("Frame", { Name = "Glyph", BackgroundTransparency = 1, Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(s * 1.2, s) }, parent)
	-- (3 Dec 2026, the panel's critic: thin outlines read as a stock icon set, and the old pad read as a battery. all
	-- three are solid silhouettes now, like the game's other small icons)
	local c = Color3.fromRGB(206, 206, 220)
	local function bar(px: number, py: number, w: number, h: number, col: Color3, r: number?): Frame
		local f = new("Frame", { BorderSizePixel = 0, BackgroundColor3 = col, Position = UDim2.fromOffset(px, py), Size = UDim2.fromOffset(w, h) }, g)
		if r then T.corner(f, r) end
		return f
	end
	if kind == "pad" or kind == "console" then
		-- a controller: the body, two grips hanging below it, a dark cross on the left and two dark buttons on the right
		bar(0, s * 0.16, s * 1.2, s * 0.52, c, math.floor(s * 0.24))
		bar(s * 0.02, s * 0.4, s * 0.44, s * 0.5, c, 99)
		bar(s * 0.74, s * 0.4, s * 0.44, s * 0.5, c, 99)
		bar(s * 0.17, s * 0.38, s * 0.3, math.max(1, s * 0.09), INK)
		bar(s * 0.275, s * 0.275, math.max(1, s * 0.09), s * 0.3, INK)
		bar(s * 0.8, s * 0.3, s * 0.12, s * 0.12, INK, 99)
		bar(s * 0.92, s * 0.44, s * 0.12, s * 0.12, INK, 99)
	elseif kind == "phone" then
		-- a phone: a solid slab with a dark speaker slot near the top
		bar(s * 0.32, 0, s * 0.56, s, c, math.floor(s * 0.14))
		bar(s * 0.5, s * 0.1, s * 0.2, math.max(1, s * 0.08), INK, 2)
	else
		-- a PC: a solid screen on a neck and a foot
		bar(0, 0, s * 1.2, s * 0.68, c, math.floor(s * 0.1))
		bar(s * 0.52, s * 0.66, s * 0.16, s * 0.2, c)
		bar(s * 0.3, s * 0.84, s * 0.6, math.max(1, s * 0.12), c, 2)
	end
	return g
end

-- the ranked badges (Shared.RankedStyle), loaded when first needed
local rsMod: any = false
local function rankedStyle(): any
	if rsMod == false then
		rsMod = nil
		local m = game:GetService("ReplicatedStorage"):WaitForChild("Jankfire"):FindFirstChild("RankedStyle")
		if m then local ok, r = pcall(require, m); if ok then rsMod = r end end
	end
	return rsMod
end

local thumbs: { [number]: string } = {}
local function headshot(parent: Instance, id: number, size: number, x: number, y: number, ring: boolean?): Frame
	local h = new("Frame", { Name = "Head", BorderSizePixel = 0, BackgroundColor3 = Color3.fromRGB(70, 66, 96), Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(size, size) }, parent)
	T.corner(h, 99)
	if ring then new("UIStroke", { Color = LAV, Thickness = 2 }, h) end
	if id > 0 then
		local img = new("ImageLabel", { Name = "Img", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), Image = thumbs[id] or "" }, h)
		T.corner(img, 99)
		if not thumbs[id] then
			task.spawn(function()
				local ok, url = pcall(function() return Players:GetUserThumbnailAsync(id, Enum.ThumbnailType.HeadShot, Enum.ThumbnailSize.Size100x100) end)
				if ok and type(url) == "string" then thumbs[id] = url; if img.Parent then img.Image = url end end
			end)
		end
	end
	return h
end

-- a small button: "gold" | "purple" | "light" (glossy) or "dark" (a see-through panel)
local function button(parent: Instance, name: string, label: string, kind: string, w: number, h: number, size: number?): TextButton
	local b = new("TextButton", { Name = name, AutoButtonColor = false, BorderSizePixel = 0, Size = UDim2.fromOffset(w, h), Text = "",
		BackgroundColor3 = INK }, parent)
	T.corner(b, 5)
	if kind == "dark" then panelStyle(b) else box(b, kind) end
	local t = text(b, "Label", label, size or 11, if kind == "gold" or kind == "light" then INK else WHITE, F_NAME, Enum.TextXAlignment.Center)
	t.Size = UDim2.fromScale(1, 1); t.ZIndex = b.ZIndex + 2
	return b
end
local function hover(o: GuiObject, stroke: UIStroke?)
	if not stroke then return end
	local base = stroke.Transparency
	o.MouseEnter:Connect(function() stroke.Transparency = 0.15 end)
	o.MouseLeave:Connect(function() stroke.Transparency = base end)
end

-- ------------------------------------------------------------------ the panel
local gui = new("ScreenGui", { Name = "JankParty", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 22,
	ZIndexBehavior = Enum.ZIndexBehavior.Sibling, Enabled = false }, pg)
local scaled = T.scaled(gui)
local shade = new("TextButton", { Name = "Shade", AutoButtonColor = false, Text = "", BorderSizePixel = 0, BackgroundColor3 = Color3.fromRGB(10, 10, 16),
	BackgroundTransparency = 0.26, Size = UDim2.fromScale(1, 1), Modal = true }, scaled) -- (Modal: the mouse is free in first person)
-- (3 Dec 2026, the critics: signs and bodies behind the see-through cards fought the words. the cards stay as clear as
-- the owner asked; the world behind them is dimmed more instead, 0.38 -> 0.26)
local root = new("Frame", { Name = "Panel", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
	Size = UDim2.fromOffset(980, 600) }, scaled)
shade.MouseButton1Click:Connect(function() PartyUI.close() end)

local profileUI: any = false
local function viewCard(id: number)
	if id < 0 then notice("a stand-in has no card"); return end -- (Studio tests)
	if profileUI == false then
		profileUI = nil
		local m = script.Parent:FindFirstChild("ProfileUI")
		if m then local ok, r = pcall(require, m); if ok then profileUI = r end end
	end
	if not profileUI then notice("player cards aren't here"); return end
	pcall(profileUI.open, id, "profile")
end

local function clock(sec: number): string
	local s = math.max(0, math.floor(sec + 0.5))
	return ("%d:%02d"):format(s // 60, s % 60)
end
local function sent(o: any): number
	return if o.sentAt then math.max(0, (o.inviteLeft or 0) - (os.clock() - o.sentAt)) else (o.inviteLeft or 0)
end

-- the left column: one slot (a member, or open)
local function slot(parent: Instance, y: number, w: number, h: number, m: any?, lead: boolean, compact: boolean?)
	local f = new("Frame", { Name = if m then "Member" .. tostring(m.id) else "Open", BorderSizePixel = 0, Position = UDim2.fromOffset(0, y),
		Size = UDim2.fromOffset(w, h), BackgroundColor3 = INK }, parent)
	T.corner(f, 8)
	panelStyle(f, if m then nil else 0.55) -- (an open slot: a little clearer than a card)
	if not m then
		local ring = new("Frame", { Name = "Plus", BackgroundTransparency = 1, Position = UDim2.fromOffset(14, (h - 40) // 2), Size = UDim2.fromOffset(40, 40) }, f)
		T.corner(ring, 99)
		new("UIStroke", { Color = MUTED, Thickness = 1.5 }, ring)
		local p = text(ring, "Mark", "+", 20, MUTED, F_NAME, Enum.TextXAlignment.Center); p.Size = UDim2.fromScale(1, 1)
		local t = text(f, "Word", "Open slot", 13, MUTED, F_BOLD); t.Position = UDim2.fromOffset(66, 0); t.Size = UDim2.new(1, -70, 1, 0)
		-- (the + looks pressable, so it is: it goes to THIS SERVER and puts you in the search box)
		local add = new("TextButton", { Name = "Add", Text = "", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 4 }, f)
		add.MouseButton1Click:Connect(function()
			if S.tab ~= "all" then S.tab = "all"; PartyUI.refresh() end
			local box = S.searchBox
			if box and box.Parent then box:CaptureFocus() end
		end)
		return
	end
	local mine = m.id == me.UserId
	if compact then
		-- (a narrow screen: a strip of four small slots, the head and the name; a tap opens their card)
		headshot(f, m.id, 36, 8, (h - 36) // 2, mine)
		local nm2 = text(f, "Name", m.display or m.name or "?", 13, WHITE, F_NAME); nm2.Position = UDim2.fromOffset(50, 0); nm2.Size = UDim2.new(1, -56, 1, 0)
		nm2.TextTruncate = Enum.TextTruncate.AtEnd
		if m.leader then
			local d = new("Frame", { Name = "Leader", BorderSizePixel = 0, BackgroundColor3 = LAV, Position = UDim2.fromOffset(36, 8), Size = UDim2.fromOffset(9, 9), Rotation = 45 }, f)
		end
		if not mine then
			local hit = new("TextButton", { Name = "View", Text = "", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, f)
			hit.MouseButton1Click:Connect(function() viewCard(m.id) end)
		end
		return
	end
	headshot(f, m.id, 44, 12, (h - 44) // 2, mine)
	-- (the leader's own LEADER is a flat mark, not a button; the leader's MAKE LEADER and KICK on the others are buttons, so
	-- the name leaves room for the wider one)
	local nameW = if lead and not mine and not m.leader then -170 else -150
	local nm = text(f, "Name", m.display or m.name or "?", 15, WHITE, F_NAME); nm.Position = UDim2.fromOffset(66, h // 2 - 19); nm.Size = UDim2.new(1, nameW, 0, 18)
	nm.TextTruncate = Enum.TextTruncate.AtEnd
	local hd = text(f, "Handle", "@" .. tostring(m.name or "?"), 11, MUTED, F_MED); hd.Position = UDim2.fromOffset(66, h // 2 + 1); hd.Size = UDim2.new(1, nameW, 0, 14)
	hd.TextTruncate = Enum.TextTruncate.AtEnd
	if m.leader then
		local chip = new("Frame", { Name = "Leader", BackgroundTransparency = 1, AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -10, 1, -10), Size = UDim2.fromOffset(62, 18) }, f)
		T.corner(chip, 4)
		new("UIStroke", { Color = LAV, Thickness = 1, Transparency = 0.25 }, chip)
		local t = text(chip, "Word", "LEADER", 10, LAV, F_NAME, Enum.TextXAlignment.Center); t.Size = UDim2.fromScale(1, 1); t.ZIndex = 3
	elseif lead and not mine then
		local l = button(f, "Lead", "MAKE LEADER", "dark", 86, 24, 10); l.AnchorPoint = Vector2.new(1, 0); l.Position = UDim2.new(1, -10, 0, 9)
		l.MouseButton1Click:Connect(function() task.spawn(ask, "promote", m.id) end)
		-- KICK is red and asks once more: the first tap turns it to SURE?, a second within 3 s kicks
		local k = button(f, "Kick", "KICK", "dark", 86, 24, 10); k.AnchorPoint = Vector2.new(1, 1); k.Position = UDim2.new(1, -10, 1, -9)
		local kl = k:FindFirstChild("Label") :: TextLabel?
		local ks = k:FindFirstChild("KitEdge") :: UIStroke?
		local RED = Color3.fromRGB(240, 110, 110)
		if kl then kl.TextColor3 = RED end
		if ks then ks.Color = RED; ks.Transparency = 0.45 end
		local armed = 0
		k.MouseButton1Click:Connect(function()
			if os.clock() - armed > 3 then
				armed = os.clock()
				if kl then kl.Text = "SURE?" end
				task.delay(3, function() if kl and kl.Parent and os.clock() - armed >= 3 then kl.Text = "KICK" end end)
				return
			end
			armed = 0
			task.spawn(ask, "kick", m.id)
		end)
	end
	if not mine then
		local hit = new("TextButton", { Name = "View", Text = "", BackgroundTransparency = 1, Size = UDim2.new(1, -106, 1, 0), ZIndex = 1 }, f)
		hit.MouseButton1Click:Connect(function() viewCard(m.id) end)
	end
end

-- one player card in the grid
local function card(parent: Instance, x: number, y: number, w: number, h: number, o: any)
	local f = new("TextButton", { Name = "Card" .. tostring(o.id), AutoButtonColor = false, Text = "", BorderSizePixel = 0,
		Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(w, h), BackgroundColor3 = INK }, parent)
	T.corner(f, 8)
	panelStyle(f)
	hover(f, f:FindFirstChildOfClass("UIStroke"))
	f.MouseButton1Click:Connect(function() if not o.far then viewCard(o.id) end end)
	headshot(f, o.id, 46, 12, 10, false)
	-- their best rank, a small emblem on the head's lower right (RankedStyle: the flat-3D emblems, 3 Dec 2026)
	if type(o.rank) == "table" and o.rank.placed == true then
		local RS = rankedStyle()
		if RS then
			pcall(function()
				local b = RS.badge(f, 30, o.rank)
				b.Position = UDim2.fromOffset(12 + 46 - 22, 10 + 46 - 24)
			end)
		end
	end
	local nm = text(f, "Name", o.display or o.name or "?", 15, WHITE, F_NAME); nm.Position = UDim2.fromOffset(68, 9); nm.Size = UDim2.new(1, -100, 0, 18)
	nm.TextTruncate = Enum.TextTruncate.AtEnd
	glyph(f, o.device, w - 28, 12, 14) -- (their platform, top right)
	local hd = text(f, "Handle", "@" .. tostring(o.name or "?"), 11, MUTED, F_MED); hd.Position = UDim2.fromOffset(68, 28); hd.Size = UDim2.new(1, -76, 0, 14)
	hd.TextTruncate = Enum.TextTruncate.AtEnd
	local by = h - 32
	local function status(word: string, dot: Color3?)
		local x0 = 68
		if dot then
			local d = new("Frame", { Name = "Dot", BorderSizePixel = 0, BackgroundColor3 = dot, Position = UDim2.fromOffset(68, by + 7), Size = UDim2.fromOffset(7, 7) }, f)
			T.corner(d, 99)
			x0 = 80
		end
		local t = text(f, "Status", word, 11, MUTED, F_MED); t.Position = UDim2.fromOffset(x0, by); t.Size = UDim2.fromOffset(w - x0 - 8, 20)
	end
	if o.mine then status("In your party"); return end
	if o.inMatch then status("In a match", Color3.fromRGB(232, 150, 70)); return end
	-- (3 Dec 2026, the critic: the buttons hung off their own edge. the pair now starts under the name and runs to the
	-- card's right edge)
	local bw = (w - 68 - 10 - 6) // 2
	if o.far then
		status("Other server")
		if o.invited then
			local s = button(f, "Sent", "SENT", "light", bw, 24, 11); s.AnchorPoint = Vector2.new(1, 0); s.Position = UDim2.new(1, -10, 0, by); s.BackgroundTransparency = 0.45
		else
			local iv = button(f, "Invite", "INVITE", "purple", bw, 24, 12); iv.AnchorPoint = Vector2.new(1, 0); iv.Position = UDim2.new(1, -10, 0, by)
			iv.MouseButton1Click:Connect(function()
				task.spawn(function()
					local r = ask("invitefar", o.id)
					if r.ok then o.invited = true; o.inviteLeft = PlayConfig.INVITE_TTL; o.sentAt = os.clock(); notice("invite sent to " .. (o.display or o.name)); PartyUI.refresh()
					else notice(r.why or "couldn't invite") end
				end)
			end)
		end
		return
	end
	-- 1V1 and INVITE (an invite out: SENT and its clock, a 1V1 sent: that button says so)
	local duelB = button(f, "Duel", if o.invited and o.duel then "SENT" else "1V1", if o.invited and o.duel then "light" else "gold", bw, 24, 12)
	duelB.Position = UDim2.fromOffset(68, by)
	local invB = button(f, "Invite", if o.invited and not o.duel then "SENT " .. clock(sent(o)) else "INVITE",
		if o.invited and not o.duel then "light" else "purple", bw, 24, if o.invited and not o.duel then 11 else 12)
	invB.Position = UDim2.fromOffset(68 + bw + 6, by)
	if o.invited then
		duelB.BackgroundTransparency = if o.duel then 0.45 else duelB.BackgroundTransparency
		invB.BackgroundTransparency = if o.duel then invB.BackgroundTransparency else 0.45
		return
	end
	duelB.MouseButton1Click:Connect(function()
		task.spawn(function()
			local r = ask("challenge", o.id)
			if r.ok then o.invited, o.duel, o.inviteLeft, o.sentAt = true, true, PlayConfig.INVITE_TTL, os.clock(); notice("1V1 sent to " .. (o.display or o.name)); PartyUI.refresh()
			else notice(r.why or "couldn't send") end
		end)
	end)
	invB.MouseButton1Click:Connect(function()
		task.spawn(function()
			local r = ask("invite", o.id)
			if r.ok then o.invited, o.duel, o.inviteLeft, o.sentAt = true, false, PlayConfig.INVITE_TTL, os.clock(); notice("invite sent to " .. (o.display or o.name)); PartyUI.refresh()
			else notice(r.why or "couldn't invite") end
		end)
	end)
end

-- the lists for each tab
local function lists(): ({ any }, { any }, { any })
	local here, hub = {}, {}
	local myHub = me:GetAttribute("Hub")
	for _, o in S.list do
		if not o.mine then
			table.insert(here, o)
			if myHub ~= nil and o.hub == myHub then table.insert(hub, o) end
		end
	end
	local friends = {}
	local byId = {}
	for _, o in S.list do byId[o.id] = o end
	for _, f in S.friends do
		local o = byId[f.id]
		if o then
			if not o.mine then table.insert(friends, o) end
		elseif f.far then
			table.insert(friends, f)
		end
	end
	local function order(a: any, b: any): boolean
		if (a.inMatch == true) ~= (b.inMatch == true) then return b.inMatch == true end
		return string.lower(a.display or a.name or "") < string.lower(b.display or b.name or "")
	end
	table.sort(here, order); table.sort(hub, order); table.sort(friends, order)
	return here, friends, hub
end

function PartyUI.refresh()
	if not S.open then return end
	for _, c in root:GetChildren() do if c:IsA("GuiObject") then c:Destroy() end end
	local cam = workspace.CurrentCamera
	local sz = S.fake or (if cam then cam.ViewportSize / T.scaleNow() else Vector2.new(1280, 720))
	local narrow = sz.X < 900
	local W = math.min(980, sz.X - 32)
	local H = math.min(600, sz.Y - 40)
	root.Size = UDim2.fromOffset(W, H)
	local pt = PlayUI.S.party
	local lead = pt ~= nil and pt.leader == me.UserId
	-- the party: a column on the left (a strip across the top on a narrow screen)
	local LW = if narrow then W else 252
	local title = text(root, "Title", "PARTY", 28, WHITE, Look.DISPLAY); title.Position = UDim2.fromOffset(2, 0); title.Size = UDim2.fromOffset(120, 34)
	local n = if pt then #pt.members else 1
	local count = text(root, "Count", ("%d / %d"):format(n, PlayConfig.PARTY_MAX), 15, MUTED, F_NAME); count.Position = UDim2.fromOffset(118, 10); count.Size = UDim2.fromOffset(60, 20)
	local col = new("Frame", { Name = "Party", BackgroundTransparency = 1, Position = UDim2.fromOffset(0, 46), Size = UDim2.fromOffset(LW, H - 46) }, root)
	local members: { any } = {}
	if pt then
		for _, m in pt.members do if m.id == me.UserId then table.insert(members, 1, m) else table.insert(members, m) end end
	else
		members = { { id = me.UserId, name = me.Name, display = me.DisplayName, leader = false } }
	end
	local slotsY = 0
	if narrow then
		local sw = (LW - 3 * 8) // 4
		for i = 1, PlayConfig.PARTY_MAX do
			local holder = new("Frame", { Name = "Slot" .. i, BackgroundTransparency = 1, Position = UDim2.fromOffset((i - 1) * (sw + 8), 0), Size = UDim2.fromOffset(sw, 62) }, col)
			slot(holder, 0, sw, 62, members[i], lead, true)
		end
		slotsY = 70
	else
		-- (the slots share the grid's row height and gap, ROW and GAP, so the two columns' rows line up)
		for i = 1, PlayConfig.PARTY_MAX do slot(col, (i - 1) * (ROW + GAP), LW, ROW, members[i], lead) end
		slotsY = PlayConfig.PARTY_MAX * (ROW + GAP)
		if pt and #pt.members > 1 then
			local lv = button(col, "LeaveParty", "LEAVE PARTY", "dark", LW, 38, 12); lv.Position = UDim2.fromOffset(0, slotsY + 4)
			lv.MouseButton1Click:Connect(function() task.spawn(ask, "leaveparty") end)
		end
	end
	-- the right: search, tabs, close, the grid
	local RX = if narrow then 0 else LW + 30
	local RY = if narrow then 46 + slotsY else 0
	local RW = W - RX
	local here, friends, hub = lists()
	local closeB = button(root, "Close", "", "dark", 36, 36); closeB.Position = UDim2.fromOffset(W - 36, RY)
	for _, r in { 45, -45 } do
		new("Frame", { Name = "X", BorderSizePixel = 0, BackgroundColor3 = WHITE, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.fromOffset(16, 2), Rotation = r, ZIndex = closeB.ZIndex + 2 }, closeB)
	end
	closeB.MouseButton1Click:Connect(function() PartyUI.close() end)
	-- (3 Dec 2026, the critics: ALL left out a friend in another server, so it's THIS SERVER now. the tabs are one width
	-- with one gap, the header's gaps all GAP, the count sits on the word's own line, and the tab you're on is a lighter
	-- panel with a lavender underline, not the purple of the INVITE buttons)
	local tabs = { { "all", if narrow then "Server" else "This server", #here }, { "friends", "Friends", #friends },
		{ "hub", if narrow then "Hub" else "This hub", #hub } }
	local TW = math.clamp((RW - 36 - 4 * GAP - 140) // 3, 64, 116)
	local tabsW = 3 * TW + 2 * GAP
	local searchW = math.max(120, RW - tabsW - 36 - 2 * GAP)
	local sb = new("Frame", { Name = "Search", BorderSizePixel = 0, Position = UDim2.fromOffset(RX, RY), Size = UDim2.fromOffset(searchW, 36), BackgroundColor3 = INK }, root)
	T.corner(sb, 6)
	panelStyle(sb)
	local lens = new("Frame", { Name = "Lens", BackgroundTransparency = 1, Position = UDim2.fromOffset(13, 11), Size = UDim2.fromOffset(10, 10) }, sb)
	T.corner(lens, 99)
	new("UIStroke", { Color = DIM, Thickness = 1.5 }, lens)
	new("Frame", { Name = "Handle", BorderSizePixel = 0, BackgroundColor3 = DIM, Position = UDim2.fromOffset(21, 21), Size = UDim2.fromOffset(5, 2), Rotation = 45 }, sb)
	local tb = new("TextBox", { Name = "Box", BackgroundTransparency = 1, Position = UDim2.fromOffset(34, 0), Size = UDim2.new(1, -42, 1, 0), Text = S.query,
		PlaceholderText = "Search players", PlaceholderColor3 = DIM, TextColor3 = WHITE, FontFace = F_MED, TextSize = 14, TextXAlignment = Enum.TextXAlignment.Left,
		ClearTextOnFocus = false }, sb)
	S.searchBox = tb
	-- (typing redraws the grid only: the box keeps its focus)
	tb:GetPropertyChangedSignal("Text"):Connect(function()
		if tb.Text == S.query then return end
		S.query = tb.Text
		PartyUI.drawGrid()
	end)
	local tx = RX + searchW + GAP
	for _, t in tabs do
		local on = S.tab == t[1]
		-- (named by the tab's key: TabAll / TabFriends / TabHub, whatever its word)
		local b = new("TextButton", { Name = "Tab" .. string.upper(string.sub(t[1], 1, 1)) .. string.sub(t[1], 2), AutoButtonColor = false, Text = "",
			BorderSizePixel = 0, Position = UDim2.fromOffset(tx, RY), Size = UDim2.fromOffset(TW, 36), BackgroundColor3 = INK }, root)
		T.corner(b, 6)
		panelStyle(b, if on then 0.12 else nil)
		if on then
			new("Frame", { Name = "Under", BorderSizePixel = 0, BackgroundColor3 = LAV, AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -3),
				Size = UDim2.new(1, -24, 0, 2), ZIndex = 3 }, b)
		end
		local countHex = if on then "#E8DEFF" else "#A0A0B2"
		local w = text(b, "Word", ("%s  <font color=\"%s\">%d</font>"):format(t[2], countHex, t[3]), 14, if on then WHITE else Color3.fromRGB(210, 210, 222),
			F_NAME, Enum.TextXAlignment.Center)
		w.RichText = true; w.Size = UDim2.fromScale(1, 1); w.ZIndex = 3
		b.MouseButton1Click:Connect(function() S.tab = t[1]; PartyUI.refresh(); if t[1] == "friends" then task.spawn(PartyUI.fetchFriends) end end)
		tx += TW + GAP
	end
	S.layout = { RX = RX, GY = RY + 46, RW = RW, H = H }
	PartyUI.drawGrid()
end

-- the grid alone (a search redraws just this)
function PartyUI.drawGrid()
	local L = S.layout
	if not S.open or not L then return end
	local old = root:FindFirstChild("Grid")
	if old then old:Destroy() end
	local here, friends, hub = lists()
	local shown = if S.tab == "friends" then friends elseif S.tab == "hub" then hub else here
	local q = string.lower(S.query)
	if q ~= "" then
		local keep = {}
		for _, o in shown do
			if string.find(string.lower(o.display or ""), q, 1, true) or string.find(string.lower(o.name or ""), q, 1, true) then table.insert(keep, o) end
		end
		shown = keep
	end
	local RX, GY, RW, H = L.RX, L.GY, L.RW, L.H
	local cols = if RW >= 640 then 3 elseif RW >= 420 then 2 else 1
	local gap = GAP
	local cw = (RW - (cols - 1) * gap) // cols -- (the grid's right edge meets the close button's)
	local ch = ROW
	local rows = math.ceil(#shown / cols)
	local sc = new("ScrollingFrame", { Name = "Grid", BackgroundTransparency = 1, BorderSizePixel = 0, Position = UDim2.fromOffset(RX, GY),
		Size = UDim2.fromOffset(RW, H - GY), CanvasSize = UDim2.fromOffset(0, rows * (ch + gap)), ScrollBarThickness = 3,
		ScrollBarImageColor3 = Color3.fromRGB(200, 200, 215), ScrollBarImageTransparency = 0.4, ScrollingDirection = Enum.ScrollingDirection.Y }, root)
	if #shown == 0 then
		local word = if q ~= "" then "Nobody by that name" elseif S.tab == "friends" then "No friends online in JANKFIRE right now"
			elseif S.tab == "hub" then "Nobody else in this hub" else "Nobody else in this server yet"
		local e = text(sc, "Empty", word, 13, MUTED, F_BOLD); e.Size = UDim2.new(1, 0, 0, 30)
	end
	for i, o in shown do
		local c = (i - 1) % cols
		local r = (i - 1) // cols
		card(sc, c * (cw + gap), r * (ch + gap), cw, ch, o)
	end
end

local function fetch()
	if S.sample then PartyUI.refresh(); return end
	local r = ask("players")
	S.list = if r.ok and type(r.list) == "table" then r.list else {}
	local t = os.clock()
	for _, o in S.list do if o.invited then o.sentAt = t end end
	PartyUI.refresh()
end
-- your friends online in other JANKFIRE servers (Player:GetFriendsOnline: their place and server). at most every 20 s
function PartyUI.fetchFriends()
	if S.sample or os.clock() - S.friendsT < 20 then return end
	S.friendsT = os.clock()
	local ok, list = pcall(function() return me:GetFriendsOnline(200) end)
	if not ok or type(list) ~= "table" then return end
	local out = {}
	for _, f in list do
		local id = tonumber(f.VisitorId)
		if not id then continue end
		local far = f.PlaceId == game.PlaceId and f.GameId ~= nil and f.GameId ~= game.JobId and Players:GetPlayerByUserId(id) == nil
		table.insert(out, { id = id, name = f.UserName, display = f.DisplayName or f.UserName, far = far })
	end
	S.friends = out
	PartyUI.refresh()
end

-- ------------------------------------------------------------------ your platform, for the others' cards
local lastDevice: string? = nil
local function device(): string
	if GuiService:IsTenFootInterface() then return "console" end
	local last = UIS:GetLastInputType()
	if last.Name:find("Gamepad") then return "pad" end
	if UIS.TouchEnabled and not UIS.KeyboardEnabled then return "phone" end
	return "pc"
end
local function reportDevice()
	local d = device()
	if d == lastDevice then return end
	lastDevice = d
	task.spawn(function() pcall(ask, "device", d) end)
end
task.delay(3, reportDevice)
UIS.LastInputTypeChanged:Connect(function() task.delay(0.5, reportDevice) end)

-- ------------------------------------------------------------------ open / close
local saved: any = nil
local function controls(on: boolean)
	pcall(function()
		local c = require(me:WaitForChild("PlayerScripts"):WaitForChild("PlayerModule") :: any):GetControls()
		if on then c:Enable() else c:Disable() end
	end)
end
function PartyUI.isOpen(): boolean return S.open end
function PartyUI.open()
	if not require(script.Parent:WaitForChild("MenuGate")).allowed("party") then return end -- (no hub menus in a match or a map room)
	if S.open or me:GetAttribute("Zone") == "match" then return end
	S.open = true
	saved = me:GetAttribute("LoadoutOpen")
	me:SetAttribute("LoadoutOpen", true) -- (a menu is up: hands and movement hold still, the mouse is free)
	if not PlayUI.isOpen() then controls(false) end
	gui.Enabled = true
	MenuCursor.set("party", true, function() return S.open end)
	PartyUI.refresh()
	task.spawn(fetch)
	task.spawn(PartyUI.fetchFriends)
end
function PartyUI.close()
	if not S.open then return end
	S.open = false
	gui.Enabled = false
	MenuCursor.set("party", false)
	if not PlayUI.isOpen() then
		me:SetAttribute("LoadoutOpen", if saved == true then true else false)
		controls(true)
	end
end
function PartyUI.toggle() if S.open then PartyUI.close() else PartyUI.open() end end
function PartyUI.fakeScreen(v: Vector2?) S.fake = v; PartyUI.refresh() end
-- the server pushed a new party view (PlayClient): the list's "in party" marks change too
function PartyUI.changed()
	if S.open then task.spawn(fetch) end
end

-- (Studio photos: sample players, no calls)
local SAMPLE = {
	{ "Looticus", "looticus", "pc" }, { "Frisk1636", "frisk1636", "pad" }, { "Trisangle", "trisangle", "phone", "match" },
	{ "Marrowfin", "marrowfin", "pc" }, { "kelp monarch", "kelpmonarch", "phone", "sent" }, { "Brisket", "brisket_bb", "pad" },
	{ "nova_pebble", "nova_pebble", "pc", "far" }, { "Halfmoon", "halfmoonhq", "phone" }, { "QuietRook", "quietrook", "pc", "match" },
	{ "lumen77", "lumen77", "pad" }, { "Sprocketz", "sprocketz", "pc" }, { "papercrane", "papercrane_", "phone" },
}
local function sample(on: boolean)
	S.sample = on
	if not on then S.list = {}; S.friends = {}; return end
	local list, friends = {}, {}
	local myHub = me:GetAttribute("Hub")
	for i, s in SAMPLE do
		local o = { id = -100 - i, display = s[1], name = s[2], device = s[3], inMatch = s[4] == "match", invited = s[4] == "sent", inviteLeft = 48,
			hub = if i % 2 == 0 then myHub else "other" }
		-- (a best rank on most of them, both ladders, for the rank badge on the card)
		local tiers = { "bronze", "silver", "gold", "platinum", "diamond", "master", "apex", "cardboard", "duck" }
		if i % 4 ~= 0 then
			local t = tiers[(i - 1) % #tiers + 1]
			o.rank = { tier = t, div = if t == "apex" or t == "duck" then nil else (i % 3) + 1, placed = true, n = 9,
				ladder = if t == "cardboard" or t == "duck" then "party" else "duels" }
		end
		if s[4] == "far" then o.far = true; table.insert(friends, o) else table.insert(list, o) end
		if i == 2 then table.insert(friends, { id = o.id }) end
	end
	S.list, S.friends = list, friends
end
if RunService:IsStudio() then
	me:GetAttributeChangedSignal("PartySample"):Connect(function() sample(me:GetAttribute("PartySample") == true); PartyUI.refresh() end)
end

local acc = 0
RunService.RenderStepped:Connect(function(dt)
	if not S.open then return end
	UIS.MouseBehavior = Enum.MouseBehavior.Default
	if me:GetAttribute("Zone") == "match" then PartyUI.close(); return end
	-- the SENT clocks tick
	acc += dt
	if acc < 1 then return end
	acc = 0
	for _, o in S.list do
		if o.invited and o.sentAt and sent(o) <= 0 then o.invited = false end
	end
	local grid = root:FindFirstChild("Grid")
	if grid then
		for _, o in S.list do
			local c = grid:FindFirstChild("Card" .. tostring(o.id))
			local b = c and c:FindFirstChild("Invite")
			local l = b and b:FindFirstChild("Label") :: TextLabel?
			if l and o.invited and not o.duel then l.Text = "SENT " .. clock(sent(o)) end
		end
	end
end)

return PartyUI
