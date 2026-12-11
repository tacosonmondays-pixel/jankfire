--!strict
-- HOUSE HUNT's wounds on a survivor (10 Dec 2026, the owner after a phone play: "If you're shot in house hunt, you
-- move slower" and "You slowly bleed out to death once a certain point unless you have bandage or medkit"):
--   * slower: every survivor in a round runs at 1 - WOUNDS.slowMax x the share of their health that's gone (the player
--     attribute HuntWound; client/HuntWounds.client turns it into Body.wound, which Move multiplies into the run speed,
--     the crouch and the crawl included). Healed, it comes back with the health
--   * bleeding out: under SPLAT.trailBelow of their health a survivor loses WOUNDS.bleedRate health a second in the hunt,
--     down to death (the last blow is the round's gun, credited to whoever hurt them last), unless treated: a bandage
--     (at the end of its apply) or a medkit (as it starts) treats the wound till the next hit (HuntWounds.treat, called
--     by HuntItems). Treated, the drips, the trail and the growing patch stop too (HuntSplat asks HuntWounds.treated).
--     The player attribute HuntBleeding says so to their own screen
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local HC = require(ReplicatedStorage:WaitForChild("Jankfire"):WaitForChild("HuntConfig")) :: any
local Fight = require(script.Parent:WaitForChild("Fight")) :: any
-- (HuntRound loads HuntItems, which loads this: HuntRound is looked up once it's running, never at load: a cycle)
local HuntRound: any = nil
local function round(): any
	if HuntRound == nil then
		local ok, m = pcall(require, script.Parent:WaitForChild("HuntRound"))
		if ok then HuntRound = m end -- (not yet: tried again next time)
	end
	return HuntRound
end

local W = HC.WOUNDS or {}
local SLOW = W.slowMax or 0.35
local RATE = W.bleedRate or 1.0
local BELOW = (HC.SPLAT and HC.SPLAT.trailBelow) or 0.4

local HuntWounds = {}

local treatedF: { [any]: boolean } = {} -- (fighters treated since their last hit)
local lastBy: { [any]: any } = {}       -- (who hurt them last: a bleed-out is theirs)

function HuntWounds.treated(f: any): boolean return f ~= nil and treatedF[f] == true end
function HuntWounds.treat(p: Player)
	local f = Fight.byPlayer[p]
	if f then treatedF[f] = true end
	p:SetAttribute("HuntBleeding", nil)
end

Fight.onHurt(function(t: any, done: number, by: any)
	if done <= 0 then return end
	treatedF[t] = nil -- (a fresh wound bleeds again)
	if by and by ~= t then lastBy[t] = by end
end)

local function setAttr(p: Player, name: string, v: any)
	if p:GetAttribute(name) ~= v then p:SetAttribute(name, v) end
end

local marked: { [Player]: boolean } = {} -- (players carrying the attributes, to clear when they're out)
local nextT = 0
RunService.Heartbeat:Connect(function()
	local now = os.clock()
	if now < nextT then return end
	local dt = 0.25 + math.max(0, now - nextT)
	nextT = now + 0.25
	local HR = round()
	local g = HR and HR.G
	local seen: { [Player]: boolean } = {}
	if g then
		for _, m in g.members do
			local f = m.f
			if m.role ~= "hider" or not m.alive or not f.alive then continue end
			local max = math.max(1, f.maxHp or 100)
			local hp = f.hp or max
			local gone = math.clamp(1 - hp / max, 0, 1)
			local p = m.p :: Player?
			if p then
				seen[p] = true
				marked[p] = true
				setAttr(p, "HuntWound", if gone > 0.005 then math.floor((1 - SLOW * gone) * 50 + 0.5) / 50 else nil)
			end
			-- the bleed: in the hunt only, under the line, not treated
			local bleeding = g.phase == "hunt" and hp / max < BELOW and hp > 0 and not treatedF[f]
			if p then setAttr(p, "HuntBleeding", if bleeding then true else nil) end
			if bleeding then
				local left = hp - RATE * dt
				if left <= 0.5 then
					-- (the last of it: a real hit, so the death, the break-up and the kill feed go as any other)
					Fight.hurt(f, math.max(1, hp), lastBy[f], tostring(g.gun or "bleed"), false, nil, nil, nil, true)
				else
					f.hp = left
					Fight.syncHp(f)
				end
			end
		end
	end
	for p in marked do
		if not seen[p] then
			marked[p] = nil
			if p.Parent then setAttr(p, "HuntWound", nil); setAttr(p, "HuntBleeding", nil) end
		end
	end
	if not g then table.clear(treatedF); table.clear(lastBy) end
end)

return HuntWounds
