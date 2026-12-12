# THE REVOLVER MIX (base Revolver, key 'revolver'). Owner, 11 Dec 2026, on the base guns: "a mix of the two more
# realistic but still in the realms of rivals guns". A Python-type wheel gun (vent rib, full underlug, fluted
# cylinder) made chunky and simple: thin parts 1.5-2x, the sights, hammer spur and grip a touch big, the screws, side
# plate lines, checkering and ejector star dropped, softer bevels with crisp edges; clean colour blocks: a gunmetal
# frame and barrel, a darker steel cylinder, a walnut grip, charcoal on the sights, hammer, latch and guard.
# Fitted to the live Revolver: the same spots (muzzle -0.29 on the bore 0.03, the eye line 0.0833, the grip spot),
# the cylinder turning on the live axis (0, 0.009) about the live pivot with its top chamber on the bore, the hammer
# on the live pivot (0, 0.033, 0.052):
#   - the frame (node "body", wrap A): under half the cylinder's width, so the cylinder stands proud of it: the top
#     strap, the bottom, the recoil shield with one shallow panel a side, the frame back to the grip; the cylinder
#     latch on its left (the side first person sees);
#   - the barrel (node "barrel", wrap A): the round barrel with its crowned muzzle standing proud, the underlug
#     (narrower than the barrel), the vent rib, the ramp front sight with its red insert (slot "insert", 12 Dec);
#   - the fluted cylinder with its six chambers (node "cylinder", wrap B: it turns a chamber per shot);
#   - the hammer with its big spur (node "hammer"); the rear sight on the top strap (node "sight"), its notch
#     outlined off-white (slot "dot");
#   - the walnut grip with two finger grooves and its medallions (node "grip", wrap B); the guard and the trigger (node "guard").
# Wrap zones: A (normal) = the frame and the barrel; B (reverse) = the cylinder and the grip; N = sights, hammer,
# latch, guard, trigger, medallions, chambers.
#   blender -b --factory-startup -P tools/roblox/gun_python.py -- <out_dir>
import bpy, bmesh, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import slab, merge, add
from gun_solid import live_spots, rect
from gun_m4test import C, hs, slot8, lathe      # (the M4's helpers; importing it sets the phone knobs)


def python():
    key = 'revolver'
    g = K.SolidGun('w_' + key)
    g.slot('metal', '5f6570', 's'); g.rough['metal'] = 0.42
    g.slot('steel', '5d636d', 's'); g.rough['steel'] = 0.45
    g.slot('wood', '7d5538', 'r'); g.slot('dark', '26282d', 'p'); g.slot('void', '060708', 'm')
    g.slot('dot', 'dcd8cc', 'p'); g.slot('insert', 'b8392d', 'p')   # (the sights' accents: off-white outline, red insert)
    g.spots = live_spots(key)
    BY, SY = g.spots['muzzle'][1], g.spots['sight'][1]        # the bore 0.03, the eye line 0.0833
    MZ = g.spots['muzzle'][2]                                  # the muzzle -0.29
    AY, AZ = 0.009, -0.029                                     # the cylinder's axis height and the live pivot
    FW = 0.022                                                 # the frame's half width

    # ---------------------------------------------------------------- THE FRAME (node body, zone A)
    frame = slab(C([(-0.127, -0.052, 0.016), (-0.127, 0.067, 0.008), (0.03, 0.067, 0.006), (0.048, 0.058, 0.01),
                    (0.074, 0.03, 0.012), (0.104, -0.028, 0.01), (0.044, -0.052, 0.008)]), 'zy', -FW, FW)
    # (no window: the frame is under half the cylinder's width, so the cylinder stands proud of it on both sides and
    #  the top strap, the bottom and the recoil shield frame it with no gap lines)
    pans = [slab(slot8(0.01, 0.056, -0.022, 0.034, 0.009), 'zy', *sorted((sx * (FW - 0.0035), sx * (FW + 0.02))))
            for sx in (1, -1)]                                                  # (one shallow panel behind the cylinder)
    add(g, 'body_wzA__metal', hs([frame], cuts=pans, bevel=0.0075, segs=2, cb=0.001))
    latch = slab(C(rect(0.006, 0.04, -0.007, 0.019, 0.006)), 'zy', -FW - 0.008, -FW + 0.005)     # (the latch, left)
    add(g, 'body_wzN__dark', hs([latch], bevel=0.0025, segs=1))

    # ---------------------------------------------------------------- THE BARREL (node barrel, zone A)
    add(g, 'barrel_wzA__metal', lathe([(-0.12, 0), (-0.12, 0.0185), (MZ + 0.004, 0.0185), (MZ, 0.0158), (MZ, 0)],
                                      y=BY, sides=32))
    # (the underlug: narrower than the barrel so the round barrel shows above it, stopping short of the crowned muzzle)
    lug = slab(C([(MZ + 0.016, BY), (MZ + 0.016, 0.006, 0.012), (-0.126, -0.008, 0.004), (-0.126, BY)]), 'zy',
               -0.0125, 0.0125)
    add(g, 'barrel_wzA__metal', hs([lug], bevel=0.004, segs=2))
    rib = slab(C(rect(-0.0095, 0.0095, 0.042, 0.0675, 0.003)), 'xy', MZ + 0.016, -0.122)
    vents = [slab(slot8(z, z + 0.028, 0.051, 0.063, 0.004), 'zy', -0.02, 0.02) for z in (-0.236, -0.198, -0.16)]
    add(g, 'barrel_wzA__metal', hs([rib], cuts=vents, bevel=0.0025, segs=1, cb=0.0008))
    add(g, 'barrel_wzN__void', lathe([(MZ - 0.0006, 0), (MZ - 0.0006, 0.0122), (MZ + 0.004, 0.0122), (MZ + 0.004, 0)],
                                     y=BY, sides=20))
    fs = slab(C([(-0.284, 0.046), (-0.27, 0.046), (-0.238, 0.064), (-0.241, SY, 0.0025), (-0.256, SY, 0.0025)]),
              'zy', -0.0042, 0.0042)          # (the ramp sight; 8.4 mm: aimed it's 0.4 of the rear notch, light either side)
    add(g, 'barrel_wzN__dark', hs([fs], bevel=0.0015, segs=1))
    # (round 2, the real Python: a red insert in the ramp, on its rear face's top 40 %, just under the dark tip; laid on
    # the face's slope, 0.5 mm proud)
    def ramp_z(y): return -0.238 - 0.003 * (y - 0.064) / (SY - 0.064)
    ya, yb = SY - 0.0092, SY - 0.0019
    add(g, 'barrel_wzN__insert', hs([slab(C([(ramp_z(ya) + 0.0005, ya), (ramp_z(yb) + 0.0005, yb), (ramp_z(yb) - 0.002, yb),
                                             (ramp_z(ya) - 0.002, ya)]), 'zy', -0.0034, 0.0034)], bevel=0.0004))

    # ---------------------------------------------------------------- THE CYLINDER (node cylinder, zone B): it turns
    CR = 0.049                                                 # (its radius: it stands well proud of the frame)
    cyl = lathe([(-0.104, 0), (-0.104, CR - 0.007), (-0.098, CR), (-0.004, CR), (0.002, CR - 0.005), (0.002, 0)],
                y=AY, sides=48)
    flutes = []
    for k in range(6):                                         # (between the chambers: the chambers sit at 90 + 60k deg)
        a = math.radians(60 * k)
        flutes.append(lathe([(-0.09, 0), (-0.083, 0.008), (-0.076, 0.011), (-0.026, 0.011), (-0.019, 0.008),
                             (-0.012, 0)], x=(CR + 0.002) * math.cos(a), y=AY + (CR + 0.002) * math.sin(a), sides=16))
    add(g, 'cylinder_wzB__steel', hs([cyl], cuts=flutes, bevel=0.0, cb=0.0015))
    for k in range(6):
        a = math.radians(90 + 60 * k)
        add(g, 'cylinder_wzN__void', lathe([(-0.1046, 0), (-0.1046, 0.0092), (-0.1036, 0.0092), (-0.1036, 0)],
                                           x=0.021 * math.cos(a), y=AY + 0.021 * math.sin(a), sides=16))
    g.origins['cylinder'] = (0.0, AY, AZ)

    # ---------------------------------------------------------------- THE HAMMER (node hammer) AND THE REAR SIGHT
    # (the spur's top stays under the line from the eye to the rear notch's floor, so aimed you see the front blade)
    ham = slab(C([(0.042, 0.026, 0.005), (0.064, 0.024, 0.006), (0.074, 0.042, 0, 's'), (0.094, 0.0585, 0.004),
                  (0.106, 0.0655, 0.004), (0.091, 0.0715, 0.004), (0.066, 0.064, 0, 's'), (0.046, 0.055, 0.006)]),
               'zy', -0.0075, 0.0075)
    add(g, 'hammer_wzN__dark', hs([ham], bevel=0.0025, segs=1))
    g.origins['hammer'] = (0.0, 0.033, 0.052)
    # (12 Dec 2026, see-through aiming: the ears top out AT the aim line, the notch 3 mm under it and 0.35 of the block
    # wide, so the blade shows level with the ears with light either side)
    rs = slab(C([(0.018, 0.062), (0.04, 0.062), (0.04, SY, 0.0012), (0.018, SY, 0.0012)]), 'zy',
              -0.0135, 0.0135)
    notch = slab(C(rect(0.01, 0.05, SY - 0.003, SY + 0.01, 0.0008)), 'zy', -0.0047, 0.0047)
    add(g, 'sight_wzN__dark', hs([rs], cuts=[notch], bevel=0.002, segs=1, cb=0.0005))
    # (round 2, the real Python's white-outline rear: a thin off-white U round the notch on the rear face, 0.8 mm out
    # from its edge, 1.2 mm wide, its legs stopping under the top edge's round)
    uo = slab(C([(-0.0067, SY - 0.0022), (-0.0067, SY - 0.005, 0.0012), (0.0067, SY - 0.005, 0.0012), (0.0067, SY - 0.0022),
                 (0.0055, SY - 0.0022), (0.0055, SY - 0.0038, 0.0004), (-0.0055, SY - 0.0038, 0.0004), (-0.0055, SY - 0.0022)]),
              'xy', 0.0385, 0.0405)
    add(g, 'sight_wzN__dot', hs([uo], bevel=0.0003))

    # ---------------------------------------------------------------- THE GRIP (node grip, zone B) AND ITS MEDALLIONS
    # (a real wheel-gun grip: the backstrap hump, a rounded butt, the front swelling under the fingers)
    # (the front edge carries three finger swells)
    tol = K.CURVE_TOL; K.CURVE_TOL = 0.0004                  # (drawn finer: the grooves stay soft, not notched)
    grip = slab(C([(0.028, -0.036, 0.006), (0.1, -0.026, 0.012), (0.118, -0.07, 0, 's'), (0.14, -0.164, 0, 's'),
                   (0.158, -0.2, 0.016), (0.126, -0.222, 0.014), (0.064, -0.216, 0.016), (0.065, -0.194, 0, 's'),
                   (0.057, -0.169, 0, 's'), (0.062, -0.144, 0, 's'), (0.051, -0.118, 0, 's'), (0.055, -0.093, 0, 's'),
                   (0.044, -0.066, 0, 's')]), 'zy', -0.034, 0.034)
    K.CURVE_TOL = tol
    add(g, 'grip_wzB__wood', hs([grip], bevel=0.016, segs=4))
    for sx in (1, -1):
        add(g, 'grip_wzN__metal', lathe([(sx * 0.031, 0), (sx * 0.031, 0.0055), (sx * 0.0356, 0.0055), (sx * 0.0356, 0)],
                                        y=-0.072, z=0.078, axis='x', sides=20))

    # ---------------------------------------------------------------- THE GUARD AND THE TRIGGER (node guard)
    # (a smooth round loop)
    tol = K.CURVE_TOL; K.CURVE_TOL = 0.0004
    gout = slab(C([(-0.053, -0.044), (0.041, -0.044), (0.049, -0.088, 0, 's'), (0.031, -0.112, 0, 's'), (-0.012, -0.115, 0, 's'),
                   (-0.047, -0.098, 0, 's'), (-0.057, -0.068, 0, 's')]), 'zy', -0.0105, 0.0105)
    ghole = slab(C([(-0.039, -0.056), (0.028, -0.056), (0.032, -0.083, 0, 's'), (0.019, -0.098, 0, 's'), (-0.012, -0.1, 0, 's'),
                    (-0.033, -0.089, 0, 's'), (-0.041, -0.07, 0, 's')]), 'zy', -0.02, 0.02)
    K.CURVE_TOL = tol
    add(g, 'guard_wzN__dark', hs([gout], cuts=[ghole], bevel=0.003, cb=0.0008))
    trig = slab(C([(-0.008, -0.046), (0.008, -0.046), (0.011, -0.064, 0, 's'), (0.004, -0.084, 0.003), (-0.007, -0.082, 0, 's'),
                   (-0.004, -0.064, 0, 's')]), 'zy', -0.0065, 0.0065)
    add(g, 'guard_wzN__metal', hs([trig], bevel=0.0012))
    return g


BUILD = {'python': python}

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
