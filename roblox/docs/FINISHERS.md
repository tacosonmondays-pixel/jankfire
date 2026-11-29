# Finishers (Roblox)

The owner asked on 17 Nov 2026: "Are you able to create a cinematic finisher with effects? Like finishers from Blade
Ball, you can look those up! Except it's for our guns, and only with high tier skins? Like with super dynamic and fluid
movement, angles, perspective."

A **finisher** is a short cinematic that plays when a high-tier skin that owns one lands the kill that wins a round or
the match. It is ours: inspired by how other games stage a winning kill, never copied (no names, shots, art or sounds of
theirs).

## Research, in short

The full note is in the vault: `Research\Finishers.md` (sources and clips to watch are listed there; nothing was saved
from them).

- **Blade Ball:** a cutscene on the kill that wins a round, the last one of a 1v1 standoff. The loser is its target.
  Ordinary kills only get a small kill effect. A finisher is a separate, very rare item on top of a top-rarity weapon.
  No skip was found. It fills the gap at the end of a round that is there anyway.
- **Valorant:** premium skin lines have a finisher at their top upgrade level. It plays on the last kill of a round,
  inside the fixed post-round window, so it never delays the next round. It is an effect in the world round the
  victim. The killer keeps their own view. Since 2025 the player who dies to one gets a cinematic camera of it,
  partly because the plain view misbehaved and the effects were too busy.
- **RIVALS:** no cinematic finisher. Its "finishers" are kill effects on every kill (ours: `FLAIR.md`). Its only staged
  camera moment is the win screen, where the winners pose in the arena.
- **Camera craft that works:** about 2 to 3 s in all, never over 3. Each shot held long enough to read (about 0.5 to
  1 s). Cuts on an impact. Ease every move. Orbits no faster than about 60 degrees a second. Little roll, and no shake
  in slow motion. At most a flash or two. Any input skips it. Never take the camera of someone still fighting.
  Roblox has no global time scale, so slow motion has to run on local copies of the bodies with slowed effects.
- **The owner's reference (17 Nov, an X post):** a breakdown of an anime-style special move: camera blocked on a
  mannequin first, then the video, then a VFX pass with an energy glow and orb, impact smoke, a cut-in and a two-tone
  grade. From it we took ideas, never its look: the CHARGE close-up on the gun with the light gathering at the muzzle,
  a two-tone impact frame in the skin's colour, and smoke at the hit. Blocking the camera on stand-in bodies before
  the effects is how `Finisher.preview` works too.

## What ours does

### When it plays, and who sees it

| the kill | the cut | who sees it | when |
|---|---|---|---|
| the one that **wins the match** | **the full scene**, about 4 to 6 s | **everyone in the match** | at the match's end, nobody is playing. The end screen and the play of the match **wait** until it ends or is skipped |
| the one that **wins a round** (not the match) | **the payoff only**, about 1.5 s | the **killer** and the **victim** only | the 3 s between rounds (the round is over, nobody can be hurt) |
| a classic mode's last kill (Gun Game, Infection…) | **the full scene** | everyone in the match | that mode's end |
| any other kill | none (only the kill effect) | | |

The owner set this on 18 Nov: *"these big cinematic finishers are if you win the game and will play at the end of winning
the entire match"*. Each scene is a small story with full-body acting (a set-up, the action, a stillness, the payoff),
the weapon's own choreography with the skin's theme on top.
- The storyboards (19 Nov) are in the side-session notes, `finisher-boards/`: Tidecrest, the Dust standoff, Sniper,
  Shotgun, Scythe, Chicken Rocket and Minigun.
- **Built so far:** the 17 Nov cuts, about 2.9 s for the match and 1.7 s for a round, inside the old windows. The scenes
  and the waiting end screen come next, once the owner has seen the boards.

Rules:

- **Who triggers it:** the killer's skin on the weapon that made the kill must own a finisher. The killer must still be
  standing (a trade has no hero). The victim must be a player. A fall or the Shredder never plays one, because there
  is no shot to show.
- **Round finishers are only for the two of them.** The other players are between rounds anyway, but a cinematic every
  round for everyone would wear thin in a first-to-5 match. Everyone gets the big one at the end, as Blade Ball does.
- **Nothing waits on it** (the 17 Nov cuts; the match-end scenes above will hold the end screen instead). The cuts fit
  windows that already exist:
  - A round's short cut (1.7 s) ends well inside the 3 s between rounds. A round going live or a respawn ends it anyway.
  - The match's full cut starts at the kill and is over before the play of the match is due (3.5 s after the end screen
    opens, which is itself 1.2 s after the kill).
  - The end screen opens under it and shows once it ends. Respawns, rounds and the trip home are untouched.
- **Skippable:** SPACE, B on a gamepad, or the SKIP button.
- **The killcam:** for the victim, the finisher is that death's camera. Their killcam is skipped for that one death.
- **Settings:** GRAPHICS > OTHER PLAYERS > OTHERS' FINISHERS (`gfx.othersFinisher`, default on; the settings
  session's, place v602). Off skips finishers you only watch. Your own, as the killer or the victim, always play.

### How it fits the replay system

The finisher is built on the match recording and the replay player that the play-party-ranked session made
(`REPLAY.md`). There is no second recorder and no second set of bodies:

1. The server (`FinisherServer`) takes the last 1.65 s of the recording (`Recorder.recent`), cuts it down to the two
   fighters and sends it on `JankfireRemotes.Finisher`. That is about 2 KB.
2. The client plays it on the replay's **ghosts** (`Replay.makeGhost` / `poseGhost`): clean copies of each player's
   own avatar, posed by ThirdPerson with their real skin, wrap and gun hat, aiming and firing as recorded.
3. The camera uses the replay's **wall test** (`Replay.clearTo`). Every lens spot is pulled in front of anything solid
   between it and what it looks at. The side of each shot is the one with the most room.
4. Live bodies and the other screens are hidden while it plays, the same way a replay does it.

### The camera: one cut, four shots

| shot | full | short | what the lens does | the recording |
|---|---|---|---|---|
| *EYES* (High Noon) | 0.72 s | – | In place of HERO and CHARGE: the standoff. Straight in on the shooter's eyes from in front, pushing from 7.5 to 2.6 studs while the lens widens from 17 to 46 degrees. They hold their size and the world behind them stretches away (a dolly zoom). | runs at about half speed up to the shot |
| **HERO** | 0.5 s | – | Low and in front of the shooter, off to the side with more room. It pushes in and up as they line up the shot (FOV 54 → 43, a slight tilt). | runs at about half speed up to the shot |
| **CHARGE** | 0.38 s | – | Tight on the gun from beside the muzzle, looking back along it, a slow push (FOV 44 → 36). The skin's light gathers into a swelling orb at the muzzle, motes drawn in from all round. | held a breath before the shot |
| **CHASE** | 0.48 s | 0.45 s | The killing shot becomes a slug in the skin's colours, leaving its trail and the theme's bits behind. The lens rides just behind and beside it with a wide FOV punch that settles (84 → 58). It whips in from the previous view. | frozen (bullet time) |
| *WHIP* (a blade) | 0.62 s | 0.45 s | Instead of the chase: the lens whips 150 degrees round the shooter through the swing. | runs through the swing |
| **IMPACT** | 0.42 s | 0.32 s | Close on the hit, tilted, pushing in (FOV 50 → 40). An impact frame: for 0.08 s the whole picture goes two-tone, black and the theme's colour, with a soft flash. Then smoke thrown back along the shot, a shock ring and the theme's burst. That is the cut's one flash. Effects run at a third of their speed. | the victim's last moment, slowed |
| **RESOLVE** | 1.12 s | 0.9 s | An orbit round the victim of 60 to 72 degrees, eased, rising and pulling out, while the theme plays out. The finisher's name and the skin's name come in. Then a fade to black and back. | the shooter barely moving |

Around the shots:

- **Letterbox bars** slide in over 0.2 s and out at the end.
- A **colour grade** per theme (tint, saturation, contrast) eases in.
- **On screen:** the finisher's name, the skin's name, and SKIP. No other words.

### The finishers

Each finisher belongs to a skin set. The skins that own one are that set's high-tier pieces (and the VIP Ducky set). All
eight are built: the first three on 17 Nov, the other five in the second pass the same day.

| finisher | set | skins that own it | the theme |
|---|---|---|---|
| **Ascension** | Seraph | Seraph Rifle | A column of gold-white light falls on the victim. Two big emblem wings open behind them (see "The wings" below). They rise into the light and go to white. A gold halo settles over the head, feathers drift down, and they end in a burst of feathers. |
| **Hellgate** | Infernal | Infernal Rifle | Seven glowing cracks race out across the floor from under the victim. A pit opens with a molten rim. Flames, embers and smoke climb out. The victim tips forward and sinks into it, burning dark. A last gout of fire, and it seals over. |
| **Splashdown** | Ducky (VIP) | Bubble Bath, Wish Duck, Ribbon Duck | A giant rubber duck in the VIP set's look drops out of the sky: rubber yellow, an orange bill, a pink bow with a gold star clip. It stretches as it falls and casts a real shadow. It squashes on landing in a burst of soap bubbles and a pink ring, wobbles, quacks, then pops into bubbles and gold sparkles. |
| **High Noon** | Dust Drover | Dust Drover, Iron Horse | Its own shot list: the EYES standoff zoom instead of the hero and charge shots. Then the victim drops in the dust, a dust devil turns off to one side, a tumbleweed of thin dry sticks rolls through, and a low sun glares behind. |
| **Inkfall** | Tidecrest | Sakura (a blade: the WHIP cut) | One black ink-wash brush stroke is drawn across the victim in the slowed impact, with ink thrown off it. They drop to a knee and come apart into sakura petals while the stroke fades. The grade is nearly monochrome. |
| **Warp Out** | Star Drover | Star Drover, Streamliner | A teal hard-light ring of 28 glowing segments spins open behind the victim. Star streaks rush out of it past the lens. The victim is pulled back through it, and it snaps shut in a ring burst. |
| **Lantern Light** | Witching Hour | Pumpkin Patch | A giant ribbed pumpkin rises out of the floor round the victim. Its carved face (triangle eyes and nose, a zig-zag mouth) lights up from inside and flickers, and smoke curls off the stem. Then it sinks back down in a puff. |
| **Starchart** | (a lone skin) | Triangulum | Stars light on the victim's joints one by one and the lines of their figure draw between them. The body fades, and the constellation rises into a field of sparkles and goes. The grade is a night blue. |

**The wings (second pass).** The first cut's wings were a fan of thin rounded blades. That is a look the owner had
already rejected for the Seraph guns, as "plucked chicken" wings. The rule they set after about nine wing rounds is
classic emblem wings: one smooth curved leading edge sweeping to a point, with 4-5 long feathers with crisp pointed tips
stepping down underneath, white with gold trim.
- The silhouette follows the owner's side-wing rifle reference, nothing else of it.
- The wings are built in Blender as one curve profile a side, extruded and bevelled: `tools/roblox/finisher_wings.py`.
  - Five pointed feathers fan from one wrist, each 11 degrees further down and shorter than the one above.
  - Behind the white silhouette sits a slightly bigger copy of it as the gold rim (Neon in the game), with a gold line
    along each feather.
- They are uploaded once (model 90841956601094) and kept as MeshParts in `ReplicatedStorage.JankfireFinisherKit.Wings`.
- They open from folded down the back to spread wide and raised, at 1.3x size (about 9 studs a side), and beat once.

![the wings, Cycles preview](finishers/wings_preview.png)

**Which skins qualify.** Each high-tier skin owns its set's finisher, and the VIP Ducky set owns one. The high tier
today is:

| | skins |
|---|---|
| built | all 12: Seraph Rifle, Infernal Rifle, Bubble Bath, Wish Duck, Ribbon Duck, Dust Drover, Iron Horse, Star Drover, Streamliner, Sakura, Pumpkin Patch, Triangulum |

These are all 12 high-tier skins in `SkinSets` (the gun models session checked the list, 17 Nov). The Lantern Light and
Starchart ideas come from that session's special-skins sheet. The gun models session will say when a new skin
ships as high tier.

### The victim's body

At the impact the victim leaves the replay's control: no gun, no walk cycle, no third-person pose. The theme then
moves them: lifted, sunk or squashed, tinted with a Highlight, and faded at the end.

Their body reaction comes from Studio's prompt-to-animation tool (`generate_animation`), following the owner's rules:
4 takes a clip, the best kept. There are eight clips (`Finishers.ANIMS`), one per finisher, each 2.5 s, made on 17 Nov.
The first three:

| clip | finisher | the prompt's idea | kept | why |
|---|---|---|---|---|
| `lift` | Ascension | struck, then rising onto the toes with the arms spreading wide and the head back | take 4 (120752615367600) | the widest arms and the clearest head-back. Take 3 was close; 1 and 2 kept the arms by the head or on a hip |
| `kneel` | Hellgate | struck, staggering back, down onto both knees, slumping forward | take 3 (102848812527442) | kneels and hunches forward. Take 4 collapses flat (nothing left to sink); 1 and 2 crouch with the arms out |
| `shield` | Splashdown | struck, stumbling back, looking straight up in fear with both arms raised | take 3 (99441068703478) | the face turned up at the falling duck, both arms high. The 4th take (timed out, no id) shields with the head down, so the face is lost |

![the twelve takes held at 2.2 s](finishers/reaction_takes.jpg)

The second pass's five got their own clips the same afternoon (17 Nov, about 14:30 to 15:30 UTC), one call at a
time, 4 takes each:

| clip | finisher | the prompt's idea | kept | why |
|---|---|---|---|---|
| `spinfall` | High Noon | shot in the shoulder, spins half round and falls back to the ground | take 1 (80430806221753) | the clearest turn before the fall, and it ends down on the ground (a duel's fall). Its call timed out, so the clip had no id: it was exported from Studio and uploaded as an Animation |
| `bowdown` | Inkfall | stands frozen after the sword cut, then sinks to one knee and bows the head | take 1 (108121066232094) | one knee down, head bowed: the still beat a blade finisher wants. The other three came from timed-out calls with no id |
| `pulled` | Warp Out | yanked backwards off the feet as if by a rope round the waist, arms reaching forward | take 3 (122059547987683) | thrown back off the feet with the arms out toward the lens, so the ring visibly takes them |
| `cower` | Lantern Light | looks up in fright, stumbles back, crouches low with both arms over the head | take 4 (137185623825862) | the lowest crouch with both arms over the head. Take 3 stays standing; 1 and 2 hunch or twist |
| `starpose` | Starchart | struck, rises onto the toes, arms and legs spread wide like a star, head up | take 4 (125088229863050) | the widest arms and legs, so the stars on the joints make the clearest figure. Take 3 is close; 1 and 2 bend the arms |

![the second pass's takes side by side](finishers/reaction_takes2.jpg)

The generator was slow all day: about half its calls timed out. A timed-out call sometimes still leaves a clip in
`ServerStorage.RBX_ASSISTANT_ANIMGEN` with no id. To use one, export it (`SerializationService:SerializeInstancesAsync`
and base64, read in slices under the MCP's 100,000-character result cap), save it as an .rbxm, and upload it through
Open Cloud with `assetType = "Animation"`.

**Checked in Play (place version 647).** Each of the five previews (High Noon, Inkfall, Warp Out, Lantern Light,
Starchart) loaded its own clip (length 2.47 s, so the asset loaded) and played it on the victim. Each ended cleanly in
2.8 to 3.0 s, with no ghosts left behind and no errors from the finisher code.

The clips play at 1.6 times their speed (a third of that through the slowed impact), so most of each clip fits in the
cut. A clip with no id falls back to a code-only shove back and tilt. The shooter is never animated by a generated
clip, because the tool can't hold a weapon. Their gun pose is ThirdPerson's, as recorded.

### Cheap on phones

- Client-only parts and particles, at most a few dozen parts and about a dozen emitters per finisher.
- Particle counts follow the settings page's particle amount and drop to 60% on a phone.
- No depth of field and no bloom changes. The only screen effect is one ColorCorrection on the camera.
- The effects use the VFX pipeline's approved sprites (feather, spark, flame, smoke, bubble, heart, ring, glow,
  sparkle). Nothing new was uploaded.
- Removed on the spot at the end or on SKIP.
- **Scene sets are built ahead (20 Nov).** A scene's set, its kit town and the onlookers used to be built in its first
  frame (a 97-99 ms hitch). Now the server sends `{ kind = "warm", scenes }` to everyone in the match. It goes out in
  the gap after a round that leaves a team one win from the match, and at a classic mode's start. The scenes are the
  ones the skins its players wear own. Each client builds those sets then, about 120 boxes or 40 town pieces a frame,
  parked at the scene's spot far off every map, and fetches their clips and sounds (`FinisherScene` `Scene.warm`).
  `Scene.start` takes the parked set as it stands. Going home drops an unused one (`Scene.unwarm`).
- **Nothing pops in (27 Nov).** The owner: "Things pop in because it renders as the clip plays". The fix uses
  `CineKit.prewarm`; see PERFORMANCE.md, "Films: nothing pops in".
  - **Scenes.** As soon as a scene's set is built ahead, `prewarmScene` in `FinisherScene` (High Noon) and
    `FinisherPro` (Tidecrest) preloads everything the scene draws or plays:
    - the set and its town, including the onlookers' clothes, and Tidecrest's blade kit;
    - the clips;
    - the cue sounds from the library, and the music bed.
    The sets stand far off every map, so ZoneCull has nothing to keep. A scene nobody warmed (a Studio preview)
    runs the same preload behind the film, never as a frozen frame.
  - **World finishers.** They have no lead: they play the frame a round is won. `FinisherClient` loads
    `FinisherWorld` 4 s after joining instead of on the first one, and its load preloads its pictures, the four
    `WF_` pack templates and every sting.
  - **Mesh detail.** Every mesh in TideWaterfall, TidecrestKit and HighNoonTownA is `RenderFidelity` Precise, in Edit
    and in their builders. A game script can't change it at run time.
  - **Fetched is not drawn.** The frame check (30 fps, first scene of a fresh Play) found Tidecrest's katana and sheath
    coming in 5-6 frames into the first shot, with the preload or without it. They were placed and fetched from frame
    1, but cloned into the workspace on that frame, and a mesh is only built for drawing once it is in the workspace.
    `Pro.warm` now parks the kit's two models in the warm-up stage under the set's floor (`parkKit`), and `propKit`
    takes those, so they are there from frame 1 (Studio v1603). The set itself never had the problem: it was parked.
  - **The first frames (27 Nov, Studio v1616):**
    - The bodies were pale for 2 frames on a game's first scene, because their looks were not drawn yet. The scenes'
      warning now parks a copy of every player's look under the stage (`parkBodies`). A preview parks its stand-in
      0.4 s before the film.
    - The last mis-lit frame came from the night light being put on in that frame. Scenes now open on 3 black frames.
    - High Noon's victim was hidden under a third-person gun drawn on the copy. A scene now deletes those pieces and
      untags the copy as it takes it.
    - Sheet: notes `finisher-boards/finisher_first_frames_before_after.jpg`.
  - **Checked (Studio, 30 fps, fresh Plays, `vid_all.py` + `popscan.py`):** no pop-in inside any shot of Tidecrest or
    High Noon. The scan's local jumps are the films' own blade streaks and flashes, the same with and without the
    prewarm. The eight world finishers on a standing dummy, the first ones of the game: 2 local jumps in 27 s, both
    at High Noon's own ricochet flash. Sheet: notes `finisher-boards/finisher_popin_before_after.jpg`.

### Selling and showing it

A finisher comes with its skin. There is no separate purchase, unlike Blade Ball, so it raises the value of the high
tier (as Valorant's top level does).

The shop shows it (the shop session, place v603):
- A **FINISHER** pill in the finisher's colour on every card of a skin that owns one: daily, deals, inventory, inspect,
  and the set and VIP pack rows. It comes from `Finishers.forSkin(skinId)`. The skin's blurb names the finisher.
- **PREVIEW FINISHER** in the inspect panel calls `Finisher.preview(id, { skin = skinId })`. That plays the full cut
  in front of you, from a made-up recording of you and a stand-in. The shop's blur and tint are off while it plays.

## Where it lives

| file | what |
|---|---|
| `src/shared/Finishers.luau` | the data: `LIST` (each finisher's name, set, skins, theme, colours, grade, victim clip, `built`, an optional own shot list `cut`), `BY_SKIN`, `ANIMS`, the shot lists `CUTS`, `LEAD`, `FRESH`, `forSkin`, `cut`, `length`, the pure `decide` |
| `src/server/FinisherServer.server.luau` | the kill and round hooks, the clip cut to two, the remote, the Studio test hook |
| `src/client/Finisher.luau` | the player: ghosts, the shots, the wall test, the overlay, the grade, SKIP, `preview` |
| `src/client/FinisherFx.luau` | the slug, the charge, the smoke, the kit wings (`kitWings`, `placeWings`) and the eight themes |
| `src/client/FinisherClient.client.luau` | the remote, stopping on a round or a respawn, the settings row, the test attribute |
| `Recorder.luau` (small) | `Recorder.recent(fighter, secs)` |
| `Replay.luau` (small) | exports `decode`, `makeGhost`, `poseGhost`, `eyeOf`, `clearTo`, `hideLive`, `ghostFolder`; a ghost may be built from a given body (`info.template`) |
| `tools/roblox/finisher_wings.py` | the emblem wings in headless Blender: the curve profile, the gold rim and lines, a Cycles preview |
| `ReplicatedStorage.JankfireFinisherKit` | the uploaded wing MeshParts (`place/ReplicatedStorage/JankfireFinisherKit.rbxm`) |
| `ReplayClient.client.luau` (one line) | no killcam while a finisher is that death's camera (the player attribute `Finishing`) |

### A scene made by a professional animator (Tidecrest, 26 Nov 2026)

The owner had Tidecrest's cutscene remade by a pro animator: two R15 KeyframeSequences (the katana and the sheath on
their own tracks), a per-frame camera, a blade-stretch curve, as one `.rbxm`. The original stays in the vault
(`Exports\Tidecrest cutscene (pro animator)`), never in git. `FinisherScene` hands any scene that has a
`FinisherProData_<id>` module to `client/FinisherPro.luau` (the same calls: can, warm, start, step, hitNow, grade,
barsIn, stop).

| file | what |
|---|---|
| `src/client/FinisherPro.luau` | plays the take on the two real avatars: the clips (killer 107553046720755 = his take with the run replaced, see below; his own 131612410895094; victim 130332889571388), the roots held still and grounded on each body's own feet (his floor is 2.78 under his origin), the shown katana and sheath riding invisible proxy joints the take moves (`Katana` off the right hand, `Sheath` off the hips), a sheathed blade held to the real sheath, the long blade aimed at the real face at THE TIP, the lens held to the real bodies' points per shot, the time ramps, the shake and kicks, the sounds; `TUNE` holds our own per scene |
| `src/client/FinisherProFx.luau` | the ink and petals on his frames (glints, action lines, the blade's trail, speed lines, dust, the sweat bead, ink afterimages, the two-tone frames, the ink stroke and splats, the body coming apart into petals) |
| `src/client/FinisherProData_inkfall.luau` | GENERATED: the lens, shots, ramps, anchors, blade stretch, the stock rig's body points |
| `tools/roblox/rbxm_read.py` | reads a binary `.rbxm` as plain Python (nothing in it runs) |
| `tools/roblox/kfs_to_rbxmx.py` | one KeyframeSequence out as `.rbxmx` (then Rojo to `.rbxm`) to upload as an Animation |
| `tools/roblox/tide_pro_scan.py` | his take on the katana package's own rig by forward kinematics: body points, feet, sheathed frames |
| `tools/roblox/tide_lens.py` | our lens over his camera, the cuts, the speed ramps (17.2 s with them; 10.6 s as delivered) |
| `tools/roblox/tide_run_splice.py` | his run (frames 96-130) replaced by a coil and a dash from the bought katana pack's mocap; writes a whole new take `.rbxm` (vault only) that the other tools read in place of his |
| `tools/roblox/tide_pro_data.py` | writes the data module from the take, the scan and the lens |
| `tools/roblox/tide_fk_render.py` | renders his take offline in Blender (his camera or ours, a plain stage or our set) |
| `tools/roblox/tide_waterfall.py` | the night waterfall set (chunky kit + `tide_waterfall.json` for the falls, mist, foam, lanterns, moon, water) |
| `tools/roblox/tide_water_tex.py` | the falls' streak textures and the ripple ring (our own, drawn from noise) |
| `tools/roblox/tide_set_import.luau`, `tide_kit_import.luau` | (Edit) build `JankfireFinisherSets.TideWaterfall` and `.TidecrestKit` |

Rebuild after a change: (`tide_run_splice.py` ->) `tide_pro_scan.py` -> `tide_lens.py` -> `tide_pro_data.py`; then push
the data module (and upload the spliced killer with `kfs_to_rbxmx.py` + Rojo if the splice changed).

**The coil and the dash (27 Nov 2026).** The owner sent an anime still (a swordsman crouched very low before a dash, his
back foot huge in the foreground) with: "can you replace the run with this? try to recreate it including effects
rotating angles strong leg perspective" and "instead of lightning, theyre petals!". Only the shot language is taken.
- **The body** stays mocap, never hand-posed. The killer's frames 96-130 blend into the bought katana pack's
  `DashHeavy`, played from its half crouch down to its deepest frame. That frame is a deep kneeling lunge: the torso
  pitched 42 degrees over the front knee, the back knee low, the back foot raised behind with its sole to the lens.
  He holds it coiled, then the clip's own push-off flings him down the lane. The hips cover his run's 15.6 studs in
  10 frames, from 2.5 studs a frame off the plant down to his run's 1.13 by frame 130, where his PASS takes over.
- **Retargeting fixes:**
  - On our rig's longer legs the back knee meets the floor first and the front foot hangs 0.6 over it. A two-bone
    solve plants the front foot, bending the hip and knee in the leg's own plane.
  - The crouch's hands sit at the front of the left hip (an iai grip), so the drawn blade is laid back along the
    left side, the line a sheathed sword makes.
  - The sheath is spared 60% of the hips' pitch. Pitched with them, it stuck out behind like a tail.
- **The lens:**
  - **THE COIL** is an 84-degree lens a stud off the raised back foot, just over the floor, behind his left side.
    The sole is huge low on the right, his body leans away on the left, the victim is small down the lane. It swings
    24 degrees round the foot as he sinks, at 0.42-0.27 speed.
  - **THE LAUNCH** snaps to 1.3 speed. The lens whips after him off the plant, then chases him low on his left.
- **The owner's notes, round 2 (27 Nov, commit 49a1eb7; first saved in place v1472):**
  - The draw and the sheathe slide the blade through the sheath mouth on any body. `FinisherPro.propsAt` and the
    data's `slides`/`relKS` do it: in those windows the sheath rides the blade.
  - THE TIP's long blade shows (the tip point uses the stretched blade's real curve height) and turns flat to the lens.
  - The coil no longer plays the pack clip's 180-degree hip spin. The joints are smoothed, the blade swings round
    outside the body, and a declip pass turns the blade out of the body on any frame.
  - The dash is a flash-step, with an impact frame on the sole-to-lens beat and a hard cut to the blitz.
  - The slice into the slicing impact frame is quicker.
  - THE PATH is a wide shot with pink petal afterimages (`Fx.petalGhosts`).
  - The ink stroke runs in the slash's own direction. The scene is 16.8 s.
- **The owner's notes, round 3 (27 Nov, commit 84297a2, saved v1486):** the left hand carries the sheath through the
  draw and the sheathe (data `sheathHand`/`relLS`); THE PASS is cut and the flash-step runs from f120 to the slice;
  hit-stops are data `holds` (f119.3, 139.3, 207.3) with a real-time shake; `fadeOccluders` hides accessories between
  the lens and the shot's point. The scene is 15.64 s.
- **Round 4 (27 Nov, main on the round-3 film):**
  - The falls' lips are rows of rounded boulders (`lip_row` in `tide_waterfall.py`) instead of flat bevelled slabs,
    and the game's neon lip bars are gone. The big cascade boulders sink into the pool, with half-drowned stones round
    their feet. The curtains end 0.6 studs under the water, so no flat end shows; foam and spray sit on the surface.
  - The pool is opaque (it showed its bed through the glass) with a `PoolSurface` ripple texture
    (`tide_water_tex.py --surface`) that `FinisherProFx` drifts. The overlapping water and bed boxes (z 18-20) and the
    moon road's glints and sheen (one shared height) no longer share space. Glints that overlap each other sit on
    levels 0.03 studs apart (`glintLevel`). `PolishBackup.ZFight` on the set: 0 hits. Set kit v4 73667421382506.
  - The falls' bottom attachment is parented before its world position is set. Set first, it kept the bottom as an
    offset from the top, so every curtain ran from its lip out to "top + bottom", nearly flat, and read as a dim
    smear or a bright band. This bug was in the builder from the start.
  - The petal afterimages are frozen at f122/125/128/131 (the dash slows from 2.4 to 0.7 studs a frame, so the f135
    copy stood inside her to the slice). Each copy, petal or ink, shows only once she is 2.6-4 studs clear of it
    (`clearOf` on the take's own path). It is also hidden while its outline overlaps hers on screen, in front of her
    or behind (`coverOf`). The ink copies stand 3.5 and 7 studs back along her path instead of a fixed 1.6 frames.
  - In Studio v1548; the pool's ripple crests doubled after it (see-through 0.5, tint 190/205/235: the night dims a
    texture with its part, and at 0.72 they only showed in the brighter lenses), v1553. Film: notes
    `video/tidecrest_katana_finisher_round4b(_small).mp4`. Sheet: `finisher-boards/tidecrest_round4b_before_after.jpg`.
- **Round 5, the slash (29 Nov).** The owner sent a slash clip: "This is the dynamic and perspective I wanted for the
  slash can we retry it like this but instead of daggers it's our katana?" We took its camera language, not its look.
  The dash-slash (take f120-144) is four shots (`tide_lens.py` spans 5-7):
  - **THE RUSH** is the victim's view. She vanishes off the coil. A lens a hand off the floor at his feet pans the empty
    lane and the pool round to face her (f120-127, 0.3 speed), rising to his eyes. She shows far off and rushes straight
    at it. `FinisherPro` hides his body (`sc.vHidden`, LocalTransparencyModifier; `fadeOccluders` keeps his
    accessories hidden) for THE RUSH and THE SLICE. While he is hidden, his dust is off (it covered the low lens) and
    `twoTone` skips his outline.
  - **THE SLICE** is the hit-stop (0.3 s, `HOLDS` 140.0): the take's f140 blade, with the lens 0.4 studs off its outer
    half at [3.0, -0.4, -27.6], roll -30, fov 80, anchored on her right hand (`kRH`). The katana is the frame's main
    shape, a thick diagonal through the middle, with her body cropped behind. The lens was found by a grid search over
    position, aim, roll and fov on the take's own blade. The first lens (0.6 studs, the far side) had her arm over the
    blade. The hold shows the colour frame for 0.17 s, then the ink frame and its inverse (`burstLines` from f140).
  - **THE WHIP** (f141): her body fills the lens, which is flung back and up the lane to watch her land, small.
  - Cues: swings at 127/136/138, `round_end` and the sakura hit at 140. Shake RUSH 0.6 / WHIP 1.8, bump at 140.
    The scene is 16.74 s. Offline previews: `tide_fk_render.py --timeline=<lens json> --hidev=120-141`.
  - In Studio v1657 (push F). Cold-run film at 60 fps, worst frame 36 ms, prewarm 81 assets in 0.29 s.
  - **The ribbon off at the cut (push H 98243031831582, with the film stamp; G was never applied):** the v1657 film showed the sakura ribbon lying over the
    whole colour hit-stop. THE SLICE's lens sits on the blade's own path, so the trail's last half-second ran through
    it. The trail now ends at f139 (it still sweeps the rush as she swings) and is cleared on the cut (`Trail:Clear`).
  - The pale frames out of the ink are the scene's designed white flash (`Finisher.luau`: a hit ending sets `flashT`,
    0.45 to clear over 0.15 s), not a renderer lag.
  - **Trap, the recorder:** Studio empties `tmp-capture-storage/mcp` when Play stops. Copy a `video_capture` MP4 out
    before you stop Play. The first slash film was lost this way.
  - **Trap, focus:** Studio renders ~15 fps when it is not the foreground window. If another app (a busy Chrome)
    takes focus back within a second, the film comes out at ~13 fps. Check the scene's mean frame time in the trigger
    call (16.7 ms is 60 fps, 66.7 ms is throttled) before keeping a take.
  - **Films without focus (8092e10):** play the scene slowed (workspace `FinisherSpeed` 0.22; `FinisherProFx`
    `slowKnob` slows the set's beam flow, particles and trails with it) and stamped (workspace `FinisherStamp = true`:
    `Finisher.luau` draws the scene time in ms as 16 bits after a white marker, 10 px squares in the bottom bar's
    corner). Studio's unfocused ~13 fps then holds ~59 frames per scene second. Record in segments that end on shot
    cuts (`FinisherFreeze` holds the cut while the capture is swapped). Dump the frames with `vid_all.py <mp4> <dir> 100`,
    then `film_stamp.py pick` takes the nearest stamped frame for each 60 fps output frame, with the corner blacked.
    Its Blender mode lays a normal-speed take's own sound under the frames.
  - First run (v1685, push I 105549666587576): speed 0.25 in three segments, 1602 stamped frames, a median 9 ms apart.
    Studio had focus that time, and a normal-speed take ran at 60 fps in game, but video_capture still encoded only
    30 fps: the recorder itself tops out near 30. Checked against that real-time take:
    - the falls' flow matched (frame-to-frame change in the falls crop, slowed/real 1.01);
    - the hit-stop and ink frames matched;
    - the pink petal ghost behind her in the rush's last ~0.15 s (9.50-9.65 s) mostly renders pale grey and
      see-through in the slowed take, where the real-time frames show it solid pink. Its fade is on scene time, so
      the likely cause is the ghost's Highlight being drawn per real frame. Not resolved.
  - Traps from that run:
    - The stamp at the bottom covered the name card's rule (same rows), so it moved to the top bar (in git after
      v1685; Studio still has the bottom one). That film's last-shot corner was pasted from the real-time take.
    - The black lead counts frames (3), so a slowed run shows 2 more frames than a 60 fps player sees; `pick`
      blacks scene t < 0.05 (`--lead`).
    - The hub's cream floor in the corner after the scene read as an all-white stamp (65535): rejected.
- **The effects (FinisherProFx `coilAndDash`):**
  - petals gathering into a slow swirl round him as he sinks, on take time so the slow motion slows them;
  - a gold glint along the blade at the held breath;
  - on the launch: the swirl blown out and back, a ring of ink lines and a dust kick off the plant;
  - a stream of petals left hanging down his path;
  - speed lines in paper and sakura.
`Finishers.SCENE_ON.inkfall` stays false until the scene is judged ready; in Studio the workspace attribute
`FinisherSceneTest = "inkfall"` plays it anyway (`preview:inkfall:full:<userId>`).

**The finisher as the victory scene (27 Nov 2026).** The owner: "if you win with a team and multipple people have
different finishers, the person who did the best has theirs play against the enemy best because weapon finishers are
usualy duels". The victory scene (its own code) ranks the players and calls `server/FinisherVictory.luau`, which
FinisherServer fills in:
- `FV.finisherOf(player, m)` gives the scene finisher a player would bring (several equipped: the weapon with the most
  kills this match). Only finishers with an in-game scene qualify. The others replay a recorded kill, and there is no
  kill between the two best.
- `FV.play(m, best winner, enemy best)` sends it to the match and holds the end screen on `m.finisherUntil`. If it
  returns false, play the default scene.
- The victory scene uses the same two through `Matches.endFinisher.pick(p, m?)` and `.play(m, killer, victim)`.
  These are set by FinisherServer, so there is no load order to wait on. A failed play keeps the caller's
  provisional `m.finisherUntil`.
- `Matches.victoryLive = true` (set by VictoryServer at load) or `FV.ON` turns off FinisherServer's own cut on the
  match-winning round (no world finisher there either) and on a classic mode's end. Until then that old cut still
  plays, so no match ends with neither.
- Studio test: `JankFinisherTest("victory", player, dummy, skin?)` plays it on a training dummy.

**To add a finisher:**
1. Add a row to `Finishers.LIST`.
2. Add a theme to `FinisherFx.THEMES`: its slug look, flash and smoke colours, orbit, sounds, and `impact` / `resolve`
   functions. Add `impactStep` if it moves during the impact, and a row `cut` if it needs its own shots.
3. Set `built = true`.

The shot lists are shared. A theme only says how its orbit moves and what happens in it.

## Testing alone (Studio)

- `ServerStorage.JankFinisherTest`:
  - `("arm", player, skinId, "full" | "short", all?)`: the player's next kill plays that skin's finisher.
  - `("kill", player, n | name, weapon)`: kills a training dummy through `Fight.hurt`.
  - `("decide", t)` and `("state")`.
  - `("round", player, "full" | "short", skin)`: the match path. It runs the real round handler (the function
    `Matches.onRound` calls) on the player's real match and their real last kill in it. Start with
    `JankMatchTest("ghost", pad, nil, secs, player)`, then record and kill a dummy.
- Recording a test kill: `ServerStorage.JankReplayTest("record", player)` first (the training hall, every dummy
  recorded), then arm, then kill.
- The player attribute `FinisherTest`:
  - `preview:<id>` or `preview:<id>:short`: the cut, staged in front of you;
  - `stop`;
  - `warm:<sceneId>` builds that scene's set ahead, as the match's warning does (the workspace attribute
    `FinisherWarm` says when it is ready); `unwarm` drops it. The player attribute `FinisherProf` (Studio) breaks the
    scene's start down in ms: ghosts, set, look, bodies and the first steps.
- Workspace attributes for photos:
  - `FinisherSpeed`: 0 to 1, slows the whole cut;
  - `FinisherFreeze`: holds the cut at that many seconds.
  - The player attribute `FinisherT` shows where the cut is.

## Tested (17 Nov 2026, place version 617)

**A real kill, end to end.** In the training hall:
1. `JankReplayTest("record", p)` started recording me and every dummy.
2. `JankFinisherTest("arm", p, "ar_infernal", "full")` armed the finisher.
3. `JankFinisherTest("kill", p, "Dummy", "ar")` killed a dummy through `Fight.hurt`.

The server cut the clip to two, the remote carried it, and the client played the full cut. Nothing in the output.
Afterwards the camera was Custom again, and LoadoutOpen and `Finishing` were back to how they were.

**Previews.** Ascension and Splashdown went through `Finisher.preview`, the path the shop uses.

**Photos.** The frames were held with `FinisherFreeze`. Captures of a cut that is moving kept timing out.

![Hellgate](finishers/hellgate_strip.jpg)
![Ascension](finishers/ascension_strip.jpg)
![Splashdown](finishers/splashdown_strip.jpg)

## Tested, second pass (17 Nov 2026, place version 624)

**All eight run clean.** High Noon, Inkfall (the blade's WHIP cut), Warp Out, Lantern Light, Starchart and Ascension
with its new wings each ran as a preview, at normal speed, end to end:
- Each reached its full length (2.78 to 2.88 s).
- No errors.
- `Finishing` cleared, and the effects were removed.
- The most effect instances at once: 14 (Inkfall) to 97 (Starchart).

**The match path.** The setup was a real match from `JankMatchTest("ghost", "1v1", nil, 40, player)` with me on team 1,
the Recorder on, and a real kill of a training dummy. Then the round handler that `Matches.onRound` calls ran on that
match:
- "full" sent Ascension's full cut to everyone in the match, and my client played it to its end (2.9 s).
- "short" sent Hellgate's short cut to the killer.

Below this test sits the same `Finishers.decide` and the same clip, remote and player as a real round.

**Not proven: a round won by killing a real second player.** `Matches.onRound` only fires then, and one tester can't
make that. A Studio solo test has no second player:
- the lobby's stand-ins are display models, not fighters;
- the classic modes' test "ghosts" die outside Fight.

It needs Studio's **Test > Clients and Servers** with 2 players, which the owner can run (the MCP only starts solo Play),
or a live server with two accounts. The wiring is two lines: `Matches.onRound(fn)` and `Matches.onEnd(fn)` in
FinisherServer.

**The preview's facing: fixed.** In the first photos the preview's HERO and CHARGE shots showed the shooter from
behind; real kills showed the front. The aim flag was set on the preview's made-up frames (a real recording had it
off). It is now off, and the v629 photos show the shooter's face (the Ascension strip's first frame).

**Fixed after the second pass's first photos (place v629):**
- **Lantern Light's carved face** stuck out of the pumpkin as small prisms and faced the shooter, so the orbiting lens
  saw it side-on. It now lies flat in the surface and turns toward the lens.
- **Inkfall's ink stroke** didn't draw: the streak sprite runs the wrong way for a Beam. It now uses the beam texture.
- **A blade's preview** stood the stand-in 16 studs away; it is now 5.
- **The skin's name** is missing under a finisher whose skin isn't in a set (the Triangulum). The name now comes from
  the skin id.

**The strips** (held frames, place v624 to v629; Studio was minimised for an hour in between):

![Ascension](finishers/ascension_strip.jpg)
![High Noon](finishers/highnoon_strip.jpg)
![Inkfall](finishers/inkfall_strip.jpg)
![Warp Out](finishers/warpout_strip.jpg)
![Lantern Light](finishers/lanternlight_strip.jpg)
![Starchart](finishers/starchart_strip.jpg)

**Not tested yet:** a real phone.

**Sounds:** the cut uses recordings already in the game: the gun and the skin's own fire layer, photoin, hit,
round_end, reverse, boom, death, squeak, blub, quack, bigpop and bloop. Each finisher's own layer is for the sound
session.
