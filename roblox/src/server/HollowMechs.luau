--!strict
-- HOLLOWFRAME's machines on the server (roblox/docs/HOLLOWFRAME.md sections 1, 3 and 4): building a pilot's machine
-- from a checked build, handing its physics to the pilot, parking the pilot's own body while they drive, armour,
-- stagger, death and respawn. Weapons (server/HollowWeapons) and the training targets (server/HollowBots) call in here.
--   HollowMechs.enter(p, at)        p drives their build from a mark ("Train", "Spawn1"...): body parked, mech live
--   HollowMechs.leave(p)            the machine goes, the body comes back (where HollowServer then sends it)
--   HollowMechs.spawn(owner, build, paint, cf, opts)   any machine (a bot passes owner = nil): its record
--   HollowMechs.hurt(rec, dmg, impact, by, zone)       armour and stagger; nil by = the arena (a fall)
--   HollowMechs.recOf(model) / byPlayer[p]             records
-- A record: { model, root, build, stats, owner, ap, apMax, stag, stagUntil, dead, ... }. What clients need to see is
-- on the model as attributes: PilotId, AP, APMax, Stag (0-1), Staggered, Dead, plus the build (Build, JSON) so a
-- garage or a scoreboard can read it.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local HttpService = game:GetService("HttpService")

local Shared = ReplicatedStorage:WaitForChild("Jankfire")
local HC = require(Shared:WaitForChild("HollowConfig")) :: any
local Rig = require(Shared:WaitForChild("HollowRig")) :: any
local Parts = require(Shared:WaitForChild("HollowParts")) :: any
local Stats = require(Shared:WaitForChild("HollowStats")) :: any

local M = {}
M.byPlayer = {} :: { [Player]: any }
M.recs = {} :: { [Model]: any }
M.builds = {} :: { [Player]: { [string]: string } } -- each player's current build (saves: server/HollowSave)
M.paints = {} :: { [Player]: { [string]: Color3 } }
M.onDeath = nil :: ((rec: any, by: any) -> ())? -- (HollowServer: kill feed, bot respawns)
M.onHit = nil :: ((rec: any, dmg: number, by: any, zone: string?) -> ())?

function M.folder(): Folder
	local f = workspace:FindFirstChild(HC.MECHS) :: Folder?
	if not f then
		local nf = Instance.new("Folder")
		nf.Name = HC.MECHS
		nf.Parent = workspace
		f = nf
	end
	return f :: Folder
end

function M.map(): Instance?
	local map = workspace:FindFirstChild("Map")
	return map and map:FindFirstChild(HC.MAP)
end
function M.mark(name: string): CFrame?
	local m = M.map()
	local marks = m and m:FindFirstChild("Marks")
	local p = marks and marks:FindFirstChild(name) :: BasePart?
	return if p then CFrame.new(p.Position - Vector3.new(0, p.Size.Y / 2, 0)) * p.CFrame.Rotation else nil
end

-- a start with room: the asked-for mark unless a live machine stands within 40 studs of it, then the corner spawns
-- in turn (two pilots both going to "Train" would start inside each other; the 1v1 test needs two). nil: none free
function M.freeMark(prefer: string, except: any?): (string?, CFrame?)
	for _, name in { prefer, "Spawn1", "Spawn2", "Spawn3", "Spawn4" } do
		local cf = M.mark(name)
		if not cf then continue end
		local taken = false
		for _, r in M.recs do
			if r ~= except and not r.dead and r.root and (r.root.Position - cf.Position).Magnitude < 40 then taken = true; break end
		end
		if not taken then return name, cf end
	end
	return nil, nil
end

-- the build a player drives: their saved one if it still passes, else the default
function M.buildOf(p: Player): { [string]: string }
	local b = M.builds[p]
	if b then
		local v = Stats.validate(b, Parts, nil)
		if v.ok then return b end
	end
	return table.clone(HC.DEFAULT_BUILD)
end
function M.paintOf(p: Player): { [string]: Color3 }
	return M.paints[p] or HC.DEFAULT_PAINT
end

-- ------------------------------------------------------------------ a machine
function M.spawn(owner: Player?, build: { [string]: string }, paint: { [string]: Color3 }?, cf: CFrame, opts: any?): any
	local o = opts or {}
	local model, info = Rig.assemble(build, { parts = Parts, paint = paint or HC.DEFAULT_PAINT, live = true, name = o.name or (if owner then owner.Name else "Mech") })
	local st = Stats.calc(build, Parts)
	local root = model.PrimaryPart :: BasePart
	-- (the root: a solid body for walls and other machines, its own weight; everything else rides massless)
	root.CustomPhysicalProperties = PhysicalProperties.new(2, 0, 0, 1, 1)
	local att = Instance.new("Attachment")
	att.Name = "Drive"
	att.Parent = root
	-- workspace gravity cancelled: HollowMove's own GRAVITY is the only fall (set again by the driver after any change)
	local vf = Instance.new("VectorForce")
	vf.Name = "Lift"
	vf.Attachment0 = att
	vf.RelativeTo = Enum.ActuatorRelativeTo.World
	vf.ApplyAtCenterOfMass = true
	vf.Parent = root
	-- facing: yaw only, kept upright
	local ao = Instance.new("AlignOrientation")
	ao.Name = "Face"
	ao.Mode = Enum.OrientationAlignmentMode.OneAttachment
	ao.Attachment0 = att
	ao.MaxTorque = 1e9
	ao.Responsiveness = 40
	ao.RigidityEnabled = false
	ao.CFrame = cf.Rotation
	ao.Parent = root
	model:SetAttribute("PilotId", if owner then owner.UserId else 0)
	model:SetAttribute("Bot", owner == nil)
	model:SetAttribute("Build", HttpService:JSONEncode(build))
	model:SetAttribute("APMax", st.ap)
	model:SetAttribute("AP", st.ap)
	model:SetAttribute("Stag", 0)
	model:SetAttribute("Staggered", false)
	model:SetAttribute("Dead", false)
	model:SetAttribute("Weight", st.weight)
	local look = cf.LookVector * Vector3.new(1, 0, 1)
	local yaw = if look.Magnitude > 0.01 then math.atan2(-look.X, -look.Z) else 0
	model:PivotTo(CFrame.new(cf.Position + Vector3.new(0, info.standH, 0)) * CFrame.Angles(0, yaw, 0))
	model.Parent = M.folder()
	vf.Force = Vector3.new(0, root.AssemblyMass * workspace.Gravity, 0) -- (the assembly's mass is known once it's in the world)
	if owner then
		root:SetNetworkOwner(owner)
	else
		root:SetNetworkOwner(nil)
	end
	local rec = {
		model = model, root = root, build = build, stats = st, owner = owner, info = info,
		ap = st.ap, apMax = st.ap, stag = 0, stagUntil = 0, dead = false, spawnT = os.clock(), name = model.Name,
	}
	M.recs[model] = rec
	if owner then M.byPlayer[owner] = rec end
	return rec
end

function M.recOf(inst: Instance?): any
	local m = inst
	while m and m.Parent ~= M.folder() do m = m.Parent end
	return if m and m:IsA("Model") then M.recs[m] else nil
end

function M.remove(rec: any)
	if not rec then return end
	M.recs[rec.model] = nil
	if rec.owner and M.byPlayer[rec.owner] == rec then M.byPlayer[rec.owner] = nil end
	rec.dead = true
	rec.model:Destroy()
end

-- ------------------------------------------------------------------ the pilot's own body
-- parked: anchored on the Pilot mark under the hangar floor, out of sight, holstered, no grapple. the anti-cheat is
-- told it's a server move (TeleportT)
local function body(p: Player): (Model?, BasePart?, Humanoid?)
	local ch = p.Character
	local root = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
	local hum = ch and ch:FindFirstChildOfClass("Humanoid")
	return ch, root, hum
end
function M.park(p: Player): boolean
	local ch, root, hum = body(p)
	local at = M.mark("Pilot")
	if not (ch and root and hum and at) or hum.Health <= 0 then return false end
	if hum.SeatPart then hum.Sit = false end
	p:SetAttribute("TeleportT", os.clock())
	root.AssemblyLinearVelocity = Vector3.zero
	ch:PivotTo(at + Vector3.new(0, 3, 0))
	root.Anchored = true
	p:SetAttribute("Unarmed", true)
	p:SetAttribute("NoGrapple", true)
	return true
end
function M.unpark(p: Player)
	local ch, root = body(p)
	if root then root.Anchored = false end
	p:SetAttribute("Unarmed", nil)
	p:SetAttribute("NoGrapple", nil)
	local _ = ch
end

function M.enter(p: Player, markName: string): (boolean, string?)
	if not M.mark(markName) then return false, "the arena isn't built" end
	local old = M.byPlayer[p]
	if old then M.remove(old) end
	local name, cf = M.freeMark(markName)
	if not name or not cf then return false, "no free start" end
	markName = name
	if not M.park(p) then return false, "no body to park" end
	local rec = M.spawn(p, M.buildOf(p), M.paintOf(p), cf)
	rec.mark = markName
	p:SetAttribute("Hollow", "arena")
	return true, nil
end

function M.leave(p: Player)
	local rec = M.byPlayer[p]
	if rec then M.remove(rec) end
	M.unpark(p)
	p:SetAttribute("Hollow", nil)
end

-- ------------------------------------------------------------------ armour, stagger, death
-- impact fills the stagger meter (threshold = core + legs stability); a full meter staggers the machine for
-- STAGGER_TIME (no boosting, slower turning, STAGGER_TAKEN x damage taken). the meter drains STAGGER_DECAY a second
-- after STAGGER_HOLD without a hit
function M.hurt(rec: any, dmg: number, impact: number, by: any, zone: string?): number
	if not rec or rec.dead then return 0 end
	local now = os.clock()
	if now - rec.spawnT < 2 then return 0 end -- (a fresh spawn: two seconds' shelter)
	local mult = (HC.ZONE_DMG[zone or ""] or 1) * (if rec.stagUntil > now then HC.STAGGER_TAKEN else 1)
	local d = math.max(0, dmg * mult)
	rec.ap = math.max(0, rec.ap - d)
	rec.lastHitT = now
	rec.stag = math.min(rec.stats.stab, rec.stag + impact)
	if rec.stag >= rec.stats.stab and rec.stagUntil <= now then
		rec.stagUntil = now + HC.STAGGER_TIME
		rec.stag = 0
		rec.model:SetAttribute("Staggered", true)
		rec.model:SetAttribute("StagT", workspace:GetServerTimeNow() + HC.STAGGER_TIME)
	end
	rec.model:SetAttribute("AP", math.ceil(rec.ap))
	rec.model:SetAttribute("Stag", rec.stag / math.max(rec.stats.stab, 1))
	if M.onHit then M.onHit(rec, d, by, zone) end
	if rec.ap <= 0 then M.kill(rec, by) end
	return d
end

function M.kill(rec: any, by: any)
	if rec.dead then return end
	rec.dead = true
	rec.model:SetAttribute("Dead", true)
	rec.model:SetAttribute("AP", 0)
	-- the wreck: limp and grey for a moment, then gone
	for _, d in rec.model:GetDescendants() do
		if d:IsA("BasePart") and d ~= rec.root then d.Color = d.Color:Lerp(Color3.fromRGB(30, 30, 32), 0.6) end
	end
	local lift = rec.root:FindFirstChild("Lift") :: VectorForce?
	if lift then lift.Enabled = false end
	if M.onDeath then M.onDeath(rec, by) end
	local owner = rec.owner
	local mark = rec.mark
	task.delay(HC.RESPAWN, function()
		if M.recs[rec.model] == rec then M.remove(rec) end
		if owner and owner.Parent and owner:GetAttribute("Hollow") == "arena" and not M.byPlayer[owner] then
			local name, cf = M.freeMark(mark or "Train")
			if name and cf then
				local nrec = M.spawn(owner, M.buildOf(owner), M.paintOf(owner), cf)
				nrec.mark = name
			end
		end
	end)
end

-- ------------------------------------------------------------------ upkeep
-- stagger ends and the meter drains; a machine that left the arena (fell through, flew off) comes back to its mark;
-- the pilot keeps owning their machine's physics
RunService.Heartbeat:Connect(function(dt)
	local now = os.clock()
	local floorY = HC.ORIGIN.Y - 60
	for model, rec in M.recs do
		if rec.dead then continue end
		if rec.stagUntil > 0 and rec.stagUntil <= now then
			rec.stagUntil = 0
			model:SetAttribute("Staggered", false)
		end
		if rec.stag > 0 and now - (rec.lastHitT or 0) > HC.STAGGER_HOLD then
			rec.stag = math.max(0, rec.stag - HC.STAGGER_DECAY * dt)
			model:SetAttribute("Stag", rec.stag / math.max(rec.stats.stab, 1))
		end
		local pos = rec.root.Position
		local away = Vector3.new(pos.X - HC.ORIGIN.X, 0, pos.Z - HC.ORIGIN.Z)
		local inArena = math.abs(away.X) < HC.ARENA_HALF + 40 and math.abs(away.Z) < HC.ARENA_HALF + 40
		if pos.Y < floorY or (rec.owner and not inArena) then
			local cf = M.mark(rec.mark or "Train")
			if cf then
				rec.root.AssemblyLinearVelocity = Vector3.zero
				model:PivotTo(CFrame.new(cf.Position + Vector3.new(0, rec.info.standH, 0)) * cf.Rotation)
			end
		end
		-- (every half second: Roblox hands an unanchored machine's physics to the nearest player when its parts change,
		-- the trap JANKFIRE's dummies met on 20 Nov; a pilot keeps theirs, the server keeps the bots')
		if now - (rec.ownT or 0) > 0.5 then
			rec.ownT = now
			local want = if rec.owner and rec.owner.Parent then rec.owner else nil
			local ok, cur = pcall(function() return rec.root:GetNetworkOwner() end)
			if ok and cur ~= want then pcall(function() rec.root:SetNetworkOwner(want) end) end
		end
	end
end)

Players.PlayerRemoving:Connect(function(p)
	local rec = M.byPlayer[p]
	if rec then M.remove(rec) end
	M.builds[p] = nil
	M.paints[p] = nil
end)

return M
