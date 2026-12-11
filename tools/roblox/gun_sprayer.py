# THE WATER PISTOL MIX (key 'water'). Owner, 11 Dec 2026: "Do the joke guns in the mix look too" (main: the base
# guns' recipe). A believable moulded pump-action water blaster (judges: toy mouldings have big radii and no dark slab
# faces; the tank is the hero, so it must show in first person):
#   - the reservoir (node tank): a clear moulded bottle wider than the hump and 8 mm taller, so it shows past the hump
#     in first person; two dark straps at its ends (clear of the hats, which sit on the tank top at z -0.09), blue end
#     caps, a filler neck with a ribbed screw cap. The water (node water) is a deeper blue block on the live floor
#     (y 0.0545, the live pivot) with an air gap above it at full; the game scales it with the ammo;
#   - the receiver (node body): a light grey clamshell with 10 mm radii and a crowned, narrowed rear hump (no dark butt
#     cap), a belt-line step along both sides with three screws on the left (the screw side), four raised grip ribs
#     each side of the hump (plain texture: an oval dish read as an "E" logo); the dark lower frame with blended
#     corners; the nozzle tube with a broad front step and a collar at the receiver; a strut to the tank;
#   - the front: a dark figure-8 end plate round the nozzle tube and the pump tube, a blue adjusting collar with soft
#     ribs and a cone nozzle (node nozzle) with its bore; the metal pump tube with its front cap;
#   - the pump (node pump): a blue handle with raised finger rings, sliding back on the live track;
#   - the grip (node grip): dark and round with a finger ridge, a rubber overmold on its back; a thick rounded guard
#     loop; a smooth two-finger paddle trigger; the rear notch block and a moulded blue front blade (node sight).
# Colours: light grey and dark moulded plastic, one blue (pump, nozzle, tank caps, blade), the water deeper blue.
# Same key and spots as the live Water Pistol; pivots water (0, 0.0545, -0.0775) and pump (0, -0.042, -0.2085) as live.
#   blender -b --factory-startup -P tools/roblox/gun_sprayer.py -- <out_dir>
import bpy, bmesh, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import slab, merge, add, circle
from gun_solid import live_spots, rect
from gun_m4test import C, hs, lathe      # (the M4's helpers; importing it sets the phone knobs)

BY = 0.01                                # the nozzle tube's axis height (the muzzle's)
PY = -0.042                              # the pump tube's axis height (the live pump pivot)
WF = 0.0545                              # the water's floor (the live pivot)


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


def sprayer():
    key = 'water'
    g = K.SolidGun('w_' + key)
    g.slot('shell', 'a2a7ad', 'p'); g.rough['shell'] = 0.62          # (the moulded receiver and nozzle tube)
    g.slot('dark', '2e3238', 'p'); g.rough['dark'] = 0.6             # (frame, grip, guard, straps, plates)
    g.slot('rubber', '1d1f22', 'r')
    g.slot('blue', '3a6a94', 'p'); g.rough['blue'] = 0.5             # (the one colour: pump, nozzle, tank caps)
    g.slot('glass', 'e2eef4', 'g', 0.2)                              # (the clear reservoir)
    g.slot('water', '1f5ea6'); g.rough['water'] = 0.2                # (a deeper blue than the walls)
    g.slot('alu', '8e949d', 'm'); g.rough['alu'] = 0.6               # (the pump tube)
    g.slot('steel', 'a3a8b0', 'm'); g.rough['steel'] = 0.64          # (screws)
    g.slot('void', '060708', 'm')
    g.spots = live_spots(key)
    SY = g.spots['sight'][1]
    g.origins['water'] = (0.0, WF, -0.0775)                          # (the live pivots)
    g.origins['pump'] = (0.0, PY, -0.2085)

    # ---------------------------------------------------------------- THE RECEIVER (node body): a moulded clamshell
    # with big radii, the hump crowned and narrower than the tank so the tank shows past it; a belt line along both
    # sides with the screws (left: the screw side), plain raised grip ribs on each side of the hump (no outline)
    up = [(-0.13, -0.009, 0.003), (-0.13, 0.044, 0.003), (0.034, 0.044, 0.01), (0.05, 0.12, 0.012), (0.132, 0.12, 0.024),
          (0.152, 0.06, 0.022), (0.147, -0.009, 0.006)]
    add(g, 'body_wzA__shell', hs([slab(C(up), 'zy', -0.0187, 0.0187)], bevel=0.01, segs=3))
    for sx in (-1, 1):
        add(g, 'body_wzA__shell', hs([slab(C(rect(zk - 0.0021, zk + 0.0021, 0.057, 0.093, 0.002)), 'zy', sx * 0.0176, sx * 0.0202)
                                      for zk in (0.086, 0.098, 0.11, 0.122)], bevel=0.0009))   # (grip ribs, 1.5 mm proud)
    screws = [(-0.108, 0.006), (0.0, 0.006), (0.104, 0.006)]
    pk = [lathe([(-0.034, 0), (-0.034, 0.0048), (-0.0252, 0.0048), (-0.0252, 0)], y=y, z=z, axis='x', sides=16) for z, y in screws]
    low = [(-0.128, -0.0075, 0.003), (-0.128, 0.021, 0.003), (0.13, 0.021, 0.009), (0.141, -0.0075, 0.006)]
    add(g, 'body_wzA__shell', hs([slab(C(low), 'zy', -0.028, 0.028)], cuts=pk, bevel=0.0036, segs=2, cb=0.0006))
    for z, y in screws:
        add(g, 'body_wzN__steel', lathe([(-0.0249, 0), (-0.0262, 0.0034), (-0.0272, 0.0031), (-0.0278, 0.0022), (-0.028, 0)],
                                         y=y, z=z, axis='x', sides=16))

    # the lower frame (dark): the trigger housing under the receiver, the pump tube enters its front face; the guard,
    # a thick rounded loop
    fr = [(-0.125, -0.06, 0.008), (-0.125, -0.005, 0.002), (0.146, -0.005, 0.006), (0.134, -0.036, 0.012), (-0.038, -0.036, 0.008),
          (-0.066, -0.06, 0.01)]
    add(g, 'body_wzB__dark', hs([slab(C(fr), 'zy', -0.0262, 0.0262)], bevel=0.0065, segs=3))
    gd = hs([slab(C(rect(-0.044, 0.064, -0.097, -0.03, 0.024)), 'zy', -0.0095, 0.0095)],
            cuts=[slab(C(rect(-0.03, 0.05, -0.084, -0.01, 0.014)), 'zy', -0.02, 0.02)], bevel=0.004, segs=2, cb=0.0025)
    add(g, 'guard_wzB__dark', gd)

    # the nozzle tube (light): a broad front sleeve, the bare tube, a collar where it leaves the receiver
    add(g, 'body_wzA__shell', lathe([(-0.25, 0), (-0.25, 0.026), (-0.118, 0.026), (-0.118, 0)], y=BY, sides=40))
    add(g, 'body_wzA__shell', lathe([(-0.249, 0), (-0.249, 0.0292), (-0.2035, 0.0292), (-0.2, 0.0272), (-0.2, 0)], y=BY, sides=40))
    add(g, 'body_wzA__shell', lathe([(-0.146, 0), (-0.146, 0.0285), (-0.144, 0.0298), (-0.127, 0.0298), (-0.127, 0)], y=BY, sides=40))
    # the strut up to the tank's front cap
    add(g, 'body_wzB__dark', hs([slab(C(rect(-0.201, -0.187, 0.036, 0.046, 0.002)), 'zy', -0.012, 0.012)], bevel=0.0015))
    # the front end plate (dark): round the nozzle tube's end and the pump tube's, one casting
    plate = [slab(circle(0.0, BY, 0.0335, 32), 'xy', -0.264, -0.2475), slab(circle(0.0, PY, 0.02, 24), 'xy', -0.264, -0.2475),
             slab(C(rect(-0.015, 0.015, PY, BY)), 'xy', -0.264, -0.2475)]
    add(g, 'body_wzB__dark', hs(plate, bevel=0.003, segs=2))
    # the pump tube (metal) from the plate back into the frame, its front cap on the plate
    add(g, 'body_wzN__alu', lathe([(-0.252, 0), (-0.252, 0.0145), (-0.12, 0.0145), (-0.12, 0)], y=PY, sides=24))
    add(g, 'body_wzN__alu', lathe([(-0.2685, 0), (-0.2685, 0.012), (-0.2665, 0.0145), (-0.262, 0.0145), (-0.262, 0)], y=PY, sides=24))

    # ---------------------------------------------------------------- THE NOZZLE (node nozzle): an adjusting collar
    # with soft ribs on the end plate, a cone to the tip, the bore
    add(g, 'nozzle_wzN__blue', hs([lathe([(-0.2765, 0), (-0.2765, 0.0232), (-0.2635, 0.0232), (-0.2635, 0)], y=BY, sides=32)] +
                                  [slab(c, 'xy', -0.276, -0.264) for c in knurl(0.0, BY, 0.022, 0.0262, n=12, w=0.0036)],
                                  bevel=0.0009))
    cone = lathe([(-0.29, 0), (-0.29, 0.0112), (-0.2885, 0.0128), (-0.283, 0.0145), (-0.2765, 0.021), (-0.276, 0)], y=BY, sides=32)
    bore = lathe([(-0.3, 0), (-0.3, 0.0038), (-0.284, 0.0038), (-0.284, 0)], y=BY, sides=12)
    add(g, 'nozzle_wzN__blue', hs([cone], cuts=[bore], bevel=0.0, cb=0))
    add(g, 'nozzle_wzN__void', lathe([(-0.2855, 0), (-0.2855, 0.0039), (-0.2835, 0.0039), (-0.2835, 0)], y=BY, sides=12))

    # ---------------------------------------------------------------- THE RESERVOIR (node tank): a clear moulded bottle,
    # taller than the hump so it shows over it, held by two straps, blue end caps, the filler with a ribbed screw cap;
    # the water (node water, the live block) with an air gap above it even when full
    ob = slab(C(rect(-0.0355, 0.0355, 0.046, 0.127, 0.021)), 'xy', -0.19, 0.05)
    ib = slab(C(rect(-0.0325, 0.0325, 0.0542, 0.124, 0.018)), 'xy', -0.186, 0.046)
    add(g, 'tank_wzN__glass', hs([ob], cuts=[ib], bevel=0.0, cb=0))
    for z0, z1 in ((-0.205, -0.183), (0.046, 0.057)):
        add(g, 'tank_wzB__blue', hs([slab(C(rect(-0.038, 0.038, 0.042, 0.131, 0.023)), 'xy', z0, z1)], bevel=0.004, segs=2))
    for zc in (-0.157, -0.025):                 # (clear of the hats: their seat is the tank top at z -0.09)
        band = slab(C(rect(-0.0379, 0.0379, 0.0415, 0.1305, 0.0235)), 'xy', zc - 0.0055, zc + 0.0055)
        hole = slab(C(rect(-0.0352, 0.0352, 0.0463, 0.1267, 0.0208)), 'xy', zc - 0.01, zc + 0.01)
        add(g, 'body_wzB__dark', hs([band], cuts=[hole], bevel=0.0012, cb=0))
    add(g, 'tank_wzB__blue', vlathe([(0.124, 0), (0.124, 0.0095), (0.1298, 0.0095), (0.1298, 0)], z0=0.006, sides=20))
    capbm = hs([vlathe([(0.1295, 0), (0.1295, 0.0128), (0.134, 0.0128), (0.135, 0.0105), (0.1352, 0)], z0=0.006, sides=28)] +
               [slab(c, 'zx', 0.1298, 0.134) for c in knurl(0.006, 0.0, 0.0121, 0.0145, n=12, w=0.0032)], bevel=0.0007)
    add(g, 'tank_wzB__blue', capbm)
    add(g, 'water_wzN__water', slab(C(rect(-0.032, 0.032, WF, 0.112, 0.0155)), 'xy', -0.1855, 0.0455))   # (floor at the live pivot)

    # ---------------------------------------------------------------- THE SIGHTS (node sight): a notch block on the
    # hump, a moulded blade on a wide base on the tank's front cap
    notch = [(-0.012, 0.1185, 0.002), (0.012, 0.1185, 0.002), (0.0105, SY + 0.0068, 0.002), (0.0035, SY + 0.0068), (0.0035, SY),
             (-0.0035, SY), (-0.0035, SY + 0.0068), (-0.0105, SY + 0.0068, 0.002)]
    add(g, 'sight_wzN__dark', hs([slab(C(notch), 'xy', 0.066, 0.094)], bevel=0.0008))
    add(g, 'sight_wzN__blue', hs([slab(C([(-0.205, 0.129), (-0.183, 0.129), (-0.1905, SY, 0.002), (-0.1975, SY, 0.002)]), 'zy',
                                       -0.004, 0.004)], bevel=0.0012))

    # ---------------------------------------------------------------- THE PUMP (node pump): a blue handle with raised
    # finger rings on the pump tube; it slides back on the live track
    prof = [(-0.2455, 0), (-0.2455, 0.019), (-0.2435, 0.0242)]
    for z in (-0.231, -0.219, -0.207, -0.195, -0.183):
        prof += [(z - 0.0026, 0.0242), (z - 0.0014, 0.0262), (z + 0.0014, 0.0262), (z + 0.0026, 0.0242)]
    prof += [(-0.1715, 0.0242), (-0.169, 0.019), (-0.169, 0)]
    add(g, 'pump_wzB__blue', lathe(prof, y=PY, sides=32))

    # ---------------------------------------------------------------- THE GRIP (node grip): dark and round, a finger
    # ridge on its front strap, an overmold wrapping its back; the wide two-finger trigger
    gp = [(0.052, -0.03, 0.004), (0.132, -0.03, 0.004), (0.138, -0.06, 0.03), (0.152, -0.115, 0.03), (0.158, -0.148, 0.016),
          (0.096, -0.16, 0.02), (0.086, -0.128, 0.01), (0.081, -0.114, 0.006), (0.066, -0.101, 0.005), (0.075, -0.088, 0.006),
          (0.064, -0.072, 0.012), (0.054, -0.052, 0.008)]
    add(g, 'grip_wzB__dark', hs([slab(C(gp), 'zy', -0.0275, 0.0275)], bevel=0.012, segs=3))
    om = [(0.098, -0.04, 0.006), (0.1355, -0.04, 0.004), (0.1395, -0.06, 0.03), (0.1535, -0.115, 0.03), (0.1595, -0.148, 0.016),
          (0.108, -0.152, 0.012), (0.096, -0.12, 0.02)]                  # (its back edge 1.5 mm out from the grip's, parallel)
    grooves = [slab(C(rect(0.148, 0.17, yk - 0.002, yk + 0.002)), 'zy', -0.04, 0.04) for yk in (-0.07, -0.09, -0.11)]
    add(g, 'grip_wzN__rubber', hs([slab(C(om), 'zy', -0.029, 0.029)], cuts=grooves, bevel=0.007, segs=2, cb=0))
    add(g, 'trigger_wzN__dark', hs([slab(C([(-0.004, -0.028, 0.0), (0.026, -0.028, 0.0), (0.0245, -0.05, 0, 's'), (0.02, -0.067, 0, 's'), (0.01, -0.0755, 0, 's'),
                                            (0.0, -0.0705, 0, 's'), (-0.005, -0.056, 0, 's'), (-0.0035, -0.04, 0, 's')]), 'zy',
                                         -0.0085, 0.0085)],
                                   bevel=0.003, segs=2))
    return g


BUILD = {'sprayer': sprayer}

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
