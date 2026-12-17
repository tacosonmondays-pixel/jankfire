--!strict
-- the loot: what is in a Crate, a Duffel Bag and a Spray Can, the rarities and their weights, and the odds a player
-- sees before every open. the web game's own tables (shared/cosmetics.js: RARITY, CONTAINERS, rollPick), read by the
-- server (Loot.luau rolls with them) and by the clients (the shop shows the odds, Opening draws the cards).
--   crate: weapon skins (web COSMETICS.model + SKINS_2). a skin rolls only once its model is in the place
--          (ReplicatedStorage.JankfireSkins.<id>); until then the crate is "coming soon".
--   bag:   the Duffel Bag: hats (live), kill effects and emotes (Flair, live), the player card's looks (CardStyles),
--          effects and grapples (not on Roblox yet).
--   spray sets (20 Nov 2026): six Spray Cans, each a themed set of wraps (L.SPRAY_SETS). the first Spray Can, "spray",
--          held every wrap: unopened ones still open from that whole pool, but it isn't sold or given any more.
-- free items are owned by everyone and never roll; `ach` items (achievement rewards) are never in a container.
-- a wrap or a hat is won for ONE gun (the owner, 16 Nov): what you own is (cosmetic, gun) pairs, "galaxy@ar". a roll
-- never gives a pair you already own: a rarity by weight among the rarities you still have a pair left in, a gun evenly
-- among the guns with something of it left, then any of those (web rollPick, on pairs). so the odds depend on what you own.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = script.Parent
local Roster = require(Shared:WaitForChild("Roster"))
local GunHats = require(Shared:WaitForChild("GunHats"))
local GunHatData = require(Shared:WaitForChild("GunHatData")) :: any

local L = {}

L.KINDS = {} :: { string } -- (every container id: filled in with L.CONTAINERS below)

-- the web game's weights; the colours are ours (muted, the serious look), in the web game's order of hues
L.RARITY_ORDER = { "common", "rare", "epic", "legendary", "exotic" }
L.RARITY = {
	free = { name = "Free", weight = 0, color = Color3.fromRGB(150, 156, 166) },
	common = { name = "Common", weight = 55, color = Color3.fromRGB(122, 178, 104) },
	rare = { name = "Rare", weight = 28, color = Color3.fromRGB(78, 150, 226) },
	epic = { name = "Epic", weight = 13, color = Color3.fromRGB(162, 108, 226) },
	legendary = { name = "Legendary", weight = 4, color = Color3.fromRGB(240, 178, 52) },
	-- (20 Nov 2026, the owner: "If theyre animated theyre exotic rarity": the wraps whose pattern moves, Roster.EXOTIC.
	-- 1 to the others' 100: in a spray set (three each) about one open in a hundred. its colour is our own rose)
	exotic = { name = "Exotic", weight = 1, color = Color3.fromRGB(232, 74, 108) },
	-- (11 Dec 2026) the BETA skins' own (Shared.BetaSkins, SkinSets set_beta): never rolls (weight 0, not in RARITY_ORDER)
	beta = { name = "Beta", weight = 0, color = Color3.fromRGB(205, 120, 80) },
}

export type Item = { type: string, id: string, key: string, name: string, rarity: string, weapon: string? }

L.TYPE_NAMES = { wrap = "Wrap", hat = "Hat", skin = "Skin", effect = "Effect", kill = "Kill Effect", emote = "Emote", grapple = "Grapple",
	spray = "Spray", border = "Card Border", banner = "Card Banner", title = "Card Title" }

-- ------------------------------------------------------------------ other sessions' gun-less cosmetics (hooks)
-- modules next to this one, all of one shape: CardStyles (the player-profiles session's card looks: border / banner /
-- title) and Flair (the flair session's kill effects and emotes, 17 Nov, the owner: "kill effects and grapples should be
-- gacha too!!"). if one is in the place, its TYPES are owned like skins (key = the bare id, not on a gun) and roll from
-- its CONTAINER. the shape: TYPES = { t }, info(t, id) -> { name, rarity, vip? }?, ORDER[t] = { ids }, CONTAINER =
-- "bag", optional forSale(t) -> { item } (what may roll; else every non-free id of ORDER), optional isVip(t, id),
-- optional picture(t, id, frame) (the reel's card and the prize that comes up out of the container)
L.HOOKS = { "CardStyles", "Flair" }
local hookMods: { [string]: any } = {}
local function hookList(): { any }
	local out = {}
	for _, name in L.HOOKS do
		local c = hookMods[name]
		if c == nil then
			-- (looked for again while it isn't there: a client may ask before the module has replicated)
			local m = Shared:FindFirstChild(name)
			if m and m:IsA("ModuleScript") then
				local ok, x = pcall(require, m)
				c = if ok and type(x) == "table" and type(x.TYPES) == "table" and type(x.info) == "function" then x else false
				hookMods[name] = c
			end
		end
		if c then table.insert(out, c) end
	end
	return out
end
-- the hook module that owns this gun-less type and its name ("CardStyles" / "Flair"), or nil
function L.hookFor(t: any): (any, string?)
	if type(t) ~= "string" then return nil, nil end
	hookList()
	for _, name in L.HOOKS do
		local c = hookMods[name]
		if c and table.find(c.TYPES, t) then return c, name end
	end
	return nil, nil
end
function L.cardStyles(): any
	hookList()
	return hookMods.CardStyles or nil
end
local function isHookType(t: any): boolean
	return (L.hookFor(t)) ~= nil
end
-- a player card's look (shown as PLAYER CARD), not a kill effect or an emote
function L.cardLook(t: any): boolean
	local _, name = L.hookFor(t)
	return name == "CardStyles"
end
-- a type you own without a gun: skins (already one gun's) and the hooks' types
function L.gunless(t: string): boolean
	return t == "skin" or isHookType(t)
end
-- every type that can be owned (Loot.luau keeps a list per type)
function L.ownTypes(): { string }
	local out = { "wrap", "hat", "skin" }
	for _, c in hookList() do
		for _, t in c.TYPES do if not table.find(out, t) then table.insert(out, t) end end
	end
	return out
end

-- set: the name of what's in it (the owner, 20 Nov 2026: "the current skins in the case set is case 1, duffel bag set
-- 1"); label: the name and the set in one, where one line is all there is (INVENTORY, the opening's title)
L.CONTAINERS = {
	crate = { name = "Crate", plural = "Crates", set = "Case 1", label = "Crate · Case 1", desc = "weapon skins", types = { "skin" } },
	bag = { name = "Duffel Bag", plural = "Duffel Bags", set = "Duffel Bag Set 1", label = "Duffel Bag · Set 1", desc = "hats, kill effects, emotes and grapples", types = { "hat", "effect", "kill", "emote", "grapple" } },
	-- (the first Spray Can: every wrap. legacy: never sold or given again (a new grant of it is a spray set: L.fresh);
	-- the ones in saves still open, from this whole pool)
	spray = { name = "Spray Can", plural = "Spray Cans", set = "Mixed", label = "Spray Can · Mixed", desc = "wraps and sprays", types = { "wrap", "spray" }, base = "spray", legacy = true },
} :: { [string]: any }

-- ------------------------------------------------------------------ the spray sets
-- (the owner, 20 Nov 2026: "can you divide the sprays into different sets?"): the wraps that can roll, in six themed
-- sets, each its own Spray Can with its own pool and odds, the can's cap and stripe in the set's colour (band). every
-- such wrap is in exactly one set, and every set has three of the moving ones (Exotic: Roster.EXOTIC), so each set's
-- Exotic chance is the same. a wrap added to Roster and in no set here goes in the newest set (L.SPRAY_LOOSE; Studio's
-- output says so): give it one. the ids start with "spray" (LootFloor sizes them by that) and are letters only (the
-- LootStock attribute is read with %a). each list: commons, rares, epics, legendaries, then its three Exotics.
-- (27 Nov: the wraps audit retired Opal, Galaxy, Damascus, Receipt and QR Code (Roster.RETIRED: their owners keep them,
-- no can rolls them); Liquid Chrome and the new Molten move, so Exotic. Holo Foil went to Cosmic, Molten into Wild,
-- Market Crash to Luxe: three Exotics a set again, a Legendary in all but Japan)
-- (27 Nov, pass 2: nine more retired (Lava, Kintsugi, Urushi Maki-e, Verdigris, Marble, Moss: they read AI; Cream,
-- Hot Magenta, Gold: flat twins of other wraps), and Liquid Chrome stays a plain Legendary. 15 Exotics are left for six
-- sets: Japan, Diner and Office keep three, Cosmic, Luxe and Wild two (Holo Foil back to Luxe). Tiger went to Japan and
-- Amethyst Geode to Luxe, each set's thin rarity)
-- (27 Nov, pass 3, the repeats-and-circles audit: 21 more retired, 35 in all. 12 Exotics are left: two a set again,
-- Vaporwave to Office beside Circuit Board; Market Crash to Office, its one Legendary. 65 wraps can roll)
-- (same day, the owner: "Stamped ones are okay if it's a pattern": 12 back (Roster c68a332). they return to their sets;
-- 14 Exotics: Diner and Office three (Neon Hex to Diner's neon, CRT to Office's screens), the rest two; Market Crash
-- back to Luxe. 77 wraps can roll)
-- (the owner's final list, same day: Spreadsheet stays retired; Lava, Kintsugi, Marble, Wood Burl and Moss come back.
-- 16 Exotics: Luxe, Wild, Diner and Office three (Kintsugi to Luxe, Lava to Wild), Cosmic and Japan two. Moss to Japan,
-- Marble to Luxe, Wood Burl to Wild. 81 wraps can roll)
-- (same day, the owner: "I like both urushi and bubblegum": Bubblegum to Diner beside the other sweets, Urushi Maki-e
-- to Japan, its second epic. neither is Exotic, so the 16 stay and so does each can's Exotic chance. 83 wraps can roll)
L.SPRAY_SETS = { "spraycosmic", "sprayjapan", "sprayluxe", "spraywild", "spraydiner", "sprayoffice" }
local SPRAY: { [string]: any } = {
	spraycosmic = { "Cosmic", Color3.fromRGB(118, 92, 206), { "sky", "navy", "matte", "ice", "ghost", "neon", "fade", "rainbow", "nebula", "blackhole" } },
	sprayjapan = { "Japan", Color3.fromRGB(196, 66, 56), { "mint", "teal", "seigaiha", "asanoha", "shibori", "washi", "crackle", "moss", "tiger", "urushi", "koi", "sakura" } },
	sprayluxe = { "Luxe", Color3.fromRGB(40, 146, 112), { "chrome", "brushed", "granite", "marble", "jade", "carbon", "titanium", "geode", "stonks", "lchrome", "kintsugi", "holo", "stained" } },
	spraywild = { "Wild", Color3.fromRGB(222, 114, 44), { "camo", "urban", "arctic", "desert", "hivis", "jersey", "burl", "digital", "denim", "plaid", "zebra", "meat", "lava", "aurora", "molten" } },
	spraydiner = { "Diner", Color3.fromRGB(222, 108, 150), { "cherry", "lemon", "grape", "creamsicle", "sprinkles", "bubblegum", "watermelon", "candycorn", "cheese", "china", "bowling", "memphis", "arcade", "dice", "racing", "glitch", "lavalamp", "tokyo", "hex" } },
	-- (4 Dec 2026: the Ugly Sweater left Office for the Christmas Spray Can, main's call: Roster.EVENT.xmas, sprayxmas)
	sprayoffice = { "Office", Color3.fromRGB(64, 128, 206), { "white", "tape", "tangerine", "lime", "hazard", "barcode", "bubblewrap", "numsoup", "missing", "corp", "circuit", "vapor", "crt" } },
}
L.SPRAY_LOOSE = L.SPRAY_SETS[#L.SPRAY_SETS]
L.SPRAY_OF = {} :: { [string]: string } -- (a wrap id -> its set's container id)
for _, id in L.SPRAY_SETS do
	local s = SPRAY[id]
	L.CONTAINERS[id] = { name = s[1] .. " Spray Can", plural = s[1] .. " Spray Cans", set = s[1] .. " Set", label = s[1] .. " Spray Can",
		desc = "wraps", types = { "wrap" }, base = "spray", band = s[2], wraps = s[3] }
	for _, w in s[3] do L.SPRAY_OF[w] = id end
end
-- ------------------------------------------------------------------ an event's containers (4 Dec 2026, Christmas)
-- (the owner: "custom case and spray and duffel bag stuff for an event shop!"; Shared.EventConfig, shop-gui). each
-- has event = its EventConfig key: the shop sells it only on that event's tab while the event is on (never on CRATES);
-- what rolls in it is only that event's things (L.eventOf), and those roll nowhere else. its model is JankfireLoot.<id>
-- (else its family's, base, tinted with band). stock already won opens any time, the event over or not
L.EVENTS = { xmas = { "cratexmas", "bagxmas", "sprayxmas" } } :: { [string]: { string } }
local XMAS_RED = Color3.fromRGB(200, 44, 52)
-- (12 Dec 2026, the launch, main for the owner ("Ship SMG and pistol"): the case rolls the Christmas skins AND the
-- Christmas wraps and hats, at the rarity weights; needs = "skin": it stays hidden (L.soon) till at least one Christmas
-- skin is in the place. a later skin row with event = "xmas" joins it, odds and all, with no other change)
L.CONTAINERS.cratexmas = { name = "Christmas Case", plural = "Christmas Cases", set = "Christmas", label = "Christmas Case",
	desc = "Christmas weapon skins, wraps and hats", types = { "skin", "wrap", "hat" }, needs = "skin", kindFirst = true, base = "crate", event = "xmas", band = XMAS_RED }
L.CONTAINERS.bagxmas = { name = "Christmas Duffel Bag", plural = "Christmas Duffel Bags", set = "Christmas", label = "Christmas Duffel Bag",
	desc = "Christmas hats", types = { "hat", "effect", "kill", "emote", "grapple" }, base = "bag", event = "xmas", band = XMAS_RED }
L.CONTAINERS.sprayxmas = { name = "Christmas Spray Can", plural = "Christmas Spray Cans", set = "Christmas Set", label = "Christmas Spray Can",
	desc = "Christmas wraps", types = { "wrap" }, base = "spray", event = "xmas", band = XMAS_RED }
-- an event's things beyond their own data's event = key (a Roster wrap or a GunHats hat with event = "xmas", a skin of
-- a SkinSets set with event = "xmas", a skin row with case = "cratexmas"): ids by type, for the modules that hold
-- the rest (card looks, kill effects, emotes, grapples)
L.EVENT_ITEMS = { xmas = {} } :: { [string]: { [string]: { string } } }

L.KINDS = { "crate", "bag" }
for _, id in L.SPRAY_SETS do table.insert(L.KINDS, id) end
table.insert(L.KINDS, "spray")
for _, list in L.EVENTS do for _, id in list do table.insert(L.KINDS, id) end end
L.SOLD = {} :: { string } -- (what the shop sells on CRATES: every kind but the first Spray Can and the events')
for _, k in L.KINDS do if not L.CONTAINERS[k].legacy and not L.CONTAINERS[k].event then table.insert(L.SOLD, k) end end

-- a container's family: "spray" for every Spray Can (its model, its size on the floor, how it opens), else its own id
function L.base(kind: any): string
	local c = if type(kind) == "string" then L.CONTAINERS[kind] else nil
	return if c and c.base then c.base else tostring(kind)
end
-- what a new grant of this kind gives: the first Spray Can becomes one of the spray sets, at random (anything that still
-- names "spray": the VIP daily reward, the lore NPCs, a gift or a receipt from before the sets). any other: itself
function L.fresh(kind: string, rng: Random?): string
	local c = L.CONTAINERS[kind]
	if not (c and c.legacy) then return kind end
	local r = rng or Random.new()
	return L.SPRAY_SETS[r:NextInteger(1, #L.SPRAY_SETS)]
end
-- a copy of a container painted in its set's colour: the can's amber parts (its cap and stripe; a stand-in's accent)
function L.tint(m: Instance, kind: string)
	local c = L.CONTAINERS[kind]
	local band = c and c.band
	if not band then return end
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			local h, s, v = d.Color:ToHSV()
			if h > 0.07 and h < 0.15 and s > 0.45 and v > 0.6 then d.Color = band end
		end
	end
end

-- every weapon skin of the web game: id = { name, rarity, weapon } (COSMETICS.model, SKINS_2, STREAK_SKINS; the free
-- Kitchen Knife and the achievement-only Golden Sniper are left out: they never roll)
L.SKINS = {
	knife_bowie = { "Bowie", "common", "knife" }, knife_cleaver = { "Cleaver", "rare", "knife" },
	knife_switch = { "Switchblade", "rare", "knife" }, knife_karambit = { "Karambit", "epic", "knife" },
	knife_butterfly = { "Butterfly", "legendary", "knife" }, knife_spoon = { "Spoon", "epic", "knife" },
	slapper_foam = { "Foam Finger", "rare", "slapper" }, slapper_paw = { "Bear Paw", "epic", "slapper" },
	bread_croissant = { "Croissant Club", "epic", "bread" }, ar_toy = { "Toy Blaster", "common", "ar" },
	ar_bullpup = { "Bullpup", "rare", "ar" }, smg_uzi = { "Pocket Uzi", "rare", "smg" },
	shotgun_double = { "Double Barrel", "rare", "shotgun" }, minigun_gatling = { "Old Gatling", "epic", "minigun" },
	sniper_musket = { "Musket", "legendary", "sniper" }, revolver_flint = { "Flintlock", "epic", "revolver" },
	chicken_turkey = { "Turkey Launcher", "rare", "chicken" }, bowling_cannon = { "Hand Cannon", "epic", "bowling" },
	nailgun_staple = { "Office Stapler", "rare", "nailgun" }, tennis_machine = { "Ball Machine", "epic", "tennis" },
	cart_basket = { "Basket Case", "rare", "cart" }, banana_bunch = { "Bunch Blaster", "rare", "banana" },
	-- (18 Nov: the Fat Cigar, cig_cigar, dropped: tobacco. L.RETIRED gives its owners a Duffel Bag. Hair Dryer became Shop Vac
	-- (smg_uzi is the Hairdryer), Champagne became Fizzy Pop (no alcohol), Croc became Clog (a brand name). ids kept)
	bow_compound = { "Compound Bow", "rare", "bow" },
	blower_dryer = { "Shop Vac", "epic", "blower" }, popper_bottle = { "Fizzy Pop", "epic", "popper" },
	reverse_skip = { "Skip Card", "common", "reverse" }, snowball_ice = { "Ice Cube", "rare", "snowball" },
	slipper_croc = { "Clog", "epic", "slipper" }, scythe_reaper = { "Reaper", "legendary", "scythe" },
	katana_bokken = { "Bokken", "common", "katana" }, marbles_gumball = { "Gumball Machine", "rare", "marbles" },
	-- (the Shadow Cross: effectOnly, 18 Nov. no model, the Blood Cross is your own hand: worn, its effects go purple,
	-- client/BloodCrossFx's PAL.shadow. GunSkins.valid takes it, and the pools and the shop do too)
	bloodcross_shadow = { "Shadow Cross", "epic", "bloodcross", effectOnly = true } :: any, redline_hotrod = { "Hot Rod", "epic", "redline" },
	katana_shirasaya = { "Shirasaya", "rare", "katana" }, scales_kangaroo = { "Kangaroo Court", "rare", "scales" },
	shredder_chipper = { "Wood Chipper", "epic", "shredder" }, lasso_hose = { "Garden Hose", "rare", "lasso" },
	laser_cattoy = { "Cat Laser", "rare", "laser" }, burst_ticket = { "Take A Number", "epic", "burst" },
	lmg_leaf = { "Leaf Shredder", "epic", "lmg" }, dmr_pen = { "Fountain Pen", "rare", "dmr" },
	lever_capgun = { "Cap Gun", "common", "lever" }, autoshot_trimmer = { "Weed Whacker", "rare", "autoshot" },
	pistol_calc = { "Calculator", "common", "pistol" }, akimbo_walkie = { "Walkie Talkies", "rare", "akimbo" },
	sawnoff_pepper = { "Pepper Mills", "epic", "sawnoff" }, cards_business = { "Business Cards", "common", "cards" },
	water_flower = { "Squirt Flower", "rare", "water" }, water_hose = { "Hose Nozzle", "common", "water" },
	taser_zapper = { "Bug Zapper", "rare", "taser" }, remote_pad = { "Game Pad", "epic", "remote" },
	ar_keytar = { "Keytar", "legendary", "ar" }, smg_label = { "Label Maker", "rare", "smg" },
	shotgun_umbrella = { "Brolly", "epic", "shotgun" }, sniper_cue = { "Pool Cue", "epic", "sniper" },
	revolver_drill = { "Cordless Drill", "rare", "revolver" }, katana_baguette = { "Baguette Katana", "rare", "katana" },
	katana_neon = { "Neon Tube", "legendary", "katana" }, knife_ladle = { "Ladle", "common", "knife" },
	knife_pizza = { "Pizza Cutter", "common", "knife" }, knife_keycard = { "Keycard", "epic", "knife" },
	knife_fish = { "Frozen Fish", "rare", "knife" }, bread_sliced = { "Sliced Loaf", "common", "bread" },
	slipper_flipflop = { "Flip-Flop", "common", "slipper" },
	wreck_bowling = { "Bowling Ball", "common", "wreckingball" }, wreck_meatball = { "Meatball", "rare", "wreckingball" },
	wreck_disco = { "Disco Ball", "epic", "wreckingball" }, duck_flamingo = { "Pool Flamingo", "rare", "giantduck" },
	duck_robot = { "Robo Duck", "epic", "giantduck" }, duck_gold = { "Golden Duck", "legendary", "giantduck" },
	strike_pigeon = { "Pigeon Raid", "common", "chickenstrike" }, strike_drone = { "Drone Strike", "epic", "chickenstrike" },
	moon_heelys = { "Heelys", "common", "moonboots" }, moon_rocket = { "Rocket Sneakers", "rare", "moonboots" },
	moon_clown = { "Clown Shoes", "epic", "moonboots" }, spin_halo = { "Halo", "rare", "spinbot" },
	spin_aura = { "Anime Aura", "legendary", "spinbot" }, sat_pizza = { "Pizza Dish", "rare", "satellite" },
	sat_blimp = { "CCTV Blimp", "epic", "satellite" },
}

-- the skin sets' skins (Shared.SkinSets: the guns session owns their names, rarities and tiers) join the list above, so
-- they're owned, granted and worn like any skin once their model is in JankfireSkins (16 Nov, the owner: "can the weapon
-- skins, not all of them but a couple, be like sets?"). never rolled: L.setOnly (18 Nov). a skin already listed keeps its row
local skinSets: any = nil
do
	local m = script.Parent:FindFirstChild("SkinSets")
	local ok, S = false, nil
	if m and m:IsA("ModuleScript") then ok, S = pcall(require, m) end
	if ok and type(S) == "table" then
		skinSets = S
		for id, row in (if type(S.SKINS) == "table" then S.SKINS else {}) do
			if L.SKINS[id] == nil and type(row) == "table" and type(row[1]) == "string" and type(row[2]) == "string" and type(row[3]) == "string" then
				L.SKINS[id] = { row[1], row[2], row[3] }
			end
		end
		-- (an older skin remodelled under a new name: SkinSets.RENAME[id] = its new name)
		for id, name in (if type(S.RENAME) == "table" then S.RENAME else {}) do
			local row = L.SKINS[id]
			if row and type(name) == "string" then row[1] = name end
		end
	end
end
-- a skin retired for another (SkinSets.REPLACED, 18 Nov: the Seraph set's rifle is the owner's Tripo one): an owned old
-- one becomes the new one when the save loads (Loot.luau), and a worn one too (Loadout.luau)
L.REPLACED = (if skinSets and type(skinSets.REPLACED) == "table" then skinSets.REPLACED else {}) :: { [string]: string }
-- a skin dropped from the game (18 Nov: the Fat Cigar, tobacco): an owned one goes when the save loads, and its owner
-- gets this container in its place (Loot.luau)
L.RETIRED = { cig_cigar = "bag" } :: { [string]: string }
-- the VIP daily reward's exclusive skin (the shop session's VipDailyData.EXCLUSIVE.skin, 17 Nov): a row so the reward can
-- give it (Loot.grant of a "pass" offer); it's in no container (L.exclusive). a SkinSets row for it wins
L.SKINS.sniper_triangulum = L.SKINS.sniper_triangulum or { "Triangulum", "legendary", "sniper" }
-- the Classic set (18 Nov, the owner): one skin per standard gun, shaped like its well-known real type, in the kit's style
-- (the gun-models session's, JankfireSkins "<weapon>_classic"). FREE for every player: an alternate look in the loadout,
-- owned by everyone (L.isFree: Loot.owns), never in a container (L.cosmetics) or the shop's rotations (Shop.liveSkins).
-- a row whose model isn't in the place yet shows nowhere (GunSkins.valid), so the later batches need nothing more here
for wid, name in {
	ar = "Assault Rifle", burst = "Burst Rifle", smg = "SMG", pistol = "Pistol", shotgun = "Shotgun", sniper = "Sniper",
	revolver = "Revolver", sawnoff = "Sawed-Off", lmg = "LMG", dmr = "Marksman Rifle", lever = "Lever Rifle",
	autoshot = "Auto Shotgun",
} do
	local id = wid .. "_classic"
	L.SKINS[id] = L.SKINS[id] or { "Classic " .. name, "free", wid }
end
-- the gadget skins (18 Nov, the owner: "Gadgets should have skins and be wrappable"; the utility-items session's
-- Shared.ItemSkins): whole other objects for one gadget, their models in JankfireSkins with Weapon = the gadget id and
-- Item = true, so they roll in crates, sell and get picked like weapon skins. a row already here keeps its row
do
	local m = script.Parent:FindFirstChild("ItemSkins")
	local ok, I = false, nil
	if m and m:IsA("ModuleScript") then ok, I = pcall(require, m) end
	if ok and type(I) == "table" and type(I.SKINS) == "table" then
		for id, row in I.SKINS do
			if L.SKINS[id] == nil and type(row) == "table" and type(row[1]) == "string" and type(row[2]) == "string" and type(row[3]) == "string" then
				L.SKINS[id] = { row[1], row[2], row[3] }
			end
		end
	end
end
-- (the gadget skins' rows until the utility-items session's ItemSkins is in the place; its rows, merged above, win)
for id, row in {
	frag_lantern = { "Paper Lantern", "legendary", "frag" }, frag_keg = { "Powder Keg", "rare", "frag" },
	medkit_doctorbag = { "Doctor's Bag", "rare", "medkit" }, medkit_bento = { "Bento Box", "legendary", "medkit" },
	smoke_coffeepot = { "Camp Coffee Pot", "rare", "smoke" }, smoke_censer = { "Incense Burner", "legendary", "smoke" },
	duck_origami = { "Origami Duck", "legendary", "duck" }, duck_decoy = { "Decoy Duck", "rare", "duck" },
} do
	L.SKINS[id] = L.SKINS[id] or row
end
-- a weapon skin's tier (SkinSets.TIER: basic = small changes to the base gun, mid = a new model, high = a remodel with
-- its own effects): "basic" / "mid" / "high" and its name, or nil (no tier, or no SkinSets in the place)
function L.tier(id: string): (string?, string?)
	local t = skinSets and type(skinSets.TIER) == "table" and skinSets.TIER[id] or nil
	if type(t) ~= "string" then return nil, nil end
	local e = type(skinSets.TIERS) == "table" and skinSets.TIERS[t] or nil
	return t, if type(e) == "table" and type(e.name) == "string" then e.name else t
end
-- a high-tier skin's effects spec (SkinSets.FX, played by the client's Fx.skinIdle), or nil
function L.skinFx(id: string): any
	return skinSets and type(skinSets.FX) == "table" and skinSets.FX[id] or nil
end
-- one of the guns session's concepts for the owner to choose from (SkinSets.CONCEPTS): its model is in JankfireSkins,
-- but it's in no roll, even if it gets a row
function L.concept(id: string): boolean
	return skinSets ~= nil and type(skinSets.CONCEPTS) == "table" and table.find(skinSets.CONCEPTS, id) ~= nil
end

-- ------------------------------------------------------------------ the catalog: every item that can exist, by type
-- (only what is on Roblox: wraps from Roster, hats from GunHatData, skins whose model is in the place)
-- ---------------------------------------------------------------- VIP only
-- the owner, 16 Nov: the Ducky set comes with the VIP game pass (the shop session's), never from a container. a VIP
-- thing is in no container and no odds; only Loot.grant gives it (the shop's VIP offer), and a VIP wrap or hat is worn
-- on every gun (Loot.owns). it's VIP when it's listed here, or its own data says vip = true (a wrap in Roster, a hat in
-- GunHats, a card look in its module's info), or it's a skin of a SkinSets set marked vip = true (or the Ducky set)
-- (the shop session's ids, 16 Nov: the Ducky wrap, the VIP duck hat, the Ducky border, the VIP title)
L.VIP_ONLY = { skin = {}, wrap = { ducky = true }, hat = { vipduck = true }, border = { ducky = true }, title = { vip = true } } :: { [string]: { [string]: boolean } }
function L.vipOnly(t: string, id: string): boolean
	local list = L.VIP_ONLY[t]
	if list and list[id] then return true end
	if t == "wrap" then
		local w = Roster.wrapById[id]
		return w ~= nil and (w :: any).vip == true
	elseif t == "hat" then
		local h = GunHats.HATS[id]
		return h ~= nil and (h :: any).vip == true
	elseif t == "skin" then
		local S = skinSets
		local row = S and type(S.SKINS) == "table" and S.SKINS[id] or nil
		local set = if type(row) == "table" then row[4] else nil
		local info = if set and type(S.SETS) == "table" then S.SETS[set] else nil
		return set == "set_ducky" or (type(info) == "table" and info.vip == true)
	else
		-- (a hook's type: its info says vip = true, or its own isVip says so (Flair: rarity "vip"))
		local cm = L.hookFor(t)
		if not cm then return false end
		if type(cm.isVip) == "function" then
			local okV, v = pcall(cm.isVip, t, id)
			if okV and v == true then return true end
		end
		local ok, c = pcall(cm.info, t, id)
		return ok and type(c) == "table" and (c.vip == true or c.rarity == "vip")
	end
end

-- the VIP daily reward's own exclusives (the shop session's Shared.VipDailyData: EXCLUSIVE = { wrap, hat, skin },
-- isExclusive(kind, id)): only the daily reward gives them (a hidden "pass" offer through Loot.grant), never a container
local vipDaily: any = nil
-- (the trio by name too: a model may land in the place before VipDailyData does, and must not roll meanwhile)
L.DAILY_ONLY = { wrap = { triangulum = true }, hat = { tricorne = true }, skin = { sniper_triangulum = true } } :: { [string]: { [string]: boolean } }
function L.exclusive(t: string, id: string): boolean
	local own = L.DAILY_ONLY[t]
	if own and own[id] then return true end
	if t == "wrap" and id == "packgold" then return true end -- (the big coin packs' Bullion: Shop.PACK_GOLD, 19 Nov)
	if vipDaily == nil then
		local m = Shared:FindFirstChild("VipDailyData")
		if m and m:IsA("ModuleScript") then
			local ok, v = pcall(require, m)
			vipDaily = if ok and type(v) == "table" and type(v.isExclusive) == "function" then v else false
		end
	end
	if not vipDaily then return false end
	local ok, yes = pcall(vipDaily.isExclusive, t, id)
	return ok and yes == true
end

-- a skin set's piece (the owner, 18 Nov 2026: "weapons from sets can't be pulled from crates or be discounted"): a skin
-- with a set in SkinSets.SKINS (its 4th field) or in a set's members, the VIP Ducky set's too. never in a container or
-- its odds (L.cosmetics); the shop sells it only in its set, at the set's own price (Shop.setOnly), VIP gives the Ducky
-- set, and Loot.grant what the owner hands out ("gift:skin:<id>"). owned ones stay owned
function L.setOnly(t: string, id: string): boolean
	if t ~= "skin" or not skinSets then return false end
	local row = if type(skinSets.SKINS) == "table" then skinSets.SKINS[id] else nil
	if type(row) == "table" and type(row[4]) == "string" and row[4] ~= "" then return true end
	for _, s in (if type(skinSets.SETS) == "table" then skinSets.SETS else {}) do
		if type(s) == "table" and type(s.members) == "table" and table.find(s.members, id) then return true end
	end
	return false
end

-- (4 Dec 2026) the event a thing belongs to, or nil: it rolls only in that event's containers (L.EVENTS) and in no
-- other, and the shop's singles never show it
function L.eventOf(t: string, id: string): string?
	for key, byType in L.EVENT_ITEMS do
		local list = byType[t]
		if list and table.find(list, id) then return key end
	end
	local e: any = nil
	if t == "wrap" then
		local w = Roster.wrapById[id]
		e = w and (w :: any).event
	elseif t == "hat" then
		local h = GunHats.HATS[id]
		e = h and (h :: any).event
	elseif t == "skin" then
		-- (its own row: event = "xmas" in LootTable.SKINS or SkinSets.SKINS (the Christmas skins, singles); or its set's;
		-- or case = "cratexmas")
		local lr = L.SKINS[id]
		if type(lr) == "table" then e = (lr :: any).event end
		local row = if skinSets and type(skinSets.SKINS) == "table" then skinSets.SKINS[id] else nil
		if e == nil and type(row) == "table" then e = (row :: any).event end
		local sid = if type(row) == "table" then row[4] else nil
		local s = if type(sid) == "string" and skinSets and type(skinSets.SETS) == "table" then skinSets.SETS[sid] else nil
		if e == nil and type(s) == "table" then e = s.event end
		local case = if type(row) == "table" then (row :: any).case else nil
		if e == nil and type(case) == "string" and L.CONTAINERS[case] then e = L.CONTAINERS[case].event end
	end
	return if type(e) == "string" then e else nil
end

local function skinsLive(): { [string]: boolean }
	local lib = ReplicatedStorage:FindFirstChild("JankfireSkins")
	local out = {}
	if lib then for _, m in lib:GetChildren() do out[m.Name] = true end end
	-- (a skin with no model that only changes its weapon's effects: effectOnly, the Shadow Cross. 18 Nov)
	for id, row in L.SKINS do if (row :: any).effectOnly == true then out[id] = true end end
	return out
end

-- the item's row, or nil if there is no such thing (ids come off the network: only plain lookups here)
function L.info(t: any, id: any): Item?
	if type(t) ~= "string" or type(id) ~= "string" then return nil end
	if t == "wrap" then
		local w = Roster.wrapById[id]
		return if w then { type = t, id = id, key = id, name = w.name, rarity = w.rarity } else nil
	elseif t == "hat" then
		local h = if id ~= "none" then GunHats.HATS[id] else nil
		return if h then { type = t, id = id, key = id, name = h.name, rarity = h.rarity } else nil
	elseif t == "skin" then
		local s = L.SKINS[id]
		return if s then { type = t, id = id, key = id, name = s[1], rarity = s[2], weapon = s[3] } else nil
	elseif isHookType(t) then
		local ok, c = pcall((L.hookFor(t)).info, t, id)
		if ok and type(c) == "table" and type(c.name) == "string" and type(c.rarity) == "string" then
			return { type = t, id = id, key = id, name = c.name, rarity = c.rarity }
		end
	end
	return nil
end

-- free things everyone owns, on every gun (and things that don't exist: never owned)
function L.isFree(t: string, id: string): boolean
	local i = L.info(t, id)
	return i ~= nil and i.rarity == "free"
end

-- ------------------------------------------------------------------ one gun at a time
-- (owner, 16 Nov 2026: "spray cans should give you a wrap for only one gun at a time! some with the charms/hats"): a
-- wrap or a hat is owned for ONE weapon, a pair written "<id>@<weapon>" ("galaxy@ar", "crown@katana"). a weapon skin
-- already belongs to one weapon: its key is its own id. the weapons are the live ones that take paint (Roster: live, not
-- an item on G); a hat only goes on a weapon with a seat for it (GunHatData.SPOTS). a WRAP also goes on the live
-- gadgets (the utility slot: owner, 18 Nov 2026, "Gadgets should have skins and be wrappable"): "galaxy@frag"
function L.key(t: string, id: string, weapon: string?): string
	if L.gunless(t) or not weapon then return id end
	return id .. "@" .. weapon
end
-- "<id>@<weapon>" -> id, weapon (a bare id -> id, nil)
function L.split(key: any): (string?, string?)
	if type(key) ~= "string" then return nil, nil end
	local id, w = string.match(key, "^([%w_]+)@([%w_]+)$")
	if id then return id, w end
	return key, nil
end
function L.weapons(t: string): { string }
	local out = {}
	for _, e in Roster.list do
		if e.live and (e.slot ~= "utility" or t == "wrap") and (t ~= "hat" or (GunHatData.SPOTS ~= nil and GunHatData.SPOTS[e.id] ~= nil)) then
			table.insert(out, e.id)
		end
	end
	return out
end
function L.takes(t: string, weapon: any): boolean
	return type(weapon) == "string" and table.find(L.weapons(t), weapon) ~= nil
end
-- a pair from the network or a save: its row with the weapon, or nil if there is no such pair
function L.pairInfo(t: any, key: any): Item?
	if type(t) == "string" and L.gunless(t) then return L.info(t, key) end
	local id, w = L.split(key)
	local i = L.info(t, id)
	if not i or not w or not L.takes(t, w) then return nil end
	i.weapon, i.key = w, (id :: string) .. "@" .. w
	return i
end

-- the cosmetics that can come out of this container today (non-free), one row each, in a fixed order
function L.cosmetics(kind: string): { Item }
	local out = {}
	local c = L.CONTAINERS[kind]
	if not c then return out end
	for _, t in c.types do
		if t == "wrap" then
			for _, w in Roster.wraps do
				-- (a spray set: its own wraps only. a wrap in no set is the newest set's, L.SPRAY_LOOSE)
				local mine = c.wraps == nil or (L.SPRAY_OF[w.id] or L.SPRAY_LOOSE) == kind
				if mine and w.rarity ~= "free" and L.RARITY[w.rarity] and not L.vipOnly(t, w.id) then table.insert(out, { type = t, id = w.id, key = w.id, name = w.name, rarity = w.rarity }) end
			end
		elseif t == "hat" then
			for _, id in GunHats.ORDER do
				local h = GunHats.HATS[id]
				if h and id ~= "none" and h.rarity ~= "free" and L.RARITY[h.rarity] and not L.vipOnly(t, id) then table.insert(out, { type = t, id = id, key = id, name = h.name, rarity = h.rarity }) end
			end
		elseif t == "skin" then
			local live = skinsLive()
			local ids = {}
			for id, s in L.SKINS do if live[id] and s[2] ~= "free" and not L.vipOnly(t, id) and not L.concept(id) then table.insert(ids, id) end end
			table.sort(ids)
			for _, id in ids do
				local s = L.SKINS[id]
				table.insert(out, { type = t, id = id, key = id, name = s[1], rarity = s[2], weapon = s[3] })
			end
		end
	end
	-- (the hooks' types, in the container their module names: what its forSale says may roll, else every id of ORDER;
	-- never a free one or a VIP one)
	for _, cm in hookList() do
		if cm.CONTAINER == kind or (c.event ~= nil and cm.CONTAINER == c.base) then -- (an event's bag: the bag's hooks, its own things only, below)
			for _, t in cm.TYPES do
				local ids = {}
				if type(cm.forSale) == "function" then
					local ok, list = pcall(cm.forSale, t)
					if ok and type(list) == "table" then
						for _, x in list do if type(x) == "table" and type(x.id) == "string" then table.insert(ids, x.id) end end
					end
				elseif type(cm.ORDER) == "table" then
					ids = cm.ORDER[t] or {}
				end
				for _, id in ids do
					local i = L.info(t, id)
					if i and i.rarity ~= "free" and L.RARITY[i.rarity] and not L.vipOnly(t, id) then table.insert(out, i) end
				end
			end
		end
	end
	-- (never one of the VIP daily reward's exclusives, and never a skin set's piece: L.setOnly)
	-- (4 Dec 2026: an event's container keeps only that event's things, a set's skins too (the Christmas Case rolls
	-- its set's); any other container never rolls an event's)
	local kept = {}
	for _, i in out do
		local ev = L.eventOf(i.type, i.id)
		if c.event then
			if ev == c.event and not L.exclusive(i.type, i.id) then table.insert(kept, i) end
		elseif ev == nil and not L.exclusive(i.type, i.id) and not L.setOnly(i.type, i.id) then
			table.insert(kept, i)
		end
	end
	return kept
end
-- the guns a cosmetic can be won for
-- (a hook's type is gun-less: it rolls as one more "gun", so a bag lands on one about as often as on one gun's hats.
-- the card looks share one, CARD; a kill effect is its own, "kill", and an emote "emote")
local CARD = "card"
local function gunsOf(i: Item): { string }
	if i.type == "skin" then return { i.weapon :: string } end
	local cm, name = L.hookFor(i.type)
	if cm then return { if name == "CardStyles" then CARD else i.type } end
	return L.weapons(i.type)
end
local function pairOf(i: Item, w: string): Item
	local gun = if w == CARD or isHookType(w) then nil else w
	return { type = i.type, id = i.id, name = i.name, rarity = i.rarity, weapon = gun, key = L.key(i.type, i.id, gun) }
end

-- every (cosmetic, gun) pair that can come out of this container today
function L.pool(kind: string): { Item }
	local out = {}
	for _, i in L.cosmetics(kind) do
		for _, w in gunsOf(i) do table.insert(out, pairOf(i, w)) end
	end
	return out
end

-- (4 Dec 2026, main: an event's Spray Can stays COMING SOON "until every one of the nine wraps draws its real
-- picture", gated on the pictures, not a flag) a wrap is ready once its picture is in the place
-- (ReplicatedStorage.JankfireWraps.<id>, the wraps session's WrapBook) and, if it moves (Exotic), its frames too
-- (ReplicatedStorage.JankfireWrapLiving.<id>, WrapLivingBook: the Christmas pair are flipbooks)
function L.wrapReady(id: string): boolean
	local lib = ReplicatedStorage:FindFirstChild("JankfireWraps")
	local sa = lib and lib:FindFirstChild(id)
	if not (sa and sa:IsA("SurfaceAppearance")) then return false end
	local w = Roster.wrapById[id]
	if w and w.rarity == "exotic" then
		local live = ReplicatedStorage:FindFirstChild("JankfireWrapLiving")
		local f = live and live:FindFirstChild(id)
		if not (f and #f:GetChildren() >= 2) then return false end
	end
	return true
end
-- an event's container with a wrap of its event that isn't ready yet (the wraps that would roll in it, VIP ones aside)
function L.waiting(kind: string): { string }
	local out = {}
	local c = L.CONTAINERS[kind]
	if not (c and c.event and table.find(c.types, "wrap")) then return out end
	for _, w in Roster.wraps do
		if L.eventOf("wrap", w.id) == c.event and w.rarity ~= "free" and not L.wrapReady(w.id) then table.insert(out, w.id) end
	end
	return out
end
-- "coming soon": nothing of this kind is on Roblox yet (or, an event's, one of its wraps has no picture yet)
function L.soon(kind: string): boolean
	if #L.waiting(kind) > 0 then return true end
	local cos = L.cosmetics(kind)
	local c = L.CONTAINERS[kind]
	local need = c and (c :: any).needs
	if type(need) == "string" then -- (12 Dec: a container that's only worth it with one of these, the Christmas Case's skins)
		local any = false
		for _, i in cos do if i.type == need then any = true; break end end
		if not any then return true end
	end
	return #cos == 0
end

-- what is left to win, by rarity: for each rarity, the guns that still have something of it and per gun the cosmetics
-- left for it. owned: { [type]: { [key]: true } }
-- (17 Dec 2026) pools: a container with kindFirst picks the KIND evenly (skin / wrap / hat) once the rarity is rolled, then
-- the gun, then the item, so the Christmas Case's two skins aren't lost among a wrap for every gun (with the gun first a
-- skin was about 1 open in 250). one pool per kind with something left; any other container has one pool, the whole rarity
type Pool = { type: string?, guns: { string }, by: { [string]: { Item } } }
type Left = { [string]: { guns: { string }, by: { [string]: { Item } }, n: number, total: number, pools: { Pool } } }
local function leftOf(kind: string, owned: { [string]: { [string]: boolean } }?): Left
	local out: Left = {}
	local con = L.CONTAINERS[kind]
	local split = con ~= nil and (con :: any).kindFirst == true
	for _, i in L.cosmetics(kind) do
		local r = out[i.rarity]
		if not r then
			r = { guns = {}, by = {}, n = 0, total = 0, pools = {} }
			if not split then r.pools[1] = r :: any end
			out[i.rarity] = r
		end
		local s = owned and owned[i.type]
		for _, w in gunsOf(i) do
			r.total += 1
			if not (s and s[L.key(i.type, i.id, w)]) then
				if not r.by[w] then r.by[w] = {}; table.insert(r.guns, w) end
				table.insert(r.by[w], i)
				r.n += 1
				if split then
					local pool: Pool? = nil
					for _, q in r.pools do if q.type == i.type then pool = q; break end end
					if not pool then pool = { type = i.type, guns = {}, by = {} }; table.insert(r.pools, pool :: Pool) end
					local q = pool :: Pool
					if not q.by[w] then q.by[w] = {}; table.insert(q.guns, w) end
					table.insert(q.by[w], i)
				end
			end
		end
	end
	return out
end

-- the odds, before every open (the shop shows them): the rarities you can still get with their chances (0..1, adding
-- up to 1) and how many PAIRS are left of each; each cosmetic's chance (over all the guns it can still land on); how
-- many guns are in play (the gun is picked evenly among the guns that still have something of the rolled rarity).
-- owned: { [type]: { [key]: true } } (nil = owns nothing)
export type Odds = { rarities: { { rarity: string, name: string, chance: number, left: number, total: number } },
	items: { { type: string, id: string, name: string, rarity: string, chance: number, owned: boolean, ownedOn: number, guns: number } },
	left: number, total: number, weapons: number, soon: boolean, empty: boolean }
function L.odds(kind: string, owned: { [string]: { [string]: boolean } }?): Odds
	local cos = L.cosmetics(kind)
	local left = leftOf(kind, owned)
	local sum = 0
	for r, x in left do if x.n > 0 then sum += L.RARITY[r].weight end end
	local guns = 0
	for _, i in cos do guns = math.max(guns, #gunsOf(i)) end
	local out: Odds = { rarities = {}, items = {}, left = 0, total = 0, weapons = guns, soon = #cos == 0, empty = sum == 0 }
	local pr = {}
	for _, r in L.RARITY_ORDER do
		local x = left[r]
		if x then
			out.left += x.n; out.total += x.total
			pr[r] = if x.n > 0 and sum > 0 then L.RARITY[r].weight / sum else 0
			table.insert(out.rarities, { rarity = r, name = L.RARITY[r].name, chance = pr[r], left = x.n, total = x.total })
		end
	end
	for _, i in cos do
		local x = left[i.rarity]
		local s = owned and owned[i.type]
		local chance, on, gs = 0, 0, gunsOf(i)
		local pool: Pool? = nil
		if x then for _, q in x.pools do if q.type == nil or q.type == i.type then pool = q; break end end end
		for _, w in gs do
			if s and s[L.key(i.type, i.id, w)] then on += 1
			elseif x and pool and #pool.guns > 0 and pool.by[w] then chance += (pr[i.rarity] or 0) / #x.pools / #pool.guns / #pool.by[w] end
		end
		table.insert(out.items, { type = i.type, id = i.id, name = i.name, rarity = i.rarity, chance = chance,
			owned = on == #gs, ownedOn = on, guns = #gs })
	end
	return out
end

-- every final outcome with its chance (Roblox's rule for paid random items: all outcomes and their numerical odds,
-- adding up to 100%). the roll picks a rarity, then a gun evenly, then an item for that gun evenly, so every item of one
-- rarity for one gun has the same chance: one group each, { rarity, name, gun, each = 0..1, items = { names } }, the
-- rarest first, then by gun. what you own is left out, so it follows your collection like L.odds. 18 Nov, shop session
function L.oddsDetail(kind: string, owned: { [string]: { [string]: boolean } }?): { any }
	local left = leftOf(kind, owned)
	local sum = 0
	for r, x in left do if x.n > 0 then sum += L.RARITY[r].weight end end
	local out = {}
	if sum <= 0 then return out end
	for k = #L.RARITY_ORDER, 1, -1 do
		local r = L.RARITY_ORDER[k]
		local x = left[r]
		if x and x.n > 0 then
			local pr = L.RARITY[r].weight / sum
			for _, q in x.pools do
				local guns = table.clone(q.guns)
				table.sort(guns)
				for _, w in guns do
					local list = q.by[w]
					local names = {}
					for _, i in list do table.insert(names, i.name) end
					table.sort(names)
					table.insert(out, { rarity = r, name = L.RARITY[r].name, gun = w, each = pr / #x.pools / #q.guns / #list, items = names })
				end
			end
		end
	end
	return out
end

-- ------------------------------------------------------------------ the roll (the server's; pure, so a sample can be run anywhere)
-- the web game's rollPick, on pairs: a rarity by weight among the rarities you still have a pair left in; a gun, evenly,
-- among the guns that still have something of that rarity; then any cosmetic of that rarity you don't own for that gun.
-- so a gun never comes up for nothing, and you never get a pair you already have. returns the pair, or nil, "soon"
-- (nothing of this kind on Roblox yet) / nil, "empty" (you own every pair)
function L.roll(kind: string, owned: { [string]: { [string]: boolean } }?, rng: Random): (Item?, string?)
	if L.soon(kind) then return nil, "soon" end
	local left = leftOf(kind, owned)
	local total = 0
	for _, r in L.RARITY_ORDER do if left[r] and left[r].n > 0 then total += L.RARITY[r].weight end end
	if total <= 0 then return nil, "empty" end
	local x = rng:NextNumber() * total
	local pick: string? = nil
	for _, r in L.RARITY_ORDER do
		if left[r] and left[r].n > 0 then
			pick = pick or r -- (the first one with something left, as the web game falls back to)
			x -= L.RARITY[r].weight
			if x <= 0 then pick = r; break end
		end
	end
	local pools = left[pick :: string].pools
	local lr = pools[if #pools > 1 then rng:NextInteger(1, #pools) else 1]
	local w = lr.guns[rng:NextInteger(1, #lr.guns)]
	local list = lr.by[w]
	return pairOf(list[rng:NextInteger(1, #list)], w), nil
end

-- the reel the opening spins: n cards drawn from the whole container by the same rarity weights (owned pairs too: it
-- shows what is inside), each on a gun, with the prize at `stop`. returns the cards and stop
L.STRIP = 52
L.STRIP_QUICK = 26 -- (a batch's reels are short: ten of them run one after another)
function L.strip(kind: string, prize: Item, rng: Random, len: number?): ({ Item }, number)
	local N = len or L.STRIP
	local kindFirst = L.CONTAINERS[kind] ~= nil and (L.CONTAINERS[kind] :: any).kindFirst == true
	local by: { [string]: { Item } } = {}
	for _, i in L.cosmetics(kind) do by[i.rarity] = by[i.rarity] or {}; table.insert(by[i.rarity], i) end
	local total = 0
	for _, r in L.RARITY_ORDER do if by[r] then total += L.RARITY[r].weight end end
	local stop = rng:NextInteger(N - 8, N - 5)
	local out = {}
	for n = 1, N do
		if n == stop or total <= 0 then
			table.insert(out, prize)
		else
			local x = rng:NextNumber() * total
			local pick = "common"
			for _, r in L.RARITY_ORDER do
				if by[r] then pick = r; x -= L.RARITY[r].weight; if x <= 0 then break end end
			end
			local list = by[pick]
			if kindFirst then -- (the reel shows each kind as often as the roll gives it)
				local kinds = {}
				for _, i in list do if not table.find(kinds, i.type) then table.insert(kinds, i.type) end end
				local k = kinds[rng:NextInteger(1, #kinds)]
				local of = {}
				for _, i in list do if i.type == k then table.insert(of, i) end end
				list = of
			end
			local i = list[rng:NextInteger(1, #list)]
			local gs = gunsOf(i)
			table.insert(out, pairOf(i, gs[rng:NextInteger(1, #gs)]))
		end
	end
	return out, stop
end

-- the odds as one line ("Common 55% · Rare 28% · Epic 13% · Legendary 4%")
function L.oddsLine(o: Odds): string
	local parts = {}
	for _, x in o.rarities do
		if x.chance > 0 then
			local pct = x.chance * 100
			table.insert(parts, ("%s %s%%"):format(x.name, if pct >= 9.95 or pct == math.floor(pct) then ("%d"):format(math.floor(pct + 0.5)) else ("%.1f"):format(pct)))
		end
	end
	return table.concat(parts, "  ·  ")
end

-- (Studio: a wrap that can roll but is in no spray set says so in the output, so it gets one; meanwhile it's the newest
-- set's, L.SPRAY_LOOSE)
if game:GetService("RunService"):IsStudio() then
	task.defer(function()
		local loose = {}
		for _, w in Roster.wraps do
			if w.rarity ~= "free" and L.RARITY[w.rarity] and not L.SPRAY_OF[w.id] and not L.vipOnly("wrap", w.id) and not L.exclusive("wrap", w.id) and not L.eventOf("wrap", w.id) then table.insert(loose, w.id) end
		end
		if #loose > 0 then warn("[jankfire] loot: wraps in no spray set (the " .. L.CONTAINERS[L.SPRAY_LOOSE].set .. " holds them for now): " .. table.concat(loose, ", ")) end
	end)
end

return L
