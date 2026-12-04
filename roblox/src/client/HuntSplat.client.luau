--!strict
-- HOUSE HUNT's hit marks on every screen (4 Dec 2026; server/HuntSplat picks the spots: a cluster under a survivor at
-- each hit, single tiles behind a wounded one). Pink pixel tiles in the pink cube break-up's language: square,
-- flat-shaded, a slight glow, no gloss, no drips, no puddle shapes. Each cluster sits on a grid of SPLAT.tile studs,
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
local COL = SP.color or Color3.fromRGB(255, 176, 204)
local DARK = SP.dark or Color3.fromRGB(236, 140, 178)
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
local SHADES: { Color3 } = SP.shades or { Color3.fromRGB(255, 176, 204), Color3.fromRGB(236, 140, 178),
	Color3.fromRGB(212, 96, 150), Color3.fromRGB(170, 52, 108) }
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

local function clearAll()
	for _, t in live do free(t) end
	table.clear(live)
end

Remote.OnClientEvent:Connect(function(op: string, a: any)
	if op == "splat" and type(a) == "table" and typeof(a.at) == "Vector3" then
		cluster(a.at, math.clamp(tonumber(a.n) or 1, 1, 30), tonumber(a.seed) or 1, a.trail == true)
	elseif op == "splatgrow" and type(a) == "table" and typeof(a.at) == "Vector3" and type(a.id) == "number" then
		grow(a.id, a.at, tonumber(a.step) or 1, tonumber(a.seed) or 1)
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
