--!strict
-- HOLLOWFRAME's weapons on the server (roblox/docs/HOLLOWFRAME.md section 6): two independent weapons a machine,
-- one in each hand, each with its own ammo, rate and reload.
--   rifle    hitscan. the pilot's client casts and claims the hit; the server checks it like JANKFIRE's guns do
--            (shared/Solid for the map, a pad round the target for its animation, the rate, the ammo) and deals it
--   missile  a salvo the server flies itself: homing on the locked machine (or straight at the aim point), a proximity
--            fuse, a blast that falls off with distance; clients draw the same flight from the launch message
-- Damage goes through HollowMechs.hurt (zones, stagger). Everyone else sees the shots through HollowFx (unreliable).
--   HollowWeapons.shot(p, slot, origin, dir, hitPart, hitPos)   a pilot's claimed rifle hit (or miss)
--   HollowWeapons.salvo(p, slot, origin, aim, target)           a pilot's missile salvo
--   HollowWeapons.reload(p, slot)
--   HollowWeapons.botShot(rec, slot, at) / botSalvo(rec, slot, target)   the server's own machines (HollowBots)
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Jankfire")
local HC = require(Shared:WaitForChild("HollowConfig")) :: any
local Parts = require(Shared:WaitForChild("HollowParts")) :: any
local Rig = require(Shared:WaitForChild("HollowRig")) :: any
local Solid = require(Shared:WaitForChild("Solid")) :: any
local Pose = require(Shared:WaitForChild("HollowPose")) :: any
local M = require(script.Parent:WaitForChild("HollowMechs")) :: any

local W = {}
W.fx = nil :: UnreliableRemoteEvent?
W.ev = nil :: RemoteEvent?

local SLOT_OF = { L = "WEAPON_L", R = "WEAPON_R" }

-- a machine's weapon state, made on first use: { [slot] = { def, mag, reserve, reloadUntil, lastT, cdUntil } }
local function arms(rec: any): { [string]: any }
	if rec.arms then return rec.arms end
	local a = {}
	for k, slot in SLOT_OF do
		local id = rec.build[slot]
		local def = id and Parts.byId[id]
		local wp = def and def.weapon
		if wp then
			a[k] = { def = def, wp = wp, mag = wp.mag or wp.ammo or 0, reserve = wp.reserve or 0, reloadUntil = 0, lastT = 0, cdUntil = 0 }
		end
	end
	rec.arms = a
	return a
end
W.arms = arms

local function publish(rec: any)
	local a = arms(rec)
	for k, s in a do
		rec.model:SetAttribute("Ammo" .. k, s.mag)
		rec.model:SetAttribute("Res" .. k, s.reserve)
	end
end
W.publish = publish

-- a hit on a machine: the segment it landed on picks the zone
local function hitMech(by: any, part: Instance, dmg: number, impact: number): (any, number)
	local rec = M.recOf(part)
	if not rec or rec.dead or rec == by then return nil, 0 end
	local zone = Rig.ZONE[part.Name]
	return rec, M.hurt(rec, dmg, impact, by, zone)
end

-- ------------------------------------------------------------------ the rifle
local function rifleShot(rec: any, k: string, origin: Vector3, dir: Vector3, hitPart: Instance?, hitPos: Vector3?, trusted: boolean): (boolean, string?)
	local s = arms(rec)[k]
	if not s or s.wp.kind ~= "rifle" then return false, "no rifle there" end
	local now = os.clock()
	if s.reloadUntil > now then return false, "reloading" end
	if s.mag <= 0 then return false, "empty" end
	if now - s.lastT < (1 / s.wp.rate) * 0.75 then return false, "too fast" end
	if rec.model:GetAttribute("Dead") == true then return false, "destroyed" end
	s.lastT = now
	s.mag -= 1
	local range = s.wp.range
	local hit = false
	local landed = origin + dir.Unit * range
	if not trusted then
		-- (the claim: from near the machine, toward a part in range with nothing solid between)
		local h = (rec.model:GetAttribute("Height") :: number?) or 24
		if (origin - rec.root.Position).Magnitude > h then return false, "not from there" end
	end
	if hitPart and hitPos and (hitPos - origin).Magnitude <= range + 5 then
		local wall = Solid.ray(origin, hitPos - origin)
		local mapHit = hitPart:IsDescendantOf(workspace:FindFirstChild("Map") or workspace)
		if mapHit then
			landed = hitPos
		elseif not wall or (wall.Position - origin).Magnitude >= (hitPos - origin).Magnitude - 1.5 then
			local target = M.recOf(hitPart)
			if target and not target.dead then
				local th = (target.model:GetAttribute("Height") :: number?) or 24
				if (hitPos - target.root.Position).Magnitude <= th * 0.9 + 4 then
					local _, d = hitMech(rec, hitPart, s.wp.dmg, s.wp.impact)
					hit = d > 0
					landed = hitPos
					if hit and W.ev and rec.owner then (W.ev :: RemoteEvent):FireClient(rec.owner, "hit", target.model, d, Rig.ZONE[hitPart.Name]) end
				end
			end
		else
			landed = wall.Position
		end
	end
	publish(rec)
	if W.fx then (W.fx :: UnreliableRemoteEvent):FireAllClients("tr", rec.model, k, origin, landed) end
	return true, nil
end

function W.shot(p: Player, k: any, origin: any, dir: any, hitPart: any, hitPos: any): (boolean, string?)
	local rec = M.byPlayer[p]
	if not rec or (k ~= "L" and k ~= "R") or typeof(origin) ~= "Vector3" or typeof(dir) ~= "Vector3" or dir.Magnitude < 0.1 then return false, "bad shot" end
	if hitPart ~= nil and typeof(hitPart) ~= "Instance" then hitPart = nil end
	if hitPos ~= nil and typeof(hitPos) ~= "Vector3" then hitPos = nil end
	return rifleShot(rec, k, origin, dir, hitPart, hitPos, false)
end

-- where a server machine's weapon spot is as every client draws it: the aim pose worked out here (the server's parts
-- stand in the rest pose; nothing it writes to a Transform replicates, so this only computes)
function W.spotOf(rec: any, k: string, spot: string, aim: Vector3): Vector3
	local wname = if k == "L" then "WeaponL" else "WeaponR"
	local w = rec.model:FindFirstChild(wname) :: BasePart?
	local a = w and w:FindFirstChild(spot) :: Attachment?
	if not (w and a) then return rec.root.Position + Vector3.new(0, 4, 0) end
	rec.J = rec.J or Pose.joints(rec.model)
	for _, j in rec.J do j.Transform = CFrame.identity end
	Pose.apply(rec.J, rec.root.CFrame, aim, nil)
	local cfs = Pose.fk(rec.model, rec.root.CFrame)
	local wcf = cfs[wname]
	return if wcf then (wcf * a.CFrame).Position else a.WorldPosition
end

-- a bot's shot: the server casts it itself
function W.botShot(rec: any, k: string, at: Vector3): boolean
	local muzzle = W.spotOf(rec, k, "Muzzle", at)
	local s = arms(rec)[k]
	if not s then return false end
	local spread = math.rad(s.wp.spread * 2.5)
	local dir = (CFrame.lookAt(muzzle, at) * CFrame.Angles((math.random() - 0.5) * spread, (math.random() - 0.5) * spread, 0)).LookVector
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { rec.model }
	local r = workspace:Raycast(muzzle, dir * s.wp.range, params)
	return (rifleShot(rec, k, muzzle, dir, if r then r.Instance else nil, if r then r.Position else nil, true))
end

-- ------------------------------------------------------------------ the missiles
type Missile = { id: number, by: any, pos: Vector3, vel: Vector3, target: any, aim: Vector3, t: number, wp: any, k: string }
local flying: { Missile } = {}
local nextId = 0

local function boom(m: Missile, at: Vector3)
	local wp = m.wp
	for _, rec in M.recs do
		if rec.dead or rec == m.by then continue end
		-- (the nearest segment to the blast takes it, falling off to a third at the edge)
		local best, bd = nil, math.huge
		for _, seg in rec.model:GetChildren() do
			if seg:IsA("BasePart") and seg:GetAttribute("Seg") then
				local d = (seg.Position - at).Magnitude - seg.Size.Magnitude * 0.35
				if d < bd then best, bd = seg, d end
			end
		end
		if best and bd <= wp.blast then
			local k = 1 - (math.max(bd, 0) / wp.blast) * 0.66
			local _, d = hitMech(m.by, best, wp.dmg * k, wp.impact * k)
			if d > 0 and W.ev and m.by.owner then (W.ev :: RemoteEvent):FireClient(m.by.owner, "hit", rec.model, d, Rig.ZONE[best.Name]) end
		end
	end
	if W.fx then (W.fx :: UnreliableRemoteEvent):FireAllClients("boom", m.id, at) end
end

local function salvoFrom(rec: any, k: string, origin: Vector3, aim: Vector3, target: any): (boolean, string?)
	local s = arms(rec)[k]
	if not s or s.wp.kind ~= "missile" then return false, "no missiles there" end
	local now = os.clock()
	if s.cdUntil > now then return false, "cooling" end
	if s.mag <= 0 then return false, "empty" end
	if rec.model:GetAttribute("Dead") == true then return false, "destroyed" end
	local wp = s.wp
	local n = math.min(wp.salvo, s.mag)
	s.mag -= n
	s.cdUntil = now + wp.cooldown
	publish(rec)
	if target and (target.dead or target == rec or (target.root.Position - origin).Magnitude > wp.range) then target = nil end
	local fwd = (aim - origin)
	fwd = if fwd.Magnitude > 1 then fwd.Unit else rec.root.CFrame.LookVector
	for i = 1, n do
		task.delay((i - 1) * 0.09, function()
			if rec.dead and not rec.model.Parent then return end
			nextId += 1
			-- (each leaves a little up and out, then turns in: a fan, not a line)
			local side = if i % 2 == 0 then 1 else -1
			local right = fwd:Cross(Vector3.yAxis)
			right = if right.Magnitude > 0.01 then right.Unit else Vector3.xAxis
			local v0 = (fwd + Vector3.yAxis * 0.35 + right * side * 0.25 * math.ceil(i / 2)).Unit * wp.speed * 0.6
			local m: Missile = { id = nextId, by = rec, pos = origin, vel = v0, target = target, aim = aim, t = 0, wp = wp, k = k }
			table.insert(flying, m)
			if W.fx then
				(W.fx :: UnreliableRemoteEvent):FireAllClients("mis", m.id, rec.model, origin, v0, if target then target.model else nil, aim)
			end
		end)
	end
	return true, nil
end

function W.salvo(p: Player, k: any, origin: any, aim: any, target: any): (boolean, string?)
	local rec = M.byPlayer[p]
	if not rec or (k ~= "L" and k ~= "R") or typeof(origin) ~= "Vector3" or typeof(aim) ~= "Vector3" then return false, "bad salvo" end
	local h = (rec.model:GetAttribute("Height") :: number?) or 24
	if (origin - rec.root.Position).Magnitude > h then origin = rec.root.Position + Vector3.new(0, h * 0.3, 0) end
	local trec = if typeof(target) == "Instance" then M.recOf(target) else nil
	return salvoFrom(rec, k, origin, aim, trec)
end

function W.botSalvo(rec: any, k: string, target: any): boolean
	local aim = if target then target.root.Position else rec.root.Position + rec.root.CFrame.LookVector * 300
	local origin = W.spotOf(rec, k, "Tube1", aim)
	return (salvoFrom(rec, k, origin, aim, target))
end

function W.reload(p: Player, k: any)
	local rec = M.byPlayer[p]
	local s = rec and arms(rec)[k]
	if not s or s.wp.kind ~= "rifle" or s.reloadUntil > os.clock() then return end
	if s.mag >= s.wp.mag or s.reserve <= 0 then return end
	s.reloadUntil = os.clock() + s.wp.reload
	task.delay(s.wp.reload, function()
		local take = math.min(s.wp.mag - s.mag, s.reserve)
		s.mag += take
		s.reserve -= take
		if rec.model.Parent then publish(rec) end
	end)
end

-- the flights: homing toward the target's chest (or the aim point), a proximity fuse, the map stops them
RunService.Heartbeat:Connect(function(dt)
	if #flying == 0 then return end
	for i = #flying, 1, -1 do
		local m = flying[i]
		m.t += dt
		local wp = m.wp
		local goal = m.aim
		local tr = m.target
		if tr and not tr.dead and tr.model.Parent then
			goal = tr.root.Position + Vector3.new(0, 3, 0)
		end
		-- speed up to full, turn toward the goal at the weapon's turn rate (after a short straight launch)
		local speed = math.min(wp.speed, m.vel.Magnitude + wp.speed * 1.6 * dt)
		local dir = m.vel.Unit
		if m.t > 0.18 then
			local want = (goal - m.pos)
			if want.Magnitude > 0.1 then
				want = want.Unit
				local ang = math.acos(math.clamp(dir:Dot(want), -1, 1))
				local maxT = math.rad(wp.turn) * dt
				if ang > 1e-4 then
					local f = math.min(1, maxT / ang)
					dir = dir:Lerp(want, f).Unit
				end
			end
		end
		local step = dir * speed * dt
		local wall = Solid.ray(m.pos, step)
		local done: Vector3? = nil
		if wall then done = wall.Position end
		m.vel = dir * speed
		m.pos += step
		if not done and tr and not tr.dead and (tr.root.Position - m.pos).Magnitude <= wp.fuse + 2 then done = m.pos end
		-- (unlocked, or passing another machine on the way: a closer fuse on anyone but the shooter)
		if not done then
			for _, rec in M.recs do
				if rec ~= m.by and not rec.dead and (rec.root.Position - m.pos).Magnitude <= wp.fuse * 0.5 + 3 then
					done = m.pos
					break
				end
			end
		end
		if not done and m.t >= wp.life then done = m.pos end
		if done then
			table.remove(flying, i)
			boom(m, done)
		end
	end
end)

return W
