# THE NAIL GUN MIX (key 'nailgun'). Owner, 11 Dec 2026: "Do the joke guns in the mix look too" (main: the base guns'
# recipe). A real pneumatic stick framing nailer held like a gun (judges: a smooth taper read as a hair dryer, so it is a
# straight drum with a hard shoulder and a bolted-on nose casting):
#   - the housing: a straight painted drum (the drive cylinder) at full width to a flat front face with an 11 mm
#     chamfer, a raised band where it meets the cap and one on its front quarter, a cast parting line along each side,
#     a cast web under it where the handle grows out, a flat boss on the left for the rafter hook;
#   - the rafter hook (left, the side first person sees): a flat stamped steel plate with a J cut in its outline,
#     standing off a pivot boss with a socket screw;
#   - the cap: round and crowned, four raised corner bosses with socket screws, a hooded exhaust half dome on its
#     left rim with its mouth and vanes facing back (it reads as the exhaust in first person); a cast sight tab on top;
#   - the nose casting (dark): a flange bolted to the lower half of the drum's face, a web under the drum, the narrow
#     tapered driver guide, the magazine's feed housing with its lip;
#   - the contact trip (steel): a flat U round the guide's end with a toothed foot and the nail slot, its flat arm back
#     along the left, the knurled depth wheel in a pocket;
#   - the handle with a rubber overmold wrapping its back and sides, the wide round trigger, the end cap and fitting;
#   - the magazine: an aluminium channel with one long window, a deep spine with one flute, the head channel open so
#     the nail heads show along the window's top edge, the follower and its big knob on the left.
# The moving part is the live one: "mag" (the nail stick: 25 nails and one collation strip) round the live pivot.
# Colours, two tones and the metal: the satin painted housing and handle against dark caps, nose, foot and rubber;
# the aluminium magazine and satin steel nails, tip and hook (rough 0.64: brighter would clip to chrome).
# Same key and spots as the live Nail Gun.
#   blender -b --factory-startup -P tools/roblox/gun_framer.py -- <out_dir>
import bpy, bmesh, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import slab, merge, add, circle
from gun_solid import live_spots, rect
from gun_m4test import C, hs, lathe      # (the M4's helpers; importing it sets the phone knobs)

CY, R = 0.092, 0.0665                    # the drive cylinder's axis height and the housing's radius (top 0.1585: the hat)
H0, H1 = (-0.245, 0.028), (-0.004, -0.168)        # (z, y) the first and the last nail head (as live)
DZ, DYV = H1[0] - H0[0], H1[1] - H0[1]
L = math.hypot(DZ, DYV)
UZ, UY = DZ / L, DYV / L
LN = 0.062                               # a nail's length
UE = L + 0.03                            # the magazine's rear end


def at(u, d, r=None):
    """a point on the nail stick: u along it from the first head, d along the nails (z) from the heads"""
    p = (H0[0] + UZ * u + d, H0[1] + UY * u)
    return p + (r,) if r is not None else p


def para(u0, u1, d0, d1, r=None):
    return C([at(u0, d0, r), at(u1, d0, r), at(u1, d1, r), at(u0, d1, r)])


def vlathe(prof, x0=0.0, z0=0.0, sides=48, closed=False):
    """a solid of revolution about the vertical line through (x0, z0): prof [(height y, radius)]"""
    bm = lathe(list(prof), sides=sides, closed=closed)
    for v in bm.verts:
        ox, oy, oz = v.co
        v.co = (ox + x0, -(oz + z0), -oy)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def sector(cx, cy, r0, r1, a0, a1, n=8):
    """an annular sector in a (u, v) plane (degrees)"""
    outer = [(cx + r1 * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r1 * math.sin(math.radians(a0 + (a1 - a0) * k / n)))
             for k in range(n + 1)]
    inner = [(cx + r0 * math.cos(math.radians(a1 - (a1 - a0) * k / n)), cy + r0 * math.sin(math.radians(a1 - (a1 - a0) * k / n)))
             for k in range(n + 1)]
    return C(outer + inner)


def knurl(cx, cy, r0, r1, n=14, w=0.0024):
    """the ribs of a thumbwheel's rim in the 'xy' plane, each a small block standing out radially"""
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n
        nx, ny, tx, ty = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
        out.append(C([(cx + nx * r0 - tx * w / 2, cy + ny * r0 - ty * w / 2), (cx + nx * r1 - tx * w / 2, cy + ny * r1 - ty * w / 2),
                      (cx + nx * r1 + tx * w / 2, cy + ny * r1 + ty * w / 2), (cx + nx * r0 + tx * w / 2, cy + ny * r0 + ty * w / 2)]))
    return out


def front(y): return 0.018 + (0.03 - y) * 0.221          # the handle's front edge at height y
def rear(y): return 0.07 + (0.03 - y) * 0.1895           # and its back edge


def framer():
    key = 'nailgun'
    g = K.SolidGun('w_' + key)
    g.slot('paint', '86573d', 'p'); g.rough['paint'] = 0.66         # (the tool's painted housing and handle)
    g.slot('dark', '2c2f34', 'p'); g.rough['dark'] = 0.6            # (caps, nose, foot, trigger)
    g.slot('rubber', '1d1f22', 'r')
    g.slot('alu', '8e949d', 'm'); g.rough['alu'] = 0.55             # (the magazine)
    g.slot('steel', 'a3a8b0', 'm'); g.rough['steel'] = 0.64         # (nails, contact tip, hook, fitting)
    g.slot('void', '060708', 'm')
    g.spots = live_spots(key)
    SY = g.spots['sight'][1]
    g.origins['mag'] = (0.0, -0.07, -0.1555)                    # (the live pivot)

    # ---------------------------------------------------------------- THE HOUSING (node body): a straight fat drum with
    # a flat front face and a firm shoulder, a raised band where it meets the cap, a cast parting line along each side,
    # a flat boss on the left for the rafter hook, a cast pad where the handle frame joins
    add(g, 'body_wzA__paint', lathe([(-0.2, 0), (-0.2, 0.054), (-0.1885, R), (0.06, R), (0.06, 0)], y=CY, sides=72))
    add(g, 'body_wzA__paint', lathe([(-0.1735, 0), (-0.1735, R), (-0.1715, R + 0.0026), (-0.1605, R + 0.0026), (-0.1585, R), (-0.1585, 0)],
                                    y=CY, sides=72))                                   # (a front band)
    add(g, 'body_wzA__paint', hs([slab(C([(-0.045, 0.034, 0.004), (0.016, 0.034), (0.016, 0.014, 0.004), (-0.004, 0.014, 0.008)]), 'zy',
                                       -0.0145, 0.0145)], bevel=0.003))             # (the trigger valve's web under the drum)
    add(g, 'body_wzA__paint', lathe([(0.048, 0), (0.048, R), (0.0505, R + 0.0035), (0.066, R + 0.0035), (0.0685, R + 0.001), (0.0685, 0)],
                                    y=CY, sides=72))
    for sx in (-1, 1):
        add(g, 'body_wzA__paint', hs([slab(C(rect(-0.188, 0.049, CY - 0.0022, CY + 0.0022, 0.001)), 'zy', sx * (R - 0.003), sx * (R + 0.0022))],
                                     bevel=0.0008))
    add(g, 'body_wzA__paint', hs([slab(C(rect(-0.006, 0.048, 0.05, 0.078, 0.008)), 'zy', -0.0695, -0.045)], bevel=0.002))
    add(g, 'grip_wzA__paint', hs([slab(C([(0.012, 0.036), (0.08, 0.036), (0.082, 0.014, 0.004), (0.014, 0.012, 0.004)]), 'zy', -0.0215, 0.0215)],
                                 bevel=0.003))
    # (the rafter hook: a stamped flat steel plate with a J cut in its outline, standing off a pivot boss with a screw)
    boss = lathe([(-0.066, 0), (-0.066, 0.0095), (-0.0742, 0.0095), (-0.0752, 0.0085), (-0.0752, 0)], y=0.064, z=0.02, axis='x', sides=24)
    strap = slab(C(rect(-0.076, 0.031, 0.0565, 0.0715, 0.006)), 'zy', -0.0748, -0.0706)
    curl = slab(sector(-0.076, 0.0485, 0.008, 0.023, 90, 270, n=14), 'zy', -0.0748, -0.0706)
    ret = slab(C(rect(-0.0765, -0.058, 0.0255, 0.0405, 0.005)), 'zy', -0.0748, -0.0706)
    add(g, 'body_wzN__steel', hs([boss, strap, curl, ret], bevel=0.0009))
    shd = lathe([(-0.075, 0), (-0.075, 0.0058), (-0.0782, 0.0058), (-0.079, 0.005), (-0.079, 0)], y=0.064, z=0.02, axis='x', sides=24)
    sck = lathe([(-0.0775, 0), (-0.0775, 0.0028), (-0.084, 0.0028), (-0.084, 0)], y=0.064, z=0.02, axis='x', sides=12)
    add(g, 'body_wzN__dark', hs([shd], cuts=[sck], bevel=0.0004, cb=0))

    # ---------------------------------------------------------------- THE CAP (node cap): round and crowned, four raised
    # corner bosses with big socket screws, the hooded exhaust scoop off to the left with its mouth open sideways
    add(g, 'cap_wzB__dark', lathe([(0.066, 0), (0.066, 0.0705), (0.07, 0.072), (0.112, 0.072), (0.119, 0.068), (0.124, 0.06), (0.127, 0.045),
                                   (0.1285, 0.025), (0.129, 0)], y=CY, sides=72))
    for a in (45, 135, 225, 315):
        bx, by = 0.066 * math.cos(math.radians(a)), CY + 0.066 * math.sin(math.radians(a))
        add(g, 'cap_wzB__dark', lathe([(0.068, 0), (0.068, 0.0108), (0.1185, 0.0108), (0.1215, 0.0088), (0.1215, 0)], x=bx, y=by, sides=24))
        head = lathe([(0.1205, 0), (0.1205, 0.0068), (0.1272, 0.0068), (0.1282, 0.0058), (0.1282, 0)], x=bx, y=by, sides=24)
        sock = lathe([(0.1245, 0), (0.1245, 0.0032), (0.134, 0.0032), (0.134, 0)], x=bx, y=by, sides=12)
        add(g, 'cap_wzN__dark', hs([head], cuts=[sock], bevel=0.0004, cb=0))
    # (the exhaust deflector: a hooded half dome on the left of the rim over the port, its mouth and vanes facing back)
    DX, DY = -0.046, CY - 0.004
    dome = lathe([(0.112, 0), (0.112, 0.0215), (0.128, 0.0215), (0.136, 0.0185), (0.1415, 0.012), (0.1445, 0.004), (0.145, 0)],
                 x=DX, y=DY, sides=40)
    shell = lathe([(0.12, 0), (0.12, 0.0172), (0.1295, 0.0172), (0.1355, 0.0138), (0.1395, 0.008), (0.1405, 0)], x=DX, y=DY, sides=40)
    mouth = slab(C(rect(DX - 0.04, DX + 0.006, DY - 0.0125, DY + 0.0125, 0.003)), 'xy', 0.1285, 0.16)
    add(g, 'cap_wzN__dark', hs([dome], cuts=[shell, mouth], bevel=0.0008, cb=0))
    add(g, 'cap_wzN__dark', hs([slab(C(rect(DX - 0.019, DX + 0.004, DY + v - 0.0011, DY + v + 0.0011, 0.0005)), 'xy', 0.122, 0.137)
                                for v in (-0.0065, 0.0, 0.0065)], bevel=0.0))        # (its vanes)

    # ---------------------------------------------------------------- THE SIGHT (node sight): a cast tab on the cap's top
    notch = [(-0.017, 0.158, 0.002), (0.017, 0.158, 0.002), (0.0125, SY + 0.0066, 0.002), (0.0045, SY + 0.0066), (0.0045, SY),
             (-0.0045, SY), (-0.0045, SY + 0.0066), (-0.0125, SY + 0.0066, 0.002)]
    add(g, 'sight_wzN__dark', hs([slab(C(notch), 'xy', 0.086, 0.1)], bevel=0.0008))

    # ---------------------------------------------------------------- THE NOSE CASTING (node nose): a flange bolted to
    # the lower half of the drum's face, a web under the drum, the narrow driver guide, the magazine's feed housing
    add(g, 'nose_wzB__dark', hs([slab(C(rect(-0.036, 0.036, 0.004, 0.088, 0.012)), 'xy', -0.21, -0.197)], bevel=0.002))
    for bx in (-0.025, 0.025):
        for by in (0.017, 0.074):
            add(g, 'nose_wzN__dark', lathe([(-0.2135, 0), (-0.2135, 0.0042), (-0.2125, 0.0049), (-0.209, 0.0049), (-0.209, 0)],
                                           x=bx, y=by, sides=12))
    add(g, 'nose_wzB__dark', hs([slab(C([(-0.2, 0.038, 0.004), (-0.118, 0.038, 0.004), (-0.2, 0.004, 0.006)]), 'zy', -0.012, 0.012)],
                                bevel=0.002))
    guide = slab(C([(-0.205, 0.078), (-0.31, 0.066, 0.006), (-0.336, 0.062, 0.004), (-0.336, 0.02, 0.004), (-0.31, 0.016, 0.006),
                    (-0.205, 0.006)]), 'zy', -0.0115, 0.0115)
    pocket = slab(C(rect(-0.297, -0.283, 0.0355, 0.0565, 0.002)), 'zy', -0.03, -0.002)
    add(g, 'nose_wzB__dark', hs([guide], cuts=[pocket], bevel=0.0018, cb=0))
    feed = slab(C([at(-0.012, -0.078), at(-0.012, 0.012), at(0.05, 0.012, 0.004), at(0.05, -0.096, 0.004)]), 'zy', -0.0199, 0.0199)
    lip = slab(para(0.042, 0.052, -0.098, 0.014, 0.003), 'zy', -0.0218, 0.0218)
    add(g, 'nose_wzB__dark', hs([feed, lip], bevel=0.0022))

    # ---------------------------------------------------------------- THE CONTACT TRIP (node tip): a flat steel U round
    # the guide's end with a toothed foot and the nail slot, its arm back along the left, the knurled depth wheel
    foot_ = slab(C(rect(-0.0154, 0.0154, 0.015, 0.067, 0.003)), 'xy', -0.358, -0.339)
    legs = [slab(C(rect(-0.348, -0.322, 0.022, 0.06, 0.003)), 'zy', sx * 0.0108, sx * 0.0154) for sx in (-1, 1)]
    arm = slab(C(rect(-0.345, -0.214, 0.055, 0.067, 0.004)), 'zy', -0.0154, -0.0108)
    nslot = slab(C(rect(-0.004, 0.004, 0.034, 0.046, 0.0015)), 'xy', -0.36, -0.338)
    teeth = [slab(C([(-0.3575, 0.015), (-0.3575, 0.0235), (-0.3635, 0.0158)]), 'zy', x - 0.0022, x + 0.0022) for x in (-0.0095, 0.0, 0.0095)]
    add(g, 'tip_wzN__steel', hs([foot_] + legs + [arm] + teeth, cuts=[nslot], bevel=0.0007, cb=0))
    wheel = lathe([(-0.2955, 0), (-0.2955, 0.0095), (-0.2945, 0.0105), (-0.2855, 0.0105), (-0.2845, 0.0095), (-0.2845, 0)],
                  x=-0.0135, y=0.046, sides=32)
    ribs = [slab(c, 'xy', -0.295, -0.285) for c in knurl(-0.0135, 0.046, 0.0098, 0.0118, n=12)]
    add(g, 'tip_wzN__dark', hs([wheel] + ribs, bevel=0.0))

    # ---------------------------------------------------------------- THE HANDLE (node grip): the overmold wraps the
    # back and both sides as one piece; the trigger; the end cap (node foot) and the air fitting
    hd = [(0.018, 0.03), (0.07, 0.03), (0.106, -0.16), (0.06, -0.16)]
    add(g, 'grip_wzA__paint', hs([slab(C(hd), 'zy', -0.0185, 0.0185)], bevel=0.009, segs=3))
    yt, yb = 0.008, -0.14
    om = [(front(yt) + 0.012, yt, 0.006), (rear(yt) + 0.0016, yt, 0.004), (rear(yb) + 0.0016, yb, 0.004), (front(yb) + 0.012, yb, 0.006)]
    grooves = [slab(C(rect(rear(yk) + 0.0007, rear(yk) + 0.012, yk - 0.002, yk + 0.002)), 'zy', -0.03, 0.03) for yk in (-0.035, -0.065, -0.095)]
    add(g, 'grip_wzN__rubber', hs([slab(C(om), 'zy', -0.0203, 0.0203)], cuts=grooves, bevel=0.0065, segs=2, cb=0))
    add(g, 'trigger_wzN__dark', hs([slab(C([(0.0, 0.034), (0.02, 0.034), (0.022, -0.006, 0.007), (0.016, -0.048, 0.005), (0.002, -0.048, 0.005),
                                            (0.005, -0.006, 0.007)]), 'zy', -0.0075, 0.0075)], bevel=0.0028, segs=2))
    foot = [(-0.082, -0.201, 0.006), (0.116, -0.201, 0.008), (0.116, -0.145, 0.008), (0.052, -0.145, 0.006), (0.04, -0.18, 0.006),
            (-0.082, -0.1835, 0.004)]
    add(g, 'foot_wzB__dark', hs([slab(C(foot), 'zy', -0.0225, 0.0225)], bevel=0.004))
    add(g, 'fitting_wzN__steel', vlathe([(-0.196, 0), (-0.196, 0.0125), (-0.2145, 0.0125), (-0.2145, 0)], z0=0.088, sides=12))
    add(g, 'fitting_wzN__steel', vlathe([(-0.2135, 0), (-0.2135, 0.0076), (-0.2265, 0.0076), (-0.2285, 0.006), (-0.2305, 0.0076),
                                         (-0.2385, 0.0076), (-0.241, 0.006), (-0.241, 0)], z0=0.088, sides=24))

    # ---------------------------------------------------------------- THE MAGAZINE (node magtrack): the channel with its
    # head lips open behind the nail heads, a deep spine with one flute, two tall windows, the follower and its knob
    outer = slab(para(-0.012, UE, -0.0745, 0.0065, 0.003), 'zy', -0.0175, 0.0175)
    spine = slab(para(0.03, UE, -0.093, -0.07, 0.004), 'zy', -0.0195, 0.0195)
    chan = slab(para(-0.03, UE - 0.012, -0.0605, 0.03), 'zy', -0.0128, 0.0128)
    wins = [slab(para(0.05, L - 0.035, -0.0598, 0.002, 0.004), 'zy', -0.03, 0.03)]          # (one long window)
    slot = slab(para(L - 0.04, L + 0.024, -0.033, -0.023, 0.003), 'zy', -0.03, -0.012)
    flutes = [slab(para(0.045, UE - 0.01, -0.0832, -0.0788), 'zy', s * 0.0175, s * 0.03) for s in (-1, 1)]
    add(g, 'magtrack_wzB__alu', hs([outer, spine], cuts=[chan] + wins + [slot] + flutes, bevel=0.0012, cb=0))
    pz, py = at(L + 0.0115, -0.028)
    pusher = slab(para(L + 0.0055, L + 0.0175, -0.0595, 0.004, 0.002), 'zy', -0.0122, 0.0122)
    knob = lathe([(-0.008, 0), (-0.008, 0.0042), (-0.024, 0.0042), (-0.024, 0.0108), (-0.0345, 0.0108), (-0.0365, 0.0088), (-0.0365, 0)],
                 y=py, z=pz, axis='x', sides=28)
    add(g, 'magtrack_wzN__dark', hs([pusher, knob], bevel=0.0007))

    # ---------------------------------------------------------------- THE NAIL STICK (node mag): it drops in the reload
    n = int(L / 0.0125) + 1
    for i in range(n):
        hz, hy = at(L * i / (n - 1), 0.0)
        add(g, 'mag_wzN__steel', lathe([(hz + 0.0015, 0), (hz + 0.0015, 0.0062), (hz - 0.002, 0.0062), (hz - 0.002, 0.003),
                                        (hz - LN + 0.008, 0.003), (hz - LN, 0.0007), (hz - LN, 0)], y=hy, sides=16))
    add(g, 'mag_wzN__dark', hs([slab(para(0.02, L - 0.004, -0.0185, -0.0115, 0.002), 'zy', -0.0064, 0.0064)], bevel=0.0008))   # (the collation)
    return g


BUILD = {'framer': framer}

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
