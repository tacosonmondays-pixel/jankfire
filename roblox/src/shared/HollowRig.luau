--!strict
-- HOLLOWFRAME's rig and socket convention (roblox/docs/HOLLOWFRAME.md, section 2; bible sections 6, 7 and 11).
--
-- A machine is an R15-shaped tree: the same part names, joint names and joint order as a Roblox R15 body, so the
-- mocap library (our uploaded R15 clips, the bought packs, Roblox's own R15 locomotion) drives it unchanged. Each
-- parent segment carries the bible's named SOCKET attachments; each child segment carries one incoming "Mount"
-- attachment. Assembly never hard-codes offsets:
--     child.CFrame = parent.CFrame * socket.CFrame * mount.CFrame:Inverse()      (desired pivot = socket x mount^-1)
--     joint.C0 = socket.CFrame, joint.C1 = mount.CFrame                           (Motor6D, or Weld for shells/kit)
-- Sockets and mounts are axis-aligned with the machine in the neutral pose (X = the machine's right, Y = up,
-- -Z = forward), exactly like R15's RigAttachments, so an R15 clip's rotations mean the same thing here.
--
--   HollowRig.JOINTS                 the registry: joint name, parent segment, parent socket, child segment, kind
--   HollowRig.assemble(build, opts)  a Model from a build ({ slot = partId }) and the part registry
--   HollowRig.paint(model, paint)    colours every piece by its paint channel (attribute Ch)
--   HollowRig.clearance(model, tol)  segment boxes that cut into each other (not joint neighbours): { {a, b, depth} }
--   HollowRig.mirror(cf)             a right-side CFrame turned into the left side's (X mirrored)
local HollowRig = {}

export type JointDef = { name: string, p0: string, socket: string, p1: string, kind: string }
HollowRig.JOINTS = {
	{ name = "Root", p0 = "HumanoidRootPart", socket = "RootSocket", p1 = "LowerTorso", kind = "motor" },
	{ name = "Waist", p0 = "LowerTorso", socket = "WaistSocket", p1 = "UpperTorso", kind = "motor" },
	{ name = "Neck", p0 = "UpperTorso", socket = "NeckSocket", p1 = "Head", kind = "motor" },
	{ name = "LeftShoulder", p0 = "UpperTorso", socket = "Shoulder_L", p1 = "LeftUpperArm", kind = "motor" },
	{ name = "LeftElbow", p0 = "LeftUpperArm", socket = "ElbowSocket", p1 = "LeftLowerArm", kind = "motor" },
	{ name = "LeftWrist", p0 = "LeftLowerArm", socket = "WristSocket", p1 = "LeftHand", kind = "motor" },
	{ name = "RightShoulder", p0 = "UpperTorso", socket = "Shoulder_R", p1 = "RightUpperArm", kind = "motor" },
	{ name = "RightElbow", p0 = "RightUpperArm", socket = "ElbowSocket", p1 = "RightLowerArm", kind = "motor" },
	{ name = "RightWrist", p0 = "RightLowerArm", socket = "WristSocket", p1 = "RightHand", kind = "motor" },
	{ name = "LeftHip", p0 = "LowerTorso", socket = "Hip_L", p1 = "LeftUpperLeg", kind = "motor" },
	{ name = "LeftKnee", p0 = "LeftUpperLeg", socket = "KneeSocket", p1 = "LeftLowerLeg", kind = "motor" },
	{ name = "LeftAnkle", p0 = "LeftLowerLeg", socket = "AnkleSocket", p1 = "LeftFoot", kind = "motor" },
	{ name = "RightHip", p0 = "LowerTorso", socket = "Hip_R", p1 = "RightUpperLeg", kind = "motor" },
	{ name = "RightKnee", p0 = "RightUpperLeg", socket = "KneeSocket", p1 = "RightLowerLeg", kind = "motor" },
	{ name = "RightAnkle", p0 = "RightLowerLeg", socket = "AnkleSocket", p1 = "RightFoot", kind = "motor" },
	{ name = "BackpackWeld", p0 = "UpperTorso", socket = "BackMount", p1 = "Backpack", kind = "weld" },
	{ name = "WeaponLWeld", p0 = "LeftHand", socket = "WeaponMount", p1 = "WeaponL", kind = "weld" },
	{ name = "WeaponRWeld", p0 = "RightHand", socket = "WeaponMount", p1 = "WeaponR", kind = "weld" },
} :: { JointDef }
HollowRig.byChild = {} :: { [string]: JointDef }
for _, j in HollowRig.JOINTS do HollowRig.byChild[j.p1] = j end

-- the segments each slot's part provides. arms and legs are drawn once as the RIGHT side; the left is mirrored
HollowRig.SLOT_SEGS = {
	HEAD = { Head = "Head" },
	CORE = { UpperTorso = "UpperTorso" },
	WAIST = { LowerTorso = "LowerTorso" },
	ARM_R = { RightUpperArm = "UpperArm", RightLowerArm = "LowerArm", RightHand = "Hand" },
	ARM_L = { LeftUpperArm = "UpperArm", LeftLowerArm = "LowerArm", LeftHand = "Hand" },
	LEGS = { RightUpperLeg = "UpperLeg", RightLowerLeg = "LowerLeg", RightFoot = "Foot",
		LeftUpperLeg = "UpperLeg", LeftLowerLeg = "LowerLeg", LeftFoot = "Foot" },
	BOOSTER = { Backpack = "Backpack" },
	WEAPON_L = { WeaponL = "Weapon" },
	WEAPON_R = { WeaponR = "Weapon" },
} :: { [string]: { [string]: string } }
local LEFT = { LeftUpperArm = true, LeftLowerArm = true, LeftHand = true, LeftUpperLeg = true, LeftLowerLeg = true, LeftFoot = true }
HollowRig.LEFT = LEFT
-- which body zone a segment is (damage multipliers, the HUD's hit read-out)
HollowRig.ZONE = {
	Head = "Head", UpperTorso = "UpperTorso", LowerTorso = "LowerTorso", Backpack = "Backpack",
	LeftUpperArm = "Arm", LeftLowerArm = "Arm", LeftHand = "Arm", RightUpperArm = "Arm", RightLowerArm = "Arm", RightHand = "Arm",
	LeftUpperLeg = "Leg", LeftLowerLeg = "Leg", LeftFoot = "Leg", RightUpperLeg = "Leg", RightLowerLeg = "Leg", RightFoot = "Leg",
	WeaponL = "Arm", WeaponR = "Arm",
} :: { [string]: string }

-- X mirror of a CFrame (position x negated; rotation M R M with M = diag(-1, 1, 1)). right for any piece whose shape is
-- symmetric across its own X (blocks, wedges, cylinders, balls): that is all the kit uses
function HollowRig.mirror(cf: CFrame): CFrame
	local x, y, z, r00, r01, r02, r10, r11, r12, r20, r21, r22 = cf:GetComponents()
	return CFrame.new(-x, y, z, r00, -r01, -r02, -r10, r11, r12, -r20, r21, r22)
end
local mirror = HollowRig.mirror

local SHAPE = { Block = Enum.PartType.Block, Cyl = Enum.PartType.Cylinder, Ball = Enum.PartType.Ball }

local function piece(kind: string?, size: Vector3, cf: CFrame, ch: string, mat: Enum.Material?): BasePart
	local p: BasePart
	if kind == "Wedge" then
		p = Instance.new("WedgePart")
	else
		local q = Instance.new("Part")
		q.Shape = SHAPE[kind or "Block"] or Enum.PartType.Block
		p = q
	end
	p.Size = size
	p.CFrame = cf
	p.Material = mat or Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p:SetAttribute("Ch", ch)
	return p
end

local function attach(parent: BasePart, name: string, cf: CFrame): Attachment
	local a = Instance.new("Attachment")
	a.Name = name
	a.CFrame = cf
	a.Parent = parent
	return a
end

export type Info = { standH: number, height: number, footY: number, ok: boolean, missing: { string } }

-- build a machine. build: { [slot] = partId }; opts.parts: the registry (shared/HollowParts); opts.paint: channel ->
-- Color3; opts.live: physics roles for a piloted machine (root collides, the rest massless); opts.anchored: a display
-- model (hangar stands, previews). the model's PrimaryPart is its HumanoidRootPart; it is built at the origin, the
-- root StandH above the ground: PivotTo it from there
function HollowRig.assemble(build: { [string]: string }, opts: any): (Model, Info)
	local parts = opts.parts
	local model = Instance.new("Model")
	model.Name = opts.name or "Mech"
	local missing: { string } = {}

	local root = piece("Block", Vector3.new(4, 4, 4), CFrame.identity, "none") :: BasePart
	root.Name = "HumanoidRootPart"
	root.Transparency = 1
	attach(root, "RootSocket", CFrame.identity)
	root.Parent = model
	model.PrimaryPart = root

	-- 1. every segment, at the origin for now, with its mount and sockets
	local segs: { [string]: BasePart } = { HumanoidRootPart = root }
	local specs: { [string]: any } = {}
	for slot, map in HollowRig.SLOT_SEGS do
		local id = build[slot]
		local def = id and parts.byId[id]
		if not def then
			if slot ~= "WEAPON_L" and slot ~= "WEAPON_R" then table.insert(missing, slot) end
			continue
		end
		for segName, key in map do
			local spec = def.segs and def.segs[key]
			if not spec then table.insert(missing, slot .. "." .. key); continue end
			local left = LEFT[segName] == true or (slot == "WEAPON_L" and spec.handed == true)
			local s = piece(spec.shape, spec.size, CFrame.identity, spec.ch or "frame", spec.mat)
			s.Name = segName
			if spec.hide then s.Transparency = 1 end
			s:SetAttribute("Part", id)
			s:SetAttribute("Slot", slot)
			s:SetAttribute("Seg", true)
			attach(s, "Mount", if left then mirror(spec.mount) else spec.mount)
			for sname, scf in (spec.sockets or {}) :: { [string]: CFrame } do attach(s, sname, if left then mirror(scf) else scf) end
			s.Parent = model
			segs[segName] = s
			specs[segName] = { spec = spec, left = left }
		end
	end

	-- 2. the joints, parents first: desired pivot = parent socket x inverse(child mount)
	for _, j in HollowRig.JOINTS do
		local p0, p1 = segs[j.p0], segs[j.p1]
		if not (p0 and p1) then continue end
		local socket = p0:FindFirstChild(j.socket) :: Attachment?
		local mount = p1:FindFirstChild("Mount") :: Attachment?
		if not (socket and mount) then table.insert(missing, j.name); continue end
		p1.CFrame = p0.CFrame * socket.CFrame * mount.CFrame:Inverse()
		local jt: JointInstance = if j.kind == "motor" then Instance.new("Motor6D") else Instance.new("Weld")
		jt.Name = j.name
		jt.Part0 = p0
		jt.Part1 = p1
		jt.C0 = socket.CFrame
		jt.C1 = mount.CFrame
		jt.Parent = p1
	end

	-- 3. the shells (armour, housings, lights), welded to their segment where it now stands
	for segName, sp in specs do
		local s = segs[segName]
		for _, sh in (sp.spec.shells or {}) :: { any } do
			local cf = if sp.left then mirror(sh.cf) else sh.cf
			local p = piece(sh.shape, sh.size, s.CFrame * cf, sh.ch or "primary", sh.mat)
			p.Name = sh.name or "Shell"
			if sh.ch == "emissive" then p.Material = Enum.Material.Neon end
			local w = Instance.new("WeldConstraint")
			w.Part0 = s
			w.Part1 = p
			w.Parent = p
			p.Parent = s
		end
		-- (named spots a segment carries for effects: muzzles, nozzles, the eye)
		for aname, acf in (sp.spec.spots or {}) :: { [string]: CFrame } do attach(s, aname, if sp.left then mirror(acf) else acf) end
	end

	-- 4. measure the neutral pose: the feet's lowest point, the head's top, the knees and the neck
	local footY, topY = math.huge, -math.huge
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") and d ~= root then
			local cf, size = d.CFrame, d.Size
			local hy = math.abs(cf.RightVector.Y) * size.X / 2 + math.abs(cf.UpVector.Y) * size.Y / 2 + math.abs(cf.LookVector.Y) * size.Z / 2
			footY = math.min(footY, cf.Y - hy)
			topY = math.max(topY, cf.Y + hy)
		end
	end
	if footY == math.huge then footY, topY = -10, 10 end
	-- the collision proxy: from the knees to the neck, as wide and deep as the core (feet and arms only draw)
	local knee = segs.RightLowerLeg or segs.LeftLowerLeg
	local kneeY = if knee then knee.CFrame.Y + knee.Size.Y / 2 else footY + (topY - footY) * 0.3
	local torso = segs.UpperTorso
	local neckY = if torso then torso.CFrame.Y + torso.Size.Y / 2 else topY - 2
	local lowY = math.max(kneeY - 0.5, footY + 3)
	local hy = (neckY - lowY) / 2
	local c = lowY + hy
	root.Size = Vector3.new(
		if torso then math.clamp(torso.Size.X * 0.82, 4, 8) else 6,
		math.max(hy * 2, 4),
		if torso then math.clamp(torso.Size.Z, 3.5, 6) else 4.5)
	-- move the root to that centre and pull its RootSocket down by as much: nothing else moves
	root.CFrame = CFrame.new(0, c, 0)
	local rs = root:FindFirstChild("RootSocket") :: Attachment
	rs.CFrame = CFrame.new(0, -c, 0)
	local rootJoint = segs.LowerTorso and segs.LowerTorso:FindFirstChild("Root") :: Motor6D?
	if rootJoint then rootJoint.C0 = rs.CFrame end

	local standH = c - footY
	model:SetAttribute("StandH", standH)
	model:SetAttribute("Height", topY - footY)
	model:SetAttribute("Hollow", true)
	-- (the whole model sits with its feet on y 0)
	model:PivotTo(CFrame.new(0, standH, 0))

	-- 5. physics roles
	local live = opts.live == true
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = opts.anchored == true
			d.CanTouch = false
			if d == root then
				d.CanCollide = live
				d.CanQuery = false
				d.Massless = false
			else
				d.CanCollide = false
				d.CanQuery = d:GetAttribute("Seg") == true -- (segments are the hit boxes, shells let shots through to them)
				d.Massless = true
			end
		end
	end
	-- (a mech's own animation driver)
	if opts.animator ~= false then
		local ac = Instance.new("AnimationController")
		ac.Name = "AnimationController"
		Instance.new("Animator").Parent = ac
		ac.Parent = model
	end
	if opts.paint then HollowRig.paint(model, opts.paint) end
	return model, { standH = standH, height = topY - footY, footY = footY, ok = #missing == 0, missing = missing }
end

function HollowRig.paint(model: Model, paint: { [string]: Color3 })
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			local ch = d:GetAttribute("Ch")
			local c = if type(ch) == "string" then paint[ch] else nil
			if c then d.Color = c end
		end
	end
end

-- ------------------------------------------------------------------ clearance
-- oriented boxes that overlap by more than tol on every axis (separating-axis test, 15 axes)
local function obbDepth(a: CFrame, as: Vector3, b: CFrame, bs: Vector3): number
	local ax = { a.RightVector, a.UpVector, a.LookVector }
	local bx = { b.RightVector, b.UpVector, b.LookVector }
	local ah = { as.X / 2, as.Y / 2, as.Z / 2 }
	local bh = { bs.X / 2, bs.Y / 2, bs.Z / 2 }
	local d = b.Position - a.Position
	local best = math.huge
	local function test(axis: Vector3)
		local m = axis.Magnitude
		if m < 1e-6 then return end
		axis /= m
		local ra = ah[1] * math.abs(ax[1]:Dot(axis)) + ah[2] * math.abs(ax[2]:Dot(axis)) + ah[3] * math.abs(ax[3]:Dot(axis))
		local rb = bh[1] * math.abs(bx[1]:Dot(axis)) + bh[2] * math.abs(bx[2]:Dot(axis)) + bh[3] * math.abs(bx[3]:Dot(axis))
		best = math.min(best, ra + rb - math.abs(d:Dot(axis)))
	end
	for i = 1, 3 do test(ax[i]); test(bx[i]) end
	for i = 1, 3 do for k = 1, 3 do test(ax[i]:Cross(bx[k])) end end
	return best -- < 0: apart; > 0: how deep they cut in along the easiest axis
end
HollowRig.obbDepth = obbDepth

-- pairs of segments (the hit boxes, not the shells) cutting into each other deeper than tol studs, skipping joint
-- neighbours (a parent and its child meet at the joint by design) and the weapon in its own hand. cfs: segment CFrames
-- by name to test instead of where the parts stand (HollowPose.fk: a pose written this frame)
function HollowRig.clearance(model: Model, tol: number?, cfs: { [string]: CFrame }?): { { any } }
	local t = tol or 0.25
	local segs: { BasePart } = {}
	for _, d in model:GetChildren() do
		if d:IsA("BasePart") and d:GetAttribute("Seg") == true then table.insert(segs, d) end
	end
	local function near(a: string, b: string): boolean
		local ja, jb = HollowRig.byChild[a], HollowRig.byChild[b]
		return (ja ~= nil and ja.p0 == b) or (jb ~= nil and jb.p0 == a)
	end
	local out = {}
	for i = 1, #segs do
		for k = i + 1, #segs do
			local a, b = segs[i], segs[k]
			if near(a.Name, b.Name) then continue end
			local ca = if cfs then cfs[a.Name] or a.CFrame else a.CFrame
			local cb = if cfs then cfs[b.Name] or b.CFrame else b.CFrame
			local depth = obbDepth(ca, a.Size, cb, b.Size)
			if depth > t then table.insert(out, { a.Name, b.Name, depth }) end
		end
	end
	return out
end

return HollowRig
