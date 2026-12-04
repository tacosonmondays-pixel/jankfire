--!strict
-- KILL MARKS (4 Dec 2026, the owner: "Can there be an icon for no scope and airborne shot with a sniper and have distance
-- marker if it's a long shot?"). The server decides them at the killing shot and sends them with the Kill (Fight.died's
-- mk: ns = NO SCOPE, air = AIRBORNE, both a scoped gun's only; m = how far apart in metres, from 40 m on a scoped gun's
-- kill and 60 m on anything else's). They stack: an airborne no-scope at 120 m shows both icons and "120 M".
--   KillMarks.row(parent, mk, size, textSize, order)  the icons then the distance into a horizontal row (the kill feed)
--   KillMarks.banner(mk)  the killer's own: under the crosshair's line, big, popping in, gone in about 2 s
-- The icons are solid silhouettes drawn in code (tools/roblox/kill_marks.py); the distance is a live TextLabel.
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local T = require(script.Parent:WaitForChild("Theme")) :: any

local KM = {}
KM.IMG = {
	ns = "rbxassetid://94125119808215", -- a sniper reticle (the crosshair past its ring) struck through
	air = "rbxassetid://135241023085660", -- a figure mid-leap, its shadow well apart under it
} :: { [string]: string }
KM.ORDER = { "ns", "air" }

-- the marks as sent, checked (nil when there's nothing to show)
function KM.clean(mk: any): { ns: boolean, air: boolean, m: number? }?
	if type(mk) ~= "table" then return nil end
	local m = tonumber(mk.m)
	local out = { ns = mk.ns == true, air = mk.air == true, m = if m and m > 0 and m < 100000 then math.floor(m) else nil }
	if not out.ns and not out.air and not out.m then return nil end
	return out
end

-- the marks into a row whose UIListLayout sorts by LayoutOrder: each icon, then the distance; returns the next order
function KM.row(parent: Instance, mk: any, size: number, textSize: number, order: number, color: Color3?): number
	local c = KM.clean(mk)
	if not c then return order end
	for _, k in KM.ORDER do
		if (c :: any)[k] then
			local i = Instance.new("ImageLabel")
			i.Name = "Mark_" .. k; i.BackgroundTransparency = 1; i.Image = KM.IMG[k]; i.ScaleType = Enum.ScaleType.Fit
			i.Size = UDim2.fromOffset(size, size); i.LayoutOrder = order; i.Parent = parent
			order += 1
		end
	end
	if c.m then
		local t = T.text(parent, "Distance", ("%d M"):format(c.m), textSize, color or T.TEXT, T.FONT_HEAVY, nil, textSize >= 20) -- (an edge on the world)
		t.LayoutOrder = order; t.AutomaticSize = Enum.AutomaticSize.X; t.Size = UDim2.fromOffset(0, size)
		order += 1
	end
	return order
end

-- the killer's banner
local banner: Frame? = nil
local pop: UIScale? = nil
local tok = 0
function KM.banner(mk: any)
	local c = KM.clean(mk)
	if not c then return end
	if not banner then
		local gui = T.new("ScreenGui", { Name = "JankKillMarks", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 7 },
			Players.LocalPlayer:WaitForChild("PlayerGui"))
		local root = T.scaled(gui)
		-- (under the crosshair's small line, where "killed ..." shows: Hud.note at the middle + 34)
		local b = T.new("Frame", { Name = "Marks", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0.5, 60),
			Size = UDim2.fromOffset(0, 40), AutomaticSize = Enum.AutomaticSize.X }, root) :: Frame
		T.new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center,
			HorizontalAlignment = Enum.HorizontalAlignment.Center, Padding = UDim.new(0, 10), SortOrder = Enum.SortOrder.LayoutOrder }, b)
		pop = T.new("UIScale", {}, b)
		banner = b
	end
	local b = banner :: Frame
	for _, ch in b:GetChildren() do if ch:IsA("GuiObject") then ch:Destroy() end end
	KM.row(b, c, 40, 30, 1, T.ACCENT)
	tok += 1
	local my = tok
	if pop then
		pop.Scale = 1.3
		TweenService:Create(pop, TweenInfo.new(0.16, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	end
	task.delay(1.9, function()
		if my ~= tok then return end
		for _, ch in b:GetChildren() do
			if ch:IsA("ImageLabel") then TweenService:Create(ch, TweenInfo.new(0.3), { ImageTransparency = 1 }):Play()
			elseif ch:IsA("TextLabel") then TweenService:Create(ch, TweenInfo.new(0.3), { TextTransparency = 1, TextStrokeTransparency = 1 }):Play() end
		end
		task.delay(0.35, function()
			if my ~= tok then return end
			for _, ch in b:GetChildren() do if ch:IsA("GuiObject") then ch:Destroy() end end
		end)
	end)
end

return KM
