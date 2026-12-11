--!strict
-- HOLLOWFRAME lab (Studio, Edit only; roblox/docs/HOLLOWFRAME.md): display machines for photos, the exploded and socket
-- views, and the clearance sweep through R15 clips. Everything it makes goes in workspace.HollowLab; L.clear() removes it.
--   local L = require(game.ServerStorage.PolishBackup.HollowLab)
--   L.show(build, cf, opts)            an anchored machine (opts.paint, opts.sockets = neon dots on every socket and
--                                      mount, opts.explode = k studs per stud of distance from the core)
--   L.sweep(build, ids, step)          steps each clip in Edit and returns the worst segment overlaps it finds
--   L.clear()
local RS = game:GetService("ReplicatedStorage")
-- (fresh copies of the shared modules each time the lab is required from a clone: the command bar caches requires,
-- so an edited HollowParts would otherwise stay stale until Studio restarts)
local Shared = Instance.new("Folder")
for _, n in { "HollowConfig", "HollowRig", "HollowParts", "HollowStats", "HollowPose" } do
	RS:WaitForChild("Jankfire"):WaitForChild(n):Clone().Parent = Shared
end
local HC = require(Shared:WaitForChild("HollowConfig")) :: any
local Rig = require(Shared:WaitForChild("HollowRig")) :: any
local Parts = require(Shared:WaitForChild("HollowParts")) :: any
local Stats = require(Shared:WaitForChild("HollowStats")) :: any
local Pose = require(Shared:WaitForChild("HollowPose")) :: any

local L = {}

function L.folder(): Folder
	local f = workspace:FindFirstChild("HollowLab") :: Folder?
	if not f then
		local nf = Instance.new("Folder")
		nf.Name = "HollowLab"
		nf.Parent = workspace
		f = nf
	end
	return f :: Folder
end

function L.clear()
	local f = workspace:FindFirstChild("HollowLab")
	if f then f:Destroy() end
end

function L.build(build: { [string]: string }, opts: any?): (Model, any)
	local o = opts or {}
	local m, info = Rig.assemble(build, { parts = Parts, paint = o.paint or HC.DEFAULT_PAINT, anchored = o.anchored ~= false, name = o.name, live = false })
	return m, info
end

local function dot(parent: Instance, at: Vector3, color: Color3, size: number)
	local p = Instance.new("Part")
	p.Shape = Enum.PartType.Ball
	p.Size = Vector3.one * size
	p.Material = Enum.Material.Neon
	p.Color = color
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CFrame = CFrame.new(at)
	p.Parent = parent
end

function L.show(build: { [string]: string }, cf: CFrame, opts: any?): (Model, any)
	local o = opts or {}
	local m, info = L.build(build, o)
	m:PivotTo(cf * CFrame.new(0, info.standH, 0))
	if o.explode and o.explode > 0 then
		-- push every segment (and its shells) out from the core's centre
		local core = m:FindFirstChild("UpperTorso") :: BasePart?
		local c = if core then core.Position else m:GetPivot().Position
		for _, s in m:GetChildren() do
			if s:IsA("BasePart") and s:GetAttribute("Seg") then
				local off = (s.Position - c) * o.explode
				for _, d in s:GetDescendants() do if d:IsA("BasePart") then d.CFrame += off end end
				s.CFrame += off
			end
		end
	end
	if o.sockets then
		local dots = Instance.new("Folder")
		dots.Name = "Sockets"
		for _, a in m:GetDescendants() do
			if a:IsA("Attachment") and a.Parent and a.Parent:IsA("BasePart") and (a.Parent :: BasePart):GetAttribute("Seg") then
				if a.Name == "Mount" then
					dot(dots, a.WorldPosition, Color3.fromRGB(80, 200, 255), 0.7)
				elseif string.find(a.Name, "Socket") or a.Name == "Shoulder_L" or a.Name == "Shoulder_R" or a.Name == "Hip_L" or a.Name == "Hip_R"
					or a.Name == "BackMount" or a.Name == "WeaponMount" then
					dot(dots, a.WorldPosition, Color3.fromRGB(255, 150, 40), 1.0)
				end
			end
		end
		dots.Parent = m
	end
	m.Parent = L.folder()
	return m, info
end

-- step R15 clips on an Edit-mode machine and record the deepest segment overlaps (joint neighbours skipped). the root
-- stays anchored, everything else hangs on its Motor6Ds, like the animation editor's rigs. aims: points (model space,
-- from the root) the game's system motion aims at over the clip (HollowPose.apply: waist twist, arms up), each tested
-- at every sample; none = the raw clip. lean: a root-local velocity for the boost lean
function L.sweep(build: { [string]: string }, ids: { [string]: number }, step: number?, tol: number?, aims: { Vector3 }?, lean: Vector3?): { [string]: any }
	local m, info = L.build(build, { anchored = false })
	m:PivotTo(CFrame.new(HC.ORIGIN + Vector3.new(0, 200 + info.standH, 0)))
	local root = m.PrimaryPart :: BasePart
	root.Anchored = true
	m.Parent = L.folder()
	local animator = (m:FindFirstChild("AnimationController") :: any):FindFirstChildOfClass("Animator") :: Animator
	local out: { [string]: any } = {}
	for name, id in ids do
		local a = Instance.new("Animation")
		a.AnimationId = "rbxassetid://" .. tostring(id)
		local ok, track = pcall(function() return animator:LoadAnimation(a) end)
		if not ok or not track then out[name] = { err = tostring(track) }; continue end
		local t0 = os.clock()
		while (track :: AnimationTrack).Length <= 0 and os.clock() - t0 < 4 do task.wait(0.1) end
		local len = (track :: AnimationTrack).Length
		if len <= 0 then out[name] = { err = "no length (not loaded)" }; continue end
		track:Play(0)
		local worst: { [string]: number } = {}
		local samples = 0
		local t = 0
		while t <= len do
			animator:StepAnimations(step or 0.05)
			t += step or 0.05
			samples += 1
			local function record(cfs: { [string]: CFrame }?)
				for _, c in Rig.clearance(m, tol or 0.25, cfs) do
					local key = c[1] .. " x " .. c[2]
					worst[key] = math.max(worst[key] or 0, c[3])
				end
			end
			if aims and #aims > 0 then
				local J = Pose.joints(m)
				local base: { [string]: CFrame } = {}
				for n, j in J do base[n] = j.Transform end
				for _, at in aims do
					for n, j in J do j.Transform = base[n] end
					Pose.apply(J, root.CFrame, root.CFrame:PointToWorldSpace(at), { lean = lean })
					record(Pose.fk(m, root.CFrame))
				end
			else
				record(nil)
			end
		end
		track:Stop(0)
		animator:StepAnimations(0)
		out[name] = { len = len, samples = samples, worst = worst }
	end
	m:Destroy()
	return out
end

-- the stats and the validator's verdict for a build, as one line
function L.verdict(build: { [string]: string }): string
	local m = L.build(build, { anchored = true })
	local v = Stats.validate(build, Parts, Pose.ready(m, 0.25))
	m:Destroy()
	local s = v.stats
	return ("%s | AP %d WT %d/%d EN %d/%d walk %.0f boost %.0f qb %.0f turn %.0f%s"):format(
		if v.ok then "OK" else "REJECT", s.ap, s.carried, s.load, s.enLoad, s.enOutput, s.walk, s.boost, s.qb, s.turn,
		if v.ok then "" else " | " .. table.concat(v.problems, "; "))
end

return L
