--!strict
-- HOUSE HUNT's hit marks on every screen (4 Dec 2026; server/HuntSplat picks the spots: a cluster under a survivor at
-- each hit, single tiles behind a wounded one). Flat magenta pixel tiles (the owner's #FC00E0): square, flat-shaded,
-- no gloss, no puddle shapes, no volume. Each cluster sits on a grid of SPLAT.tile studs,
-- each tile checked onto the floor it lies on (none left hanging off a step or an edge), and fades out after
-- SPLAT.life s (a trail tile SPLAT.trailLife). Pooled parts, at most SPLAT.cap on screen (the oldest goes first, a
-- growing patch's last); no collisions, no queries, no shadows. Cleared at a round's end.
-- (4 Dec, the owner: "If you're bleeding out and standing still it stacks! And gets darker") "splatgrow" steps a patch:
-- a ragged ring of tiles at its edge on the grid (square-ish, never round), out to SPLAT.growRadius studs, and every
-- tile already there one shade darker (SPLAT.shades: the break-up's pink down to a deep raspberry, never red or
-- brown); it fades SPLAT.life s after its last step.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local RunService = game:GetService("RunService")

local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
local Remote = ReplicatedStorage:WaitForChild("JankfireRemotes"):WaitForChild("Hunt") :: RemoteEvent

local SP = HC.SPLAT or {}
local COL = SP.color or Color3.fromRGB(252, 0, 224)
local DARK = SP.dark or Color3.fromRGB(214, 0, 190)
local TILE = SP.tile or 0.4
local LIFE, TRAIL_LIFE = SP.life or 25, SP.trailLife or 20
local CAP = SP.cap or 150
local FADE = 2
-- (4 Dec, the owner: "Can the blood be a bit more transparent?") the floor shows through every tile; a patch's darker
-- shades a little less (SPLAT.seeShades), so a stack still reads deeper as it grows
local SEE = SP.see or 0.4
local SEE_SHADES: { number } = SP.seeShades or { 0.4, 0.34, 0.28, 0.22 }
local function seeOf(shade: number): number return SEE_SHADES[math.clamp(shade, 1, #SEE_SHADES)] or SEE end

local folder = Instance.new("Folder")
folder.Name = "HuntSplats"
folder.Parent = workspace

type Tile = { p: BasePart, born: number, life: number, fading: boolean, stack: number? }
local live: { Tile } = {}
local spare: { BasePart } = {}
local SHADES: { Color3 } = SP.shades or { Color3.fromRGB(252, 0, 224), Color3.fromRGB(214, 0, 190),
	Color3.fromRGB(176, 0, 156), Color3.fromRGB(138, 0, 122) }
local GROW_R = SP.growRadius or 3.5
-- (4 Dec, the Play test: on the 0.4 grid a full patch was 150 tiles, the whole cap: its middle was dropped for room
-- and each new trail tile pushed out the one before) a patch steps on a coarser grid, growCell tiles a side
local GCELL = TILE * (SP.growCell or 2)
local newestStack = 0
type Stack = { at: Vector3, cells: { [string]: { t: Tile, shade: number } }, ring: { { number } } }
local stacks: { [number]: Stack } = {}

local function newPart(): BasePart
	local p = table.remove(spare)
	if p then return p end
	local q = Instance.new("Part")
	q.Name = "Splat"; q.Anchored = true; q.CanCollide = false; q.CanQuery = false; q.CanTouch = false
	q.CastShadow = false; q.Material = (Enum.Material :: any)[SP.material or "SmoothPlastic"] or Enum.Material.SmoothPlastic; q.Reflectance = 0
	q.TopSurface = Enum.SurfaceType.Smooth; q.BottomSurface = Enum.SurfaceType.Smooth
	return q
end
local function free(t: Tile)
	t.p.Parent = nil
	table.insert(spare, t.p)
	t.p = nil :: any
end

local rp = RaycastParams.new()
rp.FilterType = Enum.RaycastFilterType.Exclude
rp.RespectCanCollide = true
rp.IgnoreWater = true
local function refilter()
	local skip: { Instance } = { folder }
	for _, pl in game:GetService("Players"):GetPlayers() do if pl.Character then table.insert(skip, pl.Character) end end
	rp.FilterDescendantsInstances = skip
end

local function place(at: Vector3, size: number, col: Color3, life: number, jitterY: number, see: number?): boolean
	-- on the floor right here (the same floor as the cluster's middle, give or take a rug)
	local hit = workspace:Raycast(at + Vector3.new(0, 0.6, 0), Vector3.new(0, -1.4, 0), rp)
	if not hit or hit.Normal.Y < 0.7 then return false end
	if #live >= CAP then
		-- the oldest hit or trail tile goes first (one at least a second old, so a fresh trail never eats itself), then
		-- the oldest of a patch that isn't the newest, then the oldest of all
		local now = os.clock()
		local k: number? = nil
		for i, t in live do if not t.stack and now - t.born > 1 then k = i; break end end
		if not k then for i, t in live do if t.stack and t.stack ~= newestStack then k = i; break end end end
		local old = table.remove(live, k or 1)
		if old then free(old) end
	end
	local p = newPart()
	p.Size = Vector3.new(size, 0.04, size)
	p.Color = col
	p.Transparency = see or SEE
	p.CFrame = CFrame.new(Vector3.new(at.X, hit.Position.Y + 0.025 + jitterY, at.Z))
	p.Parent = folder
	table.insert(live, { p = p, born = os.clock(), life = life, fading = false })
	return true
end

-- a patch growing under a still, wounded survivor: step 1 lays a small square, each step after darkens what's there a
-- shade and adds a ragged ring round its edge (each free neighbour of an edge tile, most of them), out to GROW_R
local function grow(id: number, at: Vector3, step: number, seed: number)
	refilter()
	local st = stacks[id]
	local rnd = Random.new(seed)
	local snap = function(v: number) return math.floor(v / GCELL + 0.5) * GCELL end
	local cx, cz = snap(at.X), snap(at.Z)
	if not st then
		st = { at = at, cells = {}, ring = {} }
		stacks[id] = st
	end
	newestStack = math.max(newestStack, id)
	local now = os.clock()
	for _, c in st.cells do
		c.shade = math.min(#SHADES, c.shade + 1)
		if c.t.p and c.t.p.Parent then c.t.p.Color = SHADES[c.shade]; c.t.born = now; c.t.fading = false; c.t.p.Transparency = seeOf(c.shade) end
	end
	local function add(gx: number, gz: number)
		local key = gx .. "," .. gz
		if st.cells[key] then return end
		if math.sqrt(gx * gx + gz * gz) * GCELL > GROW_R then return end
		if place(Vector3.new(cx + gx * GCELL, at.Y, cz + gz * GCELL), GCELL, SHADES[1], LIFE, ((gx + gz) % 4) * 0.004, seeOf(1)) then
			local t = live[#live]
			t.stack = id
			st.cells[key] = { t = t, shade = 1 }
		else
			st.cells[key] = { t = { p = nil :: any, born = now, life = 0, fading = true }, shade = 1 } -- (no floor there: never tried again)
		end
	end
	if step <= 1 or next(st.cells) == nil then
		for gx = -1, 1 do for gz = -1, 1 do if rnd:NextNumber() < 0.8 or (gx == 0 and gz == 0) then add(gx, gz) end end end
		return
	end
	local edge: { { number } } = {}
	for key in st.cells do
		local x, z = string.match(key, "^(-?%d+),(-?%d+)$")
		local gx, gz = tonumber(x) :: number, tonumber(z) :: number
		for _, d in { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } } do
			if not st.cells[(gx + d[1]) .. "," .. (gz + d[2])] then table.insert(edge, { gx + d[1], gz + d[2] }) end
		end
	end
	for _, e in edge do if rnd:NextNumber() < 0.62 then add(e[1], e[2]) end end
end

-- a cluster: n tiles on a grid round the spot, a few doubled (a 2x2 block), the middle filled first
local function cluster(at: Vector3, n: number, seed: number, trail: boolean)
	refilter()
	local rnd = Random.new(seed)
	local snap = function(v: number) return math.floor(v / TILE + 0.5) * TILE end
	local cx, cz = snap(at.X), snap(at.Z)
	if trail then
		place(Vector3.new(cx + rnd:NextNumber(-0.2, 0.2), at.Y, cz + rnd:NextNumber(-0.2, 0.2)), TILE * (if rnd:NextNumber() < 0.3 then 1.5 else 1), DARK, TRAIL_LIFE, 0, seeOf(2))
		return
	end
	local used: { [string]: boolean } = {}
	local placed, tries = 0, 0
	local radius = 1 + math.sqrt(n) * 0.9 -- (in grid cells)
	while placed < n and tries < n * 6 do
		tries += 1
		local a = rnd:NextNumber(0, math.pi * 2)
		local d = rnd:NextNumber() ^ 1.6 * radius -- (denser in the middle)
		local gx, gz = math.floor(math.cos(a) * d + 0.5), math.floor(math.sin(a) * d + 0.5)
		local key = gx .. "," .. gz
		if used[key] then continue end
		used[key] = true
		local big = rnd:NextNumber() < 0.25
		local size = if big then TILE * 2 else TILE
		local dark = rnd:NextNumber() < 0.35
		local col = if dark then DARK else COL
		-- (overlapping tiles sit a hair apart: no flicker between two at the same height)
		if place(Vector3.new(cx + gx * TILE, at.Y, cz + gz * TILE), size, col, LIFE, (placed % 4) * 0.004, seeOf(if dark then 2 else 1)) then placed += 1 end
	end
end

-- ------------------------------------------------------------------ the flat squares on the body
-- (4 Dec, the owner: "Instead of cubes I wanted 2D tiles like dripping off over time around the body if they're
-- bleeding. The cubes look like chunks of meat which I think will definitely flag") nothing with volume, nothing that
-- tumbles: every square here is a flat camera-facing square (a BillboardGui with one Frame, on an Attachment in the
-- Terrain), depth-tested so the body hides the ones on its far side, in the tiles' magenta.
--   * a body the server tags HuntBleed (a survivor under SPLAT.trailBelow): every SPLAT.drip.still s (.moving while it
--     moves) a few squares appear on its skin, most on the last hit's side, and slide down the body: off the torso most
--     run on down the hips and legs (SPLAT.drip.carry), then each drops, falls and lands as a floor tile.
--   * a hit: a tiny flicker of SPLAT.flick.min..max squares on the skin at the wound, gone in .life s
--   * the death break-up (Remote "shatter"): SPLAT.fall.n squares drop off the body and land as tiles
-- Pooled, at most SPLAT.flat.cap on screen, thinned by the settings' "gfx.particles" (a phone more).
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local UIS = game:GetService("UserInputService")
local me = Players.LocalPlayer
local DR = SP.drip or {}
local FL = SP.flick or {}
local FA = SP.fall or {}
local FCAP = (SP.flat and SP.flat.cap) or 60
local LIGHT = (SP.flat and SP.flat.light) or 0.8
local GRAV = DR.gravity or 70
local mrng = Random.new()

local SettingsMod: any = nil
local function particles(): number
	if SettingsMod == nil then
		local m = script.Parent:FindFirstChild("Settings")
		local ok, res = false, nil
		if m and m:IsA("ModuleScript") then ok, res = pcall(require, m) end
		SettingsMod = if ok and type(res) == "table" and type(res.get) == "function" then res else false
	end
	local k = 1
	if SettingsMod then
		local ok, v = pcall(SettingsMod.get, "gfx.particles")
		if ok and type(v) == "number" then k = math.clamp(v, 0.25, 1) end
	end
	if UIS.TouchEnabled and not UIS.KeyboardEnabled then k *= 0.6 end
	return k
end

type Gfx = { a: Attachment, g: BillboardGui, f: Frame }
type Sq = { gfx: Gfx, see: number, born: number, life: number?, -- (life: a flick's, it fades out over it)
	part: BasePart?, off: Vector3, n: Vector3, speed: number, -- (on the skin: the body part, the spot and the face, local)
	pos: Vector3, vel: Vector3, falling: boolean, size: number, col: Color3, src: Instance? } -- (src: the body it came off)
local squares: { Sq } = {}
local sqSpare: { Gfx } = {}
local function dropSq(q: Sq)
	q.gfx.a.Parent = nil
	table.insert(sqSpare, q.gfx)
end
local function newSq(size: number, col: Color3, see: number, at: Vector3): Sq
	if #squares >= FCAP then local old = table.remove(squares, 1); if old then dropSq(old) end end
	local gfx = table.remove(sqSpare)
	if not gfx then
		local a = Instance.new("Attachment"); a.Name = "HuntSquare"
		local g = Instance.new("BillboardGui"); g.LightInfluence = LIGHT; g.AlwaysOnTop = false; g.MaxDistance = 150
		local f = Instance.new("Frame"); f.BorderSizePixel = 0; f.Size = UDim2.fromScale(1, 1); f.Parent = g
		g.Adornee = a; g.Parent = a
		gfx = { a = a, g = g, f = f }
	end
	local G = gfx :: Gfx
	G.g.Size = UDim2.new(size, 0, size, 0) -- (a BillboardGui's scale is in studs)
	G.f.BackgroundColor3 = col
	G.f.BackgroundTransparency = see
	G.a.Position = at -- (the Terrain sits at the origin: Position is the world spot)
	G.a.Parent = workspace.Terrain
	local q: Sq = { gfx = G, see = see, born = os.clock(), off = Vector3.zero, n = Vector3.zero, speed = 0, pos = at,
		vel = Vector3.zero, falling = false, size = size, col = col }
	table.insert(squares, q)
	return q
end

-- the body's own visible parts (no root box, no hats or hair): where squares sit and what a hit ray lands on
local function skinOf(md: Instance): { BasePart }
	local list: { BasePart } = {}
	for _, c in md:GetChildren() do
		if c:IsA("BasePart") and c.Name ~= "HumanoidRootPart" and c.Transparency < 0.9 then table.insert(list, c) end
	end
	return list
end
local skinRay = RaycastParams.new()
skinRay.FilterType = Enum.RaycastFilterType.Include
-- a world normal on a part -> the part's box face it belongs to (a local axis), sideways faces only
local function faceOf(part: BasePart, nWorld: Vector3): Vector3
	local l = part.CFrame:VectorToObjectSpace(nWorld)
	if math.abs(l.X) >= math.abs(l.Z) then return Vector3.new(if l.X >= 0 then 1 else -1, 0, 0) end
	return Vector3.new(0, 0, if l.Z >= 0 then 1 else -1)
end
local function onFace(part: BasePart, n: Vector3, u: number, v: number): Vector3
	-- (u across the face, v up it, both -1..1; just outside the skin)
	local h = part.Size / 2
	if n.X ~= 0 then return Vector3.new(n.X * (h.X + 0.03), v * h.Y, u * h.Z) end
	return Vector3.new(u * h.X, v * h.Y, n.Z * (h.Z + 0.03))
end

-- the part under this one on an upright body, for a square running down it (nil: it drops off here). Left or right
-- by which half of the part it's on (a body's right is its local +X)
local BELOW = { UpperTorso = "LowerTorso", LeftUpperLeg = "LeftLowerLeg", RightUpperLeg = "RightLowerLeg",
	LeftLowerLeg = "LeftFoot", RightLowerLeg = "RightFoot" }
local function partBelow(part: BasePart, off: Vector3): BasePart?
	local md = part.Parent
	if not md or part.CFrame.UpVector.Y < 0.6 then return nil end
	local name = BELOW[part.Name]
	if part.Name == "LowerTorso" then name = if off.X < 0 then "LeftUpperLeg" else "RightUpperLeg"
	elseif part.Name == "Torso" then name = if off.X < 0 then "Left Leg" else "Right Leg" end
	local b = if name then md:FindFirstChild(name) else nil
	if b and b:IsA("BasePart") and b.Transparency < 0.9 and b.Position.Y < part.Position.Y then return b end
	return nil
end

-- the last hit on each bleeding body: its part, its face and how high up it (wounds[model])
type Wound = { part: BasePart, n: Vector3, v: number }
local wounds: { [Instance]: Wound } = {}

-- a hit: where it landed on the skin (a ray along the shot onto the body), a tiny flicker there, the wound kept
local function hitAt(md: Instance?, hit: Vector3, dir: Vector3, seed: number)
	local r = Random.new(seed + 17)
	local d = if dir.Magnitude > 0.05 then dir.Unit else Vector3.xAxis
	local spot, nW, part = hit, -d, nil :: BasePart?
	if md and md.Parent then
		skinRay.FilterDescendantsInstances = skinOf(md)
		local h = workspace:Raycast(hit - d * 4, d * 6, skinRay)
		if h and h.Instance:IsA("BasePart") then spot, nW, part = h.Position, h.Normal, h.Instance :: BasePart end
	end
	if md and part then
		local n = faceOf(part, nW)
		local lp = part.CFrame:PointToObjectSpace(spot)
		wounds[md] = { part = part, n = n, v = math.clamp(lp.Y / math.max(0.1, part.Size.Y / 2), -0.9, 0.9) }
	end
	local k = particles()
	local n = math.max(2, math.floor(r:NextInteger(FL.min or 3, FL.max or 6) * k + 0.5))
	local right = nW:Cross(Vector3.yAxis)
	right = if right.Magnitude > 0.05 then right.Unit else Vector3.xAxis
	local up = right:Cross(nW).Unit
	local sz = FL.size or { 0.12, 0.22 }
	for _ = 1, n do
		local sp = FL.spread or 0.3
		local at = spot + nW * 0.06 + right * r:NextNumber(-sp, sp) + up * r:NextNumber(-sp, sp)
		local q = newSq(r:NextNumber(sz[1], sz[2]), COL, FL.see or 0.15, at)
		q.life = FL.life or 0.3
		q.vel = nW * r:NextNumber(0.3, 0.8)
		q.falling = false
	end
end

-- a square on the skin: on the wound's face (woundSide of them) or any side of the torso, high on it
local function onSkin(md: Instance, w: Wound?)
	local part: BasePart?, n: Vector3, v: number
	if w and w.part.Parent == md and mrng:NextNumber() < (DR.woundSide or 0.7) then
		part, n, v = w.part, w.n, math.clamp(w.v + mrng:NextNumber(-0.3, 0.3), -0.8, 0.9)
	else
		part = (md:FindFirstChild("UpperTorso") or md:FindFirstChild("Torso")) :: BasePart?
		local faces = { Vector3.new(0, 0, -1), Vector3.new(0, 0, 1), Vector3.new(-1, 0, 0), Vector3.new(1, 0, 0) }
		n = faces[mrng:NextInteger(1, 4)]
		v = mrng:NextNumber(-0.1, 0.8)
	end
	if not part then return end
	local sz = DR.size or { 0.16, 0.24 }
	local q = newSq(mrng:NextNumber(sz[1], sz[2]), if mrng:NextNumber() < 0.7 then COL else DARK, DR.see or 0.15, part.Position)
	q.part, q.n, q.src = part, n, md
	q.off = onFace(part, n, mrng:NextNumber(-0.75, 0.75), v)
	local spd = DR.speed or { 0.35, 0.8 }
	q.speed = mrng:NextNumber(spd[1], spd[2])
end

-- the wounded: every so often a few squares on the skin (more while moving)
local dripNext: { [Instance]: number } = {}
local function drips(now: number)
	local seen: { [Instance]: boolean } = {}
	local cam = workspace.CurrentCamera
	refilter() -- (the falling squares' floor test skips every player's body)
	for _, md in CollectionService:GetTagged("HuntBleed") do
		seen[md] = true
		if not md:IsA("Model") or not md.Parent then continue end
		local due = dripNext[md]
		if not due then dripNext[md] = now + mrng:NextNumber(0.2, 0.6); continue end
		if now < due then continue end
		local root = md:FindFirstChild("HumanoidRootPart") :: BasePart?
		local vel = if root then root.AssemblyLinearVelocity else Vector3.zero
		local moving = Vector3.new(vel.X, 0, vel.Z).Magnitude > 4
		local gap = if moving then DR.moving or { 0.5, 0.9 } else DR.still or { 1, 1.6 }
		dripNext[md] = now + mrng:NextNumber(gap[1], gap[2])
		-- (your own chest in first person: they'd sit in front of your eyes)
		if md == me.Character and cam then
			local head = md:FindFirstChild("Head") :: BasePart?
			if head and (cam.CFrame.Position - head.Position).Magnitude < 2 then continue end
		end
		local nr = if moving then DR.nMoving or { 2, 3 } else DR.nStill or { 1, 2 }
		local n = math.max(1, math.floor(mrng:NextInteger(nr[1], nr[2]) * particles() + 0.5))
		for _ = 1, n do onSkin(md, wounds[md]) end
	end
	for md in dripNext do if not seen[md] then dripNext[md] = nil; wounds[md] = nil end end
end

-- the death break-up: a few squares drop off the body where it stood and land as tiles
local function fallOff(md: Instance?)
	if not (md and md:IsA("Model") and md.Parent) then return end
	local torso = (md:FindFirstChild("UpperTorso") or md:FindFirstChild("Torso") or md:FindFirstChild("HumanoidRootPart")) :: BasePart?
	if not torso then return end
	refilter()
	local n = math.max(3, math.floor((FA.n or 10) * particles() + 0.5))
	local sz = FA.size or { 0.16, 0.26 }
	for _ = 1, n do
		local at = (torso.CFrame * CFrame.new(mrng:NextNumber(-0.9, 0.9), mrng:NextNumber(-1.2, 0.6), mrng:NextNumber(-0.6, 0.6))).Position
		local q = newSq(mrng:NextNumber(sz[1], sz[2]), if mrng:NextNumber() < 0.6 then COL else DARK, DR.see or 0.15, at)
		q.falling, q.src = true, md
		q.vel = Vector3.new(mrng:NextNumber(-1.5, 1.5), mrng:NextNumber(-1, 1.5), mrng:NextNumber(-1.5, 1.5))
	end
end

-- every frame: a flick fades where it is; a square on the skin slides down its face (along the world's down, as the
-- face lies), and past the face's edge drops off; a falling one falls and, on a floor, becomes a tile there
local WORLD_DOWN = Vector3.new(0, -1, 0)
RunService.Heartbeat:Connect(function(dt: number)
	if #squares == 0 then return end
	dt = math.min(dt, 1 / 20)
	local now = os.clock()
	local i = 1
	while i <= #squares do
		local q = squares[i]
		local gone = false
		if q.life then
			local k = (now - q.born) / (q.life :: number)
			if k >= 1 then gone = true
			else
				q.pos += q.vel * dt
				q.gfx.f.BackgroundTransparency = q.see + (1 - q.see) * k * k
			end
		elseif not q.falling then
			local part = q.part
			if not (part and part.Parent) or now - q.born > 12 then gone = true
			else
				local dl = part.CFrame:VectorToObjectSpace(WORLD_DOWN)
				local t = dl - q.n * q.n:Dot(dl)
				if q.n:Dot(dl) > 0.6 then
					q.falling = true -- (a face looking at the floor: it drops at once)
				else
					if t.Magnitude < 0.25 then t = Vector3.new(0, -0.3, 0) end -- (a face looking up: it creeps down the body)
					q.off += t.Unit * q.speed * dt
					local h = part.Size / 2
					local out = math.abs(q.off.Y) > h.Y or (q.n.X ~= 0 and math.abs(q.off.Z) > h.Z) or (q.n.Z ~= 0 and math.abs(q.off.X) > h.X)
					q.pos = (part.CFrame * CFrame.new(q.off)).Position
					local below = if out and q.off.Y < -h.Y then partBelow(part, q.off) else nil
					if below and mrng:NextNumber() < (DR.carry or 0.75) then
						-- (onto the part below: the same side of it, at its top, and on down)
						local nW = part.CFrame:VectorToWorldSpace(q.n)
						local n2 = faceOf(below, nW)
						local l = below.CFrame:PointToObjectSpace(q.pos)
						local h2 = below.Size / 2
						local u = if n2.X ~= 0 then math.clamp(l.Z / h2.Z, -0.85, 0.85) else math.clamp(l.X / h2.X, -0.85, 0.85)
						q.part, q.n = below, n2
						q.off = onFace(below, n2, u, 0.97)
					elseif out then
						q.falling = true
						q.vel = part.AssemblyLinearVelocity * 0.4 + part.CFrame:VectorToWorldSpace(q.n) * 0.3
					end
				end
			end
		else
			local v = q.vel - Vector3.new(0, GRAV * dt, 0)
			local step = (q.vel + v) * (0.5 * dt)
			local hit = workspace:Raycast(q.pos, step, rp)
			if hit and q.src and hit.Instance:IsDescendantOf(q.src) then hit = nil end -- (never onto the body it came off)
			if hit and hit.Normal.Y > 0.7 then
				-- (landed: a floor tile there, over a patch's tiles so it never flickers with them)
				place(hit.Position, TILE * 0.75, q.col, TRAIL_LIFE, 0.016, seeOf(1))
				gone = true
			elseif hit then
				q.pos = hit.Position + hit.Normal * 0.05
				q.vel = Vector3.new(0, math.min(v.Y, 0), 0)
			else
				q.pos += step
				q.vel = v
			end
			if now - q.born > 14 then gone = true end
		end
		if gone then dropSq(q); table.remove(squares, i); continue end
		q.gfx.a.Position = q.pos
		i += 1
	end
end)

local function clearAll()
	for _, t in live do free(t) end
	table.clear(live)
	for _, q in squares do dropSq(q) end
	table.clear(squares)
	table.clear(dripNext)
	table.clear(wounds)
end

Remote.OnClientEvent:Connect(function(op: string, a: any)
	if op == "splat" and type(a) == "table" then
		if typeof(a.hit) == "Vector3" and typeof(a.dir) == "Vector3" then
			hitAt(if typeof(a.who) == "Instance" then a.who else nil, a.hit, a.dir, tonumber(a.seed) or 1)
		end
		if typeof(a.at) == "Vector3" then cluster(a.at, math.clamp(tonumber(a.n) or 1, 1, 30), tonumber(a.seed) or 1, a.trail == true) end
	elseif op == "splatgrow" and type(a) == "table" and typeof(a.at) == "Vector3" and type(a.id) == "number" then
		grow(a.id, a.at, tonumber(a.step) or 1, tonumber(a.seed) or 1)
	elseif op == "shatter" then
		fallOff(if typeof(a) == "Instance" then a else nil)
	elseif op == "results" then
		clearAll()
		table.clear(stacks)
	end
end)

-- the fades: each tile out over FADE s at the end of its life, then back to the pool
local nextT = 0
RunService.Heartbeat:Connect(function()
	local now = os.clock()
	if now < nextT then return end
	nextT = now + 0.25
	drips(now)
	local i = 1
	while i <= #live do
		local t = live[i]
		if not t.p.Parent then table.remove(live, i); continue end
		if not t.fading and now - t.born > t.life then
			t.fading = true
			TweenService:Create(t.p, TweenInfo.new(FADE), { Transparency = 1 }):Play()
		end
		if t.fading and now - t.born > t.life + FADE then
			free(t); table.remove(live, i); continue
		end
		i += 1
	end
end)
