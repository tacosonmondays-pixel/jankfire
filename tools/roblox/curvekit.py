# THE NO-PRIMITIVES KIT (owner, 11 Dec 2026: "Try making a weapon with no primitives"). Nothing here starts from a
# cube or a cylinder. A part is DRAWN: its outline is a curve through points read off a real-gun reference (smooth
# points, and corners with a fillet), then it is pushed out to a width with a rounded edge built as rings of the outline
# offset inwards (no bevel operator, so a long traced outline never self-intersects or clamps to nothing). Round parts
# are LATHED from a drawn half-profile. Details are cut from edge loops: a pocket (a recess with a rounded rim and a floor
# in another colour) is a loop in the cap, offset, sunk and floored. Every piece is a closed solid, shaded smooth with
# weighted normals so the big flat sides stay flat and the rounded edges catch the light.
#
# Frame: the game's weapon frame (metres; x right, y up, z back, the muzzle at -z), as gunkit.py. A drawing is in the
# reference picture's pixels (u right, v down); Ref turns pixels into the frame.
#   import curvekit as K
#   R = K.Ref(k=0.0015, u0=505, z0=-0.105, v0=215, y0=-0.135)
#   K.side(g, 'body_wzA__body', R.pts([(117, 100, 3), (300, 97), ...]), w=0.074, r=0.007, ri=0.015, seg=4, pockets=[...])
#   K.turned(g, 'barrel_wzB__dark', [(z, radius), ...], y=..., sides=16)            (lathed from a half-profile)
#   K.front(g, 'sight_wzN__dark', [(x, y), ...], z0, z1, r=0.0015, seg=1)     (a front-view outline pushed along z)
import bpy, bmesh, math
from mathutils import Vector, Matrix, geometry
from gunkit import P as _P   # the weapon frame -> Blender's (a Gun's pieces are kept in Blender's frame)


# ---------------------------------------------------------------------------------------------------- the drawing
class Ref:
    """pixels of a side-view reference (u right, v down) -> the weapon frame (z back, y up), k metres a pixel; the
       pixel (u0, v0) lands on (z0, y0). The muzzle is on the picture's left"""
    def __init__(self, k, u0, z0, v0, y0):
        self.k, self.u0, self.z0, self.v0, self.y0 = k, u0, z0, v0, y0

    def zy(self, u, v):
        return (self.z0 + (u - self.u0) * self.k, self.y0 + (self.v0 - v) * self.k)

    def pts(self, anchors):
        """[(u, v) smooth | (u, v, r) corner with a fillet of r pixels] -> the same in the frame (r in metres)"""
        out = []
        for a in anchors:
            z, y = self.zy(a[0], a[1])
            out.append((z, y, a[2] * self.k) if len(a) > 2 else (z, y))
        return out


def _norm(x, y):
    l = math.hypot(x, y)
    return (x / l, y / l) if l > 1e-12 else (0.0, 0.0)


# outline density: a build for a tighter triangle budget (the phone kit) raises CURVE_TOL and lowers ARC_STEPS
CURVE_TOL = 0.00035     # Douglas-Peucker tolerance on every outline
ARC_STEPS = 10          # points in a fillet arc before simplifying
CLEAN_CUTS = False      # merge(): dissolve the coplanar splinters the cut booleans leave (the phone builds turn it on)


def curve(anchors, min_r=0.0, tol=None, max_seg=0.03):
    """a closed outline through the anchors: [(a, b) smooth | (a, b, r) corner, r = fillet radius, 0 = sharp]. Smooth
       runs are a tension curve (each point's tangent the mean of its two chords, scaled by the chord), corners keep
       their chord directions and are filleted (convex ones at least min_r). Returns an even, simplified polyline [(a, b)] (no
       repeat of the first point), counter-clockwise"""
    n = len(anchors)
    P = [(a[0], a[1]) for a in anchors]
    corner = [len(a) > 2 for a in anchors]
    sharp = [len(a) > 2 and a[2] == 0 for a in anchors]   # (r 0: a corner hidden inside another part stays sharp)
    rad = [a[2] if len(a) > 2 else 0.0 for a in anchors]
    if _area(P) < 0:  # make it counter-clockwise
        P.reverse(); corner.reverse(); rad.reverse(); sharp.reverse()
    dirs = []
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        d1 = _norm(b[0] - a[0], b[1] - a[1]); d2 = _norm(c[0] - b[0], c[1] - b[1])
        dirs.append(_norm(d1[0] + d2[0], d1[1] + d2[1]))
    dense = []    # (point, is_corner_index or None)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        ch = _norm(b[0] - a[0], b[1] - a[1])
        t0 = ch if corner[i] else dirs[i]
        t1 = ch if corner[(i + 1) % n] else dirs[(i + 1) % n]
        m0 = (t0[0] * L, t0[1] * L); m1 = (t1[0] * L, t1[1] * L)
        steps = max(8, int(L / 0.0015))   # (short spans too: a fillet walks back along these points)
        for s in range(steps):
            t = s / steps
            h00 = 2 * t ** 3 - 3 * t ** 2 + 1; h10 = t ** 3 - 2 * t ** 2 + t
            h01 = -2 * t ** 3 + 3 * t ** 2; h11 = t ** 3 - t ** 2
            dense.append(((h00 * a[0] + h10 * m0[0] + h01 * b[0] + h11 * m1[0],
                           h00 * a[1] + h10 * m0[1] + h01 * b[1] + h11 * m1[1]), i if s == 0 and corner[i] else None))
    # fillet the corners: walk back and forward t = r * tan(turn / 2) along the polyline, put a circular arc in between
    pts = [p for p, _ in dense]
    marks = [m for _, m in dense]
    N = len(pts)
    keep = [True] * N
    arcs = {}
    for j in range(N):
        ci = marks[j]
        if ci is None or sharp[ci]: continue
        a, b, c = pts[j - 1], pts[j], pts[(j + 1) % N]
        d1 = _norm(b[0] - a[0], b[1] - a[1]); d2 = _norm(c[0] - b[0], c[1] - b[1])
        # a convex corner's fillet shrinks as the round's rings step in, so it gets at least min_r; a concave one
        # grows, so it keeps the radius drawn (a sharp mitred corner insets cleanly either way)
        r = max(rad[ci], min_r) if d1[0] * d2[1] - d1[1] * d2[0] > 0 else rad[ci]
        if r <= 0: continue
        turn = math.acos(max(-1.0, min(1.0, d1[0] * d2[0] + d1[1] * d2[1])))
        if turn < 0.05: continue
        t = r * math.tan(turn / 2)
        # back
        acc, jb = 0.0, j
        while acc < t:
            q, p = pts[jb], pts[jb - 1]
            acc += math.hypot(q[0] - p[0], q[1] - p[1]); jb -= 1
            if j - jb > N // 3: break
        acc, jf = 0.0, j
        while acc < t:
            q, p = pts[jf % N], pts[(jf + 1) % N]
            acc += math.hypot(q[0] - p[0], q[1] - p[1]); jf += 1
            if jf - j > N // 3: break
        A, B, C = pts[jb % N], pts[j], pts[jf % N]
        for k in range(jb + 1, jf): keep[k % N] = False
        arcs[jb % N] = _arc(A, d1, C, ARC_STEPS)
    out = []
    for j in range(N):
        if keep[j]: out.append(pts[j])
        if j in arcs: out.extend(arcs[j])
    out = _simplify(out, CURVE_TOL if tol is None else tol, max_seg)
    return out


def _arc(A, d, C, steps=10):
    """the circular arc from A (leaving along d) to C: the circle through both, tangent to d at A (a true fillet:
       its radius never under the one asked, so an inset of that radius never folds)"""
    ac = (C[0] - A[0], C[1] - A[1])
    side = 1.0 if d[0] * ac[1] - d[1] * ac[0] > 0 else -1.0
    nrm = (-d[1] * side, d[0] * side)
    dot = ac[0] * nrm[0] + ac[1] * nrm[1]
    if dot < 1e-9: return []
    rho = (ac[0] ** 2 + ac[1] ** 2) / (2 * dot)
    O = (A[0] + nrm[0] * rho, A[1] + nrm[1] * rho)
    a0 = math.atan2(A[1] - O[1], A[0] - O[0]); a1 = math.atan2(C[1] - O[1], C[0] - O[0])
    da = a1 - a0
    while da > math.pi: da -= 2 * math.pi
    while da < -math.pi: da += 2 * math.pi
    return [(O[0] + rho * math.cos(a0 + da * i / steps), O[1] + rho * math.sin(a0 + da * i / steps)) for i in range(1, steps)]


def _area(P):
    return 0.5 * sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P)))


def _simplify(P, tol, max_seg):
    """Douglas-Peucker on a closed polyline, then long runs split so no edge is longer than max_seg"""
    n = len(P)
    if n < 8: return P
    # split at the two points farthest apart
    i0 = 0
    i1 = max(range(n), key=lambda i: (P[i][0] - P[0][0]) ** 2 + (P[i][1] - P[0][1]) ** 2)
    def dp(seq):
        if len(seq) < 3: return seq
        a, b = seq[0], seq[-1]
        ab = (b[0] - a[0], b[1] - a[1]); L = math.hypot(*ab) or 1e-12
        best, bi = -1, 0
        for i in range(1, len(seq) - 1):
            p = seq[i]
            d = abs(ab[0] * (p[1] - a[1]) - ab[1] * (p[0] - a[0])) / L
            if d > best: best, bi = d, i
        if best > tol:
            return dp(seq[:bi + 1])[:-1] + dp(seq[bi:])
        return [a, b]
    s1 = dp(P[i0:i1 + 1]); s2 = dp(P[i1:] + [P[0]])
    out = s1[:-1] + s2[:-1]
    res = []
    for i in range(len(out)):
        a, b = out[i], out[(i + 1) % len(out)]
        res.append(a)
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        k = int(L / max_seg)
        for s in range(1, k + 1):
            t = s / (k + 1)
            res.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return res


def offset(P, d):
    """the closed CCW polyline moved d inwards (d < 0 = outwards), each point along its mitred normal"""
    n = len(P)
    out = []
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        e1 = _norm(b[0] - a[0], b[1] - a[1]); e2 = _norm(c[0] - b[0], c[1] - b[1])
        n1 = (-e1[1], e1[0]); n2 = (-e2[1], e2[0])   # left normals = inwards for CCW
        m = _norm(n1[0] + n2[0], n1[1] + n2[1])
        cs = max(0.35, m[0] * n1[0] + m[1] * n1[1])
        out.append((b[0] + m[0] * d / cs, b[1] + m[1] * d / cs))
    return out


def simple(P):
    """True when the closed polyline does not cross itself"""
    n = len(P)
    segs = [(P[i], P[(i + 1) % n]) for i in range(n)]
    def cross(p, q, r): return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    for i in range(n):
        a, b = segs[i]
        for j in range(i + 2, n):
            if i == 0 and j == n - 1: continue
            c, d = segs[j]
            if max(a[0], b[0]) < min(c[0], d[0]) or max(c[0], d[0]) < min(a[0], b[0]): continue
            if max(a[1], b[1]) < min(c[1], d[1]) or max(c[1], d[1]) < min(a[1], b[1]): continue
            if cross(a, b, c) * cross(a, b, d) < 0 and cross(c, d, a) * cross(c, d, b) < 0:
                simple.at = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (c[0] + d[0]) / 2, (c[1] + d[1]) / 2)
                return False
    return True


def unloop(Q, span=14):
    """an inset outline with a small fold (a few points that crossed back over each other at a tight turn): the folded
       points all moved onto the crossing, so the outline keeps its point count (the rings must match) and is simple"""
    n = len(Q)
    Q = list(Q)
    def cross(p, q, r): return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    for i in range(n):
        a, b = Q[i], Q[(i + 1) % n]
        for k in range(2, span):
            j = (i + k) % n
            c, d = Q[j], Q[(j + 1) % n]
            d1, d2 = cross(a, b, c), cross(a, b, d)
            d3, d4 = cross(c, d, a), cross(c, d, b)
            if d1 * d2 < 0 and d3 * d4 < 0:
                t = d3 / (d3 - d4)
                X = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                for m in range(1, k + 1): Q[(i + m) % n] = X
                break
    return Q


# ---------------------------------------------------------------------------------------------------- the solids
def _plane(axes):
    """axes: 'zy' (a side outline pushed along x) or 'xy' (a front outline pushed along z) -> (a, b, n) -> (x, y, z)"""
    if axes == 'zy': return lambda a, b, n: _P(n, b, a)
    if axes == 'xy': return lambda a, b, n: _P(a, b, n)
    if axes == 'zx': return lambda a, b, n: _P(b, n, a)
    raise ValueError(axes)


def solid(anchors, axes, n0, n1, r=0.004, seg=3, pockets=(), min_fillet=None, half=None, taper=None, ri=None):
    """a drawn outline (anchors in the plane `axes`) pushed from n0 to n1 along the third axis, every edge round the
       two caps rounded with radius r in seg steps (seg 1 = one chamfer). pockets: [dict(anchors=..., depth=,
       rim=, side=+1|-1|0 (both), piece=<the floor's piece>)] cut into the caps; their floors come back separately.
       taper(b) -> how much narrower (each side, metres) the part is at height b (a rounded top).
       ri: how far in from the outline the round reaches (default r). ri > r is an oval round: the side crowns
       (rolls over across ri while losing only r of width), so a pushed-out outline stops reading as a flat slab.
       returns (bm of the solid, [(bm of a pocket floor, its pocket)])"""
    place = _plane(axes)
    ri = r if ri is None else ri
    fil = (max(r, ri) * 1.2 + 0.0005) if min_fillet is None else min_fillet
    P = curve(anchors, min_r=fil)
    nm = (n0 + n1) / 2; hw = (n1 - n0) / 2
    if r > hw * 0.95: r = hw * 0.95
    rings = []
    for j in range(seg + 1):
        th = (math.pi / 2) * j / seg
        d = ri * (1 - math.cos(th))
        Q = unloop(offset(P, d)) if d > 0 else list(P)
        if not simple(Q):
            raise SystemExit('curvekit: the outline crosses itself at an inset of %.4f (r %.4f) near %s: fillet the '
                             'tight corner or lower r / ri' % (d, r, tuple(round(c, 4) for c in simple.at)))
        rings.append((Q, hw - r + r * math.sin(th)))
    bm = bmesh.new()

    def tw(b):
        return taper(b) if taper else 0.0

    def ring_verts(Q, h, s):
        return [bm.verts.new(place(a, b, nm + s * max(0.0005, h - tw(b)))) for a, b in Q]

    sides = {}
    for s in (1, -1):
        sides[s] = [ring_verts(Q, h, s) for Q, h in rings]
    # the wall: ring 0 left to ring 0 right
    L0, R0 = sides[-1][0], sides[1][0]
    m = len(L0)
    for i in range(m):
        bm.faces.new((L0[i], L0[(i + 1) % m], R0[(i + 1) % m], R0[i]))
    for s in (1, -1):
        for j in range(seg):
            A, B = sides[s][j], sides[s][j + 1]
            for i in range(m):
                bm.faces.new((A[i], A[(i + 1) % m], B[(i + 1) % m], B[i]))
    floors = []
    # the caps, with the pockets' rims as holes
    for s in (1, -1):
        cap = sides[s][-1]
        Qcap, hcap = rings[-1]
        loops = [[Vector((a, b, 0)) for a, b in Qcap]]
        caploops = [cap]
        for pi, pk in enumerate(pockets):
            if pk.get('side', 0) not in (0, s): continue
            rr = pk.get('rim', 0.0012); D = pk.get('depth', 0.0025); ps = pk.get('seg', 2)
            H = curve(pk['anchors'], min_r=pk.get('fillet', 0.0015))
            prev = None
            first = None
            for j in range(ps + 1):
                ph = (math.pi / 2) * j / ps
                o = rr - rr * math.sin(ph); dep = rr - rr * math.cos(ph)
                Hj = offset(H, -o) if o > 0 else list(H)
                vs = [bm.verts.new(place(a, b, nm + s * (hcap - tw(b) - dep))) for a, b in Hj]
                if prev is None: first = vs; loops.append([Vector((a, b, 0)) for a, b in Hj])
                else:
                    k = len(vs)
                    for i in range(k): bm.faces.new((prev[i], prev[(i + 1) % k], vs[(i + 1) % k], vs[i]))
                prev = vs
            vs = [bm.verts.new(place(a, b, nm + s * (hcap - tw(b) - D))) for a, b in H]
            k = len(vs)
            for i in range(k): bm.faces.new((prev[i], prev[(i + 1) % k], vs[(i + 1) % k], vs[i]))
            fl = bm.faces.new(vs)
            fl.material_index = 1 + pi     # (tagged: the floor goes to its own piece)
            caploops.append(first)
        allv = [v for lp in caploops for v in lp]
        for tri in geometry.tessellate_polygon(loops):
            try: bm.faces.new([allv[t] for t in tri])
            except ValueError: pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _shade(bm)
    # split the floors off (each pocket's floor face, its normal already right): the coloured floor in its own
    # piece closes the recess exactly, so the solid's own floor face goes (no two faces in one plane)
    tagged = [f for f in bm.faces if f.material_index >= 1]
    for f in tagged:
        fb = bmesh.new()
        vs = [fb.verts.new(v.co) for v in f.verts]
        ff = fb.faces.new(vs); ff.smooth = False
        floors.append((fb, pockets[f.material_index - 1]))
    bmesh.ops.delete(bm, geom=tagged, context='FACES_ONLY')
    return bm, floors


def lathe(profile, y=0.0, x=0.0, sides=16, start=0.0, axis='z', z=0.0, closed=False):
    """a solid of revolution: profile [(along, radius)] from the axis round to the axis (a radius of 0 is a pole), or a
       closed loop (closed=True: a ring, a tyre, a peep sight). axis 'z' turns about the z line through (x, y) (a
       barrel); axis 'x' about the x line through (y, z) (a drum, a screw head, a dart). returns a bm"""
    bm = bmesh.new()
    loops = []

    def pt(al, rad, i):
        a = start + 2 * math.pi * i / sides
        if axis == 'x': return _P(al, y + rad * math.cos(a), z + rad * math.sin(a))
        return _P(x + rad * math.cos(a), y + rad * math.sin(a), al)
    for al, rad in profile:
        loops.append([bm.verts.new(pt(al, 0, 0))] if rad <= 1e-9 else [bm.verts.new(pt(al, rad, i)) for i in range(sides)])
    pairs = list(zip(loops, loops[1:])) + ([(loops[-1], loops[0])] if closed else [])
    for A, B in pairs:
        if len(A) == 1 and len(B) == 1: continue
        if len(A) == 1:
            for i in range(sides): bm.faces.new((A[0], B[i], B[(i + 1) % sides]))
        elif len(B) == 1:
            for i in range(sides): bm.faces.new((A[i], A[(i + 1) % sides], B[0]))
        else:
            for i in range(sides): bm.faces.new((A[i], A[(i + 1) % sides], B[(i + 1) % sides], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _shade(bm)
    return bm


def circle(cz, cy, r, n=12):
    """a round outline (smooth anchors) for slab(): a hole cutter, a screw head, a disc"""
    return [(cz + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def _shade(bm, sharp_deg=40.0):
    """smooth everywhere; edges sharper than sharp_deg stay hard (a one-step chamfer, a lathed step)"""
    bm.normal_update()
    lim = math.radians(sharp_deg)
    for f in bm.faces: f.smooth = True
    for e in bm.edges:
        fs = e.link_faces
        e.smooth = not (len(fs) == 2 and fs[0].normal.angle(fs[1].normal, 0) > lim)


# ---------------------------------------------------------------------------------------------------- one solid
# (owner, 11 Dec: "Can you merge parts to make a solid gun?") Parts of one colour drawn as plain slabs, joined by an exact
# boolean union into ONE closed body, then rounded by ONE bevel over the whole: the outer edges and the creases where
# parts meet get the same round (a fillet in the inside corners), so nothing reads as a box set on a box. Recesses are
# cut after the round with a small bevel of their own (a recess cut first would clamp every round to its depth).
def slab(anchors, axes='zy', n0=-0.01, n1=0.01, min_fillet=0.0):
    """a drawn outline pushed straight from n0 to n1 with sharp edges (for merge(): the round comes after the union)"""
    place = _plane(axes)
    P = curve(anchors, min_r=min_fillet)
    bm = bmesh.new()
    A = [bm.verts.new(place(a, b, n0)) for a, b in P]
    B = [bm.verts.new(place(a, b, n1)) for a, b in P]
    m = len(P)
    for i in range(m): bm.faces.new((A[i], A[(i + 1) % m], B[(i + 1) % m], B[i]))
    bm.faces.new(A); bm.faces.new(list(reversed(B)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def turned_solid(profile, y=0.0, x=0.0, sides=24, start=0.0, axis='z', z=0.0, closed=False):
    """lathe() as a bm for merge() (a barrel, a ring's tube, a knob)"""
    return lathe(profile, y=y, x=x, sides=sides, start=start, axis=axis, z=z, closed=closed)


def _ob(bm):
    me = bpy.data.meshes.new('m'); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('m', me); bpy.context.scene.collection.objects.link(ob)
    return ob


def _bake(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bm = bmesh.new(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    return bm


def _drop(*obs):
    for o in obs:
        d = o.data; bpy.data.objects.remove(o, do_unlink=True)
        if d.users == 0: bpy.data.meshes.remove(d)


def merge(parts, cuts=(), bevel=0.006, segs=3, angle=30, cut_bevel=0.0015, clamp=True, through=(), cut_segs=2):
    """closed bms of one colour -> ONE closed body (a bm): exact union, `through` (holes right through: rounded with the
       body) taken away, one bevel over all of it (edges turning more than `angle` degrees: the outline's own gentle
       curve stays as drawn), then `cuts` (closed bms, let them overshoot the surface) taken away with a small bevel of
       their own"""
    obs = [_ob(b) for b in parts]
    main = obs[0]
    for o in obs[1:]:
        m = main.modifiers.new('u', 'BOOLEAN'); m.operation = 'UNION'; m.solver = 'EXACT'; m.object = o
    ths = [_ob(b) for b in through]
    for o in ths:
        m = main.modifiers.new('h', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.object = o
    bm = _bake(main); _drop(*obs, *ths)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.5), verts=bm.verts, edges=bm.edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def rounded(bm, width, sg, ang):
        ob = _ob(bm)
        bv = ob.modifiers.new('b', 'BEVEL'); bv.width = width; bv.segments = sg; bv.limit_method = 'ANGLE'
        bv.angle_limit = math.radians(ang); bv.profile = 0.5; bv.miter_outer = 'MITER_ARC'; bv.use_clamp_overlap = clamp
        out = _bake(ob); _drop(ob)
        return out
    if bevel > 0: bm = rounded(bm, bevel, segs, angle)
    if cuts:
        ob = _ob(bm); cos = [_ob(c) for c in cuts]
        for c in cos:
            m = ob.modifiers.new('c', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.object = c
        bm = _bake(ob); _drop(ob, *cos)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        if CLEAN_CUTS: bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.5), verts=bm.verts, edges=bm.edges)
        if cut_bevel > 0: bm = rounded(bm, cut_bevel, cut_segs, 60)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _shade(bm)
    return bm


# ---------------------------------------------------------------------------------------------------- into a Gun
def add(g, piece, bm):
    """fold a finished bm into the gun's piece, keeping its smooth / sharp flags"""
    me = bpy.data.meshes.new('tmp')
    bm.to_mesh(me); bm.free()
    g._bm(piece).from_mesh(me)
    bpy.data.meshes.remove(me)


def side(g, piece, anchors, w, x=0.0, r=0.004, seg=3, pockets=(), floor_piece=None, min_fillet=None, taper=None,
         ri=None):
    """a side-view part: the drawn outline (frame z, y) pushed out to the full width w about x; pockets cut into the
       side caps, their floors into floor_piece (or the piece itself)"""
    bm, floors = solid(anchors, 'zy', x - w / 2, x + w / 2, r=r, seg=seg, pockets=pockets, min_fillet=min_fillet,
                       taper=taper, ri=ri)
    add(g, piece, bm)
    for fb, pk in floors:
        add(g, pk.get('piece') or floor_piece or piece, fb)


def front(g, piece, anchors, z0, z1, r=0.0015, seg=1, min_fillet=None):
    """a front-view part: the drawn outline (frame x, y) pushed along z from z0 to z1 (sights, rails, ears)"""
    bm, _ = solid(anchors, 'xy', z0, z1, r=r, seg=seg, min_fillet=min_fillet)
    add(g, piece, bm)


def turned(g, piece, profile, y=0.0, x=0.0, sides=16):
    add(g, piece, lathe(profile, y=y, x=x, sides=sides))


# ---------------------------------------------------------------------------------------------------- the look
from gunkit import Gun as _Gun


class SolidGun(_Gun):
    """a Gun whose slots say what they're made of (slot kind): 'm' dark metal / 's' bright metal (Metallic 1, the paint
       code becomes Roblox Metal), 'p' polymer (SmoothPlastic), 'r' rubber (rough; Roblox Plastic once weapon_paint's
       web_code maps a rough plastic to 'r', until then SmoothPlastic). Weighted normals on every piece"""
    ROUGH = {'m': 0.38, 's': 0.26, 'p': 0.38, 'r': 0.9}     # (polymer semi-gloss: critics, 11 Dec)

    def __init__(self, name):
        super().__init__(name)
        self.origins = {}     # moving node -> its pivot (weapon frame), as gun_batch_a.Batch: the glb keeps them
        self.hat = None       # ((x, y, z), size): the hat seat, as Batch
        self.rough = {}       # slot -> roughness, where a slot wants other than its kind's (a satin metal, say)

    def export(self, out_dir):
        """Gun.export plus Batch's pivots and hat seat (the moving nodes' meshes sit about their own origins)"""
        import json, os
        from mathutils import Matrix
        if self.hat: self.spots['hat'] = tuple(round(v, 4) for v in self.hat[0])
        bpy.ops.wm.read_factory_settings(use_empty=True)
        objs = self.to_scene()
        for o in objs:
            base = o.name.split('.')[0].split('_wz')[0]
            if base in self.origins:
                at = _P(*self.origins[base])
                o.data.transform(Matrix.Translation(-at)); o.matrix_world = Matrix.Translation(at)
        root = bpy.data.objects.new(self.name, None)
        bpy.context.scene.collection.objects.link(root)
        lo, hi = self.bounds()
        meta = {'kind': 'weapon', 'id': self.name[2:], 'set': 'kit', 'lo': lo, 'hi': hi, 'spots': self.spots}
        if self.origins: meta['pivots'] = {k: [round(v, 5) for v in at] for k, at in self.origins.items()}
        if self.hat:
            meta['hatAt'] = [[round(v, 4) for v in self.hat[0]], self.hat[1]]; meta['hat_size'] = self.hat[1]
        root['jf'] = json.dumps(meta)
        for o in objs: o.parent = root
        path = os.path.join(out_dir, self.name + '.glb')
        bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=False, export_apply=True,
                                  export_animations=False, export_yup=True, export_extras=True,
                                  export_vertex_color='NONE')
        return path, lo, hi, self.tris(), len(self.pieces)

    def to_scene(self, *a, **kw):
        objs = super().to_scene(*a, **kw)
        done = set()
        for (node, slot), o in zip(list(self.pieces.keys()), objs):
            kind = self.slots[slot]['kind']
            if not o.data.materials or kind not in self.ROUGH: continue
            m = o.data.materials[0]
            if m.name in done: continue
            done.add(m.name)
            b = m.node_tree.nodes['Principled BSDF']
            b.inputs['Metallic'].default_value = 1.0 if kind in 'ms' else 0.0
            b.inputs['Roughness'].default_value = self.rough.get(slot, self.ROUGH[kind])
        weighted(objs)
        return objs


def weighted(objs):
    """Weighted Normal on every object (big flat faces stay flat, rounded edges shade into them); export applies it"""
    for o in objs:
        if o.type != 'MESH': continue
        m = o.modifiers.new('wn', 'WEIGHTED_NORMAL')
        m.mode = 'FACE_AREA'; m.weight = 50; m.keep_sharp = True
