--!strict
-- HOLLOWFRAME movement (bible section 2; roblox/docs/HOLLOWFRAME.md section 4): one step function shared by the pilot's
-- client (it owns its machine's physics) and the server's training bots, so a bot moves by the same rules a player
-- does. It works out the velocity the root should have this frame; the caller writes it to the root before physics
-- runs (the root's VectorForce cancels workspace gravity, so this module's GRAVITY is the only fall) and turns the root
-- toward s.yaw with an AlignOrientation.
--   walk / ground boost      hold Shift to boost (energy per second), a tap is a quick boost
--   quick boost / air dash   Shift's press: a burst along the move (or forward), energy + heat, QB_GAP apart
--   vertical boost / hover   Space: a hop off the ground, then lift while held (energy); Shift in the air glides
--   descend                  Ctrl in the air: a faster fall
--   landing                  a hard touchdown slows the machine for a moment (heavier legs: longer)
--   energy and heat          separate: boosting drains energy, a dry tank locks boosting until it refills past
--                            EN_RESTART; quick boosts and weapons add heat, a full bar locks weapons and quick boosts
local HC = require(script.Parent:WaitForChild("HollowConfig")) :: any

local M = {}

export type State = {
	en: number, heat: number, yaw: number,
	grounded: boolean, groundY: number?, boosting: boolean, hovering: boolean, lifting: boolean,
	qbT: number, qbGap: number, qbDir: Vector3,
	enDelay: number, enOut: boolean, overheat: boolean,
	landT: number, airT: number, lastVy: number, wasUp: boolean,
}
export type Input = { move: Vector3, boost: boolean, qb: boolean, up: boolean, down: boolean, yaw: number, staggered: boolean }

function M.new(stats: any, yaw: number?): State
	return {
		en = stats.enCap, heat = 0, yaw = yaw or 0,
		grounded = false, groundY = nil, boosting = false, hovering = false, lifting = false,
		qbT = 0, qbGap = 0, qbDir = Vector3.zero,
		enDelay = 0, enOut = false, overheat = false,
		landT = 0, airT = 0, lastVy = 0, wasUp = false,
	}
end

local function toward(a: number, b: number, d: number): number
	if a < b then return math.min(a + d, b) end
	return math.max(a - d, b)
end
local function towardV(a: Vector3, b: Vector3, d: number): Vector3
	local diff = b - a
	local m = diff.Magnitude
	if m <= d or m < 1e-6 then return b end
	return a + diff / m * d
end
local function angleTo(a: number, b: number): number
	return (b - a + math.pi) % (2 * math.pi) - math.pi
end
M.angleTo = angleTo

-- add heat from outside (weapons); returns true when that tipped it over
function M.addHeat(s: State, stats: any, h: number): boolean
	s.heat = math.min(s.heat + h, stats.heatCap)
	if not s.overheat and s.heat >= stats.heatCap then s.overheat = true; return true end
	return false
end

-- one frame. pos / vel: the root's now (vel as physics left it: walls and floors already took their share). ground:
-- the floor's height under the root (or nil past reach). returns the velocity to set and the events of this frame
function M.step(s: State, inp: Input, stats: any, dt: number, pos: Vector3, vel: Vector3, standH: number, groundY: number?): (Vector3, { [string]: any })
	local ev: { [string]: any } = {}
	dt = math.min(dt, 0.1)
	local stag = inp.staggered
	local vh = Vector3.new(vel.X, 0, vel.Z)
	local vy = vel.Y
	-- on the ground: within reach of the floor and not flying up off it
	local above = if groundY then pos.Y - groundY else math.huge
	local wasGrounded = s.grounded
	s.grounded = groundY ~= nil and above <= standH + 0.9 and vy <= 6
	s.groundY = groundY
	if s.grounded and not wasGrounded and s.airT > 0.15 then
		local impact = -s.lastVy
		if impact > HC.LAND_HARD then
			s.landT = 0.55 * stats.land
			ev.land = impact
		elseif impact > 28 then
			s.landT = 0.18 * stats.land
			ev.land = impact
		end
	end
	if s.grounded then s.airT = 0 else s.airT += dt end
	s.landT = math.max(0, s.landT - dt)
	s.qbGap = math.max(0, s.qbGap - dt)

	local drained = false
	local canBoost = not s.enOut and s.en > 0 and not stag
	local move = inp.move
	local moving = move.Magnitude > 0.08
	if moving and move.Magnitude > 1 then move = move.Unit end

	-- quick boost
	if inp.qb and s.qbGap <= 0 and canBoost and not s.overheat and s.en >= stats.qbCost * 0.5 then
		local dir = if moving then move.Unit else Vector3.new(-math.sin(s.yaw), 0, -math.cos(s.yaw))
		s.qbT = HC.QB_TIME
		s.qbGap = HC.QB_GAP
		s.qbDir = dir
		s.en -= stats.qbCost
		drained = true
		if M.addHeat(s, stats, stats.qbHeat) then ev.overheat = true end
		ev.qb = dir
		-- (a quick boost off the ground keeps you level: it kills a fall in progress, like the bible's air dash)
		if not s.grounded and vy < 0 then vy *= 0.25 end
	end

	-- horizontal
	s.boosting = inp.boost and canBoost and (moving or s.qbT > 0)
	local target: Vector3
	local rate: number
	if s.qbT > 0 then
		s.qbT -= dt
		vh = s.qbDir * stats.qb
		target = vh
		rate = 0
	else
		local speed = if s.boosting then stats.boost elseif s.grounded then stats.walk else stats.walk * 0.85
		if stag then speed *= 0.3 end
		if s.landT > 0 then speed *= 0.35 end
		target = move * speed
		if s.grounded then
			rate = if moving then (if s.boosting then stats.boostAcc else stats.accel) else stats.brake
			-- (turning hard at speed: brake into the new line rather than skating along the old one)
			if moving and vh.Magnitude > 1 and vh.Unit:Dot(move) < 0.2 then rate = math.max(rate, stats.brake) end
		else
			rate = if s.boosting then stats.boostAcc * 0.6 elseif moving then stats.accel * 0.4 else stats.brake * 0.15
		end
		vh = towardV(vh, target, rate * dt)
	end
	if s.boosting and moving then
		s.en -= stats.drain * dt * (if s.grounded then 1 else 1.15)
		drained = true
	end

	-- vertical
	s.lifting = false
	s.hovering = false
	local up = inp.up and canBoost
	if up then
		if s.grounded and not s.wasUp then
			vy = math.max(vy, stats.hop)
			ev.hop = true
		end
		vy = toward(vy, stats.up, stats.upAcc * dt)
		s.en -= stats.upDrain * dt
		drained = true
		s.lifting = true
	elseif s.grounded then
		-- hold the root standH over the floor (a spring that climbs steps and rides slopes)
		local want = (groundY :: number) + standH
		vy = math.clamp((want - pos.Y) * 12, -60, 60)
	else
		local g = HC.GRAVITY + (if inp.down then HC.DESCEND else 0)
		if inp.boost and canBoost and not inp.down and vy < 0 then
			-- glide: boost held in the air holds most of the fall
			g *= 0.25
			vy = math.max(vy, -14)
			s.hovering = true
			s.en -= stats.drain * 0.6 * dt
			drained = true
		end
		vy = math.max(vy - g * dt, -HC.FALL_MAX)
	end
	s.wasUp = inp.up
	s.lastVy = vy

	-- energy
	if drained then
		s.enDelay = HC.EN_DELAY
	else
		s.enDelay -= dt
		if s.enDelay <= 0 then s.en = math.min(stats.enCap, s.en + stats.enRegen * dt * (if s.grounded then 1 else 0.6)) end
	end
	if s.en <= 0 and not s.enOut then
		s.en = 0
		s.enOut = true
		s.enDelay = HC.EN_OUT_DELAY
		ev.enOut = true
	elseif s.enOut and s.en >= stats.enCap * HC.EN_RESTART then
		s.enOut = false
	end
	s.en = math.max(s.en, 0)

	-- heat
	s.heat = math.max(0, s.heat - stats.cool * dt * (if s.overheat then 1.6 else 1))
	if s.overheat and s.heat <= stats.heatCap * (HC.HEAT_RESUME / 100) then s.overheat = false; ev.cooled = true end

	-- facing: toward the aim at the legs' turn speed
	local turn = math.rad(stats.turn) * (if stag then 0.4 else 1) * dt
	local d = angleTo(s.yaw, inp.yaw)
	s.yaw += math.clamp(d, -turn, turn)

	return Vector3.new(vh.X, vy, vh.Z), ev
end

-- the floor under a root: a ray down from the root's centre (params: what counts as floor)
function M.ground(pos: Vector3, standH: number, params: RaycastParams): number?
	local r = workspace:Raycast(pos, Vector3.new(0, -(standH + 6), 0), params)
	return if r then r.Position.Y else nil
end

return M
