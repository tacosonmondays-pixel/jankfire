--!strict
-- ZOMBIES extraction, your side (27 Nov 2026; roblox/docs/ZOMBIES.md 4; the server: server/ZombieExtract.luau).
--   the offer: EXTRACTION with the round band's odds (the owner's rewards are random, so their odds are on screen),
--     Y to call it (EXTRACT on a phone), the votes, the break's countdown
--   the hold-out: EXTRACTION · <area> with the time to the helicopter, then to the lift-off, and a marker on the pad
--     (on the screen's edge when it's behind you)
--   the helicopter: drawn here from the server's times (XT0, XLift) by ZM.heliAt; rotors turning, a searchlight, a red
--     beacon, its recorded hover (zm_heli) on its body
--   the reward screen after the extraction film (ZombieCine): Brass, XP, each roll with its odds and what dropped
-- plain labels only (the owner: no flavour text)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Jankfire")
local ZM = require(Shared:WaitForChild("ZM"))
local okR, Roster = pcall(require, Shared:WaitForChild("Roster"))
local function wrapName(id: string): string
	local row = okR and Roster and Roster.wrapById and Roster.wrapById[id]
	return string.upper(if row and row.name then row.name else id)
end
local T = require(script.Parent:WaitForChild("Theme")) :: any
local Keys = require(script.Parent:WaitForChild("Keys")) :: any
local Remotes = ReplicatedStorage:WaitForChild("JankfireRemotes")
local zr = Remotes:WaitForChild("Zm") :: RemoteEvent
local me = Players.LocalPlayer
local XC, XR = ZM.X, ZM.XR
local function srv(): number return workspace:GetServerTimeNow() end
local function arena(): Model?
	local n = me:GetAttribute("ZmArena")
	local a = if type(n) == "string" then workspace:FindFirstChild(n) else nil
	return if a and a:IsA("Model") then a else nil
end
local function clock(s: number): string
	s = math.max(0, math.ceil(s))
	return string.format("%d:%02d", s // 60, s % 60)
end
local function pct(p: number): string
	local v = p * 100
	return (if v < 1 and v > 0 then string.format("%.1f", v) else string.format("%d", math.floor(v + 0.5))) .. "%"
end

local gui = T.new("ScreenGui", { Name = "JankZmExtract", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 7, Enabled = true }, me:WaitForChild("PlayerGui"))
local root = T.scaled(gui)

-- ------------------------------------------------------------------ the offer
local offer = T.plate(root, "Offer", UDim2.new(0.5, -230, 0, 200), UDim2.fromOffset(460, 132))
offer.Visible = false
local oTitle = T.text(offer, "Title", "EXTRACTION", 20, T.ACCENT, T.FONT_HEAVY)
oTitle.Position = UDim2.fromOffset(14, 8); oTitle.Size = UDim2.fromOffset(200, 24)
local oTime = T.text(offer, "Time", "", 16, T.SOFT, T.FONT_BOLD, Enum.TextXAlignment.Right)
oTime.Position = UDim2.new(1, -94, 0, 10); oTime.Size = UDim2.fromOffset(80, 20)
T.key(offer, "Y", UDim2.fromOffset(14, 38))
local oCall = T.text(offer, "Call", "CALL IT", 14, T.TEXT, T.FONT_BOLD)
oCall.Position = UDim2.fromOffset(44, 38); oCall.Size = UDim2.fromOffset(240, 22)
local oVotes = T.text(offer, "Votes", "", 14, T.MUTED, T.FONT_BOLD, Enum.TextXAlignment.Right)
oVotes.Position = UDim2.new(1, -214, 0, 38); oVotes.Size = UDim2.fromOffset(200, 22)
local oOdds = T.text(offer, "Odds", "", 13, T.SOFT, T.FONT)
oOdds.Position = UDim2.fromOffset(14, 66); oOdds.Size = UDim2.new(1, -28, 0, 18)
local oWraps = T.text(offer, "Wraps", "", 13, T.SOFT, T.FONT)
oWraps.Position = UDim2.fromOffset(14, 86); oWraps.Size = UDim2.new(1, -28, 0, 18)
local oPay = T.text(offer, "Pay", "", 13, T.MUTED, T.FONT)
oPay.Position = UDim2.fromOffset(14, 106); oPay.Size = UDim2.new(1, -28, 0, 18)
-- (a phone: a button instead of the key)
local oBtn = T.new("TextButton", { Name = "Extract", BackgroundColor3 = T.ACCENT, BorderSizePixel = 0, Text = "EXTRACT",
	TextColor3 = T.INK, FontFace = T.FONT_HEAVY, TextSize = 15, AutoButtonColor = true, Visible = false,
	Position = UDim2.new(1, -126, 1, 8), Size = UDim2.fromOffset(112, 36) }, offer)
T.corner(oBtn)
local offerN = 0
-- the band's odds, and each zombies wrap's own share of the wrap roll (by weight among the ones open at that round)
local function oddsLine(n: number): (string, string, string)
	local b = ZM.xBand(n)
	if not b then return "", "", "" end
	local parts = {}
	for _, k in XR.rolls do
		if k == "wrap" and #ZM.xWraps(n) == 0 then continue end
		table.insert(parts, XR.names[k] .. "  " .. pct(b[k] or 0))
	end
	local ws, total = ZM.xWraps(n), 0
	for _, w in ws do total += (w.w or 1) end
	local wp = {}
	for _, w in ws do table.insert(wp, wrapName(w.id) .. "  " .. pct((b.wrap or 0) * (w.w or 1) / math.max(1, total))) end
	return table.concat(parts, "     "), table.concat(wp, "     "), string.format("+%d BRASS   +%d XP   (rounds %d+ odds)", b.brass, b.xp, b.from)
end
local function showOffer(n: number, need: number?)
	offerN = n
	local o, w, p = oddsLine(n)
	oOdds.Text, oWraps.Text, oPay.Text = o, w, p
	oVotes.Text = if need and need > 1 then ("VOTES 0/" .. need) else ""
	oBtn.Visible = Keys.isTouch()
	offer.Visible = true
end
local function vote()
	if not offer.Visible then return end
	zr:FireServer({ k = "xcall" })
end
Keys.began(function(io: any, gp: boolean)
	if gp then return end
	if io.KeyCode == Enum.KeyCode.Y then vote() end
end)
oBtn.Activated:Connect(vote)

-- ------------------------------------------------------------------ the hold-out
local hold = T.plate(root, "Hold", UDim2.new(0.5, -170, 0, 200), UDim2.fromOffset(340, 56))
hold.Visible = false
local hTitle = T.text(hold, "Title", "EXTRACTION", 16, T.ACCENT, T.FONT_HEAVY)
hTitle.Position = UDim2.fromOffset(14, 6); hTitle.Size = UDim2.new(1, -28, 0, 20)
local hTime = T.text(hold, "Time", "", 14, T.TEXT, T.FONT_BOLD)
hTime.Position = UDim2.fromOffset(14, 29); hTime.Size = UDim2.new(1, -28, 0, 20)
-- (3 Dec 2026, main: "a clear HUD cue when it arrives and a countdown while the window is open, as icon and timer") a
-- helicopter mark at the plate's left, the labels beside it
local hIcon = T.new("Frame", { Name = "Icon", BackgroundTransparency = 1, Position = UDim2.fromOffset(10, 10), Size = UDim2.fromOffset(36, 36) }, hold)
for _, b in { { 2, 6, 32, 3, 2 }, { 16, 8, 3, 5, 0 }, { 8, 13, 18, 12, 6 }, { 24, 17, 12, 3, 2 }, { 33, 13, 3, 8, 1 }, { 9, 28, 18, 2, 1 } } do
	local f = T.new("Frame", { BackgroundColor3 = T.ACCENT, BorderSizePixel = 0, Position = UDim2.fromOffset(b[1], b[2]), Size = UDim2.fromOffset(b[3], b[4]) }, hIcon)
	if b[5] > 0 then T.corner(f, b[5]) end
end
hTitle.Position = UDim2.fromOffset(54, 6); hTitle.Size = UDim2.new(1, -66, 0, 20)
hTime.Position = UDim2.fromOffset(54, 29); hTime.Size = UDim2.new(1, -66, 0, 20)
local mark = T.new("Frame", { Name = "Pad", AnchorPoint = Vector2.new(0.5, 0.5), BackgroundTransparency = 1, Size = UDim2.fromOffset(80, 44), Visible = false }, gui)
local dia = T.new("Frame", { Name = "Dia", AnchorPoint = Vector2.new(0.5, 0.5), BackgroundColor3 = T.ACCENT, BorderSizePixel = 0,
	Position = UDim2.new(0.5, 0, 0, 10), Size = UDim2.fromOffset(12, 12), Rotation = 45 }, mark)
T.edge(dia, Color3.new(0, 0, 0), 0.4)
local dist = T.text(mark, "Dist", "", 13, T.TEXT, T.FONT_BOLD, Enum.TextXAlignment.Center, true)
dist.Position = UDim2.fromOffset(0, 20); dist.Size = UDim2.new(1, 0, 0, 18)

-- ------------------------------------------------------------------ the helicopter (local, from the server's times)
-- which one flies: ZM.X.heli, a model in ReplicatedStorage.JankfireZmKit (ZmKit.importHeli). Its rotors turn about their
-- hubs (the model's HubMain / HubTail attributes: a 3-blade rotor's box centre isn't its hub); every zh_rotor* piece
-- about the main hub on the model's up axis, every zh_tail* piece about the tail hub on its side axis
local heli: Model? = nil
type Spinner = { p: BasePart, fromHub: CFrame }
local parts: { rotors: { Spinner }, tails: { Spinner }, doors: { Spinner }, beacon: BasePart?, body: BasePart?, hubMain: CFrame, hubTail: CFrame } =
	{ rotors = {}, tails = {}, doors = {}, beacon = nil, body = nil, hubMain = CFrame.new(), hubTail = CFrame.new() }
local folder = Instance.new("Folder")
folder.Name = "ZmLocal"
local spin, spinT, rate = 0, 0, 0
-- (4 Dec 2026) its running lights, the strobe, the blur discs, the searchlight's beam: built with it in build()
local extra: any = { strobe = nil, beamTo = nil, beamFrom = nil, discMain = nil, discTail = nil, lamp = nil }
local beamRay = RaycastParams.new()
beamRay.FilterType = Enum.RaycastFilterType.Exclude
local function build(): Model?
	if heli then return heli end
	local kit = ReplicatedStorage:FindFirstChild("JankfireZmKit")
	local want = me:GetAttribute("ZmHeli") -- (a test's side-by-side: this client's own pick over ZM.X.heli)
	local src = kit and (kit:FindFirstChild(if type(want) == "string" then want else (XC.heli or "Heli")) or kit:FindFirstChild("Heli"))
	if not src or not src:IsA("Model") then return nil end
	local m = src:Clone()
	local piv = m:GetPivot()
	local hm, ht = m:GetAttribute("HubMain"), m:GetAttribute("HubTail")
	local rotorAt, tailAt = nil, nil
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored, d.CanCollide, d.CanQuery, d.CanTouch = true, false, false, false
			local nm = string.lower(d.Name)
			if string.find(nm, "zh_rotor", 1, true) then rotorAt = rotorAt or d.Position
			elseif string.find(nm, "zh_tail", 1, true) then tailAt = tailAt or d.Position
			elseif string.find(nm, "zh_beacon", 1, true) then parts.beacon = d
			elseif string.find(nm, "zh_body", 1, true) then parts.body = parts.body or d
			elseif string.find(nm, "zh_open", 1, true) or string.find(nm, "zh_cabin", 1, true) then
				if not d:FindFirstChild("CabinLight") then
					local cl = Instance.new("PointLight") -- (the cabin's warm light: the way in and the glass read at night)
					cl.Name = "CabinLight"; cl.Color = Color3.fromRGB(255, 214, 168); cl.Range = 14; cl.Brightness = 1.4; cl.Shadows = false
					cl.Parent = d
				end
			elseif string.find(nm, "zh_lamp", 1, true) or string.find(nm, "zh_search", 1, true) then
				extra.lamp = extra.lamp or d
				if not d:FindFirstChildOfClass("SpotLight") then
					local sl = Instance.new("SpotLight")
					sl.Face = Enum.NormalId.Bottom; sl.Angle = 50; sl.Range = 70; sl.Brightness = 3.5
					sl.Color = Color3.fromRGB(240, 238, 226); sl.Shadows = true
					sl.Parent = d
				end
			end
		end
	end
	parts.hubMain = CFrame.new(if typeof(hm) == "Vector3" then hm else (if rotorAt then piv:PointToObjectSpace(rotorAt) else Vector3.zero))
	parts.hubTail = CFrame.new(if typeof(ht) == "Vector3" then ht else (if tailAt then piv:PointToObjectSpace(tailAt) else Vector3.zero))
	for _, d in m:GetDescendants() do
		if not d:IsA("BasePart") then continue end
		local nm = string.lower(d.Name)
		if string.find(nm, "zh_door", 1, true) then
			table.insert(parts.doors, { p = d, fromHub = piv:ToObjectSpace(d.CFrame) }) -- (the sliding door: from the pivot)
		elseif string.find(nm, "zh_rotor", 1, true) then
			table.insert(parts.rotors, { p = d, fromHub = (piv * parts.hubMain):ToObjectSpace(d.CFrame) })
		elseif string.find(nm, "zh_tail", 1, true) then
			table.insert(parts.tails, { p = d, fromHub = (piv * parts.hubTail):ToObjectSpace(d.CFrame) })
		end
	end
	if parts.beacon then
		local pl = Instance.new("PointLight")
		pl.Color = Color3.fromRGB(220, 50, 40); pl.Range = 10; pl.Brightness = 2; pl.Name = "Blink"
		pl.Parent = parts.beacon
	end
	-- (4 Dec 2026, main: "nav lights (red and green, plus a white strobe) ... an underside floodlight on the roof and the
	-- helicopter's belly ... a searchlight cone down to the roof ... rotor blur visible")
	local function bulb(name: string, at: Vector3, col: Color3, range: number, bright: number): BasePart
		local p = Instance.new("Part")
		p.Name = name
		p.Shape = Enum.PartType.Ball
		p.Size = Vector3.new(0.34, 0.34, 0.34)
		p.Material = Enum.Material.Neon
		p.Color = col
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.CFrame = piv * CFrame.new(at)
		local l = Instance.new("PointLight")
		l.Color = col; l.Range = range; l.Brightness = bright; l.Shadows = false
		l.Parent = p
		p.Parent = m
		return p
	end
	local body = parts.body
	if body then
		-- the body's box in the model's own frame (-Z is the nose, +X its right)
		local lo, hi = Vector3.one * math.huge, -Vector3.one * math.huge
		local bcf, bs = piv:ToObjectSpace(body.CFrame), body.Size / 2
		for _, sx in { -1, 1 } do for _, sy in { -1, 1 } do for _, sz in { -1, 1 } do
			local c = bcf:PointToWorldSpace(Vector3.new(bs.X * sx, bs.Y * sy, bs.Z * sz))
			lo, hi = lo:Min(c), hi:Max(c)
		end end end
		local midX, midY, midZ, len = (lo.X + hi.X) / 2, (lo.Y + hi.Y) / 2, (lo.Z + hi.Z) / 2, hi.Z - lo.Z
		bulb("ZhNavRed", Vector3.new(lo.X - 0.12, midY, midZ - len * 0.15), Color3.fromRGB(255, 42, 34), 7, 2.2) -- (left)
		bulb("ZhNavGreen", Vector3.new(hi.X + 0.12, midY, midZ - len * 0.15), Color3.fromRGB(46, 255, 104), 7, 2.2) -- (right)
		extra.strobe = bulb("ZhStrobe", Vector3.new(midX, lo.Y - 0.14, midZ + len * 0.22), Color3.new(1, 1, 1), 18, 3)
		local belly = bulb("ZhBelly", Vector3.new(midX, lo.Y - 1.6, midZ), Color3.fromRGB(255, 228, 192), 20, 2.4)
		belly.Transparency = 1
		-- the searchlight's beam: from the lamp (or the belly) straight down to whatever's under it
		local from = extra.lamp or body
		local a0 = Instance.new("Attachment")
		a0.Name = "ZhBeamFrom"
		a0.Parent = from
		if from == body then a0.WorldPosition = (piv * CFrame.new(midX, lo.Y, midZ - len * 0.2)).Position end
		local a1 = Instance.new("Attachment")
		a1.Name = "ZmHeliBeamTo"
		a1.Parent = workspace.Terrain
		local bm = Instance.new("Beam")
		bm.Attachment0, bm.Attachment1 = a0, a1
		bm.FaceCamera = true
		bm.Segments = 1
		bm.Width0, bm.Width1 = 1.1, 12
		bm.LightEmission, bm.LightInfluence = 1, 0
		bm.Color = ColorSequence.new(Color3.fromRGB(240, 236, 220))
		bm.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.6), NumberSequenceKeypoint.new(1, 0.95) })
		bm.Parent = from
		extra.beamFrom, extra.beamTo = a0, a1
	end
	-- the blur discs: a faint disc where each rotor turns, seen at speed
	local function disc(name: string, list: { Spinner }, at: CFrame): BasePart?
		if #list == 0 then return nil end
		local r = 0
		for _, s in list do r = math.max(r, s.fromHub.Position.Magnitude + math.max(s.p.Size.X, s.p.Size.Y, s.p.Size.Z) / 2) end
		local p = Instance.new("Part")
		p.Name = name
		p.Shape = Enum.PartType.Cylinder
		p.Size = Vector3.new(0.05, r * 2, r * 2)
		p.Material = Enum.Material.SmoothPlastic
		p.Color = Color3.fromRGB(78, 82, 92)
		p.Transparency = 1
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.CFrame = piv * at
		p.Parent = m
		return p
	end
	extra.discMain = disc("ZhBlurMain", parts.rotors, parts.hubMain * CFrame.Angles(0, 0, math.pi / 2)) -- (its axis up)
	extra.discTail = disc("ZhBlurTail", parts.tails, parts.hubTail) -- (its axis across)
	local lib = ReplicatedStorage:FindFirstChild("JankfireSounds")
	local hs = lib and lib:FindFirstChild("zm_heli")
	if hs and hs:IsA("Sound") and parts.body then
		local s = hs:Clone()
		s.Name = "Hover"
		s.Looped = true
		s.RollOffMode = Enum.RollOffMode.InverseTapered
		s.RollOffMinDistance = 30; s.RollOffMaxDistance = 900
		s.Parent = parts.body
	end
	heli = m
	return m
end
local function drop()
	if heli then heli:Destroy() end
	heli = nil
	if extra.beamTo then extra.beamTo:Destroy() end
	extra.strobe, extra.beamTo, extra.beamFrom, extra.discMain, extra.discTail, extra.lamp = nil, nil, nil, nil, nil, nil
	parts.rotors, parts.tails, parts.doors, parts.beacon, parts.body = {}, {}, {}, nil, nil
	rate, spin, spinT = 0, 0, 0
end

-- ------------------------------------------------------------------ the reward REVEAL
-- (3 Dec 2026, the owner on the old A PLATE card: "That extracted screen screams ai.."; main: a reward moment, not a
-- form.) client/ZombieReveal.luau draws it over the helicopter leaving: the banner, the round, the coins flying in, the
-- XP rolling over a level, what dropped landing one by one (the best last and biggest, the real 3D models), a new title
-- stamped in, the stats on one line; OPEN (a container: home, then it opens there), EQUIP (a wrap: on your primary),
-- DROP ODDS and BACK TO LOBBY. A tap skips to the end
local WHY = { share = "Not enough of the squad's fight", up = "Down for too long", active = "Not active enough", round = "Too early", error = "Something broke" }
local okRv, Reveal = pcall(require, script.Parent:WaitForChild("ZombieReveal"))
-- (4 Dec 2026) MenuCursor keeps LoadoutOpen up only while a registered screen or a Finishing flag holds it (0.5 s, then
-- it takes it down): the reveal registers itself, so the mouse stays free for its buttons and the camera watchdog
-- leaves the held shot under it alone
local okMC, MenuCursor = pcall(require, script.Parent:WaitForChild("MenuCursor"))
local rewardUp = false
local live: any = nil
local pendingOpen: string? = nil
local function goHome() zr:FireServer({ k = "xhome" }) end
-- EQUIP: the zombies wrap (on every gun) onto your primary now, the loadout's own op
local function equipWrap(wrap: string): boolean
	local lo = Remotes:FindFirstChild("Loadout") :: RemoteFunction?
	local s = me:GetAttribute("LoadoutNext")
	local wid = if type(s) == "string" then string.match(s, "^([^,]+)") else nil
	local e = wid and okR and Roster and Roster.byId[wid]
	if not (e and e.live and e.slot == "primary") then wid = "ar" end
	if not lo then return false end
	local ok, r = pcall(function() return (lo :: RemoteFunction):InvokeServer("wrap", wid, wrap, "full") end)
	return ok and type(r) == "table" and r.ok == true
end
local function showReward(res: any)
	if live then pcall(live.close); live = nil end
	if not (okRv and Reveal) then return end
	local okS, api = pcall(Reveal.show, gui, res, {
		home = goHome,
		open = function(kind: string) pendingOpen = kind; goHome() end,
		equip = equipWrap,
	})
	if not okS then warn("[jankfire] zombies reveal: " .. tostring(api)); return end
	live = api
	rewardUp = true
	me:SetAttribute("LoadoutOpen", true) -- (the mouse free for the buttons; the hands and guns hold still)
	if okMC and MenuCursor then
		MenuCursor.set("ZmReveal", true, function() return live == api and gui:FindFirstChild("ZmReveal", true) ~= nil end)
	end
	-- (4 Dec 2026: it sits over the held helicopter shot till BACK TO LOBBY; left alone it closes and takes you home at 28 s,
	-- before the server's own end of the game)
	task.delay(28, function()
		if live == api then pcall(api.close); live = nil; rewardUp = false; me:SetAttribute("LoadoutOpen", nil); goHome() end
	end)
end
-- OPEN: once you're home (out of the game, a body to stand on), that container opens through the normal opening
me:GetAttributeChangedSignal("ZmOn"):Connect(function()
	if me:GetAttribute("ZmOn") == true or not pendingOpen then return end
	local kind = pendingOpen :: string
	pendingOpen = nil
	if live then pcall(live.close); live = nil; rewardUp = false; me:SetAttribute("LoadoutOpen", nil) end
	task.spawn(function()
		local ch = me.Character or me.CharacterAdded:Wait()
		ch:WaitForChild("HumanoidRootPart", 10)
		task.wait(1.5)
		local lr = Remotes:FindFirstChild("Loot") :: RemoteFunction?
		local okO, LO = pcall(require, script.Parent:WaitForChild("LootOpening"))
		if not lr or not okO then return end
		local okI, res = pcall(function() return (lr :: RemoteFunction):InvokeServer("open", kind) end)
		if okI and type(res) == "table" and res.ok then pcall((LO :: any).play, kind, res, { quick = false, again = false }) end
	end)
end)
-- the film's own skip (ZombieCine: Space) asks for the card at once
local pendingRes: any = nil
me:GetAttributeChangedSignal("ZmCardNow"):Connect(function()
	if me:GetAttribute("ZmCardNow") and pendingRes then local r = pendingRes; pendingRes = nil; showReward(r) end
	me:SetAttribute("ZmCardNow", nil)
end)
Keys.began(function(io: any, gp: boolean)
	if gp or not rewardUp then return end
	if io.KeyCode == Enum.KeyCode.Return then goHome() end
end)
local xpToast = T.text(root, "XpToast", "", 18, T.ACCENT, T.FONT_HEAVY, Enum.TextXAlignment.Center, true)
xpToast.AnchorPoint = Vector2.new(0.5, 0); xpToast.Position = UDim2.new(0.5, 0, 0.5, 168); xpToast.Size = UDim2.fromOffset(500, 24)

zr.OnClientEvent:Connect(function(x: any)
	if type(x) ~= "table" then return end
	if x.k == "xoffer" then
		showOffer(tonumber(x.n) or 0, tonumber(x.need))
	elseif x.k == "xvote" then
		oVotes.Text = string.format("VOTES %d/%d", tonumber(x.yes) or 0, tonumber(x.need) or 1)
	elseif x.k == "xcall" then
		offer.Visible = false
	elseif x.k == "xout" then
		-- out with the helicopter: the round's HUD (the round, the boss bar, the credits) stays off from the film on
		for _, nm in (x.who or {}) :: { any } do if nm == me.DisplayName then me:SetAttribute("ZmHudOff", true) end end
	elseif x.k == "xreward" then
		local a = arena()
		local lift = a and a:GetAttribute("XLift")
		local at = if type(lift) == "number" then lift - XC.board + XC.outro else srv()
		pendingRes = x.res
		task.delay(math.max(0, at - srv()), function() if pendingRes == x.res then pendingRes = nil; showReward(x.res) end end)
	elseif x.k == "ztitle" then -- (a round title: a line under the round)
		xpToast.Text = "NEW TITLE  ·  " .. tostring(x.name)
		task.delay(6, function() if xpToast.Text == "NEW TITLE  ·  " .. tostring(x.name) then xpToast.Text = "" end end)
	elseif x.k == "xover" then
		local res = x.res
		if type(res) ~= "table" then return end
		xpToast.Text = if res.ok and (res.xp or 0) > 0 then ("+" .. tostring(res.xp) .. " XP" .. (if res.dry then "  (STUDIO TEST)" else ""))
			elseif not res.ok and res.why and WHY[res.why] then ("No XP: " .. string.lower(WHY[res.why])) else ""
		task.delay(10, function() xpToast.Text = "" end)
	end
end)

-- ------------------------------------------------------------------ every frame: the HUD's numbers, the helicopter
local labels: { [Instance]: { [string]: string } } = setmetatable({}, { __mode = "k" }) :: any
local function areaLabel(a: Model, id: string): string
	local c = labels[a]
	if not c then
		c = {}
		local ok, map = pcall(ZM.read, a)
		if ok and map then for k, ar in map.areas do c[k] = string.upper(ar.label) end end
		labels[a] = c
	end
	return c[id] or string.upper(id)
end
local lastSt = nil
RunService.RenderStepped:Connect(function(dt: number)
	local a = arena()
	local st = a and a:GetAttribute("XSt")
	if not a or (st ~= "offer" and offer.Visible) then offer.Visible = false end
	if offer.Visible and a then
		local bu = a:GetAttribute("BreakUntil")
		oTime.Text = if type(bu) == "number" then clock(bu - srv()) else ""
	end
	local z = a and XC.zones[a.Name]
	local t0 = a and a:GetAttribute("XT0")
	if not a or not z or type(t0) ~= "number" or (st ~= "hold" and st ~= "out") then
		hold.Visible = false; mark.Visible = false
		if heli then drop() end
		if folder.Parent then folder.Parent = nil end
		lastSt = st
		return
	end
	local pad = ZM.padOf(a:GetPivot(), z)
	local t = srv() - t0
	local liftAt = a:GetAttribute("XLift")
	local lift = if type(liftAt) == "number" then liftAt - t0 else nil
	-- the HUD (the hold-out only)
	if st == "hold" then
		hold.Visible = true
		hTitle.Text = "EXTRACTION  ·  " .. areaLabel(a, z.area or "")
		hTime.Text = if t < XC.over then ("HELICOPTER  " .. clock(XC.over - t)) else ("LIFT-OFF  " .. clock(XC.hold - t))
		local cam = workspace.CurrentCamera
		local P = pad.Position + Vector3.new(0, 7, 0)
		local v, on = cam:WorldToViewportPoint(P)
		local vs = cam.ViewportSize
		local px, py = v.X, v.Y
		if not on then
			-- behind you or off screen: on the edge, the side it's on
			local rel = cam.CFrame:PointToObjectSpace(P)
			local dir = Vector2.new(rel.X, -rel.Y)
			if dir.Magnitude < 1e-3 then dir = Vector2.new(0, 1) end
			dir = dir.Unit
			local cx, cy = vs.X / 2, vs.Y / 2
			local k = math.min((cx - 50) / math.max(1e-3, math.abs(dir.X)), (cy - 50) / math.max(1e-3, math.abs(dir.Y)))
			px, py = cx + dir.X * k, cy + dir.Y * k
		end
		mark.Position = UDim2.fromOffset(px, py)
		local ch = me.Character
		local hrp = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
		local d = if hrp then (hrp.Position - pad.Position).Magnitude else 0
		dist.Text = string.format("%d m", math.floor(d / 3.57 + 0.5))
		mark.Visible = true
	else
		hold.Visible = false; mark.Visible = false
	end
	-- the helicopter (4 Dec 2026: under the extraction reveal, ZombieCine's held shot (ZmHeliHold) slows its way out to
	-- XC.holdSlow, so it drifts up and away in view the whole time)
	local hh = me:GetAttribute("ZmHeliHold")
	local held = false
	if type(hh) == "number" and hh >= t0 then -- (this extraction's: an older one's left over is earlier than its start)
		local h0 = hh - t0
		if t > h0 then t = h0 + math.min((t - h0) * (XC.holdSlow or 0.1), XC.holdMax or math.huge); held = true end
	end
	local cf = ZM.heliAt(pad, z, t, lift)
	if lift and t > lift + 13 then cf = nil end -- (gone into the fog)
	if cf and held then -- (hovering: a slow bob and sway, so it's alive while it waits)
		local c = os.clock()
		cf = cf * CFrame.new(0, 0.3 * math.sin(c * 1.3), 0) * CFrame.Angles(0.025 * math.sin(c * 0.8), 0, 0.03 * math.sin(c * 1.05))
	end
	local m = if cf then build() else nil
	if not m or not cf then
		if heli and heli.Parent then heli.Parent = nil end
		return
	end
	if not folder.Parent then folder.Parent = workspace end
	if m.Parent ~= folder then
		m.Parent = folder
		local s = parts.body and parts.body:FindFirstChild("Hover") :: Sound?
		if s and not s.IsPlaying then s:Play() end
	end
	m:PivotTo(cf)
	-- the rotors: spinning up as it comes in, full on the pad
	local want = if t < XC.arrive + 1 then 6 else 24
	rate += (want - rate) * math.min(1, dt * 0.8)
	spin = (spin + rate * dt) % (math.pi * 2)
	spinT = (spinT + rate * 1.9 * dt) % (math.pi * 2)
	local blur = math.clamp((rate - 10) / 30, 0, 0.4) -- (a blur at speed)
	for _, r in parts.rotors do
		r.p.CFrame = cf * parts.hubMain * CFrame.Angles(0, spin, 0) * r.fromHub
		r.p.Transparency = blur
	end
	for _, r in parts.tails do r.p.CFrame = cf * parts.hubTail * CFrame.Angles(spinT, 0, 0) * r.fromHub end
	if extra.discMain then extra.discMain.Transparency = 1 - blur * 0.32 end
	if extra.discTail then extra.discTail.Transparency = 1 - blur * 0.3 end
	if extra.strobe then -- (a double flash)
		local ph = os.clock() % 1.4
		local on = ph < 0.05 or (ph > 0.17 and ph < 0.22)
		extra.strobe.Transparency = if on then 0 else 0.85
		local sl = extra.strobe:FindFirstChildOfClass("PointLight")
		if sl then sl.Enabled = on end
	end
	if extra.beamFrom and extra.beamTo then
		beamRay.FilterDescendantsInstances = { folder }
		local o = extra.beamFrom.WorldPosition
		local hit = workspace:Raycast(o, Vector3.new(0, -90, 0), beamRay)
		extra.beamTo.WorldPosition = if hit then hit.Position else o - Vector3.new(0, 60, 0)
	end
	-- the door: out of the hull a hair, then back along the boom, as the film says (ZM.X.film.door; from the lift-off)
	if #parts.doors > 0 then
		local open = Vector3.zero
		if lift then
			local ft = t - (lift - XC.board)
			local d0, d1 = XC.film.door[1], XC.film.door[2]
			local pop = math.clamp((ft - d0) / 0.25, 0, 1)
			local sl = math.clamp((ft - d0 - 0.2) / math.max(0.1, d1 - d0 - 0.2), 0, 1)
			sl = sl * sl * (3 - 2 * sl)
			local dA = heli and heli:GetAttribute("DoorAt")
			local side = if typeof(dA) == "Vector3" and dA.X < 0 then -1 else 1 -- (out of the hull on the door's own side)
			open = Vector3.new(math.abs(XC.doorSlide.X) * side * pop, 0, XC.doorSlide.Z * sl)
		end
		for _, r in parts.doors do r.p.CFrame = cf * CFrame.new(open) * r.fromHub end
	end
	if parts.beacon then
		local on = (os.clock() % 1.2) < 0.16
		parts.beacon.Transparency = if on then 0 else 0.75
		local bl = parts.beacon:FindFirstChild("Blink") :: PointLight?
		if bl then bl.Enabled = on end
	end
	lastSt = st
end)
me:GetAttributeChangedSignal("ZmArena"):Connect(function()
	if me:GetAttribute("ZmArena") then
		-- the helicopters' meshes and pictures loaded at the start (27 Nov test: built late, it showed grey for 2 s)
		task.spawn(function()
			local kit = ReplicatedStorage:WaitForChild("JankfireZmKit", 10)
			if kit then pcall(function() game:GetService("ContentProvider"):PreloadAsync(kit:GetChildren()) end) end
		end)
	end
	if not me:GetAttribute("ZmArena") then
		offer.Visible = false; hold.Visible = false; mark.Visible = false
		drop()
		me:SetAttribute("ZmHudOff", nil)
	end
end)
-- while the reward card is up the card has the screen: every other HUD off and the first-person gun hidden (held each
-- frame: some HUDs set themselves), each put back as it was
local heldGuis: { [ScreenGui]: boolean } = {}
local heldVm: { [BasePart]: number } = {}
RunService.RenderStepped:Connect(function()
	if rewardUp then
		local pg = me:FindFirstChild("PlayerGui")
		if pg then
			for _, g in pg:GetChildren() do
				if g:IsA("ScreenGui") and g ~= gui and g.Name ~= "CineBars" and g.Name ~= "JankZmCine" then
					if heldGuis[g] == nil then heldGuis[g] = g.Enabled end
					if g.Enabled then g.Enabled = false end
				end
			end
		end
		for _, d in workspace.CurrentCamera:GetDescendants() do
			if d:IsA("BasePart") and d.LocalTransparencyModifier < 1 then
				if heldVm[d] == nil then heldVm[d] = d.LocalTransparencyModifier end
				d.LocalTransparencyModifier = 1
			end
		end
	elseif next(heldGuis) or next(heldVm) then
		for g, was in heldGuis do if g.Parent then g.Enabled = was end end
		for d, was in heldVm do if d.Parent then d.LocalTransparencyModifier = was end end
		table.clear(heldGuis); table.clear(heldVm)
	end
end)
