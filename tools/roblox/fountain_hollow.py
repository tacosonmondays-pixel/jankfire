# THE GRAND ROTUNDA's fountain, hollow (3 Dec 2026; the owner: "also make sure the fountain is hollow too and make actual
# water!"). The hotel kit's ht_fountain was lathed with caps, so its basin was closed by a flat disc at 1.5 and its two
# dishes were near-flat tops: no bowl to hold water. ht_fountainH keeps its outline (18 across, two tiers to 10) as real
# bowls: the basin an open ring (a rounded 1.8-wide rim 2.05 high, its inner wall down to a dark floor disc, Terrain water
# in it in Studio); the lower dish a bowl 0.6 deep inside a lip 0.4 thick; the upper dish a bowl 0.5 deep; the column and
# the finial as before. 1 unit = 1 stud, Z up (structkit), its origin on the floor at the basin's middle.
#   run: blender -b --factory-startup -P tools/roblox/fountain_hollow.py -- <out_dir> [preview.jpg]
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from structkit import *

STONE, FLOOR = 'cdc2b1', '123e48'   # (under Terrain water the floor stays dark, near the water's own colour)
reset()
# the basin: an open ring, its profile closed on itself (no caps: nothing across the middle)
lathe('plastic', STONE, [(7.2, 0.0), (9.0, 0.0), (9.0, 1.5), (8.8, 1.9), (8.5, 2.05), (7.6, 2.05), (7.3, 1.9), (7.2, 1.7), (7.2, 0.0)],
      segs=40, cap=False)
cy('plastic', FLOOR, 7.25, 0.1, 0, 0, 0.05, segs=40, bevel=0.0)
# the middle: the pedestal, the lower dish (a bowl), the column, the upper dish (a bowl), the finial, one closed profile
lathe('plastic', STONE, [
    (0.0, 0.0), (2.2, 0.0), (2.2, 1.4), (1.5, 1.8), (1.25, 2.4), (1.2, 4.6), (1.35, 4.95), (1.7, 5.05),
    (3.8, 5.55), (4.0, 5.85), (4.05, 6.15), (3.95, 6.3), (3.55, 6.3), (3.4, 6.15), (3.3, 5.85), (2.6, 5.7), (1.2, 5.62),
    (0.95, 5.7), (0.8, 6.3), (0.72, 7.5), (0.85, 7.85), (2.15, 8.25), (2.3, 8.55), (2.3, 8.8), (2.2, 8.92), (1.95, 8.92),
    (1.82, 8.8), (1.72, 8.5), (1.2, 8.42), (0.55, 8.42), (0.42, 9.0), (0.35, 9.4), (0.6, 9.7), (0.45, 9.95), (0.0, 10.1),
], segs=36)
keep('ht_fountainH')
export_all('fountainH.glb')
if len(sys.argv) > sys.argv.index('--') + 2:
    preview(sys.argv[sys.argv.index('--') + 2], cols=1)
