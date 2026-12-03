# THE ROTUNDA'S PROP KIT (16 Nov 2026): new chunky props for the hub (studio-tools/HubRotunda*.luau places them). the
# owner after a play-test: "in the match pads theres random pots on the ground? some of the props dont look super like
# rivals ones!". the pots went; these replace the hub's weakest old bc_* props (faceted barrels for punch bags, black
# faceted tyres, a spindly glass coffee table, spiky plants, flat teal locker boxes, a thin dumbbell rack, a plank
# bench) the chunky way: few big rounded shapes, flat matte mid-value colours, nothing near-black, no metal.
# 1 unit = 1 stud, Z up, a model's front faces -Y (Roblox +Z after the import), the floor is z 0.
#   rk_planter      a square planter with a soft bush, 3.4 x 3.4, 4.7 tall
#   rk_punchbag     a free-standing heavy bag on a weighted base, 3.2 across, 7.4 tall
#   rk_tyres        two training tyres stacked, 4.2 across, 2.3 tall
#   rk_coffeetable  a low timber table on two slab legs, 4.6 x 2.6, 1.7 tall
#   rk_lockers      a bank of three lockers on a plinth, 6.4 wide, 2 deep, 7.6 tall
#   rk_dumbbells    a low rack with three pairs of round dumbbells, 4.8 long (X), 1.8 deep, 2.6 tall
#   rk_bench        a padded gym bench, 4.6 long (X), 1.5 wide, 1.9 tall
#   rk_benchLong    the same, 7.4 long, three posts (for the Grand)
#   rk_duckTrophy   a rubber-duck trophy on a plinth, 1.3 across, 2.4 tall (its metal painted per copy)
# run: blender -b --factory-startup -P tools/roblox/rotunda_props.py -- <out_dir> [preview.jpg]
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from structkit import *
import ring_props          # (3 Dec 2026, the prop audit: one-piece rebuilds of six of these, ring_props.py)

SLATE, SLATE2, DARK, CREAM, CREAM2 = '68707c', '5a616d', '4c535e', 'c4bfb5', 'b3aea4'
WOOD, WOOD2, LEAF, LEAF2, LEAF3, SOIL = 'a48f6c', '8c7758', '7f8f70', '6e7f62', '8e9c7c', '5e5650'
BAG, BAND, TYRE, HUB, IRON = '7e4a46', 'c4bfb5', '565b63', '8e939a', '5a616d'
reset()

# ------------------------------------------------------------------ rk_planter (ring_props: one pot, a leaf-card bush)
ring_props.planter(); keep('rk_planter')

# ------------------------------------------------------------------ rk_punchbag (ring_props)
ring_props.punchbag(); keep('rk_punchbag')

# ------------------------------------------------------------------ rk_tyres (ring_props: tread, open holes)
ring_props.tyres(); keep('rk_tyres')

# ------------------------------------------------------------------ rk_coffeetable (ring_props: one timber body)
ring_props.coffeetable(); keep('rk_coffeetable')

# ------------------------------------------------------------------ rk_lockers: three lockers on a plinth
soft('plastic', SLATE, 6.4, 2.0, 7.0, 0, 0, 0.6 + 3.5, 0.3, pick='all', segs=3, small=0.0)
soft('plastic', DARK, 6.2, 1.8, 0.6, 0, 0.05, 0.3, 0.15, pick='all', segs=2, small=0.0)
soft('plastic', SLATE2, 6.6, 2.2, 0.35, 0, 0, 7.72, 0.15, pick='all', segs=2, small=0.0)  # (its top above the body's: no shared plane)
for i in range(3):
    x = -2.05 + 2.05 * i
    soft('plastic', CREAM, 1.8, 0.2, 6.3, x, -1.02, 0.6 + 3.35, 0.12, pick='all', segs=2, small=0.0)
    for k in range(3):                                                                   # vents near the top
        soft('plastic', DARK, 1.0, 0.12, 0.16, x, -1.14, 5.9 + 0.32 * k, 0.06, pick='all', segs=2, small=0.0)
    soft('plastic', SLATE2, 0.18, 0.2, 0.9, x + 0.6, -1.18, 3.9, 0.08, pick='all', segs=2, small=0.0)  # the handle
keep('rk_lockers')

# ------------------------------------------------------------------ rk_dumbbells: a low rack, three pairs on it
for sx in (-1, 1):
    soft('plastic', SLATE, 0.5, 1.8, 1.9, sx * 2.15, 0, 0.95, 0.2, pick='all', segs=2, small=0.0)
for z, y in ((1.25, -0.42), (1.6, 0.42)):                                                # two rails, the back one higher
    soft('plastic', DARK, 4.4, 0.42, 0.22, 0, y, z, 0.1, pick='all', segs=2, small=0.0)
for i in range(3):
    x = -1.35 + 1.35 * i
    for y, z in ((-0.42, 1.25), (0.42, 1.6)):
        cy('plastic', HUB, 0.12, 0.7, x, y, z + 0.4, axis='x', segs=12, bevel=0.02)
        r = 0.3 + 0.06 * i
        for s in (-1, 1):
            cy('plastic', IRON, r, 0.26, x + s * 0.42, y, z + 0.4, axis='x', segs=24, bevel=0.07)
keep('rk_dumbbells')

# ------------------------------------------------------------------ rk_bench, rk_benchLong (ring_props: tapered posts; the long one drawn
# natively for the Grand, which stretched the short one 1.6 times)
ring_props.bench(); keep('rk_bench')
ring_props.benchLong(); keep('rk_benchLong')

# ------------------------------------------------------------------ rk_duckTrophy (ring_props: one smooth duck; METAL b0b4ba painted per copy)
ring_props.duckTrophy(); keep('rk_duckTrophy')

export_all('rotunda_props.glb')
if len(sys.argv) > sys.argv.index('--') + 2:
    preview(sys.argv[sys.argv.index('--') + 2], cols=4)
