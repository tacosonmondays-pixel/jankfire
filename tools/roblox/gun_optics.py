# THE OPTICS (12 Dec 2026, owner-approved via guns-remodel): swappable sights per gun, a SIGHT pick of Iron (today's
# irons), Red Dot or Holo, plus a mini dot for the pistol. A personal look only (same zoom, aim speed and spread as the
# irons), unlocked by weapon mastery, never sold. Three generic kit models in the MIX look (a believable object,
# chunky, calm: a dark matte body, one small violet accent); no brand names, logos, text, digits or brand shapes:
#   - w_optic_reddot: a tube red dot. A 32 mm tube (V grooves near its ends), its 27 mm bore flaring forward to a
#     32.4 mm objective under a short sunshade (MRO style: aimed, the window is the whole bore, no tunnel and no ring;
#     12 Dec round 2 after a player critic's "toilet roll tube") with a coated glass just inside the lip, an eye ring
#     at the back, a turret band with sloped collars at its
#     middle carrying chamfered blocks, a flat elevation cap on top and a windage cap on the right (its face the violet
#     accent), on a tapered riser with rail clamp jaws (a 7 mm hex cross nut on the right);
#   - w_optic_holo: a box holographic sight. A low housing (a 6 mm base band, the body stepped in over it), the hood
#     standing on it flush with its sides: flat faces, 45-degree chamfers on its top corners, its front top edge sloped
#     back, a coated front glass inside, the lens in an inset pocket at its back, a flare into the housing behind it;
#     the battery tube across the front under the window (a small violet face on its right cap), two rubber buttons on
#     the housing's back, rail clamp jaws with a thumb knob on the right;
#   - w_optic_minidot: a pistol slide mini red dot, open emitter. A chamfered base with tapered sides that sits in the
#     slide's cut, the hood at the front (its face leaning back, its top edge chamfered), its side walls running back as
#     cheeks that fall to the deck (the wedge profile), open between them, a centred emitter hump under the window line
#     (a violet button on its left).
# Critics (a craft judge and a player's eye; GO at 8+): round 1 red dot 7/7, holo 6/6, mini dot 4/5; round 2 8/8,
# 7/7, 7/7; round 3 8/8 all three; then the red dot's window opened (round 2 of the mounts' aimed views).
# Each has ONE lens piece (optic_wzN__lens, glass, faint neutral tint): flat, square to z, its box middle exactly on the
# optic's axis, at the eye-side end of the window. The game draws the reticle on its +z face: no dot or ring modelled.
# The red dot and the holo also carry a front glass (optic_wzN__glass, a shade darker): the front reads as glass, not a
# hollow; the game may hide it while aiming if two panes tint the view too much.
# CONTRACT: metres, gunkit's frame (x right, y up, z back); the optic's axis along z, the objective toward -z, the eye
# side +z. Origin = the middle of the clamp's (or base's) bottom face, where it sits on a rail top or in a slide cut
# (the rail clamps' jaws hang below it, gripping a 21.2 mm rail's flanks). Kind 'optic'. Spots: centre (the origin),
# lens (the lens's box middle, on the axis), front (the window's objective end on the axis), hat (the middle of the
# flat top a hat can stand on). The file's notes also carry axisY, lensZ, window [inner width, inner height] and
# hatRoom [x, z] (the flat top's size).
# All pieces on node optic, zone N (a gun's wrap leaves an optic alone).
#   blender -b --factory-startup -P tools/roblox/gun_optics.py -- <out_dir> [reddot holo minidot]
import bpy, bmesh, sys, os, math, json
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import add
from gun_m4test import hs              # (the M4's helpers; importing it sets the phone knobs)
from gun_laser import rect
from gun_bowling import lathe
from gun_cart import tube
from gun_batch_e import VIOLET

RAIL_HW = 0.0106                       # a Picatinny rail's top half width (21.2 mm)


class KitPart(K.SolidGun):
    """a SolidGun saved as another kind of kit model (an optic, a mount), with extra notes"""
    def __init__(self, name, kind, extra=None):
        super().__init__(name)
        self.kind, self.extra = kind, dict(extra or {})

    def export(self, out_dir):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        objs = self.to_scene()
        root = bpy.data.objects.new(self.name, None)
        bpy.context.scene.collection.objects.link(root)
        lo, hi = self.bounds()
        meta = {'kind': self.kind, 'id': self.name[2:], 'set': 'kit', 'lo': lo, 'hi': hi, 'spots': self.spots}
        meta.update(self.extra)
        root['jf'] = json.dumps(meta)
        for o in objs: o.parent = root
        path = os.path.join(out_dir, self.name + '.glb')
        bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=False, export_apply=True,
                                  export_animations=False, export_yup=True, export_extras=True,
                                  export_vertex_color='NONE')
        return path, lo, hi, self.tris(), len(self.pieces)


def cyl(a, b, r, k=16, up=(0.0, 1.0, 0.0)):
    """a capped round cylinder from a to b (file frame), smooth sides"""
    bm = tube([a, b], r, up, k=k)
    K._shade(bm, 50.0)
    return bm


def paint(g):
    g.slot('body', '2c2f34', 'p'); g.rough['body'] = 0.6             # (hard-anodized matte, the guns' near-black)
    g.slot('trim', '43474e', 'm'); g.rough['trim'] = 0.4             # (steel: the clamp's nut, a bolt end)
    g.slot('lens', 'd6e6e2', 'g', 0.12)                              # (glass: a faint blue-green, mostly clear)
    g.slot('violet', VIOLET, 'p'); g.rough['violet'] = 0.45          # (the one small accent)
    g.slot('rubber', '1b1d20', 'r')                                  # (buttons)
    g.slot('glass', 'b4ccd2', 'g', 0.16)                             # (the front glass: coated, a shade darker)


def jaws(g, z0, z1, nut_z=0.0, knob=False):
    """rail clamp jaws under a base whose bottom is y 0: a fixed jaw left, a moving jaw right, gripping a 21.2 mm rail's
       flanks; a hex cross nut (or a thumb knob) on the right, the bolt's end on the left"""
    for s in (-1, 1):
        pts = [(s * 0.014, 0.003), (s * 0.014, -0.005), (s * 0.0077, -0.005), (s * 0.0077, -0.004), (s * (RAIL_HW + 0.0002), -0.0006),
               (s * (RAIL_HW + 0.0002), 0.003)]
        if s < 0: pts = list(reversed(pts))
        add(g, 'optic_wzN__body', hs([K.slab([(x, y, 0.0006) for x, y in pts], 'xy', z0, z1)], bevel=0.0008, cb=0.0))
    if knob:
        add(g, 'optic_wzN__body', cyl((0.0138, -0.0012, nut_z), (0.0215, -0.0012, nut_z), 0.0068, k=14))
        add(g, 'optic_wzN__trim', cyl((0.0212, -0.0012, nut_z), (0.0228, -0.0012, nut_z), 0.0035, k=10))
    else:
        nut = tube([(0.0138, -0.0012, nut_z), (0.016, -0.0012, nut_z)], 0.004, (0.0, 1.0, 0.0), k=6)     # (a 7 mm hex, 2 mm proud)
        add(g, 'optic_wzN__trim', hs([nut], bevel=0.0006, cb=0.0))
    add(g, 'optic_wzN__trim', cyl((-0.0158, -0.0012, nut_z), (-0.0136, -0.0012, nut_z), 0.0028, k=8))


def lens(g, z, shape):
    """the lens: a 2 mm pane at z (its box middle), outline shape [(x, y)] already centred on the axis, rim buried"""
    add(g, 'optic_wzN__lens', K.slab([(x, y, 0.0) for x, y in shape], 'xy', z - 0.001, z + 0.001))


def finish(g, axis_y, lens_z, front_z, window, hat, room):
    g.spots = {'centre': (0.0, 0.0, 0.0), 'lens': (0.0, axis_y, lens_z), 'front': (0.0, axis_y, front_z), 'hat': hat}
    g.extra.update({'axisY': axis_y, 'lensZ': lens_z, 'window': list(window), 'hatRoom': list(room)})
    return g


# ================================================================================================ the tube red dot
def reddot():
    HA, RO, RI = 0.0265, 0.016, 0.0135          # the axis's height, the tube's outer and inner radii (32 / 27 mm)
    RF = RO + 0.0002                            # the objective's opening: the bore flares from the turret forward to it
    g = KitPart('w_optic_reddot', 'optic'); paint(g)
    # the tube, one turning: the sunshade at the front (a step up) round a flared objective (the bore opens from 27 mm at
    # the turret to 32.4 mm at the front lip, MRO style: aimed, the window is the whole bore, no tunnel and no ring),
    # the body with a V groove 2 mm wide and 0.8 mm deep 7 mm in from each end, the eye ring at the back
    # (12 Dec round 2: was a straight 23 mm bore behind a 1 mm retaining ring; aimed, a small clear circle in a dark bowl)
    G = 0.0008
    add(g, 'optic_wzN__body', lathe([(-0.043, RF), (-0.043, RO + 0.0009), (-0.0418, RO + 0.0018), (-0.0312, RO + 0.0018),
                                     (-0.0298, RO), (-0.0228, RO), (-0.0218, RO - G), (-0.0208, RO),
                                     (0.0178, RO), (0.0188, RO - G), (0.0198, RO),
                                     (0.0268, RO), (0.0282, RO + 0.0009), (0.0345, RO + 0.0009),
                                     (0.035, RI + 0.0008), (0.0335, RI), (-0.0155, RI)], y=HA, sides=24, closed=True))
    # the objective: a faintly tinted coated glass 2.5 mm inside the lip (the front not an empty pipe), its rim buried in
    # the flare's wall
    rg = RI + (RF - RI) * (0.0405 - 0.0155) / (0.043 - 0.0155) + 0.0003
    add(g, 'optic_wzN__glass', K.slab([(rg * math.cos(2 * math.pi * i / 32), HA + rg * math.sin(2 * math.pi * i / 32), 0.0)
                                       for i in range(32)], 'xy', -0.0405, -0.0395))
    # the turret housing round the tube's middle: a band with sloped 3 mm collars, a block over the top and one on the
    # right with 2 mm chamfers, all outside the bore (the window stays clear end to end)
    add(g, 'optic_wzN__body', lathe([(-0.0155, RI + 0.001), (-0.0155, RO - 0.0002), (-0.0125, RO + 0.0022), (0.0125, RO + 0.0022),
                                     (0.0155, RO - 0.0002), (0.0155, RI + 0.001)], y=HA, sides=24, closed=True))
    top = K.slab(rect(-0.0115, 0.0115, HA + RI + 0.002, HA + RO + 0.0035, 0.0), 'zy', -0.0105, 0.0105)
    right = K.slab(rect(-0.0115, 0.0115, HA - 0.0105, HA + 0.0105, 0.0), 'zy', RI + 0.002, RO + 0.0035)
    add(g, 'optic_wzN__body', hs([top, right], bevel=0.002, segs=1, cb=0.0))
    # the caps: elevation on top (its flat top the hat's seat), windage on the right (its face the violet accent)
    yt = HA + RO + 0.0035
    add(g, 'optic_wzN__body', cyl((0.0, yt - 0.001, 0.0), (0.0, yt + 0.0035, 0.0), 0.0084, k=16))
    add(g, 'optic_wzN__body', cyl((0.0, yt + 0.003, 0.0), (0.0, yt + 0.0085, 0.0), 0.0077, k=16))
    xr = RO + 0.0035
    add(g, 'optic_wzN__body', cyl((xr - 0.001, HA, 0.0), (xr + 0.0035, HA, 0.0), 0.0084, k=16, up=(0.0, 0.0, 1.0)))
    add(g, 'optic_wzN__body', cyl((xr + 0.003, HA, 0.0), (xr + 0.0085, HA, 0.0), 0.0077, k=16, up=(0.0, 0.0, 1.0)))
    add(g, 'optic_wzN__violet', cyl((xr + 0.008, HA, 0.0), (xr + 0.0093, HA, 0.0), 0.0048, k=16, up=(0.0, 0.0, 1.0)))
    # the riser under the tube: front and back chamfered, its top tapered in 3 mm a side where it meets the tube; then
    # the clamp
    yr = HA - RO + 0.004
    base = K.slab([(-0.0215, 0.0, 0.0), (0.0215, 0.0, 0.0), (0.0215, 0.007, 0.0), (0.017, yr, 0.0), (-0.017, yr, 0.0), (-0.0215, 0.007, 0.0)],
                  'zy', -0.0118, 0.0118)
    cuts = []
    for s_ in (-1, 1):
        cuts.append(K.slab([(s_ * 0.0118 + s_ * 0.0001, 0.0062, 0.0), (s_ * 0.0088, yr + 0.0001, 0.0), (s_ * 0.02, yr + 0.01, 0.0),
                            (s_ * 0.02, 0.0062, 0.0)][::s_], 'xy', -0.03, 0.03))
    # (the riser's top buried in the tube's wall: the bore, plus 0.8 mm, cut out of it, so the window's bottom stays round)
    cuts.append(K.slab([((RI + 0.0008) * math.cos(2 * math.pi * i / 24), HA + (RI + 0.0008) * math.sin(2 * math.pi * i / 24), 0.0)
                        for i in range(24)], 'xy', -0.03, 0.03))
    add(g, 'optic_wzN__body', hs([base], cuts=cuts, bevel=0.0012, cb=0.0004))
    jaws(g, -0.017, 0.017)
    lz = 0.0305
    lens(g, lz, [(RI * 1.04 * math.cos(2 * math.pi * i / 40), HA + RI * 1.04 * math.sin(2 * math.pi * i / 40)) for i in range(40)])
    return finish(g, HA, lz, -0.043, (2 * RI, 2 * RI), (0.0, round(yt + 0.0085, 4), 0.0), (0.0154, 0.0154))


# ================================================================================================ the box holo
def holo():
    WW, WH = 0.030, 0.023                        # the window's inner width and height
    HB, HT = 0.006, 0.014                        # the housing's base band top and its top
    yb = HT + 0.0045                             # the window's inner bottom (over the hood's 4.5 mm bottom bar)
    HA = yb + WH / 2; yt = HA + WH / 2           # the axis's height, the window's inner top
    zf, zr = -0.019, 0.016                       # the hood's front and back
    xo, top, c = WW / 2 + 0.0035, yt + 0.004, 0.003   # the hood's outer half width (3.5 mm sides), top (4 mm), chamfers
    g = KitPart('w_optic_holo', 'optic'); paint(g)
    # the housing: a base band the full width, the body above it stepped in 2 mm a side, the hood's sides 0.5 mm proud of it
    band = K.slab([(-0.038, 0.0, 0.0), (0.034, 0.0, 0.0), (0.034, HB, 0.0), (-0.038, HB, 0.0)], 'zy', -xo - 0.002, xo + 0.002)
    upper = K.slab([(-0.036, HB - 0.001, 0.0), (0.033, HB - 0.001, 0.0), (0.033, HT - 0.002, 0.0), (0.03, HT, 0.0), (-0.036, HT, 0.0)],
                   'zy', -xo + 0.0005, xo - 0.0005)
    # the hood: flat faces, 3 mm 45-degree chamfers on its top corners, its front top edge sloped back 6 mm, the glass
    # set in a 1.5 mm pocket at its back (the inset lip)
    outer = K.slab([(-xo, HT - 0.001, 0.0), (xo, HT - 0.001, 0.0), (xo, top - c, 0.0), (xo - c, top, 0.0), (-xo + c, top, 0.0),
                    (-xo, top - c, 0.0)], 'xy', zf, zr)
    inner = K.slab([(-WW / 2, yb, 0.001), (WW / 2, yb, 0.001), (WW / 2, yt, 0.001), (-WW / 2, yt, 0.001)], 'xy', zf - 0.01, zr + 0.01)
    slope = K.slab([(zf - 0.001, top + 0.001, 0.0), (zf + 0.006, top + 0.001, 0.0), (zf - 0.001, yt + 0.0005, 0.0)], 'zy', -0.03, 0.03)
    # (the slope stays above the window's top: lower, it notched the side walls' front tops right through)
    q = 0.0015
    pocket = K.slab([(-WW / 2 - q, yb - q, 0.001), (WW / 2 + q, yb - q, 0.001), (WW / 2 + q, yt + q, 0.001), (-WW / 2 - q, yt + q, 0.001)],
                    'xy', zr - q, zr + 0.01)
    f = 0.0025                                   # (the flare where the hood's back meets the housing top: one cast body; its top under the glass pocket's edge)
    flares = [K.slab([(zr, HT - 0.001, 0.0), (zr + f + 0.001, HT - 0.001, 0.0), (zr, HT + f, 0.0)], 'zy', -xo, xo)]
    add(g, 'optic_wzN__body', hs([band, upper, outer] + flares, cuts=[inner, slope, pocket], bevel=0.0009, cb=0.0004))
    # the front glass, 4 mm inside the opening (below the sloped cut), its rim in the walls
    add(g, 'optic_wzN__glass', K.slab([(-WW / 2 - 0.0008, yb - 0.0008, 0.0), (WW / 2 + 0.0008, yb - 0.0008, 0.0),
                                       (WW / 2 + 0.0008, yt + 0.0008, 0.0), (-WW / 2 - 0.0008, yt + 0.0008, 0.0)], 'xy', zf + 0.004, zf + 0.005))
    # the battery tube across the front under the window, 3 mm proud of the front and of each side; its caps (the
    # right one's face violet, half the tube's width)
    by, br, bz = 0.0085, 0.0075, -0.038 + 0.0075 - 0.003
    bx = xo + 0.002 + 0.003                      # (the tube's ends: 3 mm out of the band's sides)
    add(g, 'optic_wzN__body', cyl((-bx + 0.0015, by, bz), (bx - 0.0015, by, bz), br, k=20, up=(0.0, 0.0, 1.0)))
    for s_ in (-1, 1):
        add(g, 'optic_wzN__body', cyl((s_ * (bx - 0.002), by, bz), (s_ * bx, by, bz), br - 0.0006, k=20, up=(0.0, 0.0, 1.0)))
    add(g, 'optic_wzN__violet', cyl((bx - 0.0004, by, bz), (bx + 0.0006, by, bz), 0.0036, k=16, up=(0.0, 0.0, 1.0)))
    # two rubber buttons on the housing's back
    for x in (-0.0068, 0.0068):
        add(g, 'optic_wzN__rubber', hs([K.slab([(x - 0.004, 0.0065, 0.0015), (x + 0.004, 0.0065, 0.0015), (x + 0.004, 0.0112, 0.0015),
                                                (x - 0.004, 0.0112, 0.0015)], 'xy', 0.0322, 0.0345)], bevel=0.0006, cb=0.0))
    jaws(g, -0.033, 0.03, nut_z=0.01, knob=True)
    lz = zr - 0.003                              # (the pane 0.5 mm behind the pocket's floor, its rim in the frame)
    e = 0.001
    lens(g, lz, [(-WW / 2 - e, yb - e), (WW / 2 + e, yb - e), (WW / 2 + e, yt + e), (-WW / 2 - e, yt + e)])
    return finish(g, round(HA, 4), round(lz, 4), zf, (WW, WH), (0.0, round(top, 4), round((zf + 0.006 + zr) / 2, 4)),
                  (round(2 * (xo - c), 4), round(zr - zf - 0.006, 4)))


# ================================================================================================ the pistol mini dot
def minidot():
    WW, WH = 0.018, 0.015                        # the window's inner width and height
    BT = 0.0065                                  # the base's top (the deck)
    HUMP = BT + 0.0035                           # the emitter hump's top
    yb = HUMP + 0.0005                           # the window's inner bottom (the eye looks over the hump into it)
    HA = yb + WH / 2; yt = HA + WH / 2           # the axis's height, the window's inner top
    top, c = yt + 0.005, 0.003                   # the hood's top (a 5 mm bar), its top corners' chamfers
    zf, zr = -0.017, -0.009                      # the hood's front and back (8 mm deep at its foot)
    Z0, Z1, ZC = -0.017, 0.017, 0.004            # the base's front and back, where the cheeks run out
    g = KitPart('w_optic_minidot', 'optic'); paint(g)

    def hx(y): return 0.0125 + (0.0118 - 0.0125) * (y - BT) / (top - BT)    # (the hood's outer half width: it tapers)
    # the base: flat underneath (it sits in the slide's cut), its sides tapered in 1.5 mm toward the deck, chamfered
    base = K.slab([(-0.014, 0.0, 0.0), (0.014, 0.0, 0.0), (0.0125, BT, 0.0), (-0.0125, BT, 0.0)], 'xy', Z0, Z1)
    add(g, 'optic_wzN__body', hs([base], bevel=0.0015, segs=1, cb=0.0))
    # the hood and its cheeks, one shape: the window frame at the front, the side walls running back as tapered cheeks
    # that fall from the hood's top to the deck (the wedge profile), open between them over the deck
    yl = BT - 0.0003                             # (the shell 0.3 mm into the deck)
    shell = K.slab([(-hx(yl), yl, 0.0), (hx(yl), yl, 0.0), (hx(top - c), top - c, 0.0), (hx(top) - c, top, 0.0), (-hx(top) + c, top, 0.0),
                    (-hx(top - c), top - c, 0.0)], 'xy', zf, ZC)
    tunnel = K.slab([(-WW / 2, yb, 0.0015), (WW / 2, yb, 0.0015), (WW / 2, yt, 0.0015), (-WW / 2, yt, 0.0015)], 'xy', zf - 0.01, zr + 0.01)
    opentop = K.slab([(-0.0099, yl - 0.0005, 0.0), (0.0099, yl - 0.0005, 0.0), (0.0099, top + 0.01, 0.0), (-0.0099, top + 0.01, 0.0)],
                     'xy', zr, ZC + 0.01)     # (through the shell's floor: the deck is the base's top alone)
    cheek = K.slab([(zr, top, 0.0), (zr, top + 0.02, 0.0), (ZC + 0.01, top + 0.02, 0.0), (ZC + 0.01, BT - 0.0005, 0.0),
                    (ZC + 0.0005, BT - 0.0005, 0.0)], 'zy', -0.03, 0.03)
    lean = K.slab([(zf - 0.001, BT + 0.001, 0.0), (zf + 0.003, top - 0.002, 0.0), (zf + 0.005, top, 0.0), (zf + 0.005, top + 0.01, 0.0),
                   (zf - 0.001, top + 0.01, 0.0)], 'zy', -0.03, 0.03)     # (the front leans back 3 mm, its top edge chamfered 2)
    add(g, 'optic_wzN__body', hs([shell], cuts=[tunnel, cheek, lean], through=[opentop], bevel=0.0012, segs=1, cb=0.0005))
    # the emitter: a centred hump 10 mm wide, 3.5 mm over the deck, 7 mm long, its sloped face toward the window; the
    # violet button on its left face
    hump = K.slab([(0.006, BT - 0.001, 0.0), (0.013, BT - 0.001, 0.0), (0.013, HUMP, 0.0015), (0.0085, HUMP, 0.0015)], 'zy', -0.005, 0.005)
    add(g, 'optic_wzN__body', hs([hump], bevel=0.0009, cb=0.0))
    add(g, 'optic_wzN__violet', cyl((-0.0063, (BT + HUMP) / 2 + 0.0002, 0.0105), (-0.0045, (BT + HUMP) / 2 + 0.0002, 0.0105), 0.0014,
                                    k=12, up=(0.0, 0.0, 1.0)))
    lz = zr - 0.002                              # (the pane at the window's back, its rim in the frame)
    e = 0.0005
    lens(g, lz, [(-WW / 2 - e, yb - e), (WW / 2 + e, yb - e), (WW / 2 + e, yt + e), (-WW / 2 - e, yt + e)])
    return finish(g, round(HA, 4), round(lz, 4), zf, (WW, WH), (0.0, round(top, 4), round((zf + 0.005 + zr) / 2, 4)),
                  (round(2 * (hx(top) - c), 4), round(zr - zf - 0.005, 4)))


BUILD = {'reddot': reddot, 'holo': holo, 'minidot': minidot}

if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out_dir = argv[0] if argv else '.'
    os.makedirs(out_dir, exist_ok=True)
    for key in argv[1:] or list(BUILD):
        g = BUILD[key]()
        path, lo, hi, tris, n = g.export(out_dir)
        for (node, slot), bm in sorted(g.pieces.items()):
            print('  PIECE %s__%s %d tris' % (node, slot, sum(len(f.verts) - 2 for f in bm.faces)))
        print('NOTES', key, json.dumps(g.spots), json.dumps(g.extra))
        print('BUILT', key, tris, 'tris', n, 'pieces', 'lo', lo, 'hi', hi, '->', path)
