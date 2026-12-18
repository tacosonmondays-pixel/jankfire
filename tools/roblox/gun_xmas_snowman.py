# SNOWMAN (knife@knife_snowman, RARE, 17 Dec 2026) on the knife's contract (gun_melee.knife / gun_knife_skins: the
# grip at (0, 0, 0.03), the handle along z, the blade forward from the guard face ZG0, the edge down, nothing moves).
# One idea: the handle IS a snowman and the blade is ice. (Final pass, after the critics' round 3: he stands upright
# when the blade points up, as first person holds it; a real top hat; three separate balls.)
#   - the guard is his top hat, crown toward the point: a bevelled brim with a rolled edge (curling up a little at its
#     long sides), a red band, a tall satin-black crown hiding the blade's root (the blade still starts at ZG0, inside
#     the brim); the blade comes out of the crown's top through a lumpy band of white rime;
#   - his head sits under the brim, looking out of the left flank (the card's side, and toward the first-person
#     camera): two coal eyes either side of a carrot, a smile of five small coal lumps under it; the face and the hat
#     are ahead of the fist (Holds: it covers about z -0.019 .. 0.079);
#   - a knitted scarf round his neck, the knot on the left and one short tail;
#   - his stick arms (the crossguard) come out of shallow sockets on his shoulders, behind the scarf: angular twigs,
#     tapering to thin cut tips, the two different (length, bend, prong angles, a broken-off stub), each ending in two
#     uneven prongs;
#   - below: the middle ball (the fist closes on it, at about the base handle's thickness), a pinched waist, the
#     pommel ball (a little bigger, rounded off); broad hand-packed lumps and a few pressed flats; three coal buttons
#     down his front (two on the middle ball, the biggest on the pommel), set by hand a little off a true line;
#   - the blade is ice: a twelve-point crystal section, a deep blue core band down the middle narrowing away toward
#     the point, paler flats and grinds, near-white frost along the spine and on the honed edge widening toward the
#     point; three uneven frost shards spread along the spine past the hat. Big facets only, no lines drawn on it.
# Paint: snow white, ice blues and frost; the scarf (and the hat's band) a muted red; the hat and the coal near-black;
# the twigs a muted brown; the carrot a muted orange. Nodes: the base knife's (blade, guard, tang, scale, rivet) +
# scarf, hat, nose (tang = the head's snow, scale = the body's, guard = the arms and the rime, rivet = the coal).
#   build:   blender -b --factory-startup -P tools/roblox/gun_xmas_snowman.py -- <out_dir>
#   renders: blender -b --factory-startup -P tools/roblox/gun_xmas_snowman.py -- render <glb_dir> <out_dir>
#            (<skin>_34, _front, _inhand (the game's real first-person pose: vm + Holds shift / tilt / scale), _top,
#             _card, _previewcard; and for checking: _screen (the whole first-person screen), _fist (_inhand with a
#             see-through box where the fist is), _cardx3, _handle)
import bpy, bmesh, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from mathutils import Vector, Matrix
import sdf_kit as S
from gunkit import P
from gun_melee import Melee, MM, GRIP, mid_of, catmull, interp

KEY = 'knife@knife_snowman'
ZG0, ZG1 = -0.036, -0.026            # the base knife's guard faces (gun_knife_skins.ZG0 / ZG1): the blade starts at ZG0
BL = 0.178                           # the blade from ZG0 (inside the hat's brim) to its point (the base's 0.1778)

# ---- the snowman (weapon frame, metres): centres and radii (x, y, z). He stands with his head to the blade (up = -z),
# so he is upright when the blade points up in first person. The fist (Holds: 0.115 x 0.85 across, round the grip at
# z 0.03) covers about z -0.019 .. 0.079: his hat and face are ahead of it, the middle ball is what it closes on (the
# base handle's thickness at z 0.03), the pommel ball under its back fingers
HEAD = ((0.0, 0.0006, -0.0285), (0.0142, 0.0148, 0.0130))   # the head, its top inside the hat
B2 = ((0.0, -0.0004, 0.0175), (0.0106, 0.0166, 0.0265))     # the middle ball (under the fist)
B3 = ((0.0, -0.0008, 0.0610), (0.0126, 0.0180, 0.0255))     # the bottom ball: the pommel
ZN = -0.0130                                                   # the neck (the scarf)
HAT_Z = -0.0345                                                # the hat's brim (its back face); ZG0 lies inside the brim
HAT_H = 0.0255                                                 # brim to the crown's top (where the blade comes out)
FACE = (-1.0, 0.0, 0.0)                                        # he looks out of the left flank (the card's side, and the
UP = (0.0, 0.0, -1.0)                                          # first-person camera's); his up is toward the point


def V(x, y, z): return Vector((x, y, z))


# ------------------------------------------------------------------------------------------------ the ice blade
U_HAT = (-(HAT_Z - HAT_H) + ZG0) / MM                          # (u of the crown's top: the blade shows from there)
SHARDS = ((U_HAT + 11.0, 10.5, -22.0, 0.8, 10.0, 6.0),          # frost shards on the spine past the hat:
          (U_HAT + 32.0, 7.5, 16.0, -0.7, 8.4, 5.2),             # (u, height mm, lean deg (+ toward the point),
          (U_HAT + 56.0, 5.0, -8.0, 0.5, 6.6, 4.4))              #  sideways mm, foot length mm, foot width mm)
FROST = {}                                                     # (frost creeping over the flats out of the hat: facet -> u)


def blade_lines():
    """the side view (u = mm ahead of ZG0, y mm): the spine in three straight crystal runs to the point, the edge a
       smooth honed belly"""
    UT = BL / MM
    sp = [(-6.0, 15.4), (66.0, 16.1), (114.0, 13.7), (147.0, 8.6), (UT, 0.9)]
    ed = catmull([(-6.0, -15.4), (40.0, -15.9), (92.0, -15.5), (126.0, -12.6), (151.0, -7.6), (167.0, -3.4), (UT, 0.9)], 10)
    return sp, ed


def ice_blade(g):
    """the blade lofted forward from inside the hat: a twelve-point crystal section. Out from the middle: a deep blue
       core band (flat, the full thickness), the paler flats above and grinds below it, then near-white frost: the
       honed bevel and edge, and a frosted bevel along the spine. Toward the point the core narrows away and the frost
       bands widen, so the tip is pale. Out of the hat the frost creeps over the flats a little way, unevenly. Every
       facet flat across (the long edges hard) and smooth along the blade"""
    sp, ed = blade_lines()
    UT = BL / MM
    T0 = 0.0072
    us = sorted(set([-1.0 + (UT - 1.4 + 1.0) * (k / 33) ** 0.92 for k in range(34)] + [66.0, 114.0, 147.0] + list(FROST.values())))
    us = [u for i, u in enumerate(us) if i == 0 or u - us[i - 1] > 0.005]
    st = []
    for i, u in enumerate(us):
        ys, ye = interp(sp, u) * MM, interp(ed, u) * MM
        h0 = ys - ye
        s = max(0.0, (u + 6.0) / (UT + 6.0))
        T = T0 * (1 - 0.62 * s ** 1.5)
        xs = 0.40 * T / 2
        yr = ye + 0.56 * h0
        e = 0.0009
        e2 = min(0.9 * T, e + 0.0018)
        bev = min(0.0045, h0 * (0.24 + 0.30 * s * s))
        c = max(0.0002, min(0.0042 * (1 - s) ** 1.2, 0.3 * (yr - ye - bev), 0.3 * (ys - yr)))
        bev = min(bev, yr - c - ye - 0.0002)
        fr = (ys - yr - c) * (0.14 + 0.50 * s * s)
        ym = ys - fr
        xm = xs + (T / 2 - xs) * 0.45
        z = ZG0 - u * MM
        st.append([(xs, ys, z), (xm, ym, z), (T / 2, yr + c, z), (T / 2, yr - c, z), (e2 / 2, ye + bev, z), (e / 2, ye, z),
                   (-e / 2, ye, z), (-e2 / 2, ye + bev, z), (-T / 2, yr - c, z), (-T / 2, yr + c, z), (-xm, ym, z), (-xs, ys, z)])
    N = 12
    TONE = {0: 2, 1: 0, 2: 1, 3: 0, 4: 2, 5: 2, 6: 2, 7: 0, 8: 1, 9: 0, 10: 2, 11: 2}   # facet -> 0 ice, 1 core, 2 frost
    tip = (0.0, interp(sp, UT) * MM, ZG0 - BL)
    bm = bmesh.new()
    R = [[bm.verts.new(P(*p)) for p in s_] for s_ in st]
    T_ = bm.verts.new(P(*tip))
    faces = []
    for i, (A, B) in enumerate(zip(R, R[1:])):
        um = (us[i] + us[i + 1]) / 2
        for j in range(N):
            f = bm.faces.new([A[j], A[(j + 1) % N], B[(j + 1) % N], B[j]])
            faces.append((f, 2 if um < FROST.get(j, -99.0) else TONE[j]))
    for j in range(N):
        f = bm.faces.new([R[-1][j], R[-1][(j + 1) % N], T_]); faces.append((f, TONE[j]))
    cap = bm.faces.new(R[0][::-1]); faces.append((cap, 2))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f, t in faces:
        f.smooth = True
        f.material_index = t
    long_ = set()
    for A, B in zip(R, R[1:]):
        for j in range(N):
            long_.add(frozenset((A[j], B[j])))
    for j in range(N):
        long_.add(frozenset((R[-1][j], T_)))
    for e_ in bm.edges:
        k_ = frozenset(e_.verts)
        e_.smooth = not (k_ in long_ or cap in e_.link_faces)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    for slot, mi in (('ice', 0), ('icore', 1), ('ifrost', 2)):
        b2 = bm.copy()
        bmesh.ops.delete(b2, geom=[f for f in b2.faces if f.material_index != mi], context='FACES')
        g.pieces[('blade_wzB', slot)] = b2
    bm.free()
    frost_shards(g, sp)
    return tip


def frost_shards(g, sp):
    """frost shards grown on the spine past the hat: uneven five-sided crystals of different heights and leans, spread
       along it, their feet sunk in the spine; every face flat, alternate faces in pale ice and frost"""
    bm = bmesh.new()
    for k, (u, h, lean, side, L, W) in enumerate(SHARDS):
        y0 = interp(sp, u) * MM - 0.0012
        z0 = ZG0 - u * MM
        rr = (1.0, 0.82, 1.06, 0.90, 0.96)
        foot = []
        for q, a in enumerate((0.0, 75.0, 150.0, 215.0, 290.0)):
            a = math.radians(a + 17.0 * k)
            foot.append(bm.verts.new(P(W / 2 * MM * rr[q] * math.cos(a), y0, z0 + L / 2 * MM * rr[q] * math.sin(a))))
        top = bm.verts.new(P(side * MM, y0 + h * MM, z0 - h * MM * math.tan(math.radians(lean))))
        for q in range(5):
            f = bm.faces.new([foot[q], foot[(q + 1) % 5], top]); f.material_index = q % 2
        f = bm.faces.new(foot[::-1]); f.material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces: f.smooth = False
    for e_ in bm.edges: e_.smooth = False
    for slot, mi in (('sice', 0), ('sfrost', 1)):
        b2 = bm.copy()
        bmesh.ops.delete(b2, geom=[f for f in b2.faces if f.material_index != mi], context='FACES')
        g.pieces[('blade_wzB', slot)] = b2
    bm.free()


# ------------------------------------------------------------------------------------------------ the snowman
def _bumps(rng, c, r, n, amp, sig):
    """n broad hand-pressed lumps and dents scattered over an ellipsoid's surface: [(centre, sigma, amplitude)]"""
    out = []
    for _ in range(n):
        d = rng.normal(size=3); d /= np.linalg.norm(d)
        out.append((np.asarray(c) + d * np.asarray(r), rng.uniform(*sig), rng.uniform(*amp)))
    return out


def on_ell(c, r, dirn, sink=0.0):
    """the point on an ellipsoid's surface along a direction from its centre (sunk in a little)"""
    c = np.asarray(c, float); r = np.asarray(r, float)
    d = np.asarray(dirn, float); d /= np.linalg.norm(d)
    t = 1.0 / np.sqrt(((d / r) ** 2).sum())
    return c + d * (t - sink)


# the stick arms (the crossguard): (main stick [(point, radius)], short prong [(point, radius)], broken stub [...]).
# Each main stick runs from inside his shoulder out and forward, bends, and runs on into its long prong; the short
# prong leaves it near the end at a wide angle. The two arms differ in length, bend, prong angle and stub.
ARMS = (
    ([((-0.0004, 0.0040, -0.0040), 0.0066), ((-0.0006, 0.0110, -0.0050), 0.0063), ((-0.0008, 0.0176, -0.0068), 0.0056),
      ((-0.0016, 0.0220, -0.0112), 0.0047), ((-0.0024, 0.0254, -0.0158), 0.0037), ((-0.0030, 0.0279, -0.0204), 0.0024),
      ((-0.0034, 0.0294, -0.0246), 0.0010)],
     [((-0.0020, 0.0236, -0.0134), 0.0030), ((-0.0018, 0.0294, -0.0150), 0.0019), ((-0.0016, 0.0324, -0.0157), 0.0009)],
     [((-0.0004, 0.0142, -0.0058), 0.0022), ((-0.0034, 0.0152, -0.0040), 0.0016)]),
    ([((0.0004, -0.0042, -0.0032), 0.0070), ((0.0008, -0.0120, -0.0040), 0.0066), ((0.0012, -0.0200, -0.0054), 0.0058),
      ((0.0016, -0.0262, -0.0086), 0.0049), ((0.0018, -0.0300, -0.0134), 0.0039), ((0.0016, -0.0322, -0.0189), 0.0025),
      ((0.0014, -0.0333, -0.0240), 0.0010)],
     [((0.0017, -0.0284, -0.0110), 0.0031), ((0.0020, -0.0334, -0.0100), 0.0020), ((0.0022, -0.0362, -0.0093), 0.0009)],
     [((0.0010, -0.0236, -0.0068), 0.0022), ((-0.0018, -0.0246, -0.0090), 0.0016)]),
)


def stick(bm, pts, radii, sides, seed):
    """one stick: angular rings (irregular, a little twisted) lofted along the points, flat ends (a cut, not a ball)"""
    rng = np.random.RandomState(seed)
    pts = [np.asarray(p, float) for p in pts]
    n = len(pts)
    T = []
    for i in range(n):
        t = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]; T.append(t / np.linalg.norm(t))
    ref = np.array([1.0, 0.0, 0.0])
    nv = np.cross(T[0], ref); nv /= np.linalg.norm(nv)
    rings = []
    tw = rng.uniform(0, 2 * math.pi)
    for i in range(n):
        nv = nv - T[i] * (nv @ T[i]); nv /= np.linalg.norm(nv)
        bv = np.cross(T[i], nv)
        tw += rng.uniform(-0.3, 0.3)
        ring = []
        for k in range(sides):
            a = 2 * math.pi * k / sides + tw
            q = pts[i] + (nv * math.cos(a) + bv * math.sin(a)) * radii[i] * rng.uniform(0.84, 1.12)
            ring.append(bm.verts.new(P(*q)))
        rings.append(ring)
    for A, B in zip(rings, rings[1:]):
        for k in range(sides):
            bm.faces.new([A[k], A[(k + 1) % sides], B[(k + 1) % sides], B[k]])
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])


def twigs(g):
    bm = bmesh.new()
    for a, (main, prong, stub) in enumerate(ARMS):
        for b, part in enumerate((main, prong, stub)):
            stick(bm, [p for p, r in part], [r for p, r in part], 6 if b == 0 else 5, 11 + 7 * a + b)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for f in bm.faces: f.smooth = False
    for e_ in bm.edges: e_.smooth = False
    g.pieces[('guard_wzA', 'twig')] = bm


def snow_field():
    """the snowman's snow as one field: the head, the middle ball and the pommel ball (a pinched waist between each),
       a shallow socket where each arm goes in, the rime round the blade's foot on the hat's crown, and the carrot.
       returns (labels, cls, field, tips, snow)"""
    E = S.ellipsoid
    hd, b2, b3 = E(*HEAD), E(*B2), E(*B3)
    def pressed(f, c, r, planes):
        c = np.asarray(c, float); r = np.asarray(r, float)
        for n, depth in planes:
            n = np.asarray(n, float); n /= np.linalg.norm(n)
            off = depth * math.sqrt(float(((n * r) ** 2).sum()))
            f = S.intersect(f, (lambda n_, o_: (lambda p: (p - c) @ n_ - o_))(n, off), k=0.0026)
        return f
    b2 = pressed(b2, *B2, [((0.90, -0.40, -0.15), 0.93), ((0.30, 0.95, 0.10), 0.94)])
    b3 = pressed(b3, *B3, [((0.85, 0.50, 0.0), 0.94), ((-0.40, -0.90, 0.30), 0.945)])
    neck = S.capsule((0.0, 0.0004, ZN - 0.0036), (0.0, 0.0002, ZN + 0.0036), 0.0098)
    body = S.union(b2, b3, k=0.0024)                                   # (a pinched waist between the two balls)
    snow0 = S.union(S.union(hd, neck, k=0.003), body, k=0.003)
    rng = np.random.RandomState(7)
    bumps = (_bumps(rng, *B2, 7, (-0.0020, 0.0011), (0.0060, 0.0090)) + _bumps(rng, *B3, 7, (-0.0020, 0.0012), (0.0060, 0.0090))
             + _bumps(rng, *HEAD, 4, (-0.0006, 0.0005), (0.0045, 0.0065)))
    BC = np.array([b[0] for b in bumps]); BS = np.array([b[1] for b in bumps]); BA = np.array([b[2] for b in bumps])
    def lumps(p):
        d2 = ((p[:, None, :] - BC[None]) ** 2).sum(-1)
        return (BA[None] * np.exp(-d2 / (2 * BS[None] ** 2))).sum(-1)
    snow1 = lambda p: snow0(p) - lumps(p)
    # a shallow socket where each arm leaves the snow (a wide dish 1.2 mm deep round the stick)
    dishes = []
    for main, _, _ in ARMS:
        a, b = np.asarray(main[0][0]), np.asarray(main[2][0])
        ts = np.linspace(0, 1, 400)[:, None]
        pp = a + (b - a) * ts
        out = np.nonzero(snow1(pp) > 0)[0][0]
        ex = pp[out]
        nrm = S._grad(snow1, ex[None], 1e-5)[0]; nrm /= np.linalg.norm(nrm)
        R, d = 0.0120, 0.0120 - 0.0010
        dishes.append(S.ellipsoid(tuple(ex + nrm * d), (R, R, R)))
    snow = S.carve(snow1, S.union(*dishes), k=0.0010)
    # rime: a band of frost lumps round the blade's foot where it leaves the hat's crown
    zt = HAT_Z - HAT_H
    rr = np.random.RandomState(3)
    nr = 22
    rim = []
    for q in range(nr):
        a = 2 * math.pi * (q + rr.uniform(-0.25, 0.25)) / nr
        f = rr.uniform(0.80, 1.25)
        rim.append(E((0.0046 * math.sin(a), 0.0163 * math.cos(a), zt - 0.0005 - 0.0004 * f),
                     (0.0024 * f, 0.0026 * f, 0.0019 + 0.0007 * f)))
    rime = S.union(*rim, k=0.0030)
    # the carrot out of the middle of his face, pointing out and a little up
    F = np.asarray(FACE, float); U = np.asarray(UP, float)
    nb = on_ell(*HEAD, F - U * 0.10, 0.0045)
    nd = F + U * 0.28; nd /= np.linalg.norm(nd)
    nt = nb + nd * 0.0165
    carrot = S.capsule(tuple(nb), tuple(nt), 0.0029, 0.0006)
    tips = [tuple(nt + nd * 0.0006)]
    whole = S.union(S.union(snow, rime, k=0.0006), carrot, k=0.0012)
    labels = ['hsnow', 'bsnow', 'rime', 'carrot']
    def cls(p):
        c = np.argmin(np.stack([snow(p), rime(p), carrot(p)], 0), 0)
        return np.where(c == 0, np.where(p[:, 2] < ZN, 0, 1), c + 1)
    return labels, cls, whole, tips, snow


def coal(g, snow):
    """the coal: two eyes either side of the carrot, a smile of five small lumps in a curve under it, and three
       buttons down his front, growing a little: two on the middle ball, the biggest on the pommel ball. Each a
       faceted lump pressed into the snow (flattened along the surface's normal, a little more than half sunk), each
       turned its own way"""
    F = np.asarray(FACE, float); U = np.asarray(UP, float); Sd = np.array([0.0, 1.0, 0.0])
    spots = [(on_ell(*HEAD, F * 0.80 + U * 0.18 + Sd * 0.50), 0.0026), (on_ell(*HEAD, F * 0.80 + U * 0.18 - Sd * 0.48), 0.0025)]
    for s, r in zip((-0.40, -0.20, 0.0, 0.20, 0.40), (0.00135, 0.00125, 0.00140, 0.00120, 0.00130)):
        spots.append((on_ell(*HEAD, F * 0.85 - U * (0.36 + 0.10 * (1 - (s / 0.40) ** 2)) + Sd * s), r))
    spots.append((on_ell(*B2, (-1.0, 0.32, -1.50)), 0.0021))       # (a hand-set line: a little off true, so no pair
    spots.append((on_ell(*B2, (-1.0, -0.26, 0.50)), 0.0025))       #  of them ever sits level like eyes)
    spots.append((on_ell(*B3, (-1.0, 0.14, -0.95)), 0.0029))
    pts = S.snap(snow, np.array([p for p, r in spots]), 1e-5, steps=6)
    nrm = S._grad(snow, pts, 1e-5); nrm /= np.linalg.norm(nrm, axis=1)[:, None]
    rng = np.random.RandomState(5)
    bm = bmesh.new()
    for (p0, r), p, n in zip(spots, pts, nrm):
        t1 = np.cross(n, [0.0, 0.0, 1.0]) if abs(n[2]) < 0.9 else np.cross(n, [1.0, 0.0, 0.0])
        t1 /= np.linalg.norm(t1); t2 = np.cross(n, t1)
        M = Matrix.Rotation(rng.uniform(0, 6.3), 3, Vector(rng.normal(size=3)).normalized())
        sc = (r * rng.uniform(0.92, 1.08), r * rng.uniform(0.92, 1.08), r * 0.62)
        b1 = bmesh.new()
        bmesh.ops.create_icosphere(b1, subdivisions=2, radius=1.0)
        for v in b1.verts:
            q = M @ v.co
            w = p - n * r * 0.18 + t1 * q.x * sc[0] + t2 * q.y * sc[1] + n * q.z * sc[2]
            v.co = Vector(P(*w))
        me = bpy.data.meshes.new('c'); b1.to_mesh(me); b1.free()
        bm.from_mesh(me); bpy.data.meshes.remove(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces: f.smooth = False
    for e_ in bm.edges: e_.smooth = False
    g.pieces[('rivet_wzN', 'coal')] = bm
    return pts


def scarf_field():
    """the knitted scarf round the neck: a soft band (fuller on the left), the knot at the front-left under his chin
       and one short tail lying down his left flank. returns (field, tips)"""
    c = np.array([0.0, 0.0004, ZN])
    def band(p):
        q = p - c
        rho = np.sqrt(q[:, 0] ** 2 + (q[:, 1] * 0.95) ** 2)
        thick = 0.0034 + 0.0006 * np.clip(-q[:, 0] / 0.01, 0, 1)
        a = (rho - 0.0108) / thick; b = q[:, 2] / 0.0038
        return (np.sqrt(a * a + b * b) - 1.0) * np.minimum(thick, 0.0038)
    th = math.radians(200)
    kc = c + np.array([math.cos(th) * 0.0136, math.sin(th) * 0.0136, 0.0010])
    knot = S.ellipsoid(tuple(kc), (0.0038, 0.0044, 0.0044))
    poly = [(ZN - 0.0006, kc[1] + 0.0030), (ZN + 0.0030, kc[1] + 0.0036), (ZN + 0.0112, kc[1] + 0.0014),
            (ZN + 0.0120, kc[1] - 0.0032), (ZN + 0.0020, kc[1] - 0.0030)]
    slab = S.slab(poly, 0.0012, 0.0009, grow=0.0006, x0=kc[0] + 0.0004)
    a = math.radians(-16)
    Ry = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    tail = lambda p: slab((p - kc) @ Ry + kc)
    f = S.union(S.union(band, knot, k=0.0016), tail, k=0.0014)
    return f, []


def top_hat(g):
    """the top hat is the guard: it sits on his head, its crown toward the point, the blade coming out of the crown's
       top (the blade's root, from ZG0, hidden inside it). Hard surface, turned 32 sides, oval (as deep as the blade
       across y, narrower across x so the brim doesn't shade his eyes): a bevelled brim with a rolled edge, curling up
       a little at its long sides; a red band round the crown's foot; the crown flaring a little to a bevelled top"""
    SX = 0.70
    prof = [(0.0, 0.0), (0.0200, 0.0), (0.0222, 0.0003), (0.0232, 0.0011), (0.0228, 0.0021), (0.0210, 0.0026),
            (0.0174, 0.0029), (0.0166, 0.0033), (0.0166, 0.0080), (0.0168, 0.0084), (0.0174, HAT_H - 0.0019),
            (0.0173, HAT_H - 0.0009), (0.0168, HAT_H - 0.0002), (0.0159, HAT_H), (0.0, HAT_H)]
    BAND = (7,)
    n = 32
    bm = bmesh.new()
    rings = []
    for r_, h_ in prof:
        if r_ < 1e-7: rings.append([bm.verts.new(P(0.0, 0.0, HAT_Z - h_))]); continue
        ring = []
        for q in range(n):
            a = 2 * math.pi * q / n
            curl = 0.0018 * math.cos(a) ** 2 * min(1.0, max(0.0, (r_ - 0.0195) / 0.0035)) if h_ < 0.003 else 0.0
            ring.append(bm.verts.new(P(r_ * SX * math.sin(a), r_ * math.cos(a), HAT_Z - h_ - curl)))
        rings.append(ring)
    for i, (A, B) in enumerate(zip(rings, rings[1:])):
        for q in range(n):
            qq = (q + 1) % n
            if len(A) == 1: f = bm.faces.new([A[0], B[qq], B[q]])
            elif len(B) == 1: f = bm.faces.new([A[q], A[qq], B[0]])
            else: f = bm.faces.new([A[q], A[qq], B[qq], B[q]])
            f.material_index = 1 if i in BAND else 0
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    import curvekit as K
    K._shade(bm, 38.0)
    for slot, mi in (('hat', 0), ('band', 1)):
        b2 = bm.copy()
        bmesh.ops.delete(b2, geom=[f for f in b2.faces if f.material_index != mi], context='FACES')
        g.pieces[('hat_wzN', slot)] = b2
    bm.free()


# ------------------------------------------------------------------------------------------------ the skin
def snowman():
    g = Melee('w_' + KEY)
    for name, col in (('ice', 'a9d3ec'), ('icore', '79add6'), ('ifrost', 'e3f2fa'), ('sice', 'a9d3ec'), ('sfrost', 'e3f2fa'),
                      ('snow', 'dde4eb'), ('rime', 'eef6fb'), ('twig', '6e4b33'), ('scarf', 'a8373b'),
                      ('band', 'a8373b'), ('hat', '33363e'), ('coal', '24262b'), ('carrot', 'd5772f')):
        g.slot(name, col)
    tip = ice_blade(g)
    labels, cls, field, tips, snow = snow_field()
    where = {'hsnow': ('tang_wzA', 'snow'), 'bsnow': ('scale_wzA', 'snow'), 'rime': ('guard_wzA', 'rime'),
             'carrot': ('nose_wzN', 'carrot')}
    for lab, bm in S.mesh_paint(field, cls, labels, (-0.034, -0.026, -0.066), (0.019, 0.025, 0.093),
                                h=0.0007, tris=5000, name='snowman', hold=tips, seam_k=0.6).items():
        g.pieces[where[lab]] = bm
    sf, st = scarf_field()
    for lab, bm in S.mesh_paint(sf, lambda p: np.zeros(len(p), int), ['scarf'], (-0.021, -0.021, ZN - 0.008), (0.019, 0.019, ZN + 0.016),
                                h=0.0006, tris=850, name='scarf', hold=st).items():
        g.pieces[('scarf_wzN', 'scarf')] = bm
    twigs(g)
    cp = coal(g, snow)
    print('COAL z', ' '.join('%.4f' % z for z in cp[:, 2]))
    top_hat(g)
    tip = tuple(round(v, 5) for v in tip)
    g.spots = {'grip': GRIP, 'muzzle': tip, 'mid': mid_of(GRIP, tip)}
    return g.done()


SKINS = {KEY: snowman}


# ------------------------------------------------------------------------------------------------ renders
def _knife_hold():
    """the knife's real first-person rest pose (Viewmodel.luau): position vm.p + Holds shift, turn vm.r + Holds tilt
       (CFrame.fromEulerAnglesXYZ), size vm.s x Holds size x the knife row's scale; all over Weapons.S, so metres of
       the file frame in camera space"""
    import re
    src = open(os.path.join(HERE, '..', '..', 'roblox', 'src', 'shared', 'Weapons.luau'), encoding='utf8').read()
    m = re.search(r'\n\tknife = \{\n\t\tid = "knife"(.*?)\n\t\},', src, re.S)
    v = re.search(r'vm = \{ p = Vector3\.new\(([^)]*)\) \* S, r = Vector3\.new\(([^)]*)\), s = ([\d.]+)', m.group(1))
    p = [float(x) for x in v.group(1).split(',')]; r = [float(x) for x in v.group(2).split(',')]; s = float(v.group(3))
    hs = open(os.path.join(HERE, '..', '..', 'roblox', 'src', 'shared', 'Holds.luau'), encoding='utf8').read()
    size = float(re.search(r'\n\tsize = ([\d.]+),', hs).group(1))
    row = re.search(r'\n\t\tknife = \{.*', hs).group(0)
    tail = row[row.rindex('}, shift'):]
    num = r'V\(([-\d.]+), ([-\d.]+), ([-\d.]+)\)'
    sh = [float(x) for x in re.search(r'shift = ' + num, tail).groups()]
    tl = [float(x) for x in re.search(r'tilt = ' + num, tail).groups()]
    sc = float(re.search(r'scale = ([\d.]+)', tail).group(1))
    return [a + b for a, b in zip(p, sh)], [a + b for a, b in zip(r, tl)], s * size * sc


def render(glb_dir, out_dir, key=KEY):
    from mathutils import Euler
    os.makedirs(out_dir, exist_ok=True)
    C_ = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    BG = np.array([0.20, 0.21, 0.24], dtype=np.float32)
    skin = key.split('@')[1]

    def reset(W, H, samples=48):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = True
        sc.render.resolution_x, sc.render.resolution_y = W, H
        sc.render.film_transparent = True
        sc.view_settings.view_transform = 'Standard'
        w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
        w.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.78, 0.85, 1)
        w.node_tree.nodes['Background'].inputs[1].default_value = 0.55
        return sc

    def load(at=Matrix.Identity(4)):
        before = set(bpy.context.scene.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(glb_dir, 'w_%s.glb' % key))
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

    tmp = os.path.join(out_dir, '_tmp.png')

    def shoot(W, H):
        r = bpy.context.scene.render
        r.filepath = tmp
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(tmp)
        px = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)
        bpy.data.images.remove(im)
        a = px[..., 3:4]
        return np.concatenate([px[..., :3] * a + BG * (1 - a), np.ones_like(a)], axis=2)

    def save(arr, name):
        H, W = arr.shape[:2]
        im = bpy.data.images.new('o', W, H, alpha=False); im.pixels = arr.ravel().tolist()
        im.filepath_raw = os.path.join(out_dir, '%s_%s.png' % (skin, name)); im.file_format = 'PNG'; im.save()
        bpy.data.images.remove(im)

    views = {}
    # the three-quarter view and the card (the left side, from the point's end, a little above): the whole knife
    for nm, (W, H) in (('34', (900, 560)), ('card', (320, 200))):
        sc = reset(W, H); lo, hi = load(); sun(sc, Euler((math.radians(50), 0, math.radians(-40))), 3.0)
        mid = (lo + hi) / 2; L = hi.y - lo.y
        camera(sc, mid + Vector((-0.75 * L, 0.80 * L, 0.42 * L)) * (0.95 if nm == '34' else 0.98), mid, fov_y=42)
        views[nm] = shoot(W, H)
    # the left side, square on (what the shop's card and the menu show)
    sc = reset(900, 560); lo, hi = load(); sun(sc, Euler((math.radians(60), 0, math.radians(-90))), 3.0)
    mid = (lo + hi) / 2; L = hi.y - lo.y
    camera(sc, Vector((-3, mid.y, mid.z)), Vector((0, mid.y, mid.z)), ortho=max(L * 1.08, (hi.z - lo.z) * 1.08 * 900 / 560))
    views['front'] = shoot(900, 560)
    # from behind and above (the top and the back)
    sc = reset(900, 560); lo, hi = load(); sun(sc, Euler((math.radians(30), 0, math.radians(-30))), 3.0)
    mid = (lo + hi) / 2; L = hi.y - lo.y
    camera(sc, mid + Vector((-0.30 * L, -1.20 * L, 0.80 * L)), mid, fov_y=40)
    views['top'] = shoot(900, 560)
    # first person: the game's own rest pose, the camera's 70 deg, a 16:9 screen; _inhand is the screen's right part
    p, r, s = _knife_hold()
    rot = Matrix.Rotation(r[0], 4, 'X') @ Matrix.Rotation(r[1], 4, 'Y') @ Matrix.Rotation(r[2], 4, 'Z')
    at = C_ @ (Matrix.Translation(Vector(p)) @ rot @ Matrix.Scale(s, 4)) @ C_.inverted()
    sc = reset(1600, 900, 64); load(at); sun(sc, Euler((math.radians(35), 0, math.radians(20))), 3.0)
    camera(sc, Vector((0, 0, 0)), Vector((0, 1, 0)), fov_y=70)
    scr = shoot(1600, 900)
    views['screen'] = scr
    views['inhand'] = scr[0:560, 1600 - 900:1600].copy()        # (rows count from the bottom: the lower right)
    # (a check, not for the shop: the same view with a see-through box where the fist is, z -0.019 .. 0.079)
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    fb = bpy.context.active_object
    fb.matrix_world = at @ C_ @ Matrix.Translation(Vector((0.0, -0.004, 0.030))) @ Matrix.Diagonal(Vector((0.070, 0.075, 0.098, 1.0)))
    fm = bpy.data.materials.new('fist'); fm.use_nodes = True
    bs = fm.node_tree.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value = (0.85, 0.55, 0.40, 1); bs.inputs['Alpha'].default_value = 0.45
    fb.data.materials.append(fm)
    save(shoot(1600, 900)[0:560, 1600 - 900:1600].copy(), 'fist')
    for nm in ('34', 'front', 'inhand', 'card', 'top', 'screen'):
        save(views[nm], nm)
    top = np.concatenate([views['34'], views['inhand']], axis=1)
    bot = np.concatenate([views['front'], views['top']], axis=1)
    save(np.concatenate([bot, top], axis=0), 'previewcard')
    save(np.repeat(np.repeat(views['card'], 3, axis=0), 3, axis=1), 'cardx3')
    # a close look at the handle (the left side, a little above and behind)
    sc = reset(900, 560); lo, hi = load(); sun(sc, Euler((math.radians(50), 0, math.radians(-60))), 3.0)
    hcen = C_ @ Vector((0.0, 0.0, 0.005, 1.0)); hcen = Vector(hcen[:3])
    camera(sc, hcen + Vector((-0.16, -0.05, 0.07)), hcen, fov_y=40)
    save(shoot(900, 560), 'handle')
    if os.path.exists(tmp): os.remove(tmp)
    print('RENDERED', key, '->', out_dir)


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if argv and argv[0] == 'render':
        render(argv[1], argv[2])
    else:
        out_dir = argv[0] if argv else '.'
        os.makedirs(out_dir, exist_ok=True)
        g = snowman()
        path, lo, hi, tris, n = g.export(out_dir)
        for (node, slot), bm in sorted(g.pieces.items()):
            print('  PIECE %s__%s %d tris' % (node, slot, sum(len(f.verts) - 2 for f in bm.faces)))
        print('BUILT', KEY, tris, 'tris', n, 'pieces', 'lo', lo, 'hi', hi, '->', path)
