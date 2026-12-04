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

type Joint = { m: Motor6D, rot: CFrame }
type State = { dip: number, neck: Joint?, waist: Joint?, ch: Model }
local states: { [Player]: State } = {}

local function joint(part: Instance?, name: string): Joint?
	local m = part and part:FindFirstChild(name)
	if m and m:IsA("Motor6D") then return { m = m, rot = m.C0.Rotation } end
	return nil
end
local function stateOf(p: Player, ch: Model): State
	local s = states[p]
	if s and s.ch == ch then return s end
	local r15 = ch:FindFirstChild("UpperTorso") ~= nil
	s = {
		dip = 0, ch = ch,
		neck = if r15 then joint(ch:FindFirstChild("Head"), "Neck") else joint(ch:FindFirstChild("Torso"), "Neck"),
		waist = if r15 then joint(ch:FindFirstChild("UpperTorso"), "Waist") else nil,
	}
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
		local want = 0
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
				-- the head's top as it was last drawn (the bend from last frame in it): too high = more dip, well under = less
				local top = math.max(topOf(head), topOf(ch:FindFirstChild("UpperTorso") :: BasePart?))
				if top > clear - MARGIN then want = 1 elseif top < clear - MARGIN - 0.25 then want = -1 end
			else
				want = -1
			end
		end
		if not lying then s.dip = 0; continue end
		s.dip = math.clamp(s.dip + want * RATE * dt, 0, 1)
		if s.dip > 0 then
			local e = s.dip * s.dip * (3 - 2 * s.dip)
			bend(s.waist, WAIST * e)
			bend(s.neck, NECK * e)
		end
	end
end)
