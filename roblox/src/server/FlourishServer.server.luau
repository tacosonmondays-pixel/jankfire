--!strict
-- (gun-models, 3 Dec 2026) WEAPON FLOURISHES for everyone's view of you: your client plays your inspect or kill move on
-- your own viewmodel (Arsenal minigun.flourish) and tells the server; the server stamps it on you (FlourishK = the
-- move, FlourishT = server time), and every client's third-person copy of your weapon plays it (GunParts). Draws and
-- idles need no message: every client plays those itself. Cosmetic only: a kind it doesn't know, or more than two a
-- second, is ignored.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Remotes = ReplicatedStorage:WaitForChild("JankfireRemotes")
local R = Remotes:FindFirstChild("Flourish") :: RemoteEvent?
if not R then
	local r = Instance.new("RemoteEvent")
	r.Name = "Flourish"
	r.Parent = Remotes
	R = r
end
local KINDS = { inspect = true, kill = true }
local last: { [Player]: number } = {}
;(R :: RemoteEvent).OnServerEvent:Connect(function(p: Player, kind: unknown)
	if type(kind) ~= "string" or not KINDS[kind] then return end
	local t = os.clock()
	if last[p] and t - last[p] < 0.5 then return end
	last[p] = t
	p:SetAttribute("FlourishK", kind)
	p:SetAttribute("FlourishT", workspace:GetServerTimeNow())
end)
Players.PlayerRemoving:Connect(function(p: Player) last[p] = nil end)
