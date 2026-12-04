--!nonstrict
-- THE HOTEL (20 Nov 2026; the owner: "try 3 new ones, on elike the previous hub one thats like a full hotel look", and
-- "by old design I meant lke the chunker structes you know? we just add subtle texture to them now"; "the old hub shold
-- be the minimum going forward"). The whole hub is one hotel interior: you arrive in a double-height LOBBY (a coffered
-- plaster ceiling, two ring chandeliers, a mezzanine on three sides behind a solid balustrade, giant pilasters, the
-- fountain with real water, the grand stair up to the suite, reception, the lifts); the pads are in the BALLROOM through
-- the big doors north (a barrel vault on pilasters, chandeliers, the stage with the ranked boards); the gym and boxing
-- club west, the lounge bar east (the game tables, the arcade, the code panel, the golf room off it), the armory and the
-- training gate down the south-west corridor, the boarded service corridor (zombies) south-east, VIP as the suite at
-- the top of the stair. Vault plan: Hubs/Hotel hub plan.md. Built from HubKit, the hotel kit
-- (tools/roblox/hotel_models.py, K.importKit("hotel", HH.KIT)) and the shared pad (K.pad).
-- World studs from the site: x east, z south, y up; you arrive facing north.
local HH = {}
HH.ID, HH.FOLDER, HH.TITLE, HH.ORDER = "hotel", "Hotel", "THE HOTEL", 4
HH.SITE = CFrame.new(-200, 240, -17400)
HH.KIT = 77231517938357 -- (the hotel kit's Model asset: tools/roblox/hotel_models.py; 3 Dec: vehicles' prop audit batches 1 and 3, all 25 ht_ models one-piece, the lift's leaves 0.03 clear; 20 Nov's was 124554368492862)
HH.FOUNTAIN_KIT = 98042904409962 -- (3 Dec: ht_fountainH, the hollow fountain: tools/roblox/fountain_hollow.py)
local PAL = {
	wall = "d6cbb8", wall2 = "cbbfab", floor = "b5a996", floor2 = "a39784", runner = "3f5a4a", carpet = "6e5a4c",
	carpet2 = "7a6556", ceil = "e3d9c7", stone = "cdc2b1", stone2 = "b5aa98", accent = "4d6a58", wood = "6e5340",
	dark = "3a3530", wood2 = "5b4434", warm = "ffe2b8", soffit = "bfb29d", lamp = "ffe6c8",
}
HH.PAL = PAL
local function mat(name, fallback) local ok, m = pcall(function() return (Enum.Material :: any)[name] end); return if ok and m then m else fallback end

function HH.build(K, parent, name, site, live, opts)
	local MAT = K.MAT
	local PLASTER, MARBLE, CARPET = mat("Plaster", MAT.SmoothPlastic), mat("Marble", MAT.Slate), mat("Carpet", MAT.Fabric)
	local F0 = CFrame.new()
	-- (26 Nov, the owner: "the hotel spawn area" joined to THE ROTUNDA, larger) opts.lobbyOnly: the lobby alone (its VIP, lifts,
	-- reception, zombies room; the gym, bar and armory doors closed); opts.northOpen = { x0, x1, h }: one wide opening in
	-- the N wall in place of the PLAY portal. (26 Nov, the owner picked B: it goes live) opts.withBar: the lounge bar wing
	-- and the golf room behind it too (their tables, arcade, code panel and golf: the mini-games); opts.northPortal: the
	-- deep framed portal and its PLAY sign round the opening; opts.lookZ0: where the hotel's light stops toward the N
	opts = opts or {}
	local LOBBY, NO, BAR = opts.lobbyOnly, opts.northOpen, opts.withBar
	local CLASSIC = opts.classicSides == true -- (3 Dec: THE GRAND ROTUNDA's side walls in the classic Rotunda's lounge look, HH.classicSides)
	local GZ0, GZ1 = table.unpack(opts.golfZ or { -50, 44 }) -- (the golf room's z span; THE GRAND ROTUNDA moves it clear of its ring's gym)
	local f = K.begin(parent, name or HH.FOLDER, site or HH.SITE, HH.ID, { Title = HH.TITLE, Order = HH.ORDER, Accent = PAL.accent }, live)
	local box, cyl = K.box, K.cyl
	local H, MZ = 26, 14 -- (the lobby's ceiling; the mezzanine's floor)
	local FN, FS, FE, FW = CFrame.new(), CFrame.Angles(0, math.pi, 0), CFrame.Angles(0, -math.pi / 2, 0), CFrame.Angles(0, math.pi / 2, 0)
	local function at(x, y, z, yaw) return CFrame.new(x, y, z) * CFrame.Angles(0, math.rad(yaw or 0), 0) end
	local function put(t, cf, o) return K.put(F0, t, cf, o) end
	-- (yaw for a kit piece: its front, +Z, toward: south 0, east 90, north 180, west -90)
	local NAVY = "28324a" -- (judge round 1: no screen shows near-black, even before it has anything on it)
	K.lookZone("hotel", -100, 130, -20, 60, opts.lookZ0 or -150, 140) -- (its own light: HubLook.looks.hotel, a step lower than the hub's)

	-- ============================================================== THE LOBBY (x -28..28, z -32..32)
	box(F0, "Shell", "Floor", -22, 22, -1, 0, -26, 26, PAL.floor)
	for _, s in { -1, 1 } do
		box(F0, "Shell", "FloorBorder", s * 22, s * 30, -1, 0, -34, 34, PAL.floor2)
		box(F0, "Shell", "FloorBorder", -22, 22, -1, 0, s * 26, s * 34, PAL.floor2)
	end
	local JOINT = "9a8e7d"
	for x = -16, 16, 8 do box(F0, "Scenery", "FloorJoint", x - 0.15, x + 0.15, 0, 0.02, -26, 26, JOINT) end
	for z = -24, 24, 8 do box(F0, "Scenery", "FloorJoint", -22, 22, 0, 0.02, z - 0.15, z + 0.15, JOINT) end
	-- the walls (plaster): the ballroom's doors N; the gym's W; the bar's E; S: the armory's mouth and the service door
	K.wall(FN, "Wall", -30, 30, 0, 28.4, -34, -32, PAL.wall, { NO or { -8, 8, 14 } }, PLASTER) -- (up to the ballroom's lid: it closes the vault's S end)
	K.wall(FW, "Wall", -32, 32, 0, H + 1, -30, -28, PAL.wall, if LOBBY then {} else { { -4, 4, 10 } }, PLASTER) -- (west: its x runs north)
	K.wall(FE, "Wall", -32, 32, 0, H + 1, -30, -28, PAL.wall, if LOBBY and not BAR then (if CLASSIC then {} else { { -24, -8, 12 } }) else (if CLASSIC then { { 10, 18, 10 } } else { { 10, 18, 10 }, { -24, -8, 12 } }), PLASTER) -- (east: its x runs south) (29 Nov: the shop's room, z -24..-8, 12 high; not with CLASSIC)
	K.wall(FS, "Wall", -30, 30, 0, MZ, -34, -32, PAL.wall, if LOBBY then { { -26, -22, 8.5 } } else { { 16.5, 27.5, 11 }, { -26, -22, 8.5 } }, PLASTER) -- (south: its x runs west)
	for _, s in { -1, 1 } do box(F0, "Shell", "Wall", s * 20, s * 30, MZ, H + 1, 32, 34, PAL.wall, PLASTER) end -- (VIP's front fills x -20..20)
	box(F0, "Shell", "Roof", -29.95, 29.95, H, H + 0.95, -33.95, 33.95, PAL.soffit, PLASTER) -- (27 Nov, ZFight: inside the walls, under their tops)
	-- the ceiling (round 2): 4 x 4 deep coffers, 14 x 16, each with a recessed lamp; two ring lights at the beams'
	-- crossings on the axis (round 3: flush, 1.8 deep, above the galleries' sight lines to the signs)
	-- (round 4, judge round 3: fewer, bigger coffers) 2 x 2 cells at twice the kit's size, a ring light in each
	for _, cx in { -14, 14 } do for _, cz in { -16, 16 } do
		local cf = put("ht_coffer", at(cx, H, cz))
		if cf then cf:ScaleTo(2) end
		put("ht_chandelier", at(cx, H - 0.7, cz))
		K.light(box(F0, "Scenery", "ChandelierLight", cx - 0.3, cx + 0.3, H - 4.6, H - 4.4, cz - 0.3, cz + 0.3, PAL.lamp, nil, { ghost = true, tr = 1 }), 32, 1.0, PAL.lamp)
	end end
	-- the cornice round the top of the walls
	for x = -24, 24, 8 do put("ht_cornice", at(x, H, -32, 0)); put("ht_cornice", at(x, H, 32, 180)) end
	for z = -28, 28, 8 do put("ht_cornice", at(-28, H, z, 90)); put("ht_cornice", at(28, H, z, -90)) end

	-- the mezzanine (W and E the whole length, S between them): a plaster underside, carpet on top, a fascia, a solid
	-- balustrade; piers at its edge; the grand stair up to it in the middle of the S run
	for _, s in { -1, 1 } do
		box(F0, "Shell", "Mezzanine", s * 20, s * 28, MZ - 1, MZ - 0.2, -32, 32, PAL.soffit, PLASTER)
		box(F0, "Shell", "MezzanineFloor", s * 20, s * 28, MZ - 0.2, MZ, -32, 32, PAL.carpet, CARPET)
		box(F0, "Scenery", "Fascia", s * 19.7, s * 20.1, MZ - 1.6, MZ + 0.1, -32, 24.3, PAL.ceil, PLASTER)
		for z = -28, 20, 8 do put("ht_baluster", at(s * 20.75, MZ, z, 90), { solid = true }) end
		put("ht_newel", at(s * 20.75, MZ, 24.75), { solid = true })
		for _, z in { -24, -8, 8, 24.6 } do put("ht_pier", at(s * 20.5, 0, z), { solid = true }) end -- (24.6: the corner, holding the S run too)
	end
	box(F0, "Shell", "Mezzanine", -20, 20, MZ - 1, MZ - 0.2, 24, 32, PAL.soffit, PLASTER)
	box(F0, "Shell", "MezzanineFloor", -20, 20, MZ - 0.2, MZ, 24, 32, PAL.carpet, CARPET)
	box(F0, "Scenery", "Fascia", -20.1, 20.1, MZ - 1.6, MZ + 0.1, 23.9, 24.3, PAL.ceil, PLASTER)
	for _, x in { -16, -8, 8, 16 } do put("ht_baluster", at(x, MZ, 24.75, 0), { solid = true }) end
	for _, s in { -1, 1 } do put("ht_newel", at(s * 4.95, MZ, 24.75), { solid = true }) end
	-- under the mezzanine: a warm flat ceiling with lamps
	for _, s in { -1, 1 } do for _, z in { -20, 0, 20 } do if not (CLASSIC and s > 0 and z == 0) then K.panel(F0, s * 24, MZ - 1, z, 3, 6, { bright = 0.6, range = 16, lightHex = PAL.warm }) end end end -- (CLASSIC: the seat group's drop light there)
	for _, x in { -14, 14 } do K.panel(F0, x, MZ - 1, 28.2, 6, 3, { bright = 0.6, range = 16, lightHex = PAL.warm }) end
	-- the stair: 21 marble steps from z 4 (floor) to z 24 (the mezzanine), x -4..4; stepped cheeks with a raked cap
	local SN, SR, RUN = 21, MZ / 21, 20 / 21
	for i = 1, SN do
		local z0 = 4 + (i - 1) * RUN
		box(F0, "Shell", "Stair", -4, 4, 0, i * SR, z0, z0 + RUN, PAL.stone, MARBLE)
		for _, s in { -1, 1 } do box(F0, "Shell", "StairCheek", s * 4, s * 5.2, 0, i * SR + 2.4, z0, z0 + RUN, PAL.ceil, PLASTER) end
	end
	local rake = math.atan2(MZ, 20)
	for _, s in { -1, 1 } do
		local mid = Vector3.new(s * 4.6, (SR + MZ) / 2 + 2.4 + 0.25, 4 + 10)
		K.part("Scenery", "StairCap", F0 * CFrame.new(mid) * CFrame.Angles(-rake, 0, 0), Vector3.new(1.6, 0.5, math.sqrt(20 * 20 + MZ * MZ) + 0.6), PAL.stone, nil, {})
		put("ht_newel", at(s * 4.6, 0, 3.0), { solid = true })
	end
	box(F0, "Scenery", "StairRunner", -2.4, 2.4, -0.05, 0.07, 2.0, 4.0, PAL.runner, CARPET)
	for _, sx in { -1, 1 } do K.light(box(F0, "Scenery", "StairFootLight", sx * 6.5 - 0.2, sx * 6.5 + 0.2, 4.4, 4.6, 4.8, 5.2, PAL.lamp, nil, { ghost = true, tr = 1 }), 14, 0.8, PAL.warm) end
	K.light(box(F0, "Scenery", "StairFrontLight", -0.2, 0.2, 3.0, 3.2, 1.2, 1.6, PAL.lamp, nil, { ghost = true, tr = 1 }), 11, 0.9, PAL.warm) -- (the bottom risers face the spawn: lit from in front)
	for _, p in { { 10, 8 }, { 15, 18 }, { 22, 26 } } do -- (round 4: the stair lit, not a black slope)
		K.light(box(F0, "Scenery", "StairLight", -0.3, 0.3, p[1] - 0.1, p[1] + 0.1, p[2] - 0.3, p[2] + 0.3, PAL.lamp, nil, { ghost = true, tr = 1 }), 18, 0.9, PAL.warm)
	end

	-- the floor's way: a green runner from the spawn, split round the fountain, to the ballroom's doors and on
	-- (27 Nov, ZFight: K.box makes the 0..0.02 joints -0.015..0.035, so every strip steps 0.035 clear of them, top and
	-- foot: the runners, thresholds and rugs -0.05..0.07, their pale edges -0.085..0.105)
	box(F0, "Scenery", "Runner", -3, 3, -0.05, 0.07, -32, -29.2, PAL.runner, CARPET)
	box(F0, "Scenery", "Runner", -3, 3, -0.05, 0.07, -10.8, -7.8, PAL.runner, CARPET)
	for _, s in { -1, 1 } do
		box(F0, "Scenery", "Runner", s * 9.4, s * 12.4, -0.05, 0.07, -29.2, -10.8, PAL.runner, CARPET)
		box(F0, "Scenery", "Runner", s * 3, s * 9.4, -0.05, 0.07, -29.2, -26.2, PAL.runner, CARPET)
		box(F0, "Scenery", "Runner", s * 3, s * 9.4, -0.05, 0.07, -13.8, -10.8, PAL.runner, CARPET)
	end
	-- (round 3) the ways from the spawn, inlaid in the same green (judge round 2): across the spawn to the gym's door, to
	-- the lounge's door, to the armory's mouth (TRAINING), and from the fountain's ring to reception
	local function way(x0, x1, z0, z1) box(F0, "Scenery", "RunnerBranch", x0, x1, -0.05, 0.07, z0, z1, PAL.runner, CARPET) end
	way(if LOBBY then 3.9 else -27.5, 14.75, -3.95, -2.45)
	if not LOBBY or BAR then way(13.25, 14.75, -2.45, 14.75); way(14.75, 27.5, 13.25, 14.75) end
	if not LOBBY then
		way(-14.75, -13.25, -2.45, 30); way(-24, -14.75, 28.5, 30)
	end
	way(11.7, 21.5, -16.75, -15.25)
	-- the spawn: a round medallion in the marble, eight places facing north, the arrival point
	-- (27 Nov, ZFight: the ring 0.035 over the runner that crosses the spawn, the plate on it)
	cyl(F0, "Scenery", "SpawnRing", 0, -0.02, 0.105, -3.2, 9.2, PAL.stone2, MARBLE)
	cyl(F0, "Scenery", "SpawnPlate", 0, 0.105, 0.14, -3.2, 7.6, PAL.runner, CARPET)
	for i = 0, 7 do K.marker(F0, "HubSpawns", "Spawn", -3.6 + (i % 4) * 2.4, 0.1, -4.4 + math.floor(i / 4) * 2.4, 0) end
	K.marker(F0, "HubArrive", "Arrive", 0, 0.1, -6.6, 0)

	-- the fountain, the lobby's centre object (18 across, 10 high), an invisible kerb round its rim; its water (29 Nov, the
	-- owner: "can this fountain be actual water, with water falling off the top of fountain like an actual fountain"):
	-- HH.fountainWater (judge round 1 had already ruled out Terrain water: a shallow basin meshes as a crumpled mound)
	-- (3 Dec, the owner: "also make sure the fountain is hollow too and make actual water!") the hollow fountain,
	-- ht_fountainH (imported the first time it's wanted), Terrain water in its basin; the old one if it can't be had
	do
		local lib = game:GetService("ServerStorage"):FindFirstChild("JankfireMeshes")
		if lib and not lib:FindFirstChild("ht_fountainH") then K.importKit("fountainH", HH.FOUNTAIN_KIT) end
		HH.fountainWater(K, F0 * CFrame.new(0, 0, -20), put("ht_fountainH", at(0, 0, -20)) or put("ht_fountain", at(0, 0, -20)))
	end
	for i = 0, 15 do -- (its rim stands 2.05 now)
		local a = i * math.pi / 8
		K.part("Shell", "FountainKerb", F0 * CFrame.new(math.cos(a) * 8.0, 1.025, -20 + math.sin(a) * 8.0) * CFrame.Angles(0, -a, 0), Vector3.new(2.0, 2.05, 3.6), PAL.stone, nil, { tr = 1, noshadow = true })
	end
	cyl(F0, "Shell", "FountainCore", 0, 0, 5.0, -20, 4.4, PAL.stone, nil, { tr = 1, noshadow = true })

	-- the N wall: the ballroom's doors in a deep surround, giant pilasters either side, the name over the doors
	if not NO then -- (look only: its hull would fill the doorway)
		-- (27 Nov, Clip v2: the kit door is 19.6 x 16.2, the portal's opening 15.8 x 14: it went 1.1 into the sleeve. Scaled
		-- to fit inside it, standing on the floor)
		local dm = put("ht_doorL", at(0, 0, -32, 0))
		if dm and dm:IsA("Model") then
			local _, sz0 = dm:GetBoundingBox()
			dm:ScaleTo(dm:GetScale() * math.min(1, 15.4 / sz0.X, 13.6 / sz0.Y))
			local cf, sz = dm:GetBoundingBox()
			dm:PivotTo(dm:GetPivot() + Vector3.new(0, (K.S.site.Position.Y) - (cf.Position.Y - sz.Y / 2), 0))
		end
	end
	-- (round 5, judge round 4: the way to PLAY a deep framed portal) a sleeve 3.4 deep proud of the surround
	local PORTAL = not NO or opts.northPortal
	local PX, PH = if NO then NO[2] else 7.9, if NO then NO[3] else 14 -- (the sleeve's inner edge, the head's underside)
	if PORTAL then
		for _, sx in { -1, 1 } do box(F0, "Shell", "Portal", sx * PX, sx * (PX + 2), 0, PH, -32, -28.6, PAL.wall, PLASTER) end
		box(F0, "Shell", "Portal", -PX - 2, PX + 2, PH, PH + 2.4, -32, -28.6, PAL.wall, PLASTER)
	end
	for _, s in { -1, 1 } do if not NO or NO[2] < 12 then put("ht_pilaster", at(s * 13.6, 0, -32, 0), { solid = true }) end end
	-- (judge round 1: the door says what it is for, the name is its own big board over it)
	local Fn = CFrame.new(0, 0, -31.45) * CFrame.Angles(0, math.pi, 0)
	if PORTAL then K.wordSign(Fn, "Scenery", "WaySign", 12, 2.2, 0, PH + 1.2, -2.9, "PLAY", { accent = PAL.accent, bg = NAVY }) end
	K.wordSign(Fn, "Scenery", "NameSign", 16, 3.2, 0, 19.9, 0, "JANKFIRE", { accent = PAL.accent, bg = NAVY })
	-- raised panels in the bare plaster over the galleries (N and S walls' ends)
	for _, sx in { -1, 1 } do
		K.put(FN, "ht_wallpanel", at(sx * 24, MZ + 1, -32, 0))
		K.put(FS, "ht_wallpanel", at(sx * 24, MZ + 1, -32, 0))
		for _, x in { sx * 20.9, sx * 27.1 } do -- (round 3: the galleries end on a lit wall, not a dark one)
			K.put(FN, "ht_sconce", at(x, MZ + 5.5, -32, 0))
			K.light(box(FN, "Scenery", "SconceLight", x - 0.2, x + 0.2, MZ + 5.4, MZ + 5.6, -31.4, -31.0, PAL.lamp, nil, { ghost = true, tr = 1 }), 12, 0.6, PAL.lamp)
		end
	end
	-- the walls' lower half: a panelled wood dado (laid last, round everything: HH.skirt at the end); sconces and room
	-- doors upstairs (in FW a world z is local x -z, in FE it is +z; the walls' faces: N and S at local z -32, W and E at -28)
	for _, z in { -24, -8, 8, 24 } do -- (the rooms along the galleries)
		-- (27 Nov, Clip v2: the doors' heads were 0.4 into the coffers' rim, which hangs to 22 over the galleries: 0.8 of
		-- the kit's size, on the floor, so they stand clear under it)
		for _, w in { { FW, -z }, { FE, z } } do
			local dm = K.put(w[1], "ht_doors", at(w[2], MZ, -28, 0))
			if dm and dm:IsA("Model") then
				local cf0, sz0 = dm:GetBoundingBox()
				local foot = cf0.Position.Y - sz0.Y / 2
				dm:ScaleTo(dm:GetScale() * 0.8)
				local cf, sz = dm:GetBoundingBox()
				dm:PivotTo(dm:GetPivot() + Vector3.new(0, foot - (cf.Position.Y - sz.Y / 2), 0))
			end
		end
	end
	for _, z in { -16, 0, 16 } do -- (round 5: a sconce over each bench)
		for _, w in { { FW, -z }, { FE, z } } do
			K.put(w[1], "ht_sconce", at(w[2], MZ + 6, -28, 0))
			K.light(box(w[1], "Scenery", "SconceLight", w[2] - 0.2, w[2] + 0.2, MZ + 5.9, MZ + 6.1, -27.4, -27.0, PAL.lamp, nil, { ghost = true, tr = 1 }), 12, 0.6, PAL.lamp)
		end
	end
	for _, z in { -16, 0, 16 } do -- (round 4: benches between the gallery doors)
		put("ht_sofa", at(-26.2, MZ, z, 90), { solid = true }); put("ht_sofa", at(26.2, MZ, z, -90), { solid = true })
	end
	-- the ways out named on the gallery fascias, big enough to read from the middle (judge round 1)
	local function fascia(x, z, dx, dz, w, title) K.wordSign(K.facing(x, z, dx, dz), "Scenery", "WaySign", w, 2.0, 0, 12.2, 0, title, { accent = PAL.accent, bg = NAVY }) end
	if not LOBBY then fascia(-19.7, 0, 1, 0, 8, "GYM") end
	if (not LOBBY or BAR) and not opts.lounge then fascia(19.7, 15.2, -1, 0, 10, "LOUNGE") end -- (opts.lounge: the sign on the lounge door's own head)
	fascia(19.7, -16, -1, 0, 8, "SHOP")
	if not LOBBY then fascia(-13, 23.9, 0, -1, 12, "ARMORY  ·  TRAINING") end
	-- (round 5: ZOMBIES over its own door, not stacked over the lifts; TRAINING again over the armory's mouth)
	K.wordSign(K.facing(24, 31.95, 0, -1), "Scenery", "WaySign", 7, 1.6, 0, 10.4, 0, "ZOMBIES", { accent = PAL.accent, bg = NAVY })
	if not LOBBY then K.wordSign(K.facing(-22, 31.95, 0, -1), "Scenery", "WaySign", 9, 1.4, 0, 12.0, 0, "TRAINING", { accent = PAL.accent, bg = NAVY }) end
	for _, w in (if CLASSIC then {} else { { FW, -1, { -18, 16 } }, { FE, 1, { 4, 26 } } }) do -- (CLASSIC: the lounge lights its frames and seats instead)
		for _, z in w[3] do
			local x = z * w[2]
			K.put(w[1], "ht_sconce", at(x, 8.5, -28, 0))
			K.light(box(w[1], "Scenery", "SconceLight", x - 0.2, x + 0.2, 8.4, 8.6, -27.4, -27.0, PAL.lamp, nil, { ghost = true, tr = 1 }), 14, 0.55, PAL.lamp)
		end
	end

	-- the corners under the mezzanine: seating on rugs (W by the stair, E between reception and the bar's door), palms,
	-- the loadout and the bundles (W), reception (E)
	local function palm(x, z) put("ht_palm", at(x, 0, z)); cyl(F0, "Shell", "PalmPot", x, 0, 2.3, z, 3.2, PAL.stone, nil, { tr = 1, noshadow = true }) end
	for _, s in { -1, 1 } do
		if not CLASSIC then -- (CLASSIC: the classic lounge's seat group on the E wall instead, HH.classicSides)
			local zc = if s < 0 then 16 else 0
			box(F0, "Scenery", "Rug", s * 21.5, s * 27.6, -0.05, 0.07, zc - 5, zc + 5, PAL.carpet2, CARPET)
			put("ht_sofa", at(s * 25.8, 0, zc, if s < 0 then 90 else -90), { solid = true }) -- (26 Nov: 0.4 off the dado)
			put("ht_table", at(s * 23.2, 0, zc, 90), { solid = true })
			for _, dz in { -3.4, 3.4 } do put("ht_armchair", at(s * 21.2, 0, zc + dz, if s < 0 then -90 else 90), { solid = true }) end
		end
		palm(s * 16.3, -27.4) -- (27 Nov, Clip v2: the fronds were 1 into the N wall, then 0.8 into the bar side's pier)
	end
	-- (29 Nov: the loadout's plinth out of the corner, the dado behind it; the bundles turned to face the room, the owner:
	-- "the podiums with the bundles are facing the wrong way": their plates were between them and the wall; between the
	-- piers, the arc tighter so its wings clear them)
	K.holoLoadout(K.at(F0, -24.2, -28.2, 90))
	if not CLASSIC then K.bundles(K.at(F0, -25.0, -16, -90), nil, { gap = 4.4, wing = 1.0 }) end -- (CLASSIC: the lounge's showroom, HH.classicSides)
	-- THE SHOP (29 Nov, the owner in THE GRAND ROTUNDA: "the shop is too compact, can you pull the desk up or should it be
	-- concave and push in? should there be an npc?"; main: concave, pushed back into the shop with floor in front of it,
	-- a shopkeeper behind it whose prompt opens the shop): a room let into the E wall between the piers (z -24..-8, 12
	-- high, under the mezzanine; its floor x 30..39.5), the counter a concave arc in it (the customers' face r 5 round
	-- (27, -16), 120 degrees: 2 to 4.5 studs of floor in front of it), Looticus standing behind it for good (THE
	-- REGULARS), the four lit cases on its back wall, the SHOP word on the mezzanine's front over its mouth. (CLASSIC: the
	-- counter forward between the piers instead, HH.classicSides)
	if not CLASSIC then
	do
		local X0, X1, Z0, Z1, SH = 30, 39.5, -24, -8, 12
		box(F0, "Shell", "Floor", X0, X1, -1, 0, Z0, Z1, PAL.floor2)
		box(F0, "Shell", "Wall", X0, X1 + 2, 0, SH, Z0 - 2, Z0, PAL.wall2, PLASTER)
		box(F0, "Shell", "Wall", X0, X1 + 2, 0, SH, Z1, Z1 + 2, PAL.wall2, PLASTER)
		box(F0, "Shell", "Wall", X1, X1 + 2, 0, SH, Z0, Z1, PAL.ceil, PLASTER) -- (the back wall pale: the cases on it)
		box(F0, "Shell", "ShopLid", X0, X1 + 2, SH, SH + 1, Z0 - 2, Z1 + 2, PAL.soffit, PLASTER)
		K.panel(F0, 34.0, SH, -16, 3, 9, { bright = 0.9, range = 20, lightHex = PAL.warm })
		-- the counter: ten pieces round the arc, each a body, a dark kick, a raised panel on the customers' face and its top
		local CX, CZ, RIN, ROUT, HALF, N = 27, -16, 5.0, 6.6, 60, 10
		local half = math.rad(HALF / N)
		for i = 0, N - 1 do
			local th = math.rad(-HALF + (i + 0.5) * 2 * HALF / N)
			local dir = Vector3.new(math.cos(th), 0, math.sin(th))
			local function seg(folder, name, r0, r1, y0, y1, len, hex, m, o)
				local c = Vector3.new(CX, (y0 + y1) / 2, CZ) + dir * ((r0 + r1) / 2)
				return K.part(folder, name, F0 * CFrame.fromMatrix(c, Vector3.new(-dir.Z, 0, dir.X), Vector3.yAxis), Vector3.new(len, y1 - y0, r1 - r0), hex, m, o)
			end
			local len = 2 * ROUT * math.tan(half) + 0.02 -- (neighbours meet on the outside and overlap a little inside)
			seg("Shell", "ShopCounter", RIN, ROUT, 0, 3.4, len, PAL.wood, MAT.Wood)
			seg("Scenery", "ShopCounterKick", RIN - 0.06, ROUT - 0.02, 0, 0.35, len - 0.04, PAL.dark)
			seg("Scenery", "ShopCounterPanel", RIN - 0.1, RIN, 0.9, 2.9, 2 * RIN * math.tan(half) - 0.28, PAL.wood2, MAT.Wood)
			seg("Scenery", "ShopCounterTop", RIN - 0.25, ROUT + 0.1, 3.4, 3.7, 2 * (ROUT + 0.1) * math.tan(half) + 0.04, PAL.ceil, MARBLE)
		end
		-- the cases (round 3, judge round 2: "nothing says what is sold"), on the back wall over Looticus' head
		for i, wid in { "ar", "sniper", "shotgun", "smg" } do
			local zc = -16 + (i - 2.5) * 3.9
			box(F0, "Scenery", "CaseBack", X1 - 0.2, X1, 6.0, 11.0, zc - 1.6, zc + 1.6, "e8d6b6", MAT.Neon, { ghost = true, noshadow = true, tr = 0.72 })
			box(F0, "Scenery", "CaseSill", X1 - 1.0, X1, 5.4, 6.0, zc - 1.9, zc + 1.9, PAL.wood, nil, { ghost = true })
			box(F0, "Scenery", "CaseHead", X1 - 1.0, X1, 11.0, 11.6, zc - 1.9, zc + 1.9, PAL.wood, nil, { ghost = true })
			for _, sz in { -1, 1 } do box(F0, "Scenery", "CaseSide", X1 - 1.0, X1, 5.4, 11.6, zc + sz * 1.55, zc + sz * 1.9, PAL.wood, nil, { ghost = true }) end
			K.gun(F0, "JankfireWeapons", "w_" .. wid, 3.0, X1 - 0.5, 8.5, zc, -90, "Show_w_" .. wid)
			K.light(box(F0, "Scenery", "CaseLight", X1 - 0.7, X1 - 0.3, 10.6, 10.8, zc - 0.2, zc + 0.2, PAL.lamp, nil, { ghost = true, tr = 1 }), 7, 0.8, PAL.lamp)
		end
	end
	end
	if CLASSIC then HH.classicSides(K, F0, MZ) end
	-- (round 4) a display plinth in front of reception: the newest premium weapon turning on it, lit from above
	cyl(F0, "Shell", "ShowPlinth", 16.5, 0, 3.2, -21.5, 3.6, PAL.stone)
	cyl(F0, "Scenery", "ShowPlinthLip", 16.5, 3.0, 3.3, -21.5, 3.9, PAL.wood)
	-- (polish: judges, the gun read as floating) two wood cradles on the plinth, the gun seated on them, still
	for _, dx in { -1.1, 1.1 } do box(F0, "Scenery", "Cradle", 16.5 + dx - 0.3, 16.5 + dx + 0.3, 3.3, 3.9, -22.1, -20.9, PAL.wood) end
	local sg = K.gun(F0, "JankfireWeapons", "w_minigun", 4.6, 16.5, 4.6, -21.5, 0, "Case_w_minigun") or K.gun(F0, "JankfireWeapons", "w_katana", 4.4, 16.5, 4.6, -21.5, 0, "Case_w_katana")
	if sg then
		local cf, size = sg:GetBoundingBox()
		sg:PivotTo(sg:GetPivot() + Vector3.new(0, (site or HH.SITE).Position.Y + 3.9 - (cf.Position.Y - size.Y / 2), 0)) -- (its underside on the cradles)
	end
	K.light(box(F0, "Scenery", "ShowLight", 16.2, 16.8, 12.4, 12.6, -21.8, -21.2, PAL.lamp, nil, { ghost = true, tr = 1 }), 12, 1.2, PAL.lamp,
		{ kind = "SpotLight", face = Enum.NormalId.Bottom, angle = 40 })
	-- the lifts (HUBS travel) on the S wall, a pair either side of the stair
	put("ht_lift", at(12, 0, 32, 180))
	put("ht_lift", at(-10.4, 0, 32, 180))
	-- (4 Dec 2026, the owner: "Can we remove the other hubs? We just need main and house hunt!") no HUBS terminal: there is
	-- nowhere to travel (it stood beside the lift: K.travelTerminal(K.at(F0, 18.85, 30.5, 0))). The ranked boards every
	-- other hub had (play-party's BoardSpots, duels and party) moved here: the E wall's middle bay over the sofas, either
	-- side of its pendant
	if LOBBY then
		local ex = if CLASSIC then 27.93 else 27.98 -- (0.02 off the side wall's face, the classic skin 0.05 on it: no shared faces for the flicker finder)
		for _, bd in { { -4.1, "duels" }, { 4.1, "party" } } do K.boardSpot(K.facing(ex, bd[1], -1, 0, 7.4), bd[2], 5.8, 4.4) end
	else
		K.travelTerminal(K.at(F0, 18.85, 30.5, 0))
	end
	K.wordSign(K.facing(12, 29.6, 0, -1), "Scenery", "LiftSign", 7.5, 1.6, 0, 10.9, 0, "HUBS", { accent = PAL.accent, bg = NAVY })

	if not LOBBY then
	-- ============================================================== THE BALLROOM (the pads; x -26..26, z -34..-153)
	-- (round 2: 17-long bays for the bigger pad, a cove where the vault springs, runner branches to every pad)
	-- (round 3, judges round 2/3: a pale stone floor; each pad in front of its own lit recess (the wall pushed back 2.5
	-- between the pilasters); thick ribs; the chandeliers a step down so the pads are the brightest things; each pad's
	-- blade on its own gantry; ONE thing on the end wall: the big cup in a lit niche. And (main, the copy risk: a straight
	-- mirrored hall reads as the reference's pad runway) a CROSSING in the middle: the third bay opens into two side
	-- alcoves (the spectate board W, the hall's counts E) under the skylight, the walk splitting round a round settee;
	-- two pads a side before it, three after)
	local BAY = 17
	local BZ0 = -34
	local BZ1 = BZ0 - 7 * BAY
	local PADBAY = { 0, 1, 3, 4, 5 } -- (the bays the pads stand in, in K.MODES order; bay 2 the crossing, bay 6 the stage)
	local XB = 2 -- (the crossing's bay)
	local function bz(k) return BZ0 - k * BAY end -- (bay k runs bz(k) .. bz(k + 1))
	box(F0, "Shell", "Floor", -40, 40, -1, 0, BZ1 - 2, BZ0, "a3947f")
	for _, x in { -36, -28, -20, -12, 12, 20, 28, 36 } do box(F0, "Scenery", "FloorJoint", x - 0.15, x + 0.15, 0, 0.02, BZ1, BZ0, "8c806e") end
	for k = 1, 13 do local z = BZ0 - k * BAY / 2; box(F0, "Scenery", "FloorJoint", -40, 40, 0, 0.02, z - 0.15, z + 0.15, "8c806e") end
	for _, s in { -1, 1 } do
		box(F0, "Shell", "Wall", s * 28.5, s * 30.5, 0, 18.6, bz(XB) - 1.8, BZ0, PAL.wall2, PLASTER) -- (the recesses' backs)
		box(F0, "Shell", "Wall", s * 28.5, s * 30.5, 0, 18.6, BZ1 - 2, bz(XB + 1) + 1.8, PAL.wall2, PLASTER)
		box(F0, "Shell", "Wall", s * 26, s * 28.5, 17.4, 18.6, BZ1 - 2, BZ0, PAL.wall2, PLASTER) -- (their head, the crossing's lintel)
		box(F0, "Shell", "Wall", s * 26, s * 28.5, 0, 17.4, BZ0 - 1.8, BZ0, PAL.wall2, PLASTER)
		box(F0, "Shell", "Wall", s * 26, s * 28.5, 0, 17.4, BZ1 - 2, bz(6) + 1.8, PAL.wall2, PLASTER) -- (the stage's bay: solid)
		for k = 1, 5 do box(F0, "Shell", "Wall", s * 26, s * 28.5, 0, 17.4, bz(k) - 1.8, bz(k) + 1.8, PAL.wall2, PLASTER) end
		for _, k in PADBAY do -- (each pad's recess lit from its head, warm, onto its back)
			local rl = box(F0, "Scenery", "RecessLight", s * 26.3, s * 28.2, 17.25, 17.4, bz(k + 1) + 2.2, bz(k) - 2.2, PAL.warm, MAT.Neon, { ghost = true, noshadow = true, tr = 0.5 })
			K.light(rl, 18, 0.9, PAL.warm, { kind = "SurfaceLight", face = Enum.NormalId.Bottom, angle = 150 })
		end
		-- the crossing's alcove: 10 deep, as tall as the recesses, a flat lit ceiling
		local za, zb = bz(XB) - 1.8, bz(XB + 1) + 1.8
		box(F0, "Shell", "Wall", s * 38, s * 40, 0, 18.6, zb - 2, za + 2, PAL.wall2, PLASTER)
		for _, zz in { za, zb } do box(F0, "Shell", "Wall", s * 28.5, s * 38, 0, 18.6, if zz == za then za else zz - 2, if zz == za then za + 2 else zz, PAL.wall2, PLASTER) end
		box(F0, "Shell", "AlcoveLid", s * 28.5, s * 38, 17.4, 18.6, zb, za, PAL.soffit, PLASTER) -- (27 Nov, ZFight: between its walls, not into them)
		for _, zz in { za - 3.4, zb + 3.4 } do K.panel(F0, s * 33, 17.4, zz, 3, 4, { bright = 1.1, range = 20, lightHex = PAL.warm }) end
	end
	-- W: the spectate board (play-party draws the games on it); E: the hall's counts (IN QUEUE, HubConsole writes it)
	local zx = (bz(XB) + bz(XB + 1)) / 2
	K.spectateSpot(K.facing(-37.95, zx, 1, 0, 9.0), 11.6, 7.4)
	for i, t in { { -34.6, -32.0, 1.0 }, { -32.0, -29.4, 2.0 } } do -- (tiered seats, rising toward the hall)
		box(F0, "Shell", "Tier", t[1], t[2], 0, t[3], zx - 4, zx + 4, PAL.wood2, MAT.WoodPlanks)
		box(F0, "Scenery", "TierCushion", t[1] + 0.2, t[2] - 0.2, t[3], t[3] + 0.35, zx - 3.8, zx + 3.8, "6f8a76", CARPET)
	end
	K.light(box(F0, "Scenery", "BoardWash", -34.3, -33.7, 16.6, 16.8, zx - 0.3, zx + 0.3, PAL.lamp, nil, { ghost = true, tr = 1 }), 16, 0.7, PAL.lamp,
		{ kind = "SpotLight", face = Enum.NormalId.Bottom, angle = 80 })
	K.trophyCase(K.facing(35.2, zx, -1, 0), 8)
	K.light(box(F0, "Scenery", "CaseWash", 33.7, 34.3, 16.6, 16.8, zx - 0.3, zx + 0.3, PAL.lamp, nil, { ghost = true, tr = 1 }), 16, 0.7, PAL.lamp,
		{ kind = "SpotLight", face = Enum.NormalId.Bottom, angle = 80 })
	box(F0, "Shell", "Wall", -30.5, 30.5, 0, 28, BZ1 - 2, BZ1, PAL.wall2, PLASTER)
	for k = 0, 6 do put("ht_vault", at(0, 0, BZ0 - BAY / 2 - k * BAY), { solid = true }) end
	for k = 0, 7 do put("ht_vaultrib", at(0, 0, bz(k))) end
	box(F0, "Shell", "VaultLid", -30.45, 30.45, 27.4, 28.4, BZ1 - 1.95, BZ0, PAL.ceil, PLASTER) -- (closes the space over the shell) (27 Nov, ZFight: inside the end wall)
	for _, s in { -1, 1 } do
		box(F0, "Scenery", "CoveLedge", s * 24.9, s * 26, 17.43, 17.9, BZ1, BZ0, PAL.ceil, PLASTER, { ghost = true }) -- (27 Nov, ZFight: off the undersides of the lintel and the capitals)
		local cv = box(F0, "Scenery", "Cove", s * 24.9, s * 25.4, 17.9, 17.96, BZ1 + 0.5, BZ0 - 0.5, PAL.warm, MAT.Neon, { ghost = true, noshadow = true, tr = 0.5 }) -- (27 Nov, ZFight: under the tops of the pilasters)
		K.light(cv, 22, 0.5, PAL.warm, { kind = "SurfaceLight", face = Enum.NormalId.Top, angle = 150 })
	end
	for k = 1, 6 do
		for _, s in { -1, 1 } do put("ht_pilasterMid", at(s * 26, 0, bz(k), if s < 0 then 90 else -90), { solid = true }) end
	end
	-- the crossing's skylight: a lit panel in the vault's crown, in a deep frame
	local SZ0, SZ1 = bz(XB) - 2.5, bz(XB + 1) + 2.5
	local sk = box(F0, "Scenery", "Skylight", -4, 4, 25.75, 25.85, SZ1, SZ0, "fff6e8", MAT.Neon, { ghost = true, noshadow = true })
	K.light(sk, 30, 0.8, "fff6e8", { kind = "SurfaceLight", face = Enum.NormalId.Bottom, angle = 120 })
	for _, sx in { -1, 1 } do box(F0, "Scenery", "SkylightFrame", sx * 4, sx * 5.2, 24.9, 25.9, SZ1 - 1.2, SZ0 + 1.2, PAL.ceil, PLASTER) end
	for _, zz in { SZ0, SZ1 } do box(F0, "Scenery", "SkylightFrame", -5.2, 5.2, 25.1, 25.9, zz - 0.6, zz + 0.6, PAL.ceil, PLASTER) end
	for _, k in { 1, 4 } do
		local cz = BZ0 - BAY / 2 - k * BAY
		put("ht_chandelier", at(0, 25.9, cz))
		K.light(box(F0, "Scenery", "ChandelierLight", -0.3, 0.3, 22.4, 22.6, cz - 0.3, cz + 0.3, PAL.lamp, nil, { ghost = true, tr = 1 }), 34, 1.05, PAL.lamp)
	end
	-- the crossing's middle: a round settee (a hotel's borne) on a low stone dais; the walk splits round it
	cyl(F0, "Shell", "CrossDais", 0, 0, 0.5, zx, 13, PAL.stone, MARBLE)
	cyl(F0, "Scenery", "CrossDaisNosing", 0, 0.45, 0.6, zx, 13.4, PAL.stone2)
	cyl(F0, "Shell", "BorneSeat", 0, 0.55, 2.1, zx, 8.4, "b8ab97", CARPET) -- (27 Nov, ZFight: its foot inside the base)
	cyl(F0, "Scenery", "BorneBase", 0, 0.5, 0.9, zx, 8.8, PAL.wood)
	cyl(F0, "Shell", "BorneBack", 0, 2.1, 3.8, zx, 3.2, "b8ab97", CARPET)
	cyl(F0, "Scenery", "BorneCap", 0, 3.8, 4.2, zx, 3.6, PAL.wood)
	-- the floor: a stone walk down the middle (split round the dais), a pale threshold from it into each pad
	local WALK, EDGE = "9c907d", "d2c7b4" -- (round 5: the walk a step darker than the field, its edges pale)
	box(F0, "Scenery", "Runner", -3, 3, -0.05, 0.07, bz(XB) - 0.6, BZ0, WALK)
	box(F0, "Scenery", "Runner", -3, 3, -0.05, 0.07, BZ1 + 15.5, bz(XB + 1) + 0.6, WALK)
	for _, sx in { -1, 1 } do
		box(F0, "Scenery", "RunnerEdge", sx * 3, sx * 3.45, -0.085, 0.105, bz(XB) - 0.6, BZ0, EDGE)
		box(F0, "Scenery", "RunnerEdge", sx * 3, sx * 3.45, -0.085, 0.105, BZ1 + 15.5, bz(XB + 1) + 0.6, EDGE)
		box(F0, "Scenery", "Runner", sx * 7.2, sx * 10.2, -0.05, 0.07, bz(XB + 1) + 0.6, bz(XB) - 0.6, WALK)
	end
	for _, zz in { bz(XB) - 0.6, bz(XB + 1) + 0.6 } do box(F0, "Scenery", "Runner", -10.2, 10.2, -0.05, 0.07, zz - 1.5, zz + 1.5, WALK) end
	-- one sign at the hall's entrance says how the pads work (round 4 of the pads: not on every board)
	-- (26 Nov, the owner: no one-line signs. the STEP ON A SIDE sign and its rods over the fountain are gone)
	-- the pads: five a side in K.MODES order (1V1 nearest the doors), each in its bay facing the walk (its blade on its
	-- own gantry); a pale threshold into each
	for i, md in K.MODES do
		local z = BZ0 - BAY / 2 - PADBAY[i] * BAY
		-- (the classic pad, the owner's pick: flush in front of its recess, its back edge at 24.2; its board and its plaque on
		-- the recess's back wall, the plaque under the cove)
		local dp = (K.CLASSIC_SIZE[md.id] or { 13.6, 11 })[2]
		local fx = 24.2 - dp
		-- (the owner, 21 Nov: "changed my mind no angeld") the board and its plaque FLAT on the recess's back wall, as on the
		-- Rotunda: the board's middle at 9.8, the plaque over it at 14.6
		for _, s in { -1, 1 } do
			K.pad(K.facing(s * fx, z, s, 0), md, if s < 0 then "lifts" else "east", if s < 0 then md.id else md.id .. "_e",
				{ lampY = 16, boardAt = K.facing(s * 28.45, z, -s, 0, 9.8), headerAt = K.facing(s * 28.45, z, -s, 0, 15.3), accent = PAL.accent }) -- (27 Nov, ZFight: the plaque's lip clear of the board's frame)
		end
		for _, s in { -1, 1 } do
			box(F0, "Scenery", "Threshold", s * 3.45, s * fx, -0.05, 0.07, z - 1.5, z + 1.5, WALK)
			for _, dz in { -1.5, 1.5 } do box(F0, "Scenery", "ThresholdEdge", s * 3.45, s * fx, -0.085, 0.105, z + dz - 0.22, z + dz + 0.22, EDGE) end
			K.light(box(F0, "Scenery", "BayWash", s * 19 - 0.3, s * 19 + 0.3, 18.4, 18.6, z - 0.3, z + 0.3, PAL.lamp, nil, { ghost = true, tr = 1 }), 24, 0.6, PAL.warm,
				{ kind = "SpotLight", face = Enum.NormalId.Bottom, angle = 70 })
		end
	end
	-- the stage: a two-step dais; the end wall ONE thing: the big cup on the dais in a tall niche lit from behind, two
	-- spots on it from the vault; the ranked boards on the stage bay's side walls, facing in
	box(F0, "Shell", "Stage", -24, 24, 0, 1.2, BZ1, BZ1 + 14, "8a6a50", MAT.WoodPlanks)
	box(F0, "Shell", "StageStep", -24, 24, 0, 0.6, BZ1 + 14, BZ1 + 15.2, "8a6a50", MAT.WoodPlanks)
	box(F0, "Scenery", "StageNosing", -24, 24, 1.2, 1.4, BZ1 + 13.6, BZ1 + 14.2, PAL.stone)
	-- (round 4, judge round 3: a real end piece) a tall chunky niche, its back a step darker, lit warm from its sill and its
	-- head; the cup 1.3x on a round plinth with a lit lip; a warm spot from above
	box(F0, "Scenery", "NicheBack", -12, 12, 1.2, 21, BZ1, BZ1 + 0.2, "a3947f", PLASTER)
	for _, sx in { -1, 1 } do box(F0, "Scenery", "NicheJamb", sx * 12, sx * 14.6, 0, 23.4, BZ1, BZ1 + 2.6, PAL.wall, PLASTER) end
	box(F0, "Scenery", "NicheHead", -14.6, 14.6, 21, 23.4, BZ1, BZ1 + 2.6, PAL.wall, PLASTER)
	local ns = box(F0, "Scenery", "NicheSill", -11.8, 11.8, 1.2, 1.4, BZ1 + 0.2, BZ1 + 0.6, PAL.warm, MAT.Neon, { ghost = true, noshadow = true, tr = 0.3 })
	K.light(ns, 22, 0.8, PAL.warm, { kind = "SurfaceLight", face = Enum.NormalId.Top, angle = 120 })
	local nh = box(F0, "Scenery", "NicheCove", -11.8, 11.8, 20.8, 21, BZ1 + 0.2, BZ1 + 2.4, PAL.warm, MAT.Neon, { ghost = true, noshadow = true, tr = 0.3 })
	K.light(nh, 22, 0.6, PAL.warm, { kind = "SurfaceLight", face = Enum.NormalId.Bottom, angle = 120 })
	cyl(F0, "Shell", "TrophyPlinth", 0, 1.2, 3.6, BZ1 + 8, 10, PAL.stone, MARBLE)
	cyl(F0, "Scenery", "TrophyPlinthLip", 0, 3.1, 3.35, BZ1 + 8, 10.3, PAL.wood)
	local cup = put("ht_trophy", at(0, 3.6, BZ1 + 9.8), { solid = true }) -- (27 Nov, Clip v2: 1.2 into the niche's head: out of it)
	if cup then
		cup:ScaleTo(1.3)
		for _, d in cup:GetDescendants() do if d:IsA("BasePart") then d.Color = if d.Color.R > 0.75 then K.c3("a89466") else K.c3("8f7a52") end end
	end
	local top = K.part("Scenery", "TrophySpot", F0 * CFrame.new(0, 25.4, BZ1 + 9), Vector3.new(0.4, 0.4, 0.4), PAL.lamp, nil, { ghost = true, tr = 1 })
	local tl = Instance.new("SpotLight"); tl.Face = Enum.NormalId.Bottom; tl.Range = 30; tl.Brightness = 1.0; tl.Angle = 50; tl.Color = K.c3(PAL.lamp); tl.Shadows = true; tl.Parent = top
	for _, sx in { -1, 1 } do K.light(box(F0, "Scenery", "StageLight", sx * 18 - 0.3, sx * 18 + 0.3, 11.8, 12, BZ1 + 8 - 0.3, BZ1 + 8 + 0.3, PAL.lamp, nil, { ghost = true, tr = 1 }), 26, 0.9, PAL.warm) end
	for _, sx in { -1, 1 } do
		local sp = K.part("Scenery", "TrophySpot", F0 * CFrame.lookAt(Vector3.new(sx * 7, 22, BZ1 + 22), Vector3.new(0, 13, BZ1 + 8)), Vector3.new(0.4, 0.4, 0.4), PAL.lamp, nil, { ghost = true, tr = 1 })
		local l = Instance.new("SpotLight"); l.Face = Enum.NormalId.Front; l.Range = 34; l.Brightness = 0.7; l.Angle = 36; l.Color = K.c3(PAL.lamp); l.Shadows = false; l.Parent = sp
	end
	K.boardSpot(K.facing(-20.3, BZ1 + 0.05, 0, 1, 9.0), "duels", 9.6, 7.4)
	K.boardSpot(K.facing(20.3, BZ1 + 0.05, 0, 1, 9.0), "party", 9.6, 7.4)

	-- ============================================================== THE GYM AND BOXING CLUB (west)
	K.gym(CFrame.Angles(0, math.pi, 0), { x0 = 30, x1 = 92, z0 = -32, z1 = 32, h = 24, rings = { { 46, -14 }, { 76, -14 }, { 46, 14 }, { 76, 14 } },
		locker = { x0 = 52, x1 = 88, z0 = 36, z1 = 60, door = { 66, 74 } } })
	put("ht_doorS", at(-28, 0, 0, 90))
	put("ht_doorS", at(-30, 0, 0, -90)) -- (the gym's side of the same door)

	end -- (not LOBBY: the ballroom and the gym)
	if not LOBBY or BAR then
	-- ============================================================== THE LOUNGE BAR (east: x 30..66, z -2..30, low)
	local BX0, BX1, BZa, BZb, BH = 30, 66, -2, 30, 14
	-- (3 Dec, the owner: "redo lounge entirely make a few different types, 3 lounges!") opts.lounge: "A" / "B" / "C",
	-- HubLounge's three (its floor, ceilings, linings, furniture, lights and the games' places); nil: the lounge as it was
	local LGV = opts.lounge
	if not LGV then box(F0, "Shell", "Floor", BX0, BX1 + 2, -1, 0, BZa - 2, BZb + 2, "7a6450", MAT.WoodPlanks) end
	box(F0, "Shell", "Roof", BX0, BX1 + 2, BH, BH + 1, BZa - 2, BZb + 2, PAL.soffit, PLASTER)
	box(F0, "Shell", "Wall", BX0, BX1, 0, BH, BZa - 2, BZa, PAL.wall2, PLASTER)
	box(F0, "Shell", "Wall", BX0, BX1, 0, BH, BZb, BZb + 2, PAL.wall2, PLASTER)
	K.wall(CFrame.Angles(0, -math.pi / 2, 0), "Wall", BZa - 2, BZb + 2, 0, BH, -(BX1 + 2), -BX1, PAL.wall2, { { 20, 28, 10 } }, PLASTER) -- (the golf room's door)
	local GOLFDOOR = PAL.wood -- (the golf door's frame: the lounge's own wood with opts.lounge)
	if LGV then
		-- (4 Dec, the owner's notes: the kit surround's chamfered corner read as a grey wedge under its head, and the LOUNGE
		-- sign hung over the alcove, not the door) a plain square casing on the lobby's side (HubLounge makes the lounge's
		-- side in its own wood), the LOUNGE sign on its head, under the alcove's cornice (12.2)
		for _, zz in { { 8.2, 10.0 }, { 18.0, 19.8 } } do
			box(F0, "Scenery", "LoungeDoorJamb", 27.3, 28, 0, 10.9, zz[1], zz[2], PAL.ceil)
			box(F0, "Scenery", "LoungeDoorPlinth", 27.15, 28, 0, 0.9, zz[1] - 0.1, zz[2] + 0.1, PAL.stone2)
		end
		box(F0, "Scenery", "LoungeDoorHead", 27.3, 28, 10.0, 12.1, 8.0, 20.0, PAL.ceil)
		-- (the opening's sides and underside lined through the wall: they showed raw plaster and a dark band)
		for _, zz in { { 10.0, 10.1 }, { 17.9, 18.0 } } do box(F0, "Scenery", "LoungeDoorReveal", 28, 30, 0, 9.9, zz[1], zz[2], PAL.ceil) end
		box(F0, "Scenery", "LoungeDoorReveal", 28, 30, 9.9, 10.0, 10.0, 18.0, PAL.ceil)
		K.wordSign(K.facing(27.25, 14, -1, 0), "Scenery", "WaySign", 6.4, 1.1, 0, 11.05, 0, "LOUNGE", { accent = PAL.accent, bg = NAVY, lip = 0.2, back = 0.3 })
		local LG = require(game:GetService("ServerStorage"):WaitForChild("PolishBackup").HubLounge:Clone())
		HH.lastLounge = LG.build(K, F0, LGV, { PLASTER = PLASTER, MARBLE = MARBLE, CARPET = CARPET })
		GOLFDOOR = LG.DOOR and LG.DOOR[LGV] or PAL.wood
	else
		put("ht_doorS", at(30.02, 0, 14, 90)) -- (the bar's side of the door from the lobby; 0.02 off the wall: the ZFight finder's hits, vehicles 4 Dec)
		put("ht_doorS", at(27.98, 0, 14, -90))
	end
	if LGV then
	else
	-- (round 3, judge round 2: the lounge fell to near-black and was a plain box) a cream coffered ceiling, lamps in the
	-- coffers, three ring lights; a raised seating step along the N wall
	-- (27 Nov, Clip v2: the chandeliers, 5.9 across, hung into the beams across the room 6 apart: those beams are gone, the
	-- three along it stay, so the ceiling is long bays the chandeliers hang down the middle of)
	box(F0, "Scenery", "Beam", BX1 - 6 - 0.8, BX1 - 6 + 0.8, BH - 1.4, BH + 0.1, BZa, BZb, PAL.ceil, PLASTER, { ghost = true })
	for _, z in { 6, 14, 22 } do box(F0, "Scenery", "Beam", BX0, BX1, BH - 1.4, BH + 0.1, z - 0.8, z + 0.8, PAL.ceil, PLASTER, { ghost = true }) end
	for _, p in { { 39, 2 }, { 51, 2 }, { 57, 18 }, { 39, 26 }, { 57, 26 } } do K.panel(F0, p[1], BH, p[2], 3, 3, { bright = 1.0, range = 22, lightHex = PAL.warm }) end
	for _, p in { { 39, 10 }, { 51, 10 }, { 45, 18 } } do
		put("ht_chandelier", at(p[1], BH, p[2]))
		K.light(box(F0, "Scenery", "ChandelierLight", p[1] - 0.3, p[1] + 0.3, BH - 2.6, BH - 2.4, p[2] - 0.3, p[2] + 0.3, PAL.lamp, nil, { ghost = true, tr = 1 }), 20, 0.9, PAL.lamp)
	end
	box(F0, "Shell", "SeatStep", 32, 60, 0, 0.8, BZa, 6, PAL.wood2, MAT.WoodPlanks)
	box(F0, "Scenery", "SeatStepNosing", 32, 60, 0.5, 0.95, 5.5, 6.3, PAL.wood)
	K.bar(K.at(F0, 62, 14, 90), 14) -- (its drinkers on the west side)
	-- (polish, judges: the lounge's weakest point) the back-bar: a chunky wood built-in on the E wall behind the bar, three lit
	-- shelves in it, a cornice; the golf door framed in the same wood, its name over it
	box(F0, "Shell", "BackBar", 64.9, 66, 0, 11.2, 5.4, 19.2, PAL.wood2)
	box(F0, "Scenery", "BackBarCornice", 64.4, 66, 11.2, 12.2, 5.0, 19.6, PAL.wood)
	for _, y in { 4.6, 7.0, 9.4 } do
		local sh = box(F0, "Scenery", "BackBarShelfLight", 64.85, 64.95, y, y + 0.15, 6.0, 18.6, PAL.warm, MAT.Neon, { ghost = true, noshadow = true, tr = 0.4 })
		K.light(sh, 8, 0.5, PAL.warm, { kind = "SurfaceLight", face = Enum.NormalId.Left, angle = 120 })
	end
	for _, x in { 36.2, 55.8 } do
		put("ht_sofa", at(x, 0.8, 0.2, 0), { solid = true })
		put("ht_table", at(x, 0.8, 3.4, 0), { solid = true })
	end
	-- (round 4, judge round 3: one big set piece) the fireplace on the N wall: a stone surround, a mantel, a lit firebox
	box(F0, "Shell", "Fireplace", 40, 52, 0.8, 9.2, BZa, BZa + 1.6, PAL.stone, MARBLE)
	box(F0, "Scenery", "Firebox", 43, 49, 1.2, 5.2, BZa + 1.55, BZa + 1.7, "2e2722")
	box(F0, "Shell", "Hearth", 40.6, 51.4, 0.8, 1.1, BZa + 1.6, BZa + 3.2, PAL.stone)
	for i, y in { 1.45, 1.85 } do
		K.part("Scenery", "Log", F0 * CFrame.new(46 + (i - 1.5) * 0.6, y, BZa + 1.95), Vector3.new(4.2, 0.55, 0.55), "4a3426", MAT.Wood, { shape = Enum.PartType.Cylinder })
	end
	local fire = box(F0, "Scenery", "Fire", 44, 48, 1.2, 2.2, BZa + 1.72, BZa + 1.8, "ff7a2a", MAT.Neon, { ghost = true, noshadow = true, tr = 0.35 })
	for i, f in { { 44.9, 1.5, 2.6 }, { 46.0, 1.9, 3.3 }, { 47.1, 1.5, 2.7 } } do -- (shaped flames: tall wedges standing on the logs)
		local hgt = f[3] - f[2]
		K.part("Scenery", "Flame", F0 * CFrame.new(f[1], f[2] + hgt / 2 + 0.3, BZa + 2.0), Vector3.new(0.5, hgt, 0.9), if i == 2 then "ffd27a" else "ff9a3a", MAT.Neon,
			{ cls = "WedgePart", ghost = true, noshadow = true, tr = 0.2 })
	end
	K.light(fire, 15, 1.2, "ff9a50")
	box(F0, "Scenery", "Mantel", 39.4, 52.6, 6.0, 6.7, BZa, BZa + 2.2, PAL.wood)
	box(F0, "Scenery", "Overmantel", 41.5, 50.5, 7.2, 12.4, BZa, BZa + 0.4, PAL.wood)
	local mirror = box(F0, "Scenery", "Mirror", 42.2, 49.8, 7.9, 11.7, BZa + 0.4, BZa + 0.5, "7d878c", MAT.Glass) -- (darker: it read as an empty white frame)
	mirror.Reflectance = 0.35
	K.tableSpot(K.at(F0, 40, 15, 0), "board"); K.tableSpot(K.at(F0, 52, 23, 0), "arm")
	K.arcadeSpot(K.at(F0, 36, 28.5, 0)); K.arcadeSpot(K.at(F0, 42, 28.5, 0)) -- (hub-minigames: the 2.8-deep cabinets clear the wall)
	K.codePanelSpot(K.at(F0, 46, BZb, 0)) -- (on the S wall, looking north into the bar)
	palm(62, 1.5); palm(59.5, 26.4) -- (27 Nov, Clip v2: its fronds were 1 into the S wall) -- (26 Nov: the first palm 2 in, its fronds were in the wall) -- (the second palm clear of the golf door's new frame)
	end -- (opts.lounge, else the lounge as it was)
	-- the golf door's frame (every lounge's)
	local GDM = if LGV then MAT.Wood else nil
	for _, zz in { { 19.2, 20.0 }, { 28.0, 28.8 } } do box(F0, "Scenery", "GolfDoorJamb", 64.5, 66, 0, 10.8, zz[1], zz[2], GOLFDOOR, GDM) end -- (27 Nov, ZFight: 0.1 proud of the bar's shelf wall, not flush)
	box(F0, "Scenery", "GolfDoorHead", 64.6, 66, 10.0, 10.8, 19.2, 28.8, GOLFDOOR, GDM)
	-- (4 Dec: opts.golfWing: hub-originals' golf wing (PB.HubGolfWing, built by HubRotHotel after this) takes the room
	-- behind this door; the door, its frame and its sign stay)
	if not opts.golfWing then
		K.golfRoom(F0, { x0 = 70, x1 = 124, z0 = GZ0, z1 = GZ1, h = 18, door = { 68, 20, 28 }, doorSide = "w", doorEnd = "s" })
		for _, x in { 78, 94, 110 } do -- (round 5: no black void through the golf room's door)
			K.light(box(F0, "Scenery", "GolfLight", x - 0.3, x + 0.3, 15.8, 16, 23.7, 24.3, PAL.lamp, nil, { ghost = true, tr = 1 }), 28, 0.9, PAL.lamp)
		end
	end
	K.wordSign(K.facing(65.95, 24, -1, 0), "Scenery", "WaySign", 8, 1.6, 0, 11.9, 0, "SLAP GOLF", { accent = PAL.accent, bg = NAVY })
	if not opts.golfWing then K.light(box(F0, "Scenery", "DoorLight", 70.6, 71, 9, 9.2, 23.8, 24.2, PAL.lamp, nil, { ghost = true, tr = 1 }), 22, 0.8, PAL.warm) end -- (no black void through the door)

	end -- (not LOBBY, or BAR: the bar and the golf room)
	-- ============================================================== THE ARMORY (south-west) and THE SERVICE CORRIDOR (south-east)
	if not LOBBY then K.armory(CFrame.new(-22, 0, 0) * CFrame.Angles(0, math.pi, 0), { d0 = 34, d1 = 80, w = 5.5, h = 12, door = "HotelToTraining" }) end
	-- (the service corridor runs west behind the lobby's S wall: x 4..26, so its open front is all on that wall)
	K.zombieRoom(CFrame.new(24, 0, 32) * CFrame.Angles(0, math.pi, 0), { x0 = -2, x1 = 20, d = 18, h = 11, door = 4, guideSide = 1, guideX = 3.1 })

	-- ============================================================== VIP: the suite at the top of the stair
	K.vip(CFrame.new(0, MZ, 32) * CFrame.Angles(0, math.pi, 0), { w = 12, d = 20, h = 11, front = 20, frontH = H - MZ })

	-- ============================================================== THE REGULARS
	-- Looticus: the shopkeeper, standing behind the shop's counter for good (29 Nov: main's call on the owner's "should there
	-- be an npc?"; no more puffing off to the sofas). His own regular, his place's overrides only: standing (Dune's
	-- mocap idle, his own stretch now and then), no moves, his Shop prompt on the shop's front page
	K.npc(F0, "Looticus", if CLASSIC then 25.7 else 35.2, 0, -16, 90, { as = { pose = "stand", moves = false, idle = K.MX.duneIdle, extra = K.MX.stretch, extraLen = 8.9,
		extraStand = false, extraStandLen = false, every = { 20, 40 }, rise = false, settle = false, prompt = { "Shop", "ShopOpen", "tab:featured" } } })
	K.npcPoint(F0, "Looticus", 1, "spot", "stand", if CLASSIC then 25.7 else 35.2, 0, -16, 90)
	if not LOBBY then
	-- Frisk1636: along the ballroom's stage
	local BZ1 = -34 - 7 * 17
	local FR = { { "stop", -14 }, { "via", -6 }, { "stop", 0 }, { "via", 6 }, { "stop", 14 } }
	K.npc(F0, "Frisk1636", FR[1][2], 1.2, BZ1 + 14.2, 0)
	for k, w in FR do K.npcPoint(F0, "Frisk1636", k, w[1], "stand", w[2], 1.2, BZ1 + 14.2, 0, { pause = if w[1] == "stop" then { 8, 16 } else nil }) end
	-- Dune: round three sides of the gym's first ring
	local Fg = CFrame.Angles(0, math.pi, 0)
	local DU = { { "stop", 32.5, -14, -90 }, { "via", 32.5, -27.4, 180 }, { "stop", 46, -27.4, 180 }, { "via", 61, -27.4, 180 }, { "stop", 61, -14, 90 } }
	K.npc(Fg, "Dune", DU[1][2], 0, DU[1][3], DU[1][4])
	for k, w in DU do K.npcPoint(Fg, "Dune", k, w[1], "stand", w[2], 0, w[3], w[4], { pause = if w[1] == "stop" then { 4, 8 } else nil }) end
	end -- (not LOBBY: Frisk1636 and Dune)
	for _, d in f:GetDescendants() do
		if d:IsA("BasePart") and (d.Name == "SpectatePanel" or d.Name == "LiveBoardPanel") then
			d.Color = K.c3(NAVY)
			for _, face in { Enum.NormalId.Front, Enum.NormalId.Back } do -- (a lit navy face, with its name, under whatever the board shows)
				local g = Instance.new("SurfaceGui"); g.Name = "Rest"; g.Face = face; g.LightInfluence = 0; g.Brightness = 1.4
				g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud; g.PixelsPerStud = 20; g.Parent = d
				local fr = Instance.new("Frame"); fr.Size = UDim2.fromScale(1, 1); fr.BackgroundColor3 = K.c3(NAVY); fr.BorderSizePixel = 0; fr.Parent = g
				local t = Instance.new("TextLabel"); t.BackgroundTransparency = 1; t.Size = UDim2.fromScale(0.84, 0.3); t.Position = UDim2.fromScale(0.08, 0.26)
				t.Font = Enum.Font.GothamBlack; t.TextScaled = true; t.TextColor3 = K.c3("f2f0ea")
				t.Text = if d.Name == "SpectatePanel" then "SPECTATE" else "RANKED"; t.Parent = fr
				local u = Instance.new("TextLabel"); u.BackgroundTransparency = 1; u.Size = UDim2.fromScale(0.7, 0.14); u.Position = UDim2.fromScale(0.15, 0.6)
				u.Font = Enum.Font.GothamSemibold; u.TextScaled = true; u.TextColor3 = K.c3("c8d0e0"); u.Parent = fr
				u.Text = if d.Name == "SpectatePanel" then "LIVE MATCHES" elseif (d.Position - (HH.SITE).Position).X < 0 then "DUELS" else "PARTIES"
			end
		elseif d:IsA("Frame") and d.Parent and d.Parent:IsA("SurfaceGui") and d.Parent.Parent and d.Parent.Parent.Name == "CountBoard" then d.BackgroundColor3 = K.c3(NAVY)
		elseif d:IsA("BasePart") and d.Name == "MiniGameSpot" and d:GetAttribute("Game") == "golf" then
			d:SetAttribute("Door", Vector3.new(-28, 0, 24 - (GZ1 - 50))) -- (from the course's middle (z1 - 50) to the door's, z 24) -- (hub-minigames: the PLAY prompt just inside the golf room's door; LEAVE puts golfers back there)
		elseif d:IsA("BasePart") and d.Name == "TableRug" then d.Color = K.c3("8f8a76"); d.Material = MAT.SmoothPlastic -- (the kit's rug is near-black in the lounge's warm light)
		elseif d:IsA("BasePart") and d.Name:match("^ht_vault%d") then d.Color = K.c3("bdb09b") -- (round 3: the vault a step down: the pads the brightest)
		elseif d:IsA("BasePart") and d.Name == "StoolStem" then d.Size = Vector3.new(d.Size.X, 1.2, 1.2) -- (thick pedestals)
		elseif d:IsA("BasePart") and d.Name == "StoolFoot" then d.Size = Vector3.new(d.Size.X, 1.9, 1.9); d.Color = K.c3("a89466")
		elseif d:IsA("BasePart") and d.Name == "BarCounter" then d.Color = K.c3(PAL.wood); d.Material = MAT.Wood
		elseif d:IsA("BasePart") and d.Name == "BarTop" then d.Color = K.c3(PAL.stone)
		elseif d:IsA("BasePart") and d.Name == "BarShelfWall" then d.Color = K.c3(PAL.wood2)
		elseif d:IsA("BasePart") and d.Name == "StoolSeat" then d.Color = K.c3("6f8a76")
		elseif d:IsA("BasePart") and d.Name:match("^ht_coffer") then d.Color = K.c3("c9bca8") -- (round 4: the ceiling a step under the walls)
		end
	end
	-- (round 4) the bar's shelves: three big brass urns a shelf, not rows of little things (no bottles: the content rating)
	local rows = {}
	for _, d in f:GetDescendants() do
		if d:IsA("BasePart") and d.Name == "Bottle" then
			local y = math.floor(d.Position.Y * 2 + 0.5)
			rows[y] = rows[y] or {}; table.insert(rows[y], d)
		end
	end
	for _, list in rows do
		table.sort(list, function(a, b) return (a.Position.X + a.Position.Z) < (b.Position.X + b.Position.Z) end)
		for i, d in list do
			if i == 2 or i == math.ceil(#list / 2) + 1 or i == #list - 1 then
				local h = d.Size.X
				d.Size = Vector3.new(1.7, 1.5, 1.5); d.CFrame = d.CFrame + Vector3.new(0, (1.7 - h) / 2, 0); d.Color = K.c3("a89466"); d.Material = MAT.SmoothPlastic; d.Name = "Urn"
			else d:Destroy() end
		end
	end
	-- (26 Nov, main's list: HubSeat tags) a seat on every kit sofa cushion and armchair, so players can sit where the regulars do
	for _, d in f:GetDescendants() do
		if d:IsA("Model") and d.Name == "ht_sofa" then K.seatsOn(d, nil, 3) elseif d:IsA("Model") and d.Name == "ht_armchair" then K.seatsOn(d, nil, 1) end
	end
	-- (29 Nov, the owner: "can you fix the skirting/moulding so it goes all the way around") the dado round every wall of
	-- the lobby, the shop's room and the PLAY portal's sleeves, corners wrapped (HH.skirt). A face: its normal n (into the
	-- room), its plane's place along n, the span along up x n, spans that count as wall with none behind (a return round
	-- an outside corner). Inside corners: the N, S and side faces stop a dado's depth short (0.61), the other runs through
	do
		local X, Z = Vector3.xAxis, Vector3.zAxis
		local EN = if CLASSIC then 27.78 else 27.39 -- (CLASSIC: the N and S runs to the lounge dado's face, 0.22 off the side walls)
		local faces = { { "N", Z, -32, -EN, EN }, { "S", -Z, -32, -EN, EN } }
		if not CLASSIC then
			for _, fc in { { "W", X, -28, -32, 32 }, { "E", -X, -28, -32, 32 }, { "shop N wall", Z, -24, 27.39, 38.89, { { 27.39, 28 } } },
				{ "shop S wall", -Z, 8, -38.89, -27.39, { { -28, -27.39 } } }, { "shop back", -X, -39.5, -24, -8 } } do table.insert(faces, fc) end
		end
		if PORTAL then
			for _, sx in { -1, 1 } do
				local a, b = sx * (PX - 0.61), sx * (PX + 2.61)
				table.insert(faces, { "portal front " .. sx, Z, -28.6, math.min(a, b), math.max(a, b),
					{ { math.min(sx * (PX + 2), b), math.max(sx * (PX + 2), b) }, { math.min(a, sx * PX), math.max(a, sx * PX) } } })
				table.insert(faces, { "portal outer " .. sx, sx * X, PX + 2, if sx > 0 then 28.6 else -31.39, if sx > 0 then 31.39 else -28.6 })
				table.insert(faces, { "portal inner " .. sx, -sx * X, -PX, if sx > 0 then -34 else 28.6, if sx > 0 then -28.6 else 34 })
			end
		end
		HH.lastSkirt = HH.skirt(K, f, faces)
		if CLASSIC then -- (the side walls: the classic lounge's skin, dado, ledge and cornice, layer by layer)
			for _, layer in HH.CLASSIC_LAYERS do HH.lastSkirt ..= " | " .. HH.skirt(K, f, { { "W", X, -28, -32, 32 }, { "E", -X, -28, -32, 32 } }, layer) end
		end
	end
	return f
end

-- (3 Dec 2026) THE GRAND ROTUNDA's spawn lobby, its side walls in the classic Rotunda's spawn-lounge look. The owner: "can
-- we bring back the old rotunda hotel spawn thingy I liked it wayy more, well I like the elevator part of the current one,
-- but I liked the left and right wall more of the old and how it was decorated can you mix the two?"; asked which old, the
-- owner picked "The classic Rotunda" (Map.Hub.Classic's spawn lounge, HubRotundaRooms' "lounge" wing, place v810): under the
-- galleries, the lounge's warm grey wall, its wood dado to hand height with a pale ledge on it, a cream cornice; the
-- showroom down the W wall (each bundle on a plinth in front of a dark board in a cream frame with a lit cove, the name
-- on the board); a seat group on the E wall (a long sofa on the wall, two armchairs over a low table on a round rug, a
-- drop light), big planters in the corners. On the E wall too (the owner: "Yes, counter forward") the shop's counter
-- forward between the piers, Looticus behind it, the weapons on a board in the same frame behind him. The lift wall,
-- the fountain, the HUBS terminal stay as they are. The lounge's own colours and kit models (Map.Hub.Classic, 3 Dec).
-- Built by HH.build with opts.classicSides (THE GRAND ROTUNDA's lobby; THE HOTEL keeps its own)
HH.CLASSIC = {
	wall = "80746e", dado = "5c4d42", ledge = "c4bfb5", cornice = "b3aea4", board = "262a34", frame = "b3aea4", cove = "d8eef2",
	sill = "68707c", plinth = "b3aea4", foot = "68707c", top = "393e46", ring = "6fc9c9", rug = "56504c",
	seat = { ["3b2a52"] = "c4bfb5", ff4fd8 = "6c6862", d6dbe3 = "b9bec8" }, lamp = { fff1d6 = "ffe2b8", ["2e3140"] = "434a55", ["17141f"] = "434a55" },
	warm = "ffe2b8",
}
-- a kit model's pieces recoloured by the hex in their names (the classic lounge's B.put colour maps)
local function recolor(m, map)
	if not m then return end
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") then
			local hex = p.Name:match("_(%x%x%x%x%x%x)$")
			if hex and map[hex:lower()] then p.Color = Color3.fromHex(map[hex:lower()]) end
			-- (3 Dec, the Play photos: the classic lounge's seats are flat-painted, as HubRotunda's B.put makes them: Roblox's
			-- Fabric weave read as dark wicker, its Metal as grey)
			if p.Material == Enum.Material.Fabric or p.Material == Enum.Material.Metal then p.Material = Enum.Material.SmoothPlastic end
		end
	end
end
-- a kit model put at (x, z) in F0 facing yaw, scaled, then slid so its box's side "side" (a world axis and sign) lies at v
local function placeModel(K, F0, tmpl, name, x, y, z, yaw, scale, map, solid)
	local m = K.put(F0, tmpl, CFrame.new(x, y, z) * CFrame.Angles(0, math.rad(yaw), 0), { solid = solid })
	if not m then return nil end
	m.Name = name
	if scale and scale ~= 1 then m:ScaleTo(m:GetScale() * scale) end
	-- on the floor (or the given height): its box's underside at y
	local cf, sz = m:GetBoundingBox()
	local site = K.S.site
	local foot = site:PointToObjectSpace(cf.Position).Y - sz.Y / 2
	m:PivotTo(m:GetPivot() + site:VectorToWorldSpace(Vector3.new(0, y - foot, 0)))
	if map then recolor(m, map) end
	return m
end
-- its box in the site's frame (min, max), for sliding it against a wall
local function siteBox(K, m)
	local site = K.S.site
	local cf, sz = m:GetBoundingBox()
	local c = site:ToObjectSpace(cf)
	local h = sz / 2
	local mn, mx = Vector3.new(math.huge, math.huge, math.huge), Vector3.new(-math.huge, -math.huge, -math.huge)
	for _, sx in { -1, 1 } do for _, sy in { -1, 1 } do for _, sz2 in { -1, 1 } do
		local v = c * Vector3.new(sx * h.X, sy * h.Y, sz2 * h.Z); mn = mn:Min(v); mx = mx:Max(v)
	end end end
	return mn, mx
end
function HH.classicSides(K, F0, MZ)
	local CL, MAT = HH.CLASSIC, K.MAT
	local box, cyl = K.box, K.cyl
	local G = { ghost = true }
	local out = {}
	-- the showroom (W): three bundles, one in each bay between the piers, each on a plinth in front of its framed board
	for slot, zc in { -16, 0, 16 } do
		local Fq = F0 * CFrame.new(-28, 0, zc) * CFrame.Angles(0, -math.pi / 2, 0) -- (its look +x: into the room; d off the wall = -z)
		box(Fq, "Scenery", "ShowBoard", -4.2, 4.2, 0.7, 9.6, -0.8, -0.24, CL.board)
		for _, s in { -1, 1 } do box(Fq, "Scenery", "ShowJamb", s * 4.2, s * 4.75, -0.04, 10.06, -1.05, -0.2, CL.frame) end
		box(Fq, "Scenery", "ShowHead", -4.75, 4.75, 9.6, 10.1, -1.35, -0.2, CL.frame)
		box(Fq, "Scenery", "ShowCove", -4, 4, 9.46, 9.6, -1.25, -1.0, CL.cove, MAT.Neon, { ghost = true, noshadow = true })
		box(Fq, "Scenery", "ShowSill", -4.2, 4.2, 0.35, 0.7, -1.0, -0.26, CL.sill)
		local plate = box(Fq, "Scenery", "ShowName" .. slot, -3.2, 3.2, 7.75, 9.15, -0.88, -0.8, CL.board, nil, { solid = false })
		K.text(plate, Enum.NormalId.Front, { { "BUNDLE", CL.ring, 0.32, "S" }, { "", "f2f0ea", 0.58 } }, { guiName = "Gui", flat = true, pps = 40 }) -- (HubHolo writes the bundle's name)
		cyl(Fq, "Shell", "PlinthFoot", 0, 0, 0.35, -3.4, 4.6, CL.foot)
		cyl(Fq, "Shell", "Plinth", 0, 0.35, 1.5, -3.4, 4, CL.plinth)
		cyl(Fq, "Scenery", "PlinthTop", 0, 1.4, 1.53, -3.4, 3.6, CL.top, nil, G)
		cyl(Fq, "Scenery", "PlinthRing", 0, 1.36, 1.57, -3.4, 3, CL.ring, MAT.Neon, { ghost = true, noshadow = true })
		cyl(Fq, "Scenery", "PlinthInner", 0, 1.32, 1.61, -3.4, 2.6, CL.top, nil, G)
		cyl(Fq, "Scenery", "PlinthLens", 0, 1.28, 1.65, -3.4, 0.9, CL.ring, MAT.Neon, { ghost = true, noshadow = true })
		K.holo(Fq, "bundle", 0, 1.5 + 2.2, -3.4, 1.8, 3.6, { base = 2.2, slot = slot, prompt = "View bundle" })
		K.light(box(Fq, "Scenery", "ShowLamp", -0.3, 0.3, 9.1, 9.3, -1.9, -1.3, CL.warm, nil, { ghost = true, tr = 1 }), 11, 0.45, CL.warm, { kind = "SpotLight", face = Enum.NormalId.Bottom, angle = 70 })
	end
	-- the shop (E): the counter forward between the piers (concave to the room: the customers' face r 5.5 round (17.2,
	-- -16), 100 degrees), Looticus behind it (THE REGULARS), the weapons on a board in the lounge's frame on the wall
	local CX, CZ, RIN, ROUT, HALF, N = 17.2, -16, 5.5, 7.1, 50, 10
	local half = math.rad(HALF / N)
	for i = 0, N - 1 do
		local th = math.rad(-HALF + (i + 0.5) * 2 * HALF / N)
		local dir = Vector3.new(math.cos(th), 0, math.sin(th))
		local function seg(folder, name, r0, r1, y0, y1, len, hex, m)
			local c = Vector3.new(CX, (y0 + y1) / 2, CZ) + dir * ((r0 + r1) / 2)
			return K.part(folder, name, F0 * CFrame.fromMatrix(c, Vector3.new(-dir.Z, 0, dir.X), Vector3.yAxis), Vector3.new(len, y1 - y0, r1 - r0), hex, m)
		end
		local len = 2 * ROUT * math.tan(half) + 0.02
		seg("Shell", "ShopCounter", RIN, ROUT, 0, 3.4, len, HH.PAL.wood, MAT.Wood)
		seg("Scenery", "ShopCounterKick", RIN - 0.06, ROUT - 0.02, 0, 0.35, len - 0.04, HH.PAL.dark)
		seg("Scenery", "ShopCounterPanel", RIN - 0.1, RIN, 0.9, 2.9, 2 * RIN * math.tan(half) - 0.28, HH.PAL.wood2, MAT.Wood)
		seg("Scenery", "ShopCounterTop", RIN - 0.25, ROUT + 0.1, 3.4, 3.7, 2 * (ROUT + 0.1) * math.tan(half) + 0.04, CL.ledge)
	end
	do
		local Fe = F0 * CFrame.new(28, 0, -16) * CFrame.Angles(0, math.pi / 2, 0) -- (its look -x: into the room)
		box(Fe, "Scenery", "ShowBoard", -6.2, 6.2, 4.4, 10.2, -0.8, -0.24, CL.board)
		for _, s in { -1, 1 } do box(Fe, "Scenery", "ShowJamb", s * 6.2, s * 6.75, 4.0, 10.66, -1.05, -0.2, CL.frame) end
		box(Fe, "Scenery", "ShowHead", -6.75, 6.75, 10.2, 10.7, -1.35, -0.2, CL.frame)
		box(Fe, "Scenery", "ShowCove", -6, 6, 10.06, 10.2, -1.25, -1.0, CL.cove, MAT.Neon, { ghost = true, noshadow = true })
		box(Fe, "Scenery", "ShowSill", -6.2, 6.2, 4.05, 4.4, -1.0, -0.26, CL.sill)
		for i, wid in { "ar", "sniper", "shotgun", "smg" } do -- (two rows of two on the board, as the old display wall's cases had them)
			K.gun(F0, "JankfireWeapons", "w_" .. wid, 3.0, 27.05, if i <= 2 then 8.6 else 6.2, -16 + (if i % 2 == 1 then -3.4 else 3.4), -90, "Show_w_" .. wid)
		end
		for _, zl in { -3.4, 3.4 } do
			K.light(box(Fe, "Scenery", "ShowLamp", zl - 0.3, zl + 0.3, 9.8, 10.0, -1.9, -1.3, CL.warm, nil, { ghost = true, tr = 1 }), 10, 0.5, CL.warm, { kind = "SpotLight", face = Enum.NormalId.Bottom, angle = 70 })
		end
	end
	-- the seat group (E, between the middle piers): the sofa on the wall, the table, two armchairs turned in to it, a round
	-- rug under them, a drop light over the table from the gallery's underside
	cyl(F0, "Scenery", "WingRug", 22.4, -0.05, 0.07, 0, 11, CL.rug, nil, G)
	local sofa = placeModel(K, F0, "bc_sofa", "WingSofa", 25.8, 0, 0, -90, 1.1, CL.seat, true)
	if sofa then local _, mx = siteBox(K, sofa); sofa:PivotTo(sofa:GetPivot() + K.S.site:VectorToWorldSpace(Vector3.new(27.63 - mx.X, 0, 0))) end
	placeModel(K, F0, "rk_coffeetable", "WingTable", 22.6, 0, 0, 90, 1, nil, true)
	if sofa then K.seatsOn(sofa, nil, 3) end
	for _, k in { -1, 1 } do placeModel(K, F0, "bc_armchair", "WingArmchair", 19.4, 0, k * 3.2, 90 + k * 20, 1.1, CL.seat, true) end -- (each turned in toward the table)
	for _, d in K.S.root:GetDescendants() do if d:IsA("Model") and d.Name == "WingArmchair" then K.seatsOn(d, nil, 1) end end
	local dl = placeModel(K, F0, "hb_droplight", "DropLight", 22.6, 0, 0, 0, 0.9, CL.lamp, false)
	if dl then local mn, mx = siteBox(K, dl); dl:PivotTo(dl:GetPivot() + K.S.site:VectorToWorldSpace(Vector3.new(0, (MZ - 1) - mx.Y, 0))) end
	K.light(box(F0, "Scenery", "DropLamp", 22.3, 22.9, 7.4, 7.6, -0.3, 0.3, CL.warm, nil, { ghost = true, tr = 1 }), 18, 0.7, CL.warm)
	-- (no corner planters: 3 Dec, the critic on the Play photos: the SW one poked over the stair's rail, the NE one was
	-- squeezed between the SHOP pier and the counter; the ring props' planter is bigger since vehicles' rebuild)
	return out
end
-- the lounge's wall treatment on a face, for HH.skirt: profiles { name, depth (the layer's), reach (an obstacle this far
-- into it stops it), y0, y1, hex, mat, solid }
HH.CLASSIC_LAYERS = {
	{ "LoungeSkin", 0.05, 0.04, 0, 12.6, "80746e" },
	{ "LoungeDado", 0.22, 0.12, 0, 3.6, "5c4d42" },
	{ "LoungeLedge", 0.5, 0.3, 3.6, 3.95, "c4bfb5" },
	{ "LoungeCornice", 0.8, 0.5, 12.2, 13.0, "b3aea4" },
}

-- (29 Nov 2026) THE GRAND ROTUNDA's fountain made real water. The owner: "can this fountain be actual water, with water
-- falling off the top of fountain like an actual fountain"; main: water in the basin and both dishes, sheets falling
-- off each dish's rim into the one below, splash and mist where they land, a small jet at the top, a quiet recording.
-- On the hotel kit's fountain (ht_fountain, measured from its mesh): the basin's inner wall r 7.0 up to 1.5, its own flat
-- top across it at 1.45 (the water lies just over that: 1.5..1.6); the lower dish's rim r 3.9 at 6.1, its bowl r 3.3 to 6.2 over a floor at 6.0; the upper dish's rim r 2.2 at 8.7,
-- its bowl r 1.8 to 8.8 over 8.6; the finial's top at 10.1. Ff: the fountain's foot in the site's frame; fnt: the kit
-- model (its basin floor tinted a pool lining). Cheap on phones: every part ghost and shadowless, 44 Beams, about 100
-- particles alive at most (Roblox drops more by the graphics level), one Looped Sound (InverseTapered, gone by 45 studs;
-- SettingsApply puts it in EFFECTS). Textures drawn for it (soft streaks, wavy light bands, a ring, a drop, a puff; no
-- text: the hub session's draw_water.py, 29 Nov)
HH.WATER = {
	sheet = "rbxassetid://116797740422264", surface = "rbxassetid://98853514002239", ring = "rbxassetid://98468594087532",
	drop = "rbxassetid://126748117442440", mist = "rbxassetid://71109244216180",
	-- (Freesound 676173 "Ambiance_Fountain_Small_Loop_Stereo" by Nox_Sound, CC0: a close recording of a small fountain,
	-- made as a loop, 10 s; uploaded 29 Nov as hub_fountain_loop)
	sound = "rbxassetid://100024139167669",
	-- (round 2, 3 Dec) the sheets' broken strands and the foam (lip, landing), drawn for it (draw_water2.py)
	strands = "rbxassetid://108159443817150", foam = "rbxassetid://121811685858598",
	flow = 1.3, -- (the sheets' TextureSpeed: its sign makes the water run down from the rim; see the round-2 note)
	-- (4 Dec, the owner: "make the fountain look a little more fountainy") the VFX Designer library's painted water, white
	-- with the painting as its alpha (tools/roblox/fountain_fx_textures.py): the torrent for the falls, the spouts and the
	-- jet; the drops (4x4 random), the splash and the ripples (4x4 flipbooks, one life each), foam (2x2 random), mist
	-- puffs (4x4 flipbook), glints (2x2 random); the pool's depth ramp
	torrent = "rbxassetid://131869768983115", droplets = "rbxassetid://91285236587154", splash = "rbxassetid://82581846820230",
	ripples = "rbxassetid://127332557433414", foam2 = "rbxassetid://107100587344240", mist2 = "rbxassetid://94658680050526",
	glints = "rbxassetid://74182874563120", depth = "rbxassetid://120546302221528",
}
function HH.fountainWater(K, Ff, fnt)
	local W, MAT = HH.WATER, K.MAT
	local WATER = "2c7d8a" -- (29 Nov, Play photo: at 3a8794 / 0.3 the basin read as a pale floor, not water)
	if fnt then for _, p in fnt:GetDescendants() do if p:IsA("BasePart") and p.Name:match("^ht_fountain1") then p.Color = K.c3("6c9aa0") end end end
	-- (3 Dec) on the hollow fountain (ht_fountainH): the dishes are bowls (the lower's lip at 6.3, its inner wall r 3.38 at
	-- 6.1; the upper's lip at 8.92, its inner wall r 1.8 at 8.75), the water just under each lip; the basin's water is
	-- Terrain's on a live build (the hub's lobby, not a staging copy): a full 4-stud voxel under the floor, then up to 1.4
	-- (0.65 under the rim's top), 7.6 across from the middle so the shore of its voxels stays inside the 1.8-thick ring
	-- (the classic Rotunda's lesson: a full voxel under it or a shallow fill meshes as a crumpled mound). The old kit
	-- fountain keeps its water skins
	-- (3 Dec, the owner on the Terrain water: "it like blobs up instead of being flat?": Terrain's 4-stud voxels round off
	-- any surface not on a grid line, and the only grid lines are the floor (240) and over the rim (244). So the basin's
	-- water is a flat disc too, flush with the bowl's inner wall, the scrolling surface over it; a live build clears the
	-- Terrain water the 3 Dec builds left)
	local HOLLOW = fnt ~= nil and fnt.Name == "ht_fountainH"
	local TERRAIN = false
	local GEO = if HOLLOW then {
		waters = { { "WaterLow", 5.95, 6.1, 6.8 }, { "WaterHigh", 8.6, 8.75, 3.65 } },
		basin = { "Water", 1.3, 1.4, 14.45 }, top = 1.4,
		sheets = { { "High", 14, 2.3, 8.85, 2.85, 6.1, 0.35, 0.9 }, { "Low", 18, 4.05, 6.2, 5.0, 1.4, 0.5, 2.0 } },
		jet = 8.75, surfaces = { { "Basin", 12.8, 1.42, 6, 0.12 }, { "Lower", 4.5, 6.12, 3, 0.1 }, { "Upper", 2.4, 8.77, 2, 0.08 } },
		land = { High = { 2.85, 6.1 }, Low = { 5.0, 1.4 } },
	} else {
		waters = { { "WaterLow", 6.06, 6.19, 6.6 }, { "WaterHigh", 8.68, 8.79, 3.6 } },
		basin = { "Water", 1.5, 1.6, 14.0 }, top = 1.6,
		sheets = { { "High", 14, 2.22, 8.8, 2.75, 6.2, 0.35, 0.9 }, { "Low", 18, 3.95, 6.16, 4.9, 1.6, 0.5, 2.0 } },
		jet = 8.8, surfaces = { { "Basin", 12.4, 1.62, 6, 0.12 }, { "Lower", 4.5, 6.21, 3, 0.1 }, { "Upper", 2.4, 8.81, 2, 0.08 } },
		land = { High = { 2.75, 6.2 }, Low = { 4.9, 1.6 } },
	}
	local waters = table.clone(GEO.waters)
	if not TERRAIN then table.insert(waters, GEO.basin) end
	for _, w in waters do
		K.cyl(Ff, "Scenery", w[1], 0, w[2], w[3], 0, w[4], WATER, MAT.SmoothPlastic, { tr = 0.25, refl = 0.15, ghost = true, noshadow = true }) -- (Glass showed no tint over the pale stone)
	end
	if TERRAIN then
		local c = (K.S.site * Ff).Position
		local T0 = workspace.Terrain
		T0:FillCylinder(CFrame.new(c), 9, 10.5, Enum.Material.Air) -- (the last build's water away: y -4.5..4.5)
		T0:FillCylinder(CFrame.new(c + Vector3.new(0, (GEO.top - 4) / 2, 0)), GEO.top + 4, 7.6, Enum.Material.Water)
		K.S.root:SetAttribute("FountainWater", c)
	end
	if HOLLOW and K.S.live and not TERRAIN then -- (the Terrain water of the 3 Dec builds away)
		workspace.Terrain:FillCylinder(CFrame.new((K.S.site * Ff).Position), 9, 10.5, Enum.Material.Air)
		K.S.root:SetAttribute("FountainWater", nil)
	end
	if HOLLOW then -- (the water for the game's effects: splashes and the wake as someone wades in, the anti-cheat's water)
		local vol = K.box(Ff, "Scenery", "FountainWaterVolume", -5, 5, 0.1, GEO.top, -5, 5, WATER, nil, { ghost = true, tr = 1, noshadow = true })
		vol:SetAttribute("NoTerrain", true)
		game:GetService("CollectionService"):AddTag(vol, "JankWater")
	end
	local fx = K.part("Scenery", "FountainFx", Ff * CFrame.new(0, 0.05, 0), Vector3.new(0.2, 0.1, 0.2), WATER, nil, { ghost = true, tr = 1, noshadow = true })
	local function att(name, pos, xAxis, yAxis)
		local a = Instance.new("Attachment"); a.Name = name
		a.CFrame = if xAxis then CFrame.fromMatrix(pos, xAxis, yAxis) else CFrame.new(pos)
		a.Parent = fx
		return a
	end
	local function seq(t) local k = {}; for _, q in t do table.insert(k, NumberSequenceKeypoint.new(q[1], q[2])) end; return NumberSequence.new(k) end
	local PALE = ColorSequence.new(Color3.fromRGB(214, 236, 246))
	local function beam(name, a0, a1, w0, w1, c0, c1, tex, len, speed, face, tr, segs)
		local b = Instance.new("Beam"); b.Name = name
		b.Attachment0 = a0; b.Attachment1 = a1; b.CurveSize0 = c0; b.CurveSize1 = c1; b.Width0 = w0; b.Width1 = w1
		b.FaceCamera = face; b.Segments = segs; b.Texture = tex; b.TextureMode = Enum.TextureMode.Wrap; b.TextureLength = len; b.TextureSpeed = speed
		b.Color = PALE; b.LightEmission = 0.25; b.LightInfluence = 0.8; b.Transparency = tr
		b.Parent = fx
		return b
	end
	-- the falling sheets (round 2, 3 Dec, main: they read "as a clear glass dome or cylinder more than as water ... whiter
	-- and foamier at the lip where water leaves the dish, streaky and broken in the middle, gaps between sheets, white
	-- splash or foam where they hit"): n non-facing Beams round a rim, their width along the attachments' Y (the rim's
	-- tangent), from the rim (curving out along its X: outward) down to the water below (arriving along its X: straight
	-- down). Each its own width (gaps between them), place, curve and pace (a seeded Random: the same every build), the
	-- strands texture scrolling down (W.flow), white and nearly solid at the lip, thinning to broken strands, a little
	-- denser again where it lands; foam puffing off every other lip; foam, splash and ripples where those land
	local rng = Random.new(29)
	local SHEET_T = seq({ { 0, 0.0 }, { 0.08, 0.04 }, { 0.3, 0.2 }, { 0.62, 0.4 }, { 0.88, 0.5 }, { 1, 0.85 } }) -- (4 Dec: denser at the lip)
	local SHEET_C = ColorSequence.new({ ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 255, 255)), ColorSequenceKeypoint.new(0.2, Color3.fromRGB(232, 245, 252)),
		ColorSequenceKeypoint.new(1, Color3.fromRGB(205, 232, 245)) })
	local WHITE = ColorSequence.new(Color3.fromRGB(255, 255, 255))
	local feet = {}
	for _, r in GEO.sheets do
		local n = r[2]
		feet[r[1]] = {}
		for i = 0, n - 1 do
			local th = (i + 0.5 + rng:NextNumber(-0.12, 0.12)) * 2 * math.pi / n
			local out, tan = Vector3.new(math.cos(th), 0, math.sin(th)), Vector3.new(-math.sin(th), 0, math.cos(th))
			local wf = rng:NextNumber(0.6, 0.88)
			local foot = out * r[5] * rng:NextNumber(0.96, 1.05) + Vector3.new(0, r[6], 0)
			local b = beam(r[1] .. "Sheet", att(r[1] .. "Top" .. i, out * r[3] + Vector3.new(0, r[4], 0), out, tan), att(r[1] .. "Foot" .. i, foot, -Vector3.yAxis, tan),
				2 * r[3] * math.sin(math.pi / n) * wf, 2 * r[5] * math.sin(math.pi / n) * wf, r[7] * rng:NextNumber(0.85, 1.15), r[8] * rng:NextNumber(0.9, 1.1),
				W.torrent, 4.2 * rng:NextNumber(0.85, 1.15), W.flow * rng:NextNumber(0.9, 1.12), false, SHEET_T, 12)
			b.Color = SHEET_C; b.LightEmission = 0.55; b.LightInfluence = 0.3 -- (Play photo: the lip went dark in the shade under the dishes)
			if i % 2 == 1 then -- (4 Dec: drops breaking off the lower half of every other sheet)
				local mid = out * (r[3] + (r[5] - r[3]) * 0.55) + Vector3.new(0, r[4] + (r[6] - r[4]) * 0.55, 0)
				local bd = Instance.new("ParticleEmitter"); bd.Name = "FallDrops"
				bd.Texture = W.droplets; bd.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4; bd.FlipbookMode = Enum.ParticleFlipbookMode.Random
				bd.Rate = 3; bd.Lifetime = NumberRange.new(0.3, 0.45); bd.Speed = NumberRange.new(0.6, 1.4)
				bd.SpreadAngle = Vector2.new(30, 15); bd.Acceleration = Vector3.new(0, -22, 0); bd.EmissionDirection = Enum.NormalId.Top
				bd.Size = seq({ { 0, 0.16 }, { 1, 0.1 } }); bd.Transparency = seq({ { 0, 0.15 }, { 0.8, 0.4 }, { 1, 1 } })
				bd.Rotation = NumberRange.new(-20, 20); bd.Color = WHITE; bd.LightEmission = 0.45; bd.LightInfluence = 0.6
				bd.Parent = att(r[1] .. "Drops" .. i, mid, tan, (out * 0.5 - Vector3.yAxis * 0.2).Unit)
			end
			if i % 2 == 0 then
				local dir = (out * 0.6 - Vector3.yAxis * 0.8).Unit -- (the lip's foam leaves outward and down)
				local lip = Instance.new("ParticleEmitter"); lip.Name = "LipFoam"
				lip.Texture = W.foam2; lip.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid2x2; lip.FlipbookMode = Enum.ParticleFlipbookMode.Random
				lip.Rate = 3; lip.Lifetime = NumberRange.new(0.3, 0.5); lip.Speed = NumberRange.new(0.5, 1.0)
				lip.SpreadAngle = Vector2.new(25, 10); lip.Acceleration = Vector3.new(0, -6, 0); lip.EmissionDirection = Enum.NormalId.Top
				lip.Size = seq({ { 0, 0.32 }, { 1, 0.6 } }); lip.Transparency = seq({ { 0, 0.25 }, { 1, 1 } })
				lip.Rotation = NumberRange.new(0, 360); lip.Color = WHITE; lip.LightEmission = 0.4; lip.LightInfluence = 0.7
				lip.Parent = att(r[1] .. "Lip" .. i, out * (r[3] + 0.05) + Vector3.new(0, r[4] - 0.05, 0), tan, dir)
				table.insert(feet[r[1]], foot)
			end
		end
	end
	-- (4 Dec) the jet: a column rising 2.4 off the finial (the torrent running up it), breaking at its top into a crown: six
	-- arcs out and over into the upper dish, and a spray of painted drops falling into both dishes; a little mist up there
	local JT = 10.05 + 2.4
	local col = beam("JetColumn", att("JetBase", Vector3.new(0, 10.0, 0), Vector3.yAxis, Vector3.xAxis), att("JetHead", Vector3.new(0, JT, 0), Vector3.yAxis, Vector3.xAxis),
		0.42, 0.24, 0, 0, W.torrent, 2.6, 2.4, true, seq({ { 0, 0.05 }, { 0.75, 0.15 }, { 1, 0.7 } }), 6)
	col.Color = WHITE; col.LightEmission = 0.55; col.LightInfluence = 0.4
	for i = 0, 5 do
		local th = i * math.pi / 3 + 0.3
		local out, tan = Vector3.new(math.cos(th), 0, math.sin(th)), Vector3.new(-math.sin(th), 0, math.cos(th))
		local up = (out * 0.55 + Vector3.yAxis * 0.85).Unit
		local arc = beam("JetStream", att("JetTop" .. i, Vector3.new(0, JT - 0.15, 0), up, tan), att("JetFoot" .. i, out * 1.45 + Vector3.new(0, GEO.jet, 0), -Vector3.yAxis, tan),
			0.16, 0.2, 1.3, 1.1, W.torrent, 1.8, W.flow * 1.4, true, seq({ { 0, 0.15 }, { 0.75, 0.3 }, { 1, 0.75 } }), 12)
		arc.Color = WHITE; arc.LightEmission = 0.5; arc.LightInfluence = 0.4
	end
	local crown = Instance.new("ParticleEmitter"); crown.Name = "JetCrown"
	crown.Texture = W.droplets; crown.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4; crown.FlipbookMode = Enum.ParticleFlipbookMode.Random
	crown.Rate = 22; crown.Lifetime = NumberRange.new(0.7, 0.9); crown.Speed = NumberRange.new(3.2, 4.6)
	crown.SpreadAngle = Vector2.new(58, 58); crown.Acceleration = Vector3.new(0, -20, 0); crown.EmissionDirection = Enum.NormalId.Top
	crown.Size = seq({ { 0, 0.2 }, { 1, 0.12 } }); crown.Transparency = seq({ { 0, 0.1 }, { 0.75, 0.3 }, { 1, 1 } })
	crown.Rotation = NumberRange.new(-30, 30); crown.Color = WHITE; crown.LightEmission = 0.5; crown.LightInfluence = 0.5
	crown.Parent = att("JetCrownAt", Vector3.new(0, JT - 0.1, 0))
	local jm = Instance.new("ParticleEmitter"); jm.Name = "JetMist"
	jm.Texture = W.mist2; jm.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4; jm.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
	jm.Rate = 1.5; jm.Lifetime = NumberRange.new(1.2, 1.6); jm.Speed = NumberRange.new(0.4, 0.8); jm.Drag = 1.5
	jm.EmissionDirection = Enum.NormalId.Top; jm.SpreadAngle = Vector2.new(60, 60)
	jm.Size = seq({ { 0, 0.6 }, { 1, 1.4 } }); jm.Transparency = seq({ { 0, 0.82 }, { 1, 1 } })
	jm.Color = PALE; jm.LightEmission = 0.2; jm.LightInfluence = 0.8
	jm.Parent = att("JetMistAt", Vector3.new(0, JT, 0))
	-- light moving on the still water: two flat Beams crossing each surface, drifting slowly (their corners under the stone)
	for _, sf in GEO.surfaces do -- (Terrain water moves by itself: no light beams over the basin then)
		for k, ax in { Vector3.xAxis, Vector3.zAxis } do
			local side = if k == 1 then Vector3.zAxis else Vector3.xAxis
			local y = Vector3.new(0, sf[3] + k * 0.004, 0)
			beam(sf[1] .. "Surface", att(sf[1] .. "SurfA" .. k, y - ax * sf[2] / 2, ax, side), att(sf[1] .. "SurfB" .. k, y + ax * sf[2] / 2, ax, side),
				sf[2], sf[2], 0, 0, W.surface, sf[4] * (if k == 1 then 1 else 1.27), sf[5] * (if k == 1 then 1 else -0.7), false, NumberSequence.new(0.62), 1).LightEmission = 0.1
		end
	end
	-- where the water lands (every other sheet's foot): white splash, a patch of foam on the water, ripples; a little mist
	-- over each landing ring
	local function landing(tag, list, r, y, mistRate)
		for k, p in list do
			local a = att(tag .. "Splash" .. k, p)
			local sp = Instance.new("ParticleEmitter"); sp.Name = "Splash"
			sp.Texture = W.droplets; sp.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4; sp.FlipbookMode = Enum.ParticleFlipbookMode.Random
			sp.Rate = 6; sp.Lifetime = NumberRange.new(0.35, 0.6); sp.Speed = NumberRange.new(2.5, 4.5)
			sp.SpreadAngle = Vector2.new(35, 35); sp.Acceleration = Vector3.new(0, -22, 0); sp.EmissionDirection = Enum.NormalId.Top
			sp.Size = seq({ { 0, 0.18 }, { 1, 0.1 } }); sp.Transparency = seq({ { 0, 0.1 }, { 0.7, 0.35 }, { 1, 1 } })
			sp.Rotation = NumberRange.new(-25, 25); sp.Color = WHITE; sp.LightEmission = 0.35; sp.LightInfluence = 0.7
			sp.Parent = a
			local cr = Instance.new("ParticleEmitter"); cr.Name = "SplashCrown" -- (4 Dec: the painted crown splash, one life)
			cr.Texture = W.splash; cr.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4; cr.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
			cr.Rate = 2.2; cr.Lifetime = NumberRange.new(0.55, 0.75); cr.Speed = NumberRange.new(0, 0)
			cr.Size = NumberSequence.new(0.75); cr.Transparency = seq({ { 0, 0.1 }, { 1, 0.3 } })
			cr.Color = WHITE; cr.LightEmission = 0.4; cr.LightInfluence = 0.6
			cr.Parent = att(tag .. "Crown" .. k, p + Vector3.new(0, 0.55, 0))
			local fm = Instance.new("ParticleEmitter"); fm.Name = "Foam"
			fm.Texture = W.foam2; fm.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid2x2; fm.FlipbookMode = Enum.ParticleFlipbookMode.Random
			fm.Rate = 3; fm.Lifetime = NumberRange.new(0.7, 1.0); fm.Speed = NumberRange.new(0.05, 0.05)
			fm.Orientation = Enum.ParticleOrientation.VelocityPerpendicular; fm.EmissionDirection = Enum.NormalId.Top
			fm.Size = seq({ { 0, 0.7 }, { 1, 1.5 } }); fm.Transparency = seq({ { 0, 0.35 }, { 0.6, 0.6 }, { 1, 1 } })
			fm.Rotation = NumberRange.new(0, 360); fm.RotSpeed = NumberRange.new(-30, 30)
			fm.Color = WHITE; fm.LightEmission = 0.3; fm.LightInfluence = 0.8
			fm.Parent = a
			local rp = Instance.new("ParticleEmitter"); rp.Name = "Ripple"
			rp.Texture = W.ripples; rp.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4; rp.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
			rp.Rate = 1.3; rp.Lifetime = NumberRange.new(1.4, 1.8); rp.Speed = NumberRange.new(0.02, 0.02)
			rp.Orientation = Enum.ParticleOrientation.VelocityPerpendicular; rp.EmissionDirection = Enum.NormalId.Top
			rp.Size = seq({ { 0, 1.1 }, { 1, 1.9 } }); rp.Transparency = seq({ { 0, 0.3 }, { 1, 0.9 } }) -- (its rings spread inside the sheet)
			rp.Color = PALE; rp.LightEmission = 0.15; rp.LightInfluence = 0.8
			rp.Parent = a
		end
		local mp = K.part("Scenery", "FountainMist", Ff * CFrame.new(0, y + 0.25, 0), Vector3.new(2 * r, 0.2, 2 * r), "ffffff", nil, { ghost = true, tr = 1, noshadow = true })
		local m = Instance.new("ParticleEmitter"); m.Name = "Mist"
		m.Texture = W.mist2; m.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4; m.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
		m.Rate = mistRate; m.Lifetime = NumberRange.new(1.6, 2.4); m.Speed = NumberRange.new(0.3, 0.7)
		m.EmissionDirection = Enum.NormalId.Top; m.Acceleration = Vector3.new(0, 0.4, 0); m.Drag = 1
		m.Size = seq({ { 0, 1.0 }, { 1, 2.6 } }); m.Transparency = seq({ { 0, 1 }, { 0.25, 0.84 }, { 1, 1 } })
		m.Rotation = NumberRange.new(0, 360); m.RotSpeed = NumberRange.new(-20, 20)
		m.Color = PALE; m.LightEmission = 0.1; m.LightInfluence = 0.8
		m.Parent = mp
	end
	landing("High", feet.High, GEO.land.High[1], GEO.land.High[2], 2)
	landing("Low", feet.Low, GEO.land.Low[1], GEO.land.Low[2], 4)
	if HOLLOW then
		-- (4 Dec) four spouts on the basin's rim, small bronze pipes, each arcing a stream up and in to the pool just outside
		-- the falls' ring, a crown splash and ripples where it lands
		for i = 0, 3 do
			local th = i * math.pi / 2 + math.pi / 4
			local out, tan = Vector3.new(math.cos(th), 0, math.sin(th)), Vector3.new(-math.sin(th), 0, math.cos(th))
			local mouth = out * 7.05 + Vector3.new(0, 2.32, 0)
			K.part("Scenery", "SpoutPipe", Ff * CFrame.lookAt(out * 7.55 + Vector3.new(0, 2.32, 0), mouth) * CFrame.Angles(0, math.pi / 2, 0),
				Vector3.new(1.1, 0.34, 0.34), "8a6e4a", MAT.SmoothPlastic, { shape = Enum.PartType.Cylinder, ghost = true })
			K.part("Scenery", "SpoutFlange", Ff * CFrame.lookAt(out * 8.05 + Vector3.new(0, 2.32, 0), mouth) * CFrame.Angles(0, math.pi / 2, 0),
				Vector3.new(0.12, 0.62, 0.62), "6e5636", MAT.SmoothPlastic, { shape = Enum.PartType.Cylinder, ghost = true })
			local land = out * 5.55 + Vector3.new(0, GEO.top, 0)
			local sb = beam("SpoutStream", att("SpoutMouth" .. i, mouth, (-out * 0.55 + Vector3.yAxis * 0.85).Unit, tan), att("SpoutLand" .. i, land, -Vector3.yAxis, tan),
				0.16, 0.22, 2.6, 1.0, W.torrent, 1.6, W.flow * 1.3, true, seq({ { 0, 0.1 }, { 0.8, 0.25 }, { 1, 0.7 } }), 14) -- (it rises about 1.2 over its mouth)
			sb.Color = WHITE; sb.LightEmission = 0.5; sb.LightInfluence = 0.4
			local la = att("SpoutSplash" .. i, land)
			local sc = Instance.new("ParticleEmitter"); sc.Name = "SplashCrown"
			sc.Texture = W.splash; sc.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4; sc.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
			sc.Rate = 2; sc.Lifetime = NumberRange.new(0.5, 0.7); sc.Speed = NumberRange.new(0, 0)
			sc.Size = NumberSequence.new(0.6); sc.Transparency = seq({ { 0, 0.15 }, { 1, 0.35 } })
			sc.Color = WHITE; sc.LightEmission = 0.4; sc.LightInfluence = 0.6
			sc.Parent = att("SpoutCrown" .. i, land + Vector3.new(0, 0.45, 0))
			local sr = Instance.new("ParticleEmitter"); sr.Name = "Ripple"
			sr.Texture = W.ripples; sr.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4; sr.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
			sr.Rate = 1; sr.Lifetime = NumberRange.new(1.4, 1.8); sr.Speed = NumberRange.new(0.02, 0.02)
			sr.Orientation = Enum.ParticleOrientation.VelocityPerpendicular; sr.EmissionDirection = Enum.NormalId.Top
			sr.Size = seq({ { 0, 1.0 }, { 1, 1.6 } }); sr.Transparency = seq({ { 0, 0.3 }, { 1, 0.9 } })
			sr.Color = PALE; sr.LightEmission = 0.15; sr.LightInfluence = 0.8
			sr.Parent = la
		end
		-- the pool: its depth (darker at the rim and the column's foot, lighter where the falls land) a Decal on the disc's
		-- top; glints winking on the water (two flat boxes of emission, square and turned, inside the bowl); coins on its floor
		for _, d in K.S.root:GetDescendants() do
			if d:IsA("BasePart") and d.Name == "Water" and (d.Position - (K.S.site * Ff).Position).Magnitude < 3 then
				for _, face in { Enum.NormalId.Right, Enum.NormalId.Left } do
					local dc = Instance.new("Decal"); dc.Name = "Depth"; dc.Texture = W.depth; dc.Face = face; dc.Parent = d
				end
			end
		end
		for k, yaw in { 0, 45 } do
			local gp = K.part("Scenery", "PoolGlints", Ff * CFrame.new(0, GEO.top + 0.06, 0) * CFrame.Angles(0, math.rad(yaw), 0), Vector3.new(9.6, 0.05, 9.6), "ffffff", nil, { ghost = true, tr = 1, noshadow = true })
			local gl = Instance.new("ParticleEmitter"); gl.Name = "Glints"
			gl.Texture = W.glints; gl.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid2x2; gl.FlipbookMode = Enum.ParticleFlipbookMode.Random
			gl.Shape = Enum.ParticleEmitterShape.Box; gl.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
			gl.Rate = 3; gl.Lifetime = NumberRange.new(0.35, 0.7); gl.Speed = NumberRange.new(0, 0)
			gl.Size = seq({ { 0, 0 }, { 0.4, 0.16 }, { 1, 0 } }); gl.Rotation = NumberRange.new(0, 90)
			gl.Color = WHITE; gl.LightEmission = 1; gl.LightInfluence = 0.2
			gl.Parent = gp
		end
		local crng = Random.new(1418)
		for c = 1, 9 do
			local a, rr = crng:NextNumber(0, 2 * math.pi), crng:NextNumber(2.8, 6.6)
			K.part("Scenery", "Coin", Ff * CFrame.new(math.cos(a) * rr, 0.13, math.sin(a) * rr) * CFrame.Angles(crng:NextNumber(-0.15, 0.15), crng:NextNumber(0, 6.28), math.pi / 2),
				Vector3.new(0.07, 0.42, 0.42), if c % 3 == 0 then "a8a8a0" else "c9a45a", MAT.SmoothPlastic, { shape = Enum.PartType.Cylinder, ghost = true, noshadow = true })
		end
	end
	-- its sound: the recording, quiet, from the fountain
	local snd = Instance.new("Sound"); snd.Name = "FountainLoop"
	snd.SoundId = W.sound; snd.Looped = true; snd.Volume = 0.4
	snd.RollOffMode = Enum.RollOffMode.InverseTapered; snd.RollOffMinDistance = 8; snd.RollOffMaxDistance = 45
	snd.Playing = true
	snd.Parent = fx
	return fx
end

-- (29 Nov, the owner: "can you fix the skirting/moulding so it goes all the way around") the dado on each face given:
-- where the face's own wall stands right behind it from the floor up (a part named Wall or Portal) and nothing stands
-- in the dado's depth (a pilaster, the portal's sleeve, a lift's frame, a door's surround, a plinth too near), filled
-- end to end with the kit's dado stretched to fit (n = round(len / 8) pieces each len / n long: the kit's is 8 long,
-- its three MeshParts all along its X). A face: { name, n (into the room), c (the plane's place along n), a, b (the
-- span along up x n), keep (spans that count as wall with none behind: a return round an outside corner) }. Returns
-- the length filled and every span something blocked (to look at)
-- (3 Dec: Portal is not skipped: a sleeve stands in front of the N wall and must stop its run; it was running on inside
-- the sleeves, its ends flush with their inner faces: the 2 flicker spots)
local SKIRT_SKIP = { Wall = true, Floor = true, FloorBorder = true, FloorJoint = true, Runner = true, RunnerBranch = true,
	RunnerEdge = true, StairRunner = true, Rug = true, Threshold = true, ThresholdEdge = true, Roof = true,
	LoungeSkin = true, LoungeDado = true, LoungeLedge = true, LoungeCornice = true, DadoFill = true }
-- (3 Dec) layer: lay one of HH.CLASSIC_LAYERS instead of the kit's dado: { name, depth, reach, y0, y1, hex }: one box per
-- span, the wall needed behind it over y0..y1, stopped by whatever reaches into it (reach) over y0..y1
function HH.skirt(K, root, faces, layer)
	local site = K.S.site
	local Y0, Y1, REACH = if layer then layer[4] else 0, if layer then layer[5] else 4.6, if layer then layer[3] else 0.40
	local cands, walls = {}, {}
	for _, p in root:GetDescendants() do
		if p:IsA("BasePart") then
			if p.Name == "Wall" or p.Name == "Portal" then table.insert(walls, p) end
			local m = p:FindFirstAncestorWhichIsA("Model")
			if p.Transparency < 0.95 and not SKIRT_SKIP[p.Name] and not (m and (m.Name == "ht_dado" or m.Name == "ht_fountain")) then table.insert(cands, p) end -- (the fountain: round, its box reaches the portal)
		end
	end
	local filled, pieces, blocked = 0, 0, {}
	for _, fc in faces do
		local name, n, c, a0, b0, keep = fc[1], fc[2], fc[3], fc[4], fc[5], fc[6]
		local F = CFrame.fromMatrix(Vector3.zero, Vector3.yAxis:Cross(n), Vector3.yAxis)
		local W = site * F
		local function bounds(p)
			local cf, h = W:ToObjectSpace(p.CFrame), p.Size / 2
			local mn, mx = Vector3.new(math.huge, math.huge, math.huge), Vector3.new(-math.huge, -math.huge, -math.huge)
			for _, sx in { -1, 1 } do for _, sy in { -1, 1 } do for _, sz in { -1, 1 } do
				local v = cf * Vector3.new(sx * h.X, sy * h.Y, sz * h.Z); mn = mn:Min(v); mx = mx:Max(v)
			end end end
			return mn, mx
		end
		local have = {}
		for _, w in walls do
			local mn, mx = bounds(w)
			if math.abs(mx.Z - c) < 0.06 and mn.Z < c - 0.05 and mn.Y <= Y0 + 0.05 and mx.Y >= Y1 - 0.05 then table.insert(have, { mn.X, mx.X }) end
		end
		for _, k in keep or {} do table.insert(have, { k[1], k[2] }) end
		table.sort(have, function(p, q) return p[1] < q[1] end)
		local spans = {}
		for _, h in have do
			local a, b = math.max(h[1], a0), math.min(h[2], b0)
			if b > a then
				if #spans > 0 and a <= spans[#spans][2] + 0.01 then spans[#spans][2] = math.max(spans[#spans][2], b) else table.insert(spans, { a, b }) end
			end
		end
		for _, p in cands do
			local mn, mx = bounds(p)
			if mx.Z > c + 0.02 and mn.Z < c + REACH and mx.Y > Y0 + 0.05 and mn.Y < Y1 - 0.05 then -- (into the dado 0.15 or more: a sofa's back that grazes its face does not stop it)
				local x0, x1 = mn.X - 0.02, mx.X + 0.02
				local nx = {}
				for _, sp in spans do
					if x1 <= sp[1] or x0 >= sp[2] then table.insert(nx, sp)
					else
						if x0 > sp[1] then table.insert(nx, { sp[1], x0 }) end
						if x1 < sp[2] then table.insert(nx, { x1, sp[2] }) end
						table.insert(blocked, ("%s %.1f..%.1f by %s"):format(name, math.max(x0, sp[1]), math.min(x1, sp[2]), (p:FindFirstAncestorWhichIsA("Model") or p).Name))
					end
				end
				spans = nx
			end
		end
		for _, sp in spans do
			local len = sp[2] - sp[1]
			if len >= 0.3 and layer then
				K.box(F, "Scenery", layer[1], sp[1], sp[2], Y0, Y1, c, c + layer[2], layer[6], nil, { noshadow = true })
				pieces += 1; filled += len
			elseif len >= 0.3 then
				-- (3 Dec, the owner's rule: never squash or stretch a piece on one axis. whole 8-long pieces down the middle of
				-- the run, the rest a plain dado of boxes at each end: the kit's dark skirting and its wood boarding)
				local k = math.floor(len / 8)
				local rest = len - 8 * k
				local a0 = sp[1] + rest / 2
				for i = 0, k - 1 do
					if K.put(F, "ht_dado", CFrame.new(a0 + 8 * (i + 0.5), 0, c)) then pieces += 1 end
				end
				if rest > 0.02 then
					for _, e in { { sp[1], a0 }, { a0 + 8 * k, sp[2] } } do
						K.box(F, "Scenery", "DadoFill", e[1], e[2], 0, 0.6, c - 0.05, c + 0.35, "3a3530", nil, { noshadow = true })
						K.box(F, "Scenery", "DadoFill", e[1], e[2], 0.6, 4.6, c - 0.05, c + 0.5, "6e5340", K.MAT.Wood, { noshadow = true })
					end
				end
				filled += len
			end
		end
	end
	return ("skirt: %.1f studs in %d pieces; %d spans left out: %s"):format(filled, pieces, #blocked, table.concat(blocked, "; "))
end

-- the fountain's water: Terrain water in the basin (on = false takes it away again). Terrain is not in the hub's folder:
-- a rebuild lays it again, taking the hub away must call HH.water(site, false)
function HH.water(site, on)
	local cf = (site or HH.SITE) * CFrame.new(0, -1.1, -20)
	workspace.Terrain:FillCylinder(cf, 4.2, 6.5, if on then Enum.Material.Water else Enum.Material.Air) -- (y -3.2..1.0: a thin layer meshed as a mound)
end

-- the check: walks (boxes that must stay clear) and leaks (points no ray may get out of), in the site's frame
function HH.walks(K)
	local F0 = CFrame.new()
	return {
		{ "to the ballroom's doors", F0, -6, 6, -38, -28.5 }, { "in front of the shop's counter", F0, 28.5, 30.5, -19, -13 }, { "round the fountain W", F0, -14, -10, -26, -13 }, { "round the fountain E", F0, 10, 14, -26, -13 },
		{ "the ballroom's walk", F0, -10, 10, -66, -36 }, { "the ballroom's walk on", F0, -10, 10, -135, -87 },
		{ "round the crossing W", F0, -11.5, -7.5, -86, -67 }, { "round the crossing E", F0, 7.5, 11.5, -86, -67 },
		{ "into the W alcove", F0, -36, -27, -83, -80.6 }, { "into the E alcove", F0, 27, 33.5, -83, -80.6 }, { "into the gym", F0, -34, -24, -3, 3 }, { "into the bar", F0, 24, 34, 11, 17 },
		{ "into the armory", F0, -26, -18, 26.5, 35 }, { "into the service corridor", F0, 22.5, 25.5, 26, 34.5 },
		{ "to the lifts", F0, 9, 15, 20, 26 }, { "the W gallery", F0, -24.2, -21.8, -30, 22, 14 }, { "the E gallery", F0, 21.8, 24.2, -30, 22, 14 },
	}
end
function HH.leaks()
	local F0 = CFrame.new()
	return { { F0, 0, 8, 0 }, { F0, 0, 20, -10 }, { F0, 0, 8, -70 }, { F0, 0, 14, -110 }, { F0, -33, 8, -76.5 }, { F0, 33, 8, -76.5 }, { F0, 0, 14, -140 }, { F0, -60, 8, 0 }, { F0, 48, 6, 14 }, { F0, -22, 6, 56 }, { F0, 15, 6, 44 }, { F0, 0, 18, 44 }, { F0, 96, 6, 0 }, { F0, 35, 6, -16 } }
end
local MZv = 14
HH.SHOTS = {
	{ "spawn", Vector3.new(0, 5.4, 1.5), Vector3.new(0, 9, -30) },
	{ "lobby from the gallery", Vector3.new(-24, MZv + 5.4, 26), Vector3.new(8, 8, -20) },
	{ "ballroom", Vector3.new(0, 6.5, -37), Vector3.new(0, 5, -100) },
	{ "the crossing", Vector3.new(-8, 7, -62), Vector3.new(30, 6, -78) },
	{ "pads close", Vector3.new(4, 6, -55), Vector3.new(-22, 4, -64) },
	{ "the stair and the suite", Vector3.new(0, 6, -10), Vector3.new(0, 14, 30) },
	{ "south from the fountain", Vector3.new(4, 6, -12), Vector3.new(-10, 9, 30) },
	{ "the shop", Vector3.new(8, 6, -12), Vector3.new(36, 4, -16) },
	{ "bar", Vector3.new(32, 6, 14), Vector3.new(62, 4, 10) },
	{ "ceiling", Vector3.new(-6, 5, 6), Vector3.new(0, 26, -20) },
}
return HH
