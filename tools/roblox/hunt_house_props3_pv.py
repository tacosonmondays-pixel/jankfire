# Previews of hunt_house_props3 (every piece the vehicles session remodels for THE HOUSE), each SHUT and OPEN, Cycles,
# R15 stand-ins for scale.   blender -b --factory-startup -P tools/roblox/hunt_house_props3_pv.py -- <out dir> --no-glb
#   (--views=a,b: only those views)
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import arenakit as K
from arenakit import Tr, Ry, Rx
import hunt_house_props3 as P3
import r15_standin as R

OUT = K.ARGS[0]
D = math.radians
I = Tr(0, 0, 0)
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
def at(x, z=0.0, y=0.0): return Tr(x, y, z)
def wall_with_opening(x, z, w, h=9.5, lining=True):
    for (a, b) in ((-3, 0), (w, w + 3)): K.B('zz_wall', 'e6e0d4', x + a, 0, z - 0.5, x + b, 12, z + 0.5, bev=0.05)
    K.B('zz_wall', 'e6e0d4', x, h, z - 0.5, x + w, 12, z + 0.5, bev=0.05)
    if lining:
        K.B('zz_wall', 'f2efe8', x, h - 0.4, z - 0.5, x + w, h, z + 0.5, bev=0.05)
        for (u0, u1) in ((0, 0.4), (w - 0.4, w)): K.B('zz_wall', 'f2efe8', x + u0, 0, z - 0.5, x + u1, h, z + 0.5, bev=0.05)

# ---- row 1: the kitchen and the sliding door and the piano
K.B('zz_counter', 'd9d4ca', -2, 0, -1.5, 5, 3.2, 1.5, bev=0.05)
for (x, up) in ((0.0, False), (3.0, True)):
    M = at(x, y=3.2)
    P3.toaster(M)
    for s in P3.TOASTER['toast_down']:
        P3.toast('hx_toast', M @ Tr(s[0], s[1] + (P3.TOASTER['pop'] if up else 0.0), s[2]))
for (x, op) in ((12.0, False), (19.0, True)):
    M = at(x)
    P3.stove(M)
    P3.oven_door('hx_ovendoor', M @ Tr(*P3.OVEN['hinge']) @ (Rx(D(P3.OVEN['open_deg'])) if op else I))
P3.sinkunit(at(34.0))
P3.basin(at(46.0))
for (x, op) in ((56.0, False), (64.0, True)):
    M = at(x)
    P3.fridge(M)
    P3.fridge_top('hx_fridgetop', M @ Tr(*P3.FRIDGE['top']['hinge']) @ (Ry(D(P3.FRIDGE['open_deg'] * 0.75)) if op else I))
    P3.fridge_bottom('hx_fridgebot', M @ Tr(*P3.FRIDGE['bottom']['hinge']) @ (Ry(D(P3.FRIDGE['open_deg'])) if op else I))
for (x, op) in ((76.0, False), (104.0, True)):
    M = at(x)
    for (a, b) in ((-4, -0.1), (20.1, 24)): K.B('zz_wall', 'e6e0d4', x + a, 0, -0.5, x + b, 12, 0.5, bev=0.05)
    K.B('zz_wall', 'e6e0d4', x - 0.1, 9.95, -0.5, x + 20.1, 12, 0.5, bev=0.05)
    P3.slide_fixed('hx_slidefixed', M)
    s = P3.SLIDE
    P3.slide_leaf('hx_slide', M @ (Tr(s['travel'], 0, s['step'][2]) if op else I))
M = at(130.0)
P3.piano(M)
for k in P3.PIANO['keys']:
    pr = Rx(D(P3.PIANO['press_deg'])) if k['note'] in ('E4', 'F#4') else I
    (P3.key_white if k['kind'] == 'w' else P3.key_black)('hx_pkey_' + k['kind'], M @ Tr(*k['at']) @ pr)

# ---- row 2 (z 40): the bathroom, the laundry, the back doors
Z2 = 40.0
for (x, op) in ((0.0, False), (6.0, True)):
    M = at(x, Z2)
    P3.toilet(M)
    h = P3.TOILET['hinge']
    P3.toilet_seat('hx_toiletseat', M @ Tr(*h) @ (Rx(D(P3.TOILET['seat_open'])) if op else I))
    P3.toilet_lid('hx_toiletlid', M @ Tr(*h) @ (Rx(D(P3.TOILET['lid_open'])) if op else I))
P3.vanity(at(20.0, Z2))
P3.bathtub(at(36.0, Z2))
# the laundry: the dryer and the washer shut (a body curled in the washer's drum, seen through the glass), then both open
from mathutils import Matrix
CURL = {'RightHip': Rx(D(105)), 'LeftHip': Rx(D(105)), 'RightKnee': Rx(D(-125)), 'LeftKnee': Rx(D(-125)), 'Waist': Rx(D(30)),
        'RightShoulder': Rx(D(70)), 'LeftShoulder': Rx(D(70)), 'RightElbow': Rx(D(60)), 'LeftElbow': Rx(D(60)), 'Neck': Rx(D(20))}
L_ = P3.LAUNDRY
for (x, kind, op) in ((50.0, 'dryer', False), (56.0, 'washer', False), (62.0, 'dryer', True), (68.0, 'washer', True)):
    M = at(x, Z2)
    (P3.washer if kind == 'washer' else P3.dryer)(M)
    door = P3.washer_door if kind == 'washer' else P3.dryer_door
    door(L_['washer_door'] if kind == 'washer' else L_['dryer_door'], M @ Tr(*L_['door_hinge']) @ (Ry(D(L_['door_open_deg'])) if op else I))
    if kind == 'washer':
        R.body('zz_r15', M @ Tr(*L_['player_at']) @ Matrix.Rotation(D(-60), 4, 'Z') @ Matrix.Scale(L_['player_scale'], 4) @ Tr(0, 0.2, 0.3), CURL)
# the toy chest shut / open, and the basketball (its maps on in the preview)
for (x, op) in ((74.0, False), (81.0, True)):
    M = at(x, Z2 + 6)
    P3.toychest(M)
    P3.toychest_lid('hx_toychestlid', M @ Tr(*P3.TOYCHEST['hinge']) @ (Rx(D(P3.TOYCHEST['open_deg'])) if op else I))
P3.basketball('hx_bball', at(88.0, Z2 + 6, 1.2))
for (x, name) in ((90.0, 'hx_doorbackSix'), (102.0, 'hx_doorbackSeven')):
    w = P3.DOORS[name]['opening']
    wall_with_opening(x, Z2, w)
    P3.door_back(name, at(x, Z2) @ (Ry(D(-35)) if name == 'hx_doorbackSeven' else I))

# ---- row 3 (z 80): the garage
Z3 = 80.0
for (x, op) in ((0.0, False), (10.0, True)):
    M = at(x, Z3)
    P3.freezer(M)
    P3.freezer_lid('hx_freezerlid', M @ Tr(*P3.FREEZER['hinge']) @ (Rx(D(P3.FREEZER['open_deg'])) if op else I))
P3.workbench(at(26.0, Z3))
P3.shelving(at(44.0, Z3))
P3.bikes(at(60.0, Z3))
K.B('zz_wall', 'e6e0d4', 18, 0, Z3 - 2.6, 52, 9, Z3 - 2.0, bev=0.05)

# ---- row 4 (z 120): the sofas
Z4 = 120.0
P3.sofa3(at(0.0, Z4)); P3.sofa2(at(18.0, Z4)); P3.armchair(at(32.0, Z4)); P3.sectional(at(52.0, Z4))

K.B('zz_floor', 'b9b3a8', -12, -0.2, -12, 150, 0.0, 140, bev=0.0, flat=True)
for (x, z) in ((-3.5, 2.5), (9.5, 3.0), (29.5, 3.5), (52.0, 3.5), (73.0, 3.5), (126.0, 5.0), (-3.0, Z2 + 3), (15.0, Z2 + 3.5),
               (31.0, Z2 + 4), (46.5, Z2 + 3), (-5.5, Z3 + 3), (21.0, Z3 + 3), (55.0, Z3 + 3), (-10.0, Z4 + 3)):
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
    ('slide_top', (96.5, 12.5, 3.0), (96.0, 9.0, -0.2), 30),
    ('piano', (136.0, 6.2, 12.5), (130.0, 2.6, 0.6), 35),
    ('keys', (131.2, 4.4, 3.6), (129.4, 2.6, 0.9), 40),
    ('toilet', (8.0, 5.8, Z2 + 8.0), (3.0, 1.6, Z2 + 0.5), 40),
    ('toilet_in', (7.0, 4.6, Z2 + 3.8), (6.0, 1.0, Z2 + 0.6), 42),
    ('vanity', (24.0, 7.8, Z2 + 9.0), (20.0, 3.4, Z2), 40),
    ('tub', (43.0, 10.0, Z2 + 13.0), (36.0, 1.0, Z2), 35),
    ('laundry', (59.0, 7.5, Z2 + 13.0), (59.0, 2.0, Z2), 40),
    ('washer_in', (56.0, 3.0, Z2 + 6.5), (56.0, 2.0, Z2), 40),
    ('drum_open', (70.5, 3.6, Z2 + 6.0), (68.0, 2.0, Z2 + 0.5), 42),
    ('toychest', (80.0, 6.0, Z2 + 13.0), (77.5, 1.0, Z2 + 6), 40),
    ('ball', (90.2, 2.4, Z2 + 9.0), (88.0, 1.2, Z2 + 6), 32),
    ('doors', (96.5, 6.0, Z2 + 20.0), (97.0, 4.8, Z2), 40),
    ('slide_in', (77.6, 5.2, -4.5), (76.9, 4.9, 0.0), 40),
    ('slide_out', (77.6, 5.2, 4.5), (76.9, 4.9, 0.0), 40),
    ('freezer', (10.5, 8.0, Z3 + 11.0), (5.0, 1.8, Z3), 38),
    ('workbench', (30.0, 6.8, Z3 + 10.0), (26.0, 4.2, Z3 - 0.5), 40),
    ('shelving', (47.0, 5.5, Z3 + 12.0), (44.0, 4.0, Z3), 40),
    ('bikes', (67.5, 4.8, Z3 + 6.5), (60.0, 1.8, Z3), 40),
    ('sofas', (12.0, 9.0, Z4 + 22.0), (9.0, 1.6, Z4), 35),
    ('sectional', (42.0, 10.0, Z4 + 22.0), (46.0, 1.5, Z4), 35),
]
# (the ball's maps on its mesh, for the preview: the kit itself carries only the colour key; the game's surfaces give the maps)
BALLMAPS = os.path.join(os.environ.get('BALLMAPS', ''), '')
_flush0 = K.flush
def _flush_ball(*a, **k):
    objs = _flush0(*a, **k)
    if BALLMAPS and os.path.exists(BALLMAPS + 'basketball_color.png'):
        for o in objs:
            if o.name.startswith('hx_bball'):
                mt = bpy.data.materials.new('ball'); mt.use_nodes = True
                N_, L2 = mt.node_tree.nodes, mt.node_tree.links
                bs = N_['Principled BSDF']; bs.inputs['Roughness'].default_value = 0.7
                tc = N_.new('ShaderNodeTexImage'); tc.image = bpy.data.images.load(BALLMAPS + 'basketball_color.png'); L2.new(tc.outputs['Color'], bs.inputs['Base Color'])
                tn = N_.new('ShaderNodeTexImage'); tn.image = bpy.data.images.load(BALLMAPS + 'basketball_normal.png'); tn.image.colorspace_settings.name = 'Non-Color'
                nm = N_.new('ShaderNodeNormalMap'); L2.new(tn.outputs['Color'], nm.inputs['Color']); L2.new(nm.outputs['Normal'], bs.inputs['Normal'])
                o.data.materials.clear(); o.data.materials.append(mt)
    for o in objs:                                   # (the preview's glass as see-through as the game's: Glass at 0.35)
        if '__glass_' in o.name:
            for mt in o.data.materials:
                if mt and mt.use_nodes: mt.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.18
    return objs
K.flush = _flush_ball
# (a soft light inside the shut washer's drum, for the preview only: Cycles leaves a closed drum black, where the game's
# ambient light still shows what's in it)
from mathutils import Vector as _V
_ld = bpy.data.lights.new('drumlight', 'POINT'); _ld.energy = 25; _ld.shadow_soft_size = 0.8
_lo = bpy.data.objects.new('drumlight', _ld); bpy.context.scene.collection.objects.link(_lo)
_lo.location = (K.P @ _V((56.0, 2.6, Z2 + 1.4, 1))).xyz
PICK = [a.split('=', 1)[1].split(',') for a in K.FLAGS if a.startswith('--views=')]
if PICK: views = [v for v in views if v[0] in PICK[0]]
_orig = bpy.ops.render.render
def _render(*a, **kw):
    sc = bpy.context.scene; sc.cycles.samples = 64; sc.cycles.use_denoising = True
    return _orig(*a, **kw)
bpy.ops.render.render = _render
K.finish('props3_pv', OUT, OUT, views, prefix='p3', sky=(0.62, 0.64, 0.68))
