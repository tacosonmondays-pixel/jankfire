# GINGERBREAD (ar@ar_gingerbread, Epic): the Christmas skin on the AK base gun (17 Dec 2026, guns-remodel).
# The AK's own big parts are the theme, in two matte baked tones (a warm gingerbread body, a darker bake on the gas
# block, the sights, the guard and the butt) under glossy white icing: the receiver, the lower handguard, the grip and
# the stock are fat baked slabs, each with a biscuit's risen rim (a round, slightly uneven swell just inside the edge,
# the face a little lower inside it), and the darker blocks (the gas block, the rear sight block, the
# front sight tower, the dust cover's back end, the retainer bands) are softened to match; the dust cover is the roof
# under one thick smooth cap of icing that runs down both sides in fat drips of uneven length; hand-piped lines (a
# little fuller and thinner along them, a round blob at each end) along the receiver's and the lower handguard's lower
# edges and just inside the stock's top and bottom edges, on its sides; the curved magazine and the whole barrel from
# the gas block to the front sight are candy cane, satin (no long streak of shine); a thick gingerbread man set through
# the stock, piped round in white, his head breaking the stock's top edge; a sprig of holly (two plain leaves, three
# berries) on the roof's ridge; rounded snow caps (no lone drips) on the gas block, the front sight's shoulders and the
# rear sight block; a fat red and white peppermint seated on the brake just behind its face (the base's selector lever
# and spring button are left off).
# What the game needs is the base's (gun_ak.ak): every node, the moving pivots, the sights in sight__metal and
# fsight__metal (an optic hides those), the aim line. The icing stays clear of the optic mount (w_mount_ar: its plate on
# the left flank, z -0.111 .. -0.024, y from -0.004 up; its arms and rail over the cover from y 0.0669).
#   build:   blender -b --factory-startup -P tools/roblox/gun_xmas_gingerbread.py -- <out_dir> [key]
#   renders: blender -b --factory-startup -P tools/roblox/gun_xmas_mix.py -- render <glb_dir> <out_dir> ar@ar_gingerbread
import bpy, bmesh, sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from mathutils import Vector, geometry
import curvekit as K
from curvekit import slab, add
from gunkit import P as _P
from gun_m4test import C, hs, lathe       # (importing it sets the phone knobs)
from gun_solid import rect
import gun_ak
from gun_ak import taper

KEY = 'ar@ar_gingerbread'


# ------------------------------------------------------------------------------------------------ drawing helpers
S0 = 0.0001      # (a corner that takes the outline's least round; curvekit keeps a 0 sharp)


def outline(anchors, min_r=0.0, tol=0.0006, steps=6, max_seg=0.05):
    """a drawn outline (2-tuples smooth, 3-tuples corners with a fillet) as a counter-clockwise polyline"""
    old = K.ARC_STEPS; K.ARC_STEPS = steps
    try: return K.curve(anchors, min_r=min_r, tol=tol, max_seg=max_seg)
    finally: K.ARC_STEPS = old


def depth_in(P, a, b):
    """how far (a, b) is inside the closed polyline P (negative outside)"""
    best, inside = 1e9, False
    n = len(P)
    for i in range(n):
        (x0, y0), (x1, y1) = P[i - 1], P[i]
        dx, dy = x1 - x0, y1 - y0
        L2 = dx * dx + dy * dy
        t = 0.0 if L2 < 1e-18 else max(0.0, min(1.0, ((a - x0) * dx + (b - y0) * dy) / L2))
        best = min(best, math.hypot(a - x0 - t * dx, b - y0 - t * dy))
        if (y0 > b) != (y1 > b) and a < (x1 - x0) * (b - y0) / (y1 - y0) + x0: inside = not inside
    return best if inside else -best


def lumps(z, y, amp, seed):
    """a baked rim's unevenness: 0 down to -amp, slow swells along the part (two crossing waves, a phase per part)"""
    ph = 1.7 * seed
    n = 0.6 * math.sin(2 * math.pi * (z / 0.058 + y / 0.083) + ph) + 0.4 * math.sin(2 * math.pi * (z / 0.031 - y / 0.047) + 2.3 * ph)
    return -amp * (0.5 + 0.5 * n)


class Cookie:
    """a fat slab in the side view with a pillowy edge: half width hw, the round loses r of width over ri of inset.
       x(z, y) = the half width of its surface there, so icing laid on it sits on the cookie, shoulders too.
       rim = (rise, dip, fall, amp, seed): a biscuit's risen rim instead: the round swells to hw + rise at ri, falls
       to hw - dip over fall more, the face flat inside that; the whole rim a little uneven (lumps, never past hw + rise)"""
    def __init__(self, anchors, hw, r, ri, seg=3, k=None, tol=0.0008, steps=5, rim=None):
        self.P = outline(anchors, min_r=(ri + (rim[2] if rim else 0.0)) * 1.15, tol=tol, steps=steps)
        self.hw, self.r, self.ri, self.seg, self.rim = hw, r, ri, seg, rim
        self.k = k or (lambda z: 1.0)        # the width's scale along z (a stock that grows toward the butt)

    def prof(self):
        """the rings from the outline in: (inset, half width, how much of the lumps)"""
        out = []
        for j in range(self.seg + 1):
            th = (math.pi / 2) * j / self.seg
            h = self.hw - self.r + self.r * math.sin(th)
            if self.rim: h += self.rim[0] * math.sin(th) ** 2
            out.append((self.ri * (1 - math.cos(th)), h, (2.0 - math.sin(th)) if self.rim else 0.0))   # (the edge's wall the most uneven)
        if self.rim: out.append((self.ri + self.rim[2], self.hw - self.rim[1], 0.0))
        return out

    def lump(self, z, y):
        return lumps(z, y, self.rim[3], self.rim[4]) if self.rim else 0.0

    def x(self, z, y):
        if not self.rim:
            d = max(0.0, min(self.ri, depth_in(self.P, z, y)))
            c = 1 - d / self.ri
            return (self.hw - self.r + self.r * math.sqrt(max(0.0, 1 - c * c))) * self.k(z)
        pr = self.prof(); d = max(0.0, depth_in(self.P, z, y))
        h, w = pr[-1][1], pr[-1][2]
        for (d0, h0, w0), (d1, h1, w1) in zip(pr, pr[1:]):
            if d <= d1:
                t = (d - d0) / max(1e-12, d1 - d0); h, w = h0 + (h1 - h0) * t, w0 + (w1 - w0) * t
                break
        return (h + w * self.lump(z, y)) * self.k(z)

    def bm(self, inlay=None, cut=None):
        """the solid; inlay: a second bm that takes its two flat faces (a toasted inlay, its seam under the piping), or
           only their part on one side of a line: cut = ((z, y) on it, (z, y) the normal toward the inlay's side)"""
        bm = bmesh.new()
        rings = {1: [], -1: []}
        for d, h, w in self.prof():
            Q = K.unloop(K.offset(self.P, d)) if d > 0 else self.P
            for s in (1, -1): rings[s].append([bm.verts.new(_P(s * (h + w * self.lump(a, b)) * self.k(a), b, a)) for a, b in Q])
        quads(bm, rings[-1][0], rings[1][0])
        for s in (1, -1):
            for A, B in zip(rings[s], rings[s][1:]): quads(bm, A, B)
            if inlay is None: bm.faces.new(rings[s][-1]); continue
            f = bm.faces.new(rings[s][-1])
            if cut is not None:
                (cz, cy), (nz, ny) = cut
                bmesh.ops.bisect_plane(bm, geom=[f] + list(f.edges) + list(f.verts), plane_co=_P(0, cy, cz), plane_no=_P(0, ny, nz) - _P(0, 0, 0), dist=1e-6)
            for f in [f for f in bm.faces if all(v in set(rings[s][-1]) or abs(abs(v.co.x) - (self.hw) * self.k(-v.co.y)) < 1e-7 for v in f.verts)
                      and abs(f.normal.x) > 0.95 and len(f.verts) > 2]:
                f.normal_update()
                c = f.calc_center_median()
                if cut is None or (-c.y - cz) * nz + (c.z - cy) * ny > 0:      # (Blender's y is the weapon's -z, its z the y)
                    inlay.faces.new([inlay.verts.new(v.co) for v in f.verts]); bm.faces.remove(f)
        if inlay is not None: done(inlay)
        return done(bm)

    def flat(self, tol=0.0005):
        """the outline of its flat faces (fewer points: for the piping laid along it)"""
        return K._simplify(K.unloop(K.offset(self.P, self.ri)), tol, 0.08)


def quads(bm, A, B, closed=True):
    n = len(A)
    for i in range(n if closed else n - 1):
        vs = []
        for v in (A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]):
            if v not in vs: vs.append(v)
        if len(vs) > 2: bm.faces.new(vs)


def tessellate(bm):
    """every n-gon (a concave one too) into triangles that stay inside its outline"""
    bm.normal_update()
    for f in [f for f in bm.faces if len(f.verts) > 4]:
        vs = list(f.verts); n = f.normal
        k = max(range(3), key=lambda i: abs(n[i]))
        flat = [Vector((v.co[(k + 1) % 3], v.co[(k + 2) % 3], 0)) for v in vs]
        bm.faces.remove(f)
        for t in geometry.tessellate_polygon([flat]):
            if len({vs[i] for i in t}) == 3 and not bm.faces.get([vs[i] for i in t]): bm.faces.new([vs[i] for i in t])


def unsliver(bm, area=2e-9):
    """a flat triangle (a point on its long edge, from a cut) gives that edge to its neighbour: no zero-area faces"""
    for _ in range(6):
        bad = [f for f in bm.faces if len(f.verts) == 3 and f.calc_area() < area]
        es = []
        for f in bad:
            e = max(f.edges, key=lambda e: e.calc_length())
            if len(e.link_faces) == 2 and e not in es: es.append(e)
        if not es: break
        bmesh.ops.rotate_edges(bm, edges=es, use_ccw=False)


def done(bm, sharp=40.0):
    """flat n-gons into triangles by the tessellator (a concave cap too), normals out, smooth shading"""
    tessellate(bm)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    unsliver(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K._shade(bm, sharp)
    return bm


def on_flank(surf, s):
    """a placer: (z, y, h above the surface) on the left (s -1) or right (s 1) flank of a surface x(z, y)"""
    return lambda a, b, h: _P(s * (surf(a, b) + h), b, a)


def relief(P, prof, place):
    """a raised shape: the closed outline P inset step by step, prof [(inset, height)] from its buried foot to its top"""
    bm = bmesh.new()
    rings = []
    for d, h in prof:
        Q = K.unloop(K.offset(P, d)) if abs(d) > 1e-9 else P
        rings.append([bm.verts.new(place(a, b, h)) for a, b in Q])
    for A, B in zip(rings, rings[1:]): quads(bm, A, B)
    bm.faces.new(rings[0]); bm.faces.new(rings[-1])
    return done(bm)


BEAD = [(-0.56, -0.28), (-0.45, 0.26), (-0.26, 0.84), (0.0, 1.0), (0.26, 0.84), (0.45, 0.26), (0.56, -0.28)]
DOT = [(0.0, -0.0010), (0.0006, 0.0016), (0.0034, 0.0034)]      # (an eye, a button)
BEAD5 = [(-0.56, -0.28), (-0.42, 0.45), (0.0, 1.0), (0.42, 0.45), (0.56, -0.28)]
BAND = [(-0.50, -0.45), (-0.40, 0.62), (0.0, 1.0), (0.40, 0.62), (0.50, -0.45)]      # (a smile)


def bead(path, w, h, place, closed=True, ends=False, section=BEAD, fade=(0, 0), qs=None):
    """piped icing: a half-round bead w wide, h high with a flared foot sunk in the surface, along a path in the panel's
       plane. ends: rounded ends (an open bead with both ends showing); fade: (points at the start, at the end) over
       which an open bead thins as it runs in under other icing; qs: each point's own fullness (a hand-piped line)"""
    n = len(path)
    st = []
    for i, p in enumerate(path):
        a = path[i - 1] if closed or i else path[0]
        c = path[(i + 1) % n] if closed or i < n - 1 else path[-1]
        d1 = K._norm(p[0] - a[0], p[1] - a[1]); d2 = K._norm(c[0] - p[0], c[1] - p[1])
        if d1 == (0.0, 0.0): d1 = d2
        if d2 == (0.0, 0.0): d2 = d1
        t = K._norm(d1[0] + d2[0], d1[1] + d2[1])
        cs = max(0.5, t[0] * d1[0] + t[1] * d1[1])
        st.append((p[0], p[1], t, 1.0 / cs, 1.0))
    for k in range(fade[0]): st[k] = st[k][:4] + (0.45 + 0.55 * k / fade[0],)
    for k in range(fade[1]): st[-1 - k] = st[-1 - k][:4] + (0.45 + 0.55 * k / fade[1],)
    if qs: st = [p[:4] + (p[4] * q,) for p, q in zip(st, qs)]
    if ends:
        a, b = st[0], st[-1]; ra, rb = w * 0.5 * a[4], w * 0.5 * b[4]      # (as round as the end is full)
        st = [(a[0] - a[2][0] * ra * k, a[1] - a[2][1] * ra * k, a[2], 1.0, q * a[4]) for k, q in ((0.95, 0.3), (0.6, 0.78))] + st
        st += [(b[0] + b[2][0] * rb * k, b[1] + b[2][1] * rb * k, b[2], 1.0, q * b[4]) for k, q in ((0.6, 0.78), (0.95, 0.3))]
    bm = bmesh.new()
    rings = []
    for z, y, t, mk, q in st:
        rings.append([bm.verts.new(place(z - t[1] * u * w * mk * q, y + t[0] * u * w * mk * q, v * h * (q if v > 0 else 1.0)))
                      for u, v in section])
    for A, B in zip(rings, rings[1:]): quads(bm, A, B)
    if closed: quads(bm, rings[-1], rings[0])
    else: bm.faces.new(rings[0]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K._shade(bm, 60.0)
    return bm


def gumdrop(zc, yc, place, r=0.0080, h=0.0100, n=12):
    """a sugared gumdrop: a soft dome, its foot sunk in the surface"""
    prof = [(-0.0020, r * 0.93), (0.0, r), (h * 0.38, r * 0.97), (h * 0.70, r * 0.80), (h * 0.90, r * 0.50)]
    bm = bmesh.new()
    rings = [[bm.verts.new(place(zc + rr * math.cos(2 * math.pi * i / n), yc + rr * math.sin(2 * math.pi * i / n), hh)) for i in range(n)]
             for hh, rr in prof]
    for A, B in zip(rings, rings[1:]): quads(bm, A, B)
    top = bm.verts.new(place(zc, yc, h))
    for i in range(n): bm.faces.new((rings[-1][i], rings[-1][(i + 1) % n], top))
    bm.faces.new(rings[0])
    return done(bm, sharp=70.0)


def berry(zc, xc, r, h, n=10):
    """a round holly berry standing upright on the roof icing's crown at (zc, xc): its foot sunk below the crown's
       lowest point under it, so it sits down on the curve without leaning"""
    B = on_crown(zc, xc, 0.0)
    low = min(on_crown(zc + r * math.cos(2 * math.pi * i / 12), xc + r * math.sin(2 * math.pi * i / 12), 0.0).z for i in range(12))
    sink = B.z - low + 0.0015
    prof = [(-sink, r * 0.80), (h * 0.12, r * 0.97), (h * 0.40, r), (h * 0.70, r * 0.86), (h * 0.91, r * 0.48)]
    bm = bmesh.new()
    rings = [[bm.verts.new(B + _P(rr * math.sin(2 * math.pi * i / n), hh, rr * math.cos(2 * math.pi * i / n)) - _P(0, 0, 0))
              for i in range(n)] for hh, rr in prof]
    for A_, B_ in zip(rings, rings[1:]): quads(bm, A_, B_)
    top = bm.verts.new(B + _P(0, h, 0) - _P(0, 0, 0))
    for i in range(n): bm.faces.new((rings[-1][i], rings[-1][(i + 1) % n], top))
    bm.faces.new(rings[0])
    return done(bm, sharp=70.0)


def dot(z, y, r, n=12):
    return [(z + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


SEC4 = [(-0.56, -0.28), (-0.30, 0.90), (0.30, 0.90), (0.56, -0.28)]       # (a cheaper bead, for the plainer right side)


def piped(pts, step, seed, amp=0.0009, wave=0.075, jit=0.12, end=1.30):
    """a hand-piped line: the path through pts resampled about step apart, swaying a little either side (amp over a
       long wave, never a zigzag) and a little fuller or thinner along it, a round blob where it starts and stops;
       returns the path and each point's fullness, for bead(qs=, ends=True)"""
    L = [0.0]
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    n = max(2, round(L[-1] / step))
    rnd = random.Random(seed); ph, ph2 = rnd.uniform(0, 6.3), rnd.uniform(0, 6.3)
    path, qs = [], []
    for k in range(n + 1):
        s = L[-1] * k / n
        i = max(0, min(len(pts) - 2, next((m - 1 for m in range(1, len(L)) if s <= L[m]), len(L) - 2)))
        t = 0.0 if L[i + 1] <= L[i] else (s - L[i]) / (L[i + 1] - L[i])
        d = K._norm(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
        o = amp * math.sin(2 * math.pi * s / wave + ph) * min(1.0, k, n - k)
        path.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t - d[1] * o, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t + d[0] * o))
        qs.append(end if k in (0, n) else 1.0 + jit * math.sin(2 * math.pi * s / (0.7 * wave) + ph2) + rnd.uniform(-0.04, 0.04))
    return path, qs


def finish(bm, sharp=50.0):
    """an open sheet's faces into triangles, welded, smooth (its faces already turned outward)"""
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    tessellate(bm)
    for f in [f for f in bm.faces if f.calc_area() < 1e-12]: bm.faces.remove(f)
    unsliver(bm)
    K._shade(bm, sharp)
    return bm


def candy_grid(G, F, ref, bms, bump=None):
    """candy stripes over a grid of points G[i][j] (i round a loop, its first column repeated as the last; j along):
       F[i][j] the stripe count there (linear over each cell): each cell cut into its bands k <= F < k + 1, the even
       ones into bms[0], the odd into bms[1]; ref(c) a direction out of the surface near c (each piece faces it);
       bump(c, t): how far a point is pushed out, t from 0 at a stripe's edge to 1 at its middle (each stripe full in
       the middle, soft grooves between, as on the magazine)"""
    def clip(poly, lim, sg):
        out = []
        for m in range(len(poly)):
            a, b = poly[m - 1], poly[m]
            da, db = sg * (a[2] - lim), sg * (b[2] - lim)
            if da * db < -1e-18:
                f = da / (da - db); out.append(tuple(a[q] + (b[q] - a[q]) * f for q in range(3)))
            if db >= -1e-12: out.append(b)
        return out
    for i in range(len(G) - 1):
        for j in range(len(G[0]) - 1):
            p = (G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1])
            f = (F[i][j], F[i + 1][j], F[i + 1][j + 1], F[i][j + 1])
            cell = [(0.0, 0.0, f[0]), (1.0, 0.0, f[1]), (1.0, 1.0, f[2]), (0.0, 1.0, f[3])]
            st = 0.5 if bump else 1.0
            for kk in range(math.floor(min(f) / st), math.ceil(max(f) / st)):
                k = math.floor(kk * st + 1e-9)
                poly = clip(clip(cell, kk * st, 1), (kk + 1) * st, -1)
                if len(poly) < 3: continue
                co = [p[0] * (1 - a) * (1 - b) + p[1] * a * (1 - b) + p[2] * a * b + p[3] * (1 - a) * b for a, b, _ in poly]
                if bump: co = [c + bump(c, 1.0 - abs(2.0 * (fv - k) - 1.0)) for c, (a, b, fv) in zip(co, poly)]
                ded = [co[0]]
                for c in co[1:]:
                    if (c - ded[-1]).length > 1e-7: ded.append(c)
                if len(ded) > 2 and (ded[-1] - ded[0]).length < 1e-7: ded.pop()
                if len(ded) < 3: continue
                nrm = Vector((0, 0, 0))
                for m in range(len(ded)): nrm += ded[m - 1].cross(ded[m])
                if nrm.length < 1e-12: continue
                cen = sum(ded, Vector((0, 0, 0))) / len(ded)
                if nrm.dot(ref(cen)) < 0: ded.reverse()
                bm = bms[k % 2]
                bm.faces.new([bm.verts.new(c) for c in ded])


def thick(P, face, r, ri, seg=2):
    """a cookie cut to the outline P set through a part: its flat faces at x = +-face(z), its edge rounded (losing r
       of width over ri of inset)"""
    bm = bmesh.new(); rings = {1: [], -1: []}
    for j in range(seg + 1):
        th = (math.pi / 2) * j / seg
        d = ri * (1 - math.cos(th)); h = r * math.sin(th) - r
        Q = K.unloop(K.offset(P, d)) if d > 0 else P
        for s in (1, -1): rings[s].append([bm.verts.new(_P(s * (face(a) + h), b, a)) for a, b in Q])
    quads(bm, rings[-1][0], rings[1][0])
    for s in (1, -1):
        for A, B in zip(rings[s], rings[s][1:]): quads(bm, A, B)
        bm.faces.new(rings[s][-1])
    return done(bm)


# ------------------------------------------------------------------------------------------------ the parts
RW, RT, RB, FZ, RZ = 0.0245, 0.030, -0.042, -0.225, 0.125      # the receiver: half width, top, bottom, front, back
CW = 0.0222                                                     # the dust cover (the roof): half width


def roof():
    """the cookie under the receiver's icing, crown to flank: [(x, y)] of the cover's arch, its wall, the receiver's side"""
    return [(0.0, 0.0605), (0.0065, 0.0601), (0.0125, 0.0583), (0.0175, 0.0550), (0.0210, 0.0500), (CW, 0.0440),
            (CW, 0.0160), (CW, -0.0400)]      # (the receiver's face: its risen rim stands a little out of it)


def smooth_roof(k=2):
    """the roof with its arch (crown to the cover's wall) refined along a smooth curve: the icing's back end, seen
       end-on down the sights, is round, not faceted"""
    R = roof(); n = 5
    ext = [(-R[1][0], R[1][1])] + R[:n + 2]
    out = []
    for i in range(n):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        for j in range(k):
            t = j / k
            out.append(tuple(0.5 * (2 * p1[c] + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t * t
                                    + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t ** 3) for c in (0, 1)))
    return out + R[n:]


def gasroof():
    """the same for the upper handguard"""
    return [(0.0, 0.0845), (0.0105, 0.0822), (0.0190, 0.0758), (0.0245, 0.0665), (0.0268, 0.0560), (0.0262, 0.0450),
            (0.0225, 0.0300)]


class Unrolled:
    """a roof's section laid flat: a = distance along it from the crown (left negative), so a sheet of icing is drawn
       flat, its edge rounded flat, then wrapped over the cookie at an even thickness"""
    def __init__(self, R):
        self.R = R
        self.A = [0.0]
        for p, q in zip(R, R[1:]): self.A.append(self.A[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
        self.N = []
        for i in range(len(R)):
            p = R[max(0, i - 1)]; q = R[min(len(R) - 1, i + 1)]
            if i == 0: self.N.append((0.0, 1.0)); continue
            d = K._norm(q[0] - p[0], q[1] - p[1]); self.N.append((-d[1], d[0]))

    def a_of_y(self, y):
        """the distance down the section at height y"""
        for i in range(len(self.R) - 1):
            y0, y1 = self.R[i][1], self.R[i + 1][1]
            if y1 <= y <= y0: return self.A[i] + (self.A[i + 1] - self.A[i]) * (y0 - y) / (y0 - y1)
        raise ValueError(y)

    def at(self, z, a, h):
        s = -1 if a < 0 else 1; a = abs(a)
        i = max(0, min(len(self.A) - 2, next((k - 1 for k in range(1, len(self.A)) if a <= self.A[k]), len(self.A) - 2)))
        t = (a - self.A[i]) / (self.A[i + 1] - self.A[i])
        x = self.R[i][0] + (self.R[i + 1][0] - self.R[i][0]) * t; y = self.R[i][1] + (self.R[i + 1][1] - self.R[i][1]) * t
        n = K._norm(*[self.N[i][k] + (self.N[i + 1][k] - self.N[i][k]) * t for k in (0, 1)])
        return _P(s * (x + n[0] * h), y + n[1] * h, z)


def icing_sheet(section, Z0, Z1, EY, left, right, T=0.0052, swell=lambda z: 1.0, rows=(), rc=0.011, tip=0.34, bends=99, tol=0.0008, rings=4,
                sh=0.0105, sd=0.0056):
    """a thick smooth sheet of icing over a roof section from Z0 to Z1, its edge at height EY on both sides, running
       down in fat drips: left / right [(centre z, tip y, half width)] rear to front"""
    U = Unrolled(section)

    def drip(z, y, w):
        """a soft shoulder, a slightly narrower neck, a round full tip; rear to front"""
        e = U.a_of_y(EY); t = U.a_of_y(y)
        return [(z + w + sh, e - 0.0004), (z + w * 1.02, e + sd), (z + w * 0.92, max((e + t) / 2, t - w * 1.9)), (z + w, t - w * 0.95),
                (z + w * 0.70, t - w * 0.25), (z, t), (z - w * 0.70, t - w * 0.25), (z - w, t - w * 0.95),
                (z - w * 0.92, max((e + t) / 2, t - w * 1.9)), (z - w * 1.02, e + sd), (z - w - sh, e - 0.0004)]
    e = U.a_of_y(EY)
    O = [(Z1, -e, rc)]
    for d in left: O += [(z, -a) for z, a in drip(*d)]
    O += [(Z0, -e, rc), (Z0, e, rc)]
    for d in reversed(right): O += list(reversed(drip(*d)))
    O.append((Z1, e, rc))
    P = outline(O, tol=tol, steps=4, max_seg=0.09)
    prof = [(0.0006, -0.0020), (0.0002, 0.0016), (0.0020, 0.0040), (0.0056, T)] if rings == 4 else \
           [(0.0006, -0.0020), (0.0003, 0.0022), (0.0050, T)]
    bm = bmesh.new()
    rings = [[bm.verts.new((a, b, h)) for a, b in (K.unloop(K.offset(P, d)) if d else P)] for d, h in prof]
    for A, B in zip(rings, rings[1:]): quads(bm, A, B)
    under = bm.faces.new(rings[0]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    top = max(abs(v.co.y) for v in rings[-1])

    def cut(co, no):      # (the buried underside stays one piece)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + [f for f in bm.faces if f is not under], plane_co=co, plane_no=no, dist=2e-5)
    for a in U.A[1:bends + 1]:
        if a < top:
            for s in (1, -1): cut((0, s * a, 0), (0, 1, 0))
    cut((0, 0, 0), (0, 1, 0))
    for z in rows: cut((z, 0, 0), (1, 0, 0))
    tips = [(z, -U.a_of_y(y) + w, w) for z, y, w in left] + [(z, U.a_of_y(y) - w, w) for z, y, w in right]
    tessellate(bm)
    for v in bm.verts:
        z, a, h = v.co
        if h > 0.0005:      # (fuller at each drip's tip)
            k = max([math.exp(-((z - tz) ** 2 + (a - ta) ** 2) / (w * 1.05) ** 2) for tz, ta, w in tips] + [0.0])
            h *= (1.0 + tip * k) * swell(z)
        v.co = U.at(z, a, h)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    unsliver(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K._shade(bm, 60.0)
    return bm


CAP_Z0, CAP_Z1, CAP_T = -0.1815, 0.1325, 0.0052


def cap_swell(z):
    """the roof icing's thickness: more toward the back and at the front end, thin where the optic mount's arms and
       rail pass over"""
    def up(a, b): t = max(0.0, min(1.0, (z - a) / (b - a))); return t * t * (3 - 2 * t)
    return 1.0 + 0.55 * up(-0.016, 0.055) * (1 - 0.6 * up(0.085, CAP_Z1)) + 0.25 * up(-0.118, -0.160)


def on_crown(a, b, h):
    """a placer on the roof icing's crown: (z, x, h above its top)"""
    R = smooth_roof(); x = abs(b)
    i = next((k for k in range(len(R) - 1) if R[k][0] <= x <= R[k + 1][0]), len(R) - 2)
    t = (x - R[i][0]) / max(1e-9, R[i + 1][0] - R[i][0])
    return _P(b, R[i][1] + (R[i + 1][1] - R[i][1]) * t + CAP_T * cap_swell(a) + h, a)


def icing_cap():
    """THE ROOF'S ICING: one smooth thick sheet over the dust cover, its edge on the wall just over the mount's plate"""
    Z0, Z1, swell = CAP_Z0, CAP_Z1, cap_swell
    # (on the left the mount's plate sits between the third drip and the fourth)
    # (each drip its own length and the gaps uneven, as icing runs)
    left = [(0.0930, 0.0150, 0.0076), (0.0480, -0.0185, 0.0100), (-0.0080, 0.0240, 0.0072), (-0.1560, 0.0040, 0.0094)]
    right = [(0.0990, -0.0100, 0.0096), (0.0130, 0.0020, 0.0086), (-0.1690, 0.0160, 0.0082)]
    return icing_sheet(smooth_roof(), Z0, Z1, 0.0375, left, right, swell=swell, rows=(-0.125, -0.02, 0.03, 0.09), bends=10, rings=3,
                       tol=0.0010)


def icing_fore():
    """the same icing over the upper handguard (the AK's gas tube cover)"""
    left = [(-0.2960, 0.0395, 0.0090), (-0.3630, 0.0525, 0.0078)]
    right = [(-0.3120, 0.0520, 0.0080), (-0.3650, 0.0410, 0.0094)]
    return icing_sheet(gasroof(), -0.3970, -0.2640, 0.0665, left, right, tol=0.0012, rings=3)


def shoulder(hw, r, ri, top, lift=0.0003, down=0.02):
    """a snow cap's section over a Cookie's top edge, crown to flank, just over its round (Cookie.x's own curve)"""
    out = [(0.0, top + lift)]
    for d in (0.0, 0.12, 0.3, 0.55, 0.8, 1.0):
        c = 1 - d
        out.append((hw - r + r * math.sqrt(max(0.0, 1 - c * c)) + lift, top - d * ri + lift * (1 - d)))
    return out + [(hw + lift, down)]


GB = (0.0272, 0.0070, 0.0080)       # the softened blocks (half width, round, its inset): the gas block
RS = (0.0220, 0.0060, 0.0070)       # the rear sight block
FT = (0.0228, 0.0050, 0.0060)       # the front sight tower


def icing_gasblock():
    """a thin rounded snow cap on the gas block's top (no lone drip: a dab with one drip reads as a letter)"""
    sec = shoulder(*GB, 0.0710)
    return icing_sheet(sec, -0.4555, -0.4385, 0.0595, [], [], T=0.0040,
                       rc=0.0050, tip=0.30, tol=0.0011, rings=3, sh=0.0035, sd=0.0030)


def icing_fsight():
    """a small rounded snow cap on the front sight tower's top and shoulders, no drip (a dab with one drip reads as a
       letter), all well under the aim line (the post and the ears stand out of it)"""
    sec = shoulder(*FT, 0.0900, down=0.07)
    return icing_sheet(sec, -0.6725, -0.6515, 0.0848, [], [], T=0.0030,
                       rc=0.0045, tip=0.30, tol=0.0011, rings=3, sh=0.0024, sd=0.0022)


def icing_rsight():
    """a thin rounded snow cap on the rear sight block's shoulders, no drip (a dab with a drip or two reads as a letter; under the leaf and the slider
       it is hidden; it stops short of the notch plate; in the sight node, so an optic hides it with the sight)"""
    sec = shoulder(*RS, 0.1002, lift=0.0002, down=0.07)
    return icing_sheet(sec, -0.2420, -0.1950, 0.0935, [], [], T=0.0032,
                       rc=0.0040, tip=0.30, tol=0.0011, rings=3, sh=0.0030, sd=0.0026, bends=3)


def hull(pts):
    """the convex hull, counter-clockwise"""
    pts = sorted(set(pts))
    def half(P):
        h = []
        for p in P:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0: h.pop()
            h.append(p)
        return h
    lo, up = half(pts), half(pts[::-1])
    return lo[:-1] + up[:-1]


def candy_barrel(z0=-0.4772, z1=-0.6305, T=0.0030, bulge=0.0012, W=0.0195, N=16):
    """THE BARREL AS THE CANE: the whole barrel seen between the gas block and the front sight wound in red and white
       like the magazine (each stripe full in its middle): a sleeve rising out of the barrel at the gas block and
       rounding down into the front sight ring's face; the cleaning rod stays under it"""
    BY, R0 = 0.015, 0.0245
    L = z0 - z1
    S = [0.0, 0.0025, 0.0050, L - 0.0050, L - 0.0025, L]
    O = [-0.0015, 0.6 * T, T, T, 0.6 * T, -0.0015]
    per = 2 * math.pi * (R0 + T)
    n = max(1, round(0.8 * per / (2 * W))); slope = 2 * W * n / per
    G = [[_P((R0 + o) * math.cos(2 * math.pi * i / N), BY + (R0 + o) * math.sin(2 * math.pi * i / N), z0 - s) for s, o in zip(S, O)]
         for i in range(N + 1)]
    F = [[(s - slope * per * i / N) / W for s in S] for i in range(N + 1)]
    # (the stripes' phase set so no stripe edge or middle passes close by a grid point: no slivers)
    off = max((k / 200 for k in range(200)), key=lambda o: min(abs(2 * (f + o) - round(2 * (f + o))) for r in F for f in r))
    F = [[f + off for f in r] for r in F]

    def radial(c):
        return Vector((c.x, 0.0, c.z - BY)).normalized()
    bms = [bmesh.new(), bmesh.new()]
    candy_grid(G, F, radial, bms, bump=lambda c, t: radial(c) * bulge * t * min(1.0, max(0.0, (z0 + c.y) / 0.005), max(0.0, (-c.y - z1) / 0.005)))
    return [finish(bm) for bm in bms]


def peppermint(zb=-0.6880, zf=-0.7160, R=0.0475, m=4, N=16):
    """THE MUZZLE'S PEPPERMINT: a fat round candy on the brake just behind its face, m red and m white stripes swirling
       from the brake out over the rim and back in; it sits down on the brake in a soft flared foot at both faces (sunk
       in it: no gap), the brake's face, its bore and the node as they are"""
    BY, RB_ = 0.015, 0.031                       # (the brake's radius)
    re = 0.0075; rf = 0.0345                     # (the rim's round; where each face meets its foot)
    c45 = math.cos(math.pi / 4)
    prof = [(RB_ - 0.0016, zb + 0.0032), (RB_ + 0.0010, zb + 0.0010), (rf, zb), (R - re, zb),
            (R - re + re * c45, zb - re + re * c45), (R, zb - re), (R, zf + re), (R - re + re * c45, zf + re - re * c45),
            (R - re, zf), (rf, zf), (RB_ + 0.0010, zf - 0.0010), (RB_ - 0.0016, zf - 0.0032)]
    A = [0.0]
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]): A.append(A[-1] + math.hypot(r1 - r0, z1 - z0))
    sw = [2.6 * a / A[-1] for a in A]            # (how far round each stripe has swirled)
    zm = (zb + zf) / 2; rc = R - re
    G = [[_P(r * math.cos(2 * math.pi * i / N), BY + r * math.sin(2 * math.pi * i / N), z) for r, z in prof] for i in range(N + 1)]
    F = [[2 * m * i / N + w for w in sw] for i in range(N + 1)]
    off = max((k / 100 for k in range(100)), key=lambda o: min(abs((f + o) - round(f + o)) for r in F for f in r))
    F = [[f + off for f in r] for r in F]

    def out(c):
        a = math.atan2(c.z - BY, c.x)
        return c - Vector((0.8 * rc * math.cos(a), -zm, BY + 0.8 * rc * math.sin(a)))
    bms = [bmesh.new(), bmesh.new()]
    candy_grid(G, F, out, bms)
    return [finish(bm) for bm in bms]


def candy_mag(g):
    """THE MAGAZINE: the base's curve (gun_ak) as a candy cane: wide red and white stripes wound round it, each stripe
       a little full, so they meet in soft grooves; the chocolate floorplate under it"""
    R, TH, Z0, Y0 = 0.62, 0.5, -0.1025, -0.03
    HX, HO, p = 0.0236, 0.0485, 4.2                          # half width, half depth; a soft-cornered section
    N = 18
    sec = []
    for i in range(N):
        t = 2 * math.pi * (i + 0.5) / N
        c, s_ = math.cos(t), math.sin(t)
        sec.append((math.copysign(abs(c) ** (2 / p), c), math.copysign(abs(s_) ** (2 / p), s_)))
    per = [0.0]
    for i in range(N):
        a, b = sec[i], sec[(i + 1) % N]
        per.append(per[-1] + math.hypot((b[0] - a[0]) * HX, (b[1] - a[1]) * HO))
    S = (TH - 0.004) * R                                       # the length down the curve
    W = 0.0325; TURNS = 3                                      # a stripe's height along the curve; pairs per turn
    slope = TURNS * 2 * W / per[-1]

    def pt(i, s, h):
        u, v = sec[i % N]
        th = s / R
        n = K._norm(u * abs(u) ** (p - 2) / HX, v * abs(v) ** (p - 2) / HO)
        x, off = u * HX + n[0] * h, v * HO + n[1] * h
        z = Z0 - R * (1 - math.cos(th)); y = Y0 - R * math.sin(th)
        return _P(x, y - off * math.sin(th), z + off * math.cos(th))
    ROWS = [(0.0, 0.0), (0.5, 0.0016), (1.0, 0.0)]
    RED = 0.80                                                 # (a red stripe's height against a white one's: white leads)
    bms = {'red': bmesh.new(), 'sugar': bmesh.new()}
    k0 = -int(slope * per[-1] / W) - 1
    for k in range(k0, int(S / W) + 1):
        bm = bms['red' if k % 2 == 0 else 'sugar']
        for i in range(N):
            for (t0, h0), (t1, h1) in zip(ROWS, ROWS[1:]):
                wr = 2 * W * RED / (1 + RED)
                lo_ = (k // 2) * 2 * W + (0.0 if k % 2 == 0 else wr); hi_ = (k // 2) * 2 * W + (wr if k % 2 == 0 else 2 * W)
                def s_at(t, j): return lo_ + t * (hi_ - lo_) + slope * per[j]
                poly = [(0, s_at(t0, i), h0), (1, s_at(t0, i + 1), h0), (1, s_at(t1, i + 1), h1), (0, s_at(t1, i), h1)]
                for lim, sg in ((0.0, 1), (S, -1)):            # clip to the magazine's two ends
                    out = []
                    for m in range(len(poly)):
                        a, b = poly[m - 1], poly[m]
                        da, db = sg * (a[1] - lim), sg * (b[1] - lim)
                        if da * db < -1e-16:
                            f = da / (da - db); out.append(tuple(a[q] + (b[q] - a[q]) * f for q in range(3)))
                        if db >= -1e-12: out.append(b)
                    poly = out
                    if len(poly) < 3: break
                if len(poly) < 3: continue
                vs = []
                for c, s, h in poly:
                    A, B = pt(i, s, h), pt(i + 1, s, h)
                    vs.append(bm.verts.new(A + (B - A) * c))
                bm.faces.new(vs)
    # (both ends are closed inside other parts: the top in the receiver, the foot in the floorplate)
    for s, sl in ((0.0, 'sugar'), (S, 'sugar')):
        bm = bms[sl]; f = bm.faces.new([bm.verts.new(pt(i, s, 0.0)) for i in range(N)])
    ref = {}
    for sl, bm in bms.items():
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=2e-5)
        bm.normal_update()
        for f in bm.faces:       # outward from the curve's own middle line
            c = f.calc_center_median(); y, z = c.z, -c.y
            th = math.atan2(-(y - Y0), z - (Z0 - R))
            m = _P(0, Y0 - R * math.sin(th), Z0 - R * (1 - math.cos(th)))
            if len(f.verts) < N and f.normal.dot(c - m) < 0: f.normal_flip()
        K._shade(bm, 75.0)
        add(g, 'mag_wzA__' + sl, bm)

    def spine(th, off=0.0):
        z = Z0 - R * (1 - math.cos(th)); y = Y0 - R * math.sin(th)
        return (z + off * math.cos(th), y - off * math.sin(th))
    W2 = HO + 0.0032
    floor = Cookie([spine(TH - 0.026, W2) + (0.004,), spine(TH - 0.026, -W2) + (0.004,), spine(TH + 0.026, -W2) + (0.004,),
                    spine(TH + 0.026, W2) + (0.004,)], HX + 0.0036, 0.0050, 0.0052, seg=2, tol=0.0009, steps=3)
    add(g, 'mag_wzN__metal', floor.bm())


def man_outline(zc, yc, H, tilt, tol=0.0010, compact=False):
    """the gingerbread man's outline: a big round head, stubby arms held out, stubby legs; zc, yc his middle, H his
       height, tilt (degrees) leaning his head toward the butt; compact: shorter arms and legs (a bigger man on the
       same stock)"""
    half = [(0.0, 1.0), (0.130, 0.955), (0.196, 0.825), (0.160, 0.700), (0.118, 0.646), (0.185, 0.606), (0.330, 0.628), (0.430, 0.622),
            (0.492, 0.545), (0.450, 0.462), (0.340, 0.430), (0.222, 0.404), (0.196, 0.320), (0.215, 0.215), (0.264, 0.125),
            (0.266, 0.040), (0.194, -0.004), (0.112, 0.030), (0.062, 0.130), (0.0, 0.188)]
    if compact:
        half = [(0.0, 1.0), (0.150, 0.958), (0.228, 0.820), (0.182, 0.694), (0.128, 0.646), (0.185, 0.610), (0.296, 0.632), (0.372, 0.620),
                (0.422, 0.550), (0.390, 0.470), (0.300, 0.438), (0.214, 0.406), (0.194, 0.320), (0.206, 0.215), (0.242, 0.125),
                (0.244, 0.040), (0.178, -0.004), (0.104, 0.030), (0.058, 0.130), (0.0, 0.192)]
    pts = half + [(-x, y) for x, y in half[-2:0:-1]]
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))

    def at(x, y):
        """the man's own frame (heights, feet 0) -> the panel"""
        u, v = x * H, (y - 0.5) * H
        return (zc + u * c + v * s, yc - u * s + v * c)
    return at, outline([at(x, y) for x, y in pts], tol=tol, max_seg=0.05)


def soft_blocks(g):
    """THE DARK BLOCKS, softened like the handguards: the base's gas block, rear sight block and front sight tower
       rebuilt as puffy baked pieces, the front sight's ring and lug rounder; the barrel, gas tube and cleaning rod, the
       rear leaf, notch and slider, the ears and the post are the base's own (gun_ak), so the sight picture is too"""
    SY, BY, GY = g.spots['sight'][1], g.spots['muzzle'][1], 0.047
    for key in (('barrel_wzN', 'metal'), ('sight_wzN', 'metal'), ('fsight_wzN', 'metal')):
        g.pieces.pop(key).free()
    add(g, 'barrel_wzN__metal', lathe([(FZ + 0.01, 0), (FZ + 0.01, 0.0245), (-0.69, 0.0245), (-0.69, 0)], y=BY, sides=20))
    add(g, 'barrel_wzN__metal', lathe([(-0.255, 0), (-0.255, 0.0205), (-0.445, 0.0205), (-0.445, 0)], y=GY + 0.003, sides=20))
    add(g, 'barrel_wzN__metal', lathe([(-0.418, 0), (-0.418, 0.0095), (-0.62, 0.0095), (-0.62, 0.0115), (-0.646, 0.0115),
                                       (-0.646, 0)], y=BY - 0.029, sides=12))
    add(g, 'barrel_wzN__metal', Cookie([(-0.428, BY - 0.029, S0), (-0.476, BY - 0.029, S0), (-0.476, GY + 0.008, 0.009),
                                        (-0.46, GY + 0.024, 0.009), (-0.428, GY + 0.024, 0.006)], *GB, seg=2).bm())
    # the rear sight: the block puffy, the leaf, notch and slider the base's
    add(g, 'sight_wzN__metal', Cookie([(-0.264, 0.018, S0), (-0.168, 0.018, S0), (-0.168, 0.088, 0.006), (-0.175, 0.098, 0.004),
                                       (-0.238, 0.1, S0), (-0.254, 0.096, 0.006), (-0.264, 0.074, 0.006)], *RS, seg=2).bm())
    leaf = slab(C([(-0.25, 0.098), (-0.166, 0.098), (-0.166, 0.109), (-0.25, 0.1065)]), 'zy', -0.0165, 0.0165)
    notch = slab(C([(-0.182, 0.1), (-0.164, 0.1), (-0.164, SY, 0.0015), (-0.182, SY, 0.0015)]), 'zy', -0.0215, 0.0215)
    vcut = slab(C([(-0.0078, SY + 0.02), (-0.0078, SY - 0.004, 0.002), (0.0078, SY - 0.004, 0.002), (0.0078, SY + 0.02)]),
                'xy', -0.19, -0.16)
    slider = slab(C(rect(-0.23, -0.206, 0.1, 0.1085)), 'zy', -0.019, 0.019)
    add(g, 'sight_wzN__metal', hs([notch], cuts=[vcut], bevel=0.0004, cb=0))   # (its outline in the sights as the base's)
    add(g, 'sight_wzN__metal', hs([leaf, slider], bevel=0.0030, segs=2))      # (softer: both sit behind the notch's plate)
    # the front sight: the tower puffy, its ring and lug rounder, the ears and the post the base's
    F0, F1 = -0.63, -0.682
    fring = lathe([(F0, 0), (F0, 0.0305), (F1, 0.0305), (F1, 0)], y=BY, sides=16)
    lug = slab(C([(F0 - 0.004, BY - 0.02), (F1, BY - 0.02), (F1, BY - 0.045, 0.006), (F0 - 0.012, BY - 0.04, 0.006)]),
               'zy', -0.0095, 0.0095)
    add(g, 'fsight_wzN__metal', hs([fring, lug], bevel=0.0045))
    add(g, 'fsight_wzN__metal', Cookie([(F0, BY + 0.012, S0), (F1, BY + 0.012, S0), (F1 + 0.005, 0.09, S0), (F0 - 0.018, 0.09, S0)],
                                       *FT, seg=2).bm())
    ears = slab(C([(-0.017, 0.08), (0.017, 0.08), (0.017, SY + 0.001), (0.012, SY + 0.001), (0.012, 0.099),
                   (-0.012, 0.099), (-0.012, SY + 0.001), (-0.017, SY + 0.001)]), 'xy', F0 - 0.016, F1 + 0.007)
    add(g, 'fsight_wzN__metal', hs([ears], bevel=0.0022, segs=2))       # (rounder than the base's, the window the same)
    FM = (F0 + F1) / 2 - 0.004
    add(g, 'fsight_wzN__metal', hs([slab(C([(FM - 0.0058, 0.088), (FM + 0.0058, 0.088), (FM + 0.0034, SY),
                                            (FM - 0.0034, SY)]), 'zy', -0.0048, 0.0048)], bevel=0.0008))


def holly_leaf(z, x, ang, L=0.0420, W=0.0190, n=6):
    """a plain holly leaf lying on the roof's crown: its stem end at (z, x), pointing ang degrees from +z toward +x"""
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    side = [(k / n, 0.5 * W * math.sin(math.pi * k / n) ** 0.7) for k in range(n + 1)]
    pts = side + [(u, -v) for u, v in side[-2:0:-1]]
    P = [(z + u * L * ca - v * sa, x + u * L * sa + v * ca) for u, v in pts]
    if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(P, P[1:] + P[:1])) < 0: P.reverse()
    return relief(P, [(-0.0005, -0.0015), (0.0, 0.0004), (0.0013, 0.0020), (0.0030, 0.0026)], on_crown)


def gingerbread():
    g = gun_ak.ak()
    g.name = 'w_' + KEY
    for key in (('body_wzA', 'metal'), ('body_wzN', 'metal'), ('fore_wzB', 'wood'), ('fore_wzN', 'metal'), ('grip_wzB', 'wood'),
                ('stock_wzB', 'wood'), ('stock_wzN', 'metal'), ('mag_wzA', 'mag'), ('mag_wzN', 'olive')):
        g.pieces.pop(key).free()
    g.slots.clear()
    # two baked tones, both matte; the icing glossy over them. 'metal' is the darker bake (the sights keep that slot)
    g.slot('metal', '7e4a28', 'r'); g.rough['metal'] = 0.80
    g.slot('cookie', 'b07644', 'r'); g.rough['cookie'] = 0.80
    g.slot('icing', 'dcd4c8', 'p'); g.rough['icing'] = 0.20
    g.slot('red', 'a5262b', 'p'); g.rough['red'] = 0.48            # (the candy satin: no long streak of shine)
    g.slot('sugar', 'dcd4c8', 'p'); g.rough['sugar'] = 0.48        # (the candy's white)
    g.slot('leaf', '5a6b46', 'r'); g.rough['leaf'] = 0.62
    g.slot('gum', 'a8282c', 'r'); g.rough['gum'] = 0.66          # (sugared: matte)
    soft_blocks(g)

    # ---------------------------------------------------------------- THE RECEIVER: one fat cookie
    # (its rim stays just inside the optic mount's plate, 24 mm out: the base's 24.5 mm side touched it)
    rec = Cookie([(FZ, RT, S0), (RZ, RT, S0), (RZ, RB, S0), (FZ, RB, S0)], 0.0238, 0.0140, 0.0185, tol=0.0012, steps=4,
                 rim=(0.0, 0.0016, 0.0060, 0.0010, 1))         # (its face 22.2 mm out, where the roof's drips lie on it)
    port = slab(C([(-0.15, 0.001), (-0.064, 0.001), (-0.064, RT + 0.006), (-0.15, RT + 0.006)]), 'zy', 0.0245 - 0.0045, 0.05)
    well = slab(C(rect(-0.154, -0.051, RB - 0.01, RB + 0.010)), 'zy', -0.0185, 0.0185)
    add(g, 'body_wzA__cookie', hs([rec.bm()], cuts=[port, well], bevel=0.0, cb=0))
    # the roof: the dust cover's arch under the icing (the darker bake), seen under its edge and at its back end
    R = roof()[:6] + [(CW, 0.018)]
    arch = [(-x, y, 0) for x, y in reversed(R[1:])] + [(x, y, 0) for x, y in R]
    port2 = slab(C([(-0.1505, 0.0005), (-0.0635, 0.0005), (-0.0635, RT + 0.004), (-0.1505, RT + 0.004)]), 'zy', 0.0211, 0.05)
    add(g, 'body_wzA__metal', hs([slab(arch, 'xy', -0.1750, RZ + 0.0035)], cuts=[port2], bevel=0.0040, segs=2, cb=0))
    # (the base's selector lever and spring button are left off: the right flank is the roof's drips over the bake)

    def body(z, y):
        """the body's flank: the receiver's pillow, the cover's wall over it"""
        return max(rec.x(z, y), CW if y > 0.016 else 0.0)

    # ---------------------------------------------------------------- THE ICING: the roof's cap, the receiver's piping
    add(g, 'body_wzN__icing', icing_cap())
    # a sprig of holly on the ridge behind the optic mount's rail: two plain leaves in a narrow V, three berries of
    # three sizes clumped where they meet (all of it on the crown, between the cover's walls)
    for sg in (-1, 1):
        add(g, 'body_wzN__leaf', holly_leaf(0.0800, sg * 0.0030, sg * 21.0))
    for z, x, r, h in ((0.0660, 0.0000, 0.0150, 0.0180), (0.0835, 0.0100, 0.0120, 0.0145), (0.0850, -0.0105, 0.0098, 0.0120)):
        add(g, 'body_wzN__gum', berry(z, x, r, h, n=10 if r > 0.011 else 9))
    # a hand-piped line along the receiver's lower edge, a round blob at each end
    for s, sec, seed, step in ((-1, BEAD5, 11, 0.0160), (1, SEC4, 12, 0.0300)):     # (the far side's coarser)
        path, qs = piped([(FZ + 0.0160, RB + 0.0150), (RZ - 0.0160, RB + 0.0150)], step, seed)
        add(g, 'body_wzN__icing', bead(path, 0.0080, 0.0046, on_flank(body, s), closed=False, ends=True, section=sec, qs=qs))

    # ---------------------------------------------------------------- THE HANDGUARDS: the upper iced like the roof
    up = [(-0.0225, 0.030, 0.003), (0.0225, 0.030, 0.003), (0.0268, 0.053), (0.0200, 0.0755), (0.0, 0.0845), (-0.0200, 0.0755), (-0.0268, 0.053)]
    ub, _ = K.solid(up, 'xy', -0.4065, -0.2505, r=0.0105, seg=2, ri=0.0095, min_fillet=0.003)
    add(g, 'fore_wzB__cookie', done(ub))
    add(g, 'fore_wzN__icing', icing_fore())

    def fk(z): return 1.0 + 0.12 * min(1.0, max(0.0, (-0.33 - z) / 0.074))      # (the AKM's flared front end)
    low = Cookie([(-0.4165, 0.0225, S0), (-0.2340, 0.0225, S0), (-0.2340, -0.0385, S0), (-0.4165, -0.0400, S0)], 0.0312, 0.0150, 0.0170, k=fk, tol=0.0012, steps=4,
                 rim=(0.0004, 0.00044, 0.0060, 0.0008, 2))     # (its hand thickness within 1 mm of the base, flare too)
    add(g, 'fore_wzB__cookie', low.bm())
    for s, sec, seed, step in ((-1, BEAD5, 21, 0.0160), (1, SEC4, 22, 0.0300)):      # the same line along its lower edge
        path, qs = piped([(-0.4010, -0.0250), (-0.2500, -0.0236)], step, seed)
        add(g, 'fore_wzN__icing', bead(path, 0.0078, 0.0044, on_flank(low.x, s), closed=False, ends=True, section=sec, qs=qs))
    # the front half: the barrel a candy cane, a snow cap with two short drips on the gas block, snow on the front
    # sight's and the rear sight's tops, a peppermint collar behind the brake's face
    red, white = candy_barrel()
    add(g, 'barrel_wzN__red', red); add(g, 'barrel_wzN__sugar', white)
    add(g, 'barrel_wzN__icing', icing_gasblock())
    add(g, 'fsight_wzN__icing', icing_fsight())
    add(g, 'sight_wzN__icing', icing_rsight())
    red, white = peppermint()
    add(g, 'muzzle_wzN__red', red); add(g, 'muzzle_wzN__sugar', white)
    for z0, z1, kx in ((-0.2425, -0.2215, 1.0), (-0.4295, -0.4085, 1.06)):       # the retainer bands
        add(g, 'fore_wzN__metal', hs([slab(C([(-0.0262 * kx, 0.0265), (0.0262 * kx, 0.0265), (0.0300 * kx, 0.006), (0.0300 * kx, -0.026),
                                              (0.0245 * kx, -0.0400), (-0.0245 * kx, -0.0400), (-0.0300 * kx, -0.026), (-0.0300 * kx, 0.006)]),
                                           'xy', z0, z1)], bevel=0.0050, segs=2))

    # ---------------------------------------------------------------- THE GRIP
    Gp = [(0.026, -0.026, 0.004), (0.089, -0.026, 0.004), (0.0925, -0.055), (0.1395, -0.176, 0.012), (0.130, -0.1925, 0.012),
          (0.081, -0.1925, 0.012), (0.0690, -0.150), (0.0530, -0.110), (0.0420, -0.080), (0.0330, -0.055)]
    add(g, 'grip_wzB__cookie', Cookie(Gp, 0.0250, 0.0130, 0.0130, seg=2, tol=0.0013, rim=(0.0004, 0.0005, 0.0040, 0.0008, 3)).bm())

    # ---------------------------------------------------------------- THE STOCK, its darker-baked butt
    def sk(z): return 1.0 + 0.30 * min(1.0, max(0.0, (z - RZ) / 0.335))
    def st_pts(e=0.0):
        return [(0.1000, 0.0235, S0), (0.4755 + e, -0.0130 + e, S0), (0.4755 + e, -0.2140 - e, S0), (0.1750, -0.0745 - e), (0.1000, -0.0410, S0)]
    SR = (0.0004, 0.0022, 0.0070, 0.0011, 4)                      # (the stock's risen rim; its butt follows it)
    stock = Cookie(st_pts(), 0.0232, 0.0150, 0.0180, k=sk, tol=0.0016, rim=SR)
    add(g, 'stock_wzB__cookie', stock.bm())
    dip = Cookie(st_pts(0.0025), 0.0232 + 0.0022, 0.0150, 0.0180, k=sk, seg=2, rim=SR).bm()
    half = slab(C([(0.4618, 0.02), (0.50, 0.02), (0.50, -0.25), (0.4618, -0.25)]), 'zy', -0.06, 0.06)
    add(g, 'stock_wzN__metal', both(dip, half, 0.0014))

    # THE MAN: a thick cookie set through the stock, standing proud of both its flat sides; his head breaks the stock's
    # top edge (clear of the comb, where the cheek goes), the rest of him inside its outline; piped round in white
    ZM, YM, HM, TM = 0.3800, -0.0640, 0.1750, -21.0
    SC = HM / 0.134                                                # (his eyes, smile and buttons scale with him)
    at, man = man_outline(ZM, YM, HM, TM, tol=0.0011, compact=True)
    MT, MR, MI = 0.0078, 0.0052, 0.0058                           # proud of the stock's side by; his edge's round

    def face(z): return stock.hw * sk(z) + MT
    add(g, 'stock_wzN__cookie', thick(man, face, MR, MI))
    if os.environ.get('GB_DEBUG'):
        print('MAN in the stock by (mm, min)', round(1000 * min(depth_in(stock.P, *q) for q in man), 1),
              'z', round(min(q[0] for q in man), 3), round(max(q[0] for q in man), 3))
    rnd = random.Random(5)
    for s in (1, -1):
        ol = K._simplify(K.unloop(K.offset(man, MI + 0.0010)), 0.0015 if s < 0 else 0.0030, 0.08)   # (the far side coarser)
        M = lambda a, b, h, s=s: _P(s * (face(a) + h), b, a)
        add(g, 'stock_wzN__icing', bead(ol, 0.0058, 0.0030, M, section=BEAD5 if s < 0 else SEC4,
                                        qs=[1.0 + rnd.uniform(-0.09, 0.09) for _ in ol]))
        for ex in (-0.084, 0.084):
            add(g, 'stock_wzN__icing', relief(dot(*at(ex, 0.862), 0.0058 * SC, 9 if s < 0 else 8), DOT, M))
        sm = [at(0.122 * math.sin(t), 0.796 - 0.078 * math.cos(t)) for t in (math.radians(a) for a in range(-66, 67, 22 if s < 0 else 33))]
        add(g, 'stock_wzN__icing', bead(sm, 0.0058 * SC, 0.0028 * SC, M, closed=False, ends=True, section=BAND))
        for by in (0.505, 0.365):
            add(g, 'stock_wzN__red', relief(dot(*at(0.0, by), 0.0068 * SC, 9 if s < 0 else 8), DOT, M))

    # piped lines on the risen rim just inside the stock's top and bottom edges, on both sides, following its outline
    Q = K.unloop(K.offset(stock.P, 0.0145))
    for up_, z0, z1, seed in ((True, 0.142, 0.47, 31), (False, 0.140, 0.446, 32)):
        run = []
        for i in range(len(Q)):
            a_, b_, c_ = Q[i - 1], Q[i], Q[(i + 1) % len(Q)]
            ny = -K._norm(c_[0] - a_[0], c_[1] - a_[1])[0]
            if (ny > 0.6 if up_ else ny < -0.6) and z0 <= b_[0] <= z1: run.append(b_)
        run.sort()
        # (each ends in its round blob a clear 10 mm short of the man's piped edge)
        GAP = -0.0155        # (10 mm clear of his edge past the line's end blob)
        cut = next((i for i, q in enumerate(run) if depth_in(man, *q) > GAP), None)
        if cut:
            p0, p1 = run[cut - 1], run[cut]; lo, hi = 0.0, 1.0
            for _ in range(30):
                t = (lo + hi) / 2
                if depth_in(man, p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t) > GAP: hi = t
                else: lo = t
            run = run[:cut] + [(p0[0] + (p1[0] - p0[0]) * lo, p0[1] + (p1[1] - p0[1]) * lo)]
        for s, sec, step in ((-1, BEAD5, 0.0160), (1, SEC4, 0.0300)):
            path, qs = piped(run, step, seed + (s > 0))
            add(g, 'stock_wzN__icing', bead(path, 0.0080, 0.0046, on_flank(stock.x, s), closed=False, ends=True, section=sec, qs=qs))

    candy_mag(g)
    return g


def both(a, b, bevel):
    """the part two closed solids share, its new edges rounded"""
    A, B = K._ob(a), K._ob(b)
    m = A.modifiers.new('i', 'BOOLEAN'); m.operation = 'INTERSECT'; m.solver = 'EXACT'; m.object = B
    bm = K._bake(A); K._drop(A, B)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm = K.merge([bm], bevel=bevel, segs=1, angle=50)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=5e-6)
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); unsliver(bm)
    return bm


SKINS = {KEY: gingerbread}

if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out_dir = argv[0] if argv else '.'
    os.makedirs(out_dir, exist_ok=True)
    for key in argv[1:] or list(SKINS):
        g = SKINS[key]()
        path, lo, hi, tris, n = g.export(out_dir)
        for (node, slot), bm in sorted(g.pieces.items()):
            print('  PIECE %s__%s %d tris' % (node, slot, sum(len(f.verts) - 2 for f in bm.faces)))
        print('BUILT', key, tris, 'tris', n, 'pieces', 'lo', lo, 'hi', hi, '->', path)
