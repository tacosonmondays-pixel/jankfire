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
	-- the north-west corner pocket (behind hole 9's cup): an L hedge in the corner, a boxwood run down the west wall, a
	-- double topiary and a privet, fountain grass at their feet
	{ "CornerHedge", -55.0, 0, 50.3, 90 },
	{ "Boxwood", -56.6, 0, 42.2, 90 },
	{ "DoubleTopiary", -50.5, 0, 46.5, 0 },
	{ "RoundPrivet", -50.0, 0, 39.0, 35 },
	{ "FountainGrass", -51.6, 0, 51.6, 0 },
	{ "FountainGrass", -47.2, 0, 51.4, 70 },
	{ "FountainGrass", -53.2, 0, 37.0, 140 },
	{ "FountainGrass", -46.6, 0, 43.5, 200 },
	-- against the clubhouse partition's north face: two cypress pots and grass (hole 6's camera line z 23 stays clear)
	{ "CypressPot", -56.5, 0, 12.4, 0 },
	{ "CypressPot", -49.5, 0, 12.4, 0 },
	{ "FountainGrass", -53.0, 0, 11.6, 30 },
	{ "RoundPrivet", -56.3, 0, 32.6, 0 },
	-- the seats: a round privet in each front-row planter (the walnut pot's rim top is 3.1 up), a topiary and a cypress
	-- at the block's east end, a boxwood run on the north wall short of the stair foot
	{ "RoundPrivet", -0.2, 3.0, 39.0, 20, 0.75 },
	{ "RoundPrivet", 28.4, 3.0, 39.0, 200, 0.75 },
	{ "CypressPot", 32.6, 0, 41.0, 0 },
	{ "DoubleTopiary", 33.0, 0, 50.9, 0 },
	{ "Boxwood", 40.4, 0, 51.3, 0 },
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
	{ "Boxwood", -56.2, 0, -38.2, 90 },
}

-- a spot list's tint: the MeshParts' Color multiplies the kit's vertex colours (white = the upload as it is). The golf
-- hall's warm lamps lifted the quiet greens to lime against its cream walls: a8a89c settles them (12 Dec, tint test)
G.TINT = { golf = "a8a89c" }

function G.dress(folder: Instance, key: string, site: CFrame): (number, number)
	local old = folder:FindFirstChild(G.FOLDER)
	if old then old:Destroy() end
	local spots = G.SPOTS[key]
	if not spots or #spots == 0 then return 0, 0 end
	local f = Instance.new("Folder")
	f.Name = G.FOLDER
	f:SetAttribute("Kit", G.KIT); f:SetAttribute("Spots", key)
	local n = 0
	for _, s in spots do
		local cf = site * CFrame.new(s[2], s[3], s[4]) * CFrame.Angles(0, math.rad(s[5] or 0), 0)
		if G.place(f, s[1], cf, s[6]) then n += 1 end
	end
	local tint = G.TINT[key]
	if tint then
		local c = Color3.fromHex(tint)
		for _, d in f:GetDescendants() do
			if d:IsA("MeshPart") then d.Color = c end
		end
	end
	f.Parent = folder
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
