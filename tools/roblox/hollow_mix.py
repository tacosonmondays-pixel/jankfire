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


# ---------------------------------------------------------------------------------------------------- HF2
def gather2(base, pred, sym=False):
    """points of the kept-side base pieces whose centre passes pred(cx, cy, cz), all in +X terms (the kept side is
       -X; x flipped). sym adds the mirror image (centre parts)"""
    out = []
    for nm, o in base.items():
        if nm.endswith('_L'): continue
        vs = [o.matrix_world @ v.co for v in o.data.vertices]
        if not vs: continue
        c = sum(vs, Vector()) / len(vs)
        if pred(-c.x, c.y, c.z):
            out += [Vector((-v.x, v.y, v.z)) for v in vs]
    if sym: out += [Vector((-v.x, v.y, v.z)) for v in out]
    return out


def refit2(pts, axis, poss, ch='armour', cham=0.3, pad=0.0, q=0.04, slab=0.3, fwd=0.0, flare=None, centre=False,
           name='refit', shrink=None, mk=True):
    """an AI part refit as one designed solid: sliced across `axis` at poss, each slice fitted with a chamfered
       rectangle (quantiles q..1-q of its points), the slices hulled. flare caps every slice's half-extents at flare x
       the first slice's; shrink scales a slice about its centre (per slice list); fwd cuts the front corners deeper
       (z slices only: a keel). Returns (object, [(pos, u0, u1, v0, v1)])"""
    ax = 'xyz'.index(axis)
    uv = {'z': (0, 1), 'x': (1, 2), 'y': (0, 2)}[axis]
    secs, info, ref = [], [], None
    for k, pos in enumerate(poss):
        sl = [p for p in pts if abs(p[ax] - pos) < slab]
        if len(sl) < 8: continue
        us = sorted(p[uv[0]] for p in sl); vs = sorted(p[uv[1]] for p in sl)
        Q = lambda arr, t: arr[min(len(arr) - 1, max(0, int(t * (len(arr) - 1))))]
        u0, u1, v0, v1 = Q(us, q) - pad, Q(us, 1 - q) + pad, Q(vs, q) - pad, Q(vs, 1 - q) + pad
        if centre: u1 = max(abs(u0), abs(u1)); u0 = -u1
        if ref is None: ref = (u0, u1, v0, v1)
        if flare:
            for (a, b, ra, rb) in ((0, 1, ref[0], ref[1]), (2, 3, ref[2], ref[3])):
                vals = [u0, u1, v0, v1]
                c_, h_ = (vals[a] + vals[b]) / 2, (vals[b] - vals[a]) / 2
                h_ = min(h_, flare * (rb - ra) / 2)
                vals[a], vals[b] = c_ - h_, c_ + h_
                u0, u1, v0, v1 = vals
        if shrink:
            f = shrink[min(k, len(shrink) - 1)]
            cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
            u0, u1, v0, v1 = cu + (u0 - cu) * f, cu + (u1 - cu) * f, cv + (v0 - cv) * f, cv + (v1 - cv) * f
        c = min(cham, 0.3 * (u1 - u0), 0.3 * (v1 - v0))
        fw = fwd if axis == 'z' else 0.0
        ol = [(u0 + c, v0), (u1 - c, v0), (u1, v0 + c), (u1, v1 - c - fw), (u1 - c - fw, v1), (u0 + c + fw, v1),
              (u0, v1 - c - fw), (u0, v0 + c)]
        sec = []
        for (u, v) in ol:
            p = [0.0, 0.0, 0.0]; p[ax] = pos; p[uv[0]] = u; p[uv[1]] = v
            sec.append(tuple(p))
        secs.append(sec); info.append((pos, u0, u1, v0, v1))
    ob = hullp([p for sec in secs for p in sec], ch, name=name, mirror=not centre) if mk and secs else None
    return ob, info


def hf2(base):
    """take 1 rebuilt whole in one plate language: every part refit from the AI mesh's own slices (its proportions
       and silhouette), then designed head, fists, rifle, pack, cannon, skirt, feet, joint frame. No AI faces kept."""
    C = lambda x0, x1, z0, z1, y0=-9, y1=9: (lambda x, y, z: x0 <= x < x1 and z0 <= z < z1 and y0 <= y < y1)
    # ---- the AI parts' points (+X side terms)
    torso = gather2(base, lambda x, y, z: abs(x) < 2.6 and 15.3 <= z < 20.7 and y > -1.8, sym=True)
    paul = gather2(base, C(2.3, 9, 17.6, 21, -2.5))
    uarm = gather2(base, C(2.9, 5.4, 15.0, 18.9, -2.0, 1.0))
    farm = gather2(base, C(3.6, 6.2, 12.0, 15.6))
    pod = gather2(base, C(6.2, 9, 12.0, 16.8))
    thigh = gather2(base, C(1.0, 4.3, 8.6, 13.0))
    shin = gather2(base, C(1.3, 7.2, 2.0, 9.6))
    for nm in list(base): drop(base, [nm])

    # ---- torso: dark waist, chest with a keel front
    refit2(torso, 'z', [14.5, 15.5], ch='frame', cham=0.25, centre=True, shrink=[0.78, 0.82], name='waist')
    _, chest = refit2(torso, 'z', [15.8, 17.2, 18.6, 20.0], cham=0.4, fwd=0.35, centre=True, name='chest')
    cbox((0, 0.0, 13.4), (3.1, 2.4, 2.4), 'frame', cham=0.25, mirror=False, name='pelvis')
    # chest panel seams + a dark vent under the collar
    stick(base, (1.05, 8.0, 18.55), (0, -1, 0), 1.35, 1.75, 0.24, 'armour', name='pec')
    stick(base, (0.0, 8.0, 16.45), (0, -1, 0), 1.3, 0.42, 0.14, 'frame', mirror=False, name='bellyvent')
    stick(base, (2.0, 0.0, 17.6), (0, 0, -1), 0.5, 1.6, 0.1, 'frame', up=(0, 1, 0), name='chestside') if False else None

    # ---- head on a dark collar: hooded, a glowing visor slit across 60% of its width, no crest blade
    H = 1.2
    cyl((0, -0.2, 19.7), (0, -0.2, 20.55), 0.85, 'frame', mirror=False, name='collar')
    hc = Vector((0, 0.05, 21.35))
    cbox(hc, (2.15 * H, 2.2 * H, 1.75 * H), 'armour', cham=0.3, taper=0.84, mirror=False, name='head')
    plate([(-1.2, 1.5, 21.8), (1.2, 1.5, 21.8), (1.05, 0.2, 22.42), (-1.05, 0.2, 22.42)], (0, 0.43, 0.9), 0.22,
          'armour', mirror=False, name='brow')
    cbox((0, 1.33, 21.25), (2.1, 0.3, 0.52), 'frame', cham=0.06, mirror=False, name='visorband')
    cbox((0, 1.47, 21.25), (1.55, 0.1, 0.2), 'glow', cham=0.0, bev=0.0, mirror=False, name='visor')
    plate([(1.27, 1.25, 21.75), (1.38, 1.05, 20.55), (1.38, -0.8, 20.6), (1.27, -1.0, 21.85)], (1, 0, 0), 0.24,
          'armour', name='cheek')
    cbox((0, 0.95, 20.6), (1.3, 0.75, 0.5), 'frame', cham=0.1, mirror=False, name='jaw')
    cbox((-1.5, -0.6, 21.9), (0.4, 0.9, 0.5), 'frame', cham=0.08, mirror=False, name='sensor')
    cyl((-1.55, -0.85, 22.1), (-1.55, -0.85, 23.0), 0.06, 'frame', mirror=False, bev=0.0, name='antenna')

    # ---- shoulders: the pauldron refit across x (keeps its up-and-out sweep), a dark joint under it
    _, pi = refit2(paul, 'x', [2.5, 3.5, 4.5, 5.5, 6.0], cham=0.35, name='pauldron')
    cyl((2.1, -0.4, 18.0), (4.2, -0.4, 18.0), 0.95, 'frame', name='shoulderjoint')

    # ---- arms: upper sleeve, dark elbow, forearm, the outer missile pod (2x3 tubes on its face, as the AI drew)
    refit2(uarm, 'z', [15.6, 16.8, 18.2], cham=0.3, name='upperarm')
    cyl((3.75, -0.6, 15.25), (5.15, -0.6, 15.25), 0.62, 'frame', name='elbow')
    _, fi = refit2(farm, 'z', [12.4, 13.6, 14.9], cham=0.3, name='forearm')
    _, po = refit2(pod, 'z', [12.9, 14.0, 15.3, 16.3], cham=0.32, name='pod')
    fy = max(p[4] for p in po)
    pxm = sum((p[1] + p[2]) / 2 for p in po) / len(po)
    for (x, z) in [(x, z) for x in (pxm - 0.36, pxm + 0.36) for z in (13.55, 14.55, 15.55)]:
        cyl((x, fy - 0.15, z), (x, fy + 0.06, z), 0.26, 'frame', 14, name='tube')
        cyl((x, fy + 0.02, z), (x, fy + 0.07, z), 0.17, 'frame', 14, bev=0.0, name='tubein')

    # ---- fists: palm block, four curled finger blocks, thumb, a knuckle guard; a rifle in the right one
    fc = Vector((5.45, 0.35, 11.15))
    cyl(fc + Vector((0, -0.05, 0.75)), fc + Vector((0, -0.05, 1.3)), 0.5, 'frame', name='wrist')
    cbox(fc + Vector((0, -0.1, 0.1)), (1.3, 1.25, 1.2), 'frame', cham=0.16, name='palm')
    for k in range(4):
        cbox(fc + Vector((-0.45 + k * 0.3, 0.55, -0.02)), (0.26, 0.42, 0.95), 'frame', cham=0.08, name='finger')
    cbox(fc + Vector((-0.72, 0.35, 0.05)), (0.34, 0.6, 0.5), 'frame', cham=0.08, name='thumb')
    cbox(fc + Vector((0.66, -0.05, 0.25)), (0.14, 1.05, 0.95), 'armour', cham=0.05, name='knuckle')
    # rifle (right hand only): receiver, barrel + shroud, magazine, stock, a sight block
    rx, ry, rz = 5.45, 0.55, 11.2
    cbox((rx, ry + 1.6, rz), (0.95, 4.8, 1.35), 'frame', cham=0.16, mirror=False, name='receiver')
    cbox((rx, ry + 2.2, rz + 0.78), (0.78, 2.9, 0.24), 'armour', cham=0.06, mirror=False, name='rifletop')
    cbox((rx + 0.5, ry + 2.0, rz + 0.05), (0.08, 3.0, 0.5), 'armour', cham=0.0, bev=0.0, mirror=False, name='rifleside')
    cbox((rx, ry + 4.9, rz + 0.12), (0.78, 1.8, 0.8), 'armour', cham=0.12, mirror=False, name='shroud_r')
    cyl((rx, ry + 5.6, rz + 0.12), (rx, ry + 8.6, rz + 0.12), 0.24, 'frame', mirror=False, name='barrel_r')
    cbox((rx, ry + 8.55, rz + 0.12), (0.5, 0.5, 0.5), 'frame', cham=0.08, mirror=False, name='brake_r')
    cbox((rx, ry + 2.9, rz - 1.25), (0.62, 0.95, 1.5), 'frame', cham=0.08, mirror=False,
         R=Matrix.Rotation(math.radians(-14), 3, 'X'), name='mag')
    cbox((rx, ry - 1.55, rz - 0.15), (0.72, 1.9, 1.05), 'frame', cham=0.14, mirror=False, name='stock')
    cbox((rx, ry + 0.9, rz + 1.08), (0.42, 0.8, 0.42), 'frame', cham=0.06, mirror=False, name='sight')

    # ---- legs: dark thigh core with a front/outer armour shell, knee cap over the seam, shin (flare capped),
    #      short ankle cuff, a built foot (toe wedge + heel + dark ankle)
    _, ti = refit2(thigh, 'z', [9.0, 10.4, 12.4], ch='frame', cham=0.35, name='thighcore')
    tz0, tz1 = 9.2, 12.3
    a, b = ti[0], ti[-1]
    shell = []
    for (z, x0, x1, y0, y1) in (a, b):
        z = min(max(z, tz0), tz1)
        xm = x0 + (x1 - x0) * 0.22
        shell += [(xm, y1 + 0.12, z), (x1 + 0.12, y1 + 0.12, z), (x1 + 0.12, y0 - 0.12, z), (xm, y0 - 0.12, z)]
    hullp(shell, 'armour', name='thighplate')
    _, si = refit2(shin, 'z', [8.8, 7.4, 5.8, 4.2], cham=0.3, fwd=0.15, flare=1.15, name='shin')
    k8 = si[0]
    kx, ky = (k8[1] + k8[2]) / 2, k8[4]
    cbox((kx, ky + 0.2, 8.9), (1.35, 0.7, 1.9), 'armour', cham=0.2, taper=0.8, name='kneecap')
    cyl((kx - 0.7, (k8[3] + k8[4]) / 2, 8.9), (kx + 0.7, (k8[3] + k8[4]) / 2, 8.9), 0.55, 'frame', name='knee')
    lo = si[-1]
    _, ai = refit2(shin, 'z', [2.6, 3.4, 4.3], cham=0.25, flare=1.05, name='ankle',
                   shrink=[1.0, 1.0, 0.96])
    b0 = ai[0]
    fx, fyc = (b0[1] + b0[2]) / 2, (b0[3] + b0[4]) / 2
    w, d = (b0[2] - b0[1]) * 0.92, (b0[4] - b0[3])
    L = 1.2 * d
    cyl((fx - w * 0.38, fyc - 0.1, 2.05), (fx + w * 0.38, fyc - 0.1, 2.05), 0.55, 'frame', name='anklejoint')
    hullp([(fx + sx * w / 2 * k, y, z) for sx in (-1, 1) for (y, z, k) in
           ((fyc - 0.15 * L, 0.0, 1.0), (fyc - 0.15 * L, 1.75, 0.92), (fyc + 0.42 * L, 1.35, 0.86),
            (fyc + 0.66 * L, 0.0, 0.72), (fyc + 0.7 * L, 0.6, 0.6))], 'armour', name='toe')
    cbox((fx, fyc + 0.18 * L, 1.62), (w * 0.62, 0.5 * L, 0.18), 'frame', cham=0.04, bev=0.0,
         R=Matrix.Rotation(math.radians(-14), 3, 'X'), name='toeline')
    cbox((fx, fyc - 0.42 * L, 0.62), (w * 0.86, 0.5 * L, 1.24), 'armour', cham=0.2, taper=0.85, name='heel')
    cbox((fx, fyc + 0.05 * L, 0.16), (w * 0.8, 1.05 * L, 0.32), 'frame', cham=0.05, name='sole')
    stick(base, (kx - 0.5, -7.0, 6.2), (0, 1, 0), 0.9, 1.5, 0.12, 'frame', name='calfvent')
    stick(base, (kx, 7.0, 6.0), (0, -1, 0), 1.0, 2.1, 0.16, 'armour', name='shinplate')

    # ---- skirt: two front plates splayed 10 degrees, hinged side plates, a rear plate, all chamfered
    R = Matrix.Rotation(math.radians(-10), 3, 'Z') @ Matrix.Rotation(math.radians(14), 3, 'X')
    cbox((0.82, 1.75, 13.25), (1.35, 0.32, 2.9), 'armour', cham=0.14, R=R, name='skirtF')
    Rs = Matrix.Rotation(math.radians(-22), 3, 'Y')
    cbox((2.55, 0.0, 13.3), (0.32, 2.2, 2.9), 'armour', cham=0.14, R=Rs, name='skirtS')
    cyl((2.15, -0.9, 14.75), (2.15, 0.9, 14.75), 0.24, 'frame', name='hingeS')
    cbox((0, -1.75, 13.35), (2.7, 0.32, 2.8), 'armour', cham=0.14, R=Matrix.Rotation(math.radians(-12), 3, 'X'),
         mirror=False, name='skirtB')

    # ---- back: a shaped pack under the shoulder line (sloped top), two angled thruster pods, deep nozzles
    hullp([(sx * 1.5, y, z) for sx in (-1, 1) for (y, z) in
           ((-1.7, 16.2), (-3.9, 16.2), (-3.9, 18.2), (-3.3, 19.2), (-1.7, 19.4))], 'armour', mirror=False,
          name='pack')
    cbox((0, -3.95, 17.3), (1.7, 0.12, 1.4), 'frame', cham=0.03, mirror=False, name='packvent')
    for k in range(4):
        cbox((0, -4.02, 16.8 + k * 0.33), (1.55, 0.08, 0.08), 'armour', cham=0.0, bev=0.0, mirror=False, name='packslat')
    R = Matrix.Rotation(math.radians(-14), 3, 'Y') @ Matrix.Rotation(math.radians(-22), 3, 'X')
    cbox((2.05, -3.75, 17.6), (1.0, 1.35, 2.6), 'armour', cham=0.2, R=R, name='thrusterpod')
    cbox((2.05, -4.25, 18.0), (0.55, 0.45, 1.2), 'frame', cham=0.06, R=R, name='podvent')
    bell((2.32, -4.25, 16.45), (0.2, -0.45, -1.0), 0.9, 0.36, 0.56, name='podnozzle')
    for x in (-0.6, 0.6):
        bell((x, -3.0, 16.25), (0, -0.3, -1.0), 0.7, 0.3, 0.44, mirror=False, name='nozzle')

    # ---- the one orange: a heavy cannon on the right shoulder (top plate and muzzle band)
    top_p = max(p[4] for p in pi)
    cz = top_p + 0.5
    cbox((3.6, -1.5, cz), (1.05, 2.7, 0.95), 'armour', cham=0.18, mirror=False, name='cannonbody')
    cbox((3.6, -1.5, cz + 0.49), (0.72, 1.7, 0.07), 'accent', cham=0.02, bev=0.0, mirror=False, name='cannontop')
    cbox((3.6, 1.1, cz + 0.03), (0.72, 1.7, 0.7), 'armour', cham=0.12, mirror=False, name='shroud')
    cyl((3.6, 0.2, cz + 0.03), (3.6, 3.6, cz + 0.03), 0.24, 'frame', mirror=False, name='barrel')
    cyl((3.6, 3.25, cz + 0.03), (3.6, 3.5, cz + 0.03), 0.3, 'accent', mirror=False, name='muzzleband')
    cbox((3.6, -1.2, cz - 0.6), (0.6, 0.9, 0.5), 'frame', cham=0.08, mirror=False, name='cannonmount')


BUILDS = {'HF1': hf1, 'HF2': hf2}

bpy.ops.wm.read_factory_settings(use_empty=True)
base = load_base(CFG['base'])
BUILDS[CFG.get('build', 'HF1')](base)
print('INFO', json.dumps(CFG.get('_info', {})))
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
