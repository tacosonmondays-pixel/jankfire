--!strict
-- THE HOUSE's LEAVE button for a "use" seat (3 Dec 2026; the owner: "I got stuck on it because I didn't know how to get
-- off", then "no, jump to get off is good"): jumping is still the way off the piano and out of the washer; this makes
-- it plain. A KitStyle button with one word, LEAVE, and the jump's key on a cap beside it (SPACE on a keyboard, A on a
-- pad; a phone's button is its own cap). A click or a tap leaves the same way the jump does. The first time each kind
-- shows this session, it pulses for 2 s.
--   HuntLeave.show(kind, onLeave, pos?)   kind: "piano" | "washer" | ...; pos: the button's place (bottom centre if nil)
--   HuntLeave.hide(kind?)
local Players = game:GetService("Players")
local UIS = game:GetService("UserInputService")
local TweenService = game:GetService("TweenService")

local me = Players.LocalPlayer
local pg = me:WaitForChild("PlayerGui")
local KS: any = nil
pcall(function() KS = require(script.Parent:WaitForChild("KitStyle", 5)) end)
local KeysMod: any = nil
pcall(function() KeysMod = require(script.Parent:WaitForChild("Keys", 5)) end)
-- (4 Dec, the verify Play: seated, first person kept the arrow hidden, so the button (and the piano's keys) couldn't be
-- clicked: while it shows, the cursor is free, cursor only, as Toggle Cursor frees it)
local MC: any = nil
pcall(function() MC = require(script.Parent:WaitForChild("MenuCursor", 5)) end)

local FONT = Font.new("rbxasset://fonts/families/GothamSSm.json", Enum.FontWeight.Bold)
local TEXT = Color3.fromRGB(240, 240, 246)

local HuntLeave = {}
local gui: ScreenGui? = nil
local shownKind: string? = nil
local pulsed: { [string]: boolean } = {}

local function touch(): boolean
	if KeysMod and KeysMod.isTouch then
		local ok, v = pcall(KeysMod.isTouch)
		if ok then return v == true end
	end
	return UIS.TouchEnabled and not UIS.KeyboardEnabled
end
local function pad(): boolean
	return string.sub(UIS:GetLastInputType().Name, 1, 7) == "Gamepad"
end

function HuntLeave.hide(kind: string?)
	if kind and shownKind ~= kind then return end
	if gui then gui:Destroy() end
	gui = nil; shownKind = nil
	if MC then pcall(MC.set, "huntleave", false) end
end

function HuntLeave.show(kind: string, onLeave: () -> (), pos: UDim2?)
	HuntLeave.hide()
	shownKind = kind
	local sg = Instance.new("ScreenGui")
	sg.Name = "HuntLeave"; sg.ResetOnSpawn = false; sg.IgnoreGuiInset = true; sg.DisplayOrder = 8
	local phone = touch()
	local b = Instance.new("TextButton")
	b.Name = "Leave"; b.AutoButtonColor = false; b.Text = ""; b.BorderSizePixel = 0
	b.AnchorPoint = Vector2.new(0.5, 1); b.Position = pos or UDim2.new(0.5, 0, 1, -112)
	b.Size = if phone then UDim2.fromOffset(112, 48) else UDim2.fromOffset(150, 44)
	b.BackgroundColor3 = Color3.fromRGB(28, 26, 36); b.BackgroundTransparency = 0.15
	b.Parent = sg
	local c = Instance.new("UICorner"); c.CornerRadius = UDim.new(0, 8); c.Parent = b
	if KS and KS.panel then pcall(KS.panel, b, { alpha = 0.2 }) end
	local st = Instance.new("UIStroke"); st.Color = Color3.fromRGB(90, 86, 110); st.Thickness = 1.5
	st.ApplyStrokeMode = Enum.ApplyStrokeMode.Border; st.Parent = b
	local row = Instance.new("Frame"); row.BackgroundTransparency = 1; row.Size = UDim2.fromScale(1, 1); row.Parent = b
	local ll = Instance.new("UIListLayout"); ll.FillDirection = Enum.FillDirection.Horizontal
	ll.HorizontalAlignment = Enum.HorizontalAlignment.Center; ll.VerticalAlignment = Enum.VerticalAlignment.Center
	ll.Padding = UDim.new(0, 10); ll.SortOrder = Enum.SortOrder.LayoutOrder; ll.Parent = row
	if not phone then
		-- the jump's key on its own cap
		local cap = Instance.new("TextLabel")
		cap.LayoutOrder = 1; cap.BorderSizePixel = 0; cap.BackgroundColor3 = Color3.fromRGB(56, 52, 72)
		cap.Size = UDim2.fromOffset(if pad() then 28 else 58, 26); cap.Text = if pad() then "A" else "SPACE"
		cap.FontFace = FONT; cap.TextSize = 13; cap.TextColor3 = TEXT
		local cc = Instance.new("UICorner"); cc.CornerRadius = UDim.new(0, 5); cc.Parent = cap
		cap.Parent = row
	end
	local word = Instance.new("TextLabel")
	word.LayoutOrder = 2; word.BackgroundTransparency = 1; word.Size = UDim2.fromOffset(60, 26); word.Text = "LEAVE"
	word.FontFace = FONT; word.TextSize = 16; word.TextColor3 = TEXT
	word.Parent = row
	b.MouseButton1Click:Connect(function() onLeave() end)
	sg.Parent = pg
	gui = sg
	if MC then pcall(MC.set, "huntleave", true, function() return gui ~= nil and gui.Parent ~= nil end, true) end
	-- (the first time this session: a 2 s pulse so it's seen)
	if not pulsed[kind] then
		pulsed[kind] = true
		local sc = Instance.new("UIScale"); sc.Parent = b
		local ti = TweenInfo.new(0.25, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, 3, true)
		TweenService:Create(sc, ti, { Scale = 1.12 }):Play()
		TweenService:Create(st, ti, { Color = Color3.fromRGB(196, 164, 255), Thickness = 2.5 }):Play()
	end
end

-- (a pad: the key cap follows the input in use)
UIS.LastInputTypeChanged:Connect(function()
	local cap = gui and gui:FindFirstChild("Leave") and (gui :: any).Leave:FindFirstChildOfClass("Frame")
	if not cap then return end
	for _, x in cap:GetChildren() do
		if x:IsA("TextLabel") and x.LayoutOrder == 1 then
			x.Text = if pad() then "A" else "SPACE"
			x.Size = UDim2.fromOffset(if pad() then 28 else 58, 26)
		end
	end
end)

return HuntLeave
