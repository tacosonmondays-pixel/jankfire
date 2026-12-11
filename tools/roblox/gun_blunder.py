# THE MARBLE SHOTGUN MIX (key 'marbles'). Owner, 11 Dec 2026: "Do the joke guns in the mix look too" (main: the base
# guns' recipe; "keep the jar, the lid and the crank timings"). A real flintlock blunderbuss pistol read: a walnut full
# stock (flat belly, the wrist curving out to a swelled butt under a domed brass cap), a dark steel barrel with a breech
# reinforce and turned rings flaring into a brass bell about 2.3x the barrel with a thick rolled lip, two flat barrel
# bands (one strap profile each, sized from the stock's measured section + 1.8 mm), a ramrod half sunk in the belly with
# two brass pipes, a case-hardened grey flintlock on the right (the plate, the pan, the curved frizzen and its spring,
# the goose-neck cock with thick jaws, its flint and top screw), a brass side plate with the lock bolts on the left (the
# side first person sees), the breech tang lying on the wrist, a round brass trigger guard with a teardrop finial and the
# rear strap down the grip, a dark trigger. The gag is in its parts, each built as a real part:
#   - the jar is a glass gravity hopper (node "funnel"): a broad dark saddle strapped to the barrel's top, a neck and hex
#     nut, a brass flared cup holding the glass, four dark tie rods, a brass top collar with the hinge knuckle; the glass
#     (node "marbles_jar": the game makes "_jar" glass; alpha 0.25 in the file as live) holds the 14 marbles (nodes
#     marble_00 bottom .. marble_13 top, the live centres and colours), hidden as the ammo runs down and poured back;
#   - the lid (node "lid") is a flat brass lid with a raised centre and a thumb tab, hinged on its front edge on the live
#     hinge line (WeaponModels' lid.at (0, 0.147, -0.099)): the reload flips it open -1.9 rad about x and snaps it shut;
#     hats sit on it as on the live lid;
#   - the crank stays the Gumball Machine skin's own (the base has none; its timings are untouched).
# Colours, two tones and one accent: walnut, dark steel (barrel, bands, rods, saddle, ramrod; the lock a case-hardened
# grey), dull aged brass (the bell, guard, caps, side plate, pipes, the hopper's cup, collar and lid); the glass and the
# live blue and white marbles. Same key and spots as the live Marble Shotgun. Wrap zones: A (normal) = the stock and the
# bell; B (reverse) = the barrel; N = everything else. Judged GO (mrb7): actual YES/YES, Rivals YES 7, player 8/8/8,
# modeller 8/8/8.
#   blender -b --factory-startup -P tools/roblox/gun_blunder.py -- <out_dir>
import bpy, bmesh, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import slab, merge, add, circle
from gun_solid import live_spots, rect
from gun_m4test import C, hs, lathe      # (the M4's helpers; importing it sets the phone knobs)

JX, JZ = 0.0, -0.06                              # the jar's axis (the live one)
HY, HZ = 0.147, -0.099                           # the lid's hinge line, along x (the live lid.at)
MARBLES = [((0.0175, 0.0785, -0.06), 'm2'), ((0.0, 0.0785, -0.0425), 'm1'), ((-0.0175, 0.0785, -0.06), 'm1'),
           ((0.0, 0.0785, -0.0775), 'm2'), ((0.0124, 0.0965, -0.0476), 'm1'), ((-0.0124, 0.0965, -0.0476), 'm1'),
           ((-0.0124, 0.0965, -0.0724), 'm2'), ((0.0124, 0.0965, -0.0724), 'm1'), ((0.0175, 0.1145, -0.06), 'm1'),
           ((0.0, 0.1145, -0.0425), 'm2'), ((-0.0175, 0.1145, -0.06), 'm1'), ((0.0, 0.1145, -0.0775), 'm1'),
           ((0.0085, 0.1325, -0.0515), 'm2'), ((-0.0085, 0.1325, -0.0685), 'm1')]     # (the live centres; m1 blue, m2 white, as live)
MR = 0.0125                                      # the marbles' radius (live)


def clamp(v): return max(0.0, min(1.0, v))


def vlathe(prof, x0=JX, z0=JZ, sides=48, closed=False):
    """a solid of revolution about the vertical line through (x0, z0): prof [(height y, radius)]"""
    bm = lathe(list(prof), sides=sides, closed=closed)          # (about the z line through the origin, then stood up)
    for v in bm.verts:
        ox, oy, oz = v.co
        v.co = (ox + x0, -(oz + z0), -oy)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def rod(x, z, r, y0, y1, n=10):
    """a vertical round rod"""
    return slab(circle(z, x, r, n), 'zx', y0, y1)


class HopperGun(K.SolidGun):
    """a SolidGun whose glass jar carries the live see-through (alpha 0.25) in the file, for the previews and the web"""
    def to_scene(self, *a, **kw):
        objs = super().to_scene(*a, **kw)
        for o in objs:
            if '_jar' in o.name and o.data.materials:
                m = o.data.materials[0]
                m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.25
                try: m.surface_render_method = 'BLENDED'
                except Exception: m.blend_method = 'BLEND'
        return objs


def blunder():
    key = 'marbles'
    g = HopperGun('w_' + key)
    g.slot('wood', '5e3d2a', 'r'); g.rough['wood'] = 0.6
    g.slot('dark', '33363c', 'm'); g.rough['dark'] = 0.42             # (dark steel)
    g.slot('brass', '8a7650', 's'); g.rough['brass'] = 0.58            # (dull aged brass, not gold)
    g.slot('case', '72777f', 'm'); g.rough['case'] = 0.36               # (the lock: case-hardened grey against the black barrel)
    g.slot('flint', '6f6a60', 'p'); g.rough['flint'] = 0.7
    g.slot('jar', 'd6eef6', 'p'); g.rough['jar'] = 0.1               # (the game makes it glass, 0.6 see-through; the file 0.25 as live)
    g.slot('m1', '3d6fc4', 'p'); g.rough['m1'] = 0.2                 # (the live marbles: blue and white)
    g.slot('m2', 'b8c8d8', 'p'); g.rough['m2'] = 0.2
    g.slot('void', '060708', 'm')
    g.spots = live_spots(key)
    BY = g.spots['muzzle'][1]                                  # the bore 0.012
    MZ = g.spots['muzzle'][2]                                  # the muzzle -0.37

    # ---------------------------------------------------------------- THE STOCK (node stock, zone A): walnut, full length
    tol = K.CURVE_TOL; K.CURVE_TOL = 0.0006
    st = slab(C([(-0.248, BY), (-0.046, BY), (-0.04, 0.02, 0.004), (0.044, 0.022, 0.006), (0.07, 0.016, 0.01),
                 (0.086, 0.0, 0, 's'), (0.108, -0.05, 0, 's'), (0.13, -0.1, 0, 's'), (0.148, -0.124, 0, 's'), (0.154, -0.14, 0.005),
                 (0.088, -0.154, 0.005),
                 (0.084, -0.142, 0, 's'), (0.085, -0.122, 0, 's'), (0.076, -0.094, 0, 's'), (0.056, -0.05, 0.008),
                 (0.034, -0.046, 0.004), (-0.038, -0.046, 0.008), (-0.06, -0.0255, 0.006), (-0.248, -0.0255, 0.006)]),
              'zy', -0.027, 0.027)
    K.CURVE_TOL = tol
    for v in st.verts:                                         # (slab verts are Blender's: y = -z, z = y)
        zf, yf = -v.co.y, v.co.z
        fore = clamp((-0.04 - zf) / 0.04)
        f_fore = 0.86 - 0.06 * clamp((-0.08 - zf) / 0.17)      # (the fore-stock: 23 mm a side, 21.6 at the nose)
        grip = clamp(-yf / 0.04) * clamp((zf - 0.03) / 0.03)
        f_grip = 0.8 + 0.25 * clamp((-yf - 0.07) / 0.08)      # (the wrist 21.6 mm a side, swelling to 28 at the butt)
        v.co.x *= 1 - fore * (1 - f_fore) - grip * (1 - f_grip)
    add(g, 'stock_wzA__wood', hs([st], bevel=0.008, segs=3, cb=0))
    add(g, 'stock_wzN__brass', hs([slab(C(rect(-0.0235, 0.0235, -0.0265, BY + 0.0005, 0.005)), 'xy', -0.254, -0.243)], bevel=0.0015))
    F, Bk = (0.088, -0.154), (0.154, -0.14)                     # (the butt's end; the cap domes out of it)
    L = math.hypot(Bk[0] - F[0], Bk[1] - F[1]); d = ((Bk[0] - F[0]) / L, (Bk[1] - F[1]) / L); n = (d[1], -d[0])
    P = lambda t, h: (F[0] + (Bk[0] - F[0]) * t + n[0] * h, F[1] + (Bk[1] - F[1]) * t + n[1] * h)
    cap = slab(C([P(0, -0.005) + (0,), P(1, -0.005) + (0,), P(1.02, 0.002) + (0.003,)] +
                 [P(t, 0.002 + 0.0155 * math.sin(math.pi * t) ** 0.8) + (0, 's') for t in (0.88, 0.7, 0.5, 0.3, 0.12)] + [P(-0.02, 0.002) + (0.003,)]),
               'zy', -0.0295, 0.0295)
    add(g, 'cap_wzN__brass', hs([cap], bevel=0.007, segs=3))

    # ---------------------------------------------------------------- THE BARREL (node barrel): steel, then the brass bell
    add(g, 'barrel_wzB__dark', lathe([(0.034, 0), (0.034, 0.019), (0.031, 0.0235), (0.004, 0.0235), (0.001, 0.0215), (-0.004, 0.0215),
                                      (-0.006, 0.0228), (-0.012, 0.0228), (-0.014, 0.0212), (-0.27, 0.0188), (-0.272, 0.0203),
                                      (-0.28, 0.0203), (-0.282, 0.0188), (-0.302, 0.0188), (-0.302, 0)], y=BY, sides=48))
    ro = lambda t: 0.0205 + 0.0245 * t ** 2.0
    outer = [(-0.288 - 0.074 * t, ro(t)) for t in (0.0, 0.3, 0.55, 0.75, 0.9, 1.0)]
    lip = [(-0.3655, 0.0485), (-0.3695, 0.0507), (-0.3725, 0.0492), (-0.3735, 0.0462), (-0.372, 0.0435)]   # (a thick rolled lip)
    inner = [(-0.288 - 0.074 * t, ro(t) - 0.0045) for t in (1.0, 0.8, 0.6, 0.45)] + [(-0.316, 0.0125), (-0.288, 0.0125)]
    add(g, 'barrel_wzA__brass', lathe(outer + lip + inner, y=BY, sides=48, closed=True))
    add(g, 'barrel_wzN__void', lathe([(-0.3046, 0), (-0.3046, 0.0124), (-0.3026, 0.0124), (-0.3026, 0)], y=BY, sides=20))
    # (the bands round the barrel and the fore-stock, the ramrod's pipes)
    for z0, w in ((-0.22, 0.0243), (-0.15, 0.0259)):           # (one strap profile wrapping the barrel's top and the stock;
                                                               #  w = the stock's measured half-width there + 1.8 mm)
        br = 0.0212 - 0.0024 * (-z0 - 0.014) / 0.256 + 0.0018     # (the barrel there, plus the strap)
        arc = [(br * math.cos(math.radians(a)), BY + br * math.sin(math.radians(a)), 0, 's') for a in range(20, 161, 20)]
        prof = [(-w, -0.0312, 0.0075), (w, -0.0312, 0.0075), (w, BY + 0.0015, 0.0015)] + arc + [(-w, BY + 0.0015, 0.0015)]
        add(g, 'band_wzN__dark', hs([slab(C(prof), 'xy', z0, z0 + 0.011)], bevel=0.0008))
    # (the ramrod under the fore-stock, its brass tip ahead of the nose)
    add(g, 'ramrod_wzN__dark', lathe([(-0.256, 0), (-0.256, 0.0042), (-0.052, 0.0042), (-0.052, 0)], y=-0.0255, sides=16))
    add(g, 'ramrod_wzN__brass', lathe([(-0.268, 0), (-0.268, 0.0035), (-0.2665, 0.0058), (-0.255, 0.0058), (-0.253, 0.0044),
                                       (-0.253, 0)], y=-0.0255, sides=20))
    for z0 in (-0.105, -0.066):                                # (the ramrod pipes)
        add(g, 'ramrod_wzN__brass', lathe([(z0, 0), (z0, 0.0062), (z0 + 0.0015, 0.0068), (z0 + 0.0105, 0.0068), (z0 + 0.012, 0.0062),
                                           (z0 + 0.012, 0)], y=-0.0255, sides=20))

    # ---------------------------------------------------------------- THE LOCK (node lock): the flintlock, right side
    plate = slab(C([(-0.05, 0.0, 0.004), (-0.042, 0.011, 0.004), (0.028, 0.013, 0.004), (0.062, 0.003, 0, 's'), (0.07, -0.002, 0.002),
                    (0.058, -0.008, 0, 's'), (0.03, -0.016, 0.004), (-0.04, -0.016, 0.006)]), 'zy', 0.0245, 0.0295)
    pan = slab(C([(-0.024, 0.0065, 0.003), (0.004, 0.0055, 0.002), (0.005, 0.0165), (-0.025, 0.0165)]), 'zy', 0.0225, 0.0435)   # (the pan)
    fspring = slab(C([(-0.047, -0.004, 0.002), (-0.023, 0.0015), (-0.023, 0.0055), (-0.031, 0.004), (-0.045, 0.002, 0.002)]),
                   'zy', 0.029, 0.0325)                       # (the frizzen spring under the pan)
    friz = slab(C([(-0.027, 0.0155), (0.003, 0.0155), (0.003, 0.0225, 0.002), (-0.0125, 0.0235, 0.003), (-0.0095, 0.037, 0, 's'),
                   (-0.0145, 0.0515, 0.002), (-0.0225, 0.0515, 0.002), (-0.022, 0.037, 0, 's'), (-0.027, 0.024)]),
                'zy', 0.0245, 0.039)                           # (the frizzen: its pan cover and the striking face)
    add(g, 'lock_wzN__case', hs([plate, pan, fspring], bevel=0.0014))
    add(g, 'lock_wzN__case', hs([friz], bevel=0.0016))
    # (the cock: a big tumbler boss, a goose neck leaning forward, thick jaws holding the flint toward the frizzen)
    boss = lathe([(0.0285, 0), (0.0285, 0.011), (0.034, 0.0105), (0.034, 0)], y=-0.001, z=0.03, axis='x', sides=24)
    neck = slab(C([(0.02, -0.006), (0.038, -0.009, 0.007), (0.046, 0.004, 0, 's'), (0.044, 0.02, 0, 's'), (0.034, 0.033, 0.005),
                   (0.02, 0.034), (0.018, 0.024), (0.026, 0.019, 0, 's'), (0.03, 0.008, 0, 's'), (0.022, 0.002, 0.003)]), 'zy', 0.0285, 0.0415)
    jaw = slab(C(rect(-0.0005, 0.028, 0.023, 0.0335, 0.002)), 'zy', 0.027, 0.0425)
    topjaw = slab(C(rect(0.001, 0.026, 0.0425, 0.0495, 0.002)), 'zy', 0.027, 0.0425)
    screw = rod(0.0338, 0.016, 0.0033, 0.03, 0.056)
    shead = rod(0.0338, 0.016, 0.006, 0.0525, 0.0595, n=12)
    add(g, 'lock_wzN__case', hs([boss, neck, jaw], bevel=0.0016))
    add(g, 'lock_wzN__case', hs([topjaw, screw, shead], bevel=0.0012))
    add(g, 'lock_wzN__flint', hs([slab(C([(-0.008, 0.0335), (0.004, 0.033), (0.004, 0.0428), (-0.004, 0.0422)]), 'zy', 0.0285, 0.039)],
                                 bevel=0.0008))
    # (the left: the brass side plate and the two lock bolts' heads)
    side = slab(C([(-0.035, -0.003, 0.006), (-0.018, 0.006, 0, 's'), (0.004, 0.008, 0, 's'), (0.028, 0.004, 0, 's'), (0.052, 0.0, 0.004),
                   (0.052, -0.009, 0.004), (0.028, -0.006, 0, 's'), (0.004, -0.003, 0, 's'), (-0.018, -0.007, 0, 's'), (-0.035, -0.013, 0.004)]),
                'zy', -0.0295, -0.0245)
    add(g, 'lock_wzN__brass', hs([side], bevel=0.0012))
    for z in (-0.022, 0.034):
        add(g, 'lock_wzN__dark', lathe([(-0.0285, 0), (-0.0285, 0.0042), (-0.031, 0.0038), (-0.0322, 0.0026), (-0.0322, 0)],
                                       y=-0.0025, z=z, axis='x', sides=16))
    # (the breech tang over the wrist, its screw)
    tang = slab(C([(0.03, 0.012), (0.03, 0.0255, 0.002), (0.046, 0.0255, 0.004), (0.062, 0.021, 0.003), (0.072, 0.0175, 0.003),
                   (0.078, 0.0115, 0.003), (0.072, 0.006), (0.03, 0.008)]),
                'zy', -0.0062, 0.0062)
    add(g, 'lock_wzN__dark', hs([tang], bevel=0.0012))

    # ---------------------------------------------------------------- THE GUARD (node guard): brass bow and finials, the trigger
    tol = K.CURVE_TOL; K.CURVE_TOL = 0.0004
    gout = slab(C([(-0.03, -0.043), (0.046, -0.043), (0.052, -0.062, 0, 's'), (0.036, -0.079, 0, 's'), (0.01, -0.0825, 0, 's'),
                   (-0.018, -0.0765, 0, 's'), (-0.033, -0.058, 0, 's')]), 'zy', -0.0085, 0.0085)
    ghole = slab(C([(-0.02, -0.04), (0.036, -0.04), (0.0435, -0.059, 0, 's'), (0.031, -0.0715, 0, 's'), (0.01, -0.0745, 0, 's'),
                    (-0.012, -0.069, 0, 's'), (-0.025, -0.054, 0, 's')]), 'zy', -0.03, 0.03)
    ffin = slab(C([(-0.024, -0.042), (-0.024, -0.0485), (-0.034, -0.0475, 0, 's'), (-0.042, -0.0445, 0, 's'), (-0.046, -0.041, 0.0015),
                   (-0.04, -0.038)]), 'zy', -0.007, 0.007)
    rfin = slab(C([(0.042, -0.043), (0.06, -0.047), (0.081, -0.092, 0, 's'), (0.08, -0.102, 0.002), (0.0745, -0.1), (0.0565, -0.056, 0, 's'),
                   (0.042, -0.05)]), 'zy', -0.007, 0.007)
    K.CURVE_TOL = tol
    add(g, 'guard_wzN__brass', hs([gout, ffin, rfin], cuts=[ghole], bevel=0.0018))
    trig = slab(C([(0.01, -0.044), (0.018, -0.044), (0.02, -0.055, 0, 's'), (0.027, -0.066, 0.002), (0.021, -0.0685, 0.002),
                   (0.013, -0.057, 0, 's')]), 'zy', -0.0042, 0.0042)
    add(g, 'guard_wzN__dark', hs([trig], bevel=0.0012))

    # ---------------------------------------------------------------- THE HOPPER (node funnel): the feed, the cage
    sring = lathe([(-0.084, 0), (-0.084, 0.0236), (-0.036, 0.0236), (-0.036, 0)], y=BY, sides=48)
    sblock = slab(C([(-0.024, BY), (0.024, BY), (0.024, 0.034, 0.008), (-0.024, 0.034, 0.008)]), 'xy', -0.084, -0.036)
    add(g, 'funnel_wzN__dark', hs([sring, sblock], bevel=0.0018))                         # (the saddle, strapped to the barrel)
    add(g, 'funnel_wzN__dark', vlathe([(0.0535, 0), (0.0535, 0.0205), (0.03, 0.0205), (0.03, 0)], sides=40))   # (the neck)
    add(g, 'funnel_wzN__dark', hs([slab(C(circle(JZ, JX, 0.0255, 6)), 'zx', 0.0335, 0.0425)], bevel=0.0012))   # (the nut)
    add(g, 'funnel_wzN__brass', vlathe([(0.069, 0), (0.069, 0.044), (0.06, 0.044), (0.0595, 0.036), (0.0515, 0.0225), (0.0485, 0.0215),
                                        (0.0485, 0)], sides=48))  # (the flared cup holding the glass)
    add(g, 'funnel_wzN__brass', vlathe([(0.139, 0.0335), (0.139, 0.0425), (0.1405, 0.044), (0.1475, 0.044), (0.1475, 0.0335)],
                                       sides=48, closed=True))  # (the top collar)
    add(g, 'funnel_wzN__brass', lathe([(-0.0062, 0), (-0.0062, 0.0038), (0.0062, 0.0038), (0.0062, 0)], y=HY, z=HZ, axis='x', sides=16))
    for a in (45, 135, 225, 315):                              # (the tie rods)
        ar = math.radians(a)
        add(g, 'funnel_wzN__dark', rod(JX + 0.041 * math.cos(ar), JZ + 0.041 * math.sin(ar), 0.0042, 0.064, 0.1465))
    # (the glass; the game makes "_jar" glass)
    add(g, 'marbles_jar_wzN__jar', vlathe([(0.066, 0), (0.066, 0.035), (0.143, 0.035), (0.146, 0.0335), (0.146, 0)], sides=64))
    for i, ((x, y, z), slot) in enumerate(MARBLES):
        prof = [(z - MR * math.cos(math.pi * k / 5), MR * math.sin(math.pi * k / 5)) for k in range(6)]
        add(g, 'marble_%02d_wzN__%s' % (i, slot), lathe(prof, y=y, x=x, sides=20))

    # ---------------------------------------------------------------- THE LID (node lid): hinged at its front on the live line
    disc = vlathe([(0.1468, 0), (0.1468, 0.042), (0.151, 0.042), (0.1525, 0.0405), (0.1525, 0)], sides=48)
    boss = vlathe([(0.152, 0), (0.152, 0.024), (0.1545, 0.023), (0.1552, 0.021), (0.1552, 0)], sides=40)   # (a flat raised centre)
    tab = slab(C([(-0.024, 0.1472), (-0.006, 0.1472, 0.004), (-0.006, 0.1512, 0.002), (-0.024, 0.1512)]), 'zy', -0.009, 0.009)
    add(g, 'lid_wzN__brass', hs([disc, boss, tab], bevel=0.0))
    for s in (1, -1):
        a, b = sorted((s * 0.0066, s * 0.0158))
        add(g, 'lid_wzN__brass', lathe([(a, 0), (a, 0.0038), (b, 0.0038), (b, 0)], y=HY, z=HZ, axis='x', sides=20))
    return g


BUILD = {'blunder': blunder}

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
