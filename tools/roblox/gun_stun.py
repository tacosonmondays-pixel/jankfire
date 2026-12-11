# THE TASER MIX (key 'taser'). Owner, 11 Dec 2026: "Do the joke guns in the mix look too" (main: the base guns'
# recipe). A believable X26P-class police conducted-energy device, no text anywhere:
#   - the housing (node body): a one-piece matte safety-yellow clamshell, its seam along the top centreline (a side
#     split line read as a pistol slide); a flat top (the hat's seat) rising to a raised rear that carries the rear
#     sight; a deep chin with the illuminator bezel (light lens, laser aperture) on its face; a collar round the bay
#     mouth wrapping the cartridge's back half; a short undercut stepping the lower frame in from the chin to the guard;
#     a flat ambi safety rocker in a pocket each side (a lever on a hub read as a pistol's decocker); a crowned rear
#     plate with a recessed glossy display in a slim bezel and the ARMED light (node led, the live pivot) in a raised lens;
#   - the cartridge (node cart): black, plugged into the bay, a raised face plate with the two probe ports stacked
#     round the muzzle, each with a lip; the darts (node prong) stand 6 mm out with round noses (points read as LIVE's
#     spikes); a blunt steel drive-stun electrode either side, 12 mm proud, so steel breaks the outline (the joke);
#     a squeeze tab with three fat ribs each side;
#   - a thick guard round inside and out, a dark curved trigger with a round tip;
#   - the grip (node grip): yellow, a rubber overmold wrapping its sides and back strap with four fat ribs a side, the
#     front strap left yellow; the battery (node batt): a deep squared black pack forming the grip's bottom quarter,
#     flush with the back strap, a release tab each side.
# Colours: yellow and charcoal/black, steel only on the darts and electrodes, the green light, a pale illuminator
# lens. Same key, spots and led pivot as the live Taser.
#   blender -b --factory-startup -P tools/roblox/gun_stun.py -- <out_dir>
import bpy, bmesh, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import slab, merge, add, circle
from gun_solid import live_spots, rect
from gun_m4test import C, hs, lathe      # (the M4's helpers; importing it sets the phone knobs)

SY, TOP = 0.066, 0.054                   # the live aim line and the flat top (the hat's seat)
MY = 0.012                               # the muzzle's height (between the two probe ports)
GZ, GY, GR = 0.062, -0.074, -0.25        # the live grip's centre and rake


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


def stun():
    key = 'taser'
    g = K.SolidGun('w_' + key)
    g.slot('paint', 'd0ad34', 'p'); g.rough['paint'] = 0.55          # (matte safety yellow: the device's identity)
    g.slot('dark', '2e3136', 'p'); g.rough['dark'] = 0.55            # (cartridge, battery, sights, safety, trigger)
    g.slot('rubber', '1d1f22', 'r')
    g.slot('steel', 'b5bbc4', 'm'); g.rough['steel'] = 0.64          # (the dart noses and the contacts)
    g.slot('lens', 'dfe3e6', 'p'); g.rough['lens'] = 0.15            # (the illuminator's lens)
    g.slot('screen', '1a2226', 'p'); g.rough['screen'] = 0.12        # (the blank display on the back, glossy)
    g.slot('glow', 'b4ff5a', 'n')                                    # (the live ARMED light)
    g.slot('void', '060708', 'm')
    g.spots = live_spots(key)
    g.origins['led'] = (0.0, 0.0255, 0.1005)                         # (the live pivot)
    BW, RT = 0.0258, 0.061                                           # (the housing's half width; the raised rear's top)

    # ---------------------------------------------------------------- THE HOUSING (node body): a one-piece clamshell,
    # its seam along the top centreline; a flat top (the hat's seat) rising to a raised rear that carries the rear
    # sight; a deep chin under the cartridge; a collar round the bay mouth that wraps the cartridge's back half
    bd = [(-0.118, 0.054, 0.006), (0.044, 0.054, 0.008), (0.064, RT, 0.007), (0.1, RT, 0.012), (0.1, -0.01, 0.006),
          (-0.036, -0.01, 0.012), (-0.052, -0.036, 0.01), (-0.169, -0.036, 0.007), (-0.169, -0.0055, 0.002), (-0.118, -0.0055, 0.002)]
    bay = slab(C(rect(-0.13, -0.1115, -0.0055, 0.0475, 0.004)), 'zy', -0.0218, 0.0218)
    seam = lambda: slab(rect(-0.2, 0.088, TOP - 0.0007, 0.08), 'zy', -0.0006, 0.0006)   # (stops short of the rear plate)
    under = [slab(C([(-0.2, -0.05), (-0.044, -0.05), (-0.044, -0.0155, 0.009), (-0.2, -0.0155)]), 'zy',
                  *sorted((sx * (BW - 0.0016), sx * 0.04))) for sx in (-1, 1)]     # (the lower frame stepped in, chin to guard)
    pocket = [slab(rr(0.0535, 0.0845, 0.0008, 0.0202, 0.0052), 'zy', *sorted((sx * (BW - 0.0012), sx * 0.04))) for sx in (-1, 1)]
    hous = hs([slab(C(bd), 'zy', -BW, BW)], cuts=[bay] + under + pocket, bevel=0.008, segs=3, cb=0.001)
    add(g, 'body_wzA__paint', hs([hous], cuts=[seam()], bevel=0.0, cb=0.0003))
    collar = hs([slab(rr(-0.027, 0.027, -0.0075, 0.054, 0.006), 'xy', -0.146, -0.116)],
                cuts=[slab(rr(-0.0218, 0.0218, -0.0095, 0.0475, 0.003), 'xy', -0.2, -0.1)], bevel=0.0038, segs=3, cb=0.0008)
    add(g, 'body_wzA__paint', hs([collar], cuts=[seam()], bevel=0.0, cb=0.0003))

    # ---------------------------------------------------------------- THE CARTRIDGE (node cart): plugged into the bay,
    # a raised face plate with the two probe ports one above the other (each with a lip), the dart noses standing proud,
    # a blunt steel drive-stun electrode either side (12 mm proud: steel breaks the outline), a squeeze tab each side
    # with three fat ribs
    PY = (MY + 0.008, MY - 0.008)
    port = lambda y: lathe([(-0.18, 0), (-0.18, 0.0042), (-0.156, 0.0042), (-0.156, 0)], y=y, sides=28)
    add(g, 'cart_wzB__dark', hs([slab(C(rect(-0.1675, -0.111, -0.005, 0.047, 0.006)), 'zy', -0.0212, 0.0212)],
                                cuts=[port(y) for y in PY], bevel=0.004, segs=2, cb=0.0006))
    add(g, 'cart_wzB__dark', hs([slab(rr(-0.018, 0.018, -0.003, 0.045, 0.005), 'xy', -0.1705, -0.1665)],
                                cuts=[port(y) for y in PY], bevel=0.0012, segs=2, cb=0.0006))
    for y in PY:
        add(g, 'cart_wzB__dark', hs([lathe([(-0.1719, 0), (-0.1719, 0.0058), (-0.1695, 0.0058), (-0.1695, 0)], y=y, sides=28)],
                                    cuts=[port(y)], bevel=0.0006, cb=0.0005))
    for sx in (-1, 1):
        add(g, 'cart_wzN__steel', lathe([(-0.1825, 0), (-0.1824, 0.0016), (-0.182, 0.0021), (-0.1775, 0.0042), (-0.169, 0.0042),
                                         (-0.169, 0)], x=sx * 0.0128, y=MY, sides=32))
        xa = sorted((sx * 0.0205, sx * 0.0222))
        add(g, 'cart_wzB__dark', hs([slab(rr(-0.1655, -0.1485, 0.006, 0.036, 0.004), 'zy', *xa)], bevel=0.0007, segs=2))
        for y in (0.013, 0.021, 0.029):
            xb = sorted((sx * 0.0218, sx * 0.0237))
            add(g, 'cart_wzB__dark', hs([slab(rr(-0.164, -0.15, y - 0.0021, y + 0.0021, 0.0019, n=4), 'zy', *xb)], bevel=0.0007))
    # the probes (node prong): steel darts, their round noses standing 6 mm out of the ports (pointed ones read as LIVE's spikes)
    for y in PY:
        add(g, 'prong_wzN__steel', lathe([(-0.178, 0), (-0.1779, 0.0009), (-0.1774, 0.0017), (-0.1765, 0.0023), (-0.1752, 0.0026), (-0.1545, 0.0026),
                                          (-0.1545, 0)], y=y, sides=20))

    # ---------------------------------------------------------------- THE ILLUMINATOR on the chin's face: a dark bezel
    # with the light's lens and the laser's aperture
    LY = -0.0205
    add(g, 'body_wzB__dark', hs([slab(rr(-0.0195, 0.0195, -0.0315, -0.0095, 0.005), 'xy', -0.1718, -0.1675)],
                                cuts=[lathe([(-0.18, 0), (-0.18, 0.006), (-0.17, 0.006), (-0.17, 0)], x=-0.0085, y=LY, sides=32),
                                      lathe([(-0.18, 0), (-0.18, 0.003), (-0.17, 0.003), (-0.17, 0)], x=0.0095, y=LY, sides=20)],
                                bevel=0.0012, segs=2, cb=0.0005))
    add(g, 'body_wzN__lens', lathe([(-0.1712, 0), (-0.1709, 0.0052), (-0.1698, 0.006), (-0.1685, 0.006), (-0.1685, 0)],
                                   x=-0.0085, y=LY, sides=32))
    add(g, 'body_wzN__void', lathe([(-0.171, 0), (-0.171, 0.0031), (-0.1685, 0.0031), (-0.1685, 0)], x=0.0095, y=LY, sides=20))

    # ---------------------------------------------------------------- THE SAFETY: a flat ambi rocker each side, set in
    # a pocket low at the back of the housing, near the top of the grip (a lever on a hub read as a pistol's decocker)
    for sx in (-1, 1):
        add(g, 'body_wzB__dark', hs([slab(rr(0.0578, 0.0802, 0.0044, 0.0166, 0.0042), 'zy', *sorted((sx * (BW - 0.0016), sx * (BW + 0.0009))))],
                                    bevel=0.0008, segs=2))
        add(g, 'body_wzB__dark', hs([slab(rr(0.0658, 0.0722, 0.0044, 0.0166, 0.002, n=4), 'zy', *sorted((sx * BW, sx * (BW + 0.0021))))],
                                    bevel=0.0006))

    # ---------------------------------------------------------------- THE SIGHTS (node sight): a notch block on the
    # raised rear, a blade on a base at the front of the flat top, on the live aim line
    notch = [(-0.014, RT - 0.002, 0.002), (0.014, RT - 0.002, 0.002), (0.014, SY + 0.004, 0.002), (0.0028, SY + 0.004),
             (0.0028, SY), (-0.0028, SY), (-0.0028, SY + 0.004), (-0.014, SY + 0.004, 0.002)]
    add(g, 'sight_wzN__dark', hs([slab(C(notch), 'xy', 0.077, 0.093)], bevel=0.0012, segs=2))
    add(g, 'sight_wzN__dark', hs([slab(C(rect(-0.102, -0.084, TOP - 0.002, TOP + 0.004, 0.002)), 'zy', -0.008, 0.008)], bevel=0.0008))
    add(g, 'sight_wzN__dark', hs([slab(C([(-0.099, TOP + 0.003), (-0.087, TOP + 0.003), (-0.0905, SY, 0.0012), (-0.0955, SY, 0.0012)]),
                                       'zy', -0.0026, 0.0026)], bevel=0.0007))

    # ---------------------------------------------------------------- THE BACK (what first person sees): a crowned rear
    # plate, a recessed glossy display in a slim dark bezel, the ARMED light in a small raised lens (node led)
    add(g, 'body_wzA__paint', hs([slab(rr(-0.0232, 0.0232, -0.006, RT - 0.004, 0.008), 'xy', 0.096, 0.1035)], bevel=0.0035, segs=3))
    add(g, 'body_wzB__dark', hs([slab(rr(-0.0178, 0.0178, 0.0265, 0.0505, 0.004), 'xy', 0.1025, 0.1062)],
                                cuts=[slab(rr(-0.015, 0.015, 0.0293, 0.0477, 0.0026), 'xy', 0.1, 0.11)], bevel=0.0007, segs=2, cb=0.0003))
    add(g, 'body_wzN__screen', hs([slab(rr(-0.0154, 0.0154, 0.0289, 0.0481, 0.003), 'xy', 0.1015, 0.1052)], bevel=0.0004))
    add(g, 'body_wzB__dark', lathe([(0.1025, 0), (0.1025, 0.0062), (0.1055, 0.0062), (0.1062, 0.0055), (0.1062, 0)], y=0.0175, sides=64))
    add(g, 'led_wzN__glow', lathe([(0.104, 0), (0.104, 0.0039), (0.1068, 0.0039), (0.1078, 0.0028), (0.1083, 0.0012), (0.1084, 0)],
                                  y=0.0175, sides=40))

    # ---------------------------------------------------------------- THE GUARD AND THE TRIGGER: a thick guard moulded
    # with the housing, round inside and out; a dark curved trigger with a round tip
    add(g, 'guard_wzA__paint', hs([slab(rr(-0.056, 0.04, -0.073, -0.018, 0.014), 'zy', -0.0085, 0.0085)],
                                  cuts=[slab(rr(-0.0425, 0.05, -0.06, -0.004, 0.0095), 'zy', -0.012, 0.012)], bevel=0.0024, segs=3, cb=0.0012))
    add(g, 'trigger_wzN__dark', hs([slab(C([(-0.017, -0.006), (-0.001, -0.006), (-0.002, -0.028, 0, 's'), (-0.0065, -0.044, 0, 's'),
                                            (-0.012, -0.0515, 0, 's'), (-0.0175, -0.0485, 0, 's'), (-0.0155, -0.038, 0, 's'),
                                            (-0.0135, -0.024, 0, 's')]), 'zy', -0.007, 0.007)], bevel=0.0018, segs=2))

    # ---------------------------------------------------------------- THE GRIP (node grip): moulded yellow, a rubber
    # overmold wrapping its sides and back strap (four fat raised ribs a side), the front strap left yellow;
    # THE BATTERY (node batt): a deep squared black pack forming the grip's bottom quarter, a release tab each side
    add(g, 'grip_wzA__paint', hs([slab(C(rkp([(-0.0235, 0.08), (0.0235, 0.08), (0.0235, -0.062), (-0.0235, -0.062)])), 'zy',
                                       -0.0195, 0.0195)], bevel=0.0075, segs=3))
    om = [rk(u, v) for u, v in rr(-0.0175, 0.0258, -0.052, 0.056, 0.007)]   # (its bottom corners inside the pack: no yellow wedge)
    add(g, 'grip_wzN__rubber', hs([slab(om, 'zy', -0.0213, 0.0213)], bevel=0.0022, segs=2))
    for v in (-0.027, -0.009, 0.009, 0.027):
        rib = [rk(u, w) for u, w in rr(-0.0145, 0.0215, v - 0.0033, v + 0.0033, 0.003, n=4)]
        for sx in (-1, 1):
            add(g, 'grip_wzN__rubber', hs([slab(rib, 'zy', *sorted((sx * 0.0208, sx * 0.0226)))], bevel=0.0007))
    add(g, 'batt_wzB__dark', hs([slab([rk(u, v) for u, v in rr(-0.0242, 0.0261, -0.079, -0.0445, 0.005)], 'zy', -0.0215, 0.0215)],
                                bevel=0.0022, segs=3))   # (flush with the overmold's back; the frame runs down into it)
    for sx in (-1, 1):
        add(g, 'batt_wzB__dark', hs([slab([rk(u, v) for u, v in rr(-0.007, 0.007, -0.064, -0.051, 0.0025)], 'zy',
                                          *sorted((sx * 0.021, sx * 0.0232)))], bevel=0.0008, segs=2))
    return g


BUILD = {'stun': stun}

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
