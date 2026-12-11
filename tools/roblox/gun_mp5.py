# THE MP5 (base SMG, key 'smg'): main, 11 Dec 2026: the base guns as ACTUAL guns, one at a time, same recipe as the
# M4 (chunky but mechanical hard surface, an iconic real silhouette, the phone budget). An MP5A3 with its stock
# collapsed, at about 1.19 x real (the live SMG's spots fix its length: muzzle -0.37, buttplate 0.284):
#   - the stamped receiver with its side flutes, the ejection port and brass bump (right), the end cap;
#   - the cocking tube over the barrel to the front sight; the folding charging handle on its LEFT front (node
#     "charge", where the live base has it: the HK slap reload pulls it back and slaps it home);
#   - the hooded ring front sight, the drum rear sight between its ears (the aim line runs through both);
#   - the slim handguard, the tri-lug barrel end;
#   - the polymer trigger housing: guard, grip, the two push pins, the selector (left);
#   - the curved 30-round 9 mm magazine (node "mag") in its well, the paddle release behind it;
#   - the A3 stock collapsed: two struts along the receiver's sides, the buttplate and its pad.
# Same key and spots as the live SMG. The mag's middle sits within a few mm of the live base's; the charging handle
# too. The live base's dust "cover" node is gone (an MP5 has none; no reload moves it).
# Wrap zones: A (normal) = receiver, cocking tube, mag well; B (reverse) = handguard, trigger group, mag, buttpad;
# N = barrel, sights, handle, pins, struts, buttplate frame, end cap.
#   blender -b --factory-startup -P tools/roblox/gun_mp5.py -- <out_dir>
import bpy, bmesh, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import slab, merge, add
from gun_solid import live_spots, rect
from gun_m4test import C, hs, slot8, pin, lathe, radial_slot      # (the M4's helpers; importing it sets the phone knobs)


def mp5():
    key = 'smg'
    g = K.SolidGun('w_' + key)
    # (steel gunmetal against a darker satin polymer, so the parts read apart)
    g.slot('metal', '50555e', 'm'); g.slot('poly', '17181a', 'p'); g.slot('mag', '2c2f35', 'm')
    g.slot('rubber', '141517', 'r'); g.slot('steel', '8a9098', 's'); g.slot('void', '060708', 'm')
    g.spots = live_spots(key)
    SY, BY = g.spots['sight'][1], g.spots['muzzle'][1]        # the aim line 0.054, the bore 0.01
    RW = 0.0205                                                # the receiver tube's half width
    RT, RB = 0.042, -0.014                                     # its top and bottom
    RC = RT - RW                                               # the centre of its round top
    FR, RE = -0.135, 0.166                                     # its front (the trunnion) and its end cap
    CY, CR = 0.026, 0.0125                                     # the cocking tube's line and radius (below the top)

    def round_top(w, top, bot):     # the MP5's pressed receiver: flat sides, a round top
        c = top - w
        return C([(-w, bot), (w, bot), (w, c), (w * 0.7071, c + w * 0.7071, 0, 's'), (0, top, 0, 's'),
                  (-w * 0.7071, c + w * 0.7071, 0, 's'), (-w, c)])

    # ---------------------------------------------------------------- THE RECEIVER (node body, zone A)
    box = slab(round_top(RW, RT, RB), 'xy', FR, RE)
    # the mag well: slim (just round the mag), leaning forward with it, its front edge curved up into the receiver
    wellb = slab(C([(FR + 0.002, RB + 0.002), (-0.066, RB + 0.002), (-0.068, -0.054, 0.004), (-0.074, -0.064, 0.007),
                    (-0.131, -0.067, 0.004), (-0.136, -0.04, 0, 's'), (FR - 0.002, -0.018, 0, 's')]), 'zy', -0.0163, 0.0163)
    cuts = [slab(C(rect(-0.124, -0.077, -0.075, -0.04)), 'zy', -0.0146, 0.0146)]       # its mouth
    for s in (1, -1):     # the long pressed side channels the A3 stock's struts ride in
        cuts.append(slab(slot8(-0.07, 0.154, 0.0142, 0.0268, 0.005), 'zy', *sorted((s * (RW - 0.0028), s * 0.05))))
    for z in (-0.112, -0.096, 0.058, 0.074):     # the claw mount's notches on top, a pair front and rear
        cuts.append(slab(C(rect(z, z + 0.008, RT - 0.003, RT + 0.01)), 'zy', -0.011, 0.011))
    cuts.append(slab(C(rect(-0.102, -0.038, 0.0, 0.03, 0.002)), 'zy', RW - 0.0045, RW + 0.02))   # the ejection port
    add(g, 'body_wzA__metal', hs([box, wellb], cuts=cuts, bevel=0.0024, cb=0))
    # the front: the receiver tube's crimped nose tapering down into the cocking tube; the trunnion block under it
    collar = lathe([(FR - 0.013, 0), (FR - 0.013, 0.0168), (FR + 0.004, RW), (FR + 0.004, 0)], y=RC, sides=20)
    tblock = slab(C(rect(FR - 0.016, FR + 0.004, BY - 0.01, CY, 0.002)), 'zy', -0.0165, 0.0165)
    add(g, 'body_wzA__metal', hs([collar, tblock], bevel=0.0016))
    # the brass deflector bump behind the port (right)
    add(g, 'body_wzA__metal', hs([slab(C([(-0.032, 0.004), (-0.014, 0.008, 0.003), (-0.014, 0.026, 0.003), (-0.032, 0.03)]),
                                       'zy', RW - 0.002, RW + 0.0045)], bevel=0.0016))
    add(g, 'body_wzN__void', slab(C(rect(-0.1, -0.04, 0.002, 0.028)), 'zy', RW - 0.0056, RW - 0.0035))   # (the bolt, dark)
    # the end cap: round-topped like the tube, a touch proud of it
    add(g, 'body_wzN__metal', hs([slab(round_top(RW + 0.0012, RT + 0.0008, RB + 0.004), 'xy', RE - 0.004, RE + 0.01)],
                                 bevel=0.003, segs=2))
    # the cocking tube: a separate round tube over the barrel, from the trunnion to the front sight; its slot and
    # the L notch the handle rests in (left)
    tube = lathe([(-0.296, 0), (-0.296, CR), (FR - 0.01, CR), (FR - 0.01, 0)], y=CY, sides=20)
    slot = [slab(C(rect(-0.282, -0.17, CY - 0.0026, CY + 0.0026)), 'zy', -0.03, -CR + 0.003),
            slab(C(rect(-0.279, -0.269, CY - 0.0026, CY + 0.0098)), 'zy', -0.03, -CR + 0.003)]
    add(g, 'body_wzA__metal', hs([tube], cuts=slot, bevel=0.0012, cb=0))
    for z, y, x0 in ((-0.141, BY - 0.002, 0.0165), (-0.054, -0.03, 0.0175), (0.13, -0.026, 0.0175)):
        pin(g, 'body_wzN__steel', z, y, 0.0036 if y < 0 else 0.003, x0, x0 + 0.0016, sides=12)

    # ---------------------------------------------------------------- THE CHARGING HANDLE (node "charge", left front)
    # (its stem out of the tube's notch, the paddle folded forward along the tube)
    stem = lathe([(-CR + 0.002, 0), (-CR + 0.002, 0.0034), (-0.034, 0.0034), (-0.034, 0)], y=CY, z=-0.274, axis='x', sides=12)
    paddle = slab(C([(-0.293, CY - 0.0045, 0.003), (-0.27, CY - 0.0065, 0.004), (-0.27, CY + 0.0075, 0.004),
                     (-0.291, CY + 0.0055, 0.003)]), 'zy', -0.0395, -0.0305)
    add(g, 'charge_wzN__metal', merge([stem], bevel=0.0))
    add(g, 'charge_wzN__metal', hs([paddle], bevel=0.0018))
    g.origins['charge'] = (-CR, CY, -0.274)

    # ---------------------------------------------------------------- THE BARREL (+ tri-lug end), FRONT SIGHT
    add(g, 'barrel_wzN__metal', lathe([(FR - 0.02, 0), (FR - 0.02, 0.0105), (-0.322, 0.0105), (-0.322, 0.0092),
                                       (-0.37, 0.0092), (-0.37, 0)], y=BY, sides=16))
    lugs = [radial_slot(-0.362, -0.35, a, 0.006, 0.0128, 0.007, BY) for a in (90, 210, 330)]
    add(g, 'barrel_wzN__metal', hs(lugs, bevel=0.001))
    add(g, 'barrel_wzN__void', lathe([(-0.3712, 0), (-0.3712, 0.0048), (-0.368, 0.0048), (-0.368, 0)], y=BY, sides=10))
    # the front sight base: a casting round barrel and tube, the hood ring on top, the post in it
    fsb = slab(C([(-0.31, BY - 0.012), (-0.288, BY - 0.012), (-0.288, CY + CR + 0.004, 0.003), (-0.31, CY + CR + 0.004, 0.003)]),
               'zy', -0.0135, 0.0135)
    hood = lathe([(-0.309, 0.0098), (-0.309, 0.014), (-0.291, 0.014), (-0.291, 0.0098)], y=SY, sides=20, closed=True)
    neck = slab(C(rect(-0.306, -0.294, CY + CR, SY - 0.011)), 'zy', -0.0075, 0.0075)
    add(g, 'fsight_wzN__metal', hs([fsb, neck], bevel=0.0018))
    add(g, 'fsight_wzN__metal', merge([hood], bevel=0.0))
    add(g, 'fsight_wzN__metal', hs([slab(C([(-0.3025, SY - 0.011), (-0.2975, SY - 0.011), (-0.2988, SY), (-0.3012, SY)]),
                                         'zy', -0.0022, 0.0022)], bevel=0.0005))

    # ---------------------------------------------------------------- THE REAR SIGHT: the drum between two ears
    RZ0, RZ1 = 0.1, 0.142
    rbase = slab(C(rect(RZ0, RZ1, RC + 0.006, RT + 0.004, 0.002)), 'zy', -0.016, 0.016)     # (its clamp sits into the top)
    ears = [slab(C([(RZ0 - 0.006, RT + 0.002), (RZ1, RT + 0.002), (RZ1, SY - 0.007, 0.008), (RZ0 + 0.012, SY + 0.003, 0.01),
                    (RZ0 - 0.006, RT + 0.008, 0.005)]), 'zy', *sorted((s * 0.0132, s * 0.0162))) for s in (1, -1)]
    add(g, 'sight_wzN__metal', hs([rbase] + ears, bevel=0.0014))
    # (the drum: a short upright cylinder standing above the ears; its aperture runs fore and aft on the aim line)
    dr = slab(C([(0.121 + 0.0112 * math.cos(2 * math.pi * k / 12), 0.0112 * math.sin(2 * math.pi * k / 12), 0, 's')
                 for k in range(12)]), 'zx', RT, SY + 0.0095)
    ap = lathe([(0.1, 0), (0.1, 0.0026), (0.145, 0.0026), (0.145, 0)], y=SY, sides=10)
    add(g, 'sight_wzN__metal', hs([dr], cuts=[ap], bevel=0.0014, cb=0))

    # ---------------------------------------------------------------- THE HANDGUARD (polymer, slim, round, a front lip)
    # (narrower than the receiver, wrapped round the barrel under the cocking tube, which stays clear above it)
    HG = C([(-0.011, 0.0205), (0.011, 0.0205), (0.0163, 0.0125, 0, 's'), (0.0172, -0.005, 0, 's'), (0.0136, -0.021, 0, 's'),
            (0.0, -0.0265, 0, 's'), (-0.0136, -0.021, 0, 's'), (-0.0172, -0.005, 0, 's'), (-0.0163, 0.0125, 0, 's')])
    hg = slab(HG, 'xy', -0.284, FR - 0.016)
    lip = slab(C([(-0.284, -0.016), (-0.268, -0.016), (-0.271, -0.041, 0.004), (-0.287, -0.041, 0.005)]), 'zy', -0.0138, 0.0138)
    hcuts = []
    for s in (1, -1):     # two grip grooves along each side
        for y in (0.004, -0.0055, -0.015):     # (three shallow ribs round its belly)
            hcuts.append(slab(C(rect(-0.256, -0.164, y - 0.0015, y + 0.0015, 0.0012)), 'zy', *sorted((s * 0.0162, s * 0.04))))
    add(g, 'fore_wzB__poly', hs([hg, lip], cuts=hcuts, bevel=0.0024, cb=0))

    # ---------------------------------------------------------------- THE TRIGGER GROUP (polymer housing, its own part)
    # the housing under the receiver; the moulded D guard looped below it; a short raked grip; selector; pins
    HB = -0.048                                                 # the housing's underside (a full housing)
    TH = [(-0.064, RB + 0.003), (0.15, RB + 0.003), (0.15, -0.024, 0.004), (0.112, HB, 0.008), (-0.064, HB, 0.005)]
    add(g, 'grip_wzB__poly', hs([slab(C(TH), 'zy', -0.0175, 0.0175)], bevel=0.0026))
    guard = slab(C([(-0.06, HB + 0.004), (0.026, HB + 0.004), (0.031, -0.085, 0.005), (-0.04, -0.085, 0.014),
                    (-0.06, -0.064, 0.011)]), 'zy', -0.0068, 0.0068)
    ghole = slab(C([(-0.048, HB - 0.0004), (0.019, HB - 0.0004), (0.023, -0.0766, 0.004), (-0.035, -0.0766, 0.01),
                    (-0.048, -0.063, 0.009)]), 'zy', -0.02, 0.02)
    add(g, 'grip_wzB__poly', hs([guard], cuts=[ghole], bevel=0.0022))
    # the grip: slim (about as deep as the receiver tube), raked 20 degrees through the grip spot, a smooth front with
    # a gentle swell (the SEF grip), a palm hump at the back, a flared base
    def gc_(y): return 0.06 + 0.364 * (-0.1 - y)
    GF = [(gc_(y) - 0.0205 + d, y) for y, d in ((-0.066, 0.0), (-0.1, -0.0022), (-0.134, 0.0008))]
    GR = ([(gc_(HB) - 0.021, HB), (gc_(HB) + 0.021, HB), (gc_(-0.08) + 0.0225, -0.08, 0, 's'), (gc_(-0.108) + 0.0262, -0.108, 0, 's'),
           (gc_(-0.14) + 0.0222, -0.14, 0, 's'), (gc_(-0.154) + 0.0262, -0.154, 0.003), (gc_(-0.161) + 0.024, -0.161, 0.003),
           (gc_(-0.161) - 0.0225, -0.161, 0.003), (gc_(-0.152) - 0.0245, -0.152, 0.002)]
          + [(z, y, 0, 's') for z, y in reversed(GF)])
    add(g, 'grip_wzB__poly', hs([slab(C(GR), 'zy', -0.0148, 0.0148)], bevel=0.0032, segs=2))
    add(g, 'grip_wzN__metal', hs([slab(C([(-0.016, HB), (-0.005, HB), (-0.002, -0.064, 0, 's'), (-0.006, -0.071, 0.003),
                                          (-0.013, -0.07, 0.0025), (-0.01, -0.06, 0, 's')]), 'zy', -0.0055, 0.0055)],
                                 bevel=0.0012))     # the trigger
    # the selector (left): its hub and the lever pointing forward
    hub = lathe([(-0.0175 - 0.004, 0), (-0.0175 - 0.004, 0.0076), (-0.0165, 0.0076), (-0.0165, 0)], y=-0.031, z=0.078,
                axis='x', sides=14)
    lev = slab(C([(0.078, -0.0265), (0.048, -0.0235, 0.002), (0.048, -0.0325, 0.002), (0.078, -0.0355)]), 'zy', -0.0225, -0.019)
    add(g, 'grip_wzN__metal', merge([hub, lev], bevel=0.0))
    # the paddle release behind the well
    # the paddle release: behind the mag, ahead of the guard, its blade hanging below the housing
    add(g, 'grip_wzN__steel', hs([slab(C([(-0.0745, -0.034), (-0.063, -0.034), (-0.063, -0.071, 0.002), (-0.068, -0.079, 0.002),
                                          (-0.075, -0.077, 0.002)]), 'zy', -0.0095, 0.0095)], bevel=0.0012))

    # ---------------------------------------------------------------- THE MAGAZINE (node "mag"): curved 9 mm
    M = [(-0.077, -0.04), (-0.078, -0.09, 0, 's'), (-0.09, -0.16, 0, 's'), (-0.112, -0.212, 0, 's'), (-0.136, -0.236),
         (-0.188, -0.224), (-0.164, -0.18, 0, 's'), (-0.138, -0.12, 0, 's'), (-0.124, -0.07, 0, 's'), (-0.123, -0.04)]
    mag = slab(C(M), 'zy', -0.0138, 0.0138)
    mc = []
    for s in (1, -1):     # one long groove following the curve, each side
        a, b = sorted((s * 0.0124, s * 0.03))
        mc.append(slab(C([(-0.098, -0.078), (-0.092, -0.078, 0.001), (-0.094, -0.12, 0, 's'), (-0.11, -0.178, 0, 's'),
                          (-0.128, -0.208, 0.001), (-0.134, -0.208), (-0.117, -0.178, 0, 's'), (-0.1, -0.12, 0, 's')]),
                       'zy', a, b))
    add(g, 'mag_wzB__mag', hs([mag], cuts=mc, bevel=0.002, cb=0))
    add(g, 'mag_wzB__mag', hs([slab(C([(-0.134, -0.233), (-0.191, -0.221), (-0.193, -0.229, 0.002), (-0.136, -0.242, 0.002)]),
                                    'zy', -0.0158, 0.0158)], bevel=0.0014))       # the floorplate
    g.origins['mag'] = (0.0, -0.05, -0.1)

    # ---------------------------------------------------------------- THE A3 STOCK, COLLAPSED
    # two straight flat struts in the receiver's side channels, back past the end cap to the buttplate; the frame;
    # one curved rubber pad
    BZ = 0.23
    for s in (1, -1):
        a, b = sorted((s * (RW - 0.0026), s * (RW + 0.0016)))
        add(g, 'stock_wzN__metal', hs([slab(C(rect(0.02, BZ + 0.006, 0.0172, 0.0238)), 'zy', a, b)], bevel=0.0014))
    frame = slab(C([(BZ, 0.036, 0.008), (BZ + 0.014, 0.036, 0.006), (BZ + 0.014, -0.09, 0.006), (BZ, -0.09, 0.008)]), 'zy',
                 -0.026, 0.026)
    win = slab(C(rect(BZ - 0.006, BZ + 0.024, -0.068, 0.016, 0.008)), 'zy', -0.019, 0.019)
    add(g, 'stock_wzN__metal', hs([frame], cuts=[win], bevel=0.0024))
    pad = slab(C([(BZ + 0.011, 0.039, 0.006), (BZ + 0.022, 0.039, 0.006), (BZ + 0.029, 0.004, 0, 's'), (BZ + 0.029, -0.06, 0, 's'),
                  (BZ + 0.021, -0.094, 0.006), (BZ + 0.011, -0.094, 0.006)]), 'zy', -0.0262, 0.0262)
    add(g, 'stock_wzB__rubber', hs([pad], bevel=0.004, segs=2))
    return g


BUILD = {'mp5': mp5}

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
