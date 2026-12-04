--!strict
-- THE VICTORY SCENE's numbers and rules (27 Nov 2026, the owner: "when you win in rivals, it plays a small cinematic that
-- shows off your characters doing like an action ... then it displays your stats and then if your teammates are there,
-- they appear behind ... If you have the custom cinematic finishers it replaces the default!"). Plan and decisions:
-- side-session-notes .../victory-scene/PLAN.md. Every match end: the winning side at the map's own victory spot (the
-- owner: "the victory screen will depend on the map! itll be a preloaded scene just placing our characters in!"; a
-- "Victory" model in the arena, server/VictoryServer.server.luau reads it) or, where a map has none yet, on THE RISER (a
-- set of our own, client-built far off the map: client/VictoryScene.luau); the best-ranked walks up at a low wide lens
-- and lands a mocap pose, teammates walk in behind and land theirs (no emotes since 27 Nov: V.ARRIVE), ~5.6 s with our
-- own camera; then the stats card (client/VictoryCard.luau, A PLATE) over the held shot. The best-ranked winner with a scene finisher equipped plays theirs against the enemy's
-- best instead (FinisherServer's Matches.endFinisher), then the card.
local V = {}

V.ON = true -- the switch: false = no scene and no card (FightHud's old end screen, as before 27 Nov)
V.LEN = 5.6 -- s, the default scene (the end screen and the trip home wait for it: m.finisherUntil)
V.SLACK = 0.6 -- s on top of LEN for the hold: the payload's trip, the bodies built
V.SKIP_AFTER = 2.0 -- s before a viewer may skip to the card
V.MATES = 3 -- teammates on the riser at most (4v4: three behind the one in front)
V.CINE_WINDOW = 15 -- s: a FinisherServer hold this fresh (m.finisherFrom) means its cinematic is this match's end

-- the victory poses: Mixamo mocap (vault Assets\mixamo-20nov-emotes, converted with tools/blender/mixamo_r15.py for R15
-- and --r6, merged into one upload each by merge_r15_r6.py: one id plays on both bodies). never hand-posed
V.POSES = {
	victory = { anim = "rbxassetid://114557290874118", len = 8.53 }, -- 110 Victory: celebrating after a win
	pump = { anim = "rbxassetid://116343615193002", len = 3.8 }, -- 105 Fist Pump
	cheer = { anim = "rbxassetid://137626299809553", len = 2.9 }, -- 100 Cheering, two fists
	idle1 = { anim = "rbxassetid://113793177482452", len = 1.87 }, -- 112 Victory Idle
	idle2 = { anim = "rbxassetid://137233841835376", len = 1.67 }, -- 113 Victory Idle
	idle3 = { anim = "rbxassetid://89818155764325", len = 1.8 }, -- 114 Victory Idle
}
-- (27 Nov, main from the v1436 sheet: "the heroes stand flat, holding the gun loosely at the hip ... read as idle, not a
-- win". Picked from a stick-figure sheet of 21 vault clips with the gun drawn along the forearm, as it is gripped:
-- scratchpad victory/poses) the one in front: a fighter's guard with the gun up by the face, or both arms up;
-- teammates: a cheer with the gun up, an aim, a low crouch, a lean; one sits on THE RISER's edge
V.POSES.fight = { anim = "rbxassetid://77302336464454", len = 3.3 } -- 18nov boxing 17 Idle Fight Stance
V.POSES.armsup = { anim = "rbxassetid://83482891664740", len = 2.03 } -- 20nov 111 Victory (boxing win), frames 31-91
V.POSES.aim = { anim = "rbxassetid://130770662917652", len = 2.33 } -- 19nov 09 Pistol Aim, frames 1-70
V.POSES.crouch = { anim = "rbxassetid://82585229078770", len = 0.13 } -- 19nov 04 Crouched To Sprint, frames 1-4 (held)
V.POSES.lean = { anim = "rbxassetid://76710822124387", len = 0.07 } -- 20nov 92 Pose Leaning Right (held)
V.POSES.sitledge = { anim = "rbxassetid://126271088986263", len = 2.1, sit = true } -- 17nov 01 Sit Swing Legs (a ledge)

-- THE WALK-UP (27 Nov, the owner: "Instead of an emote on the example victory you should be can it be a walk up into a
-- dynamic pose with a perspective shot?"). no emotes: everyone walks in and lands a pose. the poses that land are the
-- "move into a pose" stretches of vault mocap (20nov emotes, --no-loop: played once, held on their last frame, once =
-- true; hold = s into the clip to hold at, if not its end), picked from the stick-figure sheet: the charge's arm thrust (the weapon comes at the lens), the victory's arms
-- flung up, the rally's arm straight up, the fist pump's rise to its peak
V.POSES.chargein = { anim = "rbxassetid://117066882633761", len = 1.067, once = true } -- 127 Charge, frames 8-40
V.POSES.victoryup = { anim = "rbxassetid://79243821608278", len = 0.833, once = true, hold = 0.3 } -- 110 Victory, frames
-- 35-60, held at frame 44: the arms flung up, the weapon rising, the face to the lens (Studio v1483, Platform: from
-- ~0.35 s the head drops beside the raised weapon; by frame 60 an arm folds over the head)
V.POSES.rallyup = { anim = "rbxassetid://139755019138832", len = 1.2, once = true } -- 102 Rallying, frames 90-126
V.POSES.pumpup = { anim = "rbxassetid://100266320103476", len = 0.6, once = true } -- 105 Fist Pump, frames 12-30
-- (3 Dec: the owner's Mixamo clips, vault Assets\mixamo-03dec, picked from stick-figure sheets: the victory celebrate's
-- arms going up, the battlecry's swing into a wide stance, the pointing's arm coming up - the left hand, so it's a
-- teammate's, the weapon stays down. not used: 13 startled flinch (too slight to read), 15 lying on the side (no walk or
-- blend leads into it, and THE RISER's ledge is too narrow to lie on))
V.POSES.celebrate = { anim = "rbxassetid://100550700974329", len = 0.8, once = true } -- 18 Victory, frames 32-56
V.POSES.battlecry = { anim = "rbxassetid://73720367177208", len = 0.6, once = true } -- 20 Taunt Battlecry, frames 13-31
V.POSES.pointat = { anim = "rbxassetid://139488959851113", len = 0.667, once = true } -- 19 Pointing Forward, frames 42-62
V.HERO_POSES = { "chargein", "victoryup", "celebrate" } -- the one in front
V.MATE_POSES = { "rallyup", "battlecry", "pumpup", "pointat", "aim", "cheer" } -- teammates: each a different one where it can be
V.ARRIVE = {
	idle = "rbxassetid://507766388", idle6 = "rbxassetid://180435571", -- Roblox's own idles (R15, R6): before a late start
	-- the walks (3 Dec, the owner's Mixamo clips, in place): the one in front struts, teammates walk in with the weapon
	-- held. stride = studs walked per second of the clip at speed 1, from the clip's planted-foot slide (Blender,
	-- scratchpad victory/walkspeed.py) x the converter's hip (2.2 studs to Mixamo's 1 m): the clip is played by the
	-- distance walked, so the feet stay put
	heroWalk = "rbxassetid://86623319647018", heroStride = 2.05, -- 16 Swagger Walk (a slow strut: 0.93 m/s)
	mateWalk = "rbxassetid://83289846587077", mateStride = 2.94, -- 17 Rifle Walk (1.31 m/s)
	speed = 2.6, mateSpeed = 3.9, -- studs/s walking in (they slow to a stop on their mark): the clips at ~1.3x, easing
	hero = 5.5, mate = 5.5, -- studs back from their mark each starts, at most (rays: a wall or an edge behind cuts it)
	riserHero = 5.5, riserMate = 1.8, -- THE RISER: the stage's own depth; the riser's top
	minArrive = 1.3, -- s: the one in front never lands sooner (a short walk starts late, from an idle)
	stagger = 0.2, -- s between one landing and the next
	blend = 0.28, -- s from the walk into the pose (it starts 0.12 s before the stop)
}

-- THE WALK (a map's walk spot: the Spooky Forest, 27 Nov - "make them walk in the forest scared as the screen
-- distorts"). A walk under upper-body layers: vault 18nov 17 Fight Stance --upper for the one in front, the gun up
-- nervously (until 3 Dec Roblox's own walk under it, and 17nov 07 Frisk Look Around for teammates glancing back)
-- (3 Dec: the owner's Mixamo clips, vault Assets\mixamo-03dec: 10 Sneak Walk under the upper layers, 12 Look Over
-- Shoulder for teammates, 14 Walking Backwards for the one at the back, 11 Terrified's cower at the stinger)
-- THE RULE (4 Dec, the owner: "the walk would loop instead of being continuous so they'd teleport back ... make sure it's
-- precedent for all future cycles of animation"): a cycle loops the ANIMATION only; the body's travel is continuous,
-- moved by the scene (walkMove, arriveAt), never by the clip and never reset on a loop. every looped clip here plays in
-- place: its hips may sway, not travel (mixamo_r15.py takes the drift out before it eases the loop since 4 Dec - the
-- first uploads of 10, 14 and 11 kept their travel: the hips walked 3.7 studs ahead each cycle and slid back)
V.WALK = {
	walk = "rbxassetid://92871389143300", -- 10 Sneak Walk, R15 + R6 in one, in place (4 Dec reconvert; was 106570605807278)
	walk6 = "rbxassetid://92871389143300",
	speed = 4.2, -- studs/s along the path
	animSpeed = 0.73, -- the sneak slowed to the pace (its own: 2.62 m/s -> 5.8 studs/s)
	back = "rbxassetid://91781105078325", -- 14 Walking Backwards, in place (4 Dec; was 98735101701819): the one at the back watches behind them
	backAnim = 1.69, -- (its own: 1.13 m/s -> 2.5 studs/s)
	guard = "rbxassetid://123801588707582", -- upper body: the boxing guard, gun up by the face
	look = "rbxassetid://100551237581491", -- upper body: 12 Look Over Shoulder (--upper)
	startle = "rbxassetid://82234598577129", -- at the stinger they cower: 11 Terrified, frames 300-420, looped (4 Dec; was 86252718775429)
	-- (before: a fighter's guard; 18nov 24 Hit Head Big put them on the floor: Studio v1458)
	startleAt = 1.0, -- s before the walk's end
	-- teammates huddle close behind the one in front: (right, back) in the path's frame
	mates = { Vector2.new(1.7, 2.5), Vector2.new(-1.8, 2.7), Vector2.new(0.3, 4.5) },
}

-- the emote wheel's own defaults (shared/Flair F.DEFAULT.emotes): a wheel slot holding one of these isn't a pick
local DEFAULTS = { wave = true, hello = true, salute = true, point = true, shrug = true, cheer = true, laugh = true, dance = true }
V.DEFAULTS = DEFAULTS

-- the emote a player shows off: the first slot of their wheel (player attribute "Emotes", "a,b,,c") that isn't one of the
-- defaults. nil = none picked: they get a victory pose
function V.emoteOf(wheel: any): string?
	if type(wheel) ~= "string" then return nil end
	for _, id in string.split(wheel, ",") do
		if id ~= "" and not DEFAULTS[id] then return id end
	end
	return nil
end

-- a stable pick from a list for a player (the same body gets the same pose every time), skipping ones already used
function V.pick(list: { string }, uid: number, used: { [string]: boolean }?): string
	local n = #list
	local start = (math.abs(math.floor(uid)) % n) + 1
	for i = 0, n - 1 do
		local id = list[(start - 1 + i) % n + 1]
		if not used or not used[id] then return id end
	end
	return list[start]
end

-- THE RANKING (the owner, 27 Nov: "the person who did the best has theirs play against the enemy best"): one order
-- drives the one in front, the teammates behind, the finisher that plays and its victim. Team modes: most kills, then
-- most damage, then most assists, then fewest deaths, then the lower UserId. Classic modes: the mode's own result order
-- first (row.order, m.results: place then its score), then the same. rows: { uid, k, d, a, dmg, order? }
function V.better(a: any, b: any): boolean
	if a.order and b.order and a.order ~= b.order then return a.order < b.order end
	if a.k ~= b.k then return a.k > b.k end
	if a.dmg ~= b.dmg then return a.dmg > b.dmg end
	if a.a ~= b.a then return a.a > b.a end
	if a.d ~= b.d then return a.d < b.d end
	return a.uid < b.uid
end
function V.rank(rows: { any }): { any }
	table.sort(rows, V.better)
	return rows
end

return V
