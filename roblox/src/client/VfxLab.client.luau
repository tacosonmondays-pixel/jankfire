--!strict
-- THE VFX LAB (the VFX session, 26 Nov 2026): the owner's panel for seeing and testing every anime weapon effect.
-- Studio, or the place's creator only (it draws on this client alone, so no server check is needed). F6 or "/vfx" (F10 is Roblox's graphics quality).
--   every effect: PLAY once, or LOOP (again as soon as it ends)
--   speed: 1x, 0.5x, 0.25x, 0.1x, FREEZE (the effects' own clock: AnimeFx.setTimeScale)
--   tint: the melee weapons' colours
--   DUMMY: a still copy of you, 10 studs ahead, to hit; effects play on it when it's out
--   SWING: L>R and R>L, the slash as your own first-person swing draws it
--   WEAPON SWING (27 Nov): a body that swings each melee weapon as everyone sees a player swing it, the blade's sweep
--   on it; BLADE / CARD switches the sweep and the old camera-facing crescent. Walk round it, or FREEZE and look
-- plain on purpose: no flavour text (the owner's rule)
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local UIS = game:GetService("UserInputService")
local TextChatService = game:GetService("TextChatService")

local me = Players.LocalPlayer
local creator = game.CreatorType == Enum.CreatorType.User and me.UserId > 0 and me.UserId == game.CreatorId
if not (RunService:IsStudio() or creator) then return end

local AnimeFx = require(script.Parent:WaitForChild("AnimeFx")) :: any
local Anims = require(game:GetService("ReplicatedStorage"):WaitForChild("Jankfire"):WaitForChild("Anims")) :: any
local CollectionService = game:GetService("CollectionService")
local Fx = require(script.Parent:WaitForChild("Fx")) :: any -- (the gun's flash and puff)

local TINTS = {
	{ "KATANA", Color3.fromRGB(70, 160, 255) },
	{ "SCYTHE", Color3.fromRGB(62, 230, 200) },
	{ "KNIFE", Color3.fromRGB(200, 208, 220) },
	{ "RED", Color3.fromRGB(235, 60, 50) },
	{ "GOLD", Color3.fromRGB(255, 196, 70) },
	{ "VIOLET", Color3.fromRGB(170, 110, 255) },
}
local tint = TINTS[1][2]
local loops: { [string]: boolean } = {}
local dummy: Model? = nil

local gui = Instance.new("ScreenGui")
gui.Name = "VfxLab"
gui.ResetOnSpawn = false
gui.DisplayOrder = 60
gui.Enabled = false
gui.Parent = me:WaitForChild("PlayerGui")

local frame = Instance.new("ScrollingFrame") -- (the list outgrew a short screen: it scrolls)
frame.Size = UDim2.new(0, 310, 0.86, 0)
frame.Position = UDim2.new(0, 16, 0.07, 0)
frame.CanvasSize = UDim2.new()
frame.AutomaticCanvasSize = Enum.AutomaticSize.Y
frame.ScrollBarThickness = 5
frame.ScrollingDirection = Enum.ScrollingDirection.Y
frame.BackgroundColor3 = Color3.fromRGB(22, 23, 27)
frame.BackgroundTransparency = 0.08
frame.BorderSizePixel = 0
frame.Parent = gui
local pad = Instance.new("UIPadding")
pad.PaddingLeft = UDim.new(0, 10); pad.PaddingRight = UDim.new(0, 10); pad.PaddingTop = UDim.new(0, 10); pad.PaddingBottom = UDim.new(0, 10)
pad.Parent = frame
local list = Instance.new("UIListLayout")
list.Padding = UDim.new(0, 6)
list.SortOrder = Enum.SortOrder.LayoutOrder
list.Parent = frame

local order = 0
local function label(text: string, size: number?): TextLabel
	order += 1
	local t = Instance.new("TextLabel")
	t.Size = UDim2.new(1, 0, 0, size or 18)
	t.BackgroundTransparency = 1
	t.Font = Enum.Font.GothamBold
	t.TextSize = 13
	t.TextColor3 = Color3.fromRGB(150, 154, 165)
	t.TextXAlignment = Enum.TextXAlignment.Left
	t.Text = text
	t.LayoutOrder = order
	t.Parent = frame
	return t
end
local function row(): Frame
	order += 1
	local r = Instance.new("Frame")
	r.Size = UDim2.new(1, 0, 0, 26)
	r.BackgroundTransparency = 1
	r.LayoutOrder = order
	r.Parent = frame
	local l = Instance.new("UIListLayout")
	l.FillDirection = Enum.FillDirection.Horizontal
	l.Padding = UDim.new(0, 4)
	l.Parent = r
	return r
end
local function button(parent: Instance, text: string, w: number, fn: (TextButton) -> ()): TextButton
	local b = Instance.new("TextButton")
	b.Size = UDim2.new(0, w, 1, 0)
	b.BackgroundColor3 = Color3.fromRGB(44, 46, 54)
	b.BorderSizePixel = 0
	b.AutoButtonColor = true
	b.Font = Enum.Font.GothamBold
	b.TextSize = 12
	b.TextColor3 = Color3.fromRGB(230, 232, 238)
	b.Text = text
	b.Parent = parent
	b.MouseButton1Click:Connect(function() fn(b) end)
	return b
end

-- where an effect plays: on the dummy if it's out, else 10 studs ahead at chest height
local function target(): (Vector3, Vector3)
	local cam = workspace.CurrentCamera
	local root = me.Character and me.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local from = if cam then cam.CFrame.Position else Vector3.zero
	if dummy and dummy.Parent then
		local r = dummy:FindFirstChild("HumanoidRootPart") :: BasePart?
		if r then return r.Position + Vector3.new(0, 0.6, 0), from end
	end
	if root and cam then
		local f = Vector3.new(cam.CFrame.LookVector.X, 0, cam.CFrame.LookVector.Z)
		f = if f.Magnitude > 1e-3 then f.Unit else Vector3.new(0, 0, -1)
		return root.Position + f * 10 + Vector3.new(0, 0.6, 0), from
	end
	return from + Vector3.new(0, 0, -10), from
end

-- a first-person swing's tip path, left to right (or back), in camera space: a shallow arc in front
local function fpPath(rtl: boolean): { Vector3 }
	local pts = {}
	for i = 0, 8 do
		local k = i / 8
		local x = -1.6 + 3.2 * k
		if rtl then x = -x end
		local y = 0.35 - 0.9 * (x / 1.6) ^ 2 * 0.5 - 0.25 * k
		table.insert(pts, Vector3.new(x, y, -2.6))
	end
	return pts
end

local alt = false
local function play(kind: string, id: string): number
	local at, from = target()
	if kind == "slash" then
		local root = me.Character and me.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if dummy and dummy.Parent then
			-- seen from outside: the dummy swings at you
			local r = dummy:FindFirstChild("HumanoidRootPart") :: BasePart?
			if r then AnimeFx.bodySlash(r, (from - r.Position).Unit, alt, 9, tint) end
		elseif root then
			local d2 = Vector2.new(if alt then -1 else 1, -0.15)
			AnimeFx.slash(CFrame.new(at), d2.Unit, alt, 3.2, tint, { take = id })
		end
		alt = not alt
	elseif kind == "burst" then AnimeFx.burst(at, 2.4, tint, nil, id)
	elseif kind == "sparks" then AnimeFx.sparks(at, (at - from).Unit * 0.7 + Vector3.new(0, 0.7, 0), 6, tint) -- (away from you, as a hit's)
	elseif kind == "twinkle" then AnimeFx.twinkle(at, 1.6, tint)
	elseif kind == "hit" then AnimeFx.hit(at, from, tint, true, false)
	elseif kind == "impact" then AnimeFx.impactFrame()
	elseif kind == "muzzle" then
		-- side-on: the barrel points across the screen (the jet); facing you: at the camera (the front drawing)
		local cam = workspace.CurrentCamera
		local dir = if id == "muzzle_front" then (from - at).Unit elseif cam then cam.CFrame.RightVector else Vector3.xAxis
		Fx.muzzle(CFrame.lookAt(at, at + dir), false, false, nil)
		return 0.9
	elseif kind == "bullet" then
		-- Fx.impact as a gun calls it, on concrete: the anime pop, the chips and the dust (no hole: nothing is hit)
		local cam = workspace.CurrentCamera
		local n = if id == "pop_wall" and cam then -cam.CFrame.RightVector else Vector3.yAxis
		Fx.impact(at - Vector3.new(0, 1.2, 0), n, nil, Enum.Material.Concrete, { hole = false })
		return 0.6
	elseif kind == "lib" then
		AnimeFx.lib(id, at, 3)
		local l = AnimeFx.LIB[id]
		return if l then l.life else 1
	end
	return 0.6
end

label("VFX LAB", 20).TextColor3 = Color3.fromRGB(235, 236, 240)
for _, e in AnimeFx.LIST do
	local r = row()
	local name = Instance.new("TextLabel")
	name.Size = UDim2.new(0, 150, 1, 0)
	name.BackgroundTransparency = 1
	name.Font = Enum.Font.Gotham
	name.TextSize = 12
	name.TextColor3 = Color3.fromRGB(210, 212, 220)
	name.TextXAlignment = Enum.TextXAlignment.Left
	name.Text = e.label
	name.TextTruncate = Enum.TextTruncate.AtEnd
	name.Parent = r
	button(r, "PLAY", 54, function() play(e.kind, e.id) end)
	button(r, "LOOP", 54, function(b)
		loops[e.id] = not loops[e.id]
		b.BackgroundColor3 = if loops[e.id] then Color3.fromRGB(70, 110, 170) else Color3.fromRGB(44, 46, 54)
		if loops[e.id] then
			task.spawn(function()
				while loops[e.id] and gui.Parent do
					local w = play(e.kind, e.id)
					local t = 0
					while t < w + 0.25 and loops[e.id] do t += task.wait() * math.max(AnimeFx.timeScale(), 0.02) end
				end
			end)
		end
	end)
end

label("FIRST-PERSON SWING")
do
	local r = row()
	button(r, "L > R", 80, function() AnimeFx.ownSlash(fpPath(false), tint) end)
	button(r, "R > L", 80, function() AnimeFx.ownSlash(fpPath(true), tint) end)
end

label("SPEED")
do
	local r = row()
	local speedBtns: { TextButton } = {}
	for _, s in { { "1x", 1 }, { "0.5x", 0.5 }, { "0.25x", 0.25 }, { "0.1x", 0.1 }, { "FREEZE", 0 } } do
		local b = button(r, s[1] :: string, if s[2] == 0 then 62 else 48, function(b)
			AnimeFx.setTimeScale(s[2] :: number)
			Fx.setTimeScale(s[2] :: number)
			for _, o in speedBtns do o.BackgroundColor3 = Color3.fromRGB(44, 46, 54) end
			b.BackgroundColor3 = Color3.fromRGB(70, 110, 170)
		end)
		table.insert(speedBtns, b)
	end
end

label("TINT")
do
	local r = row()
	for _, t in TINTS do
		local b = button(r, "", 40, function() tint = t[2] :: Color3 end)
		b.BackgroundColor3 = t[2] :: Color3
	end
end

label("DUMMY")
do
	local r = row()
	button(r, "PLACE", 80, function()
		if dummy then dummy:Destroy(); dummy = nil end
		local ch = me.Character
		local root = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
		local cam = workspace.CurrentCamera
		if not (ch and root and cam) then return end
		ch.Archivable = true
		local m = ch:Clone()
		ch.Archivable = false
		for _, d in m:GetDescendants() do
			if d:IsA("Script") or d:IsA("LocalScript") or d:IsA("Sound") then d:Destroy()
			elseif d:IsA("BasePart") then d.Anchored = true; d.CanCollide = false; d.CanQuery = false end
		end
		local hum = m:FindFirstChildOfClass("Humanoid")
		if hum then hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None end
		local f = Vector3.new(cam.CFrame.LookVector.X, 0, cam.CFrame.LookVector.Z)
		f = if f.Magnitude > 1e-3 then f.Unit else Vector3.new(0, 0, -1)
		local at = root.Position + f * 10
		m:PivotTo(CFrame.lookAt(at, at - f))
		m.Name = "VfxLabDummy"
		m.Parent = workspace
		dummy = m
	end)
	button(r, "REMOVE", 80, function() if dummy then dummy:Destroy(); dummy = nil end end)
	button(r, "CLEAR FX", 90, function() AnimeFx.clear() end)
end

-- the weapon swing: a copy of you posed by ThirdPerson as a test rig (tagged TPRig, TPWeapon = the weapon; a new
-- TPSwing number swings it), side-on 8 studs ahead, the sweep on the blade it holds
label("WEAPON SWING (walk round it)")
do
	local MELEE = { "katana", "scythe", "knife", "claw", "bread", "slapper", "slipper", "scales" }
	local swingW = "katana"
	local swinger: Model? = nil
	local swingN = 0
	local looping = false
	local function makeSwinger()
		if swinger then swinger:Destroy(); swinger = nil end
		local ch = me.Character
		local root = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
		local cam = workspace.CurrentCamera
		if not (ch and root and cam) then return end
		ch.Archivable = true
		local m = ch:Clone()
		ch.Archivable = false
		for _, d in m:GetDescendants() do
			if d:IsA("Script") or d:IsA("LocalScript") or d:IsA("Sound") then d:Destroy()
			elseif d:IsA("BasePart") then d.Anchored = d.Name == "HumanoidRootPart"; d.CanCollide = false; d.CanQuery = false; d.CanTouch = false end
		end
		for _, n in { "TPGun", "TPGun2" } do local g = m:FindFirstChild(n); if g then g:Destroy() end end
		local hum = m:FindFirstChildOfClass("Humanoid")
		if hum then hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None end
		local f = Vector3.new(cam.CFrame.LookVector.X, 0, cam.CFrame.LookVector.Z)
		f = if f.Magnitude > 1e-3 then f.Unit else Vector3.new(0, 0, -1)
		local at = root.Position + f * 8
		m:PivotTo(CFrame.lookAt(at, at + f:Cross(Vector3.yAxis))) -- (side-on: you see the swing's plane at once)
		m.Name = "VfxLabSwinger"
		m:SetAttribute("TPWeapon", swingW)
		CollectionService:AddTag(m, "TPRig")
		m.Parent = workspace
		swinger = m
	end
	local function swing(): number
		if not swinger or not swinger.Parent then makeSwinger(); task.wait(0.4) end
		local m = swinger
		if not m then return 1 end
		if m:GetAttribute("TPWeapon") ~= swingW then m:SetAttribute("TPWeapon", swingW); task.wait(0.4) end
		swingN += 1
		m:SetAttribute("TPSwing", swingN)
		local an = Anims["swing_" .. swingW]
		local t1 = if an and an.trail then an.trail[1] else 0.08
		local dur = if an and an.trail then math.max(0.12, (an.trail[2] - an.trail[1]) * 1.3) else 0.18
		local wid, n = swingW, swingN
		task.delay(t1, function()
			if not m.Parent then return end
			if AnimeFx.STYLE == "blade" and AnimeFx.bodySweep(m, AnimeFx.tintFor(wid), dur) then return end
			local r = m:FindFirstChild("HumanoidRootPart") :: BasePart?
			if r then AnimeFx.bodySlash(r, r.CFrame.LookVector, n % 2 == 0, AnimeFx.reach(wid), AnimeFx.tintFor(wid)) end
		end)
		return 1.1
	end
	local wBtns: { [string]: TextButton } = {}
	for i = 1, #MELEE, 4 do
		local r = row()
		for j = i, math.min(i + 3, #MELEE) do
			local w = MELEE[j]
			wBtns[w] = button(r, string.upper(w), 66, function(b)
				swingW = w
				for _, o in wBtns do o.BackgroundColor3 = Color3.fromRGB(44, 46, 54) end
				b.BackgroundColor3 = Color3.fromRGB(70, 110, 170)
				if swinger then swinger:SetAttribute("TPWeapon", w) end
			end)
		end
	end
	wBtns.katana.BackgroundColor3 = Color3.fromRGB(70, 110, 170)
	local r = row()
	button(r, "SWING", 70, function() task.spawn(swing) end)
	button(r, "LOOP", 60, function(b)
		looping = not looping
		b.BackgroundColor3 = if looping then Color3.fromRGB(70, 110, 170) else Color3.fromRGB(44, 46, 54)
		if looping then
			task.spawn(function()
				while looping and gui.Parent do
					local w = swing()
					local t = 0
					while t < w and looping do t += task.wait() * math.max(AnimeFx.timeScale(), 0.02) end
				end
			end)
		end
	end)
	button(r, "REMOVE", 76, function() looping = false; if swinger then swinger:Destroy(); swinger = nil end end)
	local r2 = row()
	local styleB: TextButton
	styleB = button(r2, "STYLE: BLADE", 130, function()
		AnimeFx.STYLE = if AnimeFx.STYLE == "blade" then "card" else "blade"
		styleB.Text = "STYLE: " .. string.upper(AnimeFx.STYLE)
	end)
end

-- VFX.LAB TRIAL (27 Nov 2026, main's trial of VFX.LAB, a browser effect editor kept in the vault): two bodies side by
-- side swing the same weapon at once. The LEFT one plays our live effects (the blade sweep and the hit), the RIGHT one
-- plays flipbooks baked in VFX.LAB (uploaded images). Lab only: no live effect changes.
-- The right body's flipbook lies in the blade's plane: each swing samples the blade tip, fits its plane and circle (in
-- the body's own space) and the next swing places the sheet's arc on it (the first swing of a weapon only measures)
label("VFX.LAB TRIAL: OURS left, VFX.LAB right")
do
	local SHEETS: { [string]: { tex: string, h: number, life: number } } = {
		-- (the baked cell: a top view of an arc of mean radius 2 around the pivot, which sits 0.6 below the cell's centre;
		-- the cell is 2 h wide, h = the bake camera's distance * tan 19 degrees)
		katana = { tex = "rbxassetid://75647748106209", h = 8.4 * math.tan(math.rad(19)), life = 0.26 },
		scythe = { tex = "rbxassetid://102968309029301", h = 8.8 * math.tan(math.rad(19)), life = 0.26 },
	}
	local HIT_TEX, HIT_LIFE = "rbxassetid://103114439178777", 0.3
	local BAKE_R, BAKE_OFF = 2, 0.6
	local trialW = "katana"
	local pair: { Model } = {}
	local swingN = 0
	local looping = false
	local cal: { [string]: { c: Vector3, nrm: Vector3, mid: Vector3, r: number } } = {}
	local function fxFolder(): Instance return workspace:FindFirstChild("JankAnimeFx") or workspace end
	local function body(at: Vector3, f: Vector3, name: string): Model?
		local ch = me.Character
		if not ch then return nil end
		ch.Archivable = true
		local m = ch:Clone()
		ch.Archivable = false
		for _, d in m:GetDescendants() do
			if d:IsA("Script") or d:IsA("LocalScript") or d:IsA("Sound") then d:Destroy()
			elseif d:IsA("BasePart") then d.Anchored = d.Name == "HumanoidRootPart"; d.CanCollide = false; d.CanQuery = false; d.CanTouch = false end
		end
		for _, n in { "TPGun", "TPGun2" } do local g = m:FindFirstChild(n); if g then g:Destroy() end end
		local hum = m:FindFirstChildOfClass("Humanoid")
		if hum then hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None end
		m:PivotTo(CFrame.lookAt(at, at + f))
		m.Name = name
		m:SetAttribute("TPWeapon", trialW)
		CollectionService:AddTag(m, "TPRig")
		m.Parent = workspace
		return m
	end
	local function removePair()
		looping = false
		for _, m in pair do m:Destroy() end
		table.clear(pair)
	end
	local function makePair()
		removePair()
		local ch = me.Character
		local root = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
		local cam = workspace.CurrentCamera
		if not (root and cam) then return end
		local f = Vector3.new(cam.CFrame.LookVector.X, 0, cam.CFrame.LookVector.Z)
		f = if f.Magnitude > 1e-3 then f.Unit else Vector3.new(0, 0, -1)
		local right = f:Cross(Vector3.yAxis)
		local c0 = root.Position + f * 12
		-- (side-on, both facing the camera's right: you see each swing's plane; workspace TrialFace = "front" turns them
		-- to face you)
		local face = if workspace:GetAttribute("TrialFace") == "front" then -f else right
		local a = body(c0 - right * 5, face, "VfxLabOurs")
		local b = body(c0 + right * 5, face, "VfxLabTrial")
		if a and b then pair[1] = a; pair[2] = b end
	end
	-- one flat or camera-facing flipbook particle, painted (LightEmission 0, unlit), on the effect clock
	local function emit(cf: CFrame, tex: string, size: number, life: number, flat: boolean, rot: number)
		local p = Instance.new("Part")
		p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.CastShadow = false
		p.Transparency = 1
		p.Size = Vector3.new(0.2, 0.2, 0.2)
		p.CFrame = cf
		p.Name = "VfxLabTrialFx"
		local at = Instance.new("Attachment")
		at.Parent = p
		local e = Instance.new("ParticleEmitter")
		e.Texture = tex
		e.Enabled = false
		pcall(function() (e :: any).FlipbookBlendFrames = false end)
		e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
		e.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
		e.FlipbookFramerate = NumberRange.new(16 / life)
		e.FlipbookStartRandom = false
		e.Lifetime = NumberRange.new(life)
		e.Rotation = NumberRange.new(rot)
		e.RotSpeed = NumberRange.new(0)
		e.Size = NumberSequence.new(size)
		e.LightEmission = 0
		e.LightInfluence = 0
		e.Brightness = 1
		e.LockedToPart = true
		e.TimeScale = AnimeFx.timeScale()
		if flat then
			-- (a flat sheet: perpendicular to its velocity, a crawl along the attachment's look)
			e.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
			e.EmissionDirection = Enum.NormalId.Front
			e.Speed = NumberRange.new(0.01)
			e.SpreadAngle = Vector2.zero
		else
			e.Orientation = Enum.ParticleOrientation.FacingCamera
			e.Speed = NumberRange.new(0)
			e.ZOffset = AnimeFx.nearZ(cf.Position)
		end
		e.Parent = at
		p.Parent = fxFolder()
		e:Emit(1)
		task.delay(life / math.max(AnimeFx.timeScale(), 0.01) + 0.3, function()
			while p.Parent and AnimeFx.timeScale() < 0.01 do task.wait(0.2) end
			p:Destroy()
		end)
	end
	-- the blade's plane and circle from tip samples, in the body's root space. The normal follows the right-hand rule
	-- of the swing (it turns anticlockwise seen from +nrm); the circle is a least-squares (Kasa) fit in that plane
	local function fit(pts: { Vector3 }): { c: Vector3, nrm: Vector3, mid: Vector3, r: number }?
		local n = #pts
		if n < 4 then return nil end
		local area = Vector3.zero
		for i = 2, n - 1 do area += (pts[i] - pts[1]):Cross(pts[i + 1] - pts[1]) end
		if area.Magnitude < 1e-4 then return nil end
		local nrm = area.Unit
		local mean = Vector3.zero
		for _, q in pts do mean += q end
		mean /= n
		local e1 = (pts[n] - pts[1]) - nrm * (pts[n] - pts[1]):Dot(nrm)
		e1 = if e1.Magnitude > 1e-4 then e1.Unit else nrm:Cross(Vector3.yAxis).Unit
		local e2 = nrm:Cross(e1)
		-- x^2 + y^2 + D x + E y + F = 0, least squares: the 3x3 normal equations by Cramer's rule
		local sxx, sxy, sx, syy, sy, sxz, syz, sz = 0, 0, 0, 0, 0, 0, 0, 0
		for _, q in pts do
			local x, y = (q - mean):Dot(e1), (q - mean):Dot(e2)
			local z = -(x * x + y * y)
			sxx += x * x; sxy += x * y; sx += x; syy += y * y; sy += y; sxz += x * z; syz += y * z; sz += z
		end
		local function det(a: number, b: number, c: number, d: number, e: number, f: number, g: number, h: number, i: number): number
			return a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
		end
		local D0 = det(sxx, sxy, sx, sxy, syy, sy, sx, sy, n)
		if math.abs(D0) < 1e-6 then return nil end
		local D = det(sxz, sxy, sx, syz, syy, sy, sz, sy, n) / D0
		local E = det(sxx, sxz, sx, sxy, syz, sy, sx, sz, n) / D0
		local F = det(sxx, sxy, sxz, sxy, syy, syz, sx, sy, sz) / D0
		local cx, cy = -D / 2, -E / 2
		local r2 = cx * cx + cy * cy - F
		if r2 <= 0 then return nil end
		local c = mean + e1 * cx + e2 * cy
		local midP = pts[math.ceil(n / 2)]
		local mid = (midP - c) - nrm * (midP - c):Dot(nrm)
		if mid.Magnitude < 1e-4 then return nil end
		return { c = c, nrm = nrm, mid = mid.Unit, r = math.sqrt(r2) }
	end
	-- the blade tip of a body's held weapon, world space
	local function tipOf(m: Model): Vector3?
		local g = m:FindFirstChild("TPGun")
		local mz = g and g:FindFirstChild("Muzzle", true)
		return if mz and mz:IsA("Attachment") then mz.WorldPosition else nil
	end
	-- the sheet's arc on the measured circle. The bake looks down on an arc that runs clockwise on screen, so it is
	-- seen from -nrm; the particle crawls along the attachment's look (VelocityPerpendicular) and its texture's up is
	-- set by the attachment's up (workspace TrialVel = +-1 and TrialRot (deg) correct either if the probe says so)
	local function trialSweep(m: Model, wid: string)
		local k = cal[wid]
		local s = SHEETS[wid] or SHEETS.katana
		local root = m:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not (k and root) then return end
		local rc = root.CFrame
		local c, nrm, mid = rc:PointToWorldSpace(k.c), rc:VectorToWorldSpace(k.nrm), rc:VectorToWorldSpace(k.mid)
		local sc = k.r / BAKE_R
		local vel = (tonumber(workspace:GetAttribute("TrialVel")) or 1) * -nrm
		local centre = c + mid * (BAKE_OFF * sc)
		local cf = CFrame.lookAt(centre, centre + vel, mid)
		emit(cf, s.tex, s.h * sc, s.life, true, tonumber(workspace:GetAttribute("TrialRot")) or 0)
	end
	local function swingPair()
		if #pair < 2 or not pair[1].Parent or not pair[2].Parent then makePair(); task.wait(0.5) end
		if #pair < 2 then return end
		local A, B = pair[1], pair[2]
		for _, m in pair do
			if m:GetAttribute("TPWeapon") ~= trialW then m:SetAttribute("TPWeapon", trialW); task.wait(0.4) end
		end
		swingN += 1
		A:SetAttribute("TPSwing", swingN)
		B:SetAttribute("TPSwing", swingN)
		local wid = trialW
		local an = Anims["swing_" .. wid]
		local t1 = if an and an.trail then an.trail[1] else 0.08
		local dur = if an and an.trail then math.max(0.12, (an.trail[2] - an.trail[1]) * 1.3) else 0.18
		local tint = AnimeFx.tintFor(wid)
		task.delay(t1, function()
			if A.Parent then AnimeFx.bodySweep(A, tint, dur) end
			if B.Parent and cal[wid] then trialSweep(B, wid) end
			-- B's tip, sampled over the cut, measures the plane for the next swing (on the effect clock)
			local pts: { Vector3 } = {}
			local rb = B:FindFirstChild("HumanoidRootPart") :: BasePart?
			local t = 0
			while t < dur and B.Parent do
				local p = tipOf(B)
				if p and rb then table.insert(pts, rb.CFrame:PointToObjectSpace(p)) end
				t += task.wait() * math.max(AnimeFx.timeScale(), 0.02)
			end
			local k = fit(pts)
			if k then
				cal[wid] = k
				-- (tests: the fitted circle and how far the tip swept round it, degrees)
				local u0, u1 = pts[1] - k.c, pts[#pts] - k.c
				u0 -= k.nrm * u0:Dot(k.nrm); u1 -= k.nrm * u1:Dot(k.nrm)
				local sw = if u0.Magnitude > 1e-4 and u1.Magnitude > 1e-4 then math.deg(math.acos(math.clamp(u0.Unit:Dot(u1.Unit), -1, 1))) else 0
				workspace:SetAttribute("TrialCal_" .. wid, string.format("r=%.2f sweep=%.0f n=%d", k.r, sw, #pts))
			end
		end)
		-- the hit, halfway through the cut, at each body's blade tip
		task.delay(t1 + dur * 0.5, function()
			local pa = if A.Parent then tipOf(A) else nil
			local pb = if B.Parent then tipOf(B) else nil
			local ra, rb = A:FindFirstChild("HumanoidRootPart") :: BasePart?, B:FindFirstChild("HumanoidRootPart") :: BasePart?
			if pa and ra then AnimeFx.hit(pa, ra.Position, tint, false, false, false) end
			if pb and rb then
				local cam = workspace.CurrentCamera
				local at = pb
				if cam then
					local toCam = cam.CFrame.Position - at
					if toCam.Magnitude > 2.5 then at += toCam.Unit * 1.4 end -- (as ours: drawn on the side facing you)
				end
				emit(CFrame.new(at), HIT_TEX, 2.4, HIT_LIFE, false, math.random(0, 359))
			end
		end)
	end
	local r = row()
	local wb: { [string]: TextButton } = {}
	for _, w in { "katana", "scythe" } do
		wb[w] = button(r, string.upper(w), 70, function(b)
			trialW = w
			for _, o in wb do o.BackgroundColor3 = Color3.fromRGB(44, 46, 54) end
			b.BackgroundColor3 = Color3.fromRGB(70, 110, 170)
			for _, m in pair do m:SetAttribute("TPWeapon", w) end
		end)
	end
	wb.katana.BackgroundColor3 = Color3.fromRGB(70, 110, 170)
	button(r, "PAIR", 54, function() makePair() end)
	local r2 = row()
	button(r2, "SWING", 70, function() task.spawn(swingPair) end)
	button(r2, "LOOP", 60, function(b)
		looping = not looping
		b.BackgroundColor3 = if looping then Color3.fromRGB(70, 110, 170) else Color3.fromRGB(44, 46, 54)
		if looping then
			task.spawn(function()
				while looping and gui.Parent do
					swingPair()
					local t = 0
					while t < 1.6 and looping do t += task.wait() * math.max(AnimeFx.timeScale(), 0.02) end -- (1.6 s apart: always the first cut, never the backhand)
				end
			end)
		end
	end)
	button(r2, "REMOVE", 76, removePair)
	-- (tests: workspace TrialMake = n makes the pair (TrialWeapon picks katana / scythe); TrialSwing = n swings it once)
	workspace:GetAttributeChangedSignal("TrialSwing"):Connect(function() task.spawn(swingPair) end)
	workspace:GetAttributeChangedSignal("TrialMake"):Connect(function()
		local w = workspace:GetAttribute("TrialWeapon")
		if type(w) == "string" and SHEETS[w] then trialW = w end
		makePair()
	end)
	-- the probe (tests): one flat trial sheet 10 studs ahead, look = TrialProbeLook, up = TrialProbeUp, held for 8 s
	workspace:GetAttributeChangedSignal("TrialProbe"):Connect(function()
		local cam = workspace.CurrentCamera
		if not cam then return end
		local look = workspace:GetAttribute("TrialProbeLook")
		local up = workspace:GetAttribute("TrialProbeUp")
		local at = cam.CFrame.Position + cam.CFrame.LookVector * 10
		local lv = if typeof(look) == "Vector3" then look else -cam.CFrame.LookVector
		local uv = if typeof(up) == "Vector3" then up else Vector3.yAxis
		emit(CFrame.lookAt(at, at + lv, uv), SHEETS.katana.tex, 3, 8, true, tonumber(workspace:GetAttribute("TrialRot")) or 0)
	end)
end

-- KICKS (4 Dec 2026, main for the owner: "Can there be a small vfx when kicking?"): KickFx's three hits on a pair of
-- copies of you, side-on 12 studs ahead, the hit travelling to the right. KICK: the left body flies in and plays the
-- drop kick's mocap (Config.hook.kickAnims) on contact, as Move.client does; REEL STRIKE: it closes in with the katana
-- and swings (the swing's sweep drawn as Arsenal draws anyone's, then the hit); BACKSTAB: it steps in behind with the
-- knife. The right body is knocked as the server would. Tests: workspace KickLab = "<kind>#n" plays one; KickLabAt (a
-- Vector3) and KickLabF (the camera's flat look) place the pair; KickLabOwn = true plays it as your own hit
label("KICKS (KickFx)")
do
	local TweenService = game:GetService("TweenService")
	local Config = require(game:GetService("ReplicatedStorage"):WaitForChild("Jankfire"):WaitForChild("Config")) :: any
	local KickFx = require(script.Parent:WaitForChild("KickFx")) :: any
	local kpair: { Model } = {}
	local busy = false
	local kloop = false
	local swingN = 0
	local function kbody(name: string, weapon: string?): Model?
		local ch = me.Character
		if not ch then return nil end
		ch.Archivable = true
		local m = ch:Clone()
		ch.Archivable = false
		for _, d in m:GetDescendants() do
			if d:IsA("Script") or d:IsA("LocalScript") or d:IsA("Sound") then d:Destroy()
			elseif d:IsA("BasePart") then d.Anchored = d.Name == "HumanoidRootPart"; d.CanCollide = false; d.CanQuery = false; d.CanTouch = false end
		end
		for _, n in { "TPGun", "TPGun2", "HeldWeapon" } do local g = m:FindFirstChild(n); if g then g:Destroy() end end
		local hum = m:FindFirstChildOfClass("Humanoid")
		if hum then hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None end
		m.Name = name
		if weapon then m:SetAttribute("TPWeapon", weapon); CollectionService:AddTag(m, "TPRig") end
		m.Parent = workspace
		return m
	end
	local function removeK()
		for _, m in kpair do m:Destroy() end
		table.clear(kpair)
	end
	local function knock(r: BasePart, way: Vector3, dist: number, ka: number)
		local c0 = r.CFrame
		TweenService:Create(r, TweenInfo.new(0.22 / ka, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
			{ CFrame = c0 + way * dist + Vector3.new(0, dist * 0.35, 0) }):Play()
		task.delay(0.9 / ka, function()
			if r.Parent then TweenService:Create(r, TweenInfo.new(0.3 / ka), { CFrame = c0 }):Play() end
		end)
	end
	local function run(kind: string)
		if busy then return end
		busy = true
		removeK()
		local root = me.Character and me.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		local cam = workspace.CurrentCamera
		if not (root and cam) then busy = false; return end
		local fA, aA = workspace:GetAttribute("KickLabF"), workspace:GetAttribute("KickLabAt")
		local f = if typeof(fA) == "Vector3" then fA else Vector3.new(cam.CFrame.LookVector.X, 0, cam.CFrame.LookVector.Z)
		f = if f.Magnitude > 1e-3 then f.Unit else Vector3.new(0, 0, -1)
		local c = if typeof(aA) == "Vector3" then aA else root.Position + f * 12
		local right = f:Cross(Vector3.yAxis)
		local weapon = if kind == "reelstrike" then "katana" elseif kind == "backstab" then "knife" else nil
		local A, B = kbody("VfxLabKicker", weapon), kbody("VfxLabKicked", nil)
		if not (A and B) then busy = false; return end
		kpair[1], kpair[2] = A, B
		local bAt = c + right * 2.5
		local gap = if kind == "kick" then Config.hook.kickContact elseif kind == "reelstrike" then 3.2 else 2.4
		local from = bAt - right * (if kind == "backstab" then 5 else 9)
		local to = bAt - right * gap
		B:PivotTo(CFrame.lookAt(bAt, bAt + (if kind == "backstab" then right else -right)))
		A:PivotTo(CFrame.lookAt(from, from + right))
		task.wait(if weapon then 0.7 else 0.3) -- (ThirdPerson builds the blade)
		local ka = math.max(AnimeFx.timeScale(), 0.02)
		local ar = A:FindFirstChild("HumanoidRootPart") :: BasePart
		local br = B:FindFirstChild("HumanoidRootPart") :: BasePart
		local own = workspace:GetAttribute("KickLabOwn") == true
		local tw = TweenService:Create(ar, TweenInfo.new((if kind == "kick" then 0.14 else 0.22) / ka, Enum.EasingStyle.Linear),
			{ CFrame = CFrame.lookAt(to, to + right) })
		tw:Play()
		tw.Completed:Wait()
		if kind == "kick" then
			local ids = Config.hook.kickAnims and Config.hook.kickAnims.drop
			local hum = A:FindFirstChildOfClass("Humanoid")
			local an = hum and hum:FindFirstChildOfClass("Animator")
			if ids and hum and an then
				local a = Instance.new("Animation")
				a.AnimationId = "rbxassetid://" .. tostring(if hum.RigType == Enum.HumanoidRigType.R6 then ids.r6 else ids.r15)
				local ok, tr = pcall(function() return (an :: Animator):LoadAnimation(a) end)
				if ok and tr then tr.Priority = Enum.AnimationPriority.Action4; tr.Looped = false; tr:Play(0.05, 1, ka) end
			end
			KickFx.play("kick", A, B, nil, right, { own = own })
			task.delay(KickFx.FOOT_T / ka, function()
				if br.Parent then knock(br, right, 2.6, ka) end
				-- the kicker's bounce off them (Config.hook.kickBack / kickHop)
				if ar.Parent then
					local c0 = ar.CFrame
					TweenService:Create(ar, TweenInfo.new(0.28 / ka, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
						{ CFrame = c0 - right * 1.4 + Vector3.new(0, 0.7, 0) }):Play()
					task.delay(0.3 / ka, function()
						if ar.Parent then TweenService:Create(ar, TweenInfo.new(0.25 / ka, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { CFrame = c0 - right * 1.8 }):Play() end
					end)
				end
			end)
		else
			local wid = weapon :: string
			swingN += 1
			A:SetAttribute("TPSwing", swingN)
			local an = Anims["swing_" .. wid]
			local t1 = if an and an.trail then an.trail[1] else 0.08
			local dur = if an and an.trail then math.max(0.12, (an.trail[2] - an.trail[1]) * 1.3) else 0.18
			task.delay(t1 / ka, function()
				if A.Parent then AnimeFx.bodySweep(A, AnimeFx.tintFor(wid), dur) end -- (the swing's own, as Arsenal draws it)
			end)
			task.delay((t1 + dur * 0.5) / ka, function()
				if not B.Parent then return end
				KickFx.play(kind, A, B, nil, right, { own = own })
				knock(br, right, if kind == "reelstrike" then 1.6 else 0.6, ka)
			end)
		end
		task.delay(1.6 / ka, function() busy = false end)
	end
	local r = row()
	button(r, "KICK", 62, function() task.spawn(run, "kick") end)
	button(r, "REEL STRIKE", 104, function() task.spawn(run, "reelstrike") end)
	button(r, "BACKSTAB", 92, function() task.spawn(run, "backstab") end)
	local r2 = row()
	button(r2, "LOOP ALL", 90, function(b)
		kloop = not kloop
		b.BackgroundColor3 = if kloop then Color3.fromRGB(70, 110, 170) else Color3.fromRGB(44, 46, 54)
		if kloop then
			task.spawn(function()
				local kinds = { "kick", "reelstrike", "backstab" }
				local i = 0
				while kloop and gui.Parent do
					i = i % 3 + 1
					run(kinds[i])
					local t = 0
					while t < 2.4 and kloop do t += task.wait() * math.max(AnimeFx.timeScale(), 0.02) end
				end
			end)
		end
	end)
	button(r2, "REMOVE", 76, function() kloop = false; removeK() end)
	workspace:GetAttributeChangedSignal("KickLab"):Connect(function()
		local v = workspace:GetAttribute("KickLab")
		local kind = if type(v) == "string" then string.match(v, "^(%a+)") else nil
		if kind == "kick" or kind == "reelstrike" or kind == "backstab" then task.spawn(run, kind)
		elseif kind == "remove" then removeK() end
	end)
end

-- REEL (4 Dec 2026, main for the owner: the super reel "to show real speed"): ReelFx's two views. SIDE: a copy of you
-- reels along a rope to a point 40 studs off at the reel's speed, seen from where you stand (ReelFx.watch: the streaks,
-- the trail, the taut rope's flutter, the sounds out in the world). FIRST PERSON: the camera flies the same reel from
-- your eyes (ReelFx.start / update / stop: the focus lines, the FOV push, the rush, the thump; SpeedLines' own lines and
-- FOV kick through its SpeedLinesTest, as the real speed draws them). PULL: the slower rope pull-in. Tests: workspace
-- ReelLab = "side_super#n" / "fp_super#n" / "side_pull#n" / "fp_pull#n"; ReelLabAt / ReelLabF place the side view
label("REEL (ReelFx)")
do
	local TweenService = game:GetService("TweenService")
	local Config = require(game:GetService("ReplicatedStorage"):WaitForChild("Jankfire"):WaitForChild("Config")) :: any
	local ReelFx = require(script.Parent:WaitForChild("ReelFx")) :: any
	local busy = false
	local function speedOf(kind: string): number
		return if kind == "super" then Config.hook.reelSpeed else Config.hook.reelSpeed * 0.45
	end
	local function side(kind: string)
		local root = me.Character and me.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		local cam = workspace.CurrentCamera
		if not (root and cam and me.Character) then return end
		local fA, aA = workspace:GetAttribute("ReelLabF"), workspace:GetAttribute("ReelLabAt")
		local f = if typeof(fA) == "Vector3" then fA else Vector3.new(cam.CFrame.LookVector.X, 0, cam.CFrame.LookVector.Z)
		f = if f.Magnitude > 1e-3 then f.Unit else Vector3.new(0, 0, -1)
		local c = if typeof(aA) == "Vector3" then aA else root.Position + f * 16
		local right = f:Cross(Vector3.yAxis)
		local from, to = c - right * 20, c + right * 20 + Vector3.new(0, 5, 0)
		local anchor = Instance.new("Part")
		anchor.Name = "ReelLabAnchor"; anchor.Anchored = true; anchor.CanCollide = false; anchor.CanQuery = false
		anchor.Size = Vector3.new(0.8, 0.8, 0.8); anchor.Color = Color3.fromRGB(90, 94, 102); anchor.CFrame = CFrame.new(to + right * 0.6)
		anchor.Parent = workspace
		local ch = me.Character :: Model
		ch.Archivable = true
		local m = ch:Clone()
		ch.Archivable = false
		for _, d in m:GetDescendants() do
			if d:IsA("Script") or d:IsA("LocalScript") or d:IsA("Sound") then d:Destroy()
			elseif d:IsA("BasePart") then d.Anchored = d.Name == "HumanoidRootPart"; d.CanCollide = false; d.CanQuery = false; d.CanTouch = false end
		end
		for _, n in { "TPGun", "TPGun2", "HeldWeapon" } do local g = m:FindFirstChild(n); if g then g:Destroy() end end
		local hum = m:FindFirstChildOfClass("Humanoid")
		if hum then hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None end
		m.Name = "ReelLabBody"
		m:PivotTo(CFrame.lookAt(from, to))
		m.Parent = workspace
		local hand = (m:FindFirstChild("RightHand") or m:FindFirstChild("Right Arm")) :: BasePart?
		local a0 = Instance.new("Attachment"); a0.Parent = hand or m:FindFirstChild("HumanoidRootPart")
		local a1 = Instance.new("Attachment"); a1.Parent = anchor
		local rope = Instance.new("Beam")
		rope.Name = "ReelLabRope_ReelLabBody"; rope.Attachment0, rope.Attachment1 = a0, a1
		rope.Width0, rope.Width1 = 0.25, 0.25; rope.FaceCamera = true; rope.Segments = 1
		rope.Color = ColorSequence.new(Color3.fromRGB(236, 238, 242), Color3.fromRGB(176, 182, 192)); rope.LightEmission = 0.3
		rope.Parent = workspace.Terrain
		task.wait(0.35)
		local ka = math.max(AnimeFx.timeScale(), 0.02)
		ReelFx.watch(m, kind, to, 3 / ka)
		local r = m:FindFirstChild("HumanoidRootPart") :: BasePart
		local d = (to - from).Magnitude - 2.5
		local tw = TweenService:Create(r, TweenInfo.new(d / speedOf(kind) / ka, Enum.EasingStyle.Linear),
			{ CFrame = CFrame.lookAt(from + (to - from).Unit * d, to) })
		tw:Play()
		tw.Completed:Wait()
		ReelFx.unwatch(m, true)
		rope:Destroy()
		task.delay(1.2 / ka, function() m:Destroy(); anchor:Destroy() end)
	end
	local function fp(kind: string)
		local cam = workspace.CurrentCamera
		if not cam then return end
		local start = cam.CFrame
		local look = start.LookVector
		local params = RaycastParams.new()
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = { me.Character :: any }
		local hit = workspace:Raycast(start.Position, look * 60, params)
		local point = if hit and hit.Distance > 12 then hit.Position - look * 2 else start.Position + look * 45
		local ka = math.max(AnimeFx.timeScale(), 0.02)
		local spd = speedOf(kind)
		local pos, v = start.Position, 0
		local done = false
		ReelFx.LAB_FP = true
		ReelFx.start(kind, point)
		RunService:BindToRenderStep("JankReelLabCam", Enum.RenderPriority.Last.Value + 5, function(dt: number)
			local t = dt * ka
			if not done then
				v = math.min(spd, v + spd * t * 10)
				local to = point - pos
				if to.Magnitude - 2.5 <= v * t + 1e-3 then
					-- (there this frame, 2.5 short exactly. 4 Dec: stepping to exactly 2.5 left a float hair over it, which
					-- never counted as arrived, and the reel ran on)
					if to.Magnitude > 2.5 then pos = point - to.Unit * 2.5 end
					done = true
					v = 0
				else
					pos += to.Unit * v * t
				end
				ReelFx.update(v, point)
				if RunService:IsStudio() then me:SetAttribute("SpeedLinesTest", if v > 1 then v / 3 else nil) end
			end
			cam.CFrame = CFrame.new(pos) * start.Rotation
		end)
		while not done do task.wait() end
		ReelFx.stop(true)
		me:SetAttribute("SpeedLinesTest", nil)
		local t = 0
		while t < 0.7 do t += task.wait() * ka end
		RunService:UnbindFromRenderStep("JankReelLabCam")
		ReelFx.LAB_FP = false
	end
	local function go(view: string, kind: string)
		if busy then return end
		busy = true
		local ok, err = pcall(if view == "fp" then fp else side, kind)
		if not ok then warn("[jankfire] the lab's reel: " .. tostring(err)); pcall(function() RunService:UnbindFromRenderStep("JankReelLabCam") end); ReelFx.LAB_FP = false end
		busy = false
	end
	local r = row()
	button(r, "SIDE SUPER", 96, function() task.spawn(go, "side", "super") end)
	button(r, "SIDE PULL", 90, function() task.spawn(go, "side", "pull") end)
	local r2 = row()
	button(r2, "1ST SUPER", 96, function() task.spawn(go, "fp", "super") end)
	button(r2, "1ST PULL", 90, function() task.spawn(go, "fp", "pull") end)
	workspace:GetAttributeChangedSignal("ReelLab"):Connect(function()
		local v = workspace:GetAttribute("ReelLab")
		local view, kind = nil, nil
		if type(v) == "string" then view, kind = string.match(v, "^(%a+)_(%a+)") end
		if (view == "side" or view == "fp") and (kind == "super" or kind == "pull") then task.spawn(go, view :: string, kind :: string) end
	end)
end

-- ANGEL FEATHERS AND PETALS, before / after (4 Dec 2026; the owner: "For angel skins make the white with glow particles
-- and angelic looking!!"; the art redrawn in our style from CC0 / public-domain pieces by
-- tools/roblox/vfx/angel/feathers_petals.py). Lab only: no live effect changes until the owner has seen it.
--   SERAPH: two bodies holding the Seraph Rifle as anyone sees it (its own idle effects, Fx.skinIdle); the RIGHT one's
--     feathers are the new ones (the flutter sheet, a little glow) with soft white motes rising off the same points
--   FEATHERS / PETALS: a column of the old code-drawn sprite (LEFT) beside the new set (RIGHT): feathers = the
--     flutter + the variants, motes, a few sparkles and now and then the gold one; petals = the flutter + the variants
-- Tests: workspace FeatherLab = "seraph#n" / "feathers#n" / "petals#n" / "remove"; FeatherLabAt / FeatherLabF place it;
-- FeatherLabBoost = a number multiplies the Seraph's feather rate on both bodies (to see more of them at once)
label("ANGEL FEATHERS + PETALS (before / after)")
do
	local OLD_FEATHER, OLD_PETAL = "rbxassetid://92745845385867", "rbxassetid://72396403976507"
	local NEW = {
		feather = "rbxassetid://80743277350823", feathers2 = "rbxassetid://127277551755708",
		flutter = "rbxassetid://106944801967766", gold = "rbxassetid://90621841334920",
		petal = "rbxassetid://111850237041226", petals2 = "rbxassetid://133472231764579",
		petalFlutter = "rbxassetid://80930324137310",
		glow = "rbxassetid://107753175681578", sparkle = "rbxassetid://118739981349944",
	}
	local made: { Instance } = {}
	local function clearAll() for _, m in made do m:Destroy() end; table.clear(made) end
	local function NS(...: number): NumberSequence
		local a = { ... }
		local k = {}
		for i = 1, #a, 2 do table.insert(k, NumberSequenceKeypoint.new(a[i], a[i + 1])) end
		return NumberSequence.new(k)
	end
	local function place()
		local root = me.Character and me.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		local cam = workspace.CurrentCamera
		if not (root and cam) then return nil end
		local fA, aA = workspace:GetAttribute("FeatherLabF"), workspace:GetAttribute("FeatherLabAt")
		local f = if typeof(fA) == "Vector3" then fA else Vector3.new(cam.CFrame.LookVector.X, 0, cam.CFrame.LookVector.Z)
		f = if f.Magnitude > 1e-3 then f.Unit else Vector3.new(0, 0, -1)
		local c = if typeof(aA) == "Vector3" then aA else root.Position + f * 9
		return c, f, f:Cross(Vector3.yAxis)
	end
	local function tag(at: Vector3, text: string)
		local p = Instance.new("Part")
		p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.Transparency = 1; p.Size = Vector3.new(0.2, 0.2, 0.2)
		p.CFrame = CFrame.new(at); p.Parent = workspace
		local g = Instance.new("BillboardGui")
		g.Size = UDim2.fromOffset(120, 26); g.AlwaysOnTop = true; g.Parent = p
		local t = Instance.new("TextLabel")
		t.Size = UDim2.fromScale(1, 1); t.BackgroundTransparency = 0.3; t.BackgroundColor3 = Color3.fromRGB(22, 23, 27)
		t.TextColor3 = Color3.new(1, 1, 1); t.Font = Enum.Font.GothamBold; t.TextSize = 15; t.Text = text; t.Parent = g
		table.insert(made, p)
	end
	local function column(at: Vector3): Part
		local p = Instance.new("Part")
		p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.Transparency = 1; p.Size = Vector3.new(2.6, 0.2, 2.6)
		p.CFrame = CFrame.new(at); p.Parent = workspace
		table.insert(made, p)
		return p
	end
	local function em(parent: Instance, o: { [string]: any }): ParticleEmitter
		local e = Instance.new("ParticleEmitter")
		e.LightInfluence = 0.5; e.Brightness = 1; e.SpreadAngle = Vector2.new(180, 180); e.Drag = 2.5
		for k, v in o do (e :: any)[k] = v end
		pcall(function() (e :: any).FlipbookBlendFrames = false end)
		e.Parent = parent
		return e
	end
	local FALL = { Speed = NumberRange.new(0.3, 0.8), Acceleration = Vector3.new(0, -0.55, 0), Lifetime = NumberRange.new(3.2, 4.2),
		Rotation = NumberRange.new(0, 360), Transparency = NS(0, 1, 0.12, 0.05, 0.8, 0.1, 1, 1) }
	local function with(a: { [string]: any }, b: { [string]: any }): { [string]: any }
		local o = table.clone(a)
		for k, v in b do o[k] = v end
		return o
	end
	local WHITE = ColorSequence.new(Color3.fromRGB(250, 246, 236))
	local PINK = ColorSequence.new(Color3.fromRGB(233, 183, 195), Color3.fromRGB(246, 221, 227))
	local function feathers()
		clearAll()
		local c, _, right = place()
		if not c then return end
		local L, R = column(c - right * 3.2 + Vector3.new(0, 5, 0)), column(c + right * 3.2 + Vector3.new(0, 5, 0))
		tag(c - right * 3.2 + Vector3.new(0, 6.2, 0), "BEFORE"); tag(c + right * 3.2 + Vector3.new(0, 6.2, 0), "AFTER")
		em(L, with(FALL, { Texture = OLD_FEATHER, Color = WHITE, Size = NumberSequence.new(0.6), LightInfluence = 0.6,
			LightEmission = 0.15, RotSpeed = NumberRange.new(-90, 90), Rate = 9 }))
		-- the new: the flutter (each one turning on its own clock) and the variants, a slow tumble, a little glow
		em(R, with(FALL, { Texture = NEW.flutter, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4,
			FlipbookMode = Enum.ParticleFlipbookMode.Loop, FlipbookFramerate = NumberRange.new(8, 13), FlipbookStartRandom = true,
			Color = WHITE, Size = NumberSequence.new(0.6), LightInfluence = 0.4, LightEmission = 0.35, RotSpeed = NumberRange.new(-35, 35), Rate = 6 }))
		em(R, with(FALL, { Texture = NEW.feathers2, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid2x2,
			FlipbookMode = Enum.ParticleFlipbookMode.Loop, FlipbookFramerate = NumberRange.new(0), FlipbookStartRandom = true,
			Color = WHITE, Size = NumberSequence.new(0.6), LightInfluence = 0.4, LightEmission = 0.35, RotSpeed = NumberRange.new(-35, 35), Rate = 3 }))
		em(R, with(FALL, { Texture = NEW.gold, Color = ColorSequence.new(Color3.new(1, 1, 1)), Size = NumberSequence.new(0.6),
			LightInfluence = 0.3, LightEmission = 0.45, RotSpeed = NumberRange.new(-35, 35), Rate = 0.4 }))
		-- the glow round them: soft motes drifting up and fading, and a few small sparkles
		em(R, { Texture = NEW.glow, Color = ColorSequence.new(Color3.fromRGB(255, 242, 210)), LightInfluence = 0, LightEmission = 1,
			Brightness = 2, Size = NS(0, 0, 0.25, 0.2, 0.8, 0.18, 1, 0), Transparency = NumberSequence.new(0.2),
			Lifetime = NumberRange.new(1.6, 2.6), Speed = NumberRange.new(0.1, 0.4), Acceleration = Vector3.new(0, 0.35, 0), Rate = 10 })
		em(R, { Texture = NEW.sparkle, Color = ColorSequence.new(Color3.fromRGB(255, 246, 226)), LightInfluence = 0, LightEmission = 1,
			Brightness = 2, Size = NS(0, 0, 0.35, 0.22, 1, 0), Transparency = NumberSequence.new(0.1), Lifetime = NumberRange.new(0.5, 0.75),
			Speed = NumberRange.new(0.05, 0.2), Acceleration = Vector3.new(0, 0.25, 0), Rotation = NumberRange.new(-15, 15),
			RotSpeed = NumberRange.new(-40, 40), Rate = 3 })
	end
	local function petals()
		clearAll()
		local c, _, right = place()
		if not c then return end
		local L, R = column(c - right * 3.2 + Vector3.new(0, 5, 0)), column(c + right * 3.2 + Vector3.new(0, 5, 0))
		tag(c - right * 3.2 + Vector3.new(0, 6.2, 0), "BEFORE"); tag(c + right * 3.2 + Vector3.new(0, 6.2, 0), "AFTER")
		local P = with(FALL, { Acceleration = Vector3.new(0, -0.45, 0), Color = PINK, Size = NumberSequence.new(0.42),
			LightInfluence = 0.7, LightEmission = 0.1, RotSpeed = NumberRange.new(-120, 120) })
		em(L, with(P, { Texture = OLD_PETAL, Rate = 10 }))
		em(R, with(P, { Texture = NEW.petalFlutter, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4,
			FlipbookMode = Enum.ParticleFlipbookMode.Loop, FlipbookFramerate = NumberRange.new(10, 15), FlipbookStartRandom = true,
			RotSpeed = NumberRange.new(-60, 60), Rate = 6 }))
		em(R, with(P, { Texture = NEW.petals2, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid2x2,
			FlipbookMode = Enum.ParticleFlipbookMode.Loop, FlipbookFramerate = NumberRange.new(0), FlipbookStartRandom = true, Rate = 4 }))
	end
	-- the new feathers on a built Seraph: its feather emitters take the flutter sheet and a touch of glow; soft white
	-- motes rise off the same points
	local function angelise(gun: Instance)
		for _, d in gun:GetDescendants() do
			if d:IsA("ParticleEmitter") and d.Texture == OLD_FEATHER then
				d.Texture = NEW.flutter
				d.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
				d.FlipbookMode = Enum.ParticleFlipbookMode.Loop
				d.FlipbookFramerate = NumberRange.new(8, 13)
				d.FlipbookStartRandom = true
				pcall(function() (d :: any).FlipbookBlendFrames = false end)
				d.LightEmission = 0.35; d.LightInfluence = 0.4
				d.RotSpeed = NumberRange.new(-35, 35)
				local s = d.Size.Keypoints[1].Value
				em(d.Parent :: Instance, { Texture = NEW.glow, Color = ColorSequence.new(Color3.fromRGB(255, 244, 222)), LightInfluence = 0,
					LightEmission = 1, Brightness = 2, Size = NS(0, 0, 0.25, s * 0.35, 0.8, s * 0.3, 1, 0), Transparency = NumberSequence.new(0.2),
					Lifetime = NumberRange.new(1.4, 2.2), Speed = NumberRange.new(0.02, 0.08), Acceleration = Vector3.new(0, 0.12, 0),
					Drag = 1.5, Rate = d.Rate * 1.5, LockedToPart = d.LockedToPart })
			end
		end
	end
	local function seraph()
		clearAll()
		local c, f, right = place()
		local ch = me.Character
		if not (c and ch) then return end
		local bodies = {}
		for i, sx in { -1, 1 } do
			ch.Archivable = true
			local m = ch:Clone()
			ch.Archivable = false
			for _, d in m:GetDescendants() do
				if d:IsA("Script") or d:IsA("LocalScript") or d:IsA("Sound") then d:Destroy()
				elseif d:IsA("BasePart") then d.Anchored = d.Name == "HumanoidRootPart"; d.CanCollide = false; d.CanQuery = false; d.CanTouch = false end
			end
			for _, n in { "TPGun", "TPGun2", "HeldWeapon" } do local g = m:FindFirstChild(n); if g then g:Destroy() end end
			local hum = m:FindFirstChildOfClass("Humanoid")
			if hum then hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None end
			local at = c + right * sx * 2.6
			m:PivotTo(CFrame.lookAt(at, at + right)) -- (side-on: the wings in profile)
			m.Name = if i == 1 then "FeatherLabBefore" else "FeatherLabAfter"
			m:SetAttribute("TPWeapon", "ar")
			m:SetAttribute("Skin", "ar_seraph_tripo")
			CollectionService:AddTag(m, "TPRig")
			m.Parent = workspace
			table.insert(made, m)
			bodies[i] = m
			tag(at + Vector3.new(0, 3.4, 0), if i == 1 then "BEFORE" else "AFTER")
		end
		-- (ThirdPerson builds the gun, WeaponModels' onBuilt hands it to Fx.skinIdle, deferred)
		local t = 0
		while t < 3 and not (bodies[1]:FindFirstChild("TPGun") and bodies[2]:FindFirstChild("TPGun")) do t += task.wait() end
		task.wait(0.3)
		local boost = tonumber(workspace:GetAttribute("FeatherLabBoost")) or 1
		for i, m in bodies do
			local g = m:FindFirstChild("TPGun")
			if g then
				if i == 2 then angelise(g) end
				if boost ~= 1 then
					for _, d in g:GetDescendants() do
						if d:IsA("ParticleEmitter") and (d.Texture == OLD_FEATHER or d.Texture == NEW.flutter or d.Texture == NEW.glow) then d.Rate *= boost end
					end
				end
			end
		end
	end
	local r = row()
	button(r, "SERAPH", 70, function() task.spawn(seraph) end)
	button(r, "FEATHERS", 82, function() task.spawn(feathers) end)
	button(r, "PETALS", 66, function() task.spawn(petals) end)
	button(r, "REMOVE", 70, function() clearAll() end)
	workspace:GetAttributeChangedSignal("FeatherLab"):Connect(function()
		local v = workspace:GetAttribute("FeatherLab")
		local what = if type(v) == "string" then string.match(v, "^(%a+)") else nil
		if what == "seraph" then task.spawn(seraph) elseif what == "feathers" then task.spawn(feathers)
		elseif what == "petals" then task.spawn(petals) elseif what == "remove" then clearAll() end
	end)
end

-- EXPLOSIONS (4 Dec 2026, main for the owner: "Like impact explosion vfx?"; Fx.explosion rebuilt as a layered impact):
-- the frag; the Chicken Rocket (its back-blast off to the side, then its blast); the Rig's missile; the zombies Bomber's
-- flask (the shared blast in its orange, as ZombieSpecialFx calls it: { tint, shake = false }, its own shake), on the
-- floor 14 studs ahead (FxBlast.luau). Tests: workspace BlastLab = "frag#n" / "rocket#n" / "rig#n" / "bomber#n";
-- BlastLabAt places it
label("EXPLOSIONS (the impact blast)")
do
	local Sfx = require(script.Parent:WaitForChild("Sfx")) :: any
	local function spot(): (Vector3?, Vector3)
		local cam = workspace.CurrentCamera
		local f = if cam then Vector3.new(cam.CFrame.LookVector.X, 0, cam.CFrame.LookVector.Z) else Vector3.new(0, 0, -1)
		f = if f.Magnitude > 1e-3 then f.Unit else Vector3.new(0, 0, -1)
		local side = f:Cross(Vector3.yAxis)
		local aA = workspace:GetAttribute("BlastLabAt")
		if typeof(aA) == "Vector3" then return aA, side end
		local root = me.Character and me.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not root then return nil, side end
		local p = root.Position + f * 14
		local params = RaycastParams.new()
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = { me.Character :: any }
		local hit = workspace:Raycast(p + Vector3.new(0, 4, 0), Vector3.new(0, -20, 0), params)
		return (if hit then hit.Position + Vector3.new(0, 0.3, 0) else p), side
	end
	local function blast(kind: string)
		local at, side = spot()
		if not at then return end
		local a = at :: Vector3
		if kind == "frag" then
			Fx.explosion(a, 22.5); Sfx.play("boom", a)
		elseif kind == "rocket" then
			local back = a - side * 12 + Vector3.new(0, 2, 0) -- (the launcher's back-blast, as ProjClient's "thrust")
			Fx.explosion(back, 4.5); Sfx.play("boom", back, 0.55)
			task.delay(0.6, function() Fx.explosion(a, 22.5); Sfx.play("boom", a) end)
		elseif kind == "rig" then
			Fx.explosion(a + Vector3.new(0, 1, 0), 9.6); Sfx.play("rig_missile_boom", a)
		elseif kind == "bomber" then
			Fx.explosion(a, 10, { tint = Color3.fromRGB(255, 150, 70), shake = false }); Sfx.play("boom", a, 0.9)
		end
	end
	local r = row()
	button(r, "FRAG", 54, function() blast("frag") end)
	button(r, "ROCKET", 66, function() blast("rocket") end)
	button(r, "RIG", 44, function() blast("rig") end)
	button(r, "BOMBER", 70, function() blast("bomber") end)
	workspace:GetAttributeChangedSignal("BlastLab"):Connect(function()
		local v = workspace:GetAttribute("BlastLab")
		local kind = if type(v) == "string" then string.match(v, "^(%a+)") else nil
		if kind == "frag" or kind == "rocket" or kind == "rig" or kind == "bomber" then blast(kind :: string) end
	end)
end

local function toggle()
	gui.Enabled = not gui.Enabled
	AnimeFx.LAB = gui.Enabled
	if not gui.Enabled then
		for k in loops do loops[k] = false end
		AnimeFx.setTimeScale(1)
		Fx.setTimeScale(1)
	end
end
UIS.InputBegan:Connect(function(io: InputObject, gp: boolean)
	if gp then return end
	if io.KeyCode == Enum.KeyCode.F6 then toggle() end
end)
if TextChatService.ChatVersion == Enum.ChatVersion.TextChatService then
	local cmd = Instance.new("TextChatCommand")
	cmd.Name = "JankVfxLab"
	cmd.PrimaryAlias = "/vfx"
	cmd.Parent = TextChatService
	cmd.Triggered:Connect(function() toggle() end)
end
-- (Studio tests: player attribute VfxLab = "open" / "close")
me:GetAttributeChangedSignal("VfxLab"):Connect(function()
	local v = me:GetAttribute("VfxLab")
	if v == "open" and not gui.Enabled then toggle() elseif v == "close" and gui.Enabled then toggle() end
end)
