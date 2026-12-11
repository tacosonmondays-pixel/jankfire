# Deep Space finisher v10 (11 Dec): the enemy at home on the planet. Owner, on v9: "a clip of the enemy cooking in their home
# and they turn to look towards a window and a cool shot ... like to their side as their cooking then a semi close shot of them
# turning to look towards a window and the camera follows their turn maybe towards the window and then a close up of their face
# and the cut/ transition into the close up of the player".
#   K1_cook  front-right over the counter (the frames are MIRRORED in post by flipshot.py, so the cook faces screen-left like
#            K2 opens): stirring, face in profile, steam, the burner; in the last 7 frames the ring's gold floods in through
#            the window onto their head and the wall: the reason they turn
#   K2_turn  semi close: they turn over the right shoulder to the window; the camera orbits with the turn (no zoom), the gold
#            ring over the town in the window
#   K3_face  their eyes framed exactly where S4 puts the player's (both 1.9 face-units off at 50 mm), side-lit gold from the
#            window side; barclose.py closes black bars over its last 6 frames into S4's eye band (a match cut)
# Renders only these frames into the animatic's frames folder, numbered like the rest (reads its shots.json: run the main
# script, or write shots.json, first). Mocap only, cross-faded, never hand-posed: Quaternius UAL1 Interact (CC0), its low part
# (hand at the pot) played forward and back = the stir; Mixamo Look Over Shoulder (vault) = the turn. UAL2 Consume (the taste)
# is wired but off (KTASTE): its arm hid the face from every angle that showed the pot. The spoon follows the mocap hand.
#   blender -b --factory-startup -P deepspace_kitchen.py -- <frames dir> [mids]   (env SAMPLES; FRAMES=a,b,c with mids)
import bpy, bmesh, os, sys, math, json, random
from mathutils import Vector, Matrix, Quaternion
_here = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[sys.argv.index('--') + 1:]
OUTF = ARGS[0]; MIDS = len(ARGS) > 1 and ARGS[1] == 'mids'
J = json.load(open(os.path.join(OUTF, 'shots.json'))); FPS = J['fps']; SH = {n: (a, b) for (n, a, b) in J['shots']}
K1A, K1B = SH['K1_cook']; K2A, K2B = SH['K2_turn']; K3A, K3B = SH['K3_face']
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene
MOCAP = os.path.join(os.path.dirname(_here), 'thumb', 'mocap')
exec(open(os.path.join(_here, 'avatar_kit.py'), encoding='utf-8').read())
ENV = lambda k, d: float(os.environ.get(k, d))


def lerp(a, b, u): return a + (b - a) * u
def ease(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)


# ---------------------------------------------------------------- clips (all turned to face the same way, cross-faded)
COOK, TASTE, TURN = 'q1_Interact', 'q2_Consume', 'h_12_victory_look_over_shoulder'


def reface(name, yaw_to=180.0):
    fr = clip(name); P = {k: Vector(v) for k, v in fr[0]['pos'].items()}
    up = _n(P['Neck'] - P['Spine1']); rt = P['RightArm'] - P['LeftArm']; rt = _n(rt - up * rt.dot(up)); fw = up.cross(rt)
    R = Matrix.Rotation(math.radians(yaw_to - math.degrees(math.atan2(fw.x, fw.z))), 3, 'Y')
    for f_ in fr:
        f_['pos'] = {k: list(R @ Vector(v)) for k, v in f_['pos'].items()}
        f_['rot'] = {k: [list(r) for r in (R @ Matrix(m))] for k, m in f_['rot'].items()}


for c_ in (COOK, TASTE, TURN): reface(c_)


def mixf(a, b, w):
    out = {'pos': {}, 'rot': {}}
    for k in a['pos']:
        if k in b['pos']: out['pos'][k] = [a['pos'][k][i] * (1 - w) + b['pos'][k][i] * w for i in range(3)]
    for k in set(a['rot']) | set(b['rot']):
        if k in a['rot'] and k in b['rot']: out['rot'][k] = [[a['rot'][k][i][j] * (1 - w) + b['rot'][k][i][j] * w for j in range(3)] for i in range(3)]
        else: out['rot'][k] = (a['rot'] if k in a['rot'] else b['rot'])[k]
    return out


def fr_at(c, k, loop=False):
    fr = clip(c); n = len(fr) - 1
    k = (k % n) if loop else max(0.0, min(float(n), k))
    i0 = int(math.floor(k)); i1 = min(i0 + 1, n); return mixf(fr[i0], fr[i1], k - i0)


_BN = [0]


def as_clip(frame):
    _BN[0] += 1; nm = '__k%d' % _BN[0]; CL[nm] = [frame]; return nm


T_TASTE = K1A + int(round(ENV('KTASTE', 99.0) * FPS))   # (the taste is off: from any angle that shows the pot its arm hides the face); N_X = 9      # stir -> taste
T_TURN = K2A - int(ENV('KLEAD', -6)); N_T = 7                        # the turn starts just before the cut 1|2 (cut on action)
TS2, TS3 = ENV('KTS2', 0.36), ENV('KTS3', 0.4)                     # the look's clip speed in K2, then the held look in K3


def turn_k(f):
    """the look clip's time at frame f: on at TS2 through K2, slower in K3 (the held stare, still alive)"""
    d = f - T_TURN
    if f <= K3A: return d * 30.0 / FPS * TS2
    return (K3A - T_TURN) * 30.0 / FPS * TS2 + (f - K3A) * 30.0 / FPS * TS3


def epose(f):
    t = (f - K1A) / FPS
    if ENV('KSTIR', 1.0) > 0:      # the stir: the reach clip's low part (hand at the pot) played forward and back, no lift to the face
        body = fr_at(COOK, ENV('KST0', 22.0) - ENV('KSTA', 8.0) * math.cos(2 * math.pi * t / ENV('KSTP', 0.9)))
    else:
        body = fr_at(COOK, 6 + t * 30.0 * 0.9)
    if f >= T_TASTE: body = mixf(body, fr_at(TASTE, 4 + (f - T_TASTE) * 30.0 / FPS * 0.85), ease((f - T_TASTE) / N_X))
    if f >= T_TURN: body = mixf(body, fr_at(TURN, turn_k(f)), ease((f - T_TURN) / N_T))
    return as_clip(body)


# ---------------------------------------------------------------- the enemy
EYAW = 180.0                                 # faces +Y (the stove)
_pe = M_EYE.node_tree.nodes['Principled BSDF']; _pe.inputs['Base Color'].default_value = (0.006, 0.006, 0.014, 1); _pe.inputs['Roughness'].default_value = 0.6; _pe.inputs['Specular IOR Level'].default_value = 0.15   # dark like the player's, matte (the window would mirror white)
ENEMY = Avatar('enemy', {'skin': (0.78, 0.6, 0.44), 'shirt': (0.2, 0.25, 0.29), 'pants': (0.1, 0.1, 0.12)}, face=True)
_TE = Matrix.Rotation(-math.radians(EYAW), 3, 'Y')


def parts_world(cn, at=Vector((0, 0, 0))):
    return {pname: (_C @ (_TE @ F), at + _C @ (_TE @ c)) for (pname, key, F, c) in pose(cn, 0)}


def hand_of(pw, side='L'):
    R, c = pw['LA' + side]; return c + R @ Vector((0, -0.62, 0)), (R @ Vector((0, -1, 0))).normalized()


# where the stirring hand goes: the pot sits under it (props placed from the mocap, never the mocap bent to the props)
_hs = [hand_of(parts_world(as_clip(fr_at(COOK, k))))[0] for k in range(14, 32, 2)]
HAND = Vector([sum(h[i] for h in _hs) / len(_hs) for i in range(3)])
_ref = parts_world(as_clip(fr_at(COOK, 0)))
FWD = -(_ref['UT'][0] @ Vector((0, 0, 1))).normalized()
print('enemy forward', tuple(round(x, 2) for x in FWD), 'stir hand', tuple(round(x, 2) for x in HAND))
WT = max(2.5, min(3.0, HAND.z - 1.55))       # worktop height
PH = max(0.7, HAND.z - 0.5 - WT)             # pot height: the rim half a unit under the fist
POT = Vector((HAND.x, HAND.y + 0.12, WT))
CF = POT.y - 0.95                            # counter front
YB = CF + 2.7                                # back wall
XL, XR, YF, ZC = -10.5, 5.0, -6.5, 9.6        # room: left / right wall, wall behind the enemy, ceiling
print('worktop %.2f pot h %.2f counter front %.2f' % (WT, PH, CF))


# ---------------------------------------------------------------- materials
def mat(name, col, rough=0.6, metal=0.0, emit=None, ek=0.0):
    return mat_simple(name, col, rough, metal, emit, ek)


def mat_brick(name, c1, c2, mortar, scale, bw, rh, msize, rough, axes='xy', offset=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; p = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); cx = N.new('ShaderNodeCombineXYZ'); L.new(tc.outputs['Object'], sx.inputs[0])
    L.new(sx.outputs[axes[0].upper()], cx.inputs[0]); L.new(sx.outputs[axes[1].upper()], cx.inputs[1])
    br = N.new('ShaderNodeTexBrick'); br.offset = offset
    br.inputs['Color1'].default_value = c1 + (1,); br.inputs['Color2'].default_value = c2 + (1,); br.inputs['Mortar'].default_value = mortar + (1,)
    br.inputs['Scale'].default_value = scale; br.inputs['Brick Width'].default_value = bw; br.inputs['Row Height'].default_value = rh
    br.inputs['Mortar Size'].default_value = msize; L.new(cx.outputs[0], br.inputs['Vector']); L.new(br.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough; return m


M_WALL = mat('wall', (0.4, 0.37, 0.33), 0.92)
M_FLOOR = mat_brick('floor', (0.2, 0.125, 0.07), (0.16, 0.1, 0.055), (0.06, 0.04, 0.025), 1.0, 3.2, 0.42, 0.012, 0.45)
M_TILE = mat_brick('tile', (0.46, 0.45, 0.43), (0.43, 0.42, 0.4), (0.27, 0.26, 0.25), 1.0, 0.62, 0.31, 0.02, 0.18, 'xz')
M_CAB = mat('cab', (0.27, 0.3, 0.28), 0.5)
M_TOP = mat('top', (0.66, 0.64, 0.6), 0.3)
M_STEEL = mat('steel', (0.62, 0.62, 0.64), 0.28, 1.0)
M_DARK = mat('dark', (0.02, 0.02, 0.025), 0.35)
M_GLASS = mat('hob', (0.008, 0.008, 0.01), 0.06)
M_SOUP = mat('soup', (0.33, 0.15, 0.06), 0.25)
M_WOOD = mat('spoon', (0.5, 0.33, 0.18), 0.55)
M_FRAME = mat('frame', (0.72, 0.71, 0.67), 0.5)
M_FRIDGE = mat('fridge', (0.74, 0.73, 0.7), 0.35)
M_APRON = mat('apron', (0.8, 0.78, 0.72), 0.85)
M_LEAF = mat('leaf', (0.1, 0.2, 0.09), 0.6)
M_POTT = mat('terracotta', (0.42, 0.2, 0.12), 0.8)
M_JAR = mat('jar', (0.55, 0.5, 0.42), 0.2)
M_HILL = mat('hill', (0.008, 0.009, 0.014), 0.9)
M_BURN = mat('burner', (0.05, 0.02, 0.01), 0.5, 0.0, (1.0, 0.32, 0.08), 3.5)
M_BULB = mat('bulb', (1, 1, 1), 0.5, 0.0, (1.0, 0.78, 0.5), 30.0)


def box(name, c, s, m, bev=0.04):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=c); o = bpy.context.active_object; o.name = name; o.scale = s
    o.data.materials.append(m)
    if bev > 0: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 2; b.limit_method = 'NONE'
    return o


def cyl(name, c, r, h, m, verts=32, rot=None):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=verts, location=c); o = bpy.context.active_object; o.name = name
    if rot: o.rotation_euler = rot
    o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o


# ---------------------------------------------------------------- the room
T = 0.3
box('floor', ((XL + XR) / 2, (YF + YB) / 2, -0.15), (XR - XL + 0.6, YB - YF + 0.6, 0.3), M_FLOOR, 0)
box('ground', (XR + 200.0, 0, -0.4), (400, 900, 0.2), M_HILL, 0)
box('ceil', ((XL + XR) / 2, (YF + YB) / 2, ZC + 0.15), (XR - XL + 1, YB - YF + 1, 0.3), M_WALL, 0)
box('wallL', (XL - T / 2, (YF + YB) / 2, ZC / 2), (T, YB - YF + 1, ZC), M_WALL, 0)
box('wallB', ((XL + XR) / 2, YB + T / 2, ZC / 2), (XR - XL + 1, T, ZC), M_WALL, 0)
box('wallF', ((XL + XR) / 2, YF - T / 2, ZC / 2), (XR - XL + 1, T, ZC), M_WALL, 0)
# the window on the right wall, behind their right shoulder (where the look over the shoulder lands)
WY, WZ, WW, WH = ENV('KWY', -3.0), ENV('KWZ', 5.3), 3.4, 3.1
y0, y1, z0, z1 = WY - WW / 2, WY + WW / 2, WZ - WH / 2, WZ + WH / 2
box('wallR1', (XR + T / 2, (YF - 0.5 + y0) / 2, ZC / 2), (T, y0 - YF + 0.5, ZC), M_WALL, 0)
box('wallR2', (XR + T / 2, (y1 + YB + 0.5) / 2, ZC / 2), (T, YB - y1 + 0.5, ZC), M_WALL, 0)
box('wallR3', (XR + T / 2, WY, z0 / 2), (T, WW, z0), M_WALL, 0)
box('wallR4', (XR + T / 2, WY, (z1 + ZC) / 2), (T, WW, ZC - z1), M_WALL, 0)
FW = 0.16
for (c, s) in (((XR + 0.05, y0 + FW / 2, WZ), (0.42, FW, WH)), ((XR + 0.05, y1 - FW / 2, WZ), (0.42, FW, WH)),
               ((XR + 0.05, WY, z1 - FW / 2), (0.42, WW, FW)), ((XR + 0.05, WY, z0 + FW / 2), (0.42, WW, FW)),
               ((XR + 0.05, WY, WZ), (0.2, 0.09, WH)), ((XR + 0.05, WY, WZ + 0.35), (0.2, WW, 0.09))):
    box('wframe', c, s, M_FRAME, 0.02)
box('sill', (XR - 0.25, WY, z0 - 0.06), (0.75, WW + 0.5, 0.14), M_FRAME, 0.03)
cyl('plantpot', (XR - 0.3, WY + 0.95, z0 + 0.3), 0.26, 0.5, M_POTT)
rp = random.Random(4)
for k in range(7):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=rp.uniform(0.16, 0.26), subdivisions=2, location=(XR - 0.3 + rp.uniform(-0.18, 0.18), WY + 0.95 + rp.uniform(-0.2, 0.2), z0 + 0.7 + rp.uniform(0, 0.45)))
    o = bpy.context.active_object; o.scale = (1, 1, 1.4); o.data.materials.append(M_LEAF)
# the counter run on the back wall: kick, carcass, doors, worktop, the tiled splash, the hob, hood, upper cabinets
CX0, CX1 = XL + 2.0, XR - 0.05           # the fridge takes the left end
box('kick', ((CX0 + CX1) / 2, CF + 0.25 + (YB - CF) / 2, 0.15), (CX1 - CX0, YB - CF - 0.5, 0.3), M_DARK, 0.01)
box('carcass', ((CX0 + CX1) / 2, (CF + 0.08 + YB) / 2, (0.3 + WT - 0.14) / 2), (CX1 - CX0, YB - CF - 0.08, WT - 0.44), M_CAB, 0.02)
nd = int((CX1 - CX0) / 1.75)
for k in range(nd):
    xc = CX0 + (k + 0.5) * (CX1 - CX0) / nd
    box('door', (xc, CF + 0.02, (0.3 + WT - 0.14) / 2 + 0.02), ((CX1 - CX0) / nd - 0.1, 0.06, WT - 0.6), M_CAB, 0.03)
    box('handle', (xc + 0.55 * (1 if k % 2 else -1), CF - 0.04, WT - 0.55), (0.06, 0.07, 0.5), M_STEEL, 0.02)
box('worktop', ((CX0 + CX1) / 2, (CF + YB) / 2 - 0.05, WT - 0.07), (CX1 - CX0 + 0.1, YB - CF + 0.1, 0.14), M_TOP, 0.03)
box('splash', ((CX0 + CX1) / 2, YB - 0.04, WT + 1.7), (CX1 - CX0, 0.06, 3.4), M_TILE, 0)
HX = POT.x + 0.55
box('hob', (HX, (CF + YB) / 2 - 0.1, WT + 0.01), (3.0, 2.0, 0.04), M_GLASS, 0.01)
bpy.ops.mesh.primitive_torus_add(major_radius=0.62, minor_radius=0.05, location=(POT.x, POT.y, WT + 0.04)); bpy.context.active_object.data.materials.append(M_BURN)
bpy.ops.mesh.primitive_torus_add(major_radius=0.5, minor_radius=0.04, location=(HX + 0.9, POT.y + 0.5, WT + 0.04)); bpy.context.active_object.data.materials.append(M_DARK)
cyl('pot', (POT.x, POT.y, WT + 0.06 + PH / 2), 0.7, PH, M_STEEL, 40)
cyl('soup', (POT.x, POT.y, WT + 0.06 + PH - 0.16), 0.66, 0.04, M_SOUP, 40)
bpy.ops.mesh.primitive_torus_add(major_radius=0.7, minor_radius=0.045, location=(POT.x, POT.y, WT + 0.06 + PH)); bpy.context.active_object.data.materials.append(M_STEEL)
for s_ in (-1, 1): box('pothandle', (POT.x + s_ * 0.82, POT.y, WT + 0.06 + PH - 0.2), (0.22, 0.12, 0.09), M_DARK, 0.03)
cyl('pan', (HX + 0.9, POT.y + 0.5, WT + 0.12), 0.55, 0.13, M_DARK, 40)
box('panhandle', (HX + 1.75, POT.y + 0.1, WT + 0.17), (0.95, 0.12, 0.07), M_DARK, 0.02).rotation_euler = (0, 0, math.radians(-25))
HZ = WT + 4.0
box('hood', (HX, YB - 0.9, HZ), (3.3, 1.8, 0.45), M_STEEL, 0.05)
box('chimney', (HX, YB - 0.55, (HZ + ZC) / 2), (1.3, 1.0, ZC - HZ), M_STEEL, 0.03)
for xa, xb in ((CX0, HX - 1.75), (HX + 1.75, CX1)):
    if xb - xa < 0.8: continue
    box('upper', ((xa + xb) / 2, YB - 0.75, HZ + 0.4), (xb - xa, 1.45, 2.6), M_CAB, 0.03)
    nd2 = max(1, int((xb - xa) / 1.6))
    for k in range(nd2):
        xc = xa + (k + 0.5) * (xb - xa) / nd2
        box('udoor', (xc, YB - 1.49, HZ + 0.4), ((xb - xa) / nd2 - 0.1, 0.05, 2.45), M_CAB, 0.03)
        box('uhandle', (xc + 0.5 * (1 if k % 2 else -1), YB - 1.55, HZ - 0.55), (0.06, 0.06, 0.45), M_STEEL, 0.02)
box('fridge', (XL + 1.0, YB - 1.35, 3.8), (1.9, 2.5, 7.6), M_FRIDGE, 0.12)
box('fhandle', (XL + 1.8, YB - 2.65, 4.6), (0.08, 0.1, 1.8), M_STEEL, 0.02)
box('shelf', (XR - 0.35, WY + 3.2, WZ + 1.2), (0.6, 1.8, 0.1), M_WOOD, 0.02)
for k in range(3): cyl('jar', (XR - 0.35, WY + 2.6 + k * 0.6, WZ + 1.55), 0.2, 0.55 + 0.1 * (k % 2), M_JAR, 20)
# the pendant over the room: cord, an open shade, a warm bulb (the light inside)
LP = Vector((ENV('KLX', -0.6), ENV('KLY', 0.4), 7.4))
cyl('cord', (LP.x, LP.y, (LP.z + ZC) / 2 + 0.3), 0.025, ZC - LP.z - 0.6, M_DARK, 8)
bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=0.95, radius2=0.25, depth=0.8, end_fill_type='NOTHING', location=(LP.x, LP.y, LP.z + 0.25))
sh_ = bpy.context.active_object; sh_.data.materials.append(M_CAB); sh_.modifiers.new('s', 'SOLIDIFY').thickness = 0.03; bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2, location=(LP.x, LP.y, LP.z)); bpy.context.active_object.data.materials.append(M_BULB)

# outside: the planet's dusk, dark hills with lit windows far off, and the ship's ring up in the sky (it lights up)
for (hx, hy, hs, hz) in ((60, -40, 34, -14), (85, 5, 46, -22), (48, 20, 26, -12), (120, -70, 60, -30)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(hx, hy, hz)); o = bpy.context.active_object; o.scale = (hs, hs * 1.4, hs * 0.55); o.data.materials.append(M_HILL)
rl = random.Random(9); M_CITY = mat('city', (0, 0, 0), 0.5, 0.0, (1.0, 0.66, 0.38), 9.0)
for k in range(46):
    a = rl.uniform(-0.55, 0.35); d = rl.uniform(45, 110)
    bpy.ops.mesh.primitive_cube_add(size=rl.uniform(0.25, 0.5), location=(XR + d * math.cos(a), WY + d * math.sin(a), rl.uniform(0.5, 4.5) * d / 60.0 - 2.0))
    bpy.context.active_object.data.materials.append(M_CITY)
ORB = Vector((0.0, 0.0, 0.0)); K2R = ENV('K2R', 6.6)
_ea1 = math.radians(ENV('K2A1', 210.0)); K2C = Vector((K2R * math.cos(_ea1), K2R * math.sin(_ea1), ENV('K2Z', 5.4)))   # where the K2 orbit ends: the ring sits in the window from there
_az, _el = math.radians(ENV('K2RAZ', -2.0)), math.radians(ENV('K2REL', 4.0))
SKYD = Vector((math.cos(_el) * math.cos(_az), math.cos(_el) * math.sin(_az), math.sin(_el))); SKYP = K2C + SKYD * 430.0
M_SRING = bpy.data.materials.new('skyring'); M_SRING.use_nodes = True; _n_ = M_SRING.node_tree.nodes; _l_ = M_SRING.node_tree.links
for x_ in list(_n_): _n_.remove(x_)
_so = _n_.new('ShaderNodeOutputMaterial'); SRING_EM = _n_.new('ShaderNodeEmission'); SRING_EM.inputs['Color'].default_value = (1.0, 0.72, 0.4, 1)   # gold: the warship's ring, charging
_l_.new(SRING_EM.outputs[0], _so.inputs['Surface'])
bpy.ops.mesh.primitive_torus_add(major_radius=ENV('SRINGR', 10.5), minor_radius=ENV('SRINGR', 10.5) * 0.12, major_segments=64, location=SKYP)
SRING = bpy.context.active_object; SRING.data.materials.append(M_SRING); SRING.rotation_euler = SKYD.to_track_quat('Z', 'Y').to_euler()
SRING.rotation_euler.x += math.radians(35)
M_HALO = bpy.data.materials.new('halo'); M_HALO.use_nodes = True; hn = M_HALO.node_tree.nodes; hl = M_HALO.node_tree.links
for x_ in list(hn): hn.remove(x_)
ho = hn.new('ShaderNodeOutputMaterial'); hm = hn.new('ShaderNodeMixShader'); ht = hn.new('ShaderNodeBsdfTransparent'); HALO_EM = hn.new('ShaderNodeEmission')
HALO_EM.inputs['Color'].default_value = (1.0, 0.62, 0.32, 1); lw = hn.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
iv = hn.new('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1.0; hl.new(lw.outputs['Facing'], iv.inputs[1])
pw = hn.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 7.0; hl.new(iv.outputs[0], pw.inputs[0])
hl.new(pw.outputs[0], hm.inputs['Fac']); hl.new(ht.outputs[0], hm.inputs[1]); hl.new(HALO_EM.outputs[0], hm.inputs[2]); hl.new(hm.outputs[0], ho.inputs['Surface'])
bpy.ops.mesh.primitive_uv_sphere_add(radius=ENV('SRINGR', 10.5) * 3.4, segments=48, ring_count=24, location=SKYP); bpy.ops.object.shade_smooth()
bpy.context.active_object.data.materials.append(M_HALO)

# the world: a dusk gradient (camera rays and the light through the window)
w = bpy.data.worlds.new('dusk'); w.use_nodes = True; sc.world = w; wn = w.node_tree.nodes; wl = w.node_tree.links; bg = wn['Background']
tcw = wn.new('ShaderNodeTexCoord'); sxw = wn.new('ShaderNodeSeparateXYZ'); wl.new(tcw.outputs['Generated'], sxw.inputs[0])
mrw = wn.new('ShaderNodeMapRange'); mrw.inputs['From Min'].default_value = -0.05; mrw.inputs['From Max'].default_value = 0.7; wl.new(sxw.outputs['Z'], mrw.inputs['Value'])
crw = wn.new('ShaderNodeValToRGB'); E = crw.color_ramp.elements
E[0].position = 0.0; E[0].color = (0.3, 0.2, 0.24, 1); E[1].position = 1.0; E[1].color = (0.01, 0.014, 0.04, 1)
e_ = E.new(0.22); e_.color = (0.09, 0.08, 0.15, 1)
wl.new(mrw.outputs['Result'], crw.inputs['Fac']); wl.new(crw.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = ENV('KSKY', 1.0)

# ---------------------------------------------------------------- lights
def area(name, loc, aim, size, energy, col, shape='SQUARE', sy=None):
    d = bpy.data.lights.new(name, 'AREA'); d.size = size; d.energy = energy; d.color = col; d.shape = shape
    if sy: d.size_y = sy
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o, d


pt_d = bpy.data.lights.new('pendant', 'POINT'); pt_d.energy = ENV('KPEND', 520.0); pt_d.color = (1.0, 0.72, 0.45); pt_d.shadow_soft_size = 0.25
pt_o = bpy.data.objects.new('pendant', pt_d); sc.collection.objects.link(pt_o); pt_o.location = LP - Vector((0, 0, 0.1))
hood_o, hood_d = area('hoodlight', (HX, YB - 0.9, HZ - 0.3), (HX, YB - 0.9, WT), 1.6, ENV('KHOOD', 260.0), (1.0, 0.78, 0.52))
dusk_o, dusk_d = area('dusk', (XR + 3.0, WY, WZ + 1.5), (0, WY + 1.0, 2.0), 3.2, ENV('KDUSK', 500.0), (0.55, 0.62, 1.0))
GLOW_AT, GLOW_AIM = Vector((XR + 2.5, WY - 0.3, WZ + 2.0)), Vector((-1.0, 0.3, 3.4))
glow_o, glow_d = area('ringglow', GLOW_AT, GLOW_AIM, 2.6, 0.0, (1.0, 0.58, 0.24))
fill_d = bpy.data.lights.new('fill', 'AREA'); fill_d.size = 6.0; fill_d.energy = ENV('KFILL', 30.0); fill_d.color = (1.0, 0.85, 0.7)
fill_o = bpy.data.objects.new('fill', fill_d); sc.collection.objects.link(fill_o)

# ---------------------------------------------------------------- the apron (on the torso parts) and the spoon (follows the hand)
ap1 = box('apron_bib', (0, 0, 0), (1.5, 1.2, 0.05), M_APRON, 0.02); ap1.parent = ENEMY.obs['UT']; ap1.location = (0, -0.15, -0.53)
ap2 = box('apron_skirt', (0, 0, 0), (1.75, 1.55, 0.05), M_APRON, 0.02); ap2.parent = ENEMY.obs['LT']; ap2.location = (0, -0.68, -0.54)
bpy.ops.mesh.primitive_cylinder_add(radius=0.055, depth=1.55, vertices=12); SP = bpy.context.active_object; SP.data.materials.append(M_WOOD)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2, segments=16, ring_count=8, location=(0, 0, -0.85)); spb = bpy.context.active_object
spb.scale = (1.0, 0.45, 1.3); spb.data.materials.append(M_WOOD); spb.parent = SP
# steam off the pot: a soft volume, its noise drifting up frame by frame
M_STEAM = bpy.data.materials.new('steam'); M_STEAM.use_nodes = True; sn = M_STEAM.node_tree.nodes; sl = M_STEAM.node_tree.links
for x_ in list(sn): sn.remove(x_)
so_ = sn.new('ShaderNodeOutputMaterial'); pv = sn.new('ShaderNodeVolumePrincipled'); pv.inputs['Color'].default_value = (0.9, 0.88, 0.85, 1)
tcs = sn.new('ShaderNodeTexCoord'); mps = sn.new('ShaderNodeMapping'); sl.new(tcs.outputs['Object'], mps.inputs['Vector'])
nzs = sn.new('ShaderNodeTexNoise'); nzs.inputs['Scale'].default_value = 1.6; nzs.inputs['Detail'].default_value = 4.0; sl.new(mps.outputs['Vector'], nzs.inputs['Vector'])
mrs = sn.new('ShaderNodeMapRange'); mrs.inputs['From Min'].default_value = 0.5; mrs.inputs['From Max'].default_value = 0.75; sl.new(nzs.outputs['Fac'], mrs.inputs['Value'])
sxs = sn.new('ShaderNodeSeparateXYZ'); sl.new(tcs.outputs['Object'], sxs.inputs[0])
fz = sn.new('ShaderNodeMapRange'); fz.inputs['From Min'].default_value = 1.0; fz.inputs['From Max'].default_value = -0.9; sl.new(sxs.outputs['Z'], fz.inputs['Value'])
rr_ = sn.new('ShaderNodeVectorMath'); rr_.operation = 'LENGTH'; cxy = sn.new('ShaderNodeCombineXYZ'); sl.new(sxs.outputs['X'], cxy.inputs[0]); sl.new(sxs.outputs['Y'], cxy.inputs[1]); sl.new(cxy.outputs[0], rr_.inputs[0])
fr_ = sn.new('ShaderNodeMapRange'); fr_.inputs['From Min'].default_value = 1.0; fr_.inputs['From Max'].default_value = 0.2; sl.new(rr_.outputs['Value'], fr_.inputs['Value'])
m1 = sn.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; sl.new(mrs.outputs['Result'], m1.inputs[0]); sl.new(fz.outputs['Result'], m1.inputs[1])
m2 = sn.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; sl.new(m1.outputs[0], m2.inputs[0]); sl.new(fr_.outputs['Result'], m2.inputs[1])
m3 = sn.new('ShaderNodeMath'); m3.operation = 'MULTIPLY'; m3.inputs[1].default_value = ENV('KSTEAM', 1.4); sl.new(m2.outputs[0], m3.inputs[0])
sl.new(m3.outputs[0], pv.inputs['Density']); sl.new(pv.outputs[0], so_.inputs['Volume'])
bpy.ops.mesh.primitive_cylinder_add(radius=1.0, depth=2.0, vertices=24, location=(POT.x, POT.y, WT + PH + 1.05)); STEAM = bpy.context.active_object
STEAM.scale = (0.62, 0.62, 1.0); STEAM.data.materials.append(M_STEAM); STEAM_MAP = mps

# ---------------------------------------------------------------- per frame: the enemy, the spoon, the camera, the ring's light
cam_d = bpy.data.cameras.new('k'); CAM = bpy.data.objects.new('k', cam_d); sc.collection.objects.link(CAM); sc.camera = CAM
cam_d.clip_start = 0.05; cam_d.clip_end = 2000.0


def cam_key(f, loc, look, lens, fstop=None, focus=None):
    fw = (Vector(look) - Vector(loc)).normalized(); X = fw.cross(Vector((0, 0, 1))).normalized(); Y = X.cross(fw)
    CAM.location = loc; CAM.rotation_euler = Matrix((X, Y, -fw)).transposed().to_euler(); cam_d.lens = lens
    CAM.keyframe_insert('location', frame=f); CAM.keyframe_insert('rotation_euler', frame=f); cam_d.keyframe_insert('lens', frame=f)
    cam_d.dof.use_dof = fstop is not None
    if fstop is not None:
        cam_d.dof.aperture_fstop = fstop; cam_d.dof.focus_distance = focus if focus else (Vector(look) - Vector(loc)).length
        cam_d.dof.keyframe_insert('aperture_fstop', frame=f); cam_d.dof.keyframe_insert('focus_distance', frame=f)
    cam_d.dof.keyframe_insert('use_dof', frame=f)
    fill_o.location = Vector(loc) + Vector((0, 0, 1.0)); fill_o.rotation_euler = CAM.rotation_euler; fill_o.keyframe_insert('location', frame=f); fill_o.keyframe_insert('rotation_euler', frame=f)


def head_of(pw):
    R, c = pw['HD']; return c, R


WIN = Vector((XR, WY, WZ))
_h0 = head_of(parts_world(epose(K2A - 1)))[0]
HEAD_FW0 = None
_k1h = [head_of(parts_world(epose(f_)))[0] for f_ in range(K1A, K1B + 1)]; K1HEAD = sum(_k1h, Vector((0, 0, 0))) / len(_k1h)
print('K1HEAD', tuple(round(x, 2) for x in K1HEAD))
for f in range(K1A, K3B + 1):
    sc.frame_set(f); cn = epose(f); pw = parts_world(cn)
    ENEMY.key(f, cn, 0, Vector((0, 0, 0)), EYAW)
    hp, hR = hand_of(pw, os.environ.get('KHAND', 'L'))
    sd = (Vector((0, 0, -1)) + hR * 0.3).normalized()
    SP.matrix_world = Matrix.Translation(hp + sd * 0.25) @ sd.to_track_quat('-Z', 'Y').to_matrix().to_4x4()
    SP.keyframe_insert('location', frame=f); SP.keyframe_insert('rotation_euler', frame=f)
    STEAM.hide_render = f > K1B; STEAM.keyframe_insert('hide_render', frame=f)
    STEAM_MAP.inputs['Location'].default_value = (0.0, 0.0, -(f - K1A) * 0.045); STEAM_MAP.inputs['Location'].keyframe_insert('default_value', frame=f)
    # the ring's light: nothing, then a flicker that builds at the end of K1, full through the turn and the stare
    tg = (f - (K1B - int(ENV('KGLEAD', 7)))) / ENV('KGRISE', 6.0)
    rk = 0.0 if tg <= 0 else min(1.0, tg) * (0.82 + 0.18 * random.Random(f * 7).random())
    glow_d.energy = ENV('KGLOW', 3200.0) * rk; glow_d.keyframe_insert('energy', frame=f)
    if f > K2B:      # K3: the window light cheated to the side of the face (half lit, falling off into the warm side), no front fill
        _hc, _hR = head_of(pw); _rt = (_hR @ Vector((1, 0, 0))).normalized(); _nf = (_hR @ Vector((0, 0, -1))).normalized()
        glow_o.location = _hc + _rt * ENV('K3KS', 4.0) + _nf * ENV('K3KF', 1.0) + Vector((0, 0, 1.2)); glow_o.rotation_euler = (_hc - glow_o.location).to_track_quat('-Z', 'Y').to_euler()
        glow_d.energy = ENV('K3KE', 750.0) * lerp(0.7, 1.0, (f - K3A) / max(1, K3B - K3A)); glow_d.keyframe_insert('energy', frame=f)
        fill_d.energy = ENV('K3FILL', 4.0)
    elif f <= K1B:   # K1's last frames: the gold comes in through the window and lands on their head and the cabinets (in frame)
        glow_o.location = Vector((XR - 0.4, WY + 0.3, WZ + 0.6)); glow_o.rotation_euler = (K1HEAD - glow_o.location).to_track_quat('-Z', 'Y').to_euler()
        glow_d.energy = ENV('KGLOW1', 1400.0) * rk; glow_d.keyframe_insert('energy', frame=f); fill_d.energy = ENV('KFILL', 30.0)
    else:
        glow_o.location = GLOW_AT; glow_o.rotation_euler = (GLOW_AIM - GLOW_AT).to_track_quat('-Z', 'Y').to_euler(); fill_d.energy = ENV('KFILL', 30.0)
    glow_o.keyframe_insert('location', frame=f); glow_o.keyframe_insert('rotation_euler', frame=f); fill_d.keyframe_insert('energy', frame=f)
    SRING_EM.inputs['Strength'].default_value = 1.5 + ENV('SRINGK', 14.0) * rk; SRING_EM.inputs['Strength'].keyframe_insert('default_value', frame=f)
    HALO_EM.inputs['Strength'].default_value = 0.2 + ENV('HALOK', 4.0) * rk; HALO_EM.inputs['Strength'].keyframe_insert('default_value', frame=f)
    hd_c, hd_R = head_of(pw); hfw = (hd_R @ Vector((0, 0, -1))).normalized()
    if f <= K1B:                                     # K1: low on their left side, the stove left, the window behind them right
        u = (f - K1A) / max(1, K1B - K1A)
        c_ = K1HEAD + Vector((lerp(ENV('K1OX0', 4.75), ENV('K1OX1', 4.35), u), lerp(ENV('K1OY0', 2.75), ENV('K1OY1', 2.95), u), ENV('K1OZ', -0.8)))   # front-right over the counter: the stirring arm on the far side, the face, the spoon and the pot all clear
        lk = K1HEAD + Vector((ENV('K1TX', -1.5), ENV('K1TY', 1.5), ENV('K1TZ', -0.7))); cam_key(f, c_, lk, ENV('K1L', 26.0), ENV('K1F', 2.8), (K1HEAD - c_).length)
    elif f <= K2B:                                   # K2: semi close from front-left; the pan follows the head round to the window
        if HEAD_FW0 is None: HEAD_FW0 = hfw.copy()
        a0 = math.atan2(HEAD_FW0.y, HEAD_FW0.x); a1 = math.atan2(hfw.y, hfw.x); da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        w_ = min(1.0, abs(da) / math.radians(ENV('K2PEAK', 125.0)))
        ea = math.radians(lerp(ENV('K2A0', 163.0), ENV('K2A1', 210.0), ease(w_))); c_ = Vector((ORB.x + K2R * math.cos(ea), ORB.y + K2R * math.sin(ea), lerp(ENV('K2Z0', 6.3), ENV('K2Z', 5.4), ease(w_))))
        lk = hd_c.lerp(hd_c + (WIN - hd_c) * ENV('K2W', 0.45), ease(w_)); cam_key(f, c_, lk, ENV('K2L', 35.0), ENV('K2F', 2.8), (hd_c - c_).length)
    else:                                            # K3: the face, framed like the player's eye shot (lens 50, 1.4 off the face)
        eye = hd_c + hd_R @ Vector((0, 0.1, -0.575)); nrm = (hd_R @ Vector((0, 0, -1))).normalized()
        cam_key(f, eye + nrm * ENV('K3D', 1.9), eye, 50.0, ENV('K3F', 2.8), ENV('K3D', 1.9))   # the eyes exactly where S4 puts the player's (S4D 1.9 x his scale)

for ob in (CAM, cam_d):
    ad = ob.animation_data
    if ad and ad.action:
        try: fcs = ad.action.fcurves
        except AttributeError: fcs = [fc for layer in ad.action.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]
        for fc in fcs:
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

# ---------------------------------------------------------------- render (the hero's look: AgX, a soft bloom)
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('SAMPLES', 16)); sc.cycles.use_denoising = True
sc.cycles.max_bounces = 5; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 2; sc.cycles.volume_bounces = 0; sc.cycles.volume_step_rate = 2.0
sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = ENV('KEXP', -0.3)
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, int(os.environ.get('SCALE', 50))
sc.render.fps = FPS; sc.render.image_settings.file_format = 'PNG'
try:
    ct = bpy.data.node_groups.new('comp', 'CompositorNodeTree'); sc.compositing_node_group = ct
    rl_ = ct.nodes.new('CompositorNodeRLayers'); gl = ct.nodes.new('CompositorNodeGlare')
    go = ct.nodes.new('NodeGroupOutput'); ct.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    if 'Type' in gl.inputs:
        try: gl.inputs['Type'].default_value = 'Bloom'
        except Exception as e: print('glare type', e)
    for nm, v_ in (('Threshold', 1.4), ('Size', 0.5), ('Strength', 0.35)):
        if nm in gl.inputs: gl.inputs[nm].default_value = v_
    ct.links.new(rl_.outputs['Image'], gl.inputs['Image']); ct.links.new(gl.outputs['Image'], go.inputs[0])
except Exception as e:
    print('NO BLOOM', e)
todo = [int(x) for x in os.environ['FRAMES'].split(',')] if (MIDS and os.environ.get('FRAMES')) else (
    [K1A + (K1B - K1A) // 2, K2B - 3, K3A + 12] if MIDS else list(range(K1A, K3B + 1)))
for f in todo:
    sc.frame_set(f); sc.render.filepath = os.path.join(OUTF, ('mid_f%04d.png' if MIDS else 'f_%04d.png') % f)
    bpy.ops.render.render(write_still=True); print('KFRAME', f)
print('KITCHEN DONE', todo[0], todo[-1])
