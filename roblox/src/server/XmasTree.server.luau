--!strict
-- THE CHRISTMAS TREE'S SWITCH (12 Dec 2026, main: "Mountain Fir Alpine as the Christmas tree in THE GRAND hub, as part
-- of the Christmas event ... make sure it can be switched off when the event ends"). The dressed tree is a template,
-- ServerStorage.EventDecor.XmasTree, pivoted at its spot (PolishBackup.GroveKit's G.xmasTemplate builds it: the kit's
-- MountainFirAlpine at x1.45 in the rotunda's north-east quarter, baubles, lights, a star, presents). While its event is
-- live (EventConfig.live(<the template's Event attribute>), "xmas": 4 Dec 2026 to 7 Jan 2027 00:00 UTC) a copy stands
-- in workspace.Map.Hub.Grand as XmasTree; when the event ends it goes by itself (looked at every 30 s). To take it
-- down by hand: ServerStorage.EventDecor's attribute Off = true. Studio: the workspace attribute JankEventClock moves
-- the event clock (EventConfig.now), so a Play test can step past the end.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local okE, E = pcall(function()
	return require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("EventConfig", 10) :: ModuleScript) :: any
end)
if not okE or not E then
	warn("XmasTree: no EventConfig: " .. tostring(E))
	return
end

local NAME = "XmasTree"

local function step()
	local decor = ServerStorage:FindFirstChild("EventDecor")
	local template = decor and decor:FindFirstChild(NAME)
	local map = workspace:FindFirstChild("Map")
	local hub = map and map:FindFirstChild("Hub")
	local grand = hub and hub:FindFirstChild("Grand")
	if not grand then return end
	local standing = grand:FindFirstChild(NAME)
	local want = template ~= nil and decor:GetAttribute("Off") ~= true and E.live(template:GetAttribute("Event") or "xmas")
	if want and not standing then
		local c = (template :: Model):Clone()
		c.Parent = grand
	elseif not want and standing then
		standing:Destroy()
	end
end

while true do
	local ok, err = pcall(step)
	if not ok then warn("XmasTree: " .. tostring(err)) end
	task.wait(30)
end
