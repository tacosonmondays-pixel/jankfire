--!nocheck
-- THE GROVE KIT (12 Dec 2026): the owner's "Grove" foliage pack (17 stylized plants, vault Tools/Packs-12dec-grove) as
-- one shared kit. tools/roblox/grove_kit.py turns the pack's GLBs into one upload (x3 to studs, the pack's own vertex
-- colours kept: Color white; leaves and petals split from cores/pots/trunks; the three big trees cut under 20k tris)
-- and writes the hit boxes below (G.DATA, generated: do not edit by hand, rerun grove_kit.py + grove_data.py).
--   G.import(tone?)            the uploaded kit -> ServerStorage.JankfireMeshes.Grove (one Model per plant, pivot = the
--                              plant's ground centre). every map clones from there, so all copies share mesh ids
--   G.place(parent, name, cf, scale?)   one plant (a clone of its template) at cf; returns the Model
--   G.dress(folder, key, site)  the plant list G.SPOTS[key] into folder.Grove (replaced), each at site * spot
--   G.sheet(parent, origin)     all 17 in two rows (the kit sheet)
--   G.count(root)              tris and pieces of the Grove plants under root
-- Pieces: <plant><n>__leaf (open leaves, petals, blades: DoubleSided) and <plant><n>__solid (cores, pots, trunks,
-- berries). Every MeshPart is look only (no collision, no queries, no touch). Hedges, pots, shrubs and trunks carry
-- invisible "Hit" boxes (collide + stop shots); grass, ferns, hostas, daisies and canopies have none.
local ServerStorage = game:GetService("ServerStorage")
local InsertService = game:GetService("InsertService")

local G = {}
G.KIT = "grove"
-- the uploads (Open Cloud, Model): "pack" = the pack's own colours, "quiet" = greens a step down (less-colourful-look)
G.ASSET = { pack = 96800260067630, quiet = 115155809706331 }
G.TONE = "quiet"
G.FOLDER = "Grove"

local HIT_MAT = { hedge = Enum.Material.Grass, shrub = Enum.Material.Grass, pot = Enum.Material.Concrete, tree = Enum.Material.Wood }

-- BEGIN DATA (grove_data.py)
G.DATA = {
	Boxwood = { cat = "hedge", size = Vector3.new(8.49, 3.11, 3.12), pieces = { { "gvBoxwood1__leaf", "leaf", 2736 }, { "gvBoxwood2__solid", "solid", 60 } }, hits = { { c = Vector3.new(0, 1.455, -0), s = Vector3.new(7.721, 2.91, 2.64) } } },
	CornerHedge = { cat = "hedge", size = Vector3.new(6.27, 3.11, 6.47), pieces = { { "gvCornerHedge1__leaf", "leaf", 3456 }, { "gvCornerHedge2__solid", "solid", 120 } }, hits = { { c = Vector3.new(0, 1.455, -1.631), s = Vector3.new(5.498, 2.91, 2.738) }, { c = Vector3.new(-1.631, 1.455, 1.129), s = Vector3.new(2.738, 2.91, 3.24) } } },
	DoubleTopiary = { cat = "pot", size = Vector3.new(3.89, 6.41, 3.9), pieces = { { "gvDoubleTopiary1__leaf", "leaf", 3360 }, { "gvDoubleTopiary2__solid", "solid", 960 } }, hits = { { c = Vector3.new(0, 2.722, -0), s = Vector3.new(2.494, 5.445, 2.494) } } },
	CypressPot = { cat = "pot", size = Vector3.new(3.66, 6.9, 3.66), pieces = { { "gvCypressPot1__leaf", "leaf", 720 }, { "gvCypressPot2__solid", "solid", 1500 } }, hits = { { c = Vector3.new(0, 2.933, -0), s = Vector3.new(2.494, 5.867, 2.494) } } },
	RoundPrivet = { cat = "shrub", size = Vector3.new(4.08, 3.1, 4.31), pieces = { { "gvRoundPrivet1__leaf", "leaf", 5520 }, { "gvRoundPrivet2__solid", "solid", 1280 } }, hits = { { c = Vector3.new(0.227, 1.394, -0.056), s = Vector3.new(2.669, 2.788, 2.969) } } },
	CreepingShrub = { cat = "shrub", size = Vector3.new(5.13, 2.11, 4.75), pieces = { { "gvCreepingShrub1__leaf", "leaf", 5520 }, { "gvCreepingShrub2__solid", "solid", 1280 } }, hits = { { c = Vector3.new(-0.337, 0.95, 0.025), s = Vector3.new(3.536, 1.9, 3.348) } } },
	PinkHydrangea = { cat = "shrub", size = Vector3.new(4.46, 3.44, 4.44), pieces = { { "gvPinkHydrangea1__leaf", "leaf", 11280 }, { "gvPinkHydrangea2__solid", "solid", 3520 } }, hits = { { c = Vector3.new(0.273, 1.465, 0.08), s = Vector3.new(2.952, 2.931, 2.957) } } },
	Winterberry = { cat = "shrub", size = Vector3.new(4.37, 3.15, 4.93), pieces = { { "gvWinterberry1__leaf", "leaf", 5520 }, { "gvWinterberry2__solid", "solid", 4260 } }, hits = { { c = Vector3.new(0.149, 1.418, 0.105), s = Vector3.new(2.892, 2.836, 3.356) } } },
	OldOak = { cat = "tree", size = Vector3.new(19.73, 15.65, 18.09), pieces = { { "gvOldOak1__leaf", "leaf", 11016 }, { "gvOldOak2__leaf", "leaf", 10992 }, { "gvOldOak3__solid", "solid", 2896 } }, hits = { { c = Vector3.new(0.495, 3.522, -0.044), s = Vector3.new(1.879, 7.043, 1.825) } } },
	SilverBirch = { cat = "tree", size = Vector3.new(12.64, 16.88, 11.72), pieces = { { "gvSilverBirch1__leaf", "leaf", 11016 }, { "gvSilverBirch2__leaf", "leaf", 10992 }, { "gvSilverBirch3__solid", "solid", 4528 } }, hits = { { c = Vector3.new(0.493, 3.797, -0.006), s = Vector3.new(0.9, 7.595, 0.907) } } },
	AutumnMaple = { cat = "tree", size = Vector3.new(22.38, 15.02, 20.41), pieces = { { "gvAutumnMaple1__leaf", "leaf", 11016 }, { "gvAutumnMaple2__leaf", "leaf", 10992 }, { "gvAutumnMaple3__solid", "solid", 2896 } }, hits = { { c = Vector3.new(0.49, 3.756, -0.027), s = Vector3.new(1.834, 7.512, 1.85) } } },
	MountainFir = { cat = "tree", size = Vector3.new(12.37, 16.7, 12.37), pieces = { { "gvMountainFir1__leaf", "leaf", 864 }, { "gvMountainFir2__solid", "solid", 864 } }, hits = { { c = Vector3.new(0.011, 3.757, -0.024), s = Vector3.new(1.4, 7.514, 1.387) } } },
	MountainFirAlpine = { cat = "tree", size = Vector3.new(13.44, 21.3, 12.42), pieces = { { "gvMountainFirAlpine1__solid", "solid", 18838 } }, hits = { { c = Vector3.new(0.239, 4.793, -0.117), s = Vector3.new(1.058, 9.585, 1.069) } } },
	FountainGrass = { cat = "ground", size = Vector3.new(2.77, 2.88, 2.56), pieces = { { "gvFountainGrass1__leaf", "leaf", 1872 }, { "gvFountainGrass2__solid", "solid", 168 } }, hits = {  } },
	Fern = { cat = "ground", size = Vector3.new(3.38, 2.02, 3.8), pieces = { { "gvFern1__leaf", "leaf", 3456 }, { "gvFern2__solid", "solid", 2688 } }, hits = {  } },
	Hosta = { cat = "ground", size = Vector3.new(3.15, 2.32, 2.93), pieces = { { "gvHosta1__leaf", "leaf", 300 }, { "gvHosta2__solid", "solid", 1188 } }, hits = {  } },
	Daisies = { cat = "ground", size = Vector3.new(2.19, 1.49, 1.96), pieces = { { "gvDaisies1__leaf", "leaf", 2532 }, { "gvDaisies2__solid", "solid", 572 } }, hits = {  } },
}
-- END DATA

local function lib(): Instance
	local m = ServerStorage:FindFirstChild("JankfireMeshes")
	if not m then m = Instance.new("Folder"); m.Name = "JankfireMeshes"; m.Parent = ServerStorage end
	local f = m:FindFirstChild(G.FOLDER)
	if not f then f = Instance.new("Folder"); f.Name = G.FOLDER; f.Parent = m end
	return f
end
G.lib = lib

function G.import(tone: string?): string
	tone = tone or G.TONE
	local id = G.ASSET[tone]
	if not id or id == 0 then return "no asset id for tone " .. tostring(tone) end
	local ok, container = pcall(function() return InsertService:LoadAsset(id) end)
	if not ok or not container then return "LOAD FAILED " .. tostring(container) end
	local groups, bad = {}, 0
	for _, d in container:GetDescendants() do
		if not d:IsA("MeshPart") then continue end
		local plant, kind = string.match(d.Name, "^gv(.-)%d+__(%a+)$")
		if not plant or not G.DATA[plant] then bad += 1; continue end
		d.Anchored = true; d.CanCollide = false; d.CanQuery = false; d.CanTouch = false
		d.Material = Enum.Material.SmoothPlastic; d.Color = Color3.new(1, 1, 1); d.TextureID = ""
		d.Transparency = 0; d.Reflectance = 0
		d.DoubleSided = kind == "leaf"
		d.CastShadow = true
		d:SetAttribute("Kind", kind)
		groups[plant] = groups[plant] or {}
		table.insert(groups[plant], d)
	end
	local f = lib()
	local names = {}
	for plant, parts in groups do
		local old = f:FindFirstChild(plant)
		if old then old:Destroy() end
		local info = G.DATA[plant]
		local m = Instance.new("Model")
		m.Name = plant
		local tris = 0
		for _, p in parts do p.Parent = m end
		for i, h in info.hits do
			local b = Instance.new("Part")
			b.Name = "Hit"; b.Anchored = true; b.CanCollide = true; b.CanQuery = true; b.CanTouch = false
			b.CastShadow = false; b.Transparency = 1; b.Material = HIT_MAT[info.cat] or Enum.Material.Plastic
			b.Size = h.s; b.CFrame = CFrame.new(h.c); b.Parent = m
		end
		for _, p in info.pieces do tris += p[3] end
		m.WorldPivot = CFrame.identity
		m:SetAttribute("Kit", G.KIT); m:SetAttribute("Tone", tone); m:SetAttribute("AssetId", id)
		m:SetAttribute("Cat", info.cat); m:SetAttribute("Tris", tris); m:SetAttribute("FileFrame", true)
		m.Parent = f
		table.insert(names, ("%s %d pieces %d tris %d hits"):format(plant, #parts, tris, #info.hits))
	end
	container:Destroy()
	table.sort(names)
	f:SetAttribute("Tone", tone); f:SetAttribute("AssetId", id)
	return ("grove kit (%s, asset %d): %d plants%s\n  %s"):format(tone, id, #names, if bad > 0 then ", " .. bad .. " pieces with no name rule" else "", table.concat(names, "\n  "))
end

function G.place(parent: Instance, name: string, cf: CFrame, scale: number?): Model?
	local t = lib():FindFirstChild(name)
	if not t then warn("GroveKit: no template " .. name .. " (G.import first)"); return nil end
	local m = t:Clone()
	m:SetAttribute("Grove", name)
	m:PivotTo(cf)
	if scale and math.abs(scale - 1) > 1e-3 then m:ScaleTo(scale) end
	m.Parent = parent
	return m
end

function G.count(root: Instance): (number, number, number)
	local tris, pieces, n = 0, 0, 0
	for _, d in root:GetDescendants() do
		if d:IsA("Model") and d:GetAttribute("Grove") then
			n += 1
			local info = G.DATA[d:GetAttribute("Grove")]
			for _, p in (info and info.pieces or {}) do tris += p[3]; pieces += 1 end
		end
	end
	return tris, pieces, n
end

-- ---------------------------------------------------------------- where the plants go
-- each spot: { plant, x, y, z, yaw (degrees), scale? } in the place's own frame (the golf wing: x east, z north,
-- y up from the hall floor; its MiniGameSpot at the floor centre)
G.SPOTS = {}

-- SLAP GOLF's hall on THE GRAND (golf_course.json / HubGolfWing): tall pieces only against walls and partitions, low
-- pieces in the corners and along the gallery's foot; nothing on a lawn, an aisle or a hole's camera line (the tee
-- cameras sit behind the tees: hole 1 west of x -42, hole 3 south of z -24, hole 4 x -28..-22, hole 6 west of x -42
-- at z 23, hole 5 east of x 10 at z 3)
G.SPOTS.golf = {
	-- (the walls' pilaster plinths stand 1.75 proud of the wall line: north z 53.25, west x -58.25, east x 58.25)
	-- the north-west corner pocket (behind hole 9's cup): an L bed on the corner (its north arm stops at x -45.5, short
	-- of hole 9's lawn at -44): the L hedge in the corner, a boxwood run, a privet and grass down the west arm, a privet
	-- between grass on the north arm; the double topiary's pot stands on the floor in the L's inner corner
	{ "CornerHedge", -55.0, 0, 50.3, 90 },
	{ "Boxwood", -55.8, 0, 42.2, 90 },
	{ "RoundPrivet", -55.8, 0, 33.0, 0 },
	{ "FountainGrass", -55.4, 0, 36.6, 140 },
	{ "RoundPrivet", -48.9, 0, 50.8, 35 },
	{ "FountainGrass", -51.6, 0, 52.0, 0 },
	{ "FountainGrass", -46.6, 0, 51.6, 70 },
	{ "DoubleTopiary", -50.4, 0, 45.8, 0 },
	-- against the clubhouse partition's north face: two cypress pots flanking a small bed of grass (hole 6's camera
	-- line z 23 stays clear)
	{ "CypressPot", -56.5, 0, 12.4, 0 },
	{ "CypressPot", -49.5, 0, 12.4, 0 },
	{ "FountainGrass", -53.6, 0, 10.9, 30 },
	{ "FountainGrass", -52.4, 0, 12.6, 200 },
	-- the seats: a round privet in each front-row planter (the walnut pot's rim top is 3.1 up), a topiary and a cypress
	-- at the block's east end, a boxwood run on the north wall short of the stair foot
	{ "RoundPrivet", -0.2, 3.0, 39.0, 20, 0.75 },
	{ "RoundPrivet", 28.4, 3.0, 39.0, 200, 0.75 },
	{ "CypressPot", 32.6, 0, 41.0, 0 },
	{ "DoubleTopiary", 33.0, 0, 50.9, 0 },
	{ "Boxwood", 40.4, 0, 51.05, 0 },
	-- the gallery's foot between hole 4/5 and the columns: boxwood runs behind hole 4's cup and east of hole 5's tee
	-- camera, grass between (column plinths at z -27 and -3 stay clear)
	{ "Boxwood", 31.0, 0, -17.0, 90 },
	{ "Boxwood", 31.0, 0, 7.0, 90 },
	{ "FountainGrass", 31.2, 0, -9.0, 60 },
	{ "FountainGrass", 31.0, 0, 1.5, 250 },
	-- up on the gallery, past hole 7's green (the stair top's landing at z 30-32 stays clear)
	{ "CypressPot", 57.0, 12, 24.5, 0 },
	{ "FountainGrass", 56.4, 12, 19.5, 110 },
	-- south of the clubhouse (hole 1's tee camera sits west of the tee at z -48.5: nothing tall there)
	{ "CypressPot", -56.0, 0, -31.6, 0 },
	{ "CypressPot", -50.4, 0, -31.6, 0 },
	{ "Boxwood", -56.0, 0, -38.2, 90 },
}

-- a spot list's tint: the MeshParts' Color multiplies the kit's vertex colours (white = the upload as it is). The golf
-- hall's warm lamps lifted the quiet greens to lime against its cream walls: a8a89c settles them (12 Dec, tint test)
G.TINT = { golf = "a8a89c" }

-- planter beds under a spot list's plant groups (main, 12 Dec: plants straight on the carpet read as dropped in): a
-- walnut box on a dark foot, a cream cap rail and a bark top, in the golf hall's own woods and cream. Each bed is
-- { x0, x1, z0, z1, y = its floor (default 0), open = a side ("w"/"e"/"s"/"n") that butts another bed: no rail, foot
-- or overhang there, so the pair reads as one L }. A spot on a bed's floor inside it is lifted onto the soil (pots
-- never: they stand on the floor beside the beds)
G.BED = { h = 1.3, cap = 1.48, soil = 1.38, sink = 0.12, over = 0.1, rail = 0.4 }
G.BED_LOOK = { golf = { body = "5b4636", foot = "4a392c", cap = "b5a891", soil = "5a4433" } }
G.BEDS = {
	-- (golf: wall backs stop 0.15 short of the pilaster plinths, the overhang 0.05; every bed clear of golf_course.json's
	-- lawns, the clubhouse, the seats and the stair foot)
	golf = {
		{ -58.0, -53.4, 30.4, 53.0 }, -- the NW corner's west arm
		{ -53.4, -45.5, 48.4, 53.0, open = "w" }, -- its north arm (hole 9's lawn starts at x -44)
		{ -54.5, -51.5, 9.35, 13.6 }, -- between the clubhouse's two cypress pots (its partition's north face z 9.2)
		{ -58.0, -54.0, -43.0, -33.7 }, -- south of the clubhouse (the pots at z -31.6 stay on the floor)
		{ 29.0, 33.0, -21.8, -7.2 }, -- the gallery's foot, south of the column at z -3
		{ 29.0, 33.0, 0.2, 11.8 }, -- and north of it (the column's plinth ends at z -1.4)
		{ 35.6, 45.2, 49.0, 53.0 }, -- the north wall, short of the stair foot (x 52)
		{ 54.6, 58.0, 17.6, 21.4, y = 12 }, -- up on the gallery, past hole 7's green
	},
}

local function bedBox(parent: Instance, name: string, site: CFrame, x0: number, x1: number, y0: number, y1: number, z0: number, z1: number, hex: string, mat: Enum.Material)
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.CanTouch = false
	p.Size = Vector3.new(x1 - x0, y1 - y0, z1 - z0)
	p.CFrame = site * CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
	p.Color = Color3.fromHex(hex)
	p.Material = mat
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = parent
end

function G.bed(parent: Instance, site: CFrame, b: { any }, look: { [string]: string })
	local B = G.BED
	local x0, x1, z0, z1, y = b[1], b[2], b[3], b[4], b.y or 0
	local open = b.open or ""
	local ow, oe, sOpen, nOpen = open:find("w") ~= nil, open:find("e") ~= nil, open:find("s") ~= nil, open:find("n") ~= nil
	local o = B.over
	-- the outer line (an open side stops where its neighbour's overhang ends)
	local ox0, ox1 = if ow then x0 + o else x0 - o, if oe then x1 - o else x1 + o
	local oz0, oz1 = if sOpen then z0 + o else z0 - o, if nOpen then z1 - o else z1 + o
	local W, MAT = Enum.Material.Wood, Enum.Material
	bedBox(parent, "BedFoot", site, ox0, ox1, y, y + 0.22, oz0, oz1, look.foot, W)
	bedBox(parent, "BedBody", site, x0, x1, y + 0.2, y + B.h, z0, z1, look.body, MAT.WoodPlanks)
	local r = B.rail - o
	local c0, c1 = y + B.h - 0.05, y + B.cap
	if not sOpen then bedBox(parent, "BedRail", site, ox0, ox1, c0, c1, oz0, z0 + r, look.cap, MAT.SmoothPlastic) end
	if not nOpen then bedBox(parent, "BedRail", site, ox0, ox1, c0, c1, z1 - r, oz1, look.cap, MAT.SmoothPlastic) end
	local rz0, rz1 = if sOpen then oz0 else z0 + r, if nOpen then oz1 else z1 - r
	if not ow then bedBox(parent, "BedRail", site, ox0, x0 + r, c0, c1, rz0, rz1, look.cap, MAT.SmoothPlastic) end
	if not oe then bedBox(parent, "BedRail", site, x1 - r, ox1, c0, c1, rz0, rz1, look.cap, MAT.SmoothPlastic) end
	local i = r - 0.05 -- the soil tucks 0.05 under the rail
	bedBox(parent, "BedSoil", site, if ow then x0 else x0 + i, if oe then x1 else x1 - i, y + 0.9, y + B.soil,
		if sOpen then z0 else z0 + i, if nOpen then z1 else z1 - i, look.soil, MAT.Ground)
end

local function onBed(beds: { any }?, s: { any }): number
	if not beds or G.DATA[s[1]] == nil or G.DATA[s[1]].cat == "pot" then return 0 end
	for _, b in beds do
		if math.abs((b.y or 0) - s[3]) < 1e-3 and s[2] > b[1] and s[2] < b[2] and s[4] > b[3] and s[4] < b[4] then
			return G.BED.soil - G.BED.sink
		end
	end
	return 0
end

function G.dress(folder: Instance, key: string, site: CFrame): (number, number)
	local old = folder:FindFirstChild(G.FOLDER)
	if old then old:Destroy() end
	local spots = G.SPOTS[key]
	if not spots or #spots == 0 then return 0, 0 end
	local f = Instance.new("Folder")
	f.Name = G.FOLDER
	f:SetAttribute("Kit", G.KIT); f:SetAttribute("Spots", key)
	local n = 0
	local beds = G.BEDS[key]
	for _, s in spots do
		local cf = site * CFrame.new(s[2], s[3] + onBed(beds, s), s[4]) * CFrame.Angles(0, math.rad(s[5] or 0), 0)
		if G.place(f, s[1], cf, s[6]) then n += 1 end
	end
	local tint = G.TINT[key]
	if tint then
		local c = Color3.fromHex(tint)
		for _, d in f:GetDescendants() do
			if d:IsA("MeshPart") then d.Color = c end
		end
	end
	if beds then
		local bf = Instance.new("Folder")
		bf.Name = "Beds"
		for _, b in beds do G.bed(bf, site, b, G.BED_LOOK[key] or G.BED_LOOK.golf) end
		bf.Parent = f
	end
	f.Parent = folder
	local tris = G.count(f)
	f:SetAttribute("Tris", tris)
	return n, tris
end

-- the training back lot (TrainingLot builds it; its L.build calls this at the end when the kit is in the place): two
-- ferns and a fountain grass at the foot of every third round tree (west to east; of the 25, the three picked that stand
-- on the lot's own ground get plants, the rest are on the far ridge with nothing under them), seated by rays on the
-- lot's ground and kept clear of its collision, in LotScenery's own Grove folder. Ground plants only (no hit boxes,
-- under 3 high), so they hide nobody (main, 12 Dec: "every third round tree, as mocked")
G.LOT = { every = 3, rings = { 3.6, 4.6, 5.6 }, plants = { { "Fern", 1 }, { "FountainGrass", 1 }, { "Fern", 0.9 } }, apart = 3 }
function G.dressLot(scenery: Instance, tg: Instance): (number, number)
	local old = scenery:FindFirstChild(G.FOLDER)
	if old then old:Destroy() end
	local trees, crowns = {}, {}
	for _, m in scenery:GetChildren() do
		if m:IsA("Model") and m.Name == "Tree" then
			table.insert(crowns, m)
			local mp = m:FindFirstChildWhichIsA("MeshPart", true)
			if mp and mp.Name:find("^tl_treeRound") then -- (its foot: the box's bottom; a tree's pivot can sit far above it)
				local bcf, bsz = m:GetBoundingBox()
				table.insert(trees, bcf.Position - Vector3.new(0, bsz.Y / 2, 0))
			end
		end
	end
	table.sort(trees, function(a, b) return if math.abs(a.X - b.X) > 0.01 then a.X < b.X else a.Z < b.Z end)
	local f = Instance.new("Folder")
	f.Name = G.FOLDER
	f:SetAttribute("Kit", G.KIT); f:SetAttribute("Spots", "lot")
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Exclude
	local skip = table.clone(crowns)
	table.insert(skip, f)
	rp.FilterDescendantsInstances = skip
	local solids = {}
	for _, n in { "Collision", "Shell", "LotShell" } do
		local c = tg:FindFirstChild(n)
		if c then table.insert(solids, c) end
	end
	local op = OverlapParams.new()
	op.FilterType = Enum.RaycastFilterType.Include
	op.FilterDescendantsInstances = solids
	local function ground(x: number, top: number, z: number): Vector3?
		local o = Vector3.new(x, top, z)
		for _ = 1, 6 do
			local hit = workspace:Raycast(o, Vector3.new(0, -140, 0), rp)
			if not hit then return nil end
			if hit.Instance.CanCollide and hit.Instance.Transparency < 1 and hit.Instance.Name ~= "Hit" then return hit.Position end
			o = hit.Position - Vector3.new(0, 0.05, 0)
		end
		return nil
	end
	local n = 0
	for i, t in trees do
		if (i - 1) % G.LOT.every ~= 0 then continue end
		local here = {}
		for k, pl in G.LOT.plants do
			local info = G.DATA[pl[1]]
			local done = false
			for _, r in G.LOT.rings do
				for a = 0, 7 do
					local ang = math.rad(i * 47 + k * 160 + a * 45)
					local x, z = t.X + r * math.cos(ang), t.Z + r * math.sin(ang)
					local far = true
					for _, q in here do if (q - Vector3.new(x, q.Y, z)).Magnitude < G.LOT.apart then far = false end end
					local g = far and ground(x, t.Y + 60, z)
					if g then
						local sz = info.size * pl[2]
						local cf = CFrame.new(g) * CFrame.Angles(0, ang * 2.3, 0)
						if #workspace:GetPartBoundsInBox(cf * CFrame.new(0, sz.Y / 2 + 0.3, 0), sz * 0.9 - Vector3.new(0, 0.6, 0), op) == 0 then
							if G.place(f, pl[1], cf - Vector3.new(0, 0.1, 0), pl[2]) then n += 1; table.insert(here, g); done = true end
						end
					end
					if done then break end
				end
				if done then break end
			end
		end
	end
	f.Parent = scenery
	local tris = G.count(f)
	f:SetAttribute("Tris", tris)
	return n, tris
end

-- the kit sheet: hedges, pots, shrubs and groundcover in a front row, the five trees behind
G.SHEET_FRONT = { "Boxwood", "CornerHedge", "DoubleTopiary", "CypressPot", "RoundPrivet", "CreepingShrub", "PinkHydrangea", "Winterberry", "FountainGrass", "Fern", "Hosta", "Daisies" }
G.SHEET_BACK = { "OldOak", "SilverBirch", "AutumnMaple", "MountainFir", "MountainFirAlpine" }
function G.sheet(parent: Instance, origin: CFrame): Folder
	local f = Instance.new("Folder")
	f.Name = "GroveSheet"
	local x = 0
	for _, name in G.SHEET_FRONT do
		local w = G.DATA[name].size.X
		G.place(f, name, origin * CFrame.new(x + w / 2, 0, 0))
		x += w + 2.5
	end
	local fx = x
	x = 0
	for _, name in G.SHEET_BACK do
		local w = G.DATA[name].size.X
		G.place(f, name, origin * CFrame.new(x + w / 2 + (fx - 96) / 2, 0, -22))
		x += w + 3
	end
	f.Parent = parent
	return f
end

return G
