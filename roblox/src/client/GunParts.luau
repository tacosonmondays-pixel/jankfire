--!strict
-- the pieces of a gun that move in your hands (batch 3): mags that drop and come back, charging handles, the pump,
-- the bolt, the Yeehaw's lever and hammer, the Belt Sander's feed cover, belt and glowing barrel, Plan B's slide, the
-- Revolver's cylinder and hammer, Half a Shotgun breaking open, and the whole-gun twirls (lever spin-cock, the
-- Revolver round your finger). the web game moves named nodes of the Blender model (public/js/rifles.js, sidearms.js,
-- reloads.js, glbkit.js); here every piece of the viewmodel hangs off the root on a Weld this module drives, and a
-- piece knows its node by its name ("mag_wzB__ar_mag" hangs off "mag"). where a node turns and how far it goes is in
-- the gun's row (Weapons mdl.parts); the timings are the clips' `ch` channels (Reloads.luau, generated).
local GunParts = {}
-- (3 Dec 2026) a skin's flourishes: draw / inspect / idle / kill moves of the whole weapon (shared/Flourish.luau)
local Flourish = require(game:GetService("ReplicatedStorage"):WaitForChild("Jankfire"):WaitForChild("Flourish"))
local SfxM: any = nil -- (Sfx, loaded on a flourish's first sound)
local FxM: any = nil -- (FlourishFx, loaded on a flourish's first effect)

type Piece = { part: BasePart, weld: Weld, rest: CFrame, node: string, last: CFrame?, hidden: boolean }
export type State = {
	root: BasePart, k: number, parts: { [string]: any }, all: { Piece }, nodes: { [string]: { Piece } },
	cylA: number, cylTo: number, hamT: number, kickT: number, heat: number, heatPiece: BasePart?, heatShown: number,
	jarShow: number?, jarBob: number?,
	-- (weapons batch A) the Minigun's barrels: their turn and how fast; whose gun (nil = your viewmodel); the Water
	-- Pistol's tank as shown (0..1, eased) and each tank piece's full size
	barA: number?, spinV: number?, owner: Player?, waterShow: number?, waterSize: { [BasePart]: Vector3 }?,
	-- (the Scythe's two forms) each moving node's move to where it sits in the other form and the root it turns about
	-- (root space, scaled), the switch's length; and whether whose gun this is has been looked up (a third-person copy
	-- is parented after attach)
	form: { [string]: { cf: CFrame, at: Vector3 } }?, formTime: number?, ownerSeen: boolean?,
	shotT: number?, -- (weapons batch C) when it last fired: the round in the muzzle is gone till it's refilled
	-- (the balisong skin) the flip playing, its clock, whether this draw has started its flip, the idle time
	balSeq: { { number } }?, balT: number?, balDraw: boolean?, balIdle: number?,
	-- (a skin's flourish, Flourish.luau) the move playing, its clock, its next sound, the idle time, the owner's last
	-- server stamp seen (and whether one has been read yet), whether this is your own first-person weapon
	flMove: any?, flT: number?, flSnd: number?, flFx: number?, flIdle: number?, flSeen: any?, flInit: boolean?, flFP: boolean?,
	flClipReq: string?, -- (the move's hand clip, waiting for the viewmodel or ThirdPerson to play it)
	flKill: any?, flKillT: number?, -- (a kill's move waiting for the swing that made it to end)
}
-- your own last form switch (os.clock: Arsenal sets it); anyone else's is their FormT attribute (server time, Combat)
GunParts.myFormT = -math.huge
-- your own Minigun's spin, 0..1 (Arsenal sets it every frame); anyone else's comes from their Spin attribute
GunParts.mySpin = 0
export type Ctx = { clip: string?, t: number, anims: any, ammo: number, mag: number, reloading: boolean, now: number, firedT: number }

local function nodeOf(name: string): string
	local base = string.match(name, "^(.-)__") or name
	return (string.gsub(base, "_wz%a+$", ""))
end

-- (27 Nov 2026) A SKIN'S OWN MOVING PIECES, for a weapon whose row has none: the Butterfly is a working balisong
-- (owner: "Add the mechanics to the balisong so it can flip properly!! Like any joints it needs it"). Its model
-- (tools/roblox/gun_knife_skins.py butterfly, built OPEN) is in parts: `blade` (blade, tang, both pins), `safe` and `bite`
-- (the two channel handles, each turning on its own pin) and `latch` (on the bite handle's butt). File metres; keep in
-- step with the builder's BAL_* numbers. The hand holds the SAFE handle: the blade turns about the safe pin, the bite
-- handle about the bite pin as the blade carries it, the latch about its pivot as the bite handle carries it.
-- (4 Dec 2026, v3: a real 42-pattern's proportions, gun_knife_skins.py BAL_*: bands 13.6 mm, handles 128 mm)
local BAL_ZP, BAL_B, BAL_LH = -0.0275, 0.0136, 0.128
GunParts.SKIN_PARTS = {
	knife_butterfly = { balisong = {
		safe = Vector3.new(0, BAL_B / 2, BAL_ZP), bite = Vector3.new(0, -BAL_B / 2, BAL_ZP),
		latch = Vector3.new(0, -BAL_B / 2 - 0.01418, BAL_ZP + BAL_LH - 0.0025), -- (the pin in the bite handle's channel; v4: on the curve)
	} },
} :: { [string]: { [string]: any } }
-- (11 Dec 2026) a skin whose moving piece turns about another spot than its weapon's row says: the BETA Burst Rifle is the
-- old bullpup, its mag well behind the grip (the row's is the Vector's, in front). node = its at, file metres
GunParts.SKIN_AT = { burst_beta = { mag = Vector3.new(0, -0.0616, 0.0708) } } :: { [string]: { [string]: Vector3 } }

-- every piece of the gun onto a Weld (call it before the hands go on: they stay glued to the root and never twirl)
function GunParts.attach(m: Model, root: BasePart, k: number, parts: { [string]: any }?): State?
	local skin = m:GetAttribute("Skin")
	if not parts then -- (a skin's own moving pieces: the balisong)
		parts = if type(skin) == "string" then GunParts.SKIN_PARTS[skin] else nil
	end
	local fixAt = if parts and type(skin) == "string" then GunParts.SKIN_AT[skin] else nil
	if fixAt then -- (a copy: the row is the weapon's, shared)
		local own = table.clone(parts :: any)
		for node, at in fixAt do
			if type(own[node]) == "table" then own[node] = table.clone(own[node]); own[node].at = at end
		end
		parts = own
	end
	-- (3 Dec 2026) a skin's flourishes (the karambit's spins) and its wrap's on top (Kintsugi's glints): the row rides
	-- along as parts.flourish (WeaponModels.wrap stamps the wrap it put on as WrapId)
	local wrapId = m:GetAttribute("WrapId")
	local fl = Flourish.row(if type(skin) == "string" then skin else nil, if type(wrapId) == "string" then wrapId else nil)
	if fl then parts = table.clone(parts or {}); (parts :: any).flourish = fl end
	if not parts then return nil end
	local st: State = {
		root = root, k = k, parts = parts, all = {}, nodes = {},
		cylA = 0, cylTo = 0, hamT = 1, kickT = 1, heat = 0, heatPiece = nil, heatShown = -1,
	}
	for _, c in m:GetChildren() do
		if not c:IsA("BasePart") or c == root then continue end
		local wc = c:FindFirstChildOfClass("WeldConstraint")
		if wc then wc:Destroy() end
		local rest = root.CFrame:ToObjectSpace(c.CFrame)
		c:SetAttribute("InkRest", rest) -- (GunInk.client hangs the comic ink off moving pieces from this rest pose)
		local wd = Instance.new("Weld")
		wd.Part0 = root; wd.Part1 = c; wd.C0 = rest; wd.Parent = c
		local piece: Piece = { part = c, weld = wd, rest = rest, node = nodeOf(c.Name), last = nil, hidden = false }
		table.insert(st.all, piece)
		local list = st.nodes[piece.node] or {}
		st.nodes[piece.node] = list
		table.insert(list, piece)
		if parts.heat and string.find(c.Name, parts.heat.piece, 1, true) then st.heatPiece = c end
	end
	st.owner = game:GetService("Players"):GetPlayerFromCharacter(m.Parent)
	if fl and fl.draw then st.flMove, st.flT, st.flSnd, st.flFx, st.flClipReq = fl.draw, -(fl.draw.delay or 0), 1, 1, fl.draw.clip end -- (the draw: with the model)
	-- (a two-form weapon, the Scythe: the row says where each moving node goes in the other form, file metres; the
	-- switch eases it from there to here about its root. the kit bakes turns into its meshes, so measuring the two
	-- models would only slide the blade: guns-remodel, c0716af)
	local F = parts.form
	if F and type(F.set) == "table" then
		local offs: { [string]: { cf: CFrame, at: Vector3 } } = {}
		for node, d in F.set do
			if st.nodes[node] and typeof(d.cf) == "CFrame" and typeof(d.at) == "Vector3" then
				offs[node] = { cf = CFrame.new(d.cf.Position * k) * d.cf.Rotation, at = d.at * k }
			end
		end
		st.form, st.formTime = offs, tonumber(F.time) or 0.45
	end
	return st
end

-- a shot: the cylinder turns a chamber, the hammer falls, the slide kicks, the barrel warms
function GunParts.shot(st: State, w: any)
	local cyl = st.parts.cylinder
	if cyl then st.cylTo += cyl.step or math.pi / 3 end
	st.hamT, st.kickT = 0, 0
	st.shotT = os.clock()
	if w.heatUp then st.heat = math.min(1, st.heat + w.heatUp / (w.rate or 1)) end
end

-- a channel of the clip that's playing, the web game's sampleCh: smooth between its keys, held outside them
local function sample(c: Ctx, ch: string): { number }?
	local a = c.clip and c.anims[c.clip]
	local k = a and a.ch and a.ch[ch]
	if not k then return nil end
	local t = c.t
	local n = #k
	local function vals(row: { number }): { number }
		local out = table.create(#row - 1)
		for i = 2, #row do out[i - 1] = row[i] end
		return out
	end
	if t <= k[1][1] then return vals(k[1]) end
	if t >= k[n][1] then return vals(k[n]) end
	local i = 1
	while i < n - 1 and t >= k[i + 1][1] do i += 1 end
	local k0, k1 = k[i], k[i + 1]
	local u = math.clamp((t - k0[1]) / math.max(1e-6, k1[1] - k0[1]), 0, 1)
	u = u * u * (3 - 2 * u)
	local out = table.create(#k0 - 1)
	for j = 2, #k0 do out[j - 1] = k0[j] + ((k1[j] or k0[j]) - k0[j]) * u end
	return out
end

local function about(pivot: Vector3, rot: CFrame): CFrame
	return CFrame.new(pivot) * rot * CFrame.new(-pivot)
end
local function rx(a: number): CFrame return CFrame.Angles(a, 0, 0) end
local function rz(a: number): CFrame return CFrame.Angles(0, 0, a) end

-- the balisong's flips (see GunParts.step): [t s, safe, bite, latch]
local PI, BAL_FREE = math.pi, math.pi / 2
local BAL_SHUT = 2.3 -- (round 7: the latch over both butts of the CLOSED knife)
local BAL_IDLE = 7 -- (seconds holding it without a swing before it shows off)
-- (a flipper's timing, main 27 Nov: fast whips with tiny holds: each turn ~0.13-0.16 s, a 40-50 ms catch between)
-- (4 Dec 2026, round 2: re-timed to the feel of Rivals' own balisong, the owner's pick: bigger, slower fans (0.12-0.18
-- s a whip), the knife held up and shown between them. Only the poses and paths already checked are used)
local BAL_OPEN = { -- the opening flip: blade and closed bite handle whip out of the safe handle (a big one), a catch,
	-- the bite handle round into the hand, latched for a held-up beat; then a fan over and back on the way to rest
	{ 0, PI, PI, BAL_SHUT }, { 0.05, PI, PI, BAL_FREE }, { 0.18, 0, PI, BAL_FREE }, { 0.22, 0, PI, BAL_FREE }, { 0.34, 0, 0, BAL_FREE },
	{ 0.37, 0, 0, 0 }, { 0.40, 0, 0, 0 }, { 0.42, 0, 0, BAL_FREE }, { 0.50, 0, 0, BAL_FREE }, { 0.62, 0, PI, BAL_FREE },
	{ 0.65, 0, PI, BAL_FREE }, { 0.77, 0, 0, BAL_FREE }, { 0.80, 0, 0, 0 },
}
local BAL_INSPECT = { -- four fans (over, fold, out, in), latched and SHOWN open (0.88-1.58); over and folded, the closed
	-- knife shown (1.98-2.62, latched shut); out, in, latched (the same poses as before, the same straight paths between them:
	-- bal_pose.py's no-overlap check holds). The hand clip fl_butterfly_inspect (3.4 s) carries the shows
	{ 0, 0, 0, 0 }, { 0.06, 0, 0, BAL_FREE }, { 0.08, 0, 0, BAL_FREE }, { 0.24, 0, PI, BAL_FREE }, { 0.28, 0, PI, BAL_FREE },
	{ 0.44, PI, PI, BAL_FREE }, { 0.48, PI, PI, BAL_FREE }, { 0.64, 0, PI, BAL_FREE }, { 0.68, 0, PI, BAL_FREE },
	{ 0.84, 0, 0, BAL_FREE }, { 0.88, 0, 0, 0 }, { 1.58, 0, 0, 0 }, { 1.62, 0, 0, BAL_FREE }, { 1.78, 0, PI, BAL_FREE },
	{ 1.82, 0, PI, BAL_FREE }, { 1.98, PI, PI, BAL_FREE }, { 2.06, PI, PI, BAL_SHUT }, { 2.54, PI, PI, BAL_SHUT }, { 2.62, PI, PI, BAL_FREE },
	{ 2.78, 0, PI, BAL_FREE },
	{ 2.82, 0, PI, BAL_FREE }, { 2.98, 0, 0, BAL_FREE }, { 3.02, 0, 0, 0 },
}
local BAL_KILL = { -- (4 Dec 2026) a kill's quick fan (Flourish: the butterfly's kill): the bite handle over and back, latch
	{ 0, 0, 0, 0 }, { 0.06, 0, 0, BAL_FREE }, { 0.08, 0, 0, BAL_FREE }, { 0.22, 0, PI, BAL_FREE }, { 0.26, 0, PI, BAL_FREE },
	{ 0.40, 0, 0, BAL_FREE }, { 0.44, 0, 0, BAL_FREE }, { 0.49, 0, 0, 0 },
}
local function balAt(keys: { { number } }, t: number): (number, number, number)
	if t <= keys[1][1] then return keys[1][2], keys[1][3], keys[1][4] end
	for i = 1, #keys - 1 do
		local a, b = keys[i], keys[i + 1]
		if t <= b[1] then
			local u = math.clamp((t - a[1]) / math.max(1e-6, b[1] - a[1]), 0, 1)
			u = u * u * (3 - 2 * u)
			return a[2] + (b[2] - a[2]) * u, a[3] + (b[3] - a[3]) * u, a[4] + (b[4] - a[4]) * u
		end
	end
	local z = keys[#keys]
	return z[2], z[3], z[4]
end

-- (3 Dec 2026) A SKIN'S (AND ITS WRAP'S) FLOURISH (Flourish.luau): the move playing turns the whole weapon about the
-- row's pivot and plays its sounds and effects (FlourishFx). A swing,
-- stab or lunge (any clip but a draw) stops it dead, and so does your own fire or aim (GunParts.myBusyT, Arsenal); a
-- while doing nothing plays the idle move; someone else's inspect or kill comes as their FlourishK / FlourishT stamp
-- (FlourishServer). Sounds: on you for your own first-person weapon, out in the world for a third-person one
GunParts.myBusyT = -math.huge
local function flStart(st: State, mv: any): boolean
	if not mv then return false end
	st.flMove, st.flT, st.flSnd, st.flFx, st.flClipReq = mv, -(mv.delay or 0), 1, 1, mv.clip
	return true
end
-- your own inspect or kill (Arsenal): true if this weapon has that move (an idle move gives way; a kill cuts in), and
-- whether the move turns the weapon itself (false: effects only, so the gun's class clip can play under it)
function GunParts.flourish(st: State?, kind: string): (boolean, boolean)
	if not st then return false, false end
	local F = (st.parts :: any).flourish
	local mv = F and F[kind]
	if not mv then return false, false end
	if st.flMove and kind ~= "kill" and st.flMove ~= F.idle then return false, false end
	if kind == "kill" then st.flKill, st.flKillT = mv, os.clock(); return true, true end -- (it waits for the swing: flStep)
	if mv.bal then -- (the butterfly knife: its own balisong inspect)
		if st.balSeq then return false, false end
		st.balSeq, st.balT, st.balIdle = BAL_INSPECT, 0, 0
	end
	st.flIdle = 0
	return flStart(st, mv), mv.keys ~= nil or mv.bal == true
end
local function flStep(st: State, F: any, dt: number, c: Ctx): CFrame?
	local clip = c.clip
	if st.flFP == nil then
		local m = st.root.Parent
		if m and m.Parent then
			local cam = workspace.CurrentCamera
			st.flFP = cam ~= nil and st.root:IsDescendantOf(cam)
		end
	end
	if (clip and string.sub(clip, 1, 5) ~= "draw_" and string.sub(clip, 1, 8) ~= "inspect_" and string.sub(clip, 1, 3) ~= "fl_") or (st.flFP and os.clock() - GunParts.myBusyT < 0.5) then
		st.flMove = nil; st.flIdle = 0
	end
	local o = st.owner
	if o and not st.flFP then
		local ft = o:GetAttribute("FlourishT")
		if not st.flInit then
			st.flInit, st.flSeen = true, ft
		elseif ft ~= st.flSeen then
			st.flSeen = ft
			local kind = o:GetAttribute("FlourishK")
			if kind == "kill" and F.kill then
				st.flKill, st.flKillT = F.kill, os.clock()
			elseif not clip and type(kind) == "string" and kind == "inspect" then
				st.flIdle = 0; flStart(st, F[kind])
				if F[kind] and F[kind].bal and not st.balSeq then st.balSeq, st.balT, st.balIdle = BAL_INSPECT, 0, 0 end -- (the butterfly)
			end
		end
	end
	-- a kill's move starts once the swing that made it has ended (a swing's clip would cut it at once)
	if st.flKill then
		local m = st.root.Parent
		if os.clock() - (st.flKillT or 0) > 1.5 then
			st.flKill = nil
			if m then m:SetAttribute("FlKill", "expired") end
		elseif not clip and not (st.flFP and os.clock() - GunParts.myBusyT < 0.5) then
			local km = st.flKill
			st.flIdle = 0; flStart(st, km); st.flKill = nil
			if km.bal then st.balSeq, st.balT, st.balIdle = (if km.bal == "kill" then BAL_KILL else BAL_INSPECT), 0, 0 end -- (the butterfly)
			if m then m:SetAttribute("FlKill", "started") end
		elseif m and m:GetAttribute("FlKill") ~= "queued" then
			m:SetAttribute("FlKill", "queued")
		end
	end
	if not st.flMove then
		if clip then return nil end
		st.flIdle = (st.flIdle or 0) + dt
		if (st.flIdle :: number) > Flourish.IDLE_AFTER and F.idle then
			flStart(st, F.idle)
			st.flIdle = -Flourish.IDLE_RAND * math.random()
		end
		if not st.flMove then return nil end
	end
	local mv = st.flMove
	st.flT = (st.flT or 0) + dt
	local t = st.flT :: number
	if t < 0 then return nil end
	local snd = mv.snd
	if snd then
		while (st.flSnd :: number) <= #snd and t >= snd[st.flSnd :: number][1] do
			if not SfxM then
				local ok, m = pcall(require, script.Parent:WaitForChild("Sfx"))
				if ok then SfxM = m end
			end
			local name = snd[st.flSnd :: number][2]
			if SfxM then
				if st.flFP then SfxM.play(name) else SfxM.play(name, st.root.Position, 0.8) end
			end
			st.flSnd = (st.flSnd :: number) + 1
		end
	end
	local fx = mv.fx
	if fx then
		while (st.flFx :: number) <= #fx and t >= fx[st.flFx :: number][1] do
			if not FxM then
				local ok, m = pcall(require, script.Parent:WaitForChild("FlourishFx"))
				if ok then FxM = m end
			end
			local e = fx[st.flFx :: number]
			if FxM then pcall(FxM.play, e[2], st.root, e[3]) end
			st.flFx = (st.flFx :: number) + 1
		end
	end
	if t >= Flourish.length(mv) then st.flMove = nil; return nil end
	if not mv.keys or not F.pivot then return nil end -- (a wrap's effects alone: nothing turns)
	local a = Flourish.angle(mv, t)
	local rot = if F.axis == "y" then CFrame.Angles(0, a, 0) elseif F.axis == "z" then CFrame.Angles(0, 0, a) else CFrame.Angles(a, 0, 0)
	return CFrame.new(F.pivot * st.k) * rot * CFrame.new(-F.pivot * st.k)
end

-- the Belt Sander's barrel: dark -> red -> orange -> white-hot (public/js/rifles.js heatColor)
local C_DARK, C_RED, C_OR, C_HOT = Color3.fromRGB(42, 42, 44), Color3.fromRGB(154, 26, 6), Color3.fromRGB(255, 106, 16), Color3.fromRGB(255, 240, 176)
local function heatColor(h: number): Color3
	if h < 0.45 then return C_DARK:Lerp(C_RED, h / 0.45) end
	if h < 0.8 then return C_RED:Lerp(C_OR, (h - 0.45) / 0.35) end
	return C_OR:Lerp(C_HOT, (h - 0.8) / 0.2)
end

function GunParts.step(st: State, dt: number, c: Ctx, w: any)
	local k, P = st.k, st.parts
	local move: { [string]: CFrame } = {}
	local hide: { [string]: boolean } = {}
	st.hamT = math.min(1, st.hamT + dt); st.kickT = math.min(1, st.kickT + dt)
	local empty = c.ammo <= 0 and not c.reloading

	if P.mag then
		local v = sample(c, "mag")
		if v then
			if P.mag.dir then -- Plan B: the mag slides out along the grip's rake
				move.mag = CFrame.new(P.mag.dir * (v[1] * k))
				hide.mag = v[1] >= 0.18
			else -- [down, back, tip]
				move.mag = CFrame.new(0, v[1] * k, (v[2] or 0) * k) * about((P.mag.at or Vector3.zero) * k, rx(v[3] or 0))
				hide.mag = v[1] < -0.3
			end
		end
	end
	if P.box then -- (19 Nov 2026) the Minigun's ammo box: off at boxPop, the new one up and seated with the belt [down, back, tip]
		local v = sample(c, "box")
		if v then
			move.box = CFrame.new(0, v[1] * k, (v[2] or 0) * k) * about((P.box.at or Vector3.zero) * k, rx(v[3] or 0))
			hide.box = v[1] < -0.3
		end
	end
	if P.charge then
		local v = sample(c, "charge")
		if v then move.charge = CFrame.new(0, 0, v[1] * k) end
	end
	if P.cocker then -- (19 Nov 2026) Lefty & Righty's charging handle: back by travel (m) and home, reload_akimbo
		local v = sample(c, "cocker")
		if v then move.cocker = CFrame.new(0, 0, v[1] * (P.cocker.travel or 0.025) * k) end
	end
	if P.pump then
		local v = sample(c, "pump")
		if v then move.pump = CFrame.new(0, 0, v[1] * P.pump.travel * k) end
	end
	if P.bolt then
		local v = sample(c, "bolt")
		if v then move.bolt = CFrame.new(0, 0, (v[2] or 0) * P.bolt.travel * k) * about(P.bolt.at * k, rz(v[1] * P.bolt.lift)) end
	end
	if P.lever then
		local v = sample(c, "lever")
		if v then move.lever = about(P.lever.at * k, rx(v[1])) end
	end
	if P.lhammer then -- the model rests with the hammer down; between shots it sits cocked
		local v = sample(c, "lhammer")
		move.lhammer = about(P.lhammer.at * k, rx(if v then v[1] else 0.75))
	end
	if P.cover then
		local v = sample(c, "cover")
		if v then move.cover = about(P.cover.at * k, rx(v[1])) end
	end
	if P.slide then -- back fast and home a bit slower on every shot; locked back on an empty mag
		local v = sample(c, "slide")
		local t = st.kickT
		local kick = if t < 0.022 then t / 0.022 elseif t < 0.075 then 1 - (t - 0.022) / 0.053 else 0
		local s = if v then v[1] elseif empty or (c.reloading and c.clip == "reload_pistol_empty" and c.t < 1.04) then 1 else kick
		if s ~= 0 then move.slide = CFrame.new(0, 0, s * P.slide.travel * k) end
	end
	if P.hammer then
		local t = st.hamT
		local a: number
		if P.hammer.kind == "pistol" then
			local down = if empty then 0 elseif t < 0.02 then t / 0.02 elseif t < 0.06 then 1 - (t - 0.02) / 0.04 else 0
			a = -down * 0.75
		else
			a = if t < 0.05 then (t / 0.05) * 0.55 else math.max(0, 0.55 * (1 - (t - 0.05) / 0.05))
		end
		if a ~= 0 then move.hammer = about(P.hammer.at * k, rx(a)) end
	end
	if P.cylinder then -- a chamber a shot (eased), out on its crane and spun in the reload
		st.cylA += (st.cylTo - st.cylA) * math.min(1, dt * 24)
		local v = sample(c, "cyl")
		local th = if v then v[1] * 1.2 else 0
		local R = 0.034 * k
		local swing = CFrame.new(-R * math.sin(th), R * math.cos(th) - R, if v then v[1] * 0.004 * k else 0)
		move.cylinder = swing * about(P.cylinder.at * k, rz(-st.cylA - (if v then v[2] or 0 else 0)))
	end
	if P.hinge then -- Half a Shotgun: the barrels (and what rides on them) break down round the pin
		local v = sample(c, "hinge")
		local open = if v then v[1] else 0
		local hingeCF = about(P.hinge.at * k, rx(-open * P.hinge.open))
		local sh = sample(c, "shells")
		for _, node in P.hinge.nodes do
			local cf = hingeCF
			local i = if P.shells then table.find(P.shells, node) else nil
			if i and sh then
				local d = sh[i] or 0
				cf = hingeCF * CFrame.new(0, 0, d * k)
				hide[node] = d >= 0.15
			end
			if open ~= 0 or i then move[node] = cf end
		end
	end
	if P.hammers then -- one falls per barrel fired; the reload's last beat cocks them again
		local ck = sample(c, "cock")
		local fired = c.mag - c.ammo
		for i, h in P.hammers do
			local down = if i <= fired then (if ck then 1 - ck[1] else 1) else 0
			if down ~= 0 then move[h.node] = about(h.at * k, rx(-down * 0.75)) end
		end
	end
	if P.belt then -- a link per round left; the reload takes them off and lays a fresh belt
		local v = sample(c, "belt")
		local show = if v then (if v[1] > 0.5 then P.belt.n else 0) elseif c.reloading then 0 else math.min(P.belt.n, c.ammo)
		for i = 0, P.belt.n - 1 do hide[("belt_%02d"):format(i)] = i >= show end
	end
	if P.jar then -- the Marble Shotgun's jar: its balls show the ammo (fuller for longer), the reload pours them back
		local n = P.jar.n
		local full = math.clamp(c.ammo / math.max(1, c.mag), 0, 1)
		local frac = if full <= 0 then 0 else full ^ (P.jar.curve or 1)
		if c.reloading and c.clip == "reload_marbles" and P.jar.pour then
			local u = math.clamp((c.t - P.jar.pour[1]) / (P.jar.pour[2] - P.jar.pour[1]), 0, 1)
			frac += (1 - frac) * u
		end
		local show = math.clamp(math.floor(frac * n + 0.5), 0, n)
		if show < (st.jarShow or n) then st.jarBob = 1 end -- a shot took some: the rest settle with a small bob
		st.jarShow = show
		st.jarBob = math.max(0, (st.jarBob or 0) - dt * 5)
		local jb = st.jarBob or 0
		local bob = if jb > 0 then CFrame.new(0, -0.004 * k * math.sin(jb * math.pi), 0) else nil
		for i = 0, n - 1 do
			local node = ("marble_%02d"):format(i)
			hide[node] = i >= show
			if bob and i < show then move[node] = bob end
		end
	end
	if P.lid and c.reloading and c.clip == "reload_marbles" then -- flips open on its front hinge for the pour, snaps shut
		local o0, o1, s0, s1 = P.lid.times[1], P.lid.times[2], P.lid.times[3], P.lid.times[4]
		local t = c.t
		local open = if t < o0 then 0 elseif t < o1 then (function(u) return u * u * (3 - 2 * u) end)((t - o0) / (o1 - o0))
			elseif t < s0 then 1 elseif t < s1 then 1 - ((t - s0) / (s1 - s0)) ^ 2 else 0
		if open ~= 0 then move.lid = about(P.lid.at * k, rx(open * P.lid.open)) end
	end
	if P.crank and c.reloading and c.clip == "reload_marbles" then -- one full turn as the lid shuts (no jump at the end)
		local u = math.clamp((c.t - P.crank.times[1]) / (P.crank.times[2] - P.crank.times[1]), 0, 1)
		if u > 0 and u < 1 then move.crank = about(P.crank.at * k, rx(-u * u * (3 - 2 * u) * 2 * math.pi)) end
	end
	-- (weapons batch A) the Minigun's barrels turn round the gun's own axis, 40 rad/s at full spin (web weapons.js 1721).
	-- yours from GunParts.mySpin; someone else's eases up and down from their Spin attribute
	if P.barrels then
		local owner = st.owner
		local mine = owner == nil or owner == game:GetService("Players").LocalPlayer
		local want = if mine then GunParts.mySpin elseif owner and owner:GetAttribute("Spin") == true then 1 else 0
		local v = st.spinV or 0
		v = if mine then want elseif want > v then math.min(want, v + dt / 0.6) else math.max(want, v - dt / 0.9)
		st.spinV = v
		st.barA = ((st.barA or 0) + v * dt * 40) % (math.pi * 2)
		if v > 0 or (st.barA or 0) ~= 0 then move.barrels = about(P.barrels.at * k, rz(st.barA :: number)) end
	end
	-- the Water Pistol's tank (web secondaries.js 672): the water inside drains with the ammo and fills on the reload
	if P.water then
		local list = st.nodes.water
		if list then
			local full = if c.reloading then 1 else math.clamp(c.ammo / math.max(1, c.mag), 0, 1)
			local shown = st.waterShow or full
			shown += (full - shown) * math.min(1, dt * 10)
			st.waterShow = shown
			local sizes = st.waterSize or {}
			st.waterSize = sizes
			local f = math.max(0.04, shown)
			for _, pc in list do
				local rest = sizes[pc.part] or pc.part.Size
				sizes[pc.part] = rest
				local want = Vector3.new(rest.X, rest.Y * f, rest.Z)
				if (pc.part.Size - want).Magnitude > 1e-4 then pc.part.Size = want end
				move.water = CFrame.new(0, -(1 - f) * rest.Y / 2, 0)
			end
		end
	end
	-- (weapons batch C) the round sitting in the muzzle (the rubber chicken's head, the tennis ball in the bore) is gone
	-- from the shot till `back` s later, when the next one is in (parts.refill = { node, back })
	if P.refill and os.clock() - (st.shotT or -math.huge) < P.refill.back then hide[P.refill.node] = true end
	-- (the Scythe) a form switch just now: the moving pieces come across from where they sat in the other form
	if not st.owner and not st.ownerSeen then
		local m = st.root.Parent
		if m and m.Parent then st.ownerSeen = true; st.owner = game:GetService("Players"):GetPlayerFromCharacter(m.Parent) end
	end
	if st.form then
		local owner = st.owner
		local e: number
		if owner and owner ~= game:GetService("Players").LocalPlayer then
			local ft = owner:GetAttribute("FormT")
			e = if type(ft) == "number" then (workspace:GetServerTimeNow() - ft) / (st.formTime :: number) else 1
		else
			e = (os.clock() - GunParts.myFormT) / (st.formTime :: number)
		end
		if e < 1 then
			e = math.max(0, e)
			local s = 1 - e * e * (3 - 2 * e)
			-- (about the node's root, not the model's origin: lerped from the origin the halfway blade swings 0.6 m out)
			for node, o in st.form :: { [string]: { cf: CFrame, at: Vector3 } } do
				move[node] = CFrame.new(o.at:Lerp(o.cf * o.at, s)) * CFrame.identity:Lerp(o.cf.Rotation, s) * CFrame.new(-o.at)
			end
		end
	end
	-- (27 Nov 2026) the balisong: the opening flip on the draw, open and locked for every swing and stab, a few chained
	-- flips and fans after a while doing nothing (there is no inspect key). Keyed angles [t, safe, bite, latch]: safe =
	-- the blade's turn about the safe pin (0 open, pi folded into the safe handle), bite = the bite handle's turn
	-- against the blade (0 open, pi closed over the edge), latch 0 locked across the butts, BAL_FREE trailing. Every
	-- pose is clear of every other piece (scratch bal_pose.py checked both sequences every 10 ms: no overlaps)
	if P.balisong then
		local Bp = P.balisong
		local clip = c.clip
		if clip == "draw_knife" or clip == "fl_butterfly_draw" then -- (4 Dec: the draw's hand clip carries the same flip)
			-- (held folded for the draw's first 0.18 s, while the knife comes up into view: the first Play test showed the
			-- flip spent rising from below the screen)
			if not st.balDraw then st.balDraw = true; st.balSeq, st.balT = BAL_OPEN, -0.10 end -- (round 2: 0.10)
		else
			st.balDraw = false
			-- (a swing or a stab: open and locked at once. 4 Dec: not the flips' own hand clips, Flourish fl_*)
			if clip and string.sub(clip, 1, 3) ~= "fl_" then st.balSeq = nil; st.balIdle = 0 end
		end
		if not clip then st.balIdle = (st.balIdle or 0) + dt end
		if not st.balSeq and (st.balIdle or 0) > BAL_IDLE then
			-- (4 Dec, round 2: a short fan when idle, its own hand clip (Flourish fan); the long inspect only on I)
			local F = (st.parts :: any).flourish
			local fan = F and F.fan
			st.balSeq, st.balT, st.balIdle = (if fan then BAL_KILL else BAL_INSPECT), 0, -3 * math.random()
			local mv = fan or (F and F.inspect)
			if mv and mv.clip then st.flClipReq = mv.clip end
		end
		local s, b, l = 0, 0, 0
		local seq = st.balSeq
		if seq then
			st.balT = (st.balT or 0) + dt
			s, b, l = balAt(seq, st.balT :: number)
			if (st.balT :: number) >= seq[#seq][1] then st.balSeq = nil end
		end
		local mb = about(Bp.safe * k, rx(s))
		local mi = mb * about(Bp.bite * k, rx(b))
		move.blade, move.bite, move.latch = mb, mi, mi * about(Bp.latch * k, rx(l))
	end
	-- the whole gun round the hand (the lever's spin-cock, the Revolver's twirl): every piece, never the hands
	local tw = sample(c, "twirl")
	local twirl: CFrame? = if tw and P.twirl and tw[1] ~= 0 then about(P.twirl.at * k, rx(tw[1])) else nil
	-- (3 Dec 2026) a skin's flourish: the whole weapon about its pivot
	local flr: CFrame? = if P.flourish then flStep(st, P.flourish, dt, c) else nil

	for _, p in st.all do
		local cf = move[p.node]
		local want = if cf then cf * p.rest else p.rest
		if twirl then want = twirl * want end
		if flr then want = flr * want end
		if p.last ~= want then p.weld.C0 = want; p.last = want end
		local h = hide[p.node] == true
		if h ~= p.hidden then p.hidden = h; p.part:SetAttribute("Hide", if h then true else nil) end
	end

	-- heat: cools once you've let go for a moment; the barrel piece shows it
	if w.heatUp then
		if c.now - c.firedT > 0.25 then st.heat = math.max(0, st.heat - (w.heatDown or 0.4) * dt) end
		local hp = st.heatPiece
		if hp then
			local flick = if c.now - c.firedT < 0.12 then math.random() * 0.05 else 0
			local h = math.min(1, st.heat + flick)
			if math.abs(h - st.heatShown) > 0.004 then
				st.heatShown = h
				hp.Color = heatColor(h)
				hp.Material = if h > 0.2 then Enum.Material.Neon else Enum.Material.Metal
			end
		end
	end
end

return GunParts
