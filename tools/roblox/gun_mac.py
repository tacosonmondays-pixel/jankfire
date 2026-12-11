# LEFTY & RIGHTY MIX (key 'akimbo'). Owner, 11 Dec 2026: "Do the joke guns in the mix look too" (main: the base
# guns' recipe). ONE compact machine pistol of the MAC-10 / M11 family; the game puts it in both hands and mirrors the
# left one. The gag: a key tag on a split ring under the front, one shown per hand (no text anywhere):
#   - the upper (node body): a long low stamped sage box, 60% of the height, about a quarter of it behind the grip
#     (where the stock lives); one open pressed crease the full length of each side (a closed frame read as an empty
#     plaque), the cocking slot along the top, the ejection port on the right with the parkerised bolt and its
#     extractor notch, a crowned dark end cap with a rectangular latch; the front post and rear peep between ears;
#   - the lower (node lower): a shallow charcoal channel lapping 2 mm over the upper's foot, a pressed plate round the
#     trigger group (square at the back) with the pin heads and the selector; the collapsed wire stock: a thin butt
#     plate tucked against its back, the two rods in their holes;
#   - the barrel: a short finely threaded parkerised stub through a notched nut, a knurled thread protector, the bore;
#   - the cocking knob (node cocker, the live pivot): domed, knurled, with its sighting groove, on a stem in the slot;
#   - the grip (node grip) with a slim rubber sleeve (two broad finger grooves), the mag release paddle at the heel;
#     the magazine (node mag, the live pivot): the steel body in the well, the sage floor plate; a broad stamped guard
#     strap from the front third, a thick round-tipped trigger;
#   - the strap lug (node loop): a stamped D-tab, a split ring through it; on the ring the two tags (nodes tagL / tagR,
#     the live pivot), 3 mm thick, faces turned 30 deg about the hang line toward the camera so they show in first
#     person (tagL the other way: the left gun is moved across the screen, not mirrored; the game shows tagL only on
#     the left gun and tagR on every other): tagL a pale disc in a black rubber silencer, tagR a brass rounded-square fob with a raised border.
#     (they are a different thickness: in renders with both, coplanar faces came out black)
# Colours: sage and charcoal, rubber, parkerised grey (threads, rods, bolt, latch), silver only on the knob and the
# ring, the tags pale and brass. Same key and spots as the live Lefty & Righty.
#   blender -b --factory-startup -P tools/roblox/gun_mac.py -- <out_dir>
import bpy, bmesh, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import slab, merge, add, circle
from gun_solid import live_spots, rect
from gun_m4test import C, hs, lathe      # (the M4's helpers; importing it sets the phone knobs)

BY = 0.03                                # the bore's height (the live muzzle's)
GZ, GY, GR = 0.036, -0.07, -0.1          # the live grip's centre and rake
TZ = -0.112                              # the tags' hang line (the live link)


def vlathe(prof, x0=0.0, z0=0.0, sides=48, closed=False):
    """a solid of revolution about the vertical line through (x0, z0): prof [(height y, radius)]"""
    bm = lathe(list(prof), sides=sides, closed=closed)
    for v in bm.verts:
        ox, oy, oz = v.co
        v.co = (ox + x0, -(oz + z0), -oy)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def knurl(cx, cy, r0, r1, n=14, w=0.0024):
    """ribs standing out radially round a circle in a (u, v) plane"""
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n
        nx, ny, tx, ty = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
        out.append(C([(cx + nx * r0 - tx * w / 2, cy + ny * r0 - ty * w / 2), (cx + nx * r1 - tx * w / 2, cy + ny * r1 - ty * w / 2),
                      (cx + nx * r1 + tx * w / 2, cy + ny * r1 + ty * w / 2), (cx + nx * r0 + tx * w / 2, cy + ny * r0 + ty * w / 2)]))
    return out


def rk(u, v, cz=GZ, cy=GY):
    """the grip's own frame (u back, v up its axis) to the side view (z, y)"""
    s, c = math.sin(GR), math.cos(GR)
    return (cz + u * c + v * s, cy + v * c - u * s)


def rkp(pts, cz=GZ, cy=GY):
    return [rk(p[0], p[1], cz, cy) + tuple(p[2:]) for p in pts]


def rr(u0, u1, v0, v1, r, n=8):
    """a rounded rectangle with true round corners (n segments each), counter-clockwise"""
    pts = []
    for cu, cv, a0 in ((u1 - r, v0 + r, -90), (u1 - r, v1 - r, 0), (u0 + r, v1 - r, 90), (u0 + r, v0 + r, 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cu + r * math.cos(a), cv + r * math.sin(a)))
    return pts


def ring(cx, cy, cz, R, r, axis='z', n=20, m=8):
    """a torus: axis 'z' lies in the xy plane, 'x' in the zy plane"""
    bm = bmesh.new()
    rings = []
    for i in range(n):
        a = 2 * math.pi * i / n
        row = []
        for j in range(m):
            b = 2 * math.pi * j / m
            rr = R + r * math.cos(b)
            if axis == 'z':
                p = (cx + rr * math.cos(a), cy + rr * math.sin(a), cz + r * math.sin(b))
            else:
                p = (cx + r * math.sin(b), cy + rr * math.sin(a), cz + rr * math.cos(a))
            row.append(bm.verts.new((p[0], -p[2], p[1])))
        rings.append(row)
    for i in range(n):
        for j in range(m):
            a, b = rings[i], rings[(i + 1) % n]
            bm.faces.new((a[j], b[j], b[(j + 1) % m], a[(j + 1) % m]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K._shade(bm)
    return bm


def mac():
    key = 'akimbo'
    g = K.SolidGun('w_' + key)
    g.slot('paint', '5c8a7c', 'p'); g.rough['paint'] = 0.6           # (the sage upper and the mag's floor plate)
    g.slot('dark', '33363c', 'p'); g.rough['dark'] = 0.58            # (the lower, grip frame, guard, sights, nut, stock)
    g.slot('rubber', '1d1f22', 'r')
    g.slot('park', '62676e', 'm'); g.rough['park'] = 0.56            # (parkerised grey: the threads, the stock rods, latch)
    g.slot('steel', 'a3a8b0', 'm'); g.rough['steel'] = 0.64          # (the knob, the split ring, the mag body)
    g.slot('tagl', 'cdd0d4', 'm'); g.rough['tagl'] = 0.62
    g.slot('tagr', '9c8559', 'm'); g.rough['tagr'] = 0.6
    g.slot('void', '060708', 'm')
    g.spots = live_spots(key)
    g.origins['cocker'] = (0.0, 0.07, -0.098)                        # (the live pivots)
    g.origins['mag'] = (0.0, -0.09239, 0.03825)
    for t in ('tagL', 'tagR'):
        g.origins[t] = (0.0, -0.0425, TZ)
    RZ = 0.12                                                        # (the receiver's back: a third of it behind the grip)

    # ---------------------------------------------------------------- THE UPPER (node body): a long low stamped box, an
    # open pressed crease the full length of each side (a closed frame read as an empty plaque), the cocking slot along its top, the ejection port on the right with the bolt
    up = slab(C(rect(-0.15, RZ, 0.012, 0.07, 0.006)), 'zy', -0.0272, 0.0272)
    slot = slab(C(rect(-0.117, -0.053, -0.0045, 0.0045, 0.0045)), 'zx', 0.058, 0.08)
    port = slab(C(rect(-0.076, -0.03, 0.035, 0.057, 0.003)), 'zy', 0.0196, 0.04)
    press = [slab(C(rect(-0.17, 0.15, 0.0425, 0.0505, 0.0035)), 'zy', sx * 0.0257, sx * 0.04) for sx in (-1, 1)]
    add(g, 'body_wzA__paint', hs([up], cuts=[slot, port] + press, bevel=0.0045, segs=3, cb=0.0007))
    add(g, 'body_wzN__dark', hs([slab(C(rect(-0.1165, -0.0535, -0.0041, 0.0041, 0.0038)), 'zx', 0.055, 0.0605)], bevel=0.0005))
    add(g, 'body_wzN__park', hs([slab(C(rect(-0.0745, -0.0315, 0.0365, 0.0555, 0.002)), 'zy', 0.012, 0.0206)],
                                cuts=[slab(C(rect(-0.08, -0.0685, 0.0425, 0.0495, 0.001)), 'zy', 0.0192, 0.03)], bevel=0.0008, cb=0.0004))
    # the rear end cap (dark, crowned), its rectangular push latch
    add(g, 'body_wzB__dark', hs([slab(C(rect(-0.0262, 0.0262, 0.0145, 0.0675, 0.006)), 'xy', RZ - 0.002, RZ + 0.0075)],
                                bevel=0.003, segs=3))
    add(g, 'body_wzN__park', hs([slab(C(rect(-0.009, 0.009, 0.039, 0.0505, 0.0025)), 'xy', RZ + 0.006, RZ + 0.0098)], bevel=0.0012))

    # ---------------------------------------------------------------- THE LOWER (node lower): the U channel the upper
    # sits in, its walls lapping 2 mm over the upper's foot; a pressed panel round the trigger group with the pins and
    # the selector on it; the two stock-rod holes in its back
    lo = [(-0.142, -0.016, 0.006), (-0.142, 0.018, 0.0015), (RZ - 0.002, 0.018, 0.0015), (RZ - 0.002, -0.016, 0.004)]
    rods = [lathe([(RZ - 0.03, 0), (RZ - 0.03, 0.0042), (RZ + 0.01, 0.0042), (RZ + 0.01, 0)], x=sx * 0.017, y=-0.0045, sides=24)
            for sx in (-1, 1)]
    add(g, 'lower_wzB__dark', hs([slab(C(lo), 'zy', -0.0292, 0.0292)], cuts=rods, bevel=0.0024, segs=2, cb=0.0008))
    add(g, 'lower_wzB__dark', hs([slab(C([(-0.05, -0.0095, 0.006), (0.074, -0.0095, 0.001), (0.074, 0.0125, 0.001), (-0.05, 0.0125, 0.006)]),
                                    'zy', -0.0302, 0.0302)], bevel=0.0012, segs=2))   # (square at the back: a pressing, not a plaque)
    for z, y in ((-0.034, 0.0015), (0.054, 0.0015)):        # (the trigger pin, the sear pin: heads both sides)
        add(g, 'lower_wzN__dark', lathe([(0.0298, 0), (0.0298, 0.0038), (0.0311, 0.0033), (0.0316, 0)], y=y, z=z, axis='x', sides=20))
        add(g, 'lower_wzN__dark', lathe([(-0.0316, 0), (-0.0311, 0.0033), (-0.0298, 0.0038), (-0.0298, 0)], y=y, z=z, axis='x', sides=20))
    add(g, 'lower_wzN__dark', lathe([(-0.0326, 0), (-0.0322, 0.0062), (-0.0298, 0.0066), (-0.0298, 0)], y=0.0015, z=0.008, axis='x', sides=24))
    lev = [(0.0045, 0.0055, 0.003), (0.0115, 0.0025, 0.003), (-0.003, -0.0085, 0.0035), (-0.0095, -0.0055, 0.0035)]
    add(g, 'lower_wzN__dark', hs([slab(C(lev), 'zy', -0.0332, -0.0305)], bevel=0.0009))

    # ---------------------------------------------------------------- THE STOCK, collapsed: its butt bar across the
    # lower's back, the two rods into the holes
    add(g, 'stock_wzB__dark', hs([slab(C(rect(-0.0298, 0.0298, -0.0145, 0.0045, 0.0065)), 'xy', RZ + 0.0015, RZ + 0.006)],
                                 bevel=0.0014, segs=2))                  # (a thin stamped plate tucked against the lower)
    for sx in (-1, 1):
        add(g, 'stock_wzN__park', lathe([(RZ - 0.025, 0), (RZ - 0.025, 0.0034), (RZ + 0.003, 0.0034), (RZ + 0.003, 0)],
                                        x=sx * 0.017, y=-0.0045, sides=20))

    # ---------------------------------------------------------------- THE BARREL: a short finely threaded stub through
    # a notched barrel nut, a knurled thread protector on its end, the bore
    add(g, 'barrel_wzB__dark', hs([lathe([(-0.1595, 0), (-0.1595, 0.0168), (-0.158, 0.0182), (-0.1495, 0.0182), (-0.1495, 0)],
                                         y=BY, sides=26)],
                                  cuts=[slab(C(rect(-0.162, -0.1565, -0.0016, 0.0016)), 'zx', BY + 0.0155, BY + 0.03),
                                        slab(C(rect(-0.162, -0.1565, -0.0016, 0.0016)), 'zx', BY - 0.03, BY - 0.0155)],
                                  bevel=0.0008, cb=0.0004))
    prof = [(-0.1855, 0), (-0.1855, 0.0112)]
    for k in range(10):
        z = -0.1835 + k * 0.0024
        prof += [(z, 0.0112), (z + 0.0007, 0.0119), (z + 0.0011, 0.0119), (z + 0.0018, 0.0112)]
    prof += [(-0.158, 0.0112), (-0.158, 0)]
    add(g, 'barrel_wzN__park', lathe(prof, y=BY, sides=26))
    cap = lathe([(-0.2, 0), (-0.2, 0.0124), (-0.1985, 0.0138), (-0.1855, 0.0138), (-0.1845, 0.0126), (-0.1845, 0)], y=BY, sides=32)
    bore = lathe([(-0.21, 0), (-0.21, 0.0056), (-0.194, 0.0056), (-0.194, 0)], y=BY, sides=16)
    add(g, 'barrel_wzB__dark', hs([cap] + [slab(c, 'xy', -0.1975, -0.1868) for c in knurl(0.0, BY, 0.013, 0.0144, n=12, w=0.0022)],
                                  cuts=[bore], bevel=0.0, cb=0.0004))
    add(g, 'barrel_wzN__void', lathe([(-0.1955, 0), (-0.1955, 0.0057), (-0.1935, 0.0057), (-0.1935, 0)], y=BY, sides=16))

    # ---------------------------------------------------------------- THE SIGHTS (node sight): the front post between
    # two ears, the rear peep between two ears at the back
    for z0, z1, top in ((-0.146, -0.134, 0.0835), (RZ - 0.016, RZ - 0.004, 0.0835)):
        for sx in (-1, 1):
            add(g, 'sight_wzN__dark', hs([slab(C(rect(z0, z1, 0.066, top, 0.003)), 'zy', sx * 0.0082, sx * 0.0114)], bevel=0.0009))
        add(g, 'sight_wzN__dark', hs([slab(C(rect(z0, z1, 0.066, 0.0725, 0.0015)), 'zy', -0.0114, 0.0114)], bevel=0.0008))
    add(g, 'sight_wzN__dark', hs([slab(C([(-0.1425, 0.072), (-0.1375, 0.072), (-0.1385, 0.0795, 0.0008), (-0.1415, 0.0795, 0.0008)]),
                                       'zy', -0.0016, 0.0016)], bevel=0.0004))
    peep = lathe([(RZ - 0.02, 0), (RZ - 0.02, 0.0026), (RZ, 0.0026), (RZ, 0)], y=0.0778, sides=16)
    add(g, 'sight_wzN__dark', hs([slab(C(rect(-0.0083, 0.0083, 0.071, 0.0822, 0.004)), 'xy', RZ - 0.0125, RZ - 0.0085)], cuts=[peep],
                                 bevel=0.0006, cb=0.0003))

    # ---------------------------------------------------------------- THE COCKING KNOB (node cocker): a stem in the
    # slot, a knurled domed knob with its sighting groove
    add(g, 'cocker_wzN__steel', hs([slab(C(rect(-0.1015, -0.0945, -0.0032, 0.0032, 0.001)), 'zx', 0.059, 0.072)], bevel=0.0005))
    kb = vlathe([(0.0705, 0), (0.0705, 0.0098), (0.0718, 0.0108), (0.0795, 0.0108), (0.083, 0.0094), (0.0852, 0.0066), (0.086, 0)],
                z0=-0.098, sides=32)
    groove = slab(C(rect(-0.115, -0.081, -0.0013, 0.0013)), 'zx', 0.0835, 0.095)
    add(g, 'cocker_wzN__steel', hs([kb] + [slab(c, 'zx', 0.0722, 0.0792) for c in knurl(-0.098, 0.0, 0.0098, 0.0116, n=14, w=0.0018)],
                                   cuts=[groove], bevel=0.0, cb=0.0003))

    # ---------------------------------------------------------------- THE GRIP (node grip): the slim frame under the
    # lower (the magazine well), a rubber sleeve with two broad finger grooves, the magazine release paddle at the heel
    fr = rkp([(-0.0195, 0.074), (0.0235, 0.074), (0.0235, -0.0615, 0.007), (-0.0195, -0.0615, 0.007)])
    add(g, 'grip_wzB__dark', hs([slab(C(fr), 'zy', -0.0202, 0.0202)], bevel=0.006, segs=3))
    sl = rkp([(-0.0232, 0.046, 0.004), (0.0254, 0.046, 0.004), (0.0254, -0.054, 0.005), (-0.0232, -0.054, 0.005),
              (-0.0244, -0.036, 0, 's'), (-0.0206, -0.019, 0, 's'), (-0.0244, -0.002, 0, 's'), (-0.0206, 0.016, 0, 's'),
              (-0.0238, 0.032, 0, 's')])
    add(g, 'grip_wzN__rubber', hs([slab(C(sl), 'zy', -0.0222, 0.0222)], bevel=0.0055, segs=2))
    add(g, 'grip_wzN__dark', hs([slab(C(rkp([(0.021, -0.06), (0.03, -0.06, 0.002), (0.031, -0.049, 0.002), (0.021, -0.046)])),
                                      'zy', -0.008, 0.008)], bevel=0.0008))

    # ---------------------------------------------------------------- THE MAGAZINE (node mag): the steel body in the
    # well (it shows when it drops), the sage floor plate under the grip
    mz, my = rk(0, -0.0225)
    add(g, 'mag_wzB__steel', hs([slab(C(rkp([(-0.0145, -0.052), (0.0165, -0.052), (0.0165, 0.052), (-0.0145, 0.052)], mz, my)),
                                      'zy', -0.015, 0.015)], bevel=0.0015))
    add(g, 'mag_wzA__paint', hs([slab(C(rkp([(-0.0235, -0.0765, 0.004), (0.0262, -0.0765, 0.004), (0.0258, -0.0605), (-0.0222, -0.0605)])),
                                      'zy', -0.0222, 0.0222)], bevel=0.0028, segs=2))

    # ---------------------------------------------------------------- THE GUARD AND THE TRIGGER: a broad stamped strap
    # from the lower's front third back to the grip, a thick curved trigger
    gd = hs([slab(C(rect(-0.075, 0.02, -0.066, -0.011, 0.014)), 'zy', -0.0085, 0.0085)],
            cuts=[slab(C(rect(-0.066, 0.03, -0.057, 0.0, 0.008)), 'zy', -0.012, 0.012)], bevel=0.0022, segs=2, cb=0.001)
    add(g, 'guard_wzB__dark', gd)
    add(g, 'trigger_wzN__dark', hs([slab(C([(-0.0155, -0.012), (-0.0025, -0.012), (-0.003, -0.031, 0, 's'), (-0.0085, -0.046, 0, 's'),
                                            (-0.0155, -0.0515, 0, 's'), (-0.0135, -0.042, 0, 's'), (-0.0112, -0.029, 0, 's')]), 'zy',
                                       -0.0055, 0.0055)], bevel=0.0015, segs=2))

    # ---------------------------------------------------------------- THE STRAP LUG (node loop) under the front, a
    # split ring through it, and on the ring the two tags, one shown per hand (tagL a pale disc in a black rubber
    # silencer, tagR a brass fob with a raised border); both 3 mm thick, rounded
    lug = [(TZ - 0.0085, -0.0135), (TZ + 0.0085, -0.0135), (TZ + 0.0085, -0.0295, 0.008), (TZ - 0.0085, -0.0295, 0.008)]   # (a D)
    add(g, 'loop_wzB__dark', hs([slab(C(lug), 'zy', -0.003, 0.003)],
                                cuts=[lathe([(-0.01, 0), (-0.01, 0.0034), (0.01, 0.0034), (0.01, 0)], y=-0.0232, z=TZ, axis='x', sides=20)],
                                bevel=0.0009, cb=0.0004))
    add(g, 'loop_wzN__steel', ring(0.0, -0.0304, TZ, 0.009, 0.0018, axis='z', n=24, m=8))
    hole = lambda: lathe([(-0.01, 0), (-0.01, 0.0028), (0.01, 0.0028), (0.01, 0)], y=-0.0406, z=TZ, axis='x', sides=16)
    lugt = lambda t: slab(circle(TZ, -0.0406, 0.006, 24), 'zy', -t, t)

    A30 = math.radians(30)

    def turn(bm, a=A30):
        """the tag's face turned about its hang line toward the camera. The left gun is moved across the screen, not
           mirrored (a Roblox mesh can't be), so tagL turns the other way (a < 0) to face the camera from the left hand"""
        c, sn = math.cos(a), math.sin(a)
        for v in bm.verts:
            x, mz, y = v.co
            dz = -mz - TZ
            v.co = (x * c + dz * sn, -(TZ - x * sn + dz * c), y)
        return bm
    # (both faces flat-edged under the rim and border; the two tags a different thickness: coplanar faces render black)
    add(g, 'tagL_wzN__tagl', turn(hs([slab(circle(TZ, -0.0615, 0.0165, 64), 'zy', -0.0013, 0.0013)], bevel=0.0, cb=0), -A30))
    add(g, 'tagL_wzN__tagl', turn(hs([lugt(0.0013)], cuts=[hole()], bevel=0.0006, cb=0.0004), -A30))
    add(g, 'tagL_wzN__rubber', turn(hs([slab(circle(TZ, -0.0615, 0.018, 96), 'zy', -0.0024, 0.0024)],
                                       cuts=[slab(circle(TZ, -0.0615, 0.0152, 96), 'zy', -0.005, 0.005)], bevel=0.0009, cb=0.0004), -A30))
    fob = rr(TZ - 0.0175, TZ + 0.0175, -0.0815, -0.0448, 0.008, n=12)
    pocket = rr(TZ - 0.0143, TZ + 0.0143, -0.0783, -0.048, 0.0048)
    add(g, 'tagR_wzN__tagr', turn(hs([slab(fob, 'zy', -0.0026, 0.0026), lugt(0.0017)],
                                     cuts=[slab(pocket, 'zy', 0.0017, 0.01), slab(pocket, 'zy', -0.01, -0.0017), hole()],
                                     bevel=0.0006, segs=2, cb=0.0003)))
    return g


BUILD = {'mac': mac}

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
