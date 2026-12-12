# THE MINI GRENADE (w_pj_minigren), the Bowling Ball Launcher's cluster bomblet. Weapon ideas via guns-remodel, 12 Dec
# 2026: the launcher's ball shatters into about five of these. Built in the MIX recipe (a believable object, chunky
# structure, calm greys, one accent):
#   - a round body 175 mm across, calm dark metal, with a raised band round its equator in the launcher ball's blue
#     (BALL_C, the ball's own calm paint of 6b7bff), chamfered, 4.5 mm proud; a filler plug under it;
#   - the ball's finger grip on the front of the upper body: two finger holes 17 mm across side by side and the thumb
#     hole (19 mm) under them (the launcher ball's own grip, scaled), 12 mm deep, their rims rounded, their insides the ball's hole black (a piece of the ball);
#   - on top a steel collar over the fuse well and the fuse head, the spoon (lever) over the fuse's top and down the
#     body's right side, a strap 30 mm wide lying on the curve all the way down to its end 6 mm above the band;
#   - the safety pin through the fuse head and the spoon's ear, its pull ring hanging from the pin's left end and
#     resting on the body.
# No text, digits or logos.
# CONTRACT (the w_pj_* kit projectiles'): metres, gunkit's frame (x right, y up, z back), the fuse up (+y), kind 'proj',
# origin at the middle of the model's box. Spots: centre (0, 0, 0). One node, gren: body zone A (a wrap may take it),
# the band, the holes' black and the steel zone N.
#   blender -b --factory-startup -P tools/roblox/gun_minigren.py -- <out_dir>
import bpy, bmesh, sys, os, math, json
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import add
from gun_m4test import hs              # (the M4's helpers; importing it sets the phone knobs)
from gun_chicken import torus
from gun_optics import cyl
from gun_batch_d import BALL_C, BLACK as HOLE_BLACK
from gun_cartrocket import ProjGun

R = 0.0875                               # the body's radius
RW = 0.029                               # the fuse well's opening (under the collar)
CR, FR = 0.033, 0.0235                   # the collar's and the fuse head's radii (a third of the body across: it reads)
YW = math.sqrt(R * R - RW * RW)          # the well's rim height
YP = R + 0.021                           # the pin's height
T = 0.0065                               # the spoon's thickness
# the grip (elevation, azimuth from -z toward +x, the hole's radius): fingers up and side by side, the thumb under them
GRIP = ((54.0, -14.0, 0.0085), (54.0, 14.0, 0.0085), (23.0, 0.0, 0.0095))


def lathe_y(prof, sides=24, closed=False, x=0.0, z=0.0):
    """a solid of revolution about the y line through (x, z): prof [(y, radius)], a radius of 0 a pole; smooth shaded"""
    bm = bmesh.new()
    loops = []
    for y, r in prof:
        if r <= 1e-9: loops.append([bm.verts.new(K._P(x, y, z))])
        else: loops.append([bm.verts.new(K._P(x + r * math.cos(2 * math.pi * i / sides), y, z + r * math.sin(2 * math.pi * i / sides)))
                            for i in range(sides)])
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
    K._shade(bm, 50.0)
    return bm


def strap(path, t, z0, z1):
    """a flat strap t thick along path [(x, y)] (its centre line), from z0 to z1: an 'xy' slab, its outline offset
       either side of the path"""
    out, inn = [], []
    n = len(path)
    for i in range(n):
        p = Vector(path[i])
        d = (Vector(path[min(i + 1, n - 1)]) - Vector(path[max(i - 1, 0)])).normalized()
        nm = Vector((-d.y, d.x))
        out.append(p + nm * t / 2); inn.append(p - nm * t / 2)
    return K.slab([(v.x, v.y, 0.0) for v in out + inn[::-1]], 'xy', z0, z1)


def minigren():
    g = ProjGun('w_pj_minigren')
    g.slot('body', '3a3d42', 'p'); g.rough['body'] = 0.6             # (calm dark metal, painted)
    g.slot('band', BALL_C, 'p'); g.rough['band'] = 0.45              # (the launcher ball's blue: the accent)
    g.slot('steel', '7d8288', 'm'); g.rough['steel'] = 0.42          # (bare steel: collar, fuse, spoon, pin, ring, plug)
    g.slot('black', HOLE_BLACK, 'p')                                 # (inside the finger holes, as the ball's)
    # the body's upper half: an icosphere (no poles to pinch round the holes, as the ball), cut flat over the fuse well
    # (the collar covers its rim) and 4 mm under the equator (the band covers it), the three grip holes taken out, their
    # rims rounded; the holes' walls and floors split off black. Its lower half: a smooth lathe (24 sides, 12 degree
    # rings) closed 4 mm over the equator, the two halves overlapping inside the band
    sph = bmesh.new(); bmesh.ops.create_icosphere(sph, subdivisions=3, radius=R)
    cuts = [cyl((0.0, YW, 0.0), (0.0, R + 0.03, 0.0), 0.05, k=16, up=(0.0, 0.0, 1.0))]
    for el, az, r in GRIP:
        e, a = math.radians(el), math.radians(az)
        d = Vector((math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e)))
        cuts.append(cyl(tuple(d * (R + 0.02)), tuple(d * (R - 0.012)), r, k=16, up=(1.0, 0.0, 0.0)))
    body = K.merge([sph], cuts=cuts, bevel=0.0, cut_bevel=0.0015, cut_segs=2)
    # (the bottom cut a plain bisect and one cap face: hidden in the band, it needs no rounding)
    bmesh.ops.bisect_plane(body, geom=body.verts[:] + body.edges[:] + body.faces[:], dist=1e-6,
                           plane_co=K._P(0.0, -0.004, 0.0), plane_no=(0.0, 0.0, 1.0), clear_inner=True)
    bmesh.ops.holes_fill(body, edges=[e for e in body.edges if e.is_boundary], sides=0)
    bmesh.ops.recalc_face_normals(body, faces=body.faces)
    K._shade(body, 50.0)
    inside = lambda f: f.calc_center_median().length < R - 0.0016 and 0.01 < f.calc_center_median().z < YW - 0.003
    for piece, keep in (('gren_wzA__body', False), ('gren_wzN__black', True)):
        b = body.copy()
        bmesh.ops.delete(b, geom=[f for f in b.faces if inside(f) != keep], context='FACES')
        add(g, piece, b)
    body.free()
    prof = [(-R, 0.0)] + [(R * math.sin(math.radians(a)), R * math.cos(math.radians(a))) for a in range(-78, 0, 12)]
    add(g, 'gren_wzA__body', lathe_y(prof + [(0.004, math.sqrt(R * R - 0.004 ** 2)), (0.004, 0.0)]))
    # the band round the equator: 26 mm tall, 4.5 mm proud, chamfered, its inner face buried in the body
    add(g, 'gren_wzN__band', lathe_y([(-0.013, R - 0.003), (-0.013, R + 0.002), (-0.0105, R + 0.0045), (0.0105, R + 0.0045),
                                      (0.013, R + 0.002), (0.013, R - 0.003)], closed=True))
    # the filler plug under it
    add(g, 'gren_wzN__steel', lathe_y([(-R - 0.004, 0.0), (-R - 0.004, 0.0145), (-R - 0.0025, 0.016), (-R + 0.008, 0.016), (-R + 0.008, 0.0)],
                                      sides=16))
    # the collar over the well and the fuse head on it
    add(g, 'gren_wzN__steel', lathe_y([(YW - 0.004, 0.0), (YW - 0.004, CR), (R + 0.004, CR), (R + 0.007, CR - 0.003), (R + 0.007, 0.0)],
                                      sides=20))
    add(g, 'gren_wzN__steel', lathe_y([(R + 0.006, 0.0), (R + 0.006, FR), (R + 0.031, FR), (R + 0.035, FR - 0.004), (R + 0.035, 0.0)],
                                      sides=20))
    # the spoon: over the fuse's top (its underside on it), its ear down past the pin, then down the right side lying on
    # the body (its inside face 0.8 mm in at the middle, the curve's own sag at its edges) to its end above the band
    yt = R + 0.035 + T / 2 - 0.0005
    path = [(-0.008, yt), (FR - 0.003, yt), (FR + 0.0065, yt - 0.009), (CR + 0.0035, R + 0.01)]
    for a in (64, 55, 46, 37, 28, 20, 12):
        path.append(((R + T / 2 - 0.0008) * math.cos(math.radians(a)), (R + T / 2 - 0.0008) * math.sin(math.radians(a))))
    add(g, 'gren_wzN__steel', hs([strap(path, T, -0.015, 0.015)], bevel=0.002, segs=1, cb=0.0))
    # the pin through the fuse head and the spoon's ear; its ring hangs from the left end, resting on the body: the ring's
    # centre line runs through the pin's end (P) and a point on the body (Q) a diameter below it
    rr, wr = 0.021, 0.0042
    P = Vector((-FR - 0.011, YP))
    add(g, 'gren_wzN__steel', cyl((P.x, YP, 0.0), (CR + 0.0075, YP, 0.0), 0.0036, k=10, up=(0.0, 0.0, 1.0)))
    lo, hi = 30.0, 80.0                                                # (the body point's angle from the equator, left side)
    for _ in range(40):
        a = (lo + hi) / 2
        Q = Vector((-(R + wr - 0.0007) * math.cos(math.radians(a)), (R + wr - 0.0007) * math.sin(math.radians(a))))
        if (P - Q).length > 2 * rr: lo = a
        else: hi = a
    C = (P + Q) / 2
    d = (Q - P).normalized()
    add(g, 'gren_wzN__steel', torus((C.x, C.y, 0.0), (d.y, -d.x, 0.0), rr, wr, n=16, m=6))
    # the origin at the box's middle
    lo3, hi3 = g.bounds()
    c = [(a + b) / 2 for a, b in zip(lo3, hi3)]
    M = Matrix.Translation(-K._P(*c))
    for bm in g.pieces.values(): bm.transform(M)
    g.spots = {'centre': (0.0, 0.0, 0.0)}
    g.origins = {}
    return g


BUILD = {'pj_minigren': minigren}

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
