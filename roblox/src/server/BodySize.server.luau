--!strict
-- ONE BODY FOR EVERYONE (19 Nov 2026, the owner: "if theyre avatar is small turn them into r6? idk how to combat
-- pepole forcing sizes"; 12 Dec 2026, the owner: "can we lock it to default running and jumping animations I have a
-- custom to jump and in game my legs do like a spin ... it has to be consistent also what do we do about people with
-- offet size avatars I think people call them minis"). Doc: docs/AVATARS.md.
-- since v1367 every gun hits the real body parts (shared/Hitbox.luau), so a small body is a small target, sits lower
-- behind cover and looks from lower down. so on every spawn an R15 body is put back to the standard body, keeping its
-- look (clothes, accessories, face, colours, its own head and, when they're close to standard, its body parts):
--   SIZE: its HumanoidDescription gets HeightScale / WidthScale / DepthScale / HeadScale = 1, BodyTypeScale = 0 and
--   ProportionScale = 0 (Roblox's classic proportions), applied on the server (Humanoid:ApplyDescription) once the
--   appearance has loaded
--   a body still out of size after that gets Roblox's standard torso, arms and legs (what RIVALS gives everyone): a mini
--   package ("Mini Plushie", "Tiny Blocky"... whose own parts are tiny) or a huge one (its root not within ROOT_OK of
--   Hitbox.ROOT_UP over its feet), or one whose neck isn't within NECK_OK of a standard body's (NECK_UP over the feet:
--   a short-torso package hides its head lower behind cover; the owner's own sat 0.33 low). measured 12 Dec: a Mini
--   Plushie stood 3.3 studs tall with 3.3 sq studs to hit from the front, 13.4 after the fix (a standard body 13.4).
--   PARTS_FOR_ALL = true gives everyone the standard parts
--   HEAD: its own head, scaled (HeadScale) so its biggest side is a standard R15 head's (HEAD) when it's more than
--   HEAD_OK off: the 3-stud "Tiny Blocky" head was a 9 sq stud headshot target (standard 1.4), a tiny head a small one.
--   then seated: its neck joint (the head's NeckRigAttachment) put where a standard head's is for its height (SEAT), so
--   every head's centre sits at the standard height over the neck (the Mini Plushie's sat 0.24 low)
--   ANIMATIONS: Roblox's own idle / walk / run / jump / fall / climb / swim for everyone (shared/DefaultAnims). the
--   seven animation fields go to 0 in the same ApplyDescription, and from the moment the body exists a guard puts
--   Roblox's clip back into any of those Animate slots the avatar loader fills (it writes the pack ~0.1 s after the body
--   appears; the size fix waits ~1-2 s for the appearance); the player's own client runs the same guard on its body
--   (client_root/DefaultAnims), so a custom pack never plays. measured 12 Dec on the owner's pack: its jump clip turns
--   the lower body 177 deg against the root ("my legs do like a spin"), Roblox's 2 deg; our own poses (ThirdPerson,
--   CrouchPoses) made no difference. the face (MoodAnimation), the player's emotes and everything the game plays itself
--   (weapon poses, crouch, slide, prone, emotes, finishers, victory scenes, mocap moves) are untouched. R6 bodies only
--   ever play the R6 Animate script's own clips
--   HIT FLOOR: the attribute HitStd: Hitbox gives every part of this body a hit box at least the size of that part on
--   Roblox's standard body (Hitbox.STD), so a slim package is as easy to hit as the standard one (the owner's own torso
--   is 1.3 studs wide, the standard 2). R6 bodies get it too (their blocks are the R6 standard already)
--   HIP: the attribute HipBase = the Humanoid's hip height after the fix. Move.client holds the body at its hip height
--   every frame and used to take it once, when the body appeared (before the fix): a resized body stood at its old
--   height (the owner's 0.2 studs into the floor, a mini ~0.9: head and eye that much lower). Move also takes a root
--   still off 3 over the feet (within ROOT_OK) back off the camera, so every R15 eye is at the standard height
--   the resize moves the root, so the anti-cheat is told it's a server move (TeleportT) with a short ACGrace
-- everywhere, the hub too: one body all the time, so nobody changes size between the hub and a match
-- Studio: ServerStorage.JankBodyTest: "fit" (a Model: the same fix on a stand-in; answers the measure after), "measure"
-- (a Model: its root over its feet, its neck and head, its scales, its front area drawn and hit), "make" (a description
-- table: a stand-in body built from it; rig = "R6" for an R6 one), "guard" (a Model: start the animation guard on it)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")
local DefaultAnims = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("DefaultAnims"))

local ROOT_UP = 3 -- studs: Hitbox.ROOT_UP, the root over the feet on a standard R15 body
local ROOT_OK = 0.25 -- studs either way still counts as the standard body (12 Dec: was 0.45)
local NECK_UP = 4 -- studs: the neck joint over the feet on the standard body (measured 12 Dec: 4.00)
local NECK_OK = 0.15 -- studs either way still counts as the standard neck
local PARTS_FOR_ALL = false -- true: every R15 body gets Roblox's standard torso, arms and legs (RIVALS' rule)
local HEAD = 1.2 -- studs: a standard R15 head's sides
local HEAD_OK = 0.12 -- studs: a head whose biggest side is this close to HEAD is left alone
local SEAT = 0.586 / 1.2 -- a standard head's centre over its neck joint, per stud of the head's height
local SEAT_OK = 0.05 -- studs: a head seated this close to SEAT is left alone
local STANDARD = { HeightScale = 1, WidthScale = 1, DepthScale = 1, HeadScale = 1, BodyTypeScale = 0, ProportionScale = 0 }
local PARTS = { "Torso", "LeftArm", "RightArm", "LeftLeg", "RightLeg" }
local ANIMS = { "IdleAnimation", "WalkAnimation", "RunAnimation", "JumpAnimation", "FallAnimation", "ClimbAnimation", "SwimAnimation" }

-- the root's height over the feet, as the Humanoid stands it (HipHeight + half the root)
local function rootUp(ch: Model): number?
	local hum = ch:FindFirstChildOfClass("Humanoid")
	local root = ch:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not hum or not root then return nil end
	return hum.HipHeight + root.Size.Y / 2
end

-- the joint that holds a part to the part above it, and that joint's rest offset: a Motor6D (C0 * C1^-1) or, on
-- Roblox's newer avatar joints, an AnimationConstraint (its attachments: Attachment0 * Attachment1^-1; this game's
-- R15 bodies have those, measured 12 Dec), as Hitbox's jointOf
local function jointOf(ch: Model, p: BasePart): (BasePart?, CFrame?, Instance?)
	for _, d in ch:GetDescendants() do
		if d:IsA("JointInstance") and (d :: any).Part1 == p and (d :: any).Part0 then
			local j = d :: any
			return j.Part0, j.C0 * j.C1:Inverse(), d
		elseif d:IsA("AnimationConstraint") then
			local a0, a1 = d.Attachment0, d.Attachment1
			if a1 and a0 and a1.Parent == p and a0.Parent and a0.Parent:IsA("BasePart") then
				return a0.Parent :: BasePart, a0.CFrame * a1.CFrame:Inverse(), d
			end
		end
	end
	return nil, nil, nil
end

-- where a part sits in the root's space at rest (its joint chain up to the root), so the animation playing doesn't count
local function restInRoot(ch: Model, part: BasePart): CFrame?
	local root = ch:FindFirstChild("HumanoidRootPart")
	local cf, cur = CFrame.identity, part
	for _ = 1, 8 do
		if cur == root then return cf end
		local up, off = jointOf(ch, cur)
		if not up or not off then return nil end
		cf = off * cf
		cur = up
	end
	return nil
end

-- the neck joint's height over the feet at rest (the UpperTorso's NeckRigAttachment), and the head's centre's
local function neckUp(ch: Model): number?
	local ut = ch:FindFirstChild("UpperTorso") :: BasePart?
	local att = ut and ut:FindFirstChild("NeckRigAttachment") :: Attachment?
	local up = rootUp(ch)
	local cf = ut and restInRoot(ch, ut)
	if not att or not up or not cf then return nil end
	return (cf * att.CFrame).Y + up
end
local function headUp(ch: Model): number?
	local head = ch:FindFirstChild("Head") :: BasePart?
	local up = rootUp(ch)
	local cf = head and restInRoot(ch, head)
	if not up or not cf then return nil end
	return cf.Y + up
end

local function scalesOf(d: HumanoidDescription): { [string]: number }
	local out = {}
	for k in STANDARD do out[k] = (d :: any)[k] end
	return out
end

-- (headFit: the HeadScale this body's head fix chose, which counts as standard)
local function standard(d: HumanoidDescription, headFit: number?): boolean
	for k, v in STANDARD do
		local want = if k == "HeadScale" and headFit then headFit else v
		if math.abs(((d :: any)[k] :: number) - want) > 1e-3 then return false end
	end
	return true
end

-- ------------------------------------------------------------------ the fix
local busy: { [Model]: boolean } = {}
-- put one R15 body back to the standard body. answers what it did: "r6", "ok" (it was standard), or a "+" list of
-- "scaled" (scales), "anims" (animation pack), "parts" (the standard torso/arms/legs too), "head" (head size), "seat"
-- (head height); or nil + why
local function fit(ch: Model): (string?, string?)
	local hum = ch:FindFirstChildOfClass("Humanoid")
	if not hum then return nil, "no humanoid" end
	ch:SetAttribute("HitStd", true)
	if hum.RigType ~= Enum.HumanoidRigType.R15 then
		ch:SetAttribute("HipBase", hum.HipHeight)
		return "r6", nil
	end
	if busy[ch] then return nil, "busy" end
	busy[ch] = true
	local ok, res, why = pcall(function(): (string?, string?)
		local did = {}
		local d = hum:GetAppliedDescription()
		local hf = ch:GetAttribute("HeadFit")
		local change = false
		if not standard(d, if type(hf) == "number" then hf else nil) then
			for k, v in STANDARD do (d :: any)[k] = v end
			ch:SetAttribute("HeadFit", nil)
			change = true
			table.insert(did, "scaled")
		end
		local anims = false
		for _, k in ANIMS do
			if (d :: any)[k] ~= 0 then (d :: any)[k] = 0; anims = true end
		end
		if anims then change = true; table.insert(did, "anims") end
		if change then hum:ApplyDescription(d) end
		local up, nk = rootUp(ch), neckUp(ch)
		if PARTS_FOR_ALL or (up and math.abs(up - ROOT_UP) > ROOT_OK) or (nk and math.abs(nk - NECK_UP) > NECK_OK) then
			local d2 = hum:GetAppliedDescription()
			local own = false
			for _, k in PARTS do
				if (d2 :: any)[k] ~= 0 then (d2 :: any)[k] = 0; own = true end
			end
			if own then -- (already the standard parts: nothing more to swap)
				hum:ApplyDescription(d2)
				table.insert(did, "parts")
			end
		end
		local head = ch:FindFirstChild("Head") :: BasePart?
		if head then
			local s = head.Size
			local big = math.max(s.X, s.Y, s.Z)
			if big > 0.05 and math.abs(big - HEAD) > HEAD_OK then
				local d3 = hum:GetAppliedDescription()
				d3.HeadScale = math.clamp(d3.HeadScale * HEAD / big, 0.25, 3)
				hum:ApplyDescription(d3)
				ch:SetAttribute("HeadFit", hum:GetAppliedDescription().HeadScale)
				table.insert(did, "head")
			end
		end
		-- the seat: the head's own neck joint where a standard head's is for its height (ApplyDescription puts the
		-- package's back, so every fit that applied one seats again). an AnimationConstraint neck follows its
		-- attachment at once; a Motor6D one is rebuilt from the attachments
		head = ch:FindFirstChild("Head") :: BasePart?
		local seat = head and head:FindFirstChild("NeckRigAttachment") :: Attachment?
		if head and seat then
			local want = SEAT * head.Size.Y
			if math.abs(-seat.Position.Y - want) > SEAT_OK then
				seat.Position = Vector3.new(seat.Position.X, -want, seat.Position.Z)
				local _, _, neck = jointOf(ch, head)
				if neck and neck:IsA("Motor6D") then hum:BuildRigFromAttachments() end
				table.insert(did, "seat")
			end
		end
		ch:SetAttribute("HipBase", hum.HipHeight)
		return if #did > 0 then table.concat(did, "+") else "ok", nil
	end)
	busy[ch] = nil
	if not ok then return nil, tostring(res) end
	return res, why
end

local function spawned(p: Player, ch: Model)
	ch:SetAttribute("HitStd", true)
	task.spawn(DefaultAnims.guard, ch)
	-- (the appearance loads after the body: wait for it, ten seconds at most)
	local t0 = os.clock()
	while p.Parent and p.Character == ch and not p:HasAppearanceLoaded() and os.clock() - t0 < 10 do task.wait(0.1) end
	if p.Character ~= ch or not ch.Parent then return end
	for try = 1, 3 do
		local before = rootUp(ch)
		local did, why = fit(ch)
		if did then
			if did ~= "ok" and did ~= "r6" then
				if did ~= "anims" then
					p:SetAttribute("TeleportT", os.clock()) -- (a server move: the anti-cheat starts afresh from here)
					p:SetAttribute("ACGrace", os.clock() + 1.5)
				end
				print(("[jankfire] body size: %s %s (root over feet %.2f -> %.2f) in %.1f s"):format(p.Name, did, before or -1, rootUp(ch) or -1, os.clock() - t0))
			end
			return
		end
		if why == "busy" or p.Character ~= ch or not ch.Parent then return end
		warn(("[jankfire] body size: %s not fitted yet (%s), try %d"):format(p.Name, tostring(why), try))
		task.wait(1)
	end
end

local function added(p: Player)
	p.CharacterAdded:Connect(function(ch: Model) spawned(p, ch) end)
	if p.Character then task.spawn(spawned, p, p.Character) end
end
for _, p in Players:GetPlayers() do task.spawn(added, p) end
Players.PlayerAdded:Connect(added)

-- ------------------------------------------------------------------ Studio tests
if RunService:IsStudio() then
	local Hitbox = require(game:GetService("ReplicatedStorage"):WaitForChild("Jankfire"):WaitForChild("Hitbox")) :: any
	local old = ServerStorage:FindFirstChild("JankBodyTest")
	if old then old:Destroy() end
	local fn = Instance.new("BindableFunction")
	fn.Name = "JankBodyTest"
	local HIT = {
		Head = true, UpperTorso = true, LowerTorso = true, LeftUpperArm = true, LeftLowerArm = true, LeftHand = true,
		RightUpperArm = true, RightLowerArm = true, RightHand = true, LeftUpperLeg = true, LeftLowerLeg = true, LeftFoot = true,
		RightUpperLeg = true, RightLowerLeg = true, RightFoot = true, Torso = true, ["Left Arm"] = true, ["Right Arm"] = true,
		["Left Leg"] = true, ["Right Leg"] = true,
	}
	local function measure(ch: Model): any
		local hum = ch:FindFirstChildOfClass("Humanoid")
		local root = ch:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not hum or not root then return nil end
		-- the feet as the parts have them (the lowest point of any limb) against the box's feet (root less ROOT_UP)
		local low = math.huge
		for _, d in ch:GetDescendants() do
			if d:IsA("BasePart") and d ~= root and d.Parent == ch then
				low = math.min(low, d.Position.Y - d.Size.Y / 2)
			end
		end
		local head = ch:FindFirstChild("Head") :: BasePart?
		local ok, d = pcall(function() return hum:GetAppliedDescription() end)
		-- the front view's drawn area (rest pose: every part's box, the head's round column as its widest side), sq studs;
		-- and the area the guns hit (the same with Hitbox's floor: each part at least Hitbox.STD's when HitStd is on)
		local std = ch:GetAttribute("HitStd") == true
		local pcs, hits = {}, {}
		for _, x in ch:GetChildren() do
			if x:IsA("BasePart") and HIT[x.Name] then
				local c = root.CFrame:PointToObjectSpace(x.Position)
				local size = x.Size
				local mesh = if x.Name == "Head" then x:FindFirstChildOfClass("SpecialMesh") else nil
				if mesh and mesh.MeshType == Enum.MeshType.Head then -- (an R6 head: drawn as a ball of its smallest side, as Hitbox)
					local m0 = math.min(size.X, size.Y, size.Z)
					size = Vector3.new(m0 * mesh.Scale.X, m0 * mesh.Scale.Y, m0 * mesh.Scale.Z)
				end
				local h = size / 2
				local hx = if x.Name == "Head" then math.max(h.X, h.Z) else h.X
				table.insert(pcs, { c.X - hx, c.X + hx, c.Y - h.Y, c.Y + h.Y, x.Name == "Head" })
				local s = if std then Hitbox.STD[x.Name] else nil
				local hy = if s then math.max(h.Y, s.Y / 2) else h.Y
				if s then hx = math.max(hx, s.X / 2) end
				table.insert(hits, { c.X - hx, c.X + hx, c.Y - hy, c.Y + hy, x.Name == "Head" })
			end
		end
		local function area(list: { any }): (number, number)
			local g, body, hd = 0.05, 0, 0
			for x = -4, 4, g do
				for y = -5, 6, g do
					local inB, inH = false, false
					for _, q in list do
						if x >= q[1] and x <= q[2] and y >= q[3] and y <= q[4] then if q[5] then inH = true else inB = true end end
					end
					if inH then hd += 1 elseif inB then body += 1 end
				end
			end
			return body * g * g, hd * g * g
		end
		local body, hd = area(pcs)
		local hitBody, hitHead = area(hits)
		return { rootUp = rootUp(ch), feetGap = (root.Position.Y - ROOT_UP) - low, rig = hum.RigType.Name,
			neckUp = neckUp(ch), headUp = headUp(ch),
			headY = if head then head.Position.Y - low else nil, head = if head then head.Size else nil,
			areaBody = body, areaHead = hd, hitBody = hitBody, hitHead = hitHead, scales = if ok then scalesOf(d) else nil,
			anims = if ok then { jump = d.JumpAnimation, fall = d.FallAnimation, run = d.RunAnimation } else nil,
			hitStd = ch:GetAttribute("HitStd"), hipBase = ch:GetAttribute("HipBase") }
	end
	fn.OnInvoke = function(op: any, a: any): any
		if op == "fit" then
			local did, why = fit(a)
			return { did = did, why = why, after = measure(a) }
		elseif op == "measure" then
			return measure(a)
		elseif op == "make" then
			local d = Instance.new("HumanoidDescription")
			local rig = Enum.HumanoidRigType.R15
			for k, v in (a or {}) :: any do
				if k == "rig" then
					if v == "R6" then rig = Enum.HumanoidRigType.R6 end
				else
					(d :: any)[k] = v
				end
			end
			local m = Players:CreateHumanoidModelFromDescription(d, rig)
			m.Name = "JankBodyStandIn"
			return m
		elseif op == "guard" then
			task.spawn(DefaultAnims.guard, a)
			return true
		end
		return nil
	end
	fn.Parent = ServerStorage
end
