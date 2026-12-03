# The silhouette check

The owner, 3 Dec 2026: "when it comes to models, do the silhouette method which is overlaying something over the
references until it's almost a perfect match, make sure sub agents give the go on everything once it's rated high
enough!"

## The IP rule (main's call, 3 Dec 2026)

The near-perfect silhouette match is ONLY against:

- real-world gun or knife references (photos, product side views), or
- OUR OWN concept sheets (the vault's `Assets/skin-refs/...` grids, the owner's sketches).

Rivals pictures (the vault's `References/rivals-library`) are for STYLE only: proportions, chunkiness, bevel size,
how detail is placed. Never trace a Rivals model or match its silhouette near-exactly: that copies their design and
risks a takedown (see the references-are-examples rule). `silhouette_check.py` refuses any reference whose path or
name says "rivals".

## The loop

1. **Render ours flat**:

   ```
   blender.exe -b --factory-startup -P tools/roblox/silhouette_render.py -- <model.glb> <out_dir> [px]
   ```

   This writes white-on-transparent orthographic views down x, y and z. A gun or knife's side is the view with the
   most area: for our kit models, usually `_x`.

2. **Lay it over the reference**:

   ```
   py -3.13 tools/roblox/silhouette_check.py --ours <out_dir>/<name>_x.png --ref <reference> [--ref-crop x0,y0,x1,y1] --out <prefix>
   ```

   - The tool finds the best fit itself: scale, up to ±30° of turn, shift, and either mirror way.
   - It writes `<prefix>_overlay.png` and `<prefix>.json`. In the overlay, cyan is the reference only (ours is too
     thin there), magenta is ours only (ours is too fat there), and grey is both.

3. **Fix and repeat** until the band reads `near-match`. Change the model where the overlay shows colour, never the
   reference.

4. **The critics.** At `near-match`, two critic sub-agents judge the overlay independently. The model passes only when
   both give the go.

## The scores and bands

| Score | What it is |
|---|---|
| `iou` | Overlap / union of the two silhouettes. 1.0 is identical. |
| `outline_mean_pct`, `outline_p95_pct` | How far our outline is from the reference's: the mean and the 95th percentile, as % of the reference's length. |
| `extra_pct`, `missing_pct` | Where ours is too fat or too thin, as % of the reference's area. |

| Band | Rule |
|---|---|
| `near-match` | IoU ≥ 0.92 and p95 ≤ 2.0 %. Ready for the critics. |
| `close` | IoU ≥ 0.85 and p95 ≤ 4.0 %. Keep going. |
| `off` | Anything else. Check that the angle or crop is right before reshaping. |

## The critic brief (give each critic this, the overlay, the reference and our render; not your own verdict)

- **Role:** a strict reviewer of a game weapon model's shape against its reference.
- **Look at:**
  - every coloured region in the overlay: where it is (tip, spine, guard, grip, ring, muzzle...), how big, and
    whether it changes the read of the shape at game distance;
  - the numbers;
  - whether the reference is allowed: a real-world gun or our own concept, never a Rivals picture.
- **Answer:** a score from 1 to 10 for the silhouette match, the top three differences worth fixing (place and
  direction: "the ring sits 4% too far up the handle"), and GO or NO-GO.
- **GO only at 8 or more,** with no difference that changes how the weapon reads.
- **No-gos:** a critic who can't see the files, or isn't sure the reference is allowed, says NO-GO and why.

The model is done when both critics say GO. Note the scores, the critics' answers and the overlay in the model's
notes.

## Worked example: karambit v6 (3 Dec 2026)

- **Our render:** `w_knife@knife_karambit.glb`, the x view.
- **The reference:** our own concept, `JANKFIRE Vault/Assets/skin-refs/knife/karambit_grid.png`, quadrant g4
  (`--ref-crop 768,512,1536,1024`).
- **Result:** IoU 0.972, outline mean 0.16 % and p95 0.47 %, extra 1.1 %, missing 1.7 %, mirrored and turned -14°:
  `near-match`. The owner had already approved this shape on 27 Nov.
- **The critics** (two sub-agents, separately, neither told the other's verdict): **9/10 GO** and **9/10 GO**.
  - Every difference was under about 1 % of the length.
  - What they would touch:
    - the ring collar: a small step before the ring is cut to a straight diagonal;
    - the blade's back curve near the tip: a hair fat, with the point a hair blunt;
    - the guard notch and the finger grooves: a hair deep.
  - Critic B rebuilt the mask and the fit by hand and got IoU 0.974.

### What the critics taught the method

- **A painted concept with a glow:** the glow halo counts as weapon, so ours reads "fat" there (0.957 with the glow
  left out). Raise `--tol`, or crop or clean the reference, when the concept has rim light or glow.
- **A model traced from the same picture** scores high by construction. The check proves the trace, not the design.
  When the reference only exists as that one picture, say so in the notes.
- **One view only judges one view.** When a top view or a photo of the thickness exists, check the `_y` / `_z` render
  against it too.
