--!strict
-- HOUSE HUNT's prone under furniture (4 Dec 2026; main for the owner: "the head clips through the bed's underside", the
-- owner's whole complaint list is clipping and floating). Every lying body (player attribute HuntLie, set by the server
-- for everyone to see) is watched on every screen: the space over its chest and a little ahead of its head is read each
-- frame (collidable parts only), and when the head would reach into what's overhead the head drops toward the floor
-- (the Neck) and, on R15, the chest flattens (the Waist), eased in and out. It's a bend laid on top of the prone clip
-- after the Animator has posed the body, the way CrouchPoses bends a crouch: no clip of its own. Your own body's root
-- part stops colliding while you lie (HuntMoves.client), so the lying torso and head are what meet the furniture.
-- Numbers: HuntConfig.MOVES.lie.dip { neck, waist (degrees at full), rate (per s), margin (studs under the
-- underside), ahead (studs past the head the read reaches) }
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
local DIP = (HC.MOVES and HC.MOVES.lie and HC.MOVES.lie.dip) or {}
local NECK = math.rad(DIP.neck or 55)
local WAIST = math.rad(DIP.waist or 18)
local RATE = DIP.rate or 4
local MARGIN = DIP.margin or 0.12
local AHEAD = DIP.ahead or 0.9
local NEAR = 140 -- (studs: bodies further from the camera aren't read)

-- a joint: the old Motor6D or the newer avatar AnimationConstraint (the avatar's joints are rebuilt as those a moment
-- after a spawn, and again when its look is applied: CrouchPoses), and its parent part's frame at the joint (a Motor6D's
-- C0, an AnimationConstraint's Attachment0). Found again every frame: they come and go
type Joint = { m: any, rot: CFrame }
type State = { dip: number, dipW: number, ch: Model } -- (dip: the head's, dipW: the chest's)
local states: { [Player]: State } = {}

local function joint(part: Instance?, name: string): Joint?
	if not part then return nil end
	local m: Instance? = nil
	for _, d in part:GetChildren() do
		if d.Name == name and (d:IsA("Motor6D") or d:IsA("AnimationConstraint")) then
			m = d
			if d:IsA("AnimationConstraint") then break end -- (both there for a moment: the new one drives)
		end
	end
	if not m then return nil end
	if m:IsA("Motor6D") then return { m = m, rot = (m :: any).C0.Rotation } end
	local a0 = (m :: AnimationConstraint).Attachment0
	return if a0 then { m = m, rot = a0.CFrame.Rotation } else nil
end
local function stateOf(p: Player, ch: Model): State
	local s = states[p]
	if s and s.ch == ch then return s end
	s = { dip = 0, dipW = 0, ch = ch }
	states[p] = s
	return s
end
Players.PlayerRemoving:Connect(function(p) states[p] = nil end)

-- a turn of the joint's child about the joint, by `a` radians about its parent part's own x axis (down toward the
-- parent's front: on a body lying on its front, toward the floor), on top of what the Animator put there this frame
local function bend(j: Joint?, a: number)
	if not j or a == 0 or not j.m.Parent then return end
	j.m.Transform = (j.rot:Inverse() * CFrame.Angles(-a, 0, 0) * j.rot) * j.m.Transform
end

local function topOf(part: BasePart?): number
	if not part then return -math.huge end
	local cf, h = part.CFrame, part.Size / 2
	local top = -math.huge
	for _, x in { -1, 1 } do for _, y in { -1, 1 } do for _, z in { -1, 1 } do
		top = math.max(top, cf:PointToWorldSpace(Vector3.new(h.X * x, h.Y * y, h.Z * z)).Y)
	end end end
	return top
end

local rp = RaycastParams.new()
rp.FilterType = Enum.RaycastFilterType.Exclude
rp.RespectCanCollide = true
rp.IgnoreWater = true

RunService.Stepped:Connect(function(_, dt: number)
	local cam = workspace.CurrentCamera
	local camAt = if cam then cam.CFrame.Position else Vector3.zero
	local bodies = {}
	for _, p in Players:GetPlayers() do if p.Character then table.insert(bodies, p.Character) end end
	rp.FilterDescendantsInstances = bodies
	for _, p in Players:GetPlayers() do
		local ch = p.Character
		local root = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
		local head = ch and ch:FindFirstChild("Head") :: BasePart?
		if not (ch and root and head) then states[p] = nil; continue end
		local s = stateOf(p, ch)
		local lying = p:GetAttribute("HuntLie") == true and (root.Position - camAt).Magnitude < NEAR
		local want, wantW = 0, 0
		if lying then
			-- the floor under the chest, then the lowest collidable underside over the body from the chest to a little
			-- past the head (the body lies along its root's look)
			local down = workspace:Raycast(root.Position + Vector3.new(0, 1, 0), Vector3.new(0, -6, 0), rp)
			local floorY = if down then down.Position.Y else root.Position.Y - 1.2
			local lv = root.CFrame.LookVector
			local fwd = Vector3.new(lv.X, 0, lv.Z)
			fwd = if fwd.Magnitude > 1e-3 then fwd.Unit else Vector3.new(0, 0, -1)
			local reach = (Vector3.new(head.Position.X, 0, head.Position.Z) - Vector3.new(root.Position.X, 0, root.Position.Z)):Dot(fwd)
			local clear = math.huge
			for _, d in { -0.5, reach * 0.5, reach, reach + AHEAD * 0.5, reach + AHEAD } do
				local from = Vector3.new(root.Position.X, floorY + 0.4, root.Position.Z) + fwd * d
				local hit = workspace:Raycast(from, Vector3.new(0, 3.6, 0), rp)
				if hit then clear = math.min(clear, hit.Position.Y) end
			end
			if clear < math.huge then
				-- each top as it was last drawn (last frame's bend in it): too high = more dip, well under = less. The head
				-- drives the neck and the chest the waist, so a chest near the underside doesn't push the face into the floor
				local top, chest = topOf(head), topOf(ch:FindFirstChild("UpperTorso") :: BasePart?)
				if top > clear - MARGIN then want = 1 elseif top < clear - MARGIN - 0.25 then want = -1 end
				if chest > clear - MARGIN then wantW = 1 elseif chest < clear - MARGIN - 0.25 then wantW = -1 end
			else
				want, wantW = -1, -1
			end
		end
		if not lying then s.dip, s.dipW = 0, 0; continue end
		s.dip = math.clamp(s.dip + want * RATE * dt, 0, 1)
		s.dipW = math.clamp(s.dipW + wantW * RATE * dt, 0, 1)
		local r15 = ch:FindFirstChild("UpperTorso") ~= nil
		if r15 and s.dipW > 0 then
			bend(joint(ch:FindFirstChild("UpperTorso"), "Waist"), WAIST * s.dipW * s.dipW * (3 - 2 * s.dipW))
		end
		if s.dip > 0 then
			bend(joint(if r15 then head else ch:FindFirstChild("Torso"), "Neck"), NECK * s.dip * s.dip * (3 - 2 * s.dip))
		end
	end
end)
