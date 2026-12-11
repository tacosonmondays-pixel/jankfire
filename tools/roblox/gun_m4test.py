# THE M4 TEST (owner, 11 Dec 2026, on the smooth solid Hat Trick: "It just doesnt look like an actual gun do you know
# what I mean"). ONE test gun in the new direction before any more rebuilds: the teal rifle of the owner's first-person
# screenshot (the Toy Blaster skin of the AR) as an M4-style carbine, CHUNKY BUT MECHANICAL:
#   - an iconic real silhouette (flat-top M4: A2 front sight base, birdcage, collapsible stock on a buffer tube,
#     curved 30-round magazine, A2 grip), at the game's chunky scale (about 1.45 x real, a little wider);
#   - hard surface: flat faces, crisp small bevels that catch light, planar receivers, sharp transitions; no blobs;
#   - every part that makes a gun read as a gun, modelled and readable in first person: upper with ejection port and
#     dust cover, brass deflector, forward assist, charging handle; notched top rail; handguard with M-LOK
#     slots (pockets onto a dark core, the phone build); trigger, guard, mag release, bolt catch, selector; ribbed
#     magazine with its baseplate; textured grip; stock with a rubber buttpad; front and rear sights; ported muzzle;
#     pins and screws at a chunky scale;
#   - parts join solidly (each sits in or on the one it belongs to) but stay SEPARATE pieces, so the joins read as
#     panel lines, not one melted body;
#   - teal Cerakote-style receivers and handguard (the screenshot gun's colour), dark metal, black polymer, rubber.
# Same spots as the live AR (so the game's hold fits it). The owner approved the test (11 Dec: "New gun looks so much
# better"); this is now the FINISHED build for live (8,694 tris, the phone pass below: a V parting seam between upper
# and lower, 3.4 mm chamfers, satin metal teal), handed to guns-remodel, who upload it and own the kit/holds.
# Wrap zones: A (normal wrap) = the teal receivers + the handguard; B (reverse) = sights, rail, grip, mag, stock,
# charge, guard, muzzle; N = barrel, pins, small dark/steel bits, the buttpad, the slots' dark core.
#   blender -b --factory-startup -P tools/roblox/gun_m4test.py -- <out_dir>
import bpy, bmesh, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import slab, merge, lathe, circle, add
from gun_solid import live_spots, rect

# THE PHONE BUDGET (the owner approved the test on 11 Dec; main: trim from 28k toward the live kit's ~4.6k): coarser
# outlines, round parts at half the sides, one-segment chamfers (crisp, and they catch the light), corner-cut slots
# where a filleted one costs 30+ points, the small cuts without their hairline bevel
K.CURVE_TOL, K.ARC_STEPS, K.CLEAN_CUTS = 0.0009, 4, True


def lathe(prof, sides=24, **kw):
    return K.lathe(prof, sides=max(6, 2 * round(sides / 4)), **kw)


def C(pts, r=0.0):
    """outline anchors: 2-tuples become corners of radius r (hard surface: sharp unless asked), 3-tuples kept, and
       a 4th item 's' makes a smooth anchor"""
    out = []
    for p in pts:
        if len(p) == 4: out.append((p[0], p[1]))
        elif len(p) == 3: out.append(p)
        else: out.append((p[0], p[1], r))
    return out


def hs(parts, cuts=(), through=(), bevel=0.0024, segs=1, cb=0.0007):
    """hard surface: union, one crisp chamfer over edges turning > 30 degrees, cuts with a hairline bevel (cb 0: none)"""
    return merge(list(parts), cuts=list(cuts), through=list(through), bevel=bevel, segs=segs, angle=30,
                 cut_bevel=cb, cut_segs=1)


def slot8(z0, z1, y0, y1, c=0.003):
    """a slot outline with its corners cut at 45 degrees: 8 points, where a filleted one costs 30+"""
    c = min(c, 0.45 * min(z1 - z0, y1 - y0))
    return [(z0 + c, y0, 0), (z1 - c, y0, 0), (z1, y0 + c, 0), (z1, y1 - c, 0), (z1 - c, y1, 0), (z0 + c, y1, 0),
            (z0, y1 - c, 0), (z0, y0 + c, 0)]


def mirror_x(pts):
    return [(-p[0],) + tuple(p[1:]) for p in pts]


def radial_slot(z0, z1, ang, r0, r1, w, cy):
    """a slot cutter standing out from the z axis line at (0, cy) at angle ang (0 = +x, 90 = up), z0..z1 long"""
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a); px, py = -sa * w / 2, ca * w / 2
    return slab([(r0 * ca + px, cy + r0 * sa + py, 0), (r1 * ca + px, cy + r1 * sa + py, 0),
                 (r1 * ca - px, cy + r1 * sa - py, 0), (r0 * ca - px, cy + r0 * sa - py, 0)], 'xy', z0, z1)


def pin(g, piece, z, y, r, x_in, x_out, sides=12):
    """a pin or screw head on both sides of a part whose side face is at x_in (it starts inside, stands out to x_out)"""
    for s in (1, -1):
        prof = [(s * (x_in - 0.003), 0), (s * (x_in - 0.003), r), (s * x_out, r * 0.8), (s * x_out, 0)]
        add(g, piece, lathe(prof, y=y, z=z, axis='x', sides=sides))


def rail(z0, z1, y0):
    """a Picatinny rail (base at y0), its cross slots every 25.5 mm; returns (rail bm list, slot cutters)"""
    P = [(-0.017, y0), (0.017, y0), (0.017, y0 + 0.005), (0.0195, y0 + 0.0085), (0.0165, y0 + 0.012),
         (0.0145, y0 + 0.018), (-0.0145, y0 + 0.018), (-0.0165, y0 + 0.012), (-0.0195, y0 + 0.0085), (-0.017, y0 + 0.005)]
    body = slab(C(P), 'xy', z0, z1)
    slots, z = [], z0 + 0.008
    while z + 0.0095 < z1 - 0.006:
        slots.append(slab(C(rect(z, z + 0.0095, y0 + 0.0085, y0 + 0.04)), 'zy', -0.03, 0.03)); z += 0.0255
    return [body], slots


def m4():
    key = 'ar@ar_toy'
    g = K.SolidGun('w_' + key)
    # (gunmetal with a sheen, satin black polymer, matte near-black rubber: three tones, not one black)
    # (the teal is a satin Cerakote over aluminium: slot kind 's' = Roblox Metal with Reflectance 0.1 in game, a little
    # sheen that breaks the flat side up in first person)
    g.slot('teal', '3e8a92', 's'); g.rough['teal'] = 0.42
    g.slot('dark', '3b3f47', 'm'); g.slot('black', '1f2125', 'p')
    g.slot('rubber', '131416', 'r'); g.slot('steel', '8d939b', 's'); g.slot('hg', '2e3137', 'm')
    g.slot('void', '060708', 'm')     # (what the handguard's slots show: they read as holes, not as dents)
    g.spots = live_spots(key)
    SY, BY = g.spots['sight'][1], g.spots['muzzle'][1]        # the aim line 0.114, the bore 0.015
    UW, LW, HW = 0.028, 0.0265, 0.031                          # half widths: upper, lower, handguard
    UTOP = 0.05                                                # the rail's base (upper and handguard tops)
    SHELF = 0.035                                              # the upper's side step: narrower above it

    # ---------------------------------------------------------------- THE UPPER RECEIVER (teal, one forging)
    upper = slab(C([(-0.142, -0.012), (0.232, -0.012), (0.232, UTOP), (-0.142, UTOP)]), 'zy', -UW, UW)
    cham = []
    for s in (1, -1):    # the side step (a shelf line along the upper) and the flat-top's chamfered shoulders
        cham.append(slab(C(rect(-0.2, 0.3, SHELF, UTOP + 0.03)), 'zy', *sorted((s * (UW - 0.005), s * 0.05))))
        cham.append(slab(C([(s * 0.0175, UTOP + 0.002), (s * 0.034, UTOP + 0.002), (s * 0.034, UTOP - 0.0145)]), 'xy',
                         -0.2, 0.3))
    rb, rslots = rail(-0.142, 0.232, UTOP - 0.001)
    deflector = slab(C([(0.014, 0.024), (0.044, 0.016), (0.044, 0.046), (0.024, 0.046)], 0.003), 'zy', UW - 0.004, UW + 0.01)
    fa = lathe([(0.066, 0), (0.07, 0.0115), (0.118, 0.0115), (0.118, 0)], x=UW + 0.0005, y=0.023, sides=28)  # forward assist
    port = slab(C(rect(-0.08, 0.012, 0.0, 0.031, 0.002)), 'zy', UW - 0.0045, UW + 0.02)     # the ejection port
    chan = slab(C(rect(0.21, 0.26, 0.036, UTOP + 0.0005)), 'zy', -0.0125, 0.0125)          # the charging handle's slot
    upper = merge([upper], through=cham, bevel=0.0)    # (the shelf cut first, so the deflector and assist keep their tops)
    # the seam to the lower: a rebate along the upper's bottom edge, each side (with the lower's own, a dark parting line)
    # (a V: its upper face looks down and reads dark, its lower face looks up and reads light, so the line shows flat on)
    def vseam(z0, z1):
        return [slab([(s * (LW - 0.003), -0.012, 0), (s * 0.04, -0.018, 0), (s * 0.04, -0.006, 0)], 'xy', z0, z1)
                for s in (1, -1)]
    useam = vseam(-0.15, 0.24)
    add(g, 'body_wzA__teal', hs([upper, fa, deflector], cuts=[port, chan] + useam, bevel=0.0034))
    add(g, 'rail_wzB__dark', hs(rb, cuts=rslots, bevel=0.0012, cb=0))       # (dark, on top: it reads as a rail, not steps)
    # the dust cover (closed, in the port), its hinge rod along the bottom, its little latch; the forward assist plunger
    add(g, 'body_wzN__dark', hs([slab(C(rect(-0.078, 0.01, 0.002, 0.029, 0.0015)), 'zy', UW - 0.0045, UW - 0.002),
                                 slab(C(rect(-0.066, -0.056, 0.019, 0.026, 0.001)), 'zy', UW - 0.003, UW - 0.0005)],
                                bevel=0.0006, segs=1))
    add(g, 'body_wzN__dark', lathe([(-0.079, 0), (-0.079, 0.0026), (0.011, 0.0026), (0.011, 0)], x=UW - 0.0022, y=0.002,
                                   sides=10))
    fap = lathe([(0.116, 0), (0.116, 0.0085), (0.128, 0.0085), (0.1305, 0.0065), (0.1305, 0)], x=UW + 0.0005, y=0.023,
                sides=20)
    add(g, 'body_wzN__dark', merge([fap], bevel=0.0))

    # ---------------------------------------------------------------- THE LOWER RECEIVER (teal), its mag well flared
    # (its bottom runs back flat over the trigger and grip, then sweeps up to the buffer tower: the AR lower's line)
    lower = slab(C([(-0.118, -0.012), (0.232, -0.012), (0.232, 0.036), (0.262, 0.036, 0.008), (0.262, -0.022, 0.006),
                    (0.205, -0.03, 0.012), (0.135, -0.056, 0.008), (-0.022, -0.056), (-0.022, -0.088, 0.003),
                    (-0.127, -0.093, 0.004), (-0.127, -0.034), (-0.118, -0.012)]), 'zy', -LW, LW)
    well = slab(C(rect(-0.115, -0.031, -0.12, -0.046, 0.003)), 'zy', -0.0185, 0.0185)         # where the mag goes in
    tslot = slab(C(rect(0.016, 0.046, -0.08, -0.05, 0.002)), 'zy', -0.0065, 0.0065)           # the trigger's slot
    lcuts = [well, tslot]
    for s in (1, -1):   # the mag well's side relief (the flat between its ribs), both sides
        a, b = sorted((s * (LW - 0.002), s * (LW + 0.01)))
        lcuts.append(slab(C(rect(-0.112, -0.036, -0.084, -0.036, 0.004)), 'zy', a, b))
    lip = slab(C(rect(-0.131, -0.019, -0.095, -0.085, 0.002)), 'zy', -LW - 0.0025, LW + 0.0025)    # the mag well's flare
    boss = slab(C([(0.044, -0.05), (0.114, -0.05), (0.117, -0.066, 0.003), (0.05, -0.066, 0.003)]), 'zy', -0.0195, 0.0195)
    PINS = ((-0.106, -0.022, 0.0058), (0.226, -0.0205, 0.0058),     # (the rear one: a slim collar, the lower is only
           # 15 mm tall there and a full boss poked out under its rising bottom line)
             (0.03, -0.034, 0.0042), (0.058, -0.03, 0.0042))
    bosses = []
    for z, y, r in PINS[:2]:     # raised bosses round the two takedown pins (the trigger and hammer pins sit flush)
        for sg in (1, -1):
            a, b = sorted((sg * (LW - 0.002), sg * (LW + 0.0019)))
            br = r + (0.0052 if z < 0 else 0.0012)
            bosses.append(lathe([(a, 0), (a, br), (b, br), (b, 0)], y=y, z=z, axis='x', sides=20))
    lcuts += vseam(-0.125, 0.27)
    add(g, 'body_wzA__teal', hs([lower, lip, boss], cuts=lcuts, bevel=0.0034))
    for bo in bosses:      # (on after the chamfer: a chamfered 10-gon costs four times as much and reads the same)
        add(g, 'body_wzA__teal', merge([bo], bevel=0.0))
    # pins at a chunky scale: the front pivot, the rear takedown, the trigger and hammer pins
    for z, y, r in PINS:
        pin(g, 'body_wzN__steel', z, y, r, LW + 0.0019, LW + 0.0044)
    # the mag release (right) with its fence, the bolt catch (left), the selector both sides (on SAFE: forward)
    add(g, 'body_wzN__dark', lathe([(LW - 0.003, 0), (LW - 0.003, 0.0068), (LW + 0.0052, 0.0068), (LW + 0.0062, 0.0056),
                                    (LW + 0.0062, 0)], y=-0.03, z=-0.012, axis='x', sides=20))
    fence = slab(C([(-0.024, -0.016, 0.004), (-0.002, -0.016, 0.004), (-0.002, -0.044, 0.004), (-0.024, -0.044, 0.004)]),
                 'zy', LW - 0.003, LW + 0.0035)
    add(g, 'body_wzA__teal', hs([fence], cuts=[lathe([(LW - 0.001, 0), (LW - 0.001, 0.0082), (LW + 0.01, 0.0082),
                                                      (LW + 0.01, 0)], y=-0.03, z=-0.012, axis='x', sides=24)],
                                bevel=0.0012))
    add(g, 'body_wzN__dark', hs([slab(C([(-0.04, -0.008), (-0.002, -0.008), (-0.008, -0.03, 0.004), (-0.04, -0.03, 0.004)]),
                                      'zy', -LW - 0.0072, -LW + 0.002)], bevel=0.0015, segs=1))     # (the bolt catch)
    for s in (1, -1):
        a, b = sorted((s * (LW - 0.002), s * (LW + 0.0038)))
        hub = lathe([(a, 0), (a, 0.0085), (b, 0.0085), (b, 0)], y=-0.026, z=0.09, axis='x', sides=20)
        lever = slab(C([(0.09, -0.0225, 0.003), (0.062, -0.0215, 0.004), (0.062, -0.0285, 0.004), (0.09, -0.0295, 0.003)]),
                     'zy', *sorted((s * (LW + 0.001), s * (LW + 0.0055))))
        add(g, 'body_wzN__dark', merge([hub, lever], bevel=0.0))

    # ---------------------------------------------------------------- THE HANDGUARD (gunmetal): M-LOK slots
    # (phone build: the slots are 4 mm pockets, not holes into a hollow tube, so nothing inside it is drawn)
    HG = [(-HW, -0.012), (-0.019, -0.024), (0.019, -0.024), (HW, -0.012), (HW, UTOP - 0.012), (0.0205, UTOP),
          (-0.0205, UTOP), (-HW, UTOP - 0.012)]
    hg = slab(C(HG), 'xy', -0.49, -0.1425)
    hrb, hslots = rail(-0.486, -0.147, UTOP)
    mlok = []
    for z0 in (-0.458, -0.378, -0.298):
        for s in (1, -1):
            mlok.append(slab(slot8(z0, z0 + 0.05, BY - 0.0048, BY + 0.0048, 0.0035), 'zy', *sorted((s * (HW - 0.0065), s * 0.04))))
    for z0 in (-0.398,):
        mlok.append(slab(slot8(z0, z0 + 0.05, -0.0048, 0.0048, 0.0035), 'zx', -0.04, -0.0175))      # underneath
    add(g, 'fore_wzA__hg', hs([hg] + hrb, cuts=hslots + mlok, cb=0))
    # the core seen through the slots: one dark box, its faces 2.5 mm in front of the slots' floors
    add(g, 'fore_wzN__void', slab(rect(-0.47, -0.16, 0.004, BY + 0.011), 'zy', -(HW - 0.004), HW - 0.004))
    add(g, 'fore_wzN__void', slab(rect(-0.47, -0.16, -0.0215, 0.006), 'zy', -0.006, 0.006))     # (dark: the teal stops at the receiver)
    for z in (-0.156, -0.168):     # the handguard's clamp screws, both sides
        pin(g, 'body_wzN__steel', z, BY + (0.019 if z < -0.16 else -0.002), 0.0038, HW, HW + 0.0018, sides=6)

    # ---------------------------------------------------------------- THE BARREL, GAS BLOCK, FRONT SIGHT, MUZZLE
    # (the barrel runs 1 cm into the handguard; its gas block and tube are inside it, so not drawn)
    add(g, 'barrel_wzN__dark', lathe([(-0.665, 0), (-0.665, 0.0145), (-0.54, 0.0145), (-0.536, 0.016), (-0.48, 0.016),
                                      (-0.48, 0)], y=BY, sides=28))
    # the A2 front sight base: a clamp ring round the barrel, a tapered tower, two ears guarding the post, the
    # bayonet lug under it
    F0, F1 = -0.546, -0.5                  # (just ahead of the handguard's end)
    ring = lathe([(F0, 0), (F0, 0.021), (F1, 0.021), (F1, 0)], y=BY, sides=32)
    tower = slab(C([(F0 - 0.004, BY + 0.012), (F1 + 0.004, BY + 0.012), (F1 - 0.012, 0.095), (F0 + 0.012, 0.095)]), 'zy',
                 -0.012, 0.012)
    # (the ears: a U seen from the front, flaring out round the post: the A2's 'A')
    ears = [slab(C([(-0.0125, 0.088), (0.0125, 0.088), (0.014, SY + 0.006, 0.002), (0.0085, SY + 0.006, 0.0015),
                    (0.0058, 0.097, 0.002), (-0.0058, 0.097, 0.002), (-0.0085, SY + 0.006, 0.0015),
                    (-0.014, SY + 0.006, 0.002)]), 'xy', F0 + 0.012, F1 - 0.012)]
    lug = slab(C(rect(F0 + 0.006, F1 - 0.016, BY - 0.03, BY - 0.015, 0.002)), 'zy', -0.006, 0.006)
    add(g, 'fsight_wzB__dark', hs([ring, tower, lug] + ears, bevel=0.0018))
    FM = (F0 + F1) / 2
    add(g, 'fsight_wzB__dark', hs([slab(C([(FM - 0.004, 0.092), (FM + 0.004, 0.092), (FM + 0.0025, SY), (FM - 0.0025, SY)]), 'zy',
                                        -0.0026, 0.0026)], bevel=0.0007, segs=1))
    # the A2 birdcage: five slots, closed underneath, its bore
    cage = lathe([(-0.72, 0), (-0.72, 0.0155), (-0.717, 0.019), (-0.671, 0.019), (-0.667, 0.0165), (-0.66, 0.0165),
                  (-0.66, 0)], y=BY, sides=24)
    cslots = [radial_slot(-0.711, -0.68, a, 0.008, 0.03, 0.005, BY) for a in (90, 30, 150, -30, 210)]
    cbore = lathe([(-0.73, 0), (-0.73, 0.0078), (-0.69, 0.0078), (-0.69, 0)], y=BY, sides=16)
    add(g, 'muzzle_wzB__dark', hs([cage], cuts=cslots + [cbore], bevel=0.0012, cb=0))

    # ---------------------------------------------------------------- THE REAR SIGHT (folding BUIS) on the rail
    # (a low clamp; two thin ears; between them, open air and a round aperture ring on a thin leaf: not a block)
    bclamp = slab(C([(-0.0205, UTOP + 0.0085), (0.0205, UTOP + 0.0085), (0.0205, UTOP + 0.017), (-0.0205, UTOP + 0.017)]),
                  'xy', 0.206, 0.232)
    bears = [slab(C([(0.207, UTOP + 0.014), (0.232, UTOP + 0.014), (0.2265, SY + 0.005, 0.0025), (0.2125, SY + 0.005, 0.0025)]),
                  'zy', *sorted((s * 0.0062, s * 0.0105))) for s in (1, -1)]
    # (a window through each ear, so from the side it reads as a frame round the sight, with the leaf seen through it)
    bwin = slab(C(rect(0.2135, 0.2255, UTOP + 0.027, SY - 0.011, 0.003)), 'zy', -0.02, 0.02)
    leaf = slab(C(rect(0.218, 0.2215, UTOP + 0.014, SY - 0.004)), 'zy', -0.0035, 0.0035)
    ringap = lathe([(0.2155, 0.0032), (0.2155, 0.0068), (0.2235, 0.0068), (0.2235, 0.0032)], y=SY, sides=16, closed=True)
    knob = lathe([(0.0095, 0), (0.0095, 0.005), (0.0145, 0.005), (0.0155, 0.004), (0.0155, 0)], y=UTOP + 0.024, z=0.22,
                 axis='x', sides=20)
    add(g, 'sight_wzB__dark', hs(bears + [bclamp], cuts=[bwin], bevel=0.0012))
    add(g, 'sight_wzB__dark', hs([leaf, ringap, knob], bevel=0.0008, segs=1))

    # ---------------------------------------------------------------- THE CHARGING HANDLE (node "charge")
    # (a T: a slim stem out of the upper's back under the rail, a thin swept crossbar, the latch raised on the left)
    ch = slab(C([(0.214, 0.0405), (0.242, 0.0405), (0.242, 0.0475), (0.214, 0.0475)]), 'zy', -0.006, 0.006)
    wings = slab(C([(-0.0175, 0.041, 0.002), (0.0175, 0.041, 0.002), (0.0175, 0.0465, 0.002), (-0.0175, 0.0465, 0.002)]),
                 'xy', 0.238, 0.245)
    latch = slab(C([(-0.0175, 0.0405), (-0.0115, 0.0405), (-0.0115, 0.0505, 0.0015), (-0.0175, 0.0505, 0.0015)]), 'xy',
                 0.231, 0.244)
    add(g, 'charge_wzB__dark', hs([ch, wings, latch], bevel=0.0012))
    g.origins['charge'] = (0.0, 0.044, 0.232)

    # ---------------------------------------------------------------- THE GRIP (A2: finger swell, textured sides)
    G = [(0.048, -0.046), (0.108, -0.046), (0.113, -0.062, 0.004), (0.144, -0.158, 0.008), (0.135, -0.174, 0.006),
         (0.094, -0.177, 0.008), (0.082, -0.15, 0, 's'), (0.071, -0.121, 0, 's'), (0.0615, -0.106, 0, 's'),
         (0.0635, -0.095, 0, 's'), (0.057, -0.075, 0, 's'), (0.05, -0.058, 0, 's')]
    grip = slab(C(G), 'zy', -0.0175, 0.0175)
    gcuts = []
    for s in (1, -1):    # the texture: raked grooves across each side panel
        a, b = sorted((s * 0.0158, s * 0.03))
        for k in range(6):
            y = -0.078 - 0.0145 * k; dz = 0.3 * (-0.078 - y)
            gcuts.append(slab(C(rect(0.072 + dz, 0.128 + dz, y - 0.0019, y + 0.0019)), 'zy', a, b))
    add(g, 'grip_wzB__black', hs([grip], cuts=gcuts, bevel=0.003, cb=0))
    pin(g, 'body_wzN__steel', 0.115, -0.168, 0.0035, 0.0175, 0.019, sides=6)     # (the grip screw's head, low at the back)

    # ---------------------------------------------------------------- THE TRIGGER GUARD AND TRIGGER (dark)
    guard = slab(C([(-0.027, -0.052), (-0.01, -0.052), (-0.01, -0.0705, 0.005), (0.068, -0.0705), (0.068, -0.0865),
                    (-0.027, -0.0865, 0.008)]), 'zy', -0.011, 0.011)
    add(g, 'guard_wzB__dark', hs([guard], bevel=0.0018))
    trig = slab(C([(0.02, -0.042), (0.037, -0.042), (0.04, -0.058, 0, 's'), (0.036, -0.0685, 0.003),
                   (0.0265, -0.069, 0.0025), (0.029, -0.058, 0, 's')]), 'zy', -0.0068, 0.0068)
    add(g, 'guard_wzB__dark', hs([trig], bevel=0.0012))

    # ---------------------------------------------------------------- THE MAGAZINE (node "mag"): curved, ribbed
    M = [(-0.112, -0.05), (-0.0335, -0.05), (-0.035, -0.1, 0, 's'), (-0.05, -0.175, 0, 's'), (-0.074, -0.244),
         (-0.158, -0.244), (-0.146, -0.2, 0, 's'), (-0.126, -0.15, 0, 's'), (-0.114, -0.1, 0, 's')]
    mag = slab(C(M), 'zy', -0.0165, 0.0165)
    mcuts = []
    for s in (1, -1):
        a, b = sorted((s * 0.0148, s * 0.03))
        for off in (0.012, 0.05):          # two long ribs' grooves following the curve
            mcuts.append(slab(C([(-0.112 + off, -0.098), (-0.104 + off, -0.098, 0.0012), (-0.104 + off, -0.13, 0, 's'),
                                 (-0.116 + off, -0.18, 0, 's'), (-0.134 + off, -0.214, 0.0012), (-0.142 + off, -0.214),
                                 (-0.124 + off, -0.18, 0, 's'), (-0.112 + off, -0.13, 0, 's')]), 'zy', a, b))
        for y in (-0.224, -0.233):          # the grip band near the bottom
            mcuts.append(slab(C(rect(-0.17, -0.06, y - 0.0013, y + 0.0013)), 'zy', a, b))
    base = slab(C([(-0.163, -0.2425), (-0.068, -0.2425), (-0.0665, -0.2535, 0.003), (-0.165, -0.256, 0.003)]), 'zy',
                -0.0195, 0.0195)
    add(g, 'mag_wzB__black', hs([mag], cuts=mcuts, bevel=0.0024, cb=0))
    add(g, 'mag_wzB__black', hs([base], bevel=0.002))
    g.origins['mag'] = (0.0, -0.07, -0.08)

    # ---------------------------------------------------------------- THE STOCK: buffer tube, castle nut, the
    # collapsible stock and its lever, the rubber buttpad
    TY = 0.02
    tube = lathe([(0.255, 0), (0.255, 0.0165), (0.44, 0.0165), (0.44, 0)], y=TY, sides=28)
    nut = lathe([(0.262, 0), (0.262, 0.0225), (0.274, 0.0225), (0.274, 0)], y=TY, sides=28)
    notches = [radial_slot(0.258, 0.28, a, 0.019, 0.03, 0.005, TY) for a in (45, 135, 225, 315)]
    add(g, 'stock_wzN__dark', hs([tube], bevel=0.0012))
    add(g, 'stock_wzN__dark', hs([nut], cuts=notches, bevel=0.0012, cb=0))
    # (the M4 stock: a sleeve round the tube with cheek pads, a thin leg slanting down to the toe, a butt plate for the
    # pad; it slides on the tube, so a good length of tube shows in front of it)
    sleeve = slab(C([(0.375, 0.044, 0.006), (0.455, 0.05, 0.004), (0.462, 0.048), (0.462, -0.006), (0.375, -0.006, 0.006)]),
                  'zy', -0.021, 0.021)
    leg = slab(C([(0.412, -0.002), (0.462, -0.002), (0.462, -0.098), (0.45, -0.1, 0.006), (0.436, -0.094, 0.004)]), 'zy',
               -0.011, 0.011)
    plate = slab(C(rect(0.446, 0.462, -0.1, 0.05, 0.004)), 'zy', -0.021, 0.021)
    cheeks = [slab(C(rect(0.39, 0.445, 0.006, 0.04, 0.01)), 'zy', *sorted((sg * 0.018, sg * 0.0265))) for sg in (1, -1)]
    add(g, 'stock_wzB__black', hs([sleeve, leg, plate] + cheeks, bevel=0.003))     # (the tube runs into the sleeve)
    add(g, 'stock_wzN__dark', hs([slab(C(rect(0.384, 0.414, -0.013, -0.003, 0.002)), 'zy', -0.0075, 0.0075)], bevel=0.001))
    pad = slab(C(rect(0.4595, 0.4795, -0.102, 0.0555, 0.007)), 'zy', -0.0245, 0.0245)
    pcuts = [slab(C(rect(0.4745, 0.5, y - 0.0014, y + 0.0014)), 'zy', -0.05, 0.05)
             for y in [-0.083 + 0.024 * k for k in range(6)]]
    add(g, 'stock_wzN__rubber', hs([pad], cuts=pcuts, bevel=0.0035, cb=0))
    return g


BUILD = {'m4': m4}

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
