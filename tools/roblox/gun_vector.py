# THE VECTOR MIX (base Burst Rifle, key 'burst'). Owner, 11 Dec 2026, on the base guns: "a mix of the two more
# realistic but still in the realms of rivals guns" (main's mapping: Vector = burst). A real KRISS Vector read (the
# Gen II with the short barrel under a shroud), made chunky and simple: thin parts 1.5-2x, the sights, mag and muzzle a
# touch big, the small pins, screws, ambi controls and fine rail slots dropped, softer bevels with crisp edges; clean
# colour blocks: a gunmetal upper, rail-mounted parts and shroud, the live burst's calm blue on the lower, charcoal on
# the grip, guard, mag, sights and stock. Fitted to the live burst's spots (muzzle -0.67, the bore 0.012, the eye line
# 0.1448 at z 0.12, the grip spot behind the trigger, the fore spot on the mag well) at about 1.4 x real:
#   - the upper (node "body", wrap B): a tall box with round top edges and a raised ledge down each side, the
#     charging slot and a panel (left), the port (right);
#   - the lower (node "body", wrap A): shallow over the grip, then the mag well at its front and over it the steep face
#     dropping from under the shroud back down to the well (the Vector's hooked nose);
#   - the top rail (node "rail") with broad slots; the flip-up sights on it: a ghost ring at the back (node "sight")
#     and a post between two ears at the front (node "fsight"), both on the eye line;
#   - the charging handle (node "charge"), a paddle on the left, its middle on the live charge's;
#   - the fat plain shroud (node "barrel") and a two-port brake;
#   - the raked grip (node "grip"), the big square trigger guard and the trigger (node "guard"), the selector;
#   - the long Glock-type magazine (node "mag") in the well, in front of the trigger: where a Vector's is, so the live
#     skins' mags (behind the grip, the old base's bullpup layout) get pivot notes, as the AK's charging handle did;
#   - the folding stock straight off the receiver in one stepped piece, its round hinge, latch and pad (node "stock").
# Same key and spots as the live Burst. Wrap zones: A (normal) = the lower; B (reverse) = the upper, the shroud, the
# mag and the stock; N = the rail, sights, handle, brake, grip, guard, hinge, latch, pad, small parts.
#   blender -b --factory-startup -P tools/roblox/gun_vector.py -- <out_dir>
import bpy, bmesh, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import slab, merge, add
from gun_solid import live_spots, rect
from gun_m4test import C, hs, slot8, lathe      # (the M4's helpers; importing it sets the phone knobs)


def vector():
    key = 'burst'
    g = K.SolidGun('w_' + key)
    g.slot('metal', '6a707b', 's'); g.rough['metal'] = 0.4
    g.slot('blue', '465877', 'p'); g.rough['blue'] = 0.6           # (the live burst's blue, calmer)
    g.slot('dark', '26282d', 'p'); g.slot('rubber', '18191c', 'r'); g.slot('void', '060708', 'm')
    g.spots = live_spots(key)
    BY, SY = g.spots['muzzle'][1], g.spots['sight'][1]        # the bore 0.012, the eye line 0.1448
    MZ = g.spots['muzzle'][2]                                  # the muzzle -0.67
    UW, UT, UB = 0.034, 0.09, -0.036                           # the upper's half width, top, bottom
    LW = 0.037                                                 # the lower's half width
    UF, UR = -0.405, 0.15                                      # the upper's front and back
    LF = -0.38                                                 # the lower's top front (under the shroud)
    RAIL_T = UT + 0.016                                        # the rail's top
    WB = -0.162                                                # the mag well's bottom

    # ---------------------------------------------------------------- THE UPPER (node body, zone B)
    XS = C([(-UW, UB), (UW, UB), (UW, UT - 0.018), (UW - 0.012, UT, 0, 's'), (-UW + 0.012, UT, 0, 's'), (-UW, UT - 0.018)])
    up = slab(XS, 'xy', UF, UR)
    # (a raised ledge along each side over the charging slot, as on the real upper)
    ledge = slab(C([(-UW - 0.006, 0.04), (UW + 0.006, 0.04), (UW + 0.006, 0.052, 0.003), (UW, 0.058), (-UW, 0.058),
                    (-UW - 0.006, 0.052, 0.003)]), 'xy', UF + 0.012, UR - 0.012)
    ucut = [slab(slot8(-0.32, -0.09, 0.004, 0.03, 0.006), 'zy', -UW - 0.02, -UW + 0.006),        # the charging slot (left)
            slab(slot8(-0.05, 0.128, 0.0, 0.03, 0.008), 'zy', -UW - 0.02, -UW + 0.0065),          # a panel behind it
            slab(C(rect(-0.075, -0.005, -0.002, 0.034, 0.006)), 'zy', UW - 0.007, UW + 0.02)]     # the port (right)
    add(g, 'body_wzB__metal', hs([up, ledge], cuts=ucut, bevel=0.0045, segs=2, cb=0.0012))

    # ---------------------------------------------------------------- THE LOWER (node body, zone A): the hooked nose
    # (shallow over the grip and the guard; then the mag well, at the front, and over it the steep face that drops
    #  from under the shroud back down to the well: the Vector's hook)
    low = slab(C([(UR, UB + 0.008), (UR, -0.047, 0.01), (-0.06, -0.054), (-0.206, -0.062, 0.006), (-0.21, WB, 0.008),
                  (-0.318, WB, 0.008), (LF, UB - 0.004, 0.014), (LF, UB + 0.008)]), 'zy', -LW, LW)
    jpan = [slab(slot8(-0.318, -0.226, -0.118, -0.068, 0.01), 'zy', *sorted((s * (LW - 0.0035), s * 0.06))) for s in (1, -1)]
    add(g, 'body_wzA__blue', hs([low], cuts=jpan, bevel=0.0065, segs=2, cb=0.001))
    lip = slab(C([(-0.214, WB - 0.012, 0.005), (-0.314, WB - 0.012, 0.005), (-0.324, WB + 0.012), (-0.212, WB + 0.012)]),
               'zy', -LW - 0.004, LW + 0.004)                                                      # the well's flared lip
    add(g, 'body_wzA__blue', hs([lip], bevel=0.004))
    sel = slab(C([(-0.108, -0.026, 0.008), (-0.052, -0.02, 0.006), (-0.05, -0.04, 0.006), (-0.108, -0.047, 0.008)]),
               'zy', -LW - 0.006, -LW + 0.002)                                                     # the selector (left)
    add(g, 'body_wzN__metal', hs([sel], bevel=0.0016))

    # ---------------------------------------------------------------- THE RAIL (node rail) AND THE SIGHTS
    rail = slab(C([(-0.025, UT - 0.004), (0.025, UT - 0.004), (0.025, RAIL_T - 0.005), (0.021, RAIL_T),
                   (-0.021, RAIL_T), (-0.025, RAIL_T - 0.005)]), 'xy', UF + 0.004, UR - 0.004)
    rcut = [slab(C(rect(z, z + 0.011, RAIL_T - 0.0058, RAIL_T + 0.01)), 'zy', -0.03, 0.03)
            for z in (-0.3, -0.24, -0.18, -0.12, -0.06, 0.0)]
    add(g, 'rail_wzN__dark', hs([rail], cuts=rcut, bevel=0.0018, cb=0.0006))
    # (the rear: a low A-frame and a small ghost ring just ahead of the eye; nothing crosses the eye line in its hole)
    # (12 Dec 2026, see-through aiming: the thick arched ring is now a washer, the opening 0.75 of its width, on a narrow
    # neck over the A-frame; ring, neck and frame apart: a union leaves slivers)
    RO, RI = 0.0175, 0.0138
    rbase = slab(C([(0.084, RAIL_T - 0.003), (0.144, RAIL_T - 0.003), (0.144, RAIL_T + 0.01, 0.004), (0.112, SY - RO - 0.004, 0.003),
                    (0.092, SY - RO - 0.004, 0.003), (0.084, RAIL_T + 0.01, 0.004)]), 'zy', -0.019, 0.019)
    neck = slab(C(rect(0.097, 0.107, SY - RO - 0.006, SY - RO + 0.0022, 0.002)), 'zy', -0.0065, 0.0065)
    add(g, 'sight_wzN__dark', hs([rbase], bevel=0.0022))
    add(g, 'sight_wzN__dark', hs([neck], bevel=0.0015))
    add(g, 'sight_wzN__dark', hs([lathe([(0.098, RI), (0.098, RO), (0.106, RO), (0.106, RI)], y=SY, sides=48, closed=True)],
                                 bevel=0.0013))
    # (the front: two ears round a post whose tip sits on the eye line)
    # (the ears' tops 3 mm under the post's tip, so aimed the tip stands clear in the ring, 12 Dec)
    fbody = slab(C([(-0.384, RAIL_T - 0.003), (-0.326, RAIL_T - 0.003), (-0.326, RAIL_T + 0.01, 0.004), (-0.348, SY - 0.0025, 0.004),
                    (-0.368, SY - 0.0025, 0.004), (-0.384, RAIL_T + 0.01, 0.004)]), 'zy', -0.022, 0.022)
    win = slab(C(rect(-0.4, -0.31, RAIL_T + 0.016, SY + 0.03)), 'zy', -0.0112, 0.0112)            # (between the ears)
    add(g, 'fsight_wzN__dark', hs([fbody], cuts=[win], bevel=0.0024, cb=0.0006))
    post = slab(C([(-0.0045, RAIL_T + 0.012), (0.0045, RAIL_T + 0.012), (0.0045, SY - 0.0025), (0.0, SY + 0.0006, 0, 's'),
                   (-0.0045, SY - 0.0025)]), 'xy', -0.362, -0.352)          # (its tip on the eye line, 12 Dec)
    add(g, 'fsight_wzN__dark', hs([post], bevel=0.0012))

    # ---------------------------------------------------------------- THE CHARGING HANDLE (moving: on the live charge)
    paddle = slab(C([(-0.146, 0.003, 0.008), (-0.1, 0.006, 0.01), (-0.1, 0.034, 0.01), (-0.146, 0.034, 0.008)]),
                  'zy', -UW - 0.019, -UW + 0.006)
    add(g, 'charge_wzN__metal', hs([paddle], bevel=0.0035))
    g.origins['charge'] = (-UW, 0.018, -0.123)

    # ---------------------------------------------------------------- THE SHROUD AND THE BRAKE (node barrel)
    # (a row of vents right through the shroud, the barrel seen inside them)
    shroud = lathe([(UF + 0.01, 0), (UF + 0.01, 0.041), (-0.606, 0.041), (-0.616, 0.035), (-0.616, 0)], y=BY, sides=32)
    vents = [slab(slot8(z, z + 0.04, BY - 0.012, BY + 0.012, 0.01), 'zy', -0.06, 0.06) for z in (-0.452, -0.502, -0.552)]
    add(g, 'barrel_wzB__metal', hs([shroud], cuts=vents, bevel=0.0, cb=0.001))
    add(g, 'barrel_wzN__dark', lathe([(UF + 0.012, 0), (UF + 0.012, 0.017), (-0.61, 0.017), (-0.61, 0)], y=BY, sides=16))
    brake = lathe([(-0.612, 0), (-0.612, 0.029), (MZ + 0.004, 0.029), (MZ, 0.026), (MZ, 0)], y=BY, sides=32)
    ports = [slab(C(rect(z0, z0 + 0.014, BY - 0.013, BY + 0.013, 0.004)), 'zy', -0.05, 0.05) for z0 in (-0.632, -0.654)]
    add(g, 'barrel_wzN__dark', hs([brake], cuts=ports, bevel=0.003, cb=0.0008))
    add(g, 'barrel_wzN__void', lathe([(MZ - 0.0006, 0), (MZ - 0.0006, 0.012), (MZ + 0.004, 0.012), (MZ + 0.004, 0)],
                                     y=BY, sides=20))

    # ---------------------------------------------------------------- THE GRIP (raked) AND THE BIG SQUARE GUARD
    grip = slab(C([(-0.137, -0.046), (-0.058, -0.046), (-0.03, -0.198, 0.012), (-0.044, -0.212, 0.012),
                   (-0.104, -0.206, 0.014), (-0.114, -0.15, 0, 's'), (-0.13, -0.1, 0, 's')]), 'zy', -0.024, 0.024)
    add(g, 'grip_wzN__dark', hs([grip], bevel=0.0055, segs=2))
    # (from the grip forward to the mag well, angular, its bottom running into the well)
    gout = slab(C([(-0.214, -0.056), (-0.126, -0.056), (-0.12, -0.134, 0.01), (-0.214, WB + 0.004)]), 'zy', -0.0145, 0.0145)
    ghole = slab(C([(-0.2, -0.06), (-0.142, -0.06), (-0.137, -0.117, 0.008), (-0.2, -0.122, 0.008)]), 'zy', -0.02, 0.02)
    add(g, 'guard_wzN__dark', hs([gout], cuts=[ghole], bevel=0.003, cb=0.0008))
    trig = slab(C([(-0.179, -0.055), (-0.158, -0.055), (-0.155, -0.08, 0, 's'), (-0.163, -0.104, 0.004), (-0.179, -0.101, 0, 's'),
                   (-0.174, -0.08, 0, 's')]), 'zy', -0.0095, 0.0095)
    add(g, 'guard_wzN__metal', hs([trig], bevel=0.0012))

    # ---------------------------------------------------------------- THE MAGAZINE (moving): long, at the front
    box = slab(C([(-0.3, -0.09), (-0.22, -0.09), (-0.22, -0.33, 0.005), (-0.3, -0.33, 0.005)]), 'zy', -0.0255, 0.0255)
    mcut = [slab(slot8(-0.286, -0.234, -0.316, -0.196, 0.01), 'zy', *sorted((s * 0.0225, s * 0.05))) for s in (1, -1)]
    add(g, 'mag_wzB__dark', hs([box], cuts=mcut, bevel=0.0034, cb=0.0008))
    plate = slab(C([(-0.308, -0.338, 0.004), (-0.215, -0.338, 0.004), (-0.215, -0.324), (-0.308, -0.322)]), 'zy', -0.029, 0.029)
    add(g, 'mag_wzN__blue', hs([plate], bevel=0.0032))
    g.origins['mag'] = (0.0, -0.09, -0.259)

    # ---------------------------------------------------------------- THE STOCK: a thick fold hinge right at the back,
    # a short square adapter and the stock
    tol = K.CURVE_TOL; K.CURVE_TOL = 0.0007
    # (one piece: the hinge block at the receiver, a short neck, then the stock stepping down to the butt)
    stk = slab(C([(UR - 0.01, UT - 0.008, 0.008), (0.2, UT - 0.008, 0.01), (0.232, 0.05, 0, 's'), (0.498, 0.062, 0.008),
                  (0.498, -0.124, 0.008), (0.43, -0.118, 0.008), (0.418, -0.084, 0.006), (0.33, -0.064, 0, 's'),
                  (0.255, -0.026, 0.01), (0.212, -0.02, 0.008), (0.196, -0.044, 0.008), (UR - 0.01, -0.044, 0.006)]),
               'zy', -0.031, 0.031)
    K.CURVE_TOL = tol
    scut = [slab(slot8(0.29, 0.405, -0.045, 0.03, 0.012), 'zy', *sorted((s * 0.026, s * 0.05))) for s in (1, -1)]
    add(g, 'stock_wzB__dark', hs([stk], cuts=scut, bevel=0.0075, segs=2, cb=0.001))
    add(g, 'stock_wzN__metal', lathe([(-0.034, 0), (-0.034, 0.013), (0.034, 0.013), (0.034, 0)], y=UT - 0.024,
                                     z=UR + 0.026, axis='x', sides=20))                          # (the fold hinge)
    latch = slab(C([(0.3, -0.05), (0.352, -0.062), (0.35, -0.082, 0.005), (0.31, -0.074, 0.005)]), 'zy', -0.012, 0.012)
    add(g, 'stock_wzN__dark', hs([latch], bevel=0.0025))                                       # (the stock's latch)
    pad = slab(C([(0.494, 0.066, 0.006), (0.516, 0.066, 0.008), (0.516, -0.128, 0.008), (0.494, -0.128, 0.006)]),
               'zy', -0.034, 0.034)
    add(g, 'stock_wzN__rubber', hs([pad], bevel=0.005))
    return g


BUILD = {'vector': vector}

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
