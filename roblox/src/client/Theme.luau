--!strict
-- the one look every screen is built from (the HUD, the end screen, the loadout, the settings): calm dark plates, white
-- and grey text, one amber accent, red only for danger. Builder Sans for text, Builder Extended (its wide cut) for
-- titles and announcer lines. nothing tilts, nothing has an offset shadow, nothing bounces.
-- colour that carries information (team scores, a weapon's chip, wraps, rarities) is the caller's own
local TweenService = game:GetService("TweenService")

local T = {}
T.BG = Color3.fromRGB(16, 18, 22) -- a plate
T.BG_A = 0.26 -- how see-through a plate is over the world (0.3 greyed out over a bright floor, 0.18 sat on the view like a brick)
T.CARD = Color3.fromRGB(28, 31, 38) -- a card sitting on a plate
T.CARD_HI = Color3.fromRGB(42, 46, 56) -- a card under the mouse
T.TRACK = Color3.fromRGB(58, 62, 72) -- an empty bar
T.EDGE = Color3.fromRGB(255, 255, 255) -- hairline edges
T.EDGE_A = 0.86
T.TEXT = Color3.fromRGB(240, 242, 245)
T.MUTED = Color3.fromRGB(156, 162, 172) -- labels
T.SOFT = Color3.fromRGB(200, 204, 211) -- second-rank words that still have to be read at a glance (a weapon in the feed)
T.DIM = Color3.fromRGB(104, 110, 120)
T.ACCENT = Color3.fromRGB(255, 196, 61) -- the one accent: what you should look at
T.DANGER = Color3.fromRGB(235, 77, 75) -- low health, a headshot, a refusal
T.INK = Color3.fromRGB(14, 15, 18) -- text on an accent button
T.RADIUS = 6

local function face(family: string, weight: Enum.FontWeight): Font
	return Font.new("rbxasset://fonts/families/" .. family .. ".json", weight)
end
T.FONT = face("BuilderSans", Enum.FontWeight.Medium)
T.FONT_BOLD = face("BuilderSans", Enum.FontWeight.Bold)
T.FONT_HEAVY = face("BuilderSans", Enum.FontWeight.ExtraBold)
T.FONT_TITLE = face("BuilderExtended", Enum.FontWeight.Bold)
T.FONT_SHOUT = face("BuilderExtended", Enum.FontWeight.ExtraBold) -- the announcer line

function T.new(class: string, props: { [string]: any }, parent: Instance?): any
	local o = Instance.new(class)
	for k, v in props do (o :: any)[k] = v end
	if parent then o.Parent = parent end
	return o
end
function T.corner(o: Instance, r: number?): UICorner
	return T.new("UICorner", { CornerRadius = UDim.new(0, r or T.RADIUS) }, o)
end
-- a hairline round a frame (never round its text)
function T.edge(o: Instance, color: Color3?, alpha: number?, thick: number?): UIStroke
	return T.new("UIStroke", {
		Color = color or T.EDGE, Transparency = alpha or T.EDGE_A, Thickness = thick or 1,
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
	}, o)
end
-- a plate: the dark, slightly see-through panel everything sits on
function T.plate(parent: Instance, name: string, pos: UDim2, size: UDim2): Frame
	local f = T.new("Frame", { Name = name, BackgroundColor3 = T.BG, BackgroundTransparency = T.BG_A, BorderSizePixel = 0, Position = pos, Size = size }, parent)
	T.corner(f)
	T.edge(f)
	return f
end
-- a line of text. over the bare world (no plate under it) pass shadow = true for a soft dark outline
function T.text(parent: Instance, name: string, text: string, size: number, color: Color3?, font: Font?, align: Enum.TextXAlignment?, shadow: boolean?): TextLabel
	return T.new("TextLabel", {
		Name = name, BackgroundTransparency = 1, FontFace = font or T.FONT, TextSize = size, Text = text,
		TextColor3 = color or T.TEXT, TextXAlignment = align or Enum.TextXAlignment.Left,
		TextStrokeColor3 = Color3.new(0, 0, 0), TextStrokeTransparency = if shadow then 0.55 else 1,
	}, parent)
end
function T.tween(o: Instance, t: number, props: { [string]: any }, style: Enum.EasingStyle?, dir: Enum.EasingDirection?): Tween
	local x = TweenService:Create(o, TweenInfo.new(t, style or Enum.EasingStyle.Quad, dir or Enum.EasingDirection.Out), props)
	x:Play()
	return x
end
-- a key cap: the small rounded box a key's letter sits in
function T.key(parent: Instance, letter: string, pos: UDim2): Frame
	local f = T.new("Frame", { Name = "Key", BackgroundColor3 = T.CARD_HI, BorderSizePixel = 0, Position = pos, Size = UDim2.fromOffset(22, 22) }, parent)
	T.corner(f, 4)
	T.edge(f, nil, 0.8)
	local l = T.text(f, "Letter", letter, 13, T.TEXT, T.FONT_BOLD, Enum.TextXAlignment.Center)
	l.Size = UDim2.fromScale(1, 1)
	-- a phone has no keys: no cap there, and a button that kept room for one centres its words instead
	local uis = game:GetService("UserInputService")
	if (uis.TouchEnabled and not uis.KeyboardEnabled) or game:GetService("StarterPlayer"):GetAttribute("TouchForce") == true then
		f.Visible = false
		local pad = parent:FindFirstChildOfClass("UIPadding")
		if parent:IsA("TextButton") and pad and pad.PaddingLeft.Offset >= 40 then
			pad.PaddingLeft = UDim.new(0, 0)
			parent.TextXAlignment = Enum.TextXAlignment.Center
		end
	end
	-- a controller: while one is in your hands the cap shows the pad's button for the same action, in the same cap (Pad)
	local pm = script.Parent:FindFirstChild("Pad")
	if pm then
		local ok, Pad = pcall(require, pm)
		if ok and type(Pad) == "table" and (Pad :: any).chip then pcall((Pad :: any).chip, f, letter) end
	end
	return f
end
function T.hex(c: Color3): string return "#" .. c:ToHex() end

-- how much the HUD grows with the screen: plates are laid out for a 720-pixel-tall screen and scale up from there
-- (1.5x at 1080p, 2x at 1440p and above), so they are as easy to read on a big monitor as on a small window
-- Settings > HUD: HUD SIZE scales every scaled holder below on top of the screen's own scale (SettingsApply sets it
-- and fires rescaled)
T.hudScale = 1
T.rescaled = Instance.new("BindableEvent")
-- (a phone: TouchControls draws the fight HUD's guis smaller there, T.guiK[<ScreenGui name>] = 0.7 or so. nil = 1)
T.guiK = {} :: { [string]: number }
function T.scaleNow(): number
	local cam = workspace.CurrentCamera
	return math.clamp((if cam then cam.ViewportSize.Y else 720) / 720, 1, 2)
end
-- ---------------------------------------------------------------- the safe area (11 Dec 2026, ui-mocks)
-- the owner, from a 19.5:9 phone with a notch and a home bar: "The ui isn't built for wide screens yet!". the device's
-- unsafe strips (a notch or a punch-hole camera on a short side, the rounded corners, the home bar) as insets in points
-- from the screen's edges: left, top, right, bottom. Roblox's own DeviceSafeInsets, read off two empty probe guis (one
-- over the whole screen, one inside the safe area); 0s on a PC, a console and most tablets. a Studio test pretends with
-- the player attribute FakeInsets "l,t,r,b" (TouchTest "fake:932x430@59,0,59,21": a phone-sized box with its strips)
local Players = game:GetService("Players")
local probeAll: ScreenGui? = nil
local probeSafe: ScreenGui? = nil
T.insetsChanged = Instance.new("BindableEvent") -- (the safe area moved: a turned phone, a test's fake strips)
local function probes(): boolean
	if probeAll and probeAll.Parent and probeSafe and probeSafe.Parent then return true end
	local me = Players.LocalPlayer
	local pg = me and me:FindFirstChildOfClass("PlayerGui")
	if not pg then return false end
	local function probe(name: string, ins: Enum.ScreenInsets): ScreenGui
		local g = pg:FindFirstChild(name)
		if not (g and g:IsA("ScreenGui")) then
			g = T.new("ScreenGui", { Name = name, ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = -100 }, pg)
		end
		local sg = g :: ScreenGui
		sg.ScreenInsets = ins
		sg:GetPropertyChangedSignal("AbsoluteSize"):Connect(function() T.insetsChanged:Fire() end)
		sg:GetPropertyChangedSignal("AbsolutePosition"):Connect(function() T.insetsChanged:Fire() end)
		return sg
	end
	probeAll = probe("JankSafeAll", Enum.ScreenInsets.None)
	probeSafe = probe("JankSafe", Enum.ScreenInsets.DeviceSafeInsets)
	local me2 = Players.LocalPlayer
	me2:GetAttributeChangedSignal("FakeInsets"):Connect(function() T.insetsChanged:Fire() end)
	return true
end
function T.insets(): (number, number, number, number)
	local me = Players.LocalPlayer
	local f = me and me:GetAttribute("FakeInsets")
	if type(f) == "string" then
		local p = string.split(f, ",")
		return tonumber(p[1]) or 0, tonumber(p[2]) or 0, tonumber(p[3]) or 0, tonumber(p[4]) or 0
	end
	if me and typeof(me:GetAttribute("FakeScreen")) == "Vector2" then return 0, 0, 0, 0 end -- (a test's box: its own strips only)
	if not probes() then return 0, 0, 0, 0 end
	local A, S = probeAll :: ScreenGui, probeSafe :: ScreenGui
	local ap, as, sp, ss = A.AbsolutePosition, A.AbsoluteSize, S.AbsolutePosition, S.AbsoluteSize
	if ss.X < 10 or as.X < 10 then return 0, 0, 0, 0 end
	return math.max(0, sp.X - ap.X), math.max(0, sp.Y - ap.Y), math.max(0, (ap.X + as.X) - (sp.X + ss.X)), math.max(0, (ap.Y + as.Y) - (sp.Y + ss.Y))
end
-- the screen a menu can lay itself out in, in points: the camera's view (or a test's box) less the unsafe strips. use it
-- where a layout read workspace.CurrentCamera.ViewportSize
function T.view(): Vector2
	local me = Players.LocalPlayer
	local f = me and me:GetAttribute("FakeScreen")
	local cam = workspace.CurrentCamera
	local v = if typeof(f) == "Vector2" then f else (if cam then cam.ViewportSize else Vector2.new(1280, 720))
	local l, t, r, b = T.insets()
	return Vector2.new(math.max(1, v.X - l - r), math.max(1, v.Y - t - b))
end
-- how far a gui's own rect has to come in from each side to be clear of the strips (none past what it already is in)
function T.guiInsets(gui: Instance): (number, number, number, number)
	local l, t, r, b = T.insets()
	if l + t + r + b <= 0 or not gui:IsA("ScreenGui") or not probes() then return 0, 0, 0, 0 end
	local me = Players.LocalPlayer
	if me and typeof(me:GetAttribute("FakeScreen")) == "Vector2" then return l, t, r, b end
	local A = probeAll :: ScreenGui
	local gp, gs, ap, as = gui.AbsolutePosition, gui.AbsoluteSize, A.AbsolutePosition, A.AbsoluteSize
	if gs.X < 10 then -- (not on the screen yet: go by what it will cover)
		local ins = (gui :: ScreenGui).ScreenInsets
		if ins == Enum.ScreenInsets.None then return l, t, r, b end
		return 0, 0, 0, 0
	end
	return math.max(0, l - (gp.X - ap.X)), math.max(0, t - (gp.Y - ap.Y)),
		math.max(0, r - ((ap.X + as.X) - (gp.X + gs.X))), math.max(0, b - ((ap.Y + as.Y) - (gp.Y + gs.Y)))
end

-- a full-screen holder for plates: its children are placed in those 720-tall "design pixels" and grow with the screen.
-- it is exactly the screen's size, so a child anchored to an edge or the centre lands where it should. the crosshair
-- and anything that must stay pixel-exact goes straight in the ScreenGui, not in here. (11 Dec 2026: on a phone with a
-- notch or a home bar it is the safe area's size and place, so an edge is the safe area's edge; the gui itself no
-- longer clips at the strips, so its full-screen shades, rims and scrims reach the real edges)
function T.scaled(gui: Instance): Frame
	local f = T.new("Frame", { Name = "Scaled", BackgroundTransparency = 1, BorderSizePixel = 0, Size = UDim2.fromScale(1, 1) }, gui)
	local sc = T.new("UIScale", {}, f)
	if gui:IsA("ScreenGui") then pcall(function() (gui :: ScreenGui).ClipToDeviceSafeArea = false end) end
	local function fit()
		local s = T.scaleNow() * T.hudScale * (T.guiK[gui.Name] or 1)
		sc.Scale = s
		local me = Players.LocalPlayer
		if me and typeof(me:GetAttribute("FakeScreen")) == "Vector2" and f:GetAttribute("Boxed") then return end -- (a test's box owns it: TouchControls)
		local l, t, r, b = T.guiInsets(gui)
		f.Position = UDim2.fromOffset(l, t)
		f.Size = UDim2.new(1 / s, -(l + r) / s, 1 / s, -(t + b) / s)
	end
	fit()
	local cam = workspace.CurrentCamera
	if cam then cam:GetPropertyChangedSignal("ViewportSize"):Connect(fit) end
	T.rescaled.Event:Connect(fit)
	T.insetsChanged.Event:Connect(function() task.defer(fit) end)
	if gui:IsA("ScreenGui") then gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(function() task.defer(fit) end) end -- (put on the screen later)
	return f
end

return T
