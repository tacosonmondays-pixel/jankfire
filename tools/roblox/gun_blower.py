# THE LEAF BLOWER MIX (key 'blower'). Owner, 11 Dec 2026: "Do the joke guns in the mix look too" (main: wave 2, the
# gag launchers, each a believable mechanical object in the base guns' recipe). A handheld two-stroke leaf blower:
#   - the power head: an orange engine shroud with round edges, four cooling louvres across its top under the handle and
#     the air filter's cover moulded out of its right side (a fluted knob), over a charcoal lower housing (a ledge where
#     they meet); the light grey fuel tank under the back with a fluted cap; a mid-grey primer bulb;
#   - the fan housing on the left (the side first person sees): a volute "snail" that grows round the fan and runs
#     forward along the bottom into the outlet, its round intake let in with a moulded guard (two rings and six spokes,
#     the rings a little prouder so no crossing shares a face) and behind it the impeller: a dark backplate, fourteen
#     short backward-curved mid-grey blades, the pale domed hub;
#   - the recoil starter on the right: a domed cover with a centre boss and three screws, the fat orange T grip resting
#     across the steel grommet at the top of its rim where the cord leaves;
#   - the top loop handle on two moulded feet, a rubber grip sleeve, the throttle trigger under it and an orange stop
#     switch rocker on its front post;
#   - the blower tube: a charcoal twist collar, two satin light grey tube sections (the front one pushed into the back
#     one's socket), a ribbed rubber fore grip, and an orange concentrator nozzle that flattens to a wide slot.
# Colours: two tones (charcoal, light grey) and the blower's burnt orange on the shroud, the nozzle, the starter grip and
# the stop switch; the impeller mid and dark grey; rubber black; steel only on the grommet and screws. No text or logos. Same key, spots, nodes and hat seat as the live model.
# Wrap zones: A (normal) = the shroud, handle and nozzle; B (reverse) = the housings, starter cover, outlet and tubes;
# N = the tank, guard insides, impeller, rubber and small parts.
#   blender -b --factory-startup -P tools/roblox/gun_blower.py -- <out_dir>
import bpy, bmesh, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import slab, add
from gunkit import P as _P
from gun_solid import live_spots, rect
from gun_m4test import C, hs, lathe      # (the M4's helpers; importing it sets the phone knobs)

TY = -0.03                               # the tube's axis (the live muzzle and fore spots)
FZ, FY = 0.02, -0.004                    # the fan's centre (side view)
FX0, FX1 = -0.098, -0.05                 # the fan housing's outer and inner faces


def rr(u0, u1, v0, v1, r, n=8):
    """a rounded rectangle with true round corners (n segments each), counter-clockwise"""
    pts = []
    for cu, cv, a0 in ((u1 - r, v0 + r, -90), (u1 - r, v1 - r, 0), (u0 + r, v1 - r, 90), (u0 + r, v0 + r, 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cu + r * math.cos(a), cv + r * math.sin(a)))
    return pts


def sect(a, b, e, m):
    """a superellipse a wide and b tall (e 2: an ellipse; higher: squarer), m points counter-clockwise"""
    out = []
    for i in range(m):
        t = 2 * math.pi * i / m
        c, s = math.cos(t), math.sin(t)
        out.append((a * math.copysign(abs(c) ** (2 / e), c), b * math.copysign(abs(s) ** (2 / e), s)))
    return out


def loft(rings, m=32, x=0.0, y=TY):
    """rings [(z, a, b, e)] along the tube's axis -> a closed bm, its two ends closed by fans round the axis"""
    bm = bmesh.new()
    loops = [[bm.verts.new(_P(x + px, y + py, z)) for px, py in sect(a, b, e, m)] for z, a, b, e in rings]
    for A, B in zip(loops, loops[1:]):
        for i in range(m): bm.faces.new((A[i], A[(i + 1) % m], B[(i + 1) % m], B[i]))
    for L, z in ((loops[0], rings[0][0]), (loops[-1], rings[-1][0])):
        c = bm.verts.new(_P(x, y, z))
        for i in range(m): bm.faces.new((c, L[i], L[(i + 1) % m]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def nozzle_sect(z, shrink=0.0):
    """the concentrator's section at z: round (r 45.5 mm) at -0.75, a wide flat slot at the tip -0.87"""
    t = min(1.0, max(0.0, (-0.75 - z) / 0.12))
    f = t * t * (3 - 2 * t)
    return (z, 0.0455 + 0.0125 * f - shrink, 0.0455 - 0.0275 * f - shrink, 2 + 2.5 * f)


def fluted(x0, x1, y, z, r, n, cap=0.003, sides=24):
    """a round knob or cap on the x axis, its rim cut with n grip flutes"""
    body = lathe([(x0, 0), (x0, r), (x1 - cap, r), (x1, r - cap), (x1, 0)], y=y, z=z, axis='x', sides=sides)
    cuts = []
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n
        ca, sa = math.cos(a), math.sin(a)
        w, d = 0.0016, 0.0022
        pts = [(z + (r - d) * ca - w * sa, y + (r - d) * sa + w * ca, 0), (z + (r - d) * ca + w * sa, y + (r - d) * sa - w * ca, 0),
               (z + (r + 0.004) * ca + w * sa, y + (r + 0.004) * sa - w * ca, 0), (z + (r + 0.004) * ca - w * sa, y + (r + 0.004) * sa + w * ca, 0)]
        cuts.append(slab(pts, 'zy', x0 + 0.0015, x1 + 0.002))
    return hs([body], cuts=cuts, bevel=0.0, cb=0.0003)


def blower():
    key = 'blower'
    g = K.SolidGun('w_' + key)
    g.slot('paint', 'ad6940', 'p'); g.rough['paint'] = 0.55          # (the blower's burnt orange: shroud, nozzle, starter grip)
    g.slot('dark', '2e3136', 'p'); g.rough['dark'] = 0.6             # (the housings, starter cover, handle loop, outlet)
    g.slot('tube', 'b3b7ba', 'p'); g.rough['tube'] = 0.62            # (the tubes and tank: satin)
    g.slot('fanp', '3a3e44', 'p'); g.rough['fanp'] = 0.6             # (the impeller's backplate)
    g.slot('fanb', '7d8288', 'p'); g.rough['fanb'] = 0.55            # (its blades, mid grey)
    g.slot('rubber', '1d1f22', 'r')
    g.slot('steel', '8f959c', 'm'); g.rough['steel'] = 0.5
    g.slot('void', '060708', 'm')
    g.spots = live_spots(key)

    # ---------------------------------------------------------------- THE POWER HEAD (node body)
    # (the shroud: generous round edges, the air filter's cover moulded out of its right side, four cooling louvres across
    # its top under the handle loop, a dark floor under them)
    shroud = slab(C([(-0.14, 0.02), (0.172, 0.02), (0.172, 0.064, 0.03), (0.132, 0.112, 0.024), (-0.124, 0.112, 0.016),
                     (-0.142, 0.072, 0.012)]), 'zy', -0.057, 0.066)
    bulge = slab(rr(0.02, 0.15, 0.042, 0.1, 0.016), 'zy', 0.05, 0.0755)
    louvres = [slab(rr(z - 0.0034, z + 0.0034, -0.034, 0.028, 0.0034, n=3), 'zx', 0.1035, 0.13) for z in (0.036, 0.055, 0.074, 0.093)]
    add(g, 'body_wzA__paint', hs([shroud, bulge], cuts=louvres, bevel=0.011, segs=2, cb=0.0012))
    add(g, 'body_wzN__void', slab(rr(0.028, 0.101, -0.038, 0.032, 0.004, n=2), 'zx', 0.1038, 0.1044))
    add(g, 'body_wzN__rubber', fluted(0.0735, 0.0815, 0.071, 0.085, 0.0135, 6))            # (the filter cover's knob)
    lower = slab(C([(-0.128, -0.084, 0.012), (-0.04, -0.084, 0.006), (-0.03, -0.072, 0.006), (0.168, -0.072, 0.012),
                    (0.168, 0.026, 0.004), (-0.128, 0.026, 0.004)]), 'zy', -0.062, 0.07)
    add(g, 'body_wzB__dark', hs([lower], bevel=0.005, segs=2))
    tank = slab(rr(-0.022, 0.154, -0.108, -0.066, 0.012), 'zy', -0.056, 0.056)
    add(g, 'body_wzN__tube', hs([tank], bevel=0.007, segs=2))
    add(g, 'body_wzN__rubber', fluted(0.052, 0.0655, -0.09, 0.118, 0.0145, 8))            # (the fuel cap)
    add(g, 'body_wzN__fanb', lathe([(0.068, 0), (0.068, 0.011), (0.073, 0.011), (0.077, 0.008), (0.0795, 0.004), (0.08, 0)],
                                   y=-0.035, z=-0.01, axis='x', sides=24))          # (the primer bulb)

    # ---------------------------------------------------------------- THE FAN HOUSING (node fan, left)
    spiral = []
    for k in range(2, 13):                                     # (60..360 deg: front, top, back, bottom, growing)
        p = math.radians(30 * k)
        r = 0.066 + 0.018 * (30 * k) / 360
        spiral.append((FZ - r * math.sin(p), FY - r * math.cos(p), 0, 's'))
    vol = C(spiral + [(-0.118, FY - 0.084, 0.012), (-0.118, FY - 0.041, 0.01)])
    intake = lathe([(FX0 - 0.012, 0), (FX0 - 0.012, 0.054), (-0.092, 0.054), (-0.092, 0)], y=FY, z=FZ, axis='x', sides=64)
    add(g, 'fan_wzB__dark', hs([slab(vol, 'zy', FX0, FX1)], cuts=[intake], bevel=0.006, segs=1, cb=0.001))
    # (the guard, a moulded grille: two rings and six spokes, the rings 0.3 mm prouder than the spokes on both faces)
    ring = lambda r: lathe([(-0.0988, r - 0.0024), (-0.0952, r - 0.0024), (-0.0952, r + 0.0024), (-0.0988, r + 0.0024)], y=FY, z=FZ,
                           axis='x', sides=48, closed=True)
    parts = [ring(0.021), ring(0.038)]
    for k in range(6):
        a = math.radians(30 + 60 * k)
        ca, sa = math.cos(a), math.sin(a)
        w = 0.00225
        parts.append(slab([(FZ + 0.019 * ca - w * sa, FY + 0.019 * sa + w * ca, 0), (FZ + 0.019 * ca + w * sa, FY + 0.019 * sa - w * ca, 0),
                           (FZ + 0.0565 * ca + w * sa, FY + 0.0565 * sa - w * ca, 0), (FZ + 0.0565 * ca - w * sa, FY + 0.0565 * sa + w * ca, 0)],
                          'zy', -0.0985, -0.0955))
    for bm in parts:
        K._shade(bm)
        add(g, 'fan_wzB__dark', bm)
    # (behind it: the impeller, a dark backplate with fourteen short backward-curved mid-grey blades round its outer part,
    # the pale domed hub in the middle; the recess floor dark round it)
    add(g, 'fan_wzN__fanp', lathe([(-0.0918, 0), (-0.0918, 0.05), (-0.0927, 0.05), (-0.0927, 0)], y=FY, z=FZ, axis='x', sides=64))
    blades = []
    for k in range(14):
        a0 = 2 * math.pi * k / 14
        side_a, side_b = [], []
        for j in range(5):
            r = 0.027 + (0.0492 - 0.027) * j / 4
            a = a0 - 0.42 * (j / 4) ** 1.3
            ca, sa = math.cos(a), math.sin(a)
            side_a.append((FZ + r * ca - 0.0012 * sa, FY + r * sa + 0.0012 * ca, 0))
            side_b.append((FZ + r * ca + 0.0012 * sa, FY + r * sa - 0.0012 * ca, 0))
        blades.append(slab(side_a + side_b[::-1], 'zy', -0.0947, -0.0925))
    add(g, 'fan_wzN__fanb', hs(blades, bevel=0.0, cb=0))
    add(g, 'fan_wzN__tube', lathe([(-0.0915, 0), (-0.0915, 0.016), (-0.0948, 0.016), (-0.0965, 0.012), (-0.0972, 0.006), (-0.0974, 0)],
                                  y=FY, z=FZ, axis='x', sides=32))
    add(g, 'fan_wzN__void', lathe([(-0.0923, 0), (-0.0923, 0.0538), (-0.0917, 0.0538), (-0.0917, 0)], y=FY, z=FZ, axis='x', sides=64))

    # ---------------------------------------------------------------- THE RECOIL STARTER (node starter, right)
    SY0, SZ0 = -0.006, 0.05
    cover = lathe([(0.062, 0), (0.062, 0.05), (0.08, 0.05), (0.087, 0.045), (0.0905, 0.032), (0.0915, 0)], y=SY0, z=SZ0, axis='x', sides=48)
    boss = lathe([(0.088, 0), (0.088, 0.014), (0.0922, 0.014), (0.0935, 0.0115), (0.0935, 0)], y=SY0, z=SZ0, axis='x', sides=32)
    add(g, 'starter_wzB__dark', hs([cover, boss], bevel=0.002))
    for k in range(3):                                         # (three screws round the rim)
        a = math.radians(210 + 120 * k)
        add(g, 'starter_wzN__steel', lathe([(0.0855, 0), (0.0855, 0.0029), (0.0887, 0.0025), (0.0887, 0)], y=SY0 + 0.041 * math.sin(a),
                                           z=SZ0 + 0.041 * math.cos(a), axis='x', sides=12))
    # (the cord's grommet at the top of the rim, the fat T grip resting against it)
    add(g, 'starter_wzN__steel', lathe([(0.08, 0), (0.08, 0.0056), (0.0885, 0.0056), (0.0896, 0.0043), (0.0896, 0)], y=0.038, z=SZ0,
                                       axis='x', sides=24))
    add(g, 'starter_wzN__paint', hs([lathe([(SZ0 - 0.025, 0), (SZ0 - 0.025, 0.0042), (SZ0 - 0.0225, 0.0063), (SZ0 + 0.0225, 0.0063),
                                            (SZ0 + 0.025, 0.0042), (SZ0 + 0.025, 0)], x=0.0956, y=0.038, sides=24)], bevel=0.0))

    # ---------------------------------------------------------------- THE TOP HANDLE (node handle) AND TRIGGER
    loop = slab(rr(-0.03, 0.152, 0.098, 0.222, 0.022), 'zy', -0.0155, 0.0155)
    feet = [slab(rr(-0.034, 0.004, 0.1, 0.118, 0.007), 'zy', -0.021, 0.021),          # (moulded feet where it meets the shroud;
                                                                                      # the front one clear of the hat's brim)
            slab(rr(0.116, 0.15, 0.088, 0.122, 0.009), 'zy', -0.024, 0.024)]
    hole = slab(rr(-0.006, 0.126, 0.08, 0.181, 0.013), 'zy', -0.03, 0.03)
    add(g, 'handle_wzA__dark', hs([loop] + feet, cuts=[hole], bevel=0.005, segs=1, cb=0.003))
    add(g, 'handle_wzN__rubber', hs([slab(rr(0.004, 0.116, 0.1765, 0.2265, 0.016), 'zy', -0.0228, 0.0228)], bevel=0.004, segs=2))
    stop = slab(rr(-0.027, -0.009, 0.145, 0.172, 0.004, n=3), 'zy', -0.0192, -0.0145)
    add(g, 'handle_wzN__paint', hs([stop], cuts=[slab(rect(-0.0185, -0.0175, 0.14, 0.18), 'zy', -0.025, -0.0186)], bevel=0.0008,
                                   cb=0.0003))                                    # (the stop switch, a rocker with its pivot line)
    trig = C([(-0.002, 0.179), (0.019, 0.179), (0.0165, 0.161, 0.005), (0.01, 0.146, 0.004), (0.002, 0.147), (-0.003, 0.163)])
    add(g, 'trigger_wzN__rubber', hs([slab(trig, 'zy', -0.0065, 0.0065)], bevel=0.0015))

    # ---------------------------------------------------------------- THE TUBE (outlet, tube, fore, nozzle)
    add(g, 'outlet_wzB__dark', hs([lathe([(-0.205, 0), (-0.205, 0.049), (-0.201, 0.053), (-0.176, 0.053), (-0.173, 0.057),
                                          (-0.158, 0.057), (-0.155, 0.053), (-0.122, 0.053), (-0.122, 0)], y=TY, sides=56)],
                                  bevel=0.0))
    add(g, 'tube_wzB__tube', lathe([(-0.47, 0), (-0.47, 0.0475), (-0.466, 0.0485), (-0.448, 0.0485), (-0.444, 0.0445), (-0.2, 0.0445),
                                    (-0.2, 0)], y=TY, sides=64))                   # (the back section and its socket)
    add(g, 'tube_wzB__tube', lathe([(-0.752, 0), (-0.752, 0.0425), (-0.46, 0.0425), (-0.46, 0)], y=TY, sides=64))
    prof = [(-0.362, 0), (-0.362, 0.0458), (-0.358, 0.0468)]
    for z in (-0.348, -0.318, -0.288):
        prof += [(z, 0.0468), (z + 0.003, 0.0495), (z + 0.013, 0.0495), (z + 0.016, 0.0468)]
    prof += [(-0.264, 0.0468), (-0.26, 0.0458), (-0.26, 0)]
    add(g, 'fore_wzN__rubber', lathe(prof, y=TY, sides=48))
    zs = [-0.712, -0.716, -0.744, -0.748, -0.75, -0.775, -0.8, -0.825, -0.85, -0.87]
    rings = []
    for z in zs:
        if z > -0.75: rings.append((z, 0.0455 if z in (-0.712, -0.748) else 0.0475, 0.0455 if z in (-0.712, -0.748) else 0.0475, 2))
        else: rings.append(nozzle_sect(z))
    inner = [nozzle_sect(z, 0.0025) for z in (-0.8, -0.825, -0.85, -0.87)] + [(-0.885,) + nozzle_sect(-0.87, 0.0025)[1:]]
    add(g, 'nozzle_wzA__paint', hs([loft(rings, m=28)], cuts=[loft(inner, m=28)], bevel=0.0012, cb=0.0006))
    add(g, 'nozzle_wzN__void', loft([(-0.8003,) + nozzle_sect(-0.8, 0.0029)[1:], (-0.8012,) + nozzle_sect(-0.8, 0.0029)[1:]], m=28))
    return g


BUILD = {'blower': blower}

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
