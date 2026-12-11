--!strict
-- HOLLOWFRAME on a phone or tablet (roblox/docs/HOLLOWFRAME.md section 7): the game's own touch controls are put away
-- with its other screens while you drive, so this draws the machine's own.
--   left of the screen   a stick that appears where your thumb lands: walk
--   anywhere else        drag to aim
--   right-hand buttons   FIRE R (big) and FIRE L, BOOST (tap = quick boost, hold = boost, as Shift), LIFT (hold),
--                        LOCK (lock assist on / off), RELOAD
-- Shown when the device has touch (or the TouchForce attribute on the player or StarterPlayer, for a desktop test).
--   HollowTouch.start(drive, arms) / stop()
local Players = game:GetService("Players")
local StarterPlayer = game:GetService("StarterPlayer")
local UIS = game:GetService("UserInputService")

local me = Players.LocalPlayer
local Theme = require(script.Parent:WaitForChild("Theme")) :: any
local T = Theme

local H = {}
local gui: ScreenGui? = nil
local D: any = nil
local A: any = nil
local conns: { RBXScriptConnection } = {}
local stickBase: Frame? = nil
local stickKnob: Frame? = nil
local moveTouch: InputObject? = nil
local moveFrom = Vector2.zero
local lookTouch: InputObject? = nil
local lookLast = Vector2.zero
local STICK_R = 60 -- px a full push

function H.wanted(): boolean
	return UIS.TouchEnabled or me:GetAttribute("TouchForce") == true or StarterPlayer:GetAttribute("TouchForce") == true
end

local function round(parent: Instance, name: string, text: string, size: number, pos: UDim2, big: boolean?): TextButton
	local b = T.new("TextButton", {
		Name = name, AnchorPoint = Vector2.new(0.5, 0.5), Position = pos, Size = UDim2.fromOffset(size, size),
		BackgroundColor3 = T.BG, BackgroundTransparency = 0.35, AutoButtonColor = false, BorderSizePixel = 0,
		Text = text, FontFace = T.FONT_BOLD, TextSize = if big then 17 else 13, TextColor3 = T.TEXT,
	}, parent)
	T.corner(b, size)
	T.edge(b, T.TEXT, 0.7, 1.5)
	return b
end

-- a button held: down on press, up on release or when the finger slides off and lets go
local function hold(b: TextButton, on: (boolean) -> ())
	b.InputBegan:Connect(function(io)
		if io.UserInputType == Enum.UserInputType.Touch or io.UserInputType == Enum.UserInputType.MouseButton1 then
			b.BackgroundTransparency = 0.1
			on(true)
		end
	end)
	b.InputEnded:Connect(function(io)
		if io.UserInputType == Enum.UserInputType.Touch or io.UserInputType == Enum.UserInputType.MouseButton1 then
			b.BackgroundTransparency = 0.35
			on(false)
		end
	end)
end

local function build()
	if gui then return end
	local g = T.new("ScreenGui", { Name = "HollowTouch", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 41, Enabled = false,
		ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets }, me:WaitForChild("PlayerGui"))
	gui = g
	-- the buttons sit in one corner block that shrinks on short screens (a phone held sideways is ~390 tall), so the
	-- cluster always fits under the weapon lines (HollowHud.touchLayout moves those up)
	local pad = T.new("Frame", { Name = "Pad", AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -8, 1, -8),
		Size = UDim2.fromOffset(300, 330), BackgroundTransparency = 1 }, g)
	local sc = T.new("UIScale", {}, pad)
	local function fit()
		sc.Scale = math.clamp((workspace.CurrentCamera.ViewportSize.Y - 150) / 380, 0.6, 1)
	end
	fit()
	workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(fit)
	local fireR = round(pad, "FireR", "FIRE R", 112, UDim2.new(1, -66, 1, -176), true)
	hold(fireR, function(on) if A then A.hold("R", on) end end)
	local fireL = round(pad, "FireL", "FIRE L", 84, UDim2.new(1, -190, 1, -220))
	hold(fireL, function(on) if A then A.hold("L", on) end end)
	local boost = round(pad, "Boost", "BOOST", 84, UDim2.new(1, -56, 1, -48))
	hold(boost, function(on) if D then D.press("boost", on) end end)
	local lift = round(pad, "Lift", "LIFT", 84, UDim2.new(1, -164, 1, -64))
	hold(lift, function(on) if D then D.press("up", on) end end)
	local lock = round(pad, "Lock", "LOCK", 60, UDim2.new(1, -232, 1, -298))
	hold(lock, function(on) if on and A then A.toggleLock() end end)
	local rl = round(pad, "Reload", "RELOAD", 60, UDim2.new(1, -144, 1, -290))
	hold(rl, function(on) if on and A then A.doReload() end end)
	-- the stick (drawn where the thumb lands)
	local base = T.new("Frame", { Name = "Stick", AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(STICK_R * 2, STICK_R * 2),
		BackgroundColor3 = T.BG, BackgroundTransparency = 0.55, BorderSizePixel = 0, Visible = false }, g)
	T.corner(base, STICK_R)
	T.edge(base, T.TEXT, 0.75, 1.5)
	local knob = T.new("Frame", { Name = "Knob", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(46, 46),
		BackgroundColor3 = T.TEXT, BackgroundTransparency = 0.35, BorderSizePixel = 0 }, base)
	T.corner(knob, 23)
	stickBase, stickKnob = base, knob
end

local function onBegan(io: InputObject, processed: boolean)
	if io.UserInputType ~= Enum.UserInputType.Touch or processed or not D or D.hold then return end
	local p = Vector2.new(io.Position.X, io.Position.Y)
	local view = workspace.CurrentCamera.ViewportSize
	if not moveTouch and p.X < view.X * 0.4 and p.Y > view.Y * 0.3 then
		moveTouch = io
		moveFrom = p
		if stickBase then
			stickBase.Position = UDim2.fromOffset(p.X, p.Y)
			stickBase.Visible = true
			(stickKnob :: Frame).Position = UDim2.fromScale(0.5, 0.5)
		end
	elseif not lookTouch then
		lookTouch = io
		lookLast = p
	end
end
local function onChanged(io: InputObject)
	if io.UserInputType ~= Enum.UserInputType.Touch or not D then return end
	local p = Vector2.new(io.Position.X, io.Position.Y)
	if io == moveTouch then
		local d = p - moveFrom
		if d.Magnitude > STICK_R then d = d.Unit * STICK_R end
		D.touchMove = Vector3.new(d.X / STICK_R, 0, d.Y / STICK_R)
		if stickKnob then stickKnob.Position = UDim2.new(0.5, d.X, 0.5, d.Y) end
	elseif io == lookTouch then
		local d = p - lookLast
		lookLast = p
		D.look(d.X, d.Y)
	end
end
local function onEnded(io: InputObject)
	if io == moveTouch then
		moveTouch = nil
		if D then D.touchMove = Vector3.zero end
		if stickBase then stickBase.Visible = false end
	elseif io == lookTouch then
		lookTouch = nil
	end
end

function H.start(drive: any, arms: any)
	if not H.wanted() then return end
	D, A = drive, arms
	for _, c in conns do c:Disconnect() end -- (a second start, a new machine after a wreck: one set of listeners)
	table.clear(conns)
	build()
	;(gui :: ScreenGui).Enabled = true
	table.insert(conns, UIS.TouchStarted:Connect(onBegan))
	table.insert(conns, UIS.TouchMoved:Connect(onChanged))
	table.insert(conns, UIS.TouchEnded:Connect(onEnded))
end

function H.stop()
	for _, c in conns do c:Disconnect() end
	table.clear(conns)
	moveTouch, lookTouch = nil, nil
	if D then D.touchMove = Vector3.zero end
	if A then A.hold("L", false); A.hold("R", false) end
	if gui then (gui :: ScreenGui).Enabled = false end
	if stickBase then stickBase.Visible = false end
end

return H
