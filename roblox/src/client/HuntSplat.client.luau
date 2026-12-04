--!strict
-- HOUSE HUNT's hit marks on every screen (4 Dec 2026; server/HuntSplat picks the spots: a cluster under a survivor at
-- each hit, single tiles behind a wounded one). Pink pixel tiles in the pink cube break-up's language: square,
-- flat-shaded, a slight glow, no gloss, no drips, no puddle shapes. Each cluster sits on a grid of SPLAT.tile studs,
-- each tile checked onto the floor it lies on (none left hanging off a step or an edge), and fades out after
-- SPLAT.life s (a trail tile SPLAT.trailLife). Pooled parts, at most SPLAT.cap on screen (the oldest goes first); no
-- collisions, no queries, no shadows. Cleared at a round's end.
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

local folder = Instance.new("Folder")
folder.Name = "HuntSplats"
folder.Parent = workspace

type Tile = { p: BasePart, born: number, life: number, fading: boolean }
local live: { Tile } = {}
local spare: { BasePart } = {}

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

local function place(at: Vector3, size: number, col: Color3, life: number, jitterY: number): boolean
	-- on the floor right here (the same floor as the cluster's middle, give or take a rug)
	local hit = workspace:Raycast(at + Vector3.new(0, 0.6, 0), Vector3.new(0, -1.4, 0), rp)
	if not hit or hit.Normal.Y < 0.7 then return false end
	if #live >= CAP then
		local old = table.remove(live, 1)
		if old then free(old) end
	end
	local p = newPart()
	p.Size = Vector3.new(size, 0.04, size)
	p.Color = col
	p.Transparency = 0
	p.CFrame = CFrame.new(Vector3.new(at.X, hit.Position.Y + 0.025 + jitterY, at.Z))
	p.Parent = folder
	table.insert(live, { p = p, born = os.clock(), life = life, fading = false })
	return true
end

-- a cluster: n tiles on a grid round the spot, a few doubled (a 2x2 block), the middle filled first
local function cluster(at: Vector3, n: number, seed: number, trail: boolean)
	refilter()
	local rnd = Random.new(seed)
	local snap = function(v: number) return math.floor(v / TILE + 0.5) * TILE end
	local cx, cz = snap(at.X), snap(at.Z)
	if trail then
		place(Vector3.new(cx + rnd:NextNumber(-0.2, 0.2), at.Y, cz + rnd:NextNumber(-0.2, 0.2)), TILE * (if rnd:NextNumber() < 0.3 then 1.5 else 1), DARK, TRAIL_LIFE, 0)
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
		local col = if rnd:NextNumber() < 0.35 then DARK else COL
		-- (overlapping tiles sit a hair apart: no flicker between two at the same height)
		if place(Vector3.new(cx + gx * TILE, at.Y, cz + gz * TILE), size, col, LIFE, (placed % 4) * 0.004) then placed += 1 end
	end
end

local function clearAll()
	for _, t in live do free(t) end
	table.clear(live)
end

Remote.OnClientEvent:Connect(function(op: string, a: any)
	if op == "splat" and type(a) == "table" and typeof(a.at) == "Vector3" then
		cluster(a.at, math.clamp(tonumber(a.n) or 1, 1, 30), tonumber(a.seed) or 1, a.trail == true)
	elseif op == "results" then
		clearAll()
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
