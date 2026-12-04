--!strict
-- ZOMBIES: the Spitter's, the Bomber's and the Charger's sounds (3 Dec 2026; server/ZombieSpecial2.luau,
-- roblox/docs/ZOMBIES.md 4.25). The server fires ZmSp2 (name, where) at each wind-up and each attack; this plays the
-- recording there, positional (Sfx.play's world copy), only while you're in a game. One wind-up and one attack each:
-- zm_spit_wind / zm_spit, zm_bomb_wind / zm_bomb, zm_charge_wind / zm_charge (creature and prop recordings from the
-- licensed library, roblox/assets/sounds/store.json; the zombies' voices are the owner's ZOMBIES-only exception).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local me = Players.LocalPlayer
local okSfx, Sfx = pcall(require, script.Parent:WaitForChild("Sfx"))
local r = ReplicatedStorage:WaitForChild("JankfireRemotes"):WaitForChild("ZmSp2", 60) :: RemoteEvent?
if not r then return end

local KNOWN = { zm_spit_wind = true, zm_spit = true, zm_bomb_wind = true, zm_bomb = true, zm_charge_wind = true, zm_charge = true }
r.OnClientEvent:Connect(function(name: any, at: any)
	if type(name) ~= "string" or not KNOWN[name] or typeof(at) ~= "Vector3" then return end
	if me:GetAttribute("ZmOn") ~= true then return end
	if okSfx and Sfx then pcall((Sfx :: any).play, name, at) end
end)
