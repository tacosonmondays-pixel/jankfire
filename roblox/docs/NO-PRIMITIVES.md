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

## Preset shapes

The owner's other question ("preset shapes out there can help with making things look less ai?") is answered in the
side-session notes, `shape-packs-11dec.md`:

- free CC0 kits first;
- then a paid list;
- the licences that clash with Roblox.

Nothing has been downloaded; each batch waits for the owner's yes.
