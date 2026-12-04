--!strict
-- THE HOUSE's fun props, this screen's part (server/HuntFun does the rest, seen by everyone):
--   * anyone in a washing machine (player attribute HuntSpin: the drum's dome frame) spins round its axis here, every
--     frame, on every screen (their body is held still on the server; the turn is drawn locally)
--   * in a washer yourself: jump hops you out
--   * holding a coffee mug: jump or any move puts it down
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local me = Players.LocalPlayer
local Remote = ReplicatedStorage:WaitForChild("JankfireRemotes"):WaitForChild("Hunt") :: RemoteEvent

local SPIN = 5.0 -- (radians a second: a quick wash)
RunService.RenderStepped:Connect(function()
	local t = os.clock()
	for _, p in Players:GetPlayers() do
		local cf = p:GetAttribute("HuntSpin")
		local ch = p.Character
		if typeof(cf) == "CFrame" and ch and ch.PrimaryPart then
			ch:PivotTo(cf * CFrame.Angles(0, 0, t * SPIN))
		end
	end
end)

local lastAsk = 0
local function ask(op: string)
	if os.clock() - lastAsk < 0.3 then return end
	lastAsk = os.clock()
	Remote:FireServer(op)
end
UserInputService.JumpRequest:Connect(function()
	if me:GetAttribute("HuntFun") == "washer" then ask("funexit") end
	if me:GetAttribute("HuntMug") then ask("fundrop") end
end)
-- (3 Dec, the owner: "I didn't know how to get off"; jumping stays the way out) in a washer: a LEAVE button with the
-- jump's key on it (HuntLeave); a click or tap hops you out the same way
local Leave: any = nil
pcall(function() Leave = require(script.Parent:WaitForChild("HuntLeave", 5)) end)
local function washer()
	if not Leave then return end
	if me:GetAttribute("HuntFun") == "washer" then pcall(Leave.show, "washer", function() ask("funexit") end, nil)
	else pcall(Leave.hide, "washer") end
end
me:GetAttributeChangedSignal("HuntFun"):Connect(washer)
washer()
-- (any move: the punch, the push, the lie-down, an item: the mug goes down)
local MOVES = { [Enum.UserInputType.MouseButton1] = true, [Enum.KeyCode.E] = true, [Enum.KeyCode.Q] = true,
	[Enum.KeyCode.X] = true, [Enum.KeyCode.ButtonR2] = true, [Enum.KeyCode.ButtonL2] = true, [Enum.KeyCode.ButtonB] = true }
UserInputService.InputBegan:Connect(function(io, gp)
	if gp or not me:GetAttribute("HuntMug") then return end
	if MOVES[io.UserInputType] or MOVES[io.KeyCode] then ask("fundrop") end
end)
