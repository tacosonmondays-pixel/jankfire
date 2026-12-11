--!strict
-- HOLLOWFRAME's machines the server drives (roblox/docs/HOLLOWFRAME.md section 5): the training arena's three targets,
-- and a sparring partner for the 1v1 test. Both move by the same shared/HollowMove step a pilot's client runs, on
-- the server's own physics (it owns their roots: HollowMechs keeps it so).
--   HollowBots.targets(on)       the three targets on the Dummy marks (they stand, take hits, come back when destroyed)
--   HollowBots.spar(p, on)       a sparring machine for p: keeps its range, strafes, quick boosts out of a line of
--                                fire, lifts over what blocks it, fires rifle bursts and missile salvos at p's machine
--   HollowBots.list()            the live bot records
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Jankfire")
local HC = require(Shared:WaitForChild("HollowConfig")) :: any
local Move = require(Shared:WaitForChild("HollowMove")) :: any
local M = require(script.Parent:WaitForChild("HollowMechs")) :: any
local W = require(script.Parent:WaitForChild("HollowWeapons")) :: any

local B = {}
type Bot = { rec: any, kind: string, mark: string, s: any, mind: any, build: { [string]: string }, foe: Player? }
local bots: { Bot } = {}

local TARGET_BUILD = table.clone(HC.DEFAULT_BUILD)
local SPAR_BUILD = table.clone(HC.DEFAULT_BUILD)
local GREY = {
	primary = Color3.fromRGB(112, 116, 122), secondary = Color3.fromRGB(62, 65, 70), frame = Color3.fromRGB(28, 29, 32),
	accent = Color3.fromRGB(196, 64, 52), emissive = Color3.fromRGB(255, 92, 92),
}

local groundParams = RaycastParams.new()
groundParams.FilterType = Enum.RaycastFilterType.Include

local function spawnBot(kind: string, mark: string, build: { [string]: string }, foe: Player?): Bot?
	local cf = M.mark(mark)
	if not cf then return nil end
	local rec = M.spawn(nil, build, GREY, cf, { name = if kind == "spar" then "SPARRING" else "TARGET" })
	rec.mark = mark
	local b: Bot = { rec = rec, kind = kind, mark = mark, s = Move.new(rec.stats, 0), build = build, foe = foe,
		mind = { strafe = 1, flipT = 0, burst = 0, burstT = 0, qbT = 0, salvoT = 3, stuckT = 0 } }
	local look = cf.LookVector
	b.s.yaw = math.atan2(-look.X, -look.Z)
	W.publish(rec)
	table.insert(bots, b)
	return b
end

function B.list(): { any } return bots end

function B.targets(on: boolean)
	for i = #bots, 1, -1 do
		if bots[i].kind == "target" then
			M.remove(bots[i].rec)
			table.remove(bots, i)
		end
	end
	if not on then return end
	for i = 1, 3 do spawnBot("target", "Dummy" .. i, TARGET_BUILD, nil) end
end

function B.spar(p: Player, on: boolean): boolean
	for i = #bots, 1, -1 do
		if bots[i].kind == "spar" and bots[i].foe == p then
			M.remove(bots[i].rec)
			table.remove(bots, i)
		end
	end
	if not on then return true end
	return spawnBot("spar", "Spawn1", SPAR_BUILD, p) ~= nil
end

-- destroyed bots come back on their marks
local prevDeath = M.onDeath
M.onDeath = function(rec: any, by: any)
	if prevDeath then prevDeath(rec, by) end
	for _, b in bots do
		if b.rec == rec then
			task.delay(HC.RESPAWN, function()
				local i = table.find(bots, b)
				if not i then return end
				if M.recs[rec.model] == rec then M.remove(rec) end
				table.remove(bots, i)
				if b.kind == "spar" and not (b.foe and b.foe.Parent and b.foe:GetAttribute("Hollow") == "arena") then return end
				spawnBot(b.kind, b.mark, b.build, b.foe)
			end)
		end
	end
end

-- ------------------------------------------------------------------ the sparring partner's mind
local function think(b: Bot, dt: number): any
	local rec, mind = b.rec, b.mind
	local foe = b.foe and M.byPlayer[b.foe]
	local inp = { move = Vector3.zero, boost = false, qb = false, up = false, down = false, yaw = b.s.yaw, staggered = rec.model:GetAttribute("Staggered") == true }
	if b.kind ~= "spar" or not foe or foe.dead then return inp end
	local me, them = rec.root.Position, foe.root.Position
	local to = Vector3.new(them.X - me.X, 0, them.Z - me.Z)
	local dist = to.Magnitude
	if dist < 1 then return inp end
	local fwd = to.Unit
	local side = Vector3.new(-fwd.Z, 0, fwd.X)
	inp.yaw = math.atan2(-fwd.X, -fwd.Z)
	-- range: in to 260, out from 120, strafing across their line the rest of the time; the strafe flips every 2-4 s
	mind.flipT -= dt
	if mind.flipT <= 0 then mind.strafe = -mind.strafe; mind.flipT = 2 + math.random() * 2 end
	local radial = if dist > 260 then 1 elseif dist < 120 then -1 else 0
	inp.move = (fwd * radial + side * mind.strafe).Unit
	inp.boost = dist > 320 or (b.s.en > rec.stats.enCap * 0.6 and math.random() < 0.02)
	-- a quick boost across the line every few seconds, more often when just hit
	mind.qbT -= dt
	local hitLately = rec.lastHitT and os.clock() - rec.lastHitT < 0.4
	if mind.qbT <= 0 or (hitLately and mind.qbT < 1.5) then
		inp.qb = b.s.en > rec.stats.qbCost
		mind.qbT = 2.5 + math.random() * 2.5
	end
	-- stuck against something: lift over it
	if b.s.grounded and Vector3.new(rec.root.AssemblyLinearVelocity.X, 0, rec.root.AssemblyLinearVelocity.Z).Magnitude < 4 then
		mind.stuckT += dt
	else
		mind.stuckT = 0
	end
	inp.up = mind.stuckT > 0.6 and b.s.en > rec.stats.enCap * 0.3
	-- fire: rifle bursts of 5-9 with a pause, missiles when the pod is ready and the line is clear
	local seen = workspace:Raycast(me + Vector3.new(0, 6, 0), (them + Vector3.new(0, 4, 0)) - (me + Vector3.new(0, 6, 0)), groundParams) == nil
	rec.model:SetAttribute("Aim", them + Vector3.new(0, 4, 0))
	if seen and dist < 650 then
		mind.burstT -= dt
		if mind.burstT <= 0 then
			mind.burst = 5 + math.random(0, 4)
			mind.burstT = 1.6 + math.random()
		end
		local a = W.arms(rec)
		if mind.burst > 0 and a.R and os.clock() - a.R.lastT >= 1 / a.R.wp.rate then
			mind.burst -= 1
			local lead = foe.root.AssemblyLinearVelocity * (dist / 700) * 0.6
			W.botShot(rec, "R", them + Vector3.new(0, 3, 0) + lead)
			if a.R.mag <= 0 then
				local s = a.R
				if s.reloadUntil < os.clock() then
					s.reloadUntil = os.clock() + s.wp.reload
					task.delay(s.wp.reload, function() s.mag = s.wp.mag; W.publish(rec) end)
				end
			end
		end
		mind.salvoT -= dt
		if mind.salvoT <= 0 and a.L then
			mind.salvoT = 6 + math.random() * 3
			W.botSalvo(rec, "L", foe)
		end
	end
	return inp
end

-- ------------------------------------------------------------------ the frame: think (Heartbeat), move (PreSimulation)
local inputs: { [Bot]: any } = {}
RunService.Heartbeat:Connect(function(dt)
	for _, b in bots do
		if not b.rec.dead and b.rec.model.Parent then inputs[b] = think(b, dt) end
	end
end)
RunService.PreSimulation:Connect(function(dt)
	local map = M.map()
	groundParams.FilterDescendantsInstances = if map then { map } else {}
	for _, b in bots do
		local rec = b.rec
		if rec.dead or not rec.model.Parent then continue end
		local inp = inputs[b] or { move = Vector3.zero, boost = false, qb = false, up = false, down = false, yaw = b.s.yaw, staggered = false }
		local root = rec.root
		local standH = rec.info.standH
		local gy = Move.ground(root.Position, standH, groundParams)
		local v = Move.step(b.s, inp, rec.stats, dt, root.Position, root.AssemblyLinearVelocity, standH, gy)
		root.AssemblyLinearVelocity = v
		local face = root:FindFirstChild("Face") :: AlignOrientation?
		if face then face.CFrame = CFrame.Angles(0, b.s.yaw, 0) end
		local mv = (if b.s.boosting then 1 else 0) + (if b.s.lifting or b.s.hovering then 2 else 0) + (if b.s.qbT > 0 then 4 else 0) + (if b.s.grounded then 8 else 0)
		if rec.model:GetAttribute("Mv") ~= mv then rec.model:SetAttribute("Mv", mv) end
	end
end)

return B
