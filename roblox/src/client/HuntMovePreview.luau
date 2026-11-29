--!strict
-- HOUSE HUNT's move pictures (owner, 29 Nov: "ew don't use hands! use like dummies that repeat the motion"): two of the
-- game's training dummies in a ViewportFrame, one doing the move with the SAME clip it plays in game (HuntConfig.ANIMS),
-- the other taking it with a real mocap reaction (the vault's boxing clips, Finishers.SCENE_ANIMS) and knocked back,
-- then both reset and it loops. Quiet grey and white, one accent (the mover's torso).
--   HuntMovePreview.mount(parent, move, opts?) -> { destroy: () -> () }
--     move: "push" | "superpush" | "punch"; opts.freeze = true holds the moment of impact (the product pictures),
--     opts.bg = the backdrop colour, opts.accent = the mover's accent; opts.at = hold the mover's clip at that time
--     (s) and the reaction at opts.rat (the stills' frame, picked from a contact strip in Studio)
-- The dummy is ReplicatedStorage.JankfireHuntIntro.MoveDummy: an R15 the engine made from a plain HumanoidDescription,
-- as the training range's dummies are (server/Dummies.luau), saved there in Edit (HuntBuild.moveDummy). Clips are R15.
-- Owned-for-good locks are elsewhere (HuntClient); this only draws. Shop-gui's HOUSE HUNT entries can mount it too.
-- Gaps (29 Nov): PUSH and SUPER PUSH play the current shove clip, a stand-in until the Mixamo "Push" (#9) download;
-- SUPER PUSH has no wind-up clip of its own in game (the same shove, slower, a bigger knock), so neither does this.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any

local P = {}

local GREY, WHITE, DARK = Color3.fromRGB(150, 154, 160), Color3.fromRGB(214, 216, 220), Color3.fromRGB(70, 74, 80)
local ACCENT = Color3.fromRGB(226, 176, 72)
local HIT_STOMACH, KO_BACK = 81006356768412, 71597412128503 -- (the vault's boxing mocap: bx_27_hit_stomach, bx_29_knocked_out_back)

-- each move: the mover's clip and speed (as HuntMoves.client plays it), the hold at the haymaker's wind-up, where the
-- hit lands as a share of the clip (impact; the punch read off a Studio contact strip, 29 Nov: its fist meets the head at
-- 0.65-0.72), the reaction and where the still holds it (rat), how far the knock carries and lifts (studs), the rest
P.MOVES = {
	push = { clip = "shove", speed = 1.1, impact = 0.45, rat = 0.2, react = HIT_STOMACH, rspeed = 1.3, knock = 2.6, lift = 0.3, rest = 0.9 },
	superpush = { clip = "shove", speed = 0.85, impact = 0.5, rat = 0.25, react = KO_BACK, rspeed = 1.2, knock = 6.5, lift = 1.6, rest = 1.1 },
	punch = { clip = "haymaker", speed = 1.0, hold = 0.35, impact = 0.68, rat = 0.3, react = KO_BACK, rspeed = 1.1, knock = 3.6, lift = 0.6, rest = 1.1 },
}

local function anim(id: number): Animation
	local a = Instance.new("Animation")
	a.AnimationId = "rbxassetid://" .. tostring(id)
	return a
end

local function dummy(torso: Color3): Model?
	local kit = ReplicatedStorage:FindFirstChild(HC.INTRO and HC.INTRO.kit or "")
	local src = kit and kit:FindFirstChild("MoveDummy")
	if not (src and src:IsA("Model")) then return nil end
	local m = src:Clone()
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = d.Name == "HumanoidRootPart"; d.CanCollide = false; d.CanQuery = false; d.CanTouch = false
			local n = d.Name
			d.Color = if n:find("Torso") then torso elseif n:find("Leg") or n:find("Foot") then DARK
				elseif n == "Head" then WHITE else GREY
			d.Material = Enum.Material.SmoothPlastic
		elseif d:IsA("Decal") or d:IsA("Script") or d:IsA("LocalScript") or d:IsA("BodyColors") then
			d:Destroy()
		end
	end
	local hum = m:FindFirstChildOfClass("Humanoid")
	if hum then
		hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
		hum:SetStateEnabled(Enum.HumanoidStateType.Dead, false)
		if not hum:FindFirstChildOfClass("Animator") then Instance.new("Animator").Parent = hum end
	end
	return m
end

function P.mount(parent: GuiObject, move: string, opts: any?): { destroy: () -> () }
	local o = opts or {}
	local cfg = P.MOVES[move] or P.MOVES.push
	local alive = true
	local vf = Instance.new("ViewportFrame")
	vf.Name = "HuntMovePreview"
	vf.Size = UDim2.fromScale(1, 1); vf.BorderSizePixel = 0
	vf.BackgroundColor3 = o.bg or Color3.fromRGB(16, 17, 21); vf.BackgroundTransparency = if o.bg == false then 1 else 0
	vf.Ambient = Color3.fromRGB(150, 152, 158); vf.LightColor = Color3.fromRGB(255, 248, 236); vf.LightDirection = Vector3.new(-0.6, -1, -0.5)
	local wm = Instance.new("WorldModel"); wm.Parent = vf
	local cam = Instance.new("Camera"); cam.FieldOfView = 30; cam.Parent = vf
	vf.CurrentCamera = cam
	vf.Parent = parent
	local handle = { destroy = function() alive = false; vf:Destroy() end }
	local a, b = dummy(o.accent or ACCENT), dummy(GREY)
	if not (a and b) then return handle end
	-- the mover on the left facing right (+x), the one taking it 4.4 studs off facing back (the punch steps in: closer,
	-- they overlapped), seen three-quarter on and close (29 Nov, the Studio strip)
	local A0 = CFrame.new(0, 0, 0) * CFrame.Angles(0, -math.pi / 2, 0)
	local B0 = CFrame.new(4.4, 0, 0) * CFrame.Angles(0, math.pi / 2, 0)
	a:PivotTo(A0); b:PivotTo(B0)
	a.Parent = wm; b.Parent = wm
	-- (29 Nov, Studio v1696: the fixed camera cut both dummies at the frame's edges) framed from the two bodies' boxes,
	-- with the knock-back's room past the one taking it, from the same three-quarter side
	do
		local lo, hi = Vector3.new(math.huge, math.huge, math.huge), Vector3.new(-math.huge, -math.huge, -math.huge)
		for _, m in { a, b } do
			local cf, s = m:GetBoundingBox()
			local half = Vector3.new(math.max(s.X, s.Z), s.Y, math.max(s.X, s.Z)) / 2
			lo = lo:Min(cf.Position - half); hi = hi:Max(cf.Position + half)
		end
		-- (29 Nov, main on the shop's SUPER PUSH loop: the knocked dummy flew out of the frame) room for this move's own
		-- knock and hop, and a knocked-out fall lies a body length further
		hi += Vector3.new(cfg.knock + (if cfg.react == KO_BACK then 3.2 else 0.8), cfg.lift, 0)
		-- fitted to the frame's own shape (a shop tile is wider than a lobby square): every corner of that box inside the
		-- view with a small margin, again whenever the frame changes size
		local c = (lo + hi) / 2
		local fwd = -Vector3.new(3.3, 2.2, 11.5).Unit
		local orient = CFrame.lookAt(Vector3.zero, fwd)
		local right, up = orient.RightVector, orient.UpVector
		local function fit()
			local asz = vf.AbsoluteSize
			local aspect = if asz.Y > 1 then asz.X / asz.Y else 1
			local tv = math.tan(math.rad(cam.FieldOfView / 2)) * 0.9
			local th = tv * aspect
			local need = 0
			for _, px in { lo.X, hi.X } do
				for _, py in { lo.Y, hi.Y } do
					for _, pz in { lo.Z, hi.Z } do
						local d = Vector3.new(px, py, pz) - c
						local z = d:Dot(fwd)
						need = math.max(need, math.abs(d:Dot(right)) / th - z, math.abs(d:Dot(up)) / tv - z)
					end
				end
			end
			cam.CFrame = CFrame.lookAt(c - fwd * need, c)
		end
		fit()
		vf:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	end
	local function track(m: Model, id: number?): AnimationTrack?
		local hum = m:FindFirstChildOfClass("Humanoid")
		local an = hum and hum:FindFirstChildOfClass("Animator")
		if not (an and id) then return nil end
		local ok, t = pcall(function() return an:LoadAnimation(anim(id)) end)
		if ok and t then t.Priority = Enum.AnimationPriority.Action; t.Looped = false; return t end
		return nil
	end
	local R15 = (HC.ANIMS and HC.ANIMS.R15) or {}
	local mover = track(a, R15[cfg.clip])
	local react = track(b, cfg.react)
	local idleA, idleB = track(a, R15.idle), track(b, R15.idle)
	if idleA then idleA.Looped = true; idleA.Priority = Enum.AnimationPriority.Idle end
	if idleB then idleB.Looped = true; idleB.Priority = Enum.AnimationPriority.Idle end
	local bRoot = b:FindFirstChild("HumanoidRootPart") :: BasePart?
	if o.freeze and not o.at and not o.atFrac then o.atFrac = cfg.impact; o.rat = o.rat or cfg.rat end -- (the still: the move's own impact)
	if (o.at or o.atFrac) and mover then
		-- (a still at a chosen moment of the real clips; atFrac = a share of the clip's length)
		task.spawn(function()
			mover:Play(0, 1, 0); if react then react:Play(0, 1, 0) end
			local w0 = os.clock()
			while mover.Length <= 0 and os.clock() - w0 < 5 do RunService.Heartbeat:Wait() end
			for _ = 1, 3 do
				mover.TimePosition = o.at or (o.atFrac * mover.Length)
				if react then react.TimePosition = o.rat or 0.1 end
				RunService.Heartbeat:Wait()
			end
			if bRoot then bRoot.CFrame = B0 + Vector3.new(o.knock or 0.2, 0, 0) end
		end)
		return handle
	end
	task.spawn(function()
		while alive do
			a:PivotTo(A0); b:PivotTo(B0)
			if idleA then idleA:Play(0) end
			if idleB then idleB:Play(0) end
			if not mover then task.wait(1); continue end
			mover:Play(0.1, 1, cfg.speed)
			local t0 = os.clock()
			-- (the punch: the haymaker waits at its wind-up a moment, as a held punch does, then swings)
			if cfg.hold then
				local wa = (HC.ANIMS and HC.ANIMS.windAt) or 0.53
				while alive and mover.TimePosition < wa and os.clock() - t0 < 3 do RunService.Heartbeat:Wait() end
				mover:AdjustSpeed(0); task.wait(cfg.hold); mover:AdjustSpeed(cfg.speed)
				t0 = os.clock() - wa / cfg.speed
			end
			while alive and mover.TimePosition < cfg.impact * mover.Length and mover.IsPlaying do RunService.Heartbeat:Wait() end
			if not alive then break end
			if react then react:Play(0.05, 1, cfg.rspeed) end
			if o.freeze then
				task.wait(0.06)
				mover:AdjustSpeed(0); if react then react:AdjustSpeed(0) end
				if idleA then idleA:AdjustSpeed(0) end
				if idleB then idleB:AdjustSpeed(0) end
				if bRoot then bRoot.CFrame = B0 * CFrame.new(0, cfg.lift * 0.2, -0) + Vector3.new(cfg.knock * 0.08, 0, 0) end
				return
			end
			-- the knock: back along +x with a little hop, over the reaction
			local s0 = os.clock()
			local dur = 0.45 + cfg.knock * 0.03
			while alive and os.clock() - s0 < dur do
				local u = math.clamp((os.clock() - s0) / dur, 0, 1)
				local e = 1 - (1 - u) ^ 3
				if bRoot then bRoot.CFrame = B0 + Vector3.new(cfg.knock * e, cfg.lift * math.sin(math.pi * u), 0) end
				RunService.Heartbeat:Wait()
			end
			task.wait(cfg.rest)
			mover:Stop(0.2); if react then react:Stop(0.25) end
			task.wait(0.3)
		end
	end)
	return handle
end

return P
