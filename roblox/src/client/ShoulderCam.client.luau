--!strict
-- third person (V): the over-the-shoulder camera (16 Nov 2026, after the third-person weapon pose; doc:
-- docs/THIRD-PERSON.md). The camera sits behind your right shoulder, so the crosshair in the middle of the screen has
-- a clear view past you; the mouse is locked to the middle (moving it turns the camera, no button to hold, like
-- Roblox's Shift Lock); aiming a gun (RMB) brings the camera in close over the shoulder. Walls pull it in, never
-- through. First person is Roblox's own camera, untouched.
-- Move.client says when third person is on (the player's attribute ThirdPerson). How far you're aimed in comes from
-- ThirdPerson.luau (TP.aiming: Arsenal's ADS blend, the same speed as first person). Camera kicks and shakes (Arsenal,
-- items) are changes from last frame's look, so the look is read back from the camera every frame, as Roblox's own
-- camera does. Menus (LoadoutOpen: the loadout, shop, profile, loot) have the camera and the mouse while they're up;
-- under the settings panel (SettingsOpen), or any menu that has the mouse (MenuCursor), the mouse is free and the
-- camera holds its look.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local UIS = game:GetService("UserInputService")
local HttpService = game:GetService("HttpService")

local me = Players.LocalPlayer

local TP: any = nil
task.spawn(function()
	local m = script.Parent:WaitForChild("ThirdPerson", 30)
	if not m then return end
	local ok, r = pcall(require, m)
	if ok then TP = r end
end)
local MC: any = nil -- (MenuCursor: whether a LoadoutOpen is really held, and letting go of one that isn't)
task.spawn(function()
	local m = script.Parent:WaitForChild("MenuCursor", 30)
	if not m then return end
	local ok, r = pcall(require, m)
	if ok then MC = r end
end)

-- distances in studs from the head (the camera's focus): right, up, back. Tune live in a Play test through this
-- script's "Tune" attribute (JSON merged in, e.g. '{"hip":{"back":9}}'), then write the numbers back here
local C = {
	hip = { right = 2.5, up = 0.6, back = 8 },
	ads = { right = 2.3, up = 0.55, back = 5.4 }, -- (wide enough that a big hat stays off the crosshair)
	-- (the guns, the HUD and the items tell first person from third by the camera being more than 4.5 studs from your
	-- root: every pose here stays well past that, unless a wall pulls the camera in)
	-- radians per pixel of mouse: Roblox's own camera's numbers, so turning feels the same as in first person (the P
	-- menu's sensitivity scales the mouse for both)
	turnX = math.rad(0.5),
	turnY = math.rad(0.5) * 0.77,
	pitchMax = math.rad(80),
	armUp = math.rad(25),
	radius = 0.4, -- the camera's own size against walls
	outRate = 6, -- how fast it slides back out once a wall is gone (per second)
	startBack = 0.6, -- coming out of first person: starts this far along the line and eases out
	inTime = 0.14, -- going back to first person: the glide in to your head (seconds)
	fadeNear = 1.4, fadeFar = 2.8, -- a wall right behind you pulls the camera this close to your head: your body fades
	aimFade = 0.8, aimFadeRate = 10, -- aiming: your hats and hair over the middle of the screen fade this far, this fast
	mid = { x0 = 0.38, x1 = 0.62, y0 = 0.22, y1 = 0.78 }, -- "the middle": round the crosshair, as parts of the screen
	-- (4 Dec 2026, main for the owner: "sometimes the walls block the camera view") a THIN thing between you and the
	-- camera (a pillar, a rail, a lamp, a prop: its two biggest sides not both over thinWall studs, the line through it
	-- under thinDeep) no longer pulls the camera in: it fades to thinFade (eased at thinRate), unless the camera's own
	-- spot would be inside it. a real wall (both sides big, or thick) still pulls it in. your hats fade fully once the
	-- camera is within hatNear of your head
	thinWall = 10, thinDeep = 4, thinFade = 0.75, thinRate = 12, hatNear = 4.2,
	-- (4 Dec 2026, main on the first wall photo: a jagged black fringe down the edge with the camera a stud from a wall,
	-- the near clip cutting a kit wall's thickness in front of its Solid) the camera keeps wallGap studs off whatever
	-- stops it, past its own radius
	wallGap = 1.6,
	-- (a wall beside or over the camera, not on its arm: Studio, 4 Dec 2026, a bathroom corner left dark ticks down the
	-- frame's edge with a side wall 0.9 off) the camera keeps sideGap off walls to its sides, above and below too
	sideGap = 1.4,
}
local function merge(dst: any, src: any)
	for k, v in src do
		if type(dst[k]) == "table" and type(v) == "table" then merge(dst[k], v)
		elseif type(v) == "number" then dst[k] = v end
	end
end
local function retune()
	local s = script:GetAttribute("Tune")
	if type(s) ~= "string" or s == "" then return end
	local ok, t = pcall(function() return HttpService:JSONDecode(s) end)
	if ok and type(t) == "table" then merge(C, t) end
end
script:GetAttributeChangedSignal("Tune"):Connect(retune)
retune()

local S = { on = false, frac = 1, leaving = nil :: number?, leaveFrac = 1 }

-- the point the camera turns about: Roblox's own camera's (1.5 above the root, more on a taller root), plus the
-- crouch / slide drop Move.client puts in CameraOffset. Dead: the head
local function focusOf(ch: Model): Vector3?
	local hum = ch:FindFirstChildOfClass("Humanoid")
	local root = ch:FindFirstChild("HumanoidRootPart") :: BasePart?
	if root and hum and hum.Health > 0 then
		return root.Position + Vector3.new(0, 1.5 + root.Size.Y / 2 - 1 + hum.CameraOffset.Y, 0)
	end
	local head = ch:FindFirstChild("Head") :: BasePart?
	if head then return head.Position end
	return if root then root.Position else nil
end

-- walls: a ball the camera's size from the head out to where it wants to be.
-- (4 Dec 2026, the owner: "make sure it can't be abused to have wall hacks"; hunt-mode found the leak) what stops it:
-- anything a body can't pass (CanCollide, however see-through: our maps' walls collide only through invisible Solid hit
-- boxes behind their non-colliding kit meshes, and the old rule here, Roblox's own, skipped both) and anything you can
-- see (an anchored part under 0.25 transparent, colliding or not: the kit walls, doors, ceilings, floors). what never
-- does: bodies and what they carry, a truss's lattice, loose bits (unanchored: effects, debris), see-through parts
-- nobody bumps (glass panes, zones), and parts tagged CamPass
local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude
params.RespectCanCollide = false
params.IgnoreWater = true
local function blocks(p: BasePart): boolean
	if p:HasTag("CamPass") or p:IsA("TrussPart") then return false end
	local m = p:FindFirstAncestorOfClass("Model")
	if m and m:FindFirstChildOfClass("Humanoid") then return false end
	if p.CanCollide then return true end
	return p.Anchored and p.Transparency < 0.25
end
-- where a thin thing may fade (below): the hub, training, the playground (the server's Zone, as RoundLock and the
-- anti-cheat read it), never a match, the zombies or a HOUSE HUNT round. there a thin wall stops the camera like any
local function fadeZone(): boolean
	if me:GetAttribute("Hunt") == "round" or me:GetAttribute("ZmOn") == true then return false end
	local z = me:GetAttribute("Zone")
	return z == "hub" or z == "training" or z == "playground"
end
local filterT = -1
local function refilter()
	local list: { Instance } = { workspace.CurrentCamera }
	for _, p in Players:GetPlayers() do
		if p.Character then table.insert(list, p.Character) end
	end
	local d = workspace:FindFirstChild("Dummies")
	if d then table.insert(list, d) end
	params.FilterDescendantsInstances = list
end
-- (4 Dec 2026) is p, hit on the way out, thin enough to fade instead of pulling the camera in (C.thinWall, thinDeep), with
-- the camera's wanted spot (at) clear of it?
local only = RaycastParams.new()
only.FilterType = Enum.RaycastFilterType.Include
local onlyO = OverlapParams.new()
onlyO.FilterType = Enum.RaycastFilterType.Include
local function thin(p: BasePart, hitAt: Vector3, dir: Vector3, at: Vector3): boolean
	local s = p.Size
	local a, b, c = s.X, s.Y, s.Z
	if a < b then a, b = b, a end
	if b < c then b, c = c, b end
	if a < b then a, b = b, a end
	if a > C.thinWall and b > C.thinWall then return false end -- (a wall, a floor: big both ways)
	only.FilterDescendantsInstances = { p }
	local far = hitAt + dir * (C.thinDeep + 0.5)
	if not workspace:Raycast(far, -dir * (C.thinDeep + 0.5), only) then return false end -- (deeper than thinDeep, or far is inside it)
	onlyO.FilterDescendantsInstances = { p }
	return #workspace:GetPartBoundsInRadius(at, C.radius + 0.2, onlyO) == 0 -- (the camera's own spot clear of it)
end
-- the distance the camera can go out along dir (up to want), stopping C.wallGap short of what blocks it. fades: given (and
-- only where fadeZone), the thin things passed through go in it
local function clear(from: Vector3, dir: Vector3, want: number, fades: { BasePart }?): number
	if os.clock() - filterT > 0.5 then filterT = os.clock(); refilter() end -- (new bodies; forgets the see-through parts)
	local use = params
	for _ = 1, 12 do
		local hit = workspace:Spherecast(from, C.radius, dir * want, use)
		if not hit then return want end
		local p = hit.Instance
		if p:IsA("BasePart") and not blocks(p) then
			use:AddToFilter(p)
		elseif fades and p:IsA("BasePart") and p ~= workspace.Terrain and fadeZone() and thin(p, hit.Position, dir, from + dir * want) then
			-- (a thin thing: passed through and faded, on this solve's own copy of the filter)
			if use == params then
				local cp = RaycastParams.new()
				cp.FilterType = params.FilterType; cp.RespectCanCollide = params.RespectCanCollide; cp.IgnoreWater = params.IgnoreWater
				cp.FilterDescendantsInstances = params.FilterDescendantsInstances
				use = cp
			end
			use:AddToFilter(p)
			table.insert(fades, p)
		else
			return math.max(0, hit.Distance - C.wallGap)
		end
	end
	return want
end
-- (4 Dec 2026) the camera's spot p, kept sideGap off what stops it to its sides, above and below (rot: its turn); the
-- nudge is kept only if the line from the head still reaches it
local function sideClear(focus: Vector3, p: Vector3, rot: CFrame): Vector3
	local push = Vector3.zero
	for _, d in { rot.RightVector, -rot.RightVector, rot.UpVector, -rot.UpVector } do
		local hit = workspace:Raycast(p, d * C.sideGap, params)
		local n = 0
		while hit and n < 4 and hit.Instance:IsA("BasePart") and not blocks(hit.Instance :: BasePart) do
			n += 1
			hit = workspace:Raycast(hit.Position + d * 0.05, d * (C.sideGap - hit.Distance), params)
		end
		if hit and n < 4 then push -= d * math.max(0, C.sideGap - (hit.Position - p):Dot(d)) end
	end
	if push.Magnitude < 0.02 then return p end
	local q = p + push
	local to = q - focus
	if to.Magnitude < 0.05 then return p end
	local free = clear(focus, to.Unit, to.Magnitude)
	return if free >= to.Magnitude - 0.05 then q else p
end
-- (4 Dec 2026) the point the camera turns about, kept under a ceiling: the owner, lying on a bed in THE HOUSE, "could
-- see the floor above me" (the point 1.5 over the root sat in the floor above, where no sweep from it sees anything)
local function underCeiling(ch: Model, focus: Vector3): Vector3
	local root = ch:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then return focus end
	local up = focus - root.Position
	local d = up.Magnitude
	if d < 0.05 then return focus end
	local free = clear(root.Position, up / d, d)
	return if free < d then root.Position + up / d * free else focus
end
-- the thin things the camera looks through this frame fade to C.thinFade; the rest ease back to what they were
local thinNow: { [BasePart]: { cur: number, was: number } } = {}
local function thinFade(list: { BasePart }, dt: number)
	local want: { [BasePart]: boolean } = {}
	for _, p in list do
		want[p] = true
		if not thinNow[p] then thinNow[p] = { cur = p.LocalTransparencyModifier, was = p.LocalTransparencyModifier } end
	end
	local rate = if dt <= 0 then 1 else 1 - math.exp(-dt * C.thinRate)
	for p, t in thinNow do
		local goal = if want[p] then math.max(C.thinFade, t.was) else t.was
		t.cur += (goal - t.cur) * rate
		if not want[p] and math.abs(t.cur - t.was) < 0.01 then
			p.LocalTransparencyModifier = t.was
			thinNow[p] = nil
		elseif math.abs(p.LocalTransparencyModifier - t.cur) > 0.004 then
			p.LocalTransparencyModifier = t.cur
		end
	end
end

local function lookOf(cf: CFrame): (number, number)
	local l = cf.LookVector
	return math.atan2(-l.X, -l.Z), math.asin(math.clamp(l.Y, -1, 1))
end

-- the camera pulled in close to your head (a wall right behind you): your body fades out of the way, as Roblox's own
-- camera does (the guns and items keep their own looks; hats and hair: hats() below)
local fadeNow = 0
local function fade(ch: Model?, k: number)
	if not ch or math.abs(k - fadeNow) < 0.03 and not (k == 0 and fadeNow > 0) then return end
	fadeNow = k
	for _, d in ch:GetDescendants() do
		if d:IsA("BasePart") and not d:FindFirstAncestorOfClass("Accessory") and not d:FindFirstAncestor("HeldWeapon")
			and not d:FindFirstAncestor("TPGun") and not d:FindFirstAncestor("TPItem") and not d:FindFirstAncestorOfClass("Tool") then
			d.LocalTransparencyModifier = k
		end
	end
end

-- your hats and hair: aiming in close, the ones over the middle of the screen (C.mid, round the crosshair) fade to
-- C.aimFade, smoothly in and out, so a big hat never covers what you aim at; your body and the rest stay. They take
-- the wall fade too
local hatFade: { [BasePart]: number } = {}
local CORNERS: { Vector3 } = {}
for _, x in { -1, 1 } do for _, y in { -1, 1 } do for _, z in { -1, 1 } do table.insert(CORNERS, Vector3.new(x, y, z)) end end end
local function overMiddle(cam: Camera, p: BasePart): boolean
	local vs = cam.ViewportSize
	local cf, half = p.CFrame, p.Size / 2
	local x0, y0, x1, y1 = math.huge, math.huge, -math.huge, -math.huge
	for _, c in CORNERS do
		local v = cam:WorldToViewportPoint(cf * (half * c))
		if v.Z <= 0 then return true end -- (round the camera itself)
		x0, y0 = math.min(x0, v.X), math.min(y0, v.Y)
		x1, y1 = math.max(x1, v.X), math.max(y1, v.Y)
	end
	local m = C.mid
	return x1 > vs.X * m.x0 and x0 < vs.X * m.x1 and y1 > vs.Y * m.y0 and y0 < vs.Y * m.y1
end
-- (cam nil, dt 0: everything straight back to shown)
local function hats(ch: Model, cam: Camera?, wall: number, aim: number, dt: number)
	local rate = 1 - math.exp(-dt * C.aimFadeRate)
	for _, acc in ch:GetChildren() do
		if acc:IsA("Accessory") then
			for _, p in acc:GetDescendants() do
				if p:IsA("BasePart") then
					local want = wall
					if cam and aim > 0.02 and overMiddle(cam, p) then want = math.max(want, C.aimFade * aim) end
					local cur = hatFade[p] or p.LocalTransparencyModifier
					cur = if dt <= 0 then want elseif wall > cur then wall else cur + (want - cur) * rate
					if math.abs(cur - want) < 0.01 then cur = want end
					hatFade[p] = cur
					if math.abs(p.LocalTransparencyModifier - cur) > 0.004 then p.LocalTransparencyModifier = cur end
				end
			end
		end
	end
end
local function showHats(ch: Model?)
	if ch and next(hatFade) then hats(ch, nil, 0, 0, 0) end
	table.clear(hatFade)
end

-- scoped in from third person (TPScope: Arsenal, ThirdPerson and the scope read it as first person)
local function setScope(on: boolean)
	local v = if on then true else nil
	if me:GetAttribute("TPScope") ~= v then me:SetAttribute("TPScope", v) end
end

local function release()
	if not S.on then return end
	S.on = false
	S.leaving = nil
	setScope(false)
	fade(me.Character, 0)
	showHats(me.Character)
	thinFade({}, 0) -- (the faded pillars and rails: back as they were)
	local cam = workspace.CurrentCamera
	if cam.CameraType == Enum.CameraType.Scriptable and me:GetAttribute("LoadoutOpen") ~= true then
		cam.CameraType = Enum.CameraType.Custom
	end
	UIS.MouseBehavior = Enum.MouseBehavior.Default
end

-- V, whatever left the camera strange (18 Nov 2026, the owner: "sometimes when you go into 3rd person it locks your
-- camera away from your character and doesnt let you go back into first person"; the cause was a LoadoutOpen left up
-- with no menu, MenuCursor.luau): every press gives the camera back to you. Move.client has already let go of a
-- LoadoutOpen nothing held (MenuCursor.unstick); here the camera's subject is your body again and, back to first person
-- with nothing over the shoulder to glide in from, Roblox's own camera has it at once. not while you're dead (the
-- death camera has it) or while something really has the camera (taken)
local function taken(): boolean -- a menu, a finisher, a crate reveal, a killcam, an emote, One in the Chamber's watching
	if me:GetAttribute("LoadoutOpen") == true then return true end
	if MC and MC.holding() then return true end
	if me:GetAttribute("Emote") ~= nil then return true end
	return me:GetAttribute("ModeOut") == true and type(me:GetAttribute("MatchHud")) == "string"
end
local function alive(): Humanoid?
	local ch = me.Character
	local hum = ch and ch:FindFirstChildOfClass("Humanoid")
	return if hum and hum.Health > 0 then hum else nil
end
local function mineSubject(sub: Instance?, hum: Humanoid): boolean
	return sub == hum or (sub ~= nil and (sub == hum.SeatPart or (me.Character ~= nil and sub:IsDescendantOf(me.Character))))
end
-- V's reset: the camera on your body (its subject), and in first person Roblox's own camera locked to first person
-- (unless the shoulder camera is still gliding in: release() hands it over then)
local function reset(cam: Camera, hum: Humanoid)
	if MC then MC.unstick() end
	if not mineSubject(cam.CameraSubject, hum) then cam.CameraSubject = hum end
	if me:GetAttribute("ThirdPerson") ~= true then
		if me.CameraMode ~= Enum.CameraMode.LockFirstPerson then me.CameraMode = Enum.CameraMode.LockFirstPerson end
		if not S.on and cam.CameraType ~= Enum.CameraType.Custom then cam.CameraType = Enum.CameraType.Custom end
	end
end
me:GetAttributeChangedSignal("ThirdPerson"):Connect(function()
	if MC then MC.unstick() end
	local hum = alive()
	if not hum or taken() then return end
	reset(workspace.CurrentCamera, hum)
end)

-- the watchdog (18 Nov 2026, the owner: "camera gets stuck can you auto v if its detected?"): alive, with nothing that
-- really has the camera (taken), a camera plainly not on you for WATCH s gets V's reset by itself (the view doesn't
-- change mode). stuck = the camera's subject isn't your body; in first person a scripted camera nobody drives, or the
-- camera more than 3 studs from your head; over the shoulder more than 15 from it. WATCH outlasts every glide back
-- from a menu or an emote (0.5 s at most). each reset adds one to the player attribute CamFix, says what was wrong in
-- CamFixWhy and prints it to the client log, so the screen that left the camera so can be found
local WATCH = 0.7
local bad, lastFix = 0, -10
RunService:BindToRenderStep("JankCamWatch", Enum.RenderPriority.Last.Value + 90, function(dt: number)
	local hum = alive()
	if not hum or taken() then bad = 0; return end
	local cam = workspace.CurrentCamera
	local ch = me.Character :: Model
	local head = (ch:FindFirstChild("Head") or ch:FindFirstChild("HumanoidRootPart")) :: BasePart?
	local tp = me:GetAttribute("ThirdPerson") == true
	local why: string? = nil
	local d = if head then (cam.CFrame.Position - head.Position).Magnitude else 0
	if not mineSubject(cam.CameraSubject, hum) then
		why = "subject " .. (if cam.CameraSubject then cam.CameraSubject:GetFullName() else "none")
	elseif not tp and not S.on and cam.CameraType ~= Enum.CameraType.Custom then
		why = "first person, " .. cam.CameraType.Name .. " camera nobody drives"
	elseif not tp and not S.on and d > 3 then
		why = ("first person, camera %.0f studs from the head"):format(d)
	elseif tp and S.on and d > 15 then
		why = ("third person, camera %.0f studs from the head"):format(d)
	end
	if not why then bad = 0; return end
	bad += dt
	if bad < WATCH or os.clock() - lastFix < 2 then return end
	bad, lastFix = 0, os.clock()
	reset(cam, hum)
	me:SetAttribute("CamFix", ((me:GetAttribute("CamFix") :: number?) or 0) + 1)
	me:SetAttribute("CamFixWhy", why)
	print("[camera] stuck, reset as V would: " .. why)
end)

RunService:BindToRenderStep("JankShoulderCam", Enum.RenderPriority.Camera.Value - 1, function(dt: number)
	local cam = workspace.CurrentCamera
	local ch = me.Character
	local focus = if ch then focusOf(ch) else nil
	if ch and focus and me:GetAttribute("ThirdPerson") == true then focus = underCeiling(ch, focus) end
	if not UIS.MouseEnabled or not ch or not focus then
		release()
		return
	end
	if me:GetAttribute("LoadoutOpen") == true then -- (a menu has the camera and the mouse)
		if fadeNow > 0 then fade(ch, 0) end
		showHats(ch)
		setScope(false)
		return
	end
	if me:GetAttribute("ThirdPerson") ~= true then
		-- back to first person: a quick glide in to your head, then Roblox's own camera
		if not S.on then return end
		if not S.leaving then S.leaving, S.leaveFrac = os.clock(), S.frac end
		if os.clock() - (S.leaving :: number) >= C.inTime then release(); return end
	elseif S.leaving then
		S.leaving = nil -- (V again mid-glide: back out)
	end
	if not S.on then
		S.on = true
		S.frac = C.startBack
		fadeNow = -1; fade(ch, 0) -- (your body shows from behind: first person's camera hid it)
	end
	if cam.CameraType ~= Enum.CameraType.Scriptable then cam.CameraType = Enum.CameraType.Scriptable end

	-- the look: last frame's (with any kick on it), then the mouse
	local yaw, pitch = lookOf(cam.CFrame)
	if me:GetAttribute("SettingsOpen") == true or me:GetAttribute("MenuCursor") == true then
		if UIS.MouseBehavior ~= Enum.MouseBehavior.Default then UIS.MouseBehavior = Enum.MouseBehavior.Default end
	else
		if UIS.MouseBehavior ~= Enum.MouseBehavior.LockCenter then UIS.MouseBehavior = Enum.MouseBehavior.LockCenter end
		local d = UIS:GetMouseDelta()
		yaw -= d.X * C.turnX
		pitch -= d.Y * C.turnY * ((me:GetAttribute("LookY") :: number?) or 1) -- (Settings: up and down speed, inverted = -1)
	end
	pitch = math.clamp(pitch, -C.pitchMax, C.pitchMax)
	local rot = CFrame.fromOrientation(pitch, yaw, 0)

	-- where it wants to be: over the right shoulder at the hip, closer in while aiming. Looking up, it stops going
	-- down behind you at armUp (it stays at the shoulder instead of swinging under you into the floor)
	local a = 0
	if TP and TP.aiming then a = math.clamp(TP.aiming(), 0, 1) end
	a = a * a * (3 - 2 * a)
	local h, s = C.hip, C.ads
	local arm = CFrame.fromOrientation(math.min(pitch, C.armUp), yaw, 0)
	local function offFor(side: number): Vector3
		return arm:VectorToWorldSpace(Vector3.new(
			side * (h.right + (s.right - h.right) * a),
			h.up + (s.up - h.up) * a,
			h.back + (s.back - h.back) * a))
	end
	-- the open shoulder (3 Dec 2026, main on the wall-kick film: a wall on your right after a wall kick squeezed the camera
	-- into your body, the frame all see-through hats). when the right shoulder's line is boxed in and the left's is clearly
	-- freer, the camera eases over to the left; back again once the right clears
	local offR = offFor(1)
	local freeR = clear(focus, offR.Unit, offR.Magnitude)
	local side = 1
	if freeR < C.fadeFar + 1.5 then
		local offL = offFor(-1)
		if clear(focus, offL.Unit, offL.Magnitude) > freeR + 1.5 then side = -1 end
	end
	local S2 = S :: any
	S2.side = (S2.side or 1) + (side - (S2.side or 1)) * (1 - math.exp(-dt * 8))
	local off = offFor(S2.side)
	if off.Magnitude < 0.1 then off = offFor(if side > 0 then 0.1 else -0.1) end
	local want = off.Magnitude
	local dir = off / want
	-- a wall in the way: straight in to it; gone: ease back out
	local fades: { BasePart } = {}
	local free = clear(focus, dir, want, fades) / want
	thinFade(fades, dt)
	if free < S.frac then S.frac = free
	else S.frac += (free - S.frac) * (1 - math.exp(-dt * C.outRate)) end
	if S.leaving then
		local u = math.clamp((os.clock() - (S.leaving :: number)) / C.inTime, 0, 1)
		S.frac = math.min(S.frac, S.leaveFrac * (1 - u * u * (3 - 2 * u)))
	end
	-- a scoped gun aimed in (ScopeAim, Arsenal): the camera glides into your head with the sights, into first person's
	-- own scope (its overlay, zoom and speed: TPScope), and back out over your shoulder as you let go. your body fades
	-- out on the way in, like a wall right behind you (the owner, 18 Nov 2026: "when in 3rd person sniper scope doesnt
	-- show up")
	local sc = me:GetAttribute("ScopeAim")
	local sk = if type(sc) == "number" then math.clamp(sc, 0, 1) else 0
	sk = sk * sk * (3 - 2 * sk)
	local dist = want * S.frac * (1 - sk)
	local spot = sideClear(focus, focus + dir * dist, rot)
	cam.CFrame = CFrame.new(spot) * rot
	setScope(sk > 0.98)
	local wall = 1 - math.clamp((dist - C.fadeNear) / (C.fadeFar - C.fadeNear), 0, 1)
	fade(ch, wall)
	-- (4 Dec 2026: your hats and hair go fully once the camera is within hatNear, before your body starts to)
	hats(ch, cam, math.max(wall, 1 - math.clamp((dist - C.hatNear) / 1.2, 0, 1)), a, dt)
end)

-- a new body: back over the shoulder from the start (and shown)
me.CharacterAdded:Connect(function(ch)
	table.clear(hatFade)
	if S.on then
		S.frac = C.startBack
		task.defer(function() fadeNow = -1; fade(ch, 0) end)
	end
end)

-- the start of a round (18 Nov 2026, the owner: "can you quickly double v to reset camera position at the start of
-- rounds to ensure"): when your body comes into a match's round and again when the round goes live, V's reset runs,
-- the view as two presses of V would leave it (first person stays first, third stays third). not while something
-- really has the camera (taken: the death camera, a finisher, the loadout picker, menus). CamRoundReset counts them
local function roundReset()
	local hum = alive()
	if not hum or taken() then return end
	reset(workspace.CurrentCamera, hum)
	me:SetAttribute("CamRoundReset", ((me:GetAttribute("CamRoundReset") :: number?) or 0) + 1)
end
me.CharacterAdded:Connect(function(ch)
	task.delay(0.25, function() -- (after the Spawn turn, Body.luau)
		if me.Character == ch and me:GetAttribute("Zone") == "match" then roundReset() end
	end)
end)
task.spawn(function()
	local r = game:GetService("ReplicatedStorage"):WaitForChild("JankfireRemotes"):WaitForChild("Round", 60)
	if r and r:IsA("RemoteEvent") then
		r.OnClientEvent:Connect(function(m: any) if type(m) == "table" and m.start then roundReset() end end)
	end
end)

-- ------------------------------------------------------------------ no wall hacks (4 Dec 2026)
-- the owner: "make sure it can't be abused to have wall hacks". third person on a phone or a console (no mouse) is
-- Roblox's own camera, whose occlusion only stops at parts that both collide and are opaque: on our maps it went through
-- walls. after it has moved, the same test as the shoulder camera's (clear, blocks) pulls it in to the near side, and its
-- turning point stays under a ceiling
RunService:BindToRenderStep("JankCamClamp", Enum.RenderPriority.Camera.Value + 2, function()
	if S.on then return end
	local cam = workspace.CurrentCamera
	if cam.CameraType ~= Enum.CameraType.Custom then return end
	local ch = me.Character
	local hum = ch and ch:FindFirstChildOfClass("Humanoid")
	if not ch or not hum or cam.CameraSubject ~= hum then return end
	local focus = focusOf(ch)
	if not focus then return end
	local to = cam.CFrame.Position - focus
	local d = to.Magnitude
	if d < 1 then return end -- (first person)
	focus = underCeiling(ch, focus)
	to = cam.CFrame.Position - focus
	d = to.Magnitude
	if d < 0.05 then return end
	local free = clear(focus, to / d, d)
	if free < d - 0.05 then cam.CFrame = CFrame.new(focus + to / d * free) * cam.CFrame.Rotation end
end)

-- the corner peek: the shoulder sits wider than your head, so from behind a corner the camera could see what your head
-- can't. in third person in a match, the zombies or a HOUSE HUNT round, any other body your head has no line to (none
-- of its head, chest, hands or feet in sight past anything you can see: an opaque part, colliding or not) is hidden on
-- your screen, ten times a second; shown again the moment a bit of it is in sight, or you're out of third person or the
-- round. (only your screen: hits are the server's. glass and see-through parts don't hide anyone)
local POINTS = { "Head", "UpperTorso", "Torso", "HumanoidRootPart", "LeftHand", "RightHand", "Left Arm", "Right Arm", "LeftFoot", "RightFoot", "Left Leg", "Right Leg" }
local los = RaycastParams.new()
los.FilterType = Enum.RaycastFilterType.Exclude
los.RespectCanCollide = false
los.IgnoreWater = true
-- (what hides a body from your head: anything opaque, colliding or not, and the maps' invisible Solid hit boxes, which
-- stand in for kit walls that rays can't hit (CanQuery off: Studio, 4 Dec 2026, THE HOUSE). see-through glass doesn't)
local function hidesView(p: BasePart): boolean
	if p:HasTag("CamPass") or p:IsA("TrussPart") then return false end
	local m = p:FindFirstAncestorOfClass("Model")
	if m and m:FindFirstChildOfClass("Humanoid") then return false end
	if p.Transparency < 0.25 then return true end
	return p.CanCollide and p.Transparency >= 0.95 and p.Material ~= Enum.Material.Glass
end
-- (in sight: its head, chest or root, or two limbs. Studio, 4 Dec 2026, an arena corner: the head saw one hand round a
-- crate and the camera then showed the whole body)
local CORE = { Head = true, UpperTorso = true, Torso = true, HumanoidRootPart = true }
local function inSight(eye: Vector3, m: Model): boolean
	local limbs = 0
	for _, n in POINTS do
		local bp = m:FindFirstChild(n)
		if bp and bp:IsA("BasePart") then
			los.FilterDescendantsInstances = { me.Character :: Instance, m, workspace.CurrentCamera }
			local clearLine = false
			for _ = 1, 6 do
				local hit = workspace:Raycast(eye, bp.Position - eye, los)
				if not hit then clearLine = true; break end
				local p = hit.Instance
				if p:IsA("BasePart") and not hidesView(p) then los:AddToFilter(p) else break end
			end
			if clearLine then
				if CORE[n] then return true end
				limbs += 1
				if limbs >= 2 then return true end
			end
		end
	end
	return false
end
local culled: { [Model]: { [Instance]: any } } = {}
local function showBody(m: Model)
	local saved = culled[m]
	if not saved then return end
	culled[m] = nil
	for d, was in saved do
		if d.Parent then
			if d:IsA("BasePart") or d:IsA("Decal") then (d :: any).LocalTransparencyModifier = was
			else (d :: any).Enabled = was end
		end
	end
end
local function hideBody(m: Model)
	if culled[m] then return end
	local saved: { [Instance]: any } = {}
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") or d:IsA("Decal") then
			saved[d] = (d :: any).LocalTransparencyModifier; (d :: any).LocalTransparencyModifier = 1
		elseif d:IsA("BillboardGui") or d:IsA("Highlight") or d:IsA("Beam") or d:IsA("Trail") then
			saved[d] = (d :: any).Enabled; (d :: any).Enabled = false
		end
	end
	culled[m] = saved
end
local function bodies(): { Model }
	local out: { Model } = {}
	for _, p in Players:GetPlayers() do
		if p ~= me and p.Character then table.insert(out, p.Character) end
	end
	local d = workspace:FindFirstChild("Dummies")
	if d then for _, m in d:GetChildren() do if m:IsA("Model") then table.insert(out, m) end end end
	for _, m in workspace:GetChildren() do -- (bots and zombies made at the top level)
		if m:IsA("Model") and m ~= me.Character and m:FindFirstChildOfClass("Humanoid") and not Players:GetPlayerFromCharacter(m) then table.insert(out, m) end
	end
	return out
end
local cullT = 0
RunService.Heartbeat:Connect(function()
	local now = os.clock()
	if now - cullT < 0.1 then return end
	cullT = now
	local cam = workspace.CurrentCamera
	local ch = me.Character
	local hum = ch and ch:FindFirstChildOfClass("Humanoid")
	local focus = if ch then focusOf(ch) else nil
	local third = focus ~= nil and hum ~= nil and (S.on or (cam.CameraType == Enum.CameraType.Custom and cam.CameraSubject == hum
		and (cam.CFrame.Position - (focus :: Vector3)).Magnitude > 2.5))
	local round = me:GetAttribute("Zone") == "match" or me:GetAttribute("Hunt") == "round" or me:GetAttribute("ZmOn") == true
	if not (third and round) or not ch or not focus then
		for m in culled do showBody(m) end
		return
	end
	local eye = underCeiling(ch, focus :: Vector3)
	local seen: { [Model]: boolean } = {}
	for _, m in bodies() do
		seen[m] = true
		if inSight(eye, m) then showBody(m) else hideBody(m) end
	end
	for m in culled do if not seen[m] or not m.Parent then showBody(m) end end
end)
