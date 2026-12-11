# HOLLOWFRAME

The owner's real-time, third-person modular mech fighter, built as a mode inside JANKFIRE (11 Dec 2026).

The owner asked: "Can we try building this within jankfire? Same thing download what you can we will build the rest?"

- **Source of truth:** the owner's design bible, `HOLLOWFRAME_Developer_Design_Bible.pdf`, in the vault's `References/hollowframe-11dec/`. Page 14 is the hand-off brief.
- **Concept boards:** the bible's concept boards are only a feel for the vibe. They are never traced, uploaded or put in git. Nothing from any other mech game (names, art, UI) goes anywhere.
- **Milestone 1:** the bible's vertical slice. It has six steps, each checked in Studio before the next. The rest of the bible (122 parts, ranked, other modes) waits until the owner has played the slice.

| Step | What | State |
|---|---|---|
| 1 | Rig and socket convention | built, Studio check pending |
| 2 | Three part families (light, medium, heavy), registry and validator | built, Studio check pending |
| 3 | Movement, camera, energy and heat | in progress |
| 4 | Assault rifle and missile pod, lock-on, damage, stagger | |
| 5 | Assembly screen, save and load, training arena | |
| 6 | 1v1 test, touch, gamepad, limits | |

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

## 4. Studio tools

`studio-tools/HollowLab.luau` lives in Studio as `ServerStorage.PolishBackup.HollowLab`. It is Edit only and clones fresh copies of the shared modules each time, so the command bar's require cache can't serve stale code.

- `L.show(build, cf, {explode, sockets, paint})`: an anchored display machine. Sockets show as orange dots, mounts as blue.
- `L.sweep(build, animIds, step, tol)`: steps R15 clips through `Animator:StepAnimations` in Edit and records each segment pair's worst overlap.
- `L.verdict(build)`: one line of stats plus the validator's verdict.
- `L.clear()`: removes `workspace.HollowLab`.
