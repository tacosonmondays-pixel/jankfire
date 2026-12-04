--!strict
-- JANKFIRE's movement numbers, copied from the web game (metres and seconds there) and scaled to studs here.
-- 1 m = 3 studs: a 1.8 m JANKFIRE player is 5.4 studs, about a Roblox R15 character. speeds and accelerations scale
-- by 3, rates (friction, air steering) don't.
local S = 3

local Config = {
	S = S,
	-- public/js/player.js C
	grav = 26 * S, -- Workspace.Gravity (Roblox's default is 196.2)
	jump = 9.2 * S, -- Humanoid.JumpPower: about 1.6 m (4.9 studs) high
	gSpeed = 10 * S, -- run
	gAccel = 11,
	fric = 6,
	stop = 3 * S,
	airCap = 1.4 * S, -- air strafing: a small cap, a huge accel = quake-style strafe turns
	airAccel = 90,
	airCtl = 2.6, -- rad/s: holding W turns your momentum toward where you look and keeps all of it
	slideFric = 0.25, -- a slide barely slows you: it carries your momentum
	slideMin = 7 * S, -- crouch while faster than this = slide
	slideTime = 0.8, -- s: a slide lasts this long at most (or till you let go of crouch / slow right down)
	slideBoost = 3 * S, -- a slide starts with this shove...
	slideCap = 17 * S, -- ...up to this speed (already faster: you keep what you have)
	slideEnd = 4 * S, -- slower than this, the slide's over
	slideCd = 0.45, -- s before the next slide (and crouch has to be let go first)
	slideJumpAdd = 3 * S, -- jump before the slide ends: this much more speed...
	slideJumpCap = 20 * S, -- ...up to this
	slideJumpUp = 1.2, -- and 20% more jump
	sprintMul = 1.45,
	crouchMul = 0.45,
	standEye = 1.6 * S,
	crouchEye = 1.05 * S,
	slideEye = 0.95 * S,
	bhopTicks = 3, -- jump within this many ground ticks of landing: no friction, the combo goes up
	-- shared/weapons.js HOOK + shared/hookphys.js classic grapple (what players use)
	-- the wall kick (3 Dec 2026, main for the owner, from a reference clip: "press SPACE next to a wall to WALL KICK off
	-- it"; Move.client's wallKick): Jump in the air with a wall within reach studs of your body, not in the last low studs
	-- over the ground (a bhop's press just before landing stays a bhop), off the rope: off the wall at out, up at up, keep
	-- of your speed along the wall kept. one per wall, max a jump (the ground or a hook gives them back)
	-- (4 Dec 2026, main for the owner: "a normal jump next to a wall can kick", the reference clip kicks mid-jump) low 0.5 m
	-- (a standing jump clears ~0.7 m; a bhop's press just before landing still stays a bhop), one per airtime, cool s
	-- between kicks
	wall = { reach = 1.4 * S, low = 0.5 * S, out = 14 * S, up = 10 * S, keep = 0.85, max = 1, cool = 0.35 },
	hook = {
		range = 90 * S,
		pull = 42 * S, -- steady pull toward the point
		near = 2 * S, -- the pull switches off this close
		lift = 0.35, -- share of gravity the rope takes
		letGo = 0.15, -- s: that share fades out over this after you let go
		jumpMul = 1.12, -- grapple jump: keep your momentum, +12% sideways
		jumpUp = 11 * S, -- and get launched up
		chest = 1 * S, -- the rope pulls from your chest, 1 m over your feet
		-- hooked to a person (18 Nov 2026, the web's tryHook / hookPoint): the rope ties on this far over their root (their
		-- chest), lets go this close to them (the web's 3.2 m: your momentum carries you into them) and drops when they've
		-- been out of your sight this long (the server allows a little more, for lag)
		bodyUp = 1, bodyLet = 3.2 * S, bodyBlind = 0.4,
		-- the yank (18 Nov 2026, the owner: "maybe you can press a button to like pull them towards you"): with the rope on
		-- a person, the YANK key pulls them toward you once and the rope drops. aimed so they'd fly about yankAir s and
		-- land short of you, at most yankSpeed sideways (a point-blank frag shoves 34 m/s) and yankUp up (off their feet;
		-- more when you're above them, up to yankClimb more). someone you can't hurt (a teammate) gets yankMate of it, a
		-- rescue. one every yankCool s (the server's say-so). not in the hub
		yankSpeed = 30 * S, yankUp = 9 * S, yankClimb = 10 * S, yankAir = 0.7, yankMate = 0.45, yankCool = 6,
		-- the FAST YANK (4 Dec 2026, the owner: "When you F can the yank pull them in super fast? Have a cooldown on it?! I
		-- found when you're moving it's really hard to actually yank in?"): YANK_FAST on, they come along a short arc to
		-- yankFront studs in front of where YOU will be (your speed led: running or in the air), in yankT s whatever the
		-- distance (no faster than yankMax studs/s: further takes longer), a hump of yankHump of the distance (at most
		-- yankHumpMax studs) off the floor. for that long they're YANKED: their own keys and ground friction can't eat
		-- the pull (their Move.client drives it; a training dummy the server's). the cooldown is yankCool (above), shown as
		-- a ring on the hook marker's F cap and the phone's YANK. YANK_FAST off: the 18 Nov throw (yankSpeed .. yankMate)
		YANK_FAST = true, yankT = 0.3, yankFront = 3.5, yankMax = 100 * S, yankHump = 0.12, yankHumpMax = 4,
		yankKeep = 0.15, -- (of your speed toward them when you yank: the rope's pull stops, so you meet them in front)
		-- the reel (19 Nov 2026, the owner: "the same way how you press F to push people in, I want a button that reels you
		-- in"): with your rope on anything (a wall or a person), the REEL key pulls YOU along it to the hook point at
		-- reelSpeed, the yank's mirror. it ends when you get there (reelArrive off a wall point, bodyLet off a person),
		-- when you let go, or after reelMax s; reelKeep of the speed carries on. one every reelCool s (the server's say-so).
		-- REEL = false from 19 Nov 2026 (the owner: a grapple on someone "already automatically reels in"): X is the AUTO
		-- GRAPPLE (shared/HookCharges.LOCK), and the reel's key is its own now (Binds "reelin").
		-- REEL = true again since 26 Nov 2026, as a HOLD (the owner: "with have a bring in with f, but its inconsistent when
		-- theyre zipping around, perhaps an actual reel in with f"): hold the REEL key (Binds "reelin": F, shared with the
		-- yank, so a tap still yanks and a hold reels; a pad's B; the phone's REEL) and you're pulled along the rope at a
		-- steady reelSpeed to where its end is NOW (a person's chest as they move), till you let go, reelMax runs out or
		-- you get there (reelArrive off a wall point: the rope goes; reelBody off a person: a gun lets go, a melee weapon
		-- ties on, below). reelKeep of the speed carries on at the end. reelTap: a press of a key that's both the yank's
		-- and the reel's shorter than this is the yank. one reel every reelCool s (ReelT, the server's)
		REEL = true,
		reelSpeed = 40 * S, reelArrive = 1.5 * S, reelBody = 2 * S, reelMax = 2.5, reelKeep = 0.45, reelCool = 2, reelTap = 0.18,
		-- the LOCK-ON (26 Nov 2026, the owner: "perhaps we can have like on a timer like a lock on to player attatchment
		-- system?"): a grapple aimed near a person (snapGun degrees of the crosshair, snapMelee with a melee weapon out, and
		-- not past what you aimed at) ties onto them; a rope on a person holds lockGun s (a gun out) or lockMelee s (a melee
		-- weapon out: the gap-closer is melee's), a ring round the crosshair counting it down (MeleeHud.client), then lets
		-- go. with a gun it still lets go as you reach them (bodyLet); with a melee weapon it ties on there instead (the tie
		-- below: you walk, they can't get further than the rope) till the time is up
		lockGun = 1.5, lockMelee = 3, snapGun = 4, snapMelee = 7,
		-- the drop kick (3 Dec 2026, main for the owner, from a reference clip: "GRAPPLE an enemy to DROP KICK them"): a rope
		-- on a person with a gun out ends in a kick when you get there (Move.client's tryKick; the server checks it like the
		-- yank, Main.server's kick). balanced like the yank (main): kickDmg but never their last HP (no kill by itself; a fall
		-- after is yours, the grapple's tag), a knock along your travel (kickSpeed sideways, kickUp up), a short stagger
		-- (kickStun: no shots), one every kickCool s, never a teammate; the server allows kickReach from where it saw them.
		-- you bounce off them a little: kickBack of your speed back, kickHop up
		KICK = true, kickDmg = 15, kickSpeed = 26 * S, kickUp = 9 * S, kickStun = 0.5, kickCool = 4, kickReach = 5 * S,
		kickBack = 0.25, kickHop = 5 * S,
		-- (3 Dec 2026, main on the first clips: the kick fired when the rope "arrived", ~10 studs out) it lands on CONTACT:
		-- your body within kickContact of theirs. with a kick ready, the rope's arrival and a reel carry you on in to it;
		-- if you stall short of it for kickWait s, the rope lets go as before, no kick
		kickContact = 1.6 * S, kickWait = 0.7,
		-- the kick's mocap (Mixamo, main's batch of 3 Dec 2026, retargeted by tools/blender/mixamo_r15.py; the clips stay
		-- in the vault): drop = "Kicking With Both Legs" (frames 31-50, both feet out at 0.12 s) for the rope's own arrival,
		-- side = "Flying Sidekick From A Run" (frames 5-22, the foot out at 0.1 s) for a reel; R6 bodies play their own
		kickAnims = {
			drop = { r15 = 88798040071533, r6 = 89452186272764 },
			side = { r15 = 120360442108557, r6 = 113209752635143 },
		},
		-- the tie (19 Nov 2026): a rope on a PERSON doesn't pull you in; it ties and holds: no pull, no lift, its length the
		-- one it was tied at (never under tieMin), and when they get further than that you're dragged after them, tieK x
		-- the slack a second, at most tieDrag. TIE = false: OFF, a rope on a person pulls you in as it always did (the
		-- owner's "it already automatically reels in" was praise, relayed as a complaint; v1066 had it on)
		TIE = false,
		tieMin = 3.2 * S, tieK = 8, tieDrag = 20 * S,
		-- GRAPPLE COMBAT (4 Dec 2026, main for the owner: "it stays connected until you jump that way you have a chance to
		-- reel in or attack"; "reel in kick away and snipe"; "reel in and get behind an enemy to backstab"; "increase the
		-- attack range of melee weapons as long as you're attached"). docs/GRAPPLE-MOVES.md "Grapple combat"
		--   the TETHER: a rope on a person (E or X) doesn't let go when you get there: it ties at tetherLen and you follow
		--   them (the tie above, which never shortens). it ends when you JUMP (a small hop, tetherHop), when your kick or
		--   melee lands, after tetherMax s, out of sight bodyBlind s, or when they die. F reels the last bit to contact.
		--   walls are as before (they let go when you get there)
		TETHER = true, tetherLen = 2 * S, tetherMax = 2.5, tetherHop = 6 * S,
		--   the finish at contact is the weapon's: a gun the drop kick (above), a melee weapon the REEL STRIKE (your swing
		--   at them on its own, Melee.REEL_HIT's reach and damage, aimed at them)
		--   the KICK-SHOT: a landed kick marks them kicked for kickShot.window s; your own gun hits on them do kickShot.mul
		--   (a gold hit marker). ranked the same (this switch tunes it)
		kickShot = { on = true, mul = 1.15, window = 1.2 },
		--   the SLINGSHOT: holding left or right as you reach them (tethered or reeling) swings you sling.deg round their
		--   body over sling.time s, landing behind them, facing their back
		sling = { deg = 120, time = 0.35 },
		--   the BACKSTAB: a melee hit from behind (within backstab.cone degrees of their back) while tethered (or just after)
		--   does backstab.mul (a knife backstab.knife; a knife's own from-behind stab, w.backstab, when that's bigger), once
		--   a tether. the BACKSTAB callout
		backstab = { cone = 60, mul = 1.5, knife = 2 },
		--   melee while attached: reach + tetherReach studs and the swing aimed at them, on the tether and tetherAfter s past
		--   it; on the ground nothing changes
		tetherReach = 3, tetherAfter = 0.8,
	},
	-- loot (server/Loot.luau, shared/LootTable.luau): LOOT_FREE = containers cost nothing and open even with none in
	-- stock (while we test); LOOT_ROBUX = sell them through developer products (Shop.luau's product ids; receipts:
	-- ShopReceipts.server.luau -> Loot.grant). off until the owner turns it on
	LOOT_FREE = false, -- (real money on, 18 Nov 2026, the owner: "Lets get the shop going!". docs/MONEY.md)
	LOOT_ROBUX = true,
	-- server checks (generous: movement is the client's, the server only catches teleports)
	check = {
		maxSpeed = 140 * S, -- studs/s, well past any bhop/grapple speed the web game sees
		slack = 30, -- studs of lag allowance per check
		hookSlack = 12, -- studs: a hook point can be this far past the range (lag)
		hookRate = 6, -- hook requests per second
	},
}

return Config
