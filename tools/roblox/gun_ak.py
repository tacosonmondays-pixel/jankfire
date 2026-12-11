# THE AK (base Assault Rifle, key 'ar'): main, 11 Dec 2026, after the owner approved the M4 ("New gun looks so much
# better"): the other base guns as ACTUAL guns, one at a time, same recipe (chunky but mechanical hard surface, an
# iconic real silhouette, the phone budget). This is an AKM at the game's chunky scale (about 1.38 x real):
#   - stamped receiver with the AKM's mag-well dimple, trunnion rivets, the left side-mount rail, the long selector
#     and the charging handle on the right (the handle and the carrier seen in the port are node "charge");
#   - the ribbed dust cover with the recoil spring's button out of its back;
#   - the rear sight block and tangent leaf on the front trunnion; the gas tube under the wooden upper handguard,
#     the gas block with its sling loop, the cleaning rod under the barrel;
#   - the tall raked front sight with open ears and the bayonet lug; the slant compensator (longer underneath);
#   - wooden lower handguard with its retainer bands, wood pistol grip, the AKM stock with its drop, steel buttplate;
#   - the curved, ribbed 30-round magazine (node "mag") with its floorplate and lugs.
# Same key and spots as the live AR (the game's hold fits it). The moving mag sits within 20 mm of the live base's
# (so the 16 AR skins keep the part contract for it); the charging handle is where an AK's is (right side, over the
# mag), which the old base had behind the grip: the skins' charge pivots get contract notes (nothing moves by them:
# the reload slides each piece on its own weld).
# Wrap zones: A (normal) = the receiver, dust cover and mag; B (reverse) = the wood (handguards, grip, stock);
# N = barrel, gas tube and block, sights, brake, rod, pins, rivets, selector, handle, buttplate.
# Paint: the wood wants kind 'r' in the game (weapon_paint: big wood is 'r', Wood's grain is coarse up close); the
# kit export writes it as 'p', so guns-remodel set it with the upload.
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
    # (blued steel, a slightly lighter mag, dark walnut, steel pin heads, a near-black void in the bore)
    g.slot('metal', '393c42', 'm'); g.slot('mag', '2a2d33', 'm')      # (the mag a shade darker: it separates)
    g.slot('wood', '5b3f2c', 'r'); g.rough['wood'] = 0.62
    g.slot('steel', '8a9098', 's'); g.slot('void', '060708', 'm')
    g.spots = live_spots(key)
    SY, BY = g.spots['sight'][1], g.spots['muzzle'][1]        # the aim line 0.114, the bore 0.015
    RW = 0.0235                                                # the receiver's half width
    RT, RB = 0.03, -0.04                                       # its top edge (under the cover) and bottom
    FZ, RZ = -0.225, 0.125                                     # its front and back
    CT = 0.066                                                 # the dust cover's crown
    GY = 0.046                                                 # the gas tube's line

    # ---------------------------------------------------------------- THE RECEIVER (stamped, node body, zone A)
    rec = slab(C([(FZ, RT), (RZ, RT), (RZ, RB, 0.004), (FZ + 0.014, RB, 0.004), (FZ, RB + 0.014)]), 'zy', -RW, RW)
    well = slab(C(rect(-0.157, -0.048, RB - 0.01, RB + 0.012)), 'zy', -0.0205, 0.0205)       # where the mag goes in
    cuts = [well]
    for s in (1, -1):     # the AKM's stamped dimple over the mag well, both sides
        cuts.append(slab(slot8(-0.146, -0.068, -0.027, 0.002, 0.008), 'zy', *sorted((s * (RW - 0.0024), s * 0.05))))
    # the ejection port (right), its floor 4 mm in: the carrier (node charge) shows in it
    cuts.append(slab(C(rect(-0.15, -0.064, 0.002, RT + 0.002)), 'zy', RW - 0.004, RW + 0.02))
    add(g, 'body_wzA__metal', hs([rec], cuts=cuts, bevel=0.0028, cb=0.0011))

    # the dust cover: a rounded crown over the receiver's top edges, raised ribs across its back half, the spring's
    # button out of its back
    def cover_xs(e=0.0):
        w = RW + 0.0012 + e
        return C([(-w, RT - 0.004), (w, RT - 0.004), (w, RT + 0.013), (0.0205 + e, RT + 0.025, 0, 's'),
                  (0.012 + e, CT - 0.003 + e, 0, 's'), (0.0, CT + e, 0, 's'), (-0.012 - e, CT - 0.003 + e, 0, 's'),
                  (-0.0205 - e, RT + 0.025, 0, 's'), (-w, RT + 0.013)])
    cov = slab(cover_xs(), 'xy', -0.196, RZ + 0.004)
    ribs = [slab(cover_xs(0.0016), 'xy', z, z + 0.007) for z in (0.012, 0.04, 0.068, 0.096)]
    add(g, 'body_wzA__metal', hs([cov] + ribs, bevel=0.0022))
    add(g, 'body_wzN__metal', lathe([(RZ - 0.004, 0), (RZ - 0.004, 0.0058), (RZ + 0.011, 0.0058), (RZ + 0.014, 0.004),
                                     (RZ + 0.014, 0)], y=RT + 0.013, sides=16))

    # rivets (front and rear trunnions) and the trigger and hammer pins, both sides
    for z, y in ((-0.209, 0.014), (-0.209, -0.012), (-0.192, -0.027), (0.106, 0.012), (0.106, -0.014), (0.114, -0.031)):
        pin(g, 'body_wzN__steel', z, y, 0.0031, RW, RW + 0.0013, sides=8)
    for z, y in ((-0.006, -0.02), (0.028, -0.016)):
        pin(g, 'body_wzN__steel', z, y, 0.0036, RW, RW + 0.0018, sides=12)
    # the selector (right): a pivot boss at the back, the long flat blade forward along the top, its finger tab
    blade = slab(C([(0.108, 0.002, 0.006), (0.092, 0.021), (-0.058, 0.028), (-0.064, 0.024, 0.002), (-0.062, 0.016),
                    (-0.05, 0.016), (0.085, 0.0095), (0.104, -0.008, 0.004)]), 'zy', RW - 0.0005, RW + 0.0025)
    boss = lathe([(RW - 0.001, 0), (RW - 0.001, 0.0085), (RW + 0.0042, 0.0085), (RW + 0.0042, 0)], y=0.001, z=0.1,
                 axis='x', sides=16)
    add(g, 'body_wzN__metal', merge([blade, boss], bevel=0.0))

    # ---------------------------------------------------------------- THE CHARGING HANDLE + CARRIER (node "charge")
    carrier = slab(C(rect(-0.149, -0.065, 0.003, RT + 0.001)), 'zy', RW - 0.0046, RW - 0.0018)
    knob = lathe([(RW - 0.004, 0), (RW - 0.004, 0.0062), (RW + 0.015, 0.0062), (RW + 0.019, 0.0098),
                  (RW + 0.032, 0.0098), (RW + 0.035, 0.0075), (RW + 0.035, 0)], y=0.02, z=-0.142, axis='x', sides=16)
    add(g, 'charge_wzN__metal', hs([carrier], bevel=0.0012))
    add(g, 'charge_wzN__metal', merge([knob], bevel=0.0))
    g.origins['charge'] = (RW + 0.01, 0.02, -0.142)

    # ---------------------------------------------------------------- THE REAR SIGHT (block + tangent leaf)
    # (the base rises from the handguard to carry the whole leaf, so the leaf lies flat and the notch sits on the aim
    # line; nothing hangs in the air over the cover)
    rsb = slab(C([(-0.262, 0.018), (-0.17, 0.018), (-0.17, 0.088, 0.004), (-0.176, 0.098, 0.003), (-0.238, 0.1),
                  (-0.252, 0.097, 0.004), (-0.262, 0.076, 0.004)]), 'zy', -0.019, 0.019)
    add(g, 'sight_wzN__metal', hs([rsb], bevel=0.0024))
    leaf = slab(C([(-0.246, 0.0995), (-0.17, 0.0995), (-0.17, 0.1055), (-0.246, 0.1045)]), 'zy', -0.0105, 0.0105)
    notch = slab(C([(-0.177, 0.1), (-0.168, 0.1), (-0.168, 0.1195, 0.0015), (-0.177, 0.1195, 0.0015)]), 'zy',
                 -0.0135, 0.0135)
    vcut = slab(C([(-0.19, SY), (-0.16, SY), (-0.16, 0.13), (-0.19, 0.13)]), 'zy', -0.0028, 0.0028)
    slider = slab(C(rect(-0.226, -0.21, 0.1, 0.111, 0.002)), 'zy', -0.0128, 0.0128)
    add(g, 'sight_wzN__metal', hs([leaf, notch, slider], cuts=[vcut], bevel=0.0012, cb=0))
    for s in (1, -1):   # the slider's latch buttons
        a, b = sorted((s * 0.0125, s * 0.0162))
        add(g, 'sight_wzN__steel', lathe([(a, 0), (a, 0.0028), (b, 0.0028), (b, 0)], y=0.1055, z=-0.218, axis='x', sides=8))

    # ---------------------------------------------------------------- THE BARREL, GAS TUBE AND BLOCK, CLEANING ROD
    add(g, 'barrel_wzN__metal', lathe([(FZ + 0.01, 0), (FZ + 0.01, 0.0125), (-0.43, 0.0125), (-0.432, 0.0115),
                                       (-0.69, 0.0115), (-0.69, 0)], y=BY, sides=20))
    add(g, 'barrel_wzN__metal', lathe([(-0.255, 0), (-0.255, 0.0105), (-0.445, 0.0105), (-0.445, 0)], y=GY, sides=16))
    for z in (-0.418, -0.43):        # the exposed tube's vent holes (dark dots on its side)
        add(g, 'barrel_wzN__void', lathe([(-0.0108, 0), (-0.0108, 0.0022), (-0.0098, 0.0022), (-0.0098, 0)],
                                         y=GY, z=z, axis='x', sides=8))
    gb = slab(C([(-0.432, BY - 0.0145), (-0.468, BY - 0.0145), (-0.468, GY + 0.004, 0.004), (-0.456, GY + 0.0125, 0.004),
                 (-0.432, GY + 0.0125, 0.003)]), 'zy', -0.0145, 0.0145)
    port = slab(C([(-0.44, BY + 0.008), (-0.452, BY + 0.008), (-0.462, GY - 0.004), (-0.45, GY - 0.004)]), 'zy',
                -0.0165, 0.0165)          # the angled gas port's boss, both sides
    add(g, 'barrel_wzN__metal', hs([gb, port], bevel=0.0022))
    add(g, 'barrel_wzN__metal', lathe([(-0.0185, 0.0035), (-0.0185, 0.0078), (-0.014, 0.0078), (-0.014, 0.0035)],
                                      y=BY - 0.006, z=-0.45, axis='x', sides=12, closed=True))   # the front sling loop, left
    add(g, 'barrel_wzN__metal', lathe([(-0.418, 0), (-0.418, 0.0032), (-0.626, 0.0032), (-0.626, 0.0046), (-0.65, 0.0046),
                                       (-0.65, 0)], y=BY - 0.021, sides=8))      # (its head tucked into the lug)      # the cleaning rod and its head

    # ---------------------------------------------------------------- THE FRONT SIGHT (tall, raked, open ears)
    F0, F1 = -0.633, -0.68
    fring = lathe([(F0, 0), (F0, 0.0165), (F1, 0.0165), (F1, 0)], y=BY, sides=20)
    tower = slab(C([(F0, BY + 0.008), (F1, BY + 0.008), (F1 + 0.004, 0.09), (F0 - 0.014, 0.09)]), 'zy', -0.0095, 0.0095)
    ears = slab(C([(-0.0142, 0.084), (0.0142, 0.084), (0.0142, 0.122, 0.002), (0.0088, 0.122, 0.002), (0.0088, 0.096),
                   (-0.0088, 0.096), (-0.0088, 0.122, 0.002), (-0.0142, 0.122, 0.002)]), 'xy', F0 - 0.012, F1 + 0.006)
    lug = slab(C([(F0 - 0.004, BY - 0.012), (F1, BY - 0.012), (F1, BY - 0.031, 0.003), (F0 - 0.012, BY - 0.026, 0.003)]),
               'zy', -0.0055, 0.0055)
    add(g, 'fsight_wzN__metal', hs([fring, tower, ears, lug], bevel=0.0018))
    FM = (F0 + F1) / 2 - 0.004
    add(g, 'fsight_wzN__metal', hs([slab(C([(FM - 0.0045, 0.088), (FM + 0.0045, 0.088), (FM + 0.0026, SY),
                                            (FM - 0.0026, SY)]), 'zy', -0.0024, 0.0024)], bevel=0.0006))

    # ---------------------------------------------------------------- THE SLANT COMPENSATOR (longer underneath)
    # (shorter than the sight base, half again the barrel's width, a short lip underneath)
    comp = lathe([(F1 + 0.002, 0), (F1 + 0.002, 0.0172), (-0.73, 0.0172), (-0.73, 0)], y=BY, sides=20)
    slant = slab(C([(-0.7076, BY + 0.03), (-0.76, BY + 0.03), (-0.76, BY - 0.03), (-0.7234, BY - 0.03)]), 'zy', -0.03, 0.03)
    cbore = lathe([(-0.76, 0), (-0.76, 0.0078), (-0.7, 0.0078), (-0.7, 0)], y=BY, sides=12)
    add(g, 'muzzle_wzN__metal', hs([comp], cuts=[slant, cbore], bevel=0.0014, cb=0))

    # ---------------------------------------------------------------- THE HANDGUARDS (wood, node fore, zone B)
    up = slab(C([(-0.0195, 0.03), (0.0195, 0.03), (0.0215, 0.048, 0, 's'), (0.0155, 0.064, 0, 's'), (0.0, 0.0705, 0, 's'),
                 (-0.0155, 0.064, 0, 's'), (-0.0215, 0.048, 0, 's')]), 'xy', -0.405, -0.256)
    add(g, 'fore_wzB__wood', hs([up], bevel=0.0042, segs=2))
    lo_xs = C([(-0.0235, 0.021), (0.0235, 0.021), (0.025, 0.004, 0, 's'), (0.0345, -0.019, 0, 's'), (0.0235, -0.034),
               (-0.0235, -0.034), (-0.0345, -0.019, 0, 's'), (-0.025, 0.006, 0, 's')])     # (the palm swells low down)
    lowr = taper(slab(lo_xs, 'xy', -0.412, -0.24), -0.33, -0.404, 1.0, 1.16)     # (the AKM's flared front end)
    lcuts = []
    for s in (1, -1):    # two finger grooves along each side
        for y in (-0.006, -0.019):
            lcuts.append(slab(C(rect(-0.392, -0.258, y - 0.0017, y + 0.0017)), 'zy', *sorted((s * 0.026, s * 0.05))))
    add(g, 'fore_wzB__wood', hs([lowr], cuts=lcuts, bevel=0.0042, segs=2, cb=0))
    # the retainer bands: the rear cup at the receiver, the front band with its lever (right)
    add(g, 'fore_wzN__metal', hs([slab(C([(-0.0255, 0.024), (0.0255, 0.024), (0.0298, -0.016, 0, 's'), (0.024, -0.035),
                                          (-0.024, -0.035), (-0.0298, -0.016, 0, 's')]), 'xy', -0.242, -0.226)],
                                 bevel=0.0012))
    add(g, 'fore_wzN__metal', hs([slab(C([(-0.0245, 0.023), (0.0245, 0.023), (0.0292, -0.016, 0, 's'), (0.0232, -0.0338),
                                          (-0.0232, -0.0338), (-0.0292, -0.016, 0, 's')]), 'xy', -0.426, -0.41)],
                                 bevel=0.0012))
    add(g, 'fore_wzN__metal', hs([slab(C([(-0.423, 0.012), (-0.412, 0.012), (-0.398, -0.006, 0.002), (-0.405, -0.01, 0.002)]),
                                       'zy', 0.027, 0.0315)], bevel=0.0008))

    # ---------------------------------------------------------------- THE GRIP (wood, its swell, side grooves)
    Gp = [(0.028, -0.034), (0.086, -0.034), (0.089, -0.05, 0.004), (0.137, -0.176, 0.008), (0.129, -0.19, 0.006),
          (0.083, -0.19, 0.008), (0.071, -0.15, 0, 's'), (0.055, -0.11, 0, 's'), (0.045, -0.08, 0, 's'),
          (0.036, -0.055, 0, 's')]
    grip = slab(C(Gp), 'zy', -0.0205, 0.0205)
    for v in grip.verts:     # (a slight belly: fullest at mid height)
        t = min(1.0, max(0.0, (-0.034 - v.co.y) / 0.156)); v.co.x *= 1.0 + 0.12 * math.sin(math.pi * t)
    gc = []
    for s in (1, -1):
        a, b = sorted((s * 0.0196, s * 0.04))
        for k in range(4):
            y = -0.075 - 0.024 * k; dz = 0.37 * (-0.06 - y)
            gc.append(slab(C(rect(0.06 + dz, 0.115 + dz, y - 0.002, y + 0.002)), 'zy', a, b))
    add(g, 'grip_wzB__wood', hs([grip], cuts=gc, bevel=0.0045, segs=2, cb=0))
    pin(g, 'body_wzN__steel', 0.121, -0.181, 0.0035, 0.0205, 0.0222, sides=8)      # (the grip screw's head, low)

    # ---------------------------------------------------------------- THE TRIGGER GUARD, PADDLE, TRIGGER
    tg = slab(C([(-0.043, RB + 0.004), (0.046, RB + 0.004), (0.046, -0.06), (0.036, -0.08, 0.006), (-0.043, -0.08, 0.008)]),
              'zy', -0.0085, 0.0085)
    thole = slab(C([(-0.037, RB + 0.006), (0.034, RB + 0.006), (0.034, -0.062), (0.028, -0.0715, 0.004),
                    (-0.037, -0.0715, 0.005)]), 'zy', -0.02, 0.02)
    add(g, 'guard_wzN__metal', hs([tg], cuts=[thole], bevel=0.0016))
    # the mag catch paddle: off the guard's front, clear of the mag, its tip curled forward below the guard
    add(g, 'guard_wzN__metal', hs([slab(C([(-0.049, RB + 0.003), (-0.041, RB + 0.003), (-0.041, -0.07, 0.002),
                                           (-0.046, -0.081, 0.003), (-0.0525, -0.082, 0.002), (-0.0525, -0.076, 0.002),
                                           (-0.049, -0.072)]), 'zy', -0.0125, 0.0125)], bevel=0.0012))
    add(g, 'guard_wzN__metal', hs([slab(C([(-0.008, RB + 0.004), (0.006, RB + 0.004), (0.009, -0.054, 0, 's'),
                                           (0.004, -0.064, 0.003), (-0.004, -0.064, 0.0025), (-0.002, -0.054, 0, 's')]),
                                       'zy', -0.0055, 0.0055)], bevel=0.0012))  # the trigger

    # ---------------------------------------------------------------- THE STOCK (wood, its drop) + BUTTPLATE
    ST = [(RZ - 0.004, RT - 0.003), (0.462, -0.034, 0.006), (0.462, -0.198, 0.006), (0.17, -0.07, 0, 's'),
          (RZ - 0.004, -0.044, 0.004)]
    stock = taper(slab(C(ST), 'zy', -0.016, 0.016), RZ, 0.462, 1.0, 1.48)     # (slim at the wrist)
    add(g, 'stock_wzB__wood', hs([stock], bevel=0.0075, segs=3))
    bp = taper(slab(C([(0.46, -0.0325, 0.006), (0.4755, -0.0335, 0.006), (0.4755, -0.2, 0.006), (0.46, -0.2, 0.006)]),
                    'zy', -0.0177, 0.0177), 0.46, 0.4755, 1.38, 1.38)
    add(g, 'stock_wzN__metal', hs([bp], bevel=0.0018))
    for y in (-0.055, -0.178):       # the buttplate's screws
        add(g, 'stock_wzN__steel', lathe([(0.473, 0), (0.473, 0.0036), (0.4772, 0.0028), (0.4772, 0)], y=y, sides=8))
    # the rear sling loop on the stock's left side, its plate
    add(g, 'stock_wzN__metal', hs([slab(C(rect(0.33, 0.36, -0.112, -0.096, 0.004)), 'zy', -0.0236, -0.02)], bevel=0.0008))
    add(g, 'stock_wzN__metal', lathe([(-0.0262, 0.0035), (-0.0262, 0.0078), (-0.0222, 0.0078), (-0.0222, 0.0035)],
                                     y=-0.104, z=0.345, axis='x', sides=12, closed=True))

    # ---------------------------------------------------------------- THE MAGAZINE (node "mag", zone A): curved
    MW = 0.0195
    # (an even-width banana: both edges follow one arc, radius 0.62, from the well down 0.31 along it; its middle within
    # 8 mm of the live base's mag, so the skins' mags still match it)
    R, TH, W = 0.62, 0.5, 0.1
    Z0, Y0 = -0.1025, -0.03

    def spine(th, off=0.0):
        z = Z0 - R * (1 - math.cos(th)); y = Y0 - R * math.sin(th)
        return (z + off * math.cos(th), y - off * math.sin(th))
    ths = [TH * k / 6 for k in range(7)]
    rear = [spine(t, W / 2) for t in ths]; fwd = [spine(t, -W / 2) for t in ths]
    mag = slab(C([rear[0]] + [p + (0, 's') for p in rear[1:-1]] + [rear[-1], fwd[-1]] +
                 [p + (0, 's') for p in fwd[-2:0:-1]] + [fwd[0]]), 'zy', -MW, MW)
    ribs = []
    for s in (1, -1):    # three stamped ribs down each side, following the arc
        a, b = sorted((s * (MW - 0.001), s * (MW + 0.0016)))
        for off in (-0.026, 0.0, 0.026):
            r0 = [spine(t, off + 0.0035) for t in ths[1:-1]]; r1 = [spine(t, off - 0.0035) for t in ths[1:-1]]
            ribs.append(slab(C([r0[0]] + [p + (0, 's') for p in r0[1:-1]] + [r0[-1], r1[-1]] +
                               [p + (0, 's') for p in r1[-2:0:-1]] + [r1[0]]), 'zy', a, b))
    add(g, 'mag_wzA__mag', hs([mag] + ribs, bevel=0.0022))
    # the floorplate across the end, square to the arc
    b0, b1 = spine(TH, W / 2 + 0.002), spine(TH, -W / 2 - 0.002)
    c0, c1 = spine(TH + 0.016, W / 2 + 0.002), spine(TH + 0.016, -W / 2 - 0.002)
    floor = slab(C([spine(TH - 0.004, W / 2 + 0.002), spine(TH - 0.004, -W / 2 - 0.002), c1, c0], 0.003), 'zy',
                 -MW - 0.0018, MW + 0.0018)
    lugs = [slab(C([(-0.16, -0.036), (-0.15, -0.036), (-0.15, -0.05), (-0.162, -0.047)]), 'zy', -0.008, 0.008),
            slab(C(rect(-0.053, -0.045, -0.05, -0.036, 0.001)), 'zy', -0.008, 0.008)]
    add(g, 'mag_wzA__mag', hs([floor] + lugs, bevel=0.0016))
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
