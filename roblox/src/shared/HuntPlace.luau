--!strict
-- HOUSE HUNT's placing (17 Dec 2026; the owner: "the house hunt items let us hold before placing them and if you hold the
-- trap you see like a greyed out or opaque version so you know where its gonna be placed"). Where a placeable item lands
-- and whether it may: the holder's ghost (client/HuntPlacing.client) and the server (HuntItems) run this same code, so
-- what the ghost shows is where it lands, and a client can't talk the server into another spot.
--   HuntPlace.DEF[id]                      a placeable item's numbers (HuntConfig.PLACE.items); nil = used at once
--   HuntPlace.aim(id, root, cam, yaw)      -> the Spot you point at, never further than your reach
--   HuntPlace.check(id, centre, yaw, root, slack?)  -> Spot { ok, why, cf, at, yaw, balls } for the box's middle there
--     cf = the kit piece's own frame, at = where it works from (the jaws, the spill's middle), balls = a spill's spots
-- Not allowed (why): far, floor, high (a table top: no hunter walks there), bounce, slope (steps, an edge), wall
-- (something solid between you and it), solid (no room for it), item (on another placed item), room (a spill with no
-- space to spread)
-- A placed item's model carries the tag HuntPlaced and the attributes PlaceId, PlaceAt
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")

local HC = require(script.Parent:WaitForChild("HuntConfig")) :: any
local PL = HC.PLACE

local HuntPlace = {}
HuntPlace.DEF = PL.items :: { [string]: any }
HuntPlace.TAG = "HuntPlaced"

export type Spot = { ok: boolean, why: string?, cf: CFrame, at: Vector3, yaw: number, balls: { Vector3 }? }

-- ------------------------------------------------------------------ rays that only meet solid, standing things
-- (a body is never a floor or a wall here: players, test stand-ins)
local function bodyOf(inst: Instance): Model?
	local m = inst:FindFirstAncestorOfClass("Model")
	while m do
		if m:FindFirstChildOfClass("Humanoid") then return m end
		m = m:FindFirstAncestorOfClass("Model")
	end
	return nil
end
local function bodies(): { Instance }
	local out: { Instance } = {}
	for _, p in Players:GetPlayers() do if p.Character then table.insert(out, p.Character) end end
	return out
end
local function params(ignore: { Instance }, solid: boolean): RaycastParams
	local q = RaycastParams.new()
	q.FilterType = Enum.RaycastFilterType.Exclude
	q.FilterDescendantsInstances = ignore
	q.RespectCanCollide = solid
	return q
end
local function cast(from: Vector3, dir: Vector3, ignore: { Instance }): RaycastResult?
	for _ = 1, 5 do
		local hit = workspace:Raycast(from, dir, params(ignore, true))
		if not hit then return nil end
		local b = bodyOf(hit.Instance)
		if not b then return hit end
		table.insert(ignore, b)
	end
	return nil
end
-- the floor under `p`, looked for from `up` over it to `down` under it; a rug or a tile on top of it counts as its top
local function drop(p: Vector3, up: number, down: number, ignore: { Instance }): (Vector3?, RaycastResult?)
	local hit = cast(p + Vector3.new(0, up, 0), Vector3.new(0, -(up + down), 0), ignore)
	if not hit then return nil, nil end
	local at = hit.Position
	local soft = workspace:Raycast(at + Vector3.new(0, 0.35, 0), Vector3.new(0, -0.4, 0), params(ignore, false))
	if soft and soft.Normal.Y > 0.9 and soft.Position.Y > at.Y then at = Vector3.new(at.X, soft.Position.Y, at.Z) end
	return at, hit
end
local function flat(v: Vector3): Vector3 return Vector3.new(v.X, 0, v.Z) end
local function feetY(root: BasePart, ignore: { Instance }): number
	local at = drop(root.Position, 0, 12, ignore)
	return if at then at.Y else root.Position.Y - 3
end

-- ------------------------------------------------------------------ a spill: the same throw of marbles every time
local throws: { [number]: { Vector3 } } = {}
local function throwOf(radius: number): { Vector3 }
	local t = throws[radius]
	if t then return t end
	t = {}
	local r = Random.new(7)
	local n = PL.balls
	for k = 1, n do -- (spread evenly, each nudged off its place)
		local a = k * 2.39996 + r:NextNumber(-0.35, 0.35)
		local d = radius * math.sqrt((k - 0.5) / n) * r:NextNumber(0.88, 1.0)
		table.insert(t, Vector3.new(math.cos(a) * d, 0, math.sin(a) * d))
	end
	throws[radius] = t
	return t
end
local BALL = 0.225 -- (a marble's radius)
local function spill(at: Vector3, radius: number, ignore: { Instance }): { Vector3 }
	local out = {}
	local from = at + Vector3.new(0, 0.5, 0)
	local traps: { Vector3 } = {}
	for _, m in CollectionService:GetTagged(HuntPlace.TAG) do
		local v, id = m:GetAttribute("PlaceAt"), m:GetAttribute("PlaceId")
		if typeof(v) == "Vector3" and m:IsDescendantOf(workspace) and not (HuntPlace.DEF[id] or {}).spill then table.insert(traps, v) end
	end
	for _, off in throwOf(radius) do
		local to = from + off
		local clear = true
		for _, v in traps do if (v - to).Magnitude < 2.4 then clear = false end end
		if clear and not cast(from, to - from, ignore) then -- (nothing rolls through a wall or a sofa)
			local f = drop(to, 0, 1.4, ignore)
			if f and math.abs(f.Y - at.Y) < 0.7 then table.insert(out, f + Vector3.new(0, BALL, 0)) end
		end
	end
	return out
end

-- ------------------------------------------------------------------ may it go there?
-- how far `id` has to be from an `other` already down: two traps a trap's length, a trap off a spill's marbles, two
-- spills a spill's radius, a spill's middle clear of a trap (its marbles leave the trap out, spill())
local function apart(id: string, other: string): number
	local a, b = HuntPlace.DEF[id] or {}, HuntPlace.DEF[other] or {}
	if b.spill then return if a.spill then b.spill else b.spill + 1.2 end
	return if a.spill then 3 else PL.apart
end
local function fits(cf: CFrame, def: any): boolean
	local s = def.box :: Vector3
	local o = OverlapParams.new()
	o.FilterType = Enum.RaycastFilterType.Exclude
	o.FilterDescendantsInstances = bodies()
	o.RespectCanCollide = true
	for _, b in workspace:GetPartBoundsInBox(cf * CFrame.new(0, 0.3 + s.Y / 2, 0), s, o) do
		if not bodyOf(b) then return false end
	end
	return true
end
function HuntPlace.check(id: string, centre: Vector3, yaw: number, root: BasePart, slack: number?): Spot
	local def = HuntPlace.DEF[id]
	local more = slack or 0
	local ignore = bodies()
	local mid = def.mid or 0 -- (the kit frame's origin sits this far along -X from the box's middle: the chain's side)
	local turn = CFrame.Angles(0, yaw, 0)
	local at, hit = drop(centre, 1, PL.down + 2, ignore)
	local base = CFrame.new(at or centre) * turn
	local spot: Spot = { ok = false, why = nil, cf = base * CFrame.new(-mid, 0, 0), at = (base * CFrame.new(-mid, 0, 0)).Position, yaw = yaw }
	if def.spill then spot.balls = if at then spill(at, def.spill, ignore) else {} end
	local function no(why: string): Spot spot.why = why; return spot end
	if not (at and hit) then return no("floor") end
	if not (flat(at - root.Position).Magnitude <= PL.reach + 1.5 + more) then return no("far") end -- (1.5: slid sideways off a wall, aim())
	if hit.Normal.Y < 0.9 or not hit.Instance.Anchored then return no("floor") end
	if hit.Instance:GetAttribute("Trampoline") then return no("bounce") end
	local dy = at.Y - feetY(root, ignore)
	if not (dy <= PL.up + more * 0.5 and dy >= -(PL.down + more * 0.5)) then return no(if dy > 0 then "high" else "floor") end
	-- nothing solid between your body and it
	local eye = root.Position + Vector3.new(0, 0.6, 0)
	if cast(eye, at + Vector3.new(0, 0.5, 0) - eye, ignore) then return no("wall") end
	for _, m in CollectionService:GetTagged(HuntPlace.TAG) do
		local oid, oat = m:GetAttribute("PlaceId"), m:GetAttribute("PlaceAt")
		if m:IsDescendantOf(workspace) and type(oid) == "string" and typeof(oat) == "Vector3" and math.abs(oat.Y - at.Y) < 3
			and flat(oat - spot.at).Magnitude < apart(id, oid) then return no("item") end
	end
	if def.box then
		-- flat under all of it, and room for it
		local s = def.box :: Vector3
		for _, c in { Vector3.new(s.X / 2, 0, s.Z / 2), Vector3.new(-s.X / 2, 0, s.Z / 2), Vector3.new(s.X / 2, 0, -s.Z / 2), Vector3.new(-s.X / 2, 0, -s.Z / 2) } do
			local f = drop(base * (c * 0.92), 0.8, 0.6, ignore)
			if not f or math.abs(f.Y - at.Y) > 0.3 then return no("slope") end
		end
		if not fits(base, def) then return no("solid") end
	end
	if spot.balls and #spot.balls < PL.balls * 0.4 then return no("room") end
	spot.ok = true
	return spot
end

-- ------------------------------------------------------------------ where are you pointing?
-- `p` (the box's middle) slid clear of the walls it would stick into: each side of the box (a spill: its middle) as far
-- from a wall as it's deep. A wall on both sides: no room, it stays put
local function clear(def: any, p: Vector3, yaw: number, ignore: { Instance }): Vector3
	local at = drop(p, 1, PL.down + 2, ignore)
	if not at then return p end
	local s = def.box :: Vector3?
	local hx, hz = if s then s.X / 2 else 0.8, if s then s.Z / 2 else 0.8
	local turn = CFrame.Angles(0, yaw, 0)
	local q = at + Vector3.new(0, 0.6, 0)
	for _, side in { { turn.RightVector, hx }, { turn.LookVector, hz } } do
		local dir, half = side[1] :: Vector3, (side[2] :: number) + 0.08
		local a, b = cast(q, dir * half, ignore), cast(q, -dir * half, ignore)
		if (a ~= nil) ~= (b ~= nil) then q += dir * (if b then half - b.Distance else -(half - (a :: RaycastResult).Distance)) end
	end
	return Vector3.new(q.X, at.Y, q.Z)
end
-- the spot for a look from `cam`. Looking at a floor (or a table top) in reach: right there. Looking further, ahead or
-- at a wall: as far out along the look as it can go, so a level look while you run still has a good spot. Never
-- further than your reach
function HuntPlace.aim(id: string, root: BasePart, cam: CFrame, yaw: number): Spot
	local def = HuntPlace.DEF[id]
	local ignore = bodies()
	local look = cam.LookVector
	local ahead = flat(look)
	ahead = if ahead.Magnitude > 1e-3 then ahead.Unit else flat(cam.UpVector).Unit
	local hit = cast(cam.Position, look * 60, ignore)
	local to = if hit then flat(hit.Position - root.Position) else ahead * PL.reach
	if hit and hit.Normal.Y > 0.7 and to.Magnitude <= PL.reach and to.Magnitude >= PL.near and to:Dot(ahead) > 0 then
		return HuntPlace.check(id, clear(def, hit.Position, yaw, ignore), yaw, root)
	end
	-- (the look's line over the floor, as far as the first wall on it)
	if to:Dot(ahead) <= 0 then to = ahead * PL.near end
	local far = math.clamp(to.Magnitude, PL.near, PL.reach)
	local dir = to.Unit
	local wall = cast(root.Position, dir * far, ignore)
	if wall then far = math.max(0.6, wall.Distance - 0.2) end
	local first: Spot? = nil
	local d = far
	while true do
		local s = HuntPlace.check(id, clear(def, root.Position + dir * d, yaw, ignore), yaw, root)
		if s.ok then return s end
		first = first or s
		if d <= PL.near then break end
		d = math.max(PL.near, d - 1.1)
	end
	return first :: Spot
end

return HuntPlace
