--!strict
-- JoinLoad (28 Nov 2026): the server's half of the join screen (ReplicatedFirst.JankLoading). It writes the attribute
-- Expect on that script: how many instances a joining client is about to receive (Workspace + ReplicatedStorage), so
-- the screen's bar follows the real download. Counted once at start, then kept by adding and removing (cheap), and
-- written when it moves by 1% or every 10 s. roblox/docs/PERFORMANCE.md "Joining".
-- In Studio it also warns when decorative meshes carry collision shapes again (a rebuilt map, new skins): every
-- MeshPart with CanCollide, CanQuery and CanTouch off should be CollisionFidelity Box, because a hull is sent to every
-- client at join and nothing uses it. The fix is one call in Edit: ServerStorage.PolishBackup.JoinWeight's box().
local ReplicatedFirst = game:GetService("ReplicatedFirst")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local loader = ReplicatedFirst:FindFirstChild("JankLoading")
if loader then
	local n = #workspace:GetDescendants() + #ReplicatedStorage:GetDescendants()
	local function up() n += 1 end
	local function down() n -= 1 end
	workspace.DescendantAdded:Connect(up)
	workspace.DescendantRemoving:Connect(down)
	ReplicatedStorage.DescendantAdded:Connect(up)
	ReplicatedStorage.DescendantRemoving:Connect(down)
	loader:SetAttribute("Expect", n)
	task.spawn(function()
		local written, at = n, os.clock()
		while true do
			task.wait(1)
			if math.abs(n - written) > written * 0.01 or (n ~= written and os.clock() - at > 10) then
				written, at = n, os.clock()
				loader:SetAttribute("Expect", n)
			end
		end
	end)
end

if RunService:IsStudio() then
	task.defer(function()
		local heavy, ex = 0, nil
		for _, root in { workspace, ReplicatedStorage } do
			for _, d in root:GetDescendants() do
				if d:IsA("MeshPart") and not d.CanCollide and not d.CanQuery and not d.CanTouch
					and (d.Anchored or d.Massless) and d.CollisionFidelity ~= Enum.CollisionFidelity.Box then
					heavy += 1
					ex = ex or d
				end
			end
		end
		-- (some are kept on purpose: rigs, doors, HOUSE HUNT's; JoinWeight lists those. warn only past a handful)
		local keep = tonumber(script:GetAttribute("KeepHulls")) or 0
		if heavy > keep + 50 then
			warn(("[JoinLoad] %d decorative meshes carry collision shapes (sent to every client at join), e.g. %s. In Edit: require(ServerStorage.PolishBackup.JoinWeight:Clone()).box()"):format(
				heavy, ex and ex:GetFullName() or "?"))
		end
	end)
end
