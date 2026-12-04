--!strict
-- ZOMBIES: the rules and numbers (web shared/zombies.js, zmshop.js, zmlimbs.js), shared so the server (which runs the
-- mode, server/Zombies.luau) and the client (prompts, prices, the HUD) always agree. distances in studs (web metres x
-- S), times in seconds. the map contract (what a zombies map carries) is roblox/docs/ZOMBIES.md
local Weapons = require(script.Parent:WaitForChild("Weapons"))

local ZM = {}
local S = Weapons.S
ZM.S = S

ZM.R = {
	start = 500, hit = 10, kill = 60, bonus = 100, -- credits: start with 500, +10 a hit, +60 a kill, +100 for a headshot or melee kill
	hitCap = 10, hitGap = 0.18, -- a zombie pays for its first 10 hits only, one per 0.18 s per player
	first = 6, rest = 10, -- s before round 1 / between rounds
	hold = 0.3, power = 1, revive = 3, bleed = 30, -- hold Q to buy / to throw the power switch / to revive; a downed friend lasts
	regenAfter = 4, regen = 25, -- 4 s without a hit and you heal 25 HP a second
	swipe = 15, swipeRamp = 1, swipeMax = 34, swipeCd = 1.1, windup = 0.35, iframe = 0.45, -- the claws
	reach = 1.5 * S, reachHit = 2.2 * S, reachUp = 2.6 * S, -- (reachUp: you can't hide on a crate)
	crate = 950, spin = 3.6, offer = 8,
	cola = 2500, colaMax = 3,
	guns = 2, startGuns = { "revolver" }, startMelee = "knife",
	revolverDmg = 40, -- (the revolver's damage the zombies' HP is tuned to: one tap kills in round 1. it stays this in here
	-- after the 20 Nov PvP nerf to 33: Zombies.luau scales revolver hits on zombies by revolverDmg / its dmg)
	planks = 6, tear = 1.3, tearRun = 0.85, board = 0.6, boardPay = 10, boardCap = 20,
	doorRoll = 2.6, -- s a bought shutter takes to roll up into its housing (the recorded rattle, zm_door, lasts as long)
	climb = 1.35, climbRun = 0.85,
	maxAlive = nil :: number?, -- (a test knob: overrides the cap)
}

-- zombies in round r, solo (friends add 75% each)
function ZM.count(r: number, players: number): number
	local solo = if r <= 5 then ({ 6, 9, 13, 18, 24 })[r] else 24 + (r - 5) * 3
	return math.floor(solo * (1 + 0.75 * (math.clamp(players, 1, 4) - 1)) + 0.5)
end
-- their HP: one revolver shot in round 1, +30 a round to round 9, then +10% a round. (3 Dec 2026, the owner: "can zombies
-- have increasing hp": it ramped, slowly in the middle: +22 and +9% made 216 at round 9, 556 at 20, 1318 at 30; now 280,
-- 799 and 2072. the specials and bosses are multiples of it)
function ZM.hp(r: number): number
	return if r <= 9 then 40 + 30 * (r - 1) else math.floor(280 * 1.10 ^ (r - 9) + 0.5)
end
function ZM.maxAlive(players: number): number
	return ZM.R.maxAlive or math.min(24, 14 + 6 * (math.max(1, players) - 1))
end
-- s between spawns
function ZM.gap(r: number, players: number): number
	return math.max(0.45, 2 - 0.15 * (r - 1)) * (if players > 1 then 0.75 else 1)
end
-- how one moves (roll 0..1): shamblers early, runners from round 4, sprinters from round 9. speed in studs/s
-- kind 0 shambler, 1 runner, 2 sprinter
function ZM.gait(r: number, roll: number, jitter: number): (number, number)
	local run = math.clamp((r - 3) * 0.22, 0, 1)
	local sprint = if r >= 9 then math.min(0.6, 0.2 + (r - 9) * 0.1) else 0
	if roll < sprint then return 9.2 * S, 2 end
	if roll < run then return (6.8 + jitter) * S, 1 end
	return (2.6 + jitter * 0.9) * S, 0
end
-- the colours (the owner, 20 Nov 2026: coloured dummies for now): shambler green, runner amber, sprinter red
ZM.GAIT_COLOR = { [0] = Color3.fromHex("8fd14f"), [1] = Color3.fromHex("ffb347"), [2] = Color3.fromHex("ff5a3a") }
ZM.GAIT_NAME = { [0] = "Shambler", [1] = "Runner", [2] = "Sprinter" }
-- INFECTION (3 Dec 2026, the owner: "If you get hit you'll have an infection number like radiation from fallout as it
-- gets higher you move slower take damage over time which increases the higher your infection percentage, getting knocked
-- does not remove it!"): the % a claw hit adds (heavy: a zombie of size 1.3 or more, the Chonk and the bosses), up to
-- 100. from `from` % to 100 it bites harder and harder: runs `slow` slower at most, hurts dot0..dot1 HP a second (never
-- under `floor` HP from it alone), and regen heals you only up to (1 - cap x the bite) of your HP, and slower (at 100%:
-- to 30%, none faster than the bite takes). a bleed-out comes back at half; meds take `meds` off, antibodies all of it.
-- server/ZombieInfect.luau
ZM.INF = { claw = 4, heavy = 8, from = 20, slow = 0.35, dot0 = 0.5, dot1 = 4, floor = 10, meds = 25, cap = 0.7 }
function ZM.infK(pct: number): number return math.clamp((pct - ZM.INF.from) / (100 - ZM.INF.from), 0, 1) end
function ZM.infSlow(pct: number): number return 1 - ZM.INF.slow * ZM.infK(pct) end
-- THE LAST FEW (3 Dec 2026, the owner: "last few zombies if they can't be found are highlighted"): with nothing left to
-- spawn and at most `n` alive, one not hurt for `quiet` s gets an outline everyone sees through walls
ZM.LAST = { n = 3, quiet = 20, color = Color3.fromHex("ff9a3c") }
-- ORDERS (3 Dec 2026, the owner: "At the console pc you can order meds and other resources for the following round?!
-- Flashlights antibodies etc!!"): at the lobby terminal in a round, paid in credits, in a crate by it when the next round
-- starts (server/ZombieOrders.luau). max: of each in an order (with what's still waiting); ORDER_MAX of all together.
-- ORDER_SPOTS: the crates' spots, map-local (beside the school's terminal desk at 0, 0, 55)
ZM.ORDERS = {
	meds = { name = "MEDS", price = 750, max = 2 },
	anti = { name = "ANTIBODIES", price = 1000, max = 2 },
	ammo = { name = "AMMO", price = 1250, max = 1 },
	light = { name = "FLASHLIGHT+", price = 500, max = 1, rounds = 3 },
} :: { [string]: any }
ZM.ORDER_LIST = { "meds", "anti", "ammo", "light" }
ZM.ORDER_MAX = 4
ZM.ORDER_SPOTS = { Vector3.new(7, 0, 55), Vector3.new(-7, 0, 55), Vector3.new(10.5, 0, 55), Vector3.new(-10.5, 0, 55) }
-- SUPPLY: at most `carry` of each; E uses antibodies from `antiAt` % infection, else meds
ZM.SUPPLY = { carry = 3, antiAt = 30 }

-- claw damage: 15 in round 1, +1 a round, 34 at most
function ZM.claw(r: number): number
	local R = ZM.R
	return math.min(R.swipeMax, R.swipe + R.swipeRamp * math.max(0, r - 1))
end

-- every round you get with a gun (the mag plus the spares). melee and the hold weapons don't use ammo
ZM.AMMO = {
	revolver = 54, smg = 315, ar = 300, redline = 280, shotgun = 54, sniper = 40, minigun = 750, marbles = 22, chicken = 24,
	bowling = 20, banana = 60, snowball = 50, bow = 40, cards = 50, burst = 300, lmg = 500, dmr = 60, lever = 64,
	autoshot = 80, pistol = 84, akimbo = 280, sawnoff = 30,
} :: { [string]: number } -- (anything not here never runs out, as on the web: the nail gun, tennis, the cart, water...)
function ZM.ammo(id: string): number? return ZM.AMMO[id] end
-- a refill is half the gun's price (rounded up to 10)
function ZM.ammoPrice(price: number): number return math.ceil(price / 20) * 10 end

-- the mystery crate (weights)
ZM.CRATE = {
	minigun = 6, chicken = 6, marbles = 6, redline = 6, bowling = 5, snowball = 5, cig = 4, cards = 4, sniper = 3, ar = 3,
	smg = 3, shotgun = 3, bow = 3, banana = 3, slapper = 2, blower = 2, burst = 4, lmg = 5, dmr = 3, lever = 4, autoshot = 5,
	nailgun = 5, tennis = 4, cart = 4, akimbo = 5, sawnoff = 5, pistol = 1, water = 3, taser = 3, remote = 2,
} :: { [string]: number }
function ZM.pick(owned: { string }, rnd: (() -> number)?): string
	local r = rnd or math.random
	local pool, total = {}, 0
	for id, w in ZM.CRATE do
		if not table.find(owned, id) and Weapons.list[id] then table.insert(pool, { id, w }); total += w end
	end
	table.sort(pool, function(a, b) return a[1] < b[1] end)
	local t = r() * total
	for _, e in pool do
		t -= e[2]
		if t <= 0 then return e[1] end
	end
	return if #pool > 0 then pool[#pool][1] else "minigun"
end

-- ------------------------------------------------------------------ stage 2: the machines, drops, boards (web zmshop.js /
-- zombies.js). plain descriptions (the owner: no flavour text)
ZM.R.mach, ZM.R.machStep, ZM.R.machSpin, ZM.R.machCd = 1250, 500, 2.6, 15
ZM.R.dropChance, ZM.R.dropCap, ZM.R.dropLife, ZM.R.dropBlink, ZM.R.dropReach = 0.045, 4, 25, 5, 1.7 * S
ZM.R.upHold, ZM.R.fxGap = 1.2, 0.35
-- the colas (ARMOR is the first). colaMax at once; all gone if you go down (SELF REVIVE is used up instead).
-- (27 Nov 2026, the owner's rule, no jokes on screen: every name here, the colas', the machine's, the drops', the
-- upgrade's, is a plain label of what it does; never another game's (CoD's) power-up or perk names. ids unchanged)
ZM.COLAS = {
	jank = { name = "ARMOR", price = 2500, color = Color3.fromHex("ff5a3a"), desc = "Claws hit you half as hard. You heal faster." },
	getup = { name = "SELF REVIVE", price = 1500, color = Color3.fromHex("ff4fd8"), desc = "Go down and you get back up by yourself, once.", self = 4 },
	legday = { name = "RUN SPEED", price = 2000, color = Color3.fromHex("4fd8ff"), desc = "You run faster.", speed = 1.12 },
	pockets = { name = "MORE AMMO", price = 3000, color = Color3.fromHex("ffe14d"), desc = "Every gun holds half again as much ammo.", ammo = 1.5 },
	thirdhand = { name = "THIRD GUN", price = 4000, color = Color3.fromHex("7dff4f"), desc = "Carry three guns.", guns = 3 },
} :: { [string]: any }
-- the Warranty Voider: hold Q with the weapon in your hands (F till 27 Nov 2026). three goes per weapon, dearer each time. mul = damage to
-- zombies, ammo = what the gun holds. from the second go it rolls a side effect (again at the third)
ZM.UP = { name = "UPGRADE", price = { 2500, 5000, 9000 }, mul = { [0] = 1, 1.6, 2.4, 3.4 }, ammo = { [0] = 1, 1.2, 1.4, 1.6 }, tier = { "UPGRADE 1", "UPGRADE 2", "UPGRADE 3" } }
ZM.UPFX = {
	zap = { name = "CHAIN SHOCK", desc = "Hits jump to the zombies next to it.", color = Color3.fromHex("4fd8ff"), reach = 6 * S, n = { [2] = 2, [3] = 4 }, part = 0.4 },
	toast = { name = "BURN", desc = "Sets them on fire.", color = Color3.fromHex("ff8a3a"), secs = 3, tick = 0.12 },
	frost = { name = "FREEZE", desc = "Freezes them for a moment.", color = Color3.fromHex("bfefff"), secs = 1.1, again = 5 },
	boing = { name = "LAUNCH", desc = "Pops them into the air.", color = Color3.fromHex("ff4fd8"), up = 9 * S },
	tips = { name = "CREDITS PER HIT", desc = "+5 credits a hit.", color = Color3.fromHex("7dff4f"), pay = 5 },
} :: { [string]: any }
ZM.UPFX_ORDER = { "zap", "toast", "frost", "boing", "tips" }
-- the Cheat Machine (needs the power): pay, it rolls one of these. team ones are for everyone, the rest for whoever paid
ZM.MODS = {
	oneshot = { name = "ONE-HIT KILLS", desc = "Every hit kills.", dur = 15, team = true, color = Color3.fromHex("ff3030") },
	taxfraud = { name = "DOUBLE CREDITS", desc = "Double credits.", dur = 30, team = true, color = Color3.fromHex("7dff4f") },
	bottomless = { name = "NO RELOADS", desc = "No reloads, no running out.", dur = 20, team = false, color = Color3.fromHex("ffe14d") },
	zoomies = { name = "RUN FASTER", desc = "You run 40% faster.", dur = 25, team = false, color = Color3.fromHex("4fd8ff"), speed = 1.4 },
	brainfreeze = { name = "SLOW ZOMBIES", desc = "Zombies move slowly.", dur = 15, team = true, color = Color3.fromHex("bfefff") },
	bighead = { name = "BIG HEADS", desc = "Zombie heads are huge. Every kill counts as a headshot.", dur = 25, team = true, color = Color3.fromHex("ffb347") },
	vampire = { name = "HITS HEAL", desc = "Your hits heal you.", dur = 20, team = false, color = Color3.fromHex("c01040") },
	bouncy = { name = "HITS LAUNCH", desc = "Every hit sends them flying.", dur = 20, team = true, color = Color3.fromHex("ff4fd8") },
} :: { [string]: any }
ZM.MOD_ORDER = { "oneshot", "taxfraud", "bottomless", "zoomies", "brainfreeze", "bighead", "vampire", "bouncy" }
function ZM.machPrice(uses: number): number return ZM.R.mach + ZM.R.machStep * uses end
-- drops: a zombie you kill sometimes leaves one (dropCap a round, gone after dropLife). (the web's killstreak drops wait
-- for killstreaks on Roblox)
ZM.DROPS = {
	tipjar = { name = "+400 CREDITS", desc = "For everyone.", color = Color3.fromHex("7dff4f"), w = 3 },
	restock = { name = "FULL AMMO", desc = "For everyone.", color = Color3.fromHex("4fd8ff"), w = 3 },
	aisle5 = { name = "ALL ZOMBIES KILLED", desc = "Every zombie on the map.", color = Color3.fromHex("ff4fd8"), w = 2 },
} :: { [string]: any }
ZM.DROP_ORDER = { "tipjar", "restock", "aisle5" }
function ZM.dropPick(rnd: (() -> number)?): string
	local r = rnd or math.random
	local total = 0
	for _, k in ZM.DROP_ORDER do total += ZM.DROPS[k].w end
	local t = r() * total
	for _, k in ZM.DROP_ORDER do
		t -= ZM.DROPS[k].w
		if t <= 0 then return k end
	end
	return "tipjar"
end

-- ------------------------------------------------------------------ stage 3: limbs, the special zombies, the bosses (web
-- shared/zmlimbs.js). a limb comes off after it soaks limbHp x the zombie's full HP (limbMin at least), +limbPay. no legs:
-- it crawls; one leg: it hops; no arms: it claws for half and is slow at planks
ZM.LIMB = { limbHp = 0.3, limbMin = 20, limbPay = 10, crawl = 1.4 * S, hop = 0.55, crawlUp = 0.9 * S, noArms = 0.5,
	oneArmCd = 1.4, noArmTear = 2.5, oneArmTear = 1.3, bornArmless = 0.18, random = 0.35 }
-- the specials (from = first round, w = weight, cap = at once; hp / claw multiply the round's, speed replaces the gait)
-- (26 Nov 2026, the owner: "the pourple and red ones have too much hp!": the Chonk 3.5 -> 2 times a zombie's HP; the
-- Floor Manager 16 -> 6 and the Mascot 20 -> 7 times, and the squad's bots count 0.15 each there instead of a whole
-- extra player. tables: roblox/docs/ZOMBIES.md "HP")
ZM.TYPES = {
	chonk = { name = "CHONK", from = 5, w = 2, cap = 1, scale = 1.4, hp = 2, speed = 2.3 * S, run = 0, claw = 1.6, color = Color3.fromHex("b07dff"),
		pay = 100, blast = 5 * S, blastZ = 180, blastP = 18 },
	biter = { name = "ANKLE BITER", from = 3, w = 3, cap = 6, scale = 0.6, hp = 0.4, speed = 8.2 * S, run = 2, claw = 0.5, cd = 0.7, pack = 3,
		color = Color3.fromHex("ffe14d") },
	hardhat = { name = "HARD HAT", from = 4, w = 3, cap = 4, scale = 1, hp = 1.2, hat = 3 },
	screamer = { name = "SCREAMER", from = 6, w = 1.5, cap = 1, scale = 1.08, hp = 0.7, color = Color3.fromHex("ff4fd8"), pay = 40,
		every = 9, yell = 1.3, reach = 14 * S, hype = 6, boost = 1.45, see = 20 * S },
	-- the mini bosses: one every ZM.BOSS.every rounds, never from the random roll
	manager = { name = "THE FLOOR MANAGER", boss = true, scale = 1.75, hp = 1, bossHp = 6, speed = 3.6 * S, run = 0, claw = 2,
		color = Color3.fromHex("ff3030"), reward = 1000,
		meeting = { every = 14, yell = 1.5, n = 3, reach = 22 * S, hype = 7 },
		charge = { every = 9, min = 4 * S, max = 20 * S, windup = 0.9, secs = 1.3, speed = 13 * S, reach = 1.9 * S, dmg = 34, kb = 14 * S } },
	mascot = { name = "THE MASCOT", boss = true, scale = 1.9, hp = 1, bossHp = 7, speed = 3.1 * S, run = 0, claw = 2.2,
		color = Color3.fromHex("4fd8ff"), reward = 1250,
		jump = { every = 6.5, min = 3 * S, max = 22 * S, up = 70, r = 6.5 * S, dmg = 28 } },
	-- (3 Dec 2026, the owner: "more bosses like ones that spit throw bombs charge etc"): the school's staff, each with a
	-- tell and a dodge (server/ZombieSpecial2.luau, roblox/docs/ZOMBIES.md 4.25). outfit: dressed in their own kit pieces
	-- (JankfireZmKit.Specials), so the body keeps the plain zombies' muted dress (no recolour); color: their effects'.
	-- capAt {round, cap}: from that round, more at once. distances in studs, times in s, dmg in HP, inf in % infection
	spitter = { name = "SPITTER", from = 6, w = 2, cap = 1, capAt = { 12, 2 }, scale = 1, hp = 1, speed = 3.2 * S, run = 0, outfit = true,
		color = Color3.fromHex("8fbf3f"), pay = 60,
		spit = { every = 6, windup = 0.6, min = 18, max = 45, speed = 60, hitR = 3, dmg = 18, inf = 6,
			puddle = { r = 6, secs = 6, dps = 6, inf = 2, slow = 0.3 } } },
	bomber = { name = "BOMBER", from = 8, w = 1.5, cap = 1, scale = 1.05, hp = 1.6, speed = 2.6 * S, run = 0, outfit = true,
		color = Color3.fromHex("ff8a3c"), pay = 80,
		bomb = { every = 8, windup = 1.0, flight = 1.2, min = 25, max = 60, r = 10, dmg = 45, edge = 15, zMul = 0.5 } },
	charger = { name = "CHARGER", from = 7, w = 1.5, cap = 1, scale = 1.25, hp = 2.2, speed = 3.4 * S, run = 0, outfit = true, infHeavy = true,
		color = Color3.fromHex("ff3a2e"), pay = 100,
		rush = { every = 7, windup = 1.0, min = 15, max = 60, speed = 48, secs = 1.6, reach = 1.6 * S, dmg = 30, inf = 8,
			wallStun = 2, wallMul = 1.5 } },
} :: { [string]: any }
ZM.TYPE_ORDER = { "chonk", "biter", "hardhat", "screamer", "spitter", "bomber", "charger" }
ZM.BOSSES = { "manager", "mascot" }
-- the lights (27 Nov 2026, the owner: "Can you make zombies having glowing eyes, also some parts of the map you need a
-- flashlight"): the areas that stay near-black till the power is on, by the school's area ids (each client dims its own
-- light while its camera is in one, ZombieLight.client; their lamps wait for the power, server/ZombieLight.luau; a map
-- without these ids has no dark areas), and the zombies' eyes' colour (two small Neon pieces, a sickly yellow-green: a
-- paler one burnt to white in the Neon)
ZM.DARK = { tunnels = true, boiler = true, lockers = true, gymwing = true } :: { [string]: boolean }
ZM.EYE = Color3.fromRGB(178, 236, 104)
ZM.BOSS = { every = 5, delay = 5, perPlayer = 0.5, perBot = 0.15, hitCap = 0.06 }
-- a boss's HP for a squad of `people` real players and `bots` bots in round r
function ZM.bossHp(ty: string, r: number, people: number, bots: number): number
	local def = ZM.TYPES[ty]
	return math.floor(ZM.hp(r) * def.bossHp * (1 + ZM.BOSS.perPlayer * (math.max(1, people) - 1) + ZM.BOSS.perBot * math.max(0, bots)) + 0.5)
end
function ZM.typeChance(r: number): number return math.min(0.4, math.max(0, 0.07 * (r - 2))) end
function ZM.pickType(r: number, alive: { [string]: number }, rnd: (() -> number)?): string
	local rr = rnd or math.random
	if rr() >= ZM.typeChance(r) then return "" end
	local pool, total = {}, 0
	for _, id in ZM.TYPE_ORDER do
		local d = ZM.TYPES[id]
		local cap = if d.capAt and r >= d.capAt[1] then d.capAt[2] else d.cap -- (3 Dec 2026: the Spitter's second from 12)
		if r >= d.from and (alive[id] or 0) < cap then table.insert(pool, id); total += d.w end
	end
	local t = rr() * total
	for _, id in pool do
		t -= ZM.TYPES[id].w
		if t <= 0 then return id end
	end
	return ""
end

-- ------------------------------------------------------------------ the map (roblox/docs/ZOMBIES.md)
export type Area = { id: string, label: string, boxes: { { cf: CFrame, size: Vector3 } } }
export type Door = { i: number, a: string, b: string, price: number, label: string, model: Model, shutter: BasePart }
export type Window = { i: number, area: string, model: Model, out: Vector3, inn: Vector3, at: CFrame, n: Vector3 }
export type Buy = { i: number, w: string, price: number, part: BasePart }
export type Map = {
	model: Model, folder: Instance, label: string, start: string, bounds: BasePart,
	areas: { [string]: Area }, doors: { Door }, windows: { Window }, buys: { Buy },
	spawns: { CFrame }, crate: { BasePart }, power: BasePart?, mach: BasePart?, voider: BasePart?, colas: { BasePart },
}

local function inBox(cf: CFrame, size: Vector3, p: Vector3, padY: number): boolean
	local l = cf:PointToObjectSpace(p)
	return math.abs(l.X) <= size.X / 2 and math.abs(l.Z) <= size.Z / 2 and l.Y >= -size.Y / 2 - padY and l.Y <= size.Y / 2
end
-- read a map's ZM folder (anything missing is just empty; the caller checks what it needs)
function ZM.read(model: Model): (Map?, string?)
	local f = model:FindFirstChild("ZM")
	if not f then return nil, "no ZM folder" end
	local bounds = f:FindFirstChild("NavBounds")
	if not bounds or not bounds:IsA("BasePart") then return nil, "no ZM/NavBounds" end
	local m: Map = {
		model = model, folder = f, label = tostring(f:GetAttribute("Label") or model.Name), start = tostring(f:GetAttribute("Start") or ""),
		bounds = bounds, areas = {}, doors = {}, windows = {}, buys = {}, spawns = {}, crate = {}, colas = {},
		power = f:FindFirstChild("Power") :: BasePart?, mach = f:FindFirstChild("CheatMachine") :: BasePart?, voider = f:FindFirstChild("Voider") :: BasePart?,
	}
	local A = f:FindFirstChild("Areas")
	if A then
		for _, p in A:GetChildren() do
			if not p:IsA("BasePart") then continue end
			local a = m.areas[p.Name]
			if not a then a = { id = p.Name, label = tostring(p:GetAttribute("Label") or p.Name), boxes = {} }; m.areas[p.Name] = a end
			if p:GetAttribute("Label") then a.label = tostring(p:GetAttribute("Label")) end
			table.insert(a.boxes, { cf = p.CFrame, size = p.Size })
		end
	end
	-- (sorted by name so every server and client numbers them the same)
	local function sorted(folder: Instance?): { Instance }
		local out = if folder then folder:GetChildren() else {}
		table.sort(out, function(a, b) return a:GetFullName() < b:GetFullName() end)
		return out
	end
	for _, d in sorted(f:FindFirstChild("Doors")) do
		local sh = d:FindFirstChild("Shutter")
		if not d:IsA("Model") or not sh or not sh:IsA("BasePart") then continue end
		local a, b = tostring(d:GetAttribute("A") or ""), tostring(d:GetAttribute("B") or "")
		local lab = d:GetAttribute("Label")
		table.insert(m.doors, { i = #m.doors + 1, a = a, b = b, price = tonumber(d:GetAttribute("Price")) or 1000,
			label = if lab then tostring(lab) elseif m.areas[b] then m.areas[b].label else b, model = d, shutter = sh })
	end
	for _, w in sorted(f:FindFirstChild("Windows")) do
		local o, i, bd = w:FindFirstChild("Out"), w:FindFirstChild("In"), w:FindFirstChild("Boards")
		if not w:IsA("Model") or not (o and o:IsA("BasePart")) or not (i and i:IsA("BasePart")) or not (bd and bd:IsA("BasePart")) then continue end
		local n = bd.CFrame.LookVector
		table.insert(m.windows, { i = #m.windows + 1, area = tostring(w:GetAttribute("Area") or ""), model = w,
			out = o.Position - Vector3.new(0, o.Size.Y / 2, 0), inn = i.Position - Vector3.new(0, i.Size.Y / 2, 0), -- (floor points)
			at = bd.CFrame, n = Vector3.new(n.X, 0, n.Z).Unit })
	end
	for _, b in sorted(f:FindFirstChild("WallBuys")) do
		if not b:IsA("BasePart") then continue end
		local wid = tostring(b:GetAttribute("Weapon") or "")
		if not Weapons.list[wid] then continue end
		table.insert(m.buys, { i = #m.buys + 1, w = wid, price = tonumber(b:GetAttribute("Price")) or 1000, part = b })
	end
	for _, s in sorted(f:FindFirstChild("PlayerSpawns")) do if s:IsA("BasePart") then table.insert(m.spawns, s.CFrame - Vector3.new(0, s.Size.Y / 2, 0)) end end -- (floor points)
	for _, s in sorted(f:FindFirstChild("Crate")) do if s:IsA("BasePart") then table.insert(m.crate, s) end end
	for _, s in sorted(f:FindFirstChild("Colas")) do if s:IsA("BasePart") then table.insert(m.colas, s) end end
	return m, nil
end
-- which area a point is in (nil: outside, a window ledge)
function ZM.areaAt(map: Map, p: Vector3): string?
	for id, a in map.areas do
		for _, b in a.boxes do
			if inBox(b.cf, b.size, p, 1) then return id end
		end
	end
	return nil
end
-- the areas you can get to: walk out from the start through the open doors
function ZM.openAreas(map: Map, open: { boolean }): { [string]: boolean }
	local out = { [map.start] = true }
	local grew = true
	while grew do
		grew = false
		for i, d in map.doors do
			if open[i] and (out[d.a] == true) ~= (out[d.b] == true) then out[d.a] = true; out[d.b] = true; grew = true end
		end
	end
	return out
end

-- ------------------------------------------------------------------ extraction (27 Nov 2026, roblox/docs/ZOMBIES.md 4)
-- (the owner: "allow a way to extract!! If you extract at higher floors you can leave and gain rewards"; main read the
-- floors as rounds.) The break after round 10, then every 5th round, offers it; the squad votes; the next round is a
-- heavier hold-out while a helicopter comes to the zone; whoever stands in the zone when it lifts off is out.
-- times in s from the call (the server sends the call's server time; every client draws the helicopter from it)
ZM.X = {
	-- (3 Dec 2026, the owner: "after 20 rounds the helicopter shows up for zombies and you can extract or keep going and then
	-- keeps coming back every 15 rounds") it comes at the start of round 20, 35, 50... (ZM.xOffered), no vote
	first = 20, every = 15,
	voteS = 20, -- (the old vote's break: no vote since 3 Dec)
	hold = 90, -- the call to the lift-off: who's in the zone then is out
	arrive = 55, over = 62, land = 66, -- the helicopter: in sight, over the pad, down
	board = 4.2, -- s from the end of the hold-out to the lift-off (the film's first-person boarding plays in it)
	heavy = { alive = 1.5, cap = 36, gap = 0.5 }, -- the hold-out: 50% more at once (36 at most), spawning twice as fast
	intro = 11.3, -- the intro film (ZombieCine; its briefing's hold comes on top): round 1 starts 1.5 s after it
	-- the intro as a news broadcast (27 Nov, the owner: "have a news broadcast actually for the intro a zombies, it'll be
	-- like breaking news", "Then it cuts to shot of the school"): s into the film. the live feed (banner, LIVE, the one
	-- headline, an aerial camera; the zoom to the boarded window), the hit and the static, signal lost, our own shot of
	-- the school, your view. (27 Nov 2026, the owner's order: "News static shot of the map computer terminal style menu
	-- when everyone ready shot of terminal closing and going into first person": after the school, a push into the
	-- lobby terminal's screen (studio-tools/ZmGate terminal) where the BRIEFING opens (push[2] = ZM.BRIEF.at); then the
	-- pull back as the CRT powers down (close), and the push into your own view (land). no squad shot)
	news = { banner = 0.25, line = 0.8, zoom = { 3.0, 4.0 }, hit = 4.6, static = { 4.65, 5.2 }, school = { 5.2, 7.7 },
		push = { 7.7, 8.9 }, close = { 8.9, 10.3 }, land = { 10.3, 11.3 } },
	outro = 9.0, -- the extraction film, then the stats card
	-- (4 Dec 2026, main: the reveal sits over the helicopter) under the reveal the film holds a shot of it, and its way
	-- out runs at this fraction of its speed (ZmHeliHold: ZombieCine's hold, ZombieExtract.client's drawing)
	-- (4 Dec 2026, main on the first hold: "the helicopter fills most of the right third ... slow the climb and stop it")
	-- it tops out over the roof at holdAt (s after the lift), then creeps at holdSlow for at most holdMax of its own time
	-- and hovers there, low over the roof edge, lit, till BACK TO LOBBY
	holdSlow = 0.05,
	holdAt = 2.4,
	holdMax = 0.4,
	-- the held camera: pad-local, eye level with it, front three-quarter; side = where it sits across the frame (0.42 of
	-- the half width right of centre: the right third). A test tunes these live: ZmHoldCam / ZmHoldFov / ZmHoldSide
	holdCam = { at = Vector3.new(27, 18, -34), fov = 34, side = 0.4 }, -- (tuned 4 Dec in Play: about 40% of the frame's height)
	-- the night under the reveal: a dark-blue sky with a few moonlit clouds, not a black void (ZombieCine's holdHeli)
	holdLook = { amb = Color3.fromRGB(74, 86, 122), out = Color3.fromRGB(96, 112, 156), exp = 0.45,
		atmColor = Color3.fromRGB(58, 80, 138), atmDecay = Color3.fromRGB(26, 36, 76), atmDensity = 0.36, atmHaze = 1.8,
		cloudCover = 0.56, cloudDensity = 0.5, cloudColor = Color3.fromRGB(168, 182, 214),
		-- (the sky still read close to black: a blue grade on the 3D view while it holds; the reveal's cards are GUI and
		-- keep their own colours)
		tint = Color3.fromRGB(198, 214, 255), bright = 0.05, contrast = 0.06 },
	-- (27 Nov, the owner: "first person, helicopter door opens and there's a guy, he reaches out his hand, you take a
	-- step forward then shot its an away shot of the helicopter flying off then boom displays your round"). s into the
	-- film: the door slides back, the crew member reaches, your hand comes up, the step, the cut on contact
	film = { door = { 0.6, 1.5 }, crew = 1.3, hand = 2.0, step = { 2.6, 3.6 }, cut = 3.7 },
	reach = "rbxassetid://110255422946477", -- (vault Mixamo "Pointing Forward", frames 36-66: the arm out; mocap)
	doorSlide = Vector3.new(-0.5, 0, 3.6), -- (model space: out of the hull a hair (on the door's side), then back along the boom)
	-- which helicopter flies (ReplicatedStorage.JankfireZmKit; ZmKit.importHeli): "HeliA" the web game's JANK NEWS heli
	-- rebuilt without writing, night JANK scheme; "HeliB" the same in a dark rescue scheme; "Heli" the first, chunky one
	heli = "HeliA",
	-- the zone per map (map-local studs, the arena's origin; area = the map area it stands in, opened on the call).
	-- yaw: the way the helicopter's nose points on the pad (degrees about up; 0 = -z, the school's back). from: where it
	-- comes from, leave: where it goes (map-local, relative to the pad)
	zones = {
		JankfieldHighV2B = { at = Vector3.new(10, 32, -70), r = 14, area = "roof", yaw = 0,
			from = Vector3.new(-330, 150, -260), leave = Vector3.new(60, 160, -520) },
	} :: { [string]: any },
}
function ZM.xOffered(n: number): boolean
	return n >= ZM.X.first and (n - ZM.X.first) % ZM.X.every == 0
end
-- where the helicopter is t s after the call (lift = the lift-off's t, from ZM.X.hold + board), as a CFrame for the
-- model's pivot (the skids' feet, nose along LookVector). pad = the pad's world CFrame (its yaw in it). nil = not in
-- the sky yet. bob: a hover's small breathing
local function smooth(u: number): number u = math.clamp(u, 0, 1); return u * u * (3 - 2 * u) end
function ZM.heliAt(pad: CFrame, z: any, t: number, lift: number?): CFrame?
	local X = ZM.X
	if t < X.arrive then return nil end
	local P = pad.Position
	local from = pad:PointToWorldSpace(z.from)
	local over = P + Vector3.new(0, 30, 0)
	local look = pad.LookVector
	local bob = math.sin(t * 1.7) * 0.18
	if lift and t >= lift then
		local u = t - lift
		local up = P + Vector3.new(0, 14 * smooth(u / 2.4), 0)
		if u < 2.4 then
			return CFrame.lookAt(up, up + look) * CFrame.Angles(math.rad(-6 * smooth(u / 2.4)), 0, 0)
		end
		local away = pad:PointToWorldSpace(z.leave)
		local k = math.clamp((u - 2.4) / 9, 0, 1)
		local e = k * k * (1.6 - 0.6 * k) -- (gathering speed)
		local p = (P + Vector3.new(0, 14, 0)):Lerp(away, e)
		local dir = (away - (P + Vector3.new(0, 14, 0)))
		local flatDir = Vector3.new(dir.X, 0, dir.Z).Unit
		local f = look:Lerp(flatDir, smooth(k * 3)).Unit
		return CFrame.lookAt(p, p + f) * CFrame.Angles(math.rad(-14 * smooth(k * 4)), 0, 0)
	end
	if t < X.over then
		local u = (t - X.arrive) / (X.over - X.arrive)
		local e = 1 - (1 - u) ^ 3 -- (slowing into the hover)
		local p = from:Lerp(over, e)
		local dir = Vector3.new(over.X - from.X, 0, over.Z - from.Z).Unit
		local f = dir:Lerp(look, smooth((u - 0.55) / 0.45)).Unit
		return CFrame.lookAt(p, p + f) * CFrame.Angles(math.rad(-10 * (1 - smooth(u / 0.9))), 0, math.rad(6 * math.sin(u * math.pi)))
	end
	if t < X.land then
		local u = smooth((t - X.over) / (X.land - X.over))
		local p = over:Lerp(P + Vector3.new(0, 0.6, 0), u)
		return CFrame.lookAt(p, p + look) + Vector3.new(0, bob * (1 - u), 0)
	end
	local p = P + Vector3.new(0, 0.6 + math.max(0, bob) * 0.4, 0)
	return CFrame.lookAt(p, p + look)
end
-- the pad's world CFrame for a zone on a map copy pivoted at `site` (Zombies' SITE)
function ZM.padOf(site: CFrame, z: any): CFrame
	return site * CFrame.new(z.at) * CFrame.Angles(0, math.rad(z.yaw or 0), 0)
end

-- ------------------------------------------------------------------ the extraction's rewards (ZombieRewards.luau)
-- (the owner: "rewards CAN be bags sprays and crates but rarely chances increase significantly if you get to way higher
-- rounds"). The band is the extraction round's (the highest `from` at or under it). Each roll on its own. Brass goes
-- through Quests.grant (its 300-a-day cap stands), XP through Stats.gift, the rest through Loot.grant. The odds are on
-- the offer and the reward screen (ZombieExtract.client)
ZM.XR = {
	-- (3 Dec 2026, the owner, approved as main proposed: "it starts with coins then some spray cans then duffel bags and
	-- then at most crates? with also the custom zombies rewards which were skins and wraps"): by the round you extract
	-- at, now that the helicopter comes at 20, 35, 50, 65... (ZM.X). chances 0..1 (1 = always); brass is Coins (one
	-- currency since 18 Nov); brassStep: that many more Coins each 15 rounds past the band's from (the top band)
	bands = {
		{ from = 20, brass = 150, xp = 700, spray = 0.35, bag = 0, crate = 0, wrap = 0.10, skin = 0 },
		{ from = 35, brass = 300, xp = 1200, spray = 1, bag = 0.30, crate = 0, wrap = 0.20, skin = 0.03 },
		{ from = 50, brass = 500, xp = 1800, spray = 1, bag = 1, crate = 0.20, wrap = 0.30, skin = 0.08 },
		{ from = 65, brass = 800, xp = 2500, spray = 1, bag = 1, crate = 1, wrap = 0.40, skin = 0.15, brassStep = 100 },
	},
	-- the rolls, in the screen's order: what Loot.grant gets (a container id; "wrap": the zombies-only wraps below;
	-- "skin": the zombies-only skins below, a slot with none in it yet: no row, no roll)
	rolls = { "spray", "bag", "crate", "wrap", "skin" },
	names = { spray = "SPRAY CAN", bag = "DUFFEL BAG", crate = "CRATE", wrap = "ZOMBIES WRAP", skin = "ZOMBIES SKIN" },
	-- the zombies-only wraps (Roster.EARNED.zombies): open from `from`, weight w there and + grow each 15 rounds deeper
	-- (the rarer ones gain, so the deepest extractions lean to them). A wrap roll picks among the open ones the player
	-- hasn't got, by weight; it goes on every gun (Loot's "zmwrap:<wrap>")
	wraps = {
		{ id = "zboards", from = 20, w = 5, grow = 0 }, -- Boarded Up (Epic)
		{ id = "zpeel", from = 35, w = 3, grow = 2 }, -- Locker Rot (Legendary)
		{ id = "zooze", from = 50, w = 2, grow = 3 }, -- Ooze (Exotic, living)
	} :: { { id: string, from: number, w: number, grow: number? } },
	skins = {} :: { { id: string, from: number, w: number, grow: number? } },
	-- the titles (CardStyles' secret titles, each given once through Loot "egg:title:<id>"): an extraction at `at` or
	-- deeper gives that one and the ones under it; reaching a round in a game gives its own (ZombieExtract's round hook)
	titles = {
		extract = { { at = 20, id = "zm_x20", name = "EXTRACTED" }, { at = 35, id = "zm_x35", name = "EVAC VETERAN" },
			{ at = 50, id = "zm_x50", name = "EVAC ELITE" }, { at = 65, id = "zm_x65", name = "LAST CHOPPER OUT" } },
		reach = { { at = 30, id = "zm_r30", name = "SURVIVOR" }, { at = 50, id = "zm_r50", name = "UNDYING" },
			{ at = 100, id = "zm_r100", name = "JANKFIELD LEGEND" } },
	},
	overXp = 10, overXpMax = 250, -- a game over (or left behind): 10 XP a round reached, 250 at most
	gate = { share = 0.15, up = 0.5, active = 0.5 }, -- 15% of the squad's damage or kills, up half the game, active half
}
function ZM.xBand(n: number): any?
	local best = nil
	for _, b in ZM.XR.bands do if n >= b.from then best = b end end
	return best
end
-- the wrap rows open at round n (and whether there's any: no row, no wrap roll)
function ZM.xWraps(n: number): { any }
	local out = {}
	for _, w in ZM.XR.wraps do if n >= (w.from or 0) then table.insert(out, w) end end
	return out
end

-- ------------------------------------------------------------------ the briefing (27 Nov 2026, roblox/docs/ZOMBIES.md 4.14)
-- (the owner: "Can the cutscene static into like a green text pc code style menu? Thats where you select you weapons and
-- passives and stuff?") between the intro's static and its school shot: a starting sidearm and one passive each.
-- server/ZombieBrief.luau checks and applies them; client/ZombieBrief.client.luau draws the terminal
ZM.BRIEF = {
	secs = 18, -- the shared timer from the moment it opens; everyone READY closes it sooner
	at = ZM.X.news.push[2], -- s into the film it opens (the push into the lobby terminal's screen; its power-down plays from the close)
	sidearms = { "revolver", "pistol", "sawnoff", "akimbo" }, -- the revolver's tier: what you start with (and get back)
	-- one for the whole game (going down doesn't lose it, unlike a cola). our own names, plain words
	passives = {
		bonus = { name = "BONUS PAY", desc = "+20% credits from everything you earn.", credit = 1.2 },
		headpay = { name = "HEAD MONEY", desc = "Headshot kills pay 200 credits, not 100.", head = 2 },
		holdon = { name = "HOLD ON", desc = "When you go down you last 60 s, not 30.", bleed = 2 },
		mender = { name = "MENDER", desc = "You start healing 2 s after a hit, not 4.", regenAfter = 2 },
		boardup = { name = "BOARD UP", desc = "Boards go back twice as fast and pay 20 credits each, not 10.", board = 0.5, pay = 2 },
		scrounger = { name = "SCROUNGER", desc = "Every kill puts 2 spare rounds back in the gun you hold.", rounds = 2 },
	} :: { [string]: any },
	order = { "bonus", "headpay", "holdon", "mender", "boardup", "scrounger" },
	-- (29 Nov 2026, the owner: "zombies you select everything you need before the round through the tv!") the gadget too,
	-- one of these (Items ids, their own names on screen); the main loadout's gadget never rides into a game
	gadgets = { "frag", "medkit" },
}

return ZM
