# Previews of hunt_props3 (the toaster, oven, sinks, fridge, sliding door, piano), each SHUT and OPEN, Cycles, an R15
# stand-in for scale.   blender -b --factory-startup -P tools/roblox/hunt_props3_pv.py -- <out dir> --no-glb
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import arenakit as K
from arenakit import Tr, Ry, Rx
import hunt_props3 as P3
import r15_standin as R

OUT = K.ARGS[0]
D = math.radians
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
def at(x, z=0.0, y=0.0): return Tr(x, y, z)

# the toasters on a counter: toast down / toast up, lever down
K.B('zz_counter', 'd9d4ca', -2, 0, -1.5, 5, 3.2, 1.5, bev=0.05)
for (x, up) in ((0.0, False), (3.0, True)):
    M = at(x, y=3.2)
    P3.toaster(M)
    for s in P3.TOASTER['slots']:
        P3.toast('hx_toast', M @ Tr(s[0], s[1] + (P3.TOASTER['pop'] if up else 0.0), s[2]))
# the ovens: shut / open
for (x, op) in ((12.0, False), (19.0, True)):
    M = at(x)
    P3.stove(M)
    h = P3.OVEN['hinge']
    P3.oven_door('hx_ovendoor', M @ Tr(*h) @ (Rx(D(P3.OVEN['open_deg'])) if op else Tr(0, 0, 0)))
# the kitchen sink run and the bathroom basin
P3.sinkunit(at(34.0))
P3.basin(at(46.0))
# the fridges: shut / both doors open
for (x, op) in ((56.0, False), (64.0, True)):
    M = at(x)
    P3.fridge(M)
    for d, fn in (('top', P3.fridge_top), ('bottom', P3.fridge_bottom)):
        fn('hx_fridge' + d, M @ Tr(*P3.FRIDGE[d]['hinge']) @ (Ry(D(P3.FRIDGE['open_deg'] * (1.0 if d == 'bottom' else 0.75))) if op else Tr(0, 0, 0)))
# the sliding doors in a wall: shut / open
for (x, op) in ((76.0, False), (104.0, True)):
    M = at(x)
    for (a, b) in ((-4, -0.1), (20.1, 24)): K.B('zz_wall', 'e6e0d4', x + a, 0, -0.5, x + b, 12, 0.5, bev=0.05)
    K.B('zz_wall', 'e6e0d4', x - 0.1, 9.95, -0.5, x + 20.1, 12, 0.5, bev=0.05)
    P3.slide_fixed('hx_slidefixed', M)
    P3.slide_leaf('hx_slide2', M @ Tr(P3.SLIDE['travel'] if op else 0.0, 0, 0))
# the piano, two keys pressed (E4 and F#4)
M = at(130.0)
P3.piano(M)
for k in P3.PIANO['keys']:
    pr = Rx(D(P3.PIANO['press_deg'])) if k['note'] in ('E4', 'F#4') else Tr(0, 0, 0)
    (P3.key_white if k['kind'] == 'w' else P3.key_black)('hx_key' + k['kind'], M @ Tr(*k['at']) @ pr)

K.B('zz_floor', 'b9b3a8', -10, -0.2, -10, 150, 0.0, 20, bev=0.0, flat=True)
for (x, z) in ((-3.5, 2.5), (9.5, 3.0), (29.5, 3.5), (52.0, 3.5), (73.0, 3.5), (126.0, 5.0)):
    R.body('zz_r15', R.stood(x, z, math.pi * 0.85))
views = [
    ('toaster', (5.2, 6.6, 6.2), (1.6, 3.9, 0.0), 45),
    ('oven', (21.0, 6.8, 13.0), (15.5, 2.6, 0.0), 35),
    ('oven_in', (21.2, 3.4, 6.2), (19.0, 1.6, 0.0), 38),
    ('sink', (37.5, 9.2, 7.5), (34.0, 3.0, -0.3), 38),
    ('basin', (48.5, 7.0, 5.0), (46.0, 3.0, 0.0), 40),
    ('fridge', (66.5, 7.5, 15.0), (60.0, 4.4, 0.5), 35),
    ('fridge_in', (66.0, 5.5, 8.0), (64.0, 4.0, 0.0), 38),
    ('slide_shut', (86.0, 6.0, 22.0), (86.0, 5.0, 0.0), 40),
    ('slide_open', (114.0, 6.0, 22.0), (114.0, 5.0, 0.0), 40),
    ('slide_end', (97.5, 11.0, 4.5), (95.0, 4.0, 0.0), 30),
    ('piano', (136.0, 6.2, 12.5), (130.0, 2.6, 0.6), 35),
    ('keys', (131.2, 4.4, 3.6), (129.4, 2.6, 0.9), 40),
]
_orig = bpy.ops.render.render
def _render(*a, **kw):
    sc = bpy.context.scene; sc.cycles.samples = 64; sc.cycles.use_denoising = True
    return _orig(*a, **kw)
bpy.ops.render.render = _render
K.finish('props3_pv', OUT, OUT, views, prefix='p3', sky=(0.62, 0.64, 0.68))
