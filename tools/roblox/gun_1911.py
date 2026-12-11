# THE 1911 (base Pistol, key 'pistol'): main, 11 Dec 2026: the base guns as ACTUAL guns, one at a time, same recipe
# as the M4. A Government-size 1911 at about 1.45 x real (the live pistol's spots: muzzle -0.255, the 18-degree mag
# drop and the cocked hammer the game's GunParts already drive, Weapons.luau pistol parts):
#   - the slide (node "slide"): arched top, rear cocking serrations, ejection port (right) with the barrel hood in it,
#     barrel bushing and recoil spring plug at the nose, the front blade and the rear notch on the aim line;
#   - the frame: dust cover, the trigger guard loop, front strap, the grooved mainspring housing, the GI grip safety's
#     tang, the slide stop and the thumb safety (left), the mag release, pins;
#   - the hammer (node "hammer"), cocked, its ring spur, on the live pivot;
#   - walnut grip panels, checkered, two screws each;
#   - the magazine (node "mag") inside the grip, its base plate showing.
# Same key and spots as the live Pistol; every moving part's middle within a few mm of the live base's.
# Wrap zones: A (normal) = the slide; B (reverse) = the frame and the grip panels; N = barrel, hammer, sights, small
# parts, mag. The walnut wants paint kind 'r' at upload.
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
    g.slot('metal', '3d4148', 'm'); g.slot('frame', '2a2c31', 'm')
    g.slot('wood', '4f3426', 'r'); g.rough['wood'] = 0.6
    g.slot('steel', '8a9098', 's'); g.slot('void', '060708', 'm')
    g.spots = live_spots(key)
    SY, BY = g.spots['sight'][1], g.spots['muzzle'][1]        # the aim line 0.0585, the bore 0.03
    SW, ST, SB = 0.0168, 0.0492, 0.0122                         # the slide's half width, top, bottom (16% of the height)
    Z0, Z1 = -0.255, 0.056                                      # its nose and tail
    FW = 0.0155                                                 # the frame's half width
    RAKE = 0.32                                                 # the grip's lean (18 degrees)

    def front(y): return -0.036 + (-0.012 - y) * RAKE           # the front strap's line
    def back(y): return 0.046 + (-0.004 - y) * RAKE             # the back strap's line

    # ---------------------------------------------------------------- THE SLIDE (node "slide", zone A)
    XS = C([(-SW, SB), (SW, SB), (SW, ST - 0.0105), (SW - 0.0028, ST - 0.0026, 0, 's'), (0.0, ST, 0, 's'),
            (-SW + 0.0028, ST - 0.0026, 0, 's'), (-SW, ST - 0.0105)])
    sl = slab(XS, 'xy', Z0 + 0.002, Z1)
    cuts = []
    for s in (1, -1):    # the rear cocking serrations, both sides
        a, b = sorted((s * (SW - 0.0024), s * 0.04))
        for k in range(8):
            z = 0.005 + 0.006 * k
            cuts.append(slab(C(rect(z, z + 0.003, SB + 0.004, ST - 0.0075)), 'zy', a, b))
    cuts.append(slab(C(rect(-0.094, -0.03, 0.024, ST + 0.01, 0.002)), 'zy', 0.007, 0.04))       # the ejection port
    bore = lathe([(Z0 - 0.01, 0), (Z0 - 0.01, 0.0128), (Z0 + 0.01, 0.0128), (Z0 + 0.01, 0)], y=BY, sides=32)
    add(g, 'slide_wzA__metal', hs([sl], cuts=cuts + [bore], bevel=0.0022, cb=0))
    # the barrel bushing and the recoil spring plug in its nose; the sights
    # (the round bushing stands just proud of the slide's flat face)
    add(g, 'slide_wzN__steel', lathe([(Z0 - 0.0016, 0.0094), (Z0 - 0.0016, 0.0126), (Z0 + 0.008, 0.0126), (Z0 + 0.008, 0.0094)],
                                     y=BY, sides=32, closed=True))
    add(g, 'slide_wzN__metal', lathe([(Z0 - 0.0015, 0), (Z0 - 0.0015, 0.0058), (Z0 + 0.004, 0.0058), (Z0 + 0.004, 0)],
                                     y=0.0145, sides=20))
    add(g, 'slide_wzN__metal', hs([slab(C([(-0.244, ST - 0.002), (-0.226, ST - 0.002), (-0.229, SY, 0.0012),
                                           (-0.241, SY, 0.0015)]), 'zy', -0.0024, 0.0024)], bevel=0.0006))     # the blade
    rs = slab(C([(0.028, ST - 0.002), (0.05, ST - 0.002), (0.05, SY + 0.0055, 0.0015), (0.033, SY + 0.0055, 0.002)]), 'zy',
              -0.0118, 0.0118)
    notch = slab(C(rect(0.02, 0.06, SY, SY + 0.02)), 'zy', -0.0027, 0.0027)
    add(g, 'slide_wzN__metal', hs([rs], cuts=[notch], bevel=0.0012, cb=0))

    # ---------------------------------------------------------------- THE BARREL (its hood in the port, the muzzle)
    add(g, 'barrel_wzN__steel', lathe([(Z0 - 0.001, 0), (Z0 - 0.001, 0.0092), (-0.1, 0.0092), (-0.1, 0)], y=BY, sides=32))
    add(g, 'barrel_wzN__steel', hs([slab(C(rect(-0.1, -0.024, BY - 0.008, ST - 0.004, 0.003)), 'zy', -0.0098, 0.0098)],
                                   bevel=0.0012))
    add(g, 'barrel_wzN__void', lathe([(Z0 - 0.0012, 0), (Z0 - 0.0012, 0.0058), (Z0 + 0.004, 0.0058), (Z0 + 0.004, 0)],
                                     y=BY, sides=20))

    # ---------------------------------------------------------------- THE FRAME (dust cover, grip, straps)
    # (the A1's arched mainspring housing bows the back strap out low down)
    # (its rear ears carry the hammer pin either side of the hammer and the grip safety)
    F = C([(-0.222, SB + 0.003), (0.063, SB + 0.003, 0.004), (0.06, -0.006, 0.003), (back(-0.06) + 0.0008, -0.06, 0, 's'),
           (back(-0.108) + 0.0075, -0.108, 0, 's'), (back(-0.142), -0.142, 0.004),
           (back(-0.142) - 0.004, -0.148, 0.003), (front(-0.148) + 0.004, -0.148, 0.003), (front(-0.142), -0.142, 0.004),
           (front(-0.012), -0.012), (-0.121, -0.012), (-0.121, 0.0), (-0.222, 0.0, 0.003)])     # (the slim dust cover)
    frame = slab(F, 'zy', -FW, FW)
    fcuts = []
    for k in range(6):     # the mainspring housing's grooves, across the back strap
        y = -0.07 - 0.012 * k
        fcuts.append(slab(C(rect(back(y) - 0.003, back(y) + 0.01, y - 0.0013, y + 0.0013)), 'zy', -0.011, 0.011))
    add(g, 'body_wzB__frame', hs([frame], cuts=fcuts, bevel=0.0022, cb=0))
    # (a rounded front, a straight bottom)
    guard = slab(C([(-0.121, 0.0), (front(-0.03) + 0.004, -0.006), (front(-0.047) + 0.002, -0.047, 0.004),
                    (-0.121, -0.047, 0.017)]), 'zy', -0.0075, 0.0075)
    ghole = slab(C([(-0.1145, -0.0125), (front(-0.012) - 0.004, -0.0125), (front(-0.0395) - 0.004, -0.0395, 0.003),
                    (-0.1145, -0.0395, 0.0115)]), 'zy', -0.02, 0.02)
    add(g, 'body_wzB__frame', hs([guard], cuts=[ghole], bevel=0.0018))
    # the trigger: a straight shoe on its bow
    add(g, 'body_wzN__metal', hs([slab(C([(-0.068, -0.0125), (-0.057, -0.0125), (-0.057, -0.0355, 0.002), (-0.068, -0.0355, 0.002)]),
                                       'zy', -0.0052, 0.0052)], bevel=0.0012))     # (the flat shoe, back in the guard)
    # the grip safety: its tang over the web of the hand, its palm leg down the back strap
    # (the A1's: a short narrow tang just under the hammer's spur)
    gs = slab(C([(0.042, SB + 0.003), (0.062, SB + 0.003), (0.079, 0.0105, 0.004), (0.0795, 0.0045, 0.003),
                 (0.069, 0.001, 0.004), (back(-0.056) + 0.003, -0.056, 0.004), (back(-0.056) - 0.006, -0.054),
                 (0.046, -0.006)]), 'zy', -0.0098, 0.0098)
    add(g, 'body_wzB__frame', hs([gs], bevel=0.002))
    # the slide stop (left): its pin above the guard's front, the lever back along the frame, the raised thumb pad
    add(g, 'body_wzN__metal', hs([slab(C([(-0.109, 0.006, 0.005), (-0.101, -0.002, 0.004), (-0.07, 0.007), (-0.056, 0.008, 0.002),
                                          (-0.05, 0.016, 0.003), (-0.058, 0.019, 0.003), (-0.072, 0.014), (-0.1, 0.0145, 0.004)]),
                                       'zy', -FW - 0.0026, -FW + 0.001)], bevel=0.001))
    add(g, 'body_wzN__metal', hs([slab(C([(-0.066, 0.009, 0.002), (-0.053, 0.009, 0.002), (-0.05, 0.016, 0.002),
                                          (-0.058, 0.019, 0.002), (-0.066, 0.015, 0.002)]), 'zy', -FW - 0.0048, -FW)],
                                 bevel=0.0012))
    pin(g, 'body_wzN__steel', -0.103, 0.0065, 0.0042, FW + 0.0026, FW + 0.0042, sides=20)
    # the thumb safety (left): its pivot and the shelf forward
    add(g, 'body_wzN__metal', hs([slab(C([(0.044, -0.008, 0.004), (0.046, 0.004, 0.003), (0.008, 0.006, 0.002),
                                          (0.006, 0.0, 0.002), (0.03, -0.006)]), 'zy', -FW - 0.0042, -FW + 0.001)],
                                 bevel=0.0012))
    # the mag release (left), the hammer and sear pins, the mainspring housing pin
    # (the mag release: a round checkered button behind the guard, standing proud)
    add(g, 'body_wzN__steel', lathe([(-FW + 0.001, 0), (-FW + 0.001, 0.0072), (-FW - 0.004, 0.0072), (-FW - 0.0048, 0.006),
                                     (-FW - 0.0048, 0)], y=-0.022, z=front(-0.022) + 0.011, axis='x', sides=28))
    add(g, 'body_wzN__metal', lathe([(-FW + 0.001, 0), (-FW + 0.001, 0.0094), (-FW - 0.0012, 0.0094), (-FW - 0.0012, 0)],
                                    y=-0.022, z=front(-0.022) + 0.011, axis='x', sides=28))
    for z, y in ((0.0545, 0.0048), (0.036, -0.008), (back(-0.13) - 0.008, -0.13)):
        pin(g, 'body_wzN__steel', z, y, 0.0028, FW, FW + 0.0012, sides=16)

    # ---------------------------------------------------------------- THE HAMMER (node "hammer"), cocked, ring spur
    HZ, HYc = 0.0545, 0.0048
    # (cocked: the A1's wide spur laid back over the grip safety's tang, grooved across its top)
    hb = slab(C([(HZ - 0.006, HYc - 0.006, 0.004), (HZ + 0.007, HYc - 0.004, 0.004), (0.068, SB + 0.004), (0.084, 0.022, 0.003),
                 (0.083, 0.03, 0.003), (0.066, 0.031, 0.004), (0.057, 0.024)]), 'zy', -0.0058, 0.0058)
    hg = [slab(C(rect(z, z + 0.0016, 0.0285, 0.04)), 'zy', -0.01, 0.01) for z in (0.0665, 0.0705, 0.0745, 0.0785)]
    add(g, 'hammer_wzN__metal', hs([hb], cuts=hg, bevel=0.0014, cb=0))
    g.origins['hammer'] = (0.0, HYc, HZ)

    # ---------------------------------------------------------------- THE GRIP PANELS (walnut, checkered, screws)
    PN = C([(front(-0.022) + 0.008, -0.022, 0.004), (back(-0.018) - 0.01, -0.018, 0.004), (back(-0.132) - 0.01, -0.132, 0.006),
            (front(-0.138) + 0.006, -0.138, 0.006)])
    # (the checkering: a lattice of small raised diamonds on the panel, cheap islands rather than cut grooves; none
    #  inside the smooth diamond round each screw, the A1's double-diamond look)
    pc = [(front(-0.022) + 0.008, -0.022), (back(-0.018) - 0.01, -0.018), (back(-0.132) - 0.01, -0.132),
          (front(-0.138) + 0.006, -0.138)]

    def inside(z, y, m):
        for (z0, y0), (z1, y1) in zip(pc, pc[1:] + pc[:1]):
            ez, ey = z1 - z0, y1 - y0
            if (ez * (y - y0) - ey * (z - z0)) / math.hypot(ez, ey) > -m:      # (the outline runs clockwise in z,y)
                return False
        return True
    screws = [(y, (front(y) + back(y)) / 2 + 0.004) for y in (-0.032, -0.118)]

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
    MRY, MRZ = -0.022, front(-0.022) + 0.011                    # the mag release (left): the panel is cut round it
    DZ, DY, GAP = 0.0104, 0.0144, 0.0008
    DHZ, DHY = 0.0136, 0.019                                    # the smooth diamonds' half diagonals
    cells = []
    for j in range(-12, 13):
        for i in range(-8, 9):
            zc, yc = 0.026 + i * DZ + (j % 2) * DZ / 2, -0.078 + j * DY / 2
            for f in (1.0, 0.62):          # (a smaller diamond where a full one would run off the panel's edge)
                hz, hy = (DZ / 2 - GAP) * f, (DY / 2 - GAP * 1.4) * f
                if all(inside(zc + dz_, yc + dy_, 0.0024) for dz_, dy_ in ((hz, 0), (-hz, 0), (0, hy), (0, -hy))):
                    break
            else:
                continue
            if any(abs(zc - sz) / (DHZ + hz + GAP) + abs(yc - sy) / (DHY + hy + GAP * 1.4) < 1.0 for sy, sz in screws):
                continue
            cells.append((zc, yc, hz, hy))
    for s in (1, -1):
        a, b = sorted((s * (FW - 0.001), s * (FW + 0.0058)))
        rel = [lathe([(-0.05, 0), (-0.05, 0.0104), (0.05, 0.0104), (0.05, 0)], x=0.0, y=MRY, z=MRZ, axis='x', sides=28)] \
            if s < 0 else []
        add(g, 'grip_wzB__wood', hs([slab(PN, 'zy', a, b)], cuts=rel, bevel=0.0024, cb=0))
        keep = [c for c in cells if s > 0 or math.hypot(c[0] - MRZ, c[1] - MRY) > 0.0104 + 0.0072]
        sa, sb = sorted((s * (FW + 0.0052), s * (FW + 0.0068)))
        studs = [slab(C([(zc, yc + hy), (zc + hz, yc), (zc, yc - hy), (zc - hz, yc)]), 'zy', sa, sb) for zc, yc, hz, hy in keep]
        studs += [slab(C(clip([(sz, sy + DHY), (sz + DHZ, sy), (sz, sy - DHY), (sz - DHZ, sy)], 0.0024)), 'zy', sa, sb)
                  for sy, sz in screws]
        add(g, 'grip_wzB__wood', merge(studs, bevel=0.0))
        for y, zc in screws:    # the two screws, each in its smooth diamond
            add(g, 'grip_wzN__steel', lathe([(s * (FW + 0.006), 0), (s * (FW + 0.006), 0.0042), (s * (FW + 0.0086), 0.0036),
                                             (s * (FW + 0.0086), 0)], y=y, z=zc, axis='x', sides=20))

    # ---------------------------------------------------------------- THE MAGAZINE (node "mag"): in the grip
    def mz(y, f): return front(y) + 0.008 + f * (back(y) - front(y) - 0.022)
    mag = slab(C([(mz(-0.004, 0), -0.004), (mz(-0.004, 1), -0.004), (mz(-0.147, 1), -0.147), (mz(-0.147, 0), -0.147)]),
               'zy', -0.0105, 0.0105)
    plate = slab(C([(front(-0.147) + 0.004, -0.1465), (back(-0.147) - 0.006, -0.1465), (back(-0.147) - 0.006, -0.1575, 0.003),
                    (front(-0.147) + 0.006, -0.1575, 0.003)]), 'zy', -0.0128, 0.0128)
    add(g, 'mag_wzN__metal', hs([mag], bevel=0.0))
    add(g, 'mag_wzN__metal', hs([plate], bevel=0.0018))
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
