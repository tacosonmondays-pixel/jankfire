# THE YEEHAW MIX (the lever rifle, key 'lever'). Owner, 11 Dec 2026: "Do the joke guns in the mix look too" (main: the
# base guns' recipe, "a mix of the two more realistic but still in the realms of rivals guns"; keep the lever, the
# hammer and the spin-cock). A real 1892-type lever-action carbine read (octagon barrel, the magazine tube under it,
# the big loop lever, the exposed hammer, the buckhorn rear sight and the brass bead, the crescent butt plate), made
# chunky and simple: barrel, tube, lever, hammer, bands and sights 1.4-1.7x, the screws and pins dropped, softer bevels
# with crisp edges; clean colour blocks: a warm satin gunmetal receiver (the live gun's olive grey, made metal),
# blued-dark barrel, tube, bands, lever and hammer, walnut wood in one flat tone, brass on the star and the bead.
# Fitted to the live lever rifle's spots (muzzle -0.71, the bore 0.02, the sight line 0.06 at the rear sight -0.2):
#   - the receiver (node "body", wrap A): flat sides, the bolt along its top, the loading gate (right), the upper
#     tang over the wrist and the lower tang under it, the trigger;
#   - the star medallion on both sides (node "star": a dark disc, the brass star on it), where the live star is;
#   - the octagon barrel, the magazine tube under it with its cap, the fore-end cap band and the muzzle band
#     (node "barrel");
#   - the buckhorn rear sight and the front blade (node "sight"), the brass bead on the blade (node "bead"): the
#     notch floor and the bead's middle both on the sight line;
#   - the loop lever (node "lever"), its pivot the live one's: the bar under the receiver and the big finger loop,
#     open at the top where the lower tang closes it, so no face carries a hole;
#   - the hammer (node "lhammer"), its pivot the live one's: down it stays under the sight line, cocked it lies back
#     over the tang;
#   - the walnut fore-end (node "fore", wrap B) and the stock (node "stock", wrap B) with the crescent butt plate.
# Same key and spots as the live lever rifle; the spin-cock turns the whole gun about the live twirl point (in the loop).
# Wrap zones: A (normal) = the receiver; B (reverse) = the stock and the fore-end; N = barrel, tube, bands, sights,
# lever, hammer, star, trigger and butt plate.
#   blender -b --factory-startup -P tools/roblox/gun_yeehaw.py -- <out_dir>
import bpy, bmesh, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import slab, merge, add
from gun_solid import live_spots, rect
from gun_m4test import C, hs, slot8, lathe      # (the M4's helpers; importing it sets the phone knobs)


def star_pts(cz, cy, ro, ri):
    """a five-point star in the z-y plane, one point straight up"""
    out = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5
        r = ro if i % 2 == 0 else ri
        out.append((cz + r * math.cos(a), cy + r * math.sin(a)))
    return out


def yeehaw():
    key = 'lever'
    g = K.SolidGun('w_' + key)
    g.slot('metal', '625f56', 's'); g.rough['metal'] = 0.42           # (the live gun's olive grey, as satin metal)
    g.slot('dark', '2e3036', 'm'); g.rough['dark'] = 0.4              # (blued steel)
    g.slot('wood', '6a4530', 'r'); g.rough['wood'] = 0.58
    g.slot('brass', 'a58640', 's'); g.rough['brass'] = 0.35          # (the live gun's brass: the star and the bead)
    g.slot('void', '060708', 'm')
    g.spots = live_spots(key)
    BY, SY = g.spots['muzzle'][1], g.spots['sight'][1]        # the bore 0.02, the sight line 0.06
    MZ, SZ = g.spots['muzzle'][2], g.spots['sight'][2]        # the muzzle -0.71, the rear sight -0.2
    RW, RT, RB = 0.028, 0.046, -0.05                           # the receiver's half width, top, bottom
    RF, RR = -0.13, 0.062                                      # its front and back (the tangs run on behind)
    FD = 0.0175                                                # the octagon barrel's half width across the flats
    TR = 0.0155                                                # the magazine tube's radius (near the barrel's, as an 1892's)
    TY = BY - FD - TR + 0.0025                                 # its line (it meets the barrel)

    # ---------------------------------------------------------------- THE RECEIVER (node body, zone A) AND ITS TANGS
    # (the 1892 outline: its bottom sweeps down at the rear into the lower tang, its rear face hollow where the wrist
    #  fits, its top-rear curving down to the upper tang behind the hammer)
    tol = K.CURVE_TOL; K.CURVE_TOL = 0.0004
    rec = slab(C([(RF, RB + 0.008, 0.006), (RF + 0.012, RB, 0.012), (0.026, RB, 0.024), (0.078, -0.0655, 0.004), (0.082, -0.06, 0.004),
                  (0.067, -0.03, 0, 's'), (0.062, 0.0, 0, 's'), (0.066, 0.026, 0.004), (0.074, 0.03, 0.004), (0.05, 0.0405, 0, 's'),
                  (0.02, RT, 0.012), (RF + 0.008, RT, 0.006), (RF, RT - 0.01, 0.004)]), 'zy', -RW, RW)
    K.CURVE_TOL = tol
    gate = slab(C(rect(-0.116, -0.066, -0.038, -0.012, 0.007)), 'zy', RW - 0.003, RW + 0.0035)   # (the loading gate, right)
    add(g, 'body_wzA__metal', hs([rec, gate], bevel=0.0095, segs=3, cb=0.001))          # (its edges well rounded)
    # (a broad raised panel round the medallion on each side, its own shell so no face carries a hole; on the right it
    #  starts behind the loading gate)
    for x0, x1, zf in ((-RW - 0.002, -RW + 0.003, -0.112), (RW - 0.003, RW + 0.002, -0.062)):
        pan = slab(C(rect(zf, 0.042, -0.035, 0.03, 0.013)), 'zy', x0, x1)
        add(g, 'body_wzA__metal', hs([pan], bevel=0.0016, segs=1))
    # (the upper tang lies on the wrist, barely proud of the wood, its end rounded)
    utang = slab(C([(0.06, 0.029), (0.13, 0.0185, 0.006), (0.13, 0.008), (0.06, 0.008)]), 'zy', -0.0072, 0.0072)
    ltang = slab(C(rect(0.05, 0.174, -0.065, -0.046, 0.005)), 'zy', -0.0125, 0.0125)
    add(g, 'body_wzN__dark', hs([utang], bevel=0.003, segs=1))
    add(g, 'body_wzA__metal', hs([ltang], bevel=0.003, segs=1))
    bolt = slab(C([(-0.011, RT - 0.004), (0.011, RT - 0.004), (0.011, RT + 0.003, 0.003), (-0.011, RT + 0.003, 0.003)]), 'xy',
                -0.096, 0.016)                                                                   # (the bolt along the top)
    add(g, 'body_wzN__dark', hs([bolt], bevel=0.0018, segs=1))
    trig = slab(C([(0.078, -0.06), (0.091, -0.06), (0.093, -0.075, 0, 's'), (0.099, -0.091, 0.003), (0.088, -0.091, 0, 's'),
                   (0.082, -0.075, 0, 's')]), 'zy', -0.0058, 0.0058)
    add(g, 'body_wzN__dark', hs([trig], bevel=0.0013, segs=1))

    # ---------------------------------------------------------------- THE STAR MEDALLION (node star), both sides
    SZC, SYC = -0.035, -0.002
    add(g, 'star_wzN__dark', lathe([(-RW - 0.0032, 0), (-RW - 0.0032, 0.0195), (RW + 0.0032, 0.0195), (RW + 0.0032, 0)],
                                   y=SYC, z=SZC, axis='x', sides=32))
    add(g, 'star_wzN__brass', hs([slab(C(star_pts(SZC, SYC, 0.0145, 0.006)), 'zy', -RW - 0.0058, RW + 0.0058)],
                                 bevel=0.0009, segs=1))

    # ---------------------------------------------------------------- THE BARREL (octagon), TUBE, BANDS, MUZZLE
    RO = FD / math.cos(math.pi / 8)
    oct_ = [(RO * math.cos(math.pi / 8 + k * math.pi / 4), BY + RO * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    add(g, 'barrel_wzN__dark', hs([slab(C(oct_), 'xy', MZ, RF + 0.006)], bevel=0.0016, segs=1))
    add(g, 'barrel_wzN__void', lathe([(MZ - 0.0006, 0), (MZ - 0.0006, 0.0078), (MZ + 0.004, 0.0078), (MZ + 0.004, 0)],
                                     y=BY, sides=20))
    add(g, 'barrel_wzN__dark', lathe([(-0.652, 0), (-0.652, TR), (RF + 0.004, TR), (RF + 0.004, 0)], y=TY, sides=24))
    add(g, 'barrel_wzN__dark', lathe([(-0.668, 0), (-0.668, TR - 0.003), (-0.664, TR + 0.0016), (-0.65, TR + 0.0016),
                                      (-0.65, 0)], y=TY, sides=24))                              # (the tube's cap)
    for z0, z1, lo, hw in ((-0.646, -0.632, TY - TR - 0.004, 0.0245), (-0.374, -0.358, -0.044, 0.0295)):
        band = slab(C([(-hw, lo, 0.011), (hw, lo, 0.011), (hw, BY + FD + 0.004, 0.009), (-hw, BY + FD + 0.004, 0.009)]),
                    'xy', z0, z1)
        add(g, 'barrel_wzN__dark', hs([band], bevel=0.0022, segs=1))

    # ---------------------------------------------------------------- THE SIGHTS (node sight) AND THE BEAD (node bead)
    rbase = slab(C(rect(SZ - 0.015, SZ + 0.015, BY + FD - 0.003, BY + FD + 0.006, 0.003)), 'zy', -0.0085, 0.0085)
    # (the buckhorn: two horns, the notch between them, its floor on the sight line)
    leaf = slab(C([(-0.023, BY + FD + 0.002), (0.023, BY + FD + 0.002), (0.0255, SY + 0.012, 0.004), (0.016, SY + 0.0145, 0.003),
                   (0.0064, SY + 0.003, 0.0018), (0.0052, SY - 0.0038, 0.0014), (-0.0052, SY - 0.0038, 0.0014), (-0.0064, SY + 0.003, 0.0018),
                   (-0.016, SY + 0.0145, 0.003), (-0.0255, SY + 0.012, 0.004)]), 'xy', SZ - 0.0066, SZ + 0.0066)
    add(g, 'sight_wzN__dark', hs([rbase], bevel=0.0015, segs=1))
    add(g, 'sight_wzN__dark', hs([leaf], bevel=0.0012, segs=1))
    framp = slab(C([(MZ + 0.002, BY + FD - 0.003), (-0.666, BY + FD - 0.003), (-0.674, 0.05, 0.004), (-0.704, 0.05, 0.003)]),
                 'zy', -0.0068, 0.0068)
    blade = slab(C(rect(-0.695, -0.683, 0.048, 0.0575, 0.001)), 'zy', -0.0028, 0.0028)
    add(g, 'sight_wzN__dark', hs([framp], bevel=0.0018, segs=1))
    add(g, 'sight_wzN__dark', hs([blade], bevel=0.0008, segs=1))
    add(g, 'bead_wzN__brass', lathe([(-0.6942, 0), (-0.6928, 0.0062), (-0.6895, 0.0085), (-0.6862, 0.0062), (-0.6848, 0)], y=SY,
                                    sides=24))                                             # (a round bead, short from the side)

    # ---------------------------------------------------------------- THE LEVER (moving: the live pivot)
    # (the nose up in the receiver round the pivot, the bar under it, the big loop open at the top: the lower tang
    #  closes it, so the loop is a U with no hole in any face)
    tol = K.CURVE_TOL; K.CURVE_TOL = 0.0003                    # (a smooth loop)
    nose = slab(C(rect(-0.046, 0.0, -0.066, -0.03, 0.008)), 'zy', -0.0095, 0.0095)
    bar = slab(C(rect(-0.046, 0.07, -0.066, -0.05, 0.005)), 'zy', -0.0095, 0.0095)
    def uarc(z0, z1, ytop, yc, b, n=28):              # (straight sides down to yc, then a true half-ellipse bottom)
        zc, a = (z0 + z1) / 2, (z1 - z0) / 2
        pts = [(z0, ytop, 0.004), (z1, ytop, 0.004)]
        pts += [(zc + a * math.cos(-math.pi * k / n), yc + b * math.sin(-math.pi * k / n)) for k in range(n + 1)]
        return pts
    loop = slab(C(uarc(0.048, 0.166, -0.05, -0.09, 0.052)), 'zy', -0.0095, 0.0095)
    ring = slab(C(uarc(0.0705, 0.1435, -0.04, -0.09, 0.0295)), 'zy', -0.03, 0.03)
    K.CURVE_TOL = tol
    add(g, 'lever_wzN__dark', hs([nose, bar, loop], cuts=[ring], bevel=0.0042, segs=2, cb=0.001))
    g.origins['lever'] = (0.0, -0.04, -0.02)

    # ---------------------------------------------------------------- THE HAMMER (moving: the live pivot)
    # (down, its spur stays under the sight line; cocked 0.75 rad it lies back over the tang)
    # (a thin spur, about a fifth of the receiver's width, low enough to keep the aimed view clear)
    ham = slab(C([(0.078, 0.018, 0.004), (0.1, 0.018), (0.104, 0.031, 0, 's'), (0.126, 0.036, 0.004), (0.135, 0.042, 0.004),
                  (0.124, 0.045, 0.004), (0.1, 0.042, 0, 's'), (0.081, 0.04, 0.004)]), 'zy', -0.0058, 0.0058)
    add(g, 'lhammer_wzN__dark', hs([ham], bevel=0.0018, segs=1))
    g.origins['lhammer'] = (0.0, 0.03, 0.09)

    # ---------------------------------------------------------------- THE FORE-END (node fore, zone B)
    # (a deeper fore-end with a full round belly)
    FXS = [(-0.016, -0.05, 0.016), (0.016, -0.05, 0.016), (0.0285, -0.02, 0.014), (0.0265, 0.014, 0.006), (0.0225, 0.024, 0.004),
           (-0.0225, 0.024, 0.004), (-0.0265, 0.014, 0.006), (-0.0285, -0.02, 0.014)]
    add(g, 'fore_wzB__wood', hs([slab(C(FXS), 'xy', -0.362, RF + 0.004)], bevel=0.008, segs=2))

    # ---------------------------------------------------------------- THE STOCK (node stock, zone B) AND BUTT PLATE
    tol = K.CURVE_TOL; K.CURVE_TOL = 0.0006
    # (a slim straight wrist, about 0.6 of the receiver's height, flaring into the butt; it widens on a straight line
    #  from the wrist to the butt, so its sides stay flat planes)
    st = slab(C([(RR - 0.004, 0.026), (0.158, 0.0075, 0.03), (0.26, 0.004, 0, 's'), (0.468, -0.004, 0.006), (0.468, -0.164, 0.006),
                 (0.33, -0.108, 0, 's'), (0.225, -0.062, 0.03), (0.16, -0.046, 0.02), (RR - 0.004, -0.048)]), 'zy', -0.025, 0.025)
    for v in st.verts: v.co.x *= (0.0178 + 0.0072 * (-v.co.y - RR) / (0.468 - RR)) / 0.025   # (slab verts are Blender's: -y = z)
    K.CURVE_TOL = tol
    add(g, 'stock_wzB__wood', hs([st], bevel=0.0155, segs=4, cb=0.0012))       # (a near-oval section)
    # (the crescent butt plate: a thick steel cap, its horns at heel and toe, its back hollow)
    plate = slab(C([(0.462, 0.0), (0.484, 0.002, 0.005), (0.48, -0.03, 0, 's'), (0.4735, -0.084, 0, 's'), (0.48, -0.138, 0, 's'),
                    (0.494, -0.172, 0.006), (0.462, -0.17)]), 'zy', -0.0265, 0.0265)
    add(g, 'stock_wzN__dark', hs([plate], bevel=0.0035, segs=2))
    return g


BUILD = {'yeehaw': yeehaw}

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
