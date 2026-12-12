--!strict
-- FINISHER: DEEP SPACE (11 Dec 2026; roblox/docs/FINISHERS.md). The owner's approved animatic v10 (tools/roblox/
-- deepspace_warship/deepspace_animatic10.py + deepspace_kitchen.py) played in the game: the killer on the roof of his
-- warship over a planet, the victim cooking in a kitchen on it, the ring of the ship spinning up, the beam, the planet
-- coming apart. Same shots, timing and lenses as v10 (24 fps, 429 frames): cuts and slow drifts, no zooms.
-- FinisherScene hands the scene here (Deep.has): the same calls as FinisherPro - can / warm / unwarm / ready / start /
-- step / hitNow / grade / barsIn / stop.
-- What plays what:
--   the bodies   the players' own avatars, each on one uploaded film (the v10 mocap baked onto R15 by
--                deepspace_rbx_bake.py; nothing is posed here): k = the killer (all 429 frames), v = the cook (K1-K3)
--   the lens     FinisherDeepData.cam, one per frame (deepspace_rbx_data.py), eased between frames inside a shot
--   the sets     the ship (JankfireFinisherSets.DeepSpaceShip, the uploaded v10 hull) on STAGE; the planet, the rail,
--                the beam and the burst built here; the kitchen from FinisherDeepKitchen's pieces on KITCHEN
--   the effects  v10's per-frame values (FinisherDeepData.fx): the jaws, the ring's spin and glow, the beam, the cracks,
--                the flash, the X, the shock ring, the dust, the lights
--   the two impact frames (F1 the shot, F2 the burst) two-tone, swapping every 4 frames (flash-sensitive players),
--                drawn as an overlay: silhouettes in a ViewportFrame, radiating lines, v10's X
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ContentProvider = game:GetService("ContentProvider")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local SoundService = game:GetService("SoundService")
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")

local Deep = {}
local SID = "deepspace"

local function opt(name: string): any
	local m = script.Parent and script.Parent:FindFirstChild(name)
	if not m then return nil end
	local ok, t = pcall(require, m)
	if ok then return t end
	warn("[jankfire] finisher deep: " .. name .. ": " .. tostring(t))
	return nil
end
local D: any = opt("FinisherDeepData")
local K: any = opt("FinisherDeepKitchen")
local CineKit: any = opt("CineKit")

-- ------------------------------------------------------------------ the knobs
local CFG = {
	-- the two films (uploaded KeyframeSequences, creator 2833796200). k: the killer, every frame; v: the cook, K1-K3
	anims = { k = "104400806062302" :: string?, v = "113102885104165" :: string? },
	ship = "DeepSpaceShip", -- (ReplicatedStorage.JankfireFinisherSets: the hull, pivot = the stage's origin)
	-- the ship's paint by piece role (<take>_<role>_<n>): v10's dark violet plates (hull0-3 = its four plate tones),
	-- bronze strakes and ring, warm windows, violet recess glow, dark bells round lavender engine fire
	paint = {
		hull0 = { 104, 100, 120, "SmoothPlastic" }, hull1 = { 126, 122, 142, "SmoothPlastic" },
		hull2 = { 150, 146, 166, "SmoothPlastic" }, hull3 = { 174, 170, 190, "SmoothPlastic" },
		trim = { 232, 178, 104, "Metal" }, ring = { 232, 178, 104, "Metal" },
		window = { 255, 214, 160, "Neon" }, dark = { 44, 30, 78, "Neon" },
		engine = { 50, 46, 64, "Metal" }, engine_core = { 186, 148, 255, "Neon" },
		-- (the core a dark ball - its hot edge is a glow behind it; the flat disc read as a plate, so it goes)
		core = { 16, 11, 9, "SmoothPlastic" }, disc = { 0, 0, 0, "Neon", "hide" },
	} :: { [string]: { any } },
	short = 336, -- (a round win's short version: from the shot, F1)
	barsIn = 0.4,
	-- the sounds, on v10's frames: Pro Sound Effects recordings from Roblox's licensed library (no AI, no voices, no
	-- pitch tricks). FIRE: the tank impact under a small blast; BOOM: the dirt blast and the rumble under it
	cues = {
		{ 336, "9116892160", 1.0 }, { 336, "9119236749", 0.75 },
		{ 381, "9114087096", 1.0 }, { 382, "9114206844", 0.85 },
	},
	-- v10's bed (an air vent there): PSE "Command Room Tone Deep Air Conditioning Hum 2" (34.6 s, their Spaceships set);
	-- v10's singing bowl on the eyes and the ring's lock: PSE "Bell 8 To 10 Diameter 2" (a metal bell's resonant ring-off)
	bed = { id = "9125446564", vol = 0.35 } :: { id: string, vol: number }?,
	bowl = { id = "9113415861", vol = 0.7 } :: { id: string, vol: number }?,
	-- the planet's surface (nil: the plain dark ball): a sphere mesh, its picture, the mesh's own width, a tint over the
	-- picture, a turn about the lens line (radians), and optional clouds: a picture with see-through gaps on a ball just
	-- over it, their tint and how see-through. The owner's pick (11 Dec): the Earth from tryler2's free model 5114510418
	-- (its whole-world picture and its clouds) on our own sphere; its land-only layer added nothing over that picture
	planet = {
		mesh = "102586171371390", tex = "3979253452", size = 1, tint = { 1, 1, 1.05 }, spin = 0,
		clouds = "3979174088", cloudTint = 0.8, cloudSee = 0.35,
	} :: { mesh: string, tex: string, size: number, tint: { number }?, spin: number?, clouds: string?, cloudTint: number?,
		cloudSee: number? }?,
	-- the space behind (nil: Roblox's starry default night) - six faces; with one the key is Roblox's sun (its sky box goes
	-- dark at night). The owner's pick (11 Dec): the Milky Way sky 136402262 by Hydrablox (free, Creator Store)
	sky = {
		Bk = "155441936", Dn = "155441802", Ft = "155441818", Lf = "155441777", Rt = "155441874", Up = "155441905", stars = 0,
	} :: { Bk: string, Dn: string, Ft: string, Lf: string, Rt: string, Up: string, stars: number? }?,
}

-- where it plays: far over every map (client-only parts). Stage space = the ship's own frame (studs), axes kept;
-- the kitchen a long way off on its own, near the origin for close-up precision
local STAGE = CFrame.new(0, 24000, 0)
local KITCHEN = CFrame.new(0, 9000, 0)
local FPS = 24
local K1A, K3B = 164, 251
local K2A = 195
local INK = Color3.new(0.03, 0.03, 0.04)
local PAPER = Color3.new(0.97, 0.96, 0.94)
local GLOW_IMG = "rbxassetid://107753175681578"
local RING_IMG = "rbxassetid://136567724057402"
local STREAK_IMG = "rbxassetid://127914373549121"
local DUST_IMG = "rbxassetid://123624708348895" -- (a puff, 16 frames: 4x4 of 128 px)
local FIRE_IMG = "rbxassetid://101632032329716" -- (a fireball, 16 frames: 4x4 of 256 px)

-- ------------------------------------------------------------------ small helpers
local function V(t: { number }, o: number?): Vector3
	local i = o or 0
	return Vector3.new(t[i + 1], t[i + 2], t[i + 3])
end
local function CF12(t: { number }, o: number?): CFrame
	local i = o or 0
	return CFrame.new(t[i + 1], t[i + 2], t[i + 3], t[i + 4], t[i + 5], t[i + 6], t[i + 7], t[i + 8], t[i + 9], t[i + 10], t[i + 11], t[i + 12])
end
local function R9(t: { number }): CFrame
	return CFrame.new(0, 0, 0, t[1], t[2], t[3], t[4], t[5], t[6], t[7], t[8], t[9])
end
local function lerp(a: number, b: number, t: number): number return a + (b - a) * t end
local function clamp01(x: number): number return math.clamp(x, 0, 1) end
local function smooth(x: number): number x = clamp01(x); return x * x * (3 - 2 * x) end
local function rgb(t: { number }): Color3 return Color3.fromRGB(t[1], t[2], t[3]) end

-- a value of v10's at frame f (fractional): held before its first change, eased between frames, held after
local function fx(key: string, f: number): any
	local c = D.fx[key]
	if not c then return 0 end
	if c.v0 == nil then -- (blen: from a)
		local i = math.floor(f) - c.a + 1
		if i < 1 or i > #c.v then return 0 end
		return c.v[i]
	end
	if c.step then -- (held: the last change at or before f)
		local ch = c.ch
		local lo, hi = 0, #ch
		while lo < hi do
			local mid = (lo + hi + 1) // 2
			if ch[mid][1] <= f then lo = mid else hi = mid - 1 end
		end
		return if lo == 0 then c.v0 else ch[lo][2]
	end
	if f < c.a then return c.v0 end
	local x = f - c.a
	local i = math.floor(x)
	local n = #c.v
	if i >= n - 1 then return c.v[n] end
	local a, b = c.v[i + 1], c.v[i + 2]
	if type(a) ~= "number" then return a end
	return a + (b - a) * (x - i)
end
local function fxN(key: string, f: number): number
	local v = fx(key, f)
	return if type(v) == "number" then v else 0
end

-- which shot frame f is in: name, first, last
local function shotAt(f: number): (string, number, number)
	for _, sh in D.shots do
		if f <= sh[3] then return sh[1], sh[2], sh[3] end
	end
	local sh = D.shots[#D.shots]
	return sh[1], sh[2], sh[3]
end
local function inKitchen(f: number): boolean return f >= K1A and f <= K3B end

local function part(props: { [string]: any }, parent: Instance?): Part
	local p = Instance.new("Part")
	p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.CastShadow = false
	p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
	p.Material = Enum.Material.SmoothPlastic
	for k, v in props do (p :: any)[k] = v end
	if parent then p.Parent = parent end
	return p
end
-- a camera-facing glow (the approved sprites), its size in studs
local function glowBoard(parent: Instance, img: string, size: number, col: Color3, bright: number?): (BillboardGui, ImageLabel)
	local a = if parent:IsA("Attachment") then parent else nil
	local bb = Instance.new("BillboardGui")
	bb.Size = UDim2.fromScale(size, size)
	bb.LightInfluence = 0
	bb.Brightness = bright or 1
	bb.AlwaysOnTop = false
	bb.ResetOnSpawn = false
	bb.MaxDistance = math.huge
	local im = Instance.new("ImageLabel")
	im.BackgroundTransparency = 1
	im.Size = UDim2.fromScale(1, 1)
	im.Image = img
	im.ImageColor3 = col
	im.Parent = bb
	if a then bb.Adornee = a end
	bb.Parent = parent
	return bb, im
end

-- (a film's id; in Studio a test may lend the killer's film - workspace attribute DeepFilmK - until it's uploaded)
local function film(who: string): string?
	local id = (CFG.anims :: any)[who]
	if id then return id end
	if RunService:IsStudio() then
		local a = workspace:GetAttribute(if who == "k" then "DeepFilmK" else "DeepFilmV")
		if type(a) == "string" and a ~= "" then return a end
	end
	return nil
end

-- ------------------------------------------------------------------ has / can
function Deep.has(sid: string?): boolean
	return sid == SID and D ~= nil and K ~= nil
end

function Deep.can(sid: string, kind: string, kg: any, vg: any): boolean
	local why: string? = nil
	if not Deep.has(sid) then why = "no data"
	elseif kind ~= "full" and kind ~= "short" then why = "kind " .. tostring(kind)
	elseif not film("k") or not film("v") then why = "no film"
	else
		for who, g in { k = kg, v = vg } do
			if not g or not g.model then why = who .. ": no body"
			elseif not g.model:FindFirstChild("LowerTorso") or not g.model:FindFirstChild("RightHand") then why = who .. ": not R15"
			elseif not g.hum or not (g.hum :: Humanoid):FindFirstChildOfClass("Animator") then why = who .. ": no animator" end
		end
	end
	if RunService:IsStudio() then workspace:SetAttribute("DeepCan", why or "yes") end
	return why == nil
end

-- ------------------------------------------------------------------ the kitchen (built from v10's pieces)
-- (v10's materials, as Roblox's: the paint and the plaster matte, the steel metal, the glows Neon)
local MAT = {
	wall = Enum.Material.Plaster, cab = Enum.Material.SmoothPlastic, steel = Enum.Material.Metal, dark = Enum.Material.SmoothPlastic,
	city = Enum.Material.Neon, floor = Enum.Material.Brick, fridge = Enum.Material.SmoothPlastic, hill = Enum.Material.SmoothPlastic,
	hob = Enum.Material.SmoothPlastic, leaf = Enum.Material.SmoothPlastic, jar = Enum.Material.SmoothPlastic,
	terracotta = Enum.Material.Plastic, spoon = Enum.Material.Wood, frame = Enum.Material.SmoothPlastic, soup = Enum.Material.SmoothPlastic,
	bulb = Enum.Material.Neon, halo = Enum.Material.Neon, tile = Enum.Material.CeramicTiles, burner = Enum.Material.Neon,
	skyring = Enum.Material.Neon, top = Enum.Material.Marble,
}
local REFL = { hob = 0.12, steel = 0.08, soup = 0.06, jar = 0.03 }

-- the K1 copy: mirrored about the plane through K1's middle lens, set mirror.off over
local function mirrorOf(): (Vector3, Vector3, Vector3)
	return V(K.mirror.c), V(K.mirror.n).Unit, V(K.mirror.off)
end
local function mirP(p: Vector3): Vector3
	local c, n, off = mirrorOf()
	local d = p - c
	return c + (d - 2 * d:Dot(n) * n) + off
end
local function mirV(v: Vector3): Vector3
	local _, n = mirrorOf()
	return v - 2 * v:Dot(n) * n
end
-- (a piece's frame mirrored: R' = Mr R X, X flipping its own x - a proper rotation again)
local function mirCF(cf: CFrame): CFrame
	local x, y, z = cf.XVector, cf.YVector, cf.ZVector
	return CFrame.fromMatrix(mirP(cf.Position), -mirV(x), mirV(y), mirV(z))
end

-- one piece: box / cyl / sphere / torus / cone, in v10's local axes (z = a cylinder's or torus's own axis)
local function buildPiece(row: any, mirrored: boolean, folder: Instance, out: { [string]: { BasePart } })
	local kind, name, cf, sz, mname = row[1], row[2], CF12(row[3]), V(row[4]), row[5]
	if mirrored then cf = mirCF(cf) end
	local m = K.mats[mname] or {}
	local col = if m.glow and m.gcol then rgb(m.gcol) else rgb(m.col or { 200, 200, 200 })
	local mat = MAT[mname] or Enum.Material.SmoothPlastic
	local made: { BasePart } = {}
	local function add(p: BasePart)
		p.Color = col
		p.Material = mat
		p.Reflectance = REFL[mname] or 0
		p.CastShadow = not m.glow and mname ~= "hill"
		p.Name = mname
		p.Parent = folder
		table.insert(made, p)
	end
	if kind == "box" then
		add(part({ Size = sz, CFrame = cf }))
	elseif kind == "cyl" then
		-- (Roblox's cylinder runs along its x)
		add(part({ Shape = Enum.PartType.Cylinder, Size = Vector3.new(sz.Z, math.max(sz.X, sz.Y), math.max(sz.X, sz.Y)),
			CFrame = CFrame.fromMatrix(cf.Position, cf.ZVector, cf.YVector) }))
	elseif kind == "sphere" then
		if mname == "halo" then return end -- (the sky ring's halo is a glow, made with the ring's lights)
		local p = part({ Size = sz, CFrame = cf })
		local sm = Instance.new("SpecialMesh")
		sm.MeshType = Enum.MeshType.Sphere
		sm.Parent = p
		add(p)
	elseif kind == "torus" then
		-- (no torus in Roblox: a ring of short cylinders round its axis)
		local major = (sz.X - sz.Z) / 2
		local minor = sz.Z / 2
		local n = if major > 5 then 32 else 18
		local seg = 2 * math.pi * major / n * 1.06
		for i = 0, n - 1 do
			local a = (i + 0.5) / n * 2 * math.pi
			local r = cf.XVector * math.cos(a) + cf.YVector * math.sin(a)
			local t = -cf.XVector * math.sin(a) + cf.YVector * math.cos(a)
			add(part({ Shape = Enum.PartType.Cylinder, Size = Vector3.new(seg, 2 * minor, 2 * minor),
				CFrame = CFrame.fromMatrix(cf.Position + r * major, t, cf.ZVector) }))
		end
	elseif kind == "cone" then
		-- (the lamp's shade: three tapering rings, wide at the bottom)
		local h = sz.Z
		for i = 0, 2 do
			local r = lerp(sz.X / 2, sz.X / 2 * 0.35, (i + 0.5) / 3)
			local p0 = cf.Position + cf.ZVector * (h * ((i + 0.5) / 3 - 0.5))
			add(part({ Shape = Enum.PartType.Cylinder, Size = Vector3.new(h / 3 + 0.01, 2 * r, 2 * r),
				CFrame = CFrame.fromMatrix(p0, cf.ZVector, cf.XVector) }))
		end
	end
	out[mname] = out[mname] or {}
	for _, p in made do table.insert(out[mname], p) end
end

local function buildKitchen(folder: Instance, step: (() -> boolean)?): any?
	local kit: any = { room = {}, mirror = {} }
	for _, which in { "room", "mirror" } do
		local f = Instance.new("Model")
		f.Name = if which == "room" then "Kitchen" else "KitchenK1"
		local byMat: { [string]: { BasePart } } = {}
		for i, row in K.prims do
			if row[5] ~= "spoon" then buildPiece(row, which == "mirror", f, byMat) end
			if step and i % 40 == 0 and not step() then return nil end
		end
		f:PivotTo(KITCHEN * f:GetPivot())
		f.Parent = folder
		kit[which] = { model = f, byMat = byMat }
	end
	-- the spoon (in the stirring hand) and the steam (over the pot), the room's lights
	local sm = K.mats.spoon
	local spoonRow
	for _, row in K.prims do if row[5] == "spoon" then spoonRow = row end end
	if spoonRow then
		kit.spoon = part({ Name = "Spoon", Size = V(spoonRow[4]), Color = rgb(sm.col), Material = Enum.Material.Wood, CastShadow = true }, folder)
	end
	return kit
end

-- ------------------------------------------------------------------ the space set
-- the planet: a sphere far bigger than a part may be - a ball with its mesh scaled up (a mesh's scale has no cap)
local MAXP = 2000
local function bigBall(size: number, col: Color3, mat: Enum.Material, parent: Instance): (Part, SpecialMesh)
	local p = part({ Shape = Enum.PartType.Block, Size = Vector3.one * math.min(size, MAXP), Color = col, Material = mat }, parent)
	local m = Instance.new("SpecialMesh")
	m.MeshType = Enum.MeshType.Sphere
	m.Scale = Vector3.one * (size / math.min(size, MAXP))
	m.Parent = p
	return p, m
end
-- (far things. On low graphics - most phones - Roblox skips any part whose box is more than ~500 studs from the lens, and
-- the planet, its towns, the landing and the burst are 2,600-56,000 studs out: on a phone the planet wasn't there. Play
-- test 11 Dec at level 1: a strip from 250 to 2,250 studs out drawn whole, boards 590 out gone, a mesh offset out from a
-- near part gone too (the box is the mesh's). So each far piece is drawn in a shell 380-490 studs from the lens: moved
-- along its own line of sight and shrunk by the same ratio - the same picture, only the depth squeezed - and the ball
-- stays where it is, turned so its box takes the lens in)
local SHELL_IN, SHELL_OUT = 380, 490
local SH_A = 1 / SHELL_OUT
local SH_B = 1 - SHELL_IN / SHELL_OUT
local function farK(z: number): number -- (z studs out -> z / (a z + b): 380 stays 380, the farthest tend to 490)
	return if z <= SHELL_IN then 1 else 1 / (SH_A * z + SH_B)
end
local function farPut(p: BasePart, cf: CFrame, size: Vector3, eye: Vector3)
	local d = cf.Position - eye
	local k = farK(d.Magnitude)
	p.Size = size * k
	p.CFrame = cf.Rotation + (eye + d * k)
end
local DIAG = Vector3.new(1, 1, 1).Unit
local function turnTo(a: Vector3, b: Vector3): CFrame -- (the least turn taking direction a to direction b)
	local ax = a:Cross(b)
	local s = ax.Magnitude
	if s < 1e-6 then return CFrame.identity end
	return CFrame.fromAxisAngle(ax / s, math.atan2(s, a:Dot(b)))
end
-- (the ball's box corner toward the lens: a box 2R wide holds a lens up to R x 1.73 out. Turned on from the first frame's
-- turn by the least turn each frame, so its surface holds still within a shot)
local function cornerBall(sp: any, pc: Vector3, eye: Vector3)
	local to = eye - pc
	if to.Magnitude < 1 then return end
	to = to.Unit
	if not sp.ballQ then
		sp.ballQ = turnTo(DIAG, to) * CFrame.fromAxisAngle(DIAG, if CFG.planet then CFG.planet.spin or 0 else 0)
	end
	local q = sp.ballQ
	local cf = CFrame.new(pc) * turnTo(q:VectorToWorldSpace(DIAG), to) * q
	local P = sp.planet
	P.ball.CFrame = cf
	if P.clouds then P.clouds.CFrame = cf end
end
local function setBallSize(p: Part, m: SpecialMesh, size: number)
	size = math.max(size, 0.05)
	local s = math.min(size, MAXP)
	if math.abs(p.Size.X - s) > 1e-3 then p.Size = Vector3.one * s end
	m.Scale = Vector3.one * (size / s)
end
-- a long bright bar between two points (a part may be at most 2048 long: chained)
local function barParts(n: number, col: Color3, parent: Instance): { Part }
	local t = {}
	for i = 1, n do
		local p = part({ Shape = Enum.PartType.Cylinder, Size = Vector3.new(1, 1, 1), Color = col, Material = Enum.Material.Neon, Transparency = 1 }, parent)
		table.insert(t, p)
	end
	return t
end
local function setBar(ps: { Part }, a: Vector3, b: Vector3, r: number, on: boolean, tr: number?, eye: Vector3?)
	local d = b - a
	local L = d.Magnitude
	if not on or L < 0.05 then
		for _, p in ps do p.Transparency = 1 end
		return
	end
	local n = #ps
	local u = d / L
	local seg = L / n
	for i, p in ps do
		local c = a + u * (seg * (i - 0.5))
		local sz = Vector3.new(math.min(seg + 0.02, 2048), 2 * r, 2 * r)
		local cf = CFrame.lookAt(c, c + u) * CFrame.Angles(0, math.pi / 2, 0)
		if eye then
			farPut(p, cf, sz, eye)
		else
			p.Size = sz
			p.CFrame = cf
		end
		p.Transparency = tr or 0
	end
end

-- the limb: the planet's air lit from behind, on the true silhouette seen from the lens (the circle where the lens's lines
-- graze the sphere - Roblox's sphere is faceted at this size). The owner (12 Dec): the old neon line round the planet
-- should look like real light. So: five soft bands of additive light (Beams, LightEmission 1) stacked from the edge
-- outward, each fainter and wider - a glow that falls off like air - a little of it over the edge itself, warm where
-- the sun is coming up, blue round the rest, brightest on the side the light comes from. Each band is LIMB_N curved
-- pieces; the pieces take their width's way from their shared attachments, not from the lens (lens-facing pieces
-- turn apart at every join and leave a notch)
local LIMB_N = 8
local LIMB_COOL = Color3.fromRGB(110, 165, 255)
local LIMB_WARM = Color3.fromRGB(255, 196, 140)
-- (each band: its width as a part of R, a floor in pixels for the far shots, how opaque at its brightest)
local LIMB_BANDS = { { 0.002, 2, 0.8 }, { 0.005, 4, 0.55 }, { 0.01, 7, 0.38 }, { 0.018, 12, 0.22 }, { 0.03, 20, 0.12 } }
local LIMB_IN = 0.45 -- (how much of each band lies inside the edge: the haze over the limb itself)
local LIMB_KEYS = 5 -- (colour and strength samples along each piece)
local function buildLimb(parent: Instance): any
	local limb = { bands = {}, atts = {} }
	for b = 1, #LIMB_BANDS do
		local ring = { atts = {}, beams = {} }
		for i = 1, LIMB_N do
			local a = Instance.new("Attachment")
			a.Name = "Limb"
			a.Parent = workspace.Terrain
			ring.atts[i] = a
			table.insert(limb.atts, a)
		end
		for i = 1, LIMB_N do
			local bm = Instance.new("Beam")
			bm.Name = "Limb"
			bm.Attachment0, bm.Attachment1 = ring.atts[i], ring.atts[i % LIMB_N + 1]
			bm.FaceCamera = false
			bm.Segments = 16
			bm.LightEmission = 1
			bm.LightInfluence = 0
			bm.Brightness = 2.5
			bm.Enabled = false
			bm.Parent = parent
			ring.beams[i] = bm
		end
		limb.bands[b] = ring
	end
	return limb
end
local function limbShow(sp: any, on: boolean)
	for _, ring in sp.planet.limb.bands do
		for _, bm in ring.beams do bm.Enabled = on end
	end
end
local function limbAt(sp: any, camW: CFrame, fov: number, toSun: Vector3)
	local F = D.fixed
	local pc = STAGE * V(F.planet.c)
	local R = F.planet.r
	local eye = camW.Position
	local Dv = eye - pc
	local d = Dv.Magnitude
	if d <= R * 1.001 then return end
	local n = Dv / d
	local cc = pc + n * (R * R / d)
	local rr = R * math.sqrt(1 - (R / d) ^ 2)
	local u = n:Cross(Vector3.yAxis)
	if u.Magnitude < 1e-3 then u = n:Cross(Vector3.xAxis) end
	u = u.Unit
	local v = n:Cross(u)
	-- (every point of the limb is the same distance out: one shell ratio for all of it)
	local zEdge = math.sqrt(math.max(d * d - R * R, 1))
	local k = farK(zEdge)
	local cam = workspace.CurrentCamera :: Camera
	local px = zEdge * 2 * math.tan(math.rad(fov) / 2) / math.max(cam.ViewportSize.Y, 200)
	-- (toward the sun, seen across the planet: the edge there is the sunrise's; the key's side is the lit one)
	local function across(w: Vector3): Vector3
		local q = w - n * w:Dot(n)
		return if q.Magnitude > 1e-4 then q.Unit else Vector3.zero
	end
	local sun2 = across(toSun)
	local key2 = across(game:GetService("Lighting"):GetSunDirection())
	local th = 2 * math.pi / LIMB_N
	local function at(a: number): (number, Color3)
		local out = u * math.cos(a) + v * math.sin(a)
		local sk = math.clamp(out:Dot(sun2), 0, 1) ^ 3
		local lit = 0.35 + 0.65 * math.clamp(out:Dot(key2) * 0.5 + 0.5, 0, 1)
		return math.max(lit, sk), LIMB_COOL:Lerp(LIMB_WARM, sk)
	end
	-- (the samples along a piece, shared by every band)
	local lits, cols = table.create(LIMB_N * LIMB_KEYS), table.create(LIMB_N * LIMB_KEYS)
	for i = 1, LIMB_N do
		for j = 1, LIMB_KEYS do
			local idx = (i - 1) * LIMB_KEYS + j
			lits[idx], cols[idx] = at((i - 1 + (j - 1) / (LIMB_KEYS - 1)) * th)
		end
	end
	for b, ring in sp.planet.limb.bands do
		local spec = LIMB_BANDS[b]
		local w = math.max(spec[1] * R, spec[2] * px)
		local rad = rr + w * (0.5 - LIMB_IN)
		for i = 1, LIMB_N do
			local a = (i - 1) * th
			local out = u * math.cos(a) + v * math.sin(a)
			local t = -u * math.sin(a) + v * math.cos(a)
			-- (X along the edge for the curve, Y toward the lens: the width lies across, in the picture)
			ring.atts[i].WorldCFrame = CFrame.fromMatrix(eye + (cc + out * rad - eye) * k, t, n)
		end
		local c = (4 / 3) * math.tan(th / 4) * rad * k
		for i, bm in ring.beams do
			bm.CurveSize0, bm.CurveSize1 = c, c
			bm.Width0, bm.Width1 = w * k, w * k
			local ck, tk = table.create(LIMB_KEYS), table.create(LIMB_KEYS)
			for j = 1, LIMB_KEYS do
				local idx = (i - 1) * LIMB_KEYS + j
				local x = (j - 1) / (LIMB_KEYS - 1)
				ck[j] = ColorSequenceKeypoint.new(x, cols[idx])
				tk[j] = NumberSequenceKeypoint.new(x, 1 - spec[3] * lits[idx])
			end
			bm.Color = ColorSequence.new(ck)
			bm.Transparency = NumberSequence.new(tk)
		end
	end
end

local function buildSpace(folder: Instance, step: (() -> boolean)?): any?
	local sp: any = {}
	local F = D.fixed
	local pc, pr = V(F.planet.c), F.planet.r
	-- the ship (a template; nothing to show without it, but the rest still builds)
	local lib = ReplicatedStorage:FindFirstChild("JankfireFinisherSets")
	local tpl = lib and lib:FindFirstChild(CFG.ship)
	if tpl and tpl:IsA("Model") then
		local m = tpl:Clone()
		m:PivotTo(STAGE)
		local takes: { [number]: { BasePart } } = {}
		local ring: { BasePart } = {}
		local cores: { BasePart } = {}
		for _, p in m:GetDescendants() do
			if p:IsA("BasePart") then
				p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false
				local pt = CFG.paint[string.match(p.Name, "^%w+_(.-)_%d+$") or ""]
				if pt and pt[5] == "hide" then p:Destroy(); continue end
				if pt then
					p.Color = Color3.fromRGB(pt[1], pt[2], pt[3])
					p.Material = Enum.Material[pt[4]]
					p.CastShadow = pt[4] ~= "Neon"
				end
				local j = tonumber(string.match(p.Name, "^J(%d)_"))
				if j then
					takes[j] = takes[j] or {}
					table.insert(takes[j], p)
					p.Transparency = if j == 0 then p.Transparency else 1
					if string.find(p.Name, "_core") then table.insert(cores, p) end
				end
				if string.find(p.Name, "ring") then table.insert(ring, p) end
			end
		end
		m.Parent = folder
		sp.ship, sp.takes, sp.ring, sp.cores = m, takes, ring, cores
		sp.ringBase = {}
		local o = STAGE * V(F.ring.origin)
		for _, p in ring do sp.ringBase[p] = CFrame.new(o):Inverse() * p.CFrame end
		-- the ring's lights: 24 dashes round its face (v10's emissive dashes), spinning with it
		local rp = ring[1]
		if rp then
			local rr = math.max(rp.Size.Y, rp.Size.Z) / 2 * 0.98
			sp.dashes = {}
			for i = 0, 23 do
				local a = i / 24 * 2 * math.pi
				local d = part({ Name = "RingDash", Size = Vector3.new(0.5, 3.2, 0.9), Color = Color3.fromRGB(205, 180, 255), Material = Enum.Material.Neon }, m)
				table.insert(sp.dashes, { p = d, base = CFrame.Angles(a, 0, 0) * CFrame.new(rp.Size.X * 0.52, rr, 0) })
			end
		end
		-- the core's hot edge (v10: a black ball, its rim glowing): a warm glow through its centre - the ball's front hides
		-- the middle - and a warm light on the jaws and the ring, both kept on the open take's core each frame
		sp.coreOf = {}
		for _, c in cores do sp.coreOf[tonumber(string.match(c.Name, "^J(%d)_")) or 0] = c end
		local cg = part({ Name = "CoreGlow", Size = Vector3.one, Transparency = 1 }, m)
		sp.coreGlow = cg
		sp.coreBB, sp.coreIm = glowBoard(cg, GLOW_IMG, 30, Color3.fromRGB(255, 196, 128), 2)
		local cl = Instance.new("PointLight")
		cl.Color = Color3.fromRGB(255, 184, 112); cl.Range = 60; cl.Shadows = false; cl.Brightness = 0
		cl.Parent = cg
		sp.coreLight = cl
		-- the engines' plumes (v10's violet glow behind the five nozzles; ship units x 3.125 = studs)
		local pa = part({ Name = "PlumeAnchor", Size = Vector3.one, Transparency = 1, CFrame = STAGE }, m)
		for _, q in { { 0, 3.0, 3.0 }, { -3.9, -2.4, 2.5 }, { 3.9, -2.4, 2.5 }, { -14.2, -0.4, 2.4 }, { 14.2, -0.4, 2.4 } } do
			local r = q[3] * 3.125
			-- (two glows down the plume: bright at the bell, a softer one further back - v10's cones)
			for i, g in { { 2.2, 3.6, 0.1 }, { 4.8, 3.0, 0.4 } } do
				local a = Instance.new("Attachment")
				a.Name = "Plume" .. i
				a.Position = Vector3.new(-54 * 3.125 - g[1] * r, q[2] * 3.125, -q[1] * 3.125)
				a.Parent = pa
				local _, im = glowBoard(a, GLOW_IMG, g[2] * r, Color3.fromRGB(196, 170, 255), 3)
				im.ImageTransparency = g[3]
			end
		end
	end
	if step and not step() then return nil end
	-- the rail on the roof (chrome)
	local rail = Instance.new("Model")
	rail.Name = "Rail"
	for _, q in D.rail.posts do
		local c = STAGE * V(q)
		part({ Shape = Enum.PartType.Cylinder, Size = Vector3.new(D.rail.post_h, 2 * D.rail.post_r, 2 * D.rail.post_r),
			CFrame = CFrame.new(c) * CFrame.Angles(0, 0, math.pi / 2), Color = Color3.fromRGB(196, 198, 206), Material = Enum.Material.Metal,
			Reflectance = 0.2, CastShadow = true }, rail)
	end
	for _, b in D.rail.bars do
		local c = STAGE * V(b[1])
		part({ Shape = Enum.PartType.Cylinder, Size = Vector3.new(b[3], 2 * b[2], 2 * b[2]),
			CFrame = CFrame.new(c) * CFrame.Angles(0, math.pi / 2, 0), Color = Color3.fromRGB(196, 198, 206), Material = Enum.Material.Metal,
			Reflectance = 0.25, CastShadow = true }, rail)
	end
	rail.Parent = folder
	sp.rail = rail
	-- the planet: a dark world, its sunrise limb, the towns on the night side
	local pl = Instance.new("Model")
	pl.Name = "Planet"
	local ball, bm = bigBall(2 * pr, Color3.fromRGB(126, 124, 134), Enum.Material.SmoothPlastic, pl)
	ball.CFrame = STAGE * CFrame.new(pc)
	local look = CFG.planet
	local clouds
	if look then
		local function dress(m: SpecialMesh, tex: string, k: number, lift: number)
			m.MeshType = Enum.MeshType.FileMesh
			m.MeshId = "rbxassetid://" .. look.mesh
			m.TextureId = "rbxassetid://" .. tex
			m.Scale = Vector3.one * (2 * pr * k / look.size)
			local tn = look.tint or { 1, 1, 1 }
			m.VertexColor = Vector3.new(tn[1], tn[2], tn[3]) * lift
		end
		dress(bm, look.tex, 1, 1)
		if look.clouds then
			-- (a picture's see-through parts show only on a part that is itself see-through: there, the gaps in the clouds)
			local cm
			clouds, cm = bigBall(2 * pr, Color3.fromRGB(126, 124, 134), Enum.Material.SmoothPlastic, pl)
			clouds.Name = "Clouds"
			clouds.CFrame = ball.CFrame
			clouds.Transparency = look.cloudSee or 0.02
			clouds.CastShadow = false
			dress(cm, look.clouds, 1.004, look.cloudTint or 1)
		end
	end
	-- (the limb's glow: built here, drawn each frame by limbAt)
	local limb = buildLimb(pl)
	sp.planet = { ball = ball, bm = bm, limb = limb, model = pl, clouds = clouds }
	-- (the towns: clusters of warm lights on the side away from the sun)
	local sun = V(D.suns[1].dir).Unit
	local rng = Random.new(10)
	local towns = Instance.new("Folder")
	towns.Name = "Towns"
	local nT = 0
	local townList = {}
	for c = 1, 70 do
		local dir: Vector3
		repeat dir = Vector3.new(rng:NextNumber(-1, 1), rng:NextNumber(-1, 1), rng:NextNumber(-1, 1)) until dir.Magnitude > 0.2 and dir.Magnitude <= 1
		dir = dir.Unit
		if dir:Dot(sun) > 0.05 then -- (the night side: facing along the light, away from it)
			local tang = dir:Cross(Vector3.yAxis)
			if tang.Magnitude < 1e-3 then tang = dir:Cross(Vector3.xAxis) end
			tang = tang.Unit
			local bit = dir:Cross(tang)
			for k = 1, rng:NextInteger(4, 11) do
				local off = (tang * rng:NextNumber(-1, 1) + bit * rng:NextNumber(-1, 1)) * rng:NextNumber(0, 0.035)
				local n = (dir + off).Unit
				local s = rng:NextNumber(14, 40)
				local tcf = STAGE * CFrame.lookAt(pc + n * (pr + 0.5), pc + n * (pr + 10)) * CFrame.Angles(math.pi / 2, 0, 0)
				local tp = part({ Name = "Town", Size = Vector3.new(s, 2, s), Color = Color3.fromRGB(255, 190, 120), Material = Enum.Material.Neon,
					CFrame = tcf }, towns)
				table.insert(townList, { p = tp, cf = tcf, size = tp.Size, at = tcf.Position, n = n })
				nT += 1
			end
		end
	end
	towns.Parent = pl
	sp.towns = towns
	sp.townList = townList
	pl.Parent = folder
	if step and not step() then return nil end
	-- the landing: v10's crack network (lit as the grow passes its birth) and the rocks it lifts
	local cr = Instance.new("Model")
	cr.Name = "Cracks"
	sp.cracks = {}
	for _, c in D.crack do
		local a, b = STAGE * V(c[1]), STAGE * V(c[2])
		local p = part({ Name = "Crack", Size = Vector3.new(c[3], c[3] * 0.5, 1), Color = Color3.fromRGB(255, 196, 140), Material = Enum.Material.Neon, Transparency = 1 }, cr)
		table.insert(sp.cracks, { p = p, a = a, b = b, w = c[3], birth = c[4], n = V(c[5]).Unit })
	end
	sp.rocks = {}
	for _, r in D.lift do
		local p = part({ Name = "Rock", Size = Vector3.one * (2 * r[5]), Color = Color3.fromRGB(44, 36, 34), Material = Enum.Material.Basalt, Transparency = 1 }, cr)
		table.insert(sp.rocks, { p = p, at = STAGE * V(r[1]), d = V(r[2]).Unit, birth = r[3], sp = r[4], spin = rng:NextNumber(-2, 2), size = p.Size })
	end
	cr.Parent = folder
	-- the beam: a white-violet core and its soft sheath (chained bars), the hit glow where it lands
	local fxm = Instance.new("Model")
	fxm.Name = "Fx"
	sp.beamCore = barParts(8, Color3.fromRGB(246, 240, 255), fxm)
	sp.beamSheath = barParts(2, Color3.fromRGB(170, 140, 255), fxm) -- (the see-through sheath in few pieces: each join shows)
	-- (the sheath a faint violet over the core: ForceField drew a hard outline round its ends)
	local hitA = Instance.new("Attachment")
	hitA.Parent = workspace.Terrain
	hitA.WorldPosition = (STAGE * V(F.tgt))
	sp.hitA = hitA
	sp.hitBB, sp.hitIm = glowBoard(hitA, GLOW_IMG, 10, Color3.fromRGB(255, 232, 205), 6)
	sp.hitBB.Enabled = false
	-- the burst: the flash (a glowing ball), the X (two crossed streaks facing the lens), the shock ring, the dust
	local burstA = Instance.new("Attachment")
	burstA.Parent = workspace.Terrain
	burstA.WorldPosition = STAGE * pc
	sp.burstA = burstA
	local fb, fbm = bigBall(10, Color3.fromRGB(255, 240, 220), Enum.Material.Neon, fxm)
	fb.CFrame = STAGE * CFrame.new(pc)
	fb.Transparency = 1
	sp.flash = { p = fb, m = fbm }
	sp.shockBB, sp.shockIm = glowBoard(burstA, RING_IMG, 10, Color3.fromRGB(236, 230, 255), 3)
	sp.shockBB.Enabled = false
	-- (the ring itself: v10's is crisp - a thin line facing the lens, drawn each frame; the soft board its glow)
	sp.ring = {}
	for i = 1, 72 do
		sp.ring[i] = part({ Name = "ShockRing", Shape = Enum.PartType.Cylinder, Size = Vector3.new(1, 1, 1), Material = Enum.Material.Neon,
			Color = Color3.fromRGB(236, 230, 255), Transparency = 1 }, fxm)
	end
	-- (the dust and the fireball are flipbooks: one cell of the sheet at a time, never the whole sheet)
	sp.dust = {}
	for i = 1, 3 do
		local bb, im = glowBoard(burstA, DUST_IMG, 10, Color3.fromRGB(196, 146, 104), 1.2)
		bb.Enabled = false
		im.Rotation = i * 120
		im.ImageRectSize = Vector2.new(128, 128)
		table.insert(sp.dust, { bb = bb, im = im, k = 0.8 + 0.2 * i, lag = (i - 1) * 3 })
	end
	sp.fire = {}
	for i = 1, 2 do
		local bb, im = glowBoard(burstA, FIRE_IMG, 10, Color3.fromRGB(255, 222, 186), 2.5)
		bb.Enabled = false
		im.Rotation = i * 150
		im.ImageRectSize = Vector2.new(256, 256)
		table.insert(sp.fire, { bb = bb, im = im, k = 0.7 + 0.3 * i })
	end
	sp.xs = {}
	for i = 1, 2 do
		local p = part({ Name = "XStreak", Size = Vector3.new(1, 1, 1), Color = Color3.fromRGB(255, 244, 226), Material = Enum.Material.Neon, Transparency = 1 }, fxm)
		table.insert(sp.xs, p)
	end
	-- (the planet's pieces flying out: v10's chunks)
	sp.chunks = {}
	local rr = Random.new(7)
	-- (lit by the fire in v10 - no light reaches that far here, so they glow themselves: most warm, some darker)
	for i = 1, 72 do
		local dir = Vector3.new(rr:NextNumber(-1, 1), rr:NextNumber(-1, 1), rr:NextNumber(-1, 1)).Unit
		local s = rr:NextNumber(4, 16) * F.ks * (if rr:NextNumber() < 0.7 then 1 else 0.45)
		local hot = rr:NextNumber() < 0.7
		local p = part({ Name = "Chunk", Size = Vector3.new(math.min(s, 2048), math.min(s * 0.8, 2048), math.min(s * 0.9, 2048)),
			Color = if hot then Color3.fromRGB(158, 118, 88) else Color3.fromRGB(98, 74, 58), Material = Enum.Material.Neon, Transparency = 1 }, fxm)
		table.insert(sp.chunks, { p = p, dir = dir, v = rr:NextNumber(0.55, 1.35), size = p.Size })
	end
	-- the sun's disc: a glow far out along v10's sun (its rise behind the limb), the sky's haze
	local sunA = Instance.new("Attachment")
	sunA.Parent = workspace.Terrain
	sp.sunA = sunA
	sp.sunBB, sp.sunIm = glowBoard(sunA, GLOW_IMG, 10, Color3.fromRGB(255, 236, 212), 5)
	sp.sunBB.Enabled = false
	fxm.Parent = folder
	sp.fx = fxm
	return sp
end

-- ------------------------------------------------------------------ warm / unwarm / ready
local warm: { [string]: any } = {}
local playing = false

function Deep.unwarm(sid: string?)
	if sid ~= nil and sid ~= SID then return end
	local w = warm[SID]
	if not w then return end
	w.dead = true
	pcall(function() w.folder:Destroy() end)
	for _, a in w.atts or {} do pcall(function() a:Destroy() end) end
	warm[SID] = nil
end

local function prewarm(folder: Instance): any
	local anims: { string } = {}
	for _, who in { "k", "v" } do
		local id = film(who)
		if id then table.insert(anims, "rbxassetid://" .. id) end
	end
	local sounds: { string } = {}
	for _, q in CFG.cues do table.insert(sounds, "rbxassetid://" .. q[2]) end
	if CFG.bed then table.insert(sounds, "rbxassetid://" .. CFG.bed.id) end
	if CFG.bowl then table.insert(sounds, "rbxassetid://" .. CFG.bowl.id) end
	if CineKit and CineKit.prewarmStart then
		local ok, wm = pcall(CineKit.prewarmStart, { key = "FinisherDeep", sets = { folder }, anims = anims, sounds = sounds,
			images = { GLOW_IMG, RING_IMG, STREAK_IMG, DUST_IMG }, budget = 20, keepFor = 1 })
		if ok and wm then
			task.spawn(function()
				while not wm.done do task.wait() end
				pcall(wm.release)
			end)
			return wm
		end
	end
	local list: { any } = {}
	for _, id in anims do
		local a = Instance.new("Animation")
		a.AnimationId = id
		table.insert(list, a)
	end
	task.spawn(function() pcall(function() ContentProvider:PreloadAsync(list) end) end)
	return nil
end

-- (every part under it drawn or not, for this client alone - the effects keep their own Transparency)
local function setShown(root: Instance, on: boolean)
	local v = if on then 0 else 1
	for _, x in root:GetDescendants() do
		if x:IsA("BasePart") then x.LocalTransparencyModifier = v end
	end
end

-- everything built off screen (the folder parented, its parts hidden until start)
local function buildAll(w: any, step: (() -> boolean)?): boolean
	local kit = buildKitchen(w.folder, step)
	if not kit then return false end
	local sp = buildSpace(w.folder, step)
	if not sp then return false end
	w.kit, w.sp = kit, sp
	w.atts = { sp.hitA, sp.burstA, sp.sunA }
	for _, la in sp.planet.limb.atts do table.insert(w.atts, la) end
	-- (parked through the round before: the ship, the kitchen's lights and the planet would hang in a match's sky -
	-- drawn by no one until the scene starts; the planet not even there)
	setShown(w.folder, false)
	sp.planet.model.Parent = nil
	-- (Roblox's moon for each key light, found ahead: a search of a few hundred settings, not on the scene's first frame)
	for _, k in { "sun", "lean", "kitchen" } do Deep._key(k) end
	return true
end

function Deep.warm(sid: string): boolean
	if not Deep.has(sid) or playing then return false end
	local w = warm[SID]
	if w and not w.dead then return true end
	local folder = Instance.new("Folder")
	folder.Name = "JankFinisherStage"
	folder.Parent = workspace
	local nw: any = { folder = folder, ready = false, dead = false }
	warm[SID] = nw
	local t0 = os.clock()
	task.spawn(function()
		local frames = 0
		local function step(): boolean
			task.wait()
			frames += 1
			return not nw.dead and folder.Parent ~= nil
		end
		if not buildAll(nw, step) or nw.dead then return end
		nw.ready = true
		if RunService:IsStudio() then
			workspace:SetAttribute("FinisherWarm", ("%s ready: %d frames, %.1f s"):format(SID, frames, os.clock() - t0))
		end
		nw.pre = prewarm(folder)
	end)
	return true
end

function Deep.ready(s: any): boolean
	local sc = s.scene
	return not (sc and sc.pre) or sc.pre.done == true
end

-- ------------------------------------------------------------------ the look: lighting per shot
local LOOK_KEYS = { "ClockTime", "GeographicLatitude", "Brightness", "OutdoorAmbient", "Ambient", "ColorShift_Top",
	"ColorShift_Bottom", "EnvironmentDiffuseScale", "EnvironmentSpecularScale", "ShadowSoftness", "ExposureCompensation", "GlobalShadows",
	"FogEnd", "FogStart", "FogColor" }
-- the space shots: the key from v10's sun (night lighting: Roblox's moon is the light, the sky stays black and starry);
-- the kitchen: warm and low, the gold of the ring coming in at the window
local LOOKS: { [string]: any } = {
	-- (v10's shadows are lifted - its planet's night side reads dark slate, not black: a grey-violet fill)
	space = { Brightness = 2.6, Ambient = Color3.fromRGB(14, 12, 20), OutdoorAmbient = Color3.fromRGB(78, 74, 94),
		ColorShift_Top = Color3.fromRGB(255, 232, 206), ColorShift_Bottom = Color3.fromRGB(20, 24, 44), EnvironmentDiffuseScale = 0.25,
		EnvironmentSpecularScale = 0.8, ShadowSoftness = 0.12, ExposureCompensation = 0.1, GlobalShadows = true, FogEnd = 1e6, FogStart = 1e6 },
	kitchen = { Brightness = 0.6, Ambient = Color3.fromRGB(40, 33, 28), OutdoorAmbient = Color3.fromRGB(46, 40, 52),
		ColorShift_Top = Color3.fromRGB(255, 226, 190), ColorShift_Bottom = Color3.fromRGB(30, 24, 20), EnvironmentDiffuseScale = 0.35,
		EnvironmentSpecularScale = 0.6, ShadowSoftness = 0.25, ExposureCompensation = 0.2, GlobalShadows = true, FogEnd = 1e6, FogStart = 1e6 },
}
-- (Roblox's moon at a ClockTime and latitude: found once by search for the light we want; cached)
local lightFor: { [string]: { number } } = {}
local function solveLight(key: string, want: Vector3): { number }
	if lightFor[key] then return lightFor[key] end
	local L = game:GetService("Lighting")
	local ct0, lat0 = L.ClockTime, L.GeographicLatitude
	local best, bt, bl = -2, 0, 0
	-- (deep night only: with the sun just under the horizon Roblox's sky goes dawn-blue, v10's stays dark - the
	-- lean's light is ~7 deg off v10's for it)
	-- (with a sky box picked the key is the sun instead, kept up: Roblox darkens a sky box at night. Every key's way is
	-- above the horizon, so the sun meets each exactly - the lean's too)
	local day = CFG.sky ~= nil
	local function try(t: number, l: number)
		L.ClockTime = t
		L.GeographicLatitude = l
		local sd = L:GetSunDirection()
		if day then
			if sd.Y < 0.05 then return end
		elseif sd.Y > -0.45 then
			return
		end
		local s = (if day then sd else L:GetMoonDirection()):Dot(want)
		if s > best then best, bt, bl = s, t, l end
	end
	for t = 0, 23.75, 0.25 do for l = -90, 90, 5 do try(t, l) end end
	for _, st in { { 0.25, 3 }, { 0.08, 1 }, { 0.02, 0.25 } } do
		local t0, l0 = bt, bl
		for dt = -4, 4 do for dl = -4, 4 do try((t0 + dt * st[1]) % 24, math.clamp(l0 + dl * st[2], -90, 90)) end end
	end
	L.ClockTime, L.GeographicLatitude = ct0, lat0
	lightFor[key] = { bt, bl, best }
	return lightFor[key]
end

local function applyLook(sc: any)
	local L = game:GetService("Lighting")
	local was: any = { props = {}, off = {} }
	for _, key in LOOK_KEYS do was.props[key] = (L :: any)[key] end
	sc.lookWas = was
	pcall(function()
		for _, e in L:GetChildren() do
			if (e:IsA("ColorCorrectionEffect") or e:IsA("SunRaysEffect") or e:IsA("DepthOfFieldEffect") or e:IsA("BlurEffect")
				or e:IsA("BloomEffect") or e:IsA("Atmosphere") or e:IsA("Sky") or e:IsA("Clouds")) and string.sub(e.Name, 1, 4) ~= "Jank" then
				table.insert(was.off, { e, e.Parent })
			end
		end
		local park = Instance.new("Folder")
		park.Name = "JankSceneSkyPark"
		park.Parent = L
		was.park = park
		for _, x in was.off do x[1].Parent = park end
		-- the film's own: a starry black sky with no sun or moon drawn, bloom for the glows, depth of field for the kitchen
		local sky = Instance.new("Sky")
		sky.Name = "JankDeepSky"
		sky.CelestialBodiesShown = false
		sky.StarCount = 3000
		local pick = CFG.sky
		if pick then
			sky.SkyboxBk, sky.SkyboxDn, sky.SkyboxFt = "rbxassetid://" .. pick.Bk, "rbxassetid://" .. pick.Dn, "rbxassetid://" .. pick.Ft
			sky.SkyboxLf, sky.SkyboxRt, sky.SkyboxUp = "rbxassetid://" .. pick.Lf, "rbxassetid://" .. pick.Rt, "rbxassetid://" .. pick.Up
			sky.StarCount = pick.stars or 0
		end
		sky.Parent = L
		local bloom = Instance.new("BloomEffect")
		bloom.Name = "JankDeepBloom"
		bloom.Intensity = 1.1; bloom.Size = 36; bloom.Threshold = 1.6
		bloom.Parent = L
		local dof = Instance.new("DepthOfFieldEffect")
		dof.Name = "JankDeepDof"
		dof.Enabled = false
		dof:SetAttribute("FinisherOwn", true) -- (Finisher turns every other depth of field off while it plays)
		dof.Parent = L
		sc.sky, sc.bloom, sc.dof = sky, bloom, dof
		was.added = { sky, bloom, dof }
	end)
end
local function restoreLook(sc: any)
	local was = sc.lookWas
	if not was then return end
	local L = game:GetService("Lighting")
	pcall(function() for key, v in was.props do (L :: any)[key] = v end end)
	for _, inst in was.added or {} do pcall(function() inst:Destroy() end) end
	for _, x in was.off do pcall(function() x[1].Parent = x[2] end) end
	if was.park then was.park:Destroy() end
	sc.lookWas = nil
end
-- the key lights (toward the light): v10's sun lamp; its lower sun for the lean; the kitchen's night at the window
local function keyDir(k: string): Vector3
	if k == "lean" then return -V(D.fixed.lean_sun).Unit end
	if k == "kitchen" then return Vector3.new(0.6, 0.55, 0.3).Unit end
	return -V(D.suns[1].dir).Unit
end
function Deep._key(k: string): { number }
	return solveLight(k, keyDir(k))
end
-- (Roblox's sun is far stronger than its moon at one Brightness: the key's strength with the sun as the key, matched by
-- eye on Studio captures of the same frames; workspace attribute DeepKeyK to try others)
local KEY_SUN = 0.25
local function keyK(): number
	if not CFG.sky then return 1 end
	local k = workspace:GetAttribute("DeepKeyK")
	return if type(k) == "number" then k else KEY_SUN
end
-- a shot's light (on the cut): the look's settings, the key's direction
local function lookFor(sc: any, shot: string)
	local L = game:GetService("Lighting")
	local kitchen = string.sub(shot, 1, 1) == "K"
	local lk = if kitchen then LOOKS.kitchen else LOOKS.space
	for key, v in lk do (L :: any)[key] = v end
	local key = if shot == "S2_lean" then "lean" elseif kitchen then "kitchen" else "sun"
	local sol = Deep._key(key)
	L.ClockTime, L.GeographicLatitude = sol[1], sol[2]
	if sc.sky and not CFG.sky then sc.sky.StarCount = if kitchen then 1200 else 3000 end
	L.Brightness *= keyK()
	if sc.dof then
		sc.dof.Enabled = kitchen
	end
end

-- ------------------------------------------------------------------ the bodies
local function takeBody(g: any)
	g.model:SetAttribute("TPWeapon", nil)
	for _, c in g.model:GetChildren() do
		if c.Name == "TPGun" or c.Name == "TPItem" or c.Name == "TPRigArms" or c.Name == "HeldWeapon" then c:Destroy() end
	end
	CollectionService:RemoveTag(g.model, "TPRig")
	if g.run then pcall(function() g.run:Stop(0) end) end
	if g.idle then pcall(function() g.idle:Stop(0) end) end
	local an = (g.hum :: Humanoid):FindFirstChildOfClass("Animator") :: Animator
	for _, tr in an:GetPlayingAnimationTracks() do tr:Stop(0) end
	g.root.Anchored = true
	for _, d in g.model:GetDescendants() do
		if d:IsA("BasePart") and d.Name ~= "HumanoidRootPart" and d.Transparency < 0.9 then d.CastShadow = true end
	end
end
local function showBody(sc: any, who: string, g: any, on: boolean)
	if sc.shown[who] == on then return end
	sc.shown[who] = on
	for _, x in g.model:GetDescendants() do
		if x:IsA("BasePart") or x:IsA("Decal") then x.LocalTransparencyModifier = if on then 0 else 1 end
	end
end
-- (a body's lowest point, world Y: its feet)
local function feetY(g: any): number
	local y = math.huge
	for _, n in { "LeftFoot", "RightFoot" } do
		local p = g.model:FindFirstChild(n)
		if p and p:IsA("BasePart") then
			local cf, hs = p.CFrame, p.Size / 2
			y = math.min(y, cf.Position.Y - (math.abs(cf.RightVector.Y) * hs.X + math.abs(cf.UpVector.Y) * hs.Y + math.abs(cf.LookVector.Y) * hs.Z))
		end
	end
	return y
end

-- ------------------------------------------------------------------ the overlay: the eye band, the impact frames
local function buildOverlay(sc: any)
	local pg = Players.LocalPlayer and Players.LocalPlayer:FindFirstChildOfClass("PlayerGui")
	if not pg then return end
	local gui = Instance.new("ScreenGui")
	gui.Name = "JankDeepOverlay"
	gui.IgnoreGuiInset = true
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 45 -- (under Finisher.luau's bars and names, 46)
	gui:SetAttribute("FinisherOwn", true) -- (Finisher hides every other screen while it plays - not the scene's own)
	gui.Parent = pg
	local function frame(props: { [string]: any }, parent: Instance): Frame
		local f = Instance.new("Frame")
		f.BorderSizePixel = 0
		for k, v in props do (f :: any)[k] = v end
		f.Parent = parent
		return f
	end
	-- the eye band (v10's eyeband.py: 38% of the height left open)
	local h = (1 - 0.38) / 2
	sc.bandT = frame({ BackgroundColor3 = Color3.new(0, 0, 0), Size = UDim2.fromScale(1, h), Visible = false }, gui)
	sc.bandB = frame({ BackgroundColor3 = Color3.new(0, 0, 0), Size = UDim2.fromScale(1, h), Position = UDim2.fromScale(0, 1 - h), Visible = false }, gui)
	-- the impact frame: background, the silhouettes, the X, the lines
	local imp = frame({ BackgroundColor3 = INK, Size = UDim2.fromScale(1, 1), Visible = false }, gui)
	local vp = Instance.new("ViewportFrame")
	vp.BackgroundTransparency = 1
	vp.Size = UDim2.fromScale(1, 1)
	vp.Ambient = Color3.new(1, 1, 1)
	vp.LightColor = Color3.new(1, 1, 1)
	vp.LightDirection = Vector3.new(0, -1, 0)
	vp.Parent = imp
	local vcam = Instance.new("Camera")
	vcam.Parent = vp
	vp.CurrentCamera = vcam
	-- (the shot's silhouettes, copied now - not on the shot's first frame: the ship with its jaws open (the shot's take),
	-- the beam's core, kept in step each frame)
	local sp = sc.sp
	local beams: { { BasePart } } = {}
	local function copyFlat(x: Instance): Instance?
		local was = x.Archivable
		x.Archivable = true
		local c = x:Clone()
		x.Archivable = was
		if not c then return nil end
		for _, d in c:GetDescendants() do
			if d:IsA("BasePart") then d.Color = Color3.new(1, 1, 1); d.Material = Enum.Material.SmoothPlastic; d.Reflectance = 0; d.LocalTransparencyModifier = 0 end
			if d:IsA("Decal") or d:IsA("Texture") or d:IsA("SurfaceAppearance") then d:Destroy() end
		end
		if c:IsA("BasePart") then c.Color = Color3.new(1, 1, 1); c.Material = Enum.Material.SmoothPlastic; c.LocalTransparencyModifier = 0 end
		c.Parent = vp
		return c
	end
	if sp.ship then
		local m = copyFlat(sp.ship)
		if m then
			for _, p in m:GetDescendants() do
				local j = if p:IsA("BasePart") then tonumber(string.match(p.Name, "^J(%d)_")) else nil
				if j then (p :: BasePart).Transparency = if j == 6 then 0 else 1 end
				if p:IsA("BasePart") and p.Name == "RingDash" then p:Destroy() end
			end
		end
	end
	for _, p in sp.beamCore do
		local c = copyFlat(p)
		if c then table.insert(beams, { p, c :: BasePart }) end
	end
	-- (the burst's blob: a disc clipping its own X in the other tone)
	local blob = Instance.new("CanvasGroup")
	blob.BackgroundColor3 = PAPER
	blob.AnchorPoint = Vector2.new(0.5, 0.5)
	blob.Visible = false
	local bc = Instance.new("UICorner")
	bc.CornerRadius = UDim.new(0.5, 0)
	bc.Parent = blob
	blob.Parent = imp
	local lines = frame({ BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, imp)
	local xo = frame({ BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, imp)
	local xi = frame({ BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, blob)
	sc.imp = { frame = imp, vp = vp, vcam = vcam, blob = blob, lines = lines, xo = xo, xi = xi, ray = {}, beams = beams }
	sc.gui = gui
end

-- a hard-edged wedge on screen (v10's polygons): from r0 to r1 out of (cx, cy) along angle a, wide w0 at r0 and w1 at
-- r1, as 3 bars stepping down in width (a UI rotates about its own middle, so each bar is placed by its middle)
local function wedge(list: { Frame }, at: number, host: Instance, cx: number, cy: number, a: number, r0: number, r1: number,
	w0: number, w1: number, tone: Color3): number
	local ca, sa = math.cos(a), math.sin(a)
	for k = 0, 2 do
		local fr = list[at]
		if not fr then
			fr = Instance.new("Frame")
			fr.BorderSizePixel = 0
			fr.AnchorPoint = Vector2.new(0.5, 0.5)
			fr.Parent = host
			list[at] = fr
		end
		local ra = lerp(r0, r1, k / 3)
		local rb = lerp(r0, r1, (k + 1) / 3)
		local rm = (ra + rb) / 2
		fr.Position = UDim2.fromOffset(cx + ca * rm, cy + sa * rm)
		fr.Size = UDim2.fromOffset(rb - ra + 1, math.max(1.5, lerp(w0, w1, (k + 0.5) / 3)))
		fr.Rotation = math.deg(a)
		fr.BackgroundColor3 = tone
		fr.Visible = true
		at += 1
	end
	return at
end

-- the lines out of the impact point (v10's impact_frames.py: seeded by frame, widening outward, the gap round the
-- centre growing over the beat)
local function impactLines(sc: any, f: number, cx: number, cy: number, tone: Color3, k: number, n: number)
	local I = sc.imp
	local W = (workspace.CurrentCamera :: Camera).ViewportSize.X
	local rnd = Random.new(f * 7 + 3)
	local at = 1
	for _ = 1, n do
		local a = rnd:NextNumber(0, 2 * math.pi)
		local w = rnd:NextNumber(0.005, 0.028)
		local r0 = rnd:NextNumber(0.07, 0.2) * W * (1 + 0.6 * k)
		local r1 = 1.6 * W
		at = wedge(I.ray, at, I.lines, cx, cy, a, r0, r1, 0, 2 * w * r1, tone)
	end
	for i = at, #I.ray do I.ray[i].Visible = false end
end

-- v10's X: two tapered streaks crossing at the centre, growing over the beat; in the other tone inside the blob
local function impactX(sc: any, cx: number, cy: number, u: number, tone: Color3, other: Color3, br: number)
	local I = sc.imp
	local W = (workspace.CurrentCamera :: Camera).ViewportSize.X
	local L = W * (0.25 + 0.75 * u)
	local w0 = W * (0.035 - 0.012 * u)
	I.xsOut = I.xsOut or {}
	I.xsIn = I.xsIn or {}
	local ao, ai = 1, 1
	for _, ang in { 35, -35, 215, 145 } do
		local a = math.rad(-ang)
		ao = wedge(I.xsOut, ao, I.xo, cx, cy, a, 0, L, 2 * w0, 0, tone)
		ai = wedge(I.xsIn, ai, I.xi, br, br, a, 0, L, 2 * w0, 0, other)
	end
	I.blob.Size = UDim2.fromOffset(2 * br, 2 * br)
	I.blob.Position = UDim2.fromOffset(cx, cy)
	I.blob.Visible = true
end

-- ------------------------------------------------------------------ start
function Deep.start(s: any, kind: string, sid: string): any
	local sc: any = { deep = true, kind = kind, made = {}, tracks = {}, shown = {}, cued = {}, gnd = {}, hip = {},
		f0 = if kind == "short" then CFG.short else 0 }
	sc.total = (D.last + 1 - sc.f0) / FPS
	for _, sh in D.shots do if sh[1] == "F2_boom" then sc.boomA = sh[2] end end
	local c0 = os.clock()
	local w = warm[SID]
	warm[SID] = nil
	if w and w.ready and not w.dead and w.folder.Parent then
		sc.folder, sc.kit, sc.sp, sc.pre, sc.atts = w.folder, w.kit, w.sp, w.pre, w.atts
		sc.warm = true
	else
		if w then w.dead = true; pcall(function() w.folder:Destroy() end) end
		local folder = Instance.new("Folder")
		folder.Name = "JankFinisherStage"
		folder.Parent = workspace
		local nw: any = { folder = folder }
		buildAll(nw, nil)
		sc.folder, sc.kit, sc.sp, sc.atts = folder, nw.kit, nw.sp, nw.atts
		sc.pre = prewarm(folder)
	end
	sc.sp.planet.model.Parent = sc.folder
	setShown(sc.folder, true)
	local c1 = os.clock()
	applyLook(sc)
	buildOverlay(sc)
	takeBody(s.kg)
	takeBody(s.vg)
	for who, g in { k = s.kg, v = s.vg } do
		local hum = g.hum :: Humanoid
		sc.hip[who] = hum.HipHeight + (g.root :: BasePart).Size.Y / 2
		local an = hum:FindFirstChildOfClass("Animator") :: Animator
		local a = Instance.new("Animation")
		a.AnimationId = "rbxassetid://" .. tostring(film(who))
		local ok, tr = pcall(function() return an:LoadAnimation(a) end)
		if ok and tr then
			tr.Looped = false
			tr.Priority = Enum.AnimationPriority.Action4
			tr:Play(0, 1, 0)
			sc.tracks[who] = tr
		end
		sc.gnd[who] = { off = 0, n = 0 }
	end
	if type(s.kFloor) == "number" and typeof(s.K0) == "Vector3" then sc.hip.k = math.clamp(s.K0.Y - s.kFloor, 1.5, 5) end
	if type(s.hipV) == "number" then sc.hip.v = math.clamp(s.hipV, 1.5, 5) end
	-- the killer's place on the roof; the cook's in the kitchen (K1's mirrored room, then the room)
	local P = D.places
	sc.kRoot = STAGE * CFrame.new(V(P.player.origin)) * R9(P.player.rav)
	sc.vRootK1 = KITCHEN * CFrame.new(V(P.cook.origin_k1)) * R9({ P.cook.hrp_k1[4], P.cook.hrp_k1[5], P.cook.hrp_k1[6], P.cook.hrp_k1[7],
		P.cook.hrp_k1[8], P.cook.hrp_k1[9], P.cook.hrp_k1[10], P.cook.hrp_k1[11], P.cook.hrp_k1[12] })
	sc.vRoot = KITCHEN
	s.kg.root.CFrame = sc.kRoot + Vector3.new(0, sc.hip.k, 0)
	s.vg.root.CFrame = sc.vRoot + Vector3.new(0, sc.hip.v, 0)
	-- the room's lights: the lamp, the gold coming in at the window, the burner; the sky ring's glow out there
	local kit = sc.kit
	local lampA = Instance.new("Attachment")
	lampA.Parent = workspace.Terrain
	lampA.WorldPosition = KITCHEN * V(K.lamp)
	local lamp = Instance.new("PointLight")
	lamp.Color = Color3.fromRGB(255, 214, 166); lamp.Range = 22; lamp.Brightness = 1.4; lamp.Shadows = true
	lamp.Parent = lampA
	local glowA = Instance.new("Attachment")
	glowA.Parent = workspace.Terrain
	local glow = Instance.new("SpotLight")
	glow.Color = Color3.fromRGB(255, 214, 150); glow.Range = 40; glow.Angle = 70; glow.Brightness = 0; glow.Shadows = true; glow.Face = Enum.NormalId.Front
	glow.Parent = glowA
	local skyA = Instance.new("Attachment")
	skyA.Parent = workspace.Terrain
	local srBB, srIm = glowBoard(skyA, GLOW_IMG, 140, Color3.fromRGB(255, 214, 160), 2)
	local steamA = Instance.new("Attachment")
	steamA.Parent = workspace.Terrain
	local steam = Instance.new("ParticleEmitter")
	steam.Texture = DUST_IMG
	steam.Color = ColorSequence.new(Color3.fromRGB(236, 230, 222))
	steam.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.2, 0.82), NumberSequenceKeypoint.new(1, 1) })
	steam.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5), NumberSequenceKeypoint.new(1, 2.2) })
	steam.Lifetime = NumberRange.new(1.4, 2.2)
	steam.Rate = 10
	steam.Speed = NumberRange.new(0.8, 1.4)
	steam.SpreadAngle = Vector2.new(12, 12)
	steam.RotSpeed = NumberRange.new(-20, 20)
	steam.LightInfluence = 0.6
	steam.EmissionDirection = Enum.NormalId.Top
	steam.Enabled = false
	steam.Parent = steamA
	sc.kl = { lampA = lampA, lamp = lamp, glowA = glowA, glow = glow, skyA = skyA, srBB = srBB, srIm = srIm, steamA = steamA, steam = steam }
	for _, x in { lampA, glowA, skyA, steamA } do table.insert(sc.made, x) end
	-- the killer's lights on the roof: the rim behind him, the practical over him, the dawn's side light
	local function lightAt(kind: string): (Attachment, any)
		local a = Instance.new("Attachment")
		a.Parent = workspace.Terrain
		local l = Instance.new(kind)
		l.Parent = a
		table.insert(sc.made, a)
		return a, l
	end
	local rimA, rim = lightAt("PointLight"); rim.Range = 10; rim.Shadows = false
	local prA, pr = lightAt("PointLight"); pr.Range = 14; pr.Shadows = true; pr.Color = Color3.fromRGB(255, 222, 186)
	local dwA, dw = lightAt("SpotLight"); dw.Range = 28; dw.Angle = 50; dw.Shadows = true; dw.Color = Color3.fromRGB(255, 176, 120); dw.Face = Enum.NormalId.Front
	sc.ll = { rimA = rimA, rim = rim, prA = prA, pr = pr, dwA = dwA, dw = dw }
	-- the sounds: the bed (when it's on Roblox)
	if CFG.bed then
		local snd = Instance.new("Sound")
		snd.Name = "FinisherSound"
		snd.SoundId = "rbxassetid://" .. CFG.bed.id
		snd.Looped = true
		snd.Volume = CFG.bed.vol
		local m = SoundService:FindFirstChild("JankMaster")
		local grp = m and m:FindFirstChild("Effects")
		if grp and grp:IsA("SoundGroup") then snd.SoundGroup = grp end
		snd.Parent = SoundService
		snd:Play()
		sc.bed = snd
	end
	sc.sounds = {}
	playing = true
	sc.prof = ("set %.1f%s, rest %.1f"):format(1000 * (c1 - c0), if sc.warm then " (built ahead)" else "", 1000 * (os.clock() - c1))
	return sc
end

-- ------------------------------------------------------------------ step
-- (the lens is kept as keys - each shot's first and last frame, and the frames between that a straight blend would miss:
-- deepspace_rbx_data.py - so a frame's lens is the blend of the keys round it, never across a cut)
local keyAt: { number }? = nil -- (frame -> the index of the last key at or before it)
local function lensAt(i: number, a: number): (CFrame, number)
	local cams = D.cam
	if not keyAt then
		local t, k = {}, 1
		for f = 0, D.last do
			while cams[k + 1] and cams[k + 1][1] <= f do k += 1 end
			t[f] = k
		end
		keyAt = t
	end
	local x = i + a
	local _, _, sb = shotAt(i)
	x = math.min(x, sb)
	local k0 = (keyAt :: { number })[math.floor(x)]
	local c0 = cams[k0]
	local cf0, fov0 = CF12(c0, 1), c0[14]
	local c1 = cams[k0 + 1]
	if not c1 or c1[1] > sb or x <= c0[1] then return cf0, fov0 end
	local t = (x - c0[1]) / (c1[1] - c0[1])
	return cf0:Lerp(CF12(c1, 1), t), lerp(fov0, c1[14], t)
end

local function ownSound(sc: any, id: string, vol: number)
	local snd = Instance.new("Sound")
	snd.Name = "FinisherSound"
	snd.SoundId = "rbxassetid://" .. id
	snd.Volume = vol
	local m = SoundService:FindFirstChild("JankMaster")
	local grp = m and m:FindFirstChild("Effects")
	if grp and grp:IsA("SoundGroup") then snd.SoundGroup = grp end
	snd.Parent = SoundService
	table.insert(sc.sounds, snd)
	snd.Ended:Once(function() snd:Destroy() end)
	snd:Play()
end

-- the impact frames: F1 (the shot) and F2 (the burst), two-tone, the tones swapping every 4 frames
local STEP = 4
local function impactAt(sc: any, s: any, f: number, shot: string, a: number, b: number, camW: CFrame, fov: number)
	local I = sc.imp
	if not I then return end
	local on = shot == "F1_fire" or shot == "F2_boom"
	sc.hitOn = on
	I.frame.Visible = on
	if not on then return end
	local k = f - a
	local toneA, toneB = PAPER, INK -- (the bright things, the rest)
	if (k // STEP) % 2 == 1 then toneA, toneB = INK, PAPER end
	I.frame.BackgroundColor3 = toneB
	local cam = workspace.CurrentCamera :: Camera
	local vs = cam.ViewportSize
	local u = (k + 1) / (b - a + 1)
	if shot == "F1_fire" then
		-- the ship and the beam as flat silhouettes in the bright tone (the copies, under the same lens)
		for _, pr in I.beams do
			pr[2].CFrame = pr[1].CFrame
			pr[2].Size = pr[1].Size
			pr[2].Transparency = pr[1].Transparency
		end
		I.vcam.CFrame = camW
		I.vcam.FieldOfView = fov
		I.vp.ImageColor3 = toneA
		I.vp.Visible = true
		I.blob.Visible = false
		for _, im in I.xsOut or {} do im.Visible = false end
		local pt = cam:WorldToViewportPoint(STAGE * V(D.fixed.core_fire))
		impactLines(sc, f, pt.X, pt.Y, toneA, u, 44)
	else
		I.vp.Visible = false
		local pc = STAGE * V(D.fixed.planet.c)
		local pt = cam:WorldToViewportPoint(pc)
		-- (the blob: the flash's size on screen)
		local fr = math.max(fxN("flash", f), D.fixed.planet.r * 0.6)
		local d = (pc - camW.Position).Magnitude
		local px = vs.Y / (2 * math.tan(math.rad(fov) / 2))
		local br = math.clamp(fr / d * px, 20, vs.X * 0.6)
		I.blob.BackgroundColor3 = toneA
		impactX(sc, pt.X, pt.Y, u, toneA, toneB, br)
		impactLines(sc, f, pt.X, pt.Y, toneA, u, 52)
	end
end

-- the set at frame f (no bodies): the ship's take, ring and core; the planet; the beam; the landing; the burst; the sun
local function setFrame(sc: any, f: number, kitchen: boolean, camW: CFrame, dt: number, fov: number)
	-- the ship: the jaws' take, the ring's spin and its dashes, the core's glow
	local sp = sc.sp
	if sp.ship then
		local js = fxN("js", f)
		if sc.js ~= js then
			sc.js = js
			for j, list in sp.takes do
				for _, p in list do p.Transparency = if j == js then 0 else 1 end
			end
		end
		local spin = math.rad(fxN("spin", f))
		local o = STAGE * V(D.fixed.ring.origin)
		local rot = CFrame.new(o) * CFrame.Angles(spin, 0, 0)
		for p, base in sp.ringBase do p.CFrame = rot * base end
		local hk = fxN("hk", f)
		local dk = math.clamp(hk / 70, 0, 1)
		for _, d in sp.dashes or {} do
			d.p.CFrame = rot * d.base
			d.p.Color = Color3.fromRGB(60, 48, 90):Lerp(Color3.fromRGB(236, 222, 255), math.clamp(0.25 + dk, 0, 1))
		end
		local ck = fxN("ck", f)
		local cc = Color3.fromRGB(16, 11, 9):Lerp(Color3.fromRGB(92, 46, 20), math.clamp(ck / 140, 0, 1))
		for _, p in sp.cores do p.Color = cc end
		local cp = sp.coreOf and sp.coreOf[js]
		if cp and sp.coreGlow then
			local k = math.clamp(ck / 120, 0, 1)
			local d = cp.Size.X * (1.45 + 1.1 * k)
			sp.coreGlow.CFrame = CFrame.new(cp.Position)
			sp.coreBB.Size = UDim2.fromScale(d, d)
			sp.coreIm.ImageTransparency = 0.7 - 0.7 * k
			sp.coreLight.Brightness = 0.4 + 4.5 * k
		end
	end
	-- the planet (gone at the burst), its towns' glow
	local onP = fxN("planet", f) > 0.5 and not kitchen
	if sc.planetOn ~= onP then
		sc.planetOn = onP
		setShown(sp.planet.model, onP)
		limbShow(sp, onP)
	end
	if onP then
		cornerBall(sp, STAGE * V(D.fixed.planet.c), camW.Position)
		-- (the sun: its disc's way while it's up, else v10's key sun)
		local sv = fx("sun", f)
		limbAt(sp, camW, fov, if type(sv) == "table" and fxN("sunup", f) > 0.5 then V(sv).Unit else -V(D.suns[1].dir).Unit)
		-- (the towns in the shell: there nothing is behind the ball, so the ones round its far side are hidden by hand)
		local ttr = math.clamp(1 - fxN("city", f) / 4, 0, 0.9)
		local eye = camW.Position
		for _, t in sp.townList do
			if (eye - t.at):Dot(t.n) > 0 then
				t.p.Transparency = ttr
				farPut(t.p, t.cf, t.size, eye)
			elseif t.p.Transparency ~= 1 then
				t.p.Transparency = 1
			end
		end
	end
	-- the beam: out of the core at the shot, on into the planet, gone at the burst
	local F = D.fixed
	local beamOn = fxN("beam", f) > 0.5 and not kitchen
	local blen = fxN("blen", f)
	local cw = STAGE * V(F.core_fire)
	local dir = V(F.dir).Unit
	local brv = (D.fx.blen.r or {})[math.max(1, math.floor(f) - D.fx.blen.a + 1)] or 4
	local tip = cw + dir * blen
	setBar(sp.beamCore, cw, tip, brv * 0.55, beamOn and blen > 0.5, nil, camW.Position)
	setBar(sp.beamSheath, cw, tip, brv * 1.5, beamOn and blen > 0.5, 0.78, camW.Position)
	-- the landing: the hit glow, the cracks lighting as the grow passes them, the rocks lifting
	local hit = fxN("hit", f)
	sp.hitBB.Enabled = hit > 0 and not kitchen
	if hit > 0 then
		-- (in the shell with the cracks, a little nearer than them: on the ball's own surface half the glow sank into the
		-- planet, a hard arc across it once the planet had a picture)
		local tgt = STAGE * V(F.tgt)
		local d = tgt - camW.Position
		local k = farK(d.Magnitude) * 0.96
		sp.hitA.WorldPosition = camW.Position + d * k
		sp.hitBB.Size = UDim2.fromScale(hit * 2.4 * k, hit * 2.4 * k)
	end
	local grow = fxN("grow", f)
	local cnet = fxN("cnet", f) > 0.5 and not kitchen
	for _, c in sp.cracks do
		local k = if cnet then clamp01((grow - c.birth) / 0.06) else 0
		if k <= 0 then
			if c.p.Transparency ~= 1 then c.p.Transparency = 1 end
		else
			local b = c.a:Lerp(c.b, k)
			local len = (b - c.a).Magnitude
			local mid = (c.a + b) / 2
			farPut(c.p, CFrame.lookAt(mid, b, c.n), Vector3.new(c.w, c.w * 0.4, math.max(0.1, math.min(len, 2048))), camW.Position)
			c.p.Transparency = 0
		end
	end
	local boom = fxN("planet", f) < 0.5
	for _, r in sp.rocks do
		local up = math.max(0, (grow - r.birth) * 8)
		local show = cnet and grow >= r.birth and not boom
		if show then
			farPut(r.p, CFrame.new(r.at + r.d * (up * r.sp * 0.6 * F.ks * 0.3)) * CFrame.Angles(up * r.spin, up * r.spin * 0.7, 0), r.size, camW.Position)
			r.p.Transparency = 0
		elseif r.p.Transparency ~= 1 then
			r.p.Transparency = 1
		end
	end
	-- the burst: the flash, the X, the shock ring, the dust, the chunks (t9 = s since the burst's cut)
	local pc = STAGE * V(F.planet.c)
	local t9 = (f - sc.boomA) / FPS -- (s since the burst's cut)
	local fl = fxN("flash", f)
	if fl > 0 then
		setBallSize(sp.flash.p, sp.flash.m, 2 * fl)
		farPut(sp.flash.p, CFrame.new(pc), sp.flash.p.Size, camW.Position)
		sp.flash.p.Transparency = clamp01(1 - fxN("flashk", f) / 24)
	else
		sp.flash.p.Transparency = 1
	end
	local xv = fx("x", f)
	local toCam = (camW.Position - pc).Unit
	local side = toCam:Cross(Vector3.yAxis).Unit
	local upp = side:Cross(toCam).Unit
	for k2, xp in sp.xs do
		if type(xv) == "table" and xv[1] > 0 and t9 <= 1.7 then
			local ang = math.rad(if k2 == 1 then 35 else -35)
			local d = (side * math.cos(ang) + upp * math.sin(ang)).Unit
			local c0 = pc + toCam * 40 * F.ks
			local len = math.min(xv[1], 2048 * 30)
			-- (a streak longer than a part: a thin Neon bar, its mesh stretched)
			local m = xp:FindFirstChildOfClass("SpecialMesh")
			if not m then
				m = Instance.new("SpecialMesh")
				m.MeshType = Enum.MeshType.Sphere
				m.Parent = xp
			end
			local ln = math.min(len, 2000)
			;(m :: SpecialMesh).Scale = Vector3.new(len / ln, 1, 1)
			farPut(xp, CFrame.fromMatrix(c0, d, d:Cross(toCam).Unit), Vector3.new(ln, math.min(xv[2], 2000), math.min(xv[2] * 0.2, 2000)), camW.Position)
			xp.Transparency = clamp01(1 - fxN("xk", f) / 18 * 1.1)
		elseif xp.Transparency ~= 1 then
			xp.Transparency = 1
		end
	end
	local sh = fxN("shock", f)
	sp.shockBB.Enabled = sh > 0 and not kitchen
	if sh > 0 then
		sp.shockBB.Size = UDim2.fromScale(2.18 * sh, 2.18 * sh) -- (the board's ring on the line: its glow)
		sp.shockIm.ImageTransparency = 1 - clamp01(fxN("shockk", f) / 8) * 0.5
	end
	if sh > 0 and not kitchen then
		local d = (camW.Position - pc).Magnitude
		local px = d * 2 * math.tan(math.rad(fov) / 2) / math.max((workspace.CurrentCamera :: Camera).ViewportSize.Y, 200)
		local wr = 3 * px
		local seg = math.min(2 * math.pi * sh / #sp.ring * 1.03, 2048)
		local tr = 1 - clamp01(fxN("shockk", f) / 8)
		for i, rp in sp.ring do
			local a = (i - 0.5) / #sp.ring * 2 * math.pi
			local out = side * math.cos(a) + upp * math.sin(a)
			local tg = -side * math.sin(a) + upp * math.cos(a)
			farPut(rp, CFrame.fromMatrix(pc + out * sh, tg, toCam), Vector3.new(seg, wr, wr), camW.Position)
			rp.Transparency = tr
		end
	elseif sp.ring[1].Transparency ~= 1 then
		for _, rp in sp.ring do rp.Transparency = 1 end
	end
	local du = fxN("dust", f)
	for _, dd in sp.dust do
		dd.bb.Enabled = du > 0 and not kitchen
		if du > 0 then
			dd.bb.Size = UDim2.fromScale(2.6 * du * dd.k, 2.6 * du * dd.k)
			local cell = math.clamp(math.floor((t9 * FPS - dd.lag) / 3), 0, 15) -- (16 cells over 2 s)
			dd.im.ImageRectOffset = Vector2.new(cell % 4 * 128, cell // 4 * 128)
			dd.im.ImageTransparency = 1 - clamp01(fxN("dustk", f) / 7) * 0.75
			dd.im.Rotation += dt * 4 * dd.k
		end
	end
	-- (the fireball inside the dust: its 16 cells over 0.9 s, growing from the flash's size to the dust's)
	local fireOn = boom and not kitchen and t9 >= 0 and t9 < 0.9
	for _, fb in sp.fire do
		fb.bb.Enabled = fireOn
		if fireOn then
			local u = t9 / 0.9
			local cell = math.clamp(math.floor(u * 16), 0, 15)
			fb.im.ImageRectOffset = Vector2.new(cell % 4 * 256, cell // 4 * 256)
			local r = 3600 + 2400 * (1 - (1 - u) ^ 2)
			fb.bb.Size = UDim2.fromScale(2.2 * r * fb.k, 2.2 * r * fb.k)
			fb.im.ImageTransparency = clamp01(u * u * 1.1)
		end
	end
	local tt = math.max(0, t9 - 0.12)
	local chunksOn = boom and not kitchen and t9 > 0.12
	for _, ch in sp.chunks do
		if chunksOn then
			local dist = (60 + 300 * (1 - math.exp(-2.2 * tt))) * F.ks * ch.v
			farPut(ch.p, CFrame.new(pc + ch.dir * dist) * CFrame.Angles(tt * ch.dir.X * 2, tt * ch.dir.Y * 2, tt * ch.dir.Z * 2), ch.size, camW.Position)
			ch.p.Transparency = 0
		elseif ch.p.Transparency ~= 1 then
			ch.p.Transparency = 1
		end
	end
	-- the sun's disc on its rise (v10's sun, sunup, its size)
	local sun = fx("sun", f)
	local sunOn = fxN("sunup", f) > 0.5 and not kitchen and type(sun) == "table"
	sp.sunBB.Enabled = sunOn
	if sunOn then
		local dist = 30000
		sp.sunA.WorldPosition = camW.Position + V(sun).Unit * dist
		local r = dist * math.tan(math.rad(D.fixed.sun_disc_deg)) * fxN("sunsc", f)
		sp.sunBB.Size = UDim2.fromScale(r * 9, r * 9)
	end
end

function Deep.step(s: any, w: number): (string, number, boolean)
	local sc = s.scene
	local dt = math.clamp(w - (sc.lastW or w), 0, 0.1)
	sc.lastW = w
	local fr = math.min(sc.f0 + w * FPS, D.last)
	local i = math.floor(fr)
	local a = fr - i
	-- (what is on screen is the pose set last frame: the Animator applies a TimePosition at its next step. So the lens
	-- and the rest follow the previous moment and the bodies get this one - FinisherPro's rule)
	local pi_, pa = sc.prevI or i, sc.prevA or a
	sc.prevI, sc.prevA = i, a
	local f = pi_ + pa
	local shot, sa, sb = shotAt(pi_)
	local kitchen = inKitchen(pi_)
	-- the bodies on their films
	local trk, trv = sc.tracks.k, sc.tracks.v
	if trk then trk.TimePosition = math.clamp(fr / FPS, 0, math.max(0, trk.Length - 1 / 60)) end
	if trv then trv.TimePosition = math.clamp((fr - K1A) / FPS, 0, math.max(0, trv.Length - 1 / 60)) end
	showBody(sc, "k", s.kg, not kitchen and fxN("vis", f) > 0.5)
	showBody(sc, "v", s.vg, kitchen)
	-- (each on its own feet: the films stood the stock rig on the floor; a taller or shorter avatar is set right by its
	-- feet over the first frames of the scene and of the kitchen)
	local vRoot = if pi_ < K2A then sc.vRootK1 else sc.vRoot
	for who, g in { k = s.kg, v = s.vg } do
		local G = sc.gnd[who]
		local root = if who == "k" then sc.kRoot else vRoot
		local live = if who == "k" then not kitchen else kitchen
		if live and G.n < 7 then
			-- (from the third frame on: the first ones still show the pose from before the film's)
			G.n += 1
			local d = G.off + root.Position.Y - feetY(g)
			if G.n >= 3 and math.abs(d) < 2.5 then G.off = G.off + (d - G.off) * (if G.n == 3 then 1 else 0.5) end
		end
		g.root.CFrame = root + Vector3.new(0, sc.hip[who] + G.off, 0)
	end
	-- the lens
	local c, fov = lensAt(pi_, pa)
	local space = if kitchen then KITCHEN else STAGE
	local camW = space * c
	-- (the eyes: v10's lens is set off the kit body's head; here off the real head, at the same distance per its size)
	if shot == "S4_eyes" then
		local kh = D.head[pi_]
		local head = s.kg.model:FindFirstChild("Head") :: BasePart?
		if kh and head then
			local rel = CF12(kh):Inverse() * c
			local sz = head.Size.Y / 1.1
			-- (a Roblox face's eyes sit above the head's middle, v10's kit eyes on it: tilted up 3 deg they're mid-band)
			camW = head.CFrame * (CFrame.new(rel.Position * sz) * rel.Rotation) * CFrame.Angles(math.rad(3), 0, 0)
			-- (and a soft fill from the lens's side: v10's face is lit, the moon here is behind him)
			if not sc.eyeLight then
				local la = Instance.new("Attachment")
				la.Name = "JankDeepEyeFill"
				local pl = Instance.new("PointLight")
				pl.Range = 10 * sz
				pl.Brightness = 1.3
				pl.Color = Color3.fromRGB(236, 232, 255)
				pl.Shadows = false
				pl.Parent = la
				la.Parent = workspace.Terrain
				sc.eyeLight = la
				table.insert(sc.made, la)
			end
			sc.eyeLight.WorldPosition = camW.Position + camW.UpVector * (0.6 * sz)
			;(sc.eyeLight:FindFirstChildOfClass("PointLight") :: PointLight).Enabled = true
			-- (the lens sits close to the face: hair or a hat between it and the eyes is hidden for the shot)
			local eye = head.CFrame * Vector3.new(0, head.Size.Y * 0.1, -head.Size.Z * 0.45)
			local p0 = camW.Position
			sc.hairHid = sc.hairHid or {}
			for _, acc in s.kg.model:GetChildren() do
				local h = acc:IsA("Accessory") and acc:FindFirstChild("Handle")
				if h and h:IsA("BasePart") and not sc.hairHid[h] then
					-- (the segment lens-eyes against the handle's box)
					local a, b = h.CFrame:PointToObjectSpace(p0), h.CFrame:PointToObjectSpace(eye)
					local d, hs = b - a, h.Size / 2
					local t0, t1 = 0, 1
					for _, ax in { "X", "Y", "Z" } do
						local o, dd, hh = (a :: any)[ax], (d :: any)[ax], (hs :: any)[ax]
						if math.abs(dd) < 1e-6 then
							if math.abs(o) > hh then t0 = 2 end
						else
							local u0, u1 = (-hh - o) / dd, (hh - o) / dd
							if u0 > u1 then u0, u1 = u1, u0 end
							t0, t1 = math.max(t0, u0), math.min(t1, u1)
						end
					end
					if t0 <= t1 then sc.hairHid[h] = true; h.LocalTransparencyModifier = 1 end
				end
			end
		end
	end
	local cam = workspace.CurrentCamera :: Camera
	cam.CameraType = Enum.CameraType.Scriptable
	if not sc.fovModeWas then sc.fovModeWas = cam.FieldOfViewMode end
	if cam.FieldOfViewMode ~= Enum.FieldOfViewMode.Vertical then cam.FieldOfViewMode = Enum.FieldOfViewMode.Vertical end
	cam.CFrame = camW
	cam.FieldOfView = fov
	-- the shot's light (on the cut)
	if sc.shotNow ~= shot then
		sc.shotNow = shot
		lookFor(sc, shot)
		if sc.bandT then sc.bandT.Visible = shot == "S4_eyes"; sc.bandB.Visible = shot == "S4_eyes" end
		if sc.eyeLight and shot ~= "S4_eyes" then (sc.eyeLight:FindFirstChildOfClass("PointLight") :: PointLight).Enabled = false end
		if sc.hairHid and shot ~= "S4_eyes" then
			for h in sc.hairHid do if h.Parent then h.LocalTransparencyModifier = 0 end end
			sc.hairHid = nil
		end
		-- (the kitchen: K1 in the mirrored room, K2-K3 in the room - each drawn only for its own shots)
		local kit = sc.kit
		local roomOn = kitchen and shot ~= "K1_cook"
		local mirOn = shot == "K1_cook"
		if sc.roomOn ~= roomOn then sc.roomOn = roomOn; setShown(kit.room.model, roomOn) end
		if sc.mirOn ~= mirOn then sc.mirOn = mirOn; setShown(kit.mirror.model, mirOn) end
		if CFG.bowl and (shot == "S4_eyes") then pcall(ownSound, sc, CFG.bowl.id, CFG.bowl.vol) end
	end
	local L = game:GetService("Lighting")
	if kitchen then
		local kf = pi_ - K1A + 1
		local g = K.glow[kf]
		local lt = K.light[kf]
		local mir = shot == "K1_cook"
		-- the gold light through the window (energy, from, toward), the room's fill, the steam, the sky ring
		if g then
			local gp = V(g, 1)
			local gd = V(g, 4)
			sc.kl.glowA.WorldCFrame = KITCHEN * CFrame.lookAt(gp, gp + gd)
			sc.kl.glow.Brightness = math.clamp(g[1] / 2922, 0, 1) * 6
		end
		if lt then
			sc.kl.lamp.Brightness = lt[1] / 30 * 1.4
			sc.kl.steam.Enabled = lt[2] > 0.5
			local srk = math.clamp(lt[3] / 14.3, 0, 1)
			local halo = math.clamp(lt[4] / 3.85, 0, 1)
			local ringCol = Color3.fromRGB(70, 56, 40):Lerp(Color3.fromRGB(255, 221, 170), srk)
			for _, p in (if mir then sc.kit.mirror else sc.kit.room).byMat.skyring or {} do p.Color = ringCol end
			sc.kl.srIm.ImageTransparency = 1 - 0.85 * halo
			sc.kl.srBB.Brightness = 0.5 + 3 * halo
			if sc.dof and lt[6] and lt[6] > 0 then
				-- (v10's focus distance; the f-stop as how soft the far side goes)
				sc.dof.FocusDistance = lt[6]
				sc.dof.InFocusRadius = math.clamp(lt[6] * 0.35, 0.6, 6)
				sc.dof.FarIntensity = math.clamp(1.4 / (lt[5] or 2.8), 0.1, 0.6)
				sc.dof.NearIntensity = 0.3
			end
		end
		local sky = KITCHEN * V(K.skyring)
		local pot = V(K.pot) + Vector3.new(0, 1.2, 0)
		local lamp = V(K.lamp)
		if mir then sky, pot, lamp = KITCHEN * mirP(V(K.skyring)), mirP(pot), mirP(lamp) end
		sc.kl.skyA.WorldPosition = sky
		sc.kl.steamA.WorldPosition = KITCHEN * pot
		sc.kl.lampA.WorldPosition = KITCHEN * lamp
		-- the spoon in the stirring hand (K1's film is mirrored: the other hand, the grip mirrored too)
		local sp = sc.kit.spoon
		if sp then
			local arm = s.vg.model:FindFirstChild(if mir then "RightLowerArm" else "LeftLowerArm") :: BasePart?
			if arm then
				local rel = CF12(K.spoonrel)
				if mir then
					local p, x, y, z = rel.Position, rel.XVector, rel.YVector, rel.ZVector
					local function fl(v: Vector3): Vector3 return Vector3.new(-v.X, v.Y, v.Z) end
					rel = CFrame.fromMatrix(fl(p), -fl(x), fl(y), fl(z))
				end
				local wrist = arm.CFrame * CFrame.new(0, -arm.Size.Y / 2, 0)
				sp.CFrame = wrist * rel
				sp.Transparency = 0
			end
		end
	else
		if sc.kit.spoon then sc.kit.spoon.Transparency = 1 end
		sc.kl.steam.Enabled = false
		sc.kl.glow.Brightness = 0
		sc.kl.lamp.Brightness = 0
	end
	-- the roof's lights on him: the rim (behind him from the lens), the practical, the dawn's side light
	if not kitchen then
		local ut = s.kg.model:FindFirstChild("UpperTorso") :: BasePart?
		local rimv = fx("rim", f)
		local prv = fx("pract", f)
		local dwv = fx("dawn", f)
		if ut then
			local away = (ut.Position - camW.Position)
			away = Vector3.new(away.X, 0, away.Z)
			away = if away.Magnitude > 1e-3 then away.Unit else Vector3.xAxis
			sc.ll.rimA.WorldPosition = ut.Position + away * 3.2 + Vector3.new(0, 1.6, 0)
			if type(rimv) == "table" then
				sc.ll.rim.Brightness = math.clamp(rimv[1] / 160, 0, 6) * 1.2
				sc.ll.rim.Color = Color3.new(rimv[2], rimv[3], rimv[4])
			end
			if type(prv) == "table" then
				sc.ll.prA.WorldPosition = STAGE * V(prv, 1)
				sc.ll.pr.Brightness = prv[1] / 60 * 0.9
			end
			if type(dwv) == "table" then
				local d = V(dwv, 1).Unit
				local from = ut.Position - d * 14
				sc.ll.dwA.WorldCFrame = CFrame.lookAt(from, ut.Position)
				sc.ll.dw.Brightness = dwv[1] * 0.7
			end
		end
		-- (the key's strength: v10's two suns, the warm one as Roblox's light; while the sun is up never under 1.5 - v10's
		-- far and roof shots ran it at 0.72, which Blender's exposure made a lit deck and Roblox's light leaves dark)
		local sv = fx("suns", f)
		if type(sv) == "table" then L.Brightness = 1.1 * keyK() * (if fxN("sunup", f) > 0.5 then math.max(sv[1], 1.5) else sv[1]) end
	end
	setFrame(sc, f, kitchen, camW, dt, fov)
	-- the impact frames, the sounds on their frames
	impactAt(sc, s, pi_, shot, sa, sb, camW, fov)
	for _, q in CFG.cues do
		if not sc.cued[q] and f >= q[1] and q[1] >= sc.f0 then
			sc.cued[q] = true
			pcall(ownSound, sc, q[2], q[3])
		end
	end
	if CFG.bowl and not sc.lockRung and f >= D.fixed.s5a + D.fixed.lock and D.fixed.s5a + D.fixed.lock >= sc.f0 then
		sc.lockRung = true
		pcall(ownSound, sc, CFG.bowl.id, CFG.bowl.vol * 0.66)
	end
	if RunService:IsStudio() then
		workspace:SetAttribute("DeepDebug", ("f%.1f %s cam %.0f,%.0f,%.0f fov %.1f js %d"):format(f, shot, c.Position.X, c.Position.Y, c.Position.Z, fov, sc.js or -1))
	end
	local u = clamp01((f - sa) / math.max(1, sb - sa))
	return shot, u, shot == "S8_after"
end

function Deep.hitNow(s: any): boolean
	return s.scene ~= nil and s.scene.hitOn == true
end

-- the grade: v10's (near neutral, a touch warm in space), the hush before the shot (the frame dims toward the core)
function Deep.grade(s: any): any
	local sc = s.scene
	if not sc then return nil end
	local f = (sc.prevI or 0) + (sc.prevA or 0)
	local shot, a, b = shotAt(f)
	local u = clamp01((f - a) / math.max(1, b - a))
	if shot == "S6_charge" and u > 0.86 then
		local k = smooth((u - 0.86) / 0.14)
		return { tint = Color3.fromRGB(255, 246, 236), sat = -0.1, con = 0.12 + 0.1 * k, bright = -0.18 - 0.22 * k }
	end
	if string.sub(shot, 1, 1) == "K" then
		return { tint = Color3.fromRGB(255, 244, 230), sat = -0.04, con = 0.06, bright = 0 }
	end
	return { tint = Color3.fromRGB(250, 246, 255), sat = -0.06, con = 0.08, bright = 0 }
end

function Deep.barsIn(s: any): number?
	return CFG.barsIn
end

function Deep.stop(s: any)
	local sc = s.scene
	if not sc then return end
	s.scene = nil
	playing = false
	for _, tr in sc.tracks do pcall(function() tr:Stop(0) end) end
	if sc.fovModeWas then pcall(function() (workspace.CurrentCamera :: Camera).FieldOfViewMode = sc.fovModeWas end) end
	for _, snd in sc.sounds or {} do
		if snd.Parent then
			TweenService:Create(snd, TweenInfo.new(0.3), { Volume = 0 }):Play()
			task.delay(0.35, function() snd:Destroy() end)
		end
	end
	local bed = sc.bed
	if bed and bed.Parent then
		TweenService:Create(bed, TweenInfo.new(0.3), { Volume = 0 }):Play()
		task.delay(0.35, function() bed:Destroy() end)
	end
	restoreLook(sc)
	for _, inst in sc.made do pcall(function() inst:Destroy() end) end
	for _, a in sc.atts or {} do pcall(function() a:Destroy() end) end
	if sc.gui then sc.gui:Destroy() end
	if sc.folder then sc.folder:Destroy() end
end

-- (Studio: the pieces alone, for a look without the rest - Deep._build(), Deep._clear())
function Deep._build(): any
	local folder = Instance.new("Folder")
	folder.Name = "JankFinisherStage"
	folder.Parent = workspace
	local nw: any = { folder = folder }
	buildAll(nw, nil)
	nw.sp.planet.model.Parent = folder
	setShown(folder, true)
	return nw
end
-- (Studio: the lens and the set at frame f, no bodies - an Edit-mode look at a shot; with the shot's light when look)
function Deep._at(nw: any, f: number, look: boolean?): (CFrame, number)
	for _, sh in D.shots do if sh[1] == "F2_boom" then nw.boomA = sh[2] end end
	local i = math.floor(f)
	local c, fov = lensAt(i, f - i)
	local kitchen = inKitchen(i)
	local camW = (if kitchen then KITCHEN else STAGE) * c
	local shot = shotAt(i)
	setShown(nw.kit.room.model, kitchen and shot ~= "K1_cook")
	setShown(nw.kit.mirror.model, shot == "K1_cook")
	setFrame(nw, f, kitchen, camW, 0, fov)
	if look then
		if not nw.lookWas then applyLook(nw) end
		lookFor(nw, shot)
	end
	return camW, fov
end
function Deep._unlook(nw: any) restoreLook(nw) end
Deep.STAGE, Deep.KITCHEN, Deep.CFG = STAGE, KITCHEN, CFG
Deep._solveLight = solveLight

return Deep
