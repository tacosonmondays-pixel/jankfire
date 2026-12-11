# HOLLOWFRAME

The owner's real-time, third-person modular mech fighter, built as a mode inside JANKFIRE (11 Dec 2026).

The owner asked: "Can we try building this within jankfire? Same thing download what you can we will build the rest?"

- **Source of truth:** the owner's design bible, `HOLLOWFRAME_Developer_Design_Bible.pdf`, in the vault's `References/hollowframe-11dec/`. Page 14 is the hand-off brief.
- **Concept boards:** the bible's concept boards are only a feel for the vibe. They are never traced, uploaded or put in git. Nothing from any other mech game (names, art, UI) goes anywhere.
- **Milestone 1:** the bible's vertical slice. It has six steps, each checked in Studio before the next. The rest of the bible (122 parts, ranked, other modes) waits until the owner has played the slice.

| Step | What | State |
|---|---|---|
| 1 | Rig and socket convention | verified in Studio (11 Dec, 859dd116) |
| 2 | Three part families (light, medium, heavy), registry and validator | verified in Studio (11 Dec, 859dd116) |
| 3 | Movement, camera, energy and heat | verified in Studio Play (11 Dec): medium and all-heavy builds measured |
| 4 | Assault rifle and missile pod, lock-on, damage, stagger | verified in Studio Play (11 Dec): rifle, salvo, lock, targets, sparring machine |
| 5 | Assembly screen, save and load, training arena | verified in Studio Play (11 Dec): pick, stat changes, paint, APPLY, save; MODES card is written but stays hidden while the flag is off |
| 6 | 1v1 test, touch, gamepad, limits | checked in solo Studio Play (11 Dec): two starts, pad menu, touch drawn, sparring machine; a real phone, a real pad and two players still to test |

### Paused (owner, 11 Dec 2026)

The owner asked for the mechs to be built in Blender and judged by critics against Gundam and Super Mecha Champions, and said: "If we can't get solid mechs we'll pause this project and come back to it". The Blender medium mech (`tools/roblox/hollow_models.py`, commits 6efb4258 and 5396b28d) scored 6/10 from both critics in rounds 4, 5 and 7, against a GO of 8. The owner picked "Pause it".

State at the pause:
- `PlayConfig` flag OFF: the MODES card, the arena and the assembly screen stay hidden in live play.
- In game the parts are still the placeholder blocks. No Blender mesh is uploaded or wired into `HollowRig` / `HollowParts`.
- The touch-layout fix in `HollowClient.client.luau` (321efbf4) is in git but not yet synced into the Studio place.
- Parked with the pause: main's "future tech" callout UI for the assembly screen, and the step 6 tests on a real phone, a real pad and with two players.

To resume:
- Start with a design-first pass: draw a deliberate silhouette (head sunk into a collar, one wedge backpack, weapons on the forearms where the game camera sees them), then model it.
- The open critic list and every round's sheet are in the side-session notes folder, under `hollowframe-11dec/models/README.md`.
- Build the light and heavy families only after the medium mech gets a GO.
- Later on 11 Dec there was an AI trial, then a clean-up of the Meshy takes.
  - Meshy take 1 was rebuilt as clean plates with our own parts: `tools/roblox/hollow_mix.py`, build `HF5`, commit b7c0a870.
  - It plateaued at 6.5/5.5: ahead of raw Meshy, level with r7, still short of GO.
  - The owner said "Keep paused".
  - A resume starts from that v5. The models are vault-only, at `meshy-11dec-mech/clean/`.
  - First settle its three open design calls: the boxy back from the game camera, the Gundam-cousin read, and the V back fins.
  - The notes are at `hollowframe-11dec/clean/README.md`.

## 1. Where it lives

- **Switch:** `PlayConfig.HOLLOWFRAME`. It stays `false` until the owner OKs the slice. While it is off there is no MODES card and no way in. In Studio, the `ServerStorage.HollowTest` "open" call turns it on for one test.
- **Zone:** far out on +X, clear of every map (maps run along Z near x 0).
  - `HollowConfig.ORIGIN = (30000, 400, 0)` is the training arena floor's centre, ±600 studs.
  - The hangar's floor centre is `(30000, 400, -900)`.
  - Both sit above the hub's fall line (hub Origin y 240 − 60 = 180).
  - Both are one piece, `workspace.Map.Hollowframe`. ZoneCull hides any 200+ part map child the camera is more than 250 studs from, and one piece stays shown for the whole zone.
- **Live mechs:** `workspace.HollowMechs`.
- **Scale:** 1 stud = 0.4 m on the HUD, so a 24-stud machine reads as about 9.6 m.

## 2. Rig and socket convention

Code: `src/shared/HollowRig.luau`.

A machine is an **R15-shaped tree**. It uses the same part names, joint names and joint order as a Roblox R15 body. Any R15 clip drives it unchanged: Roblox's own locomotion, our uploaded mocap, the bought packs. The owner's rule holds: bodies are never posed by hand. Only system motion is code (aim, waist twist, boost lean, thruster tilt).

Each parent segment carries the bible's named **socket** attachments. Each child segment carries one incoming **`Mount`** attachment. Assembly never hard-codes an offset:

```
child.CFrame = parent.CFrame * socket.CFrame * mount.CFrame:Inverse()     -- desired pivot = parent socket x inverse(child mount)
joint.C0 = socket.CFrame,  joint.C1 = mount.CFrame                         -- Motor6D for moving joints, Weld for fixed kit
```

- Sockets and mounts are axis-aligned with the machine in its neutral pose: X = the machine's right, Y = up, −Z = forward. This is the same as R15's RigAttachments, so a clip's rotations mean the same thing here.
- Shells (armour plates, vents, lights) are welded to their segment with WeldConstraints.

### Joints

| Joint | Parent part . socket | Child part | Kind |
|---|---|---|---|
| Root | HumanoidRootPart . RootSocket | LowerTorso | Motor6D |
| Waist | LowerTorso . WaistSocket | UpperTorso | Motor6D |
| Neck | UpperTorso . NeckSocket | Head | Motor6D |
| Left/RightShoulder | UpperTorso . Shoulder_L / Shoulder_R | Left/RightUpperArm | Motor6D |
| Left/RightElbow | *UpperArm . ElbowSocket | *LowerArm | Motor6D |
| Left/RightWrist | *LowerArm . WristSocket | *Hand | Motor6D |
| Left/RightHip | LowerTorso . Hip_L / Hip_R | Left/RightUpperLeg | Motor6D |
| Left/RightKnee | *UpperLeg . KneeSocket | *LowerLeg | Motor6D |
| Left/RightAnkle | *LowerLeg . AnkleSocket | *Foot | Motor6D |
| BackpackWeld | UpperTorso . BackMount | Backpack (booster) | Weld |
| WeaponL/RWeld | Left/RightHand . WeaponMount | WeaponL / WeaponR | Weld |

Two more attachments are spots, not joints:

- `ArmorMount` on each upper arm, for shoulder kit later.
- The weapons' `Muzzle` / `Tube1-4`.

### Rules

- **Draw once, mirror for the left.** Arms and legs are drawn once as the RIGHT side. The left side is mirrored: position x is negated and the rotation becomes M R M, with M = diag(−1, 1, 1). This is right for every symmetric primitive the kit uses.
- **Adapters.** A heavier part's `Mount` sits a little inside its own centre: arms are offset 0 / −0.3 / −0.6 in x, legs 0 / −0.1 / −0.4. That inset is the part's adapter, so any arm clears any core and any leg clears any waist. The same rule holds in Blender for the modelled parts later.
- **Who sets heights.** Legs and waist decide the standing height. The model measures its own foot line, then:
  - sizes the `HumanoidRootPart` (the collision proxy, from the knees to the neck);
  - sets `RootSocket` so the feet sit on y 0;
  - writes the attributes `StandH` (root height over the floor) and `Height`.
- **No Humanoid.** Animations run on an `AnimationController` with an `Animator`.
- **Hit boxes.** Every segment, hidden or not, is `CanQuery = true`. Shells are `CanQuery = false`. Hits read the segment's `ZONE` (Head, UpperTorso, LowerTorso, Backpack, Arm, Leg).
- **Paint.** Every piece carries a paint channel (attribute `Ch`): `primary`, `secondary`, `frame`, `accent`, `emissive`. `HollowRig.paint(model, paint)` recolours by channel. Emissive pieces are Neon.
- **Clearance.** `HollowRig.clearance(model, tol)` cuts every pair of segment boxes against each other with an exact box-box test, skipping joint neighbours.

### System motion

Code: `src/shared/HollowPose.luau`. It runs every frame after the Animator has written its Transforms (the client's `PreSimulation`, the lab's `StepAnimations`). The clip owns the legs, hips and sway. Code only aims and leans:

- the waist twists toward the aim (yaw up to 70°, scaled by the waist part's twist) and dips a little with the aim's pitch;
- both shoulders take a ready angle (28° forward, 9° out, plus half the aim's pitch), and each elbow points its forearm, so the held weapon, at the aim point;
- the neck looks the rest of the way;
- a boost leans the body into the motion around the hips (up to 16°).

`HollowPose.fk` gives every segment's CFrame through the joints as they stand this frame (a Part's CFrame lags a Transform written the same frame). `HollowPose.ready` is the clearance check in the ready pose: arms up at a point straight ahead. That is the validator's check, because a machine never stands with its arms hanging.

### Step 1 results (Studio, 11 Dec)

- All four test builds (light, medium, heavy, asymmetric arms) assemble from sockets alone. Each stands 22-23 studs (about 9 m) with its root 13 studs over the floor.
- The validator refused the overloaded build ("the legs carry 6500, the machine above them weighs 9520") and the weak generator ("the parts draw 701, it gives 480").
- Two clearance problems came up, and both are fixed in the data, not by moving parts by hand:
  - **Weapons cut 0.3-0.4 studs into every forearm.** The weapon's mount sat at its middle, so half the weapon ran back up the arm. Each weapon's `Mount` now sits near its back end, so the body runs from the fist outward.
  - **Roblox's default R15 walk and run swing the arms through the torso and thighs**, by up to 2.4 studs with a weapon in hand. A machine's arms are aim-driven (system motion above), so the clip's arm swing never shows. The sweep now checks the clips with the aim pose on top, at five aim points.

## 3. Parts, registry and validator

Code: `src/shared/HollowParts.luau` (the registry) and `src/shared/HollowStats.luau` (totals and validator). The server re-checks every build with the same validator.

| Slot | Light | Medium | Heavy |
|---|---|---|---|
| HEAD | H_L WASP | H_M CYCLOPS | H_H SENTINEL |
| CORE | C_L NEEDLE | C_M VANGUARD | C_H BASTION |
| WAIST | W_L PIVOT L | W_M PIVOT M | W_H PIVOT H |
| ARM (either side) | A_L REED | A_M BRACE | A_H RAM |
| LEGS (biped) | L_L SPRING | L_M STRIDE | L_H COLUMN |
| BOOSTER | B_L VECTOR PACK | B_M TWIN THRUSTER | B_H HEAVY ROCKET PACK |
| GENERATOR | G_L SPARK | G_M CELL | G_H FURNACE |
| WEAPON (either hand) | | WP_RIFLE ASSAULT RIFLE, WP_MISSILE MISSILE POD | |

- **What a build is:** `{ slot = partId }`. Saves store part ids only, never models.
- **Arm slots:** `ARM_L` and `ARM_R` each take any arm, so asymmetric builds work.
- **Weapons:** either hand takes either weapon.

The validator (`HollowStats.validate`) refuses a build when:

- a slot is empty or holds an unknown part;
- a part is in a slot of the wrong kind;
- the carried weight is over the legs' load ("OVERLOADED");
- the parts' energy draw is over the generator's output ("GENERATOR TOO WEAK");
- the legs are not biped (only biped legs exist in milestone 1);
- the clearance check finds segments cutting into each other past the tolerance.

`HollowStats.calc` turns a build into the numbers movement and combat use: total weight, walk / boost / quick-boost speeds, acceleration and braking, turn rate, energy capacity and refill, heat capacity and cooling, stability, lock range and time, twist, handling, recoil.

Heavy builds are slower to start, stop and turn. They also land harder and recover slower. The mass factor `wf = clamp(10000 / weight, 0.65, 1.45)` scales acceleration and braking.

## 4. Movement, camera, energy and heat (step 3)

The pilot's client drives its own machine (the server hands it the root's physics: `SetNetworkOwner`). `shared/HollowMove` is one step of the movement, run by the pilot's client (`client/HollowDrive`) and by the server for its own machines (`server/HollowBots`), so a bot moves by the same rules as a player.

| Input (keys / pad) | What it does |
|---|---|
| WASD / left stick | walk, relative to the camera |
| Shift tap / LB tap | quick boost: a burst along the move (or forward), energy + heat; in the air it kills a fall |
| Shift held / LB held | ground boost (energy a second); in the air a glide that holds most of the fall |
| Space / A | a hop off the ground, then lift while held (energy) |
| Ctrl or C / B | descend faster |
| Alt | free the cursor (to click LEAVE or ASSEMBLY) |
| mouse / right stick | aim; the camera sits over the right shoulder |

- Energy and heat are separate bars. Boosting and lifting drain energy. A dry tank locks boosting until it refills past a restart line. Quick boosts and weapons add heat. A full heat bar locks quick boosts and weapons until it cools below the resume line.
- Heavy machines feel heavy. Acceleration, braking and turning come from the build's weight (section 3). The camera's follow spring is softer for heavy builds (k = 20 - 10 x wf, wf from 6000 to 12000 weight), landings shake it by impact and weight, and boosts widen the view.
- The arena's lid is ORIGIN.y + 300: no lifting past it.
- While you drive, this client sets the arena's own light and puts back exactly what it changed when you leave. The zone stays "hub", so the hub's look would otherwise apply: indoor and dark, which made the arena read black in the first Play. HubLife leaves the light alone while `Finishing` is set.
- The game's other screens are hidden while you drive and come back when you leave.

### Step 3 results (Studio Play, 11 Dec)

Medium build (the default), measured on the pilot's client:

| What | Measured | Spec |
|---|---|---|
| walk | 30.3 studs/s | 30 |
| quick boost burst | 189 studs/s, energy -16%, heat +9% | 189 |
| lift | +49.8 studs/s up; energy 54% to 16% in about 2 s | |
| horizontal speed in the air | 25.8 studs/s (0.85 x walk) | 0.85 x walk |
| fall | capped at 150 studs/s | FALL_MAX 150 |
| landing from 122 studs | hard landing (over 70 studs/s) | |
| energy refill | about 5 s from 16% to full, after the delay | |
| physics owner | the pilot (server's check) | |

Found and fixed in that Play:
- The boost's wider view never showed. Arsenal writes the camera's FOV every frame (at Camera+2), and the drive eased from the camera's own value, so the widening never got past a fraction. The drive now keeps its own FOV value and writes it.
- The arena was nearly black under the hub's look. Fixed by the arena look above.
- At rest, the thruster flames showed as two solid yellow blocks on the machine's back. Flames are now off at rest, and a plume is a thin hot core inside a fainter, wider sleeve.
- The training start (z 420) faced the hip-height cover at z 280, so the first boost ran into it. The start is now at z 230, 90-120 studs short of the targets, with open lanes to its sides.

Second Play (same day), ground boost and the heavy build:

| What | Medium (weight 10120) | All heavy (weight 14480) |
|---|---|---|
| quick boost burst | 189 studs/s | 166 studs/s |
| ground boost top speed | 87.7 studs/s | 75.2 studs/s |
| boost to a stop after letting go | about 0.5 s | about 0.75 s |
| boost energy | about 7% of the tank a second | about 7% a second |
| boost view | 80 to 86 degrees, eased | same |

## 5. Weapons, lock-on, damage and stagger (step 4)

Each hand holds one weapon with its own ammo, rate, reload and cooldown (`server/HollowWeapons`, `client/HollowArms`).

| Input (keys / pad) | What it does |
|---|---|
| left mouse / RT | right-hand weapon |
| right mouse / LT | left-hand weapon |
| R / X | reload the rifle(s) |
| X / RB | lock assist on or off |
| G / Y | the assembly screen |

- **Assault rifle**: hitscan, 95 damage, 7.5 shots a second, 30 a magazine and 270 spare, 2.2 s reload, 0.7 degrees of spread plus bloom while the trigger is held. The pilot's client casts the shot and claims the hit. The server checks the claim: the rate, the ammo, that the shot starts near the machine, that nothing solid (`Shared.Solid`) is in the way, and that the hit point is on the target's body. Then it deals the damage. The recoil kicks the view up, and the view takes the kick back on its own, so a held trigger bobs and doesn't climb.
- **Missile pod**: a salvo of 4, fanned and staggered 0.09 s apart, 2.5 s cooldown. Missiles fly on the server. After 0.18 s they turn toward the locked machine (or fly at the aim point when nothing is locked). They burst on walls (`Shared.Solid`), on their target, or near any machine but the shooter's, and the burst's damage falls off with distance. Every client draws the same flight from the launch message, and the burst message puts the explosion where the server's missile ended.
- **Lock assist**: a machine near the crosshair (7 degrees), inside the head's lock range and in sight, fills the HUD's box over the head's lock time. Once it's full, missiles home on it and rifle shots go to its middle (spread still applies). The lock holds only while that machine stays near the crosshair. Off (FREE): both weapons go to the aim point.
- **Damage and stagger**: the segment hit picks the zone multiplier. Impact adds to a stagger meter that drains over time; when it passes the build's stability, the machine staggers. At 0 armour the machine is wrecked and its pilot respawns at a start mark.
- **Training targets**: three still machines on Dummy1-3 while anyone is in the arena, and a sparring machine on request (`server/HollowBots`). The sparring machine moves by the same `HollowMove` rules, keeps 120-260 studs away, strafes, boosts, fires bursts with lead, and fires salvos when it can see you.

### Step 4 results (Studio Play, 11 Dec)

Medium build against the training targets, 90-120 studs away:

| What | Measured |
|---|---|
| rifle, first try (lock not used by the rifle, old recoil) | 5 hits of 30; the view climbed off the target and stayed up |
| rifle, after the fixes (locked) | 30 of 30 hit, 2850 damage; the view's pitch stayed within 0.3 degrees through the magazine |
| missile salvo (locked) | 4 missiles, 856 damage to the locked target |
| server and client ammo | matched (no refused shots) |
| sparring machine | fought from 120-260 studs, strafing and lifting; took 2518 armour off an all-heavy build in 14 s |
| stagger | the meter rose under the sparring machine's fire (547); a full stagger wasn't seen in this Play |

Found and fixed:
- The recoil kick added up with nothing taking it back, so a held trigger walked the view into the sky. The view now takes its kick back on its own (fast), and bloom is capped lower.
- With the lock full, rifle shots now go to the locked machine's middle (spread still applies). Before, the lock only steered missiles.

## 6. Assembly screen and saves (step 5)

G (pad Y), or the ASSEMBLY button, opens the assembly screen (`client/HollowGarage`) while you drive. Your machine stops while it's open.

- Slots on the left. The selected slot lists its parts by family, with each part's line of description.
- A turning preview of the build you're making (a ViewportFrame with a WorldModel).
- Every stat row with its value and the change against your current build: green is better, red is worse. The validator's verdict sits under the stats. APPLY is hidden while the build fails (over load, over energy draw, a part in the wrong slot).
- Five paint channels (primary, secondary, frame, accent, lights) and 20 swatches. The preview repaints as you pick.
- APPLY sends the paint, then the build, and closes the screen. The server checks the build again and rebuilds your machine at its mark.
- Saves (`server/HollowSave`): one DataStore key a player (`JankHollowframe_v1`, `_studio` in Studio) holding part ids and paint hex codes, never models. It's written 5 s after the last change and when the player leaves. A saved build is checked again on load, and anything unknown or invalid falls back to the starter build.

### Step 5 results (Studio Play, 11 Dec)

- G opened the screen and the machine held still. Picking the heavy legs (COLUMN) showed every stat's change: armour +700, weight +1200, braking -71, turn speed -88, stability +100.
- Accent paint set to red; the preview repainted.
- APPLY: the server rebuilt the machine with the heavy legs (weight 11320) and the red accent, and the DataStore held `LEGS = "L_H"` and `accent = "c44034"` 6 s later.
- Found: the screen stayed open after APPLY, so the machine stayed held. APPLY now closes it.
- The MODES card and `PlayConfig.HOLLOWFRAME` are in, and the card is hidden while the flag is off. The card itself hasn't been seen on screen yet: it needs the flag on.

## 7. Phone, pad, two pilots and the known limits (step 6)

**Phone and tablet** (`client/HollowTouch`): the game's own touch controls are hidden with its other screens while you drive, so the machine draws its own.
- A stick appears where your left thumb lands, on the left 40% of the screen below its top 30%: walk.
- A drag anywhere else aims.
- The bottom-right block holds FIRE R (big), FIRE L, BOOST (tap is a quick boost, hold is the boost, as Shift), LIFT (hold), LOCK and RELOAD. The block shrinks on short screens: a phone held sideways is about 390 points tall.
- The HUD's weapon lines move up under ASSEMBLY and LEAVE so the buttons don't cover them.
- Tested on a desktop with the `TouchForce` player attribute; a real phone hasn't been tried yet.

**Pad**: the sticks walk and aim. LB boosts, A lifts, B descends, RT and LT fire, X reloads, RB toggles the lock, Y opens the assembly screen. The assembly screen is a menu for PadNav: the D-pad steps its buttons, A presses, B closes. It also has LEAVE THE ARENA, because the HUD's LEAVE needs a cursor.

**Two pilots**: each pilot starts on the training start, or the first corner spawn with no machine within 40 studs of it, so two pilots never start inside each other. Respawns and rebuilds pick a mark the same way. The other pilot's machine is moved by Roblox's physics replication: the pilot's client owns its machine's root. The aim pose and the boost bits travel at 10 Hz, unreliable.

### Step 6 results (Studio Play, 11 Dec, solo)
- Two starts: with a target machine standing on the training start, a rebuild put the pilot on the first corner spawn (-470, -470).
- The assembly screen's CLOSE button now frees the machine: right after it, the machine walked at 30, quick boosted to 189 and boosted at 88. Before, it stayed held.
- Pad: Y (sent as a pad key) opened the assembly screen. PadNav's B (its test hook) closed it and gave the machine back. Selection highlighting needs a real pad: simulated keys don't count as pad input.
- Touch: the buttons draw and work as a desktop test. The weapon lines only moved up when touch was detected on the way in; turning `TouchForce` on mid-drive left them down, so the screen's close now also applies the layout.
- Thruster sound: the loop plays on the machine and rises to about 0.2 volume on a quick boost or boost, then fades out about 0.5 s after.

### Known limits (milestone 1)
- No match yet: the arena is training only (still targets and a sparring machine), with no score, no rounds and no queue. Two players who both enter can fight each other.
- Only solo Play has been run. Two-player replication (the other machine's motion, pose, flames, tracers and missiles) needs a two-player Studio test or a live server.
- Rifle hits are claimed by the client and checked by the server (rate, ammo, the muzzle near the machine, walls, the hit on the body). That doesn't stop an aimbot, same as the game's own guns.
- Screens other games' scripts open after you go in (an invite, a notice) aren't hidden.
- With the lock full, the rifle hit 30 of 30 on still targets at 100 studs. Against a moving machine the lead isn't computed (hitscan), so it's weaker. The numbers want a balance pass once two people play.
- Studio saves go to the `_studio` DataStore, so Studio tests don't touch live saves.
- The look is placeholder: the parts are blocks waiting for the Blender pass (section 3), and the screens use the game's Theme plates until the UI style is settled.
- Sounds come from the library already in the game (thruster, metal hits, missile, rifle). A boost or hover loop isn't in yet.

## 8. Studio tools

`studio-tools/HollowLab.luau` lives in Studio as `ServerStorage.PolishBackup.HollowLab`. It is Edit only and clones fresh copies of the shared modules each time, so the command bar's require cache can't serve stale code.

- `L.show(build, cf, {explode, sockets, paint})`: an anchored display machine. Sockets show as orange dots, mounts as blue.
- `L.sweep(build, animIds, step, tol)`: steps R15 clips through `Animator:StepAnimations` in Edit and records each segment pair's worst overlap.
- `L.verdict(build)`: one line of stats plus the validator's verdict.
- `L.clear()`: removes `workspace.HollowLab`.
