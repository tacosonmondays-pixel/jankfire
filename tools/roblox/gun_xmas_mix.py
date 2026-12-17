# CHRISTMAS SKINS ON THE MIX BASES (12 Dec 2026, guns-remodel). The 4 Dec builds (gun_sets_xmas_a..d) sat on the old
# kit guns and stopped at 4-7 from the critics; the base guns have since become the owner-approved MIX guns (real
# silhouettes, chunky, satin, 2 tones + 1 accent). Main, 12 Dec: rebuild to 8+ from all three critics, the Evergreen
# SMG and the Candy Cane pistol first (the first Christmas drop, with the Christmas Case), then the other six.
# Each skin here is its MIX base gun (gun_mp5.mp5, gun_1911.m1911: same spots, moving nodes and pivots, so the game's
# reloads, hands and sights still fit) re-coloured by slot, with the theme as a few big sculpted pieces where first
# person looks (the top and the left flank). Swappable sights: an optic hides the node slots in GunOptics' hide list
# ("sight__metal", "fsight__metal" on the smg), so the skin keeps its sights in the "metal" slot, and its decoration
# clears the optic mount's footprint (w_mount_smg: z -0.07 .. 0.085, its claws down the receiver sides to y 0.011).
#   smg@smg_evergreen   EVERGREEN    SMG     RARE   a deep pine receiver, bark wood handguard and stock; a fresh fir
#       garland draped along the left flank (low through the mount's span), tied at both ends by red velvet ribbon
#       bands round the receiver with a bow on each; two glossy red baubles on gold caps (one under the front bow, one
#       from the swag's low point); a puffy gold star as the front sight's hood (you aim through the tree's topper),
#       the rear ring and saddle gold; a red floorplate.
#   build:   blender -b --factory-startup -P tools/roblox/gun_xmas_mix.py -- <out_dir> [key ...]
#   renders: blender -b --factory-startup -P tools/roblox/gun_xmas_mix.py -- render <glb_dir> <out_dir> [key ...]
import bpy, bmesh, sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from mathutils import Vector, Matrix
import curvekit as K
from curvekit import slab, merge, add, lathe
from gunkit import P as _P
from gun_m4test import C, hs
import gun_mp5


def V(x, y, z): return Vector((x, y, z))


# ------------------------------------------------------------------------------------------------ helpers
def reslot(g, node, old, new):
    """move piece node__old to node__new (appended if that piece exists)"""
    bm = g.pieces.pop((node, old))
    tgt = g.pieces.get((node, new))
    if tgt is None:
        g.pieces[(node, new)] = bm
        return
    me = bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free(); tgt.from_mesh(me); bpy.data.meshes.remove(me)


def frames(pts, closed=False):
    """tangents and parallel-transported normals along a weapon-frame polyline"""
    n = len(pts)
    T = []
    for i in range(n):
        a, b = (pts[i - 1], pts[(i + 1) % n]) if closed else (pts[max(i - 1, 0)], pts[min(i + 1, n - 1)])
        T.append((b - a).normalized())
    t0 = T[0]
    ref = V(1, 0, 0) if abs(t0.x) < 0.9 else V(0, 1, 0)
    N = [(ref - t0 * ref.dot(t0)).normalized()]
    for t in T[1:]:
        q = N[-1] - t * N[-1].dot(t)
        N.append(q.normalized())
    return T, N, [T[i].cross(N[i]) for i in range(n)]


def sweep(pts, section, closed=False, up=None):
    """a section [(u, v)] (in the path's normal / binormal) swept along a weapon-frame polyline; capped if open.
       up: keep the normal as near this direction as the path allows (a flat ribbon that stays upright)"""
    bm = bmesh.new()
    T, N, B = frames(pts, closed)
    if up is not None:
        N = [(up - t * up.dot(t)).normalized() for t in T]
        B = [T[i].cross(N[i]) for i in range(len(T))]
    rings = [[bm.verts.new(_P(*(p + N[i] * u + B[i] * v))) for u, v in section] for i, p in enumerate(pts)]
    m = len(section)
    pairs = list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if closed else [])
    for A, Bv in pairs:
        for k in range(m): bm.faces.new((A[k], A[(k + 1) % m], Bv[(k + 1) % m], Bv[k]))
    if not closed:
        bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K._shade(bm)
    return bm


def circ(r, n=8): return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def rsec(w, h, r, n=2):
    """a rounded rectangle section, w along u, h along v"""
    out = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def resample(pts, step):
    """an even polyline (arc length) through pts"""
    out = [pts[0]]
    acc = 0.0
    for a, b in zip(pts, pts[1:]):
        seg = (b - a).length
        while acc + seg >= step:
            t = (step - acc) / seg
            a = a + (b - a) * t; seg = (b - a).length; acc = 0.0
            out.append(a)
        acc += seg
    return out


def blade(bm, base, d, f, L, w, th):
    """one broad needle: a leaf-shaped pointed blade from base along d, flat across f (its open base hides in the
       garland's core). winding is outward by construction (no normal recalc on open shells)"""
    d = d.normalized(); f = (f - d * f.dot(d)).normalized(); n = d.cross(f)
    ring = [base + f * w, base + n * th, base - f * w, base - n * th]
    m = base + d * (0.4 * L)
    mid = [m + f * (w * 1.3), m + n * (th * 1.1), m - f * (w * 1.3), m - n * (th * 1.1)]
    v0 = [bm.verts.new(_P(*p)) for p in ring]; v1 = [bm.verts.new(_P(*p)) for p in mid]
    vt = bm.verts.new(_P(*(base + d * L)))
    for k in range(4): bm.faces.new((v0[k], v0[(k + 1) % 4], v1[(k + 1) % 4], v1[k]))
    for k in range(4): bm.faces.new((v1[k], v1[(k + 1) % 4], vt))


def garland(g, pts, seed, node='garland_wzN', step=0.0072, core=0.0056, into=V(1, 0, 0), per=10):
    """a fir garland along a weapon-frame polyline: a dark core rope and overlapping tufts of broad needles leaning
       forward along the run (two greens); needles that would point into the gun (`into`) are left out"""
    rng = random.Random(seed)
    P_ = resample(pts, 0.0045)
    add(g, node + '__firdk', sweep(P_, circ(core, 6)))
    tufts = resample(pts, step)
    T, N, B = frames(tufts)
    bms = {'fir': bmesh.new(), 'firlt': bmesh.new()}
    for i, p in enumerate(tufts):
        ph = rng.random() * 2 * math.pi
        for k in range(per):
            a = ph + 2 * math.pi * k / per + rng.uniform(-0.25, 0.25)
            rad = N[i] * math.cos(a) + B[i] * math.sin(a)
            if rad.dot(into) > 0.3: continue
            lean = rng.uniform(0.45, 1.0)
            d = rad * math.cos(lean) + T[i] * math.sin(lean)
            L = rng.uniform(0.016, 0.028) * (1.0 - 0.4 * max(0.0, d.y))
            f = T[i].cross(rad)
            slot = 'firlt' if rng.random() < 0.3 else 'fir'
            blade(bms[slot], p + rad * (core * 0.55), d, f, L, rng.uniform(0.0031, 0.0038), 0.0013)
    for slot, bm in bms.items():
        K._shade(bm, 50.0)
        add(g, node + '__' + slot, bm)


def bow(g, piece, c, s=1.0, tails=0.024):
    """a ribbon bow on a left flank (it faces -x): a knot, two loops (their rings in the y-z plane, the ribbon's width
       along x), two notched tails hanging down flat against the side"""
    x0 = c.x
    parts = []
    W, TH = 0.0085 * s, 0.0024 * s
    for sz in (-1, 1):       # the loops, front and back, tilted up
        L, H = 0.021 * s, 0.0125 * s
        ang = math.radians(18)
        pts = []
        for k in range(18):
            t = 2 * math.pi * k / 18
            # a teardrop from the knot outward: r(t) pinched at the knot
            lz = L * (0.5 - 0.5 * math.cos(t))
            ly = 0.5 * H * math.sin(t) * (0.35 + 0.65 * (0.5 - 0.5 * math.cos(t)))
            z = sz * (lz * math.cos(ang)) - ly * math.sin(ang) * 0
            y = lz * math.sin(ang) + ly
            pts.append(V(x0 - 0.002 * s, c.y + y, c.z + z))
        parts.append(sweep(pts, rsec(W, TH, 0.0009 * s, n=1), closed=True, up=V(-1, 0, 0)))
    for sz, lean in ((-1, 0.32), (1, 0.32)):      # the tails, flat on the side, a V notch at the end
        z0 = c.z + sz * 0.002 * s; z1 = c.z + sz * (0.002 + math.sin(lean) * tails) * s
        y1 = c.y - math.cos(lean) * tails * s
        hw = 0.0042 * s
        nz = (z1 - z0); ny = (y1 - c.y)
        ln = math.hypot(nz, ny); ux, uy = nz / ln, ny / ln            # along the tail
        px, py = -uy, ux                                                # across it
        o = [(z0 + px * hw * 0.8, c.y + py * hw * 0.8), (z1 + px * hw * 1.15, y1 + py * hw * 1.15),
             (z1 - ux * 0.0045 * s, y1 - uy * 0.0045 * s, 0), (z1 - px * hw * 1.15, y1 - py * hw * 1.15),
             (z0 - px * hw * 0.8, c.y - py * hw * 0.8)]
        parts.append(slab(C(o, 0.0008), 'zy', x0 + 0.0002, x0 + 0.0002 + TH * 0.9))
    knot = slab(C([(c.z - 0.0062 * s, c.y - 0.0056 * s), (c.z + 0.0062 * s, c.y - 0.0056 * s), (c.z + 0.0058 * s, c.y + 0.0058 * s),
                   (c.z - 0.0058 * s, c.y + 0.0058 * s)], 0.003 * s), 'zy', x0 - 0.0068 * s, x0 + 0.001)
    add(g, piece, hs([knot], bevel=0.0018 * s, segs=2))
    for bm in parts: add(g, piece, bm)


def bauble(g, node, top, r=0.0095, string=0.012):
    """a glossy bauble hanging from `top` (a weapon-frame point): a gold string, a fluted gold cap, the ball"""
    cy = top.y - string
    add(g, node + '__gold', _string(top, cy))
    capb =lathe_y([(cy, 0.0), (cy, 0.0026), (cy - 0.0012, 0.0036), (cy - 0.0046, 0.0042), (cy - 0.0052, 0.0036), (cy - 0.0052, 0.0)],
                   top.x, top.z, sides=12)
    add(g, node + '__gold', capb)
    ball = bmesh.new()
    bmesh.ops.create_uvsphere(ball, u_segments=16, v_segments=10, radius=r)
    c = V(top.x, cy - 0.0046 - r * 0.92, top.z)
    for v in ball.verts:
        q = v.co
        v.co = _P(c.x + q.x, c.y + q.z * 1.04, c.z + q.y)
    bmesh.ops.recalc_face_normals(ball, faces=ball.faces)
    for f in ball.faces: f.smooth = True
    add(g, node + '__red', ball)
    return c


def _string(top, y1):
    """a thin gold cord from top straight down to y1"""
    return lathe_y([(top.y + 0.001, 0.0), (top.y + 0.001, 0.00085), (y1, 0.00085), (y1, 0.0)], top.x, top.z, sides=6)


def lathe_y(profile, x, z, sides=12):
    """a solid of revolution about the vertical (y) line through (x, z): profile [(y, radius)]"""
    bm = bmesh.new()
    loops = []
    for y, rad in profile:
        if rad <= 1e-9: loops.append([bm.verts.new(_P(x, y, z))])
        else: loops.append([bm.verts.new(_P(x + rad * math.cos(2 * math.pi * i / sides), y, z + rad * math.sin(2 * math.pi * i / sides)))
                            for i in range(sides)])
    for A, B in zip(loops, loops[1:]):
        if len(A) == 1 and len(B) == 1: continue
        if len(A) == 1:
            for i in range(sides): bm.faces.new((A[0], B[(i + 1) % sides], B[i]))
        elif len(B) == 1:
            for i in range(sides): bm.faces.new((A[i], A[(i + 1) % sides], B[0]))
        else:
            for i in range(sides): bm.faces.new((A[i], A[(i + 1) % sides], B[(i + 1) % sides], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K._shade(bm)
    return bm


def star(cx, cy, ro, ri, n=5, rot=90.0, rt=0.004, rv=0.0026):
    """a star outline (anchors) in a plane: n points of radius ro, valleys ri, tips rounded rt, valleys rv"""
    out = []
    for k in range(2 * n):
        a = math.radians(rot + 180.0 * k / n)
        r = ro if k % 2 == 0 else ri
        out.append((cx + r * math.cos(a), cy + r * math.sin(a), rt if k % 2 == 0 else rv))
    return out


# ------------------------------------------------------------------------------------------------ EVERGREEN (smg)
def evergreen():
    g = gun_mp5.mp5()
    g.name = 'w_smg@smg_evergreen'
    sp = g.spots
    SY, BY = sp['sight'][1], sp['muzzle'][1]
    RW, RT, RB, RE = 0.0218, 0.0425, -0.016, 0.162
    RC = RT - RW
    CY, CR = 0.0222, 0.0214
    # the paint: gold takes the "metal" slot (the sights: what an optic hides), the rest re-slotted
    g.slot('metal', 'c49a4c', 's'); g.rough['metal'] = 0.3
    g.slot('steel', '5e646e', 's'); g.rough['steel'] = 0.38
    g.slot('pine', '264c37', 'p'); g.rough['pine'] = 0.44
    g.slot('wood', '6c4430', 'p'); g.rough['wood'] = 0.55
    g.slot('red', 'ad252c', 'p'); g.rough['red'] = 0.16
    g.slot('velvet', '98222a', 'r'); g.rough['velvet'] = 0.82
    g.slot('fir', '3a7638', 'p'); g.rough['fir'] = 0.62
    g.slot('firlt', '5a9446', 'p'); g.rough['firlt'] = 0.62
    g.slot('firdk', '1e3f26', 'p'); g.rough['firdk'] = 0.7
    g.slot('gold', 'c49a4c', 's'); g.rough['gold'] = 0.3
    reslot(g, 'body_wzA', 'metal', 'pine')
    reslot(g, 'body_wzN', 'metal', 'steel')
    reslot(g, 'grip_wzN', 'metal', 'steel')
    reslot(g, 'barrel_wzN', 'metal', 'steel')
    reslot(g, 'fore_wzB', 'teal', 'wood')
    reslot(g, 'stock_wzB', 'teal', 'wood')
    reslot(g, 'mag_wzN', 'teal', 'red')
    del g.slots['teal']

    # ---------------------------------------------------------------- the front sight: the block, a gold star hood, the post
    g.pieces.pop(('fsight_wzN', 'metal')).free()
    fsb = slab(C([(-0.316, BY - 0.019), (-0.282, BY - 0.019), (-0.282, CY + CR + 0.002, 0.005), (-0.316, CY + CR + 0.002, 0.005)]),
               'zy', -0.019, 0.019)
    add(g, 'fsight_wzN__steel', hs([fsb], bevel=0.0028, segs=2))      # (the block: steel, it stays under an optic)
    hole = K.lathe([(-0.33, 0), (-0.33, 0.0146), (-0.27, 0.0146), (-0.27, 0)], y=SY, sides=28)
    st = slab(star(0.0, SY + 0.001, 0.0345, 0.0206), 'xy', -0.3075, -0.2935)
    add(g, 'fsight_wzN__metal', merge([st], through=[hole], bevel=0.0042, segs=2, angle=30))
    add(g, 'fsight_wzN__metal', hs([slab(C([(-0.304, SY - 0.0195), (-0.296, SY - 0.0195), (-0.2978, SY), (-0.3022, SY)]),
                                         'zy', -0.0038, 0.0038)], bevel=0.0008))      # the post (from the hood's foot)

    # ---------------------------------------------------------------- the ribbon bands round the receiver, a bow on each
    def ring(w, top, bot):
        c = top - w
        return C([(-w, bot), (w, bot), (w, c), (w * 0.7071, c + w * 0.7071, 0, 's'), (0, top, 0, 's'),
                  (-w * 0.7071, c + w * 0.7071, 0, 's'), (-w, c)])
    BANDS = (-0.1225, 0.1525)
    for zc in BANDS:
        band = slab(ring(RW + 0.0022, RT + 0.0022, RB - 0.0016), 'xy', zc - 0.0055, zc + 0.0055)
        add(g, 'ribbon_wzN__velvet', hs([band], bevel=0.0013, segs=2))
        bow(g, 'ribbon_wzN__velvet', V(-(RW + 0.0022), 0.0125, zc), s=1.65)

    # ---------------------------------------------------------------- the garland: one swag down the left flank
    # (low through the optic mount's span, z -0.075 .. 0.09, so a fitted mount's claw clears it; up to the bows)
    z0, z1 = BANDS[0] + 0.004, BANDS[1] - 0.004
    yend, ybot = 0.0125, -0.0045
    pts = []
    for k in range(80):
        z = z0 + (z1 - z0) * k / 79
        if z < -0.075: s = ((-0.075 - z) / (-0.075 - z0)) ** 1.6
        elif z > 0.09: s = ((z - 0.09) / (z1 - 0.09)) ** 1.6
        else: s = 0.0
        y = ybot + (yend - ybot) * s - 0.0022 * math.sin(math.pi * min(1, max(0, (z + 0.075) / 0.165)))   # (a little belly)
        sx = -RW if y <= RC else -math.sqrt(max(RW * RW - (y - RC) ** 2, 0))
        pts.append(V(sx - 0.0066, y, z))
    garland(g, pts, seed=12)

    # ---------------------------------------------------------------- two baubles
    bauble(g, 'bauble_wzN', V(-(RW + 0.0125), 0.0125 - 0.0092, BANDS[0]), r=0.0124, string=0.011)
    bauble(g, 'bauble_wzN', V(-(RW + 0.0135), ybot - 0.0055, 0.0055), r=0.0116, string=0.007)
    return g


SKINS = {'smg@smg_evergreen': evergreen}


# ------------------------------------------------------------------------------------------------ renders
def _vm_poses():
    import re
    src = open(os.path.join(HERE, '..', '..', 'roblox', 'src', 'shared', 'Weapons.luau'), encoding='utf8').read()
    out = {}
    for m in re.finditer(r'\n\t(\w+) = \{\n\t\tid = "(\w+)"(.*?)\n\t\},', src, re.S):
        v = re.search(r'vm = \{ p = Vector3\.new\(([^)]*)\) \* S, r = Vector3\.new\(([^)]*)\), s = ([\d.]+)', m.group(3))
        if v: out[m.group(2)] = ([float(x) for x in v.group(1).split(',')], [float(x) for x in v.group(2).split(',')], float(v.group(3)))
    return out


def render_cards(glb_dir, out_dir, keys, extra=None):
    """the critics' views (gun_sets_xmas_c's, the glb's own materials): <skin>_34, _front (left side), _inhand (the
       game's viewmodel pose), _card (320 x 200), _top, and _previewcard (all four); plus _aim (an eye on the aim line
       behind the rear sight, for my own check of the aimed view). extra: glb paths loaded too (an optic + mount fitted
       for the check, in the gun's frame)"""
    from mathutils import Euler
    os.makedirs(out_dir, exist_ok=True)
    VM = _vm_poses()
    C_ = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    BG = np.array([0.20, 0.21, 0.24], dtype=np.float32)

    def reset(W, H):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48; sc.cycles.use_denoising = True
        sc.render.resolution_x, sc.render.resolution_y = W, H
        sc.render.film_transparent = True
        sc.view_settings.view_transform = 'Standard'
        w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
        w.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.78, 0.85, 1)
        w.node_tree.nodes['Background'].inputs[1].default_value = 0.55
        return sc

    def load(path_, at=Matrix.Identity(4)):
        before = set(bpy.context.scene.objects)
        bpy.ops.import_scene.gltf(filepath=path_)
        root = bpy.data.objects.new('r', None); bpy.context.scene.collection.objects.link(root)
        for o in list(bpy.context.scene.objects):
            if o not in before and o.parent is None and o is not root: o.parent = root
        root.matrix_world = at
        bpy.context.view_layer.update()
        pts = [o.matrix_world @ Vector(c) for o in bpy.context.scene.objects if o.type == 'MESH' for c in o.bound_box]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        return lo, hi

    def sun(sc, rot, strength):
        d = bpy.data.lights.new('sun', 'SUN'); d.energy = strength; d.angle = 0.2
        o = bpy.data.objects.new('sun', d); o.rotation_euler = rot; sc.collection.objects.link(o)

    def camera(sc, loc, look, ortho=None, fov_y=None, up=Vector((0, 0, 1))):
        cd = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', cd); sc.collection.objects.link(o)
        o.location = loc
        f = (Vector(look) - Vector(loc)).normalized()
        r = f.cross(up).normalized(); u = r.cross(f)
        o.rotation_euler = Matrix((r, u, -f)).transposed().to_euler()
        if ortho: cd.type = 'ORTHO'; cd.ortho_scale = ortho
        else: cd.sensor_fit = 'VERTICAL'; cd.angle_y = math.radians(fov_y or 40)
        cd.clip_start = 0.005; cd.clip_end = 100
        sc.camera = o

    def shoot(path_, W, H, crop=False):
        r = bpy.context.scene.render
        r.filepath = path_
        if crop:
            r.resolution_x, r.resolution_y = round(W / 0.58), round(H / 0.66)
            r.use_border = True; r.use_crop_to_border = True
            r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0.42, 1.0, 0.0, 0.66
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(path_)
        px = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)
        bpy.data.images.remove(im)
        a = px[..., 3:4]
        img = np.concatenate([px[..., :3] * a + BG * (1 - a), np.ones_like(a)], axis=2)
        out = np.tile(np.append(BG, 1.0).astype(np.float32), (H, W, 1))
        hh, ww = min(H, img.shape[0]), min(W, img.shape[1])
        out[:hh, :ww] = img[:hh, :ww]
        return out

    def save(arr, path_):
        H, W = arr.shape[:2]
        im = bpy.data.images.new('o', W, H, alpha=False); im.pixels = arr.ravel().tolist()
        im.filepath_raw = path_; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)

    def hold_matrix(wid):
        p, r, s = VM.get(wid, ([0.2, -0.2, -0.38], [0, 0.04, 0], 0.7))
        rot = Matrix.Rotation(r[0], 4, 'X') @ Matrix.Rotation(r[1], 4, 'Y') @ Matrix.Rotation(r[2], 4, 'Z')
        return C_ @ (Matrix.Translation(Vector(p)) @ rot @ Matrix.Scale(s, 4)) @ C_.inverted()

    def load_all(key, at=Matrix.Identity(4)):
        lo, hi = load(os.path.join(glb_dir, 'w_%s.glb' % key), at)
        for e in (extra or []): load(e, at)
        return lo, hi

    tmp = os.path.join(out_dir, '_tmp.png')
    for key in keys:
        wid, skin_ = key.split('@')
        views = {}
        for nm, (W, H) in (('34', (900, 560)), ('card', (320, 200))):
            sc = reset(W, H); lo, hi = load_all(key); sun(sc, Euler((math.radians(50), 0, math.radians(-40))), 3.0)
            mid = (lo + hi) / 2; L = hi.y - lo.y
            camera(sc, mid + Vector((-0.75 * L, 0.80 * L, 0.42 * L)) * (0.92 if nm == '34' else 0.86), mid, fov_y=42)
            views[nm] = shoot(tmp, W, H)
        sc = reset(900, 560); lo, hi = load_all(key); sun(sc, Euler((math.radians(60), 0, math.radians(-90))), 3.0)
        mid = (lo + hi) / 2; L = hi.y - lo.y
        camera(sc, Vector((-3, mid.y, mid.z)), Vector((0, mid.y, mid.z)), ortho=max(L * 1.08, (hi.z - lo.z) * 1.08 * 900 / 560))
        views['front'] = shoot(tmp, 900, 560)
        sc = reset(900, 560); load_all(key, hold_matrix(wid)); sun(sc, Euler((math.radians(35), 0, math.radians(20))), 3.0)
        camera(sc, Vector((0, 0, 0)), Vector((0, 1, 0)), fov_y=70)
        views['inhand'] = shoot(tmp, 900, 560, crop=True)
        sc = reset(900, 560); lo, hi = load_all(key); sun(sc, Euler((math.radians(30), 0, math.radians(-30))), 3.0)
        mid = (lo + hi) / 2; L = hi.y - lo.y
        camera(sc, mid + Vector((-0.28 * L, -0.85 * L, 0.55 * L)), mid + Vector((0, 0.1 * L, 0)), fov_y=40)
        views['top'] = shoot(tmp, 900, 560)
        # the aimed view (mine): the eye on the aim line, behind the rear sight (weapon frame (0, SY, ez) -> Blender)
        import gun_solid
        sy = gun_solid.live_spots(wid)['sight'][1]
        ez = {'smg': 0.205, 'pistol': 0.11}.get(wid, 0.2)
        sc = reset(900, 560); load_all(key); sun(sc, Euler((math.radians(40), 0, math.radians(-20))), 3.0)
        camera(sc, Vector((0, -ez, sy)), Vector((0, 1.0, sy)), fov_y=24)
        views['aim'] = shoot(tmp, 900, 560)
        for nm in ('34', 'front', 'inhand', 'card', 'top', 'aim'):
            save(views[nm], os.path.join(out_dir, '%s_%s.png' % (skin_, nm)))
        top = np.concatenate([views['34'], views['inhand']], axis=1)
        bot = np.concatenate([views['front'], views['top']], axis=1)
        save(np.concatenate([bot, top], axis=0), os.path.join(out_dir, '%s_previewcard.png' % skin_))
        print('RENDERED', key, '->', out_dir)
    if os.path.exists(tmp): os.remove(tmp)


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if argv and argv[0] == 'render':      # render <glb_dir> <out_dir> [key ...] [+extra.glb ...]
        keys = [a for a in argv[3:] if not a.startswith('+')] or list(SKINS)
        render_cards(argv[1], argv[2], keys, [a[1:] for a in argv[3:] if a.startswith('+')])
    else:                                 # <out_dir> [key ...]
        out_dir = argv[0] if argv else '.'
        os.makedirs(out_dir, exist_ok=True)
        for key in argv[1:] or list(SKINS):
            g = SKINS[key]()
            path, lo, hi, tris, n = g.export(out_dir)
            for (node, slot), bm in sorted(g.pieces.items()):
                print('  PIECE %s__%s %d tris' % (node, slot, sum(len(f.verts) - 2 for f in bm.faces)))
            print('BUILT', key, tris, 'tris', n, 'pieces', 'lo', lo, 'hi', hi, '->', path)
