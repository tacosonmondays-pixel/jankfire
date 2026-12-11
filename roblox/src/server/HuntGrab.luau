--!strict
-- HOUSE HUNT's stealth grab (10 Dec 2026, the owner: "Allow other players to shelter grab you, they have to button
-- mash to get out, stealth grab has a long cooldown for survivors"; HuntConfig.GRAB has the numbers):
--   ("grab", look) from a survivor in the hunt: the nearest round member in front of you, within reach, with their back
--     to you, is held: stood in front of you facing your way, its root anchored and kept there as you go (the server
--     moves it; your own screen draws it with you, HuntGrab.client), stunned (StunUntil: no moving, no shooting, no moves). You walk slower (the attribute HuntHolding: client
--     HuntWounds). The same key again lets go. Nobody in reach from behind: a miss (a short cooldown)
--   ("mash") from the one held: a press towards breaking free; GRAB.need of them and you're out, the grabber stunned a
--     moment and you a step away. It ends on its own after GRAB.hold s, if either of you dies or goes down, or the round
--     ends
--   the screens: ("grab", grabber, heldModel, on, why) to everyone (why = "miss" / "drop" / "broke" / "time" / "lost");
--   the held player's attribute HuntHeld (the grabber's name) and HuntMash (0..1 of the way out); the grabber's
--   HuntHolding and HuntGrabCd (the server time the grab is back)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local PhysicsService = game:GetService("PhysicsService")

local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
local Fight = require(script.Parent:WaitForChild("Fight")) :: any
local HuntRound = require(script.Parent:WaitForChild("HuntRound")) :: any
local HuntRagdoll = require(script.Parent:WaitForChild("HuntRagdoll")) :: any
local Remote = ReplicatedStorage:WaitForChild("JankfireRemotes"):WaitForChild("Hunt") :: RemoteEvent

local G = HC.GRAB or {}
local HuntGrab = {}

type Hold = { by: Player, f: any, model: Model, tp: Player?, root: BasePart, wasAnchored: boolean, untilT: number,
	mash: number, lastMash: number, anim: AnimationTrack?, saved: { [BasePart]: string } }
local holds: { [Player]: Hold } = {}
local heldF: { [any]: Player } = {}
local nextGrab: { [Player]: number } = {}

local function serverNow(): number return workspace:GetServerTimeNow() end
local function rootOf(p: Player): (BasePart?, Humanoid?)
	local ch = p.Character
	local hum = ch and ch:FindFirstChildOfClass("Humanoid")
	local r = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not (r and hum) or hum.Health <= 0 then return nil, nil end
	return r, hum
end
local function setStun(model: Model, tp: Player?, untilT: number)
	if tp then tp:SetAttribute("StunUntil", untilT) end
	local hum = model:FindFirstChildOfClass("Humanoid")
	if hum then hum:SetAttribute("StunUntil", untilT) end
	if not tp then model:SetAttribute("StunUntil", untilT) end
end

-- (10 Dec, the Studio test: welded to you, the held body (its joints physics-driven, its own owner) pulled the pair
-- off across the lawn on its own once you walked, weightless or not. So it isn't joined to you at all: its root is
-- anchored and set in front of you every step, and while held it touches nothing (the HuntHeld collision group
-- collides with no group: no walls or steps caught on it); its own group back on release)
local GHOST = "HuntHeld"
local function ghostGroup()
	pcall(function()
		if not PhysicsService:IsCollisionGroupRegistered(GHOST) then PhysicsService:RegisterCollisionGroup(GHOST) end
		for _, cg in PhysicsService:GetRegisteredCollisionGroups() do PhysicsService:CollisionGroupSetCollidable(GHOST, cg.name, false) end
	end)
end
local function ghost(model: Model): { [BasePart]: string }
	ghostGroup()
	local saved: { [BasePart]: string } = {}
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then saved[d] = d.CollisionGroup; d.CollisionGroup = GHOST end
	end
	return saved
end
local function unghost(saved: { [BasePart]: string })
	for part, cg in saved do
		if part.Parent then part.CollisionGroup = cg end
	end
end
local function inFront(r: BasePart): CFrame return r.CFrame * CFrame.new(0, 0, -(G.offset or 2.2)) end

function HuntGrab.holding(p: Player): boolean return holds[p] ~= nil end
function HuntGrab.isHeld(f: any): boolean return f ~= nil and heldF[f] ~= nil end

local function release(p: Player, why: string)
	local h = holds[p]
	if not h then return end
	holds[p] = nil
	heldF[h.f] = nil
	unghost(h.saved)
	if h.anim then pcall(function() (h.anim :: AnimationTrack):Stop(0.2) end) end
	local hum = h.model:FindFirstChildOfClass("Humanoid")
	if hum then hum.PlatformStand = false end
	setStun(h.model, h.tp, serverNow())
	local tr: BasePart? = h.root
	if tr and tr.Parent then
		tr.Anchored = h.wasAnchored
		pcall(function() (tr :: BasePart):SetNetworkOwner(h.tp) end) -- (a stand-in: the server's again, as made)
	end
	if h.tp then h.tp:SetAttribute("HuntHeld", nil); h.tp:SetAttribute("HuntMash", nil) end
	if p.Parent then p:SetAttribute("HuntHolding", nil) end
	if why == "broke" then
		-- (they broke free: you stagger a moment, they step away from you)
		if p.Parent then p:SetAttribute("StunUntil", math.max(tonumber(p:GetAttribute("StunUntil")) or 0, serverNow() + (G.brokeStun or 1.2))) end
		local r = rootOf(p)
		if r and tr and tr.Parent then
			local away = tr.Position - r.Position
			away = Vector3.new(away.X, 0, away.Z)
			away = if away.Magnitude > 0.1 then away.Unit else r.CFrame.LookVector
			pcall(function() Fight.knock(h.f, away * (G.freeKnock or 28) + Vector3.new(0, 8, 0), "grab") end)
		end
	end
	Remote:FireAllClients("grab", p, h.model, false, why)
end

local function grab(p: Player, look: Vector3)
	if holds[p] then release(p, "drop"); return end
	local g = HuntRound.G
	local m = HuntRound.memberOf(p)
	if not (g and m and m.role == "hider" and m.alive and g.phase == "hunt") then return end
	if heldF[m.f] or HuntRagdoll.isDown(m.f) or p:GetAttribute("HuntHide") ~= nil then return end
	local t = os.clock()
	if (nextGrab[p] or 0) > t then return end
	local r = rootOf(p)
	if not r then return end
	local lk = Vector3.new(look.X, 0, look.Z)
	lk = if lk.Magnitude > 1e-3 then lk.Unit else Vector3.new(r.CFrame.LookVector.X, 0, r.CFrame.LookVector.Z).Unit
	local cosC = math.cos(math.rad(G.cone or 55))
	local best: any, bd = nil, math.huge
	for _, o in g.members do
		if o == m or not o.alive or not (o.f and o.f.alive) or heldF[o.f] then continue end
		if o.p and (holds[o.p] or o.p:GetAttribute("HuntHide") ~= nil) then continue end -- (holding someone, or hidden away)
		if HuntRagdoll.isDown(o.f) then continue end
		local orr = Fight.root(o.f) :: BasePart?
		if not orr then continue end
		local d = orr.Position - r.Position
		local flat = Vector3.new(d.X, 0, d.Z)
		local dist = flat.Magnitude
		if dist > (G.reach or 4.5) or math.abs(d.Y) > 4 then continue end
		if dist > 1.5 and flat.Unit:Dot(lk) < cosC then continue end
		-- (a stealth grab: from behind them, their back to you)
		local tl = Vector3.new(orr.CFrame.LookVector.X, 0, orr.CFrame.LookVector.Z)
		if dist > 0.1 and tl.Magnitude > 1e-3 and tl.Unit:Dot(flat.Unit) < (G.behind or 0.25) then continue end
		if dist < bd then best, bd = o, dist end
	end
	if not best then
		nextGrab[p] = t + (G.missCd or 1.5)
		p:SetAttribute("HuntGrabCd", serverNow() + (G.missCd or 1.5))
		Remote:FireAllClients("grab", p, nil, false, "miss")
		return
	end
	local model = Fight.model(best.f) :: Model?
	local tr = Fight.root(best.f) :: BasePart?
	local thum = model and model:FindFirstChildOfClass("Humanoid")
	if not (model and tr and thum) then return end
	nextGrab[p] = t + (G.cd or 45)
	p:SetAttribute("HuntGrabCd", serverNow() + (G.cd or 45))
	-- (they stand in front of you, your way round, kept there as you go)
	thum.PlatformStand = true
	local saved = ghost(model)
	local wasAnchored = tr.Anchored
	tr.Anchored = true
	tr.CFrame = inFront(r)
	local h: Hold = { by = p, f = best.f, model = model, tp = best.p, root = tr, wasAnchored = wasAnchored,
		untilT = t + (G.hold or 6), mash = 0, lastMash = 0, saved = saved }
	-- (a stand-in has no screen of its own: its held pose plays here and shows everywhere)
	if not best.p then
		local set = G.anims and G.anims.held
		local id = set and (if thum.RigType == Enum.HumanoidRigType.R6 then set.R6 else set.R15)
		local animator = thum:FindFirstChildOfClass("Animator")
		if type(id) == "number" and animator then
			local a = Instance.new("Animation"); a.AnimationId = "rbxassetid://" .. tostring(id)
			local ok, tk = pcall(function() return (animator :: Animator):LoadAnimation(a) end)
			if ok and tk then (tk :: AnimationTrack).Looped = true; (tk :: AnimationTrack).Priority = Enum.AnimationPriority.Action3; (tk :: AnimationTrack):Play(0.15); h.anim = tk end
		end
	end
	holds[p] = h
	heldF[best.f] = p
	setStun(model, best.p, serverNow() + (G.hold or 6) + 1)
	if best.p then best.p:SetAttribute("HuntHeld", p.Name); best.p:SetAttribute("HuntMash", 0) end
	p:SetAttribute("HuntHolding", if best.p then best.p.Name else tostring(best.f.name or "?"))
	Remote:FireAllClients("grab", p, model, true, nil)
end

local function mash(p: Player)
	for gp, h in holds do
		if h.tp == p then
			local t = os.clock()
			if t - h.lastMash < (G.mashGap or 0.07) then return end
			h.lastMash = t
			h.mash += 1
			local need = G.need or 12
			p:SetAttribute("HuntMash", math.clamp(h.mash / need, 0, 1))
			if h.mash >= need then release(gp, "broke") end
			return
		end
	end
end

function HuntGrab.handle(p: Player, op: string, a: any): boolean
	if op == "grab" then
		local look = if typeof(a) == "Vector3" and a.Magnitude > 0.1 and a.Magnitude < 2 then a.Unit else Vector3.zero
		grab(p, look)
		return true
	elseif op == "mash" then
		mash(p)
		return true
	end
	return false
end

-- (Studio tests) the grab as if p pressed it, facing `look` (nil: where p faces); a stand-in's mash
function HuntGrab.test(p: Player, look: Vector3?): string
	local r = rootOf(p)
	grab(p, look or (if r then r.CFrame.LookVector else Vector3.zAxis))
	local h = holds[p]
	return if h then ("holding %s"):format(h.model.Name) else "no grab (" .. tostring(p:GetAttribute("HuntGrabCd")) .. ")"
end
function HuntGrab.mashFor(p: Player, n: number): string
	for gp, h in holds do
		if h.by == p then
			for _ = 1, n do h.mash += 1 end
			if h.mash >= (G.need or 12) then release(gp, "broke"); return "broke free" end
			return ("mash %d"):format(h.mash)
		end
	end
	return "not holding"
end

-- the holds' upkeep: time up, someone gone or down, the round over
RunService.Heartbeat:Connect(function()
	if next(holds) == nil then return end
	local t = os.clock()
	local g = HuntRound.G
	for p, h in holds do
		local r = rootOf(p)
		local gm = HuntRound.memberOf(p)
		local why: string? = nil
		if t > h.untilT then why = "time"
		elseif not g or g.phase ~= "hunt" then why = "lost"
		elseif not r or not p.Parent or not (gm and gm.alive) or HuntRagdoll.isDown(gm.f) then why = "lost"
		elseif not (h.f and h.f.alive) or not h.model.Parent or not h.root.Parent then why = "lost" end
		if why then release(p, why) elseif r then h.root.CFrame = inFront(r) end
	end
end)
Players.PlayerRemoving:Connect(function(p: Player)
	if holds[p] then release(p, "lost") end
	for gp, h in holds do if h.tp == p then release(gp, "lost") end end
	nextGrab[p] = nil
end)

return HuntGrab
