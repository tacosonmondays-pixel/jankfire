--!strict
-- JoinWeight (ServerStorage.PolishBackup.JoinWeight, 28 Nov 2026, the join-load session): what a joining client has to
-- download, and the two Edit-mode levers that make it smaller without changing the game. roblox/docs/PERFORMANCE.md
-- "Joining". Run from the command bar / execute_luau in Edit:
--   local m = game.ServerStorage.PolishBackup.JoinWeight:Clone(); local JW = require(m); m:Destroy()
--   JW.report()                -> a table of every map piece: instances, parts, meshes, meshes that still carry a hull
--   JW.box({ dry = true })     -> how many decorative meshes would go to CollisionFidelity Box, and which were kept
--   JW.box()                   -> do it, at most opts.limit (2,000) per call: call again until it says 0 left. Edit only
--                                 (a game script can't change CollisionFidelity). SLOW: on 29 Nov 22,279 in one call held
--                                 Studio for many minutes (Explorer reacts to every change); keep each call small.
--   JW.park("JankfieldHigh")   -> move a spare map out of the join (workspace.Map.<name> or Map.Hub.<name>) into
--                                 ServerStorage.MapSpares; JW.unpark(name) puts it back where it was; JW.parked() lists
-- WHY BOX: with StreamingEnabled off every client gets the whole Workspace and ReplicatedStorage at join, and each
-- MeshPart's collision shape (PhysicalConfigData) comes with it. On 27 Nov those hulls were 14.6 MB of the join (they
-- don't compress), while 22,962 of the place's 23,470 MeshParts collide with nothing, can't be hit by a ray and can't be
-- touched: the maps collide on their invisible Solid boxes. For such a part the shape is never used, so Box changes
-- nothing you see or play, and its hull data goes. Kept (left as they are), because code turns their collision on:
--   * anything in a rig (a Model with a Humanoid or an AnimationController): ragdolls, bots, mannequins;
--   * door parts (an attribute Shut: TrainingDoors, TheLot) and DoorBlock;
--   * unanchored parts that have mass (their mass comes from the shape);
--   * HOUSE HUNT's (anything with "Hunt" in its full name: Map.HuntHouse, ReplicatedStorage.JankfireHuntIntro;
--     HuntOutro turns CanQuery on for its lens) and the zombies kit (ReplicatedStorage.JankfireZmKit: ragdolls);
--   * opts.skip: more names to leave (a full-name substring each).
-- After a map rebuild or new skins, run box() again (JoinLoad.server warns in Studio Play when hulls come back).
-- BUT (4 Dec, the hub session): a builder that raycasts its own pieces must not find its spots on their collision. Box
-- turns a sofa's shape into its bounding box, so HubKit's K.seatsOn put the seats on the box tops and the rebuilt
-- hubs lost their sofa seats. So: place seats (and anything found by a ray down onto a kit piece) BEFORE box(), or from
-- the template's own attributes, never from the mesh's collision. Templates in ServerStorage.JankfireMeshes are boxed
-- too (their clones join Workspace at run time); a builder that turns a clone's collision or query on gets a box.
local ServerStorage = game:GetService("ServerStorage")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local JW = {}

local SKIP_ROOTS = { "Hunt", "ReplicatedStorage.JankfireZmKit", "ReplicatedStorage.ZoneCullHidden", "RBX_ASSISTANT",
	"JankfireMeshes.hh", "JankfireMeshes.hp", "JankfireMeshes.hx" } -- (HOUSE HUNT's kit templates: the house is built from them; hh2_ ... too, 4 Dec)

local function skipped(full: string, extra: { string }?): boolean
	for _, s in SKIP_ROOTS do if string.find(full, s, 1, true) then return true end end
	if extra then for _, s in extra do if string.find(full, s, 1, true) then return true end end end
	return false
end

local rigCache: { [Instance]: boolean } = {}
local function inRig(p: Instance): boolean
	local a = p.Parent
	while a and a ~= game do
		if a:IsA("Model") then
			local c = rigCache[a]
			if c == nil then
				c = a:FindFirstChildOfClass("Humanoid") ~= nil or a:FindFirstChildOfClass("AnimationController") ~= nil
				rigCache[a] = c
			end
			if c then return true end
		end
		a = a.Parent
	end
	return false
end

-- "box" = it can go to Box; "keep:<why>" = left on purpose; nil = not a decorative mesh (it collides, or is Box already)
local function verdict(d: Instance, extra: { string }?): string?
	if not d:IsA("MeshPart") then return nil end
	local m = d :: MeshPart
	if m.CanCollide or m.CanQuery or m.CanTouch then return nil end
	if m.CollisionFidelity == Enum.CollisionFidelity.Box then return nil end
	if not m.Anchored and not m.Massless then return "keep:mass" end
	if m:GetAttribute("Shut") ~= nil or m.Name == "DoorBlock" then return "keep:door" end
	if skipped(m:GetFullName(), extra) then return "keep:skip" end
	if inRig(m) then return "keep:rig" end
	return "box"
end

local function roots(): { Instance }
	return { workspace, ReplicatedStorage, ServerStorage } -- (ServerStorage: templates the server clones in at run time)
end

function JW.box(opts: any?): string
	opts = opts or {}
	rigCache = {}
	local n, kept, byWhy, byRoot = 0, 0, {}, {}
	local t0 = os.clock()
	local list = {}
	for _, root in roots() do
		for _, d in root:GetDescendants() do
			local v = verdict(d, opts.skip)
			if v == "box" then
				table.insert(list, d)
			elseif v then
				kept += 1
				byWhy[v] = (byWhy[v] or 0) + 1
			end
		end
	end
	local limit = if opts.dry then #list else math.min(#list, tonumber(opts.limit) or 2000)
	for i = 1, limit do
		local d = list[i]
		local full = d:GetFullName()
		local top = string.match(full, "^Workspace%.Map%.Hub%.[^.]+") or string.match(full, "^Workspace%.Map%.[^.]+")
			or string.match(full, "^ReplicatedStorage%.[^.]+") or string.match(full, "^ServerStorage%.[^.]+%.?[^.]*") or "other"
		byRoot[top] = (byRoot[top] or 0) + 1
		if not opts.dry then
			local ok = pcall(function() (d :: MeshPart).CollisionFidelity = Enum.CollisionFidelity.Box end)
			if ok then n += 1 end
			if i % 100 == 0 then task.wait() end
		end
	end
	if not opts.dry then
		local jl = game:GetService("ServerScriptService"):FindFirstChild("Jankfire")
		local s = jl and jl:FindFirstChild("JoinLoad")
		if s then s:SetAttribute("KeepHulls", kept) end
	end
	local rows = {}
	for k, v in byRoot do table.insert(rows, { k, v }) end
	table.sort(rows, function(a, b) return a[2] > b[2] end)
	local out = { ("%s %d decorative meshes to Box, %d left (%d kept: %s) in %.1f s"):format(if opts.dry then "WOULD SET" else "SET",
		if opts.dry then #list else n, if opts.dry then #list else #list - limit, kept, game:GetService("HttpService"):JSONEncode(byWhy), os.clock() - t0) }
	for i = 1, math.min(#rows, opts.max or 40) do table.insert(out, ("  %-48s %d"):format(rows[i][1], rows[i][2])) end
	return table.concat(out, "\n")
end

-- every map piece's weight on a joining client
function JW.report(): string
	rigCache = {}
	local pieces = {}
	local map = workspace:FindFirstChild("Map")
	local function weigh(inst: Instance, label: string)
		local n, parts, meshes, hulls = 0, 0, 0, 0
		for _, d in inst:GetDescendants() do
			n += 1
			if d:IsA("BasePart") then parts += 1 end
			if d:IsA("MeshPart") then
				meshes += 1
				if (d :: MeshPart).CollisionFidelity ~= Enum.CollisionFidelity.Box then hulls += 1 end
			end
		end
		table.insert(pieces, { label, n, parts, meshes, hulls })
	end
	if map then
		for _, c in map:GetChildren() do
			if c.Name == "Hub" then
				local loose = 0
				for _, h in c:GetChildren() do
					if #h:GetDescendants() >= 200 then weigh(h, "Map.Hub." .. h.Name) else loose += 1 + #h:GetDescendants() end
				end
				table.insert(pieces, { "Map.Hub (small folders)", loose, 0, 0, 0 })
			else
				weigh(c, "Map." .. c.Name)
			end
		end
	end
	for _, c in ReplicatedStorage:GetChildren() do weigh(c, "ReplicatedStorage." .. c.Name) end
	table.sort(pieces, function(a, b) return a[2] > b[2] end)
	local tot = { 0, 0, 0, 0 }
	local out = {}
	for _, p in pieces do
		for k = 1, 4 do tot[k] += p[k + 1] end
		if p[2] >= 100 then table.insert(out, ("  %-44s inst %6d  parts %6d  meshes %5d  hulls %5d"):format(p[1], p[2], p[3], p[4], p[5])) end
	end
	table.insert(out, 1, ("JOIN: %d instances, %d parts, %d meshes, %d meshes with a hull (Workspace.Map + ReplicatedStorage)"):format(tot[1], tot[2], tot[3], tot[4]))
	return table.concat(out, "\n")
end

-- spare maps out of the join ----------------------------------------------------------
local function spares(): Folder
	local f = ServerStorage:FindFirstChild("MapSpares")
	if not f then
		f = Instance.new("Folder")
		f.Name = "MapSpares"
		f:SetAttribute("Note", "Maps kept out of the join (JoinWeight.park). JoinWeight.unpark(name) puts one back where it was.")
		f.Parent = ServerStorage
	end
	return f :: Folder
end

function JW.park(name: string): string
	local map = workspace:FindFirstChild("Map")
	if not map then return "no workspace.Map" end
	local m = map:FindFirstChild(name)
	local from = "Map"
	if not m and map:FindFirstChild("Hub") then m = map.Hub:FindFirstChild(name); from = "Map.Hub" end
	if not m then return "no Map." .. name .. " or Map.Hub." .. name end
	if spares():FindFirstChild(name) then return "MapSpares already has a " .. name end
	local n = #m:GetDescendants()
	m:SetAttribute("ParkedFrom", from)
	m:SetAttribute("ParkedAt", os.date("!%Y-%m-%d %H:%M UTC"))
	m.Parent = spares()
	return ("parked %s.%s (%d instances) in ServerStorage.MapSpares"):format(from, name, n)
end

function JW.unpark(name: string): string
	local m = spares():FindFirstChild(name)
	if not m then return "MapSpares has no " .. name end
	local from = m:GetAttribute("ParkedFrom")
	local map = workspace:FindFirstChild("Map")
	local dest = if from == "Map.Hub" then map and map:FindFirstChild("Hub") else map
	if not dest then return "nowhere to put it back (" .. tostring(from) .. ")" end
	m:SetAttribute("ParkedFrom", nil)
	m:SetAttribute("ParkedAt", nil)
	m.Parent = dest
	return ("put %s back in %s"):format(name, tostring(from))
end

function JW.parked(): string
	local out = {}
	for _, m in spares():GetChildren() do
		table.insert(out, ("%s (from %s, %s, %d instances)"):format(m.Name, tostring(m:GetAttribute("ParkedFrom")),
			tostring(m:GetAttribute("ParkedAt")), #m:GetDescendants()))
	end
	return if #out > 0 then table.concat(out, "\n") else "nothing parked"
end

return JW
