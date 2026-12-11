--!nocheck
-- studio-tools/HuntToasterOwner.luau (hunt-mode, 10 Dec 2026): THE HOUSE's toaster is the owner's own model (the owner:
-- "can yoou replace the toaster wiuth the new one I sent"). Run in Studio, Edit mode (SurfaceAppearance maps can only
-- be set there), with execute_luau; it returns a report. Run it again after any re-import of the hunthouse kit.
--
-- The source file (Toaster_LowPoly.fbx, 468 tris, 11 pieces, a 512 px colour/roughness/metal map each) is the owner's
-- own work ("I made it": no credit line) and stays in the vault (Documents\JANKFIRE Vault\Assets\owner-toaster-11dec),
-- never in git, like our other binaries. Its build there (the hunt-mode scratchpad's
-- toaster_build.py): ONE uniform scale 0.6294 (its top plate at the old toaster's 1.265), turned +90 about up so the
-- lever is on the +x end like the old one's, the origin at the base's bottom under the body's middle; the right slice
-- dropped (both slots clone the left one). The meshes went up as one Model, the maps as Images (all plain noise).
--
-- It makes three kit models (Kit "hunthouse", so HuntBuild's templates() copies them into HuntTemplates) in
-- ServerStorage.JankfireMeshes and HuntTemplates, each sitting at its own origin:
--   hx_toasterowner  the body (back panel, base, body, lever groove, slot insides, top plate), origin = the toaster's
--   hx_toasterlever  the lever's paddle, origin = the toaster's (HuntFun pushes it down 0.42 while it toasts)
--   hx_toast         one slice (crust + crumb), origin = its middle (replaces the drawn one; that one is kept once as
--                    ServerStorage.PolishBackup.hx_toast_drawn)
-- then, in every built house (each Fun part with Kind "toaster"), puts Body, Lever and Toast1/Toast2 under the anchor
-- the way HuntBuild does, the slices at HuntProps3Data's TOASTER.toast_down, and sets PolishBackup.HuntProps3Data's
-- TOASTER row to the same numbers as git.
local InsertService = game:GetService("InsertService")
local ServerStorage = game:GetService("ServerStorage")
local SES = game:GetService("ScriptEditorService")

local MESH = 113463290682112
-- colour, roughness, metalness (Image assets)
local MAPS = {
	Toaster_BackPanel = { 90262115751632, 133928772605330, 131325670322847 },
	Toaster_Base = { 112036187422342, 73864810647434, 125837831360112 },
	Toaster_Body = { 101246720711004, 93231607290249, 113694081327585 },
	Toaster_LeverGroove = { 111799441910490, 112030846328823, 126610851276786 },
	Toaster_LeverHandle = { 113725173406375, 105783301158282, 74406535374299 },
	Toaster_SlotInterior = { 83475967153227, 138920734441477, 72355462141608 },
	Toaster_TopPlate = { 106510245662092, 99151826330348, 112423914669751 },
	hx_toast_Crumb = { 87641953530721, 71136373702938, 91045080141913 },
	hx_toast_Crust = { 117371347754168, 119430697800464, 75398958487771 },
}
-- each piece's bounding-box middle and size, from the toaster's origin (the build's json)
local MID = {
	Toaster_BackPanel = Vector3.new(-0.6608, 0.6451, 0), Toaster_Base = Vector3.new(-0.0189, 0.0881, 0),
	Toaster_Body = Vector3.new(0, 0.7017, 0), Toaster_LeverGroove = Vector3.new(0.6589, 0.4846, 0),
	Toaster_LeverHandle = Vector3.new(0.7867, 0.8056, 0), Toaster_SlotInterior = Vector3.new(0, 1.1848, 0),
	Toaster_TopPlate = Vector3.new(0, 1.2461, 0), hx_toast_Crumb = Vector3.new(0, 1.4381, 0.258),
	hx_toast_Crust = Vector3.new(0, 1.4381, 0.258),
}
local SIZE = {
	Toaster_BackPanel = Vector3.new(0.0629, 0.9126, 1.1077), Toaster_Base = Vector3.new(1.3972, 0.1762, 1.2965),
	Toaster_Body = Vector3.new(1.3216, 1.051, 1.2587), Toaster_LeverGroove = Vector3.new(0.0189, 0.5664, 0.1888),
	Toaster_LeverHandle = Vector3.new(0.2769, 0.2014, 0.3902), Toaster_SlotInterior = Vector3.new(0.8521, 0.1038, 0.7514),
	Toaster_TopPlate = Vector3.new(1.0573, 0.0378, 0.9944), hx_toast_Crumb = Vector3.new(0.6294, 0.3965, 0.1825),
	hx_toast_Crust = Vector3.new(0.7678, 0.535, 0.1762),
}
local TOAST_MID = Vector3.new(0, 1.4381, 0.258) -- (the slice as the file has it, popped up: hx_toast's origin)
local BODY = { "Toaster_BackPanel", "Toaster_Base", "Toaster_Body", "Toaster_LeverGroove", "Toaster_SlotInterior", "Toaster_TopPlate" }
local LEVER = { "Toaster_LeverHandle" }
local TOAST = { "hx_toast_Crust", "hx_toast_Crumb" }
local TOAST_DOWN = { Vector3.new(0, 0.98, 0.258), Vector3.new(0, 0.98, -0.258) }
local DATA_ROW = "\tTOASTER = { slots = { Vector3.new(0, 1.265, 0.258), Vector3.new(0, 1.265, -0.258) }, toast_down = { Vector3.new(0, 0.98, 0.258), Vector3.new(0, 0.98, -0.258) }, pop = 0.5, lever = Vector3.new(0.787, 0.806, 0), lever_travel = 0.42 },"

-- (Roblox's glTF import turned the whole file 180 degrees about up: the lever came in on -x and the slice at z -0.258.
-- FLIP turns each piece back about the file's origin, its mesh with it)
local FLIP = CFrame.Angles(0, math.pi, 0)
local out = {}
local box = InsertService:LoadAsset(MESH)
local src = {}
for _, d in box:GetDescendants() do if d:IsA("MeshPart") then src[d.Name] = d end end
local worst = 0
local function piece(n: string, at: Vector3): MeshPart
	local s = src[n]
	if not s then error("no mesh " .. n .. " in the uploaded model") end
	local p = s:Clone()
	for _, c in p:GetChildren() do c:Destroy() end
	local cf = FLIP * s.CFrame
	worst = math.max(worst, (p.Size - SIZE[n]).Magnitude, (cf.Position - MID[n]).Magnitude)
	p.Name = n
	p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.CastShadow = true; p.Massless = true
	p.Color = Color3.new(1, 1, 1); p.Material = Enum.Material.Plastic
	local sa = Instance.new("SurfaceAppearance")
	local m = MAPS[n]
	for i, prop in { "ColorMap", "RoughnessMap", "MetalnessMap" } do
		if not pcall(function() sa[prop .. "Content"] = Content.fromAssetId(m[i]) end) then sa[prop] = "rbxassetid://" .. m[i] end
	end
	sa.Parent = p
	p.CFrame = CFrame.new(-at) * cf
	return p
end
local function kit(name: string, names: { string }, at: Vector3): Model
	local m = Instance.new("Model"); m.Name = name
	for _, n in names do piece(n, at).Parent = m end
	m:SetAttribute("AssetId", MESH); m:SetAttribute("Kit", "hunthouse"); m:SetAttribute("FileFrame", true)
	m.WorldPivot = CFrame.new()
	return m
end
local made = { hx_toasterowner = kit("hx_toasterowner", BODY, Vector3.zero), hx_toasterlever = kit("hx_toasterlever", LEVER, Vector3.zero),
	hx_toast = kit("hx_toast", TOAST, TOAST_MID) }
box:Destroy()
table.insert(out, ("meshes in (worst size/place miss %.3f)"):format(worst))

local lib = ServerStorage:FindFirstChild("JankfireMeshes")
local tf = ServerStorage:FindFirstChild("HuntTemplates")
local pb = ServerStorage:FindFirstChild("PolishBackup")
for name, m in made do
	for _, home in { lib, tf } do
		if home then
			local old = home:FindFirstChild(name)
			if old then
				if name == "hx_toast" and home == lib and pb and not pb:FindFirstChild("hx_toast_drawn") then
					local b = old:Clone(); b.Name = "hx_toast_drawn"; b.Parent = pb
				end
				old:Destroy()
			end
			m:Clone().Parent = home
		end
	end
end
table.insert(out, ("kit models in JankfireMeshes %s, HuntTemplates %s"):format(tostring(lib ~= nil), tostring(tf ~= nil)))

-- HuntBuild's cloneAt: a template's parts placed at a frame, as one model with that pivot
local function cloneAt(tpl: Model, cf: CFrame, into: Instance, as: string): Model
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
local n = 0
for _, root in { workspace, ServerStorage } do
	for _, a in root:GetDescendants() do
		if a:IsA("BasePart") and a.Name == "Fun" and a:GetAttribute("Kind") == "toaster" then
			local at = a.CFrame * CFrame.new(0, -a.Size.Y / 2, 0)
			for _, x in { "Toast1", "Toast2", "Body", "Lever" } do local o = a:FindFirstChild(x); if o then o:Destroy() end end
			cloneAt(made.hx_toasterowner, at, a, "Body")
			cloneAt(made.hx_toasterlever, at, a, "Lever")
			for i, v in TOAST_DOWN do cloneAt(made.hx_toast, at * CFrame.new(v), a, "Toast" .. i) end
			n += 1
			-- the drawn toaster's body: its own kit MeshPart in the house's Shell (hp_furn183 in hunt_furn36), right on the
			-- anchor and no bigger than a toaster; out of the Shell and the kit library both (once kept as
			-- PolishBackup.toaster_drawn). Its band, dial, foot and lever were merged into the house's chrome and dark
			-- meshes (hp_furn159, hp_furn36): those go with the hp_furn patch, W.swap("HuntHouse", B.FURN_TOASTER)
			-- (hunt_furn37, props3 OWNER_TOASTER), which has no body either (this then finds nothing)
			local house = a:FindFirstAncestor("HuntHouse") or a.Parent and a.Parent.Parent and a.Parent.Parent.Parent
			local shell = house and house:FindFirstChild("Shell")
			for _, p in (if shell then shell:GetDescendants() else {}) do
				if p:IsA("MeshPart") and string.sub(p.Name, 1, 7) == "hp_furn" then
					local rel = a.CFrame:PointToObjectSpace(p.Position)
					if math.abs(rel.X) < 0.35 and math.abs(rel.Z) < 0.35 and math.abs(rel.Y) < 0.4 and p.Size.Magnitude < 3 then
						if pb and not pb:FindFirstChild("toaster_drawn") then local b = p:Clone(); b.Name = "toaster_drawn"; b.Parent = pb end
						local kitLib = lib and lib:FindFirstChild(p.Parent.Name)
						local twin = kitLib and kitLib:FindFirstChild(p.Name)
						if twin then twin:Destroy() end
						table.insert(out, "drawn toaster out: " .. p.Name)
						p:Destroy()
					end
				end
			end
		end
	end
end
table.insert(out, n .. " toasters swapped")

local mod = pb and pb:FindFirstChild("HuntProps3Data")
if mod then
	local text = string.gsub(mod.Source, "\r\n", "\n")
	local x, y = string.find(text, "\tTOASTER = {[^\n]*\n")
	if x then
		text = string.sub(text, 1, x - 1) .. DATA_ROW .. "\n" .. string.sub(text, y + 1)
		SES:UpdateSourceAsync(mod, function() return text end)
		table.insert(out, "HuntProps3Data TOASTER row set")
	else
		table.insert(out, "HuntProps3Data: no TOASTER row found")
	end
end
return table.concat(out, "; ")
