# Close previews of THE HOUSE's new grill (shut; open with its coal bed glowing) and beanbag (front, back, side), an R15
# stand-in beside each for scale.   blender -b --factory-startup -P tools/roblox/hunt_grill_bean_pv.py -- <out dir> --no-glb
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import arenakit as K
from arenakit import Tr, Ry, Rx
import hunt_house_props2 as P2
import r15_standin as R

OUT = K.ARGS[0] if K.ARGS else os.path.join(K.HERE, 'out_grill_bean_pv')
D = math.radians
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
K.B('zz_floor', 'cfc9bd', -20, -0.2, -15, 60, 0.0, 15, bev=0.0, flat=True)
# the grill shut, and open with its glow
P2.grill(Tr(0, 0, 0)); P2.grill_lid(P2.M_, Tr(*P2.GRILL['hinge']))
G2 = Tr(12, 0, 0)
P2.grill(G2); P2.grill_lid(P2.M_, G2 @ Tr(*P2.GRILL['hinge']) @ Rx(D(-100))); P2.grill_ember('hx_grillember', G2)
R.body('zz_r15', R.stood(5.5, 1.5, math.pi))
# two beanbags
P2.beanbag(Tr(26, 0, 0)); P2.beanbag(Tr(36, 0, 0) @ Ry(D(150)))
R.body('zz_r15', R.stood(31, 2.5, math.pi))
views = [
    ('grill_shut', (-3.5, 6.0, 9.0), (-0.3, 2.6, 0), 40),
    ('grill_open', (12 + 2.5, 7.5, 8.5), (12 - 0.3, 2.8, -0.3), 40),
    ('bean_front', (26 + 3.5, 4.5, 8.5), (26, 1.2, 0), 40),
    ('bean_back', (26 - 5.0, 4.0, -7.0), (26, 1.2, 0), 40),
    ('bean_pair', (31, 7.0, 15.0), (31, 1.5, 0), 40),
]
K.finish('grill_bean_pv', OUT, OUT, views, prefix='gb', sky=(0.62, 0.64, 0.68))
