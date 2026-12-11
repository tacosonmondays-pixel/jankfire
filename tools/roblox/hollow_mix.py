# HOLLOWFRAME MIX: a cleaned Meshy body (hollow_clean.py hulls, split=true) with our own designed parts where the
# critics found the AI weakest: head, hands, back, skirt, joint frame, paint. Same idea as the approved gun MIX.
#   blender -b --factory-startup -P tools/roblox/hollow_mix.py -- <config.json>
# config: {"base": split GLB, "out": glb, "build": "HF1"}
# Blender axes: studs, +Z up, the mech faces +Y, its right is +X; every designed part is made for the right side and
# mirrored unless it is asymmetric on purpose (the shoulder cannon). AI files stay in the vault; only code in git.
import bpy, bmesh, json, math, sys
from mathutils import Vector, Matrix

CFG = json.load(open(sys.argv[sys.argv.index('--') + 1]))
PAINT = {'armour': (186, 190, 196), 'frame': (58, 61, 68), 'accent': (214, 138, 52), 'glow': (255, 172, 72)}


def lin(c):
    return tuple(((v / 255.0 + 0.055) / 1.055) ** 2.4 if v / 255.0 > 0.04045 else v / 255.0 / 12.92 for v in c) + (1,)


MATS = {}


def mat(ch):
    if ch in MATS: return MATS[ch]
    m = bpy.data.materials.new('hf_' + ch); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(PAINT[ch])
    b.inputs['Roughness'].default_value = {'armour': 0.42, 'frame': 0.55, 'accent': 0.4, 'glow': 0.3}[ch]
    if ch == 'glow':
        b.inputs['Emission Color'].default_value = lin(PAINT[ch]); b.inputs['Emission Strength'].default_value = 5.0
    MATS[ch] = m
    return m


KIT = []


def _ob(bm, ch, bev=0.035, mirror=True, name='kit'):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(30))
    me.materials.append(mat(ch))
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    if bev > 0:
        m = ob.modifiers.new('bev', 'BEVEL'); m.width, m.segments, m.limit_method = bev, 1, 'ANGLE'
        m.angle_limit = math.radians(30); m.harden_normals = True
    ob.modifiers.new('wn', 'WEIGHTED_NORMAL').keep_sharp = True
    KIT.append(ob)
    if mirror:
        c = ob.copy(); c.data = ob.data.copy(); c.name = name + '_L'
        bpy.context.scene.collection.objects.link(c)
        bm2 = bmesh.new(); bm2.from_mesh(c.data)
        bmesh.ops.transform(bm2, matrix=Matrix.Diagonal((-1, 1, 1, 1)), verts=bm2.verts[:])
        bmesh.ops.reverse_faces(bm2, faces=bm2.faces[:])
        bm2.to_mesh(c.data); bm2.free()
        KIT.append(c)
    return ob


def hullp(pts, ch, **kw):
    bm = bmesh.new()
    vs = [bm.verts.new(Vector(p)) for p in pts]
    bmesh.ops.convex_hull(bm, input=vs)
    for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1), verts=bm.verts[:], edges=bm.edges[:])
    return _ob(bm, ch, **kw)


def cbox(c, size, ch, cham=0.12, taper=1.0, R=None, **kw):
    """a box with every edge chamfered by `cham`; taper scales the top face; R rotates it about its centre"""
    hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
    pts = []
    for sz in (-1, 1):
        k = taper if sz > 0 else 1.0
        ax, ay = hx * k, hy * k
        for sx in (-1, 1):
            for sy in (-1, 1):
                pts += [(sx * (ax - cham), sy * ay, sz * hz), (sx * ax, sy * (ay - cham), sz * hz),
                        (sx * ax, sy * ay, sz * (hz - cham))]
    M = Matrix.Translation(c) @ (R.to_4x4() if R is not None else Matrix.Identity(4))
    return hullp([M @ Vector(p) for p in pts], ch, **kw)


def cyl(p0, p1, r, ch, sides=16, r1=None, **kw):
    p0, p1 = Vector(p0), Vector(p1)
    ax = (p1 - p0).normalized()
    u = ax.orthogonal().normalized(); v = ax.cross(u)
    pts = []
    for (p, rr) in ((p0, r), (p1, r if r1 is None else r1)):
        for i in range(sides):
            a = 2 * math.pi * (i + 0.5) / sides
            pts.append(p + (u * math.cos(a) + v * math.sin(a)) * rr)
    return hullp(pts, ch, **kw)


def bell(base, d, length, r0, r1, **kw):
    """a thruster nozzle: a dark flared cone, a glowing disc set inside its mouth"""
    base, d = Vector(base), Vector(d).normalized()
    cyl(base, base + d * length, r0, 'frame', 18, r1=r1, **kw)
    cyl(base + d * (length * 0.72), base + d * (length * 0.75), r1 * 0.82, 'glow', 18, bev=0.0, **kw)


def plate(pts_front, normal, t, ch, **kw):
    """a flat plate: its outline on one face, `t` thick along -normal"""
    n = Vector(normal).normalized()
    pts = [Vector(p) for p in pts_front]
    return hullp(pts + [p - n * t for p in pts], ch, **kw)


def prism_yz(outline, x0, x1, ch, **kw):
    """an outline in (y, z) pushed across x from x0 to x1 (fins, crests)"""
    return hullp([(x, y, z) for (y, z) in outline for x in (x0, x1)], ch, **kw)


def stick(base, p, d, w, h, t, ch, up=(0, 0, 1), name='decal', mirror=True):
    """a thin plate laid on the base surface where a ray from p along d first hits it (so decals sit ON the
       armour, never float beside it): w across, h along `up` projected on the surface, t proud"""
    from mathutils.bvhtree import BVHTree
    best = None
    p, d = Vector(p), Vector(d).normalized()
    for o in list(base.values()) + KIT:
        bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
        tree = BVHTree.FromBMesh(bm); bm.free()
        hit = tree.ray_cast(p, d)
        if hit[0] is not None and (best is None or hit[3] < best[3]): best = hit
    if best is None: return None
    loc, n = best[0], best[1].normalized()
    if n.dot(d) > 0: n = -n
    v = (Vector(up) - n * n.dot(Vector(up))).normalized()
    u = v.cross(n)
    c = loc + n * (t * 0.5 - 0.04)
    pts = [c + u * (su * w / 2) + v * (sv * h / 2) + n * (sn * t / 2) for su in (-1, 1) for sv in (-1, 1) for sn in (-1, 1)]
    return hullp(pts, ch, bev=0.0, mirror=mirror, name=name)


def gather(base, pred):
    """world points of the kept-side (-X) base pieces whose centre passes pred(cx, cy, cz)"""
    out = []
    for nm, o in base.items():
        if nm.endswith('_L'): continue
        vs = [o.matrix_world @ v.co for v in o.data.vertices]
        if not vs: continue
        c = sum(vs, Vector()) / len(vs)
        if pred(c.x, c.y, c.z): out += vs
    return out


def refit(pts, zs, ch='armour', cham=0.3, pad=0.0, name='refit', q=0.04, slab=0.3, fwd=0.0):
    """a designed solid that keeps an AI part's silhouette: the part sliced at heights zs, each slice fitted with a
       chamfered rectangle (inner quantiles q..1-q of its points, grown by pad), the slices hulled into one piece of
       flat planes. pts are on the -X side; the piece is built at +X and mirrored. fwd pushes the front corners in
       (a keel)"""
    secs = []
    for z in zs:
        sl = sorted([(p.x, p.y) for p in pts if abs(p.z - z) < slab])
        if len(sl) < 8: continue
        xs = sorted(-a for a, b in sl); ys = sorted(b for a, b in sl)
        k = lambda arr, t: arr[min(len(arr) - 1, max(0, int(t * (len(arr) - 1))))]
        x0, x1 = k(xs, q) - pad, k(xs, 1 - q) + pad
        y0, y1 = k(ys, q) - pad, k(ys, 1 - q) + pad
        c = min(cham, 0.3 * (x1 - x0), 0.3 * (y1 - y0))
        secs.append([(x0 + c, y0, z), (x1 - c, y0, z), (x1, y0 + c, z), (x1, y1 - c - fwd, z), (x1 - c - fwd, y1, z),
                     (x0 + c + fwd, y1, z), (x0, y1 - c - fwd, z), (x0, y0 + c, z)])
    return hullp([p for sec in secs for p in sec], ch, name=name), secs


# ---------------------------------------------------------------------------------------------------- base
def load_base(path):
    bpy.ops.import_scene.gltf(filepath=path)
    base = {}
    for o in list(bpy.data.objects):
        if o.type != 'MESH': continue
        nm = o.name.split('.')[0]
        base[nm] = o
        for i, m in enumerate(o.data.materials):
            o.data.materials[i] = mat('frame' if 'frame' in m.name else 'armour')
    return base


def drop(base, ids):
    for i in ids:
        for nm in (i, i + '_L'):
            if nm in base:
                bpy.data.objects.remove(base.pop(nm))


def repaint(base, ids, ch):
    for i in ids:
        for nm in (i, i + '_L'):
            if nm in base:
                o = base[nm]; o.data.materials.clear(); o.data.materials.append(mat(ch))
                for p in o.data.polygons: p.material_index = 0


# ---------------------------------------------------------------------------------------------------- HF1
def hf1(base):
    """take 1: keeps its chest, pauldrons, forearm shields, legs and feet. Replaced: the dark speck head and its
       V horns, the two rods over the shoulders (the Gundam read), the mitten hands and the petal skirt."""
    drop(base, ['p011', 'p046', 'p041', 'p105', 'p027',              # head, horns, back rods
                'p251', 'p721', 'p014', 'p025',                      # hands
                'p010', 'p106', 'p112', 'p276', 'p085', 'p139',      # skirt front + sides
                'p000', 'p193', 'p335', 'p108', 'p017', 'p683'])     # skirt back
    for nm in [n for n, o in base.items() if n.split('_')[0] not in ('p059',)]:
        o = base[nm]
        vs = [o.matrix_world @ v.co for v in o.data.vertices]
        if not vs: continue
        cz = sum(v.z for v in vs) / len(vs); cx = sum(abs(v.x) for v in vs) / len(vs)
        if cz > 20.6 and cx < 1.0:                                   # leftover horn bits
            bpy.data.objects.remove(base.pop(nm))
    for nm, o in list(base.items()):                                  # forearm shields: an accent stripe on the outer face
        pass
    repaint(base, ['p015', 'p294', 'p221', 'p224', 'p043', 'p056'], 'armour')   # dark chips under the pack

    # head: a hooded helm, one off-centre eye in a dark visor band, cheek guards, a low swept crest (no V)
    cbox((0, -0.05, 20.45), (2.15, 2.3, 2.0), 'armour', cham=0.28, taper=0.86, mirror=False, name='head')
    plate([(-1.08, 1.42, 21.0), (1.08, 1.42, 21.0), (1.0, 0.1, 21.72), (-1.0, 0.1, 21.72)], (0, 0.45, 0.9), 0.2,
          'armour', mirror=False, name='brow')
    cbox((0, 1.1, 20.3), (1.86, 0.34, 0.58), 'frame', cham=0.08, mirror=False, name='visor')
    cyl((0.38, 1.18, 20.3), (0.38, 1.36, 20.3), 0.19, 'glow', bev=0.0, mirror=False, name='eye')
    cyl((0.38, 1.16, 20.3), (0.38, 1.3, 20.3), 0.27, 'frame', mirror=False, name='eyering')
    plate([(1.06, 1.15, 20.75), (1.2, 1.0, 19.55), (1.2, -0.7, 19.6), (1.06, -0.85, 20.85)], (1, 0, 0), 0.22,
          'armour', name='cheek')
    cbox((0, 0.8, 19.62), (1.15, 0.7, 0.45), 'frame', cham=0.1, mirror=False, name='jaw')
    prism_yz([(1.05, 21.55), (0.3, 22.15), (-0.8, 22.45), (-1.35, 22.3), (-0.7, 21.8), (0.4, 21.62)], -0.09, 0.09,
             'armour', mirror=False, name='crest')
    cbox((0, -1.15, 20.35), (1.4, 0.6, 1.15), 'frame', cham=0.1, mirror=False, name='headback')

    # fists: a dark block with a knuckle guard plate, a thumb, a wrist ring
    cbox((5.58, 0.3, 11.45), (1.15, 1.2, 1.3), 'frame', cham=0.14, name='fist')
    cbox((5.62, 0.96, 11.35), (1.1, 0.24, 1.02), 'armour', cham=0.07, name='knuckle')
    for k in range(3):
        cbox((5.62, 1.1, 11.02 + k * 0.33), (1.02, 0.06, 0.06), 'frame', cham=0.0, bev=0.0, name='kgroove')
    cbox((5.0, 0.55, 11.8), (0.32, 0.55, 0.6), 'frame', cham=0.08, name='thumb')
    cyl((5.58, 0.3, 12.0), (5.58, 0.3, 12.6), 0.42, 'frame', name='wrist')

    # back: a squat thruster pack (two big nozzles, a slatted vent, an accent spine) instead of the rods
    cbox((0, -3.25, 18.3), (3.3, 1.1, 2.9), 'armour', cham=0.25, mirror=False, name='packshell')
    for x in (0.55, 1.25):
        bell((x, -3.35, 17.0), (0, -0.35, -1.0), 0.75, 0.3, 0.42, name='nozzle')
    cbox((1.88, -3.2, 18.2), (0.36, 1.3, 2.4), 'frame', cham=0.06, name='packside')
    cbox((0, -3.82, 18.75), (2.1, 0.14, 1.2), 'frame', cham=0.03, mirror=False, name='vent')
    for k in range(5):
        cbox((0, -3.9, 18.3 + k * 0.22), (1.95, 0.1, 0.07), 'armour', cham=0.0, bev=0.0, mirror=False, name='slat')
    cbox((0, -2.6, 19.82), (0.55, 2.0, 0.18), 'accent', cham=0.05, mirror=False, name='spine')

    # one heavy cannon on the right shoulder (asymmetric on purpose: the signature shape from the camera)
    cbox((3.35, -1.55, 20.95), (1.05, 2.7, 0.95), 'armour', cham=0.18, mirror=False, name='cannonbody')
    cbox((3.35, -1.55, 21.44), (0.7, 1.6, 0.06), 'accent', cham=0.02, bev=0.0, mirror=False, name='cannonstripe')
    cbox((3.35, 1.05, 20.98), (0.72, 1.7, 0.7), 'armour', cham=0.12, mirror=False, name='shroud')
    cyl((3.35, 0.2, 20.98), (3.35, 3.55, 20.98), 0.24, 'frame', mirror=False, name='barrel')
    cbox((3.35, 3.65, 20.98), (0.62, 0.5, 0.55), 'frame', cham=0.08, mirror=False, name='brake')
    cbox((3.35, -1.2, 20.25), (0.6, 0.9, 0.6), 'frame', cham=0.08, mirror=False, name='cannonmount')

    # skirt: three hinged plates (front, two sides) and a rear plate, each on a dark hinge
    plate([(-1.45, 1.62, 14.95), (1.45, 1.62, 14.95), (1.05, 2.15, 11.7), (-1.05, 2.15, 11.7)], (0, 0.99, 0.16), 0.3,
          'armour', mirror=False, name='skirtF')
    cyl((-1.2, 1.45, 15.0), (1.2, 1.45, 15.0), 0.22, 'frame', mirror=False, name='hingeF')
    plate([(2.05, 1.0, 15.0), (2.05, -1.0, 15.0), (3.55, -1.15, 11.6), (3.55, 1.15, 11.6)], (0.915, 0, 0.403), 0.3,
          'armour', name='skirtS')
    cyl((2.0, -0.8, 15.05), (2.0, 0.8, 15.05), 0.22, 'frame', name='hingeS')
    plate([(-1.5, -1.7, 15.0), (1.5, -1.7, 15.0), (1.15, -2.3, 11.9), (-1.15, -2.3, 11.9)], (0, -0.98, 0.18), 0.3,
          'armour', mirror=False, name='skirtB')
    cyl((-1.2, -1.5, 15.05), (1.2, -1.5, 15.05), 0.22, 'frame', mirror=False, name='hingeB')

    # accent: a stripe down each forearm shield's outer face (seen from the camera), a centre panel on the front plate
    stick(base, (-6.75, 6.0, 14.9), (0, -1, 0), 0.34, 2.3, 0.1, 'accent', name='shieldstripe')
    cbox((0, 2.02, 13.3), (0.7, 0.12, 2.4), 'armour', cham=0.05, mirror=False, name='skirtFpanel')
    cbox((0, 1.95, 14.25), (2.3, 0.1, 0.07), 'frame', cham=0.0, bev=0.0, mirror=False, name='skirtFline')

    # legs: the thigh, shin and ankle guard refit as designed plates along the AI leg's own slices (the feet stay)
    if CFG.get('refit_legs', True):
        leg = lambda x, y, z: x < -1.3 and 2.0 <= z < 12.6 and y > -3.2
        thigh = gather(base, lambda x, y, z: -4.3 < x < -1.0 and 8.6 <= z < 13.0)
        shin = gather(base, lambda x, y, z: -7.2 < x < -1.3 and 2.0 <= z < 9.6)
        for nm in [n for n in base if not n.endswith('_L')]:
            o = base[nm]
            vs = [o.matrix_world @ v.co for v in o.data.vertices]
            c = sum(vs, Vector()) / len(vs)
            if leg(c.x, c.y, c.z) and nm != 'p022' and c.z >= 2.25:
                drop(base, [nm])
        refit(thigh, [9.0, 10.4, 12.4], cham=0.35, name='thigh')
        refit(shin, [4.3, 6.0, 7.6, 8.8], cham=0.3, fwd=0.15, name='shin')
        refit(shin, [2.3, 3.2, 4.45], cham=0.25, pad=0.05, name='ankle')
        # knee plate (accent band across it), a raised shin plate, a dark calf vent
        kp = stick(base, (-3.0, 7.0, 8.75), (0, -1, 0), 1.5, 1.6, 0.34, 'armour', name='kneeplate')
        stick(base, (-3.0, 7.0, 9.05), (0, -1, 0), 1.2, 0.26, 0.42, 'accent', name='kneeband')
        stick(base, (-3.45, 7.0, 6.2), (0, -1, 0), 1.1, 2.4, 0.16, 'armour', name='shinplate')
        stick(base, (-3.6, -7.0, 6.4), (0, 1, 0), 1.0, 1.6, 0.12, 'frame', name='calfvent')
        for k in range(4):
            stick(base, (-3.6, -7.0, 5.85 + k * 0.36), (0, 1, 0), 0.9, 0.1, 0.2, 'armour', name='calfslat')

    # joint frame: elbows and knees as dark cylinders
    cyl((3.9, -0.7, 15.35), (5.3, -0.7, 15.35), 0.6, 'frame', name='elbow')
    cyl((1.85, -0.45, 8.85), (3.75, -0.45, 8.85), 0.72, 'frame', name='knee')


BUILDS = {'HF1': hf1}

bpy.ops.wm.read_factory_settings(use_empty=True)
base = load_base(CFG['base'])
BUILDS[CFG.get('build', 'HF1')](base)
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.type == 'MESH': o.select_set(True)
bpy.ops.export_scene.gltf(filepath=CFG['out'], use_selection=True, export_format='GLB', export_apply=True)
tris = 0
dg = bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.type == 'MESH':
        me = o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); tris += len(me.loop_triangles)
print('MIX', json.dumps({'out': CFG['out'], 'objects': sum(1 for o in bpy.data.objects if o.type == 'MESH'), 'tris': tris}))
