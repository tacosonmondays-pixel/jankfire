--!strict
-- CineKit (27 Nov 2026): the shared piece for a scripted camera on the client. Written for HOUSE HUNT's gunman intro
-- (client/HuntIntro.client.luau); the finishers and the victory scene asked for it (theirs are woven into their own
-- scenes) and move to it with their next scenes. Nothing in it knows a scene. Its numbers match the finishers' (their
-- notes, 27 Nov) so every cinematic in the game reads as one: bars 0.105 of the screen, the handheld shake, the hit kick.
--   CineKit.bars(on, dur?)             the letterbox in or out (smoothstep, default 0.2 s; Tidecrest uses 0.4 in)
--   CineKit.play(shots, opts?) -> run  steps the camera every frame until run.stop(handBack?)
--     a shot: { name, t0, t1, ease = "inout" | "out" | "linear", roll = degrees?, shake = k | (u) -> k,
--               cam = (u) -> CFrame                     (any camera you like), or
--               from = { at, look, fov }, to = { at, look, fov } | "gameplay"   (Vector3s, or functions giving them) }
--       (u = 0..1 through the shot; a cut is the next shot, never blended across; "gameplay" = where the game's own
--       camera will be, so the hand-back doesn't pop)
--     opts: clock = () -> s (default: os.clock since play; a server clock keeps a phone or a slow load on time),
--           flag = string for the player's Finishing attribute while it plays (HubLife keeps its zone look off;
--           DeathCam, PadLook, MenuCursor and ReplayClient stand back); hold = studs/s drift back after the last shot;
--           warm = s before the last shot's end when the game's own camera takes the camera type back while this still
--           places it every frame (it then carries on from the last frame, no stale pop, and hides your own body itself)
--     run.kick(amp)   a hit kick from now (0.3 s)        run.shot   the current shot's name
--     run.stop(handBack?)  ends it; with handBack the camera lands on the gameplay camera, CameraType Custom
--   CineKit.prewarm(shots, opts?) -> warm   YIELDS (at most opts.timeout, default 4 s). Run it BEFORE the film: under an
--     open, a sting, a countdown, a loading moment; never as a frozen screen mid-film (the owner, 27 Nov: "Things pop
--     in because it renders as the clip plays"). It
--       1. asks ZoneCull (through CullKeep) to keep every map piece the shots see: each shot's camera spot and the point
--          it looks at, at u = 0, 0.5 and 1 (cam(u), or from/to; "gameplay" = where your body is), plus opts.points;
--       2. waits two frames for ZoneCull to bring them back, then preloads (ContentProvider:PreloadAsync) everything
--          those pieces and opts.sets use: meshes, textures, SurfaceAppearances, decals, clothes, sounds, animations,
--          particles, beams, images (one instance per asset id);
--       3. returns when it's all in, or at the timeout.
--     opts: key = string (the keep's name), points = { Vector3 }, names = { piece names }, sets = { Instance } (the
--           film's cast, props, kit, sound library; Sound and Animation objects too), anims = { ids }, sounds = { ids },
--           timeout = s, keepFor = s (the keep's safety net, default 120),
--           keep = false (assets only: the pieces are looked up, hidden or not, and preloaded, but nothing is brought
--           back or kept drawn; for loading well ahead, e.g. when a party picks the mode)
--     warm: { ok (all in before the timeout), waited (s), assets (n instances preloaded), pieces ({ Instance }),
--             release() (the keep ends) }
--     Hand it to play as opts.pre and play releases it at stop.
--   THE SPEC FORM (3 Dec, the owner: "Certain things don't render before the start of the cutscene like the helicopter
--   renders after the guy spawned ... In the winning cinematic for hunters sometimes stuff pops in too"). In a live server
--   a film's clock can start before what the server makes for it has reached this client, or before its meshes and
--   textures are drawn once. StreamingEnabled is off in this place, so it's latency and first draws, not streaming:
--   CineKit.prewarmStart(spec) -> warm   at once; the work runs in the background (start it as early as the film is
--     known: the round's end, the server's "film coming" message)
--   warm.await({ hold = true, draw = true, timeout = 2.5 }) -> warm   YIELDS: with hold, a black cover (CineCover,
--     DisplayOrder 60, over everything) from now; waits until the work is done or the timeout; with hold + draw, the
--     camera visits every view for 2 frames under the cover, so each mesh, texture and decal a shot sees has been drawn
--     once. Then start the film: CineKit.play(shots, { pre = warm }) draws its first 3 frames under the cover and lifts
--     it (a film with its own camera: place its first frame, then warm.reveal(3)). The cover lifts itself 3 s after
--     await returns if nothing reveals it
--   CineKit.prewarm(spec) -> warm        both in one call (spec.hold, spec.draw, spec.timeout go to await)
--     spec: shots (CineKit shots: their spots and views), views ({ CFrame | { cf, fov } }, films with their own lens),
--       points, names, sets, anims, sounds, keep, keepFor, key (as above),
--       need = { Instance | "Workspace/Path/To" | () -> Instance? }  what the server makes for the film: waited for until
--         it's on this client and has stopped growing, then preloaded with the sets (missing ones: warm.missing),
--       images = { asset ids | ImageLabel/ImageButton/ScreenGui }  GUI pictures, preloaded and drawn once almost clear,
--       stream = true  if StreamingEnabled is ever turned on: RequestStreamAroundAsync at every spot, first shot first
--         (and a Studio warning for a needed Model that isn't ModelStreamingMode Persistent - the server sets that),
--       budget = s (the background work's limit, default 30)
--     warm adds: done, allIn, needed ({ Instance }), missing ({ string }), streamed (n), views, held (s the cover was up
--       in await), await(o), reveal(frames?)
--     Mesh detail: a game script can't change a MeshPart's RenderFidelity ("Cannot change SolidModel RenderFidelity
--     during Run-Time"), so a film's hero meshes are set Precise in Edit, on the kit (the zombies helicopters are).
--   CineKit.gameplay(look?) -> (CFrame, fov)   where the game's camera will sit: first person at the head; third person
--     (ThirdPerson) at ShoulderCam's hip offset (right 2.5, up 0.6, back 8)
--   CineKit.handheld(cf, k, w), CineKit.kickCF(cf, amp, age), CineKit.ease(u), CineKit.lerp(a, b, u)
-- CYCLES (4 Dec 2026, the owner on the victory walk: "the walk would loop instead of being continuous so they'd teleport
-- back and keep walking ... make sure it's precedent for all future cycles of animation"): cycles loop the ANIMATION only;
-- travel is continuous. A body that walks through a film is moved by the film's code every frame along its path, never by
-- its clip, and never snapped back at a loop, a segment or a restart; its walk clip plays in place (hips sway, never
-- travel: tools/blender/mixamo_r15.py takes the drift out before it eases the loop, 4 Dec) at the speed its stride matches
-- (feet planted). A shot longer than its path gets a longer path, a slower stride-matched travel, or a held pose at the
-- end, never a looped position. Check a new walk clip: its hips' sway in the converter's summary stays well under a stud.
-- While a scene runs: CameraType Scriptable, FieldOfViewMode Vertical, and LocalPlayer LoadoutOpen = true (ShoulderCam
-- and its watchdog let go of the camera, the hands and guns hold still, no menu opens); all put back after.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ContentProvider = game:GetService("ContentProvider")
local okKeep, CullKeep = pcall(function() return require(script.Parent:WaitForChild("CullKeep", 5) :: ModuleScript) end)
if not okKeep then CullKeep = nil end

local me = Players.LocalPlayer
local K = {}
K.BAR = 0.105
K.ORDER = 45 -- (under the finishers' 46)

function K.ease(u: number): number
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end
local function easeOut(u: number): number u = math.clamp(u, 0, 1); return 1 - (1 - u) * (1 - u) end
function K.lerp(a: number, b: number, u: number): number return a + (b - a) * u end

-- the finishers' handheld: t = w * 7
function K.handheld(cf: CFrame, k: number, w: number): CFrame
	if k <= 0 then return cf end
	local t = w * 7
	local n = math.noise
	return cf * CFrame.new(n(t, 1.3) * 0.05 * k, n(t, 2.7) * 0.05 * k, 0) * CFrame.Angles(math.rad(n(t, 4.1) * 0.5 * k), math.rad(n(t, 5.9) * 0.5 * k), 0)
end
-- the finishers' hit kick, for 0.3 s after a hit
function K.kickCF(cf: CFrame, amp: number, age: number): CFrame
	if age < 0 or age > 0.3 then return cf end
	local a = amp * math.exp(-age * 16) * math.sin(age * 55)
	return cf * CFrame.new(0, 0.05 * a, 0) * CFrame.Angles(0, 0, math.rad(1.1 * a))
end

-- the bars: one ScreenGui, driven every frame (smoothstep between where they are and where they're going)
local gui: ScreenGui? = nil
local top: Frame?, bottom: Frame? = nil, nil
local bk, bFrom, bTo, bT0, bDur = 0, 0, 0, 0, 0.2
local function ensure()
	if gui and gui.Parent then return end
	local g = Instance.new("ScreenGui")
	g.Name = "CineBars"; g.IgnoreGuiInset = true; g.ResetOnSpawn = false; g.DisplayOrder = K.ORDER
	local function bar(name: string, y: number, ay: number): Frame
		local f = Instance.new("Frame")
		f.Name = name; f.BackgroundColor3 = Color3.new(0, 0, 0); f.BorderSizePixel = 0
		f.AnchorPoint = Vector2.new(0, ay); f.Position = UDim2.fromScale(0, y); f.Size = UDim2.fromScale(1, 0)
		f.Parent = g
		return f
	end
	top = bar("Top", 0, 0); bottom = bar("Bottom", 1, 1)
	g.Parent = me:WaitForChild("PlayerGui")
	gui = g
	RunService.RenderStepped:Connect(function()
		local u = if bDur <= 0 then 1 else math.clamp((os.clock() - bT0) / bDur, 0, 1)
		bk = bFrom + (bTo - bFrom) * K.ease(u)
		local h = K.BAR * bk
		if top then top.Size = UDim2.fromScale(1, h) end
		if bottom then bottom.Size = UDim2.fromScale(1, h) end
		if gui then gui.Enabled = bk > 0.001 end
	end)
end
function K.bars(on: boolean, dur: number?)
	ensure()
	bFrom, bTo, bT0, bDur = bk, if on then 1 else 0, os.clock(), dur or 0.2
end

local fov0 = 70 -- (the gameplay FOV, read when a scene starts)
function K.gameplay(look: Vector3?): (CFrame, number)
	local cam = workspace.CurrentCamera
	local ch = me.Character
	local head = ch and (ch:FindFirstChild("Head") or ch:FindFirstChild("HumanoidRootPart")) :: BasePart?
	if not head then return cam.CFrame, fov0 end
	local l = look or cam.CFrame.LookVector
	if l.Magnitude < 1e-3 then l = Vector3.new(0, 0, -1) end
	local cf = CFrame.lookAt(head.Position, head.Position + l.Unit)
	if me:GetAttribute("ThirdPerson") == true then cf = cf * CFrame.new(2.5, 0.6, 8) end -- (ShoulderCam's hip)
	return cf, fov0
end

local function val(v: any): any
	if type(v) == "function" then return v() end
	return v
end
local function easeOf(name: string?, u: number): number
	if name == "out" then return easeOut(u) elseif name == "linear" then return math.clamp(u, 0, 1) end
	return K.ease(u)
end

-- ------------------------------------------------------------------ prewarm
-- the properties that name content, per class (read in a pcall: some can't be read by a script; such an instance goes
-- on the list whole)
local CONTENT: { [string]: { string } } = {
	MeshPart = { "MeshId", "TextureID" }, SpecialMesh = { "MeshId", "TextureId" }, FileMesh = { "MeshId", "TextureId" },
	SurfaceAppearance = { "ColorMap", "NormalMap", "RoughnessMap", "MetalnessMap" },
	Decal = { "Texture" }, Texture = { "Texture" }, Sound = { "SoundId" }, Animation = { "AnimationId" },
	ParticleEmitter = { "Texture" }, Beam = { "Texture" }, Trail = { "Texture" },
	ImageLabel = { "Image" }, ImageButton = { "Image" },
	Shirt = { "ShirtTemplate" }, Pants = { "PantsTemplate" }, ShirtGraphic = { "Graphic" },
}
local function gather(roots: { Instance }, seenIn: { [string]: boolean }?): { Instance }
	local seen: { [string]: boolean } = seenIn or {} -- (shared across a prewarm's batches: an id is fetched once)
	local list: { Instance } = {}
	local function one(d: Instance)
		local props = CONTENT[d.ClassName]
		if not props then return end
		local fresh, unread = false, false
		for _, pn in props do
			local ok, v = pcall(function() return (d :: any)[pn] end)
			if not ok then unread = true
			elseif type(v) == "string" and v ~= "" and not seen[v] then seen[v] = true; fresh = true end
		end
		if fresh or unread then table.insert(list, d) end
	end
	for _, r in roots do
		one(r)
		for _, d in r:GetDescendants() do one(d) end
	end
	return list
end
-- where a shot's camera is, at u (nil when it can't be worked out yet)
local function shotCF(s: any, u: number): (CFrame?, number?)
	local ok, cf = pcall(function(): CFrame?
		if s.cam then return s.cam(u) end
		local a, b = s.from, s.to
		if not a then return nil end
		local fa, la = val(a.at), val(a.look)
		if b == "gameplay" then
			local g = K.gameplay()
			return CFrame.lookAt(fa:Lerp(g.Position, u), la:Lerp(g.Position + g.LookVector * 10, u))
		end
		return CFrame.lookAt(fa:Lerp(val(b.at), u), la:Lerp(val(b.look), u))
	end)
	if not (ok and typeof(cf) == "CFrame") then return nil, nil end
	local fov: number? = nil
	pcall(function()
		if type(s.fov) == "function" then fov = s.fov(u) elseif type(s.fov) == "number" then fov = s.fov
		elseif s.from and s.from.fov then fov = s.from.fov end
	end)
	return cf, fov
end
local function spots(cf: CFrame, out: { Vector3 })
	table.insert(out, cf.Position)
	table.insert(out, cf.Position + cf.LookVector * 80) -- (a long lens sees past the margin round the lens itself)
end

-- the cover: one black screen over everything (bars, HUD, the finishers' overlay) while a film loads or draws ahead
local coverG: ScreenGui? = nil
local coverWant = false
function K.cover(on: boolean)
	coverWant = on
	if not (coverG and coverG.Parent) then
		local g = Instance.new("ScreenGui")
		g.Name = "CineCover"; g.IgnoreGuiInset = true; g.ResetOnSpawn = false; g.DisplayOrder = 60; g.Enabled = false
		local f = Instance.new("Frame")
		f.Name = "Black"; f.BackgroundColor3 = Color3.new(0, 0, 0); f.BorderSizePixel = 0; f.Size = UDim2.fromScale(1, 1)
		f.Parent = g
		-- (4 Dec, hunt-mode: a film that turns every HUD screen off at its start and puts each one's Enabled back at its
		-- end saved the cover while it was up, and its hand-back turned it on again: black for good. The cover is only
		-- ever what CineKit wants, whoever sets it)
		g:GetPropertyChangedSignal("Enabled"):Connect(function()
			if g.Enabled ~= coverWant then g.Enabled = coverWant end
		end)
		g.Parent = me:WaitForChild("PlayerGui")
		coverG = g
	end
	(coverG :: ScreenGui).Enabled = on
end

-- an instance the film needs, from the server: the instance, a path from game ("Workspace/ZmHeli"), or a function
local function resolve(x: any): Instance?
	if typeof(x) == "Instance" then return if x:IsDescendantOf(game) then x else nil end
	if type(x) == "function" then
		local ok, r = pcall(x)
		return if ok and typeof(r) == "Instance" then r else nil
	end
	if type(x) == "string" then
		local cur: Instance? = game
		for seg in string.gmatch(x, "[^/]+") do
			if not cur then return nil end
			cur = (cur :: Instance):FindFirstChild(seg)
		end
		return if cur ~= game then cur else nil
	end
	return nil
end

-- the draw pass: the camera visits each view for a frame or two under the cover, so every mesh, texture and decal a shot
-- sees has been drawn once before the film's first frame (27 Nov: "fetched is not drawn" - a fetched mesh still came in
-- frames late the first time it was on screen)
local drawN = 0
local function drawPass(views: { any }, perView: number)
	if #views == 0 then return end
	drawN += 1
	local key = "CineKitDraw" .. drawN
	local cam = workspace.CurrentCamera
	local was = { t = cam.CameraType, cf = cam.CFrame, fov = cam.FieldOfView, mode = cam.FieldOfViewMode, open = me:GetAttribute("LoadoutOpen") }
	me:SetAttribute("LoadoutOpen", true) -- (ShoulderCam and its watchdog let go of the camera, as in play)
	local i, k, fin = 1, 0, false
	RunService:BindToRenderStep(key, Enum.RenderPriority.Last.Value + 90, function()
		local v = views[i]
		if not v then fin = true; return end
		cam.CameraType = Enum.CameraType.Scriptable
		cam.FieldOfViewMode = Enum.FieldOfViewMode.Vertical
		cam.CFrame = v.cf
		cam.FieldOfView = v.fov or was.fov
		k += 1
		if k >= perView then k = 0; i += 1 end
	end)
	local t0 = os.clock()
	while not fin and os.clock() - t0 < 3 do RunService.RenderStepped:Wait() end
	pcall(function() RunService:UnbindFromRenderStep(key) end)
	cam.FieldOfViewMode = was.mode
	cam.FieldOfView = was.fov
	cam.CameraType = was.t
	cam.CFrame = was.cf
	me:SetAttribute("LoadoutOpen", was.open)
end

-- GUI pictures: preloaded isn't drawn (HOUSE HUNT, 28 Nov: the static showed plain grey for 0.3 s the first time) -
-- each drawn once, 2 px and almost clear, for a few frames
local function drawImages(ids: { string })
	if #ids == 0 then return end
	local g = Instance.new("ScreenGui")
	g.Name = "CineKitImages"; g.IgnoreGuiInset = true; g.ResetOnSpawn = false; g.DisplayOrder = 1
	for i, id in ids do
		local l = Instance.new("ImageLabel")
		l.Size = UDim2.fromOffset(2, 2); l.Position = UDim2.fromOffset((i % 200) * 3, 0); l.BackgroundTransparency = 1
		l.ImageTransparency = 0.97; l.Image = id; l.Parent = g
	end
	g.Parent = me:WaitForChild("PlayerGui")
	for _ = 1, 4 do RunService.RenderStepped:Wait() end
	g:Destroy()
end
local function imageId(x: any): string?
	if type(x) == "number" then return "rbxassetid://" .. tostring(x) end
	if type(x) == "string" and x ~= "" then return if string.match(x, "^%d+$") then "rbxassetid://" .. x else x end
	return nil
end

local warmN = 0
-- the work, in the background; the handle is returned at once
function K.prewarmStart(spec: any): any
	spec = spec or {}
	warmN += 1
	local key = spec.key or ("CineKitWarm" .. warmN)
	local t0 = os.clock()
	local budget = spec.budget or 30
	local warm: any = { ok = false, done = false, allIn = false, waited = 0, assets = 0, pieces = {}, key = key, views = {},
		needed = {}, missing = {}, streamed = 0, covered = false, t0 = t0 }
	local released = false
	warm.release = function()
		released = true
		if CullKeep then (CullKeep :: any).release(key) end
	end
	-- the views the draw pass visits, and the spots the keep and the stream ask for
	local pts: { Vector3 } = table.clone(spec.points or {})
	for _, s in spec.shots or {} do
		for _, u in { 0, 0.5, 1 } do
			local cf, fov = shotCF(s, u)
			if cf then
				spots(cf, pts)
				if u < 1 then table.insert(warm.views, { cf = cf, fov = fov }) end
			end
		end
	end
	for _, v in spec.views or {} do
		local cf = if typeof(v) == "CFrame" then v else v.cf
		if typeof(cf) == "CFrame" then
			spots(cf, pts)
			table.insert(warm.views, { cf = cf, fov = if typeof(v) == "CFrame" then nil else v.fov })
		end
	end
	task.spawn(function()
		local deadline = t0 + budget
		local streams = 0
		local function stream(list: { Vector3 })
			-- (only if StreamingEnabled is ever turned on; off in this place, 29 Nov): every spot, first shot first
			if spec.stream == false or not workspace.StreamingEnabled then return end
			for _, p in list do
				streams += 1
				task.spawn(function()
					pcall(function() me:RequestStreamAroundAsync(p, math.max(0.5, deadline - os.clock())) end)
					warm.streamed += 1
				end)
			end
		end
		local function keepNow(): { Instance }
			-- ZoneCull keeps every map piece the spots see
			if not CullKeep or released then return {} end
			if spec.keep ~= false then
				(CullKeep :: any).keep(key, { names = spec.names, points = pts, seconds = spec.keepFor or 120 })
				RunService.PreRender:Wait(); RunService.PreRender:Wait() -- (ZoneCull steps in PreRender: the pieces are back)
			end
			return (CullKeep :: any).pieces(pts, spec.names)
		end
		local seenIds: { [string]: boolean } = {}
		local pending = 0
		local function preload(roots: { Instance })
			local list = gather(roots, seenIds)
			warm.assets += #list
			pending += 1
			task.spawn(function()
				pcall(function() ContentProvider:PreloadAsync(list) end)
				pending -= 1
			end)
		end
		-- 1. what's known now - the views' spots, the sets, the clips, the sounds, the pictures - fetched at once, never
		-- behind a need (4 Dec, zombies' extraction: its 573 assets waited on the helicopter that only comes 55 s later)
		stream(pts)
		warm.pieces = keepNow()
		local roots: { Instance } = table.clone(warm.pieces)
		for _, x in spec.sets or {} do table.insert(roots, x) end
		for _, id in spec.anims or {} do local a = Instance.new("Animation"); a.AnimationId = id; table.insert(roots, a) end
		for _, id in spec.sounds or {} do local a = Instance.new("Sound"); a.SoundId = id; table.insert(roots, a) end
		local imgs: { string } = {}
		for _, x in spec.images or {} do
			if typeof(x) == "Instance" then
				table.insert(roots, x)
				local function one(d: Instance)
					if d:IsA("ImageLabel") or d:IsA("ImageButton") then
						local id = imageId((d :: any).Image)
						if id then table.insert(imgs, id) end
					end
				end
				one(x)
				for _, d in x:GetDescendants() do one(d) end
			else
				local id = imageId(x)
				if id then
					table.insert(imgs, id)
					local l = Instance.new("ImageLabel"); l.Image = id; table.insert(roots, l)
				end
			end
		end
		preload(roots)
		-- 2. what the server makes for the film (a helicopter, a cast body), waited for alongside until it's on this client
		-- and has stopped growing (a model arrives or is built over a few frames); then its spots are kept and what it uses
		-- that isn't in yet is fetched (little, when its kit was in sets)
		local found: { Instance } = {}
		if spec.need and #spec.need > 0 then
			local left = table.clone(spec.need)
			while #left > 0 and os.clock() < deadline do
				for i = #left, 1, -1 do
					local x = resolve(left[i])
					if x then table.insert(found, x); table.remove(left, i) end
				end
				if #left > 0 then RunService.Heartbeat:Wait() end
			end
			local last, still = -1, 0
			while still < 3 and os.clock() < deadline do
				local c = 0
				for _, x in found do c += #x:GetDescendants() end
				if c == last then still += 1 else still = 0; last = c end
				RunService.Heartbeat:Wait()
			end
			for _, x in left do table.insert(warm.missing, tostring(x)) end
			local more: { Vector3 } = {}
			for _, x in found do
				local ok, cf = pcall(function() return if x:IsA("Model") then x:GetPivot() elseif x:IsA("BasePart") then x.CFrame else nil end)
				if ok and typeof(cf) == "CFrame" then table.insert(pts, cf.Position); table.insert(more, cf.Position) end
				if workspace.StreamingEnabled and x:IsA("Model") and (x :: any).ModelStreamingMode ~= Enum.ModelStreamingMode.Persistent and RunService:IsStudio() then
					warn(("[CineKit] %s: set ModelStreamingMode = Persistent on the server (a film model can stream out mid-film)"):format(x:GetFullName()))
				end
			end
			warm.needed = found
			stream(more)
			local roots2: { Instance } = table.clone(found)
			if #more > 0 then
				warm.pieces = keepNow()
				for _, p in warm.pieces do table.insert(roots2, p) end
			end
			preload(roots2)
		end
		-- 3. until it's all in (or the budget), then the pictures, drawn once
		while not (pending == 0 and warm.streamed >= streams) and os.clock() < deadline do RunService.Heartbeat:Wait() end
		pcall(drawImages, imgs)
		warm.allIn = pending == 0 and warm.streamed >= streams and #warm.missing == 0
		warm.done = true
	end)
	-- yields until the work is done or timeout (default 2.5 s). With hold, a black cover is up from now until reveal (or
	-- play's first frames); with hold and draw (default), the camera visits every view under it first
	warm.await = function(o: any?): any
		o = o or {}
		local hold = o.hold == true
		if hold and not warm.covered then K.cover(true); warm.covered = true end
		local a0 = os.clock()
		local tmo = o.timeout or 2.5
		while not warm.done and os.clock() - a0 < tmo do RunService.Heartbeat:Wait() end
		if hold and o.draw ~= false then pcall(drawPass, warm.views, o.perView or 2) end
		warm.ok = warm.done and warm.allIn
		warm.waited = os.clock() - t0
		warm.held = if hold then os.clock() - a0 else 0
		if hold then
			-- (never left black: a film that doesn't reveal is uncovered by this)
			task.delay(o.maxCover or 3, function() if warm.covered then warm.reveal(0) end end)
		end
		return warm
	end
	-- lifts the cover after the film's own first frames (default 3) have been drawn under it
	warm.reveal = function(frames: number?)
		if not warm.covered then return end
		task.spawn(function()
			for _ = 1, frames or 3 do RunService.RenderStepped:Wait() end
			if warm.covered then warm.covered = false; K.cover(false) end
		end)
	end
	return warm
end

function K.prewarm(a: any?, b: any?): any
	-- (the spec form, prewarm({ ... }), or the first one, prewarm(shots, opts): the same work)
	local isSpec = b == nil and type(a) == "table" and a[1] == nil and next(a) ~= nil
	local spec: any
	if isSpec then
		spec = a
	else
		spec = table.clone(b or {})
		spec.shots = a
		spec.budget = spec.budget or spec.timeout or 4
	end
	local w = K.prewarmStart(spec)
	return w.await({ hold = spec.hold == true, draw = spec.draw, timeout = if isSpec then spec.timeout or 2.5 else spec.budget,
		perView = spec.perView, maxCover = spec.maxCover })
end

export type Run = { stop: (boolean?) -> (), kick: (number) -> (), shot: string?, done: boolean }
-- the game's camera follows your current body (27 Nov: a round re-made the body while the scene played, and the camera
-- went on following the old one for half a second after the hand-back, until ShoulderCam's watchdog put it right)
local function subject(cam: Camera)
	local ch = me.Character
	local hum = ch and ch:FindFirstChildOfClass("Humanoid")
	if hum and cam.CameraSubject ~= hum then cam.CameraSubject = hum end
end

local n = 0
function K.play(shots: { any }, opts: any?): Run
	opts = opts or {}
	n += 1
	local key = "CineKit" .. n
	local cam = workspace.CurrentCamera
	local start = os.clock()
	local clock: () -> number = opts.clock or function() return os.clock() - start end
	local was = { mode = cam.FieldOfViewMode, fov = cam.FieldOfView, open = me:GetAttribute("LoadoutOpen"), flag = me:GetAttribute("Finishing") }
	fov0 = cam.FieldOfView
	me:SetAttribute("LoadoutOpen", true)
	if opts.flag then me:SetAttribute("Finishing", opts.flag) end
	cam.FieldOfViewMode = Enum.FieldOfViewMode.Vertical
	cam.CameraType = Enum.CameraType.Scriptable
	local run: Run = { stop = function() end, kick = function() end, shot = nil, done = false }
	local kickAt, kickAmp = -1e9, 0
	run.kick = function(amp: number) kickAt, kickAmp = clock(), amp end
	local function frame(t: number): (CFrame, number?)
		local s: any = nil
		for _, x in shots do if t >= x.t0 and t < x.t1 then s = x; break end end
		local past = 0
		if not s then
			local last = shots[#shots]
			if t >= last.t1 then s = last; past = t - last.t1 else s = shots[1] end
		end
		local u = math.clamp((t - s.t0) / math.max(1e-3, s.t1 - s.t0), 0, 1)
		run.shot = s.name
		local cf: CFrame, fov: number?
		if s.cam then
			cf = s.cam(u)
			fov = if type(s.fov) == "function" then s.fov(u) else s.fov
		else
			local e = easeOf(s.ease, u)
			local a = s.from
			local fa, la = val(a.at), val(a.look)
			local fb: Vector3, lb: Vector3, vb: number?
			if s.to == "gameplay" then
				local g, gf = K.gameplay(if s.look then val(s.look) else nil)
				fb, lb, vb = g.Position, g.Position + g.LookVector * 10, gf
			else
				fb, lb, vb = val(s.to.at), val(s.to.look), s.to.fov
			end
			cf = CFrame.lookAt(fa:Lerp(fb, e), la:Lerp(lb, e))
			if a.fov or vb then fov = K.lerp(a.fov or vb, vb or a.fov, e) end
		end
		if s.roll then cf = cf * CFrame.Angles(0, 0, math.rad(s.roll)) end
		local k = if type(s.shake) == "function" then s.shake(u) elseif type(s.shake) == "number" then s.shake else 0
		cf = K.handheld(cf, k, t)
		if past > 0 and opts.hold then cf = cf * CFrame.new(0, 0, past * opts.hold) end
		return K.kickCF(cf, kickAmp, t - kickAt), fov
	end
	local endT = shots[#shots].t1
	RunService:BindToRenderStep(key, Enum.RenderPriority.Last.Value + 80, function()
		if run.done then return end
		local t = clock()
		local cf, fov = frame(t)
		-- (the 27 Nov test: Custom straight after Scriptable showed a stale frame of where you'd been for half a second)
		local warm = opts.warm and t >= endT - opts.warm
		if warm then subject(cam) end
		cam.CameraType = if warm then Enum.CameraType.Custom else Enum.CameraType.Scriptable
		cam.CFrame = cf
		if fov then cam.FieldOfView = fov end
	end)
	-- (a prewarm that held the screen: the film's own first frames are drawn under the cover, then it lifts)
	if opts.pre and opts.pre.covered and opts.pre.reveal then opts.pre.reveal(opts.revealFrames or 3) end
	run.stop = function(handBack: boolean?)
		if run.done then return end
		run.done = true
		pcall(function() RunService:UnbindFromRenderStep(key) end)
		local g, gf = K.gameplay(cam.CFrame.LookVector)
		cam.FieldOfViewMode = was.mode
		cam.FieldOfView = if handBack then gf else was.fov
		subject(cam)
		cam.CameraType = Enum.CameraType.Custom
		if handBack then cam.CFrame = g end
		me:SetAttribute("LoadoutOpen", was.open)
		if opts.flag and me:GetAttribute("Finishing") == opts.flag then me:SetAttribute("Finishing", was.flag) end
		if opts.pre and opts.pre.release then opts.pre.release() end
	end
	return run
end

return K
