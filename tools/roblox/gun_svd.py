# THE SECOND OPINION MIX (the marksman rifle, key 'dmr'). Owner, 11 Dec 2026: "Do the joke guns in the mix look too"
# (main: the same recipe as the base guns, "a mix of the two more realistic but still in the realms of rivals guns";
# keep its short scope and the dot). A real SVD-type read (the long-barrelled marksman rifle with the skeleton stock),
# made chunky and simple: thin parts 1.5-2x, the mag, scope, sights and hider a touch big, the rivets, pins and fine
# ribs dropped, softer bevels with crisp edges; clean colour blocks: a satin gunmetal receiver, dust cover and barrel,
# muted violet furniture (the live gun's accent), charcoal mag, mount, scope and small parts, the violet dot lit.
# Fitted to the live DMR's spots (muzzle -0.89, the bore 0.02, the scope's eye line 0.12) at about 1.2 x real:
#   - the receiver (node "body", wrap A): flat sides, the ejection port and the long safety lever on the right, the
#     scope's side rail on the left (the side first person sees), the trigger guard, trigger and mag catch under it;
#   - the dust cover (node "deck", wrap A) with its rounded top and the rear tab;
#   - the charging handle (node "charge", it runs back on the right) where the live one is;
#   - the barrel (node "barrel") with the gas block, the hooded front sight and the pronged flash hider;
#   - the handguard (node "guard", wrap B) with three broad vents a side and its two bands;
#   - the short curved ten-round mag (node "mag"), its pivot the live one's;
#   - the skeleton stock (node "stock", wrap B): the thumbhole grip, the comb with its cheek rest, the open frame and
#     the rubber butt pad;
#   - the short scope (node "scope") on its side mount: the bell, the boxy turret housing (elevation on top, windage
#     right, the lit cap low on the left with the dot, node "dot", on the live dot's place), the long rubber eyecup;
#     its lenses (node "lens").
# Same key and spots as the live DMR. Wrap zones: A (normal) = the receiver and the dust cover; B (reverse) = the
# handguard and the stock; N = barrel, charge, mag, scope, mount, sights, guard bands, pad, lenses and the dot.
#   blender -b --factory-startup -P tools/roblox/gun_svd.py -- <out_dir>
import bpy, bmesh, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import slab, merge, add
from gun_solid import live_spots, rect
from gun_m4test import C, hs, slot8, lathe      # (the M4's helpers; importing it sets the phone knobs)


def ngon(cz, cx, r, n=16):
    """a round outline in the z-x plane (a turret seen from above), n straight sides"""
    return [(cz + r * math.cos(2 * math.pi * i / n), cx + r * math.sin(2 * math.pi * i / n), 0) for i in range(n)]


def svd():
    key = 'dmr'
    g = K.SolidGun('w_' + key)
    g.slot('metal', '50555e', 's'); g.rough['metal'] = 0.42             # (a gunmetal between the violet and the charcoal)
    g.slot('violet', '6b6483', 'p'); g.rough['violet'] = 0.6
    g.slot('dark', '26282d', 'p'); g.slot('rubber', '18191c', 'r')
    g.slot('glass', '1b2531', 's'); g.rough['glass'] = 0.12
    g.slot('dot', 'b07dff', 'n'); g.slot('void', '060708', 'm')
    g.spots = live_spots(key)
    BY, SY = g.spots['muzzle'][1], g.spots['sight'][1]        # the bore 0.02, the scope's eye line 0.12
    MZ = g.spots['muzzle'][2]                                  # the muzzle -0.89
    RW, RT, RB = 0.031, 0.042, -0.032                          # the receiver's half width, top, bottom
    RF, RR = -0.18, 0.2                                        # its front and back

    # ---------------------------------------------------------------- THE RECEIVER (node body, zone A)
    XS = C([(-RW, RB), (RW, RB), (RW, RT - 0.006, 0.004), (RW - 0.004, RT), (-RW + 0.004, RT), (-RW, RT - 0.006, 0.004)])
    rec = slab(XS, 'xy', RF, RR)
    port = slab(C(rect(-0.09, 0.03, 0.004, 0.028, 0.006)), 'zy', RW - 0.006, RW + 0.02)               # the port (right)
    add(g, 'body_wzA__metal', hs([rec], cuts=[port], bevel=0.004, segs=2, cb=0.001))
    rail = slab(C([(-RW - 0.008, 0.0), (-RW + 0.002, 0.0), (-RW + 0.002, 0.03), (-RW - 0.008, 0.03, 0.003)]), 'xy',
                -0.12, 0.06)                                                                   # (the scope's side rail)
    add(g, 'body_wzN__dark', hs([rail], bevel=0.002))
    # (the big AK-type safety on the right: a broad blade from its pivot at the back to the paddle over the port)
    safety = slab(C([(0.182, -0.012), (0.182, 0.016, 0.008), (-0.084, 0.034, 0.004), (-0.11, 0.038, 0.004),
                     (-0.11, 0.014, 0.004), (-0.084, 0.016)]), 'zy', RW - 0.002, RW + 0.009)
    add(g, 'body_wzN__dark', hs([safety], bevel=0.0025, segs=1))
    # (the trigger guard: its opening runs up into the receiver, so no face carries a hole)
    # (the guard's back meets the grip's front, as on the real rifle: the grip sits right behind the trigger)
    gout = slab(C([(0.056, RB + 0.004), (0.158, RB + 0.004), (0.158, -0.072, 0.012), (0.142, -0.089, 0.014),
                   (0.074, -0.089, 0.014), (0.056, -0.072, 0.008)]), 'zy', -0.0145, 0.0145)
    ghole = slab(C([(0.072, RB + 0.012), (0.142, RB + 0.012), (0.142, -0.062, 0.008), (0.131, -0.072, 0.008),
                    (0.083, -0.072, 0.008), (0.072, -0.062, 0.008)]), 'zy', -0.03, 0.03)
    add(g, 'body_wzN__dark', hs([gout], cuts=[ghole], bevel=0.0024, segs=1, cb=0.0008))
    trig = slab(C([(0.097, RB + 0.002), (0.111, RB + 0.002), (0.114, -0.05, 0, 's'), (0.122, -0.066, 0.003),
                   (0.111, -0.066, 0, 's'), (0.102, -0.05, 0, 's')]), 'zy', -0.0065, 0.0065)
    add(g, 'body_wzN__dark', hs([trig], bevel=0.0012, segs=1))
    catch = slab(C([(0.026, RB + 0.004), (0.04, RB + 0.004), (0.037, RB - 0.016, 0.003), (0.028, RB - 0.016, 0.003)]), 'zy',
                 -0.013, 0.013)                                                                 # (the mag catch)
    add(g, 'body_wzN__dark', hs([catch], bevel=0.0015, segs=1))

    # ---------------------------------------------------------------- THE DUST COVER (node deck, zone A)
    cov = slab(C([(-0.028, RT - 0.004), (0.028, RT - 0.004), (0.028, 0.057, 0.008), (0.0, 0.069, 0, 's'),
                  (-0.028, 0.057, 0.008)]), 'xy', -0.125, 0.15)
    tab = slab(C(rect(0.145, 0.176, RT - 0.004, 0.058, 0.006)), 'zy', -0.016, 0.016)
    add(g, 'deck_wzA__metal', hs([cov], bevel=0.0045, segs=2))
    add(g, 'deck_wzA__metal', hs([tab], bevel=0.003, segs=1))

    # ---------------------------------------------------------------- THE CHARGING HANDLE (node charge, right)
    stem = slab(C(rect(RW - 0.004, 0.05, 0.015, 0.034, 0.003)), 'xy', -0.012, 0.01)
    knob = slab(C([(-0.021, 0.046), (0.017, 0.046), (0.017, 0.066, 0.008), (-0.021, 0.066, 0.008)]), 'zx', 0.008, 0.042)
    add(g, 'charge_wzN__metal', hs([stem], bevel=0.002, segs=1))
    add(g, 'charge_wzN__dark', hs([knob], bevel=0.003, segs=1))
    g.origins['charge'] = (0.043, 0.025, -0.001)

    # ---------------------------------------------------------------- THE BARREL, GAS BLOCK, FRONT SIGHT, HIDER
    add(g, 'barrel_wzN__metal', lathe([(RF + 0.01, 0), (RF + 0.01, 0.027), (-0.8, 0.0245), (-0.8, 0)], y=BY, sides=32))
    gblock = slab(C([(-0.031, BY - 0.031, 0.012), (0.031, BY - 0.031, 0.012), (0.031, BY + 0.052, 0.012),
                     (-0.031, BY + 0.052, 0.012)]), 'xy', -0.594, -0.526)
    add(g, 'barrel_wzN__dark', hs([gblock], bevel=0.003, segs=1))
    fbase = slab(C([(-0.8, BY - 0.03), (-0.752, BY - 0.03), (-0.752, BY + 0.022), (-0.766, 0.052, 0.006),
                    (-0.792, 0.052, 0.006), (-0.8, BY + 0.022)]), 'zy', -0.021, 0.021)
    add(g, 'barrel_wzN__dark', hs([fbase], bevel=0.0025, segs=1))
    hood = slab(C([(-0.026, 0.044), (-0.017, 0.044), (-0.017, 0.07, 0.009), (0.017, 0.07, 0.009), (0.017, 0.044),
                   (0.026, 0.044), (0.026, 0.079, 0.016), (-0.026, 0.079, 0.016)]), 'xy', -0.795, -0.771)
    add(g, 'barrel_wzN__dark', hs([hood], bevel=0.0018, segs=1))                       # (an open arch: no hole)
    post = slab(C([(-0.0045, 0.048), (0.0045, 0.048), (0.0045, 0.066, 0.0015), (-0.0045, 0.066, 0.0015)]), 'xy', -0.787, -0.779)
    add(g, 'barrel_wzN__dark', post)
    hider = lathe([(-0.802, 0), (-0.802, 0.0302), (MZ + 0.006, 0.0302), (MZ, 0.027), (MZ, 0)], y=BY, sides=32)

    def prong(c):                                              # (a slot's outline, open past the muzzle)
        return C([(MZ - 0.01, c - 0.0075), (-0.816, c - 0.0075, 0.0035), (-0.816, c + 0.0075, 0.0035), (MZ - 0.01, c + 0.0075)])
    hcut = [slab(prong(0.0), 'zx', BY + 0.013, BY + 0.045), slab(prong(BY), 'zy', 0.013, 0.045),
            slab(prong(BY), 'zy', -0.045, -0.013)]
    add(g, 'barrel_wzN__dark', hs([hider], cuts=hcut, bevel=0.0025, cb=0.0007))
    add(g, 'barrel_wzN__void', lathe([(MZ - 0.0006, 0), (MZ - 0.0006, 0.014), (MZ + 0.004, 0.014), (MZ + 0.004, 0)],
                                     y=BY, sides=20))

    # ---------------------------------------------------------------- THE HANDGUARD (node guard, zone B) AND ITS BANDS
    HXS = [(-0.034, -0.038, 0.016), (0.034, -0.038, 0.016), (0.036, 0.034, 0.014), (0.027, 0.056, 0.012),
           (-0.027, 0.056, 0.012), (-0.036, 0.034, 0.014)]
    hg = slab(C(HXS), 'xy', -0.522, -0.19)
    vents = [slab(slot8(z0, z0 + 0.058, -0.006, 0.026, 0.009), 'zy', *sorted((s * 0.029, s * 0.06)))
             for z0 in (-0.49, -0.4, -0.31) for s in (1, -1)]
    add(g, 'guard_wzB__violet', hs([hg], cuts=vents, bevel=0.009, segs=2, cb=0.0014))
    for z0, z1 in ((-0.534, -0.52), (-0.194, -0.178)):
        band = slab(C([(x * 1.08, y * 1.04 + (0.001 if y > 0 else -0.001), r) for x, y, r in HXS]), 'xy', z0, z1)
        add(g, 'guard_wzN__dark', hs([band], bevel=0.0018, segs=1))

    # ---------------------------------------------------------------- THE MAGAZINE (moving: the live pivot)
    mag = slab(C([(-0.104, -0.026), (0.026, -0.026), (0.016, -0.1, 0, 's'), (0.002, -0.17, 0.008),
                  (-0.114, -0.174, 0.01), (-0.112, -0.1, 0, 's')]), 'zy', -0.021, 0.021)
    add(g, 'mag_wzN__dark', hs([mag], bevel=0.0035, segs=1))
    for y, z0, z1 in ((-0.07, -0.094, 0.006), (-0.124, -0.098, -0.004)):     # (two broad pressed ribs)
        add(g, 'mag_wzN__dark', hs([slab(C(rect(z0, z1, y - 0.0085, y + 0.0085, 0.005)), 'zy', -0.024, 0.024)],
                                   bevel=0.0022, segs=1))
    plate = slab(C(rect(-0.122, 0.008, -0.186, -0.168, 0.005)), 'zy', -0.0245, 0.0245)
    add(g, 'mag_wzN__dark', hs([plate], bevel=0.003, segs=1))
    g.origins['mag'] = (0.0, -0.0232, -0.0092)

    # ---------------------------------------------------------------- THE SKELETON STOCK (node stock, zone B)
    tol = K.CURVE_TOL; K.CURVE_TOL = 0.0007
    # (the grip a raked post about 7 cm deep, its front right behind the trigger guard)
    st = slab(C([(0.17, RT - 0.006), (0.24, RT, 0.012), (0.56, 0.06, 0.01), (0.582, 0.064, 0.005),
                 (0.582, -0.194, 0.005), (0.556, -0.204, 0.014), (0.3, -0.184, 0.018), (0.222, -0.184, 0.016),
                 (0.2, -0.16, 0, 's'), (0.18, -0.11, 0, 's'), (0.164, -0.064, 0, 's'), (0.152, RB + 0.004),
                 (0.17, RB + 0.004)]), 'zy', -0.0285, 0.0285)
    # (the hole small enough that the comb beam and the lower bar are each about 5 cm deep; full round corners)
    K.CURVE_TOL = 0.00022                                        # (the opening's corners truly round)
    # (a rounded rectangle, its front raked with the grip: corner radii a quarter of its height)
    hole = slab(C([(0.256, -0.002, 0.03), (0.232, -0.14, 0.035), (0.528, -0.147, 0.035), (0.53, 0.005, 0.03)]),
                'zy', -0.05, 0.05)
    K.CURVE_TOL = 0.0007
    cheek = slab(C([(0.3, 0.03), (0.48, 0.036), (0.475, 0.08, 0.01), (0.322, 0.075, 0.014)]), 'zy', -0.025, 0.025)
    K.CURVE_TOL = tol
    add(g, 'stock_wzB__violet', hs([st], through=[hole], bevel=0.0145, segs=3, cb=0.0014))   # (a full crown)
    # (the cheek rest its own clean body on the comb, as the real pad: merged, its sides folded the comb's crown)
    add(g, 'stock_wzB__violet', hs([cheek], bevel=0.008, segs=2))
    pad = slab(C([(0.578, 0.066, 0.006), (0.6, 0.066, 0.006), (0.602, -0.064, 0, 's'), (0.6, -0.202, 0.006),
                  (0.578, -0.202, 0.006)]), 'zy', -0.0295, 0.0295)
    add(g, 'stock_wzN__rubber', hs([pad], bevel=0.004))

    # ---------------------------------------------------------------- THE SCOPE (node scope) ON ITS SIDE MOUNT
    TR = 0.019                                                  # the scope tube's radius
    add(g, 'scope_wzN__dark', lathe([(-0.214, 0), (-0.214, 0.0262), (-0.172, 0.0262), (-0.15, TR), (0.06, TR),
                                     (0.078, 0.0215), (0.1, 0.0215), (0.1, 0)], y=SY, sides=32))
    add(g, 'scope_wzN__rubber', lathe([(0.096, 0), (0.096, 0.024), (0.15, 0.025), (0.162, 0.0265), (0.162, 0.0205),
                                       (0.158, 0.0205), (0.158, 0)], y=SY, sides=28))         # (the long eyecup)
    add(g, 'lens_wzN__glass', lathe([(-0.2147, 0), (-0.2147, 0.0256), (-0.2135, 0.0256), (-0.2135, 0)], y=SY, sides=32))
    add(g, 'lens_wzN__glass', lathe([(0.1578, 0), (0.1578, 0.0202), (0.159, 0.0202), (0.159, 0)], y=SY, sides=28))
    TZ = -0.03                                                  # the turrets' line
    house = slab(C(rect(-0.023, 0.023, SY - 0.023, SY + 0.022, 0.009)), 'xy', TZ - 0.027, TZ + 0.027)
    add(g, 'scope_wzN__dark', hs([house], bevel=0.0028, segs=1))
    add(g, 'scope_wzN__dark', hs([slab(C(ngon(TZ, 0.0, 0.016)), 'zx', SY + 0.02, SY + 0.042)], bevel=0.0024, segs=1))
    add(g, 'scope_wzN__dark', lathe([(0.02, 0), (0.02, 0.016), (0.041, 0.016), (0.041, 0)], y=SY, z=TZ, axis='x',
                                    sides=24))                                             # (windage, right)
    # (the lit cap low on the left, the dot on its face where the live dot is)
    DY, DZ = 0.0975, -0.0285
    add(g, 'scope_wzN__dark', lathe([(-0.02, 0), (-0.02, 0.0115), (-0.0485, 0.0115), (-0.0485, 0)], y=DY, z=DZ, axis='x',
                                    sides=24))
    add(g, 'dot_wzN__dot', lathe([(-0.0482, 0), (-0.0482, 0.0036), (-0.0518, 0.0036), (-0.0518, 0)], y=DY, z=DZ,
                                 axis='x', sides=16))
    # (the PSO-type side mount: a long flat bracket clamped down the receiver's left rail, two arms up to the rings)
    bracket = slab(C([(-0.15, 0.006, 0.006), (0.07, 0.006, 0.006), (0.07, 0.064, 0.01), (-0.13, 0.074, 0.01),
                      (-0.15, 0.06, 0.006)]), 'zy', -0.053, -0.037)
    add(g, 'scope_wzN__dark', hs([bracket], bevel=0.003, segs=1))
    # (one solid casting from the bracket up under the tube, its ends raked)
    body = slab(C([(-0.108, 0.05), (0.044, 0.05), (0.044, 0.084, 0.008), (0.034, 0.106), (-0.098, 0.106),
                   (-0.108, 0.084, 0.008)]), 'zy', -0.053, -0.037)
    bridge = slab(C([(-0.053, 0.05), (-0.037, 0.05), (-0.012, 0.092), (0.013, 0.092), (0.013, 0.107),
                     (-0.024, 0.107, 0.007), (-0.053, 0.08, 0.007)]), 'xy', -0.104, 0.04)
    # (a notch open to the top and the left round the lit cap, so the dot shows from the side and in first person)
    notch = slab(C(rect(-0.047, -0.01, 0.079, 0.13, 0.004)), 'zy', -0.07, -0.019)
    add(g, 'scope_wzN__dark', hs([body, bridge], cuts=[notch], bevel=0.003, segs=1, cb=0.0008))
    for rz in (-0.092, 0.027):
        add(g, 'scope_wzN__dark', lathe([(rz - 0.011, TR - 0.0003), (rz - 0.011, TR + 0.0085), (rz + 0.011, TR + 0.0085),
                                         (rz + 0.011, TR - 0.0003)], y=SY, sides=32, closed=True))
    # (the clamp lever on the bracket's face, in the receiver's satin metal so it reads; a round boss at its pivot)
    lever = slab(C([(-0.122, 0.022, 0.008), (-0.05, 0.026, 0.006), (-0.05, 0.042, 0.006), (-0.122, 0.04, 0.008)]), 'zy',
                 -0.061, -0.051)
    add(g, 'scope_wzN__metal', hs([lever], bevel=0.0022, segs=1))
    add(g, 'scope_wzN__metal', lathe([(-0.063, 0), (-0.063, 0.0125), (-0.05, 0.0125), (-0.05, 0)], y=0.034, z=-0.058,
                                     axis='x', sides=24))
    return g


BUILD = {'svd': svd}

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
