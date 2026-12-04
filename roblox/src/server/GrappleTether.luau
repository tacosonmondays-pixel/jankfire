--!strict
-- GRAPPLE TETHER (4 Dec 2026, main for the owner's grapple combat; Config.hook.TETHER, docs/GRAPPLE-MOVES.md): who is
-- tethered to whom on the server. Main.server owns the rope and keeps this record (set when the client's tether is
-- checked, ended when the rope goes); Combat reads it: melee reach while attached, the backstab (once a tether), the
-- kick-shot mark (a landed kick: the kicker's gun hits do more for a moment), and asks Main to cut the rope when a
-- melee hit lands (onCut)
local T = {}
export type Rec = { target: Model, since: number, untilT: number, stabbed: boolean, endedT: number? }
local recs: { [Player]: Rec } = {}
local kicked: { [any]: { by: any, untilT: number } } = {} -- (victim fighter -> who kicked them, till when)
T.onCut = nil :: ((Player, string) -> ())? -- (Main.server: drop the rope, tell the client)

function T.set(p: Player, target: Model, untilT: number)
	recs[p] = { target = target, since = os.clock(), untilT = untilT, stabbed = false }
end
-- the rope went: the record stays tetherAfter s for the melee reach
function T.ended(p: Player)
	local r = recs[p]
	if r and not r.endedT then r.endedT = os.clock() end
end
function T.clear(p: Player) recs[p] = nil end
-- the live tether, or one that ended within `after` s
function T.of(p: Player, after: number?): Rec?
	local r = recs[p]
	if not r then return nil end
	if r.endedT and os.clock() - r.endedT > (after or 0) then return nil end
	return r
end
function T.cut(p: Player, why: string)
	if T.onCut then (T.onCut :: any)(p, why) end
end
function T.markKicked(victim: any, by: any, untilT: number)
	local now = os.clock()
	for k, v in kicked do if now > v.untilT then kicked[k] = nil end end
	kicked[victim] = { by = by, untilT = untilT }
end
function T.kickedBy(victim: any, by: any): boolean
	local k = kicked[victim]
	return k ~= nil and k.by == by and os.clock() <= k.untilT
end
return T
