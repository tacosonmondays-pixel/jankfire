--!strict
-- TIMED EVENTS (4 Dec 2026). The owner: "Christmas skin bundle, custom case and spray and duffel bag stuff for an event
-- shop! You earn candy canes as an extra currency? You can buy bags and sprays with candy canes or robux but no case".
-- main's brief: an event currency earned by playing while the event is live, a CHRISTMAS tab in the shop with its own
-- containers, a countdown, and the leftover currency turning into coins when it ends. The plan and the price table:
-- side-session-notes .../event-xmas/PLAN.md (shop-gui). Pure: no Instances (the Studio clock is the one exception).
--   EventConfig.live("xmas")      -> is it on, now
--   EventConfig.ended("xmas")     -> has it been and gone (its leftover canes turn into coins)
--   EventConfig.left("xmas")      -> seconds to the end (0 when over)
--   EventConfig.now()             -> the event clock (os.time; Studio tests move it with workspace attribute
--                                    JankEventClock, seconds)
-- Candy Canes are only ever EARNED (never sold for Robux or coins), so a container opened with them is not a paid
-- random item (Roblox's policy covers Robux and currencies bought with Robux; Crate Tickets are the same case).
local RunService = game:GetService("RunService")

local E = {}

E.XMAS = {
	on = true, -- the switch: false hides the tab, stops the earning, and nothing converts early
	id = "xmas26", -- the save's key for this year's canes (ev.xmas26) and the receipts'
	name = "Christmas",
	start = 1796342400, -- 4 Dec 2026 00:00 UTC
	finish = 1799280000, -- 7 Jan 2027 00:00 UTC (the end of 6 Jan)
	currency = "Candy Canes",
	one = "Candy Cane",
	-- what a counted game pays (the quests' rules: real matches you took part in; never the hub, dummies or ghosts).
	-- the stat names are Quests.bump's. a win is play + win = 12, a loss 5
	earn = {
		play = 5, win = 7, kill = 1, -- matches
		huntplay = 4, huntsurvive = 2, -- HOUSE HUNT: a counted round, and surviving it as a hider
	},
	-- zombies: paid once at the game's end (ZombieRewards, receipted): each round reached (15 at most) and getting out
	zombies = { round = 2, rounds = 15, extract = 10 },
	playDay = 120, -- all of the above together, a UTC day
	-- three event quests a day (one of each tier), on top of the daily three, paid in canes
	quests = {
		pay = { easy = 15, medium = 25, hard = 40 },
		pool = {
			easy = {
				{ id = "x_game3", stat = "evgame", goal = 3, text = "Play 3 games" },
				{ id = "x_kill10", stat = "evkill", goal = 10, text = "Get 10 eliminations" },
			},
			medium = {
				{ id = "x_win2", stat = "evwin", goal = 2, text = "Win 2 games" },
				{ id = "x_game6", stat = "evgame", goal = 6, text = "Play 6 games" },
			},
			hard = {
				{ id = "x_win4", stat = "evwin", goal = 4, text = "Win 4 games" },
				{ id = "x_game10", stat = "evgame", goal = 10, text = "Play 10 games" },
			},
		},
	},
	-- which counted stats move the event quests (a game in any mode, a win in any mode, an elimination)
	feeds = {
		play = "evgame", huntplay = "evgame", zmgame = "evgame",
		win = "evwin", huntsurvive = "evwin", zmextract = "evwin",
		kill = "evkill", huntcatch = "evkill",
	},
	-- what the CHRISTMAS tab's containers cost in canes (nil = not for canes: the case is Robux only)
	prices = { bagxmas = 450, sprayxmas = 300 },
	convert = 1, -- coins for each cane left when it ends
}

E.ALL = { xmas = E.XMAS } :: { [string]: any }

function E.now(): number
	local t = os.time()
	if RunService:IsStudio() then
		local off = workspace:GetAttribute("JankEventClock")
		if type(off) == "number" then t += off end
	end
	return t
end

function E.get(key: string): any
	return E.ALL[key]
end

function E.live(key: string, t: number?): boolean
	local e = E.ALL[key]
	if not e or not e.on then return false end
	local n = t or E.now()
	return n >= e.start and n < e.finish
end

function E.ended(key: string, t: number?): boolean
	local e = E.ALL[key]
	if not e or not e.on then return false end
	return (t or E.now()) >= e.finish
end

function E.left(key: string, t: number?): number
	local e = E.ALL[key]
	if not e then return 0 end
	return math.max(0, e.finish - (t or E.now()))
end

-- the event quest of a tier for a player's day: the same pick every time (the day and the user id), so nothing needs saving
function E.questFor(key: string, uid: number, day: number, tier: string): any
	local e = E.ALL[key]
	local list = e and e.quests and e.quests.pool[tier]
	if not list or #list == 0 then return nil end
	local i = ((uid % 7919) * 31 + day * 17 + #tier) % #list + 1
	return list[i]
end
E.TIERS = { "easy", "medium", "hard" }

-- "32D 4H" / "4H 12M" / "12M": what's left, for the tab's countdown
function E.leftText(key: string, t: number?): string
	local s = E.left(key, t)
	local d, h, m = s // 86400, (s % 86400) // 3600, (s % 3600) // 60
	if d > 0 then return ("%dD %dH"):format(d, h) end
	if h > 0 then return ("%dH %dM"):format(h, m) end
	return ("%dM"):format(math.max(1, m))
end

return E
