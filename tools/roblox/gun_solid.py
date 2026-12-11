# SOLID GUNS (owner, 11 Dec 2026: "something about some of these gun models dont look very good.." / "Can you merge
# parts to make a solid gun?"). The worst-reading live models (tools/roblox/fp_audit.py ranks them in first person)
# rebuilt as solid bodies with curvekit.py: each colour's parts drawn as outlines, joined by an exact union into ONE
# closed body and rounded by ONE bevel over the whole (merge()), so the joins get fillets instead of box-on-box seams;
# every round thing turned with enough sides to read round; grooves, vents and teeth CUT into the surface instead of dark
# boxes set on it; the materials split (curvekit.SolidGun: metal / polymer / rubber by slot kind).
#
# Each rebuild keeps its live model's contract: the same key and spots (read from the export report), the moving nodes
# the game uses (mag, charge ...), the silhouette (checked against the live model's own side view) and the grip line.
# Nothing here is live: the owner picks from the before/after sheet, then the upload goes through guns-remodel.
#   blender -b --factory-startup -P tools/roblox/gun_solid.py -- <out_dir> [key ...]     -> <out_dir>/w_<key>.glb
import bpy, bmesh, sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import slab, merge, lathe, circle, add

HERE = os.path.dirname(os.path.abspath(__file__))
REPORT = os.path.join(HERE, '..', '..', 'roblox', 'assets', 'weapons-kit', 'export_report.json')


def live_spots(key):
    r = json.load(open(REPORT, encoding='utf-8'))['w_' + key]
    return {k: tuple(v) for k, v in r['meta']['spots'].items()}


def rect(z0, z1, y0, y1, r=0.0):
    """a rounded rectangle's anchors; r is held under 0.4 of the short side (fillets meeting in the middle of a side
       make a broken outline, and a broken cutter empties the whole body it cuts)"""
    r = min(r, 0.4 * min(abs(z1 - z0), abs(y1 - y0)))
    return [(z0, y0, r), (z1, y0, r), (z1, y1, r), (z0, y1, r)]


def X(w, x=0.0):
    return x - w / 2, x + w / 2


# ============================================================================================ AR: Toy Blaster
def ar_toy():
    """TOY BLASTER, solid: the teal clamshell, its trigger guard and the holed stock are ONE teal body (filleted where
       they meet); the dark barrel, fore grip and front fin one dark body with real vent slots and grip grooves cut in;
       a raised teal spine along the top (part of that body) with the dark rail inlaid ahead and the orange priming
       slide (node "charge", three bumps) riding in a channel down it; a ROUND peep ring (was an octagon) of the live
       size on a tapered teal post filleted into the body; a parting groove round each side, recessed steel pins; a
       rubber grip and butt pad; the orange safety tip turned with its bore;
       the clear dart drum (node "mag") turned round with its rim, hub and ten foam darts; steel screws"""
    key = 'ar@ar_toy'
    g = K.SolidGun('w_' + key)
    g.slot('shell', '3e8a92', 'p'); g.slot('dark', '2b2e35', 'p'); g.slot('rubber', '24272d', 'r')
    g.slot('tip', 'e0702e', 'p'); g.slot('clear', 'cfe6ea', 'g', 0.38); g.slot('foam', 'ddd8c8', 'r')
    g.slot('steel', '9aa1aa', 's')
    g.spots = live_spots(key)
    SY, BY = g.spots['sight'][1], 0.015          # the aim line 0.114, the barrel's axis

    # THE TEAL BODY: clamshell + guard + stock + a raised spine along the top, one union, one round (the stock's top
    # carries on the receiver's line: no ledge under the sight); then the rear sight's tapered post filleted on, the
    # slide's channel down the spine, the parting groove round each side and the pins' counterbores cut
    shell, _ = K.solid([(-0.272, -0.034, 0.016), (-0.25, -0.066, 0.018), (0.215, -0.066, 0.018), (0.252, -0.03, 0.012),
                        (0.252, 0.05, 0.012), (0.226, 0.078, 0), (-0.238, 0.078, 0.02), (-0.272, 0.05, 0.016)],
                       'zy', *X(0.076), r=0.007, ri=0.016, seg=4)
    # the guard's front leg stands on the receiver's underside BEHIND the drum (it ran into the drum's back: critics,
    # 11 Dec), its bar runs back into the grip
    guard = slab([(0.006, -0.05, 0), (0.024, -0.05, 0), (0.024, -0.1, 0.006), (0.09, -0.1, 0), (0.09, -0.124, 0),
                  (0.006, -0.124, 0.012)], 'zy', *X(0.036))       # (a stout bar, the live one's thickness)
    stock, _ = K.solid([(0.222, 0.078, 0), (0.3, 0.073), (0.44, 0.07, 0.014), (0.445, -0.15, 0.014), (0.4, -0.152, 0.016),
                        (0.222, -0.04, 0)], 'zy', *X(0.056), r=0.006, ri=0.012, seg=4)
    spine = slab([(-0.03, 0.07, 0), (0.03, 0.07, 0), (0.025, 0.087, 0.007), (-0.025, 0.087, 0.007)], 'xy', -0.232, 0.212)
    hole = slab(circle(0.352, -0.03, 0.042, 16), 'zy', -0.06, 0.06)
    body = merge([shell, guard, stock, spine], through=[hole], bevel=0.011, segs=3)
    RO, RI, RZ0, RZ1 = 0.0195, 0.0125, 0.226, 0.242         # the peep: the live ring's size, round, a stout wall
    post = slab([(-0.017, 0.07, 0), (0.017, 0.07, 0), (0.0075, SY - RO + 0.003, 0.002), (-0.0075, SY - RO + 0.003, 0.002)],
                'xy', RZ0 + 0.001, RZ1 - 0.001)
    cuts = [slab(rect(-0.036, 0.168, 0.074, 0.12, 0.004), 'zy', -0.026, 0.026)]        # the slide's channel (no tray)
    for sgn in (1, -1):                                                                 # the parting groove
        a, b = sorted((sgn * 0.0365, sgn * 0.05))
        outer = slab(rect(-0.245, 0.218, -0.055, 0.062, 0.02), 'zy', a, b)
        inner = slab(rect(-0.2425, 0.2155, -0.0525, 0.0595, 0.0175), 'zy', a - 0.01, b + 0.01)
        cuts.append(merge([outer], through=[inner], bevel=0.0))
    PINS = ((-0.225, -0.036), (-0.225, 0.04), (0.2, -0.036), (0.2, 0.04))
    for xs in (1, -1):
        for z, y in PINS:                                                               # the pins' counterbores
            cuts.append(lathe([(0.0345 * xs, 0), (0.0345 * xs, 0.0105), (0.05 * xs, 0.0105), (0.05 * xs, 0)],
                              y=y, z=z, axis='x', sides=14))
    add(g, 'body_wzA__shell', merge([body, post], cuts=cuts, bevel=0.004, segs=2, angle=50, cut_bevel=0.0012, cut_segs=1))
    # steel pins, recessed in their counterbores (domed heads just under the surface)
    for xs in (1, -1):
        for z, y in PINS:
            prof = [(0.03 * xs, 0), (0.03 * xs, 0.0085), (0.0362 * xs, 0.0085), (0.0376 * xs, 0.0062), (0.0376 * xs, 0)]
            add(g, 'screw_wzN__steel', lathe(prof, y=y, z=z, axis='x', sides=16))

    # THE DARK FRONT: barrel + fore grip + front fin, vents and grooves cut in
    barrel = lathe([(-0.648, 0), (-0.648, 0.032), (-0.27, 0.032), (-0.255, 0)], y=BY, sides=24)
    fore = slab([(-0.442, -0.052, 0.016), (-0.258, -0.052, 0.016), (-0.258, 0.004, 0), (-0.442, 0.004, 0)],
                'zy', *X(0.06))
    fin = slab([(-0.63, 0.04, 0), (-0.55, 0.04, 0), (-0.578, SY, 0.002), (-0.6, SY, 0.002)], 'zy', *X(0.012))
    vents = [slab(rect(z0, z0 + 0.04, BY - 0.0075, BY + 0.0075, 0.007), 'zy', xa, xb)
             for z0 in (-0.585, -0.515, -0.445) for xa, xb in ((0.022, 0.06), (-0.06, -0.022))]
    grooves = [slab(rect(z0, z0 + 0.011, -0.044, -0.012, 0.004), 'zy', xa, xb)
               for z0 in (-0.42, -0.385, -0.35, -0.315) for xa, xb in ((0.026, 0.06), (-0.06, -0.026))]
    collar = lathe([(-0.296, 0), (-0.296, 0.031), (-0.292, 0.035), (-0.268, 0.035), (-0.268, 0)], y=BY, sides=32)
    add(g, 'barrel_wzB__dark', merge([barrel, fore, fin, collar], cuts=vents + grooves, bevel=0.004, segs=2, cut_segs=1))

    # the toy rail inlaid in the spine ahead of the slide (dark, its teeth cut); the round peep ring on the teal post
    rail = slab(rect(-0.222, -0.048, 0.078, 0.091, 0.002), 'zy', *X(0.04))
    teeth = [slab(rect(z, z + 0.014, 0.084, 0.1), 'zy', -0.05, 0.05) for z in (-0.205, -0.163, -0.121, -0.079)]
    add(g, 'rail_wzB__dark', merge([rail], cuts=teeth, bevel=0.002, segs=2, cut_segs=1))
    ring = lathe([(RZ0, RI), (RZ0, RO), (RZ1, RO), (RZ1, RI)], y=SY, sides=32, closed=True)
    add(g, 'sight_wzB__dark', merge([ring], bevel=0.0016, segs=2))

    # rubber: the raked grip (a palm swell on its back), the butt pad; a dark trigger
    grip = slab([(0.045, -0.054, 0), (0.112, -0.034, 0), (0.15, -0.12), (0.166, -0.2, 0.018), (0.152, -0.222, 0.012),
                 (0.1, -0.226, 0.016), (0.082, -0.16), (0.07, -0.1)], 'zy', *X(0.058))
    add(g, 'grip_wzB__rubber', merge([grip], bevel=0.012, segs=3))
    add(g, 'stock_wzB__rubber', merge([slab(rect(0.436, 0.47, -0.158, 0.078, 0.01), 'zy', *X(0.064))], bevel=0.008))
    trig = slab([(0.029, -0.058, 0), (0.045, -0.058, 0), (0.048, -0.076), (0.041, -0.097, 0.004), (0.033, -0.095, 0.003),
                 (0.035, -0.076)], 'zy', *X(0.016))
    add(g, 'guard_wzB__dark', merge([trig], bevel=0.0018, segs=2))

    # THE PRIMING SLIDE (node "charge"): orange, riding in the spine's channel, its three grip bumps on top
    slide = slab([(-0.03, 0.0738, 0), (0.15, 0.0738, 0), (0.163, 0.085, 0.006), (0.15, 0.095, 0.005), (-0.016, 0.095, 0.005),
                  (-0.03, 0.085, 0.006)], 'zy', *X(0.05))
    ribs = [slab(rect(z, z + 0.012, 0.09, 0.0995, 0.003), 'zy', *X(0.044)) for z in (0.004, 0.038, 0.072)]
    add(g, 'charge_wzN__tip', merge([slide] + ribs, bevel=0.004, segs=2))
    # the safety tip: orange, turned, its bore
    add(g, 'tip_wzN__tip', lathe([(-0.638, 0), (-0.638, 0.036), (-0.643, 0.041), (-0.714, 0.041), (-0.72, 0.035),
                                  (-0.72, 0.022), (-0.716, 0.019), (-0.686, 0.019), (-0.686, 0)], y=BY, sides=32))

    # THE DART DRUM (node "mag"): the clear drum, its dark rim, hub and neck as one, ten foam darts (orange tips left)
    DZ, DY, DR = -0.108, -0.17, 0.104
    add(g, 'mag_wzN__clear', lathe([(-0.03, 0), (-0.03, DR - 0.012), (-0.027, DR - 0.006), (0.027, DR - 0.006),
                                    (0.03, DR - 0.012), (0.03, 0)], y=DY, z=DZ, axis='x', sides=40))
    rim = lathe([(-0.036, DR - 0.01), (-0.036, DR + 0.005), (0.036, DR + 0.005), (0.036, DR - 0.01)],
                y=DY, z=DZ, axis='x', sides=40, closed=True)
    hub = lathe([(-0.038, 0), (-0.038, 0.03), (0.038, 0.03), (0.038, 0)], y=DY, z=DZ, axis='x', sides=20)
    neck = slab([(-0.16, -0.086, 0.006), (-0.055, -0.086, 0.006), (-0.055, -0.03, 0), (-0.16, -0.03, 0)], 'zy',
                *X(0.052))
    add(g, 'mag_wzB__dark', merge([neck, rim, hub], bevel=0.003, segs=2))
    for k in range(10):
        a = 2 * math.pi * k / 10 + math.pi / 10
        cz, cy = DZ + 0.066 * math.cos(a), DY + 0.066 * math.sin(a)
        add(g, 'mag_wzN__foam', lathe([(-0.022, 0), (-0.022, 0.0105), (0.026, 0.0105), (0.028, 0.008), (0.028, 0)],
                                      y=cy, z=cz, axis='x', sides=8, start=math.pi / 8))
        add(g, 'mag_wzN__tip', lathe([(-0.0315, 0), (-0.0315, 0.007), (-0.027, 0.011), (-0.0215, 0.011), (-0.0215, 0)],
                                     y=cy, z=cz, axis='x', sides=8, start=math.pi / 8))
    return g


def inlay(g, cut_list, floor_piece, z0, z1, y0, y1, r, xface, depth=0.006, lift=0.0015):
    """a pocket sunk `depth` into both side faces (at +-xface) of a merged body, a coloured plate on its floor: the
       cutters go into cut_list (merge(cuts=...)), the plates straight into floor_piece"""
    e = 0.0005
    for sgn in (1, -1):
        a, b = sorted((sgn * (xface - depth), sgn * (xface + 0.03)))
        cut_list.append(slab(rect(z0, z1, y0, y1, r), 'zy', a, b))
        a, b = sorted((sgn * (xface - depth - 0.002), sgn * (xface - depth + lift)))
        add(g, floor_piece, merge([slab(rect(z0 + e, z1 - e, y0 + e, y1 - e, max(r - e, 0.0)), 'zy', a, b)],
                                  bevel=0.0008, segs=1))


def inlay_poly(g, cut_list, floor_piece, outer, inner, xface, depth=0.004, lift=0.0012, grooves=()):
    """inlay() for any outline: outer [(z, y[, r])] the pocket, inner (a little inside it) the plate; grooves = [(z0, z1,
       y0, y1)] rects cut across the plate's face (a stippled grip panel)"""
    for sgn in (1, -1):
        a, b = sorted((sgn * (xface - depth), sgn * (xface + 0.03)))
        cut_list.append(slab(outer, 'zy', a, b))
        a, b = sorted((sgn * (xface - depth - 0.002), sgn * (xface - depth + lift)))
        cs = []
        for z0, z1, y0, y1 in grooves:
            c0, c1 = sorted((sgn * (xface - depth + lift - 0.0007), sgn * (xface + 0.01)))
            cs.append(slab(rect(z0, z1, y0, y1, 0.0008), 'zy', c0, c1))
        add(g, floor_piece, merge([slab(inner, 'zy', a, b)], cuts=cs, bevel=0.0009, segs=1, cut_bevel=0.0))


def _cross_z(poly, y):
    """the z where a closed polyline [(z, y)] crosses the height y"""
    out = []
    for (z0, y0), (z1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 - y) * (y1 - y) <= 0 and y0 != y1:
            out.append(z0 + (z1 - z0) * (y - y0) / (y1 - y0))
    return out


def corners(pts, r):
    """a polygon [(z, y)] (gunkit.raked's) as anchors with round corners r"""
    return [(a, b, r) for a, b in pts]


# ============================================================================================ BANANA: the Peel Shooter
def banana():
    """THE PEEL SHOOTER, solid: the receiver (crowned sides, not a flat plate), its lower housing and the thumbhole stock
       are ONE sage body, filleted where they meet; the dark insets are real pockets 6 mm deep with dark plates in them;
       a charcoal top deck with its slots cut, the sights on it; a contoured rubber butt pad with its grooves cut across
       the back (it was a flat black slab at the camera); a rubber grip with a crowned back, a charcoal guard, a steel
       trigger; the crown muzzle turned round (32 sides) with its four notches cut. The hand of bananas (node "mag") is
       the live one's moulded hand on its charcoal clip"""
    import gun_batch_c as GC
    import gunkit
    from gunkit import raked
    import gun_sights as SG
    g = K.SolidGun('w_banana')
    g.slot('body', '5b7151', 'p'); g.slot('frame', '444851', 'p'); g.slot('dark', '353840', 'p')
    g.slot('rubber', '24272d', 'r'); g.slot('pad', '3b3f46', 'r'); g.slot('steel', 'b5bbc4', 's'); g.slot('metal', '444851', 'm')
    g.slot('black', '16171b', 'p'); g.slot('panel', '555a62', 'r')
    g.slot('dk', '444851', 'm')
    g.spots = live_spots('banana')
    SY, TOP, XF = 0.068, 0.05, 0.031

    # THE SAGE BODY: receiver + lower housing + stock (the live outline, thumb hole through), one union, one round;
    # then the insets, and a channel down the top that the charcoal deck lies in flush (no teeth above the line)
    rec, _ = K.solid([(-0.30, -0.026, 0.014), (0.16, -0.026, 0.016), (0.16, TOP, 0.016), (-0.30, TOP, 0.014)], 'zy', -XF, XF,
                     r=0.005, ri=0.012, seg=4)
    low = slab([(-0.10, -0.042, 0.008), (0.16, -0.042, 0.006), (0.16, -0.012, 0), (-0.10, -0.012, 0)], 'zy', -XF + 0.002,
               XF - 0.002)
    stock, _ = K.solid([(0.145, 0.042, 0), (0.212, 0.042, 0.008), (0.212, -0.075, 0.008), (0.185, -0.075, 0.012),
                        (0.145, -0.04, 0)], 'zy', -0.028, 0.028, r=0.005, ri=0.011, seg=4)
    hole = slab(rect(0.172, 0.198, -0.045, 0.018, 0.011), 'zy', -0.05, 0.05)
    cuts = [slab(rect(-0.294, 0.154, TOP - 0.0075, TOP + 0.03, 0.003), 'zy', -0.0245, 0.0245)]
    for z0, z1, y0, y1 in ((-0.272, -0.206, -0.008, 0.03), (-0.19, -0.124, -0.008, 0.03), (-0.04, 0.128, -0.014, 0.026)):
        inlay(g, cuts, 'body_wzN__dark', z0, z1, y0, y1, 0.008, XF)
    add(g, 'body_wzA__body', merge([rec, low, stock], through=[hole], cuts=cuts, bevel=0.005, segs=3, cut_bevel=0.0015))

    # the charcoal top deck lying flush in its channel, its rail slots cut (below the top line); the sights on it
    deck = slab(rect(-0.292, 0.152, TOP - 0.0075, TOP + 0.0008, 0.002), 'zy', -0.024, 0.024)
    slots = [slab(rect(z, z + 0.008, TOP - 0.003, TOP + 0.01), 'zy', -0.03, 0.03) for z in
             [-0.26 + 0.03 * k for k in range(7)]]
    add(g, 'body_wzB__frame', merge([deck], cuts=slots, bevel=0.0015, segs=2, cut_segs=1))
    SG.notch(g, 'sight_wzN__frame', 0.068, SY, TOP, 0.03, depth=0.016, nw=0.34, nd=0.0065, c=0.002)
    SG.blade(g, 'sight_wzN__frame', -0.282, SY, TOP, w=0.012, depth=0.016)

    # the butt pad (a lighter rubber than the grip): flat across the back seen from the side as the live one, domed
    # across its width seen from above, three grooves cut across
    pad, _ = K.solid([(0.203, -0.019, 0), (0.219, -0.019, 0.007), (0.2245, 0.0), (0.219, 0.019, 0.007),
                      (0.203, 0.019, 0)], 'zx', -0.077, 0.045, r=0.007, seg=3)
    grooves = [slab(rect(0.2185, 0.24, y - 0.0026, y + 0.0026, 0.002), 'zy', -0.013, 0.013) for y in (0.02, -0.016, -0.052)]
    add(g, 'stock_wzB__pad', merge([pad], cuts=grooves, bevel=0.0, cut_bevel=0.001, cut_segs=2))

    # the rubber grip (crowned), the charcoal guard, the steel trigger
    GZ, GY, GL, GD, GR = 0.098, -0.094, 0.12, 0.044, -0.25
    grip, _ = K.solid(corners(raked(GZ, GY, GL, GD, GR), 0.012), 'zy', -0.02, 0.02, r=0.006, ri=0.011, seg=4)
    gcuts = []
    pz, py = GZ - 0.008 * math.sin(GR), GY - 0.008 * math.cos(GR)          # the live grip's window panel: a shallow
    inlay_poly(g, gcuts, 'grip_wzN__panel', corners(raked(pz, py, 0.07, 0.02, GR), 0.006),   # grey inset, ribbed
               corners(raked(pz, py, 0.069, 0.019, GR), 0.0055), 0.02, depth=0.0016,
               grooves=[(pz - 0.04, pz + 0.04, py + d - 0.0011, py + d + 0.0011) for d in (-0.02, -0.007, 0.006, 0.019)])
    add(g, 'grip_wzB__rubber', merge([grip], cuts=gcuts, bevel=0.0, cut_bevel=0.001, cut_segs=2))
    # the guard: its front leg rooted up in the receiver's underside, clear of the magazine's clip, a stouter bar
    gd = slab([(-0.002, -0.088, 0.012), (0.072, -0.088, 0.012), (0.072, -0.03, 0.012), (-0.002, -0.03, 0.012)], 'zy',
              -0.009, 0.009)
    gdh = slab([(0.011, -0.075, 0.008), (0.09, -0.075, 0.008), (0.09, -0.02, 0.008), (0.011, -0.02, 0.008)], 'zy',
               -0.02, 0.02)
    add(g, 'guard_wzB__frame', merge([gd], through=[gdh], bevel=0.0025, segs=2))
    add(g, 'trigger_wzN__dk', merge([slab([(0.03, -0.038, 0), (0.041, -0.038, 0), (0.039, -0.052), (0.037, -0.069, 0.003),
                                              (0.03, -0.069, 0.002), (0.031, -0.052)], 'zy', -0.007, 0.007)],
                                       bevel=0.0018, segs=2))
    # the magazine release: a round steel button on the right, just behind the clip
    add(g, 'trigger_wzN__steel', merge([lathe([(0.028, 0), (0.028, 0.0058), (0.0345, 0.0058), (0.036, 0.0045), (0.036, 0)],
                                              y=-0.027, z=-0.002, axis='x', sides=20)], bevel=0.0))

    # the crown muzzle: turned round, its bore, four round notches cut in the lip; a black disc down the bore
    crown = lathe([(-0.29, 0), (-0.29, 0.024), (-0.31, 0.024), (-0.33, 0.026), (-0.35, 0.0335), (-0.3625, 0.0335),
                   (-0.3625, 0.018), (-0.333, 0.018), (-0.333, 0)], sides=32)
    notches = [slab(circle(0.026 * math.cos(a), 0.026 * math.sin(a), 0.0075, 14), 'xy', -0.37, -0.3555)
               for a in (math.pi / 4 + k * math.pi / 2 for k in range(4))]
    add(g, 'muzzle_wzB__metal', merge([crown], cuts=notches, bevel=0.0015, segs=2, cut_segs=1))
    add(g, 'muzzle_wzN__black', lathe([(-0.3336, 0), (-0.3336, 0.0176), (-0.3328, 0.0176), (-0.3328, 0)], sides=24))

    # THE MAGAZINE (node "mag"): a charcoal clip (crowned) and the live gun's moulded hand of bananas
    # the clip: the receiver's width at the top, flaring to a SOCKET open underneath that the stems go up into (they
    # passed through its walls: critics, 11 Dec)
    clip = slab([(-0.0305, -0.036, 0.004), (0.0305, -0.036, 0.004), (0.041, -0.07, 0.005), (-0.041, -0.07, 0.005)], 'xy',
                -0.078, -0.012)
    sock = slab(rect(-0.071, -0.019, -0.038, 0.038, 0.008), 'zx', -0.09, -0.056)
    add(g, 'mag_wzB__frame', merge([clip], cuts=[sock], bevel=0.004, segs=3, cut_bevel=0.0015))
    live = GC.banana()
    for (node, slot), bm in live.pieces.items():
        if node.startswith('mag') and slot in ('nana', 'stalk', 'tip'):
            if slot not in g.slots:
                sl = live.slots[slot]
                g.slot(slot, {'nana': 'c4a743'}.get(slot, sl['color']), sl.get('kind', 'p'))   # (a riper yellow)
            fixed = bm.copy()       # (the live hand's faces are wound inwards: 9285 of its 9342 corners face in)
            bmesh.ops.recalc_face_normals(fixed, faces=fixed.faces)
            add(g, '%s__%s' % (node, slot), fixed)
    g.origins['mag'] = (0.0, -0.13, -0.078)
    g.hat = ((0.0, TOP, 0.115), 0.1)
    return g


# ============================================================================================ WATER: the Water Pistol
def water():
    """THE WATER PISTOL, solid: the shell (crowned sides; the live back line with big fillets and serrations cut across
       it, where the camera sits: it was a flat chamfered slab), the barrel housing, the strut to the tank, the pump's tube and its bracket are ONE grey body,
       filleted where they meet; its two dark insets real pockets with dark plates; steel screws turned; the clear tank
       a rounded tube with rounded blue caps and a filler cap; the water inside (node "water"); the ribbed blue pump
       sleeve turned with round ribs (node "pump"); the blue nozzle turned with its bore; the grip moulded into the
       grey body with stippled rubber panels set in its sides (node "grip"); a charcoal guard, a blue trigger"""
    import gun_sights as SG
    g = K.SolidGun('w_water')
    g.slot('body', 'a7adb5', 'p'); g.slot('frame', '444851', 'p'); g.slot('accent', '3f78a3', 'p')
    g.slot('rubber', '2b2e35', 'r'); g.slot('black', '16171b', 'p'); g.slot('steel', '9aa1aa', 's')
    g.slot('glass', 'd3e4ee', 'g', 0.28); g.slot('water', '4a98cc')
    g.spots = live_spots('water')
    BY, SY, SZ, XS = 0.01, 0.136, 0.09, 0.028

    # THE GREY BODY
    SH = [(-0.125, -0.02, 0.01), (-0.125, 0.0465, 0.006), (0.04, 0.0465, 0.006), (0.05, 0.12, 0.014), (0.134, 0.12, 0.026),
          (0.152, 0.07, 0.03), (0.125, -0.036, 0.014), (-0.03, -0.036, 0.012)]     # (the live back line, big fillets)
    shell, _ = K.solid(SH, 'zy', -XS, XS, r=0.007, ri=0.016, seg=4)
    housing = lathe([(-0.236, 0), (-0.236, 0.026), (-0.11, 0.026), (-0.11, 0)], y=BY, sides=28)
    # the pump's tube runs from the front bracket back into a lug under the body's front: held at both ends, the
    # sleeve slides on it (it ended in mid-air: the owner, 11 Dec, "a piece that just sticks out")
    PY = -0.045          # the pump's line (3 mm lower: the tank's clamp ring clears the sleeve)
    tube = lathe([(-0.2575, 0), (-0.2575, 0.0135), (-0.1, 0.0135), (-0.1, 0)], y=PY, sides=24)   # (ends inside the bracket)
    chin = lathe([(-0.14, 0), (-0.14, 0.0175), (-0.128, 0.0175), (-0.128, 0)], y=PY, sides=28)   # (a collar where it enters)
    lug, _ = K.solid([(-0.132, -0.0555, 0.009), (-0.092, -0.0555, 0.009), (-0.066, -0.03, 0), (-0.132, 0.0, 0)], 'zy',
                     -0.017, 0.017, r=0.004, ri=0.008, seg=3)
    cuts = []
    inlay(g, cuts, 'body_wzN__frame', -0.1, 0.008, -0.016, 0.028, 0.01, XS, depth=0.005)
    inlay(g, cuts, 'body_wzN__frame', 0.072, 0.124, 0.064, 0.1, 0.01, XS, depth=0.005)
    add(g, 'body_wzA__body', merge([shell, housing, tube, lug, chin], cuts=cuts, bevel=0.005, segs=3, cut_bevel=0.0015))
    # the charcoal rubber grip (the live gun's contrast), rooted up into the body, a ribbed panel cut in each side
    GO = [(0.05, -0.02, 0), (0.132, -0.02, 0), (0.138, -0.06), (0.152, -0.115), (0.158, -0.148, 0.018),
          (0.096, -0.16, 0.02), (0.084, -0.12), (0.071, -0.098), (0.066, -0.076), (0.054, -0.052)]
    grip, _ = K.solid(GO, 'zy', -0.026, 0.026, r=0.008, ri=0.015, seg=4)
    ribs = []
    for sgn in (1, -1):
        a, b = sorted((sgn * 0.0235, sgn * 0.04))
        ribs += [slab([(0.078 + 0.3 * (-0.06 - y), y - 0.0016, 0.0012), (0.13 + 0.3 * (-0.06 - y), y - 0.0016, 0.0012),
                       (0.13 + 0.3 * (-0.06 - y), y + 0.0016, 0.0012), (0.078 + 0.3 * (-0.06 - y), y + 0.0016, 0.0012)],
                      'zy', a, b) for y in (-0.07, -0.084, -0.098, -0.112, -0.126)]
    add(g, 'grip_wzB__rubber', merge([grip], cuts=ribs, bevel=0.0, cut_bevel=0.001, cut_segs=1))
    for xs in (1, -1):
        a, b = 0.026 * xs, 0.0312 * xs
        add(g, 'body_wzN__steel', lathe([(a, 0), (a, 0.0045), (b - 0.0012 * xs, 0.0046), (b, 0.003), (b, 0)],
                                        y=-0.017, z=0.028, axis='x', sides=14))

    # THE NOSE (blue): the nozzle turned with its bore and, ahead of the pump, ONE straight upright bracket that rings
    # the nozzle and holds the front end of the pump's tube (the live gun had a thin grey plate hanging there; round 2
    # a slanted strut: the owner, 11 Dec, "a piece that just sticks out down"); the black plug down the bore
    noz = lathe([(-0.284, 0), (-0.284, 0.0042), (-0.29, 0.0042), (-0.29, 0.0105), (-0.285, 0.012), (-0.262, 0.0165),
                 (-0.248, 0.022), (-0.245, 0.029), (-0.232, 0.029), (-0.228, 0.022), (-0.226, 0)], y=BY, sides=24)
    add(g, 'nozzle_wzN__accent', merge([noz], bevel=0.0012, segs=2))
    bz0, bz1 = -0.259, -0.2448           # (flush against the nozzle's collar: one block, not three rings)
    br = [(-0.026, BY, 0), (-0.026, BY + 0.026, 0.02), (0.026, BY + 0.026, 0.02), (0.026, BY, 0),
          (0.0165, PY, 0), (0.0165, PY - 0.0165, 0.012), (-0.0165, PY - 0.0165, 0.012), (-0.0165, PY, 0)]
    bracket, _ = K.solid(br, 'xy', bz0, bz1, r=0.004, seg=3)
    add(g, 'nozzle_wzB__accent', merge([bracket], bevel=0.0))
    add(g, 'nozzle_wzN__black', lathe([(-0.2843, 0), (-0.2843, 0.0041), (-0.2838, 0.0041), (-0.2838, 0)], y=BY, sides=16))

    # THE TANK (node "tank"): a clear rounded tube, rounded blue end caps and a filler cap; the water (node "water")
    def rr(hx, y0, y1, r): return [(-hx, y0, r), (hx, y0, r), (hx, y1, r), (-hx, y1, r)]
    glass = slab(rr(0.034, 0.047, 0.117, 0.018), 'xy', -0.19, 0.035)
    bore = slab(rr(0.031, 0.05, 0.114, 0.015), 'xy', -0.2, 0.045)
    add(g, 'tank_wzN__glass', merge([glass], through=[bore], bevel=0.0012, segs=2))
    caps = [K.solid(rr(0.038, 0.043, 0.121, 0.021), 'xy', z0, z1, r=0.005, seg=3)[0]
            for z0, z1 in ((-0.205, -0.183), (0.028, 0.05))]
    filler = slab(circle(-0.008, 0.0, 0.011, 20), 'zx', 0.111, 0.127)
    # a blue saddle clamp under the front cap (was a thin grey peg), its legs hugging the barrel housing
    band = lathe([(-0.203, 0.0255), (-0.203, 0.0285), (-0.185, 0.0285), (-0.185, 0.0255)], y=BY, sides=40, closed=True)
    post = slab(rect(-0.2015, -0.1865, BY + 0.024, 0.05, 0.002), 'zy', -0.014, 0.014)
    caps.append(merge([band, post], bevel=0.0018, segs=2))   # (a full clamp ring round the barrel, a post up to the cap)
    # a second ring and saddle further back, so the tank is held along its length, not just at its two ends
    band2 = lathe([(-0.15, 0.0255), (-0.15, 0.0285), (-0.134, 0.0285), (-0.134, 0.0255)], y=BY, sides=40, closed=True)
    saddle = slab(rect(-0.1485, -0.1355, BY + 0.024, 0.05, 0.002), 'zy', -0.014, 0.014)
    caps.append(merge([band2, saddle], bevel=0.0018, segs=2))
    add(g, 'tank_wzB__accent', merge(caps + [filler], bevel=0.002, segs=2))
    WF = 0.0504          # (the water fills the tank to its walls, 1 cm of air at the top: no gap round it)
    water_, _ = K.solid(rr(0.0306, WF, 0.104, 0.0146), 'xy', -0.1826, 0.0276, r=0.003, seg=2)
    add(g, 'water_wzN__water', water_)
    g.origins['water'] = (0.0, WF, -0.0775)

    # THE PUMP (node "pump"): the ribbed blue sleeve, turned, its ribs round
    PZ = 0.002           # (the sleeve sits clear of the front bracket: room to slide back to the chin)
    prof = [(-0.249 + PZ, 0), (-0.249 + PZ, 0.017)]
    for z in (-0.245, -0.224, -0.203, -0.182):
        z += PZ
        prof += [(z, 0.021), (z + 0.007, 0.021), (z + 0.009, 0.024), (z + 0.016, 0.024), (z + 0.018, 0.021)]
    prof += [(-0.172 + PZ, 0.021), (-0.169 + PZ, 0.017), (-0.169 + PZ, 0)]
    add(g, 'pump_wzB__accent', lathe(prof, y=PY, sides=24))
    g.origins['pump'] = (0.0, PY, -0.2085 + PZ)

    # the charcoal guard, the blue trigger
    gd = slab([(-0.036, -0.088, 0.018), (0.058, -0.088, 0.018), (0.058, -0.026, 0.018), (-0.036, -0.026, 0.018)], 'zy',
              -0.008, 0.008)
    gdh = slab([(-0.024, -0.076, 0.01), (0.046, -0.076, 0.01), (0.046, -0.01, 0.01), (-0.024, -0.01, 0.01)], 'zy',
               -0.02, 0.02)
    add(g, 'guard_wzB__frame', merge([gd], through=[gdh], bevel=0.003, segs=2))
    add(g, 'trigger_wzN__accent', merge([slab([(0.004, -0.028, 0), (0.02, -0.028, 0), (0.016, -0.05), (0.019, -0.068, 0.003),
                                               (0.009, -0.068, 0.003), (0.004, -0.05)], 'zy', -0.005, 0.005)],
                                        bevel=0.0015, segs=2))
    # toy sights on the aim line: the notch on the hump, the blade on the tank's front cap
    SG.notch(g, 'sight_wzN__frame', 0.08, SY, 0.113, 0.03, depth=0.012, nw=0.34, nd=0.0075, c=0.003)
    SG.blade(g, 'sight_wzN__frame', -0.194, SY, 0.1195, w=0.008, depth=0.012)
    g.hat = ((0.0, 0.12, 0.115), 0.05)
    return g


BUILD = {'ar@ar_toy': ar_toy, 'banana': banana, 'water': water}

if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out_dir = argv[0] if argv else '.'
    keys = argv[1:] or list(BUILD)
    os.makedirs(out_dir, exist_ok=True)
    for key in keys:
        g = BUILD[key]()
        path, lo, hi, tris, n = g.export(out_dir)
        for (node, slot), bm in sorted(g.pieces.items()):
            print('  PIECE %s__%s %d tris' % (node, slot, sum(len(f.verts) - 2 for f in bm.faces)))
        print('BUILT', key, tris, 'tris', n, 'pieces', 'lo', lo, 'hi', hi, '->', path)
