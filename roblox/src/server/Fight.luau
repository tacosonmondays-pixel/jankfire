--!strict
-- the server's fighters: every player and every test dummy, their HP (the server's number is the truth; the Humanoid
-- just shows it), deaths, kill credit, respawns, spawn picking and knockback. the rules themselves are in Rules.luau
-- (pure, tested); this wires them to Roblox. who may hurt whom, where you spawn and whether you respawn are the hub's
-- call (Matches.luau sets Fight.allow / Fight.spawnAt / Fight.holdRespawn): matches are played from the hub's pads
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local STUDIO = game:GetService("RunService"):IsStudio()

local Shared = ReplicatedStorage:WaitForChild("Jankfire")
local Weapons = require(Shared:WaitForChild("Weapons"))
local Hitbox = require(Shared:WaitForChild("Hitbox"))
local WeaponModels = require(Shared:WaitForChild("WeaponModels"))
local GunHats = require(Shared:WaitForChild("GunHats")) -- (the hat on your gun, the loadout's Hats)
local GunSkins = require(Shared:WaitForChild("GunSkins")) -- (your gun's skin, the loadout's Skins)
local Arena = require(Shared:WaitForChild("Arena"))
local Rules = require(script.Parent:WaitForChild("Rules"))
local Remotes = ReplicatedStorage:WaitForChild("JankfireRemotes")
local R = {
	Dmg = Remotes:WaitForChild("Dmg") :: RemoteEvent,
	Kill = Remotes:WaitForChild("Kill") :: RemoteEvent,
	Knock = Remotes:WaitForChild("Knock") :: RemoteEvent,
	Round = Remotes:WaitForChild("Round") :: RemoteEvent,
	Spawn = Remotes:WaitForChild("Spawn") :: RemoteEvent,
	Callout = Remotes:WaitForChild("Callout") :: RemoteEvent,
}
local MatchState = ReplicatedStorage:WaitForChild("Match") :: Folder

type Fighter = Rules.Fighter
local Fight = {}
Fight.byPlayer = {} :: { [Player]: Fighter }
Fight.byModel = {} :: { [Model]: Fighter }
Fight.all = {} :: { Fighter }
Fight.live = true
-- the hub's hooks (Matches.luau replaces these)
Fight.allow = function(_by: Fighter?, _t: Fighter): boolean return true end
Fight.holdRespawn = function(_f: Fighter): boolean return false end
-- (3 Dec 2026, HOUSE HUNT's lobby: the main game's weapons while you wait, no damage; server/Hunt sets these) a hit that
-- Fight.allow refuses can still SPAR: spar(by, t) gives a share of the hit's knock (nil: no spar), and sparHit tells the
-- screens (the shooter's hit marker, the impact) and gives a light knock when the hit carried none
Fight.spar = function(_by: Fighter, _t: Fighter): number? return nil end
Fight.sparHit = function(_by: Fighter, _t: Fighter, _wid: string, _hs: boolean, _at: Vector3?, _kb: Vector3?) end
-- (OwnerDev.server) a kill by the owner's dev powers outside a match: counts for nothing (Fight.died); back after this many s
Fight.devKill = nil :: ((Rules.KillInfo) -> boolean)?
Fight.DEV_RESPAWN = 1
Fight.spawnAt = nil :: ((Fighter) -> (Vector3, Vector3?))?
-- the items' hooks (Utility.luau replaces these): a shield bubble dropping a hit (by = the attacker; from = where
-- damage with nobody behind it came from), a smoke cloud in a sight line (bots' eyes)
Fight.blocks = function(_by: Fighter?, _t: Fighter, _from: Vector3?): boolean return false end
Fight.smokeBlocks = function(_a: Vector3, _c: Vector3): boolean return false end
-- a reverse card: does t send this hit back to by (Utility.luau)
Fight.reflects = function(_by: Fighter, _t: Fighter): boolean return false end
-- sitting a pop quiz, or the seconds after acing one: no damage from anyone else (Utility.luau; the shove still lands,
-- web room.js hitBlocked is checked in damage(), after the knock)
Fight.invulnerable = function(_t: Fighter): boolean return false end
-- sealed in a soap bubble: asked first, a hit only pops it (Utility.luau, the bubble wand)
Fight.soaked = function(_t: Fighter, _by: Fighter?, _wid: string, _from: Vector3?): boolean return false end
-- the classic modes' hooks (Modes.luau): a hit's damage changed by the mode (one in the chamber's Revolver: 999), and
-- no items in a mode without them (Utility.luau asks)
Fight.modDamage = nil :: ((Fighter, number, Fighter?, string) -> number)?
-- (the Overdrive Rig gadget, Rig.server, 19 Nov 2026) a rigged body's armour takes every hit first; knockback on it x rigKb
Fight.rigSoak = nil :: ((Fighter, number, Fighter?, string) -> number)?
Fight.rigKb = 1
Fight.noItems = function(_f: Fighter): boolean return false end
-- (ZOMBIES, 20 Nov 2026: server/Zombies.luau sets these) a player in a zombies game goes DOWN instead of dying: lastStand
-- takes the killing hit and returns true. a zombie's hits and its death go to zombieHurt / zombieDied only: no feed, no
-- quests, no kill effects or finishers, no anti-cheat aim stats. quiet: shots that don't count toward accuracy
Fight.lastStand = nil :: ((Fighter, number, Fighter?, string) -> boolean)?
Fight.zombieHurt = nil :: ((Fighter, number, Fighter?, string, boolean?) -> ())?
Fight.zombieDied = nil :: ((Rules.KillInfo, Vector3?) -> ())? -- (the hit's shove too: a zombie's ragdoll takes it whole, Zombies.luau)
Fight.quiet = nil :: ((Fighter) -> boolean)?
Fight.hitHs = false -- (the hit being judged right now was a headshot: set by Fight.hurt before modDamage)
Fight.hitAt = nil :: Vector3? -- (and where it landed, when the caller knows: a zombie's limb by the hit point, ZombieSpecial)

local FFA = Weapons.FFA
local now = os.clock

-- ------------------------------------------------------------------ helpers
function Fight.model(f: Fighter): Model?
	if f.kind == "player" then return (f.ref :: Player).Character end
	return f.ref :: Model
end
function Fight.root(f: Fighter): BasePart?
	local m = Fight.model(f)
	return m and m:FindFirstChild("HumanoidRootPart") :: BasePart?
end
function Fight.hum(f: Fighter): Humanoid?
	local m = Fight.model(f)
	return m and m:FindFirstChildOfClass("Humanoid")
end
function Fight.eye(f: Fighter): Vector3?
	local r = Fight.root(f)
	return r and r.Position + Vector3.new(0, Hitbox.EYE_UP - Hitbox.ROOT_UP, 0)
end
function Fight.feet(f: Fighter): Vector3?
	local r = Fight.root(f)
	return r and Hitbox.feet(r.Position)
end
-- the server's own record of where everyone's been (the last 0.75 s, sampled 30 times a second by Combat)
Fight.trail = {} :: { [Fighter]: { { t: number, p: Vector3, cf: CFrame? } } }
-- lag: a shooter sees you where you were a ping and an interpolation step ago, so hit checks (line of sight, "was
-- it aimed at them") look back this many seconds along your trail instead of only at where you are right now
Fight.LAG = 0.6
local ownT = 0
function Fight.track(n: number)
	local own = n - ownT >= 0.5
	if own then ownT = n end
	for _, f in Fight.all do
		local r = Fight.root(f)
		if not r or not f.alive then Fight.trail[f] = nil; continue end
		-- (20 Nov 2026, hit registration) a dummy's or a zombie's body stays the server's to move. Roblox hands an
		-- unanchored body back to the nearest player whenever its parts change (a held weapon welded on, a limb off),
		-- and then that player sees it ahead of this trail: in a test, half the headshots on the moving training
		-- Dummy were refused or paid as body shots, against 10 of 11 heads once the server owned it again
		if own and f.kind ~= "player" and not r.Anchored then
			pcall(function() if r:GetNetworkOwnershipAuto() or r:GetNetworkOwner() ~= nil then r:SetNetworkOwner(nil) end end)
		end
		local tr = Fight.trail[f] or {}
		Fight.trail[f] = tr
		table.insert(tr, { t = n, p = r.Position, cf = r.CFrame }) -- (cf: the body faces somewhere: Hitbox.rayRest)
		while #tr > 0 and tr[1].t < n - 0.75 do table.remove(tr, 1) end
	end
	for k in Fight.trail do if not table.find(Fight.all, k) then Fight.trail[k] = nil end end
end
-- how fast the server SAW you move over the last 0.3 s (flat), or nil if it hasn't watched long enough
function Fight.seenSpeed(f: Fighter): number?
	local tr = Fight.trail[f]
	if not tr or #tr < 2 then return nil end
	local d, t0 = 0, nil
	for i = 2, #tr do
		if tr[i].t < now() - 0.3 then continue end
		t0 = t0 or tr[i - 1].t
		local a, b = tr[i - 1].p, tr[i].p
		local s = Vector3.new(b.X - a.X, 0, b.Z - a.Z).Magnitude
		if s < 1.5 * Weapons.S then d += s end
	end
	local dt = if t0 then tr[#tr].t - t0 else 0
	return if dt < 0.15 then nil else d / dt
end
-- the speed allowance on range / reach: what your character claims, capped at 1.25x what the server saw (0 for the
-- first 0.25 s of a life), so a faked velocity can't stretch your reach (web room.js speedOf)
function Fight.speed(f: Fighter): number
	local r = Fight.root(f)
	if not r or now() - f.spawnT < 0.25 then return 0 end
	local seen = Fight.seenSpeed(f)
	return math.min(r.AssemblyLinearVelocity.Magnitude, 1.25 * (seen or 0))
end
-- where a parrier faces: where they looked when they opened the guard (body facing lags in third person)
function Fight.facing(f: Fighter): Vector3
	if f.parryYaw then return Vector3.new(-math.sin(f.parryYaw), 0, -math.cos(f.parryYaw)) end
	local r = Fight.root(f)
	return if r then r.CFrame.LookVector else Vector3.zAxis
end
function Fight.of(x: any): Fighter?
	if typeof(x) ~= "Instance" then return nil end
	if x:IsA("Player") then return Fight.byPlayer[x :: Player] end
	if x:IsA("Model") then return Fight.byModel[x :: Model] end
	return nil
end

-- the solid map only (the city's look-only boxes are CanQuery = false), for line of sight and the marbles
local mapParams = RaycastParams.new()
mapParams.FilterType = Enum.RaycastFilterType.Include
function Fight.castMap(o: Vector3, d: Vector3, len: number): RaycastResult?
	local map = workspace:FindFirstChild("Map")
	if not map then return nil end
	mapParams.FilterDescendantsInstances = { map }
	return workspace:Raycast(o, d * len, mapParams)
end
-- where the target's feet are and were: now first, then back along the trail for Fight.LAG seconds (win: fewer, for
-- one shooter's own latency: Latency.window)
function Fight.path(t: Fighter, win: number?): { Vector3 }
	local out = {}
	local feet = Fight.feet(t)
	if feet then table.insert(out, feet) end
	local tr = Fight.trail[t]
	if tr then
		local n = now()
		for i = #tr, 1, -1 do
			if n - tr[i].t > (win or Fight.LAG) then break end
			table.insert(out, Hitbox.feet(tr[i].p))
		end
	end
	return out
end
-- (25 Nov 2026, the real body) the root's frames: now first, then back along the trail for win seconds (nil: Fight.LAG),
-- with steps-1 frames between two samples that are apart (a runner's head moves ~0.7 studs between the 30 a second
-- samples), so a shot is checked against the body where the shooter could have seen it, not just where it was sampled
function Fight.pathCF(t: Fighter, win: number?, steps: number?): { CFrame }
	local out: { CFrame } = {}
	local r = Fight.root(t)
	if r then table.insert(out, r.CFrame) end
	local tr = Fight.trail[t]
	if tr then
		local n = now()
		local k = math.max(1, steps or 1)
		local prev: CFrame? = out[1]
		for i = #tr, 1, -1 do
			if n - tr[i].t > (win or Fight.LAG) then break end
			local cf = tr[i].cf or CFrame.new(tr[i].p)
			if prev and k > 1 and (prev.Position - cf.Position).Magnitude > 0.05 then
				for j = 1, k - 1 do table.insert(out, prev:Lerp(cf, j / k)) end
			end
			table.insert(out, cf)
			prev = cf
		end
	end
	return out
end
-- can `from` see any of the target's head, chest or feet + 1 m: where they are now, or (lag) where they were a moment
-- ago, so a hit that landed just before they reached cover still counts. the look back tries every 4th sample
-- (about every 0.13 s), so a blocked shot costs a handful of rays, not dozens
function Fight.sees(from: Vector3, t: Fighter): boolean
	local function cast(o: Vector3, d: Vector3, l: number): boolean return Fight.castMap(o, d, l) ~= nil end
	local path = Fight.path(t)
	if #path == 0 then return false end
	if Rules.sees(cast, from, path[1]) then return true end
	for i = 5, #path, 4 do
		if Rules.sees(cast, from, path[i]) then return true end
	end
	return false
end

-- ------------------------------------------------------------------ the weapon others see in your hand
local HAND_K = 3 * 1.5
-- the hub is weapons-free (owner, 2026-11-14): a player standing in the hub (Zone "hub") holds nothing; the training
-- room and matches arm you as usual. HubHolster re-runs this whenever your Zone changes
function Fight.holstered(f: Fighter): boolean
	-- (DevArms: the owner's dev weapons in the hub, OwnerDev.server; only the server sets it, only on the owner)
	-- (Unarmed, 26 Nov 2026: a HOLDOUT hider in a round, set by the server's HuntRound: holds nothing, as in the hub)
	if f.kind == "player" and (f.ref :: Player):GetAttribute("Unarmed") == true then return true end
	return f.kind == "player" and (f.ref :: Player):GetAttribute("Zone") == "hub" and (f.ref :: Player):GetAttribute("DevArms") ~= true
end
function Fight.showWeapon(f: Fighter)
	local m = Fight.model(f)
	if not m then return end
	local old = m:FindFirstChild("HeldWeapon")
	if old then old:Destroy() end
	if not f.alive then return end -- (a dead body holds nothing: Fight.died took its gun)
	if Fight.holstered(f) then return end
	local hand = m:FindFirstChild("RightHand") :: BasePart? or m:FindFirstChild("Right Arm") :: BasePart?
	if not hand then return end
	local w = WeaponModels.build(f.held, HAND_K, if f.kind == "player" then GunSkins.skinFor(f.ref :: Player, f.held) else nil)
	if not w or not w.PrimaryPart then return end
	w.Name = "HeldWeapon"
	if f.held == "katana" then WeaponModels.setKatana(w, f.kat, HAND_K) end
	if f.kind == "player" then -- its wrap (the loadout screen), so everyone sees your paint job
		local wid, md = WeaponModels.wrapFor(f.ref :: Player, f.held)
		if wid then WeaponModels.wrap(w, wid, md) end
		GunHats.attach(w, f.held, GunHats.hatFor(f.ref :: Player, f.held), HAND_K, nil, GunHats.THIRD) -- and its hat
	end
	local grip = w.PrimaryPart:FindFirstChild("Grip") :: Attachment?
	local off = if grip then grip.Position else Vector3.zero
	-- in the fist, pointing where the forearm points (the arm is raised to the aim by the client's animation)
	w:PivotTo(hand.CFrame * CFrame.new(0, -hand.Size.Y * 0.35, 0) * CFrame.Angles(-math.pi / 2, 0, 0) * CFrame.new(-off))
	local weld = Instance.new("WeldConstraint")
	weld.Name = "HandWeld"; weld.Part0 = hand; weld.Part1 = w.PrimaryPart; weld.Parent = w.PrimaryPart
	w:SetAttribute("Weapon", f.held)
	w.Parent = m
end

-- ------------------------------------------------------------------ hp, knockback, kills
local function syncHp(f: Fighter)
	local hum = Fight.hum(f)
	if hum then
		hum.MaxHealth = f.maxHp or Weapons.HP
		hum.Health = math.max(0, f.hp)
	end
	if f.kind == "player" then
		(f.ref :: Player):SetAttribute("Hp", math.max(0, math.ceil(f.hp)))
		;(f.ref :: Player):SetAttribute("HpMax", f.maxHp) -- (a classic mode's own HP, infection's zombies: nil = 100)
	end
end
Fight.syncHp = syncHp

-- knockback (studs/s): a player's own client moves them, so it goes to their client; a dummy is the server's
function Fight.knock(t: Fighter, v: Vector3, wid: string)
	if v.Magnitude < 1e-3 then return end
	local ru = (t :: any).rigUntil -- (the Overdrive Rig: a rigged body barely moves when hit)
	if ru and os.clock() < ru then v *= Fight.rigKb end
	-- (19 Nov 2026, the fling fix) a body on its back on marbles has nothing to stop it: a knock lands SLIP.knock at most
	-- (its slip's own shove came first: the Hand Slapper hurts, then slips)
	local Sl = Weapons.SLIP
	if now() - (t.slipT or -math.huge) < Sl.time and v.Magnitude > Sl.knock then v = v.Unit * Sl.knock end
	if t.kind == "player" then
		R.Knock:FireClient(t.ref :: Player, v, wid)
	else
		local r = Fight.root(t)
		if r then r.AssemblyLinearVelocity += v end
	end
end

local function boardRow(f: Fighter): { any }
	return { f.name, f.kills, f.deaths, if f.kind == "player" then (f.ref :: Player).UserId else 0 }
end

local onKillHooks: { (Rules.KillInfo) -> () } = {}
function Fight.onKill(fn: (Rules.KillInfo) -> ()) table.insert(onKillHooks, fn) end
-- every bit of HP that really comes off someone: (victim, hp taken, by, weapon, headshot). matches count damage dealt
-- with it, Stats.luau hits and headshots
local onHurtHooks: { (Fighter, number, Fighter?, string, boolean?) -> () } = {}
function Fight.onHurt(fn: (Fighter, number, Fighter?, string, boolean?) -> ()) table.insert(onHurtHooks, fn) end
-- every attack the server took: a shot (Combat's Fire, once it passed Rules.fire) or a swing. Stats.luau's accuracy
local onShotHooks: { (Fighter, string) -> () } = {}
function Fight.onShot(fn: (Fighter, string) -> ()) table.insert(onShotHooks, fn) end
function Fight.shot(f: Fighter, wid: string)
	if Fight.quiet and Fight.quiet(f) then return end -- (a zombies game: its shots are its own)
	for _, fn in onShotHooks do fn(f, wid) end
end
-- what a shot looked like (its end points) and swings (kind "swing"), for anyone keeping them: the match recorder
-- (Recorder.luau). each hook runs in a pcall, so a slip there never stops a shot
local shotFxHooks: { (Fighter, string, { Vector3 }?, string?) -> () } = {}
function Fight.onShotFx(fn: (Fighter, string, { Vector3 }?, string?) -> ()) table.insert(shotFxHooks, fn) end
function Fight.shotFx(f: Fighter, wid: string, ends: { Vector3 }?, kind: string?)
	for _, fn in shotFxHooks do
		local ok, err = pcall(fn, f, wid, ends, kind)
		if not ok then warn("[jankfire] a shot hook failed: " .. tostring(err)) end
	end
end

local function scheduleRespawn(f: Fighter)
	local delay = if f.kind == "dummy" then 3 else FFA.respawn
	task.delay(delay, function()
		if f.alive or not table.find(Fight.all, f) then return end
		if f.kind == "player" and Fight.holdRespawn(f) then return end -- in a match: you're back with the next round
		Fight.spawn(f)
	end)
end

Fight.hitKs = nil :: boolean? -- (4 Dec 2026, grapple combat: the hit being applied is a kick-shot, Combat's applyHitscan)

-- the long-shot marks' distances, metres (a scoped gun's kill; any other's)
Fight.LONG_SCOPED, Fight.LONG_ANY = 40, 60
Fight.shotMark = nil :: any -- (the shot being applied: Combat's applyHitscan, for the kill's marks)

-- (12 Dec 2026, the owner: "kill effects that make parts explode, when the parts explode you can collide with them which
-- is annoying") a dead body's parts go into JFGibs the moment it dies: they still land on the floor (JFGibs collides
-- with Default) but no living body bumps into them (JFPlayers, VipGuest, the Shredder's JFShredded). A dummy's or a
-- bot's body stayed in Default, which the players' groups collide with, and under a kill effect it's hidden on every
-- screen: an invisible wall. CanQuery off only counts once CanCollide is off too (a body a kill effect froze:
-- FlairServer.freeze); bullets only ever cast against the map and the living. Every body is a fresh one at respawn, so
-- nothing is put back
do
	local PhysicsService = game:GetService("PhysicsService")
	local groups = { "JFGibs", "JFPlayers", "VipGuest", "JFShredded" }
	for _, g in groups do pcall(function() PhysicsService:RegisterCollisionGroup(g) end) end
	for _, g in groups do pcall(function() PhysicsService:CollisionGroupSetCollidable("JFGibs", g, false) end) end
end
function Fight.loosenBody(m: Model)
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") then p.CollisionGroup = "JFGibs"; p.CanQuery = false; p.CanTouch = false end
	end
end

-- a death: the body flies apart with the hit (jank), the feed, the katana, the score
function Fight.died(info: Rules.KillInfo, vel: Vector3?)
	local v = info.v
	syncHp(v)
	local hum = Fight.hum(v)
	if hum and hum.Health > 0 then hum.Health = 0 end
	local m = Fight.model(v)
	-- the gun goes with the life (18 Nov 2026, the owner: "after you kill someone their gun is still there"). every
	-- client hides the server's HeldWeapon and draws its own copy (ThirdPerson), and lets the server's be seen again
	-- when the body goes limp: so the server's gun and its hat came apart with the body, were flung with it, and stayed
	-- (for everyone) till the body went. it goes now, in the same step as the Health that tells the clients. a Tool
	-- in the hand (the Shredder) goes back into the backpack
	if m then
		local hw = m:FindFirstChild("HeldWeapon")
		if hw then hw:Destroy() end
		if hum and m:FindFirstChildOfClass("Tool") then pcall(function() hum:UnequipTools() end) end
	end
	-- (a zombie: not flung apart piece by piece; Zombies.luau ragdolls it whole and gives it the shove, 27 Nov 2026)
	if m and v.kind ~= "zombie" then Fight.loosenBody(m) end -- (its pieces pass through people and rays: above)
	if m and vel and v.kind ~= "zombie" then
		task.defer(function()
			for _, p in m:GetDescendants() do
				if p:IsA("BasePart") and p.Name ~= "HumanoidRootPart" then
					p.AssemblyLinearVelocity = vel * 0.6 + Vector3.new(math.random() * 20 - 10, math.random() * 18, math.random() * 20 - 10)
					p.AssemblyAngularVelocity = Vector3.new(math.random() * 20 - 10, math.random() * 20 - 10, math.random() * 20 - 10)
				end
			end
		end)
	end
	-- (a zombie: the zombies game takes it from here: its ragdoll, its limbs, Zombies.luau / ZombieSpecial.luau)
	if v.kind == "zombie" then
		if Fight.zombieDied then Fight.zombieDied(info, vel) end
		return
	end
	-- a kill outside a match by the owner's dev powers (a dev weapon in the hub, a fall after a fling: OwnerDev.server
	-- says so) counts for nothing: no feed, no kill hooks (stats, quests, kill effects, finishers), no score, and the
	-- victim is back at once
	if Fight.devKill and Fight.devKill(info) then
		if info.k and info.k ~= v and v.kind ~= "dummy" then info.k.kills = math.max(0, info.k.kills - 1) end
		v.deaths = math.max(0, v.deaths - 1)
		task.delay(Fight.DEV_RESPAWN or 1, function()
			if not v.alive and table.find(Fight.all, v) then Fight.spawn(v) end
		end)
		return
	end
	local k = info.k
	if k and k.kind == "player" then
		local kp = k.ref :: Player
		kp:SetAttribute("Kat", k.kat)
		kp:SetAttribute("Kills", k.kills)
		local km = Fight.model(k)
		if km then km:SetAttribute("Kat", k.kat) end
		if (info.w == "katana" or info.w == "parry") and k.held == "katana" then Fight.showWeapon(k) end
	end
	if v.kind == "player" then
		local vp = v.ref :: Player
		vp:SetAttribute("Kat", 0); vp:SetAttribute("Deaths", v.deaths)
	end
	-- the kill's marks (4 Dec 2026, the owner: "Can there be an icon for no scope and airborne shot with a sniper and
	-- have distance marker if it's a long shot?"): no-scope and airborne from the killing shot (Combat sets
	-- Fight.shotMark round its hurt: a scoped gun only), and how far apart they were in the game's metres (Weapons.S,
	-- the range signs' and the m/s line's), shown from 40 m on a scoped gun's kill and 60 m on anything else's
	local mk = nil
	if k and k ~= v and k.kind == "player" and info.w ~= "void" then
		local sm = if Fight.shotMark and Fight.shotMark.by == k then Fight.shotMark else nil
		local kr, vr = Fight.root(k), Fight.root(v)
		local m = if kr and vr then math.floor((kr.Position - vr.Position).Magnitude / Weapons.S + 0.5) else 0
		local far = m >= (if sm and sm.scoped then Fight.LONG_SCOPED else Fight.LONG_ANY)
		if (sm and (sm.ns or sm.air)) or far then
			mk = { ns = if sm and sm.ns then true else nil, air = if sm and sm.air then true else nil, m = if far then m else nil }
		end
	end
	-- the feed (dummies never show in it, like the web game: the killer just gets "dummy down")
	R.Kill:FireAllClients({
		k = if k then k.name else nil, kid = if k and k.kind == "player" then (k.ref :: Player).UserId else nil,
		v = v.name, vid = if v.kind == "player" then (v.ref :: Player).UserId else nil, dummy = v.kind == "dummy",
		w = info.w, via = info.via, kat = if k then k.kat else nil, mk = mk,
	})
	scheduleRespawn(v)
	for _, fn in onKillHooks do fn(info) end
end

-- the one way damage lands: knockback first (it lands even through spawn protection, like the web game), then HP.
-- a shield bubble drops the whole hit, shove and all (web hurt: bubbleBlocks before knock). from = where damage with
-- nobody behind it came from (a frag whose thrower has left). plain = straight to HP, no dome or card asked (web
-- room.js damage(): the duck's crush and its near-the-middle damage)
function Fight.hurt(t: Fighter, amt: number, by: Fighter?, wid: string, hs: boolean, kb: Vector3?, at: Vector3?, from: Vector3?, plain: boolean?): number
	if not t.alive then return 0 end
	if t.onlyFor ~= nil and not (by and by.ref == t.onlyFor) then return 0 end -- (somebody else's range Carl: RangeTest)
	if Fight.soaked(t, by, wid, from) then return 0 end -- (sealed in a soap bubble: the first hit, a friend's too, only pops it)
	if not Fight.allow(by, t) then
		local k = if by and by ~= t and by.alive then Fight.spar(by, t) else nil
		if k then
			if kb and k > 0 then Fight.knock(t, kb * k, wid) end
			Fight.sparHit(by :: Fighter, t, wid, hs, at, kb)
		end
		return 0
	end
	if not plain and Fight.blocks(by, t, from) then return 0 end
	-- a reverse card up: the whole hit goes back to whoever sent it, its shove mirrored (web hurt)
	if not plain and by and by ~= t and by.alive and Fight.reflects(by, t) then
		t, by = by, t
		if kb then kb = Vector3.new(-kb.X, kb.Y, -kb.Z) end
		local r = Fight.root(t)
		at = if r then r.Position else nil
	end
	if kb then Fight.knock(t, kb, wid) end
	-- (a shove with no damage still marks who did it, so a fall now is theirs: web hurt tags every hit)
	if by and amt <= 0 and kb then Rules.tagged(t, by, wid, now()) end
	if by and by ~= t and Fight.invulnerable(t) then return 0 end
	Fight.hitHs = hs -- (this hit's headshot, for modDamage: a zombies Hard Hat, Zombies.luau)
	Fight.hitAt = at
	if Fight.modDamage and amt > 0 then amt = Fight.modDamage(t, amt, by, wid) end
	if Fight.rigSoak and amt > 0 then amt = Fight.rigSoak(t, amt, by, wid) end -- (the Overdrive Rig's armour first)
	-- (a zombies game: a hit that would kill puts you down instead, Zombies.luau)
	if Fight.lastStand and amt > 0 and amt >= t.hp and t.kind ~= "zombie" and Fight.lastStand(t, amt, by, wid) then return t.hp end
	local done, info = Rules.damage(t, amt, by, wid, now())
	if done <= 0 and not info then return 0 end
	if done > 0 then
		if t.kind == "zombie" then
			if Fight.zombieHurt then Fight.zombieHurt(t, done, by, wid, hs) end
		else
			for _, fn in onHurtHooks do fn(t, done, by, wid, hs) end
		end
	end
	syncHp(t)
	R.Dmg:FireAllClients({
		to = if t.kind == "player" then (t.ref :: Player).UserId else nil, model = Fight.model(t),
		from = if by and by.kind == "player" then (by.ref :: Player).UserId else nil,
		a = math.floor(math.min(amt, 999) + 0.5), w = wid, hs = hs, ko = info ~= nil, at = at,
		ks = Fight.hitKs, -- (4 Dec 2026, grapple combat: a kick-shot, Combat's applyHitscan; the shooter's marker turns gold)
	})
	if info then Fight.died(info, if kb then kb else Vector3.new(0, 20, 0)) end
	return done
end

-- the street: "into the smog". whoever shoved you in the last 10 s gets it
function Fight.void(f: Fighter)
	if not f.alive then return end
	local info = Rules.kill(f, nil, "void", now())
	Fight.died(info, nil)
end

-- ------------------------------------------------------------------ spawning
local function spawnPoints(): { Vector3 }
	local out = {}
	local arena = Arena.get() -- (the Rooftop v1 or v2: workspace.Map's attribute Arena)
	local sp = arena and arena:FindFirstChild("Spawns")
	if sp then
		for _, s in sp:GetChildren() do
			if s:IsA("BasePart") then table.insert(out, s.Position + Vector3.new(0, 0.1, 0)) end
		end
	end
	if #out == 0 then table.insert(out, Vector3.new(0, 5, 0)) end
	return out
end
Fight.spawnPoints = spawnPoints

-- the spawn farthest from the nearest living enemy, plus a random 0-45 studs (MODES.md pickSpawn)
function Fight.pickSpawn(f: Fighter): Vector3
	local best, bestScore = nil, -math.huge
	for _, p in spawnPoints() do
		local near = 1e6
		for _, o in Fight.all do
			if o ~= f and o.alive and o.kind == "player" then
				local ft = Fight.feet(o)
				if ft then near = math.min(near, (ft - p).Magnitude) end
			end
		end
		local score = near + math.random() * 15 * Weapons.S
		if score > bestScore then best, bestScore = p, score end
	end
	return best :: Vector3
end

-- after a player's spawn (Loadout.luau: tell the client its keys, hand out the Shredder)
local spawnHooks: { (Fighter) -> () } = {}
function Fight.onSpawn(fn: (Fighter) -> ()) table.insert(spawnHooks, fn) end

local spawning: { [Fighter]: number } = {} -- (os.clock() the body was asked for)
local loadTries: { [Fighter]: number } = {}
-- (4 Dec 2026, join-load. A live join, the owner: "I was in the void for like 30 seconds died and then I could move
-- around"; their client log: no body 45 s after joining, the LastHub read in 0.1 s. A join's spawn steps are stamped on
-- the player (server clock, the first of each only), and the join screen prints them: JoinFightT (a fighter made),
-- JoinSpawnT (the first spawn asked), JoinLoadT (LoadCharacter called), JoinLoadedT (it returned), JoinLoadErr (it failed:
-- why); workspace.FightInitT is when players started getting fighters at all)
local function stampJoin(p: Player, k: string, v: any?)
	if p:GetAttribute(k) == nil then p:SetAttribute(k, if v ~= nil then v else workspace:GetServerTimeNow()) end
end
function Fight.spawning(f: Fighter): number? return spawning[f] end
function Fight.spawn(f: Fighter)
	if f.kind ~= "player" then
		Rules.spawn(f, now())
		if f.ref then Fight.byModel[f.ref] = nil; if f.ref.Parent then f.ref:Destroy() end end
		local make = Fight.makeDummy
		if make then make(f) end
		syncHp(f)
		return
	end
	local p = f.ref :: Player
	if not p.Parent or spawning[f] then return end
	-- the new body first (LoadCharacter yields), THEN alive: until then hits on the old body can't land on the new life
	spawning[f] = os.clock()
	stampJoin(p, "JoinSpawnT")
	local old = p.Character
	if old then Fight.byModel[old] = nil end
	local at, face = Fight.pickSpawn(f), nil
	-- (4 Dec: a spawn point that errors must not stop the spawn: spawning[f] stayed set and the player never got a body)
	if Fight.spawnAt then
		local okA, a, b = pcall(Fight.spawnAt, f)
		if okA and typeof(a) == "Vector3" then at, face = a, b
		else warn(("[jankfire] spawn point for %s failed (%s): the arena's spawns instead"):format(p.Name, tostring(a))) end
	end
	stampJoin(p, "JoinLoadT")
	-- (4 Dec, join-load: LoadCharacter makes the body (CharacterAdded) and then keeps waiting while the avatar's clothes
	-- and accessories load: 2.3 s in Studio, longer on a live server. Meanwhile the body stood where Roblox puts a new one,
	-- (0, 0, 0), with nothing under it: the void. It goes to its spawn the moment it exists; the steps below still run
	-- once LoadCharacter is back)
	local pos0 = at + Vector3.new(0, Hitbox.ROOT_UP + 0.2, 0)
	local look0 = if face and Vector3.new(face.X, 0, face.Z).Magnitude > 1e-3 then Vector3.new(face.X, 0, face.Z).Unit else nil
	local early = p.CharacterAdded:Connect(function(nc: Model)
		if nc ~= old then
			pcall(function() nc:PivotTo(if look0 then CFrame.lookAt(pos0, pos0 + look0) else CFrame.new(pos0)) end)
			stampJoin(p, "JoinEarlyT")
		end
	end)
	local ok, err = pcall(function()
		-- (Studio test knob: this module's attribute TestFailLoads = n fails the next n loads, as a live avatar fetch can)
		local fl = if STUDIO then script:GetAttribute("TestFailLoads") else nil
		if type(fl) == "number" and fl > 0 then
			script:SetAttribute("TestFailLoads", fl - 1)
			error("test: TestFailLoads")
		end
		p:LoadCharacter()
	end)
	early:Disconnect()
	spawning[f] = nil
	stampJoin(p, "JoinLoadedT")
	local ch = p.Character
	-- (4 Dec: LoadCharacter fetches the avatar on a live server and can fail; a failed one used to leave the player with
	-- no body, or a body nobody placed (it fell into the void and died). Now it tries again, up to 5 times)
	if (not ok or not ch) and p.Parent and not f.alive and table.find(Fight.all, f) then
		local n = (loadTries[f] or 0) + 1
		loadTries[f] = n
		stampJoin(p, "JoinLoadErr", tostring(err or "no body"))
		warn(("[jankfire] no body for %s from LoadCharacter (%s), try %d"):format(p.Name, tostring(err or "no body"), n))
		if n <= 5 then task.delay(math.min(n, 3), function()
			if p.Parent and not f.alive and not spawning[f] and table.find(Fight.all, f) then Fight.spawn(f) end
		end) end
		return
	end
	loadTries[f] = nil
	if not ok or not ch or not p.Parent or f.alive or not table.find(Fight.all, f) then return end
	Rules.spawn(f, now())
	-- no regen: HP is the server's
	local hs = ch:FindFirstChild("Health")
	if hs then hs:Destroy() end
	local pos = at + Vector3.new(0, Hitbox.ROOT_UP + 0.2, 0)
	local look = if face and Vector3.new(face.X, 0, face.Z).Magnitude > 1e-3 then Vector3.new(face.X, 0, face.Z).Unit else nil
	ch:PivotTo(if look then CFrame.lookAt(pos, pos + look) else CFrame.new(pos))
	-- (4 Dec: a body that waited on a slow LoadCharacter may have been falling from wherever Roblox put it: it lands still)
	for _, d in ch:GetChildren() do
		if d:IsA("BasePart") then d.AssemblyLinearVelocity = Vector3.zero; d.AssemblyAngularVelocity = Vector3.zero end
	end
	R.Spawn:FireClient(p, at, look) -- (and which way: the client turns its camera to it)
	syncHp(f)
	p:SetAttribute("Kat", 0)
	Fight.showWeapon(f)
	local hum = ch:FindFirstChildOfClass("Humanoid")
	if hum then
		hum.BreakJointsOnDeath = true
		hum.Died:Connect(function()
			-- reset (Esc > Reset) or the engine: counts as a fall (whoever tagged you gets it)
			if f.alive and Fight.model(f) == ch then Fight.void(f) end
		end)
	end
	for _, fn in spawnHooks do task.spawn(fn, f) end
end

-- ------------------------------------------------------------------ players
function Fight.addPlayer(p: Player): Fighter
	local f = Rules.newFighter("player", p.DisplayName, p)
	stampJoin(p, "JoinFightT")
	Fight.byPlayer[p] = f
	table.insert(Fight.all, f)
	p:SetAttribute("Kills", 0); p:SetAttribute("Deaths", 0); p:SetAttribute("Kat", 0)
	p.CharacterAdded:Connect(function(ch)
		Fight.byModel[ch] = f
		ch.AncestryChanged:Connect(function()
			if not ch.Parent and Fight.byModel[ch] == f then Fight.byModel[ch] = nil end
		end)
	end)
	task.defer(Fight.spawn, f)
	return f
end
function Fight.removePlayer(p: Player)
	local f = Fight.byPlayer[p]
	if not f then return end
	Fight.byPlayer[p] = nil
	local i = table.find(Fight.all, f)
	if i then table.remove(Fight.all, i) end
end

-- ------------------------------------------------------------------ the end-of-match board
-- kills high to low, then deaths low to high (MODES.md endRound). dummies aren't on it. only = just these fighters
function Fight.board(only: { Fighter }?): { { any } }
	local rows = {}
	for _, f in only or Fight.all do if f.kind == "player" then table.insert(rows, f) end end
	table.sort(rows, function(a, b)
		if a.kills ~= b.kills then return a.kills > b.kills end
		return a.deaths < b.deaths
	end)
	local out = {}
	for _, f in rows do table.insert(out, boardRow(f)) end
	return out
end

function Fight.init()
	-- (the old free-for-all clock is gone: matches are played from the hub's pads)
	MatchState:SetAttribute("Phase", "hub")
	MatchState:SetAttribute("EndsAt", nil)
	MatchState:SetAttribute("Target", nil)
	Players.CharacterAutoLoads = false
	-- spawns are picked by the server; no ForceField (spawn protection is a server check)
	for _, s in workspace:GetDescendants() do
		if s:IsA("SpawnLocation") then s.Duration = 0 end
	end
	workspace:SetAttribute("FightInitT", workspace:GetServerTimeNow())
	for _, p in Players:GetPlayers() do Fight.addPlayer(p) end
	Players.PlayerAdded:Connect(Fight.addPlayer)
	Players.PlayerRemoving:Connect(Fight.removePlayer)
	-- (4 Dec, join-load) the join's watchman: a player who has never had a body JOIN_KICK s after their fighter was made,
	-- with no spawn under way, gets one asked for again; a spawn still waiting on LoadCharacter after 15 s is reported
	-- (once) in the server's log. it never touches anyone who has had a body (matches hold their dead on purpose)
	task.spawn(function()
		local told: { [Player]: boolean } = setmetatable({}, { __mode = "k" }) :: any
		local kicked: { [Player]: number } = setmetatable({}, { __mode = "k" }) :: any
		while true do
			task.wait(1)
			local now = workspace:GetServerTimeNow()
			for p, f in Fight.byPlayer do
				if not p.Parent or p:GetAttribute("JoinCharT") ~= nil or p.Character ~= nil then continue end
				local made = p:GetAttribute("JoinFightT")
				local s = spawning[f]
				local kicks = tonumber(p:GetAttribute("JoinKicks")) or 0
				if s then
					if os.clock() - s > 15 and not told[p] then
						told[p] = true
						warn(("[jankfire] %s: LoadCharacter has not come back in %d s"):format(p.Name, math.floor(os.clock() - s)))
					end
				elseif not f.alive and type(made) == "number" and now - made > Fight.JOIN_KICK and table.find(Fight.all, f)
					and kicks < 10 and os.clock() - (kicked[p] or 0) > 5 then
					kicked[p] = os.clock()
					p:SetAttribute("JoinKicks", kicks + 1)
					warn(("[jankfire] %s has no body %d s after joining: spawning again"):format(p.Name, math.floor(now - made)))
					task.spawn(Fight.spawn, f)
				end
			end
		end
	end)
end
Fight.JOIN_KICK = 8

return Fight
