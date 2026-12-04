# BAZAAR v2, "BAZAAR: ROOFTOPS" for Roblox (17 Nov 2026): the kit for bazaar2_layout.py, a new desert market town (the
# owner: "can you create an entirely new bazar desert ... maybe bazar has an upper area" / "theyre all v2 versions").
# Whitewashed plaster houses with flat roofs you walk on, beam ends, arched dark windows and doors, a covered souk with
# lanterns, a domed market hall, the caravanserai and its wind tower, a square oasis pool with a well house on its
# island, palms, clay pots, market stalls with cloth awnings, canvas springboards (the pads), plank bridges, the oval
# town wall with its crenellations and gates, dunes beyond. Quiet sand and plaster; one accent, a muted teal (the
# hall's dome, the pool's tiles, the springboards' canvas). No text, no logos, nothing painted on a floor you fight on.
#
# run: blender -b --factory-startup -P tools/roblox/bazaar2_models.py -- <out_dir> [preview_dir]
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
import arenakit as K
from arenakit import B, Bc, cyl, cylx, cylz, lathe, ring, blob, sphere, plate, light, Tr, Ry, Rx, Rz
import gut_heart as G
import bazaar2_layout as L

OUT_DIR = K.ARGS[0] if K.ARGS else os.path.join(K.HERE, 'out_bazaar2')
PREVIEW = K.ARGS[1] if len(K.ARGS) > 1 else None
os.makedirs(OUT_DIR, exist_ok=True)
LAYOUT = os.path.normpath(os.path.join(K.HERE, '..', '..', 'roblox', 'studio-tools', 'BazaarV2Layout.luau'))
INFO = dict(name='BazaarV2', title='BAZAAR: ROOFTOPS', look='bazaar2', mapId='bazaar2', kit='bazaar2',
            about='a new desert market town with a second level on its roofs', origin=(0, 0, 78000), killY=-150, centreX=0, maxTeam=0)
rnd = random.Random(2024)
H = L.H

SAND, SAND2 = 'dcc6a3', 'c9b18c'
PLASTER, PLASTER2, PLINTH, ROOFC = 'ebdfc9', 'dccfb6', 'c4ab86', 'e1d3b8'
STONE, WOOD, WOOD2, DARK = 'bda888', '8a6a4a', '6b5038', '3b2b24'
TEAL, TEAL2 = '5f9893', '4d7f7b'
CLOTH, CLOTH2, CLOTH3, CLAY = 'c9a77e', 'b08d73', 'a99a86', 'b9764f'
LEAF, LEAF2, TRUNK, ROPE = '6f7f52', '5f6e46', '8f7457', 'b9a07a'
DUNE, DUNE2 = 'd8bf96', 'cdb289'
LAMP = 'ffd9a8'
HIT = {k: (v[0], v[1], v[2]) for k, v in L.MATS.items()}
BRASS = '7a6440'

# ---------------------------------------------------------------- one-piece builders (3 Dec 2026, the batch 4 prop audit; the owner: "can
# they be one piece? it looks ugly when you can tell they're like 3 different pieces")
import fusekit as FK
I4 = Matrix.Identity(4)
UPm = Rx(-math.pi / 2)
def fz(m, col, solids, cuts=(), bevel=0.15, segs=3, mode='after', angle=30, kind='plastic'):
    K.put(m, kind, col, FK.fuse(kind, col, list(solids), cuts=list(cuts), bevel=bevel, segs=segs, angle=angle, mode=mode, emit=False))
def fcarve(m, col, solids, cuts, bevel=0.2, segs=3, cut_bevel=0.04, cuts1=(), kind='plastic'):
    bm = FK.fuse(kind, col, list(solids), cuts=list(cuts1), bevel=bevel, segs=segs, emit=False)
    K.put(m, kind, col, FK.fuse(kind, col, [FK.bm_solid(bm)], cuts=list(cuts), bevel=cut_bevel, segs=2, angle=60, clamp=True, emit=False))
def fall(m, col, solids, kind='plastic'):
    for o in solids:
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        d = o.data; bpy.data.objects.remove(o, do_unlink=True)
        if d.users == 0: bpy.data.meshes.remove(d)
        K.put(m, kind, col, bm)
def fb(x0, y0, z0, x1, y1, z1, M=None):
    return FK.box(min(x0, x1), min(y0, y1), min(z0, z1), max(x0, x1), max(y0, y1), max(z0, z1), M=M if M is not None else I4)
def flathe(prof, x, y, z, segs=28):
    return FK.lathe_solid(prof, segs=segs, M=Tr(x, y, z) @ UPm)
def fcyY(x, y0, z, r, h, segs=24):
    return FK.cyl(r, y0, y0 + h, segs=segs, axis='y', M=Tr(x, 0, z))
def frod(a, b, r, segs=10):
    a, b = Vector(a), Vector(b)
    q = Vector((0, 1, 0)).rotation_difference((b - a).normalized()).to_matrix().to_4x4()
    Ln = (b - a).length
    return FK.cyl(r, -Ln / 2, Ln / 2, segs=segs, axis='y', M=Tr(*((a + b) / 2)) @ q)

def sharpen(bm, deg=35.0):
    """mark the hard edges sharp (the kit smooth-shades everything: across a thin prism's or a lip's hard edge that made
    creased, sawtooth shading: critic r2)"""
    for e in bm.edges:
        if len(e.link_faces) != 2 or e.calc_face_angle(0.0) > math.radians(deg): e.smooth = False
    return bm

def outline_bm(ax, x, z, pts, w0, w1):
    """an outline [(u, y)] on an axis face (u along the face: x for 'z' faces, z for 'x' faces, from x or z) pushed along
    the face's normal from w0 to w1: ONE prism"""
    w0, w1 = min(w0, w1), max(w0, w1)
    def P(u, v, w): return (x + u, v, z + w) if ax == 'z' else (x + w, v, z + u)
    bm = bmesh.new()
    a = [bm.verts.new(P(u, v, w0)) for (u, v) in pts]
    b = [bm.verts.new(P(u, v, w1)) for (u, v) in pts]
    bm.faces.new(a); bm.faces.new(b)
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method='BEAUTY', ngon_method='EAR_CLIP')
    return bm

def arch_bm(ax, x, y0, z, r, h, w0, w1, n=12):
    """a round-headed outline (width 2r, height h from y0) pushed along its face's normal from w0 to w1: ONE prism"""
    pts = [(-r, y0), (r, y0)] + [(r * math.cos(math.pi * k / n), y0 + h - r + r * math.sin(math.pi * k / n)) for k in range(n + 1)]
    w0, w1 = min(w0, w1), max(w0, w1)
    def P(u, v, w): return (x + u, v, z + w) if ax == 'z' else (x + w, v, z + u)
    bm = bmesh.new()
    a = [bm.verts.new(P(u, v, w0)) for (u, v) in pts]
    b = [bm.verts.new(P(u, v, w1)) for (u, v) in pts]
    bm.faces.new(a); bm.faces.new(b)
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method='BEAUTY', ngon_method='EAR_CLIP')
    return bm

def valance_pts(u0, u1, ytop, drop, n=None):
    """a scalloped strip: the top edge u0..u1 at ytop, the bottom edge a row of scallops dipping by drop"""
    n = n or max(2, int((u1 - u0) / 1.3))
    pts = [(u0, ytop), (u1, ytop)]
    for i in range(n - 1, -1, -1):
        a_, b_ = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n
        for k in range(6, -1, -1):
            s = k / 6
            pts.append((a_ + (b_ - a_) * s, ytop - 0.35 - drop * math.sin(math.pi * s)))
    out = []
    for p in pts:
        if not out or (abs(out[-1][0] - p[0]) > 1e-6 or abs(out[-1][1] - p[1]) > 1e-6): out.append(p)
    if abs(out[-1][0] - out[0][0]) < 1e-6 and abs(out[-1][1] - out[0][1]) < 1e-6: out.pop()
    return out

def sack(m, x, y, z, s=1.0):
    """a grain sack, its neck tied (lathe) and the tie"""
    fz(m, CLOTH2, [flathe([(0.0, 0.0), (0.55 * s, 0.0), (0.7 * s, 0.3 * s), (0.72 * s, 0.8 * s), (0.55 * s, 1.15 * s), (0.25 * s, 1.3 * s), (0.18 * s, 1.45 * s),
                           (0.32 * s, 1.6 * s), (0.0, 1.66 * s)], x, y, z, segs=14)], bevel=0.0)
    fall(m, ROPE, [FK.lathe_solid([(0.0, 0.0), (0.24 * s, 0.0), (0.24 * s, 0.1 * s), (0.0, 0.1 * s)], segs=12, M=Tr(x, y + 1.36 * s, z) @ UPm)])

def produce_crate(m, x, y, z, along, seed):
    """a shallow crate of produce: ONE open crate, two rows of round fruit"""
    rr = random.Random(seed)
    hx, hz = (1.0, 0.7) if along else (0.7, 1.0)
    fcarve(m, WOOD2, [fb(x - hx, y, z - hz, x + hx, y + 0.7, z + hz)], [], bevel=0.08, segs=2, cuts1=[fb(x - hx + 0.14, y + 0.15, z - hz + 0.14, x + hx - 0.14, y + 2, z + hz - 0.14)])
    col = rr.choice((CLAY, LEAF2, 'c9a95a', 'a5634a'))
    fr = []
    for i in range(3):
        for j in range(2):
            u, v = -0.6 + 0.6 * i, -0.3 + 0.6 * j
            fx, fzz = (x + u, z + v) if along else (x + v, z + u)
            fr.append(flathe([(0.0, -0.3), (0.22, -0.26), (0.3, 0.0), (0.22, 0.26), (0.0, 0.3)], fx, y + 0.62, fzz, segs=10))
    fall(m, col, fr)

def souk_lantern(x, y, z):
    """a brass souk lantern (batch 4: "white blobs"): a cup, six ribs, a domed cap with its finial, the chain up to the
    beams; the warm glass glowing inside the ribs"""
    m = 'bz_lamp'
    fall(m, LAMP, [flathe([(0.0, 0.0), (0.42, 0.08), (0.56, 0.55), (0.54, 1.05), (0.4, 1.42), (0.0, 1.5)], x, y, z, segs=6)], kind='neon')
    parts = [flathe([(0.0, -0.5), (0.18, -0.46), (0.55, -0.08), (0.66, 0.06), (0.5, 0.12), (0.0, 0.12)], x, y, z, segs=12),
             flathe([(0.0, 0.0), (0.72, 0.0), (0.68, 0.16), (0.5, 0.42), (0.22, 0.72), (0.12, 1.05), (0.2, 1.15), (0.0, 1.3)], x, y + 1.4, z, segs=12)]
    for k in range(6):
        a = 2 * math.pi * k / 6 + math.pi / 6
        parts.append(frod((x + 0.6 * math.cos(a), y + 0.04, z + 0.6 * math.sin(a)), (x + 0.6 * math.cos(a), y + 1.48, z + 0.6 * math.sin(a)), 0.065, segs=6))
    parts.append(frod((x, y + 2.6, z), (x, 9.3, z), 0.07, segs=6))
    fz(m, BRASS, parts, bevel=0.03, segs=1)

def rr_pts(hx, hz, r, n=6):
    pts = []
    for (cx, cz, a0) in ((hx - r, hz - r, 0.0), (-hx + r, hz - r, 90.0), (-hx + r, -hz + r, 180.0), (hx - r, -hz + r, 270.0)):
        for k in range(n + 1):
            a = math.radians(a0 + 90.0 * k / n)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return pts
def rr_prism(cx, cz, hx, hz, r, y0, y1):
    return FK.prism_solid([(cx + a, cz + b) for (a, b) in rr_pts(hx, hz, r)][::-1], y0, y1)

def hall_fountain():
    """the market hall's fountain (batch 4: "a platform with a cube on it"): ONE stone basin, rounded, with its coping
    and a plinth step, water in it; ONE turned pedestal rising to a bowl with a spout, water in the bowl"""
    m = 'bz_hall'
    cx, cz = 0.0, -56.0
    fcarve(m, STONE, [rr_prism(cx, cz, 7.0, 10.0, 2.2, 0.0, 3.2), rr_prism(cx, cz, 7.35, 10.35, 2.45, 2.95, 3.6), rr_prism(cx, cz, 7.6, 10.6, 2.6, 0.0, 0.45)],
           [], bevel=0.22, segs=3, cuts1=[rr_prism(cx, cz, 6.0, 9.0, 1.6, 0.9, 5.0)])
    fall(m, TEAL, [rr_prism(cx, cz, 6.02, 9.02, 1.62, 2.55, 2.75)], kind='glass')
    fz(m, STONE, [flathe([(0.0, 0.0), (2.0, 0.0), (2.0, 0.4), (1.4, 0.9), (1.1, 1.6), (0.9, 2.1), (0.9, 5.6), (1.2, 5.9), (2.3, 6.5), (2.6, 7.4), (2.4, 7.6), (0.0, 7.6)], cx, 0.9, cz, segs=32),
                  flathe([(0.0, 0.0), (0.45, 0.0), (0.3, 0.6), (0.12, 0.95), (0.0, 1.05)], cx, 8.4, cz, segs=16)], bevel=0.0)
    fall(m, TEAL, [fcyY(cx, 8.25, cz, 2.2, 0.12, segs=32)], kind='glass')

def well(cx, cz, r, top):
    """a street well (batch 4: "a well with a lone post"): ONE stone well-head, battered, with its moulded coping and
    the dark water deep in it; a timber frame (two square posts, a beam and a little gabled roof), the winch drum with
    its crank, the rope and a bucket"""
    m = 'bz_pot'
    fcarve(m, STONE, [flathe([(0.0, 0.0), (r + 0.35, 0.0), (r + 0.35, 0.5), (r, 0.8), (r, top - 0.7), (r + 0.3, top - 0.45), (r + 0.3, top), (0.0, top)], cx, 0.0, cz, segs=32)],
           [], bevel=0.0, cuts1=[fcyY(cx, 1.0, cz, r - 0.75, top + 2.0, segs=32)])
    fall(m, '2e3b3c', [fcyY(cx, top - 2.6, cz, r - 0.72, 0.1, segs=32)])
    fr = []
    for s in (-1, 1):
        px = cx + s * (r - 0.25)
        fr.append(fb(px - 0.38, top - 0.3, cz - 0.38, px + 0.38, top + 5.0, cz + 0.38))
    fr.append(fb(cx - r - 0.3, top + 4.7, cz - 0.42, cx + r + 0.3, top + 5.35, cz + 0.42))
    fz(m, WOOD2, fr, bevel=0.12, segs=2)
    fz(m, WOOD, [fb(cx - r - 0.8, -0.14, 0.0, cx + r + 0.8, 0.14, 2.4, M=Tr(0, top + 5.9, cz) @ Rx(0.6)),          # the little gabled roof
                 fb(cx - r - 0.8, -0.14, -2.4, cx + r + 0.8, 0.14, 0.0, M=Tr(0, top + 5.9, cz) @ Rx(-0.6))], bevel=0.06, segs=1)
    dr = [FK.cyl(0.55, cx - r + 0.75, cx + r - 0.75, segs=16, axis='x', M=Tr(0, top + 3.3, cz)),
          frod((cx + r + 0.15, top + 3.3, cz), (cx + r + 0.15, top + 2.3, cz), 0.12, segs=6), frod((cx + r + 0.15, top + 2.3, cz), (cx + r + 0.75, top + 2.3, cz), 0.12, segs=6)]
    fz(m, WOOD, dr, bevel=0.04, segs=1)
    fall(m, ROPE, [frod((cx, top + 2.8, cz), (cx, top + 0.95, cz), 0.07, segs=6)])
    fz(m, WOOD2, [flathe([(0.0, 0.0), (0.42, 0.0), (0.55, 0.9), (0.48, 0.9), (0.38, 0.1), (0.0, 0.1)], cx, top + 0.1, cz, segs=14)], bevel=0.0)

def stair_house(x0, z0, x1, top, z1):
    """a stair-house on a roof (batch 4: "a plain cube"): ONE plaster body with its arched doorway cut in (dark at the
    back), a rounded cap proud of its top, two beam ends under the cap"""
    m = 'bz_house'
    sg = 1 if x0 < 0 else -1
    fx = x1 if x0 < 0 else x0
    zc = (z0 + z1) / 2
    door = FK.bm_solid(arch_bm('x', fx, H, zc, 1.3, 5.4, -sg * 0.6, sg * 1.0))
    fcarve(m, PLASTER2, [fb(x0, H - 0.1, z0, x1, top - 0.6, z1)], [door], bevel=0.4, segs=3, cut_bevel=0.05)
    K.put(m, 'plastic', DARK, arch_bm('x', fx - sg * 0.46, H, zc, 1.26, 5.36, -sg * 0.06, 0.0))   # (0.08 clear of the recess: zfightfix's tolerance is 0.02)
    fz(m, PLASTER, [fb(x0 - 0.18, top - 0.75, z0 - 0.18, x1 + 0.18, top - 0.35, z1 + 0.18)], bevel=0.12, segs=2)   # (critic r1: a coping, not a lid)
    fz(m, PLASTER, [fb(x0 + 0.1, top - 0.4, z0 + 0.1, x1 - 0.1, top + 0.5, z0 + 0.55), fb(x0 + 0.1, top - 0.4, z1 - 0.55, x1 - 0.1, top + 0.5, z1 - 0.1),
                    fb(x0 + 0.1, top - 0.4, z0 + 0.1, x0 + 0.55, top + 0.5, z1 - 0.1), fb(x1 - 0.55, top - 0.4, z0 + 0.1, x1 - 0.1, top + 0.5, z1 - 0.1)], bevel=0.15, segs=2)
    for (ax_, sg_, c_) in (('z', -1, z0), ('z', 1, z1), ('x', -sg, x1 if sg < 0 else x0)):
        if ax_ == 'z': arched(m, DARK, ('z', sg_), (x0 + x1) / 2, H + 2.4, c_, 1.6, 2.8, depth=0.3)
        else: arched(m, DARK, ('x', sg_), c_, H + 2.4, zc, 1.6, 2.8, depth=0.3)
    for zz in (z0 + 1.4, z1 - 1.4):
        a_, b_ = sorted((fx - sg * 0.2, fx + sg * 0.7))
        B('bz_wood', WOOD, a_, top - 1.55, zz - 0.38, b_, top - 0.8, zz + 0.38, bev=0.1)

def dune(x, z, Ld, Wd, Hd, yaw, col, nu=40, nv=24):
    """a crescent dune (batch 4: "pancakes"): a gentle windward slope up to a sharp crest, a steep lee face, the crest
    bending downwind toward its horns; a height field, its edges sunk into the plain"""
    bm = bmesh.new()
    rows = []
    for i in range(nu + 1):
        u = -Ld / 2 + Ld * i / nu
        row = []
        for j in range(nv + 1):
            v = -Wd / 2 + Wd * j / nv
            q = (2 * v / Wd) ** 2
            g = max(0.0, 1 - q) ** 0.6
            c = 0.12 * Ld + 0.3 * Ld * q
            tt = u - c
            f = max(0.0, 1 + tt / (0.62 * Ld)) ** 1.5 if tt < 0 else max(0.0, 1 - tt / (0.1 * Ld + 0.1 * Ld * q))
            row.append(bm.verts.new((u, Hd * f * g - 0.6, v)))
        rows.append(row)
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
    for f in bm.faces:
        if f.normal.y < 0: f.normal_flip()
    K.put('bz_far', 'plastic', col, bm, Tr(x, -1.4, z) @ Ry(yaw))

def far_hamlet(x, z, h, seed):
    """a far tower and its hamlet on the dunes (batch 4: thin "pillars"): a stout battered tower with a crenellated
    top and a dome, two low houses against it: ONE plaster body"""
    r = random.Random(seed)
    parts = [flathe([(0.0, 0.0), (13.0, 0.0), (11.5, h), (0.0, h)], x, -1.0, z, segs=4)]
    parts.append(fb(x + 6.0, -1.0, z - 9.0, x + 22.0, 10.0 + r.random() * 4, z + 5.0))
    parts.append(fb(x - 20.0, -1.0, z - 4.0, x - 5.0, 8.0 + r.random() * 4, z + 10.0))
    for k in range(8):
        a = math.pi * k / 4
        parts.append(fb(x + 7.0 * math.cos(a) - 1.4, h - 0.2, z + 7.0 * math.sin(a) - 1.4, x + 7.0 * math.cos(a) + 1.4, h + 2.4, z + 7.0 * math.sin(a) + 1.4))
    fz('bz_far', PLASTER2, parts, bevel=0.6, segs=2)
    dome('bz_far', PLASTER, x, h - 0.3, z, 5.0, 5.5, segs=16, steps=5)
    for (cx_, cz_, hh) in ((x + 14.0, z + 5.0, 6.0), (x - 12.5, z + 10.0, 5.0)):       # (critic r1: "bare cubes") dark windows
        K.put('bz_far', 'plastic', DARK, arch_bm('z', cx_, hh * 0.35, cz_, 1.4, hh * 0.55, -0.2, 0.08, n=10))
    K.put('bz_far', 'plastic', DARK, arch_bm('z', x, h * 0.55, z + 11.6 * 0.72 + 0.2, 1.6, 4.0, -0.4, 0.1, n=10))

def frond_pt(base, yaw, length, width, droop, lift):
    """a leaf card closing to a point (the owner's foliage rule: leaf cards, not blobs)"""
    bm = bmesh.new()
    n = 15
    top_, bot = [], []
    for i in range(n + 1):
        tt = i / n
        xx = length * tt
        yy = lift * length * tt - droop * length * tt * tt
        w = max(0.012, width * math.sin(math.pi * min(0.97, 0.15 + tt * 0.95)) * (1 - 0.15 * tt) * (1.0 - tt ** 3))
        if 0 < i < n: w *= 0.78 if i % 2 else 1.0
        fold = 0.18 * w
        top_.append([Vector((xx, yy + fold * f, s * w)) for (s, f) in ((-1, 0.0), (0, 1.0), (1, 0.0))])
        bot.append([Vector((xx, yy + fold * f - 0.1, s * w)) for (s, f) in ((-1, 0.0), (0, 1.0), (1, 0.0))])
    M = Matrix.Translation(base) @ Matrix.Rotation(yaw, 4, 'Y')
    T_ = [[bm.verts.new(M @ v) for v in r_] for r_ in top_]
    B_ = [[bm.verts.new(M @ v) for v in r_] for r_ in bot]
    for i in range(n):
        for k in range(2):
            bm.faces.new((T_[i][k], T_[i + 1][k], T_[i + 1][k + 1], T_[i][k + 1]))
            bm.faces.new((B_[i][k + 1], B_[i + 1][k + 1], B_[i + 1][k], B_[i][k]))
        for k in (0, 2):
            bm.faces.new((T_[i][k], B_[i][k], B_[i + 1][k], T_[i + 1][k]))
    bm.faces.new((T_[0][0], T_[0][1], T_[0][2], B_[0][2], B_[0][1], B_[0][0]))
    bm.faces.new((T_[n][2], T_[n][1], T_[n][0], B_[n][0], B_[n][1], B_[n][2]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm

def wall_ring(m, col, prof, nseg=128):
    """the oval town wall's run swept round the ellipse in one piece (batch 4: "a square base": 64 boxes met at angles):
    prof [(offset outward from the wall line, y)], closed"""
    bm = bmesh.new()
    rings = []
    for k in range(nseg):
        t_ = 2 * math.pi * k / nseg
        p = Vector((L.A_ * math.cos(t_), 0, L.B_ * math.sin(t_)))
        tg = Vector((-L.A_ * math.sin(t_), 0, L.B_ * math.cos(t_))).normalized()
        nrm = Vector((tg.z, 0, -tg.x))
        if nrm.dot(p) < 0: nrm = -nrm
        rings.append([bm.verts.new(p + nrm * o + Vector((0, y, 0))) for (o, y) in prof])
    n = len(prof)
    for k in range(nseg):
        a_, b_ = rings[k], rings[(k + 1) % nseg]
        for j in range(n):
            bm.faces.new((a_[j], a_[(j + 1) % n], b_[(j + 1) % n], b_[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K.put(m, 'plastic', col, bm)

def openp(x, y, z):
    return not L.segment_blocked((x, y, z), (x, y, z))

# ---------------------------------------------------------------- pieces
def dome(m, col, x, y, z, r, h, segs=20, steps=6, kind='plastic'):
    prof = [(0, 0), (r, 0)] + [(r * math.cos(t), h * math.sin(t)) for t in (math.pi / 2 * k / steps for k in range(1, steps))] + [(0, h)]
    lathe(m, col, prof, x, y, z, segs=segs, kind=kind)

def arched(m, col, face, x, y0, z, w, h, depth=0.3, frame=None):
    """a round-headed opening on an axis face: face = ('x' | 'z', outward sign). The opening ONE prism (batch 4: a box
    and a cylinder met in a crease) only a hair proud, inside a reveal frame standing 0.16 proud round it (critic r1:
    "dark shapes stuck on the wall, not openings"): the frame's inner faces read as the opening's depth"""
    ax, sg = face
    r = w / 2
    K.put(m, 'plastic', col, sharpen(arch_bm(ax, x, y0, z, r, h, -sg * depth, sg * 0.03, n=24)))
    fr = frame or (STONE if col != DARK else PLASTER2)
    t_ = min(0.55, max(0.3, w * 0.12))
    ro, ri, yc = r + t_, r, y0 + h - r
    pts = [(-ro, y0), (-ri, y0)] + [(-ri * math.cos(math.pi * k / 24), yc + ri * math.sin(math.pi * k / 24)) for k in range(25)] + \
          [(ri, y0), (ro, y0)] + [(ro * math.cos(math.pi * k / 24), yc + ro * math.sin(math.pi * k / 24)) for k in range(25)]   # (critic r2: the head curves alike)
    pts = [p for i, p in enumerate(pts) if i == 0 or abs(p[0] - pts[i - 1][0]) + abs(p[1] - pts[i - 1][1]) > 1e-6]
    fz_frame = outline_bm(ax, x, z, pts, -sg * 0.12, sg * 0.16) if ax == 'z' else outline_bm(ax, x, z, pts, -sg * 0.12, sg * 0.16)
    K.put(m, 'plastic', fr, sharpen(fz_frame))

def face_dress(m, x0, z0, x1, z1, top, seed):
    """windows, a door or two, beam ends on each face of a building box that looks onto open ground"""
    r = random.Random(seed)
    faces = [('z', -1, z0, x0, x1), ('z', 1, z1, x0, x1), ('x', -1, x0, z0, z1), ('x', 1, x1, z0, z1)]
    for (ax, sg, c, a0, a1) in faces:
        ln = a1 - a0
        if ln < 6: continue
        n = max(1, int(ln // 9))
        for i in range(n):
            u = a0 + ln * (i + 0.5) / n
            px, pz = (u, c + sg * 2.0) if ax == 'z' else (c + sg * 2.0, u)
            if not openp(px, 4.0, pz) and not openp(px, top + 3.0, pz): continue
            street = openp(px, 4.0, pz)
            if top > 12 and openp(px, 10.0, pz) or (top > 12 and street):
                if ax == 'z': arched(m, DARK, ('z', sg), u, 8.0, c, 2.4, 4.2)
                else: arched(m, DARK, ('x', sg), c, 8.0, u, 2.4, 4.2)
            if street and r.random() < 0.3 and ln > 12:
                uu = u + (3.0 if i % 2 else -3.0)
                if not (a0 + 2.6 < uu < a1 - 2.6): continue                 # (critic r1: a leaf off the wall's end read as a gravestone)
                if ax == 'z': arched(m, WOOD2, ('z', sg), uu, 0.0, c, 3.6, 6.8, depth=0.45)
                else: arched(m, WOOD2, ('x', sg), c, 0.0, uu, 3.6, 6.8, depth=0.45)
        # beam ends along the top
        k = 0
        u = a0 + 2.0
        while u < a1 - 1.5:
            px, pz = (u, c + sg * 1.0) if ax == 'z' else (c + sg * 1.0, u)
            if openp(px, top - 2.5, pz):
                a_, b_ = sorted((c - sg * 0.2, c + sg * 0.75))           # (batch 4: square timber ends, not round pegs)
                if ax == 'z': B('bz_wood', WOOD, u - 0.4, top - 2.8, a_, u + 0.4, top - 2.0, b_, bev=0.12)
                else: B('bz_wood', WOOD, a_, top - 2.8, u - 0.4, b_, top - 2.0, u + 0.4, bev=0.12)
            u += 3.2

def house(x0, z0, x1, z1, top, seed, col=None):
    m = 'bz_house'
    B(m, col or (PLASTER if seed % 3 else PLASTER2), x0, 0, z0, x1, top, z1, bev=0.45, segs=2)
    B(m, PLINTH, x0 - 0.12, 0, z0 - 0.12, x1 + 0.12, 1.4, z1 + 0.12, bev=0.25)
    B('bz_roof', ROOFC, x0 + 0.35, top - 0.2, z0 + 0.35, x1 - 0.35, top + 0.02, z1 - 0.35, bev=0.0)
    face_dress(m, x0, z0, x1, z1, top, seed)

def round_pot(m, x, z, r, h, y0=0.0, col=CLAY):
    """a clay pot (critic r1: "few facets, an open seam in its rim"): ONE closed turned body, 32 sides"""
    bm_ = FK.fuse('plastic', col, [flathe([(0.0, 0.0), (r * 0.62, 0.0), (r * 0.8, h * 0.08), (r * 0.95, h * 0.22), (r, h * 0.45), (r * 0.95, h * 0.62), (r * 0.85, h * 0.78),
                         (r * 0.6, h * 0.9), (r * 0.55, h * 0.93), (r * 0.64, h * 0.97), (r * 0.64, h), (r * 0.48, h), (r * 0.42, h * 0.95), (0.0, h * 0.95)], x, y0, z, segs=32)], bevel=0.0, emit=False)
    K.put(m, 'plastic', col, sharpen(bm_, 40.0))                                # (critic r2: a sawtooth inside the lip)

def palm(x, z, h):
    m = 'bz_palm'
    lean = Vector(((rnd.random() - 0.5) * 3, 0, (rnd.random() - 0.5) * 3))
    pts = [Vector((x, 0, z)) + lean * (k / 10) ** 2 + Vector((0, h * k / 10, 0)) for k in range(11)]
    G.tube(m, TRUNK, pts, [1.25 - 0.45 * k / 10 for k in range(11)], segs=10)
    for k in range(1, 10, 2):
        p = pts[k]
        ring(m, '7d6449', p.x, p.y - 0.25, p.y + 0.25, p.z, 0.0, 1.32 - 0.45 * k / 10, segs=10)
    top = pts[-1]
    for i in range(9):
        a = 2 * math.pi * i / 9 + rnd.random() * 0.3
        d = Vector((math.cos(a), 0, math.sin(a)))
        L1 = 7.5 + rnd.random() * 2
        mid = top + d * (L1 * 0.5) + Vector((0, 1.6, 0))
        end = top + d * L1 + Vector((0, -2.8, 0))
        yaw = math.atan2(-d.z, d.x)                       # (batch 4: leaf cards, not squashed balls)
        K.put(m, 'plastic', LEAF if i % 2 else LEAF2, frond_pt(top + Vector((0, -0.4, 0)), yaw, L1, 1.9, 0.8 + (i % 3) * 0.12, 0.75))
    fz(m, '7d6449', [flathe([(0.0, -1.3), (0.9, -1.2), (1.45, -0.6), (1.5, 0.1), (1.1, 0.6), (0.5, 0.85), (0.0, 0.9)], top.x, top.y - 0.3, top.z, segs=16)], bevel=0.0)

def stall_dress(x0, z0, x1, z1, top, seed):
    """a market stall on its counter box (batch 4: "a box on thin poles, blobs on it"): ONE wooden counter with its
    panels sunk and a kick recess, a thick top board; produce in a crate, sacks with tied necks or a pot; four stout
    poles; the awning a framed cloth with a scalloped valance along both long sides"""
    m = 'bz_stall'
    r = random.Random(seed)
    along = (x1 - x0) >= (z1 - z0)
    ln = (x1 - x0) if along else (z1 - z0)
    n = max(2, int(ln / 2.2))
    cuts = []
    for k in range(n):
        a_ = (x0 if along else z0) + 0.5 + k * (ln - 1.0) / n
        b_ = a_ + (ln - 1.0) / n - 0.3
        if along: cuts += [fb(a_, 0.8, z0 - 1, b_, top - 1.0, z0 + 0.12), fb(a_, 0.8, z1 - 0.12, b_, top - 1.0, z1 + 1)]
        else: cuts += [fb(x0 - 1, 0.8, a_, x0 + 0.12, top - 1.0, b_), fb(x1 - 0.12, 0.8, a_, x1 + 1, top - 1.0, b_)]
    if along: cuts += [fb(x0 - 1, -1, z0 - 1, x1 + 1, 0.4, z0 + 0.22), fb(x0 - 1, -1, z1 - 0.22, x1 + 1, 0.4, z1 + 1)]
    else: cuts += [fb(x0 - 1, -1, z0 - 1, x0 + 0.22, 0.4, z1 + 1), fb(x1 - 0.22, -1, z0 - 1, x1 + 1, 0.4, z1 + 1)]
    fcarve(m, WOOD, [fb(x0, 0, z0, x1, top - 0.4, z1)], cuts, bevel=0.25, segs=2, cut_bevel=0.03)
    fz(m, WOOD2, [fb(x0 - 0.18, top - 0.45, z0 - 0.18, x1 + 0.18, top, z1 + 0.18)], bevel=0.12, segs=2)
    for i in range(3):
        u = (i + 0.5) / 3
        gx, gz = (x0 + (x1 - x0) * u, (z0 + z1) / 2) if along else ((x0 + x1) / 2, z0 + (z1 - z0) * u)
        kind = r.randrange(3)
        if kind == 0: produce_crate(m, gx, top, gz, along, seed * 7 + i)
        elif kind == 1: sack(m, gx, top, gz, 0.85)
        else: round_pot(m, gx, gz, 0.6, 1.2, y0=top, col=CLAY)
    poles = []
    for (px, pz) in ((x0 + 0.3, z0 + 0.3), (x1 - 0.3, z0 + 0.3), (x0 + 0.3, z1 - 0.3), (x1 - 0.3, z1 - 0.3)):
        poles += [fcyY(px, top - 0.1, pz, 0.22, 7.95 - top, segs=8), fb(px - 0.32, 7.55, pz - 0.32, px + 0.32, 7.85, pz + 0.32)]
    fz(m, WOOD2, poles, bevel=0.05, segs=1)
    col = [CLOTH, CLOTH2, CLOTH3][seed % 3]
    fz(m, WOOD2, [fb(x0 - 0.85, 7.8, z0 - 0.85, x1 + 0.85, 8.05, z0 - 0.6), fb(x0 - 0.85, 7.8, z1 + 0.6, x1 + 0.85, 8.05, z1 + 0.85),
                  fb(x0 - 0.85, 7.8, z0 - 0.6, x0 - 0.6, 8.05, z1 + 0.6), fb(x1 + 0.6, 7.8, z0 - 0.6, x1 + 0.85, 8.05, z1 + 0.6)], bevel=0.05, segs=1)
    B('bz_cloth', col, x0 - 0.7, 8.0, z0 - 0.7, x1 + 0.7, 8.22, z1 + 0.7, bev=0.06)
    if along:
        for zz in (z0 - 0.78, z1 + 0.78):
            K.put('bz_cloth', 'plastic', col, outline_bm('z', 0.0, zz, valance_pts(x0 - 0.8, x1 + 0.8, 8.0, 0.45), -0.05, 0.05))
    else:
        for xx in (x0 - 0.78, x1 + 0.78):
            K.put('bz_cloth', 'plastic', col, outline_bm('x', xx, 0.0, valance_pts(z0 - 0.8, z1 + 0.8, 8.0, 0.45), -0.05, 0.05))

def springboard(p):
    """a canvas springboard on its pad (batch 4: "a daybed with ball knobs"; r2: "the springs don't show"): ONE wooden
    frame up on short corner legs, the teal canvas taut at its top, laced to the rails, and a row of fat coil springs
    under the rails all round, between the legs, where the street sees them"""
    x0, y0, z0, x1, y1, z1 = p[:6]
    m = 'bz_pad'
    fr = [fb(x0, y1 - 0.35, z0, x1, y1, z0 + 0.6), fb(x0, y1 - 0.35, z1 - 0.6, x1, y1, z1), fb(x0, y1 - 0.35, z0 + 0.4, x0 + 0.6, y1, z1 - 0.4),
          fb(x1 - 0.6, y1 - 0.35, z0 + 0.4, x1, y1, z1 - 0.4)]
    for (px, pz) in ((x0, z0), (x1 - 0.7, z0), (x0, z1 - 0.7), (x1 - 0.7, z1 - 0.7)):
        fr.append(fb(px + 0.03, 0.0, pz + 0.03, px + 0.67, y1 - 0.3, pz + 0.67))
    fz(m, WOOD, fr, bevel=0.1, segs=2)
    B(m, TEAL, x0 + 0.5, y1 - 0.16, z0 + 0.5, x1 - 0.5, y1 - 0.04, z1 - 0.5, bev=0.03)
    lace = []
    for k in range(int((x1 - x0 - 1.4) / 0.9) + 1):
        xx = x0 + 0.9 + k * 0.9
        for (za, zb) in ((z0 + 0.3, z0 + 0.62), (z1 - 0.62, z1 - 0.3)):
            lace.append(frod((xx, y1 - 0.02, za), (xx, y1 - 0.06, zb), 0.05, segs=5))
    fall(m, ROPE, lace)
    sp = []
    def coil(cx, cz):
        for yy in (0.05, 0.2, 0.35):
            sp.append(FK.lathe_solid([(0.16, 0.0), (0.3, 0.0), (0.3, 0.09), (0.16, 0.09)], segs=10, M=Tr(cx, yy, cz) @ UPm))
    xx = x0 + 1.3
    while xx < x1 - 1.2:
        coil(xx, z0 + 0.3); coil(xx, z1 - 0.3); xx += 1.05
    zz = z0 + 1.3
    while zz < z1 - 1.2:
        coil(x0 + 0.3, zz); coil(x1 - 0.3, zz); zz += 1.05
    fall(m, '5d5650', sp)

def rope_rail(m, a, b, y, posts=3.0):
    """a rope rail (critic r1: "spindly"): squared posts with a turned knob, a hand rope and a knee rope sagging between
    them, a wrap of rope round each post"""
    p0, p1 = Vector((a[0], y, a[1])), Vector((b[0], y, b[1]))
    n = max(1, int((p1 - p0).length // posts))
    ps = []
    for i in range(n + 1):
        p = p0.lerp(p1, i / n)
        ps += [fb(p.x - 0.3, y - 3.5, p.z - 0.3, p.x + 0.3, y + 0.15, p.z + 0.3), flathe([(0.0, 0.0), (0.36, 0.0), (0.4, 0.2), (0.24, 0.45), (0.0, 0.5)], p.x, y + 0.1, p.z, segs=10)]
    fz(m, WOOD2, ps, bevel=0.06, segs=1)
    for (yy, rr_, sg_) in ((y - 0.15, 0.16, 0.4), (y - 1.7, 0.12, 0.3)):
        for i in range(n):
            q0, q1 = p0.lerp(p1, i / n), p0.lerp(p1, (i + 1) / n)
            G.tube(m, ROPE, [q0.lerp(q1, k / 8) + Vector((0, yy - y - sg_ * math.sin(math.pi * k / 8), 0)) for k in range(9)], rr_, segs=6)

# ================================================================ dress the layout
# the street's flagstones (none under houses), the roofs' surfaces are drawn with the houses
blocks = [b for b in L.SOLID if b[6] in ('block', 'edge', 'wall') and b[1] <= 0.0 and b[4] > 3.0]
def under_house(x, z):
    for b in blocks:
        if b[0] < x < b[3] and b[2] < z < b[5]: return True
    return not L.inside(x, z, -2.0)
TS = 8.0
for b in L.SOLID:
    if b[6] != 'paving': continue
    x0, y0, z0, x1, y1, z1, _ = b
    x = math.floor(x0 / TS) * TS
    while x < x1:
        z = math.floor(z0 / TS) * TS
        while z < z1:
            a0, a1, c0, c1 = max(x, x0), min(x + TS, x1), max(z, z0), min(z + TS, z1)
            if a1 - a0 > 0.5 and c1 - c0 > 0.5 and not under_house((a0 + a1) / 2, (c0 + c1) / 2):
                B('bz_ground', SAND if (int(x / TS) + int(z / TS)) % 3 else 'd6bf9b', a0 + 0.08, -0.5, c0 + 0.08, a1 - 0.08, 0.0, c1 - 0.08, bev=0.0)
            z += TS
        x += TS
# the joints: one plate under the whole town (round the pool)
# (critic r2: the rectangle of it showed round the oval wall as "a square base") ONE plate in the wall's oval, the
# pool's square left open; its edge sits under the wall's plinth
def ground_plate():
    bm = bmesh.new()
    n = 128
    outer = [bm.verts.new(((L.A_ + 5.0) * math.cos(2 * math.pi * k / n), -0.07, (L.B_ + 5.0) * math.sin(2 * math.pi * k / n))) for k in range(n)]
    P_ = L.POOL + 0.02
    inner = [bm.verts.new((x, -0.07, z)) for (x, z) in ((-P_, -P_), (P_, -P_), (P_, P_), (-P_, P_))]
    edges = [bm.edges.new((outer[k], outer[(k + 1) % n])) for k in range(n)] + [bm.edges.new((inner[k], inner[(k + 1) % 4])) for k in range(4)]
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=edges)
    for f in bm.faces:
        if f.normal.y < 0: f.normal_flip()
    K.put('bz_ground', 'plastic', SAND2, bm)
ground_plate()

# the houses: every solid block that stands on the street
for i, b in enumerate(L.SOLID):
    x0, y0, z0, x1, y1, z1, mm = b
    if mm == 'block' and y0 == 0.0 and y1 <= H + 0.01 and (x1 - x0) > 3 and (z1 - z0) > 3:
        if abs(x0) < 37 and abs(x1) < 37: continue                    # (the caravanserai: its own)
        house(x0, z0, x1, z1, y1, i)
# the dead space behind: taller house backs (look only; nothing reaches them)
for i, b in enumerate(L.SOLID):
    x0, y0, z0, x1, y1, z1, mm = b
    if mm == 'edge' and y0 == 0.0 and y1 > 100:
        mx_, mz_ = (max(x0, -L.A_ - 4) + min(x1, L.A_ + 4)) / 2, (max(z0, -L.B_ - 4) + min(z1, L.B_ + 4)) / 2
        if (mx_ / L.A_) ** 2 + (mz_ / L.B_) ** 2 > 0.92: continue           # (critic r1: outside the oval wall they made a square base)
        cx0, cx1 = max(x0, -L.A_ - 4), min(x1, L.A_ + 4)
        cz0, cz1 = max(z0, -L.B_ - 4), min(z1, L.B_ + 4)
        top = 22.0 + (i % 3) * 2.0           # (under the town wall's top, so nothing shows over it)
        B('bz_back', PLASTER2 if i % 2 else PLASTER, cx0, 0, cz0, cx1, top, cz1, bev=0.6)
        face_dress('bz_back', cx0, cz0, cx1, cz1, top, 1000 + i)
        dome('bz_back', PLASTER, (cx0 + cx1) / 2, top - 0.2, (cz0 + cz1) / 2, min(cx1 - cx0, cz1 - cz0) * 0.22, min(cx1 - cx0, cz1 - cz0) * 0.18) if min(cx1 - cx0, cz1 - cz0) > 14 and i % 2 == 0 else None
# the souk: its roof slab (from the layout), wooden beams under it, lanterns, arches at its ends
for s in (1, -1):
    X = lambda v: s * v
    B('bz_house', PLASTER2, X(-128), 10.0, -58.0, X(-40), H, -38.0, bev=0.4)
    B('bz_roof', ROOFC, X(-127.6), H - 0.2, -57.6, X(-40.4), H + 0.02, -38.4, bev=0.0)
    xx = -126.0
    while xx < -41:
        B('bz_wood', WOOD2, X(xx) - 0.35, 9.0, -58.0, X(xx) + 0.35, 10.0, -38.0, bev=0.1)
        xx += 5.0
    for xx in (-118.0, -98.0, -78.0, -58.0):
        souk_lantern(X(xx), 6.0, -48.0)
        light('point', X(xx), 6.6, -48.0, (0, -1, 0), 1.1, 22, 0, 'ffcf96')
    for xe in (-128.0, -40.0):
        B('bz_house', PLASTER, X(xe) - 0.5, 8.6, -58.0, X(xe) + 0.5, 10.4, -38.0, bev=0.3)
# the market hall: plaster walls with its doors, columns, the fountain, the dome on its drum
mh = 'bz_hall'
for b in L.SOLID:
    x0, y0, z0, x1, y1, z1, mm = b
    if mm == 'wall' and y1 <= 14.01 and abs(x0) <= 36.01 and abs(x1) <= 36.01 and z1 <= -39.9:
        B(mh, PLASTER, x0, y0, z0, x1, y1, z1, bev=0.3)
B(mh, PLASTER2, -36.0, 14.0, -80.0, 36.0, H, -40.0, bev=0.4)
B('bz_roof', ROOFC, -35.6, H - 0.2, -79.6, 35.6, H + 0.02, -40.4, bev=0.0)
B(mh, WOOD2, -32.0, 13.2, -76.0, 32.0, 14.0, -44.0, bev=0.0)                    # the ceiling
for xx in range(-28, 29, 8):
    B('bz_wood', WOOD, xx - 0.4, 12.4, -76.0, xx + 0.4, 13.2, -44.0, bev=0.1)
for (cx, cz, r, y0, y1, mm) in L.ROUNDS:
    if mm == 'stone' and r < 2 and y1 <= 14.01:
        lathe(mh, STONE, [(0, 0), (r + 0.5, 0), (r + 0.5, 0.8), (r, 1.2), (r, y1 - 1.4), (r + 0.6, y1 - 0.6), (r + 0.6, y1), (0, y1)], cx, 0, cz, segs=14)
hall_fountain()
lathe(mh, PLASTER, [(0, 0), (11.0, 0), (11.0, 8.4), (11.5, 8.8), (11.5, 9.2), (0, 9.2)], 0, H, -60.0, segs=40)
dome(mh, TEAL, 0, H + 9.0, -60.0, 11.0, 10.5, segs=36, steps=8)
cyl(mh, STONE, 0, H + 19.3, -60.0, 0.5, 3.0, segs=10, bev=0.12)
sphere(mh, STONE, 0, H + 22.6, -60.0, 0.8, segs=12, rings_=8)
for k in range(12):                              # small arched windows round the drum
    a = 2 * math.pi * k / 12
    Bc(mh, DARK, 11.0 * math.cos(a), H + 4.5, -60.0 + 11.0 * math.sin(a), 0.5, 3.4, 1.8, bev=0.15, yaw=-a)
for s in (1, -1):                                # door frames
    B(mh, STONE, s * 36.0 - 0.6, 0.0, -57.2, s * 36.0 + 0.6, 13.2, -56.0, bev=0.3); B(mh, STONE, s * 36.0 - 0.6, 0.0, -44.0, s * 36.0 + 0.6, 13.2, -42.8, bev=0.3)
    B(mh, STONE, s * 36.0 - 0.6, 12.0, -57.2, s * 36.0 + 0.6, 13.2, -42.8, bev=0.3)
B(mh, STONE, -7.2, 0.0, -40.6, -6.0, 13.2, -39.4, bev=0.3); B(mh, STONE, 6.0, 0.0, -40.6, 7.2, 13.2, -39.4, bev=0.3); B(mh, STONE, -7.2, 12.0, -40.6, 7.2, 13.2, -39.4, bev=0.3)
for xx in (-24.0, -12.0, 12.0, 24.0):
    arched(mh, DARK, ('z', 1), xx, 4.0, -40.0, 3.0, 6.5)
for (xx, zz) in ((-20.0, -70.0), (20.0, -70.0), (0.0, -74.0)):
    light('point', xx, 11.5, zz, (0, -1, 0), 1.0, 26, 0, 'ffd9a8')
# the caravanserai: an arcade along its plaza face, its wind tower with vents
mc = 'bz_cara'
B(mc, PLASTER, -36.0, 0.0, 44.0, 36.0, H, 80.0, bev=0.45)
B(mc, PLINTH, -36.12, 0, 43.88, 36.12, 1.4, 80.12, bev=0.25)
B('bz_roof', ROOFC, -35.6, H - 0.2, 44.4, 35.6, H + 0.02, 79.6, bev=0.0)
for xx in range(-30, 31, 6):
    if abs(xx) < 3: continue
    arched(mc, DARK, ('z', -1), xx, 0.0, 44.0, 4.0, 8.0, depth=0.6)
B(mc, PLASTER2, -5.0, H, 57.0, 5.0, 46.0, 67.0, bev=0.4)
for (ax, sg, c) in (('z', -1, 57.0), ('z', 1, 67.0), ('x', -1, -5.0), ('x', 1, 5.0)):
    for u in (-2.6, 0.0, 2.6):
        if ax == 'z': B(mc, DARK, u - 0.7, 38.0, c - sg * 0.3, u + 0.7, 44.0, c + sg * 0.06, bev=0.0)
        else: B(mc, DARK, c - sg * 0.3, 38.0, 62.0 + u - 0.7, c + sg * 0.06, 44.0, 62.0 + u + 0.7, bev=0.0)
B(mc, PLASTER, -5.6, 46.0, 56.4, 5.6, 47.2, 67.6, bev=0.4)
face_dress(mc, -36.0, 44.0, 36.0, 80.0, H, 77)
# the pool: a stone kerb, teal tiles on its floor and walls; the well house on the island
mp = 'bz_pool'
P = L.POOL
B(mp, STONE, -P - 1.2, -0.25, -P - 1.2, P + 1.2, 0.35, -P, bev=0.3); B(mp, STONE, -P - 1.2, -0.25, P, P + 1.2, 0.35, P + 1.2, bev=0.3)
B(mp, STONE, -P - 1.2, -0.25, -P, -P, 0.35, P, bev=0.3); B(mp, STONE, P, -0.25, -P, P + 1.2, 0.35, P, bev=0.3)
B(mp, TEAL2, -P, -8.4, -P, P, -8.0, P, bev=0.0)
for (a, b, c, d) in ((-P, -P, P, -P + 0.3), (-P, P - 0.3, P, P), (-P, -P, -P + 0.3, P), (P - 0.3, -P, P, P)):
    B(mp, TEAL, a, -8.0, b, c, -0.25, d, bev=0.0)
I = L.ISLAND
B(mp, STONE, -I - 0.4, -8.0, -I - 0.4, I + 0.4, 1.2, I + 0.4, bev=0.4)
B(mp, PLASTER, -I, 1.2, -I, I, 12.0, I, bev=0.4)
for (ax, sg, c) in (('z', -1, -I), ('z', 1, I), ('x', -1, -I), ('x', 1, I)):
    if ax == 'z': arched(mp, DARK, ('z', sg), 0.0, 2.4, c, 4.0, 7.5, depth=0.5)
    else: arched(mp, DARK, ('x', sg), c, 2.4, 0.0, 4.0, 7.5, depth=0.5)
dome(mp, TEAL, 0, 11.8, 0, I - 0.8, 6.5, segs=28)
sphere(mp, STONE, 0, 18.6, 0, 0.7, segs=10, rings_=6)
# parapets (rounded tops), roof clutter (stair-houses, water tanks, cloth screens)
for (x0, z0, x1, z1) in L.PARAPETS:
    B('bz_house', PLASTER, x0, H - 0.1, z0, x1, H + 2.6, z1, bev=0.2)
    B('bz_house', PLASTER2, x0 - 0.1, H + 2.5, z0 - 0.1, x1 + 0.1, H + 3.0, z1 + 0.1, bev=0.24)
for b in L.SOLID:
    x0, y0, z0, x1, y1, z1, mm = b
    if mm == 'block' and abs(y0 - H) < 0.01 and y1 < H + 8:
        stair_house(x0, z0, x1, y1, z1)
    if mm == 'wood' and abs(y0 - H) < 0.01 and y1 > H + 2:
        for k in range(4):
            xa = x0 + (x1 - x0) * k / 4
            B('bz_cloth', [CLOTH, CLOTH3, CLOTH2][k % 3], xa + 0.2, H + 1.0, z0 + 0.6, xa + (x1 - x0) / 4 - 0.2, y1 - 0.4, z1 - 0.6, bev=0.05)
        cylx('bz_wood', WOOD2, x0, x1, y1 - 0.2, (z0 + z1) / 2, 0.15, segs=6, bev=0.0)
        cyl('bz_wood', WOOD2, x0, H, (z0 + z1) / 2, 0.2, y1 - H, segs=6, bev=0.0); cyl('bz_wood', WOOD2, x1, H, (z0 + z1) / 2, 0.2, y1 - H, segs=6, bev=0.0)
for (cx, cz, r, y0, y1, mm) in L.ROUNDS:
    if mm == 'pot': round_pot('bz_pot', cx, cz, r, y1 - y0, y0=y0, col=CLAY if y0 < 1 else PLASTER2)
    if mm == 'stone' and r > 3:
        well(cx, cz, r, y1)
for (x, z) in L.PALMS: palm(x, z, 24.0 + rnd.random() * 4)
# bridges: plank decks, rope rails
for (x0, z0, x1, z1) in L.BRIDGES:
    along_z = (z1 - z0) > (x1 - x0)
    n = int((z1 - z0) / 1.1) if along_z else int((x1 - x0) / 1.1)
    for k in range(n):
        if along_z:
            za = z0 + (z1 - z0) * k / n
            B('bz_wood', WOOD if k % 2 else WOOD2, x0 + 0.1, H - 0.7, za + 0.05, x1 - 0.1, H, za + (z1 - z0) / n - 0.05, bev=0.08)
        else:
            xa = x0 + (x1 - x0) * k / n
            B('bz_wood', WOOD if k % 2 else WOOD2, xa + 0.05, H - 0.7, z0 + 0.1, xa + (x1 - x0) / n - 0.05, H, z1 - 0.1, bev=0.08)
    if along_z:
        rope_rail('bz_wood', (x0 + 0.2, z0), (x0 + 0.2, z1), H + 3.4); rope_rail('bz_wood', (x1 - 0.2, z0), (x1 - 0.2, z1), H + 3.4)
        cylx('bz_wood', WOOD2, x0, x1, H - 1.0, z0 + 0.4, 0.3, segs=6, bev=0.0); cylx('bz_wood', WOOD2, x0, x1, H - 1.0, z1 - 0.4, 0.3, segs=6, bev=0.0)
    else:
        rope_rail('bz_wood', (x0, z0 + 0.2), (x1, z0 + 0.2), H + 3.4); rope_rail('bz_wood', (x0, z1 - 0.2), (x1, z1 - 0.2), H + 3.4)
# stairs: stone steps with a plaster side wall on the open side
for b in L.SOLID:
    if b[6] == 'step':
        B('bz_stair', 'c9b48f', b[0], max(b[1], 0.0), b[2], b[3], b[4] - 0.05, b[5], bev=0.0)
        B('bz_stair', 'd6c3a0', b[0] + 0.04, b[4] - 0.08, b[2] + 0.04, b[3] - 0.04, b[4], b[5] - 0.04, bev=0.0)
for (x0, z0, x1, z1, axis, up, y0, y1) in L.STAIRS:
    # a low plaster parapet along the stair's open long side, following the slope
    if axis == 'z':
        xo = x0 if openp(x0 - 2.0, 2.0, (z0 + z1) / 2) else x1
        xw = xo - 0.5 if xo == x0 else xo
        lo_end, hi_end = (z0, z1) if up > 0 else (z1, z0)
        plate('bz_stair', PLASTER, [(lo_end, 0), (hi_end, 0), (hi_end, y1 + 1.0), (lo_end, 1.0)], 0.5, Tr(xw + 0.5, 0, 0) @ Ry(-math.pi / 2))
    else:
        zo = z0 if openp((x0 + x1) / 2, 2.0, z0 - 2.0) else z1
        zw = zo - 0.5 if zo == z0 else zo
        lo_end, hi_end = (x0, x1) if up > 0 else (x1, x0)
        plate('bz_stair', PLASTER, [(lo_end, 0), (hi_end, 0), (hi_end, y1 + 1.0), (lo_end, 1.0)], 0.5, Tr(0, 0, zw))
# the courtyard's wagons (27 Nov 2026, the vehicles pass: "Can the vehicles on all maps be made a bit better?"): the web
# game's own farm wagon over each wagon box, loaded; --box-wagons brings back the old box dressing
WEB_WAGONS = '--box-wagons' not in K.FLAGS
WAGON_BOXES = []
def web_wagons():
    """each wagon box (8 x 4.5 x 10) dressed as the web game's open wagon (public/models/p_wagon_open.glb, every face one
    flat colour sampled from its atlas, in the town's woods: vehicle_port), loaded with a roped canvas bundle out to the
    box's sides"""
    import vehicle_port as VP
    from mathutils import Matrix
    # (round 2, the critics: teal wheels were loud against the quiet town, and the tongue's crossbar lying on the paving
    # read as crossed sticks: wood wheels, the tongue unhitched and gone)
    raw = VP.port('p_wagon_open', VP.WAGON_RULES(bed=WOOD, floor=WOOD2, wheel=WOOD, iron='6a5a4e', wood=WOOD2, cargo=CLOTH, dark='4a3a30'))
    body, tongue = VP.wagon_parts(raw)
    tongue = []
    n = 0
    for (x0, y0, z0, x1, y1, z1) in WAGON_BOXES:
        cz = (z0 + z1) / 2
        yaw = 0.0 if cz < 0 else math.pi                     # (the tongues toward the courtyard's middle line)
        if '--web-wagons' in K.FLAGS:
            M = VP.fit(body, (x0 + 0.35, y0, z0, x1 - 0.35, y1 - 0.5, z1), yaw=yaw)
            n += VP.place('bz_wagon', body + tongue, M)
        else:                                       # (28 Nov 2026, main: Rivals' language: toy_vehicles.wagon)
            import toy_vehicles as TV
            M_, L_, W_, H_ = TV.place_box((x0 + 0.35, y0, z0, x1 - 0.35, y1 - 0.5, z1), yaw)
            TV.wagon('bz_wagon', M_, L_, W_, H_)
        # the load: a canvas bundle over the bed, out to the box's sides, two rope bands round it
        B('bz_wagon', CLOTH2, x0 + 0.15, 2.6, z0 + 1.6, x1 - 0.15, y1 - 0.05, z1 - 2.2, bev=0.9)
        for k in (0.33, 0.67):
            zz = z0 + 1.6 + (z1 - 2.2 - z0 - 1.6) * k
            B('bz_wagon', ROPE, x0 + 0.05, 2.5, zz - 0.18, x1 - 0.05, y1 + 0.05, zz + 0.18, bev=0.12)
    print('WAGONS: %d, the web open wagon, loaded (%d triangles placed)' % (len(WAGON_BOXES), n))

# springboards, stalls, wagons
for p in L.PADS: springboard(p)
for i, b in enumerate(L.SOLID):
    x0, y0, z0, x1, y1, z1, mm = b
    if mm == 'cover' and y0 == 0.0: stall_dress(x0, z0, x1, z1, y1, i)
    if mm == 'wood' and y0 == 0.0 and y1 < 6 and WEB_WAGONS:
        WAGON_BOXES.append((x0, y0, z0, x1, y1, z1))
    elif mm == 'wood' and y0 == 0.0 and y1 < 6:
        mw = 'bz_wagon'
        B(mw, WOOD, x0, 1.4, z0, x1, y1 - 0.2, z1, bev=0.3)
        for (wx, wz) in ((x0 + 1.4, z0), (x1 - 1.4, z0), (x0 + 1.4, z1), (x1 - 1.4, z1)):
            cylz(mw, WOOD2, wz - 0.3, wz + 0.3, wx, 1.4, 1.4, segs=12, bev=0.05)
        blob(mw, CLOTH, (x0 + x1) / 2, y1 - 0.2, (z0 + z1) / 2, min(x1 - x0, z1 - z0) * 0.42, sy=0.5, sub=1, sx=1.4)
if WEB_WAGONS: web_wagons()
# the town wall: plaster on stone, crenellated, a closed gate at each end
mw = 'bz_wall'
NW = 64
for k in range(NW):
    t0, t1 = 2 * math.pi * k / NW, 2 * math.pi * (k + 1) / NW
    p0 = Vector((L.A_ * math.cos(t0), 0, L.B_ * math.sin(t0))); p1 = Vector((L.A_ * math.cos(t1), 0, L.B_ * math.sin(t1)))
    mid = (p0 + p1) / 2
    dv = p1 - p0
    nrm = Vector((dv.z, 0, -dv.x)).normalized()
    if nrm.dot(mid) < 0: nrm = -nrm
    yaw = math.atan2(-dv.z, dv.x)
    for j in range(2):
        q = p0.lerp(p1, 0.25 + 0.5 * j) + nrm * 0.8
        Bc(mw, PLASTER2, q.x, 31.6, q.z, dv.length * 0.3, 3.2, 1.6, bev=0.3, yaw=yaw)
wall_ring(mw, STONE, [(-0.2, 0.0), (6.6, 0.0), (6.6, 0.4), (6.25, 3.0), (-0.2, 3.0)])                 # (batch 4: one battered plinth)
wall_ring(mw, PLASTER2, [(0.0, 2.95), (6.0, 2.95), (6.0, 30.0), (0.0, 30.0)])
for s in (1, -1):
    gx = s * (L.A_ - 0.2)
    B(mw, STONE, gx - s * 0.1, 0.0, -12.0, gx + s * 2.0, 22.0, -9.0, bev=0.4); B(mw, STONE, gx - s * 0.1, 0.0, 9.0, gx + s * 2.0, 22.0, 12.0, bev=0.4)
    arched(mw, WOOD2, ('x', -s), gx, 0.0, 0.0, 18.0, 19.0, depth=0.6)
    for zz in (-6.0, -2.0, 2.0, 6.0):
        B(mw, WOOD, gx - s * 0.7, 0.0, zz - 1.6, gx - s * 0.5, 10.0, zz + 1.6, bev=0.1)
# lanterns at the courtyards and the plaza corners
for s in (1, -1):
    for (x, z) in ((-140.0, -24.0), (-140.0, 24.0), (-50.0, -36.0), (-50.0, 40.0)):
        light('point', s * x, 9.0, z, (0, -1, 0), 0.7, 20, 0, 'ffcf96')
# beyond the wall: dunes and far towers in the haze
mf = 'bz_far'
B(mf, DUNE, -900, -1.4, -900, 900, -0.8, 900, bev=0.0)                         # (one plain round the oval: no rectangle)
for k in range(30):
    a = 2 * math.pi * k / 30 + rnd.random() * 0.2
    rr = 260 + rnd.random() * 420
    x, z = rr * math.cos(a), rr * math.sin(a)
    if abs(x) > 880 or abs(z) > 880: continue
    dune(x, z, 90 + rnd.random() * 90, 120 + rnd.random() * 100, 14 + rnd.random() * 16, -0.6 + rnd.random() * 0.5, DUNE if k % 2 else DUNE2)
for k in range(9):
    a = 2 * math.pi * k / 9 + 0.3
    rr = 300 + rnd.random() * 200
    x, z = rr * math.cos(a), rr * math.sin(a)
    h = 40 + rnd.random() * 40
    far_hamlet(x, z, 24 + (h - 40) * 0.3, 500 + k)

# ================================================================ the layout and the kit
# (the hit boxes with the wall box applied: no lid, the walls pushed out, the step: wallbox.py)
solid = [(b[0], b[1], b[2], b[3], b[4], b[5]) + HIT[b[6]] for b in L.HIT_SOLID]
rotb = [(r[0], r[1], r[2], r[3], r[4], r[5], r[6]) + HIT[r[7]] + (r[8],) for r in L.HIT_ROT]
INFO.update(L.WALLBOX)
# (the buildings solid to the old lid: ray-blind above their real roofs, measured against this kit: roofs.py)
import roofs
solid, rotb, _roofs = roofs.split(solid, rotb, L.LID, K.PIECES)
print('ROOFS', _roofs)
K.write_layout(LAYOUT, INFO, solid, L.PADS, [tuple(p) for p in L.SPAWNS], L.TEAM, water=L.WATER, src='tools/roblox/bazaar2_models.py', rot=rotb)
_tri = {}
for (mname, key), items in K.PIECES.items():
    _tri[mname] = _tri.get(mname, 0) + sum(sum(len(f.verts) - 2 for f in bm.faces) for bm, M in items)
print('TRIS BY MODEL', sorted(_tri.items(), key=lambda kv: -kv[1]))
VIEWS = [
    ('over', (-230, 230, 260), (0, 0, 0), 22),
    ('street', (-150, 6, 0), (0, 14, 0), 24),
    ('souk', (-124, 5, -48), (-40, 6, -48), 22),
    ('roofs', (-118, H + 6, -20), (40, H + 4, 10), 22),
    ('plaza', (-48, 6, 34), (0, 12, -40), 24),
    ('hall', (-28, 6, -74), (20, 7, -46), 22),
    ('courtyard', (-128, 9, 16), (-152, 2, -4), 34),
]
if PREVIEW and '--no-preview' not in K.FLAGS:
    _orig = K.render_previews
    def _render(folder, views, prefix, **pv):
        for (kind, p, d, b, r, a, col) in K.LIGHTS:
            ld = bpy.data.lights.new('l', 'POINT'); ld.energy = b * r * r * 5.0; ld.shadow_soft_size = 1.0
            ld.color = [int(col[j:j + 2], 16) / 255 for j in (0, 2, 4)]
            ob = bpy.data.objects.new('l', ld); bpy.context.scene.collection.objects.link(ob)
            ob.location = (K.P @ Vector((p[0], p[1], p[2], 1))).xyz
        _orig(folder, views, prefix, **pv)
    K.render_previews = _render
K.finish('bazaar2', OUT_DIR, PREVIEW, VIEWS, prefix='bz', sky=(0.78, 0.66, 0.5), sun_rot=(52, 0, -140), sun_energy=3.4)
