--!strict
-- the hub's laser doors. walk into the red grid in the hub's west wall (the Lanes' fire exit) and you're in the training
-- ground (a big hall well away from the hub: Hub.TrainingGround, its zone Hub.TrainingZone, spawns Hub.TrainSpawns,
-- dummies Hub.DummySpots); its own grid takes you back to the hub (Hub.Doors.HubArrive). the move is the server's: it stamps the player's
-- TeleportT attribute first so Main's teleport check starts afresh instead of putting them back, then moves the body.
-- 1.5 s between hops per player so nobody bounces; not while in a match.
-- there is also a secret: the bullseye of the hall's middle wall target (Doors.ToPlayground, a small box 14 studs up:
-- grapple it) drops you in the PLAYGROUND, a block course in the open air far away. its own grid brings you back, and
-- anyone who falls off its blocks is put back on its start (no death, no smog).
-- any other part in Hub.Doors with the attribute Land is a door too: Land names the marker folder in Hub.Doors you
-- arrive on ("@TrainSpawns" = the training ground's spawns), Say is the callout. the hub's own training door is one of
-- these (Doors.LanesToTraining, made by the hub's builder); the old round hub's was the fixed ToTraining route below.
-- NeedKey (optional) names a player attribute that must be true for the door to take you: the gold dummies' door
-- (Doors.EggPortal, NeedKey "LotKey": only players who have found them; TrainingLot builds it, TheLot gives the key)
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CalloutR = ReplicatedStorage:WaitForChild("JankfireRemotes"):WaitForChild("Callout") :: RemoteEvent
local hub = workspace:WaitForChild("Map"):WaitForChild("Hub")
local doors = hub:WaitForChild("Doors")

local last: { [Player]: number } = {}
-- (20 Nov 2026, the hubs' markers note: HUB-MARKERS.md) training's way back lands you in YOUR hub (HubTravel: the hub
-- you came from, its HubArrive), falling back to Doors.HubArrive
local HubTravel: any = nil
do
	local m = script.Parent:WaitForChild("HubTravel", 10)
	if m then local ok, t = pcall(require, m); if ok then HubTravel = t end end
end
local function hubArrive(p: Player): BasePart?
	if not HubTravel then return nil end
	local ok, a = pcall(HubTravel.arrive, p)
	return if ok and typeof(a) == "Instance" and a:IsA("BasePart") then a else nil
end

-- a trigger box in Hub.Doors -> the markers you land on, and what your screen says
local ROUTES: { { trigger: string, land: () -> Instance?, text: string } } = {
	{ trigger = "ToTraining", land = function() return hub:FindFirstChild("TrainSpawns") end, text = "TRAINING GROUND" },
	{ trigger = "ToHub", land = function() return doors:FindFirstChild("HubArrive") end, text = "BACK TO THE HUB" },
	{ trigger = "ToPlayground", land = function() return doors:FindFirstChild("PlaygroundArrive") end, text = "YOU FOUND THE PLAYGROUND" },
	{ trigger = "FromPlayground", land = function() return doors:FindFirstChild("TrainingArrive") end, text = "BACK TO TRAINING" },
}

local function inside(part: BasePart, pos: Vector3): boolean
	local rel = part.CFrame:PointToObjectSpace(pos)
	local h = part.Size / 2
	return math.abs(rel.X) <= h.X and math.abs(rel.Y) <= h.Y and math.abs(rel.Z) <= h.Z
end

-- (4 Dec 2026, main: "Real players sprint, slide, dash and grapple through doorways much faster than a walk"): the doors
-- are looked at every 0.1 s, and a trigger 4 deep is crossed between two looks by anyone faster than about 40 studs/s
-- (a sprint is 43.5, a slide up to 60, the grapple's pull 126). so each look tests the whole path the root took since
-- the last look against the box (the slab test), not just where it is now. a jump of more than JUMP studs in one look,
-- or a new TeleportT stamp (a hop, a respawn, a match), is a teleport, not a path: only where it landed counts
local JUMP = 60
local function crosses(part: BasePart, a: Vector3, b: Vector3): boolean
	local cf, h = part.CFrame, part.Size / 2
	local la, lb = cf:PointToObjectSpace(a), cf:PointToObjectSpace(b)
	local d = lb - la
	local t0, t1 = 0, 1
	for _, k in { "X", "Y", "Z" } do
		local s0, e, hh = (la :: any)[k], (d :: any)[k], (h :: any)[k]
		if math.abs(e) < 1e-9 then
			if math.abs(s0) > hh then return false end
		else
			local u0, u1 = (-hh - s0) / e, (hh - s0) / e
			if u0 > u1 then u0, u1 = u1, u0 end
			if u0 > t0 then t0 = u0 end
			if u1 < t1 then t1 = u1 end
			if t0 > t1 then return false end
		end
	end
	return true
end
local prev: { [Player]: { pos: Vector3, tt: any, root: BasePart } } = {}

local function pick(folder: Instance?): BasePart?
	if not folder then return nil end
	local list = {}
	for _, c in folder:GetChildren() do if c:IsA("BasePart") then table.insert(list, c) end end
	return if #list > 0 then list[math.random(#list)] else nil
end

local function hop(p: Player, ch: Model, root: BasePart, to: BasePart, text: string)
	last[p] = os.clock()
	prev[p] = nil -- (the next look starts from where they land)
	p:SetAttribute("TeleportT", os.clock()) -- (Main: reset the teleport check)
	root.AssemblyLinearVelocity = Vector3.zero
	local at = to.Position + Vector3.new(0, 3, 0)
	local look = Vector3.new(to.CFrame.LookVector.X, 0, to.CFrame.LookVector.Z)
	ch:PivotTo(CFrame.lookAt(at, at + (if look.Magnitude > 0.01 then look.Unit else Vector3.zAxis)))
	CalloutR:FireClient(p, text, 1.2)
end

local acc = 0
RunService.Heartbeat:Connect(function(dt: number)
	acc += dt
	if acc < 0.1 then return end
	acc = 0
	local now = os.clock()
	local pz = hub:FindFirstChild("PlaygroundZone") :: BasePart?
	local fallY = pz and pz:GetAttribute("FallY")
	for _, p in Players:GetPlayers() do
		if p:GetAttribute("Team") ~= nil then continue end
		local ch = p.Character
		local hum = ch and ch:FindFirstChildOfClass("Humanoid")
		local root = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not ch or not hum or not root or hum.Health <= 0 then prev[p] = nil; continue end
		-- the path since the last look (or only this point, after a teleport)
		local cur, tt = root.Position, p:GetAttribute("TeleportT")
		local pv = prev[p]
		local from = if pv and pv.root == root and pv.tt == tt and (cur - pv.pos).Magnitude <= JUMP then pv.pos else nil -- (a new body: a respawn)
		prev[p] = { pos = cur, tt = tt, root = root }
		local function through(t: BasePart): boolean
			if from then return crosses(t, from, cur) end
			return inside(t, cur)
		end
		-- fell off the playground's blocks: back on its start (this doesn't wait for the hop cooldown)
		if pz and type(fallY) == "number" and root.Position.Y < fallY and now - (last[p] or 0) > 0.3 then
			local rel = pz.CFrame:PointToObjectSpace(root.Position)
			if math.abs(rel.X) <= pz.Size.X / 2 and math.abs(rel.Z) <= pz.Size.Z / 2 and rel.Y > -pz.Size.Y / 2 - 60 then
				local s = pick(doors:FindFirstChild("PlaygroundArrive"))
				if s then hop(p, ch, root, s, "BACK TO THE START") end
				continue
			end
		end
		if now - (last[p] or 0) < 1.5 then continue end
		local went = false
		for _, r in ROUTES do
			local t = doors:FindFirstChild(r.trigger)
			if t and t:IsA("BasePart") and through(t) then
				local s = if r.trigger == "ToHub" then (hubArrive(p) or pick(r.land())) else pick(r.land())
				if s then hop(p, ch, root, s, r.text) end
				went = true
				break
			end
		end
		if went then continue end
		for _, t in doors:GetChildren() do
			local land = t:GetAttribute("Land")
			local need = t:GetAttribute("NeedKey")
			if type(need) == "string" and p:GetAttribute(need) ~= true then continue end
			if type(land) == "string" and t:IsA("BasePart") and through(t) then
				local folder = if land == "@TrainSpawns" then hub:FindFirstChild("TrainSpawns") else doors:FindFirstChild(land)
				local s = pick(folder)
				local say = t:GetAttribute("Say")
				if s then hop(p, ch, root, s, if type(say) == "string" then say else "") end
				break
			end
		end
	end
end)

Players.PlayerRemoving:Connect(function(p: Player) last[p] = nil; prev[p] = nil end)
