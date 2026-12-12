--!strict
-- the client half of the movement-clip lock (shared/DefaultAnims, server/BodySize; docs/AVATARS.md). the avatar
-- loader's custom pack reaches this client a frame before the server's fix (measured 12 Dec: pack at 0.11 s, Roblox's
-- clips at 0.13 s), and Animate started the pack's idle in that frame and played its whole ~3 s loop. so this client
-- puts Roblox's clips back into its own body's Animate the moment they arrive; and if Animate already started one of
-- the pack's clips (it ran first), it stops that clip and restarts Animate, which then loads Roblox's
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local DefaultAnims = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("DefaultAnims"))

local lp = Players.LocalPlayer

local function spawned(ch: Model)
	local t0 = os.clock()
	local wrong: { [string]: boolean } = {}
	task.spawn(DefaultAnims.guard, ch, function(_slot: string, old: string)
		local n = string.match(old, "%d+$")
		if n then wrong[n] = true end
	end)
	-- (the first 3 s of the life only: a pack clip Animate started before the guard ran)
	task.spawn(function()
		while ch.Parent and lp.Character == ch and os.clock() - t0 < 3 do
			if next(wrong) then
				local hum = ch:FindFirstChildOfClass("Humanoid")
				local animator = hum and hum:FindFirstChildOfClass("Animator")
				if animator then
					local stopped = false
					for _, t in animator:GetPlayingAnimationTracks() do
						local n = t.Animation and string.match(t.Animation.AnimationId, "%d+$")
						if n and wrong[n] then t:Stop(0.1); stopped = true end
					end
					local animate = ch:FindFirstChild("Animate")
					if stopped and animate and animate:IsA("BaseScript") and animate.Enabled then
						animate.Enabled = false
						animate.Enabled = true
					end
				end
			end
			task.wait(0.05)
		end
	end)
end

lp.CharacterAdded:Connect(spawned)
if lp.Character then task.spawn(spawned, lp.Character) end
