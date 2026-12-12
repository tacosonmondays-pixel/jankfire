# Guns with no primitives (11 Dec 2026)

The owner asked: "Try making a weapon with no primitives" and "maybe there's preset shapes out there can help with
making things look less ai?". This is the first gun built that way, and the kit that builds it. **Nothing here is
live.** The game still uses the kit Hat Trick from `gun_set.py`. The owner decides from the sheet.

![side by side](no-primitives/hat-trick-sheet.png)

## The gun: the Hat Trick (burst rifle), drawn again

- **Why this one:** it read as the most box-built gun in the live set (look B): a slab body, a box carry handle, a box
  grip, a magazine of stacked boxes and a plain tube barrel.
- **The reference:** a real FN F2000, the photo "FN F2000.png" by ZiaLater on Wikimedia Commons (CC BY-SA 4.0, a museum
  piece). It is a bullpup with the Hat Trick's layout: a hand loop in front, the magazine behind the grip, a cover on
  top. It is not the Rivals burst rifle and not our Classic Burst skin (a FAMAS type).
  - The photo was traced from a screen view, never downloaded or uploaded. It doesn't ship in the game.
- **Kept from the live gun:**
  - its palette (the blue, the deck grey, the dark);
  - its signature: three blue squares on the top's side;
  - its grey top running back over the stock (here a separate cheek band, see below);
  - the aim line (y 0.1448);
  - the grip where the hand is;
  - the moving nodes `mag` and `charge`.
- **Changed:**
  - the muzzle moves to z -0.843: the bullpup's barrel sticks out further in front;
  - the rear sight moves onto the cover's back ear (sight z -0.138, was 0.120).
  - If the new gun goes live, `holds.json`'s burst row needs its ADS `aimZ` re-tuned, and the first-person hold should
    be looked at: the bullpup's tall rear body sits nearer the eye in the current pose.
- **Numbers:**
  - 10,304 triangles in 13 pieces (live: 6,128 in 17). The other kit guns run to about 9k since the eagle skins.
    The budget left is in the rounds (`seg` 3-4).
  - The `--kit` export adds wrap UVs, and the part contract passes (checked in a scratch folder; nothing was uploaded).

## How it is built: `tools/roblox/curvekit.py`

1. **Draw:** every part's side outline is a list of anchors in the photo's pixels: `(u, v)` for a smooth point and
   `(u, v, r)` for a corner with a fillet of r pixels.
   - `Ref` turns pixels into the gun's frame (1.5 mm a pixel, the palm on the live grip).
   - `curve()` runs a tension curve through the smooth points and gives each corner a true circular fillet. It is
     never smaller than the edge round asked, so the round never folds.
2. **Push out and round:** `side()` extrudes the outline to a width and rounds every edge with `seg` bands (`solid()`).
   - `r` is how much width the round takes and `ri` how far in it reaches. With `ri` > `r` the round is an oval: the
     side crowns instead of standing flat. The cover rolls over its top (`r` 13 mm, `ri` 20 mm); the body has 7 / 15.
   - A corner anchor with `r` 0 stays sharp. Use it for corners buried inside another part.
   - The caps are filled with `tessellate_polygon`, so no grid and no stray faces.
3. **Cut details from edge loops:** pockets are outlines inside the cap, with a rim loop and a wall down to a depth.
   - Their floors become their own piece in their own colour: the three blue squares, the stock's dark panel, the
     charging slot.
4. **Turn:** the barrel is `turned()` (lathed) from a drawn half-profile: the flash hider's bore, waist and collar.
5. **From the front:** `front()` draws the sights as front-view outlines, extruded back.
6. **Shading:** smooth shading with edges over 40 degrees marked sharp, plus a Weighted Normal modifier, keeps big flats
   flat and the rounds soft.

```
blender -b --factory-startup -P tools/roblox/gun_noprim.py -- <out_dir>             # -> <out_dir>/w_burst.glb
blender -b --factory-startup -P tools/roblox/noprim_sheet.py -- <panel_dir>         # live + new, 3 views each
py tools/roblox/noprim_compose.py <panel_dir> <sheet.png> "<live caption>" "<new caption>"
```

### Lessons from the first build

- **A fillet must be a circle.** A quadratic corner is tightest at about 0.7 of its cut, so a 6 mm round folded at a
  "6 mm" corner. `curve()` now uses circular arcs, with at least 1.2 × the edge round + 0.5 mm.
- **Knife-edge tips can't carry a round edge.**
  - The photo's finger-hole ends and the cover's front point are thinner than twice the round.
  - Give such ends a short flat (rounded walls rising into the next part) instead of lowering the round everywhere.
  - `unloop()` folds away the small loops an inset leaves in a tight inner turn.
- **A body-wide tab reads as a plate.** Under the barrel the photo shows a tube; drawn as part of the 74 mm body it
  read as a flat tongue. It became a 40 mm rounded sleeve around the barrel.

- **A smooth point between a long run and a sharp turn overshoots.** The tension curve's tangent at (505, 96) pointed
  up the hump, so the long top line before it sagged under the cover: a see-through slit. Make such a point a corner.
- **Round only the corners you can see.** A buried corner rounded to the minimum fillet opens a pinhole next to the
  part it hides in (the magazine's top corners, the body's notch behind the grip). Draw them sharp (`r` 0) and step
  the notch into the next part.
- **Extruded outlines read as cookie-cut.** Both critics said it of the first build: flat sides of one thickness.
  What helped:
  - oval rounds;
  - a second band of a different width on top (the cheek: a step line along the stock);
  - deeper pockets (4-5 mm, so they read as cut, not stuck on);
  - a heavier muzzle.
  Real cross-section changes (a narrower belly, a side that bows) would need caps with inner rings; the kit doesn't
  do that yet.

## The checks

- **Silhouette check** (`roblox/docs/SILHOUETTE-CHECK.md`) against the F2000 photo: **near-match**.
  - Final: IoU 0.961, outline mean 0.22 %, p95 0.62 %, extra 1.7 %, missing 2.3 %.
  - The first build scored IoU 0.955, p95 0.78 %.
  - The biggest cyan area is the photo's front sling loop, left out on purpose.
  - The model was traced from this one picture, so a high score proves the trace, not the design.

  ![overlay](no-primitives/hat-trick-overlay.png)
- **Critics, round 1** (two sub-agents, separately, on the first build):
  - Silhouette: **9/10 GO** and **8/10 GO**. Critic B rebuilt the masks by hand and got IoU 0.950-0.962.
  - Crafted vs assembled from boxes: **live 4/10, new 7/10** from both. Their main point was "cookie-cut": flat sides
    of one thickness, stuck-on details, a thin muzzle and, in first person, a plain blue hump.
  - Their shape fixes were all made: the butt's lower back corner, the belly and chin, the hand-loop toe, the cover
    slope, the front sight. So were the two see-through gaps Critic B found.
- **Critics, round 2** (the same two, on this build):
  - Silhouette: **9/10 GO** and **9/10 GO**. Critic B's hand-built masks give IoU 0.963, or 0.970 without the sling,
    and no see-through gap remains.
  - Crafted vs boxes: **live 4/10, new 7.5/10 and 8/10.** The oval rounds, the cheek band and the muzzle helped most.
  - What's left:
    - the lower body's sides are still flat, and the nose is a flat face that doesn't taper into the barrel. This
      needs the inner-ring caps noted above;
    - the cheek is one plain grey hump in the first-person hold, though the step line helps;
    - small shape misses: the belly 37-48 % from the muzzle about 2 % low; the cover's back about 1.5 % early; the
      butt's top back corner a little round.

## Solid guns: merging the parts (11 Dec 2026, second ask)

The owner, on a first-person phone screenshot of the Toy Blaster skin: "something about some of these gun models dont look
very good.." and "Can you merge parts to make a solid gun?".

### The audit: every live gun in first person

`tools/roblox/fp_audit.py` renders each live model (`roblox/assets/weapons-kit/w_<key>.glb`, turned back from
`rbxglb.PRE_TURN`) exactly where the game holds it at rest:
- the hold maths are `hold_screen.py`'s and `Viewmodel.luau`'s;
- a skin's `near` shrink is applied;
- FOV is 80 on a 16:9 screen;
- live models are painted from `export_report.json`, as Studio's WeaponImport paints them.

It also prints numbers for "stacked pieces":
- loose islands per piece;
- the share of surface facing straight along an axis;
- metres of hard 8-40° facet edges.

`--views` adds a three-quarter view and a flat side view. `tools/roblox/fp_compose.py` lays the renders out as contact sheets, worst
first.

All 105 gun models were rendered: base guns and skins. The numbers sorted them, and a critic agent ranked them by eye.

The worst three:
1. **the Toy Blaster** (`ar@ar_toy`): the owner's screenshot;
2. **the Peel Shooter** (`banana`): a flat black butt-pad slab fills the corner of the screen;
3. **the Water Pistol** (`water`): a big flat chamfered grey slab is the back of the gun at the camera.

The base Burst Rifle also ranked near the top, but it already has its no-primitives rebuild (above). Both base guns
also fix their skins, which reuse the same body.

Faults repeated across many models (for the live kit's owner):
- **The octagon rear peep ring.** It shows on 13 models: ar, ar_toy, ar_cute_a-d, ar_infernal, ar_keytar, cardboard, and
  lmg with 3 skins. It comes from one default, `gun_sights.rifle_rear(..., sides=8)`, which has 22 call sites. This is
  the cheapest big fix.
- **Octagon scope objectives:** sniper, dmr, sniper_infernal, sniper_seraph; and marbles' muzzle bell.
- **Hard-faceted two-tone wooden stocks** at the camera: lmg, dmr, sniper, lever, shotgun.
- **The live banana's hand of bananas is wound inside out.** In `w_banana.glb`, 9285 of the `mag_wzN__nana` piece's
  9342 corners face inward. The bunch skin's file is fine. Roblox lights meshes from the file's normals, so the live
  bananas very likely render dark or see-through in game. Re-export the hand with its faces recalculated.

### How a solid gun is built: `tools/roblox/gun_solid.py`

New in `curvekit.py`:
- **`merge(parts, cuts, through, bevel, segs, angle, cut_bevel, cut_segs)`.** It takes closed parts of one colour and
  makes one closed body:
  1. an exact BOOLEAN union;
  2. the holes that go right through (`through`);
  3. ONE bevel over the whole union, limited by angle. Every join becomes a fillet, and no box sits on a box;
  4. then the `cuts`: vents, grooves and pockets, each with a small bevel of its own.
- **`slab()`**: a plain prism for merge; its round comes after the union.
- **`lathe(axis='x', closed=True)`**: drums, screws and rings.
- **`circle()`**: round outlines for slabs.
- **`SolidGun`**: the slot kind says what each part is made of.
  - `m` / `s` are metal (Metallic 1; the paint code becomes Roblox Metal);
  - `p` is polymer;
  - `r` is rubber (roughness 0.92);
  - weighted normals on every piece;
  - Batch's pivots (`origins`) and hat seat.

The rules the rebuilds follow:
- same-colour parts are **one merged body**;
- side outlines are `solid(..., ri=)` oval rounds, so the sides crown and don't read as flat plates;
- round things get 20-48 sides;
- vents, grooves, rail slots and serrations are **cut in**, not boxes set on top;
- dark insets are real 5-6 mm pockets with a plate on the floor (`inlay()`);
- each keeps its live model's key, spots, moving nodes (`mag`, `charge`, `pump`, `water`), pivots, hat seat and side
  silhouette.

### Lessons from the solid builds

- **A cutter whose corner radius is near half its short side came out as a broken outline.** The exact boolean then
  returned *nothing*, and the whole body it cut vanished (the banana's butt pad). Short spans now get enough points
  for their fillets (`curve()`: at least 8 per span), and `gun_solid.rect()` holds the radius under 0.4 of the
  short side.
- `merge()` with a single part and no bevel is the safe way to cut into a `solid()`. The union step welds the solid's
  seams first.
- In `to_track_quat` for a camera, the up axis is `'Y'`, not `'Z'`.
- Fused SDF pieces from the live builders keep their own odd normals. Recalculate the winding when reusing them.

### Every part connects and has a job

The owner, after round 1: "make sure pieces connect and make sense, like the water gun: there's a piece that just
sticks out down, like where you push up and down". That piece was the live Water Pistol's thin grey plate hanging
under the nozzle, in front of the pump, with the pump's rod ending in mid-air. Round 2 tried a moulded blue nose; the
critics still found the rod loose, so rounds 3-4 run the pump on a tube held at both ends (see below).

`tools/roblox/connect_check.py` is the automatic half of that check. Every loose solid in a model must cross, touch
(within 0.6 mm) or sit inside another one; anything else prints a FLOAT line with where it is and how far it is from
the nearest part. "Inside" is a ray-parity test: the first nearest-face test let the water float in its tank. It caught
the Toy Blaster's slide riding 1 mm above its channel, and the water 2 mm clear of its tank walls. All three rebuilds
pass, as do the three live models. Whether a part *makes sense* stays the critics' job: their brief asks them to name
every part that floats, hangs down, pokes out or has no job, and `fp_audit.py --views` now adds a view from below at the
front right (`<key>_low.png`), where the underside parts join.

### Round 2 (critics' notes on round 1)

- **Toy Blaster:** a raised teal spine down the top, part of the body, with the dark rail inlaid ahead and the orange
  slide (three bumps) riding in a channel down it, so no plate sits on a plate. The peep ring is the live size, round, with a
  thin wall, on a tapered teal post filleted into the body. The stock carries on the receiver's top line, so there's no
  ledge under the sight. A parting groove runs round each side, and the steel pins are recessed in counterbores.
- **Peel Shooter:** the live stock outline and flat butt pad, the pad in a lighter rubber than the grip and domed
  across its width; the top deck lies flush in a channel, its slots below the top line; the grip gets the live one's
  black window panel back; the bananas are a riper yellow.
- **Water Pistol:** the live back line with big fillets; the grip moulded into the grey body with stippled rubber
  panels set in; the front as above; the water fills its tank.
- **All:** polymer is semi-gloss (roughness 0.38), rubber 0.9.

### Rounds 3 and 4 (critics' notes on round 2)

- **Water Pistol:**
  - The pump runs on a tube held at both ends: an upright blue bracket rings the nozzle and drops to the tube's
    front end, and the tube's back end goes into a lug moulded into the body's chin, with a collar where it enters.
  - The pump line is 3 mm lower, so the tank's clamp rings clear the sleeve and it can slide.
  - The tank is held by two full rings round the barrel, each with a post or saddle up to it.
  - The grip is a separate charcoal rubber piece with raked ribs.
- **Toy Blaster:** a stout trigger guard behind the drum (the live thickness) and a thicker trigger.
- **Peel Shooter:** the bananas' stems sit in a flared clip with a socket cut into it; a dark trigger; a steel
  mag-release button.

### The checks

Per gun:
- the silhouette against the live model's own side view;
- `connect_check.py`;
- two critics;
- the in-hand view next to the live one.

The sheet is `roblox/docs/no-primitives/solid-before-after.jpg`, with four panels per gun: in hand, three-quarter,
side, and from below.

![solid before and after](no-primitives/solid-before-after.jpg)

| gun | IoU | p95 | band | connect | tris (live → solid) |
|---|---|---|---|---|---|
| Toy Blaster `ar@ar_toy` | 0.933 | 0.78 % | near-match | ok | 4,620 → 15,180 |
| Peel Shooter `banana` | 0.964 | 0.66 % | near-match | ok | 7,266 → 15,110 |
| Water Pistol `water` | 0.944 | 1.41 % | near-match | ok | 8,016 → 18,980 |

The kit export to a scratch folder passed:
- wrap UVs are true;
- the part contract is ok for all three;
- `WeaponKit.luau` was not written.

Rubber stays SmoothPlastic until `weapon_paint.web_code` maps a rough plastic (roughness > 0.9) to `r`. That is a
one-line change at upload time.

The critics' scores, out of 10. Critic A is a hard-surface modeller and critic B a hard-to-please player. GO needs both
scores at 8+.

| gun | A: sense / crafted | B: sense / crafted | where it stands |
|---|---|---|---|
| Toy Blaster | 7 / 7 | 6 / 6 | no GO: same silhouette as live, a bare side in first person, a smooth grip |
| Peel Shooter | 8 / 7 | 6 / 6 | no GO: windows like stickers, no barrel, the butt fills first person |
| Water Pistol | 9 / 7 | better each round | no GO on crafted: a smooth body, windows like stickers |

- The Toy Blaster and Peel Shooter numbers are from round 4. Both were held there when the direction changed.
- The water's numbers are from the final round. Its part that "sticks out down" is gone, and both critics agree the pump
  and the tank's mounts now make mechanical sense.
- **None of the three goes live.** The owner then asked for real guns (below), and that supersedes the toy rebuilds.

## Actual guns: the M4 test (11 Dec 2026, third ask)

The owner turned down a smooth solid rebuild: "It just doesnt look like an actual gun do you know what I mean". The new
direction is chunky but mechanical, the way Rivals guns are:
- iconic real silhouettes;
- flat faces with crisp bevels;
- every part that makes a gun read as a gun, modelled;
- joins left visible as panel lines;
- metal, polymer and rubber told apart.

Main asked for ONE scratch test before any more rebuilds: the screenshot's teal rifle as a flat-top M4.

![M4 test](no-primitives/m4-test.jpg)

`tools/roblox/gun_m4test.py` builds it under the same key and spots as the live gun, so the part contract passes:

```
blender -b --factory-startup -P tools/roblox/gun_m4test.py -- <out_dir>
```

**Upper:**
- side step and chamfered shoulders;
- dark Picatinny rail with slots;
- ejection port with dust cover, hinge and latch;
- brass deflector and round forward assist;
- T charging handle with its latch raised on the left.

**Lower:**
- AR outline with a vertical face at the buffer tower;
- flared mag well;
- pin bosses with steel pins;
- mag release with its fence, bolt-catch paddle, ambi selector;
- grip boss.

**Front:**
- hollow M-LOK handguard with clamp screws;
- the barrel and gas block show through the handguard;
- A2 front sight on a triangular base, with U ears round the post;
- birdcage with five slots;
- windowed flip-up rear sight.

**Hand parts:**
- A2 grip with raked grooves;
- thick guard and trigger;
- curved, ribbed 30-round mag with a baseplate.

**Stock:**
- buffer tube with a castle nut;
- M4 sleeve stock on a thin leg, with cheek pads and a lever;
- ribbed rubber buttpad.

**Tones and slots:** teal 3e8a92, gunmetal 3b3f47, satin polymer 1f2125, rubber 131416, steel pins.

The checks:
- connect ok;
- part contract ok;
- UVs true;
- 28,259 tris in 16 pieces. The live model is 4,620, so trim before any upload.

Three judges looked at it over three rounds:

| round | actual gun? | A: gun / crafted / sense | B: gun / crafted / sense |
|---|---|---|---|
| 1 | YES | 8 / 6 / 7 | 7 / 6 / 7 |
| 2 | YES | 9 / 7 / 8 | 8 / 7 / 8 |
| 3 | YES | **9 / 8 / 8, GO** | 8 / 7 / 8 |

The third judge's only question was main's "does this look like an actual gun at a glance, yes or no". It said YES
every round and read it as an AR-15 / M4. It read the live gun as a Nerf toy.

What's left for a next round, if the owner picks this direction:
- the flat teal receiver wall that fills first person. All three judges name it. It needs:
  - a parting line between upper and lower;
  - bevelled top and bottom edges;
  - a touch of satin sheen;
- the rear sight's clamp sits on a small teal step;
- the stock's leg is a little thin.

Lessons:
- Big same-colour planes read as toy plastic in first person, so put the darks where the camera looks (rail, sight,
  charging handle).
- A part that's mechanically right still reads wrong if it's a plate seen flat: the charging handle and the first sight
  both did.
- From the side, an A2 sight is a tapered tower. Its "A" shows only from the front and three-quarter views, so give
  the ears a U section.
- Some faults only show from one direction:
  - the side view finds silhouette faults (stock, lower, mag curve);
  - first person finds plane and plate faults.

## The MIX base guns (11 Dec 2026, fourth ask)

After the fully real AK and MP5 sheets, the owner asked for "a mix of the two more realistic but still in the realms
of rivals guns". They approved the first four with "Mix looks perfect omg". The recipe, with the teal M4 as the anchor:
- a real gun's silhouette and its 4-6 key features;
- thin parts 1.5-2x thicker, and the mag, sights, muzzle and grip a touch big;
- no pins, rivets, screws or checkering;
- softer bevels with crisp edges;
- 2 main tones + 1 accent, calm, satin;
- about 3-6k tris;
- the same key, spots and moving parts as the live gun, so every live skin, wrap and hat still fits.

Every gun got a 3-way sheet (LIVE | REAL | MIX, or LIVE | MIX for the last four) with a skin-fit panel: the wraps
normal and reverse, first person, and a hat on its seat. Four judges had to agree before it went to guns-remodel:
- "an actual gun, and THE gun, yes or no";
- a Rivals-range judge: YES, at 7/10 or better, with the M4 at 7;
- a player and a modeller: GO at 8+ on all three scores.

| key | real gun | builder | commit | tris |
|---|---|---|---|---|
| smg | MP5 | `gun_mp5.mp5` | 623908c5 | 4,966 |
| ar | AK | `gun_ak.ak` | 9b9b8f7e | 5,066 |
| pistol | 1911 | `gun_1911.m1911` | b614c0c7 | 3,588 |
| shotgun | 870 | `gun_870.r870` | 7240f55a | 4,148 |
| sniper | AW-type bolt gun | `gun_awm.awm` | 01b4e81d | 5,753 |
| burst | KRISS Vector | `gun_vector.vector` | d6fe5271 | 4,992 |
| lmg | M249 | `gun_m249.m249` | 8273aa7d | 6,128 |
| revolver | Colt Python-type | `gun_python.python` | c770e205 | 3,708 |

The first four went live at v1951. The hand-off notes for all eight (game parts, skin notes, gun_set lines) are in
the side-session notes, `mix-handoff.md`.

**The game decides some shapes:**
- The burst was a bullpup with its mag behind the grip; a Vector's is in front. Weapons.luau burst `parts.mag.at`
  has to move with it, to about (0, -0.09, -0.259).
- The M249's belt is twelve brass rounds, each in its own dark link, in nodes `belt_00`..`belt_11` on the live link
  places. GunParts hides a node's pieces together, one per round fired, so the rounds can't spread out.
- The heat glow finds the piece named `lmg_heat`. On the M249 that's the vented shield over the barrel.
- The revolver's cylinder turns on the live axis (0, 0.009), so its top chamber sits on the bore 21 mm above the
  axis. The hammer turns on its live pivot.
- The eye line limits anything on top: the M249's carry handle stays under it.

**What the judges caught, so the next gun skips it:**
- A long flat side reads as a slab in first person. Give it one broad recessed panel, a ledge or a rib. Don't repeat
  the same panel on every part, though: that reads as filler.
- Rivets, thin ribs and small dots read as noise at game size. Two broad ribs beat three thin ones.
- A revolver frame with a window cut round the cylinder reads as "a box with a drum in it". The lit gap round the
  cylinder gives it away. The fix: no window, a frame under half the cylinder's width, so the cylinder stands proud.
- A barrel and lug as one deep block reads as a box. Let the round barrel and its crowned muzzle stand proud of a
  narrower lug.
- Finger grooves drawn coarse look like bites. Draw the grip at `K.CURVE_TOL = 0.0004`, with fewer, softer grooves.
- Round loops (guards, handles) need the finer curve too, and about 10 mm of stock, or they look thin and faceted.
- The vents in a heat shield, rib or shroud read best cut right through, with the barrel showing inside.
- Check the aimed view, not only the sheet. Render it the way `Viewmodel.adsPos` places the gun: the eye on the
  Sight spot's line, `(0.17 + aimZ) x unzoom` metres back, divided by `vm.s x Holds._size`. The M249's cover sat
  8 mm under the eye line and filled the rear ring's lower third. Keep anything between the eye and the front sight
  under the line from the eye to the foot of the post, and put the post's tip on the eye line.
- A hole right inside one flat face (a through gap, a slot closed all round) can be triangulated across itself at
  export, and then it renders as a plate. Leave such holes open at one edge (a U, prongs), or bury that edge inside
  another part. `holescan.py` (side-session notes, `tools/`) lists the faces that cover a hole.
- Booleans: unions inside one `hs()` multiply tris. Add overlapping clean bodies separately. Cut a body alone, then
  add its plate as its own body: cutting a union can drop a body (the AWM's mag lost its floorplate that way).

## The joke guns in the mix (11 Dec 2026, fifth ask)

The owner: "Do the joke guns in the mix look too". The recipe, the four judges and the skin-fit panel are the same as for
the base guns, with two changes:
- each joke gun is a believable real object first (a cannon built from a shopping cart, a launcher whose body is a
  bowling pin), so the gag survives as real construction rather than as a sticker;
- the tri cap is 10k (most land at 5-10k): the gag objects carry more parts than a rifle.

Wave 1 was the joke rifles and shotguns; wave 2 was the gag launchers. Every one keeps the live key, nodes, spots and
moving parts. The hand-off notes, with each gun's game differences up front, are in the side-session notes,
`mix-handoff.md`.

| key | object | builder | commit | tris |
|---|---|---|---|---|
| dmr | Second Opinion | `gun_svd.svd` | e0676a53 | 6,366 |
| lever | Yeehaw | `gun_yeehaw.yeehaw` | 2a188386 | 4,852 |
| sawnoff | Half a Shotgun | `gun_coach.coach` | c157e43a | 5,268 |
| autoshot | Lawn Mower | `gun_mower.mower` | 5ba0f502 | 7,804 |
| redline | Redline | `gun_redline.redline` | 2ad1c949, 17ee2aed | 9,890 |
| marbles | Marble Shotgun | `gun_blunder.blunder` | 64298918 | 8,464 |
| minigun | Minigun | `gun_rotary.rotary` | 93b99721 | 8,444 |
| nailgun | Nail Gun | `gun_framer.framer` | 4a7c6430 | 9,691 |
| water | Water Pistol | `gun_sprayer.sprayer` | a1b69777 | 8,408 |
| akimbo | Lefty & Righty | `gun_mac.mac` | 261160f8 | 9,610 |
| taser | Taser | `gun_stun.stun` | 858fa43e | 9,690 |
| blower | Leaf Blower | `gun_blower.blower` | ee8a65ee | 8,790 |
| remote | TV Remote | `gun_remote.remote` | c5574776 | 8,436 |
| cig | Hot Sauce | `gun_hotsauce.cig` | 7799612d | 5,622 |
| laser | Big Laser Pointer | `gun_laser.laser` | 2f2382ed | 9,744 |
| tennis | Tennis Ball Launcher | `gun_tennis.tennis` | 3fcc35f2 | 9,868 |
| chicken | Chicken Air Cannon | `gun_chicken.chicken` | 5e255b6f | 9,886 |
| banana | Peel Shooter | `gun_banana.banana` | e25b5cb3 | 8,724 |
| bowling | Bowling Ball Launcher | `gun_bowling.bowling` | dc200839 | 9,796 |
| cart | Shopping Cart Cannon | `gun_cart.cart` | 58465d75 | 9,540 |

**What the judges caught:**
- Keep the live gun's shape cue as real construction. The bowling launcher's first round, an olive military tube with a
  flat trough, lost the gag ("a military launcher with a ball stuck on"). Round 2 brought the live pin back as the
  tube's own body (an ivory turning ending in a pin's neck, stripes and head) and passed.
- A part that looks like an everyday object reads as that object. A flat trough read as a dustpan; round lightening
  holes next to a bowling ball read as more finger holes (slots fixed it); a flat bolt head read as a battery icon;
  full-width grooves across a butt read as bricks.
- The black pad, plate or cap nearest the eye fills the first-person view. Make the end the player looks down the
  body's own tone.

**Building traps:**
- `K.slab` anchors: a 2-tuple is a smooth point, a 3-tuple `(a, b, r)` a corner (`r=0` sharp). Rounded joins on a
  thin arm cross and leave holes: use sharp joins there.
- A lathe ring cut by a plane boolean can come back empty. Draw the arc band's outline and extrude it instead.
- A cutter whose end sits inside a wall leaves its end cap there as a sliver. End every cutter in the hollow or the air.
- A bevel eats a strip narrower than about twice the bevel, and leaves a hole: make the strip wider or bury its end.
- A chamfer prism set just off a face leaves a sliver between them: sink it in or keep it clear.
- A loft's bent quads are split one way on one side and the other way on the mirror side, and a cut through them
  leaves slivers on one side only. Triangulate the loft (BEAUTY) before cutting.
- A welded wire grid in one `hs()` cost about 6k tris at its crossings. Add the rails and uprights as loose rods of one
  colour instead (about 1.2k).
- Where an SDF-fused part is split into wrap zones, the split seams stop decimation from thinning it: set its density
  at the fuse.
- A square-to-round reducer lofted point to point shades like crumpled sheet: its quads are twisted. Build it as it is
  made: a flat triangle off each side and a cone off each corner (`gun_cart.sq2round`). Every face is flat, and it is
  cheaper.
- A grid over a pale face reads as a moulded grille, however it is drawn. Open wire needs darkness behind it: let a dark
  recess into the face under the wires, and make the wires brighter than the body. Satin, not mirror metal: `'s'` wires
  clipped to white slivers along every lit edge, and the judges read those as glowing slits.
- Hats sit where `hat_spots.json` says (its z, scale and pitch), not at the meta point. A gun whose seat is pitched
  needs a top that rises at that pitch, or the brim sinks into it: the cart's barrel top rises 2.2 degrees. Wires on
  top: put one at the seat's z, so the hat sits level on it and its neighbours.
- Live helpers that build with Blender objects (`gun_batch_e.cart_body`, `gun_batch_d.bowling_ball`) leave their
  full-size working solids in the scene. An export resets the scene, so the glb is clean, but `hat_preview` builds and
  renders in one scene and drew them as giant stray parts. Snapshot the scene's objects before the helper and remove
  the new ones after (`gun_bowling.tidy`).
- Glass: the importer (WeaponImport.paint) turns a colour's alpha into Transparency = clamp(1 - a, 0.2, 0.75), so 0.75
  is the clearest glass can be. Anything clearer has to come through the colour.

## See-through aimed sights on the MIX base guns (12 Dec 2026)

The owner said "some of the aimdown signs on the base guns like the smg are hard to see through.." guns-remodel measured the aimed
pictures (`fp_audit.py --ads [--ids]`, `sight_picture.py`) and gave targets as ratios (vault `Research/Rivals sights.md`):
- **Ring sights:** the opening is at least 0.75 of the ring's width and the wall 0.10-0.15. A narrow base, nothing beside
  the ring above its bottom, and the post's tip on the ring's centre.
- **Notch sights:** the ear tops sit AT the aim line, the notch is 2-4 mm under it and about 0.3 of the block wide, and the
  post's tip is on the line at about 0.4 of the notch's width.

They size the sight on screen afterwards with aimZ, so the shapes are drawn to ratios.

| key | gun | what was wrong | now | commit |
|---|---|---|---|---|
| smg | MP5 | solid drum between ears, 0.9 % pinhole | thin aperture ring on a saddle, thinner front hood | 62814c4c |
| ar | AK | notch floor above the line, post hidden | ears on the line, 3 mm notch 0.3 wide; slider and front ears under the line; wider post | 20874e25 |
| pistol | 1911 | notch floor level with the blade tip | ears on the line, 3 mm notch 0.3 wide | 20874e25 |
| shotgun | 870 | thick octagon ring between tall ears | thin ghost ring on a low saddle | 2498069d |
| lmg | M249 | 42 mm block round a 16 mm hole | washer ring on a narrow neck | 2498069d |
| burst | Vector | post 2.1 mm low, thick arched ring | post on the line, ears under its tip, washer ring | a4e89040 |
| revolver | Python | blade as wide as the notch | 3 mm notch 0.35 wide, slimmer blade | a4e89040 |

**Building traps:**
- A lathe washer with inside/outside 0.79 measures an opening of 0.75 once its bevels and sides are drawn.
- Keep the ring and its base as separate solids in the same piece. A union cuts a sliver under the opening, and export
  folds it (holescan finds it).
- Keep the bevel under half the wall. A 1.2 mm bevel on a 2.4 mm wall leaves no flat face, and that folds too.
- The gap from the receiver's top to the aim line caps the ring: the opening's bottom has to clear the receiver.
- Anything between the notch and the post that rises above the line hides the tip. The AK's elevation slider stood 1 mm
  over it.
- Front ears beside a post fill the notch or ring. Bring their tops down to the line (they then hide behind the rear
  ears), or under the post's tip.
- Set the post's width from the aimed picture, not the file. Seen from the eye, the front plane shrinks to about
  0.4-0.5 of the rear's, so a post 0.4 of the notch is roughly as wide as the notch in metres.
- Read `sight_picture.py`'s column with care. When the blade fills the centre column, the first rear solid it reports
  is the notch's floor, not the block's top (the Python's "+0.73 %").
- `fp_audit --file` on a raw builder glb shows "cover" about 1.6 % higher than live, because the ads.hide names don't
  match the raw piece names. The rows and the column are exact.

**Installed and aimed (guns-remodel, 12 Dec):** new kit ids are in `weapons-kit/assets.json`. The aimZ fits are in
`holds.json` (`fp_audit.py --ads <key> --aimz V` tries a value without editing; cover = share of the screen the gun hides):

| key | aimZ (was) | cover | sight on screen |
|---|---|---|---|
| smg | -0.05 (0.05) | 13.2 % | ring about 9 % of the width |
| ar | -0.2 (-0.06) | 6.4 % | notch block about 7 % |
| pistol | -0.07 (-0.01) | 6.9 % | block about 9.5 %, light both sides of the blade |
| shotgun | -0.05 (-0.01) | 12.1 % | ring 5.6 % (capped by the receiver under the aim line) |
| lmg | -0.08 (-0.07) | 13.0 % | ring about 9 % |
| revolver | -0.14 (0.03) | 8.6 % | block about 7 % |
| burst | -0.09 (same) | 8.5 % | ring 11.9 % |

- A skin row's aimZ wins over the gun's, and a skin without one takes the gun's. Every skin of a changed gun got the old
  value written into its own row, so the skins aim exactly as before.
- Viewmodel lowercases names before matching `ads.hide`, so `fp_audit` does too. The holds file writes `_wzN__`, and the
  game reads it as `_wzn__`.
- A negative `back` (stock behind the eye) is fine: those pieces are outside the view.
- `fp_audit --ads` prints `NEAR <key> <m> <piece>`, the nearest visible point to the eye. Under 0.034 m it flags
  `<< CLIPS`. It ignores the view's edges, so it errs on the safe side.

**Round 2: the real guns' sights (12 Dec 2026, 7eb55745).** The owner: "base it off actual aimdown sights ... based
off the guns theyre based off".

| gun | change |
|---|---|
| AK | a crown of two ears round the post inside a U notch |
| 1911 | three dots |
| M249 | a hood ring round the post |
| Python | a red insert and an off-white notch outline |
| 870 | a light front blade |

The accents are new slots `dot` (dcd8cc) and `insert` (b8392d) in zone N. Lessons:
- **Work out the eye's distances first.** The eye sits at file z = sight.z + back / k, where `back` and `k` come from
  fp_audit's ads_hold. Then a front piece looks D_front / D_rear times smaller than one at the rear (AK 2.45, 1911 2.9,
  Python 2.6, M249 6.1).
  - Dots meant to read level and alike: rear height = front height x D_rear / D_front, and the same for the sizes.
  - A front part shows above the rear notch's floor only down to floor depth x D_front / D_rear.
- **Ears beside a post can only show inside the notch if they fit in it.** With the post 0.4 of the notch and the ears
  2.5 post widths apart, the ears sit exactly behind the rear's shoulders. Narrow the post, widen the notch (the AK:
  0.36 of the plate), keep the ears slim, and keep the U's corner radius small so its walls stay upright.
- **A front piece's share of the rear ring is capped by the distances.** The M249's hood at half the rear opening would
  be 74 mm; a third reads as ring in ring.
- **curvekit `lathe` halves its sides** (2 x round(sides / 4)): sides=12 gives a hexagon. Round dots want 24 or more.
- **Taking a piece out of a union can fold the rest.** The 870's ramp folded once its blade became a separate piece;
  moving a hidden face 1 mm fixed it. Run holescan after every split.
- **Judge dot heights on the full-size render, not on sight_picture's x4 zoom.** In the zoom the 1911's rear dots
  looked higher than the front one; at full size all three are centred on the same row.

## Preset shapes

The owner's other question ("preset shapes out there can help with making things look less ai?") is answered in the
side-session notes, `shape-packs-11dec.md`:

- free CC0 kits first;
- then a paid list;
- the licences that clash with Roblox.

Nothing has been downloaded; each batch waits for the owner's yes.
