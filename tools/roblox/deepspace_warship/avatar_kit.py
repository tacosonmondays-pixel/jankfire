# R15 avatar from vault mocap joints (blocky Roblox limbs), lifted out of deepspace_animatic3.py so other films can share it.
# exec() it with sc (the scene) and MOCAP (the mocap JSON folder) defined. Poses are the clips' own frames, never hand-posed.
import bpy, bmesh, math, json, os
from mathutils import Vector, Matrix
def mat_simple(name, col, rough=0.6, metal=0.0, emit=None, ek=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = col + (1,); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    if emit: p.inputs['Emission Color'].default_value = emit + (1,); p.inputs['Emission Strength'].default_value = ek
    return m


_C = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))
CL = {}


def clip(name):
    if name not in CL: CL[name] = json.load(open(os.path.join(MOCAP, name + '.json')))['frames']
    return CL[name]


def _n(v):
    v = Vector(v); return v.normalized() if v.length > 1e-6 else Vector((0, 1, 0))


def _frame(up, back):
    up = _n(up); back = _n(back - up * back.dot(up)); rt = up.cross(back)
    return Matrix((rt, up, back)).transposed()


def rbox(name, w, h, d, r):
    bpy.ops.mesh.primitive_cube_add(size=1.0); o = bpy.context.active_object; o.scale = (w, d, h)
    bpy.ops.object.transform_apply(scale=True)
    b = o.modifiers.new('b', 'BEVEL'); b.width = r; b.segments = 3; b.limit_method = 'NONE'
    bpy.ops.object.modifier_apply(modifier='b'); bpy.ops.object.shade_smooth()
    me = o.data; me.name = name
    for v in me.vertices: v.co = Vector((v.co.x, v.co.z, v.co.y))
    me.update()
    for p in me.polygons: p.flip()
    bpy.data.objects.remove(o, do_unlink=True); return me


PARTS = {'LT': rbox('LT', 2.0, 0.5, 1.0, 0.08), 'UT': rbox('UT', 2.0, 1.6, 1.0, 0.08), 'UA': rbox('UA', 1.0, 1.2, 1.0, 0.08),
         'LA': rbox('LA', 1.0, 1.4, 1.0, 0.08), 'UL': rbox('UL', 1.0, 1.25, 1.0, 0.08), 'LL': rbox('LL', 1.0, 1.62, 1.0, 0.08),
         'HD': rbox('HD', 1.12, 1.1, 1.12, 0.3)}


def pose(clipname, fi):
    fr = clip(clipname); f = fr[int(fi) % len(fr)]
    P = {k: Vector(v) for k, v in f['pos'].items()}
    up_u = _n(P['Neck'] - P['Spine1']); up_l = _n(P['Spine'] - P['Hips'])
    rt = P['RightArm'] - P['LeftArm']; fwd = _n(up_u.cross(_n(rt - up_u * rt.dot(up_u)))); back = -fwd
    rtl = P['RightUpLeg'] - P['LeftUpLeg']; back_l = _n(_n(rtl - up_l * rtl.dot(up_l)).cross(up_l))
    Fl = _frame(up_l, back_l); Fu = _frame(up_u, back); placed = []
    cl = Vector((0, 0, 0)); placed.append(('LT', Fl, cl)); cu = cl + up_l * 0.25 + up_u * 0.8; placed.append(('UT', Fu, cu))
    neck = cl + up_l * 0.25 + up_u * 1.6
    hd = _n(P['HeadTop_End'] - P['Head']); hr = f['rot'].get('Head'); hf = _n([hr[i][1] for i in range(3)]) if hr else fwd
    hd = _n(hd - hf * hd.dot(hf)); placed.append(('HD', _frame(hd, -hf), neck + hd * 0.66))
    rt_u = Fu.col[0]; rt_l = Fl.col[0]
    for s, side in ((1, 'Right'), (-1, 'Left')):
        p = cu + rt_u * (1.48 * s) + up_u * 0.55
        for (key, a, b, h, top) in (('UA', side + 'Arm', side + 'ForeArm', 1.2, 0.42), ('LA', side + 'ForeArm', side + 'Hand', 1.4, 0.12)):
            d = _n(P[b] - P[a]); placed.append((key + side[0], key, _frame(-d, back), p + d * (h / 2 - top))); p = p + d * (h - top - 0.12)
        p = cl + rt_l * (0.5 * s) - up_l * 0.18
        for (key, a, b, h, top) in (('UL', side + 'UpLeg', side + 'Leg', 1.25, 0.12), ('LL', side + 'Leg', side + 'Foot', 1.62, 0.1)):
            d = _n(P[b] - P[a]); placed.append((key + side[0], key, _frame(-d, back_l), p + d * (h / 2 - top))); p = p + d * (h - top - 0.12)
    out = []
    for it in placed:
        if len(it) == 3: name, key, F, c = it[0], it[0], it[1], it[2]
        else: name, key, F, c = it
        out.append((name, key, F, c))
    low = min((F @ v.co + c).y for (_, key, F, c) in out for v in PARTS[key].vertices)
    return [(name, key, F, c - Vector((0, low, 0))) for (name, key, F, c) in out]


TONES = {'skin': (0.93, 0.94, 1.0), 'shirt': (0.93, 0.94, 1.0), 'pants': (0.43, 0.52, 1.0)}
TONE_OF = {'HD': 'skin', 'UA': 'skin', 'LA': 'skin', 'UT': 'shirt', 'LT': 'shirt', 'UL': 'pants', 'LL': 'pants'}


M_EYE = mat_simple('eye', (0.03, 0.03, 0.08), rough=0.5)


def face_mesh():
    me = bpy.data.meshes.new('face'); bm = bmesh.new()
    def disc(cx, cy, rx, ry, n=14):
        a = [bm.verts.new((cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n), -0.575)) for k in range(n)]
        bm.faces.new(a[::-1])
    disc(-0.2, 0.12, 0.08, 0.15); disc(0.2, 0.12, 0.08, 0.15)
    pts = [(0.25 * math.cos(math.radians(a)), -0.05 + 0.25 * math.sin(math.radians(a))) for a in range(205, 340, 15)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        nx, ny = -(y1 - y0), x1 - x0; l = math.hypot(nx, ny); nx, ny = nx / l * 0.035, ny / l * 0.035
        q = [bm.verts.new((x0 - nx, y0 - ny, -0.575)), bm.verts.new((x1 - nx, y1 - ny, -0.575)), bm.verts.new((x1 + nx, y1 + ny, -0.575)), bm.verts.new((x0 + nx, y0 + ny, -0.575))]
        bm.faces.new(q[::-1])
    bm.to_mesh(me); bm.free(); return me


FACE = face_mesh()


class Avatar:
    def __init__(self, name, tones, face=False):
        self.root = bpy.data.objects.new(name, None); sc.collection.objects.link(self.root)
        self.obs = {}
        mats = {k: mat_simple(name + k, v, rough=0.55) for k, v in tones.items()}
        for (pname, key, F, c) in pose('h_05_dune_breathing_idle', 0):
            o = bpy.data.objects.new(name + pname, PARTS[key]); sc.collection.objects.link(o); o.parent = self.root
            if not o.material_slots: o.data.materials.append(mats['skin']); o.material_slots[0].link = 'OBJECT'
            o.material_slots[0].material = mats[TONE_OF[key]]
            o.rotation_mode = 'QUATERNION'; self.obs[pname] = o
            if pname == 'HD' and face:
                fo = bpy.data.objects.new(name + 'face', FACE); sc.collection.objects.link(fo); fo.parent = o; fo.data.materials.append(M_EYE)

    def key(self, frame, clipname, fi, at, yaw_deg, visible=True):
        turn = Matrix.Rotation(-math.radians(yaw_deg), 3, 'Y')
        self.root.location = at; self.root.keyframe_insert('location', frame=frame)
        self.root.hide_render = not visible; self.root.keyframe_insert('hide_render', frame=frame)
        for (pname, key, F, c) in pose(clipname, fi):
            o = self.obs.get(pname)
            if o is None: continue
            R = (_C @ (turn @ F)); o.rotation_quaternion = R.to_quaternion(); o.location = _C @ (turn @ c)
            o.keyframe_insert('rotation_quaternion', frame=frame); o.keyframe_insert('location', frame=frame)
            o.hide_render = not visible; o.keyframe_insert('hide_render', frame=frame)

