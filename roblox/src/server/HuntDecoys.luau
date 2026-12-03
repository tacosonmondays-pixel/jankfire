--!strict
-- HOUSE HUNT's decoys (3 Dec 2026, the owner: "Make sure those props can be found on the map so it's not so obvious
-- because I'm sure people can memorize maps!"). Every prop the PROP GUN can make you (HuntConfig map def `props`: the
-- items kit's hpg_ pieces) also stands round the house as real decor: the same model at the same size. Which copies stand
-- where changes every round: the map's Hunt.Decoys markers (HuntBuild, from the layout's pool: hunt_decoys.py, each spot on
-- its floor, its back to a wall, clear of doors, windows and furniture, every gate at 0 for any subset) and, per prop, a
-- random 40-65% of them gets a copy (Hunt.DecoyProps). A disguised hider is one more copy among them.
--   HuntDecoys.shuffle(model)   a fresh set (HuntProps.wire calls it: the lobby's house once, each round's copy at its start)
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any

local HuntDecoys = {}

local function kit(): Instance?
	return ReplicatedStorage:FindFirstChild(HC.INTRO and HC.INTRO.kit or "")
end

function HuntDecoys.shuffle(model: Instance): number
	local hf = model:FindFirstChild("Hunt")
	local df = hf and hf:FindFirstChild("Decoys")
	if not (hf and df) then return 0 end
	local old = hf:FindFirstChild("DecoyProps")
	if old then old:Destroy() end
	local k = kit()
	if not k then return 0 end
	local by: { [string]: { BasePart } } = {}
	for _, m in df:GetChildren() do
		local p = m:GetAttribute("Prop")
		if m:IsA("BasePart") and type(p) == "string" then
			by[p] = by[p] or {}
			table.insert(by[p], m)
		end
	end
	local out = Instance.new("Folder")
	out.Name = "DecoyProps"
	local rng = Random.new()
	local n = 0
	for prop, list in by do
		local src = k:FindFirstChild(prop)
		if not (src and src:IsA("Model")) then continue end
		for i = #list, 2, -1 do local j = rng:NextInteger(1, i); list[i], list[j] = list[j], list[i] end
		local take = math.clamp(math.floor(#list * rng:NextNumber(0.4, 0.65) + 0.5), 1, #list)
		for i = 1, take do
			local mk = list[i]
			local c = src:Clone()
			c.Name = prop
			c:SetAttribute("Decoy", true)
			for _, d in c:GetDescendants() do
				if d:IsA("BasePart") then
					-- (kit space: the piece stands on y 0 round its own origin; the marker is its spot's floor, turned)
					d.CFrame = mk.CFrame * d.CFrame
					d.Anchored = true; d.CanCollide = true; d.CanQuery = true; d.CanTouch = false
				end
			end
			c.WorldPivot = mk.CFrame
			c.Parent = out
			n += 1
		end
	end
	out.Parent = hf
	return n
end

return HuntDecoys
