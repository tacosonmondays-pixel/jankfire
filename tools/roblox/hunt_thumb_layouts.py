# HOUSE HUNT thumbnail layouts for hunt_thumb.py (4 Dec 2026): each config is the scene's pieces, the camera, the
# brackets and the beam. The rounds are kept: B5/B5_icon + C5 = the box version; H1..H6 = R15 avatars (H6 + H6_icon the
# latest). Inputs (none in git): HUNT_KIT = hunt_propgun.glb (blender -b --factory-startup -P tools/roblox/hunt_propgun.py
# -- <dir>), HUNT_MOCAP = a folder of h_<clip>.json from hunt_thumb_mocap.py (vault Mixamo clips), HUNT_FURN = a folder of
# furn_<kind>.glb from hunt_thumb_furn.py.
#   py tools/roblox/hunt_thumb_layouts.py <name> <out.json> [w h]
#   blender -b --factory-startup -P tools/roblox/hunt_thumb.py -- <out.json> <out.png>
import json, random, sys, math, os
name, out = sys.argv[1], sys.argv[2]
res = [int(sys.argv[3]), int(sys.argv[4])] if len(sys.argv) > 4 else [1920, 1080]
KIT = os.environ.get('HUNT_KIT', 'hunt_propgun.glb')
COL = {'blue': '1c2ff0', 'dot': '8ea2ff', 'pale': 'eef1ff', 'yellow': 'ffd21a', 'line': 'ffffff', 'lineb': '1c2ff0'}
# (round 2: the crowd's lines a step down from white, so the pale hider is the brightest thing; tops one step lighter)
COL2 = dict(COL, line='d4dbff', top='2f42f4')
TRIM = {'hpg_floorlamp0': 5.9}


def crowd(seed, xs, ys, sx, sy, props, hider_cell, hider, jit=0.55, yawspread=40, clear=()):
    rnd = random.Random(seed)
    items = []
    for j, y in enumerate([ys[0] + k * sy for k in range(int((ys[1] - ys[0]) / sy) + 1)]):
        off = (sx / 2) if j % 2 else 0
        for i, x in enumerate([xs[0] + k * sx + off for k in range(int((xs[1] - xs[0]) / sx) + 1)]):
            px, py = x + rnd.uniform(-jit, jit), y + rnd.uniform(-jit, jit)
            cell = (i, j)
            if cell in clear:
                continue
            if cell == hider_cell:
                items.append(dict(hider, at=[px, py]))
            elif cell in props:
                p = props[cell]
                items.append({'kind': p[0], 'at': [px, py], 'yaw': rnd.uniform(-60, 60), **({'name': p[1]} if len(p) > 1 else {})})
            else:
                yaw = rnd.gauss(0, yawspread)
                it = {'kind': 'body', 'at': [px, py], 'yaw': yaw}
                items.append(it)
    return items


cfgs = {}
# A: the security camera over the crowd, the hider box right of middle
cfgs['A'] = dict(seed=3, res=res, kit=KIT, col=COL, lens=85, elev=42, azim=0, dist=78, look=[1.5, 6, 1.5], cells=95,
    line_px=3.2, crease=140,
    items=crowd(11, (-26, 28), (-14, 30), 3.7, 3.3,
                {(3, 1): ('hpg_floorlamp', 'lampA'), (9, 2): ('hpg_plant', 'plantA'), (6, 4): ('hpg_bin',), (11, 5): ('hpg_stool',),
                 (2, 6): ('hpg_basket',), (8, 7): ('hpg_box',), (5, 9): ('hpg_plant',), (12, 9): ('hpg_floorlamp',), (1, 3): ('hpg_box',)},
                (8, 3), {'kind': 'hider', 'prop': 'hpg_box', 'yaw': 18, 'lift': 0.8, 'tilt': -3, 'name': 'hider'}),
    brackets=[
        {'target': 'hider', 'pad': 0.16, 'arm': 46, 'th': 7, 'square': True, 'plus': [(1.06, 1.06, 24), (-0.06, -0.06, 24)]},
        {'target': 'lampA', 'pad': 0.08, 'arm': 24, 'th': 5},
        {'target': 'plantA', 'pad': 0.08, 'arm': 24, 'th': 5},
    ])
# B: sparser, bigger, the hider right of middle with a clear lane in front of it
cfgs['B'] = dict(seed=3, res=res, kit=KIT, col=COL, lens=70, elev=40, azim=0, dist=60, look=[4.5, 4, 1.5], cells=80,
    line_px=3.4, crease=140, shadow_light=[-0.3, -0.25, 0.92], shadow_r=0.24,
    items=crowd(5, (-26, 32), (-12, 28), 5.9, 5.0,
                {(4, 4): ('hpg_floorlamp', 'lampA'), (3, 2): ('hpg_plant', 'plantA'), (7, 5): ('hpg_basket',), (5, 6): ('hpg_bin',),
                 (2, 5): ('hpg_stool',), (8, 1): ('hpg_box',)},
                (5, 3), {'kind': 'hider', 'prop': 'hpg_box', 'yaw': 14, 'lift': 1.35, 'tilt': -2, 'name': 'hider'},
                clear={(5, 2), (6, 2), (5, 1)}),
    brackets=[
        {'target': 'hider', 'pad': 0.1, 'arm': 58, 'th': 9, 'plus': [(1.09, 1.07, 28), (-0.09, -0.07, 28)]},
    ],
    marks=[[0.07, 0.9, 22, 6], [0.93, 0.1, 22, 6], [0.93, 0.9, 22, 6], [0.07, 0.1, 22, 6]])


# C (the alternate): eye level, THE HOUSE's roofline behind the crowd, the box hider in the second row
cfgs['C'] = dict(seed=4, res=res, kit=KIT, col=COL, lens=40, elev=2, azim=0, dist=52, look=[3, 10, 9], cells=80,
    line_px=3.2, crease=140, shadow_light=[-0.3, -0.25, 0.92], shadow_r=0.24,
    house={'at': [2, 90], 'size': [74, 22, 12, 10], 'windows': [(-26, 4, 5, 4), (-14, 4, 5, 4), (14, 4, 5, 4), (26, 4, 5, 4)], 'door': [0, 4.5, 8]},
    items=crowd(9, (-30, 36), (4, 44), 6.4, 6.5,
                {(2, 1): ('hpg_floorlamp',), (8, 2): ('hpg_plant',), (3, 3): ('hpg_bin',), (8, 0): ('hpg_basket',), (6, 4): ('hpg_stool',),
                 (1, 4): ('hpg_box',)},
                (5, 1), {'kind': 'hider', 'prop': 'hpg_box', 'yaw': -12, 'lift': 1.35, 'tilt': 2, 'name': 'hider', 'stride': 16},
                clear={(5, 0), (6, 0)}),
    brackets=[
        {'target': 'hider', 'pad': 0.12, 'arm': 58, 'th': 9, 'plus': [(1.09, 1.07, 28), (-0.09, -0.07, 28)]},
    ],
    marks=[[0.07, 0.9, 22, 6], [0.93, 0.1, 22, 6], [0.93, 0.9, 22, 6], [0.07, 0.1, 22, 6]])


# round 2 (critics: legs vanish, crowd competes, thin yellow, nothing to search, no seeker)
def crowd2(seed, xs, ys, sx, sy, cells, hider_cell, hider, clear=(), jit=0.5, yawspread=40):
    """like crowd(), but cells maps (i, j) -> an item dict (props, decoys, the seeker) placed at that cell"""
    rnd = random.Random(seed)
    items = []
    for j, y in enumerate([ys[0] + k * sy for k in range(int((ys[1] - ys[0]) / sy) + 1)]):
        off = (sx / 2) if j % 2 else 0
        for i, x in enumerate([xs[0] + k * sx + off for k in range(int((xs[1] - xs[0]) / sx) + 1)]):
            px, py = x + rnd.uniform(-jit, jit), y + rnd.uniform(-jit, jit)
            if (i, j) in clear: continue
            if (i, j) == hider_cell: items.append(dict(hider, at=[px, py])); continue
            if (i, j) in cells:
                d = dict(cells[(i, j)]); d.setdefault('yaw', rnd.uniform(-50, 50)); d['at'] = [px + d.pop('dx', 0), py + d.pop('dy', 0)]
                items.append(d); continue
            items.append({'kind': 'body', 'at': [px, py], 'yaw': rnd.gauss(0, yawspread)})
    return items


HIDER2 = {'kind': 'hider', 'prop': 'hpg_box', 'yaw': -22, 'lift': 2.0, 'tilt': -2, 'name': 'hider', 'stride': 16, 'legw': 0.75,
          'step': (0.0, 0.7), 'slot': (1.7, 0.42, 2.15), 'eye': 0.3}
cfgs['B2'] = dict(seed=3, res=res, kit=KIT, col=COL2, trim=TRIM, lens=70, elev=40, azim=0, dist=50, look=[5, 4.5, 2.0], cells=80,
    line_px=3.0, outline_k=1.55, crease_k=0.75, crease=140, shadow_light=[-0.3, -0.25, 0.92], shadow_r=0.24, single_rmax=0.3,
    items=crowd2(5, (-26, 32), (-12, 28), 5.9, 5.0,
                 {(4, 4): {'kind': 'hpg_floorlamp', 'yaw': 90}, (6, 2): {'kind': 'hpg_plant', 'dx': 0.6}, (2, 5): {'kind': 'hpg_stool'},
                  (5, 6): {'kind': 'hpg_bin'}, (4, 3): {'kind': 'decoy', 'prop': 'hpg_box', 'yaw': 8, 'dx': 0.4},
                  (2, 4): {'kind': 'decoy', 'prop': 'hpg_box', 'yaw': -35}, (8, 1): {'kind': 'hpg_plant'}},
                 (5, 3), HIDER2, clear={(5, 2)}),
    brackets=[{'target': 'hider', 'pad': 0.06, 'arm': 74, 'th': 16, 'plus': [(1.13, 1.1, 34), (-0.13, -0.1, 34)]}],
    marks=[])
# C2 (the alternate): eye level, the hunter's back in the foreground, a flashlight's pool round the box, THE HOUSE behind
cfgs['C2'] = dict(seed=4, res=res, kit=KIT, col=dict(COL2, pool='dde3ff'), trim=TRIM, lens=42, elev=7, azim=-8, dist=40, look=[2, 14, 5.5],
    cells=80, line_px=3.0, outline_k=1.55, crease_k=0.75, crease=140, shadow_light=[-0.3, -0.25, 0.92], shadow_r=0.24,
    single_rmax=0.3, depth=(20, 90), far_k=0.45,
    house={'at': [0, 98], 'size': [58, 20, 10, 9], 'windows': [(-26, 4, 5, 4), (-14, 4, 5, 4), (14, 4, 5, 4), (26, 4, 5, 4)],
           'door': [0, 4.5, 8]},
    items=crowd2(9, (-28, 34), (6, 44), 6.2, 6.0,
                 {(2, 0): {'kind': 'hpg_floorlamp', 'yaw': 90}, (7, 1): {'kind': 'hpg_plant'}, (3, 2): {'kind': 'hpg_bin'},
                  (6, 3): {'kind': 'hpg_stool'}, (1, 3): {'kind': 'decoy', 'prop': 'hpg_box', 'yaw': 15},
                  (6, 0): {'kind': 'decoy', 'prop': 'hpg_box', 'yaw': -20, 'dx': 1.0}},
                 (4, 1), dict(HIDER2, yaw=-8), clear={(4, 0), (5, 0)}) + [
        {'kind': 'pool', 'at': [0, 0], 'r': (4.6, 3.6), 'flat': '4153fa'}],
    brackets=[{'target': 'hider', 'pad': 0.08, 'arm': 66, 'th': 15, 'plus': [(1.13, 1.1, 32), (-0.13, -0.1, 32)]}],
    marks=[])
for it in cfgs['C2']['items']:  # (the pool goes under the hider)
    if it['kind'] == 'hider': hpos = it['at']
for it in cfgs['C2']['items']:
    if it['kind'] == 'pool': it['at'] = [hpos[0] + 0.3, hpos[1] - 0.8]


# round 3 (critics, round 2: one pale subject only, decoys in blue; real eyes; no + marks; one light; calmer crowd; no plant)
def crowd3(seed, xs, ys, sx, sy, cells, hider_cell, hider, clear=(), jit=0.8, yawspread=55, empty=0.3):
    rnd = random.Random(seed)
    items = crowd2(seed, xs, ys, sx, sy, cells, hider_cell, hider, clear=clear, jit=jit, yawspread=yawspread)
    return [it for it in items if it['kind'] != 'body' or rnd.random() > empty]


COL3 = dict(COL, line='aab7ff', top='2f42f4')
LIGHT3 = [-0.5, -0.32, 0.8]
HIDER3 = {'kind': 'hider', 'prop': 'hpg_box', 'yaw': -20, 'lift': 2.0, 'tilt': -2, 'name': 'hider', 'stride': 20, 'legw': 0.8,
          'step': (0.0, 0.75), 'half': 1.79, 'skip': ['hpg_box1'], 'eyes': (2.5, 1.0, 1.85, 0.72, 0.72, 0.3, 0.3, -0.13)}
cfgs['B3'] = dict(seed=3, res=res, kit=KIT, col=COL3, trim=TRIM, lens=70, elev=40, azim=0, dist=44, look=[6, 3.5, 3.4], cells=80,
    line_px=3.0, outline_k=1.6, crease_k=0.7, crease=140, light=LIGHT3, shadow_light=LIGHT3, shadow_r=0.24, single_rmax=0.28,
    depth=(34, 64), far_k=0.45,
    items=crowd3(5, (-26, 32), (-12, 28), 5.9, 5.0,
                 {(4, 4): {'kind': 'hpg_floorlamp', 'yaw': 90}, (2, 5): {'kind': 'hpg_stool'}, (5, 6): {'kind': 'hpg_bin'},
                  (4, 3): {'kind': 'hpg_box', 'yaw': 8, 'dx': 0.6}, (6, 4): {'kind': 'hpg_box', 'yaw': -30},
                  (7, 2): {'kind': 'hpg_bin'}, (3, 2): {'kind': 'hpg_stool'}},
                 (5, 3), HIDER3, clear={(5, 2)}),
    brackets=[{'target': 'hider', 'pad': 0.07, 'arm': 80, 'th': 16}], marks=[])
cfgs['C3'] = dict(seed=4, res=res, kit=KIT, col=dict(COL3, pool='e2e7ff'), trim=TRIM, lens=40, elev=6, azim=-6, dist=24,
    look=[0, 13, 3.4], cells=80, line_px=3.0, outline_k=1.6, crease_k=0.7, crease=140, light=LIGHT3, shadow_light=LIGHT3,
    shadow_r=0.24, single_rmax=0.28, depth=(16, 70), far_k=0.4,
    house={'at': [8, 95], 'yaw': 25, 'size': [56, 20, 10, 10], 'windows': [(-20, 4, 5, 4), (-8, 4, 5, 4), (8, 4, 5, 4), (20, 4, 5, 4)],
           'door': [0, 4.5, 8]},
    items=crowd3(9, (-26, 30), (6, 44), 6.2, 6.0,
                 {(2, 0): {'kind': 'hpg_floorlamp', 'yaw': 90}, (3, 2): {'kind': 'hpg_bin'}, (6, 3): {'kind': 'hpg_stool'},
                  (5, 1): {'kind': 'hpg_box', 'yaw': -15, 'dx': -1.2}, (2, 3): {'kind': 'hpg_box', 'yaw': 20}},
                 (4, 1), dict(HIDER3, yaw=-8), clear={(4, 0), (5, 0)}, empty=0.25) + [
        {'kind': 'pool', 'at': [0, 0], 'r': (4.8, 3.8), 'soft': True, 'dot': 0.46, 'core': 0.3}],
    brackets=[{'target': 'hider', 'pad': 0.08, 'arm': 70, 'th': 15}], marks=[])
for it in cfgs['C3']['items']:
    if it['kind'] == 'hider': hpos3 = it['at']
for it in cfgs['C3']['items']:
    if it['kind'] == 'pool': it['at'] = [hpos3[0] + 0.3, hpos3[1] - 0.6]


# round 4 (critics, round 3: legs straight under the box, two plain boxes beside it, dimmer/fewer figures, one stroke per
# edge, no specular-looking top tone, the threat: a searchlight beam coming in, stopping just short of the box)
COL4 = dict(COL, line='93a3ff', obj='2a3cf3')
HIDER4 = {'kind': 'hider', 'prop': 'hpg_box', 'yaw': -20, 'lift': 1.8, 'tilt': 0, 'name': 'hider', 'stride': 0, 'legw': 0.8,
          'step': (0.0, 0.4), 'under': -0.55, 'half': 1.79, 'skip': ['hpg_box1'], 'contact': (2.0, 1.5),
          'eyes': (2.5, 1.0, 1.85, 0.72, 0.72, 0.3, 0.3, -0.15)}
cfgs['B4'] = dict(seed=3, res=res, kit=KIT, col=COL4, trim=TRIM, lens=70, elev=40, azim=0, dist=44, look=[6, 3.5, 3.0], cells=80,
    line_px=3.0, outline_k=1.6, crease_k=0.7, crease=140, light=LIGHT3, shadow_light=LIGHT3, shadow_r=0.26, single_rmax=0.3,
    depth=(34, 64), far_k=0.4,
    items=crowd3(5, (-26, 32), (-12, 28), 5.9, 5.0,
                 {(3, 4): {'kind': 'hpg_floorlamp', 'yaw': 90}, (2, 2): {'kind': 'hpg_stool'}, (7, 4): {'kind': 'hpg_bin'},
                  (4, 3): {'kind': 'hpg_box', 'yaw': -20, 'dx': 0.3, 'dy': 0.3}, (6, 3): {'kind': 'hpg_box', 'yaw': -20, 'dx': -0.4, 'dy': -0.2},
                  (8, 2): {'kind': 'hpg_stool'}},
                 (5, 3), HIDER4, clear={(5, 2), (5, 4)}, jit=0.6, empty=0.28),
    brackets=[{'target': 'hider', 'pad': 0.07, 'arm': 80, 'th': 16}], marks=[],
    beam={'target': 'hider', 'from': [-0.02, 1.02], 'off': [-0.115, 0.01], 'w0': 60, 'w1': 330, 'alpha': 0.26, 'col': 'e6ebff'})
cfgs['C4'] = dict(seed=4, res=res, kit=KIT, col=dict(COL4, pool='e2e7ff'), trim=TRIM, lens=40, elev=5, azim=-6, dist=21,
    look=[0, 13, 2.9], cells=80, line_px=3.0, outline_k=1.6, crease_k=0.7, crease=140, light=LIGHT3, shadow_light=LIGHT3,
    shadow_r=0.26, single_rmax=0.3, depth=(14, 70), far_k=0.35,
    house={'at': [-6, 110], 'yaw': -22, 'size': [56, 20, 10, 10], 'windows': [(-20, 4, 6, 4.5), (-8, 3.5, 4, 5.5), (9, 4, 7, 4), (21, 4, 4, 4.5)],
           'door': [1, 4.5, 8]},
    items=crowd3(9, (-26, 30), (6, 44), 6.2, 6.0,
                 {(2, 0): {'kind': 'hpg_floorlamp', 'yaw': 90}, (2, 2): {'kind': 'hpg_bin'}, (7, 3): {'kind': 'hpg_stool'},
                  (3, 1): {'kind': 'hpg_box', 'yaw': 30, 'dx': -0.6, 'dy': 1.5}, (6, 2): {'kind': 'hpg_box', 'yaw': 20}},
                 (4, 1), dict(HIDER4, yaw=30, lift=1.5, eyes=(2.5, 1.0, 1.85, 0.72, 0.72, 0.3, 0.3, 0.15)),
                 clear={(4, 0), (5, 0), (5, 1), (4, 2)}, jit=1.0, empty=0.3) + [
        {'kind': 'pool', 'at': [0, 0], 'r': (4.6, 3.6), 'soft': True, 'dot': 0.46, 'core': 0.3}],
    brackets=[{'target': 'hider', 'pad': 0.08, 'arm': 70, 'th': 15}], marks=[],
    beam={'target': 'hider', 'from': [1.02, 1.0], 'off': [0.0, -0.17], 'w0': 70, 'w1': 420, 'alpha': 0.22, 'col': 'e6ebff'})
for it in cfgs['C4']['items']:
    if it['kind'] == 'hider': hpos4 = it['at']
for it in cfgs['C4']['items']:
    if it['kind'] == 'pool': it['at'] = [hpos4[0] + 0.3, hpos4[1] - 0.5]


# round 5, the last: real defects only (the critics flip-flopped in round 4: tape off / tape on, icon tighter / looser,
# MAIN first / ALTERNATE first) - eyes wider than tall (not "00"), the beam ending in a pool short of the box, legs shaded
HIDER5 = dict(HIDER4, eyes=(2.6, 0.9, 1.85, 0.84, 0.54, 0.3, 0.34, -0.17), legs_shaded=True, hull=True, seam=(0.09, 3.03))
cfgs['B5'] = json.loads(json.dumps(cfgs['B4']))
cfgs['B5']['single_thr'] = -0.15  # (the kit box's front is two not-quite-flat triangles: both lit)
for it in cfgs['B5']['items']:
    if it['kind'] == 'hider': it.update({k: v for k, v in HIDER5.items() if k not in ('at',)}); hp5 = it['at']
cfgs['B5']['items'] = [it for it in cfgs['B5']['items'] if not (it['kind'] == 'body' and abs(it['at'][0] - (hp5[0] + 5.5)) < 3.2 and abs(it['at'][1] - (hp5[1] - 4.5)) < 3.2)]
cfgs['B5']['items'].append({'kind': 'pool', 'at': [hp5[0] - 4.8, hp5[1] + 0.6], 'r': (3.4, 2.5), 'soft': True, 'dot': 0.46, 'core': 0.35})
cfgs['B5']['beam'] = {'target': 'hider', 'from': [-0.02, 1.02], 'off': [-0.17, -0.08], 'w0': 60, 'w1': 230, 'alpha': 0.34, 'col': 'e6ebff'}
cfgs['C5'] = json.loads(json.dumps(cfgs['C4']))
cfgs['C5']['single_thr'] = -0.15
for it in cfgs['C5']['items']:
    if it['kind'] == 'hider': it.update({k: v for k, v in HIDER5.items() if k not in ('at', 'yaw', 'lift')}); it['eyes'] = (2.6, 0.9, 1.85, 0.84, 0.54, 0.3, 0.34, 0.17)
rnd5 = random.Random(21)
cfgs['C5']['items'] = [dict(it, at=[it['at'][0] + rnd5.uniform(-1.2, 1.2), it['at'][1] + rnd5.uniform(-2.5, 2.5)]) if it['kind'] == 'body' else it
                       for it in cfgs['C5']['items'] if it['kind'] != 'body' or rnd5.random() > 0.35]
cfgs['C5']['beam'] = {'target': 'hider', 'from': [1.02, 0.26], 'off': [0.02, -0.2], 'w0': 60, 'w1': 330, 'alpha': 0.24, 'col': 'e6ebff'}


# H (4 Dec, the owner picked A: "High level, but I want this to be a Roblox character not a box thing.."): R15 avatars
# posed from vault mocap; the hero crouched behind a box, glancing sideways; the searchlight on the WRONG box
MOCAP = os.environ.get('HUNT_MOCAP', 'mocap')
IDLES = ['h_05_dune_breathing_idle', 'h_06_dune_weight_shift', 'h_07_frisk_look_around', 'h_10_shopkeeper_happy_idle_1',
         'h_12_victory_look_over_shoulder']


def avatars(items, seed):
    rnd = random.Random(seed)
    out = []
    for it in items:
        if it['kind'] == 'body':
            out.append({'kind': 'avatar', 'clip': rnd.choice(IDLES), 'frame': rnd.randrange(0, 280), 'at': it['at'], 'yaw': it['yaw']})
        else:
            out.append(it)
    return out


COLH = dict(COL4, face='93a3ff')
H1items = avatars(crowd3(5, (-26, 32), (-12, 28), 5.9, 5.0,
                         {(3, 4): {'kind': 'hpg_floorlamp', 'yaw': 90}, (2, 2): {'kind': 'hpg_stool'}, (7, 4): {'kind': 'hpg_bin'},
                          (3, 3): {'kind': 'hpg_box', 'yaw': -15, 'name': 'wrongbox', 'dx': 0.8}, (7, 2): {'kind': 'hpg_box', 'yaw': 25},
                          (8, 3): {'kind': 'hpg_stool'}},
                         (5, 3), {'kind': 'avatar', 'clip': 'h_07_hunt_crouch_idle', 'frame': 21, 'yaw': 0, 'hero': True, 'name': 'hero'},
                         clear={(5, 2), (5, 4), (4, 3), (6, 3), (4, 2)}, jit=0.6, empty=0.3), 7)
for it in H1items:
    if it.get('name') == 'hero': hpH = it['at']
H1items.append({'kind': 'hpg_box', 'at': [hpH[0] + 0.2, hpH[1] - 2.9], 'yaw': -8, 'name': 'hidebox'})
for it in H1items:
    if it.get('name') == 'wrongbox': wbH = it['at']
H1items.append({'kind': 'pool', 'at': [wbH[0], wbH[1] - 1.2], 'r': (4.0, 3.0), 'soft': True, 'dot': 0.46, 'core': 0.35})
cfgs['H1'] = dict(seed=3, res=res, kit=KIT, mocap_dir=MOCAP, col=COLH, trim=TRIM, lens=70, elev=40, azim=0, dist=44,
    look=[hpH[0] - 1.5, hpH[1] - 0.5, 2.6], cells=80, line_px=3.0, outline_k=1.6, crease_k=0.7, crease=140, light=LIGHT3,
    shadow_light=LIGHT3, shadow_r=0.26, single_rmax=0.3, single_thr=-0.15, depth=(34, 64), far_k=0.4, items=H1items,
    brackets=[{'target': ['hero', 'hidebox'], 'pad': 0.06, 'arm': 80, 'th': 16}], marks=[],
    beam={'target': 'wrongbox', 'from': [-0.02, 1.02], 'off': [0.0, 0.0], 'w0': 60, 'w1': 300, 'alpha': 0.3, 'col': 'e6ebff'})


# H2: the box at the hero's left, between it and the searchlight; the hero crouched beside it, seen whole from above
H2items = [dict(i) for i in H1items if i.get('name') != 'hidebox']
for it in H2items:
    if it.get('name') == 'hero': it['yaw'] = float(os.environ.get('HERO_YAW', -30))
H2items.append({'kind': 'hpg_box', 'at': [hpH[0] - 3.1, hpH[1] - 0.2], 'yaw': -12, 'name': 'hidebox'})
cfgs['H2'] = dict(cfgs['H1'], items=H2items, dist=40, look=[hpH[0] - 2.0, hpH[1] - 0.3, 2.0])


# H3: a little lower (still high), closer, bigger faces, the crowd mostly facing the lens
H3items = avatars(crowd3(5, (-26, 32), (-12, 28), 5.9, 5.0,
                         {(3, 4): {'kind': 'hpg_floorlamp', 'yaw': 90}, (2, 2): {'kind': 'hpg_stool'}, (7, 4): {'kind': 'hpg_bin'},
                          (3, 3): {'kind': 'hpg_box', 'yaw': -15, 'name': 'wrongbox', 'dx': 0.8}, (7, 2): {'kind': 'hpg_box', 'yaw': 25},
                          (8, 3): {'kind': 'hpg_stool'}},
                         (5, 3), {'kind': 'avatar', 'clip': 'h_07_hunt_crouch_idle', 'frame': 21, 'yaw': 10, 'hero': True, 'name': 'hero'},
                         clear={(5, 2), (5, 4), (4, 3), (6, 3), (4, 2)}, jit=0.6, yawspread=30, empty=0.3), 7)
for it in H3items:
    if it.get('name') == 'hero': hp3 = it['at']
H3items.append({'kind': 'hpg_box', 'at': [hp3[0] - 3.1, hp3[1] - 0.2], 'yaw': -12, 'name': 'hidebox'})
for it in H3items:
    if it.get('name') == 'wrongbox': wb3 = it['at']
H3items.append({'kind': 'pool', 'at': [wb3[0], wb3[1] - 1.2], 'r': (4.0, 3.0), 'soft': True, 'dot': 0.46, 'core': 0.35})
cfgs['H3'] = dict(cfgs['H1'], items=H3items, dist=36, elev=30, face_k=1.8, look=[hp3[0] - 2.2, hp3[1] - 0.3, 2.2])


# H4 (critics, avatar round 1: a house, not boxes on a floor; the hero really hiding; the others hiding too; a stronger
# beam on the wrong spot; classic faces, hair, blockier R15): THE HOUSE's living room from above
FURN = os.environ.get('HUNT_FURN', 'furn')
FY = float(os.environ.get('FURN_FACE_YAW', 0))  # (the turn that puts a seat's front toward the lens)
H4items = [
    {'kind': 'furn_armchair', 'at': [6.0, 3.6], 'yaw': FY + 8, 'name': 'herochair'},
    {'kind': 'avatar', 'clip': 'h_07_hunt_crouch_idle', 'frame': 21, 'at': [10.2, 3.0], 'yaw': float(os.environ.get('HERO_YAW', 20)), 'hero': True, 'name': 'hero'},
    {'kind': 'furn_sofa3', 'at': [-10.0, 10.5], 'yaw': FY - 4, 'name': 'sofa'},
    {'kind': 'furn_coffee', 'at': [-9.5, 3.5], 'yaw': -4},
    {'kind': 'furn_beanbag', 'at': [21.0, 9.0], 'yaw': 30},
    {'kind': 'furn_sideboard', 'at': [17.0, 17.5], 'yaw': FY + 180},
    {'kind': 'hpg_plant', 'at': [-22.0, 15.0], 'yaw': 20},
    {'kind': 'hpg_floorlamp', 'at': [-1.5, 15.5], 'yaw': 90},
    {'kind': 'hpg_bin', 'at': [22.0, -3.0], 'yaw': -30},
    {'kind': 'hpg_box', 'at': [-21.0, 2.0], 'yaw': 15},
    # the others, hiding too (crouched, behind things)
    {'kind': 'avatar', 'clip': 'h_07_hunt_crouch_idle', 'frame': 5, 'at': [-1.8, 14.2], 'yaw': 150},
    {'kind': 'avatar', 'clip': 'h_08_hunt_crouched_walking', 'frame': 8, 'at': [22.5, 12.4], 'yaw': 200},
    {'kind': 'avatar', 'clip': 'h_07_hunt_crouch_idle', 'frame': 33, 'at': [18.5, 21.0], 'yaw': 170},
    {'kind': 'avatar', 'clip': 'h_07_hunt_crouch_idle', 'frame': 12, 'at': [-23.5, 18.2], 'yaw': 120},
    {'kind': 'pool', 'at': [-15.5, 6.5], 'r': (5.0, 3.6), 'soft': True, 'dot': 0.46, 'core': 0.4},
]
cfgs['H4'] = dict(seed=3, res=res, kit=KIT, mocap_dir=MOCAP, furn={k: os.path.join(FURN, 'furn_%s.glb' % k) for k in ('armchair', 'sofa3', 'coffee', 'beanbag', 'sideboard')},
    col=dict(COLH, face='1626c8', lineb='0d1680', hero_dark='0d1680'), trim=TRIM, lens=50, elev=32, azim=0, dist=52, look=[1.0, 7.0, 1.5], cells=80,
    line_px=3.0, line_px_single=3.6, outline_k=1.6, crease_k=0.7, crease=140, light=LIGHT3, shadow_light=LIGHT3, shadow_r=0.24,
    single_rmax=0.3, single_thr=-0.15, depth=(40, 80), far_k=0.5, face_k=1.6, r15_bevel=0.08, items=H4items,
    brackets=[{'target': ['hero', 'herochair'], 'pad': 0.05, 'arm': 80, 'th': 16}], marks=[],
    beam={'target': 'sofa', 'from': [-0.02, 1.02], 'off': [-0.06, -0.12], 'w0': 70, 'w1': 330, 'alpha': 0.38, 'col': 'e6ebff'})


# H5: tighter; the seats' fronts to the lens (they read as a sofa and an armchair, not crates); the hero big at the
# armchair's side, a bald classic-face avatar (the box-hair read as a hat); a rug; the others' heads over the furniture
HF = float(os.environ.get('HERO_FRAME', 7)); HY5 = float(os.environ.get('HERO_YAW', 20))
H5items = [
    {'kind': 'rug', 'at': [-2.0, 7.0], 'size': [20.0, 11.0], 'yaw': -3},
    {'kind': 'furn_armchair', 'at': [6.8, 4.6], 'yaw': 180 + float(os.environ.get('CHAIR_YAW', -18)), 'name': 'herochair'},
    {'kind': 'avatar', 'clip': 'h_07_hunt_crouch_idle', 'frame': int(HF), 'at': [10.9, 3.4], 'yaw': HY5, 'hero': True, 'name': 'hero'},
    {'kind': 'furn_sofa3', 'at': [-6.0, 12.0], 'yaw': 180 + 6, 'name': 'sofa'},
    {'kind': 'furn_beanbag', 'at': [-8.0, 3.2], 'yaw': 25},
    {'kind': 'furn_sideboard', 'at': [9.0, 19.5], 'yaw': 180},
    {'kind': 'hpg_plant', 'at': [-2.2, 19.8], 'yaw': 20},
    {'kind': 'hpg_floorlamp', 'at': [-16.0, 16.5], 'yaw': 90},
    {'kind': 'hpg_bin', 'at': [16.5, 8.0], 'yaw': -30},
    # the others, hiding too: behind the sofa's back, the plant and the sideboard (their heads over the top)
    {'kind': 'avatar', 'clip': 'h_07_hunt_crouch_idle', 'frame': 0, 'at': [1.8, 18.6], 'yaw': 15},
    {'kind': 'avatar', 'clip': 'h_07_hunt_crouch_idle', 'frame': 14, 'at': [17.6, 18.4], 'yaw': -25},
    {'kind': 'pool', 'at': [-8.0, 8.4], 'r': (6.4, 3.4), 'soft': True, 'dot': 0.5, 'core': 0.5},
]
cfgs['H5'] = dict(cfgs['H4'], items=H5items, hair=False, elev=float(os.environ.get('ELEV', 36)), dist=float(os.environ.get('DIST', 42)),
    look=[3.0, 8.5, 1.5], depth=(32, 70),
    brackets=[{'target': ['hero', 'herochair'], 'pad': 0.05, 'arm': 80, 'th': 16}],
    beam={'target': 'sofa', 'from': [-0.02, 1.02], 'off': [0.0, -0.03], 'w0': 60, 'w1': 320, 'alpha': 0.42, 'col': 'e6ebff'})


# H6 (avatar round 2, both critics NO GO at 6/6/5): the threat in the frame - a seeker (vault pointing clip) with a
# flashlight, its light on the floor at the armchair's OTHER side, one hero-height off; the hero colour-blocked like a
# Roblox body (skin, shirt, trousers) with a cylinder head; the others the same in the room's blues; 20% closer
E = os.environ.get
H6items = [
    {'kind': 'rug', 'at': [1.0, 6.0], 'size': [19.0, 10.0], 'yaw': -3},
    {'kind': 'furn_armchair', 'at': [4.0, 5.0], 'yaw': 180 + float(E('CHAIR_YAW', -14)), 'name': 'herochair'},
    {'kind': 'avatar', 'clip': E('HERO_CLIP', 'h_07_hunt_crouch_idle'), 'frame': int(E('HERO_FRAME', 7)), 'at': [8.0, 3.9], 'yaw': float(E('HERO_YAW', 20)), 'hero': True, 'name': 'hero'},
    {'kind': 'pool', 'at': [-0.4, 4.0], 'r': (2.8, 1.9), 'soft': True, 'dot': 0.36, 'core': 0.25, 'name': 'spot'},
    {'kind': 'avatar', 'clip': 'h_19_victory_pointing_forward', 'frame': int(E('SEEK_FRAME', 70)), 'at': [-7.6, 8.6], 'yaw': float(E('SEEK_YAW', -60)), 'torch': True, 'torch_name': 'torch', 'name': 'seeker', 'face': False},
    {'kind': 'furn_sofa3', 'at': [-3.0, 15.5], 'yaw': 180 + 4},
    {'kind': 'hpg_plant', 'at': [-14.5, 15.0], 'yaw': 20},
    {'kind': 'hpg_floorlamp', 'at': [6.2, 16.2], 'yaw': 90},
    {'kind': 'furn_sideboard', 'at': [15.0, 17.5], 'yaw': 180},
    {'kind': 'avatar', 'clip': 'h_07_hunt_crouch_idle', 'frame': 0, 'at': [8.9, 18.0], 'yaw': 10},
    {'kind': 'hpg_bin', 'at': [15.5, 8.5], 'yaw': -30},
]
cfgs['H6'] = dict(cfgs['H5'], items=H6items, hair=False, head_bevel=float(E('HEAD_BEVEL', 0.14)), avatar_skip=['HA'],
    col=dict(cfgs['H5']['col']), elev=float(E('ELEV', 36)), dist=float(E('DIST', 34)), look=[1.6, 7.6, 1.5], depth=(26, 56),
    hero_tones={'skin': 'eef1ff', 'shirt': E('SHIRT', 'b3c0ff'), 'pants': E('PANTS', '7d90ff')},
    crowd_tones={'skin': E('CSKIN', '5b6df8'), 'shirt': E('CSHIRT', '3a4cf4'), 'pants': E('CPANTS', '2a3cf3')},
    brackets=[{'target': ['hero', 'herochair'], 'pad': 0.13, 'arm': 80, 'th': 16}],
    beam={'target': 'spot', 'from_obj': 'torch', 'off': [0.0, 0.0], 'w0': 22, 'w1': float(E('BEAM_W1', 300)), 'alpha': float(E('BEAM_A', 0.26)), 'col': 'e6ebff'})


# H7 (round 2: 7/6/6 and 6/5/6): a near miss - the light on the floor at the armchair's front-left foot, a stride from
# the hero's feet; the seeker down on the rug so the cone crosses the frame, solid (no dots) with crisp white lines; the
# hero two-tone (pale top, blue trousers), a worried face set higher on the head; nothing clipped along the top
H7items = [
    {'kind': 'rug', 'at': [0.5, 5.0], 'size': [21.0, 11.0], 'yaw': -3},
    {'kind': 'furn_armchair', 'at': [4.0, 5.2], 'yaw': 180 + float(E('CHAIR_YAW', -14)), 'name': 'herochair'},
    {'kind': 'avatar', 'clip': E('HERO_CLIP', 'h_07_hunt_crouch_idle'), 'frame': int(E('HERO_FRAME', 7)), 'at': [8.1, 4.1], 'yaw': float(E('HERO_YAW', 20)), 'hero': True, 'name': 'hero'},
    {'kind': 'pool', 'at': [float(E('POOL_X', 4.1)), float(E('POOL_Y', 1.9))], 'r': (2.6, 1.7), 'soft': True, 'dot': 0.36, 'core': 0.25, 'name': 'spot'},
    {'kind': 'avatar', 'clip': 'h_19_victory_pointing_forward', 'frame': int(E('SEEK_FRAME', 70)), 'at': [float(E('SEEK_X', -6.0)), float(E('SEEK_Y', 3.8))], 'yaw': float(E('SEEK_YAW', -75)),
     'torch': True, 'torch_name': 'torch', 'name': 'seeker', 'face': False, 'seeker': True},
    {'kind': 'furn_sofa3', 'at': [-3.5, 14.8], 'yaw': 180 + 4},
    {'kind': 'avatar', 'clip': 'h_07_hunt_crouch_idle', 'frame': 0, 'at': [5.6, 14.2], 'yaw': 10, 'name': 'peeker'},
    {'kind': 'hpg_plant', 'at': [13.2, 11.8], 'yaw': 20},
]
cfgs['H7'] = dict(cfgs['H6'], items=H7items, dist=float(E('DIST', 33.5)), look=[float(E('LOOK_X', 2.2)), float(E('LOOK_Y', 7.6)), 1.5],
    face_k=float(E('FACE_K', 1.9)), eye_y=float(E('EYE_Y', 0.3)), mouth=E('MOUTH', 'gasp'), mouth_y=float(E('MOUTH_Y', -0.08)),
    hero_tones={'skin': 'eef1ff', 'shirt': E('SHIRT', 'eef1ff'), 'pants': E('PANTS', '6f84ff')},
    seek_tones={'skin': E('SSKIN', '8a99fb'), 'shirt': E('SSHIRT', '5567f6'), 'pants': E('SPANTS', '4255f5')}, seek_thr=-2.0, torch_head=0.8,
    col=dict(cfgs['H6']['col'], seek_line='ffffff'),
    brackets=[{'target': ['hero', 'herochair'], 'pad': float(E('PAD', 0.15)), 'arm': 80, 'th': 16}], seek_k=0.95,
    beam={'target': 'spot', 'from_obj': 'torch', 'off': [0.0, 0.0], 'w0': 22, 'w1': float(E('BEAM_W1', 260)), 'alpha': float(E('BEAM_A', 0.26)), 'col': 'e6ebff'})


# H8 (round 3: 7/7/6 and 6/6/5): Roblox block heads (flat top) with the classic face (tall ovals, thin smile - the "O"
# mouth read as a skull); the seeker opaque mid-blue with the hero's navy outline and no inner lines, turned three-
# quarters so its face shows, its hand on the torch; the light ends at the hero's foot; no plant (a bracket sat on it);
# the other hider only a head and a hand over the sofa's end; the rug clear of the seeker
H8items = [
    {'kind': 'rug', 'at': [3.2, 4.6], 'size': [15.0, 9.5], 'yaw': -3},
    {'kind': 'furn_armchair', 'at': [4.0, 5.2], 'yaw': 180 + float(E('CHAIR_YAW', -14)), 'name': 'herochair'},
    {'kind': 'avatar', 'clip': E('HERO_CLIP', 'h_07_hunt_crouch_idle'), 'frame': int(E('HERO_FRAME', 0)), 'at': [8.1, 4.1], 'yaw': float(E('HERO_YAW', 20)), 'hero': True, 'name': 'hero'},
    {'kind': 'pool', 'at': [float(E('POOL_X', 4.9)), float(E('POOL_Y', 2.2))], 'r': (2.6, 1.7), 'soft': True, 'dot': 0.36, 'core': 0.25, 'name': 'spot'},
    {'kind': 'avatar', 'clip': 'h_19_victory_pointing_forward', 'frame': int(E('SEEK_FRAME', 70)), 'at': [float(E('SEEK_X', -5.8)), float(E('SEEK_Y', 3.8))], 'yaw': float(E('SEEK_YAW', -55)),
     'torch': True, 'torch_name': 'torch', 'name': 'seeker', 'seeker': True, 'skip_parts': []},
    {'kind': 'furn_sofa3', 'at': [-3.5, 14.8], 'yaw': 180 + 4},
    {'kind': 'avatar', 'clip': 'h_07_hunt_crouch_idle', 'frame': int(E('PEEK_FRAME', 21)), 'at': [float(E('PEEK_X', 0.6)), float(E('PEEK_Y', 16.6))], 'yaw': float(E('PEEK_YAW', 0)), 'name': 'peeker'},
]
cfgs['H8'] = dict(cfgs['H7'], items=H8items, head='block', head_round=float(E('HEAD_ROUND', 0.3)), mouth='smile', eye_y=float(E('EYE_Y', 0.26)),
    dist=float(E('DIST', 35)), look=[float(E('LOOK_X', 2.0)), float(E('LOOK_Y', 8.0)), 1.5],
    seek_tones={'skin': E('SSKIN', '7a8cfa'), 'shirt': E('SSHIRT', '4658f5'), 'pants': E('SPANTS', '3648f3')}, seek_crease=False, seek_k=1.25,
    col=dict(cfgs['H7']['col'], seek_line=E('SEEK_LINE', '0d1680')))


# H9 (round 4, defects only - the critics began to reverse themselves): a thin smile; the seeker navy with a light rim so
# it stands off the floor, turned so both eyes show; the light spot dimmer than the hero; the hider behind the sofa
# solid (light blue, navy lines); a floor lamp in the empty top-right; the brackets tighter, off the sofa
H9items = [dict(it) for it in H8items]
for it in H9items:
    if it.get('name') == 'spot': it.update(dot=float(E('POOL_DOT', 0.3)), core=0.2)
    if it.get('name') == 'seeker': it['yaw'] = float(E('SEEK_YAW', -40))
    if it.get('name') == 'peeker': it['hider2'] = True
H9items.append({'kind': 'hpg_floorlamp', 'at': [float(E('LAMP_X', 12.5)), float(E('LAMP_Y', 15.0))], 'yaw': 90})
cfgs['H9'] = dict(cfgs['H8'], items=H9items, smile_w=float(E('SMILE_W', 0.02)), smile_y=float(E('SMILE_Y', 0.0)),
    seek_tones={'skin': E('SSKIN', '6172f8'), 'shirt': E('SSHIRT', '131c8a'), 'pants': E('SPANTS', '0e1670')},
    hider2_tones={'skin': 'c4cdff', 'shirt': 'c4cdff', 'pants': '8395ff'},
    col=dict(cfgs['H8']['col'], seek_line=E('SEEK_LINE', 'c9d2ff')),
    brackets=[{'target': ['hero', 'herochair'], 'pad': float(E('PAD', 0.09)), 'arm': 80, 'th': 16}])


# H10 (round 4, both critics: "furniture in a void, not a house"; the sofa figure lay on the seat in plain view): a back
# wall and a right wall with a doorway; the lamp inside the frame; no sofa figure (the seeker is the other avatar); a
# slightly smaller head
H10items = [dict(it) for it in H9items if it.get('name') != 'peeker' and it['kind'] != 'hpg_floorlamp']
H10items += [
    {'kind': 'wall', 'a': [-26.0, float(E('WALL_Y', 19.2))], 'b': [float(E('WALL_X', 13.4)), float(E('WALL_Y', 19.2))], 'h': float(E('WALL_H', 7.0))},
    {'kind': 'wall', 'a': [float(E('WALL_X', 13.4)), float(E('WALL_Y', 19.2))], 'b': [float(E('WALL_X', 13.4)), -6.0], 'h': float(E('WALL_H', 7.0)),
     'door': [float(E('DOOR0', 6.4)), float(E('DOOR1', 10.6)), 6.0]},
]
cfgs['H10'] = dict(cfgs['H9'], items=H10items, head_w=float(E('HEAD_W', 1.12)), head_h=float(E('HEAD_H', 1.1)),
    face_k=float(E('FACE_K', 1.5)), eye_y=float(E('EYE_Y', 0.3)), smile_y=float(E('SMILE_Y', 0.12)), smile_w=float(E('SMILE_W', 0.026)), head_level=bool(int(E('HEAD_LEVEL', 1))))  # (the face clear of the chin's outline)


# H11 (round 5, defects both critics named; the last round - they had begun reversing each other): the hider in a low
# crouch (vault crouched-walk frame), hands down, face turned toward the light; two faces - the hider wide-eyed with a
# short flat mouth, the seeker squinting, its body toward the chair; smooth curves (no box-segment "teeth"); no short
# stray strokes; a plain wall corner (the doorway read as a zigzag); a dark torch with a bigger lens; closer, the sofa
# mostly out of frame
H11items = [
    {'kind': 'rug', 'at': [3.2, 4.6], 'size': [15.0, 9.5], 'yaw': -3},
    {'kind': 'furn_armchair', 'at': [4.0, 5.2], 'yaw': 180 + float(E('CHAIR_YAW', -14)), 'name': 'herochair'},
    {'kind': 'avatar', 'clip': E('HERO_CLIP', 'h_08_hunt_crouched_walking'), 'frame': int(E('HERO_FRAME', 22)), 'at': [float(E('HERO_X', 8.2)), float(E('HERO_Y', 4.0))],
     'yaw': float(E('HERO_YAW', -30)), 'hero': True, 'name': 'hero', 'face_style': 'nervous'},
    {'kind': 'pool', 'at': [float(E('POOL_X', 4.4)), float(E('POOL_Y', 2.0))], 'r': (2.5, 1.6), 'soft': True, 'dot': 0.3, 'core': 0.2, 'name': 'spot'},
    {'kind': 'avatar', 'clip': 'h_19_victory_pointing_forward', 'frame': int(E('SEEK_FRAME', 70)), 'at': [float(E('SEEK_X', -3.6)), float(E('SEEK_Y', 4.0))], 'yaw': float(E('SEEK_YAW', -58)),
     'torch': True, 'torch_name': 'torch', 'name': 'seeker', 'seeker': True, 'skip_parts': [], 'face_style': 'squint'},
    {'kind': 'furn_sofa3', 'at': [float(E('SOFA_X', -7.5)), float(E('SOFA_Y', 16.0))], 'yaw': 180 + 4},
    {'kind': 'wall', 'a': [-26.0, 19.2], 'b': [13.4, 19.2], 'h': 7.0},
    {'kind': 'wall', 'a': [13.4, 19.2], 'b': [13.4, -6.0], 'h': 7.0},
]
cfgs['H11'] = dict(cfgs['H10'], items=H11items, dist=float(E('DIST', 32.5)), look=[float(E('LOOK_X', 3.0)), float(E('LOOK_Y', 6.8)), 1.5],
    smile_arc=True, stroke_min=float(E('STROKE_MIN', 14)), torch_head=1.0, torch_body=0.4, eye_glint=False, mouth_drop=0.24,  # (glints read as 'o o')
    seek_tones=dict(cfgs['H10']['seek_tones'], torch='0a1258'),
    brackets=[{'target': ['hero', 'herochair'], 'pad': float(E('PAD', 0.1)), 'arm': 80, 'th': 16}],
    beam=dict(cfgs['H10']['beam'], alpha=float(E('BEAM_A', 0.32))))


def icon_of(base, lens, dist, elev, yoff=0.0, cells=46, line_px=2.6, arm=40, th=7, plusz=22, look_dz=1.8):
    c = json.loads(json.dumps(base))
    h = next(i for i in c['items'] if i['kind'] == 'hider' or i.get('hero'))
    c.update(res=[512, 512], lens=lens, dist=dist, elev=elev, look=[h['at'][0], h['at'][1] + yoff, look_dz], cells=cells,
             line_px=line_px, line_px_single=line_px)
    c['brackets'] = [dict(base['brackets'][0], arm=arm, th=th, pad=0.08)] if h['kind'] != 'hider' else [{'target': 'hider', 'pad': 0.1, 'arm': arm, 'th': th}]
    c['marks'] = []
    return c


if name.endswith('_icon'):
    if name in ('B3_icon', 'B4_icon', 'B5_icon', 'H3_icon'):
        c = icon_of(cfgs[name[:-5]], lens=120, dist=30, elev=38, cells=40, line_px=2.4, arm=46, th=10, look_dz=2.6)
        c['depth'] = (24, 44); c.pop('beam', None)
        if name == 'H3_icon': c['look'][0] -= 1.6; c['dist'] = 34
    elif name == 'H11_icon':
        # (round 5: the arm alone at the edge read as a ghost claw - the whole seeker, small, at the left)
        c = json.loads(json.dumps(cfgs['H11']))
        for it in c['items']:
            if it.get('name') == 'seeker': it['at'] = [float(E('ICON_SEEK_X', -1.4)), float(E('ICON_SEEK_Y', 4.2))]
        c['items'] = [it for it in c['items'] if it['kind'] not in ('furn_sofa3', 'wall')]
        c.update(res=[512, 512], lens=float(E('ICON_LENS', 94)), dist=float(E('ICON_DIST', 40)), elev=36, cells=40, line_px=2.4, line_px_single=2.6,
                 look=[float(E('ICON_LX', 4.5)), float(E('ICON_LY', 4.9)), 1.6], depth=(30, 56), stroke_min=6)
        c['brackets'] = [dict(c['brackets'][0], arm=46, th=11, pad=float(E('ICON_PAD', 0.1)))]
        c['beam'] = dict(c['beam'], w0=14, w1=float(E('ICON_W1', 120)))
        c['marks'] = []
    elif name == 'H10_icon':
        c = json.loads(json.dumps(cfgs['H10']))
        for it in c['items']:
            if it.get('name') == 'seeker': it['at'] = [float(E('ICON_SEEK_X', -0.6)), float(E('ICON_SEEK_Y', 3.0))]
        c['items'] = [it for it in c['items'] if it['kind'] not in ('furn_sofa3', 'hpg_floorlamp', 'wall')]
        c.update(res=[512, 512], lens=float(E('ICON_LENS', 132)), dist=float(E('ICON_DIST', 40)), elev=36, cells=40, line_px=2.4, line_px_single=2.6,
                 look=[float(E('ICON_LX', 5.6)), float(E('ICON_LY', 3.9)), 1.6], depth=(30, 56))
        c['brackets'] = [dict(c['brackets'][0], arm=50, th=12, pad=float(E('ICON_PAD', 0.1)))]
        c['beam'] = dict(c['beam'], w0=16, w1=float(E('ICON_W1', 150)))
        c['marks'] = []
    elif name == 'H9_icon':
        c = json.loads(json.dumps(cfgs['H9']))
        for it in c['items']:
            if it.get('name') == 'seeker': it['at'] = [float(E('ICON_SEEK_X', -1.0)), float(E('ICON_SEEK_Y', 3.0))]
        c['items'] = [it for it in c['items'] if it.get('name') != 'peeker' and it['kind'] not in ('furn_sofa3', 'hpg_floorlamp')]
        c.update(res=[512, 512], lens=float(E('ICON_LENS', 150)), dist=float(E('ICON_DIST', 40)), elev=36, cells=40, line_px=2.4, line_px_single=2.6,
                 look=[float(E('ICON_LX', 5.9)), float(E('ICON_LY', 3.2)), 1.6], depth=(30, 56))
        c['brackets'] = [dict(c['brackets'][0], arm=50, th=12, pad=float(E('ICON_PAD', 0.1)))]
        c['beam'] = dict(c['beam'], w0=16, w1=float(E('ICON_W1', 150)))
        c['marks'] = []
    elif name == 'H8_icon':
        c = json.loads(json.dumps(cfgs['H8']))
        for it in c['items']:
            if it.get('name') == 'seeker': it['at'] = [float(E('ICON_SEEK_X', -1.0)), float(E('ICON_SEEK_Y', 3.0))]
            if it.get('name') == 'spot': it['dot'] = 0.3
        c['items'] = [it for it in c['items'] if it.get('name') != 'peeker' and it['kind'] != 'furn_sofa3']  # (scraps at the top edge)
        c.update(res=[512, 512], lens=float(E('ICON_LENS', 138)), dist=float(E('ICON_DIST', 40)), elev=36, cells=40, line_px=2.4, line_px_single=2.6,
                 look=[float(E('ICON_LX', 5.4)), float(E('ICON_LY', 3.7)), 1.5], depth=(30, 56))
        c['brackets'] = [dict(c['brackets'][0], arm=50, th=12, pad=float(E('ICON_PAD', 0.12)))]
        c['beam'] = dict(c['beam'], w0=16, w1=float(E('ICON_W1', 150)))
        c['marks'] = []
    elif name == 'H7_icon':
        # the seeker's arm and torch in at the left edge, the light a stride from the hero, the hero ~45% of the height
        c = json.loads(json.dumps(cfgs['H7']))
        for it in c['items']:
            if it.get('name') == 'seeker': it['at'] = [float(E('ICON_SEEK_X', -1.5)), float(E('ICON_SEEK_Y', 3.0))]
            if it.get('name') == 'spot': it['dot'] = 0.3
        c['items'] = [it for it in c['items'] if it.get('name') != 'peeker']  # (only its legs fitted: a cut figure)
        c.update(res=[512, 512], lens=float(E('ICON_LENS', 132)), dist=float(E('ICON_DIST', 40)), elev=36, cells=40, line_px=2.4, line_px_single=2.6,
                 look=[float(E('ICON_LX', 5.3)), float(E('ICON_LY', 4.3)), 1.5], depth=(30, 56))
        c['brackets'] = [dict(c['brackets'][0], arm=50, th=12, pad=float(E('ICON_PAD', 0.12)))]
        c['beam'] = dict(c['beam'], w0=16, w1=float(E('ICON_W1', 150)))
        c['marks'] = []
    elif name == 'H6_icon':
        # the chair, the hero and the light's spot; the seeker's light comes in from the frame's edge
        c = icon_of(cfgs['H6'], lens=float(E('ICON_LENS', 108)), dist=float(E('ICON_DIST', 40)), elev=36, cells=40, line_px=2.4, arm=40, th=9, look_dz=1.5)
        c['look'][0] -= float(E('ICON_DX', 4.2)); c['look'][1] += float(E('ICON_DY', 2.2))
        c['depth'] = (28, 60)
        c['brackets'] = [dict(cfgs['H6']['brackets'][0], arm=50, th=12, pad=float(E('ICON_PAD', 0.1)))]
        c['beam'] = dict(cfgs['H6']['beam'], w0=14, w1=float(E('ICON_W1', 170)))
    elif name == 'H5_icon':
        # (critics: the beam in the icon too) - the armchair and the hero on the right, the sofa's end in the light at left
        c = icon_of(cfgs['H5'], lens=float(os.environ.get('ICON_LENS', 100)), dist=float(os.environ.get('ICON_DIST', 40)), elev=36, cells=40, line_px=2.4, arm=40, th=9, look_dz=1.5)
        c['look'][0] -= float(os.environ.get('ICON_DX', 3.6)); c['look'][1] += float(os.environ.get('ICON_DY', 4.0))
        c['depth'] = (28, 60)
        c['beam'] = dict(cfgs['H5']['beam'], w0=30, w1=float(os.environ.get('ICON_W1', 190)), end=[float(v) for v in os.environ.get('ICON_END', '0.12,0.66').split(',')])
    else:
        c = icon_of(cfgs[name[:-5]], lens=90, dist=48, elev=38)
    json.dump(c, open(out, 'w'), indent=1)
    print('wrote', out, len(c['items']), 'items (icon)')
    sys.exit(0)
c = cfgs[name]
c['res'] = res
if res[0] < 1920:
    c['line_px'] = c['line_px'] * res[0] / 1920
    if 'line_px_single' in c: c['line_px_single'] = c['line_px_single'] * res[0] / 1920
json.dump(c, open(out, 'w'), indent=1)
print('wrote', out, len(c['items']), 'items')
