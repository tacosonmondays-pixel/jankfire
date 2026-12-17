--!strict
-- HOLDOUT's traps, points and FIGHT BACK weapons (26 Nov 2026; roblox/docs/HUNT.md section 5). The owner: "Hiders can
-- also buy traps like a bear trap, some sort of spray, a taser, etc.. ... If you hide for 2ish minutes you will be given
-- a chance to fight back, you'll have the chance to find and search for weapons around the house like a kitchen knife
-- golf club etc!"
--   points: HuntConfig.POINTS (a start, a trickle while alive in the hunt, more for hits and trap catches); player
--     attribute HuntPoints
--   traps: bought with points from the trap menu (client: G), two carried (attribute HuntItems "id:uses,id:uses"),
--     used with 1 / 2; the two you put down (BEAR TRAP, MARBLES) are held first and placed with a click where their ghost
--     stands (17 Dec: shared/HuntPlace). BEAR TRAP (set on the floor, springs on the gunman), PEPPER SPRAY (a cone: his view goes white),
--     TASER (one shot: StunUntil, the game's own stun), SMOKE BOMB (a cloud), MARBLES (a spill: the game's own slip),
--     DECOY (footsteps walking away from it)
--   FIGHT BACK: the map's search spots open (hold F); a find goes in your right hand (attribute HuntWeapon) and your
--     punch swings it (HuntMoves asks weaponOf)
-- Nothing here hurts anyone but the gunman, and only in the hunt (Fight.allow, HuntRound).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local CollectionService = game:GetService("CollectionService")

local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
local SH = HC.SHOP -- (29 Nov: up here, before buildTables and HuntItems.lobby use it: further down it was a nil global to them, and the lobby's tables failed with the shop on)
local Fight = require(script.Parent:WaitForChild("Fight")) :: any
local HuntWounds = require(script.Parent:WaitForChild("HuntWounds")) :: any -- (10 Dec: the bleeding a bandage or a medkit stops)
local HuntPlace = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntPlace")) :: any -- (17 Dec: where a placed item lands, the same sums as the holder's ghost)
local Remotes = ReplicatedStorage:WaitForChild("JankfireRemotes")
local Remote = Remotes:WaitForChild("Hunt") :: RemoteEvent
local SlipR = Remotes:FindFirstChild("Slip") :: RemoteEvent?
local PTS = HC.POINTS
-- (a Studio test bot, HuntBots: a table { f, Character } that acts through the same calls a player's remote does)
local function fOf(p: any): any return if type(p) == "table" then p.f else Fight.byPlayer[p] end

local HuntItems = {}
local TRAP: { [string]: any } = {}
for _, t in HC.TRAPS do TRAP[t.id] = t end

type St = { points: number, items: { { id: string, uses: number, plus: boolean? } }, weapon: string?, nextAlive: number, prop: Model?,
	hold: { slot: number, prop: Model?, hidden: { [BasePart]: number } }?, picked: string?, healing: { untilT: number, rate: number }?, applying: { untilT: number, heal: number }?, disguise: { part: BasePart, saved: { [Instance]: number }, dist: any, breakSpeed: number? }?, nextUse: number?, flash: Model?, itemCd: number? }
local st: { [Player]: St } = {}
local world: { any } = {} -- (the live traps in the map: bear traps, spills, decoys, clouds)
local spots: { BasePart } = {}
local G: any = nil

local Sounds = ReplicatedStorage:FindFirstChild("JankfireSounds")
local function sfx(name: string, at: BasePart, vol: number?)
	local s = Sounds and Sounds:FindFirstChild(name)
	if not (s and s:IsA("Sound")) then return end
	local c = s:Clone()
	c.RollOffMode = Enum.RollOffMode.InverseTapered; c.RollOffMinDistance = 8; c.RollOffMaxDistance = 90
	if vol then c.Volume *= vol end
	c.Parent = at
	c:Play()
	task.delay(math.max(1.5, c.TimeLength + 0.3), function() c:Destroy() end)
end
local function part(props: { [string]: any }, parent: Instance?): Part
	local p = Instance.new("Part")
	p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.CastShadow = false
	p.Material = Enum.Material.SmoothPlastic; p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
	for k, v in props do (p :: any)[k] = v end
	if parent then p.Parent = parent end
	return p
end

-- (28 Nov, the vehicles session's items kit, tools/roblox/hunt_items2.py, in the intro kit with the hiT_ table pieces:
-- hiH_<id> held at the avatar's scale (origin = the closed fist's middle, the handle along +Y, the item pointing -Z);
-- hiP_beartrap / hiP_beartrap_shut on the floor) a kit model by name, nil when the kit lacks it (the plain parts stay)
local function kitModel(name: string): Instance?
	local kit = ReplicatedStorage:FindFirstChild(HC.INTRO and HC.INTRO.kit or "")
	return kit and kit:FindFirstChild(name)
end
-- a kit piece's parts placed at `cf` (their kit frame = the piece's origin), anchored and out of every query
local function placeKit(src: Instance, cf: CFrame, name: string): Model
	local m = Instance.new("Model"); m.Name = name
	local c = src:Clone()
	for _, d in c:GetDescendants() do
		if d:IsA("BasePart") then
			d.CFrame = cf * d.CFrame
			d.Anchored = true; d.CanCollide = false; d.CanQuery = false; d.CanTouch = false
		end
	end
	for _, k in c:GetChildren() do k.Parent = m end
	c:Destroy()
	return m
end

local function publish(p: Player)
	local s = st[p]
	if not s then
		for _, a in { "HuntPoints", "HuntItems", "HuntWeapon", "HuntPicked", "HuntProp", "HuntItemCd" } do p:SetAttribute(a, nil) end
		return
	end
	p:SetAttribute("HuntPoints", s.points)
	local parts = {}
	for _, it in s.items do table.insert(parts, it.id .. ":" .. it.uses .. (if it.plus then "+" else "")) end
	p:SetAttribute("HuntItems", table.concat(parts, ","))
	p:SetAttribute("HuntItemCd", s.itemCd) -- (3 Dec: the shared item cooldown's end, server time: the hotbar's sweep)
	p:SetAttribute("HuntWeapon", s.weapon)
	p:SetAttribute("HuntPicked", s.picked)
	p:SetAttribute("HuntProp", if s.disguise then true else nil)
end
function HuntItems.score(p: Player, n: number)
	local s = st[p]
	if not s then return end
	s.points += n
	publish(p)
end

-- ------------------------------------------------------------------ the gunman (whoever the round says)
local function gunmanOf(): any
	return G and G.gunman
end
local function gunRoot(): BasePart?
	local m = gunmanOf()
	return m and m.alive and m.f.alive and Fight.root(m.f) or nil
end
-- (29 Nov) the quest "Catch the hunter with a trap, taser or shove" (Quests.bump)
local Quests: any = nil
local function quest(p: Player, stat: string)
	if Quests == nil then
		local m = script.Parent:FindFirstChild("Quests")
		local ok, q = pcall(function() return if m then require(m) else nil end)
		Quests = if ok and q then q else false
	end
	if Quests and Quests.bump then pcall(Quests.bump, p, stat, 1) end
end
local function caught(by: Player, dmg: number?, kind: string?)
	local m = gunmanOf()
	if not m then return end
	local bf = fOf(by)
	if dmg and dmg > 0 and bf then Fight.hurt(m.f, dmg, bf, "trap", false, nil) end
	HuntItems.score(by, PTS.trap)
	if kind == "beartrap" or kind == "taser" then quest(by, "huntcatch") end
end
local function stun(secs: number)
	local m = gunmanOf()
	if not m then return end
	local model = Fight.model(m.f)
	local hum = model and model:FindFirstChildOfClass("Humanoid")
	local until_ = workspace:GetServerTimeNow() + secs
	if m.p then m.p:SetAttribute("StunUntil", until_) end
	if hum then hum:SetAttribute("StunUntil", until_) end
	if not m.p and model then model:SetAttribute("StunUntil", until_) end
end
local function sees(from: Vector3, to: Vector3, ignore: { Instance }): boolean
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignore
	local hit = workspace:Raycast(from, to - from, params)
	if not hit then return true end
	local m = gunmanOf()
	local model = m and Fight.model(m.f)
	return model ~= nil and hit.Instance:IsDescendantOf(model)
end

-- ------------------------------------------------------------------ the traps
local function floorAt(p: Vector3, ignore: { Instance }): Vector3?
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignore
	local hit = workspace:Raycast(p + Vector3.new(0, 2, 0), Vector3.new(0, -9, 0), params)
	return if hit then hit.Position else nil
end
local USE: { [string]: (Player, BasePart, Vector3, any) -> boolean } = {}
-- the items you put down (HuntConfig.PLACE): spot = HuntPlace.check's answer
local PLACE: { [string]: (Player, any, any) -> () } = {}
local function placed(m: Model, id: string, at: Vector3) -- (HuntPlace: nothing else goes on top of it)
	m:SetAttribute("PlaceId", id); m:SetAttribute("PlaceAt", at)
	CollectionService:AddTag(m, HuntPlace.TAG)
end
PLACE.beartrap = function(p, spot, T)
	local at = spot.at :: Vector3
	local f: Model, base: BasePart
	local jaws = {}
	local kitCF: CFrame? = nil
	local setSrc = kitModel("hiP_beartrap")
	if setSrc then
		-- (the remodel's trap, set, as its ghost stood; hiP_beartrap_shut takes its place when it bites)
		kitCF = spot.cf
		f = placeKit(setSrc, kitCF :: CFrame, "BearTrap")
		base = f:FindFirstChildWhichIsA("BasePart", true) :: BasePart
	else
		f = Instance.new("Model"); f.Name = "BearTrap"
		base = part({ Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.3, 2.6, 2.6), Color = Color3.fromRGB(70, 72, 76),
			CFrame = CFrame.new(at + Vector3.new(0, 0.15, 0)) * CFrame.Angles(0, 0, math.pi / 2) }, f)
		for s = -1, 1, 2 do
			local j = part({ Size = Vector3.new(2.4, 0.25, 0.9), Color = Color3.fromRGB(96, 98, 102),
				CFrame = CFrame.new(at + Vector3.new(0, 0.3, s * 0.8)) * CFrame.Angles(s * math.rad(60), 0, 0) }, f)
			table.insert(jaws, { j = j, s = s })
		end
	end
	placed(f, "beartrap", at)
	f.Parent = G.map
	table.insert(world, { kind = "beartrap", by = p, at = at, model = f, armT = os.clock() + T.arm, jaws = jaws, T = T, kitCF = kitCF })
	sfx("marble", base, 0.6)
end
PLACE.marbles = function(p, spot, T)
	local at = spot.at :: Vector3
	local f = Instance.new("Model"); f.Name = "Marbles"
	local first: Part? = nil
	for k, v in spot.balls do
		local b = part({ Shape = Enum.PartType.Ball, Size = Vector3.new(0.45, 0.45, 0.45), Color = HC.PLACE.ballColors[(k - 1) % #HC.PLACE.ballColors + 1],
			CFrame = CFrame.new(v) }, f)
		first = first or b
	end
	placed(f, "marbles", at)
	f.Parent = G.map
	table.insert(world, { kind = "marbles", by = p, at = at, model = f, untilT = os.clock() + T.time, T = T, next = 0, scored = false })
	if first then sfx("marble", first, 0.9) end
end
USE.spray = function(p, root, look, T)
	local eye = root.Position + Vector3.new(0, 1.6, 0)
	Remote:FireAllClients("fx", "spray", eye, look)
	sfx("gas_hiss", root, 0.7)
	local g = gunRoot()
	if g then
		local d = g.Position - eye
		if d.Magnitude <= T.range and d.Unit:Dot(look.Unit) >= math.cos(math.rad(T.cone)) and sees(eye, g.Position, { p.Character :: any }) then
			local m = gunmanOf()
			if m and m.p then Remote:FireClient(m.p, "blind", T.blind) end
			caught(p, 0)
		end
	end
	return true
end
USE.taser = function(p, root, look, T)
	local eye = root.Position + Vector3.new(0, 1.6, 0)
	local g = gunRoot()
	local hitAt = eye + look.Unit * T.range
	if g then
		local d = g.Position - eye
		if d.Magnitude <= T.range and d.Unit:Dot(look.Unit) >= math.cos(math.rad(T.cone)) and sees(eye, g.Position, { p.Character :: any }) then
			hitAt = g.Position
			stun(T.stun)
			caught(p, 0, "taser")
			sfx("taser_arc", g, 1)
		end
	end
	Remote:FireAllClients("fx", "zap", eye, hitAt)
	sfx("taser_fire", root, 0.8)
	return true
end
USE.smoke = function(p, root, _look, T)
	local at = floorAt(root.Position, { p.Character :: any }) or root.Position
	Remote:FireAllClients("fx", "smoke", at, T.time, T.radius)
	sfx("skin_smoke_censer_cloud", root, 0.8)
	return true
end
USE.decoy = function(p, root, look, T)
	local at = floorAt(root.Position, { p.Character :: any }) or root.Position
	local flat = Vector3.new(look.X, 0, look.Z)
	flat = if flat.Magnitude > 1e-3 then flat.Unit else root.CFrame.LookVector
	local walker = part({ Size = Vector3.new(0.6, 0.6, 0.6), Transparency = 1, CFrame = CFrame.new(at + Vector3.new(0, 0.5, 0)) }, G.map)
	table.insert(world, { kind = "decoy", by = p, at = at, model = walker, dir = flat, untilT = os.clock() + T.time, next = 0 })
	return true
end

local function fighterOf(p: Player): any return fOf(p) end
local function heal(p: Player, amt: number)
	local f = fighterOf(p)
	if not f or not f.alive then return end
	local cap = f.maxHp or HC.ROUND.hiderHp
	f.hp = math.max(f.hp, math.min(cap, f.hp + amt))
	Fight.syncHp(f)
end
-- (10 Dec, the owner: "We need animations for bandage application") the apply clip on your body (every screen sees
-- it; yours in first person too: HuntWounds.client)
local function applyFx(p: Player, kind: string, secs: number)
	Remote:FireClient(p, "apply", kind, secs)
	-- (main, 10 Dec: the strip winding on, seen by everyone: HuntWounds.client)
	if kind == "bandage" then Remote:FireAllClients("wrap", p, secs) end
end
USE.bandage = function(p, root, _look, T)
	local s = st[p]
	if s and s.nextUse and os.clock() < s.nextUse then return false end
	if s and s.applying then return false end
	local secs = T.time or 1.6
	if s then
		s.nextUse = os.clock() + secs + 0.3
		-- (10 Dec) it takes its time to put on, then heals and stops the bleeding; a hit meanwhile spoils it
		s.applying = { untilT = os.clock() + secs, heal = T.heal }
	else
		heal(p, T.heal)
		HuntWounds.treat(p)
	end
	applyFx(p, "bandage", secs)
	sfx("hunt_cloth", root, 0.8)
	return true
end
USE.medkit = function(p, root, _look, T)
	local s = st[p]
	if not s then return false end
	local f = fighterOf(p)
	local cap = (f and f.maxHp) or HC.ROUND.hiderHp
	s.healing = { untilT = os.clock() + T.time, rate = cap / T.time }
	HuntWounds.treat(p) -- (10 Dec: the bleeding stops as it goes on)
	applyFx(p, "medkit", T.time)
	sfx("hunt_cloth", root, 1)
	return true
end
-- the prop gun (owner: "a special prop gun"): aim at a piece of furniture and become a copy of it, your body hidden;
-- moving fast, attacking, being hit or downed breaks it (HuntItems.unprop)
function HuntItems.unprop(p: Player)
	local s = st[p]
	local d = s and s.disguise
	if not d then return end
	s.disguise = nil
	for inst, v in d.saved do if inst.Parent then (inst :: any).Transparency = v end end
	local hum = p.Character and p.Character:FindFirstChildOfClass("Humanoid")
	if hum and d.dist then hum.DisplayDistanceType = d.dist end
	if d.part.Parent then d.part:Destroy() end
	local root = p.Character and p.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if root then Remote:FireAllClients("fx", "unprop", root.Position) end
	publish(p)
end
local function hideBody(p: Player, ch: Model, keep: Instance): { [Instance]: number }
	local saved: { [Instance]: number } = {}
	for _, d in ch:GetDescendants() do
		if (d:IsA("BasePart") or d:IsA("Decal")) and not d:IsDescendantOf(keep) then
			saved[d] = (d :: any).Transparency; (d :: any).Transparency = 1
		end
	end
	return saved
end
-- (3 Dec, the owner: "the prop gun turns you into a random pre selected prop from the given map!") each map's own
-- list (HuntConfig map def `props`: model names in the items kit, ReplicatedStorage[HC.INTRO.kit]); a use turns you into
-- a random one of them (never the one you already are), at its own size (never squashed), standing on your feet and
-- turned the way you look. No aiming. The old aim-and-copy below stays for a map with no list
local function propList(): { Model }
	local kit = ReplicatedStorage:FindFirstChild(HC.INTRO and HC.INTRO.kit or "")
	local names = G and G.def and G.def.props
	local out = {}
	if not (kit and names) then return out end
	for _, n in names do
		local m = kit:FindFirstChild(n)
		if m and m:IsA("Model") then table.insert(out, m) end
	end
	return out
end
-- (3 Dec, the owner: the disguise "snaps to the floor and faces a sensible way like the real copies ... and never spawns
-- inside furniture") where a prop of this size goes from where you stand: on the floor under you; its back to the
-- nearest wall within 4 studs (you step to it, the way every decoy stands: HuntDecoys, hunt_decoys.py), else turned to
-- the house's grid nearest your look; nil if anything solid (furniture, another prop) is in its place
local function propSpot(p: Player, root: BasePart, src: Model, yaw: number): CFrame?
	local ex: { Instance } = {}
	for _, pl in Players:GetPlayers() do if pl.Character then table.insert(ex, pl.Character) end end
	local q = RaycastParams.new(); q.FilterType = Enum.RaycastFilterType.Exclude; q.FilterDescendantsInstances = ex
	local down = workspace:Raycast(root.Position, Vector3.new(0, -12, 0), q)
	if not down then return nil end
	local floorY = down.Position.Y
	local _, e = src:GetBoundingBox()
	local depth, width = e.Z, e.X
	local pos = Vector3.new(root.Position.X, floorY, root.Position.Z)
	local face: Vector3? = nil
	local best = 4.0
	for _, dir in { Vector3.xAxis, -Vector3.xAxis, Vector3.zAxis, -Vector3.zAxis } do
		local hit = workspace:Raycast(pos + Vector3.new(0, 1.5, 0), dir * 4.0, q)
		if hit and hit.Distance < best and math.abs(hit.Normal.Y) < 0.3 then
			local n = Vector3.new(hit.Normal.X, 0, hit.Normal.Z)
			if n.Magnitude > 0.5 then
				best = hit.Distance
				face = n.Unit
				pos = Vector3.new(hit.Position.X, floorY, hit.Position.Z) + face * (depth / 2 + 0.15)
				-- (the other axis stays where you stood)
				if math.abs(face.X) > 0.5 then pos = Vector3.new(pos.X, floorY, root.Position.Z) else pos = Vector3.new(root.Position.X, floorY, pos.Z) end
			end
		end
	end
	local turn: number
	if face then
		turn = math.atan2(face.X, face.Z)                     -- (the prop's front, +z, out of the wall)
	else
		turn = math.floor((yaw + math.pi / 4) / (math.pi / 2)) * (math.pi / 2)
	end
	local cf = CFrame.new(pos) * CFrame.Angles(0, turn, 0)
	-- nothing solid where it stands (from just over the floor to its top), bodies aside
	local o = OverlapParams.new(); o.FilterType = Enum.RaycastFilterType.Exclude; o.FilterDescendantsInstances = ex
	local size = Vector3.new(math.max(0.4, width - 0.3), math.max(0.4, e.Y - 0.5), math.max(0.4, depth - 0.3))
	for _, b in workspace:GetPartBoundsInBox(cf * CFrame.new(0, 0.35 + size.Y / 2, 0), size, o) do
		if b.CanCollide then return nil end -- (furniture's own invisible hit boxes count: they're the furniture)
	end
	return cf
end
local function wearProp(p: Player, root: BasePart, hum: Humanoid, src: Model, yaw: number): boolean
	local spot = propSpot(p, root, src, yaw)
	if not spot then return false end
	HuntItems.unprop(p)
	-- (you step to the spot: the prop stands where the decoys would, your body inside it)
	local ch = p.Character :: Model
	local lift = hum.HipHeight + root.Size.Y / 2
	if (Vector3.new(spot.X, 0, spot.Z) - Vector3.new(root.Position.X, 0, root.Position.Z)).Magnitude > 0.05 then
		p:SetAttribute("TeleportT", os.clock())
		ch:PivotTo(CFrame.new(spot.Position + Vector3.new(0, lift, 0)) * (root.CFrame - root.CFrame.Position))
	end
	local m = src:Clone()
	m.Name = "HuntDisguise"
	m:SetAttribute("From", src.Name)
	-- (kit space: each piece stands on y 0 round its own origin) on the floor at the spot, turned like the decoys
	local at = spot
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			d.CFrame = at * d.CFrame
			d.Anchored = false; d.CanCollide = false; d.CanQuery = false; d.CanTouch = false; d.Massless = true
			local w = Instance.new("WeldConstraint"); w.Part0 = root; w.Part1 = d; w.Parent = d
		end
	end
	m.WorldPivot = at -- (its pivot where it stands: Studio v1738 read the kit's origin, 0)
	m.Parent = p.Character
	local s = st[p]
	local saved = hideBody(p, p.Character :: Model, m)
	if s then s.disguise = { part = m :: any, saved = saved, dist = hum.DisplayDistanceType } end
	hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	Remote:FireAllClients("fx", "prop", root.Position)
	sfx("hunt_pop", root, 1)
	publish(p)
	return true
end
USE.propgun = function(p, root, look, T)
	local ch = p.Character
	local hum = ch and ch:FindFirstChildOfClass("Humanoid")
	if not ch or not hum or not G then return false end
	local list = propList()
	if #list > 0 then
		local s = st[p]
		local was = s and s.disguise and s.disguise.part and s.disguise.part:GetAttribute("From")
		local pool = {}
		for _, m in list do if m.Name ~= was then table.insert(pool, m) end end
		if #pool == 0 then pool = list end
		local flat = Vector3.new(look.X, 0, look.Z)
		local yaw = if flat.Magnitude > 0.01 then math.atan2(-flat.X, -flat.Z) else 0
		-- (a random one that fits where you stand: the next if it doesn't, nothing if none does)
		for i = #pool, 2, -1 do local j = math.random(i); pool[i], pool[j] = pool[j], pool[i] end
		for _, src in pool do
			if wearProp(p, root, hum, src, yaw) then
				local s2 = st[p]
				if s2 and s2.disguise then s2.disguise.breakSpeed = T and T.breakSpeed or nil end -- (a + holds while you walk)
				return true
			end
		end
		return false
	end
	local eye = root.Position + Vector3.new(0, 1.6, 0)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local ignore: { Instance } = { ch }
	for _, m in G.members do local mm = Fight.model(m.f); if mm then table.insert(ignore, mm) end end
	params.FilterDescendantsInstances = ignore
	-- (THE HOUSE: its furniture shows as merged meshes over invisible hit boxes, Solid: aim through to the box and become
	-- the house kit's piece nearest its size; the harness found nothing to copy before)
	local solid = G.map:FindFirstChild("Solid")
	if solid then
		local sp = RaycastParams.new()
		sp.FilterType = Enum.RaycastFilterType.Include
		sp.FilterDescendantsInstances = { solid }
		local h2 = workspace:Raycast(eye, look.Unit * T.range, sp)
		local box = h2 and h2.Instance
		if box and box:IsA("BasePart") and HuntItems.propFromBox(p, root, hum, box) then return true end
	end
	local hit = workspace:Raycast(eye, look.Unit * T.range, params)
	local piece = hit and hit.Instance
	if not (piece and piece:IsA("BasePart") and piece:IsDescendantOf(G.map)) then return false end
	if piece:FindFirstAncestor("HuntPicks") or piece:FindFirstAncestor("HuntSearch") then return false end -- (not the tables)
	local sz = piece.Size
	local big = math.max(sz.X, sz.Y, sz.Z)
	if big > 14 or big < 0.8 or (sz.Y < 1.2 and sz.X * sz.Z > 60) then return false end -- (furniture: not a wall, a floor or a crumb)
	HuntItems.unprop(p)
	-- its height above its own floor, kept: it stands on your floor as it stood on its own
	local fp = RaycastParams.new(); fp.FilterType = Enum.RaycastFilterType.Exclude; fp.FilterDescendantsInstances = { piece, ch }
	local below = workspace:Raycast(piece.Position, Vector3.new(0, -12, 0), fp)
	local lift = if below then piece.Position.Y - below.Position.Y else sz.Y / 2
	local feet = root.Position.Y - (hum.HipHeight + root.Size.Y / 2)
	local c = piece:Clone()
	for _, k in c:GetChildren() do
		if not (k:IsA("SurfaceAppearance") or k:IsA("Decal") or k:IsA("Texture") or k:IsA("SpecialMesh")) then k:Destroy() end
	end
	c.Name = "HuntDisguise"; c.Anchored = false; c.CanCollide = false; c.CanQuery = false; c.CanTouch = false; c.Massless = true
	c.CFrame = (piece.CFrame - piece.Position) + Vector3.new(root.Position.X, feet + lift, root.Position.Z)
	local w = Instance.new("WeldConstraint"); w.Part0 = root; w.Part1 = c; w.Parent = c
	c.Parent = ch
	local saved: { [Instance]: number } = {}
	for _, d in ch:GetDescendants() do
		if d ~= c and (d:IsA("BasePart") or d:IsA("Decal")) and not d:IsDescendantOf(c) then
			saved[d] = (d :: any).Transparency; (d :: any).Transparency = 1
		end
	end
	local s = st[p]
	if s then s.disguise = { part = c, saved = saved, dist = hum.DisplayDistanceType } end
	hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	Remote:FireAllClients("fx", "prop", root.Position)
	sfx("hunt_pop", root, 1)
	return true
end
-- the house kit's furniture a hit box can become: the nearest by its sorted sizes, scaled to the box's height
local PROP_KIT = { "hiW_chair", "hiW_lamp", "hiW_armchair", "hiB_couch", "hiT_table", "hiW_cushion", "hiT_medkit" }
function HuntItems.propFromBox(p: Player, root: BasePart, hum: Humanoid, box: BasePart): boolean
	local sz = box.Size
	local big = math.max(sz.X, sz.Y, sz.Z)
	if big > 14 or big < 0.8 or (sz.Y < 1.2 and sz.X * sz.Z > 60) then return false end -- (furniture: not a wall or a floor)
	local kit = ReplicatedStorage:FindFirstChild(HC.INTRO and HC.INTRO.kit or "")
	if not kit then return false end
	local want = { sz.X, sz.Y, sz.Z }; table.sort(want)
	local best, bestScore = nil, math.huge
	for _, name in PROP_KIT do
		local src = kit:FindFirstChild(name)
		if src and src:IsA("Model") then
			local _, e = src:GetBoundingBox()
			local have = { e.X, e.Y, e.Z }; table.sort(have)
			local score = 0
			for i = 1, 3 do score += math.abs(math.log(math.max(0.1, have[i]) / math.max(0.1, want[i]))) end
			if score < bestScore then best, bestScore = src, score end
		end
	end
	if not best then return false end
	HuntItems.unprop(p)
	local m = (best :: Model):Clone()
	m.Name = "HuntDisguise"
	local _, e0 = m:GetBoundingBox()
	local k = math.clamp(sz.Y / math.max(0.2, e0.Y), 0.6, 1.6)
	local yaw = select(2, box.CFrame:ToEulerAnglesYXZ())
	local feet = root.Position.Y - (hum.HipHeight + root.Size.Y / 2)
	-- (kit space: each piece stands on y 0 round its own origin) scaled, turned like the box, its feet on yours
	local at = CFrame.new(root.Position.X, feet, root.Position.Z) * CFrame.Angles(0, yaw, 0)
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			local lc = d.CFrame
			d.Size *= k
			d.CFrame = at * (CFrame.new(lc.Position * k) * lc.Rotation)
			d.Anchored = false; d.CanCollide = false; d.CanQuery = false; d.CanTouch = false; d.Massless = true
			local w = Instance.new("WeldConstraint"); w.Part0 = root; w.Part1 = d; w.Parent = d
		end
	end
	m.Parent = p.Character
	local s = st[p]
	local ch = p.Character :: Model
	local saved = hideBody(p, ch, m)
	if s then s.disguise = { part = m :: any, saved = saved, dist = hum.DisplayDistanceType } end
	hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	Remote:FireAllClients("fx", "prop", root.Position)
	sfx("hunt_pop", root, 1)
	publish(p)
	return true
end
-- a hit on someone in disguise or healing breaks it
Fight.onHurt(function(v: any)
	if v and v.kind == "player" then
		local p = v.ref :: Player
		local s = st[p]
		if s then
			s.healing = nil
			if s.applying then s.applying = nil; Remote:FireClient(p, "apply", nil, 0); Remote:FireAllClients("wrap", p, nil) end -- (a bandage half on: spoilt)
			if s.disguise then HuntItems.unprop(p) end
		end
	end
end)

-- ------------------------------------------------------------------ search spots and the weapons
local OLD_C0 = CFrame.new(0, -0.55, 0) * CFrame.Angles(math.rad(90), 0, 0) -- (the plain weapons: the long axis, +Z, out of the fist)
-- (the items kit's held pieces, hunt-remodel-28nov.md: an R15's RightHand, or an R6's Right Arm 0.8 lower)
local KIT_C0_R15 = CFrame.Angles(math.rad(-90), 0, 0)
local KIT_C0_R6 = CFrame.new(0, -0.8, 0) * CFrame.Angles(math.rad(-90), 0, 0)
local function weld(prop: Model, hand: BasePart, c0: CFrame?)
	local grip = prop.PrimaryPart :: BasePart
	local off = c0 or OLD_C0
	prop:PivotTo(hand.CFrame * off)
	for _, d in prop:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = false; d.Massless = true; d.CanCollide = false; d.CanQuery = false; d.CanTouch = false
			if d ~= grip then local wc = Instance.new("WeldConstraint"); wc.Part0 = grip; wc.Part1 = d; wc.Parent = d end
		end
	end
	local w = Instance.new("Weld")
	w.Part0 = hand; w.Part1 = grip
	w.C0 = off
	w.Parent = grip
end
-- the kit's held piece for `id` (hiH_<id>) with an invisible Grip at its origin, and the C0 for this hand; nil without it
local function heldKit(id: string, hand: BasePart): (Model?, CFrame?)
	local src = kitModel("hiH_" .. id)
	if not src then return nil, nil end
	local m = Instance.new("Model"); m.Name = "HuntHeld"
	local c = src:Clone()
	for _, k in c:GetChildren() do k.Parent = m end
	c:Destroy()
	local grip = part({ Name = "Grip", Size = Vector3.new(0.2, 0.2, 0.2), Transparency = 1, CFrame = CFrame.identity }, m)
	m.PrimaryPart = grip
	return m, if hand.Name == "RightHand" then KIT_C0_R15 else KIT_C0_R6
end
-- a carried item in the hand for a moment while it's used (a weapon in that hand steps aside meanwhile)
local function flashHeld(p: Player, id: string, secs: number)
	local ch = p.Character
	local hand = ch and (ch:FindFirstChild("RightHand") or ch:FindFirstChild("Right Arm")) :: BasePart?
	if not hand then return end
	local m, c0 = heldKit(id, hand)
	if not m then return end
	local s = st[p]
	if s and s.flash and s.flash.Parent then s.flash:Destroy() end
	local hidden: { [BasePart]: number } = {}
	if s and s.prop then
		for _, d in s.prop:GetDescendants() do if d:IsA("BasePart") then hidden[d] = d.Transparency; d.Transparency = 1 end end
	end
	m.Parent = ch
	weld(m, hand, c0)
	if s then s.flash = m end
	task.delay(secs, function()
		if m.Parent then m:Destroy() end
		for d, v in hidden do if d.Parent then d.Transparency = v end end
	end)
end
local function makeProp(id: string): Model
	local m = Instance.new("Model"); m.Name = "HuntWeapon"
	local STEEL, DARK, WOOD = Color3.fromRGB(176, 182, 188), Color3.fromRGB(46, 44, 42), Color3.fromRGB(176, 136, 92)
	local function b(size: Vector3, off: CFrame, col: Color3, shape: Enum.PartType?): Part
		local p = part({ Size = size, Color = col, CFrame = off }, m)
		if shape then p.Shape = shape end
		return p
	end
	local grip: Part
	if id == "knife" then
		grip = b(Vector3.new(0.3, 0.3, 1.3), CFrame.new(0, 0, 0.3), DARK)
		b(Vector3.new(0.08, 0.5, 1.9), CFrame.new(0, 0.05, 1.9), STEEL)
	elseif id == "pan" then
		grip = b(Vector3.new(0.25, 0.25, 2.2), CFrame.new(0, 0, 0.6), DARK)
		b(Vector3.new(0.35, 2.4, 2.4), CFrame.new(0, 0, 2.9) * CFrame.Angles(0, 0, math.pi / 2), Color3.fromRGB(58, 60, 64), Enum.PartType.Cylinder)
	elseif id == "club" then
		grip = b(Vector3.new(0.22, 0.22, 1.4), CFrame.new(0, 0, 0.3), DARK)
		b(Vector3.new(0.14, 0.14, 3.6), CFrame.new(0, 0, 2.7), STEEL)
		b(Vector3.new(0.45, 0.7, 1.0), CFrame.new(0, -0.15, 4.6), STEEL)
	else
		grip = b(Vector3.new(0.28, 0.28, 1.4), CFrame.new(0, 0, 0.3), Color3.fromRGB(70, 60, 54))
		b(Vector3.new(0.45, 0.45, 1.4), CFrame.new(0, 0, 1.6), WOOD)
		b(Vector3.new(0.62, 0.62, 2.0), CFrame.new(0, 0, 3.2), WOOD)
	end
	m.PrimaryPart = grip
	return m
end
-- (17 Dec) an item you'll put down, in your hand till you place it or put it away: everyone sees it there (its ghost is
-- the holder's own, HuntPlacing.client). A weapon in that hand steps aside meanwhile
local function handful(): Model -- (the marbles have no held piece in the kit: a heap of them on the palm)
	local m = Instance.new("Model"); m.Name = "HuntHeld"
	local grip = part({ Name = "Grip", Size = Vector3.new(0.2, 0.2, 0.2), Transparency = 1, CFrame = CFrame.identity }, m)
	local cols = HC.PLACE.ballColors
	for k, v in { Vector3.new(-0.2, 0.4, -0.12), Vector3.new(0.2, 0.4, -0.12), Vector3.new(0, 0.4, 0.22), Vector3.new(0, 0.42, -0.42), Vector3.new(0, 0.72, -0.05) } do
		part({ Shape = Enum.PartType.Ball, Size = Vector3.new(0.4, 0.4, 0.4), Color = cols[(k - 1) % #cols + 1], CFrame = CFrame.new(v) }, m)
	end
	m.PrimaryPart = grip
	return m
end
local function putAway(p: Player)
	local s = st[p]
	local h = s and s.hold
	if not (s and h) then return end
	s.hold = nil
	if h.prop and h.prop.Parent then h.prop:Destroy() end
	for d, v in h.hidden do if d.Parent then d.Transparency = v end end
end
local function takeInHand(p: Player, slot: number, id: string)
	local s = st[p]
	if not s or (s.hold and s.hold.slot == slot) then return end
	putAway(p)
	local ch = p.Character
	local hand = ch and (ch:FindFirstChild("RightHand") or ch:FindFirstChild("Right Arm")) :: BasePart?
	local h = { slot = slot, prop = nil :: Model?, hidden = {} :: { [BasePart]: number } }
	s.hold = h
	if not hand then return end
	if s.flash and s.flash.Parent then s.flash:Destroy() end
	if s.prop then
		for _, d in s.prop:GetDescendants() do if d:IsA("BasePart") and d.Transparency < 1 then h.hidden[d] = d.Transparency; d.Transparency = 1 end end
	end
	local m, c0 = heldKit(id, hand)
	if not m then m, c0 = handful(), (if hand.Name == "RightHand" then KIT_C0_R15 else KIT_C0_R6) end
	local prop = m :: Model
	prop.Parent = ch
	weld(prop, hand, c0)
	h.prop = prop
end
local function equip(p: Player, id: string)
	local s = st[p]
	if not s then return end
	putAway(p)
	if s.prop then s.prop:Destroy(); s.prop = nil end
	s.weapon = id
	local ch = p.Character
	local hand = ch and (ch:FindFirstChild("RightHand") or ch:FindFirstChild("Right Arm")) :: BasePart?
	if hand then
		local kitProp, c0 = heldKit(id, hand) -- (the remodel's bat; the other weapons stay plain parts)
		local prop = kitProp or makeProp(id)
		prop.Name = "HuntWeapon"
		prop.Parent = ch
		weld(prop, hand, c0)
		s.prop = prop
	end
	publish(p)
end
function HuntItems.weaponOf(p: Player): any
	local s = st[p]
	return if s and s.weapon then HC.WEAPONS[s.weapon] else nil
end

local function makeSpots(g: any)
	spots = {}
	local def = g.def
	local folder = Instance.new("Folder"); folder.Name = "HuntSearch"; folder.Parent = g.map
	for _, sp in (def.search or {}) do
		local at = (g.origin * CFrame.new(sp[1], sp[2], sp[3])).Position
		local pt = part({ Size = Vector3.new(2, 2, 2), Transparency = 1, CFrame = CFrame.new(at) }, folder)
		pt:SetAttribute("Holds", sp[4])
		local pr = Instance.new("ProximityPrompt")
		pr.ActionText = "SEARCH"; pr.ObjectText = ""; pr.HoldDuration = HC.WEAPONS.search
		pr.KeyboardKeyCode = Enum.KeyCode.F; pr.GamepadKeyCode = Enum.KeyCode.ButtonX
		pr.MaxActivationDistance = 8; pr.RequiresLineOfSight = false; pr.Enabled = false
		pr.Parent = pt
		pr.Triggered:Connect(function(who: Player)
			if not G or not G.fightOn or pt:GetAttribute("Searched") then return end
			local m = G.byF[Fight.byPlayer[who]]
			if not m or m.role ~= "hider" or not m.alive then return end
			pt:SetAttribute("Searched", true)
			pr.Enabled = false
			local holds = pt:GetAttribute("Holds")
			if type(holds) == "string" and holds ~= "" and HC.WEAPONS[holds] then
				equip(who, holds)
				Remote:FireClient(who, "found", holds)
			else
				Remote:FireClient(who, "found", "")
			end
		end)
		table.insert(spots, pt)
	end
end

-- ------------------------------------------------------------------ the item tables (owner, 27 Nov)
function HuntItems.tableCF(def: any, origin: CFrame): CFrame
	local T = def.tables
	if not T and def.hiders and def.hiders[1] then local h = def.hiders[1]; T = { h[1], h[2], h[3], 0 } end
	T = T or { 0, 0, 0, 0 }
	return origin * CFrame.new(T[1], T[2], T[3]) * CFrame.Angles(0, math.rad(T[4] or 0), 0)
end
local PICK: { [string]: any } = {}
for _, it in (HC.PICKS and HC.PICKS.items or {}) do PICK[it.id] = it end
local pickPrompts: { ProximityPrompt } = {}
-- the items laid on the tables: plain chunky shapes in the house's quiet colours, no text
local function itemModel(id: string): Model
	local m = Instance.new("Model"); m.Name = "Pick_" .. id
	local function b(size: Vector3, cf: CFrame, col: Color3, shape: Enum.PartType?): Part
		local p = part({ Size = size, Color = col, CFrame = cf, CanCollide = false }, m)
		if shape then p.Shape = shape end
		return p
	end
	local cyl = Enum.PartType.Cylinder
	if id == "bandage" then
		for k = -1, 1 do b(Vector3.new(0.7, 0.9, 0.9), CFrame.new(k * 0.85, 0.45, 0) * CFrame.Angles(0, 0, 0), Color3.fromRGB(232, 226, 210), cyl) end
	elseif id == "bat" then
		b(Vector3.new(3.6, 0.42, 0.42), CFrame.new(0.2, 0.21, 0) * CFrame.Angles(0, math.rad(20), 0), Color3.fromRGB(176, 136, 92), cyl)
		b(Vector3.new(1.2, 0.26, 0.26), CFrame.new(-1.9, 0.14, -0.55) * CFrame.Angles(0, math.rad(20), 0), Color3.fromRGB(70, 60, 54), cyl)
	elseif id == "spray" then
		b(Vector3.new(1.5, 0.6, 0.6), CFrame.new(0, 0.75, 0) * CFrame.Angles(0, 0, math.pi / 2), Color3.fromRGB(196, 92, 58), cyl)
		b(Vector3.new(0.35, 0.4, 0.4), CFrame.new(0, 1.65, 0) * CFrame.Angles(0, 0, math.pi / 2), Color3.fromRGB(46, 44, 42), cyl)
	elseif id == "beartrap" then
		b(Vector3.new(0.25, 2.2, 2.2), CFrame.new(0, 0.12, 0) * CFrame.Angles(0, 0, math.pi / 2), Color3.fromRGB(70, 72, 76), cyl)
		for sgn = -1, 1, 2 do b(Vector3.new(2.0, 0.22, 0.7), CFrame.new(0, 0.3, sgn * 0.65) * CFrame.Angles(sgn * math.rad(55), 0, 0), Color3.fromRGB(96, 98, 102)) end
	elseif id == "medkit" then
		b(Vector3.new(1.8, 1.0, 1.3), CFrame.new(0, 0.5, 0), Color3.fromRGB(226, 228, 222))
		b(Vector3.new(1.84, 0.3, 1.34), CFrame.new(0, 0.5, 0), Color3.fromRGB(92, 148, 112))
		b(Vector3.new(0.8, 0.18, 0.2), CFrame.new(0, 1.1, 0), Color3.fromRGB(46, 44, 42))
	elseif id == "taser" then
		b(Vector3.new(1.1, 0.5, 0.36), CFrame.new(0, 0.55, 0), Color3.fromRGB(214, 186, 70))
		b(Vector3.new(0.3, 0.5, 0.38), CFrame.new(0.68, 0.55, 0), Color3.fromRGB(46, 44, 42))
		b(Vector3.new(0.34, 0.6, 0.3), CFrame.new(-0.3, 0.15, 0), Color3.fromRGB(46, 44, 42))
	else -- (the prop gun: a chunky toy-like blaster)
		b(Vector3.new(1.5, 0.55, 0.45), CFrame.new(0, 0.6, 0), Color3.fromRGB(86, 164, 166))
		b(Vector3.new(0.9, 0.3, 0.3), CFrame.new(1.1, 0.65, 0) * CFrame.Angles(0, 0, 0), Color3.fromRGB(60, 120, 124), cyl)
		b(Vector3.new(0.5, 0.5, 0.5), CFrame.new(-0.2, 1.0, 0), Color3.fromRGB(150, 120, 196), Enum.PartType.Ball)
		b(Vector3.new(0.34, 0.6, 0.3), CFrame.new(-0.45, 0.15, 0), Color3.fromRGB(46, 44, 42))
	end
	m.PrimaryPart = m:FindFirstChildWhichIsA("BasePart")
	return m
end
-- (29 Nov, the owner's live note of 27 Nov: "Outside the new items aren't there": the pick tables were only built for a
-- round's hide, in the round's own copy of the map) a padlock and price badge over a lobby table's item: icons, not words
local function lockBadge(at: BasePart, price: number)
	local bb = Instance.new("BillboardGui")
	bb.Name = "LockBadge"; bb.Size = UDim2.fromOffset(if price > 0 then 74 else 34, 34); bb.StudsOffset = Vector3.new(0, 1.9, 0)
	bb.LightInfluence = 0; bb.MaxDistance = 45; bb.AlwaysOnTop = false; bb.ResetOnSpawn = false
	local pill = Instance.new("Frame")
	pill.Size = UDim2.fromScale(1, 1); pill.BackgroundColor3 = Color3.fromRGB(16, 17, 21); pill.BackgroundTransparency = 0.18
	pill.BorderSizePixel = 0; pill.Parent = bb
	local c = Instance.new("UICorner"); c.CornerRadius = UDim.new(1, 0); c.Parent = pill
	local soft = Color3.fromRGB(226, 228, 232)
	-- the padlock, drawn: a body and a shackle ring (as the loadout's lock badge)
	local body = Instance.new("Frame")
	body.AnchorPoint = Vector2.new(0.5, 0); body.Position = UDim2.fromOffset(17, 15); body.Size = UDim2.fromOffset(14, 10)
	body.BackgroundColor3 = soft; body.BorderSizePixel = 0; body.Parent = pill
	local bc = Instance.new("UICorner"); bc.CornerRadius = UDim.new(0, 2); bc.Parent = body
	local shackle = Instance.new("Frame")
	shackle.AnchorPoint = Vector2.new(0.5, 1); shackle.Position = UDim2.fromOffset(17, 18); shackle.Size = UDim2.fromOffset(9, 10)
	shackle.BackgroundTransparency = 1; shackle.Parent = pill
	local sc = Instance.new("UICorner"); sc.CornerRadius = UDim.new(1, 0); sc.Parent = shackle
	local st = Instance.new("UIStroke"); st.Color = soft; st.Thickness = 2; st.Parent = shackle
	if price > 0 then
		local t = Instance.new("TextLabel")
		t.BackgroundTransparency = 1; t.Position = UDim2.fromOffset(30, 0); t.Size = UDim2.new(1, -36, 1, 0)
		t.Font = Enum.Font.GothamBold; t.TextSize = 16; t.TextColor3 = Color3.fromRGB(240, 206, 112)
		t.Text = ("$%d"):format(price); t.TextXAlignment = Enum.TextXAlignment.Center; t.Parent = pill
	end
	bb.Parent = at
end
-- the pick tables at T into folder: live = a round's hide (TAKE), else the lobby's (shown, locked till a round's hide)
-- (17 Dec 2026, the owner: "the tables are there just invisible") each drawn table carries its own hit box. The house had one
-- 46-stud box for the whole row baked in, so every round, which has no tables since 29 Nov, kept an invisible wall there
local function tableBox(at: CFrame, ts: number, into: Instance)
	local b = part({ Name = "TableBox", Size = Vector3.new(10, 3.58, 4.4) * ts, Transparency = 1, CanCollide = true, CanQuery = true,
		CFrame = at * CFrame.new(0, 1.79 * ts, 0) }, into)
	b:SetAttribute("Mat", "furniture")
end
local function buildTables(T: CFrame, folder: Instance, live: boolean)
	-- (the house kit's chunky table and items: hunt_intro_models.py's hiT_ pieces in the intro kit; else plain parts)
	local kit = ReplicatedStorage:FindFirstChild(HC.INTRO and HC.INTRO.kit or "")
	local function kitPiece(name: string, at: CFrame, sc: number?): Model?
		local src = kit and kit:FindFirstChild(name)
		if not src then return nil end
		local k = sc or 1
		local m = src:Clone() :: Model
		for _, d in m:GetDescendants() do
			if d:IsA("BasePart") then
				local lc = d.CFrame
				d.Size *= k
				d.CFrame = at * (CFrame.new(lc.Position * k) * lc.Rotation)
				d.Anchored = true
			end
		end
		m.Parent = folder
		return m
	end
	-- (main on v1545: "the items are tiny dark lumps along a long plank") four short tables, two big things on each
	local P = HC.PICKS
	local TS, IS = P.tableScale or 0.7, P.itemScale or 1.6
	local items = P.items
	local nT = math.ceil(#items / 2)
	local gap = 10 * TS + (P.gap or 2.6)
	local top = 3.6 * TS
	for k = 1, nT do
		local at = T * CFrame.new((k - (nT + 1) / 2) * gap, 0, 0)
		local km = kitPiece("hiT_table", at, TS)
		if km then
			km.Name = "PickTable" .. k
			tableBox(at, TS, folder)
		else
			top = 3.0
			part({ Size = Vector3.new(7, 0.6, 3.4), CFrame = at * CFrame.new(0, 2.7, 0), Color = Color3.fromRGB(150, 128, 104), CanCollide = true }, folder).Name = "PickTable" .. k
			for _, lx in { -3.0, 3.0 } do for _, lz in { -1.3, 1.3 } do
				part({ Size = Vector3.new(0.5, 2.4, 0.5), CFrame = at * CFrame.new(lx, 1.2, lz), Color = Color3.fromRGB(96, 90, 84), CanCollide = true }, folder)
			end end
		end
	end
	for i, it in items do
		local k = math.ceil(i / 2)
		local onTable = if i % 2 == 1 and i == #items then 0 else (if i % 2 == 1 then -1 else 1)
		local x = (k - (nT + 1) / 2) * gap + onTable * 10 * TS * 0.24
		local at = T * CFrame.new(x, top + 0.05, 0.2) * CFrame.Angles(0, math.rad(it.yaw or 0), 0)
		if not kitPiece("hiT_" .. it.id, at, IS * (it.scale or 1)) then
			local m = itemModel(it.id)
			m:ScaleTo(IS * (it.scale or 1))
			m:PivotTo(at)
			m.Parent = folder
		end
		local pt = part({ Size = Vector3.new(2.6, 2.6, 2.6), Transparency = 1, CFrame = at * CFrame.new(0, 1.3, 0) }, folder)
		pt.Name = "Pick_" .. it.id
		if not live then
			local own = HC.shopOn() and SH.items[it.id] or nil
			lockBadge(pt, if HC.shopOn() then 0 else (it.price or 0))
			pt:SetAttribute("HuntItem", it.id)
			if HC.PICKS.preMatch then
				-- (29 Nov, the owner: "med kit bear trap etc should all be purchasable from before the match not after!")
				-- the table's prompt opens the HOUSE HUNT loadout on that item (client/HuntLoadout); the pick is made there
				local lp = Instance.new("ProximityPrompt")
				lp.ActionText = "LOADOUT"; lp.ObjectText = it.name; lp.HoldDuration = 0
				lp.KeyboardKeyCode = Enum.KeyCode.F; lp.GamepadKeyCode = Enum.KeyCode.ButtonX
				lp.MaxActivationDistance = 7; lp.RequiresLineOfSight = false
				lp.Exclusivity = Enum.ProximityPromptExclusivity.OnePerButton
				lp:SetAttribute("HuntLoadout", it.id)
				lp.Parent = pt
				continue
			end
			if own then
				-- (shop-gui, 29 Nov: buy straight from the lobby) F owns the item, R its "+" (HuntClient sends them on to
				-- shop-gui's ShopBuy; each client hides what it owns)
				local plusPr = Instance.new("ProximityPrompt")
				plusPr.ActionText = "OWN +"; plusPr.ObjectText = it.name .. "+"; plusPr.HoldDuration = 0
				plusPr.KeyboardKeyCode = Enum.KeyCode.R; plusPr.GamepadKeyCode = Enum.KeyCode.ButtonY
				plusPr.MaxActivationDistance = 7; plusPr.RequiresLineOfSight = false
				plusPr.Exclusivity = Enum.ProximityPromptExclusivity.AlwaysShow; plusPr.UIOffset = Vector2.new(0, 64)
				plusPr:SetAttribute("HuntBuy", own .. "_plus")
				plusPr.Parent = pt
			end
			local lp = Instance.new("ProximityPrompt")
			lp.ActionText = if own then "OWN" else "IN THE HIDE"; lp.ObjectText = it.name; lp.HoldDuration = 0
			if own then lp:SetAttribute("HuntBuy", own); lp.Exclusivity = Enum.ProximityPromptExclusivity.AlwaysShow end
			lp.KeyboardKeyCode = Enum.KeyCode.F; lp.GamepadKeyCode = Enum.KeyCode.ButtonX
			lp.MaxActivationDistance = 7; lp.RequiresLineOfSight = false
			lp.Exclusivity = Enum.ProximityPromptExclusivity.OnePerButton
			lp.Parent = pt
			continue
		end
		pt:SetAttribute("HuntItem", it.id) -- (29 Nov: each client badges its own price / owned over it, HuntClient)
		local pr = Instance.new("ProximityPrompt")
		pr.ActionText = if it.price > 0 and not HC.shopOn() then ("TAKE  $%d"):format(it.price) else "TAKE"
		pr.ObjectText = it.name; pr.HoldDuration = 0.25
		pr.KeyboardKeyCode = Enum.KeyCode.F; pr.GamepadKeyCode = Enum.KeyCode.ButtonX
		pr.MaxActivationDistance = 7; pr.RequiresLineOfSight = false
		pr.Exclusivity = Enum.ProximityPromptExclusivity.OnePerButton
		pr:SetAttribute("HuntPick", it.id); pr:SetAttribute("Live", true)
		CollectionService:AddTag(pr, "HuntPick") -- (HuntClient hides it once you have taken one)
		pr.Parent = pt
		pr.Triggered:Connect(function(who: Player) HuntItems.pick(who, it.id) end)
		table.insert(pickPrompts, pr)
	end
end
local function makeTables(g: any)
	pickPrompts = {}
	if not (HC.PICKS and HC.PICKS.on) then return end
	local folder = Instance.new("Folder"); folder.Name = "HuntPicks"; folder.Parent = g.map
	buildTables(HuntItems.tableCF(g.def, g.origin), folder, true)
end
-- THE HOUSE lobby's copy of the house map's pick tables, where a round lays them (its `tables` spot), locked: in the
-- house's Hunt folder, so a round's copy of the house (strip "Hunt") never carries it
function HuntItems.lobby(house: Model): string
	if not (HC.PICKS and HC.PICKS.on) then return "picks off" end
	local hf = house:FindFirstChild("Hunt")
	if not hf then return "no Hunt folder" end
	local def
	for _, d in HC.MAPS or {} do if d.source == house.Name then def = d end end
	if not def or not def.tables then return "no tables spot" end
	local old = hf:FindFirstChild("LobbyPicks")
	if old then old:Destroy() end
	local folder = Instance.new("Folder"); folder.Name = "LobbyPicks"
	local T = HuntItems.tableCF(def, house:GetPivot())
	buildTables(T, folder, false)
	-- (29 Nov, the owner's unlocks) the moves table, one more short table at the row's end: PUSH, SUPER PUSH, PUNCH, each
	-- owned or not for each player (HuntClient's badges), F to own
	if HC.shopOn() then
		local P = HC.PICKS
		local TS = P.tableScale or 0.7
		local nT = math.ceil(#P.items / 2)
		local gap = 10 * TS + (P.gap or 2.6)
		local at = T * CFrame.new((nT + 1 - (nT + 1) / 2) * gap, 0, 0)
		local kit = ReplicatedStorage:FindFirstChild(HC.INTRO and HC.INTRO.kit or "")
		local src = kit and kit:FindFirstChild("hiT_table")
		if src then
			local m = placeKit(src, at, "MovesTable")
			for _, d in m:GetDescendants() do if d:IsA("BasePart") then d.Size *= TS; d.CFrame = at * (CFrame.new(at:ToObjectSpace(d.CFrame).Position * TS) * at:ToObjectSpace(d.CFrame).Rotation) end end
			m.Parent = folder
			tableBox(at, TS, folder)
		end
		local ids = { SH.moves.push, SH.moves.super, SH.moves.punch }
		for k, mid in ids do
			local mp = part({ Size = Vector3.new(2.2, 2.2, 2.2), Transparency = 1, CFrame = at * CFrame.new((k - 2) * 2.3, 3.6 * TS + 1.2, 0) }, folder)
			mp.Name = "Move_" .. mid
			mp:SetAttribute("HuntOwnId", mid)
			local nb = Instance.new("BillboardGui")
			nb.Name = "MoveName"; nb.Size = UDim2.fromOffset(120, 26); nb.StudsOffset = Vector3.new(0, 0.4, 0); nb.LightInfluence = 0
			nb.MaxDistance = 45; nb.ResetOnSpawn = false
			local t = Instance.new("TextLabel")
			t.BackgroundTransparency = 1; t.Size = UDim2.fromScale(1, 1); t.Font = Enum.Font.GothamBlack; t.TextSize = 15
			t.TextColor3 = Color3.fromRGB(236, 238, 242); t.TextStrokeTransparency = 0.6; t.Text = SH.moveNames[mid] or mid; t.Parent = nb
			nb.Parent = mp
			local pr = Instance.new("ProximityPrompt")
			pr.ActionText = if HC.PICKS.preMatch then "LOADOUT" else "OWN"; pr.ObjectText = SH.moveNames[mid] or mid; pr.HoldDuration = 0
			if HC.PICKS.preMatch then pr:SetAttribute("HuntLoadout", "moves") end
			pr.KeyboardKeyCode = Enum.KeyCode.F; pr.GamepadKeyCode = Enum.KeyCode.ButtonX
			pr.MaxActivationDistance = 6; pr.RequiresLineOfSight = false
			pr.Exclusivity = Enum.ProximityPromptExclusivity.OnePerButton
			if not HC.PICKS.preMatch then pr:SetAttribute("HuntBuy", mid) end
			pr.Parent = mp
		end
	end
	folder.Parent = hf
	return ("lobby pick tables: %d items"):format(#HC.PICKS.items)
end
-- ------------------------------------------------------------------ owning (HC.SHOP: shop-gui's Purchases ledger)
local Purch: any = nil
local testOwn: { [Player]: { [string]: boolean } } = {} -- (Studio tests: JankHuntTest "own")
-- does p own the unlock id for good (a base item counts when its "+" is owned)? true for everything while SHOP is off
function HuntItems.owns(p: Player, id: string): boolean
	if not HC.shopOn() then return true end
	local t = testOwn[p]
	if t then
		if t[id] ~= nil then return t[id] end
		if t[id .. "_plus"] then return true end
	end
	if Purch == nil then
		local m = script.Parent:FindFirstChild("Purchases")
		local ok, q = pcall(function() return if m then require(m) else nil end)
		Purch = if ok and q then q else false
	end
	if Purch and Purch.huntOwns then
		local ok, r = pcall(Purch.huntOwns, p, id)
		return ok and r == true
	end
	return false
end
-- (Studio tests) give (true), take (false) or forget the test's word on (nil) an unlock for p; the client's HuntOwn too
function HuntItems.testOwn(p: Player, id: string, v: boolean?): string
	testOwn[p] = testOwn[p] or {}
	testOwn[p][id] = v
	local list = {}
	for k, on in testOwn[p] do if on then table.insert(list, k) end end
	table.sort(list)
	p:SetAttribute("HuntOwn", if #list > 0 then table.concat(list, ",") else nil)
	return ("%s %s: %s"):format(id, tostring(v), if #list > 0 then table.concat(list, ",") else "none")
end
local Quests2: any = nil
local function spendCoins(p: Player, n: number, why: string, key: string): (boolean, string?)
	if Quests2 == nil then
		local m = script.Parent:FindFirstChild("Quests")
		local ok, q = pcall(function() return if m then require(m) else nil end)
		Quests2 = if ok and q then q else false
	end
	if not (Quests2 and Quests2.spendBrass) then return false, "the wallet isn't open" end
	local ok, a, b = pcall(Quests2.spendBrass, p, n, why, key)
	if not ok then return false, tostring(a) end
	return a == true, b
end

-- (29 Nov, the HOUSE HUNT loadout) each player's item for the next round, chosen in the lobby (client/HuntLoadout):
-- kept for the next ones too; given when a round starts, a paid one you don't own charged then (refunded if the round
-- stops before its hunt); nothing chosen, bandages
-- (3 Dec, the owner: "select MULTIPLE items to bring") up to HuntConfig.PICKS.most of them: a pick toggles in or out
-- (the oldest goes when it's full); the player's attribute HuntChoice lists them, "id,id"
-- (3 Dec, the owner: "you can bring in as many of the items that you purchased into house hunt!") every item you own
-- for good comes along each round (a tap in the loadout leaves one out: HuntSkip); the FREE picks (bandages, the bat,
-- the spray, the bear trap) keep a cap, HuntConfig.PICKS.freeMost; a paid one you don't own is rented for the round
-- (its coins at the start), as many as you can pay for. HuntChoice lists the free and rented picks, "id,id"
local choice: { [Player]: { string } } = {}
local skip: { [Player]: { [string]: boolean } } = {}
local function isFree(id: string): boolean return not (SH.items and SH.items[id]) end
local function ownsItem(p: Player, id: string): boolean
	local own = SH.items and SH.items[id]
	return own ~= nil and HC.shopOn() and HuntItems.owns(p, own)
end
local function publishChoice(p: Player)
	local list = choice[p] or {}
	p:SetAttribute("HuntChoice", if #list > 0 then table.concat(list, ",") else nil)
	local sk = {}
	for id, v in (skip[p] or {}) do if v then table.insert(sk, id) end end
	table.sort(sk)
	p:SetAttribute("HuntSkip", if #sk > 0 then table.concat(sk, ",") else nil)
end
function HuntItems.setLoadout(p: Player, id: any): boolean
	if type(id) ~= "string" or not PICK[id] then return false end
	if ownsItem(p, id) then
		-- (owned: in by default; a tap leaves it out, another brings it back)
		skip[p] = skip[p] or {}
		skip[p][id] = not skip[p][id] or nil
		publishChoice(p)
		return true
	end
	local list = choice[p] or {}
	local at = table.find(list, id)
	if at then
		table.remove(list, at)
	else
		table.insert(list, id)
		if isFree(id) then
			-- (the free cap: the oldest free pick goes)
			local frees = 0
			for _, x in list do if isFree(x) then frees += 1 end end
			while frees > (HC.PICKS.freeMost or 2) do
				for i, x in list do if isFree(x) then table.remove(list, i); frees -= 1; break end end
			end
		end
	end
	choice[p] = list
	publishChoice(p)
	return true
end
-- the round's kit for p: every owned item not left out, then the free and rented picks
local function kitOf(p: Player): { string }
	local out = {}
	for _, it in (HC.PICKS and HC.PICKS.items or {}) do
		if ownsItem(p, it.id) and not (skip[p] and skip[p][it.id]) then table.insert(out, it.id) end
	end
	for _, id in (choice[p] or {}) do if not table.find(out, id) then table.insert(out, id) end end
	return out
end
Players.PlayerRemoving:Connect(function(p: Player) choice[p] = nil; skip[p] = nil end)
-- (Studio tests) forget p's pick this round, so a test can take every one in one hide
function HuntItems.testRepick(p: Player): string
	local s = st[p]
	if not s then return "no state" end
	s.picked = nil
	return "repick ok"
end
-- take one (the hide only; once a round; the paid ones from the round's cash)
function HuntItems.pick(p: Player, id: string): string
	local g = G
	local s = st[p]
	local it = PICK[id]
	if not g or not s or not it then return "no" end
	if g.phase ~= "hide" then return "closed" end
	local m = g.byF[fOf(p)]
	if not m or m.role ~= "hider" or not m.alive then return "no" end
	if s.picked then return "taken" end
	local own = HC.shopOn() and SH.items[id] or nil
	local plus = false
	if own then
		-- (owner, 29 Nov) owned for good: free every round, the "+" if that's owned; else its coins this round (Shop.MONEY.hunt perRound)
		plus = HuntItems.owns(p, own .. "_plus")
		if not HuntItems.owns(p, own) then
			local Shop = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("Shop")) :: any
			local row = Shop.huntPrice and Shop.huntPrice(own)
			local cost = row and tonumber(row.perRound)
			if not cost or cost <= 0 then return "not for sale" end
			g.key = g.key or (game.JobId .. ":" .. tostring(os.clock()))
			-- (3 Dec: one charge per item: with two picks a shared key made the second one "already" paid)
			local ok, why = spendCoins(p, cost, "hunt pick " .. id, ("huntpick:%s:%d:%s"):format(g.key, p.UserId, id))
			if not ok then return if why == "already" then "taken" else "coins" end
			s.spent = (s.spent or 0) + cost
		end
	else
		if s.points < (it.price or 0) then return "cash" end
		s.points -= (it.price or 0)
	end
	s.picked = id
	if it.weapon then
		equip(p, it.weapon)
	else
		local T = TRAP[id]
		local up = plus and SH.plus[id] or nil
		table.insert(s.items, 1, { id = id, uses = (up and up.uses) or (T and T.uses) or 1, plus = if plus then true else nil })
		while #s.items > PTS.carry do table.remove(s.items) end
	end
	publish(p)
	local ch = p.Character
	local root = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
	if root then sfx("hunt_pop", root, 0.6) end
	return "ok"
end
function HuntItems.onHunt(g: any)
	g.hunted = true
	for _, pr in pickPrompts do pr:SetAttribute("Live", false); pr.Enabled = false end
end

-- ------------------------------------------------------------------ the round's calls (HuntRound)
function HuntItems.onStart(g: any)
	G = g
	world = {}
	for _, m in g.members do
		if m.p and m.role == "hider" then
			st[m.p] = { points = PTS.start, items = {}, weapon = nil, nextAlive = 0, prop = nil }
			publish(m.p)
		end
	end
	makeSpots(g)
	if HC.PICKS.preMatch then
		-- (29 Nov) each survivor gets the item they chose in the lobby (bandages if none, or if its coins aren't there)
		for _, m in g.members do
			if m.p and m.role == "hider" then
				local list = kitOf(m.p)
				local got = 0
				for _, want in list do
					local s = st[m.p]
					if s then s.picked = nil end -- (one pick a round for the tables; the loadout gives each chosen one)
					if HuntItems.pick(m.p, want) == "ok" then got += 1 end
				end
				if got == 0 then
					local s = st[m.p]
					if s then s.picked = nil end
					HuntItems.pick(m.p, "bandage")
				end
			end
		end
	else
		makeTables(g)
	end
end
-- (Studio: a test bot gets a survivor's purse and slots, HuntBots)
function HuntItems.addBot(b: any)
	st[b] = { points = PTS.start, items = {}, weapon = nil, nextAlive = 0, prop = nil }
	publish(b)
end
function HuntItems.onFightBack(_g: any)
	for _, pt in spots do
		local pr = pt:FindFirstChildOfClass("ProximityPrompt")
		if pr and not pt:GetAttribute("Searched") then pr.Enabled = true end
	end
end
function HuntItems.onEnd(g: any)
	-- (a round stopped before its hunt: the coins spent on picks back)
	if g and not g.hunted then
		for p, s in st do
			if typeof(p) == "Instance" and s.spent and s.spent > 0 then
				if Quests2 == nil then
					local m = script.Parent:FindFirstChild("Quests")
					local ok, q = pcall(function() return if m then require(m) else nil end)
					Quests2 = if ok and q then q else false
				end
				if Quests2 and Quests2.grant then pcall(Quests2.grant, p, s.spent, "hunt pick refund", ("huntrefund:%s:%d"):format(tostring(g.key), p.UserId)) end
			end
		end
	end
	for p, s in st do
		putAway(p)
		if s.disguise then HuntItems.unprop(p) end
		if s.prop then s.prop:Destroy() end
		st[p] = nil
		publish(p)
	end
	pickPrompts = {}
	world = {}; spots = {}; G = nil
end
function HuntItems.tick(g: any, dt: number)
	local t = os.clock()
	-- points for staying alive in the hunt
	if g.phase == "hunt" then
		for _, m in g.members do
			local s = m.p and st[m.p]
			if s and m.alive and t >= s.nextAlive then
				if s.nextAlive > 0 then s.points += PTS.alive; publish(m.p) end
				s.nextAlive = t + PTS.every
			end
		end
	end
	for p, s in st do
		if s.healing then
			if t >= s.healing.untilT then s.healing = nil
			else heal(p, s.healing.rate * dt) end
		end
		if s.applying and t >= s.applying.untilT then -- (10 Dec: the bandage is on)
			local a = s.applying
			s.applying = nil
			heal(p, a.heal)
			HuntWounds.treat(p)
		end
		if s.disguise then
			local root = p.Character and p.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
			local v = root and root.AssemblyLinearVelocity
			local T = TRAP.propgun
			if not root or not s.disguise.part.Parent or (v and Vector3.new(v.X, 0, v.Z).Magnitude > (s.disguise.breakSpeed or T.breakSpeed)) then HuntItems.unprop(p) end
		end
	end
	local g0 = gunRoot()
	for i = #world, 1, -1 do
		local w = world[i]
		if w.kind == "beartrap" then
			if not w.sprung and t >= w.armT and g0 and (Vector3.new(g0.Position.X, 0, g0.Position.Z) - Vector3.new(w.at.X, 0, w.at.Z)).Magnitude <= w.T.reach
				and math.abs(g0.Position.Y - 2.9 - w.at.Y) < 3 then
				w.sprung = true
				for _, j in w.jaws do TweenService:Create(j.j, TweenInfo.new(0.08), { CFrame = CFrame.new(w.at + Vector3.new(0, 0.6, j.s * 0.25)) * CFrame.Angles(j.s * math.rad(10), 0, 0) }):Play() end
				local shutSrc = w.kitCF and kitModel("hiP_beartrap_shut")
				if shutSrc then -- (the kit's trap: the sprung piece in its place)
					local nm = placeKit(shutSrc, w.kitCF, "BearTrap")
					nm.Parent = w.model.Parent
					w.model:Destroy(); w.model = nm
				end
				stun(w.T.hold)
				caught(w.by, w.T.dmg, "beartrap")
				sfx("ropesnap", w.model.PrimaryPart or w.model:FindFirstChildWhichIsA("BasePart") :: BasePart, 1.2)
				task.delay(w.T.hold + 0.5, function() if w.model.Parent then w.model:Destroy() end end)
				table.remove(world, i)
			end
		elseif w.kind == "marbles" then
			if t >= w.untilT then w.model:Destroy(); table.remove(world, i); continue end
			if g0 and t >= w.next and (Vector3.new(g0.Position.X, 0, g0.Position.Z) - Vector3.new(w.at.X, 0, w.at.Z)).Magnitude <= w.T.radius
				and math.abs(g0.Position.Y - 2.9 - w.at.Y) < 3 then
				w.next = t + 2.0
				local m = gunmanOf()
				if m and m.p and SlipR then SlipR:FireClient(m.p, "marbles") end
				if not w.scored then w.scored = true; caught(w.by, 0) end
			end
		elseif w.kind == "decoy" then
			if t >= w.untilT then w.model:Destroy(); table.remove(world, i); continue end
			-- it walks away from where it was dropped, a stride every 0.42 s, a step sound each stride
			w.model.CFrame += w.dir * 2.4 * math.min(dt, 0.25) / 0.42
			if t >= w.next then
				w.next = t + 0.42
				sfx("step_hard", w.model, 1.1)
			end
		end
	end
end

-- ------------------------------------------------------------------ the client's asks
-- an owned "+" is the same item with the upgrade's numbers over its own
local function numbersOf(it: any): any
	local T = TRAP[it.id]
	local up = it.plus and SH.plus[it.id] or nil
	if not (up and T) then return T end
	local merged = table.clone(T)
	for k, v in up do merged[k] = v end
	return merged
end
-- ("buy", id) the trap menu; ("use", slot, look) an item that works at once; ("hold", slot | nil) one you put down, into
-- your hand or away again (nothing spent); ("place", slot, cf) down where its ghost stands: cf = the spot and the turn,
-- worked out again here
function HuntItems.handle(p: Player, op: string, a: any, b: any): boolean
	if op == "loadout" then HuntItems.setLoadout(p, a); return true end
	if op ~= "buy" and op ~= "use" and op ~= "hold" and op ~= "place" then return false end
	local g = G
	local s = st[p]
	if op == "hold" and a == nil then putAway(p); return true end
	if not g or not s or (g.phase ~= "hunt" and not (op ~= "buy" and g.phase == "hide")) then return true end
	local m = g.byF[fOf(p)]
	if not m or not m.alive or m.role ~= "hider" then return true end
	if op == "buy" then
		local T = TRAP[a]
		local carried = 0
		for _, it in s.items do if it.uses > 0 then carried += 1 end end
		if not T or T.shop == false or s.points < T.cost or carried >= PTS.carry then return true end
		s.points -= T.cost
		table.insert(s.items, { id = T.id, uses = T.uses or 1 })
		publish(p)
		return true
	end
	local slot = tonumber(a)
	local it = slot and s.items[slot]
	if not slot or not it or it.uses <= 0 then return true end -- (used: greyed on the hotbar till the next round)
	local goesDown = PLACE[it.id] ~= nil
	if op == "hold" then
		if goesDown then HuntItems.unprop(p); takeInHand(p, slot, it.id) else putAway(p) end
		return true
	end
	if op == "place" and not goesDown then return true end
	local function refused(why: string) -- (the ghost stays in your hands; the screen shows it red)
		if typeof(p) == "Instance" then Remote:FireClient(p, "noplace", why) end
	end
	if s.itemCd and workspace:GetServerTimeNow() < s.itemCd then -- (the shared item cooldown)
		if op == "place" then refused("cooldown") end
		return true
	end
	local ch = p.Character
	local root = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then return true end
	local T = numbersOf(it)
	if goesDown then
		local spot: any
		if op == "place" then
			if typeof(b) ~= "CFrame" or not (b.Position.Magnitude < 1e5) then return true end
			local _, y = b:ToOrientation()
			spot = HuntPlace.check(it.id, b.Position, if y == y then y else 0, root, HC.PLACE.slack)
		else -- ("use" of one: a test bot, the Studio hook; where a look ahead would put it)
			local look = if typeof(b) == "Vector3" and b.Magnitude > 0.1 then b else root.CFrame.LookVector
			local eye = root.Position + Vector3.new(0, 1.6, 0)
			spot = HuntPlace.aim(it.id, root, CFrame.lookAt(eye, eye + Vector3.new(look.X, 0, look.Z)), math.atan2(-look.Z, look.X))
		end
		if not spot.ok then refused(tostring(spot.why)); return true end
		HuntItems.unprop(p)
		putAway(p)
		PLACE[it.id](p, spot, T)
	else
		local look = if typeof(b) == "Vector3" and b.Magnitude > 0.1 and b.Magnitude < 2 then b.Unit else root.CFrame.LookVector
		putAway(p)
		if it.id ~= "propgun" then HuntItems.unprop(p) end -- (using anything else breaks a disguise)
		local fn = USE[it.id]
		if not fn or not fn(p, root, look, T) then return true end
		flashHeld(p, it.id, if (it.id == "medkit" or it.id == "bandage") and T and T.time then T.time else 0.9)
	end
	it.uses -= 1 -- (3 Dec: one use; it stays on the hotbar, greyed)
	s.itemCd = workspace:GetServerTimeNow() + (HC.ITEMCD or 3)
	publish(p)
	return true
end

Players.PlayerRemoving:Connect(function(p) local s = st[p]; if s and s.prop then s.prop:Destroy() end; st[p] = nil end)

return HuntItems
