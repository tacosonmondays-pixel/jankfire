--!strict
-- (ui-mocks, 11 Dec 2026; the owner, from a 19.5:9 phone with a notch and a home bar: "The ui isn't built for wide
-- screens yet!") every screen's backdrops reach the screen's real edges, its content keeps to the safe area:
--   * no ScreenGui clips at the device's safe area (Roblox's ClipToDeviceSafeArea, on by default): a full-screen scrim
--     or a corner shade stopped in a hard line beside the notch and the bright world showed past it. content keeps
--     clear of the strips by itself: Theme.scaled holders are the safe area, menus lay out in Theme.view()
--   * a gui inside the safe area (ScreenInsets DeviceSafeInsets / CoreUISafeInsets) gets its full-size backdrops (a
--     direct child sized to the whole gui, with a background or picture drawn) stretched over the strips too
--   * Studio: Theme's FakeInsets ("l,t,r,b") draws the strips as the phone's black edges (JankSafeStrips, over
--     everything) so a capture shows what would be lost; the player attribute SafeAudit = <anything> lists what's
--     drawn in the strips as SafeAuditOut (JSON)
local Players = game:GetService("Players")
local HttpService = game:GetService("HttpService")
local T = require(script.Parent:WaitForChild("Theme")) :: any

local me = Players.LocalPlayer
local pg = me:WaitForChild("PlayerGui")

-- ------------------------------------------------------------------ backdrops past the strips
local bled: { [GuiObject]: { pos: UDim2, size: UDim2, gui: ScreenGui } } = {}
local function isBackdrop(o: Instance): boolean
	if not o:IsA("GuiObject") then return false end
	if o.Size ~= UDim2.fromScale(1, 1) or o.Position ~= UDim2.new() or o.AnchorPoint ~= Vector2.zero then return false end
	if o:IsA("ImageLabel") or o:IsA("ImageButton") then return o.BackgroundTransparency < 1 or (o :: any).Image ~= "" end
	return o.BackgroundTransparency < 1
end
local function bleed(g: ScreenGui)
	if g.ScreenInsets == Enum.ScreenInsets.None then return end
	local L, Tt, R, B = T.insets()
	if L + Tt + R + B <= 0 then return end -- (a PC, a console, most tablets: nothing to cover)
	local all = pg:FindFirstChild("JankSafeAll") -- (Theme's whole-screen probe)
	if not (all and all:IsA("ScreenGui")) then return end
	-- the gui's own distance to the screen's edges: the strips (and Roblox's top bar) it leaves uncovered
	local ap, as, gp, gs = all.AbsolutePosition, all.AbsoluteSize, g.AbsolutePosition, g.AbsoluteSize
	local il, it = math.max(0, gp.X - ap.X), math.max(0, gp.Y - ap.Y)
	local ir, ib = math.max(0, (ap.X + as.X) - (gp.X + gs.X)), math.max(0, (ap.Y + as.Y) - (gp.Y + gs.Y))
	for _, o in g:GetChildren() do
		local saved = bled[o :: GuiObject]
		if saved or isBackdrop(o) then
			local go = o :: GuiObject
			if not saved then bled[go] = { pos = go.Position, size = go.Size, gui = g } end
			go.Position = UDim2.fromOffset(-il, -it)
			go.Size = UDim2.new(1, il + ir, 1, it + ib)
		end
	end
end
local function watch(g: Instance)
	if not g:IsA("ScreenGui") then return end
	local sg = g :: ScreenGui
	pcall(function() sg.ClipToDeviceSafeArea = false end)
	task.defer(bleed, sg)
	sg.ChildAdded:Connect(function() task.defer(bleed, sg) end)
end
for _, g in pg:GetChildren() do watch(g) end
pg.ChildAdded:Connect(watch)
T.insetsChanged.Event:Connect(function()
	for o, v in bled do
		if not o.Parent then bled[o] = nil end
	end
	for _, g in pg:GetChildren() do if g:IsA("ScreenGui") then task.defer(bleed, g) end end
end)

-- ------------------------------------------------------------------ Studio: the fake strips, drawn
local strips: ScreenGui? = nil
local function drawStrips()
	local f = me:GetAttribute("FakeInsets")
	if type(f) ~= "string" then
		if strips then strips:Destroy(); strips = nil end
		return
	end
	local l, t, r, b = T.insets()
	if not strips then
		strips = T.new("ScreenGui", { Name = "JankSafeStrips", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 10000,
			ScreenInsets = Enum.ScreenInsets.None }, pg)
	end
	local sg = strips :: ScreenGui
	sg:ClearAllChildren()
	local box = me:GetAttribute("FakeScreen")
	local holder = T.new("Frame", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = if typeof(box) == "Vector2" then UDim2.fromOffset(box.X, box.Y) else UDim2.fromScale(1, 1) }, sg)
	local function bar(pos: UDim2, size: UDim2, anchor: Vector2)
		T.new("Frame", { BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = 0.15, BorderSizePixel = 0, AnchorPoint = anchor,
			Position = pos, Size = size }, holder)
	end
	if l > 0 then bar(UDim2.new(), UDim2.new(0, l, 1, 0), Vector2.zero) end
	if r > 0 then bar(UDim2.fromScale(1, 0), UDim2.new(0, r, 1, 0), Vector2.new(1, 0)) end
	if t > 0 then bar(UDim2.new(), UDim2.new(1, 0, 0, t), Vector2.zero) end
	if b > 0 then bar(UDim2.fromScale(0, 1), UDim2.new(1, 0, 0, b), Vector2.new(0, 1)) end
	-- (a notch: a solid block in the middle of the left strip, as an iPhone held with its camera to the left)
	if l > 0 then
		T.new("Frame", { BackgroundColor3 = Color3.new(0, 0, 0), BorderSizePixel = 0, AnchorPoint = Vector2.new(0, 0.5),
			Position = UDim2.fromScale(0, 0.5), Size = UDim2.new(0, math.floor(l * 0.55), 0.45, 0) }, holder)
	end
end
me:GetAttributeChangedSignal("FakeInsets"):Connect(drawStrips)
me:GetAttributeChangedSignal("FakeScreen"):Connect(drawStrips)

-- ------------------------------------------------------------------ Studio: what's drawn in the strips
local function audit(): { any }
	local out = {}
	local l, t, r, b = T.insets()
	local box = me:GetAttribute("FakeScreen")
	local cam = workspace.CurrentCamera
	local all = pg:FindFirstChild("JankSafeAll") :: ScreenGui?
	local o0 = if all then all.AbsolutePosition else Vector2.zero
	local vs = if cam then cam.ViewportSize else Vector2.new(1280, 720)
	local x0, y0, W, H = o0.X, o0.Y, vs.X, vs.Y
	if typeof(box) == "Vector2" then x0, y0, W, H = o0.X + (vs.X - box.X) / 2, o0.Y + (vs.Y - box.Y) / 2, box.X, box.Y end
	for _, g in pg:GetChildren() do
		if g:IsA("ScreenGui") and g.Enabled and g.Name ~= "JankSafeStrips" then
			for _, o in g:GetDescendants() do
				if o:IsA("GuiObject") and o.Visible then
					local drawn = (o.BackgroundTransparency < 0.95) or (o:IsA("TextLabel") or o:IsA("TextButton")) and (o :: any).Text ~= "" and (o :: any).TextTransparency < 0.95
						or (o:IsA("ImageLabel") or o:IsA("ImageButton")) and (o :: any).Image ~= "" and (o :: any).ImageTransparency < 0.95
					local p, s = o.AbsolutePosition, o.AbsoluteSize
					local shown = true
					local a: Instance? = o.Parent
					while a and a ~= g do
						if a:IsA("GuiObject") and not a.Visible then shown = false; break end
						a = a.Parent
					end
					if drawn and shown and s.X > 2 and s.Y > 2 and s.X < W * 0.9 then
						local lx, rx, ty, by = p.X - x0, (p.X + s.X) - x0, p.Y - y0, (p.Y + s.Y) - y0
						if rx > 0 and lx < W and by > 0 and ty < H then
							local inL = l > 0 and lx < l - 1
							local inR = r > 0 and rx > W - r + 1
							local inB = b > 0 and by > H - b + 1 and s.Y < H * 0.9
							if inL or inR or inB then
								table.insert(out, { g = g.Name, path = o:GetFullName():gsub("^.-PlayerGui%.", ""), x = math.floor(lx), y = math.floor(ty),
									w = math.floor(s.X), h = math.floor(s.Y), side = (if inL then "L" else "") .. (if inR then "R" else "") .. (if inB then "B" else "") })
							end
						end
					end
				end
			end
		end
	end
	return out
end
me:GetAttributeChangedSignal("SafeAudit"):Connect(function()
	if me:GetAttribute("SafeAudit") == nil then return end
	local ok, res = pcall(audit)
	me:SetAttribute("SafeAuditOut", if ok then HttpService:JSONEncode(res) else "error: " .. tostring(res))
	me:SetAttribute("SafeAudit", nil)
end)
