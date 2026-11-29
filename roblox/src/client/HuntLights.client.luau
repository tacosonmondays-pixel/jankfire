--!strict
-- THE HOUSE's light switches, felt (owner, 28 Nov: "There's a light switch in house that turns on and off lights but
-- doesn't actually connect to the lights they're always on!!"). The switches did turn the room's lamps off, but in the
-- afternoon sun a few ceiling spots going out barely showed. The server keeps each room's state on the house
-- (Light_<room>, HuntProps); while your camera is inside a room whose lights are off, the view goes dim (a soft grade
-- on this screen only, HuntConfig.DARK_ROOM). Works for the lobby and the round's copy (both carry the attributes).
-- Checks five times a second; writes only on a change.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
local D = HC.DARK_ROOM or { brightness = -0.2, contrast = 0.05, saturation = -0.3, tint = Color3.fromRGB(196, 202, 218), fade = 0.35 }
local ROOMS = HC.HOUSE_ROOMS or {}
local me = Players.LocalPlayer

local cc: ColorCorrectionEffect? = nil
local dark = false
local function setDark(on: boolean)
	if on == dark then return end
	dark = on
	local cam = workspace.CurrentCamera
	if not cam then return end
	if not cc or cc.Parent ~= cam then
		cc = Instance.new("ColorCorrectionEffect")
		cc.Name = "HuntRoomDark"; cc.Brightness = 0; cc.Contrast = 0; cc.Saturation = 0; cc.TintColor = Color3.new(1, 1, 1)
		cc.Parent = cam
	end
	local goal = if on then { Brightness = D.brightness, Contrast = D.contrast, Saturation = D.saturation, TintColor = D.tint }
		else { Brightness = 0, Contrast = 0, Saturation = 0, TintColor = Color3.new(1, 1, 1) }
	TweenService:Create(cc :: ColorCorrectionEffect, TweenInfo.new(D.fade or 0.35, Enum.EasingStyle.Sine), goal):Play()
end

-- the houses on this server: the lobby and the round's copy (anything carrying a Light_ attribute and a Hunt folder)
local houses: { Model } = {}
local function scan()
	table.clear(houses)
	local map = workspace:FindFirstChild("Map")
	for _, root in { map, workspace } do
		if not root then continue end
		for _, m in root:GetChildren() do
			if m:IsA("Model") and m:FindFirstChild("Hunt") and m:GetAttribute("Light_entry") ~= nil then table.insert(houses, m) end
		end
	end
end

local function roomAt(m: Model, at: Vector3): string?
	local l = m:GetPivot():PointToObjectSpace(at)
	local lv = if l.Y < 12.5 then "G" else "U"
	if l.Y < -2 or l.Y > 27 then return nil end
	for _, r in ROOMS do
		if r[2] == lv and l.X >= r[3] and l.X <= r[5] and l.Z >= r[4] and l.Z <= r[6] then return r[1] end
	end
	return nil
end

local nextScan = 0
while true do
	task.wait(0.2)
	if os.clock() >= nextScan then scan(); nextScan = os.clock() + 3 end
	local cam = workspace.CurrentCamera
	local inDark = false
	if cam then
		local at = cam.CFrame.Position
		for _, m in houses do
			if not m.Parent then continue end
			local room = roomAt(m, at)
			if room and m:GetAttribute("Light_" .. room) == false then inDark = true; break end
		end
	end
	-- (not during a film: the intro and the win films grade their own picture)
	if me:GetAttribute("HuntIntro") or me:GetAttribute("HuntOutro") then inDark = false end
	setDark(inDark)
end
