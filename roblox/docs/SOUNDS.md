# Sound audit: real recordings only (11 Dec 2026, place version 1948)

The owner's rules, all in force: no code-generated or synth sounds (16 Nov); no crowd, murmur or voice sounds except the
zombie creature vocals in ZOMBIES (17 Nov); no pitch tricks faking one sound from another (27 Nov); no AI or
text-to-audio sounds, real recordings only (11 Dec, "No ai sfx").

**What was checked:**
- **The library:** every take in `store.json` (301 names, 400 takes: 354 Pro Sound Effects, 46 Freesound CC0 cuts we
  uploaded).
- **Freesound:** every Freesound page, read for its description, tags and equipment (41 sounds, plus the two putts the
  golf cup was mixed from).
- **Pro Sound Effects:** checked by title and description. Every take whose title or description says synth, magic,
  sci-fi, UI tone or laser was looked up.
- **The code:** every audio id written in `roblox/src` was named with `GetProductInfo`, and every `Sfx.play` or
  `PlaybackSpeed` with a pitch far from 1 was checked.
- **The place:** every Sound, AudioPlayer and sound attribute was scanned (93,329 instances).
- **Old upload:** the old loot arpeggio (`jf_loot_win_legendary`, 85564397490700) is used nowhere.

**Verdicts:**
- **PASS:** a real recording, trimmed, layered, EQ'd or lightly processed. Pro Sound Effects, APM and Roblox's UI pack
  pass unless the take itself is a synth.
- **FAIL:** AI, text-to-audio, synth or DAW-made, a pitch trick faking another sound, or no traceable real source.
- **WARN:** heavily processed real sound. It was replaced where a clean real take exists, and listed otherwise.

**How the swaps were matched:**
- **Level:** each new take was measured the same way as the old one (AudioPlayer into an AudioAnalyzer, silent; the
  loudest 0.4 s, dB) and given the Volume that plays it as loud as the take it replaces.
- **Length:** cut to about the old length, ending where the sound has died away.
- **Studio:** swapped with `node tools/roblox/store_sounds.mjs only=<names>`.

## FAIL, replaced (all Pro Sound Effects recordings now)

| name | was | why | now: id, title, cut (s) |
| --- | --- | --- | --- |
| `zone_lot` (entering the training lot) | Freesound 146932 "Wind Gust" | a synth: "self generated", Xpand2 plug-in in Pro Tools, tagged midi/synth | 9120698415 Whoosh By Howling Wind Light Rumbling 12, 0.4–3.6 |
| `zone_training` (entering the training hall) | Freesound 367125 "Air Hiss" | no source given ("sounded like air hissing from something") | 9114887944 Jet Boots Pneumatic Air Hisses 1, 0.1–1.8 (the first burst) |
| `skin_lever_dust_fire` (Iron Horse shot layer) | Freesound 244345 "Musket Explosion" | "An explosion made with audacity" | 9118173988 Rifle Single Shots 3 (a Barrett .50 cal), 0–1.2 |
| `ranked_fire` (the RANKED switch's flames) | Freesound 739487 "Fire Trap" | slowed and pitched-down fragments of another clip (a pitch trick) | 9114446277 Fire Whoosh 6 (a kerosene-and-air torch burst) |
| `death` | Freesound 430978 "Low impact" | "cinematic" design, no recording given | 9113551983 Boom Thump Rattling Impacts Light Crunch 4 |
| `whoops` (a slip, out of bounds, GO GO GO) | Freesound 683101 "quick woosh" | the page is only an advert, no source | 9126283592 Wood Swish Ruler Whoosh Fast Movement In Air |
| `golf_tp` (the golf ball warping back) | Freesound 735062 "Fast Warp In" | metal and glass "obliterated" with effects | 9125807267 Rising Whoosh Hissing Suck Burst Swooshing In |
| `kill` | PSE 9126074189 Synth Sparkle Tone … Ding 4 | a synth tone (category User Interface) | 9116224467 Large Metal Triangle Single Ringing Hits 12 |
| `loot_win_common` | PSE 9119802022 Synth Chime Single Synth Tone 2 | a synth chime | 9116224196 Large Metal Triangle Single Ringing Hits 9, 0–1.5 |
| `loot_win_rare` | PSE 9126073318 Synth Sparkle Tone … Bell Tone Ding 1 | a synth tone | 9119642669 Store Entry Bell 2 (a high double ding), 0–2.2 |
| `loot_win_epic` | PSE 9126072698 Synth Sparkle Tone … Bell Tone Ding 2 | a synth tone | 9125493209 Door Chime Various Two Three Note Melodies 2, 0.1–3.6 |
| `loot_win_legendary` | PSE 9125641284 Magic Synth Stinger Glassine Multi Tone Burst 1 | a synth stinger | 9119447936 Sparkle Bell Tree Wind Chimes 1, 0.25–4.5 (a real bell-tree run) |
| `skin_revolver_ducky_fire` (Royal Duck layer) | PSE 9126076030 Synth Sparkle Tone … Ping 4 | a synth tone | 9119536579 Squeaky Toy Abuse 3 (a rubber toy squeak) |
| `skin_sniper_triangulum_cycle` | PSE 9126072453 Synth Sparkle Tone … Bell Tone Burst 7 | a synth tone | 9116223900 Large Metal Triangle Single Ringing Hits 4, 0–0.6 |
| `skin_sniper_triangulum_fire` | PSE 9116394876 Magic Glows Soft Clusters Of Chiming Hits 2 | "magic glow", category Energy: designed | 9125670504 Metal Impacts Chime-Like Against Each Other, 0–1.4 |
| `zm_term_sel` (ZOMBIES briefing terminal) | PSE 9119802022 Synth Chime Single Synth Tone 2, 0–0.35 | a synth chime | 9113874782 Computer Keyboard 1 (one key) |
| `zm_term_ready` | the same synth chime, 0–0.9 | a synth chime | 9116224196 Large Metal Triangle Single Ringing Hits 9, 0–1.5 |
| `round_start` | Freesound 648534 "Transition Hit SFX" (WARN) | a "cinematic" processed hit | 9113966184 Crash Cymbal Metal Hit Various Hits 2, 0–2.1 (the first crash) |
| `round_end` (also a finisher cue) | Freesound 736852 "Transition (hit and whoosh)" (WARN) | "a highly processed metal jar" | 9125557416 Finger Cymbal Single Hits With Triangle Striker, 0–3.4 |
| `zm_wind` (the ZOMBIES films' wind bed) | our upload 75933475633293 of Freesound 521820 "Polar Wind" | "wind sounds I made from white noise" | 9114057104 Desert Wind Whistley Light Gusts 1, 1–36, Looped, Volume 8.75. (ZOMBIES.md says the library has no natural wind: its search ran with the default AudioSubType Music) |

Also swapped in the place (asset swaps, no code changed):
- The training lot's door-panel `Buzz` (Timer) played the old `whoops` file; it now plays the new take at Volume 3.7
  (level-matched).
- Desert v2's `WindSound` is now the Pro Sound Effects desert wind (see WARN).

Checks (Studio, place version 1948):
- **Edit:** the 20 Sounds were read back before the swap and matched `store.json`.
- **Play:** every one of the 20 loads (`IsLoaded`, real `TimeLength`) and plays with a real `PlaybackLoudness` (local
  copies at Volume 0.01).
- **Play, by walking:** the test character walked into the training lot. The sound-start log shows the new `zone_lot`
  (9120698415), and the lot timer's `Buzz`, `Start` and `End` copies on the new takes.
- **Not checked:** nobody heard them (the sessions can't listen); the owner's ears are the real test.

**Search tip:** `AudioSearchParams.AudioSubType` defaults to **Music**. Set it to `Enum.AudioSubType.SoundEffect`
for Pro Sound Effects, or the search shows only long clips and misses most words.

## WARN

| what | id, source | why | what it needs |
| --- | --- | --- | --- |
| `hunt_bounce` (HOUSE HUNT bed bounce) | Freesound 540276 "trampoline bounce.wav" by zepurple | no recording info on its page | Pro Sound Effects has no trampoline or spring bounce. A real Freesound CC0 recording needs the owner's own yes to a download list |
| `laser_fire`, `skin_revolver_star_fire` | PSE 9116236630 / 9116235979 Laser Cannon 1702 / 1406 | designed sci-fi lasers ("Sci Fi Weapon, Whistley, Air Pressure"), not called synth | no real-recorded laser in the library. Kept; the owner's call |
| THE HOUSE's piano (24 notes, `HuntConfig` `H.PIANO.notes`) | Creator Store uploads by I_AmKota, "piano note c4" … "c6" | no source given | Pro Sound Effects has no single piano notes. Real ones (Freesound CC0) need the owner's yes |
| The Gut's train (arena attribute `TrainSound`) | 5870203641 "NYC Subway Passing Express Train (Short)", a SolarZone upload | no source given | Pro Sound Effects has only subway interiors and doors, no pass-by. A Freesound CC0 pass-by needs the owner's yes |
| HOUSE HUNT washing machine (`HuntFun.luau` line 178) | `minigun_spin` at PlaybackSpeed 0.55 | a pitch trick: a minigun motor slowed to pass as a washer drum | real washer recordings exist (PSE "1990 Whirlpool Washer", "Sears Washing Machine"). It needs a new library name and a one-line code change in the hunt session's file |
| Desert v2 sandstorm wind (arena attribute `WindSound`) | now PSE 9114057104 Desert Wind Whistley Light Gusts 1 (was our upload 75933475633293 of Freesound 521820 "Polar Wind", made from white noise: FAIL) | the real wind is about 28 dB quieter than the white-noise loop, and `DesertStorm.client.luau` line 164 plays it at a fixed 0.7 | that Volume raised to about 10 (vehicles session's file). Until then the sandstorm is nearly silent |

## Passed after a closer look

- **Freesound CC0 cuts kept (each page names a real recording):**
  - 26349 party popper (Sony Minidisc); 183531 fridge door (Zoom H1); 213181 heartbeat (Tascam DR-07).
  - 221650 foot drag; 235618 tap into a sink; 240313 and 334222 marbles; 266682 and 344360 doors.
  - 271370 a singing bowl struck; 276600 a gloved hand on a helmet; 325274 a wood plank hit; 339365 basement hits.
  - 349698 breath into the mic; 383828 an old garage door; 418509 a duck (field recording); 440499 a light switch.
  - 478238 planks dropped (phone); 481789 a latch (Sony PCM-A10); 484157 a fluorescent tube; 494797 a jacket (Zoom H4N).
  - 521587 and 521590 boots (H4n); 533044 boots on wood (H5); 548340 a police helicopter; 648957 marbles on a floor.
  - 843295 an air vent (MKH 60 into a Zoom F3, "minimally EQ'd").
  - 512505 golf cup: mixed from two real putts (21878, and 408260 on a Zoom H6).
  - The hub fountain, 676173 (Zoom H5): our uploads 100024139167669 and 110264836521979.
- **Audio ids in the code** (named with `GetProductInfo`; all pass):
  - Pro Sound Effects: the finisher beds (Waterfall Steady Stream 2, Desert Wind Whistley Light Gusts 1, Wood Door Creak Squeak 3), the owner whistle (Referee Whistle 2), and the HOUSE HUNT intro and house beds (Command Room Tone, Morning Birds 2, Television Static, Whoosh Slam 1, Apple Keyboard 28, Switches, Leather Sofa 4, Hand Clap ×4, Wagon Slow 1).
  - APM: Gunslingers, HEARTBEAT 02 96BPM, and the five emote tracks.
- **Pro Sound Effects takes named after machines** are real recordings: Electric Zaps 4, 6 and 8 (category Electric - Arcs & Zaps), Robot Impact and Robot Debris (metal clangs).
- **Pitch on a sound's own recording is fine**, not a trick:
  - the swing creak, the reel rush, the speed-lines wind, the T-bag and the victory heartbeat follow their motion;
  - the HOUSE HUNT stove plays its flame loop at 0.8;
  - the chess piece's gavel at 1.7 is only a fallback that never plays, because `mini_piece` exists.
- **The old loot arpeggio upload** (`jf_loot_win_legendary`, 85564397490700) is used nowhere.
- **Studio:** the place holds no other sound outside the library.

## Every take in the library after the audit

<details><summary>400 takes</summary>

| name | id | source | verdict |
| --- | --- | --- | --- |
| `arrow_hit` | 9113999366 | PSE: Crossbow Bolts Impact 30 | PASS |
| `arrow_hit` | 9113999645 | PSE: Crossbow Bolts Impact 38 | PASS |
| `arrow_wall` | 9113161857 | PSE: Arrow In And Hit 19 | PASS |
| `arrow_wall` | 9113161406 | PSE: Arrow In And Hit 13 | PASS |
| `banana_fire` | 9117841338 | PSE: Pop Airy 1 | PASS |
| `bigpop` | 9113263454 | PSE: Balloon Pop 1 | PASS |
| `blood_boom` | 9119481494 | PSE: Splash Slightly Boomy 1 | PASS |
| `blood_erupt` | 9125498766 | PSE: Drain Bubbling Liquid Gurgle Emptying Drain | PASS |
| `blood_fire` | 9120629100 | PSE: Web Shoot Short Juicy Launch 1 | PASS |
| `blood_fire` | 9120629317 | PSE: Web Shoot Short Juicy Launch 3 | PASS |
| `blood_stick` | 9113489280 | PSE: Body Hit 6 | PASS |
| `blood_stick` | 9113514756 | PSE: Body Hit Sloshy 11 | PASS |
| `bloop` | 9112751731 | PSE: Bubble Bloop High Pitched Cute 6 | PASS |
| `blow` | 9117895638 | PSE: Pressure Blast 43 | PASS |
| `blower_loop` | 9114743130 | PSE: Hair Dryer 3 | PASS |
| `blub` | 9120310416 | PSE: Underwater Bubbles Deeper Med Short Bursts 6 | PASS |
| `boing` | 73569430599391 | Freesound CC0: "marble.wav" by jradcoolness (334222) | PASS |
| `bonk` | 9119747120 | PSE: Sword Impact 102 | PASS |
| `boom` | 9114087096 | PSE: Dirt Explosion 3 | PASS |
| `bow_draw` | 9125405163 | PSE: Bow Stretches Wood Creaking Ripping Tearing | PASS |
| `bowl_hit` | 9113535217 | PSE: Body Slam Low End Thump 2 | PASS |
| `bowl_roll` | 9116620884 | PSE: Metal Drum 50 Gallon Rolling On Blacktop 1 | PASS |
| `bowl_strike` | 9113559265 | PSE: Bowling Ping 1 | PASS |
| `box_bell` | 9113804421 | PSE: Church Bell Soft Clanking Hits 1 | PASS |
| `bread_bonk` | 9113497639 | PSE: Body Hit Ham Hits 12 | PASS |
| `bread_bonk` | 9113487557 | PSE: Body Hit 7 | PASS |
| `breath_loop` | 9114429860 | PSE: Fire Burst 9 | PASS |
| `burst_ding` | 9125485591 | PSE: Desk Bell Counter Service Single Ringing Ding | PASS |
| `card_blast` | 9116490163 | PSE: Meaty Thud 4 | PASS |
| `card_blast` | 9116489362 | PSE: Meaty Thud 6 | PASS |
| `card_dash` | 9120704978 | PSE: Whooshes Fast Wipes Quick Airy Slices 3 | PASS |
| `card_dash` | 9120704709 | PSE: Whooshes Fast Wipes Quick Airy Slices 2 | PASS |
| `card_deal` | 9114035348 | PSE: Deck Of Cards 2 | PASS |
| `card_heal` | 9119447936 | PSE: Sparkle Bell Tree Wind Chimes 1 | PASS |
| `card_throw` | 9114035710 | PSE: Deck Of Cards 9 | PASS |
| `card_throw` | 9114035590 | PSE: Deck Of Cards 6 | PASS |
| `card_tp` | 9117830355 | PSE: Pop Airy 32 | PASS |
| `cart_hit` | 9119088927 | PSE: Shopping Cart 2 | PASS |
| `cart_hit` | 9119089217 | PSE: Shopping Cart 5 | PASS |
| `cart_roll` | 9119096399 | PSE: Shopping Cart Roll By 2 | PASS |
| `chicken_fire` | 9114659666 | PSE: Grenade Launcher 2 | PASS |
| `chicken_squeak` | 9125994570 | PSE: Squeeze Toy Squeaky Rubber With Noisemaker H | PASS |
| `clatter` | 117109690226189 | Freesound CC0: "Marbles Rolling.wav" by DANGEROUSmusicKC (648957) | PASS |
| `click` | 9117396968 | PSE: Pistol Handling 7 | PASS |
| `crit_return` | 9119028721 | PSE: Sever Metal Hit 2 | PASS |
| `crit_return` | 9119746759 | PSE: Sword Hit 3 | PASS |
| `crunch` | 9113958797 | PSE: Crack Egg Crunchy 4 | PASS |
| `death` | 9113551983 | PSE: Boom Thump Rattling Impacts Light Crunch 4 | PASS |
| `door_vip_bell` | 9125485591 | PSE: Desk Bell Counter Service Single Ringing Din | PASS |
| `door_vip_slide` | 9119203830 | PSE: Sliding Glass Door 1 | PASS |
| `draw_minigun` | 9116357621 | PSE: Machine Gun Bolt 4 | PASS |
| `edge_full` | 9119076918 | PSE: Shing Ringy 4 | PASS |
| `empty` | 9117396574 | PSE: Pistol Handling 2 | PASS |
| `fl_spin` | 9119712550 | PSE: Swish Thin 10 | PASS |
| `fl_spin` | 9119749263 | PSE: Sword Swish 5 | PASS |
| `flame_burn` | 9114438917 | PSE: Fire Sheet 3 | PASS |
| `framepop` | 9118833449 | PSE: Scrapbook Close 3 | PASS |
| `fuse_tick` | 9114071134 | PSE: Dial Switch Twisting Sharp Ticking 79 | PASS |
| `fuse_tick` | 9114068074 | PSE: Dial Switch Twisting Sharp Ticking 26 | PASS |
| `gas_hiss` | 9113045715 | PSE: Aerosol Spray Can 4 | PASS |
| `gavel_charge` | 9120768499 | PSE: Wind Suck Backwards Swooshing Build Up 1 | PASS |
| `gavel_strike` | 9114559395 | PSE: Gavel Hits Big Impacts Reverberant 3 | PASS |
| `gavel_strike` | 9114559389 | PSE: Gavel Hits Big Impacts Reverberant 5 | PASS |
| `glorp` | 9119990452 | PSE: Tentacle Slime 1 | PASS |
| `glug` | 9117645587 | PSE: Plastic Water Jug Glugs 4 | PASS |
| `golf_cup` | 79710434336505 | Freesound CC0: "Minigolf putt, right into the hole!" by pfranzen (512505), 0.88-2.53 s | PASS |
| `golf_fan` | 90617606831514 | Freesound CC0: "Air Return Vent (loop)" by NickTayloe (843295), 0.5-6.1 s crossfaded into a loop | PASS |
| `golf_tp` | 9125807267 | PSE: Rising Whoosh Hissing Suck Burst Swooshing In | PASS |
| `gun_akimbo` | 9113029162 | PSE: 9 Mm Gun Firing 3 | PASS |
| `gun_akimbo` | 9113029223 | PSE: 9 Mm Gun Firing 4 | PASS |
| `gun_ar` | 9116337104 | PSE: Machine Gun 1 | PASS |
| `gun_ar` | 9116337462 | PSE: Machine Gun 6 | PASS |
| `gun_ar` | 9116337319 | PSE: Machine Gun 4 | PASS |
| `gun_autoshot` | 9112912844 | PSE: 12 Gauge Shotgun 301 | PASS |
| `gun_autoshot` | 9112912379 | PSE: 12 Gauge Shotgun 101 | PASS |
| `gun_bow` | 9114001369 | PSE: Crossbow Fire 12 | PASS |
| `gun_bowling` | 9116476627 | PSE: Massive Footstep Impact 1 | PASS |
| `gun_burst` | 9113178194 | PSE: Assault Rifle 3 | PASS |
| `gun_burst` | 9113180776 | PSE: Assault Rifle 9 | PASS |
| `gun_burst` | 9113180934 | PSE: Assault Rifle 13 | PASS |
| `gun_cart` | 9113535176 | PSE: Body Slam Low End Thump 1 | PASS |
| `gun_dmr` | 9114725315 | PSE: Gun Retort 1 | PASS |
| `gun_lever` | 9116335036 | PSE: Machine Gun 1 | PASS |
| `gun_lmg` | 9116343569 | PSE: Machine Gun 4 | PASS |
| `gun_lmg` | 9116343230 | PSE: Machine Gun 6 | PASS |
| `gun_lmg` | 9116340968 | PSE: Machine Gun 2 | PASS |
| `gun_marbles` | 9114706742 | PSE: Gun Live Ammunition 3 | PASS |
| `gun_minigun` | 9116922304 | PSE: Minigun Metallic Reflections 1 | PASS |
| `gun_minigun` | 9116922596 | PSE: Minigun Metallic Reflections 2 | PASS |
| `gun_minigun` | 9116922611 | PSE: Minigun Metallic Reflections 3 | PASS |
| `gun_nailgun` | 9117052716 | PSE: Nail Gun Pneumatic Air Bursts 4 | PASS |
| `gun_nailgun` | 9117051336 | PSE: Nail Gun Pneumatic Air Bursts 7 | PASS |
| `gun_nailgun` | 9117052397 | PSE: Nail Gun Pneumatic Air Bursts 1 | PASS |
| `gun_pistol` | 9114720229 | PSE: Gun Live Ammunition 101 | PASS |
| `gun_pistol` | 9114692535 | PSE: Gun 9 Mm Beretta 101 | PASS |
| `gun_redline_k0` | 9116335315 | PSE: Machine Gun 5 | PASS |
| `gun_redline_k10` | 9113852816 | PSE: Colt 22 Revolver 1 | PASS |
| `gun_redline_k5` | 9117399569 | PSE: Pistol Single Shots 1 | PASS |
| `gun_revolver` | 9119297472 | PSE: Smith Wesson 357 Magnum 11 | PASS |
| `gun_sawnoff` | 9112910526 | PSE: 12 Gauge Shotgun 4 | PASS |
| `gun_scythe` | 9114720370 | PSE: Gun Live Ammunition 302 | PASS |
| `gun_scythe` | 9114724063 | PSE: Gun Live Ammunition 4 | PASS |
| `gun_shotgun` | 9114724430 | PSE: Gun Live Ammunition 5 | PASS |
| `gun_smg` | 9113029078 | PSE: 9 Mm Gun Firing 1 | PASS |
| `gun_smg` | 9113029461 | PSE: 9 Mm Gun Firing 2 | PASS |
| `gun_smg` | 9113029219 | PSE: 9 Mm Gun Firing 5 | PASS |
| `gun_sniper` | 9118173739 | PSE: Rifle Single Shots 1 | PASS |
| `gun_water` | 9119518756 | PSE: Spray Bottle 1 | PASS |
| `gun_water` | 9119519807 | PSE: Spray Bottle 2 | PASS |
| `gun_water` | 9119519818 | PSE: Spray Bottle 4 | PASS |
| `headshot` | 9113133466 | PSE: Anvil Hits Ringing Metal Clinks Blacksmith 4 | PASS |
| `headshot_ko` | 9113133643 | PSE: Anvil Hits Ringing Metal Clinks Blacksmith 8 | PASS |
| `headshot_taken` | 9119072899 | PSE: Shield Impacts 2 | PASS |
| `headshot_taken_ko` | 9125819216 | PSE: Robot Impact Miscellaneous Metal Clangs Clun | PASS |
| `heal` | 9113046623 | PSE: Aerosol Spray Can 4 | PASS |
| `hit` | 9119072631 | PSE: Shield Impacts 1 | PASS |
| `hole` | 9126102694 | PSE: Time Warp Searing Build Up Large Suck Rumble | PASS |
| `hook_empty` | 9126267420 | PSE: Wood Hit Giant Wood Beam Dull Thuds Knocks 1 | PASS |
| `hook_ready` | 9116785204 | PSE: Metal Ratchet Small Ratchet Clicks 13 | PASS |
| `hunt_bounce` | 105646371686054 | Freesound CC0: "trampoline bounce.wav" by zepurple (540276) | WARN: no recording info on its page |
| `hunt_cloth` | 81612895656573 | Freesound CC0: "Jacket/Cloth Rustle 9" by brandondelehoy (494797), the shove's clip cut to 0.03-0.30 s (11 Dec: bandage, medkit, hiding in and out) | PASS |
| `hunt_door_open` | 75676413243392 | Freesound CC0: "Door Open Close" by amholma (344360), the opening | PASS |
| `hunt_door_shut` | 75676413243392 | Freesound CC0: "Door Open Close" by amholma (344360), the closing | PASS |
| `hunt_door_shut` | 137576334443201 | Freesound CC0: "door_close" by wjtaylor (266682) | PASS |
| `hunt_flush` | 9120104604 | PSE: Toilet Blast Water Flush Drips Drain Glug 3 | PASS |
| `hunt_fridge` | 107397061633315 | Freesound CC0: "refrigerator door open" by Yoyodaman234 (183531) | PASS |
| `hunt_pop` | 121491351821695 | Freesound CC0: "Metallic latch release.wav" by Crinkem (481789), loot_pop's clip (11 Dec: taking an item, the prop gun disguise) | PASS |
| `hunt_punch_hit` | 133264076660655 | Freesound CC0: "body_hit.wav" by insanity54 (276600) | PASS |
| `hunt_shove` | 81612895656573 | Freesound CC0: "Jacket/Cloth Rustle 9" by brandondelehoy (494797) | PASS |
| `hunt_switch` | 123796104635630 | Freesound CC0: "Light Switch Turn Off Sound" by ChrisTutorials (440499) | PASS |
| `hunt_tap` | 139861520283494 | Freesound CC0: "Water Out of Faucet Into Sink" by vmgraw (235618) | PASS |
| `hurt` | 9117969584 | PSE: Punch Kit Beefy Hit 1 | PASS |
| `ice_shatter` | 9114855626 | PSE: Ice Block Drop To Concrete Shatter 1 | PASS |
| `ice_shatter` | 9114856749 | PSE: Ice Block Drop To Concrete Shatter 9 | PASS |
| `jump` | 9114890978 | PSE: Jump Swish 1 | PASS |
| `jump` | 9114890995 | PSE: Jump Swish 2 | PASS |
| `kill` | 9116224467 | PSE: Large Metal Triangle Single Ringing Hits 12 | PASS |
| `land` | 9114742182 | PSE: Gym Bag Thudding 5 | PASS |
| `land` | 9113481839 | PSE: Body Fall Wood 2 | PASS |
| `laser_fire` | 9116236630 | PSE: Laser Cannon 1702 | WARN: designed sci-fi laser (no real-recorded laser in the library) |
| `laser_fire` | 9116235979 | PSE: Laser Cannon 1406 | WARN: designed sci-fi laser (no real-recorded laser in the library) |
| `laser_whine` | 9125981170 | PSE: Spaceship Pre Blast Electric Charge Up Glass | PASS |
| `lasso_catch` | 9113463271 | PSE: Block Tackle Rope Pulls Movement 2 | PASS |
| `lasso_slam` | 9113518403 | PSE: Body Hit Wall 1 | PASS |
| `lasso_slam` | 9113518407 | PSE: Body Hit Wall 2 | PASS |
| `lasso_spin` | 9118723476 | PSE: Rope Zuzz Twirl Flap 1 | PASS |
| `lasso_throw` | 9125419776 | PSE: Cable Swish Telephone Wires Whip Thick Spinning | PASS |
| `lasso_throw` | 9113611449 | PSE: Buggy Whip Light Crack Swish Many Versions 6 | PASS |
| `loot_land` | 111288200935954 | Freesound CC0: "drop05.wav" by newagesoup (339365) | PASS |
| `loot_pop` | 121491351821695 | Freesound CC0: "Metallic latch release.wav" by Crinkem (481789) | PASS |
| `loot_tick` | 9119717523 | PSE: Switch Click On Or Off Toggle Button 2 | PASS |
| `loot_win_common` | 9116224196 | PSE: Large Metal Triangle Single Ringing Hits 9 | PASS |
| `loot_win_epic` | 9125493209 | PSE: Door Chime Various Two Three Note Melodies 2 | PASS |
| `loot_win_legendary` | 9119447936 | PSE: Sparkle Bell Tree Wind Chimes 1 | PASS |
| `loot_win_rare` | 9119642669 | PSE: Store Entry Bell 2 | PASS |
| `marble` | 139494817928770 | Freesound CC0: "marble drop" by D.S.G. (240313) | PASS |
| `marble` | 78937454002710 | Freesound CC0: "marble.wav" by jradcoolness (334222) | PASS |
| `mini_piece` | 9125575925 | PSE: Gavel Movement Set Down Drop Light Wood Bounce | PASS |
| `mini_slam` | 9114459038 | PSE: Fist Pounds Table Wooden Impacts 3 | PASS |
| `mini_slam` | 9114460468 | PSE: Fist Pounds Table Wooden Impacts 11 | PASS |
| `minigun_spin` | 9116980359 | PSE: Motor Whine Electric Whirring Buzzing 11 | PASS |
| `minigun_spindown` | 9116980359 | PSE: Motor Whine Electric Whirring Buzzing 11 | PASS |
| `minigun_spinup` | 9116980359 | PSE: Motor Whine Electric Whirring Buzzing 11 | PASS |
| `nail_pinned` | 9117053526 | PSE: Nail Gun Single And Rapid Fire Nails 1 | PASS |
| `nail_wall` | 9119579178 | PSE: Staple Gun 1 | PASS |
| `pad_launch` | 9113050965 | PSE: Air Bolt Gun 4 | PASS |
| `parry` | 9119072660 | PSE: Shield Clang As Hit Metal Sword Hubcap 1 | PASS |
| `parry_perfect` | 9119072674 | PSE: Shield Clang As Hit Metal Sword Hubcap 2 | PASS |
| `photoin` | 9126228631 | PSE: Whoosh Back Zoom Swoosh Fast Camera In And O | PASS |
| `photoout` | 9126228631 | PSE: Whoosh Back Zoom Swoosh Fast Camera In And O | PASS |
| `pin` | 9114659833 | PSE: Grenade Pull Pin 2 | PASS |
| `plip` | 9117838079 | PSE: Pop Airy 9 | PASS |
| `pop` | 9125625388 | PSE: Layered Rips High End Short Energy Bursts Sp | PASS |
| `popper` | 109274868324153 | Freesound CC0: "partypopper.flac" by Streety (26349) | PASS |
| `quack` | 93542098146921 | Freesound CC0: "single quack from a duck" by Mikes-MultiMedia (418509) | PASS |
| `ranked_fire` | 9114446277 | PSE: Fire Whoosh 6 | PASS |
| `reload` | 9113104337 | PSE: Ammo Magazine 3 | PASS |
| `reload_minigun` | 9113103014 | PSE: Ammo Box Movement 2 | PASS |
| `remote_click` | 9118149753 | PSE: Remote Control Button 1 | PASS |
| `remote_click` | 9118150100 | PSE: Remote Control Button 2 | PASS |
| `remote_pause` | 9118090423 | PSE: Record Scratch Variety Pack 4 | PASS |
| `remote_rewind` | 9126093771 | PSE: Tape Machine Flutter Moviola Spinning Rotati | PASS |
| `rev_up` | 9119682372 | PSE: Surreal Car Rev 3 | PASS |
| `reverse` | 9125981170 | PSE: Spaceship Pre Blast Electric Charge Up Glass | PASS |
| `ricochet` | 9118168612 | PSE: Ricochet Metal 1 | PASS |
| `ricochet` | 9118168943 | PSE: Ricochet Metal 4 | PASS |
| `rig_break` | 9118201103 | PSE: Robot Debris Metal Parts Target Drone 1 | PASS |
| `rig_charge` | 9114246115 | PSE: Electric Hum 15 | PASS |
| `rig_denied` | 9119717950 | PSE: Switch Clicks Metallic Dull Pops 7 | PASS |
| `rig_denied` | 9119717971 | PSE: Switch Clicks Metallic Dull Pops 9 | PASS |
| `rig_missile` | 9120009750 | PSE: Thruster Blast 13 | PASS |
| `rig_missile_boom` | 9119236749 | PSE: Small Explosion 1 | PASS |
| `rig_missile_boom` | 9119236757 | PSE: Small Explosion 2 | PASS |
| `rig_off` | 9125925568 | PSE: Servo Shut Off Giant Machine Mechanical Quick | PASS |
| `rig_on` | 9114583506 | PSE: Giant Servo Motor Powering Up 1 | PASS |
| `rig_punch` | 9120006280 | PSE: Thruster Blast 1 | PASS |
| `rig_punch` | 9120009348 | PSE: Thruster Blast 6 | PASS |
| `rig_punch_hit` | 9116673944 | PSE: Metal Impact Heavy Clunking Hits Scraping 4 | PASS |
| `rl_belt` | 9113102913 | PSE: Ammo Box Movement 1 | PASS |
| `rl_bolt_close` | 9119197326 | PSE: Slide Lock 3 | PASS |
| `rl_bolt_open` | 9116357383 | PSE: Machine Gun Bolt 3 | PASS |
| `rl_break_close` | 9119115425 | PSE: Shotgun Handle 3 | PASS |
| `rl_break_open` | 9119115425 | PSE: Shotgun Handle 3 | PASS |
| `rl_casings` | 9113630796 | PSE: Bullet Casings Drop 3 | PASS |
| `rl_charge_back` | 9116357348 | PSE: Machine Gun Bolt 1 | PASS |
| `rl_charge_home` | 9116357355 | PSE: Machine Gun Bolt 2 | PASS |
| `rl_cover_slam` | 9116642648 | PSE: Metal Hatch 2 | PASS |
| `rl_cover_up` | 9114004212 | PSE: Crossbow Movement Latches 8 | PASS |
| `rl_cyl_in` | 9119197255 | PSE: Slide Lock 2 | PASS |
| `rl_cyl_out` | 9119197255 | PSE: Slide Lock 2 | PASS |
| `rl_cyl_spin` | 9116784304 | PSE: Metal Ratchet Small Ratchet Clicks 2 | PASS |
| `rl_hammer` | 9117396530 | PSE: Pistol Handling 1 | PASS |
| `rl_lever` | 9119197532 | PSE: Slide Lock 5 | PASS |
| `rl_mag_out` | 9113104208 | PSE: Ammo Magazine 2 | PASS |
| `rl_pump_back` | 9119115171 | PSE: Shotgun Handle 1 | PASS |
| `rl_pump_home` | 9119115164 | PSE: Shotgun Handle 2 | PASS |
| `rl_shell_drop` | 9113631067 | PSE: Bullet Drops 4 | PASS |
| `rl_shell_drop` | 9113631202 | PSE: Bullet Drops 5 | PASS |
| `rl_shell_in` | 9119116176 | PSE: Shotgun Shells 1 | PASS |
| `rl_slide` | 9119197577 | PSE: Slide Lock 6 | PASS |
| `rope_creak` | 9118714213 | PSE: Rope Creaks Handling Various Creaks 2 | PASS |
| `ropesnap` | 9120200619 | PSE: Towel Cracks Low Intensity Whipping Hits 2 | PASS |
| `round_end` | 9125557416 | PSE: Finger Cymbal Single Hits With Triangle Striker | PASS |
| `round_start` | 9113966184 | PSE: Crash Cymbal Metal Hit Various Hits 2 | PASS |
| `scales_hit` | 9116518524 | PSE: Metal Bangs 2 | PASS |
| `scales_swing` | 9120728883 | PSE: Whoosh Heavy Punches 2 | PASS |
| `scales_swing` | 9120729007 | PSE: Whoosh Heavy Punches 3 | PASS |
| `scythe_dash` | 9126229255 | PSE: Whoosh By Fast Airy Swooshing Whipping Thuds | PASS |
| `scythe_dash` | 9126229490 | PSE: Whoosh By Fast Airy Swooshing Whipping Thuds | PASS |
| `scythe_form` | 9119197267 | PSE: Slide Lock 1 | PASS |
| `scythe_hit` | 9119746592 | PSE: Sword Hit 2 | PASS |
| `scythe_hit` | 9119746751 | PSE: Sword Hit 4 | PASS |
| `scythe_swing` | 9119751240 | PSE: Sword Whip 302 | PASS |
| `scythe_swing` | 9119752176 | PSE: Sword Whip 702 | PASS |
| `shutter` | 9113678227 | PSE: Camera Shutter 1 | PASS |
| `skin_ar_infernal_fire` | 9114446852 | PSE: Fire Whoosh 15 | PASS |
| `skin_ar_infernal_reload` | 9119166435 | PSE: Sizzle Short And Explosive Sear 12 | PASS |
| `skin_ar_seraph_fire` | 9114619050 | PSE: Glass Tinks 2 | PASS |
| `skin_ar_seraph_reload` | 9120433172 | PSE: Violin String Pluck Single Notes 3 | PASS |
| `skin_duck_origami_land` | 9125723704 | PSE: Paper Packet Handling Unfolding Crumpled She | PASS |
| `skin_duck_origami_throw` | 9118835414 | PSE: Scrapbook Open And Turn Pages 2 | PASS |
| `skin_frag_lantern_blast` | 9114447104 | PSE: Fireworks Fast 2 | PASS |
| `skin_frag_lantern_blast` | 9114447096 | PSE: Fireworks Fast 1 | PASS |
| `skin_frag_lantern_throw` | 9117202183 | PSE: Paper Bag Movement Opening Bag Movement 6 | PASS |
| `skin_katana_ducky_hit` | 9125994553 | PSE: Squeeze Toy Squeaky Rubber With Noisemaker H | PASS |
| `skin_katana_sakura_hit` | 9120917813 | PSE: Wood Impacts Soft Impacts On Temple Blocks 6 | PASS |
| `skin_katana_sakura_swing` | 9120751432 | PSE: Wind Chimes Random Metal Ceramic Clinks 1 | PASS |
| `skin_lever_dust_cycle` | 9119623306 | PSE: Steam Piston Pump 10 | PASS |
| `skin_lever_dust_fire` | 9118173988 | PSE: Rifle Single Shots 3 | PASS |
| `skin_lever_star_cycle` | 9118138365 | PSE: Relay Clicks 9 | PASS |
| `skin_lever_star_fire` | 9117405979 | PSE: Plasma Swish 1 | PASS |
| `skin_lmg_ducky_fire` | 9117838079 | PSE: Pop Airy 9 | PASS |
| `skin_lmg_ducky_reload` | 9125702803 | PSE: Mud Puddle Splash Shallow Water Impacts Hits | PASS |
| `skin_lmg_ducky_squeak` | 9125994310 | PSE: Squeeze Toy Squeaky Rubber With Noisemaker H | PASS |
| `skin_medkit_bento_open` | 9120873789 | PSE: Wooden Chest Open Close Cedar Box 9 | PASS |
| `skin_revolver_ducky_cycle` | 9125994553 | PSE: Squeeze Toy Squeaky Rubber With Noisemaker H | PASS |
| `skin_revolver_ducky_fire` | 9119536579 | PSE: Squeaky Toy Abuse 3 | PASS |
| `skin_revolver_dust_fire` | 9118169272 | PSE: Ricochet Reverberant 3 | PASS |
| `skin_revolver_dust_reload` | 9114826593 | PSE: Horse Harness Bells Small Metallic Ringing 3 | PASS |
| `skin_revolver_star_fire` | 9116236630 | PSE: Laser Cannon 1702 | WARN: designed sci-fi laser (no real-recorded laser in the library) |
| `skin_revolver_star_reload` | 9118941667 | PSE: Servo Motor 1 | PASS |
| `skin_smg_pumpkin_fire` | 9120917438 | PSE: Wood Impacts Soft Impacts On Temple Blocks 1 | PASS |
| `skin_smg_pumpkin_reload` | 9126263691 | PSE: Wood Groan Creak Opening Wood Chest Coffin 1 | PASS |
| `skin_smoke_censer_cloud` | 9125740669 | PSE: Pipe Ring Offs Soft Ringing Clinking Impacts | PASS |
| `skin_smoke_censer_throw` | 9125597331 | PSE: Hand Bell Small Cast Iron Buddhist Temple Be | PASS |
| `skin_sniper_triangulum_cycle` | 9116223900 | PSE: Large Metal Triangle Single Ringing Hits 4 | PASS |
| `skin_sniper_triangulum_fire` | 9125670504 | PSE: Metal Impacts Chime- Like Against Each Other | PASS |
| `slap_hit` | 9114771792 | PSE: Hand Slap Claps 3 | PASS |
| `slap_hit` | 9114772106 | PSE: Hand Slap Claps 10 | PASS |
| `slap_whoosh` | 9120972321 | PSE: Wood Whoosh Slicing Air Quick Swings 4 | PASS |
| `sleep_hit` | 9113532998 | PSE: Body Pats Cloth Hits 4 | PASS |
| `slide` | 9119197706 | PSE: Slide On Wood 1 | PASS |
| `slipper_catch` | 9113819689 | PSE: Cloth Flap 12 | PASS |
| `slipper_hit` | 9120003720 | PSE: Thigh Slap 2 | PASS |
| `slipper_throw` | 9120972323 | PSE: Wood Whoosh Slicing Air Quick Swings 3 | PASS |
| `slipper_throw` | 9120972724 | PSE: Wood Whoosh Slicing Air Quick Swings 5 | PASS |
| `snow_throw` | 9120972444 | PSE: Wood Whoosh Slicing Air Quick Swings 1 | PASS |
| `splash` | 9125702439 | PSE: Mud Puddle Splash Shallow Water Impacts Hits | PASS |
| `squeak` | 9125994310 | PSE: Squeeze Toy Squeaky Rubber With Noisemaker H | PASS |
| `step_hard` | 85913962863798 | Freesound CC0: "Hiking Boot Footsteps on Stone" by Fission9 (521590) | PASS |
| `step_hard` | 82842044505739 | Freesound CC0: "Hiking Boot Footsteps on Stone" by Fission9 (521590) | PASS |
| `step_hard` | 95197296619204 | Freesound CC0: "Hiking Boot Footsteps on Stone" by Fission9 (521590) | PASS |
| `step_hard` | 78105880921323 | Freesound CC0: "Hiking Boot Footsteps on Stone" by Fission9 (521590) | PASS |
| `step_metal` | 9114523167 | PSE: Footsteps Truck Bed 3 | PASS |
| `step_metal` | 9114523167 | PSE: Footsteps Truck Bed 3 | PASS |
| `step_metal` | 9114523167 | PSE: Footsteps Truck Bed 3 | PASS |
| `step_metal` | 9114523167 | PSE: Footsteps Truck Bed 3 | PASS |
| `step_soft` | 105250715056292 | Freesound CC0: "Hiking Boot Footsteps on Grass" by Fission9 (521587) | PASS |
| `step_soft` | 79429759852152 | Freesound CC0: "Hiking Boot Footsteps on Grass" by Fission9 (521587) | PASS |
| `step_soft` | 119511201769403 | Freesound CC0: "Hiking Boot Footsteps on Grass" by Fission9 (521587) | PASS |
| `step_soft` | 133013021994977 | Freesound CC0: "Hiking Boot Footsteps on Grass" by Fission9 (521587) | PASS |
| `step_wood` | 101782137690892 | Freesound CC0: "Footsteps_Boots_Wood_Mono.wav" by Nox_Sound (533044) | PASS |
| `step_wood` | 129017087260573 | Freesound CC0: "Footsteps_Boots_Wood_Mono.wav" by Nox_Sound (533044) | PASS |
| `step_wood` | 80734730022649 | Freesound CC0: "Footsteps_Boots_Wood_Mono.wav" by Nox_Sound (533044) | PASS |
| `step_wood` | 88542980715169 | Freesound CC0: "Footsteps_Boots_Wood_Mono.wav" by Nox_Sound (533044) | PASS |
| `swing` | 9126013644 | PSE: Swish Med High End Sharp Swords Fast Punches | PASS |
| `swing` | 9126013382 | PSE: Swish Med High End Sharp Swords Fast Punches | PASS |
| `taser_arc` | 9114277338 | PSE: Electric Zaps 4 | PASS |
| `taser_buzz` | 9114277402 | PSE: Electric Zaps 6 | PASS |
| `taser_buzz` | 9114277623 | PSE: Electric Zaps 8 | PASS |
| `taser_fire` | 9113622104 | PSE: Bulb Air Air Suction And Release 31 | PASS |
| `tennis_bounce` | 9119984265 | PSE: Tennis Ball Bounces Int. Apartment 6 | PASS |
| `tennis_bounce` | 9119984230 | PSE: Tennis Ball Bounces Int. Apartment 5 | PASS |
| `tennis_bounce` | 9119984004 | PSE: Tennis Ball Bounces Int. Apartment 4 | PASS |
| `tennis_fire` | 9113050696 | PSE: Air Bolt Gun 2 | PASS |
| `tennis_fire` | 9113050770 | PSE: Air Bolt Gun 3 | PASS |
| `thwack` | 9116642648 | PSE: Metal Hatch 2 | PASS |
| `ting` | 9119744718 | PSE: Sword Draw Clang Unsheathing Two Sabers 30 | PASS |
| `tink` | 9125361455 | PSE: Anvil Hits Ringing Metal Clinks Blacksmith 1 | PASS |
| `tink` | 9125362690 | PSE: Anvil Hits Ringing Metal Clinks Some Muted 3 | PASS |
| `water_soak` | 9117946641 | PSE: Puddle Stomps Small Water Splashes 3 | PASS |
| `water_soak` | 9117947974 | PSE: Puddle Stomps Small Water Splashes 18 | PASS |
| `wave_cast` | 9120728815 | PSE: Whoosh Heavy Punches 1 | PASS |
| `wave_cast` | 9120729339 | PSE: Whoosh Heavy Punches 7 | PASS |
| `wave_fly` | 9119227910 | PSE: Slow Whoosh Beefy Airy Pass By 4 | PASS |
| `wave_fly` | 9119228137 | PSE: Slow Whoosh Beefy Airy Pass By 6 | PASS |
| `wave_hit` | 9113502506 | PSE: Body Hits 8 | PASS |
| `wave_wall` | 9114857473 | PSE: Ice Chunk Drop Onto Concrete Some Break 3 | PASS |
| `wave_wall` | 9114857058 | PSE: Ice Chunk Drop Onto Concrete Some Break 5 | PASS |
| `whirr` | 9117733988 | PSE: Polaroid Camera 2 | PASS |
| `whistle` | 9119198140 | PSE: Slide Whistle 4 | PASS |
| `whistle` | 9119197920 | PSE: Slide Whistle 3 | PASS |
| `whoops` | 9126283592 | PSE: Wood Swish Ruler Whoosh Fast Movement In Air | PASS |
| `zm_arc` | 9114277338 | PSE: Electric Zaps 4 | PASS |
| `zm_ballast` | 9118138365 | PSE: Relay Clicks 9 | PASS |
| `zm_board` | 91871213409913 | Freesound CC0: "Wood impact 2.wav" by deleted_user_2104797 (325274), 0.46-1.55 s | PASS |
| `zm_bomb` | 9114614830 | PSE: Glass Smashes 3 | PASS |
| `zm_bomb_fall` | 9120629728 | PSE: Web Whoosh Fast Heavy Swooshes 4 | PASS |
| `zm_bomb_fizz` | 9125805781 | PSE: Rising Whoosh Hissing Build Up Ascending Swo | PASS |
| `zm_bomb_wind` | 9114590010 | PSE: Glass Bottles Rattle 8 | PASS |
| `zm_bossroar` | 9116967076 | PSE: Monster Vocals 7 | PASS |
| `zm_bossroar` | 9116967078 | PSE: Monster Vocals 6 | PASS |
| `zm_buy` | 9113704271 | PSE: Candy Machine Coin Drops Insert Vending 7 | PASS |
| `zm_charge` | 9113535048 | PSE: Body Slam 2 | PASS |
| `zm_charge_wind` | 9113634952 | PSE: Bull Goblin Snorts 7 | PASS |
| `zm_claw` | 9117969717 | PSE: Punch Kit Beefy Hit 3 | PASS |
| `zm_claw` | 9117969878 | PSE: Punch Kit Beefy Hit 4 | PASS |
| `zm_claw` | 9117970193 | PSE: Punch Kit Beefy Hit 7 | PASS |
| `zm_crate` | 9120881116 | PSE: Wood Groan Creak Opening Wood Chest Coffin 6 | PASS |
| `zm_credit` | 9113849651 | PSE: Coin Throws 3 | PASS |
| `zm_door` | 115101696115437 | Freesound CC0: "Opening Old Garage Door" by deleted_user_7146007 (383828), 1.1-4.9 s | PASS |
| `zm_downed` | 9113470178 | PSE: Body Fall Heavy 3 | PASS |
| `zm_downed` | 9113480915 | PSE: Body Fall Thud 2 | PASS |
| `zm_flicker` | 107687250463666 | Freesound CC0: "fluorescent light flickering 1.wav" by TemperMode (484157), 2.86-4.30 s | PASS |
| `zm_flicker` | 133294831401437 | Freesound CC0: "fluorescent light flickering 1.wav" by TemperMode (484157), 0.62-1.40 s | PASS |
| `zm_gong` | 9125585534 | PSE: Gong Chinese Style Single Hits Various Versions | PASS |
| `zm_groan` | 9116966503 | PSE: Monster Vocals 1 | PASS |
| `zm_groan` | 9116968241 | PSE: Monster Vocals 10 | PASS |
| `zm_groan` | 9116966525 | PSE: Monster Vocals 2 | PASS |
| `zm_groan` | 9116966789 | PSE: Monster Vocals 3 | PASS |
| `zm_groan` | 9116967966 | PSE: Monster Vocals 6 | PASS |
| `zm_groan` | 9116967624 | PSE: Monster Vocals 3 | PASS |
| `zm_gunbuy` | 9113104176 | PSE: Ammo Magazine 1 | PASS |
| `zm_heart` | 105380785242792 | Freesound CC0: "Human Heartbeat (60 BPM)" by FenrirFangs (213181), 1.00-1.85 s | PASS |
| `zm_heli` | 104866422830095 | Freesound CC0: "helicopter hovering (close)" by thegreatbelow (548340), 2.0-58.0 s | PASS |
| `zm_limb` | 9113535217 | PSE: Body Slam Low End Thump 2 | PASS |
| `zm_planks` | 71149051809226 | Freesound CC0: "Planks Clattering" by Fission9 (478238), 0.06-1.70 s | PASS |
| `zm_power` | 9113808115 | PSE: Circuit Breaker 1 | PASS |
| `zm_relay` | 9113808115 | PSE: Circuit Breaker 1 | PASS |
| `zm_revive` | 81612895656573 | Freesound CC0: "Jacket/Cloth Rustle 9" by brandondelehoy (494797) | PASS |
| `zm_revpat` | 9113532998 | PSE: Body Pats Cloth Hits 4 | PASS |
| `zm_round` | 9125404320 | PSE: Boom Impact Deep Distant Thumping Hits Booming 1 | PASS |
| `zm_round` | 9125402735 | PSE: Boom Impact Deep Distant Thumping Hits Booming 2 | PASS |
| `zm_round` | 9125403433 | PSE: Boom Impact Deep Distant Thumping Hits Booming 3 | PASS |
| `zm_roundbell` | 9113804175 | PSE: Church Bell Single Hits Double At Head 2 | PASS |
| `zm_roundboss` | 9116892160 | PSE: Metal Tank Impact Deep Metallic Boom 1 | PASS |
| `zm_roundend` | 9114630316 | PSE: Gong Hit Resonant Trail 1 | PASS |
| `zm_shriek` | 9116965782 | PSE: Monster Vocals 11 | PASS |
| `zm_shriek` | 9116968466 | PSE: Monster Vocals 13 | PASS |
| `zm_shriek` | 9116965514 | PSE: Monster Vocals 8 | PASS |
| `zm_snarl` | 9116965959 | PSE: Monster Vocals 14 | PASS |
| `zm_snarl` | 9116966011 | PSE: Monster Vocals 15 | PASS |
| `zm_snarl` | 9116965140 | PSE: Monster Vocals 2 | PASS |
| `zm_snarl` | 9116965289 | PSE: Monster Vocals 5 | PASS |
| `zm_spark` | 9114277402 | PSE: Electric Zaps 6 | PASS |
| `zm_spark` | 9114277623 | PSE: Electric Zaps 8 | PASS |
| `zm_spit` | 9120628323 | PSE: Web Shoot Big Juicy Splat Impact 7 | PASS |
| `zm_spit_bubble` | 9125409816 | PSE: Bubbles Small Underwater Above Water Quality | PASS |
| `zm_spit_fizz` | 9119166424 | PSE: Sizzle Short And Explosive Sear 11 | PASS |
| `zm_spit_wind` | 9120005520 | PSE: Throat Gurgle 1 | PASS |
| `zm_step` | 82254078949851 | Freesound CC0: "Footstep Drag Indoors .wav" by abbahoot (221650), 0.6-8.6 s: drag 1 | PASS |
| `zm_step` | 82254078949851 | Freesound CC0: "Footstep Drag Indoors .wav" by abbahoot (221650), 0.6-8.6 s: drag 3 | PASS |
| `zm_step` | 82254078949851 | Freesound CC0: "Footstep Drag Indoors .wav" by abbahoot (221650), 0.6-8.6 s: drag 4 | PASS |
| `zm_step` | 82254078949851 | Freesound CC0: "Footstep Drag Indoors .wav" by abbahoot (221650), 0.6-8.6 s: drag 5 | PASS |
| `zm_swipe` | 9120728815 | PSE: Whoosh Heavy Punches 1 | PASS |
| `zm_swipe` | 9120728883 | PSE: Whoosh Heavy Punches 2 | PASS |
| `zm_term_hum` | 9114246115 | PSE: Electric Hum 15 | PASS |
| `zm_term_key` | 9118138365 | PSE: Relay Clicks 9 | PASS |
| `zm_term_off` | 9119717950 | PSE: Switch Clicks Metallic Dull Pops 7 | PASS |
| `zm_term_on` | 9119717523 | PSE: Switch Click On Or Off Toggle Button 2 | PASS |
| `zm_term_ready` | 9116224196 | PSE: Large Metal Triangle Single Ringing Hits 9 | PASS |
| `zm_term_sel` | 9113874782 | PSE: Computer Keyboard 1 | PASS |
| `zm_tick` | 9116466272 | PSE: Mantle Clock 2 | PASS |
| `zm_tubehum` | 9114246115 | PSE: Electric Hum 15 | PASS |
| `zm_wind` | 9114057104 | PSE: Desert Wind Whistley Light Gusts 1 | PASS |
| `zm_zdie` | 9116968247 | PSE: Monster Vocals 11 | PASS |
| `zm_zdie` | 9116966797 | PSE: Monster Vocals 4 | PASS |
| `zone_lobby` | 9119378289 | PSE: Soft Suck Explosion Med Whoosh 8 | PASS |
| `zone_lot` | 9120698415 | PSE: Whoosh By Howling Wind Light Rumbling 12 | PASS |
| `zone_playground` | 123953342057278 | Freesound CC0: "light slow swoosh.mp3" by Mikes-MultiMedia (349698) | PASS |
| `zone_training` | 9114887944 | PSE: Jet Boots Pneumatic Air Hisses 1 | PASS |
| `zone_vip` | 83005532415755 | Freesound CC0: "singing bowl strike sound" by inoshirodesign (271370) | PASS |

</details>

---

# Code-sound sweep, and the Overdrive Rig (19 Nov 2026, place version 1045)

The owner: "update any code sfx for non-code ones". The sweep:
- **The code:** every `.luau` in `roblox/src` and `roblox/studio-tools` was searched for Sound creation, audio effects, tweened `PlaybackSpeed`, oscillator or synth words, and `Sfx.play` calls with a pitch.
- **The place:** every Sound, AudioPlayer and sound-id attribute was scanned (266,197 instances, 408 ids), and each id not in `store.json` was named through `GetProductInfo`.

Roblox can't synthesize audio, so a "code sound" here means one of three things: a clip rendered by our old tools (`render_sfx.mjs`, the v1/v2 sets), a recording pitched to fake a different sound, or a name the code plays that had no Sound (silence, or a pitch-trick fallback).

| where | what it was | now |
| --- | --- | --- |
| every library Sound and the training lot's door / timer Sounds | the old code-rendered takes kept as `SoundIdV1` / `SoundIdV2` backup attributes (500 attributes, 150 uploads of ours). Nothing played them | removed; `store_sounds.mjs` no longer writes backups |
| boxing ring bell (`MiniBoxUI`, start/end/round) | the VIP shop-door bell pitched down to 0.55 to pass as a ring bell | `box_bell`: 9113804421 Church Bell Soft Clanking Hits 1, natural pitch. The library has no boxing bell; this is a real bell |
| chess / checkers piece (`MiniBoardUI`) | `mini_piece` missing, so the gavel played at pitch 1.7 and volume 0.2 | `mini_piece`: 9125575925 Gavel Movement Set Down Drop Light Wood Bounce, a wooden piece set down |
| arm-wrestling slam (`MiniArmUI`) | `mini_slam` missing, so a gavel and a body thud were layered | `mini_slam`: 9114459038 / 9114460468 Fist Pounds Table Wooden Impacts 3 / 11 |
| knife / spoon stab hit (`Arsenal`, `crunch`) | missing: silent | `crunch`: 9113958797 Crack Egg Crunchy 4 |
| water splash (`Fx.splash`) | missing: silent | `splash`: 9125702439 Mud Puddle Splash Shallow Water Impacts Hits |
| the falling duck in the duck mode (`ModeHud`, `whistle`) | missing: silent | `whistle`: 9119198140 / 9119197920 Slide Whistle 4 / 3, both measured falling in pitch (spectrum track) |
| BURST! callout (`Arsenal`) | the katana's draw ring played twice at pitch 1.3 then 1.6: a two-note tune made by pitching one clip | `burst_ding`: 9125485591 Desk Bell Counter Service Single Ringing Ding is in. The two-line swap in Arsenal waits until the two sessions changing Arsenal now have landed |

Checked and kept:
- The fountain trickle (Freesound 676173, CC0) is a recording.
- The Gut's subway train (store audio 5870203641) is a store recording. Desert v2's sandstorm wind: the store "Howling Wind" (81404060588532, a DistroKid upload with no source given) went on 11 Dec 2026 under the owner's no-AI-SFX rule. It became Freesound CC0 "Polar Wind" (75933475633293), which turned out to be made from white noise; since the same day's sound audit (above) it is Pro Sound Effects "Desert Wind Whistley Light Gusts 1" (9114057104).
- The other runtime Sounds are Pro Sound Effects: the egg toy top, the portal hum, HR Guy's hiss and drone, the speed-lines wind.
- These are recordings with a pitch step, not made sounds: the gun-handling clicks at 0.8–1.5, the CHAIN ding rising with the multiplier, the long-jump ding by distance, and jitter.
- The rendered `.ogg` / `.wav` files in `roblox/assets/sounds/` and the tools that made them stay in git as history. Nothing in the place uses them.

The Overdrive Rig gadget (weapons-port), all Pro Sound Effects:

| name | take(s): id, title, cut (s) | Volume |
| --- | --- | --- |
| `rig_on` | 9114583506 Giant Servo Motor Powering Up 1, 0.25–1.0 | 0.37 |
| `rig_off` | 9125925568 Servo Shut Off Giant Machine Mechanical Quick, 1.3–2.3 (the shut-off) | 0.41 |
| `rig_break` | 9118201103 Robot Debris Metal Parts Target Drone 1, 0–1.3 | 0.29 |
| `rig_charge` | 9114246115 Electric Hum 15, 0.6–2.8 (steady to the dB), **Looped**, carries 6–120 | 0.16 |
| `rig_punch` | 9120006280 / 9120009348 Thruster Blast 1 / 6 | 0.82 |
| `rig_punch_hit` | 9116673944 Metal Impact Heavy Clunking Hits Scraping 4, 0–0.85 | 0.21 |
| `rig_missile` | 9120009750 Thruster Blast 13, 0.08–1.2 | 0.37 |
| `rig_missile_boom` | 9119236749 / 9119236757 Small Explosion 1 / 2 | 1.74 |
| `rig_denied` | 9119717950 / 9119717971 Switch Clicks Metallic Dull Pops 7 / 9 | 2.07 |

Checked in Edit only: all 16 new clips load, and the MiniBoxUI swap compiles and matches git. Not heard in Play.

---

# Weapons batch E: Card Deck, Shopping Cart Cannon, Lasso (18 Nov 2026, place version 873)

Asked for by the weapons-port session. All 14 are Pro Sound Effects recordings, with no voices or crowds. The three loops
are Looped with their own roll-off (`loop`, `roll`).

| name | for | take(s): id, title, cut (s) | Volume |
| --- | --- | --- | --- |
| `card_throw` | a card flicked | 9114035710 Deck Of Cards 9, 0–0.3; 9114035590 Deck Of Cards 6, 0.38–0.62 | 3 (the cap) |
| `card_deal` | a new hand | 9114035348 Deck Of Cards 2, 0–1.2 (a run of riffles) | 2.07 |
| `card_heal` | the heal | 9119447936 Sparkle Bell Tree Wind Chimes 1, 0.2–2.2 (a real bell tree, rings out) | 1.84 |
| `card_blast` | a punchy thump | 9116490163 / 9116489362 Meaty Thud 4 / 6 | 1.23 |
| `card_dash` | a quick whoosh | 9120704978 / 9120704709 Whooshes Fast Wipes Quick Airy Slices 3 / 2, 0–0.32 | 1.3 |
| `card_tp` | the ace teleport | 9117830355 Pop Airy 32, 0–0.15 | 0.82 |
| `gun_cart` | the launch thump | 9113535176 Body Slam Low End Thump 1, 0–0.6 | 0.52 |
| `cart_roll` | the cart rolling, **Looped** | 9119096399 Shopping Cart Roll By 2, 1.2–3.6 (its steady middle) | 1.64 |
| `cart_hit` | the cart into a body | 9119088927 / 9119089217 Shopping Cart 2 / 5, 0.22–0.9 / 0.22–0.85 | 0.58 |
| `lasso_spin` | the rope whirling, **Looped** | 9118723476 Rope Zuzz Twirl Flap 1, 4.0–6.8 (its steady part) | 0.26 |
| `lasso_throw` | the throw | 9125419776 Cable Swish Telephone Wires Whip Thick Spinning, 0.38–0.85; 9113611449 Buggy Whip Light Crack Swish 6, 0–0.38 | 1.04 |
| `lasso_catch` | the rope snapping tight | 9113463271 Block Tackle Rope Pulls Movement 2, 0.03–0.52 | 0.46 |
| `rope_creak` | while someone hangs, **Looped** | 9118714213 Rope Creaks Handling Various Creaks 2, 0.5–4.7 (sparse creaks) | 5.5 (set) |
| `lasso_slam` | a body into a wall or floor | 9113518403 / 9113518407 Body Hit Wall 1 / 2 | 0.35 |

Every cut was measured in Studio. `card_heal` runs 2 s so the bell tree rings out. `lasso_catch` uses one take: the
other cuts were still sliding. They follow WEAPONS once they're on WEAPON_NAMES (`gun_cart` already does). Not heard in
Play.

---

# Weapons batch D: bowling launcher, bow, slipper, scales, TV remote, Lefty & Righty (18 Nov 2026, place version 864)

Asked for by the weapons-port session. All 22 are Pro Sound Effects recordings, with no voices or crowds. Loops have
`loop` and `roll` in `store.json` (Looped, their own InverseTapered roll-off).

| name | for | take(s): id, title, cut (s) | Volume |
| --- | --- | --- | --- |
| `gun_bowling` | the launch thump | 9116476627 Massive Footstep Impact 1, 0–0.8 | 0.52 |
| `bowl_roll` | the ball rolling, **Looped** | 9116620884 Metal Drum 50 Gallon Rolling On Blacktop 1, 0.3–2.3 | 0.58 |
| `bowl_hit` | the ball into a body | 9113535217 Body Slam Low End Thump 2, 0–0.35 | 0.92 |
| `bowl_strike` | 3+ people hit | 9113559265 Bowling Ping 1, 0.08–1.6: a clatter of hits. Its quiet tail sits at −73 to −99 dB: no alley or crowd bed | 0.29 |
| `bow_draw` | the string drawn | 9125405163 Bow Stretches Wood Creaking, 0–0.68 | 0.58 |
| `gun_bow` | the release | 9114001369 Crossbow Fire 12, 0–0.4 | 1.3 |
| `arrow_hit` | into a body | 9113999366 / 9113999645 Crossbow Bolts Impact 30 / 38, 0–0.3 | 0.92 |
| `arrow_wall` | into wood or stone | 9113161857 / 9113161406 Arrow In And Hit 19 / 13, the hit only (0.55–1.05 / 0.6–1.15) | 0.23 |
| `flame_burn` | the flame tip, **Looped** | 9114438917 Fire Sheet 3, 1.0–2.6 | 0.21 |
| `gas_hiss` | the gas tip, **Looped** | 9113045715 Aerosol Spray Can 4, 0.2–2.0 (steady within 2 dB) | 0.33 |
| `sleep_hit` | the sleep tip's hit | 9113532998 Body Pats Cloth Hits 4, 0–0.3 | 1.3 |
| `slipper_throw` | the throw | 9120972323 / 9120972724 Wood Whoosh Slicing Air Quick Swings 3 / 5, ~0.2 s | 3 (the cap) |
| `slipper_hit` | the soft sole's slap | 9120003720 Thigh Slap 2, 0–0.3 | 0.92 |
| `slipper_catch` | catching it | 9113819689 Cloth Flap 12, 0–0.3 | 0.73 |
| `scales_swing` | the swing | 9120728883 / 9120729007 Whoosh Heavy Punches 2 / 3 | 0.62 |
| `scales_hit` | a heavy brass clang | 9116518524 Metal Bangs 2, 0.18–1.0 (a clang that rings off) | 0.65 |
| `gavel_strike` | the pillar's gavel bang | 9114559395 / 9114559389 Gavel Hits Big Impacts Reverberant 3 / 5 | 0.87 |
| `gavel_charge` | the 1 s build before it lands | 9120768499 Wind Suck Backwards Swooshing Build Up 1, 4.4–5.45: the end of a rising swell | 0.92 |
| `remote_click` | a button click | 9118149753 / 9118150100 Remote Control Button 1 / 2, 0–0.15 | 6 (set) |
| `remote_pause` | the freeze | 9118090423 Record Scratch Variety Pack 4, 0.28–0.62: cut mid-scratch, so it stops dead | 0.26 |
| `remote_rewind` | the rewind whir | 9126093771 Tape Machine Flutter Moviola Spinning Rotation, 1.3–2.1 | 0.46 |
| `gun_akimbo` | one Lefty & Righty shot | 9113029162 / 9113029223 9 Mm Gun Firing 3 / 4, 0.18–0.22 s (short and dry; `gun_smg` uses takes 1/2/5) | 2.07 |

Stand-ins:
- The library has no bowling-ball roll; a rolling 50-gallon drum is the nearest.
- `remote_pause` is a record scratch, not a tape stop.
- Every cut was measured in Studio.
- They follow WEAPONS once the weapons session adds them to WEAPON_NAMES (`gun_*` already do).
- Not heard in Play.

---

# The legendary gadget skins' sound layers (18 Nov 2026, place version 834)

Main asked for these, per `special-skins-standard`, from the rows in `special-skins-trails-sfx.md`. Each layer plays
on top of the gadget's own sound, quieter than it. `SkinSounds.skin[id].item` maps an event to a Sound, and
`Sfx.skinItem(owner, gid, ev, at?)` plays it once `GunSkins.skinFor(owner, gid)` names the skin. The utility session
calls it in `Utility.client` at the throw (yours on G or the cooked release, others' when the gadget appears in
flight), the frag blast, the smoke cloud's start, the duck sticking and the medkit lid opening. The names are
`skin_<skin>_<event>`, so all seven follow the WEAPONS slider.

| skin | event | take(s): Pro Sound Effects id, title, cut (s) | Volume |
| --- | --- | --- | --- |
| Paper Lantern `frag_lantern` | throw | 9117202183 Paper Bag Movement Opening Bag Movement 6, 0.4–1.08: a paper rustle | 0.65 |
| | blast | 9114447104 Fireworks Fast 2, 0.18–0.8; 9114447096 Fireworks Fast 1, 0.25–0.95: firecracker crackle under the boom | 0.28 |
| Bento Box `medkit_bento` | open | 9120873789 Wooden Chest Open Close Cedar Box 9, 0.5–1.15: the lid lifting, then a soft wooden knock | 1.04 |
| Incense Burner `smoke_censer` | throw | 9125597331 Hand Bell Small Cast Iron Buddhist Temple Bell, 0.88–1.65: one strike of a small temple bell | 0.41 |
| | cloud | 9125740669 Pipe Ring Offs Soft Ringing Clinking Impacts, 0.18–1.2: a soft ring as the cloud starts | 3.7 (set) |
| Origami Duck `duck_origami` | throw | 9118835414 Scrapbook Open And Turn Pages 2, 0.72–1.1: a crisp page flap | 0.92 |
| | land | 9125723704 Paper Packet Handling Unfolding Crumpled Sheet, 0–0.62: a paper crinkle | 4.6 (set) |

Notes:
- The fireworks cuts stop inside the crackle. The frag's boom covers the end.
- The bell and the soft ring run 0.8–1.0 s, a little over the sheet's 0.6 s, so they can ring out. They're quiet by then.
- The library has no singing bowl. The cloud's ring is a soft pipe ring-off.

Checked in Play (v834, solo): a test copy of Sfx with a stand-in skin lookup played all seven layers on their events,
on you with no position and in the world with one, all in the Weapons group. An unskinned gadget and an unknown event
played nothing. Not checked with the utility session's real calls: they land in its next push.

---

# The Scythe's rifle form (18 Nov 2026, place version 816)

Asked for by the weapons-port session (the owner: the Scythe is also a sniper). Pro Sound Effects.

| name | for | take(s): id, title, cut (s) | Volume | notes |
| --- | --- | --- | --- | --- |
| `gun_scythe` | the rifle form's shot | 9114720370 Gun Live Ammunition 302, 0.05–1.3; 9114724063 Gun Live Ammunition 4, 1.65–2.9 | 1.16 | a heavy 0.4 s boom with its tail cut at about 1.2 s, drier than `gun_sniper`'s 2.6 s roll. Named `gun_` (asked for as `scythe_shot`) so other players' shots get the gunfire treatment and the WEAPONS slider |
| `scythe_form` | the form switch, 0.5 s | 9119197267 Slide Lock 1, 0–0.5 | 1.84 | a short metal slide, then a hard lock clack 0.25 s in |

Checked in Edit: both load and both cuts were measured. Not heard in Play.

---

# The Scythe (18 Nov 2026, place version 805)

Asked for by the weapons-port session (the owner wants the Scythe as a loadout melee). Pro Sound Effects, no flesh.

| name | for | take(s): id, title, cut (s) | Volume | notes |
| --- | --- | --- | --- | --- |
| `scythe_swing` | the wide swing | 9119751240 / 9119752176 Sword Whip 302 / 702, 0.33–1.0 / 0.33–1.05 | 1.04 | builds over about 0.25 s and falls, slower than the katana's `swing`. A pitch of 0.9 in `Sfx.play` makes it heavier still |
| `scythe_hit` | a heavy blade hit | 9119746592 Sword Hit 2, 0–0.5; 9119746751 Sword Hit 4, 0–0.6 | 0.33 | a hard hit with a ringing tail, no flesh |
| `scythe_dash` | the 0.22 s dash | 9126229255 / 9126229490 Whoosh By Fast Airy Swooshing Whipping Thuds, 0.05–0.32 / 0.13–0.45 | 0.17 | a fast air burst |

All three follow EFFECTS until they're added to WEAPON_NAMES. Checked in Edit: every clip loads. Not heard in Play.

---

# Weapons batch C: the projectile weapons (18 Nov 2026, place version 792)

Asked for by the weapons-port session. All are Pro Sound Effects recordings, stylised, and none is gory: the
"blood" sounds are a web-shoot launch, body thuds, a drain gurgle and a boomy splash.

| name | for | take(s): id, title, cut (s) | Volume | notes |
| --- | --- | --- | --- | --- |
| `chicken_fire` | the launcher thunk | 9114659666 Grenade Launcher 2, 0–0.22 | 0.92 | the blast is the existing `boom` |
| `chicken_squeak` | the rubber chicken's squeak, to play with `chicken_fire` | 9125994570 Squeeze Toy Squeaky Rubber With Noisemaker, 0–0.2 | 0.37 | added beside the thunk: a Sound plays one take, so one name can't hold both |
| `banana_fire` | a soft pneumatic pop | 9117841338 Pop Airy 1, 0–0.2 | 1.04 | |
| `tennis_fire` | the ball-machine thump | 9113050696 / 9113050770 Air Bolt Gun 2 / 3, 0–0.45 | 0.41 | |
| `tennis_bounce` | one bounce (pitched up per bounce by the caller) | 9119984265 / 9119984230 / 9119984004 Tennis Ball Bounces Int. Apartment 6 / 5 / 4, single bounces (0.15–0.2 s) | 2.7 | no jitter, so the caller's pitch steps stay clean |
| `snow_throw` | a light throw whoosh | 9120972444 Wood Whoosh Slicing Air Quick Swings 1, 0–0.2 | 2.32 | |
| `blood_fire` | a quick wet flick | 9120629100 / 9120629317 Web Shoot Short Juicy Launch 1 / 3, 0–0.5 | 0.69 | |
| `blood_stick` | a dull thud | 9113489280 Body Hit 6, 0–0.3; 9113514756 Body Hit Sloshy 11, 0–0.35 | 1.38 | |
| `blood_erupt` | the build before the pop | 9125498766 Drain Bubbling Liquid Gurgle Emptying Drain, 0.18–0.78 | 1.04 | a bubbling gurgle, 0.6 s: it crackles but doesn't rise in pitch |
| `blood_boom` | a muffled pop | 9119481494 Splash Slightly Boomy 1, 0–0.6 | 5.5 (set) | a quiet recording, so the Volume is set by hand |

All ten follow EFFECTS until they're added to WEAPON_NAMES. Checked in Edit: every clip loads, every cut measured.
Not heard in Play.

---

# Weapons batch B: taser, leaf blower, fire breath, laser (18 Nov 2026, place version 783)

Asked for by the weapons-port session. All are Pro Sound Effects recordings. A `roll` now also sets the Sound's own
InverseTapered roll-off (`store_sounds.mjs`), so a loop that its caller clones onto an Attachment fades with distance
like Sfx's copies do. `minigun_spin` got one too (10–260 studs).

| name | for | take(s): id, title, cut (s) | Volume | notes |
| --- | --- | --- | --- | --- |
| `taser_fire` | the darts popping out | 9113622104 Bulb Air Air Suction And Release 31, 0–0.13 | 0.58 | a dry compressed-air pop. The library has no taser cartridge; the buzz comes from `taser_buzz` |
| `taser_buzz` | a hit, 0.5 s | 9114277402 / 9114277623 Electric Zaps 6 / 8, 0.08–0.6 | 0.82 | |
| `taser_arc` | one chain link | 9114277338 Electric Zaps 4, 0.08–0.37 | 0.65 | 6% pitch jitter so a chain doesn't repeat |
| `blower_loop` | the leaf blower held, **Looped** | 9114743130 Hair Dryer 3, 1.0–5.0 | 0.65 | steady within 1 dB. The library has no leaf blower; a hair dryer is the nearest motor + air. Carries 8–200 |
| `breath_loop` | the fire breath, **Looped** | 9114429860 Fire Burst 9, 1.0–5.0 | 0.33 | a steady roar; 3.6 s of breath stays inside one pass. Carries 8–220 |
| `laser_fire` | the beam zap | 9116236630 Laser Cannon 1702, 0.33–0.95; 9116235979 Laser Cannon 1406, 0.38–0.95 | 0.58 | |
| `laser_whine` | the charge | 9125981170 Spaceship Pre Blast Electric Charge Up Glass, 0.33–1.36 | 0.65 | a one-shot 1 s rise, **not** Looped: a rising pitch jumps back down at a loop seam. Carries 8–200 |

Volume groups: none of these is `gun_`, so all seven follow EFFECTS until they're added to SettingsApply's
WEAPON_NAMES. Checked in Edit: every clip loads, every cut measured. Not heard in Play.

---

# Weapons batch A: minigun, water gun, nail gun, bread, slap (18 Nov 2026, place version 771)

Asked for by the weapons-port session. All are Pro Sound Effects recordings, levelled from `store.json` like the
others. Two new `store.json` fields, handled by `store_sounds.mjs`: `loop` (the Sound is Looped, over its region) and
`roll` ([RollMin, RollMax] attributes: how far Sfx lets a copy out in the world carry).

| name | for | take(s): id, title, cut (s) | Volume | notes |
| --- | --- | --- | --- | --- |
| `gun_minigun` | one shot at 25/s | 9116922304 / 9116922596 / 9116922611 Minigun Metallic Reflections 1 / 2 / 3, 80 ms slices (0.3, 0.5, 0.7 s in) | 1.04 | slices of a real burst: at 25/s two overlap and run together into the burst. Levelled on the burst's L −24, not the slice's |
| `minigun_spinup` | 0.6 s | 9116980359 Motor Whine Electric Whirring Buzzing 11, 0.05–0.65 (the motor starting) | 0.12 | the same motor as the loop and the spindown, so they join |
| `minigun_spin` | the barrels spinning | same recording, 0.8–2.8, **Looped** | 0.12 | steady part of the whine. Play it by cloning the library Sound: `Sfx.play`'s copy is destroyed after 6 s |
| `minigun_spindown` | 0.9 s | same recording, 3.0–3.9 (the motor stopping) | 0.12 | |
| `gun_water` | one squirt at 9/s | 9119518756 / 9119519807 / 9119519818 Spray Bottle 1 / 2 / 4, ~0.15 s each | 1.3 | carries 8–200 studs (`roll`) |
| `water_stream` | the Water Pistol's stream since 17 Dec 2026 (`gun_water` is no longer played) | 9120591870 Water Spray Metal 3 (a garden hose, waving about), **Looped** | 0.5 (set) | cloned by `Fx.waterStream`: 2D for you, from the nozzle for others, 8–160 |
| `water_soak` | the soaked person | 9117946641 / 9117947974 Puddle Stomps Small Water Splashes 3 / 18, whole | 6 (set) | quiet recordings, so Volume set by hand; carries 6–120 |
| `gun_nailgun` | one shot at 11/s | 9117052716 / 9117051336 / 9117052397 Nail Gun Pneumatic Air Bursts 4 / 7 / 1, one burst each (~0.12 s) | 0.96 | |
| `nail_wall` | a nail into the wall, quiet | 9119579178 Staple Gun 1, 0.13–0.4 | 0.23 | carries 6–150 |
| `nail_pinned` | 4–5 nails into a pinned person | 9117053526 Nail Gun Single And Rapid Fire Nails 1, 0.02–0.6 | 0.26 | |
| `bread_bonk` | a big loaf hitting someone | 9113497639 Body Hit Ham Hits 12 and 9113487557 Body Hit 7, 0–0.3 | 1.95 | soft heavy thuds, nothing squeaky. The two takes sit 5 dB apart (L −31 / −26) |
| `slap_hit` | a big flat slap | 9114771792 / 9114772106 Hand Slap Claps 3 / 10, 0–0.25 | 1.84 | |
| `slap_whoosh` | the slap's swing | 9120972321 Wood Whoosh Slicing Air Quick Swings 4, 0.02–0.3 | 1.3 | |
| `draw_minigun` | the heavy draw | 9116357621 Machine Gun Bolt 4, 0–0.7 (bolt back and home) | 0.52 | |
| `reload_minigun` | the 3.5 s reload | 9113103014 Ammo Box Movement 2, 0.1–3.0 | 3 (the cap) | an ammo can handled, opened and shut, over 2.9 s |

Volume groups (SettingsApply `kind`): all 14 follow WEAPONS: `gun_*` and `draw_minigun` by name, the rest through
WEAPON_NAMES (settings commit c08a323). Checked in Edit: every clip loads, every cut measured. Not heard in Play. The spin loop's
seam (2.8 → 0.8 s) wasn't checked by ear.

---

# Grenade cooking and the katana's new moves: eight new sounds (18 Nov 2026, place version 749)

Asked for by the utility session (the owner: "allow us to cook grenades pls") and the katana session (endless
parry, a crit return on a timed swing, a charged slash wave). All are Pro Sound Effects recordings, cut and levelled
by `store_sounds.mjs only=...` from `store.json`; L is the analyzer loudness of the cut.

| name | plays | take(s): Pro Sound Effects id, title, cut (s) | L | Volume |
| --- | --- | --- | --- | --- |
| `pin` | on you as you start cooking a frag or smoke (G) | 9114659833 Grenade Pull Pin 2, whole (0.33 s) | −40 | 3 (the cap) |
| `fuse_tick` | on you, 4 times in a cooked grenade's last second | 9114071134 Dial Switch Twisting Sharp Ticking 79, 0.13–0.23; 9114068074 … Ticking 26, 0.18–0.28 | −42 / −44 | 2.6 |
| `crit_return` | the katana batting a bullet back on a timed swing | 9119028721 Sever Metal Hit 2, 0–0.6; 9119746759 Sword Hit 3, 0–0.4 | −12 / −15 | 0.55 (1.5 dB over `parry_perfect`) |
| `wave_cast` | the charged slash wave leaving the blade | 9120728815 Whoosh Heavy Punches 1 and 9120729339 … 7, both 0.03–0.6 | −19 | 0.65 |
| `wave_fly` | the wave in flight, positional | 9119227910 Slow Whoosh Beefy Airy Pass By 4, 0–0.85; 9119228137 … 6, 0–0.8 | −27 | 0.73 |
| `wave_hit` | the wave hitting a body | 9113502506 Body Hits 8, 0–0.45 | −25 | 1.16 |
| `wave_wall` | the wave breaking on a wall: impact + short ice crackle | 9114857473 Ice Chunk Drop Onto Concrete Some Break 3, 0.38–1.1; 9114857058 … 5, 0.33–1.03 | −18 / −19 | 0.55 |
| `edge_full` | the katana meter full, on you only | 9119076918 Shing Ringy 4, 0.03–0.6 | −16 | 0.18 |

Pitch jitter 3% on all but `pin` and `edge_full`. Every cut was measured in Studio: each ends 35 dB or more below
its peak, except `wave_wall`'s first take, which stops 21 dB down inside its crackle. `Sword Stab 1` was dropped from
`wave_hit`: its second sound runs past the cut. Volume groups (SettingsApply `kind`): `pin` and `fuse_tick` follow EFFECTS. The katana session put its six in
WEAPON_NAMES, so they follow WEAPONS with `parry`. Checked in Edit (each clip loads), not heard in Play.

---

# Gunfire where it happens (17 Nov 2026, place version 737)

The owner, from the live preview: "gun fire audio should be proportional to where players are". `Sfx.luau` now
places every sound that has a position in the world the same way:

- **Where:** someone else's shot plays as a 3D sound at their muzzle. That's the gun's `Muzzle` (or `TP.muzzle`, where
  you see their gun) at the moment their `Shot` event reaches you; the server sends it to everyone but the shooter, so
  it's always their position, never yours. Their swings, gadget throws, blasts and (new) reloads play where they
  happen too. Your own shots stay close and on you, as before.
- **How loud by distance:** `RollOffMode` InverseTapered for every world copy. RollOffMin / Max by name in `ROLL_EXACT`
  / `ROLL_PREFIX` (a Sound's `RollMin` / `RollMax` attributes still win):

  | sounds | Min | Max | so |
  | --- | --- | --- | --- |
  | `gun_*` (shots) | 12 | 520 | full inside 12 studs, −10 dB at 40, −21 dB at 120, −29 dB at 300 (with the far take), gone past 520 |
  | `boom` / `blow` / `hole` (blasts) | 24 / 16 / 18 | 1100 / 650 / 750 | carry further than a shot |
  | `skin_*` (skin layers) | 8 | 220 | a decoration: fades before the shot does |
  | `swing`, `ting`, `bonk`, `tink`, `thwack` (melee) | 6 | 150–170 | |
  | `click`, `reload`, `empty` (handling) | 4 | 60–90 | a reload is heard a few strides off |
  | everything else | 15 | 600 | (footsteps keep their own `RollMax` 110) |
- **Far away sounds far:** gunshots and blasts get a far take. From 60 to 90 studs (`NEAR_END`, `FAR_FULL`) the close
  take crossfades (equal power) into a copy that's thin and dull (EQ Low −8, Mid 0, High −20 dB, ×0.9). Both arrive
  late by the distance over the speed of sound (1,225 studs/s, so 0.1 s at 120 studs; at most 0.4 s).
- **Walls:** one ray per sound from your camera (the listener) to the sound. Players' bodies and non-colliding parts
  don't count. If something solid is in the way, the sound dips: Mid −5, High −12 dB and ×0.6.
- **Others' reloads:** `ThirdPerson` replays another player's reload from the reload flag on their rig. Now it also
  plays the mag out (`click`, lower) as it starts and the mag in (`reload`) 60% through, at their gun.
- **Recorded distance takes slot in by name.** This is for a library like BOOM's Tactical Guns, recorded 0–100 m.
  Add Sounds named `<sound>@<studs>` next to `<sound>` (1 m = 3.57 studs: 25 m = `gun_ar@89`, 50 m = `gun_ar@179`,
  100 m = `gun_ar@357`). Sfx finds them by name (no code change) and then, for that gun, drops the made-up far take.
  A shot crossfades between the two recordings either side of its distance (the plain one counts as 0 studs), and
  the roll-off, delay and wall still apply. `store_sounds.mjs` levels an `@` take like its close take unless
  `store.json` gives it its own target.

Checks (v737, one solo Play). A test platform at y 2000 held stand-ins (a Head only) at 10, 40, 75, 120 and 300
studs straight ahead, one 40 studs to the left and one 40 to the right. The real `Shot` event was sent to the
client from each (`w = "ar"`), with the camera (the listener) pinned at the ear point looking at them. A log on the
client read every world Sound as it started: its distance, the engine's gain (InverseTapered), Volume, EQ, wall,
delay, and where it sat in camera space.

| shot from | layer | level | vs 10 studs | EQ (low/mid/high) | late | side |
| --- | --- | --- | --- | --- | --- | --- |
| 10 studs ahead | near | 0.520 | 0 dB | none | 0.008 s | centre |
| 40 ahead | near | 0.156 | −10.4 dB | none | 0.033 s | centre |
| 75 ahead | near + far, half each | 0.059 + 0.053 | −16.3 dB | far copy −8/0/−20 | 0.061 s | centre |
| 120 ahead | far | 0.047 | −20.9 dB | −8/0/−20 | 0.098 s | centre |
| 300 ahead | far | 0.019 | −28.9 dB | −8/0/−20 | 0.245 s | centre |
| 40 to the left | near | 0.156 | −10.4 dB | none | 0.033 s | LEFT, −90° |
| 40 to the right | near | 0.156 | −10.4 dB | none | 0.033 s | RIGHT, +90° |
| 40 behind a wall | near | 0.094 | −14.8 dB (−4.4 for the wall) | 0/−5/−12 | 0.033 s | centre |
| 120 behind a wall | far | 0.028 | −25.3 dB (−4.4 for the wall) | −8/−5/−32 | 0.098 s | centre |

Each sound sat exactly at its shooter's head, the muzzle stand-in, in camera space: (0,0,−40) ahead, (−40,0,0)
left, (40,0,0) right. Roblox pans a 3D Sound by where it sits from the camera, so the left and right shots come
out of the left and right ear. For someone else's reload, a copy of the player tagged `TPRig` stood 6 studs off
with the reload flag raised. The test heard `click` at 7 studs (gain 0.57) as the reload started, then `reload` at
6 studs 1.0 s later, both from the right where that copy stood. Your own shots take the unchanged path, no position,
in SoundService: not re-tested this run. No new errors in the output.

---

# No crowd sound anywhere; grapple charge sounds (17 Nov 2026, place version 665)

The owner: "why is the crowd sfx still there i want it gone completely". The crowd was the hub's area sting,
`zone_hub` (Freesound "Murmur.wav" by stewadosan, 466767), which played on arriving in the hub from anywhere.
- `ZoneSounds.client` plays nothing on arriving in the hub, from anywhere: training, the playground, the lot, the VIP
  room or after a match. No other sound replaces it.
- The Sound `zone_hub` is deleted from `JankfireSounds`, its row is out of `store.json` (so `store_sounds.mjs` can't bring
  it back), and its cut `recorded/zone_hub.wav` is deleted. The credit line stays, marked unused.
- The audit: every Sound saved in the place was listed (144: 139 in `JankfireSounds`, 5 on the back lot's timer
  panel), with every asset's title, plus every script that makes a Sound at runtime (only `SpeedLines`' wind loop,
  PSE 9113286782). No other crowd, murmur, chatter, cheer or voice sound. There is no hub ambience loop.
- One more, to be safe: `slide` was "Baseball Runner Slide On Dirt Into Home Plate" (PSE), whose recording has a steady
  background bed about 20 dB under the slide. It could have been a ballpark crowd. Now it's "Slide On Wood 1 (SFX)"
  [0.05–0.85 s], a clean studio take that falls to silence after the scrape.

Two quiet sounds for the ranked grapple limit (2 charges, one back every 6 s; `HookChargesUI`, the
play-party-ranked session's), both on your screen only:

| Sound | when | recording |
| --- | --- | --- |
| `hook_empty` | you press grapple with no charge left | PSE: Wood Hit Giant Wood Beam Dull Thuds Knocks 1 (SFX) [0.02–0.4 s]: one dull knock |
| `hook_ready` | a charge comes back | PSE: Metal Ratchet Small Ratchet Clicks 13 (SFX) [0.08–0.32 s]: four quick ratchet ticks |

Levels: targets −31 and −32 (quieter than the dry-fire click), slide −29 as before.

Checks: one Play test (17:30 UTC, place version 665), logging every sound that started except footsteps. Through the hub's real door to training (`RotundaToTraining`): `zone_training`. Back to the hub: nothing. To the playground: `zone_playground`. Back to the hub: nothing. As a session-only VIP, to the VIP door, into the room and back out: only `door_vip_slide`, `door_vip_bell` and the closing slide. `zone_hub` no longer exists in the library. `slide`, `hook_empty` and `hook_ready` all load. The grapple sounds weren't triggered here: the play-party-ranked session hears them in its ranked test.

---

# VIP door, jump pads, the RANKED flame (17 Nov 2026, place version 654)

Four recordings, each asked for by the owner:

| Sound | what | where it's played | recording |
| --- | --- | --- | --- |
| `door_vip_slide` | the VIP door's leaves sliding open (and, softer and a little lower, shut) | `HubVip.client`, at the door, VIPs only | PSE: Sliding Glass Door 1 (SFX) [0.05–1.0 s] |
| `door_vip_bell` | a counter bell, once the leaves are fully open | `HubVip.client`, at the door | PSE: Desk Bell Counter Service Single Ringing Din (SFX) [0.17–1.4 s] |
| `pad_launch` | a jump pad throwing a body | `Steps.client`: yours on you, anyone else's at the pad, quieter | PSE: Air Bolt Gun 4 (SFX) [0–0.5 s], pitch ±4% |
| `ranked_fire` | the RANKED switch's flames lighting | `PlayUI` (`setFire`), on your screen | Freesound: "Fire Trap" by qubodup (739487), CC0 |

**VIP door.** The owner: "the door to the vip can you make a sliding door sound with the bell happening before it
opens? make it to it cant be spammed!", then "when the vip doors open after they open ding, I think thats a good spot".
Each door is one state (closed, opening, open, closing). It opens within 10 studs and closes only past 14, so walking
along the edge can't flap it. It stays open at least 2 s. It dings once per opening, and never twice within 5 s (a quick
reopen just slides). Non-VIPs: the door stays shut and silent. When ZoneCull brings the hub back, the door is set
straight to where it should be, with no sound. The owner also said "when you step out I think there's like a crowd
sound effect, I don't want that, cut it to just the bell", so `ZoneSounds` plays nothing between the hub and the VIP
room in either direction. `zone_vip` is now never played. (`zone_hub` still played for every other way into the hub
until place version 665, which removed it.)

**Jump pads.** The owner: "do bounce pads have a sound effect?" `Move.client` throws you off a part whose `Pad`
attribute is a Vector3. `Steps.client` watches every body: when one leaves the ground going up faster than 25
studs/s, one short ray down asks whether it left a pad, and if so `pad_launch` plays, at most once per 0.4 s per body.
The same spot calls `PadSignal.fire(pad, character, mine)` (the VFX session's module, found without waiting) so the
pad's glow and the sound start together.

**RANKED flame.** The owner: "also there should be like a rahh flame fshhh sound when its turned on". It plays as the
flame sweep starts when you switch RANKED on, never when the panel opens with ranked already on (that's drawn
instantly). At most one per 1.5 s, and switching off while it plays fades it out in 0.2 s instead of stacking another.
Party Ranked's bubbles stay quiet. `Sfx.play` now returns the playing copy so a caller can fade or stop it.

Levels (an AudioAnalyzer's loudest 0.4 s → targets, `store.json` `targets`): bell −27, slide −26, pad −27, flame
−25, set by `node tools/roblox/store_sounds.mjs only=door_,pad_,ranked_`. All four load.

Checks (place version 654, one Play test, 16:57–17:02 UTC, logging when each sound starts):
- VIP door, as a session-only VIP: from 21 studs out to 8, the slide at 1.03 s and the bell at 1.30 s (the
  leaves done). Six hops between 12 and 13.5 studs, then the doorway: nothing. Out to 19 studs: the soft slide. Back
  within 5 s: the slide, no bell. Out again, wait 6 s, back: slide and bell. Into the VIP room and out: no `zone_*`.
- Hub pad (the Rotunda's): placed on it twice, 3 s apart: thrown twice, `pad_launch` twice, each 0.04 s after the throw.
- RANKED: ON, OFF 0.5 s later, ON 0.4 s after that: one `ranked_fire`, faded out at OFF, none at the second ON.
  Closing and reopening the panel (the `PlayTest` hook) with ranked on: silent.
- Not proved: a Rooftop pad. Standing on `Map.Rooftop.Pads.pad` outside a match didn't throw the body at all
  (`Move.client`'s own check), so there was nothing to hear. The sound code doesn't depend on which map the pad is in.
  Nobody here can listen: the owner's ears are the real check.

---

# Special skin layers and area stings (17 Nov 2026)

## Special skins (place version 583)

The owner: "make sure special weapons have custom bullet trails and sfx that match the style of the gun". Each
high-tier skin plays a short themed recording ON TOP of its base gun's own sound, quieter (about 8 dB under the shot)
and at most about 0.6 s, so gunfeel and loudness stay fair. Table: `roblox/src/shared/SkinSounds.luau`; played by
`Sfx.gun` (your shots and other players', found by who stands at the muzzle), `Sfx.skinEvent` (one line in
`Arsenal`'s `VM.onEvent`) and `Sfx.skinHit` (one line at the katana hit). Bullet trails are the VFX session's. The
`skin_*` Sounds follow the WEAPONS volume (SettingsApply, place version 577).

| skin | layer, when | layer, when |
| --- | --- | --- |
| Seraph Rifle `ar_seraph` | shot: PSE: Glass Tinks 2 (SFX) [0.15–0.65 s] | mag in: PSE: Violin String Pluck Single Notes 3 (SFX) [0–0.5 s] |
| Infernal Rifle `ar_infernal` | shot: PSE: Fire Whoosh 15 (SFX) [0.05–0.6 s] | mag in: PSE: Sizzle Short And Explosive Sear 12 (SFX) [0.07–0.6 s] |
| Pumpkin Patch `smg_pumpkin` | shot: PSE: Wood Impacts Soft Impacts On Temple Blocks 1 (SFX) | mag in: PSE: Wood Groan Creak Opening Wood Chest Coffin 1 (SFX) [0.1–0.6 s] |
| Sakura `katana_sakura` | swing: PSE: Wind Chimes Random Metal Ceramic Clinks 1 (SFX) [0.1–0.6 s] | hit: PSE: Wood Impacts Soft Impacts On Temple Blocks 6 (SFX) |
| Bubble Bath `lmg_ducky` | shot (+ squeak every 5th): PSE: Pop Airy 9 (SFX) [0–0.1 s] | mag in: PSE: Mud Puddle Splash Shallow Water Impacts Hits (SFX) [0–0.6 s]; squeak: PSE: Squeeze Toy Squeaky Rubber With Noisemaker H (SFX) [0–0.3 s] |
| Wish Duck `revolver_ducky` | shot: PSE: Synth Sparkle Tone High Pitch Tone Burst Pin (SFX) [0–0.6 s] | cylinder spin: PSE: Squeeze Toy Squeaky Rubber With Noisemaker H (SFX) [0–0.26 s] |
| Ribbon Duck `katana_ducky` |  | hit: PSE: Squeeze Toy Squeaky Rubber With Noisemaker H (SFX) [0.26–0.56 s] |
| Dust Drover `revolver_dust` | 35% of shots: PSE: Ricochet Reverberant 3 (SFX) [0.06–0.6 s] | cylinder spin: PSE: Horse Harness Bells Small Metallic Ringing 3 (SFX) [0.84–1.4 s] |
| Iron Horse `lever_dust` | shot: Freesound: "Musket Explosion" by Willlewis (244345) | lever cycle: PSE: Steam Piston Pump 10 (SFX) [0.04–0.6 s] |
| Star Drover `revolver_star` | shot: PSE: Laser Cannon 1702 (SFX) [0.34–0.9 s] | cylinder in: PSE: Servo Motor 1 (SFX) [0.05–0.52 s] |
| Streamliner `lever_star` | shot: PSE: Plasma Swish 1 (SFX) [0.03–0.5 s] | lever cycle: PSE: Relay Clicks 9 (SFX) [0–0.3 s] |
| Triangulum `sniper_triangulum` | shot: PSE: Magic Glows Soft Clusters Of Chiming Hits 2 (SFX) [0–1 s] | bolt: PSE: Synth Sparkle Tone High Pitch Bell Tone Burs (SFX) [0.25–0.7 s] |

Iron Horse has no train whistle on a kill (the sheet called it optional).

## Area stings (place version 583)

The owner: "can you have a sfx when entering and leaving areas?" `roblox/src/client/ZoneSounds.client.luau` plays
one soft sting, for you alone, as you arrive in an area, so leaving one plays the next one's. About a second each,
quiet (between footsteps and gunfire), on the EFFECTS volume.

| area | how it's known | sting |
| --- | --- | --- |
| hub | server `Zone` = hub | none since place version 665 (was a crowd murmur, Freesound "Murmur.wav" by stewadosan, 466767: the owner wanted it gone) |
| training hall | `Zone` = training | Freesound: "Air Hiss" by Jofae (367125) |
| playground | `Zone` = playground | Freesound: "light slow swoosh.mp3" by Mikes-MultiMedia (349698) |
| back lot | `OnLot` (TheLot) | Freesound: "Wind Gust" by crashoverride6 (146932) |
| VIP room | inside the part tagged `VipRoom` | Freesound: "singing bowl strike sound" by inoshirodesign (271370); since place version 654 never played (the door's slide and bell instead) |
| private lobby | inside a room of `workspace.PartyLobbies` | PSE: Soft Suck Explosion Med Whoosh 8 (SFX) [0–1 s] |

Quiet on purpose: the first area after spawning or respawning, anything to or from a match (the round has its own
sounds), and a second sting within 1.5 s. The shop corner isn't an area of its own.

Checks (place version 583, Play test): all 30 new Sounds load; the skin lookup maps each skin's weapon to its rows and
every named Sound exists; moving the test character gave `zone_lot`, `zone_hub`, `zone_playground`, `zone_hub` in
order. A second test (11:25 UTC) entered training through a door the server moves you by, and the VIP room as a
session-only VIP (the VIP remote's Studio "dev" unlock): `zone_training`, `zone_hub`, `zone_vip`, `zone_hub`, so all six
areas but the private lobby (its rooms only exist while a party is in one) were seen to start playing. Not checked: firing a
skinned gun end to end (it needs a skin equipped; the test left the
player's real skins alone). Nobody here can listen: the owner's ears are the real check.

---

# Sounds (take 3, 16 Nov 2026): recordings

The owner, after take 2: "I don't want code generated sounds", and pointed at Freesound. Every sound the game plays is
now a real recording: about half from **Pro Sound Effects**, the professional library Roblox licenses for every
experience (played straight from Roblox, nothing uploaded, no licence to track), and the rest from **Freesound**,
CC0 (public domain) only, downloaded as the site's public high-quality previews, cut to one event each and uploaded
to the owner's account. No user uploads from the Creator Store (many are rips from other games), no voices.

How they were picked, since nobody here can listen: each candidate was played silently into an `AudioAnalyzer` in
Studio (or decoded with Blender's audio module for the Freesound files) to read its length, peak, loudness and the
moments new events start, so each take is ONE shot / step / hit. A `PlaybackRegion` plays just that slice of a
longer library clip. Volumes put each name at the level take 2 planned for its category (`store.json`).

| name | takes: source, recording |
| --- | --- |
| **Guns** | |
| `gun_ar` (x3) | PSE: Machine Gun 1 (SFX) [0–0.6 s]; PSE: Machine Gun 6 (SFX) [0–0.8 s]; PSE: Machine Gun 4 (SFX) [0–0.85 s] |
| `gun_smg` (x3) | PSE: 9 Mm Gun Firing 1 (SFX) [0–0.5 s]; PSE: 9 Mm Gun Firing 2 (SFX) [0–0.5 s]; PSE: 9 Mm Gun Firing 5 (SFX) [0–0.5 s] |
| `gun_burst` (x3) | PSE: Assault Rifle 3 (SFX) [0–0.4 s]; PSE: Assault Rifle 9 (SFX) [0.01–0.34 s]; PSE: Assault Rifle 13 (SFX) [0–0.35 s] |
| `gun_lmg` (x3) | PSE: Machine Gun 4 (SFX) [0–0.8 s]; PSE: Machine Gun 6 (SFX) [0–0.8 s]; PSE: Machine Gun 2 (SFX) [0–0.7 s] |
| `gun_dmr` | PSE: Gun Retort 1 (SFX) [0.03–2.2 s] |
| `gun_sniper` | PSE: Rifle Single Shots 1 (SFX) [0–2.6 s] |
| `gun_shotgun` | PSE: Gun Live Ammunition 5 (SFX) [1.78–3.6 s] |
| `gun_sawnoff` | PSE: 12 Gauge Shotgun 4 (SFX) [0–1.45 s] |
| `gun_autoshot` (x2) | PSE: 12 Gauge Shotgun 301 (SFX) [0–0.9 s]; PSE: 12 Gauge Shotgun 101 (SFX) [0–0.9 s] |
| `gun_lever` | PSE: Machine Gun 1 (SFX) [0–2 s] |
| `gun_revolver` | PSE: Smith Wesson 357 Magnum 11 (SFX) [0–2 s] |
| `gun_pistol` (x2) | PSE: Gun Live Ammunition 101 (SFX) [0–0.6 s]; PSE: Gun 9 Mm Beretta 101 (SFX) [0–0.6 s] |
| `gun_marbles` | PSE: Gun Live Ammunition 3 (SFX) [0–0.9 s] |
| `gun_redline_k0` | PSE: Machine Gun 5 (SFX) [0–0.4 s] |
| `gun_redline_k5` | PSE: Pistol Single Shots 1 (SFX) [0–0.3 s] |
| `gun_redline_k10` | PSE: Colt 22 Revolver 1 (SFX) [0–0.18 s] |
| **Hits and kills** | |
| `hit` | PSE: Shield Impacts 1 (SFX) |
| `headshot` | PSE: Anvil Hits Ringing Metal Clinks Blacksmith 4 (SFX) |
| `headshot_ko` | PSE: Anvil Hits Ringing Metal Clinks Blacksmith 8 (SFX) |
| `headshot_taken` | PSE: Shield Impacts 2 (SFX) |
| `headshot_taken_ko` | PSE: Robot Impact Miscellaneous Metal Clangs Clun (SFX) |
| `hurt` | PSE: Punch Kit Beefy Hit 1 (SFX) [0.01–0.3 s] |
| `kill` | PSE: Synth Sparkle Tone High Pitch Tone Burst Din (SFX) |
| `death` | Freesound: "Low impact.wav" by AudioPapkin (430978) |
| **Melee** | |
| `swing` (x2) | PSE: Swish Med High End Sharp Swords Fast Punches (SFX) [0.08–0.46 s]; PSE: Swish Med High End Sharp Swords Fast Punches (SFX) [0.06–0.46 s] |
| `bonk` | PSE: Sword Impact 102 (SFX) [0–0.45 s] |
| `tink` (x2) | PSE: Anvil Hits Ringing Metal Clinks Blacksmith 1 (SFX) [0–0.25 s]; PSE: Anvil Hits Ringing Metal Clinks Some Muted 3 (SFX) [0–0.25 s] |
| `ting` | PSE: Sword Draw Clang Unsheathing Two Sabers 30 (SFX) |
| `parry` | PSE: Shield Clang As Hit Metal Sword Hubcap 1 (SFX) |
| `parry_perfect` | PSE: Shield Clang As Hit Metal Sword Hubcap 2 (SFX) |
| `ricochet` (x2) | PSE: Ricochet Metal 1 (SFX) [0.16–0.61 s]; PSE: Ricochet Metal 4 (SFX) [0.16–0.61 s] |
| **Handling** | |
| `click` | PSE: Pistol Handling 7 (SFX) [0.01–0.14 s] |
| `empty` | PSE: Pistol Handling 2 (SFX) [0.01–0.14 s] |
| `reload` | PSE: Ammo Magazine 3 (SFX) [0.01–0.35 s] |
| `thwack` | PSE: Metal Hatch 2 (SFX) [0.08–0.43 s] |
| `glug` | PSE: Plastic Water Jug Glugs 4 (SFX) [0–0.5 s] |
| `rev_up` | PSE: Surreal Car Rev 3 (SFX) [0.18–0.88 s] |
| `marble` (x2) | Freesound: "marble drop" by D.S.G. (240313); Freesound: "marble.wav" by jradcoolness (334222) |
| `boing` | Freesound: "marble.wav" by jradcoolness (334222) |
| **Movement** | |
| `step_metal` (x4) | PSE: Footsteps Truck Bed 3 (SFX) [0.01–0.28 s]; PSE: Footsteps Truck Bed 3 (SFX) [0.48–0.78 s]; PSE: Footsteps Truck Bed 3 (SFX) [2.95–3.25 s]; PSE: Footsteps Truck Bed 3 (SFX) [3.81–4.11 s] |
| `jump` (x2) | PSE: Jump Swish 1 (SFX) [0.1–0.4 s]; PSE: Jump Swish 2 (SFX) [0.15–0.45 s] |
| `land` (x2) | PSE: Gym Bag Thudding 5 (SFX) [0.12–0.52 s]; PSE: Body Fall Wood 2 (SFX) [0.07–0.47 s] |
| `step_hard` (x4) | Freesound: "Hiking Boot Footsteps on Stone" by Fission9 (521590) |
| `step_wood` (x4) | Freesound: "Footsteps_Boots_Wood_Mono.wav" by Nox_Sound (533044) |
| `step_soft` (x4) | Freesound: "Hiking Boot Footsteps on Grass" by Fission9 (521587) |
| `slide` | PSE: Baseball Runner Slide On Dirt Into Home Plat (SFX) [1.42–2.22 s] |
| **Rounds, slips, loot** | |
| `loot_tick` | PSE: Switch Click On Or Off Toggle Button 2 (SFX) [0–0.08 s] |
| `loot_win_common` | PSE: Synth Chime Single Synth Tone 2 (SFX) [0–0.9 s] |
| `loot_win_rare` | PSE: Synth Sparkle Tone High Pitch Bell Tone Ding (SFX) [0.1–1.2 s] |
| `loot_win_epic` | PSE: Synth Sparkle Tone High Pitch Bell Tone Ding (SFX) [0.3–2 s] |
| `loot_win_legendary` | PSE: Magic Synth Stinger Glassine Multi Tone Burs (SFX) |
| `whoops` | Freesound: "quick woosh" by florianreichelt (683101) |
| `clatter` | Freesound: "Marbles Rolling.wav" by DANGEROUSmusicKC (648957) |
| `round_start` | Freesound: "Transition Hit SFX -001.wav" by AudioPapkin (648534) |
| `round_end` | Freesound: "Transition (hit and whoosh)" by xkeril (736852) |
| `loot_land` | Freesound: "drop05.wav" by newagesoup (339365) |
| `loot_pop` | Freesound: "Metallic latch release.wav" by Crinkem (481789) |
| **Items** | |
| `boom` | PSE: Dirt Explosion 3 (SFX) [0–2.6 s] |
| `heal` | PSE: Aerosol Spray Can 4 (SFX) [0–0.8 s] |
| `reverse` | PSE: Spaceship Pre Blast Electric Charge Up Glass (SFX) [0.33–1.23 s] |
| `pop` | PSE: Layered Rips High End Short Energy Bursts Sp (SFX) [0.08–0.53 s] |
| `blow` | PSE: Pressure Blast 43 (SFX) [0.03–1.13 s] |
| `squeak` | PSE: Squeeze Toy Squeaky Rubber With Noisemaker H (SFX) [0–0.3 s] |
| `hole` | PSE: Time Warp Searing Build Up Large Suck Rumble (SFX) [0.12–2.75 s] |
| `shutter` | PSE: Camera Shutter 1 (SFX) [0.31–0.61 s] |
| `whirr` | PSE: Polaroid Camera 2 (SFX) [0.05–0.75 s] |
| `photoin` | PSE: Whoosh Back Zoom Swoosh Fast Camera In And O (SFX) [0.1–0.7 s] |
| `photoout` | PSE: Whoosh Back Zoom Swoosh Fast Camera In And O (SFX) [0.58–1.08 s] |
| `framepop` | PSE: Scrapbook Close 3 (SFX) [0–0.3 s] |
| `bloop` | PSE: Bubble Bloop High Pitched Cute 6 (SFX) [0–0.2 s] |
| `plip` | PSE: Pop Airy 9 (SFX) [0–0.1 s] |
| `glorp` | PSE: Tentacle Slime 1 (SFX) [0.05–0.55 s] |
| `bigpop` | PSE: Balloon Pop 1 (SFX) |
| `blub` | PSE: Underwater Bubbles Deeper Med Short Bursts 6 (SFX) [0.04–0.24 s] |
| `quack` | Freesound: "single quack from a duck" by Mikes-MultiMedia (418509) |
| `popper` | Freesound: "partypopper.flac" by Streety (26349) |
| `ropesnap` | PSE: Towel Cracks Low Intensity Whipping Hits 2 (SFX) [0–0.4 s] |

### Checks (16 Nov 2026, 20:21 UTC, place version 438)
- All 105 Sounds load in a Play test; every one of the 77 names played with a real level; the short regions stop where
  they should. Walking 5 s gave 10 footsteps cycling through the stone takes, and a jump played its second take.
- A level sweep (each sound played once, peak `PlaybackLoudness`) found some recordings off target; 31 Volumes were set
  by hand afterwards (`store.json` "vol"): quieter smoke-bomb hiss, duck squeak, hurt thud and parry; louder SMG,
  sniper, shotguns, headshot dings, camera shutter, slide, reload clicks and several item and loot sounds.
- Nobody here can listen: each pick was judged from its title, measured length, onsets and loudness. Stand-ins where
  the libraries had nothing better: the lever-action rifle uses a single rifle shot, the rope snap a towel crack, the
  slide a baseball slide on dirt, the Marble Shotgun a short-barrel 12 gauge. Any one can be swapped in `store.json`.

Freesound credits (all CC0, kept for traceability): `roblox/assets/sounds/freesound-credits.md`.

### Tools
- `tools/roblox/freesound_web.mjs`: search freesound.org for CC0 sounds (no API key) and download previews.
- `tools/roblox/audio_to_wav.py`: decode ogg/mp3 to WAV with Blender's audio module (no ffmpeg here).
- `tools/roblox/sfx_cut.mjs`: list a clip's onsets and loudness; cut one event, fade, normalise.
- `tools/roblox/sfx_sheet.mjs`: waveform + spectrogram sheet to look at clips.
- `roblox/assets/sounds/store.json` + `tools/roblox/store_sounds.mjs`: the picks and the Luau that puts them in Studio.
- To go back: each Sound keeps `SoundIdV2` / `VolumeV2` (take 2, synth) and `SoundIdV1` / `VolumeV1` (take 1).

The distance muffling, random takes, pitch nudge (`Sfx.luau`) and the footsteps script (`Steps.client.luau`) from
take 2 stay as they were.

---

# Take 2 (16 Nov 2026, replaced the same day by recordings): layered synthesis

The owner asked "can we get better sound effects?". Every sound the Roblox game plays has been rebuilt. The game now
also has footsteps, jumps, landings and slides of its own in place of Roblox's default plastic clip.

## What changed

| | before | after |
| --- | --- | --- |
| how they're made | the web game's Web Audio recipes copied 1:1 (`render_guns/items/loot.mjs`, `render_sounds.cjs`): one oscillator and one filtered noise each | `tools/roblox/render_sfx.mjs`: layered synthesis (transient, body, mechanical detail, room/echo tail), then saturation, a look-ahead limiter and peak normalising |
| levels | each file at whatever level its recipe gave; old gun shots sat at -21 to -35 LUFS as heard (the automatic guns quietest) | every Sound's `Volume` is set from its measured loudness so each category sits at a fixed level (table below) |
| repeats | one file per sound, the same every time | 2 to 4 takes for the sounds heard in runs (automatic guns, footsteps, swings, marbles); `Sfx` picks one at random, never the same twice running, plus a small random pitch nudge (`Jitter`) |
| distance | full brightness at any range | out in the world, the top end falls away with distance (from 40 studs, -14 dB above 4 kHz at 300 studs) |
| footsteps | Roblox's default `RbxCharacterSounds`: one looping plastic clip at a fixed rate, for every floor and speed | `Steps.client.luau`: a step per stride (pace rises with speed), by floor (hard, metal, wood, soft); jump, landing (louder the harder you land), slide scrape; other players' steps carry about 110 studs |

Spectrograms (40 Hz at the bottom, 20 kHz at the top, waveform above each):
[guns before](sounds/guns-before.png), [guns after](sounds/guns-after.png),
[confirms, handling, movement after](sounds/confirms-moves-after.png).

## Every sound, where it's played, before and after

All of them are `Sound`s in `ReplicatedStorage.JankfireSounds`, played by name through `client/Sfx.luau`
(`Sfx.play(name, at?, vol?, pitch?)`); `LootOpening.luau` goes through `Sfx` too, and `TheLot` / `RangeTest` on the
server play the same Sounds. Names didn't change, so no caller changed. Takes are `<name>#2`, `#3`, ...

**Guns** (`Arsenal.client.luau`, `Sfx.gun`; others' shots out in the world)

| sound | before | after (takes) |
| --- | --- | --- |
| `gun_ar` | 0.20 s noise sweep + square blip | rifle crack (N-wave), saturated blast with an 850 Hz body, chest thump, bolt clack, room + street echoes (x3) |
| `gun_smg` | 0.15 s, very thin | lighter, brighter 9 mm snap, short tail (x3) |
| `gun_burst` | 0.16 s | tight rifle shot for the three-round burst (x3) |
| `gun_lmg` | 0.18 s, quietest gun | heavy rifle, deeper body, belt-link rattle; heat still makes it louder and lower (x3) |
| `gun_dmr` | 0.5 s | hard supersonic crack, big body, long echo |
| `gun_sniper` | 0.8 s | the biggest crack, rolling echoes off the buildings to 1.8 s |
| `gun_shotgun` | boom + a square-wave "pump" baked in | big pink-noise boom, low thump, long tail (the pump comes from its own clip) |
| `gun_sawnoff` | 0.68 s | the biggest, lowest boom |
| `gun_autoshot` | 0.38 s | automatic shotgun boom with the action clacking twice (x2) |
| `gun_lever` | 0.4 s | rifle crack with a warm 520 Hz body, long echo |
| `gun_revolver` | 0.42 s | magnum: sharp crack, heavy boom, echo |
| `gun_pistol` | 0.24 s | snappy light pistol with the slide (x2) |
| `gun_marbles` | boom + clinks | shotgun thoomp, then 14 glass marbles clicking off things |
| `gun_redline_k0/k5/k10` | thin buzz by HP | rifle shot riding an engine bark: low and slow at full HP, screaming and short (0.16 s, up to 22 a second) near death |

**Hits and kills** (`Arsenal.client.luau`: the `Dmg` / `Callout` events)

| sound | before | after |
| --- | --- | --- |
| `hit` | 0.13 s blip | crisp high tick (2.9 / 4.4 / 6.3 kHz partials) over a small knock; cuts through gunfire |
| `headshot` | "DINK" square | bright metal dink (five inharmonic partials) over the hit tick |
| `headshot_ko` | longer dink | the dink, a lower bell under it, and weight |
| `headshot_taken` | "TONK" | dull helmet tonk, muffled |
| `headshot_taken_ko` | 1.6 s | tonk, muffled boom, a short faint ring |
| `hurt` | 0.3 s | muffled body hit |
| `kill` | brass fanfare | a punch and two clean chimes a fifth apart (A5, E6) |
| `death` | sad horn | low hit, the world going muffled, a soft falling tone |

**Melee** (katana): `swing` (whoosh, x2), `bonk` (the blade landing), `tink` (small parry / blade on a wall, x2),
`ting` (draw: the blade sliding out and ringing), `parry` (blade on blade), `parry_perfect` (bigger clang + rising
chime), `ricochet` (bullet whining off, x2). Before: single tones and noise bursts.

**Handling** (reloads and swaps: `Arsenal.client.luau`'s clip events): `click` (two-stage metal click, used at pitches
0.8 to 1.5 for most reload parts and UI), `empty` (dry fire), `reload` (mag seating, then the catch), `thwack` (heavy
clunk), `marble` (glass clack, also cases and belt links, x2), `glug`, `rev_up` (Redline engine rev), `boing` (a
marble bouncing out, seven bounces). Before: one blip each.

**Movement** (new, `Steps.client.luau`): `step_hard`, `step_metal`, `step_wood`, `step_soft` (x4 each), `jump` (x2),
`land` (x2), `slide`. Before: Roblox's default `Running` / `Jumping` / `Landing` (now silenced, with `Died`).

**Items** (`Utility.client.luau`): `boom` (frag: crack, blast, debris, 2.6 s rumble and echoes), `heal`, `reverse`,
`pop`, `blow`, `popper`, `squeak`, `quack`, `hole`, `ropesnap`, `shutter`, `whirr` (also the training doors),
`photoin`, `photoout`, `framepop`, `bloop`, `plip`, `glorp`, `bigpop`, `blub`. Same jobs as before, each rebuilt
with a transient, a body and a little room; the toy ones (duck, bubbles) kept their character but cleaner.

**Rounds, slips, loot** (`Arsenal.client.luau`, `TrainingDoors.client.luau`, `LootOpening.luau`): `round_start` (riser
into a bright hit and A-major chord), `round_end` (soft hit, settled D chord), `whoops` (a slip: falling whoosh, was a
slide whistle), `clatter` (28 marbles), `loot_tick`, `loot_land` (heavy crate), `loot_pop` (latch, air, lid),
`loot_win_common/rare/epic/legendary` (one chime, two, three + chord, riser + chord + arpeggio).

**Ambience**: none in the game yet (no Sound plays on its own); see "Not done".

## Levels

Target loudness as heard at the Sound's `Volume` (LUFS, loudest 400 ms; the calls' own `vol` multipliers come on top).
`render_sfx.mjs` measures each render and writes `vol` into `roblox/assets/sounds/v2/list.json`.

| category | targets |
| --- | --- |
| guns | heavy (sniper, sawn-off, shotgun) -17.5 to -18, DMR / lever / revolver -18.5, rifles and the Redline -19 to -21, light (SMG, pistol) -20.5 to -21 |
| confirms | headshot / kill -21 to -22.5, hit -25, hurt -25 |
| melee | parry -19.5 to -20.5, katana hit -21, swing -26 |
| handling | reload -26, click -29, dry fire -28 |
| movement | landing -27, slide -29, steps -33.5 (soft -35), jump -34 |
| items | frag -17.5, the rest -22 to -30 |
| rounds and loot | stings -20 to -24, crate land -21.5, tick -32 |

The new guns are 7 to 15 dB louder than the old renders as heard: the old automatic guns were so quiet the hit tick
was louder than the shot.

## How to change a sound

1. Edit its recipe in `tools/roblox/render_sfx.mjs` (DSP kit: `tools/roblox/sfx_dsp.mjs`), then
   `node tools/roblox/render_sfx.mjs only=<name>` (writes `roblox/assets/sounds/v2/<name>.wav` and its line in `list.json`).
2. Look at it: `node tools/roblox/sfx_sheet.mjs out.png roblox/assets/sounds/v2/<name>.wav` (waveform + spectrogram).
3. Upload the .wav as Audio (Open Cloud `POST /assets/v1/assets`, creator user 2833796200, from the approved upload
   folder), poll the operation for the id, put the id in `roblox/assets/sounds/v2/ids.json`.
4. In Studio set the Sound's `SoundId` and `Volume` (from `list.json`). Takes are Sounds `<name>#2`, `#3`.

To go back to the first renders: every replaced Sound keeps its old id and volume in the attributes `SoundIdV1` /
`VolumeV1`.

## Checks

- Every render looked at as a waveform + spectrogram sheet before upload (no clipping, no DC, tails fade to silence,
  no voice or words anywhere: it's all synthesis). Upload rules: `roblox-upload-content-rules`.
- 105 files uploaded on 16 Nov 2026 (ids in `roblox/assets/sounds/v2/ids.json`). In Studio: 77 Sounds swapped, 7 of
  them new (the steps, jump, land, slide), plus 28 takes: 105 Sounds in `JankfireSounds`. Saved as place version 417.
- Play test (16 Nov, 19:01 UTC): all 105 Sounds loaded (`IsLoaded`, real `TimeLength`); every one of the 77 played
  on its own with a peak `PlaybackLoudness` between 100 and 580 (none silent); walking 5 s on the hub's floor gave
  13 `step_hard` steps rotating through all four takes with the pitch nudge, and a jump played `jump`; the
  default `Running` / `Jumping` / `Landing` / `Died` Sounds were muted; no script errors.
- Not checked by ear: the sessions can't listen. Each render was judged from its spectrogram and loudness, so the
  owner's ears are the real test; any sound can be re-tuned in `render_sfx.mjs` and swapped by name.

## Not done (follow-ups)

- The reload clips still map most parts (mag out, charging handle, bolt, pump, shells) to `click` at different
  pitches (`VM.onEvent` in `Arsenal.client.luau`, owned by the guns session). Distinct `mag_out`, `bolt_back`,
  `pump`, `shell_in` sounds would need that mapping changed.
- No ambience: a quiet bed per zone (rooftop wind and distant city, hub room tone) would need a small client script
  keyed on the player's `Zone` attribute.
- No `splash` Sound exists yet (`Fx.luau` plays `splash` for water hits; it stays silent).
