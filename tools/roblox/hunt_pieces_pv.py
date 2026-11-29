# Close previews of THE HOUSE's extra pieces (28 Nov): the basketball hoop with its rope net, the washer, the coffee maker,
# the toaster and the mug, an R15 stand-in for scale; the old hoop beside the new.
#   blender -b --factory-startup -P tools/roblox/hunt_pieces_pv.py -- <out dir> --no-glb
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import arenakit as K
from arenakit import Tr, Ry, Rx
import hunt_house_props as P0
import hunt_house_props2 as P2
import r15_standin as R

OUT = K.ARGS[0] if K.ARGS else os.path.join(K.HERE, 'out_pieces_pv')
D = math.radians
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
K.B('zz_floor', 'cfc9bd', -30, -0.2, -15, 60, 0.0, 25, bev=0.0, flat=True)
K.B('zz_wall', 'bdb6aa', -30, 0.0, -0.6, 22, 20, -0.2, bev=0.0, flat=True)          # (the garage's front)
P0.hoop(Tr(-10, 0, 0)); P2.hoop(Tr(4, 0, 0))
R.body('zz_r15', R.stood(-3, 6, math.pi))
P2.washer(Tr(32, 0, 6)); R.body('zz_r15', R.stood(36.5, 8, math.pi * 0.9))
K.B('zz_counter', 'd9d4ca', 40.5, 0, 2.5, 50, 3.2, 7.5, bev=0.08)                     # (a worktop to stand them on)
P2.coffeemaker(Tr(42.5, 3.2, 5)); P2.toaster(Tr(45.6, 3.2, 5)); P2.mug('zz_mug', Tr(48, 3.2, 5))
views = [('hoop_old', (-8.5, 12.0, 15), (-10, 14.4, 2.5), 40), ('hoop_new', (5.5, 12.0, 15), (4, 14.4, 2.5), 40), ('net', (4, 11.2, 9.5), (4, 12.5, 4.0), 36),
         ('washer', (36, 4.5, 14), (32, 2.0, 6), 38), ('kitchen', (45, 5.6, 12), (45, 3.9, 5), 34)]
K.finish('pieces_pv', OUT, OUT, views, prefix='pc', sky=(0.62, 0.64, 0.68))
