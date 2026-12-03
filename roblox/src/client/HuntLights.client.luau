--!strict
-- THE HOUSE's light switches, felt (owner, 28 Nov: "There's a light switch in house that turns on and off lights but
-- doesn't actually connect to the lights they're always on!!"). Since 3 Dec (main for the owner: "real lighting, not a
-- screen dim") the room's own lamps do it: the look's fill is low (HubLook hunt_house) and the lamps carry the rooms
-- (HuntConfig.LAMPS, set by HuntProps), so a room whose switch is off really goes dark. The server keeps each room's
-- state on the house (Light_<room>, HuntProps: it also dims the fittings' glows and plays the switch's click); here
-- every lamp of that room fades to 0 or back to its Base in HuntConfig.LAMPS.fade s. Works for the lobby and every
-- round's copy (both carry the attributes); a house seen for the first time takes its rooms' states at once.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
local FADE = (HC.LAMPS and HC.LAMPS.fade) or 0.15

local seen: { [Instance]: boolean } = {}

local function roomLamps(house: Instance, room: string): { Light }
	local out = {}
	local lights = house:FindFirstChild("Lights")
	for _, lm in (if lights then lights:GetChildren() else {}) do
		if lm:GetAttribute("Room") == room then
			for _, l in lm:GetChildren() do if l:IsA("Light") then table.insert(out, l) end end
		end
	end
	return out
end

local function apply(house: Instance, room: string, on: boolean, fade: number)
	for _, l in roomLamps(house, room) do
		local base = tonumber(l:GetAttribute("Base")) or l.Brightness
		if not l.Enabled then l.Enabled = true end -- (an older server switched them off outright)
		local goal = if on then base else 0
		if fade <= 0 then l.Brightness = goal
		else TweenService:Create(l, TweenInfo.new(fade, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Brightness = goal }):Play() end
	end
end

local function watch(house: Instance)
	if seen[house] then return end
	seen[house] = true
	for name, v in house:GetAttributes() do
		if string.sub(name, 1, 6) == "Light_" and v == false then apply(house, string.sub(name, 7), false, 0) end
	end
	house.AttributeChanged:Connect(function(name: string)
		if string.sub(name, 1, 6) ~= "Light_" then return end
		local v = house:GetAttribute(name)
		if type(v) == "boolean" then apply(house, string.sub(name, 7), v, FADE) end
	end)
	house.AncestryChanged:Connect(function() if not house.Parent then seen[house] = nil end end)
end

-- the houses on this server: the lobby and the round's copy (anything carrying a Light_ attribute and a Hunt folder)
local function scan()
	local map = workspace:FindFirstChild("Map")
	for _, root in { map, workspace } do
		if not root then continue end
		for _, m in root:GetChildren() do
			if m:IsA("Model") and not seen[m] and m:FindFirstChild("Hunt") and m:GetAttribute("Light_entry") ~= nil then watch(m) end
		end
	end
end

while true do
	scan()
	task.wait(2)
end
