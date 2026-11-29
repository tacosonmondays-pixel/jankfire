# Before / after of THE HOUSE's furniture (hunt_house_props as the game draws it today, with hunt-mode's SQUASH, against
# hunt_house_props2), an R15 and an R6 stand-in standing between them, an R15 seated on each where it is a seat (the seat
# spots: HuntBuild's SEATS then, hunt_house_props2.SEATS2 now). Also measures both (their tops) into <out>/measure.json.
#   blender -b --factory-startup -P tools/roblox/hunt_furn2_sheet.py -- <out dir> [kind ...] --no-glb
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Matrix, Vector
import arenakit as K
from arenakit import Tr, Ry, Rx
import hunt_house_props as P0
import hunt_house_props2 as P2
import hunt_house_layout as L
import r15_standin as R

OUT = K.ARGS[0] if K.ARGS else os.path.join(K.HERE, 'out_furn2_pv')
KINDS = list(P2.DRAW2) + list(P2.DRAW2_TAB)
ONLY = K.ARGS[1:] or KINDS
OLD_SEATS = {'sofa3': [(-6, 2.9, 0.6)], 'sofa2': [(-3, 2.9, 0.6)], 'armchair': [(0, 2.9, 0.6)], 'chair': [(0, 3.2, 0.1)],
             'stool': [(0, 4.0, 0)], 'bench': [(-2, 3.0, 0)], 'patiochair': [(0, 2.6, 0.1)], 'lounger': [(0, 2.3, 0)],
             'officechair': [(0, 3.1, 0)], 'beanbag': [(0, 2.3, 0.4)]}

def bounds_of(fn):
    before = {k: len(v) for k, v in K.PIECES.items()}
    fn()
    lo, hi = [1e9] * 3, [-1e9] * 3
    for k, items in K.PIECES.items():
        for bm, M in items[before.get(k, 0):]:
            for v in bm.verts:
                w = M @ v.co
                for i in range(3): lo[i] = min(lo[i], w[i]); hi[i] = max(hi[i], w[i])
    return lo, hi

def old_draw(kind, M):
    if kind in L.SQUASH: M = M @ Matrix.Diagonal((1.0, L.SQUASH[kind], 1.0, 1.0))
    if kind in ('storetable', 'umbrella'): getattr(P0, kind)(M, 'items'); return
    P0.DRAW[kind](M)

def new_draw(kind, M):
    if kind in P2.DRAW2_TAB: P2.DRAW2_TAB[kind](M, 'items'); return
    P2.DRAW2[kind](M)
    if kind == 'grill':                                       # (its lid, shut, as HuntFun hangs it)
        P2.grill_lid(P2.M_, M @ Tr(*P2.GRILL['hinge']))

for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
views, meas = [], {}
cells = [k for k in KINDS if k in ONLY]
for i, kind in enumerate(cells):
    col, row = i % 5, i // 5
    X, Z = col * 130.0, row * 170.0
    w = L.KINDS[kind][0][0]
    xo, xn = X - (w / 2 + 6.0), X + (w / 2 + 6.0)
    K.B('zz_floor', 'cfc9bd', -w - 20, -0.2, -22, w + 20, 0.0, 22, bev=0.0, flat=True, M=Tr(X, 0, Z))
    lo0, hi0 = bounds_of(lambda: old_draw(kind, Tr(xo, 0, Z)))
    lo1, hi1 = bounds_of(lambda: new_draw(kind, Tr(xn, 0, Z)))
    meas[kind] = {'old_top': round(hi0[1], 2), 'new_top': round(hi1[1], 2)}
    R.body('zz_r15', R.stood(X - 2.4, Z + 2.0, math.pi))       # (facing the camera)
    R.body6('zz_r15', Tr(X + 2.4, 0, Z + 2.0) @ Ry(math.pi))
    for (seats, x0) in ((OLD_SEATS.get(kind), xo), (P2.SEATS2.get(kind), xn)):
        if not seats: continue
        sx, sy, sz = seats[0]
        Mh, pose = R.sat(x0 + sx, sy, Z + sz, math.pi)
        R.body('zz_r15', Mh, pose)
    span = 2 * w + 16.0
    d = max(span * 1.02, 22.0)
    views.append(('%s' % kind, (X, 3.0 + 0.22 * d, Z + d), (X, 2.6, Z), 35))
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'measure.json'), 'w') as f: json.dump(meas, f, indent=1)
for k, m in meas.items(): print('MEASURE %-12s old %5.2f new %5.2f' % (k, m['old_top'], m['new_top']))
K.finish('furn2_pv', OUT, OUT, views, prefix='fu', sky=(0.62, 0.64, 0.68))
