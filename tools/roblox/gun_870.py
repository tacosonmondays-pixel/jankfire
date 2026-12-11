# THE 870 (base Shotgun, key 'shotgun'): main, 11 Dec 2026: the base guns as ACTUAL guns, one at a time, same recipe
# as the M4. A pump-action 870 police model at about 1.17 x real (the live shotgun's spots: muzzle -0.74, the aim line
# 0.0712 high, the grip spot in the stock's wrist, the fore spot on the pump):
#   - the receiver: flat sides and a rounded top, the ejection port (right) with the bolt in it, the loading port under
#     it with the shell carrier, the trigger plate with its guard, the cross-bolt safety, the action release (left);
#   - the 18-inch barrel, the magazine tube under it to the mag cap and the barrel ring, the action bars along the tube;
#   - the rifle sights the police guns carry: a ghost ring rear on the receiver (node "sight"), a ramp blade front
#     (node "fsight"), both on the aim line;
#   - the ribbed walnut fore-end (node "pump", it slides on the tube: the game pumps it back 0.1 every shot);
#   - the walnut stock with its pistol-grip wrist and cap, the black recoil pad, a sling stud.
# Same key and spots as the live Shotgun. The action bars sit in the body: the fore-end slides back over them.
# Wrap zones: A (normal) = the receiver; B (reverse) = the stock and the fore-end; N = barrel, tube, sights, trigger
# plate, small parts. The walnut wants paint kind 'r' at upload.
#   blender -b --factory-startup -P tools/roblox/gun_870.py -- <out_dir>
import bpy, bmesh, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import slab, merge, add
from gun_solid import live_spots, rect
from gun_m4test import C, hs, slot8, pin, lathe      # (the M4's helpers; importing it sets the phone knobs)


def r870():
    key = 'shotgun'
    g = K.SolidGun('w_' + key)
    g.slot('metal', '3a3d44', 'm'); g.slot('plate', '2b2d32', 'm'); g.slot('wood', '5b3f2c', 'r'); g.rough['wood'] = 0.62
    g.slot('rubber', '141517', 'r'); g.slot('steel', '8a9098', 's'); g.slot('void', '060708', 'm')
    g.spots = live_spots(key)
    SY, BY = g.spots['sight'][1], g.spots['muzzle'][1]        # the aim line 0.0712, the bore 0.025
    MZ = g.spots['muzzle'][2]                                  # the muzzle -0.74
    RW, RT, RB = 0.0196, 0.051, -0.0175                        # the receiver's half width, top, bottom (about 4:1)
    RF, RR = -0.205, 0.056                                     # its front and back
    BR = 0.0124                                                # the barrel's radius
    TY, TR = -0.004, 0.0128                                    # the magazine tube's line and radius

    # ---------------------------------------------------------------- THE RECEIVER (node body, zone A)
    XS = C([(-RW + 0.003, RB), (RW - 0.003, RB), (RW, RB + 0.004), (RW, RT - 0.015), (RW - 0.0052, RT - 0.0028, 0, 's'), (0.0, RT, 0, 's'),
            (-RW + 0.0052, RT - 0.0028, 0, 's'), (-RW, RT - 0.015), (-RW, RB + 0.004)])
    rec = slab(XS, 'xy', RF, RR - 0.03)
    tail = slab(C([(RR - 0.032, RB + 0.001), (RR - 0.032, RT - 0.001), (RR - 0.016, RT - 0.004, 0, 's'), (RR - 0.005, RT - 0.014, 0, 's'),
                   (RR, RT - 0.023), (RR, RB + 0.001)]), 'zy', -RW + 0.0008, RW - 0.0008)   # (its back curves down into the wood)
    cuts = [slab(C(rect(-0.172, -0.076, 0.004, 0.04, 0.003)), 'zy', RW - 0.006, RW + 0.02),             # the ejection port
            slab(C(rect(-0.168, -0.07, RB - 0.01, RB + 0.005, 0.004)), 'zy', -0.0145, 0.0145)]          # the loading port
    add(g, 'body_wzA__metal', hs([rec, tail], cuts=cuts, bevel=0.0024, cb=0))
    add(g, 'body_wzN__steel', slab(C(rect(-0.168, -0.08, 0.008, 0.036, 0.002)), 'zy', RW - 0.0075, RW - 0.0052))   # the bolt
    add(g, 'body_wzN__void', slab(C(rect(-0.165, -0.073, RB + 0.003, RB + 0.006)), 'zy', -0.0135, 0.0135))   # the carrier
    # the trigger plate, its guard and trigger, the cross-bolt safety behind it, the action release ahead (left)
    plate = slab(C([(-0.086, RB + 0.002, 0.006), (-0.072, RB + 0.01, 0.004), (RR - 0.016, RB + 0.01), (RR - 0.02, RB - 0.015, 0.006),
                    (-0.068, RB - 0.015, 0.008)]),
                 'zy', -RW - 0.0004, RW + 0.0004)        # (the aluminium plate, its seam along the receiver's sides)
    add(g, 'body_wzN__plate', hs([plate], bevel=0.0016))
    guard = slab(C([(-0.042, RB - 0.008), (0.04, RB - 0.008), (0.036, -0.066, 0.01), (-0.008, -0.071, 0.012), (-0.042, -0.058, 0.016)]),
                 'zy', -0.0088, 0.0088)
    ghole = slab(C([(-0.03, RB - 0.0125), (0.028, RB - 0.0125), (0.025, -0.0575, 0.007), (-0.008, -0.0615, 0.009),
                    (-0.03, -0.051, 0.011)]), 'zy', -0.02, 0.02)
    add(g, 'body_wzN__plate', hs([guard], cuts=[ghole], bevel=0.0026))
    add(g, 'body_wzN__metal', hs([slab(C([(-0.008, RB - 0.012), (0.003, RB - 0.012), (0.006, -0.046, 0, 's'), (0.0, -0.054, 0.003),
                                          (-0.007, -0.052, 0.0025), (-0.004, -0.041, 0, 's')]), 'zy', -0.0055, 0.0055)],
                                 bevel=0.0012))     # the trigger
    add(g, 'body_wzN__steel', lathe([(-0.0215, 0), (-0.0215, 0.0052), (0.0215, 0.0052), (0.0215, 0)], y=RB - 0.004, z=0.03,
                                    axis='x', sides=24))     # the cross-bolt safety, standing out both sides
    add(g, 'body_wzN__metal', hs([slab(C([(-0.062, RB - 0.008), (-0.046, RB - 0.008), (-0.047, RB - 0.026, 0.003),
                                          (-0.064, RB - 0.024, 0.003)]), 'zy', -0.019, -0.0125)], bevel=0.001))  # the release tab
    for z in (-0.062, 0.042):    # the trigger plate's two pins
        pin(g, 'body_wzN__steel', z, RB + 0.002, 0.003, RW + 0.0004, RW + 0.0016, sides=16)
    # the action bars: along both sides of the tube from the receiver to the fore-end (it slides back over them)
    for s in (1, -1):
        add(g, 'body_wzN__steel', slab(C(rect(-0.312, RF + 0.004, TY - 0.0035, TY + 0.0035)), 'zy',
                                       *sorted((s * (TR - 0.002), s * (TR + 0.0018)))))

    # ---------------------------------------------------------------- THE BARREL, THE MAGAZINE TUBE, THE CAP
    add(g, 'barrel_wzN__metal', lathe([(RF + 0.004, 0), (RF + 0.004, BR + 0.0022), (RF - 0.03, BR + 0.0022), (RF - 0.034, BR),
                                       (MZ, BR), (MZ, 0)], y=BY, sides=32))
    add(g, 'barrel_wzN__void', lathe([(MZ - 0.0008, 0), (MZ - 0.0008, BR - 0.0026), (MZ + 0.004, BR - 0.0026), (MZ + 0.004, 0)],
                                     y=BY, sides=20))
    add(g, 'barrel_wzN__metal', lathe([(-0.62, 0), (-0.62, TR), (RF + 0.004, TR), (RF + 0.004, 0)], y=TY, sides=20))
    # the barrel ring: a lug under the barrel round the tube's end; the mag cap holds it
    ring = slab(C([(-0.62, BY), (-0.602, BY), (-0.602, TY - TR - 0.002, 0.004), (-0.62, TY - TR - 0.002, 0.004)]), 'zy',
                -0.0118, 0.0118)
    add(g, 'barrel_wzN__metal', hs([ring], bevel=0.0016))
    add(g, 'barrel_wzN__steel', lathe([(-0.662, 0), (-0.662, TR - 0.003), (-0.658, TR - 0.0008), (-0.632, TR - 0.0008),
                                       (-0.632, TR + 0.0012), (-0.62, TR + 0.0012), (-0.62, 0)], y=TY, sides=20))
    add(g, 'barrel_wzN__metal', hs([slab(C(rect(-0.65, -0.641, TY - TR - 0.009, TY - TR + 0.004, 0.003)), 'zy', -0.004, 0.004)],
                                   bevel=0.001))    # the cap's sling stud

    # ---------------------------------------------------------------- THE SIGHTS: ghost ring rear, ramp blade front
    GZ = g.spots['sight'][2]
    gbase = slab(C([(GZ - 0.018, RT - 0.003), (GZ + 0.022, RT - 0.003), (GZ + 0.022, RT + 0.005, 0.002), (GZ - 0.014, RT + 0.005, 0.003)]),
                 'zy', -0.0125, 0.0125)
    ears = [slab(C([(GZ - 0.007, RT + 0.003), (GZ + 0.012, RT + 0.003), (GZ + 0.012, SY + 0.004, 0.003), (GZ + 0.002, SY + 0.007, 0.003),
                    (GZ - 0.007, SY - 0.002, 0.004)]), 'zy', *sorted((s * 0.0088, s * 0.0122))) for s in (1, -1)]
    post = slab(C(rect(GZ - 0.0015, GZ + 0.0035, RT + 0.003, SY - 0.004)), 'zy', -0.003, 0.003)
    add(g, 'sight_wzN__metal', hs([gbase, post] + ears, bevel=0.0012))
    add(g, 'sight_wzN__metal', lathe([(GZ - 0.001, 0.0032), (GZ - 0.001, 0.0062), (GZ + 0.003, 0.0062), (GZ + 0.003, 0.0032)],
                                     y=SY, sides=20, closed=True))      # the ring, its aperture on the aim line
    FZ = -0.69
    fbase = lathe([(FZ - 0.018, 0), (FZ - 0.018, BR + 0.0022), (FZ + 0.012, BR + 0.0022), (FZ + 0.012, 0)], y=BY, sides=24)
    ramp = slab(C([(FZ - 0.016, BY + BR), (FZ + 0.012, BY + BR), (FZ + 0.012, BY + BR + 0.004, 0.002), (FZ - 0.002, SY - 0.003, 0.003),
                   (FZ - 0.012, SY - 0.003, 0.002), (FZ - 0.016, BY + BR + 0.006, 0.002)]), 'zy', -0.0058, 0.0058)
    blade = slab(C([(FZ - 0.01, SY - 0.004), (FZ - 0.003, SY - 0.004), (FZ - 0.0045, SY), (FZ - 0.0085, SY)]), 'zy', -0.0022, 0.0022)
    add(g, 'fsight_wzN__metal', hs([fbase, ramp], bevel=0.0012))
    add(g, 'fsight_wzN__steel', hs([blade], bevel=0.0004))

    # ---------------------------------------------------------------- THE FORE-END (node "pump", walnut, ribbed)
    PZ0, PZ1 = -0.522, -0.306                    # (pumped back 0.1 it just meets the receiver)
    FY, FR_ = TY - 0.002, 0.0285                 # its axis (just under the tube's) and its radius
    prof = [(PZ0, 0), (PZ0, FR_ - 0.009), (PZ0 + 0.014, FR_ - 0.0012)]
    for k in range(8):           # the ribs and grooves, all the way round
        z = PZ0 + 0.03 + 0.021 * k
        prof += [(z - 0.002, FR_), (z, FR_ - 0.003), (z + 0.004, FR_ - 0.003), (z + 0.006, FR_)]
    prof += [(PZ1 - 0.014, FR_ - 0.0012), (PZ1, FR_ - 0.008), (PZ1, 0)]
    fe = lathe(prof, y=FY, sides=28)
    top = slab(C(rect(PZ0 - 0.01, PZ1 + 0.01, BY - 0.009, BY + 0.05)), 'zy', -0.05, 0.05)    # (its channel under the barrel)
    add(g, 'pump_wzB__wood', hs([fe], cuts=[top], bevel=0.0, cb=0))

    # ---------------------------------------------------------------- THE STOCK (walnut, pistol-grip wrist), PAD, STUD
    BZ = 0.381                                                  # the butt (the pad behind it)
    HY, TOE = -0.021, -0.166                                    # the heel and toe (2.5 in of drop at the heel)
    ST = [(RR - 0.006, RT - 0.02), (0.085, 0.031, 0, 's'), (0.118, 0.016, 0, 's'), (0.152, 0.0105, 0, 's'), (BZ, HY),
          (BZ, TOE, 0.004), (0.29, -0.122, 0, 's'), (0.205, -0.092, 0, 's'), (0.172, -0.081, 0, 's'), (0.15, -0.096, 0.004),
          (0.122, -0.106, 0.005), (0.106, -0.094, 0, 's'), (0.092, -0.062, 0, 's'), (0.07, RB - 0.008, 0, 's'), (RR - 0.006, RB)]
    tol = K.CURVE_TOL; K.CURVE_TOL = 0.0004          # (a finer outline: the wrist and comb are seen up close)
    stock = slab(C(ST), 'zy', -0.0165, 0.0165)
    K.CURVE_TOL = tol
    # (slim at the wrist, swelling to the butt)
    for v in stock.verts:
        if v.co.z > 0.12:
            v.co.x *= 1.0 + 0.36 * min(1.0, (v.co.z - 0.12) / 0.2)
    add(g, 'stock_wzB__wood', hs([stock], bevel=0.0112, segs=5))
    add(g, 'stock_wzN__plate', hs([slab(C([(0.118, -0.103), (0.148, -0.094), (0.151, -0.101, 0.003), (0.122, -0.111, 0.003)]), 'zy',
                                        -0.0135, 0.0135)], bevel=0.0018))      # the grip cap
    pad = slab(C([(BZ - 0.003, HY + 0.003, 0.006), (BZ + 0.024, HY + 0.003, 0.008), (BZ + 0.026, (HY + TOE) / 2, 0, 's'),
                  (BZ + 0.024, TOE - 0.003, 0.008), (BZ - 0.003, TOE - 0.003, 0.006)]), 'zy', -0.0215, 0.0215)
    add(g, 'stock_wzB__rubber', hs([pad], bevel=0.005, segs=2))
    add(g, 'stock_wzN__metal', hs([slab(C(rect(0.326, 0.336, -0.144, -0.128, 0.003)), 'zy', -0.004, 0.004)], bevel=0.001))  # stud
    return g


BUILD = {'870': r870}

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
