--!strict
-- HOLLOWFRAME (11 Dec 2026): the owner's modular mech fighter, built as a mode inside JANKFIRE. The owner: "Can we try
-- building this within jankfire? Same thing download what you can we will build the rest?" Design bible: the vault's
-- References/hollowframe-11dec/HOLLOWFRAME_Developer_Design_Bible.pdf. Repo doc: roblox/docs/HOLLOWFRAME.md.
-- This module is the mode's numbers and switches, shared by the server and every client.
--   ON         PlayConfig.HOLLOWFRAME: false until the owner OKs the slice. off = no MODES card, no way in (Studio's
--              ServerStorage.HollowTest "open" turns it on for one test)
--   ORIGIN     the zone's centre (the training arena's floor). far out on +X, clear of every map (they run along Z
--              near x 0) and above the hub's fall line (Origin y 240 - 60)
local HollowConfig = {}

HollowConfig.TITLE = "HOLLOWFRAME"
HollowConfig.MAP = "Hollowframe" -- workspace.Map.<MAP>: the hangar and the training arena (studio-tools/HollowBuild)
HollowConfig.MECHS = "HollowMechs" -- workspace.<MECHS>: every live mech (players' and the arena's dummies)
HollowConfig.ORIGIN = Vector3.new(30000, 400, 0)
HollowConfig.ARENA_HALF = 600 -- the arena floor runs ORIGIN +-600 on X and Z
HollowConfig.HANGAR = Vector3.new(30000, 400, -900) -- the hangar floor's centre
HollowConfig.STUD_M = 0.4 -- metres a stud on the HUD (a 24-stud machine reads as ~9.6 m)

-- the slots a build fills (server/HollowMechs + shared/HollowStats check each against the part's own slot)
HollowConfig.SLOTS = { "HEAD", "CORE", "WAIST", "ARM_L", "ARM_R", "LEGS", "BOOSTER", "GEN", "WEAPON_L", "WEAPON_R" }
HollowConfig.SLOT_NAME = {
	HEAD = "HEAD", CORE = "CORE", WAIST = "WAIST", ARM_L = "LEFT ARM", ARM_R = "RIGHT ARM", LEGS = "LEGS",
	BOOSTER = "BOOSTER", GEN = "GENERATOR", WEAPON_L = "LEFT WEAPON", WEAPON_R = "RIGHT WEAPON",
} :: { [string]: string }
-- which part kind each slot takes (arms go in either arm slot, weapons in either hand)
HollowConfig.SLOT_KIND = {
	HEAD = "HEAD", CORE = "CORE", WAIST = "WAIST", ARM_L = "ARM", ARM_R = "ARM", LEGS = "LEGS",
	BOOSTER = "BOOSTER", GEN = "GEN", WEAPON_L = "WEAPON", WEAPON_R = "WEAPON",
} :: { [string]: string }

-- the starter build every player has until they save their own (all medium, rifle right, missiles left)
HollowConfig.DEFAULT_BUILD = {
	HEAD = "H_M", CORE = "C_M", WAIST = "W_M", ARM_L = "A_M", ARM_R = "A_M", LEGS = "L_M",
	BOOSTER = "B_M", GEN = "G_M", WEAPON_L = "WP_MISSILE", WEAPON_R = "WP_RIFLE",
} :: { [string]: string }

-- paint channels (bible section 10: primary armour, secondary armour, mechanical frame, accent, emissive)
HollowConfig.CHANNELS = { "primary", "secondary", "frame", "accent", "emissive" }
HollowConfig.DEFAULT_PAINT = {
	primary = Color3.fromRGB(150, 154, 158), secondary = Color3.fromRGB(86, 90, 96), frame = Color3.fromRGB(46, 48, 52),
	accent = Color3.fromRGB(214, 150, 52), emissive = Color3.fromRGB(120, 220, 255),
} :: { [string]: Color3 }
-- the swatches the assembly screen offers (quiet greys and metals first; colour is for accents: less-colourful-look)
HollowConfig.SWATCHES = {
	Color3.fromRGB(232, 232, 228), Color3.fromRGB(188, 190, 190), Color3.fromRGB(150, 154, 158), Color3.fromRGB(112, 116, 122),
	Color3.fromRGB(86, 90, 96), Color3.fromRGB(62, 65, 70), Color3.fromRGB(46, 48, 52), Color3.fromRGB(28, 29, 32),
	Color3.fromRGB(122, 118, 98), Color3.fromRGB(94, 104, 82), Color3.fromRGB(70, 82, 96), Color3.fromRGB(112, 74, 58),
	Color3.fromRGB(214, 150, 52), Color3.fromRGB(196, 64, 52), Color3.fromRGB(64, 132, 196), Color3.fromRGB(88, 170, 96),
	Color3.fromRGB(120, 220, 255), Color3.fromRGB(255, 176, 72), Color3.fromRGB(255, 92, 92), Color3.fromRGB(170, 255, 140),
} :: { Color3 }

-- movement and resources (the per-build numbers come from shared/HollowStats; these are the fixed ones)
HollowConfig.GRAVITY = 112 -- studs/s^2 on a mech (its own, not workspace.Gravity: the root cancels that)
HollowConfig.FALL_MAX = 150 -- studs/s
HollowConfig.DESCEND = 120 -- extra studs/s^2 down while Ctrl is held in the air
HollowConfig.QB_TIME = 0.22 -- s a quick boost holds its speed before braking back
HollowConfig.QB_GAP = 0.32 -- s between quick boosts
HollowConfig.HOP = 34 -- studs/s up from a jump tap on the ground
HollowConfig.EN_DELAY = 0.55 -- s after the last drain before energy refills
HollowConfig.EN_OUT_DELAY = 1.4 -- s of no refill when energy runs dry, and it boosts again only past EN_RESTART of the bar
HollowConfig.EN_RESTART = 0.3
HollowConfig.HEAT_CAP = 100
HollowConfig.HEAT_RESUME = 35 -- an overheated machine cools to this before its weapons and quick boost come back
HollowConfig.HEAT_QB = 9 -- heat per quick boost
HollowConfig.LAND_HARD = 70 -- studs/s down at touchdown that makes a hard landing
HollowConfig.STAGGER_TIME = 1.2 -- s a staggered machine can't boost
HollowConfig.STAGGER_TAKEN = 1.35 -- x damage taken while staggered
HollowConfig.STAGGER_DECAY = 140 -- impact/s the meter drains after STAGGER_HOLD s without a hit
HollowConfig.STAGGER_HOLD = 1.0
HollowConfig.RESPAWN = 4 -- s from destroyed to a fresh machine (training)
-- where a hit lands changes what it does (bible section 9: readable feedback first; consequences later)
HollowConfig.ZONE_DMG = { Head = 1.25, UpperTorso = 1.0, LowerTorso = 1.0, Arm = 0.85, Leg = 0.85, Backpack = 1.0 } :: { [string]: number }

-- the server's checks on a pilot's own physics (client-owned)
HollowConfig.SPEED_SLACK = 1.35 -- x the build's quick-boost speed before the server pulls the machine back
HollowConfig.AIM_HZ = 10 -- aim and state updates a second from a pilot

return HollowConfig
