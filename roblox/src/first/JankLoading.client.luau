--!strict
-- JankLoading (ReplicatedFirst, 28 Nov 2026). The owner, after playing the live game: "Big thing is fixing the initial
-- loading into the experience!!". This is the join screen: it takes over from Roblox's default screen the moment the
-- client starts, and leaves as soon as the hub you spawn in is ready to look at. roblox/docs/PERFORMANCE.md "Joining".
--   * Look: UiKit's B BROADCAST (a black slab, the wordmark, one white bar, LOADING; all Builder Sans Bold), filmed like
--     a TV on a phone (29 Nov, the owner: "like tv lines like when you record a tv"): fine scanlines over everything, a soft
--     dark band rolling down (the refresh a camera catches), a faint flicker, the wordmark's red / cyan split with a small
--     jitter. All plain UI: the lines are static Frames (at most MAX_LINES), the band one looping tween, the flicker one
--     write a frame, the jitter a few a second; it all goes the moment the screen starts to fade. It is
--     built here from plain values, because ReplicatedFirst runs before ReplicatedStorage (and UiKit) arrive.
--   * Steps: 1 the world arrives (the bar follows the instances received against the server's count, the attribute
--     Expect that JoinLoad.server writes on this script); 2 your body is placed in a hub (the player's Hub attribute);
--     3 every mesh and picture within HubRadius (700) of your spawn is fetched, the camera is on your body and a few
--     frames are drawn; then it fades. Roblox's own top bar is hidden meanwhile.
--   * Another place can use it as it is (THE HOUSE): with no Map, step 3 takes whatever is round your spawn; set
--     this script's attribute PlacedAttr to the player attribute that means "placed" there ("" = your body is enough;
--     unset = any of Hub, Arena, ZmArena, Hunt),
--     and copy JoinLoad.server for the bar's count (without it the bar creeps on time).
--   * Steps 2-3 need your body placed in a hub, a floor under it (a ray from the root), then the world round you;
--     MaxWait s (45) after the start at the latest: then it goes anyway, warns why and sets TimedOut. An error ends it too.
--     With NO body at MaxWait it holds instead (an empty sky is no use to anyone): "WAITING FOR THE SERVER", Roblox's menu
--     back, until the body comes (then LateBody s more for the steps) or NoBodyWait s (180) from the start; NoBodyAt.
--   * In Studio it leaves the moment your body is placed (no step 3), so other sessions' Play tests and photos aren't
--     held; workspace attribute LoadScreenStudio = true gives the full screen there, for testing it (a number: the full
--     screen, held at least that many seconds from the start, for a clip).
--   * Measuring (Studio or a live client, from the Client datamodel): this script's attributes, seconds after it
--     started: Loaded (game.Loaded), Body (placed in a hub), Ready (the screen began to go); Got / Expect (instances
--     received / the server's count; ExpectAtLoaded = its count at Loaded), KB (data received, Stats.DataReceiveKbps
--     summed), Assets (step 3's asset ids), Fetched (how many came in), HubWaited (s), TimedOut, and Summary: one line with
--     the server's side too (JoinLoad.server's stamps), printed on a live client (F9). shared.JankJoin has the times.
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

-- the filmed-TV look ---------------------------------------------------------------
-- (a lit screen: a faint glow across the middle, so the dark lines and the rolling band show on the slab too; a
-- UIGradient's colours multiply the frame's own, so the slab itself turns white under it)
back.BackgroundColor3 = Color3.new(1, 1, 1)
new("UIGradient", { Rotation = 90, Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, SLAB),
	ColorSequenceKeypoint.new(0.5, Color3.fromRGB(30, 32, 37)), ColorSequenceKeypoint.new(1, SLAB) }) }, back)
-- the wordmark's colour split: a red and a cyan copy just either side, under the white one
word.ZIndex = 3
local function ghost(name: string, col: Color3): TextLabel
	return new("TextLabel", { Name = name, BackgroundTransparency = 1, FontFace = word.FontFace, Text = word.Text, TextColor3 = col,
		TextTransparency = 0.45, TextScaled = true, Size = word.Size, Position = word.Position, ZIndex = 2 }, mid)
end
local wordR = ghost("WordR", Color3.fromRGB(255, 70, 82))
local wordC = ghost("WordC", Color3.fromRGB(70, 225, 255))
local tv = new("Frame", { Name = "Tv", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 4 }, back)
local lines = new("Frame", { Name = "Lines", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 4 }, tv)
local MAX_LINES = 320
local drawn, pendingDraw = -1, false
local function drawLines()
	pendingDraw = false
	local h = back.AbsoluteSize.Y
	if h <= 0 or h == drawn then return end
	drawn = h
	lines:ClearAllChildren()
	local pitch = math.max(3, math.ceil(h / MAX_LINES))
	for y = 0, h, pitch do
		new("Frame", { BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = 0.7, BorderSizePixel = 0,
			Position = UDim2.fromOffset(0, y), Size = UDim2.new(1, 0, 0, 1), ZIndex = 4 }, lines)
	end
end
back:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
	if not pendingDraw then pendingDraw = true; task.delay(0.2, drawLines) end
end)
local roll = new("Frame", { Name = "Roll", BackgroundColor3 = Color3.new(0, 0, 0), BorderSizePixel = 0,
	Size = UDim2.fromScale(1, 0.26), Position = UDim2.fromScale(0, -0.26), ZIndex = 5 }, tv)
new("UIGradient", { Rotation = 90, Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1),
	NumberSequenceKeypoint.new(0.5, 0.74), NumberSequenceKeypoint.new(1, 1) }) }, roll)
local rollTw = TweenService:Create(roll, TweenInfo.new(3.8, Enum.EasingStyle.Linear, Enum.EasingDirection.In, -1), { Position = UDim2.fromScale(0, 1) })
rollTw:Play()
local flick = new("Frame", { Name = "Flicker", BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = 1,
	BorderSizePixel = 0, Size = UDim2.fromScale(1, 1), ZIndex = 6 }, tv)
local flv, jitterIn = 0.5, 0
local narrow = new("UIScale", { Scale = 1 }, mid)
local function fit()
	local cam = workspace.CurrentCamera
	local w = if cam then cam.ViewportSize.X else 800
	narrow.Scale = math.clamp(w / 440, 0.6, 1) -- (a phone held upright: keep it inside the screen)
end
fit()
local pg = me:WaitForChild("PlayerGui")
gui.Parent = pg
drawLines()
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
local menuBack = false -- (the screen is holding for a body that hasn't come: Roblox's menu is given back, so Leave works)
-- (3 Dec: Roblox's own top bar, the menu and chat buttons, drew over the screen; hidden until it goes. SetCore can
-- refuse until Roblox's scripts are up, so it is retried; the last word is always "shown again")
task.spawn(function()
	local StarterGui = game:GetService("StarterGui")
	local hidden = false
	for _ = 1, 1200 do -- (2 min at most)
		if done or menuBack then
			if pcall(function() StarterGui:SetCore("TopbarEnabled", true) end) then return end
		elseif not hidden then
			hidden = pcall(function() StarterGui:SetCore("TopbarEnabled", false) end)
		end
		task.wait(0.1)
	end
	pcall(function() StarterGui:SetCore("TopbarEnabled", true) end)
end)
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
	-- the flicker (a smoothed random brightness) and the wordmark's jitter (a pixel or two, a few times a second)
	flv += (math.random() - flv) * math.min(1, dt * 14)
	flick.BackgroundTransparency = 0.988 - 0.024 * flv
	jitterIn -= dt
	if jitterIn <= 0 then
		jitterIn = 0.06 + math.random() * 0.24
		local j = ({ 0, 0, 0, 1, -1, 0, 2 })[math.random(7)]
		local split = if math.random() < 0.2 then 3 else 2
		word.Position = UDim2.fromOffset(j, 0)
		wordR.Position = UDim2.fromOffset(j - split, 0)
		wordC.Position = UDim2.fromOffset(j + split, 0)
	end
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
	tv.Visible = false -- (the TV look goes the moment the fade starts)
	rollTw:Cancel()
	me:SetAttribute("JankLoaded", os.clock())
	setGoal(1)
	local tw = TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	TweenService:Create(back, tw, { BackgroundTransparency = 1 }):Play()
	for _, t in { word, label, wordR, wordC } do TweenService:Create(t, tw, { TextTransparency = 1 }):Play() end
	for _, f in { track, fill } do TweenService:Create(f, tw, { BackgroundTransparency = 1 }):Play() end
	task.delay(0.4, function() beat:Disconnect(); gui:Destroy() end)
end

local ok, err = pcall(function()
	if not game:IsLoaded() then game.Loaded:Wait() end
	J.loaded = since()
	script:SetAttribute("Loaded", J.loaded)
	script:SetAttribute("ExpectAtLoaded", script:GetAttribute("Expect")) -- (the server's count as it was at Loaded)
	setGoal(0.86)

	-- step 2: your body, placed in a hub, standing on its floor --------------------------
	-- (3 Dec, the owner: "you were still floating in the void for upwards 20 seconds until you spawned in the hub": the
	-- screen had gone after BodyWait while the body hadn't been placed yet. Now nothing ends it but the body in a hub
	-- with a floor under it (a ray from the root), or MaxWait from the start; in Studio's quick mode the body is enough)
	local maxWait = tonumber(script:GetAttribute("MaxWait")) or 45
	local deadline = t0 + maxWait
	local function timeLeft(): number return deadline - os.clock() end
	-- (4 Dec, a live join, the owner: "I waited a bit in the loading screen then after it brought me in I was in the void
	-- for like 30 seconds died and then I could move around": the server made no body for 45 s, and the screen went on
	-- time into an empty sky. Now, with no body at MaxWait, the screen stays (Roblox's menu back, so Leave works; the line
	-- says it is waiting for the server; the server's watchman asks for the body again), up to NoBodyWait s (180) from
	-- the start; a body that comes late gets LateBody s (20) more to be placed on a floor and the world round it drawn)
	local noBodyWait = tonumber(script:GetAttribute("NoBodyWait")) or 180
	local lateBody = tonumber(script:GetAttribute("LateBody")) or 20
	local holding = false
	local lss = workspace:GetAttribute("LoadScreenStudio")
	local quick = studio and lss ~= true and type(lss) ~= "number"
	-- "placed": the player attribute PlacedAttr if this script has one ("" = the body is enough); else any of Hub (in a hub),
	-- Arena (in a match: a cross-server arrival lands straight in one), ZmArena (a zombies game), Hunt (THE HOUSE)
	local pa = script:GetAttribute("PlacedAttr")
	local function isPlaced(): boolean
		if type(pa) == "string" then return pa == "" or me:GetAttribute(pa) ~= nil end
		for _, k in { "Hub", "Arena", "ZmArena", "Hunt" } do if me:GetAttribute(k) ~= nil then return true end end
		return false
	end
	local ray = RaycastParams.new()
	ray.FilterType = Enum.RaycastFilterType.Exclude
	local function onFloor(ch: Model, r: BasePart): boolean
		ray.FilterDescendantsInstances = { ch }
		return workspace:Raycast(r.Position, Vector3.new(0, -14, 0), ray) ~= nil
	end
	local tB = os.clock()
	local root: BasePart? = nil
	local placed, floor = false, false
	local gotBody = false
	while not (quick and os.clock() - tB > 12) do -- (Studio's quick mode: 12 s, so others' tests aren't held)
		local ch = me.Character
		root = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
		if root and not gotBody then
			gotBody = true
			J.gotBody = since()
			deadline = math.max(deadline, os.clock() + lateBody) -- (a body that came late still gets its steps)
		end
		placed = root ~= nil and isPlaced()
		floor = placed and (quick or onFloor(ch :: Model, root :: BasePart))
		if floor then break end
		if timeLeft() <= 0 then
			if gotBody or os.clock() - t0 > noBodyWait then break end
			if not holding then
				holding = true
				J.held = since()
				script:SetAttribute("NoBodyAt", J.held)
				warn(("[JankLoading] no body %d s after joining: holding the screen until the server makes one"):format(math.floor(os.clock() - t0)))
				menuBack = true
				label.Text = "WAITING FOR THE SERVER"
			end
		end
		setGoal(0.86 + 0.07 * math.min((os.clock() - tB) / 15, 1))
		task.wait(0.1)
	end
	if holding then label.Text = "LOADING" end
	J.body = since()
	J.why = if floor then nil elseif placed then "no floor under the body" elseif root then "body not placed (no Hub / Arena attribute)" else "no body"
	script:SetAttribute("Body", J.body)
	setGoal(0.93)
	if quick or not floor then return end

	-- step 3: the world round your spawn, really there ----------------------------------
	-- (3 Dec, the owner: "can the loading screen load until it's sure everything is loaded": with a 4 s cap the screen
	-- had gone while the hub's meshes were still on their way, an empty sky behind the menu. Now it waits for every mesh
	-- and picture within HubRadius of the spawn, then for the camera on your body and a few frames drawn; MaxWait s
	-- from the start at most, so nobody is held for good)
	RunService.RenderStepped:Wait(); RunService.RenderStepped:Wait() -- (ZoneCull brings the pieces round you back first)
	local area: Instance = workspace:FindFirstChild("Map") or workspace -- (a place without a Map, THE HOUSE's own: all of it)
	local at = (root :: BasePart).Position
	local R = tonumber(script:GetAttribute("HubRadius")) or 700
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
	local tH = os.clock()
	task.spawn(function()
		pcall(function()
			ContentProvider:PreloadAsync(want, function() fetched += 1 end)
		end)
		over = true
	end)
	while not over and timeLeft() > 0 do
		setGoal(0.93 + 0.06 * (if nIds > 0 then math.min(fetched / nIds, 1) else 1))
		task.wait(0.05)
	end
	-- the camera on your body (not still where the client started it), then a few frames drawn with it there
	while timeLeft() > 0 do
		local cam = workspace.CurrentCamera
		if cam and (cam.CFrame.Position - (root :: BasePart).Position).Magnitude < 80 then break end
		task.wait(0.05)
	end
	for _ = 1, 6 do RunService.RenderStepped:Wait() end
	script:SetAttribute("Fetched", fetched)
	if timeLeft() <= 0 then J.why = ("the world round you: %d of %d assets in"):format(fetched, nIds) end
	script:SetAttribute("HubWaited", math.floor((os.clock() - tH) * 100 + 0.5) / 100)
end)
if not ok then warn("[JankLoading] " .. tostring(err)) end
-- one line on where the join's time went (F9 on a live client): the client's own steps, then the server's stamps
-- (JoinLoad.server: ServerStartT, JoinT, JoinReadT, JoinCharT, JoinPlacedT, on the server's clock)
pcall(function()
	-- (an attribute of yours, else the workspace's: ServerStartT and FightInitT are the server's own)
	local function A(k: string): any
		local v = me:GetAttribute(k)
		if v == nil then v = workspace:GetAttribute(k) end
		return v
	end
	local function d(a: string, b: string): string
		local x, y = A(a), A(b)
		return if type(x) == "number" and type(y) == "number" then ("%.1f"):format(y - x) else "?"
	end
	-- (4 Dec: the spawn's own steps too, Fight.luau's stamps: so a slow body says where it was held)
	local line = ("[JankLoading] world %s s, body %s s; server: boot->join %s s, boot->fighters %s s, join->LastHub read %s s, join->spawn asked %s s, join->LoadCharacter back %s s, join->body %s s, join->placed %s s"):format(
		tostring(J.loaded), tostring(J.body), d("ServerStartT", "JoinT"), d("ServerStartT", "FightInitT"), d("JoinT", "JoinReadT"),
		d("JoinT", "JoinSpawnT"), d("JoinT", "JoinLoadedT"), d("JoinT", "JoinCharT"), d("JoinT", "JoinPlacedT"))
	local err = A("JoinLoadErr")
	if err ~= nil then line ..= "; LoadCharacter failed: " .. tostring(err) end
	local kicks = A("JoinKicks")
	if kicks ~= nil then line ..= ("; spawn asked again %s times"):format(tostring(kicks)) end
	if J.held then line ..= ("; held for a body from %s s"):format(tostring(J.held)) end
	script:SetAttribute("Summary", line)
	if J.why then
		script:SetAttribute("TimedOut", true)
		warn(("[JankLoading] gave up at %d s: %s. %s"):format(math.floor(os.clock() - t0), J.why, line))
	elseif not studio then
		print(line)
	end
end)
local hold = workspace:GetAttribute("LoadScreenStudio")
if studio and type(hold) == "number" then while os.clock() - t0 < hold do task.wait(0.05) end end
finish(if ok then "ready" else "error")
