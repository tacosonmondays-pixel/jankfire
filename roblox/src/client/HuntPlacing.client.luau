--!strict
-- HOUSE HUNT: holding an item you'll put down (17 Dec 2026; the owner: "let us hold before placing them and if you hold
-- the trap you see like a greyed out or opaque version so you know where its gonna be placed"). The hotbar (HuntHotbar)
-- sets your player attribute HuntPlace to the slot in your hands; this script does the rest until it goes:
--   * the GHOST: a see-through grey copy of the item exactly where it will land (shared/HuntPlace, the same sums the
--     server does), muted red where it can't go. Yours alone: nothing of it is ever sent
--   * FIRE (click / RT / the phone's PLACE) puts it there. R, or RB, or the phone's TURN, turns one with a facing
--   * the item in your hand: the arm held out (Roblox's own tool hold, everyone sees it), and in first person copies of
--     your hand and the item low on the right of the screen
-- It's put away, unspent, by the hotbar or by anything that takes your hands: a hiding spot, a grab, a fall, the ball
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UIS = game:GetService("UserInputService")
local PromptService = game:GetService("ProximityPromptService")

local Shared = ReplicatedStorage:WaitForChild("Jankfire")
local HC = require(Shared:WaitForChild("HuntConfig")) :: any
local HuntPlace = require(Shared:WaitForChild("HuntPlace")) :: any
local AvatarArms = require(Shared:WaitForChild("AvatarArms")) :: any
local Binds = require(script.Parent:WaitForChild("Binds")) :: any
local Keys = require(script.Parent:WaitForChild("Keys")) :: any
local Pad = require(script.Parent:WaitForChild("Pad")) :: any
local HuntAnims = require(script.Parent:WaitForChild("HuntAnims")) :: any
local Remote = ReplicatedStorage:WaitForChild("JankfireRemotes"):WaitForChild("Hunt") :: RemoteEvent

local me = Players.LocalPlayer
local GREY, RED = Color3.fromRGB(176, 178, 184), Color3.fromRGB(168, 74, 72)
local SEE = 0.5 -- (the ghost's transparency)

-- ------------------------------------------------------------------ the item in your hands
local slot: number? = nil
local id = ""
local turned = 0         -- (R's turns, radians, on top of where you look)
local sentAt = 0         -- (a placing on its way to the server)
local redUntil = 0       -- (the server said no)
local spot: any = nil    -- (HuntPlace.check's answer this frame)
local holdTrack: AnimationTrack? = nil

-- the item in slot n and how many uses it has left
local function itemIn(n: number): (string?, number)
	local raw = me:GetAttribute("HuntItems")
	local k = 0
	if type(raw) == "string" then
		for it, uses in string.gmatch(raw, "([%w_]+):(%d+)") do
			k += 1
			if k == n then return it, tonumber(uses) or 0 end
		end
	end
	return nil, 0
end
local function free(): (Model?, Humanoid?, BasePart?) -- (your body, while your hands can hold something)
	local ch = me.Character
	local hum = ch and ch:FindFirstChildOfClass("Humanoid")
	local root = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not (ch and hum and root) or hum.Health <= 0 then return nil, nil, nil end
	local lo, ph = me:GetAttribute("LoadoutOpen"), ReplicatedStorage:GetAttribute("HuntRoundPhase")
	if me:GetAttribute("Hunt") ~= "round" or me:GetAttribute("HuntRole") ~= "hider" or (ph ~= "hunt" and ph ~= "hide") or (lo ~= nil and lo ~= false) then return nil, nil, nil end
	for _, a in { "HuntHide", "HuntHeld", "HuntHolding", "HuntRag", "HuntBallHeld", "HuntFun" } do
		if me:GetAttribute(a) ~= nil and me:GetAttribute(a) ~= false then return nil, nil, nil end
	end
	return ch, hum, root
end

-- ------------------------------------------------------------------ the ghost
local ghost: Model? = nil
local ghostParts: { BasePart } = {}
local ghostRest: { CFrame } = {}
local ghostRed: boolean? = nil
local function ghostPart(p: BasePart)
	for _, d in p:GetDescendants() do if not d:IsA("SpecialMesh") then d:Destroy() end end -- (no textures, no welds)
	if p:IsA("MeshPart") then p.TextureID = "" end
	p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.CastShadow = false
	p.Material = Enum.Material.SmoothPlastic; p.Reflectance = 0; p.Transparency = SEE
	table.insert(ghostParts, p)
end
local function dropGhost()
	if ghost then ghost:Destroy() end
	ghost = nil; ghostParts = {}; ghostRest = {}; ghostRed = nil
end
local function makeGhost(it: string)
	dropGhost()
	local m = Instance.new("Model"); m.Name = "HuntGhost"
	if HuntPlace.DEF[it].spill then
		for _ = 1, HC.PLACE.balls do
			local b = Instance.new("Part"); b.Shape = Enum.PartType.Ball; b.Size = Vector3.new(0.45, 0.45, 0.45)
			b.Parent = m
			ghostPart(b)
		end
	else
		local kit = ReplicatedStorage:FindFirstChild(HC.INTRO and HC.INTRO.kit or "")
		local src = kit and kit:FindFirstChild("hiP_" .. it)
		if src then
			local c = src:Clone()
			for _, d in c:GetDescendants() do if d:IsA("BasePart") and d.Transparency < 1 then ghostPart(d) end end
			for _, p in ghostParts do table.insert(ghostRest, p.CFrame); p.Parent = m end
			c:Destroy()
		end
	end
	m.Parent = workspace.CurrentCamera
	ghost = m
end
local function showGhost(spot: any, red: boolean)
	if red ~= ghostRed then
		ghostRed = red
		for _, p in ghostParts do p.Color = if red then RED else GREY end
	end
	if spot.balls then
		for k, p in ghostParts do
			local at = spot.balls[k]
			p.Transparency = if at then SEE else 1
			if at then p.Position = at end
		end
	else
		for k, p in ghostParts do p.CFrame = spot.cf * ghostRest[k] end
	end
end

-- ------------------------------------------------------------------ in first person: your hand and the item, low right
-- (the camera hides your body there; copies follow the arm, as a bandage's do, HuntWounds.client)
local FP_SCALE, FP_AT = 0.55, Vector3.new(0.95, -0.95, -2.0)
local copies: { [BasePart]: BasePart } = {}
local anchor: Vector3? = nil
local function clearCopies()
	for _, c in copies do c:Destroy() end
	table.clear(copies)
	anchor = nil
end
local function firstPerson(ch: Model): boolean
	local cam = workspace.CurrentCamera
	local head = ch:FindFirstChild("Head") :: BasePart?
	return cam ~= nil and head ~= nil and (cam.CFrame.Position - head.Position).Magnitude < 1.6
end
local function frameHand(ch: Model, dt: number)
	local cam = workspace.CurrentCamera :: Camera
	local cf = cam.CFrame
	local hand = (ch:FindFirstChild("RightHand") or ch:FindFirstChild("Right Arm")) :: BasePart?
	if not hand then return end
	local mid = cf:PointToObjectSpace(hand.Position)
	local a = if anchor then anchor:Lerp(mid, math.min(1, dt * 14)) else mid
	anchor = a
	local seen: { [BasePart]: boolean } = {}
	local function place(src: BasePart, body: boolean)
		local c = copies[src]
		if not (c and c.Parent) then
			local n = src:Clone() :: BasePart
			for _, d in n:GetChildren() do
				if d:IsA("SpecialMesh") then d.Scale *= FP_SCALE; d.Offset *= FP_SCALE
				elseif not (d:IsA("SurfaceAppearance") or d:IsA("Decal") or d:IsA("Texture")) then d:Destroy() end
			end
			n.Anchored = true; n.CanCollide = false; n.CanQuery = false; n.CanTouch = false; n.CastShadow = false; n.Massless = true
			n.Size = src.Size * FP_SCALE
			n.LocalTransparencyModifier = 0
			if body then n.Color = AvatarArms.skin(src.Color) end
			n.Parent = cam
			copies[src] = n
			c = n
		end
		local cs = cf:ToObjectSpace(src.CFrame)
		;(c :: BasePart).CFrame = cf * (CFrame.new(FP_AT + (cs.Position - a) * FP_SCALE) * cs.Rotation)
		seen[src] = true
	end
	for _, n in { "RightHand", "RightLowerArm", "Right Arm" } do
		local src = ch:FindFirstChild(n)
		if src and src:IsA("BasePart") then place(src, true) end
	end
	local held = ch:FindFirstChild("HuntHeld")
	if held then
		for _, d in held:GetDescendants() do if d:IsA("BasePart") and d.Transparency < 1 then place(d, false) end end
	end
	for src, c in copies do if not seen[src] then c:Destroy(); copies[src] = nil end end
end

-- ------------------------------------------------------------------ R turns the item: the HIDE prompts on R wait meanwhile
local prompts: { [ProximityPrompt]: boolean } = {}
local hushed: { [ProximityPrompt]: number } = {}
local function hush()
	if not me:GetAttribute("HuntPlaceTurn") then return end
	for pr in prompts do
		if hushed[pr] == nil and pr.KeyboardKeyCode == Enum.KeyCode.R then hushed[pr] = pr.MaxActivationDistance; pr.MaxActivationDistance = 0 end
	end
end
PromptService.PromptShown:Connect(function(pr: ProximityPrompt) prompts[pr] = true; hush() end)
PromptService.PromptHidden:Connect(function(pr: ProximityPrompt) prompts[pr] = nil end)

-- ------------------------------------------------------------------ taking it up, putting it away
local function stop()
	if slot == nil then return end
	slot = nil; id = ""
	Remote:FireServer("hold", nil)
	dropGhost(); clearCopies()
	if holdTrack then holdTrack:Stop(0.15); holdTrack = nil end
	me:SetAttribute("HuntPlaceTurn", nil)
	for pr, d in hushed do pr.MaxActivationDistance = d end
	table.clear(hushed)
end
local function start(n: number)
	local it, uses = itemIn(n)
	local _, hum = free()
	if not (it and uses > 0 and HuntPlace.DEF[it] and hum) then me:SetAttribute("HuntPlace", nil); return end
	stop()
	slot, id, turned, sentAt, redUntil, spot = n, it, 0, 0, 0, nil
	Remote:FireServer("hold", n)
	makeGhost(it)
	me:SetAttribute("HuntPlaceTurn", if HuntPlace.DEF[it].turns then true else nil)
	hush()
	local t = HuntAnims.track(hum, "hold")
	if t then t.Priority = Enum.AnimationPriority.Action; t.Looped = true; t:Play(0.12); holdTrack = t end
end
local function changed()
	local n = tonumber(me:GetAttribute("HuntPlace"))
	if n == nil then stop() elseif n ~= slot then start(n) end
end
me:GetAttributeChangedSignal("HuntPlace"):Connect(changed)
me.CharacterAdded:Connect(function() me:SetAttribute("HuntPlace", nil) end)

-- ------------------------------------------------------------------ every frame, after the camera
local function cooling(): boolean
	local t = tonumber(me:GetAttribute("HuntItemCd"))
	return t ~= nil and workspace:GetServerTimeNow() < t
end
RunService:BindToRenderStep("JankHuntPlacing", Enum.RenderPriority.Last.Value + 3, function(dt: number)
	if slot == nil then return end
	local ch, _, root = free()
	local it, uses = itemIn(slot)
	local cam = workspace.CurrentCamera
	if not (ch and root and cam) or it ~= id or uses <= 0 then me:SetAttribute("HuntPlace", nil); return end -- (placed, or your hands are taken)
	local look = cam.CFrame.LookVector
	local yaw = math.atan2(-look.Z, look.X) + turned -- (its long side along your look: it fits a doorway as it is)
	spot = HuntPlace.aim(id, root, cam.CFrame, yaw)
	showGhost(spot, not spot.ok or cooling() or os.clock() < redUntil)
	if firstPerson(ch) then frameHand(ch, dt) elseif next(copies) then clearCopies() end
	me:SetAttribute("HuntPlaceOk", spot.ok and not cooling())
end)

-- ------------------------------------------------------------------ the keys
Keys.began(function(io: any, gp: boolean)
	if gp or slot == nil or spot == nil or me:GetAttribute("HuntTrapMenu") then return end
	local now = os.clock()
	if Binds.is("fire", io) then
		if not spot.ok or cooling() or now - sentAt < 0.5 then return end
		sentAt = now
		local base = spot.cf * CFrame.new(HuntPlace.DEF[id].mid or 0, 0, 0)
		Remote:FireServer("place", slot, base)
	elseif me:GetAttribute("HuntPlaceTurn") and (io.KeyCode == Enum.KeyCode.R or (Binds.is("grapple", io) and (Keys.fromTouch(io) or Pad.isPad(io)))) then
		turned = (turned + math.rad(HC.PLACE.turn)) % (math.pi * 2)
	end
end)
Remote.OnClientEvent:Connect(function(op: string)
	if op == "noplace" then sentAt = 0; redUntil = os.clock() + 0.35 end
end)
