--!nocheck
-- THE GRAND's GOLF WING (3 Dec 2026). The owner: "Can the mini golf mode room be a lot larger with an actual course mini
-- game in mind? Maybe teleporters strong vent gusts etc? So it's like a fun and challenging thing".
-- The hall round SLAP GOLF's nine-hole course: 120 x 110 inside, 38 high, entered through the lounge bar's golf door
-- (its west wall back to back with the bar's east wall); a gallery 12 up down the east side (holes 7-9 play on it, the
-- jump's gap through it), stairs up it at the north end, the clubhouse by the door (the PLAY prompt, the best-rounds
-- board), seats looking over the course, a lamp over every hole. The course itself (beds, lawns, hazards, cups) is
-- MiniGolf's, built at run time on this wing's MiniGameSpot (Course = "wing") from the same data: shared/GolfCourse
-- (tools/roblox/golf_course.json). Chunky and quiet: plaster over a walnut dado, cream pilasters and cornice, deep roof
-- beams with light panels between, timber where people stop; colour only on the course.
--   GW.build(K, parent, site, live): the wing into parent (Map.Hub.Grand, or a staging folder); K = HubKit. site
--   defaults to the data's (world). live = false: a staging copy (MiniGamesOff, no look zone).
--   GW.build(grandFolder): what the Grand's builder calls at its end (HubRotHotel, behind opts.golfWing): live
local GW = {}
GW.FOLDER = "GolfWing"

function GW.course()
	local m = game:GetService("ReplicatedStorage"):WaitForChild("Jankfire"):WaitForChild("GolfCourse")
	return require(m:Clone()).wing
end
function GW.site(C)
	local w = C.site.world
	return CFrame.new(w[1], w[2], w[3])
end

function GW.build(K, parent, site, live)
	-- (the Grand's builder calls GW.build(grandFolder): a live build with HubKit and the data's site)
	if typeof(K) == "Instance" then
		parent, site, live = K, nil, true
		K = require(game:GetService("ServerStorage").PolishBackup.HubKit:Clone())
	end
	local C = GW.course()
	site = site or GW.site(C)
	-- (12 Dec 2026, the owner's Grove foliage pack) the hall's planting comes from GroveKit's golf list when the kit's
	-- templates are in the place (ServerStorage.JankfireMeshes.Grove): round privets grow in the seat planters, hedges,
	-- cypress pots and grass along the walls; without the kit the moss topiaries stay
	local grove = nil
	do
		local SS = game:GetService("ServerStorage")
		local gm, lib = SS.PolishBackup:FindFirstChild("GroveKit"), SS:FindFirstChild("JankfireMeshes")
		if gm and lib and lib:FindFirstChild("Grove") then grove = require(gm:Clone()) end
	end
	local f = K.begin(parent, GW.FOLDER, site, "grand", { Style = "warm" }, live)
	-- (not a hub of its own: no Site for HubTravel, no pad folders)
	f:SetAttribute("Site", nil)
	f:SetAttribute("Hub", nil)
	f:SetAttribute("Wing", "golf")
	for _, n in { "QueuePads", "HubSpawns", "HubArrive" } do
		local c = f:FindFirstChild(n)
		if c then c:Destroy() end
	end
	local F = CFrame.identity
	local P, MAT = K.P, K.MAT
	local X0, X1, Z0, Z1, H = C.hall.x[1], C.hall.x[2], C.hall.z[1], C.hall.z[2], C.hall.h
	local WT = C.hall.wall or 2
	local PLASTER = nil -- (4 Dec, the critic: the TrPlaster grain read as cheap stucco this close; plain Plaster)
	local function plaster(p) if PLASTER then p.MaterialVariant = PLASTER end; return p end
	-- (critic round 5: a dark slate floor read as a basement) a warm stone grey floor
	-- (critic round 6: the navy dado read as a parking garage) a walnut dado, the trays' and benches' wood
	-- (critic round 7: the floors blended into the walls, the walnut dado read as a black strip) a dark warm carpet over the
	-- hall floor (pools of lamp light on the greens over a darker room), the stone kept for the stair; a lighter walnut
	-- wainscot with a brass cap rail
	-- (critic round 8: the upper half a cold grey shell over a warm lower half) warm plaster and frames; the carpet lifted
	-- off near black (it read as asphalt) on the carpet material
	local WALL, DADO, CREAM, CREAM2, BEAM, FLOOR, FLOOR2 = "b8ac94", "6e4a2e", "a89b85", "b5a891", "4a2e1e", "6e5a4a", "5c4b3e"
	local STONE, BRASS = "847f77", "a8864e"
	-- (turn 8 + critic round 4: the clubhouse rafters glowed orange cherry: one walnut for all the hall's wood)
	local WOOD, WOOD2 = "5b4636", "4a392c"
	-- (11 Dec, critic round 2: the benches' orange planks were the loudest thing in the room; lit faces blew out white)
	-- (turn 7: 5a3a26 read orange-red under the warm lamps; turn 8: 3e2a1c went black in the seats' shade: a mid,
	-- greyer walnut)
	local WALNUT, WALNUT2, BRONZE, RAILC, MOSS, LIT = "5b4636", "4a392c", "4a3f35", "968f84", "4e5a3a", "d8d4ca"
	-- a bench: a walnut seat slab with a rounded front edge on two chunky legs, a backrest on the side away from `face`
	-- (+1: people look toward +z, -1: toward -z); x0..x1 long, its seat top at y + 1.9, centred on z
	local function bench(x0, x1, y, z, face)
		K.box(F, "Shell", "Bench", x0, x1, y + 1.4, y + 1.9, z - 0.8, z + 0.8, WALNUT, MAT.Wood)
		K.rod(F, "Scenery", "BenchNose", Vector3.new(x0, y + 1.65, z + face * 0.8), Vector3.new(x1, y + 1.65, z + face * 0.8), 0.5, WALNUT, MAT.Wood, { ghost = true })
		for _, x in { x0 + 0.9, x1 - 0.9 } do
			K.box(F, "Scenery", "BenchLeg", x - 0.45, x + 0.45, y, y + 1.4, z - 0.6, z + 0.6, WALNUT, MAT.Wood, { solid = true })
		end
		local bz = z - face * 0.62
		K.box(F, "Scenery", "BenchBack", x0, x1, y + 1.9, y + 3.5, bz - 0.18, bz + 0.18, WALNUT, MAT.Wood, { solid = true })
		K.rod(F, "Scenery", "BenchBackTop", Vector3.new(x0, y + 3.5, bz), Vector3.new(x1, y + 3.5, bz), 0.42, WALNUT, MAT.Wood, { ghost = true })
	end
	-- a planter: a round concrete pot, a clipped moss topiary in it (a rounded pill, no grass texture)
	local function planter(x, z, y)
		K.cyl(F, "Shell", "Planter", x, y, y + 2.2, z, 2.8, WALNUT, MAT.Wood) -- (round 8: a walnut planter, a darker clipped box)
		K.cyl(F, "Scenery", "PlanterRim", x, y + 2.2, y + 2.5, z, 3.1, BRASS, MAT.Metal)
		if not grove then -- (the Grove kit's privet takes the pot: GroveKit.SPOTS.golf)
			K.cyl(F, "Scenery", "PlanterHedge", x, y + 2.4, y + 3.6, z, 2.6, "3e5a34", MAT.Grass, { ghost = true })
			K.ball(F, "Scenery", "PlanterHedgeTop", x, y + 3.6, z, 2.6, "3e5a34", MAT.Grass, { ghost = true })
		end
	end

	-- ---------------------------------------------------------------- the floor
	K.box(F, "Shell", "Floor", X0 - WT, X1 + WT, -1, 0, Z0 - WT, Z1 + WT, FLOOR, MAT.Carpet)
	-- (a darker border a step in from the walls: the room's edge reads)
	for _, r in { { X0, X1, Z0, Z0 + 1.6 }, { X0, X1, Z1 - 1.6, Z1 }, { X0, X0 + 1.6, Z0 + 1.6, Z1 - 1.6 }, { X1 - 1.6, X1, Z0 + 1.6, Z1 - 1.6 } } do
		K.box(F, "Scenery", "FloorBorder", r[1], r[2], 0, 0.04, r[3], r[4], FLOOR2, MAT.Concrete, { ghost = true })
	end

	-- ---------------------------------------------------------------- the walls: a slate dado, plaster over it, cream
	-- pilasters every 12, a cornice under the roof, a high light window in each bay of the long walls
	local door = C.hall.door
	local function wallRun(name, a0, a1, axis, at, inward, holes)
		-- axis "x": the wall runs along x at z = at (its face), inward = +1 / -1 (the room's side); axis "z": along z at x
		local function bx(u0, u1, y0, y1, d0, d1, hex, mat, o)
			if axis == "x" then
				return K.box(F, "Shell", name, u0, u1, y0, y1, at + inward * d0, at + inward * d1, hex, mat, o)
			else
				return K.box(F, "Shell", name, at + inward * d0, at + inward * d1, y0, y1, u0, u1, hex, mat, o)
			end
		end
		-- the wall itself, round its holes { u0, u1, height }
		local u = a0 - WT
		table.sort(holes, function(p, q) return p[1] < q[1] end)
		for _, hl in holes do
			if hl[1] > u then plaster(bx(u, hl[1], 0, H, 0, -WT, WALL, MAT.SmoothPlastic)) end -- (round 11: the plaster grain read as concrete)
			plaster(bx(hl[1], hl[2], hl[3], H, 0, -WT, WALL, MAT.SmoothPlastic))
			u = hl[2]
		end
		if u < a1 + WT then plaster(bx(u, a1 + WT, 0, H, 0, -WT, WALL, MAT.SmoothPlastic)) end
		-- the dado (proud of the plaster), round the same holes
		u = a0
		for _, hl in holes do
			if hl[1] > u then bx(u, hl[1], 0, 4.8, 0, 0.35, DADO, MAT.Wood) end
			u = hl[2]
		end
		if u < a1 then bx(u, a1, 0, 4.8, 0, 0.35, DADO, MAT.Wood) end
		-- the dado's cap and the cornice
		u = a0
		for _, hl in holes do
			if hl[1] > u then bx(u, hl[1], 4.8, 5.1, 0, 0.55, BRASS, MAT.Metal) end
			u = hl[2]
		end
		if u < a1 then bx(u, a1, 4.8, 5.1, 0, 0.55, BRASS, MAT.Metal) end
		bx(a0, a1, H - 3.4, H - 2, 0, 1.1, CREAM, MAT.SmoothPlastic)
		bx(a0, a1, H - 2, H, 0, 0.6, CREAM2, MAT.SmoothPlastic)
		-- pilasters every 12 (not across a hole)
		local n = math.floor((a1 - a0) / 12)
		for k = 1, n - 1 do
			local c = a0 + k * (a1 - a0) / n
			local clear = true
			for _, hl in holes do if c + 1.8 > hl[1] and c - 1.8 < hl[2] then clear = false end end
			if clear then
				-- (the bay to this pilaster's left: an inset panel in a cream frame, so the long walls read in bays)
				local c0 = a0 + (k - 1) * (a1 - a0) / n
				local bays = { { c0 + (if k == 1 then 1.2 else 2.6), c - 2.6 } }
				if k == n - 1 then table.insert(bays, { c + 2.6, a1 - 1.2 }) end -- (and the last bay, to the corner)
				for _, bay in bays do
					local p0, p1 = bay[1], bay[2]
					local open = true
					for _, hl in holes do if p1 > hl[1] - 1 and p0 < hl[2] + 1 then open = false end end
					if open and p1 - p0 > 3 then
						bx(p0, p1, 5.6, 20.6, 0, 0.22, "6a7562", MAT.SmoothPlastic) -- (round 8: blank grey insets: a muted green; cloth read black; round 9 lighter; round 10 off the turf's olive; round 11 a barcode against the pilasters: lighter; round 12 warmer, one green with the felt)
						bx(p0 - 0.35, p1 + 0.35, 20.6, 21, 0, 0.4, CREAM, MAT.SmoothPlastic)
						bx(p0 - 0.35, p1 + 0.35, 5.2, 5.6, 0, 0.4, CREAM, MAT.SmoothPlastic)
						bx(p0 - 0.35, p0, 5.6, 20.6, 0, 0.4, CREAM, MAT.SmoothPlastic)
						bx(p1, p1 + 0.35, 5.6, 20.6, 0, 0.4, CREAM, MAT.SmoothPlastic)
					end
				end
				-- (round 10: the concrete grain read as a basement: smooth, the pilasters lighter)
				bx(c - 1.5, c + 1.5, 0, H - 3.4, 0, 1.4, "cbbc9c", MAT.SmoothPlastic)
				bx(c - 1.8, c + 1.8, 0, 1.2, 0, 1.7, CREAM2, MAT.SmoothPlastic)
				-- a high light window between this pilaster and the next (the long walls)
				if axis == "x" and k < n - 1 then
					local c2 = a0 + (k + 1) * (a1 - a0) / n
					local w0, w1 = c + 2.6, c2 - 2.6
					bx(w0 - 0.4, w1 + 0.4, 22.6, 31.4, 0, 0.5, CREAM, MAT.SmoothPlastic)
					-- (critic round 4: blown-out white blanks) a frosted grey pane set back, deep mullions and a transom
					local pane = bx(w0, w1, 23, 31, 0.3, 0.42, "aab3b8", MAT.SmoothPlastic, { ghost = true, noshadow = true })
					for _, m in { w0 + (w1 - w0) / 3, w0 + 2 * (w1 - w0) / 3 } do bx(m - 0.3, m + 0.3, 23, 31, 0.3, 1.0, CREAM, MAT.SmoothPlastic) end
					bx(w0, w1, 28.2, 28.7, 0.3, 1.0, CREAM, MAT.SmoothPlastic)
					K.light(pane, 26, 0.35, "eef3f6", { kind = "SurfaceLight", face = if inward > 0 then Enum.NormalId.Front else Enum.NormalId.Back, angle = 120 })
				end
			end
		end
	end
	wallRun("WallS", X0, X1, "x", Z0, 1, {})
	wallRun("WallN", X0, X1, "x", Z1, -1, {})
	wallRun("WallE", Z0, Z1, "z", X1, -1, {})
	wallRun("WallW", Z0, Z1, "z", X0, 1, { { door.z[1], door.z[2], door.h } })
	-- the golf door's frame on the hall's side (the bar's side is the lobby's own)
	for _, z in { door.z[1], door.z[2] } do
		-- (live ZFight: the jamb's back on the wall's face, its inner face on the dado's and the wall's cut ends: set 0.1
		-- into the wall, its inner face 0.04 proud into the opening)
		K.box(F, "Scenery", "DoorJamb", X0 - 0.1, X0 + 0.9, 0, door.h + 0.9, z - (if z == door.z[1] then 0.9 else 0.04), z + (if z == door.z[2] then 0.9 else 0.04), WOOD2, MAT.Wood)
	end
	K.box(F, "Scenery", "DoorHead", X0 - 0.1, X0 + 0.9, door.h - 0.04, door.h + 0.9, door.z[1] - 0.9, door.z[2] + 0.9, WOOD2, MAT.Wood)

	-- ---------------------------------------------------------------- the roof: a slab, deep beams across, light panels
	-- (critic round 4: the fields between the beams read as a black void round hot panels: a mid grey)
	-- (critic round 9: the ceiling a black hole with cream rectangles pasted on) warm boards, walnut beams, the panels in
	-- walnut housings, and each pendant throws a pool up onto it
	K.box(F, "Shell", "Roof", X0 - WT, X1 + WT, H, H + 1.5, Z0 - WT, Z1 + WT, "a27a50", MAT.Wood)
	local nb = 9
	for k = 0, nb do
		local z = Z0 + k * (Z1 - Z0) / nb
		if k == 0 or k == nb then continue end
		K.box(F, "Scenery", "RoofBeam", X0, X1, H - 3.2, H, z - 1, z + 1, BEAM, MAT.Wood, { solid = false })
		K.box(F, "Scenery", "RoofBeamSoffit", X0, X1, H - 3.3, H - 3.2, z - 0.7, z + 0.7, WALNUT, MAT.Wood, { ghost = true })
	end
	for k = 0, nb - 1 do
		local z = Z0 + (k + 0.5) * (Z1 - Z0) / nb
		-- (turn 10, under the live "hotel" look, whose ambient is low: range 30 from 38 up never reached the floor, the
		-- seats and the floor holes went near black. Over the floor they reach it (48); over the gallery (x 34 on, 26
		-- under them) 30 still, or its lawns wash pale. A neutral white, not the kit's warm)
		for _, x in { -40, -12, 16, 44 } do
			local overGallery = x > C.mezz.rect[1] and z < C.mezz.rect[4]
			-- (turn 11: 0.9 flooded the floor pale; tuned live under the hotel look, 0.37 (x 1.5 = 0.55) reads clean)
			local pn = K.panel(F, x, H, z, 9, 6, { range = if overGallery then 30 else 48, bright = if overGallery then 0.45 else 0.28, hex = "e8d6b0", lightHex = "f6f1e8" })
			-- (round 10: the panels floated on a black void) a warm halo round each on the boards
			K.light(pn, 12, 0.8, "ffd6a0")
		end
	end

	-- ---------------------------------------------------------------- the gallery: a slab 12 up down the east side, its
	-- edge a deep cream fascia, a parapet where no hole runs over it, columns under it, lights under it, the jump's gap
	local MZ = C.mezz
	local mr = MZ.rect
	local gy = MZ.y
	local gap = nil
	for _, h in C.holes do if h.gap then gap = h.gap end end
	local slab = { { mr[1], mr[2], mr[3], mr[4] } }
	if gap then
		local g = { math.min(gap[1], gap[2]), math.max(gap[1], gap[2]), math.min(gap[3], gap[4]), math.max(gap[3], gap[4]) }
		slab = {
			{ mr[1], mr[2], mr[3], g[3] }, { mr[1], mr[2], g[4], mr[4] },
			{ mr[1], g[1], g[3], g[4] }, { g[2], mr[2], g[3], g[4] },
		}
		-- the gap's sides: low parapets (people on the gallery, not the dummy's way)
		for _, x in { g[1] - 1, g[2] } do K.box(F, "Scenery", "GapParapet", x, x + 1, gy, gy + 1.4, g[3], g[4], WALNUT, MAT.Wood, { solid = true }) end
		-- the gap's own lip: the slab's cut faces in cream
		-- (live ZFight, 11 Dec: flush with the slab's top and cut face: a hair under the top, a hair proud of the cut)
		K.box(F, "Scenery", "GapLip", g[1], g[2], gy - 1.1, gy - 0.04, g[3] - 0.3, g[3] + 0.04, CREAM, MAT.Concrete)
		K.box(F, "Scenery", "GapLip", g[1], g[2], gy - 1.1, gy - 0.04, g[4] - 0.04, g[4] + 0.3, CREAM, MAT.Concrete)
	end
	-- the stair landing joins the slab at its north end
	local st = MZ.stairs
	table.insert(slab, { st[1], st[2], mr[4], st[3] })
	for _, r in slab do
		if r[2] - r[1] > 0.05 and r[4] - r[3] > 0.05 then
			K.box(F, "Shell", "GallerySlab", r[1], r[2], gy - 1, gy, r[3], r[4], FLOOR, MAT.Concrete) -- (round 6: the floor's warm stone, was slate)
		end
	end
	-- (critic round 4: still a plank on sticks) a deep beam along the edge, 3 down, then the two-step moulding
	K.box(F, "Scenery", "GalleryFascia", mr[1] - 1.0, mr[1], gy - 3.0, gy + 0.3, mr[3], mr[4], WALNUT, MAT.Wood) -- (round 7: a walnut band)
	K.box(F, "Scenery", "GalleryMould", mr[1] - 1.4, mr[1] - 1.0, gy - 1.25, gy - 0.35, mr[3], mr[4], CREAM2, MAT.Concrete, { ghost = true })
	K.box(F, "Scenery", "GalleryMould2", mr[1] - 1.2, mr[1] - 1.0, gy - 3.35, gy - 3.0, mr[3], mr[4], CREAM2, MAT.Concrete, { ghost = true })
	-- the parapet along the gallery's open edge, where no hole's lawn reaches it
	local spans = { { mr[3], mr[4] } }
	for _, h in C.holes do
		for _, l in h.lawn do
			if l[5] > 6 and math.min(l[1], l[2]) <= mr[1] + 0.5 then
				local a, b = math.min(l[3], l[4]) - 1.4, math.max(l[3], l[4]) + 1.4
				local nxt = {}
				for _, sp in spans do
					if b <= sp[1] or a >= sp[2] then table.insert(nxt, sp)
					else
						if a > sp[1] then table.insert(nxt, { sp[1], a }) end
						if b < sp[2] then table.insert(nxt, { b, sp[2] }) end
					end
				end
				spans = nxt
			end
		end
	end
	for _, sp in spans do
		if sp[2] - sp[1] > 1 then
			-- (critic round 8: the plaster parapet read as a jersey barrier) walnut panels, a brass cap, a walnut roll
			K.box(F, "Scenery", "GalleryParapet", mr[1], mr[1] + 0.9, gy, gy + 3.2, sp[1], sp[2], "4a2f1e", MAT.Wood, { solid = true })
			K.box(F, "Scenery", "GalleryParapetCap", mr[1] - 0.15, mr[1] + 1.05, gy + 3.2, gy + 3.6, sp[1] - 0.1, sp[2] + 0.1, "b08a45", MAT.Metal)
			-- (critic round 3: a rounded top edge, like the course's rails)
			K.rod(F, "Scenery", "GalleryParapetRoll", Vector3.new(mr[1] + 0.45, gy + 3.6, sp[1] - 0.14), Vector3.new(mr[1] + 0.45, gy + 3.6, sp[2] + 0.14), 1.0, WALNUT, MAT.Wood, { ghost = true }) -- (past the cap's ends: no shared end face)
		end
	end
	-- columns under its edge (clear of the vents' column and the jump's pool)
	local blocked = {}
	for _, h in C.holes do
		for _, v in h.vents or {} do table.insert(blocked, { math.min(v.r[3], v.r[4]) - 1.5, math.max(v.r[3], v.r[4]) + 1.5 }) end
	end
	for z = mr[3] + 4, mr[4] - 2, 24 do -- (critic round 4: matchsticks: every other one of the old 12-stud spots, fatter)
		local ok = true
		for _, b in blocked do if z > b[1] and z < b[2] then ok = false end end
		if ok then
			-- (critic round 2: plain square posts) round columns: a plinth, a torus-ish base ring, the shaft, a capital
			local cx = mr[1] + 1.3
			-- (up to the slab's underside at gy - 1: the old capital stopped 0.6 short)
			-- (round 11: grey concrete columns) walnut shafts with brass collars
			K.box(F, "Scenery", "GalleryColumnPlinth", cx - 1.6, cx + 1.6, 0, 0.6, z - 1.6, z + 1.6, CREAM2, MAT.SmoothPlastic, { solid = true })
			K.cyl(F, "Scenery", "GalleryColumnBase", cx, 0.6, 1.3, z, 3.0, "b08a4a", MAT.Metal, { solid = true })
			K.cyl(F, "Shell", "GalleryColumn", cx, 1.3, gy - 1.7, z, 2.6, "5a3a26", MAT.Wood) -- (its top inside the neck: no shared face)
			K.cyl(F, "Scenery", "GalleryColumnNeck", cx, gy - 2.0, gy - 1.6, z, 3.0, "b08a4a", MAT.Metal, { ghost = true })
			K.box(F, "Scenery", "GalleryColumnCap", cx - 1.6, cx + 1.6, gy - 1.6, gy - 1.0, z - 1.6, z + 1.6, CREAM2, MAT.SmoothPlastic, { ghost = true })
		end
	end
	-- the light under it
	for z = mr[3] + 8, mr[4] - 4, 14 do K.panel(F, (mr[1] + mr[2]) / 2 + 2, gy - 1, z, 8, 4, { range = 22, bright = 0.45 }) end

	-- ---------------------------------------------------------------- the stairs up to the gallery (east wall, north end)
	do
		local x0, x1, za, zb = st[1], st[2], st[3], st[4] -- (the top at za, the foot at zb)
		local n = math.max(1, math.floor((zb - za) / 1.0))
		local run, rise = (zb - za) / n, gy / n
		-- (critic round 2: a solid stepped wedge, no handrail) open treads on a walnut stringer, a rounded rail on posts
		for k = 0, n - 1 do
			local y1 = gy - k * rise
			local z1 = za + k * run
			K.box(F, "Shell", "Stair", x0, x1, math.max(0, y1 - 0.6), y1, z1, z1 + run, if k % 2 == 0 then "946640" else "8c603c", MAT.Wood) -- (round 9: bare grey treads; round 10: a black mass: lighter oak)
			K.box(F, "Scenery", "StairNosing", x0, x1, y1 - 0.12, y1 + 0.04, z1 + run - 0.25, z1 + run + 0.02, "c9a25e", MAT.Metal, { ghost = true })
			-- (critic round 3: a maroon sawtooth stringer with spindles) a closed cream-stone side up from the floor, a
			-- step of cap on it
			K.box(F, "Scenery", "StairSide", x0 - 1.2, x0, 0, y1 + 0.7, z1, z1 + run, "86684a", MAT.Wood, { solid = true }) -- (round 4: darker than the wall)
			K.box(F, "Scenery", "StairSideCap", x0 - 1.35, x0 + 0.15, y1 + 0.7, y1 + 0.95, z1, z1 + run, CREAM2, MAT.Concrete, { ghost = true })
		end
		-- the handrail: posts on the stringer every few steps, a round rail along the slope (the course rails' colour)
		local RH = 3.1
		local top, foot = Vector3.new(x0 - 0.6, gy + RH, za), Vector3.new(x0 - 0.6, rise + RH, zb)
		K.rod(F, "Scenery", "StairRail", top, foot, 0.95, WALNUT, MAT.Wood, { ghost = true }) -- (round 4: a pencil line into the wall)
		for k = 0, n - 1, 4 do -- (chunky stone posts, few)
			local y1 = gy - k * rise
			local z = za + (k + 0.5) * run
			K.box(F, "Scenery", "StairRailPost", x0 - 0.95, x0 - 0.25, y1 + 0.95, y1 + RH, z - 0.35, z + 0.35, CREAM2, MAT.Concrete, { solid = true })
		end
		K.box(F, "Scenery", "StairNewel", x0 - 1.35, x0 + 0.15, 0, rise + RH + 0.3, zb - 0.75, zb + 0.75, CREAM2, MAT.Concrete, { solid = true })
		K.ball(F, "Scenery", "StairNewelCap", x0 - 0.6, rise + RH + 0.55, zb, 1.2, CREAM, MAT.Concrete, { ghost = true })
		-- a wall rail along the hall's side of it
		K.rod(F, "Scenery", "StairWallRail", Vector3.new(x1 - 0.4, gy + RH, za), Vector3.new(x1 - 0.4, rise + RH, zb), 0.35, RAILC, nil, { ghost = true })
	end

	-- ---------------------------------------------------------------- the clubhouse by the door: a timber deck, a low
	-- wall round its front with an opening and steps, a timber canopy on posts, the partition the board hangs on, a
	-- counter, benches facing the board
	do
		local c = C.clubhouse
		local x0, x1, z0, z1 = c[1], c[2], c[3], c[4]
		K.box(F, "Shell", "ClubDeck", x0 - 0.05, x1, -0.1, 0.5, z0, z1, WOOD, MAT.WoodPlanks) -- (live ZFight: its foot sunk into the floor, its west edge past the border's, seen in the doorway)
		local dz = (door.z[1] + door.z[2]) / 2
		-- the front wall (east): an opening in line with the door, two steps down
		for _, r in { { z0, dz - 6 }, { dz + 6, z1 } } do
			K.box(F, "Scenery", "ClubFront", x1 - 0.8, x1, 0.5, 3.2, r[1], r[2], WALL, MAT.Plaster, { solid = true })
			K.box(F, "Scenery", "ClubFrontCap", x1 - 0.95, x1 + 0.15, 3.2, 3.55, r[1], r[2], WOOD2, MAT.Wood)
		end
		K.box(F, "Shell", "ClubStep", x1, x1 + 1.2, 0, 0.25, dz - 6, dz + 6, WOOD2, MAT.WoodPlanks)
		-- the south end: a low wall
		K.box(F, "Scenery", "ClubEnd", x0, x1, 0.5, 3.2, z0, z0 + 0.8, WALL, MAT.Plaster, { solid = true })
		K.box(F, "Scenery", "ClubEndCap", x0, x1 + 0.15, 3.2, 3.55, z0 - 0.15, z0 + 0.95, WOOD2, MAT.Wood)
		-- the partition at its north end (the best-rounds board on its south face: MiniGolfWing builds that)
		plaster(K.box(F, "Shell", "ClubPartition", x0, x1, 0, 12, z1, z1 + 1.2, WALL, MAT.Plaster))
		K.box(F, "Scenery", "ClubPartitionCap", x0, x1 + 0.2, 12, 12.5, z1 - 0.2, z1 + 1.4, CREAM, MAT.Concrete)
		-- the canopy: timber beams on four posts over the deck
		for _, z in { z0 + 1, z1 - 1 } do
			K.box(F, "Shell", "ClubPost", x1 - 1.2, x1 - 0.2, 0.5, 11, z - 0.5, z + 0.5, WOOD2, MAT.Wood)
		end
		K.box(F, "Scenery", "ClubBeam", x1 - 1.4, x1, 11, 12.2, z0, z1, WOOD2, MAT.Wood)
		for z = z0 + 2, z1 - 2, 4 do K.box(F, "Scenery", "ClubRafter", x0, x1 - 0.2, 11.3, 12, z - 0.35, z + 0.35, WOOD, MAT.Wood) end
		-- (critic round 8: black gaps between the rafters) a dark boarded ceiling over them
		K.box(F, "Scenery", "ClubCeiling", x0, x1, 12.2, 12.45, z0, z1, "9a7650", MAT.Wood, { ghost = true }) -- (round 9: lighter than the rafters)
		for z = z0 + 6, z1 - 6, 12 do
			-- (critic round 2: the neon block blew out white) a cream glass in a dark bronze frame; the light kept
			local cx = (x0 + x1) / 2
			K.box(F, "Scenery", "ClubLampFrame", cx - 1.3, cx + 1.3, 10.9, 11.3, z - 1.3, z + 1.3, BRONZE, MAT.Metal, { ghost = true, noshadow = true })
			local l = K.box(F, "Scenery", "ClubLamp", cx - 1, cx + 1, 10.7, 10.9, z - 1, z + 1, LIT, nil, { ghost = true, noshadow = true })
			K.light(l, 22, 0.7, "ffd7a0")
		end
		-- the counter against the west wall, south of the door
		-- (live Clip, 11 Dec: a wall pilaster (1.4 proud) ran through it: the counter stands in front of the pilasters)
		K.box(F, "Shell", "ClubCounter", x0 + 1.5, x0 + 3.9, 0.5, 4, z0 + 2, dz - 7, WOOD2, MAT.Wood)
		K.box(F, "Scenery", "ClubCounterTop", x0 + 1.5, x0 + 4.3, 4, 4.3, z0 + 1.8, dz - 6.8, CREAM, MAT.Marble)
		-- benches facing the board (north)
		for _, z in { z1 - 9, z1 - 14 } do bench(x0 + 3, x1 - 3, 0.5, z, 1) end
	end

	-- ---------------------------------------------------------------- the seats looking over the course (north)
	if C.seats then
		local s = C.seats
		local x0, x1, z0, z1 = s[1], s[2], s[3], s[4]
		K.box(F, "Shell", "SeatsDeck", x0, x1, 0, 0.6, z0, z1, "675547", MAT.Carpet) -- (round 7: a carpet, the stone blended in)
		for k, z in { z0 + 3, z0 + 8, z0 + 13 } do
			local y = 0.6 + (k - 1) * 0.9 -- (rows stepping up toward the back)
			if k > 1 then K.box(F, "Shell", "SeatsTier", x0, x1, 0.6, y, z - 2.5, z1, "5e4d40", MAT.Carpet) end
			for x = x0 + 4, x1 - 7, 9 do bench(x, x + 6.6, y, z, -1) end
		end
		-- (planters at the front row's ends, clear of its benches: the old hedge cube sat over the first bench)
		for _, x in { x0 + 1.8, x1 - 1.6 } do planter(x, z0 + 3, 0.6) end
	end

	-- ---------------------------------------------------------------- a lamp over every hole: a dark drum on a rod from
	-- the roof, a warm spot down onto the hole
	for _, h in C.holes do
		local mnx, mxx, mnz, mxz, y = math.huge, -math.huge, math.huge, -math.huge, 0
		for _, l in h.lawn do
			mnx = math.min(mnx, l[1], l[2]); mxx = math.max(mxx, l[1], l[2]); mnz = math.min(mnz, l[3], l[4]); mxz = math.max(mxz, l[3], l[4])
			y = math.max(y, l[5])
		end
		if #h.lawn > 1 and (mxx - mnx) > 40 then -- (a hole on two far lawns: over the first)
			local l = h.lawn[1]
			mnx, mxx, mnz, mxz = math.min(l[1], l[2]), math.max(l[1], l[2]), math.min(l[3], l[4]), math.max(l[3], l[4])
		end
		local cx, cz = (mnx + mxx) / 2, (mnz + mxz) / 2
		-- (critic round 6: the greens no brighter than the walls, a big drum blocking the gallery view, the hanging number
		-- cubes cluttered) a smaller pendant 20 over its green with a tighter warm pool; the numbers are on the flags and posts
		local ly = y + 20
		K.cyl(F, "Scenery", "LampRod", cx, ly + 1.8, H - 0.5, cz, 0.2, "3a3f47", MAT.Metal, { ghost = true })
		-- (round 8: grey "paint buckets"; round 9: black pucks from the gallery: a mid bronze, and a warm pool thrown up onto the
		-- ceiling from the drum's top (K.cyl: Right is up))
		local drum = K.cyl(F, "Scenery", "LampDrum", cx, ly, ly + 1.8, cz, 3.6, "6b5440", MAT.Metal, { ghost = true })
		K.light(drum, 26, if y > 6 then 0.8 else 1.6, "ffe2b8", { kind = "SurfaceLight", face = Enum.NormalId.Right, angle = 150 }) -- (turn 17: tuned live, 18 never reached)
		K.cyl(F, "Scenery", "LampRim", cx, ly - 0.05, ly + 0.25, cz, 3.8, BRASS, MAT.Metal, { ghost = true })
		-- (critic round 7: the lamps looked switched off) a warm glowing lens, a brighter, tighter pool
		local lens = K.cyl(F, "Scenery", "LampLens", cx, ly - 0.1, ly + 0.05, cz, 3.0, "c9a676", MAT.Neon, { ghost = true, noshadow = true })
		-- (turn 13: K.cyl turns local X up, so the lens's Bottom face pointed sideways (+X): the spots lit the walls, never
		-- the greens, all along. Left = straight down)
		-- (round 8: the pools bleached the greens and the sand white) a quarter softer, wider
		K.light(lens, 28, if y > 6 then 1.0 else 2.4, "ffd9a6", { kind = "SpotLight", face = Enum.NormalId.Left, angle = 65 }) -- (round 9: still bleached)
		drum.CastShadow = false
	end

	-- (4 Dec, the critic: the roof's light panels bloomed into white glows: their faces plain white, their lights kept)
	for _, d in f:GetDescendants() do
		-- (11 Dec, round 2: still clipped white under the room's light: cream, a touch darker; round 6: an office grid, warmer)
		if d:IsA("BasePart") and d.Name == "LightPanel" then d.Material = MAT.SmoothPlastic; d.Color = Color3.fromHex("e8d6b0") end
		if d:IsA("BasePart") and d.Name == "PanelHousing" then d.Material = MAT.Wood; d.Color = Color3.fromHex("4a2e1e") end
	end
	-- ---------------------------------------------------------------- the game's marker, the look zone
	local door3 = Vector3.new(X0, 0, (door.z[1] + door.z[2]) / 2)
	K.gameSpot(F, "golf", 0, { Hub = "grand", Course = "wing", Door = door3 })
	-- the wing's light: the lobby's own look (hotel) for whoever stands in it, a part in Map.Hub.LookZones (the hub
	-- session's convention: Hub = grand, Look = the look's id); live builds only
	if live then
		local hubRoot = parent.Parent
		local zf = hubRoot and hubRoot:FindFirstChild("LookZones")
		if zf then
			local old = zf:FindFirstChild(GW.FOLDER)
			if old then old:Destroy() end
			local z = Instance.new("Part")
			z.Name = GW.FOLDER; z.Anchored = true; z.CanCollide = false; z.CanQuery = false; z.CanTouch = false
			z.CastShadow = false; z.Transparency = 1
			z.Size = Vector3.new(X1 - X0 + 2 * WT, H + 4, Z1 - Z0 + 2 * WT)
			z.CFrame = site * CFrame.new((X0 + X1) / 2, H / 2, (Z0 + Z1) / 2)
			z:SetAttribute("Look", "hotel"); z:SetAttribute("Hub", "grand")
			z.Parent = zf
		end
	end
	if grove then grove.dress(f, "golf", site) end
	return f
end

return GW
