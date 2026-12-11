# Deep Space finisher, animatic v10 (11 Dec), the owner's notes on v9: "some shots could be paned slower to add a more
# dramatic and cinematic effect! The shot where it shows the player and the planet. Slower with prettier lighting and then
# maybe a clip of the enemy cooking in their home and they turn to look towards a window ... then a close up of their face
# and the cut/ transition into the close up of the player and then pose and explosion".
#   S1_far and S2_roof run longer with slower drifts; S2_roof gets a sunrise on the planet's edge behind him (a warm dawn
#   key from behind, the planet's night side with town lights); three kitchen shots K1-K3 (deepspace_kitchen.py renders
#   them into the same frames folder) go between the push-off and the eyes. Frames of the K shots are skipped here.
# v9 (11 Dec), the owner's notes on v8: the first shot is the FAR shot (the whole ship over
# the planet), and no zoom-ins anywhere: framings change by cuts (far ship -> far rail lean on the roof -> side-on lean ->
# ...; shot 6 cuts from the ring to the core). Cameras hold or drift sideways only. The raised fist ("a Subaru style pose") stays.
# v8 (11 Dec): v7 + round-3 critics: push-off visible before the 2|3 cut, shot 5 from lower behind
# (his back to us, fist against the ring's lit inner face), ring dark until the lock then clearly lit, a broken dust cloud
# instead of a clean disc, and a longer over-the-shoulder ending with dark sky above the glow.
# v7 (11 Dec). Owner: "He's on the ship not a seperate dock thing": the player now stands ON the
# warship, on the bridge roof's front edge (a flat deck at hull height ~24), leaning on a ship railing, looking down the hull to
# the cannon ring; he is tilted with the ship (its up is his up) and the close cameras use the ship's up. No dock, no pylon.
# Earlier v7 notes: v6 + round-2 critics: shorter wide, the overhead drifts then cranes (ease in-out) to a
# side-on landing, a second glance toward the lens from the mocap, the fist held longer with the ring flashing on the lock and
# framed inside it, the cannon already glowing at the cut, the aftermath: shock ring + dust glow, ending over his shoulder.
# Deep Space finisher, animatic v6 (11 Dec): v5 + both critics' shared fixes (bored glance layered from mocap h_148 look away,
# rim light, crane lands on the lean, the fold plays on screen, motivated cuts: ring ignites behind the fist, accelerating charge,
# thick beam in the same screen direction, X fades). v5 notes follow.
# Deep Space finisher, animatic v5 (11 Dec): v4's 8 shots, made to FLOW (owner: "leaning on it like he looks bored ... make it flow
# better! The pose is cute"): a real rail lean (Quaternius UAL2 Idle_Rail_Loop, CC0) cross-faded into the push-off and the
# folded arms (UAL2 Idle_FoldArms_Loop), then into the kept fist raise; cut on action 2->3; camera moves carried; no dead frames.
# (v4's notes:) the OWNER'S SHOT LIST (10 Dec), replacing the 9-panel cut:
#   1 super-far wide: the player at a rail, tiny in space        2 overhead of the warship, the planet below
#   3 the player pushes off the rail, crosses arms                  4 smash-cut to the eyes (sting in the MP4)
#   5 from behind: one hand raised, held, the ship + planet ahead    6 the cannon charges (jaws open, ring spins, core)
#   F1 it fires: IMPACT FRAME 1                                      7 overhead: the beam lands on the planet
#   F2 the planet bursts: IMPACT FRAME 2 (X inside)                  8 colour aftermath hold
# The ship is the epic warship (warship7 + warship_hero paint): body once + 7 jaw/core states. R15 avatar from vault
# mocap (avatar_kit.py; the clips' own frames, never hand-posed). Pacing: slow 1-2, snappy 3-4, 5 breathes, charge-hit-payoff.
#   blender -b --factory-startup -P deepspace_animatic4.py -- <frames dir> [first last | mids] [scale%]
import os, sys, math, json, random
_here = os.path.dirname(os.path.abspath(__file__))
_MY = sys.argv[sys.argv.index('--') + 1:]
OUTF = _MY[0]; os.makedirs(OUTF, exist_ok=True)
MIDS = len(_MY) > 1 and _MY[1] == 'mids'
F0, F1 = (int(_MY[1]), int(_MY[2])) if (len(_MY) > 2 and not MIDS) else (0, 99999)
SCALE = int(_MY[3]) if (len(_MY) > 3 and not MIDS) else (int(_MY[2]) if MIDS and len(_MY) > 2 else 50)
FPS = 24

# ---------------------------------------------------------------- the ship + paint + world (warship_hero up to its shots)
_argv = sys.argv
sys.argv = [_argv[0], '--', os.path.join(OUTF, '_hero'), os.environ.get('SAMPLES', '10'), 'F1', 'none']
hs_ = open(os.path.join(_here, 'warship_hero.py'), encoding='utf-8').read()
hs_ = hs_[:hs_.index('\ndef shoot(')]
BUILD = '''_pj, _cr = p_jaws, cradle
def _noop(*a, **k): pass
p_jaws = _noop; cradle = _noop
p_ship('body', I4, 0.0, **KW)
p_jaws = _pj; cradle = _cr
_R = p_rows(KW.get('beam', 14.6))
JSTATES = [0, 5, 10, 15, 20, 25, 30]
for k_, op_ in enumerate(JSTATES):
    p_jaws('J%d' % k_, I4, _R, 24.0, op_); cradle('J%d' % k_, I4, 24.0, cat(_R, 24.0)[4], op_)'''
for a, b in (("p_ship('closed', I4, 0.0, **KW)\np_ship('open', I4, OPEN_DEG, **KW)", BUILD),
             ("for t in ('closed', 'open'):\n    for o in TAKES[t]:", "for t in list(TAKES):\n    for o in TAKES[t]:"),
             ("for t in ('closed', 'open'):\n    yp_ = ", "for t in ('body',):\n    yp_ = "),
             ("TAKES['open'].append(disc)", "TAKES['J6'].append(disc)")):
    assert a in hs_, a[:50]; hs_ = hs_.replace(a, b)
exec(compile(hs_, 'warship_hero', 'exec'))
sys.argv = _argv
cam_d.clip_start = 0.01; cam_d.clip_end = 40000
CAM = cam

SHIP = bpy.data.objects.new('SHIP', None); sc.collection.objects.link(SHIP)
for t_, objs in TAKES.items():
    for o in objs: o.parent = SHIP
PITCH = 25.0
SHIP.rotation_euler = (0, math.radians(PITCH), 0)
RING_OBJS = [o for o in TAKES['body'] if ROLE.get(o.name) == 'ring']
for o in RING_OBJS: o.rotation_mode = 'XYZ'
JAWS = {k: TAKES['J%d' % k] for k in range(len(JSTATES))}
HALO_MR = next(n for n in MATS['ring'].node_tree.nodes if n.bl_idname == 'ShaderNodeMapRange' and abs(n.inputs['To Max'].default_value - 7.0) < 1e-3)
CORE_EM = next(n for n in MATS['core'].node_tree.nodes if n.bl_idname == 'ShaderNodeEmission')
ENG_EM = next(n for n in MATS['engine_core'].node_tree.nodes if n.bl_idname == 'ShaderNodeEmission')
ZC0 = cat(_R, 24.0)[4]


def core_local(op):
    k = min(1.0, op / 30.0); return Vector((24.0 + 0.5 + 8.3 * k, 0, ZC0)), 2.3 + 1.3 * k


SHIP_M = Matrix.Rotation(math.radians(PITCH), 4, 'Y')
DIR = (SHIP_M.to_3x3() @ Vector((1, 0, 0))).normalized()

# ---------------------------------------------------------------- the planet: huge, below and ahead; rocky (it has to crack)
PL = Vector((1800.0, 0.0, -2400.0)); PR = 2100.0
planet.location = PL; planet.scale = (PR / 700.0,) * 3
pm2 = bpy.data.materials.new('rockplanet'); N, L = nodes(pm2); pp2 = N['Principled BSDF']
tc2 = N.new('ShaderNodeTexCoord'); nz2 = N.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 3.2; nz2.inputs['Detail'].default_value = 12.0
nz2.inputs['Roughness'].default_value = 0.62; L.new(tc2.outputs['Generated'], nz2.inputs['Vector'])
r2 = N.new('ShaderNodeValToRGB'); E2 = r2.color_ramp.elements
E2[0].position = 0.42; E2[0].color = (0.012, 0.016, 0.04, 1); E2[1].position = 0.62; E2[1].color = (0.13, 0.1, 0.1, 1)
e3 = E2.new(0.5); e3.color = (0.06, 0.05, 0.06, 1); e4 = E2.new(0.75); e4.color = (0.2, 0.17, 0.17, 1)
L.new(nz2.outputs['Fac'], r2.inputs['Fac']); L.new(r2.outputs['Color'], pp2.inputs['Base Color']); pp2.inputs['Roughness'].default_value = 0.85
lw2 = N.new('ShaderNodeLayerWeight'); lw2.inputs['Blend'].default_value = 0.15
pw2 = N.new('ShaderNodeMath'); pw2.operation = 'POWER'; pw2.inputs[1].default_value = 3.0; L.new(lw2.outputs['Fresnel'], pw2.inputs[0])
mk2 = N.new('ShaderNodeMath'); mk2.operation = 'MULTIPLY'; mk2.inputs[1].default_value = 1.2; L.new(pw2.outputs[0], mk2.inputs[0])
pp2.inputs['Emission Color'].default_value = (0.42, 0.52, 1.0, 1); L.new(mk2.outputs[0], pp2.inputs['Emission Strength'])
CITYK = N.new('ShaderNodeValue'); CITYK.outputs[0].default_value = 0.0
_sc_ = N.new('ShaderNodeVectorMath'); _sc_.operation = 'SCALE'; _sc_.inputs[0].default_value = (0.42, 0.52, 1.0); L.new(mk2.outputs[0], _sc_.inputs['Scale'])
_vo = N.new('ShaderNodeTexVoronoi'); _vo.inputs['Scale'].default_value = float(os.environ.get('CITYS', 520.0)); L.new(tc2.outputs['Generated'], _vo.inputs['Vector'])
_vd = N.new('ShaderNodeMapRange'); _vd.inputs['From Min'].default_value = 0.0; _vd.inputs['From Max'].default_value = float(os.environ.get('CITYD', 0.13)); _vd.inputs['To Min'].default_value = 1.0; _vd.inputs['To Max'].default_value = 0.0
L.new(_vo.outputs['Distance'], _vd.inputs['Value'])
_cn = N.new('ShaderNodeTexNoise'); _cn.inputs['Scale'].default_value = float(os.environ.get('CITYN', 2.5)); _cn.inputs['Detail'].default_value = 3.0; L.new(tc2.outputs['Generated'], _cn.inputs['Vector'])
_cm = N.new('ShaderNodeMapRange'); _cm.inputs['From Min'].default_value = float(os.environ.get('CITYM0', 0.56)); _cm.inputs['From Max'].default_value = float(os.environ.get('CITYM1', 0.63)); L.new(_cn.outputs['Fac'], _cm.inputs['Value'])
_ge = N.new('ShaderNodeNewGeometry'); DAWN_DOT = N.new('ShaderNodeVectorMath'); DAWN_DOT.operation = 'DOT_PRODUCT'; L.new(_ge.outputs['Normal'], DAWN_DOT.inputs[0])
_nm = N.new('ShaderNodeMapRange'); _nm.inputs['From Min'].default_value = 0.05; _nm.inputs['From Max'].default_value = -0.3; L.new(DAWN_DOT.outputs['Value'], _nm.inputs['Value'])
_m1 = N.new('ShaderNodeMath'); _m1.operation = 'MULTIPLY'; L.new(_vd.outputs['Result'], _m1.inputs[0]); L.new(_cm.outputs['Result'], _m1.inputs[1])
_m2 = N.new('ShaderNodeMath'); _m2.operation = 'MULTIPLY'; L.new(_m1.outputs[0], _m2.inputs[0]); L.new(_nm.outputs['Result'], _m2.inputs[1])
_m3 = N.new('ShaderNodeMath'); _m3.operation = 'MULTIPLY'; L.new(_m2.outputs[0], _m3.inputs[0]); L.new(CITYK.outputs[0], _m3.inputs[1])
_cc = N.new('ShaderNodeVectorMath'); _cc.operation = 'SCALE'; _cc.inputs[0].default_value = (1.0, 0.62, 0.32); L.new(_m3.outputs[0], _cc.inputs['Scale'])
_ad = N.new('ShaderNodeVectorMath'); _ad.operation = 'ADD'; L.new(_sc_.outputs[0], _ad.inputs[0]); L.new(_cc.outputs[0], _ad.inputs[1])
for _lk in list(pp2.inputs['Emission Strength'].links): L.remove(_lk)
pp2.inputs['Emission Strength'].default_value = 1.0; L.new(_ad.outputs[0], pp2.inputs['Emission Color'])
planet.data.materials.clear(); planet.data.materials.append(pm2)


def ray_sphere(o, d, c, r):
    oc = o - c; b = oc.dot(d); cc = oc.dot(oc) - r * r; disc = b * b - cc
    return None if disc < 0 else -b - math.sqrt(disc)


CORE_FIRE_W = SHIP_M @ core_local(30)[0]
TGT = CORE_FIRE_W + DIR * ray_sphere(CORE_FIRE_W, DIR, PL, PR)
print('TGT', TGT, 'beam', (TGT - CORE_FIRE_W).length)
if os.environ.get('PROBE'): exec(open(os.environ['PROBE'], encoding='utf-8').read()); sys.exit(0)

# ---------------------------------------------------------------- the nebula (camera rays only, quiet)
wnt = sc.world.node_tree; wn2 = wnt.nodes; wl2 = wnt.links
addw_ = next(n for n in wn2 if n.bl_idname == 'ShaderNodeAddShader')
tcn = wn2.new('ShaderNodeTexCoord'); nzn = wn2.new('ShaderNodeTexNoise'); nzn.inputs['Scale'].default_value = 1.4; nzn.inputs['Detail'].default_value = 8.0
wl2.new(tcn.outputs['Generated'], nzn.inputs['Vector'])
rn = wn2.new('ShaderNodeValToRGB'); RN = rn.color_ramp.elements
RN[0].position = 0.5; RN[0].color = (0, 0, 0, 1); RN[1].position = 0.78; RN[1].color = (0.16, 0.07, 0.24, 1)
wl2.new(nzn.outputs['Fac'], rn.inputs['Fac'])
bn = wn2.new('ShaderNodeBackground'); bn.inputs['Strength'].default_value = 0.35; wl2.new(rn.outputs['Color'], bn.inputs['Color'])
add2 = wn2.new('ShaderNodeAddShader'); mixn = next(n for n in wn2 if n.bl_idname == 'ShaderNodeMixShader')
wl2.new(addw_.outputs[0], add2.inputs[0]); wl2.new(bn.outputs[0], add2.inputs[1]); wl2.new(add2.outputs[0], mixn.inputs[2])

# ---------------------------------------------------------------- the player: R15 avatar from mocap, at R15 scale beside the ship
MOCAP = os.path.join(os.path.dirname(_here), 'thumb', 'mocap')
exec(open(os.path.join(_here, 'avatar_kit.py'), encoding='utf-8').read())
AV_S = 0.32                                           # avatar units (R15 ~5.2 tall) -> ship units: the ship is ~65 players long
PLAYER = Avatar('player', {'skin': (0.93, 0.94, 1.0), 'shirt': (0.12, 0.1, 0.16), 'pants': (0.06, 0.055, 0.08)}, face=True)
PLAYER.root.scale = (AV_S,) * 3
_pe = M_EYE.node_tree.nodes['Principled BSDF']; _pe.inputs['Base Color'].default_value = (0.006, 0.006, 0.014, 1); _pe.inputs['Roughness'].default_value = 0.07
THETA = 0.0                                            # facing in the ship's own frame: 0 = toward the bow
SR = SHIP_M.to_3x3()
Fl = Vector((math.cos(math.radians(THETA)), math.sin(math.radians(THETA)), 0)); Ul = Vector((0, 0, 1)); Ll = Ul.cross(Fl)
F_ = SR @ Fl; U_ = SR @ Ul; L_ = SR @ Ll
YAW = math.degrees(math.atan2(-Fl.x, -Fl.y))
PLAYER.root.rotation_euler = (0, math.radians(PITCH), 0)    # he stands on the ship: tilted with it
bpy.context.view_layer.update(); _dg = bpy.context.evaluated_depsgraph_get(); _Mi = SHIP_M.inverted(); _dn = SR @ Vector((0, 0, -1))


def deck_z(x, y):
    hit, loc, nrm, idx, ob, _ = sc.ray_cast(_dg, SHIP_M @ Vector((x, y, 60.0)), _dn)
    return (_Mi @ loc).z if hit else None


PY_ = float(os.environ.get('PY', -2.0)); X0_ = -13.0; DECKZ = deck_z(X0_, PY_)
EDGE_X = X0_
while deck_z(EDGE_X + 0.1, PY_) is not None and abs(deck_z(EDGE_X + 0.1, PY_) - DECKZ) < 0.25: EDGE_X += 0.1
print('DECK z %.2f, front edge x %.2f' % (DECKZ, EDGE_X))
P0 = SHIP_M @ Vector((EDGE_X - 1.0, PY_, DECKZ))          # provisional: set once the rail reach is known


def W(f, l, u):
    """player frame (avatar units: forward, left, up) -> world"""
    return P0 + (F_ * f + L_ * l + U_ * u) * AV_S


# the player's clips (mocap only; cross-fades between clips, never a hand pose)
CLIP_RAIL, CLIP_ARMS, CLIP_RAISE = 'q2_Idle_Rail_Loop', 'q2_Idle_FoldArms_Loop', 'h_114_victory_idle_3'


def reface(name, yaw_to=180.0):
    """turn a clip about the vertical so its body faces yaw_to (the Mixamo clips' 180); Quaternius clips face ~0"""
    fr = clip(name); P = {k: Vector(v) for k, v in fr[0]['pos'].items()}
    up = _n(P['Neck'] - P['Spine1']); rt = P['RightArm'] - P['LeftArm']; rt = _n(rt - up * rt.dot(up)); fw = up.cross(rt)
    R = Matrix.Rotation(math.radians(yaw_to - math.degrees(math.atan2(fw.x, fw.z))), 3, 'Y')
    for f_ in fr:
        f_['pos'] = {k: list(R @ Vector(v)) for k, v in f_['pos'].items()}
        f_['rot'] = {k: [list(r) for r in (R @ Matrix(m))] for k, m in f_['rot'].items()}


for c_ in (CLIP_RAIL, CLIP_ARMS): reface(c_)


def mixf(a, b, w):
    out = {'pos': {}, 'rot': {}}
    for k in a['pos']:
        if k in b['pos']: out['pos'][k] = [a['pos'][k][i] * (1 - w) + b['pos'][k][i] * w for i in range(3)]
    for k in set(a['rot']) | set(b['rot']):
        if k in a['rot'] and k in b['rot']: out['rot'][k] = [[a['rot'][k][i][j] * (1 - w) + b['rot'][k][i][j] * w for j in range(3)] for i in range(3)]
        else: out['rot'][k] = (a['rot'] if k in a['rot'] else b['rot'])[k]
    return out


def fr_at(c, k, loop=True):
    fr = clip(c); n = len(fr) - 1
    k = (k % n) if loop else max(0.0, min(float(n), k))
    i0 = int(math.floor(k)); i1 = min(i0 + 1, n); return mixf(fr[i0], fr[i1], k - i0)


_BN = [0]


def as_clip(frame):
    _BN[0] += 1; nm = '__b%d' % _BN[0]; CL[nm] = [frame]; return nm


_T0 = Matrix.Rotation(-math.radians(YAW), 3, 'Y')
_fs, _us = [], []
for k_ in (0, 20, 40, 60):
    for (pname, key, Fm, c) in pose(as_clip(fr_at(CLIP_RAIL, k_)), 0):
        if pname in ('LAR', 'LAL'):
            _fs.append(((_C @ (_T0 @ c))).dot(Fl))
            _us += [((_C @ (_T0 @ (Fm @ v.co + c)))).dot(Ul) for v in PARTS[key].vertices]
RF = sum(_fs) / len(_fs); RU = min(_us) - 0.17
print('RAIL at f %.2f u %.2f (avatar units)' % (RF, RU))
RAILX = EDGE_X - 0.15; P0 = SHIP_M @ Vector((RAILX - RF * AV_S, PY_, DECKZ)); print('P0 (ship-local)', (RAILX - RF * AV_S, PY_, DECKZ))

# the catwalk: a station arm, deck + front rail + back rail, practical lamps, a pylon down into the dark
M_CAT = bpy.data.materials.new('catdeck'); N, L = nodes(M_CAT); pc = N['Principled BSDF']
pc.inputs['Base Color'].default_value = (0.05, 0.045, 0.07, 1); pc.inputs['Metallic'].default_value = 0.7; pc.inputs['Roughness'].default_value = 0.45
M_RAIL = bpy.data.materials.new('rail'); N, L = nodes(M_RAIL); pr_ = N['Principled BSDF']
pr_.inputs['Base Color'].default_value = (0.32, 0.3, 0.36, 1); pr_.inputs['Metallic'].default_value = 1.0; pr_.inputs['Roughness'].default_value = 0.3
M_LAMP = mat_emit('lamp', (1.0, 0.78, 0.5), 9.0)
RotZ = SHIP_M @ Matrix.Rotation(math.radians(THETA), 4, 'Z')


def wbox(c, size, mat, rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0); o = bpy.context.active_object
    o.matrix_world = Matrix.Translation(W(*c)) @ RotZ @ (rot or Matrix.Identity(4)) @ Matrix.Diagonal((size[0] * AV_S, size[1] * AV_S, size[2] * AV_S, 1))
    o.data.materials.append(mat); bv = o.modifiers.new('b', 'BEVEL'); bv.width = 0.03; bv.segments = 2; return o


def wcyl(c, r, h, mat, axis='Z'):
    bpy.ops.mesh.primitive_cylinder_add(radius=1.0, depth=1.0, vertices=16); o = bpy.context.active_object
    R_ = {'Z': Matrix.Identity(4), 'Y': Matrix.Rotation(math.radians(90), 4, 'X'), 'X': Matrix.Rotation(math.radians(90), 4, 'Y')}[axis]
    o.matrix_world = Matrix.Translation(W(*c)) @ RotZ @ R_ @ Matrix.Diagonal((r * AV_S, r * AV_S, h * AV_S, 1))
    o.data.materials.append(mat); return o


def sbox(c, size, mat):
    bpy.ops.mesh.primitive_cube_add(size=1.0); o = bpy.context.active_object
    o.matrix_world = SHIP_M @ Matrix.Translation(Vector(c)) @ Matrix.Diagonal((size[0], size[1], size[2], 1)); o.data.materials.append(mat); return o


def scyl(c, r, h, mat, axis='Z'):
    bpy.ops.mesh.primitive_cylinder_add(radius=1.0, depth=1.0, vertices=16); o = bpy.context.active_object
    R_ = {'Z': Matrix.Identity(4), 'Y': Matrix.Rotation(math.radians(90), 4, 'X'), 'X': Matrix.Rotation(math.radians(90), 4, 'Y')}[axis]
    o.matrix_world = SHIP_M @ Matrix.Translation(Vector(c)) @ R_ @ Matrix.Diagonal((r, r, h, 1)); o.data.materials.append(mat); return o


# the bridge roof's railing (part of the ship): posts + top rail + mid rail along the roof's front edge
RH = RU * AV_S; RW = 6.2
for k_ in range(-4, 5): scyl((RAILX, k_ * RW / 4.0, DECKZ + RH / 2), 0.045, RH, M_RAIL)
for z_, r_ in ((RH, 0.05), (RH * 0.56, 0.032)): scyl((RAILX, 0.0, DECKZ + z_), r_, RW * 2, M_RAIL, 'Y')
# a warm practical over the player (keeps the face and the arms readable close up)
SUNS = [(l_, l_.energy) for l_ in bpy.data.lights if l_.type == 'SUN' and l_.name.startswith('sun')]
pl_d = bpy.data.lights.new('practical', 'AREA'); pl_d.energy = 60.0; pl_d.size = 1.2; pl_d.color = (1.0, 0.82, 0.62)
pl_o = bpy.data.objects.new('practical', pl_d); sc.collection.objects.link(pl_o); pl_o.location = W(2.5, 1.5, 9.0)
pl_o.rotation_euler = (W(0, 0, 4) - pl_o.location).to_track_quat('-Z', 'Y').to_euler()

rim_d = bpy.data.lights.new('rim', 'AREA'); rim_d.energy = 0.0; rim_d.size = 2.0; rim_d.color = (0.62, 0.72, 1.0)
rim_o = bpy.data.objects.new('rim', rim_d); sc.collection.objects.link(rim_o); rim_o.location = W(7.0, 4.0, 7.0)
rim_o.rotation_euler = (W(0, 0, 3.0) - rim_o.location).to_track_quat('-Z', 'Y').to_euler()
onlyplayer = bpy.data.collections.new('onlyplayer')
for o in PLAYER.root.children_recursive: onlyplayer.objects.link(o)
rim_o.light_linking.receiver_collection = onlyplayer
for c_ in onlyplayer.collection_objects: c_.light_linking.link_state = 'INCLUDE'
# the player takes no sun/strip light (the warm practical shapes them; from behind they read as a silhouette)
noplayer = bpy.data.collections.new('noplayer')
for o in PLAYER.root.children_recursive: noplayer.objects.link(o)
for lo_ in [o for o in bpy.data.objects if o.type == 'LIGHT' and o.name.startswith(('sun', 'strip'))]:
    lo_.light_linking.receiver_collection = noplayer
for c_ in noplayer.collection_objects: c_.light_linking.link_state = 'EXCLUDE'

# ---------------------------------------------------------------- the beam, the crack network, the burst (scaled to the planet)
KS = PR / 121.0


def emit_mat(name, col, k):
    m = mat_emit(name, col, k); e = next(n for n in m.node_tree.nodes if n.bl_idname == 'ShaderNodeEmission'); return m, e


M_BEAM, BEAM_EM = emit_mat('beam', (0.85, 0.7, 1.0), 14.0)
bpy.ops.mesh.primitive_cylinder_add(radius=1.0, depth=1.0, vertices=32); BEAM = bpy.context.active_object; BEAM.data.materials.append(M_BEAM)
M_SHEATH = bpy.data.materials.new('sheath'); M_SHEATH.use_nodes = True; _sn = M_SHEATH.node_tree.nodes; _sl = M_SHEATH.node_tree.links
for _x in list(_sn): _sn.remove(_x)
_so = _sn.new('ShaderNodeOutputMaterial'); _sm = _sn.new('ShaderNodeMixShader'); _st = _sn.new('ShaderNodeBsdfTransparent'); _se = _sn.new('ShaderNodeEmission')
_se.inputs['Color'].default_value = (0.78, 0.58, 1.0, 1); _se.inputs['Strength'].default_value = 2.4; _sm.inputs['Fac'].default_value = 0.8
_sl.new(_se.outputs[0], _sm.inputs[1]); _sl.new(_st.outputs[0], _sm.inputs[2]); _sl.new(_sm.outputs[0], _so.inputs['Surface'])
bpy.ops.mesh.primitive_cylinder_add(radius=1.0, depth=1.0, vertices=32); SHEATH = bpy.context.active_object; SHEATH.data.materials.append(M_SHEATH)
M_HIT, HIT_EM = emit_mat('hitglow', (1.0, 0.7, 0.4), 18.0)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=32, ring_count=16); HIT = bpy.context.active_object; HIT.data.materials.append(M_HIT)

FACE = (TGT - PL).normalized(); T1 = Vector((0, 1, 0)).cross(FACE).normalized(); T2 = FACE.cross(T1).normalized()
rnd3 = random.Random(21)


def on_sphere(x, y, lift=2.0):
    z = math.sqrt(max(0.0, 1 - x * x - y * y)); d = (FACE * z + T1 * x + T2 * y).normalized()
    return PL + d * (PR + lift), d


def walk(x, y, ang, n, step, spread):
    pts = [(x, y)]
    for _ in range(n):
        ang += math.radians(rnd3.uniform(-spread, spread)); x += step * math.cos(ang); y += step * math.sin(ang)
        if x * x + y * y > 0.55: break
        pts.append((x, y))
    return pts


paths = []
for base in (math.radians(20), math.radians(140), math.radians(255)):
    main = walk(0.0, 0.0, base, 14, 0.045, 38); paths.append((main, 0.0))
    for j in (3, 6, 9, 11):
        if j < len(main):
            fx_, fy_ = main[j]; fa = base + math.radians(rnd3.choice((-1, 1)) * rnd3.uniform(30, 60))
            paths.append((walk(fx_, fy_, fa, rnd3.randint(3, 6), 0.04, 30), j / 14.0))
cme = bpy.data.meshes.new('cracknet'); cbm = bmesh.new(); birth_l = cbm.verts.layers.float.new('birth')
for (pts, b0) in paths:
    tot = max(1, len(pts) - 1)
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        p0, d0 = on_sphere(x0, y0); p1, d1 = on_sphere(x1, y1)
        dirp = (p1 - p0).normalized(); nrm = d0.cross(dirp).normalized()
        w0 = 2.2 * KS * (1 - 0.7 * (i / tot)) * (0.7 if b0 > 0 else 1.0); w1 = 2.2 * KS * (1 - 0.7 * ((i + 1) / tot)) * (0.7 if b0 > 0 else 1.0)
        vs = [cbm.verts.new(p0 - nrm * w0 / 2), cbm.verts.new(p1 - nrm * w1 / 2), cbm.verts.new(p1 + nrm * w1 / 2), cbm.verts.new(p0 + nrm * w0 / 2)]
        bt = min(1.0, b0 + (1 - b0) * (i / tot) * 0.9 + 0.02)
        for v in vs: v[birth_l] = bt
        cbm.faces.new(vs)
cbm.to_mesh(cme); cbm.free()
CNET = bpy.data.objects.new('cracknet', cme); sc.collection.objects.link(CNET)
cm = bpy.data.materials.new('magma'); cm.use_nodes = True; cn = cm.node_tree.nodes; cl = cm.node_tree.links
for n in list(cn): cn.remove(n)
co_ = cn.new('ShaderNodeOutputMaterial'); ce = cn.new('ShaderNodeEmission'); ce.inputs['Color'].default_value = (1.0, 0.5, 0.15, 1); ce.inputs['Strength'].default_value = 14.0
ct = cn.new('ShaderNodeBsdfTransparent'); cmx = cn.new('ShaderNodeMixShader'); at_ = cn.new('ShaderNodeAttribute'); at_.attribute_name = 'birth'
GROW = cn.new('ShaderNodeValue'); GROW.outputs[0].default_value = 0.0
cmp_ = cn.new('ShaderNodeMath'); cmp_.operation = 'GREATER_THAN'; cl.new(at_.outputs['Fac'], cmp_.inputs[0]); cl.new(GROW.outputs[0], cmp_.inputs[1])
cl.new(cmp_.outputs[0], cmx.inputs['Fac']); cl.new(ce.outputs[0], cmx.inputs[1]); cl.new(ct.outputs[0], cmx.inputs[2]); cl.new(cmx.outputs[0], co_.inputs['Surface'])
CNET.data.materials.append(cm)
LIFT = []
for (pts, b0) in paths:
    for i in range(1, len(pts) - 1, 2):
        x_, y_ = pts[i]; p_, d_ = on_sphere(x_ + rnd3.uniform(-0.015, 0.015), y_ + rnd3.uniform(-0.015, 0.015), lift=0.0)
        bpy.ops.mesh.primitive_ico_sphere_add(radius=rnd3.uniform(1.0, 2.4) * KS * 0.6, subdivisions=1, location=p_)
        ch = bpy.context.active_object; ch.data.materials.append(pm2)
        LIFT.append((ch, p_, d_, min(1.0, b0 + (1 - b0) * (i / max(1, len(pts) - 1)) * 0.9 + 0.05), rnd3.uniform(3, 9)))


def ember_mat():
    m = bpy.data.materials.new('ember'); m.use_nodes = True; nt = m.node_tree; N_ = nt.nodes; L = nt.links; p = N_['Principled BSDF']
    p.inputs['Base Color'].default_value = (0.05, 0.035, 0.045, 1); p.inputs['Roughness'].default_value = 0.85
    tc = N_.new('ShaderNodeTexCoord'); nz = N_.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 6.0
    L.new(tc.outputs['Object'], nz.inputs['Vector']); cr = N_.new('ShaderNodeValToRGB'); E = cr.color_ramp.elements
    E[0].position = 0.5; E[0].color = (0, 0, 0, 1); E[1].position = 0.62; E[1].color = (1.0, 0.42, 0.1, 1)
    L.new(nz.outputs['Fac'], cr.inputs['Fac']); L.new(cr.outputs['Color'], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 6.0
    return m


M_EMBER = ember_mat(); CHUNKS = []
for k in range(80):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=1.0, subdivisions=1); ch = bpy.context.active_object; ch.data.materials.append(M_EMBER); CHUNKS.append(ch)
M_FLASH, FLASH_EM = emit_mat('flash', (1.0, 0.85, 0.7), 20.0)
M_X, X_EM = emit_mat('xburst', (1.0, 0.86, 0.6), 18.0)
XS = []
for k in range(2):
    bpy.ops.mesh.primitive_cube_add(size=1.0); xo = bpy.context.active_object; xo.data.materials.append(M_X); XS.append(xo)
M_RING, RING_EM = emit_mat('shock', (0.8, 0.6, 1.0), 8.0)
bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.03, major_segments=128, minor_segments=8); SHOCK = bpy.context.active_object; SHOCK.data.materials.append(M_RING)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=32, ring_count=16); FLASH = bpy.context.active_object; FLASH.data.materials.append(M_FLASH)
for o in (BEAM, SHEATH, HIT, CNET, FLASH, SHOCK) + tuple(XS) + tuple(CHUNKS) + tuple(c[0] for c in LIFT):
    try: nofill.objects.link(o) if o.name not in nofill.objects else None
    except Exception: pass
for o in list(nofill.collection_objects):
    try: o.light_linking.link_state = 'EXCLUDE'
    except Exception: pass

# ---------------------------------------------------------------- the cut (seconds per shot)
NAMES = ['S1_far', 'S2_roof', 'S2_lean', 'S3_arms', 'K1_cook', 'K2_turn', 'K3_face', 'S4_eyes', 'S5_raise', 'S6_charge', 'F1_fire', 'S7_land', 'F2_boom', 'S8_after']
DUR = [1.9, 2.4, 1.5, 1.0, 1.3, 1.6, 0.8, 0.45, 1.55, 1.5, 0.5, 1.3, 0.5, 1.6]
SHOTS = []; f0 = 0
for n_, d_ in zip(NAMES, DUR):
    nf = int(round(d_ * FPS)); SHOTS.append((n_, f0, f0 + nf - 1)); f0 += nf
LAST = SHOTS[-1][2]; SH = {n: (a, b) for (n, a, b) in SHOTS}


def shot_at(f):
    for (n, a, b) in SHOTS:
        if a <= f <= b: return n, (f - a) / max(1, b - a), (f - a) / FPS
    return SHOTS[-1][0], 1.0, 0.0


CAM_UP = [None]


def cam_key(f, loc, look, lens, fill=0.6):
    fw = (Vector(look) - Vector(loc)).normalized()
    if CAM_UP[0] is None: rot = fw.to_track_quat('-Z', 'Y').to_euler()
    else:
        X = fw.cross(CAM_UP[0]).normalized(); Y = X.cross(fw).normalized(); rot = Matrix((X, Y, -fw)).transposed().to_euler()
    CAM.location = loc; CAM.rotation_euler = rot; cam_d.lens = lens
    CAM.keyframe_insert('location', frame=f); CAM.keyframe_insert('rotation_euler', frame=f); cam_d.keyframe_insert('lens', frame=f)
    fl_o.rotation_euler = CAM.rotation_euler; fl_d.energy = fill; fl_o.keyframe_insert('rotation_euler', frame=f); fl_d.keyframe_insert('energy', frame=f)


def cam_key_dir(f, loc, look, lens, fill, beam, ang_deg):
    fw = (Vector(look) - Vector(loc)).normalized(); Z = -fw; b = (beam - fw * beam.dot(fw)).normalized(); q = Z.cross(b); t = math.radians(ang_deg)
    X = b * math.cos(t) - q * math.sin(t); Y = b * math.sin(t) + q * math.cos(t)
    CAM.location = loc; CAM.rotation_euler = Matrix((X, Y, Z)).transposed().to_euler(); cam_d.lens = lens
    CAM.keyframe_insert('location', frame=f); CAM.keyframe_insert('rotation_euler', frame=f); cam_d.keyframe_insert('lens', frame=f)
    fl_o.rotation_euler = CAM.rotation_euler; fl_d.energy = fill; fl_o.keyframe_insert('rotation_euler', frame=f); fl_d.keyframe_insert('energy', frame=f)


def lerp(a, b, u): return a + (b - a) * u
def ease(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def ease_out(u): u = max(0.0, min(1.0, u)); return 1 - (1 - u) ** 3


M_DUST = bpy.data.materials.new('dust'); M_DUST.use_nodes = True
_dn = M_DUST.node_tree.nodes; _dl = M_DUST.node_tree.links
for _x in list(_dn): _dn.remove(_x)
_do = _dn.new('ShaderNodeOutputMaterial'); DUST_EM = _dn.new('ShaderNodeEmission'); DUST_EM.inputs['Color'].default_value = (1.0, 0.6, 0.34, 1)
_dtc = _dn.new('ShaderNodeTexCoord'); _dlen = _dn.new('ShaderNodeVectorMath'); _dlen.operation = 'LENGTH'; _dl.new(_dtc.outputs['Object'], _dlen.inputs[0])
_drad = _dn.new('ShaderNodeMapRange'); _drad.inputs['From Min'].default_value = 1.0; _drad.inputs['From Max'].default_value = 0.0; _dl.new(_dlen.outputs['Value'], _drad.inputs['Value'])
_dpw = _dn.new('ShaderNodeMath'); _dpw.operation = 'POWER'; _dpw.inputs[1].default_value = 1.6; _dl.new(_drad.outputs['Result'], _dpw.inputs[0])
_dnz = _dn.new('ShaderNodeTexNoise'); _dnz.inputs['Scale'].default_value = 2.6; _dnz.inputs['Detail'].default_value = 8.0; _dnz.inputs['Roughness'].default_value = 0.6
_dl.new(_dtc.outputs['Object'], _dnz.inputs['Vector'])
_dmr = _dn.new('ShaderNodeMapRange'); _dmr.inputs['From Min'].default_value = 0.4; _dmr.inputs['From Max'].default_value = 0.72; _dl.new(_dnz.outputs['Fac'], _dmr.inputs['Value'])
_dmu = _dn.new('ShaderNodeMath'); _dmu.operation = 'MULTIPLY'; _dl.new(_dpw.outputs[0], _dmu.inputs[0]); _dl.new(_dmr.outputs['Result'], _dmu.inputs[1])
_dk = _dn.new('ShaderNodeMath'); _dk.operation = 'MULTIPLY'; _dk.inputs[1].default_value = 0.0; DUST_K = _dk; _dl.new(_dmu.outputs[0], _dk.inputs[0])
_dl.new(_dk.outputs[0], DUST_EM.inputs['Strength']); _dl.new(DUST_EM.outputs[0], _do.inputs['Volume'])
bpy.ops.mesh.primitive_ico_sphere_add(radius=1.0, subdivisions=3); DUST = bpy.context.active_object; DUST.data.materials.append(M_DUST)
DUST.hide_render = True; bpy.ops.object.shade_smooth()
bpy.context.view_layer.update()
_rc = [o.matrix_world @ Vector(c) for o in RING_OBJS for c in o.bound_box]
RINGW = Vector([(min(v[i] for v in _rc) + max(v[i] for v in _rc)) / 2 for i in range(3)])   # the whole ring's box centre
print('RINGW', RINGW)
BEFORE = lambda name, ref: NAMES.index(name) < NAMES.index(ref)
_TURN = Matrix.Rotation(-math.radians(YAW), 3, 'Y')


def head_world(clipname, fi):
    for (pname, key, Fm, c) in pose(clipname, fi):
        if pname == 'HD':
            R_ = SR @ (_C @ (_TURN @ Fm)); return P0 + (SR @ (_C @ (_TURN @ c))) * AV_S, R_


def fist_world(clipname, fi):
    best = None
    for (pname, key, Fm, c) in pose(clipname, fi):
        if pname in ('LAR', 'LAL'):
            w_ = P0 + (SR @ (_C @ (_TURN @ c))) * AV_S
            if best is None or (w_ - P0).dot(U_) > (best - P0).dot(U_): best = w_
    return best


spin = 0.0; IMPACT_PT = {}
F_PO = SH['S3_arms'][0] - 12; N_PO = 22; LAG = 6; G2S = SH['S2_lean'][0] - 6                # the push-off starts 10 frames before the cut 2->3, done 14 frames in
S5A, S5B = SH['S5_raise']; N_IN = 10; S5DROP = float(os.environ.get('S5DROP', 6.0)); S5X = float(os.environ.get('S5X', -0.45)); S5ZR = float(os.environ.get('S5ZR', 10.0)); S5P = float(os.environ.get('S5P', 6.0)); S2DD = float(os.environ.get('S2DD', 75.0)); S2PAN = float(os.environ.get('S2PAN', 2.4)); S5L = float(os.environ.get('S5L', 28.0)); DUSTK = float(os.environ.get('DUSTK', 7.0)); OTSP = float(os.environ.get('OTSP', 14.0)); OTSY = float(os.environ.get('OTSY', 6.0)); OTS0 = SH['S8_after'][1] - 21                    # folded arms -> the raise over the first 10 frames of shot 5


LIMB = ('ForeArm', 'Hand')
_b1 = math.radians(float(os.environ.get('S1B', 38))); _d1 = -(F_ * math.cos(_b1) + L_ * math.sin(_b1)).normalized()
_C2 = P0 + _d1 * S2DD + U_ * (S2DD * 0.06); _dP = (P0 + U_ * 2.0 - _C2).normalized(); _dC = (PL - _C2).normalized()
_thL = math.asin(PR / (PL - _C2).length); _pp = (_dP - _dC * _dP.dot(_dC)).normalized(); _tt = _dC.cross(_pp).normalized()
_th = _thL + math.radians(float(os.environ.get('DAWNOUT', -0.08))); _ph = math.radians(float(os.environ.get('DAWNSIDE', 4.0)))
DAWN = (_dC * math.cos(_th) + (_pp * math.cos(_ph) + _tt * math.sin(_ph)) * math.sin(_th)).normalized()
print('DAWN dir', tuple(round(x, 3) for x in DAWN), 'limb %.2f deg, him %.2f deg' % (math.degrees(_thL), math.degrees(math.acos(max(-1, min(1, _dP.dot(_dC)))))))
DAWN_DOT.inputs[1].default_value = DAWN
def _dawn_at(off):
    th = _thL + math.radians(off); return (_dC * math.cos(th) + (_pp * math.cos(_ph) + _tt * math.sin(_ph)) * math.sin(th)).normalized()
_CL = P0 - F_ * 1.9 - L_ * 3.9 + U_ * 2.1; _dCL = (PL - _CL).normalized(); _thLL = math.asin(PR / (PL - _CL).length)
_dPL = (P0 + U_ * 2.2 - _CL).normalized(); _ppL = (_dPL - _dCL * _dPL.dot(_dCL)).normalized(); _ttL = _dCL.cross(_ppL).normalized()
def _lean_sun(off, side):
    th = _thLL + math.radians(off); ph = math.radians(side)
    return (_dCL * math.cos(th) + (_ppL * math.cos(ph) + _ttL * math.sin(ph)) * math.sin(th)).normalized()
LEAN_SUN = _lean_sun(float(os.environ.get('LEANOFF', 0.9)), float(os.environ.get('LEANSIDE', -14.0)))
LEANS = float(os.environ.get('LEANSUNS', 3.5))
DAWN0 = float(os.environ.get('DAWN0', -0.62)); DAWNEND = float(os.environ.get('DAWNOUT', -0.08))   # the sun's centre past the limb: hidden -> rising
M_SUN, SUN_EM = emit_mat('dawnsun', (1.0, 0.84, 0.66), 60.0)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=32, ring_count=16); SUNB = bpy.context.active_object; SUNB.data.materials.append(M_SUN)
SUNB.location = _C2 + DAWN * 30000.0; SUNB.scale = (30000.0 * math.tan(math.radians(0.42)),) * 3
M_SH = bpy.data.materials.new('dawnhalo'); M_SH.use_nodes = True; _hn = M_SH.node_tree.nodes; _hl = M_SH.node_tree.links
for _x in list(_hn): _hn.remove(_x)
_ho = _hn.new('ShaderNodeOutputMaterial'); _hm = _hn.new('ShaderNodeMixShader'); _ht = _hn.new('ShaderNodeBsdfTransparent'); SUNH_EM = _hn.new('ShaderNodeEmission')
SUNH_EM.inputs['Color'].default_value = (1.0, 0.74, 0.5, 1); SUNH_EM.inputs['Strength'].default_value = float(os.environ.get('DAWNHK', 0.45)); _lw = _hn.new('ShaderNodeLayerWeight'); _lw.inputs['Blend'].default_value = 0.5
_iv = _hn.new('ShaderNodeMath'); _iv.operation = 'SUBTRACT'; _iv.inputs[0].default_value = 1.0; _hl.new(_lw.outputs['Facing'], _iv.inputs[1])
_pw = _hn.new('ShaderNodeMath'); _pw.operation = 'POWER'; _pw.inputs[1].default_value = 8.0; _hl.new(_iv.outputs[0], _pw.inputs[0])
_hl.new(_pw.outputs[0], _hm.inputs['Fac']); _hl.new(_ht.outputs[0], _hm.inputs[1]); _hl.new(SUNH_EM.outputs[0], _hm.inputs[2]); _hl.new(_hm.outputs[0], _ho.inputs['Surface'])
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=48, ring_count=24); SUNH = bpy.context.active_object; SUNH.data.materials.append(M_SH); bpy.ops.object.shade_smooth()
SUNH.location = SUNB.location; SUNH.scale = (30000.0 * math.tan(math.radians(float(os.environ.get('DAWNHALO', 1.7)))),) * 3
dawn_d = bpy.data.lights.new('dawn', 'SUN'); dawn_d.energy = 0.0; dawn_d.color = (1.0, 0.78, 0.56); dawn_d.angle = math.radians(1.0)
dawn_o = bpy.data.objects.new('dawn', dawn_d); sc.collection.objects.link(dawn_o); DAWNL = (DAWN + U_ * float(os.environ.get('DAWNUP', 0.4))).normalized()      # the key comes from the dawn's side, lifted above the deck (a cheat: it skims the deck, rims him)
dawn_o.rotation_euler = (-DAWNL).to_track_quat('-Z', 'Y').to_euler()
for _o in (SUNB, SUNH): nofill.objects.link(_o)
noplanet = bpy.data.collections.new('noplanet'); noplanet.objects.link(planet)        # the lifted key never lights the planet's face ...
dawn_o.light_linking.receiver_collection = noplanet; noplanet.collection_objects[0].light_linking.link_state = 'EXCLUDE'
dawnp_d = bpy.data.lights.new('dawnp', 'SUN'); dawnp_d.energy = 0.0; dawnp_d.color = (1.0, 0.8, 0.6); dawnp_d.angle = math.radians(1.0)   # ... the true dawn does: a thin lit edge
dawnp_o = bpy.data.objects.new('dawnp', dawnp_d); sc.collection.objects.link(dawnp_o); dawnp_o.rotation_euler = (-DAWN).to_track_quat('-Z', 'Y').to_euler()
onlyplanet = bpy.data.collections.new('onlyplanet'); onlyplanet.objects.link(planet); dawnp_o.light_linking.receiver_collection = onlyplanet
onlyplanet.collection_objects[0].light_linking.link_state = 'INCLUDE'
for _co in nofill.collection_objects: _co.light_linking.link_state = 'EXCLUDE'
SUN_SC0 = (SUNB.scale.copy(), SUNH.scale.copy())
DAWNSHOTS = os.environ.get('DAWNSHOTS', 'S1_far,S2_roof').split(',')
RIMSHOTS = os.environ.get('RIMSHOTS', 'S2_lean,S3_arms,S5_raise').split(',')   # the sun is up now: a warm rim in the closer shots


def mixk(a, b, wb, wa):
    out = mixf(a, b, wb)
    for k in a['pos']:
        if k in b['pos'] and any(t in k for t in LIMB): out['pos'][k] = [a['pos'][k][i] * (1 - wa) + b['pos'][k][i] * wa for i in range(3)]
    return out


def _tb(P):
    up = _n(P['Neck'] - P['Spine1']); rt = P['RightArm'] - P['LeftArm']; rt = _n(rt - up * rt.dot(up)); return Matrix((rt, up, up.cross(rt))).transposed()


def _hp(fr):
    P = {k: Vector(v) for k, v in fr['pos'].items()}; B = _tb(P); hd = _n(P['HeadTop_End'] - P['Head'])
    hr = fr['rot'].get('Head'); hf = _n(Vector([hr[i][1] for i in range(3)])) if hr else B.col[2]; return P, B, hd, hf


def _fr2(a, b):
    a = _n(a); b = _n(b - a * b.dot(a)); return Matrix((a, b, a.cross(b))).transposed()


from mathutils import Quaternion
GLANCE = 'h_148_look_away'


G2CLIP = os.environ.get('G2CLIP', 'h_148_look_away'); G2MIR = os.environ.get('G2MIR', '1') == '1'
_MIR = Matrix.Diagonal((-1.0, 1.0, 1.0))


def add_glance(fr, k, amt, clipn=None, mirror=False):
    """the look-away clip's head turn (relative to its own torso) laid onto this frame's head: mocap motion, not a pose"""
    if amt <= 0.0: return fr
    cn = clipn or GLANCE
    _, B0, hd0, hf0 = _hp(fr_at(cn, 0, loop=False)); _, Bk, hdk, hfk = _hp(fr_at(cn, k, loop=False))
    Q = _fr2(Bk.transposed() @ hdk, Bk.transposed() @ hfk) @ _fr2(B0.transposed() @ hd0, B0.transposed() @ hf0).transposed()
    if mirror: Q = _MIR @ Q @ _MIR                         # the same turn, to the other shoulder
    Q = Quaternion((1, 0, 0, 0)).slerp(Q.to_quaternion(), amt).to_matrix()
    P, B, hd, hf = _hp(fr); nhd = B @ (Q @ (B.transposed() @ hd)); nhf = B @ (Q @ (B.transposed() @ hf))
    L_h = (P['HeadTop_End'] - P['Head']).length; out = {'pos': dict(fr['pos']), 'rot': dict(fr['rot'])}
    out['pos']['HeadTop_End'] = list(P['Head'] + nhd * L_h)
    hr = fr['rot'].get('Head') or [[0, 0, 0]] * 3; out['rot']['Head'] = [[hr[i][0], nhf[i], hr[i][2]] for i in range(3)]
    return out


def ppose(f):
    """the player's pose at frame f as a (clip, frame) pair: one continuous body, clips cross-faded, never popped"""
    ts = f * 30.0 / FPS
    rail = fr_at(CLIP_RAIL, ts); arms = fr_at(CLIP_ARMS, max(0.0, (f - F_PO) * 30.0 / FPS))
    wb = ease((f - F_PO) / N_PO); wa = ease((f - F_PO - LAG) / N_PO)
    if f < G2S: rail = add_glance(rail, min(0.9 * f, 70.0), 1.0)          # glance 1: in the wide
    elif f < S5A: rail = add_glance(rail, min(1.0 * (f - G2S), 70.0), 1.0 - wb, G2CLIP, G2MIR)   # glance 2: on the landed crane
    if f < F_PO: body = rail
    elif f < S5A: body = mixk(rail, arms, wb, wa)
    else:
        t5 = min(f, S5B) - S5A; k = 8 + t5 * 30.0 / FPS   # the clip's own raise (8 -> 23 at speed) ...
        if k > 23: k = 23 + (t5 - 12) * 8.0 / max(1, S5B - S5A - 12)   # ... then 23 -> 31 slowly: the held fist, alive
        body = mixf(arms, fr_at(CLIP_RAISE, k, loop=False), ease(t5 / N_IN))
    return as_clip(body), 0
FISTW = fist_world(*ppose(S5A + 22)); print('FISTW', FISTW)
for f in range(0, LAST + 1):
    sc.frame_set(f)
    name, u, ts = shot_at(f)
    # --- jaws (7 states), ring spin + dashes, core, engines
    if BEFORE(name, 'S6_charge'): js = 0
    elif name == 'S6_charge': js = min(6, 2 + int(ease(u / 0.45) * 4.999))   # jaws already parted at the cut: the glow carries over
    else: js = 6
    for k_, objs in JAWS.items():
        for o in objs: o.hide_render = (k_ != js); o.keyframe_insert('hide_render', frame=f)
    ua = min(1.0, u / 0.86)
    t5f = f - S5A; LOCK = 12
    if name == 'S5_raise': speed = 160.0 * ease((t5f - LOCK) / 10.0)
    elif BEFORE(name, 'S6_charge'): speed = 0.0
    elif name == 'S6_charge': speed = lerp(160.0, 900.0, ua * ua) if u <= 0.86 else 220.0
    else: speed = 600.0
    spin += speed / FPS
    for o in RING_OBJS: o.rotation_euler = (math.radians(spin), 0, 0); o.keyframe_insert('rotation_euler', frame=f)
    if name == 'S5_raise':                                 # the ring flashes as the fist locks, then settles into a glow
        if t5f < LOCK: hk, ck = 1.5, 6.0
        elif t5f < LOCK + 3: w_ = (t5f - LOCK + 1) / 3.0; hk, ck = lerp(1.5, 70.0, w_), lerp(6.0, 140.0, w_)
        else: d_ = min(1.0, (t5f - LOCK - 3) / 6.0); hk, ck = lerp(70.0, 26.0, d_), lerp(140.0, 40.0, d_)
    elif BEFORE(name, 'S6_charge'): hk, ck = 7.0, 14.0
    elif name == 'S6_charge':
        hk, ck = lerp(24.0, 44.0, ua * ua), lerp(38.0, 120.0, ua * ua)
        if u > 0.86: hk, ck = 6.0, 5.0                    # the hush: the core pulls in, the frame dims
    elif name == 'F1_fire': hk, ck = 40.0, 60.0
    else: hk, ck = 16.0, 22.0
    HALO_MR.inputs['To Max'].default_value = hk; HALO_MR.inputs['To Max'].keyframe_insert('default_value', frame=f)
    CORE_EM.inputs['Strength'].default_value = ck; CORE_EM.inputs['Strength'].keyframe_insert('default_value', frame=f)
    # --- the beam: out of the core at the fire, on into the planet (held through the landing), gone at the burst
    cl_, rc_ = core_local(JSTATES[js]); cw = SHIP_M @ cl_
    t9 = (f - SH['F2_boom'][0]) / FPS
    if name == 'F1_fire': IMPACT_PT[f] = ('fire', cw.copy())
    elif name == 'F2_boom': IMPACT_PT[f] = ('boom', PL.copy())
    full = (TGT - cw).length
    if BEFORE(name, 'F1_fire'): blen = 0.0
    elif name == 'F1_fire': blen = full * min(1.0, 0.12 + ease_out(u) * 0.88)
    elif name == 'S7_land': blen = full
    elif name == 'F2_boom' and t9 < 0.12: blen = full
    else: blen = 0.0
    br = rc_ * 0.85 * (5.0 if name == 'S7_land' else 1.0)   # seen from ~900 units the landing beam needs bulk
    if blen > 0.5:
        BEAM.matrix_world = Matrix.Translation(cw + DIR * blen / 2) @ DIR.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((br, br, blen, 1))
        SHEATH.matrix_world = Matrix.Translation(cw + DIR * blen / 2) @ DIR.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((br * 2.6, br * 2.6, blen, 1))
        BEAM.hide_render = SHEATH.hide_render = False
    else:
        BEAM.hide_render = SHEATH.hide_render = True; BEAM.location = SHEATH.location = (0, 0, -99999)
    for o in (BEAM, SHEATH):
        o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f); o.keyframe_insert('scale', frame=f)
    # --- the landing: a hit glow on the surface, the cracks spreading out from it, chunks lifting
    landing = name == 'S7_land' or (name == 'F1_fire' and u > 0.9)
    hs = (40.0 + 220.0 * u) if name == 'S7_land' else 30.0
    HIT.location = TGT; HIT.scale = (hs,) * 3; HIT.hide_render = not landing
    HIT.keyframe_insert('location', frame=f); HIT.keyframe_insert('scale', frame=f); HIT.keyframe_insert('hide_render', frame=f)
    burst = name in ('F2_boom', 'S8_after'); boom = burst and t9 >= 0.12
    grow = 0.0 if BEFORE(name, 'S7_land') else (u * 1.02 if name == 'S7_land' else 1.02)
    GROW.outputs[0].default_value = grow; GROW.outputs[0].keyframe_insert('default_value', frame=f)
    CNET.hide_render = boom or BEFORE(name, 'S7_land'); CNET.keyframe_insert('hide_render', frame=f)
    for (ch, p_, d_, bt, sp_) in LIFT:
        up = max(0.0, (grow - bt) * 8.0)
        ch.location = p_ + d_ * (up * sp_ * 0.6 * KS * 0.3); ch.hide_render = grow < bt or boom
        ch.keyframe_insert('location', frame=f); ch.keyframe_insert('hide_render', frame=f)
    planet.hide_render = boom; planet.keyframe_insert('hide_render', frame=f)
    rr = random.Random(7)
    for ch in CHUNKS:
        dirv = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1))).normalized(); s_ = rr.uniform(5, 18) * KS * (1.0 if rr.random() < 0.7 else 0.45)
        tt = max(0.0, t9 - 0.12); dist = (60 + 300 * (1 - math.exp(-2.2 * tt))) * KS
        ch.location = PL + dirv * dist; ch.scale = (s_, s_ * 0.8, s_ * 0.9); ch.hide_render = not boom
        ch.rotation_euler = (tt * dirv.x * 2, tt * dirv.y * 2, tt * dirv.z * 2)
        ch.keyframe_insert('location', frame=f); ch.keyframe_insert('scale', frame=f); ch.keyframe_insert('hide_render', frame=f); ch.keyframe_insert('rotation_euler', frame=f)
    FLASH.location = PL; FLASH.scale = [max(0.01, (70 + 340 * max(t9, 0)) * KS)] * 3; FLASH.hide_render = not (burst and t9 <= 0.25)
    FLASH_EM.inputs['Strength'].default_value = 24 * max(0.0, 1 - max(t9, 0) / 0.25)
    FLASH.keyframe_insert('location', frame=f); FLASH.keyframe_insert('scale', frame=f); FLASH.keyframe_insert('hide_render', frame=f)
    FLASH_EM.inputs['Strength'].keyframe_insert('default_value', frame=f)
    # --- the camera, per shot; moves run at steady speed through the cuts (carried, not reset)
    PP = ppose(f)
    CAM_UP[0] = U_ if (name in ('S1_far', 'S2_roof', 'S2_lean', 'S3_arms', 'S4_eyes', 'S5_raise') or f >= OTS0) else None   # the ship's frame around him
    if name == 'S1_far':          # the FAR shot first: the whole ship over the planet; a slow sideways drift, no zoom
        cam_key(f, Vector((-80.0, lerp(-56.0, -32.0, u), 130.0)), Vector((26, lerp(-12.0, 12.0, u), -34)), 24, 0.5)   # a slow truck: the ship slides across
    elif name == 'S2_roof':       # cut: far rail lean on the bridge roof, long lens, a sideways truck (no zoom)
        b1 = math.radians(float(os.environ.get('S1B', 38))); d1 = -(F_ * math.cos(b1) + L_ * math.sin(b1)).normalized(); pp_ = U_.cross(d1).normalized()
        dd = S2DD; c_ = P0 + d1 * dd + U_ * (dd * 0.06) + pp_ * lerp(-S2PAN, S2PAN, u)
        cam_key(f, c_, P0 + U_ * 0.6, 135, 0.0)
    elif name == 'S2_lean':       # cut: side-on, the slouch and the glance; the push-off starts here and is cut on
        _tr = F_ * lerp(-0.8, 0.8, u); cam_key(f, P0 - F_ * 1.9 - L_ * 3.9 + U_ * 2.1 + _tr, P0 + F_ * 3.0 + U_ * 0.5 + _tr, 24, 0.5)   # a slow truck along the rail
    elif name == 'S3_arms':       # in front: the push-off finishing, arms folding; a steady push in
        cam_key(f, W(8.85, lerp(-8.25, -7.85, u), 4.1), W(0, -0.6, 3.0), 35, 0.4)   # held (a slight sideways drift), no push
    elif name == 'S4_eyes':
        hp, HR = head_world(*PP); eye = hp + (HR @ Vector((0, 0.1, -0.575))) * AV_S; nrm = (HR @ Vector((0, 0, -1))).normalized()
        cam_key(f, eye + nrm * float(os.environ.get('S4D', 1.9)) * AV_S, eye, 50, 0.0)   # a straight cut to the eyes, held
    elif name == 'S5_raise':      # from behind: the silhouette against the ship and the planet, pushing in toward them
        c_ = W(-18.5, lerp(-3.3, -2.7, u), 5.4); cam_key(f, c_, c_ + (F_ * math.cos(math.radians(S5P)) - U_ * math.sin(math.radians(S5P))) * 40.0, S5L, 0.0)   # his back, the fist up, the ring flashing ahead of him
    elif name == 'S6_charge':     # into the cannon, never still
        dist = 40.0 if u < 0.5 else 23.0                  # a cut from the ring to the core halfway (no push); dead still in the hush
        rs = random.Random(f * 29); sh = Vector((rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-1, 1))) * (0.35 * ua * ua if u <= 0.86 else 0.0)
        c_ = SHIP_M @ (Vector((34.0, 0, ZC0)) + Vector((0.8, -0.55, 0.12)).normalized() * dist)
        cam_key(f, c_ + sh, SHIP_M @ Vector((33.0, 0, ZC0)), 28, 0.6)
    elif name == 'F1_fire':
        rs = random.Random(f * 13); sh = Vector((rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-1, 1))) * 1.2 * (1 - u)
        c_ = SHIP_M @ Vector((10.0, -95.0, 20.0)); cam_key(f, c_ + sh, (SHIP_M @ Vector((30, 0, 0))) + DIR * 60, 24, 0.6)
    elif name == 'S7_land':       # overhead of the landing: high over the hit, the beam coming down into it
        rs = random.Random(f * 31); sh = Vector((rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-1, 1))) * (14.0 * u * u)
        up_ = FACE; c_ = TGT + up_ * 850.0 - DIR * 350 + Vector((0, -260, 0)); cam_key_dir(f, c_ + sh, TGT, 26, 0.0, DIR, -20.0)
    else:
        ub = max(0.0, t9) / (DUR[NAMES.index('F2_boom')] + DUR[NAMES.index('S8_after')])
        rs = random.Random(f * 17); sh = Vector((rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-1, 1))) * (160.0 * max(0.0, 1 - t9 / 0.7))
        if f >= OTS0:                                      # over his shoulder: the winner against the glow
            c_ = W(-12.5, lerp(4.8, 4.2, (f - OTS0) / 21.0), 9.0); fw_ = (F_ * math.cos(math.radians(OTSY)) - L_ * math.sin(math.radians(OTSY))); lk = c_ + (fw_ * math.cos(math.radians(OTSP)) - U_ * math.sin(math.radians(OTSP))) * 40.0; cam_key(f, c_, lk, 24, 0.0)
        else: c_ = PL + Vector((-0.62, -0.62, 0.48)).normalized() * 9800 * lerp(1.0, 1.25, ease_out(ub)); cam_key(f, c_ + sh, PL, 24, 0.0)
    # --- the X-burst (faces the lens) and the shock ring
    xl = 0.0 if (not burst or t9 < 0.05) else min(1.0, ease_out((t9 - 0.05) / 0.3))
    TP = max(0.12, 1.0 - max(0.0, t9 - 0.55) / 0.75)
    to_cam = (CAM.location - PL).normalized(); side_ = to_cam.cross(Vector((0, 0, 1))).normalized(); upp = side_.cross(to_cam).normalized()
    for k, xo in enumerate(XS):
        ang = math.radians(35 if k == 0 else -35); dvec = (side_ * math.cos(ang) + upp * math.sin(ang)).normalized()
        xo.matrix_world = Matrix.Translation(PL + to_cam * 40 * KS) @ dvec.to_track_quat('X', 'Z').to_matrix().to_4x4() @ Matrix.Diagonal(((1 + 900 * xl) * KS, (16 * (1 - 0.5 * xl) + 1.5) * KS * TP, (16 * (1 - 0.5 * xl) + 1.5) * KS * TP, 1))
        xo.hide_render = xl <= 0.0 or (burst and t9 > 1.7)
        xo.keyframe_insert('location', frame=f); xo.keyframe_insert('rotation_euler', frame=f); xo.keyframe_insert('scale', frame=f); xo.keyframe_insert('hide_render', frame=f)
    X_EM.inputs['Strength'].default_value = (18 * max(0.05, 1 - max(0.0, t9 - 0.45) / 0.85)) if burst else 0.0
    X_EM.inputs['Strength'].keyframe_insert('default_value', frame=f)
    rr_ = max(0.0, t9 - 0.05) / 1.8
    SHOCK.matrix_world = Matrix.Translation(PL) @ to_cam.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Scale((60 + 200 * ease_out(min(rr_, 1.0))) * KS, 4)
    dg = 0.0 if not boom else min(1.0, (t9 - 0.12) / 0.35) * max(0.4, 1.0 - max(0.0, t9 - 0.7) / 1.4)
    DUST.location = PL; DUST.scale = [PR * lerp(0.55, 0.95, ease_out(min(1.0, max(0.0, t9 - 0.12) / 1.9)))] * 3; DUST.rotation_euler = (0.0, t9 * 0.15, t9 * 0.1); DUST.keyframe_insert('rotation_euler', frame=f); DUST.hide_render = dg <= 0.0
    DUST_K.inputs[1].default_value = DUSTK * dg / max(1.0, DUST.scale[0]); DUST_K.inputs[1].keyframe_insert('default_value', frame=f)   # volume emission: per unit length
    DUST.keyframe_insert('location', frame=f); DUST.keyframe_insert('scale', frame=f); DUST.keyframe_insert('hide_render', frame=f)
    SHOCK.hide_render = not (burst and t9 > 0.05); RING_EM.inputs['Strength'].default_value = 8 * max(0.12, 1 - rr_)
    SHOCK.keyframe_insert('location', frame=f); SHOCK.keyframe_insert('rotation_euler', frame=f); SHOCK.keyframe_insert('scale', frame=f); SHOCK.keyframe_insert('hide_render', frame=f)
    RING_EM.inputs['Strength'].keyframe_insert('default_value', frame=f)
    pl_d.energy = 18.0 if name == 'S4_eyes' else 60.0; pl_d.keyframe_insert('energy', frame=f)
    pl_o.location = W(2.5, lerp(4.5, -2.5, u), 7.5) if name == 'S4_eyes' else W(2.5, 1.5, 9.0); pl_o.keyframe_insert('location', frame=f)
    if name in ('S2_roof', 'S2_lean'): rim_d.energy, rim_d.color = 160.0, (0.62, 0.72, 1.0)
    elif name == 'S5_raise':                             # the ring ahead of him flashes on the lock: a warm edge on him from the front
        rim_d.color = (1.0, 0.72, 0.38); rim_d.energy = 0.0 if t5f < LOCK else (lerp(900.0, 260.0, min(1.0, (t5f - LOCK) / 8.0)))
    elif f >= OTS0: rim_d.energy, rim_d.color = 420.0, (1.0, 0.66, 0.4)   # the glow edges the winner
    else: rim_d.energy = 0.0
    rim_d.keyframe_insert('energy', frame=f); rim_d.keyframe_insert('color', frame=f)
    pl_d.energy = 0.0 if (f >= OTS0 or name == 'S5_raise') else pl_d.energy; pl_d.keyframe_insert('energy', frame=f)
    dawn_on = name in DAWNSHOTS; rim_on = name in RIMSHOTS; sun_up = dawn_on or rim_on
    for sd_, en_ in SUNS: sd_.energy = en_ * (0.3 if f >= OTS0 else (float(os.environ.get('DAWNSUNK', 0.3)) if dawn_on else (float(os.environ.get('RIMSUNK', 0.75)) if rim_on else 1.0))); sd_.keyframe_insert('energy', frame=f)
    dawn_d.energy = float(os.environ.get('DAWNK', 0.45)) if dawn_on else (float(os.environ.get('RIMK', 1.6)) if rim_on else 0.0); dawn_d.keyframe_insert('energy', frame=f)
    dawnp_d.energy = float(os.environ.get('DAWNPK', 9.0)) if sun_up else 0.0; dawnp_d.keyframe_insert('energy', frame=f)
    _off = DAWN0 if name == 'S1_far' else (lerp(DAWN0, DAWNEND, ease(u)) if name == 'S2_roof' else DAWNEND)
    for _k, _o in enumerate((SUNB, SUNH)):
        _o.hide_render = not sun_up; _o.keyframe_insert('hide_render', frame=f)
        _o.location = (_CL + LEAN_SUN * 30000.0) if name == 'S2_lean' else (_C2 + _dawn_at(_off) * 30000.0); _o.keyframe_insert('location', frame=f)
        _o.scale = SUN_SC0[_k] * (LEANS if name == 'S2_lean' else 1.0); _o.keyframe_insert('scale', frame=f)
    _dl = (LEAN_SUN + U_ * float(os.environ.get('DAWNUP', 0.4))).normalized() if name == 'S2_lean' else DAWNL
    dawn_o.rotation_euler = (-_dl).to_track_quat('-Z', 'Y').to_euler(); dawn_o.keyframe_insert('rotation_euler', frame=f)
    if name == 'S2_lean': dawn_d.energy = float(os.environ.get('LEANRIMK', 3.0)); dawn_d.keyframe_insert('energy', frame=f)
    CITYK.outputs[0].default_value = float(os.environ.get('CITYK', 4.0)) * (1.0 if sun_up else 0.5); CITYK.outputs[0].keyframe_insert('default_value', frame=f)
    # --- the player: one continuous body (rail lean -> push-off -> folded arms -> the raise, held); hidden after shot 5
    PLAYER.key(f, PP[0], PP[1], P0, YAW, visible=name in ('S1_far', 'S2_roof', 'S2_lean', 'S3_arms', 'S4_eyes', 'S5_raise') or f >= OTS0)

# cuts: hold each camera key (constant interpolation)
for ob in (CAM, cam_d, fl_o, fl_d):
    ad = ob.animation_data
    if ad and ad.action:
        try: fcs = ad.action.fcurves
        except AttributeError: fcs = [fc for layer in ad.action.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]
        for fc in fcs:
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('SAMPLES', 10)); sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.volume_bounces = 0; sc.cycles.transparent_max_bounces = 6
sc.cycles.volume_step_rate = 4.0
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, SCALE
sc.render.fps = FPS; sc.render.image_settings.file_format = 'PNG'
sc.frame_start = max(0, F0); sc.frame_end = min(LAST, F1)
sc.render.filepath = os.path.join(OUTF, 'f_')
json.dump({'shots': SHOTS, 'fps': FPS, 'names': NAMES, 'dur': DUR}, open(os.path.join(OUTF, 'shots.json'), 'w'))
from bpy_extras.object_utils import world_to_camera_view
imp = {}
for f_, (kind, pt) in sorted(IMPACT_PT.items()):
    sc.frame_set(f_); v_ = world_to_camera_view(sc, CAM, pt); imp[str(f_)] = [kind, v_.x, 1.0 - v_.y]
json.dump(imp, open(os.path.join(OUTF, 'impact.json'), 'w'))
if MIDS and os.environ.get('FRAMES'):
    for fm in [int(x) for x in os.environ['FRAMES'].split(',')]:
        sc.frame_set(fm); sc.render.filepath = os.path.join(OUTF, 'mid_f%04d.png' % fm); bpy.ops.render.render(write_still=True); print('MID', fm)
elif MIDS:
    only = os.environ.get('ONLY', '')
    for (n, a, b) in SHOTS:
        if (only and n not in only.split(',')) or n.startswith('K'): continue
        fm = a + (b - a) * 2 // 3; sc.frame_set(fm); sc.render.filepath = os.path.join(OUTF, 'mid_%s.png' % n)
        bpy.ops.render.render(write_still=True); print('MID', n, fm)
else:
    KSET = {f_ for (n, a, b) in SHOTS if n.startswith('K') for f_ in range(a, b + 1)}
    for f_ in range(sc.frame_start, sc.frame_end + 1):
        if f_ in KSET: continue
        sc.frame_set(f_); sc.render.filepath = os.path.join(OUTF, 'f_%04d.png' % f_); bpy.ops.render.render(write_still=True)
print('ANIMATIC DONE', sc.frame_start, sc.frame_end)
