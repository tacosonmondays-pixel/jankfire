--!strict
-- HOUSE HUNT's hit marks (4 Dec 2026; the owner: "When you shoot someone add blood pools ... more pool depending how
-- much they're hit, and when they're at a certain HP it leaves behind small pool tiles, make the blood pink though!!";
-- main's call: no liquid pools, the game's own pixel language, the pink cube break-up's). The server picks the spots,
-- since it knows the hits and the HP, and tells every screen (Remote Hunt "splat"); client/HuntSplat.client draws them
-- (flat pink pixel tiles, pooled, capped, fading):
--   * a hit on a survivor in a round: a small cluster on the floor under them, more tiles for a bigger hit;
--   * a survivor under SPLAT.trailBelow of their HP leaves a single tile every SPLAT.step studs they move
--     (SPLAT.stepCrawl lying down), so a sharp hunter can track the wounded. Healed back over it (a medkit), it stops.
-- Floors only: a spot is the first floor straight under the body (a surface facing up), never a wall or a ceiling.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
local Fight = require(script.Parent:WaitForChild("Fight")) :: any
local HuntRound = require(script.Parent:WaitForChild("HuntRound")) :: any
local Remote = ReplicatedStorage:WaitForChild("JankfireRemotes"):WaitForChild("Hunt") :: RemoteEvent

local SP = HC.SPLAT or {}
local PER = SP.perTile or 6 -- (damage per tile)
local MIN, MAX = SP.min or 3, SP.max or 14
local BELOW = SP.trailBelow or 0.4
local STEP, STEP_CRAWL = SP.step or 3.5, SP.stepCrawl or 7

local HuntSplat = {}

local rp = RaycastParams.new()
rp.FilterType = Enum.RaycastFilterType.Exclude
rp.RespectCanCollide = true
rp.IgnoreWater = true
local function floorUnder(pos: Vector3, body: Instance?): Vector3?
	local skip: { Instance } = {}
	local g = HuntRound.G
	if g then for _, m in g.members do local md = Fight.model(m.f); if md then table.insert(skip, md) end end end
	if body then table.insert(skip, body) end
	rp.FilterDescendantsInstances = skip
	local hit = workspace:Raycast(pos + Vector3.new(0, 0.5, 0), Vector3.new(0, -9, 0), rp)
	if hit and hit.Normal.Y > 0.7 then return hit.Position end
	return nil
end

local function hider(f: any): any
	local m = HuntRound.member(f)
	if m and m.role == "hider" and m.alive then return m end
	return nil
end

-- a hit: a cluster under them
Fight.onHurt(function(t: any, done: number, _by: any, _wid: string, _hs: boolean?)
	if done <= 0 or not hider(t) then return end
	local root = Fight.root(t)
	if not root then return end
	local at = floorUnder(root.Position, Fight.model(t))
	if not at then return end
	local n = math.clamp(math.floor(done / PER + 0.5), MIN, MAX)
	Remote:FireAllClients("splat", { at = at, n = n, seed = math.random(1, 1000000) })
end)

-- the wounded's trail: a tile every few studs they move
local last: { [any]: Vector3 } = {}
local nextT = 0
RunService.Heartbeat:Connect(function()
	local now = os.clock()
	if now < nextT then return end
	nextT = now + 0.2
	local g = HuntRound.G
	if not g then table.clear(last); return end
	for _, m in g.members do
		local f = m.f
		if m.role ~= "hider" or not m.alive or not f.alive then last[f] = nil; continue end
		local hp, max = f.hp or 0, f.maxHp or 100
		if hp <= 0 or hp / math.max(1, max) >= BELOW then last[f] = nil; continue end
		local root = Fight.root(f)
		if not root then continue end
		local p = root.Position
		local prev = last[f]
		local lying = m.p ~= nil and (m.p :: Player):GetAttribute("HuntLie") == true
		local step = if lying then STEP_CRAWL else STEP
		if prev and (Vector3.new(p.X, 0, p.Z) - Vector3.new(prev.X, 0, prev.Z)).Magnitude < step then continue end
		last[f] = p
		if not prev then continue end -- (the first reading only sets where they are)
		local at = floorUnder(p, Fight.model(f))
		if at then Remote:FireAllClients("splat", { at = at, n = 1, trail = true, seed = math.random(1, 1000000) }) end
	end
end)

return HuntSplat
