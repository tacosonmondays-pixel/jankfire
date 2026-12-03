--!strict
-- ZOMBIES: the infection meter (3 Dec 2026, the owner: "you'll have an infection number like radiation from fallout").
-- Beside the HP bar in a game: a small virus mark and the % (the server's ZmInf: server/ZombieInfect.luau), shown from
-- the first hit. Green under ZM.INF.from (it doesn't bite yet), then amber, red from 70. No words (memory no-flavour-text).
-- It sits in the same scaled frame as FightHud's HP plate (T.scaled), so it scales with the HUD.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local me = Players.LocalPlayer
local Shared = ReplicatedStorage:WaitForChild("Jankfire")
local ZM = require(Shared:WaitForChild("ZM"))
local T = require(script.Parent:WaitForChild("Theme")) :: any

local GREEN, AMBER, RED = Color3.fromRGB(150, 214, 92), Color3.fromRGB(255, 176, 64), Color3.fromRGB(235, 77, 75)

local gui = T.new("ScreenGui", { Name = "JankZmInfect", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 2, Enabled = false }, me:WaitForChild("PlayerGui"))
local hud = T.scaled(gui)
-- (FightHud's HP plate: 40 in, 112 up, 220 wide; its bar 70 down. the meter sits right of the bar)
local plate = T.new("Frame", { Name = "Infection", BackgroundColor3 = T.BG, BackgroundTransparency = T.BG_A, BorderSizePixel = 0,
	AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 252, 1, -37), Size = UDim2.fromOffset(86, 30) }, hud)
T.new("UICorner", { CornerRadius = UDim.new(0, 15) }, plate)
local stroke = T.new("UIStroke", { Thickness = 1.5, Color = GREEN, Transparency = 0.2 }, plate)
-- the mark: a round body and six round knobs
local mark = T.new("Frame", { Name = "Mark", BackgroundTransparency = 1, Position = UDim2.fromOffset(7, 5), Size = UDim2.fromOffset(20, 20) }, plate)
local body = T.new("Frame", { BackgroundColor3 = GREEN, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5),
	Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(11, 11) }, mark)
T.new("UICorner", { CornerRadius = UDim.new(1, 0) }, body)
local knobs = {}
for i = 0, 5 do
	local a = math.rad(i * 60 + 30)
	local k = T.new("Frame", { BackgroundColor3 = GREEN, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.new(0.5, math.cos(a) * 8, 0.5, math.sin(a) * 8), Size = UDim2.fromOffset(4, 4) }, mark)
	T.new("UICorner", { CornerRadius = UDim.new(1, 0) }, k)
	table.insert(knobs, k)
end
local pct = T.new("TextLabel", { Name = "Pct", BackgroundTransparency = 1, Position = UDim2.fromOffset(31, 0), Size = UDim2.new(1, -36, 1, 0),
	Font = Enum.Font.GothamBold, TextSize = 17, TextColor3 = T.TEXT, TextXAlignment = Enum.TextXAlignment.Left, Text = "0%" }, plate)
pcall(function() (pct :: any).FontFace = T.FONT_HEAVY end)

local shown = -1
local function colourOf(v: number): Color3
	if v < ZM.INF.from then return GREEN end
	if v < 70 then return AMBER end
	return RED
end
local function update()
	local on = me:GetAttribute("ZmOn") == true and me:GetAttribute("ZmFilm") ~= true and me:GetAttribute("ZmHudOff") ~= true
	local v = me:GetAttribute("ZmInf")
	local n = if type(v) == "number" then v else 0
	gui.Enabled = on and n > 0
	if n == shown then return end
	local up = n > shown and shown >= 0
	shown = n
	pct.Text = string.format("%d%%", n)
	local c = colourOf(n)
	body.BackgroundColor3 = c
	for _, k in knobs do k.BackgroundColor3 = c end
	stroke.Color = c
	if up then -- (a hit: the mark swells for a beat)
		mark.Size = UDim2.fromOffset(26, 26); mark.Position = UDim2.fromOffset(4, 2)
		TweenService:Create(mark, TweenInfo.new(0.25, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
			{ Size = UDim2.fromOffset(20, 20), Position = UDim2.fromOffset(7, 5) }):Play()
	end
end
for _, a in { "ZmOn", "ZmInf", "ZmFilm", "ZmHudOff" } do me:GetAttributeChangedSignal(a):Connect(update) end
update()
