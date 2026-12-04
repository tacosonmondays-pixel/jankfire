# Grapple moves from the owner's reference clip (3 Dec 2026)

The owner sent a clip of another game with similar grapple mechanics. Frames were read with ffmpeg; the clip stays on the
owner's D: drive, never in git. Main picked four things to bring over, built in this order. X stays the auto-grapple
key: no double-tap Space by default, because it fights the bhop's jump timing and the grapple jump. Move names show in
the training area only.

## The drop kick
- **What happens.** You have a rope on a person (E on them, or X's auto grapple) with a gun out. Where the hook used to
  let go 3.2 m short and drift you into them, you now kick them on arrival. A reel into a person (hold F) ends the
  same way. A melee weapon still ties on, as before (MELEE.md).
- **Balanced like the yank** (main):
  - `kickDmg` 15, but never their last HP: the kick doesn't kill by itself. A fall afterwards is yours, through the
    grapple's tag.
  - A knock along your travel: `kickSpeed` 26 m/s sideways, `kickUp` 9 m/s up.
  - A 0.5 s stagger (`Rules.stun`: no shots).
  - One every `kickCool` 4 s (`KickT` on you, server time). Never a teammate: a friend on your rope is just let go.
  - You bounce off them a little: `kickBack` 0.25 of your speed back, `kickHop` 5 m/s up.
- **Server-checked** (`Main.server` kick):
  - Its own record of who is on your rope.
  - Alive, where weapons work, after GO, not held (bubble, cage, quiz, the loadout window).
  - **On contact only** (main, after the first clips): the client kicks only with your body within `kickContact`
    1.6 m of theirs. With a kick ready, the rope's arrival keeps pulling you in, and a reel carries you to contact. If
    you stall short for `kickWait` 0.7 s, the rope lets go as before, with no kick.
  - The server's view of you is within `kickReach` 5 m + `reelSpeed` x the lag (ping + 0.12 s, at most 0.3 s) of where
    it saw them in the last half second.
  - The gap from where the rope went on (or the last reel began), less the contact, must fit in the time since at
    1.25 x `reelSpeed`. A kick can't come sooner than you could have got there ("too soon").
  - The anti-cheat is told about your bounce (ACGrace 0.8 s).
- **What everyone sees:** the recorded melee thud where it lands (GrappleYank.client).
- **The animation:** mocap from main's Mixamo batch (the clips stay in the vault), retargeted with
  `tools/blender/mixamo_r15.py`. The ids are in `Config.hook.kickAnims`. It plays on your own body (Action4), so
  everyone sees it, and you see it in third person.
  - `drop`, the rope's own arrival: "Kicking With Both Legs", frames 31-50, both feet out at 0.12 s.
  - `side`, a reel's arrival: "Flying Sidekick From A Run", frames 5-22, the foot out at 0.1 s.
  - Both last 0.45 s. R6 bodies play their own uploads (`--r6`).

## The wall kick
- **What it is:** Jump in the air with a wall right beside you. You go off the wall at `wall.out` 14 m/s and up at
  `wall.up` 10 m/s, keeping `wall.keep` 0.85 of your speed along the wall.
- **What counts as beside you:** a ray each eighth of the way round you, `wall.reach` 1.4 m past your body, onto a face
  steeper than about 70°.
- **What doesn't fire it:**
  - The last `wall.low` 1.2 m over the ground: a bhop's press just before landing stays a bhop.
  - Being on the rope: Space there is the grapple jump.
  - Swimming.
  - Places with no grapple (HOLDOUT).
- **Limits:** one kick per wall and `wall.max` 2 per jump. The ground or a hook gives them back.

## The hook marker
- While X is ready (a match after GO, the LOCK charge back, no menu up), the opponent X would grapple right now gets
  thin white corner brackets. That's autoTarget, the auto grapple's own pick: in range, in sight, nearest the middle of
  your view.
- X's key sits under the brackets. There are no words.

## The rope roll and the left hand
- **The roll:** on the rope in the air, the view tilts up to 3° into the swing, by how fast you move across your view.
  It comes back level off the rope. It's applied after the camera's own update, so it never builds up.
- **The switch:** Settings > CONTROLS > VIEW > ROPE ROLL (`cam.roll`).
- **The left hand:** the rope now leaves your LEFT hand, for your own rope and everyone else's, so the gun stays in
  the right.
- **Not in yet:** the raised left arm (a reach pose taken from mocap) comes with the animation work.

## Tested in Studio (3 Dec 2026, place v1751)
- Drop kick: a rope on a training Stand, reeled in with F: the kick fires at about 10 studs and the mocap plays. Two
  kicks took it 100 -> 85 -> 70, set KickT and knocked it back. The first try said "too far", which is why the reach
  is now +30.
- Wall kick: off a tall field wall, about 4 studs off it and 1.7 up. Next to a low lane wall the same press is the
  older ledge launch instead.
- Hook marker: brackets and X on the auto grapple's pick (Studio: `AutoLockTest` shows it outside a match).
- Clips and photo (notes folder): `grapple_dropkick_thirdperson_03dec.mp4`, `grapple_wallkick_03dec.mp4`,
  `grapple_hook_marker_03dec.jpg`.
- Not checked: the rope roll's tilt, and the kick on an R6 body.

## Re-tested in Studio (4 Dec 2026, place v1788 / v1803)
- The test trap first: E is HELD. Letting go of E lets go of the rope (Move.client's InputEnded), so a tapped E drops
  it ~0.07 s after it lands. Hold E through the pull.
- Contact kick, rifle out, from 18 studs: the rope pulls you in at ~30 studs/s and the kick fires at 4.0-4.5 studs
  (kickContact 4.8), the server takes it (KickT), the Stand 100 -> 85. Same from a fixed side camera, over the
  shoulder (third person) and on an R6 body (StarterCharacter R6). Clips in the notes folder:
  grapple_contact_kick_sidecam / _shoulder / _r6_04dec.mp4.
- Wall kick: it needs you at least Config.wall.low (1.2 m, ~3.6 studs) off the ground; a standing jump only reaches
  ~2.2 studs, so it won't fire off flat ground. From the air beside FieldWallE: out 41, up 27 studs/s (wall.out 14 m,
  wall.up 10 m). Clip: grapple_wallkick_sidecam_04dec.mp4.
- Rope roll (cam.roll): on a straight pull up a wall the camera rolled at most 0.3 deg; a sideways swing is still to
  film.

## The shoulder cam against a wall (3 Dec 2026)
- After a wall kick, a wall boxing in the right shoulder squeezed the camera into your body. ShoulderCam now eases to
  the left shoulder when that side is clearly freer, and back when the right clears.
- The close fade starts a little further out (`fadeNear` 1.4, `fadeFar` 2.8).

## Grapple combat (4 Dec 2026)
The owner asked for a rope that "stays connected until you jump that way you have a chance to reel in or attack", for
"reel in kick away and snipe", for getting behind someone to backstab, and for more melee reach while attached. Main's
design, built behind switches in `Config.hook` (metres here; the game's studs are x3).
- **The tether** (`TETHER` true). A rope on a person, from E or X, no longer lets go when you get there (within
  `bodyLet` 3.2 m).
  - It ties at `tetherLen` 2 m. Your speed at them is cut to theirs and you follow them. The tie holds that length: it
    never gets longer, and it never shortens (the old creep-in trap). On the ground you walk as normal.
  - It ends on:
    - Jump: a small hop, `tetherHop` 6 m/s up, your run kept, no grapple-jump launch;
    - your kick or melee hit landing;
    - `tetherMax` 2.5 s (the ring round the crosshair shows it);
    - 0.4 s out of sight (`bodyBlind`);
    - them dying or leaving.
  - E coming up no longer drops a rope on a person, only a rope on a wall. Walls are unchanged.
  - The server owns it: `Main.server` "tether" checks your rope is on them and they're within `bodyLet` + 14 studs
    (lag). From then its heartbeat cuts at `tetherMax` + 0.4 s instead of the lock-on's time. The anti-cheat already
    relaxes on a rope (`Rope_<id>`); the slingshot adds `ACGrace`.
  - `server/GrappleTether.luau` keeps who is tethered to whom, for Combat.
- **F on a tether reels the last bit** to contact (`kickContact` 1.6 m x 0.8). It's a short pull with no server reel and
  no reel cooldown, and it can't be cancelled by letting go of F. A reel from further out (hold F) also ends at contact.
- **The weapon decides the finish at contact:**
  - Gun out: the drop kick, as before. Its checks and numbers are unchanged. If it's recharging, or the target is a
    teammate, the tether just stays. A plain hook no longer kicks on arrival by itself: the tether holds you 2 m off,
    and F (or a reel) brings the contact. That's the owner's "reel in, kick away and snipe".
  - Melee out: the REEL STRIKE. Your swing goes off on its own (`MeleeLunge.autoSwing`, Arsenal's own swing). It has
    `Melee.REEL_HIT`'s +3 studs reach and x1.2 damage (the server's "reeled" also accepts a tether), and the camera
    turns to face them.
- **The kick-shot** (`kickShot` = { on, `mul` 1.15, `window` 1.2 s }). A landed drop kick marks them for 1.2 s. Your own
  gun hits on them do x1.15 and your hit marker shows it: gold and a size up (the Dmg event's `ks`). There's no
  auto-aim. Ranked plays the same; `kickShot.on` is the switch.
- **The slingshot** (`sling` = { `deg` 120, `time` 0.35 s }). Holding A or D (a stick, the thumbstick) at contact
  swings you round them that way before the finish.
  - The arc goes to their back when it's 60-200 degrees round that side, else 120 degrees. Already within 60 degrees of
    their back, there's no swing: the finish runs at once. It eases over 0.35 s at the
    radius you reached them (at most 1.44 m), level with where you were on them, with the camera turning to face them.
  - Then the finish runs: a melee weapon strikes their back, a gun kicks them away from you.
- **The backstab** (`backstab` = { `cone` 60, `mul` 1.5, `knife` 2 }).
  - The hit must be a melee hit on the person you're tethered to (or were, within `tetherAfter` 0.8 s), an enemy, from
    within 60 degrees of their back. It does x1.5, or x2 with a knife, once a tether.
  - The knife already has its own from-behind stab of x3, counted as a headshot (`w.backstab`). The two never stack:
    the bigger one counts, so a knife's tether backstab does x3.
  - The attacker gets the BACKSTAB callout (Hud KINDS, `big`). Everyone gets the "backstab" event for its effect.
- **Melee while attached.** On a tether and `tetherAfter` 0.8 s past it, your swing reaches `tetherReach` 3 studs
  further (not on top of the reel strike's +3) and goes at them when they're within it. The server checks its own copy
  (Combat's MeleeHit: the tether's target only). On the ground nothing changes.
- **The hints.** While your rope is on a person, the hook marker's brackets sit on them. Under the brackets are two key
  caps, each with a drawn sign:
  - the reel key, with two chevrons up into them (the finish);
  - Jump, with an arrow off a line (let go).
  - They're signs, not words. A pad shows its buttons (B, A); a phone shows the signs alone (its REEL / YANK and jump
    buttons do the same).
- **Effects** (the vfx session's `KickFx` and `ReelFx`, called only when they're there):
  - KickFx: your own kick plays at once in `tryKick` (before the bounce) and your own reel strike in Arsenal's hit.
    Everyone else's comes from the server's "kick" (with the knock's direction), "reelstrike" and "backstab"; a
    backstab always plays from the server's word. Without KickFx the kick's plain thud plays.
  - ReelFx, yours (Move): "pull" from a hook on a person, "super" from the held reel, `update` every step with your
    speed and the rope's end, `stop(true)` at arrival (before the kick, so the thump sits under it) or `stop(false)` on
    a let-go. A super reel let go of on a person goes back to "pull".
  - ReelFx, everyone else's: the server sends "reelfx" (who, kind, the rope's end, how long) at a person hook and at a
    reel; `GrappleYank.client` watches them, and their kick ends the watch with the thump.
- **One switch back:** `TETHER = false` restores the 3 Dec behaviour (a gun's auto kick on arrival, melee ties on for
  the lock-on).

## The fast yank (4 Dec 2026)
The owner: "When you F can the yank pull them in super fast? Have a cooldown on it?! I found when you're moving it's
really hard to actually yank in?" Built behind `Config.hook.YANK_FAST` (off: the 18 Nov throw).
- **Tap F = yank them in, hold F = reel yourself in**, the tether too. With the rope on a person, a key that's both
  always waits `reelTap` 0.18 s to tell a tap from a hold. A tap while the yank recharges does nothing; a hold still
  reels (on a tether, the last bit).
- **Fast.** They arrive in `yankT` 0.3 s whatever the distance, no faster than `yankMax` 100 m/s (further takes
  longer). They come along an arc that starts fast and eases in, with a hump of `yankHump` 0.12 of the distance (at most
  `yankHumpMax` 4 studs) off the floor. They land `yankFront` 3.5 studs in front of you, never on top of you.
- **While moving.** The yank sends your position and speed (your client moves your body; the server's copy is a beat
  behind and reads a reel as standing still). The server holds them to its copy (45 studs, 200 studs/s at most). It
  leads its aim by your lag and by theirs, so they land where you'll be, running or in the air, and at the end they
  carry your speed.
- **Yanked.** For that long a real player's own Move.client flies the server's plan (`yanked`): their keys and ground
  friction can't eat the pull. `ACGrace` covers it for the anti-cheat. A training dummy is driven by the server (one
  body, `yankT` s, then braked where it lands).
- **Cooldown** `yankCool` 6 s (was 3). A small ring after the F key cap's sign fills while it recharges, and a dark
  fill drains off the phone's YANK button (YANK now stays up while it recharges). An empty hook (a wall) spends nothing.
- **Why it was hard on the move** (read from the code; the before/after refusal count comes from the next Studio test):
  the yank fired on the key's release, and the gun's arrival let the rope
  go (or kicked) in between, so the tap was lost. The throw also aimed at where the server last saw you. The tether
  keeps the rope on now, and the aim is led.
- **Every refusal is logged.** The server prints `[jankfire] yank refused (<name>): <why>` and sends the why with the
  cut. In Studio the client prints `yank not sent: <why>` (no person, zone, before GO, no grapple, recharging) and
  `rope cut: <why>`. The out-of-sight refusal now has the heartbeat's own allowance (`bodyBlind` + 0.4).
- Ranked plays the same rules.
- **Tested in Studio (4 Dec 2026, v1821), on a training dummy only:**
  - The tap/hold split and the cooldown work: tap F yanks, YankT is set, no refusal printed.
  - Not right yet on a dummy: it comes in about 10 studs over about 0.4 s and only partly follows your lead sideways
    (`grapple_fast_yank_moving_dummy_04dec.mp4`). Two causes found and fixed in the same turn:
    - the dummy's walking brain fought the drive (now PlatformStand while it flies);
    - the marble slip fought it (no longer called first).
  - Even so, the move still started late. Driven on its own from the server, the same arc landed dead on in 0.3 s.
  - **Fixed (v1846), found with a server-side log of both bodies:**
    - The brain stood the dummy up the moment its slip clock was past, then walked it along its rail.
      `Dummies.hold(f, secs)` now sets that clock with the legs off, for the flight plus 0.4 s.
    - The lead counted the yanker's speed TOWARD the target, which is mostly the rope's own pull (50 studs/s), so the
      dummy flew away to "meet" you. Now only the part across the line, up or down, or away is led, at most 10 studs.
  - **Measured on the server (v1846):**
    - Strafing: it arrives in about 0.3 s at about 4.9 studs in front and 6.4 to the side you were running.
    - Airborne: it arrives in about 0.25 s. Your own momentum from the rope carries you on past it (2 studs at the
      nearest). Fixed next: the yank takes over from the rope. Your speed toward them drops to `yankKeep` 0.15 of
      itself on your side (across, up and down stay), matching what the server leads, so you meet in front. The cut is
      made again in the next physics step, because Move reads your speed back from the body each step; cut only in
      tryYank, it came straight back (v1848, Studio). Re-filmed airborne: your speed goes from about 33 to 5 at the yank,
      and the dummy ends 2.8 studs in front (gap 3.3).
    - Clips: `grapple_fast_yank_strafing_sidecam_04dec.mp4`, `grapple_fast_yank_airborne_sidecam_04dec.mp4`.
  - A player being yanked (their own Move flies the plan) needs a second client: not tested.

## Grapple combat tested in Studio (4 Dec 2026, place v1817)
On the training Stand (100000 HP), clips in the notes folder:
- **Tether, then the kick-shot** (`grapple_tether_kickshot_sidecam_04dec.mp4`). The hook pulls in, ties at 9.1 studs
  and settles at 5.7. Letting go of E kept the rope. F closed to 2.8 and kicked: 15 damage. The kick-shot hit did 13
  with `ks` set (the gold marker).
- **Tether, then Jump** (`grapple_tether_jump_letgo_04dec.mp4`): the rope let go with the hop.
- **Melee reel strike from behind** (`grapple_melee_reelstrike_backstab_04dec.mp4`): katana, BACKSTAB 86 (x1.2 reel
  x1.5 backstab), the tether cut "landed".
- **Slingshot** (`grapple_slingshot_backstab_04dec.mp4`): from the Stand's side (-94 degrees), A + F swung round to
  its back (176 degrees) in about 0.5 s, then BACKSTAB 86.
- Fixed from the test: the tether's ring attributes (HookTether, HookLockEnd) stayed set after it ended.
- **With the effects (KickFx, ReelFx; place v1846).** Clips:
  - `grapple_fx_tether_kickshot_04dec.mp4`: the kick 15, then two kick-shots 13 with `ks`;
  - `grapple_fx_reelstrike_backstab_04dec.mp4`: BACKSTAB 86;
  - `grapple_fx_slingshot_backstab_04dec.mp4`: from the side, A + F, BACKSTAB 86;
  - `grapple_fx_tether_jump_letgo_04dec.mp4`;
  - `grapple_fx_super_reel_firstperson_04dec.mp4`: speed lines, then the kick on arrival.

## Training
- DROP KICK and WALL KICK are `train` callouts (Hud KINDS): their names show in the training area only.
- The training grapple room's moves list shows WALL KICK: "SPACE BY A WALL, IN THE AIR".

## Files
- `shared/Config.luau`: `hook.KICK` and the `kick*` numbers; `wall`.
- `server/Main.server.luau`: `kick` and the rope's left hand.
- `client/Move.client.luau`:
  - `tryKick` at both arrivals;
  - `wallKick` on a fresh Jump press in the air;
  - the hook marker (ScreenGui `JankHookMark`);
  - the roll (`JankRopeRoll`, bound after the camera);
  - your own rope from the left hand.
- `client/GrappleYank.client.luau`: the kick's thud for everyone; KickFx for the kick, reel strike and backstab.
- Grapple combat: `server/GrappleTether.luau` (new); `Main.server` tether / sling / kick-shot mark; `Combat.server`
  tether reach, backstab, kick-shot; `Fight.hurt`'s `ks`; `shared/Movement.luau` (`tetherJump`); `client/MeleeLunge.luau`
  (`teth`, `autoSwing`); `client/Arsenal.client.luau` (the auto swing, aim and reach); `client/FightHud.luau` (the gold
  marker).
- `client/Hud.luau` (KINDS), `client/Settings.luau` / `SettingsUI.luau` (`cam.roll`), `shared/TutorialData.luau`.
