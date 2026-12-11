# THE BOLT SNIPER MIX (base Sniper, key 'sniper'). Owner, 11 Dec 2026, on the base guns: "a mix of the two more
# realistic but still in the realms of rivals guns". A real AW-type bolt-action read (a big-bore police/military
# sniper: thumbhole stock, box magazine, heavy free-floated barrel, a ported brake, a long scope on two rings), made
# chunkier and simpler: barrel, scope, rings, turrets, bolt knob, mag and guard 1.3-1.6x, the small screws, pins and
# fine rail slots dropped, softer bevels with crisp edges; clean colour blocks: a satin gunmetal action, barrel and bolt,
# an olive stock in one flat tone, dark scope, rings, rail, brake, mag, guard and bolt knob, a tan accent on the turret
# caps. Fitted to the live sniper's spots (muzzle -1.48, the bore 0.02 high, the scope's eye line 0.1235):
#   - the action (node "body"): flat sides and a round top, the ejection port (right) with the bolt in it, one broad
#     panel on the left (the side first person sees), the scope rail on top with three broad slots;
#   - the heavy barrel (node "barrel") from the action to the ported brake, free-floated in the fore-end's channel;
#   - the bolt (node "bolt"): its body in the action, the shroud behind it, the handle out to the right on a raised stem
#     with a fat dark knob (the bolt's middle kept near the live bolt's, so the skins' bolts and the reload line up);
#   - the box magazine (node "mag") under the action, its middle on the live mag's;
#   - the stock (node "stock", wrap A): a deep flat-sided fore-end round the barrel's channel with a rounded nose, a
#     wide bedding chassis, the teardrop thumbhole and its near-vertical grip with a finger swell, the cheek-piece step, the comb and butt, the
#     rubber pad; the trigger guard and trigger (node "guard");
#   - the scope (node "scope") with its objective bell, the turret saddle (elevation on top, windage right, the big
#     focus wheel left), two rings on the rail; its lenses (node "lens").
# Same key and spots as the live Sniper. Wrap zones: A (normal) = the stock; B (reverse) = the action, barrel and bolt;
# N = the scope, rings, rail, brake, mag, guard, knob, pad and lenses.
#   blender -b --factory-startup -P tools/roblox/gun_awm.py -- <out_dir>
import bpy, bmesh, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import slab, merge, add
from gun_solid import live_spots, rect
from gun_m4test import C, hs, slot8, lathe      # (the M4's helpers; importing it sets the phone knobs)


def ngon(cz, cx, r, n=20):
    """a round outline in the z-x plane (a turret seen from above), n straight sides"""
    return [(cz + r * math.cos(2 * math.pi * i / n), cx + r * math.sin(2 * math.pi * i / n), 0) for i in range(n)]


def awm():
    key = 'sniper'
    g = K.SolidGun('w_' + key)
    g.slot('metal', '5a5f69', 's'); g.rough['metal'] = 0.4
    g.slot('olive', '5d6a4b', 'p'); g.rough['olive'] = 0.62
    g.slot('dark', '26282d', 'p'); g.slot('tan', 'a08c66', 'p'); g.rough['tan'] = 0.55   # (tan: the turret caps only)
    g.slot('glass', '1b2531', 's'); g.rough['glass'] = 0.12
    g.slot('rubber', '18191c', 'r'); g.slot('void', '060708', 'm')
    g.spots = live_spots(key)
    BY, SY = g.spots['muzzle'][1], g.spots['sight'][1]        # the bore 0.02, the scope's eye line 0.1235
    MZ = g.spots['muzzle'][2]                                  # the muzzle -1.48
    RW, RT, RB = 0.046, 0.066, -0.024                           # the action's half width, top, bottom
    RF, RR = -0.30, 0.06                                       # its front and back
    RAIL_T = RT + 0.01                                         # the rail's top

    # ---------------------------------------------------------------- THE ACTION (node body, zone B) AND ITS RAIL
    XS = C([(-RW, RB), (RW, RB), (RW, RT - 0.016), (RW - 0.007, RT - 0.003, 0, 's'), (0.0, RT, 0, 's'),
            (-RW + 0.007, RT - 0.003, 0, 's'), (-RW, RT - 0.016)])
    act = slab(XS, 'xy', RF, RR)
    cuts = [slab(C(rect(-0.10, -0.026, 0.008, 0.054, 0.007)), 'zy', 0.02, 0.08),                   # the ejection port
            slab(slot8(-0.262, -0.128, 0.014, 0.054, 0.007), 'zy', -RW - 0.02, -RW + 0.004)]     # the left panel
    add(g, 'body_wzB__metal', hs([act], cuts=cuts, bevel=0.0045, segs=2, cb=0.0012))
    rail = slab(C([(-0.026, RT - 0.006), (0.026, RT - 0.006), (0.026, RAIL_T - 0.005), (0.022, RAIL_T),
                   (-0.022, RAIL_T), (-0.026, RAIL_T - 0.005)]), 'xy', RF + 0.014, RR - 0.014)
    rcut = [slab(C(rect(z, z + 0.0085, RAIL_T - 0.0055, RAIL_T + 0.01)), 'zy', -0.03, 0.03)
            for z in (-0.18, -0.12, -0.06)]
    add(g, 'body_wzN__dark', hs([rail], cuts=rcut, bevel=0.0018, cb=0.0006))

    # ---------------------------------------------------------------- THE BARREL (heavy, free-floated) AND THE BRAKE
    add(g, 'barrel_wzB__metal', lathe([(RF + 0.01, 0), (RF + 0.01, 0.049), (RF - 0.036, 0.049), (RF - 0.048, 0.046),
                                       (-1.34, 0.046), (-1.34, 0)], y=BY, sides=40))      # (no taper: heavy to the brake)
    brake = lathe([(-1.336, 0), (-1.336, 0.056), (MZ, 0.056), (MZ, 0)], y=BY, sides=32)
    ports = [slab(C(rect(z0, z0 + 0.04, BY - 0.024, BY + 0.024, 0.008)), 'zy', -0.08, 0.08)
             for z0 in (-1.413, -1.465)]
    add(g, 'barrel_wzN__dark', hs([brake], cuts=ports, bevel=0.0045, cb=0.001))
    add(g, 'barrel_wzN__void', lathe([(MZ - 0.0006, 0), (MZ - 0.0006, 0.018), (MZ + 0.004, 0.018), (MZ + 0.004, 0)],
                                     y=BY, sides=24))

    # ---------------------------------------------------------------- THE BOLT (moving: its middle on the live bolt's)
    body = lathe([(-0.09, 0), (-0.09, 0.016), (RR - 0.002, 0.016), (RR - 0.002, 0)], y=BY, sides=16)
    shroud = lathe([(RR - 0.004, 0), (RR - 0.004, 0.025), (0.094, 0.025), (0.106, 0.017), (0.108, 0)], y=BY, sides=32)
    stem = slab(C([(0.006, BY + 0.016), (0.034, BY + 0.016, 0.007), (0.11, 0.016, 0.007), (0.11, -0.006),
                   (0.096, -0.006), (0.006, BY - 0.012)]), 'xy', 0.06, 0.082)
    add(g, 'bolt_wzB__metal', body); add(g, 'bolt_wzB__metal', shroud)      # (clean bodies, overlapping: no booleans)
    add(g, 'bolt_wzB__metal', hs([stem], bevel=0.0024))
    # (out right on its metal stem, a dark knob: a bolt handle, not another turret cap; its reach keeps the bolt's
    #  middle near every skin's bolt)
    add(g, 'bolt_wzN__dark', lathe([(0.1, 0), (0.1, 0.019), (0.108, 0.024), (0.143, 0.024), (0.15, 0.0175),
                                    (0.15, 0)], y=0.004, z=0.071, axis='x', sides=32))
    g.origins['bolt'] = (0.0, BY, 0.009)

    # ---------------------------------------------------------------- THE MAGAZINE (moving: its middle on the live mag's)
    # (its middle 0.1 high: within reach of every skin's mag, the cue's too)
    box = slab(C([(-0.2275, 0.002), (-0.1005, 0.002), (-0.1025, -0.194, 0.004), (-0.2255, -0.194, 0.004)]), 'zy', -0.031, 0.031)
    plate = slab(C(rect(-0.232, -0.096, -0.205, -0.186, 0.006)), 'zy', -0.0345, 0.0345)
    mcut = [slab(slot8(-0.212, -0.116, -0.178, -0.118, 0.008), 'zy', *sorted((s * 0.0275, s * 0.05))) for s in (1, -1)]
    # (the box cut on its own, the floorplate its own body over it: cutting the union lost the plate, 11 Dec)
    add(g, 'mag_wzN__dark', hs([box], cuts=mcut, bevel=0.0036, cb=0.0008))
    add(g, 'mag_wzN__dark', hs([plate], bevel=0.0036))
    g.origins['mag'] = (0.0, -0.04, -0.164)

    # ---------------------------------------------------------------- THE STOCK (olive, wrap A): bedding fore-end + thumbhole
    # (its fore-end top under the barrel, a clear gap: the barrel floats; the bed rises round the action)
    # (a deep flat-sided fore-end: its top up beside the barrel, which floats in a channel; its bottom near the hand)
    bed = slab(C([(-0.866, -0.005, 0.012), (RF - 0.014, 0.0), (RF + 0.006, -0.012, 0.006), (0.07, -0.012, 0.008),
                  (0.07, -0.1, 0.016), (-0.25, -0.104, 0.014), (-0.858, -0.092, 0.022), (-0.878, -0.05, 0, 's')]),
               'zy', -0.056, 0.056)
    # (narrowing to the tip, and a little more round the nose)
    taper = lambda z: (1.0 - 0.08 * min(1.0, max(0.0, RF - z) / 0.56)) * (1.0 - 0.05 * min(1.0, max(0.0, -0.82 - z) / 0.06))
    for v in bed.verts: v.co.x *= taper(v.co.z)                 # (narrowing to the tip)
    tol = K.CURVE_TOL; K.CURVE_TOL = 0.0007
    rear = slab(C([(0.04, -0.012), (0.115, -0.012), (0.165, 0.048, 0, 's'), (0.235, 0.082, 0.02), (0.555, 0.082, 0.008), (0.57, 0.072),
                   (0.57, -0.2, 0.01), (0.5, -0.212, 0.02), (0.2, -0.2, 0.016), (0.112, -0.214, 0.012), (0.1, -0.174, 0, 's'),
                   (0.081, -0.147, 0, 's'), (0.098, -0.122, 0, 's'), (0.083, -0.1, 0.008), (0.04, -0.1)]), 'zy', -0.038, 0.038)
    # (the thumbhole a teardrop: its top sloping down to a tight corner behind the grip, its back a full round)
    hole = slab(C([(0.19, -0.03, 0.007), (0.205, -0.09, 0, 's'), (0.222, -0.152, 0.02), (0.355, -0.152, 0.02),
                   (0.405, -0.118, 0, 's'), (0.42, -0.06, 0, 's'), (0.405, -0.005, 0, 's'), (0.355, 0.03, 0.02)]),
                'zy', -0.05, 0.05)
    cheek = slab(C([(0.235, 0.07), (0.53, 0.07), (0.53, 0.097, 0.008), (0.262, 0.097, 0.012)]), 'zy', -0.032, 0.032)
    K.CURVE_TOL = tol
    for v in rear.verts:                                        # (the butt a little broader)
        if v.co.z > 0.3: v.co.x *= 1.0 + 0.1 * min(1.0, (v.co.z - 0.3) / 0.2)
    channel = lathe([(-0.9, 0), (-0.9, 0.05), (RF + 0.008, 0.05), (RF + 0.008, 0)], y=BY, sides=32)
    relief = slab(C(rect(0.05, 0.095, -0.022, 0.03, 0.006)), 'zy', 0.03, 0.08)          # (for the bolt handle)
    fpan = [slab(slot8(-0.77, -0.35, -0.084, -0.022, 0.011), 'zy', *sorted((s * 0.0485, s * 0.1))) for s in (1, -1)]
    for b in fpan:                                              # (the panels follow the taper: one depth all along)
        for v in b.verts: v.co.x *= taper(v.co.z)
    add(g, 'stock_wzA__olive', hs([bed, rear, cheek], cuts=[channel, relief] + fpan, through=[hole], bevel=0.0095, segs=2,
                                  cb=0.0015))
    pad = slab(C([(0.565, 0.076, 0.006), (0.594, 0.076, 0.008), (0.597, -0.066, 0, 's'), (0.594, -0.208, 0.008),
                  (0.565, -0.208, 0.006)]), 'zy', -0.0425, 0.0425)
    add(g, 'stock_wzN__rubber', hs([pad], bevel=0.0055))

    # ---------------------------------------------------------------- THE TRIGGER GUARD AND TRIGGER (node guard)
    gout = slab(C([(-0.046, -0.094), (0.096, -0.094), (0.103, -0.18, 0.015), (-0.026, -0.18, 0.026)]), 'zy', -0.0195, 0.0195)
    ghole = slab(C(rect(-0.017, 0.078, -0.157, -0.09, 0.015)), 'zy', -0.03, 0.03)
    add(g, 'guard_wzN__dark', hs([gout], cuts=[ghole], bevel=0.0026, cb=0.0008))
    trig = slab(C([(0.026, -0.097), (0.042, -0.097), (0.047, -0.116, 0, 's'), (0.056, -0.139, 0.003), (0.044, -0.137, 0, 's'),
                   (0.032, -0.116, 0, 's')]), 'zy', -0.0072, 0.0072)
    add(g, 'guard_wzN__metal', hs([trig], bevel=0.0012))

    # ---------------------------------------------------------------- THE SCOPE (node scope), ITS LENSES, TURRETS, RINGS
    TR = 0.036                                                  # the scope tube's radius
    add(g, 'scope_wzN__dark', lathe([(-0.514, 0), (-0.514, 0.0445), (-0.53, 0.0445), (-0.53, 0.054),
                                     (-0.435, 0.054), (-0.385, TR), (0.03, TR), (0.075, 0.044), (0.161, 0.044),
                                     (0.161, 0.037), (0.155, 0.037), (0.155, 0)], y=SY, sides=40))
    add(g, 'lens_wzN__glass', lathe([(-0.5148, 0), (-0.5148, 0.0444), (-0.5136, 0.0444), (-0.5136, 0)], y=SY, sides=40))
    add(g, 'lens_wzN__glass', lathe([(0.1543, 0), (0.1543, 0.0369), (0.1556, 0.0369), (0.1556, 0)], y=SY, sides=32))
    TZ = -0.13                                                  # the turrets' line
    saddle = slab(C(rect(-0.042, 0.042, SY - 0.04, SY + 0.04, 0.014)), 'xy', TZ - 0.048, TZ + 0.048)
    elev = slab(C(ngon(TZ, 0.0, 0.025, 16)), 'zx', SY + 0.032, SY + 0.06)
    wind = lathe([(0.034, 0), (0.034, 0.022), (0.056, 0.022), (0.056, 0)], y=SY, z=TZ, axis='x', sides=32)
    focus = lathe([(-0.034, 0), (-0.034, 0.03), (-0.052, 0.03), (-0.052, 0)], y=SY, z=TZ, axis='x', sides=32)
    rings = []
    for rz in (-0.235, 0.0):
        rings.append(lathe([(rz - 0.024, TR - 0.0003), (rz - 0.024, TR + 0.012), (rz + 0.024, TR + 0.012),
                            (rz + 0.024, TR - 0.0003)], y=SY, sides=32, closed=True))
        rings.append(slab(C([(-0.034, RAIL_T - 0.006), (0.034, RAIL_T - 0.006), (0.032, SY - TR + 0.006, 0.006),
                             (-0.032, SY - TR + 0.006, 0.006)]), 'xy', rz - 0.026, rz + 0.026))
    # (each its own clean body, overlapping the tube: no booleans, so no slivers and far fewer triangles)
    add(g, 'scope_wzN__dark', hs([saddle], bevel=0.0028))
    add(g, 'scope_wzN__dark', hs([elev], bevel=0.0024))
    for b in [wind, focus] + rings[0::2]: add(g, 'scope_wzN__dark', b)
    for b in rings[1::2]: add(g, 'scope_wzN__dark', hs([b], bevel=0.0024))
    add(g, 'scope_wzN__tan', hs([slab(C(ngon(TZ, 0.0, 0.0335, 16)), 'zx', SY + 0.058, SY + 0.076)], bevel=0.0035))
    add(g, 'scope_wzN__tan', lathe([(0.054, 0), (0.054, 0.0295), (0.071, 0.0295), (0.0725, 0.025), (0.0725, 0)],
                                   y=SY, z=TZ, axis='x', sides=32))
    add(g, 'scope_wzN__tan', lathe([(-0.05, 0), (-0.05, 0.037), (-0.068, 0.037), (-0.0695, 0.032), (-0.0695, 0)],
                                   y=SY, z=TZ, axis='x', sides=32))
    return g


BUILD = {'awm': awm}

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
