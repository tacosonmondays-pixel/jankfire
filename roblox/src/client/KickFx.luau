--!strict
-- KICK EFFECTS (the vfx session, 4 Dec 2026; main for the owner: "Can there be a small vfx when kicking?"). One call,
-- drawn on every screen that makes it, small (never a screen-filler):
--   KickFx.play(kind, attacker, victim, contact?, dir?, o?)
--     kind      "kick" | "reelstrike" | "backstab"
--     attacker  the body that hits (a character Model); victim: the body hit
--     contact   where it lands (default: the victim's chest, on the attacker's side)
--     dir       the way the hit travels (default: attacker to victim, flat)
--     o         { delay = seconds before the impact (kick: FOOT_T, else 0), tint = a colour, own = true / false (the
--               attacker's hit-stop and camera kick; default: the attacker is your own body) }
-- The kinds:
--   "kick"       the grapple drop kick (Config.hook's KICK). At once: a short white streak off each of the kicker's feet
--                for STREAK_T (the mocap swings them out). Then, where the foot lands (FOOT_T later: the clips' feet are
--                out at 0.1-0.12 s): AnimeFx's painted hit burst in warm amber with a white pop, three sparks on along the kick, the pack's thin
--                broken ring pushed along it, a little dust at the victim's feet when they stand on something, and two
--                recorded body hits
--   "reelstrike" the first melee swing after a reel onto someone (Melee.REEL_HIT): the swing's own blade ribbon (drawn
--                here only when no sweep runs on that blade already: Arsenal draws the swing's), a smaller burst in the
--                weapon's tint, the ring, sparks, and a recorded body thud under the swing's own hit sound
--   "backstab"   a quick red-white slash across the victim's back (AnimeFx's thin painted slash, 0.3 s), a white flash,
--                a few red sparks, a recorded blade hit
--   your own hit (o.own, or the attacker is your body): a tiny hit-stop (your body's animations held HITSTOP s) and a
--   camera kick (the viewmodel's view punch; Settings > SCREEN SHAKE off = none)
-- Cheap: a part per piece, each emitter set once and Emit()ted once, the trails switched off on a timer, nothing written
-- per frame; every piece is destroyed when its last particle is gone. Settings "gfx.particles" thins the sparks, the dust
-- and the second foot's streak. Sounds are recordings only (Sfx: Pro Sound Effects, Freesound CC0), never voices.
-- The VFX lab (F6, "KICKS") plays all three on a pair of bodies.
local Players = game:GetService("Players")

local AnimeFx = require(script.Parent:WaitForChild("AnimeFx")) :: any
local Sfx: any = nil
pcall(function() Sfx = require(script.Parent:WaitForChild("Sfx", 10)) end)

local KickFx = {}

local me = Players.LocalPlayer
-- the textures (roblox/assets/vfx/assets.json): the streak from the owner's VFX Designer 2.0 pack (hits/trail_b); the
-- ring and the dust are the HOUSE HUNT push's (the same pack's shock_rings and dust_burst_sheet), all white, tinted here
local TEX = {
	-- (4 Dec lab: a Trail lays an image's ROWS along its length, as a Beam does, so the upright copy draws its line along
	-- the streak; the first upload's line came out across it, a flat pale band)
	streak = "rbxassetid://75714021350021", -- vfx_kick_streak_v: the line along the image's height
	streakH = "rbxassetid://86205495033017", -- vfx_kick_streak: the line along the width (workspace KickStreakH = true)
	ring = "rbxassetid://76896935657259", -- vfx_hunt_push_ring
	dust = "rbxassetid://140326618775163", -- vfx_hunt_dust_kick, a 4x4 one-shot
}
local CREAM = Color3.fromRGB(255, 240, 222)
local AMBER = Color3.fromRGB(255, 206, 124) -- (the kick's burst: one warm accent; cream read pale on the hub's light walls, 4 Dec lab)
local RED = Color3.fromRGB(232, 44, 52)
local RING = Color3.fromRGB(236, 242, 250)
local FOOT_T = 0.08 -- s from the kick's start to the foot landing
local STREAK_T, STREAK_LIFE = 0.24, 0.12 -- s the feet streak for, and how long a bit of streak lasts
local HITSTOP = 0.06

KickFx.TEX = TEX
KickFx.FOOT_T = FOOT_T

local folder = Instance.new("Folder")
folder.Name = "JankKickFx"
folder.Parent = workspace

-- the effect clock (the lab's slow motion and FREEZE: AnimeFx's)
local function ts(): number return AnimeFx.timeScale() end
local function later(t: number, fn: () -> ())
	local function run()
		local ok, err = pcall(fn)
		if not ok then warn("[jankfire] KickFx: " .. tostring(err)) end
	end
	if t <= 0 then task.spawn(run) else task.delay(t / math.max(ts(), 0.02), run) end
end

local function NS(...: number): NumberSequence
	local a = { ... }
	local k = {}
	for i = 1, #a, 2 do table.insert(k, NumberSequenceKeypoint.new(a[i], a[i + 1])) end
	return NumberSequence.new(k)
end

-- the settings page's rows (Settings, the settings session's; defaults when it isn't in)
local SettingsMod: any = nil
local function setting(key: string, default: any): any
	if SettingsMod == nil then
		local m = script.Parent:FindFirstChild("Settings")
		local ok, res = false, nil
		if m and m:IsA("ModuleScript") then ok, res = pcall(require, m) end
		SettingsMod = if ok and type(res) == "table" and type(res.get) == "function" then res else false
	end
	if not SettingsMod then return default end
	local ok, v = pcall(SettingsMod.get, key)
	if ok and v ~= nil then return v end
	return default
end
local function amount(): number
	local k = setting("gfx.particles", 1)
	return if type(k) == "number" then math.clamp(k, 0.25, 1) else 1
end
local function many(n: number): number
	if n <= 1 then return n end
	return math.max(1, math.floor(n * amount() + 0.5))
end

local function holder(cf: CFrame, life: number): Attachment
	local p = Instance.new("Part")
	p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.CastShadow = false
	p.Transparency = 1; p.Size = Vector3.new(0.2, 0.2, 0.2); p.CFrame = cf
	local a = Instance.new("Attachment")
	a.Parent = p
	p.Parent = folder
	later(life, function() p:Destroy() end)
	return a
end
local function emitter(at: Attachment, o: { [string]: any }): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Enabled = false; e.Rate = 0; e.LightInfluence = 0; e.Brightness = 1
	e.TimeScale = ts()
	for k, v in o do (e :: any)[k] = v end
	e.Parent = at
	return e
end

local function rootOf(m: Model?): BasePart?
	local r = m and m:FindFirstChild("HumanoidRootPart")
	return if r and r:IsA("BasePart") then r else nil
end
local function firstPerson(ch: Model): boolean
	local cam = workspace.CurrentCamera
	local head = ch:FindFirstChild("Head") :: BasePart?
	return cam ~= nil and head ~= nil and (cam.CFrame.Position - head.Position).Magnitude < 1.6
end
-- a point drawn on the side facing the camera (a hit point inside a body hid the burst; AnimeFx.hit does the same)
local function facing(at: Vector3, by: number): Vector3
	local cam = workspace.CurrentCamera
	if not cam then return at end
	local to = cam.CFrame.Position - at
	return if to.Magnitude > 2.5 then at + to.Unit * by else at
end

-- ---------------------------------------------------------------- the pieces
-- the feet's streak: a camera-facing Trail on each foot (R6: the leg's bottom) for STREAK_T
local FEET_R15 = { "RightFoot", "LeftFoot" }
local FEET_R6 = { "Right Leg", "Left Leg" }
local function streaks(ch: Model)
	local r15 = ch:FindFirstChild("RightFoot") ~= nil
	local names = if r15 then FEET_R15 else FEET_R6
	local tex = if workspace:GetAttribute("KickStreakH") == true then TEX.streakH else TEX.streak
	local n = if amount() < 0.5 then 1 else 2
	for i = 1, n do
		local foot = ch:FindFirstChild(names[i])
		if foot and foot:IsA("BasePart") then
			local y = if r15 then 0 else -foot.Size.Y * 0.42
			local w = 0.3
			local a0 = Instance.new("Attachment")
			a0.Name = "KickStreakA"
			a0.Position = Vector3.new(0, y + w, 0)
			a0.Parent = foot
			local a1 = Instance.new("Attachment")
			a1.Name = "KickStreakB"
			a1.Position = Vector3.new(0, y - w, 0)
			a1.Parent = foot
			local t = Instance.new("Trail")
			t.Name = "KickStreak"
			t.Attachment0, t.Attachment1 = a0, a1
			t.Texture = tex
			t.TextureMode = Enum.TextureMode.Stretch
			t.TextureLength = 1
			t.FaceCamera = true
			t.Lifetime = STREAK_LIFE
			t.MinLength = 0.05
			t.WidthScale = NS(0, 1, 1, 0.2)
			t.Transparency = NS(0, 0, 0.55, 0.3, 1, 1)
			t.Color = ColorSequence.new(Color3.new(1, 1, 1))
			t.LightEmission = 0.3
			t.LightInfluence = 0
			t.Brightness = 1
			t.Parent = foot
			later(STREAK_T, function() t.Enabled = false end)
			later(STREAK_T + STREAK_LIFE + 0.1, function() t:Destroy(); a0:Destroy(); a1:Destroy() end)
		end
	end
end

-- the burst, its longest needle along the hit on screen (the sheet's needle is 10 degrees clockwise from up)
local function burst(at: Vector3, dir: Vector3, size: number, tint: Color3)
	local d2 = AnimeFx.screenDir(dir)
	AnimeFx.burst(at, size, tint, math.deg(math.atan2(d2.Y, d2.X)) - 80 + math.random(-8, 8))
end

-- the thin broken ring, lying across the hit and pushed a little way along it
local function ring(at: Vector3, dir: Vector3, size: number)
	local up = if math.abs(dir.Unit.Y) > 0.95 then Vector3.xAxis else Vector3.yAxis
	local a = holder(CFrame.lookAt(at, at + dir, up), 0.6)
	local e = emitter(a, {
		Texture = TEX.ring, Orientation = Enum.ParticleOrientation.VelocityPerpendicular,
		EmissionDirection = Enum.NormalId.Front, SpreadAngle = Vector2.zero, Speed = NumberRange.new(9), Drag = 9,
		Lifetime = NumberRange.new(0.22), Size = NS(0, size * 0.35, 0.3, size * 0.85, 1, size),
		Transparency = NS(0, 0.05, 0.55, 0.3, 1, 1), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-60, 60),
		Color = ColorSequence.new(RING), LightEmission = 0.3, ZOffset = 0.4,
	})
	e:Emit(1)
end

-- a little dust at the victim's feet, kicked along the hit, coloured by what they stand on
local floorParams = RaycastParams.new()
floorParams.FilterType = Enum.RaycastFilterType.Exclude
floorParams.RespectCanCollide = true
local function dust(victim: Model, dir: Vector3)
	local root = rootOf(victim)
	if not root then return end
	local hum = victim:FindFirstChildOfClass("Humanoid")
	local down = root.Size.Y / 2 + (if hum then hum.HipHeight else 2) + 0.7
	floorParams.FilterDescendantsInstances = { victim, folder }
	local hit = workspace:Raycast(root.Position, Vector3.new(0, -down, 0), floorParams)
	if not hit then return end
	local col = Color3.fromRGB(190, 184, 174)
	if hit.Instance:IsA("BasePart") then col = (hit.Instance :: BasePart).Color:Lerp(col, 0.6) end
	local flat = Vector3.new(dir.X, 0, dir.Z)
	local a = holder(CFrame.new(hit.Position + Vector3.new(0, 0.25, 0)), 0.9)
	local e = emitter(a, {
		Texture = TEX.dust, Orientation = Enum.ParticleOrientation.FacingCamera,
		FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4, FlipbookMode = Enum.ParticleFlipbookMode.OneShot,
		FlipbookFramerate = NumberRange.new(16 / 0.6), Lifetime = NumberRange.new(0.55, 0.65),
		Size = NS(0, 0.8, 1, 1.5), Speed = NumberRange.new(1.5, 3.5), SpreadAngle = Vector2.new(50, 50),
		EmissionDirection = Enum.NormalId.Top, Drag = 3,
		Acceleration = Vector3.new(0, 1.2, 0) + (if flat.Magnitude > 1e-3 then flat.Unit * 4 else Vector3.zero),
		Rotation = NumberRange.new(-15, 15), Transparency = NS(0, 0.15, 0.7, 0.45, 1, 1),
		Color = ColorSequence.new(col), LightInfluence = 0.5,
	})
	pcall(function() (e :: any).FlipbookBlendFrames = false end)
	e:Emit(many(2))
end

-- the backstab's cut: a thin painted slash diagonally across the back, drawn a little towards the camera
local function backCut(victim: Model, at: Vector3, tint: Color3)
	local vr = rootOf(victim)
	if not vr then return end
	local back = -Vector3.new(vr.CFrame.LookVector.X, 0, vr.CFrame.LookVector.Z)
	back = if back.Magnitude > 1e-3 then back.Unit else -vr.CFrame.LookVector
	local cut = vr.CFrame.RightVector + Vector3.new(0, -0.9, 0) -- (a cut down across the back)
	local d2 = AnimeFx.screenDir(cut)
	local away = AnimeFx.screenDir(back + Vector3.new(0, 0.2, 0))
	local bulgeRight = (d2.X * away.Y - d2.Y * away.X) < 0 -- (the arc bulges away from the body)
	local ang = math.deg(math.atan2(d2.Y, d2.X)) - 90 -- (the sheet's own swing runs straight up)
	AnimeFx.flipbook("slashp_c" .. (if bulgeRight then "" else "m"), CFrame.new(at), 2.0, ang, tint,
		{ push = true, z = math.min(1.2, AnimeFx.nearZ(at)), life = 0.3 })
	AnimeFx.twinkle(at, 1.25, tint)
	AnimeFx.sparks(at, back * 0.8 + Vector3.new(0, 0.4, 0), many(4), tint, 9)
end

-- the reel strike's ribbon, only where the swing's own isn't already on the blade
local OWN_PATH = { Vector3.new(-1.5, 0.15, -2.6), Vector3.new(-0.8, 0.3, -2.6), Vector3.new(0, 0.3, -2.6),
	Vector3.new(0.8, 0.1, -2.6), Vector3.new(1.5, -0.25, -2.6) }
local function ribbon(attacker: Model, tint: Color3)
	if attacker == me.Character and firstPerson(attacker) then
		if not AnimeFx.sweeping(nil) then AnimeFx.ownSlash(OWN_PATH, tint) end -- (no swing: the first-person crescent)
		return
	end
	local g = attacker:FindFirstChild("TPGun")
	local root = g and g:IsA("Model") and g.PrimaryPart
	local tip = root and root:FindFirstChild("Muzzle")
	if tip and tip:IsA("Attachment") and not AnimeFx.sweeping(tip) then AnimeFx.bodySweep(attacker, tint, 0.2) end
end

-- your own hit: the hit-stop (your body's animations held a moment) and the camera's kick (the viewmodel's view punch)
local VM: any = nil
local function ownHit(k: number)
	local ch = me.Character
	local hum = ch and ch:FindFirstChildOfClass("Humanoid")
	local an = hum and hum:FindFirstChildOfClass("Animator")
	if an then
		local held: { { any } } = {}
		for _, tr in (an :: Animator):GetPlayingAnimationTracks() do
			table.insert(held, { tr, tr.Speed })
			tr:AdjustSpeed(tr.Speed * 0.03)
		end
		task.delay(HITSTOP, function()
			for _, h in held do
				local tr = h[1] :: AnimationTrack
				if tr.IsPlaying then tr:AdjustSpeed(h[2] :: number) end
			end
		end)
	end
	if setting("gfx.shake", true) == false then return end
	if VM == nil then
		local m = script.Parent:FindFirstChild("Viewmodel")
		local ok, res = false, nil
		if m and m:IsA("ModuleScript") then ok, res = pcall(require, m) end
		VM = if ok and type(res) == "table" then res else false
	end
	if VM and VM.kick then
		pcall(VM.kick, { back = 0.25 * k, up = 0.8 * k, roll = 1.5 * k, side = 0.3 * k, punch = 0.012 * k }, 1, true, 1, 1)
	end
end

local function sound(name: string, at: Vector3, own: boolean, vol: number, pitch: number?)
	if Sfx and Sfx.play then pcall(Sfx.play, name, if own then nil else at, vol, pitch) end
end

local function heldTint(m: Model): Color3
	local hw = m:FindFirstChild("HeldWeapon")
	local id = hw and hw:GetAttribute("Weapon")
	if type(id) ~= "string" then
		local w = m:GetAttribute("TPWeapon") -- (the lab's bodies)
		id = if type(w) == "string" then w else nil
	end
	return AnimeFx.tintFor(id :: any)
end

-- ---------------------------------------------------------------- the call
function KickFx.play(kind: string, attacker: Model?, victim: Model?, contact: Vector3?, dir: Vector3?, o: { delay: number?, tint: Color3?, own: boolean? }?)
	local ar, vr = rootOf(attacker), rootOf(victim)
	if not vr then return end
	local own = if o and o.own ~= nil then o.own == true else (attacker ~= nil and attacker == me.Character)
	-- the way it travels, flat, and where it lands
	local d = dir
	if not d or d.Magnitude < 1e-3 then
		d = if ar then (vr :: BasePart).Position - ar.Position else (vr :: BasePart).CFrame.LookVector
	end
	local flat = Vector3.new((d :: Vector3).X, 0, (d :: Vector3).Z)
	local fd = if flat.Magnitude > 1e-3 then flat.Unit else Vector3.zAxis
	local at = contact or ((vr :: BasePart).Position - fd * 0.9 + Vector3.new(0, 0.5, 0))
	local ok, err = pcall(function()
		if kind == "kick" then
			if attacker then streaks(attacker) end
			sound("slap_whoosh", at, own, 0.5, 0.9)
			later(if o and o.delay then o.delay else FOOT_T, function()
				if not vr.Parent then return end
				local p = facing(at, 1.0)
				local tint = (o and o.tint) or AMBER
				burst(p, fd + Vector3.new(0, 0.15, 0), 2.5, tint)
				AnimeFx.sparks(p, fd * 0.85 + Vector3.new(0, 0.35, 0), many(3), tint, 10)
				AnimeFx.twinkle(p, 1.4, Color3.new(1, 1, 1)) -- (the white pop where the foot lands)
				ring(at, fd, 3.2)
				if victim then dust(victim, fd) end
				sound("wave_hit", at, own, 1.0)
				sound("hunt_punch_hit", at, own, 0.8, 0.92)
				if own then ownHit(1) end
			end)
		elseif kind == "reelstrike" then
			local tint = (o and o.tint) or (if attacker then heldTint(attacker) else CREAM)
			if attacker then ribbon(attacker, tint) end
			later(if o and o.delay then o.delay else 0, function()
				if not vr.Parent then return end
				local p = facing(at, 1.0)
				local sd = AnimeFx.swingDir(0.4)
				burst(p, if sd then sd else fd, 1.7, tint)
				AnimeFx.sparks(p, (if sd then sd * 0.8 else fd * 0.8) + Vector3.new(0, 0.3, 0), many(3), tint, 10)
				ring(at, fd, 2.6)
				sound("wave_hit", at, own, 0.7)
				if own then ownHit(0.7) end
			end)
		elseif kind == "backstab" then
			later(if o and o.delay then o.delay else 0, function()
				if not (victim and vr.Parent) then return end
				local back = (vr :: BasePart).Position - Vector3.new((vr :: BasePart).CFrame.LookVector.X, 0, (vr :: BasePart).CFrame.LookVector.Z).Unit * 0.75 + Vector3.new(0, 0.45, 0)
				backCut(victim :: Model, contact or back, (o and o.tint) or RED)
				sound("scythe_hit", at, own, 0.55, 1.12)
				if own then ownHit(0.8) end
			end)
		end
	end)
	if not ok then warn("[jankfire] KickFx " .. tostring(kind) .. ": " .. tostring(err)) end
end

function KickFx.clear()
	folder:ClearAllChildren()
end

return KickFx
