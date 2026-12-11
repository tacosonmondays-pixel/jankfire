--!strict
-- GUN INK (11 Dec 2026, the owner: "how about can you add both outline and shading but let players disable or enable
-- one both or none"). Two comic layers on the guns you see, each its own setting (SETTINGS > GRAPHICS > DETAIL):
--   GUN OUTLINE (gfx.inkLine): an inverted hull round the gun, thicker on its shadow side, solid at the stock and
--     breaking into shrinking round dots towards the muzzle.
--   GUN SHADING (gfx.inkShade): halftone dots printed on the gun's own faces, more and bigger where it is darker.
-- Baked per gun by tools/roblox/gun_ink.py (pictures: gun_ink_pics.py); studio-tools/InkBook.luau builds
-- ReplicatedStorage.JankfireInk.<gun> in Edit (the pieces and their pictures: SurfaceAppearance maps can only be set
-- there). roblox/docs/GUN-INK.md has the whole story.
-- Where: your viewmodel (the "fp" pieces, baked for the first-person eye) and every third-person gun, TPGun / TPGun2
-- (the "tp" pieces: yours from outside and other players'). Hub racks and menu previews stay plain.
-- Each piece rides the moving part it was baked for (mag, charge, pump, slide...: welded to that node's biggest piece,
-- from both rest poses, so a piece put on mid-reload still sits right) and hides with it (Hide: a dropped mag; your
-- own third-person gun in first person: its LocalTransparencyModifier).
-- Fades, on Transparency (Arsenal and ThirdPerson own the pieces' LocalTransparencyModifier and write it each frame):
--   your viewmodel's ink fades out as you aim (Settings.live.aim): the outline, and all its dots too (baked for the
--   hip eye, the gun's back face came up big and dotted right under the sights)
--   a third-person gun's shading fades out from 10 to 13 studs from the camera (further off the dots only speckle);
--   its outline from 90 to 110 (a few pixels there)
-- A skin (a model of its own: the model's Skin attribute) stays plain for now; a wrap paints the gun under the ink
-- (the pieces are NoWrap). A layer turned off is removed, not hidden: nothing of it is left to draw.
-- Studio test hook: shared.GunInk (counts, guns, refresh).
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Settings = require(script.Parent:WaitForChild("Settings")) :: any
local VM = require(script.Parent:WaitForChild("Viewmodel")) :: any

local cam = workspace.CurrentCamera
local AIM0, AIM1 = 0.2, 0.65 -- (Settings.live.aim: the fp ink fades out between these)
local SH0, SH1 = 10, 13 -- (studs: a third-person gun's shading fades out between these)
local LN0, LN1 = 90, 110 -- (and its outline)

type Piece = { part: BasePart, carrier: BasePart, layer: string, aimFade: boolean, tr: number, hide: boolean }
type Gun = { model: Model, root: BasePart, fp: boolean, gun: string, pieces: { Piece }, ink: Folder? }

local guns: { [Model]: Gun } = {}
local on = { A = true, D = true }

local function sstep(a: number, b: number, x: number): number
	local t = math.clamp((x - a) / (b - a), 0, 1)
	return t * t * (3 - 2 * t)
end

-- a piece's node, as the bake named it (lower case; GunParts' nodeOf)
local function nodeOf(d: BasePart): string
	local nd = d:GetAttribute("WrapNode")
	local n = string.lower(if type(nd) == "string" then nd else (string.match(d.Name, "^(.-)__") or d.Name))
	return (string.gsub(n, "_wz%a+$", ""))
end

-- the gun's own pieces (the template's: they carry WrapNode; not the hands, a hat or a duo's other gun)
local function carriers(m: Model, root: BasePart, groups: { [string]: boolean }): { [string]: BasePart }
	local best: { [string]: BasePart } = {}
	local vol: { [string]: number } = {}
	for _, d in m:GetChildren() do
		if not d:IsA("BasePart") or d == root or d:GetAttribute("WrapNode") == nil then continue end
		local n = nodeOf(d)
		local g = if groups[n] then n else "body"
		local v = d.Size.X * d.Size.Y * d.Size.Z
		if not vol[g] or v > vol[g] then best[g] = d; vol[g] = v end
		-- (its rest pose against the root: GunParts.attach stamps it as it welds the fresh model; a gun it never
		-- welded takes its pose now)
		if d:GetAttribute("InkRest") == nil then d:SetAttribute("InkRest", root.CFrame:ToObjectSpace(d.CFrame)) end
	end
	return best
end

local function clearLayer(G: Gun, layer: string?)
	for i = #G.pieces, 1, -1 do
		local P = G.pieces[i]
		if layer == nil or P.layer == layer then P.part:Destroy(); table.remove(G.pieces, i) end
	end
end

-- put one layer's pieces on a gun
local function addLayer(G: Gun, layer: string)
	local lib = ReplicatedStorage:FindFirstChild("JankfireInk")
	local src = lib and lib:FindFirstChild(G.gun)
	if not src then return end
	local m, root = G.model, G.root
	local k = m:GetAttribute("K")
	if type(k) ~= "number" then return end
	local view = if G.fp then "fp" else "tp"
	local groups: { [string]: boolean } = {}
	for _, p in src:GetChildren() do
		local g = p:GetAttribute("Group")
		if type(g) == "string" and g ~= "body" and g ~= "sight" then groups[g] = true end
	end
	local car = carriers(m, root, groups)
	if not G.ink or not G.ink.Parent then
		local f = Instance.new("Folder")
		f.Name = "Ink"
		f.Parent = m
		G.ink = f
	end
	for _, p in src:GetChildren() do
		if not p:IsA("BasePart") or p:GetAttribute("Layer") ~= layer or p:GetAttribute("View") ~= view then continue end
		local g = p:GetAttribute("Group")
		local c = car[if g == "sight" then "body" else g]
		local at, size = p:GetAttribute("At"), p:GetAttribute("S")
		local rest = c and c:GetAttribute("InkRest")
		if not c or typeof(at) ~= "CFrame" or typeof(size) ~= "Vector3" or typeof(rest) ~= "CFrame" then continue end
		local h = p:Clone()
		h.Size = size * k
		local inkRest = CFrame.new(at.Position * k) * at.Rotation
		h.CFrame = c.CFrame * rest:Inverse() * inkRest
		local wd = Instance.new("Weld")
		wd.Part0 = c; wd.Part1 = h; wd.C0 = rest:Inverse() * inkRest; wd.Parent = h
		h.Transparency = 1 -- (the first step shows it)
		h.Parent = G.ink
		table.insert(G.pieces, { part = h, carrier = c, layer = layer,
			aimFade = G.fp, tr = 1, hide = false })
	end
end

local function track(m: Model, fp: boolean)
	if guns[m] then return end
	local root = m.PrimaryPart
	local gun = m:GetAttribute("Gun")
	if not root or type(gun) ~= "string" or m:GetAttribute("Skin") ~= nil then return end
	local lib = ReplicatedStorage:FindFirstChild("JankfireInk")
	if not (lib and lib:FindFirstChild(gun)) then return end
	local G: Gun = { model = m, root = root, fp = fp, gun = gun, pieces = {}, ink = nil }
	guns[m] = G
	carriers(m, root, {}) -- (every piece's rest pose now, whether a layer is on yet or not)
	for layer, isOn in on do
		if isOn then addLayer(G, layer) end
	end
end

local function setLayer(layer: string, want: boolean)
	if on[layer] == want then return end
	on[layer] = want
	for _, G in guns do
		if want then addLayer(G, layer) else clearLayer(G, layer) end
	end
end
Settings.watch("gfx.inkLine", function(v: any) setLayer("A", v ~= false) end)
Settings.watch("gfx.inkShade", function(v: any) setLayer("D", v ~= false) end)

-- the guns to ink: your viewmodel, and every body's third-person gun (and a duo's second, inside it)
local scanT = 0
local function scan()
	local vm = VM.model
	if vm and vm.Parent then track(vm, true) end
	for _, pl in Players:GetPlayers() do
		local ch = pl.Character
		local tg = ch and ch:FindFirstChild("TPGun")
		if tg and tg:IsA("Model") then
			track(tg, false)
			local t2 = tg:FindFirstChild("TPGun2")
			if t2 and t2:IsA("Model") then track(t2, false) end
		end
	end
end

local function step(dt: number)
	scanT -= dt
	if scanT <= 0 then scanT = 0.25; scan() end
	local L = Settings.live
	local aim = sstep(AIM0, AIM1, (L and L.aim) or 0)
	local cp = cam.CFrame.Position
	for m, G in guns do
		if not m.Parent or not G.root.Parent then guns[m] = nil; continue end
		if #G.pieces == 0 then continue end
		local fSh, fLn = 0, 0
		if not G.fp then
			local d = (G.root.Position - cp).Magnitude
			fSh, fLn = sstep(SH0, SH1, d), sstep(LN0, LN1, d)
		end
		for _, P in G.pieces do
			local c = P.carrier
			local f
			if G.fp then f = if P.aimFade then aim else 0
			else f = if P.layer == "D" then fSh else fLn end
			local ct = c.Transparency
			if ct >= 0.99 or not c.Parent then f = 1 elseif ct > f then f = ct end
			if f ~= P.tr then P.tr = f; P.part.Transparency = f end
			local h = c:GetAttribute("Hide") == true
			if G.fp then
				-- (Arsenal hides the viewmodel's pieces by Hide, and all of them in third person, itself)
				if h ~= P.hide then P.hide = h; P.part:SetAttribute("Hide", if h then true else nil) end
			else
				local ltm = c.LocalTransparencyModifier
				if h then ltm = 1 end
				if P.part.LocalTransparencyModifier ~= ltm then P.part.LocalTransparencyModifier = ltm end
			end
		end
	end
end
-- (after the viewmodel and the third-person bodies have moved and set their pieces this frame)
RunService:BindToRenderStep("GunInk", Enum.RenderPriority.Camera.Value + 50, step)

shared.GunInk = {
	guns = guns,
	counts = function(): { [string]: number }
		local n = { guns = 0, pieces = 0, shown = 0 }
		for _, G in guns do
			n.guns += 1
			for _, P in G.pieces do
				n.pieces += 1
				if P.tr < 0.99 then n.shown += 1 end
			end
		end
		return n
	end,
	refresh = function() -- (Studio: after InkBook rebuilt JankfireInk)
		for _, G in guns do clearLayer(G, nil) end
		table.clear(guns)
		scan()
	end,
}
