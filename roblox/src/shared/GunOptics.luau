--!strict
-- SWAPPABLE SIGHTS (owner-approved 12 Dec 2026; guns-remodel). A SIGHT pick per gun, like Rainbow Six attachments but
-- a personal look only: an optic on the gun (and its mount), the gun's own sights hidden, and the aim framed through the
-- optic's window. Every sight keeps that gun's iron zoom, aim speed and spread (those are Weapons rows; only Holds-style
-- framing changes here). Unlocked by weapon mastery, never sold. Spec: side-session-notes .../sights-swap-12dec/SPEC.md
--
-- the models are kit models (guns-exporter, MIX look) in ReplicatedStorage.JankfireWeapons: w_optic_reddot,
-- w_optic_holo, w_optic_minidot (the pistol's slide dot) and w_mount_<gun> (built in the gun's own frame). until they
-- are in the place, fit() does nothing and every gun reads as iron.
--
-- used by: Loadout (server: op "sight", attribute Sights, save "sights"), Viewmodel (first person: fit + the aimed
-- framing), ThirdPerson (others see it), GunHats (a hat stands on the optic), LoadoutUI (the SIGHT strip: list /
-- unlocked / worn / fit)
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local GunOptics = {}

export type Sight = { id: string, name: string, level: number }
-- in order; level = the weapon mastery level that unlocks it with that gun (0 = always yours)
GunOptics.SIGHTS = {
	{ id = "iron", name = "Iron", level = 0 },
	{ id = "reddot", name = "Red Dot", level = 3 },
	{ id = "holo", name = "Holo", level = 7 },
} :: { Sight }
GunOptics.byId = {} :: { [string]: Sight }
for _, s in GunOptics.SIGHTS do GunOptics.byId[s.id] = s end

-- the optic models (guns-exporter's gun_optics.py, built at real size): their template, and where their eye sits (file
-- metres from the model's origin, the middle of the clamp's foot on the rail top): axis = the optic axis's height,
-- lens = the eye-side lens's z (the reticle is drawn on it), win = the window's inner width, top = where a hat stands
-- on it (nil: too small, the hat stays on the gun). a seat's scale s grows all of it
type Optic = { tmpl: string, axis: number, lens: number, win: number, top: Vector3?, ring: boolean? }
GunOptics.OPTICS = {
	reddot = { tmpl = "w_optic_reddot", axis = 0.0265, lens = 0.0305, win = 0.023, top = Vector3.new(0, 0.0545, 0) },
	holo = { tmpl = "w_optic_holo", axis = 0.030, lens = 0.013, win = 0.030, top = Vector3.new(0, 0.0455, 0.0015), ring = true },
	minidot = { tmpl = "w_optic_minidot", axis = 0.018, lens = -0.011, win = 0.018 },
} :: { [string]: Optic }

-- per gun, per sight: model = which optic (default: the sight's own id), seat = the optic's foot in the gun's frame
-- (file metres), s = the optic's scale on this gun (the gun models are bigger than life: about 1.2 to 1.4), aimZ = the aimed view's eye distance (Holds ads.aimZ, tuned so the cover matches the iron's),
-- carrier = the node the optic rides (the pistol's slide), hat = a hat's seat while this optic is on (nil: on the
-- optic's top; false: the gun's own seat)
-- per gun: mount = its mount model, hide = the nodes ("rsight") or node slots ("slide__rsight") hidden while an optic is
-- on (the irons), skins = the skins that
-- differ: false = that skin stays iron (its body has no place for the mount), a Vector3 = the optic and mount moved by
-- that much (file metres) on that skin. any other skin wears it as the base gun does. skinHide = whole nodes hidden on a
-- skin as well (a skin's own sights come in other slots than the base gun's: the AR skins' sight__cdark, sight__gold)
type Row = { model: string?, seat: Vector3?, s: number?, aimZ: number?, carrier: string?, hat: (Vector3 | boolean)?, low: number? }
type Gun = { mount: string?, hide: { string }, skinHide: { string }?, skins: { [string]: Vector3 | boolean }?, sights: { [string]: Row } }
-- (12 Dec skin audit, rays in Edit: the skins' tops under the optic stand higher than the base guns' — they were built on
-- the older bodies — so the stack lifts by the difference to sit on them; false where the skin's own body fills the
-- window: the bullpup's own scope, the infernal and seraph crowns, horns and handles)
local function lift(y: number): Vector3
	return Vector3.new(0, y, 0)
end
-- (12 Dec 2026: guns-exporter's mounts, gun_mounts.py b30d3f88; seats, scales, carriers, hide lists and the starting
-- aimZ from its README: each aimZ keeps the aimed view's cover near the irons'. low = the eye that much lower in the
-- window (metres): the 870's and AA-12's far ends showed as a hump at the holo window's bottom edge). hats: on the optic's
-- top where the gun's own seat would sit under the optic (smg, ar, lmg, autoshot); hat = false where that seat stays
-- clear of it (the 870's on the tube, the Vector's ahead of the riser); the pistol's dot is too small to wear one)
GunOptics.GUNS = {
	smg = { mount = "w_mount_smg", hide = { "sight__metal", "fsight__metal" }, skins = {
		smg_beta = lift(0.006), smg_duckling = lift(0.007), smg_ducky_tripo = lift(0.008), smg_label = lift(0.004),
		smg_pumpkin = lift(0.006), smg_uzi = lift(0.005),
		-- (its mount 24 mm further back as well: between its back rope and the stock, over its own rear sight)
		smg_evergreen = Vector3.new(0, 0.0055, 0.024),
	}, sights = {
		reddot = { seat = Vector3.new(0, 0.0545, 0.03), s = 1.2, aimZ = -0.107, carrier = "body" },
		holo = { seat = Vector3.new(0, 0.0545, 0.03), s = 1.2, aimZ = -0.096, carrier = "body" },
	} },
	ar = { mount = "w_mount_ar", hide = { "sight__metal", "fsight__metal" }, skinHide = { "sight", "fsight" }, skins = {
		ar_bullpup = false, ar_infernal = false, ar_seraph = false,
		ar_beta = lift(0.038), ar_classic = lift(0.024), ar_cute_a = lift(0.039), ar_cute_b = lift(0.039),
		ar_cute_c = lift(0.039), ar_cute_d = lift(0.039), ar_duckling = lift(0.022), ar_keytar = lift(0.028),
		ar_lacquer = lift(0.025), ar_seraph_tripo = lift(0.067),
	}, sights = {
		reddot = { seat = Vector3.new(0, 0.086, -0.03), s = 1.35, aimZ = -0.015, carrier = "body" },
		holo = { seat = Vector3.new(0, 0.086, -0.03), s = 1.35, aimZ = -0.0115, carrier = "body" },
	} },
	pistol = { hide = { "slide__fsight", "slide__rsight", "slide__dot", "slide__rdot", "slide__plate" }, skins = {
		-- (12 Dec, precise collision rays: every slide top flat; infernal's horns fill the window; seraph's +31 mm
		-- waits for a look)
		pistol_infernal = false, pistol_seraph = false,
		pistol_beta = lift(0.0107), pistol_calc = lift(0.0105), pistol_classic = lift(0.0105), pistol_cute_a = lift(0.0107),
		pistol_cute_b = lift(0.0107), pistol_cute_c = lift(0.0172), pistol_cute_d = lift(0.0172), pistol_duckling = lift(0.0133),
		pistol_ducky_tripo = lift(0.017), pistol_candycane = lift(0.012),
	}, sights = {
		reddot = { model = "minidot", seat = Vector3.new(0, 0.0412, -0.001), s = 1.4, aimZ = -0.028, carrier = "slide" },
	} },
	shotgun = { mount = "w_mount_shotgun", hide = { "sight__metal", "fsight__plate", "fsight__insert" }, skins = {
		shotgun_bone = lift(0.011), shotgun_classic = lift(0.012), shotgun_umbrella = lift(0.012),
	}, sights = {
		reddot = { seat = Vector3.new(0, 0.0705, -0.06), s = 1.15, aimZ = -0.102, carrier = "body", hat = false },
		holo = { seat = Vector3.new(0, 0.0705, -0.065), s = 1.15, aimZ = -0.091, carrier = "body", low = 0.003, hat = false },
	} },
	burst = { mount = "w_mount_burst", hide = { "sight__dark", "fsight__dark" }, skinHide = { "sight", "fsight" }, skins = {
		burst_seraph = false, burst_ticket = false,
		burst_beta = lift(0.031), burst_classic = lift(0.026), burst_infernal = lift(0.031),
	}, sights = {
		reddot = { seat = Vector3.new(0, 0.118, 0.02), s = 1.35, aimZ = -0.047, carrier = "rail", hat = false },
		holo = { seat = Vector3.new(0, 0.118, 0.02), s = 1.35, aimZ = -0.047, carrier = "rail", hat = false },
	} },
	lmg = { mount = "w_mount_lmg", hide = { "sight__dark" }, skins = { lmg_beta = lift(0.003), lmg_ducky = lift(0.003) }, sights = {
		reddot = { seat = Vector3.new(0, 0.1052, -0.035), s = 1.35, aimZ = -0.103, carrier = "cover" },
		holo = { seat = Vector3.new(0, 0.1052, -0.03), s = 1.35, aimZ = -0.100, carrier = "cover" },
	} },
	autoshot = { mount = "w_mount_autoshot", hide = { "sight__dark" }, skins = { autoshot_trimmer = false }, sights = {
		reddot = { seat = Vector3.new(0, 0.0776, 0.045), s = 1.25, aimZ = -0.102, carrier = "deck" },
		holo = { seat = Vector3.new(0, 0.0776, 0.05), s = 1.25, aimZ = -0.091, carrier = "deck", low = 0.004 },
	} },
} :: { [string]: Gun }

-- ------------------------------------------------------------------ the catalog (the loadout's SIGHT strip)
-- true when the gun has a SIGHT slot
function GunOptics.has(wid: string): boolean
	return GunOptics.GUNS[wid] ~= nil
end
-- the sights a gun offers, in order (iron first), or nil: no slot
function GunOptics.list(wid: string): { Sight }?
	local g = GunOptics.GUNS[wid]
	if not g then return nil end
	local out = {}
	for _, s in GunOptics.SIGHTS do
		if s.id == "iron" or g.sights[s.id] then table.insert(out, table.clone(s)) end
	end
	return out
end
-- a real choice for that gun ("iron" always is, on a gun with a slot)
function GunOptics.valid(wid: string, id: unknown): boolean
	local g = GunOptics.GUNS[wid]
	if not g or type(id) ~= "string" then return false end
	return id == "iron" or g.sights[id] ~= nil
end
-- unlocked at this mastery level
function GunOptics.unlocked(wid: string, id: string, level: number?): boolean
	if not GunOptics.valid(wid, id) then return false end
	return (level or 1) >= GunOptics.byId[id].level
end
-- a player may wear it: their mastery with that gun (the Mastery attribute: XP), or everything open (UnlockAll: the
-- owner and Studio tests)
function GunOptics.owns(p: Player, wid: string, id: string): boolean
	if not GunOptics.valid(wid, id) then return false end
	if id == "iron" or p:GetAttribute("UnlockAll") == true then return true end
	local Shared = ReplicatedStorage:FindFirstChild("Jankfire")
	local mm = Shared and Shared:FindFirstChild("Mastery")
	if not (mm and mm:IsA("ModuleScript")) then return false end
	local ok, M = pcall(require, mm)
	if not ok or type(M) ~= "table" then return false end
	-- (the Scythe's rifle form counts as the Scythe: no slot on either, so nothing to map here)
	return GunOptics.unlocked(wid, id, (M :: any).levelOf((M :: any).xpOf(p, wid)))
end

-- the sight a player wears on a gun (their Sights attribute, "ar=reddot;smg=holo"; the server only publishes what they
-- may wear), or "iron". skin = the skin they hold it in: a skin that can't wear optics reads as iron
function GunOptics.worn(p: Player?, wid: string, skin: string?): string
	if not p or not GunOptics.GUNS[wid] then return "iron" end
	local s = p:GetAttribute("Sights")
	if type(s) ~= "string" then return "iron" end
	for w, id in string.gmatch(s, "([%w_]+)=([%w_]+)") do
		if w == wid then return if GunOptics.fits(wid, id, skin) then id else "iron" end
	end
	return "iron"
end

-- the gun's row for that sight, if it can be worn in that skin, and the skin's shift (file metres)
local function rowOf(wid: string, id: string?, skin: string?): (Row?, Gun?, Vector3)
	local g = GunOptics.GUNS[wid]
	if not g or not id or id == "iron" then return nil, nil, Vector3.zero end
	local r = g.sights[id]
	if not r or not r.seat then return nil, nil, Vector3.zero end
	local sk = if type(skin) == "string" and g.skins then g.skins[skin] else nil
	if sk == false then return nil, nil, Vector3.zero end
	return r, g, if typeof(sk) == "Vector3" then sk else Vector3.zero
end
-- the optic can go on (its seat is known and the skin takes it)
function GunOptics.fits(wid: string, id: string, skin: string?): boolean
	local r = rowOf(wid, id, skin)
	if not r then return false end
	local o = GunOptics.OPTICS[r.model or id]
	local lib = ReplicatedStorage:FindFirstChild("JankfireWeapons")
	return o ~= nil and lib ~= nil and lib:FindFirstChild(o.tmpl) ~= nil
end

-- ------------------------------------------------------------------ the aimed view
-- the framing while aiming through the optic, in the shape of a Holds ads row (Viewmodel adsOf layers it over the gun's
-- and the skin's rows): aimZ and sight (the eye-side lens's middle, file metres). nil: the iron's framing
function GunOptics.ads(wid: string, id: string?, skin: string?): { aimZ: number?, sight: Vector3 }?
	local r, _, shift = rowOf(wid, id, skin)
	if not r or not r.seat or not id then return nil end
	local o = GunOptics.OPTICS[r.model or id]
	if not o then return nil end
	local sc = r.s or 1
	return { aimZ = r.aimZ, sight = r.seat + shift + Vector3.new(0, o.axis, o.lens) * sc - Vector3.new(0, r.low or 0, 0) }
end

-- ------------------------------------------------------------------ on a gun model
-- the reticle, drawn on the eye-side face of the lens: a red dot (and the holo's ring round it). a thin dark edge so it
-- reads on bright walls, full brightness so it reads on dark ones. sizes in metres on the lens (kk = studs per metre)
local DOT = Color3.fromRGB(255, 52, 40)
local EDGE = Color3.fromRGB(70, 8, 6)
GunOptics.RETICLE = { dot = 0.0011, ring = 0.0095, ringW = 0.0006, edge = 0.00025 } -- (metres)
-- dy = the reticle's drop on the lens (file metres): with the eye lowered in the window (a row's low), the reticle
-- drops as much, so the line from the eye through it stays on the bore and it still sits on the screen's middle
local function reticle(lens: BasePart, o: Optic, kk: number, dy: number)
	local R = GunOptics.RETICLE
	local wM, hM = lens.Size.X / kk, lens.Size.Y / kk -- (the lens piece, metres)
	local PX = 512
	local px = PX / math.max(wM, 1e-4) -- (canvas pixels a metre)
	local g = Instance.new("SurfaceGui")
	g.Name = "Reticle"
	g.Face = Enum.NormalId.Back -- (+z: toward the eye)
	g.LightInfluence = 0
	g.Brightness = 2.5
	g.SizingMode = Enum.SurfaceGuiSizingMode.FixedSize
	g.CanvasSize = Vector2.new(PX, math.max(8, math.floor(hM * px + 0.5)))
	g.ClipsDescendants = true
	g.AlwaysOnTop = false
	g.ResetOnSpawn = false
	local function round(f: GuiObject, d: number)
		f.AnchorPoint = Vector2.new(0.5, 0.5)
		f.Position = UDim2.new(0.5, 0, 0.5, dy * px)
		f.Size = UDim2.fromOffset(d * px, d * px)
		f.BorderSizePixel = 0
		local c = Instance.new("UICorner"); c.CornerRadius = UDim.new(0.5, 0); c.Parent = f
	end
	local function stroke(f: GuiObject, col: Color3, w: number, tr: number)
		local st = Instance.new("UIStroke"); st.Color = col; st.Thickness = math.max(1, w * px); st.Transparency = tr
		st.ApplyStrokeMode = Enum.ApplyStrokeMode.Border; st.Parent = f
	end
	local dot = Instance.new("Frame")
	dot.Name = "Dot"; dot.BackgroundColor3 = DOT; dot.BackgroundTransparency = 0
	round(dot, R.dot); stroke(dot, EDGE, R.edge, 0.45)
	dot.Parent = g
	if o.ring then
		local ring = Instance.new("Frame")
		ring.Name = "Ring"; ring.BackgroundTransparency = 1
		round(ring, R.ring); stroke(ring, DOT, R.ringW, 0)
		ring.Parent = g
		local edge = Instance.new("Frame") -- (one UIStroke an object: the ring's dark edge is a ring of its own, just outside)
		edge.Name = "RingEdge"; edge.BackgroundTransparency = 1
		round(edge, R.ring + R.ringW + R.edge); stroke(edge, EDGE, R.edge, 0.45)
		edge.Parent = g
	end
	g.Parent = lens
end

-- fit the sight onto a gun model from WeaponModels.build (k = its studs per metre; skin = what Skin it was built in,
-- read off the model when nil). iron, a bad id, a skin that can't take it, or models not in the place yet: nothing
-- changes. any old optic goes. call it after GunParts.attach and before GunHats.attach (a hat may stand on it).
-- returns the optic Model ("GunOptic", a child of the gun) or nil
local fitKit: any = nil
function GunOptics.fit(m: Model, wid: string, id: string?, k: number?): Model?
	local old = m:FindFirstChild("GunOptic")
	if old then old:Destroy() end
	m:SetAttribute("Optic", nil)
	local skin = m:GetAttribute("Skin")
	local r, g, shift = rowOf(wid, id, if type(skin) == "string" then skin else nil)
	local root = m.PrimaryPart
	if not r or not g or not id or not root or not r.seat then return nil end
	local kk = k or m:GetAttribute("K")
	if type(kk) ~= "number" then return nil end
	local o = GunOptics.OPTICS[r.model or id]
	local lib = ReplicatedStorage:FindFirstChild("JankfireWeapons")
	local ot = o and lib and lib:FindFirstChild(o.tmpl)
	if not o or not ot or not ot:IsA("Model") then return nil end
	if not fitKit then
		local Shared = ReplicatedStorage:FindFirstChild("Jankfire")
		local wm = Shared and Shared:FindFirstChild("WeaponModels")
		local ok, WM = pcall(require, wm :: any)
		fitKit = if ok and type(WM) == "table" then (WM :: any).fitKit else nil
		if not fitKit then return nil end
	end
	-- the carrier: the node it rides (the pistol's slide), else the root
	local carrier: BasePart = root
	if r.carrier then
		for _, c in m:GetChildren() do
			if c:IsA("BasePart") and string.match(string.lower(c.Name), "^(.-)_wz") == r.carrier then carrier = c; break end
		end
	end
	local opt = Instance.new("Model")
	opt.Name = "GunOptic"
	-- each kit model on its own hidden anchor, welded to the carrier: the mount in the gun's own frame, the optic at its seat
	local sc = r.s or 1
	local function place(tmpl: Model, at: CFrame, name: string, kf: number)
		local a = Instance.new("Part")
		a.Name = name; a.Size = Vector3.one * 0.02; a.Transparency = 1
		a.Anchored = false; a.CanCollide = false; a.CanQuery = false; a.CanTouch = false; a.Massless = true; a.CastShadow = false
		a.CFrame = at
		a.Parent = opt
		local w = Instance.new("WeldConstraint"); w.Part0 = carrier; w.Part1 = a; w.Parent = a
		fitKit(tmpl, a, kf, opt)
	end
	local mt = g.mount and lib:FindFirstChild(g.mount)
	if mt and mt:IsA("Model") then place(mt, root.CFrame * CFrame.new(shift * kk), "MountRoot", kk) end
	place(ot, root.CFrame * CFrame.new((r.seat + shift) * kk), "OpticRoot", kk * sc)
	for _, d in opt:GetDescendants() do
		if not d:IsA("BasePart") then continue end
		d.CastShadow = false
		d:SetAttribute("NoWrap", true); d:SetAttribute("WrapTr", 1) -- (a wrap never paints the optic: its glass, its reticle)
		local sl = d:GetAttribute("WrapSlot")
		if sl == "lens" or sl == "glass" then
			-- the window (lens: the eye-side pane the reticle is on; glass: the front pane): clear with a faint tint (never
			-- Glass: Roblox hides what's behind a glass part's see-through)
			d.Material = Enum.Material.SmoothPlastic
			-- (12 Dec Play pass: 0.9 / 0.86 left a pale haze over dark walls through the two panes)
			d.Color = if sl == "lens" then Color3.fromRGB(214, 230, 226) else Color3.fromRGB(180, 204, 210)
			d.Transparency = if sl == "lens" then 0.95 else 0.94
			d.Reflectance = 0
			if sl == "lens" then reticle(d, o, kk * sc, (r.low or 0) / sc) end
		end
	end
	-- the gun's own sights out of the way (Transparency: GunParts and the hand code drive Hide and LTM every frame)
	local sh = if type(skin) == "string" then g.skinHide else nil
	for _, c in m:GetDescendants() do
		if c:IsA("BasePart") and not c:IsDescendantOf(opt) then
			-- (a hide entry names a node, "rsight", or one slot of a node, "slide__rsight"; on a skin, skinHide's whole nodes too)
			local nd, sl = c:GetAttribute("WrapNode"), c:GetAttribute("WrapSlot")
			if type(nd) == "string" and (table.find(g.hide, nd) or (type(sl) == "string" and table.find(g.hide, nd .. "__" .. sl))
				or (sh and table.find(sh, nd))) then
				c.Transparency = 1
			end
		end
	end
	-- a hat's seat while it's on: the optic's top (or the row's own), in the gun's frame
	if r.hat ~= false then
		local h = if typeof(r.hat) == "Vector3" then r.hat + shift elseif o.top then r.seat + shift + o.top * sc else nil
		if h then opt:SetAttribute("HatAt", h) end
	end
	opt.PrimaryPart = opt:FindFirstChild("OpticRoot") :: BasePart
	opt.Parent = m
	m:SetAttribute("Optic", id)
	return opt
end

return GunOptics
