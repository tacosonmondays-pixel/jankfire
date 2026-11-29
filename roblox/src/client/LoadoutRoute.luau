--!strict
-- LOADOUT by area (29 Nov 2026). The owner: "when you press loadout, it should pull up a different loadout menu
-- depending on whether you're at the house hunt area or in the standard game mode areas zombies you select everything
-- you need before the round through the tv!"
-- LoadoutUI asks route() before it opens, so the dock's LOADOUT, the L key (Binds "loadout"), a phone's tap and a
-- pad's A all go the same way:
--   at THE HOUSE (HOUSE HUNT's lobby)  hunt-mode's HuntLoadout.open(player); nothing until that module exists
--   in a ZOMBIES game (ZmOn)           the briefing's terminal if it's up (zombies-fix's BindableFunction
--                                      ZmLoadoutFocus brings it forward and returns true); otherwise it returns its TV's
--                                      position and a small arrow points there for a few seconds (an icon, no words)
--   anywhere else (hubs, training,     the standard loadout: route() returns false and LoadoutUI opens as before
--   standard modes)
--   area()   "house" / "zombies" / "standard"
--   point(at, secs)   the arrow at a world position (the zombies TV); a test can call it
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local me = Players.LocalPlayer
local J = script.Parent
local R = {}

-- THE HOUSE's lobby: hunt-mode's server (Hunt.luau) sets the player attribute Hunt to "lobby" in the house's lobby,
-- "round" in a round (the match's own rules then) and nil outside the house (hunt-mode, 29 Nov)
local function atHouse(): boolean
	return me:GetAttribute("Hunt") == "lobby"
end

function R.area(): string
	if me:GetAttribute("ZmOn") == true then return "zombies" end
	if atHouse() then return "house" end
	return "standard"
end

-- the arrow: the owner's up-arrow icon (TouchGlyphs' kit sheet, the JUMP cell) turned to point at the spot; over it
-- when it's on the screen, at the screen's edge toward it when it isn't
local arrowGui: ScreenGui? = nil
local arrowUntil = 0
local arrowAt = Vector3.zero
local function arrow(): ImageLabel?
	local G = require(J:WaitForChild("TouchGlyphs")) :: any
	if not G.kit() then return nil end
	if not arrowGui then
		local g = Instance.new("ScreenGui")
		g.Name = "JankTvPointer"; g.ResetOnSpawn = false; g.IgnoreGuiInset = true; g.DisplayOrder = 30; g.Enabled = false
		local i = Instance.new("ImageLabel")
		i.Name = "Arrow"; i.BackgroundTransparency = 1; i.AnchorPoint = Vector2.new(0.5, 0.5); i.Size = UDim2.fromOffset(56, 56)
		i.Image = G.KIT; i.ImageRectSize = Vector2.new(G.CELL, G.CELL)
		local c = G.KITCELLS.jump
		i.ImageRectOffset = Vector2.new((c % G.COLS) * G.CELL, (c // G.COLS) * G.CELL)
		i.Parent = g
		g.Parent = me:WaitForChild("PlayerGui")
		arrowGui = g
		RunService.RenderStepped:Connect(function()
			local gui = arrowGui :: ScreenGui
			local now = os.clock()
			local cam = workspace.CurrentCamera
			local on = now < arrowUntil and cam ~= nil
			if gui.Enabled ~= on then gui.Enabled = on end
			if not on then return end
			local a = gui:FindFirstChild("Arrow") :: ImageLabel
			local vp = (cam :: Camera).ViewportSize
			local sp, vis = (cam :: Camera):WorldToViewportPoint(arrowAt)
			local bob = math.sin(now * 6) * 6
			local margin = 48
			if vis and sp.X > margin and sp.X < vp.X - margin and sp.Y > margin * 2 and sp.Y < vp.Y - margin then
				a.Position = UDim2.fromOffset(sp.X, sp.Y - 64 + bob); a.Rotation = 180 -- (over it, pointing down)
			else
				local c = vp / 2
				local d = Vector2.new(sp.X, sp.Y) - c
				if sp.Z < 0 then d = -d end -- (behind the camera: the projection mirrors)
				if d.Magnitude < 1 then d = Vector2.new(0, 1) end
				local u = d.Unit
				local k = math.min((vp.X / 2 - margin) / math.max(math.abs(u.X), 1e-3), (vp.Y / 2 - margin) / math.max(math.abs(u.Y), 1e-3))
				local p = c + u * (k + bob)
				a.Position = UDim2.fromOffset(p.X, p.Y); a.Rotation = math.deg(math.atan2(u.Y, u.X)) + 90
			end
		end)
	end
	return (arrowGui :: ScreenGui):FindFirstChild("Arrow") :: ImageLabel
end
function R.point(at: Vector3, secs: number?)
	if not arrow() then return end
	arrowAt = at
	arrowUntil = os.clock() + (secs or 4)
end

-- true: handled here (the standard loadout stays shut)
function R.route(): boolean
	local a = R.area()
	if a == "zombies" then
		local bf = J:FindFirstChild("ZmLoadoutFocus")
		if bf and bf:IsA("BindableFunction") then
			local ok, res = pcall(function() return bf:Invoke() end)
			if ok and typeof(res) == "Vector3" then R.point(res) end
		end
		return true
	elseif a == "house" then
		local m = J:FindFirstChild("HuntLoadout")
		if m and m:IsA("ModuleScript") then
			local ok, H = pcall(require, m)
			if ok and type(H) == "table" and type((H :: any).open) == "function" then
				task.spawn((H :: any).open, me)
			end
		end
		return true
	end
	return false
end

return R
