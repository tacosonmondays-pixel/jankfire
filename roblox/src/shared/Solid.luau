--!strict
-- (gun-models, 3 Dec 2026; the owner: "Grenades shopping carts bowling balls and other projectiles go through the floor
-- rather than glide off it!!") what thrown, rolling and flying things collide with, for the server's flights and the
-- clients' replays alike (WeaponProj + ProjClient, Utility + Utility.client, CartServer + CartRide, CardDeck):
--   * every map a game is played on: the arena folder workspace.Map AND the game copies that sit straight in
--     workspace (a ZOMBIES game: a Model with its ZM folder; a HOUSE HUNT game: HuntCopy). casts against
--     workspace.Map alone went through every floor and wall of those
--   * what a player collides with (RespectCanCollide): a floor's collider counts; an invisible marker, a trigger or a
--     leaf card doesn't
--   * a sphere or box cast can't see a surface it starts inside. at a floor seam, a step or a mesh floor's edge, a
--     rolling ball that sank a hair into the next part never saw it again and fell on through. Solid.sphere also looks
--     along the move with a ray from the middle (a wall it already touches), and Solid.lift puts a ball that sank
--     into a floor back on top of it
local Solid = {}

local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Include
params.RespectCanCollide = true
params.IgnoreWater = true
local roots: { Instance } = {}
local dirty = true

local function isCopy(x: Instance): boolean
	return x:IsA("Model") and (x:GetAttribute("HuntCopy") == true or x:FindFirstChild("ZM") ~= nil)
end
workspace.ChildAdded:Connect(function(x: Instance)
	if x.Name == "Map" or isCopy(x) then dirty = true end
end)
workspace.ChildRemoved:Connect(function(x: Instance)
	if table.find(roots, x) then dirty = true end
end)
local function refresh()
	if not dirty then return end
	dirty = false
	table.clear(roots)
	local map = workspace:FindFirstChild("Map")
	if map then table.insert(roots, map) end
	for _, x in workspace:GetChildren() do
		if x ~= map and isCopy(x) then table.insert(roots, x) end
	end
	params.FilterDescendantsInstances = roots
end

-- the maps (for an OverlapParams' Include list)
function Solid.roots(): { Instance }
	refresh()
	return table.clone(roots)
end
-- the RaycastParams for any ray / sphere / box cast against the maps (shared: don't change its filter)
function Solid.params(): RaycastParams
	refresh()
	return params
end
function Solid.ray(o: Vector3, d: Vector3): RaycastResult?
	if d.Magnitude < 1e-5 then return nil end
	return workspace:Raycast(o, d, Solid.params())
end

export type Hit = { Distance: number, Normal: Vector3, Position: Vector3 }
-- a ball of radius r moving by `move` from o: how far it goes before it touches a map, and the surface there. the
-- sphere cast, unless the middle's own line (a ball's width further) says a surface comes sooner: a wall or floor
-- the ball already pokes into at the start, which the sphere cast can't see
function Solid.sphere(o: Vector3, r: number, move: Vector3): Hit?
	local len = move.Magnitude
	if len < 1e-5 then return nil end
	local p = Solid.params()
	local res = workspace:Spherecast(o, r, move, p)
	local dir = move / len
	local ray = workspace:Raycast(o, dir * (len + r), p)
	if ray then
		local cosA = -dir:Dot(ray.Normal) -- (how square on it meets the surface)
		if cosA > 0.05 then
			local t = math.max(0, ray.Distance - r / cosA)
			if t <= len and (not res or t < res.Distance - 1e-3) then
				return { Distance = t, Normal = ray.Normal, Position = ray.Position }
			end
		end
	end
	if res then return { Distance = res.Distance, Normal = res.Normal, Position = res.Position } end
	return nil
end

-- a ball of radius r whose middle is at p, sunk into a floor (its top inside the ball): the middle put back a hair
-- above it, and the floor's normal; or p and nil (nothing under it within the ball, or only a steep face)
function Solid.lift(p: Vector3, r: number): (Vector3, Vector3?)
	local res = workspace:Raycast(p + Vector3.new(0, r, 0), Vector3.new(0, -2 * r, 0), Solid.params())
	if not res or res.Normal.Y < 0.5 then return p, nil end
	local want = res.Position.Y + (r + 0.01) / res.Normal.Y
	if p.Y >= want - 0.005 then return p, nil end
	return Vector3.new(p.X, want, p.Z), res.Normal
end

return Solid
