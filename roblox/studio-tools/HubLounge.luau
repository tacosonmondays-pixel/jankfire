--!nonstrict
-- THE LOUNGE, THREE WAYS (3 Dec 2026; the owner: "actually can you redo lounge entirely make a few different types, 3
-- lounges!"). The lounge is the wing east of the hotel lobby (HubHotel: THE GRAND ROTUNDA's lobby and THE HOTEL), the
-- room x 30..66, z -2..30 under a roof at 14 (F0: x east, z south, y up, the lobby's middle on its floor). HubHotel keeps
-- its shell: the walls and roof, the lobby's door (W wall, z 10..18), the golf room's door (E wall, z 20..28) with its
-- jambs and SLAP GOLF sign, the golf room. LG.build(K, F0, v, c) makes everything inside: the floor, the ceilings, the
-- wall linings, the joinery and furniture, the lights, the lobby door's casing on this side, and the games' places
-- (hub-minigames builds on them: a board table, an arm table, two arcade cabinets; the lore's code panel).
--   "A" THE BAR       a hotel bar: dark panelled wainscot, a coffered wood ceiling, leather booths in bays along the N
--                     wall under a low soffit, the long bar on the E wall with its lit back-bar, a stone fireplace on the
--                     S wall with a chesterfield and wing chairs round it
--   "B" THE GAMES ROOM a rec room: oak slats and dark acoustic panels in oak-finned bays with one amber line round the
--                     walls, oak baffles overhead, the pool table under its long lamp, the game tables where the bar was,
--                     a media wall with sofas, the jukebox, the arcade on the S wall
--   "C" THE PIT       modern: travertine floors and a sunken conversation pit with upholstered built-in seating round a
--                     stone drum, a ring light in a lit recess over it, a linear fireplace in a stone wall facing it, oak
--                     slats, a fluted stone bar with a glowing onyx wall
-- Furniture comes from the kits where a piece exists (the vehicles session's lg_* one-piece props, else the joinery
-- here); nothing is stretched (the owner: never squash or stretch a piece on one axis). (4 Dec, round 2 of the critics:
-- painted fire from the VFX library in place of wedge flames, round downlights in place of the square ceiling panels,
-- the pit's seating upholstered, B's walls in bays, the lobby door's casing in the room's wood)
local LG = {}
LG.NAMES = { A = "THE BAR", B = "THE GAMES ROOM", C = "THE PIT" }
-- the room's wood, for the lobby door's casing here and the golf door's frame (HubHotel)
LG.DOOR = { A = "4f3a2c", B = "9a7b58", C = "c9a77c" }
-- the VFX Designer library's painted fire (flame_sheet 4x4 one-shot, flames_variety 4x4 random, embers 4x4 random;
-- tools/roblox: the flames kept in their own colours, the painting's brightness as the alpha)
LG.FIRE = { flame = "rbxassetid://120932118289339", flames = "rbxassetid://97609107477956", embers = "rbxassetid://78023123813571" }
local X0, X1, Z0, Z1, H = 30, 66, -2, 30, 14
local DOOR_W = { 8.2, 19.8 } -- (the lobby door's frame on the W wall: no lining there)
local DOOR_E = { 19.2, 28.8 } -- (the golf door's jambs on the E wall)

function LG.build(K, F0, v, c)
	c = c or {}
	local MAT = K.MAT
	local SMOOTH = Enum.Material.SmoothPlastic
	local lib = game:GetService("ServerStorage"):FindFirstChild("JankfireMeshes")
	local PL, MB, CP = c.PLASTER or MAT.SmoothPlastic, c.MARBLE or MAT.Slate, c.CARPET or MAT.Fabric
	local LIME = (function() local ok, m = pcall(function() return (Enum.Material :: any).Limestone end); return if ok and m then m else MAT.Slate end)()
	local made, seats, props, stand = 0, 0, {}, {}
	local function bx(folder, name, x0, x1, y0, y1, z0, z1, hex, mat, o) made += 1; return K.box(F0, folder, name, x0, x1, y0, y1, z0, z1, hex, mat, o) end
	local function cy(folder, name, x, y0, y1, z, dia, hex, mat, o) made += 1; return K.cyl(F0, folder, name, x, y0, y1, z, dia, hex, mat, o) end
	local function pt(folder, name, cf, size, hex, mat, o) made += 1; return K.part(folder, name, F0 * cf, size, hex, mat, o) end
	local function at(x, y, z, yaw) return CFrame.new(x, y, z) * CFrame.Angles(0, math.rad(yaw or 0), 0) end
	local function has(t) return lib ~= nil and lib:FindFirstChild(t) ~= nil end
	local function kp(t, val) return NumberSequenceKeypoint.new(t, val) end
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
				if flat and (p.Material == Enum.Material.Fabric or p.Material == Enum.Material.Metal) then p.Material = SMOOTH end
			end
		end
	end
	local function seat(x, y, z, yaw) seats += 1; return K.seat(F0, x, y, z, yaw) end -- (yaw: the way the sitter faces: 0 north, -90 east, 90 west, 180 south)
	local function seatsOn(m, n) if m then seats += K.seatsOn(m, nil, n) or 0 end end
	-- seats on a kit sofa or chair put at (x, z) turned yaw: K.seatsOn's rays first, else the piece's own seat places
	-- (4 Dec: the kit meshes' collision is boxes now, so rays land on the box's top; the hotel kit's seat top is 1.55,
	-- read from its mesh), offsets { lx, lz, y } in the piece's own frame (front +Z)
	local SOFA3, CHAIR1 = { { -2.3, 0.45, 1.55 }, { 0, 0.45, 1.55 }, { 2.3, 0.45, 1.55 } }, { { 0, 0.4, 1.55 } }
	local function kitSeats(m, x, z, yaw, offs)
		if not m then return end
		local got = K.seatsOn(m, nil, #offs) or 0
		if got > 0 then seats += got; return end
		local r = math.rad(yaw)
		for _, o in offs do seat(x + o[1] * math.cos(r) + o[2] * math.sin(r), o[3], z - o[1] * math.sin(r) + o[2] * math.cos(r), yaw + 180) end
	end
	local function glow(x, y, z, range, bright, hex, o)
		return K.light(bx("Scenery", "LoungeLamp", x - 0.3, x + 0.3, y - 0.1, y + 0.1, z - 0.3, z + 0.3, hex, nil, { ghost = true, tr = 1, noshadow = true }), range, bright, hex, o)
	end
	-- a round downlight let into a ceiling whose underside is y: a trim ring, a lit disc, a spot under it
	local function downlight(x, y, z, o)
		o = o or {}
		cy("Scenery", "DownlightTrim", x, y - 0.06, y, z, 1.15, o.trim or "d8d2c6", nil, { ghost = true })
		cy("Scenery", "Downlight", x, y - 0.09, y - 0.03, z, 0.75, "fff1d6", MAT.Neon, { ghost = true, noshadow = true })
		glow(x, y - 0.4, z, o.range or 14, o.bright or 0.6, o.hex or "ffd29a", { kind = "SpotLight", face = Enum.NormalId.Bottom, angle = o.angle or 75 })
	end
	-- a lining on a wall's face: "N" (z Z0), "S" (z Z1), "E" (x X1), "W" (x X0); a..b along it, y0..y1, d0..d1 out from it
	local function lining(face, name, a, b, y0, y1, d0, d1, hex, mat, o)
		if face == "N" then return bx("Scenery", name, a, b, y0, y1, Z0 + d0, Z0 + d1, hex, mat, o)
		elseif face == "S" then return bx("Scenery", name, a, b, y0, y1, Z1 - d1, Z1 - d0, hex, mat, o)
		elseif face == "E" then return bx("Scenery", name, X1 - d1, X1 - d0, y0, y1, a, b, hex, mat, o)
		else return bx("Scenery", name, X0 + d0, X0 + d1, y0, y1, a, b, hex, mat, o) end
	end
	-- the point a along a face, d out from it (x, z)
	local function onFace(face, a, d)
		if face == "N" then return a, Z0 + d elseif face == "S" then return a, Z1 - d elseif face == "E" then return X1 - d, a else return X0 + d, a end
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
		lining(face, "WainField", a + 0.01, b - 0.01, 0.55, top - 0.6, 0, 0.24, hx.field, hx.mat) -- (0.01 in at each end: its ends were in one plane with the end stiles')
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
	-- a soffit (a lowered ceiling) over x0..x1, z0..z1 from y up to 14, smooth plaster (round 1: textured plaster read as
	-- a popcorn ceiling)
	local function soffit(x0, x1, z0, z1, y, hex, mat)
		return bx("Scenery", "Soffit", x0, x1, y, H, z0, z1, hex, mat or SMOOTH, { ghost = true })
	end
	-- a ceiling's face under the roof (the shell's roof is textured plaster): x0..x1, z0..z1 just under 14
	local function ceiling(x0, x1, z0, z1, hex) return bx("Scenery", "Ceiling", x0, x1, H - 0.05, H, z0, z1, hex, SMOOTH, { ghost = true }) end
	-- a painted-look landscape on a part's front face (a SurfaceGui: a sky in three tones, a low sun, two hill lines);
	-- pal = { skyTop, skyMid, skyLow, sun, hillFar, hillNear }, sunX 0..1
	local function scene(part, pal, sunX, face, sunY)
		local g = Instance.new("SurfaceGui"); g.Face = face or Enum.NormalId.Front; g.LightInfluence = 1; g.Brightness = 1
		g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud; g.PixelsPerStud = 24
		local function fr(parent, px, py, sx, sy, hex, round, z)
			local f = Instance.new("Frame"); f.BorderSizePixel = 0; f.Position = UDim2.fromScale(px, py); f.Size = UDim2.fromScale(sx, sy)
			f.BackgroundColor3 = Color3.fromHex(hex); f.ZIndex = z or 1; f.Parent = parent
			if round then local u = Instance.new("UICorner"); u.CornerRadius = UDim.new(0.5, 0); u.Parent = f end
			return f
		end
		local sky = fr(g, 0, 0, 1, 1, "ffffff")
		sky.ClipsDescendants = true -- (round 3: the hills spilled out of the frame)
		local u = Instance.new("UIGradient"); u.Rotation = 90
		u.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, Color3.fromHex(pal[1])), ColorSequenceKeypoint.new(0.55, Color3.fromHex(pal[2])), ColorSequenceKeypoint.new(1, Color3.fromHex(pal[3])) })
		u.Parent = sky
		if pal[4] then local sun = fr(sky, sunX or 0.68, sunY or 0.5, 0.22, 0.22, pal[4], true, 2); sun.AnchorPoint = Vector2.new(0.5, 0.5); sun.SizeConstraint = Enum.SizeConstraint.RelativeYY end
		fr(sky, -0.25, 0.52, 0.9, 0.7, pal[5], true, 3); fr(sky, 0.35, 0.58, 1.0, 0.7, pal[5], true, 3) -- (the far hills: two broad rounded swells)
		fr(sky, -0.1, 0.7, 1.3, 0.6, pal[6], true, 4) -- (the near hill)
		fr(sky, 0, 0.86, 1, 0.14, pal[6], false, 5)
		g.Parent = part
		return g
	end
	-- a framed picture on a face: a frame, a painted-look landscape in it
	local NORMAL = { N = Enum.NormalId.Back, S = Enum.NormalId.Front, E = Enum.NormalId.Left, W = Enum.NormalId.Right } -- (a lining's face into the room)
	local function picture(face, a, b, y0, y1, frame, pal, sunX, fmat, out, sunY)
		out = out or 0 -- (out: hung on something that stands this far off the wall)
		lining(face, "PictureFrame", a, b, y0, y1, 0, 0.22 + out, frame, fmat or MAT.Wood)
		local pic = lining(face, "Picture", a + 0.3, b - 0.3, y0 + 0.3, y1 - 0.3, 0, 0.26 + out, pal[2])
		scene(pic, pal, sunX, NORMAL[face], sunY)
	end
	-- (no bottles anywhere: the content rating; HubHotel's polish turns any part named Bottle into a brass urn) a
	-- ceramic jar: a matte-glazed body, no neck (a necked one in a row read as a bottle)
	local function vase(x, y, z, hex, tall)
		tall = tall or 1.0
		-- (round 3: see-through glass took the glow behind it and read as gold blocks: opaque, a little sheen)
		cy("Scenery", "Vase", x, y, y + tall, z, 0.62, hex, SMOOTH)
	end
	-- the games' places
	local function tableAt(x, z, game, yaw) return K.tableSpot(K.at(F0, x, z, yaw or 0), game) end
	local function arcadeAt(x, z, yaw) return K.arcadeSpot(K.at(F0, x, z, yaw or 0)) end -- (yaw: its screen's look: 0 north, 90 west, -90 east)
	local function codeAt(x, z, yaw) return K.codePanelSpot(K.at(F0, x, z, yaw or 0)) end
	-- a bar stool: the kit's lg_barstool (hx.paint: its colours), else turned joinery (a foot, a column, a foot ring, a
	-- cushion), seat at 2.8
	local function stool(x, z, yaw, hx)
		local m = put("lg_barstool", x, 0, z, yaw + 180) -- (a kit piece's yaw is where its front looks; a seat's, the sitter's)
		if m then
			paint(m, hx.paint, false)
		else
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
	-- painted fire: flames rising off a bed x0..x1, z0..z1 with their feet at y (the library's flame flipbook licking up
	-- and tearing into wisps, its single flames flickering low, a few embers); sz the flames' size, rate the flames a second
	local function flames(x0, x1, y, z0, z1, sz, rate)
		local yc = y + sz * 0.36 -- (a flame's feet sit low in its cell: the cell's middle above the bed)
		local p = bx("Scenery", "FireFx", x0, x1, yc - 0.05, yc + 0.05, z0, z1, "ff9a3a", nil, { ghost = true, tr = 1, noshadow = true })
		local function em(name, tex, mode, size, life, r, speed, light, tr)
			local e = Instance.new("ParticleEmitter")
			e.Name = name; e.Texture = tex
			e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4; e.FlipbookMode = mode
			e.Shape = Enum.ParticleEmitterShape.Box; e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
			e.EmissionDirection = Enum.NormalId.Top; e.Orientation = Enum.ParticleOrientation.FacingCameraWorldUp
			e.Size = size; e.Lifetime = life; e.Rate = r; e.Speed = speed; e.Transparency = tr
			e.LightEmission = light; e.LightInfluence = 0; e.ZOffset = 0.3
			e.Parent = p
			return e
		end
		local f = em("Flames", LG.FIRE.flame, Enum.ParticleFlipbookMode.OneShot, NumberSequence.new({ kp(0, sz * 0.85), kp(1, sz * 1.05) }),
			NumberRange.new(0.9, 1.3), rate, NumberRange.new(0.1, 0.3), 0.6, NumberSequence.new({ kp(0, 0.1), kp(0.85, 0.2), kp(1, 1) }))
		f.Acceleration = Vector3.new(0, 0.5, 0); f.Rotation = NumberRange.new(-6, 6); f.Brightness = 1.3
		local l = em("Licks", LG.FIRE.flames, Enum.ParticleFlipbookMode.Random, NumberSequence.new({ kp(0, sz * 0.4), kp(0.35, sz * 0.6), kp(1, sz * 0.3) }),
			NumberRange.new(0.35, 0.6), rate * 1.2, NumberRange.new(0.6, 1.0), 0.8, NumberSequence.new({ kp(0, 1), kp(0.15, 0.25), kp(0.7, 0.4), kp(1, 1) }))
		l.Rotation = NumberRange.new(-8, 8)
		local e = em("Embers", LG.FIRE.embers, Enum.ParticleFlipbookMode.Random, NumberSequence.new({ kp(0, 0.18), kp(1, 0.05) }),
			NumberRange.new(1.2, 2.2), math.max(1, rate * 0.2), NumberRange.new(1.2, 2.4), 1, NumberSequence.new({ kp(0, 0), kp(0.8, 0.2), kp(1, 1) }))
		e.Color = ColorSequence.new(Color3.fromHex("ffb060"), Color3.fromHex("ff6a2a")); e.SpreadAngle = Vector2.new(25, 25); e.Acceleration = Vector3.new(0, 0.4, 0)
		return p
	end
	-- a log fire in a firebox whose floor is y0, its back at zb (toward -z or +z: dir): two logs on a bed of coals, the
	-- painted flames off the top log, the fire's light
	local function fire(x0, x1, y0, zb, dir)
		local zc = zb + dir * 0.6
		local mid = (x0 + x1) / 2
		for i, y in { 0.3, 0.75 } do
			pt("Scenery", "Log", CFrame.new(mid + (i - 1.5) * 0.5, y0 + y, zc), Vector3.new(math.min(4.2, x1 - x0 - 0.6), 0.55, 0.55), "4a3426", MAT.Wood, { shape = Enum.PartType.Cylinder })
		end
		local coal = bx("Scenery", "Coals", mid - 1.9, mid + 1.9, y0, y0 + 0.16, zc - 0.45, zc + 0.45, "b8481e", MAT.Neon, { ghost = true, noshadow = true, tr = 0.35 })
		flames(mid - 1.5, mid + 1.5, y0 + 0.75, zc - 0.25, zc + 0.25, 1.7, 9)
		K.light(coal, 12, 0.8, "ff8a40")
	end

	-- ================================================================================================== A: THE BAR
	if v == "A" then
		local WOOD, WOOD2, BRASS, LEATH, STONE, PLAST, CEIL, FLOOR = "6e5340", "4f3a2c", "8f7c56", "4d6a58", "cdc2b1", "b9ad99", "d6c9b2", "5e4838"
		local OXBLOOD, UPPER = "4e2b24", "8c7a63" -- (round 2: bright cognac leather and near-white upper walls)
		local DUSK = { "5d6b78", "b98d64", "d9b07a", "f0d7a8", "6f6a58", "4a4a3c" }
		local HX = { dark = "3a2d24", field = WOOD, stile = WOOD2, cap = WOOD2, mat = MAT.Wood, metal = "2f2a26", brass = BRASS, seat = LEATH,
			paint = { a89466 = BRASS } }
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
		-- the upper walls in a deeper warm tone (smooth, over the shell's plaster), between the wainscot and the cornice
		for _, f in { "N", "S", "W" } do for _, r in runs(f, 0.42) do if r[2] - r[1] > 0.5 then lining(f, "UpperWall", r[1], r[2], 4.6, 13.1, 0, 0.04, UPPER, SMOOTH) end end end
		-- landscapes in oils on the W wall either side of the lobby door, under the rail
		-- (round 3: three near-identical sunsets) a night, a summer day, and the dusk over the fire
		picture("W", 0.2, 6.4, 5.4, 8.6, WOOD2, { "18223a", "2c3d5e", "4f6282", "e6e2cf", "26302a", "182019" }, 0.72, nil, nil, 0.3)
		picture("W", 21.4, 28.2, 5.4, 8.6, WOOD2, { "6f97bd", "a5c0d4", "dfe6e2", "fbf4dc", "7d9466", "56703f" }, 0.25, nil, nil, 0.28)
		-- the ceiling: a low soffit over the booths (N) and over the bar (E) at 11, the rest coffered in dark wood beams
		ceiling(X0, X1, Z0, Z1, CEIL)
		soffit(X0, 57, Z0, 6, 11, CEIL)
		soffit(57, X1, Z0, DOOR_E[1], 11, CEIL)
		bx("Scenery", "SoffitTrim", X0, 57.3, 10.6, 11.05, 5.7, 6.3, WOOD2, MAT.Wood, { ghost = true }) -- (its edge in wood, down a little below it)
		bx("Scenery", "SoffitTrim", 56.7, 57.3, 10.6, 11.05, 6.3, DOOR_E[1], WOOD2, MAT.Wood, { ghost = true })
		bx("Scenery", "Beam", 44.0, 45.2, 12.6, H, 6.3, Z1, WOOD2, MAT.Wood, { ghost = true }) -- (N-S)
		bx("Scenery", "Beam", X0, 56.7, 12.6, H, 17.4, 18.6, WOOD2, MAT.Wood, { ghost = true }) -- (E-W)
		-- (round 1: "only 3-4 beams, not a coffered grid") the S half in a grid of lighter beams (the N half's two big
		-- coffers keep the chandeliers): N-S at 37 and 51 and along the bar's soffit line, E-W at 24.3 wall to wall
		for _, x in { 37.0, 51.0, 57.0 } do bx("Scenery", "CofferBeam", x - 0.45, x + 0.45, 13.0, H, 18.6, Z1, WOOD2, MAT.Wood, { ghost = true }) end
		bx("Scenery", "CofferBeam", X0, 64.4, 13.0, H, 23.85, 24.75, WOOD2, MAT.Wood, { ghost = true }) -- (clear of the SLAP GOLF sign's top)
		-- (round 2: the soffits flat beside the coffers) shallow beams under them too: across the booths' soffit between
		-- the bays, across the bar's soffit between its pendants
		for _, x in { 41.4, 51.2 } do bx("Scenery", "SoffitBeam", x - 0.45, x + 0.45, 10.5, 11.0, Z0, 6.3, WOOD2, MAT.Wood, { ghost = true }) end
		for _, z in { 5.5, 10.5, 15.5 } do bx("Scenery", "SoffitBeam", 57.3, X1, 10.5, 11.0, z - 0.45, z + 0.45, WOOD2, MAT.Wood, { ghost = true }) end
		for _, p in { { 37.3, 12 }, { 50.8, 12 } } do -- (the two chandeliers over the game tables, in their coffers: the room's main light)
			-- (round 3: flush on the ceiling, matte yellow) on a short drop rod, in brass
			local ch = put("ht_chandelier", p[1], H - 0.8, p[2])
			if ch then for _, d in ch:GetDescendants() do if d:IsA("BasePart") and d.Material ~= Enum.Material.Neon then d.Color = Color3.fromHex("8a7148"); d.Material = Enum.Material.Metal end end end
			cy("Scenery", "ChandelierRod", p[1], H - 0.85, H, p[2], 0.16, "8a7148", Enum.Material.Metal)
			cy("Scenery", "ChandelierRose", p[1], H - 0.12, H, p[2], 1.0, "8a7148", Enum.Material.Metal)
			glow(p[1], 11.4, p[2], 20, 0.7, "ffd29a")
			glow(p[1], 11.8, p[2], 18, 1.6, "ffd29a", { kind = "SpotLight", face = Enum.NormalId.Bottom, angle = 95 }) -- (a pool of light under it)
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
			glow(cx, 7.4, 1.4, 12, 0.7, "ffd29a")
			put("ht_sconce", cx, 6.8, Z0, 0) -- (on the plaster above the table)
			glow(cx, 6.9, Z0 + 0.9, 9, 0.45, "ffd29a")
		end
		-- the partition between the pairs: a panelled plinth to 4.8 and a frosted screen in a wood frame up to 8.4
		bx("Shell", "Partition", 40.6, 42.2, 0, 4.8, -1.7, 5.3, WOOD2, MAT.Wood)
		bx("Scenery", "PartitionCap", 40.5, 42.3, 4.8, 5.05, -1.75, 5.4, WOOD, MAT.Wood)
		bx("Scenery", "ScreenGlass", 41.3, 41.5, 5.05, 8.2, -1.6, 4.9, "eeeae0", SMOOTH, { tr = 0.22 }) -- (round 1: clear glass read as an empty frame)
		for _, z in { -1.7, 1.6, 4.9 } do bx("Scenery", "ScreenPost", 41.15, 41.65, 5.05, 8.45, z, z + 0.4, WOOD2, MAT.Wood) end
		bx("Scenery", "ScreenHead", 41.1, 41.7, 8.2, 8.5, -1.7, 5.3, WOOD2, MAT.Wood)
		-- the bar: x 58.6..60.6, z 0..16, its stools on the W; panelled front, a stone top, a brass foot rail on brackets
		bx("Shell", "LoungeBarBody", 58.6, 60.6, 0, 3.6, 0, 16, WOOD2, MAT.Wood)
		for z = 0, 14, 2 do bx("Scenery", "LoungeBarPanel", 58.45, 58.6, 0.7, 3.2, z + 0.2, z + 1.8, WOOD, MAT.Wood) end
		bx("Scenery", "LoungeBarKick", 58.5, 58.6, 0, 0.5, 0, 16, "2f2a26")
		bx("Shell", "LoungeBarTop", 58.0, 60.9, 3.6, 3.85, -0.3, 16.3, STONE, MB)
		pt("Scenery", "BarFootRail", CFrame.new(58.2, 1.0, 8) * CFrame.Angles(0, math.pi / 2, 0), Vector3.new(14.8, 0.26, 0.26), BRASS, nil, { shape = Enum.PartType.Cylinder }) -- (bracket to bracket)
		for _, z in { 0.6, 5.5, 10.5, 15.4 } do bx("Scenery", "BarRailBracket", 58.2, 58.45, 0.86, 1.14, z - 0.1, z + 0.1, BRASS) end
		for _, z in { 1.6, 4.2, 6.8, 9.4, 12.0, 14.6 } do stool(56.7, z, -90, HX) end -- (round 2: the rail ran through the stools' rings)
		-- the back-bar on the E wall: a cabinet, a stone worktop, a smoked mirror, two softly lit shelves of ceramic vases and
		-- turned brass urns in three bays, a crown, an end pilaster to the golf door's jamb
		bx("Shell", "BackBarBase", 64.4, X1, 0, 3.4, -1.4, 18.6, WOOD2, MAT.Wood)
		for z = -1.2, 16.4, 2.2 do bx("Scenery", "BackBarDoor", 64.28, 64.4, 0.5, 3.0, z + 0.15, z + 2.05, WOOD, MAT.Wood) end
		bx("Shell", "BackBarTop", 64.2, X1, 3.4, 3.6, -1.4, 18.6, STONE, MB)
		local mir = bx("Scenery", "BackBarMirror", 65.75, 65.9, 3.6, 10.2, -1.0, 18.2, "4a5052", MAT.Glass)
		mir.Reflectance = 0.2
		for _, z in { -1.4, 5.0, 11.8, 18.2 } do bx("Scenery", "BackBarUpright", 64.7, X1 - 0.02, 3.6, 10.2, z, z + 0.4, WOOD2, MAT.Wood) end
		bx("Scenery", "BackBarPilaster", 64.4, X1, 0, 11.0, 18.6, DOOR_E[1], WOOD2, MAT.Wood) -- (round 1: a bare strip of wall by the golf door)
		local BOT = { "c9bda6", "5c6b62", "8a7a68", "a2643f" } -- (the vases' glazes: cream, sage, clay, one terracotta)
		for si, y in { 5.6, 7.8 } do
			bx("Scenery", "BackBarShelf", 64.9, 65.75, y - 0.2, y, -1.0, 18.2, WOOD, MAT.Wood)
			local strip = bx("Scenery", "BackBarStrip", 65.0, 65.6, y - 0.26, y - 0.2, -0.9, 18.1, "e8c08a", MAT.Neon, { ghost = true, noshadow = true, tr = 0.55 })
			K.light(strip, 6, 0.3, "ffd29a", { kind = "SurfaceLight", face = Enum.NormalId.Bottom, angle = 120 })
			for bi, bay in { { -1.0, 5.0 }, { 5.4, 11.8 }, { 12.2, 18.2 } } do
				for k = 1, 6 do
					local z = bay[1] + (bay[2] - bay[1]) * k / 7
					local which = (k + bi + si) % 6
					if which == 2 or which == 5 then -- (a turned urn: a foot, a body, a lid; two sizes)
						local big = which == 2
						cy("Scenery", "UrnFoot", 65.3, y, y + 0.15, z, 0.6, BRASS)
						cy("Scenery", "Urn", 65.3, y + 0.15, y + (if big then 1.05 else 0.8), z, if big then 0.85 else 0.7, BRASS)
						cy("Scenery", "UrnLid", 65.3, y + (if big then 1.05 else 0.8), y + (if big then 1.2 else 0.93), z, 0.5, BRASS)
					else
						vase(65.3, y, z, BOT[(k + bi) % 4 + 1], 0.85 + ((k + si) % 3) * 0.12)
					end
				end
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
			glow(59.6, 7.6, z, 10, 0.6, "ffd29a")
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
		scene(bx("Scenery", "Painting", 36.7, 43.3, 7.3, 11.4, 28.3, 28.4, "6f7a68"), { "4d5a66", "8f8068", "c4a477", "efd3a0", "5e6352", "3e4436" }, 0.35, Enum.NormalId.Front)
		for _, x in { 32.6, 47.4 } do put("ht_sconce", x, 7.2, Z1, 180); glow(x, 7.4, Z1 - 1.2, 12, 0.5, "ffd29a") end
		-- by the fire: a rug, a sofa facing it, a low table, two armchairs turned in, all in one cognac leather
		bx("Scenery", "FiresideRug", 33.4, 46.6, -0.05, 0.07, 19.2, 26.9, "6e5a4c", CP)
		local LEATHER = { ["4d6a58"] = OXBLOOD, ["5d7a67"] = "5a332a", ["5b4434"] = "2e211a" }
		local sofa = put({ "lg_chesterfield", "ht_sofa" }, 40, 0, 21.2, 0, { solid = true })
		paint(sofa, LEATHER, true)
		kitSeats(sofa, 40, 21.2, 0, SOFA3)
		put({ "rk_coffeetable", "ht_table" }, 40, 0, 24.6, 0, { solid = true })
		for _, p in { { 35.3, 24.2, 70 }, { 44.7, 24.2, -70 } } do
			local ch = put({ "lg_wingchair", "ht_armchair" }, p[1], 0, p[2], p[3], { solid = true })
			paint(ch, LEATHER, true)
			kitSeats(ch, p[1], p[2], p[3], CHAIR1)
		end
		-- a palm between the booths and the bar
		if put("ht_palm", 53.3, 0, 2.2) then cy("Shell", "PalmPot", 53.3, 0, 2.3, 2.2, 3.2, STONE, nil, { tr = 1, noshadow = true }) end
		-- the games: the board table under the W chandelier, the arm table out in the floor between the fireside and the bar
		-- (round 2: it crowded the stools; the floor there was dead), the cabinets and the code panel on the S wall's east
		-- half (round 1: the cabinets east, clear of the fireside chairs); under the E chandelier a pair of club chairs
		-- round a low side table by the bar
		-- (round 3: the club chairs pinned the bar's stools, the arm table's stools touched the sofa's back) the pair faces
		-- N-S, clear of the stools; the arm table turned, its seats E-W, out of the fireside and the cabinets' room
		tableAt(37.6, 11.8, "board"); tableAt(53.6, 20.4, "arm", 90) -- (round 4: its W stool by the fireside chair)
		cy("Shell", "SideTable", 49.8, 0, 2.2, 11.2, 1.6, WOOD2, MAT.Wood)
		cy("Scenery", "SideTableTop", 49.8, 2.2, 2.35, 11.2, 2.2, STONE, MB)
		for _, p in { { 49.8, 8.4, 0 }, { 49.8, 14.0, 180 } } do
			local ch = put({ "lg_wingchair", "ht_armchair" }, p[1], 0, p[2], p[3], { solid = true })
			paint(ch, LEATHER, true)
			kitSeats(ch, p[1], p[2], p[3], CHAIR1)
		end
		arcadeAt(54.4, 28.05); arcadeAt(58.8, 28.05) -- (0.45 further out than on bare plaster: the wainscot)
		codeAt(50.4, Z1, 0)
		glow(56.6, 9.5, 25.6, 14, 0.5, "ffe2b8")
		-- downlights in the soffits: by the palm, over the back-bar's walk
		downlight(52.0, 11, 2.2, { bright = 0.45, range = 12 })
		for _, z in { 2.5, 8.5, 14.5 } do downlight(62.4, 11, z, { bright = 0.45, range = 12 }) end

	-- ================================================================================================== B: THE GAMES ROOM
	elseif v == "B" then
		local OAK, DARK, PANEL, CEIL, FLOOR, AMBER, WOOD2 = "9a7b58", "2b2d33", "77736d", "2a2c31", "4d5058", "d9772f", "4f3a2c" -- (round 2: the fabric panels read black, the line yellow; round 3: brown and dim: warm grey)
		local CHAR = { metal = DARK, brass = "6a6e77", seat = "5d6470", paint = { ["4d6a58"] = "4a4d55", a89466 = "6a6e77", ["5b4434"] = DARK } }
		bx("Shell", "Floor", X0, X1 + 2, -1, 0, Z0 - 2, Z1 + 2, FLOOR, CP)
		-- the walls: oak slats to 4.4 over a dark backing, one amber line above them, matte acoustic panels to 12.2 in bays
		-- of two between oak fins, a wash light over each bay, a dark cornice band; the media wall's stretch of the S wall is
		-- its own; the E wall clad by the golf door too, bare only where the code panel hangs
		local SPANS = { N = { { X0, X1 } }, S = { { 47.2, X1 } }, W = runs("W", 0.5), E = { { Z0 + 0.5, 10.6 }, { 14.6, DOOR_E[1] } } }
		-- (round 2: the golf bay's plaster) oak over the door's head behind the sign, and on the return S of it
		lining("E", "GolfBayPanel", DOOR_E[1], DOOR_E[2], 10.8, 13.95, 0, 0.2, OAK, MAT.Wood)
		lining("E", "GolfBayPanel", 10.6, 14.6, 0, 12.8, 0, 0.1, OAK, MAT.Wood) -- (round 3: the pier by the code panel bare)
		lining("E", "GolfBayPanel", DOOR_E[2], Z1, 0, 12.8, 0, 0.3, OAK, MAT.Wood)
		for f, rr in SPANS do
			for _, r in rr do
				if r[2] - r[1] > 0.8 then
					slats(f, r[1], r[2], 0, 4.4, 0.6, 0.34, 0.06, 0.4, OAK, DARK, MAT.Wood)
					lining(f, "AccentLine", r[1], r[2], 4.45, 4.55, 0, 0.12, AMBER, MAT.Neon, { ghost = true, noshadow = true, tr = 0.45 })
					lining(f, "LedgeCap", r[1], r[2], 4.4, 4.45, 0, 0.5, DARK)
					local np = math.max(1, math.floor((r[2] - r[1]) / 4.2 + 0.5))
					local pw = (r[2] - r[1]) / np
					for i = 0, np - 1 do lining(f, "AcousticPanel", r[1] + i * pw + 0.15, r[1] + (i + 1) * pw - 0.15, 5.0, 12.2, 0, 0.22, PANEL, SMOOTH) end
					for i = 0, np, 2 do
						local s = r[1] + i * pw
						lining(f, "Fin", math.max(r[1], s - 0.25), math.min(r[2], s + 0.25), 4.55, 12.8, 0, 0.58, OAK, MAT.Wood)
					end
					for i = 0, np - 1, 2 do -- (round 3: the bays dark: a washer tipped toward the wall from each bay's head)
						local x, z = onFace(f, r[1] + (i + math.min(2, np - i) / 2) * pw, 2.0)
						local tip = math.rad(35)
						local rot = if f == "N" then CFrame.Angles(tip, 0, 0) elseif f == "S" then CFrame.Angles(-tip, 0, 0) elseif f == "E" then CFrame.Angles(0, 0, tip) else CFrame.Angles(0, 0, -tip)
						local w = pt("Scenery", "WallWasher", CFrame.new(x, 12.2, z) * rot, Vector3.new(0.4, 0.2, 0.4), "ffd9a8", nil, { ghost = true, tr = 1, noshadow = true })
						K.light(w, 16, 2.0, "ffd9a8", { kind = "SpotLight", face = Enum.NormalId.Bottom, angle = 85 }) -- (round 4: the wainscot still dark: brighter, wider)
					end
					lining(f, "Cornice", r[1], r[2], 12.8, H, 0, 0.5, DARK)
				end
			end
		end
		-- overhead: oak baffles E-W every 2 over a dark ceiling, stopping short of the E wall (round 1: they hung across the
		-- SLAP GOLF sign); two linear lights hung between them
		ceiling(X0, X1, Z0, Z1, CEIL)
		for z = 0, 28, 2 do bx("Scenery", "Baffle", X0, 62.0, 12.0, H, z - 0.15, z + 0.15, OAK, MAT.Wood, { ghost = true }) end
		for _, z in { 13, 23 } do -- (round 2: cold tubes blooming: warm, dimmer, up between the baffles)
			bx("Scenery", "LinearHousing", 32.8, 59.2, 12.5, 12.75, z - 0.3, z + 0.3, "1e2024", nil, { ghost = true })
			bx("Scenery", "LinearLight", 33.0, 59.0, 12.4, 12.5, z - 0.14, z + 0.14, "ffd7aa", MAT.Neon, { ghost = true, noshadow = true, tr = 0.45 })
			for _, x in { 34.0, 58.0 } do cy("Scenery", "LinearHanger", x, 12.75, H, z, 0.08, "1e2024", nil, { ghost = true }) end
			for _, x in { 38, 47, 56 } do glow(x, 12.0, z, 18, 0.4, "ffd9b0") end
		end
		-- the pool table, out in the room (round 1: 2 off the cue rack's wall, no room for a shot), its long lamp hung from
		-- the baffle over it, a rack of balls, a cue on the cloth; the cue rack and a stand-up ledge on the N wall
		local pool = put({ "lg_pooltable", "ph_pooltable" }, 41, 0, 8.0, 0, { solid = true })
		if not pool then stand.pooltable = true end
		local lamp = put("lg_poollamp", 41, 12, 8.0, 0) -- (it hangs from its origin, its rods 4 long: the baffle's underside at 12)
		if lamp then
			paint(lamp, { ffe2b8 = "9a8263", a89466 = "24382d", ["4d6a58"] = "1c1d21" }, true) -- (round 2: a blown-out lens under a grey hood; round 3: dimmer)
		else
			stand.poollamp = true
			bx("Scenery", "PoolLampShade", 37.5, 44.5, 7.1, 7.7, 7.3, 8.7, DARK)
			bx("Scenery", "PoolLampLens", 37.7, 44.3, 7.04, 7.1, 7.45, 8.55, "f2cf9a", MAT.Neon, { ghost = true, noshadow = true })
			for _, x in { 38.2, 43.8 } do pt("Scenery", "PoolLampRod", CFrame.new(x, 9.85, 8.0) * CFrame.Angles(0, 0, math.pi / 2), Vector3.new(4.3, 0.12, 0.12), DARK, nil, { shape = Enum.PartType.Cylinder }) end
		end
		for _, x in { 38.4, 43.6 } do glow(x, 6.8, 8.0, 14, 0.65, "ffe2b8", { kind = "SpotLight", face = Enum.NormalId.Bottom, angle = 70 }) end
		if pool then -- (the balls on the cloth: its height from the table itself)
			local W = K.S.site * F0
			local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = { pool }
			local cq = {}
			for _, d in pool:GetDescendants() do if d:IsA("BasePart") then cq[d] = d.CanQuery; d.CanQuery = true end end
			local hit = workspace:Raycast(W * Vector3.new(41, 8, 8.0), W:VectorToWorldSpace(Vector3.new(0, -10, 0)), rp)
			for d, q in cq do d.CanQuery = q end
			if hit then
				local cloth = W:PointToObjectSpace(hit.Position).Y
				local BALL = { "e8dcc0", "a63a2c", "2f4a6b", "c48a2c", "3d5f45", "6b3d5e", "b8622f", "1f1f22", "8a2f2f", "d9b54a" }
				local n = 0
				for row = 0, 3 do
					for j = 0, row do
						n += 1
						K.ball(F0, "Scenery", "PoolBall", 43.0 + row * 0.32, cloth + 0.18, 8.0 + (j - row / 2) * 0.37, 0.36, BALL[n], nil, { ghost = true })
						made += 1
					end
				end
				K.ball(F0, "Scenery", "PoolBall", 38.4, cloth + 0.18, 8.0, 0.36, "f2efe6", nil, { ghost = true })
				pt("Scenery", "PoolCue", CFrame.new(40.0, cloth + 0.07, 9.4) * CFrame.Angles(0, math.rad(10), 0), Vector3.new(4.6, 0.12, 0.12), "c9a77c", nil, { ghost = true, shape = Enum.PartType.Cylinder })
				made += 1
			end
		end
		bx("Scenery", "CueRack", 38.4, 43.6, 2.4, 7.6, Z0 + 0.45, Z0 + 0.6, WOOD2, MAT.Wood)
		for i = 0, 5 do pt("Scenery", "Cue", CFrame.new(39.0 + i * 0.85, 5.0, Z0 + 0.75) * CFrame.Angles(0, 0, math.pi / 2), Vector3.new(4.6, 0.13, 0.13), if i % 2 == 0 then "c9a77c" else "8a6e55", nil, { shape = Enum.PartType.Cylinder }) end
		bx("Scenery", "CueRackShelf", 38.4, 43.6, 2.4, 2.6, Z0 + 0.6, Z0 + 1.1, WOOD2, MAT.Wood)
		bx("Shell", "Ledge", X0 + 0.5, 35.6, 3.4, 3.6, Z0 + 0.5, Z0 + 1.6, OAK, MAT.Wood)
		for _, x in { 31.6, 34.2 } do stool(x, Z0 + 2.4, 0, CHAR) end
		-- the game tables where the bar was (NE), their rugs apart (round 1: they overlapped)
		tableAt(55, 3.8, "board"); tableAt(55, 15.0, "arm")
		for _, z in { 3.8, 15.0 } do glow(55, 11.2, z, 16, 0.7, "fff1d6", { kind = "SpotLight", face = Enum.NormalId.Bottom, angle = 80 }) end
		-- the jukebox on the E wall by them, the code panel on the E wall too
		local jb = put("lg_jukebox", 64.4, 0, 7.0, -90, { solid = true }) -- (its back 0.1 off the slats)
		if jb then
			paint(jb, { ff6a3d = AMBER }, false)
		else
			stand.jukebox = true
			bx("Shell", "JukeBody", 63.3, 65.5, 0, 4.6, 5.4, 8.6, WOOD2, MAT.Wood)
			pt("Shell", "JukeArch", CFrame.new(64.4, 4.6, 7.0), Vector3.new(2.2, 3.2, 3.2), WOOD2, MAT.Wood, { shape = Enum.PartType.Cylinder })
			bx("Scenery", "JukeGlow", 63.22, 63.3, 1.3, 4.3, 5.9, 8.1, AMBER, MAT.Neon, { ghost = true, noshadow = true, tr = 0.25 })
			bx("Scenery", "JukeGrille", 63.24, 63.3, 0.4, 1.1, 5.9, 8.1, DARK)
		end
		glow(62.2, 3.0, 7.0, 10, 0.5, AMBER)
		codeAt(X1, 12.6, 90)
		-- (round 3: a run of identical empty bays) framed prints in the N wall's first and third bays and the W wall's
		-- north bay, standing off the panels
		-- (round 4: four sun-over-horizon pictures read as one stock image) a grey sea, ochre dunes, a pine ridge; no sun
		picture("N", 30.6, 37.4, 6.4, 10.4, "1e2024", { "9fb0b8", "b9c4c6", "d7dcd8", nil, "4f6470", "33464f" }, nil, nil, 0.24)
		picture("N", 46.6, 53.4, 6.4, 10.4, "1e2024", { "d9b98a", "e3c79a", "efdcb6", nil, "c08a4e", "a06a36" }, nil, nil, 0.24)
		picture("W", -0.6, 6.0, 6.4, 10.4, "1e2024", { "8a9a96", "a9b4ae", "c9cfc8", nil, "3e5440", "26382a" }, nil, nil, 0.24)
		-- the media wall (S, x 31..47): a low console, a big framed screen showing a dusk sea, speakers either side; sofas
		-- in cognac leather facing it
		bx("Shell", "MediaConsole", 33.8, 44.4, 0, 2.0, 28.2, Z1 - 0.05, OAK, MAT.Wood)
		for _, x in { 34.0, 37.5, 41.0 } do bx("Scenery", "MediaDoor", x, x + 3.2, 0.3, 1.8, 28.1, 28.2, DARK) end
		slats("S", X0, 47.2, 2.0, 12.2, 0.6, 0.34, 0.06, 0.3, OAK, DARK, MAT.Wood)
		bx("Scenery", "ScreenBezel", 34.0, 44.2, 3.6, 10.2, 29.0, 29.6, "15181d")
		local scr = bx("Scenery", "MediaScreen", 34.3, 43.9, 3.9, 9.9, 28.95, 29.0, "28324a", SMOOTH)
		do
			local g = Instance.new("SurfaceGui"); g.Face = Enum.NormalId.Front; g.LightInfluence = 0; g.Brightness = 1.1
			g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud; g.PixelsPerStud = 12
			local function frame(parent, pos, size, hex, round)
				local f = Instance.new("Frame"); f.BorderSizePixel = 0; f.Position = pos; f.Size = size; f.BackgroundColor3 = Color3.fromHex(hex); f.Parent = parent
				if round then local u = Instance.new("UICorner"); u.CornerRadius = UDim.new(0.5, 0); u.Parent = f end
				return f
			end
			local function grad(f, a, b, mid) local u = Instance.new("UIGradient"); u.Rotation = 90; u.Color = if mid then ColorSequence.new({ ColorSequenceKeypoint.new(0, Color3.fromHex(a)), ColorSequenceKeypoint.new(0.6, Color3.fromHex(mid)), ColorSequenceKeypoint.new(1, Color3.fromHex(b)) }) else ColorSequence.new(Color3.fromHex(a), Color3.fromHex(b)); u.Parent = f end
			local sky = frame(g, UDim2.fromScale(0, 0), UDim2.fromScale(1, 1), "ffffff")
			grad(sky, "2f3a5c", "e8a060", "b86e4a")
			local sun = frame(sky, UDim2.fromScale(0.62, 0.64), UDim2.fromScale(0.3, 0.3), "f6d29a", true)
			sun.AnchorPoint = Vector2.new(0.5, 0.5); sun.SizeConstraint = Enum.SizeConstraint.RelativeYY
			local sea = frame(sky, UDim2.fromScale(0, 0.68), UDim2.fromScale(1, 0.32), "ffffff")
			sea.ZIndex = 3
			grad(sea, "4a4560", "1e2236")
			g.Parent = scr
		end
		for _, x in { 32.0, 46.2 } do -- (its pivot is its middle: stood up off the floor; round 1: its magenta strip off, round 2: unlit)
			local sp = put({ "bc_speaker" }, x, 2.9, 28.1, 180)
			if sp then for _, d in sp:GetDescendants() do if d:IsA("BasePart") and d.Material == Enum.Material.Neon then d.Material = SMOOTH; d.Color = Color3.fromHex("26282e") end end end
			paint(sp, nil, true)
		end
		bx("Scenery", "MediaRug", 32.6, 46.4, -0.03, 0.05, 18.8, 27.2, "2c2e33", CP)
		for _, x in { 35.6, 43.0 } do -- (round 2: cognac made the room one orange: charcoal against the oak)
			local s = put("ht_sofa", x, 0, 20.4, 0, { solid = true })
			paint(s, { ["4d6a58"] = "36373c", ["5d7a67"] = "45464c", ["5b4434"] = DARK }, true)
			kitSeats(s, x, 20.4, 0, SOFA3)
		end
		paint(put({ "rk_coffeetable", "ht_table" }, 39.3, 0, 24.2, 0, { solid = true }), { a48f6c = "3b2a22" }, true)
		glow(39.3, 9.0, 23.5, 14, 0.35, "ffe6c8")
		-- the arcade: two cabinets on the S wall's east half, the golf door's way clear
		arcadeAt(51.6, 28.1); arcadeAt(56.0, 28.1) -- (0.4 out: the slats)
		glow(53.8, 9.0, 25.5, 14, 0.45, "fff1d6")

	-- ================================================================================================== C: THE PIT
	elseif v == "C" then
		local PLAST, OAK, STONE, STONE2, DARK, ACC, FAB, BACKF, CEIL, FLOOR = "c8c1b5", "c9a77c", "d3cabb", "bfb4a0", "2b2d33", "d9773f", "9a8f82", "8d8276", "e8e3da", "cbbfa9"
		-- the floor with the pit in it (x 38..54, z 4..16, its floor at -2): four slabs 3 thick round it (their inner
		-- faces are the pit's walls) and the pit's floor
		bx("Shell", "Floor", X0, X1 + 2, -3, 0, Z0 - 2, 4, FLOOR, LIME)
		bx("Shell", "Floor", X0, X1 + 2, -3, 0, 16, Z1 + 2, FLOOR, LIME)
		bx("Shell", "Floor", X0, 38, -3, 0, 4, 16, FLOOR, LIME)
		bx("Shell", "Floor", 54, X1 + 2, -3, 0, 4, 16, FLOOR, LIME)
		bx("Shell", "PitFloor", 38, 54, -3, -2, 4, 16, "b7ab95", LIME)
		for x = 34, 62, 8 do bx("Scenery", "FloorJoint", x - 0.06, x + 0.06, 0, 0.02, Z0, 4, "b3a892") end
		bx("Scenery", "PitEdge", 37.85, 54.15, -0.02, 0.06, 3.85, 4.15, OAK, MAT.Wood) -- (the steps' nosing line)
		-- the N side: two broad steps down, honed stone (round 1: the rough stone read as a cave), each riser a shade
		-- darker than its tread
		for i, s in { { -2, -0.67, 4, 5.4 }, { -2, -1.33, 5.4, 6.8 } } do
			bx("Shell", "PitStep", 38, 54, s[1], s[2] - 0.12, s[3], s[4], STONE2, SMOOTH)
			bx("Shell", "PitTread", 38, 54, s[2] - 0.12, s[2], s[3], s[4] + (if i == 1 then 0 else 0.05), FLOOR, SMOOTH)
		end
		-- the seating (round 1: hard ledges; round 2: loose boxes like crates): one continuous upholstered U. An oak plinth;
		-- the seat cushion one piece a side with a rounded front (a roll along its nose, a ball at the inner corners); solid
		-- backs against the pit's walls under an oak cap that runs round the rim, an oak curb outside; big soft throw
		-- cushions in the one accent. S runs x 38..54 (its back the whole S wall), W and E z 6.8..15.25
		local SY0, SY1 = -1.4, -0.35 -- (the cushions' underside and top: the sitter's height)
		local R = (SY1 - SY0) / 2 -- (the nose's radius)
		local YM = (SY0 + SY1) / 2
		local function roll(name, a: Vector3, b: Vector3) K.rod(F0, "Shell", name, a, b, SY1 - SY0, FAB, SMOOTH); made += 1 end
		bx("Shell", "PitSeatBase", 38, 54, -2, SY0, 13.2, 16, OAK, MAT.Wood)
		bx("Shell", "PitSeatBase", 38, 40.8, -2, SY0, 6.8, 13.2, OAK, MAT.Wood)
		bx("Shell", "PitSeatBase", 51.2, 54, -2, SY0, 6.8, 13.2, OAK, MAT.Wood)
		local WI, EI, SI = 40.8 - R, 51.2 + R, 13.25 + R -- (the noses' axes)
		bx("Shell", "PitCushion", 38.75, WI, SY0, SY1, 6.8, 15.25, FAB, SMOOTH) -- (W, with the SW corner)
		bx("Shell", "PitCushion", EI, 53.25, SY0, SY1, 6.8, 15.25, FAB, SMOOTH) -- (E, with the SE corner)
		bx("Shell", "PitCushion", WI, EI, SY0, SY1, SI, 15.25, FAB, SMOOTH) -- (S, between them)
		roll("PitCushionNose", Vector3.new(WI, YM, 6.8), Vector3.new(WI, YM, SI))
		roll("PitCushionNose", Vector3.new(EI, YM, 6.8), Vector3.new(EI, YM, SI))
		roll("PitCushionNose", Vector3.new(WI, YM, SI), Vector3.new(EI, YM, SI))
		for _, x in { WI, EI } do K.ball(F0, "Shell", "PitCushionCorner", x, YM, SI, SY1 - SY0, FAB, SMOOTH); made += 1 end
		local BT = 0.55 -- (the backs' top, under the cap)
		bx("Shell", "PitBack", 38, 54, SY0, BT, 15.25, 16, BACKF, SMOOTH)
		bx("Shell", "PitBack", 38, 38.75, SY0, BT - 0.02, 6.8, 15.25, BACKF, SMOOTH)
		bx("Shell", "PitBack", 53.25, 54, SY0, BT - 0.02, 6.8, 15.25, BACKF, SMOOTH)
		for _, e in { { 37.9, 54.1, 15.18, 16.1 }, { 37.9, 38.82, 6.75, 15.18 }, { 53.18, 54.1, 6.75, 15.18 } } do
			bx("Scenery", "PitCap", e[1], e[2], BT, BT + 0.2, e[3], e[4], OAK, MAT.Wood)
		end
		for _, e in { { 37.9, 54.1, 15.98, 16.1 }, { 37.9, 38.02, 6.75, 15.98 }, { 53.98, 54.1, 6.75, 15.98 } } do
			bx("Scenery", "PitCurb", e[1], e[2], 0, BT, e[3], e[4], OAK, MAT.Wood)
		end
		-- the pit's walls by the steps and over the top step: honed (round 2: rough stone showing there)
		bx("Scenery", "PitWallSkin", 38, 54, -0.67, 0, 4.0, 4.05, STONE2, SMOOTH)
		for _, x in { 38.0, 53.95 } do bx("Scenery", "PitWallSkin", x, x + 0.05, -2, 0, 4.0, 6.8, STONE2, SMOOTH) end
		bx("Scenery", "PitRug", 42.2, 49.8, -2, -1.94, 7.4, 12.6, "a8977c", SMOOTH)
		-- throw cushions, the one accent (round 2: bricks; round 3: glossy eggs, one above the back): square, matte, each
		-- sitting on the seat with its foot on the cushion and leaning on the back; yaw so it leans to its wall
		-- (round 4: the fabric texture turned them dark brown wafers, and their tops stood over the backs) matte orange,
		-- smaller, their feet on the seat, their tops under the cap
		for _, p in { { 41.6, 14.85, 0, -6 }, { 47.6, 14.85, 0, 8 }, { 39.3, 8.9, -90, -6 }, { 52.7, 11.4, 90, 6 } } do
			local lean = math.rad(16)
			local c = CFrame.new(p[1], SY1, p[2]) * CFrame.Angles(0, math.rad(p[3] + p[4]), 0) * CFrame.Angles(lean, 0, 0) * CFrame.new(0, 0.5, 0)
			pt("Scenery", "Pillow", c, Vector3.new(1.25, 1.0, 0.36), ACC, SMOOTH)
			pt("Scenery", "PillowPuff", c, Vector3.new(1.1, 0.86, 0.46), ACC, SMOOTH) -- (a softer middle, a little fuller)
		end
		for _, x in { 40.6, 44.2, 47.8, 51.4 } do seat(x, SY1, 14.2, 0) end
		for _, z in { 8.4, 11.6 } do seat(39.8, SY1, z, -90); seat(52.2, SY1, z, 90) end
		cy("Shell", "PitDrum", 46, -1.94, -0.95, 10, 4.2, STONE, SMOOTH)
		cy("Scenery", "PitDrumTop", 46, -0.95, -0.85, 10, 4.4, "e3d9c7", MB)
		-- (round 1: a black puck; round 2: a pale tier; round 3: a coaster) a bronze bowl on a foot, a rim, stones in it
		cy("Scenery", "BowlFoot", 46, -0.85, -0.7, 10, 0.9, "5a4834", Enum.Material.Metal)
		cy("Scenery", "Bowl", 46, -0.7, -0.25, 10, 1.9, "6f5a40", Enum.Material.Metal)
		cy("Scenery", "BowlInner", 46, -0.3, -0.24, 10, 1.6, "2e2620", SMOOTH)
		for i, q in { { -0.35, -0.15 }, { 0.3, -0.25 }, { 0.05, 0.35 } } do K.ball(F0, "Scenery", "BowlStone", 46 + q[1], -0.12, 10 + q[2], 0.5 - i * 0.05, "d8cfbf", SMOOTH); made += 1 end
		-- the ceiling: low (11.4) all round, a lit recess over the pit to 14, its edge a lip with a warm strip behind it
		local RX0, RX1, RZ0, RZ1 = 36.5, 55.5, 2.5, 17.5
		-- (round 2: the SLAP GOLF sign was in the soffit; round 3: a step close to the door still hid it) the S band's east
		-- end, by the golf door, at 13.3: the sign shows from the whole room
		soffit(X0, X1, Z0, RZ0, 11.4, CEIL); soffit(X0, RX1, RZ1, Z1, 11.4, CEIL)
		soffit(RX1, X1, RZ1, Z1, 13.3, CEIL)
		bx("Scenery", "SoffitStep", RX1, RX1 + 0.15, 11.4, 13.3, RZ1, Z1, CEIL, SMOOTH, { ghost = true })
		bx("Scenery", "SoffitStep", RX1 + 0.15, X1, 11.4, 13.3, RZ1, RZ1 + 0.15, CEIL, SMOOTH, { ghost = true })
		for _, e in { { "E", RZ1, DOOR_E[1], 11.4 }, { "E", DOOR_E[1], DOOR_E[2], 10.8 }, { "E", DOOR_E[2], Z1, 11.4 }, { "S", RX1, X1, 11.4 } } do
			lining(e[1], "WallSkin", e[2], e[3], e[4], 13.3, 0, 0.04, "d8cebf", SMOOTH)
		end
		soffit(X0, RX0, RZ0, RZ1, 11.4, CEIL); soffit(RX1, X1, RZ0, RZ1, 11.4, CEIL)
		ceiling(RX0, RX1, RZ0, RZ1, CEIL)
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
				pt("Scenery", "RingSeg", CFrame.new(46 + math.cos(a) * 4, 9.1, 10 + math.sin(a) * 4) * CFrame.Angles(0, -a, 0), Vector3.new(0.5, 0.35, 1.08), DARK)
				pt("Scenery", "RingGlow", CFrame.new(46 + math.cos(a) * 4, 8.9, 10 + math.sin(a) * 4) * CFrame.Angles(0, -a, 0), Vector3.new(0.36, 0.06, 1.08), "ffe2b8", MAT.Neon, { ghost = true, noshadow = true })
			end
			for i = 0, 2 do
				local a = i * 2 * math.pi / 3
				pt("Scenery", "RingRod", CFrame.new(46 + math.cos(a) * 4, 11.6, 10 + math.sin(a) * 4) * CFrame.Angles(0, 0, math.pi / 2), Vector3.new(4.8, 0.08, 0.08), DARK, nil, { shape = Enum.PartType.Cylinder })
			end
		else
			paint(ring, { a89466 = "6f6250" }, false)
		end
		for _, p in { { 42, 7 }, { 50, 7 }, { 46, 13 } } do glow(p[1], 8.2, p[2], 14, 0.55, "ffe2b8") end
		glow(46, 13.2, 10, 24, 0.5, "ffe2b8")
		-- the N wall: a stone wall to the soffit with a linear fire in it, a long oak bench before it; oak slats each side
		bx("Shell", "FireWall", 40, 41.5, 0, 11.4, Z0, Z0 + 1.0, STONE, SMOOTH)
		bx("Shell", "FireWall", 50.5, 52, 0, 11.4, Z0, Z0 + 1.0, STONE, SMOOTH)
		bx("Shell", "FireWall", 41.5, 50.5, 0, 1.8, Z0, Z0 + 1.0, STONE, SMOOTH)
		bx("Shell", "FireWall", 41.5, 50.5, 3.4, 11.4, Z0, Z0 + 1.0, STONE, SMOOTH)
		for _, y in { 4.6, 7.2, 9.8 } do bx("Scenery", "FireWallJoint", 40.0, 52.0, y - 0.05, y + 0.05, Z0 + 1.0, Z0 + 1.03, STONE2) end
		bx("Scenery", "FireSlotBack", 41.5, 50.5, 1.8, 3.4, Z0, Z0 + 0.2, "1c1a18")
		bx("Scenery", "FireSlotBed", 41.6, 50.4, 1.8, 1.95, Z0 + 0.2, Z0 + 1.0, "1c1a18")
		local strip = bx("Scenery", "FireLine", 42.0, 50.0, 1.95, 2.05, Z0 + 0.45, Z0 + 0.65, "d0602a", MAT.Neon, { ghost = true, noshadow = true, tr = 0.25 })
		flames(42.2, 49.8, 2.0, Z0 + 0.4, Z0 + 0.7, 0.95, 26) -- (round 1: the code-drawn wedges read as a bar graph)
		K.light(strip, 14, 0.9, "ff9a50")
		bx("Shell", "HearthBench", 36, 56, 0, 1.3, Z0 + 1.0, Z0 + 2.6, OAK, MAT.Wood)
		bx("Scenery", "HearthBenchShadow", 36.2, 55.8, 0, 0.25, Z0 + 1.0, Z0 + 2.45, DARK) -- (a dark recessed plinth: the bench floats)
		slats("N", X0, 40, 0, 11.4, 0.5, 0.3, 0.05, 0.3, OAK, "5b4f42", MAT.Wood)
		slats("N", 52, X1, 0, 11.4, 0.5, 0.3, 0.05, 0.3, OAK, "5b4f42", MAT.Wood)
		-- W and S walls: plaster with a slim oak skirting; S: two large canvases in oak frames, muted, one orange stroke
		-- each (round 1: flat fills in black frames read as switched-off screens); the arcade on the W
		for _, f in { "W", "S" } do for _, r in runs(f, 0.3) do if r[2] - r[1] > 0.5 then lining(f, "Skirting", r[1], r[2], 0, 0.5, 0, 0.18, OAK, MAT.Wood) end end end
		for _, r in runs("E", 0.3) do if r[2] - r[1] > 0.5 then lining("E", "Skirting", r[1], r[2], 0, 0.5, 0, 0.18, OAK, MAT.Wood) end end
		-- (round 2: the walls read charcoal stucco) a warm greige plaster skin on W, S and E up to the soffit
		for _, f in { "W", "S", "E" } do for _, r in runs(f, 0) do if r[2] - r[1] > 0.5 then lining(f, "WallSkin", r[1], r[2], 0, 11.4, 0, 0.04, "d8cebf", SMOOTH) end end end
		for i, a in { { 33.5, 41.5, "b8ab95", "9fa596" }, { 50.5, 58.5, "a9a28f", "b8ab95" } } do
			local cx = (a[1] + a[2]) / 2
			lining("S", "ArtFrame", a[1], a[2], 4.6, 10.6, 0, 0.25, OAK, MAT.Wood)
			lining("S", "Art", a[1] + 0.3, a[2] - 0.3, 4.9, 10.3, 0, 0.3, "e4ddd0", SMOOTH) -- (round 2: fabric rendered them dark)
			lining("S", "ArtBlock", a[1] + 0.3, cx + 0.6, 4.9, 7.6, 0, 0.32, a[3], SMOOTH)
			lining("S", "ArtBlock", cx - 0.4, a[2] - 0.3, 7.2, 10.3, 0, 0.31, a[4], SMOOTH)
			pt("Scenery", "ArtStroke", CFrame.new(cx + 0.3, 7.5, Z1 - 0.345) * CFrame.Angles(0, 0, math.rad(if i == 1 then 28 else -22)), Vector3.new(4.2, 0.22, 0.03), ACC, SMOOTH)
		end
		arcadeAt(31.8, 22.6, -90); arcadeAt(31.8, 27.0, -90)
		codeAt(46.2, Z1, 0)
		-- the game tables S of the pit (round 1: the board table's chairs were at the cabinets)
		tableAt(43.2, 24.2, "board"); tableAt(54.2, 24.2, "arm")
		-- the bar on the E wall (z 2..12): fluted honed stone, a warm line under its top, an onyx wall glowing through its
		-- veins behind, floating oak shelves of ceramics and books
		bx("Shell", "LoungeBarBody", 58.6, 60.6, 0.4, 3.6, 2, 12, STONE, SMOOTH)
		for z = 2.25, 11.75, 0.5 do bx("Scenery", "BarFlute", 58.45, 58.6, 0.4, 3.45, z - 0.16, z + 0.16, STONE2, SMOOTH) end
		bx("Scenery", "LoungeBarKick", 58.85, 60.6, 0, 0.4, 2.2, 11.8, DARK)
		bx("Shell", "LoungeBarTop", 58.1, 60.9, 3.6, 3.9, 1.8, 12.2, "e3d9c7", MB)
		local ul = bx("Scenery", "BarUnderGlow", 58.2, 58.35, 3.45, 3.55, 2.0, 12.0, "ffe2b8", MAT.Neon, { ghost = true, noshadow = true, tr = 0.3 })
		K.light(ul, 6, 0.4, "ffd29a", { kind = "SurfaceLight", face = Enum.NormalId.Bottom, angle = 120 })
		for _, z in { 3.5, 6.0, 8.5, 11.0 } do stool(57.0, z, -90, { metal = DARK, brass = DARK, seat = OAK, paint = { ["4d6a58"] = "3a3c40", a89466 = "6f6250", ["5b4434"] = OAK } }) end
		local onyx = bx("Scenery", "OnyxLight", 65.9, 65.95, 1.0, 9.4, 2.4, 11.6, "f2e3c8", MAT.Neon, { tr = 0.7, noshadow = true })
		bx("Scenery", "Onyx", 65.76, 65.86, 1.0, 9.4, 2.4, 11.6, "efe0c4", MAT.Marble, { tr = 0.08, noshadow = true }) -- (round 2: a mustard lightbox: cream, its veins showing)
		K.light(onyx, 14, 0.5, "ffcf8a", { kind = "SurfaceLight", face = Enum.NormalId.Left, angle = 150 })
		for _, e in { { 0.6, 1.0, 2.0, 12.0 }, { 9.4, 9.8, 2.0, 12.0 } } do bx("Scenery", "OnyxFrame", 65.6, X1 - 0.01, e[1], e[2], e[3], e[4], OAK, MAT.Wood) end
		for _, z in { 2.0, 11.6 } do bx("Scenery", "OnyxFrame", 65.6, X1 - 0.01, 1.0, 9.4, z, z + 0.4, OAK, MAT.Wood) end
		local BOT = { "d8cfbf", "5c6b62", "a2643f" } -- (ceramics: cream, sage, one terracotta)
		for si, y in { 5.0, 7.2 } do
			bx("Scenery", "FloatShelf", 64.6, 65.6, y - 0.2, y, 3.0, 11.0, OAK, MAT.Wood)
			for k = 1, 5 do
				local z = 3.0 + k * 8 / 6
				if (k + si) % 3 == 0 then -- (a pair of books)
					for _, dz in { -0.32, 0.32 } do cy("Scenery", "Book", 65.1, y, y + 0.9, z + dz, 0.25, if dz < 0 then "8a7a68" else "4e5a52", SMOOTH) end -- (a pair of bound books, upright)
				else
					vase(65.1, y, z, BOT[(k + si) % 3 + 1], 0.9 + (k % 2) * 0.3)
				end
			end
		end
		-- arc floor lamps standing on the pit's S rim behind the seat, arcing north over it (round 1: one stood behind the
		-- bar's stools, the other arced over bare floor; round 2: one stood by the lobby door)
		for _, p in { { 40.4, 17.6, 90 }, { 51.6, 17.6, 90 } } do -- (their 2.6 feet 0.3 off the pit's edge, clear of the tables' rugs)
			local fl = put("lg_floorlamp", p[1], 0, p[2], p[3], { scale = 0.75 }) -- (round 2: the domes two stools wide)
			if fl then
				paint(fl, { a89466 = "6f6250" }, false)
				-- (round 3: the shades gave no light) the lens lit, a warm spot down from it onto the seat
				for _, d in fl:GetDescendants() do
					if d:IsA("BasePart") and d.Material == Enum.Material.Neon then
						d.Color = Color3.fromHex("ffe6c0")
						K.light(d, 12, 1.4, "ffd9a8", { kind = "SpotLight", face = Enum.NormalId.Bottom, angle = 80 })
					end
				end
			else
				stand.floorlamp = true
				cy("Scenery", "LampFoot", p[1], 0, 0.25, p[2], 1.4, DARK)
				cy("Scenery", "LampPole", p[1], 0.25, 5.6, p[2], 0.2, DARK)
				cy("Scenery", "LampShade", p[1], 5.6, 6.8, p[2], 1.6, "e8e3da", nil, { tr = 0.1 })
			end
			local a = math.rad(p[3])
			glow(p[1] + math.cos(a) * 2.8, 4.2, p[2] - math.sin(a) * 2.8, 12, 0.6, "ffe2b8")
		end
		put("rk_planter", 33.0, 0, 0.8, 0, { solid = true })
		-- round downlights in the low ceiling (round 1: square panels read as an office)
		for _, p in { { 33.2, 5.0 }, { 33.2, 12.5 }, { 59.6, 4.5 }, { 59.6, 9.5 } } do downlight(p[1], 11.4, p[2]) end
		for _, p in { { 43.2, 24.2 }, { 54.2, 24.2 } } do downlight(p[1], 11.4, p[2], { bright = 0.65, angle = 80 }) end
		-- (round 2: the S, E and W walls fell dark) a row of downlights close to each, washing it
		for _, x in { 35.5, 46.2 } do downlight(x, 11.4, Z1 - 1.1, { bright = 0.75, angle = 85, range = 13 }) end
		-- (round 3: the games side cold and grey) warm downlights over its floor
		for _, p in { { 33.2, 20.0 }, { 38.0, 20.4 }, { 48.6, 20.4 } } do downlight(p[1], 11.4, p[2], { bright = 0.8, angle = 80, range = 14, hex = "ffcf94" }) end
		downlight(58.5, 13.3, Z1 - 1.1, { bright = 0.8, angle = 85, range = 15 })
		downlight(X1 - 1.1, 11.4, 15.5, { bright = 0.75, angle = 85, range = 13 })
		downlight(X1 - 1.6, 13.3, 24.0, { bright = 0.8, angle = 85, range = 15 })
		for _, z in { 4.5, 9.5 } do downlight(X1 - 1.1, 11.4, z, { bright = 0.6, angle = 85, range = 12 }) end -- (round 3: the wall behind the bar unlit)
		downlight(X0 + 1.1, 11.4, 24.8, { bright = 0.6, angle = 85, range = 12 })
	else
		return "LOUNGE: no variant " .. tostring(v)
	end

	-- the lobby door's casing on this side (the W wall, z 8.2..19.8): square jambs, plinths and a head in the room's wood
	-- (4 Dec: the kit's cream surround with its chamfered corners read as a grey wedge, and as the wrong style in here)
	local DH = LG.DOOR[v]
	for _, zz in { { DOOR_W[1], 10.0 }, { 18.0, DOOR_W[2] } } do
		bx("Scenery", "LoungeDoorJamb", X0, X0 + 0.6, 0, 10.9, zz[1], zz[2], DH, MAT.Wood)
		bx("Scenery", "LoungeDoorPlinth", X0, X0 + 0.75, 0, 0.9, zz[1] - 0.1, zz[2] + 0.1, DH, MAT.Wood)
	end
	bx("Scenery", "LoungeDoorHead", X0, X0 + 0.6, 10.0, 11.4, DOOR_W[1] - 0.2, DOOR_W[2] + 0.2, DH, MAT.Wood)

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
