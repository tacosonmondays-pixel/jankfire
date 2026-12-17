--!strict
-- HOLDOUT's moves, your side (26 Nov 2026; roblox/docs/HUNT.md section 4). Awake while your Hunt attribute is set
-- (the house, a round as a hider). The keys are the game's own binds, free in this mode (no weapons, no grapple):
--   FIRE (click / RT)          tap: a jab. hold: the wind-up (the haymaker waits at its wind-up), let go: the haymaker
--   GRAPPLE (E / RB)           tap: a shove. hold 0.8 s: a super shove
--   AUTO GRAPPLE (X / D-Right) lie down on your back / get up (Space gets you up too). a push from your back goes
--                              along your whole look: look up at someone over you and they fly
-- The server judges every hit (server/HuntMoves). Also here: the trampoline and the bouncy beds (a part with the
-- attribute Trampoline: land on it, go back up; Space as you land goes higher, up to a cap). Walking, running, sprint,
-- crouch and slide are the main game's (Move.client, CrouchPoses; owner, 28 Nov: "use the class gameplay run").
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UIS = game:GetService("UserInputService")

local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
local Binds = require(script.Parent:WaitForChild("Binds")) :: any
local Keys = require(script.Parent:WaitForChild("Keys")) :: any -- (27 Nov: the one input path, so the phone's buttons reach the moves)
local Pad = require(script.Parent:WaitForChild("Pad")) :: any
local Body = require(script.Parent:WaitForChild("Body")) :: any
local Sfx = require(script.Parent:WaitForChild("Sfx")) :: any
local HuntAnims = require(script.Parent:WaitForChild("HuntAnims")) :: any
local Remote = ReplicatedStorage:WaitForChild("JankfireRemotes"):WaitForChild("Hunt") :: RemoteEvent

local me = Players.LocalPlayer
local camera = workspace.CurrentCamera
local MV, BO = HC.MOVES, HC.BOUNCE
local function serverNow(): number return workspace:GetServerTimeNow() end

local function body(): (Model?, Humanoid?, BasePart?)
	local ch = me.Character
	local hum = ch and ch:FindFirstChildOfClass("Humanoid")
	local root = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not (ch and hum and root) or hum.Health <= 0 then return nil, nil, nil end
	return ch, hum, root
end
local function inMode(): boolean
	return me:GetAttribute("Hunt") ~= nil and me:GetAttribute("HuntRole") ~= "gunman"
		and me:GetAttribute("HuntHeld") == nil and me:GetAttribute("HuntHolding") == nil -- (10 Dec: in a grab, no moves)
end
local function menuUp(): boolean
	-- (10 Dec, the owner: "You can't do any of the house hunt like punching pushing proning etc unless you go to
	-- loadout") most menus close by setting LoadoutOpen to false, not nil: only an open one (true / "hunt") holds you
	local lo = me:GetAttribute("LoadoutOpen")
	return (lo ~= nil and lo ~= false) or me:GetAttribute("MiniGame") ~= nil
end
local function look(): Vector3 return camera.CFrame.LookVector end

-- ------------------------------------------------------------------ lying down
local lying = false
local sinkTo, sinkFrom, sinkT0, sinkDur = 0, 0, 0, 0.01
local function setSink(to: number, dur: number)
	sinkFrom, sinkTo, sinkT0, sinkDur = (Body.sink or 0), to, os.clock(), math.max(0.01, dur)
end
local function stopTrack(hum: Humanoid, name: string, fade: number?)
	local t = HuntAnims.track(hum, name)
	if t and t.IsPlaying then t:Stop(fade or 0.15) end
end
-- (3 Dec, the owner: "Lying down should make you go to your belly and crawl") X: down onto your belly. Still, the
-- prone idle; moving, the belly crawl at crawl speed (its pace follows yours, MV.lie.crawlRef); the body's root sinks to
-- the floor (Body.sink) so you fit under a bed, and the camera drops to belly height (Body.eyeDrop). X again: the
-- get-up from the stomach (HuntConfig.RAGDOLL getUpFront), unless something is right over you (crawl out first)
local rising: { [string]: AnimationTrack } = {} -- ("back" and "front", HuntConfig.RAGDOLL getUp / getUpFront)
local function riseTrack(hum: Humanoid, kind: string): AnimationTrack?
	local RG = HC.RAGDOLL
	local rig = if hum.RigType == Enum.HumanoidRigType.R6 then "R6" else "R15"
	local id = RG and (if kind == "front" then (RG.getUpFront and RG.getUpFront[rig]) else (RG.getUp and RG.getUp[rig]))
	local an = hum:FindFirstChildOfClass("Animator")
	if not (id and an) then return nil end
	local tr = rising[kind]
	if tr and tr.Parent then return tr end
	local a = Instance.new("Animation"); a.AnimationId = "rbxassetid://" .. tostring(id)
	local ok, t = pcall(function() return (an :: Animator):LoadAnimation(a) end)
	if not (ok and t) then return nil end
	t.Priority = Enum.AnimationPriority.Action4; t.Looped = false
	rising[kind] = t
	return t
end
local function proneOff(hum: Humanoid?)
	if not hum then return end
	stopTrack(hum, "prone", 0.12); stopTrack(hum, "crawl", 0.12)
	stopTrack(hum, "lying", 0.1); stopTrack(hum, "liedown", 0.1)
end
local upRay = RaycastParams.new()
upRay.FilterType = Enum.RaycastFilterType.Exclude
local function roomAbove(): boolean
	local ch, _, root = body()
	if not (ch and root) then return true end
	upRay.FilterDescendantsInstances = { ch }
	for _, dx in { -0.8, 0, 0.8 } do
		local from = root.Position + root.CFrame.RightVector * dx
		local hit = workspace:Raycast(from, Vector3.new(0, MV.lie.headroom or 4.2, 0), upRay)
		if hit and hit.Instance.CanCollide then return false end
	end
	return true
end
-- (4 Dec, the owner: "the proning looks really bad") the numbers, each overridable by a player attribute for Studio tuning
-- (HuntProneLift, HuntCrawlSpeed, HuntCrawlRef): lift = studs the prone body sits higher than the root on the floor (R15's
-- deep blocky torso went under the floor), speed = the crawl's share of a run (the run is 30 studs/s: 0.2 skated at 6
-- studs/s under a clip that moves its limbs about 0.8 studs/s), crawlRef = the clip's own ground speed at 1x
local function lieNum(attr: string, v: number): number
	local a = me:GetAttribute(attr)
	return if type(a) == "number" then a else v
end
local eyeTo, eyeFrom, eyeT0, eyeDur = 0, 0, 0, 0.01
local function setEye(to: number, dur: number)
	eyeFrom, eyeTo, eyeT0, eyeDur = (Body.eyeDrop or 0), to, os.clock(), math.max(0.01, dur)
end
local downT = 0
local function standUp(force: boolean?)
	if not lying then return end
	if not force and not roomAbove() then me:SetAttribute("HuntLockedTap", os.clock()); return end -- (a bed over you)
	lying = false
	downT = 0
	Remote:FireServer("lie", false)
	Body.mini = 1
	setEye(0, 0.6)
	setSink(0, 0.01) -- (at once: the get-up clip lifts the body off the floor itself)
	local _, hum = body()
	if hum then
		proneOff(hum)
		local t = riseTrack(hum, "front")
		if t then t:Play(0.08, 1, (HC.RAGDOLL and HC.RAGDOLL.riseSpeedFront) or 2.6) end
	end
end
local function lieDown()
	local _, hum = body()
	if lying or not hum then return end
	lying = true
	Remote:FireServer("lie", true)
	Body.mini = 0.0001 -- (still while you go down)
	-- (4 Dec) down onto the belly: the get-up from the stomach played backwards (a real body's way down, not a blend
	-- that swung it through the floor), then the root sinks to the floor at the moment the clip lies flat, the prone idle
	local rise = riseTrack(hum, "front")
	local sp = (HC.RAGDOLL and HC.RAGDOLL.riseSpeedFront) or 2.6
	local dur = 0.45
	if rise and rise.Length > 0 then
		-- (main: if the whole reversed clip reads floaty, start it part way down: downFrom = clip seconds from its
		-- lying end, nil = all of it; HuntProneDownFrom overrides for tuning)
		local from = lieNum("HuntProneDownFrom", MV.lie.downFrom or rise.Length)
		from = math.clamp(from, 0.2, rise.Length - 0.03)
		rise:Play(if from < rise.Length - 0.1 then 0.15 else 0.06, 1, 0)
		rise.TimePosition = from
		rise:AdjustSpeed(-sp)
		dur = from / sp
	end
	setEye(MV.lie.eye or 1.25, dur)
	downT = os.clock()
	local myT = downT
	task.delay(math.max(0, dur - 0.04), function()
		if not lying or downT ~= myT then return end
		local _, h2 = body()
		if not h2 then return end
		-- the body sinks till the root's bottom is on the floor less the lift (R15: its HipHeight; R6 keeps its legs'
		-- height: its prone clips drop the hips themselves)
		local lift = lieNum("HuntProneLift", MV.lie.lift or 0.3)
		local base = if h2.RigType == Enum.HumanoidRigType.R15 then math.max(0, h2.HipHeight - 0.05 - lift + (Body.sink or 0)) else 0
		setSink(base, 0.01)
		local t = HuntAnims.track(h2, "prone")
		if t then t.Looped = true; t:Play(0.12) end
		if rise and rise.IsPlaying then rise:Stop(0.12) end
		Body.mini = lieNum("HuntCrawlSpeed", MV.lie.speed)
	end)
end
-- ------------------------------------------------------------------ the ragdoll (owner, 27 Nov: "we need ragdoll mechanic
-- and a button to unragdoll"): the server stands the joints down (HuntRagdoll); this client runs the body's physics
local ragOn = false
local collide: { [BasePart]: boolean } = {}
local function goLimp(v: Vector3)
	local ch, hum, root = body()
	if not (ch and hum and root) then return end
	ragOn = true
	if lying then lying = false; downT = 0; Body.mini = 1; setEye(0, 0.01); setSink(0, 0.01); proneOff(hum); Remote:FireServer("lie", false) end
	hum:SetStateEnabled(Enum.HumanoidStateType.Physics, true)
	hum:ChangeState(Enum.HumanoidStateType.Physics)
	-- (10 Dec, the owner: "push and super push doesn't really work on other players") Move lets go first (Body.limp):
	-- its fling guard used to put this throw's speed straight back, so a real player barely moved
	Body.limp = true
	for _, d in ch:GetDescendants() do
		if d:IsA("BasePart") and d.Name ~= "HuntDisguise" then
			if collide[d] == nil then collide[d] = d.CanCollide end
			d.CanCollide = d ~= root and d.Parent == ch
			d.AssemblyLinearVelocity = v
		end
	end
end
local function getUp()
	local ch, hum = body()
	ragOn = false
	Body.limp = false
	for d, c in collide do if d.Parent then d.CanCollide = c end end
	collide = {}
	if not (ch and hum) then return end
	-- (3 Dec) which way you lie: the torso's front down = on your stomach (the push-up clip), else on your back
	local torso = (ch:FindFirstChild("UpperTorso") or ch:FindFirstChild("Torso")) :: BasePart?
	local front = torso ~= nil and torso.CFrame.LookVector.Y < -0.4
	hum:ChangeState(Enum.HumanoidStateType.GettingUp)
	local RG = HC.RAGDOLL
	local kind = if front and RG and RG.getUpFront then "front" else "back"
	local tr = riseTrack(hum, kind)
	if tr then tr:Play(0.05, 1, if kind == "front" then (RG.riseSpeedFront or 2.6) else (RG.riseSpeed or 2.0)) end
end
Remote.OnClientEvent:Connect(function(op: string, a: any)
	if op ~= "rag" then return end
	if typeof(a) == "Vector3" then goLimp(a) else getUp() end
end)
me.CharacterAdded:Connect(function() ragOn = false; Body.limp = false; collide = {} end) -- (a new body is never limp)
local function canGetUp(): boolean
	local m = tonumber(me:GetAttribute("HuntRagMin"))
	return ragOn and m ~= nil and serverNow() >= m
end
UIS.JumpRequest:Connect(function()
	if ragOn then
		if canGetUp() then Remote:FireServer("getup") end
		return
	end
	if lying then standUp() end
end)
-- the GET UP key: bottom middle while you're down (dim till it works)
local upGui = Instance.new("ScreenGui")
upGui.Name = "HuntGetUp"; upGui.ResetOnSpawn = false; upGui.DisplayOrder = 30; upGui.Enabled = false
local upBox = Instance.new("Frame")
upBox.AnchorPoint = Vector2.new(0.5, 1); upBox.Position = UDim2.new(0.5, 0, 1, -150); upBox.Size = UDim2.fromOffset(170, 40)
upBox.BackgroundColor3 = Color3.fromRGB(229, 226, 219); upBox.BorderSizePixel = 0; upBox.Parent = upGui
Instance.new("UICorner", upBox).CornerRadius = UDim.new(0, 3)
local upKey = Instance.new("TextLabel")
upKey.BackgroundColor3 = Color3.fromRGB(29, 31, 35); upKey.BorderSizePixel = 0; upKey.Position = UDim2.fromOffset(6, 6)
upKey.Size = UDim2.fromOffset(58, 28); upKey.Font = Enum.Font.GothamBold; upKey.TextSize = 12
upKey.TextColor3 = Color3.fromRGB(229, 226, 219); upKey.Text = "SPACE"; upKey.Parent = upBox
Instance.new("UICorner", upKey).CornerRadius = UDim.new(0, 3)
local upTxt = Instance.new("TextLabel")
upTxt.BackgroundTransparency = 1; upTxt.Position = UDim2.fromOffset(72, 0); upTxt.Size = UDim2.new(1, -78, 1, 0)
upTxt.Font = Enum.Font.GothamBlack; upTxt.TextSize = 16; upTxt.TextColor3 = Color3.fromRGB(29, 31, 35)
upTxt.TextXAlignment = Enum.TextXAlignment.Left; upTxt.Text = "GET UP"; upTxt.Parent = upBox
upGui.Parent = me:WaitForChild("PlayerGui")

-- ------------------------------------------------------------------ punch and push
local punchDown, punchT = false, 0
local pushDown, pushT = false, 0
local nextPunch, nextPush, nextSuper, nextAny = 0, 0, 0, 0
-- (29 Nov, main: in THE HOUSE's lobby everyone has all three moves, a free try-out of the paid ones; in a round they
-- need owning while HuntConfig.SHOP is on)
local function has(id: string): boolean
	return me:GetAttribute("Hunt") == "lobby" or HC.ownsAttr(me, id)
end
-- (29 Nov, the move bar: HuntClient draws each move's cooldown from these, on this client only)
local function pub(key: string, untilT: number, len: number)
	me:SetAttribute("HuntNext_" .. key, untilT); me:SetAttribute("HuntCdLen_" .. key, len)
end
local function punchReady(): boolean
	local cd = tonumber(me:GetAttribute("HuntCd_punch")) or 0
	return os.clock() >= nextPunch and serverNow() >= cd
end
-- (3 Dec) your own move, told at once to HuntMoveFx (the first-person arms, the camera's kick, the effects)
local function told(kind: string) me:SetAttribute("HuntMv", kind .. "@" .. string.format("%.3f", os.clock())) end
local function windPose(hum: Humanoid)
	local t = HuntAnims.track(hum, "haymaker")
	if t then t:Play(0.08, 1, 1) end
end
Keys.began(function(io: any, gp: boolean)
	if gp or not inMode() or menuUp() or ragOn then return end
	-- (17 Dec: an item to put down in your hands: FIRE places it, a pad's RB and the phone's TURN turn it: HuntPlacing.client)
	if me:GetAttribute("HuntPlace") ~= nil and (Binds.is("fire", io)
		or (me:GetAttribute("HuntPlaceTurn") and Binds.is("grapple", io) and (Keys.fromTouch(io) or Pad.isPad(io)))) then return end
	if me:GetAttribute("HuntBallHeld") then return end -- (29 Nov: holding the basketball, FIRE shoots it and E drops it: HuntBall.client)
	local _, hum = body()
	if not hum then return end
	if Binds.is("fire", io) then
		if me:GetAttribute("HuntArms") == true then return end -- (3 Dec: the lobby's weapons out: FIRE fires the gun, Hunt.arms)
		-- (29 Nov: PUNCH needs owning while HuntConfig.SHOP is on; a FIGHT BACK weapon swings regardless)
		if not me:GetAttribute("HuntWeapon") and not has(HC.SHOP.moves.punch) then
			me:SetAttribute("HuntLockedTap", os.clock()); return
		end
		if not punchReady() or os.clock() < nextAny or punchDown then return end
		punchDown, punchT = true, os.clock()
		-- (3 Dec, the owner: "if you just click fast it should just be a fast punch with no wind up") the wind-up only once
		-- it's a hold (past jab.tap): a tap is a jab, thrown on release with no wind-up
		local myT = punchT
		task.delay(MV.jab.tap or 0.2, function()
			if not punchDown or punchT ~= myT or not inMode() then return end
			local _, h2 = body()
			Remote:FireServer("wind")
			told("wind")
			if not lying and h2 then windPose(h2) end
		end)
	elseif Binds.is("superpush", io) then
		-- (3 Dec, the owner: "PUSH and SUPER PUSH get separate buttons (not hold-to-super)") its own key: the wind-up
		-- (the server times it, "hold"), then the shove on its own once it's wound
		if not has(HC.SHOP.moves.super) then me:SetAttribute("HuntLockedTap", os.clock()); return end
		if pushDown or os.clock() < nextSuper or os.clock() < nextAny then return end
		pushDown = true
		Remote:FireServer("hold")
		told("hold")
		-- (3 Dec, the Mixamo batch 09b: the body leans in while it winds)
		local wind = if not lying then HuntAnims.track(hum, "superwind") else nil
		if wind then wind.Priority = Enum.AnimationPriority.Action2; wind.Looped = false; wind:Play(0.1, 1, (wind.Length > 0 and wind.Length / MV.super.hold) or 1) end
		task.delay(MV.super.hold + 0.03, function()
			pushDown = false
			local _, h2 = body()
			if wind and wind.IsPlaying then wind:Stop(0.06) end
			if not h2 or not inMode() or ragOn then return end
			if not lying then local sv = HuntAnims.track(h2, "shove"); if sv then sv:Play(0.05, 1, 0.85) end end
			Remote:FireServer("super", look())
			told("super")
			nextPush = os.clock() + MV.push.cd
			nextSuper = os.clock() + MV.super.cd
			nextAny = os.clock() + MV.lock
			pub("push", nextPush, MV.push.cd); pub("super", nextSuper, MV.super.cd)
			Sfx.play("hunt_shove", nil, 1)
		end)
	elseif Binds.is("grapple", io) then
		-- (3 Dec) E: the push, at once on the press
		if not has(HC.SHOP.moves.push) then me:SetAttribute("HuntLockedTap", os.clock()); return end
		if pushDown or os.clock() < nextAny or os.clock() < nextPush then return end
		if not lying then local sv = HuntAnims.track(hum, "shove"); if sv then sv:Play(0.05, 1, 1.1) end end
		Remote:FireServer("push", look())
		told("push")
		nextPush = os.clock() + MV.push.cd
		nextAny = os.clock() + MV.lock
		pub("push", nextPush, MV.push.cd)
		Sfx.play("hunt_shove", nil, 0.6)
	elseif Binds.is("reel", io) then
		if lying then standUp() else lieDown() end
	end
end)
Keys.ended(function(io: any)
	local _, hum = body()
	if Binds.is("fire", io) and punchDown then
		punchDown = false
		if not hum or not inMode() then return end
		local held = os.clock() - punchT
		local hay = HuntAnims.track(hum, "haymaker")
		if held < MV.hay.wind then
			-- (a tap, or let go before it's wound: the fast jab, at once; never nothing)
			if hay and hay.IsPlaying then hay:Stop(0.05) end
			if not lying then local j = HuntAnims.track(hum, "jab"); if j then j:Play(0.03, 1, MV.jab.speed or 1.4) end end
			Remote:FireServer("jab", look())
			told("jab")
			nextPunch = os.clock() + MV.jab.cd
			nextAny = os.clock() + (MV.jab.lock or MV.lock)
			pub("punch", nextPunch, nextPunch - os.clock())
			Sfx.play("swing", nil, 0.5)
		else
			if hay then hay:AdjustSpeed(1.25) end
			Remote:FireServer("hay", look())
			told("hay")
			nextPunch = os.clock() + (if me:GetAttribute("HuntWeapon") then MV.hay.cd else MV.punch.whiff)
			nextAny = os.clock() + MV.lock
			pub("punch", nextPunch, nextPunch - os.clock())
			Sfx.play("swing", nil, 0.8)
		end
	end
end)

-- ------------------------------------------------------------------ every frame: the wind-up's hold, the sink, bounces
local ray = RaycastParams.new()
ray.FilterType = Enum.RaycastFilterType.Exclude
local wasAir, lastBounce, airMinVy = false, 0, 0
local rootLoose: BasePart? = nil -- (the root part lying with its collision off)
local crawlUp = 0 -- (the crawl's lift now, eased: MV.lie.crawlLift)
RunService.Heartbeat:Connect(function()
	local ch, hum, root = body()
	-- the sink eases (Move.client lowers HipHeight by Body.sink)
	local a = math.clamp((os.clock() - sinkT0) / sinkDur, 0, 1)
	a = a * a * (3 - 2 * a)
	Body.sink = sinkFrom + (sinkTo - sinkFrom) * a
	local e = math.clamp((os.clock() - eyeT0) / eyeDur, 0, 1)
	e = e * e * (3 - 2 * e)
	Body.eyeDrop = eyeFrom + (eyeTo - eyeFrom) * e
	-- (4 Dec, the Play test) the crawl's grip: the run's friction works from 9 studs/s down (Config.stop), so a crawl at
	-- 1.5 studs/s crept at 0.3 and its clip (from 0.6) never started; while you crawl the ground friction is MV.lie.grip
	-- of itself. Read from the body's own speed (Move.client keeps MoveDirection at zero under 0.5 studs/s, so the keys
	-- can't be read here): any creep up to crawl pace; a shove (over 4 studs/s) has the whole grip, so it slides no further
	local crawling = false
	if lying and root then
		local rv = root.AssemblyLinearVelocity
		local rs = Vector3.new(rv.X, 0, rv.Z).Magnitude
		crawling = rs > 0.05 and rs < 4
	end
	-- (the Humanoid brakes anything under Body.steerMin to a stop: lying, a crawl starts from nothing)
	Body.steerMin = if lying then 0.02 else 0.5
	-- (4 Dec) lying, the root part doesn't collide: its 2-stud box stood 1.9 over the floor and kept a lying body out
	-- from under a bed (1.73 clear); the lying torso and head still collide, and HuntProneDip drops the head under it
	if root and not ragOn then
		if lying then
			if root.CanCollide then root.CanCollide = false; rootLoose = root end
		elseif rootLoose == root then
			root.CanCollide = true; rootLoose = nil
		end
	end
	Body.crawlGrip = if crawling then lieNum("HuntCrawlGrip", MV.lie.grip or 0.25) else 1
	if not (ch and hum and root) then
		if lying then lying = false; downT = 0; Body.mini = 1; Body.sink = 0; sinkTo = 0; eyeTo = 0; Body.eyeDrop = 0 end
		return
	end
	if lying and not inMode() then standUp(true) end
	-- (3 Dec) prone: the belly crawl while you move (its pace follows your speed), the prone idle while still
	if lying then
		local v = root.AssemblyLinearVelocity
		local sp = Vector3.new(v.X, 0, v.Z).Magnitude
		local cr, pr = HuntAnims.track(hum, "crawl"), HuntAnims.track(hum, "prone")
		if sp > 0.6 then
			if cr then
				if not cr.IsPlaying then cr.Looped = true; cr:Play(0.2) end
				cr:AdjustSpeed(math.clamp(sp / lieNum("HuntCrawlRef", MV.lie.crawlRef or 0.8), 0.3, 3.0))
			end
			if pr and pr.IsPlaying then pr:Stop(0.2) end
		else
			if cr and cr.IsPlaying then cr:Stop(0.25) end
			if pr and not pr.IsPlaying then pr.Looped = true; pr:Play(0.25) end
		end
	end
	-- (4 Dec) crawling, an R15 body rides MV.lie.crawlLift higher (its hips come off Body.sink), so no hand, knee or foot
	-- of the crawl cycle reaches into the floor; lying still it settles back down
	do
		local up = 0
		if lying and hum.RigType == Enum.HumanoidRigType.R15 then
			local v = root.AssemblyLinearVelocity
			if Vector3.new(v.X, 0, v.Z).Magnitude > 0.6 then up = MV.lie.crawlLift or 0.1 end
		end
		crawlUp += (up - crawlUp) * 0.12
		if crawlUp > 1e-3 then Body.sink = math.max(0, Body.sink - crawlUp) else crawlUp = 0 end
	end
	if ragOn then
		if hum:GetState() ~= Enum.HumanoidStateType.Physics then hum:ChangeState(Enum.HumanoidStateType.Physics) end
		if me:GetAttribute("HuntRag") == nil then getUp() end -- (the server let you up and its word got lost)
	end
	upGui.Enabled = ragOn
	if ragOn then
		local ok = canGetUp()
		upBox.BackgroundTransparency = if ok then 0 else 0.45
		upTxt.TextTransparency = if ok then 0 else 0.45
		local pad = UIS:GetLastInputType().Name:find("Gamepad") ~= nil
		upKey.Text = if UIS.TouchEnabled and not UIS.KeyboardEnabled then "JUMP" elseif pad then "A" else "SPACE"
	end
	-- the haymaker waits at the end of its wind-up while the button is held
	if punchDown then
		local hay = HuntAnims.track(hum, "haymaker")
		if hay and hay.IsPlaying and hay.TimePosition >= (HC.ANIMS.windAt or 0.53) and hay.Speed > 0 then hay:AdjustSpeed(0) end
	end
	-- the trampoline (any body, in the mode or not: it's a trampoline)
	local vy = root.AssemblyLinearVelocity.Y
	local air = hum.FloorMaterial == Enum.Material.Air
	if air then airMinVy = math.min(airMinVy, vy) end
	if not air and os.clock() - lastBounce > BO.gap then
		ray.FilterDescendantsInstances = { ch }
		local hit = workspace:Raycast(root.Position, Vector3.new(0, -(hum.HipHeight + root.Size.Y / 2 + 1.6), 0), ray)
		local pw = hit and hit.Instance:GetAttribute("Trampoline")
		if type(pw) == "number" and pw > 0 and not lying then
			local fall = math.max(0, -airMinVy)
			local up = math.max(BO.base * pw, fall * BO.keep)
			if UIS:IsKeyDown(Enum.KeyCode.Space) or hum.Jump then up += BO.boost * pw end
			up = math.min(up, BO.max * pw)
			-- (4 Dec, the owner: "when I was on the bed I could see the floor above me") the Head doesn't collide, so a bounce
			-- that brought the body up against a ceiling carried the head, and the first-person eye, through it: the bounce
			-- tops out with the head BO.headroom under whatever is overhead
			local head = ch:FindFirstChild("Head") :: BasePart?
			local from = if head then head.Position + Vector3.new(0, head.Size.Y / 2, 0) else root.Position + Vector3.new(0, 2.5, 0)
			local over = workspace:Raycast(from, Vector3.new(0, 80, 0), ray)
			if over then
				local room = math.max(0, over.Position.Y - from.Y - (BO.headroom or 0.5))
				up = math.min(up, math.sqrt(2 * workspace.Gravity * room))
			end
			local v = root.AssemblyLinearVelocity
			Body.throw(Vector3.new(v.X, up, v.Z))
			hum:ChangeState(Enum.HumanoidStateType.Freefall)
			lastBounce = os.clock()
			Sfx.play("hunt_bounce", nil, math.clamp(up / 60, 0.4, 1))
		end
	end
	if not air then airMinVy = 0 end
	wasAir = air
	-- (4 Dec, the Play test: the jump held through a landing added its own lift on top of the capped bounce: the head
	-- still reached 0.95 into the ceiling) for 2 s after a bounce, rising faster than the room over the head allows is
	-- trimmed, so the head tops out BO.headroom under it
	if os.clock() - lastBounce < 2 and vy > 0 then
		local head = ch:FindFirstChild("Head") :: BasePart?
		local from = if head then head.Position + Vector3.new(0, head.Size.Y / 2, 0) else root.Position + Vector3.new(0, 2.5, 0)
		ray.FilterDescendantsInstances = { ch }
		local over = workspace:Raycast(from, Vector3.new(0, 40, 0), ray)
		if over then
			local room = math.max(0, over.Position.Y - from.Y - (BO.headroom or 0.5))
			local most = math.sqrt(2 * workspace.Gravity * room)
			if vy > most then
				local v = root.AssemblyLinearVelocity
				root.AssemblyLinearVelocity = Vector3.new(v.X, most, v.Z)
			end
		end
	end
end)
