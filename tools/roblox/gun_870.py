# THE 870 MIX (base Shotgun, key 'shotgun'). Owner, 11 Dec 2026, on the base guns: "a mix of the two more realistic but
# still in the realms of rivals guns". A real 870 read (the real build is git 6f86af0d), made chunkier and simpler:
# barrel, tube, sights, guard and controls 1.3-1.7x, one ribbed fore-end (three shallow side grooves), the small pins
# and studs dropped,
# softer bevels with crisp edges; clean colour blocks: a satin gunmetal receiver and barrel, lighter warm wood in one
# flat tone, a dark trigger plate and pad. A pump-action 870 police model at about 1.17 x real (the live shotgun's
# spots: muzzle -0.74, the aim line 0.0712 high, the grip spot in the stock's wrist, the fore spot on the pump):
#   - the receiver: flat sides and a rounded top, the ejection port (right) with the bolt in it, the loading port under
#     it with the shell carrier, the trigger plate with its guard, the cross-bolt safety, the action release (left);
#   - the 18-inch barrel, the magazine tube under it to the mag cap and the barrel ring, the action bars along the tube;
#   - the rifle sights the police guns carry: a ghost ring rear on the receiver (node "sight"), a ramp blade front
#     (node "fsight", a red insert on the blade's rear face since 12 Dec round 2, slot "insert"), both on the aim line;
#   - the grooved wood fore-end (node "pump", it slides on the tube: the game pumps it back 0.1 every shot);
#   - the wood stock with its pistol-grip wrist and cap, the black recoil pad.
# Same key and spots as the live Shotgun. The action bars sit in the body: the fore-end slides back over them.
# Wrap zones: A (normal) = the receiver; B (reverse) = the stock and the fore-end; N = barrel, tube, sights, trigger
# plate, small parts, the pad (kept rubber).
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
    # (satin gunmetal, a lighter warm wood in one flat tone, a dark trigger plate and pad)
    g.slot('metal', '5a5f69', 's'); g.rough['metal'] = 0.4; g.slot('plate', '26282d', 'p')
    g.slot('wood', '9c6848', 'r'); g.rough['wood'] = 0.58; g.slot('rubber', '18191c', 'r'); g.slot('void', '060708', 'm')
    g.slot('insert', 'b8392d', 'p')                              # (the front blade's red insert: the one accent)
    g.spots = live_spots(key)
    SY, BY = g.spots['sight'][1], g.spots['muzzle'][1]        # the aim line 0.0712, the bore 0.025
    MZ = g.spots['muzzle'][2]                                  # the muzzle -0.74
    RW, RT, RB = 0.0255, 0.0602, -0.0245                       # the receiver's half width, top (a clear step over the barrel), bottom
    RF, RR = -0.205, 0.056                                     # its front and back
    BR = 0.0234                                                # the barrel's radius
    TY, TR = -0.0215, 0.0242                                   # the magazine tube's line and radius (it meets the barrel)

    # ---------------------------------------------------------------- THE RECEIVER (node body, zone A)
    XS = C([(-RW + 0.0075, RB), (RW - 0.0075, RB), (RW, RB + 0.0085), (RW, RT - 0.019), (RW - 0.0072, RT - 0.0036, 0, 's'), (0.0, RT, 0, 's'),
            (-RW + 0.0072, RT - 0.0036, 0, 's'), (-RW, RT - 0.019), (-RW, RB + 0.0085)])
    rec = slab(XS, 'xy', RF, RR - 0.03)
    tail = slab(C([(RR - 0.032, RB + 0.001), (RR - 0.032, RT - 0.001), (RR - 0.016, RT - 0.004, 0, 's'), (RR - 0.005, RT - 0.014, 0, 's'),
                   (RR, RT - 0.023), (RR, RB + 0.001)]), 'zy', -RW + 0.0008, RW - 0.0008)   # (its back curves down into the wood)
    cuts = [slab(C(rect(-0.174, -0.074, 0.004, 0.044, 0.004)), 'zy', RW - 0.0068, RW + 0.02),            # the ejection port
            slab(C(rect(-0.168, -0.07, RB - 0.01, RB + 0.006, 0.006)), 'zy', -0.0172, 0.0172),          # the loading port
            slab(slot8(-0.178, -0.022, RB + 0.013, RT - 0.024, 0.008), 'zy', -RW - 0.02, -RW + 0.0042)]  # the left panel
    add(g, 'body_wzA__metal', hs([rec, tail], cuts=cuts, bevel=0.0052, segs=2, cb=0))
    add(g, 'body_wzN__void', slab(C(rect(-0.172, -0.076, 0.006, 0.042)), 'zy', RW - 0.0072, RW - 0.0062))          # the port's dark
    add(g, 'body_wzN__metal', hs([slab(C(rect(-0.152, -0.098, 0.012, 0.034, 0.003)), 'zy', RW - 0.007, RW - 0.0032)],
                                 bevel=0.0012))     # the bolt face
    add(g, 'body_wzN__void', slab(C(rect(-0.165, -0.073, RB + 0.003, RB + 0.006)), 'zy', -0.015, 0.015))     # the carrier
    # the trigger plate, its guard and trigger, the cross-bolt safety behind it, the action release ahead (left)
    plate = slab(C([(-0.086, RB + 0.002, 0.006), (-0.072, RB + 0.01, 0.004), (RR - 0.016, RB + 0.01), (RR - 0.02, RB - 0.015, 0.006),
                    (-0.068, RB - 0.015, 0.008)]),
                 'zy', -RW - 0.0006, RW + 0.0006)        # (the aluminium plate, its seam along the receiver's sides)
    add(g, 'body_wzN__plate', hs([plate], bevel=0.0024))
    guard = slab(C([(-0.05, RB - 0.008), (0.047, RB - 0.008), (0.043, -0.08, 0.014), (-0.008, -0.087, 0.017), (-0.05, -0.071, 0.021)]),
                 'zy', -0.0155, 0.0155)
    ghole = slab(C([(-0.032, RB - 0.0125), (0.029, RB - 0.0125), (0.026, -0.066, 0.008), (-0.008, -0.0705, 0.01),
                    (-0.032, -0.059, 0.012)]), 'zy', -0.025, 0.025)
    add(g, 'body_wzN__plate', hs([guard], cuts=[ghole], bevel=0.0036))
    add(g, 'body_wzN__metal', hs([slab(C([(-0.01, RB - 0.012), (0.004, RB - 0.012), (0.008, -0.054, 0, 's'), (0.0, -0.063, 0.004),
                                          (-0.009, -0.061, 0.003), (-0.005, -0.048, 0, 's')]), 'zy', -0.0082, 0.0082)],
                                 bevel=0.0018))     # the trigger
    add(g, 'body_wzN__metal', lathe([(-0.0262, 0), (-0.0262, 0.0068), (0.0262, 0.0068), (0.0262, 0)], y=RB - 0.004, z=0.03,
                                    axis='x', sides=16))     # the cross-bolt safety, standing out both sides
    add(g, 'body_wzN__metal', hs([slab(C([(-0.064, RB - 0.008), (-0.044, RB - 0.008), (-0.045, RB - 0.029, 0.004),
                                          (-0.066, RB - 0.027, 0.004)]), 'zy', -0.022, -0.0135)], bevel=0.0016))  # the release tab
    # the action bars: along both sides of the tube from the receiver to the fore-end (it slides back over them)
    for s in (1, -1):
        add(g, 'body_wzN__plate', slab(C(rect(-0.312, RF + 0.004, TY - 0.0065, TY + 0.0065)), 'zy',
                                       *sorted((s * (TR - 0.002), s * (TR + 0.0042)))))

    # ---------------------------------------------------------------- THE BARREL, THE MAGAZINE TUBE, THE CAP
    add(g, 'barrel_wzN__metal', lathe([(RF + 0.004, 0), (RF + 0.004, BR + 0.003), (RF - 0.03, BR + 0.003), (RF - 0.035, BR),
                                       (MZ + 0.006, BR), (MZ, BR - 0.002), (MZ, 0)], y=BY, sides=24))
    add(g, 'barrel_wzN__void', lathe([(MZ - 0.0008, 0), (MZ - 0.0008, BR - 0.0042), (MZ + 0.004, BR - 0.0042), (MZ + 0.004, 0)],
                                     y=BY, sides=16))
    add(g, 'barrel_wzN__metal', lathe([(-0.62, 0), (-0.62, TR), (RF + 0.004, TR), (RF + 0.004, 0)], y=TY, sides=20))
    # the barrel ring: a lug under the barrel round the tube's end; the mag cap holds it
    ring = slab(C([(-0.0285, BY + BR + 0.0045, 0.016), (0.0285, BY + BR + 0.0045, 0.016), (0.0285, TY - TR - 0.004, 0.008),
                   (-0.0285, TY - TR - 0.004, 0.008)]), 'xy', -0.626, -0.598)
    add(g, 'barrel_wzN__plate', hs([ring], bevel=0.003))
    add(g, 'barrel_wzN__plate', lathe([(-0.664, 0), (-0.664, TR - 0.004), (-0.659, TR + 0.0008), (-0.622, TR + 0.0008),
                                       (-0.622, 0)], y=TY, sides=20))      # the mag cap

    # ---------------------------------------------------------------- THE SIGHTS: ghost ring rear, ramp blade front
    GZ = g.spots['sight'][2]
    # (12 Dec 2026, the owner: "some of the aimdown signs on the base guns ... are hard to see through": the thick ring
    # between two tall ears left a 1.4 % hole. Now a thin ghost ring, the opening 0.75 of its width, standing on the
    # receiver over a low saddle, nothing beside it above its bottom; ring and saddle apart: a union leaves a sliver)
    RO, RI = 0.0115, 0.0091                                    # (the space between the receiver's top and the aim line)
    gbase = slab(C([(GZ - 0.024, RT - 0.004), (GZ + 0.028, RT - 0.004), (GZ + 0.028, RT + 0.001, 0.0025), (GZ - 0.018, RT + 0.001, 0.003)]),
                 'zy', -0.0175, 0.0175)
    add(g, 'sight_wzN__metal', hs([gbase], bevel=0.0018))
    add(g, 'sight_wzN__metal', hs([lathe([(GZ - 0.003, RI), (GZ - 0.003, RO), (GZ + 0.005, RO), (GZ + 0.005, RI)],
                                         y=SY, sides=44, closed=True)], bevel=0.0007))      # the ring (a small bevel: the wall is 2.4 mm)
    FZ = -0.69
    fbase = lathe([(FZ - 0.02, 0), (FZ - 0.02, BR + 0.003), (FZ + 0.014, BR + 0.003), (FZ + 0.014, 0)], y=BY, sides=24)
    ramp = slab(C([(FZ - 0.018, BY + BR - 0.001), (FZ + 0.014, BY + BR - 0.001), (FZ + 0.014, BY + BR + 0.004, 0.002), (FZ - 0.001, SY - 0.006, 0.003),
                   (FZ - 0.015, SY - 0.006, 0.002), (FZ - 0.018, BY + BR + 0.006, 0.002)]), 'zy', -0.0095, 0.0095)
    blade = slab(C([(FZ - 0.0135, SY - 0.0075), (FZ - 0.0015, SY - 0.0075), (FZ - 0.004, SY, 0.0014), (FZ - 0.011, SY, 0.0014)]),
                 'zy', -0.005, 0.005)
    add(g, 'fsight_wzN__plate', hs([fbase, ramp], bevel=0.0016))      # (the ramp's foot 1 mm into the ring: on its top it folded)
    # (round 2: the blade 7.5 mm tall over a lower ramp, so more of it shows in the ring. Kept dark, with a red insert on
    # its rear face's top 45 % (a fibre-optic front like the 870 tactical's), laid on the face's slope 0.5 mm proud: the
    # dark blade reads on light walls, the red on dark ones (an off-white blade vanished on the range's beige). The
    # blade a solid of its own: in the ramp's union it folded the ramp's top)
    add(g, 'fsight_wzN__plate', hs([blade], bevel=0.0012))
    def blade_z(y): return FZ - 0.0015 - 0.0025 * (y - (SY - 0.0075)) / 0.0075
    ya, yb = SY - 0.005, SY - 0.0016
    add(g, 'fsight_wzN__insert', hs([slab(C([(blade_z(ya) + 0.0005, ya), (blade_z(yb) + 0.0005, yb), (blade_z(yb) - 0.002, yb),
                                             (blade_z(ya) - 0.002, ya)]), 'zy', -0.0038, 0.0038)], bevel=0.0004))

    # ---------------------------------------------------------------- THE FORE-END (node "pump", walnut, ribbed)
    PZ0, PZ1 = -0.522, -0.306                    # (pumped back 0.1 it just meets the receiver)
    # (its top over the barrel's lower third, its bottom deep under the tube: the middle stays near the live pump's,
    #  which the skins' pumps match)
    FT, FB, FW_ = BY - 0.008, TY - TR - 0.0185, 0.0335      # its top, bottom and half width

    def fe_xs(e):           # its cross-section: a rounded cradle round the tube and the barrel's lower half, inset by e
        w, t, b = FW_ - e, FT - e * 0.3, FB + e
        return C([(-w, t, 0.0115), (w, t, 0.0115), (w + 0.0016, (t + b) / 2, 0, 's'), (w, b, 0.016), (-w, b, 0.016),
                  (-w - 0.0016, (t + b) / 2, 0, 's')])
    # (one body, its top and bottom lines unbroken; three shallow grooves inset on the flat sides only)
    gcut = []
    for s_ in (1, -1):
        for z in (PZ0 + 0.052, PZ0 + 0.104, PZ0 + 0.156):
            gcut.append(slab(C(rect(z - 0.002, z + 0.0108, FB + 0.018, FT - 0.013, 0.0045)), 'zy',
                             *sorted((s_ * (FW_ - 0.0034), s_ * 0.07))))
    add(g, 'pump_wzB__wood', hs([slab(fe_xs(0.0), 'xy', PZ0, PZ1)], cuts=gcut, bevel=0.0042, segs=2, cb=0.0012))

    # ---------------------------------------------------------------- THE STOCK (walnut, pistol-grip wrist), PAD, STUD
    BZ = 0.381                                                  # the butt (the pad behind it)
    HY, TOE = -0.021, -0.166                                    # the heel and toe (2.5 in of drop at the heel)
    ST = [(RR - 0.006, RT - 0.024), (0.085, 0.033, 0, 's'), (0.118, 0.025, 0, 's'), (0.152, 0.019, 0, 's'), (BZ, HY),
          (BZ, TOE, 0.004), (0.29, -0.122, 0, 's'), (0.205, -0.092, 0, 's'), (0.172, -0.081, 0, 's'), (0.15, -0.096, 0.004),
          (0.122, -0.106, 0.005), (0.106, -0.094, 0, 's'), (0.092, -0.062, 0, 's'), (0.07, RB - 0.008, 0, 's'), (RR - 0.006, RB)]
    tol = K.CURVE_TOL; K.CURVE_TOL = 0.0004          # (a finer outline: the wrist and comb are seen up close)
    stock = slab(C(ST), 'zy', -0.0272, 0.0272)
    K.CURVE_TOL = tol
    # (slim at the wrist, swelling to the butt)
    for v in stock.verts:
        if v.co.z > 0.12:
            v.co.x *= 1.0 + 0.12 * min(1.0, (v.co.z - 0.12) / 0.2)
    add(g, 'stock_wzB__wood', hs([stock], bevel=0.0205, segs=3))
    add(g, 'stock_wzN__plate', hs([slab(C([(0.116, -0.102), (0.149, -0.092), (0.153, -0.102, 0.004), (0.12, -0.113, 0.004)]), 'zy',
                                        -0.0205, 0.0205)], bevel=0.003))      # the grip cap
    pad = slab(C([(BZ - 0.003, HY + 0.004, 0.008), (BZ + 0.032, HY + 0.004, 0.011), (BZ + 0.035, (HY + TOE) / 2, 0, 's'),
                  (BZ + 0.032, TOE - 0.004, 0.011), (BZ - 0.003, TOE - 0.004, 0.008)]), 'zy', -0.0318, 0.0318)
    add(g, 'stock_wzN__rubber', hs([pad], bevel=0.0068, segs=2))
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
