# Preview renders of HOUSE HUNT's second item models (hunt_items2.py): each table version from three sides, and each held
# version in an R15 stand-in's right hand (the weld hunt_items2 documents), arm raised in Roblox's tool pose and hanging.
#   blender -b --factory-startup -P tools/roblox/hunt_items2_sheet.py -- <preview dir> [id ...]
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import arenakit as K
from arenakit import Tr, Ry, Rx
import hunt_items2 as HI
import r15_standin as R

OUT = K.ARGS[0] if K.ARGS else os.path.join(K.HERE, 'out_hunt_items2_pv')
ONLY = K.ARGS[1:] or list(HI.ITEMS)
D = math.radians

for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
# a stand-in per item, in a row behind the tables: arm raised (the tool pose), the forearm a little bent; and a second
# row with the arm hanging
RAISED = {'RightShoulder': Rx(D(80)), 'RightElbow': Rx(D(12))}
HANG = {'RightShoulder': Rx(D(6))}
fists = {}
for i, it in enumerate(HI.ITEMS):
    x = -18 + i * 7
    cf = R.body('zz_r15', R.stood(x, 14), RAISED)
    fists[it] = cf['RightHand'] @ HI.C0_R15
    cf2 = R.body('zz_r15', R.stood(x, 26), HANG)
    fists[it + '_hang'] = cf2['RightHand'] @ HI.C0_R15
HI.build(spread=True, hand=lambda it: fists[it])
# the hanging copies (the same builders again, in the second row's hands)
for it in HI.ITEMS:
    F = fists[it + '_hang']
    if it == 'beartrap':
        HI.beartrap('zz_hang', F @ HI.m3(((0, 1, 0), (0, 0, 1), (1, 0, 0))) @ Tr(0, -1.09, 0), shut=True, chain=False)
    else:
        {'medkit': HI.medkit, 'bandage': HI.bandage_held, 'bat': HI.bat, 'spray': HI.spray, 'taser': HI.taser,
         'propgun': HI.propgun}[it]('zz_hang', F)
K.B('zz_floor', 'cfc9bd', -40, -0.2, -12, 50, 0.0, 40, bev=0.0, flat=True)

TABLE_AT = {'medkit': (-12, 0), 'bandage': (-8, 0), 'bat': (-2, 0), 'spray': (3, 0), 'taser': (6, 0), 'propgun': (10, 0), 'beartrap': (15, 0)}
views = []
for i, it in enumerate(HI.ITEMS):
    if it not in ONLY: continue
    x, z = TABLE_AT[it]
    r = 5.5 if it not in ('bat',) else 7.5
    for (tag, a, h) in (('a', 35, 2.6), ('b', 145, 2.0), ('c', 250, 4.2)):
        views.append(('%s_%s' % (it, tag), (x + r * math.sin(D(a)), h + (0.6 if it == 'spray' else 0), z + r * math.cos(D(a))), (x, 1.25 if it == 'spray' else 0.5, z), 46 if it == 'spray' else 50))
    hx = -18 + i * 7
    views.append(('%s_hand' % it, (hx + 6.5, 4.6, 14 - 7.5), (hx + 0.8, 3.0, 14 - 1.5), 45))
    views.append(('%s_hang' % it, (hx + 5.5, 3.6, 26 - 6.5), (hx + 0.6, 2.3, 26), 45))
if 'beartrap' in ONLY:
    views.append(('beartrap_floor', (25, 5.5, 7.5), (25, 0.3, 0), 45))
K.finish('hunt_items2_pv', OUT, OUT, views, prefix='it', sky=(0.62, 0.64, 0.68))
