--!strict
-- HOUSE HUNT's hit marks (4 Dec 2026; the owner: "When you shoot someone add blood pools ... more pool depending how
-- much they're hit, and when they're at a certain HP it leaves behind small pool tiles, make the blood pink though!!";
-- main's call: no liquid pools, the game's own pixel language, the pink cube break-up's). The server picks the spots,
-- since it knows the hits and the HP, and tells every screen (Remote Hunt "splat"); client/HuntSplat.client draws them
-- (flat pink pixel tiles, pooled, capped, fading):
--   * a hit on a survivor in a round: a small cluster on the floor under them, more tiles for a bigger hit;
--   * a survivor under SPLAT.trailBelow of their HP leaves a single tile every SPLAT.step studs they move
--     (SPLAT.stepCrawl lying down), so a sharp hunter can track the wounded. Healed back over it (a medkit), it stops.
--   * (4 Dec, the owner: "If you're bleeding out and standing still it stacks! And gets darker") staying still under it
--     (standing or lying), every SPLAT.growEvery s the patch under them grows ("splatgrow", the same id each step, up
--     to SPLAT.growSteps): the client adds a ragged ring of tiles at its edge and darkens the older ones a shade.
--     Moving again ends it (it fades SPLAT.life s after its last step) and the trail takes over.
--   * (4 Dec, the owner: "Can there be like blood effects coming off him?") each hit's "splat" also carries where the shot
--     landed, which way it went and whose body (hit, dir, dmg, who): the client flickers flat squares at the wound. A
--     survivor under SPLAT.trailBelow carries the tag HuntBleed, and every screen drips flat squares down their body
--     (4 Dec, the owner: flat 2D tiles, never cubes: "The cubes look like chunks of meat").
-- Floors only: a spot is the first floor straight under the body (a surface facing up), never a wall or a ceiling.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local CollectionService = game:GetService("CollectionService")

local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
local Fight = require(script.Parent:WaitForChild("Fight")) :: any
local HuntRound = require(script.Parent:WaitForChild("HuntRound")) :: any
local HuntWounds = require(script.Parent:WaitForChild("HuntWounds")) :: any -- (10 Dec: a treated wound drips no more)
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

-- a hit: a cluster under them, and (4 Dec, the owner: "Can there be like blood effects coming off him?") where the shot
-- landed and which way it went, so every screen sprays a burst of pink motes from there along the shot (with no floor
-- under them, the burst alone: at = nil)
Fight.onHurt(function(t: any, done: number, by: any, _wid: string, hs: boolean?)
	if done <= 0 or not hider(t) then return end
	local root = Fight.root(t)
	if not root then return end
	local hit: Vector3 = root.Position + Vector3.new(0, if hs then 2 else 0.6, 0)
	local was = Fight.hitAt -- (Fight.hurt's hit point, when the caller knew it; a bot's or a trap's has none)
	if typeof(was) == "Vector3" and (was - root.Position).Magnitude < 8 then hit = was end
	local br = if by and by ~= t then Fight.root(by) else nil
	local dir = if br then hit - br.Position else Vector3.zero
	dir = if dir.Magnitude > 0.1 then dir.Unit else -root.CFrame.LookVector
	local md = Fight.model(t)
	local at = floorUnder(root.Position, md)
	local n = math.clamp(math.floor(done / PER + 0.5), MIN, MAX)
	-- (who: the body, so each screen finds the wound on its skin: the flat squares' flicker, then the drips' side)
	Remote:FireAllClients("splat", { at = at, n = n, seed = math.random(1, 1000000), hit = hit, dir = dir, dmg = done, who = md })
end)

-- the wounded's trail: a tile every few studs they move; still, the patch under them grows
local last: { [any]: Vector3 } = {}
type Still = { pos: Vector3, nextGrow: number, id: number?, at: Vector3?, step: number }
local still: { [any]: Still } = {}
local GROW_EVERY, GROW_STEPS = SP.growEvery or 1.5, SP.growSteps or 10
local stackId = 0
-- (4 Dec) the wounded's bodies carry the tag BLEED while they're under it: every screen drips faint motes off them
local BLEED = "HuntBleed"
local bleeding: { [Instance]: boolean } = {}
local function bleed(want: { [Instance]: boolean })
	for md in bleeding do
		if not want[md] then bleeding[md] = nil; if md.Parent then CollectionService:RemoveTag(md, BLEED) end end
	end
	for md in want do
		if not bleeding[md] then bleeding[md] = true; CollectionService:AddTag(md, BLEED) end
	end
end
local nextT = 0
RunService.Heartbeat:Connect(function()
	local now = os.clock()
	if now < nextT then return end
	nextT = now + 0.2
	local g = HuntRound.G
	if not g then table.clear(last); table.clear(still); if next(bleeding) then bleed({}) end; return end
	local want: { [Instance]: boolean } = {}
	for _, m in g.members do
		local f = m.f
		if m.role ~= "hider" or not m.alive or not f.alive then last[f] = nil; still[f] = nil; continue end
		local hp, max = f.hp or 0, f.maxHp or 100
		if hp <= 0 or hp / math.max(1, max) >= BELOW or HuntWounds.treated(f) then last[f] = nil; still[f] = nil; continue end
		local md = Fight.model(f)
		if md then want[md] = true end
		local root = Fight.root(f)
		if not root then continue end
		local p = root.Position
		-- still: the patch under them grows every GROW_EVERY s; any real move ends it
		local s = still[f]
		if not s or (Vector3.new(p.X, 0, p.Z) - Vector3.new(s.pos.X, 0, s.pos.Z)).Magnitude > 0.6 then
			still[f] = { pos = p, nextGrow = now + GROW_EVERY, step = 0 }
		elseif now >= s.nextGrow and s.step < GROW_STEPS then
			s.nextGrow = now + GROW_EVERY
			if not s.id then
				s.at = floorUnder(p, Fight.model(f))
				stackId += 1
				s.id = stackId
			end
			if s.at then
				s.step += 1
				Remote:FireAllClients("splatgrow", { id = s.id, at = s.at, step = s.step, seed = (s.id :: number) * 7919 + s.step })
			end
		end
		local prev = last[f]
		local lying = m.p ~= nil and (m.p :: Player):GetAttribute("HuntLie") == true
		local step = if lying then STEP_CRAWL else STEP
		if prev and (Vector3.new(p.X, 0, p.Z) - Vector3.new(prev.X, 0, prev.Z)).Magnitude < step then continue end
		last[f] = p
		if not prev then continue end -- (the first reading only sets where they are)
		local at = floorUnder(p, Fight.model(f))
		if at then Remote:FireAllClients("splat", { at = at, n = 1, trail = true, seed = math.random(1, 1000000) }) end
	end
	bleed(want)
end)

return HuntSplat
