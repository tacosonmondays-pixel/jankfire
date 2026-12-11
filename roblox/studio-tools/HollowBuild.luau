--!strict
-- HOLLOWFRAME's place (Studio, Edit; roblox/docs/HOLLOWFRAME.md section 1): the hangar and the training arena as one
-- piece, workspace.Map.Hollowframe (ZoneCull keeps a piece whole: one piece stays shown across the zone). Graybox for
-- milestone 1: quiet greys, shapes that read (cover at hip and full height, towers, a central platform to boost onto),
-- no floor marks. Re-running replaces it.
--   require(game.ServerStorage.PolishBackup.HollowBuild).build()
-- Marks the server reads (Folder Marks, invisible, no collision, no queries):
--   Spawn1-4   arena spawns, facing the centre              Train   the training start, facing the dummies
--   Dummy1-3   where the training targets stand             Stand   the hangar's display stand (garage preview)
--   Pilot      where a pilot's own body waits, anchored under the hangar floor (never seen)
local RS = game:GetService("ReplicatedStorage")
local HC = require(RS:WaitForChild("Jankfire"):WaitForChild("HollowConfig"):Clone()) :: any

local B = {}

local GREY = {
	floorA = Color3.fromRGB(60, 62, 66), floorB = Color3.fromRGB(66, 68, 72), wall = Color3.fromRGB(74, 76, 80),
	cover = Color3.fromRGB(86, 88, 93), trim = Color3.fromRGB(40, 42, 45), dark = Color3.fromRGB(30, 31, 34),
	hangar = Color3.fromRGB(52, 54, 58),
}
local AMBER = Color3.fromRGB(230, 160, 70)

local function part(parent: Instance, name: string, size: Vector3, cf: CFrame, color: Color3, mat: Enum.Material?): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Size = size
	p.CFrame = cf
	p.Color = color
	p.Material = mat or Enum.Material.Concrete
	p.Anchored = true
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end
local function block(parent: Instance, name: string, size: Vector3, at: Vector3, color: Color3, mat: Enum.Material?, ry: number?): Part
	-- at = the block's base centre (y = its foot), in the parent's local frame given by the caller
	return part(parent, name, size, CFrame.new(at + Vector3.new(0, size.Y / 2, 0)) * CFrame.Angles(0, math.rad(ry or 0), 0), color, mat)
end
local function mark(parent: Instance, name: string, at: Vector3, lookAt: Vector3)
	local p = Instance.new("Part")
	p.Name = name
	p.Size = Vector3.new(4, 1, 4)
	p.CFrame = CFrame.lookAt(at + Vector3.new(0, 0.5, 0), Vector3.new(lookAt.X, at.Y + 0.5, lookAt.Z))
	p.Transparency = 1
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.Parent = parent
end

function B.build(): Model
	local map = workspace:FindFirstChild("Map") or workspace
	local old = map:FindFirstChild(HC.MAP)
	if old then old:Destroy() end
	local root = Instance.new("Model")
	root.Name = HC.MAP
	root:SetAttribute("Hollow", true)
	local O = HC.ORIGIN
	local H = HC.HANGAR

	-- ---------------------------------------------------------------- the training arena (floor top = ORIGIN.y)
	local arena = Instance.new("Folder"); arena.Name = "Arena"; arena.Parent = root
	local half = HC.ARENA_HALF
	-- four floor slabs in two greys (structure, not marks)
	for i, q in { Vector3.new(-1, 0, -1), Vector3.new(1, 0, -1), Vector3.new(-1, 0, 1), Vector3.new(1, 0, 1) } do
		local c = if (q.X * q.Z) > 0 then GREY.floorA else GREY.floorB
		part(arena, "Floor" .. i, Vector3.new(half, 8, half), CFrame.new(O + Vector3.new(q.X * half / 2, -4, q.Z * half / 2)), c)
	end
	-- the rim: a wall at hip height with a dark cap, and an unseen barrier above it to the ceiling (mechs only: no
	-- queries, so shots and the ground ray ignore it)
	local wallH = 48
	for _, s in { { Vector3.new(0, 0, -1), 0 }, { Vector3.new(0, 0, 1), 0 }, { Vector3.new(-1, 0, 0), 90 }, { Vector3.new(1, 0, 0), 90 } } do
		local n, ry = s[1] :: Vector3, s[2] :: number
		local at = O + n * (half + 5)
		block(arena, "Rim", Vector3.new(half * 2 + 20, wallH, 10), at, GREY.wall, nil, ry)
		block(arena, "RimCap", Vector3.new(half * 2 + 22, 2, 12), at + Vector3.new(0, wallH, 0), GREY.trim, Enum.Material.Metal, ry)
		local bar = block(arena, "Barrier", Vector3.new(half * 2 + 20, 320, 2), at, GREY.dark, nil, ry)
		bar.Transparency = 1
		bar.CanQuery = false
		bar.CanTouch = false
	end
	local lid = part(arena, "Ceiling", Vector3.new(half * 2 + 20, 2, half * 2 + 20), CFrame.new(O + Vector3.new(0, 321, 0)), GREY.dark)
	lid.Transparency = 1
	lid.CanQuery = false
	lid.CanTouch = false
	-- the centre: a platform to boost onto, with a step on each side
	block(arena, "Centre", Vector3.new(90, 30, 90), O, GREY.cover)
	block(arena, "CentreCap", Vector3.new(94, 2, 94), O + Vector3.new(0, 30, 0), GREY.trim, Enum.Material.Metal)
	for _, d in { Vector3.new(1, 0, 0), Vector3.new(-1, 0, 0), Vector3.new(0, 0, 1), Vector3.new(0, 0, -1) } do
		local ry = if d.X ~= 0 then 90 else 0
		block(arena, "CentreStep", Vector3.new(40, 14, 16), O + d * 53, GREY.wall, nil, ry)
	end
	-- four towers (full cover, and something to circle)
	for _, q in { Vector3.new(-1, 0, -1), Vector3.new(1, 0, -1), Vector3.new(-1, 0, 1), Vector3.new(1, 0, 1) } do
		local at = O + q * 200
		block(arena, "Tower", Vector3.new(26, 90, 26), at, GREY.wall)
		block(arena, "TowerCap", Vector3.new(30, 3, 30), at + Vector3.new(0, 90, 0), GREY.trim, Enum.Material.Metal)
		block(arena, "TowerFoot", Vector3.new(34, 6, 34), at, GREY.trim, Enum.Material.Metal)
	end
	-- hip-height cover (a 24-stud machine's legs hide behind it, the torso shows)
	for _, c in { { Vector3.new(0, 0, -280), 0 }, { Vector3.new(0, 0, 280), 0 }, { Vector3.new(-280, 0, 0), 90 }, { Vector3.new(280, 0, 0), 90 },
		{ Vector3.new(-400, 0, -150), 30 }, { Vector3.new(400, 0, 150), 30 }, { Vector3.new(150, 0, -400), -30 }, { Vector3.new(-150, 0, 400), -30 } } do
		block(arena, "LowCover", Vector3.new(70, 14, 8), O + (c[1] :: Vector3), GREY.cover, nil, c[2] :: number)
	end
	-- full-height blocks and long walls
	for _, at in { Vector3.new(-380, 0, 120), Vector3.new(380, 0, -120), Vector3.new(120, 0, 380), Vector3.new(-120, 0, -380) } do
		block(arena, "Block", Vector3.new(44, 44, 44), O + at, GREY.wall)
	end
	block(arena, "LongWall", Vector3.new(170, 36, 10), O + Vector3.new(-430, 0, -430), GREY.wall, nil, 45)
	block(arena, "LongWall", Vector3.new(170, 36, 10), O + Vector3.new(430, 0, 430), GREY.wall, nil, 45)
	-- ledges at the sides (a high spot to hover up to)
	block(arena, "Ledge", Vector3.new(60, 54, 60), O + Vector3.new(-500, 0, 0), GREY.cover)
	block(arena, "Ledge", Vector3.new(60, 54, 60), O + Vector3.new(500, 0, 0), GREY.cover)

	-- ---------------------------------------------------------------- the hangar (floor top = HANGAR.y)
	local hangar = Instance.new("Folder"); hangar.Name = "Hangar"; hangar.Parent = root
	part(hangar, "Floor", Vector3.new(220, 6, 160), CFrame.new(H + Vector3.new(0, -3, 0)), GREY.hangar)
	block(hangar, "BackWall", Vector3.new(220, 74, 6), H + Vector3.new(0, 0, -83), GREY.wall)
	block(hangar, "SideWall", Vector3.new(6, 74, 166), H + Vector3.new(-113, 0, 0), GREY.wall)
	block(hangar, "SideWall", Vector3.new(6, 74, 166), H + Vector3.new(113, 0, 0), GREY.wall)
	part(hangar, "Roof", Vector3.new(232, 4, 172), CFrame.new(H + Vector3.new(0, 76, 0)), GREY.dark)
	-- roof beams (structure)
	for i = -2, 2 do
		block(hangar, "Beam", Vector3.new(4, 6, 160), H + Vector3.new(i * 44, 68, 0), GREY.trim, Enum.Material.Metal)
	end
	-- the stand: a low turntable under a gantry, one warm light strip on the gantry's beam (the hangar's one accent)
	local stand = Instance.new("Part")
	stand.Name = "Turntable"
	stand.Shape = Enum.PartType.Cylinder
	stand.Size = Vector3.new(2, 44, 44)
	stand.CFrame = CFrame.new(H + Vector3.new(0, 1, 0)) * CFrame.Angles(0, 0, math.rad(90))
	stand.Color = GREY.trim
	stand.Material = Enum.Material.Metal
	stand.Anchored = true
	stand.Parent = hangar
	for _, x in { -26, 26 } do
		block(hangar, "Gantry", Vector3.new(4, 40, 4), H + Vector3.new(x, 0, -14), GREY.trim, Enum.Material.Metal)
	end
	block(hangar, "GantryBeam", Vector3.new(56, 4, 4), H + Vector3.new(0, 40, -14), GREY.trim, Enum.Material.Metal)
	local strip = block(hangar, "Strip", Vector3.new(48, 0.6, 1.2), H + Vector3.new(0, 39.6, -12), AMBER, Enum.Material.Neon)
	strip.CanCollide = false
	strip.CanQuery = false
	for _, at in { Vector3.new(-60, 70, 20), Vector3.new(60, 70, 20), Vector3.new(0, 70, 50) } do
		local lamp = block(hangar, "Lamp", Vector3.new(6, 1, 6), H + at, GREY.trim, Enum.Material.Metal)
		local l = Instance.new("SpotLight")
		l.Face = Enum.NormalId.Bottom
		l.Angle = 80
		l.Range = 80
		l.Brightness = 2.2
		l.Color = Color3.fromRGB(255, 240, 225)
		l.Parent = lamp
	end
	-- the pilot's waiting spot: a closed box under the floor (anchored there while they drive; nobody sees it)
	local P = H + Vector3.new(0, -34, 40)
	part(hangar, "PilotFloor", Vector3.new(14, 2, 14), CFrame.new(P + Vector3.new(0, -1, 0)), GREY.dark)

	-- ---------------------------------------------------------------- the marks
	local marks = Instance.new("Folder"); marks.Name = "Marks"; marks.Parent = root
	for i, q in { Vector3.new(-1, 0, -1), Vector3.new(1, 0, -1), Vector3.new(-1, 0, 1), Vector3.new(1, 0, 1) } do
		mark(marks, "Spawn" .. i, O + q * 470, O)
	end
	-- (the training start sits past the near hip cover, 90-120 studs short of the targets, the lane to its sides open:
	-- step 3's Play from z 420 ran straight into the cover at z 280)
	mark(marks, "Train", O + Vector3.new(0, 0, 230), O + Vector3.new(0, 0, 0))
	mark(marks, "Dummy1", O + Vector3.new(-90, 0, 140), O + Vector3.new(0, 0, 420))
	mark(marks, "Dummy2", O + Vector3.new(0, 0, 110), O + Vector3.new(0, 0, 420))
	mark(marks, "Dummy3", O + Vector3.new(90, 0, 140), O + Vector3.new(0, 0, 420))
	mark(marks, "Stand", H + Vector3.new(0, 2, 0), H + Vector3.new(0, 2, 60))
	mark(marks, "Pilot", P, P + Vector3.new(0, 0, 10))

	root.Parent = map
	return root
end

return B
