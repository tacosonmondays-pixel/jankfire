--!strict
-- SLAP GOLF's nine-hole course in THE GRAND's golf wing (3 Dec 2026, the owner: "Can the mini golf mode room be a lot
-- larger with an actual course mini game in mind? Maybe teleporters strong vent gusts etc? So it's like a fun and
-- challenging thing"). Every number is in shared/GolfCourse.luau (made from tools/roblox/golf_course.json; the plan
-- sheet is drawn from the same file). MiniGolf runs the round (turns, cards, the dummies) and asks this module about
-- the course: build it, where a hole's tee and cup are, the ground under a point, which way to aim, the hazards each
-- step, and whether a flying dummy is in the cup, out, or still going.
-- the course is built at run time in the golf marker's frame (x east, z north, y up from the hall's floor), into the
-- table's own model (so it shows and hides with the hub). the room round it (walls, roof, the gallery's slab, the
-- clubhouse) is the hub builder's (studio-tools/HubGolfWing.luau), from the same data.
-- hazards act on the whole dummy (every part's velocity, on the server, which owns the dummies), and only while a round
-- runs: the bars and gates move on the server's clock (so a rhythm can be learnt), the belts carry, the vents lift,
-- the sand drags, the bumpers kick, the gates teleport with the speed kept. a dummy in water or out of a hole's bounds
-- goes back to where it was hit from, +1 (MiniGolf.finishShot "oob").
local Wing = {}

-- ------------------------------------------------------------------ the look: a quiet base, colour only on features
local C = {
	-- (sage, the mown stripes barely there: the critic, 4 Dec; round 8: deeper, the lamps' pools bleached the pale sage white)
	-- (round 11: the lime felt and yellow sand the loudest things in the room: a deeper, quieter felt)
	lawnA = Color3.fromRGB(80, 112, 68), lawnB = Color3.fromRGB(75, 106, 64),
	-- (critic round 6: tan beds, tan rails, tan floor: the trays melted into the floor) walnut beds, the courses read as furniture
	bed = Color3.fromRGB(91, 70, 54), bedTop = Color3.fromRGB(214, 206, 190), rail = Color3.fromRGB(74, 52, 36), stone = Color3.fromRGB(150, 143, 132),
	-- (critic round 7: the cream rails read as pool noodles, the courses melted into the room) dark walnut rails, each hole a
	-- billiard-style table
	sand = Color3.fromRGB(146, 127, 94), water = Color3.fromRGB(70, 124, 150), poolFloor = Color3.fromRGB(46, 70, 84),
	belt = Color3.fromRGB(52, 56, 64), roller = Color3.fromRGB(150, 154, 160), chevron = Color3.fromRGB(226, 172, 72),
	-- (critic round 6: red bumpers broke the quiet palette) walnut drums with brass tops
	-- (round 7: honey oak off the walnut rails; round 8: too much amber, the flags lost their pop: a mid oak, a dull brass)
	-- (round 9: everything the same walnut, the play pieces melted into the rails: pale bodies, walnut caps)
	-- (round 10: the cream read as raw lumber, louder than the flags: a smooth softer cream, flat walnut slab caps)
	bumper = Color3.fromRGB(210, 190, 152), bumperCap = Color3.fromRGB(90, 54, 32), bumperBase = Color3.fromRGB(74, 52, 36),
	-- (11 Dec, critic round 3: too many colours, no single accent: the gates cream, the bars walnut; amber tips/chevrons
	-- and the red bumpers the only strong colours on the floor)
	spinHub = Color3.fromRGB(92, 78, 62), spinBar = Color3.fromRGB(210, 190, 152), spinArm = Color3.fromRGB(150, 108, 68), spinTip = Color3.fromRGB(226, 172, 72),
	-- (round 6: rail-coloured pockets read as loose rail offcuts; round 7: cream gates raw boxes; round 10: cream pockets
	-- marshmallows: a dark walnut housing with a round end, the smooth cream gate sliding out of it)
	-- (round 13: walnut gates read as more rail: the moving pieces a honey oak)
	gate = Color3.fromRGB(150, 108, 68), pocket = Color3.fromRGB(90, 54, 32),
	-- (11 Dec, critic round 2: one cheek read milky, the cyan streamers like debug lines, the black frame harsh) even
	-- clear glass, cream ribbons, a dark bronze frame with round posts
	grille = Color3.fromRGB(58, 62, 70), ventWall = Color3.fromRGB(214, 220, 218), streamer = Color3.fromRGB(232, 224, 206),
	ventFrame = Color3.fromRGB(92, 78, 62), cupRim = Color3.fromRGB(126, 106, 69), -- (round 7: the cups read as stickers: a brass ring; round 8 duller)
	ramp = Color3.fromRGB(78, 108, 66), -- (round 9: hole 8's ramp tier read bleached mint)
	-- (round 7: the tee a beige oval sticker: a darker turf mat; round 8: the dark ovals read as more holes: a raised
	-- turf mat on a walnut edge)
	tee = Color3.fromRGB(52, 78, 46), rim = Color3.fromRGB(236, 232, 224), hole = Color3.fromRGB(26, 29, 32),
	flag = Color3.fromRGB(255, 196, 61), plaque = Color3.fromRGB(46, 50, 58), plaqueText = Color3.fromRGB(240, 236, 228),
	-- (round 8: the grey PAR posts read as tombstones) walnut posts, cream numbers
	post = Color3.fromRGB(91, 70, 54), postText = Color3.fromRGB(232, 223, 200), postPar = Color3.fromRGB(122, 92, 52),
	tele = { Color3.fromRGB(124, 102, 168), Color3.fromRGB(78, 142, 136), Color3.fromRGB(186, 116, 94) }, -- (matte, one colour a pair: no neon bars)
}
local SP, Glass, Neon, Metal, Wood, Sand = Enum.Material.SmoothPlastic, Enum.Material.Glass, Enum.Material.Neon,
	Enum.Material.DiamondPlate, Enum.Material.Wood, Enum.Material.Sand

local RAIL_OUT = 0.55 -- (a rail's middle this far outside its lawn's edge)
local BED_LIP = 1.2 -- (the bed this far out round a lawn's railed sides)

-- ------------------------------------------------------------------ parts
local function mk(parent: Instance, name: string, cf: CFrame, size: Vector3, color: Color3, props: { [string]: any }?): BasePart
	local p = Instance.new("Part")
	p.Name = name; p.Anchored = true; p.Size = size; p.CFrame = cf; p.Color = color; p.Material = SP
	p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
	p.CanCollide = true; p.CanQuery = true; p.CanTouch = false
	if props then for k, v in props do (p :: any)[k] = v end end
	p.Parent = parent
	return p
end
local function cyl(parent: Instance, name: string, a: Vector3, b: Vector3, r: number, color: Color3, props: { [string]: any }?): BasePart
	local len = (b - a).Magnitude
	local p = mk(parent, name, CFrame.lookAt((a + b) / 2, b) * CFrame.Angles(0, math.pi / 2, 0), Vector3.new(len, r * 2, r * 2), color, props)
	p.Shape = Enum.PartType.Cylinder
	return p
end
-- a standing round thing, its middle at `at` (y up)
local function disc(parent: Instance, name: string, at: CFrame, r: number, h: number, color: Color3, props: { [string]: any }?): BasePart
	local p = mk(parent, name, at * CFrame.Angles(0, 0, math.pi / 2), Vector3.new(h, r * 2, r * 2), color, props)
	p.Shape = Enum.PartType.Cylinder
	return p
end
local function gui(part: BasePart, face: Enum.NormalId, pps: number): SurfaceGui
	local g = Instance.new("SurfaceGui")
	g.Face = face; g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud; g.PixelsPerStud = pps; g.LightInfluence = 0
	g.Parent = part
	return g
end
local function label(parent: Instance, text: string, color: Color3, pos: UDim2, size: UDim2, font: Enum.Font?): TextLabel
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1; t.Position = pos; t.Size = size; t.Text = text; t.TextScaled = true
	t.Font = font or Enum.Font.GothamBlack; t.TextColor3 = color
	t.Parent = parent
	return t
end

-- rect maths: { x0, x1, z0, z1 } with x0 < x1, z0 < z1
type Rect = { number }
local function norm(r: { number }): Rect
	return { math.min(r[1], r[2]), math.max(r[1], r[2]), math.min(r[3], r[4]), math.max(r[3], r[4]) }
end
-- a minus b: up to four rects
local function minus(a: Rect, b: Rect): { Rect }
	local x0, x1, z0, z1 = math.max(a[1], b[1]), math.min(a[2], b[2]), math.max(a[3], b[3]), math.min(a[4], b[4])
	if x0 >= x1 or z0 >= z1 then return { a } end
	local out = {}
	if a[3] < z0 then table.insert(out, { a[1], a[2], a[3], z0 }) end
	if z1 < a[4] then table.insert(out, { a[1], a[2], z1, a[4] }) end
	if a[1] < x0 then table.insert(out, { a[1], x0, z0, z1 }) end
	if x1 < a[2] then table.insert(out, { x1, a[2], z0, z1 }) end
	return out
end
local function cut(pieces: { Rect }, holes: { Rect }): { Rect }
	for _, h in holes do
		local nxt = {}
		for _, p in pieces do for _, q in minus(p, h) do table.insert(nxt, q) end end
		pieces = nxt
	end
	return pieces
end
local function inRect(r: Rect, x: number, z: number, m: number?): boolean
	local e = m or 0
	return x >= r[1] - e and x <= r[2] + e and z >= r[3] - e and z <= r[4] + e
end

-- ------------------------------------------------------------------ building
type Ctx = { T: any, cf: CFrame, f: Model }
local function P(K: Ctx, x: number, y: number, z: number): Vector3 return K.cf:PointToWorldSpace(Vector3.new(x, y, z)) end
local function at(K: Ctx, x: number, y: number, z: number): CFrame return K.cf * CFrame.new(x, y, z) end
-- a box from local corners (x0..x1, y0..y1, z0..z1)
local function box(K: Ctx, parent: Instance, name: string, x0: number, x1: number, y0: number, y1: number, z0: number, z1: number, color: Color3, props: { [string]: any }?): BasePart
	return mk(parent, name, at(K, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), Vector3.new(math.abs(x1 - x0), math.abs(y1 - y0), math.abs(z1 - z0)), color, props)
end

-- a lawn piece in mown stripes 3 studs wide across its longer side (the stripes' tone by where they are in the hall,
-- so pieces side by side keep the rhythm)
local function lawn(K: Ctx, f: Instance, r: Rect, y: number)
	local alongX = (r[2] - r[1]) >= (r[4] - r[3])
	local a0, a1 = if alongX then r[1] else r[3], if alongX then r[2] else r[4]
	local s = math.floor(a0 / 3) * 3
	while s < a1 - 0.01 do
		local b0, b1 = math.max(a0, s), math.min(a1, s + 3)
		if b1 - b0 > 0.02 then
			local col = if (math.floor(s / 3) % 2 == 0) then C.lawnA else C.lawnB
			-- (turn 8: the gallery's lawns, nearer the roof's light, still read lemon next to the floor's: a shade darker up there)
			if y > 6 then col = col:Lerp(Color3.fromRGB(60, 74, 52), 0.3) end
			if alongX then box(K, f, "Lawn", b0, b1, y - 0.2, y, r[3], r[4], col)
			else box(K, f, "Lawn", r[1], r[2], y - 0.2, y, b0, b1, col) end
		end
		s += 3
	end
end

-- a rail: a round wooden rod along a lawn's edge with a taller unseen box that does the bumping
local function rail(K: Ctx, f: Instance, a: Vector3, b: Vector3, y: number)
	if (b - a).Magnitude < 0.3 then return end
	local A, B = P(K, a.X, y + 0.45, a.Z), P(K, b.X, y + 0.45, b.Z)
	cyl(f, "Rail", A, B, 0.55, C.rail, { Material = Wood })
	local mid = (A + B) / 2
	local bx = mk(f, "RailBox", CFrame.lookAt(mid, B) * CFrame.new(0, 0.9, 0), Vector3.new(1.1, 3.2, (B - A).Magnitude + 1.1), C.rail,
		{ Transparency = 1, CanQuery = false, CanTouch = true, CastShadow = false })
	bx:SetAttribute("GolfRail", true)
end
-- the rails round a lawn rect: every side not in `open`, less the gaps along it
local function rails(K: Ctx, f: Instance, r: Rect, y: number, open: string, gaps: { any })
	local o = RAIL_OUT
	local sides = {
		s = { Vector3.new(r[1] - o, 0, r[3] - o), Vector3.new(r[2] + o, 0, r[3] - o), "x" },
		n = { Vector3.new(r[1] - o, 0, r[4] + o), Vector3.new(r[2] + o, 0, r[4] + o), "x" },
		w = { Vector3.new(r[1] - o, 0, r[3] - o), Vector3.new(r[1] - o, 0, r[4] + o), "z" },
		e = { Vector3.new(r[2] + o, 0, r[3] - o), Vector3.new(r[2] + o, 0, r[4] + o), "z" },
	}
	for side, s in sides do
		if string.find(open, side, 1, true) then continue end
		local a, b = s[1] :: Vector3, s[2] :: Vector3
		local spans = { { if s[3] == "x" then a.X else a.Z, if s[3] == "x" then b.X else b.Z } }
		for _, gp in gaps do
			if gp[1] ~= side then continue end
			local nxt = {}
			for _, sp in spans do
				if gp[3] <= sp[1] or gp[2] >= sp[2] then table.insert(nxt, sp); continue end
				if gp[2] > sp[1] then table.insert(nxt, { sp[1], gp[2] }) end
				if gp[3] < sp[2] then table.insert(nxt, { gp[3], sp[2] }) end
			end
			spans = nxt
		end
		for _, sp in spans do
			if s[3] == "x" then rail(K, f, Vector3.new(sp[1], 0, a.Z), Vector3.new(sp[2], 0, a.Z), y)
			else rail(K, f, Vector3.new(a.X, 0, sp[1]), Vector3.new(a.X, 0, sp[2]), y) end
		end
	end
end

-- a wedge from local (x0..x1) across, rising from height y0 at z = zLow to y1 at z = zHigh (checked with a ray, so the
-- wedge's own way round doesn't matter)
local function ramp(K: Ctx, f: Instance, name: string, x0: number, x1: number, zLow: number, zHigh: number, y0: number, y1: number, color: Color3): BasePart
	local w = Instance.new("WedgePart")
	w.Name = name; w.Anchored = true; w.Material = SP; w.Color = color
	w.TopSurface = Enum.SurfaceType.Smooth; w.BottomSurface = Enum.SurfaceType.Smooth
	w.Size = Vector3.new(math.abs(x1 - x0), y1 - y0, math.abs(zHigh - zLow))
	local zm = (zLow + zHigh) / 2
	w.CFrame = at(K, (x0 + x1) / 2, (y0 + y1) / 2, zm)
	w.Parent = f
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { w }
	local function hAt(z: number): number
		local o = P(K, (x0 + x1) / 2, y1 + 5, z)
		local hit = workspace:Raycast(o, Vector3.new(0, -(y1 - y0 + 10), 0), params)
		return if hit then hit.Position.Y else -math.huge
	end
	local d = if zHigh > zLow then 0.3 else -0.3
	if hAt(zHigh - d) < hAt(zLow + d) then w.CFrame *= CFrame.Angles(0, math.pi, 0) end
	return w
end

-- the hole's tee mat (its Aim attribute: the way the hole starts), the cup and its flag, the number plaque at the tee
local function teeAndCup(K: Ctx, f: Instance, i: number, h: any, aimDir: Vector3)
	local t, c = h.tee, h.cup
	-- (critic round 8: flat dark ovals read as more holes) a raised turf mat, long along the hole's start, on a walnut edge
	local flat = Vector3.new(aimDir.X, 0, aimDir.Z)
	if flat.Magnitude < 0.01 then flat = Vector3.new(0, 0, 1) end
	local tp = Vector3.new(t[1], t[2] + 0.075, t[3])
	local tcf = K.cf * CFrame.lookAt(tp, tp + flat.Unit)
	mk(f, "TeeEdge", tcf * CFrame.new(0, -0.025, 0), Vector3.new(3.4, 0.1, 4.4), C.rail, { CanCollide = false, CanQuery = false, Material = Wood })
	local tee = mk(f, "Tee", tcf, Vector3.new(3, 0.15, 4), C.tee, { CanCollide = false, CanQuery = false })
	tee:SetAttribute("Aim", K.cf:VectorToWorldSpace(aimDir))
	-- (what the camera frames with the dummy when the cup is out of reach of one view: the first via point, e.g. the
	-- teleport hole's gates; MiniGolfUI)
	if h.via and h.via[1] then
		tee:SetAttribute("Frame", K.cf:PointToWorldSpace(Vector3.new(h.via[1][1], t[2], h.via[1][2])))
	end
	disc(f, "CupRim", at(K, c[1], c[2] + 0.03, c[3]), 3.0, 0.06, C.cupRim, { CanCollide = false, CanQuery = false, Material = Enum.Material.Metal })
	disc(f, "Cup", at(K, c[1], c[2] + 0.04, c[3]), 2.6, 0.08, C.hole, { CanCollide = false, CanQuery = false })
	disc(f, "CupInner", at(K, c[1], c[2] + 0.05, c[3]), 1.9, 0.08, Color3.fromRGB(5, 6, 7), { CanCollide = false, CanQuery = false }) -- (round 8: depth)
	disc(f, "FlagPole", at(K, c[1], c[2] + 3.8, c[3]), 0.15, 7.6, C.rim, { CanCollide = false, CanQuery = false })
	-- (critic round 4: flags all faced one way, so some showed edge-on from their own tee) each faces its tee, flying
	-- to the right as the tee sees it
	local toTee = Vector3.new(t[1] - c[1], 0, t[3] - c[3])
	if toTee.Magnitude < 0.1 then toTee = Vector3.new(-1, 0, 0) end
	toTee = toTee.Unit
	local fly = Vector3.yAxis:Cross(toTee) -- (the tee's left-to-right, seen from the tee looking at the cup)
	local fc = Vector3.new(c[1], c[2] + 6.8, c[3]) + fly * 1.3
	local flag = mk(f, "Flag", K.cf * CFrame.lookAt(fc, fc + toTee), Vector3.new(2.5, 1.6, 0.1), C.flag, { CanCollide = false, CanQuery = false })
	for _, face in { Enum.NormalId.Front, Enum.NormalId.Back } do
		label(gui(flag, face, 60), tostring(i), C.hole, UDim2.fromScale(0, 0), UDim2.fromScale(1, 1))
	end
	-- the plaque: a low slate block behind the tee (the hole's number large, its par under it). hole numbers and par
	-- only: no names on signs (the owner's rule)
	-- (on the tee's right, past the fourth golfer's dummy, a step back: the aiming camera sees it at the frame's edge)
	-- (a hole whose right side is a divider or a wall gives its own spot: hole 1's sat behind its divider)
	local right = aimDir:Cross(Vector3.yAxis)
	local spot = if h.plaque then Vector3.new(h.plaque[1], t[2], h.plaque[2]) else Vector3.new(t[1], t[2], t[3]) + right * 5.6 - aimDir * 0.4
	local pcf = K.cf * CFrame.lookAt(spot + Vector3.new(0, 1.35, 0), spot + Vector3.new(0, 1.35, 0) + aimDir)
	-- (critic round 3: the black boxes stood on the green in the shot's line: a low cream-stone post, dark numbers)
	pcf = pcf * CFrame.new(0, -0.3, 0)
	-- (critic round 5: PAR couldn't be read) larger, PAR in the numbers' dark
	local plaque = mk(f, "Plaque", pcf * CFrame.new(0, 0.2, 0) * CFrame.Angles(math.rad(-14), 0, 0), Vector3.new(2.3, 1.8, 0.5), C.post, { CanCollide = false, Material = Wood })
	local g = gui(plaque, Enum.NormalId.Back, 50)
	label(g, tostring(i), C.postText, UDim2.fromScale(0.1, 0.02), UDim2.fromScale(0.8, 0.58))
	label(g, "PAR " .. h.par, C.postText, UDim2.fromScale(0.08, 0.6), UDim2.fromScale(0.84, 0.36), Enum.Font.GothamBlack)
	mk(f, "PlaqueFoot", K.cf * CFrame.lookAt(spot + Vector3.new(0, 0.2, 0), spot + Vector3.new(0, 0.2, 0) + aimDir), Vector3.new(2.5, 0.4, 1.0), C.post, { CanCollide = false, Material = Wood })
end

-- the path the auto aim follows: the tee, the via points, the cup (x, z)
local function pathOf(h: any): { Vector2 }
	local out = { Vector2.new(h.tee[1], h.tee[3]) }
	for _, v in h.via or {} do table.insert(out, Vector2.new(v[1], v[2])) end
	table.insert(out, Vector2.new(h.cup[1], h.cup[3]))
	return out
end

local function buildHole(K: Ctx, i: number, h: any, parent: Instance, run: any)
	local f = Instance.new("Model")
	f.Name = "Hole" .. i
	f.Parent = parent
	local lawns: { { r: Rect, y: number } } = {}
	local bounds: { { r: Rect, ymin: number, ymax: number, kind: string } } = {}
	local cuts: { Rect } = {}
	for _, s in h.sand or {} do table.insert(cuts, norm(s)) end
	for _, w in h.water or {} do table.insert(cuts, norm(w)) end
	for _, b in h.belts or {} do table.insert(cuts, norm(b)) end
	-- the lawns: on their bed (from the floor or the gallery's slab), cut round the sand, water and belts
	for li, l in h.lawn do
		local r = norm(l)
		local y = l[5] :: number
		local open = (l[6] :: string?) or ""
		table.insert(lawns, { r = r, y = y })
		table.insert(bounds, { r = r, ymin = y - 2.2, ymax = y + 40, kind = "oob" })
		local base = if y > 6 then 12 else 0
		-- (the bed reaches out under the rails, not past an open side)
		local bed = {
			r[1] - (if string.find(open, "w", 1, true) then 0 else BED_LIP), r[2] + (if string.find(open, "e", 1, true) then 0 else BED_LIP),
			r[3] - (if string.find(open, "s", 1, true) then 0 else BED_LIP), r[4] + (if string.find(open, "n", 1, true) then 0 else BED_LIP),
		}
		local ponds = {}
		for _, w in h.water or {} do if w[5] > base and w[5] < y then table.insert(ponds, norm(w)) end end
		for _, b in cut({ bed }, ponds) do
			box(K, f, "Bed", b[1], b[2], base, y - 0.2, b[3], b[4], C.bed, { Material = Enum.Material.Wood })
		end
		for _, piece in cut({ r }, cuts) do lawn(K, f, piece, y) end
		local gaps = {}
		for _, gp in h.gaps or {} do if gp[1] == li then table.insert(gaps, { gp[2], gp[3], gp[4] }) end end
		-- (a slider's gate crosses the rails: leave it a slot)
		for _, s in h.sliders or {} do
			table.insert(gaps, { "s", s[1] - 0.9, s[1] + 0.9 }); table.insert(gaps, { "n", s[1] - 0.9, s[1] + 0.9 })
		end
		rails(K, f, r, y, open, gaps)
	end
	local y0 = lawns[1].y
	local function yAt(x: number, z: number): number
		for _, l in lawns do if inRect(l.r, x, z, 0.01) then return l.y end end
		return y0
	end
	-- sand: a dip in the lawn
	run.sand = run.sand or {}
	for _, s in h.sand or {} do
		local r = norm(s)
		local y = yAt((r[1] + r[2]) / 2, (r[3] + r[4]) / 2)
		box(K, f, "Sand", r[1], r[2], y - 0.6, y - 0.15, r[3], r[4], C.sand, { Material = Sand, CustomPhysicalProperties = PhysicalProperties.new(1.6, 1.1, 0, 2, 1) })
		table.insert(run.sand, { hole = i, r = r, y = y })
	end
	-- water: a pond cut into the lawn, or a pool on the floor under a gap. in it: out (+1), with a splash
	run.water = run.water or {}
	for _, w in h.water or {} do
		local r = norm(w)
		local top = w[5] :: number
		local floorY = if top < 3 then 0 else 12
		box(K, f, "PoolFloor", r[1], r[2], floorY, floorY + 0.05, r[3], r[4], C.poolFloor, { CanCollide = true })
		box(K, f, "Water", r[1], r[2], floorY + 0.05, top, r[3], r[4], C.water, { Material = Glass, Transparency = 0.35, CanCollide = false, CanQuery = false })
		-- (the pool's kerb when it stands on the floor, not cut into a lawn)
		local inLawn = false
		for _, l in lawns do if inRect(l.r, (r[1] + r[2]) / 2, (r[3] + r[4]) / 2) and l.y < top + 1.5 then inLawn = true end end
		if not inLawn then
			for _, e in { { r[1] - 0.8, r[1], r[3] - 0.8, r[4] + 0.8 }, { r[2], r[2] + 0.8, r[3] - 0.8, r[4] + 0.8 }, { r[1], r[2], r[3] - 0.8, r[3] }, { r[1], r[2], r[4], r[4] + 0.8 } } do
				box(K, f, "PoolKerb", e[1], e[2], floorY, top + 0.3, e[3], e[4], C.bedTop, { Material = Enum.Material.Concrete })
			end
		end
		table.insert(run.water, { hole = i, r = r, top = top })
	end
	-- walls (the bank's divider)
	for _, w in h.walls or {} do
		box(K, f, "Divider", w[1], w[2], w[5] - 0.2, w[5] + w[6], w[3], w[4], C.rail, { Material = Wood })
		-- (critic round 3: where a divider met a rail two round ends pinched into a bow tie: a round post on each end)
		local alongX = math.abs(w[2] - w[1]) >= math.abs(w[4] - w[3])
		local th = if alongX then math.abs(w[4] - w[3]) else math.abs(w[2] - w[1])
		for _, e in { 1, 2 } do
			local px = if alongX then w[e] else (w[1] + w[2]) / 2
			local pz = if alongX then (w[3] + w[4]) / 2 else w[e + 2]
			-- (only an end on a lawn's railed edge: the other end stands in play, e.g. hole 1's in the bank's bowl)
			local onEdge = false
			for _, l in lawns do
				local lr = l.r
				if alongX and (math.abs(px - lr[1]) < 0.6 or math.abs(px - lr[2]) < 0.6) then onEdge = true end
				if not alongX and (math.abs(pz - lr[3]) < 0.6 or math.abs(pz - lr[4]) < 0.6) then onEdge = true end
			end
			-- (critic round 4: a knob over the rail) a round cap the divider's own width, its height
			if onEdge then disc(f, "DividerPost", at(K, px, w[5] + w[6] / 2 - 0.1, pz), th / 2, w[6] + 0.2, C.rail, { Material = Wood }) end
		end
	end
	-- the banked bowl: a flat half-disc, then a ring of wedges rising to its rim, a rail round the top
	if h.bank then
		local b = h.bank
		local cx, cz, y = b.c[1], b.c[2], b.y
		disc(f, "BowlBed", at(K, cx, y / 2 - 0.1, cz), b.r1 + BED_LIP, y - 0.2, C.bed, { Material = Enum.Material.Wood })
		disc(f, "BowlLawn", at(K, cx, y - 0.25, cz), b.flat + 0.3, 0.2, C.lawnA) -- (0.15 under the legs' lawn: no shared plane where it runs under them)
		local n = 30
		local step = math.pi / n
		for k = 0, n - 1 do
			local a = -math.pi / 2 + (k + 0.5) * step
			local ux, uz = math.cos(a), math.sin(a)
			local rm = (b.flat + b.r1) / 2
			local wdg = Instance.new("WedgePart")
			wdg.Name = "Bank"; wdg.Anchored = true; wdg.Material = SP; wdg.Color = if k % 2 == 0 then C.lawnA else C.lawnB
			wdg.TopSurface = Enum.SurfaceType.Smooth; wdg.BottomSurface = Enum.SurfaceType.Smooth
			wdg.Size = Vector3.new(2 * b.r1 * math.sin(step / 2) * 1.06, b.rise, b.r1 - b.flat)
			local mid = Vector3.new(cx + ux * rm, y - 0.12 + b.rise / 2, cz + uz * rm)
			-- (+Z of a wedge is its tall end: outward)
			wdg.CFrame = K.cf * CFrame.lookAt(mid, mid - Vector3.new(ux, 0, uz))
			wdg.Parent = f
			-- the wall behind the bank's rim
			local ra = Vector3.new(cx + math.cos(a - step / 2) * (b.r1 + RAIL_OUT), 0, cz + math.sin(a - step / 2) * (b.r1 + RAIL_OUT))
			local rb = Vector3.new(cx + math.cos(a + step / 2) * (b.r1 + RAIL_OUT), 0, cz + math.sin(a + step / 2) * (b.r1 + RAIL_OUT))
			rail(K, f, ra, rb, y + b.rise - 0.12)
		end
		table.insert(bounds, { r = { cx - 1, cx + b.r1 + 1, cz - b.r1 - 1, cz + b.r1 + 1 }, ymin = y - 2.2, ymax = y + 40, kind = "oob" })
	end
	-- bumpers: a fat round post that kicks (MiniGolf's step: the dummy's speed off it at least KICK)
	run.bumpers = run.bumpers or {}
	for _, bp in h.bumpers or {} do
		local x, z, r = bp[1], bp[2], bp[3]
		local y = yAt(x, z)
		disc(f, "BumperBase", at(K, x, y + 0.15, z), r + 0.45, 0.3, C.bumperBase, { Material = Wood })
		local body = disc(f, "Bumper", at(K, x, y + 1.25, z), r, 1.9, C.bumper, { CustomPhysicalProperties = PhysicalProperties.new(0.7, 0.2, 0.9, 1, 100), CanTouch = true })
		body:SetAttribute("GolfBouncer", true)
		disc(f, "BumperCap", at(K, x, y + 2.45, z), r + 0.3, 0.5, C.bumperCap, { CanCollide = false, Material = Wood })
		table.insert(run.bumpers, { hole = i, x = x, z = z, r = r, y = y, part = body, t = 0 })
	end
	-- belts: a dark rubber strip at the lawn's level between two rollers, amber chevrons pointing the way it runs (the
	-- part's own velocity carries what lies on it, while a round runs)
	run.belts = run.belts or {}
	for _, bl in h.belts or {} do
		local r = norm(bl)
		local y = yAt((r[1] + r[2]) / 2, (r[3] + r[4]) / 2)
		local belt = box(K, f, "Belt", r[1], r[2], y - 0.5, y - 0.02, r[3], r[4], C.belt, { Material = Enum.Material.Rubber,
			CustomPhysicalProperties = PhysicalProperties.new(1, 1.2, 0, 2, 1) })
		local dir = Vector3.new(bl[5], 0, bl[6])
		belt:SetAttribute("BeltDir", K.cf:VectorToWorldSpace(dir))
		belt:SetAttribute("BeltSpeed", bl[7])
		local alongX = math.abs(dir.X) > 0.5
		for _, e in { -1, 1 } do -- (the rollers at its two ends, across the way it runs)
			if alongX then
				local xe = if e < 0 then r[1] else r[2]
				cyl(f, "Roller", P(K, xe, y - 0.3, r[3]), P(K, xe, y - 0.3, r[4]), 0.32, C.roller, { Material = Metal, CanCollide = false })
			else
				local ze = if e < 0 then r[3] else r[4]
				cyl(f, "Roller", P(K, r[1], y - 0.3, ze), P(K, r[2], y - 0.3, ze), 0.32, C.roller, { Material = Metal, CanCollide = false })
			end
		end
		-- the chevrons (thin plates on the belt, moved along by the client while it runs: MiniGolfUI)
		local len = if alongX then r[2] - r[1] else r[4] - r[3]
		local n = math.max(2, math.floor(len / 3.2))
		for k = 0, n - 1 do
			local u = (k + 0.5) / n
			local cxp = if alongX then r[1] + u * (r[2] - r[1]) else (r[1] + r[2]) / 2
			local czp = if alongX then (r[3] + r[4]) / 2 else r[3] + u * (r[4] - r[3])
			local mid = Vector3.new(cxp, y + 0.005, czp)
			for _, s in { -1, 1 } do
				local side = if alongX then Vector3.new(0, 0, 1) else Vector3.new(1, 0, 0)
				local tip = mid + dir * 0.7
				local tail = mid - dir * 0.5 + side * s * 1.1
				local c = (tip + tail) / 2
				local ch = mk(f, "Chevron", K.cf * CFrame.lookAt(c, tip), Vector3.new(0.35, 0.03, (tip - tail).Magnitude), C.chevron, { CanCollide = false, CanQuery = false })
				ch:SetAttribute("Belt", #run.belts + 1)
			end
		end
		table.insert(run.belts, { hole = i, part = belt, v = K.cf:VectorToWorldSpace(dir) * bl[7], r = r, y = y })
	end
	-- turning bars: a dark hub, a wooden bar with amber tips, turning on the server's clock
	run.spinners = run.spinners or {}
	for _, s in h.spinners or {} do
		local x, z, len, w, ph = s[1], s[2], s[3], s[4], s[5]
		local y = yAt(x, z)
		-- (round 12: a cream 2x4 on a stump) a walnut drum with a brass collar round the post; the bar a round walnut arm
		-- with amber balls (the square bar still does the hitting, unseen inside the arm)
		disc(f, "SpinHub", at(K, x, y + 1.6, z), 0.75, 3.2, C.rail, { Material = Wood })
		-- (round 13: drum + collar read as a top hat) a low walnut foot under the arm
		disc(f, "SpinDrum", at(K, x, y + 0.3, z), 1.3, 0.6, C.rail, { CanCollide = false, CanQuery = false, Material = Wood })
		disc(f, "SpinCollar", at(K, x, y + 1.95, z), 1.2, 0.3, C.cupRim, { CanCollide = false, CanQuery = false, Material = Enum.Material.Metal })
		disc(f, "SpinHubTop", at(K, x, y + 3.25, z), 0.9, 0.3, C.cupRim, { CanCollide = false, CanQuery = false, Material = Enum.Material.Metal })
		local bar = mk(f, "SpinBar", at(K, x, y + 1.05, z), Vector3.new(len, 0.9, 0.9), C.spinBar, { Transparency = 1, CustomPhysicalProperties = PhysicalProperties.new(1, 0.3, 0.5, 1, 10) })
		local function ride(p: BasePart)
			local wl = Instance.new("WeldConstraint"); wl.Part0 = bar; wl.Part1 = p; wl.Parent = p
			p.Anchored = false; p.Massless = true
		end
		local arm = mk(f, "SpinArm", bar.CFrame, Vector3.new(len - 1.6, 1.3, 1.3), C.spinArm, { CanCollide = false, CanQuery = false, Material = Wood, Shape = Enum.PartType.Cylinder })
		ride(arm)
		for _, e in { -1, 1 } do
			-- (round 13: amber balls read as giant golf balls) flat amber caps on the arm's ends
			local tip = mk(f, "SpinTip", at(K, x + e * (len / 2 - 0.45), y + 1.05, z), Vector3.new(0.9, 1.5, 1.5), C.spinTip, { CanCollide = false, Shape = Enum.PartType.Cylinder })
			ride(tip)
		end
		table.insert(run.spinners, { hole = i, bar = bar, base = at(K, x, y + 1.05, z), w = w, ph = ph, len = len })
	end
	-- sliding gates: a wall across the lane with a gap that slides from side to side, its two halves running on into
	-- pockets past the rails
	run.sliders = run.sliders or {}
	for _, s in h.sliders or {} do
		local x, gap, trav, per, ph = s[1], s[2], s[3], s[4], s[5]
		local r = lawns[1].r
		local y = lawns[1].y
		local hw = (r[4] - r[3]) / 2
		local zc = (r[3] + r[4]) / 2
		local segs = {}
		for _, e in { -1, 1 } do
			local seg = box(K, f, "Gate", x - 0.6, x + 0.6, y - 0.05, y + 2.6, -hw, hw, C.gate, { CustomPhysicalProperties = PhysicalProperties.new(1, 0.3, 0.4, 1, 10) })
			-- (round 11: flat foam blocks; round 12: the round top made bread loaves, the cream the brightest thing on the
			-- course) a walnut slab with an amber band near each end, the moving pieces' colour (the bars' tips)
			seg.Material = Wood
			for _, ez in { -1, 1 } do
				local band = box(K, f, "GateBand", x - 0.63, x + 0.63, y - 0.05, y + 2.63, ez * (hw - 1.1), ez * (hw - 0.6), C.spinTip, { CanCollide = false, CanQuery = false })
				local wl = Instance.new("WeldConstraint"); wl.Part0 = seg; wl.Part1 = band; wl.Parent = band
				band.Anchored = false; band.Massless = true
			end
			table.insert(segs, { part = seg, e = e })
			-- the pocket it runs into, outside the rail
			local za, zb = zc + e * (hw + RAIL_OUT + 0.6), zc + e * (2 * hw + trav + gap / 2 + 0.8)
			-- (critic round 5: plain concrete slabs) the rails' colour, a round top like the rails'
			-- (the half-round cap hides the gate's top inside it: 0.85 wide at the gate's 2.6; the whole no taller than before)
			-- (round 10: the outer end rounded, a capsule, not a sawn block; round 11: as fat as the rails, a log across
			-- the hole: 1.5 across, just round the gate and its cap, on a brass foot)
			local ze = zb - e * 0.75
			box(K, f, "GatePocketFoot", x - 0.95, x + 0.95, y - 0.2, y + 0.3, math.min(za, zb), math.max(za, zb), C.cupRim, { CanCollide = false, Material = Enum.Material.Metal })
			box(K, f, "GatePocket", x - 0.75, x + 0.75, y - 0.2, y + 2.45, math.min(za, ze), math.max(za, ze), C.pocket, { Material = Wood })
			cyl(f, "GatePocketCap", P(K, x, y + 2.45, math.min(za, ze)), P(K, x, y + 2.45, math.max(za, ze)), 0.75, C.pocket, { CanCollide = false, Material = Wood })
			disc(f, "GatePocketEnd", at(K, x, y + 1.125, ze), 0.75, 2.65, C.pocket, { CanCollide = false, Material = Wood })
			mk(f, "GatePocketKnob", at(K, x, y + 2.45, ze), Vector3.new(1.5, 1.5, 1.5), C.pocket, { CanCollide = false, Material = Wood, Shape = Enum.PartType.Ball })
		end
		table.insert(run.sliders, { hole = i, x = x, y = y, zc = zc, hw = hw, gap = gap, trav = trav, per = per, ph = ph, segs = segs })
	end
	-- vents: a sunken grille with fans under it, glass cheeks up the column's sides, a back wall up to the gallery's lip,
	-- streamers on the grille (the client flutters them), wind streaks while a round runs
	run.vents = run.vents or {}
	for _, v in h.vents or {} do
		local r = norm(v.r)
		local yg = v.y0
		local pit = box(K, f, "VentPit", r[1], r[2], 0, 0.05, r[3], r[4], Color3.fromRGB(30, 33, 40), { Material = Metal })
		-- (critic round 5: a black pit in a glass box) a cool light from under the grille up the shaft
		local glow = Instance.new("PointLight")
		glow.Name = "VentGlow"; glow.Brightness = 0.6; glow.Range = 9; glow.Color = Color3.fromRGB(226, 238, 246); glow.Shadows = false
		glow.Parent = pit
		local nSlat = math.floor((r[2] - r[1]) / 1.0)
		for k = 0, nSlat do
			local x = r[1] + k * (r[2] - r[1]) / nSlat
			box(K, f, "Grille", x - 0.14, x + 0.14, yg - 0.15, yg, r[3], r[4], C.grille, { Material = Metal })
		end
		for _, z in { r[3], (r[3] + r[4]) / 2, r[4] } do -- (the slats' cross bearers)
			box(K, f, "GrilleBearer", r[1], r[2], 0.05, yg - 0.15, z - 0.2, z + 0.2, C.grille, { Material = Metal })
		end
		-- the fans: three under the grille (the client turns their blades)
		local nf = math.max(2, math.floor((r[4] - r[3]) / 4.6))
		for k = 0, nf - 1 do
			local z = r[3] + (k + 0.5) * (r[4] - r[3]) / nf
			local xm = (r[1] + r[2]) / 2
			local fan = mk(f, "Fan", at(K, xm, 0.25, z), Vector3.new(3.4, 0.08, 0.6), C.roller, { Material = Metal, CanCollide = false, CanQuery = false })
			local fan2 = mk(f, "Fan", at(K, xm, 0.25, z) * CFrame.Angles(0, math.pi / 2, 0), Vector3.new(3.4, 0.08, 0.6), C.roller, { Material = Metal, CanCollide = false, CanQuery = false })
			fan:SetAttribute("Spin", 1); fan2:SetAttribute("Spin", 1)
			-- streamers: two ribbons rising off the grille over each fan
			for _, dx in { -2.2, 2.2 } do
				local st = mk(f, "Streamer", at(K, xm + dx, yg + 1.6, z), Vector3.new(0.7, 3.2, 0.05), C.streamer, { CanCollide = false, CanQuery = false, CastShadow = false, Material = Enum.Material.Fabric })
				st:SetAttribute("Root", P(K, xm + dx, yg, z))
			end
		end
		-- the glass cheeks up both sides, the back wall below the gallery's lip
		local gh = math.min(v.y1, 18)
		-- (critic round 3: thin frames over a dark pit read as two empty goalposts) one built duct: a frosted pane up each
		-- side, chunky stone pillars at its four corners, a stone collar round its foot (sides and back: the front is
		-- where the dummy comes in) and a stone ring round its top, below the gallery's lip
		local STONE = C.rail -- (round 9: the pale stone rings and bands read as leftovers: walnut, brass caps)
		for _, zz in { r[3] - 0.3, r[4] + 0.3 } do
			-- (round 10: an empty glass tower) a walnut kick panel with a brass band, a cool grey-green glass above it
			-- (round 11: a shower cubicle of sticks) a 3-stud plinth, 2 x 2 posts, a 2-stud crown, a darker glass
			-- (round 12: pale cloud shapes in the glass) a dark smoked glass
			box(K, f, "VentGlass", r[1], r[2], 3.3, gh, zz - 0.15, zz + 0.15, Color3.fromRGB(44, 56, 51), { Material = SP, Transparency = 0.55, Reflectance = 0, CastShadow = false })
			box(K, f, "VentKick", r[1], r[2], 0, 3.0, zz - 0.2, zz + 0.2, C.rail, { Material = Wood })
			box(K, f, "VentKickBand", r[1], r[2], 3.0, 3.3, zz - 0.25, zz + 0.25, C.cupRim, { Material = Enum.Material.Metal })
			local e = if zz < r[3] then -1 else 1 -- (outward: nothing of the frame stands inside the column)
			local zp = zz + e * 0.4
			for _, xx in { r[1], r[2] } do
				-- (round 8: grey posts and milky glass read as a shower cubicle) walnut posts, a warm glass
				box(K, f, "VentPillar", xx - 1.0, xx + 1.0, 0, gh + 1.2, zp - 1.0, zp + 1.0, C.rail, { Material = Wood })
				disc(f, "VentPillarCap", at(K, xx, gh + 1.35, zp), 1.25, 0.3, C.cupRim, { CanCollide = false, Material = Enum.Material.Metal })
				mk(f, "VentPillarKnob", at(K, xx, gh + 1.5, zp), Vector3.new(1.6, 1.6, 1.6), C.rail, { CanCollide = false, Material = Wood, Shape = Enum.PartType.Ball })
			end
			box(K, f, "VentCollar", r[1], r[2], 0, 0.9, math.min(zz + e * 0.15, zz + e * 1.0), math.max(zz + e * 0.15, zz + e * 1.0), STONE, { Material = Wood })
			box(K, f, "VentRing", r[1] - 0.7, r[2] + 0.7, gh - 1.0, gh + 1.0, zz - 0.6, zz + 0.6, STONE, { Material = Wood, CanCollide = false })
		end
		box(K, f, "VentRing", r[2] - 0.6, r[2] + 0.6, gh - 1.0, gh + 1.0, r[3] - 0.9, r[4] + 0.9, STONE, { Material = Wood, CanCollide = false })
		-- (critic round 4: still an empty glass cage) a stone band round its sides at a third of its height, so it reads
		-- as a built duct in storeys
		for _, zz in { r[3] - 0.3, r[4] + 0.3 } do
			local e = if zz < r[3] then -1 else 1
			box(K, f, "VentBand", r[1] - 0.7, r[2] + 0.7, gh / 3, gh / 3 + 0.9, math.min(zz, zz + e * 1.1), math.max(zz, zz + e * 1.1), STONE, { Material = Wood, CanCollide = false })
		end
		box(K, f, "VentRing", r[1] - 0.6, r[1] + 0.6, gh - 1.0, gh + 1.0, r[3] - 0.9, r[4] + 0.9, STONE, { Material = Wood, CanCollide = false })
		box(K, f, "VentBack", r[2], r[2] + 0.4, 0, 12.05, r[3], r[4], C.bed, { Transparency = 1, CastShadow = false })
		-- (round 10) a warm lamp in its top, shining down the column so the tower glows
		local vl = box(K, f, "VentLamp", r[1] + 0.5, r[2] - 0.5, gh + 0.3, gh + 0.5, r[3] + 0.5, r[4] - 0.5, C.rail, { Transparency = 1, CanCollide = false, CanQuery = false, CastShadow = false })
		local sl = Instance.new("SurfaceLight")
		sl.Face = Enum.NormalId.Bottom; sl.Range = 18; sl.Brightness = 1.2; sl.Angle = 90; sl.Color = Color3.fromRGB(255, 217, 166); sl.Shadows = false
		sl.Parent = vl
		-- the wind: streaks rising off the grille (on while a round runs)
		local em = mk(f, "Wind", at(K, (r[1] + r[2]) / 2, yg + 0.3, (r[3] + r[4]) / 2), Vector3.new(r[2] - r[1] - 1, 0.2, r[4] - r[3] - 1), C.streamer,
			{ Transparency = 1, CanCollide = false, CanQuery = false })
		local pe = Instance.new("ParticleEmitter")
		pe.Name = "Gust"; pe.Enabled = false; pe.EmissionDirection = Enum.NormalId.Top
		pe.Texture = "rbxasset://textures/particles/smoke_main.dds"
		pe.Color = ColorSequence.new(Color3.fromRGB(226, 242, 250)); pe.LightEmission = 0.3
		pe.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.2, 0.75), NumberSequenceKeypoint.new(1, 1) })
		pe.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.4), NumberSequenceKeypoint.new(1, 1.2) })
		pe.Lifetime = NumberRange.new(0.9, 1.3); pe.Speed = NumberRange.new(16, 22); pe.Rate = 26
		pe.Squash = NumberSequence.new(-1.2); pe.SpreadAngle = Vector2.new(4, 4)
		pe.Parent = em
		table.insert(run.vents, { hole = i, r = r, y0 = yg, y1 = v.y1, lift = v.lift, cap = v.cap, push = Vector3.new(v.push[1], 0, v.push[2]), pushY = v.pushY, em = pe })
		table.insert(bounds, { r = r, ymin = -1, ymax = v.y1 + 8, kind = "oob" })
	end
	-- the ramp, the gap after it (no floor: water below)
	if h.ramp then
		local rp = h.ramp
		ramp(K, f, "Ramp", rp[1], rp[2], rp[3], rp[4], rp[5] - 0.2, rp[6], C.ramp)
		-- (its sides: low cheeks so it reads as a ramp, not a block)
		for _, x in { rp[1] - 0.6, rp[2] + 0.6 } do ramp(K, f, "RampCheek", x - 0.5, x + 0.5, rp[3], rp[4], rp[5] - 0.2, rp[6] + 0.5, C.bed) end
	end
	if h.gap then
		local g = norm(h.gap)
		local top = -math.huge
		for _, w in h.water or {} do if inRect(norm(w), (g[1] + g[2]) / 2, (g[3] + g[4]) / 2) then top = math.max(top, w[5]) end end
		table.insert(bounds, { r = g, ymin = if top > -math.huge then top - 1 else -5, ymax = 60, kind = "water" })
	end
	-- teleport gates: a ring on the lawn with a lit disc, its twin where it comes out (each pair its own colour)
	run.teleports = run.teleports or {}
	for k, tp in h.teleports or {} do
		local col = C.tele[(k - 1) % #C.tele + 1]
		local yaw = math.rad(tp.yaw or 0)
		local dir = Vector3.new(-math.sin(yaw), 0, -math.cos(yaw))
		for _, which in { "i", "o" } do
			local p = tp[which]
			-- (critic round 2: the near-white rings read as neon halos under the lamps: the pad's own tint on the bed's stone)
			disc(f, if which == "i" then "GateIn" else "GateOut", at(K, p[1], p[2] + 0.02, p[3]), 2.6, 0.12, C.stone:Lerp(col, 0.3), { CanCollide = false, CanQuery = false })
			local glow = disc(f, if which == "i" then "GateInGlow" else "GateOutGlow", at(K, p[1], p[2] + 0.05, p[3]), 2.1, 0.08, col,
				{ Transparency = if which == "i" then 0 else 0.3, CanCollide = false, CanQuery = false })
			glow:SetAttribute("Pair", k)
			-- the arch over it: two posts and a lintel, across the way through
			local side = dir:Cross(Vector3.yAxis)
			for _, s in { -1, 1 } do
				local pp = Vector3.new(p[1], p[2], p[3]) + side * s * 2.9
				box(K, f, "GatePost", pp.X - 0.35, pp.X + 0.35, p[2], p[2] + 4.6, pp.Z - 0.35, pp.Z + 0.35, C.ventFrame)
			end
			local l0 = Vector3.new(p[1], p[2], p[3]) - side * 3.25
			local l1 = Vector3.new(p[1], p[2], p[3]) + side * 3.25
			mk(f, "GateLintel", K.cf * CFrame.lookAt((l0 + l1) / 2 + Vector3.new(0, 4.85, 0), l1 + Vector3.new(0, 4.85, 0)), Vector3.new(0.9, 0.7, 6.6), C.ventFrame, { CanCollide = false })
		end
		table.insert(run.teleports, { hole = i, i = Vector3.new(tp.i[1], tp.i[2], tp.i[3]), o = Vector3.new(tp.o[1], tp.o[2], tp.o[3]), dir = dir, pair = k })
	end
	-- the tee, the cup, the plaque
	local path = pathOf(h)
	local d0 = path[2] - path[1]
	local aimDir = if d0.Magnitude > 0.01 then Vector3.new(d0.X, 0, d0.Y).Unit else Vector3.new(0, 0, -1)
	teeAndCup(K, f, i, h, aimDir)
	run.bounds[i] = bounds
	run.paths[i] = path
end

-- the leaderboard in the clubhouse: a framed dark screen, the best nine-hole rounds (MiniGolf fills it)
local function buildBoard(K: Ctx, B: any, parent: Instance): TextLabel?
	if not B then return nil end
	local a = B.at
	local face = B.face or "s"
	local look = ({ s = Vector3.new(0, 0, -1), n = Vector3.new(0, 0, 1), e = Vector3.new(1, 0, 0), w = Vector3.new(-1, 0, 0) })[face]
	local c = Vector3.new(a[1], a[2], a[3])
	local cf = K.cf * CFrame.lookAt(c, c + look)
	-- (critic round 5: a black slab with no frame) a deep walnut frame, the clubhouse's wood
	-- (round 11: a dead black screen) a dark green felt face in a dull brass frame
	mk(parent, "BoardFrame", cf * CFrame.new(0, 0, 0.35), Vector3.new(B.w + 1.0, B.h + 1.0, 0.7), C.cupRim, { Material = Enum.Material.Metal })
	local scr = mk(parent, "Board", cf * CFrame.new(0, 0, -0.05), Vector3.new(B.w, B.h, 0.1), Color3.fromRGB(44, 59, 51)) -- (Fabric rendered a black starfield, as the wall insets did)
	local g = gui(scr, Enum.NormalId.Front, 40)
	label(g, "BEST ROUNDS", C.flag, UDim2.fromScale(0.06, 0.04), UDim2.fromScale(0.88, 0.14), Enum.Font.GothamBlack)
	local body = label(g, "", C.plaqueText, UDim2.fromScale(0.06, 0.22), UDim2.fromScale(0.88, 0.74), Enum.Font.GothamBold)
	body.TextScaled = false; body.TextSize = 26; body.TextXAlignment = Enum.TextXAlignment.Left; body.TextYAlignment = Enum.TextYAlignment.Top
	body.Name = "Rows"
	body.LineHeight = 1.15
	return body
end

-- ------------------------------------------------------------------ the module's calls (MiniGolf)
function Wing.build(T: any, C0: any)
	local course = Instance.new("Model")
	course.Name = "Course"
	course.Parent = T.model
	local K: Ctx = { T = T, cf = T.cf, f = course }
	local run = { bounds = {}, paths = {} }
	for i, h in C0.holes do buildHole(K, i, h, course, run) end
	run.board = buildBoard(K, C0.board, course)
	T.wing = run
	T.wingC = C0
	-- the PLAY / JOIN prompt in the clubhouse by the door
	local pa = Instance.new("Attachment")
	pa.Name = "PromptAt"
	pa.CFrame = CFrame.new(C0.prompt[1], C0.prompt[2], C0.prompt[3])
	pa.Parent = T.model.PrimaryPart
	return pa
end

function Wing.holes(T: any): { any } return T.wingC.holes end
function Wing.teeLocal(T: any, i: number): Vector3
	local t = T.wingC.holes[i].tee
	return Vector3.new(t[1], t[2], t[3])
end
-- golfer k's spot on hole i's tee: side by side across the way the hole starts, on the lawn
function Wing.teePos(T: any, i: number, k: number): Vector3
	local path = T.wing.paths[i]
	local d = path[2] - path[1]
	local dir = if d.Magnitude > 0.01 then Vector3.new(d.X, 0, d.Y).Unit else Vector3.new(0, 0, -1)
	local side = dir:Cross(Vector3.yAxis)
	local t = Wing.teeLocal(T, i)
	return T.cf:PointToWorldSpace(t + side * ((k - 1) * 1.6 - 2.4))
end
function Wing.cupPos(T: any, i: number): Vector3
	local c = T.wingC.holes[i].cup
	return T.cf:PointToWorldSpace(Vector3.new(c[1], c[2], c[3]))
end
-- the ground under a world point: the course's top (lawn, sand, a bed), never a dummy or a person
function Wing.groundAt(T: any, pos: Vector3, from: number?): number
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { T.model:FindFirstChild("Course") :: Instance }
	local hit = workspace:Raycast(Vector3.new(pos.X, (from or pos.Y) + 4, pos.Z), Vector3.new(0, -30, 0), params)
	if hit then return hit.Position.Y end
	return pos.Y
end
-- the way to aim from a point on hole i: along its path, at the end of the leg the point is nearest (or the next
-- point when that one is close)
function Wing.aimFrom(T: any, i: number, pos: Vector3): Vector3
	local path = T.wing.paths[i]
	local l = T.cf:PointToObjectSpace(pos)
	local p = Vector2.new(l.X, l.Z)
	local best, bestK = math.huge, 1
	for k = 1, #path - 1 do
		local a, b = path[k], path[k + 1]
		local ab = b - a
		local u = math.clamp((p - a):Dot(ab) / math.max(ab:Dot(ab), 1e-6), 0, 1)
		local d = (a + ab * u - p).Magnitude
		if d < best then best, bestK = d, k end
	end
	local target = path[bestK + 1]
	if (target - p).Magnitude < 3 and bestK + 2 <= #path then target = path[bestK + 2] end
	local v = target - p
	local dir = if v.Magnitude > 0.01 then Vector3.new(v.X, 0, v.Y).Unit else Vector3.new(0, 0, -1)
	return T.cf:VectorToWorldSpace(dir)
end

-- a flying dummy on hole i: "water" / "oob" (back to where it was hit from, +1) or nil
function Wing.out(T: any, i: number, torso: BasePart): string?
	local l = T.cf:PointToObjectSpace(torso.Position)
	for _, w in T.wing.water do
		if w.hole == i and inRect(w.r, l.X, l.Z) and l.Y < w.top + 0.7 then return "water" end
	end
	-- (inside any of the hole's boxes at a height it allows wins: a dummy rising up the vents beside the gallery's lawn,
	-- or falling through the jump's gap toward the water, is still in play)
	local below: string? = nil
	for _, b in T.wing.bounds[i] do
		if inRect(b.r, l.X, l.Z, 0.9) then
			if l.Y >= b.ymin and l.Y <= b.ymax then return nil end
			if l.Y < b.ymin and below == nil then below = b.kind end
		end
	end
	return below or "oob"
end

-- every heartbeat: the moving parts (while live), the hazards on the flying dummy (parts: its every part, torso: its
-- middle). returns an event for MiniGolf to send ("tp", "boing") or nil
local function addAll(parts: { BasePart }, dv: Vector3)
	for _, p in parts do p.AssemblyLinearVelocity += dv end
end
function Wing.step(T: any, dt: number, live: boolean, hole: number?, parts: { BasePart }?, torso: BasePart?, GB: any): (string?, any)
	local run = T.wing
	if not run then return nil end
	local now = workspace:GetServerTimeNow()
	-- the bars and gates on the server's clock (still when no round runs); the belts carry only while live
	for _, s in run.spinners do
		if live then
			local a = s.ph + now * s.w
			s.bar.CFrame = s.base * CFrame.Angles(0, a % (math.pi * 2), 0)
			s.bar.AssemblyAngularVelocity = T.cf:VectorToWorldSpace(Vector3.new(0, s.w, 0))
		else
			s.bar.AssemblyAngularVelocity = Vector3.zero
		end
	end
	for _, s in run.sliders do
		local u = if live then math.sin((now / s.per + s.ph) * math.pi * 2) else 0
		local zc = s.zc + u * s.trav
		local vz = if live then math.cos((now / s.per + s.ph) * math.pi * 2) * s.trav * math.pi * 2 / s.per else 0
		for _, sg in s.segs do
			local z = zc + sg.e * (s.gap / 2 + s.hw)
			sg.part.CFrame = T.cf * CFrame.new(s.x, s.y + 1.275, z)
			sg.part.AssemblyLinearVelocity = T.cf:VectorToWorldSpace(Vector3.new(0, 0, vz))
		end
	end
	for _, b in run.belts do
		b.part.AssemblyLinearVelocity = if live then b.v else Vector3.zero
	end
	for _, v in run.vents do
		if v.em.Enabled ~= live then v.em.Enabled = live end
	end
	if not (live and hole and parts and torso) then return nil end
	local l = T.cf:PointToObjectSpace(torso.Position)
	-- vents: lift (to a top speed), and over the lip a push toward the green
	for _, v in run.vents do
		if v.hole == hole and inRect(v.r, l.X, l.Z, 0.2) and l.Y >= v.y0 - 1 and l.Y <= v.y1 + 2 then
			local vy = torso.AssemblyLinearVelocity.Y
			local up = math.max(0, math.min(v.lift * dt, v.cap - vy))
			local dv = T.cf:VectorToWorldSpace(Vector3.new(0, up, 0))
			if l.Y > v.pushY then dv += T.cf:VectorToWorldSpace(v.push * dt) end
			addAll(parts, dv)
		end
	end
	-- belts: while the dummy lies on one (low over it), its sideways speed is pulled toward the belt's, fast: a quick
	-- shot across still drifts the way the belt runs (the belt's own surface velocity carries a dummy at rest)
	for _, b in run.belts do
		if b.hole == hole and inRect(b.r, l.X, l.Z, 0.3) and l.Y < b.y + 2.8 then
			local v = torso.AssemblyLinearVelocity
			local u = b.v.Unit
			local along = v:Dot(u)
			local want = b.v.Magnitude
			local k = 1 - math.exp(-(GB.BELT_GRIP or 7) * dt)
			addAll(parts, u * ((want - along) * k))
		end
	end
	-- sand: a heavy drag along the ground
	for _, s in run.sand do
		if s.hole == hole and inRect(s.r, l.X, l.Z) and l.Y < s.y + 2.6 then
			local v = torso.AssemblyLinearVelocity
			local k = math.exp(-(GB.SAND_DRAG or 6) * dt)
			local flat = Vector3.new(v.X, 0, v.Z)
			addAll(parts, -flat * (1 - k))
		end
	end
	-- bumpers: off one, at least KICK out from its middle
	for _, b in run.bumpers do
		if b.hole ~= hole then continue end
		local d = Vector2.new(l.X - b.x, l.Z - b.z)
		if d.Magnitude < b.r + 1.3 and l.Y < b.y + 3.2 and os.clock() - b.t > 0.3 then
			local n = T.cf:VectorToWorldSpace(Vector3.new(d.X, 0, d.Y).Unit)
			local v = torso.AssemblyLinearVelocity
			local vn = v:Dot(n)
			if vn < 6 then
				b.t = os.clock()
				local kick = GB.KICK or 26
				local out = v - n * vn + n * math.max(kick, -vn * 0.9)
				addAll(parts, Vector3.new(out.X - v.X, math.max(0, 4 - v.Y), out.Z - v.Z))
				return "boing", b
			end
		end
	end
	-- teleport gates: in one, out of its twin with the same speed (relative to the way through)
	for _, tp in run.teleports do
		if tp.hole ~= hole then continue end
		local d = Vector2.new(l.X - tp.i.X, l.Z - tp.i.Z)
		if d.Magnitude < 2.4 and l.Y > tp.i.Y - 1 and l.Y < tp.i.Y + 3.5 and os.clock() - (run.tpT or 0) > 0.8 then
			run.tpT = os.clock()
			local shift = T.cf:VectorToWorldSpace(tp.o - tp.i)
			for _, p in parts do
				p.CFrame = p.CFrame + shift
			end
			return "tp", tp
		end
	end
	return nil
end

-- a dummy come to rest where a bar sweeps or a gate slides: stood just clear of it (the waiting dummies are held
-- still, so a bar would pass through them)
function Wing.safeRest(T: any, i: number, pos: Vector3): Vector3
	local run = T.wing
	local l = T.cf:PointToObjectSpace(pos)
	for _, s in run.spinners do
		if s.hole ~= i then continue end
		local c = T.cf:PointToObjectSpace(s.base.Position)
		local d = Vector2.new(l.X - c.X, l.Z - c.Z)
		local R = s.len / 2 + 1.3
		if d.Magnitude < R then
			local u = if d.Magnitude > 0.05 then d.Unit else Vector2.new(1, 0)
			l = Vector3.new(c.X + u.X * R, l.Y, c.Z + u.Y * R)
		end
	end
	for _, s in run.sliders do
		if s.hole == i and math.abs(l.X - s.x) < 1.8 then
			l = Vector3.new(s.x + (if l.X < s.x then -1.9 else 1.9), l.Y, l.Z)
		end
	end
	return T.cf:PointToWorldSpace(l)
end

-- the board's rows: { { n = name, s = strokes, d = vs par } }
function Wing.showBoard(T: any, rows: { any })
	local body = T.wing and T.wing.board
	if not body then return end
	local lines = {}
	for k, r in rows do
		if k > 8 then break end
		local d = r.d or 0
		table.insert(lines, ("%d   %s   %d   (%s)"):format(k, string.upper(tostring(r.n)), r.s, if d == 0 then "E" elseif d > 0 then "+" .. d else tostring(d)))
	end
	-- (no words on signs; round 10: the empty board's dashes read as debug output; round 11: blank read as a dead
	-- screen: the empty board shows its places, dim)
	body.Text = if #lines > 0 then table.concat(lines, "\n") else "1\n2\n3"
	body.TextTransparency = if #lines > 0 then 0 else 0.55
end

return Wing
