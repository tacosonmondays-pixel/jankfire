# THE ROCKET CART (w_pj_cartrocket), the Shopping Cart Cannon's sky shot. Owner, 12 Dec 2026 (via the cart session and
# guns-remodel): fired up at the sky, the cannon shoots a mini cart with rockets strapped on; it starts small and slow,
# grows and speeds up as it flies, and homes in on someone (the game scales it 0.45x .. 1.0x). Ground shots stay w_pj_cart.
# Built in the MIX recipe (the base guns' and the MIX cart cannon's: a believable object, chunky structure, calm greys,
# one accent):
#   - a shopping cart's wire basket, tapered as a cart's (wider and longer at the top, the front leaning forward): a
#     thick zinc rim, a bottom frame, few fat uprights round all four walls (6 a side, 4 across), two rails inside them,
#     a wire floor; round 8-sided rods, smooth shaded (22 mm, the rim 32 mm), loose rods of one colour, no union;
#   - a charcoal chassis (38 mm tube): a tapered base loop (the front castors 20 % closer) with a four-bar tray, on four
#     swivel castors (plate, swivel, the fork's crown over the tyre, axle, black tyre on a grey hub); two front struts up
#     to the basket's bottom; two rear legs raked back 13 degrees behind the back wall to the push handle (charcoal end
#     caps, the violet grip bar 8 cm over and 16 cm behind the rim), each tied to the basket by two brackets; a violet
#     bumper sleeve on the rim's front: the accent, as w_pj_cart's;
#   - two rockets strapped along the basket's sides, noses a little past the basket's front: dark steel tubes 120 mm
#     across, galvanized ogive noses, four big swept fins (an X set behind the back wall, clear of the legs), a galvanized
#     tail collar, a burnt-steel bell 1.2 tubes across with a rolled lip and a near-black throat 65 mm inside; two straps
#     each, looped round the rocket and in over the basket's upper rail, a charcoal buckle outside, a charcoal saddle
#     under each;
#   - on each bell's lip a thin near-black ring, its own node: Exhaust_L (left, -x) and Exhaust_R (right, +x), 2 mm
#     deep and centred on the mouth's plane, so its box middle, its pivot and the mouth's centre are one point (the game
#     hangs the flame and smoke trail there).
# (critics 12 Dec: round 1 7/10 twice (thin wire, small rockets, flat nozzles, straps that didn't strap, a hand-truck
# handle); round 2 8/10 GO twice; round 3 their polish: round wire, bigger fins, the recessed throat)
# THE PLAIN CART (w_pj_cart, key pj_cart, 12 Dec, for the cannon's ground shot so both carts match): cart() below, the
# same basket and chassis without the rockets, in CartServer's fixed 0.6 x 1.0 x 0.95 box, its origin on the floor and
# its four wheels nodes of their own (the live cart's contract; see cart()). Critics: 8/10 GO twice.
# CONTRACT (the w_pj_* kit projectiles'): metres, gunkit's frame (x right, y up, z back), the nose toward -z, kind
# 'proj', origin at the middle of the model's box. Spots: centre (0, 0, 0), nose (the rockets' tips' line on the middle,
# the front-most point), ride (the basket floor's middle, its top), exhaust_l / exhaust_r (the mouths' centres, also
# the two Exhaust nodes' pivots). No hat. No text or logos.
# Colours: zinc wire, galvanized grey (noses, fins), dark steel tubes, charcoal chassis, a burnt-steel nozzle, the violet
# bar and bumper (the accent); black rubber tyres (kind 'r').
# Zones: A (normal) = the basket, the rocket tubes; B (reverse) = the chassis, legs, castors, saddles, noses, fins,
# nozzles, buckles; N = the bumper, the bar, tyres, hubs, straps, the throats and the exhaust rings.
#   blender -b --factory-startup -P tools/roblox/gun_cartrocket.py -- <out_dir>
import bpy, bmesh, sys, os, math, json
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import add
from gun_m4test import hs              # (the M4's helpers; importing it sets the phone knobs)
from gun_laser import rect
from gun_bowling import lathe
from gun_cart import ring, tube, lofts
from gun_batch_e import rr_pts, round_poly, VIOLET, BLACK, HUB

# ---------------------------------------------------------------- the basket (built with y 0 on the floor; centred last)
YB, YT = 0.44, 0.86                      # the bottom frame's and the rim's heights
BOT = (0.215, -0.35, 0.28, 0.03)         # the bottom: half width, front z, back z, corner round
TOP = (0.265, -0.45, 0.32, 0.035)        # the rim
RW, RL, RR, RF = 0.011, 0.0095, 0.016, 0.0125   # uprights, rails, rim, bottom frame and corner posts (radii: chunky)
RAILS = (0.36, 0.69)                     # the two rails' height fractions (inside the uprights)
RAIL_IN = RW + RL - 0.003                # (how far inside the wall line they run)

# ---------------------------------------------------------------- the rockets
YR = 0.65                                # their axis height
XR = 0.335                               # their axes' x either side (the wall's outside up to YR + RT is 0.258)
RT = 0.06                                # the tube's radius (120 mm)
Z_TIP, Z_NOSE, Z_TAIL = -0.47, -0.30, 0.44
Z_MOUTH, R_MOUTH = 0.525, 0.072          # the bell's mouth: 1.2 tube widths across
STRAPS = (-0.157, 0.162)                 # (in the gaps between the side uprights)

# ---------------------------------------------------------------- the chassis
YC = 0.18                                # the base loop's axis (on the castors' plates)
CXF, CXB, CZF, CZB = 0.165, 0.2, -0.30, 0.30    # the castors' x either side (front narrower), front and back z
RC = 0.019                               # the chassis tube's radius
WR, WW = 0.06, 0.034                     # the wheels' radius and width
HZ, HY = 0.48, 0.94                      # the handle bar's axis (the legs raked back 13 degrees)


def lerp(a, b, t): return a + (b - a) * t


def wall(t):
    """the basket's outline at height fraction t (0 the bottom frame, 1 the rim): half width, front z, back z, round"""
    return tuple(lerp(a, b, t) for a, b in zip(BOT, TOP))


def wall_y(t): return lerp(YB, YT, t)


def outline(t, off=0.0, m=4):
    """the basket's rounded-rectangle outline at height fraction t, pushed off outward: points (x, y, z), closed"""
    hw, zf, zb, r = wall(t)
    y = wall_y(t)
    cz = (zf + zb) / 2
    return [(u, y, v) for u, v in rr_pts(0.0, cz, hw + off, (zb - zf) / 2 + off, r + off, m)]


def rod(path, r, up, k=8):
    """a round rod along a path: 8 sides, smooth shaded (it catches a highlight line and reads as wire, not a slat)"""
    bm = tube(path, r, up, k=k)
    K._shade(bm, 50.0)
    return bm


def loop(pts, r, up, k=8):
    """a closed round wire through pts"""
    return rod(pts + pts[:2], r, up, k=k)


def at_frac(t, s, side):
    """a point on a straight run of the wall at height fraction t: side 'L' / 'R' run front to back (s 0..1 between the
       rounds), 'F' / 'B' run left to right"""
    hw, zf, zb, r = wall(t)
    y = wall_y(t)
    if side in 'LR':
        x = -hw if side == 'L' else hw
        return (x, y, lerp(zf + r, zb - r, s))
    z = zf if side == 'F' else zb
    return (lerp(-hw + r, hw - r, s), y, z)


class ProjGun(K.SolidGun):
    """a SolidGun saved as a projectile (kind 'proj'), as gun_batch_d2's BatchX"""
    def export(self, out_dir):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        objs = self.to_scene()
        for o in objs:
            base = o.name.split('.')[0].split('_wz')[0]
            if base in self.origins:
                at = K._P(*self.origins[base])
                o.data.transform(Matrix.Translation(-at)); o.matrix_world = Matrix.Translation(at)
        root = bpy.data.objects.new(self.name, None)
        bpy.context.scene.collection.objects.link(root)
        lo, hi = self.bounds()
        meta = {'kind': 'proj', 'id': self.name[2:], 'set': 'kit', 'lo': lo, 'hi': hi, 'spots': self.spots}
        if self.origins: meta['pivots'] = {k: [round(v, 5) for v in at] for k, at in self.origins.items()}
        root['jf'] = json.dumps(meta)
        for o in objs: o.parent = root
        path = os.path.join(out_dir, self.name + '.glb')
        bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=False, export_apply=True,
                                  export_animations=False, export_yup=True, export_extras=True,
                                  export_vertex_color='NONE')
        return path, lo, hi, self.tris(), len(self.pieces)


def band_loop(path, z, w, t):
    """a flat strap w wide (along z) and t thick round a closed path [(x, y)] in the plane z: a closed band, no caps"""
    bm = bmesh.new()
    n = len(path)
    rows = []
    for i in range(n):
        p0, p1, p2 = Vector(path[i - 1]), Vector(path[i]), Vector(path[(i + 1) % n])
        d = (p2 - p0).normalized()
        nm = Vector((d.y, -d.x))
        rows.append([bm.verts.new(K._P(p1.x + nm.x * a, p1.y + nm.y * a, z + b))
                     for a, b in ((t / 2, -w / 2), (t / 2, w / 2), (-t / 2, w / 2), (-t / 2, -w / 2))])
    for i in range(n):
        A, B = rows[i], rows[(i + 1) % n]
        for j in range(4): bm.faces.new((A[j], A[(j + 1) % 4], B[(j + 1) % 4], B[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def basket(g):
    """the wire basket (node cart, zone A) and its bumper"""
    add(g, 'cart_wzA__wire', loop(outline(1.0), RR, (0.0, 1.0, 0.0)))          # (the rim)
    add(g, 'cart_wzA__wire', loop(outline(0.0), RF, (0.0, 1.0, 0.0)))          # (the bottom frame)
    for t in RAILS:                                                                 # (two rails, just inside the uprights)
        add(g, 'cart_wzA__wire', loop(outline(t, -RAIL_IN), RL, (0.0, 1.0, 0.0)))
    # uprights: bottom frame to rim on every straight run (few and fat: they read as a grid at range), the corners too
    runs = {'L': 6, 'R': 6, 'F': 4, 'B': 4}
    for side, n in runs.items():
        for i in range(n):
            s = (i + 0.5) / n
            add(g, 'cart_wzA__wire', rod([at_frac(0.0, s, side), at_frac(1.0, s, side)], RW, (1.0, 0.0, 0.0)))
    p0, p1 = outline(0.0, m=4), outline(1.0, m=4)
    for c in range(4):
        j = 5 * c + 2                                                               # (each corner's middle point)
        add(g, 'cart_wzA__wire', rod([p0[j], p1[j]], RF, (0.0, 1.0, 0.0)))
    # the wire floor: rods front to back, two across, laid on the bottom frame
    hw, zf, zb, r = wall(0.0)
    for k in range(5):
        x = lerp(-hw + 0.04, hw - 0.04, k / 4)
        add(g, 'cart_wzA__wire', rod([(x, YB + RF, zf + 0.008), (x, YB + RF, zb - 0.008)], 0.009, (1.0, 0.0, 0.0)))
    for z in (lerp(zf, zb, 0.33), lerp(zf, zb, 0.67)):
        add(g, 'cart_wzA__wire', rod([(-hw + 0.008, YB + RF - 0.008, z), (hw - 0.008, YB + RF - 0.008, z)], 0.009, (0.0, 1.0, 0.0)))
    # the bumper: a violet sleeve over the rim's front run
    hw1, zf1, _, r1 = wall(1.0)
    e0, e1 = hw1 - r1 - 0.012, hw1 - r1 - 0.022
    add(g, 'cart_wzN__violet', lathe([(-e0, 0), (-e0, 0.023), (-e1, 0.026), (e1, 0.026), (e0, 0.023), (e0, 0)],
                                     axis='x', y=YT, z=zf1, sides=16))


def leg_z(y):
    """a rear leg's z at height y (its long straight run)"""
    return lerp(CZB + 0.004, HZ - 0.012, (y - YC - 0.03) / (HY - 0.045 - YC - 0.03))


def chassis(g, wheels=False):
    """the base loop, tray, struts, legs, handle and castors (node cart, zone B; the tyres and hubs N). wheels: each
       castor's tyre and hub on a node of its own (wheel_fl / fr / rl / rr, its pivot the axle's centre, the axle along x:
       the game spins them), as the plain cart's contract"""
    base = [(u, YC, v) for u, v in round_poly([(CXF, CZF), (CXB, CZB), (-CXB, CZB), (-CXF, CZF)], 0.05, 3)]
    add(g, 'cart_wzB__frame', loop(base, RC, (0.0, 1.0, 0.0)))
    for z in (-0.16, -0.05, 0.06, 0.17):                               # (the lower tray: four bars across the loop)
        x = lerp(CXF, CXB, (z - CZF) / (CZB - CZF))
        add(g, 'cart_wzB__frame', rod([(-x, YC + 0.004, z), (x, YC + 0.004, z)], 0.0115, (0.0, 1.0, 0.0)))
    hb, zfb, zbb, _ = wall(0.0)
    _, _, zbt, _ = wall(1.0)
    for s in (-1, 1):
        # (a front strut: the base's front up to the basket's bottom front corner)
        add(g, 'cart_wzB__frame', rod([(s * CXF, YC, CZF + 0.03), (s * (hb - 0.03), YB - RF, zfb + 0.03)], 0.016, (0.0, 0.0, 1.0)))
        # (a rear leg: the base's back up behind the back wall, raked back, to the handle)
        leg = [(s * CXB, YC, CZB), (s * CXB, YC + 0.03, CZB + 0.004), (s * CXB, HY - 0.045, HZ - 0.012), (s * CXB, HY, HZ)]
        add(g, 'cart_wzB__frame', rod(leg, RC, (1.0, 0.0, 0.0)))
        # (two brackets tie the leg to the basket: the rim's back run and the bottom frame's)
        add(g, 'cart_wzB__frame', rod([(s * CXB, YT, zbt + RR * 0.5), (s * CXB, YT, leg_z(YT))], 0.013, (0.0, 1.0, 0.0)))
        add(g, 'cart_wzB__frame', rod([(s * (hb - 0.035), YB, zbb + RF * 0.5), (s * CXB, YB, leg_z(YB))], 0.012, (0.0, 1.0, 0.0)))
        add(g, 'cart_wzB__frame', lathe([(s * (CXB - 0.014), 0), (s * (CXB - 0.014), 0.025), (s * (CXB + 0.026), 0.025),
                                         (s * (CXB + 0.026), 0)], axis='x', y=HY, z=HZ, sides=12))   # (the bar's end caps)
    add(g, 'cart_wzN__violet', lathe([(-(CXB - 0.015), 0), (-(CXB - 0.015), 0.02), (CXB - 0.015, 0.02), (CXB - 0.015, 0)],
                                     axis='x', y=HY, z=HZ, sides=16))
    # the castors under the base loop's corners
    ya = WR                                                            # (the axles: the tyres touch y 0)
    yp = YC - RC                                                       # (the plates' top, under the loop)
    yk = ya + WR + 0.005                                               # (the fork's crown: its underside 5 mm over the tyre)
    for cz, cxh in ((CZF, CXF), (CZB, CXB)):
        for s in (-1, 1):
            cx = s * cxh
            add(g, 'cart_wzB__frame', hs([K.slab(rect(cz - 0.035, cz + 0.035, yp - 0.008, yp + 0.002, 0.0), 'zy', cx - 0.035, cx + 0.035)],
                                         bevel=0.003, cb=0.0))         # (the plate)
            add(g, 'cart_wzB__frame', hs([K.slab(rect(cz - 0.018, cz + 0.018, yk + 0.006, yp - 0.006, 0.006), 'zy', cx - 0.018, cx + 0.018)],
                                         bevel=0.004, cb=0.0))         # (the swivel)
            fw = WW / 2 + 0.008
            fork = [(cx - fw - 0.008, ya - 0.012, 0.006), (cx - fw - 0.008, yk + 0.008, 0.005), (cx + fw + 0.008, yk + 0.008, 0.005),
                    (cx + fw + 0.008, ya - 0.012, 0.006), (cx + fw, ya - 0.012, 0.003), (cx + fw, yk, 0.003),
                    (cx - fw, yk, 0.003), (cx - fw, ya - 0.012, 0.003)]
            zc = cz + 0.022                                            # (the wheel trails behind its swivel)
            add(g, 'cart_wzB__frame', hs([K.slab(fork, 'xy', zc - 0.017, zc + 0.017)], bevel=0.003, cb=0.0))
            add(g, 'cart_wzB__frame', lathe([(cx - fw - 0.011, 0), (cx - fw - 0.011, 0.008), (cx + fw + 0.011, 0.008), (cx + fw + 0.011, 0)],
                                            axis='x', y=ya, z=zc, sides=8))
            h = WW / 2
            node = 'cart'
            if wheels:
                node = 'wheel_%s%s' % ('f' if cz == CZF else 'r', 'l' if s < 0 else 'r')
                g.origins[node] = (cx, ya, zc)
            # (the hub's rim is the tyre's bore: its sides 4 mm in, no face of it beside the tyre's)
            add(g, node + '_wzN__black', lathe([(cx - h, 0.033), (cx - h, 0.048), (cx - h + 0.006, WR), (cx + h - 0.006, WR),
                                             (cx + h, 0.048), (cx + h, 0.033)], axis='x', y=ya, z=zc, sides=20, closed=True))
            add(g, node + '_wzN__hub', lathe([(cx - h + 0.004, 0), (cx - h + 0.004, 0.033), (cx + h - 0.004, 0.033), (cx + h - 0.004, 0)],
                                          axis='x', y=ya, z=zc, sides=20))


def strap_path(s):
    """a strap's loop in its z plane: round the rocket's outer half, in over the upper rail, down inside the basket's
       wall, under the lower rail and back out under the rocket (x mirrored by side s)"""
    ro, rr = RT + 0.0035, RL + 0.0035
    (tu, tl) = sorted(RAILS, reverse=True)
    xu, yu = wall(tu)[0] - RAIL_IN, wall_y(tu)
    xl, yl = wall(tl)[0] - RAIL_IN, wall_y(tl)
    pts = [(XR + ro * math.cos(math.radians(a)), YR + ro * math.sin(math.radians(a))) for a in range(-90, 91, 18)]
    pts += [(XR - 0.03, YR + ro)]
    pts += [(xu + rr * math.cos(math.radians(a)), yu + rr * math.sin(math.radians(a))) for a in (60, 90, 135, 180)]
    pts += [(xl + rr * math.cos(math.radians(a)), yl + rr * math.sin(math.radians(a))) for a in (180, 225, 270, 300)]
    pts += [(XR - 0.03, YR - ro)]
    return [(s * x, y) for x, y in (pts if s > 0 else reversed(pts))]


def rocket(g, s):
    """one rocket on side s (-1 left, +1 right), strapped to the basket's side"""
    x = s * XR
    # the tube, the ogive nose, a galvanized tail collar, the nozzle bell
    add(g, 'rocket_wzA__tube', lathe([(Z_NOSE - 0.004, 0), (Z_NOSE - 0.004, RT - 0.004), (Z_NOSE, RT), (Z_TAIL - 0.014, RT),
                                      (Z_TAIL - 0.014, 0)], x=x, y=YR, sides=28))
    ogive = []
    for j in range(1, 10):                                             # (a tangent ogive, a small round tip)
        f = j / 9
        ogive.append((lerp(Z_TIP + 0.008, Z_NOSE, f), RT * math.sqrt(1 - (1 - f) ** 2) * 0.985 + 0.0008))
    add(g, 'rocket_wzB__body', lathe([(Z_TIP, 0.0), (Z_TIP + 0.002, 0.007)] + ogive + [(Z_NOSE + 0.004, RT - 0.004), (Z_NOSE + 0.004, 0)],
                                     x=x, y=YR, sides=28))
    add(g, 'rocket_wzB__body', lathe([(Z_TAIL - 0.026, 0), (Z_TAIL - 0.026, RT + 0.003), (Z_TAIL - 0.022, RT + 0.008), (Z_TAIL - 0.005, RT + 0.008),
                                      (Z_TAIL, RT + 0.003), (Z_TAIL, 0)], x=x, y=YR, sides=28))
    # (the bell: a flare to a rolled lip 13 mm thick; inside, its burnt-steel wall narrows 65 mm deep to a near-black
    # throat, so from behind it reads as a bell with depth. Its floor sits 15 mm behind the throat's disc)
    ri, zt = R_MOUTH - 0.013, Z_TAIL + 0.02                           # (the mouth's inner radius, the throat's z)
    rt = 0.03
    cone = lambda z: rt + (ri - rt) * (z - zt) / (Z_MOUTH - zt)       # (the inner wall's radius at z)
    add(g, 'rocket_wzB__nozzle', lathe([(Z_TAIL - 0.004, 0), (Z_TAIL - 0.004, 0.044), (Z_TAIL + 0.012, 0.038), (Z_TAIL + 0.05, 0.054),
                                        (Z_MOUTH - 0.012, R_MOUTH - 0.002), (Z_MOUTH - 0.005, R_MOUTH + 0.003), (Z_MOUTH, R_MOUTH),
                                        (Z_MOUTH, ri), (zt - 0.015, cone(zt - 0.015)), (zt - 0.015, 0)], x=x, y=YR, sides=24))
    add(g, 'rocket_wzN__void', lathe([(zt - 0.002, 0), (zt - 0.002, cone(zt - 0.002) + 0.0004), (zt + 0.002, cone(zt + 0.002) + 0.0004),
                                      (zt + 0.002, 0)], x=x, y=YR, sides=24))
    # (the Exhaust node: a thin near-black ring on the lip's inner edge, 2 mm deep, centred on the mouth's plane, so its
    # box middle, its pivot and the mouth's centre are one point; its back half seated in the wall, its front inside the lip)
    add(g, ('Exhaust_L' if s < 0 else 'Exhaust_R') + '_wzN__void',
        lathe([(Z_MOUTH - 0.001, ri - 0.003), (Z_MOUTH - 0.001, ri + 0.0003), (Z_MOUTH, ri + 0.0003), (Z_MOUTH, ri - 0.0002),
               (Z_MOUTH + 0.001, ri - 0.0002), (Z_MOUTH + 0.001, ri - 0.003)], x=x, y=YR, sides=24, closed=True))
    # four big swept fins, an X set (behind the basket's back wall, clear of the rear legs), 11 mm thick
    for k in range(4):
        a = math.radians(45 + 90 * k)
        ca, sa = math.cos(a), math.sin(a)
        r0, r1 = RT - 0.004, 2.25 * RT                                 # (tips 75 mm out: 16 mm clear of the rear legs)
        fin = [(0.27, r0), (Z_TAIL - 0.015, r0), (Z_TAIL + 0.015, r1), (0.355, r1)]
        pts = [(x + rr * ca, YR + rr * sa, z) for z, rr in fin]
        t = Vector((-sa, ca, 0.0)) * 0.0055
        a_ = [tuple(Vector(p) - t) for p in pts]; b_ = [tuple(Vector(p) + t) for p in pts]
        add(g, 'rocket_wzB__body', hs([lofts([a_, b_])], bevel=0.003, cb=0.0))
    # the straps: a charcoal saddle from the basket's side to the tube; a zinc strap looped round the rocket and over
    # the basket's two rails; a charcoal buckle on its outside
    xin = wall((YR - YB) / (YT - YB))[0] + RW - 0.004
    for z in STRAPS:
        sx0, sx1 = sorted((s * xin, s * (XR - RT * 0.55)))
        add(g, 'rocket_wzB__frame', hs([K.slab(rect(z - 0.017, z + 0.017, YR - 0.026, YR + 0.026, 0.006), 'zy', sx0, sx1)],
                                       bevel=0.004, cb=0.0))
        add(g, 'rocket_wzN__wire', band_loop(strap_path(s), z, 0.026, 0.005))
        bx0, bx1 = sorted((s * (XR + RT + 0.004), s * (XR + RT + 0.017)))
        add(g, 'rocket_wzB__frame', hs([K.slab(rect(z - 0.019, z + 0.019, YR - 0.02, YR + 0.02, 0.005), 'zy', bx0, bx1)],
                                       bevel=0.003, cb=0.0))


def cartrocket():
    g = ProjGun('w_pj_cartrocket')
    g.slot('wire', 'babec3', 'p'); g.rough['wire'] = 0.52             # (the basket's zinc wire, the bands: as the MIX cart's)
    g.slot('body', '9a9fa5', 'p'); g.rough['body'] = 0.62             # (galvanized: the noses, the fins)
    g.slot('tube', '2c2f35', 'm'); g.rough['tube'] = 0.45             # (the rockets' dark steel tubes)
    g.slot('frame', '34373d', 'p'); g.rough['frame'] = 0.5            # (charcoal steel: chassis, legs, forks, saddles)
    g.slot('nozzle', '62656b', 'p'); g.rough['nozzle'] = 0.45         # (burnt steel, satin: a metal's dark mirror hid the bell's
                                                                       # inside, which should read grey down to the black throat)
    g.slot('void', '060708', 'm')                                      # (the nozzles' mouths: the Exhaust nodes)
    g.slot('violet', VIOLET, 'p'); g.rough['violet'] = 0.45           # (the bar and the bumper: the accent)
    g.slot('black', BLACK, 'r')                                        # (tyres)
    g.slot('hub', HUB, 'p')
    basket(g)
    chassis(g)
    for s in (-1, 1): rocket(g, s)
    hw, zf, zb, _ = wall(0.0)
    spots = {'nose': (0.0, YR, Z_TIP), 'ride': (0.0, YB + RF + 0.009, (zf + zb) / 2),
             'exhaust_l': (-XR, YR, Z_MOUTH), 'exhaust_r': (XR, YR, Z_MOUTH)}
    origins = {'Exhaust_L': (-XR, YR, Z_MOUTH), 'Exhaust_R': (XR, YR, Z_MOUTH)}
    # the origin at the box's middle
    lo, hi = g.bounds()
    c = [(a + b) / 2 for a, b in zip(lo, hi)]
    M = Matrix.Translation(-K._P(*c))
    for bm in g.pieces.values(): bm.transform(M)
    sh = lambda v: tuple(round(a - b, 4) for a, b in zip(v, c))
    g.spots = {k: sh(v) for k, v in spots.items()}
    g.spots['centre'] = (0.0, 0.0, 0.0)
    g.origins = {k: sh(v) for k, v in origins.items()}
    return g


def cart():
    """the plain cart, w_pj_cart (the cannon's ground shot): the rocket cart without its rockets, in CartServer's fixed
       box (0.6 W x 1.0 H x 0.95 L: the hit box is that size and the cart grows by ScaleTo, so the model must not poke
       out of it). The same basket and chassis; only the push handle stands taller and less raked (bar at y 0.97, z 0.444:
       11 degrees, was 13) so the length fits. Live w_pj_cart's contract: the origin on the floor under the box's middle
       (CartServer lifts the kit's pivot by H/2 onto its box's bottom), the four wheels their own nodes"""
    global HZ, HY
    keep = HZ, HY
    HZ, HY = 0.444, 0.97
    try:
        g = ProjGun('w_pj_cart')
        g.slot('wire', 'babec3', 'p'); g.rough['wire'] = 0.52
        g.slot('frame', '34373d', 'p'); g.rough['frame'] = 0.5
        g.slot('violet', VIOLET, 'p'); g.rough['violet'] = 0.45
        g.slot('black', BLACK, 'r')
        g.slot('hub', HUB, 'p')
        g.origins = {}
        basket(g)
        chassis(g, wheels=True)
    finally:
        HZ, HY = keep
    hw, zf, zb, _ = wall(0.0)
    _, zf1, _, _ = wall(1.0)
    spots = {'nose': (0.0, YT, zf1 - 0.026), 'ride': (0.0, YB + RF + 0.009, (zf + zb) / 2)}
    # (the origin under the box's middle: x and z centred, y 0 stays the floor the tyres touch)
    lo, hi = g.bounds()
    c = ((lo[0] + hi[0]) / 2, 0.0, (lo[2] + hi[2]) / 2)
    M = Matrix.Translation(-K._P(*c))
    for bm in g.pieces.values(): bm.transform(M)
    sh = lambda v: tuple(round(a - b, 4) for a, b in zip(v, c))
    g.spots = {k: sh(v) for k, v in spots.items()}
    g.spots['centre'] = (0.0, 0.0, 0.0)
    g.origins = {k: sh(v) for k, v in g.origins.items()}
    return g


BUILD = {'pj_cartrocket': cartrocket, 'pj_cart': cart}

if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out_dir = argv[0] if argv else '.'
    os.makedirs(out_dir, exist_ok=True)
    for key in argv[1:] or list(BUILD):
        g = BUILD[key]()
        path, lo, hi, tris, n = g.export(out_dir)
        for (node, slot), bm in sorted(g.pieces.items()):
            print('  PIECE %s__%s %d tris' % (node, slot, sum(len(f.verts) - 2 for f in bm.faces)))
        print('SPOTS', json.dumps(g.spots), 'PIVOTS', json.dumps(g.origins))
        print('BUILT', key, tris, 'tris', n, 'pieces', 'lo', lo, 'hi', hi, '->', path)
