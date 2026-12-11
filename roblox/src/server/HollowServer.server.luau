--!strict
-- HOLLOWFRAME's start-up on the server (roblox/docs/HOLLOWFRAME.md): the switch, the remotes, the way in and out, and
-- the Studio test hook. Off (PlayConfig.HOLLOWFRAME false, the default until the owner OKs the slice) nothing here
-- lets anyone in: the MODES card is hidden (ReplicatedStorage attribute HollowOn) and "go" is refused.
--   JankfireRemotes.Hollow (RemoteEvent)              client -> server: "go", "back", "build", "paint", weapons
--   JankfireRemotes.HollowAim (UnreliableRemoteEvent) a pilot's aim and motion flags, ~10 a second, for everyone
--                                                     else's view of their machine (model attributes Aim, Mv)
--   JankfireRemotes.HollowFx (UnreliableRemoteEvent)  server -> everyone: tracers, missile launches, blasts
--   ServerStorage.HollowTest (Studio only, BindableFunction):
--     ("open", on)              the switch for this test (HollowOn)
--     ("go", p) / ("back", p)   into the arena driving p's build / out to the hub
--     ("build", p, build)       p's build (checked; a live machine is rebuilt at its mark)
--     ("state", p)              p's machine: where, how fast, armour, stagger
--     ("hurt", p, dmg, impact)  a hit on p's machine from nobody
--     ("spar", p, on)           a sparring machine that fights p (server/HollowBots)
--     ("bots") / ("arms", p)    the bots' state / p's ammo as the server counts it
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")

local Shared = ReplicatedStorage:WaitForChild("Jankfire")
local HC = require(Shared:WaitForChild("HollowConfig")) :: any
local Parts = require(Shared:WaitForChild("HollowParts")) :: any
local Stats = require(Shared:WaitForChild("HollowStats")) :: any
local Rig = require(Shared:WaitForChild("HollowRig")) :: any
local Pose = require(Shared:WaitForChild("HollowPose")) :: any
local PlayConfig = require(Shared:WaitForChild("PlayConfig")) :: any
local M = require(script.Parent:WaitForChild("HollowMechs")) :: any
local W = require(script.Parent:WaitForChild("HollowWeapons")) :: any
local Bots = require(script.Parent:WaitForChild("HollowBots")) :: any
local Save = require(script.Parent:WaitForChild("HollowSave")) :: any

local Remotes = ReplicatedStorage:WaitForChild("JankfireRemotes")
local function remote(name: string, class: string): Instance
	local r = Remotes:FindFirstChild(name)
	if not r then
		r = Instance.new(class)
		r.Name = name
		r.Parent = Remotes
	end
	return r :: Instance
end
local ev = remote("Hollow", "RemoteEvent") :: RemoteEvent
local aimEv = remote("HollowAim", "UnreliableRemoteEvent") :: UnreliableRemoteEvent
local fxEv = remote("HollowFx", "UnreliableRemoteEvent") :: UnreliableRemoteEvent
W.fx = fxEv
W.ev = ev

ReplicatedStorage:SetAttribute("HollowOn", PlayConfig.HOLLOWFRAME == true)
local function isOn(): boolean return ReplicatedStorage:GetAttribute("HollowOn") == true end

-- ------------------------------------------------------------------ in and out
local lastGo: { [Player]: number } = {}
local function go(p: Player): (boolean, string?)
	if not isOn() then return false, "not open" end
	local t = lastGo[p]
	if t and os.clock() - t < 2 then return false, "wait" end
	if p:GetAttribute("Hollow") ~= nil then return false, "already there" end
	if p:GetAttribute("Zone") ~= "hub" or p:GetAttribute("Hunt") ~= nil then return false, "not from here" end
	if p:GetAttribute("MiniGame") then return false, "in a game" end
	lastGo[p] = os.clock()
	return M.enter(p, "Train")
end

-- back to your hub's arrival point (HubTravel), the way HOUSE HUNT's front door sends you
local function back(p: Player): (boolean, string?)
	if p:GetAttribute("Hollow") == nil then return false, "not there" end
	lastGo[p] = os.clock()
	M.leave(p)
	local HT: any = nil
	local m = script.Parent:FindFirstChild("HubTravel")
	if m then local ok, r = pcall(require, m); if ok then HT = r end end
	local to: BasePart? = if HT then HT.arrive(p) else nil
	local cf: CFrame? = if to then CFrame.lookAt(to.Position, to.Position + Vector3.new(to.CFrame.LookVector.X, 0, to.CFrame.LookVector.Z)) elseif HT then HT.homeOf(p) else nil
	local ch = p.Character
	if cf and ch then
		p:SetAttribute("TeleportT", os.clock())
		ch:PivotTo(cf + Vector3.new(0, 3, 0))
		return true, nil
	end
	-- (no hub arrival found: a fresh body at the hub's spawn)
	p:LoadCharacter()
	return true, nil
end

-- a new body while driving (a reset, a death somewhere odd): the machine goes too
Players.PlayerAdded:Connect(function(p)
	p.CharacterAdded:Connect(function()
		if p:GetAttribute("Hollow") ~= nil then
			M.leave(p)
		end
	end)
end)
for _, p in Players:GetPlayers() do
	p.CharacterAdded:Connect(function()
		if p:GetAttribute("Hollow") ~= nil then M.leave(p) end
	end)
end

-- ------------------------------------------------------------------ builds
local function setBuild(p: Player, b: any): (boolean, string?)
	if type(b) ~= "table" then return false, "no build" end
	local clean: { [string]: string } = {}
	for _, slot in HC.SLOTS do
		local id = b[slot]
		if type(id) == "string" and Parts.byId[id] then clean[slot] = id end
	end
	-- (the clearance check too, in the ready pose: a build that would cut through itself is refused)
	local model = Rig.assemble(clean, { parts = Parts, animator = false })
	local clr = Pose.ready(model, 0.25)
	model:Destroy()
	local v = Stats.validate(clean, Parts, clr)
	if not v.ok then return false, v.problems[1] end
	M.builds[p] = clean
	Save.mark(p)
	local rec = M.byPlayer[p]
	if rec and not rec.dead then
		local mark = rec.mark
		M.remove(rec)
		local name, cf = M.freeMark(mark or "Train")
		if name and cf then
			local n = M.spawn(p, clean, M.paintOf(p), cf)
			n.mark = name
		end
	end
	return true, nil
end

-- a paint: { [channel] = "rrggbb" } over the current one; a live machine is repainted where it stands
local function setPaint(p: Player, t: any): (boolean, string?)
	if type(t) ~= "table" then return false, "no paint" end
	local cur = M.paintOf(p)
	local hexes = {}
	for ch, c in cur do hexes[ch] = c:ToHex() end
	for ch, v in t do if type(ch) == "string" and hexes[ch] and type(v) == "string" then hexes[ch] = v end end
	local clean = Save.cleanPaint(hexes)
	if not clean then return false, "bad paint" end
	M.paints[p] = clean
	Save.mark(p)
	local rec = M.byPlayer[p]
	if rec and not rec.dead then Rig.paint(rec.model, clean) end
	return true, nil
end

-- ------------------------------------------------------------------ the remotes
local rate: { [Player]: { t: number, n: number } } = {}
ev.OnServerEvent:Connect(function(p: Player, op: any, a: any, b: any, c: any, d: any, e: any)
	if type(op) ~= "string" then return end
	local r = rate[p]
	local now = os.clock()
	if not r or now - r.t > 1 then r = { t = now, n = 0 }; rate[p] = r end
	r.n += 1
	if r.n > 40 then return end
	if op == "go" then
		local ok, why = go(p)
		ev:FireClient(p, "went", ok, why)
	elseif op == "back" then
		local ok, why = back(p)
		ev:FireClient(p, "back", ok, why)
	elseif op == "build" then
		local ok, why = setBuild(p, a)
		ev:FireClient(p, "build", ok, why)
	elseif op == "paint" then
		local ok, why = setPaint(p, a)
		ev:FireClient(p, "paint", ok, why)
	elseif op == "shot" then
		W.shot(p, a, b, c, d, e)
	elseif op == "salvo" then
		W.salvo(p, a, b, c, d)
	elseif op == "reload" then
		W.reload(p, a)
	end
end)

-- the training targets stand while anyone is in the arena
local function anyPilot(): boolean
	for _, q in Players:GetPlayers() do
		if q:GetAttribute("Hollow") == "arena" then return true end
	end
	return false
end
local targetsUp = false
task.spawn(function()
	while true do
		task.wait(1)
		local want = anyPilot()
		if want ~= targetsUp then
			targetsUp = want
			Bots.targets(want)
		end
		-- (a sparring partner whose pilot left goes too)
		for _, b in Bots.list() do
			if b.kind == "spar" and not (b.foe and b.foe.Parent and b.foe:GetAttribute("Hollow") == "arena") then
				Bots.spar(b.foe, false)
				break
			end
		end
	end
end)

local aimT: { [Player]: number } = {}
aimEv.OnServerEvent:Connect(function(p: Player, aim: any, mv: any)
	local t = aimT[p]
	local now = os.clock()
	if t and now - t < 0.05 then return end
	aimT[p] = now
	local rec = M.byPlayer[p]
	if not rec or rec.dead then return end
	if typeof(aim) == "Vector3" and aim.Magnitude < 1e6 then rec.model:SetAttribute("Aim", aim) end
	if type(mv) == "number" then rec.model:SetAttribute("Mv", math.floor(mv) % 256) end
end)

Players.PlayerRemoving:Connect(function(p)
	rate[p] = nil
	aimT[p] = nil
	lastGo[p] = nil
end)

-- ------------------------------------------------------------------ the Studio test hook
if RunService:IsStudio() then
	local bf = ServerStorage:FindFirstChild("HollowTest") :: BindableFunction?
	if not bf then
		local nb = Instance.new("BindableFunction")
		nb.Name = "HollowTest"
		nb.Parent = ServerStorage
		bf = nb
	end
	(bf :: BindableFunction).OnInvoke = function(op: string, p: any, a: any, b: any): any
		if op == "open" then
			ReplicatedStorage:SetAttribute("HollowOn", p ~= false)
			return isOn()
		elseif op == "go" then
			return go(p)
		elseif op == "back" then
			return back(p)
		elseif op == "build" then
			return setBuild(p, a)
		elseif op == "state" then
			local rec = M.byPlayer[p]
			if not rec then return { piloting = false, hollow = p:GetAttribute("Hollow") } end
			local owner = nil
			pcall(function() owner = rec.root:GetNetworkOwner() end)
			return {
				piloting = true, pos = rec.root.Position, vel = rec.root.AssemblyLinearVelocity, ap = rec.ap, apMax = rec.apMax,
				stag = rec.stag, staggered = rec.stagUntil > os.clock(), dead = rec.dead, owner = if owner then owner.Name else "server",
				weight = rec.stats.weight, standH = rec.info.standH,
			}
		elseif op == "spar" then
			return Bots.spar(p, a ~= false)
		elseif op == "bots" then
			local out = {}
			for _, b in Bots.list() do
				table.insert(out, { kind = b.kind, pos = b.rec.root.Position, ap = b.rec.ap, dead = b.rec.dead, ammoR = b.rec.model:GetAttribute("AmmoR"), ammoL = b.rec.model:GetAttribute("AmmoL") })
			end
			return out
		elseif op == "arms" then
			local rec = M.byPlayer[p]
			return rec and { L = rec.model:GetAttribute("AmmoL"), R = rec.model:GetAttribute("AmmoR"), resR = rec.model:GetAttribute("ResR") }
		elseif op == "hurt" then
			local rec = M.byPlayer[p]
			if not rec then return false end
			rec.spawnT = 0
			return M.hurt(rec, tonumber(a) or 100, tonumber(b) or 0, nil, nil)
		end
		return nil
	end
end
