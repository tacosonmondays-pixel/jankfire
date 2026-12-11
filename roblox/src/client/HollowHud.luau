--!strict
-- HOLLOWFRAME's pilot HUD (roblox/docs/HOLLOWFRAME.md section 4): the game's calm dark plates (client/Theme), one accent.
-- Placeholder look for milestone 1 (the UI direction is being redone: client/Theme is the current one).
--   centre        the crosshair; the lock box over a locked machine (weapons, step 4)
--   bottom middle ENERGY and HEAT, separate bars; the state over them (ENERGY OUT, OVERHEAT, STAGGERED)
--   bottom left   armour (AP) and the stagger meter
--   bottom right  the two weapons and the speed
--   top right     ASSEMBLY (G), LEAVE (Alt frees the cursor to click them)
local Players = game:GetService("Players")

local Theme = require(script.Parent:WaitForChild("Theme")) :: any
local T = Theme

local me = Players.LocalPlayer
local H = {}
H.gui = nil :: ScreenGui?
H.onLeave = nil :: (() -> ())?
H.onGarage = nil :: (() -> ())?
local W: { [string]: any } = {}

local function bar(parent: Instance, name: string, pos: UDim2, size: UDim2, color: Color3): (Frame, Frame)
	local back = T.new("Frame", { Name = name, Position = pos, Size = size, BackgroundColor3 = T.TRACK, BackgroundTransparency = 0.2, BorderSizePixel = 0 }, parent)
	T.corner(back, 3)
	local fill = T.new("Frame", { Name = "Fill", Size = UDim2.fromScale(1, 1), BackgroundColor3 = color, BorderSizePixel = 0 }, back)
	T.corner(fill, 3)
	return back, fill
end

function H.build()
	if H.gui then return end
	local gui = T.new("ScreenGui", { Name = "HollowHud", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 40, Enabled = false }, me:WaitForChild("PlayerGui"))
	H.gui = gui
	-- the crosshair (pixel-exact: straight in the gui)
	local cross = T.new("Frame", { Name = "Cross", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(44, 44), BackgroundTransparency = 1 }, gui)
	for _, r in { { 0, -1 }, { 0, 1 }, { -1, 0 }, { 1, 0 } } do
		local horiz = r[1] ~= 0
		T.new("Frame", {
			AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, r[1] * 13, 0.5, r[2] * 13),
			Size = if horiz then UDim2.fromOffset(10, 2) else UDim2.fromOffset(2, 10), BackgroundColor3 = T.TEXT, BorderSizePixel = 0,
		}, cross)
	end
	T.new("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(3, 3), BackgroundColor3 = T.ACCENT, BorderSizePixel = 0 }, cross)
	W.cross = cross
	-- the hit marker: four short diagonal ticks round the crosshair for a moment, and the damage under it
	local hm = T.new("Frame", { Name = "Hit", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(44, 44), BackgroundTransparency = 1, Visible = false }, gui)
	for _, r in { { -1, -1 }, { 1, -1 }, { -1, 1 }, { 1, 1 } } do
		T.new("Frame", {
			AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, r[1] * 11, 0.5, r[2] * 11), Rotation = r[1] * r[2] * 45,
			Size = UDim2.fromOffset(9, 2), BackgroundColor3 = T.TEXT, BorderSizePixel = 0,
		}, hm)
	end
	W.hit = hm
	local num = T.text(gui, "HitNum", "", 16, T.TEXT, T.FONT_BOLD)
	num.AnchorPoint = Vector2.new(0.5, 0)
	num.Position = UDim2.new(0.5, 0, 0.5, 26)
	num.Size = UDim2.fromOffset(120, 20)
	num.TextXAlignment = Enum.TextXAlignment.Center
	num.TextTransparency = 1
	W.hitNum = num
	local lock = T.new("Frame", { Name = "Lock", AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(60, 60), BackgroundTransparency = 1, Visible = false }, gui)
	T.edge(lock, T.ACCENT, 0, 2)
	W.lock = lock
	local lockFill = T.new("Frame", { Name = "Fill", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 1), Size = UDim2.fromScale(1, 0), BackgroundColor3 = T.ACCENT, BackgroundTransparency = 0.8, BorderSizePixel = 0 }, lock)
	W.lockFill = lockFill

	local S = T.scaled(gui)
	-- energy and heat
	local mid = T.plate(S, "Core", UDim2.new(0.5, -200, 1, -96), UDim2.fromOffset(400, 70))
	T.text(mid, "EnLabel", "ENERGY", 14, T.MUTED, T.FONT_BOLD).Position = UDim2.fromOffset(14, 8)
	W.enBack, W.enFill = bar(mid, "En", UDim2.fromOffset(14, 26), UDim2.new(1, -28, 0, 12), T.TEXT)
	T.text(mid, "HeatLabel", "HEAT", 14, T.MUTED, T.FONT_BOLD).Position = UDim2.fromOffset(14, 42)
	W.heatBack, W.heatFill = bar(mid, "Heat", UDim2.fromOffset(60, 47), UDim2.new(1, -74, 0, 6), T.SOFT)
	for _, k in { "EnLabel", "HeatLabel" } do (mid:FindFirstChild(k) :: TextLabel).Size = UDim2.fromOffset(60, 16) end
	local state = T.text(S, "State", "", 22, T.ACCENT, T.FONT_HEAVY, Enum.TextXAlignment.Center, true)
	state.AnchorPoint = Vector2.new(0.5, 1)
	state.Position = UDim2.new(0.5, 0, 1, -104)
	state.Size = UDim2.fromOffset(400, 26)
	W.state = state
	-- armour and stagger
	local left = T.plate(S, "Armour", UDim2.new(0, 24, 1, -96), UDim2.fromOffset(250, 70))
	T.text(left, "ApLabel", "AP", 14, T.MUTED, T.FONT_BOLD).Position = UDim2.fromOffset(14, 8)
	local ap = T.text(left, "Ap", "0", 30, T.TEXT, T.FONT_HEAVY, Enum.TextXAlignment.Right)
	ap.Position = UDim2.fromOffset(40, 2)
	ap.Size = UDim2.new(1, -54, 0, 32)
	W.ap = ap
	W.apBack, W.apFill = bar(left, "ApBar", UDim2.fromOffset(14, 40), UDim2.new(1, -28, 0, 8), T.TEXT)
	W.stBack, W.stFill = bar(left, "Stagger", UDim2.fromOffset(14, 54), UDim2.new(1, -28, 0, 4), T.SOFT)
	-- weapons and speed
	local right = T.plate(S, "Weapons", UDim2.new(1, -274, 1, -96), UDim2.fromOffset(250, 70))
	local wl = T.text(right, "WeaponL", "", 15, T.TEXT, T.FONT_BOLD)
	wl.Position = UDim2.fromOffset(14, 8); wl.Size = UDim2.new(1, -28, 0, 18)
	local wr = T.text(right, "WeaponR", "", 15, T.TEXT, T.FONT_BOLD)
	wr.Position = UDim2.fromOffset(14, 28); wr.Size = UDim2.new(1, -28, 0, 18)
	local spd = T.text(right, "Speed", "", 14, T.MUTED, T.FONT_BOLD)
	spd.Position = UDim2.fromOffset(14, 48); spd.Size = UDim2.new(1, -28, 0, 16)
	W.wl, W.wr, W.spd = wl, wr, spd
	W.weapons = right
	-- leave
	local leave = T.new("TextButton", {
		Name = "Leave", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -24, 0, 24), Size = UDim2.fromOffset(110, 36),
		BackgroundColor3 = T.BG, BackgroundTransparency = T.BG_A, BorderSizePixel = 0, AutoButtonColor = true,
		FontFace = T.FONT_BOLD, TextSize = 16, TextColor3 = T.TEXT, Text = "LEAVE",
	}, S)
	T.corner(leave)
	T.edge(leave)
	leave.Activated:Connect(function() if H.onLeave then H.onLeave() end end)
	local gar = T.new("TextButton", {
		Name = "Assembly", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -144, 0, 24), Size = UDim2.fromOffset(130, 36),
		BackgroundColor3 = T.BG, BackgroundTransparency = T.BG_A, BorderSizePixel = 0, AutoButtonColor = true,
		FontFace = T.FONT_BOLD, TextSize = 16, TextColor3 = T.TEXT, Text = "ASSEMBLY  G",
	}, S)
	T.corner(gar)
	T.edge(gar)
	gar.Activated:Connect(function() if H.onGarage then H.onGarage() end end)
	local hint = T.text(S, "Hint", "ALT  cursor", 13, T.MUTED, T.FONT, Enum.TextXAlignment.Right, true)
	hint.AnchorPoint = Vector2.new(1, 0)
	hint.Position = UDim2.new(1, -24, 0, 64)
	hint.Size = UDim2.fromOffset(160, 16)
end

function H.show(on: boolean)
	H.build()
	if H.gui then H.gui.Enabled = on end
end

-- a confirmed hit (the server's word): the marker, and the damage added up while hits keep coming
local hitT, hitSum = 0, 0
-- on a touch screen the machine's buttons take the bottom-right corner (client/HollowTouch): the weapon lines go up
-- under ASSEMBLY / LEAVE
function H.touchLayout(on: boolean)
	if not W.weapons then H.build() end
	W.weapons.Position = if on then UDim2.new(1, -274, 0, 92) else UDim2.new(1, -274, 1, -96)
end

function H.hit(dmg: number)
	H.build()
	local now = os.clock()
	hitSum = if now - hitT < 0.8 then hitSum + dmg else dmg
	hitT = now
end

-- one frame. d: HollowDrive; w: the weapons' read-out { l = "MISSILE POD  48", r = "ASSAULT RIFLE  30 / 240",
-- lock = Vector2 screen point or nil, lockK = 0-1 }
function H.update(d: any, w: any?)
	if not (H.gui and H.gui.Enabled and d.s and d.stats and d.model) then return end
	local s, st, m = d.s, d.stats, d.model
	W.enFill.Size = UDim2.fromScale(math.clamp(s.en / math.max(st.enCap, 1), 0, 1), 1)
	W.enFill.BackgroundColor3 = if s.enOut then T.DANGER else T.TEXT
	W.heatFill.Size = UDim2.fromScale(math.clamp(s.heat / math.max(st.heatCap, 1), 0, 1), 1)
	W.heatFill.BackgroundColor3 = if s.overheat then T.DANGER elseif s.heat > st.heatCap * 0.7 then T.ACCENT else T.SOFT
	local apNow = (m:GetAttribute("AP") :: number?) or 0
	local apMax = math.max((m:GetAttribute("APMax") :: number?) or 1, 1)
	W.ap.Text = tostring(math.floor(apNow))
	W.apFill.Size = UDim2.fromScale(math.clamp(apNow / apMax, 0, 1), 1)
	W.apFill.BackgroundColor3 = if apNow / apMax < 0.3 then T.DANGER else T.TEXT
	W.stFill.Size = UDim2.fromScale(math.clamp((m:GetAttribute("Stag") :: number?) or 0, 0, 1), 1)
	local word = ""
	if m:GetAttribute("Dead") == true then word = "DESTROYED"
	elseif m:GetAttribute("Staggered") == true then word = "STAGGERED"
	elseif s.overheat then word = "OVERHEAT"
	elseif s.enOut then word = "ENERGY OUT" end
	W.state.Text = word
	W.state.TextColor3 = if word == "DESTROYED" or word == "OVERHEAT" then T.DANGER else T.ACCENT
	-- (studs a second to km/h at 0.4 m a stud)
	W.spd.Text = ("%d KM/H"):format(math.floor(d.speed * 0.4 * 3.6 + 0.5))
	local since = os.clock() - hitT
	W.hit.Visible = since < 0.12
	W.hitNum.Text = if hitSum > 0 then tostring(math.floor(hitSum + 0.5)) else ""
	W.hitNum.TextTransparency = math.clamp((since - 0.5) / 0.4, 0, 1)
	if w then
		W.wl.Text = w.l or ""
		W.wr.Text = w.r or ""
		if w.lock then
			W.lock.Visible = true
			W.lock.Position = UDim2.fromOffset(w.lock.X, w.lock.Y)
			W.lockFill.Size = UDim2.fromScale(1, math.clamp(w.lockK or 0, 0, 1))
		else
			W.lock.Visible = false
		end
	end
end

return H
