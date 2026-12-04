--!strict
-- WEAPON FLOURISHES (gun-models, 3 Dec 2026). The owner: "Can the karambit be animated like it spins and what not?"
-- and "Can weapons get flare animations when you pull them out and skins get custom ones along with custom inspects
-- depending on what they are and the skin?" The plan: side-session-notes/<main>/flourish-system-plan-3dec.md.
--
-- Data only: a SKIN row (later a weapon CLASS row) says what its moves do, and a WRAP row adds effects and sounds on
-- top of whatever skin is held (main, 3 Dec: Kintsugi's gold glints, the living camos' glow). GunParts plays them on the
-- weapon model in first person and on everyone's third-person copy:
--   draw     every time it's pulled out (it starts with the model, after `delay`, while the weapon comes up)
--   inspect  the INSPECT key (I), or reload / pad X with a melee weapon out (Arsenal)
--   idle     after IDLE_AFTER s holding it with nothing happening, then every IDLE_AFTER..+IDLE_RAND s
--   kill     a kill with it
-- A swing, stab or lunge (any clip that isn't a draw), fire or aim stops a move dead: it never delays an attack, and
-- the draw's gate (Rules) is unchanged.
--
-- A move:
--   keys  { t s, angle rad, ease? } the whole weapon's turn about the row's `pivot` (file metres, the model's own
--         frame) round its `axis`. Every piece turns, never the hands (GunParts: the hands hang off the root). Into
--         each key: smooth (ease in and out), or "l" linear. The last angle must be a whole number of turns (it ends
--         where it started). A wrap row has no keys
--   snd   { t s, name } recordings (store.json fl_*) played as the move passes t
--   fx    { t s, kind, args } effects (client FlourishFx: "glint", "glow", "vfx" a bought-pack effect), no text or logos
--   bal   true: the butterfly knife's own balisong inspect (GunParts' BAL_INSPECT flips) instead of a turn; "kill" its
--         kill fan (BAL_KILL)
--   clip  an Anims clip of the hand and forearm under the move (from its start, delay included): the viewmodel plays
--         it in first person, ThirdPerson on the body (tools/roblox/flourish_hand.py, timed from reference footage)
--   delay s held at rest before the move starts (a draw)
-- The hand and arm poses for a move come from mocap or the bought packs, never hand-keyed (poses-from-references):
-- round 1 needs none; a spin is the weapon's own.
local Flourish = {}

local TAU = 2 * math.pi
Flourish.IDLE_AFTER = 8
Flourish.IDLE_RAND = 4
Flourish.KINDS = { "draw", "inspect", "idle", "kill" }

export type Move = { keys: { { any } }?, snd: { { any } }?, fx: { { any } }?, delay: number?, bal: boolean?, clip: string? }
export type Row = { pivot: Vector3?, axis: string?, draw: Move?, inspect: Move?, idle: Move?, kill: Move? }

Flourish.SKIN = {
	-- the karambit's ring tricks: the knife turns about the finger ring's centre, in its own plane (the model's y-z).
	-- Negative = the blade goes up and over the top, away from you
	knife_karambit = {
		pivot = Vector3.new(0, 0.0014, 0.0236), axis = "x",
		-- two quick turns round the ring as it comes up, a catch
		draw = { delay = 0.1, keys = { { 0, 0 }, { 0.36, -2 * TAU - 0.3 }, { 0.48, -2 * TAU } },
			snd = { { 0.02, "fl_spin" }, { 0.19, "fl_spin" } }, clip = "fl_karambit_draw" },
		-- two turns forward, one back, a half turn over into the other grip, held a moment, back, a settle
		inspect = { keys = {
			{ 0, 0 }, { 0.5, -2 * TAU }, { 0.62, -2 * TAU },
			{ 1.0, -TAU },
			{ 1.12, -TAU }, { 1.34, -TAU - math.pi - 0.12 }, { 1.44, -TAU - math.pi },
			{ 1.8, -TAU - math.pi + 0.06 }, { 2.0, -TAU + 0.14 }, { 2.14, -TAU - 0.05 }, { 2.24, -TAU },
		}, snd = { { 0.02, "fl_spin" }, { 0.26, "fl_spin" }, { 0.66, "fl_spin" }, { 1.13, "fl_spin" }, { 1.81, "fl_spin" } },
			clip = "fl_karambit_inspect" },
		-- one lazy turn
		idle = { keys = { { 0, 0 }, { 0.36, -TAU - 0.22 }, { 0.48, -TAU } }, snd = { { 0.02, "fl_spin" } }, clip = "fl_karambit_idle" },
		-- one quick turn
		kill = { keys = { { 0, 0 }, { 0.26, -TAU - 0.2 }, { 0.36, -TAU } }, snd = { { 0.01, "fl_spin" } }, clip = "fl_karambit_kill" },
	},
} :: { [string]: Row }

-- (4 Dec 2026) ROUND 1 SKINS. Effects and recordings only: the gun's own class inspect (CLASS below) plays under an
-- inspect like these (no turn of their own). vfx scale = of the weapon's size; tints from each set's palette
local function set(ids: { string }, row: Row)
	for _, id in ids do (Flourish.SKIN :: any)[id] = row end
end
-- the butterfly knife: I plays the balisong inspect it already does after a while holding it (GunParts)
-- (4 Dec) and its hand rides the flips: the forearm rolls the other way with each whip (tools/roblox/flourish_pose.py)
-- (4 Dec, the owner: "the same animation and hand animation as karambit": reference-timed per whip, the idle flips too;
-- round 2, "Can you reference the Rivals one?": Rivals-timed, its own rest in the hand (Holds), fan = the idle's short fan)
Flourish.SKIN.knife_butterfly = { inspect = { bal = true, clip = "fl_butterfly_inspect" }, draw = { clip = "fl_butterfly_draw" },
	fan = { clip = "fl_butterfly_idle" },
	kill = { bal = "kill", clip = "fl_butterfly_kill", snd = { { 0.08, "fl_spin" }, { 0.26, "fl_spin" } } } }
-- Seraph: a soft white-gold puff and a warm light as it comes out; a glow and pale sparkles while you look at it
set({ "ar_seraph", "ar_seraph_tripo", "burst_seraph", "katana_seraph", "pistol_seraph", "sniper_seraph" }, {
	draw = { fx = { { 0.05, "vfx", { name = "WF_Puff", scale = 0.02, tint = "fff4d6" } }, { 0.1, "glow", { color = "ffe9a8", dur = 0.6, peak = 1.0 } } } },
	inspect = { fx = { { 0.1, "glow", { color = "ffe9a8", dur = 1.4, peak = 0.8 } }, { 0.3, "glint", { color = "fff1c2", n = 6, dur = 1.2 } } } },
})
-- Ducky (Royal Duck too): a squeak and a puff of pale blue bubbles on the draw; two squeaks on the inspect
set({ "katana_ducky", "katana_ducky_tripo", "lmg_ducky", "pistol_ducky_tripo", "revolver_ducky", "smg_ducky_tripo", "sniper_ducky_tripo" }, {
	draw = { snd = { { 0.12, "squeak" } }, fx = { { 0.1, "vfx", { name = "WF_Puff", scale = 0.015, tint = "bfe8ff" } } } },
	inspect = { snd = { { 0.25, "squeak" }, { 1.0, "squeak" } },
		fx = { { 0.2, "vfx", { name = "WF_Puff", scale = 0.015, tint = "bfe8ff" } }, { 0.95, "vfx", { name = "WF_Puff", scale = 0.015, tint = "bfe8ff" } } } },
})
-- Infernal: embers and a red-orange flare as it comes out; it glows like a coal while you look at it
set({ "ar_infernal", "burst_infernal", "katana_infernal", "pistol_infernal", "sniper_infernal" }, {
	draw = { fx = { { 0.05, "vfx", { name = "WF_GoldSparks", scale = 0.025, tint = "ff6a2a" } }, { 0.05, "glow", { color = "ff4a1a", dur = 0.7, peak = 1.2 } } } },
	inspect = { fx = { { 0.1, "glow", { color = "ff4a1a", dur = 1.6, peak = 0.9 } }, { 0.4, "vfx", { name = "WF_GoldSparks", scale = 0.02, tint = "ff6a2a" } } } },
})
-- Tidecrest: a sea-green swirl and its own swing as it's drawn; a drift of pale pink puffs while you look at it
Flourish.SKIN.katana_sakura = {
	draw = { snd = { { 0.05, "skin_katana_sakura_swing" } }, fx = { { 0.08, "vfx", { name = "WF_Swirl", scale = 0.025, tint = "7fe0d0" } } } },
	inspect = { fx = { { 0.2, "vfx", { name = "WF_Puff", scale = 0.015, tint = "ffc4dc" } }, { 1.0, "vfx", { name = "WF_Puff", scale = 0.015, tint = "ffc4dc" } } } },
}

-- a wrap's effects on top of the skin's moves (Roster wrap ids). colours from the wrap's own palette
Flourish.WRAP = {
	-- Kintsugi: gold glints running over the weapon as it comes up and while you look at it
	kintsugi = {
		draw = { fx = { { 0.12, "glint", { color = "ffb820", n = 5, dur = 0.5 } } } },
		inspect = { fx = { { 0.1, "glint", { color = "ffb820", n = 8, dur = 1.6 } } } },
	},
	-- the living camos: the lava glows up as it comes out
	lavalamp = { draw = { fx = { { 0.08, "glow", { color = "ff7a2a", dur = 0.7, peak = 1.2 } } } },
		inspect = { fx = { { 0.1, "glow", { color = "ff2a6a", dur = 1.2, peak = 0.9 } } } } },
	molten = { draw = { fx = { { 0.08, "glow", { color = "ff6a1a", dur = 0.7, peak = 1.3 } } } },
		inspect = { fx = { { 0.1, "glow", { color = "ff6a1a", dur = 1.2, peak = 1.0 } } } } },
} :: { [string]: Row }

-- a weapon CLASS's moves (main, 3 Dec: the Mixamo clips): an Anims clip of the hands and the gun together, made by
-- tools/roblox/mocap_hold.py from the vault's Assets/mixamo-03dec clips. Arsenal plays it on your viewmodel when the
-- held skin has no move of that kind of its own; a shot or aim cuts it (VM.cut). first person only for now: everyone
-- else's view needs an R15 upload of the same clip (tools/blender/mixamo_r15.py)
Flourish.CLASS = {
	-- 34 "looking at rifle": rolled onto its side and back; 37 a rifle pull-out, 40% of its turn (mocap_hold.py --devk)
	rifle = { inspect = "inspect_rifle", draw = "draw_rifle_mx" },
	-- 36 a pistol draw from the back, 40% of its turn. the inspect (4 Dec): not Mixamo (neither examine turns a pistol
	-- over without going end-on) but the karambit's method, timed from CS2's pistol inspect (tools/roblox/flourish_pose.py):
	-- up to the centre-right with the barrel left, side-on, rolled about the barrel to show the other side, back
	pistol = { inspect = "inspect_pistol", draw = "draw_pistol_mx" },
	-- every knife skin with no inspect of its own: CS2's classic knife inspect (blade up, one face, rolled to the other)
	knife = { inspect = "inspect_knife" },
} :: { [string]: { [string]: string } }
Flourish.WEAPON = {
	ar = "rifle", smg = "rifle", burst = "rifle", dmr = "rifle", lmg = "rifle", sniper = "rifle", lever = "rifle",
	shotgun = "rifle", autoshot = "rifle", knife = "knife",
	pistol = "pistol", revolver = "pistol",
} :: { [string]: string }
function Flourish.classClip(wid: string?, kind: string): string?
	local c = if wid then Flourish.WEAPON[wid] else nil
	local row = if c then Flourish.CLASS[c] else nil
	return if row then row[kind] else nil
end

local function byTime(a: { any }, b: { any }): boolean return a[1] < b[1] end
local cache: { [string]: Row | false } = {}
-- the row for a skin and a wrap held together (nil: nothing to play). the wrap's events join each of the skin's moves
-- (and give a move of their own where the skin has none)
function Flourish.row(skin: string?, wrap: string?): Row?
	local key = (skin or "") .. "|" .. (wrap or "")
	local got = cache[key]
	if got ~= nil then return if got then got else nil end
	local S = if skin then Flourish.SKIN[skin] else nil
	local W = if wrap then Flourish.WRAP[wrap] else nil
	local out: Row? = nil
	if S and not W then
		out = S
	elseif W then
		local r: any = { pivot = S and S.pivot, axis = S and S.axis }
		for _, kind in Flourish.KINDS do
			local a: any, b: any = S and (S :: any)[kind], (W :: any)[kind]
			if a or b then
				local mv: any = { keys = a and a.keys, bal = a and a.bal, clip = a and a.clip, delay = (a and a.delay) or (b and b.delay) or 0, snd = {}, fx = {} }
				for _, src in { a, b } do
					if src then
						for _, e in src.snd or {} do table.insert(mv.snd, e) end
						for _, e in src.fx or {} do table.insert(mv.fx, e) end
					end
				end
				table.sort(mv.snd, byTime); table.sort(mv.fx, byTime)
				r[kind] = mv
			end
		end
		out = r
	end
	cache[key] = if out then out else false
	return out
end

-- a move's turn at t (s since it began; 0 without keys), and its length (its keys, sounds and effects all done)
function Flourish.angle(mv: Move, t: number): number
	local k = mv.keys
	if not k then return 0 end
	if t <= k[1][1] then return k[1][2] end
	for i = 1, #k - 1 do
		local a, b = k[i], k[i + 1]
		if t <= b[1] then
			local u = math.clamp((t - a[1]) / math.max(1e-6, b[1] - a[1]), 0, 1)
			if b[3] ~= "l" then u = u * u * (3 - 2 * u) end
			return a[2] + (b[2] - a[2]) * u
		end
	end
	return k[#k][2]
end
function Flourish.length(mv: Move): number
	local n = 0
	if mv.keys then n = mv.keys[#mv.keys][1] end
	for _, e in mv.snd or {} do n = math.max(n, e[1] + 0.05) end
	for _, e in mv.fx or {} do n = math.max(n, e[1] + 0.05) end
	return n
end

return Flourish
