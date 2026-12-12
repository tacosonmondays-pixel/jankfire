# THE LAWN MOWER MIX (the auto shotgun, key 'autoshot'). Owner, 11 Dec 2026: "Do the joke guns in the mix look too"
# (main: the base guns' recipe; "keep its gag readable but build it as real hard surface"). A real AA-12-type automatic
# shotgun read: a long straight boxy receiver running into a straight stock, the carry handle along the top with the
# sights at its two ends, a drum under the front, a short barrel with a two-port brake, a vented handguard, a pistol
# grip in a loop guard. The mower is in its parts, each one built as a real part:
#   - the barrel's heat shield is the mower deck: a wide stamped dome with an arched top, two top vents, flank bolts
#     and a rubber lip hanging round its foot (open underneath, like a real deck);
#   - the drum is the wheel: 18 low chevron lugs on a black drum, ribbed green hubs, and a red hub cap over the
#     winding key (the axle nut); a short neck into a drum housing with a latch;
#   - the pull start on the left (the side first person sees): a domed green recoil-starter cover with six vent slots
#     and a red centre cap, the light cord out of its grommet back along the receiver through a clip to the red T-grip
#     parked in its holder by the stock's nose.
# Colours: gunmetal (the receiver, carry handle, grip), mower-deck green (the deck, handguard, stock, starter cover and
# hubs), black (barrel, drum, sights, small parts), rubber (lip, pad); red only on the starter's cap and T-grip and the
# hub caps. Fitted to the live Lawn Mower's spots and parts: the drum (node "mag") on its live pivot, the charging knob
# on the right (node "charge", slides back). The rear sight is a peep ring on the carry handle's rear post.
# Same key and spots as the live gun. Wrap zones: A (normal) = the handguard, deck, carry handle and stock; B (reverse)
# = the receiver, barrel, drum and grip; N = the sights, skirt, hubs, pull start, pad and small parts.
#   blender -b --factory-startup -P tools/roblox/gun_mower.py -- <out_dir>
import bpy, bmesh, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import slab, merge, add
from gun_solid import live_spots, rect
from gun_m4test import C, hs, slot8, lathe      # (the M4's helpers; importing it sets the phone knobs)


def quad_at(zc, yc, a, r0, r1, w0, w1=None):
    """a radial block in the zy plane round (zc, yc): from radius r0 to r1 at angle a, w0 wide inside, w1 outside"""
    w1 = w0 if w1 is None else w1
    ca, sa = math.cos(a), math.sin(a)
    def p(r, t): return (zc + r * ca - t * sa, yc + r * sa + t * ca)
    return [p(r0, -w0 / 2), p(r1, -w1 / 2), p(r1, w1 / 2), p(r0, w0 / 2)]


def twist(bm, zc, yc, k):
    """turn each vert about the x line through (zc, yc) by k * |x| (a chevron when the halves overlap at x = 0); slab
       verts are Blender's: file z = -y, file y = z"""
    for v in bm.verts:
        a = k * abs(v.co.x)
        z, y = -v.co.y - zc, v.co.z - yc
        z, y = z * math.cos(a) - y * math.sin(a), z * math.sin(a) + y * math.cos(a)
        v.co.y, v.co.z = -(zc + z), yc + y
    return bm


def mower():
    key = 'autoshot'
    g = K.SolidGun('w_' + key)
    g.slot('frame', '484e56', 'm'); g.rough['frame'] = 0.5          # (gunmetal, a step lighter than the drum and small parts)
    g.slot('green', '4a5c3c', 'p'); g.rough['green'] = 0.55         # (mower-deck green, the live gun's green a step up)
    g.slot('dark', '26282d', 'm'); g.rough['dark'] = 0.45
    g.slot('rubber', '1d1f22', 'r'); g.rough['rubber'] = 0.8
    g.slot('red', '8e2f2a', 'p'); g.rough['red'] = 0.5             # (the pull start only)
    g.slot('cord', 'b4ae9e', 'r'); g.rough['cord'] = 0.85          # (the starter rope)
    g.slot('void', '060708', 'm')
    g.spots = live_spots(key)
    SY = g.spots['sight'][1]                                   # the sight line 0.078
    SZ = g.spots['sight'][2]                                   # the rear notch 0.110
    MZ = g.spots['muzzle'][2]                                  # the muzzle -0.76
    BY = g.spots['muzzle'][1]                                  # the bore line 0.02
    RW = 0.035                                                 # the receiver's half width

    # ---------------------------------------------------------------- THE RECEIVER (node body, zone B)
    recv = slab(C([(-0.432, 0.036, 0.004), (0.2, 0.036, 0.012), (0.214, 0.02, 0.006), (0.214, -0.042, 0.006), (0.2, -0.055, 0.01),
                   (-0.41, -0.055, 0.006), (-0.432, -0.034, 0.006)]), 'zy', -RW, RW)
    well = slab(C(rect(-0.17, -0.03, -0.074, -0.05, 0.006)), 'zy', -0.031, 0.031)          # (the drum's well housing)
    ledges = [slab(C(rect(-0.212, 0.192, -0.006, 0.002, 0.003)), 'zy', x0, x1)                 # (a raised ledge down each side)
              for x0, x1 in ((RW - 0.001, RW + 0.0025), (-RW - 0.0025, -RW + 0.001))]
    cuts = []
    for x0, x1 in ((RW - 0.002, 0.06), (-0.06, -RW + 0.002)):                              # (a broad lower panel each side)
        cuts.append(slab(C(rect(-0.205, 0.18, -0.047, -0.012, 0.006)), 'zy', x0, x1))
    cuts.append(slab(C(rect(-0.135, -0.055, 0.01, 0.03, 0.004)), 'zy', RW - 0.004, 0.06))     # (the port, right)
    cuts.append(slab(C(rect(-0.045, 0.07, 0.012, 0.026, 0.006)), 'zy', RW - 0.003, 0.06))     # (the charging slot, right)
    add(g, 'body_wzB__frame', hs([recv, well] + ledges, cuts=cuts, bevel=0.006, segs=2, cb=0.0008))
    add(g, 'body_wzN__dark', hs([slab(C(rect(-0.03, -0.017, -0.074, -0.052, 0.003)), 'zy', -0.012, 0.012)], bevel=0.0015))   # (drum latch)
    add(g, 'body_wzN__dark', hs([slab(C(rect(-0.13, -0.06, 0.012, 0.028, 0.003)), 'zy', RW - 0.0045, RW - 0.002)], bevel=0.0008))
    for x0, x1 in ((RW - 0.004, RW + 0.0005), (-RW - 0.0005, -RW + 0.004)):                # (four rivets in the panels)
        for z in (-0.18, 0.16):
            add(g, 'body_wzN__dark', lathe([(x0, 0), (x0, 0.0052), (x1, 0.0052), (x1, 0)], y=-0.03, z=z, axis='x', sides=12))

    # ---------------------------------------------------------------- THE CHARGING KNOB (node charge, right; slides back)
    stem = slab(C(rect(-0.031, -0.004, 0.013, 0.025, 0.003)), 'zy', RW - 0.004, 0.046)
    add(g, 'charge_wzN__dark', hs([stem], bevel=0.0015))
    add(g, 'charge_wzN__dark', lathe([(0.044, 0), (0.044, 0.011), (0.0555, 0.011), (0.0585, 0.0075), (0.0585, 0)], y=0.019, z=-0.0175,
                                     axis='x', sides=20))

    # ---------------------------------------------------------------- THE HANDGUARD (node guard, zone A): three vents a side
    hg = slab(C([(-0.445, 0.03, 0.006), (-0.22, 0.03, 0.004), (-0.22, -0.064, 0.006), (-0.42, -0.064, 0.012),
                 (-0.445, -0.046, 0.01)]), 'zy', -0.04, 0.04)
    vents = []
    for z0 in (-0.41, -0.367, -0.324):
        for x0, x1 in ((0.0365, 0.06), (-0.06, -0.0365)):
            vents.append(slab(C(slot8(z0, z0 + 0.028, -0.048, 0.014, 0.007)), 'zy', x0, x1))
    add(g, 'guard_wzA__green', hs([hg], cuts=vents, bevel=0.008, segs=2, cb=0.0008))
    for x0, x1 in ((0.0355, 0.0375), (-0.0375, -0.0355)):                                 # (the dark floors)
        add(g, 'guard_wzN__dark', hs([slab(C(rect(-0.414, -0.292, -0.052, 0.018)), 'zy', x0, x1)], bevel=0))

    # ---------------------------------------------------------------- THE MOWER DECK (node mower, zone A) AND ITS SKIRT
    DZ1, FY, XS = -0.442, -0.026, 0.8                         # (the deck's tail, its foot, its width to height)
    crown = [(z, 0.08 - 0.5 * (z + 0.59) ** 2) for z in (-0.64, -0.61, -0.58, -0.55, -0.52, -0.49, -0.462)]   # (the top arches)
    DOME = ([(-0.704, 0), (-0.703, 0.022), (-0.699, 0.04), (-0.69, 0.055), (-0.677, 0.066), (-0.66, 0.074)] + crown +
            [(-0.449, 0.066), (DZ1, 0.058), (DZ1, 0)])
    def domed(prof, sides=32):
        bm = lathe(prof, y=FY, sides=sides)
        for v in bm.verts: v.co.x *= XS
        return bm
    under = slab(C(rect(-0.75, -0.4, -0.2, FY)), 'zy', -0.1, 0.1)
    dvents = [slab(C(slot8(z0, z0 + 0.042, -0.0185, 0.0185, 0.007)), 'zx', 0.0455, 0.08) for z0 in (-0.628, -0.564)]
    add(g, 'mower_wzA__green', hs([domed(DOME)], cuts=[under] + dvents, bevel=0.004, segs=1, cb=0))
    add(g, 'mower_wzN__dark', hs([slab(C(rect(-0.632, -0.518, -0.0205, 0.0205)), 'zx', 0.0445, 0.0465)], bevel=0))
    # (the skirt: a rubber lip hanging round the dome's foot, 8 mm proud, open underneath like a real deck and open at the
    #  back, so no hole sits inside one flat face)
    lip_o = domed([(z - 0.006 if z < -0.6 else z, r + 0.006 if r > 0 else 0) for z, r in DOME])
    lip_i = domed([(-0.7, 0), (-0.699, 0.03), (-0.69, 0.05), (-0.677, 0.061), (-0.66, 0.069), (-0.64, 0.073), (-0.43, 0.073), (-0.43, 0)])
    cut_hi = slab(C(rect(-0.75, -0.4, -0.02, 0.2)), 'zy', -0.1, 0.1)
    cut_lo = slab(C(rect(-0.75, -0.4, -0.2, -0.035)), 'zy', -0.1, 0.1)
    add(g, 'mower_wzN__rubber', hs([lip_o], cuts=[lip_i, cut_hi, cut_lo], bevel=0.003, segs=1, cb=0))
    for sx in (1, -1):                                         # (two bolts a side on the deck's flank)
        for z in (-0.62, -0.5):
            fx = XS * math.sqrt((0.08 - 0.5 * (z + 0.59) ** 2) ** 2 - FY ** 2)       # (the flank at y 0)
            add(g, 'mower_wzN__dark', lathe([(sx * (fx - 0.003), 0), (sx * (fx - 0.003), 0.0055), (sx * (fx + 0.0025), 0.0055),
                                             (sx * (fx + 0.0025), 0)][::sx], y=0.0, z=z, axis='x', sides=10))

    # ---------------------------------------------------------------- THE BARREL AND ITS BRAKE (node barrel, zone B)
    add(g, 'barrel_wzB__dark', lathe([(MZ + 0.062, 0.0125), (MZ + 0.062, 0.022), (DZ1 + 0.002, 0.022), (DZ1 + 0.002, 0.0125)], y=BY, sides=20, closed=True))
    brake = lathe([(MZ, 0.0165), (MZ, 0.031), (MZ + 0.064, 0.031), (MZ + 0.064, 0.0165)], y=BY, sides=24, closed=True)
    ports = [slab(C(rect(z0, z0 + 0.014, BY - 0.0115, BY + 0.0115, 0.003)), 'zy', x0, x1)            # (blind side ports)
             for z0 in (MZ + 0.012, MZ + 0.036) for x0, x1 in ((0.02, 0.05), (-0.05, -0.02))]
    add(g, 'barrel_wzB__dark', hs([brake], cuts=ports, bevel=0.0025, segs=1, cb=0.0006))
    add(g, 'barrel_wzN__void', lathe([(MZ + 0.066, 0), (MZ + 0.066, 0.0128), (MZ + 0.072, 0.0128), (MZ + 0.072, 0)], y=BY, sides=20))

    # ---------------------------------------------------------------- THE CARRY HANDLE (node deck, zone A) AND THE SIGHTS
    hdl = slab(C([(-0.378, 0.03), (-0.378, 0.07, 0.01), (0.138, 0.07, 0.01), (0.138, 0.03)]), 'zy', -0.017, 0.017)
    win = slab(C([(-0.33, 0.03), (-0.33, 0.056, 0.008), (0.07, 0.056, 0.008), (0.07, 0.03)]), 'zy', -0.03, 0.03)
    add(g, 'deck_wzA__frame', hs([hdl], cuts=[win], bevel=0.005, segs=2, cb=0.0008))
    # (the rear sight: a peep ring centred on the sight line. 12 Dec 2026, round 2: the thick ring (opening 0.48 of its
    # width) is a thin washer, the opening 0.78 (0.75 aimed), the wall 0.11, 6 mm deep. The 8 mm between the handle's top and the line
    # caps it: its foot stands straight in the handle's top, no web above it (one would stand in the opening))
    add(g, 'sight_wzN__dark', hs([lathe([(0.107, 0.0082), (0.107, 0.0105), (0.113, 0.0105), (0.113, 0.0082)], y=SY, sides=40,
                                        closed=True)], bevel=0.0008))
    # (the front sight: a post on the front post, its top on the sight line, two ears guarding it. Round 2: the ears
    # top out 2 mm under the post's tip (they stood 4.5 mm over the line), the base 2 mm lower, so aimed the post's tip
    # stands clear in the ring's middle with the ears either side of it, light between)
    blade = slab(C([(-0.354, 0.068), (-0.336, 0.068), (-0.34, SY + 0.0005, 0.0012), (-0.35, SY + 0.0005, 0.0012)]), 'zy', -0.0038, 0.0038)
    base = slab(C(rect(-0.36, -0.33, 0.064, 0.072)), 'zy', -0.018, 0.018)
    ears = [slab(C([(-0.358, 0.07), (-0.332, 0.07), (-0.337, SY - 0.002, 0.0012), (-0.353, SY - 0.002, 0.0012)]), 'zy',
                 *sorted((sx * 0.011, sx * 0.017))) for sx in (1, -1)]
    for part in [base, blade] + ears:      # (apart: a union's top face round three islands triangulated across)
        add(g, 'sight_wzN__dark', hs([part], bevel=0.0014))

    # ---------------------------------------------------------------- THE DRUM (node mag, zone B): the wheel
    DY, DZ, DR = -0.155, -0.1, 0.08
    add(g, 'mag_wzB__dark', lathe([(-0.04, 0), (-0.04, DR - 0.008), (-0.036, DR), (0.036, DR), (0.04, DR - 0.008), (0.04, 0)], y=DY, z=DZ,
                                  axis='x', sides=36))
    neck = slab(C(rect(-0.13, -0.07, -0.1, -0.042, 0.004)), 'zy', -0.024, 0.024)   # (its top hides in the receiver)
    add(g, 'mag_wzB__dark', hs([neck], bevel=0.0022, segs=1))
    tread = []
    for k in range(18):                                        # (low chevron lugs)
        q = C(quad_at(DZ, DY, 2 * math.pi * (k + 0.5) / 18, DR - 0.003, DR + 0.0052, 0.012, 0.01))
        lug = slab(q, 'zy', -0.0335, 0.0335)                  # (one lug, cut at its middle, each half turned the other way)
        bmesh.ops.bisect_plane(lug, geom=lug.verts[:] + lug.edges[:] + lug.faces[:], plane_co=(0, 0, 0), plane_no=(1, 0, 0))
        tread.append(twist(lug, DZ, DY, 3.2))
    add(g, 'mag_wzB__dark', hs(tread, bevel=0))
    for sx in (1, -1):                                         # (ribbed green hubs, a red cap over the winding key / axle nut)
        add(g, 'mag_wzN__green', lathe([(sx * 0.038, 0), (sx * 0.038, 0.058), (sx * 0.0425, 0.056), (sx * 0.045, 0.05), (sx * 0.045, 0)][::sx],
                                       y=DY, z=DZ, axis='x', sides=40))
        ribs = [slab(C(quad_at(DZ, DY, 2 * math.pi * k / 6, 0.022, 0.049, 0.0075, 0.006)), 'zy', *sorted((sx * 0.043, sx * 0.048)))
                for k in range(6)]
        add(g, 'mag_wzN__green', hs(ribs, bevel=0))
        add(g, 'mag_wzN__red', lathe([(sx * 0.044, 0), (sx * 0.044, 0.023), (sx * 0.0495, 0.021), (sx * 0.052, 0.016), (sx * 0.053, 0)][::sx],
                                     y=DY, z=DZ, axis='x', sides=24))
        add(g, 'mag_wzN__dark', hs([slab(C(rect(DZ - 0.016, DZ + 0.016, DY - 0.004, DY + 0.004, 0.003)), 'zy',
                                         *sorted((sx * 0.05, sx * 0.0565)))], bevel=0.0012))
    g.origins['mag'] = (0.0, -0.04552, -0.07582)               # (the live pivot)

    # ---------------------------------------------------------------- THE GRIP, ITS GUARD AND THE TRIGGER (node grip, zone B)
    tol = K.CURVE_TOL; K.CURVE_TOL = 0.0009
    grip = slab(C([(0.078, -0.045), (0.084, -0.075, 0, 's'), (0.098, -0.11, 0, 's'), (0.112, -0.15, 0, 's'), (0.126, -0.198, 0.008),
                   (0.19, -0.19, 0.01), (0.174, -0.135, 0, 's'), (0.156, -0.085, 0, 's'), (0.146, -0.056, 0.012), (0.146, -0.045)]),
                'zy', -0.026, 0.026)
    K.CURVE_TOL = tol
    for v in grip.verts:                                        # (the palm swell; slab verts: z = y)
        v.co.x *= 1 + 0.12 * math.exp(-((v.co.z + 0.12) / 0.04) ** 2)
    add(g, 'grip_wzB__frame', hs([grip], bevel=0.013, segs=2, cb=0.001))
    gout = slab(C([(-0.002, -0.05), (-0.002, -0.11, 0.016), (0.1, -0.11, 0.006), (0.1, -0.05)]), 'zy', -0.0085, 0.0085)
    ghole = slab(C([(0.01, -0.045), (0.01, -0.098, 0.01), (0.09, -0.098, 0.004), (0.09, -0.045)]), 'zy', -0.03, 0.03)
    add(g, 'grip_wzB__frame', hs([gout], cuts=[ghole], bevel=0.003, segs=1, cb=0.0006))
    trig = slab(C([(0.036, -0.05), (0.048, -0.05), (0.05, -0.068, 0, 's'), (0.057, -0.086, 0.003), (0.048, -0.089, 0, 's'),
                   (0.041, -0.07, 0, 's')]), 'zy', -0.0045, 0.0045)
    add(g, 'grip_wzN__dark', hs([trig], bevel=0.0015))

    # ---------------------------------------------------------------- THE STOCK (node stock, zone A) AND ITS PAD
    st = slab(C([(0.2, 0.036), (0.268, 0.036, 0.02), (0.3, 0.046, 0.015), (0.462, 0.046, 0.01), (0.462, -0.15, 0.008), (0.425, -0.15, 0.02),
                 (0.25, -0.062, 0.03), (0.2, -0.055)]), 'zy', -0.031, 0.031)
    panel = [slab(C([(0.296, 0.026, 0.01), (0.44, 0.026, 0.01), (0.44, -0.122, 0.01), (0.412, -0.122, 0.012), (0.296, -0.056, 0.012)]), 'zy',
                  x0, x1) for x0, x1 in ((0.0295, 0.06), (-0.06, -0.0295))]
    add(g, 'stock_wzA__green', hs([st], cuts=panel, bevel=0.009, segs=2, cb=0.0008))
    pad = slab(C([(0.456, 0.05, 0.008), (0.498, 0.05, 0.01), (0.505, -0.05, 0, 's'), (0.499, -0.156, 0.01), (0.456, -0.156, 0.008)]), 'zy',
               -0.034, 0.034)
    add(g, 'stock_wzN__rubber', hs([pad], bevel=0.006, segs=1))

    # ---------------------------------------------------------------- THE PULL START (node starter, left)
    # (a domed green starter cover, six vent slots onto a dark plate, a red centre cap; the cord leaves through a grommet on
    #  the rim, runs back along the receiver standing off its side, through a clip, into the red T grip's stem; the grip's
    #  crossbar rests in a holder under the stock's nose)
    HZ, HY, HR = 0.056, -0.008, 0.043                          # (the cover's centre and radius)
    cover = lathe([(-0.058, 0), (-0.058, 0.016), (-0.0572, 0.026), (-0.055, 0.034), (-0.051, 0.04), (-0.046, HR), (-0.031, HR), (-0.031, 0)],
                  y=HY, z=HZ, axis='x', sides=32)
    slots = [slab(C(quad_at(HZ, HY, 2 * math.pi * k / 6 + math.pi / 6, 0.019, 0.0355, 0.006, 0.008)), 'zy', -0.07, -0.0525)
             for k in range(6)]
    add(g, 'starter_wzN__green', hs([cover], cuts=slots, bevel=0.0018, segs=1, cb=0))
    add(g, 'starter_wzN__dark', lathe([(-0.0535, 0), (-0.0535, 0.036), (-0.0505, 0.036), (-0.0505, 0)], y=HY, z=HZ, axis='x', sides=24))
    add(g, 'starter_wzN__red', lathe([(-0.0645, 0), (-0.0638, 0.012), (-0.0615, 0.016), (-0.056, 0.016), (-0.056, 0)], y=HY, z=HZ, axis='x',
                                     sides=24))
    RY, RX = -0.017, -0.044                                     # (the cord's line, standing off the receiver's left side)
    add(g, 'starter_wzN__dark', lathe([(0.093, 0), (0.093, 0.0078), (0.105, 0.0078), (0.105, 0)], x=RX, y=RY, sides=16))      # (grommet)
    add(g, 'starter_wzN__cord', lathe([(0.1, 0), (0.1, 0.0055), (0.212, 0.0055), (0.212, 0)], x=RX, y=RY, sides=12))           # (the cord)
    add(g, 'starter_wzN__dark', hs([slab(C(rect(0.15, 0.163, RY - 0.0095, RY + 0.0095, 0.003)), 'zy', -0.0525, -0.031)], bevel=0.0015))  # (clip)
    add(g, 'starter_wzN__red', lathe([(0.205, 0), (0.205, 0.0085), (0.226, 0.0085), (0.226, 0)], x=RX, y=RY, sides=16))       # (T stem)
    add(g, 'starter_wzN__red', hs([slab(K.circle(0.234, -0.046, 0.0115, n=14), 'zx', RY - 0.045, RY + 0.045)], bevel=0.005, segs=1))  # (T bar)
    add(g, 'starter_wzN__dark', hs([slab(C(rect(0.221, 0.247, RY - 0.054, RY - 0.041, 0.003)), 'zy', -0.06, -0.028)], bevel=0.0015))  # (holder)
    return g


BUILD = {'mower': mower}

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
