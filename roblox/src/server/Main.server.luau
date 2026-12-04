--!strict
-- JANKFIRE (Roblox) server, step 1: run around Rooftop. it owns: the grapple's say-so (range, sight, rate) and the
-- street below (fall in and you die: "into the smog"). movement itself is the client's, like the web game; the
-- movement checks (teleport, noclip, fly, speed) are AntiCheat.server.luau's; damage and hits are Combat's (step 2)
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local PhysicsService = game:GetService("PhysicsService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("Config"))
local HookCheck = require(script.Parent:WaitForChild("HookCheck"))
local HookChargeServer = require(script.Parent:WaitForChild("HookChargeServer")) -- (ranked: 2 grapple charges)
local MeshSwap = require(script.Parent:WaitForChild("MeshSwap"))
local Remotes = ReplicatedStorage:WaitForChild("JankfireRemotes")
local GrappleRemote = Remotes:WaitForChild("Grapple") :: RemoteEvent
local CalloutRemote = Remotes:WaitForChild("Callout") :: RemoteEvent

local map = workspace:WaitForChild("Map")
-- the fall line is your match's arena's (matches run side by side, each in its own site: Matches.killY), else the
-- default arena's
local Matches = require(script.Parent:WaitForChild("Matches"))
local Fight = require(script.Parent:WaitForChild("Fight")) -- (a hook on a person: who they are, kill credit)
local Rules = require(script.Parent:WaitForChild("Rules"))
local swapped = MeshSwap.run(map)
if swapped > 0 then print(("[jankfire] %d Blender models swapped in"):format(swapped)) end

Players.RespawnTime = 2
-- the parts that stop bodies but no rays (WebArena's flag "c": rails, the columns over the roofs) are in JFRayBlind: it
-- collides with the players' groups (JFPlayers, JFShredded, VipGuest) but not with Default, where every ray, rope and
-- bullet is cast. (characters are never left in Default: HubVip and the Shredder put them in JFPlayers / VipGuest)
pcall(function() PhysicsService:RegisterCollisionGroup("JFRayBlind") end)
pcall(function() PhysicsService:CollisionGroupSetCollidable("JFRayBlind", "Default", false) end)

type Info = { hookTimes: { number }, rope: Beam?, anchor: Attachment?, last: Vector3?, lastT: number, tp: number?,
	body: Model?, bodyBlind: number, bodyNext: number, -- (body: the person the rope is tied to)
	bornT: number, -- (when the body loaded: the spawn grace below)
	lockT: number?, lockMelee: boolean?, reelT: number?, -- (26 Nov 2026: the lock-on's start on a person, a melee weapon out then; the last reel's start)
	tieT: number?, tieAt: Vector3?, reelAt: Vector3?, -- (3 Dec 2026, the drop kick's check: when and where the rope went on a person, and where the last reel began)
	owner: Player?, tetherT: number? } -- (4 Dec 2026, grapple combat: whose this is; when the rope tied short on them, the TETHER)
local info: { [Player]: Info } = {}
-- (4 Dec 2026, grapple combat, Config.hook.TETHER) who is tethered to whom, for Combat: melee reach, the backstab, the
-- kick-shot. Combat cuts the rope through GT.onCut when a melee hit lands (below)
local GT = require(script.Parent:WaitForChild("GrappleTether"))

local function dropRope(i: Info)
	if i.rope then i.rope:Destroy(); i.rope = nil end
	if i.anchor then i.anchor:Destroy(); i.anchor = nil end
	i.body = nil
	i.lockT, i.lockMelee = nil, nil
	if i.tetherT and i.owner then GT.ended(i.owner) end
	i.tetherT = nil
end
-- (26 Nov 2026) a swung weapon in their hands right now, the server's word (the lock-on's longer time: Config.hook)
local Melee = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("Melee"))
local WL = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("Weapons")).list :: any
local function meleeOut(p: Player): boolean
	local f = Fight.byPlayer[p]
	return f ~= nil and Melee.swung(WL[f.held])
end

Players.PlayerAdded:Connect(function(p: Player)
	info[p] = { hookTimes = {}, lastT = 0, bodyBlind = 0, bodyNext = 0, bornT = 0, owner = p }
	p.CharacterAdded:Connect(function()
		local i = info[p]
		-- a new body gets moved to its spawn (the hub, the arena) right after it loads: give the teleport check a moment
		if i then dropRope(i); i.last = nil; i.lastT = os.clock() + 0.5; i.bornT = os.clock() end
	end)
end)
Players.PlayerRemoving:Connect(function(p: Player)
	local i = info[p]
	if i then dropRope(i) end
	info[p] = nil
	GT.clear(p)
end)

local function alive(p: Player): (Humanoid?, BasePart?)
	local ch = p.Character
	local hum = ch and ch:FindFirstChildOfClass("Humanoid")
	local root = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not hum or not root or hum.Health <= 0 then return nil, nil end
	return hum, root
end

-- the rope everyone sees, from the hooker's hand to a1 (the hooker's own client hides this one: it draws its own)
local function tieRope(i: Info, p: Player, a1: Attachment)
	dropRope(i)
	local root = (p.Character :: Model):FindFirstChild("HumanoidRootPart")
	-- (the hold session, 18 Nov 2026: R6 bodies too) the hand: since 3 Dec 2026 the LEFT one (main for the owner: the rope
	-- leaves your raised left hand, the gun stays in the right): R15's LeftHand, an R6 body's Left Arm (its grip at the end)
	local hand = (p.Character :: Model):FindFirstChild("LeftHand") or (p.Character :: Model):FindFirstChild("Left Arm") or root
	local a0 = hand and ((hand.Name == "Left Arm" and hand:FindFirstChild("LeftGripAttachment")) or hand:FindFirstChildWhichIsA("Attachment"))
	local b = Instance.new("Beam")
	b.Name = "Rope_" .. p.UserId -- (AntiCheat reads this name: on a rope, no fly checks)
	b.Attachment0 = a0; b.Attachment1 = a1
	b.Width0 = 0.25; b.Width1 = 0.25; b.FaceCamera = true; b.Segments = 1
	b.Color = ColorSequence.new(Color3.fromRGB(236, 238, 242), Color3.fromRGB(176, 182, 192)) -- (a pale steel cable, like the one its owner sees)
	b.LightEmission = 0.3
	b:SetAttribute("Owner", p.UserId)
	b.Parent = workspace.Terrain
	i.rope, i.anchor = b, a1
end

-- the yank (18 Nov 2026, the owner: "when you grapple someone maybe you can press a button to like pull them towards
-- you??"; Move.client's tryYank): with the rope on a person, one pull toward the hooker, and the rope goes. the shove
-- goes through Fight.knock (the anti-cheat knows it); an enemy or a training dummy is tagged like the hook itself, so a
-- fall within 10 s is the yanker's kill via the grapple. anyone you can't hurt (a teammate, another player in training)
-- gets Config.hook.yankMate of the pull and no tag: a rescue. where weapons work only (not the hub), one every yankCool
-- (YankT on the yanker, server time: their client and the phone's YANK button read it). everyone draws the snap
-- (GrappleYank.client: the rope taut, its crack, a trail on them)
local Dummies = require(script.Parent:WaitForChild("Dummies"))
local YANK_ZONES = { match = true, training = true, playground = true }
local function yankV(from: Vector3, to: Vector3, k: number): Vector3
	local H = Config.hook
	local d = Vector3.new(from.X - to.X, 0, from.Z - to.Z)
	local dist = d.Magnitude
	local dir = if dist > 0.1 then d / dist else Vector3.zero
	-- (sideways: enough to fly about yankAir s and come down a fifth of the way short of you, never past yankSpeed)
	local side = math.min(H.yankSpeed, dist * 0.8 / H.yankAir) * k
	local up = (H.yankUp + math.clamp(from.Y - to.Y, 0, H.yankClimb)) * (if k < 1 then 0.75 else 1)
	return dir * side + Vector3.new(0, up, 0)
end
-- the FAST YANK's pull on a training dummy (4 Dec 2026, Config.hook.YANK_FAST): the server drives its body along the
-- plan (yankPath: the same arc a player's own Move.client flies), one body for yankT s, then brakes it where it lands
local function yankPath(s0: Vector3, pl: { land: Vector3, vel: Vector3, T: number, hump: number }, t: number): Vector3
	local u = math.clamp(t / pl.T, 0, 1)
	local e = 1 - (1 - u) * (1 - u) -- (fast off, easing in: no slam into you)
	return s0 + (pl.land - s0) * e + pl.vel * math.min(t, pl.T) + Vector3.new(0, pl.hump * math.sin(math.pi * u), 0)
end
local function dummyYank(tf: any, tm: Model, troot: BasePart, pl: { land: Vector3, vel: Vector3, T: number, hump: number })
	local s0, t0 = troot.Position, os.clock()
	-- (its legs off while it flies and a beat after: a training dummy's brain stood it up and walked it along its rail,
	-- and its Humanoid ate the pull. Studio, 4 Dec: Dummies.hold, the brain's own slip clock)
	pcall(Dummies.hold, tf, pl.T + 0.4)
	local conn: RBXScriptConnection
	conn = RunService.Heartbeat:Connect(function(dt: number)
		if not troot.Parent then conn:Disconnect(); return end
		local t = os.clock() - t0
		if t >= pl.T then
			conn:Disconnect()
			troot.AssemblyLinearVelocity = Vector3.new(pl.vel.X * 0.5, math.min(pl.vel.Y, 0), pl.vel.Z * 0.5)
			-- (down again: its slide braked, as the 18 Nov yank's)
			task.spawn(function()
				local rp = RaycastParams.new()
				rp.FilterType = Enum.RaycastFilterType.Exclude
				rp.FilterDescendantsInstances = { tm }
				local b0 = os.clock()
				while os.clock() - b0 < 2 and troot.Parent do
					local tv = troot.AssemblyLinearVelocity
					if tv.Y <= 1 and workspace:Raycast(troot.Position, Vector3.new(0, -3.5, 0), rp) then
						troot.AssemblyLinearVelocity = Vector3.new(tv.X * 0.15, tv.Y, tv.Z * 0.15)
						break
					end
					task.wait()
				end
			end)
			return
		end
		local v = (yankPath(s0, pl, t + dt) - troot.Position) / math.max(dt, 1 / 240)
		if v.Magnitude > 400 then v = v.Unit * 400 end
		troot.AssemblyLinearVelocity = v
	end)
end
local function yank(p: Player, i: Info, myPos: unknown, myVel: unknown)
	-- (4 Dec 2026, main: "Log every refused yank and why") each refusal is printed, and its why goes back with the cut
	local function stop(why: string)
		print(("[jankfire] yank refused (%s): %s"):format(p.Name, why))
		dropRope(i)
		GrappleRemote:FireClient(p, "cut", why)
	end
	local tm = i.body
	local hum, root = alive(p)
	if not tm or not hum or not root then return stop("nobody there") end
	local ready = p:GetAttribute("YankT")
	if type(ready) == "number" and workspace:GetServerTimeNow() < ready - 0.15 then return stop("recharging") end -- (a little slack for the clocks)
	if not YANK_ZONES[Matches.zoneOf(p)] or p:GetAttribute("LoadoutWindow") ~= nil or Matches.roundLocked(p) then return stop("not here") end
	local tp = Players:GetPlayerFromCharacter(tm)
	local tf = Fight.of(tp or tm)
	local troot = tm:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not tf or not tf.alive or not troot or not tm:IsDescendantOf(workspace) then return stop("gone") end
	-- (held where they are: a soap bubble, a cage, a pop quiz, the loadout window before a round)
	if tp and (tp:GetAttribute("Trap") or tp:GetAttribute("Jail") or tp:GetAttribute("Quiz") or tp:GetAttribute("LoadoutWindow") ~= nil) then return stop("held") end
	local from, to = root.Position, troot.Position
	if (to - from).Magnitude > Config.hook.range + Config.check.hookSlack + 20 then return stop("out of range") end
	-- (4 Dec 2026: the heartbeat's own allowance; a yanker on the move lost sight for a beat on the server's copy)
	if i.bodyBlind > Config.hook.bodyBlind + 0.4 then return stop("out of sight") end
	local mf = Fight.byPlayer[p]
	local full = mf ~= nil and mf ~= tf and Fight.allow(mf, tf)
	local v = yankV(from, to, if full then 1 else Config.hook.yankMate)
	p:SetAttribute("YankT", workspace:GetServerTimeNow() + Config.hook.yankCool)
	if full then Rules.tagged(tf, mf :: any, "grapple", os.clock()) end
	local H = Config.hook
	if H.YANK_FAST and (tf.kind == "dummy" or tp) then
		-- the FAST YANK (4 Dec 2026): to yankFront in front of where you'll be. where you are and how you're moving is your
		-- client's word (it moves your body: the server's copy is a beat behind and reads a reel as standing still), held
		-- to the server's copy; led by your lag (the press is that old) and theirs (their pull starts that much later)
		local lag = math.clamp(p:GetNetworkPing() + 0.05, 0.05, 0.35)
		local at = from
		if typeof(myPos) == "Vector3" and (myPos - from).Magnitude <= 45 then at = myPos :: Vector3 end
		local vel = Vector3.zero
		if typeof(myVel) == "Vector3" and (myVel :: Vector3).Magnitude == (myVel :: Vector3).Magnitude then
			vel = myVel :: Vector3
			if vel.Magnitude > 200 then vel = vel.Unit * 200 end
		end
		local lagV = if tp then math.clamp(tp:GetNetworkPing(), 0, 0.35) else 0
		-- (the lead is your run across the line, up or down, or away: not your speed toward them, mostly the rope's own
		-- pull, which stops with the yank. Studio, 4 Dec: led by a 50 studs/s pull, a dummy flew away to "meet" you)
		local line = Vector3.new(to.X - at.X, 0, to.Z - at.Z)
		line = if line.Magnitude > 0.1 then line.Unit else Vector3.zAxis
		local lead = vel - line * math.max(0, vel:Dot(line))
		local here = at + lead * lag
		local flat = Vector3.new(to.X - here.X, 0, to.Z - here.Z)
		local dir = if flat.Magnitude > 0.1 then flat.Unit else Vector3.zAxis
		local dist = (to - here).Magnitude
		local T = math.max(H.yankT, dist / H.yankMax)
		if lead.Magnitude * (lagV + T) > 10 then lead = lead.Unit * (10 / (lagV + T)) end -- (at most 10 studs of lead)
		local plan = { land = here + lead * lagV + dir * H.yankFront, vel = lead, T = T,
			hump = math.min(H.yankHumpMax, dist * H.yankHump) }
		if tf.kind == "dummy" then
			dummyYank(tf, tm, troot, plan) -- (no marble slip first: it fought the drive, Studio 4 Dec)
		else
			-- (their client flies them: YANKED, Move.client; the anti-cheat stays out of its way meanwhile)
			(tp :: Player):SetAttribute("ACGrace", os.clock() + plan.T + lagV * 2 + 0.8)
			GrappleRemote:FireClient(tp :: Player, "yanked", plan.land, plan.vel, plan.T, plan.hump, p.Character)
		end
		if full and mf then pcall(function() require(script.Parent:WaitForChild("ScytheCombo")).step(mf :: any, tf, "yank") end) end
		GrappleRemote:FireAllClients("yank", p.Character, tm, not full, plan.T)
		dropRope(i)
		return
	end
	if tf.kind == "dummy" then
		-- (a training dummy's legs would walk the pull off: it goes over for it, like a marble slip, chest first to you)
		pcall(Dummies.slip, tf)
		troot.AssemblyLinearVelocity = Vector3.zero
		local flat = Vector3.new(v.X, 0, v.Z)
		local d = if flat.Magnitude > 0.1 then flat.Unit else Vector3.zAxis
		troot.AssemblyAngularVelocity = Vector3.new(d.Z, 0, -d.X) * 6
		-- and it stops where it comes down: flat on its back it slid on 30 studs past the yanker (the v796 test), so
		-- the moment it's down again its slide is braked (a player's own movement friction does this for them)
		task.spawn(function()
			local rp = RaycastParams.new()
			rp.FilterType = Enum.RaycastFilterType.Exclude
			rp.FilterDescendantsInstances = { tm }
			local t0 = os.clock()
			task.wait(0.2)
			while os.clock() - t0 < 2.5 and troot.Parent do
				local tv = troot.AssemblyLinearVelocity
				if tv.Y <= 1 and workspace:Raycast(troot.Position, Vector3.new(0, -3.5, 0), rp) then
					troot.AssemblyLinearVelocity = Vector3.new(tv.X * 0.15, tv.Y, tv.Z * 0.15)
					break
				end
				task.wait()
			end
		end)
	end
	Fight.knock(tf, v, "grapple")
	if full and mf then pcall(function() require(script.Parent:WaitForChild("ScytheCombo")).step(mf :: any, tf, "yank") end) end -- (the combo's 2nd step)
	GrappleRemote:FireAllClients("yank", p.Character, tm, not full)
	dropRope(i)
end

-- the reel (19 Nov 2026, the owner: "the same way how you press F to push people in, I want a button that reels you
-- in"; Move.client's tryReel, a HOLD since 26 Nov 2026): with your rope on anything, you're pulled along it to its end,
-- the yank's mirror. the client starts at once; here: the say-so (a rope of yours, in range, after GO, not held, one
-- every reelCool: ReelT on you, server time), the anti-cheat told (ACGrace for the longest pull), and "reel" back. too
-- soon: "reelno" (the client stops, the rope stays). on an enemy it's the Scythe combo's second step, like a yank
local function reel(p: Player, i: Info)
	local function stop(why: string)
		dropRope(i)
		GrappleRemote:FireClient(p, "cut", why)
	end
	if not Config.hook.REEL then return end -- (off since 19 Nov 2026: X is the AUTO GRAPPLE. the rope stays)
	local hum, root = alive(p)
	if not hum or not root or not i.rope or not i.anchor or not i.anchor.Parent then return stop("no rope") end
	local ready = p:GetAttribute("ReelT")
	if type(ready) == "number" and workspace:GetServerTimeNow() < ready - 0.15 then GrappleRemote:FireClient(p, "reelno"); return end -- (too soon: the rope stays)
	if Matches.roundLocked(p) or p:GetAttribute("LoadoutWindow") ~= nil then return stop("not yet") end
	if p:GetAttribute("Trap") or p:GetAttribute("Jail") or p:GetAttribute("Quiz") then return stop("held") end
	local to = (i.anchor :: Attachment).WorldPosition
	local dist = (to - root.Position).Magnitude
	if dist > Config.hook.range + Config.check.hookSlack + 20 then return stop("out of range") end
	local H = Config.hook
	local dur = H.reelMax -- (a hold: as long as the longest, the client lets go sooner)
	p:SetAttribute("ACGrace", os.clock() + dur + 0.8) -- (the anti-cheat: this pull is the server's say)
	p:SetAttribute("ReelT", workspace:GetServerTimeNow() + H.reelCool)
	i.reelT = os.clock()
	i.reelAt = root.Position
	local tm = i.body
	if tm then
		local mf, tf = Fight.byPlayer[p], Fight.of(Players:GetPlayerFromCharacter(tm) or tm)
		if mf and tf and mf ~= tf and Fight.allow(mf, tf) then
			pcall(function() require(script.Parent:WaitForChild("ScytheCombo")).step(mf :: any, tf, "yank") end)
		end
	end
	GrappleRemote:FireClient(p, "reel", dur)
	-- (4 Dec 2026) the super reel's look on everyone else's screen (ReelFx.watch: GrappleYank.client)
	GrappleRemote:FireAllClients("reelfx", p.Character, "super", to, dur)
end

-- a reel that brought you onto someone (Move.client's "reeled", 26 Nov 2026): the next swing within Melee.REEL_HIT's
-- window reaches further and hits harder (Combat). the say-so: a reel started a moment ago, and your rope still on a
-- person who's close on the server's copy too
local function reeled(p: Player, i: Info)
	local _, root = alive(p)
	local tm = i.body
	-- (a reel a moment ago, or the tether: F's last bit and the contact finish, grapple combat)
	local recent = i.reelT ~= nil and os.clock() - i.reelT <= Config.hook.reelMax + 0.6
	if not root or not tm or not (recent or i.tetherT) then return end
	local troot = tm:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not troot or (troot.Position - root.Position).Magnitude > Config.hook.reelBody + 12 then return end
	local mf = Fight.byPlayer[p]
	if mf then (mf :: any).reelHit = os.clock() + Melee.REEL_HIT.window + 0.35 end
	i.reelT = nil
end
-- the TETHER (4 Dec 2026, grapple combat, Config.hook.TETHER; Move.client ties it when you reach them): the rope on a
-- person stays on, short. the say-so: your rope is on them and they're close on the server's copy too (a little slack
-- for lag). from now the heartbeat lets go after tetherMax (not the lock-on's time), and Combat knows (GrappleTether)
local function tether(p: Player, i: Info)
	local H = Config.hook
	if not H.TETHER or i.tetherT then return end
	local _, root = alive(p)
	local tm = i.body
	local troot = tm and tm:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root or not tm or not troot or (troot.Position - root.Position).Magnitude > H.bodyLet + 14 then return end
	i.tetherT = os.clock()
	GT.set(p, tm, os.clock() + H.tetherMax)
end
-- the SLINGSHOT (grapple combat): the client swings you round them; the anti-cheat is told (your rope is on, but the
-- swing is quick and sideways)
local function sling(p: Player, i: Info)
	if not i.body and not GT.of(p, 0.3) then return end
	p:SetAttribute("ACGrace", os.clock() + Config.hook.sling.time + 0.6)
end
-- Combat's word: a melee hit landed on the person you're tethered to: the rope goes
GT.onCut = function(p: Player, why: string)
	local i = info[p]
	if not i or not i.body then return end
	dropRope(i)
	GrappleRemote:FireClient(p, "cut", why)
end

-- a hook the client fired at an opponent it wasn't aimed straight at. kind "lock": the AUTO GRAPPLE on X
-- (shared/HookCharges.LOCK, 19 Nov 2026): any match, ranked too (after GO: the hook's own RoundLock check), one every
-- LOCK.cd. kind "auto": QUICKPLAY's passive auto-lock (HookCharges.AUTO, off since then): a QUICKPLAY match that isn't
-- ranked, one every AUTO.cd. both: HookAutoT on you (server time); the body check is a hook's own (range, sight)
local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HookCharges")) :: any
local function autoOk(p: Player, kind: string): boolean
	local A = if kind == "lock" then HC.LOCK else HC.AUTO
	if not (A and A.on) then return false end
	local im = Matches.matchOf(p)
	local test = RunService:IsStudio() and p:GetAttribute("AutoLockTest") == true -- (Studio: try it anywhere)
	if not test then
		if not im then return false end
		if kind == "auto" and (not (im :: any).quick or im.ranked) then return false end
	end
	local ready = p:GetAttribute("HookAutoT")
	return not (type(ready) == "number" and workspace:GetServerTimeNow() < ready - 0.2)
end

-- the drop kick (3 Dec 2026, Config.hook.KICK; Move.client's tryKick): with your rope on a person, arriving at them with a
-- gun out. the server's own record says who is on your rope (i.body); checked like the yank (alive, where weapons work,
-- after GO, not held, the cooldown KickT) and within kickReach of where the server saw them lately (Fight.path: a
-- ping behind). never a teammate (a friend on your rope is just let go). kickDmg but never their last HP, the knock
-- along your travel, a short stagger (Rules.stun: no shots), the grapple's tag (a fall after is yours), the anti-cheat
-- told about your bounce off them. everyone sees and hears it (GrappleYank.client's "kick")
local function kick(p: Player, i: Info)
	local H = Config.hook
	local function stop(why: string)
		dropRope(i)
		GrappleRemote:FireClient(p, "cut", why)
	end
	local tm = i.body
	local hum, root = alive(p)
	if not H.KICK or not tm or not hum or not root then return stop("nobody there") end
	local ready = p:GetAttribute("KickT")
	if type(ready) == "number" and workspace:GetServerTimeNow() < ready - 0.15 then return stop("recharging") end
	if not YANK_ZONES[Matches.zoneOf(p)] or p:GetAttribute("LoadoutWindow") ~= nil or Matches.roundLocked(p) then return stop("not here") end
	local tp = Players:GetPlayerFromCharacter(tm)
	local tf = Fight.of(tp or tm)
	local troot = tm:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not tf or not tf.alive or not troot or not tm:IsDescendantOf(workspace) then return stop("gone") end
	if tp and (tp:GetAttribute("Trap") or tp:GetAttribute("Jail") or tp:GetAttribute("Quiz") or tp:GetAttribute("LoadoutWindow") ~= nil) then return stop("held") end
	local mf = Fight.byPlayer[p]
	if not mf or mf == tf or not Fight.allow(mf, tf) then return stop("a friend") end
	-- the reach (3 Dec 2026, main on the first test: a flat +30 studs let a kick come from too far). the client kicks only
	-- on contact (Move.client: within kickContact), but the server sees the kicker a beat behind (a reel comes in at about
	-- 120 studs/s, and Move places the body itself, so the server reads its velocity as about 0). so two checks:
	--   * where the server sees you now: within kickReach plus the lag (your ping plus a replication beat, at most 0.3 s)
	--     at reel speed;
	--   * where the rope went on (or the last reel began): the gap to them then, less the contact, must fit in the time
	--     since at reel speed (a kick can't come sooner than you could have got there)
	local lag = math.clamp(p:GetNetworkPing() + 0.12, 0.12, 0.3)
	local reach = H.kickReach + H.reelSpeed * lag
	local near = (troot.Position - root.Position).Magnitude <= reach
	if not near then
		for _, at in Fight.path(tf, 0.5) do
			if (at - root.Position).Magnitude <= reach then near = true; break end
		end
	end
	if not near then return stop("too far") end
	local fromAt, fromT = i.tieAt, i.tieT
	if i.reelT and i.reelAt and (not fromT or i.reelT > fromT) then fromAt, fromT = i.reelAt, i.reelT end
	if fromAt and fromT then
		local gap = (troot.Position - fromAt).Magnitude - H.kickContact - 3
		if gap > H.reelSpeed * 1.25 * (os.clock() - fromT + lag) then return stop("too soon") end
	end
	p:SetAttribute("KickT", workspace:GetServerTimeNow() + H.kickCool)
	p:SetAttribute("ACGrace", os.clock() + 0.8) -- (the anti-cheat: your bounce off them is the game's)
	-- the knock: along your travel on the flat (your body's speed as the server sees it), else from you to them
	local v = root.AssemblyLinearVelocity
	local flat = Vector3.new(v.X, 0, v.Z)
	local d = Vector3.new(troot.Position.X - root.Position.X, 0, troot.Position.Z - root.Position.Z)
	local dir = if flat.Magnitude > 8 then flat.Unit elseif d.Magnitude > 0.1 then d.Unit else Vector3.zAxis
	local kb = dir * H.kickSpeed + Vector3.new(0, H.kickUp, 0)
	Rules.tagged(tf, mf, "grapple", os.clock())
	Rules.stun(tf, H.kickStun, os.clock())
	local th = tm:FindFirstChildOfClass("Humanoid")
	local dmg = if th then math.min(H.kickDmg, math.max(0, th.Health - 1)) else 0
	if dmg > 0 then
		Fight.hurt(tf, dmg, mf, "grapple", false, kb, troot.Position, root.Position)
	else
		Fight.knock(tf, kb, "grapple")
	end
	if tf.kind == "dummy" then pcall(Dummies.slip, tf) end
	-- the KICK-SHOT (4 Dec 2026, grapple combat): they're kicked for kickShot.window s; your gun hits on them do more
	-- (Combat reads it)
	if H.kickShot and H.kickShot.on then GT.markKicked(tf, mf, os.clock() + H.kickShot.window) end
	GrappleRemote:FireAllClients("kick", p.Character, tm, dir) -- (dir: the knock's, for KickFx)
	dropRope(i)
end

GrappleRemote.OnServerEvent:Connect(function(p: Player, what: unknown, point: unknown, body: unknown, isAuto: unknown)
	local i = info[p]
	if not i or type(what) ~= "string" then return end
	if what == "release" then dropRope(i); return end
	if what == "yank" then yank(p, i, point, body); return end -- (the fast yank: your position and your speed)
	if what == "kick" then kick(p, i); return end
	if what == "reel" then reel(p, i); return end
	if what == "reeled" then reeled(p, i); return end
	if what == "tether" then tether(p, i); return end
	if what == "sling" then sling(p, i); return end
	if what ~= "hook" then return end
	local function cut(why: string)
		dropRope(i)
		GrappleRemote:FireClient(p, "cut", why)
	end
	-- (not before GO, 19 Nov 2026, the owner: "dont let player be able to use grapple or gadgets before round starts":
	-- the countdown, the loadout window, between rounds, a map room. refused before a charge is spent)
	if Matches.roundLocked(p) then return cut("not yet") end
	if p:GetAttribute("Rig") ~= nil then return cut("rigged") end -- (the Overdrive Rig gadget: no rope while suited up)
	if p:GetAttribute("NoGrapple") == true then return cut("no grapple") end -- (HOLDOUT, 26 Nov 2026: the house and its rounds)
	if not HookCheck.rate(i.hookTimes, os.clock()) then return cut("too many") end
	local hum, root = alive(p)
	if not hum or not root then return cut("dead") end
	if typeof(point) ~= "Vector3" then return cut("bad point") end
	local pt = point :: Vector3
	local bad = HookCheck.point(pt.X, pt.Y, pt.Z)
	if bad then return cut(bad) end
	local from = root.Position + Vector3.new(0, 1.5, 0) -- about the head
	-- a person (18 Nov 2026, the owner: "can you make it so you can grapple onto people"): a living player or training
	-- dummy, in range and in sight (now or a moment ago, for lag). the rope is tied to their chest and follows them
	-- (Move.client reels the hooker in; the heartbeat below drops it when they go). an enemy hooked is tagged like a
	-- knock (Rules.tagged): a fall or a hazard within 10 s is the hooker's kill, "via" the grapple. a teammate never is
	local tm = if typeof(body) == "Instance" and body:IsA("Model") then body :: Model else nil
	if tm then
		local tf = Fight.of(Players:GetPlayerFromCharacter(tm) or tm)
		local troot = tm:FindFirstChild("HumanoidRootPart") :: BasePart?
		local thum = tm:FindFirstChildOfClass("Humanoid")
		if not tf or not tf.alive or not troot or not thum or thum.Health <= 0 or tm == p.Character or not tm:IsDescendantOf(workspace) then
			return cut("nobody there")
		end
		local chestAt = troot.Position + Vector3.new(0, Config.hook.bodyUp, 0)
		local badB = HookCheck.body((chestAt - root.Position).Magnitude, Fight.sees(from, tf))
		if badB then return cut(badB) end
		local autoKind = if isAuto == "lock" then "lock" elseif isAuto == true then "auto" else nil
		if autoKind and not autoOk(p, autoKind) then return cut("no auto-lock") end
		if not HookChargeServer.allow(p) then return cut("recharging") end
		-- (the cooldown only once the hook is sure: a ranked hook with no charge left spends none)
		if autoKind then p:SetAttribute("HookAutoT", workspace:GetServerTimeNow() + (if autoKind == "lock" then HC.LOCK.cd else HC.AUTO.cd)) end
		local mf = Fight.byPlayer[p]
		if mf and mf ~= tf and Fight.allow(mf, tf) then Rules.tagged(tf, mf, "grapple", os.clock()) end
		local a1 = Instance.new("Attachment")
		a1.Name = "RopeTie_" .. p.UserId
		a1.Position = Vector3.new(0, Config.hook.bodyUp, 0)
		a1.Parent = troot
		tieRope(i, p, a1)
		i.body, i.bodyBlind, i.bodyNext = tm, 0, os.clock() + 0.2
		do local kr = (p.Character :: Model):FindFirstChild("HumanoidRootPart") :: BasePart?; i.tieT, i.tieAt = os.clock(), kr and kr.Position end
		i.lockT, i.lockMelee = os.clock(), meleeOut(p) -- (the lock-on's clock: the heartbeat lets go when it runs out)
		-- (4 Dec 2026) the pull-in's look on everyone else's screen (ReelFx.watch: GrappleYank.client)
		GrappleRemote:FireAllClients("reelfx", p.Character, "pull", chestAt, if i.lockMelee then Config.hook.lockMelee else Config.hook.lockGun)
		-- (the Scythe's combo finisher, ScytheCombo: a rope on them is its first step)
		if mf and mf ~= tf then pcall(function() require(script.Parent:WaitForChild("ScytheCombo")).step(mf :: any, tf, "grapple") end) end
		return
	end
	local toPoint = (pt - from).Magnitude
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { p.Character :: Instance }
	local dir = if toPoint > 1e-3 then (pt - from).Unit else Vector3.yAxis
	local hit = workspace:Raycast(from, dir * (toPoint + 3), params)
	bad = HookCheck.reach((pt - root.Position).Magnitude, toPoint, hit and (hit.Position - from).Magnitude or nil)
	if bad then return cut(bad) end
	-- (a RANKED duel or PARTY RANKED: a hook spends one of 2 charges; none left = cut. shared/HookCharges.luau)
	if not HookChargeServer.allow(p) then return cut("recharging") end
	-- the rope everyone sees (the hooker's own client hides this one: it draws its own right away)
	dropRope(i)
	local a1 = Instance.new("Attachment")
	a1.WorldPosition = pt
	a1.Parent = workspace.Terrain
	tieRope(i, p, a1)
end)

-- the open sky (18 Nov 2026, tools/roblox/wallbox.py): a walled arena has no lid any more. while you're in one, its SkyY
-- and its middle (ArenaAt: the site's, a copy's own) go on you: Move.client lets nothing lift you past the sky line and
-- slides you off the ledge round the edge. anyone SKY_OUT over the line (only a client that skipped Move.client gets
-- there) is out of the world, like under the fall line. (only over the site itself: the hub stands higher than any sky)
local SKY_OUT = 60
local SPAWN_GRACE = 1 -- s (the spawn grace, in the heartbeat below)
local skyNext: { [Player]: number } = {}
local function siteOf(p: Player, pos: Vector3): Model?
	local an = p:GetAttribute("Arena")
	if type(an) ~= "string" then return nil end
	local best: Model?, bd = nil, 2500
	local function try(m: Instance?)
		if m and m:IsA("Model") then
			local d = m:GetPivot().Position - pos
			local h = Vector2.new(d.X, d.Z).Magnitude
			if h < bd then best, bd = m :: Model, h end
		end
	end
	try(map:FindFirstChild(an))
	local copies = map:FindFirstChild("ArenaCopies")
	if copies then
		for _, c in copies:GetChildren() do
			if string.sub(c.Name, 1, #an + 5) == an .. "_copy" then try(c) end
		end
	end
	return best
end
Players.PlayerRemoving:Connect(function(p: Player) skyNext[p] = nil end)

-- the street
RunService.Heartbeat:Connect(function()
	for p, i in info do
		local hum, root = alive(p)
		if not hum or not root then continue end
		local pos = root.Position
		-- the spawn grace (18 Nov): LoadCharacter yields, and until Fight.spawn places the new body it stands wherever
		-- Roblox first put it (the Rooftop v1's SpawnLocations, y -11 to 13). no fall line or sky line applies to it
		-- until it's placed (its fighter alive again), or for SPAWN_GRACE at most. (today every fall line is lower than
		-- those pads, so this only guards against spawns or fall lines moving; the script's attribute SpawnGrace = 0
		-- turns it off for a test)
		local f = Fight.byPlayer[p]
		if f and not f.alive then
			local g = script:GetAttribute("SpawnGrace")
			if os.clock() - i.bornT < (if type(g) == "number" then g else SPAWN_GRACE) then continue end
			-- (4 Dec, join-load: nor while its LoadCharacter is still under way: on a live server that can take long after the
			-- body appears, and a body killed here before Fight.spawn placed it fits the owner's "in the void ... died")
			if Fight.spawning and Fight.spawning(f) then continue end
		end
		local killY = Matches.killY(p)
		if pos.Y < killY then
			hum.Health = 0
			dropRope(i)
			CalloutRemote:FireClient(p, "INTO THE SMOG", 1.5)
			continue
		end
		-- (the teleport check is AntiCheat.server.luau's now, with the fly, noclip and speed checks: a server teleport
		-- still stamps the player's TeleportT attribute so it starts afresh from the new spot)
		-- the sky line (above): what's on you follows your site, twice a second
		local now = os.clock()
		if now >= (skyNext[p] or 0) then
			skyNext[p] = now + 0.5
			local site = siteOf(p, pos)
			local sky = site and site:GetAttribute("SkyY")
			local at = if site and type(sky) == "number" then site:GetPivot().Position else nil
			if p:GetAttribute("SkyY") ~= sky then p:SetAttribute("SkyY", if type(sky) == "number" then sky else nil) end
			if p:GetAttribute("ArenaAt") ~= at then p:SetAttribute("ArenaAt", at) end
		end
		local sky, at = p:GetAttribute("SkyY"), p:GetAttribute("ArenaAt")
		if type(sky) == "number" and typeof(at) == "Vector3" and pos.Y > sky + SKY_OUT and Vector2.new(pos.X - at.X, pos.Z - at.Z).Magnitude < 600 then
			hum.Health = 0
			dropRope(i)
			CalloutRemote:FireClient(p, "OUT OF BOUNDS", 1.5)
			continue
		end
		-- a rope tied to a person (above), five times a second: they died, respawned or left, or the hooker hasn't seen
		-- them for a moment (the client lets go sooner; this is the say-so), and it drops
		if i.body and now >= i.bodyNext then
			i.bodyNext = now + 0.2
			local tm = i.body :: Model
			local tf = Fight.of(Players:GetPlayerFromCharacter(tm) or tm)
			local troot = tm:FindFirstChild("HumanoidRootPart") :: BasePart?
			if not tf or not tf.alive or not troot or not tm:IsDescendantOf(workspace) or not (i.anchor and i.anchor.Parent) then
				dropRope(i)
				GrappleRemote:FireClient(p, "cut", "gone")
			else
				local eye = pos + Vector3.new(0, 1.5, 0)
				local d = troot.Position + Vector3.new(0, Config.hook.bodyUp, 0) - eye
				local blocked = d.Magnitude > 0.1 and Fight.castMap(eye, d.Unit, d.Magnitude) ~= nil
				i.bodyBlind = if blocked then i.bodyBlind + 0.2 else 0
				-- the lock-on's time (Config.hook.lockGun / lockMelee; a melee weapon out at the hook or now counts as melee,
				-- and 0.4 s on top for the clocks: the client lets go first)
				local lockFor = if i.lockMelee or meleeOut(p) then Config.hook.lockMelee else Config.hook.lockGun
				if i.bodyBlind > Config.hook.bodyBlind + 0.4 then
					dropRope(i)
					GrappleRemote:FireClient(p, "cut", "out of sight")
				elseif i.tetherT then
					-- (the tether: its own time from when it tied, grapple combat)
					if now - i.tetherT > Config.hook.tetherMax + 0.4 then
						dropRope(i)
						GrappleRemote:FireClient(p, "cut", "time")
					end
				elseif i.lockT and now - i.lockT > lockFor + 0.4 then
					dropRope(i)
					GrappleRemote:FireClient(p, "cut", "time")
				end
			end
		end
	end
end)
