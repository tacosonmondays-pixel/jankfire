# THE AK (base Assault Rifle, key 'ar'): main, 11 Dec 2026: the base guns as ACTUAL guns, one at a time, same recipe
# as the M4. Then the owner on the real builds: "I want a mix of the two more realistic but still in the realms of
# rivals guns..": the MIX (this build): the real AKM's silhouette and its key parts, chunkier (thin parts about 1.5x,
# the mag, sights and brake a touch big), fewer and bigger details (no rivets, screws, loops or vent holes), soft round
# bevels with crisp edges; clean colour blocks: a gunmetal receiver, lighter warm wood in one flat tone, a dark mag with
# the live AR's olive on its floorplate. At the game's chunky scale (about 1.38 x real):
#   - the receiver with its mag-well dimple, the ejection port, the long selector and the charging handle on the right
#     (the handle and the carrier seen in the port are node "charge"); the two big pins;
#   - the ribbed dust cover and the spring's button;
#   - the rear sight block and leaf; the gas tube under the upper handguard, the gas block, the cleaning rod;
#   - the tall front sight, its round post between two ears (12 Dec, round 2: the real AK picture); the slant brake;
#   - the lower handguard with its grooves and bands, the grip, the stock with its drop, the buttplate;
#   - the curved ribbed magazine (node "mag").
# Same key and spots as the live AR. The mag's middle within a few mm of the live base's; the charging handle where an
# AK's is (right, over the mag): the skins' charge pivots get contract notes (each piece moves on its own weld).
# (The fully real build: git 0a193e27.)
# Wrap zones: A (normal) = receiver, dust cover, mag; B (reverse) = the wood; N = barrel, gas parts, sights, brake,
# rod, pins, selector, handle, bands, guard, buttplate, the mag's olive floorplate.
# Paint: the wood wants kind 'r' (weapon_paint: big wood is 'r'), set by guns-remodel with the upload.
#   blender -b --factory-startup -P tools/roblox/gun_ak.py -- <out_dir>
import bpy, bmesh, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import slab, merge, add
from gun_solid import live_spots, rect
from gun_m4test import C, hs, slot8, pin, lathe       # (the M4's helpers; importing it sets the phone knobs)


def taper(bm, z0, z1, k0, k1):
    """widen a part along z (x scaled from k0 at z0 to k1 at z1): a stock that grows toward the butt"""
    for v in bm.verts:
        t = min(1.0, max(0.0, (v.co.z - z0) / (z1 - z0)))
        v.co.x *= k0 + (k1 - k0) * t
    return bm


def ak():
    key = 'ar'
    g = K.SolidGun('w_' + key)
    # (satin gunmetal, a lighter warm walnut in one flat tone, a dark mag with the live AR's olive on its floorplate)
    g.slot('metal', '575c66', 's'); g.rough['metal'] = 0.4
    g.slot('wood', '9a6c4a', 'r'); g.rough['wood'] = 0.58
    g.slot('mag', '2a2c31', 'p'); g.slot('olive', '5d6842', 'p')
    g.slot('void', '08090a', 'm')
    g.spots = live_spots(key)
    SY, BY = g.spots['sight'][1], g.spots['muzzle'][1]        # the aim line 0.114, the bore 0.015
    RW = 0.0245                                                # the receiver's half width
    RT, RB = 0.03, -0.042                                      # its top edge (under the cover) and bottom
    FZ, RZ = -0.225, 0.125                                     # its front and back
    CT = 0.067                                                 # the dust cover's crown
    GY = 0.047                                                 # the gas tube's line

    # ---------------------------------------------------------------- THE RECEIVER (node body, zone A)
    rec = slab(C([(FZ, RT), (RZ, RT), (RZ, RB, 0.006), (FZ + 0.016, RB, 0.006), (FZ, RB + 0.016)]), 'zy', -RW, RW)
    well = slab(C(rect(-0.159, -0.046, RB - 0.01, RB + 0.012)), 'zy', -0.0225, 0.0225)       # where the mag goes in
    cuts = [well]
    for s in (1, -1):     # the AKM's dimple over the mag well, both sides
        cuts.append(slab(slot8(-0.146, -0.07, -0.03, 0.006, 0.012), 'zy', *sorted((s * (RW - 0.0045), s * 0.05))))
    cuts.append(slab(slot8(-0.15, -0.064, 0.001, RT + 0.004, 0.004), 'zy', RW - 0.0045, RW + 0.02))   # the ejection port
    add(g, 'body_wzA__metal', hs([rec], cuts=cuts, bevel=0.0066, cb=0.0016))

    def cover_xs(e=0.0):
        w = RW + 0.0012 + e
        return C([(-w, RT - 0.004), (w, RT - 0.004), (w, RT + 0.013), (0.021 + e, RT + 0.025, 0, 's'),
                  (0.012 + e, CT - 0.003 + e, 0, 's'), (0.0, CT + e, 0, 's'), (-0.012 - e, CT - 0.003 + e, 0, 's'),
                  (-0.021 - e, RT + 0.025, 0, 's'), (-w, RT + 0.013)])
    cov = slab(cover_xs(), 'xy', -0.196, RZ + 0.004)
    ribs = [slab(cover_xs(0.0024), 'xy', z, z + 0.011) for z in (0.016, 0.05, 0.084)]
    add(g, 'body_wzA__metal', hs([cov] + ribs, bevel=0.003))
    add(g, 'body_wzN__metal', lathe([(RZ - 0.004, 0), (RZ - 0.004, 0.0078), (RZ + 0.012, 0.0078), (RZ + 0.017, 0.0055),
                                     (RZ + 0.017, 0)], y=RT + 0.013, sides=12))      # the spring's button
    # the selector (right): a pivot boss at the back, the long blade forward along the top, its finger tab
    blade = slab(C([(0.108, 0.002, 0.007), (0.092, 0.022), (-0.058, 0.03), (-0.066, 0.025, 0.003), (-0.064, 0.014),
                    (-0.05, 0.014), (0.085, 0.0085), (0.104, -0.01, 0.005)]), 'zy', RW - 0.0005, RW + 0.0042)
    boss = lathe([(RW - 0.001, 0), (RW - 0.001, 0.011), (RW + 0.006, 0.011), (RW + 0.006, 0)], y=0.001, z=0.1, axis='x', sides=16)
    add(g, 'body_wzN__metal', hs([blade], bevel=0.0014))
    add(g, 'body_wzN__metal', merge([boss], bevel=0.0))

    # ---------------------------------------------------------------- THE CHARGING HANDLE + CARRIER (node "charge")
    carrier = slab(C(rect(-0.149, -0.065, 0.002, RT + 0.002)), 'zy', RW - 0.0048, RW - 0.0018)
    knob = lathe([(RW - 0.004, 0), (RW - 0.004, 0.0078), (RW + 0.014, 0.0078), (RW + 0.019, 0.0128),
                  (RW + 0.035, 0.0128), (RW + 0.039, 0.0095), (RW + 0.039, 0)], y=0.02, z=-0.142, axis='x', sides=16)
    add(g, 'charge_wzN__metal', hs([carrier], bevel=0.0012))
    add(g, 'charge_wzN__metal', merge([knob], bevel=0.0))
    g.origins['charge'] = (RW + 0.01, 0.02, -0.142)

    # ---------------------------------------------------------------- THE REAR SIGHT (block + leaf)
    rsb = slab(C([(-0.264, 0.018), (-0.168, 0.018), (-0.168, 0.088, 0.006), (-0.175, 0.098, 0.004), (-0.238, 0.1),
                  (-0.254, 0.096, 0.006), (-0.264, 0.074, 0.006)]), 'zy', -0.022, 0.022)
    add(g, 'sight_wzN__metal', hs([rsb], bevel=0.0036))
    leaf = slab(C([(-0.25, 0.098), (-0.166, 0.098), (-0.166, 0.109, 0.002), (-0.25, 0.1065, 0.002)]), 'zy', -0.0165, 0.0165)
    # (12 Dec 2026, see-through aiming: the notch plate's ears top out AT the aim line; the slider stays under it.
    # Round 2, the real AK: a U notch 4 mm deep, 0.36 of the plate wide (not 0.3: the front sight's ears have to fit
    # inside it), so the post shows between its two ears, the AK's crown, light between each)
    notch = slab(C([(-0.182, 0.1), (-0.164, 0.1), (-0.164, SY, 0.0015), (-0.182, SY, 0.0015)]), 'zy', -0.0215, 0.0215)
    vcut = slab(C([(-0.0078, SY + 0.02), (-0.0078, SY - 0.004, 0.002), (0.0078, SY - 0.004, 0.002), (0.0078, SY + 0.02)]),
                'xy', -0.19, -0.16)
    slider = slab(C(rect(-0.23, -0.206, 0.1, 0.1085, 0.003)), 'zy', -0.019, 0.019)
    add(g, 'sight_wzN__metal', hs([leaf, notch, slider], cuts=[vcut], bevel=0.0016, cb=0))

    # ---------------------------------------------------------------- THE BARREL, GAS TUBE AND BLOCK, CLEANING ROD
    add(g, 'barrel_wzN__metal', lathe([(FZ + 0.01, 0), (FZ + 0.01, 0.0245), (-0.69, 0.0245), (-0.69, 0)], y=BY, sides=20))
    add(g, 'barrel_wzN__metal', lathe([(-0.255, 0), (-0.255, 0.0205), (-0.445, 0.0205), (-0.445, 0)], y=GY + 0.003, sides=20))
    gb = slab(C([(-0.428, BY - 0.029), (-0.476, BY - 0.029), (-0.476, GY + 0.008, 0.009), (-0.46, GY + 0.024, 0.009),
                 (-0.428, GY + 0.024, 0.006)]), 'zy', -0.0272, 0.0272)
    add(g, 'barrel_wzN__metal', hs([gb], bevel=0.0032, segs=2))
    add(g, 'barrel_wzN__metal', lathe([(-0.418, 0), (-0.418, 0.0095), (-0.62, 0.0095), (-0.62, 0.0115), (-0.646, 0.0115),
                                       (-0.646, 0)], y=BY - 0.029, sides=12))      # the cleaning rod, its head in the lug

    # ---------------------------------------------------------------- THE FRONT SIGHT (tall, raked, its ears)
    F0, F1 = -0.63, -0.682
    fring = lathe([(F0, 0), (F0, 0.0305), (F1, 0.0305), (F1, 0)], y=BY, sides=16)
    tower = slab(C([(F0, BY + 0.012), (F1, BY + 0.012), (F1 + 0.005, 0.09), (F0 - 0.018, 0.09)]), 'zy', -0.0228, 0.0228)
    # (round 2, the real AK: two slim ears 1 mm over the post's tip, 2.5 post widths apart, so aimed they stand inside
    # the rear's U either side of the post, light between and outside them; apart from the tower: thin, a softer bevel)
    ears = slab(C([(-0.017, 0.08), (0.017, 0.08), (0.017, SY + 0.001, 0.0018), (0.012, SY + 0.001, 0.0012), (0.012, 0.099),
                   (-0.012, 0.099), (-0.012, SY + 0.001, 0.0012), (-0.017, SY + 0.001, 0.0018)]), 'xy', F0 - 0.016, F1 + 0.007)
    lug = slab(C([(F0 - 0.004, BY - 0.02), (F1, BY - 0.02), (F1, BY - 0.045, 0.006), (F0 - 0.012, BY - 0.04, 0.006)]),
               'zy', -0.0095, 0.0095)
    add(g, 'fsight_wzN__metal', hs([fring, tower, lug], bevel=0.0034))
    add(g, 'fsight_wzN__metal', hs([ears], bevel=0.0015))
    FM = (F0 + F1) / 2 - 0.004
    add(g, 'fsight_wzN__metal', hs([slab(C([(FM - 0.0058, 0.088), (FM + 0.0058, 0.088), (FM + 0.0034, SY),
                                            (FM - 0.0034, SY)]), 'zy', -0.0048, 0.0048)], bevel=0.0008))

    # ---------------------------------------------------------------- THE SLANT BRAKE (longer underneath)
    comp = lathe([(F1 + 0.002, 0), (F1 + 0.002, 0.031), (-0.737, 0.031), (-0.737, 0)], y=BY, sides=20)
    slant = slab(C([(-0.723, BY + 0.045), (-0.77, BY + 0.045), (-0.77, BY - 0.045), (-0.7385, BY - 0.045)]), 'zy', -0.045, 0.045)
    cbore = lathe([(-0.77, 0), (-0.77, 0.0135), (-0.7, 0.0135), (-0.7, 0)], y=BY, sides=12)
    add(g, 'muzzle_wzN__metal', hs([comp], cuts=[slant, cbore], bevel=0.0032, cb=0))

    # ---------------------------------------------------------------- THE HANDGUARDS (wood, node fore, zone B)
    up = slab(C([(-0.0225, 0.03), (0.0225, 0.03), (0.0262, 0.053, 0, 's'), (0.0195, 0.075, 0, 's'), (0.0, 0.084, 0, 's'),
                 (-0.0195, 0.075, 0, 's'), (-0.0262, 0.053, 0, 's')]), 'xy', -0.405, -0.256)
    add(g, 'fore_wzB__wood', hs([up], bevel=0.0058))
    lo_xs = C([(-0.0255, 0.021), (0.0255, 0.021), (0.027, 0.004, 0, 's'), (0.036, -0.019, 0, 's'), (0.0255, -0.036),
               (-0.0255, -0.036), (-0.036, -0.019, 0, 's'), (-0.027, 0.006, 0, 's')])
    lowr = taper(slab(lo_xs, 'xy', -0.412, -0.24), -0.33, -0.404, 1.0, 1.14)     # (the AKM's flared front end)
    lrib = []
    for s in (1, -1):    # two proud ribs along each side
        for y, w in ((0.002, 0.0282), (-0.017, 0.0352)):
            lrib.append(taper(slab(slot8(-0.388, -0.262, y - 0.0045, y + 0.0045, 0.0038), 'zy',
                                   *sorted((s * (w - 0.005), s * (w + 0.0062)))), -0.33, -0.404, 1.0, 1.14))     # (with the flare)
    add(g, 'fore_wzB__wood', hs([lowr] + lrib, bevel=0.0048, cb=0))
    for z0, z1 in ((-0.244, -0.224), (-0.428, -0.408)):       # the retainer bands
        add(g, 'fore_wzN__metal', hs([slab(C([(-0.0275, 0.025), (0.0275, 0.025), (0.0318, -0.016, 0, 's'), (0.026, -0.038),
                                              (-0.026, -0.038), (-0.0318, -0.016, 0, 's')]), 'xy', z0, z1)], bevel=0.002))

    # ---------------------------------------------------------------- THE GRIP (wood, its swell)
    Gp = [(0.026, -0.034), (0.088, -0.034), (0.091, -0.05, 0.005), (0.139, -0.176, 0.01), (0.13, -0.191, 0.008),
          (0.082, -0.191, 0.01), (0.07, -0.15, 0, 's'), (0.054, -0.11, 0, 's'), (0.043, -0.08, 0, 's'),
          (0.034, -0.055, 0, 's')]
    grip = slab(C(Gp), 'zy', -0.0235, 0.0235)
    for v in grip.verts:     # (a slight belly: fullest at mid height)
        t = min(1.0, max(0.0, (-0.034 - v.co.y) / 0.157)); v.co.x *= 1.0 + 0.1 * math.sin(math.pi * t)
    add(g, 'grip_wzB__wood', hs([grip], bevel=0.0062, segs=2))

    # ---------------------------------------------------------------- THE TRIGGER GUARD, PADDLE, TRIGGER
    tg = slab(C([(-0.049, RB + 0.004), (0.051, RB + 0.004), (0.051, -0.063), (0.037, -0.0895, 0.01), (-0.049, -0.0895, 0.012)]),
              'zy', -0.0138, 0.0138)
    thole = slab(C([(-0.035, RB + 0.004), (0.032, RB + 0.004), (0.032, -0.064), (0.026, -0.0722, 0.005),
                    (-0.035, -0.0722, 0.006)]), 'zy', -0.03, 0.03)
    add(g, 'guard_wzN__metal', hs([tg], cuts=[thole], bevel=0.0034))
    add(g, 'guard_wzN__metal', hs([slab(C([(-0.054, RB + 0.003), (-0.044, RB + 0.003), (-0.044, -0.072, 0.003),
                                           (-0.049, -0.086, 0.004), (-0.058, -0.087, 0.003), (-0.058, -0.079, 0.002),
                                           (-0.054, -0.074)]), 'zy', -0.0145, 0.0145)], bevel=0.0016))   # the mag catch
    add(g, 'guard_wzN__metal', hs([slab(C([(-0.009, RB + 0.004), (0.007, RB + 0.004), (0.01, -0.056, 0, 's'),
                                           (0.004, -0.067, 0.004), (-0.005, -0.067, 0.0035), (-0.003, -0.056, 0, 's')]),
                                       'zy', -0.0068, 0.0068)], bevel=0.0016))  # the trigger

    # ---------------------------------------------------------------- THE STOCK (wood, its drop) + BUTTPLATE
    ST = [(RZ - 0.004, RT - 0.003), (0.46, -0.034, 0.008), (0.46, -0.198, 0.008), (0.17, -0.072, 0, 's'),
          (RZ - 0.004, -0.046, 0.005)]
    stock = taper(slab(C(ST), 'zy', -0.0245, 0.0245), RZ, 0.46, 1.0, 1.32)     # (slim at the wrist)
    def top(z): return RT - 0.003 - 0.18 * (z - RZ + 0.004)
    def bot(z): return -0.072 - 0.434 * (z - 0.17)
    pcut = []
    for s in (1, -1):    # one broad shallow panel on each flat side, following the taper
        pz0, pz1, m = 0.222, 0.428, 0.025
        pcut.append(taper(slab(C([(pz0, top(pz0) - m, 0.012), (pz1, top(pz1) - m, 0.012), (pz1, bot(pz1) + m, 0.012),
                                  (pz0, bot(pz0) + m, 0.012)]), 'zy', *sorted((s * 0.0223, s * 0.07))), RZ, 0.46, 1.0, 1.32))
    add(g, 'stock_wzB__wood', hs([stock], cuts=pcut, bevel=0.018, segs=3, cb=0))
    bp = taper(slab(C([(0.455, -0.03, 0.01), (0.478, -0.031, 0.01), (0.478, -0.202, 0.01), (0.455, -0.202, 0.01)]),
                    'zy', -0.0252, 0.0252), 0.455, 0.478, 1.3, 1.3)
    add(g, 'stock_wzN__metal', hs([bp], bevel=0.0034))

    # ---------------------------------------------------------------- THE MAGAZINE (node "mag", zone A): curved, olive
    MW = 0.0248
    R, TH, W = 0.62, 0.5, 0.096
    Z0, Y0 = -0.1025, -0.03

    def spine(th, off=0.0):
        z = Z0 - R * (1 - math.cos(th)); y = Y0 - R * math.sin(th)
        return (z + off * math.cos(th), y - off * math.sin(th))
    ths = [TH * k / 6 for k in range(7)]
    rear = [spine(t, W / 2) for t in ths]; fwd = [spine(t, -W / 2) for t in ths]
    mag = slab(C([rear[0]] + [p + (0, 's') for p in rear[1:-1]] + [rear[-1], fwd[-1]] +
                 [p + (0, 's') for p in fwd[-2:0:-1]] + [fwd[0]]), 'zy', -MW, MW)
    ribs = []
    for s in (1, -1):    # one broad rib down each side, following the arc
        a, b = sorted((s * (MW - 0.001), s * (MW + 0.0028)))
        for off in (0.0,):
            rt = [TH * k / 4 for k in range(1, 4)]
            r0 = [spine(t, off + 0.0125) for t in rt]; r1 = [spine(t, off - 0.0125) for t in rt]
            ribs.append(slab(C([r0[0]] + [p + (0, 's') for p in r0[1:-1]] + [r0[-1], r1[-1]] +
                               [p + (0, 's') for p in r1[-2:0:-1]] + [r1[0]]), 'zy', a, b))
    add(g, 'mag_wzA__mag', hs([mag] + ribs, bevel=0.003))
    c0, c1 = spine(TH + 0.02, W / 2 + 0.003), spine(TH + 0.02, -W / 2 - 0.003)
    c0, c1 = spine(TH + 0.024, W / 2 + 0.003), spine(TH + 0.024, -W / 2 - 0.003)
    floor = slab(C([spine(TH - 0.02, W / 2 + 0.003), spine(TH - 0.02, -W / 2 - 0.003), c1, c0], 0.005), 'zy',
                 -MW - 0.0024, MW + 0.0024)
    add(g, 'mag_wzN__olive', hs([floor], bevel=0.0028))
    g.origins['mag'] = (0.0, -0.04, -0.1)
    return g


BUILD = {'ak': ak}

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
