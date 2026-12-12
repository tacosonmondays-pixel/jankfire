# THE M249 MIX (base LMG, key 'lmg'). Owner, 11 Dec 2026, on the base guns: "a mix of the two more realistic but
# still in the realms of rivals guns" (main's mapping: M249 = lmg). A real M249 read (the standard gun with its fixed
# stock), made chunky and simple: thin parts 1.5-2x, the box, sights, hider and grip a touch big, the rivets, pins,
# latches and fine ribs dropped, softer bevels with crisp edges; clean colour blocks: a gunmetal receiver, cover and
# barrel, coyote polymer on the stock, handguard and ammo box, charcoal on the grip, guard, handle, bipod, sights and
# links, brass on the rounds. Fitted to the live LMG's spots (muzzle -0.87, the bore 0.02, the eye line 0.1038 at
# the cover's back, the grip spot 0.14, the fore spot under the handguard) at about 1.37 x real. The aimed view (eye
# on that line) sees the post's tip in the middle of the rear ring, the cover and the handle well under it:
#   - the receiver (node "body", wrap A): a tall box with one broad panel a side, the port and the charging handle on
#     the right, the feed tray on the left where the belt goes in;
#   - the feed cover (node "cover", wrap A, it opens on the live hinge): one big flat lid with its latches at the back
#     and the rear sight's ring on top;
#   - the chunky barrel (node "barrel") with its gas tube, gas block and the pronged flash hider; the chunky carry
#     handle with its rubber grip on the barrel just ahead of the receiver (node "handle"); the vented heat shield
#     ahead of it (node "lmg_heat": the piece the game's barrel heat glows); the tall front sight (node "sight");
#   - the grooved handguard under the barrel (node "fore", wrap B), the folded bipod under it (node "bipod");
#   - the raked grip, the big trigger guard and the trigger (node "grip", "guard");
#   - the ammo box (node "mag", wrap B) with its lid and latch, its middle near the live box's; the belt from it into
#     the tray: twelve brass rounds in dark links (nodes "belt_00" to "belt_11", each on the live link's place: the
#     game shows one per round left);
#   - the fixed stock with two broad ribs down each side, and its rubber pad (node "stock", wrap B).
# Same key and spots as the live LMG. Wrap zones: A (normal) = the receiver and the cover; B (reverse) = the stock,
# the handguard and the box; N = barrel, handle, shield, sights, hider, bipod, grip, guard, belt, latches, pad.
#   blender -b --factory-startup -P tools/roblox/gun_m249.py -- <out_dir>
import bpy, bmesh, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import slab, merge, add
from gun_solid import live_spots, rect
from gun_m4test import C, hs, slot8, lathe      # (the M4's helpers; importing it sets the phone knobs)

# the live belt's twelve links (their middles): the game hides them one per round fired, so each round keeps its place
LINKS = [(-0.055, 0.005, -0.083), (-0.06, 0.0, -0.075), (-0.065, -0.006, -0.083), (-0.069, -0.012, -0.075),
         (-0.073, -0.018, -0.083), (-0.076, -0.025, -0.075), (-0.078, -0.032, -0.083), (-0.079, -0.04, -0.075),
         (-0.079, -0.047, -0.083), (-0.078, -0.054, -0.075), (-0.076, -0.062, -0.083), (-0.074, -0.069, -0.075)]


def m249():
    key = 'lmg'
    g = K.SolidGun('w_' + key)
    g.slot('metal', '5a5f69', 's'); g.rough['metal'] = 0.4
    g.slot('coyote', '75624a', 'p'); g.rough['coyote'] = 0.62
    g.slot('dark', '26282d', 'p'); g.slot('brass', 'a88a4e', 's'); g.rough['brass'] = 0.35
    g.slot('rubber', '18191c', 'r'); g.slot('void', '060708', 'm')
    g.spots = live_spots(key)
    BY, SY = g.spots['muzzle'][1], g.spots['sight'][1]        # the bore 0.02, the eye line 0.1038
    MZ = g.spots['muzzle'][2]                                  # the muzzle -0.87
    RW, RT, RB = 0.04, 0.058, -0.086                           # the receiver's half width, top, bottom
    RF, RR = -0.205, 0.205                                     # its front and back
    CT = 0.087                                                 # the feed cover's flat top (17 mm under the eye line,
    #                                                            so the aimed view sees the post over it, v1957 note)

    # ---------------------------------------------------------------- THE RECEIVER (node body, zone A)
    XS = C([(-RW, RB), (RW, RB), (RW, RT - 0.01), (RW - 0.008, RT, 0, 's'), (-RW + 0.008, RT, 0, 's'), (-RW, RT - 0.01)])
    rec = slab(XS, 'xy', RF, RR)
    port = slab(C(rect(-0.1, -0.03, 0.008, 0.044, 0.006)), 'zy', RW - 0.007, RW + 0.02)            # the port (right)
    pans = [slab(slot8(-0.02, 0.18, -0.068, 0.03, 0.012), 'zy', *sorted((sx * (RW - 0.0045), sx * (RW + 0.02))))
            for sx in (1, -1)]                                                                    # (one broad panel a side)
    add(g, 'body_wzA__metal', hs([rec], cuts=[port] + pans, bevel=0.0048, segs=2, cb=0.0012))
    tray = slab(C(rect(-0.125, -0.04, -0.006, 0.017, 0.004)), 'zy', -RW - 0.017, -RW + 0.004)      # the feed tray (left)
    add(g, 'body_wzN__dark', hs([tray], bevel=0.0025, segs=1))
    hand = slab(C([(-0.15, 0.0, 0.005), (-0.104, 0.0, 0.005), (-0.104, 0.024, 0.005), (-0.15, 0.024, 0.005)]),
                'zy', RW - 0.003, RW + 0.02)                                                          # the charging handle
    add(g, 'body_wzN__metal', hs([hand], bevel=0.003, segs=1))

    # ---------------------------------------------------------------- THE FEED COVER (node cover): one big flat lid
    cov = slab(C([(-RW - 0.002, RT - 0.008), (RW + 0.002, RT - 0.008), (RW + 0.002, CT - 0.012), (RW - 0.01, CT, 0, 's'),
                  (-RW + 0.01, CT, 0, 's'), (-RW - 0.002, CT - 0.012)]), 'xy', -0.15, 0.094)
    knuck = lathe([(-RW + 0.002, 0), (-RW + 0.002, 0.012), (RW - 0.002, 0.012), (RW - 0.002, 0)], y=RT + 0.004,
                  z=-0.15, axis='x', sides=20)                                                       # (the hinge, front)
    add(g, 'cover_wzA__metal', hs([cov], bevel=0.0055, segs=2))
    add(g, 'cover_wzA__metal', knuck)
    for sx in (1, -1):                                         # (the latches at the back of the lid)
        lat = slab(C(rect(0.05, 0.084, RT - 0.004, CT - 0.016, 0.004)), 'zy', *sorted((sx * (RW - 0.002), sx * (RW + 0.008))))
        add(g, 'cover_wzN__dark', hs([lat], bevel=0.0025, segs=1))
    # (12 Dec 2026, the owner: "some of the aimdown signs on the base guns ... are hard to see through": a 42 mm block
    # round a 16 mm hole. Now a washer ring on the aim line, the opening 0.75 of its width, on a narrow neck over a low
    # saddle on the lid; nothing solid beside it above its bottom; ring, neck and saddle apart: a union leaves slivers)
    RO, RI = 0.0155, 0.0122
    rbase = slab(C([(0.05, CT - 0.004), (0.102, CT - 0.004), (0.096, CT + 0.0015, 0.002), (0.056, CT + 0.0015, 0.002)]),
                 'zy', -0.017, 0.017)
    neck = slab(C(rect(0.0725, 0.0855, CT - 0.002, SY - RO + 0.0022, 0.002)), 'zy', -0.0065, 0.0065)
    add(g, 'cover_wzN__dark', hs([rbase], bevel=0.0018))
    add(g, 'cover_wzN__dark', hs([neck], bevel=0.0015))
    add(g, 'cover_wzN__dark', hs([lathe([(0.0745, RI), (0.0745, RO), (0.0835, RO), (0.0835, RI)], y=SY, sides=48, closed=True)],
                                 bevel=0.0013))
    # (no elevation drum: the ring stands 1.3 mm over the lid, so any knob there stands beside the ring, round 1's rule)
    g.origins['cover'] = (0.0, 0.065, 0.08)

    # ---------------------------------------------------------------- THE BARREL, GAS TUBE, GAS BLOCK, HIDER (node barrel)
    BR = 0.029                                                 # (the barrel's radius: chunky)
    add(g, 'barrel_wzN__metal', lathe([(RF + 0.01, 0), (RF + 0.01, BR), (-0.8, BR), (-0.8, 0)], y=BY, sides=28))
    add(g, 'barrel_wzN__metal', lathe([(RF + 0.01, 0), (RF + 0.01, 0.013), (-0.6, 0.013), (-0.6, 0)], y=BY - 0.036, sides=16))
    gblock = slab(C(rect(-0.034, 0.034, BY - 0.06, BY + 0.036, 0.01)), 'xy', -0.65, -0.598)
    add(g, 'barrel_wzN__dark', hs([gblock], bevel=0.004, segs=1))
    hider = lathe([(-0.796, 0), (-0.796, BR + 0.004), (MZ + 0.005, BR + 0.004), (MZ, BR), (MZ, 0)], y=BY, sides=28)
    # (the slots open at the front, prongs: a slot closed all round leaves a face with a hole, which the export can
    #  triangulate right across)
    def prong(c):                                              # (a slot's outline, open past the muzzle)
        return C([(-0.88, c - 0.007), (-0.816, c - 0.007, 0.003), (-0.816, c + 0.007, 0.003), (-0.88, c + 0.007)])
    hcut = [slab(prong(0.0), 'zx', BY + 0.012, BY + 0.05), slab(prong(BY), 'zy', 0.012, 0.05),
            slab(prong(BY), 'zy', -0.05, -0.012)]
    add(g, 'barrel_wzN__dark', hs([hider], cuts=hcut, bevel=0.003, cb=0.0008))
    add(g, 'barrel_wzN__void', lathe([(MZ - 0.0006, 0), (MZ - 0.0006, 0.015), (MZ + 0.004, 0.015), (MZ + 0.004, 0)],
                                     y=BY, sides=20))
    # (the heat shield over the barrel ahead of the handle: the piece the game's heat glows)
    shield = slab(C([(-0.035, BY - 0.004), (0.035, BY - 0.004), (0.035, BY + 0.024), (0.0, BY + 0.043, 0, 's'),
                     (-0.035, BY + 0.024)]), 'xy', -0.56, -0.326)
    vents = [slab(C(rect(z, z + 0.05, -0.012, 0.012, 0.006)), 'zx', BY + 0.032, BY + 0.06) for z in (-0.535, -0.46, -0.385)]
    add(g, 'lmg_heat_wzN__metal', hs([shield], cuts=vents, bevel=0.0035, cb=0.0008))

    # ---------------------------------------------------------------- THE CARRY HANDLE on the barrel (node handle)
    loop = slab(C([(-0.344, BY + 0.016), (-0.344, 0.0855, 0.014), (-0.208, 0.0855, 0.014), (-0.208, BY + 0.016)]),
                'zy', -0.016, 0.016)                                   # (its top under the post in the aimed view)
    gap = slab(C([(-0.316, BY + 0.012), (-0.236, BY + 0.012), (-0.236, 0.064, 0.0075), (-0.316, 0.064, 0.0075)]), 'zy',
               -0.031, 0.031)          # (open at the foot, inside the barrel: a hole in a side face can triangulate across)
    add(g, 'handle_wzN__dark', hs([loop], through=[gap], bevel=0.005, segs=1, cb=0.001))
    add(g, 'handle_wzN__rubber', lathe([(-0.31, 0), (-0.31, 0.0155), (-0.242, 0.0155), (-0.242, 0)], y=0.077, sides=20))

    # ---------------------------------------------------------------- THE FRONT SIGHT (node sight): a tall post
    fs = slab(C([(-0.81, BY + 0.016), (-0.74, BY + 0.016), (-0.762, SY - 0.022, 0.005), (-0.79, SY - 0.022, 0.005)]),
              'zy', -0.0195, 0.0195)
    add(g, 'sight_wzN__dark', hs([fs], bevel=0.0025))
    post = slab(C([(-0.008, SY - 0.026), (0.008, SY - 0.026), (0.008, SY - 0.004), (0.0, SY + 0.0006, 0, 's'),
                   (-0.008, SY - 0.004)]), 'xy', -0.783, -0.769)        # (its tip on the eye line, the ring's middle)
    add(g, 'sight_wzN__dark', hs([post], bevel=0.0012))
    # (round 2, the real M249's HOODED post: a thin ring round it, the wall 0.12 of its width, standing in the base under
    # the line, so aimed the picture is ring in ring like the smg's: the hood about a third of the rear ring's opening
    # (half would want a 74 mm hood, wider than the barrel: the front is 6 x as far from the eye as the rear ring))
    add(g, 'sight_wzN__dark', hs([lathe([(-0.787, 0.019), (-0.787, 0.025), (-0.773, 0.025), (-0.773, 0.019)], y=SY, sides=32,
                                        closed=True)], bevel=0.0015))

    # ---------------------------------------------------------------- THE HANDGUARD (node fore, zone B) AND THE BIPOD
    hg = slab(C([(-0.038, BY - 0.01), (0.038, BY - 0.01), (0.038, -0.054, 0.012), (0.022, -0.076, 0.012),
                 (-0.022, -0.076, 0.012), (-0.038, -0.054, 0.012)]), 'xy', -0.462, RF + 0.006)
    groove = [slab(slot8(-0.438, -0.236, -0.05, -0.026, 0.01), 'zy', *sorted((s * 0.0345, s * 0.06))) for s in (1, -1)]
    add(g, 'fore_wzB__coyote', hs([hg], cuts=groove, bevel=0.0055, segs=2, cb=0.001))
    yoke = slab(C(rect(-0.036, 0.036, BY - 0.088, BY - 0.05, 0.007)), 'xy', -0.65, -0.602)
    add(g, 'bipod_wzN__dark', hs([yoke], bevel=0.0035, segs=1))
    for s in (1, -1):                                         # (the legs folded forward under the barrel)
        add(g, 'bipod_wzN__dark', lathe([(-0.62, 0), (-0.62, 0.014), (-0.83, 0.014), (-0.83, 0)],
                                        y=BY - 0.07, x=s * 0.021, sides=16))
        foot = slab(C(rect(-0.864, -0.816, BY - 0.094, BY - 0.052, 0.007)), 'zy', s * 0.021 - 0.017, s * 0.021 + 0.017)
        add(g, 'bipod_wzN__dark', hs([foot], bevel=0.0035, segs=1))

    # ---------------------------------------------------------------- THE GRIP AND THE BIG TRIGGER GUARD
    grip = slab(C([(0.098, RB + 0.008), (0.18, RB + 0.008), (0.207, -0.215, 0.012), (0.192, -0.23, 0.012),
                   (0.135, -0.226, 0.014), (0.124, -0.17, 0, 's'), (0.108, -0.12, 0, 's')]), 'zy', -0.025, 0.025)
    add(g, 'grip_wzN__dark', hs([grip], bevel=0.0055, segs=2))
    gout = slab(C([(-0.004, RB + 0.006), (0.102, RB + 0.006), (0.102, -0.144, 0.012), (-0.004, -0.138, 0.012)]),
                'zy', -0.0145, 0.0145)
    ghole = slab(C(rect(0.01, 0.09, -0.13, -0.09, 0.01)), 'zy', -0.02, 0.02)
    add(g, 'guard_wzN__dark', hs([gout], cuts=[ghole], bevel=0.003, cb=0.0008))
    trig = slab(C([(0.04, -0.084), (0.057, -0.084), (0.06, -0.1, 0, 's'), (0.052, -0.122, 0.003), (0.04, -0.12, 0, 's'),
                   (0.045, -0.1, 0, 's')]), 'zy', -0.0075, 0.0075)
    add(g, 'guard_wzN__metal', hs([trig], bevel=0.0012))

    # ---------------------------------------------------------------- THE AMMO BOX (moving: its middle on the live box's)
    box = slab(C(rect(-0.19, -0.006, -0.24, -0.074, 0.014)), 'zy', -0.108, 0.034)
    add(g, 'mag_wzB__coyote', hs([box], bevel=0.008, segs=2))
    lid = slab(C(rect(-0.194, -0.002, -0.092, -0.07, 0.006)), 'zy', -0.112, 0.038)
    add(g, 'mag_wzN__dark', hs([lid], bevel=0.0035, segs=1))
    latch = slab(C([(-0.132, -0.09), (-0.062, -0.09), (-0.07, -0.138, 0.005), (-0.124, -0.138, 0.005)]), 'zy', -0.119, -0.104)
    add(g, 'mag_wzN__dark', hs([latch], bevel=0.0025, segs=1))                                        # (the box's latch, left)
    g.origins['mag'] = (-0.02, -0.07, -0.085)

    # ---------------------------------------------------------------- THE BELT: twelve rounds in dark links, each on its live link
    for i, (x, y, z) in enumerate(LINKS):
        add(g, 'belt_%02d_wzN__brass' % i, lathe([(z + 0.028, 0), (z + 0.028, 0.0055), (z - 0.006, 0.0055), (z - 0.018, 0.0032),
                                                   (z - 0.027, 0.0012), (z - 0.027, 0)], y=y, x=x, sides=12))
        add(g, 'belt_%02d_wzN__dark' % i, lathe([(z + 0.018, 0), (z + 0.018, 0.0069), (z + 0.004, 0.0069), (z + 0.004, 0)],
                                                y=y, x=x, sides=8))

    # ---------------------------------------------------------------- THE FIXED STOCK (node stock, zone B) with side ribs
    tol = K.CURVE_TOL; K.CURVE_TOL = 0.0007
    stk = slab(C([(RR - 0.008, RT - 0.004, 0.008), (0.518, 0.064, 0.008), (0.518, -0.168, 0.01), (0.47, -0.16, 0, 's'),
                  (0.33, -0.1, 0, 's'), (0.24, -0.078, 0.008), (RR - 0.008, -0.074, 0.006)]), 'zy', -0.034, 0.034)
    K.CURVE_TOL = tol
    add(g, 'stock_wzB__coyote', hs([stk], bevel=0.012, segs=2))
    for sx in (1, -1):
        for y0 in (0.008, -0.04):
            r = slab(C(rect(0.29 + (0.024 if y0 < -0.03 else 0), 0.45, y0, y0 + 0.024, 0.008)), 'zy',
                     *sorted((sx * 0.032, sx * 0.039)))
            add(g, 'stock_wzB__coyote', hs([r], bevel=0.0028, segs=1))
    pad = slab(C([(0.514, 0.068, 0.006), (0.538, 0.068, 0.008), (0.538, -0.172, 0.008), (0.514, -0.172, 0.006)]),
               'zy', -0.037, 0.037)
    add(g, 'stock_wzN__rubber', hs([pad], bevel=0.005))
    return g


BUILD = {'m249': m249}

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
