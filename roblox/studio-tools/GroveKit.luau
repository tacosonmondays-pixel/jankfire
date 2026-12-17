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

-- SUBURB: CUL-DE-SAC (Map.SuburbV2, origin 0, 0, 102000; WebArena.build dresses it at its end). Every spot checked
-- offline against the layout's own hit boxes (suburb2_layout HIT_SOLID/HIT_ROT: nothing solid in a plant's box, lawn
-- under it, no pool). The front hedges' old look is out of the kit (suburb2_models.py SUBURB_GROVE=1, the hedge patch
-- in WebArena's W.PATCHES); their hit boxes stay the layout's, so cover is as it was: G.NOHIT drops the kit's own
G.SPOTS.SuburbV2 = {
	-- the eight low front hedges (8 or 6 x 3 x 1.2): boxwood one for one, at the hedge's own height (2.95 to its 3)
	{ "Boxwood", -80.0, 0, -20.0, 0, 0.95 },
	{ "Boxwood", 80.0, 0, -20.0, 0, 0.95 },
	{ "Boxwood", -80.0, 0, 20.0, 0, 0.95 },
	{ "Boxwood", 80.0, 0, 20.0, 0, 0.95 },
	{ "Boxwood", -33.0, 0, -35.6, 0, 0.95 },
	{ "Boxwood", 33.0, 0, -35.6, 0, 0.95 },
	{ "Boxwood", -21.0, 0, 35.6, 0, 0.95 },
	{ "Boxwood", 21.0, 0, 35.6, 0, 0.95 },
	-- at their ends, low flowers (all under 2.4 high, no hit boxes): a small hydrangea and daisies at the long ones,
	-- a hosta and daisies at the short ones; every spot mirrored, as the map is
	{ "PinkHydrangea", -74.3, 0, -20.0, 30, 0.6 },
	{ "PinkHydrangea", 74.3, 0, -20.0, 150, 0.6 },
	{ "Daisies", -85.5, 0, -20.0, 90 },
	{ "Daisies", 85.5, 0, -20.0, 90 },
	{ "PinkHydrangea", -74.3, 0, 20.0, 200, 0.6 },
	{ "PinkHydrangea", 74.3, 0, 20.0, 340, 0.6 },
	{ "Daisies", -85.5, 0, 20.0, 270 },
	{ "Daisies", 85.5, 0, 20.0, 270 },
	{ "Hosta", -28.0, 0, -35.6, 0 },
	{ "Hosta", 28.0, 0, -35.6, 180 },
	{ "Daisies", -37.5, 0, -35.6, 90 },
	{ "Daisies", 37.5, 0, -35.6, 90 },
	{ "Hosta", -16.0, 0, 35.6, 180 },
	{ "Hosta", 16.0, 0, 35.6, 0 },
	{ "Daisies", -25.5, 0, 35.6, 270 },
	{ "Daisies", 25.5, 0, 35.6, 270 },
	-- two autumn maples in the north yards and two silver birches in the south yards' far corners, one of each per side
	-- (their trunks keep the kit's hit box: thin cover, like the map's own trees)
	{ "AutumnMaple", -120.0, 0, -70.0, 20 },
	{ "AutumnMaple", 120.0, 0, -70.0, 160 },
	{ "SilverBirch", -140.0, 0, 95.0, 60, 1.2 },
	{ "SilverBirch", 140.0, 0, 95.0, 120, 1.2 },
}

-- a spot list's plants that keep the place's own hit boxes instead of the kit's (the kit's "Hit" boxes are dropped)
G.NOHIT = { SuburbV2 = { Boxwood = true, PinkHydrangea = true } }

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
		local m = G.place(f, s[1], cf, s[6])
		if m then
			n += 1
			if G.NOHIT[key] and G.NOHIT[key][s[1]] then
				for _, d in m:GetDescendants() do if d.Name == "Hit" then d:Destroy() end end
			end
		end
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

-- ---------------------------------------------------------------- THE CHRISTMAS TREE (12 Dec 2026)
-- Main: "Mountain Fir Alpine as the Christmas tree in THE GRAND hub, as part of the Christmas event ... make sure it can
-- be switched off when the event ends". The kit's MountainFirAlpine at x1.45 (about 33 high with its star, 20 across) on a wooden stand
-- with a cream skirt, presents round its foot, baubles on its branch tips, a spiral of warm lights and a faceted gold
-- star (asset G.XMAS.star, a plain mesh: scratchpad star.py). The spots below are the fir's own branch tips, measured
-- from the kit's mesh (its outer shell by height and angle, in the kit's frame: the file's (-x, y, -z), rbxglb's
-- PRE_TURN). The spot: hub-rotunda-rework's pick, the rotunda's north-east quarter, beside the doorway-to-platform path (nudged:
-- see G.XMAS.at).
-- It is a TEMPLATE: G.xmasTemplate() puts it in ServerStorage.EventDecor.XmasTree, pivoted at its spot, and the server
-- script XmasTree.server stands a copy in workspace.Map.Hub.Grand while EventConfig.live("xmas"); it goes by itself when
-- the event ends (7 Jan 2027 00:00 UTC), and ServerStorage.EventDecor's attribute Off = true takes it down by hand.
--   (Edit) local G = require(game.ServerStorage.PolishBackup.GroveKit:Clone()); print(G.xmasTemplate())
G.XMAS = {
	-- (hub-rotunda-rework's spot -1785.5, 240, -41981.5, moved 1.6 out from the dome's centre and the fir turned 120, at
	-- x1.45: boughs, baubles and lights miss the gallery's underside (14.6 up, from 31 out) by 0.57 and the crown ring
	-- (24.8 up, 11 to 20.4 out) by 2.2, and the stand misses the dais's step (radius 21.44) by 0.54. at x1.6 no spot clears all three)
	at = CFrame.new(-1784.52, 240, -41980.25), scale = 1.45, yaw = 120, event = "xmas",
	star = 72556464267038, starR = 1.35,
	baubles = {
		{ -4.32, 2.69, 0.39 }, { 3.79, 3.62, -4.82 }, { -0.77, 3.36, 5.05 }, { -3.13, 3.41, -4.66 },
		{ 6.68, 3.77, 0.31 }, { -5.17, 5.23, 2.86 }, { 0.4, 4.83, -5.28 }, { 1.71, 4.83, 5.47 },
		{ -5.57, 4.75, -2.14 }, { 5.06, 4.89, -3.33 }, { -2.92, 7.29, 4.61 }, { -2.26, 7.36, -4.43 },
		{ 4.1, 7.55, 1.97 }, { -4.45, 7.18, 1.29 }, { 2.54, 9.39, -4.08 }, { 0.55, 9.12, 3.35 },
		{ -4.21, 9.19, -3.18 }, { 3.49, 9.94, -0.45 }, { -2.19, 11.83, 2.24 }, { 0.71, 11.68, -3.51 },
		{ 2.0, 11.34, 3.09 }, { -2.16, 13.68, -0.38 }, { 2.28, 14.37, -1.09 }, { -0.25, 13.62, 2.56 },
		{ -1.0, 16.1, -1.4 }, { 1.89, 16.15, 0.49 }, { -1.37, 17.65, 0.61 },
	},
	lights = {
		{ -3.96, 3.16, -1.31 }, { -3.22, 3.16, -2.08 }, { -1.41, 3.55, -4.03 }, { 0.5, 3.85, -5.54 },
		{ 2.66, 3.88, -4.66 }, { 3.59, 4.71, -4.19 }, { 5.74, 4.6, -2.1 }, { 6.02, 4.98, 0.3 },
		{ 5.56, 4.78, 2.05 }, { 4.61, 5.43, 3.37 }, { 3.38, 5.62, 4.38 }, { -0.77, 5.66, 5.75 },
		{ -2.03, 5.58, 6.31 }, { -3.39, 6.0, 4.7 }, { -4.57, 6.04, 2.24 }, { -5.48, 6.12, 1.51 },
		{ -4.97, 6.59, -0.3 }, { -3.69, 7.11, -2.82 }, { -3.21, 7.11, -3.91 }, { -0.56, 7.8, -4.79 },
		{ 1.42, 7.8, -4.12 }, { 2.12, 7.8, -3.27 }, { 3.71, 8.44, -3.16 }, { 3.84, 8.72, -0.5 },
		{ 4.67, 8.24, 0.62 }, { 3.59, 8.76, 1.45 }, { 1.6, 8.6, 1.86 }, { 0.71, 9.03, 2.33 },
		{ -1.1, 9.53, 3.74 }, { -2.35, 9.83, 2.83 }, { -2.91, 9.94, 2.45 }, { -3.59, 9.92, 1.24 },
		{ -4.03, 9.97, -0.46 }, { -3.57, 10.7, -1.57 }, { -3.15, 10.69, -2.39 }, { -1.76, 10.91, -2.49 },
		{ -0.33, 11.1, -2.95 }, { 2.13, 11.69, -3.61 }, { 3.0, 11.4, -3.09 }, { 4.23, 11.69, -1.91 },
		{ 4.01, 12.21, -0.34 }, { 2.79, 11.97, 1.11 }, { 2.13, 12.2, 1.9 }, { 1.86, 12.64, 2.51 },
		{ 1.13, 12.66, 2.95 }, { -0.88, 13.15, 2.87 }, { -1.91, 13.53, 2.59 }, { -2.27, 14.01, 1.46 },
		{ -2.63, 13.87, 0.21 }, { -2.01, 14.14, -1.17 }, { -1.31, 14.44, -1.36 }, { -0.44, 14.59, -1.1 },
		{ 0.27, 15.22, -1.95 }, { 1.51, 15.55, -2.1 }, { 2.23, 15.3, -0.99 }, { 2.55, 15.39, -0.17 },
		{ 1.08, 16.02, 1.47 }, { 0.77, 16.82, 1.52 }, { 0.13, 16.92, 1.7 }, { -0.51, 17.09, 1.6 },
		{ -1.7, 18.16, 0.04 }, { -1.52, 17.86, -0.66 }, { -1.05, 17.82, -1.07 }, { -0.42, 18.05, -1.07 },
		{ 0.29, 18.42, -1.15 }, { 0.45, 18.96, -0.67 }, { 0.27, 19.65, 0.02 },
	},
	top = { -0.06, 21.3, -0.13 },
	ballD = 0.84, lightD = 0.26,
	balls = { { "8c2a2a", "SmoothPlastic", 0.12 }, { "b9964d", "Metal", 0.2 }, { "e8dfca", "SmoothPlastic", 0.08 } },
	light = "ffd29a",
	-- (kit units: x1.45 in the hub) the stand over the fir's root blob (radius 1.93, 0.9 high), the skirt, the presents
	stand = { r = 2.15, h = 1.0, body = "5b4636", rail = "b5a891", soil = "5a4433", skirt = "e3d9c6", skirtR = 2.35 },
	-- (only on the side away from the dais, whose step is half a stud from the stand)
	presents = {
		{ 3.2, 67, Vector3.new(1.2, 0.9, 1.2), "8c2a2a", "e8dfca" }, { 3.3, 109, Vector3.new(0.9, 1.3, 0.9), "2f4a3a", "c9a14a" },
		{ 3.2, 151, Vector3.new(1.5, 0.7, 1.0), "e8dfca", "8c2a2a" }, { 3.4, 193, Vector3.new(1.0, 1.0, 1.0), "a8865f", "8c2a2a" },
		{ 3.1, 235, Vector3.new(0.8, 0.6, 1.3), "2f4a3a", "e8dfca" }, { 3.3, 277, Vector3.new(1.3, 1.1, 0.9), "8c2a2a", "c9a14a" },
	},
}

local function xpart(parent: Instance, name: string, shape: Enum.PartType?, size: Vector3, cf: CFrame, hexc: string, mat: Enum.Material, solid: boolean): Part
	local p = Instance.new("Part")
	p.Name = name
	if shape then p.Shape = shape end
	p.Size = size; p.CFrame = cf; p.Color = Color3.fromHex(hexc); p.Material = mat
	p.Anchored = true; p.CanCollide = solid; p.CanQuery = solid; p.CanTouch = false
	p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end

-- the dressed tree as one Model at cf (the fir's ground centre), built at the kit's size and then scaled as one
function G.xmasTree(parent: Instance, cf: CFrame, scale: number?): Model
	local X = G.XMAS
	local m = Instance.new("Model")
	m.Name = "XmasTree"
	local at = CFrame.new(0, 0, 0)
	local fir = G.place(m, "MountainFirAlpine", at)
	assert(fir, "GroveKit: no MountainFirAlpine (G.import first)")
	local d = Instance.new("Folder"); d.Name = "Decor"; d.Parent = m
	-- the stand, the rail round its top, the skirt on the floor
	local S = X.stand
	xpart(d, "Stand", Enum.PartType.Cylinder, Vector3.new(S.h, S.r * 2, S.r * 2), at * CFrame.new(0, S.h / 2, 0) * CFrame.Angles(0, 0, math.rad(90)), S.body, Enum.Material.WoodPlanks, true)
	xpart(d, "StandRail", Enum.PartType.Cylinder, Vector3.new(0.14, S.r * 2 + 0.16, S.r * 2 + 0.16), at * CFrame.new(0, S.h - 0.05, 0) * CFrame.Angles(0, 0, math.rad(90)), S.rail, Enum.Material.SmoothPlastic, false)
	xpart(d, "StandSoil", Enum.PartType.Cylinder, Vector3.new(0.14, S.r * 2 - 0.4, S.r * 2 - 0.4), at * CFrame.new(0, S.h - 0.02, 0) * CFrame.Angles(0, 0, math.rad(90)), S.soil, Enum.Material.Ground, false)
	xpart(d, "Skirt", Enum.PartType.Cylinder, Vector3.new(0.12, S.skirtR * 2, S.skirtR * 2), at * CFrame.new(0, 0.06, 0) * CFrame.Angles(0, 0, math.rad(90)), S.skirt, Enum.Material.Fabric, false)
	-- the presents: a box, two ribbons round it (the second a hair taller: no shared top face) and a bow
	for i, g in X.presents do
		local a = math.rad(g[2])
		local sz: Vector3 = g[3]
		local pcf = at * CFrame.new(g[1] * math.cos(a), sz.Y / 2, g[1] * math.sin(a)) * CFrame.Angles(0, -a + math.rad(15 * i), 0)
		xpart(d, "Present", nil, sz, pcf, g[4], Enum.Material.SmoothPlastic, true)
		xpart(d, "Ribbon", nil, Vector3.new(sz.X + 0.04, sz.Y + 0.04, 0.18), pcf, g[5], Enum.Material.Fabric, false)
		xpart(d, "Ribbon", nil, Vector3.new(0.18, sz.Y + 0.06, sz.Z + 0.04), pcf, g[5], Enum.Material.Fabric, false)
		for k = -1, 1, 2 do
			xpart(d, "Bow", nil, Vector3.new(0.42, 0.14, 0.2), pcf * CFrame.new(0.17 * k, sz.Y / 2 + 0.1, 0) * CFrame.Angles(0, 0, math.rad(-28 * k)), g[5], Enum.Material.Fabric, false)
		end
	end
	-- the baubles on the branch tips, three looks in turn
	for i, b in X.baubles do
		local look = X.balls[(i - 1) % #X.balls + 1]
		local p = xpart(d, "Bauble", Enum.PartType.Ball, Vector3.one * X.ballD, at * CFrame.new(b[1], b[2], b[3]), look[1], Enum.Material[look[2]], false)
		p.Reflectance = look[3]; p.CastShadow = false
	end
	-- the lights: a spiral on the tips
	for _, l in X.lights do
		local p = xpart(d, "Light", Enum.PartType.Ball, Vector3.one * X.lightD, at * CFrame.new(l[1], l[2], l[3]), X.light, Enum.Material.Neon, false)
		p.CastShadow = false
	end
	-- the star on the top
	local ok, box = pcall(function() return game:GetService("InsertService"):LoadAsset(X.star) end)
	assert(ok and box, "GroveKit: the star (asset " .. X.star .. ") didn't load: " .. tostring(box))
	local star = box:FindFirstChildWhichIsA("MeshPart", true)
	assert(star, "GroveKit: no MeshPart in the star asset")
	local k = X.starR * 2 / math.max(star.Size.X, star.Size.Y)
	star.Size = star.Size * k
	star.Name = "Star"; star.Material = Enum.Material.Metal; star.Color = Color3.fromHex("c9a14a"); star.Reflectance = 0.15
	star.Anchored = true; star.CanCollide = false; star.CanQuery = false; star.CanTouch = false; star.CastShadow = false
	star.CFrame = at * CFrame.new(X.top[1], X.top[2] + X.starR * 0.3, X.top[3])
	star.Parent = d
	box:Destroy()
	m.WorldPivot = at
	m:PivotTo(cf * CFrame.Angles(0, math.rad(X.yaw), 0))
	local sc = scale or X.scale
	if math.abs(sc - 1) > 1e-3 then m:ScaleTo(sc) end
	-- the glow (after the scale, so the ranges are the hub's): one warm light in the crown, one at the star
	local glow = Instance.new("PointLight"); glow.Color = Color3.fromHex(X.light); glow.Brightness = 0.7; glow.Range = 16; glow.Shadows = false
	local core = Instance.new("Part"); core.Name = "Glow"; core.Transparency = 1; core.Size = Vector3.one
	core.Anchored = true; core.CanCollide = false; core.CanQuery = false; core.CanTouch = false
	core.CFrame = cf * CFrame.new(0, 9 * sc, 0); core.Parent = d; glow.Parent = core
	local sl = Instance.new("PointLight"); sl.Color = Color3.fromHex("ffe2a8"); sl.Brightness = 0.9; sl.Range = 10; sl.Shadows = false; sl.Parent = star
	m:SetAttribute("Event", X.event)
	m.Parent = parent
	return m
end

-- the template the event switch uses: ServerStorage.EventDecor.XmasTree (replaced), at its spot
function G.xmasTemplate(): string
	local SS = game:GetService("ServerStorage")
	local f = SS:FindFirstChild("EventDecor")
	if not f then f = Instance.new("Folder"); f.Name = "EventDecor"; f.Parent = SS end
	local old = f:FindFirstChild("XmasTree")
	if old then old:Destroy() end
	local m = G.xmasTree(f, G.XMAS.at, G.XMAS.scale)
	local n = 0
	for _, x in m:GetDescendants() do if x:IsA("BasePart") then n += 1 end end
	return ("XmasTree template: %d parts, %d baubles, %d lights, at %s x%.1f"):format(n, #G.XMAS.baubles, #G.XMAS.lights, tostring(G.XMAS.at.Position), G.XMAS.scale)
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
