--!nocheck
-- edit-time tool (11 Dec 2026): swap single kit pieces for fixed ones IN PLACE, the way WeaponReUV.luau put the new UVs
-- on. The first use: the first-person audit's facet fixes (round ring sights instead of octagons on 20-odd guns, the
-- sniper family's 24-sided scopes, the Marble Shotgun's 32-sided bell) and the fused skins that were wound inside out
-- (the base banana's bananas, the kangaroo scales' cuff: Roblox culls by winding, they drew see-through).
-- The pack (one Model upload, built by scratch sight_pack.py the same way as tools/roblox/reuv_pack.py) holds per gun
-- "<key>~<piece>" (the fixed piece, UV'd to the 27 Nov standard) and "<key>~<piece>~old" (the live upload's piece,
-- read only for its size and centre: a piece whose bounds grew gets its part's Size and CFrame moved to match, so it
-- lands exactly where the builder put it). Every attribute, child (hat seats, NoWrap parts) and paint on a part stays.
-- A part whose mesh doesn't match the ~old piece's size is left alone and reported.
-- Then every other copy in the place (hub racks, displays, PolishBackup sets) whose mesh is the old one gets the same
-- swap, scaled to its own size (like WeaponReUV R.sweep).
-- usage (Edit, execute_luau):
--   local F = require(<this module>)            (or paste it as a chunk and call F.run)
--   print(F.run(packId, true))                  -- dry: what would change
--   print(F.run(packId))                        -- templates + skins + kit set, then the sweep
-- WrapUV parts: UV2Mesh is set to the new mesh (UV1Mesh, the old-UV switch, is left as it was).
local F = {}
local RS = game:GetService("ReplicatedStorage")
local IS = game:GetService("InsertService")

local function pb() return game.ServerStorage.PolishBackup end

local function strip(name: string): string
	name = string.gsub(name, "%.%d+$", "")
	local base = string.match(name, "^(.-)__[pnmsgwr]%x%x%x%x%x%x%x*%+?$")
	return base or name
end

-- the models a book key lives in (as WeaponReUV.targets)
local function targets(key: string)
	local out = {}
	local kit = pb().WeaponSets.kit:FindFirstChild("w_" .. key)
	if kit then table.insert(out, kit) end
	local wid, skin = string.match(key, "^([%w_]+)@([%w_]+)$")
	local lib = RS.JankfireWeapons
	if not wid then
		local live = lib:FindFirstChild("w_" .. key)
		if live and live:GetAttribute("Set") == "kit" and not live:GetAttribute("Skin") then table.insert(out, live) end
	else
		local live = lib:FindFirstChild("w_" .. wid)
		if live and live:GetAttribute("Skin") == skin then table.insert(out, live) end
		local sk = RS:FindFirstChild("JankfireSkins")
		local m = sk and sk:FindFirstChild(skin)
		if m and m:GetAttribute("Weapon") == wid then table.insert(out, m) end
	end
	return out
end

local function fits(a: Vector3, b: Vector3): boolean
	return (a - b).Magnitude <= 2e-3 * math.max(1, b.Magnitude)
end

-- the part p (its mesh is pair.old's) gets pair.new's mesh: scaled by p's own size against the pack's old piece, its
-- centre moved by the new piece's offset from the old one (the pack's pieces arrive axis-aligned in one frame)
local function apply(p: MeshPart, pair, dry: boolean?)
	local k = p.Size / pair.old.Size
	local dl = pair.old.CFrame:PointToObjectSpace(pair.new.Position) * k
	local size, cf = pair.new.Size * k, p.CFrame * CFrame.new(dl)
	if dry then return end
	if p:GetAttribute("WrapUV") and not p:GetAttribute("UV1Mesh") then p:SetAttribute("UV1Mesh", p.MeshId) end
	p:ApplyMesh(pair.new)
	p.Size = size; p.CFrame = cf
	if p:GetAttribute("WrapUV") then p:SetAttribute("UV2Mesh", p.MeshId) end
end

function F.run(id: number, dry: boolean?)
	local ok, pk = pcall(function() return IS:LoadAsset(id) end)
	if not ok then return "LOAD FAILED " .. tostring(pk) end
	local by = {}
	for _, d in pk:GetDescendants() do
		if not d:IsA("MeshPart") then continue end
		local key, rest = string.match(d.Name, "^(.-)~(.+)$")
		if not key then continue end
		local old = string.sub(rest, -4) == "~old"
		if old then rest = string.sub(rest, 1, -5) end
		local node = strip(rest)
		by[key] = by[key] or {}
		by[key][node] = by[key][node] or {}
		by[key][node][if old then "old" else "new"] = d
	end
	local lines, sweep, nApplied, nBad = {}, {}, 0, 0
	for key, nodes in by do
		local tg = targets(key)
		local a, bad = 0, {}
		for _, m in tg do
			for _, p in m:GetDescendants() do
				if not p:IsA("MeshPart") then continue end
				local pair = nodes[strip(p.Name)]
				if not (pair and pair.new and pair.old) then continue end
				if not fits(p.MeshSize, pair.old.MeshSize) then
					table.insert(bad, m.Name .. "." .. p.Name); continue
				end
				sweep[p.MeshId .. "|" .. strip(p.Name)] = pair
				apply(p, pair, dry)
				a += 1
			end
		end
		local want = 0
		for _ in nodes do want += 1 end
		nApplied += a; nBad += #bad
		table.insert(lines, ("%s: %d models, %d parts (%d pieces in pack)%s"):format(key, #tg, a, want,
			if #bad > 0 then ", SIZE MISMATCH " .. table.concat(bad, " ") else ""))
	end
	table.sort(lines)
	-- every other copy of an old mesh in the place
	local nSweep, i = 0, 0
	for _, root in { workspace, game.ServerStorage, RS } do
		for _, p in root:GetDescendants() do
			i += 1
			if i % 4000 == 0 then task.wait() end
			if not p:IsA("MeshPart") or p:IsDescendantOf(pk) then continue end
			local pair = sweep[p.MeshId .. "|" .. strip(p.Name)]
			if pair and fits(p.MeshSize, pair.old.MeshSize) then apply(p, pair, dry); nSweep += 1 end
		end
	end
	pk:Destroy()
	return ("%s%d template parts, %d size mismatches, %d more copies swept\n"):format(if dry then "(dry) " else "",
		nApplied, nBad, nSweep) .. table.concat(lines, "\n")
end

return F
