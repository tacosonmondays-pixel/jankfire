# THE MINIGUN MIX (key 'minigun'). Owner, 11 Dec 2026: "Do the joke guns in the mix look too" (main: the base guns'
# recipe). A real hand-held six-barrel rotary read (an M134-type gun cut down to carry): six satin steel barrels with
# recessed bores round a spindle with a hex nut at the muzzles, held by two scalloped clamps and a fluted rotor, spinning
# in front of a round gear housing with turned rings; the drive motor forward on the right of the housing, along the
# barrels (a plain body, end caps, a band of radial fins, two straps, a connector); a boxy olive receiver with a crowned
# top cover (inset 2 mm: its seam) on a front hinge with one rear catch, a full-length belt-line step on both sides, a
# blank plate on the right, a switch block and lever at the left rear, an end plate; a D carry handle (two posts and a
# round bar in a grooved rubber sleeve: the hat sits on it); a vertical front grip on a clamp under the housing, a raked
# pistol grip, a guard bar and the trigger; under the receiver a khaki ammo can on a dark mount seam with stamped bands,
# a lid lip, a front latch and a front bail; the belt rises out of a throat on the can's left up a C of flexible link
# chute standing off the gun's left side (the side first person sees) into a feeder housing on the receiver, the belt's
# brass rounds showing end on through a slot along it.
# The moving parts are the live ones: "barrels" turns about the gun's own axis round its live pivot (0, 0, -0.45);
# "box" (the can with its throat and chute) drops off in the reload and the new one comes up with the belt.
# Colours, two tones and one accent: olive drab (the receiver) and a khaki drab (the can), dark grey gunmetal (housing,
# motor, clamps, rotor, chute, handle posts, small parts) against black polymer grips and rubber, satin steel barrels;
# brass only on the rounds in the chute. Same key and spots as the live Minigun. Wrap zones: A (normal) = the receiver
# and the can; B (reverse) = the barrels, housing, motor, handle and grips; N = the rest. Judged GO (mgn7): actual YES,
# Rivals YES 7, player 8/8/8, modeller 8/8/8.
#   blender -b --factory-startup -P tools/roblox/gun_rotary.py -- <out_dir>
import bpy, bmesh, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import slab, merge, add, circle
from gun_solid import live_spots, rect
from gun_m4test import C, hs, lathe      # (the M4's helpers; importing it sets the phone knobs)

RB, BR = 0.0335, 0.0125                          # the barrels' circle and each barrel's radius
ANG = [90 + 60 * k for k in range(6)]            # (one barrel at the top)


def vlathe(prof, x0=0.0, z0=0.0, sides=48, closed=False):
    """a solid of revolution about the vertical line through (x0, z0): prof [(height y, radius)]"""
    bm = lathe(list(prof), sides=sides, closed=closed)
    for v in bm.verts:
        ox, oy, oz = v.co
        v.co = (ox + x0, -(oz + z0), -oy)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def sector(cx, cy, r0, r1, a0, a1, n=8):
    """an annular sector in the 'xy' plane (degrees)"""
    outer = [(cx + r1 * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r1 * math.sin(math.radians(a0 + (a1 - a0) * k / n)))
             for k in range(n + 1)]
    inner = [(cx + r0 * math.cos(math.radians(a1 - (a1 - a0) * k / n)), cy + r0 * math.sin(math.radians(a1 - (a1 - a0) * k / n)))
             for k in range(n + 1)]
    return C(outer + inner)


def clamp_disc(z0, z1, r, rs=0.0115):
    """a barrel clamp: a disc scalloped between the barrels"""
    disc = lathe([(z0, 0), (z0, r - 0.0015), (z0 - 0.0015, r), (z1 + 0.0015, r), (z1, r - 0.0015), (z1, 0)], y=0.0, sides=36)
    cuts = [lathe([(z0 + 0.003, 0), (z0 + 0.003, rs), (z1 - 0.003, rs), (z1 - 0.003, 0)], x=(r + 0.0045) * math.cos(math.radians(a)),
                  y=(r + 0.0045) * math.sin(math.radians(a)), sides=12) for a in range(0, 360, 60)]
    return hs([disc], cuts=cuts, bevel=0.0012, cb=0)


def rotary():
    key = 'minigun'
    g = K.SolidGun('w_' + key)
    g.slot('olive', '545a48', 'p'); g.rough['olive'] = 0.62           # (olive drab: the receiver)
    g.slot('can', '625f4a', 'p'); g.rough['can'] = 0.66               # (a khaki drab: the can)
    g.slot('gun', '4b5058', 'm'); g.rough['gun'] = 0.5                # (dark grey gunmetal, apart from the black polymer)
    g.slot('poly', '26292d', 'p'); g.rough['poly'] = 0.7              # (the grips)
    g.slot('steel', '7e858e', 'm'); g.rough['steel'] = 0.66           # (the barrels: satin steel, a step lighter than the drum)
    g.slot('rubber', '1f2124', 'r')
    g.slot('brass', '9c8450', 's'); g.rough['brass'] = 0.45           # (the rounds: the one accent)
    g.slot('void', '060708', 'm')
    g.spots = live_spots(key)
    g.origins['barrels'] = (0.0, 0.0, -0.45)                    # (the live pivot)

    # ---------------------------------------------------------------- THE BARRELS (node barrels): they spin about z
    for a in ANG:
        cx, cy = RB * math.cos(math.radians(a)), RB * math.sin(math.radians(a))
        add(g, 'barrels_wzB__steel', lathe([(-0.236, 0), (-0.236, BR), (-0.733, BR), (-0.736, BR - 0.0012), (-0.745, BR - 0.0012),
                                            (-0.745, 0.0066), (-0.729, 0.0066), (-0.729, 0)], x=cx, y=cy, sides=16))
        add(g, 'barrels_wzN__void', lathe([(-0.7293, 0), (-0.7293, 0.0065), (-0.7289, 0.0065), (-0.7289, 0)], x=cx, y=cy, sides=12))
    add(g, 'barrels_wzN__gun', clamp_disc(-0.716, -0.692, 0.0545))                  # (the front clamp)
    add(g, 'barrels_wzN__gun', clamp_disc(-0.472, -0.448, 0.0545))                   # (the mid clamp)
    rot = lathe([(-0.238, 0), (-0.238, 0.052), (-0.234, 0.056), (-0.224, 0.056), (-0.222, 0.053), (-0.218, 0.053), (-0.216, 0.056),
                 (-0.206, 0.056), (-0.202, 0.052), (-0.202, 0)], y=0.0, sides=36)
    cuts = [lathe([(-0.235, 0), (-0.235, 0.0095), (-0.205, 0.0095), (-0.205, 0)], x=0.06 * math.cos(math.radians(a)),
                  y=0.06 * math.sin(math.radians(a)), sides=12) for a in range(0, 360, 60)]
    add(g, 'barrels_wzN__gun', hs([rot], cuts=cuts, bevel=0.0012, cb=0))          # (the fluted rotor)
    add(g, 'barrels_wzN__gun', lathe([(-0.73, 0), (-0.73, 0.013), (-0.709, 0.013),
                                      (-0.17, 0.013), (-0.17, 0)], y=0.0, sides=24))  # (the spindle)
    add(g, 'barrels_wzN__gun', lathe([(-0.752, 0), (-0.752, 0.0135), (-0.75, 0.0165), (-0.728, 0.0165), (-0.728, 0)], y=0.0, sides=12))  # (its hex nut)

    # ---------------------------------------------------------------- THE HOUSING (node housing): the gear case, round
    add(g, 'housing_wzB__gun', lathe([(-0.088, 0), (-0.088, 0.064), (-0.094, 0.068), (-0.11, 0.068), (-0.112, 0.0705), (-0.122, 0.0705),
                                      (-0.124, 0.068), (-0.176, 0.068), (-0.178, 0.0705), (-0.188, 0.0705), (-0.19, 0.068),
                                      (-0.198, 0.066), (-0.2, 0.058), (-0.2, 0)], y=0.0, sides=40))

    # ---------------------------------------------------------------- THE RECEIVER (node body): olive, recessed panels
    out = slab(C([(-0.094, 0.056), (0.16, 0.056, 0.016), (0.198, 0.024, 0.022), (0.198, -0.046, 0.018), (0.17, -0.076, 0.012),
                  (-0.094, -0.076)]), 'zy', -0.068, 0.068)
    ribs = [slab(C(rect(-0.097, 0.201, -0.044, -0.024)), 'zy', -0.0715, 0.0715)]   # (a full-length step: the lower casting's belt line)
    add(g, 'body_wzA__olive', hs([out] + ribs, bevel=0.005, segs=2))
    cover = slab(C([(-0.066, 0.05), (0.066, 0.05), (0.066, 0.06, 0.006), (0.034, 0.0685, 0, 's'), (-0.034, 0.0685, 0, 's'),
                    (-0.066, 0.06, 0.006)]), 'xy', -0.092, 0.156)
    add(g, 'body_wzA__olive', hs([cover], bevel=0.003))       # (the top cover, 2 mm in from the sides: its seam)
    add(g, 'body_wzN__gun', lathe([(-0.05, 0), (-0.05, 0.0055), (0.05, 0.0055), (0.05, 0)], y=0.058, z=-0.09, axis='x', sides=16))  # (its hinge)
    add(g, 'body_wzN__gun', hs([slab(C(rect(-0.022, 0.022, 0.06, 0.0715, 0.003)), 'xy', 0.146, 0.164)], bevel=0.0012))  # (the cover's catch)
    add(g, 'body_wzN__gun', hs([slab(C(rect(0.03, 0.092, -0.014, 0.02, 0.003)), 'zy', 0.067, 0.0695)], bevel=0.0006))   # (a blank plate)
    add(g, 'body_wzN__gun', hs([slab(C(rect(0.148, 0.178, -0.006, 0.026, 0.003)), 'zy', -0.0745, -0.064),
                                slab(C([(0.156, 0.02), (0.164, 0.02), (0.17, 0.042, 0.002), (0.162, 0.044, 0.002)]), 'zy', -0.073, -0.066)],
                               bevel=0.001))                  # (the switch block and its lever)
    add(g, 'body_wzN__gun', hs([slab(C(rect(-0.05, 0.05, -0.052, 0.04, 0.008)), 'xy', 0.196, 0.204)], bevel=0.0015))    # (the end plate)
    add(g, 'body_wzN__gun', hs([slab(C(rect(-0.094, -0.054, -0.072, -0.016, 0.006)), 'zy', -0.112, -0.062)], bevel=0.002))  # (the feeder)

    # ---------------------------------------------------------------- THE MOTOR (node motor): right of the housing, along it
    MX, MY = 0.072, -0.03
    add(g, 'motor_wzB__gun', lathe([(-0.206, 0), (-0.206, 0.016), (-0.202, 0.022), (-0.196, 0.025), (-0.19, 0.026), (-0.096, 0.026),
                                    (-0.094, 0.0235), (-0.08, 0.0235), (-0.078, 0.019), (-0.072, 0.019), (-0.072, 0)],
                                   x=MX, y=MY, sides=28))   # (the body, the front end cap, the rear cap and connector)
    for k in range(10):                                        # (radial fins along the motor)
        a = math.radians(18 + 36 * k); ca, sa = math.cos(a), math.sin(a)
        pts = [(MX + r * ca - t * sa, MY + r * sa + t * ca) for r, t in ((0.0245, -0.0008), (0.0315, -0.0008), (0.0315, 0.0008), (0.0245, 0.0008))]
        add(g, 'motor_wzN__gun', slab(C(pts), 'xy', -0.17, -0.12))
    add(g, 'motor_wzN__gun', lathe([(0.096, 0), (0.096, 0.0075), (0.1035, 0.0075), (0.105, 0.006), (0.105, 0)], y=MY, z=-0.088, axis='x', sides=16))
    add(g, 'motor_wzN__gun', hs([lathe([(z0, 0), (z0, 0.0285), (z0 + 0.009, 0.0285), (z0 + 0.009, 0)], x=MX, y=MY, sides=28)
                                 for z0 in (-0.186, -0.106)], bevel=0.001))   # (the bracket: two straps, sunk in the housing)
    # ---------------------------------------------------------------- THE HANDLE (node handle): two posts, a round bar
    posts = [slab(C([(z0, 0.062), (z1, 0.062), (z1, 0.15, 0.01), (z0, 0.15, 0.01)]), 'zy', -0.0145, 0.0145)
             for z0, z1 in ((-0.072, -0.044), (0.12, 0.148))]
    bar = lathe([(-0.06, 0), (-0.06, 0.0098), (0.136, 0.0098), (0.136, 0)], y=0.137, sides=20)
    add(g, 'handle_wzB__gun', hs(posts + [bar], bevel=0.002))
    sl = [(-0.036, 0), (-0.036, 0.0115), (-0.034, 0.013)]
    for k in range(5):
        z = -0.022 + 0.026 * k
        sl += [(z, 0.013), (z + 0.001, 0.0116), (z + 0.004, 0.0116), (z + 0.005, 0.013)]
    sl += [(0.11, 0.013), (0.112, 0.0115), (0.112, 0)]
    add(g, 'handle_wzN__rubber', lathe(sl, y=0.137, sides=16))   # (the grooved sleeve; the hat sits on its top, y 0.15)

    # ---------------------------------------------------------------- THE FRONT GRIP (node fore): on a clamp
    add(g, 'fore_wzB__poly', hs([slab(C(rect(-0.172, -0.128, -0.086, -0.062, 0.003)), 'zy', -0.02, 0.02)], bevel=0.0015))
    fp = [(-0.208, 0), (-0.208, 0.016), (-0.204, 0.0195), (-0.196, 0.0195), (-0.192, 0.0182)]
    for k in range(4):
        y = -0.18 + 0.012 * k
        fp += [(y, 0.0188), (y + 0.006, 0.0182)]
    fp += [(-0.1, 0.0182), (-0.094, 0.02), (-0.082, 0.02), (-0.082, 0)]
    add(g, 'fore_wzB__poly', vlathe(fp, x0=0.0, z0=-0.15, sides=20))

    # ---------------------------------------------------------------- THE GRIP, GUARD AND TRIGGER
    gp = slab(C([(0.106, -0.07), (0.168, -0.07), (0.19, -0.2, 0.006), (0.182, -0.216, 0.006), (0.152, -0.214, 0.006),
                 (0.134, -0.13, 0, 's'), (0.112, -0.09, 0.004)]), 'zy', -0.0165, 0.0165)
    add(g, 'grip_wzB__poly', hs([gp], bevel=0.005, segs=2))
    add(g, 'guard_wzN__gun', hs([slab(C([(0.062, -0.072), (0.074, -0.072), (0.074, -0.116, 0.004), (0.136, -0.116), (0.136, -0.129),
                                         (0.07, -0.129, 0.008), (0.062, -0.12, 0.004)]), 'zy', -0.008, 0.008)], bevel=0.002))
    add(g, 'trigger_wzN__gun', hs([slab(C([(0.087, -0.074), (0.103, -0.074), (0.103, -0.088, 0, 's'), (0.112, -0.104, 0.003),
                                           (0.102, -0.11, 0.003), (0.087, -0.09, 0, 's')]), 'zy', -0.0055, 0.0055)], bevel=0.0015))

    # ---------------------------------------------------------------- THE CAN (node box): olive, the chute and its belt
    can = slab(C(rect(-0.088, 0.058, -0.25, -0.086, 0.008)), 'zy', -0.07, 0.07)
    ribs = [slab(C(rect(-0.0905, 0.0605, y0, y1, 0.009)), 'zy', -0.0725, 0.0725) for y0, y1 in ((-0.182, -0.172), (-0.216, -0.206))]
    lip = slab(C(rect(-0.092, 0.062, -0.106, -0.096, 0.01)), 'zy', -0.074, 0.074)
    add(g, 'box_wzA__can', hs([can, lip] + ribs, bevel=0.003, segs=1))
    add(g, 'box_wzN__gun', hs([slab(C(rect(-0.084, 0.054, -0.088, -0.074, 0.003)), 'zy', -0.064, 0.064)], bevel=0.0015))   # (the dark mount seam)
    add(g, 'box_wzN__gun', hs([slab(C(rect(-0.016, 0.016, -0.114, -0.09, 0.003)), 'xy', -0.096, -0.086)], bevel=0.0012))   # (the latch)
    add(g, 'box_wzN__gun', hs([slab(C(rect(-0.042, 0.042, -0.168, -0.124, 0.006)), 'xy', -0.0935, -0.0865)],
                              through=[slab(C(rect(-0.034, 0.034, -0.16, -0.118, 0.003)), 'xy', -0.1, -0.08)], bevel=0.001))  # (the bail)
    ZC, YC = -0.074, -0.1                                      # (the chute: a C curving forward and up, standing off the gun's left)
    add(g, 'box_wzN__gun', hs([slab(C(rect(-0.092, -0.056, -0.17, -0.13, 0.004)), 'zy', -0.112, -0.066)], bevel=0.0015))   # (the can's throat)
    ch = slab(sector(ZC, YC, 0.041, 0.059, 90, 270, n=24), 'zy', -0.106, -0.07)
    slot = slab(sector(ZC, YC, 0.0445, 0.0555, 100, 260, n=20), 'zy', -0.112, -0.099)
    add(g, 'box_wzN__gun', hs([ch], cuts=[slot], bevel=0.0018, cb=0))
    for a in range(100, 261, 20):                              # (the links: proud joints)
        add(g, 'box_wzN__gun', hs([slab(sector(ZC, YC, 0.0385, 0.0615, a - 2.4, a + 2.4, n=2), 'zy', -0.1085, -0.0675)], bevel=0.0008))
    for a in range(110, 251, 20):                              # (the belt's rounds, end on, through the slot)
        rz, ry = ZC + 0.05 * math.cos(math.radians(a)), YC + 0.05 * math.sin(math.radians(a))
        add(g, 'box_wzN__brass', lathe([(-0.104, 0), (-0.104, 0.0046), (-0.103, 0.0052), (-0.074, 0.0052), (-0.074, 0)],
                                       y=ry, z=rz, axis='x', sides=20))
    return g


BUILD = {'rotary': rotary}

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
