# THE 1911 MIX (base Pistol, key 'pistol'). Owner, 11 Dec 2026, on the base guns: "a mix of the two more realistic but
# still in the realms of rivals guns". A real 1911 read (the real build is git 958b88fc), made chunkier and simpler:
# thin parts 1.3-1.8x, the checkering, the housing grooves and small pins dropped, four broad serrations, bigger
# sights, bevels softer with crisp edges; clean colour blocks: a gunmetal slide, a dark frame, the live pistol's slate
# blue on the grip panels. A Government-size 1911 at about 1.45 x real (the live pistol's spots: muzzle -0.255, the
# 18-degree mag drop and the cocked hammer the game's GunParts already drive, Weapons.luau pistol parts):
#   - the slide (node "slide"): arched top, rear cocking serrations, ejection port (right) with the barrel hood in it,
#     barrel bushing and recoil spring plug at the nose, the front blade and the rear notch on the aim line, the
#     modern 1911's three off-white dots (slot "dot", 12 Dec round 2);
#   - the frame: dust cover, the trigger guard loop, front strap, the grooved mainspring housing, the GI grip safety's
#     tang, the slide stop and the thumb safety (left), the mag release, pins;
#   - the hammer (node "hammer"), cocked, its ring spur, on the live pivot;
#   - slate blue grip panels, smooth, each screw in a raised diamond;
#   - the magazine (node "mag") inside the grip, its base plate showing.
# Same key and spots as the live Pistol; every moving part's middle within a few mm of the live base's.
# Wrap zones: A (normal) = the slide; B (reverse) = the frame and the grip panels; N = barrel, hammer, sights, small
# parts, mag.
#   blender -b --factory-startup -P tools/roblox/gun_1911.py -- <out_dir>
import bpy, bmesh, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import slab, merge, add
from gun_solid import live_spots, rect
from gun_m4test import C, hs, slot8, pin, lathe      # (the M4's helpers; importing it sets the phone knobs)


def m1911():
    key = 'pistol'
    g = K.SolidGun('w_' + key)
    # (satin gunmetal slide, a dark frame, the live pistol's slate blue on the grips)
    g.slot('metal', '6a707b', 's'); g.rough['metal'] = 0.4; g.slot('dark', '26282d', 'p')
    g.slot('panel', '485a82', 'p'); g.slot('void', '060708', 'm')
    g.slot('dot', 'dcd8cc', 'p')                                # (the sight dots: off-white, the one accent)
    # (12 Dec 2026, the swappable sights: the front blade, the rear sight and the rear's two dots are their own pieces,
    # same colours, so the game can hide them with the mini dot on: slide_wzN__fsight, slide_wzN__rsight, slide_wzN__rdot)
    g.slot('fsight', '26282d', 'p'); g.slot('rsight', '26282d', 'p'); g.slot('rdot', 'dcd8cc', 'p')
    g.slot('plate', '6a707b', 's'); g.rough['plate'] = 0.4      # (the optic cut's cover plate: the slide's own paint)
    g.spots = live_spots(key)
    SY, BY = g.spots['sight'][1], g.spots['muzzle'][1]        # the aim line 0.0585, the bore 0.03
    SW, ST, SB = 0.0198, 0.0492, 0.0122                         # the slide's half width, top, bottom
    Z0, Z1 = -0.255, 0.056                                      # its nose and tail
    FW = 0.0178                                                 # the frame's half width
    RAKE = 0.32                                                 # the grip's lean (18 degrees)

    def front(y): return -0.036 + (-0.012 - y) * RAKE           # the front strap's line
    def back(y): return 0.046 + (-0.004 - y) * RAKE             # the back strap's line

    # ---------------------------------------------------------------- THE SLIDE (node "slide", zone A)
    XS = C([(-SW, SB), (SW, SB), (SW, ST - 0.012), (SW - 0.0038, ST - 0.003, 0, 's'), (0.0, ST, 0, 's'),
            (-SW + 0.0038, ST - 0.003, 0, 's'), (-SW, ST - 0.012)])
    sl = slab(XS, 'xy', Z0 + 0.002, Z1)
    cuts = []
    for s in (1, -1):    # the rear cocking serrations, both sides: four broad ones
        a, b = sorted((s * (SW - 0.0048), s * 0.04))
        for k in range(4):
            z = 0.0065 + 0.0116 * k
            cuts.append(slab(C(rect(z, z + 0.0056, SB + 0.0045, ST - 0.0085)), 'zy', a, b))
    cuts.append(slab(C(rect(-0.096, -0.028, 0.022, ST + 0.01, 0.002)), 'zy', 0.0045, 0.04))     # the ejection port
    # (12 Dec 2026, the swappable sights: an optic cut between the port and the rear sight, the full width (the slide's
    # shoulders milled off, its floor 7.6 mm under the crown) where the mini dot's base sits with its sides flush with
    # the slide's, and a cover plate filling it in the slide's own shape (slide_wzA__plate: hidden with the dot on))
    PZ0, PZ1, PF = -0.025, 0.023, 0.0415
    cuts.append(slab(C(rect(PZ0, PZ1, PF, ST + 0.01)), 'zy', -0.04, 0.04))
    bore = lathe([(Z0 - 0.01, 0), (Z0 - 0.01, 0.0142), (Z0 + 0.01, 0.0142), (Z0 + 0.01, 0)], y=BY, sides=24)
    add(g, 'slide_wzA__metal', hs([sl], cuts=cuts + [bore], bevel=0.0036, segs=2, cb=0))
    plate = slab(XS, 'xy', PZ0 + 0.0003, PZ1 - 0.0003)     # (its foot 0.5 mm into the floor: no faces back to back)
    add(g, 'slide_wzA__plate', hs([plate], cuts=[slab(C(rect(PZ0 - 0.01, PZ1 + 0.01, SB - 0.01, PF - 0.0005)), 'zy', -0.04, 0.04)],
                                  bevel=0.0008, segs=1, cb=0))
    # the barrel bushing and the recoil spring plug in its nose; the sights
    # (the round bushing stands just proud of the slide's flat face)
    add(g, 'slide_wzN__dark', lathe([(Z0 - 0.0045, 0.0104), (Z0 - 0.0045, 0.0128), (Z0 - 0.0035, 0.0138), (Z0 + 0.008, 0.0138),
                                     (Z0 + 0.008, 0.0104)],
                                     y=BY, sides=28, closed=True))
    add(g, 'slide_wzN__dark', lathe([(Z0 - 0.0016, 0), (Z0 - 0.0016, 0.0046), (Z0 - 0.0006, 0.0054), (Z0 + 0.004, 0.0054),
                                     (Z0 + 0.004, 0)], y=SB + 0.0058, sides=24))      # the recoil spring plug
    add(g, 'slide_wzN__fsight', hs([slab(C([(-0.246, ST - 0.002), (-0.224, ST - 0.002), (-0.224, SY, 0.0016),
                                           (-0.242, SY, 0.0024)]), 'zy', -0.0042, 0.0042)], bevel=0.0012))     # the blade
    # (12 Dec 2026, see-through aiming: the rear's ears top out AT the aim line, the notch 0.3 of the block wide, so the
    # blade's tip shows level with the ears with light either side. Round 2, the modern 1911's 3-dot sights: a dot on
    # the blade's rear face (now upright) 0.6 of its width, two on the rear's face beside the notch, sized and set so
    # the three read level and alike from the eye (the blade is 2.9 x as far: its dot 5.5 mm under the tip, the rear's
    # 1.9 mm under the line); the notch 4 mm deep and the rear's top edge crisper, so the rear dots sit on its flat)
    rs = slab(C([(0.026, ST - 0.002), (0.052, ST - 0.002), (0.052, SY, 0.001), (0.032, SY, 0.0025)]), 'zy',
              -0.0148, 0.0148)
    notch = slab(C(rect(0.02, 0.06, SY - 0.004, SY + 0.02)), 'zy', -0.0045, 0.0045)
    add(g, 'slide_wzN__rsight', hs([rs], cuts=[notch], bevel=0.0012, cb=0))
    for x, y, r, z in ((0.0, SY - 0.0055, 0.0025, -0.224), (-0.0086, SY - 0.0019, 0.00105, 0.052), (0.0086, SY - 0.0019, 0.00105, 0.052)):
        add(g, 'slide_wzN__dot' if z < 0 else 'slide_wzN__rdot',
            lathe([(z - 0.0015, 0), (z - 0.0015, r), (z + 0.0005, r), (z + 0.0005, 0)], y=y, x=x, sides=24))

    # ---------------------------------------------------------------- THE BARREL (its hood in the port, the muzzle)
    add(g, 'barrel_wzN__dark', lathe([(Z0 - 0.001, 0), (Z0 - 0.001, 0.0106), (-0.1, 0.0106), (-0.1, 0)], y=BY, sides=20))
    add(g, 'barrel_wzN__dark', hs([slab(C(rect(-0.1, -0.024, BY - 0.009, ST - 0.004, 0.004)), 'zy', -0.0118, 0.0118)],
                                  bevel=0.0018))
    add(g, 'barrel_wzN__void', lathe([(Z0 - 0.0012, 0), (Z0 - 0.0012, 0.0068), (Z0 + 0.004, 0.0068), (Z0 + 0.004, 0)],
                                     y=BY, sides=16))

    # ---------------------------------------------------------------- THE FRAME (dust cover, grip, straps)
    # (the A1's arched mainspring housing bows the back strap out low down)
    # (its rear ears carry the hammer pin either side of the hammer and the grip safety)
    F = C([(-0.222, SB + 0.003), (0.063, SB + 0.003, 0.004), (0.06, -0.006, 0.003), (back(-0.06) + 0.0008, -0.06, 0, 's'),
           (back(-0.108) + 0.0075, -0.108, 0, 's'), (back(-0.142), -0.142, 0.004),
           (back(-0.142) - 0.004, -0.148, 0.003), (front(-0.148) + 0.004, -0.148, 0.003), (front(-0.142), -0.142, 0.004),
           (front(-0.012), -0.012), (-0.121, -0.012), (-0.121, -0.0046), (-0.222, -0.0046, 0.004)])     # (the dust cover)
    frame = slab(F, 'zy', -FW, FW)
    add(g, 'body_wzB__dark', hs([frame], bevel=0.0034, segs=2))
    # (a rounded front, a straight bottom)
    guard = slab(C([(-0.124, 0.0), (front(-0.03) + 0.004, -0.006), (front(-0.05) + 0.002, -0.05, 0.005),
                    (-0.124, -0.05, 0.019)]), 'zy', -0.0105, 0.0105)
    ghole = slab(C([(-0.1135, -0.0125), (front(-0.012) - 0.0055, -0.0125), (front(-0.0385) - 0.0055, -0.0385, 0.003),
                    (-0.1135, -0.0385, 0.011)]), 'zy', -0.02, 0.02)
    add(g, 'body_wzB__dark', hs([guard], cuts=[ghole], bevel=0.0028))
    # the trigger: a straight shoe on its bow
    add(g, 'body_wzN__metal', hs([slab(C([(-0.071, -0.0125), (-0.055, -0.0125), (-0.055, -0.0362, 0.003), (-0.071, -0.0362, 0.004)]),
                                       'zy', -0.0088, 0.0088)], bevel=0.0024))     # (the wide flat shoe, back in the guard)
    # the grip safety: its tang over the web of the hand, its palm leg down the back strap
    # (the A1's: a short narrow tang just under the hammer's spur)
    gs = slab(C([(0.042, SB + 0.003), (0.062, SB + 0.003), (0.079, 0.0105, 0.004), (0.0795, 0.0045, 0.003),
                 (0.069, 0.001, 0.004), (back(-0.056) + 0.003, -0.056, 0.004), (back(-0.056) - 0.006, -0.054),
                 (0.046, -0.006)]), 'zy', -0.0142, 0.0142)
    add(g, 'body_wzB__dark', hs([gs], bevel=0.0036))
    # the slide stop (left): its pin above the guard's front, the lever back along the frame, the raised thumb pad
    add(g, 'body_wzN__metal', hs([slab(C([(-0.111, 0.0065, 0.007), (-0.101, -0.006, 0.005), (-0.07, 0.003), (-0.056, 0.004, 0.003),
                                          (-0.05, 0.016, 0.004), (-0.058, 0.021, 0.004), (-0.072, 0.0175), (-0.1, 0.019, 0.006)]),
                                       'zy', -FW - 0.0052, -FW + 0.001)], bevel=0.0022))
    add(g, 'body_wzN__metal', hs([slab(C([(-0.072, 0.005, 0.004), (-0.05, 0.005, 0.004), (-0.045, 0.018, 0.004),
                                          (-0.057, 0.025, 0.004), (-0.072, 0.019, 0.004)]), 'zy', -FW - 0.0088, -FW)],
                                 bevel=0.0024))
    pin(g, 'body_wzN__metal', -0.103, 0.0065, 0.0066, FW + 0.0024, FW + 0.0078, sides=28)
    # the thumb safety (left): its pivot and the shelf forward
    add(g, 'body_wzN__metal', hs([slab(C([(0.046, -0.009, 0.005), (0.048, 0.005, 0.004), (0.008, 0.0075, 0.003),
                                          (0.006, -0.001, 0.003), (0.03, -0.007)]), 'zy', -FW - 0.0066, -FW + 0.001)],
                                 bevel=0.0022))
    add(g, 'body_wzN__metal', hs([slab(C([(-0.002, -0.005, 0.004), (0.023, -0.005, 0.004), (0.023, 0.0125, 0.004),
                                          (-0.002, 0.0125, 0.004)]), 'zy', -FW - 0.0115, -FW - 0.004)], bevel=0.0024))   # the shelf
    # the mag release (left), the hammer and sear pins, the mainspring housing pin
    # (the mag release: a round checkered button behind the guard, standing proud)
    add(g, 'body_wzN__metal', lathe([(-FW + 0.001, 0), (-FW + 0.001, 0.0084), (-FW - 0.0058, 0.0084), (-FW - 0.0068, 0.007),
                                     (-FW - 0.0068, 0)], y=-0.022, z=front(-0.022) + 0.011, axis='x', sides=28))

    # ---------------------------------------------------------------- THE HAMMER (node "hammer"), cocked, ring spur
    HZ, HYc = 0.0545, 0.0048
    # (cocked: the A1's wide spur laid back over the grip safety's tang, grooved across its top)
    HK, HKY = 1.28, 1.72                                        # (the spur bigger about its pivot, taller: it clears the slide)
    def hp(z, y, *r): return (HZ + (z - HZ) * HK, HYc + (y - HYc) * HKY) + r
    hb = slab(C([hp(HZ - 0.006, HYc - 0.006, 0.005), hp(HZ + 0.007, HYc - 0.004, 0.005), hp(0.068, SB + 0.004), hp(0.084, 0.022, 0.004),
                 hp(0.083, 0.03, 0.004), hp(0.066, 0.031, 0.005), hp(0.057, 0.024)]), 'zy', -0.0088, 0.0088)
    hg = [slab(C(rect(z, z + 0.003, hp(0, 0.0285)[1], 0.05)), 'zy', -0.012, 0.012) for z in (hp(0.0685, 0)[0], hp(0.0755, 0)[0])]
    add(g, 'hammer_wzN__dark', hs([hb], cuts=hg, bevel=0.002, cb=0))
    g.origins['hammer'] = (0.0, HYc, HZ)

    # ---------------------------------------------------------------- THE GRIP PANELS (slate blue, smooth, raised diamonds)
    PN = C([(front(-0.022) + 0.008, -0.022, 0.005), (back(-0.018) - 0.01, -0.018, 0.005), (back(-0.132) - 0.01, -0.132, 0.007),
            (front(-0.138) + 0.006, -0.138, 0.007)])
    pc = [(front(-0.022) + 0.008, -0.022), (back(-0.018) - 0.01, -0.018), (back(-0.132) - 0.01, -0.132),
          (front(-0.138) + 0.006, -0.138)]

    def clip(poly, m):      # a polygon cut to the panel's outline, inset by m (Sutherland-Hodgman)
        for (z0, y0), (z1, y1) in zip(pc, pc[1:] + pc[:1]):
            ez, ey = z1 - z0, y1 - y0; L = math.hypot(ez, ey)
            d = lambda p: -(ez * (p[1] - y0) - ey * (p[0] - z0)) / L - m
            out = []
            for p, q in zip(poly, poly[1:] + poly[:1]):
                dp, dq = d(p), d(q)
                if dp >= 0: out.append(p)
                if (dp >= 0) != (dq >= 0):
                    t = dp / (dp - dq); out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
            poly = out
        return poly
    screws = [(y, (front(y) + back(y)) / 2 + 0.004) for y in (-0.036, -0.113)]
    MRY, MRZ = -0.022, front(-0.022) + 0.011                    # the mag release (left): the panel is cut round it
    DHZ, DHY = 0.0138, 0.0178                                   # the raised diamonds' half diagonals
    for s in (1, -1):
        a, b = sorted((s * (FW - 0.001), s * (FW + 0.0068)))
        rel = [lathe([(-0.05, 0), (-0.05, 0.0118), (0.05, 0.0118), (0.05, 0)], x=0.0, y=MRY, z=MRZ, axis='x', sides=16)] \
            if s < 0 else []
        add(g, 'grip_wzB__panel', hs([slab(PN, 'zy', a, b)], cuts=rel, bevel=0.0036, segs=2, cb=0))
        da, db = sorted((s * (FW + 0.006), s * (FW + 0.0094)))
        dia = [slab(C(clip([(sz, sy + DHY), (sz + DHZ, sy), (sz, sy - DHY), (sz - DHZ, sy)], 0.0036)), 'zy', da, db)
               for sy, sz in screws]
        add(g, 'grip_wzB__panel', hs(dia, bevel=0.0016))
        for y, zc in screws:    # the two screws, each in its diamond
            add(g, 'grip_wzN__metal', lathe([(s * (FW + 0.009), 0), (s * (FW + 0.009), 0.0058), (s * (FW + 0.0112), 0.0048),
                                             (s * (FW + 0.0124), 0.0026), (s * (FW + 0.0128), 0)], y=y, z=zc, axis='x', sides=24))

    # ---------------------------------------------------------------- THE MAGAZINE (node "mag"): in the grip
    def mz(y, f): return front(y) + 0.008 + f * (back(y) - front(y) - 0.022)
    mag = slab(C([(mz(-0.004, 0), -0.004), (mz(-0.004, 1), -0.004), (mz(-0.147, 1), -0.147), (mz(-0.147, 0), -0.147)]),
               'zy', -0.0118, 0.0118)
    plate = slab(C([(front(-0.147) + 0.003, -0.1462), (back(-0.147) - 0.005, -0.1462), (back(-0.147) - 0.005, -0.1648, 0.005),
                    (front(-0.147) + 0.005, -0.1648, 0.005)]), 'zy', -0.0152, 0.0152)
    add(g, 'mag_wzN__dark', hs([mag], bevel=0.0))
    add(g, 'mag_wzN__dark', hs([plate], bevel=0.0026))
    g.origins['mag'] = (0.0, -0.13, 0.0115)
    return g


BUILD = {'1911': m1911}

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
