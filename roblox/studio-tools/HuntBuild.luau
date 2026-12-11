--!strict
-- HuntBuild (26 Nov 2026): the edit-time builder of HOLDOUT's lobby, THE HOUSE (roblox/docs/HUNT.md). WebArena builds
-- the house's look and hit boxes from ServerStorage.PolishBackup.HuntHouseLayout (W.import + W.build, like any arena);
-- this adds what an arena doesn't have, all baked into workspace.Map.HuntHouse.Hunt so the running game (and later the
-- house's own place) needs nothing from PolishBackup:
--   Doors       a Model per door: an anchored Hinge (its PrimaryPart, the closed frame), the leaf's meshes and an
--               invisible collision Leaf welded to it (server/HuntProps swings it); attributes Kind, Width, Slide
--   Rollup      the garage's roll-up door (Closed / Open CFrame attributes) and its Buttons
--   Switches    a plate per room light switch (Room); the Light markers get Room too
--   Props       TV screens (Room), taps (an attachment each), the fridge's door, toilets, the basketball
--   Tables      the store tables' prompt parts (Shop = the ShopOpen value, Label)
--   Seats       HubSeat-tagged cushion tops (server/HubSeats gives them Sit prompts)
--   Bouncy      the trampoline's mat and the beds' tops (attribute Trampoline = power; HuntMoves.client bounces you)
--   Spawns      where you appear (facing their LookVector); Exit, the porch's BACK TO HUB; Board, the round board
--   Zone        the lot's box (the server's "in the house" test)
-- and a look zone in Map.Hub.LookZones (HubLife gives anyone inside it HubLook's "hunt_house").
--   local B = require(game.ServerStorage.PolishBackup.HuntBuild:Clone())
--   print(B.build())       -- after W.import("HuntHouse", id) and W.build("HuntHouse")
--   print(B.check())       -- counts, and whatever is missing
local ServerStorage = game:GetService("ServerStorage")
local CollectionService = game:GetService("CollectionService")

local B = {}
B.NAME = "HuntHouse"

local V3, CF = Vector3.new, CFrame.new
local hex = Color3.fromHex

local function layout(): any
	local src = ServerStorage.PolishBackup:FindFirstChild(B.NAME .. "Layout")
	assert(src, "no ServerStorage.PolishBackup." .. B.NAME .. "Layout")
	local m = src:Clone()
	local L = require(m) :: any
	m:Destroy()
	return L
end
local function folder(parent: Instance, name: string): Folder
	local f = Instance.new("Folder"); f.Name = name; f.Parent = parent
	return f
end
local function part(parent: Instance, name: string, cf: CFrame, size: Vector3, solid: boolean?): Part
	local p = Instance.new("Part")
	p.Name = name; p.Anchored = true; p.CanCollide = solid == true; p.CanQuery = solid == true; p.CanTouch = false
	p.CastShadow = false; p.Transparency = 1; p.Size = size; p.CFrame = cf
	p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end
-- a quarter-turn frame, as the layout's furniture uses (turn 0 faces +z): CFrame.Angles(0, turn * 90 deg, 0)
local function turnCF(x: number, y: number, z: number, turn: number, O: Vector3): CFrame
	return CF(O + V3(x, y, z)) * CFrame.Angles(0, turn * math.pi / 2, 0)
end

-- the templates (the kit's hx_* models, imported into ServerStorage.JankfireMeshes by W.import): kept in
-- ServerStorage.HuntTemplates; the built Shell's copies go
local function templates(root: Instance): Folder
	local t = ServerStorage:FindFirstChild("HuntTemplates") :: Folder?
	if t then t:Destroy() end
	local tf = Instance.new("Folder"); tf.Name = "HuntTemplates"; tf.Parent = ServerStorage
	local lib = ServerStorage:FindFirstChild("JankfireMeshes")
	for _, m in (if lib then lib:GetChildren() else {}) do
		-- (3 Dec: THE BIG HOUSE shares THE HOUSE's doors and props3 parts and adds its hide pieces' parts)
		local kit = m:GetAttribute("Kit")
		if (kit == "hunthouse" or kit == "hunthouse2") and string.sub(m.Name, 1, 3) == "hx_" and not tf:FindFirstChild(m.Name) then m:Clone().Parent = tf end
	end
	local shell = root:FindFirstChild("Shell")
	if shell then for _, m in shell:GetChildren() do if string.sub(m.Name, 1, 3) == "hx_" then m:Destroy() end end end
	return tf
end
-- the template's meshes, placed by `at` (their kit frame's origin = the template's own origin), welded to `to`; fit =
-- (w, h): stretched to fill that opening (29 Nov, the owner: "the door is too small for the frame"), a hair inside it
local function hang(tf: Folder, name: string, at: CFrame, into: Instance, to: BasePart, fit: Vector2?): number
	local tpl = tf:FindFirstChild(name)
	if not tpl then return 0 end
	local sx, sy = 1, 1
	if fit then
		local x1, y1 = 0, 0
		for _, d in tpl:GetDescendants() do
			if d:IsA("BasePart") then
				x1 = math.max(x1, d.Position.X + d.Size.X / 2); y1 = math.max(y1, d.Position.Y + d.Size.Y / 2)
			end
		end
		if x1 > 0.5 then sx = (fit.X - 0.04) / x1 end
		if y1 > 0.5 then sy = (fit.Y - 0.03) / y1 end
		-- (3 Dec, the owner: never squash a piece on one axis) one scale for both, the smaller: a leaf that's a touch
		-- narrow or short for its opening keeps its proportions and leaves the gap to the frame
		local k = math.min(sx, sy)
		sx, sy = k, k
	end
	local n = 0
	for _, d in tpl:GetDescendants() do
		if d:IsA("BasePart") then
			local c = d:Clone()
			if sx ~= 1 or sy ~= 1 then
				c.Size = Vector3.new(d.Size.X * sx, d.Size.Y * sy, d.Size.Z)
				c.CFrame = at * (CFrame.new(d.Position.X * sx, d.Position.Y * sy, d.Position.Z) * d.CFrame.Rotation)
			else
				c.CFrame = at * d.CFrame
			end
			c.Anchored = false; c.CanCollide = false; c.CanQuery = false; c.CanTouch = false; c.Massless = true
			c.Parent = into
			local w = Instance.new("WeldConstraint"); w.Part0 = to; w.Part1 = c; w.Parent = c
			n += 1
		end
	end
	return n
end

local TEMPLATE = { int = "hx_doorint", front = "hx_doorfront", back = "hx_doorback", gate = "hx_gate", slide = "hx_slide" }

local function doors(H: any, O: Vector3, tf: Folder, into: Folder): number
	local n = 0
	for _, d in H.doors do
		local w = d.a1 - d.a0
		local h = d.y1 - d.y0
		-- (the sliding glass door's moving half is always the a0 half: the kit's fixed glass fills the a1 half)
		local fromA0 = d.hinge == "a0" or d.kind == "slide"
		local hingeA = if fromA0 then d.a0 else d.a1
		local pos = if d.axis == "x" then V3(hingeA, d.y0, d.line) else V3(d.line, d.y0, hingeA)
		-- the leaf runs from its hinge along local +x: toward a1 from a0's hinge, or back toward a0 from a1's
		local yaw: number
		if d.axis == "x" then yaw = if fromA0 then 0 else math.pi
		else yaw = if fromA0 then -math.pi / 2 else math.pi / 2 end
		local at = CF(O + pos) * CFrame.Angles(0, yaw, 0)
		local m = Instance.new("Model")
		m.Name = "Door_" .. d.id
		local hinge = part(m, "Hinge", at, V3(0.4, 0.4, 0.4))
		m.PrimaryPart = hinge
		local leafW = if d.kind == "slide" then w / 2 else w
		local leaf = part(m, "Leaf", at * CF(leafW / 2, h / 2, 0), V3(leafW - 0.1, h - 0.05, 0.4), true)
		leaf.Anchored = false; leaf.Massless = true
		leaf:SetAttribute("Mat", "wood")
		local lw = Instance.new("WeldConstraint"); lw.Part0 = hinge; lw.Part1 = leaf; lw.Parent = leaf
		local tname = TEMPLATE[d.kind] or "hx_doorint"
		-- (29 Nov, props3: the half-glazed back door drawn to its opening, 6 or 7 wide)
		-- (3 Dec, the vehicles session: "hx_doorback6" read as hx_doorback + index 6 and merged three leaves into one
		-- template; the names no longer end in a digit)
		if d.kind == "back" and tf:FindFirstChild("hx_doorbackSix") then tname = if w >= 6.9 then "hx_doorbackSeven" else "hx_doorbackSix" end
		-- (29 Nov, the owner: "sliding door isnt flush with the static door") props3's sliding door: the leaf shut in one
		-- plane with the fixed half (hx_slidefixed: the panel, one frame round the opening, the sill's two rails, the
		-- head), in doors()' own frame; HuntProps steps it back, then slides it behind the fixed panel
		local tat = at
		hang(tf, tname, tat, m, hinge, if d.kind == "slide" then nil else Vector2.new(leafW, h))
		if d.kind == "slide" then
			local fx = tf:FindFirstChild("hx_slidefixed")
			if fx then
				local fm = Instance.new("Model"); fm.Name = "Fixed"
				for _, q in fx:GetDescendants() do
					if q:IsA("BasePart") then
						local c = q:Clone(); c.CFrame = tat * q.CFrame; c.Anchored = true; c.CanCollide = false; c.CanQuery = false; c.CanTouch = false
						c.Parent = fm
					end
				end
				fm.Parent = m
				-- (its hit box: the fixed panel's half of the opening)
				local fb = part(m, "FixedBox", at * CF(leafW + leafW / 2, h / 2, 0), V3(leafW, h, 0.4), true)
				fb:SetAttribute("Mat", "glass")
			end
		end
		-- (29 Nov, the owner: "sliding door handle is on the wrong side!") where the hand goes: the leaf's free edge (a
		-- hinged leaf's far end from its hinge; the sliding leaf's open end, away from the fixed panel); the prompt sits here
		local hand = Instance.new("Attachment"); hand.Name = "Handle"
		hand.Position = V3(if d.kind == "slide" then -leafW / 2 + 0.45 else leafW / 2 - 0.45, math.min(4.55, h - 0.5) - h / 2, 0)
		hand.Parent = leaf
		m:SetAttribute("Kind", d.kind); m:SetAttribute("Width", leafW); m:SetAttribute("Id", d.id)
		if d.kind == "slide" then m:SetAttribute("Slide", 9.6); m:SetAttribute("Step", 0.35) end
		if d.kind == "front" then m:SetAttribute("Front", true) end
		-- (28 Nov: a gate swings only its own way; the other way its leaf ran along the side fence)
		if d.kind == "gate" then m:SetAttribute("SwingTo", if d.axis == "x" then V3(0, 0, d.swing) else V3(d.swing, 0, 0)) end
		m.Parent = into
		n += 1
	end
	return n
end

local function rollup(H: any, O: Vector3, tf: Folder, into: Folder): string
	local r = H.rollup
	local cx = (r.a0 + r.a1) / 2
	local m = Instance.new("Model"); m.Name = "Rollup"
	local closed = CF(O + V3(cx, r.y0, r.z))
	-- open: tipped back to lie flat under the garage's ceiling, its bottom edge just inside the opening
	local open = CF(O + V3(cx, 12.2, r.z - 0.3)) * CFrame.Angles(-math.pi / 2, 0, 0)
	local root = part(m, "Root", closed, V3(0.4, 0.4, 0.4))
	m.PrimaryPart = root
	local panel = part(m, "Panel", closed * CF(0, (r.y1 - r.y0) / 2, 0), V3(r.a1 - r.a0, r.y1 - r.y0, 0.5), true)
	panel.Anchored = false; panel.Massless = true; panel:SetAttribute("Mat", "metal")
	local w = Instance.new("WeldConstraint"); w.Part0 = root; w.Part1 = panel; w.Parent = panel
	hang(tf, "hx_rollup", closed, m, root)
	m:SetAttribute("Closed", closed); m:SetAttribute("Open", open)
	m.Parent = into
	local bf = folder(into, "Buttons")
	local gb = H.garageButton
	local b1 = part(bf, "Button", CFrame.lookAt(O + V3(gb[1], gb[2], gb[3]), O + V3(gb[1] + gb[4], gb[2], gb[3] + gb[5])), V3(1.2, 1.6, 0.4))
	b1:SetAttribute("Side", "in")
	local b2 = part(bf, "Button", CFrame.lookAt(O + V3(100.5, 3.4, 44.5), O + V3(100.5, 3.4, 50)), V3(1.2, 1.6, 0.4))
	b2:SetAttribute("Side", "out")
	return "rollup + 2 buttons"
end

local function switches(H: any, O: Vector3, tf: Folder, root: Instance, into: Folder): (number, number)
	local n = 0
	for _, s in H.switches do
		local pos = O + V3(s[2], s[3], s[4])
		local face = V3(s[5], 0, s[6])
		local at = CFrame.lookAt(pos, pos - face) -- (its -Z into the wall: the plate's front, +Z, into the room)
		local plate = part(into, "Switch", at * CF(0, 0, 0.06), V3(0.8, 1.2, 0.2))
		plate:SetAttribute("Room", s[1])
		local tpl = tf:FindFirstChild("hx_switch")
		if tpl then
			for _, d in tpl:GetDescendants() do
				if d:IsA("BasePart") then
					local c = d:Clone(); c.CFrame = at * d.CFrame; c.Anchored = true; c.CanCollide = false; c.CanQuery = false; c.CanTouch = false
					c.Parent = plate
				end
			end
		end
		n += 1
	end
	-- the Light markers WebArena made: each gets the Room of the layout's light nearest it
	local lights = root:FindFirstChild("Lights")
	local tagged = 0
	for _, lm in (if lights then lights:GetChildren() else {}) do
		if not lm:IsA("BasePart") then continue end
		local best, bd = nil, 2.0
		for _, l in H.lightRooms do
			local d = (lm.Position - (O + V3(l[2], l[3], l[4]))).Magnitude
			if d < bd then best, bd = l[1], d end
		end
		if best then lm:SetAttribute("Room", best); tagged += 1 end
	end
	return n, tagged
end

local function props(H: any, O: Vector3, tf: Folder, into: Folder): string
	local nt, nw, nf, nl = 0, 0, 0, 0
	for _, t in H.tvs do -- the screen: a thin panel just proud of the TV's dark screen (HuntProps lights it)
		local at = turnCF(t[1], t[2], t[3], t[4], O)
		local s = part(into, "TV", at * CF(0, 2.7, 0.62), V3(8.4, 4.3, 0.08)) -- (0.62: clear of the TV mesh's own screen, round 7; 29 Nov: the 9.6 x 5.4 TV's glass)
		s.Transparency = 0; s.Material = Enum.Material.Neon; s.Color = Color3.fromRGB(100, 110, 122); s.CanQuery = false -- (rounds 6-9: a lit slate glow, never a black slab)
		s:SetAttribute("Kind", "tv")
		nt += 1
	end
	for _, p in H.props do
		local kind = p[1]
		local pos = O + V3(p[2], p[3], p[4])
		if kind == "tap" then
			local a = part(into, "Tap", CF(pos + V3(0, 0.6, 0)), V3(1, 1, 1))
			a:SetAttribute("Kind", "tap"); a:SetAttribute("Room", p[5])
			nw += 1
		elseif kind == "toilet" then
			local a = part(into, "Toilet", CF(pos + V3(0, 3.0, 0)), V3(2.5, 2.5, 2.5))
			a:SetAttribute("Kind", "toilet")
			nl += 1
		elseif kind == "ball" then
			-- (29 Nov, the owner: "there's a basketball can it be textured and picked up? for a mini game") a physics sphere
			-- 2 across (a forgiving fit in the 2.9 rim) wearing the vehicles session's textured hx_bball; HuntBall plays it
			local b = Instance.new("Part")
			b.Name = "Ball"; b.Shape = Enum.PartType.Ball; b.Size = V3(2.0, 2.0, 2.0); b.Color = hex("b26a40")
			b.Material = Enum.Material.SmoothPlastic; b.Anchored = true; b.CFrame = CF(pos)
			b.CustomPhysicalProperties = PhysicalProperties.new(0.4, 0.5, 0.78, 1, 1)
			b:SetAttribute("Kind", "ball"); b:SetAttribute("Home", pos); b:SetAttribute("HuntBall", true); b:SetAttribute("Basketball", true)
			local tpl = tf:FindFirstChild("hx_bball")
			if tpl then
				b.Transparency = 1
				local sc = 2.0 / 2.4 -- (the template is 2.4 across)
				local dm = ServerStorage:FindFirstChild("PolishBackup") and ServerStorage.PolishBackup:FindFirstChild("HuntProps3Data")
				local surf = nil
				if dm then local ok, D = pcall(function() return require(dm:Clone()) end); if ok and D and D.BALL then surf = D.BALL.surface end end
				for _, d in tpl:GetDescendants() do
					if d:IsA("BasePart") then
						local c = d:Clone()
						c.Size = d.Size * sc; c.CFrame = CF(pos) * (CFrame.new(d.Position * sc) * d.CFrame.Rotation)
						c.Anchored = false; c.CanCollide = false; c.CanQuery = false; c.CanTouch = false; c.Massless = true
						-- (the vehicles session's ball maps, main-approved: the c86a30 key wears them; HuntProps3Data.BALL.surface)
						if c:IsA("MeshPart") and string.find(c.Name, "c86a30") then
							local sa = Instance.new("SurfaceAppearance")
							sa.ColorMap = surf and surf.color or "rbxassetid://85156596977288"
							sa.NormalMap = surf and surf.normal or "rbxassetid://132410661421113"
							sa.Parent = c
						end
						c.Parent = b
						local w = Instance.new("WeldConstraint"); w.Part0 = b; w.Part1 = c; w.Parent = c
					end
				end
			end
			b.Parent = into
		elseif kind == "hoop" then
			-- (29 Nov) the hoop's backboard and its rim for the ball to hit (hunt_house_props2's hoop: the board 6 x 4.1 at
			-- z 2.0..2.35, the rim 1.45 round at y 13.75, z 4.1), and RimZone at the rim's centre for HuntBall's baskets
			local hm = Instance.new("Model"); hm.Name = "Hoop"
			local piece = CF(pos)
			local board = part(hm, "Board", piece * CF(0, 14.95, 2.175), V3(6, 4.1, 0.35), true)
			board.CanQuery = false
			local RR = 1.45
			for k = 0, 15 do
				local a = k / 16 * 2 * math.pi
				local seg = part(hm, "Rim", piece * CF(RR * math.sin(a), 13.75, 4.1 + RR * math.cos(a)) * CFrame.Angles(0, a, 0), V3(0.62, 0.16, 0.16), true)
				seg.CanQuery = false
			end
			local z = part(hm, "RimZone", piece * CF(0, 13.75, 4.1), V3(0.2, 0.2, 0.2))
			z:SetAttribute("R", RR)
			hm.Parent = into
		end
	end
	return ("%d TVs, the ball"):format(nt)
end

-- the seats: the cushion top of each, local to the piece (its front +z); several on a sofa or a bench
-- (28 Nov, the vehicles session: the furniture at the avatar's scale, tools/roblox/hunt_house_kinds2.py SEATS2)
local SEATS = {
	sofa3 = { { -3.93, 1.5, -0.65 }, { 0, 1.5, -0.65 }, { 3.93, 1.5, -0.65 } }, sofa2 = { { -1.82, 1.5, -0.65 }, { 1.82, 1.5, -0.65 } },
	armchair = { { 0, 1.5, -0.65 } }, chair = { { 0, 1.58, 0.1 } }, stool = { { 0, 2.25, 0 } }, bench = { { -2, 1.5, 0 }, { 2, 1.5, 0 } },
	patiochair = { { 0, 1.5, 0.25 } }, lounger = { { 0, 1.4, -1.6 } }, officechair = { { 0, 1.55, 0 } }, beanbag = { { 0, 1.25, 0.45 } },
	swing = { { 0, 0.3, 0 } },
}
local function seats(H: any, O: Vector3, into: Folder): number
	local n = 0
	for _, s in H.seats do
		local kind = s[1]
		local at = turnCF(s[2], s[3], s[4], s[5], O)
		local spots = SEATS[kind]
		if kind == "treebench" then
			spots = {}
			for k = 0, 5 do
				local a = k * math.pi / 3
				table.insert(spots, { math.sin(a) * 4.4, 1.5, math.cos(a) * 4.4, a }) -- (28 Nov: the seat at 1.5)
			end
		end
		for _, sp in (spots or {}) do
			-- (3 Dec, the owner: "sitting doesn't always face you forward") a HubSeat's LookVector is the way you face; the
			-- piece's front is its +z, and a CFrame looks down its -z: turned round, every seat faces out of its piece
			local cf = at * CF(sp[1], sp[2], sp[3]) * CFrame.Angles(0, math.pi, 0)
			if sp[4] then cf = at * CFrame.Angles(0, sp[4], 0) * CF(0, sp[2], 4.4) * CFrame.Angles(0, math.pi, 0) end
			local p = part(into, "Seat", cf, V3(2.0, 0.2, 2.0))
			p:SetAttribute("SitKey", "F"); CollectionService:AddTag(p, "HubSeat") -- (3 Dec: F, E is PUSH here)
			n += 1
		end
	end
	return n
end

local BEDS = { bedking = { 13.4, 16.4 }, beddouble = { 10.4, 14.4 }, bunk = { 7.2, 14.2 } }
local function bouncy(H: any, O: Vector3, into: Folder): number
	local n = 0
	for _, b in H.beds do
		local sz = BEDS[b[1]]
		if not sz then continue end
		local at = turnCF(b[2], b[3], b[4], b[5], O)
		local tops = if b[1] == "bunk" then { 3.9, 7.8 } else { 3.85 } -- (28 Nov: the beds at the avatar's scale)
		for _, y in tops do
			local p = part(into, "Bed", at * CF(0, y - 0.2, 0.8), V3(sz[1], 0.4, sz[2] - 2.0), true)
			p:SetAttribute("Trampoline", 0.55); p.CanQuery = false
			n += 1
		end
	end
	-- the trampoline: a round mat (a cylinder lying on its side) and the padded ring round it (3 Dec: a map with none,
	-- THE BIG HOUSE, has just its beds)
	local t = H.tramp
	if not t then return n end
	local c = O + V3(t.x, 0, t.z)
	local top = t.y + 2.6
	local mat = Instance.new("Part")
	mat.Name = "Trampoline"; mat.Shape = Enum.PartType.Cylinder; mat.Anchored = true; mat.Transparency = 1
	mat.CanCollide = true; mat.CanQuery = false; mat.CanTouch = false; mat.CastShadow = false
	mat.Size = V3(0.4, (t.r - 3.0) * 2, (t.r - 3.0) * 2)
	mat.CFrame = CF(c + V3(0, top - 0.2, 0)) * CFrame.Angles(0, 0, math.pi / 2)
	mat:SetAttribute("Trampoline", 1); mat:SetAttribute("Mat", "fabric")
	mat.Parent = into
	for k = 0, 15 do
		local a = k * math.pi / 8
		local rr = t.r - 1.3
		local p = part(into, "Pad", CFrame.lookAt(c + V3(math.cos(a) * rr, t.y + 2.35, math.sin(a) * rr), c + V3(0, t.y + 2.35, 0)),
			V3(rr * 2 * math.sin(math.pi / 16) + 0.6, 1.7, 3.4), true)
		p:SetAttribute("Trampoline", 0.7); p.CanQuery = false
	end
	return n + 1
end

-- the house is two uploads (one 247k-triangle kit came back "Unknown Error" from Open Cloud; its halves went up fine):
-- the architecture through W.import("HuntHouse", ARCH) as any arena, then the furniture and the moving pieces with
-- this, which paints them the same way (a piece's name: <model><n>__<kind>_<hex>) and adds them to the same kit
-- WITHOUT clearing it (W.import clears the kit first)
B.ARCH = 75722893226019 -- (hunt_arch22, 4 Dec: the dining room's one light centred in its tray, critic round 2; hunt_arch21 = 107232575306856, 3 Dec: the front cross gable in strips from its valley, so its low edge no longer shows through the main and guest bedrooms' ceilings as a slate band; hunt_arch20 = 109510387832515, 3 Dec: the kitchen-to-garage door 0.6 south, the room critic; hunt_arch19, 3 Dec: the under-stair closet's wall and the flush balustrade, the ensuite window moved, the main bed's picture and the dining mirror under the cornice; hunt_arch18, 29 Nov: the owner's second walk-through: the stair's back end closed, the stairwell pendant gone, the garage wall to the lawn line, the sliding door's old fixed glass gone; hunt_arch17, 29 Nov: the hall's board 7.4 wide, clear of the arch's casing; hunt_arch16, 29 Nov: each room's glowing discs and coves in its own hh_glow_<room> model, for its switch; hunt_arch14, 29 Nov: the finish pass, the stair at z 30, the dining arch by the door)
B.FURN = 131379660466098 -- (hunt_furn36, 4 Dec, the owner: "Can you get rid of the coats on the hooks, they look ugly": the wall coat racks without coats (bare hooks, the hat shelf); hunt_furn35 = 81316358041751, 4 Dec, the vehicles session's 27157e29: the tub's basin open again; hunt_furn34 = 108046982450059, 4 Dec, the vehicles session's room-critic fixes 770856f4: hanging coats and a hat shelf, the beds' headboard inside the footprint and a solid duvet skirt, an opaque beanbag, the toilet's pedestal, a panelled tub; hunt_furn33 = 100281314566359, 4 Dec: the trees just trunks and no hedges: they are leaf cards now, B.importFoliage; hunt_furn32 = 83786848788900, 4 Dec, room critic round 2: the main bed's nightstands in, a bench at its foot, a lamp by the armchair; the kids' room's play table, beanbags, dresser and shelves; the guest desk off the window (a dresser), a bench; the study's bookcase off the window, a coffee table and rug; washer and dryer apart, a tall cupboard; the coat board by the door a bench; the ensuite tub clear of the vanity. hunt_furn31 = 106873670103091, 3 Dec: the room critic's fixes: the freezer on the garage's back wall, the guest room furnished, a second coat board; hunt_furn30, 3 Dec: props3's templates renamed so no name ends in a digit (the merged back doors and swings); hunt_furn29: the coat racks' wall boards at floor height, no squash anywhere; hunt_furn28: the vehicles session's fuller beds on shorter legs (51986963); hunt_furn27: the vehicles session's crisp beds, simpler couches, the R15 toilet, the narrower vanity, the lounger's legs; thin swing ropes; the landing and closet furnished; hunt_furn26, 29 Nov: the swings as hx_swing on hinges, the frame without them; hunt_furn25, 29 Nov: props3 (the vehicles session's toaster, oven, sinks, fridge, sliding door, piano, bathroom, dryer, garage, sofas) and its templates; the 9.6 TVs, the lowered mantel, the console on its unit, the shed's wall; hunt_furn24, 29 Nov: the soft beds, the patio's two seating groups, the facing and wall-mount fixes; hunt_furn21, 29 Nov: the washer turned, the rug lifted; hunt_furn20: the patio store tables' crown, coins and case back; the vehicles session's remodel at the avatar's scale, the barrel grill's lid and
-- coals, the mug, the coffee maker and toaster; the garage car is the web hatchback, vehicle_port.hunt_car)
-- (10 Dec 2026, the owner's own toaster: "can yoou replace the toaster wiuth the new one I sent") hunt_furn37 is a
-- PATCH of hp_furn alone (--only=hp_furn), hunt_furn36 without the drawn toaster (props3 OWNER_TOASTER); B.FURN stays
-- hunt_furn36 because it also carries the hx_ templates. After a full rebuild (W.import, B.importExtra(B.FURN), ...):
--   print(W.swap("HuntHouse", B.FURN_TOASTER))   -- hp_furn without the old toaster's body, band, dial and foot
--   then run studio-tools/HuntToasterOwner.luau     -- the owner's toaster, its lever and its slice into the kit + house
B.FURN_TOASTER = 97920205254151
B.ITEMS = 93214590909526 -- (hunt_items3, 29 Nov: the vehicles session's items again, the prop gun's grip no longer inside out; hunt_items2, 29 Nov: the vehicles session's items, hiT_ table / hiH_ held / hiP_ floor pieces)
B.PROPGUN = 82725845404500 -- (3 Dec, the vehicles session's hunt_propgun e58c831: hpg_box, hpg_plant, hpg_bin, hpg_stool, hpg_basket, hpg_floorlamp: the prop gun's random props, HuntConfig house props; B.importIntroExtra(B.PROPGUN))
-- (3 Dec) THE BIG HOUSE (hunt_house2_layout.py, hunt_house2_models.py; not live: HuntConfig.MAP_ONLY stays "house"): its
-- architecture and its furniture kits (split under the 20 MB upload cap). Build it with B.NAME = "HuntHouse2":
-- W.import("HuntHouse2", B.BIG_ARCH), B.importExtra(B.BIG_FURN), W.build("HuntHouse2"), B.build()
B.BIG_ARCH = 91645334162404 -- (hunt_big_arch3, 4 Dec: plaster on every room-facing side of the outside walls; hunt_big_arch2 = 106501497499769, 4 Dec, critic round 1: wall tops under the floors, no seam grooves, the garage ceiling closed; hunt_big_arch1 = 111230387447638)
B.BIG_FURN = 75488554061207 -- (hunt_big_furn5, 4 Dec, the owner: the coat rack without coats; hunt_big_furn4 = 110959264903929, 4 Dec, the tub's basin open again (27157e29); hunt_big_furn3 = 94881588575904, 4 Dec, the vehicles session's room-critic fixes 770856f4 (coats, beds, beanbag, toilet, tub); hunt_big_furn2 = 88775120606386, 4 Dec, critic round 1: the furnishing pass: gym, wine cellar, music room, library, chairs at the tables; hunt_big_furn1 = 87723874427038)
B.FRIDGE_SY = 1 -- (29 Nov: props3 draws the fridge at its real 8.5; its two doors are pieces3's)
local MAT = { plastic = Enum.Material.SmoothPlastic, neon = Enum.Material.Neon, glass = Enum.Material.Glass, water = Enum.Material.SmoothPlastic }
local SEE = { glass = 0.35, water = 0.25 }
function B.importExtra(id: number?): string
	local aid = id or B.FURN
	local L = layout()
	local ok, container = pcall(function() return game:GetService("InsertService"):LoadAsset(aid) end)
	if not ok or not container then return "LOAD FAILED " .. tostring(container) end
	local lib = ServerStorage:WaitForChild("JankfireMeshes")
	local groups, bad = {}, 0
	for _, d in container:GetDescendants() do
		if not d:IsA("MeshPart") then continue end
		local model, kind, h = string.match(d.Name, "^(.-)%d+__(%a+)_(%x%x%x%x%x%x)")
		if not model or not MAT[kind] then bad += 1; continue end
		d.Material = MAT[kind]; d.Color = hex(h); d.TextureID = ""
		d.Transparency = SEE[kind] or 0
		d.Anchored = true; d.CanCollide = false; d.CanQuery = false; d.CanTouch = false
		d.CastShadow = kind == "plastic"; d.DoubleSided = false
		d:SetAttribute("Kind", kind)
		local pic = L.surfaces and L.surfaces[string.lower(h)]
		if pic then local sa = Instance.new("SurfaceAppearance"); sa.ColorMap = pic; sa.Parent = d end
		groups[model] = groups[model] or {}
		table.insert(groups[model], d)
	end
	for _, old in lib:GetChildren() do
		if old:GetAttribute("Kit") == L.kit and old:GetAttribute("AssetId") == aid then old:Destroy() end
	end
	local names = {}
	for mname, parts in groups do
		local m = Instance.new("Model")
		m.Name = mname
		for _, p in parts do p.Parent = m end
		m.WorldPivot = CFrame.identity
		m:SetAttribute("AssetId", aid); m:SetAttribute("Kit", L.kit); m:SetAttribute("FileFrame", true)
		m.Parent = lib
		table.insert(names, ("%s %d"):format(mname, #parts))
	end
	container:Destroy()
	table.sort(names)
	return ("extra kit %d: %d models%s: %s"):format(aid, #names, if bad > 0 then ", " .. bad .. " unnamed" else "", table.concat(names, ", "))
end

-- the gunman's intro kit (tools/roblox/hunt_intro_models.py; HUNT.md section 11): its rooms and the mask go to
-- ReplicatedStorage[HuntConfig.INTRO.kit] for the clients (HuntIntro) and the server (HuntMask), each model at its file
-- frame (room A round the origin, B at +40 x, the mask round a head at -40 x: HuntIntroData.origin)
-- (4 Dec 2026, the owner's foliage rule: leaf cards, as zombies-fix's school hedges B) the yard's tree crowns and hedges:
-- tools/roblox/hunt_foliage.py's upload, cores painted from their names, the leaves the school's atlas (Image
-- 112495419517618) as a SurfaceAppearance (a .glb upload's own copy of a picture loses its alpha), in the house's Shell
-- as hf_foliage so a round's copy has them too; look only (the hit boxes are the layout's)
--   print(B.importFoliage())          -- after the furniture kit (its trees are just trunks now, LEAF_CROWNS)
B.FOLIAGE = 93793127238122 -- (hunt_foliage1, 4 Dec: 15 hedges, 7 tree crowns, about 7,000 leaf cards)
B.LEAF_IMAGE = 112495419517618
function B.importFoliage(id: number?, leafImage: number?): string
	id = id or B.FOLIAGE
	leafImage = leafImage or B.LEAF_IMAGE
	local map = workspace:FindFirstChild("Map")
	local house = map and map:FindFirstChild(B.NAME)
	local shell = house and house:FindFirstChild("Shell")
	if not shell then return "no Map." .. B.NAME .. ".Shell" end
	local ref: Model? = nil
	for _, m in shell:GetChildren() do
		if m:IsA("Model") and string.sub(m.Name, 1, 3) == "hh_" then ref = m; break end
	end
	if not ref then return "no hh_ kit model to line up with" end
	local box = game:GetService("InsertService"):LoadAsset(id :: number)
	local m = Instance.new("Model")
	m.Name = "hf_foliage"
	local nc, nl = 0, 0
	for _, d in box:GetDescendants() do
		if not d:IsA("MeshPart") then continue end
		local hx = string.match(d.Name, "^hf_core%d+__(%x%x%x%x%x%x)")
		if hx then
			d.Color = Color3.fromHex(hx); d.Material = Enum.Material.SmoothPlastic; d.TextureID = ""
			nc += 1
		elseif string.match(d.Name, "^hf_leaf") then
			d.Color = Color3.new(1, 1, 1); d.Material = Enum.Material.SmoothPlastic; d.TextureID = ""
			d.DoubleSided = true; d.CastShadow = false
			local sa = Instance.new("SurfaceAppearance")
			sa.ColorMap = "rbxassetid://" .. tostring(leafImage)
			sa.AlphaMode = Enum.AlphaMode.Transparency
			sa.Parent = d
			nl += 1
		else
			continue
		end
		d.Anchored = true; d.CanCollide = false; d.CanQuery = false; d.CanTouch = false
		d.Parent = m
	end
	box:Destroy()
	m.WorldPivot = CFrame.identity -- (the file's own frame: the kit's, as WebArena places its models)
	m:PivotTo((ref :: Model):GetPivot())
	local old = shell:FindFirstChild("hf_foliage")
	if old then old:Destroy() end
	m:SetAttribute("AssetId", id)
	m.Parent = shell
	return string.format("hf_foliage: %d core pieces, %d leaf pieces, on %s", nc, nl, B.NAME)
end

B.INTRO = 132268489251156 -- (hunt_intro6, 27 Nov: + the item tables' hiT_ pieces, a red medkit; hunt_intro4 = 70825613805108)
-- ------------------------------------------------------------------------------- the dust in the light (owner, 27 Nov)
-- "Can you add ambiance stuff like dust particles under light?": motes in the sun's columns through the sunny windows
-- (found from the glass hit boxes and the house's own look's sun), faint shafts in the three biggest, and motes under
-- three ceiling lamps. All in Map.HuntHouse.Ambience (the round copies the house, so it goes along), rebuilt each call.
-- The numbers match client/HuntDust (the films' rooms). Run after B.build.
local DOT = "rbxassetid://107753175681578" -- (the VFX library's soft round glow, vfx_glow)
local function kp(t: number, v: number, e: number?): NumberSequenceKeypoint return NumberSequenceKeypoint.new(t, v, e or 0) end
local function motes(parent: Instance, cf: CFrame, size: Vector3, col: Color3, density: number, max: number, name: string): (BasePart, number)
	local p = Instance.new("Part")
	p.Name = name; p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.CastShadow = false
	p.Transparency = 1; p.Size = size; p.CFrame = cf
	local e = Instance.new("ParticleEmitter")
	e.Name = "Motes"; e.Texture = DOT; e.Color = ColorSequence.new(col)
	e.LightInfluence = 1; e.LightEmission = 0.35; e.Brightness = 1.6
	-- (27 Nov, in Play: 0.06 studs at 35% read as nothing; these read as fine dust in the light)
	e.Size = NumberSequence.new({ kp(0, 0.11, 0.03), kp(1, 0.13, 0.03) })
	e.Transparency = NumberSequence.new({ kp(0, 1), kp(0.2, 0.12), kp(0.8, 0.12), kp(1, 1) })
	e.Lifetime = NumberRange.new(8, 12)
	e.Rate = math.clamp(size.X * size.Y * size.Z * density, 0.6, max)
	e.Speed = NumberRange.new(0.03, 0.12); e.SpreadAngle = Vector2.new(180, 180)
	e.Acceleration = Vector3.new(0, -0.006, 0); e.Drag = 0.4; e.RotSpeed = NumberRange.new(0, 0)
	e.Shape = Enum.ParticleEmitterShape.Box; e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
	e.Orientation = Enum.ParticleOrientation.FacingCamera
	e.Parent = p; p.Parent = parent
	return p, e.Rate
end
local function shaft(parent: Instance, a: Vector3, b2: Vector3, width: number, col: Color3, see: number, name: string)
	local p = Instance.new("Part")
	p.Name = name; p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.CastShadow = false
	p.Transparency = 1; p.Size = Vector3.new(0.2, 0.2, 0.2); p.CFrame = CFrame.new(a)
	local a0 = Instance.new("Attachment"); a0.Parent = p
	local a1 = Instance.new("Attachment"); a1.Position = b2 - a; a1.Parent = p
	-- (27 Nov, in Play: one segment sampled only the clear ends; the stretched glow had no alpha) two plain bands
	for i, k in { 1, 0.55 } do
		local bm = Instance.new("Beam")
		bm.Name = if i == 1 then "Shaft" else "ShaftCore"
		bm.Attachment0 = a0; bm.Attachment1 = a1; bm.FaceCamera = true
		bm.Width0 = width * k; bm.Width1 = width * k * 1.25; bm.LightEmission = 0.3; bm.LightInfluence = 0; bm.Brightness = 1
		bm.Color = ColorSequence.new(col)
		bm.Transparency = NumberSequence.new({ kp(0, 1), kp(0.22, see), kp(0.62, see), kp(1, 1) })
		bm.Segments = 12; bm.Parent = p
	end
	p.Parent = parent
end
B.DUST = {
	sun = Color3.fromRGB(255, 238, 212), lamp = Color3.fromRGB(255, 222, 184),
	shafts = 3, shaftSee = 0.9, -- (faint: two bands at this, the core reads ~19%, the sides ~10%; hiding stays readable)
	lamps = { { -25.6, 10.7, 21 }, { 30, 7.6, -18 }, { -25.6, 10.7, -19.5 } }, -- (living room, the kitchen's pendant, the family room)
}
function B.ambience(): string
	local H = workspace.Map:FindFirstChild("HuntHouse") :: Model?
	if not H then return "no HuntHouse" end
	local old = H:FindFirstChild("Ambience"); if old then old:Destroy() end
	local f = Instance.new("Folder"); f.Name = "Ambience"; f.Parent = H
	local O = H:GetPivot()
	local solid = H:FindFirstChild("Solid")
	if not solid then return "no Solid" end
	-- the sun as THE HOUSE's look has it
	local HL = require(game:GetService("ReplicatedStorage"):WaitForChild("Jankfire"):WaitForChild("HubLook"):Clone()) :: any
	HL.preview("hunt_house")
	local sun = game:GetService("Lighting"):GetSunDirection()
	HL.preview(false)
	local centre = O.Position + Vector3.new(0, 6, 0)
	local rp = RaycastParams.new(); rp.FilterType = Enum.RaycastFilterType.Include; rp.FilterDescendantsInstances = { solid }
	local wins = {}
	for _, d in solid:GetDescendants() do
		if d:IsA("BasePart") and d.Material == Enum.Material.Glass and math.min(d.Size.X, d.Size.Z) <= 0.6 then
			local ax = if d.Size.X < d.Size.Z then Vector3.xAxis else Vector3.zAxis
			local nout = if (d.Position - centre):Dot(ax) >= 0 then ax else -ax
			local c = sun:Dot(nout)
			local w = math.max(d.Size.X, d.Size.Z)
			if c > 0.15 and sun.Y > 0 and w >= 3 then
				local start = d.Position - nout * 0.6
				-- (the glass itself is in Solid: start past it)
				local hit = workspace:Raycast(start, -sun * 30, rp)
				local len = if hit then math.clamp((hit.Position - start).Magnitude, 3, 14) else 11
				table.insert(wins, { d = d, c = c, w = w, h = d.Size.Y, start = start, len = len, floor = start - sun * len })
			end
		end
	end
	-- the strongest: the west windows (the sun's side); two of the front's grazing ones on the ground floor
	table.sort(wins, function(a, b) return a.c * a.w * a.h > b.c * b.w * b.h end)
	local nm, rate, nsh, front = 0, 0, 0, 0
	for _, w in wins do
		local strong = w.c > 0.6
		if not strong then
			if front >= 2 or O:PointToObjectSpace(w.d.Position).Y > 12 then continue end
			front += 1
		end
		local dir = -sun
		local mid = w.start + dir * (w.len / 2)
		local _, r = motes(f, CFrame.lookAt(mid, mid + dir), Vector3.new(w.w * 0.8, w.h * 0.8, w.len), B.DUST.sun,
			if strong then 0.018 else 0.009, if strong then 7 else 3, "SunMotes")
		nm += 1; rate += r
		if strong and nsh < B.DUST.shafts and w.w >= 5 then
			nsh += 1
			shaft(f, w.start, w.floor, w.w * 0.7, B.DUST.sun, B.DUST.shaftSee, "SunShaft")
		end
	end
	for _, l in B.DUST.lamps do
		local top = O:PointToWorldSpace(Vector3.new(l[1], l[2] - 0.8, l[3]))
		local hgt = math.max(3, l[2] - 1.6)
		local _, r = motes(f, CFrame.new(top - Vector3.new(0, hgt / 2, 0)), Vector3.new(4.5, hgt, 4.5), B.DUST.lamp, 0.012, 2, "LampMotes")
		nm += 1; rate += r
	end
	return ("ambience: sun %s; %d sunny windows; %d mote boxes (%.1f motes/s, about %d alive), %d shafts"):format(
		tostring(sun), #wins, nm, rate, math.floor(rate * 10), nsh)
end

function B.importIntro(id: number?): string
	local aid = id or B.INTRO
	local HC = require(game:GetService("ReplicatedStorage"):WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
	local ok, container = pcall(function() return game:GetService("InsertService"):LoadAsset(aid) end)
	if not ok or not container then return "LOAD FAILED " .. tostring(container) end
	local RS = game:GetService("ReplicatedStorage")
	local old = RS:FindFirstChild(HC.INTRO.kit)
	if old then old:Destroy() end
	local kit = Instance.new("Folder")
	kit.Name = HC.INTRO.kit
	local groups, bad = {}, 0
	for _, d in container:GetDescendants() do
		if not d:IsA("MeshPart") then continue end
		local model, kind, h = string.match(d.Name, "^(.-)%d+__(%a+)_(%x%x%x%x%x%x)")
		if not model or not MAT[kind] then bad += 1; continue end
		d.Material = MAT[kind]; d.Color = hex(h); d.TextureID = ""
		d.Transparency = SEE[kind] or 0
		d.Anchored = true; d.CanCollide = false; d.CanQuery = false; d.CanTouch = false
		d.CastShadow = kind == "plastic"; d.DoubleSided = false
		-- (main, 27 Nov, "nothing pops in": the films' close-ups saw LOD swaps; a game script can't set this at run time)
		pcall(function() d.RenderFidelity = Enum.RenderFidelity.Precise end)
		groups[model] = groups[model] or {}
		table.insert(groups[model], d)
	end
	local names = {}
	for mname, parts in groups do
		local m = Instance.new("Model")
		m.Name = mname
		for _, p in parts do p.Parent = m end
		m.WorldPivot = CFrame.identity
		m:SetAttribute("AssetId", aid)
		m.Parent = kit
		table.insert(names, ("%s %d"):format(mname, #parts))
	end
	container:Destroy()
	kit:SetAttribute("AssetId", aid)
	kit.Parent = RS
	table.sort(names)
	return ("intro kit %d: %d models%s: %s"):format(aid, #names, if bad > 0 then ", " .. bad .. " unnamed" else "", table.concat(names, ", "))
end

-- (29 Nov, the owner's move pictures: "use like dummies that repeat the motion") the dummy the move previews clone
-- (client/HuntMovePreview): an R15 the engine makes from a plain HumanoidDescription, as the training range's dummies
-- are (server/Dummies.luau), kept in the intro kit as MoveDummy (the engine only makes one on a server or in Edit)
function B.moveDummy(): string
	local HC = require(game:GetService("ReplicatedStorage"):WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
	local kit = game:GetService("ReplicatedStorage"):FindFirstChild(HC.INTRO.kit)
	if not kit then return "NO INTRO KIT" end
	local d = Instance.new("HumanoidDescription")
	local grey = Color3.fromRGB(150, 154, 160)
	d.HeadColor, d.TorsoColor, d.LeftArmColor, d.RightArmColor = grey, grey, grey, grey
	d.LeftLegColor, d.RightLegColor = Color3.fromRGB(70, 74, 80), Color3.fromRGB(70, 74, 80)
	local ok, m = pcall(function() return game:GetService("Players"):CreateHumanoidModelFromDescription(d, Enum.HumanoidRigType.R15) end)
	if not ok or not m then return "COULDN'T MAKE ONE: " .. tostring(m) end
	local old = kit:FindFirstChild("MoveDummy")
	if old then old:Destroy() end
	m.Name = "MoveDummy"
	for _, x in m:GetDescendants() do if x:IsA("Script") or x:IsA("LocalScript") then x:Destroy() end end
	m:PivotTo(CFrame.new())
	m.Parent = kit
	return ("MoveDummy: %d parts"):format(#m:GetDescendants())
end

-- (29 Nov) a kit's models INTO the intro kit, each replacing the one of the same name, the rest (the films' rooms) kept:
-- the items kit (B.ITEMS: hiT_ / hiH_ / hiP_ pieces) without re-importing the rooms
function B.importIntroExtra(id: number?): string
	local aid = id or B.ITEMS
	local HC = require(game:GetService("ReplicatedStorage"):WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
	local kit = game:GetService("ReplicatedStorage"):FindFirstChild(HC.INTRO.kit)
	if not kit then return "NO INTRO KIT: run B.importIntro first" end
	local ok, container = pcall(function() return game:GetService("InsertService"):LoadAsset(aid) end)
	if not ok or not container then return "LOAD FAILED " .. tostring(container) end
	local groups, bad = {}, 0
	for _, d in container:GetDescendants() do
		if not d:IsA("MeshPart") then continue end
		local model, kind, h = string.match(d.Name, "^(.-)%d+__(%a+)_(%x%x%x%x%x%x)")
		if not model or not MAT[kind] then bad += 1; continue end
		d.Material = MAT[kind]; d.Color = hex(h); d.TextureID = ""
		d.Transparency = SEE[kind] or 0
		d.Anchored = true; d.CanCollide = false; d.CanQuery = false; d.CanTouch = false
		d.CastShadow = kind == "plastic"; d.DoubleSided = false
		pcall(function() d.RenderFidelity = Enum.RenderFidelity.Precise end)
		groups[model] = groups[model] or {}
		table.insert(groups[model], d)
	end
	local names, replaced = {}, 0
	for mname, parts in groups do
		local old = kit:FindFirstChild(mname)
		if old then old:Destroy(); replaced += 1 end
		local m = Instance.new("Model")
		m.Name = mname
		for _, p in parts do p.Parent = m end
		m.WorldPivot = CFrame.identity
		m:SetAttribute("AssetId", aid)
		m.Parent = kit
		table.insert(names, ("%s %d"):format(mname, #parts))
	end
	container:Destroy()
	table.sort(names)
	return ("into the intro kit from %d: %d models (%d replaced)%s: %s"):format(aid, #names, replaced,
		if bad > 0 then ", " .. bad .. " unnamed" else "", table.concat(names, ", "))
end

-- ------------------------------------------------------------------ the props3 pieces' working parts (29 Nov)
-- (the vehicles session's hunt_house_props3; its numbers in PolishBackup.HuntProps3Data) each moving piece's template
-- hung on a hinge part (HuntProps opens and shuts it: Kind "hinged", Axis, OpenDeg; its Open attribute drives it), the
-- toaster's slices, a spout part at each tap's tip with its bowl (HuntProps fills and drains it), the toilet's flush
-- lever, and the piano's 25 keys and its bench (HuntPiano plays it)
local function tplBox(tf: Folder, name: string): (Vector3, Vector3)
	local tpl = tf:FindFirstChild(name)
	local lo, hi = V3(math.huge, math.huge, math.huge), V3(-math.huge, -math.huge, -math.huge)
	for _, d in (if tpl then tpl:GetDescendants() else {}) do
		if d:IsA("BasePart") then
			local h = d.Size / 2
			for _, sx in { -1, 1 } do for _, sy in { -1, 1 } do for _, sz in { -1, 1 } do
				local c = d.CFrame * V3(sx * h.X, sy * h.Y, sz * h.Z)
				lo = lo:Min(c); hi = hi:Max(c)
			end end end
		end
	end
	if lo.X == math.huge then return V3(0, 0, 0), V3(1, 1, 1) end
	return (lo + hi) / 2, hi - lo
end
local function hingedAt(tf: Folder, tname: string, at: CFrame, into: Instance, name: string, axis: string, deg: number, prompt: boolean): Model
	local m = Instance.new("Model"); m.Name = name
	local hinge = part(m, "Hinge", at, V3(0.3, 0.3, 0.3))
	m.PrimaryPart = hinge
	local c, sz = tplBox(tf, tname)
	local leaf = part(m, "Leaf", at * CF(c), V3(math.max(sz.X, 0.3), math.max(sz.Y, 0.3), math.max(sz.Z, 0.3)), true)
	leaf.Anchored = false; leaf.Massless = true
	local w = Instance.new("WeldConstraint"); w.Part0 = hinge; w.Part1 = leaf; w.Parent = leaf
	hang(tf, tname, at, m, hinge)
	m:SetAttribute("Kind", "hinged"); m:SetAttribute("Axis", axis); m:SetAttribute("OpenDeg", deg)
	if not prompt then m:SetAttribute("NoPrompt", true) end
	m.Parent = into
	return m
end
local function boxCF(piece: CFrame, b: { number }): (CFrame, Vector3)
	return piece * CF((b[1] + b[4]) / 2, b[2], (b[3] + b[6]) / 2), V3(b[4] - b[1], 0, b[6] - b[3])
end
local function spout(into: Instance, piece: CFrame, tip: Vector3, bowl: { number }, full: number): BasePart
	local a = part(into, "Tap", piece * CF(tip), V3(0.3, 0.3, 0.3))
	a:SetAttribute("Kind", "tap")
	local floorCF, size = boxCF(piece, bowl)
	a:SetAttribute("Bowl", floorCF); a:SetAttribute("BowlSize", V3(size.X - 0.1, 0, size.Z - 0.1))
	a:SetAttribute("Fill", math.max(0.1, full - bowl[2]))
	return a
end
-- (3 Dec, the owner: "hiding INSIDE drawers, fridges, closets etc.") a hiding spot: an invisible box the size of a
-- piece's inside (box = x0, y0, z0, x1, y1, z1 in the piece's frame), its +z the piece's front, an ObjectValue "Door"
-- for each of the piece's doors and lids; server/HuntHide puts a hider in it
local function hideAt(into: Instance, name: string, piece: CFrame, box: { number }, doorsOf: { Instance }, pose: string, scale: number?, peek: any?): BasePart
	local c = piece * CF((box[1] + box[4]) / 2, (box[2] + box[5]) / 2, (box[3] + box[6]) / 2)
	local p = part(into, "Hide", c, V3(box[4] - box[1], box[5] - box[2], box[6] - box[3]))
	p:SetAttribute("Kind", "hide"); p:SetAttribute("Piece", name); p:SetAttribute("Pose", pose)
	if scale then p:SetAttribute("Scale", scale) end
	-- (3 Dec) the piece's own gap, where an eye would be (the vehicles session's data, in the piece's frame): the look-out
	if typeof(peek) == "Vector3" then p:SetAttribute("Peek", (piece * CF(peek)).Position)
	elseif type(peek) == "table" then p:SetAttribute("Peek", (piece * CF(peek[1], peek[2], peek[3])).Position) end
	for _, m in doorsOf do
		local v = Instance.new("ObjectValue"); v.Name = "Door"; v.Value = m; v.Parent = p
	end
	return p
end
local function pieces3(H: any, O: Vector3, tf: Folder, into: Folder, hides: Folder?): string
	local mod = ServerStorage:FindFirstChild("PolishBackup") and ServerStorage.PolishBackup:FindFirstChild("HuntProps3Data")
	if not mod then return "no HuntProps3Data" end
	local D = require(mod:Clone()) :: any
	local n = { door = 0, tap = 0, key = 0, hide = 0 }
	for _, p in (H.p3 or {}) do
		local kind = p[1]
		local piece = turnCF(p[2], p[3], p[4], p[5], O)
		if kind == "stove" then
			local m = hingedAt(tf, "hx_ovendoor", piece * CF(D.OVEN.hinge), into, "OvenDoor", "x", D.OVEN.open_deg, true); n.door += 1
			if hides and D.OVEN.cavity then hideAt(hides, "oven", piece, D.OVEN.cavity, { m }, "lie"); n.hide += 1 end
		elseif kind == "fridge" then
			local ms = {}
			for _, k in { "top", "bottom" } do
				local f = D.FRIDGE[k]
				local m = hingedAt(tf, f.template, piece * CF(f.hinge), into, if k == "top" then "FridgeTop" else "FridgeBottom", "y", D.FRIDGE.open_deg, true)
				local light = Instance.new("PointLight"); light.Name = "Inside"; light.Range = 9; light.Brightness = 0.8
				light.Color = hex("e8f2ff"); light.Enabled = false; light.Parent = m.PrimaryPart
				table.insert(ms, m)
				n.door += 1
			end
			if hides and D.FRIDGE.inside then hideAt(hides, "fridge", piece, D.FRIDGE.inside, ms, "stand"); n.hide += 1 end
		elseif (kind == "washer" or kind == "dryer") and D.LAUNDRY then
			-- (29 Nov, props3's hollow drums) the round door on its hinge: the dryer's opens on its prompt; the washer's is
			-- HuntFun's (it opens for GET IN, shuts while you spin, opens to let you out)
			local L3 = D.LAUNDRY
			local m = hingedAt(tf, if kind == "washer" then L3.washer_door else L3.dryer_door, piece * CF(L3.door_hinge), into,
				if kind == "washer" then "WasherDoor" else "DryerDoor", "y", L3.door_open_deg, kind == "dryer")
			n.door += 1
			-- (the dryer's drum hides you, lying along it; the washer's is HuntFun's spin)
			if hides and kind == "dryer" then
				local d = L3.drum
				local h = d.radius * 0.7
				local dc: Vector3 = d.centre
				hideAt(hides, "dryer", piece, { dc.X - h, dc.Y - h, d.z0, dc.X + h, dc.Y + h, d.z1 }, { m }, "lie")
				n.hide += 1
			end
		elseif kind == "toychest" and D.TOYCHEST then
			local m = hingedAt(tf, D.TOYCHEST.lid, piece * CF(D.TOYCHEST.hinge), into, "ToyChestLid", "x", D.TOYCHEST.open_deg, true); n.door += 1
			if hides and D.TOYCHEST.inside then hideAt(hides, "toy chest", piece, D.TOYCHEST.inside, { m }, "lie"); n.hide += 1 end
		elseif kind == "freezer" then
			local m = hingedAt(tf, D.FREEZER.lid, piece * CF(D.FREEZER.hinge), into, "FreezerLid", "x", D.FREEZER.open_deg, true); n.door += 1
			if hides and D.FREEZER.inside then hideAt(hides, "freezer", piece, D.FREEZER.inside, { m }, "lie"); n.hide += 1 end
		elseif kind == "toilet" then
			-- the lid opens (onto the hollow bowl and its water); the seat stays down; the lever flushes
			hingedAt(tf, D.TOILET.seat, piece * CF(D.TOILET.hinge), into, "ToiletSeat", "x", D.TOILET.seat_open, false)
			local lid = hingedAt(tf, D.TOILET.lid, piece * CF(D.TOILET.hinge), into, "ToiletLid", "x", D.TOILET.lid_open, true); n.door += 1
			-- (3 Dec, the owner: "make sure you can only sit on toilet when its open") a seat on the ring, facing out of
			-- the toilet's front (+z), off (SeatOff: no prompt) while the lid is down; HuntProps turns it on as it opens
			local hv: Vector3 = D.TOILET.hinge
			local b = D.TOILET.bowl
			local sp = part(into, "ToiletSeatSpot", piece * CF(0, hv.Y + 0.12, (b[3] + b[6]) / 2) * CFrame.Angles(0, math.pi, 0), V3(1.8, 0.2, 1.8))
			sp:SetAttribute("SeatOff", true)
			sp:SetAttribute("SitKey", "F"); CollectionService:AddTag(sp, "HubSeat") -- (3 Dec: F, E is PUSH here)
			local link = Instance.new("ObjectValue"); link.Name = "Seat"; link.Value = sp; link.Parent = lid
			local f = part(into, "Toilet", piece * CF(D.TOILET.lever), V3(0.8, 0.8, 0.8))
			f:SetAttribute("Kind", "toilet")
		elseif kind == "sinkunit" then
			spout(into, piece, D.SINK.spout, D.SINK.bowl, D.SINK.full); n.tap += 1
		elseif kind == "basin" then
			spout(into, piece, D.BASIN.spout, D.BASIN.bowl, D.BASIN.full); n.tap += 1
		elseif kind == "vanity" then
			for i, tip in D.VANITY.spouts do spout(into, piece, tip, D.VANITY.bowl_boxes[i], D.VANITY.full); n.tap += 1 end
		elseif kind == "bathtub" then
			spout(into, piece, D.BATH.spout, D.BATH.bowl, D.BATH.full); n.tap += 1
		elseif kind == "piano" then
			local pm = Instance.new("Model"); pm.Name = "Piano"
			pm:SetAttribute("Kind", "piano")
			for i, k in D.PIANO.keys do
				local at = piece * CF(k.x, k.y, k.z)
				local root = part(pm, "Key" .. i, at, V3(0.2, 0.2, 0.2))
				root:SetAttribute("Note", k.note); root:SetAttribute("Index", i); root:SetAttribute("Black", k.black)
				hang(tf, if k.black then "hx_pkey_b" else "hx_pkey_w", at, root, root)
				n.key += 1
			end
			-- the bench: a HubSeat (its LookVector the way you face: at the keys)
			local pos = (piece * CF(0, 1.5, 3.9)).Position
			local bench = part(pm, "Bench", CFrame.lookAt(pos, pos + piece.LookVector), V3(2.0, 0.2, 2.0))
			bench:SetAttribute("Piano", true)
			bench:SetAttribute("SitKey", "F"); CollectionService:AddTag(bench, "HubSeat") -- (3 Dec: F, E is PUSH here)
			pm.Parent = into
		end
	end
	return ("props3: %d doors and lids, %d taps, %d piano keys, %d hiding spots"):format(n.door, n.tap, n.key, n.hide)
end

-- (29 Nov, the owner: "sitting on the swings you don't really sit on them can you also swing from them?") each swing
-- hangs from the beam on a hinge: its plank a Seat (tagged HubSeat: the house's Sit prompt) with the template's ropes
-- and plank welded to it; (Studio v1706: a HingeConstraint never simulated there) the seat stays anchored and every client
-- swings it from the server's pendulum (HuntSwing), so the rider welded to it swings with it
local function swings(H: any, O: Vector3, tf: Folder, into: Folder): number
	local n = 0
	for _, w in (H.swings or {}) do
		local pivotCF = CF(O + V3(w[1], w[2], w[3]))
		local m = Instance.new("Model"); m.Name = "Swing"
		local pivot = part(m, "Pivot", pivotCF, V3(0.4, 0.4, 0.4))
		local seat = Instance.new("Seat")
		seat.Name = "SwingSeat"; seat.Size = V3(3.2, 0.7, 1.8); seat.Transparency = 1
		seat.CanCollide = false; seat.CanTouch = false; seat.CanQuery = false; seat.CastShadow = false
		seat.TopSurface = Enum.SurfaceType.Smooth; seat.BottomSurface = Enum.SurfaceType.Smooth
		seat.CFrame = pivotCF * CF(0, -9.35, 0); seat.Anchored = true
		seat:SetAttribute("Swing", true)
		seat.Parent = m
		hang(tf, if tf:FindFirstChild("hx_swingThin") then "hx_swingThin" else "hx_swing", pivotCF, m, seat) -- (3 Dec: props3's thin ropes)
		_ = pivot
		seat:SetAttribute("SitKey", "F"); CollectionService:AddTag(seat, "HubSeat") -- (3 Dec: F, E is PUSH here)
		m.Parent = into
		n += 1
	end
	return n
end

-- (3 Dec) the vehicles session's hollow hide pieces (PolishBackup.HuntHideData, hunt_house_hide.py): each piece's doors and
-- lids hung on hinges (as the fridge's: Kind "hinged"), its drawers on slides (Kind "slider": Slide = the open offset
-- in the hinge's frame), the tub's curtain as a swap (Kind "swap": its Shut model shows, Open shows the gathered one);
-- then a hiding spot per data spot, its doors linked (a part named twice in a piece is "name#1", "name#2", in order)
local function slideAt(tf: Folder, tname: string, at: CFrame, into: Instance, name: string, off: Vector3): Model
	local m = Instance.new("Model"); m.Name = name
	local hinge = part(m, "Hinge", at, V3(0.3, 0.3, 0.3))
	m.PrimaryPart = hinge
	local c, sz = tplBox(tf, tname)
	local leaf = part(m, "Leaf", at * CF(c), V3(math.max(sz.X, 0.3), math.max(sz.Y, 0.3), math.max(sz.Z, 0.3)), true)
	leaf.Anchored = false; leaf.Massless = true
	local w = Instance.new("WeldConstraint"); w.Part0 = hinge; w.Part1 = leaf; w.Parent = leaf
	hang(tf, tname, at, m, hinge)
	m:SetAttribute("Kind", "slider"); m:SetAttribute("Slide", off)
	m.Parent = into
	return m
end
local function swapAt(tf: Folder, shut: string, open: string, at: CFrame, into: Instance, name: string): Model
	local m = Instance.new("Model"); m.Name = name
	local hinge = part(m, "Hinge", at, V3(0.3, 0.3, 0.3))
	m.PrimaryPart = hinge
	for _, which in { "Shut", "Open" } do
		local sm = Instance.new("Model"); sm.Name = which; sm.Parent = m
		hang(tf, if which == "Shut" then shut else open, at, sm, hinge)
		if which == "Open" then
			for _, d in sm:GetDescendants() do if d:IsA("BasePart") then d:SetAttribute("Seen", d.Transparency); d.Transparency = 1 end end
		end
	end
	local c, sz = tplBox(tf, shut)
	local leaf = part(m, "Leaf", at * CF(c), V3(math.max(sz.X, 0.3), math.max(sz.Y, 0.3), math.max(sz.Z, 0.3)), false)
	leaf.Anchored = false; leaf.Massless = true
	local w = Instance.new("WeldConstraint"); w.Part0 = hinge; w.Part1 = leaf; w.Parent = leaf
	m:SetAttribute("Kind", "swap")
	m.Parent = into
	return m
end
local function axisName(v: any): string
	if typeof(v) ~= "Vector3" then return "y" end
	if math.abs(v.X) > 0.5 then return "x" elseif math.abs(v.Z) > 0.5 then return "z" end
	return "y"
end
local function hidePieces(H: any, O: Vector3, tf: Folder, into: Folder, hides: Folder): string
	local mod = ServerStorage:FindFirstChild("PolishBackup") and ServerStorage.PolishBackup:FindFirstChild("HuntHideData")
	if not mod or not H.pieces then return "no hide pieces" end
	local D = require(mod:Clone()) :: any
	local np, ns = 0, 0
	for _, pc in H.pieces do
		local kind = pc[1]
		local data = D.HIDE[if kind == "bathtub" then "tubCurtain" else kind]
		if not data then continue end
		local piece = turnCF(pc[2], pc[3], pc[4], pc[5], O)
		local total, seen, made = {}, {}, {}
		for _, prt in (data.parts or {}) do total[prt.template] = (total[prt.template] or 0) + 1 end
		for _, prt in (data.parts or {}) do
			seen[prt.template] = (seen[prt.template] or 0) + 1
			local key = if total[prt.template] > 1 then prt.template .. "#" .. seen[prt.template] else prt.template
			local at = piece * CF(prt.at)
			local m: Model
			if prt.swap then m = swapAt(tf, prt.template, prt.swap, at, into, key)
			elseif prt.slide then m = slideAt(tf, prt.template, at, into, key, (prt.slide :: Vector3) * (prt.travel or 2))
			else m = hingedAt(tf, prt.template, at, into, key, axisName(prt.axis), prt.open_deg or 90, true) end
			made[key] = m
			np += 1
		end
		for _, sp in (data.spots or {}) do
			local ds = {}
			for _, dn in (sp.door or {}) do if made[dn] then table.insert(ds, made[dn]) end end
			hideAt(hides, kind, piece, sp.inside, ds, "auto", sp.scale, sp.peek)
			ns += 1
		end
	end
	return ("%d hide pieces' parts, %d spots in them"):format(np, ns)
end

function B.build(): string
	local L = layout()
	local H = L.hunt
	local O: Vector3 = L.origin
	local map = workspace:FindFirstChild("Map")
	local root = map and map:FindFirstChild(B.NAME)
	if not root then return "no workspace.Map." .. B.NAME .. ": W.import + W.build it first" end
	root:SetAttribute("Enabled", false) -- (never in the PvP pool)
	local lobby = B.NAME == "HuntHouse" -- (3 Dec: B.NAME = "HuntHouse2" builds THE BIG HOUSE, a round map: no lobby parts)
	if lobby then root:SetAttribute("HuntLobby", true) end
	root:SetAttribute("Title", if lobby then "THE HOUSE" else (L.title or B.NAME))
	local old = root:FindFirstChild("Hunt")
	if old then old:Destroy() end
	local hf = Instance.new("Folder"); hf.Name = "Hunt"
	local tf = templates(root)
	local out = {}
	local df = folder(hf, "Doors")
	table.insert(out, ("%d doors"):format(doors(H, O, tf, df)))
	if H.rollup then table.insert(out, rollup(H, O, tf, folder(hf, "Garage"))) end
	if H.switches then
		local ns, nl = switches(H, O, tf, root, folder(hf, "Switches"))
		table.insert(out, ("%d switches, %d lights by room"):format(ns, nl))
	end
	local pf = folder(hf, "Props")
	if H.props and H.tvs then table.insert(out, props(H, O, tf, pf)) end
	local hides = folder(hf, "Hides")
	table.insert(out, pieces3(H, O, tf, pf, hides))
	-- (3 Dec) the closets you can hide in (the layout's hides: id, box, its door, pose, scale, the front's x and z)
	local nc = 0
	for _, h in (H.hides or {}) do
		local c = O + V3((h[2] + h[5]) / 2, h[3], (h[4] + h[7]) / 2)
		local front = V3(h[11], 0, h[12])
		local piece = CFrame.lookAt(c, c - front) -- (its +z the closet's front: the way out)
		local sx, sz = math.abs(h[5] - h[2]), math.abs(h[7] - h[4])
		-- the box in the closet's own frame (x across the front, z out of it)
		local w, d = if math.abs(h[11]) > 0.5 then sz else sx, if math.abs(h[11]) > 0.5 then sx else sz
		local dm = df:FindFirstChild("Door_" .. h[8])
		hideAt(hides, h[1], piece, { -w / 2, 0, -d / 2, w / 2, h[6] - h[3], d / 2 }, if dm then { dm } else {}, h[9], h[10])
		nc += 1
	end
	table.insert(out, ("%d closets to hide in"):format(nc))
	table.insert(out, hidePieces(H, O, tf, pf, hides))
	-- (3 Dec, the owner: "Make sure those props can be found on the map") the decoys' spots: a marker each, its floor and
	-- its turn (the prop's front +z); server/HuntDecoys puts a random part of them out every round
	local dc = folder(hf, "Decoys")
	for _, d in (H.decoys or {}) do
		local p = part(dc, "Decoy", turnCF(d[2], d[3], d[4], d[5], O), V3(0.4, 0.4, 0.4))
		p:SetAttribute("Prop", d[1])
	end
	table.insert(out, ("%d decoy spots"):format(#(H.decoys or {})))
	-- (3 Dec, main for the owner: "a training dummies corner in the back yard") the lobby's dummies: a Spot where each
	-- stands (its LookVector the way it faces; attributes Platform = the low platform's height, PlatformW its width) and
	-- a Mark for its key cap on the lawn (attribute Move; HuntDummyMarks.client draws it). server/HuntDummies makes the
	-- bodies and the platform at run time; the house's map def strips Hunt/Dummies from a round's copy. Lobby only
	if B.NAME == "HuntHouse" then
		local dmf = folder(hf, "Dummies")
		for i, d in (H.dummies or {}) do
			local at = O + V3(d[1], d[2], d[3])
			local s = part(dmf, "Spot", CFrame.lookAt(at, at + V3(d[4], 0, d[5])), V3(1, 0.2, 1))
			s:SetAttribute("Platform", d[6]); s:SetAttribute("PlatformW", d[7]); s:SetAttribute("Move", d[8]); s:SetAttribute("Index", i)
			-- (the cap reads from in front of the dummy: its top edge toward the dummy)
			local c = O + V3(d[9], d[2] + 0.06, d[10])
			local m = part(dmf, "Mark", CFrame.lookAt(c, c - V3(d[4], 0, d[5])), V3(3.6, 0.1, 3.6))
			m:SetAttribute("Move", d[8]); m:SetAttribute("Index", i)
		end
		table.insert(out, ("%d training dummies"):format(#(H.dummies or {})))
	end
	table.insert(out, ("%d swings"):format(swings(H, O, tf, pf)))
	local tables = folder(hf, "Tables")
	for _, t in (H.tables or {}) do
		local p = part(tables, "Table", CFrame.lookAt(O + V3(t[2], t[3] + 1.9, t[4] + 3.4), O + V3(t[2], t[3] + 1.9, t[4] + 10)), V3(9, 4, 1)) -- (28 Nov: the tables' top 3.1)
		p:SetAttribute("Tab", t[1])
	end
	table.insert(out, ("%d store tables"):format(#(H.tables or {})))
	-- (owner, 28 Nov: fun props) an anchor per washing machine, oven, grill, shower, coffee maker and toaster (Kind; the
	-- turn's front is the prop's front): server/HuntFun brings them to life
	local ff = folder(hf, "Fun")
	local FUNSIZE = { washer = V3(5, 4.0, 5), -- (29 Nov: props3's washer, 4 tall) stove = V3(5, 3.2, 4), grill = V3(6, 4.4, 3.5), shower = V3(8, 7.5, 8),
		coffeemaker = V3(1.6, 2.4, 1.6), toaster = V3(2, 1.3, 1.2) } -- (28 Nov: hunt_house_kinds2 FUNSIZE2)
	-- a template's parts placed at a frame (the templates sit at their own origin), as one model with that pivot
	local function cloneAt(name: string, cf: CFrame, into: Instance, as: string): Model?
		local tpl = tf:FindFirstChild(name)
		if not tpl then return nil end
		local m = Instance.new("Model"); m.Name = as
		for _, d in tpl:GetDescendants() do
			if d:IsA("BasePart") then
				local c = d:Clone(); c.CFrame = cf * d.CFrame; c.Anchored = true; c.CanCollide = false; c.CanQuery = false; c.CanTouch = false
				c.Parent = m
			end
		end
		m.WorldPivot = cf
		m.Parent = into
		return m
	end
	for _, f in (H.fun or {}) do
		local sz = FUNSIZE[f[1]] or V3(3, 3, 3)
		local piece = turnCF(f[2], f[3], f[4], f[5], O)
		local p = part(ff, "Fun", piece * CF(0, sz.Y / 2, 0), sz)
		p:SetAttribute("Kind", f[1])
		if f[1] == "toaster" then
			-- (10 Dec, the owner: "can yoou replace the toaster wiuth the new one I sent") their own model, when the kit has it
			-- (studio-tools/HuntToasterOwner.luau makes it): its body, and its lever, which HuntFun pushes down while it toasts
			cloneAt("hx_toasterowner", piece, p, "Body")
			cloneAt("hx_toasterlever", piece, p, "Lever")
			-- (29 Nov, props3) the two slices down in their slots (HuntFun pops them and hands one over)
			local mod = ServerStorage:FindFirstChild("PolishBackup") and ServerStorage.PolishBackup:FindFirstChild("HuntProps3Data")
			local D = if mod then (require(mod:Clone()) :: any) else nil
			if D then for i, v in D.TOASTER.toast_down do cloneAt("hx_toast", piece * CF(v), p, "Toast" .. i) end end
		end
		if f[1] == "grill" then
			-- (the vehicles session's barrel grill: its lid hangs on its own hinge line; its coals glow while the fire's on)
			cloneAt("hx_grilllid", piece * CF(-0.4, 3.0, -1.2), p, "Lid")
			local ember = cloneAt("hx_grillember", piece, p, "Ember")
			if ember then for _, d in ember:GetDescendants() do if d:IsA("BasePart") then d:SetAttribute("Seen", d.Transparency); d.Transparency = 1 end end end
		end
	end
	table.insert(out, ("%d fun props"):format(#(H.fun or {})))
	table.insert(out, ("%d seats"):format(seats(H, O, folder(hf, "Seats"))))
	table.insert(out, ("%d bouncy"):format(bouncy(H, O, folder(hf, "Bouncy"))))
	local sp = folder(hf, "Spawns")
	for i, s in H.spawns do
		local pos = O + V3(s[1], s[2] + 0.1, s[3])
		part(sp, "Spawn" .. i, CFrame.lookAt(pos, pos + V3(s[4], 0, s[5])), V3(4, 0.2, 4))
	end
	local ex = H.exit
	if ex then
		local e = part(hf, "Exit", CF(O + V3(ex.at[1], ex.at[2] + 3.0, ex.at[3])), V3(6, 6, 2))
		e:SetAttribute("Door", ex.door)
	end
	local bd = H.board
	if bd then
		local bp = part(hf, "Board", CFrame.lookAt(O + V3(bd.at[1] + 0.12, bd.at[2], bd.at[3]), O + V3(bd.at[1] + 5, bd.at[2], bd.at[3])), V3(bd.size[1], bd.size[2], 0.05))
		bp:SetAttribute("Kind", "board")
	end
	local z = H.zone
	local zp = part(hf, "Zone", CF(O + V3((z[1] + z[4]) / 2, (z[2] + z[5]) / 2, (z[3] + z[6]) / 2)), V3(z[4] - z[1], z[5] - z[2], z[6] - z[3]))
	zp:SetAttribute("Kind", "zone")
	hf.Parent = root
	-- the look: a zone in Map.Hub.LookZones (HubLife: whoever stands in it gets HubLook "hunt_house")
	local hub = map:FindFirstChild("Hub")
	local lz = hub and hub:FindFirstChild("LookZones")
	if hub and not lz then lz = folder(hub, "LookZones") end
	if lz then
		local o = lz:FindFirstChild(B.NAME .. "Look")
		if o then o:Destroy() end
		local p = zp:Clone(); p.Name = B.NAME .. "Look"; p:SetAttribute("Look", "hunt_house"); p:SetAttribute("Kind", nil)
		p.Parent = lz
	end
	return (if lobby then "THE HOUSE: " else B.NAME .. ": ") .. table.concat(out, ", ")
end

function B.check(): string
	local map = workspace:FindFirstChild("Map")
	local root = map and map:FindFirstChild(B.NAME)
	local hf = root and root:FindFirstChild("Hunt")
	if not hf then return "not built" end
	local out = {}
	for _, f in hf:GetChildren() do table.insert(out, f.Name .. " " .. #f:GetChildren()) end
	table.sort(out)
	local look = map:FindFirstChild("Hub") and map.Hub:FindFirstChild("LookZones") and map.Hub.LookZones:FindFirstChild("HuntHouseLook")
	return table.concat(out, ", ") .. (if look then "; look zone OK" else "; NO LOOK ZONE")
end

return B
