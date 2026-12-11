--!strict
-- BETA SKINS (11 Dec 2026, the owner: "keep the old gun skins as skins for realy beta players"). That day every base and
-- joke gun became a MIX build (guns-remodel). The look each gun had just before, the model the preview testers played
-- with, stays as a skin of its own, "<weapon>_beta", and only beta players own it:
--   * every save made before the public launch;
--   * anyone who joins while PlayConfig.BETA_SKINS_GRANT is on (the owner turns it off at launch).
-- server/Loot.luau grants the set (betaSkins).
-- Never in a case, the shop, a bundle, a deal or a trade: they are SkinSets' set_beta (beta = true), and set pieces never
-- roll and are never sold one by one; Shop.sets skips this set and TradeRules says BETA.
-- The models are the old assets in ReplicatedStorage.JankfireSkins (studio-tools/BetaSkinImport.luau, the old WeaponKit
-- rows). Their hat seats are the guns' old GunHatData lines (SEATS below), which GunHats adds to GunHatData.SPOTS.
-- Plain data: requires nothing.
local BetaSkins = {}

-- { weapon, name }, in the set's order; the skin id is "<weapon>_beta". the pre-MIX asset ids are in
-- studio-tools/BetaSkinImport.luau (and the notes folder's mix-pre-ids.md)
BetaSkins.GUNS = {
	{ "ar", "Assault Rifle BETA" }, { "smg", "SMG BETA" }, { "pistol", "Pistol BETA" }, { "shotgun", "Shotgun BETA" },
	{ "sniper", "Sniper BETA" }, { "burst", "Burst Rifle BETA" }, { "lmg", "LMG BETA" }, { "revolver", "Revolver BETA" },
	{ "dmr", "Marksman Rifle BETA" }, { "lever", "Lever Rifle BETA" }, { "sawnoff", "Sawed-Off BETA" },
	{ "autoshot", "Auto Shotgun BETA" }, { "redline", "Redline BETA" }, { "marbles", "Marble Shotgun BETA" },
	{ "minigun", "Minigun BETA" }, { "nailgun", "Nail Gun BETA" }, { "water", "Water Pistol BETA" },
	{ "akimbo", "Lefty & Righty BETA" }, { "taser", "Taser BETA" }, { "blower", "Leaf Blower BETA" },
	{ "remote", "TV Remote BETA" }, { "cig", "Hot Sauce BETA" }, { "laser", "Big Laser Pointer BETA" },
	{ "tennis", "Tennis Ball Launcher BETA" }, { "chicken", "Chicken Rocket BETA" }, { "banana", "Peel Shooter BETA" },
	{ "bowling", "Bowling Ball Launcher BETA" }, { "cart", "Shopping Cart Cannon BETA" },
} :: { { string } }

BetaSkins.IDS = {} :: { string }
BetaSkins.WEAPON = {} :: { [string]: string } -- skin id -> its weapon
BetaSkins.NAME = {} :: { [string]: string }
for _, g in BetaSkins.GUNS do
	local id = g[1] .. "_beta"
	table.insert(BetaSkins.IDS, id)
	BetaSkins.WEAPON[id] = g[1]
	BetaSkins.NAME[id] = g[2]
end

function BetaSkins.is(id: any): boolean
	return type(id) == "string" and BetaSkins.WEAPON[id] ~= nil
end

-- the hat seat on each old model: the gun's GunHatData line from just before its MIX build (git <first MIX commit>^),
-- so hats sit where they did when these were the live guns. keys "<weapon>@<skin id>", as hat_spots.py writes skins'
BetaSkins.SEATS = {
	["ar@ar_beta"] = { at = Vector3.new(0, 0.10321, -0.07), s = 1, yaw = 0, pitch = 0, ey = 0.09892, ey3 = 0.08988 },
	["smg@smg_beta"] = { at = Vector3.new(0, 0.046, -0.1), s = 0.85, yaw = 0, pitch = 0, ey = 0.04255, ey3 = 0.03608 },
	["pistol@pistol_beta"] = { at = Vector3.new(0, 0.05, -0.08), s = 0.62, yaw = 0, pitch = 0, ey = 0.05091, ey3 = 0.04781 },
	["shotgun@shotgun_beta"] = { at = Vector3.new(0, 0.062, -0.36), s = 0.9, yaw = 0, pitch = 0, ey = 0.06274, ey3 = 0.06143 },
	["sniper@sniper_beta"] = { at = Vector3.new(0, 0.14484, 0.039), s = 1, yaw = 0, pitch = 0, saddle = 0.013, ey = 0.13692, ey3 = 0.1289 },
	["burst@burst_beta"] = { at = Vector3.new(0, 0.135, -0.1), s = 0.9, yaw = 0, pitch = 0, ey = 0.13244, ey3 = 0.12579 },
	["lmg@lmg_beta"] = { at = Vector3.new(0, 0.093, -0.03), s = 1, yaw = 0, pitch = 0, ey = 0.0926, ey3 = 0.08679 },
	["revolver@revolver_beta"] = { at = Vector3.new(0, 0.068, -0.05), s = 0.7, yaw = 0, pitch = 0, ey = 0.06877, ey3 = 0.06533 },
	["dmr@dmr_beta"] = { at = Vector3.new(0, 0.1393, 0.11), s = 0.95, yaw = 0, pitch = 0, saddle = 0.004, ey = 0.13267, ey3 = 0.12393 },
	["lever@lever_beta"] = { at = Vector3.new(0, 0.049, -0.09), s = 0.8, yaw = 0, pitch = 0, ey = 0.04633, ey3 = 0.03993 },
	["sawnoff@sawnoff_beta"] = { at = Vector3.new(0, 0.0425, -0.1), s = 0.85, yaw = 0, pitch = 0, ey = 0.04158, ey3 = 0.04053 },
	["autoshot@autoshot_beta"] = { at = Vector3.new(0, 0.066, 0), s = 1, yaw = 0, pitch = 0, ey = 0.06171, ey3 = 0.05341 },
	["redline@redline_beta"] = { at = Vector3.new(0, 0.056, -0.17), s = 0.7, yaw = 0, pitch = 0, ey = 0.05702, ey3 = 0.05653 },
	["marbles@marbles_beta"] = { at = Vector3.new(0, 0.162, -0.06), s = 0.65, yaw = 0, pitch = 0, ey = 0.16309, ey3 = 0.16264 },
	["minigun@minigun_beta"] = { at = Vector3.new(0, 0.148, 0.036), s = 1.15, yaw = 0, pitch = 0, ey = 0.13885, ey3 = 0.12825 },
	["nailgun@nailgun_beta"] = { at = Vector3.new(0, 0.157, -0.06), s = 0.75, yaw = 0, pitch = 0, ey = 0.15745, ey3 = 0.15613 },
	["water@water_beta"] = { at = Vector3.new(0, 0.115, -0.09), s = 0.6, yaw = 0, pitch = 0, ey = 0.11611, ey3 = 0.11461 },
	["akimbo@akimbo_beta"] = { at = Vector3.new(0, 0.068, 0.02), s = 0.6, yaw = 0, pitch = 0, ey = 0.06916, ey3 = 0.06866 },
	["taser@taser_beta"] = { at = Vector3.new(0, 0.052, -0.004), s = 0.5, yaw = 0, pitch = 0, ey = 0.0533, ey3 = 0.05288 },
	["blower@blower_beta"] = { at = Vector3.new(0, 0.11, -0.095), s = 0.7, yaw = 0, pitch = 0, ey = 0.11102, ey3 = 0.11053 },
	["remote@remote_beta"] = { at = Vector3.new(0, 0.0092, -0.105), s = 0.26, yaw = 0, pitch = 0, ey = 0.00984, ey3 = 0.00965 },
	["cig@cig_beta"] = { at = Vector3.new(0, 0.02, -0.03), s = 0.3, yaw = 0, pitch = 0, ey = 0.01924, ey3 = 0.01784 },
	["laser@laser_beta"] = { at = Vector3.new(0, 0.038, -0.095), s = 0.65, yaw = 0, pitch = 0, ey = 0.03597, ey3 = 0.03267 },
	["tennis@tennis_beta"] = { at = Vector3.new(0, 0.198, -0.1), s = 0.67, yaw = 0, pitch = 0, ey = 0.19906, ey3 = 0.19859 },
	["chicken@chicken_beta"] = { at = Vector3.new(0, 0.06, -0.425), s = 0.75, yaw = 0, pitch = 0, ey = 0.05798, ey3 = 0.05473 },
	["banana@banana_beta"] = { at = Vector3.new(0, 0.048, -0.08), s = 0.83, yaw = 0, pitch = 0, ey = 0.04884, ey3 = 0.04711 },
	["bowling@bowling_beta"] = { at = Vector3.new(0, 0.104, -0.207), s = 0.75, yaw = 0, pitch = 0, ey = 0.10272, ey3 = 0.10074 },
	["cart@cart_beta"] = { at = Vector3.new(0, 0.11087, -0.47), s = 1.17, yaw = 0, pitch = 2.2, ey = 0.11124, ey3 = 0.11042 },
} :: { [string]: any }

return BetaSkins
