--!strict
-- HOLLOWFRAME's system motion (roblox/docs/HOLLOWFRAME.md section 2): what code adds on top of the mocap each frame,
-- after the Animator has written its Transforms (client: RunService.PreSimulation; the lab: after StepAnimations).
-- Bodies are never posed by hand: the legs, hips and sway are the clip's. Code only aims and leans:
--   the waist twists toward the aim (yaw, clamped by the waist part's twist), the torso dips a little with its pitch
--   both arms take a ready angle at the shoulder and the elbow points the forearm (so the held weapon) at the aim
--   the neck looks the rest of the way
--   boosting leans the whole body into the motion around the hips (a local-space velocity, smoothed by the caller)
--   HollowPose.joints(model)                          the Motor6Ds by name, found once
--   HollowPose.apply(J, rootCF, aim, o)               o = { lean = Vector3 (root-local, studs/s), twist = 0-1+ }
--   HollowPose.fk(model, rootCF)                      every segment's CFrame from the root through the joints now
--                                                     (Part.CFrame lags a Transform written this frame; this doesn't)
--   HollowPose.ready(model, tol)                      HollowRig.clearance in the ready pose (the validator's check)
local Rig = require(script.Parent:WaitForChild("HollowRig")) :: any

local P = {}

P.READY = math.rad(28) -- the upper arm's swing forward when holding a weapon up
P.OUT = math.rad(9) -- and outward, clear of the core
P.TWIST_MAX = math.rad(70) -- waist yaw either way (a waist part's twist scales it)
P.LEAN_MAX = math.rad(16)
P.LEAN_PER = math.rad(16) / 110 -- radians a stud/s of speed

local function arc(a: Vector3, b: Vector3): CFrame
	local d = math.clamp(a:Dot(b), -1, 1)
	local axis = a:Cross(b)
	if axis.Magnitude < 1e-5 then
		return if d > 0 then CFrame.identity else CFrame.Angles(math.pi, 0, 0)
	end
	return CFrame.fromAxisAngle(axis.Unit, math.acos(d))
end
P.arc = arc

export type Joints = { [string]: Motor6D }
function P.joints(model: Model): Joints
	local J: Joints = {}
	for _, d in model:GetDescendants() do
		if d:IsA("Motor6D") then J[d.Name] = d end
	end
	return J
end

local function child(parentCF: CFrame, j: JointInstance, t: CFrame): CFrame
	return parentCF * j.C0 * t * j.C1:Inverse()
end

-- yaw (about +Y, toward -Z = 0) and pitch (up +) of a point seen from a frame
local function yawPitch(frame: CFrame, at: Vector3): (number, number)
	local d = frame:PointToObjectSpace(at)
	local h = math.sqrt(d.X * d.X + d.Z * d.Z)
	return math.atan2(-d.X, -d.Z), math.atan2(d.Y, math.max(h, 1e-4))
end

function P.apply(J: Joints, rootCF: CFrame, aim: Vector3, o: any?)
	local opt = o or {}
	local rootJ, waist = J.Root, J.Waist
	if not (rootJ and waist) then return end
	-- the lean: about the hips, into the motion (forward motion tips the top forward, sideways tips it sideways)
	local rT = rootJ.Transform
	local lean = opt.lean :: Vector3?
	if lean then
		local fx = math.clamp(lean.Z * P.LEAN_PER, -P.LEAN_MAX, P.LEAN_MAX)
		local fz = math.clamp(-lean.X * P.LEAN_PER, -P.LEAN_MAX, P.LEAN_MAX)
		rT = CFrame.Angles(fx, 0, fz) * rT
		rootJ.Transform = rT
	end
	local lt = child(rootCF, rootJ, rT)
	-- the waist: yaw toward the aim, a little of its pitch
	local yaw, pitch = yawPitch(lt * waist.C0, aim)
	local tmax = P.TWIST_MAX * (opt.twist or 1)
	local wT = CFrame.Angles(0, math.clamp(yaw, -tmax, tmax), 0) * CFrame.Angles(math.clamp(pitch * 0.3, -0.3, 0.3), 0, 0) * waist.Transform
	waist.Transform = wT
	local ut = child(lt, waist, wT)
	-- the neck: the rest of the way, gently
	local neck = J.Neck
	if neck then
		local ny, np = yawPitch(ut * neck.C0, aim)
		neck.Transform = CFrame.Angles(0, math.clamp(ny, -0.8, 0.8), 0) * CFrame.Angles(math.clamp(np, -0.5, 0.6), 0, 0)
	end
	-- the arms
	for _, side in { "Right", "Left" } do
		local sh, el, wr = J[side .. "Shoulder"], J[side .. "Elbow"], J[side .. "Wrist"]
		if not (sh and el) then continue end
		local s = if side == "Right" then 1 else -1
		local sy, sp = yawPitch(ut * sh.C0, aim)
		local a = math.clamp(P.READY + 0.5 * sp, math.rad(-5), math.rad(110))
		local sT = CFrame.Angles(0, math.clamp(sy * 0.45, -0.6, 0.6), 0) * CFrame.Angles(a, 0, s * P.OUT)
		sh.Transform = sT
		local ua = child(ut, sh, sT)
		local ef = ua * el.C0
		local want = aim - ef.Position
		if want.Magnitude > 1e-3 then
			el.Transform = arc(Vector3.new(0, -1, 0), ef:VectorToObjectSpace(want.Unit))
		end
		if wr then wr.Transform = CFrame.identity end
	end
end

-- every segment's CFrame through the joints as they stand (C0, Transform, C1), from the root's CFrame
function P.fk(model: Model, rootCF: CFrame?): { [string]: CFrame }
	local root = model.PrimaryPart
	local out: { [string]: CFrame } = {}
	if not root then return out end
	out[root.Name] = rootCF or root.CFrame
	for _, jd in Rig.JOINTS do
		local p1 = model:FindFirstChild(jd.p1)
		local j = p1 and p1:FindFirstChild(jd.name) :: JointInstance?
		local pcf = out[jd.p0]
		if j and pcf then
			local t = if j:IsA("Motor6D") then j.Transform else CFrame.identity
			out[jd.p1] = child(pcf, j, t)
		end
	end
	return out
end

-- clearance in the ready pose (arms up at a point straight ahead, no clip): what the validator checks, since a machine
-- never stands with its arms hanging (the neutral pose is only the rig's rest)
function P.ready(model: Model, tol: number?): { { any } }
	local root = model.PrimaryPart
	if not root then return {} end
	local J = P.joints(model)
	for _, j in J do j.Transform = CFrame.identity end
	P.apply(J, root.CFrame, root.CFrame:PointToWorldSpace(Vector3.new(0, 4, -200)), nil)
	local c = Rig.clearance(model, tol, P.fk(model, root.CFrame))
	for _, j in J do j.Transform = CFrame.identity end
	return c
end

return P
