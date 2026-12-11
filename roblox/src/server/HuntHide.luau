--!strict
-- HOUSE HUNT's hiding spots (3 Dec 2026, the owner: "hiding INSIDE drawers, fridges, closets etc. You clip in and it
-- hides you, but you can still be shot"). Wires every Hunt.Hides part that studio-tools/HuntBuild made (the house and
-- each round's copy of it, through HuntProps.wire):
--   a spot   an invisible box (Kind "hide") the size of a piece's inside: the fridge, the chest freezer, the toy
--            chests, the dryer's drum, the oven, the closets under the stair and by the front door. Its +z is the
--            piece's front; ObjectValues "Door" under it are the piece's doors and lids (hinged models: their Open
--            attribute swings them; the house's doors: HuntProps sets Open on them too); Pose "stand" | "lie" | "auto"
--   HIDE (R, pad Y: F is the doors' own OPEN on the same pieces) puts a hider in: scaled to fit and posed inside
--            (standing, or lying along the box), held still, body collisions off, the doors shut behind them, their
--            name and title hidden. The client (HuntHide.client) looks out from the spot's front (player attribute
--            HuntHide: the peek frame)
--   still shootable: while someone is in, the piece's own boxes over the spot stop catching shots (CanQuery off), so a
--            shot into the fridge hits the body inside it; any damage throws them out, ragdolled
--   checking: a door of the piece opened by anyone else shows them: thrown out
--   leaving: jump, or HIDE again; a short wait before hiding again; a recorded rustle in and out, heard nearby only
-- Not for the hunter, nor holding the ball, nor in a prop disguise, nor ragdolled; the lobby can try them (no damage)
--   HuntHide.wire(model)     once per model (HuntProps.wire calls it)
--   HuntHide.handle(p, op)   the client's "hideexit"
--   HuntHide.test(p, i)      (Studio) hide p in spot i of the house's list (nil: out); HuntHide.list() the spots
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
local Fight = require(script.Parent:WaitForChild("Fight")) :: any
local HIDE = HC.HIDE or {}

local HuntHide = {}
local Sounds = ReplicatedStorage:FindFirstChild("JankfireSounds")
local function sfx(name: string, at: BasePart, vol: number)
	local s = Sounds and Sounds:FindFirstChild(name)
	if not (s and s:IsA("Sound")) then return end
	local c = s:Clone()
	c.RollOffMode = Enum.RollOffMode.InverseTapered; c.RollOffMinDistance = 6; c.RollOffMaxDistance = HIDE.hear or 40
	c.Volume = vol
	c.Parent = at
	c:Play()
	task.delay(math.max(2, c.TimeLength + 0.5), function() c:Destroy() end)
end

type Spot = { part: BasePart, doors: { Model }, who: Player?, pr: ProximityPrompt, quiet: { [BasePart]: boolean },
	scale: number, saved: { [BasePart]: boolean }, shown: { [Instance]: boolean }, dist: Enum.HumanoidDisplayDistanceType?,
	moving: number, ch: Model?, role: any }
local spots: { Spot } = {}
local inSpot: { [Player]: Spot } = {}
local nextT: { [Player]: number } = {}

local function rootOf(p: Player): BasePart?
	local ch = p.Character
	return ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
end

-- may p hide now? (alive, a hider or in the lobby, not busy with anything else)
local function free(p: Player): (boolean, string)
	local ch = p.Character
	local hum = ch and ch:FindFirstChildOfClass("Humanoid")
	if not hum or hum.Health <= 0 then return false, "dead" end
	if p:GetAttribute("HuntRole") == "gunman" then return false, "the hunter" end
	if p:GetAttribute("HuntIntro") or p:GetAttribute("HuntOutro") then return false, "in a film" end
	if p:GetAttribute("HuntFun") or p:GetAttribute("HuntRag") or p:GetAttribute("HuntBallHeld") or p:GetAttribute("HuntProp") then
		return false, "busy"
	end
	if hum.SeatPart then return false, "sitting" end
	if (nextT[p] or 0) > os.clock() then return false, "too soon" end
	return true, "ok"
end

-- a door of the spot's piece open (true) or shut (false), marked as ours so the spot doesn't take it for a seeker
local function doors(s: Spot, v: boolean)
	s.moving = os.clock() + 0.9
	for _, m in s.doors do if m.Parent then m:SetAttribute("Open", v) end end
end

-- the piece's own boxes over the spot: they stop catching shots while someone is in (and back after)
local function quiet(s: Spot, on: boolean)
	if on then
		local q = OverlapParams.new()
		q.FilterType = Enum.RaycastFilterType.Exclude
		local ex: { Instance } = {}
		for _, pl in Players:GetPlayers() do if pl.Character then table.insert(ex, pl.Character) end end
		q.FilterDescendantsInstances = ex
		local inner = s.part.Size - Vector3.new(0.3, 0.3, 0.3)
		for _, b in workspace:GetPartBoundsInBox(s.part.CFrame, inner:Max(Vector3.new(0.2, 0.2, 0.2)), q) do
			if b.CanQuery and b ~= s.part then s.quiet[b] = true; b.CanQuery = false end
		end
		for _, m in s.doors do
			for _, b in m:GetDescendants() do
				if b:IsA("BasePart") and b.CanQuery then s.quiet[b] = true; b.CanQuery = false end
			end
		end
	else
		for b in s.quiet do if b.Parent then b.CanQuery = true end end
		table.clear(s.quiet)
	end
end

-- the body's size at the scale it has now, in the root's frame (width, height, depth): its own limbs only (the
-- character's direct parts), not hats, tools or a pet (Studio 3 Dec: with them the freezer squeezed a body to 0.4 and it
-- still stuck out of the lid)
local function extents(ch: Model): Vector3
	local root = ch:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then local _, size = ch:GetBoundingBox(); return size end
	local f = root.CFrame
	local lo, hi = Vector3.new(math.huge, math.huge, math.huge), Vector3.new(-math.huge, -math.huge, -math.huge)
	for _, d in ch:GetChildren() do
		if d:IsA("BasePart") and d ~= root then
			local h = d.Size / 2
			for _, sx in { -1, 1 } do for _, sy in { -1, 1 } do for _, sz in { -1, 1 } do
				local c = f:PointToObjectSpace(d.CFrame * Vector3.new(sx * h.X, sy * h.Y, sz * h.Z))
				lo = lo:Min(c); hi = hi:Max(c)
			end end end
		end
	end
	if lo.X == math.huge then return root.Size end
	return hi - lo
end

-- where the body goes: (its frame, the scale) for a spot and pose
local function fit(s: Spot, ch: Model): (CFrame, number, string)
	local box = s.part.Size
	local e = extents(ch)
	local pad = 0.12
	local up = math.min((box.Y - pad) / e.Y, (box.X - pad) / e.X, (box.Z - pad) / e.Z)
	local long = math.max(box.X, box.Z)
	local short = math.min(box.X, box.Z)
	local flat = math.min((long - pad) / e.Y, (short - pad) / e.X, (box.Y - pad) / e.Z)
	local pose = tostring(s.part:GetAttribute("Pose") or "auto")
	if pose == "auto" then pose = if up < 0.9 and flat > up * 1.15 then "lie" else "stand" end
	local k = math.min(1, tonumber(s.part:GetAttribute("Scale")) or 1, if pose == "lie" then flat else up)
	local c = s.part.CFrame
	if pose == "lie" then
		-- on the back along the box's long side, head toward its +x or +z end, face up
		local along = if box.X >= box.Z then c.RightVector else -c.LookVector
		local back = Vector3.new(0, -1, 0)
		return CFrame.fromMatrix(c.Position, along:Cross(back), along, back), k, pose
	end
	-- standing, facing out of the piece's front (+z)
	local front = -c.LookVector
	return CFrame.lookAt(c.Position, c.Position + front), k, pose
end

-- out in front of the piece, on its floor, facing away from it
local function outFront(p: Player, s: Spot)
	local ch = p.Character
	local r = rootOf(p)
	local hum = ch and ch:FindFirstChildOfClass("Humanoid")
	if not (ch and r and hum) then return end
	local c = s.part.CFrame
	local front = -c.LookVector
	local floorY = c.Position.Y - s.part.Size.Y / 2
	local at = c.Position + front * (s.part.Size.Z / 2 + (HIDE.out or 2.8))
	local y = floorY + hum.HipHeight + r.Size.Y / 2 + 0.1
	p:SetAttribute("TeleportT", os.clock())
	ch:PivotTo(CFrame.lookAt(Vector3.new(at.X, y, at.Z), Vector3.new(at.X + front.X, y, at.Z + front.Z)))
end

-- rag: thrown out ragdolled (a hit, a seeker); stay: the body's gone or moved on (a round took it): put back, not moved;
-- found: a seeker opened the door (it stays as they left it)
local function leave(s: Spot, rag: boolean?, stay: boolean?, found: boolean?)
	local p = s.who
	if not p then return end
	local body = s.ch
	s.who = nil; s.ch = nil
	inSpot[p] = nil
	nextT[p] = os.clock() + (HIDE.again or 2.5)
	quiet(s, false)
	s.part:SetAttribute("Occupant", nil)
	s.pr.Enabled = true
	p:SetAttribute("HuntHide", nil); p:SetAttribute("HuntHiding", nil)
	local ch = body
	if ch and ch.Parent then
		local r = ch:FindFirstChild("HumanoidRootPart") :: BasePart?
		pcall(function() (ch :: Model):ScaleTo(s.scale) end)
		for bp, cc in s.saved do if bp.Parent then bp.CanCollide = cc end end
		for g, on in s.shown do if g.Parent then (g :: any).Enabled = on end end
		local hum = ch:FindFirstChildOfClass("Humanoid")
		if hum then
			hum.PlatformStand = false
			if s.dist then hum.DisplayDistanceType = s.dist end
		end
		if r then r.Anchored = false end
		if p.Character == ch and not stay then outFront(p, s) end
		if rag and not stay then
			local ok, HR = pcall(require, script.Parent:WaitForChild("HuntRagdoll"))
			local f = Fight.byPlayer[p]
			if ok and f then
				local front = -s.part.CFrame.LookVector
				pcall((HR :: any).down, f, front * 22 + Vector3.new(0, 14, 0), 1.6, 0.9)
			end
		end
	end
	table.clear(s.saved); table.clear(s.shown); s.dist = nil
	-- the doors open to let them out, and shut again after
	if not found then
		doors(s, true)
		task.delay(1.2, function() if not s.who then doors(s, false) end end)
	end
	sfx(HIDE.rustle or "hunt_cloth", s.part, 0.7)
end

local function enter(s: Spot, p: Player): string
	if s.who then return "taken" end
	local ok, why = free(p)
	if not ok then return why end
	if inSpot[p] then return "already hiding" end
	local ch = p.Character :: Model
	local r = rootOf(p)
	local hum = ch and ch:FindFirstChildOfClass("Humanoid")
	if not (ch and r and hum) then return "no body" end
	if (r.Position - s.part.Position).Magnitude > (HIDE.reach or 12) then return "too far" end
	s.who = p; s.ch = ch; s.role = p:GetAttribute("HuntRole")
	inSpot[p] = s
	s.pr.Enabled = false
	s.part:SetAttribute("Occupant", p.UserId)
	p:SetAttribute("HuntHiding", true)
	s.scale = (ch :: any):GetScale()
	for _, d in ch:GetDescendants() do
		if d:IsA("BasePart") then s.saved[d] = d.CanCollide; d.CanCollide = false
		elseif d:IsA("BillboardGui") then s.shown[d] = d.Enabled; d.Enabled = false end
	end
	s.dist = hum.DisplayDistanceType
	hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	hum.PlatformStand = true
	r.Anchored = true
	local at, k, pose = fit(s, ch)
	pcall(function() ch:ScaleTo(s.scale * k) end)
	p:SetAttribute("TeleportT", os.clock())
	ch:PivotTo(at)
	-- sit it on the spot's floor (the limbs' lowest point just above it), centred in the box
	local lo, hi = Vector3.new(math.huge, math.huge, math.huge), Vector3.new(-math.huge, -math.huge, -math.huge)
	for _, d in ch:GetChildren() do
		if d:IsA("BasePart") and d ~= r then
			local hh = d.Size / 2
			for _, sx in { -1, 1 } do for _, sy in { -1, 1 } do for _, sz in { -1, 1 } do
				local w = d.CFrame * Vector3.new(sx * hh.X, sy * hh.Y, sz * hh.Z)
				lo = lo:Min(w); hi = hi:Max(w)
			end end end
		end
	end
	if lo.X == math.huge then lo, hi = r.Position, r.Position end
	local mid = (lo + hi) / 2
	local floorY = s.part.Position.Y - s.part.Size.Y / 2
	local c = s.part.Position
	ch:PivotTo(ch:GetPivot() + Vector3.new(c.X - mid.X, floorY + 0.06 - lo.Y, c.Z - mid.Z))
	quiet(s, true)
	-- the look out: the piece's front face, two thirds up, facing out (the client turns it a little with the mouse)
	local front = -s.part.CFrame.LookVector
	local eye = c + front * (s.part.Size.Z / 2 + 0.35) + Vector3.new(0, s.part.Size.Y * 0.18, 0)
	local pk = s.part:GetAttribute("Peek") -- (a piece's own gap, from its data: the look-out exactly there)
	if typeof(pk) == "Vector3" then eye = pk end
	p:SetAttribute("HuntHide", CFrame.lookAt(eye, eye + front))
	-- in: the doors open, then shut behind you
	doors(s, true)
	task.delay(0.45, function() if s.who == p then doors(s, false) end end)
	sfx(HIDE.rustle or "hunt_cloth", s.part, 0.8)
	return ("hid in %s (%s, %.2f)"):format(tostring(s.part:GetAttribute("Piece") or s.part.Name), pose, k)
end

local function setup(part: BasePart)
	local pr = Instance.new("ProximityPrompt")
	pr.ActionText = "HIDE"; pr.ObjectText = ""
	pr.KeyboardKeyCode = Enum.KeyCode.R; pr.GamepadKeyCode = Enum.KeyCode.ButtonY
	pr.HoldDuration = HIDE.hold or 0.25; pr.MaxActivationDistance = HIDE.prompt or 7; pr.RequiresLineOfSight = false
	pr.Exclusivity = Enum.ProximityPromptExclusivity.AlwaysShow; pr.UIOffset = Vector2.new(0, 64)
	pr:SetAttribute("HuntWired", true) -- (10 Dec: a round's copy strips these before it's wired: HuntProps.wire)
	pr.Parent = part
	local s: Spot = { part = part, doors = {}, who = nil, pr = pr, quiet = {}, scale = 1, saved = {}, shown = {}, dist = nil, moving = 0 }
	for _, v in part:GetChildren() do
		if v:IsA("ObjectValue") and v.Name == "Door" and v.Value and v.Value:IsA("Model") then table.insert(s.doors, v.Value :: Model) end
	end
	-- a seeker opening one of the piece's doors finds whoever is in it
	for _, m in s.doors do
		m:GetAttributeChangedSignal("Open"):Connect(function()
			if m:GetAttribute("Open") == true and s.who and os.clock() > s.moving then leave(s, true, false, true) end
		end)
	end
	pr.Triggered:Connect(function(p: Player)
		if s.who == p then leave(s) else enter(s, p) end
	end)
	table.insert(spots, s)
end

local wired: { [Instance]: boolean } = {}
function HuntHide.wire(model: Instance): number
	for i = #spots, 1, -1 do
		local s = spots[i]
		if not s.part:IsDescendantOf(workspace) then
			if s.who then leave(s, false, true) end
			table.remove(spots, i)
		end
	end
	for f in wired do if not f:IsDescendantOf(workspace) then wired[f] = nil end end
	local hf = model:FindFirstChild("Hunt")
	local folder = hf and hf:FindFirstChild("Hides")
	if not folder or wired[folder] then return 0 end
	wired[folder] = true
	local n = 0
	for _, part in folder:GetChildren() do
		if part:IsA("BasePart") and part:GetAttribute("Kind") == "hide" then setup(part); n += 1 end
	end
	return n
end

function HuntHide.handle(p: Player, op: string): boolean
	if op ~= "hideexit" then return false end
	local s = inSpot[p]
	if s then leave(s) end
	return true
end

function HuntHide.list(): { string }
	local out = {}
	for i, s in spots do
		table.insert(out, ("%d %s %s%s"):format(i, tostring(s.part:GetAttribute("Piece") or s.part.Name), s.part:GetFullName(),
			if s.who then " (" .. s.who.Name .. ")" else ""))
	end
	return out
end
function HuntHide.test(p: Player, i: number?): string
	if not i then
		local s = inSpot[p]
		if s then leave(s); return "out" end
		return "not hiding"
	end
	local s = spots[i]
	if not s then return "no spot " .. tostring(i) end
	local ch = p.Character
	if ch then
		-- stand in front of it first (the reach check)
		local c = s.part.CFrame
		p:SetAttribute("TeleportT", os.clock())
		ch:PivotTo(CFrame.new(c.Position + -c.LookVector * (s.part.Size.Z / 2 + 3)))
	end
	nextT[p] = 0
	return enter(s, p)
end

-- any damage throws them out; so does the hunt's start for the lobby's tries (HuntRole set), leaving or dying
Fight.onHurt(function(v: any)
	if v and v.kind == "player" then
		local s = inSpot[v.ref :: Player]
		if s then leave(s, true) end
	end
end)
task.spawn(function()
	while true do
		task.wait(0.5)
		for p, s in inSpot do
			local ch = p.Character
			local hum = ch and ch:FindFirstChildOfClass("Humanoid")
			if not p.Parent or ch ~= s.ch or not hum or hum.Health <= 0 or not s.part:IsDescendantOf(workspace)
				or p:GetAttribute("HuntRole") ~= s.role then
				leave(s, false, true) -- (a new body, a round's start: put back where it is)
			end
		end
	end
end)
Players.PlayerRemoving:Connect(function(p)
	local s = inSpot[p]; if s then leave(s, false, true) end
	nextT[p] = nil
end)

return HuntHide
