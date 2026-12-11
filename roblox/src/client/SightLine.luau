--!strict
-- (ui-mocks, 11 Dec 2026; the owner, from a phone: "Disable auto fire for mobile, it tracks through walls") the one
-- "can I see them from here" for the aim assists (TouchControls on a phone, PadLook on a controller) and auto fire.
-- their old test was a ray against workspace.Map alone, which missed every wall of a ZOMBIES or HOUSE HUNT game (those
-- maps are copies straight in workspace) and every kit wall (non-colliding meshes rays can't hit). a line is clear when
--   * no map is in the way (Shared.Solid: workspace.Map and the game copies, what a body collides with; the maps'
--     invisible Solid hit boxes stand in for the kit walls), and
--   * nothing you can see is in the way, anywhere in workspace (training and THE HOUSE aren't under Map): an anchored
--     part under 0.25 see-through, colliding or not, or an invisible part a body can't pass (ShoulderCam's corner-peek
--     rule, 4 Dec). glass, bodies and what they carry, loose bits (unanchored), truss lattices and CamPass parts don't
--     count
-- seen() asks from the camera AND, when the camera sits back from the head (third person), from the head too, so a
-- shoulder camera round a corner never finds someone the head can't see
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Solid = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("Solid")) :: any

local me = Players.LocalPlayer
local SL = {}

local view = RaycastParams.new()
view.FilterType = Enum.RaycastFilterType.Exclude
view.RespectCanCollide = false
view.IgnoreWater = true

local function hidesView(p: BasePart): boolean
	if p:HasTag("CamPass") or p:IsA("TrussPart") then return false end
	local m = p:FindFirstAncestorOfClass("Model")
	if m and m:FindFirstChildOfClass("Humanoid") then return false end
	if p.Transparency < 0.25 then return p.Anchored end
	return p.CanCollide and p.Transparency >= 0.95 and p.Material ~= Enum.Material.Glass
end

-- a clear line from eye to at (a point on target, which never blocks its own line)
function SL.clear(eye: Vector3, at: Vector3, target: Instance?): boolean
	local to = at - eye
	local d = to.Magnitude
	if d < 0.05 then return true end
	local hit = Solid.ray(eye, to)
	if hit and hit.Distance < d - 0.3 then
		local m = hit.Instance:FindFirstAncestorOfClass("Model")
		if not (m and m:FindFirstChildOfClass("Humanoid")) then return false end
	end
	local list: { Instance } = { workspace.CurrentCamera :: Instance }
	if me.Character then table.insert(list, me.Character) end
	if target then table.insert(list, target) end
	view.FilterDescendantsInstances = list
	for _ = 1, 8 do
		local r = workspace:Raycast(eye, to, view)
		if not r or r.Distance >= d - 0.3 then return true end
		local p = r.Instance
		if p:IsA("BasePart") and not hidesView(p) then view:AddToFilter(p) else return false end
	end
	return false -- (eight see-through things in a row: call it hidden)
end

-- the point in sight of you: from the camera, and from your head when the camera sits back from it
function SL.seen(at: Vector3, target: Instance?): boolean
	local cam = workspace.CurrentCamera
	if not cam then return false end
	local eye = cam.CFrame.Position
	if not SL.clear(eye, at, target) then return false end
	local ch = me.Character
	local head = ch and ch:FindFirstChild("Head") :: BasePart?
	if head and (head.Position - eye).Magnitude > 2 then
		return SL.clear(head.Position, at, target)
	end
	return true
end

return SL
