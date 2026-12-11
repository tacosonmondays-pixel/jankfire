# THE TENNIS BALL LAUNCHER MIX (key 'tennis'). Owner, 11 Dec 2026: "Do the joke guns in the mix look too" (main: wave 2,
# the gag launchers, each a believable object in the base guns' recipe). A real battery tennis-ball machine made
# hand-held:
#   - the launch tube (node barrel): moulded, stepping up to a motor collar at the housing, a black bore, a flared black
#     rubber muzzle boot, the clamp collar the fore grip hangs from;
#   - the next ball waiting in the bore (node `ball`, the live pivot): a real tennis ball, felt and its white seam;
#   - the housing (node body): a moulded clamshell (a low seam step round its middle, three screws on the left), the
#     two feed wheels' housings bulging out of its sides with hub bosses, three fat vents, a fluted speed dial with a
#     pointer fin (no marks); a slide-on power-tool battery on the back: its rail, a stepped neck with a ribbed release
#     button, grip ribs, slate side panels, a charge gauge of four pips (three lit);
#   - the hopper on top: a dark funnel tray (node tray), a clear hopper widening to the top with leaning corner rails
#     (node hopper) holding four balls, a thick lid with a lip on three hinge knuckles (node lid, the hat's seat as
#     live: its top face unchanged);
#   - a racket-handle grip: eight-sided, a black throat collar and finishing tape, a white overgrip wound on a steep
#     diagonal (a shingled step at each lap), a flared butt cap (node grip); the guard, the trigger; a black rubber fore
#     grip with three round-crested finger grooves (node fore).
# Colours, two tones and one accent: a slate housing and tube, black fittings, the white overgrip; the balls' optic
# yellow is the accent. No text or logos. Same key, nodes, spots, ball pivot and hat seat as the live model.
# Wrap zones: A (normal) = the tube and the housing; B (reverse) = the lid, tray, rails, collar, battery, grip cap,
# guard, fore.
#   blender -b --factory-startup -P tools/roblox/gun_tennis.py -- <out_dir>
import bpy, bmesh, sys, os, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import add
from gunkit import P as _P
from gun_solid import live_spots
from gun_m4test import hs                # (the M4's helpers; importing it sets the phone knobs)
from gun_hotsauce import GlassGun
from gun_laser import turn, rect

BY, RB = 0.03, 0.0335                    # the tube's axis height, a ball's radius (as live)
HZ = -0.10                               # the hopper's middle


def ball(g, node, c, seam_turn=0.0, sides=16, rings=10, n=40):
    """a tennis ball at c: a felt sphere and its white seam (the classic curve, a raised rubber strip)"""
    c = Vector(c)
    prof = [(-RB * math.cos(math.pi * k / rings), RB * math.sin(math.pi * k / rings)) for k in range(rings + 1)]
    prof[0], prof[-1] = (-RB, 0.0), (RB, 0.0)
    add(g, node + '_wzN__ball', turn(c, (0.3, 1.0, 0.2), prof, sides=sides))
    a, b = 0.72, 0.28
    cz = 2 * math.sqrt(a * b)
    pts = []
    ca, sa = math.cos(seam_turn), math.sin(seam_turn)
    for k in range(n):
        t = 2 * math.pi * k / n
        p = Vector((a * math.cos(t) + b * math.cos(3 * t), a * math.sin(t) - b * math.sin(3 * t), cz * math.sin(2 * t)))
        p = Vector((p.x * ca - p.z * sa, p.y, p.x * sa + p.z * ca))
        pts.append(p.normalized())
    bm = bmesh.new()
    loops = []
    for k in range(n):
        p, q = pts[k], pts[(k + 1) % n] - pts[k - 1]
        side = q.cross(p).normalized()
        sec = [(-0.0011, -0.0006), (0.0, 0.0005), (0.0011, -0.0006)]          # (across, out): a low ridge
        loops.append([bm.verts.new(_P(*(c + p * (RB + o) + side * w))) for w, o in sec])
    for k in range(n):
        A, B = loops[k], loops[(k + 1) % n]
        for i in range(3): bm.faces.new((A[i], A[(i + 1) % 3], B[(i + 1) % 3], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K._shade(bm, 60.0)
    add(g, node + '_wzN__seam', bm)


def octo(GA, GD, rings, start=math.pi / 8):
    """an eight-sided handle along GD from GA: rings [(t, r_fn(angle) or r)], fan caps at both ends"""
    GA, GD = Vector(GA), Vector(GD).normalized()
    u = Vector((1, 0, 0)); v = GD.cross(u).normalized()
    bm = bmesh.new()
    loops = []
    for t, r in rings:
        ring = []
        for i in range(8):
            a = start + 2 * math.pi * i / 8
            rr = r(a) if callable(r) else r
            ring.append(bm.verts.new(_P(*(GA + GD * t + u * (rr * math.cos(a)) + v * (rr * math.sin(a))))))
        loops.append(ring)
    for A, B in zip(loops, loops[1:]):
        for i in range(8): bm.faces.new((A[i], A[(i + 1) % 8], B[(i + 1) % 8], B[i]))
    for L, (t, _) in ((loops[0], rings[0]), (loops[-1], rings[-1])):
        cv = bm.verts.new(_P(*(GA + GD * t)))
        for i in range(8): bm.faces.new((cv, L[i], L[(i + 1) % 8]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def tape_edge(GA, GD, apo, t0, t1, pitch, start=0.0, per_turn=16):
    """the overgrip's lapped edge: a low ridge wound round an eight-sided handle (apothem apo) along GD from t0 to t1,
    sampled at the handle's corners and face middles so it lies on the flat faces"""
    GA, GD = Vector(GA), Vector(GD).normalized()
    u = Vector((1, 0, 0)); v = GD.cross(u).normalized()
    n = int(round((t1 - t0) / pitch * per_turn))
    sec = [(-0.0018, -0.0004), (-0.0006, 0.0008), (0.0016, 0.0008), (0.0024, -0.0004)]   # (across, out): a shingled step
    pts = []
    for k in range(n + 1):
        a = start + 2 * math.pi * k / per_turn
        face = round(a / (math.pi / 4)) * (math.pi / 4)
        rho = apo / math.cos(a - face)
        radial = u * math.cos(a) + v * math.sin(a)
        pts.append((GA + GD * (t0 + pitch * k / per_turn) + radial * rho, u * math.cos(face) + v * math.sin(face)))
    bm = bmesh.new()
    loops = []
    for k, (p, nrm) in enumerate(pts):
        q = pts[min(k + 1, n)][0] - pts[max(k - 1, 0)][0]
        side = q.cross(nrm).normalized()
        loops.append([bm.verts.new(_P(*(p + nrm * o + side * w))) for w, o in sec])
    m = len(sec)
    for A, B in zip(loops, loops[1:]):
        for i in range(m): bm.faces.new((A[i], A[(i + 1) % m], B[(i + 1) % m], B[i]))
    bm.faces.new(loops[0]); bm.faces.new(loops[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K._shade(bm, 60.0)
    return bm


def hull(pts, deg=20.0):
    """the convex hull of points (weapon frame), its flat faces merged"""
    bm = bmesh.new()
    for p in pts: bm.verts.new(_P(*p))
    bmesh.ops.convex_hull(bm, input=list(bm.verts))
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1.0), verts=list(bm.verts), edges=list(bm.edges))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K._shade(bm, deg)
    return bm


def box_pts(x0, x1, y0, y1, z0, z1):
    return [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]


def offset_poly(anchors, d):
    """a counter-clockwise (a, b, r) outline grown by d: each edge moved out by d, corners kept round (r + d)"""
    pts = [Vector((a[0], a[1])) for a in anchors]
    n = len(pts)
    lines = []
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        t = (b - a).normalized()
        lines.append((a + Vector((t.y, -t.x)) * d, t))
    out = []
    for i in range(n):
        (p1, t1), (p2, t2) = lines[i - 1], lines[i]
        den = t1.x * t2.y - t1.y * t2.x
        q = p1 + t1 * (((p2.x - p1.x) * t2.y - (p2.y - p1.y) * t2.x) / den)
        out.append((q.x, q.y, (anchors[i][2] if len(anchors[i]) > 2 else 0.0) + d))
    return out


def star(cz, cy, r_out, r_in, n, start=0.0):
    """a fluted rim in the zy plane: 2n sharp anchors alternating r_out and r_in"""
    return [(cz + (r_out if k % 2 == 0 else r_in) * math.cos(start + math.pi * k / n),
             cy + (r_out if k % 2 == 0 else r_in) * math.sin(start + math.pi * k / n), 0.0) for k in range(2 * n)]


def tennis():
    key = 'tennis'
    g = GlassGun('w_' + key)
    g.slot('body', '5b6775', 'p'); g.rough['body'] = 0.55             # (the moulded slate housing and tube)
    g.slot('dark', '24272c', 'p'); g.rough['dark'] = 0.55             # (tray, rails, lid trim, collar, guard, trigger, cap)
    g.slot('rubber', '1b1d20', 'r')                                    # (muzzle boot, fore grip)
    g.slot('void', '060708', 'm')                                      # (the bore)
    g.slot('wrap', 'e4e2da', 'p'); g.rough['wrap'] = 0.8              # (the white overgrip)
    g.slot('ball', 'c8d43a', 'r')                                      # (optic yellow felt: the accent)
    g.slot('seam', 'eeeee6', 'p'); g.rough['seam'] = 0.6
    g.slot('glass', '6f7f7a', 'g', 0.2); g.rough['glass'] = 0.05      # (the clear hopper, as the Hot Sauce's glass)
    g.slot('lid', '6b7785', 'p'); g.rough['lid'] = 0.5                # (the lid: a step lighter than the housing)
    g.slot('pip', '9aa09a', 'p')                                       # (the battery's charge pips: a quiet grey)
    g.spots = live_spots(key)

    # ---------------------------------------------------------------- THE LAUNCH TUBE (node barrel)
    # (a step up to the wider motor collar where it enters the housing)
    tube = [(-0.47, 0), (-0.47, 0.0355), (-0.515, 0.0355), (-0.515, 0.0452), (-0.5105, 0.046), (-0.296, 0.046),
            (-0.2925, 0.0496), (-0.2885, 0.0512), (-0.17, 0.0512), (-0.17, 0)]
    bm = K.lathe(tube, y=BY, sides=32); K._shade(bm, 50.0)
    add(g, 'barrel_wzA__body', bm)
    boot = [(-0.505, 0.0452), (-0.5095, 0.0492), (-0.5305, 0.0512), (-0.5395, 0.0522), (-0.5437, 0.0516), (-0.545, 0.0496),
            (-0.545, 0.0393), (-0.5436, 0.0372), (-0.540, 0.0362), (-0.514, 0.0362), (-0.514, 0.0452)]
    bm = K.lathe(boot, y=BY, sides=32, closed=True); K._shade(bm, 50.0)
    add(g, 'barrel_wzB__rubber', bm)
    bm = K.lathe([(-0.541, 0.0349), (-0.541, 0.0358), (-0.4712, 0.0358), (-0.4712, 0.0349)], y=BY, sides=24, closed=True)
    add(g, 'barrel_wzN__void', bm)
    add(g, 'barrel_wzN__void', K.lathe([(-0.4706, 0), (-0.4706, 0.0353), (-0.4695, 0.0353), (-0.4695, 0)], y=BY, sides=24))
    bm = K.lathe([(-0.392, 0.0455), (-0.392, 0.0492), (-0.3885, 0.0515), (-0.3315, 0.0515), (-0.328, 0.0492), (-0.328, 0.0455)],
                 y=BY, sides=32, closed=True); K._shade(bm, 50.0)
    add(g, 'barrel_wzB__dark', bm)                                     # (the fore grip's clamp collar)
    # ---------------------------------------------------------------- THE BALL IN THE BORE (node ball): the live pivot
    BZ = round(-0.47 - RB + 0.0005, 4)
    ball(g, 'ball', (0.0, BY, BZ), seam_turn=0.4)
    g.origins['ball'] = (0.0, BY, BZ)
    # ---------------------------------------------------------------- THE HOUSING (node body): a moulded clamshell
    XH = 0.05
    outline = [(-0.205, -0.035, 0.016), (0.018, -0.047, 0.012), (0.012, 0.075, 0.018), (-0.015, 0.092, 0.012), (-0.205, 0.092, 0.012)]
    shell = K.slab(outline, 'zy', -XH, XH)
    vents = []
    for y in (-0.021, -0.005, 0.011):                                  # (three fat motor vents behind the wheel cover)
        for sx in (-1, 1):
            vents.append(K.slab(rect(-0.1, -0.05, y, y + 0.008, 0.0039), 'zy', *sorted((sx * (XH - 0.0024), sx * (XH + 0.01)))))
    add(g, 'body_wzA__body', hs([shell], cuts=vents, bevel=0.008, segs=2, cb=0.0006))
    # the parting line: a low seam step round the clamshell's middle, 0.8 mm proud, in the shell's own slate
    add(g, 'body_wzA__body', hs([K.slab(offset_poly(outline, 0.0008), 'zy', -0.0024, 0.0024)], bevel=0.0006, cb=0.0))
    # the wheel housings either side (where the balls are fed between the two spinning wheels): moulded bulges in the
    # shell's own slate, a small dark hub cap on each
    WZ, WY = -0.15, BY
    for sx in (-1, 1):
        cover = [(XH - 0.003, 0), (XH - 0.003, 0.036), (XH + 0.0035, 0.036), (XH + 0.0062, 0.0338), (XH + 0.0092, 0.028),
                 (XH + 0.0112, 0.0175), (XH + 0.0118, 0)]
        bm = K.lathe([(sx * a, r) for a, r in cover], axis='x', y=WY, z=WZ, sides=20); K._shade(bm, 50.0)
        add(g, 'body_wzA__body', bm)
        hub = ((XH + 0.0105, 0), (XH + 0.0105, 0.0145), (XH + 0.0135, 0.0139), (XH + 0.0146, 0.0122), (XH + 0.0146, 0.0088),
               (XH + 0.0129, 0.008), (XH + 0.0129, 0))                  # (a hub boss: a raised rim round a recessed centre)
        add(g, 'body_wzB__dark', K.lathe([(sx * a, r) for a, r in hub], axis='x', y=WY, z=WZ, sides=12))
    # the clamshell's screws on the left, the speed dial: a fluted knob on a collar with a pointer fin, no marks
    for z, y in ((-0.192, -0.022), (-0.192, 0.079), (-0.003, 0.077)):
        add(g, 'body_wzN__dark', K.lathe([(-XH + 0.001, 0), (-XH + 0.001, 0.0037), (-XH - 0.0005, 0.0037), (-XH - 0.0009, 0.0028),
                                          (-XH - 0.001, 0)], axis='x', y=y, z=z, sides=8))
    DZ, DY = -0.042, 0.056
    dial = K.lathe([(-XH + 0.002, 0), (-XH + 0.002, 0.0205), (-XH - 0.0016, 0.0205), (-XH - 0.0022, 0.0196), (-XH - 0.0022, 0)],
                   axis='x', y=DY, z=DZ, sides=24)
    knob = K.slab(star(DZ, DY, 0.0172, 0.0162, 20), 'zy', -XH - 0.012, -XH - 0.001)
    fin = K.slab(rect(DZ - 0.0019, DZ + 0.0019, DY + 0.002, DY + 0.0158, 0.0), 'zy', -XH - 0.0148, -XH - 0.0105)
    add(g, 'body_wzN__dark', hs([dial, knob, fin], bevel=0.0005, cb=0.0))
    # the battery: a slide-on power-tool pack on the back, its rail, a ribbed release button, grip ribs, charge pips
    rail = K.slab(rect(0.006, 0.022, -0.006, 0.072, 0.003), 'zy', -0.031, 0.031)
    pack = K.slab([(0.016, -0.008, 0.0), (0.05, -0.008, 0.008), (0.059, 0.004, 0.006), (0.059, 0.046, 0.006), (0.047, 0.06, 0.006),
                   (0.016, 0.06, 0.0)], 'zy', -0.038, 0.038)
    neck = K.slab(rect(0.016, 0.042, 0.05, 0.07, 0.004), 'zy', -0.029, 0.029)
    ribs = [K.slab(rect(0.0565, 0.0612, y, y + 0.0045, 0.0015), 'zy', -0.03, 0.03) for y in (0.012, 0.024)]
    add(g, 'body_wzB__dark', hs([rail, pack, neck] + ribs, bevel=0.0025, segs=2, cb=0.0))
    button = K.slab(rect(0.021, 0.037, 0.066, 0.0755, 0.003), 'zy', -0.015, 0.015)
    grooves = [K.slab(rect(z, z + 0.0022, 0.073, 0.08, 0.0), 'zy', -0.02, 0.02) for z in (0.0245, 0.0285, 0.0325)]
    add(g, 'body_wzN__rubber', hs([button], cuts=grooves, bevel=0.0012, cb=0.0))
    for sx in (-1, 1):                                                 # (slate side panels on the pack: two-tone)
        add(g, 'body_wzB__body', hs([K.slab(rect(0.021, 0.051, 0.0, 0.048, 0.005), 'zy', *sorted((sx * 0.0372, sx * 0.0392)))],
                                    bevel=0.0006, cb=0.0))
    for k in range(4):                                                 # (the charge gauge: three lit, one spent)
        add(g, 'body_wzN__pip' if k < 3 else 'body_wzN__dark', K.lathe([(0.0585, 0), (0.0585, 0.0021), (0.0597, 0.0018), (0.0601, 0)], y=0.038,
                                         x=-0.0105 + 0.007 * k, sides=10))
    # ---------------------------------------------------------------- THE HOPPER: a funnel tray, a clear tapered hopper
    tray = K.slab([(-0.044, 0.084, 0.006), (0.044, 0.084, 0.006), (0.079, 0.116, 0.004), (-0.079, 0.116, 0.004)], 'xy',
                  HZ - 0.081, HZ + 0.081)
    add(g, 'tray_wzB__dark', hs([tray], bevel=0.003, segs=2, cb=0.0))
    clear = hull([(x, 0.1145, HZ + z) for x in (-0.0775, 0.0775) for z in (-0.079, 0.079)] +
                 [(x, 0.1835, HZ + z) for x in (-0.085, 0.085) for z in (-0.085, 0.085)])
    add(g, 'hopper_wzN__glass', clear)
    for sx in (-1, 1):                                                 # (the corner rails, leaning out with the walls)
        for sz in (-1, 1):
            b = (sx * 0.0778, 0.112, HZ + sz * 0.0788); t = (sx * 0.0853, 0.186, HZ + sz * 0.0853)
            post = hull([(c[0] + dx, c[1], c[2] + dz) for c in (b, t) for dx in (-0.0065, 0.0065) for dz in (-0.0065, 0.0065)])
            add(g, 'hopper_wzB__dark', hs([post], bevel=0.0018, segs=1, cb=0.0))
    # the lid: a thick plate with a lip all round over the hopper's top, a front tab, three hinge knuckles on a pin
    lid = K.slab(rect(HZ - 0.0925, HZ + 0.0925, 0.174, 0.2, 0.012), 'zy', -0.0935, 0.0935)
    under = K.slab(rect(HZ - 0.087, HZ + 0.087, 0.16, 0.182, 0.008), 'zy', -0.0875, 0.0875)
    tab = K.slab(rect(HZ - 0.1015, HZ - 0.09, 0.184, 0.198, 0.004), 'zy', -0.02, 0.02)
    add(g, 'lid_wzB__lid', hs([lid, tab], cuts=[under], bevel=0.0045, segs=2, cb=0.0))
    HZK, HYK = HZ + 0.0975, 0.19
    for x0, x1 in ((-0.078, -0.05), (-0.014, 0.014), (0.05, 0.078)):
        add(g, 'lid_wzB__dark', hs([K.lathe([(x0, 0), (x0, 0.0062), (x1, 0.0062), (x1, 0)], axis='x', y=HYK, z=HZK, sides=12),
                                    K.slab(rect(HZK - 0.008, HZK, HYK - 0.0045, HYK + 0.0062, 0.0), 'zy', x0, x1)],
                                   bevel=0.0008, cb=0.0))
    add(g, 'lid_wzB__dark', K.lathe([(-0.082, 0), (-0.082, 0.0028), (0.082, 0.0028), (0.082, 0)], axis='x', y=HYK, z=HZK, sides=8))
    yb = 0.116 + RB - 0.0025
    for i, (sx, sz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        ball(g, 'hopper', (sx * 0.0345, yb, HZ + sz * 0.0345), seam_turn=0.9 * i + 0.2, sides=14, rings=9, n=24)
    # ---------------------------------------------------------------- THE RACKET-HANDLE GRIP (node grip)
    # (a black throat collar where it meets the housing, a finishing tape square to the axis, the overgrip wound on a
    # steep diagonal with a shingled step at each lap, a flared butt cap)
    GA, GD = Vector((0.0, -0.03, -0.012)), Vector((0.0, -math.cos(0.22), math.sin(0.22)))
    R8 = 0.0222                                                         # (the handle's corner radius: eight-sided)
    add(g, 'grip_wzN__wrap', octo(GA, GD, [(0.0, R8), (0.1345, R8)]))
    add(g, 'grip_wzN__wrap', tape_edge(GA, GD, R8 * math.cos(math.pi / 8), 0.026, 0.128, 0.045))
    add(g, 'grip_wzB__dark', octo(GA, GD, [(-0.004, 0.0252), (0.009, 0.0252), (0.0115, 0.0232), (0.0255, 0.0232), (0.026, 0.0224)]))
    add(g, 'grip_wzB__dark', octo(GA, GD, [(0.132, 0.0219), (0.1365, 0.0246), (0.1415, 0.0264), (0.1515, 0.0264), (0.1565, 0.0242),
                                           (0.158, 0.02)]))
    # ---------------------------------------------------------------- THE GUARD, THE TRIGGER, THE FORE GRIP
    add(g, 'guard_wzB__dark', hs([K.slab(rect(-0.09, -0.016, -0.1, -0.038, 0.016), 'zy', -0.0095, 0.0095)],
                                 cuts=[K.slab(rect(-0.075, -0.003, -0.084, -0.03, 0.01), 'zy', -0.02, 0.02)], bevel=0.0025, cb=0.0))
    add(g, 'trigger_wzN__dark', hs([K.slab([(-0.0578, -0.04, 0.0), (-0.0598, -0.05), (-0.059, -0.06), (-0.0552, -0.0695),
                                            (-0.049, -0.0703, 0.0015), (-0.0494, -0.0655), (-0.051, -0.0595), (-0.051, -0.05),
                                            (-0.0493, -0.04, 0.0)], 'zy', -0.0075, 0.0075)], bevel=0.0018, cb=0.0))
    s, c = math.sin(0.15), math.cos(0.15)
    def fr(u, v): return (-0.36 + u * c + v * s, -0.062 + v * c - u * s)
    fore = [fr(-0.02, 0.06) + (0.0,), fr(0.02, 0.06) + (0.0,), fr(0.02, -0.055) + (0.007,), fr(-0.02, -0.055) + (0.007,),
            fr(-0.0215, -0.043) + (0.003,), fr(-0.016, -0.0305) + (0.006,), fr(-0.0215, -0.018) + (0.003,),
            fr(-0.016, -0.0055) + (0.006,), fr(-0.0215, 0.007) + (0.003,), fr(-0.016, 0.0195) + (0.006,),
            fr(-0.0215, 0.032) + (0.003,)]                             # (round-crested finger scallops)
    add(g, 'fore_wzB__rubber', hs([K.slab(fore, 'zy', -0.017, 0.017)], bevel=0.006, segs=2, cb=0.0))
    return g


BUILD = {'tennis': tennis}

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
