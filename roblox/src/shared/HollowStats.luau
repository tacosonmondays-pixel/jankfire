--!strict
-- HOLLOWFRAME's stat calculator and build validator (bible section 8, "Derived statistics" and "Validation and
-- progression"; roblox/docs/HOLLOWFRAME.md section 3). Pure functions over the part registry: the server's word is
-- final (server/HollowMechs checks every build it spawns or saves), the assembly screen runs the same code for its
-- live comparison.
--   HollowStats.calc(build, parts)           derived numbers for a build ({ slot = partId })
--   HollowStats.validate(build, parts, clr)  { ok, problems = { string }, stats }; clr = HollowRig.clearance's list
--   HollowStats.ROWS                         what the assembly screen lists, with labels and which way is better
local HC = require(script.Parent:WaitForChild("HollowConfig")) :: any

local S = {}

local function st(parts: any, build: { [string]: string }, slot: string): any
	local id = build[slot]
	local d = id and parts.byId[id]
	return if d then d.stats else nil
end

function S.calc(build: { [string]: string }, parts: any): { [string]: number }
	local r: { [string]: number } = {}
	local total, ap, en = 0, 0, 0
	for _, slot in HC.SLOTS do
		local s = st(parts, build, slot)
		if s then
			total += s.weight or 0
			ap += s.ap or 0
			en += s.en or 0
		end
	end
	local head, core, waist, legs = st(parts, build, "HEAD") or {}, st(parts, build, "CORE") or {}, st(parts, build, "WAIST") or {}, st(parts, build, "LEGS") or {}
	local pack, gen = st(parts, build, "BOOSTER") or {}, st(parts, build, "GEN") or {}
	local armL, armR = st(parts, build, "ARM_L") or {}, st(parts, build, "ARM_R") or {}
	total = math.max(total, 1)
	-- mass factor: 1 at 10,000 (a medium build); lighter machines push harder on the same parts
	local wf = math.clamp(10000 / total, 0.65, 1.45)
	local carried = total - (legs.weight or 0)
	local loadCap = legs.load or 1
	local ratio = carried / loadCap
	r.weight = total
	r.carried = carried
	r.load = loadCap
	r.ap = ap
	r.enLoad = en
	r.enOutput = gen.output or 0
	r.enCap = gen.cap or 0
	local spare = if (gen.output or 0) > 0 then (gen.output - en) / gen.output else -1
	r.enRegen = (gen.regen or 0) * math.clamp(0.6 + spare * 1.6, 0.6, 1.15)
	r.cool = gen.cool or 10
	r.heatCap = core.heatCap or HC.HEAT_CAP
	r.stab = (core.stab or 0) + (legs.stab or 0)
	r.walk = (legs.speed or 30) * (1.1 - 0.25 * math.min(ratio, 1))
	r.accel = (legs.accel or 100) * wf ^ 0.6
	r.brake = (legs.brake or 120) * wf ^ 0.6
	r.turn = (legs.turn or 200) * wf ^ 0.5
	r.land = (legs.land or 1) / wf ^ 0.5
	r.hop = HC.HOP * (legs.jump or 1)
	r.boost = (pack.boost or 80) * wf ^ 0.3
	r.qb = (pack.qb or 180) * wf ^ 0.3
	r.boostAcc = (pack.thrust or 180) * wf
	r.up = (pack.up or 45) * wf ^ 0.35 * (legs.jump or 1) ^ 0.5
	r.upAcc = (pack.upAcc or 110) * wf
	r.drain = pack.drain or 90
	r.upDrain = pack.upDrain or 220
	r.qbCost = pack.qbCost or 160
	r.qbHeat = pack.qbHeat or HC.HEAT_QB
	r.lockRange = head.lockRange or 550
	r.lockTime = head.lockTime or 1
	r.twist = waist.twist or 1
	r.handL = armL.handling or 1
	r.handR = armR.handling or 1
	r.recoilL = armL.recoil or 1
	r.recoilR = armR.recoil or 1
	return r
end

-- is this a legal machine? every slot holds a part of its kind, the legs carry the weight above them, the generator
-- feeds every part's draw, the segments clear each other (clr, from HollowRig.clearance on the assembled model), and
-- the lower body is a supported locomotion (biped only in the slice)
function S.validate(build: { [string]: string }, parts: any, clr: { { any } }?): { ok: boolean, problems: { string }, stats: { [string]: number } }
	local problems: { string } = {}
	for _, slot in HC.SLOTS do
		local id = build[slot]
		local optional = slot == "WEAPON_L" or slot == "WEAPON_R"
		if id == nil or id == "" then
			if not optional then table.insert(problems, HC.SLOT_NAME[slot] .. " is empty") end
			continue
		end
		local d = parts.byId[id]
		if not d then table.insert(problems, HC.SLOT_NAME[slot] .. ": unknown part " .. tostring(id)); continue end
		if d.kind ~= HC.SLOT_KIND[slot] then table.insert(problems, ("%s doesn't fit the %s slot"):format(d.name, HC.SLOT_NAME[slot])) end
	end
	for k in build do
		if HC.SLOT_KIND[k] == nil then table.insert(problems, "no slot called " .. tostring(k)) end
	end
	local s = S.calc(build, parts)
	if s.carried > s.load then
		table.insert(problems, ("OVERLOADED: the legs carry %d, the machine above them weighs %d"):format(s.load, s.carried))
	end
	if s.enLoad > s.enOutput then
		table.insert(problems, ("GENERATOR TOO WEAK: the parts draw %d, it gives %d"):format(s.enLoad, s.enOutput))
	end
	local legs = parts.byId[build.LEGS or ""]
	if legs and legs.loco and legs.loco ~= "biped" then table.insert(problems, "only biped legs are supported so far") end
	for _, c in clr or {} do
		table.insert(problems, ("CLEARANCE: %s cuts into %s by %.1f"):format(tostring(c[1]), tostring(c[2]), c[3]))
	end
	return { ok = #problems == 0, problems = problems, stats = s }
end

-- the assembly screen's list: key, label, format, +1 when higher is better (-1 lower, 0 neither)
S.ROWS = {
	{ "ap", "ARMOR", "%d", 1 },
	{ "weight", "WEIGHT", "%d", -1 },
	{ "carried", "LOAD", "%d", -1 },
	{ "enLoad", "EN DRAW", "%d", -1 },
	{ "enOutput", "EN OUTPUT", "%d", 1 },
	{ "enCap", "EN CAPACITY", "%d", 1 },
	{ "enRegen", "EN REFILL /s", "%d", 1 },
	{ "heatCap", "HEAT CAPACITY", "%d", 1 },
	{ "cool", "COOLING /s", "%.1f", 1 },
	{ "walk", "WALK SPEED", "%.0f", 1 },
	{ "boost", "BOOST SPEED", "%.0f", 1 },
	{ "qb", "QUICK BOOST", "%.0f", 1 },
	{ "boostAcc", "ACCELERATION", "%.0f", 1 },
	{ "brake", "BRAKING", "%.0f", 1 },
	{ "turn", "TURN SPEED", "%.0f", 1 },
	{ "up", "LIFT SPEED", "%.0f", 1 },
	{ "stab", "STABILITY", "%d", 1 },
	{ "lockRange", "LOCK RANGE", "%d", 1 },
	{ "lockTime", "LOCK TIME", "%.2f", -1 },
} :: { { any } }

return S
