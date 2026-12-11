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
planet.data.materials.clear(); planet.data.materials.append(pm2)


def ray_sphere(o, d, c, r):
    oc = o - c; b = oc.dot(d); cc = oc.dot(oc) - r * r; disc = b * b - cc
    return None if disc < 0 else -b - math.sqrt(disc)


CORE_FIRE_W = SHIP_M @ core_local(30)[0]
TGT = CORE_FIRE_W + DIR * ray_sphere(CORE_FIRE_W, DIR, PL, PR)
print('TGT', TGT, 'beam', (TGT - CORE_FIRE_W).length)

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
P0 = Vector((-50.0, -75.0, 12.0)); THETA = 42.0      # the player's spot and facing (toward the ship's bow)
F_ = Vector((math.cos(math.radians(THETA)), math.sin(math.radians(THETA)), 0)); U_ = Vector((0, 0, 1)); L_ = U_.cross(F_)
YAW = math.degrees(math.atan2(-F_.x, -F_.y))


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
            _fs.append(((_C @ (_T0 @ c))).dot(F_))
            _us += [((_C @ (_T0 @ (Fm @ v.co + c)))).dot(U_) for v in PARTS[key].vertices]
RF = sum(_fs) / len(_fs); RU = min(_us) - 0.17
print('RAIL at f %.2f u %.2f (avatar units)' % (RF, RU))

# the catwalk: a station arm, deck + front rail + back rail, practical lamps, a pylon down into the dark
M_CAT = bpy.data.materials.new('catdeck'); N, L = nodes(M_CAT); pc = N['Principled BSDF']
pc.inputs['Base Color'].default_value = (0.05, 0.045, 0.07, 1); pc.inputs['Metallic'].default_value = 0.7; pc.inputs['Roughness'].default_value = 0.45
M_RAIL = bpy.data.materials.new('rail'); N, L = nodes(M_RAIL); pr_ = N['Principled BSDF']
pr_.inputs['Base Color'].default_value = (0.32, 0.3, 0.36, 1); pr_.inputs['Metallic'].default_value = 1.0; pr_.inputs['Roughness'].default_value = 0.3
M_LAMP = mat_emit('lamp', (1.0, 0.78, 0.5), 9.0)
RotZ = Matrix.Rotation(math.radians(THETA), 4, 'Z')


def wbox(c, size, mat, rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0); o = bpy.context.active_object
    o.matrix_world = Matrix.Translation(W(*c)) @ RotZ @ (rot or Matrix.Identity(4)) @ Matrix.Diagonal((size[0] * AV_S, size[1] * AV_S, size[2] * AV_S, 1))
    o.data.materials.append(mat); bv = o.modifiers.new('b', 'BEVEL'); bv.width = 0.03; bv.segments = 2; return o


def wcyl(c, r, h, mat, axis='Z'):
    bpy.ops.mesh.primitive_cylinder_add(radius=1.0, depth=1.0, vertices=16); o = bpy.context.active_object
    R_ = {'Z': Matrix.Identity(4), 'Y': Matrix.Rotation(math.radians(90), 4, 'X'), 'X': Matrix.Rotation(math.radians(90), 4, 'Y')}[axis]
    o.matrix_world = Matrix.Translation(W(*c)) @ RotZ @ R_ @ Matrix.Diagonal((r * AV_S, r * AV_S, h * AV_S, 1))
    o.data.materials.append(mat); return o


SPAN = 90.0
wbox(((RF - 4.0) / 2, 0, -0.3), (RF + 4.6, SPAN, 0.6), M_CAT)          # deck
for x_ in (-3.9, RF - 0.35): wbox((x_, 0, -1.4), (0.8, SPAN, 1.6), M_CAT)  # stringers
for y_ in range(-44, 45, 4):
    wcyl((RF, y_, RU / 2), 0.13, RU, M_RAIL)
    if (y_ + 6) % 12 == 0: wbox((RF + 0.05, y_, RU - 0.32), (0.3, 0.9, 0.18), M_LAMP)
for z_ in (RU, RU * 0.56):
    wcyl((RF, 0, z_), 0.15 if z_ == RU else 0.09, SPAN, M_RAIL, 'Y')
for y_ in range(-40, 41, 16): wbox((-1.5, y_, -3.2), (0.7, 0.7, 4.0), M_CAT, Matrix.Rotation(math.radians(35), 4, 'Y'))
wcyl((-1.5, -40, -120), 3.4, 240, M_CAT)                                # the pylon down into the dark
for k in range(10): wbox((0.5, -40, -6 - 22 * k), (2.0, 0.5, 0.5), M_LAMP)
# a warm practical over the player (keeps the face and the arms readable close up)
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
NAMES = ['S1_wide', 'S2_overhead', 'S3_arms', 'S4_eyes', 'S5_raise', 'S6_charge', 'F1_fire', 'S7_land', 'F2_boom', 'S8_after']
DUR = [2.0, 2.2, 1.0, 0.45, 1.25, 1.5, 0.5, 1.3, 0.5, 1.1]
SHOTS = []; f0 = 0
for n_, d_ in zip(NAMES, DUR):
    nf = int(round(d_ * FPS)); SHOTS.append((n_, f0, f0 + nf - 1)); f0 += nf
LAST = SHOTS[-1][2]; SH = {n: (a, b) for (n, a, b) in SHOTS}


def shot_at(f):
    for (n, a, b) in SHOTS:
        if a <= f <= b: return n, (f - a) / max(1, b - a), (f - a) / FPS
    return SHOTS[-1][0], 1.0, 0.0


def cam_key(f, loc, look, lens, fill=0.6):
    CAM.location = loc; CAM.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam_d.lens = lens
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


bpy.context.view_layer.update()
RINGW = sum(((o.matrix_world @ (sum((Vector(c) for c in o.bound_box), Vector()) / 8.0)) for o in RING_OBJS), Vector()) / len(RING_OBJS)
print('RINGW', RINGW)
BEFORE = lambda name, ref: NAMES.index(name) < NAMES.index(ref)
_TURN = Matrix.Rotation(-math.radians(YAW), 3, 'Y')


def head_world(clipname, fi):
    for (pname, key, Fm, c) in pose(clipname, fi):
        if pname == 'HD':
            R_ = _C @ (_TURN @ Fm); return P0 + (_C @ (_TURN @ c)) * AV_S, R_


spin = 0.0; IMPACT_PT = {}
F_PO = SH['S3_arms'][0] - 9; N_PO = 24; LAG = 6                # the push-off starts 10 frames before the cut 2->3, done 14 frames in
S5A, S5B = SH['S5_raise']; N_IN = 10                    # folded arms -> the raise over the first 10 frames of shot 5


LIMB = ('ForeArm', 'Hand')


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


def add_glance(fr, k, amt):
    """the look-away clip's head turn (relative to its own torso) laid onto this frame's head: mocap motion, not a pose"""
    if amt <= 0.0: return fr
    _, B0, hd0, hf0 = _hp(fr_at(GLANCE, 0, loop=False)); _, Bk, hdk, hfk = _hp(fr_at(GLANCE, k, loop=False))
    Q = _fr2(Bk.transposed() @ hdk, Bk.transposed() @ hfk) @ _fr2(B0.transposed() @ hd0, B0.transposed() @ hf0).transposed()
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
    gk = 0.9 * (f if f < 62 else f - 62)                   # two lazy glances: one in shot 1, one while the crane lands
    wb = ease((f - F_PO) / N_PO); wa = ease((f - F_PO - LAG) / N_PO)
    if f < S5A: rail = add_glance(rail, min(gk, 70.0), 1.0 - wb)
    if f < F_PO: body = rail
    elif f < S5A: body = mixk(rail, arms, wb, wa)
    else:
        t5 = f - S5A; k = 8 + t5 * 30.0 / FPS            # the clip's own raise (8 -> 23 at speed) ...
        if k > 23: k = 23 + (t5 - 12) * 8.0 / max(1, S5B - S5A - 12)   # ... then 23 -> 31 slowly: the held fist, alive
        body = mixf(arms, fr_at(CLIP_RAISE, k, loop=False), ease(t5 / N_IN))
    return as_clip(body), 0
for f in range(0, LAST + 1):
    sc.frame_set(f)
    name, u, ts = shot_at(f)
    # --- jaws (7 states), ring spin + dashes, core, engines
    if BEFORE(name, 'S6_charge'): js = 0
    elif name == 'S6_charge': js = min(6, int(ease(u / 0.5) * 6.999))
    else: js = 6
    for k_, objs in JAWS.items():
        for o in objs: o.hide_render = (k_ != js); o.keyframe_insert('hide_render', frame=f)
    ua = min(1.0, u / 0.86)
    if name == 'S5_raise': speed = 160.0 * ease((u - 0.5) / 0.5)
    elif BEFORE(name, 'S6_charge'): speed = 0.0
    elif name == 'S6_charge': speed = lerp(160.0, 900.0, ua * ua) if u <= 0.86 else 220.0
    else: speed = 600.0
    spin += speed / FPS
    for o in RING_OBJS: o.rotation_euler = (math.radians(spin), 0, 0); o.keyframe_insert('rotation_euler', frame=f)
    if name == 'S5_raise': ig = ease((u - 0.5) / 0.5); hk, ck = lerp(7.0, 22.0, ig), lerp(14.0, 34.0, ig)   # the ring lights as the fist locks
    elif BEFORE(name, 'S6_charge'): hk, ck = 7.0, 14.0
    elif name == 'S6_charge':
        hk, ck = lerp(22.0, 44.0, ua * ua), lerp(34.0, 120.0, ua * ua)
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
    if name == 'S1_wide':      # super far, long lens: the player leaning on the rail, near profile, a slow truck
        b1 = math.radians(float(os.environ.get('S1B', 38))); d1 = -(F_ * math.cos(b1) + L_ * math.sin(b1)).normalized(); pp_ = U_.cross(d1).normalized()
        dd = lerp(150.0, 36.0, u); c_ = P0 + d1 * dd + U_ * (dd * 0.06) + pp_ * lerp(-3.0, 1.5, u)   # long lens, the ship's hull behind him; steady creep
        cam_key(f, c_, P0 + U_ * 0.6, 135, 0.0)
    elif name == 'S2_overhead':   # over the ship, the planet below, craning down onto the player at the rail
        ue = ease_out(min(1.0, u / 0.6)); E_ = P0 - F_ * lerp(4.6, 3.9, max(0.0, (u - 0.6) / 0.4)) + U_ * 3.3 + L_ * 1.2   # moving from frame 1, lands on the lean by 60%
        c_ = Vector((-80, -44, 130)).lerp(E_, ue) + U_ * (14.0 * math.sin(math.pi * ue))
        cam_key(f, c_, Vector((26, 0, -34)).lerp(E_ + (F_ * math.cos(math.radians(25)) - U_ * math.sin(math.radians(25))) * 50.0, ue), 24, 0.5)
    elif name == 'S3_arms':       # in front: the push-off finishing, arms folding; a steady push in
        cam_key(f, W(lerp(9.5, 8.2, u), lerp(-8.5, -7.6, u), lerp(4.3, 3.9, u)), W(0, -0.6, 3.0), 35, 0.4)
    elif name == 'S4_eyes':
        hp, HR = head_world(*PP); eye = hp + (HR @ Vector((0, 0.1, -0.575))) * AV_S; nrm = (HR @ Vector((0, 0, -1))).normalized()
        cam_key(f, eye + nrm * lerp(1.5, 1.28, u) * AV_S, eye, 30 if f - SH['S4_eyes'][0] < 2 else 50, 0.0)   # a 2-frame snap zoom
    elif name == 'S5_raise':      # from behind: the silhouette against the ship and the planet, pushing in toward them
        cam_key(f, W(lerp(-25.0, -21.5, u), -1.0, 7.5), RINGW, 50, 0.0)   # longer lens: the ring reads as a halo behind his shoulders and fist
    elif name == 'S6_charge':     # into the cannon, never still
        dist = lerp(40.0, 21.0, ua * ua)                  # accelerating in; dead still in the hush
        rs = random.Random(f * 29); sh = Vector((rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-1, 1))) * (0.35 * ua * ua if u <= 0.86 else 0.0)
        c_ = SHIP_M @ (Vector((34.0, 0, ZC0)) + Vector((0.8, -0.55, 0.12)).normalized() * dist)
        cam_key(f, c_ + sh, SHIP_M @ Vector((33.0, 0, ZC0)), 28, 0.6)
    elif name == 'F1_fire':
        rs = random.Random(f * 13); sh = Vector((rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-1, 1))) * 1.2 * (1 - u)
        c_ = SHIP_M @ Vector((10.0, -95.0, 20.0)); cam_key(f, c_ + sh, (SHIP_M @ Vector((30, 0, 0))) + DIR * 60, 24, 0.6)
    elif name == 'S7_land':       # overhead of the landing: high over the hit, the beam coming down into it
        rs = random.Random(f * 31); sh = Vector((rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-1, 1))) * (14.0 * u * u)
        up_ = FACE; c_ = TGT + up_ * lerp(900, 800, ease(u)) - DIR * 350 + Vector((0, -260, 0)); cam_key_dir(f, c_ + sh, TGT, 26, 0.0, DIR, -20.0)
    else:
        ub = max(0.0, t9) / (DUR[NAMES.index('F2_boom')] + DUR[NAMES.index('S8_after')])
        rs = random.Random(f * 17); sh = Vector((rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-1, 1))) * (160.0 * max(0.0, 1 - t9 / 0.7))
        c_ = PL + Vector((-0.62, -0.62, 0.48)).normalized() * 9800 * lerp(1.0, 1.25, ease_out(ub)); cam_key(f, c_ + sh, PL, 24, 0.0)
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
    rr_ = max(0.0, t9 - 0.05) / 1.4
    SHOCK.matrix_world = Matrix.Translation(PL) @ to_cam.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Scale((130 + 560 * ease_out(min(rr_, 1.0))) * KS, 4)
    SHOCK.hide_render = not (burst and t9 > 0.05); RING_EM.inputs['Strength'].default_value = 8 * max(0.0, 1 - rr_)
    SHOCK.keyframe_insert('location', frame=f); SHOCK.keyframe_insert('rotation_euler', frame=f); SHOCK.keyframe_insert('scale', frame=f); SHOCK.keyframe_insert('hide_render', frame=f)
    RING_EM.inputs['Strength'].keyframe_insert('default_value', frame=f)
    pl_d.energy = 18.0 if name == 'S4_eyes' else 60.0; pl_d.keyframe_insert('energy', frame=f)
    pl_o.location = W(2.5, lerp(4.5, -2.5, u), 7.5) if name == 'S4_eyes' else W(2.5, 1.5, 9.0); pl_o.keyframe_insert('location', frame=f)
    rim_d.energy = 160.0 if name in ('S1_wide', 'S2_overhead') else 0.0; rim_d.keyframe_insert('energy', frame=f)
    # --- the player: one continuous body (rail lean -> push-off -> folded arms -> the raise, held); hidden after shot 5
    PLAYER.key(f, PP[0], PP[1], P0, YAW, visible=name in ('S1_wide', 'S2_overhead', 'S3_arms', 'S4_eyes', 'S5_raise'))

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
        if only and n not in only.split(','): continue
        fm = a + (b - a) * 2 // 3; sc.frame_set(fm); sc.render.filepath = os.path.join(OUTF, 'mid_%s.png' % n)
        bpy.ops.render.render(write_still=True); print('MID', n, fm)
else:
    bpy.ops.render.render(animation=True)
print('ANIMATIC DONE', sc.frame_start, sc.frame_end)
