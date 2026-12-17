--!strict
-- HOUSE HUNT's HOTBAR (3 Dec 2026; the owner: "you should have a hotbar for house hunt to show the items you currently
-- have!?" and "remove the punch push etc tool tip"). Bottom centre, in THE HOUSE's lobby and a round (not the hunter):
--   * one slot per carried item (the server's HuntItems "id:uses[+]", in its order), numbered 1-9 with the key on it; the
--     item's own held model as its picture (the items kit's hiH_<id>), a gold ring for a "+" one; a USED one greys with a
--     cross for the rest of the round; the shared item cooldown (HuntItemCd, HuntConfig.ITEMCD) drains over the usable
--     ones; empty slots aren't drawn
--   * the weapon in your hand (the bat, a fight-back weapon) as a slot of its own, its swing cooldown draining over it
--   * the moves on a smaller cap row beside it: each its key and one word (PUNCH, PUSH, SUPER, LIE), its cooldown
--     draining (HuntMoves.client's HuntNext_ / HuntCdLen_), a padlock or TRY as the shop says. No sentences
-- Using: the number keys (not while the trap menu is open: HuntClient's HuntTrapMenu); a phone taps a slot (the row
-- scrolls past 4); a pad taps LB to pick the next slot (a hold opens the trap menu: HuntClient) and clicks the right
-- stick to use it (RB is PUSH and every D-pad way is taken). The server checks every use (HuntItems)
-- (17 Dec 2026, the owner: "let us hold before placing them") an item you put down (HuntConfig.PLACE) goes in your hands
-- first: the same press again, or another slot, puts it away unspent; HuntPlacing.client shows its ghost and places it.
-- While you hold one the moves row starts with its keys (PLACE, TURN, PUT AWAY) in PUNCH's place
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UIS = game:GetService("UserInputService")

local me = Players.LocalPlayer
local pg = me:WaitForChild("PlayerGui")
local Remote = ReplicatedStorage:WaitForChild("JankfireRemotes"):WaitForChild("Hunt") :: RemoteEvent
local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
local KS: any = nil
pcall(function() KS = require(script.Parent:WaitForChild("KitStyle", 5)) end)
local Binds: any = nil
pcall(function() Binds = require(script.Parent:WaitForChild("Binds", 5)) end)
local KeysMod: any = nil
pcall(function() KeysMod = require(script.Parent:WaitForChild("Keys", 5)) end)

local FONT = Font.new("rbxasset://fonts/families/GothamSSm.json", Enum.FontWeight.Bold)
local TEXT, SOFT, DIM = Color3.fromRGB(240, 240, 246), Color3.fromRGB(196, 196, 210), Color3.fromRGB(120, 120, 132)
local GOLD = Color3.fromRGB(240, 196, 92)
local NAMES: { [string]: string } = {}
for _, t in (HC.TRAPS or {}) do NAMES[t.id] = t.name end
local function keyOf(id: string, fallback: string): string
	local ok, l = pcall(function() return Binds.label(id) end)
	return if ok and type(l) == "string" and l ~= "" then l else fallback
end
local function touch(): boolean return KeysMod ~= nil and KeysMod.isTouch() end
local function serverNow(): number return workspace:GetServerTimeNow() end

local function new(cls: string, props: { [string]: any }, parent: Instance?): any
	local o = Instance.new(cls)
	for k, v in props do (o :: any)[k] = v end
	if parent then o.Parent = parent end
	return o
end
local function corner(o: Instance, r: number) new("UICorner", { CornerRadius = UDim.new(0, r) }, o) end

local gui = new("ScreenGui", { Name = "HuntHotbar", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 5, Enabled = false }, pg)
local bar = new("Frame", { Name = "Bar", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -18),
	Size = UDim2.fromOffset(10, 74), AutomaticSize = Enum.AutomaticSize.X }, gui)
new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Bottom, Padding = UDim.new(0, 10),
	HorizontalAlignment = Enum.HorizontalAlignment.Center }, bar)
local slotsHolder = new("ScrollingFrame", { Name = "Slots", BackgroundTransparency = 1, BorderSizePixel = 0, Size = UDim2.fromOffset(10, 70),
	AutomaticCanvasSize = Enum.AutomaticSize.X, CanvasSize = UDim2.new(), ScrollBarThickness = 0, ScrollingDirection = Enum.ScrollingDirection.X,
	LayoutOrder = 1 }, bar)
new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Bottom, Padding = UDim.new(0, 6) }, slotsHolder)
local movesRow = new("Frame", { Name = "Moves", BackgroundTransparency = 1, Size = UDim2.fromOffset(10, 50), AutomaticSize = Enum.AutomaticSize.X, LayoutOrder = 2 }, bar)
new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Bottom, Padding = UDim.new(0, 5) }, movesRow)

-- ------------------------------------------------------------------ an item's picture: its held model in a viewport
local function picture(parent: Instance, id: string)
	local kit = ReplicatedStorage:FindFirstChild(HC.INTRO and HC.INTRO.kit or "")
	local src = kit and (kit:FindFirstChild("hiH_" .. id) or kit:FindFirstChild("hiP_" .. id))
	if not (src and src:IsA("Model")) then
		new("TextLabel", { BackgroundTransparency = 1, Size = UDim2.new(1, -8, 0, 16), Position = UDim2.new(0, 4, 0.5, -8), Text = NAMES[id] or string.upper(id),
			TextScaled = true, FontFace = FONT, TextColor3 = SOFT }, parent)
		return
	end
	local vp = new("ViewportFrame", { BackgroundTransparency = 1, Size = UDim2.new(1, -6, 1, -6), Position = UDim2.fromOffset(3, 3), Ambient = Color3.fromRGB(170, 170, 180),
		LightColor = Color3.fromRGB(255, 250, 240), LightDirection = Vector3.new(-1, -2, -1) }, parent)
	local m = src:Clone()
	m.Parent = vp
	local cf, size = m:GetBoundingBox()
	local cam = Instance.new("Camera")
	local r = math.max(size.X, size.Y, size.Z)
	cam.FieldOfView = 30
	cam.CFrame = CFrame.lookAt(cf.Position + Vector3.new(r * 1.1, r * 0.8, r * 1.6), cf.Position)
	cam.Parent = vp
	vp.CurrentCamera = cam
end

-- ------------------------------------------------------------------ the slots
type Slot = { frame: GuiObject, shade: Frame, n: number, id: string, used: boolean, weapon: boolean }
local slots: { Slot } = {}
local selected = 1
local lastKey = ""
local function useSlot(i: number)
	local s = slots[i]
	if not s or s.weapon or s.used then return end
	if HC.PLACE.items[s.id] then -- (into your hands, or away again: the player attribute HuntPlace = its slot)
		me:SetAttribute("HuntPlace", if me:GetAttribute("HuntPlace") == s.n then nil else s.n)
		return
	end
	me:SetAttribute("HuntPlace", nil)
	local cam = workspace.CurrentCamera
	Remote:FireServer("use", s.n, if cam then cam.CFrame.LookVector else nil)
end
local function slotFrame(order: number, id: string, n: number?, plus: boolean, used: boolean, weapon: boolean): Slot
	local f = new("TextButton", { AutoButtonColor = false, Text = "", Size = UDim2.fromOffset(62, 62), LayoutOrder = order, BorderSizePixel = 0,
		BackgroundColor3 = Color3.fromRGB(28, 28, 28) }, slotsHolder)
	corner(f, 8)
	if KS and KS.panel then pcall(KS.panel, f, { alpha = 0.35 }) end
	picture(f, id)
	if n then
		new("TextLabel", { BackgroundTransparency = 1, Position = UDim2.fromOffset(5, 3), Size = UDim2.fromOffset(16, 14), Text = tostring(n), TextSize = 13,
			FontFace = FONT, TextColor3 = TEXT, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 4 }, f)
	end
	if plus then new("UIStroke", { Color = GOLD, Thickness = 2, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, f) end
	local shade = new("Frame", { BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = 0.45, BorderSizePixel = 0, AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.fromScale(0, 1), Size = UDim2.fromScale(1, 0), ZIndex = 3 }, f)
	corner(shade, 8)
	if used then
		new("Frame", { BackgroundColor3 = Color3.fromRGB(20, 20, 20), BackgroundTransparency = 0.25, BorderSizePixel = 0, Size = UDim2.fromScale(1, 1), ZIndex = 5 }, f)
		new("TextLabel", { BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), Text = "✕", TextSize = 26, FontFace = FONT, TextColor3 = DIM, ZIndex = 6 }, f)
	end
	local s: Slot = { frame = f, shade = shade, n = n or 0, id = id, used = used, weapon = weapon }
	f.MouseButton1Click:Connect(function()
		for i, x in slots do if x == s then selected = i; useSlot(i) end end
	end)
	return s
end

-- the keys of the item in your hands: { cap, key, word } in its order; placeCap = PLACE's, dim while it can't go there
local placeCap: Frame? = nil
local function placeCapsOf(): { { string } }
	local held = tonumber(me:GetAttribute("HuntPlace"))
	if not held then return {} end
	local pad = string.sub(UIS:GetLastInputType().Name, 1, 7) == "Gamepad"
	local out = { { if pad then "RT" else keyOf("fire", "LMB"), "PLACE" } }
	if me:GetAttribute("HuntPlaceTurn") then table.insert(out, { if pad then "RB" else "R", "TURN" }) end
	table.insert(out, { if pad then "RS" else tostring(held), "PUT AWAY" })
	return out
end
local moveCaps: { { ov: Frame, key: string } } = {}
local function moveCap(order: number, key: string, word: string, need: string?, cd: string?): Frame
	local inLobby = me:GetAttribute("Hunt") == "lobby"
	local owned = need == nil or HC.ownsAttr(me, need)
	local locked = not owned and not inLobby
	local f = new("Frame", { Size = UDim2.fromOffset(if #word > 6 then 62 else 52, 46), LayoutOrder = order, BorderSizePixel = 0, BackgroundColor3 = Color3.fromRGB(28, 28, 28),
		ClipsDescendants = true, BackgroundTransparency = if locked then 0.6 else 0.2 }, movesRow)
	corner(f, 6)
	if KS and KS.panel then pcall(KS.panel, f, { alpha = if locked then 0.6 else 0.3 }) end
	new("TextLabel", { BackgroundTransparency = 1, Position = UDim2.fromOffset(0, 4), Size = UDim2.new(1, 0, 0, 20), Text = key, TextSize = 15, FontFace = FONT,
		TextColor3 = if locked then DIM else TEXT, ZIndex = 4 }, f)
	new("TextLabel", { BackgroundTransparency = 1, Position = UDim2.new(0, 0, 1, -19), Size = UDim2.new(1, 0, 0, 14), Text = word, TextSize = 10, FontFace = FONT,
		TextColor3 = if locked then DIM else SOFT, ZIndex = 4 }, f)
	if cd and not locked then
		local ov = new("Frame", { BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = 0.4, BorderSizePixel = 0, AnchorPoint = Vector2.new(0, 1),
			Position = UDim2.fromScale(0, 1), Size = UDim2.fromScale(1, 0), ZIndex = 3 }, f)
		table.insert(moveCaps, { ov = ov, key = cd })
	end
	if locked then
		new("TextLabel", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -3, 0, 2), Size = UDim2.fromOffset(12, 12), Text = "🔒",
			TextSize = 10, FontFace = FONT, TextColor3 = DIM, ZIndex = 5 }, f)
	elseif not owned and need then
		local t = new("TextLabel", { BackgroundColor3 = GOLD, BorderSizePixel = 0, AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -2, 0, 2),
			Size = UDim2.fromOffset(24, 12), Text = "TRY", TextSize = 9, FontFace = FONT, TextColor3 = Color3.fromRGB(34, 28, 18), ZIndex = 5 }, f)
		corner(t, 3)
	end
	return f
end

-- (3 Dec, main for the owner: "the main game's weapon loadout while waiting in the lobby, no damage") THE HOUSE's lobby:
-- a WEAPONS cap first on the row toggles them (server/Hunt.arms; the server takes them away for a round or when you
-- leave). A keyboard: a weapon-slot key (1-4) brings them out, and the held weapon's own key again puts them away,
-- the way Roblox's backpack does it (no letter: Y is the owner's dev red card, O is Roblox's camera zoom, which eats
-- the press); a pad's Y (a tap brings them out, a 0.6 s hold puts them away: a tap is NEXT WEAPON once they're out); a
-- phone taps the cap
local ACCENT = Color3.fromRGB(236, 236, 240) -- (11 Dec: no purple; white, not red, on the fight screen: red there means hurt)
local ARMS_PAD, ARMS_HOLD = Enum.KeyCode.ButtonY, 0.6
-- which loadout slot the weapon in your hand is (the Loadout attribute "ar,pistol,katana"; the HeldWeapon model's id)
local function heldSlot(): number?
	local ch = me.Character
	local hw = ch and ch:FindFirstChild("HeldWeapon")
	local wid = hw and (hw:GetAttribute("Wid") or hw:GetAttribute("Weapon"))
	if type(wid) ~= "string" then return nil end
	local i = 0
	for w in string.gmatch(tostring(me:GetAttribute("Loadout") or ""), "[^,]+") do
		i += 1
		if w == wid then return i end
	end
	return nil
end
local function heldSlotKey(): string
	local k = heldSlot()
	if k and Binds then
		local ok, l = pcall(Binds.label, "slot" .. k)
		if ok and type(l) == "string" and l ~= "" then return l end
	end
	return if k then tostring(k) else "1"
end
local function armsToggle(want: boolean?)
	Remote:FireServer("arms", if want == nil then me:GetAttribute("HuntArms") ~= true else want)
end
local function armsCap(parent: Instance, order: number, big: boolean)
	local on = me:GetAttribute("HuntArms") == true
	local f = new("TextButton", { AutoButtonColor = false, Text = "", Size = if big then UDim2.fromOffset(62, 62) else UDim2.fromOffset(64, 46), LayoutOrder = order,
		BorderSizePixel = 0, BackgroundColor3 = if on then Color3.fromRGB(44, 44, 44) else Color3.fromRGB(28, 28, 28), BackgroundTransparency = 0.2 }, parent)
	corner(f, if big then 8 else 6)
	if KS and KS.panel then pcall(KS.panel, f, { alpha = 0.3 }) end
	if on then new("UIStroke", { Color = ACCENT, Thickness = 2, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, f) end
	if not big then
		local pad = string.sub(UIS:GetLastInputType().Name, 1, 7) == "Gamepad"
		new("TextLabel", { BackgroundTransparency = 1, Position = UDim2.fromOffset(0, 4), Size = UDim2.new(1, 0, 0, 20), Text = if pad then "Y" else (if on then heldSlotKey() else "1"),
			TextSize = 15, FontFace = FONT, TextColor3 = TEXT, ZIndex = 4 }, f)
	end
	new("TextLabel", { BackgroundTransparency = 1, Position = if big then UDim2.new(0, 0, 0.5, -8) else UDim2.new(0, 0, 1, -19), Size = UDim2.new(1, 0, 0, if big then 16 else 14),
		Text = "WEAPONS", TextSize = if big then 11 else 10, FontFace = FONT, TextColor3 = if on then ACCENT else SOFT, ZIndex = 4 }, f)
	f.MouseButton1Click:Connect(function() armsToggle() end)
end

local function rebuild()
	for _, c in slotsHolder:GetChildren() do if c:IsA("GuiObject") then c:Destroy() end end
	for _, c in movesRow:GetChildren() do if c:IsA("GuiObject") then c:Destroy() end end
	slots = {}; moveCaps = {}; placeCap = nil
	local order = 0
	local wpn = me:GetAttribute("HuntWeapon")
	if type(wpn) == "string" then
		order += 1
		table.insert(slots, slotFrame(order, wpn, nil, false, false, true))
	end
	local raw = me:GetAttribute("HuntItems")
	local n = 0
	if type(raw) == "string" and me:GetAttribute("Hunt") == "round" then
		for id, uses, plus in string.gmatch(raw, "([%w_]+):(%d+)(%+?)") do
			n += 1
			if n > 9 then break end
			order += 1
			table.insert(slots, slotFrame(order, id, n, plus == "+", (tonumber(uses) or 0) <= 0, false))
		end
	end
	local lobby = me:GetAttribute("Hunt") == "lobby"
	local cnt = #slots
	-- (3 Dec: a phone's WEAPONS button is a slot, its moves row being its own on-screen buttons)
	if lobby and touch() then armsCap(slotsHolder, 0, true); cnt += 1 end
	slotsHolder.Visible = cnt > 0
	local show = if touch() then math.min(cnt, 4) else cnt
	slotsHolder.Size = UDim2.fromOffset(math.max(0, show * 62 + (show - 1) * 6), 66)
	if lobby and not touch() then armsCap(movesRow, 0, false) end
	-- the moves (the keyboard's caps: a phone has its own PUNCH / PUSH / SUPER PUSH buttons)
	if not touch() then
		local SM = HC.SHOP and HC.SHOP.moves
		local useShop = SM ~= nil and HC.shopOn()
		local caps = placeCapsOf()
		for k, c in caps do
			local f = moveCap(k - 10, c[1], c[2])
			if k == 1 then placeCap = f end
		end
		if #caps == 0 then moveCap(1, keyOf("fire", "LMB"), "PUNCH", if useShop then SM.punch else nil, "punch") end
		moveCap(2, keyOf("grapple", "E"), "PUSH", if useShop then SM.push else nil, "push")
		moveCap(3, keyOf("superpush", "Q"), "SUPER", if useShop then SM.super else nil, "super")
		moveCap(4, keyOf("reel", "X"), "LIE")
	end
	selected = math.clamp(selected, 1, math.max(1, cnt))
end

-- ------------------------------------------------------------------ every frame: visibility, cooldowns, selection
RunService.RenderStepped:Connect(function()
	local lo = me:GetAttribute("LoadoutOpen") -- (10 Dec: most menus close with false, not nil: the bar shows on arrival)
	local on = me:GetAttribute("Hunt") ~= nil and me:GetAttribute("HuntRole") ~= "gunman" and (lo == nil or lo == false)
		and pg:FindFirstChild("HuntPianoKeys") == nil and me:GetAttribute("HuntHide") == nil
	gui.Enabled = on
	if not on then return end
	local key = tostring(me:GetAttribute("HuntItems")) .. "|" .. tostring(me:GetAttribute("HuntWeapon")) .. "|" .. tostring(me:GetAttribute("Hunt"))
		.. "|" .. tostring(me:GetAttribute("HuntOwn")) .. "|" .. tostring(touch()) .. "|" .. tostring(me:GetAttribute("HuntArms"))
		.. "|" .. tostring(string.sub(UIS:GetLastInputType().Name, 1, 7) == "Gamepad") .. "|" .. tostring(heldSlot())
		.. "|" .. tostring(me:GetAttribute("HuntPlace")) .. tostring(me:GetAttribute("HuntPlaceTurn"))
	if key ~= lastKey then lastKey = key; rebuild() end
	local now = os.clock()
	local held = tonumber(me:GetAttribute("HuntPlace"))
	if placeCap then
		local dim = if me:GetAttribute("HuntPlaceOk") then 0 else 0.6
		for _, l in placeCap:GetChildren() do if l:IsA("TextLabel") then l.TextTransparency = dim end end
	end
	for _, c in moveCaps do
		local t, len = tonumber(me:GetAttribute("HuntNext_" .. c.key)), tonumber(me:GetAttribute("HuntCdLen_" .. c.key))
		c.ov.Size = UDim2.fromScale(1, if t and len and len > 0 then math.clamp((t - now) / len, 0, 1) else 0)
	end
	local cdEnd = tonumber(me:GetAttribute("HuntItemCd"))
	local k = if cdEnd then math.clamp((cdEnd - serverNow()) / (HC.ITEMCD or 3), 0, 1) else 0
	local pt, plen = tonumber(me:GetAttribute("HuntNext_punch")), tonumber(me:GetAttribute("HuntCdLen_punch"))
	local wk = if pt and plen and plen > 0 then math.clamp((pt - now) / plen, 0, 1) else 0
	for i, s in slots do
		s.shade.Size = UDim2.fromScale(1, if s.weapon then wk elseif s.used then 0 else k)
		local st = s.frame:FindFirstChild("Sel") :: UIStroke?
		local want = (i == selected and UIS.GamepadEnabled and #slots > 1) or (held ~= nil and s.n == held and not s.weapon)
		if want and not st then new("UIStroke", { Name = "Sel", Color = Color3.fromRGB(236, 236, 240), Thickness = 2 }, s.frame)
		elseif not want and st then st:Destroy() end
	end
end)

-- ------------------------------------------------------------------ input
-- (3 Dec) the lobby's weapons: a weapon-slot key brings them out, the held one's key again puts them away; a pad's Y:
-- a tap out, a hold away
local yAt = 0
local SLOTKEYS = { "slot1", "slot2", "slot3", "slot4" }
UIS.InputBegan:Connect(function(io: InputObject, gp: boolean)
	local lo = me:GetAttribute("LoadoutOpen")
	if gp or not gui.Enabled or me:GetAttribute("Hunt") ~= "lobby" or (lo ~= nil and lo ~= false) then return end
	local armed = me:GetAttribute("HuntArms") == true
	if io.KeyCode == ARMS_PAD then
		if not armed then armsToggle(true) else yAt = os.clock() end
		return
	end
	if Binds then
		for k, id in SLOTKEYS do
			local ok, hit = pcall(Binds.is, id, io)
			if ok and hit then
				if not armed then armsToggle(true)
				elseif heldSlot() == k then armsToggle(false) end
				return
			end
		end
	end
end)
UIS.InputEnded:Connect(function(io: InputObject)
	if io.KeyCode == ARMS_PAD then yAt = 0 end
end)
RunService.Heartbeat:Connect(function()
	if yAt > 0 and os.clock() - yAt >= ARMS_HOLD then
		yAt = 0
		if me:GetAttribute("HuntArms") == true and me:GetAttribute("Hunt") == "lobby" then armsToggle(false) end
	end
end)
local lbAt = 0
local NUM = { Enum.KeyCode.One, Enum.KeyCode.Two, Enum.KeyCode.Three, Enum.KeyCode.Four, Enum.KeyCode.Five, Enum.KeyCode.Six,
	Enum.KeyCode.Seven, Enum.KeyCode.Eight, Enum.KeyCode.Nine }
UIS.InputBegan:Connect(function(io: InputObject, gp: boolean)
	if gp or not gui.Enabled or me:GetAttribute("Hunt") ~= "round" then return end
	if me:GetAttribute("HuntTrapMenu") then return end -- (the trap menu buys with the number keys while it's open)
	local i = table.find(NUM, io.KeyCode)
	if i then
		-- (the number is the item's: the weapon slot, if any, has none)
		for j, s in slots do if s.n == i then selected = j; useSlot(j); return end end
		return
	end
	if io.KeyCode == Enum.KeyCode.ButtonL1 then lbAt = os.clock()
	elseif io.KeyCode == Enum.KeyCode.ButtonR3 and not me:GetAttribute("HuntWeapon") then useSlot(selected) end
end)
-- (a quick LB tap: the next slot; a hold is the trap menu's, HuntClient)
UIS.InputEnded:Connect(function(io: InputObject)
	if io.KeyCode ~= Enum.KeyCode.ButtonL1 or lbAt == 0 then return end
	local held = os.clock() - lbAt
	lbAt = 0
	if held < 0.35 and #slots > 0 then
		selected = if selected >= #slots then 1 else selected + 1
		me:SetAttribute("HuntPlace", nil) -- (on to the next slot: what you held goes away, unspent)
	end
end)
