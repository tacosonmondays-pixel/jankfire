--!strict
-- HOLDOUT's things you can use (26 Nov 2026; roblox/docs/HUNT.md section 2). The owner: "people will spawn inside and
-- wait for a new game to start! They can run around interact with stuff". Wires any model that carries a Hunt folder
-- built by studio-tools/HuntBuild (THE HOUSE now; the round maps later): doors that swing open as you walk into them and
-- shut behind you, the garage's roll-up door and its buttons, a light switch by every room, TVs, taps, the fridge,
-- toilets, the driveway's basketball, and the patio's store tables (prompts with ShopOpen: ShopClient opens the shop).
-- Prompts use F, like every other prompt in the game (E is the grapple's, and the push's in this mode).
--   HuntProps.wire(model)    once per model (again after a rebuild)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
local P = HC.PROPS

local HuntProps = {}

-- a sound from the game's library (ReplicatedStorage.JankfireSounds, recordings only), played at a part
local Sounds = ReplicatedStorage:FindFirstChild("JankfireSounds")
local function sfx(name: string, at: BasePart, vol: number?)
	local s = Sounds and Sounds:FindFirstChild(name)
	if not (s and s:IsA("Sound")) then return end
	local c = s:Clone()
	c.RollOffMode = Enum.RollOffMode.InverseTapered; c.RollOffMinDistance = 8; c.RollOffMaxDistance = 70
	if vol then c.Volume = vol end
	c.Parent = at
	c:Play()
	task.delay(math.max(2, c.TimeLength + 0.5), function() c:Destroy() end)
end

local function prompt(at: BasePart, action: string, dist: number?): ProximityPrompt
	local p = Instance.new("ProximityPrompt")
	p.ActionText = action; p.ObjectText = ""
	p.KeyboardKeyCode = Enum.KeyCode.F; p.GamepadKeyCode = Enum.KeyCode.ButtonX
	p.HoldDuration = 0; p.MaxActivationDistance = dist or 8; p.RequiresLineOfSight = false
	p.Style = Enum.ProximityPromptStyle.Default
	p.Parent = at
	return p
end

local function roots(): { BasePart }
	local out = {}
	for _, pl in Players:GetPlayers() do
		local ch = pl.Character
		local hum = ch and ch:FindFirstChildOfClass("Humanoid")
		local r = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
		if r and hum and hum.Health > 0 then table.insert(out, r) end
	end
	return out
end

-- ------------------------------------------------------------------ doors
type Door = { m: Model, hinge: BasePart, closed: CFrame, w: number, slide: number?, to: Vector3?, open: boolean, lastNear: number, tw: Tween?, pr: ProximityPrompt? }
local function swingTo(d: Door, cf: CFrame, t: number)
	if d.tw then d.tw:Cancel() end
	local tw = TweenService:Create(d.hinge, TweenInfo.new(t, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { CFrame = cf })
	d.tw = tw
	tw:Play()
end
local function doorCentre(d: Door): Vector3
	return (d.closed * CFrame.new(d.w / 2, 4.5, 0)).Position
end
local function openDoor(d: Door, from: Vector3)
	if d.open then return end
	d.open = true
	local cf: CFrame
	if d.slide then
		-- (lift and slide: back off the fixed half's plane first, then along the track behind it)
		local back = d.closed * CFrame.new(0, 0, -0.4)
		swingTo(d, back, 0.12)
		task.delay(0.12, function() if d.open then swingTo(d, back * CFrame.new(d.slide, 0, 0), P.doorOpen * 1.4) end end)
		if d.pr then d.pr.ActionText = "CLOSE" end
		sfx("hunt_door_open", d.hinge, 0.5)
		return
	else
		-- swing away from whoever walked into it: the leaf's front (+Z) side is n
		local n = d.closed:VectorToWorldSpace(Vector3.zAxis)
		local side = (from - doorCentre(d)):Dot(n)
		-- (a gate: only toward its SwingTo side; +90 degrees takes the leaf to the -n side)
		if d.to then side = -d.to:Dot(n) end
		cf = d.closed * CFrame.Angles(0, if side > 0 then math.pi / 2 else -math.pi / 2, 0)
	end
	swingTo(d, cf, P.doorOpen)
	if d.pr then d.pr.ActionText = "CLOSE" end
	sfx("hunt_door_open", d.hinge, 0.5)
end
local function shutDoor(d: Door)
	if not d.open then return end
	d.open = false
	if d.slide then
		local back = d.closed * CFrame.new(0, 0, -0.4)
		swingTo(d, back, P.doorOpen * 1.4)
		task.delay(P.doorOpen * 1.4, function() if not d.open then swingTo(d, d.closed, 0.12) end end)
	else
		swingTo(d, d.closed, P.doorOpen * 1.3)
	end
	if d.pr then d.pr.ActionText = "OPEN" end
	sfx("hunt_door_shut", d.hinge, 0.45)
end

-- ------------------------------------------------------------------ the rest
local function rollup(gf: Instance)
	local m = gf:FindFirstChild("Rollup") :: Model?
	local root = m and m.PrimaryPart
	if not (m and root) then return end
	local closed, open = m:GetAttribute("Closed"), m:GetAttribute("Open")
	if typeof(closed) ~= "CFrame" or typeof(open) ~= "CFrame" then return end
	root.CFrame = closed
	local up, busy = false, false
	local function toggle()
		if busy then return end
		busy = true
		up = not up
		local tw = TweenService:Create(root, TweenInfo.new(P.rollup, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut), { CFrame = if up then open else closed })
		tw:Play()
		sfx("zm_door", root, 0.7)
		tw.Completed:Wait()
		busy = false
	end
	local bf = gf:FindFirstChild("Buttons")
	for _, b in (if bf then bf:GetChildren() else {}) do
		if b:IsA("BasePart") then prompt(b, "GARAGE DOOR", 7).Triggered:Connect(toggle) end
	end
end

local roomLight: { [string]: (boolean?) -> () } = {} -- (29 Nov: a room's switch by name, for Studio tests: HuntProps.light)
-- (29 Nov, the owner: "the ceiling lights i can see dont turn off!") a room's glowing pieces: the kit's hh_glow_<room>
-- models (the fittings' discs, the coves), and any Neon or lit part under its lamps; off = plain and dimmed, kept to
-- put back exactly
local GLOW_OFF = Color3.fromRGB(150, 146, 138)
local function glowsOf(root: Instance, lights: Instance?, room: string): { BasePart }
	local out = {}
	local shell = root:FindFirstChild("Shell")
	for _, m in (if shell then shell:GetChildren() else {}) do
		if m.Name == "hh_glow_" .. room then
			for _, d in m:GetDescendants() do if d:IsA("BasePart") then table.insert(out, d) end end
		end
	end
	for _, lm in (if lights then lights:GetChildren() else {}) do
		if lm:GetAttribute("Room") == room then
			for _, d in lm:GetDescendants() do if d:IsA("BasePart") and d.Material == Enum.Material.Neon then table.insert(out, d) end end
		end
	end
	return out
end
local function switches(root: Instance, sf: Instance)
	local lights = root:FindFirstChild("Lights")
	local on: { [string]: boolean } = {}
	for _, s in sf:GetChildren() do
		if not s:IsA("BasePart") then continue end
		local room = s:GetAttribute("Room")
		if type(room) ~= "string" then continue end
		on[room] = true
		root:SetAttribute("Light_" .. room, true) -- (client/HuntLights darkens the room for anyone inside it while off)
		local glows = glowsOf(root, lights, room)
		local was: { [BasePart]: { m: Enum.Material, c: Color3 } } = {}
		for _, g in glows do was[g] = { m = g.Material, c = g.Color } end
		local function flip(v: boolean?)
			on[room] = if v == nil then not on[room] else v
			root:SetAttribute("Light_" .. room, on[room])
			for _, lm in (if lights then lights:GetChildren() else {}) do
				if lm:GetAttribute("Room") == room then
					for _, l in lm:GetDescendants() do if l:IsA("Light") then l.Enabled = on[room] end end
				end
			end
			for g, w in was do
				if g.Parent then
					if on[room] then g.Material = w.m; g.Color = w.c else g.Material = Enum.Material.SmoothPlastic; g.Color = GLOW_OFF end
				end
			end
			sfx("hunt_switch", s, 0.6)
		end
		roomLight[room] = flip
		prompt(s, "LIGHTS", 7).Triggered:Connect(function() flip() end)
	end
end

local SCREEN_ON = Color3.fromRGB(118, 146, 168)
local SCREEN_OFF = Color3.fromRGB(100, 110, 122)   -- (judges rounds 3-9: off = a lit slate glow (Neon), never a black slab)
local function props(pf: Instance, zone: BasePart?)
	for _, p in pf:GetChildren() do
		local kind = p:GetAttribute("Kind")
		if kind == "tv" and p:IsA("BasePart") then
			local tv = p
			local glow = Instance.new("SurfaceLight"); glow.Face = Enum.NormalId.Back; glow.Range = 12; glow.Brightness = 0.7
			glow.Angle = 100; glow.Color = SCREEN_ON; glow.Enabled = false; glow.Parent = tv
			local on = false
			-- (owner, 28 Nov: "a TV remote changing channels") while it's on, CHANNEL (R / Y) steps through plain
			-- pictures: colour washes, nothing readable
			local CH = { SCREEN_ON, Color3.fromRGB(150, 118, 96), Color3.fromRGB(96, 138, 110), Color3.fromRGB(128, 112, 160), Color3.fromRGB(170, 160, 120) }
			local ch = 1
			local chPr = prompt(tv, "CHANNEL", 12)
			chPr.KeyboardKeyCode = Enum.KeyCode.R; chPr.GamepadKeyCode = Enum.KeyCode.ButtonY
			chPr.Exclusivity = Enum.ProximityPromptExclusivity.AlwaysShow; chPr.UIOffset = Vector2.new(0, 64); chPr.Enabled = false
			chPr.Triggered:Connect(function()
				ch = ch % #CH + 1
				tv.Color = CH[ch]; glow.Color = CH[ch]
				sfx("remote_click", tv, 0.5)
			end)
			local tvPr = prompt(tv, "TV", 12)
			tvPr.Exclusivity = Enum.ProximityPromptExclusivity.AlwaysShow
			tvPr.Triggered:Connect(function()
				on = not on
				ch = 1
				tv.Color = if on then SCREEN_ON else SCREEN_OFF
				glow.Color = SCREEN_ON
				tv.Material = if on then Enum.Material.SmoothPlastic else Enum.Material.Neon
				glow.Enabled = on
				chPr.Enabled = on
				sfx("remote_click", tv, 0.5)
			end)
		elseif kind == "tap" and p:IsA("BasePart") then
			local tap = p
			local at = Instance.new("Attachment"); at.Name = "Spout"; at.Parent = tap
			local e = Instance.new("ParticleEmitter")
			e.Name = "Water"; e.Enabled = false; e.Rate = 70; e.Lifetime = NumberRange.new(0.25, 0.35)
			e.Speed = NumberRange.new(2, 3); e.SpreadAngle = Vector2.new(4, 4); e.Acceleration = Vector3.new(0, -70, 0)
			e.EmissionDirection = Enum.NormalId.Bottom; e.Size = NumberSequence.new(0.18, 0.08)
			e.Color = ColorSequence.new(Color3.fromRGB(196, 222, 236)); e.Transparency = NumberSequence.new(0.25, 0.6)
			e.LightEmission = 0.1; e.Parent = at
			local running = false
			prompt(tap, "TAP", 6).Triggered:Connect(function()
				if running then return end
				running = true
				e.Enabled = true
				sfx("hunt_tap", tap, 0.5)
				task.delay(P.tap, function() e.Enabled = false; running = false end)
			end)
		elseif kind == "toilet" and p:IsA("BasePart") then
			local t = p
			local busy = false
			prompt(t, "FLUSH", 6).Triggered:Connect(function()
				if busy then return end
				busy = true
				sfx("hunt_flush", t, 0.6)
				task.delay(3, function() busy = false end)
			end)
		elseif kind == "fridge" and p:IsA("Model") then
			local m = p :: Model
			local hinge = m.PrimaryPart
			local leaf = m:FindFirstChild("Leaf") :: BasePart?
			if not (hinge and leaf) then continue end
			local closed = hinge.CFrame
			local inside = hinge:FindFirstChild("Inside") :: PointLight?
			local open = false
			prompt(leaf, "FRIDGE", 7).Triggered:Connect(function()
				if open then return end
				open = true
				TweenService:Create(hinge, TweenInfo.new(0.35, Enum.EasingStyle.Quad), { CFrame = closed * CFrame.Angles(0, -math.rad(100), 0) }):Play()
				if inside then inside.Enabled = true end
				sfx("hunt_fridge", leaf, 0.5)
				task.delay(P.fridge, function()
					TweenService:Create(hinge, TweenInfo.new(0.45, Enum.EasingStyle.Quad), { CFrame = closed }):Play()
					task.delay(0.45, function() if inside then inside.Enabled = false end; open = false end)
				end)
			end)
		elseif kind == "ball" and p:IsA("BasePart") then
			local ball = p
			local home = ball:GetAttribute("Home")
			ball.Anchored = false
			pcall(function() ball:SetNetworkOwner(nil) end)
			-- home again when it has been out of the lot (or fallen through) for a while
			local outSince: number? = nil
			task.spawn(function()
				while ball.Parent do
					task.wait(1)
					local inLot = true
					if zone then
						local rel = zone.CFrame:PointToObjectSpace(ball.Position)
						inLot = math.abs(rel.X) <= zone.Size.X / 2 and math.abs(rel.Z) <= zone.Size.Z / 2 and rel.Y > -zone.Size.Y / 2
					end
					if inLot then outSince = nil
					elseif not outSince then outSince = os.clock()
					elseif os.clock() - outSince > P.ballHome and typeof(home) == "Vector3" then
						ball.AssemblyLinearVelocity = Vector3.zero; ball.AssemblyAngularVelocity = Vector3.zero
						ball.CFrame = CFrame.new(home); outSince = nil
					end
				end
			end)
		end
	end
end

-- (owner, 27 Nov, playing it live: "Outside the new items aren't there it's just game passes for standard mode and coins
-- for Robux") the terrace's three tables show HOUSE HUNT's own items, the round's pick-table pieces (the intro kit's hiT_
-- models, as HuntItems lays them), each with its name and price; they're picked from the tables by the garage once a
-- round starts. The shop stays in the menu
local SHOW = { { "bandage", "medkit", "spray" }, { "bat", "beartrap" }, { "taser", "propgun" } } -- (west to east)
local function tables(tf: Instance)
	-- (29 Nov, main: the patio's three tables are the Robux store again, VIP / COINS / CASES opening the shop on that tab;
	-- the HOUSE HUNT items are shown on the driveway's lobby pick tables, HuntItems.lobby, where a round lays them)
	if HC.TABLES then
		for _, t in tf:GetChildren() do
			if not t:IsA("BasePart") then continue end
			local tab = HC.TABLES[t:GetAttribute("Tab")]
			if not tab then continue end
			local pr = prompt(t, tab.label, 9)
			pr:SetAttribute("ShopOpen", tab.open) -- (ShopClient opens the shop on that tab, on the client that pressed it)
		end
		return
	end
	local kit = game:GetService("ReplicatedStorage"):FindFirstChild(HC.INTRO and HC.INTRO.kit or "")
	local P = HC.PICKS or {}
	local byId: { [string]: any } = {}
	for _, it in P.items or {} do byId[it.id] = it end
	local list: { BasePart } = {}
	for _, t in tf:GetChildren() do if t:IsA("BasePart") then table.insert(list, t) end end
	table.sort(list, function(a, b) return a.Position.X < b.Position.X end)
	for i, t in list do
		local ids = SHOW[i] or {}
		-- (HuntBuild's prompt part stands 1.9 up and 3.4 out in front of the table's middle; the top is 3.1 up: 28 Nov,
		-- the vehicles session's tables at the avatar's scale)
		local top = t.Position - Vector3.new(0, 1.9, 3.4) + Vector3.new(0, 3.12, 0)
		local T = CFrame.new(top) * CFrame.Angles(0, math.pi, 0) -- (as the round's tables lay them, facing the same way)
		for k, id in ids do
			local it = byId[id]
			if not it then continue end
			local x = (k - (#ids + 1) / 2) * (if #ids >= 3 then 3.0 else 4.0)
			local at = T * CFrame.new(x, 0, 0) * CFrame.Angles(0, math.rad(it.yaw or 0), 0)
			local src = kit and kit:FindFirstChild("hiT_" .. id)
			if src then
				local sc = (P.itemScale or 1.6) * (it.scale or 1)
				local m = src:Clone() :: Model
				m.Name = "Show_" .. id
				for _, d in m:GetDescendants() do
					if d:IsA("BasePart") then
						local lc = d.CFrame
						d.Size *= sc
						d.CFrame = at * (CFrame.new(lc.Position * sc) * lc.Rotation)
						d.Anchored = true; d.CanCollide = false; d.CanTouch = false
					end
				end
				m.Parent = tf
			end
			local pt = Instance.new("Part")
			pt.Name = "Show_" .. id .. "_Prompt"; pt.Anchored = true; pt.CanCollide = false; pt.CanQuery = false; pt.CanTouch = false
			pt.Transparency = 1; pt.Size = Vector3.new(2.4, 2.4, 2.4); pt.CFrame = at * CFrame.new(0, 1.2, 0)
			pt.Parent = tf
			local pr = prompt(pt, "PICKED AT A ROUND'S START", 8)
			pr.ObjectText = it.name .. (if (it.price or 0) > 0 then ("  $%d"):format(it.price) else "  FREE")
			pr.Exclusivity = Enum.ProximityPromptExclusivity.OnePerButton
		end
	end
end

local wired: { [Instance]: boolean } = {}
local doorList: { Door } = {}
function HuntProps.wire(model: Instance): string
	local hf = model:FindFirstChild("Hunt")
	if not hf or wired[hf] then return "nothing to wire" end
	wired[hf] = true
	local zone = hf:FindFirstChild("Zone") :: BasePart?
	local df = hf:FindFirstChild("Doors")
	local nd = 0
	for _, m in (if df then df:GetChildren() else {}) do
		if not m:IsA("Model") or not m.PrimaryPart then continue end
		local slide = m:GetAttribute("Slide")
		local to = m:GetAttribute("SwingTo")
		local d: Door = { m = m, hinge = m.PrimaryPart, closed = m.PrimaryPart.CFrame, w = tonumber(m:GetAttribute("Width")) or 6,
			slide = if type(slide) == "number" then slide else nil, to = if typeof(to) == "Vector3" then to else nil,
			open = false, lastNear = -math.huge }
		-- (29 Nov, the owner: "doors in general open but you cant close them back") the leaf's prompt opens and closes it,
		-- away from whoever pressed it; nothing opens or shuts a door on its own any more
		local leaf = m:FindFirstChild("Leaf") :: BasePart?
		if leaf then
			local pr = prompt(leaf, "OPEN", 8)
			pr.Exclusivity = Enum.ProximityPromptExclusivity.OnePerButton
			pr.Triggered:Connect(function(who: Player)
				if d.open then shutDoor(d) else
					local r = who.Character and who.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
					openDoor(d, if r then r.Position else doorCentre(d))
				end
			end)
			d.pr = pr
		end
		table.insert(doorList, d)
		nd += 1
	end
	local gf = hf:FindFirstChild("Garage")
	if gf then rollup(gf) end
	local sf = hf:FindFirstChild("Switches")
	if sf then switches(model, sf) end
	local pf = hf:FindFirstChild("Props")
	if pf then props(pf, zone) end
	local tf = hf:FindFirstChild("Tables")
	if tf then tables(tf) end
	-- (owner, 28 Nov: the fun props: the washing machine, the oven, the coffee maker, the grill, the toaster, the shower)
	local ff = hf:FindFirstChild("Fun")
	if ff then
		local ok, HuntFun = pcall(require, script.Parent:WaitForChild("HuntFun"))
		if ok then (HuntFun :: any).wire(ff) end
	end
	return ("wired %s: %d doors"):format(model.Name, nd)
end

-- the doors' heartbeat: anyone alive within reach of a door's middle opens it (away from them); it shuts doorShut s
-- after the last body left. (dummies and the round's bots count too once they're Characters in workspace)
local acc = 0
RunService.Heartbeat:Connect(function(dt)
	acc += dt
	if acc < 0.12 then return end
	acc = 0
	if #doorList == 0 then return end
	local rs = roots()
	local now = os.clock()
	for _, d in doorList do
		if not d.m.Parent then continue end
		local c = doorCentre(d)
		local nearest: Vector3? = nil
		local nd = HC.PROPS.doorReach
		for _, r in rs do
			local dd = (r.Position - c).Magnitude
			if dd < nd then nearest, nd = r.Position, dd end
		end
		if nearest then d.lastNear = now end -- (the prompt opens and shuts it: 29 Nov)
	end
end)

-- (Studio tests) a room's lights on / off / flipped (nil), as its switch would
function HuntProps.light(room: string, v: boolean?): string
	local f = roomLight[room]
	if not f then return "no switch for " .. tostring(room) end
	f(v)
	return room .. " lights " .. tostring(v)
end

return HuntProps
