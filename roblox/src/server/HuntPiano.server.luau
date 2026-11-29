--!strict
-- THE HOUSE's piano (29 Nov, the owner: "can you make the piano better modeled with keys that work, and it can be
-- playable?"). The vehicles session's upright (hunt_house_props3) with 25 keys, C4..C6, that HuntBuild hangs one by
-- one (Piano model: Key1..Key25, each its Note; the Bench a HubSeat with the attribute Piano). Sit on the bench and
-- play: HuntPiano.client sends a key's index, the server checks you are sitting at that piano and passes the note to
-- everyone (each client plays the key's own recording there, positional, and dips the key). The player who played it
-- hears it at once on their own client, so the server skips them. Recorded notes only: HuntConfig.PIANO.notes
--   JankfireRemotes.HuntPiano (RemoteEvent): client -> server (key index); server -> clients (piano, key, player)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
local Remotes = ReplicatedStorage:WaitForChild("JankfireRemotes")
local remote = Remotes:FindFirstChild("HuntPiano") :: RemoteEvent?
if not remote then
	local r = Instance.new("RemoteEvent"); r.Name = "HuntPiano"; r.Parent = Remotes
	remote = r
end
local R = remote :: RemoteEvent
local CAP = (HC.PIANO and HC.PIANO.perSecond) or 24

local recent: { [Player]: { number } } = {}
R.OnServerEvent:Connect(function(p: Player, key: any)
	if type(key) ~= "number" or key ~= math.floor(key) or key < 1 or key > 25 then return end
	local ch = p.Character
	local hum = ch and ch:FindFirstChildOfClass("Humanoid")
	local seat = hum and hum.SeatPart
	local bench = seat and seat.Parent
	if not (bench and bench:IsA("BasePart") and bench:GetAttribute("Piano") == true) then return end
	local piano = bench.Parent
	if not (piano and piano:FindFirstChild("Key" .. key)) then return end
	-- (no more than CAP notes a second from one player)
	local now = os.clock()
	local t = recent[p] or {}
	local keep = {}
	for _, v in t do if now - v < 1 then table.insert(keep, v) end end
	if #keep >= CAP then recent[p] = keep; return end
	table.insert(keep, now)
	recent[p] = keep
	for _, other in Players:GetPlayers() do
		if other ~= p then R:FireClient(other, piano, key) end
	end
end)
Players.PlayerRemoving:Connect(function(p: Player) recent[p] = nil end)
