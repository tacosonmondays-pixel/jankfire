# THE REDLINE MIX (key 'redline'). Owner, 11 Dec 2026: "Do the joke guns in the mix look too" (main: the base guns'
# recipe; "keep the tacho"). A real competition race rifle read (a 3-gun AR): a flat-top upper with a side charger, a T
# charging handle and the bolt in its port, a lower with a magwell housing and a flared funnel lip, trigger and hammer
# pins, a long slim free-float handguard with long vent slots, a big ported compensator, flip-up iron sights (a windowed
# A-frame front, a square post), a flat red trigger in a short guard loop, a raked grip, a curved 30-round-look magazine,
# and a collapsible stock wrapping a thick buffer tube (a notched castle nut, an end plate, a side panel, a latch).
# The gag is in its parts, each built as a real part:
#   - the tacho is an aftermarket tach pod on the receiver's left side (the side first person sees): a deep cup
#     standing 7 mm off the receiver on a boss, held by a low arm from a rail clamp and a bracket bolted to the lower;
#     a deep steel bezel whose lip stands only 2 mm proud (so first person sees the red zone), a light dial with dark
#     major and minor ticks, a solid red zone band round the top end, the red needle on its spindle under a steel cap.
#     Since main's 11 Dec ask the whole pod is turned 40 deg about the vertical so its face looks back at the
#     first-person eye, on a swivel (a plate screwed to the upper, a stalk, a steel ball held in a cup on the pod's back)
#     and 1 cm lower, clear of the aimed view. The needle (node "needle": a red blade with a dark edge behind it) turns
#     about Pivot (-0.0625, 0.0177, -0.04992) on the hub's own x after PivotTilt (0, 0.6981, 0) (CFrame.Angles, set
#     next to Pivot in WeaponModels; Viewmodel applies it): drawn pointing straight up = mid-scale, the game swings it
#     -2.3..+2.3 rad (low rpm forward-down, the red zone back-down);
#   - the redline vents are a heat sleeve round the barrel seen through the handguard's slots (node "redline_vents":
#     the game colours it by HP, dark red to orange-hot).
# Colours, two tones and one accent: dark anodised receivers and rail, a mid gunmetal handguard and stock, black
# polymer (grip, mag, the pod's cup), dark small parts; the dial light, the bezel steel; red only on the needle, the
# red zone, the charger knob and the trigger. Same key and spots as the live gun; the mag on its live pivot, the side
# charger (node "charge") on the right.
# Wrap zones: A (normal) = the handguard and stock; B (reverse) = the receivers, grip, mag, barrel; N = the pod, needle,
# sleeve, sights, rail and small parts.
#   blender -b --factory-startup -P tools/roblox/gun_redline.py -- <out_dir>
import bpy, bmesh, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import slab, merge, add
from gun_solid import live_spots, rect
from gun_m4test import C, hs, slot8, lathe      # (the M4's helpers; importing it sets the phone knobs)

GZ, GY = -0.04992, 0.0277                      # the tacho's centre (the needle's live pivot)


def quad_at(zc, yc, a, r0, r1, w0, w1=None):
    """a radial block in the zy plane round (zc, yc): from radius r0 to r1 at angle a (from +z toward +y), w0 wide
       inside, w1 outside"""
    w1 = w0 if w1 is None else w1
    ca, sa = math.cos(a), math.sin(a)
    def p(r, t): return (zc + r * ca - t * sa, yc + r * sa + t * ca)
    return [p(r0, -w0 / 2), p(r1, -w1 / 2), p(r1, w1 / 2), p(r0, w0 / 2)]


def dial(th, r0, r1, w0, w1=None):
    """a block on the dial at needle angle th (0 = up, + = toward the back, as the game turns the needle)"""
    return quad_at(GZ, GY, math.pi / 2 - th, r0, r1, w0, w1)


def rail(z0, z1, y0):
    """a Picatinny rail at this gun's scale (base at y0), cut into blocks about 41 mm long"""
    P = [(-0.0125, y0), (0.0125, y0), (0.0125, y0 + 0.0035), (0.014, y0 + 0.006), (0.012, y0 + 0.0085), (0.0105, y0 + 0.0125),
         (-0.0105, y0 + 0.0125), (-0.012, y0 + 0.0085), (-0.014, y0 + 0.006), (-0.0125, y0 + 0.0035)]
    body = slab(C(P), 'xy', z0, z1)
    n = max(2, round((z1 - z0) / 0.041)); P = (z1 - z0) / n
    slots = [slab(C(rect(z0 + P * k - 0.0045, z0 + P * k + 0.0045, y0 + 0.006, y0 + 0.03)), 'zy', -0.03, 0.03) for k in range(1, n)]
    return body, slots


def pins(g, piece, z, y, r, x_in, x_out, sides=12):
    """a pin or screw head on both sides of a part whose side face is at x_in"""
    for s in (1, -1):
        prof = [(s * (x_in - 0.002), 0), (s * (x_in - 0.002), r), (s * x_out, r * 0.85), (s * x_out, 0)]
        add(g, piece, lathe(prof[::s], y=y, z=z, axis='x', sides=sides))


def redline():
    key = 'redline'
    g = K.SolidGun('w_' + key)
    g.slot('frame', '383d44', 'm'); g.rough['frame'] = 0.58       # (dark anodised: the receivers, rail)
    g.slot('mid', '5a616b', 'm'); g.rough['mid'] = 0.45           # (mid gunmetal: the handguard)
    g.slot('midp', '555b64', 'p'); g.rough['midp'] = 0.6          # (the stock, in the same mid tone)
    g.slot('poly', '232529', 'p'); g.rough['poly'] = 0.6          # (black polymer)
    g.slot('dark', '1c1e21', 'm'); g.rough['dark'] = 0.4
    g.slot('steel', '9aa1aa', 'm'); g.rough['steel'] = 0.45       # (the bezel, cap, screws)
    g.slot('face', 'd8d4c8', 'p'); g.rough['face'] = 0.5          # (the dial)
    g.slot('red', 'b0302a', 'p'); g.rough['red'] = 0.45
    g.slot('vent', '7a1414', 'p'); g.rough['vent'] = 0.5          # (the heat sleeve: the game colours it by HP)
    g.slot('rubber', '16171a', 'r'); g.rough['rubber'] = 0.8
    g.slot('bolt', '6b727b', 'm'); g.rough['bolt'] = 0.45        # (the bolt in the port)
    g.slot('void', '060708', 'm')
    g.spots = live_spots(key)
    SY, SZ = g.spots['sight'][1], g.spots['sight'][2]          # the sight line 0.0737, the rear aperture 0.1058
    MZ, BY = g.spots['muzzle'][2], g.spots['muzzle'][1]        # the muzzle -0.47, the bore 0.01
    UW, LW, HW = 0.026, 0.027, 0.029                           # half widths: upper, lower, handguard
    UTOP = 0.036                                               # the rail's base

    # ---------------------------------------------------------------- THE UPPER RECEIVER (node body, zone B)
    upper = slab(C([(-0.2, -0.012), (0.125, -0.012), (0.125, UTOP), (-0.2, UTOP)]), 'zy', -UW, UW)
    cham = [slab(C([(s * 0.013, UTOP + 0.002), (s * 0.032, UTOP + 0.002), (s * 0.032, UTOP - 0.011)]), 'xy', -0.25, 0.2)
            for s in (1, -1)]                                  # (the flat-top's chamfered shoulders)
    upper = merge([upper], through=cham, bevel=0.0)
    port = slab(C(rect(-0.1, -0.03, -0.003, 0.022, 0.002)), 'zy', UW - 0.0045, UW + 0.02)     # (the ejection port, right)
    chan = slab(C(rect(0.054, 0.117, 0.006, 0.018, 0.003)), 'zy', UW - 0.004, UW + 0.02)       # (the side charger's slot: it pulls back)
    deflector = slab(C([(-0.026, 0.02), (-0.004, 0.014), (-0.004, 0.034), (-0.018, 0.034)], 0.002), 'zy', UW - 0.003, UW + 0.006)
    def vseam(z0, z1):                                         # (the parting line to the lower: a V each side)
        return [slab([(s * (LW - 0.004), -0.0122, 0), (s * 0.04, -0.0195, 0), (s * 0.04, -0.0049, 0)], 'xy', z0, z1) for s in (1, -1)]
    add(g, 'body_wzB__frame', hs([upper, deflector], cuts=[port, chan] + vseam(-0.21, 0.13), bevel=0.003))
    carrier = slab(C(rect(-0.098, -0.032, -0.001, 0.02, 0.0015)), 'zy', UW - 0.0045, UW - 0.002)
    lug = slab(C(rect(-0.094, -0.046, 0.0065, 0.0115, 0.001)), 'zy', UW - 0.0035, UW - 0.0011)   # (the bolt face's lug line)
    add(g, 'body_wzN__bolt', hs([carrier, lug], bevel=0.0006))
    tstem = slab(C(rect(0.112, 0.136, 0.026, 0.033)), 'zy', -0.005, 0.005)
    twing = slab(C([(-0.016, 0.0265, 0.002), (0.016, 0.0265, 0.002), (0.016, 0.0325, 0.002), (-0.016, 0.0325, 0.002)]), 'xy', 0.129, 0.138)
    tlatch = slab(C([(-0.0135, 0.029), (-0.009, 0.029), (-0.009, 0.037, 0.0015), (-0.0135, 0.037, 0.0015)]), 'xy', 0.122, 0.1355)
    add(g, 'body_wzN__dark', hs([tstem, twing, tlatch], bevel=0.0012))
    rb, rs = rail(-0.2, 0.125, UTOP - 0.001)
    add(g, 'rail_wzN__frame', hs([rb], cuts=rs, bevel=0.001, cb=0))

    # ---------------------------------------------------------------- THE LOWER RECEIVER (node body), the magwell funnel
    lower = slab(C([(-0.2, -0.009), (0.125, -0.009), (0.125, -0.028, 0.006), (0.098, -0.044, 0.008), (-0.098, -0.044),
                    (-0.106, -0.052, 0.006), (-0.106, -0.1, 0.004), (-0.194, -0.1, 0.004), (-0.2, -0.034, 0.006)]), 'zy',
                 -LW, LW)                                      # (its top 3 mm up inside the upper; the magwell housing drops)
    lip = slab(C([(-LW, -0.094), (LW, -0.094), (LW + 0.0075, -0.113, 0.002), (LW + 0.0075, -0.119, 0.002), (-LW - 0.0075, -0.119, 0.002),
                  (-LW - 0.0075, -0.113, 0.002)]), 'xy', -0.198, -0.102)
    def wellcuts():                                            # (the well, and the funnel's flared mouth)
        return [slab(C(rect(-0.186, -0.112, -0.13, -0.03, 0.003)), 'zy', -0.0148, 0.0148),
                slab([(-0.0148, -0.104, 0), (0.0148, -0.104, 0), (0.029, -0.1195, 0), (-0.029, -0.1195, 0)], 'xy', -0.193, -0.105)]
    add(g, 'body_wzB__frame', hs([lower], cuts=wellcuts() + vseam(-0.21, 0.13), bevel=0.003))
    add(g, 'body_wzB__frame', hs([lip], cuts=wellcuts(), bevel=0.002))          # (its own solid, its top inside the housing)
    for z, y in ((-0.188, -0.022), (0.113, -0.022), (-0.006, -0.033), (0.02, -0.031)):   # (takedown, trigger, hammer pins)
        pins(g, 'body_wzN__steel', z, y, 0.0045, LW, LW + 0.0022)
    # (the mag release, right; the selector both sides, on SAFE)
    add(g, 'body_wzN__dark', lathe([(LW - 0.002, 0), (LW - 0.002, 0.0062), (LW + 0.0045, 0.0062), (LW + 0.0055, 0.005),
                                    (LW + 0.0055, 0)], y=-0.03, z=-0.094, axis='x', sides=16))
    for s in (1, -1):
        a, b = sorted((s * (LW - 0.002), s * (LW + 0.0032)))
        hub = lathe([(a, 0), (a, 0.007), (b, 0.007), (b, 0)], y=-0.027, z=0.066, axis='x', sides=16)
        lever = slab(C([(0.066, -0.024, 0.002), (0.044, -0.023, 0.003), (0.044, -0.029, 0.003), (0.066, -0.03, 0.002)]),
                     'zy', *sorted((s * (LW + 0.0005), s * (LW + 0.0045))))
        add(g, 'body_wzN__dark', merge([hub, lever], bevel=0.0))

    # ---------------------------------------------------------------- THE HANDGUARD (node guard, zone A): long vents
    HG = [(-HW, BY - 0.006), (-0.019, BY - 0.03), (0.019, BY - 0.03), (HW, BY - 0.006), (HW, UTOP - 0.008), (0.022, UTOP),
          (-0.022, UTOP), (-HW, UTOP - 0.008)]
    hg = slab(C(HG), 'xy', -0.405, -0.197)
    vents = []
    for z0 in (-0.392, -0.342, -0.292, -0.242):
        for s in (1, -1):
            vents.append(slab(slot8(z0, z0 + 0.034, BY - 0.0075, BY + 0.0095, 0.004), 'zy', *sorted((s * 0.0245, s * 0.04))))
    for z0 in (-0.375, -0.315, -0.255):
        vents.append(slab(slot8(z0, z0 + 0.042, -0.0065, 0.0065, 0.003), 'zx', BY - 0.04, BY - 0.0238))      # (underneath)
    hrb, hrs = rail(-0.405, -0.197, UTOP - 0.001)
    add(g, 'guard_wzA__mid', hs([hg], cuts=vents, bevel=0.0028, cb=0))
    add(g, 'rail_wzN__frame', hs([hrb], cuts=hrs, bevel=0.001, cb=0))
    for z in (-0.2025,):                                       # (the clamp screws at its back, behind the last slot)
        pins(g, 'guard_wzN__steel', z, BY + 0.012, 0.0036, HW, HW + 0.0016, sides=6)
        pins(g, 'guard_wzN__steel', z, BY - 0.004, 0.0036, HW, HW + 0.0016, sides=6)
    # (the heat sleeve round the barrel, seen through the slots: 1.7 mm proud of their floors)
    add(g, 'redline_vents_wzN__vent', lathe([(-0.398, 0), (-0.398, 0.0262), (-0.204, 0.0262), (-0.204, 0)], y=BY, sides=24))

    # ---------------------------------------------------------------- THE BARREL AND THE COMPENSATOR (node barrel, zone B)
    add(g, 'barrel_wzB__dark', lathe([(MZ + 0.04, 0), (MZ + 0.04, 0.0105), (-0.398, 0.0105), (-0.398, 0)], y=BY, sides=20))
    comp = lathe([(MZ, 0), (MZ, 0.0145), (MZ + 0.004, 0.0178), (MZ + 0.05, 0.0178), (MZ + 0.054, 0.0145), (MZ + 0.054, 0)], y=BY,
                 sides=28)
    cports = []
    for z0 in (MZ + 0.008, MZ + 0.021, MZ + 0.034):            # (three side windows a side, blind; three top ports)
        for x0, x1 in ((0.006, 0.03), (-0.03, -0.006)):
            cports.append(slab(C(rect(z0, z0 + 0.009, BY - 0.0085, BY + 0.0085, 0.002)), 'zy', x0, x1))
        cports.append(slab(C(rect(z0 + 0.001, z0 + 0.008, -0.0035, 0.0035, 0.0015)), 'zx', BY + 0.008, BY + 0.03))
    add(g, 'barrel_wzB__dark', hs([comp], cuts=cports, bevel=0.0016, cb=0))
    add(g, 'barrel_wzN__void', lathe([(MZ - 0.0006, 0), (MZ - 0.0006, 0.0065), (MZ + 0.004, 0.0065), (MZ + 0.004, 0)], y=BY, sides=16))

    # ---------------------------------------------------------------- THE SIGHTS (node sight): flip-ups on the rail
    RT = UTOP - 0.001 + 0.0125                                 # the rail's top
    # (the rear: a low clamp, two ears, the aperture ring on its leaf, centred on the sight line)
    rclamp = slab(C(rect(SZ - 0.011, SZ + 0.011, RT - 0.004, RT + 0.005, 0.002)), 'zy', -0.0135, 0.0135)
    rears = [slab(C([(SZ - 0.009, RT + 0.003), (SZ + 0.009, RT + 0.003), (SZ + 0.006, SY + 0.0095, 0.002),
                     (SZ - 0.006, SY + 0.0095, 0.002)]), 'zy', *sorted((s * 0.0085, s * 0.0115))) for s in (1, -1)]
    leaf = slab(C(rect(SZ - 0.002, SZ + 0.002, RT + 0.003, SY - 0.006)), 'zy', -0.004, 0.004)
    ring = lathe([(SZ - 0.003, 0.0042), (SZ - 0.003, 0.0078), (SZ + 0.003, 0.0078), (SZ + 0.003, 0.0042)], y=SY, sides=80, closed=True)
    add(g, 'sight_wzN__dark', hs([rclamp] + rears, bevel=0.0012))
    add(g, 'sight_wzN__dark', hs([leaf], bevel=0.0006, segs=1))
    add(g, 'sight_wzN__dark', ring)
    # (the front: a clamp on the handguard's rail, an A-frame round the post, the post's top on the sight line)
    F0, F1 = -0.398, -0.374
    fclamp = slab(C(rect(F0, F1, RT - 0.004, RT + 0.005, 0.002)), 'zy', -0.0135, 0.0135)
    fears = [slab(C([(F0 + 0.002, RT + 0.003), (F1 - 0.002, RT + 0.003), (F1 - 0.004, SY + 0.0065, 0.002), (F0 + 0.004, SY + 0.0065, 0.002)]),
                  'zy', *sorted((s * 0.0072, s * 0.0122))) for s in (1, -1)]
    fwin = slab(C(rect(F0 + 0.0085, F1 - 0.0085, RT + 0.009, SY - 0.001, 0.002)), 'zy', -0.03, 0.03)    # (a window: the A-frame)
    post = slab(C(rect(-0.3878, -0.3842, RT + 0.003, SY)), 'zy', -0.0032, 0.0032)                       # (square-topped)
    add(g, 'sight_wzN__dark', hs([fclamp] + fears, cuts=[fwin], bevel=0.0012))
    add(g, 'sight_wzN__dark', hs([post], bevel=0.0005, segs=1))

    # ---------------------------------------------------------------- THE SIDE CHARGER (node charge, right; pulls back)
    arm = slab(C(rect(0.06, 0.082, 0.0065, 0.0175, 0.002)), 'zy', UW - 0.0035, 0.043)
    add(g, 'charge_wzN__dark', hs([arm], bevel=0.0012))
    add(g, 'charge_wzN__red', lathe([(0.041, 0), (0.041, 0.0095), (0.052, 0.0095), (0.0545, 0.0072), (0.0545, 0)], y=0.012, z=0.071,
                                    axis='x', sides=20))

    # ---------------------------------------------------------------- THE GRIP (node grip, zone B), GUARD AND TRIGGER
    G = [(0.004, -0.044), (0.083, -0.044), (0.087, -0.054, 0.004), (0.12, -0.156, 0.008), (0.112, -0.172, 0.006),
         (0.072, -0.174, 0.008), (0.06, -0.15, 0, 's'), (0.047, -0.12, 0, 's'), (0.037, -0.101, 0, 's'), (0.036, -0.09, 0, 's'),
         (0.026, -0.07, 0, 's'), (0.012, -0.054, 0, 's')]
    grip = slab(C(G), 'zy', -0.0168, 0.0168)
    gcuts = []
    for s in (1, -1):                                          # (the stippled panel's frame: a shallow recess each side)
        gcuts.append(slab(C([(0.054, -0.07, 0.004), (0.084, -0.07, 0.004), (0.108, -0.15, 0.006), (0.08, -0.154, 0.006),
                             (0.063, -0.11, 0, 's')]), 'zy', *sorted((s * 0.0136, s * 0.03))))
    add(g, 'grip_wzB__poly', hs([grip], cuts=gcuts, bevel=0.0028, segs=1, cb=0))
    # (the guard: a front leg down from the lower, a rounded bow, its rear leg into the grip's front)
    tg = slab(C([(-0.047, -0.042), (-0.037, -0.042), (-0.037, -0.062, 0.006), (0.012, -0.062, 0.004), (0.012, -0.05), (0.024, -0.05),
                 (0.03, -0.074, 0.009), (-0.047, -0.075, 0.014)]), 'zy', -0.0095, 0.0095)
    add(g, 'grip_wzB__frame', hs([tg], bevel=0.002))
    trig = slab(C([(-0.013, -0.042), (0.0, -0.042), (0.0, -0.0585, 0.002), (-0.013, -0.0585, 0.002)]), 'zy', -0.0065, 0.0065)
    add(g, 'grip_wzN__red', hs([trig], bevel=0.0014))

    # ---------------------------------------------------------------- THE MAGAZINE (node mag, zone B): curved, ribbed
    M = [(-0.181, -0.04), (-0.115, -0.04), (-0.116, -0.09, 0, 's'), (-0.128, -0.16, 0, 's'), (-0.15, -0.226, 0, 's'),
         (-0.168, -0.27), (-0.246, -0.27), (-0.222, -0.21, 0, 's'), (-0.2, -0.15, 0, 's'), (-0.187, -0.09, 0, 's')]
    mag = slab(C(M), 'zy', -0.0135, 0.0135)
    mcuts = []
    for s in (1, -1):
        a, b = sorted((s * 0.0122, s * 0.03))
        for off in (0.014, 0.042):                             # (two long ribs' grooves following the curve)
            mcuts.append(slab(C([(-0.181 + off, -0.096), (-0.175 + off, -0.096, 0.001), (-0.18 + off, -0.15, 0, 's'),
                                 (-0.196 + off, -0.2, 0, 's'), (-0.212 + off, -0.236, 0.001), (-0.218 + off, -0.236),
                                 (-0.202 + off, -0.2, 0, 's'), (-0.186 + off, -0.15, 0, 's')]), 'zy', a, b))
    base = slab(C([(-0.25, -0.268), (-0.164, -0.268), (-0.161, -0.279, 0.003), (-0.253, -0.282, 0.003)]), 'zy', -0.0165, 0.0165)
    add(g, 'mag_wzB__poly', hs([mag], cuts=mcuts, bevel=0.0022, cb=0))
    add(g, 'mag_wzB__poly', hs([base], bevel=0.0018))
    g.origins['mag'] = (0.0, -0.04, -0.15)                     # (the live pivot)

    # ---------------------------------------------------------------- THE STOCK (node stock, zone A): tube, nut, the
    # collapsible stock with a cheek riser, the rubber pad
    TY = 0.008
    add(g, 'stock_wzN__dark', hs([lathe([(0.12, 0), (0.12, 0.018), (0.34, 0.018), (0.34, 0)], y=TY, sides=48)], bevel=0.001))
    nut = lathe([(0.128, 0), (0.128, 0.0225), (0.139, 0.0225), (0.139, 0)], y=TY, sides=64)
    notches = [slab(C(quad_at(0.0, TY, math.radians(a), 0.0195, 0.03, 0.0075)), 'xy', 0.1305, 0.142) for a in range(0, 360, 60)]
    add(g, 'stock_wzN__dark', hs([nut], cuts=notches, bevel=0.0008))
    eplate = slab(C([(-0.021, -0.02, 0.006), (0.021, -0.02, 0.006), (0.021, 0.03, 0.006), (-0.021, 0.03, 0.006)]), 'xy', 0.124, 0.1285)
    add(g, 'stock_wzN__dark', hs([eplate], bevel=0.0008))
    sleeve = lathe([(0.2, 0), (0.2, 0.019), (0.208, 0.0235), (0.378, 0.0235), (0.378, 0)], y=TY, sides=48)
    riser = slab(C([(0.258, 0.022), (0.278, 0.044, 0.008), (0.362, 0.047, 0.006), (0.372, 0.03)]), 'zy', -0.0145, 0.0145)
    leg = slab(C([(0.262, -0.006), (0.38, -0.006), (0.38, -0.1), (0.358, -0.093, 0.006), (0.282, -0.03, 0.01)]), 'zy',
               -0.011, 0.011)                                  # (narrower than the body: a step; it ends inside the plate)
    plate = slab(C(rect(0.366, 0.38, -0.11, 0.04, 0.004)), 'zy', -0.0185, 0.0185)
    panel = [slab(C([(0.3, -0.02, 0.003), (0.354, -0.02, 0.003), (0.354, -0.074, 0.004)]), 'zy', *sorted((s * 0.0094, s * 0.03)))
             for s in (1, -1)]                                 # (a broad recessed panel each side)
    add(g, 'stock_wzA__midp', hs([sleeve, riser, leg, plate], cuts=panel, bevel=0.0026))
    add(g, 'stock_wzN__dark', hs([slab(C(rect(0.21, 0.232, -0.021, -0.012, 0.002)), 'zy', -0.006, 0.006)], bevel=0.0008))     # (latch)
    pad = slab(C(rect(0.378, 0.395, -0.115, 0.044, 0.006)), 'zy', -0.0205, 0.0205)
    add(g, 'stock_wzN__rubber', hs([pad], bevel=0.003))

    # ---------------------------------------------------------------- THE TACH POD (node gauge, left) AND ITS NEEDLE
    # (drawn facing straight out (-x) about P0, then the whole pod turned TILT about the vertical so its face looks back
    # toward the eye, and moved out to P1 so its back rim clears the receiver. The game's needle hub takes the same turn
    # from the needle part's PivotTilt attribute, (0, TILT, 0) radians = CFrame.Angles; its Pivot attribute is P1)
    TILT = math.radians(40)
    P0 = (-0.03186, GY, GZ)                                    # (the flat pod's axis point: the old live pivot)
    P1 = (-0.0625, GY - 0.01, GZ)                              # (the needle's pivot now: 1 cm lower, clear of the aimed view)
    ca, sa = math.cos(TILT), math.sin(TILT)

    def podT(bm):
        for v in bm.verts:
            x, y, z = v.co.x - P0[0], v.co.z - P0[1], -v.co.y - P0[2]
            x, z = x * ca + z * sa, -x * sa + z * ca
            v.co = (P1[0] + x, -(P1[2] + z), P1[1] + y)
        return bm

    def padd(piece, bm): add(g, piece, podT(bm))

    def at(xl):                                                # (a point on the pod's axis, flat-frame x -> the file frame)
        d = xl - P0[0]
        return (P1[0] + d * ca, P1[1], P1[2] - d * sa)
    PR = 0.0605                                                # (the cup's radius)
    cup = lathe([(-0.034, 0), (-0.034, PR - 0.012), (-0.038, PR - 0.003), (-0.042, PR), (-0.0505, PR), (-0.0505, 0)], y=GY, z=GZ,
                axis='x', sides=64)                            # (its rim stays inside the bezel's)
    padd('gauge_wzN__poly', cup)
    padd('gauge_wzN__steel', lathe([(-0.0495, 0.0512), (-0.0495, PR - 0.002), (-0.043, PR - 0.002), (-0.043, PR + 0.0025),
                                    (-0.0526, PR + 0.0025), (-0.0538, PR + 0.0012), (-0.0538, 0.0526), (-0.0529, 0.0512)], y=GY, z=GZ,
                                   axis='x', sides=96, closed=True))     # (a deep bezel band round the edge; its lip only 2 mm proud
                                                                         # of the face, so first person sees the red zone past it)
    padd('gauge_wzN__face', lathe([(-0.0498, 0), (-0.0498, 0.0535), (-0.0515, 0.0535), (-0.0515, 0)], y=GY, z=GZ, axis='x', sides=96))
    ticks, reds = [], []
    for k in range(17):                                        # (9 major ticks, 8 minor, all dark; in the red zone they stop at the band)
        th = -2.3 + 4.6 * k / 16
        major = k % 2 == 0
        r1 = 0.0402 if k >= 13 else 0.0506
        r0 = 0.0335 if major else (0.0365 if k >= 13 else 0.0418)
        ticks.append(slab(C(dial(th, r0, r1, 0.005 if major else 0.0028)), 'zy', -0.0526, -0.0511))
    # (the red zone: one solid band 11 mm wide round the top end, inside the bezel)
    arc = [math.pi / 2 - (1.38 + 0.95 * k / 16) for k in range(17)]
    band = [(GZ + 0.053 * math.cos(a), GY + 0.053 * math.sin(a), 0) for a in arc] + \
           [(GZ + 0.0396 * math.cos(a), GY + 0.0396 * math.sin(a), 0) for a in arc[::-1]]
    reds.append(slab(band, 'zy', -0.0521, -0.0511))
    padd('gauge_wzN__dark', hs(ticks, bevel=0))
    padd('arc_wzN__red', hs(reds, bevel=0))
    # (the mount: a swivel. A socket boss on the cup's back round a steel ball; the ball on a stalk from a plate screwed
    # to the receiver's side. The socket and the cup turn with the pod; the stalk, ball and plate stay square to the gun)
    YMf = GY - 0.013                                           # (the mount's height on the cup's back, flat frame)
    YM = YMf - GY + P1[1]                                      # (and on the gun: under the upper's chamfer)
    # (the socket is a cup: its lip wraps 3 mm past the ball's equator, so only a dome of the ball shows)
    padd('gauge_wzN__poly', lathe([(-0.0352, 0), (-0.0352, 0.0148), (-0.0238, 0.0148), (-0.0215, 0.0127), (-0.0215, 0)], y=YMf, z=GZ,
                                  axis='x', sides=40))
    bx, _, bz = at(-0.0245)                                    # (the ball's centre: 1.7 mm past the socket's mouth)
    BR = 0.0115
    # (the half outside the cup: a lathed dome on the x axis, its flat back inside the cup, turned with the pod so its pole
    # lies on the socket's axis; a lathe, not a UV sphere, so each build is byte-identical)
    ball = lathe([(bx, 0)] + [(bx + BR * math.sin(math.radians(15 * k)), BR * math.cos(math.radians(15 * k))) for k in range(6)] +
                 [(bx + BR, 0)], y=YM, z=bz, axis='x', sides=48)
    for v in ball.verts:
        x, z = v.co.x - bx, -v.co.y - bz
        v.co.x, v.co.y = bx + x * ca + z * sa, -(bz - x * sa + z * ca)
    K._shade(ball, 60)
    add(g, 'gauge_wzN__steel', ball)
    add(g, 'gauge_wzN__dark', hs([lathe([(-0.029, 0), (-0.029, 0.0088), (-0.0312, 0.0088), (-0.0328, 0.0074), (bx + 0.005, 0.0074),
                                         (bx + 0.005, 0)], y=YM, z=bz, axis='x', sides=24),
                                  slab(C(rect(bz - 0.0165, bz + 0.0165, YM - 0.012, YM + 0.0095, 0.004)), 'zy', -0.0305, -0.0245)],
                                 bevel=0.0009))
    for z in (bz - 0.0118, bz + 0.0118):
        add(g, 'gauge_wzN__steel', lathe([(-0.0303, 0), (-0.0303, 0.0026), (-0.0319, 0.0022), (-0.0319, 0)], y=YM - 0.0068, z=z,
                                         axis='x', sides=12))
    # (the needle: a tapered blade on its spindle, drawn straight up = mid-scale; the steel cap in front stays still)
    blade = slab([(GZ - 0.005, GY - 0.011, 0), (GZ + 0.005, GY - 0.011, 0), (GZ + 0.0015, GY + 0.0485, 0), (GZ - 0.0015, GY + 0.0485, 0)],
                  'zy', -0.0542, -0.053)
    hub = lathe([(-0.0512, 0), (-0.0512, 0.0032), (-0.0528, 0.0032), (-0.0528, 0.0062), (-0.0545, 0.0062), (-0.0545, 0)], y=GY, z=GZ,
                axis='x', sides=40)
    padd('needle_wzN__red', hs([blade, hub], bevel=0))
    # (a dark edge behind the blade, 0.8 mm proud all round: the needle stays sharp over the red zone)
    padd('needle_wzN__dark', slab([(GZ - 0.0058, GY - 0.0118, 0), (GZ + 0.0058, GY - 0.0118, 0), (GZ + 0.0023, GY + 0.0493, 0),
                                   (GZ - 0.0023, GY + 0.0493, 0)], 'zy', -0.0537, -0.0529))
    g.origins['needle'] = P1                                   # (the game's Pivot; PivotTilt (0, TILT, 0))
    padd('gauge_wzN__steel', lathe([(-0.0543, 0), (-0.0543, 0.0042), (-0.0558, 0.0038), (-0.0562, 0.0025), (-0.0562, 0)], y=GY, z=GZ,
                                   axis='x', sides=16))
    return g


BUILD = {'redline': redline}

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
