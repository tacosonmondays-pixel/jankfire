# THE HALF A SHOTGUN MIX (the sawed-off double, key 'sawnoff'). Owner, 11 Dec 2026: "Do the joke guns in the mix look
# too" (main: the base guns' recipe, "a mix of the two more realistic but still in the realms of rivals guns"; keep the
# hinge pin and the shells the thumb pushes). A real sawed-off side-by-side hammer gun read (a coach gun cut short with
# a pistol grip): two barrels with a raised rib and a brass bead, the action with its bar, fences and top lever, the
# hinge pin through the bar, two outside hammers, double triggers, a splinter fore-end and a pistol grip; made chunky
# and simple: barrels, pin, hammers, triggers, lever and bead 1.3-1.7x, the screws and engraving dropped, softer bevels
# with crisp edges; clean colour blocks: a bright satin steel action, blued-dark barrels, walnut wood, the red shells
# and the brass bead as the accents. Fitted to the live Half a Shotgun's spots and parts:
#   - the action (node "body", wrap A): the bar under the barrels with its knuckle, the fences over the breech, the top
#     strap with the top lever, the trigger guard and the two triggers; the hinge pin's dark heads on both sides of the
#     bar, on the live pin (0, -0.002, -0.05);
#   - the barrels (node "hinge", wrap A): two bored tubes on the live chambers (x +-0.027, y 0.017), the rib and the
#     front post with the brass bead on the sight line (node "hinge_trim"); the splinter fore-end (node "forend", wrap
#     B) and its iron (node "forend_iron"): all of them break down 0.7 rad about the pin;
#   - the two shells (nodes "shell1" right, "shell2" left) in the chambers where the live ones are, red hulls and brass
#     heads, the rims proud of the barrels' faces: the reload slides them out back and pushes them in;
#   - the hammers ("hammerR", "hammerL") drawn cocked, as the game rests them, on the live pivots: a fired one falls
#     0.75 rad forward, its nose onto the fences;
#   - the walnut pistol grip (node "grip", wrap B) with a dark cap.
# Same key and spots as the live Half a Shotgun. Wrap zones: A (normal) = the action and the barrels; B (reverse) = the
# grip and the fore-end; N = rib, bead, hammers, shells, pin, guard, triggers, lever, fore-end iron and the cap.
#   blender -b --factory-startup -P tools/roblox/gun_coach.py -- <out_dir>
import bpy, bmesh, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import slab, merge, add
from gun_solid import live_spots, rect
from gun_m4test import C, hs, slot8, lathe      # (the M4's helpers; importing it sets the phone knobs)


def coach():
    key = 'sawnoff'
    g = K.SolidGun('w_' + key)
    g.slot('steel', '767c86', 's'); g.rough['steel'] = 0.58           # (a soft satin action, a step under the live steel)
    g.slot('dark', '2e3036', 'm'); g.rough['dark'] = 0.4              # (blued barrels and small parts)
    g.slot('wood', '6a4530', 'r'); g.rough['wood'] = 0.58
    g.slot('shell', '9a2b27', 'p'); g.rough['shell'] = 0.5           # (the live shells' red hulls)
    g.slot('brass', 'b08d4a', 's'); g.rough['brass'] = 0.35
    g.slot('void', '060708', 'm')
    g.spots = live_spots(key)
    SY = g.spots['sight'][1]                                   # the sight line 0.065
    MZ = g.spots['muzzle'][2]                                  # the muzzle -0.31
    BX, BY, BR, BO = 0.027, 0.017, 0.026, 0.0138               # the barrels' axes (the live chambers), radius, bore
    BF = -0.0112                                               # the barrels' breech faces
    PIN = (0.0, -0.002, -0.05)                                 # the hinge pin (the live one)
    AW = 0.05                                                  # the action's half width

    # ---------------------------------------------------------------- THE ACTION (node body, zone A)
    # (the bar under the barrels, its knuckle forward of the pin; the box behind the breech; the fences over the rims)
    act = slab(C([(-0.082, 0.003, 0.004), (-0.091, -0.01, 0.012), (-0.072, -0.028, 0.012), (-0.022, -0.028, 0.012),
                  (0.004, -0.041, 0.01), (0.05, -0.041, 0.01), (0.093, -0.006, 0.02), (0.1, 0.01, 0, 's'), (0.093, 0.024, 0.012),
                  (-0.005, 0.024, 0.003),
                  (-0.005, 0.003, 0.003)]), 'zy', -AW, AW)
    # (the fences: a domed shoulder behind each barrel, flush with its outline, falling to the action's top; a fired
    #  hammer's nose comes to rest on it)
    fences = [lathe([(-0.0104, 0), (-0.0104, BR + 0.0002), (0.0, BR + 0.0002), (0.009, 0.0242), (0.017, 0.0188), (0.023, 0.0125),
                     (0.027, 0.006), (0.029, 0)], y=BY, x=sx * BX, sides=36) for sx in (1, -1)]
    add(g, 'body_wzA__steel', hs([act] + fences, bevel=0.008, segs=3, cb=0.001))
    strap = slab(C([(0.0, 0.03), (0.02, 0.046, 0.006), (0.092, 0.028, 0.008), (0.092, 0.016), (0.0, 0.016)]), 'zy', -0.0085, 0.0085)
    add(g, 'body_wzA__steel', hs([strap], bevel=0.003, segs=1))
    # (the top lever on the strap, swung to the right as a closed gun's)
    tlev = slab(C([(0.05, -0.0085), (0.068, -0.0085), (0.094, 0.016, 0.006), (0.088, 0.027, 0.006), (0.058, 0.009, 0.004)]),
                'zx', 0.028, 0.0405)
    add(g, 'body_wzN__dark', hs([tlev], bevel=0.0018, segs=1))
    # (the hinge pin through the bar: a dark round head proud of each side, on the live pin)
    add(g, 'body_wzN__dark', lathe([(-AW - 0.003, 0), (-AW - 0.003, 0.0068), (AW + 0.003, 0.0068), (AW + 0.003, 0)],
                                   y=PIN[1], z=PIN[2], axis='x', sides=24))
    # (the guard: a loop open up into the action; two triggers, the front one for the right barrel)
    def oval(z0, z1, ytop, yc, b, n=28):              # (straight sides down to yc, then a true half-ellipse)
        zc, a = (z0 + z1) / 2, (z1 - z0) / 2
        return [(z0, ytop, 0.003), (z1, ytop, 0.003)] + [(zc + a * math.cos(-math.pi * k / n), yc + b * math.sin(-math.pi * k / n))
                                                         for k in range(n + 1)]
    # (a long flat-bottomed bow, 12 mm deep and 18 mm wide, round at both ends; no tang: the bow's rear is a rounded foot
    #  leaning back to butt the action belly and the grip's top)
    tol = K.CURVE_TOL; K.CURVE_TOL = 0.0003
    gout = slab(C([(-0.02, -0.03), (-0.02, -0.068, 0.02), (0.092, -0.068, 0.017), (0.088, -0.03)]), 'zy', -0.009, 0.009)
    ghole = slab(C([(-0.008, -0.02), (-0.008, -0.056, 0.01), (0.079, -0.056, 0.008), (0.077, -0.02)]), 'zy', -0.03, 0.03)
    K.CURVE_TOL = tol
    add(g, 'body_wzN__dark', hs([gout], cuts=[ghole], bevel=0.003, segs=2, cb=0.0008))
    for tz in (0.014, 0.036):
        trig = slab(C([(tz, -0.036), (tz + 0.011, -0.036), (tz + 0.012, -0.044, 0, 's'), (tz + 0.016, -0.051, 0.003),
                       (tz + 0.006, -0.052, 0, 's'), (tz + 0.001, -0.044, 0, 's')]), 'zy', -0.0055, 0.0055)
        add(g, 'body_wzN__dark', hs([trig], bevel=0.0018, segs=1))

    # ---------------------------------------------------------------- THE BARRELS (node hinge, zone A): bored tubes
    for sx in (1, -1):
        add(g, 'hinge_wzA__dark', lathe([(MZ, BO), (MZ, BR), (BF, BR), (BF, BO)], y=BY, x=sx * BX, sides=36, closed=True))
        add(g, 'hinge_wzN__void', lathe([(-0.27, 0), (-0.27, BO + 0.0004), (-0.262, BO + 0.0004), (-0.262, 0)], y=BY, x=sx * BX,
                                        sides=24))                                         # (the bore goes dark)
    # (the barrels' lump under the breech, down into the bar round the pin; the bottom rib between them)
    lump = slab(C([(-0.088, -0.012, 0.008), (BF, -0.012), (BF, BY), (-0.088, BY)]), 'zy', -0.016, 0.016)
    lowrib = slab(C(rect(MZ + 0.004, -0.088, -0.006, BY, 0.003)), 'zy', -0.01, 0.01)
    add(g, 'hinge_wzA__dark', hs([lump, lowrib], bevel=0.0025, segs=1))

    # ---------------------------------------------------------------- THE RIB, THE FRONT POST AND THE BEAD (node hinge_trim)
    rib = slab(C([(-0.013, BY + 0.012), (0.013, BY + 0.012), (0.0105, BY + 0.033, 0.002), (-0.0105, BY + 0.033, 0.002)]), 'xy',
               MZ + 0.004, BF)
    post = slab(C([(-0.3, BY + 0.031), (-0.283, BY + 0.031), (-0.286, SY - 0.002, 0.002), (-0.298, SY - 0.002, 0.002)]), 'zy',
                -0.0034, 0.0034)
    add(g, 'hinge_trim_wzN__dark', hs([rib], bevel=0.002, segs=1))
    add(g, 'hinge_trim_wzN__dark', hs([post], bevel=0.0012, segs=1))
    add(g, 'hinge_trim_wzN__brass', lathe([(-0.2955, 0), (-0.2955, 0.0046), (-0.2865, 0.0046), (-0.2865, 0)], y=SY, sides=20))

    # ---------------------------------------------------------------- THE FORE-END (node forend, zone B) AND ITS IRON
    tol = K.CURVE_TOL; K.CURVE_TOL = 0.0004
    fe = slab(C([(-0.1, -0.003), (-0.226, -0.003, 0.006), (-0.238, -0.012, 0, 's'), (-0.228, -0.027, 0, 's'), (-0.2, -0.036, 0.02),
                 (-0.1, -0.036, 0.004)]), 'zy', -0.043, 0.043)
    K.CURVE_TOL = tol
    for v in fe.verts:                                          # (narrower to its nose; slab verts are Blender's: y = -z)
        v.co.x *= 1 - 0.2 * min(1.0, max(0.0, (v.co.y - 0.15) / 0.088))
    add(g, 'forend_wzB__wood', hs([fe], bevel=0.008, segs=3))
    firon = slab(C([(-0.024, -0.033, 0.01), (0.024, -0.033, 0.01), (0.04, -0.017, 0.008), (0.039, -0.004), (-0.039, -0.004),
                    (-0.04, -0.017, 0.008)]), 'xy', -0.104, -0.088)
    add(g, 'forend_iron_wzN__steel', hs([firon], bevel=0.0028, segs=1))

    # ---------------------------------------------------------------- THE SHELLS (moving: they ride the barrels, slide)
    for node, sx in (('shell1', 1), ('shell2', -1)):
        x = sx * BX
        add(g, node + '_wzN__shell', lathe([(-0.08, 0), (-0.08, 0.0122), (-0.026, 0.0122), (-0.026, 0)], y=BY, x=x, sides=24))
        add(g, node + '_wzN__brass', lathe([(-0.027, 0), (-0.027, 0.0128), (BF, 0.0128), (BF, 0.0146), (-0.0105, 0.0146),
                                           (-0.0105, 0)], y=BY, x=x, sides=28))

    # ---------------------------------------------------------------- THE HAMMERS (moving: cocked at rest, the live pivots)
    for node, sx in (('hammerR', 1), ('hammerL', -1)):
        ham = slab(C([(0.042, 0.017, 0.004), (0.064, 0.017, 0.004), (0.071, 0.036, 0, 's'), (0.087, 0.058, 0.004),
                      (0.093, 0.067, 0.004), (0.082, 0.0695, 0.004), (0.068, 0.054, 0, 's'), (0.05, 0.048, 0.004),
                      (0.033, 0.051, 0.004), (0.029, 0.041, 0.004), (0.04, 0.031)]), 'zy',
                   *sorted((sx * 0.0095, sx * 0.0235)))
        add(g, node + '_wzN__steel', hs([ham], bevel=0.0018, segs=1))
        g.origins[node] = (sx * 0.013, 0.028, 0.054)

    # ---------------------------------------------------------------- THE GRIP (node grip, zone B) AND ITS CAP
    tol = K.CURVE_TOL; K.CURVE_TOL = 0.0006
    grip = slab(C([(0.068, 0.014), (0.096, 0.026, 0.01), (0.12, 0.016, 0, 's'), (0.145, -0.03, 0, 's'), (0.163, -0.08, 0, 's'),
                   (0.178, -0.126, 0.01), (0.13, -0.141, 0.01), (0.112, -0.1, 0, 's'), (0.098, -0.065, 0, 's'), (0.082, -0.04, 0.008),
                   (0.068, -0.034)]), 'zy', -0.027, 0.027)
    K.CURVE_TOL = tol
    for v in grip.verts:                                        # (the palm swell; slab verts are Blender's: z = y)
        v.co.x *= 1 + 0.14 * math.exp(-((v.co.z + 0.065) / 0.035) ** 2)
    add(g, 'grip_wzB__wood', hs([grip], bevel=0.024, segs=5, cb=0.0012))       # (an oval section, the back strap round)
    cap = slab(C([(0.124, -0.133), (0.179, -0.118), (0.185, -0.129, 0.004), (0.131, -0.149, 0.004)]), 'zy', -0.029, 0.029)
    add(g, 'grip_wzN__steel', hs([cap], bevel=0.004, segs=2))                  # (a flared steel cap)
    return g


BUILD = {'coach': coach}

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
