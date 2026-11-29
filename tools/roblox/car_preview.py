# Preview renders of a car_detail.py car with its baked maps (the .blend it saves with --preview): front, side, rear,
# through the side window, an R15 stand-in beside it for scale. Views in Roblox axes (studs), front +z.
#   blender -b <out>/<id>.blend -P tools/roblox/car_preview.py -- <out dir> <id> [glass alpha]
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import arenakit as K
from arenakit import Tr, Ry
import r15_standin as R

OUT, CID = K.ARGS[0], K.ARGS[1]
for o in bpy.data.objects:
    if o.name == 'glass':
        m = o.data.materials[0]; m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = float(K.ARGS[2]) if len(K.ARGS) > 2 else 0.85
K.B('zz_floor', 'b9b3a8', -40, -0.2, -40, 40, 0.0, 40, bev=0.0, flat=True)
R.body('zz_r15', R.stood(8.5, 3.0, math.pi * 0.85))
K.flush()
views = [('fl', (14, 9, 20), (0, 3, 0), 40), ('side', (26, 6, 0), (0, 3.2, 0), 40), ('rr', (-14, 9, -20), (0, 3, 0), 40),
         ('window', (8.5, 5.5, 2.0), (0, 3.4, -0.5), 38), ('front', (0, 4.5, 26), (0, 3.2, 0), 40)]
_orig = bpy.ops.render.render
def _render(*a, **kw):
    sc = bpy.context.scene; sc.cycles.samples = 96; sc.cycles.use_denoising = True
    return _orig(*a, **kw)
bpy.ops.render.render = _render
K.render_previews(OUT, views, CID, sky=(0.62, 0.64, 0.68))
