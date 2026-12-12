--!strict
-- Roblox's own movement clips for everyone (12 Dec 2026, the owner: "can we lock it to default running and jumping
-- animations I have a custom to jump and in game my legs do like a spin"). Doc: docs/AVATARS.md.
-- IDS: the R15 clips the engine writes into a body's Animate for an animation field of 0 (measured 12 Dec; idle's second
-- clip is the look-around). guard(ch): from the moment the body exists, any clip in one of those Animate slots that
-- isn't Roblox's own is put back. the server runs it on every player's body (server/BodySize: what everyone else
-- sees); the player's own client runs it on its own body too (client_root/DefaultAnims), because the avatar loader's
-- pack reaches the client a frame before the server's fix, and Animate started the pack's idle from it (it played its
-- whole ~3 s loop after every spawn)
local DefaultAnims = {}

DefaultAnims.IDS = {
	idle = { 507766388, 507766666 }, walk = { 913402848 }, run = { 913376220 }, jump = { 507765000 },
	fall = { 507767968 }, climb = { 507765644 }, swim = { 913384386 }, swimidle = { 913389285 },
} :: { [string]: { number } }

function DefaultAnims.isDefault(slot: string, animationId: string): boolean
	local ids = DefaultAnims.IDS[slot]
	if not ids then return true end
	local n = tonumber(string.match(animationId, "%d+$") or "")
	for _, id in ids do if n == id then return true end end
	return false
end

-- watch one body's Animate (R15 only: an R6 body's Animate holds the R6 clips, which are Roblox's own already). yields
-- until the Humanoid and Animate exist (5 s at most each). fixed(slot, oldId): told about each clip it put back
function DefaultAnims.guard(ch: Model, fixed: ((string, string) -> ())?)
	local hum = ch:FindFirstChildOfClass("Humanoid") or ch:WaitForChild("Humanoid", 5)
	if not hum or not hum:IsA("Humanoid") or hum.RigType ~= Enum.HumanoidRigType.R15 then return end
	local an = ch:FindFirstChild("Animate") or ch:WaitForChild("Animate", 5)
	if not an or not ch.Parent then return end
	local watched: { [Instance]: boolean } = {}
	local function fix(x: Instance)
		if not x:IsA("Animation") then return end
		local a = x :: Animation
		local slot = a.Parent
		if not slot or slot.Parent ~= an or not DefaultAnims.IDS[slot.Name] then return end
		if not watched[a] then
			watched[a] = true
			a:GetPropertyChangedSignal("AnimationId"):Connect(function() fix(a) end)
		end
		if not DefaultAnims.isDefault(slot.Name, a.AnimationId) then
			local old = a.AnimationId
			local ids = DefaultAnims.IDS[slot.Name]
			a.AnimationId = "rbxassetid://" .. tostring(if a.Name == "Animation2" and ids[2] then ids[2] else ids[1])
			if fixed then fixed(slot.Name, old) end
		end
	end
	for _, d in an:GetDescendants() do fix(d) end
	an.DescendantAdded:Connect(fix)
end

return DefaultAnims
