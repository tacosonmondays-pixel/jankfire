--!strict
-- HOLLOWFRAME's part registry (bible sections 4, 5, 6 and 8; roblox/docs/HOLLOWFRAME.md section 3): the three
-- prototype families (LIGHT, MEDIUM, HEAVY) of every slot, and the first two weapons. One table per part:
--   id, kind (the slot kind it fills: HEAD CORE WAIST ARM LEGS BOOSTER GEN WEAPON), family, name, desc, stats, segs
--   segs[key] = { size, mount, sockets, shells, spots, ch, shape, hide }   (shared/HollowRig builds them)
--     size     the segment's own box: the hit box and the bare frame
--     mount    the incoming Mount attachment (where this segment plugs into its parent's socket), segment space
--     sockets  outgoing sockets by registry name (NeckSocket, Shoulder_L/R, ElbowSocket, WristSocket, WaistSocket,
--              Hip_L/R, KneeSocket, AnkleSocket, BackMount, WeaponMount)
--     shells   armour, housings and lights welded on: { shape = Block/Cyl/Wedge/Ball, size, cf, ch = paint channel }
--     spots    effect points (Eye, Nozzle1.., Muzzle, Tube1..)
-- Arms and legs are drawn as the RIGHT side (+X outward); HollowRig mirrors them for the left. An arm's or leg's
-- mount sits a little INSIDE its own centre on heavier parts: that is its adapter, so a heavy arm clears any core.
-- This is a graybox: blocks, wedges and cylinders standing in for the Blender part families (docs section 7).
-- Numbers are first-pass targets for the slice, tuned in play (bible: "All numbers ... are proposed design targets").
local V, C, A = Vector3.new, CFrame.new, CFrame.Angles
local R90 = math.pi / 2

local function bx(sx: number, sy: number, sz: number, x: number, y: number, z: number, ch: string?, rot: CFrame?): any
	return { size = V(sx, sy, sz), cf = C(x, y, z) * (rot or CFrame.identity), ch = ch or "primary" }
end
local function wd(sx: number, sy: number, sz: number, x: number, y: number, z: number, ch: string?, rot: CFrame?): any
	return { shape = "Wedge", size = V(sx, sy, sz), cf = C(x, y, z) * (rot or CFrame.identity), ch = ch or "primary" }
end
-- a cylinder `len` long along axis X, Y or Z
local function cy(len: number, dia: number, x: number, y: number, z: number, axis: string, ch: string?): any
	local rot = if axis == "Y" then A(0, 0, R90) elseif axis == "Z" then A(0, R90, 0) else CFrame.identity
	return { shape = "Cyl", size = V(len, dia, dia), cf = C(x, y, z) * rot, ch = ch or "frame" }
end
-- both sides of a centred part at once (heads, cores, waists, packs: they aren't mirrored as a whole)
local function pair(list: { any }, make: (number) -> any)
	table.insert(list, make(1)); table.insert(list, make(-1))
end
-- an exhaust spot: the flame leaves along the spot's -Y, tipped back a little
local function nozzle(x: number, y: number, z: number): CFrame return C(x, y, z) * A(math.rad(-18), 0, 0) end
-- a hand's weapon socket: the weapon's barrel (-Z) runs down the forearm (-Y), so a raised forearm aims it
local function grip(y: number, z: number): CFrame return C(0, y, z) * A(-R90, 0, 0) end

local P = {}
P.list = {} :: { any }
P.byId = {} :: { [string]: any }
local function add(def: any) table.insert(P.list, def); P.byId[def.id] = def end
P.FAMILIES = { "light", "medium", "heavy" }
P.FAMILY_NAME = { light = "LIGHT", medium = "MEDIUM", heavy = "HEAVY" } :: { [string]: string }

-- ================================================================== HEADS (sensors: lock range and lock time)
do
	local sh = {
		bx(2.7, 0.9, 0.5, 0, 0.1, -1.4, "frame"),
		cy(0.35, 0.9, 0, 0.12, -1.62, "Z", "emissive"),
		wd(0.6, 0.7, 2.2, 0, 1.55, 0.2, "secondary"),
		bx(2.0, 1.7, 0.6, 0, -0.1, 1.6, "secondary"),
		bx(0.15, 1.6, 0.15, 1.1, 1.8, 0.9, "frame"),
	}
	pair(sh, function(s) return bx(0.45, 1.9, 2.4, 1.45 * s, -0.1, 0.1, "primary") end)
	add({ id = "H_M", kind = "HEAD", family = "medium", name = "CYCLOPS", desc = "Standard single-eye sensor. Balanced lock range and speed.",
		stats = { weight = 320, ap = 750, en = 36, lockRange = 600, lockTime = 0.9 },
		segs = { Head = { size = V(2.6, 2.4, 2.8), ch = "secondary", mount = C(0, -1.2, 0.1), shells = sh, spots = { Eye = C(0, 0.12, -1.85) } } } })
end
do
	local sh = {
		wd(2.2, 1.0, 1.4, 0, 0.6, -1.0, "primary"),
		bx(1.8, 0.7, 1.2, 0, -0.6, -1.0, "frame"),
	}
	pair(sh, function(s) return bx(0.7, 0.18, 0.2, 0.55 * s, 0.0, -1.38, "emissive") end)
	pair(sh, function(s) return bx(0.12, 2.2, 0.12, 0.7 * s, 1.5, 0.9, "frame", A(math.rad(-22), 0, 0)) end)
	pair(sh, function(s) return wd(0.3, 1.0, 1.8, 1.2 * s, 0.3, 0.4, "secondary") end)
	add({ id = "H_L", kind = "HEAD", family = "light", name = "WASP", desc = "Lightweight targeting head. Fastest lock, shortest range.",
		stats = { weight = 220, ap = 500, en = 30, lockRange = 520, lockTime = 0.6 },
		segs = { Head = { size = V(2.2, 2.0, 2.6), ch = "secondary", mount = C(0, -1.0, 0.2), shells = sh, spots = { Eye = C(0, 0, -1.5) } } } })
end
do
	local sh = {
		bx(3.4, 1.6, 3.4, 0, 0.55, 0.1, "primary"),
		bx(2.2, 0.3, 0.25, 0, 0.0, -1.62, "emissive"),
		bx(2.8, 1.2, 0.6, 0, -0.55, -1.4, "secondary"),
		bx(3.6, 0.5, 0.8, 0, 0.6, -1.6, "primary"),
	}
	pair(sh, function(s) return bx(0.5, 2.0, 2.8, 1.75 * s, -0.1, 0.1, "primary") end)
	add({ id = "H_H", kind = "HEAD", family = "heavy", name = "SENTINEL", desc = "Reinforced head. Heavy armour, slower lock.",
		stats = { weight = 480, ap = 1100, en = 48, lockRange = 560, lockTime = 1.15 },
		segs = { Head = { size = V(3.0, 2.4, 3.0), ch = "frame", mount = C(0, -1.2, 0.2), shells = sh, spots = { Eye = C(0, 0, -1.8) } } } })
end

-- ================================================================== CORES (UpperTorso: armour, heat capacity, stability)
do
	local sh = {
		bx(6.2, 2.8, 0.7, 0, 1.0, -2.25, "primary"),
		wd(5.4, 0.9, 1.0, 0, 2.6, -1.9, "primary"),
		bx(4.6, 1.8, 0.6, 0, -1.6, -2.2, "secondary"),
		bx(2.2, 1.9, 0.25, 0, 1.0, -2.66, "frame"),
		cy(1.0, 3.0, 0, 3.0, 0, "Y", "frame"),
		bx(5.8, 4.4, 0.6, 0, 0, 2.25, "secondary"),
		bx(0.8, 0.25, 0.2, -2.1, 2.05, -2.66, "emissive"),
	}
	pair(sh, function(s) return bx(1.8, 1.6, 3.8, 2.7 * s, 2.5, 0.1, "primary") end)
	pair(sh, function(s) return bx(0.4, 2.6, 2.6, 3.4 * s, -0.4, 0, "frame") end)
	pair(sh, function(s) return bx(0.45, 0.3, 2.2, 3.42 * s, 0.6, 0, "accent") end)
	add({ id = "C_M", kind = "CORE", family = "medium", name = "VANGUARD", desc = "Balanced core. Even armour, heat capacity and stability.",
		stats = { weight = 2100, ap = 2200, en = 100, heatCap = 100, stab = 220 },
		segs = { UpperTorso = { size = V(6.6, 6.0, 4.2), mount = C(0, -3.0, 0), shells = sh,
			sockets = { NeckSocket = C(0, 3.0, -0.2), Shoulder_R = C(4.5, 1.6, 0), Shoulder_L = C(-4.5, 1.6, 0), BackMount = C(0, 0.6, 2.1) } } } })
end
do
	local sh = {
		wd(4.6, 2.4, 1.4, 0, 1.4, -2.3, "primary"),
		bx(4.0, 2.4, 0.5, 0, -0.6, -2.0, "secondary"),
		bx(3.6, 1.4, 3.0, 0, -2.6, 0, "frame"),
		bx(4.6, 4.6, 0.5, 0, 0.4, 2.0, "secondary"),
		cy(0.8, 2.4, 0, 3.0, 0, "Y", "frame"),
		bx(0.3, 1.8, 0.2, 1.0, -0.6, -2.3, "accent"),
	}
	pair(sh, function(s) return wd(0.4, 1.8, 2.6, 2.6 * s, 3.4, 0.4, "primary") end)
	add({ id = "C_L", kind = "CORE", family = "light", name = "NEEDLE", desc = "Narrow light core. Low weight, low stability.",
		stats = { weight = 1400, ap = 1600, en = 80, heatCap = 90, stab = 150 },
		segs = { UpperTorso = { size = V(5.4, 6.0, 3.6), mount = C(0, -3.0, 0), shells = sh,
			sockets = { NeckSocket = C(0, 3.0, -0.1), Shoulder_R = C(3.9, 1.8, 0), Shoulder_L = C(-3.9, 1.8, 0), BackMount = C(0, 0.8, 1.8) } } } })
end
do
	local sh = {
		bx(7.4, 3.6, 1.0, 0, 0.6, -2.8, "primary"),
		bx(6.4, 1.8, 0.8, 0, -2.0, -2.7, "secondary"),
		bx(7.0, 0.8, 4.6, 0, 3.3, 0, "primary"),
		bx(3.2, 1.2, 3.0, 0, 3.4, 0.2, "frame"),
		bx(6.8, 4.8, 0.8, 0, 0, 2.8, "secondary"),
	}
	pair(sh, function(s) return bx(0.8, 4.6, 4.4, 3.9 * s, -0.2, 0, "primary") end)
	pair(sh, function(s) return bx(0.85, 0.4, 3.0, 3.95 * s, 1.2, 0, "frame") end)
	pair(sh, function(s) return bx(0.86, 0.25, 2.4, 3.96 * s, 0.6, 0, "accent") end)
	add({ id = "C_H", kind = "CORE", family = "heavy", name = "BASTION", desc = "Reinforced heavy core. Most armour and stability.",
		stats = { weight = 3200, ap = 3000, en = 130, heatCap = 120, stab = 320 },
		segs = { UpperTorso = { size = V(7.6, 6.2, 5.0), mount = C(0, -3.1, 0), shells = sh,
			sockets = { NeckSocket = C(0, 3.1, -0.3), Shoulder_R = C(4.8, 1.6, 0), Shoulder_L = C(-4.8, 1.6, 0), BackMount = C(0, 0.4, 2.5) } } } })
end

-- ================================================================== WAISTS (LowerTorso: the rotary joint and the hips)
do
	local sh = { cy(0.9, 3.8, 0, 1.0, 0, "Y", "frame"), bx(3.4, 1.6, 0.6, 0, -0.4, -1.8, "primary"), bx(3.6, 1.4, 0.6, 0, -0.2, 1.8, "secondary") }
	pair(sh, function(s) return bx(0.4, 2.0, 2.6, 3.5 * s, -0.9, 0, "primary") end)
	add({ id = "W_M", kind = "WAIST", family = "medium", name = "PIVOT M", desc = "Standard waist. Even twist speed and hip width.",
		stats = { weight = 600, ap = 450, en = 20, twist = 1.0 },
		segs = { LowerTorso = { size = V(4.4, 2.4, 3.2), mount = C(0, 0, 0), shells = sh,
			sockets = { WaistSocket = C(0, 1.2, 0), Hip_R = C(1.9, -0.7, 0), Hip_L = C(-1.9, -0.7, 0) } } } })
end
do
	local sh = { cy(0.8, 3.0, 0, 0.9, 0, "Y", "frame"), bx(2.8, 1.4, 0.5, 0, -0.4, -1.55, "primary") }
	pair(sh, function(s) return wd(0.3, 1.6, 2.0, 3.0 * s, -0.8, 0, "primary") end)
	add({ id = "W_L", kind = "WAIST", family = "light", name = "PIVOT L", desc = "Light waist. Fast twist, narrow hips.",
		stats = { weight = 400, ap = 300, en = 15, twist = 1.25 },
		segs = { LowerTorso = { size = V(3.8, 2.2, 2.8), mount = C(0, 0, 0), shells = sh,
			sockets = { WaistSocket = C(0, 1.1, 0), Hip_R = C(1.7, -0.6, 0), Hip_L = C(-1.7, -0.6, 0) } } } })
end
do
	local sh = { cy(1.0, 4.6, 0, 1.1, 0, "Y", "frame"), bx(4.6, 2.0, 0.9, 0, -0.4, -2.2, "primary"), bx(4.6, 1.8, 0.8, 0, -0.3, 2.2, "secondary") }
	pair(sh, function(s) return bx(0.6, 2.4, 3.2, 4.4 * s, -1.0, 0, "primary") end)
	add({ id = "W_H", kind = "WAIST", family = "heavy", name = "PIVOT H", desc = "Heavy waist. Slow twist, wide stance.",
		stats = { weight = 900, ap = 650, en = 28, twist = 0.8 },
		segs = { LowerTorso = { size = V(5.2, 2.6, 3.8), mount = C(0, 0, 0), shells = sh,
			sockets = { WaistSocket = C(0, 1.3, 0), Hip_R = C(2.4, -0.8, 0), Hip_L = C(-2.4, -0.8, 0) } } } })
end

-- ================================================================== ARMS (one per side: handling, recoil control)
add({ id = "A_M", kind = "ARM", family = "medium", name = "BRACE", desc = "Standard arm. Even aim speed and recoil control.",
	stats = { weight = 950, ap = 750, en = 60, handling = 1.0, recoil = 1.0 },
	segs = {
		UpperArm = { size = V(2.2, 3.8, 2.2), mount = C(-0.3, 1.5, 0), sockets = { ElbowSocket = C(0, -1.7, 0) }, spots = { ArmorMount = C(0.5, 1.9, 0) },
			shells = { bx(3.0, 1.8, 3.4, 0.5, 1.9, 0, "primary"), wd(3.0, 0.6, 3.4, 0.5, 3.1, 0, "primary"), cy(1.6, 2.0, -0.4, 1.5, 0, "X", "frame"), bx(0.4, 2.2, 1.8, 1.2, -0.4, 0, "secondary") } },
		LowerArm = { size = V(2.6, 3.8, 2.6), mount = C(0, 1.7, 0), sockets = { WristSocket = C(0, -1.8, 0) },
			shells = { cy(2.8, 1.6, 0, 1.7, 0, "X", "frame"), bx(3.0, 2.6, 2.9, 0.1, -0.3, -0.05, "primary"), bx(2.2, 2.0, 0.35, 0, -0.3, -1.55, "secondary"), bx(0.2, 1.8, 1.4, 1.62, -0.3, 0.2, "accent") } },
		Hand = { size = V(1.8, 1.8, 1.8), mount = C(0, 0.8, 0), sockets = { WeaponMount = grip(-0.4, -0.3) },
			shells = { bx(1.9, 0.7, 1.3, 0, -0.6, -0.4, "frame"), bx(1.6, 1.2, 0.4, 0, 0, 0.85, "primary"), bx(0.5, 1.0, 0.6, -0.85, -0.2, -0.3, "frame") } },
	} })
add({ id = "A_L", kind = "ARM", family = "light", name = "REED", desc = "Light arm. Fast aim, more recoil.",
	stats = { weight = 650, ap = 500, en = 50, handling = 1.25, recoil = 0.8 },
	segs = {
		UpperArm = { size = V(1.8, 3.8, 1.8), mount = C(0, 1.5, 0), sockets = { ElbowSocket = C(0, -1.8, 0) }, spots = { ArmorMount = C(0.4, 2.0, 0) },
			shells = { wd(2.2, 1.2, 2.6, 0.4, 2.0, 0, "primary"), wd(0.3, 1.6, 2.0, 1.4, 2.4, 0.6, "secondary"), cy(1.4, 1.6, -0.3, 1.5, 0, "X", "frame") } },
		LowerArm = { size = V(2.0, 3.8, 2.0), mount = C(0, 1.7, 0), sockets = { WristSocket = C(0, -1.8, 0) },
			shells = { cy(2.2, 1.3, 0, 1.7, 0, "X", "frame"), bx(2.3, 2.6, 2.2, 0.05, -0.4, 0, "primary"), wd(0.3, 2.6, 1.0, 1.2, -0.2, 0.6, "secondary") } },
		Hand = { size = V(1.5, 1.6, 1.5), mount = C(0, 0.7, 0), sockets = { WeaponMount = grip(-0.35, -0.25) },
			shells = { bx(1.6, 0.6, 1.1, 0, -0.5, -0.35, "frame"), bx(1.3, 1.0, 0.3, 0, 0, 0.7, "primary") } },
	} })
add({ id = "A_H", kind = "ARM", family = "heavy", name = "RAM", desc = "Heavy arm. Slow aim, steady under recoil.",
	stats = { weight = 1400, ap = 1050, en = 80, handling = 0.8, recoil = 1.3 },
	segs = {
		UpperArm = { size = V(2.8, 3.8, 2.8), mount = C(-0.6, 1.4, 0), sockets = { ElbowSocket = C(0, -1.7, 0) }, spots = { ArmorMount = C(0.7, 2.0, 0) },
			shells = { bx(3.8, 2.4, 4.0, 0.7, 2.0, 0, "primary"), bx(4.0, 0.5, 4.2, 0.7, 0.75, 0, "secondary"), cy(2.0, 2.6, -0.5, 1.4, 0, "X", "frame"), bx(0.5, 2.4, 2.4, 1.6, -0.6, 0, "secondary") } },
		LowerArm = { size = V(3.2, 4.0, 3.2), mount = C(0, 1.8, 0), sockets = { WristSocket = C(0, -1.9, 0) },
			shells = { cy(3.4, 2.0, 0, 1.8, 0, "X", "frame"), bx(3.8, 3.0, 3.6, 0.15, -0.3, 0, "primary"), bx(3.0, 2.6, 0.5, 0, -0.3, -1.95, "secondary"), bx(0.25, 2.0, 1.8, 2.05, -0.3, 0.3, "frame") } },
		Hand = { size = V(2.2, 2.0, 2.2), mount = C(0, 0.9, 0), sockets = { WeaponMount = grip(-0.4, -0.35) },
			shells = { bx(2.3, 0.8, 1.6, 0, -0.65, -0.5, "frame"), bx(2.0, 1.4, 0.5, 0, 0, 1.05, "primary") } },
	} })

-- ================================================================== LEGS (load capacity, ground speed, turning, landing)
add({ id = "L_M", kind = "LEGS", family = "medium", name = "STRIDE", desc = "Standard biped legs. Even speed, load and landing.",
	stats = { weight = 2600, ap = 1900, en = 70, load = 9000, speed = 34, accel = 120, brake = 160, turn = 230, stab = 230, land = 1.0, jump = 1.0 },
	segs = {
		UpperLeg = { size = V(2.6, 5.0, 2.6), mount = C(-0.1, 2.3, 0), sockets = { KneeSocket = C(0, -2.3, 0) },
			shells = { cy(2.6, 2.2, 0, 2.3, 0, "X", "frame"), bx(2.9, 3.2, 2.9, 0, -0.2, -0.05, "primary"), bx(2.0, 2.6, 0.4, 0, -0.2, -1.6, "secondary"), bx(0.4, 3.6, 0.6, 1.45, -0.2, 0.7, "frame") } },
		LowerLeg = { size = V(3.0, 5.6, 3.0), mount = C(0, 2.55, 0), sockets = { AnkleSocket = C(0, -2.55, 0) },
			shells = { wd(2.4, 1.5, 1.3, 0, 2.4, -1.5, "primary"), bx(3.2, 3.8, 3.3, 0, -0.3, -0.05, "primary"), bx(2.4, 3.2, 0.4, 0, -0.5, -1.8, "secondary"), bx(2.2, 2.8, 1.3, 0, 0.6, 1.75, "secondary"), bx(1.4, 0.3, 0.2, 0, 1.4, 2.45, "accent") } },
		Foot = { size = V(3.0, 1.4, 4.4), mount = C(0, 1.0, 0.4),
			shells = { cy(2.6, 1.5, 0, 1.0, 0.4, "X", "frame"), wd(3.2, 1.0, 1.8, 0, -0.1, -1.6, "primary"), bx(2.6, 1.2, 1.2, 0, -0.1, 2.0, "frame"), bx(3.2, 0.3, 4.6, 0, -0.75, 0, "frame") } },
	} })
add({ id = "L_L", kind = "LEGS", family = "light", name = "SPRING", desc = "Light biped legs. Fast, quick to turn, low load.",
	stats = { weight = 1800, ap = 1300, en = 55, load = 6500, speed = 40, accel = 160, brake = 220, turn = 300, stab = 150, land = 0.8, jump = 1.15 },
	segs = {
		UpperLeg = { size = V(2.2, 5.4, 2.2), mount = C(0, 2.5, 0), sockets = { KneeSocket = C(0, -2.5, 0) },
			shells = { cy(2.2, 1.8, 0, 2.5, 0, "X", "frame"), bx(2.4, 3.0, 2.4, 0, -0.3, 0, "primary"), wd(0.3, 2.4, 1.2, 0.8, 0.2, -1.3, "secondary") } },
		LowerLeg = { size = V(2.4, 6.0, 2.4), mount = C(0, 2.75, 0), sockets = { AnkleSocket = C(0, -2.75, 0) },
			shells = { wd(2.0, 1.4, 1.2, 0, 2.6, -1.25, "primary"), bx(2.6, 3.6, 2.6, 0, -0.4, 0, "primary"), wd(0.3, 2.6, 1.6, 0, 0.8, 1.5, "secondary") } },
		Foot = { size = V(2.4, 1.2, 4.0), mount = C(0, 0.9, 0.5),
			shells = { cy(2.0, 1.3, 0, 0.9, 0.5, "X", "frame"), wd(2.6, 0.9, 1.6, 0, -0.1, -1.4, "primary"), wd(1.0, 0.9, 1.2, 0, -0.1, 2.2, "frame", A(0, math.pi, 0)) } },
	} })
add({ id = "L_H", kind = "LEGS", family = "heavy", name = "COLUMN", desc = "Heavy biped legs. Highest load, slow to turn and stop.",
	stats = { weight = 3800, ap = 2600, en = 95, load = 13500, speed = 27, accel = 80, brake = 95, turn = 150, stab = 330, land = 1.4, jump = 0.85 },
	segs = {
		UpperLeg = { size = V(3.2, 4.6, 3.2), mount = C(-0.4, 2.1, 0), sockets = { KneeSocket = C(0, -2.1, 0) },
			shells = { cy(3.2, 2.8, 0, 2.1, 0, "X", "frame"), bx(3.6, 3.2, 3.6, 0, -0.2, 0, "primary"), bx(2.8, 2.8, 0.5, 0, -0.2, -2.0, "secondary"), bx(0.5, 3.4, 3.0, 1.95, -0.2, 0, "secondary") } },
		LowerLeg = { size = V(3.6, 5.4, 3.6), mount = C(0, 2.45, 0), sockets = { AnkleSocket = C(0, -2.45, 0) },
			shells = { bx(3.0, 1.6, 1.4, 0, 2.3, -1.9, "primary"), bx(4.0, 4.0, 4.0, 0, -0.3, 0, "primary"), bx(3.2, 3.4, 0.5, 0, -0.4, -2.2, "secondary"), bx(3.0, 3.0, 1.5, 0, 0.5, 2.3, "secondary") } },
		Foot = { size = V(3.8, 1.6, 5.0), mount = C(0, 1.1, 0.4),
			shells = { cy(3.2, 2.0, 0, 1.1, 0.4, "X", "frame"), bx(4.0, 1.2, 1.6, 0, -0.1, -1.9, "primary"), bx(3.4, 1.4, 1.4, 0, -0.05, 2.2, "frame"), bx(4.0, 0.35, 5.2, 0, -0.85, 0, "frame") } },
	} })

-- ================================================================== BOOSTERS (Backpack: boost, quick boost, vertical)
do
	local sh = { bx(1.0, 3.8, 1.4, 0, 0.4, 0.4, "primary") }
	pair(sh, function(s) return bx(1.7, 3.4, 2.0, 1.45 * s, -0.3, 0.6, "secondary") end)
	pair(sh, function(s) return cy(1.4, 1.5, 1.45 * s, -2.55, 0.8, "Y", "frame") end)
	pair(sh, function(s) return wd(0.4, 1.4, 1.6, 2.4 * s, 1.6, 0.6, "primary") end)
	pair(sh, function(s) return cy(0.2, 1.2, 1.45 * s, -3.3, 0.8, "Y", "emissive") end)
	add({ id = "B_M", kind = "BOOSTER", family = "medium", name = "TWIN THRUSTER", desc = "Balanced pack. Even boost, quick boost and lift.",
		stats = { weight = 700, en = 110, boost = 88, qb = 190, thrust = 200, up = 50, upAcc = 120, drain = 85, upDrain = 220, qbCost = 160, qbHeat = 9 },
		segs = { Backpack = { size = V(4.6, 4.2, 2.0), ch = "frame", mount = C(0, 0, -1.0), shells = sh,
			spots = { Nozzle1 = nozzle(1.45, -3.3, 0.8), Nozzle2 = nozzle(-1.45, -3.3, 0.8) } } } })
end
do
	local sh = { bx(1.4, 3.0, 1.2, 0, 0.2, 0.4, "secondary") }
	pair(sh, function(s) return wd(2.2, 0.4, 2.0, 2.6 * s, 0.8, 0.4, "primary", A(0, 0, 0.25 * s)) end)
	pair(sh, function(s) return cy(1.0, 1.0, 0.9 * s, -2.2, 0.6, "Y", "frame") end)
	pair(sh, function(s) return cy(0.15, 0.8, 0.9 * s, -2.75, 0.6, "Y", "emissive") end)
	add({ id = "B_L", kind = "BOOSTER", family = "light", name = "VECTOR PACK", desc = "Light pack. Sharp quick boosts at a low energy cost.",
		stats = { weight = 500, en = 90, boost = 100, qb = 210, thrust = 220, up = 58, upAcc = 140, drain = 70, upDrain = 190, qbCost = 130, qbHeat = 7 },
		segs = { Backpack = { size = V(3.6, 3.6, 1.6), ch = "frame", mount = C(0, 0, -0.8), shells = sh,
			spots = { Nozzle1 = nozzle(0.9, -2.8, 0.6), Nozzle2 = nozzle(-0.9, -2.8, 0.6) } } } })
end
do
	local sh = { bx(5.4, 0.8, 2.4, 0, 2.5, 0.4, "primary"), bx(1.8, 3.6, 2.0, 0, 0.3, 0.6, "primary") }
	pair(sh, function(s) return cy(4.6, 2.0, 1.8 * s, -0.4, 0.8, "Y", "secondary") end)
	pair(sh, function(s) return cy(1.4, 2.2, 1.8 * s, -3.2, 0.8, "Y", "frame") end)
	pair(sh, function(s) return cy(0.2, 1.8, 1.8 * s, -3.95, 0.8, "Y", "emissive") end)
	add({ id = "B_H", kind = "BOOSTER", family = "heavy", name = "HEAVY ROCKET PACK", desc = "Heavy pack. Strong thrust for heavy frames, hungry for energy.",
		stats = { weight = 1100, en = 140, boost = 84, qb = 186, thrust = 240, up = 46, upAcc = 100, drain = 110, upDrain = 260, qbCost = 210, qbHeat = 12 },
		segs = { Backpack = { size = V(5.6, 4.6, 2.6), ch = "frame", mount = C(0, 0, -1.3), shells = sh,
			spots = { Nozzle1 = nozzle(1.8, -4.0, 0.8), Nozzle2 = nozzle(-1.8, -4.0, 0.8) } } } })
end

-- ================================================================== GENERATORS (inside the core: energy and cooling)
add({ id = "G_M", kind = "GEN", family = "medium", name = "CELL", desc = "Standard generator. Even capacity, refill and cooling.",
	stats = { weight = 600, cap = 1100, regen = 300, output = 620, cool = 14 } })
add({ id = "G_L", kind = "GEN", family = "light", name = "SPARK", desc = "Light generator. Small tank, fast refill.",
	stats = { weight = 400, cap = 800, regen = 360, output = 480, cool = 15 } })
add({ id = "G_H", kind = "GEN", family = "heavy", name = "FURNACE", desc = "Heavy generator. Big tank and output, slow refill.",
	stats = { weight = 900, cap = 1500, regen = 250, output = 800, cool = 13 } })

-- ================================================================== WEAPONS (held: a hand's WeaponMount takes the grip)
-- (the weapon's Mount sits near its back end: the body runs from the hand out past the fist, never back up the forearm.
-- step 1's sweep, 11 Dec: a mount at the weapon's middle cut 0.3-0.4 into every forearm)
do
	local sh = {
		bx(0.6, 1.4, 0.8, 0, -1.0, 0.6, "frame", A(math.rad(-15), 0, 0)),
		bx(0.7, 1.8, 1.0, 0, -1.3, -0.6, "secondary", A(math.rad(10), 0, 0)),
		bx(1.0, 1.0, 2.6, 0, 0.1, -2.9, "secondary"),
		cy(3.0, 0.55, 0, 0.15, -5.2, "Z", "frame"),
		bx(0.8, 0.8, 0.9, 0, 0.15, -6.9, "frame"),
		bx(0.8, 1.3, 1.0, 0, -0.1, 2.1, "secondary"),
		bx(0.6, 0.6, 1.4, 0, 1.05, -0.2, "frame"),
		bx(0.5, 0.2, 2.6, 0, 0.82, -0.6, "frame"),
		bx(0.1, 0.5, 0.9, 0.56, 0.2, 0.1, "accent"),
	}
	add({ id = "WP_RIFLE", kind = "WEAPON", family = "medium", name = "ASSAULT RIFLE", desc = "Automatic rifle. Steady damage at mid range.",
		stats = { weight = 500, en = 40 },
		weapon = { kind = "rifle", dmg = 95, impact = 10, rate = 7.5, mag = 30, reserve = 270, reload = 2.2, spread = 0.7, range = 700, heat = 2.8, recoil = 0.6 },
		segs = { Weapon = { size = V(1.1, 1.5, 3.4), ch = "frame", mount = C(0, -1.1, 1.4), shells = sh, spots = { Muzzle = C(0, 0.15, -7.4) } } } })
end
do
	local sh = {
		bx(0.7, 1.4, 0.9, 0, -1.8, 0.6, "frame"),
		bx(2.8, 2.8, 0.3, 0, 0, -1.95, "secondary"),
		bx(0.3, 0.6, 3.6, 1.45, 0.6, 0.2, "frame"),
		bx(0.6, 0.5, 2.0, 0, 1.55, 0.3, "frame"),
		bx(2.7, 0.25, 0.2, 0, -1.1, -2.1, "accent"),
		bx(2.4, 2.4, 0.5, 0, 0, 2.3, "secondary"),
	}
	local spots = {}
	local n = 0
	for _, sy in { 1, -1 } do for _, sx in { -1, 1 } do
		n += 1
		table.insert(sh, cy(0.3, 0.85, 0.62 * sx, 0.62 * sy, -2.15, "Z", "frame"))
		spots["Tube" .. n] = C(0.62 * sx, 0.62 * sy, -2.4)
	end end
	add({ id = "WP_MISSILE", kind = "WEAPON", family = "medium", name = "MISSILE POD", desc = "Four-shot salvo. Tracks a locked target.",
		stats = { weight = 800, en = 60 },
		weapon = { kind = "missile", dmg = 230, impact = 120, salvo = 4, cooldown = 3.4, ammo = 64, speed = 150, turn = 120, life = 4.5, fuse = 6, blast = 9, range = 650, heat = 10 },
		segs = { Weapon = { size = V(2.6, 2.6, 4.2), ch = "primary", mount = C(0, -1.9, 2.2), shells = sh, spots = spots } } })
end

function P.ofKind(kind: string): { any }
	local out = {}
	for _, d in P.list do if d.kind == kind then table.insert(out, d) end end
	return out
end

return P
