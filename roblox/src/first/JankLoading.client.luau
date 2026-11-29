--!strict
-- JankLoading (ReplicatedFirst, 28 Nov 2026). The owner, after playing the live game: "Big thing is fixing the initial
-- loading into the experience!!". This is the join screen: it takes over from Roblox's default screen the moment the
-- client starts, and leaves as soon as the hub you spawn in is ready to look at. roblox/docs/PERFORMANCE.md "Joining".
--   * Look: UiKit's B BROADCAST (a black slab, the wordmark, one white bar, LOADING; all Builder Sans Bold). It is
--     built here from plain values, because ReplicatedFirst runs before ReplicatedStorage (and UiKit) arrive.
--   * Steps: 1 the world arrives (the bar follows the instances received against the server's count, the attribute
--     Expect that JoinLoad.server writes on this script); 2 your body is placed in a hub (the player's Hub attribute);
--     3 the textures and meshes round your spawn are fetched (at most HubWait s, default 4); then it fades.
--   * Another place can use it as it is (THE HOUSE): with no Map.Hub, step 3 takes whatever is round your spawn; set
--     this script's attribute PlacedAttr to the player attribute that means "placed" there ("" = your body is enough),
--     and copy JoinLoad.server for the bar's count (without it the bar creeps on time).
--   * Caps: never more than BodyWait s (12) for step 2 after the world is in; if anything here errors the screen goes.
--   * In Studio it leaves the moment your body is placed (no step 3), so other sessions' Play tests and photos aren't
--     held; workspace attribute LoadScreenStudio = true gives the full screen there, for testing it.
--   * Measuring (Studio or a live client, from the Client datamodel): this script's attributes, seconds after it
--     started: Loaded (game.Loaded), Body (placed in a hub), Ready (the screen began to go); Got / Expect (instances
--     received / the server's count; ExpectAtLoaded = its count at Loaded), KB (data received, Stats.DataReceiveKbps
--     summed), Assets (step 3's asset ids), Fetched (how many came in) and HubWaited (s). shared.JankJoin has the times.
--   * Others can wait for it: the player's attribute JankLoaded (os.clock() when the screen began to go).
local ReplicatedFirst = game:GetService("ReplicatedFirst")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local ContentProvider = game:GetService("ContentProvider")
local Stats = game:GetService("Stats")

local t0 = os.clock()
pcall(function() ReplicatedFirst:RemoveDefaultLoadingScreen() end)

local me = Players.LocalPlayer
local studio = RunService:IsStudio()
local J: any = { start = t0, got = 0, kb = 0 }
;(shared :: any).JankJoin = J
local function since(): number return math.floor((os.clock() - t0) * 100 + 0.5) / 100 end

-- the screen ------------------------------------------------------------------
local SLAB = Color3.fromRGB(13, 14, 16)
local LINE = Color3.fromRGB(34, 36, 41)
local WHITE = Color3.fromRGB(242, 241, 238)
local MUTED = Color3.fromRGB(150, 152, 156)
-- (the wordmark is Builder Sans too: on 29 Nov an Oswald wordmark stayed blank through the whole join, its face not
-- fetched yet while the world downloads; Builder Sans is the face Roblox's own UI has already loaded)
local SANS_BOLD = Font.new("rbxasset://fonts/families/BuilderSans.json", Enum.FontWeight.Bold)

local function new(class: string, props: { [string]: any }, parent: Instance?): any
	local o = Instance.new(class)
	for k, v in props do (o :: any)[k] = v end
	if parent then o.Parent = parent end
	return o
end

local gui = new("ScreenGui", { Name = "JankLoading", IgnoreGuiInset = true, ResetOnSpawn = false, DisplayOrder = 100000,
	ZIndexBehavior = Enum.ZIndexBehavior.Sibling })
local back = new("Frame", { Name = "Back", BackgroundColor3 = SLAB, BorderSizePixel = 0, Size = UDim2.fromScale(1, 1) }, gui)
local mid = new("Frame", { Name = "Mid", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5),
	Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(360, 120) }, back)
local word = new("TextLabel", { Name = "Word", BackgroundTransparency = 1, FontFace = SANS_BOLD, Text = "JANKFIRE", TextColor3 = WHITE,
	TextScaled = true, Size = UDim2.new(1, 0, 0, 64), Position = UDim2.fromOffset(0, 0) }, mid)
local track = new("Frame", { Name = "Track", BackgroundColor3 = LINE, BorderSizePixel = 0, Size = UDim2.new(1, 0, 0, 4),
	Position = UDim2.fromOffset(0, 82) }, mid)
local fill = new("Frame", { Name = "Fill", BackgroundColor3 = WHITE, BorderSizePixel = 0, Size = UDim2.fromScale(0, 1) }, track)
local label = new("TextLabel", { Name = "Label", BackgroundTransparency = 1, FontFace = SANS_BOLD, Text = "LOADING",
	TextColor3 = MUTED, TextSize = 14, Size = UDim2.new(1, 0, 0, 18), Position = UDim2.fromOffset(0, 96) }, mid)
new("UISizeConstraint", { MaxSize = Vector2.new(360, 120) }, mid)
local narrow = new("UIScale", { Scale = 1 }, mid)
local function fit()
	local cam = workspace.CurrentCamera
	local w = if cam then cam.ViewportSize.X else 800
	narrow.Scale = math.clamp(w / 440, 0.6, 1) -- (a phone held upright: keep it inside the screen)
end
fit()
local pg = me:WaitForChild("PlayerGui")
gui.Parent = pg
J.shown = since()
script:SetAttribute("Shown", J.shown)

-- what the bar shows: 0..0.85 the world arriving, ..0.93 your body, ..1 the hub's pictures
local shownFrac, goal = 0, 0
local function setGoal(f: number) if f > goal then goal = math.min(f, 1) end end

-- step 1: the world -----------------------------------------------------------
local got = 0
local c1 = workspace.DescendantAdded:Connect(function() got += 1 end)
local RS = game:GetService("ReplicatedStorage")
local c2 = RS.DescendantAdded:Connect(function() got += 1 end)
got += #workspace:GetDescendants() + #RS:GetDescendants()

local done = false
local last = os.clock()
local beat = RunService.RenderStepped:Connect(function(dt)
	-- (dt here is the frame's; the receive rate is per second)
	local okK, kbps = pcall(function() return Stats.DataReceiveKbps end)
	if okK and type(kbps) == "number" then J.kb += kbps * dt end -- (Roblox's "Kbps" here is kilobytes per second)
	J.got = got
	if not game:IsLoaded() then
		local ex = script:GetAttribute("Expect")
		if type(ex) == "number" and ex > 0 then setGoal(0.85 * math.min(got / ex, 1))
		else setGoal(math.min(0.8, (os.clock() - t0) / 40)) end -- (no count yet: a slow creep)
	end
	shownFrac += (goal - shownFrac) * math.min(1, dt * 8)
	fill.Size = UDim2.fromScale(shownFrac, 1)
	if os.clock() - last > 1 then last = os.clock(); fit() end
end)

local function finish(why: string)
	if done then return end
	done = true
	J.ready = since()
	script:SetAttribute("Ready", J.ready)
	script:SetAttribute("Got", got)
	script:SetAttribute("KB", math.floor(J.kb))
	script:SetAttribute("Why", why)
	c1:Disconnect(); c2:Disconnect()
	me:SetAttribute("JankLoaded", os.clock())
	setGoal(1)
	local tw = TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	TweenService:Create(back, tw, { BackgroundTransparency = 1 }):Play()
	for _, t in { word, label } do TweenService:Create(t, tw, { TextTransparency = 1 }):Play() end
	for _, f in { track, fill } do TweenService:Create(f, tw, { BackgroundTransparency = 1 }):Play() end
	task.delay(0.4, function() beat:Disconnect(); gui:Destroy() end)
end

local ok, err = pcall(function()
	if not game:IsLoaded() then game.Loaded:Wait() end
	J.loaded = since()
	script:SetAttribute("Loaded", J.loaded)
	script:SetAttribute("ExpectAtLoaded", script:GetAttribute("Expect")) -- (the server's count as it was at Loaded)
	setGoal(0.86)

	-- step 2: your body, placed in a hub ------------------------------------------
	local bodyCap = tonumber(script:GetAttribute("BodyWait")) or 12
	local pa = script:GetAttribute("PlacedAttr") -- (the player attribute that means "placed": Hub here; "" = the body is enough)
	local placedAttr = if type(pa) == "string" then pa else "Hub"
	local tB = os.clock()
	local root: BasePart? = nil
	while os.clock() - tB < bodyCap do
		local ch = me.Character
		root = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
		if root and (placedAttr == "" or me:GetAttribute(placedAttr) ~= nil) then break end
		setGoal(0.86 + 0.07 * (os.clock() - tB) / bodyCap)
		task.wait(0.1)
	end
	J.body = since()
	script:SetAttribute("Body", J.body)
	setGoal(0.93)
	if studio and workspace:GetAttribute("LoadScreenStudio") ~= true then return end

	-- step 3: the pictures and meshes round your spawn --------------------------------
	local hubId = me:GetAttribute("Hub")
	local map = workspace:FindFirstChild("Map")
	local hubRoot = map and map:FindFirstChild("Hub")
	local hub: Instance? = nil
	if hubRoot and type(hubId) == "string" then
		for _, c in hubRoot:GetChildren() do
			if c:GetAttribute("Hub") == hubId then hub = c; break end
		end
		if not hub and hubId == "ring" then hub = hubRoot end
	end
	if not root then return end
	local area: Instance = hub or workspace -- (a place without hubs, THE HOUSE's own: whatever is round you)
	local at = (root :: BasePart).Position
	local R = tonumber(script:GetAttribute("HubRadius")) or 220
	-- (one instance per new asset id; PreloadAsync's callback then comes once per id)
	local want, ids = {}, {}
	local nIds = 0
	local function add(inst: Instance, list: { string })
		local fresh = false
		for _, id in list do
			if id ~= "" and not ids[id] then ids[id] = true; nIds += 1; fresh = true end
		end
		if fresh then table.insert(want, inst) end
	end
	local function near(p: Instance?): boolean
		return p ~= nil and p:IsA("BasePart") and ((p :: BasePart).Position - at).Magnitude < R
	end
	for _, d in area:GetDescendants() do
		if d:IsA("MeshPart") then
			if near(d) and d.Transparency < 1 then add(d, { d.MeshId, d.TextureID }) end
		elseif d:IsA("Decal") or d:IsA("Texture") then
			if near(d.Parent) then add(d, { d.Texture }) end
		elseif d:IsA("SurfaceAppearance") then
			if near(d.Parent) then
				-- (read in a pcall, as CineKit does: a map a script can't read puts the instance on the list whole)
				local list, unread = {}, false
				for _, pn in { "ColorMap", "NormalMap", "MetalnessMap", "RoughnessMap" } do
					local okR, v = pcall(function() return (d :: any)[pn] end)
					if okR and type(v) == "string" then table.insert(list, v) else unread = true end
				end
				if unread then table.insert(want, d); nIds += 1 else add(d, list) end
			end
		end
	end
	script:SetAttribute("Assets", nIds)
	local fetched, over = 0, false
	local hubWait = tonumber(script:GetAttribute("HubWait")) or 4
	local tH = os.clock()
	task.spawn(function()
		pcall(function()
			ContentProvider:PreloadAsync(want, function() fetched += 1 end)
		end)
		over = true
	end)
	while os.clock() - tH < hubWait and not over do
		setGoal(0.93 + 0.07 * (if nIds > 0 then math.min(fetched / nIds, 1) else 1))
		task.wait(0.05)
	end
	script:SetAttribute("Fetched", fetched)
	script:SetAttribute("HubWaited", math.floor((os.clock() - tH) * 100 + 0.5) / 100)
end)
if not ok then warn("[JankLoading] " .. tostring(err)) end
finish(if ok then "ready" else "error")
