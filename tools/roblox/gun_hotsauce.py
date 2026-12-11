# THE HOT SAUCE MIX (key 'cig'). Owner, 11 Dec 2026: "Do the joke guns in the mix look too" (main: wave 2, the gag
# launchers, each a believable object in the base guns' recipe). A real hot sauce bottle, the classic tall "woozy":
#   - glossy clear glass: a round body, a long sloping shoulder into a slim neck with its bead ring, the finish under the
#     cap; a rounded heel, a 5 mm thick base;
#   - the sauce inside following the glass's inner wall, filled up the shoulder into the neck to a flat level 11 mm under
#     the bead (the neck above it empty glass), as a real bottle is filled;
#   - a plain cream paper label hugging the glass (no text, its end lapped underneath), a low-relief red chili with a
#     green stem printed on it each side, turned 25 deg up toward the eye (geometry in flat colours: main, 11 Dec: a
#     plain pepper shape is not a logo, and it says hot sauce);
#   - a black 24 mm screw cap with 16 ribs (node `tip`, the live pivot at its top).
# Colours, two tones and one accent: cream label, black cap, the sauce's red (the pepper red with its green stem). The
# glass is a dark grey-green at alpha 0.25 and glossy (GlassGun): its edges show and the sauce stays red behind it.
# No text or logos. Same key, nodes, spots, pivot and hat seat as the live model. Judges round 2: all GO.
# Wrap zones: A (normal) = the label; B (reverse) = the sauce and the cap; N = the glass and the chili.
#   blender -b --factory-startup -P tools/roblox/gun_hotsauce.py -- <out_dir>
import bpy, bmesh, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import add
from gunkit import P as _P
from gun_solid import live_spots
from gun_m4test import hs                # (the M4's helpers; importing it sets the phone knobs)

TIP = -0.118                             # the cap's top (the live muzzle and tip pivot)


def lathe(prof, sides=48, closed=False):
    """a solid of revolution about the bottle's axis (z through x 0, y 0), exact sides, smooth shaded"""
    bm = K.lathe(prof, sides=sides, closed=closed)
    K._shade(bm, 50.0)
    return bm


def knurl(r_out, r_in, n):
    """a knurled outline: n flat ribs r_out round, their gaps r_in (4 points a rib), as (x, y)"""
    pts = []
    for k in range(n):
        a0 = 2 * math.pi * k / n
        for f, r in ((0.0, r_in), (0.12, r_out), (0.5, r_out), (0.62, r_in)):
            a = a0 + 2 * math.pi * f / n
            pts.append((r * math.cos(a), r * math.sin(a)))
    return pts


def loft(rings):
    """rings [(z, [(x, y)...])] (the same count each) -> a closed bm, its ends fans round the axis"""
    bm = bmesh.new()
    loops = [[bm.verts.new(_P(x, y, z)) for x, y in pts] for z, pts in rings]
    m = len(loops[0])
    for A, B in zip(loops, loops[1:]):
        for i in range(m): bm.faces.new((A[i], A[(i + 1) % m], B[(i + 1) % m], B[i]))
    for L, (z, pts) in ((loops[0], rings[0]), (loops[-1], rings[-1])):
        c = bm.verts.new(_P(0.0, 0.0, z))
        for i in range(m): bm.faces.new((c, L[i], L[(i + 1) % m]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K._shade(bm, 40.0)
    return bm


def spline(pts, k=6):
    """a closed Catmull-Rom curve through pts (z, y), k points a span"""
    out, m = [], len(pts)
    for i in range(m):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % m], pts[(i + 2) % m]
        for j in range(k):
            t = j / k
            out.append(tuple(0.5 * (2 * p1[c] + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t * t
                                    + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t ** 3) for c in (0, 1)))
    return out


def xprism(pts, x0, x1):
    """an outline (z, y) pushed along x from x0 to x1, its exact points kept, the caps fans round the middle"""
    bm = bmesh.new()
    m = len(pts)
    A = [bm.verts.new(_P(x0, y, z)) for z, y in pts]
    B = [bm.verts.new(_P(x1, y, z)) for z, y in pts]
    for i in range(m): bm.faces.new((A[i], A[(i + 1) % m], B[(i + 1) % m], B[i]))
    for L, x in ((A, x0), (B, x1)):
        c = bm.verts.new(_P(x, sum(p[1] for p in pts) / m, sum(p[0] for p in pts) / m))
        for i in range(m): bm.faces.new((c, L[i], L[(i + 1) % m]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def shell(r0, r1, z0=-0.01, z1=0.075):
    """the cutters that keep a raised piece between radius r0 and r1 round the bottle: a core and an outer sleeve"""
    return [K.lathe([(z0, 0), (z0, r0), (z1, r0), (z1, 0)], sides=96),
            K.lathe([(z0, r1), (z1, r1), (z1, 0.06), (z0, 0.06)], sides=96, closed=True)]


class GlassGun(K.SolidGun):
    """SolidGun, its glass slots shaded glossy too (SolidGun only sets the roughness of m/s/p/r slots: glass kept the
       base 0.75 and read frosted)"""
    def to_scene(self, *a, **kw):
        objs = super().to_scene(*a, **kw)
        for o in objs:
            for m in getattr(o.data, 'materials', []):
                if m and self.slots.get(m.name, {}).get('kind') == 'g':
                    m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = self.rough.get(m.name, 0.05)
        return objs


def spin(bm, a):
    """turn a piece about the bottle's axis (the weapon frame's z) by a radians, x toward y"""
    c, s_ = math.cos(a), math.sin(a)
    for v in bm.verts:
        x, y = v.co.x, v.co.z                          # (Blender (x, -z, y): the frame's x and y)
        v.co.x, v.co.z = x * c - y * s_, x * s_ + y * c
    return bm


def zprism(pts, z0, z1):
    """an outline (x, y) pushed along z from z0 to z1, fan caps"""
    bm = bmesh.new()
    m = len(pts)
    A = [bm.verts.new(_P(x, y, z0)) for x, y in pts]
    B = [bm.verts.new(_P(x, y, z1)) for x, y in pts]
    for i in range(m): bm.faces.new((A[i], A[(i + 1) % m], B[(i + 1) % m], B[i]))
    for L, z in ((A, z0), (B, z1)):
        c = bm.verts.new(_P(sum(p[0] for p in pts) / m, sum(p[1] for p in pts) / m, z))
        for i in range(m): bm.faces.new((c, L[i], L[(i + 1) % m]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def cig():
    key = 'cig'
    g = GlassGun('w_' + key)
    g.slot('glass', '6f7f7a', 'g', 0.25); g.rough['glass'] = 0.04    # (clear glass, glossy: a dark grey-green cast, so its edges show and the sauce stays red behind it)
    g.slot('sauce', 'c43a1e', 'p'); g.rough['sauce'] = 0.45           # (the sauce: an orange-red; the shine is the glass's)
    g.slot('label', 'e3dac4', 'p'); g.rough['label'] = 0.75           # (paper)
    g.slot('cap', '1e2024', 'p'); g.rough['cap'] = 0.5
    g.slot('chili', 'b8352a', 'p'); g.rough['chili'] = 0.4            # (the raised pepper on the label)
    g.slot('green', '4a7a3c', 'p'); g.rough['green'] = 0.5            # (its stem)
    g.spots = live_spots(key)
    g.origins['tip'] = (0.0, 0.0, TIP)                                 # (the live pivot)

    # ---------------------------------------------------------------- THE BOTTLE (node bottle): clear glass
    prof = [(-0.1115, 0), (-0.1115, 0.0098), (-0.1103, 0.0106), (-0.1018, 0.0106),   # (the finish, under the cap)
            (-0.1012, 0.0131), (-0.0974, 0.0131), (-0.0966, 0.0108),                 # (the neck's bead ring)
            (-0.076, 0.0108), (-0.07, 0.0118), (-0.062, 0.0138), (-0.054, 0.0163),   # (the slim neck, the long shoulder)
            (-0.047, 0.0186), (-0.041, 0.0202), (-0.036, 0.021),
            (0.084, 0.021), (0.0875, 0.0198), (0.0892, 0.0175), (0.0895, 0.0155), (0.0895, 0)]   # (the body, the heel)
    add(g, 'bottle_wzN__glass', lathe(prof, sides=48))
    # ---------------------------------------------------------------- THE SAUCE (node sauce): the glass's inside
    # (1.5 mm walls, 1.4 mm in the neck, a 5 mm thick base), filled up the shoulder into the neck to a flat top 11 mm
    # under the bead, as a real bottle is filled
    FILL = -0.087
    add(g, 'sauce_wzB__sauce', lathe([(0.0845, 0), (0.0845, 0.0162), (0.0838, 0.0182), (0.0822, 0.0192), (0.08, 0.0195),
                                      (-0.036, 0.0195), (-0.041, 0.0187), (-0.047, 0.0171), (-0.054, 0.0148), (-0.062, 0.0123),
                                      (-0.07, 0.0103), (-0.076, 0.0094), (FILL, 0.0094), (FILL, 0)], sides=40))
    # ---------------------------------------------------------------- THE LABEL (node label): a paper wrap 0.4 mm proud
    Z0, Z1 = -0.002, 0.062                                     # (64 mm: the red shows above and below it)
    paper = K.lathe([(Z0, 0.0207), (Z1, 0.0207), (Z1, 0.0211), (Z1 - 0.0003, 0.0213), (Z0 + 0.0003, 0.0213), (Z0, 0.0211)],
                    sides=64, closed=True)
    arc = lambda r, a0, a1, n: [(r * math.cos(a0 + (a1 - a0) * k / n), r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
    lap = zprism(arc(0.02148, math.radians(-100), math.radians(-86), 4) + arc(0.0211, math.radians(-86), math.radians(-100), 4),
                 Z0 + 0.0002, Z1 - 0.0002)             # (the paper's end lapped over itself, underneath)
    bm = hs([paper, lap], cuts=[], bevel=0.0, cb=0.0); K._shade(bm, 50.0)
    add(g, 'label_wzA__label', bm)
    # ---------------------------------------------------------------- THE CHILI (node chili): a raised pepper each side
    # (main, 11 Dec: a plain pepper shape in flat colours, no words or badge. A printed label's low relief: the pepper
    # 0.5 mm proud of the paper, its stem 0.8 mm, all inside the label's outline, each turned 25 deg up off the side
    # toward the eye (first person sees the left side))
    ZC, SC = (Z0 + Z1) / 2, 0.88
    pep = spline([(ZC - 0.0215, 0.002), (ZC - 0.019, 0.0085), (ZC - 0.008, 0.0095), (ZC + 0.004, 0.0065), (ZC + 0.013, 0.001),
                  (ZC + 0.019, -0.0045), (ZC + 0.0225, -0.0105), (ZC + 0.0145, -0.0075), (ZC + 0.005, -0.0052),
                  (ZC - 0.005, -0.0042), (ZC - 0.014, -0.0042), (ZC - 0.0195, -0.0025)])
    calyx = spline([(ZC - 0.0225, -0.0035), (ZC - 0.0158, -0.0045), (ZC - 0.0148, 0.003), (ZC - 0.0158, 0.0105),
                    (ZC - 0.0225, 0.0115), (ZC - 0.024, 0.004)], k=4)
    stalk = spline([(ZC - 0.0222, 0.0052), (ZC - 0.0262, 0.0072), (ZC - 0.0287, 0.0104), (ZC - 0.0272, 0.0121),
                    (ZC - 0.0248, 0.0094), (ZC - 0.0218, 0.0084)], k=3)
    fit = lambda pts: [(ZC + (z - ZC) * SC, y * SC) for z, y in pts]
    pep, calyx, stalk = fit(pep), fit(calyx), fit(stalk)
    for sx in (-1, 1):
        xs = sorted((sx * 0.006, sx * 0.03))
        add(g, 'chili_wzN__chili', spin(hs([xprism(pep, *xs)], cuts=shell(0.0211, 0.0218), bevel=0.0002, cb=0.0), sx * math.radians(25)))
        add(g, 'chili_wzN__green', spin(hs([xprism(calyx, *xs), xprism(stalk, *xs)], cuts=shell(0.0212, 0.0221), bevel=0.0002, cb=0.0),
                                        sx * math.radians(25)))

    # ---------------------------------------------------------------- THE CAP (node tip): a knurled screw cap
    KN = knurl(0.0128, 0.0118, 16)
    scale = lambda pts, s: [(x * s, y * s) for x, y in pts]
    add(g, 'tip_wzB__cap', loft([(-0.104, scale(KN, 0.96)), (-0.1047, KN), (-0.1142, KN), (-0.1156, scale(KN, 0.965)),
                                 (-0.117, scale(KN, 0.92)), (-0.1177, scale(KN, 0.86)), (TIP, scale(KN, 0.78))]))
    return g


BUILD = {'cig': cig}

if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out_dir = argv[0] if argv else '.'
    os.makedirs(out_dir, exist_ok=True)
    for key in argv[1:] or list(BUILD):
        g = BUILD[key]()
        path, lo, hi, tris, n = g.export(out_dir)
        for (node, slot), bm in sorted(g.pieces.items()):
            print('  PIECE %s__%s %d tris' % (node, slot, sum(len(f.verts) - 2 for f in bm.faces)))
        print('BUILT', key, tris, 'tris', n, 'pieces', 'lo', lo, 'hi', hi, '->', path)
