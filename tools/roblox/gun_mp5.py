# THE MP5 (base SMG, key 'smg'): main, 11 Dec 2026: the base guns as ACTUAL guns, one at a time, same recipe as the
# M4. Then the owner on the real build: "I want a mix of the two more realistic but still in the realms of rivals
# guns..": the MIX (this build): the real MP5's silhouette and its key parts, chunkier (thin parts about 1.5-2x, the
# mag, sights, muzzle and grip a touch big), fewer and bigger details, soft round bevels with crisp edges, clean colour
# blocks like the live kit: gunmetal + charcoal with the live SMG's teal on the handguard, stock and floorplate.
# An MP5A2 (fixed stock) at about 1.19 x real (the live SMG's spots fix it: muzzle -0.37, the aim line 0.054):
#   - the receiver with its round top, the side flute, the ejection port (right), the end cap;
#   - the cocking tube over the barrel to the front sight; the charging handle on its LEFT front (node "charge");
#   - the hooded front sight; the rear sight is the drum's aperture alone, a thin ring (12 Dec: see-through aiming);
#   - the wide ribbed handguard, the tri-lug muzzle;
#   - the trigger housing: a thick guard, the grip, the selector, two push pins;
#   - the curved magazine (node "mag"), its teal floorplate;
#   - the fixed stock and its rubber pad.
# Same key and spots as the live SMG; the mag and charge middles within a few mm of the live base's. The live base's
# dust "cover" node is gone (an MP5 has none; no reload moves it). (The fully real build: git 325ad28c.)
# Wrap zones: A (normal) = receiver, cocking tube; B (reverse) = handguard, stock, trigger group, mag; N = barrel,
# sights, handle, pins, end cap, floorplate, pad.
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
    # (satin gunmetal metal, charcoal polymer, the live SMG's calm teal on the furniture)
    g.slot('metal', '666d79', 's'); g.rough['metal'] = 0.38
    g.slot('poly', '1b1c20', 'p'); g.slot('teal', '33625d', 'p')
    g.slot('rubber', '18191c', 'r'); g.slot('void', '08090a', 'm')
    g.spots = live_spots(key)
    SY, BY = g.spots['sight'][1], g.spots['muzzle'][1]        # the aim line 0.054, the bore 0.01
    RW = 0.0218                                                # the receiver's half width
    RT, RB = 0.0425, -0.016                                    # its top and bottom
    RC = RT - RW                                               # the centre of its round top
    FR, RE = -0.135, 0.162                                     # its front (the trunnion) and its end cap
    CY, CR = 0.0222, 0.0214                                    # the cocking tube's line and radius

    def round_top(w, top, bot):
        c = top - w
        return C([(-w, bot), (w, bot), (w, c), (w * 0.7071, c + w * 0.7071, 0, 's'), (0, top, 0, 's'),
                  (-w * 0.7071, c + w * 0.7071, 0, 's'), (-w, c)])

    # ---------------------------------------------------------------- THE RECEIVER (node body, zone A)
    box = slab(round_top(RW, RT, RB), 'xy', FR, RE)
    wellb = slab(C([(FR + 0.002, RB + 0.002), (-0.056, RB + 0.002), (-0.06, -0.034, 0, 's'), (-0.068, -0.058, 0.004), (-0.078, -0.067, 0.009),
                    (-0.134, -0.069, 0.006), (-0.139, -0.04, 0, 's'), (FR - 0.002, -0.02, 0, 's')]), 'zy', -0.0186, 0.0186)
    cuts = [slab(C(rect(-0.126, -0.075, -0.077, -0.04)), 'zy', -0.0168, 0.0168)]       # its mouth
    for s in (1, -1):     # the side flute, one broad channel each side
        cuts.append(slab(slot8(-0.05, 0.136, 0.006, 0.03, 0.007), 'zy', *sorted((s * (RW - 0.0032), s * 0.05))))
    cuts.append(slab(slot8(-0.104, -0.036, -0.002, 0.031, 0.005), 'zy', RW - 0.005, RW + 0.02))   # the ejection port
    add(g, 'body_wzA__metal', hs([box, wellb], cuts=cuts, bevel=0.0046, segs=2, cb=0))
    collar = lathe([(FR - 0.014, 0), (FR - 0.014, 0.0185), (FR + 0.004, RW), (FR + 0.004, 0)], y=RC, sides=24)
    add(g, 'body_wzA__metal', hs([collar], bevel=0.002))
    add(g, 'body_wzN__void', slab(C(rect(-0.1, -0.04, 0.0, 0.029)), 'zy', RW - 0.0064, RW - 0.004))   # (the bolt, dark)
    add(g, 'body_wzN__metal', hs([slab(round_top(RW + 0.0016, RT + 0.0012, RB + 0.004), 'xy', RE - 0.004, RE + 0.012)],
                                 bevel=0.0036, segs=2))      # the end cap
    tube = lathe([(-0.298, 0), (-0.298, CR), (FR - 0.012, CR), (FR - 0.012, 0)], y=CY, sides=28)
    slot = [slab(C(rect(-0.282, -0.176, CY - 0.0036, CY + 0.0036)), 'zy', -0.03, -CR + 0.004)]
    add(g, 'body_wzA__metal', hs([tube], cuts=slot, bevel=0.0018, cb=0))
    for z, y in ((-0.05, -0.033), (0.128, -0.03)):          # the two push pins, big
        pin(g, 'grip_wzN__metal', z, y, 0.0052, 0.0198, 0.0218, sides=10)

    # ---------------------------------------------------------------- THE CHARGING HANDLE (node "charge", left front)
    stem = lathe([(-CR + 0.003, 0), (-CR + 0.003, 0.0052), (-0.04, 0.0052), (-0.04, 0)], y=CY, z=-0.274, axis='x', sides=12)
    paddle = slab(C([(-0.296, CY - 0.007, 0.004), (-0.266, CY - 0.0095, 0.006), (-0.266, CY + 0.0105, 0.006),
                     (-0.294, CY + 0.008, 0.004)]), 'zy', -0.0475, -0.0355)
    add(g, 'charge_wzN__poly', merge([stem], bevel=0.0))
    add(g, 'charge_wzN__poly', hs([paddle], bevel=0.0032))
    g.origins['charge'] = (-CR, CY, -0.274)

    # ---------------------------------------------------------------- THE BARREL, THE TRI-LUG MUZZLE, THE FRONT SIGHT
    add(g, 'barrel_wzN__metal', lathe([(FR - 0.02, 0), (FR - 0.02, 0.0158), (-0.33, 0.0158), (-0.33, 0)], y=BY, sides=24))
    add(g, 'barrel_wzN__metal', lathe([(-0.37, 0), (-0.37, 0.0166), (-0.365, 0.019), (-0.335, 0.019), (-0.33, 0.0166),
                                       (-0.33, 0)], y=BY, sides=24))
    lugs = [radial_slot(-0.364, -0.344, a, 0.015, 0.0236, 0.011, BY) for a in (90, 210, 330)]
    add(g, 'barrel_wzN__metal', hs(lugs, bevel=0.0016))
    add(g, 'barrel_wzN__void', lathe([(-0.3712, 0), (-0.3712, 0.0082), (-0.364, 0.0082), (-0.364, 0)], y=BY, sides=16))
    fsb = slab(C([(-0.316, BY - 0.019), (-0.282, BY - 0.019), (-0.282, CY + CR + 0.002, 0.005), (-0.316, CY + CR + 0.002, 0.005)]),
               'zy', -0.019, 0.019)
    add(g, 'fsight_wzN__metal', hs([fsb], bevel=0.0028, segs=2))
    add(g, 'fsight_wzN__metal', lathe([(-0.314, 0.0148), (-0.314, 0.0182), (-0.285, 0.0182), (-0.285, 0.0148)], y=SY, sides=32,
                                      closed=True))      # the hood ring (thin: it shows inside the rear ring when aimed)
    add(g, 'fsight_wzN__metal', hs([slab(C([(-0.304, SY - 0.013), (-0.296, SY - 0.013), (-0.2978, SY), (-0.3022, SY)]),
                                         'zy', -0.0038, 0.0038)], bevel=0.0008))      # the post

    # ---------------------------------------------------------------- THE REAR SIGHT: a thin aperture ring
    # (12 Dec 2026, the owner: "some of the aimdown signs on the base guns like the smg are hard to see through": the
    # solid drum between two tall ears left a pinhole. Now the drum's aperture alone, a thin ring on the aim line (the
    # opening 0.76 of its width, the wall 0.12, Rivals' ring sight) seated in a low plate, nothing beside it above its
    # bottom; the hooded front post shows inside it.)
    RZ0, RZ1, RO, RI = 0.098, 0.146, 0.0143, 0.0113          # (the opening's bottom just clears the receiver's top)
    rbase = slab(C(rect(RZ0 - 0.004, RZ1 + 0.002, RC + 0.006, RT - 0.0006, 0.003)), 'zy', -0.02, 0.02)     # (a saddle)
    ring = lathe([(0.117, RI), (0.117, RO), (0.127, RO), (0.127, RI)], y=SY, sides=44, closed=True)
    add(g, 'sight_wzN__metal', hs([rbase], bevel=0.0013))
    add(g, 'sight_wzN__metal', hs([ring], bevel=0.0013))      # (apart: a union leaves a sliver under the opening)

    # ---------------------------------------------------------------- THE HANDGUARD (teal, wide, three big ribs, a lip)
    HG = C([(-0.0145, 0.0262), (0.0145, 0.0262), (0.0215, 0.016, 0, 's'), (0.0232, -0.006, 0, 's'), (0.0186, -0.025, 0, 's'),
            (0.0, -0.0325, 0, 's'), (-0.0186, -0.025, 0, 's'), (-0.0232, -0.006, 0, 's'), (-0.0215, 0.016, 0, 's')])
    hg = slab(HG, 'xy', -0.28, FR - 0.016)
    lip = slab(C([(-0.284, -0.02), (-0.262, -0.02), (-0.266, -0.047, 0.006), (-0.288, -0.047, 0.007)]), 'zy', -0.0168, 0.0168)
    ribs = []
    for s in (1, -1):
        for y, w in ((0.0085, 0.0215), (-0.0035, 0.0228), (-0.0155, 0.0214)):     # three proud ribs along each side
            ribs.append(slab(slot8(-0.252, -0.162, y - 0.0034, y + 0.0034, 0.003), 'zy', *sorted((s * (w - 0.004), s * (w + 0.0036)))))
    add(g, 'fore_wzB__teal', hs([hg, lip] + ribs, bevel=0.0026, cb=0))

    # ---------------------------------------------------------------- THE TRIGGER GROUP (charcoal polymer)
    HB = -0.05
    TH = [(-0.064, RB + 0.003), (0.15, RB + 0.003), (0.15, -0.026, 0.006), (0.11, HB, 0.01), (-0.064, HB, 0.006)]
    add(g, 'grip_wzB__poly', hs([slab(C(TH), 'zy', -0.0198, 0.0198)], bevel=0.0048, segs=2))
    guard = slab(C([(-0.064, HB + 0.004), (0.03, HB + 0.004), (0.036, -0.094, 0.008), (-0.04, -0.094, 0.02),
                    (-0.064, -0.067, 0.016)]), 'zy', -0.0118, 0.0118)
    ghole = slab(C([(-0.047, HB - 0.0004), (0.018, HB - 0.0004), (0.022, -0.0782, 0.005), (-0.034, -0.0782, 0.012),
                    (-0.047, -0.064, 0.01)]), 'zy', -0.03, 0.03)
    add(g, 'grip_wzB__poly', hs([guard], cuts=[ghole], bevel=0.003, segs=2))
    def gc_(y): return 0.06 + 0.364 * (-0.1 - y)
    GF = [(gc_(y) - 0.0235 + d, y) for y, d in ((-0.066, 0.001), (-0.084, -0.001), (-0.1, 0.0006), (-0.116, -0.0016), (-0.132, 0.001))]
    GR = ([(gc_(HB) - 0.024, HB), (gc_(HB) + 0.024, HB), (gc_(-0.08) + 0.0255, -0.08, 0, 's'), (gc_(-0.108) + 0.0292, -0.108, 0, 's'),
           (gc_(-0.134) + 0.0252, -0.134, 0, 's'), (gc_(-0.149) + 0.0292, -0.149, 0.004), (gc_(-0.157) + 0.027, -0.157, 0.004),
           (gc_(-0.157) - 0.0255, -0.157, 0.004), (gc_(-0.148) - 0.0275, -0.148, 0.003)]
          + [(z, y, 0, 's') for z, y in reversed(GF)])
    add(g, 'grip_wzB__poly', hs([slab(C(GR), 'zy', -0.0172, 0.0172)], bevel=0.0042, segs=2))
    add(g, 'grip_wzN__metal', hs([slab(C([(-0.017, HB), (-0.004, HB), (-0.001, -0.065, 0, 's'), (-0.006, -0.073, 0.004),
                                          (-0.015, -0.072, 0.0035), (-0.011, -0.06, 0, 's')]), 'zy', -0.0068, 0.0068)],
                                 bevel=0.0018))     # the trigger
    hub = lathe([(-0.0198 - 0.005, 0), (-0.0198 - 0.005, 0.0098), (-0.0188, 0.0098), (-0.0188, 0)], y=-0.033, z=0.08,
                axis='x', sides=16)
    lev = slab(C([(0.08, -0.0275, 0.002), (0.046, -0.0235, 0.004), (0.046, -0.0365, 0.004), (0.08, -0.0385, 0.002)]),
               'zy', -0.0258, -0.0212)
    add(g, 'grip_wzN__metal', hs([hub, lev], bevel=0.0012))       # the selector (left)

    # ---------------------------------------------------------------- THE MAGAZINE (node "mag"): curved, a touch big
    M = [(-0.076, -0.04), (-0.077, -0.09, 0, 's'), (-0.089, -0.16, 0, 's'), (-0.111, -0.212, 0, 's'), (-0.136, -0.234),
         (-0.192, -0.222), (-0.168, -0.18, 0, 's'), (-0.142, -0.12, 0, 's'), (-0.127, -0.07, 0, 's'), (-0.126, -0.04)]
    mag = slab(C(M), 'zy', -0.0158, 0.0158)
    mc = []
    for s in (1, -1):     # one broad groove following the curve, each side
        a, b = sorted((s * 0.0138, s * 0.03))
        mc.append(slab(C([(-0.099, -0.078), (-0.09, -0.078, 0.002), (-0.092, -0.12, 0, 's'), (-0.108, -0.18, 0, 's'),
                          (-0.126, -0.206, 0.002), (-0.135, -0.206), (-0.118, -0.18, 0, 's'), (-0.102, -0.12, 0, 's')]),
                       'zy', a, b))
    add(g, 'mag_wzB__poly', hs([mag], cuts=mc, bevel=0.003, segs=2, cb=0))
    add(g, 'mag_wzN__teal', hs([slab(C([(-0.132, -0.23), (-0.195, -0.217), (-0.198, -0.228, 0.003), (-0.135, -0.243, 0.003)]),
                                     'zy', -0.0182, 0.0182)], bevel=0.003))       # the floorplate
    g.origins['mag'] = (0.0, -0.05, -0.1)

    # ---------------------------------------------------------------- THE FIXED STOCK (teal) AND ITS PAD
    BZ = 0.264
    ST = [(RE + 0.008, RT - 0.004), (BZ, 0.019, 0.012), (BZ, -0.1, 0.012), (RE + 0.008, RB + 0.002)]
    stock = slab(C(ST), 'zy', -0.0225, 0.0225)
    sp = [slab(C([(RE + 0.03, 0.026), (BZ - 0.016, 0.009, 0.006), (BZ - 0.016, -0.08, 0.008), (RE + 0.03, -0.024, 0.006)], 0.005),
               'zy', *sorted((s * 0.0246, s * 0.06))) for s in (1, -1)]
    for v in stock.verts:      # (it swells a little toward the butt)
        t = min(1.0, max(0.0, (v.co.z - RE) / (BZ - RE)))
        v.co.x *= 1.0 + 0.2 * t
    add(g, 'stock_wzB__teal', hs([stock], cuts=sp, bevel=0.0105, segs=3, cb=0.0012))
    pad = slab(C([(BZ - 0.004, 0.022, 0.008), (BZ + 0.018, 0.022, 0.009), (BZ + 0.02, -0.04, 0, 's'), (BZ + 0.018, -0.104, 0.009),
                  (BZ - 0.004, -0.104, 0.008)]), 'zy', -0.0285, 0.0285)
    add(g, 'stock_wzN__rubber', hs([pad], bevel=0.004, segs=2))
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
