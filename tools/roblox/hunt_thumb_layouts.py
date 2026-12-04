# HOUSE HUNT thumbnail layouts for hunt_thumb.py (4 Dec 2026): each config is a crowd, the props, the hider, the camera,
# the brackets and the beam. The rounds (A..C5) are kept: B5 = the main thumbnail and (B5_icon) its 512 icon, C5 = the
# alternate. The kit: blender -b --factory-startup -P tools/roblox/hunt_propgun.py -- <dir> (writes hunt_propgun.glb)
#   py tools/roblox/hunt_thumb_layouts.py <name> <out.json> [w h]      (HUNT_KIT = the glb's path)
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


def icon_of(base, lens, dist, elev, yoff=0.0, cells=46, line_px=2.6, arm=40, th=7, plusz=22, look_dz=1.8):
    c = json.loads(json.dumps(base))
    h = next(i for i in c['items'] if i['kind'] == 'hider')
    c.update(res=[512, 512], lens=lens, dist=dist, elev=elev, look=[h['at'][0], h['at'][1] + yoff, look_dz], cells=cells,
             line_px=line_px, line_px_single=line_px)
    c['brackets'] = [{'target': 'hider', 'pad': 0.1, 'arm': arm, 'th': th}]
    c['marks'] = []
    return c


if name.endswith('_icon'):
    if name in ('B3_icon', 'B4_icon', 'B5_icon'):
        c = icon_of(cfgs[name[:-5]], lens=120, dist=30, elev=38, cells=40, line_px=2.4, arm=46, th=10, look_dz=2.6)
        c['depth'] = (24, 44); c.pop('beam', None)
    else:
        c = icon_of(cfgs[name[:-5]], lens=90, dist=48, elev=38)
    json.dump(c, open(out, 'w'), indent=1)
    print('wrote', out, len(c['items']), 'items (icon)')
    sys.exit(0)
c = cfgs[name]
c['res'] = res
if res[0] < 1920: c['line_px'] = c['line_px'] * res[0] / 1920
json.dump(c, open(out, 'w'), indent=1)
print('wrote', out, len(c['items']), 'items')
