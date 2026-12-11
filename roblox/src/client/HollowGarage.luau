--!strict
-- HOLLOWFRAME's assembly screen (roblox/docs/HOLLOWFRAME.md section 6): pick a part for each slot, see the machine
-- turn in a preview and every number change before you take it, paint the five channels. APPLY sends the part ids
-- and colours to the server, which checks them (shared/HollowStats + the clearance pose), keeps them (server/HollowSave)
-- and rebuilds your machine at its mark. Opened from the HUD's ASSEMBLY button, G, or the pad's Y.
-- The look is the game's dark plates (client/Theme) until the UI direction being redone now settles; the layout is
-- plain on purpose: slots left, parts beside them, the machine centre, the numbers right, paint along the bottom.
--   HollowGarage.open(build, paint) / close() / isOpen()
--   HollowGarage.onApply(build, paint)   set by HollowClient: sends them
--   HollowGarage.onClose()               set by HollowClient: the machine drives again (every way out: CLOSE, G / Y,
--                                        APPLY, the pad's B)
-- A pad steps the buttons through PadNav (it's a MenuCursor menu while open: the mouse is free, B closes it).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local me = Players.LocalPlayer
local Shared = ReplicatedStorage:WaitForChild("Jankfire")
local HC = require(Shared:WaitForChild("HollowConfig")) :: any
local Parts = require(Shared:WaitForChild("HollowParts")) :: any
local Stats = require(Shared:WaitForChild("HollowStats")) :: any
local Rig = require(Shared:WaitForChild("HollowRig")) :: any
local Theme = require(script.Parent:WaitForChild("Theme")) :: any
local T = Theme

local G = {}
G.onApply = nil :: ((build: { [string]: string }, paint: { [string]: Color3 }) -> ())?
G.onClose = nil :: (() -> ())?
G.onLeave = nil :: (() -> ())?
local MENU = "hollowgarage"
local MenuCursor: any = nil
local Pad: any = nil
pcall(function() MenuCursor = require(script.Parent:WaitForChild("MenuCursor", 5) :: any) end)
pcall(function() Pad = require(script.Parent:WaitForChild("Pad", 5) :: any) end)

local gui: ScreenGui? = nil
local W: { [string]: any } = {}
local cur: { [string]: string } = table.clone(HC.DEFAULT_BUILD) -- (what you have)
local pick: { [string]: string } = table.clone(HC.DEFAULT_BUILD) -- (what you're trying)
local paint: { [string]: Color3 } = table.clone(HC.DEFAULT_PAINT)
local slot = "HEAD"
local channel = "primary"
local spin = 0
local preview: Model? = nil
local spinConn: RBXScriptConnection? = nil

local SLOT_LABEL = {
	HEAD = "HEAD", CORE = "CORE", WAIST = "WAIST", ARM_L = "LEFT ARM", ARM_R = "RIGHT ARM", LEGS = "LEGS",
	BOOSTER = "BOOSTER", GEN = "GENERATOR", WEAPON_L = "LEFT HAND", WEAPON_R = "RIGHT HAND",
}
local CHANNEL_LABEL = { primary = "PRIMARY", secondary = "SECONDARY", frame = "FRAME", accent = "ACCENT", emissive = "LIGHTS" }

local function button(parent: Instance, name: string, text: string, pos: UDim2, size: UDim2, onClick: () -> ()): TextButton
	local b = T.new("TextButton", {
		Name = name, Position = pos, Size = size, BackgroundColor3 = T.CARD, BackgroundTransparency = 0.05, AutoButtonColor = false,
		Text = text, FontFace = T.FONT_BOLD, TextSize = 15, TextColor3 = T.TEXT, BorderSizePixel = 0,
	}, parent)
	T.corner(b, 4)
	b.MouseEnter:Connect(function() if b:GetAttribute("On") ~= true then b.BackgroundColor3 = T.CARD_HI end end)
	b.MouseLeave:Connect(function() if b:GetAttribute("On") ~= true then b.BackgroundColor3 = T.CARD end end)
	b.Activated:Connect(onClick)
	return b
end
local function setOn(b: GuiObject, on: boolean)
	b:SetAttribute("On", on)
	b.BackgroundColor3 = if on then T.CARD_HI else T.CARD
	local s = b:FindFirstChildOfClass("UIStroke")
	if on and not s then T.edge(b, T.ACCENT, 0, 1.5) elseif not on and s then s:Destroy() end
end

-- ------------------------------------------------------------------ the preview
local function rebuildPreview()
	local vp = W.view :: ViewportFrame
	if preview then preview:Destroy() end
	local m = Rig.assemble(pick, { parts = Parts, paint = paint, anchored = true, animator = false, name = "Preview" })
	m:PivotTo(CFrame.new(0, (m:GetAttribute("StandH") :: number?) or 13, 0))
	m.Parent = W.world
	preview = m
	local _ = vp
end
local function frameCamera()
	local cam = W.cam :: Camera
	local h = if preview then ((preview:GetAttribute("Height") :: number?) or 24) else 24
	local at = Vector3.new(0, h * 0.48, 0)
	local d = h * 2.35 -- (the whole machine in frame at FOV 40, a little room round it)
	cam.CFrame = CFrame.lookAt(at + Vector3.new(math.sin(spin) * d, h * 0.18, math.cos(spin) * d), at)
end

-- ------------------------------------------------------------------ the numbers
local function refreshStats()
	local a = Stats.calc(cur, Parts)
	local b = Stats.calc(pick, Parts)
	for i, row in Stats.ROWS do
		local key, fmt, better = row[1], row[3], row[4]
		local r = W.rows[i]
		local va, vb = a[key] or 0, b[key] or 0
		r.val.Text = string.format(fmt, vb)
		local d = vb - va
		if math.abs(d) < 1e-3 then
			r.delta.Text = ""
		else
			r.delta.Text = (if d > 0 then "+" else "") .. string.format(fmt, d)
			r.delta.TextColor3 = if d * better > 0 then Color3.fromRGB(140, 214, 140) else T.DANGER
		end
	end
	local v = Stats.validate(pick, Parts)
	W.verdict.Text = if v.ok then "" else v.problems[1]
	W.apply.Visible = v.ok
end

-- ------------------------------------------------------------------ the lists
local function refreshParts()
	local list = W.parts :: ScrollingFrame
	for _, c in list:GetChildren() do if c:IsA("GuiButton") then c:Destroy() end end
	for i, d in Parts.ofKind(HC.SLOT_KIND[slot]) do
		local b = button(list, d.id, "", UDim2.fromOffset(0, (i - 1) * 58), UDim2.new(1, -8, 0, 52), function()
			pick[slot] = d.id
			refreshParts()
			rebuildPreview()
			refreshStats()
		end)
		T.text(b, "Name", d.name, 15, T.TEXT, T.FONT_BOLD).Position = UDim2.fromOffset(12, 7)
		local fam = T.text(b, "Family", Parts.FAMILY_NAME[d.family] or "", 12, T.MUTED, T.FONT)
		fam.Position = UDim2.fromOffset(12, 28)
		setOn(b, pick[slot] == d.id)
	end
	list.CanvasSize = UDim2.fromOffset(0, #Parts.ofKind(HC.SLOT_KIND[slot]) * 58)
	W.desc.Text = (Parts.byId[pick[slot]] or {}).desc or ""
	for s, b in W.slotButtons do setOn(b, s == slot) end
end

local function refreshPaint()
	for ch, b in W.chButtons do
		setOn(b, ch == channel)
		local chip = b:FindFirstChild("Chip") :: Frame?
		if chip then chip.BackgroundColor3 = paint[ch] end
	end
end

-- ------------------------------------------------------------------ the screen
local function build()
	if gui then return end
	local g = T.new("ScreenGui", { Name = "HollowGarage", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 45, Enabled = false }, me:WaitForChild("PlayerGui"))
	gui = g
	T.new("Frame", { Name = "Dim", Size = UDim2.fromScale(1, 1), BackgroundColor3 = T.BG, BackgroundTransparency = 0.15, BorderSizePixel = 0 }, g)
	local root = T.scaled(g)
	T.text(root, "Title", "ASSEMBLY", 26, T.TEXT, T.FONT_TITLE).Position = UDim2.fromOffset(40, 28)

	-- slots
	local slots = T.plate(root, "Slots", UDim2.fromOffset(40, 76), UDim2.fromOffset(190, 520))
	W.slotButtons = {}
	for i, s in HC.SLOTS do
		W.slotButtons[s] = button(slots, s, SLOT_LABEL[s], UDim2.fromOffset(10, 10 + (i - 1) * 50), UDim2.new(1, -20, 0, 44), function()
			slot = s
			refreshParts()
		end)
	end
	-- parts
	local partsPlate = T.plate(root, "Parts", UDim2.fromOffset(240, 76), UDim2.fromOffset(230, 520))
	local list = T.new("ScrollingFrame", { Name = "List", Position = UDim2.fromOffset(10, 10), Size = UDim2.new(1, -12, 1, -110), BackgroundTransparency = 1, BorderSizePixel = 0, ScrollBarThickness = 4 }, partsPlate)
	W.parts = list
	local desc = T.text(partsPlate, "Desc", "", 13, T.SOFT, T.FONT)
	desc.Position = UDim2.new(0, 12, 1, -88)
	desc.Size = UDim2.new(1, -24, 0, 84)
	desc.TextWrapped = true
	desc.TextYAlignment = Enum.TextYAlignment.Top
	W.desc = desc
	-- the machine
	local vp = T.new("ViewportFrame", { Name = "View", Position = UDim2.fromOffset(480, 76), Size = UDim2.fromOffset(440, 520), BackgroundColor3 = T.CARD, BackgroundTransparency = 0.3, Ambient = Color3.fromRGB(120, 122, 130), LightColor = Color3.fromRGB(255, 252, 246), LightDirection = Vector3.new(-0.6, -1, -0.4) }, root)
	T.corner(vp, T.RADIUS)
	local world = Instance.new("WorldModel")
	world.Parent = vp
	local cam = Instance.new("Camera")
	cam.FieldOfView = 40
	cam.Parent = vp
	vp.CurrentCamera = cam
	W.view, W.world, W.cam = vp, world, cam
	-- the numbers
	local statPlate = T.plate(root, "Stats", UDim2.fromOffset(930, 76), UDim2.fromOffset(310, 470))
	W.rows = {}
	for i, row in Stats.ROWS do
		local y = 8 + (i - 1) * 24.5
		local lab = T.text(statPlate, "L" .. i, row[2], 13, T.MUTED, T.FONT)
		lab.Position = UDim2.fromOffset(14, y)
		lab.Size = UDim2.fromOffset(150, 22)
		local val = T.text(statPlate, "V" .. i, "", 15, T.TEXT, T.FONT_BOLD, Enum.TextXAlignment.Right)
		val.Position = UDim2.fromOffset(150, y)
		val.Size = UDim2.fromOffset(80, 22)
		local delta = T.text(statPlate, "D" .. i, "", 13, T.TEXT, T.FONT_BOLD, Enum.TextXAlignment.Right)
		delta.Position = UDim2.fromOffset(222, y)
		delta.Size = UDim2.fromOffset(74, 22)
		W.rows[i] = { val = val, delta = delta }
	end
	local verdict = T.text(root, "Verdict", "", 14, T.DANGER, T.FONT_BOLD)
	verdict.Position = UDim2.fromOffset(930, 552)
	verdict.Size = UDim2.fromOffset(310, 44)
	verdict.TextWrapped = true
	W.verdict = verdict
	-- paint
	local paintPlate = T.plate(root, "Paint", UDim2.fromOffset(40, 606), UDim2.fromOffset(880, 92))
	W.chButtons = {}
	for i, ch in HC.CHANNELS do
		local b = button(paintPlate, ch, "", UDim2.fromOffset(10 + (i - 1) * 118, 10), UDim2.fromOffset(110, 34), function()
			channel = ch
			refreshPaint()
		end)
		local chip = T.new("Frame", { Name = "Chip", Position = UDim2.fromOffset(8, 9), Size = UDim2.fromOffset(16, 16), BorderSizePixel = 0 }, b)
		T.corner(chip, 3)
		local l = T.text(b, "Label", CHANNEL_LABEL[ch], 12, T.TEXT, T.FONT_BOLD)
		l.Position = UDim2.fromOffset(30, 9)
		W.chButtons[ch] = b
	end
	for i, c in HC.SWATCHES do
		local sw = T.new("TextButton", { Name = "Swatch" .. i, Text = "", AutoButtonColor = false, Position = UDim2.fromOffset(10 + (i - 1) * 43, 52), Size = UDim2.fromOffset(36, 30), BackgroundColor3 = c, BorderSizePixel = 0 }, paintPlate)
		T.corner(sw, 3)
		sw.Activated:Connect(function()
			paint[channel] = c
			refreshPaint()
			if preview then Rig.paint(preview, paint) end
		end)
	end
	-- apply / close
	local apply = button(root, "Apply", "APPLY", UDim2.fromOffset(930, 606), UDim2.fromOffset(150, 44), function()
		if Stats.validate(pick, Parts).ok and G.onApply then
			cur = table.clone(pick)
			G.onApply(table.clone(pick), table.clone(paint))
			refreshStats()
		end
	end)
	apply.BackgroundColor3 = T.ACCENT
	apply.TextColor3 = T.INK
	apply.MouseLeave:Connect(function() apply.BackgroundColor3 = T.ACCENT end)
	apply.MouseEnter:Connect(function() apply.BackgroundColor3 = T.ACCENT end)
	W.apply = apply
	button(root, "Close", "CLOSE", UDim2.fromOffset(1090, 606), UDim2.fromOffset(150, 44), function() G.close() end)
	-- (out of the arena from here too: on a pad this screen is the one place with buttons, the HUD's LEAVE needs a cursor)
	button(root, "Leave", "LEAVE THE ARENA", UDim2.fromOffset(930, 656), UDim2.fromOffset(310, 40), function()
		if G.onLeave then G.onLeave() end
	end)
end

function G.isOpen(): boolean return gui ~= nil and (gui :: ScreenGui).Enabled end

function G.open(have: { [string]: string }?, havePaint: { [string]: Color3 }?)
	build()
	cur = table.clone(have or HC.DEFAULT_BUILD)
	pick = table.clone(cur)
	paint = table.clone(havePaint or HC.DEFAULT_PAINT)
	refreshParts()
	refreshPaint()
	rebuildPreview()
	refreshStats()
	spin = math.rad(200) -- (a three-quarter view from the front)
	frameCamera()
	if spinConn then spinConn:Disconnect() end
	spinConn = RunService.RenderStepped:Connect(function(dt)
		spin += dt * 0.5
		frameCamera()
	end)
	;(gui :: ScreenGui).Enabled = true
	-- a pad steps the buttons (PadNav: this screen while it's the top menu, B closes; it starts on the first slot)
	if Pad and type(Pad.MENUS) == "table" then
		Pad.MENUS[MENU] = { gui = "HollowGarage", back = function() G.close() end, first = function() return W.slotButtons and W.slotButtons.HEAD end }
	end
	if MenuCursor then MenuCursor.set(MENU, true, G.isOpen) end
end

function G.close()
	local was = G.isOpen()
	if gui then (gui :: ScreenGui).Enabled = false end
	if MenuCursor then MenuCursor.set(MENU, false) end
	if spinConn then spinConn:Disconnect(); spinConn = nil end
	if preview then preview:Destroy(); preview = nil end
	if was and G.onClose then G.onClose() end
end

return G
