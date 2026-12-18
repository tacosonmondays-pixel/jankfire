# NUTCRACKER (shotgun@shotgun_nutcracker, EPIC, 17 Dec 2026) on the MIX 870 (gun_870.r870: same spots, nodes, pivots).
# The gun is a painted wooden toy soldier: his head at the muzzle, the muzzle coming out of his open mouth. The head is
# one turned wooden cylinder (a little narrower upwards) round the front sight: the face painted and carved on its curve
# (big round eyes, a round nose, round red cheeks, one big white moustache over the mouth); the mouth is dark inside, a
# thin dark lip round the muzzle; white hair raised on the back and sides, down to sideburns. The lower part of the
# cylinder is his jaw, a white beard in raised locks with a row of lower teeth on top: it rides on the pump, so the mouth
# opens on each pump. His tall black shako (gold foot and crown bands, a plain gold front plate, a black peak, a red
# pompom) sits on the head. The pump is his sleeve: rounded, four rounded grip grooves, a gold collar where it meets the
# head. The receiver is the tunic: two big domed buttons over each other at its front on each side, a fringed gold
# epaulette on each top corner at its back; on his left side a gold aiguillette (a thick cord from a knot with a short
# tassel under the epaulette, in two drooping loops forward to the buttons). The trigger group is black, its guard gold.
# The stock is his leg: white trousers, a broad red stripe, a gold band at the waist, a black boot as the butt (a gold
# cuff, a toe, a gold sole line, the sole and a flared heel).
# The shako is its own node (shako_wzN), the only part over the aim line: the game hides it while aiming. The rest of
# the head stays under the front sight's red insert (the sight stands up through the head's top, inside the shako).
# Painted wood: flat colours, smooth chunky parts (rounded extrusions and turned parts), nothing sculpted.
#   build:   blender -b --factory-startup -P tools/roblox/gun_xmas_nutcracker.py -- <out_dir>
#   renders: blender -b --factory-startup -P tools/roblox/gun_xmas_mix.py -- render <glb_dir> <out_dir> shotgun@shotgun_nutcracker
#   looks:   blender -b --factory-startup -P tools/roblox/gun_xmas_nutcracker.py -- look <glb_dir> <out_dir> [view ...]
import bpy, bmesh, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from mathutils import Vector, Matrix
import curvekit as K
from curvekit import slab, add
from gunkit import P as _P
from gun_m4test import C, hs
from gun_solid import rect
import gun_870

KEY = 'shotgun@shotgun_nutcracker'
HZ = -0.699                     # the bust's upright axis (round the front sight)
HBOT, HTOP = -0.0030, 0.0645    # the head's underside (over the jaw) and its top (under the front sight's red insert, 0.0662)
HRT, HRIT = 0.004, 0.005        # the round of the head's top edge (high, in)
JB, JT = -0.0655, -0.0052       # the jaw (the beard, on the pump): its foot (under the sleeve's) and its top (2.2 mm under the head)
REF = -0.744                    # the plane the face parts are drawn on before onto() bends them onto the bust


# ------------------------------------------------------------------------------------------------ helpers
def smooth_table(pts):
    """a smooth curve (monotone-ish cubic) through [(t, v)], as a function"""
    t = np.array([p[0] for p in pts], float); v = np.array([p[1] for p in pts], float)
    d = np.diff(v) / np.diff(t)
    m = np.empty_like(v); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(v) - 1):
        m[i] = 0.0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i])

    def f(x):
        x = np.asarray(x, float)
        i = np.clip(np.searchsorted(t, x) - 1, 0, len(t) - 2)
        h = t[i + 1] - t[i]; s = np.clip((x - t[i]) / h, 0, 1)
        return ((2 * s ** 3 - 3 * s ** 2 + 1) * v[i] + (s ** 3 - 2 * s ** 2 + s) * h * m[i] + (-2 * s ** 3 + 3 * s ** 2) * v[i + 1]
                + (s ** 3 - s ** 2) * h * m[i + 1])
    return f


def finish(bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    for f in bm.faces: f.smooth = True
    return bm


def pillow(anchors, axes, n0, n1, r=0.0015, seg=2, ri=None):
    """a drawn outline (C() anchors) pushed from n0 to n1, the edges round its two caps rounded (K.solid)"""
    bm, _ = K.solid(C(anchors), axes, n0, n1, r=r, seg=seg, ri=ri)
    return bm


def prism(poly, axes, n0, n1):
    """a polyline outline [(a, b)] pushed straight from n0 to n1"""
    place = K._plane(axes)
    bm = bmesh.new()
    A = [bm.verts.new(place(a, b, n0)) for a, b in poly]
    B = [bm.verts.new(place(a, b, n1)) for a, b in poly]
    m = len(poly)
    for i in range(m): bm.faces.new((A[i], A[(i + 1) % m], B[(i + 1) % m], B[i]))
    bm.faces.new(A); bm.faces.new(list(reversed(B)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def disc(x, y, z0, z1, r, sides=16):
    """a painted round on the face: a low lens from z0 (inside the face) out to z1 (towards the muzzle)"""
    d = z1 - z0
    return K.lathe([(z0, 0), (z0, r), (z0 + 0.55 * d, r * 0.97), (z0 + 0.85 * d, r * 0.8), (z1, 0)], x=x, y=y, sides=sides)


def vlathe(profile, x=0.0, z=0.0, sides=24, lean=0.0, y0=0.0):
    """a solid turned about the upright line through (x, z): profile [(y, radius)] (a radius of 0 is a pole); lean
       pushes it back (+z) by lean per metre over y0"""
    bm = bmesh.new()
    loops = []
    for y, rad in profile:
        dz = lean * max(0.0, y - y0)
        if rad <= 1e-9: loops.append([bm.verts.new(_P(x, y, z + dz))])
        else: loops.append([bm.verts.new(_P(x + rad * math.sin(2 * math.pi * i / sides), y, z + dz - rad * math.cos(2 * math.pi * i / sides)))
                            for i in range(sides)])
    for A, B in zip(loops, loops[1:]):
        if len(A) == 1 and len(B) == 1: continue
        if len(A) == 1:
            for i in range(sides): bm.faces.new((A[0], B[i], B[(i + 1) % sides]))
        elif len(B) == 1:
            for i in range(sides): bm.faces.new((A[i], A[(i + 1) % sides], B[0]))
        else:
            for i in range(sides): bm.faces.new((A[i], A[(i + 1) % sides], B[(i + 1) % sides], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    K._shade(bm)
    return bm


def dome(c, rad, n=20, k=4):
    """the front half of an ellipsoid looking to the muzzle (-z): its flat back at c (weapon frame), radii rad"""
    bm = bmesh.new()
    rings = []
    for j in range(k):
        ph = (math.pi / 2) * (1 - j / k)
        rings.append([bm.verts.new(_P(c[0] + rad[0] * math.sin(ph) * math.cos(2 * math.pi * i / n),
                                      c[1] + rad[1] * math.sin(ph) * math.sin(2 * math.pi * i / n), c[2] - rad[2] * math.cos(ph)))
                      for i in range(n)])
    pole = bm.verts.new(_P(c[0], c[1], c[2] - rad[2]))
    for A, B in zip(rings, rings[1:]):
        for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    for i in range(n): bm.faces.new((rings[-1][i], rings[-1][(i + 1) % n], pole))
    bm.faces.new(rings[0])
    return finish(bm)


def ellipsoid(c, rad, n=16, k=6):
    """a whole ellipsoid round c (weapon frame), radii rad"""
    bm = bmesh.new()
    top = bm.verts.new(_P(c[0], c[1] + rad[1], c[2])); bot = bm.verts.new(_P(c[0], c[1] - rad[1], c[2]))
    rings = []
    for j in range(1, k):
        ph = math.pi * j / k
        rings.append([bm.verts.new(_P(c[0] + rad[0] * math.sin(ph) * math.cos(2 * math.pi * i / n), c[1] + rad[1] * math.cos(ph),
                                      c[2] + rad[2] * math.sin(ph) * math.sin(2 * math.pi * i / n))) for i in range(n)])
    for i in range(n): bm.faces.new((top, rings[0][(i + 1) % n], rings[0][i]))
    for A, B in zip(rings, rings[1:]):
        for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    for i in range(n): bm.faces.new((rings[-1][i], rings[-1][(i + 1) % n], bot))
    return finish(bm)


def loft(rings, cap=True):
    """closed rings of weapon-frame points (equal counts) skinned into a solid"""
    bm = bmesh.new()
    R = [[bm.verts.new(_P(*p)) for p in r] for r in rings]
    n = len(R[0])
    for A, B in zip(R, R[1:]):
        for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    if cap: bm.faces.new(list(reversed(R[0]))); bm.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K._shade(bm)
    return bm


def clip_y(poly, y0, above):
    """the part of a closed outline [(x, y)] above (or below) the height y0"""
    out = []
    inside = (lambda p: p[1] >= y0) if above else (lambda p: p[1] <= y0)
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        if inside(a): out.append(a)
        if inside(a) != inside(b):
            t = (y0 - a[1]) / (b[1] - a[1]); out.append((a[0] + t * (b[0] - a[0]), y0))
    return [p for i, p in enumerate(out) if math.dist(p, out[i - 1]) > 1e-5]


def both(half, centre_top, centre_bot):
    """a left-right symmetric outline from its right half (from the top centre outwards, round the tip and back
       along the bottom): centre_top, half, centre_bot, then the half mirrored"""
    return [centre_top] + half + [centre_bot] + [(-p[0],) + tuple(p[1:]) for p in reversed(half)]


def teeth_row(x0, n, base, tip, notch):
    """the outline (x, y) of a row of n square teeth across -x0 .. x0, from base out to their flat, round-cornered tips
       (small notches between them, down to notch): one piece"""
    w = 2 * x0 / n
    pts = [(x0, base, 0), (-x0, base, 0)]
    for i in range(n):
        xl, xr = -x0 + w * i, -x0 + w * (i + 1)
        pts.append((xl + (0.0008 if i else 0.0), tip, 0.0013))
        pts.append((xr - (0.0008 if i < n - 1 else 0.0), tip, 0.0013))
        if i < n - 1: pts.append((xr, notch, 0))
    return pts


# the head (and its jaw): one turned cylinder round the axis z = HZ, a little narrower upwards
SQ_P = 2.0


def bust_a(y):
    return 0.0470 - 0.0080 * y


def bust_b(y):
    return bust_a(y)


def plan_ring(y, d=0.0, n=48, back=None):
    """the bust's outline at the height y, d bigger all round (weapon-frame points); with back: its front half, then
       straight sides back to z = back (the jaw and the chest, which run on into the shoulders)"""
    a, b = bust_a(y) + d, bust_b(y) + d

    def pt(t):
        c, s = math.cos(t), math.sin(t)
        r = (abs(c / a) ** SQ_P + abs(s / b) ** SQ_P) ** (-1.0 / SQ_P)
        return (r * c, y, HZ + r * s)
    if back is None:
        return [pt(2 * math.pi * (i + 0.5) / n) for i in range(n)]
    m = n // 2
    return [pt(math.pi + math.pi * i / m) for i in range(m + 1)] + [(a, y, back + d), (-a, y, back + d)]


def bust_block(y0, y1, d=0.0, rb=0.0, rib=0.0, rt=0.0, rit=0.0, segb=0, segt=0, n=48, back=None):
    """the bust from y0 to y1 (d bigger all round): its lower edge rounded rb high and rib in, its upper edge rt and rit"""
    rings = []
    if segb == 0: rings.append(plan_ring(y0, d, n, back))
    for k in (range(segb + 1) if segb else []):
        ph = (math.pi / 2) * k / segb
        rings.append(plan_ring(y0 + rb * (1 - math.cos(ph)), d - rib * (1 - math.sin(ph)), n, back))
    if segt == 0: rings.append(plan_ring(y1, d, n, back))
    for k in (range(segt + 1) if segt else []):
        ph = (math.pi / 2) * (1 - k / segt)
        rings.append(plan_ring(y1 - rt * (1 - math.cos(ph)), d - rit * (1 - math.sin(ph)), n, back))
    return finish(loft(rings))


def face_front(x, y):
    """the bust's front surface (its z) at x, y (with the head's rounded top edge)"""
    a, b = bust_a(y), bust_b(y)
    u = min(1.0, abs(x) / a) ** SQ_P
    z = HZ - b * (1.0 - u) ** (1.0 / SQ_P)
    if y > HTOP - HRT:
        c = min(1.0, (y - (HTOP - HRT)) / HRT)
        z += HRIT * (1.0 - math.sqrt(max(0.0, 1.0 - c * c)))
    return z


def onto(bm):
    """a face part drawn on the plane z = REF, bent back onto the bust's rounded front"""
    for v in bm.verts: v.co.y -= face_front(v.co.x, v.co.z) - REF
    bm.normal_update()
    return bm


def rr_ring(z, w, t, b, rt, rb, k=5):
    """a rounded rectangle (half width w, top t, bottom b, corner radii rt over and rb under) at z: the pump's section"""
    out = []
    for cx, cy, r, a0 in ((w - rt, t - rt, rt, 0.0), (-w + rt, t - rt, rt, 90.0), (-w + rb, b + rb, rb, 180.0), (w - rb, b + rb, rb, 270.0)):
        for i in range(k + 1):
            a = math.radians(a0 + 90.0 * i / k)
            out.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
    return out


def pompom(c, r, n=18, k=8, lobes=6, amp=0.09):
    """a round, softly lobed ball round c (weapon frame)"""
    bm = bmesh.new()

    def p(th, ph):
        rr = r * (1 + amp * math.cos(lobes * ph) * math.sin(th) ** 2)
        return bm.verts.new(_P(c[0] + rr * math.sin(th) * math.cos(ph), c[1] + rr * math.cos(th), c[2] + rr * math.sin(th) * math.sin(ph)))
    top = bm.verts.new(_P(c[0], c[1] + r, c[2])); bot = bm.verts.new(_P(c[0], c[1] - r, c[2]))
    rings = [[p(math.pi * j / k, 2 * math.pi * i / n) for i in range(n)] for j in range(1, k)]
    for i in range(n): bm.faces.new((top, rings[0][(i + 1) % n], rings[0][i]))
    for A, B in zip(rings, rings[1:]):
        for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    for i in range(n): bm.faces.new((rings[-1][i], rings[-1][(i + 1) % n], bot))
    finish(bm); K._shade(bm)
    return bm


def sm(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def hair_block(y0, y1, e, rb, rt, rit, lock=0.0040, N=10, n=60, segt=2):
    """the hair: a shell e out over the back of the head, in N rounded locks round it (each standing lock out, the
       grooves between them sharp; none on the top; low down they flatten, clear of the shoulders), their tips a little
       scalloped at y0"""
    def ring(yb, d, k):
        out = []
        for i in range(n):
            t = 2 * math.pi * i / n          # (n a multiple of 2N: a point on each groove and each lock's crown)
            c, s = math.cos(t), math.sin(t)
            w = abs(math.cos(N * (t - math.pi / 2) / 2))
            y = yb(w)
            a, b = bust_a(y) + d, bust_b(y) + d
            kk = k * sm((y - 0.006) / 0.018)
            r = (abs(c / a) ** SQ_P + abs(s / b) ** SQ_P) ** (-1.0 / SQ_P) + lock * kk * w ** 0.35 * sm((s + 0.2) / 0.4)
            out.append((r * c, y, HZ + r * s))
        return out
    tip = lambda w: y0 + 0.0020 * (1 - w ** 0.7)
    rings = [ring(tip, e - rb, 1.0), ring(lambda w: tip(w) + rb * 0.7, e - rb * 0.3, 1.0), ring(lambda w: tip(w) + rb * 1.6, e, 1.0),
             ring(lambda w: 0.0150, e, 1.0), ring(lambda w: 0.0240, e, 1.0)]
    for k in range(segt + 1):
        ph = (math.pi / 2) * (1 - k / segt)
        yk = y1 - rt * (1 - math.cos(ph))
        rings.append(ring(lambda w, yk=yk: yk, e - rit * (1 - math.sin(ph)), math.sin(ph)))
    return finish(loft(rings))


def beard_block(y0, y1, e, rb, rt, rit, lock=0.0042, N=12, n=48, segt=2, drop=0.0065):
    """the jaw as a white beard: a solid cylinder e out from the head's round, from y0 to y1, in N rounded locks on its
       front half (each standing lock out, the grooves between them sharp; they fade out near the top, where the teeth
       sit), their round tips hanging down to y0 at the front (drop higher at the back)"""
    def front(s):
        return sm((0.35 - s) / 0.55)                 # (s = sin of the angle: -1 at the front, +1 at the back)

    def ring(yb, d, k):
        out = []
        for i in range(n):
            t = 2 * math.pi * i / n
            c, s = math.cos(t), math.sin(t)
            w = abs(math.cos(N * (t + math.pi / 2) / 2))
            y = yb(w, s)
            kk = k * sm((y1 - 0.0055 - y) / 0.0090)
            r = bust_a(y) + d + lock * kk * w ** 0.35 * front(s)
            out.append((r * c, y, HZ + r * s))
        return out
    tip = lambda w, s: y0 + drop * (1 - w ** 0.6 * front(s))
    rings = [ring(tip, e - rb, 1.0), ring(lambda w, s: tip(w, s) + rb * 0.7, e - rb * 0.3, 1.0),
             ring(lambda w, s: tip(w, s) + rb * 1.6, e, 1.0), ring(lambda w, s: -0.0400, e, 1.0), ring(lambda w, s: -0.0180, e, 1.0)]
    for k in range(segt + 1):
        ph = (math.pi / 2) * (1 - k / segt)
        yk = y1 - rt * (1 - math.cos(ph))
        rings.append(ring(lambda w, s, yk=yk: yk, e - rit * (1 - math.sin(ph)), 1.0))
    return finish(loft(rings))


def islands(bm):
    """the face sets of a mesh's separate pieces"""
    left, out = set(bm.faces), []
    while left:
        f0 = left.pop(); grp, todo = {f0}, [f0]
        while todo:
            f = todo.pop()
            for e in f.edges:
                for g2 in e.link_faces:
                    if g2 in left: left.discard(g2); grp.add(g2); todo.append(g2)
        out.append(grp)
    return out


def part_of(bm, keep):
    """a copy of bm with only the faces keep(face) says (its loose vertices dropped)"""
    c = bm.copy()
    c.faces.ensure_lookup_table()
    sel = [f.index for f in bm.faces if keep(f)]
    bm.faces.ensure_lookup_table()
    drop = [c.faces[i] for i in range(len(c.faces)) if i not in set(sel)]
    bmesh.ops.delete(c, geom=drop, context='FACES')
    bmesh.ops.delete(c, geom=[v for v in c.verts if not v.link_faces], context='VERTS')
    return c


def turn(bm, c, rx=0.0, rz=0.0):
    """turn a part about c (weapon frame): rx degrees about the x line (front end up), then rz about the z line"""
    ax, az = math.radians(rx), math.radians(rz)
    for v in bm.verts:
        x, y, z = v.co.x - c[0], v.co.z - c[1], -v.co.y - c[2]
        y, z = y * math.cos(ax) - z * math.sin(ax), y * math.sin(ax) + z * math.cos(ax)
        x, y = x * math.cos(az) - y * math.sin(az), x * math.sin(az) + y * math.cos(az)
        v.co = _P(x + c[0], y + c[1], z + c[2])
    bm.normal_update()
    return bm


def sweep(path, r, n=7, ds=0.011, bend=10.0, out=(-1.0, 0.0, 0.0)):
    """a round cord along the smooth curve (Catmull-Rom) through the weapon-frame points path: radius r (or r(f), f
       the fraction along it), its sections ds apart and closer where it bends (every bend degrees); the sections are
       turned so one point faces out"""
    P = [np.array(q, float) for q in path]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    dense = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(48):
            t = k / 48
            dense.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    dense.append(P[-2])
    keep, dd, da = [0], 0.0, 0.0
    for i in range(1, len(dense) - 1):
        a, b = dense[i] - dense[i - 1], dense[i + 1] - dense[i]
        dd += float(np.linalg.norm(a))
        da += math.degrees(math.acos(max(-1.0, min(1.0, float(a.dot(b)) / (float(np.linalg.norm(a) * np.linalg.norm(b)) + 1e-15)))))
        if dd >= ds or da >= bend:
            keep.append(i); dd, da = 0.0, 0.0
    if float(np.linalg.norm(dense[-1] - dense[keep[-1]])) < 0.35 * ds: keep.pop()
    keep.append(len(dense) - 1)
    pts = [dense[i] for i in keep]
    L = np.cumsum([0.0] + [float(np.linalg.norm(b - a)) for a, b in zip(pts, pts[1:])]); L /= L[-1]
    o = np.array(out, float)
    rings = []
    for i, q in enumerate(pts):
        t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]; t = t / np.linalg.norm(t)
        u = o - t * float(o.dot(t)); u = u / np.linalg.norm(u)
        v = np.cross(t, u)
        rr = r(float(L[i])) if callable(r) else r
        rings.append([tuple(q + rr * (math.cos(2 * math.pi * j / n) * u + math.sin(2 * math.pi * j / n) * v)) for j in range(n)])
    return finish(loft(rings))


# ------------------------------------------------------------------------------------------------ the soldier
def nutcracker():
    g = gun_870.r870()
    g.name = 'w_' + KEY
    BY = g.spots['muzzle'][1]
    MZ = g.spots['muzzle'][2]
    RW, RT, RB, RF, RR = 0.0255, 0.0602, -0.0245, -0.205, 0.056
    BR, TY, TR = 0.0234, -0.0215, 0.0242

    # ---------------------------------------------------------------- the paint (flat, like painted wood)
    g.slot('metal', '4a4e57', 's'); g.rough['metal'] = 0.4
    g.slot('plate', '25272c', 'p')
    g.slot('coat', '8c1d24', 'p'); g.rough['coat'] = 0.36
    g.slot('black', '1a1b1f', 'p'); g.rough['black'] = 0.24             # (lacquer: the shako, the pupils)
    g.slot('boot', '1c1d21', 'p'); g.rough['boot'] = 0.42               # (the boot: satin black)
    g.slot('gold', 'c2953f', 's'); g.rough['gold'] = 0.32
    g.slot('skin', 'd6a382', 'p'); g.rough['skin'] = 0.42
    g.slot('rose', 'bd5449', 'p'); g.rough['rose'] = 0.42
    g.slot('white', 'ebe8e1', 'p'); g.rough['white'] = 0.5
    g.slot('ivory', 'efe6cf', 'p'); g.rough['ivory'] = 0.3
    g.slot('stripe', '8c1d24', 'p'); g.rough['stripe'] = 0.85           # (the tunic's red, matt: the trouser stripe)
    for k in (('body_wzA', 'metal'), ('barrel_wzN', 'plate'), ('barrel_wzN', 'metal'), ('barrel_wzN', 'void'), ('pump_wzB', 'wood'),
              ('stock_wzB', 'wood'), ('stock_wzN', 'plate'), ('stock_wzN', 'rubber')):
        g.pieces.pop(k).free()
    del g.slots['wood']; del g.slots['rubber']
    # the trigger group black (its plate, and the trigger and its pins under the tunic; the bolt in the port stays metal)
    g.pieces[('body_wzN', 'black')] = g.pieces.pop(('body_wzN', 'plate'))
    mb = g.pieces.pop(('body_wzN', 'metal'))
    low = set()
    for grp in islands(mb):
        if max(v.co.z for f in grp for v in f.verts) < -0.012: low |= {f.index for f in grp}     # (Blender z = weapon y)
    mb.faces.ensure_lookup_table()
    g.pieces[('body_wzN', 'metal')] = part_of(mb, lambda f: f.index not in low)
    blk = part_of(mb, lambda f: f.index in low)
    tmp = g.pieces[('body_wzN', 'black')]
    vm = {v: tmp.verts.new(v.co) for v in blk.verts}
    for f in blk.faces:
        nf = tmp.faces.new([vm[v] for v in f.verts]); nf.smooth = f.smooth
    for e in blk.edges:
        ne = tmp.edges.get([vm[e.verts[0]], vm[e.verts[1]]])
        if ne: ne.smooth = e.smooth
    tmp.normal_update()
    mb.free(); blk.free()

    # ---------------------------------------------------------------- THE TUNIC (the receiver, node body)
    XS = C([(-RW + 0.0075, RB), (RW - 0.0075, RB), (RW, RB + 0.0085), (RW, RT - 0.019), (RW - 0.0072, RT - 0.0036, 0, 's'), (0.0, RT, 0, 's'),
            (-RW + 0.0072, RT - 0.0036, 0, 's'), (-RW, RT - 0.019), (-RW, RB + 0.0085)])
    rec = slab(XS, 'xy', RF, RR - 0.03)
    tail = slab(C([(RR - 0.032, RB + 0.001), (RR - 0.032, RT - 0.001), (RR - 0.016, RT - 0.004, 0, 's'), (RR - 0.005, RT - 0.014, 0, 's'),
                   (RR, RT - 0.023), (RR, RB + 0.001)]), 'zy', -RW + 0.0008, RW - 0.0008)
    cuts = [slab(C(rect(-0.174, -0.074, 0.004, 0.044, 0.004)), 'zy', RW - 0.0068, RW + 0.02),            # the ejection port
            slab(C(rect(-0.168, -0.07, RB - 0.01, RB + 0.006, 0.006)), 'zy', -0.0172, 0.0172)]          # the loading port
    add(g, 'body_wzA__coat', hs([rec, tail], cuts=cuts, bevel=0.0052, segs=2, cb=0.0))
    # two big domed brass buttons over each other at the tunic's front on each side (in front of the ejection port),
    # under the optic mount's side plates (y < 0.018)
    for sx in (-1, 1):
        for yc in (-0.0065, 0.0090):
            add(g, 'trim_wzN__gold', K.lathe([(sx * (RW - 0.002), 0), (sx * (RW - 0.002), 0.0075), (sx * (RW + 0.0012), 0.0075),
                                              (sx * (RW + 0.0036), 0.0065), (sx * (RW + 0.0055), 0.0042), (sx * (RW + 0.0064), 0)],
                                             y=yc, z=-0.1880, axis='x', sides=14))
    # the aiguillette on his left side: a thick gold rope from a plain round knot under the epaulette (a short tassel
    # hanging from the knot's back) down the tunic's back, where it parts into a long deep loop (over the trigger
    # plate's side, forward to the lower button) and a shallower one inside it (its low point further forward) to the
    # upper button; in front of the trigger plate the two lie side by side. The rope's middle is 1 mm out from the side
    # (sunk well into it); in front of the mount's end (z < 0.025) it stays under its side plates
    def side(z, y, d=0.0010):
        b = RW if z < 0.0250 else RW - 0.0008
        if y < -0.0130:
            if -0.0790 < z < 0.0360: b = 0.0261                       # (over the trigger plate's side)
            else: b -= (-0.0130 - y) * 0.9                              # (the tunic's lower edge turns in)
        return (-(b + d), y, z)
    RO, RI = 0.0072, 0.0063
    OUT = [(0.0392, 0.0330), (0.0372, 0.0240), (0.0350, 0.0140), (0.0322, 0.0010), (0.0250, -0.0140), (0.0120, -0.0245), (-0.0080, -0.0284),
           (-0.0330, -0.0268), (-0.0550, -0.0212), (-0.0740, -0.0128), (-0.0900, -0.0072), (-0.1150, -0.0058), (-0.1450, -0.0060), (-0.1720, -0.0064)]
    INN = [(0.0350, 0.0140), (0.0292, 0.0098), (0.0120, 0.0030), (-0.0200, -0.0004), (-0.0450, -0.0008), (-0.0700, 0.0022), (-0.0950, 0.0058),
           (-0.1300, 0.0064), (-0.1650, 0.0074)]
    end = lambda r0, r1: (lambda f: r0 if f < 0.95 else r0 + (r1 - r0) * (f - 0.95) / 0.05)       # (thinner where it goes under the button)
    add(g, 'trim_wzN__gold', sweep([side(z, y) for z, y in OUT] + [side(-0.1880, -0.0065, -0.0030)], end(RO, 0.0040), n=8, ds=0.014, bend=13.0))
    add(g, 'trim_wzN__gold', sweep([side(z, y) for z, y in INN] + [side(-0.1880, 0.0090, -0.0030)], end(RI, 0.0036), n=8, ds=0.015, bend=13.0))
    kc = side(0.0395, 0.0345, 0.0016)
    add(g, 'trim_wzN__gold', ellipsoid(kc, (0.0062, 0.0090, 0.0088), n=12, k=5))                        # the knot
    tz, tx = 0.0478, -(RW - 0.0008 + 0.0022)
    add(g, 'trim_wzN__gold', vlathe([(0.0080, 0), (0.0080, 0.0030), (0.0092, 0.0050), (0.0110, 0.0056), (0.0150, 0.0046), (0.0186, 0.0036),
                                     (0.0196, 0.0042), (0.0206, 0.0042), (0.0214, 0.0030), (0.0300, 0.0026), (0.0330, 0)], x=tx, z=tz, sides=8))  # the tassel

    # a fringed gold epaulette on each top corner at the tunic's back (behind the optic mount): a low pad over the
    # corner, a row of short cords hanging from it down the side
    ztop = smooth_table([(0.024, 0.0592), (0.030, 0.0585), (0.035, 0.0576), (0.040, 0.0562), (0.045, 0.0527), (0.050, 0.0478)])
    for sx in (-1, 1):
        pc = (sx * 0.0150, float(ztop(0.0390)) - 0.0006, 0.0390)
        add(g, 'trim_wzN__gold', turn(ellipsoid(pc, (0.0118, 0.0045, 0.0112), n=16, k=6), pc, rx=22.0, rz=-sx * 16.0))
        for zc in np.linspace(0.0306, 0.0474, 5):
            yt = float(ztop(zc)) - 0.0036
            add(g, 'trim_wzN__gold', vlathe([(yt - 0.0105, 0), (yt - 0.0105, 0.0013), (yt - 0.0092, 0.0016), (yt, 0.0016), (yt, 0)],
                                            x=sx * 0.02575, z=float(zc), sides=6))
    # the trigger guard gold: a band round its bow (all through it), below the trigger plate
    GP = K.curve(C([(-0.05, RB - 0.008), (0.047, RB - 0.008), (0.043, -0.08, 0.014), (-0.008, -0.087, 0.017), (-0.05, -0.071, 0.021)]))
    add(g, 'body_wzN__gold', hs([prism(K.offset(GP, -0.0007), 'zy', -0.0163, 0.0163)],
                                cuts=[prism(K.unloop(K.offset(GP, 0.0060)), 'zy', -0.02, 0.02),
                                      slab(C(rect(-0.07, 0.06, RB - 0.0125, RB + 0.01)), 'zy', -0.02, 0.02)], bevel=0.0007, segs=1, cb=0.0))

    # ---------------------------------------------------------------- THE BARREL AND THE TUBE (the tube ends inside the pump)
    add(g, 'barrel_wzN__metal', K.lathe([(RF + 0.004, 0), (RF + 0.004, BR + 0.003), (RF - 0.03, BR + 0.003), (RF - 0.035, BR), (MZ + 0.005, BR),
                                         (MZ, BR - 0.003), (MZ, BR - 0.0062), (MZ + 0.02, BR - 0.0062), (MZ + 0.02, 0)], y=BY, sides=20))
    add(g, 'barrel_wzN__void', K.lathe([(MZ + 0.0165, 0), (MZ + 0.0165, BR - 0.005), (MZ + 0.0185, BR - 0.005), (MZ + 0.0185, 0)], y=BY, sides=12))
    add(g, 'barrel_wzN__metal', K.lathe([(-0.537, 0), (-0.537, TR), (RF + 0.004, TR), (RF + 0.004, 0)], y=TY, sides=16))

    # ---------------------------------------------------------------- THE HEAD (fixed): the barrel's end in its mouth
    # one turned cylinder (its top edge and its underside rounded), a round nose; the mouth cut into its front
    head = bust_block(HBOT, HTOP, rb=0.0016, rib=0.0016, rt=HRT, rit=HRIT, segb=2, segt=3, n=36)
    zn = face_front(0.0, 0.0525) - 0.0040
    nose = K.lathe([(zn - 0.0072 * math.cos(math.radians(a)), 0.0072 * math.sin(math.radians(a))) for a in range(0, 181, 30)], y=0.0525, sides=12)
    mouth = slab(C([(-0.0266, -0.012), (0.0266, -0.012)] + [(0.0266 * math.cos(math.radians(a)), BY + 0.0266 * math.sin(math.radians(a)), 0, 's')
                                                            for a in range(0, 181, 15)]), 'xy', -0.775, -0.7330)
    bore = K.lathe([(-0.76, 0), (-0.76, BR + 0.0003), (-0.715, BR + 0.0003), (-0.715, 0)], y=BY, sides=24)
    add(g, 'head_wzN__skin', hs([head, nose], cuts=[mouth, bore], bevel=0.0, cb=0.0008))
    # inside the mouth: dark (a hole round the barrel, so the bore stays dark), a thin dark lip round the muzzle
    add(g, 'head_wzN__black', hs([slab(C(rect(-0.0300, 0.0300, HBOT + 0.0006, 0.0486)), 'xy', -0.7342, -0.7255)],
                                 cuts=[K.lathe([(-0.75, 0), (-0.75, BR + 0.0003), (-0.71, BR + 0.0003), (-0.71, 0)], y=BY, sides=24)], bevel=0.0, cb=0.0))
    add(g, 'head_wzN__plate', K.lathe([(-0.7330, 0.0232), (-0.7330, 0.0246), (-0.7415, 0.0246), (-0.7426, 0.0237), (-0.7426, 0.0186),
                                       (-0.7395, 0.0179), (-0.7395, 0.0232)], y=BY, sides=16, closed=True))
    # white hair raised on the cylinder: round the back and over the top (behind the sight's insert), in rounded locks
    # down the back; its edge (rounded) runs down each side of the face to a sideburn by the jaw
    e = 0.0014
    hair = hair_block(HBOT + 0.0005, HTOP + e, e, rb=0.0015, rt=HRT + e, rit=HRIT + e, N=8, n=48)
    line = slab(C([(-0.80, -0.02, 0), (-0.80, 0.09, 0), (-0.7000, 0.09, 0), (-0.7005, 0.040, 0, 's'), (-0.7060, 0.022, 0, 's'),
                   (-0.7160, 0.010, 0, 's'), (-0.7215, 0.000, 0), (-0.7215, -0.03, 0)]), 'zy', -0.07, 0.07)
    hair = hs([hair], cuts=[line], bevel=0.0, cb=0.0012)
    K._shade(hair, sharp_deg=22.0)                      # (the grooves between the locks stay crisp)
    add(g, 'head_wzN__white', hair)

    # the face, painted and carved on (bent onto the cylinder's round): big round eyes, round red cheeks beside the
    # mouth, one big moustache over the mouth, under the round nose
    for sx in (-1, 1):
        add(g, 'face_wzN__white', onto(disc(sx * 0.0186, 0.0557, REF + 0.0008, REF - 0.0026, 0.0069, sides=16)))
        add(g, 'face_wzN__black', onto(disc(sx * 0.0176, 0.0552, REF + 0.0002, REF - 0.0035, 0.0034, sides=12)))
        add(g, 'face_wzN__rose', onto(disc(sx * 0.0352, 0.0395, REF + 0.0012, REF - 0.0030, 0.0062, sides=14)))
    MO = [(0.0080, 0.0528, 0, 's'), (0.0160, 0.0512, 0, 's'), (0.0240, 0.0508, 0, 's'), (0.0300, 0.0526, 0, 's'), (0.0338, 0.0560, 0.0022),
          (0.0356, 0.0532, 0, 's'), (0.0335, 0.0480, 0, 's'), (0.0275, 0.0443, 0, 's'), (0.0195, 0.0428, 0, 's'), (0.0105, 0.0430, 0, 's'),
          (0.0040, 0.0440, 0, 's')]
    MO = [(p[0] * 1.13, 0.0522 + (p[1] - 0.0522) * 1.18) + tuple(p[2:]) for p in MO]          # (big)
    add(g, 'face_wzN__white', onto(pillow(both(MO, (0.0, 0.0532, 0, 's'), (0.0, 0.0436, 0, 's')), 'xy', REF - 0.0085, REF + 0.0022,
                                          r=0.0030, seg=2, ri=0.0018)))

    # ---------------------------------------------------------------- THE SHAKO (node shako: hidden while aiming)
    # taller than wide: a little wider upwards, a gold band at its foot and at its crown, a plain gold front plate, a
    # black peak over the eyes, a round red pompom on top
    YT = 0.1665
    hat = [(0.0625, 0), (0.0625, 0.0372), (0.0640, 0.0375), (YT - 0.0022, 0.0402), (YT - 0.0008, 0.0397), (YT, 0.0385), (YT, 0)]
    add(g, 'shako_wzN__black', vlathe(hat, z=HZ, sides=24))
    pk = [(HZ - 0.0352 * math.cos(math.radians(a)), 0.0352 * math.sin(math.radians(a)), 0, 's') for a in (-55, -27, 0, 27, 55)]
    pk = [(pk[0][0], pk[0][1], 0.002)] + pk[1:4] + [(pk[4][0], pk[4][1], 0.002)]
    pk += [(HZ - 0.0505, 0.0210, 0, 's'), (HZ - 0.0545, 0.0, 0, 's'), (HZ - 0.0505, -0.0210, 0, 's')]
    add(g, 'shako_wzN__black', pillow(pk, 'zx', 0.0628, 0.0664, r=0.0012, seg=2))         # its peak over the eyes
    rh = lambda y: 0.0375 + (y - 0.0640) * (0.0402 - 0.0375) / (YT - 0.0022 - 0.0640)
    add(g, 'shako_wzN__gold', vlathe([(0.0620, 0), (0.0620, 0.0380), (0.0628, 0.0387), (0.0722, 0.0392), (0.0730, 0.0385), (0.0730, 0)], z=HZ, sides=20))
    add(g, 'shako_wzN__gold', vlathe([(YT - 0.0110, 0), (YT - 0.0110, rh(YT - 0.011) + 0.0006), (YT - 0.0102, rh(YT - 0.011) + 0.0013),
                                      (YT - 0.0016, rh(YT) + 0.0011), (YT - 0.0008, rh(YT) + 0.0004), (YT - 0.0008, 0)], z=HZ, sides=20))
    yp = 0.1100
    add(g, 'shako_wzN__gold', dome((0.0, yp, HZ - rh(yp) + 0.0026), (0.0150, 0.0190, 0.0056), n=16, k=4))      # the plain front plate
    add(g, 'shako_wzN__coat', pompom((0.0, YT + 0.0090, HZ - 0.0060), 0.0125, n=14, k=7))

    # ---------------------------------------------------------------- THE PUMP: his sleeve, its gold collar, his jaw
    # the sleeve: a rounded section, its back end rounded, four rounded grip grooves round it where the hand goes; at
    # its front a gold collar where it meets the head; the barrel lies in a channel along its top. Over the jaw's top
    # both stand clear of the head (and its hair) by 1.5 mm, so the pump slides back
    W0, T0, B0, RT0, RB0 = 0.0335, 0.0170, -0.0640, 0.0150, 0.0220
    sec = lambda z, d=0.0: rr_ring(z, W0 - d, T0 - d, B0 + d, RT0 - d, RB0 - d, k=3)
    zd = [(-0.3125, 0.0050), (-0.3118, 0.0025), (-0.3100, 0.0007), (-0.3075, 0.0)]      # (clear of the receiver at full travel)
    for zg in (-0.3520, -0.3840, -0.4160, -0.4480):
        zd += [(zg - 0.0052, 0.0), (zg - 0.0027, 0.0019), (zg, 0.0031), (zg + 0.0027, 0.0019), (zg + 0.0052, 0.0)]
    zd += [(-0.6000, 0.0), (-0.6900, 0.0)]
    zd.sort()
    sleeve = loft([sec(z, d) for z, d in reversed(zd)])
    chan = lambda: K.lathe([(-0.80, 0), (-0.80, BR + 0.0006), (-0.20, BR + 0.0006), (-0.20, 0)], y=BY, sides=24)
    clr = lambda y: bust_a(y) + e + 0.0015 + 0.0040 * sm((y - 0.006) / 0.018)
    clear = lambda: vlathe([(JT + 0.0007, 0), (JT + 0.0007, clr(JT)), (0.006, clr(0.006)), (0.015, clr(0.015)), (0.024, clr(0.024)),
                            (0.04, clr(0.04)), (0.04, 0)], z=HZ, sides=48)
    add(g, 'pump_wzB__coat', hs([sleeve], cuts=[chan(), clear()], bevel=0.0, cb=0.0010))
    col = prism([(x, y) for x, y, _ in rr_ring(0, W0 + 0.0020, T0 + 0.0020, B0 - 0.0015, RT0 + 0.0020, RB0 + 0.0015, k=3)], 'xy', -0.6740, -0.6500)
    add(g, 'pump_wzN__gold', hs([col], cuts=[chan(), clear()], bevel=0.0012, segs=1, cb=0.0008))
    # the jaw: the head's cylinder carried on down under it (2.2 mm under the head), a white beard in raised rounded
    # locks on its front whose round tips hang down, a row of square lower teeth on its front top: it rides on the pump,
    # so the mouth opens on each pump
    beard = beard_block(JB, JT, e, rb=0.0040, rt=0.0016, rit=0.0016)
    K._shade(beard, sharp_deg=22.0)
    add(g, 'pump_wzN__white', beard)
    add(g, 'pump_wzN__ivory', onto(pillow(teeth_row(0.0210, 4, -0.0130, JT - 0.0001, JT - 0.0022), 'xy', REF - 0.0035, REF + 0.0020, r=0.0006, seg=2)))

    # ---------------------------------------------------------------- THE STOCK: his leg (a wrist, a comb, a fuller butt)
    top = smooth_table([(0.044, 0.0385), (0.085, 0.0300), (0.118, 0.0185), (0.142, 0.0150), (0.170, 0.0140), (0.200, 0.0122), (0.25, 0.0080), (0.32, -0.0015), (0.386, -0.0130)])
    bot = smooth_table([(0.044, -0.0235), (0.072, -0.0300), (0.086, -0.0440), (0.097, -0.0690), (0.108, -0.0880), (0.122, -0.0975), (0.140, -0.1010),
                        (0.170, -0.1050), (0.210, -0.1115), (0.260, -0.1210), (0.320, -0.1345), (0.386, -0.1500)])
    wid = smooth_table([(0.044, 0.0252), (0.09, 0.0248), (0.13, 0.0235), (0.2, 0.0262), (0.3, 0.0300), (0.386, 0.0322)])

    def section(z, e=0.0, n=16, db=0.0, tw=0.0):
        """the stock's section at z, e bigger all round (db more at the bottom, tw wider low down): narrower at the comb
           than low down"""
        yt, yb, hw = float(top(z)) + e, float(bot(z)) - e - db, float(wid(z)) + e
        cy, hh = (yt + yb) / 2, (yt - yb) / 2
        thin = 0.30 * min(1.0, max(0.0, (z - 0.09) / 0.07))
        out = []
        ex = 2 / 3.2
        for i in range(n):
            t = 2 * math.pi * (i + 0.5) / n
            c, s = math.cos(t), math.sin(t)
            y = cy + hh * math.copysign(abs(s) ** ex, s)
            x = hw * math.copysign(abs(c) ** ex, c)
            x *= 1.0 - thin * max(0.0, (y - cy) / hh) ** 1.5
            x *= 1.0 + tw * max(0.0, (cy - y) / hh) ** 2
            out.append((x, y, z))
        return out
    zs = [0.0545, 0.070, 0.082, 0.090, 0.097, 0.104, 0.112, 0.122, 0.133, 0.145, 0.158, 0.172, 0.190, 0.215, 0.25, 0.30]
    add(g, 'stock_wzB__white', loft([section(z) for z in zs]))

    # the trouser stripe: a broad band of the tunic's red down each side (matt, hard edged, 0.5 mm proud: set into the
    # leg's own section), from under the gold waistband into the boot's gold cuff
    def half(z, y, e):
        yt, yb, hw = float(top(z)) + e, float(bot(z)) - e, float(wid(z)) + e
        cy, hh = (yt + yb) / 2, (yt - yb) / 2
        q = min(1.0, abs(y - cy) / hh) ** 1.6
        x = hw * math.sqrt(max(0.0, 1 - q * q)) ** 0.625
        return x * (1.0 - 0.30 * min(1.0, max(0.0, (z - 0.09) / 0.07)) * max(0.0, (y - cy) / hh) ** 1.5)
    yc = lambda z: 0.0045 + (z - 0.08) * (-0.0355 / 0.218)
    zs2 = [0.080, 0.090, 0.097, 0.104, 0.112, 0.122, 0.133, 0.145, 0.158, 0.172, 0.190, 0.215, 0.25, 0.275, 0.2985]
    for sx in (-1, 1):
        bm = bmesh.new()
        rows = []
        for z in zs2:
            ys = (yc(z) + 0.0092, yc(z) - 0.0092)
            rows.append([bm.verts.new(_P(sx * half(z, y, e), y, z)) for e in (0.0009, -0.0020) for y in ys])   # out-top, out-bottom, in-top, in-bottom
        for A, B in zip(rows, rows[1:]):
            for a0, a1 in ((0, 1), (1, 3), (3, 2), (2, 0)):
                bm.faces.new((A[a0], A[a1], B[a1], B[a0]))
        bm.faces.new((rows[0][0], rows[0][2], rows[0][3], rows[0][1])); bm.faces.new((rows[-1][1], rows[-1][3], rows[-1][2], rows[-1][0]))
        finish(bm); K._shade(bm, sharp_deg=30.0)
        for f in bm.faces:
            f.smooth = abs(f.normal.x) > 0.6                                # (its face smooth along the leg; its edges hard)
        add(g, 'stock_wzN__stripe', bm)
    # the waistband: one smooth gold band where the tunic meets the leg
    bz = [(0.0540, 0.0010), (0.0540, 0.0052), (0.0556, 0.0064), (0.0610, 0.0046), (0.0832, 0.0040), (0.0858, 0.0026), (0.0858, -0.0015)]
    add(g, 'stock_wzN__gold', loft([section(z, e) for z, e in bz]))
    # the boot: a gold cuff at its top, then black down to the toe (the foot points down: its toe juts below the leg's
    # line at the butt's bottom, rounded up into the sole); a gold line round the sole's edge; the sole, and the heel on
    # its upper part flaring out
    R = 0.012
    tb = lambda z: 0.0190 * sm((z - 0.330) / 0.052)                                       # the toe's drop (down and wider)
    rnd = lambda z: R - math.sqrt(max(0.0, R ** 2 - max(0.0, z - (0.3975 - R)) ** 2))       # its round up into the sole
    db = lambda z: tb(z) - rnd(z)
    add(g, 'stock_wzN__gold', loft([section(z, e) for z, e in [(0.2915, -0.0020), (0.2915, 0.0028), (0.2930, 0.0042), (0.3040, 0.0044),
                                                                (0.3058, 0.0028), (0.3058, -0.0010)]]))
    bt = [(0.3040, 0.0005), (0.3060, 0.0017), (0.3140, 0.0015), (0.328, 0.0015), (0.340, 0.0016), (0.350, 0.0017), (0.360, 0.0018), (0.370, 0.0018),
          (0.378, 0.0017), (0.384, 0.0016), (0.389, 0.0014), (0.3925, 0.0012), (0.3950, 0.0010), (0.3965, 0.0009), (0.3975, 0.0008)]
    add(g, 'stock_wzN__boot', loft([section(z, e, db=db(z), tw=tb(z) * 12.0) for z, e in bt]))
    add(g, 'stock_wzN__gold', loft([section(z, e, n=20, db=db(z), tw=tb(z) * 12.0) for z, e in [(0.3952, 0.0002), (0.3957, 0.0032), (0.3987, 0.0032),
                                                                                                (0.3992, 0.0006)]]))
    end = [(x, y) for x, y, _ in section(0.3975, 0.0021, n=20, db=db(0.3975), tw=tb(0.3975) * 12.0)]
    sole = prism(end, 'xy', 0.3972, 0.4045)
    hA = clip_y(end, -0.0585, True)
    ytop = max(y for x, y in hA)
    hB = [(x * 1.07, y + 0.0016 * (y + 0.0585) / (ytop + 0.0585)) for x, y in hA]
    heel = loft([[(x, y, 0.4020) for x, y in hA], [(x, y, 0.4165) for x, y in hB]])
    add(g, 'stock_wzN__plate', hs([sole, heel], bevel=0.0020, segs=2))
    return g


# ------------------------------------------------------------------------------------------------ my own looks
def look(glb_dir, out_dir, names):
    """close views: the face from the front-left, straight on, the side, pumped, from behind and first person, the
       coat, with the mount, the guard, the stock, the boot, the aimed view (the shako hidden, as the game hides it)"""
    os.makedirs(out_dir, exist_ok=True)
    MOUNT = os.path.join(HERE, '..', '..', 'roblox', 'assets', 'weapons-kit', 'src', 'w_mount_shotgun.glb')
    VIEWS = {   # name: (camera in the weapon frame, look at, fov or -ortho, pumped, mount)
        'face': ((-0.21, 0.10, -0.95), (0, 0.03, -0.70), 30, 0, 0),
        'front': ((0.0, 0.03, -1.8), (0, 0.03, -0.70), 9, 0, 0),
        'side': ((-2, 0.04, -0.66), (0, 0.04, -0.66), -0.34, 0, 0),
        'open': ((-0.30, 0.08, -0.95), (0, 0.0, -0.66), 34, 1, 0),
        'openside': ((-2, 0.02, -0.60), (0, 0.02, -0.60), -0.46, 1, 0),
        'back': ((0.16, 0.22, -0.30), (0, 0.03, -0.70), 30, 0, 0),
        'fp': ((-0.03, 0.12, 0.22), (0, 0.04, -0.62), 34, 0, 0),
        'fpclose': ((-0.05, 0.11, -0.40), (0, 0.04, -0.70), 34, 0, 0),
        'right': ((2, -0.03, -0.17), (0, -0.03, -0.17), -1.26, 0, 0),
        'left': ((-2, -0.03, -0.17), (0, -0.03, -0.17), -1.26, 0, 0),
        'coat': ((-0.42, 0.22, -0.28), (0, 0.0, -0.06), 40, 0, 0),
        'coatr': ((0.42, 0.22, -0.28), (0, 0.0, -0.06), 40, 0, 0),
        'mount': ((-0.42, 0.22, -0.28), (0, 0.0, -0.06), 40, 0, 1),
        'guard': ((-0.25, -0.12, -0.12), (0, -0.06, 0.0), 30, 0, 0),
        'stock': ((-0.50, 0.25, 0.02), (0, -0.04, 0.2), 40, 0, 0),
        'boot': ((-0.35, 0.05, 0.62), (0, -0.07, 0.33), 34, 0, 0),
        'top': ((0, 2, -0.17), (0, 0, -0.1701), -1.26, 0, 0),
        'aim': ((0, 0.0712, 0.2), (0, 0.0712, -1.0), 24, 0, 0),
        'sidehead': ((-2, 0.02, -0.68), (0, 0.02, -0.68), -0.20, 0, 0),
        'backhead': ((-0.16, 0.12, -0.48), (0, 0.02, -0.70), 30, 0, 0),
        'epau': ((-0.15, 0.08, -0.52), (-0.02, 0.0, -0.63), 30, 0, 0),
        'corner': ((-0.22, -0.16, -0.86), (-0.02, -0.03, -0.70), 26, 0, 0),
    }
    for nm in names or list(VIEWS):
        cam, at, fov, pumped, mount = VIEWS[nm]
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = True
        sc.render.resolution_x, sc.render.resolution_y = (1100, 800)
        sc.view_settings.view_transform = 'Standard'
        wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True
        wd.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.78, 0.85, 1)
        wd.node_tree.nodes['Background'].inputs[1].default_value = 0.55
        bpy.ops.import_scene.gltf(filepath=os.path.join(glb_dir, 'w_%s.glb' % KEY))
        if pumped:
            for o in sc.objects:
                if o.type == 'MESH' and o.name.startswith('pump'): o.location.y -= 0.1
        if nm in ('aim', 'sidehead', 'backhead'):
            for o in list(sc.objects):
                if o.name.startswith('shako'): bpy.data.objects.remove(o, do_unlink=True)
        if mount: bpy.ops.import_scene.gltf(filepath=MOUNT)
        sun = bpy.data.lights.new('s', 'SUN'); sun.energy = 3.0; sun.angle = 0.2
        so = bpy.data.objects.new('s', sun); sc.collection.objects.link(so)
        sx = -1 if cam[0] <= 0 else 1
        so.rotation_euler = Vector((-sx * 0.65, -0.35, -0.75)).to_track_quat('-Z', 'Y').to_euler()
        cd = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co)
        a, b = _P(*cam), _P(*at)
        f = (b - a).normalized(); up = Vector((0, 0, 1)) if abs(f.z) < 0.99 else Vector((-1, 0, 0))
        r = f.cross(up).normalized(); u = r.cross(f)
        co.location = a; co.rotation_euler = Matrix((r, u, -f)).transposed().to_euler()
        if fov < 0: cd.type = 'ORTHO'; cd.ortho_scale = -fov
        else: cd.angle = math.radians(fov)
        cd.clip_start = 0.005
        sc.camera = co
        sc.render.filepath = os.path.join(out_dir, 'look_%s.png' % nm)
        bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if argv and argv[0] == 'look':
        look(argv[1], argv[2], argv[3:])
    else:
        out_dir = argv[0] if argv else '.'
        os.makedirs(out_dir, exist_ok=True)
        g = nutcracker()
        path, lo, hi, tris, n = g.export(out_dir)
        for (node, slot), bm in sorted(g.pieces.items()):
            short = sum(e.calc_length() < 1e-6 for e in bm.edges)
            print('  PIECE %s__%s %d tris%s' % (node, slot, sum(len(f.verts) - 2 for f in bm.faces), ('  (%d zero edges)' % short) if short else ''))
        print('BUILT', KEY, tris, 'tris', n, 'pieces', 'lo', lo, 'hi', hi, '->', path)
