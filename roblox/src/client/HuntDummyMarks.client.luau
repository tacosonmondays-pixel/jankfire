--!strict
-- THE HOUSE's training dummies' key caps (3 Dec 2026; main for the owner: "key-cap ground markers, no sentences"): one
-- flat cap on the lawn in front of each dummy (the layout's Mark parts, Map.<HOUSE>.Hunt.Dummies; server/HuntDummies
-- makes the dummies) with the move it's there for: its key and one word, the hotbar's move caps (HuntHotbar) laid on
-- the grass. The key follows the input in use (Binds: the keyboard's, or the controller's); on a phone just the word,
-- which matches its own on-screen button. The lie station shows two caps: lie down, then push.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local me = Players.LocalPlayer
local pg = me:WaitForChild("PlayerGui")
local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
local Binds: any = nil
pcall(function() Binds = require(script.Parent:WaitForChild("Binds", 5)) end)
local KeysMod: any = nil
pcall(function() KeysMod = require(script.Parent:WaitForChild("Keys", 5)) end)
local KS: any = nil
pcall(function() KS = require(script.Parent:WaitForChild("KitStyle", 5)) end)

local FONT = Font.new("rbxasset://fonts/families/GothamSSm.json", Enum.FontWeight.Bold)
local TEXT, SOFT = Color3.fromRGB(240, 240, 246), Color3.fromRGB(196, 196, 210)
-- move -> the caps: { bind id, keyboard fallback, word }
local CAPS: { [string]: { { string } } } = {
	punch = { { "fire", "LMB", "PUNCH" } },
	push = { { "grapple", "E", "PUSH" } },
	super = { { "superpush", "Q", "SUPER" } },
	lie = { { "reel", "X", "LIE" }, { "grapple", "E", "PUSH" } },
}

local function new(cls: string, props: { [string]: any }, parent: Instance?): any
	local o = Instance.new(cls)
	for k, v in props do (o :: any)[k] = v end
	if parent then o.Parent = parent end
	return o
end

local function touch(): boolean
	if KeysMod and KeysMod.isTouch then
		local ok, v = pcall(KeysMod.isTouch)
		if ok then return v == true end
	end
	return UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
end
local function pad(): boolean
	local t = UserInputService:GetLastInputType()
	return string.sub(t.Name, 1, 7) == "Gamepad"
end
local function keyOf(id: string, fallback: string): string
	if not Binds then return fallback end
	if pad() then
		local ok, l = pcall(function() return Binds.nameOf(Binds.get(id)[3]) end)
		if ok and type(l) == "string" and l ~= "" then return l end
	end
	local ok, l = pcall(function() return Binds.label(id) end)
	return if ok and type(l) == "string" and l ~= "" then l else fallback
end

local guis: { [BasePart]: SurfaceGui } = {}
local function draw(mark: BasePart)
	local old = guis[mark]
	if old then old:Destroy() end
	local caps = CAPS[tostring(mark:GetAttribute("Move") or "")]
	if not caps then return end
	local sg = new("SurfaceGui", { Name = "HuntDummyCap", Face = Enum.NormalId.Top, Adornee = mark, LightInfluence = 0.15, Brightness = 1.4,
		SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud, PixelsPerStud = 60, MaxDistance = 90, ResetOnSpawn = false, ClipsDescendants = false }, pg)
	guis[mark] = sg
	local row = new("Frame", { BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, sg)
	new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center,
		VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, 10) }, row)
	local onPhone = touch()
	local w = if #caps > 1 then 96 else 150
	for i, c in caps do
		local f = new("Frame", { Size = UDim2.fromOffset(w, if #caps > 1 then 120 else 150), LayoutOrder = i, BorderSizePixel = 0,
			BackgroundColor3 = Color3.fromRGB(28, 26, 36), BackgroundTransparency = 0.15 }, row)
		new("UICorner", { CornerRadius = UDim.new(0, 18) }, f)
		new("UIStroke", { Color = Color3.fromRGB(90, 86, 110), Thickness = 3, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, f)
		if KS and KS.panel then pcall(KS.panel, f, { alpha = 0.15 }) end
		if onPhone then
			new("TextLabel", { BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), Text = c[3], TextScaled = true, FontFace = FONT,
				TextColor3 = TEXT, ZIndex = 4 }, f)
		else
			local key = new("TextLabel", { BackgroundTransparency = 1, Position = UDim2.fromScale(0.08, 0.06), Size = UDim2.fromScale(0.84, 0.56),
				Text = keyOf(c[1], c[2]), TextScaled = true, FontFace = FONT, TextColor3 = TEXT, ZIndex = 4 }, f)
			new("UITextSizeConstraint", { MaxTextSize = 64 }, key)
			local word = new("TextLabel", { BackgroundTransparency = 1, Position = UDim2.fromScale(0.06, 0.66), Size = UDim2.fromScale(0.88, 0.24),
				Text = c[3], TextScaled = true, FontFace = FONT, TextColor3 = SOFT, ZIndex = 4 }, f)
			new("UITextSizeConstraint", { MaxTextSize = 30 }, word)
		end
	end
end

local function redrawAll()
	for mark in guis do
		if mark.Parent then draw(mark) else guis[mark]:Destroy(); guis[mark] = nil end
	end
end

task.spawn(function()
	local map = workspace:WaitForChild("Map", 60)
	local h = map and map:WaitForChild(HC.HOUSE, 120)
	local hf = h and h:WaitForChild("Hunt", 60)
	local dm = hf and hf:WaitForChild("Dummies", 60)
	if not dm then return end
	local function consider(x: Instance)
		if x:IsA("BasePart") and x.Name == "Mark" then draw(x) end
	end
	for _, x in dm:GetChildren() do consider(x) end
	dm.ChildAdded:Connect(consider)
	dm.ChildRemoved:Connect(function(x: Instance)
		local g = guis[x :: any]
		if g then g:Destroy(); guis[x :: any] = nil end
	end)
end)

-- (the key follows the input: a controller's button, the keyboard's, or just the word on a phone)
local lastKind = ""
UserInputService.LastInputTypeChanged:Connect(function()
	local kind = if touch() then "touch" elseif pad() then "pad" else "keys"
	if kind ~= lastKind then lastKind = kind; redrawAll() end
end)
