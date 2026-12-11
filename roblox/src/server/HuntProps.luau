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

local function prompt(at: Instance, action: string, dist: number?): ProximityPrompt
	local p = Instance.new("ProximityPrompt")
	p.ActionText = action; p.ObjectText = ""
	p.KeyboardKeyCode = Enum.KeyCode.F; p.GamepadKeyCode = Enum.KeyCode.ButtonX
	p.HoldDuration = 0; p.MaxActivationDistance = dist or 8; p.RequiresLineOfSight = false
	p.Style = Enum.ProximityPromptStyle.Default
	p:SetAttribute("HuntWired", true) -- (10 Dec: a round's copy strips these before it's wired: HuntProps.wire)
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
type Door = { m: Model, hinge: BasePart, closed: CFrame, w: number, slide: number?, step: number?, to: Vector3?, open: boolean, lastNear: number, tw: Tween?, pr: ProximityPrompt? }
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
	d.m:SetAttribute("Open", true) -- (3 Dec: HuntHide's closets hear it; setting it opens the door too)
	local cf: CFrame
	if d.slide then
		-- (lift and slide: back off the fixed half's plane first, then along the track behind it)
		local back = d.closed * CFrame.new(0, 0, -(d.step or 0.4))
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
	d.m:SetAttribute("Open", false)
	if d.slide then
		local back = d.closed * CFrame.new(0, 0, -(d.step or 0.4))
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
-- (3 Dec, main for the owner: "real lighting") the house's lamps as HuntConfig.LAMPS has them, once per house (the
-- lobby's, a round's copy: a copy made from a set-up house keeps its Base and skips): every lamp's Base (its full
-- Brightness, what client/HuntLights fades to and from); a room's ceiling lamp brighter, further, with shadows, and a
-- soft fill beside it. The porch and patio lamps stay as built
local function lamps(lights: Instance?)
	local LP = HC.LAMPS or {}
	for _, lm in (if lights then lights:GetChildren() else {}) do
		local room = lm:GetAttribute("Room")
		for _, l in lm:GetChildren() do
			if not l:IsA("Light") or l:GetAttribute("Base") ~= nil then continue end
			local room_ = if type(room) == "string" then room else ""
			if room_ ~= "" and not (LP.outside and LP.outside[room_]) and l.Name ~= "Fill" then
				l.Brightness *= (LP.gain or 1)
				if l:IsA("SpotLight") or l:IsA("PointLight") then (l :: any).Range = math.min(60, (l :: any).Range + (LP.reach or 0)) end
				l.Shadows = LP.shadows == true
				if LP.fill and LP.fill > 0 and lm:IsA("BasePart") and not lm:FindFirstChild("Fill") then
					local fl = Instance.new("PointLight")
					fl.Name = "Fill"; fl.Brightness = LP.fill; fl.Range = LP.fillRange or 20; fl.Color = l.Color; fl.Shadows = false
					fl:SetAttribute("Base", fl.Brightness)
					fl.Parent = lm
				end
			end
			l:SetAttribute("Base", l.Brightness)
		end
	end
end
local function switches(root: Instance, sf: Instance)
	local lights = root:FindFirstChild("Lights")
	lamps(lights)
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
			-- (3 Dec: the lamps themselves fade on every screen, client/HuntLights, from this attribute; the glows and
			-- the click are here)
			root:SetAttribute("Light_" .. room, on[room])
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
			-- (29 Nov, the owner: "sink isnt hollow it should be able to fill up with water, water comes out above the
			-- faucet") the tap part sits at the spout's tip (props3): the stream falls from there to the bowl's floor, and
			-- the bowl fills while it runs (a water part rising to its Fill height) and drains when it's turned off
			local tap = p
			local at = Instance.new("Attachment"); at.Name = "Spout"; at.Parent = tap
			local bowl, bsz, fill = tap:GetAttribute("Bowl"), tap:GetAttribute("BowlSize"), tonumber(tap:GetAttribute("Fill"))
			local drop = if typeof(bowl) == "CFrame" then math.max(0.3, tap.Position.Y - bowl.Position.Y) else 1.6
			local v0, g = 2.5, 70
			local fall = (-v0 + math.sqrt(v0 * v0 + 2 * g * drop)) / g -- (the seconds a drop takes to the bowl's floor)
			local e = Instance.new("ParticleEmitter")
			e.Name = "Water"; e.Enabled = false; e.Rate = 80; e.Lifetime = NumberRange.new(fall * 0.95, fall)
			e.Speed = NumberRange.new(v0 - 0.3, v0 + 0.3); e.SpreadAngle = Vector2.new(2, 2); e.Acceleration = Vector3.new(0, -g, 0)
			e.EmissionDirection = Enum.NormalId.Bottom; e.Size = NumberSequence.new(0.16, 0.1)
			e.Color = ColorSequence.new(Color3.fromRGB(196, 222, 236)); e.Transparency = NumberSequence.new(0.25, 0.5)
			e.LightEmission = 0.1; e.Parent = at
			local water: Part? = nil
			if typeof(bowl) == "CFrame" and typeof(bsz) == "Vector3" and fill then
				local w = Instance.new("Part")
				w.Name = "Water"; w.Anchored = true; w.CanCollide = false; w.CanQuery = false; w.CanTouch = false; w.CastShadow = false
				w.Material = Enum.Material.Glass; w.Color = Color3.fromRGB(150, 196, 214); w.Transparency = 1
				w.Size = Vector3.new(bsz.X, 0.05, bsz.Z); w.CFrame = bowl * CFrame.new(0, 0.025, 0)
				w.Parent = tap
				water = w
			end
			local function level(): number
				return if water and water.Transparency < 1 then water.Size.Y else 0
			end
			local function toLevel(h: number, t: number)
				local w = water
				if not (w and typeof(bowl) == "CFrame" and typeof(bsz) == "Vector3") then return end
				local hh = math.max(0.05, h)
				if h > 0.02 then w.Transparency = 0.35 end
				local tw = TweenService:Create(w, TweenInfo.new(math.max(0.05, t), Enum.EasingStyle.Linear), { Size = Vector3.new(bsz.X, hh, bsz.Z), CFrame = bowl * CFrame.new(0, hh / 2, 0) })
				tw:Play()
				if h <= 0.02 then tw.Completed:Connect(function(st) if st == Enum.PlaybackState.Completed then w.Transparency = 1 end end) end
			end
			local on, gen = false, 0
			local pr = prompt(tap, "TAP", 6)
			local function turn(v: boolean)
				on = v; gen += 1
				local my = gen
				e.Enabled = v
				pr.ActionText = if v then "OFF" else "TAP"
				if v then
					sfx("hunt_tap", tap, 0.5)
					if fill then toLevel(fill, (fill - level()) / fill * P.tapFill) end
					task.delay(P.tapOn, function() if gen == my and on then turn(false) end end) -- (nobody leaves one running)
				elseif fill then
					toLevel(0, level() / fill * P.tapDrain)
				end
			end
			pr.Triggered:Connect(function() turn(not on) end)
		elseif kind == "hinged" and p:IsA("Model") then
			-- (29 Nov, props3: the oven's door, the fridge's two doors, the freezer's lid, the toilet's lid) opens and
			-- shuts on its prompt; its Open attribute drives it too (HuntFun opens the oven's door for a climb-in)
			local m = p :: Model
			local hinge = m.PrimaryPart
			local leaf = m:FindFirstChild("Leaf") :: BasePart?
			if not (hinge and leaf) then continue end
			local closed = hinge.CFrame
			local deg = math.rad(tonumber(m:GetAttribute("OpenDeg")) or 90)
			local axis = m:GetAttribute("Axis")
			local openCF = closed * (if axis == "y" then CFrame.Angles(0, deg, 0) elseif axis == "z" then CFrame.Angles(0, 0, deg) else CFrame.Angles(deg, 0, 0))
			local inside = hinge:FindFirstChild("Inside") :: PointLight?
			local fridge = string.sub(m.Name, 1, 6) == "Fridge"
			local isOpen = false
			local tw: Tween? = nil
			local pr: ProximityPrompt? = nil
			local function set(v: boolean)
				if v == isOpen then return end
				isOpen = v
				if tw then tw:Cancel() end
				local t = TweenService:Create(hinge, TweenInfo.new(if v then 0.35 else 0.45, Enum.EasingStyle.Quad), { CFrame = if v then openCF else closed })
				tw = t
				t:Play()
				if inside then
					if v then inside.Enabled = true else t.Completed:Connect(function(st) if st == Enum.PlaybackState.Completed and not isOpen then inside.Enabled = false end end) end
				end
				if pr then pr.ActionText = if v then "CLOSE" else "OPEN" end
				if fridge then sfx("hunt_fridge", leaf, 0.45) else sfx(if v then "hunt_door_open" else "hunt_door_shut", leaf, 0.3) end
				if m:GetAttribute("Open") ~= v then m:SetAttribute("Open", v) end
				-- (3 Dec) a toilet's seat only with its lid up (HubSeats: SeatOff)
				local sv = m:FindFirstChild("Seat") :: ObjectValue?
				if sv and sv.Value then sv.Value:SetAttribute("SeatOff", not v) end
			end
			if not m:GetAttribute("NoPrompt") then
				local q = prompt(leaf, "OPEN", 7)
				q.Exclusivity = Enum.ProximityPromptExclusivity.OnePerButton
				q.Triggered:Connect(function() set(not isOpen) end)
				pr = q
			end
			m:GetAttributeChangedSignal("Open"):Connect(function() set(m:GetAttribute("Open") == true) end)
		elseif (kind == "slider" or kind == "swap") and p:IsA("Model") then
			-- (3 Dec, the big house's hide pieces: a drawer slides out, the tub's curtain swaps drawn for gathered) on its
			-- prompt, and on its Open attribute (HuntHide shuts it behind a hider)
			local m = p :: Model
			local hinge = m.PrimaryPart
			local leaf = m:FindFirstChild("Leaf") :: BasePart?
			if not (hinge and leaf) then continue end
			local closed = hinge.CFrame
			local off = m:GetAttribute("Slide")
			local isOpen = false
			local pr: ProximityPrompt? = nil
			local function set(v: boolean)
				if v == isOpen then return end
				isOpen = v
				if kind == "slider" and typeof(off) == "Vector3" then
					TweenService:Create(hinge, TweenInfo.new(0.3, Enum.EasingStyle.Quad), { CFrame = if v then closed * CFrame.new(off) else closed }):Play()
				else
					for _, which in { "Shut", "Open" } do
						local sm = m:FindFirstChild(which)
						for _, d in (if sm then sm:GetDescendants() else {}) do
							if d:IsA("BasePart") then
								if d:GetAttribute("Seen") == nil then d:SetAttribute("Seen", d.Transparency) end
								d.Transparency = if (which == "Open") == v then (d:GetAttribute("Seen") :: number) else 1
							end
						end
					end
				end
				if pr then pr.ActionText = if v then "CLOSE" else "OPEN" end
				sfx(if v then "hunt_door_open" else "hunt_door_shut", leaf, 0.3)
				if m:GetAttribute("Open") ~= v then m:SetAttribute("Open", v) end
			end
			local q = prompt(leaf, "OPEN", 7)
			q.Exclusivity = Enum.ProximityPromptExclusivity.OnePerButton
			q.Triggered:Connect(function() set(not isOpen) end)
			pr = q
			m:GetAttributeChangedSignal("Open"):Connect(function() set(m:GetAttribute("Open") == true) end)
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
		elseif kind == "ball" and p:IsA("BasePart") and not p:GetAttribute("Basketball") then -- (29 Nov: the basketball is HuntBall's)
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
	-- (3 Dec: rounds' copies are wired too, and destroyed after: their doors leave the list)
	for i = #doorList, 1, -1 do if not doorList[i].m:IsDescendantOf(workspace) then table.remove(doorList, i) end end
	for f in wired do if not f:IsDescendantOf(workspace) then wired[f] = nil end end
	local hf = model:FindFirstChild("Hunt")
	if not hf or wired[hf] then return "nothing to wire" end
	wired[hf] = true
	-- (10 Dec, the owner: "You can't open doors" in a round) a round's map is a copy of the wired lobby house, so it came
	-- with the lobby's prompts on its doors, switches, props and hiding spots, cloned without their handlers: wiring it
	-- added a second prompt beside each, and the dead one could be the one shown. the copy's cloned ones go first
	local stripped = 0
	for _, d in model:GetDescendants() do
		if d:IsA("ProximityPrompt") and d:GetAttribute("HuntWired") == true then d:Destroy(); stripped += 1 end
	end
	local zone = hf:FindFirstChild("Zone") :: BasePart?
	local df = hf:FindFirstChild("Doors")
	local nd = 0
	for _, m in (if df then df:GetChildren() else {}) do
		if not m:IsA("Model") or not m.PrimaryPart then continue end
		local slide = m:GetAttribute("Slide")
		local to = m:GetAttribute("SwingTo")
		local d: Door = { m = m, hinge = m.PrimaryPart, closed = m.PrimaryPart.CFrame, w = tonumber(m:GetAttribute("Width")) or 6,
			slide = if type(slide) == "number" then slide else nil, to = if typeof(to) == "Vector3" then to else nil,
			step = tonumber(m:GetAttribute("Step")),
			open = false, lastNear = -math.huge }
		-- (29 Nov, the owner: "doors in general open but you cant close them back") the leaf's prompt opens and closes it,
		-- away from whoever pressed it; nothing opens or shuts a door on its own any more
		local leaf = m:FindFirstChild("Leaf") :: BasePart?
		if leaf then
			local pr = prompt(leaf:FindFirstChild("Handle") or leaf, "OPEN", 8) -- (29 Nov: at the handle, the leaf's free edge)
			pr.Exclusivity = Enum.ProximityPromptExclusivity.OnePerButton
			pr.Triggered:Connect(function(who: Player)
				if d.open then shutDoor(d) else
					local r = who.Character and who.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
					openDoor(d, if r then r.Position else doorCentre(d))
				end
			end)
			d.pr = pr
		end
		-- (3 Dec) its Open attribute drives it too (HuntHide shuts a closet behind a hider), from the front (+z) side
		m:GetAttributeChangedSignal("Open"):Connect(function()
			local v = m:GetAttribute("Open") == true
			if v and not d.open then openDoor(d, (d.closed * CFrame.new(d.w / 2, 4.5, 3)).Position)
			elseif not v and d.open then shutDoor(d) end
		end)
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
	-- (3 Dec, the owner: "hiding INSIDE drawers, fridges, closets") the hiding spots
	local nh = 0
	if hf:FindFirstChild("Hides") then
		local ok, HuntHide = pcall(require, script.Parent:WaitForChild("HuntHide"))
		if ok then nh = (HuntHide :: any).wire(model) else warn("[HuntProps] " .. tostring(HuntHide)) end
	end
	-- (3 Dec) the decoys: a fresh random set of the prop-gun props as decor (each round's copy is wired at its start)
	local nd2 = 0
	if hf:FindFirstChild("Decoys") then
		local ok, HuntDecoys = pcall(require, script.Parent:WaitForChild("HuntDecoys"))
		if ok then nd2 = (HuntDecoys :: any).shuffle(model) else warn("[HuntProps] " .. tostring(HuntDecoys)) end
	end
	return ("wired %s: %d doors, %d hiding spots, %d decoys (%d cloned prompts stripped)"):format(model.Name, nd, nh, nd2, stripped)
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
