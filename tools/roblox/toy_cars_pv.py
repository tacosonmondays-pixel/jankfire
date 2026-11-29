# Previews of toy_cars.hatch (or the old garage car, for the critics) from the same cameras as car_preview.py, an R15
# stand-in beside it.   blender -b --factory-startup -P tools/roblox/toy_cars_pv.py -- <out dir> new|old --no-glb
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import arenakit as K
from arenakit import Tr
import r15_standin as R

OUT, WHICH = K.ARGS[0], (K.ARGS[1] if len(K.ARGS) > 1 else 'new')
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
if WHICH == 'old':
    import vehicle_port as VP
    VP.hunt_car('car', Tr(0, 0, 0))
else:
    import toy_cars as TC
    TC.hatch(Tr(0, 0, 0), model='car')
K.B('zz_floor', 'b9b3a8', -40, -0.2, -40, 40, 0.0, 40, bev=0.0, flat=True)
R.body('zz_r15', R.stood(8.5, 3.0, math.pi * 0.85))
views = [('fl', (14, 9, 20), (0, 3, 0), 40), ('side', (26, 6, 0), (0, 3.2, 0), 40), ('rr', (-14, 9, -20), (0, 3, 0), 40),
         ('front', (0, 4.5, 26), (0, 3.2, 0), 40)]
K.finish('toycar_pv', OUT, OUT, views, prefix='car_' + WHICH, sky=(0.62, 0.64, 0.68))
