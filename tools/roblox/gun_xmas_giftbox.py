# GIFT BOX (sniper@sniper_giftbox, LEGENDARY): the Christmas skin on the AWM base gun (17 Dec 2026, guns-remodel).
# The idea in half a second: the rifle is a stack of wrapped presents. Satin deep red paper, flat colour, crisp edges
# with a slight round. The BUTT is a chunky present box with a raised LID (its lip steps out all round and casts a
# shadow, just above the thumbhole) and deep folded paper flaps on its end; the FORE-END is a second long box with its
# own lid step and folded nose; the action is a box under a paper lid; the MUZZLE BRAKE is a small wrapped box. Wide,
# raised satin gold ribbons (flat colour, real thickness, rounded edges) tie them: the butt's wide band runs round the
# whole box behind the thumbhole (over the lid's step), and a narrower second band runs along the box's top from the
# comb's front into the knot, so both run into the bow, their crossing hidden under the knot on the box's top; two
# short forked tails drape down the wide band's two arms. The bow (four even, puffy loops pinched into a fat wrapped
# knot) sits on the butt box's top rear, breaking the silhouette; in first person it stays low in the bottom-right
# corner, away from the eyepiece. Its loops' insides are the one soft neon. Forward: one wide band ties the fore-end
# box and the barrel near the nose, one rings the muzzle box between its ports and one the scope tube, each with its
# cut end lapped over itself; the magazine is tied with one band; the scope's end caps are gold. No band crosses
# another on any side face; every band runs one way round all its faces. The barrel is satin dark metal.
# What the game needs is the base's (gun_awm.awm): every node (body, barrel, bolt, mag, stock, guard, scope, lens), the
# moving pivots (bolt, mag), every base slot (metal, olive = the paper now, dark, tan, glass, rubber, void). The scope's
# view is clear (nothing in the aimed view); the bolt's lift and pull and the magazine's drop stay clear; the grip and
# the fore-end keep the base's thickness where the hands are. There is no optic mount for the sniper.
#   build:   blender -b --factory-startup -P tools/roblox/gun_xmas_giftbox.py -- <out_dir>
#   renders: blender -b --factory-startup -P tools/roblox/gun_xmas_mix.py -- render <glb_dir> <out_dir> sniper@sniper_giftbox
# Knobs for trials (env, JSON): GB_BOW, GB_LEAN, GB_YAW, GB_KNOT, GB_TAILS, GB_ZW, GB_PAINT; the defaults are the build.
import bpy, bmesh, sys, os, math, bisect, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from mathutils import Vector, Matrix
import curvekit as K
from curvekit import slab, add
from gunkit import P as _P
from gun_m4test import C, hs, lathe, slot8       # (importing it sets the phone knobs)
from gun_solid import rect
import gun_awm

KEY = 'sniper@sniper_giftbox'
RF, RR = -0.30, 0.06            # the action's front and back (gun_awm)
ZN = -0.876                     # the fore-end's nose (squared: a box end)
HW = 0.056                      # the bed's half width (gun_awm's taper() reads the height, so its bed never narrows)
BW = 0.038                      # the butt's half width (the cheek merged into it: one box)
ZE = 0.592                      # the butt's square end (where the base's pad face was, less the folds and ribbon)
YC = 0.097                      # the comb's top (the base's cheek piece height)
LW, LB = 0.0615, -0.022         # the lid's half width and its lower edge (its rim steps out over the bed)
RW, RT, RB = 0.046, 0.066, -0.024
BY, SY = 0.02, 0.1235           # the bore, the scope's eye line
BR = 0.046                      # the barrel's radius (ahead of the action)
MZ = -1.48                      # the muzzle
TR = 0.036                      # the scope tube's radius
T_R = 0.0055                    # the ribbon's thickness (a raised satin band)
FL = 0.0012                     # one paper fold's thickness (the nose, the muzzle box)
FLB = 0.003                     # the butt end's folds (thick: they cast a shadow)
LO, YL = 0.012, 0.042           # the butt box's lid: its lip's overhang and underside (just above the thumbhole)
YT = YC + 0.003                 # the lid's top
Z0, ZLE = 0.25, ZE + 0.010      # the lid's front (behind the bolt handle's whole cycle) and its end (over the folds)
LOF, YLF = 0.008, -0.018        # the fore-end box's lid: its lip's overhang and underside (above the hands' panels)


def V(x, y, z): return Vector((x, y, z))


def smooth(a, b, t):
    t = max(0.0, min(1.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def arc(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)))
            for k in range(n + 1)]


def rbox(x0, x1, y0, y1, r, n=3):
    """a rounded rectangle, counter-clockwise (x, y)"""
    return (arc(x1 - r, y0 + r, r, 270, 360, n) + arc(x1 - r, y1 - r, r, 0, 90, n) +
            arc(x0 + r, y1 - r, r, 90, 180, n) + arc(x0 + r, y0 + r, r, 180, 270, n))


# ------------------------------------------------------------------------------------------------ ribbons
class Path:
    """a polyline (weapon frame) with a surface normal at each point, read by arc length s in [0, 1]:
       at(s) -> (point, across, normal); across = normal x tangent (the ribbon's width direction)"""
    def __init__(self, pts, nrm, closed=False):
        if closed: pts = pts + [pts[0]]; nrm = nrm + [nrm[0]]
        self.p, self.n = pts, [n.normalized() for n in nrm]
        self.L = [0.0]
        for a, b in zip(pts, pts[1:]): self.L.append(self.L[-1] + (b - a).length)
        self.T = []
        for i in range(len(pts)):
            a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
            if closed and i == 0: a = pts[-2]
            if closed and i == len(pts) - 1: b = pts[1]
            self.T.append((b - a).normalized())

    def at(self, s):
        d = max(0.0, min(1.0, s)) * self.L[-1]
        i = max(1, min(len(self.L) - 1, bisect.bisect_left(self.L, d)))
        a, b = self.L[i - 1], self.L[i]
        t = 0.0 if b - a < 1e-12 else (d - a) / (b - a)
        p = self.p[i - 1].lerp(self.p[i], t)
        n = self.n[i - 1].lerp(self.n[i], t).normalized()
        tg = self.T[i - 1].lerp(self.T[i], t).normalized()
        n = (n - tg * n.dot(tg)).normalized()
        return p, n.cross(tg).normalized(), n


def ribbon(path, ns, W, T, nw=3, closed=False, notch=0.0, cup=0.0, sink=0.0, glow=None, glow_rng=(0.0, 1.0),
           wof=None, rnd=0.45):
    """a satin ribbon along path (Path), ns rings: width W (a number or W(s)), thickness T, nw steps across; its
       inner face (the -normal side) sits `sink` inside the surface. notch: a V cut into the far end (metres deep).
       cup: the edges curl toward +normal by this much (negative: a crowned top). rnd: how far the edges bulge (a soft
       rounded edge). glow: a bm that takes the inner face (h < 0) between glow_rng. Returns the bm"""
    Wf = W if callable(W) else (lambda s: W)
    bm = bmesh.new()
    rings = []
    m = 2 * (nw + 1) + 2
    if ns is None:
        S = [l / path.L[-1] for l in path.L]
        if closed: S = S[:-1]
        nr = len(S)
    else:
        nr = ns if closed else ns + 1
        S = [i / ns for i in range(nr)]
    for i in range(nr):
        s0 = S[i]
        w = Wf(s0)
        sec = [(-w / 2 + w * j / nw, T / 2) for j in range(nw + 1)] + [(w / 2 + T * rnd, 0.0)] + \
              [(w / 2 - w * j / nw, -T / 2) for j in range(nw + 1)] + [(-w / 2 - T * rnd, 0.0)]
        ring = []
        for (u, h) in sec:
            s = s0
            if notch > 0 and not closed:
                k = 1.0 - min(1.0, abs(u) / (w / 2))
                s = s0 * (1.0 - notch / max(path.L[-1], 1e-6) * k)
            p, A, N = path.at(s)
            off = wof(s) if wof else 0.0
            c = cup * (min(1.0, abs(u) / (w / 2))) ** 2
            ring.append(p + A * (u + off) + N * (h + T / 2 - sink + c))
        rings.append(ring)
    V_ = [[bm.verts.new(_P(*q)) for q in r] for r in rings]
    pairs = list(zip(range(nr), range(1, nr))) + ([(nr - 1, 0)] if closed else [])
    inner = set(range(nw + 2, 2 * nw + 2))      # (faces from these section edges: the inner face)
    tagged = []
    for a, b in pairs:
        sm = (S[a] + (S[b] if b else 1.0)) / 2
        for k in range(m):
            f = bm.faces.new((V_[a][k], V_[a][(k + 1) % m], V_[b][(k + 1) % m], V_[b][k]))
            if k in inner and glow_rng[0] <= sm <= glow_rng[1]: tagged.append(f)
    if not closed:
        for r, flip in ((V_[0], True), (V_[-1], False)):
            top = r[:nw + 1]; bot = [r[2 * nw + 2 - j] for j in range(nw + 1)]
            fs = [(top[j], top[j + 1], bot[j + 1], bot[j]) for j in range(nw)]
            fs += [(top[nw], r[nw + 1], bot[nw]), (bot[0], r[m - 1], top[0])]
            for f in fs: bm.faces.new(tuple(reversed(f)) if flip else f)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if glow is not None and tagged:   # (the inner face moved to the glow piece, its winding kept: the two shells close)
        for f in tagged:
            vs = [glow.verts.new(v.co) for v in f.verts]
            glow.faces.new(vs)
        bmesh.ops.delete(bm, geom=tagged, context='FACES_ONLY')
        bmesh.ops.remove_doubles(glow, verts=glow.verts, dist=1e-7)
        K._shade(glow, 50.0)
    K._shade(bm, 50.0)
    return bm


def section_path(P2, z, d=0.0):
    """a closed band path round a cross-section (P2: a closed outline in x, y) at z, d outside it, with the outline's
       outward normals"""
    if K._area(P2) < 0: P2 = list(reversed(P2))
    Q = K.offset(P2, -d) if d else list(P2)
    n = len(Q)
    nr = []
    for i in range(n):
        a, b, c = Q[i - 1], Q[i], Q[(i + 1) % n]
        e1 = V(b[1] - a[1], -(b[0] - a[0]), 0).normalized(); e2 = V(c[1] - b[1], -(c[0] - b[0]), 0).normalized()
        nr.append((e1 + e2).normalized())
    return Path([V(x, y, z) for x, y in Q], nr, closed=True)


def zy_path(zy, x=0.0):
    """an open path along the outside of the stock's side outline (zy: points (z, y) in order, the solid on the right
       of the travel when seen from the left: along the top going back, down the end, forward along the bottom)"""
    pts = [V(x, y, z) for z, y in zy]
    nrm = []
    for i in range(len(pts)):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        tz, ty = b.z - a.z, b.y - a.y
        nrm.append(V(0, tz, -ty).normalized())
    return Path(pts, nrm)


def corner(z0, y0, r, a0, a1, n=4):
    """(z, y) points round a stock corner (centre z0, y0)"""
    return [(z, y) for z, y in arc(z0, y0, r, a0, a1, n)]


# ------------------------------------------------------------------------------------------------ the bow
def frame(lean):
    """the bow's frame on the comb: forward, side (right, tilted up by the lean) and out (up, leaning left)"""
    l = math.radians(lean)
    return V(0, 0, -1), V(math.cos(l), math.sin(l), 0), V(-math.sin(l), math.cos(l), 0)


def loop(Kp, fr, theta, L, H, phi, beta, W, T, ns=24, nw=2, glow_bm=None, low=0.35, rnd=0.45):
    """one sculpted ribbon loop: from the knot Kp out along theta (degrees in the bow's base plane: 0 forward, 90 to
       the side) rising phi out of it, its plane rolled beta (0: in the base plane's normal plane, 90: standing up);
       pinched at the knot, full at the fold; its inside glows (away from the knot)"""
    F, S, U = fr
    th, ph, be = math.radians(theta), math.radians(phi), math.radians(beta)
    d = F * math.cos(th) + S * math.sin(th)
    a = d * math.cos(ph) + U * math.sin(ph)
    c0 = -F * math.sin(th) + S * math.cos(th)
    if c0.dot(S) < 0: c0 = -c0               # (rolls measured from the same side: mirrored pairs)
    npp = (U - a * a.dot(U)).normalized()
    b = c0 * math.cos(be) + npp * math.sin(be)
    wdir = a.cross(b).normalized()
    pts, nrm = [], []
    for k in range(ns):
        t = 2 * math.pi * k / ns
        x = L * (1 - math.cos(t)) / 2
        y = H * math.sin(t) * ((1 - math.cos(t)) / 2) ** 0.55
        if y < 0: y *= low
        pts.append(Kp + a * x + b * y)
    cen = Kp + a * (L * 0.62)
    for k in range(ns):
        tg = (pts[(k + 1) % ns] - pts[k - 1]).normalized()
        n = wdir.cross(tg).normalized()
        if n.dot(pts[k] - cen) < 0: n = -n
        nrm.append(n)
    Wf = lambda s: W * (0.40 + 0.60 * smooth(0.0, 0.30, min(s, 1 - s) * 2))
    return ribbon(Path(pts, nrm, closed=True), ns, Wf, T, nw=nw, closed=True, cup=0.0018, glow=glow_bm,
                  glow_rng=(0.2, 0.8), rnd=rnd)


def knot(Kc, fr, a_s, a_u, W, T, n=16):
    """the knot: a short ribbon wrapped round the gathered loops (a ring across the bow's long axis), cinched: its
       edges flare, its middle is narrower"""
    F, S, U = fr
    pts, nrm = [], []
    for k in range(n):
        t = 2 * math.pi * k / n
        pts.append(Kc + S * (a_s * math.cos(t)) + U * (a_u * math.sin(t)))
        nrm.append((S * (math.cos(t) / a_s) + U * (math.sin(t) / a_u)).normalized())
    return ribbon(Path(pts, nrm, closed=True), n, lambda s: W, T, nw=2, closed=True, cup=0.0026, rnd=0.7)


# ------------------------------------------------------------------------------------------------ the paper
def paper_stock(bevel=0.0036):
    """gun_awm's stock in paper: the same fore-end, channel, panels (the left hand's fingers sit in them) and thumbhole;
       the nose squared; the cheek merged into the butt (one box, its top at the cheek's height), the end squared"""
    bed = slab(C([(ZN, -0.004, 0.006), (RF - 0.014, 0.0), (RF + 0.006, -0.012, 0.006), (0.07, -0.012, 0.008),
                  (0.07, -0.1, 0.016), (-0.25, -0.104, 0.014), (ZN + 0.002, -0.093, 0.008)]), 'zy', -HW, HW)
    tol = K.CURVE_TOL; K.CURVE_TOL = 0.0007
    rear = slab(C([(0.04, -0.012), (0.115, -0.012), (0.165, 0.048, 0, 's'), (0.235, 0.086, 0.02), (0.262, YC, 0.012),
                   (ZE, YC, 0.005), (ZE, -0.2, 0.006), (0.5, -0.212, 0.02), (0.2, -0.2, 0.016), (0.112, -0.214, 0.012),
                   (0.1, -0.174, 0, 's'), (0.081, -0.147, 0, 's'), (0.098, -0.122, 0, 's'), (0.083, -0.1, 0.008),
                   (0.04, -0.1)]), 'zy', -BW, BW)
    hole = slab(C([(0.19, -0.03, 0.007), (0.205, -0.09, 0, 's'), (0.222, -0.152, 0.02), (0.355, -0.152, 0.02),
                   (0.405, -0.118, 0, 's'), (0.42, -0.06, 0, 's'), (0.405, -0.005, 0, 's'), (0.355, 0.03, 0.02)]),
                'zy', -0.05, 0.05)
    K.CURVE_TOL = tol
    channel = lathe([(-0.9, 0), (-0.9, 0.05), (RF + 0.008, 0.05), (RF + 0.008, 0)], y=BY, sides=32)
    relief = slab(C(rect(0.05, 0.095, -0.022, 0.03, 0.006)), 'zy', 0.03, 0.08)          # (for the bolt handle)
    fpan = [slab(slot8(-0.77, -0.35, -0.084, -0.022, 0.011), 'zy', *sorted((s * 0.0485, s * 0.1))) for s in (1, -1)]
    return hs([bed, rear], cuts=[channel, relief] + fpan, through=[hole], bevel=bevel, segs=2, cb=0.0015)


def hole_top(z):
    """the thumbhole's ceiling at z (its top edge runs straight from (0.19, -0.03) up to (0.355, 0.03))"""
    return -0.03 + (z - 0.19) / 0.165 * 0.06


def paper_lid():
    """the action as a box with a paper LID: a squarer box than the base's round-topped action, its rim stepping out
       past the bed all round (5.5 mm at the sides, over the fore-end in front), the ejection port cut on the right (the
       bolt shows through it); its back stays at the base's (the bolt handle swings right behind it)"""
    XS = C([(-LW, LB, 0.0015), (LW, LB, 0.0015), (LW, RT - 0.006, 0.006), (LW - 0.014, RT, 0.008),
            (-LW + 0.014, RT, 0.008), (-LW, RT - 0.006, 0.006)])
    lid = slab(XS, 'xy', RF - 0.007, RR)
    cuts = [slab(C(rect(-0.10, -0.026, 0.008, 0.054, 0.007)), 'zy', 0.02, 0.09)]
    return hs([lid], cuts=cuts, bevel=0.0022, segs=2, cb=0.0012)


def fold_plates(face_z, out, polys, fl=FL, bevel=0.0007):
    """paper folds on a box's end face at face_z (out = -1: the face looks forward, +1: back): polys = [(layer,
       outline)] in (x, y); each layer one paper thickness (fl) more, crisp edges with a slight round"""
    bms = []
    for layer, P in polys:
        z0, z1 = face_z - out * 0.0005, face_z + out * fl * layer
        bms.append(hs([slab(C([(x, y) for x, y in P]), 'xy', min(z0, z1), max(z0, z1))], bevel=bevel, segs=1))
    return bms


def end_folds_butt():
    """the butt box's end under its lid (tall, narrow): the side flaps folded in first (upright inner edges, a strip of
       the end between them), the bottom flap folded up over them; thick paper, deep enough to cast a shadow"""
    x, yt, yb = BW - 0.0012, YL - 0.0025, -0.2 + 0.0012
    return fold_plates(ZE, 1, [
        (1, [(-x, yb), (-0.009, yb + 0.05), (-0.009, yt - 0.012), (-x, yt)]),
        (1, [(x, yt), (0.009, yt - 0.012), (0.009, yb + 0.05), (x, yb)]),
        (2, [(-x, yb), (x, yb), (0.013, yb + 0.1), (-0.013, yb + 0.1)])], fl=FLB, bevel=0.0012)


def end_folds_nose():
    """the fore-end box's nose under its lid (the barrel's channel above): the side flaps folded in, the bottom flap
       folded up over them"""
    x, yb, yt = HW - 0.0012, -0.0915, YLF - 0.0025
    return fold_plates(ZN, -1, [
        (1, [(-x, yb + 0.003), (-0.03, -0.05), (-x + 0.003, yt)]),
        (1, [(x, yb + 0.003), (x - 0.003, yt), (0.03, -0.05)]),
        (2, [(-x, yb), (x, yb), (0.022, -0.04), (-0.022, -0.04)])], fl=0.002, bevel=0.0008)


def butt_lid():
    """the butt box's LID: the comb's top, overhanging the box all round by a real step (its lip casts a shadow) down to
       just above the thumbhole; its front just behind the bolt handle's whole cycle, its end over the end's folds"""
    return hs([slab(C(rect(Z0, ZLE, YL, YT, 0.003)), 'zy', -BW - LO, BW + LO)], bevel=0.003, segs=2)


def fore_lid():
    """the fore-end box's lid: its rim along the top either side of the barrel, stepping out over the bed's sides and
       its nose (clear of the barrel)"""
    return hs([slab(C(rect(ZN - LOF, RF - 0.016, YLF, 0.002, 0.003)), 'zy', *sorted((s * 0.047, s * (HW + LOF))))
               for s in (1, -1)], bevel=0.0025, segs=2)


def muzzle_box():
    """the brake as a small wrapped box: square (rounded paper edges) round the bore, its two ports cut through the
       sides near its ends (the wide band between them); its front end's last flap folded up to just under the bore"""
    zf, zb = MZ + 0.0026, -1.336
    box = slab(C([(-0.056, BY - 0.056, 0.011), (0.056, BY - 0.056, 0.011), (0.056, BY + 0.056, 0.011),
                  (-0.056, BY + 0.056, 0.011)]), 'xy', zf, zb)
    ports = [slab(C(rect(z0, z0 + 0.032, BY - 0.024, BY + 0.024, 0.008)), 'zy', -0.08, 0.08) for z0 in (-1.470, -1.374)]
    out = [hs([box], cuts=ports, bevel=0.0026, segs=2, cb=0.0012)]
    x, y0 = 0.0545, BY - 0.0545
    out += fold_plates(zf, -1, [(1, [(-x, y0), (x, y0), (0.026, BY - 0.026), (-0.026, BY - 0.026)])])
    return out


def tape_seam():
    """a strip of tape over the paper's overlap along the fore-end's underside (ahead of the left hand)"""
    zy = [(z, -0.104 + (-0.25 - z) / 0.624 * 0.011) for z in (-0.44, -0.55, -0.65, -0.75, -0.86)]
    p = zy_path([(z, y) for z, y in reversed(zy)])
    # (the path runs back along the bottom; its normals point up there, so flip them: the tape faces down)
    p.n = [-n for n in p.n]
    return ribbon(p, None, 0.013, 0.0009, nw=1, sink=0.0003, rnd=0.3)


def crease(pts, W=0.007, T=0.0016):
    """a soft paper crease: a low rounded ridge, fading in and out (pts: weapon-frame points on the left flank)"""
    p = Path(pts, [V(-1, 0, 0)] * len(pts))
    return ribbon(p, 10, lambda s: W * math.sin(math.pi * min(max(s, 0.02), 0.98)) ** 0.8, T, nw=1, sink=0.0008,
                  rnd=0.9)


# ------------------------------------------------------------------------------------------------ the ribbons
ZW = float(os.environ.get('GB_ZW', '0.522'))   # the butt's wide band (round the whole box behind the thumbhole) and the
#                                              bow on it, at the box's top rear (first person sees a loop's tip only)
ZF = -0.818           # the fore-end box's band (ahead of the side panels, the barrel bundled in)
ZS = -0.322           # the scope tube's band (ahead of the front ring)
ZM = -1.406           # the muzzle box's band (between its ports)


def butt_bottom(z):
    """the butt's underside at z (gun_awm's outline: (0.2, -0.2) down to (0.5, -0.212), up to the end's (ZE, -0.2))"""
    return -0.2 - (z - 0.2) / 0.3 * 0.012 if z <= 0.5 else -0.212 + (z - 0.5) / (ZE - 0.5) * 0.012


def butt_section(z):
    """the butt box at z as a tight band sees it: round the lid (stepping out), bridging from the lid's lip straight in
       to the box's side (a pulled ribbon does not tuck into the step), round the box"""
    yb = butt_bottom(z)
    xo, xi, rb, rt, rl = BW + LO, BW, 0.0034, 0.0045, 0.0032
    P = arc(xi - rb, yb + rb, rb, 270, 360, 2) + [(xi, YL - 0.024)]
    P += arc(xo - rl, YL + rl, rl, 345, 360, 2) + arc(xo - rt, YT - rt, rt, 0, 90, 3)
    P += arc(-xo + rt, YT - rt, rt, 90, 180, 3) + arc(-xo + rl, YL + rl, rl, 180, 195, 2)
    P += [(-xi, YL - 0.024)] + arc(-xi + rb, yb + rb, rb, 180, 270, 2)
    return P


def fore_section(z):
    """the fore-end box and the barrel bundled, as a tight band sees them: the bed's U, bridging out to the lid's lip,
       round the lid's top corners, a straight run up to the barrel, over it"""
    yb = -0.104 + (z + 0.25) / (ZN + 0.252) * 0.011
    xo, rb, rl, rt, yt = HW + LOF, 0.0045, 0.0028, 0.004, 0.002
    c = V(xo - rt, yt - rt, 0); o = V(0, BY, 0); R = BR + 0.0008
    dd = (c - o).length
    ang = math.degrees(math.atan2(c.y - o.y, c.x - o.x) + math.acos(R / dd))
    P = arc(-HW + rb, yb + rb, rb, 180, 270, 3) + arc(HW - rb, yb + rb, rb, 270, 360, 3)
    P += [(HW, YLF - 0.018)] + arc(xo - rl, YLF + rl, rl, 345, 360, 2)
    P += arc(xo - rt, yt - rt, rt, 0, ang, 2)
    P += arc(0, BY, R, ang, 180 - ang, 10)
    P += arc(-xo + rt, yt - rt, rt, 180 - ang, 180, 2)
    P += arc(-xo + rl, YLF + rl, rl, 180, 195, 2) + [(-HW, YLF - 0.018)]
    return P


def top_path():
    """the second band: from the comb's front (behind the bolt handle's whole cycle) up over the lid's front edge, back
       along its top and up over the wide band, into the knot"""
    yr = lambda z: 0.086 + (z - 0.235) * 0.407                 # (the comb's front ramp, ahead of the lid)
    zy = [(0.238, yr(0.238)), (0.245, yr(0.245)), (Z0 - 0.0005, yr(Z0) + 0.0008)]
    zy += corner(Z0 + 0.0045, YT - 0.0045, 0.0045, 180, 90, 3)
    zy += [(0.3, YT), (0.37, YT), (ZW - 0.05, YT), (ZW - 0.041, YT + T_R * 0.45), (ZW - 0.034, YT + T_R),
           (ZW - 0.012, YT + T_R)]
    return zy_path(zy)


def mag_ring(y):
    """a band round the magazine at height y (its box in x, z; a flat band, the base's side scallops filled)"""
    Q = rbox(-0.031, 0.031, -0.2264, -0.1020, 0.0045, 3)        # (x, z)
    if K._area(Q) < 0: Q = list(reversed(Q))
    n = len(Q)
    nr = []
    for i in range(n):
        a, b, c = Q[i - 1], Q[i], Q[(i + 1) % n]
        e1 = V(b[1] - a[1], 0, -(b[0] - a[0])).normalized(); e2 = V(c[1] - b[1], 0, -(c[0] - b[0])).normalized()
        nr.append((e1 + e2).normalized())
    return Path([V(x, y, z) for x, z in Q], nr, closed=True)


def lap(path, centre, a0, a1, W, T, n=10):
    """the band's cut end lapped over itself from angle a0 to a1 (degrees round centre (x, y) in the band's plane, the
       way the band runs): it rises out of the band and lies on it, ending in a square cut edge at a1"""
    def s_at(a):
        best = None
        for k in range(600):
            s = k / 600
            p = path.at(s)[0]
            d = abs((math.degrees(math.atan2(p.y - centre[1], p.x - centre[0])) - a + 180) % 360 - 180)
            if best is None or d < best[0]: best = (d, s)
        return best[1]
    s0, s1 = s_at(a0), s_at(a1)
    pts, nrm = [], []
    for k in range(n + 1):
        p, A, N = path.at(s0 + (s1 - s0) * k / n)
        e = smooth(0.0, 0.45, k / n)
        pts.append(p + N * (-0.45 * T + (1.45 * T - 0.0008) * e)); nrm.append(N)
    return ribbon(Path(pts, nrm), n, W * 0.97, T, nw=2, cup=-0.0009, rnd=0.6)


def tail_drape(side, dz, W, n=14):
    """a short forked tail from under the knot, over the top and down the wide band's arm on one side (side -1: left),
       over the lid's lip and onto the box; dz: its drift along z by its end"""
    yo = YT + T_R - 0.0001                                      # (on the wide band: over the lid's top,)
    xl = BW + LO + T_R - 0.0001                                 # (its side,)
    xb = BW + T_R - 0.0001                                      # (and the box's side under the lip)
    s = side
    pts = [(s * 0.006, yo + 0.006, ZW), (s * 0.022, yo + 0.0015, ZW + dz * 0.05), (s * (xl - 0.007), yo, ZW + dz * 0.1),
           (s * (xl - 0.0017), yo - 0.0017, ZW + dz * 0.15), (s * xl, YT - 0.008, ZW + dz * 0.22),
           (s * xl, YL + 0.008, ZW + dz * 0.38), (s * (xl - 0.0012), YL - 0.0004, ZW + dz * 0.46),
           (s * (xb + 0.0006), YL - 0.022, ZW + dz * 0.66), (s * (xb + 0.001), YL - 0.046, ZW + dz * 0.84),
           (s * (xb + 0.0015), YL - 0.068, ZW + dz)]
    nrm = [(0, 1, 0), (0, 1, 0), (0, 1, 0), (s * 0.7, 0.7, 0), (s, 0, 0), (s, 0, 0), (s * 0.8, -0.5, 0),
           (s * 0.96, -0.28, 0), (s, 0, 0), (s, 0, 0)]
    p = Path([V(*q) for q in pts], [V(*q) for q in nrm])
    return ribbon(p, n, lambda t: W * (0.92 + 0.16 * t), 0.005, nw=2, notch=0.016, cup=0.0018, sink=0.0002, rnd=0.7)


def giftbox():
    g = gun_awm.awm()
    g.name = 'w_' + KEY
    # the paint: the base's slots kept (olive is the paper now, tan the gold of the scope's caps)
    PAPER, PR = json.loads(os.environ.get('GB_PAINT', 'null')) or ('7e2230', 0.32)
    g.slot('olive', PAPER, 'p'); g.rough['olive'] = PR             # the wrapping paper: a satin deep red
    g.slot('metal', '45484e', 's'); g.rough['metal'] = 0.56          # the barrel, bolt, trigger: satin dark metal
    g.slot('dark', '25272c', 'p')
    g.slot('tan', 'b08d4c', 's'); g.rough['tan'] = 0.36             # the scope's end caps and turret caps: gold
    g.slot('gold', 'b08d4c', 'p'); g.rough['gold'] = 0.26            # the satin ribbon and bow
    g.slot('glow', '8f7442', 'n')                                    # the loops' insides: the one soft neon

    # ---------------------------------------------------------------- the paper: three boxes with lids, folds, seam
    g.pieces.pop(('stock_wzA', 'olive')).free()
    add(g, 'stock_wzA__olive', paper_stock())
    add(g, 'stock_wzN__olive', butt_lid())
    add(g, 'stock_wzN__olive', fore_lid())
    for b in end_folds_nose() + end_folds_butt(): add(g, 'stock_wzN__olive', b)
    add(g, 'stock_wzN__olive', tape_seam())
    xf = -BW - 0.0002
    add(g, 'stock_wzN__olive', crease([V(xf, -0.018, 0.118), V(xf, -0.03, 0.124), V(xf, -0.043, 0.127),
                                       V(xf, -0.056, 0.126)], W=0.011, T=0.0015))
    add(g, 'stock_wzN__olive', crease([V(xf, -0.022, 0.184), V(xf, -0.006, 0.176), V(xf, 0.01, 0.172),
                                       V(xf, 0.026, 0.171)], W=0.011, T=0.0015))
    g.pieces.pop(('body_wzB', 'metal')).free()
    add(g, 'body_wzB__olive', paper_lid())
    # (the base's rubber butt pad gives way to the folded paper end; the rubber is a thin non-slip foot under the butt)
    g.pieces.pop(('stock_wzN', 'rubber')).free()
    add(g, 'stock_wzN__rubber', hs([slab(C(rect(0.25, 0.37, -0.2072, -0.19, 0.004)), 'zy', -0.026, 0.026)],
                                   bevel=0.0015))
    # the magazine: the base's box and floorplate (its side scallops filled, so its band lies flat), tied with one band
    g.pieces.pop(('mag_wzN', 'dark')).free()
    box = slab(C([(-0.2275, 0.002), (-0.1005, 0.002), (-0.1025, -0.194, 0.004), (-0.2255, -0.194, 0.004)]), 'zy',
               -0.031, 0.031)
    add(g, 'mag_wzN__dark', hs([box], bevel=0.0036))
    add(g, 'mag_wzN__dark', hs([slab(C(rect(-0.232, -0.096, -0.205, -0.186, 0.006)), 'zy', -0.0345, 0.0345)],
                               bevel=0.0036))
    add(g, 'mag_wzN__gold', ribbon(mag_ring(-0.143), None, 0.03, 0.0045, nw=2, closed=True, cup=-0.0008, sink=0.0004,
                                   rnd=0.6))
    # the scope's end caps in gold (sleeves over the objective bell's front and the eyepiece's back; both lenses clear)
    add(g, 'scope_wzN__tan', lathe([(-0.5325, 0.0452), (-0.5325, 0.0556), (-0.506, 0.0556), (-0.506, 0.0452)],
                                   y=SY, sides=28, closed=True))
    add(g, 'scope_wzN__tan', lathe([(0.136, 0.0375), (0.136, 0.0456), (0.1636, 0.0456), (0.1636, 0.0375)],
                                   y=SY, sides=24, closed=True))

    # ---------------------------------------------------------------- the ribbons: wide raised satin, one way round
    band = lambda p, W, closed=True: ribbon(p, None, W, T_R, nw=2, closed=closed, cup=-0.0012, sink=0.0005, rnd=0.6)
    # the butt: the wide band round the whole box (over the lid's step); the second band along the top into the knot
    add(g, 'stock_wzN__gold', band(section_path(butt_section(ZW), ZW), 0.072))
    add(g, 'stock_wzN__gold', band(top_path(), 0.044, closed=False))
    # the fore-end box and the barrel tied together near the nose; its end lapped over itself on the left
    fp = section_path(fore_section(ZF), ZF)
    add(g, 'stock_wzN__gold', band(fp, 0.064))
    add(g, 'stock_wzN__gold', lap(fp, (0, -0.04), 172, 205, 0.064, T_R))
    # the muzzle brake a small wrapped box (its band between the ports, lapped on the left)
    g.pieces.pop(('barrel_wzN', 'dark')).free()
    for b in muzzle_box(): add(g, 'barrel_wzN__olive', b)
    mp = section_path(rbox(-0.056, 0.056, BY - 0.056, BY + 0.056, 0.011, 3), ZM)
    add(g, 'barrel_wzN__gold', band(mp, 0.04))
    add(g, 'barrel_wzN__gold', lap(mp, (0, BY), 118, 172, 0.04, T_R))
    # one band on the scope tube, lapped on its upper left
    circ = [(TR * math.cos(2 * math.pi * k / 24), SY + TR * math.sin(2 * math.pi * k / 24)) for k in range(24)]
    sp = section_path(circ, ZS)
    add(g, 'scope_wzN__gold', ribbon(sp, None, 0.04, 0.0045, nw=1, closed=True, sink=0.0003, rnd=0.6))
    add(g, 'scope_wzN__gold', lap(sp, (0, SY), 95, 150, 0.04, 0.0045))

    # ---------------------------------------------------------------- the bow on the butt box's top, where both meet
    lean = float(os.environ.get('GB_LEAN', '20'))
    yaw = Matrix.Rotation(math.radians(float(os.environ.get('GB_YAW', '-55'))), 3, 'Y')      # (-: its face turned to the
    fr = tuple(yaw @ v for v in frame(lean))                                                 # front left, the card's view)
    kn = json.loads(os.environ.get('GB_KNOT', 'null')) or [-0.008, 0.022, 0.017, 0.05]   # (x, a_s, a_u, width)
    Kc = V(kn[0], YT + 2 * T_R + kn[2] * 0.6, ZW)
    gl = bmesh.new()
    BOW = json.loads(os.environ.get('GB_BOW', 'null')) or \
        [(18, 0.125, 0.08, 42, 80, 0.058), (162, 0.125, 0.08, 42, 80, 0.058),
         (-40, 0.118, 0.074, 16, 60, 0.054), (220, 0.118, 0.074, 16, 60, 0.054)]
    for theta, L, H, phi, beta, W in BOW:
        add(g, 'stock_wzN__gold', loop(Kc, fr, theta, L, H, phi, beta, W, 0.005, ns=20, glow_bm=gl, rnd=0.75))
    add(g, 'stock_wzN__glow', gl)
    add(g, 'stock_wzN__gold', knot(Kc, fr, kn[1], kn[2], kn[3], 0.0055))
    # the two tails: forked, draped down the wide band's two arms, drifting off them onto the paper
    TL = json.loads(os.environ.get('GB_TAILS', 'null')) or [0.046, -0.05, 0.035]           # (width, left dz, right dz)
    add(g, 'stock_wzN__gold', tail_drape(-1, TL[1], TL[0]))
    add(g, 'stock_wzN__gold', tail_drape(1, TL[2], TL[0]))
    return g


SKINS = {KEY: giftbox}

if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out_dir = argv[0] if argv else '.'
    os.makedirs(out_dir, exist_ok=True)
    for key in SKINS:
        g = SKINS[key]()
        path, lo, hi, tris, n = g.export(out_dir)
        for (node, slot), bm in sorted(g.pieces.items()):
            print('  PIECE %s__%s %d tris' % (node, slot, sum(len(f.verts) - 2 for f in bm.faces)))
        print('BUILT', key, tris, 'tris', n, 'pieces', 'lo', lo, 'hi', hi, '->', path)
