# THE PEEL SHOOTER MIX (key 'banana'). Owner, 11 Dec 2026: "Do the joke guns in the mix look too" (main: wave 2, the
# gag launchers, each a believable object in the base guns' recipe). A real compact polymer submachine gun whose
# "banana magazine" is a real hand of bananas:
#   - the upper (node body): a sage polymer receiver with chamfered top edges, the charging handle's slot and knob on
#     the left, an open ejection port on the right (the bolt inside, a case deflector behind it); the handguard a bold
#     step down and in from it, three slots a side (dark inside), a short rail on its front;
#   - the black lower (node body): the flared magazine well, two dark takedown pins, a dark selector paddle on the left;
#   - the four-prong flash hider on the barrel's stub (node muzzle): its prongs open like a peel;
#   - iron sights (node sight): a notch block on the deck, a post between two ears at the front;
#   - a rubber pistol grip with finger grooves (node grip), the guard, the trigger;
#   - a folding skeleton stock on its hinge with a slim rounded rubber butt pad (node stock);
#   - the magazine (node mag, the live pivot): a dark-metal clip showing below the well's lip and a hand of three ripe
#     bananas hanging from their crown: five-faced fingers, green-brown stalks, dark tips, fused into one moulded hand.
# Colours, two tones and one accent: a muted sage upper, black polymer and rubber, dark metal; the bananas are the
# accent. No text or logos. Same key, nodes, spots, mag pivot and hat meta as the live model (the game seats the hats
# on the receiver's flat top between the sights, hat_spots.json z -0.08: nothing stands there).
# Wrap zones: A (normal) = the upper; B (reverse) = the lower, the well, the rail, the grip, the guard, the stock, the
# clip; N = the bananas, sights, muzzle, trigger, pins, selector, bolt, slot floors.
#   blender -b --factory-startup -P tools/roblox/gun_banana.py -- <out_dir>
import bpy, bmesh, sys, os, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import add
from gunkit import P as _P
from gun_solid import live_spots
from gun_m4test import hs, radial_slot   # (the M4's helpers; importing it sets the phone knobs)
from gun_laser import rect
from gun_chicken import box
from gun_batch_c import sweep, blob, TIPC
from gun_melee import catmull
from artist_kit import cyl
import sdf_kit as SDF

GZ, GY, GR = 0.098, -0.094, -0.25        # the pistol grip's hand point and rake (as live)
XU, XL = 0.031, 0.033                    # the receiver's and the lower's half widths
XH = XU - 0.004                          # the handguard's half width (a bold step in from the receiver)
TOP = 0.05                               # the receiver's flat top (the hats' seat)
HT = TOP - 0.004                         # the handguard's top (a step down)
I3 = ((1, 0, 0), (0, 1, 0), (0, 0, 1))


def lathe(prof, sides=24, closed=False, deg=50.0, **kw):
    bm = K.lathe(prof, sides=sides, closed=closed, **kw)
    K._shade(bm, deg)
    return bm


def obj_bm(o):
    """an artist_kit object (its verts already in the Blender frame) as a bmesh; the object is removed"""
    bm = bmesh.new(); bm.from_mesh(o.data)
    me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    return bm


def banana_parts(spine2, x0, x1, r=0.0188, n=20, stations=16, neck=3):
    """one banana along a side-view curve [(z, y)] (stalk end first) from x0 to x1 across, as gun_batch_c.banana_solid
       (fat in the middle, thin at both ends) but with a real banana's five flat faces (a rounded pentagon); neck > 0
       splits off the stalk end as its own solid (they share a station; a fuse joins them), neck 0 keeps one solid.
       returns (neck, body, stalk point, stalk direction, tip point, tip direction)"""
    pts = catmull(spine2, n=6)
    L = [0.0]
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + (Vector(b) - Vector(a)).length)
    out, rad = [], []
    for k in range(stations):
        s = L[-1] * k / (stations - 1)
        i = max(0, min(len(L) - 2, next((j for j in range(len(L) - 1) if L[j + 1] >= s), len(L) - 2)))
        f = (s - L[i]) / max(L[i + 1] - L[i], 1e-9)
        z, y = Vector(pts[i]).lerp(Vector(pts[i + 1]), f)
        u = k / (stations - 1)
        out.append((x0 + (x1 - x0) * u, y, z))
        rad.append(max(0.0035, r * math.sin(math.pi * (0.06 + 0.88 * u)) ** 0.55))
    nk = sweep(out[:neck + 1], rad[:neck + 1], n=n, ridge=0.09, ridges=5) if neck else None
    bd = sweep(out[max(neck - 1, 0):], rad[max(neck - 1, 0):], n=n, ridge=0.09, ridges=5)
    return (nk, bd, Vector(out[0]), (Vector(out[0]) - Vector(out[1])).normalized(), Vector(out[-1]),
            (Vector(out[-1]) - Vector(out[-2])).normalized())


def banana():
    key = 'banana'
    g = K.SolidGun('w_' + key)
    g.slot('body', '5d6553', 'p'); g.rough['body'] = 0.55             # (the muted sage polymer upper)
    g.slot('dark', '2a2c30', 'p'); g.rough['dark'] = 0.55             # (black polymer: lower, well, clip, stock, sights)
    g.slot('rubber', '1b1d20', 'r')                                    # (grip, butt pad)
    g.slot('metal', '3b3e43', 'm'); g.rough['metal'] = 0.45           # (barrel stub, flash hider, pins, selector, slot floors)
    g.slot('bolt', '5f656d', 's'); g.rough['bolt'] = 0.4              # (the bolt in the ejection port)
    g.slot('void', '060708', 'm')                                      # (the bore, the port's floor)
    g.slot('nana', 'f2c840', 'p'); g.rough['nana'] = 0.6              # (the bananas, ripe: the accent)
    g.slot('stalk', '66652f', 'r'); g.slot('tip', TIPC, 'r')         # (green-brown stalks and crown; dark tips)
    g.spots = live_spots(key)

    # ---------------------------------------------------------------- THE UPPER (node body)
    recv = [(-0.136, -0.006, 0.0), (0.15, -0.006, 0.0), (0.15, TOP, 0.006), (-0.136, TOP, 0.002)]
    # the handguard: a step down and in from the receiver, its underside rising a little to the front, the front chamfered
    guard = [(-0.292, -0.024, 0.006), (-0.124, -0.03, 0.0), (-0.124, HT, 0.0), (-0.282, HT, 0.006), (-0.292, 0.034, 0.004)]
    deflector = K.slab(rect(0.05, 0.066, 0.017, 0.036, 0.004), 'zy', XU - 0.003, XU + 0.0035)   # (behind the port)
    rcuts, gcuts = [], []
    for sx in (-1, 1):
        # the chamfers along the top edges, 5 mm, the receiver's and the handguard's each their own
        for c, top, z0, z1, cuts in ((XU, TOP, -0.14, 0.16, rcuts), (XH, HT, -0.30, -0.11, gcuts)):
            tri = [(sx * (c - 0.015), top + 0.01, 0.0), (sx * (c + 0.01), top + 0.01, 0.0), (sx * (c + 0.01), top - 0.015, 0.0)]
            cuts.append(K.slab(tri, 'xy', z0, z1))
        # three slots a side on the handguard (M-LOK-like), 7 mm deep, dark metal inside
        for z0, z1 in ((-0.262, -0.232), (-0.222, -0.192), (-0.182, -0.152)):
            gcuts.append(K.slab(rect(z0, z1, -0.0135, -0.0015, 0.0045), 'zy', *sorted((sx * (XH - 0.007), sx * (XH + 0.01)))))
            add(g, 'body_wzN__metal', box((sx * (XH - 0.0067), -0.0075, (z0 + z1) / 2), I3, (0.0006, 0.0047, (z1 - z0) / 2 - 0.002)))
    rcuts.append(K.slab(rect(-0.112, -0.034, 0.021, 0.033, 0.005), 'zy', -XU - 0.01, -XU + 0.0045))   # (the charging slot)
    rcuts.append(K.slab(rect(-0.03, 0.046, 0.011, 0.036, 0.004), 'zy', XU - 0.009, XU + 0.01))        # (the ejection port)
    # (two solids: the handguard's back end seats 12 mm into the receiver, as a real one does)
    add(g, 'body_wzA__body', hs([K.slab(recv, 'zy', -XU, XU), deflector], cuts=rcuts, bevel=0.0045, segs=2, cb=0.0008))
    add(g, 'body_wzA__body', hs([K.slab(guard, 'zy', -XH, XH)], cuts=gcuts, bevel=0.0045, segs=2, cb=0.0008))
    # in the port: its dark floor, the bolt (its face chamfered, the extractor's notch in its top)
    add(g, 'body_wzN__void', box((XU - 0.0087, 0.0235, 0.008), I3, (0.0006, 0.0107, 0.036)))
    bolt = [(-0.0252, 0.0192, 0.0), (-0.0215, 0.0156, 0.0), (0.0165, 0.0156, 0.0), (0.0165, 0.0316, 0.0), (-0.012, 0.0316, 0.0),
            (-0.012, 0.0286, 0.0), (-0.0175, 0.0286, 0.0), (-0.0175, 0.0316, 0.0), (-0.0215, 0.0316, 0.0), (-0.0252, 0.028, 0.0)]
    add(g, 'body_wzN__bolt', hs([K.slab(bolt, 'zy', XU - 0.0095, XU - 0.0035)], bevel=0.0008, cb=0.0))
    add(g, 'body_wzB__dark', lathe([(-XU + 0.004, 0), (-XU + 0.004, 0.0068), (-XU - 0.012, 0.0068), (-XU - 0.0155, 0.0052),
                                    (-XU - 0.0155, 0)], axis='x', y=0.027, z=-0.1, sides=12))         # (the charging knob)
    # a short rail on the handguard's front, three chunky ribs (clear of the hats' brims: the game seats them at z -0.08)
    add(g, 'body_wzB__dark', hs([K.slab(rect(-0.246, -0.176, HT - 0.002, HT + 0.0055, 0.0015), 'zy', -0.0115, 0.0115)],
                                bevel=0.0014, cb=0.0))
    for k in range(3):
        add(g, 'body_wzB__dark', box((0.0, HT + 0.0075, -0.237 + 0.026 * k), I3, (0.0125, 0.0025, 0.0058)))

    # ---------------------------------------------------------------- THE LOWER (node body): black polymer
    lower = [(-0.13, -0.004, 0.0), (0.166, -0.004, 0.0), (0.166, -0.027, 0.012), (0.142, -0.047, 0.008), (-0.003, -0.047, 0.004),
             (-0.092, -0.047, 0.004), (-0.13, -0.03, 0.01)]
    add(g, 'body_wzB__dark', hs([K.slab(lower, 'zy', -XL, XL)], bevel=0.004, segs=2, cb=0.0))
    well = hs([K.slab(rect(-0.087, -0.004, -0.058, -0.03, 0.006), 'zy', -0.0465, 0.0465)],
              cuts=[K.slab(rect(-0.0815, -0.0095, -0.07, -0.036, 0.004), 'zy', -0.0428, 0.0428)], bevel=0.003, segs=2, cb=0.0)
    add(g, 'body_wzB__dark', well)                                     # (the flared magazine well, open below)
    for z in (-0.112, 0.15):                                           # (the takedown pins: dark)
        add(g, 'body_wzN__metal', K.lathe([(-XL + 0.003, 0), (-XL + 0.003, 0.0052), (-XL - 0.0022, 0.0046), (-XL - 0.0026, 0)],
                                          axis='x', y=-0.021, z=z, sides=10))
    # the selector on the left: a low dark hub and a flat paddle pointing back
    add(g, 'body_wzN__metal', K.lathe([(-XL + 0.002, 0), (-XL + 0.002, 0.0072), (-XL - 0.0018, 0.0068), (-XL - 0.0022, 0)],
                                      axis='x', y=-0.019, z=0.062, sides=12))
    a = math.radians(-18)
    add(g, 'body_wzN__metal', box((-XL - 0.0016, -0.019 + 0.012 * math.sin(a), 0.062 + 0.012 * math.cos(a)),
                                  ((1, 0, 0), (0, math.cos(a), -math.sin(a)), (0, math.sin(a), math.cos(a))), (0.0016, 0.0045, 0.0125)))

    # ---------------------------------------------------------------- THE MUZZLE (node muzzle): the barrel's stub, a four-prong hider
    add(g, 'muzzle_wzN__metal', lathe([(-0.288, 0), (-0.288, 0.0128), (-0.321, 0.0128), (-0.321, 0)], sides=16))
    hider = lathe([(-0.3155, 0), (-0.3155, 0.0165), (-0.3205, 0.0212), (-0.3595, 0.0212), (-0.3625, 0.0188), (-0.3625, 0)], sides=20)
    slots = [radial_slot(-0.37, -0.3355, ang, 0.008, 0.03, 0.0062, 0.0) for ang in (45, 135, 225, 315)]
    bore = lathe([(-0.37, 0), (-0.37, 0.0112), (-0.333, 0.0112), (-0.333, 0)], sides=16)
    add(g, 'muzzle_wzN__metal', hs([hider], cuts=slots + [bore], bevel=0.0012, cb=0.0006))
    add(g, 'muzzle_wzN__void', lathe([(-0.3336, 0), (-0.3336, 0.0109), (-0.3326, 0.0109), (-0.3326, 0)], sides=12))

    # ---------------------------------------------------------------- THE SIGHTS (node sight)
    rear = hs([K.slab(rect(0.066, 0.079, TOP - 0.004, 0.0745, 0.003), 'zy', -0.016, 0.016)],
              cuts=[K.slab([(0.06, 0.0665, 0.0), (0.085, 0.0665, 0.0), (0.085, 0.09, 0.0), (0.06, 0.09, 0.0)], 'zy', -0.0034, 0.0034)],
              bevel=0.0016, cb=0.0005)
    add(g, 'sight_wzN__dark', rear)
    add(g, 'sight_wzN__dark', hs([K.slab(rect(-0.283, -0.253, HT - 0.004, 0.058, 0.003), 'zy', -0.0125, 0.0125)], bevel=0.0016, cb=0.0))
    for sx in (-1, 1):
        add(g, 'sight_wzN__dark', hs([K.slab([(-0.276, 0.056, 0.0), (-0.26, 0.056, 0.0), (-0.262, 0.0775, 0.002), (-0.274, 0.0775, 0.002)],
                                             'zy', *sorted((sx * 0.0072, sx * 0.0122)))], bevel=0.0012, cb=0.0))
    add(g, 'sight_wzN__dark', hs([K.slab([(-0.272, 0.056, 0.0), (-0.264, 0.056, 0.0), (-0.2655, 0.068, 0.0), (-0.2705, 0.068, 0.0)],
                                         'zy', -0.0024, 0.0024)], bevel=0.0008, cb=0.0))

    # ---------------------------------------------------------------- THE GRIP, THE GUARD, THE TRIGGER
    s, c = math.sin(GR), math.cos(GR)
    def gr(u, v): return (GZ + u * c + v * s, GY + v * c - u * s)
    grip = [gr(-0.022, 0.06) + (0.0,), gr(0.024, 0.06) + (0.0,), gr(0.023, 0.04) + (0.004,), gr(0.0262, -0.008),
            gr(0.025, -0.046), gr(0.022, -0.064) + (0.007,), gr(-0.02, -0.064) + (0.007,),
            gr(-0.0225, -0.051) + (0.003,), gr(-0.0178, -0.0375) + (0.006,), gr(-0.0225, -0.024) + (0.003,),
            gr(-0.0178, -0.0105) + (0.006,), gr(-0.0225, 0.003) + (0.003,), gr(-0.0178, 0.0165) + (0.006,),
            gr(-0.022, 0.03) + (0.003,)]
    add(g, 'grip_wzB__rubber', hs([K.slab(grip, 'zy', -0.0175, 0.0175)], bevel=0.0055, segs=2, cb=0.0))
    cap = [gr(-0.0215, -0.06) + (0.0,), gr(0.0235, -0.06) + (0.0,), gr(0.0235, -0.0705) + (0.004,), gr(-0.0215, -0.0705) + (0.004,)]
    add(g, 'grip_wzB__dark', hs([K.slab(cap, 'zy', -0.019, 0.019)], bevel=0.0025, cb=0.0))
    add(g, 'guard_wzB__dark', hs([K.slab(rect(-0.013, 0.074, -0.096, -0.04, 0.017), 'zy', -0.012, 0.012)],
                                 cuts=[K.slab(rect(0.006, 0.09, -0.0745, -0.03, 0.01), 'zy', -0.02, 0.02)], bevel=0.003, segs=2, cb=0.0))
    blade = [(-0.0578, -0.04, 0.0), (-0.0598, -0.05), (-0.059, -0.06), (-0.0552, -0.0695), (-0.049, -0.0703, 0.0015),
             (-0.0494, -0.0655), (-0.051, -0.0595), (-0.051, -0.05), (-0.0493, -0.04, 0.0)]
    blade = [((p[0] + 0.0542) * 1.6 + 0.034, p[1] - 0.003) + tuple(p[2:]) for p in blade]   # (the Tennis Launcher's blade)
    add(g, 'trigger_wzN__dark', hs([K.slab(blade, 'zy', -0.0085, 0.0085)], bevel=0.002, cb=0.0))

    # ---------------------------------------------------------------- THE STOCK (node stock): a folding skeleton on its hinge
    add(g, 'stock_wzB__dark', hs([K.slab(rect(0.158, 0.18, -0.03, 0.024, 0.005), 'zy', -0.02, 0.02)], bevel=0.003, cb=0.0))
    add(g, 'stock_wzB__dark', K.lathe([(-0.025, 0), (-0.025, 0.0085), (0.025, 0.0085), (0.025, 0)], axis='x', y=0.0, z=0.17, sides=12))
    add(g, 'stock_wzB__dark', K.lathe([(-0.0215, 0), (-0.0215, 0.0098), (-0.0195, 0.0098), (-0.0195, 0)], axis='x', y=0.0, z=0.17, sides=12))
    frame = [(0.172, 0.026, 0.006), (0.216, 0.026, 0.008), (0.216, -0.068, 0.008), (0.172, -0.034, 0.006)]
    hole = [(0.184, 0.013, 0.004), (0.203, 0.013, 0.005), (0.203, -0.048, 0.005), (0.184, -0.03, 0.004)]
    add(g, 'stock_wzB__dark', hs([K.slab(frame, 'zy', -0.016, 0.016)], cuts=[K.slab(hole, 'zy', -0.03, 0.03)], bevel=0.004, segs=2, cb=0.0))
    # the butt pad: one slim rubber pad, its back a little convex, the toe angled
    pad = [(0.212, 0.026, 0.006), (0.221, 0.027, 0.006), (0.2262, 0.0), (0.2255, -0.04), (0.219, -0.071, 0.007), (0.212, -0.07, 0.004)]
    add(g, 'stock_wzB__rubber', hs([K.slab(pad, 'zy', -0.0165, 0.0165)], bevel=0.006, segs=2, cb=0.0))

    # ---------------------------------------------------------------- THE MAGAZINE (node mag): the clip and a hand of bananas
    # the clip (dark metal, a shade off the well's black) shows a band below the well's lip; the bananas hang from their crown under it
    add(g, 'mag_wzB__metal', hs([K.slab(rect(-0.078, -0.012, -0.072, -0.034, 0.006), 'zy', -0.041, 0.041)], bevel=0.003, segs=2, cb=0.0))
    add(g, 'mag_wzN__stalk', obj_bm(blob((0.0, -0.077, -0.046), 0.011, u=14, v=8, scale=(2.0, 0.55, 1.15))))   # (the crown)
    for x0, x1, dz in ((-0.021, -0.036, 0.006), (0.0, 0.0, -0.004), (0.021, 0.036, 0.006)):
        nk, bd, s0, sd, t1, td = banana_parts([(-0.046 + dz, -0.084), (-0.057 + dz, -0.126), (-0.082 + dz, -0.178), (-0.124 + dz, -0.224)],
                                              x0, x1, neck=0)
        add(g, 'mag_wzN__nana', obj_bm(bd))
        add(g, 'mag_wzN__stalk', obj_bm(cyl(0.0068, tuple(s0 - sd * 0.004), tuple(s0 + sd * 0.016), sides=10, r2=0.0058)))
        add(g, 'mag_wzN__tip', obj_bm(blob(tuple(t1 - td * 0.001), 0.0048, u=10, v=6)))
    g.origins['mag'] = (0.0, -0.13, -0.078)
    g.hat = ((0.0, TOP, 0.115), 0.1)                                   # (the live meta, unchanged)
    # ONE HAND OF BANANAS (as live, 18 Nov: the owner's "stuck-together shapes look AI-made"): the bananas, their necks,
    # stalks, crown and dark tips fused into one moulded hand (smoothed once only: the five faces stay)
    SDF.fuse(g, [(('mag_wzN', 'nana'), 0, None, None, 0.004), (('mag_wzN', 'stalk'), 0.004, None, None, 0.003),
                 (('mag_wzN', 'tip'), 0.002)],
             h=0.001, tris=2400, name='bananas', smooth=1)
    return g


BUILD = {'banana': banana}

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
