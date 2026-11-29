--!strict
-- HOLDOUT's hider animations (26 Nov 2026; roblox/docs/HUNT.md section 7): mocap from the owner's Mixamo clips,
-- retargeted for R15 and R6 (HuntConfig.ANIMS). Played on your own body, so Roblox shows them to everyone.
--   HuntAnims.track(hum, name)     the loaded track ("haymaker", "jab", "shove", "liedown", "lying"), or nil
-- (28 Nov, the owner: "the run is really stupid for house hunt can we just use the class gameplay run and crouch and
-- stuff?" The mode no longer swaps the avatar's idle and run: everyone walks, runs, sprints, crouches and slides as in a
-- match (Move.client, CrouchPoses, the avatar's own Animate). Only the mode's own moves play from here.)
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any

local HuntAnims = {}

local function rig(hum: Humanoid): string return if hum.RigType == Enum.HumanoidRigType.R6 then "R6" else "R15" end
local function animator(hum: Humanoid): Animator?
	local a = hum:FindFirstChildOfClass("Animator")
	return a
end

local cache: { [Humanoid]: { [string]: AnimationTrack } } = setmetatable({}, { __mode = "k" }) :: any
function HuntAnims.track(hum: Humanoid, name: string): AnimationTrack?
	local set = cache[hum]
	if not set then set = {}; cache[hum] = set end
	local t = set[name]
	if t then return t end
	local id = (HC.ANIMS[rig(hum)] or {})[name]
	local an = animator(hum)
	if not id or not an then return nil end
	local a = Instance.new("Animation")
	a.AnimationId = "rbxassetid://" .. tostring(id)
	local ok, tr = pcall(function() return an:LoadAnimation(a) end)
	if not ok or not tr then return nil end
	set[name] = tr
	return tr
end

return HuntAnims
