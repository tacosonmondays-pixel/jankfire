# THE TRAINING REDO KIT (20 Nov 2026; vault Hubs/Training redo plan.md): the shaped pieces of the new compound
# (studio-tools/TrainingCompound.luau builds the big surfaces out of plain parts and places these). The 16 Nov way
# (training_models.py): a few big shapes, a 2-step bevel and a Weighted Normal, nothing under about a third of a stud,
# flat quiet colours; the 20 Nov layer on top is a SUBTLE texture, put on in Studio by MaterialVariants (the builder
# picks one per piece colour: walls plaster, piers and frames paint, slate masses slate). The old kit's cover wall,
# cover block, bench, target and grapple hoop (tv_*) are used as they are.
# 1 unit = 1 stud, Z up, a model's front faces -Y (Roblox +Z after the import), the floor is z 0 unless said.
#   tr_portal     a deep framed opening 16 wide x 14 high inside, 6 deep, 3-stud jambs and head, cut top corners
#   tr_portalBig  the same, 24 x 16 (the gatehouse's portal onto the balcony)
#   tr_parapet    an 8-long run of the balcony's parapet: a slate plinth, a pale body, a thick rounded cap, 3.2 high
#   tr_post       a distance post 2.4 x 2.4 x 6.6: a slate foot, a shaft, a sunk plate on its front, a rounded cap
#   tr_tower      the gantry's tower 8.8 x 8.8 x 16.2: plinth, body with cut corners, two bands, sunk panels, cap
#   tr_crown      the TOP's arch: two legs and a heavy lintel, 24 wide x 17.5 high x 4 deep, an amber strip under it
#   tr_desk       the tutorial console's desk 8.4 x 3 x 3.05 (the screen and its light are the builder's)
#   tr_projector  a ceiling projector ring, 10 across (z 0 = the ceiling; it hangs 1.4)
#   tr_lamp       a wall light: a chunky housing with a white panel, 3.2 x 1.1 x 4.2 (front -Y, z 0 = its foot)
# run: blender -b --factory-startup -P tools/roblox/training_redo_models.py -- <out_dir> [preview.jpg]
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from structkit import *
from structkit import _emit
import training_props       # (3 Dec 2026, the prop audit: one-piece rebuilds of the live compound's pieces, training_props.py)

WALL, WALL2, PIER, PIER2, TRIM = 'c9c3b8', 'd3cec4', '8e9197', '7b7f87', 'e4e0d6'
SLATE, DEEP, AMBER, WHITE, TEAL = '5f646e', '4f545d', 'f0a53a', 'f4f6f8', '8fd8cf'
reset()

# ------------------------------------------------------------------ tr_portal, tr_portalBig (training_props: one frame, the rail sunk)
training_props.portal_small(); keep('tr_portal')
training_props.portal_big(); keep('tr_portalBig')

# ------------------------------------------------------------------ tr_parapet (training_props: one flush profile)
training_props.parapet(); keep('tr_parapet')

# ------------------------------------------------------------------ tr_post (training_props)
training_props.post(); keep('tr_post')

# ------------------------------------------------------------------ tr_tower (the gantry's: its cap carries the beam)
soft('plastic', DEEP, 8.8, 8.8, 1.0, 0, 0, 0.5, 0.3, pick='up', segs=2, small=0.0)
soft('plastic', PIER2, 8.0, 8.0, 14.0, 0, 0, 1.0 + 7.0, 1.2, pick='up', segs=3, small=0.15)
for zb in (5.5, 10.5):
    soft('plastic', TRIM, 8.5, 8.5, 0.7, 0, 0, zb, 1.3, pick='up', segs=3, small=0.12)
for a in range(4):
    M = RZ(a * math.pi / 2)
    for z0, z1 in ((1.6, 5.0), (6.0, 10.0), (11.0, 14.6)):
        bx('plastic', WALL2, 4.6, 0.4, z1 - z0, 0, -3.85, (z0 + z1) / 2, 0.12, M=M)
soft('plastic', TRIM, 8.8, 8.8, 1.2, 0, 0, 15.0 + 0.6, 0.5, pick='all', segs=2, small=0.0)
keep('tr_tower')

# ------------------------------------------------------------------ tr_crown (training_props: one arch body)
training_props.crown(); keep('tr_crown')

# ------------------------------------------------------------------ tr_desk (training_props)
training_props.desk(); keep('tr_desk')

# ------------------------------------------------------------------ tr_projector (z 0 = the ceiling)
cy('plastic', PIER2, 5.0, 0.6, 0, 0, -0.3, segs=32, bevel=0.2)
lathe('plastic', TRIM, ring_prof(4.4, 0.6, 10), segs=40, cap=False, M=T(0, 0, -0.9))
cy('plastic', DEEP, 3.0, 0.5, 0, 0, -1.0, segs=32, bevel=0.15)
cy('neon', TEAL, 1.2, 0.2, 0, 0, -1.3, segs=24, bevel=0.05)
keep('tr_projector')

# ------------------------------------------------------------------ tr_lamp (training_props: the panel recessed)
training_props.lamp(); keep('tr_lamp')

export_all('training_redo.glb')
if len(sys.argv) > sys.argv.index('--') + 2:
    preview(sys.argv[sys.argv.index('--') + 2], cols=5)
