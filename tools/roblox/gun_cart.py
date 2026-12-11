# THE SHOPPING CART CANNON MIX (key 'cart'). Owner, 11 Dec 2026: "Do the joke guns in the mix look too" (main: wave 2,
# the gag launchers, each a believable object in the base guns' recipe). A home-built air cannon that fires shopping
# carts, built from one:
#   - a square galvanized sheet duct for a barrel (node body), its top rising 2.2 degrees to the mouth, a heavy charcoal
#     collar round the mouth; the bore as live's (a dark rounded square to a black floor, node bore) with the next cart
#     in it (node `load`: live's small cart, the same place, its origin at the muzzle);
#   - the cart's wire basket round it: six bright zinc uprights bent over both top corners, rails laid under them along
#     the sides and the top, over dark recesses let into the duct, so the cells read as open wire; one upright at the
#     hat seat's z, so a hat sits level on three;
#   - a charcoal clamp band behind the basket carrying the cart's push handle (node handle: two steel posts bending back
#     over the tank the way a cart's handle hangs behind its basket, square end caps, the violet grip bar) and, under it,
#     the fore grip (node fore: a clamp block, a rubber grip);
#   - a charcoal lip on the duct's end, a sheet-metal square-to-round reducer as it is made (flat triangles off the sides,
#     cones off the corners), a bolted pair of ring flanges, then the air tank (node body): darker painted grey, two
#     straps, a weld bead at its dished head, a tyre valve at the head's middle, a pressure gauge up on its left shoulder
#     on a short stem, its plain face (a needle, no marks) turned to the shooter's eye;
#   - two swivel castors under the mouth (node castor: plates, swivels, forks, axles, black tyres on grey hubs);
#   - the trigger housing under the tank, a rubber pistol grip (node grip), the guard, the trigger.
# Colours, two tones and one accent: galvanized and painted greys with charcoal; the handle's violet bar is the accent
# (live's). No text or logos. Same key, nodes, spots and load pivot as the live model; the hat seat is the basket's top
# wire at live's z.
# Wrap zones: A (normal) = the duct, the reducer, the tank; B (reverse) = the collar, bands, lip, flanges, straps, posts,
# caps, gauge case, grips, forks; N = the bore, the wires, the recesses, the handle's bar, tyres, hubs, the gauge's face
# and needle, the valve, the trigger and the loaded cart.
# (judges 11 Dec: round 1's grid fused onto a pale box read as "a radiator", its handle edge-on as "a gear stick", and
# first person as "the back of a camera")
#   blender -b --factory-startup -P tools/roblox/gun_cart.py -- <out_dir>
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import add
from gun_solid import live_spots
from gun_m4test import hs              # (the M4's helpers; importing it sets the phone knobs)
from gun_laser import rect
from gun_chicken import torus
import gunkit
from gun_batch_e import (cart_body, cart_colours, rr_pts, LOAD_K, BUMP, BY, ZM, ZF, HI, VI, RI, BODY, FRAME, DECK, VIOLET,
                         BLACK, HUB)
from gun_bowling import lathe, obj_bm, raked, tidy

H = 0.112                                # the barrel's half width (it is square)
HR = 0.03                                # its corners' round
RC = 0.072                               # the air chamber's radius
GZ, GY, GR = 0.036, -0.1382, -0.2        # the pistol grip's hand point and rake (live's grip spot)
FZ, FY, FR = -0.29, -0.1599, 0.07        # the fore grip's (live's fore spot)
CZ, CX = -0.53, 0.066                    # the castors: their axles' z, their x either side


def sq(h, r, m=3):
    """a rounded square's outline as sharp anchors (its rounds already drawn)"""
    return [(u, v, 0.0) for u, v in rr_pts(0.0, BY, h, h, r, m)]


def top(z):
    """the barrel's top: rising 2.2 degrees to the mouth (a cart basket's taper; the game tips the hats to it)"""
    return 0.104 + 0.014 * (-0.245 - z) / 0.365


def sec(z, d=0.0, r=HR):
    """the barrel's section at z, d out: sides and bottom straight, the top rising"""
    t, b = top(z) + d, BY - H - d
    return [(u, v, z) for u, v in rr_pts(0.0, (t + b) / 2, H + d, (t - b) / 2, r + d, 3)]


def loft2(a, b):
    """a closed solid between two sections of one point count, capped"""
    bm = bmesh.new()
    A = [bm.verts.new(K._P(*p)) for p in a]; B = [bm.verts.new(K._P(*p)) for p in b]
    m = len(A)
    for i in range(m): bm.faces.new((A[i], A[(i + 1) % m], B[(i + 1) % m], B[i]))
    bm.faces.new(A); bm.faces.new(list(reversed(B)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def lofts(secs):
    """a closed solid through sections of one point count (file frame), its ends capped"""
    bm = bmesh.new()
    R = [[bm.verts.new(K._P(*p)) for p in sc] for sc in secs]
    m = len(R[0])
    for A, B in zip(R, R[1:]):
        for i in range(m): bm.faces.new((A[i], A[(i + 1) % m], B[(i + 1) % m], B[i]))
    bm.faces.new(R[0]); bm.faces.new(list(reversed(R[-1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def ring(c, n, r, k=10, up=(0.0, 1.0, 0.0)):
    """k points round c (file frame) in the plane normal to n, radius r, the first toward up"""
    n = Vector(n).normalized(); u = Vector(up) - n * Vector(up).dot(n)
    if u.length < 1e-6: u = Vector((1.0, 0.0, 0.0)) - n * n.x
    u.normalize(); v = n.cross(u); c = Vector(c)
    return [tuple(c + (u * math.cos(2 * math.pi * i / k) + v * math.sin(2 * math.pi * i / k)) * r) for i in range(k)]


def tube(path, r, up, k=8, tip=0.0):
    """a round wire of radius r along an open path [(x, y, z)] (file frame); tip > 0 rounds its ends off"""
    P = [Vector(q) for q in path]
    secs = [ring(q, P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)], r, k, up) for i, q in enumerate(P)]
    if tip:
        t0, t1 = (P[1] - P[0]).normalized(), (P[-1] - P[-2]).normalized()
        secs = [ring(P[0] - t0 * tip, t0, r * 0.55, k, up)] + secs + [ring(P[-1] + t1 * tip, t1, r * 0.55, k, up)]
    return lofts(secs)


def hoop(z, off=0.002, yb=-0.086, seg=3):
    """a basket upright at z: up one side, over the top (both rounds), down the other, off the duct's face"""
    T, c, X = top(z), HR + off, H + off
    pts = [(-X, yb, z), (-X, T - HR, z)]
    pts += [(-(H - HR) + c * math.cos(math.pi - math.pi / 2 * j / seg), T - HR + c * math.sin(math.pi - math.pi / 2 * j / seg), z)
            for j in range(1, seg + 1)]
    pts += [((H - HR) + c * math.cos(math.pi / 2 - math.pi / 2 * j / seg), T - HR + c * math.sin(math.pi / 2 - math.pi / 2 * j / seg), z)
            for j in range(0, seg + 1)]
    return pts + [(X, yb, z)]


def rr_ray(cy, hu, hv, r, phi):
    """where the ray from (0, cy) at angle phi leaves a rounded rectangle (half sizes hu, hv, corners r)"""
    bx, by = hu - r, hv - r
    def sd(t):
        qx, qy = abs(t * math.cos(phi)) - bx, abs(t * math.sin(phi)) - by
        return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - r
    lo, hi = 0.0, 0.4
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if sd(mid) < 0 else (lo, mid)
    return lo * math.cos(phi), cy + lo * math.sin(phi)


def sq2round(z0, z1, cy, hu, hv, r, R, k=6):
    """a sheet-metal square-to-round transition as it is made: a flat triangle off each side of the rounded square (z0)
       and a cone off each corner, to a circle of radius R (z1) about the axis; every face is flat"""
    bm = bmesh.new()
    cs = [(hu - r, cy + hv - r), (-(hu - r), cy + hv - r), (-(hu - r), cy - hv + r), (hu - r, cy - hv + r)]
    a = lambda c, j: math.radians(90 * c + 90 * j / k)
    S = [[bm.verts.new(K._P(cx + r * math.cos(a(c, j)), cc + r * math.sin(a(c, j)), z0)) for j in range(k + 1)]
         for c, (cx, cc) in enumerate(cs)]
    O = [bm.verts.new(K._P(R * math.cos(a(0, i)), R * math.sin(a(0, i)), z1)) for i in range(4 * k)]
    o = lambda c, j: O[(c * k + j) % (4 * k)]
    for c in range(4):
        for j in range(k):
            bm.faces.new((S[c][j], S[c][j + 1], o(c, j + 1), o(c, j)))
        bm.faces.new((S[c][k], S[(c + 1) % 4][0], o(c + 1, 0)))
    bm.faces.new([v for c in range(4) for v in S[c]]); bm.faces.new(list(reversed(O)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def keep3(bm, pred):
    """a copy of bm holding only the faces whose middle (file frame x, y, z) passes pred"""
    b = bm.copy()
    dead = []
    for f in b.faces:
        c = f.calc_center_median()
        if not pred(c.x, c.z, -c.y): dead.append(f)
    bmesh.ops.delete(b, geom=dead, context='FACES')
    return b


def cart():
    key = 'cart'
    g = K.SolidGun('w_' + key)
    g.slot('body', '9a9fa5', 'p'); g.rough['body'] = 0.62             # (dull galvanized sheet: the duct, the reducer)
    g.slot('wire', 'babec3', 'p'); g.rough['wire'] = 0.52             # (the basket's bright zinc wire: satin, not mirror
                                                                       # metal, whose lit sides clipped to white slivers)
    g.slot('tank', '6f757d', 'p'); g.rough['tank'] = 0.5              # (the air tank's grey paint)
    g.slot('frame', '34373d', 'p'); g.rough['frame'] = 0.5            # (charcoal steel: collar, bands, flange, posts, forks)
    g.slot('dark', '2a2d33', 'p'); g.rough['dark'] = 0.7              # (the bore, the basket's recesses)
    g.slot('rubber', '1b1d20', 'r')                                    # (grips)
    g.slot('violet', VIOLET, 'p'); g.rough['violet'] = 0.45           # (the handle's plastic bar: the accent)
    g.slot('black', BLACK, 'r')                                        # (tyres, the bore's floor)
    g.slot('hub', HUB, 'p')                                            # (wheel hubs)
    g.slot('deck', DECK, 'p')                                          # (the loaded cart's floor)
    g.slot('face', 'd8d6cf', 'p')                                      # (the gauge's face)
    g.spots = live_spots(key)

    # ---------------------------------------------------------------- THE BARREL (node body) and THE BORE (node bore)
    # (a recess let into each side and the top, dark, under the basket's wires: the wires read as open wire)
    HOOPS = [-0.47 + 0.046 * k for k in range(-2, 4)]                  # (one at the hat seat's z: hats sit level on three)
    Z0, Z1 = HOOPS[0] + 0.003, HOOPS[-1] - 0.003                       # (the recesses' ends, under the end wires)
    collar = K.slab(sq(H + 0.014, HR + 0.012), 'xy', ZM - 0.012, -0.598)
    barrel = loft2(sec(-0.61), sec(-0.245))
    bore = K.slab([(u, v, 0.0) for u, v in rr_pts(0.0, BY, HI, VI, RI, 3)], 'xy', ZF, ZM - 0.05)
    recs = [K.slab(rect(Z0, Z1, -0.074, 0.059, 0.006), 'zy', H - 0.009, H + 0.02),
            K.slab(rect(Z0, Z1, -0.074, 0.059, 0.006), 'zy', -H - 0.02, -H + 0.009),
            loft2(*[[(-0.058, top(z) - 0.008, z), (0.058, top(z) - 0.008, z), (0.058, top(z) + 0.02, z), (-0.058, top(z) + 0.02, z)]
                    for z in (Z0, Z1)])]
    one = hs([collar, barrel], cuts=[bore] + recs, bevel=0.006, segs=2, cb=0.0025)
    in_bore = lambda x, y, z: abs(x) < HI + 0.0035 and abs(y - BY) < VI + 0.0035 and ZM - 0.008 < z < ZF + 0.0015
    floor = lambda x, y, z: in_bore(x, y, z) and z > ZF - 0.002 and abs(x) < HI - 0.004 and abs(y - BY) < VI - 0.004
    zr = lambda z: Z0 - 0.0035 < z < Z1 + 0.0035
    rec = lambda x, y, z: zr(z) and ((H - 0.0105 < abs(x) < H - 0.0004 and -0.0775 < y < 0.0625) or
                                     (abs(x) < 0.0615 and top(z) - 0.0095 < y < top(z) - 0.0004))
    add(g, 'bore_wzN__black', keep3(one, floor))
    add(g, 'bore_wzN__dark', keep3(one, lambda x, y, z: in_bore(x, y, z) and not floor(x, y, z)))
    add(g, 'body_wzB__frame', keep3(one, lambda x, y, z: not in_bore(x, y, z) and z < -0.5985))
    add(g, 'body_wzN__dark', keep3(one, lambda x, y, z: not in_bore(x, y, z) and z >= -0.5985 and rec(x, y, z)))
    add(g, 'body_wzA__body', keep3(one, lambda x, y, z: not in_bore(x, y, z) and z >= -0.5985 and not rec(x, y, z)))
    one.free()
    # the cart's wire basket: six uprights bent over the top (the end ones framing the recesses), rails along each side and
    # the top laid under them; loose rods of one colour, no union (a welded grid cost 6k tris at its crossings)
    for z in HOOPS:
        add(g, 'body_wzN__wire', tube(hoop(z), 0.0055, (0.0, 0.0, 1.0)))   # (flat ends: tapered ones read as spikes)
    ra, rb = Z0 - 0.009, Z1 + 0.009                                    # (the rails' ends let into the rims)
    for s_ in (-1, 1):
        for y in (-0.078, -0.031, 0.016, 0.063):
            add(g, 'body_wzN__wire', tube([(s_ * (H - 0.004), y, ra), (s_ * (H - 0.004), y, rb)], 0.005, (1.0, 0.0, 0.0)))
    for x in (-0.062, 0.0, 0.062):
        add(g, 'body_wzN__wire', tube([(x, top(ra) - 0.004, ra), (x, top(rb) - 0.004, rb)], 0.005, (1.0, 0.0, 0.0)))

    # ---------------------------------------------------------------- THE CLAMP BAND, THE HANDLE (node handle)
    band = loft2(sec(-0.318, 0.006), sec(-0.282, 0.006))
    add(g, 'body_wzB__frame', hs([band], cuts=[loft2(sec(-0.33, -0.004), sec(-0.27, -0.004))], bevel=0.003, segs=2, cb=0.0))
    # the push handle: two steel posts out of the band's top corners, bending back over the tank the way a cart's handle
    # hangs out behind its basket, a charcoal end cap on each, the violet grip bar between them
    hz, hy = -0.236, 0.193                                             # (the bar's axis)
    yb0 = top(-0.3) - 0.02
    for s_ in (-1, 1):
        post = [(-0.312, yb0, 0.0), (-0.312, 0.126, 0.014), (hz - 0.011, hy + 0.004, 0.004), (hz + 0.011, hy - 0.006, 0.004),
                (-0.29, 0.118, 0.008), (-0.29, yb0, 0.0)]
        add(g, 'handle_wzB__frame', hs([K.slab(post, 'zy', s_ * 0.105 - 0.011, s_ * 0.105 + 0.011)], bevel=0.004, segs=1, cb=0.0))
        add(g, 'handle_wzB__frame', hs([K.slab(rect(hz - 0.018, hz + 0.018, hy - 0.018, hy + 0.018, 0.006), 'zy',
                                               min(s_ * 0.091, s_ * 0.121), max(s_ * 0.091, s_ * 0.121))], bevel=0.004, segs=1, cb=0.0))
    add(g, 'handle_wzN__violet', lathe([(-0.093, 0), (-0.093, 0.0165), (0.093, 0.0165), (0.093, 0)], axis='x', y=hy, z=hz, sides=16))

    # ---------------------------------------------------------------- THE REDUCER, THE FLANGE, THE AIR TANK, THE GAUGE (node body)
    # a charcoal lip round the duct's end; a sheet-metal reducer, square to round; a bolted pair of ring flanges; the tank
    add(g, 'body_wzB__frame', hs([loft2(sec(-0.252, 0.005), sec(-0.238, 0.005))], bevel=0.0025, segs=1, cb=0.0))
    cy = (top(-0.2445) + BY - H) / 2
    red = sq2round(-0.2445, -0.196, cy, H, (top(-0.2445) - (BY - H)) / 2, HR, RC)
    add(g, 'body_wzA__tank', red)                                       # (the tank's grey: the wire box stays the light part)
    R = RC + 0.016                                                     # (the pair as one turning, a groove at their join)
    add(g, 'body_wzB__frame', lathe([(-0.2, 0), (-0.2, R - 0.0015), (-0.1985, R), (-0.1918, R), (-0.191, R - 0.003), (-0.1902, R),
                                     (-0.1835, R), (-0.182, R - 0.0015), (-0.182, 0)], sides=24))
    for k in range(6):
        f = math.radians(30 + 60 * k)
        add(g, 'body_wzB__frame', lathe([(-0.1825, 0), (-0.1825, 0.0065), (-0.1775, 0.0065), (-0.1762, 0.0045), (-0.1762, 0)],
                                        x=(RC + 0.008) * math.cos(f), y=(RC + 0.008) * math.sin(f), sides=6))
    # (the tank's dished head is the same grey turning, a weld bead at its seam, a tyre valve at its middle)
    add(g, 'body_wzA__tank', lathe([(-0.1825, 0), (-0.1825, RC), (0.032, RC), (0.042, RC - 0.003), (0.051, 0.06), (0.0575, 0.045),
                                    (0.0608, 0.026), (0.0614, 0.0)], sides=28))
    add(g, 'body_wzA__tank', lathe([(0.0298, RC - 0.001), (0.032, RC + 0.0024), (0.0342, RC - 0.001)], sides=24, closed=True))
    add(g, 'body_wzN__wire', lathe([(0.056, 0), (0.056, 0.006), (0.068, 0.006), (0.068, 0)], sides=10))
    add(g, 'body_wzN__black', lathe([(0.0675, 0), (0.0675, 0.0088), (0.0736, 0.0088), (0.0754, 0.0066), (0.0754, 0)], sides=12))
    for z in (-0.125, -0.005):                                         # (two straps)
        add(g, 'body_wzB__frame', lathe([(z - 0.012, RC - 0.002), (z - 0.012, RC + 0.005), (z + 0.012, RC + 0.005),
                                         (z + 0.012, RC - 0.002)], sides=24, closed=True))
    # the gauge up on the tank's left shoulder on a short stem, its face turned to the shooter's eye
    gn = Vector((-0.22, 0.21, 0.95)).normalized()
    rad = Vector((-math.sqrt(0.5), math.sqrt(0.5), 0.0))
    o = Vector((0.0, 0.0, -0.065))
    gc = o + rad * (RC + 0.032)
    add(g, 'body_wzB__frame', tube([tuple(o + rad * (RC - 0.004)), tuple(gc - gn * 0.004)], 0.0065, (0.0, 0.0, 1.0), k=10))
    add(g, 'body_wzA__tank', lofts([ring(o + rad * (RC - 0.003), rad, 0.011, 12), ring(o + rad * (RC + 0.004), rad, 0.011, 12)]))  # (the welded boss)
    add(g, 'body_wzB__frame', lofts([ring(o + rad * (RC + 0.009), rad, 0.0088, 6), ring(o + rad * (RC + 0.017), rad, 0.0088, 6)]))  # (a hex fitting)
    add(g, 'body_wzB__frame', hs([lofts([ring(gc - gn * 0.008, gn, 0.031, 18), ring(gc + gn * 0.006, gn, 0.031, 18)])],
                                 bevel=0.003, segs=2, cb=0.0))
    add(g, 'body_wzN__face', lofts([ring(gc + gn * 0.0055, gn, 0.0245, 20), ring(gc + gn * 0.0066, gn, 0.0245, 20)]))
    u = Vector((0.0, 1.0, 0.0)) - gn * gn.y; u.normalize(); v = gn.cross(u)
    d = (u * 0.8 + v * 0.6).normalized(); w = gn.cross(d)
    nd = [gc + gn * 0.0064 - d * 0.004 - w * 0.0022, gc + gn * 0.0064 + d * 0.019 - w * 0.0008,
          gc + gn * 0.0064 + d * 0.019 + w * 0.0008, gc + gn * 0.0064 - d * 0.004 + w * 0.0022]
    add(g, 'body_wzN__frame', lofts([[tuple(q) for q in nd], [tuple(q + gn * 0.0011) for q in nd]]))

    # ---------------------------------------------------------------- THE TRIGGER HOUSING, THE GRIP, THE GUARD, THE TRIGGER
    dy = GY - (-0.1099)                                                # (the Bowling Launcher's grip, set down to live's spot)
    add(g, 'body_wzB__frame', hs([K.slab(rect(-0.07, 0.058, -0.128, -0.05, 0.008), 'zy', -0.026, 0.026)], bevel=0.004, segs=2, cb=0.0))
    gr = raked(GZ, GY, GR)
    grip = [gr(-0.022, 0.05) + (0.0,), gr(0.025, 0.05) + (0.0,), gr(0.024, 0.032) + (0.004,), gr(0.027, -0.012),
            gr(0.026, -0.05), gr(0.023, -0.07) + (0.008,), gr(-0.021, -0.07) + (0.008,),
            gr(-0.0235, -0.056) + (0.003,), gr(-0.0185, -0.042) + (0.006,), gr(-0.0235, -0.028) + (0.003,),
            gr(-0.0185, -0.0145) + (0.006,), gr(-0.0235, -0.001) + (0.003,), gr(-0.0185, 0.0125) + (0.006,),
            gr(-0.023, 0.026) + (0.003,)]
    add(g, 'grip_wzB__rubber', hs([K.slab(grip, 'zy', -0.019, 0.019)], bevel=0.006, segs=2, cb=0.0))
    cap = [gr(-0.0225, -0.066) + (0.0,), gr(0.0245, -0.066) + (0.0,), gr(0.0245, -0.077) + (0.004,), gr(-0.0225, -0.077) + (0.004,)]
    add(g, 'grip_wzB__frame', hs([K.slab(cap, 'zy', -0.0205, 0.0205)], bevel=0.0025, cb=0.0))
    add(g, 'grip_wzB__frame', hs([K.slab(rect(-0.05, 0.03, -0.145 + dy, -0.09 + dy, 0.017), 'zy', -0.0155, 0.0155)],
                                 cuts=[K.slab(rect(-0.036, 0.07, -0.13 + dy, -0.07 + dy, 0.01), 'zy', -0.024, 0.024)], bevel=0.003, segs=2, cb=0.0))
    blade = [(-0.0578, -0.04, 0.0), (-0.0598, -0.05), (-0.059, -0.06), (-0.0552, -0.0695), (-0.049, -0.0703, 0.0015),
             (-0.0494, -0.0655), (-0.051, -0.0595), (-0.051, -0.05), (-0.0493, -0.04, 0.0)]
    blade = [((p[0] + 0.0542) * 1.7 - 0.006, p[1] - 0.057 + dy) + tuple(p[2:]) for p in blade]   # (the Tennis Launcher's blade)
    add(g, 'trigger_wzN__frame', hs([K.slab(blade, 'zy', -0.0095, 0.0095)], bevel=0.0022, cb=0.0))

    # ---------------------------------------------------------------- THE FORE GRIP (node fore): a clamp block under the band
    add(g, 'fore_wzB__frame', hs([K.slab(rect(FZ - 0.03, FZ + 0.03, -0.132, -0.1, 0.007), 'zy', -0.024, 0.024)],
                                 bevel=0.004, segs=2, cb=0.0))
    fr = raked(FZ, FY, FR)
    fore = [fr(-0.02, 0.04) + (0.0,), fr(0.021, 0.04) + (0.0,), fr(0.022, 0.0), fr(0.02, -0.05) + (0.008,),
            fr(-0.018, -0.05) + (0.008,), fr(-0.0215, -0.036) + (0.003,), fr(-0.0165, -0.022) + (0.006,),
            fr(-0.0215, -0.008) + (0.003,), fr(-0.0165, 0.006) + (0.006,), fr(-0.0215, 0.02) + (0.003,),
            fr(-0.018, 0.032) + (0.004,)]
    add(g, 'fore_wzB__rubber', hs([K.slab(fore, 'zy', -0.019, 0.019)], bevel=0.006, segs=2, cb=0.0))

    # ---------------------------------------------------------------- THE CASTORS (node castor) under the mouth
    yb = BY - H
    ya = yb - 0.056                                                    # (the axles)
    for s in (-1, 1):
        cx = s * CX
        add(g, 'castor_wzB__frame', hs([K.slab(rect(CZ - 0.024, CZ + 0.024, yb - 0.006, yb + 0.004, 0.0), 'zy', cx - 0.026, cx + 0.026)],
                                       bevel=0.0025, cb=0.0))         # (the plate)
        add(g, 'castor_wzB__frame', hs([K.slab(rect(CZ - 0.012, CZ + 0.012, yb - 0.017, yb - 0.005, 0.004), 'zy', cx - 0.012, cx + 0.012)],
                                       bevel=0.003, cb=0.0))           # (the swivel block)
        fork = [(cx - 0.02, ya - 0.008, 0.004), (cx - 0.02, yb - 0.02, 0.003), (cx + 0.02, yb - 0.02, 0.003), (cx + 0.02, ya - 0.008, 0.004),
                (cx + 0.0128, ya - 0.008, 0.002), (cx + 0.0128, yb - 0.026, 0.002), (cx - 0.0128, yb - 0.026, 0.002),
                (cx - 0.0128, ya - 0.008, 0.002)]
        add(g, 'castor_wzB__frame', hs([K.slab(fork, 'xy', CZ - 0.012, CZ + 0.012)], bevel=0.002, cb=0.0))
        add(g, 'castor_wzB__frame', lathe([(cx - 0.024, 0), (cx - 0.024, 0.0055), (cx + 0.024, 0.0055), (cx + 0.024, 0)],
                                          axis='x', y=ya, z=CZ, sides=8))
        add(g, 'castor_wzN__black', lathe([(cx - 0.0105, 0.0175), (cx - 0.0105, 0.027), (cx - 0.0085, 0.0315), (cx + 0.0085, 0.0315),
                                           (cx + 0.0105, 0.027), (cx + 0.0105, 0.0175)], axis='x', y=ya, z=CZ, sides=18, closed=True))
        add(g, 'castor_wzN__hub', lathe([(cx - 0.0095, 0), (cx - 0.0095, 0.0185), (cx + 0.0095, 0.0185), (cx + 0.0095, 0)],
                                        axis='x', y=ya, z=CZ, sides=18))

    # ---------------------------------------------------------------- THE LOADED CART (node load): live's, live's place
    gunkit.use_style('B')
    k = LOAD_K
    T = Vector((0.0, BY - VI - 0.0004, ZM - 0.08 - k * (BUMP[0][0][2] - BUMP[1])))
    Mb = Matrix.Translation(gunkit.P(*T)) @ Matrix.Scale(k, 4)
    before = set(o.name for o in bpy.data.objects)
    for slot_, objs in cart_colours(cart_body(False)[0], wheels_in=True).items():
        for o in objs:
            o.data.transform(Mb)
            add(g, 'load_wzN__' + slot_, obj_bm(o))
    tidy(before)
    g.origins['load'] = (0.0, BY, ZM)
    g.hat = ((0.0, round(top(-0.47) + 0.0075, 4), -0.47), 0.14)        # (the basket's top wire at live's z)
    return g


BUILD = {'cart': cart}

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
