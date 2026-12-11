# THE CHICKEN AIR CANNON MIX (key 'chicken'). Owner, 11 Dec 2026: "Do the joke guns in the mix look too" (main: wave 2,
# the gag launchers, each a believable object in the base guns' recipe). A stadium T-shirt cannon carried on the
# shoulder, loaded with a rubber chicken:
#   - the barrel (node body): a satin anodised tube (as live where the hat sits, stepping up to a thicker breech tube
#     behind it), a black rubber bumper round the muzzle, a dark bore;
#   - the next rubber chicken (node `bird`, the live pivot and the live moulded field, decimated a step further to keep
#     the whole under 10k): head and neck out of the muzzle;
#   - the breech: a bare steel hex union nut, the black valve body with a domed bonnet and bleed screw (a sprinkler
#     valve), two flanges bolted together by four bolts;
#   - the air tank behind it (node body): a fat painted steel tank, 1.5 times the barrel, a dished front head necking
#     into the flange, a 2:1 back head, girth welds; a pressure gauge on a tall stem facing the shooter, a ring-pull
#     relief valve on top, a fill valve on the back head;
#   - a rubber saddle pad hugging the tank's underside, strapped on with black cam buckles (node pad), the trigger frame
#     under the valve (node mount), a rubber pistol grip with finger grooves (node grip), the guard, the trigger, a
#     rubber fore grip on a clamp (node fore).
# Colours, two tones and one accent: a satin grey-teal barrel and a deeper painted tank, black fittings and rubber,
# small steel fittings; the chicken is the accent. No text or logos (the gauge has a needle and plain ticks). Same key,
# nodes, spots, bird pivot and hat seat (the barrel's crest) as the live model.
# Wrap zones: A (normal) = the barrel and the tank; B (reverse) = the bumper, valve, flange, clamp, mount, grip, guard,
# pad, straps, fore.
#   blender -b --factory-startup -P tools/roblox/gun_chicken.py -- <out_dir>
import bpy, bmesh, sys, os, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import add
from gunkit import P as _P
from gun_solid import live_spots
from gun_m4test import hs                # (the M4's helpers; importing it sets the phone knobs)
from gun_laser import turn, rect
from gun_batch_c import bird_field, CHICK, COMB, BEAK, BLACK
import sdf_kit as SDF

R = 0.062                                # the barrel's radius (as live: the hat sits on its crest)
R2 = 0.0675                              # the breech tube behind the hat
RT = 0.092                               # the air tank's radius (1.5 times the barrel's)
GZ, GY, GR = 0.082, -0.142, -0.22        # the pistol grip's hand point and rake (as live)
FZ, FY = -0.272, -0.134                  # the fore grip's hand point (as live)


def lathe(prof, sides=32, closed=False, deg=50.0, start=0.0):
    bm = K.lathe(prof, sides=sides, closed=closed, start=start)
    K._shade(bm, deg)
    return bm


def box(c, ax, half):
    """a cuboid about c with the three unit axes ax and half sizes half (weapon frame)"""
    c = Vector(c); ax = [Vector(a).normalized() for a in ax]
    bm = bmesh.new()
    vs = {}
    for i in (-1, 1):
        for j in (-1, 1):
            for k in (-1, 1):
                p = c + ax[0] * (i * half[0]) + ax[1] * (j * half[1]) + ax[2] * (k * half[2])
                vs[(i, j, k)] = bm.verts.new(_P(*p))
    for f in (((-1, -1, -1), (-1, 1, -1), (-1, 1, 1), (-1, -1, 1)), ((1, -1, -1), (1, -1, 1), (1, 1, 1), (1, 1, -1)),
              ((-1, -1, -1), (-1, -1, 1), (1, -1, 1), (1, -1, -1)), ((-1, 1, -1), (1, 1, -1), (1, 1, 1), (-1, 1, 1)),
              ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1)), ((-1, -1, 1), (-1, 1, 1), (1, 1, 1), (1, -1, 1))):
        bm.faces.new([vs[v] for v in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K._shade(bm, 30.0)
    return bm


def torus(c, w, rr, r, n=16, m=6):
    """a ring about the axis w through c: rr its radius, r its wire's"""
    c, w = Vector(c), Vector(w).normalized()
    a = Vector((0, 0, 1)) if abs(w.z) < 0.9 else Vector((1, 0, 0))
    u = w.cross(a).normalized(); v = w.cross(u)
    bm = bmesh.new()
    rings = []
    for i in range(n):
        t = 2 * math.pi * i / n
        d = u * math.cos(t) + v * math.sin(t)
        rings.append([bm.verts.new(_P(*(c + d * (rr + r * math.cos(2 * math.pi * j / m)) + w * (r * math.sin(2 * math.pi * j / m)))))
                      for j in range(m)])
    for i in range(n):
        A, B = rings[i], rings[(i + 1) % n]
        for j in range(m): bm.faces.new((A[j], B[j], B[(j + 1) % m], A[(j + 1) % m]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K._shade(bm, 60.0)
    return bm


def ring(c, w, prof, sides=20):
    """a closed profile [(along, radius)] turned about the axis w through c (weapon frame): a ring"""
    c, w = Vector(c), Vector(w).normalized()
    a = Vector((0, 0, 1)) if abs(w.z) < 0.9 else Vector((1, 0, 0))
    u = w.cross(a).normalized(); v = w.cross(u)
    bm = bmesh.new()
    loops = [[bm.verts.new(_P(*(c + w * h + (u * math.cos(2 * math.pi * i / sides) + v * math.sin(2 * math.pi * i / sides)) * r)))
              for i in range(sides)] for h, r in prof]
    for A, B in zip(loops, loops[1:] + loops[:1]):
        for i in range(sides): bm.faces.new((A[i], A[(i + 1) % sides], B[(i + 1) % sides], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K._shade(bm, 50.0)
    return bm


def saddle(z0, z1, ri, th, n=8):
    """the shoulder pad: a crescent hugging the tank's underside (inner arc at ri, 228-312 degrees), th thick in the
       middle, thinning toward both ends so its side outline curves up to the tank; lofted along z and capped"""
    bm = bmesh.new()
    zm, hl = (z0 + z1) / 2, (z1 - z0) / 2
    rings = []
    for k in range(n + 1):
        z = z0 + (z1 - z0) * k / n
        t = max(0.34, 1 - (abs(z - zm) / hl) ** 3) ** 0.5
        pts = [(d, ri) for d in (228, 245, 262, 278, 295, 312)] + [(d, ri + th * t) for d in (304, 290, 276, 264, 250, 236)]
        rings.append([bm.verts.new(_P(r * math.cos(math.radians(d)), r * math.sin(math.radians(d)), z)) for d, r in pts])
    m = len(rings[0])
    for A, B in zip(rings, rings[1:]):
        for i in range(m): bm.faces.new((A[i], A[(i + 1) % m], B[(i + 1) % m], B[i]))
    bm.faces.new(rings[0]); bm.faces.new(rings[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K._shade(bm, 40.0)
    return bm


def chicken():
    key = 'chicken'
    g = K.SolidGun('w_' + key)
    g.slot('body', '5b6a68', 'm'); g.rough['body'] = 0.62             # (satin anodised grey-teal: the barrel)
    g.slot('tank', '465150', 'p'); g.rough['tank'] = 0.45             # (the air tank: deeper painted steel)
    g.slot('dark', '25272b', 'p'); g.rough['dark'] = 0.55             # (black fittings: nut, valve, flange, clamp, frame)
    g.slot('rubber', '1b1d20', 'r')                                    # (bumper, grips, shoulder pad)
    g.slot('steel', 'b3b9c1', 's'); g.rough['steel'] = 0.45           # (bolts, the gauge's bezel, valves)
    g.slot('face', 'dcd9cf', 'p'); g.rough['face'] = 0.6              # (the gauge's dial)
    g.slot('void', '060708', 'm')                                      # (the bore)
    g.slot('chick', CHICK, 'r'); g.slot('comb', COMB, 'r'); g.slot('beak', BEAK, 'r'); g.slot('black', BLACK, 'p')
    g.spots = live_spots(key)

    # ---------------------------------------------------------------- THE BARREL (node body)
    # (the front tube as live, the hat on its crest; it steps up to the thicker breech tube behind the hat)
    add(g, 'body_wzA__body', lathe([(-0.50, 0), (-0.50, 0.0505), (-0.592, 0.0505), (-0.592, 0.058), (-0.588, R),
                                    (-0.352, R), (-0.3445, R2), (-0.035, R2), (-0.035, 0)], sides=28))
    add(g, 'body_wzB__rubber', lathe([(-0.583, 0.0612), (-0.586, 0.0662), (-0.6175, 0.0687), (-0.625, 0.0645),
                                      (-0.625, 0.0575), (-0.6195, 0.0532), (-0.586, 0.0532)], sides=28, closed=True))   # (the muzzle's bumper)
    add(g, 'body_wzN__void', lathe([(-0.623, 0.0497), (-0.623, 0.0507), (-0.5012, 0.0507), (-0.5012, 0.0497)], sides=16,
                                   closed=True))
    add(g, 'body_wzN__void', lathe([(-0.5006, 0), (-0.5006, 0.0503), (-0.4995, 0.0503), (-0.4995, 0)], sides=16))

    # ---------------------------------------------------------------- THE NEXT CHICKEN (node bird): the live one
    # (the same moulded field as live, decimated a step further: 2,774 tris, live 3,474, to keep the whole under 10k)
    labels, parts, field, tips = bird_field()
    for lab, bm in SDF.mesh_paint(field, SDF.nearest(*parts), labels, (-0.045, -0.03, -0.80), (0.045, 0.096, -0.48),
                                  h=0.0011, tris=1300, name='bird', hold=tips).items():
        g.pieces[('bird_wzN', lab)] = bm
    g.origins['bird'] = (0.0, 0.0, -0.62)

    # ---------------------------------------------------------------- THE BREECH: union nut, valve, bolted flanges
    add(g, 'body_wzN__steel', lathe([(-0.066, 0.0605), (-0.066, 0.074), (-0.0625, 0.0815), (-0.0295, 0.0815),
                                    (-0.026, 0.074), (-0.026, 0.0605)], sides=6, closed=True, start=math.pi / 6))   # (the bare steel union nut, flat on top)
    add(g, 'body_wzB__dark', lathe([(-0.03, 0), (-0.03, 0.067), (-0.027, 0.071), (0.09, 0.071), (0.09, 0)], sides=28))   # (the valve)
    add(g, 'body_wzB__dark', turn((0, 0.06, 0.03), (0, 1, 0), [(0, 0), (0, 0.036), (0.011, 0.036), (0.0145, 0.033),
                                                              (0.021, 0.0245), (0.0255, 0)], sides=16))
    add(g, 'body_wzB__dark', turn((0, 0.0845, 0.03), (0, 1, 0), [(0, 0), (0, 0.0062), (0.0062, 0.0062), (0.0062, 0)],
                                  sides=6))                            # (the valve's bonnet and its bleed screw)
    add(g, 'body_wzB__dark', lathe([(0.0885, 0), (0.0885, 0.0875), (0.091, 0.09), (0.1035, 0.09), (0.1035, 0)], sides=28))
    for a in map(math.radians, (25, 155, 205, 335)):                   # (four bolts through both flanges, clear of the gauge)
        bx, by = 0.0805 * math.cos(a), 0.0805 * math.sin(a)
        add(g, 'body_wzN__steel', turn((bx, by, 0.0885), (0, 0, -1), [(-0.001, 0), (-0.001, 0.0086), (0.0068, 0.0086),
                                                                       (0.0088, 0.0064), (0.0088, 0)], sides=6))
        add(g, 'body_wzN__steel', turn((bx, by, 0.118), (0, 0, 1), [(-0.001, 0), (-0.001, 0.0086), (0.0072, 0.0086),
                                                                     (0.009, 0.0066), (0.009, 0)], sides=6))

    # ---------------------------------------------------------------- THE AIR TANK (node body): a fat vessel, two heads
    tank = [(0.1035, 0), (0.1035, 0.0875), (0.106, 0.09), (0.1155, 0.09), (0.118, 0.0875), (0.118, 0.0735), (0.1235, 0.0715),
            (0.1355, 0.0805), (0.1545, 0.0885), (0.1745, RT), (0.3935, RT)]
    tank += [(0.3935 + 0.046 * math.sqrt(max(0.0, 1 - (r / RT) ** 2)), r) for r in (0.088, 0.08, 0.065, 0.045, 0.022)]
    tank += [(0.4395, 0)]                                              # (the back head: a 2:1 ellipse, not a hemisphere)
    add(g, 'body_wzA__tank', lathe(tank, sides=28))
    for z in (0.1745, 0.3935):                                         # (the girth welds where the heads meet the shell)
        add(g, 'body_wzA__tank', lathe([(z - 0.0022, RT - 0.0008), (z, RT + 0.0011), (z + 0.0022, RT - 0.0008)], sides=28,
                                       closed=True))
    # the fill valve on the back head: a hex boss, the stem, a black cap
    ZE = 0.4365
    add(g, 'body_wzN__steel', turn((0, 0, ZE), (0, 0, 1), [(0, 0), (0, 0.015), (0.011, 0.015), (0.0127, 0.0127), (0.0127, 0)],
                                   sides=6))
    add(g, 'body_wzN__steel', turn((0, 0, ZE), (0, 0, 1), [(0.012, 0), (0.012, 0.0062), (0.031, 0.0062), (0.031, 0)], sides=10))
    add(g, 'body_wzB__dark', turn((0, 0, ZE), (0, 0, 1), [(0.024, 0), (0.024, 0.0088), (0.0395, 0.0088), (0.0418, 0.0068),
                                                          (0.0418, 0)], sides=12))
    # the ring-pull relief valve on top, behind the back strap
    rv = (0.0, RT - 0.004, 0.372)
    add(g, 'body_wzN__steel', turn(rv, (0, 1, 0), [(0, 0), (0, 0.0118), (0.0105, 0.0118), (0.0122, 0.0101), (0.0122, 0)],
                                   sides=6))
    add(g, 'body_wzN__steel', turn(rv, (0, 1, 0), [(0.011, 0), (0.011, 0.0074), (0.0262, 0.0074), (0.028, 0.0055),
                                                   (0.028, 0)], sides=12))
    add(g, 'body_wzN__steel', torus((0.0, rv[1] + 0.028 + 0.0102, rv[2]), (1, 0, 0), 0.0105, 0.0029, n=12, m=6))
    # the pressure gauge: a hex boss and a tall stem up and out to the left, the gauge on it facing the shooter
    w = Vector((-0.5, 0.866, 0.0)); GZ0 = 0.198
    c0 = Vector((0, 0, GZ0)) + w * RT
    add(g, 'body_wzN__steel', turn(tuple(c0 - w * 0.003), tuple(w), [(0, 0), (0, 0.0108), (0.0075, 0.0108),
                                                                      (0.0088, 0.0088), (0.0088, 0)], sides=6))
    add(g, 'body_wzN__steel', turn(tuple(c0), tuple(w), [(0.007, 0), (0.007, 0.0068), (0.0345, 0.0068), (0.0345, 0)],
                                   sides=10))
    q = 1.12                                                           # (the gauge's size: 6 cm across)
    RG = 0.027 * q
    cc = c0 + w * (0.034 + RG)
    f = Vector((-0.45, 0.0, 0.89)); f = (f - w * f.dot(w)).normalized()  # (its face turned back and a little left)
    add(g, 'body_wzB__dark', turn(tuple(cc), tuple(f), [(-0.0135, 0), (-0.0135, RG - 0.0045), (-0.0102, RG), (0.0022, RG),
                                                        (0.0022, 0)], sides=20))
    add(g, 'body_wzN__steel', ring(cc, f, [(-0.0112, RG - 0.0036), (-0.0092, RG + 0.0008),
                                                                                       (-0.0072, RG - 0.001)], sides=16))
    add(g, 'body_wzN__steel', turn(tuple(cc), tuple(f), [(0.0015, 0), (0.0015, 0.0278 * q), (0.0075, 0.0278 * q),
                                                         (0.009, 0.0265 * q), (0.009, 0.0232 * q), (0.0068, 0.0224 * q),
                                                         (0.0068, 0)], sides=20))
    add(g, 'body_wzN__face', turn(tuple(cc), tuple(f), [(0.0066, 0), (0.0066, 0.0221 * q), (0.0071, 0.0221 * q), (0.0071, 0)],
                                  sides=20))
    up = w; rt = f.cross(up).normalized()
    for k in range(9):                                                 # (plain ticks round the dial, no numbers)
        t = math.radians(-135 + 33.75 * k)
        d = up * math.cos(t) + rt * math.sin(t); s = d.cross(f)
        add(g, 'body_wzN__dark', box(cc + f * 0.0074 + d * (0.0181 * q), (d, s, f),
                                     ((0.0022 if k % 2 == 0 else 0.0014) * q, 0.00075 * q, 0.0004)))
    t = math.radians(40)
    d = up * math.cos(t) + rt * math.sin(t); s = d.cross(f)
    add(g, 'body_wzN__dark', box(cc + f * 0.0076 + d * (0.0062 * q), (d, s, f), (0.0105 * q, 0.0009 * q, 0.0005)))   # (the needle)
    add(g, 'body_wzN__dark', turn(tuple(cc), tuple(f), [(0.0068, 0), (0.0068, 0.0032), (0.0086, 0.0029), (0.0089, 0)],
                                  sides=10))

    # ---------------------------------------------------------------- THE SHOULDER PAD (node pad): a saddle under the tank
    # (its top hugs the tank, its underside round; two channels for the straps leave three broad pads)
    chans = [lathe([(z, RT + 0.016), (z, RT + 0.05), (z + 0.024, RT + 0.05), (z + 0.024, RT + 0.016)], closed=True)
             for z in (0.232, 0.33)]
    add(g, 'pad_wzB__rubber', hs([saddle(0.205, 0.378, RT - 0.0012, 0.024)], cuts=chans, bevel=0.005, segs=2, cb=0.0012))
    for z0 in (0.233, 0.331):                                          # (two straps, a black cam buckle on each's left)
        z1 = z0 + 0.022
        add(g, 'pad_wzB__dark', lathe([(z0, RT - 0.0006), (z0, RT + 0.0032), (z1, RT + 0.0032), (z1, RT - 0.0006)], sides=28,
                                      closed=True))
        zc = (z0 + z1) / 2
        add(g, 'pad_wzB__dark', box((-RT - 0.0042, 0.0, zc), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.0036, 0.015, 0.015)))
        add(g, 'pad_wzB__dark', box((-RT - 0.0088, 0.0035, zc), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.0024, 0.0095, 0.0085)))

    # ---------------------------------------------------------------- THE TRIGGER FRAME (node mount) under the valve
    frame = [(-0.024, -0.05, 0.0), (0.094, -0.05, 0.0), (0.094, -0.082, 0.008), (0.078, -0.095, 0.006), (-0.01, -0.095, 0.006),
             (-0.026, -0.079, 0.012)]
    add(g, 'mount_wzB__dark', hs([K.slab(frame, 'zy', -0.021, 0.021)], bevel=0.003, segs=2, cb=0.0))
    for z in (0.004, 0.062):                                           # (two screws on the frame's left)
        add(g, 'mount_wzN__steel', K.lathe([(-0.019, 0), (-0.019, 0.0042), (-0.0232, 0.0036), (-0.0236, 0)], axis='x', y=-0.074,
                                           z=z, sides=8))

    # ---------------------------------------------------------------- THE GRIP, THE GUARD, THE TRIGGER
    s, c = math.sin(GR), math.cos(GR)
    def gr(u, v): return (GZ + u * c + v * s, GY + v * c - u * s)
    grip = [gr(-0.024, 0.062) + (0.0,), gr(0.026, 0.062) + (0.0,), gr(0.024, 0.044) + (0.004,), gr(0.0275, -0.01),
            gr(0.0262, -0.05), gr(0.023, -0.068) + (0.007,), gr(-0.021, -0.068) + (0.007,),
            gr(-0.0238, -0.054) + (0.003,), gr(-0.0188, -0.04) + (0.006,), gr(-0.0238, -0.026) + (0.003,),
            gr(-0.0188, -0.012) + (0.006,), gr(-0.0238, 0.002) + (0.003,), gr(-0.0188, 0.016) + (0.006,),
            gr(-0.0238, 0.03) + (0.003,)]
    add(g, 'grip_wzB__rubber', hs([K.slab(grip, 'zy', -0.017, 0.017)], bevel=0.006, segs=2, cb=0.0))
    cap = [gr(-0.0225, -0.064) + (0.0,), gr(0.0245, -0.064) + (0.0,), gr(0.0245, -0.075) + (0.004,), gr(-0.0225, -0.075) + (0.004,)]
    add(g, 'grip_wzB__dark', hs([K.slab(cap, 'zy', -0.0185, 0.0185)], bevel=0.0025, cb=0.0))
    add(g, 'guard_wzB__dark', hs([K.slab(rect(-0.036, 0.066, -0.144, -0.088, 0.017), 'zy', -0.0115, 0.0115)],
                                 cuts=[K.slab(rect(-0.016, 0.08, -0.1235, -0.07, 0.01), 'zy', -0.02, 0.02)], bevel=0.0025, cb=0.0))
    dz, dy = 0.071, -0.0535                                            # (the Tennis Launcher's trigger blade, 1.7x as thick)
    blade = [(-0.0578, -0.04, 0.0), (-0.0598, -0.05), (-0.059, -0.06), (-0.0552, -0.0695), (-0.049, -0.0703, 0.0015),
             (-0.0494, -0.0655), (-0.051, -0.0595), (-0.051, -0.05), (-0.0493, -0.04, 0.0)]
    blade = [((p[0] + 0.0542) * 1.7 - 0.0542 + dz, p[1] + dy) + tuple(p[2:]) for p in blade]
    add(g, 'trigger_wzN__dark', hs([K.slab(blade, 'zy', -0.0095, 0.0095)], bevel=0.0022, cb=0.0))

    # ---------------------------------------------------------------- THE FORE GRIP (node fore) on its clamp
    add(g, 'fore_wzB__dark', lathe([(-0.302, R2 - 0.0008), (-0.302, R2 + 0.0045), (-0.2995, R2 + 0.006), (-0.2445, R2 + 0.006),
                                    (-0.242, R2 + 0.0045), (-0.242, R2 - 0.0008)], sides=28, closed=True))
    add(g, 'fore_wzB__dark', hs([K.slab(rect(-0.298, -0.246, -0.086, -0.05, 0.006), 'zy', -0.0165, 0.0165)], bevel=0.003, cb=0.0))
    add(g, 'fore_wzN__steel', K.lathe([(-0.0155, 0), (-0.0155, 0.0052), (-0.0205, 0.0046), (-0.021, 0)], axis='x', y=-0.071,
                                      z=-0.272, sides=8))
    s, c = math.sin(0.12), math.cos(0.12)
    def fr(u, v): return (FZ + u * c + v * s, FY + v * c - u * s)
    fore = [fr(-0.021, 0.06) + (0.0,), fr(0.021, 0.06) + (0.0,), fr(0.021, -0.056) + (0.007,), fr(-0.021, -0.056) + (0.007,),
            fr(-0.0225, -0.043) + (0.003,), fr(-0.017, -0.0305) + (0.006,), fr(-0.0225, -0.018) + (0.003,),
            fr(-0.017, -0.0055) + (0.006,), fr(-0.0225, 0.007) + (0.003,), fr(-0.017, 0.0195) + (0.006,),
            fr(-0.0225, 0.032) + (0.003,)]
    add(g, 'fore_wzB__rubber', hs([K.slab(fore, 'zy', -0.0175, 0.0175)], bevel=0.006, segs=2, cb=0.0))
    g.hat = ((0.0, R, -0.425), 0.09)                                  # (as live: the barrel's crest)
    return g


BUILD = {'chicken': chicken}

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
