# THE BOWLING BALL LAUNCHER MIX (key 'bowling'). Owner, 11 Dec 2026: "Do the joke guns in the mix look too" (main: wave
# 2, the gag launchers, each a believable object in the base guns' recipe). A spring spigot launcher, shoulder fired,
# loaded with a bowling ball, its body a bowling pin:
#   - the loaded ball (node `ball`: the live ball and pivot, rolled 40 degrees on the barrel's axis so its three finger
#     holes face up and out to the shooter's side) in a steel cup (node body): a shell lofted round the ball's lower half,
#     4 mm off it, a rolled bead along both top edges, its rim falling to the front, a lightening slot each side, its back
#     let into a dished bulkhead with a cast collar and a bolted flange;
#   - the spring tube behind it (node body), painted pin ivory: straight between two black clamp bands (a flat top rib
#     between them, the hats' seat), then a bowling pin's shoulder, neck (two blue stripes) and head (the shoulder
#     rest); the sights on brackets off the left of the bands (a post between ears, a peep ring: the ball blocks the
#     line over the top); a cocking lever down the right (a boss on the back band, a flat arm, a rubber knob);
#   - the trigger housing under the pin's neck (its back rising under the head, a recess each side), a rubber pistol
#     grip with finger grooves (node grip), the guard, the trigger; a rubber fore grip on a clamp block (node fore).
# Colours, two tones and one accent: pin ivory paint, black steel and rubber (the cup bare steel); the ball's blue is the
# accent, on the pin's two stripes too. No text or logos. Same key, nodes, spots and ball pivot as the live model; the
# hat seat is the rib's top at live's z (y 0.076: live's was the pin's belly at 0.106).
# Wrap zones: A (normal) = the tube; B (reverse) = the cradle, bands, housing, lever, grips, guard; N = the ball, the
# stripes, sights, trigger.
# (judges 11 Dec: round 1 an olive tube with a flat trough read "a military launcher with a ball stuck on" and "a
# dustpan"; round 2, the pin body and the cup: all four GO; then the polish: warmer ivory, slots for holes, the housing)
#   blender -b --factory-startup -P tools/roblox/gun_bowling.py -- <out_dir>
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import add
from gun_solid import live_spots
from gun_m4test import hs              # (the M4's helpers; importing it sets the phone knobs)
from gun_laser import rect
from gun_chicken import box, torus
from gun_batch_d import bowling_ball, BALL_C, BALL_R, BALL_Z
from gun_batch_c import BLACK
from gun_melee import catmull

RT = 0.068                               # the spring tube's radius (its crest is the hats' seat)
ZB = -0.37                               # the bulkhead's back face
GZ, GY, GR = 0.026, -0.11, -0.25         # the pistol grip's hand point and rake (live's grip spot)
FZ, FY, FR = -0.255, -0.146, 0.1         # the fore grip's hand point and rake (live's fore spot)
I3 = ((1, 0, 0), (0, 1, 0), (0, 0, 1))


def lathe(prof, sides=32, closed=False, deg=50.0, **kw):
    bm = K.lathe(prof, sides=sides, closed=closed, **kw)
    K._shade(bm, deg)
    return bm


def obj_bm(o):
    """an artist_kit object (its verts already in the Blender frame) as a bmesh; the object is removed"""
    bm = bmesh.new(); bm.from_mesh(o.data)
    me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    return bm


def tidy(before):
    """remove the scratch solids a live helper left in the scene (an export resets the scene, but the in-process
       previews, hat_preview's say, would draw them)"""
    for o in [o for o in bpy.data.objects if o.name not in before]:
        me = o.data if o.type == 'MESH' else None
        bpy.data.objects.remove(o)
        if me is not None and me.users == 0: bpy.data.meshes.remove(me)


def raked(cz, cy, rk):
    s, c = math.sin(rk), math.cos(rk)
    return lambda u, v: (cz + u * c + v * s, cy + v * c - u * s)


def keep(bm, pred):
    """a copy of bm holding only the faces whose middle passes pred(file z)"""
    b = bm.copy()
    bmesh.ops.delete(b, geom=[f for f in b.faces if not pred(-f.calc_center_median().y)], context='FACES')
    return b


def arc(r, a0, a1, n):
    return [(r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), r * math.sin(math.radians(a0 + (a1 - a0) * k / n)), 0.0)
            for k in range(n + 1)]


def band(r0, r1, z0, z1, n=13, ycut=-0.035):
    """an arc band under the axis, open above y ycut (one closed outline: a cut ring left nothing)"""
    a1, a0 = math.degrees(math.asin(-ycut / r1)), math.degrees(math.asin(-ycut / r0))
    return K.slab(arc(r1, -a1, -180 + a1, n) + arc(r0, -180 + a0, -a0, n), 'xy', z0, z1)


def cup(z_back, z_front, yc_back, yc_front, R0, R1, rb=0.006, n=12, st=10):
    """the cradle: a shell R0..R1 round the ball's centre under the axis, open above a rim that falls from yc_back to
       yc_front, a rolled bead (rb) along both top edges; one loft of C sections, its two ends capped"""
    bm = bmesh.new(); rings = []
    rm, beads = (R0 + R1) / 2, [225 - 27 * k for k in range(11)]
    for i in range(st + 1):
        z = z_back + (z_front - z_back) * i / st
        dz = z - BALL_Z
        ro, ri, rmm = [math.sqrt(R * R - dz * dz) for R in (R1, R0, rm)]
        yc = yc_back + (yc_front - yc_back) * i / st
        xm, yl = math.sqrt(rmm * rmm - yc * yc), yc - 0.7 * rb
        ao, ai = math.degrees(math.asin(-yl / ro)), math.degrees(math.asin(-yl / ri))
        pts = [p[:2] for p in arc(ro, -ao, -180 + ao, n)]
        pts += [(-xm + rb * math.cos(math.radians(a)), yc + rb * math.sin(math.radians(a))) for a in beads]
        pts += [p[:2] for p in arc(ri, -180 + ai, -ai, n)]
        pts += [(xm + rb * math.cos(math.radians(a)), yc + rb * math.sin(math.radians(a))) for a in beads]
        rings.append([bm.verts.new(K._P(x, y, z)) for x, y in pts])
    m = len(rings[0])
    for A, B in zip(rings, rings[1:]):
        for i in range(m): bm.faces.new((A[i], A[(i + 1) % m], B[(i + 1) % m], B[i]))
    bm.faces.new(rings[0]); bm.faces.new(list(reversed(rings[-1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # (its bent quads split the same way both sides: left alone, one side's folds left slivers where a slot cut them)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) == 4], quad_method='BEAUTY')
    return bm


# the tube's side profile from the back band (z, r): a bowling pin's shoulder, neck and head (live's pin, its head the
# shoulder rest); its two stripes on the neck
PIN_BACK = [(-0.125, RT), (-0.1, 0.0672), (-0.075, 0.0635), (-0.05, 0.0575), (-0.025, 0.0505), (0.0, 0.0455), (0.022, 0.0435),
            (0.047, 0.046), (0.073, 0.0505), (0.091, 0.0522), (0.108, 0.0495), (0.123, 0.0405), (0.1345, 0.0235), (0.1385, 0.0)]
STRIPES = ((-0.032, -0.019), (-0.011, 0.002))


def tube_profile():
    prof = [(z, r) for z, r in catmull(PIN_BACK, n=2)]
    for ab in STRIPES:
        for ze in ab:
            for (z0, r0), (z1, r1) in zip(prof, prof[1:]):
                if z0 < ze < z1:
                    prof.append((ze, r0 + (r1 - r0) * (ze - z0) / (z1 - z0))); break
    prof = sorted(prof)
    out = []
    for z, r in prof:
        if out and math.hypot(z - out[-1][0], r - out[-1][1]) < 0.0065 and not any(abs(z - e) < 1e-6 for ab in STRIPES for e in ab): continue
        out.append((z, r))
    if out[-1][0] < 0.1385: out.append((0.1385, 0.0))
    return [(ZB - 0.004, 0.0), (ZB - 0.004, RT)] + out


def bowling():
    key = 'bowling'
    g = K.SolidGun('w_' + key)
    g.slot('body', 'd6ccb4', 'p'); g.rough['body'] = 0.55             # (the tube: a warm lacquered pin ivory)
    g.slot('dark', '26282c', 'p'); g.rough['dark'] = 0.5              # (black steel: bulkhead, bands, housing, sights)
    g.slot('metal', '5b5f66', 'p'); g.rough['metal'] = 0.35           # (the cradle: bare steel)
    g.slot('rubber', '1b1d20', 'r')                                    # (grips, the lever's knob)
    g.slot('ball', BALL_C, 'p'); g.rough['ball'] = 0.25               # (the bowling ball and the pin's stripes: the accent)
    g.slot('black', BLACK, 'p')                                        # (its finger holes)
    g.spots = live_spots(key)

    # ---------------------------------------------------------------- THE CRADLE (node body): a dished bulkhead, a cup
    dish = [(-0.5 + math.sqrt(0.1125 ** 2 - r * r), r) for r in (0.08, 0.065, 0.045, 0.022)]
    bulk = lathe([(ZB, 0), (ZB, 0.092), (-0.4215, 0.092), (-0.4215, 0.083)] + dish + [(-0.3875, 0)], sides=28)
    collar = lathe([(ZB + 0.001, 0), (ZB + 0.001, 0.09), (ZB + 0.01, 0.088), (ZB + 0.034, RT + 0.002), (ZB + 0.034, 0)], sides=28)
    add(g, 'body_wzB__dark', hs([bulk, collar], bevel=0.0035, segs=2, cb=0.0))
    add(g, 'body_wzB__dark', hs([band(0.09, 0.126, -0.4215, -0.404, 10)], bevel=0.0025, segs=2, cb=0.0))   # (the flange)
    for a in (-150, -120, -90, -60, -30):                              # (its bolts)
        x, y = 0.112 * math.cos(math.radians(a)), 0.112 * math.sin(math.radians(a))
        add(g, 'body_wzB__dark', lathe([(-0.4205, 0), (-0.4205, 0.0055), (-0.4265, 0.0055), (-0.428, 0.0038), (-0.428, 0)],
                                       x=x, y=y, sides=6, start=math.radians(a)))
    # the cup round the ball's lower half (4 mm off it, 8 mm wall, a rolled bead on each top edge), its back end into the
    # bulkhead's dish, its rim falling to the front; a lightening slot through each side
    holes = [K.slab(rect(-0.5407, -0.4613, -0.0991, -0.0857, 0.0063), 'zy', min(sx * 0.015, sx * 0.16), max(sx * 0.015, sx * 0.16))
             for sx in (-1, 1)]                     # (a slot a side, not round: round ones read as more finger holes; a
                                                    # cutter a side, its inner end in the hollow)
    add(g, 'body_wzB__metal', hs([cup(-0.41, -0.578, -0.05, -0.08, BALL_R + 0.006, BALL_R + 0.014, n=11, st=8)], cuts=holes,
                                 bevel=0.002, segs=1, cb=0.0))

    # ---------------------------------------------------------------- THE SPRING TUBE (node body): its back a pin's neck
    tube = lathe(tube_profile(), sides=26)
    in_stripe = lambda z: any(a < z < b for a, b in STRIPES)
    add(g, 'body_wzA__body', keep(tube, lambda z: not in_stripe(z))); add(g, 'body_wzN__ball', keep(tube, in_stripe))
    tube.free()
    # a flat rib welded along the top between the bands (the hats' seat)
    add(g, 'body_wzA__body', hs([K.slab(rect(-0.323, -0.133, RT - 0.008, RT + 0.008, 0.004), 'zy', -0.0125, 0.0125)], bevel=0.003, segs=2, cb=0.0))
    for z in (-0.336, -0.12):                                          # (the clamp bands)
        add(g, 'body_wzB__dark', lathe([(z - 0.011, RT - 0.002), (z - 0.011, RT + 0.0032), (z + 0.011, RT + 0.0032),
                                        (z + 0.011, RT - 0.002)], sides=24, closed=True))
    # the cocking lever down the right side: a pivot boss on the back band, a flat arm forward to a rubber knob
    add(g, 'body_wzB__dark', lathe([(RT - 0.004, 0), (RT - 0.004, 0.016), (RT + 0.012, 0.014), (RT + 0.012, 0)],
                                   axis='x', y=-0.004, z=-0.12, sides=12))
    arm = [(-0.108, -0.015, 0.005), (-0.13, -0.015, 0.0), (-0.312, -0.0075, 0.004), (-0.312, 0.0085, 0.004), (-0.13, 0.0085, 0.0),
           (-0.108, 0.0085, 0.005)]                                    # (sharp joins: rounded ones crossed on the thin arm)
    add(g, 'body_wzB__dark', hs([K.slab(arm, 'zy', RT + 0.0075, RT + 0.0165)], bevel=0.002, cb=0.0))
    add(g, 'body_wzB__rubber', lathe([(RT + 0.012, 0), (RT + 0.012, 0.0105), (RT + 0.026, 0.0115), (RT + 0.034, 0.008), (RT + 0.036, 0)],
                                     axis='x', y=0.001, z=-0.302, sides=12))
    # the sights on brackets off the left of the bands: the front a post between ears, the rear a peep ring
    add(g, 'body_wzN__dark', hs([K.slab([(-0.349, 0.012, 0.004), (-0.323, 0.012, 0.004), (-0.327, 0.088, 0.003),
                                         (-0.345, 0.088, 0.003)], 'zy', -0.078, -0.066)], bevel=0.002, cb=0.0))
    add(g, 'body_wzN__dark', hs([K.slab([(-0.139, 0.012, 0.004), (-0.101, 0.012, 0.004), (-0.107, 0.09, 0.004),
                                         (-0.133, 0.09, 0.004)], 'zy', -0.08, -0.064)], bevel=0.002, cb=0.0))
    add(g, 'body_wzN__dark', hs([K.slab([(-0.346, 0.086, 0.0), (-0.326, 0.086, 0.0), (-0.329, 0.104, 0.002), (-0.343, 0.104, 0.002)],
                                        'zy', -0.0805, -0.0635)],
                                cuts=[K.slab(rect(-0.35, -0.32, 0.093, 0.11, 0.0), 'zy', -0.0755, -0.0685)], bevel=0.0012, cb=0.0005))
    add(g, 'body_wzN__dark', hs([K.slab(rect(-0.3395, -0.3325, 0.086, 0.1, 0.0015), 'zy', -0.0735, -0.0705)], bevel=0.0008, cb=0.0))
    add(g, 'body_wzN__dark', torus((-0.072, 0.101, -0.12), (0, 0, 1), 0.0125, 0.0055, n=20, m=8))

    # ---------------------------------------------------------------- THE TRIGGER HOUSING, THE GRIP, THE GUARD, THE TRIGGER
    # (its back rising under the pin's neck and head; a recess let into each side)
    housing = [(-0.075, -0.05, 0.0), (-0.075, -0.1, 0.01), (0.045, -0.1, 0.012), (0.068, -0.068, 0.01), (0.068, -0.03, 0.0)]
    add(g, 'body_wzB__dark', hs([K.slab(housing, 'zy', -0.026, 0.026)],
                                cuts=[K.slab(rect(-0.062, 0.022, -0.09, -0.071, 0.005), 'zy', sx * 0.022, sx * 0.03) if sx > 0 else
                                      K.slab(rect(-0.062, 0.022, -0.09, -0.071, 0.005), 'zy', -0.03, -0.022) for sx in (-1, 1)],
                                bevel=0.005, segs=2, cb=0.0015))
    gr = raked(GZ, GY, GR)
    grip = [gr(-0.022, 0.05) + (0.0,), gr(0.025, 0.05) + (0.0,), gr(0.024, 0.032) + (0.004,), gr(0.027, -0.012),
            gr(0.026, -0.05), gr(0.023, -0.07) + (0.008,), gr(-0.021, -0.07) + (0.008,),
            gr(-0.0235, -0.056) + (0.003,), gr(-0.0185, -0.042) + (0.006,), gr(-0.0235, -0.028) + (0.003,),
            gr(-0.0185, -0.0145) + (0.006,), gr(-0.0235, -0.001) + (0.003,), gr(-0.0185, 0.0125) + (0.006,),
            gr(-0.023, 0.026) + (0.003,)]
    add(g, 'grip_wzB__rubber', hs([K.slab(grip, 'zy', -0.019, 0.019)], bevel=0.006, segs=2, cb=0.0))
    cap = [gr(-0.0225, -0.066) + (0.0,), gr(0.0245, -0.066) + (0.0,), gr(0.0245, -0.077) + (0.004,), gr(-0.0225, -0.077) + (0.004,)]
    add(g, 'grip_wzB__dark', hs([K.slab(cap, 'zy', -0.0205, 0.0205)], bevel=0.0025, cb=0.0))
    add(g, 'grip_wzB__dark', hs([K.slab(rect(-0.05, 0.02, -0.145, -0.09, 0.017), 'zy', -0.012, 0.012)],
                                cuts=[K.slab(rect(-0.036, 0.06, -0.13, -0.07, 0.01), 'zy', -0.02, 0.02)], bevel=0.003, segs=2, cb=0.0))
    blade = [(-0.0578, -0.04, 0.0), (-0.0598, -0.05), (-0.059, -0.06), (-0.0552, -0.0695), (-0.049, -0.0703, 0.0015),
             (-0.0494, -0.0655), (-0.051, -0.0595), (-0.051, -0.05), (-0.0493, -0.04, 0.0)]
    blade = [((p[0] + 0.0542) * 1.7 - 0.012, p[1] - 0.057) + tuple(p[2:]) for p in blade]   # (the Tennis Launcher's blade)
    add(g, 'trigger_wzN__dark', hs([K.slab(blade, 'zy', -0.0095, 0.0095)], bevel=0.0022, cb=0.0))

    # ---------------------------------------------------------------- THE FORE GRIP (node fore): rubber, on a clamp block
    add(g, 'fore_wzB__dark', hs([K.slab(rect(FZ - 0.036, FZ + 0.036, -0.088, -0.05, 0.007), 'zy', -0.024, 0.024)],
                                bevel=0.004, segs=2, cb=0.0))
    fr = raked(FZ, FY, FR)
    fore = [fr(-0.02, 0.07) + (0.0,), fr(0.021, 0.07) + (0.0,), fr(0.022, 0.0), fr(0.02, -0.05) + (0.008,),
            fr(-0.018, -0.05) + (0.008,), fr(-0.0215, -0.036) + (0.003,), fr(-0.0165, -0.022) + (0.006,),
            fr(-0.0215, -0.008) + (0.003,), fr(-0.0165, 0.006) + (0.006,), fr(-0.0215, 0.02) + (0.003,),
            fr(-0.0165, 0.034) + (0.006,), fr(-0.021, 0.048) + (0.003,)]
    add(g, 'fore_wzB__rubber', hs([K.slab(fore, 'zy', -0.019, 0.019)], bevel=0.006, segs=2, cb=0.0))

    # ---------------------------------------------------------------- THE LOADED BALL (node ball): live's, origin at its centre
    before = set(o.name for o in bpy.data.objects)
    shell, holes = bowling_ball((0.0, 0.0, BALL_Z))
    for pc, o in (('ball_wzN__ball', shell), ('ball_wzN__black', holes)):
        bm = obj_bm(o)                                                  # (rolled 40 degrees on its axis: the holes face up
        bmesh.ops.rotate(bm, verts=bm.verts, cent=K._P(0.0, 0.0, BALL_Z), matrix=Matrix.Rotation(math.radians(-40), 3, 'Y'))
        add(g, pc, bm)                                                  # and out to the shooter's side)
    tidy(before)
    g.origins['ball'] = (0.0, 0.0, BALL_Z)
    g.hat = ((0.0, RT + 0.008, -0.207), 0.09)                          # (the top rib at live's z)
    return g


BUILD = {'bowling': bowling}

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
