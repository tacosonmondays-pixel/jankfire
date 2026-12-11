# THE BIG LASER POINTER MIX (key 'laser'). Owner, 11 Dec 2026: "Do the joke guns in the mix look too" (main: wave 2,
# the gag launchers, each a believable object in the base guns' recipe). A real high-power laser pointer, the torch-style
# kind, clamped in a ring mount on a pistol grip:
#   - the head: bead-blasted aluminium, 1.2x the tube, a flat bezel face round a deep recess, the dark green lens with
#     its lit centre (node `emitter`), cooling fins cut by four deep grooves;
#   - one black rubber grip sleeve (node band, where the left hand wraps);
#   - the tube, anodised (node body), with its plain aluminium push button on top (node button in its collar, node
#     bezel) and the battery gauge on the upper left: a smoked window let into the tube (node meter) with its five
#     LEDs (nodes led0 .. led4);
#   - the tail cap: anodised as the tube, grip grooves, a domed end with a rubber tail switch in a bright bezel; the
#     pocket clip on its collar (node clip), a broad spring arm with a ball foot resting on the tube;
#   - the ring mount: a ring round the tube on a block, a crossbolt through the block (node mount); an AR-style pistol
#     grip with finger bumps, a palm swell and ribbed rubber sides (node grip), its trigger guard and the trigger.
# Colours, two tones and one accent: the plum anodised tube, bare aluminium (head, tail, clip, bolt), black (rubber,
# mount, grip); green only on the lens and the LEDs. No text or logos. Same key, spots, pivots (emitter,
# button, the LEDs) and hat seat as the live model.
# Wrap zones: A (normal) = the tube and the tail cap; B (reverse) = the sleeve, the mount, the grip and guard (the head's
# aluminium stays bare under every wrap, so its fins keep their contrast).
#   blender -b --factory-startup -P tools/roblox/gun_laser.py -- <out_dir>
import bpy, bmesh, sys, os, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import add
from gunkit import P as _P
from gun_solid import live_spots
from gun_m4test import hs                # (the M4's helpers; importing it sets the phone knobs)
from gun_hotsauce import spin

A40 = math.radians(40)
D = Vector((-math.sin(A40), math.cos(A40), 0.0))   # the gauge's outward direction (upper left, as live)
T = Vector((math.cos(A40), math.sin(A40), 0.0))    # across the gauge


def lathe(prof, sides=40, closed=False, deg=50.0):
    """a solid of revolution about the pointer's axis (z through x 0, y 0), exact sides, smooth shaded"""
    bm = K.lathe(prof, sides=sides, closed=closed)
    K._shade(bm, deg)
    return bm


def turn(c, w, prof, sides=16, deg=50.0):
    """a solid of revolution about the axis w through c (weapon frame), profile [(along, radius)], 0 = a pole"""
    c, w = Vector(c), Vector(w).normalized()
    a = Vector((0, 0, 1)) if abs(w.z) < 0.9 else Vector((1, 0, 0))
    u = w.cross(a).normalized(); v = w.cross(u)
    bm = bmesh.new()
    loops = []
    for h, r in prof:
        if r <= 1e-9: loops.append([bm.verts.new(_P(*(c + w * h)))])
        else:
            loops.append([bm.verts.new(_P(*(c + w * h + u * (r * math.cos(2 * math.pi * i / sides)) + v * (r * math.sin(2 * math.pi * i / sides)))))
                          for i in range(sides)])
    for A, B in zip(loops, loops[1:]):
        if len(A) == 1:
            for i in range(sides): bm.faces.new((A[0], B[i], B[(i + 1) % sides]))
        elif len(B) == 1:
            for i in range(sides): bm.faces.new((A[i], A[(i + 1) % sides], B[0]))
        else:
            for i in range(sides): bm.faces.new((A[i], A[(i + 1) % sides], B[(i + 1) % sides], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K._shade(bm, deg)
    return bm


def grooves(zs, r_out, r_in, w):
    """V grooves along a lathe profile: each (z, r_out), (z + w/2, r_in), (z + w, r_out)"""
    out = []
    for z in zs: out += [(z, r_out), (z + w / 2, r_in), (z + w, r_out)]
    return out


def rect(z0, z1, y0, y1, r):
    return [(z0, y0, r), (z1, y0, r), (z1, y1, r), (z0, y1, r)]


def raked(u0, u1, v0, v1, r, cz=0.135, cy=-0.108, rake=-0.3):
    """a rectangle in the live grip's own frame (u fore-aft, v along the handle), as (z, y, r) anchors"""
    s, c = math.sin(rake), math.cos(rake)
    return [(cz + u * c + v * s, cy + v * c - u * s, r) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]


def laser():
    key = 'laser'
    g = K.SolidGun('w_' + key)
    g.slot('body', '5d526b', 'm'); g.rough['body'] = 0.5              # (the anodised tube: a quiet plum, satin)
    g.slot('alu', 'b3b9c1', 's'); g.rough['alu'] = 0.5                # (bead-blasted aluminium)
    g.slot('dark', '25272b', 'p'); g.rough['dark'] = 0.55             # (black polymer: mount, grip, guard, collar)
    g.slot('rubber', '1b1d20', 'r')
    g.slot('window', '0e1012', 'p'); g.rough['window'] = 0.7          # (the gauge's smoked window, near-black and matte)
    g.slot('lens', '1f5a2a', 'p'); g.rough['lens'] = 0.08            # (the dark green lens glass)
    g.slot('glow', '66ff44', 'n')                                      # (the live green: the lens's centre, the LEDs)
    g.spots = live_spots(key)

    # ---------------------------------------------------------------- THE HEAD (node pen): aluminium, 1.2x the tube
    # (a straight head, a flat bezel face round a deep recess, three fat cooling fins, a short shoulder to the sleeve)
    head = [(-0.4045, 0), (-0.4045, 0.0222), (-0.4195, 0.0222), (-0.4195, 0.0455), (-0.4188, 0.0472), (-0.4172, 0.048)]
    for z in (-0.4045, -0.3925, -0.3805, -0.3685):                                         # (the fins between 4 grooves)
        head += [(z, 0.048), (z + 0.001, 0.0435), (z + 0.0045, 0.0435), (z + 0.0055, 0.048)]
    head += [(-0.3565, 0.048), (-0.352, 0.0472), (-0.347, 0.0446), (-0.3425, 0.0422), (-0.3395, 0.0413), (-0.3355, 0.0413),
             (-0.3355, 0.036), (-0.33, 0.036), (-0.33, 0)]
    add(g, 'pen_wzN__alu', lathe(head, sides=32))
    add(g, 'pen_wzN__dark', lathe([(-0.419, 0.0204), (-0.419, 0.0226), (-0.404, 0.0226), (-0.404, 0.0204)],
                                  sides=32, closed=True))                                 # (the lens holder, black)
    # ---------------------------------------------------------------- THE LENS (node emitter): the live pivot on its face
    add(g, 'emitter_wzN__lens', lathe([(-0.4045, 0), (-0.4045, 0.0206), (-0.4072, 0.0206), (-0.4092, 0.0192), (-0.4106, 0.0155),
                                       (-0.4112, 0.009), (-0.4112, 0)], sides=32))       # (dark green glass, a low dome)
    add(g, 'emitter_wzN__glow', lathe([(-0.4122, 0), (-0.4119, 0.0042), (-0.4111, 0.0068), (-0.41, 0.0078), (-0.408, 0.0078),
                                       (-0.408, 0)], sides=24))                           # (the lit centre)
    g.origins['emitter'] = (0.0, 0.0, -0.411)
    # ---------------------------------------------------------------- THE GRIP SLEEVE (node band): black rubber
    band = [(-0.3345, 0), (-0.3345, 0.0398), (-0.3335, 0.0409), (-0.331, 0.0413)]
    band += grooves((-0.3275, -0.2405), 0.0413, 0.0402, 0.003)               # (one continuous sleeve, a fine line at each end)
    band += [(-0.2335, 0.0413), (-0.2315, 0.0406), (-0.2305, 0.0393), (-0.2305, 0)]
    add(g, 'band_wzB__rubber', lathe(band, sides=30))
    # ---------------------------------------------------------------- THE TUBE (node body): anodised
    tube = [(-0.2335, 0), (-0.2335, 0.0392), (-0.232, 0.04)] + grooves((-0.2015,), 0.04, 0.0389, 0.003) \
        + [(0.2585, 0.04), (0.2585, 0)]
    add(g, 'body_wzA__body', lathe(tube, sides=40))
    # ---------------------------------------------------------------- THE TAIL CAP (node pen): anodised as the tube, two
    # grip grooves, a domed end with the rubber tail switch in its bezel
    tail = [(0.2545, 0), (0.2545, 0.0385), (0.2565, 0.0385), (0.2565, 0.0408), (0.2585, 0.0415)]
    tail += grooves((0.272, 0.2835), 0.0415, 0.0396, 0.005)
    tail += [(0.3455, 0.0415), (0.3525, 0.0402), (0.3585, 0.0368), (0.3622, 0.0312), (0.3635, 0.0245),
             (0.3635, 0.0128), (0.3595, 0.0128), (0.3595, 0)]
    add(g, 'pen_wzA__body', lathe(tail, sides=32))
    add(g, 'pen_wzN__alu', lathe([(0.3595, 0.0104), (0.3595, 0.0127), (0.3628, 0.0127), (0.3634, 0.0121), (0.3634, 0.0108),
                                  (0.363, 0.0104)], sides=20, closed=True))           # (the tail switch's bezel ring)
    add(g, 'pen_wzN__rubber', lathe([(0.3595, 0), (0.3595, 0.0102), (0.3634, 0.0102), (0.3648, 0.0094), (0.3659, 0.0074),
                                     (0.3665, 0.0042), (0.3667, 0)], sides=20))        # (the rubber tail switch, a proud matte dome)
    # ---------------------------------------------------------------- THE POCKET CLIP (node clip): on the tail's collar
    collar = lathe([(0.3155, 0.0411), (0.3155, 0.044), (0.3167, 0.0448), (0.3353, 0.0448), (0.3365, 0.044), (0.3365, 0.0411)],
                   sides=30, closed=True)
    arm = K.slab([(0.3365, 0.0425, 0.0), (0.3365, 0.0514, 0.003), (0.19, 0.0514, 0.006), (0.172, 0.0507), (0.1652, 0.048),
                  (0.1636, 0.0448), (0.1662, 0.0412, 0.002), (0.1672, 0.0396, 0.0015), (0.1738, 0.0398, 0.0015), (0.1768, 0.0434),
                  (0.188, 0.0458, 0.004), (0.3155, 0.0458, 0.0), (0.3155, 0.0425, 0.0)], 'zy', -0.0095, 0.0095)
    add(g, 'clip_wzN__alu', hs([collar, arm], bevel=0.0009, cb=0.0))
    # ---------------------------------------------------------------- THE BUTTON (nodes bezel, button): on top
    up = (0.0, 1.0, 0.0)
    add(g, 'bezel_wzN__dark', turn((0, 0, -0.17), up, [(0.034, 0), (0.034, 0.0172), (0.0438, 0.0172), (0.0452, 0.0162),
                                                       (0.0458, 0.0148), (0.0458, 0.0123), (0.0445, 0.0123), (0.0445, 0)], sides=24))
    add(g, 'button_wzN__alu', turn((0, 0, -0.17), up, [(0.043, 0), (0.043, 0.0114), (0.0486, 0.0114), (0.0499, 0.0106),
                                                       (0.0506, 0.0092), (0.0508, 0), ], sides=24))   # (plain aluminium: only the LEDs glow)
    g.origins['button'] = (0.0, 0.0455, -0.17)
    # ---------------------------------------------------------------- THE BATTERY GAUGE (nodes meter, led0 .. led4)
    # (a curved window let into the tube's face 0.5 mm proud, on the live 40 deg plane; its LEDs sunk into it)
    patch = K.slab([(-0.071, -0.0105, 0.004), (0.061, -0.0105, 0.004), (0.061, 0.0105, 0.004), (-0.071, 0.0105, 0.004)], 'zx', 0.03, 0.05)
    core = K.lathe([(-0.08, 0), (-0.08, 0.0396), (0.07, 0.0396), (0.07, 0)], sides=96)
    sleeve = K.lathe([(-0.08, 0.0405), (0.07, 0.0405), (0.07, 0.06), (-0.08, 0.06)], sides=96, closed=True)
    add(g, 'meter_wzN__window', spin(hs([patch], cuts=[core, sleeve], bevel=0.0, cb=0.0), A40))
    for k in range(5):
        z = 0.05 - 0.025 * k
        c = D * 0.0425
        add(g, 'led%d_wzN__glow' % k, turn((D.x * 0.0392, D.y * 0.0392, z), D,
                                           [(0, 0), (0, 0.0042), (0.0016, 0.0042), (0.0027, 0.0035), (0.0034, 0.0023),
                                            (0.0038, 0.0011), (0.0039, 0)], sides=12))
        g.origins['led%d' % k] = (round(c.x, 5), round(c.y, 5), z)
    # ---------------------------------------------------------------- THE RING MOUNT (node mount): black, a crossbolt
    ring = lathe([(0.0716, 0.0396), (0.071, 0.0462), (0.0725, 0.0476), (0.1375, 0.0476), (0.139, 0.0462), (0.1384, 0.0396)],
                 sides=32, closed=True)
    block = K.slab(rect(0.03, 0.148, -0.066, -0.040, 0.006), 'zy', -0.017, 0.017)     # (its top in the ring's wall)
    # (the ring's ends lean 0.6 mm: flat, the union's dissolve makes each one annulus face that triangulates across the bore)
    sock = K.lathe([(-0.0235, 0), (-0.0235, 0.0026), (-0.0195, 0.0026), (-0.0195, 0)], axis='x', y=-0.054, z=0.058, sides=6)
    add(g, 'mount_wzB__dark', hs([ring, block], bevel=0.002, cb=0.0))
    bolt = K.lathe([(-0.0222, 0), (-0.0222, 0.0047), (-0.0216, 0.0058), (-0.016, 0.0058), (-0.016, 0)], axis='x', y=-0.054,
                   z=0.058, sides=16)
    add(g, 'mount_wzN__alu', hs([bolt], cuts=[sock], bevel=0.0, cb=0.0))               # (its socket head, left)
    nut = K.lathe([(0.016, 0), (0.016, 0.0064), (0.0212, 0.0064), (0.0212, 0)], axis='x', y=-0.054, z=0.058, sides=6)
    end = K.lathe([(0.02, 0), (0.02, 0.0028), (0.0226, 0.0028), (0.0232, 0.0022), (0.0232, 0)], axis='x', y=-0.054, z=0.058, sides=16)
    add(g, 'mount_wzN__alu', hs([nut, end], bevel=0.0006, cb=0.0))                     # (its nut and end, right)
    # ---------------------------------------------------------------- THE PISTOL GRIP (node grip): the live grip's rake
    grip = K.slab([(0.0915, -0.05, 0.0), (0.0966, -0.078), (0.1046, -0.094), (0.1074, -0.113), (0.1151, -0.128), (0.1176, -0.146),
                   (0.1294, -0.1745, 0.009), (0.1785, -0.1605, 0.009), (0.1724, -0.135), (0.1655, -0.103), (0.1505, -0.072),
                   (0.1435, -0.05, 0.0)], 'zy', -0.0225, 0.0225)                     # (finger bumps in front, a palm swell)
    add(g, 'grip_wzB__dark', hs([grip], bevel=0.0065, segs=2, cb=0.0))
    for sx in (-1, 1):                                                                # (ribbed rubber either side)
        ns = sorted((sx * 0.0205, sx * 0.0237))
        ribs = [K.slab(raked(-0.0125, 0.0125, v - 0.0026, v + 0.0026, 0.0024, cz=0.137), 'zy', *ns) for v in (-0.036, -0.016, 0.004)]
        add(g, 'grip_wzN__rubber', hs(ribs, bevel=0.0009, cb=0.0))
    # ---------------------------------------------------------------- THE GUARD (node guard) and THE TRIGGER (node trigger)
    add(g, 'guard_wzB__dark', hs([K.slab(rect(0.032, 0.12, -0.1035, -0.052, 0.013), 'zy', -0.009, 0.009)],
                                 cuts=[K.slab(rect(0.048, 0.14, -0.088, -0.04, 0.007), 'zy', -0.02, 0.02)], bevel=0.002, cb=0.0))
    add(g, 'trigger_wzN__dark', hs([K.slab([(0.0695, -0.062, 0.0), (0.0676, -0.071), (0.0688, -0.0795), (0.0732, -0.0862),
                                            (0.0786, -0.0868, 0.0015), (0.078, -0.0822), (0.0758, -0.0772), (0.0752, -0.0705),
                                            (0.077, -0.062, 0.0)], 'zy', -0.0062, 0.0062)], bevel=0.0015, cb=0.0))
    return g


BUILD = {'laser': laser}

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
