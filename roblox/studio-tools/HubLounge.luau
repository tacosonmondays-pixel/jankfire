--!nonstrict
-- THE LOUNGE, THREE WAYS (3 Dec 2026; the owner: "actually can you redo lounge entirely make a few different types, 3
-- lounges!"). The lounge is the wing east of the hotel lobby (HubHotel: THE GRAND ROTUNDA's lobby and THE HOTEL), the
-- room x 30..66, z -2..30 under a roof at 14 (F0: x east, z south, y up, the lobby's middle on its floor). HubHotel keeps
-- its shell: the walls and roof, the lobby's door (W wall, z 10..18), the golf room's door (E wall, z 20..28) with its
-- jambs and SLAP GOLF sign, the golf room. LG.build(K, F0, v, c) makes everything inside: the floor, the ceilings, the
-- wall linings, the joinery and furniture, the lights, and the games' places (hub-minigames builds on them: a board table,
-- an arm table, two arcade cabinets; the lore's code panel).
--   "A" THE BAR       a hotel bar: dark panelled wainscot, a coffered wood ceiling, leather booths in bays along the N
--                     wall under a low soffit, the long bar on the E wall with its lit back-bar, a stone fireplace on the
--                     S wall with a chesterfield and wing chairs round it
--   "B" THE GAMES ROOM a rec room: oak slats and dark acoustic panels with one amber line round the walls, black baffles
--                     overhead, the pool table under its long lamp, the game tables where the bar was, a media wall
--                     with a sectional, the jukebox, the arcade on the S wall
--   "C" THE PIT       modern: travertine floors and a sunken conversation pit with built-in seating round a stone
--                     drum, a ring light in a lit recess over it, a linear fireplace in a stone wall facing it, oak
--                     slats, a stone bar with a glowing onyx wall
-- Furniture comes from the kits where a piece exists (the vehicles session's lg_* one-piece props when they land, else
-- the joinery here); nothing is stretched (the owner: never squash or stretch a piece on one axis).
local LG = {}
LG.NAMES = { A = "THE BAR", B = "THE GAMES ROOM", C = "THE PIT" }
local X0, X1, Z0, Z1, H = 30, 66, -2, 30, 14
local DOOR_W = { 8.2, 19.8 } -- (the lobby door's frame on the W wall: no lining there)
local DOOR_E = { 19.2, 28.8 } -- (the golf door's jambs on the E wall)

function LG.build(K, F0, v, c)
	c = c or {}
	local MAT = K.MAT
	local lib = game:GetService("ServerStorage"):FindFirstChild("JankfireMeshes")
	local PL, MB, CP = c.PLASTER or MAT.SmoothPlastic, c.MARBLE or MAT.Slate, c.CARPET or MAT.Fabric
	local LIME = (function() local ok, m = pcall(function() return (Enum.Material :: any).Limestone end); return if ok and m then m else MAT.Slate end)()
	local made, seats, props, stand = 0, 0, {}, {}
	local function bx(folder, name, x0, x1, y0, y1, z0, z1, hex, mat, o) made += 1; return K.box(F0, folder, name, x0, x1, y0, y1, z0, z1, hex, mat, o) end
	local function cy(folder, name, x, y0, y1, z, dia, hex, mat, o) made += 1; return K.cyl(F0, folder, name, x, y0, y1, z, dia, hex, mat, o) end
	local function at(x, y, z, yaw) return CFrame.new(x, y, z) * CFrame.Angles(0, math.rad(yaw or 0), 0) end
	local function has(t) return lib ~= nil and lib:FindFirstChild(t) ~= nil end
	-- a kit piece (front +Z: yaw 0 south, 90 east, 180 north, -90 west); the first of names the kit has
	local function put(names, x, y, z, yaw, o)
		if type(names) == "string" then names = { names } end
		for _, t in names do
			if has(t) then
				local m = K.put(F0, t, at(x, y, z, yaw), o)
				if m then
					props[t] = (props[t] or 0) + 1
					if o and o.scale then m:ScaleTo(o.scale) end -- (one scale, about its pivot)
				end
				return m, t
			end
		end
		return nil
	end
	local function paint(m, map, flat)
		if not m then return end
		for _, p in m:GetDescendants() do
			if p:IsA("BasePart") then
				local hx = p.Name:match("_(%x%x%x%x%x%x)$")
				if hx and map and map[hx:lower()] then p.Color = Color3.fromHex(map[hx:lower()]) end
				if flat and (p.Material == Enum.Material.Fabric or p.Material == Enum.Material.Metal) then p.Material = Enum.Material.SmoothPlastic end
			end
		end
	end
	local function seat(x, y, z, yaw) seats += 1; return K.seat(F0, x, y, z, yaw) end -- (yaw: the way the sitter faces: 0 north, -90 east, 90 west, 180 south)
	local function seatsOn(m, n) if m then seats += K.seatsOn(m, nil, n) or 0 end end
	local function glow(x, y, z, range, bright, hex, o)
		return K.light(bx("Scenery", "LoungeLamp", x - 0.3, x + 0.3, y - 0.1, y + 0.1, z - 0.3, z + 0.3, hex, nil, { ghost = true, tr = 1, noshadow = true }), range, bright, hex, o)
	end
	-- a lining on a wall's face: "N" (z Z0), "S" (z Z1), "E" (x X1), "W" (x X0); a..b along it, y0..y1, d0..d1 out from it
	local function lining(face, name, a, b, y0, y1, d0, d1, hex, mat, o)
		if face == "N" then return bx("Scenery", name, a, b, y0, y1, Z0 + d0, Z0 + d1, hex, mat, o)
		elseif face == "S" then return bx("Scenery", name, a, b, y0, y1, Z1 - d1, Z1 - d0, hex, mat, o)
		elseif face == "E" then return bx("Scenery", name, X1 - d1, X1 - d0, y0, y1, a, b, hex, mat, o)
		else return bx("Scenery", name, X0 + d0, X0 + d1, y0, y1, a, b, hex, mat, o) end
	end
	-- the spans a lining may run on each face: the doors' frames clear; E and W stop at the N and S linings' faces (dn)
	local function runs(face, dn)
		dn = dn or 0
		if face == "N" or face == "S" then return { { X0, X1 } } end
		local d = if face == "E" then DOOR_E else DOOR_W
		return { { Z0 + dn, d[1] }, { d[2], Z1 - dn } }
	end
	-- a panelled wainscot: skirting, a field with stiles every ~3, a rail and a cap (each layer a different depth: no
	-- two front faces in one plane)
	local function wainscot(face, a, b, top, hx)
		lining(face, "WainSkirt", a, b, 0, 0.55, 0, 0.36, hx.dark)
		lining(face, "WainField", a, b, 0.55, top - 0.6, 0, 0.24, hx.field, hx.mat)
		local nst = math.max(1, math.floor((b - a) / 3 + 0.5))
		for i = 0, nst do
			local s = a + (b - a) * i / nst
			local s0, s1 = math.max(a, s - 0.2), math.min(b, s + 0.2)
			lining(face, "WainStile", s0, s1, 0.55, top - 0.6, 0, 0.3, hx.stile, hx.mat)
		end
		lining(face, "WainRail", a, b, top - 0.6, top - 0.25, 0, 0.32, hx.stile, hx.mat)
		lining(face, "WainCap", a, b, top - 0.25, top, 0, 0.42, hx.cap, hx.mat)
	end
	-- vertical slats along a face (a..b, y0..y1), pitch p, each w wide, from d0 out to d1, a dark backing behind
	local function slats(face, a, b, y0, y1, p, w, d0, d1, hex, back, mat)
		lining(face, "SlatBack", a, b, y0, y1, 0, d0, back)
		local nsl = math.floor((b - a - w) / p)
		local off = (b - a - w - nsl * p) / 2
		for i = 0, nsl do
			local s = a + off + i * p
			lining(face, "Slat", s, s + w, y0, y1, d0, d1, hex, mat)
		end
	end
	-- a soffit (a lowered ceiling) over x0..x1, z0..z1 from y down to 14, with a trim band along given edges
	local function soffit(x0, x1, z0, z1, y, hex, mat)
		return bx("Scenery", "Soffit", x0, x1, y, H, z0, z1, hex, mat or PL, { ghost = true })
	end
	-- the games' places
	local function tableAt(x, z, game, yaw) return K.tableSpot(K.at(F0, x, z, yaw or 0), game) end
	local function arcadeAt(x, z, yaw) return K.arcadeSpot(K.at(F0, x, z, yaw or 0)) end -- (yaw: its screen's look: 0 north, 90 west, -90 east)
	local function codeAt(x, z, yaw) return K.codePanelSpot(K.at(F0, x, z, yaw or 0)) end
	-- a bar stool: the kit's lg_barstool, else turned joinery (a foot, a column, a foot ring, a cushion), seat at 2.8
	local function stool(x, z, yaw, hx)
		local m = put("lg_barstool", x, 0, z, yaw + 180) -- (a kit piece's yaw is where its front looks; a seat's, the sitter's)
		if not m then
			stand.barstool = true
			cy("Scenery", "StoolBase", x, 0, 0.16, z, 1.5, hx.metal)
			cy("Scenery", "StoolColumn", x, 0.16, 2.45, z, 0.36, hx.metal)
			cy("Scenery", "StoolRing", x, 1.05, 1.17, z, 1.3, hx.brass)
			cy("Scenery", "StoolPan", x, 2.3, 2.45, z, 1.5, hx.metal)
			cy("Shell", "StoolCushion", x, 2.45, 2.8, z, 1.6, hx.seat)
		end
		seat(x, 2.8, z, yaw)
		return m
	end
	-- a fire: logs, flames, a glow and its light, in a firebox whose floor is y0, its back at zb (toward -z or +z: dir)
	local function fire(x0, x1, y0, zb, dir)
		local zc = zb + dir * 0.6
		for i, y in { 0.3, 0.75 } do
			K.part("Scenery", "Log", F0 * CFrame.new((x0 + x1) / 2 + (i - 1.5) * 0.5, y0 + y, zc), Vector3.new(math.min(4.2, x1 - x0 - 0.6), 0.55, 0.55), "4a3426", MAT.Wood, { shape = Enum.PartType.Cylinder })
			made += 1
		end
		local mid = (x0 + x1) / 2
		local fl = bx("Scenery", "Fire", mid - 2, mid + 2, y0 + 0.1, y0 + 1.0, zc + dir * 0.2 - 0.05, zc + dir * 0.2 + 0.05, "ff7a2a", MAT.Neon, { ghost = true, noshadow = true, tr = 0.35 })
		for i, f in { { -1.1, 0.5, 1.6 }, { 0, 0.8, 2.3 }, { 1.1, 0.5, 1.7 } } do
			local hgt = f[3] - f[2]
			K.part("Scenery", "Flame", F0 * CFrame.new(mid + f[1], y0 + f[2] + hgt / 2 + 0.2, zc - dir * 0.05), Vector3.new(0.5, hgt, 0.9), if i == 2 then "ffd27a" else "ff9a3a", MAT.Neon,
				{ cls = "WedgePart", ghost = true, noshadow = true, tr = 0.2 })
			made += 1
		end
		K.light(fl, 16, 1.2, "ff9a50")
	end

	-- ================================================================================================== A: THE BAR
	if v == "A" then
		local WOOD, WOOD2, BRASS, LEATH, STONE, PLAST, CEIL, FLOOR = "6e5340", "4f3a2c", "a89466", "4d6a58", "cdc2b1", "b9ad99", "e3d9c7", "5e4838"
		local HX = { dark = "3a2d24", field = WOOD, stile = WOOD2, cap = WOOD2, mat = MAT.Wood, metal = "2f2a26", brass = BRASS, seat = LEATH }
		bx("Shell", "Floor", X0, X1 + 2, -1, 0, Z0 - 2, Z1 + 2, FLOOR, MAT.WoodPlanks)
		-- the walls: a panelled wainscot to 4.6 on N, S and W (the E wall is the back-bar's), a picture rail, a cornice
		for _, f in { "N", "S", "W" } do
			for _, r in runs(f, 0.42) do if r[2] - r[1] > 0.5 then wainscot(f, r[1], r[2], 4.6, HX) end end
			for _, r in runs(f, 0.6) do
				if r[2] - r[1] > 0.5 then
					lining(f, "PictureRail", r[1], r[2], 9.0, 9.25, 0, 0.18, WOOD2, MAT.Wood)
					lining(f, "Cornice", r[1], r[2], 13.1, H, 0, 0.6, CEIL, PL)
				end
			end
		end
		-- the ceiling: a low soffit over the booths (N) and over the bar (E) at 11, the rest coffered in dark wood beams
		soffit(X0, 57, Z0, 6, 11, CEIL)
		soffit(57, X1, Z0, DOOR_E[1], 11, CEIL)
		bx("Scenery", "SoffitTrim", X0, 57.3, 10.6, 11.05, 5.7, 6.3, WOOD2, MAT.Wood, { ghost = true }) -- (its edge in wood, down a little below it)
		bx("Scenery", "SoffitTrim", 56.7, 57.3, 10.6, 11.05, 6.3, DOOR_E[1], WOOD2, MAT.Wood, { ghost = true })
		bx("Scenery", "Beam", 44.0, 45.2, 12.6, H, 6.3, Z1, WOOD2, MAT.Wood, { ghost = true }) -- (N-S)
		bx("Scenery", "Beam", X0, 56.7, 12.6, H, 17.4, 18.6, WOOD2, MAT.Wood, { ghost = true }) -- (E-W)
		for _, p in { { 37.3, 12 }, { 50.8, 12 } } do -- (the two chandeliers over the game tables, in their coffers)
			put("ht_chandelier", p[1], H, p[2])
			glow(p[1], 11.4, p[2], 22, 0.85, "ffe2b8")
		end
		-- the booths: two pairs along the N wall, each a facing pair of high-backed leather benches round a table, a
		-- partition with a frosted screen between the pairs, a pendant over each table
		local function bench(cx, side) -- side -1: the W bench of a pair (faces east), 1: the E one (faces west)
			local xb, xi = cx + side * 4.1, cx + side * 1.3
			local lo, hi = math.min(xb, xi), math.max(xb, xi)
			local m = put("lg_booth", (xb + xi) / 2, 0, 1.8, if side < 0 then 90 else -90)
			if not m then
				stand.booth = true
				local bk0 = if side < 0 then lo else hi - 0.9 -- (the back: 0.9 thick on its outer side)
				bx("Shell", "BoothBase", lo, hi, 0, 1.3, -1.7, 5.3, WOOD2, MAT.Wood)
				bx("Shell", "BoothSeat", if side < 0 then lo + 0.9 else lo + 0.05, if side < 0 then hi - 0.05 else hi - 0.9, 1.3, 1.75, -1.65, 5.25, LEATH)
				bx("Shell", "BoothBack", bk0, bk0 + 0.9, 1.3, 4.6, -1.7, 5.3, WOOD2, MAT.Wood)
				local fx = if side < 0 then bk0 + 0.9 else bk0 -- (the back's face toward the seat)
				bx("Scenery", "BoothBackPad", if side < 0 then fx else fx - 0.28, if side < 0 then fx + 0.28 else fx, 1.85, 4.3, -1.6, 5.2, LEATH)
				for i = 0, 3 do -- (channels in the pad: three grooves)
					local z = -1.6 + (i + 0.5) * 6.8 / 4
					bx("Scenery", "BoothChannel", if side < 0 then fx + 0.28 else fx - 0.3, if side < 0 then fx + 0.3 else fx - 0.28, 1.95, 4.2, z - 0.05, z + 0.05, "3c5446")
				end
				bx("Scenery", "BoothCap", bk0 - 0.05, bk0 + 0.95, 4.6, 4.85, -1.75, 5.35, WOOD, MAT.Wood)
			end
			for _, z in { 0.2, 3.4 } do seat((xb + xi) / 2 - side * 0.4, 1.75, z, if side < 0 then -90 else 90) end -- (mid-cushion)
		end
		for _, cx in { 36.4, 46.4 } do
			bench(cx, -1); bench(cx, 1)
			if not put("lg_boothtable", cx, 0, 1.4, 90) then
				stand.boothtable = true
				bx("Shell", "BoothTableTop", cx - 1.15, cx + 1.15, 2.75, 2.95, -1.4, 4.2, WOOD, MAT.Wood)
				for _, z in { -0.2, 2.9 } do
					cy("Scenery", "BoothTableLeg", cx, 0.12, 2.75, z, 0.5, WOOD2, MAT.Wood)
					cy("Scenery", "BoothTableFoot", cx, 0, 0.12, z, 1.6, "2f2a26")
				end
			end
			local dl = put("hb_droplight", cx, 0, 1.4, 0, { scale = 0.6 })
			if dl then
				local cf, sz = dl:GetBoundingBox()
				dl:PivotTo(dl:GetPivot() + Vector3.new(0, (F0 * CFrame.new(0, 11, 0)).Y - (cf.Position.Y + sz.Y / 2), 0))
				paint(dl, { fff1d6 = "ffe2b8" }, true)
			end
			glow(cx, 7.4, 1.4, 12, 0.6, "ffd29a")
			put("ht_sconce", cx, 6.8, Z0, 0) -- (on the plaster above the table)
		end
		-- the partition between the pairs: a panelled plinth to 4.8 and a frosted screen in a wood frame up to 8.4
		bx("Shell", "Partition", 40.6, 42.2, 0, 4.8, -1.7, 5.3, WOOD2, MAT.Wood)
		bx("Scenery", "PartitionCap", 40.5, 42.3, 4.8, 5.05, -1.75, 5.4, WOOD, MAT.Wood)
		bx("Scenery", "ScreenGlass", 41.3, 41.5, 5.05, 8.2, -1.6, 4.9, "d9d4c8", MAT.Glass, { tr = 0.35 })
		for _, z in { -1.7, 1.6, 4.9 } do bx("Scenery", "ScreenPost", 41.15, 41.65, 5.05, 8.45, z, z + 0.4, WOOD2, MAT.Wood) end
		bx("Scenery", "ScreenHead", 41.1, 41.7, 8.2, 8.5, -1.7, 5.3, WOOD2, MAT.Wood)
		-- the bar: x 58.6..60.6, z 0..16, its stools on the W; panelled front, a stone top, a brass foot rail
		bx("Shell", "LoungeBarBody", 58.6, 60.6, 0, 3.6, 0, 16, WOOD2, MAT.Wood)
		for z = 0, 14, 2 do bx("Scenery", "LoungeBarPanel", 58.45, 58.6, 0.7, 3.2, z + 0.2, z + 1.8, WOOD, MAT.Wood) end
		bx("Scenery", "LoungeBarKick", 58.5, 58.6, 0, 0.5, 0, 16, "2f2a26")
		bx("Shell", "LoungeBarTop", 58.0, 60.9, 3.6, 3.85, -0.3, 16.3, STONE, MB)
		K.part("Scenery", "BarFootRail", F0 * CFrame.new(58.15, 0.75, 8) * CFrame.Angles(0, math.pi / 2, 0), Vector3.new(16, 0.26, 0.26), BRASS, nil, { shape = Enum.PartType.Cylinder })
		for z = 1, 15, 4.66 do bx("Scenery", "BarRailBracket", 58.15, 58.45, 0.6, 0.9, z - 0.08, z + 0.08, BRASS) end
		for _, z in { 1.6, 4.2, 6.8, 9.4, 12.0, 14.6 } do stool(57.0, z, -90, HX) end
		-- the back-bar on the E wall: a cabinet, a stone worktop, a mirror, two lit shelves of brass urns in three bays,
		-- a crown
		bx("Shell", "BackBarBase", 64.4, X1, 0, 3.4, -1.4, 18.6, WOOD2, MAT.Wood)
		for z = -1.2, 16.4, 2.2 do bx("Scenery", "BackBarDoor", 64.28, 64.4, 0.5, 3.0, z + 0.15, z + 2.05, WOOD, MAT.Wood) end
		bx("Shell", "BackBarTop", 64.2, X1, 3.4, 3.6, -1.4, 18.6, STONE, MB)
		local mir = bx("Scenery", "BackBarMirror", 65.75, 65.9, 3.6, 10.2, -1.0, 18.2, "8a9294", MAT.Glass)
		mir.Reflectance = 0.3
		for _, z in { -1.4, 5.0, 11.8, 18.2 } do bx("Scenery", "BackBarUpright", 64.7, X1 - 0.02, 3.6, 10.2, z, z + 0.4, WOOD2, MAT.Wood) end
		for _, y in { 5.6, 7.8 } do
			bx("Scenery", "BackBarShelf", 64.9, 65.75, y - 0.2, y, -1.0, 18.2, WOOD, MAT.Wood)
			local strip = bx("Scenery", "BackBarStrip", 65.0, 65.6, y - 0.26, y - 0.2, -0.9, 18.1, "ffe2b8", MAT.Neon, { ghost = true, noshadow = true, tr = 0.3 })
			K.light(strip, 7, 0.45, "ffd29a", { kind = "SurfaceLight", face = Enum.NormalId.Bottom, angle = 120 })
			for _, bay in { { -1.0, 5.0 }, { 5.4, 11.8 }, { 12.2, 18.2 } } do
				for k = 1, 3 do cy("Scenery", "Urn", 65.3, y, y + 1.2 + (k % 2) * 0.3, bay[1] + (bay[2] - bay[1]) * k / 4, 0.9, BRASS) end
			end
		end
		bx("Scenery", "BackBarCrown", 64.1, X1, 10.2, 11.0, -1.6, 18.8, WOOD2, MAT.Wood)
		for _, z in { 3.0, 8.0, 13.0 } do -- (pendants over the bar)
			local dl = put("hb_droplight", 59.6, 0, z, 0, { scale = 0.55 })
			if dl then
				local cf, sz = dl:GetBoundingBox()
				dl:PivotTo(dl:GetPivot() + Vector3.new(0, (F0 * CFrame.new(0, 11, 0)).Y - (cf.Position.Y + sz.Y / 2), 0))
				paint(dl, { fff1d6 = "ffe2b8" }, true)
			end
			glow(59.6, 7.6, z, 10, 0.55, "ffd29a")
		end
		-- the fireplace on the S wall (x 34..46): a plaster breast up to the cornice with a real firebox in it, a stone
		-- surround, a hearth, a wood mantel, a painting over it
		bx("Shell", "Breast", 34, 37.4, 0, 13.1, 28.4, Z1, PLAST, PL)
		bx("Shell", "Breast", 42.6, 46, 0, 13.1, 28.4, Z1, PLAST, PL)
		bx("Shell", "Breast", 37.4, 42.6, 4.2, 13.1, 28.4, Z1, PLAST, PL)
		bx("Scenery", "FireboxBack", 37.4, 42.6, 0.35, 4.2, 29.6, Z1, "2e2722")
		bx("Shell", "FireboxFloor", 37.4, 42.6, 0, 0.35, 28.4, 29.6, "2e2722")
		for _, s in { { 35.6, 37.4 }, { 42.6, 44.4 } } do bx("Scenery", "FireSurround", s[1], s[2], 0.35, 4.2, 28.0, 28.4, STONE, MB) end
		bx("Scenery", "FireSurround", 35.6, 44.4, 4.2, 5.8, 28.0, 28.4, STONE, MB)
		bx("Shell", "Hearth", 35.2, 44.8, 0, 0.35, 27.2, 28.4, STONE, MB)
		bx("Scenery", "Mantel", 35.2, 44.8, 5.8, 6.3, 27.7, 28.4, WOOD2, MAT.Wood)
		fire(37.4, 42.6, 0.35, 29.6, -1)
		for _, r in { { 36.4, 43.6, 7.0, 7.3 }, { 36.4, 43.6, 11.4, 11.7 } } do bx("Scenery", "PaintingFrame", r[1], r[2], r[3], r[4], 28.2, 28.4, BRASS) end
		for _, xr in { { 36.4, 36.7 }, { 43.3, 43.6 } } do bx("Scenery", "PaintingFrame", xr[1], xr[2], 7.3, 11.4, 28.2, 28.4, BRASS) end
		bx("Scenery", "Painting", 36.7, 43.3, 7.3, 11.4, 28.3, 28.4, "6f7a68")
		bx("Scenery", "PaintingHill", 36.7, 43.3, 7.3, 8.9, 28.27, 28.3, "56604f")
		for _, x in { 32.6, 47.4 } do put("ht_sconce", x, 7.2, Z1, 180); glow(x, 7.4, Z1 - 1.2, 12, 0.5, "ffd29a") end
		-- by the fire: a rug, a chesterfield facing it, a low table, two wing chairs turned in
		bx("Scenery", "FiresideRug", 33.4, 46.6, -0.05, 0.07, 19.2, 26.9, "6e5a4c", CP)
		local sofa = put({ "lg_chesterfield", "ht_sofa" }, 40, 0, 21.2, 0, { solid = true })
		local LEATHER = { ["8a8072"] = LEATH, ["5d7a67"] = "56735f" } -- (the kit's fabric as green leather)
		paint(sofa, LEATHER, false)
		seatsOn(sofa, 3)
		put({ "rk_coffeetable", "ht_table" }, 40, 0, 24.6, 0, { solid = true })
		for _, p in { { 35.3, 24.2, 70 }, { 44.7, 24.2, -70 } } do
			local ch = put({ "lg_wingchair", "ht_armchair" }, p[1], 0, p[2], p[3], { solid = true })
			paint(ch, LEATHER, false)
			seatsOn(ch, 1)
		end
		-- a palm between the booths and the bar
		if put("ht_palm", 53.3, 0, 2.2) then cy("Shell", "PalmPot", 53.3, 0, 2.3, 2.2, 3.2, STONE, nil, { tr = 1, noshadow = true }) end
		-- the games: the two tables in the coffered middle, the cabinets and the code panel on the S wall's east half
		tableAt(39, 12, "board"); tableAt(50, 12, "arm")
		arcadeAt(50.2, 28.05); arcadeAt(54.6, 28.05) -- (0.45 further out than on bare plaster: the wainscot)
		codeAt(58.6, Z1, 0)
		glow(52.4, 9.5, 26, 14, 0.5, "ffe2b8")
		-- lights in the soffits
		for _, x in { 33.2, 44.6, 52.0 } do K.panel(F0, x, 11, 2.2, 1.6, 1.6, { bright = 0.45, range = 14, lightHex = "ffd29a" }) end
		for _, z in { 2.5, 8.5, 14.5 } do K.panel(F0, 62.4, 11, z, 1.6, 1.6, { bright = 0.4, range = 12, lightHex = "ffd29a" }) end

	-- ================================================================================================== B: THE GAMES ROOM
	elseif v == "B" then
		local OAK, DARK, PANEL, CEIL, FLOOR, AMBER, WOOD2 = "9a7b58", "2b2d33", "41454d", "33363d", "4d5058", "e9a64a", "4f3a2c"
		bx("Shell", "Floor", X0, X1 + 2, -1, 0, Z0 - 2, Z1 + 2, FLOOR, CP)
		-- the walls: oak slats to 4.4 over a dark backing, one amber line above them, dark acoustic panels to 12.2, a dark
		-- cornice band; the media wall's stretch of the S wall is its own
		local SPANS = { N = { { X0, X1 } }, S = { { 47.2, X1 } }, W = runs("W", 0.5), E = { { Z0 + 0.5, 10.6 } } } -- (E: bare by the code panel)
		for f, rr in SPANS do
			for _, r in rr do
				if r[2] - r[1] > 0.8 then
					slats(f, r[1], r[2], 0, 4.4, 0.6, 0.34, 0.06, 0.4, OAK, DARK, MAT.Wood)
					lining(f, "AccentLine", r[1], r[2], 4.45, 4.55, 0, 0.12, AMBER, MAT.Neon, { ghost = true, noshadow = true })
					lining(f, "LedgeCap", r[1], r[2], 4.4, 4.45, 0, 0.5, DARK)
					local np = math.max(1, math.floor((r[2] - r[1]) / 4.2 + 0.5))
					local pw = (r[2] - r[1]) / np
					for i = 0, np - 1 do lining(f, "AcousticPanel", r[1] + i * pw + 0.15, r[1] + (i + 1) * pw - 0.15, 5.0, 12.2, 0, 0.22, PANEL) end
					lining(f, "Cornice", r[1], r[2], 12.8, H, 0, 0.5, CEIL)
				end
			end
		end
		-- overhead: black baffles E-W every 2, over the whole room
		for z = 0, 28, 2 do bx("Scenery", "Baffle", X0, X1, 12.0, H, z - 0.15, z + 0.15, CEIL, nil, { ghost = true }) end
		-- the pool table (N middle), its long lamp, a cue rack and a stand-up ledge on the N wall
		local pt = put({ "lg_pooltable", "ph_pooltable" }, 41, 0, 4.0, 0, { solid = true })
		if not pt then stand.pooltable = true end
		-- (lg_poollamp hangs from its origin, its rods 4 long: from the baffle over the table (z 4, its underside 12), the
		-- shade's rim at 7.1)
		local lamp = put("lg_poollamp", 41, 12, 4.0, 0)
		if not lamp then
			stand.poollamp = true
			bx("Scenery", "PoolLampShade", 37.5, 44.5, 7.1, 7.7, 3.3, 4.7, DARK)
			bx("Scenery", "PoolLampLens", 37.7, 44.3, 7.04, 7.1, 3.45, 4.55, "fff1d6", MAT.Neon, { ghost = true, noshadow = true })
			for _, x in { 38.2, 43.8 } do K.part("Scenery", "PoolLampRod", F0 * CFrame.new(x, 9.85, 4.0) * CFrame.Angles(0, 0, math.pi / 2), Vector3.new(4.3, 0.12, 0.12), DARK, nil, { shape = Enum.PartType.Cylinder }) end
		end
		for _, x in { 38.4, 43.6 } do glow(x, 6.8, 4.0, 14, 1.0, "fff1d6", { kind = "SpotLight", face = Enum.NormalId.Bottom, angle = 70 }) end
		bx("Scenery", "CueRack", 38.4, 43.6, 2.4, 7.6, Z0 + 0.45, Z0 + 0.6, WOOD2, MAT.Wood)
		for i = 0, 5 do K.part("Scenery", "Cue", F0 * CFrame.new(39.0 + i * 0.85, 5.0, Z0 + 0.75) * CFrame.Angles(0, 0, math.pi / 2), Vector3.new(4.6, 0.13, 0.13), if i % 2 == 0 then "c9a77c" else "8a6e55", nil, { shape = Enum.PartType.Cylinder }) end
		bx("Scenery", "CueRackShelf", 38.4, 43.6, 2.4, 2.6, Z0 + 0.6, Z0 + 1.1, WOOD2, MAT.Wood)
		bx("Shell", "Ledge", X0 + 0.5, 35.6, 3.4, 3.6, Z0 + 0.5, Z0 + 1.6, OAK, MAT.Wood)
		for _, x in { 31.6, 34.2 } do stool(x, Z0 + 2.4, 0, { metal = DARK, brass = "6a6e77", seat = "5d6470" }) end
		-- the game tables where the bar was (NE)
		tableAt(55, 3.6, "board"); tableAt(55, 14, "arm")
		for _, z in { 3.6, 14 } do glow(55, 11.2, z, 16, 0.7, "fff1d6", { kind = "SpotLight", face = Enum.NormalId.Bottom, angle = 80 }) end
		-- the jukebox on the E wall by them, the code panel on the E wall too
		local jb = put("lg_jukebox", 64.4, 0, 7.0, -90, { solid = true }) -- (its back 0.1 off the slats)
		if not jb then
			stand.jukebox = true
			bx("Shell", "JukeBody", 63.3, 65.5, 0, 4.6, 5.4, 8.6, WOOD2, MAT.Wood)
			K.part("Shell", "JukeArch", F0 * CFrame.new(64.4, 4.6, 7.0), Vector3.new(2.2, 3.2, 3.2), WOOD2, MAT.Wood, { shape = Enum.PartType.Cylinder })
			bx("Scenery", "JukeGlow", 63.22, 63.3, 1.3, 4.3, 5.9, 8.1, AMBER, MAT.Neon, { ghost = true, noshadow = true, tr = 0.25 })
			bx("Scenery", "JukeGrille", 63.24, 63.3, 0.4, 1.1, 5.9, 8.1, DARK)
			made += 1
		end
		glow(62.2, 3.0, 7.0, 10, 0.6, AMBER)
		codeAt(X1, 12.6, 90)
		-- the media wall (S, x 31..47): a low console, a big framed screen, speakers either side; a sectional facing it
		bx("Shell", "MediaConsole", 33.8, 44.4, 0, 2.0, 28.2, Z1 - 0.05, OAK, MAT.Wood)
		for _, x in { 34.0, 37.5, 41.0 } do bx("Scenery", "MediaDoor", x, x + 3.2, 0.3, 1.8, 28.1, 28.2, DARK) end
		slats("S", X0, 47.2, 2.0, 12.2, 0.6, 0.34, 0.06, 0.3, OAK, DARK, MAT.Wood)
		bx("Scenery", "ScreenBezel", 34.0, 44.2, 3.6, 10.2, 29.0, 29.6, "15181d")
		local scr = bx("Scenery", "MediaScreen", 34.3, 43.9, 3.9, 9.9, 28.95, 29.0, "28324a", MAT.SmoothPlastic)
		local g = Instance.new("SurfaceGui"); g.Face = Enum.NormalId.Front; g.LightInfluence = 0; g.Brightness = 1.2
		g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud; g.PixelsPerStud = 12
		local fr = Instance.new("Frame"); fr.Size = UDim2.fromScale(1, 1); fr.BorderSizePixel = 0; fr.BackgroundColor3 = Color3.fromHex("1f2638"); fr.Parent = g
		local gr = Instance.new("UIGradient"); gr.Rotation = 90; gr.Color = ColorSequence.new(Color3.fromHex("2f3a55"), Color3.fromHex("161b28")); gr.Parent = fr
		g.Parent = scr
		for _, x in { 32.0, 46.2 } do put({ "bc_speaker" }, x, 0, 28.1, 180) end
		bx("Scenery", "MediaRug", 32.6, 46.4, -0.05, 0.07, 18.8, 27.2, "5d6470", CP)
		for _, x in { 35.6, 43.0 } do
			local s = put("ht_sofa", x, 0, 20.4, 0, { solid = true })
			paint(s, { ["8a8072"] = "3f4249", ["4d6a58"] = "5d6470", ["5d7a67"] = "6a6e77" }, true)
			seatsOn(s, 3)
		end
		put({ "rk_coffeetable", "ht_table" }, 39.3, 0, 24.2, 0, { solid = true })
		glow(39.3, 9.0, 23.5, 14, 0.35, "dfe8ff")
		-- the arcade: two cabinets on the S wall's east half, the golf door's way clear
		arcadeAt(51.6, 28.1); arcadeAt(56.0, 28.1) -- (0.4 out: the slats)
		glow(53.8, 9.0, 25.5, 14, 0.45, "fff1d6")
		-- lights between the baffles
		for _, p in { { 35, 13 }, { 47, 13 }, { 47, 24 }, { 60, 24 } } do glow(p[1], 11.6, p[2], 18, 0.55, "fff1d6") end

	-- ================================================================================================== C: THE PIT
	elseif v == "C" then
		local PLAST, OAK, STONE, DARK, ACC, FAB, CEIL, FLOOR = "c8c1b5", "c9a77c", "d3cabb", "2b2d33", "c0603a", "b3a896", "e8e3da", "cbbfa9"
		-- the floor with the pit in it (x 38..54, z 4..16, its floor at -2): four slabs 3 thick round it (their inner
		-- faces are the pit's walls) and the pit's floor
		bx("Shell", "Floor", X0, X1 + 2, -3, 0, Z0 - 2, 4, FLOOR, LIME)
		bx("Shell", "Floor", X0, X1 + 2, -3, 0, 16, Z1 + 2, FLOOR, LIME)
		bx("Shell", "Floor", X0, 38, -3, 0, 4, 16, FLOOR, LIME)
		bx("Shell", "Floor", 54, X1 + 2, -3, 0, 4, 16, FLOOR, LIME)
		bx("Shell", "PitFloor", 38, 54, -3, -2, 4, 16, "b7ab95", LIME)
		for x = 34, 62, 8 do bx("Scenery", "FloorJoint", x - 0.06, x + 0.06, 0, 0.02, Z0, 4, "b3a892") end
		bx("Scenery", "PitEdge", 37.85, 54.15, -0.02, 0.06, 3.85, 4.15, OAK, MAT.Wood) -- (the steps' nosing line)
		-- the N side: two broad steps down; built-in seats on the S, W and E sides, a stone drum in the middle
		bx("Shell", "PitStep", 38, 54, -2, -0.67, 4, 5.4, STONE, LIME)
		bx("Shell", "PitStep", 38, 54, -2, -1.33, 5.4, 6.8, STONE, LIME)
		local function pitSeat(x0, x1, z0, z1, back) -- back: "S" / "W" / "E", the side its back is on
			bx("Shell", "PitSeatBase", x0, x1, -2, -0.75, z0, z1, OAK, MAT.Wood)
			local cx0, cx1, cz0, cz1 = x0, x1, z0, z1
			if back == "S" then cz1 = z1 - 0.7 elseif back == "W" then cx0 = x0 + 0.7 else cx1 = x1 - 0.7 end
			bx("Shell", "PitCushion", cx0 + 0.02, cx1 - 0.02, -0.75, -0.3, cz0 + 0.02, cz1 - 0.02, FAB, MAT.SmoothPlastic)
			if back == "S" then bx("Shell", "PitBack", x0, x1, -0.75, 0.95, z1 - 0.7, z1, FAB, MAT.SmoothPlastic)
			elseif back == "W" then bx("Shell", "PitBack", x0, x0 + 0.7, -0.75, 0.95, z0, z1, FAB, MAT.SmoothPlastic)
			else bx("Shell", "PitBack", x1 - 0.7, x1, -0.75, 0.95, z0, z1, FAB, MAT.SmoothPlastic) end
		end
		pitSeat(38, 54, 13.2, 16, "S")
		pitSeat(38, 40.8, 6.8, 13.2, "W")
		pitSeat(51.2, 54, 6.8, 13.2, "E")
		bx("Scenery", "PitBackCap", 37.9, 54.1, 0.95, 1.15, 15.2, 16.05, OAK, MAT.Wood)
		bx("Scenery", "PitBackCap", 37.9, 38.8, 0.95, 1.15, 6.8, 15.2, OAK, MAT.Wood)
		bx("Scenery", "PitBackCap", 53.2, 54.1, 0.95, 1.15, 6.8, 15.2, OAK, MAT.Wood)
		for _, p in { { 41.0, 14.9, 0.0 }, { 47.0, 14.9, 0.0 }, { 39.1, 9.0, 90 }, { 52.9, 11.0, -90 } } do -- (throw cushions: the one accent)
			K.part("Scenery", "Pillow", F0 * CFrame.new(p[1], -0.05, p[2]) * CFrame.Angles(0, math.rad(p[3]), math.rad(-12)), Vector3.new(1.4, 1.0, 0.35), ACC, MAT.SmoothPlastic)
			made += 1
		end
		for _, x in { 41.2, 43.7, 46.2, 48.7, 51.2 } do seat(x, -0.3, 14.3, 0) end
		for _, z in { 8.6, 11.4 } do seat(39.8, -0.3, z, -90); seat(52.2, -0.3, z, 90) end
		cy("Shell", "PitDrum", 46, -2, -0.95, 10, 4.2, STONE, LIME)
		cy("Scenery", "PitDrumTop", 46, -0.95, -0.85, 10, 4.4, "e3d9c7", MB)
		cy("Scenery", "Bowl", 46, -0.85, -0.45, 10, 1.4, DARK)
		-- the ceiling: low (11.4) all round, a lit recess over the pit to 14, its edge a lip with a warm strip behind it
		local RX0, RX1, RZ0, RZ1 = 36.5, 55.5, 2.5, 17.5
		soffit(X0, X1, Z0, RZ0, 11.4, CEIL); soffit(X0, X1, RZ1, Z1, 11.4, CEIL)
		soffit(X0, RX0, RZ0, RZ1, 11.4, CEIL); soffit(RX1, X1, RZ0, RZ1, 11.4, CEIL)
		for _, e in { { RX0, RX1, RZ0, RZ0 + 0.25 }, { RX0, RX1, RZ1 - 0.25, RZ1 }, { RX0, RX0 + 0.25, RZ0, RZ1 }, { RX1 - 0.25, RX1, RZ0, RZ1 } } do
			bx("Scenery", "CoveLip", e[1], e[2], 11.4, 12.0, e[3], e[4], CEIL, nil, { ghost = true })
		end
		for _, e in { { RX0 - 0.6, RX1 + 0.6, RZ0 - 0.6, RZ0 - 0.4 }, { RX0 - 0.6, RX1 + 0.6, RZ1 + 0.4, RZ1 + 0.6 } } do
			bx("Scenery", "CoveStrip", e[1], e[2], 11.45, 11.6, e[3], e[4], "ffe2b8", MAT.Neon, { ghost = true, noshadow = true, tr = 0.4 })
		end
		local ring = put("lg_pendantring", 46, H, 10, 0) -- (it hangs from its origin: the recess's ceiling, the ring 4.0..4.5 under it)
		if not ring then
			stand.pendantring = true
			for i = 0, 23 do
				local a = i * math.pi / 12
				K.part("Scenery", "RingSeg", F0 * CFrame.new(46 + math.cos(a) * 4, 9.1, 10 + math.sin(a) * 4) * CFrame.Angles(0, -a, 0), Vector3.new(0.5, 0.35, 1.08), DARK)
				K.part("Scenery", "RingGlow", F0 * CFrame.new(46 + math.cos(a) * 4, 8.9, 10 + math.sin(a) * 4) * CFrame.Angles(0, -a, 0), Vector3.new(0.36, 0.06, 1.08), "ffe2b8", MAT.Neon, { ghost = true, noshadow = true })
				made += 2
			end
			for i = 0, 2 do
				local a = i * 2 * math.pi / 3
				K.part("Scenery", "RingRod", F0 * CFrame.new(46 + math.cos(a) * 4, 11.6, 10 + math.sin(a) * 4) * CFrame.Angles(0, 0, math.pi / 2), Vector3.new(4.8, 0.08, 0.08), DARK, nil, { shape = Enum.PartType.Cylinder })
				made += 1
			end
		end
		for _, p in { { 42, 7 }, { 50, 7 }, { 46, 13 } } do glow(p[1], 8.2, p[2], 14, 0.55, "ffe2b8") end
		glow(46, 13.2, 10, 24, 0.5, "ffe2b8")
		-- the N wall: a stone wall to the soffit with a linear fire in it, a long oak bench before it; oak slats each side
		bx("Shell", "FireWall", 40, 41.5, 0, 11.4, Z0, Z0 + 1.0, STONE, LIME)
		bx("Shell", "FireWall", 50.5, 52, 0, 11.4, Z0, Z0 + 1.0, STONE, LIME)
		bx("Shell", "FireWall", 41.5, 50.5, 0, 1.8, Z0, Z0 + 1.0, STONE, LIME)
		bx("Shell", "FireWall", 41.5, 50.5, 3.4, 11.4, Z0, Z0 + 1.0, STONE, LIME)
		bx("Scenery", "FireSlotBack", 41.5, 50.5, 1.8, 3.4, Z0, Z0 + 0.2, "2e2722")
		bx("Scenery", "FireSlotBed", 41.6, 50.4, 1.8, 1.95, Z0 + 0.2, Z0 + 1.0, "1c1a18")
		local strip = bx("Scenery", "FireLine", 42.0, 50.0, 1.95, 2.25, Z0 + 0.5, Z0 + 0.6, "ff8a3a", MAT.Neon, { ghost = true, noshadow = true, tr = 0.2 })
		for i = 0, 9 do
			local hgt = 0.6 + (i % 3) * 0.25
			K.part("Scenery", "Flame", F0 * CFrame.new(42.4 + i * 0.8, 1.95 + hgt / 2 + 0.25, Z0 + 0.55), Vector3.new(0.35, hgt, 0.55), if i % 2 == 0 then "ffd27a" else "ff9a3a", MAT.Neon, { cls = "WedgePart", ghost = true, noshadow = true, tr = 0.25 })
			made += 1
		end
		K.light(strip, 16, 1.1, "ff9a50")
		bx("Shell", "HearthBench", 36, 56, 0, 1.3, Z0 + 1.0, Z0 + 2.6, OAK, MAT.Wood)
		bx("Scenery", "HearthBenchShadow", 36.2, 55.8, 0, 0.25, Z0 + 1.0, Z0 + 2.45, DARK) -- (a dark recessed plinth: the bench floats)
		slats("N", X0, 40, 0, 11.4, 0.5, 0.3, 0.05, 0.3, OAK, "5b4f42", MAT.Wood)
		slats("N", 52, X1, 0, 11.4, 0.5, 0.3, 0.05, 0.3, OAK, "5b4f42", MAT.Wood)
		-- W and S walls: plaster with a slim oak skirting; S: two large art panels; the arcade on the W
		for _, f in { "W", "S" } do for _, r in runs(f, 0.3) do if r[2] - r[1] > 0.5 then lining(f, "Skirting", r[1], r[2], 0, 0.5, 0, 0.18, OAK, MAT.Wood) end end end
		for _, r in runs("E", 0.3) do if r[2] - r[1] > 0.5 then lining("E", "Skirting", r[1], r[2], 0, 0.5, 0, 0.18, OAK, MAT.Wood) end end
		for _, a in { { 33.5, 41.5, "8a7a68", "b5a48c" }, { 50.5, 58.5, "6e7468", "a9a28f" } } do
			lining("S", "ArtFrame", a[1], a[2], 4.6, 10.6, 0, 0.25, DARK)
			lining("S", "Art", a[1] + 0.3, a[2] - 0.3, 4.9, 10.3, 0, 0.3, a[3])
			lining("S", "ArtBlock", a[1] + 0.3, (a[1] + a[2]) / 2, 4.9, 7.8, 0, 0.32, a[4])
		end
		arcadeAt(31.8, 22.6, -90); arcadeAt(31.8, 27.0, -90)
		codeAt(46.2, Z1, 0)
		tableAt(41, 23, "board"); tableAt(53, 23, "arm")
		for _, p in { { 41, 23 }, { 53, 23 } } do glow(p[1], 10.6, p[2], 14, 0.6, "fff1d6", { kind = "SpotLight", face = Enum.NormalId.Bottom, angle = 80 }) end
		-- the bar on the E wall (z 2..12): a stone block with a warm line under its top, an onyx wall glowing behind,
		-- floating oak shelves
		bx("Shell", "LoungeBarBody", 58.6, 60.6, 0.4, 3.6, 2, 12, STONE, LIME)
		bx("Scenery", "LoungeBarKick", 58.85, 60.6, 0, 0.4, 2.2, 11.8, DARK)
		bx("Shell", "LoungeBarTop", 58.1, 60.9, 3.6, 3.9, 1.8, 12.2, "e3d9c7", MB)
		local ul = bx("Scenery", "BarUnderGlow", 58.2, 58.35, 3.45, 3.55, 2.0, 12.0, "ffe2b8", MAT.Neon, { ghost = true, noshadow = true, tr = 0.3 })
		K.light(ul, 6, 0.4, "ffd29a", { kind = "SurfaceLight", face = Enum.NormalId.Bottom, angle = 120 })
		for _, z in { 3.5, 6.0, 8.5, 11.0 } do stool(57.0, z, -90, { metal = DARK, brass = DARK, seat = OAK }) end
		local onyx = bx("Scenery", "Onyx", 65.8, 65.95, 1.0, 9.4, 2.4, 11.6, "e9c48f", MAT.Neon, { tr = 0.35, noshadow = true })
		K.light(onyx, 14, 0.7, "ffcf8a", { kind = "SurfaceLight", face = Enum.NormalId.Left, angle = 150 })
		for _, e in { { 0.6, 1.0, 2.0, 12.0 }, { 9.4, 9.8, 2.0, 12.0 } } do bx("Scenery", "OnyxFrame", 65.6, X1 - 0.01, e[1], e[2], e[3], e[4], OAK, MAT.Wood) end
		for _, z in { 2.0, 11.6 } do bx("Scenery", "OnyxFrame", 65.6, X1 - 0.01, 1.0, 9.4, z, z + 0.4, OAK, MAT.Wood) end
		for _, y in { 5.0, 7.2 } do
			bx("Scenery", "FloatShelf", 64.6, 65.6, y - 0.2, y, 3.0, 11.0, OAK, MAT.Wood)
			for k = 1, 3 do cy("Scenery", "Vase", 65.1, y, y + 0.8 + (k % 2) * 0.4, 3.0 + k * 2, 0.7, if k == 2 then DARK else "e3d9c7") end
		end
		-- floor lamps by the pit, plants in the N corners
		for _, p in { { 36.6, 2.2 }, { 55.4, 2.2 } } do -- (the pit's N corners, between the hearth bench and the steps, arcing over it: its 2.6 base clear of both)
			if not put("lg_floorlamp", p[1], 0, p[2], if p[1] < 46 then 45 else -45) then
				stand.floorlamp = true
				cy("Scenery", "LampFoot", p[1], 0, 0.25, p[2], 1.4, DARK)
				cy("Scenery", "LampPole", p[1], 0.25, 5.6, p[2], 0.2, DARK)
				cy("Scenery", "LampShade", p[1], 5.6, 6.8, p[2], 1.6, "e8e3da", nil, { tr = 0.1 })
			end
			glow(p[1], 6.0, p[2], 12, 0.6, "ffe2b8")
		end
		put("rk_planter", 33.0, 0, 0.8, 0, { solid = true })
		for _, p in { { 33, 8 }, { 33, 24 }, { 60, 6 }, { 60, 24 }, { 46, 24 } } do K.panel(F0, p[1], 11.4, p[2], 1.4, 1.4, { bright = 0.5, range = 16, lightHex = "ffe2b8" }) end
	else
		return "LOUNGE: no variant " .. tostring(v)
	end

	local pr = {}
	for t, k in props do table.insert(pr, t .. " " .. k) end
	table.sort(pr)
	local st = {}
	for t in stand do table.insert(st, t) end
	table.sort(st)
	return ("LOUNGE %s (%s): %d parts, %d seats; kit: %s%s"):format(v, LG.NAMES[v], made, seats, table.concat(pr, ", "),
		if #st > 0 then "; joinery stand-ins for " .. table.concat(st, ", ") else "")
end

return LG
