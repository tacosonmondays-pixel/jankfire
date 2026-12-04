# HOUSE HUNT thumbnail (4 Dec 2026): seen from above like a security camera; white line art on royal blue, light-blue
# halftone on the shaded faces, yellow viewfinder brackets. Everything is a render: emission toon shader (Cycles, the
# shading worked out from a fixed light in the shader, the halftone a screen-space dot grid), Freestyle lines, brackets
# as flat meshes on a plane in front of the camera. Round 1 (B5/C5): R6 block bodies and a box hider. Since the owner's
# pick ("I want this to be a Roblox character not a box thing"): R15 avatars posed from vault mocap (joints sampled to
# JSON by hunt_thumb_mocap.py), colour-blocked like a Roblox body, THE HOUSE's furniture (hunt_thumb_furn.py), a seeker
# with a flashlight whose beam starts at the torch.
#   blender -b --factory-startup -P tools/roblox/hunt_thumb.py -- <config.json> <out.png>   (configs: hunt_thumb_layouts.py)
# Traps (4 Dec): a glTF import's custom split normals override flat shading (cleared on every prop copy); the fused kit
# box has an inner face Freestyle draws as a crease (the hider is its convex hull); a big flat overlay hides Freestyle
# lines behind it, so the beam and the brackets are a second transparent pass laid over in the sequencer; shared part
# meshes take the last material set (materials go on the objects); a hero outline in the floor's blue eats the figure
# (the hero's lines are navy)
import bpy, sys, os, math, random, json
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

args = sys.argv[sys.argv.index('--') + 1:]
cfg = json.load(open(args[0]))
OUT = args[1]
W, H = cfg['res']
rnd = random.Random(cfg.get('seed', 7))


def lin(hexs):
    c = tuple(int(hexs[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return tuple(((v / 12.92) if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c) + (1.0,)


BLUE, DOT, PALE, YEL, LINEW, LINEB = (lin(cfg['col'][k]) for k in ('blue', 'dot', 'pale', 'yellow', 'line', 'lineb'))

for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene
crowd = bpy.data.collections.new('Crowd'); sc.collection.children.link(crowd)
single = bpy.data.collections.new('Single'); sc.collection.children.link(single)
flat = bpy.data.collections.new('Flat'); sc.collection.children.link(flat)
decal = bpy.data.collections.new('Decal'); sc.collection.children.link(decal)  # (flat shapes on a model, no lines)
seekc = bpy.data.collections.new('Seeker'); sc.collection.children.link(seekc)  # (the searcher: solid fill, its own crisp lines)

# ---------------------------------------------------------------- the toon shader
LDIR = Vector(cfg.get('light', (-0.6, -0.35, 0.72))).normalized()


def toon(name, base, dot, cells, thr=0.2, rmin=0.14, rmax=0.44, top=None, top_thr=0.62):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    N = nt.nodes.new; L = nt.links.new
    out = N('ShaderNodeOutputMaterial')
    em = N('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.0
    L(em.outputs[0], out.inputs['Surface'])
    # the light: d = n . L
    geo = N('ShaderNodeNewGeometry')
    dotp = N('ShaderNodeVectorMath'); dotp.operation = 'DOT_PRODUCT'
    dotp.inputs[1].default_value = LDIR
    L(geo.outputs['Normal'], dotp.inputs[0])
    shade = N('ShaderNodeMath'); shade.operation = 'LESS_THAN'; shade.inputs[1].default_value = thr
    L(dotp.outputs['Value'], shade.inputs[0])
    # the dot size grows as the face turns away
    mr = N('ShaderNodeMapRange'); mr.clamp = True
    mr.inputs['From Min'].default_value = -0.7; mr.inputs['From Max'].default_value = thr
    mr.inputs['To Min'].default_value = rmax; mr.inputs['To Max'].default_value = rmin
    L(dotp.outputs['Value'], mr.inputs['Value'])
    # the screen's dot grid, 45 degrees, square cells
    tc = N('ShaderNodeTexCoord')
    sep = N('ShaderNodeSeparateXYZ'); L(tc.outputs['Window'], sep.inputs[0])
    ax = N('ShaderNodeMath'); ax.operation = 'MULTIPLY'; ax.inputs[1].default_value = W / H * cells
    L(sep.outputs['X'], ax.inputs[0])
    ay = N('ShaderNodeMath'); ay.operation = 'MULTIPLY'; ay.inputs[1].default_value = cells
    L(sep.outputs['Y'], ay.inputs[0])
    comb = N('ShaderNodeCombineXYZ'); L(ax.outputs[0], comb.inputs['X']); L(ay.outputs[0], comb.inputs['Y'])
    rot = N('ShaderNodeVectorRotate'); rot.rotation_type = 'Z_AXIS'; rot.inputs['Angle'].default_value = math.radians(45)
    L(comb.outputs[0], rot.inputs['Vector'])
    fr = N('ShaderNodeVectorMath'); fr.operation = 'FRACTION'; L(rot.outputs[0], fr.inputs[0])
    sub = N('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = (0.5, 0.5, 0.0)
    L(fr.outputs[0], sub.inputs[0])
    sub2 = N('ShaderNodeVectorMath'); sub2.operation = 'MULTIPLY'; sub2.inputs[1].default_value = (1.0, 1.0, 0.0)
    L(sub.outputs[0], sub2.inputs[0])
    ln = N('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L(sub2.outputs[0], ln.inputs[0])
    isdot = N('ShaderNodeMath'); isdot.operation = 'LESS_THAN'
    L(ln.outputs['Value'], isdot.inputs[0]); L(mr.outputs['Result'], isdot.inputs[1])
    mask = N('ShaderNodeMath'); mask.operation = 'MULTIPLY'
    L(isdot.outputs[0], mask.inputs[0]); L(shade.outputs[0], mask.inputs[1])
    mix = N('ShaderNodeMix'); mix.data_type = 'RGBA'
    mix.inputs['B'].default_value = dot
    if top is not None:
        # (a third tone: faces turned up to the light one step lighter than the floor)
        istop = N('ShaderNodeMath'); istop.operation = 'GREATER_THAN'; istop.inputs[1].default_value = top_thr
        L(dotp.outputs['Value'], istop.inputs[0])
        tmix = N('ShaderNodeMix'); tmix.data_type = 'RGBA'
        tmix.inputs['A'].default_value = base; tmix.inputs['B'].default_value = top
        L(istop.outputs[0], tmix.inputs['Factor'])
        L(tmix.outputs['Result'], mix.inputs['A'])
    else:
        mix.inputs['A'].default_value = base
    L(mask.outputs[0], mix.inputs['Factor'])
    L(mix.outputs['Result'], em.inputs['Color'])
    return m


def flatmat(name, col):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = col; em.inputs['Strength'].default_value = 1.0
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    return m


CELLS = cfg.get('cells', 100)
TOP = lin(cfg['col']['top']) if cfg['col'].get('top') else None
OBJ = lin(cfg['col']['obj']) if cfg['col'].get('obj') else BLUE
M_CROWD = toon('crowd', OBJ, DOT, CELLS, top=TOP)
M_SINGLE = toon('single', PALE, DOT, CELLS, thr=cfg.get('single_thr', 0.2), rmax=cfg.get('single_rmax', 0.44))
M_LEG = flatmat('leg', PALE)
M_SLOT = flatmat('slot', BLUE)
M_YEL = flatmat('yellow', YEL)
M_FACE = flatmat('face', lin(cfg['col'].get('face', cfg['col']['line'])))
M_HAIR = flatmat('hair', lin(cfg['col'].get('hair', '1626c8')))
M_HDARK = flatmat('herodark', lin(cfg['col'].get('hero_dark', cfg['col']['blue'])))  # (the hero's face and hair: dark on pale)
M_HHAIR = flatmat('herohair', lin(cfg['col'].get('hero_hair', cfg['col'].get('hero_dark', cfg['col']['blue']))))
# (round 2 critics: the all-white hero read as a marshmallow, limbs stacked into one blob - Roblox bodies are colour-
# blocked: skin on head and arms, a shirt, trousers)
HERO_T = {k: toon('hero_' + k, lin(v), DOT, CELLS, thr=cfg.get('single_thr', 0.2), rmax=cfg.get('single_rmax', 0.44)) for k, v in cfg.get('hero_tones', {}).items()}
CROWD_T = {k: toon('crowd_' + k, lin(v), DOT, CELLS) for k, v in cfg.get('crowd_tones', {}).items()}
if HERO_T: HERO_T['torchhead'] = M_LEG
if CROWD_T: CROWD_T['torchhead'] = M_LEG
# (round 2: the searcher read as a see-through ghost - its own tones, dots only on the faces turned furthest away)
SEEK_T = {k: toon('seek_' + k, lin(v), DOT, CELLS, thr=cfg.get('seek_thr', -0.35), rmax=0.3) for k, v in cfg.get('seek_tones', {}).items()}
if SEEK_T: SEEK_T['torchhead'] = M_LEG
H2_T = {k: toon('h2_' + k, lin(v), DOT, CELLS, thr=cfg.get('single_thr', 0.2), rmax=0.3) for k, v in cfg.get('hider2_tones', {}).items()}


def setmat(o, m):
    o.data.materials.clear(); o.data.materials.append(m)


# ---------------------------------------------------------------- the block body (r15_standin.body6's numbers, Blender z up)
def boxmesh(name, x0, y0, z0, x1, y1, z1):
    me = bpy.data.meshes.new(name)
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me.from_pydata(v, [], f); me.update()
    return me


def headmesh():
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.62, depth=1.24, location=(0, 0, 0))
    o = bpy.context.active_object
    bev = o.modifiers.new('bev', 'BEVEL'); bev.width = 0.3; bev.segments = 6; bev.limit_method = 'ANGLE'
    bpy.ops.object.modifier_apply(modifier='bev')
    bpy.ops.object.shade_smooth()
    me = o.data
    bpy.data.objects.remove(o, do_unlink=True)
    return me


PARTS = {
    'legL': boxmesh('legL', -1, -0.5, 0, 0, 0.5, 2), 'legR': boxmesh('legR', 0, -0.5, 0, 1, 0.5, 2),
    'torso': boxmesh('torso', -1, -0.5, 2, 1, 0.5, 4),
    'armL': boxmesh('armL', -2, -0.5, 2, -1, 0.5, 4), 'armR': boxmesh('armR', 1, -0.5, 2, 2, 0.5, 4),
}
HEAD = headmesh()


def place(me, coll, mat, M, name):
    o = bpy.data.objects.new(name, me)
    o.matrix_world = M
    coll.objects.link(o)
    setmat(o, mat)
    return o


def body(x, y, yaw, coll=None, mat=None, pose=None):
    coll = coll or crowd; mat = mat or M_CROWD
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(yaw, 4, 'Z')
    obs = []
    pose = pose or {}
    for k, me in PARTS.items():
        Mk = M
        if k in pose:  # a swing about the part's top (shoulder / hip)
            ang, pivz = pose[k]
            piv = Vector(((-1.5 if k == 'armL' else 1.5 if k == 'armR' else -0.5 if k == 'legL' else 0.5), 0, pivz))
            Mk = M @ Matrix.Translation(piv) @ Matrix.Rotation(ang, 4, 'X') @ Matrix.Translation(-piv)
        obs.append(place(me, coll, mat, Mk, 'b_' + k))
    obs.append(place(HEAD, coll, mat, M @ Matrix.Translation((0, 0, 4.62)), 'b_head'))
    return obs


# ---------------------------------------------------------------- R15 avatars posed from mocap (4 Dec, the owner: "I want
# this to be a Roblox character not a box thing"). A clip's joints (vault mocap, sampled to JSON with the head's turn)
# give each bone's direction; the R15 parts (rounded blocks at R15 sizes) hang from R15 shoulder and hip points along
# those directions, the head turns as the clip's head does, the feet go to the floor. Never hand-posed: the pose is the
# clip's frame; only where the body stands and which way it faces are set here
_C = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))  # Roblox (x, y, z) -> Blender (-x, z, y)
_MOCAP = {}


def _clip(name):
    if name not in _MOCAP:
        _MOCAP[name] = json.load(open(os.path.join(cfg['mocap_dir'], name + '.json')))['frames']
    return _MOCAP[name]


def rbox_mesh(name, w, h, d, r):
    """a rounded block (local x right, y up, z back), r the corner radius"""
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
    o = bpy.context.active_object
    o.scale = (w, d, h)  # (built in Blender axes: x, y = back, z = up; mapped below)
    bpy.ops.object.transform_apply(scale=True)
    bev = o.modifiers.new('bev', 'BEVEL'); bev.width = r; bev.segments = 4; bev.limit_method = 'NONE'
    bpy.ops.object.modifier_apply(modifier='bev')
    bpy.ops.object.shade_smooth()
    me = o.data; me.name = name
    # the mesh's (x, y, z) Blender = (x, back, up): rewrite as (x, up, back) so the part's frame maps straight across
    for v in me.vertices: v.co = Vector((v.co.x, v.co.z, v.co.y))
    me.update()
    for p in me.polygons: p.flip()
    bpy.data.objects.remove(o, do_unlink=True)
    return me


def rhead_mesh():
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.62, depth=1.2, location=(0, 0, 0))
    o = bpy.context.active_object
    bev = o.modifiers.new('bev', 'BEVEL'); bev.width = cfg.get('head_bevel', 0.28); bev.segments = 6; bev.limit_method = 'ANGLE'
    bpy.ops.object.modifier_apply(modifier='bev')
    bpy.ops.object.shade_smooth()
    me = o.data
    for v in me.vertices: v.co = Vector((v.co.x, v.co.z, v.co.y))
    me.update()
    for p in me.polygons: p.flip()
    bpy.data.objects.remove(o, do_unlink=True)
    return me


R15 = None
LIMB = {'LA': 1.4 if cfg.get('blocky') else 1.1, 'LL': 1.62 if cfg.get('blocky') else 1.2}  # (blocky: hand / foot length folded in)


def r15_parts():
    global R15
    if R15 is None:
        rb = cfg.get('r15_bevel', 0.08)  # (round 1 avatars: heavier rounding merged the limbs into pillows)
        BL = cfg.get('blocky')  # (the owner, 4 Dec: "no feet please. I want them to look like proper Roblox models")
        R15 = {'LT': rbox_mesh('LT', 2.0, 0.5, 1.0, rb), 'UT': rbox_mesh('UT', 2.0, 1.6, 1.0, rb),
               'UA': rbox_mesh('UA', *((1.0, 1.2, 1.0) if BL else (0.95, 1.2, 0.95)), rb), 'LA': rbox_mesh('LA', *((1.0, LIMB['LA'], 1.0) if BL else (0.9, 1.1, 0.9)), rb),
               'HA': rbox_mesh('HA', 0.9, 0.42, 0.9, rb), 'UL': rbox_mesh('UL', *((1.0, 1.25, 1.0) if BL else (0.98, 1.25, 0.98)), rb),
               'LL': rbox_mesh('LL', *((1.0, LIMB['LL'], 1.0) if BL else (0.95, 1.2, 0.95)), rb), 'FT': rbox_mesh('FT', 0.95, 0.42, 1.25, rb),
               'HD': (rbox_mesh('HD', cfg.get('head_w', 1.22), cfg.get('head_h', 1.18), cfg.get('head_w', 1.22), cfg.get('head_round', 0.3)) if cfg.get('head') == 'block' else rhead_mesh()), 'HR': rbox_mesh('HR', 1.36, 0.5, 1.36, 0.2),
               'TB': rbox_mesh('TB', cfg.get('torch_body', 0.34), 1.1, cfg.get('torch_body', 0.34), 0.08), 'TH': rbox_mesh('TH', cfg.get('torch_head', 0.58), 0.38, cfg.get('torch_head', 0.58), 0.1)}
    return R15


def _n(v):
    v = Vector(v); return v.normalized() if v.length > 1e-6 else Vector((0, 1, 0))


def _frame(up, back):
    up = _n(up); back = _n(back - up * back.dot(up)); rt = up.cross(back)
    return Matrix((rt, up, back)).transposed()  # columns: right, up, back


TONE = {'HD': 'skin', 'UA': 'skin', 'LA': 'skin', 'HA': 'skin', 'UT': 'shirt', 'LT': 'shirt', 'UL': 'pants', 'LL': 'pants', 'FT': 'pants',
        'HR': 'hair', 'TB': 'torch', 'TH': 'torchhead'}


def arc_strip(nm, sy, rr, w, a0d, a1d, n=18):
    vs, fs = [], []
    for i in range(n + 1):
        a = math.radians(a0d + (a1d - a0d) * i / n)
        for r_ in (rr - w, rr + w):
            for zz in (-0.67, -0.5):
                vs.append((r_ * math.cos(a), sy + r_ * math.sin(a), zz))
    for i in range(n):
        b = i * 4; c = b + 4
        fs += [(b, c, c + 2, b + 2), (b + 1, b + 3, c + 3, c + 1), (b, b + 1, c + 1, c), (b + 2, c + 2, c + 3, b + 3)]
    fs += [(0, 2, 3, 1), (n * 4, n * 4 + 1, n * 4 + 3, n * 4 + 2)]
    me = bpy.data.meshes.new(nm); me.from_pydata(vs, [], fs); me.update()
    return me


def avatar(clip, frame, x, y, yaw, coll, mat, face_mat=None, face=True, hair_mat=None, torch=False, tag=None, skip_parts=(), face_style=None):
    fr = _clip(clip)
    f = fr[frame % len(fr)] if isinstance(frame, int) else fr[len(fr) // 2]
    P = {k: Vector(v) for k, v in f['pos'].items()}
    parts = r15_parts()
    up_u = _n(P['Neck'] - P['Spine1']); up_l = _n(P['Spine'] - P['Hips'])
    rt = P['RightArm'] - P['LeftArm']
    fwd = _n(up_u.cross(_n(rt - up_u * rt.dot(up_u))))
    back = -fwd
    rtl = P['RightUpLeg'] - P['LeftUpLeg']
    back_l = _n(_n(rtl - up_l * rtl.dot(up_l)).cross(up_l))
    placed = []  # (mesh, rotation 3x3, centre) in Roblox axes, the hips at the origin
    Fl = _frame(up_l, back_l); Fu = _frame(up_u, back)
    cl = Vector((0, 0, 0)); placed.append(('LT', Fl, cl))
    cu = cl + up_l * 0.25 + up_u * 0.8; placed.append(('UT', Fu, cu))
    neck = cl + up_l * 0.25 + up_u * 1.6
    # the head: up from the clip's head bone to its top, facing the way its head bone faces
    hd = _n(P['HeadTop_End'] - P['Head'])
    hr = f['rot'].get('Head')
    hf = _n([hr[i][1] for i in range(3)]) if hr else fwd
    if cfg.get('head_level') and hr:
        # (round 5: the head bone leans forward of the neck, so up = the bone tipped the face plane down and the face slid
        # to the chin from above; the clip's facing is the exact one - up is squared to it)
        hd = _n(hd - hf * hd.dot(hf))
    Fh = _frame(hd, -hf)
    placed.append(('HD', Fh, neck + hd * 0.66))
    rt_u = Fu.col[0]; rt_l = Fl.col[0]

    def limb(names, pivot, segs, sideback):
        p = pivot
        for (key, a, b, h, top) in segs:
            d = _n(P[b] - P[a])
            F = _frame(-d, sideback)
            placed.append((key, F, p + d * (h / 2 - top)))
            p = p + d * (h - top - 0.12)
        return p
    hands = {}
    for s, side in ((1, 'Right'), (-1, 'Left')):
        sh = cu + rt_u * (1.48 * s) + up_u * 0.55
        wrist = limb([], sh, [('UA', side + 'Arm', side + 'ForeArm', 1.2, 0.42), ('LA', side + 'ForeArm', side + 'Hand', LIMB['LA'], 0.12)], back)
        dh = _n(P[side + 'HandMiddle1'] - P[side + 'Hand'])
        placed.append(('HA', _frame(-dh, back), wrist + dh * 0.16))
        hands[side] = (wrist, _n(P[side + 'Hand'] - P[side + 'ForeArm']))
        hip = cl + rt_l * (0.5 * s) - up_l * 0.18
        ankle = limb([], hip, [('UL', side + 'UpLeg', side + 'Leg', 1.25, 0.12), ('LL', side + 'Leg', side + 'Foot', LIMB['LL'], 0.1)], back_l)
        toe = P[side + 'ToeBase'] - P[side + 'Foot']; toe = _n(Vector((toe.x, 0, toe.z)))
        placed.append(('FT', _frame(Vector((0, 1, 0)), -toe), ankle + toe * 0.28 + Vector((0, -0.12, 0))))
    if torch:
        # a flashlight in the hand that reaches furthest forward, along its forearm (a light, not a weapon: the mode's rule)
        side = max(hands, key=lambda k: hands[k][0].dot(fwd))
        wr, da = hands[side]
        placed.append(('TB', _frame(-da, back), wr + da * 0.5))
        placed.append(('TH', _frame(-da, back), wr + da * 1.12))
    # the floor: the lowest corner of any part on y = 0
    low = 1e9
    for key, F, c in placed:
        for v in parts[key].vertices:
            low = min(low, (F @ v.co + c).y)
    turn = Matrix.Rotation(-yaw, 3, 'Y')  # (Roblox yaw about +y; Blender's Z turn of `yaw` is this after the axis swap)
    obs = []
    for key, F, c in placed:
        if key in skip_parts or (cfg.get('blocky') and key in ('FT', 'HA')): continue
        Rb = _C @ (turn @ F)
        cb = _C @ (turn @ (c - Vector((0, low, 0))))
        o = bpy.data.objects.new('r15_' + key, parts[key])
        M4 = Rb.to_4x4(); M4.translation = cb + Vector((x, y, 0))
        o.matrix_world = M4
        coll.objects.link(o)
        # (the part meshes are shared by every avatar: the material goes on the object, or the last one set wins)
        if not parts[key].materials: parts[key].materials.append(M_CROWD)
        o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = mat.get(TONE.get(key), mat['skin']) if isinstance(mat, dict) else mat
        obs.append(o)
        if key == 'TH' and tag: targets[tag] = [o]
        if key == 'HD' and cfg.get('hair', True):
            # hair: a block over the top and the back of the head (a Roblox avatar reads by its hair as much as its face)
            ho = bpy.data.objects.new('r15_HR', parts['HR'])
            Mhair = M4 @ Matrix.Translation((0, 0.52, 0.08))
            ho.matrix_world = Mhair; coll.objects.link(ho)
            if not parts['HR'].materials: parts['HR'].materials.append(M_CROWD)
            ho.material_slots[0].link = 'OBJECT'; ho.material_slots[0].material = hair_mat or mat
            obs.append(ho)
        if key == 'HD' and face:
            # the face: two eyes and a smile, flat on the head's front (no lines)
            fm = face_mat or M_SLOT
            Mh = M4.copy()
            def facebox(nm, x0, y0, x1, y1):
                me = boxmesh(nm, x0, y0, -0.67, x1, y1, -0.5)
                # (boxmesh builds in Blender axes x, y, z: here x, y = up, z = back - remapped)
                for v in me.vertices: v.co = Vector((v.co.x, v.co.y, v.co.z))
                fo = bpy.data.objects.new(nm, me); fo.matrix_world = Mh; decal.objects.link(fo); setmat(fo, fm)
                return fo
            fk = cfg.get('face_k', 1.0)  # (bigger features read from above and at a small size)
            fst = face_style or cfg.get('mouth', 'smile')
            if fst in ('nervous', 'squint'):
                # (round 5: the two figures shared one grin - the hider wide-eyed with a short flat mouth, the seeker squinting)
                def fmesh(nm, vs_):
                    n_ = len(vs_) // 2
                    fs_ = [tuple(range(n_ - 1, -1, -1)), tuple(range(n_, 2 * n_))] + [(q, (q + 1) % n_, n_ + (q + 1) % n_, n_ + q) for q in range(n_)]
                    me_ = bpy.data.meshes.new(nm); me_.from_pydata(vs_, [], fs_); me_.update()
                    fo_ = bpy.data.objects.new(nm, me_); fo_.matrix_world = Mh; decal.objects.link(fo_); setmat(fo_, fm)
                def oval(cx, cy, rx, ry, n_=14):
                    return [(cx + rx * math.cos(2 * math.pi * q / n_), cy + ry * math.sin(2 * math.pi * q / n_), zz) for zz in (-0.67, -0.5) for q in range(n_)]
                ey = cfg.get('eye_y', 0.17)
                for ex in (-0.21, 0.21):
                    if fst == 'nervous':
                        fmesh('eye', oval(ex, ey, 0.075 * fk, 0.135 * fk))
                        if cfg.get('eye_glint', True):
                            gv = oval(ex + 0.025 * fk, ey + 0.05 * fk, 0.024 * fk, 0.03 * fk, 10)
                            gv = [(a, b, c - 0.02) for (a, b, c) in gv]
                            fmesh_ = gv; n_ = len(fmesh_) // 2
                            fs_ = [tuple(range(n_ - 1, -1, -1)), tuple(range(n_, 2 * n_))] + [(q, (q + 1) % n_, n_ + (q + 1) % n_, n_ + q) for q in range(n_)]
                            me_ = bpy.data.meshes.new('glint'); me_.from_pydata(fmesh_, [], fs_); me_.update()
                            go_ = bpy.data.objects.new('glint', me_); go_.matrix_world = Mh; decal.objects.link(go_); setmat(go_, M_LEG)
                    else:
                        fmesh('eye', oval(ex, ey - 0.03, 0.095 * fk, 0.04 * fk))
                if fst == 'nervous':
                    my_ = cfg.get('smile_y', 0.02) - cfg.get('mouth_drop', 0.16)
                    facebox('mouth', -0.09 * fk, my_ - 0.02 * fk, 0.09 * fk, my_ + 0.02 * fk)
                return_face = True
            else:
                return_face = False
            for ex in ((-0.2, 0.2) if not return_face else ()):
                # (classic eyes: small upright ovals - round 1's big squares read as a skull, and as "U U")
                n_ = 12; rx_, ry_ = 0.065 * fk, 0.12 * fk; cy_ = cfg.get('eye_y', 0.17)
                vs_ = [(ex + rx_ * math.cos(2 * math.pi * q / n_), cy_ + ry_ * math.sin(2 * math.pi * q / n_), zz) for zz in (-0.67, -0.5) for q in range(n_)]
                fs_ = [tuple(range(n_ - 1, -1, -1)), tuple(range(n_, 2 * n_))] + [(q, (q + 1) % n_, n_ + (q + 1) % n_, n_ + q) for q in range(n_)]
                me_ = bpy.data.meshes.new('eye'); me_.from_pydata(vs_, [], fs_); me_.update()
                fo_ = bpy.data.objects.new('eye', me_); fo_.matrix_world = Mh; decal.objects.link(fo_); setmat(fo_, fm)
            if cfg.get('mouth') == 'gasp':
                # (a worried face: a small filled oval mouth under the eyes)
                n_ = 14; rx_, ry_ = 0.075 * fk, 0.06 * fk; cy_ = cfg.get('mouth_y', -0.12)
                vs_ = [(rx_ * math.cos(2 * math.pi * q / n_), cy_ + ry_ * math.sin(2 * math.pi * q / n_), zz) for zz in (-0.67, -0.5) for q in range(n_)]
                fs_ = [tuple(range(n_ - 1, -1, -1)), tuple(range(n_, 2 * n_))] + [(q, (q + 1) % n_, n_ + (q + 1) % n_, n_ + q) for q in range(n_)]
                me_ = bpy.data.meshes.new('mouth'); me_.from_pydata(vs_, [], fs_); me_.update()
                fo_ = bpy.data.objects.new('mouth', me_); fo_.matrix_world = Mh; decal.objects.link(fo_); setmat(fo_, fm)
            if not return_face and cfg.get('mouth', 'smile') == 'smile' and cfg.get('smile_arc'):
                rr = 0.27 * min(fk, 1.15)
                ao = bpy.data.objects.new('smile', arc_strip('smile', cfg.get('smile_y', 0.02), rr, cfg.get('smile_w', 0.035) * fk, 205, 335))
                ao.matrix_world = Mh; decal.objects.link(ao); setmat(ao, fm)
            for k in (range(7) if (not return_face and cfg.get('mouth', 'smile') == 'smile' and not cfg.get('smile_arc')) else ()):
                a0 = math.radians(205 + k * 18.5); a1 = math.radians(205 + (k + 1) * 18.5)
                rr = 0.27 * min(fk, 1.15)
                sy_ = cfg.get('smile_y', 0.02)
                ax, ay = rr * math.cos(a0), sy_ + rr * math.sin(a0)
                bx, by = rr * math.cos(a1), sy_ + rr * math.sin(a1)
                w_ = cfg.get('smile_w', 0.035) * fk  # (round 4: at 0.035 the smile read as a dark slab)
                facebox('smile', min(ax, bx) - w_, min(ay, by) - w_, max(ax, bx) + w_, max(ay, by) + w_)
    return obs


# ---------------------------------------------------------------- the kit's disguises (tools/roblox/hunt_propgun.py)
bpy.ops.import_scene.gltf(filepath=cfg['kit'])
KIT = {}
for o in list(bpy.context.scene.objects):
    if o.type != 'MESH' or '__' not in o.name: continue
    key = o.name.split('__')[0].rstrip('0123456789')
    KIT.setdefault(key, []).append(o)
for kind, path in cfg.get('furn', {}).items():
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    for o in bpy.data.objects:
        if o not in before and o.type == 'MESH': KIT.setdefault('furn_' + kind, []).append(o)
for obs in KIT.values():
    for o in obs:
        for c in o.users_collection: c.objects.unlink(o)


SKIP = cfg.get('skip_parts', ['neon'])  # (the lamp's bulb ring read as a letter from above)


def prop(key, x, y, yaw, z=0.0, coll=None, mat=None, tilt=0.0, skip=(), hull=False):
    coll = coll or crowd; mat = mat or M_CROWD
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'Y')
    out = []
    for src in KIT[key]:
        if any(s in src.name for s in SKIP) or any(s in src.name for s in skip): continue
        me = src.data.copy()
        trim = cfg.get('trim', {}).get(src.name.split('__')[0])
        if trim is not None:
            # (the lamp's pole top above the shade read as a letter from above: cut away)
            import bmesh
            bm = bmesh.new(); bm.from_mesh(me)
            mw = src.matrix_world
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if min((mw @ v.co).z for v in f.verts) > trim], context='FACES')
            bm.to_mesh(me); bm.free()
        if key in cfg.get('flat_props', ['hpg_box']):
            # (round 4: the kit box's faces are two not-quite-flat triangles, and the fold between them read as a crease
            # across the hider's face: near-flat edges dissolved, each side one flat face)
            import bmesh
            bm = bmesh.new(); bm.from_mesh(me)
            bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(3), verts=bm.verts, edges=bm.edges)
            # (and one triangle of the kit box's front faces inward: its edge drew as a silhouette, its side took dots)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(me); bm.free()
        # (the real cause, 4 Dec: the glTF import's custom split normals override flat shading - the box's faces shaded
        # smooth, a gradient across the front that the halftone threshold cut diagonally; cleared on every copy)
        if getattr(me, 'has_custom_normals', False):
            tmp = bpy.data.objects.new('tmpn', me); sc.collection.objects.link(tmp)
            with bpy.context.temp_override(object=tmp, active_object=tmp, selected_objects=[tmp], selected_editable_objects=[tmp]):
                bpy.ops.mesh.customdata_custom_splitnormals_clear()
            bpy.data.objects.remove(tmp, do_unlink=True)
        if hull:
            # (4 Dec: the fused kit box has a face inside it meeting the front at a sharp angle - Freestyle drew it as a
            # crease across the hider's face. The hider's copy is the convex hull of the same vertices: same size and
            # chamfers, nothing inside; its lid seam goes back on as a flat strip)
            import bmesh
            bm = bmesh.new(); bm.from_mesh(me)
            res = bmesh.ops.convex_hull(bm, input=bm.verts)
            bmesh.ops.delete(bm, geom=res.get('geom_interior', []) + res.get('geom_unused', []), context='VERTS')
            bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(2), verts=bm.verts, edges=bm.edges)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(key, me)
        o.matrix_world = M @ src.matrix_world
        coll.objects.link(o)
        setmat(o, mat)
        for p in o.data.polygons: p.use_smooth = key in cfg.get('smooth_props', ['hpg_bin', 'hpg_stool', 'hpg_floorlamp', 'hpg_plant', 'furn_beanbag'])
        out.append(o)
    return out


# ---------------------------------------------------------------- THE HOUSE, a line-art silhouette behind (optional)
def prism(name, x0, x1, y0, y1, z0, z1):
    """a gable roof along x: ridge at the middle of y, from z0 (eaves) to z1 (ridge)"""
    me = bpy.data.meshes.new(name)
    ym = (y0 + y1) / 2
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, ym, z1), (x1, ym, z1)]
    f = [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)]
    me.from_pydata(v, [], f); me.update()
    return me


if cfg.get('house'):
    hx, hy = cfg['house']['at']; hw, hd, hh, rh = cfg['house'].get('size', (60, 20, 14, 11))
    Mh = Matrix.Translation((hx, hy, 0)) @ Matrix.Rotation(math.radians(cfg['house'].get('yaw', 0)), 4, 'Z')
    hm = M_CROWD
    place(boxmesh('hbody', -hw / 2, -hd / 2, 0, hw / 2, hd / 2, hh), crowd, hm, Mh, 'house')
    place(prism('hroof', -hw / 2 - 1.5, hw / 2 + 1.5, -hd / 2 - 1.5, hd / 2 + 1.5, hh, hh + rh), crowd, hm, Mh, 'roof')
    place(boxmesh('chim', hw * 0.22, -1.5, hh + rh * 0.3, hw * 0.22 + 3, 1.5, hh + rh + 3), crowd, hm, Mh, 'chimney')
    for (wx, wz, ww, wh) in cfg['house'].get('windows', [(-20, 6, 5, 4.5), (-8, 6, 5, 4.5), (8, 6, 5, 4.5), (20, 6, 5, 4.5)]):
        place(boxmesh('win', wx - ww / 2, -hd / 2 - 0.3, wz, wx + ww / 2, -hd / 2, wz + wh), crowd, hm, Mh, 'window')
    dw = cfg['house'].get('door', (0, 4, 8))
    place(boxmesh('door', dw[0] - dw[1] / 2, -hd / 2 - 0.3, 0, dw[0] + dw[1] / 2, -hd / 2, dw[2]), crowd, hm, Mh, 'door')

# ---------------------------------------------------------------- the crowd
targets = {}
groups = []
contacts = []
for it in cfg['items']:
    kind = it['kind']; x, y = it.get('at', (0.0, 0.0)); yaw = math.radians(it.get('yaw', 0))
    if kind == 'body':
        groups.append(body(x, y, yaw, pose=({k: (math.radians(a), pz) for k, (a, pz) in it['pose'].items()} if it.get('pose') else None)))
    elif kind == 'hider':
        # the disguise lifted off the floor, two block feet under it, one a step ahead
        lift = it.get('lift', 0.75)
        obs = prop(it['prop'], x, y, yaw, z=lift, coll=single, mat=M_SINGLE, tilt=math.radians(it.get('tilt', 0)), skip=it.get('skip', ()), hull=it.get('hull', False))
        if it.get('hull') and it.get('seam'):
            sw_, top_ = it['seam']  # the lid seam: its width, the box's top height
            Ms = Matrix.Translation((x, y, lift)) @ Matrix.Rotation(yaw, 4, 'Z')
            place(boxmesh('seam', -sw_ / 2, -it.get('half', 1.75) + 0.15, top_, sw_ / 2, it.get('half', 1.75) - 0.15, top_ + 0.03), decal, M_SLOT, Ms, 'seam')
        M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(yaw, 4, 'Z')
        # (two short R6 legs under the box's front edge - from above, the box's front face covers anything further in -
        # one a step ahead: the box is walking)
        half = it.get('half', 1.75)  # the box's half depth
        legh = lift + 0.5
        lw = it.get('legw', 0.75)  # (a clear gap between the legs: they read as two at a small size)
        fl = boxmesh('legL', -0.15 - lw, -0.45, 0, -0.15, 0.45, legh)
        fr = boxmesh('legR', 0.15, -0.45, 0, 0.15 + lw, 0.45, legh)
        s0, s1 = it.get('step', (0.0, 0.55))
        stepA = math.radians(it.get('stride', 14))
        ly = it.get('under', -half + 0.5)
        Ma = M @ Matrix.Translation((0, ly - s0, 0))
        Mb = M @ Matrix.Translation((0, ly - s1, legh)) @ Matrix.Rotation(stepA, 4, 'X') @ Matrix.Translation((0, 0, -legh))
        contacts.append((x, y, it.get('contact', (2.1, 1.6))))
        LM = M_SINGLE if it.get('legs_shaded') else M_LEG
        a = place(fl, single, LM, Ma, 'legL')
        b = place(fr, single, LM, Mb, 'legR')
        extra = [a, b]
        if it.get('slot'):
            # a peek slot in the box's front face, two eyes in it (the box's own hand-hole, held up to look out)
            sw, sh, sz = it['slot']  # width, height, height of its middle above the box's base
            Mf = Matrix.Translation((x, y, lift)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(math.radians(it.get('tilt', 0)), 4, 'Y')
            extra.append(place(boxmesh('slot', -sw / 2, -half - 0.06, sz - sh / 2, sw / 2, -half + 0.2, sz + sh / 2), single, M_SLOT, Mf, 'slot'))
            ew = it.get('eye', 0.32)
            for ex in (-sw * 0.22, sw * 0.22):
                extra.append(place(boxmesh('eye', ex - ew / 2, -half - 0.1, sz - ew * 0.7, ex + ew / 2, -half + 0.1, sz + ew * 0.7), single, M_LEG, Mf, 'eye'))
        if it.get('eyes'):
            bw, bh, bz, ew, eh, pw, ph, pdx = it['eyes']
            Mf = Matrix.Translation((x, y, lift)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(math.radians(it.get('tilt', 0)), 4, 'Y')
            extra.append(place(boxmesh('band', -bw / 2, -half - 0.02, bz - bh / 2, bw / 2, -half + 0.2, bz + bh / 2), decal, M_SLOT, Mf, 'band'))
            for ex in (-bw * 0.24, bw * 0.24):
                extra.append(place(boxmesh('eye', ex - ew / 2, -half - 0.04, bz - eh / 2, ex + ew / 2, -half + 0.1, bz + eh / 2), decal, M_LEG, Mf, 'eye'))
                px = ex + pdx
                extra.append(place(boxmesh('pupil', px - pw / 2, -half - 0.06, bz - ph / 2, px + pw / 2, -half + 0.1, bz + ph / 2), decal, M_SLOT, Mf, 'pupil'))
        targets[it.get('name', 'hider')] = obs + [a, b]
        groups.append(obs + extra)
        continue
    elif kind == 'seeker':
        # the hunter, seen from behind, a flashlight held out at the hider (a light, not a weapon: the mode's rule)
        arm = math.radians(it.get('arm', 80))
        obs = body(x, y, yaw, pose={'armR': (arm, 4.0)})
        M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Translation((1.5, 0, 4.0)) @ Matrix.Rotation(arm, 4, 'X')
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.32, depth=1.6, location=(0, 0, 0))
        fo = bpy.context.active_object; fme = fo.data; bpy.data.objects.remove(fo, do_unlink=True)
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.55, radius2=0.34, depth=0.5, location=(0, 0, 0))
        ho = bpy.context.active_object; hme = ho.data; bpy.data.objects.remove(ho, do_unlink=True)
        obs.append(place(fme, crowd, M_CROWD, M @ Matrix.Translation((0, 0, -2.3)), 'torch'))
        obs.append(place(hme, crowd, M_CROWD, M @ Matrix.Translation((0, 0, -3.25)) @ Matrix.Rotation(math.pi, 4, 'X'), 'torchhead'))
        groups.append(obs)
        continue
    elif kind == 'pool':
        # the flashlight's pool on the floor round the hider: dense pale dots, the light's own halftone
        rx, ry = it.get('r', (4.5, 3.4))
        n = 48
        vs = [(rx * math.cos(2 * math.pi * k / n), ry * math.sin(2 * math.pi * k / n), 0.01) for k in range(n)]
        me = bpy.data.meshes.new('pool'); me.from_pydata(vs, [], [tuple(range(n))]); me.update()
        po = bpy.data.objects.new('pool', me); flat.objects.link(po); po.location = (x, y, 0)
        if it.get('name'): targets[it['name']] = [po]
        if it.get('soft'):
            m = toon('poolsoft', BLUE, lin(cfg['col'].get('pool', 'dde3ff')), CELLS, thr=9.0, rmin=0.0, rmax=it.get('dot', 0.45))
            nt = m.node_tree
            mr = next(nd for nd in nt.nodes if nd.bl_idname == 'ShaderNodeMapRange')
            tc = nt.nodes.new('ShaderNodeTexCoord'); sepo = nt.nodes.new('ShaderNodeSeparateXYZ')
            nt.links.new(tc.outputs['Object'], sepo.inputs[0])
            ux = nt.nodes.new('ShaderNodeMath'); ux.operation = 'DIVIDE'; ux.inputs[1].default_value = rx
            uy = nt.nodes.new('ShaderNodeMath'); uy.operation = 'DIVIDE'; uy.inputs[1].default_value = ry
            nt.links.new(sepo.outputs['X'], ux.inputs[0]); nt.links.new(sepo.outputs['Y'], uy.inputs[0])
            cv = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(ux.outputs[0], cv.inputs['X']); nt.links.new(uy.outputs[0], cv.inputs['Y'])
            ln2 = nt.nodes.new('ShaderNodeVectorMath'); ln2.operation = 'LENGTH'; nt.links.new(cv.outputs[0], ln2.inputs[0])
            for l in list(mr.inputs['Value'].links): nt.links.remove(l)
            nt.links.new(ln2.outputs['Value'], mr.inputs['Value'])
            mr.inputs['From Min'].default_value = it.get('core', 0.25); mr.inputs['From Max'].default_value = 1.0
            mr.inputs['To Min'].default_value = it.get('dot', 0.45); mr.inputs['To Max'].default_value = 0.0
            setmat(po, m)
        else:
            setmat(po, flatmat('pool', lin(it['flat'])) if it.get('flat') else toon('pool', BLUE, lin(cfg['col'].get('pool', 'b9c5ff')), CELLS, thr=9.0, rmin=it.get('dot', 0.36), rmax=it.get('dot', 0.36)))
        continue
    elif kind == 'avatar':
        hero = it.get('hero', False)
        sk = it.get('seeker') and SEEK_T
        h2 = it.get('hider2') and H2_T
        obs = avatar(it['clip'], it.get('frame'), x, y, yaw, single if (hero or h2) else seekc if sk else crowd, (HERO_T or M_SINGLE) if hero else H2_T if h2 else SEEK_T if sk else (CROWD_T or M_CROWD),
                     face_mat=M_HDARK if (hero or sk or h2) else M_FACE, face=it.get('face', True) and not cfg.get('no_faces'), hair_mat=M_HHAIR if hero else M_HAIR,
                     torch=it.get('torch', False), tag=it.get('torch_name'), skip_parts=it.get('skip_parts', cfg.get('avatar_skip', [])), face_style=it.get('face_style'))
        if it.get('name'): targets[it['name']] = obs
        groups.append(obs)
        continue
    elif kind == 'wall':
        # a wall run from a to b (a room, not a void): its own thickness and height, an optional doorway gap with a lintel
        (ax_, ay_), (bx_, by_) = it['a'], it['b']; th_ = it.get('th', 0.6); hh_ = it.get('h', 8.0)
        L_ = math.hypot(bx_ - ax_, by_ - ay_); ang_ = math.atan2(by_ - ay_, bx_ - ax_)
        M = Matrix.Translation((ax_, ay_, 0)) @ Matrix.Rotation(ang_, 4, 'Z')
        segs_ = [(0.0, L_, 0.0, hh_)]
        if it.get('door'):
            d0, d1, dh = it['door']  # along the run: start, end; the opening's height
            segs_ = [(0.0, d0, 0.0, hh_), (d1, L_, 0.0, hh_), (d0, d1, dh, hh_)]
        wobs = [place(boxmesh('wall', s0, -th_ / 2, z0, s1, th_ / 2, z1), crowd, M_CROWD, M, 'wall') for (s0, s1, z0, z1) in segs_]
        groups.append(wobs)
        continue
    elif kind == 'rug':
        # a flat rug under the seats (a room, not a floor): a thin slab, the crowd's lines round it
        rw, rd = it.get('size', (16.0, 10.0))
        M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(yaw, 4, 'Z')
        place(boxmesh('rug', -rw / 2, -rd / 2, 0.0, rw / 2, rd / 2, 0.005), crowd, M_CROWD, M, 'rug')  # (under the pool and the shadows' heights)
        continue
    elif kind == 'decoy':
        obs = prop(it['prop'], x, y, yaw, coll=single, mat=M_SINGLE)
        if it.get('name'): targets[it['name']] = obs
        groups.append(obs)
    else:
        obs = prop(kind, x, y, yaw)
        if it.get('name'): targets[it['name']] = obs
        groups.append(obs)

# the cast shadows: each group's box corners pushed down the light onto the floor, their outline (convex hull) a flat
# polygon of dots - the shaded side's halftone, always on; no lines


def hull(pts):
    pts = sorted(set(pts))
    if len(pts) < 3: return pts
    def cross(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0: hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


M_SHADOW = toon('shadow', BLUE, DOT, CELLS, thr=9.0, rmin=cfg.get('shadow_r', 0.3), rmax=cfg.get('shadow_r', 0.3))
SDIR = Vector(cfg.get('shadow_light', cfg.get('light', (-0.6, -0.35, 0.72)))).normalized()
for (cx, cy, (crx, cry)) in contacts:
    n = 40
    vs = [(cx + crx * math.cos(2 * math.pi * k / n), cy + cry * math.sin(2 * math.pi * k / n), 0.015) for k in range(n)]
    me = bpy.data.meshes.new('contact'); me.from_pydata(vs, [], [tuple(range(n))]); me.update()
    co_ = bpy.data.objects.new('contact', me); flat.objects.link(co_); setmat(co_, M_SHADOW)
if cfg.get('shadows', True):
    sh = bpy.data.collections.new('Shadows'); sc.collection.children.link(sh)
    for obs in groups:
        for o in obs:  # one hull per piece: a body's limbs and head each throw their own
            pts = []
            for c in o.bound_box:
                p = o.matrix_world @ Vector(c)
                q = p - SDIR * (max(p.z, 0.0) / SDIR.z)
                pts.append((round(q.x, 4), round(q.y, 4)))
            hp = hull(pts)
            if len(hp) < 3: continue
            me = bpy.data.meshes.new('sh')
            me.from_pydata([(u, v, 0.02) for (u, v) in hp], [], [tuple(range(len(hp)))]); me.update()
            so = bpy.data.objects.new('sh', me); sh.objects.link(so); setmat(so, M_SHADOW)

# ---------------------------------------------------------------- the camera
cam = bpy.data.cameras.new('cam'); cam.lens = cfg['lens']; cam.clip_start = 0.5; cam.clip_end = 2000
co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
tgt = Vector(cfg['look']); el = math.radians(cfg['elev']); az = math.radians(cfg.get('azim', 0)); dist = cfg['dist']
pos = tgt + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * dist
co.location = pos
d = (tgt - pos).normalized()
co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
co.rotation_euler.rotate_axis('Z', math.radians(cfg.get('roll', 0)))
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
if cfg.get('shift'): cam.shift_x, cam.shift_y = cfg['shift']
bpy.context.view_layer.update()

# ---------------------------------------------------------------- the brackets: flat yellow on a plane in front of the camera
fr = cam.view_frame(scene=sc)  # top right, bottom right, bottom left, top left (camera space, at the frame's depth)
zf = fr[0].z
left, right, top, bot = fr[2].x, fr[0].x, fr[0].y, fr[1].y
PX = (right - left) / W


def to_local(u, v):
    return Vector((left + (right - left) * u, bot + (top - bot) * v, zf))


def rect_of(obs, pad):
    us, vs = [], []
    for o in obs:
        for c in o.bound_box:
            p = world_to_camera_view(sc, co, o.matrix_world @ Vector(c))
            us.append(p.x); vs.append(p.y)
    u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)
    du, dv = (u1 - u0) * pad, (v1 - v0) * pad
    return u0 - du, u1 + du, v0 - dv, v1 + dv


verts, faces = [], []


def quad(u0, v0, u1, v1):  # a screen-space rectangle, in pixels
    i = len(verts)
    for (u, v) in ((u0, v0), (u1, v0), (u1, v1), (u0, v1)):
        verts.append(to_local(u / W, v / H))
    faces.append((i, i + 1, i + 2, i + 3))


def bracket(r, arm_px, th_px, plus):
    u0, u1, v0, v1 = r[0] * W, r[1] * W, r[2] * H, r[3] * H
    t = th_px
    for (cx, cy, sx, sy) in ((u0, v0, 1, 1), (u1, v0, -1, 1), (u1, v1, -1, -1), (u0, v1, 1, -1)):
        quad(min(cx, cx + sx * arm_px), min(cy, cy + sy * t), max(cx, cx + sx * arm_px), max(cy, cy + sy * t))
        quad(min(cx, cx + sx * t), min(cy, cy + sy * arm_px), max(cx, cx + sx * t), max(cy, cy + sy * arm_px))
    for (pu, pv, s) in plus:  # small + marks (u, v in 0..1 of the bracket), s px
        cx, cy = u0 + (u1 - u0) * pu, v0 + (v1 - v0) * pv
        quad(cx - s / 2, cy - t / 2, cx + s / 2, cy + t / 2)
        quad(cx - t / 2, cy - s / 2, cx + t / 2, cy + s / 2)


for b in cfg.get('brackets', []):
    tg = b['target']
    r = rect_of(sum((targets[n] for n in tg), []) if isinstance(tg, list) else targets[tg], b.get('pad', 0.12))
    if b.get('square'):
        cu, cv = (r[0] + r[1]) / 2, (r[2] + r[3]) / 2
        hw = max((r[1] - r[0]) * W, (r[3] - r[2]) * H) / 2
        r = (cu - hw / W, cu + hw / W, cv - hw / H, cv + hw / H)
    bracket(r, b.get('arm', 40), b.get('th', 6), b.get('plus', []))
for p in cfg.get('marks', []):  # loose + marks (u, v in 0..1 of the frame)
    cx, cy, s, t = p[0] * W, p[1] * H, p[2], p[3]
    quad(cx - s / 2, cy - t / 2, cx + s / 2, cy + t / 2)
    quad(cx - t / 2, cy - s / 2, cx + t / 2, cy + s / 2)
if verts:
    me = bpy.data.meshes.new('brackets'); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    bo = bpy.data.objects.new('brackets', me); flat.objects.link(bo); setmat(bo, M_YEL)
    BRACKETS = bo
    bo.parent = co; bo.matrix_parent_inverse = Matrix.Identity(4); bo.matrix_basis = Matrix.Identity(4)
    bo.location = (0, 0, 0)
    # (slightly toward the camera from the frame's depth, still past clip start)
    s = 0.98
    bo.scale = (s, s, s)

# ---------------------------------------------------------------- the world, the lines, the render
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = BLUE
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.0
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'; sc.cycles.samples = cfg.get('samples', 6); sc.cycles.use_denoising = False
sc.cycles.max_bounces = 0
sc.render.filter_size = cfg.get('filter', 1.0)
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
sc.render.use_freestyle = True
sc.render.line_thickness_mode = 'ABSOLUTE'
vl = sc.view_layers[0]; vl.use_freestyle = True
fs = vl.freestyle_settings
fs.crease_angle = math.radians(cfg.get('crease', 140))
for ls in list(fs.linesets): fs.linesets.remove(ls)


DNEAR, DFAR = cfg.get('depth', (cfg['dist'] * 0.7, cfg['dist'] * 1.6))


def lineset(name, coll, col, th, outline=True):
    """outline: silhouettes, borders, outer contours (heavy); else the creases inside a shape (light)"""
    ls = fs.linesets.new(name)
    ls.select_by_visibility = True; ls.visibility = 'VISIBLE'
    ls.select_by_edge_types = True
    ls.select_silhouette = outline; ls.select_border = cfg.get('borders', False); ls.select_external_contour = False  # (round 5: the kit box's open seam drew a diagonal across the hider's face)
    ls.select_crease = not outline
    ls.select_by_collection = True; ls.collection = coll; ls.collection_negation = 'INCLUSIVE'
    st = bpy.data.linestyles.new(name); ls.linestyle = st
    st.color = col[:3]; st.thickness = th; st.caps = 'ROUND'
    if cfg.get('stroke_min'):
        # (round 5: short stray strokes read as render noise off the arms' edges)
        st.use_length_min = True; st.length_min = cfg['stroke_min']
    st.use_chaining = True
    # (thinner further off: the near figures carry the weight, the back rows recede)
    m = st.thickness_modifiers.new('depth', 'DISTANCE_FROM_CAMERA')
    m.blend = 'MULTIPLY'; m.range_min = DNEAR; m.range_max = DFAR; m.value_min = 1.0; m.value_max = cfg.get('far_k', 0.55)
    return ls


LT = cfg.get('line_px', 3.0); LTS = cfg.get('line_px_single', LT)
lineset('crowd_o', crowd, LINEW, LT * cfg.get('outline_k', 1.35))
lineset('crowd_c', crowd, LINEW, LT * cfg.get('crease_k', 0.7), outline=False)
lineset('single_o', single, LINEB, LTS * cfg.get('outline_k', 1.35))
lineset('single_c', single, LINEB, LTS * cfg.get('crease_k', 0.7), outline=False)
if seekc.objects:
    SL = lin(cfg['col'].get('seek_line', cfg['col']['line']))
    lineset('seek_o', seekc, SL, LT * cfg.get('outline_k', 1.35) * cfg.get('seek_k', 1.15))
    if cfg.get('seek_crease', True): lineset('seek_c', seekc, SL, LT * cfg.get('crease_k', 0.7), outline=False)
sc.render.image_settings.file_format = 'PNG'
if cfg.get('debug_normals'):
    dm = bpy.data.materials.new('dbg'); dm.use_nodes = True; nt = dm.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    o_ = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); g_ = nt.nodes.new('ShaderNodeNewGeometry')
    vm = nt.nodes.new('ShaderNodeVectorMath'); vm.operation = 'MULTIPLY_ADD'; vm.inputs[1].default_value = (0.5, 0.5, 0.5); vm.inputs[2].default_value = (0.5, 0.5, 0.5)
    nt.links.new(g_.outputs['Normal'], vm.inputs[0]); nt.links.new(vm.outputs[0], em.inputs['Color']); nt.links.new(em.outputs[0], o_.inputs['Surface'])
    for o in sc.objects:
        if o.type == 'MESH' and o.data.materials: o.data.materials.clear(); o.data.materials.append(dm)
    sc.render.use_freestyle = False
beam = None
BR = globals().get('BRACKETS')
if cfg.get('beam'):
    bm_ = cfg['beam']
    tr = rect_of(sum((targets[n] for n in bm_['target']), []) if isinstance(bm_['target'], list) else targets[bm_['target']], 0.0)
    u1 = (tr[0] + tr[1]) / 2 + bm_.get('off', (0, 0))[0]; v1 = (tr[2] + tr[3]) / 2 + bm_.get('off', (0, 0))[1]
    if bm_.get('end'): u1, v1 = bm_['end']  # (the icon: the beam's far end placed in the frame, on the sofa's arm)
    if bm_.get('from_obj'):
        fr_ = rect_of(targets[bm_['from_obj']], 0.0); bm_['from'] = [(fr_[0] + fr_[1]) / 2, (fr_[2] + fr_[3]) / 2]
    p0 = Vector((bm_['from'][0] * W, bm_['from'][1] * H)); p1 = Vector((u1 * W, v1 * H))
    dvec = (p1 - p0).normalized(); nrm = Vector((-dvec.y, dvec.x))
    w0, w1 = bm_.get('w0', 30) / 2, bm_.get('w1', 300) / 2
    pts = [p0 + nrm * w0, p0 - nrm * w0]
    for k in range(17):  # the far end rounded: a half ellipse past p1
        a = math.pi / 2 - math.pi * k / 16
        pts.append(p1 + dvec * (w1 * 0.55 * math.cos(a)) - nrm * (w1 * math.sin(a)))
    vv = [to_local(q.x / W, q.y / H) for q in pts]
    me = bpy.data.meshes.new('beam'); me.from_pydata([tuple(v) for v in vv], [], [tuple(range(len(vv)))]); me.update()
    beam = bpy.data.objects.new('beam', me); flat.objects.link(beam)
    m = bpy.data.materials.new('beam'); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    o_ = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); tp = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = bm_.get('alpha', 0.3)
    em.inputs['Color'].default_value = lin(bm_.get('col', 'e6ebff'))
    nt.links.new(tp.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o_.inputs['Surface'])
    setmat(beam, m)
    beam.parent = co; beam.matrix_parent_inverse = Matrix.Identity(4); beam.matrix_basis = Matrix.Identity(4)
    beam.scale = (0.99, 0.99, 0.99)  # (behind the brackets: they are the lens's marks, the light is in the room)
    beam.hide_render = True
if BR is not None and beam is not None: BR.hide_render = True
base = OUT if beam is None else OUT[:-4] + '_base.png'
sc.render.filepath = base
bpy.ops.render.render(write_still=True)
if beam is not None:
    over = OUT[:-4] + '_beam.png'
    for o in sc.objects: o.hide_render = not (o is beam or o is BR)
    beam.hide_render = False
    if BR is not None: BR.hide_render = False
    sc.render.film_transparent = True; sc.render.use_freestyle = False
    sc.render.image_settings.color_mode = 'RGBA'
    sc.render.filepath = over
    bpy.ops.render.render(write_still=True)
    # laid over in the sequencer (alpha over), still Blender
    cs = bpy.data.scenes.new('comp')
    cs.render.resolution_x, cs.render.resolution_y, cs.render.resolution_percentage = W, H, 100
    cs.view_settings.view_transform = 'Standard'
    se = cs.sequence_editor_create()
    st = se.strips if hasattr(se, 'strips') else se.sequences
    a = st.new_image('base', base, 1, 1); b = st.new_image('beam', over, 2, 1)
    b.blend_type = 'ALPHA_OVER'
    cs.frame_start = cs.frame_end = 1
    cs.render.use_sequencer = True
    cs.render.image_settings.file_format = 'PNG'; cs.render.image_settings.color_mode = 'RGB'
    cs.render.filepath = OUT
    bpy.ops.render.render(write_still=True, scene=cs.name)
print('RENDERED', OUT)
