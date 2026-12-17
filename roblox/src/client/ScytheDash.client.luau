--!strict
-- the Scythe's dash charges on your screen (18 Nov 2026, the owner: "the dash can you get two charges like tracer, a
-- kill recharges the dash like genji", then "can little circles under your crosshair indentify how many dash charges
-- you have and they fill over time"; server/ScytheDash.server.luau counts them, WEAPONS.md "Scythe"). while the scythe
-- form is in your hands, one small circle per charge sits just under the crosshair, drawn like the crosshair's bars
-- (white, a dark rim): a full circle is a dash ready, an empty one fills from the bottom as it comes back (one at a
-- time, dash.cd s apart, counted here from the server's DashN / DashT0). a Scythe kill fills one at once (DashRefundT):
-- its rim flashes the Scythe's teal and the charge click plays. under the grapple's ranked pips (HookChargesUI) when
-- those show too. no text
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Jankfire")
local Weapons = require(Shared:WaitForChild("Weapons"))
local T = require(script.Parent:WaitForChild("Theme")) :: any
local Sfx = require(script.Parent:WaitForChild("Sfx")) :: any

local me = Players.LocalPlayer
local W = Weapons.list :: any
local D = W.scythe.dash
local MAX = D.charges or 1
local TEAL = W.scythe.color
local BLACK = Color3.new(0, 0, 0)

-- the circles: straight in their own gui, pixel for pixel like the crosshair (FightHud keeps it out of the scaled hud)
local SIZE, GAP, BELOW = 9, 7, 24 -- px: each circle, between them, the row's top under the screen's middle
local gui = T.new("ScreenGui", { Name = "JankDashCharges", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 4, Enabled = false },
	me:WaitForChild("PlayerGui"))
local row = T.new("Frame", {
	Name = "Circles", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0.5, BELOW),
	Size = UDim2.fromOffset(MAX * SIZE + (MAX - 1) * GAP, SIZE),
}, gui)
local circles: { { fill: Frame, rim: UIStroke } } = {}
for i = 1, MAX do
	local holder = T.new("Frame", {
		Name = "Charge" .. i, BackgroundTransparency = 1, Position = UDim2.fromOffset((i - 1) * (SIZE + GAP), 0), Size = UDim2.fromOffset(SIZE, SIZE),
	}, row)
	-- (a CanvasGroup clips the fill to the circle, so it rises inside it like a level)
	local disc = T.new("CanvasGroup", { Name = "Disc", BorderSizePixel = 0, BackgroundColor3 = BLACK, BackgroundTransparency = 0.55, Size = UDim2.fromScale(1, 1) }, holder)
	T.new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, disc)
	local fill = T.new("Frame", {
		Name = "Fill", BorderSizePixel = 0, BackgroundColor3 = T.TEXT, AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.fromScale(1, 1),
	}, disc)
	local ring = T.new("Frame", { Name = "Rim", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, holder)
	T.new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, ring)
	local rim = T.new("UIStroke", { Thickness = 1, Color = BLACK, Transparency = 0.4 }, ring)
	circles[i] = { fill = fill, rim = rim }
end

local function held(): string?
	local ch = me.Character
	local hw = ch and ch:FindFirstChild("HeldWeapon")
	local id = hw and hw:GetAttribute("Weapon")
	return if type(id) == "string" then id else nil
end

-- charges now and how far the next one is along (0..1): the server writes on a dash, a refund and a spawn; the ones
-- coming back on their own are counted here the way the server counts them
local function counts(): (number, number)
	local n = tonumber(me:GetAttribute("DashN")) or MAX
	local t0 = tonumber(me:GetAttribute("DashT0")) or 0
	if t0 <= 0 or n >= MAX then return math.min(n, MAX), 0 end
	local now = workspace:GetServerTimeNow()
	while n < MAX and now - t0 >= D.cd do
		n += 1
		t0 += D.cd
	end
	return n, if n < MAX then math.clamp((now - t0) / D.cd, 0, 1) else 0
end

local flashT = -math.huge
me:GetAttributeChangedSignal("DashRefundT"):Connect(function()
	flashT = os.clock()
	pcall(Sfx.play, "click", nil, 1, 1.35) -- (Arsenal's charge-home click)
end)

RunService.RenderStepped:Connect(function()
	local pg = me:FindFirstChildOfClass("PlayerGui")
	local fight = pg and pg:FindFirstChild("JankfireFight")
	local cross = fight and fight:FindFirstChild("Crosshair")
	local ch = me.Character
	local hum = ch and ch:FindFirstChildOfClass("Humanoid")
	local id = held()
	local w = if id then W[id] else nil
	-- (the scythe form only, alive, out of the hub, and only while the crosshair itself is up)
	local show = w ~= nil and w.dash ~= nil and hum ~= nil and hum.Health > 0 and (me:GetAttribute("Zone") ~= "hub" or me:GetAttribute("DevArms") == true)
		and fight ~= nil and (fight :: ScreenGui).Enabled and cross ~= nil and (cross :: GuiObject).Visible
	if gui.Enabled ~= show then gui.Enabled = show end
	if not show then return end
	-- (the grapple's ranked pips sit at +26: these go under them while they show)
	local hook = pg and pg:FindFirstChild("JankHookCharges")
	local y = if hook and hook:IsA("ScreenGui") and hook.Enabled then BELOW + 16 else BELOW
	if row.Position.Y.Offset ~= y then row.Position = UDim2.new(0.5, 0, 0.5, y) end
	local n, frac = counts()
	local fl = math.clamp(1 - (os.clock() - flashT) / 0.5, 0, 1)
	for i, c in circles do
		local k = if i <= n then 1 elseif i == n + 1 then frac else 0
		c.fill.Size = UDim2.fromScale(1, k)
		c.fill.BackgroundColor3 = if i <= n then T.TEXT else T.MUTED
		local flash = i == n and fl > 0 -- (the one a kill just filled)
		c.rim.Color = if flash then BLACK:Lerp(TEAL, fl) else BLACK
		c.rim.Thickness = if flash then 1 + fl else 1
		c.rim.Transparency = if flash then 0 else 0.4
	end
end)

-- ------------------------------------------------------------------ the combo finisher's shot (server/ScytheCombo.luau)
-- (the owner, 18 Nov 2026: "if you get e + f + swing + dash, it auto shoots to do a finisher!") everyone near sees it:
-- a heavy teal tracer from the shooter to the head, a white core down its middle, a ring that opens round the head and
-- a burst there, the rifle's own recorded shot, loud. the shooter also gets a 0.12 s hit-stop, a quick punch-in (the
-- FOV through Arsenal's ScyPunch, never the camera itself) and a small kick up. no text. (Studio photos: the player
-- attribute ScyFinPhoto keeps the tracer and the ring up for 3 s)
local Fx = require(script.Parent:WaitForChild("Fx")) :: any
local VM = require(script.Parent:WaitForChild("Viewmodel")) :: any
local TP = require(script.Parent:WaitForChild("ThirdPerson")) :: any
local S = Weapons.S
local STUDIO = RunService:IsStudio()
local function ring(at: Vector3, life: number)
	local p = Instance.new("Part")
	p.Name = "ScyFinRing"
	p.Shape = Enum.PartType.Cylinder
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Material = Enum.Material.Neon
	p.Color = TEAL
	p.Size = Vector3.new(0.08, 0.6, 0.6)
	local cam = workspace.CurrentCamera
	local face = (cam.CFrame.Position - at)
	p.CFrame = CFrame.lookAt(at, at + (if face.Magnitude > 1e-3 then face.Unit else Vector3.zAxis)) * CFrame.Angles(0, math.pi / 2, 0)
	p.Transparency = 0.1
	p.Parent = workspace
	local t0 = os.clock()
	local conn: RBXScriptConnection? = nil
	conn = RunService.RenderStepped:Connect(function()
		local u = math.clamp((os.clock() - t0) / life, 0, 1)
		local e = 1 - (1 - u) ^ 3
		local d = 0.6 + e * 3.2 * S
		p.Size = Vector3.new(0.08 * (1 - u * 0.6), d, d)
		p.Transparency = 0.1 + 0.9 * u
		if u >= 1 then if conn then conn:Disconnect() end; p:Destroy() end
	end)
end
local punchT = -math.huge
local punchDeg = 9 -- (the finisher's 9 degrees; the scythe-gun's own kicks punch less)
local AnimeFx = require(script.Parent:WaitForChild("AnimeFx")) :: any
-- ------------------------------------------------------------------ the scythe-gun (12 Dec 2026)
-- (the owner: "fix the current scythe gun using those mechanics") everyone sees the gun drive the moves:
--   scyrecoil  the dash's shot out the back (ScytheDash.server): flash and tracer from behind the hands to the first wall,
--              its impact there, the rifle's own recorded shot; the dasher's view punches in a little and the blade jolts
--   scyslash   the switch back to the scythe cuts (Combat Late.slash): the slash card across their front, the swing and,
--              when it hit, the hit sound
--   swing bo   a boosted reap (a swing just after a recoil move): a twinkle on the swinger and, for them, a small punch
-- (17 Dec 2026) the MIX scythe has a real bore at the butt (WeaponModels' MuzzleBack, guns-remodel): the dash's shot
-- leaves it, off the scythe in their hands as everyone sees it, and off yours in third person. in your own eyes the butt
-- is down under the view and the shot goes out behind you, so yours starts behind you as before
local function backBore(f: any): Vector3?
	if f.by == me.UserId then
		local cam = workspace.CurrentCamera
		local ch = me.Character
		local root = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not (cam and root and (cam.CFrame.Position - root.Position).Magnitude > 4.5) then return nil end
	end
	local ok, r = pcall(TP.rigFor, f.model)
	local mz = if ok and r then r.muzzle else nil
	local mb = mz and mz.Parent and mz.Parent:FindFirstChild("MuzzleBack")
	return if mb and mb:IsA("Attachment") then mb.WorldPosition else nil
end
local function scyGun(f: any)
	local mine = f.by == me.UserId
	if f.k == "scyrecoil" then
		local a, b = f.a, f.b
		if typeof(a) ~= "Vector3" or typeof(b) ~= "Vector3" or (b - a).Magnitude < 0.5 then return end
		local from = a + (b - a).Unit * 1.2 -- (behind the hands, where the haft's butt points as you go)
		local bore = backBore(f)
		if bore and (bore - a).Magnitude < 12 and (b - bore).Magnitude > 0.5 then from = bore end
		local back = (b - from).Unit
		pcall(Fx.muzzle, CFrame.lookAt(from, from + back), true, false, nil)
		Fx.tracer(from, b, TEAL, 0.1 * S, 0.22)
		Fx.tracer(from, b, Color3.new(1, 1, 1), 0.035 * S, 0.16)
		if typeof(f.nrm) == "Vector3" then pcall(Fx.impact, b, f.nrm) end
		pcall(Sfx.play, "gun_scythe", if mine then nil else from, if mine then 1.1 else 1.4)
		if mine then
			punchT, punchDeg = os.clock(), 4
			pcall(VM.kick, W.scythe_rifle.recoilVM, 0.7, false, 1, 1)
		end
	elseif f.k == "scyslash" then
		local lk = f.look
		local m = f.model
		local root = if typeof(m) == "Instance" then m:FindFirstChild("HumanoidRootPart") :: BasePart? else nil
		if typeof(lk) ~= "Vector3" or not root then return end
		pcall(AnimeFx.bodySlash, root, lk, true, W.scythe_rifle.form.slash.range, TEAL)
		pcall(Sfx.play, W.scythe.swingSnd or "swing", if mine then nil else root.Position, 1.2, 1.15)
		if type(f.n) == "number" and f.n > 0 then pcall(Sfx.play, W.scythe.hitSnd or "hit", if mine then nil else root.Position, 1) end
		if mine then punchT, punchDeg = os.clock(), 3 end
	elseif f.k == "swing" and f.bo == true then
		local m = f.model
		local root = if typeof(m) == "Instance" then m:FindFirstChild("HumanoidRootPart") :: BasePart? else nil
		if root then pcall(AnimeFx.twinkle, root.Position + root.CFrame.LookVector * 2.5 + Vector3.new(0, 1.5, 0), 3, TEAL) end
		if mine then punchT, punchDeg = os.clock(), 3 end
	end
end
-- the switch is a machine for everyone: anyone else's Scythe turning (their FormT, Combat) slides and then locks home
-- with the bolt's clack where they stand (yours plays from Arsenal)
local function watchForm(p: Player)
	if p == me then return end
	p:GetAttributeChangedSignal("FormT"):Connect(function()
		local ch = p.Character
		local r = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not r then return end
		pcall(Sfx.play, "scythe_form", r.Position, 1)
		task.delay(W.scythe.form.time, function()
			if r.Parent then pcall(Sfx.play, "rl_charge_home", r.Position, 0.9) end
		end)
	end)
end
for _, p in Players:GetPlayers() do watchForm(p) end
Players.PlayerAdded:Connect(watchForm)
ReplicatedStorage:WaitForChild("JankfireRemotes"):WaitForChild("Fx").OnClientEvent:Connect(function(f: any)
	if type(f) == "table" and (f.k == "scyrecoil" or f.k == "scyslash" or (f.k == "swing" and f.bo == true)) then scyGun(f); return end
	if type(f) ~= "table" or f.k ~= "scyfin" then return end
	local a, b = f.a, f.b
	if typeof(a) ~= "Vector3" or typeof(b) ~= "Vector3" then return end
	local mine = f.by == me.UserId
	local hold = STUDIO and me:GetAttribute("ScyFinPhoto") == true
	local life = if hold then 3 else 0.35
	-- from the muzzle: theirs off their rifle in third person, yours off the viewmodel's (or the eye)
	local from = a
	if mine then
		local mz = VM.attachment and VM.attachment("Muzzle")
		if typeof(mz) == "Vector3" then from = mz end
	elseif typeof(f.model) == "Instance" then
		local ok, mz = pcall(TP.muzzle, f.model)
		if ok and typeof(mz) == "Vector3" then from = mz end
	end
	Fx.tracer(from, b, TEAL, 0.22 * S, life)
	Fx.tracer(from, b, Color3.new(1, 1, 1), 0.07 * S, life * 0.8)
	ring(b, if hold then 3 else 0.32)
	Fx.blast(b, 1.6)
	pcall(Sfx.play, "gun_scythe", if mine then nil else from, 1.6)
	if mine then
		VM.hitStop = 0.12
		punchT, punchDeg = os.clock(), 9
	end
end)
-- the shooter's punch-in: 9 degrees in at once, eased back out over 0.35 s; and a small kick up of the view, on top of
-- the camera (never Scriptable)
RunService:BindToRenderStep("ScyFinKick", Enum.RenderPriority.Camera.Value + 2, function()
	local u = (os.clock() - punchT) / 0.35
	if u < 0 or u > 1 then
		if me:GetAttribute("ScyPunch") ~= nil then me:SetAttribute("ScyPunch", nil) end
		return
	end
	local e = (1 - u) ^ 2
	me:SetAttribute("ScyPunch", punchDeg * e)
	local cam = workspace.CurrentCamera
	cam.CFrame = cam.CFrame * CFrame.Angles(0.035 * (punchDeg / 9) * e * math.sin(math.min(1, u * 4) * math.pi), 0, 0)
end)
