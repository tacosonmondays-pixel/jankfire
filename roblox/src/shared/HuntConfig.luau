--!strict
-- HOLDOUT, the one-gunman hunt mode (26 Nov 2026; roblox/docs/HUNT.md): every number the mode uses, in one place. The
-- owner: "The new gamemode will start in a new lobby ... Youll be in a house, with a backyard ... They can run around
-- interact with stuff, punch push super push. Push is funny, if you lay down look up and push you'll send people flying."
-- Shared by the server (Hunt, HuntMoves, HuntProps, HuntTravel) and the client (HuntMoves.client, HuntClient). Pure data.
local H = {}

-- ------------------------------------------------------------------ where it lives
-- nil: the house and the rounds are in this place (workspace.Map.HuntHouse). once the owner makes HOLDOUT its own place
-- in this experience, its place id goes here and HuntTravel teleports instead (DataStores, passes and products belong to
-- the experience, so everything carries over)
H.PLACE_ID = nil :: number?
H.HUB_PLACE_ID = 96891323589901 -- (the start place, for the way back once it's split)
-- THE HOUSE's rooms (tools/roblox/hunt_house_layout.py ROOMS: id, storey, x0, z0, x1, z1 in the house's own studs; the
-- ground floor's top at y 0, the upper's at 13). The light switches' darkness reads them (client/HuntLights); the
-- finish check (tools/roblox/hunt_house_finish_check.py) keeps them equal to the layout's
H.HOUSE_ROOMS = {
	{ "entry", "G", -12, 4, 12, 40 },
	{ "living", "G", -58, 2, -13, 40 },
	{ "family", "G", -58, -40, -13, 1 },
	{ "passage", "G", -3.5, -12, 3.5, 4 },
	{ "wc", "G", -12, -12, -4.5, 3 },
	{ "coats", "G", 4.5, -12, 12, 3 },
	{ "backhall", "G", -12, -40, 12, -13 },
	{ "dining", "G", 13, 4.5, 58, 40 },
	{ "kitchen", "G", 13, -40, 58, 3.5 },
	{ "garage", "G", 60, -10, 102, 40 },
	{ "gallery", "U", -12, -23, 12, 40 },
	{ "mainbed", "U", -58, 10, -13, 40 },
	{ "ensuite", "U", -58, -8, -36, 9 },
	{ "closet", "U", -35, -8, -13, 9 },
	{ "kidsbed", "U", -58, -40, -13, -9 },
	{ "guestbed", "U", 13, 12, 58, 40 },
	{ "study", "U", 13, -8, 58, 11 },
	{ "playroom", "U", 13, -40, 58, -9 },
	{ "bath", "U", -12, -40, 12, -24 },
}
-- the house's lamps (3 Dec, main for the owner: "real lighting, not a screen dim": the camera grade that darkened a
-- room whose switch was off is gone; the look's fill went down (HubLook hunt_house) and the lamps up). HuntProps sets
-- them on the lobby and on every round's copy: each room's ceiling lamp x gain, its range + reach, shadows on, and a
-- soft fill round it (fill, fillRange: no shadows). A switch fades its room's lamps in fade s (client/HuntLights)
-- (3 Dec) the lobby's weapons (Hunt.arms): a hit on another lobby player is a spar: this share of the hit's knock, or
-- (a hit that carried none) push studs/s away and up; no HP
H.SPAR = { knock = 0.25, push = 10, up = 4 }
-- (4 Dec, the owner: blood pools when you shoot someone, "make the blood pink though!!"; main: no liquid, pink pixel
-- tiles, the pink cube break-up's language) server/HuntSplat + client/HuntSplat.client: a hit drops a cluster of tiles
-- (one per perTile damage, min..max) on the floor under a survivor; under trailBelow of their HP they leave one every
-- step studs (stepCrawl lying), so a hunter can track the wounded. tile = the grid (studs), life / trailLife = s before
-- a tile fades, cap = tiles on screen at most; material = the tiles' (SmoothPlastic: flat; Neon: a glow)
H.SPLAT = { perTile = 6, min = 3, max = 14, trailBelow = 0.4, step = 3.5, stepCrawl = 7, tile = 0.4, life = 25,
	-- (4 Dec, the owner's colour, from their splatter picture: "the color of the blood at the brightest and least
	-- translucent be this color": #FC00E0, 252, 0, 224) color = the fresh tone, dark = the next step down the same magenta
	trailLife = 20, cap = 150, color = Color3.fromRGB(252, 0, 224), dark = Color3.fromRGB(214, 0, 190),
	material = "SmoothPlastic",
	-- (4 Dec, the owner: "Can the blood be a bit more transparent?") see = a fresh tile's Transparency (the floor shows
	-- through); a patch's darker shades get a little more solid (seeShades, by shade), so a long stack still reads deeper
	see = 0.4, seeShades = { 0.4, 0.34, 0.28, 0.22 },
	-- (the owner: "If you're bleeding out and standing still it stacks! And gets darker") still under trailBelow, the patch
	-- under them grows every growEvery s (up to growSteps), out to growRadius studs; its older tiles step down shades
	growEvery = 1.5, growSteps = 10, growRadius = 3.5, growCell = 2, -- (growCell: a patch's grid, in tiles a side)
	-- (the same magenta deeper at each step, never toward red or brown)
	shades = { Color3.fromRGB(252, 0, 224), Color3.fromRGB(214, 0, 190), Color3.fromRGB(176, 0, 156), Color3.fromRGB(138, 0, 122) },
	-- (4 Dec, the owner: "Instead of cubes I wanted 2D tiles like dripping off over time around the body if they're
	-- bleeding. The cubes look like chunks of meat which I think will definitely flag") flat 2D squares only: camera-facing
	-- squares with no volume, nothing that tumbles. drip: a survivor under trailBelow gets nStill (nMoving) squares on the
	-- skin every still (moving) s, woundSide of them on the last hit's side, each sliding down the body at speed studs/s,
	-- then dropping off its lower edge, falling at gravity and landing as a floor tile; see = their Transparency (the
	-- least of any, so the most solid magenta is the owner's colour). flick: a hit's tiny flicker of min..max squares at
	-- the wound, gone in life s. fall: the death break-up's squares (n) dropping off the body. flat.cap = squares at most
	-- carry: the share that, off the torso's lower edge, run on down the hips and legs to the feet before they drop
	-- (Studio 4 Dec: 1-2 squares of 0.16-0.24 dropping from the waist read faint and sparse on the body)
	drip = { still = { 0.8, 1.3 }, moving = { 0.45, 0.8 }, nStill = { 2, 3 }, nMoving = { 3, 4 }, speed = { 0.45, 0.9 },
		size = { 0.2, 0.3 }, see = 0.15, gravity = 70, woundSide = 0.7, carry = 0.75 },
	flick = { min = 3, max = 6, size = { 0.12, 0.22 }, spread = 0.3, life = 0.3, see = 0.15 },
	fall = { n = 10, size = { 0.16, 0.26 } },
	flat = { cap = 60, light = 0.8 } }
-- (Studio v1760: the corners away from the lamps went near black at fill 0.45, range 20: 0.8, 26)
H.LAMPS = { gain = 1.5, reach = 4, shadows = true, fill = 0.8, fillRange = 26, fade = 0.15, outside = { porch = true, patio = true } }
H.HOUSE = "HuntHouse" -- (workspace.Map.<HOUSE>: the lobby, built by studio-tools/HuntBuild)
H.TITLE = "HOUSE HUNT" -- (the owner's pick, 27 Nov: the mode's on-screen name, one constant; internal ids stay "hunt")
H.HOUSE_TITLE = "THE HOUSE"

-- ------------------------------------------------------------------ the moves (studs, seconds, studs/s)
-- the server judges reach and cone from its own copy of the bodies; a knock goes through Fight.knock. damage only lands
-- on the gunman, in a round (the house hurts nobody)
-- (owner, 27 Nov: "Push is a light push that ragdolls the enemy or other survivors, super push is the same but like the
-- handslapper and punch ragdolls and stuns you can't untagdoll for a few seconds ... Cooldown shouldn't be crazy long but
-- also not short enough where you can chain all three") each landed move ragdolls its target for `rag` s (HuntRagdoll);
-- the get-up button works after `min` s. A punch (jab or haymaker) that lands costs `cd`, a miss `whiff`. After any
-- move every move waits `lock` s; someone just up can't be downed again for RAGDOLL.immune s
H.MOVES = {
	-- (3 Dec, the owner: "if you just click fast it should just be a fast punch with no wind up") a TAP of PUNCH (shorter
	-- than `tap` s) throws this at once: no wind-up, a light knock, its own short cooldown; a hold past `tap` starts the
	-- haymaker's wind-up, and letting go before it's wound throws a jab too (a click never does nothing)
	jab = { dmg = 6, reach = 6.5, cone = 50, cd = 0.45, kb = 14, up = 6, tap = 0.2, lock = 0.35, speed = 1.4 },
	hay = { dmg = 18, wind = 0.5, maxWind = 2.5, reach = 7.0, cone = 50, cd = 0.9, kb = 35, up = 14 },
	punch = { cd = 6.0, whiff = 1.2, rag = 3.0, min = 2.5 },
	push = { reach = 7.0, cone = 55, cd = 3.0, kb = 45, up = 12, rag = 1.0, min = 0.5 },
	super = { hold = 0.8, reach = 8.0, cone = 55, cd = 10.0, kb = 105, up = 40, rag = 2.0, min = 1.0 },
	lock = 1.0,
	-- lying on your back: the body sinks this far (Body.sink), moves at this share of a run; a push from it goes along
	-- your whole look (the up part uncapped) and x launch
	-- (3 Dec, the owner: "Lying down should make you go to your belly and crawl") prone: eye = how far the camera drops
	-- (Body.eyeDrop), crawlRef = the ground speed (studs/s) the belly crawl clip plays at its own pace for, headroom =
	-- the studs over the root that must be clear to stand up (under a bed: crawl out first)
	-- (4 Dec, the owner: "the proning looks really bad": speed 0.2 skated at 6 studs/s under a clip moving its limbs
	-- about 0.8 studs/s; now 0.05 = 1.5 studs/s with the clip at about 2x; lift = studs the prone body sits higher, R15's
	-- deep torso went under the floor; HuntProneLift / HuntCrawlSpeed / HuntCrawlRef attributes override for tuning)
	-- (4 Dec, the Play test: the run's friction held the crawl at 0.3 studs/s, under the clip's 0.6 start; grip = the
	-- ground friction's share while you crawl, HuntCrawlGrip; lift 0.3 left the lying body 0.2 off the floor: 0.15)
	-- (4 Dec, main for the owner: the head clipped a bed's underside) dip = the head and chest drop under what's overhead
	-- (client/HuntProneDip): neck, waist = degrees at full, rate per s, margin = studs kept under the underside, ahead =
	-- studs past the head the read reaches
	lie = { sink = 1.7, speed = 0.05, launch = 1.4, getUp = 0.5, eye = 1.25, crawlRef = 0.8, lift = 0.15, headroom = 4.2, grip = 0.25,
		dip = { neck = 55, waist = 18, rate = 4, margin = 0.12, ahead = 0.9 },
		-- (4 Dec, main for the owner: a hand, knee or foot dipped 0.26 into the floor in the crawl cycle) crawling, an R15
		-- body rides this much higher, eased (the belly stays under 0.45)
		crawlLift = 0.1,
		-- (4 Dec, main for the owner: "hiders need to drop fast") going down plays the stomach get-up backwards from this
		-- many clip-seconds before its lying end: 1.2 at riseSpeedFront 2.6 = about 0.46 s (the whole clip took 0.8)
		downFrom = 1.2 },
	-- the server's slack on reach (a moving body, lag)
	slack = 2.5,
	-- a knock on the ball (the driveway's basketball): x this
	ball = 0.9,
}

-- the ragdoll (HuntRagdoll): immune s after getting up; the get-up (the vault's Mixamo Getting Up, mixamo_r15.py) plays
-- at riseSpeed and takes riseTime s, no moving till it's done
-- (3 Dec: the owner's new Mixamo batch, vault mixamo-03dec 25 and 26) the get-up from the back (getUp) and from the
-- stomach (getUpFront: the torso's front faced down when the ragdoll ended), each at its own speed; the old clip was
-- R15 139465552509277 / R6 139224766499388
H.RAGDOLL = { immune = 2.0, riseTime = 1.5, riseSpeed = 2.0, riseSpeedFront = 2.6,
	getUp = { R15 = 130831937660456, R6 = 140402702635479 }, getUpFront = { R15 = 81364918871453, R6 = 118464306562499 } }

-- ------------------------------------------------------------------ the hider's animations (mocap: the owner's Mixamo
-- clips in the vault, retargeted by tools/blender/mixamo_r15.py [--r6]; uploaded 26 Nov 2026). HuntAnims plays them.
-- (28 Nov, the owner: "use the class gameplay run and crouch": the mode no longer swaps the avatar's idle and run; its
-- walk, run, sprint, crouch and slide are the main game's. idle stays for the films' copies and the lobby's host)
H.ANIMS = {
	R15 = {
		hold = 507768375, -- (17 Dec: an item held before it's placed: Roblox's own tool hold, the right arm out)
		idle = 79402510903596, haymaker = 132438005835323, jab = 123332468233314,
		-- (3 Dec, the Mixamo batch 09 + 09b: the shove leans in and thrusts both hands out; the old one was 73591106098734 /
		-- R6 126115043504756. superwind: SUPER PUSH's lean-in while it winds, 0.78 s)
		liedown = 139959671656219, lying = 132632727339007, shove = 108316640874885, superwind = 104038964955526,
		-- (3 Dec, the Mixamo batch 29 + 30: prone on the belly, still and crawling; hips set on the sunk body's floor)
		prone = 105714512088779, crawl = 76521923276817, -- (4 Dec: hips 1.25 higher, hunt_prone2/crawl2: the first pair lay 1.2 studs under the floor; were 106572282218129 / 87120005815767)
	},
	R6 = {
		hold = 182393478,
		idle = 131309729157109, haymaker = 109065100096930, jab = 106574595043554,
		liedown = 108959127320577, lying = 72487779516021, shove = 75991996418158, superwind = 118358482483972, -- (R6: lying with the hips dropped: an R6 body keeps its leg height)
		prone = 113678176623287, crawl = 109236657758723, -- (R6: its root doesn't sink; 4 Dec, hunt_prone3/crawl3, measured in a Play: the first pair lay 0.58 / 0.18 under the floor, hunt_prone2/crawl2 (106538840828316 / 130498394269280) floated 1.7 over it; were 92955897894729 / 139955420429049)
	},
	-- the haymaker's wind-up ends here (s): the clip waits at this pose while the punch is held, the rest plays on release
	windAt = 0.53,
}

-- ------------------------------------------------------------------ the trampoline and the beds
-- landing on a part with the attribute Trampoline (its power, 1 = the trampoline): you go back up at least base x power,
-- or your fall speed x keep if that's more; Space held as you land adds boost (a timed bounce), up to max
-- (4 Dec) headroom = studs a bounce keeps the head under whatever is overhead (the owner saw the floor above from a bed)
H.BOUNCE = { base = 42, keep = 0.92, boost = 14, max = 96, gap = 0.18, headroom = 0.5 }

-- ------------------------------------------------------------------ the house's props
-- THE HOUSE's piano (29 Nov, the owner: "can you make the piano better modeled with keys that work, and it can be
-- playable?"): one recorded note per key, C4..C6 (Roblox Creator Store audio by the verified creator I_AmKota, free;
-- never code-made sound). HuntPiano plays each key's own note at the key, for everyone near
H.PIANO = {
	notes = { ["C4"] = 78413131279275, ["C#4"] = 72998150378307, ["D4"] = 105581334194673, ["D#4"] = 86516725681894, ["E4"] = 132881598286319, ["F4"] = 133575380950758, ["F#4"] = 126196495975202, ["G4"] = 114434657963330, ["G#4"] = 133080223235416, ["A4"] = 136348068040461, ["A#4"] = 128661535499577, ["B4"] = 128462707908914, ["C5"] = 121997668450827, ["C#5"] = 121413839180669, ["D5"] = 90740749235134, ["D#5"] = 113030261877109, ["E5"] = 140406182404884, ["F5"] = 119631153742000, ["F#5"] = 70828942309686, ["G5"] = 131269431485825, ["G#5"] = 118262323318899, ["A5"] = 125853393278154, ["A#5"] = 99745152176175, ["B5"] = 138660648674060, ["C6"] = 110812706317973 },
	volume = 0.6, near = 70, -- (its loudness; heard this far)
	perSecond = 24, -- (the server's cap on one player's notes)
}

-- THE HOUSE's swings (29 Nov, the owner: "can you also swing from them?"): pumping and the creak (HuntSwing.client); a
-- recorded loop, Pro Sound Effects' slow wagon (metal jingling, squeaks), quiet and following the swing's speed
H.SWING = {
	pump = 0.75, capDeg = 60, wMax = 2.4, -- (rad/s added a second while pumping; pumping stops past capDeg; its fastest. 3 Dec, the owner: "the swing starts swinging way too fast": 1.7 -> 0.75, it builds over a few swings)
	k = 5.8, dampRide = 0.12, dampFree = 0.55, -- (the pendulum: g / L for a swing about 2.6 s; slowing with a rider, without)
	creak = 9112892531, creakVol = 0.3,
}

-- THE HOUSE's basketball (29 Nov, the owner: "there's a basketball can it be textured and picked up? for a mini game"):
-- HuntBall's numbers. bounce: Pro Sound Effects' rubber smack ("possible use: basketball bouncing"); swish: none yet (no
-- recorded net swish found in the libraries: a basket shows the net's puff without a sound until one is found)
H.BALL = {
	speedMin = 28, speedMax = 62, arcDeg = 14, -- (a shot's speed from a tap to a full 0.9 s hold; the aim raised this much)
	idle = 20, reach = 170, -- (home after this long lying still away from it, or this far from it)
	bounce = 9113899735, swish = nil :: number?,
}

H.PROPS = {
	doorOpen = 0.32, doorReach = 7.5, doorShut = 3.0, -- (a door swings open as you walk into it, shuts this long after)
	tap = 4.0, -- (a tap runs this long)
	tapFill = 5.0, tapDrain = 3.0, tapOn = 25.0, -- (29 Nov: an empty bowl fills in tapFill, a full one drains in tapDrain; a tap left on shuts itself after tapOn)
	fridge = 4.0,
	rollup = 1.6, -- (the garage door's travel)
	ballHome = 12.0, -- (the ball goes home this long after it leaves the lot)
}

-- (3 Dec, the owner: "hiding INSIDE drawers, fridges, closets etc. You clip in and it hides you, but you can still be
-- shot") the hiding spots (server/HuntHide, client/HuntHide.client): HIDE's prompt (R: F is the pieces' own OPEN), its
-- reach, the wait before hiding again, how far the rustle carries, how far out you step, the look-out's turn (degrees)
H.HIDE = {
	hold = 0.25, prompt = 7, reach = 12, again = 2.5, hear = 40, out = 2.8, rustle = "hunt_cloth",
	lookYaw = 35, lookPitch = 20, fov = 48, -- (3 Dec, main: a peek, not a free camera: about 35 degrees each way, a narrow view)
}

-- the store tables' prompts (ShopClient: a prompt's ShopOpen opens the shop on that tab or offer). VIP, coins, cases:
-- the store's own items only (THE ROBUX RULE, roblox/docs/MONEY.md)
H.TABLES = {
	vip = { label = "VIP", open = "tab:bundles" }, -- (the VIP pass is the wide tile at the top of BUNDLES)
	coins = { label = "COINS", open = "tab:coins" },
	cases = { label = "CASES", open = "tab:containers" },
}

-- ------------------------------------------------------------------ the round (stage 2)
H.ROUND = {
	minPlayers = 2, lobby = 20, hide = 18, hunt = 240, fightBack = 120, results = 6, -- (hide = the gunman's intro: 18 s since the owner's look-round and slow push in, 27 Nov)
	gunmanHp = 250, hiderHp = 100,
	-- where a round's copy of its map goes: SITE + (GAP * k, 0, 0) for game k = 0, 1, 2
	-- (17 Dec 2026, the owner: "the shakey guns are back in house hunt") near the world's origin: the house stood at z -90000
	-- and the rounds at -96000, where a part's and the camera's place only exist in steps of 1/128 stud, so a gun a stud
	-- or two from the eye shook by several pixels whenever you moved. keep |x| and |z| under 8192 for anything with a gun
	-- in front of the camera
	site = Vector3.new(3600, 300, 1500), gap = 7000,
	-- the gunman waits out the hide in a sealed dark room this far over the copy's pivot
	pen = Vector3.new(0, 140, 0),
}

-- the gunman's gun: one of the main game's real guns at random (the owner: "a random gun from ar to sniper to shotgun")
H.GUNS = { "ar", "smg", "shotgun", "sniper", "burst", "lmg", "dmr", "lever", "autoshot" }

-- his passives: two of these at random each round. Names are labels (no-flavour-text); `say` is the plain line under it
H.PASSIVES = {
	{ id = "pulse", name = "PULSE", say = "survivors near him show through walls for a moment", every = 25, range = 60, show = 1.5 },
	{ id = "tracks", name = "TRACKS", say = "running survivors leave footprints he can see", fresh = 3.0 },
	{ id = "thick", name = "THICK SKIN", say = "+100 health", hp = 100 },
	{ id = "firm", name = "FIRM STANCE", say = "shoves move him half as far", knock = 0.5 },
}

-- the maps a round plays on: a map already in the place (workspace.Map.<source>), copied for the round, plus where
-- people stand in it (local to the map's pivot). strip = folders taken out of the copy (the zombies' shutters)
-- (3 Dec, the owner: "LOCK HOUSE HUNT to the house map only") every round is on this map (nil = any of MAPS)
H.MAP_ONLY = "house"
H.MAPS = {
	-- (27 Nov, main: no schools, churches, malls or offices of desks, nothing that reads as a real-world attack site: homes,
	-- mansions, backrooms, parks, warehouses. Jankfield High is out of this list for good.) the maps below: spots picked by
	-- tools/roblox/hunt_spots.py from each map's own layout (the house: --y=-2,13.5, its floors only); the house's
	-- weapons placed by hand where they belong (the kitchen's knives and pan, the garage's club, the toy chest's bat)
	{
		-- (3 Dec, for hiding inside things: the round's copy keeps the house's doors, lids, fridges and props, wired like the
		-- lobby's: wire = HuntProps.wire on the copy; only the lobby's own pieces go)
		id = "house", source = "HuntHouse", title = "THE HOUSE", wire = true,
		strip = { "Hunt/Tables", "Hunt/Exit", "Hunt/Board", "Hunt/Zone", "Hunt/LobbyPicks", "Hunt/Spawns", "Hunt/Dummies" }, -- (3 Dec: the lobby's training dummies)
		outside = { 0, -1.5, 70, 0, -1 }, -- (the gunman's intro ends here: the front walk, facing the front door)
		-- (3 Dec, the owner: "the prop gun turns you into a random pre selected prop from the given map!") what a prop gun
		-- can make you here: models in the items kit (ReplicatedStorage[INTRO.kit]) at their own size; a name the kit
		-- doesn't have yet is skipped (the hpg_ set: the vehicles session's prop gun pieces)
		props = { "hiW_chair", "hiW_lamp", "hiW_armchair", "hpg_box", "hpg_plant", "hpg_bin", "hpg_stool", "hpg_basket", "hpg_floorlamp" },
		-- the win films (27 Nov): his walk in from the front door, looking into the living room, toward the dining room, then
		-- on to the fireplace (eye height 5.6); the survivors' regroup in the hall (x, y, z, facing yaw degrees)
		outroWalk = { path = { { -4, 5.6, 37 }, { -5, 5.6, 29 }, { -10, 5.6, 24 }, { -18, 5.6, 25 } },  -- (owner: "walk forward more")
			looks = { { -30, 4.5, 33 }, { -36, 4.0, 13 }, { -46, 4.2, 32 }, { -52, 4.0, 16 } } },        -- (and slower looks round)
		outroGroup = { -2, 0, 14, 180 },
		-- (29 Nov, the owner: "can the tables be in the back yard?") the item tables on the lawn east of the patio, facing the
		-- house; the layout's ITEM_TABLES keeps the spot clear (hunt_house_layout.py)
		tables = { 60, -1.5, -76, 180 },
		outroGroupWalk = { from = { -1, 0, 20 }, to = { -1, 0, 38.5 } }, -- (owner on v6: "walking out toward the door": up the hall to the front door)
		outroDoor = { -3.5, 3.5, 41, 0, 9.8 }, -- (the front doorway: x from, x to, z, floor, height: two leaves swing out as she nears it)
		-- the wreck along his walk (main, 27 Nov: "start the walk with destroyed place"): { piece, x, y, z, yaw, pitch, roll }
		-- in degrees (yaw first, then the tip). No blood, no bodies: things knocked over, a frame askew, a door off its hinge
		outroWreck = {
			{ "hiW_chair", -7, 1.15, 31, 30, 0, 90 }, { "hiW_lamp", -18, 1.2, 27, 70, 90, 0 }, { "hiW_armchair", -26, 1.6, 22, 200, -90, 0 },
			{ "hiW_cushion", -16, 0, 20, 30, 0, 0 }, { "hiW_cushion", -22, 0, 30, 110, 0, 8 }, { "hiW_cushion", -6, 0, 23, 200, 0, 0 },
			{ "hiW_paper", -9, 0.02, 27, 10, 0, 0 }, { "hiW_paper", -10.5, 0.02, 25, 55, 0, 0 }, { "hiW_paper", -6.5, 0.02, 29, 120, 0, 0 },
			{ "hiW_paper", -14, 0.02, 23, 80, 0, 0 }, { "hiW_paper", -19, 0.02, 25, 15, 0, 0 }, { "hiW_paper", -11, 0.02, 30, 160, 0, 0 },
			{ "hiW_frame", -36, 6.5, 39.8, 180, 0, 14 }, { "hiW_door", -10.6, 0, 35.5, 90, -10, 0 },
		},
		gunman = { 3, 0, -21, 0, -1 },
		hiders = {
			{ 93, -1.5, -145 }, { -43, -1.5, 69 }, { -77, -1.5, -149 }, { 55, 13, -19 }, { -55, 13, -37 }, { 99, -1, 37 },
			{ -7, 0, 1 }, { 41, 0, 35 }, { 105, -1.5, -21 }, { -77, -1.5, -75 }, { -77, -1.5, 27 }, { -23, 13, 37 },
			{ -31.5, 0, -50 }, { 17, 13, -53 }, { -51, 0, -7 }, { 19, 13, 4 }, { 27, 0, -29 }, { 67, -1, 9 },
			{ -29, 13, -1 }, { -1, 0, 35 }, { -3, 13, -27 }, { 51, 13, 17 }, { 47, 13, -49 }, { -53, 13, 35 },
		},
		search = {
			{ 55.5, 3.4, -36, "knife" }, { 55.5, 3.4, -20, "pan" }, { 80.5, 2.0, -8.2, "club" }, { 55.5, 15.0, -36, "bat" },
			{ 34, 3.4, -18, "knife" }, { 100, 2.4, 0, "bat" }, -- (28 Nov: on the remodel's worktops 3.2 and toy chest; the knife off the coffee maker) { 73, 1.5, -147, "" }, { 101, 1.5, -127, "" },
			{ -19, 16, 19, "" }, { -51, 3, 11, "" }, { -19, 16, -15, "" }, { 7, 16, 19, "" },
			{ -21, 16, -33, "" }, { 47, 16, -33, "" }, { 53, 16, 1, "" }, { 31, 16, -49, "" },
		},
	},
	{
		id = "backrooms", source = "Backrooms", title = "THE BACKROOMS",
		gunman = { 1, -0.2, 1, 0, -1 },
		hiders = {
			{ -237, 0, -237 }, { 233, 0, 233 }, { -237, -0.2, 235 }, { 233, 0, -235 }, { -101, -0.2, -1 }, { 137, -0.2, -3 },
			{ -3, 0, -235 }, { 3, 0, 211 }, { -223, -13.5, -79 }, { -235, -13.5, 91 }, { 127, 0, -141 }, { 235, 0, 93 },
			{ 105, -0.2, 125 }, { -103, 0, 133 }, { -103, 0, -151 }, { 235, 0, -79 }, { 9, 0, -123 }, { 125, 0, 237 },
			{ -7, -0.2, 99 }, { -211, -0.2, 7 }, { -137, 0, 235 }, { 127, 0, -237 }, { -111, -0.2, -237 }, { 225, -0.2, 5 },
		},
		search = {
			{ 175, 2.9, 173, "knife" }, { -145, 3, 65, "pan" }, { 221, 3, -157, "club" }, { -191, 3, -173, "bat" },
			{ -147, -10.5, -79, "knife" }, { 103, 2.9, -69, "bat" }, { -69, 2.9, 211, "" }, { 165, 3, 77, "" },
			{ 41, 3, 151, "" }, { 43, 3, -185, "" }, { -163, -10.5, 163, "" }, { -55, 3, -195, "" },
			{ -65, 3, -99, "" }, { -41, 3, 153, "" }, { 63, 3, 231, "" }, { 235, 3, 159, "" },
		},
	},
	{
		id = "suburb", source = "SuburbV2", title = "SUBURB",
		gunman = { 0, 0, 2, 0, -1 },
		hiders = {
			{ -148, 0, -104 }, { 148, 0, 104 }, { -74, 0, 104 }, { 82, 0, -104 }, { -38, 0, -36 }, { 30, 0, 56 },
			{ -164, 0, 44 }, { 164, 0, -46 }, { 8, 14, -100 }, { 66, 0, -18 }, { -64, 3.2, 30 }, { 80, 0, 104 },
			{ -80, 0, -104 }, { -146, 0, 104 }, { 80, 12, 48 }, { 162, 0, 44 }, { 144, 0, -104 }, { -164, 0, -46 },
			{ -6, 0, 104 }, { -82, 12, -48 }, { 36, 0, -66 }, { -28, 0, -102 }, { -24, 0, 54 }, { 80, 12, -48 },
		},
		search = {
			{ 36, 3, 100, "knife" }, { -8, 3, -64, "pan" }, { -40, 3, 100, "club" }, { 42, 3, -102, "bat" },
			{ 14, 3, -40, "knife" }, { -66, 3, -20, "bat" }, { -80, 3, 58, "" }, { -36, 3, -72, "" },
			{ 4, 3, 68, "" }, { 42, 3, -38, "" }, { 56, 3, 48, "" }, { -42, 3, 38, "" },
			{ -58, 6.2, -48, "" }, { -14, 3, -42, "" }, { 14, 3, 40, "" }, { 14, 3, -62, "" },
		},
	},
}

-- ------------------------------------------------------------------ stage 3: the hiders' points, traps and weapons
-- points: a hider starts with `start`, earns `alive` every `every` s alive in the hunt, `punch` / `push` for each one that
-- lands on the gunman, `trap` when one of their traps gets him. two traps carried at once
H.POINTS = { start = 40, every = 3, alive = 1, punch = 5, push = 8, trap = 20, carry = 9 } -- (on screen: CASH, $; 3 Dec: carry = the hotbar's 9 slots, every owned item comes along)
-- (3 Dec, the owner: "they're all one time use maybe?") every item is ONE USE a round (the + ones too: they keep their
-- upgrade); a used one stays on the hotbar, greyed, till the next round. After using any item, none for `itemCd` s
-- (a buyer carrying everything can't chain taser, trap and spray in a second). The bat and the fight-back weapons are
-- melee weapons with their swing cooldowns, not items
H.ITEMCD = 3.0
H.TRAPS = {
	{ id = "beartrap", name = "BEAR TRAP", cost = 30, say = "set on the floor: holds him 3 s, 20 damage", hold = 3, dmg = 20, arm = 1.0, reach = 2.8 },
	{ id = "spray", name = "PEPPER SPRAY", cost = 25, say = "one burst: his view goes white for 3 s", range = 12, cone = 45, blind = 3.5 }, -- (3 Dec: the 3 puffs folded into one burst)
	{ id = "taser", name = "TASER", cost = 40, say = "one shot: he can't move or shoot for 2 s", range = 18, cone = 12, stun = 2, shop = false }, -- (the tables only)
	{ id = "smoke", name = "SMOKE BOMB", cost = 20, say = "a cloud that hides everyone in it for 8 s", radius = 14, time = 8 },
	{ id = "marbles", name = "MARBLES", cost = 15, say = "a spill he slips on, 10 s", radius = 7, time = 10 },
	{ id = "decoy", name = "DECOY", cost = 20, say = "footsteps that walk away from it, 10 s", time = 10 },
	-- the tables' own (not in the trap menu): shop = false
	-- (10 Dec: a bandage takes `time` s to put on, the apply clip, then heals; both stop the bleeding: HuntWounds)
	{ id = "bandage", name = "BANDAGES", cost = 0, say = "+35 health, stops bleeding", heal = 35, time = 1.6, shop = false }, -- (3 Dec: one use, +35 so it's still worth a slot)
	{ id = "medkit", name = "MEDKIT", cost = 40, say = "back to full health over 2.5 s, stops bleeding", heal = 100, time = 2.5, shop = false },
	{ id = "propgun", name = "PROP GUN", cost = 40, say = "aim at furniture: become it; moving fast, attacking or a hit breaks it", range = 30, breakSpeed = 9, shop = false },
}
-- (17 Dec 2026, the owner: "let us hold before placing them and if you hold the trap you see like a greyed out or opaque
-- version so you know where its gonna be placed") the items you put down: the first press takes one in your hands, a
-- click places it where its ghost stands (shared/HuntPlace, client/HuntPlacing, HuntItems). reach = studs from you, near =
-- no closer, up / down = how far over or under your feet (a seat is 1.5 up: nobody steps there), turn = degrees a press of R turns it, apart = between two
-- traps, slack = what the server allows for the ping, balls = marbles in a spill. box = the piece's room (studs), mid =
-- its middle along the piece's +X, spill = the marbles' radius (TRAPS.marbles.radius), turns = it has a facing.
-- Everything else in TRAPS works at once, as before
H.PLACE = { reach = 9, near = 2.2, up = 1.2, down = 6, turn = 45, apart = 4.2, slack = 3, balls = 22,
	ballColors = { Color3.fromRGB(122, 150, 176), Color3.fromRGB(176, 150, 118), Color3.fromRGB(150, 170, 140) },
	items = {
		beartrap = { box = Vector3.new(6.2, 0.7, 1.9), mid = 0.9, turns = true },
		marbles = { spill = 7 },
	} }
-- (10 Dec 2026, the owner after a phone play: "If you're shot in house hunt, you move slower"; "You slowly bleed out to
-- death once a certain point unless you have bandage or medkit"; "We need animations for bandage application")
-- server/HuntWounds + client/HuntWounds.client: a survivor runs at 1 - slowMax x the share of health gone; under
-- SPLAT.trailBelow they lose bleedRate health a second in the hunt till a bandage or a medkit treats it (till the next
-- hit). anims = the apply clips (mocap, upper body; stand-ins till the owner's Mixamo picks), from..to = the stretch
-- of the clip played (s), paced to fit the item's time; label = the word on your screen while you bleed.
-- bandage: the vault's arm stretch, 3.0-5.0 s (the left forearm pulled across the chest, the right hand, with the roll,
-- at it: main, 10 Dec, "forearms up and crossed in front of the chest"; the examine take read too subtly). medkit: the
-- object-examine take's hands-together stretch (70711655469801 / 118267716992724; the one-hand examine
-- 124650658623680 / 139270711908273 held an arm out to the side)
H.WOUNDS = { slowMax = 0.35, bleedRate = 1.0, label = "BLEEDING",
	anims = { bandage = { R15 = 98681202681230, R6 = 85155463459484, from = 0, to = 2.0 },
		medkit = { R15 = 70711655469801, R6 = 118267716992724, from = 1.5, to = 3.6 } } }
-- (10 Dec 2026, the owner: "Allow other players to shelter grab you, they have to button mash to get out, stealth grab
-- has a long cooldown for survivors"; their reference: a Roblox zombies game's STEALTH GRAB) server/HuntGrab +
-- client/HuntGrab.client: a survivor in the hunt sneaks up BEHIND someone (the hunter or another survivor: within
-- reach studs, in a cone of cone degrees ahead of you, their back to you: their look . the way to them > behind) and
-- holds them in front, offset studs out, welded to you: they can't move or shoot (StunUntil); you walk at slow x. They
-- break free with need presses (mashGap s apart at least; SPACE / pad A / the phone's BREAK FREE); free, you're stunned
-- brokeStun s and they step away (freeKnock). It ends anyway after hold s, or on your key again (a drop). A grab costs
-- cd s (survivors: long), a miss missCd. anims: the stand-ins till the owner's Mixamo picks (grabber: the super push's
-- lean-in held; held: the scared hunch)
H.GRAB = { reach = 4.5, cone = 55, behind = 0.25, offset = 2.2, hold = 6, need = 12, mashGap = 0.07, slow = 0.6,
	brokeStun = 1.2, freeKnock = 28, cd = 45, missCd = 1.5,
	anims = { grabber = { R15 = 104038964955526, R6 = 118358482483972 }, held = { R15 = 119535704799687, R6 = 105073434259680 } } }
-- the item tables (owner, 27 Nov): outside by the garage (a map's `tables` = { x, y, z, yaw }; else its first hider spot),
-- every survivor starts in front of them and takes ONE before the hunter is let out (the hide). Paid ones cost the
-- round's cash (POINTS.start buys exactly one); never coins, never Robux (THE ROBUX RULE). `weapon` = held in the hand
H.PICKS = {
	on = true,
	-- (29 Nov, the owner: "med kit bear trap etc should all be purchasable from before the match not after!") the item
	-- is chosen in the lobby's HOUSE HUNT loadout (client/HuntLoadout) and given when the round starts; no tables in a round
	preMatch = true,
	most = 2, -- (3 Dec, the owner: "select MULTIPLE items to bring": this many, the survivor's two slots)
	-- (3 Dec, the owner: "you can bring in as many of the items that you purchased": owned ones all come along; the FREE
	-- picks keep this cap; rented ones (coins a round) as many as you can pay for)
	freeMost = 2,
	-- (main on v1545: big things you can tell apart, on short tables) the kit table at tableScale, two items a table at
	-- itemScale (an item's own scale / yaw on top), gap studs between tables
	tableScale = 0.7, itemScale = 1.6, gap = 2.6,
	items = {
		{ id = "bandage", name = "BANDAGES", price = 0 },
		{ id = "bat", name = "BASEBALL BAT", price = 0, weapon = "bat", scale = 0.75, yaw = 28 },
		{ id = "spray", name = "PEPPER SPRAY", price = 0 },
		{ id = "beartrap", name = "BEAR TRAP", price = 0 },
		{ id = "medkit", name = "MEDKIT", price = 40 },
		{ id = "taser", name = "TASER", price = 40 },
		{ id = "propgun", name = "PROP GUN", price = 40 },
	},
}
-- HOUSE HUNT's unlocks (owner, 29 Nov: "Some items are coins, but you can buy them permanently with robux and the
-- upgraded versions are only robux push you can get with coins super push and punch are robux"; THE ROBUX RULE's one
-- exception). Owned for good in shop-gui's Purchases ledger (Purchases.huntOwns; the player attribute HuntOwn; prices
-- in Shop.MONEY.hunt). With `on`: a paid pick costs `pick` coins a round unless you own it, an owned "+" gives the
-- upgrade instead, and the moves need owning (a player with none still hides, runs, uses items and gets up). Off:
-- everything as before (the round's cash, every move free). Studio tests: ReplicatedStorage attribute HuntShopTest
H.SHOP = {
	on = false, -- (off until shop-gui's products exist and the owner says yes)
	-- (prices: Shop.MONEY.hunt, shop-gui's: perRound = a paid pick's coins a round, robux = to own, coins = a coin unlock)
	items = { medkit = "hunt_medkit", taser = "hunt_taser", propgun = "hunt_propgun" }, -- an item's unlock ("_plus" = its upgrade)
	moves = { push = "hunt_push", super = "hunt_superpush", punch = "hunt_punch" },
	moveNames = { hunt_push = "PUSH", hunt_superpush = "SUPER PUSH", hunt_punch = "PUNCH" }, -- (the lobby's moves table)
	-- the upgrades: a modest step, the base stays fully useful (heals in 1.8 s, not 2.5; stuns 2.5 s, not 2; two disguises)
	plus = { medkit = { time = 1.8 }, taser = { stun = 2.5 }, propgun = { breakSpeed = 14 } }, -- (3 Dec: one use each; the prop gun's + holds while you walk)
}
function H.shopOn(): boolean
	if H.SHOP.on then return true end
	return game:GetService("RunService"):IsStudio() and game:GetService("ReplicatedStorage"):GetAttribute("HuntShopTest") == true
end
-- (clients) does this player's HuntOwn list hold id, or (base = true) its "+"
function H.ownsAttr(p: Player, id: string, base: boolean?): boolean
	if not H.shopOn() then return true end
	local list = p:GetAttribute("HuntOwn")
	if type(list) ~= "string" then return false end
	for w in string.gmatch(list, "[^,]+") do
		if w == id or (base and w == id .. "_plus") then return true end
	end
	return false
end

-- the FIGHT BACK weapons (a search spot's find): held in your right hand, swung with the punch (the server judges it)
H.WEAPONS = {
	knife = { name = "KITCHEN KNIFE", dmg = 35, reach = 6.5, cone = 45, cd = 0.45, kb = 10, up = 4 },
	pan = { name = "FRYING PAN", dmg = 40, reach = 7.0, cone = 50, cd = 0.7, kb = 40, up = 14 },
	club = { name = "GOLF CLUB", dmg = 45, reach = 8.5, cone = 45, cd = 0.8, kb = 25, up = 10 },
	bat = { name = "BASEBALL BAT", dmg = 50, reach = 7.5, cone = 50, cd = 0.9, kb = 30, up = 10 },
	search = 1.5, -- (s held to search a spot)
}

-- ------------------------------------------------------------------ the gunman's intro (owner, 27 Nov; HUNT.md section 11)
-- a cinematic on the gunman's screen only, as long as the hide (ROUND.hide): his room, the build, the snap, outside, the
-- turn. Two rooms on the same beats (the owner: "we can try both"): A their bedroom (a PC screen's light), B an attic
-- (an old TV's static). set = "A", "B" or "both" (each round the other one). Each map's `outside` = where he comes in
-- (x, y, z, facing x, z; local to the map); a map without one lets him out at its `gunman` spot as before
H.INTRO = {
	on = true,
	set = "A", -- (owner, 27 Nov: the gunman's intro is room A, the bedroom; B the attic is the hiders' win film's)
	kit = "JankfireHuntIntro", -- (ReplicatedStorage: hiA_room, hiA_props, hiB_room, hiB_props; HuntBuild.importIntro)
	outsideLead = 8.8, -- (s before the hunt: he stands at the map's outside spot from the cut outside (beats.outside), held still)
	outsideEarly = 1.3, -- (v20: the server places him this long before the cut outside: the client must see him there first)
	-- mocap (the vault's Mixamo clips, mixamo_r15.py; R15 and R6). calm = ANIMS idle
	anims = {
		-- (snap, owner 27 Nov: "I wanted to be staring straight up": the vault's Victory Idle 3, frames 15-29, the face
		-- 74 deg up and square to the hips; the old snap, a boxing head hit, peaked twisted 133 deg off them)
		-- (snapTop: the same face-up with the arms left unkeyed: v13's raised fist covered her face from above; the
		-- full one stays for outside, where her hands come down slowly)
		-- (4 Dec, main for the owner after the two takes: look = the owner's 3 Dec 05 looking down, was the vault's head
		-- nod 108845709130342 / R6 95541089023402; build and behind stay these, they keep the face close-ups framed)
		R15 = { crazy = 136466865725956, nod = 130020646585198, shake = 116523207869437, snap = 99336910488698, look = 131066262693752, snapTop = 123559013651150 },
		R6 = { crazy = 86292029421586, nod = 78893331405051, shake = 137563690783496, snap = 110975607602455, look = 100199707587703, snapTop = 131306120175253 },
		-- (3 Dec: the owner's Mixamo batch 01-05b, uploaded whole, NOT yet in the film: windows picked at the film check)
		next = { R15 = { agitated = 91483312064385, twitch = 119561163849773, scream = 125940993156967, lookUp = 100688453948589, lookDown = 131066262693752, lookAround = 138719450088564 },
			R6 = { agitated = 77768541498526, twitch = 136807162244015, scream = 133515921938723, lookUp = 117955364402044, lookDown = 100199707587703, lookAround = 105715442709535 } },
		-- (4 Dec, the film check: the takes on the film's beats while the workspace attribute HuntIntroTry = "try": build =
		-- 01 agitated, behind = 02 twitch, look round = 05b, look down = 05. The snap stays the live Victory Idle (74 deg,
		-- the owner's straight-up stare): 04's face-up rise tops out at 51 (cut as hunt_intro_lookup_r15 84218740675851 /
		-- _top_r15 91223004423691, unused); the dutch keeps the live head shake. R6 keeps the live set)
		try = { R15 = { crazy = 91483312064385, nod = 119561163849773, look = 131066262693752, around = 138719450088564 } },
	},
	static = { 72310839769760, 86008837872701, 122572333792473, 98994588240705 }, -- (B's screen: soft grey noise, nothing readable)
	-- recordings only, no voices. the owner's order (27 Nov): the room's hum (PC fans, a fridge), a heartbeat getting
	-- louder and faster, then peace: birds outside. a table is a Roblox library id (Pro Sound Effects / APM, under the
	-- EFFECTS volume) with its level and an optional slice; a string is the game's own library by name (Sfx)
	sounds = {
		-- (owner, 27 Nov: "it's missing that fridge hum and fans... static... birds... heartbeat": all were there, far too quiet:
		-- hum -33 dB, heartbeat peaks -15, birds -38 in the recording; all raised about 9-10 dB)
		hum = { id = 9125446564, vol = 0.5 },                          -- (PSE: Command Room Tone, Deep Air Conditioning Hum 2)
		heart = { id = 9043365842, vol = 0.6 },                        -- (APM, Epic Score: HEARTBEAT 02 96BPM; sped up, pitch held)
		birds = { id = 9116969466, vol = 10 },                         -- (PSE: Morning Birds 2, active chirping: a quiet recording)
		burst = { id = 9126097362, vol = 0.7, region = { 0.0, 0.7 } }, -- (Television Static: a burst on the cut outside; v11 -3 dB peak)
		hiss = { id = 9126097362, vol = 0.35, region = { 3.0, 8.0 } }, -- (PSE: Television Static, constant: room B's TV)
		-- (owner, 28 Nov: "there's like an explosion sound effect I don't think an actual explosion fits but it does need some
		-- sort of suspense sound effect") the snap's sting: a library stinger that rises into its hit; `at` = where the hit
		-- lands in the clip (s, measured), so it starts that long before the snap; `fade` = its tail fades out by then on the
		-- cut outside (the peace)
		buzz = "zm_flicker", hit = { id = 9120734288, vol = 0.6, at = 2.5, fade = 1.2 }, -- (PSE: Whoosh Slam 1, measured 29 Nov: a long suck swelling
		-- from 1.25 s into a metallic hit at 2.53 s, its tail gone by 4.0; the "Whoosh Impact" takes rise only 0.3 s, the piano not at all)
	},
	-- the heartbeat's build: from `from` (s on the 16 s beats) to the snap it goes from rate[1] to rate[2] times its
	-- 96 BPM and from gain[1] to gain[2] of its level, while the hum ducks to `duck` of its own
	heart = { from = 2.6, rate = { 0.85, 1.85 }, gain = { 0.12, 1.0 }, duck = 0.35 },
	-- the owner's grade (27 Nov): muted colour ("not that grey!! I just wanted muted colors"; v1460's -0.82 was near
	-- grey) over the whole film, lifting with the bars as the lens goes into first person
	grade = { saturation = -0.45, contrast = -0.05, brightness = 0.01, tint = Color3.fromRGB(240, 243, 247), blur = 0.75 },
	-- the film's beats, s on an 18 s hide (k scales them to the real one). 27 Nov (owner): the room's opening trimmed,
	-- a look round outside as his hands come down, a hold behind him and a slow push into first person
	beats = { push = 1.6, profile = 2.8, build = 4.0, behind = 5.0, dutch = 5.9, face = 6.8, rush = 7.6, snap = 8.3,
		outside = 9.7, around = 10.8, swing = 13.4, hold = 15.4, enter = 16.2, bars = 16.4 }, -- (the top-down snap held 1.4 s; v15: the smooth push again)
	-- (owner on v11: "why is she still shakey or bouncy?": the breathing idle swayed her hips 19 cm and the 11 s look round
	-- was squeezed into 2.6 s, 4x its speed) the look round now plays a 3.7 s slice at `look` x, over the idle at `idle` x
	calm = { idle = 0.3, look = 1.35 },
	-- the look round's clip (upper body, R15 and R6: the vault's Mixamo Frisk Look Around, mixamo_r15.py --upper); the
	-- relaxed stand his hands come down into is ANIMS idle
	-- (4 Dec, main for the owner: the owner's 3 Dec 05b looking around; was 07_frisk_look_around frames 21-131,
	-- R15 104585605452755 / R6 116576022390941)
	lookAround = { R15 = 138719450088564, R6 = 105715442709535 },
	-- (main, 27 Nov: a dressed-up avatar's close-ups were a white jumble of frills) whatever he wears between the lens
	-- and the face (or hands) fades to `fade`, and anything within `near` studs of the lens
	lens = { fade = 0.92, near = 0.35 }, -- (owner on v11: "her hair is like invisible or clear?": only what the lens is inside fades)
	-- the hit-stop on the snap: `at` s after it starts, his body holds for `len` s while the lens kicks
	hitstop = { at = 0.17, len = 0.35 }, -- (as the face lands straight up after the whip: a held beat)
}

-- the round's win films (the owner, 27 Nov: "it was just a game you were playing"; HuntOutro.client): everyone in the
-- round sees the winners' film (len s), then the results card. Beats on an 11 s film: the house until the glitch, the
-- static, the pull back out of the screen, the reveal. Stand-in mocap from the vault until the Mixamo list lands
-- (MIXAMO-CLIPS-NEEDED: Sitting, Typing, Sitting Clap, High Five): seated breathing, seated arm stretch, upper-body
-- clapping / cheering / fist pump (mixamo_r15.py --upper). sitDrop: how far the seated clip drops the hips below the root
H.OUTRO = {
	on = true,
	len = 13, -- (owner, 27 Nov: a longer walk, slower looks)
	beats = { glitch = 5.8, pull = 6.3, reveal = 8.9 }, -- (main on v8: the pull out ran long in the dark: 2.6 s now)
	-- (main on v8: the pull out read near black on a phone) a soft fill rides with the lens from the pull, down to `reveal`
	fill = { brightness = 0.7, range = 14, reveal = 0.2 },
	-- the survivors' walk through her eyes (owner, 27 Nov: "Hiders winning can it be first person like how the hunters
	-- is?"): { s, yaw (deg, + = left), pitch (deg) } keys on her view: nervous glances, a pause, one look back over her
	-- shoulder at the friends trailing (about 1 s), then forward again
	-- (owner on v6: "the turns should be smoother!!": fewer, longer turns, smootherstep, the door straight ahead at the end)
	hiderLooks = { { 0, 0, -3 }, { 0.9, 0, -3 }, { 2.1, -150, -6 }, { 2.7, -150, -6 }, { 3.9, 0, -3 }, { 4.3, 12, -2 },
		{ 4.8, 0, -1 }, { 5.6, 0, 0 } },
	doorAt = 4.5, -- (s: the front door swings open, daylight spills in)
	hitstop = 0.2,
	sitDrop = { R15 = 1.2, R6 = 1.4 }, sitBack = 0.2, -- (then each sitter's hips are fitted onto the seat: HuntOutro)
	walk = { R15 = 507777826, R6 = 180426354 }, walkSpeed = 0.55, -- (Roblox's own walks, slowed: the survivors' walk)
	stretchSpeed = 0.75, -- (owner: "make them stand up slower it's too snappy")
	-- the survivors' walk (owner on v4: "one should lead and the other should lag behind it shouldn't be synchronized!
	-- Also she doesn't look scared at all!!"): she leads at `pace` studs/s (uneven by `uneven`), hunched with her arms in
	-- (the vault's Hit Stomach held, over Roblox's walk slowed) and glancing round (the look round on her head alone); the
	-- rest trail `back` studs behind and `side` across, each on their own walk speed and step phase, one stopping for a
	-- look back (`pauseAt` s, for `pauseLen`) then hurrying (`hurry` x) to catch up
	scared = { hunch = { R15 = 119535704799687, R6 = 105073434259680 }, glance = { R15 = 119056755652281, R6 = 115269372937672 },
		hunchWeight = 0.85, walkSpeed = 0.45, pace = 3.0, uneven = 0.12 }, -- (to the door by the static)
	group = {
		{ side = 0, back = 0, speed = 0.4, phase = 0 },
		{ side = -1.4, back = 2.8, speed = 0.5, phase = 0.37 }, -- (v6, first person: the nearest filled the look back)
		{ side = 1.8, back = 4.6, speed = 0.47, phase = 0.71, pauseAt = 1.7, pauseLen = 0.9, hurry = 1.5 },
		{ side = -0.5, back = 6.2, speed = 0.53, phase = 0.18 },
	},
	anims = {
		R15 = { sit = 123982609501233, stretch = 124144468077269, clap = 119842197482812, cheer = 99464849720944, pump = 82176434072280 },
		R6 = { sit = 91069648707561, stretch = 86402846376882, clap = 72835829513855, cheer = 134314727808662, pump = 114524043495459 },
		-- (3 Dec: the owner's Mixamo batch, uploaded, NOT yet in the films: to swap in after a film check) typing = room
		-- A's loop at the PC (its keys sound already plays), sitdesk = room B's seated friends' loop, sitclap = their clap
		next = { R15 = { typing = 132972585817973, sitdesk = 108403162310018, sitclap = 125956354998260 },
			R6 = { typing = 108368928248019, sitdesk = 102257041645107, sitclap = 126831785342398 } },
	},
	-- recordings only, no voices (Pro Sound Effects); claps are single hand claps, each at one friend (never a crowd)
	sounds = {
		house = { id = 9116969466, vol = 6 },                          -- (Morning Birds 2: outside, through the walls; v5: -48 dB, silent)
		houseTone = { id = 9125446564, vol = 0.3 },                    -- (the house's own quiet room tone under it)
		heart = { id = 9043365842, vol = 0.45 },                       -- (the survivors' walk: the intro's heartbeat, under it)
		burst = { id = 9126097362, vol = 1.1, region = { 0.0, 0.7 } },  -- (Television Static: the switch-on burst; v5 peaked -17)
		hum = { id = 9125446564, vol = 0.5 },                          -- (room A: the PC's fans; the intro's hum)
		hiss = { id = 9126097362, vol = 0.4, region = { 3.0, 8.0 } },  -- (room B: the TV's static; v3: -44 dB)
		keys = { id = 9113142993, vol = 1.0 },                         -- (Apple Keyboard 28: keys)
		-- (v4 recording: the pads and claps together peaked -0.1 dB, all halved)
		pad = { id = 9119719128, vol = 0.5 },                          -- (Switches: buttons on a video controller)
		creak = { id = 9116257140, vol = 0.6 },                        -- (Leather Sofa 4: body movement)
		claps = { { id = 9114763105, vol = 0.25 }, { id = 9114762817, vol = 0.25 }, { id = 9114763106, vol = 0.25 }, { id = 9114762823, vol = 0.25 } },
	},
}

-- the hiders' intro (owner, 27 Nov: "if you get survivor you get a small cinematic of your character walking scared in
-- the map?.. and then it says survive!! You can skip it!! It'll be short regardless"; HuntHiderIntro.client): len s on
-- each hider's own screen as the round starts, added to the hide (HuntRound) so it costs no hiding time. Their own body
-- walks scared up to their spot (Roblox's walk slowed + the intro's look round), then SURVIVE in A's hero type with a
-- hit, and the lens glides back to the game's camera. Skip: Space, B, a tap
H.HIDER_INTRO = {
	on = false, -- (owner, 27 Nov: "scratch that no cinematic for survivor!! When you load in, it'll tell you survivor")
	len = 5,
	title = 1.6, -- (s of SURVIVE at the end; it fades over the last `home` s, then a cut to the game's camera)
	home = 0.35,
	walkFrom = 7, walkSpeed = 0.45, -- (studs behind their spot they start; the walk's speed)
	-- recordings only: the intro's heartbeat a little quicker and under its level, the game's own impact on the word
	sounds = {
		heart = { id = 9043365842, vol = 0.45, speed = 1.15 },
		hit = "boom", hitVol = 0.5, -- (v1: the boom peaked -1.7 dB)
	},
}

-- the survivors' role card (owner, 27 Nov: "no cinematic for survivor!! When you load in, it'll tell you survivor!!"):
-- SURVIVOR in A's hero type hits in with the game's own impact as they land in the round, holds, fades. It never stops
-- them moving and costs no hiding time. (HuntHiderIntro.client)
H.ROLE_CARD = { on = true, word = "SURVIVOR", delay = 0.35, hold = 1.7, fade = 0.5, hit = "boom", hitVol = 0.5 }

return H
