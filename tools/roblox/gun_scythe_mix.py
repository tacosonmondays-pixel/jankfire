# THE SCYTHE MIX (w_scythe + w_scythe_rifle, keys 'scythe' and 'scythe_rifle'). The owner, 12 Dec 2026, via weapon ideas
# and guns-remodel: "fix the current scythe gun": the Scythe should read as a MACHINE, a scythe that is a gun in both
# forms, in the MIX look of the base guns (a believable object, chunky, crisp bevels, two tones and one accent, about
# 3-6k tris). The v3 build (gun_scythe.py) stays as it was: its look is the pre-MIX beta skin.
# The same layout, spots and sizes as v3 (the hands never move), front to back along the haft (z):
#   - a ported BRAKE (its face z -1.38: the rifle's muzzle), the teal COLLAR behind it (the accent), a short EXPOSED
#     BARREL, then the HEAD: a chunky block round the barrel with a two-lug HINGE on its left flank, the vertical
#     hinge PIN through both lugs (a teal cap on top) and the LATCH beside it, a locking pin in a guide on the top lug;
#   - the HAFT: a vented heat shroud over the barrel, the vents cut right through so the barrel shows inside, steel
#     ferrules at both ends; the ribbed rubber FORE BAND (the off hand, z -0.45);
#   - the RECEIVER of a bolt gun: the scope's channel along its top, the ejection port with the bolt on the left (the
#     side first person sees) and the bolt handle with its dark knob, one broad panel on the right, a box MAGAZINE
#     under it, the trigger in its guard;
#   - the ribbed rubber GRIP WRAP round (0, 0, 0), a ferrule, the HEEL (the butt: a flat top, the hat seat, rounding
#     down into the toe) with a short ported BACK MUZZLE on the axis (the scythe's dash fires a round out the back).
# MOVING (weapon ideas' brief, 12 Dec):
#   - blade (blade_wzB__steel / __spine / __metal, blade_wzN__edge) and blade_hinge
#     (the eye round the pin and the clamp that holds the blade): the blade UNFOLDS about the pin instead of sliding. Scythe: out to the left, on
#     its flat at y 0.02 (v3's pose and tip), the edge on its inner curve. Rifle: folded back about the pin flat along
#     the haft's left side, the edge toward the haft, in the KEEPER clip near its tip. The form change is one turn about the pin: FOLD degrees about +y, pivot PIN.
#   - bolt: the action's bolt and handle, its own node: the rifle's reload already plays a `bolt` channel (parts.bolt).
#   - latch: the locking pin. Down in the scythe (through the top lug into the blade's clamp), lifted LATCH_UP in the
#     rifle (its end back inside the lug): it drops when the blade locks open.
#   - scope (scope_wzB__frame / __dark / scope_wzN__glass / __deck: the v3 names): sunk in the receiver's channel in
#     the scythe, up SCOPE_UP in the rifle (v3's move).
# Spots: grip (0, 0, 0), fore (0, 0, -0.45), muzzleback (0, 0, BACK_Z: the back muzzle's face, pointing +z); scythe: mid
# (-0.3, 0.02, -1.25), muzzle (-0.7, 0.02, -1.16) at the blade's tip; rifle: mid (0, 0, -0.6), muzzle (0, 0, -1.38),
# sight (0, 0.0775, -0.072) at the eyepiece. Hat on the heel's flat top, as v3. The notes carry the pivots and `form`
# (each moving node's move to the other model). No text or logos.
# Zones: A = the haft's shroud (wraps); B = the head, the receiver, the blade, the scope; N = the rest.
#   blender -b --factory-startup -P tools/roblox/gun_scythe_mix.py -- <out_dir> [scythe] [scythe_rifle]
import bpy, bmesh, sys, os, math, json
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import slab, add
from gun_solid import rect
from gun_m4test import C, hs, slot8, lathe      # (the M4's helpers; importing it sets the phone knobs)
from gun_minigren import lathe_y
from gun_optics import cyl
from gun_melee import interp

# ---- colours (two tones, one accent): satin gunmetal, a dark polymer, rubber; the blade's steel; teal
SHROUD, METAL, DARK, RUBBER, BARREL = '353940', '848b95', '26282d', '1c1d21', '8a919b'
STEEL, EDGE, TANG, TEAL, GLASS, VOID = '8d959f', 'eef1f4', '3b4048', '3ee6c8', '1b2531', '060708'
SPINE = '59606a'                            # the blade's raised back, darker than its flats

# ---- the layout (metres, weapon frame: x right, y up, z back)
BF = -1.38                                  # the brake's face (the rifle's muzzle)
RB = 0.0135                                 # the barrel's radius
RBI = 0.0205                                # its heavy part inside the shroud (no daylight through the vents)
SR, SRI = 0.028, 0.0235                     # the shroud's outer and inner radii
HZ0, HZ1, HX, HY0, HY1 = -1.285, -1.185, 0.036, -0.03, 0.0495     # the head block
PX, PZ = -0.062, -1.24                      # the hinge pin (vertical, x and z)
LUG_T, LUG_B = (0.034, 0.0435), (-0.0065, 0.0055)                  # the lugs' y spans (top, bottom)
KN_R, KN_Y = 0.021, (0.0075, 0.0325)       # the knuckle (blade_hinge): radius, y span
Y0 = 0.02                                   # the blade's middle plane
FOLD = 85.0                                 # the blade's turn, scythe -> rifle, degrees about +y through the pin
                                            # (the folded tip stops 8.7 mm off the shroud; 86 touches it)
LX, LZ = PX - 0.0235, PZ                    # the latch's line: outboard of the pin, over the blade's clamp
LATCH_UP = 0.01                             # its lift in the rifle
ZF, ZB = -0.405, -0.05                      # the receiver
KEEP = -0.622                               # the keeper clip's middle (z), by the folded blade's tip
BOLT = (-0.024, 0.004, -0.198)              # the bolt's axis (left wall), at its handle
BOLT_LIFT, BOLT_PULL = -0.87, 0.075         # the reload's lift (radians about +z) and pull (metres back)
RIM, XS, CH = 0.036, 0.034, 0.0235          # its top, half width, the channel's half width
AXIS_S, SCOPE_UP, SCOPE_Z = 0.013, 0.0645, -0.24
AXIS_R = AXIS_S + SCOPE_UP
FOOT_S = -0.0365                            # the scope mounts' feet (scythe)
FLOOR = FOOT_S - 0.002                      # the channel's floor
SF, SE = -0.383, -0.072                     # the scope's objective and eyepiece faces
BACK_Z = 0.198                              # the back muzzle's face (r21: 15 mm in from 0.213, so in the rifle's
#                                             first-person hold nothing reaches through the right forearm's face)
HAT = ((0.0, 0.03, 0.122), 0.09)            # the hat seat on the heel's top (v3's)

# the blade's outline in the scythe pose (x, z) at y Y0: its back, the outer curve (forward, -z), and its ground edge, the
# inner curve (toward the hands: a scythe cuts on the pull; folded, the edge lies toward the haft); its end inside the
# clamp, the tip at v3's (-0.70, -1.16)
CLAMP_W = 0.026                             # half the clamp's width at its mouth
ROOT_X, CLAMP_X, EDGE_X = -0.104, -0.131, -0.152      # the blade's hidden end, the clamp's mouth, where the edge starts


def smooth(pts, n=160):
    """a curve through pts with no corners (a natural cubic spline over the chord length), as n + 1 points"""
    P = np.array(pts, float); t = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); h = np.diff(t); m = len(t)
    A = np.eye(m); B = np.zeros((m, 2))
    for i in range(1, m - 1):
        A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]
        B[i] = 6 * ((P[i + 1] - P[i]) / h[i] - (P[i] - P[i - 1]) / h[i - 1])
    M = np.linalg.solve(A, B); out = []
    for q in np.linspace(0, t[-1], n + 1):
        i = min(m - 2, max(0, int(np.searchsorted(t, q, 'right')) - 1)); a, b = t[i + 1] - q, q - t[i]
        out.append(tuple(float(v) for v in (M[i] * a ** 3 + M[i + 1] * b ** 3) / (6 * h[i])
                         + (P[i] / h[i] - M[i] * h[i] / 6) * a + (P[i + 1] / h[i] - M[i + 1] * h[i] / 6) * b))
    return out


# (a short neck hidden in the clamp, then a shoulder: the blade is as wide as the clamp where it leaves it and nearly full
# width a quarter of the way out)
BACK_C = ([(ROOT_X, -1.2600), (CLAMP_X, -1.2600)] + smooth([(CLAMP_X - 0.001, -1.2680), (-0.160, -1.3130), (-0.212, -1.3450),
          (-0.300, -1.3580), (-0.400, -1.3490), (-0.500, -1.3180), (-0.600, -1.2600), (-0.700, -1.1600)]))[::-1]
EDGE_C = ([(ROOT_X, -1.2200), (CLAMP_X, -1.2200)] + smooth([(CLAMP_X - 0.001, -1.2130), (-0.210, -1.2325), (-0.300, -1.2425),
          (-0.450, -1.2350), (-0.600, -1.2020), (-0.700, -1.1600)]))[::-1]
SWEDGE = (-0.50, -0.63)                     # the back thins to a bevel between these, on to the tip, in the flats' grey

def rot_y(deg, at):
    """a turn of deg about the +y line through at (weapon frame) as a Blender-frame 4x4 (weapon +y = Blender +Z)"""
    P = K._P(*at)
    return Matrix.Translation(P) @ Matrix.Rotation(math.radians(deg), 4, 'Z') @ Matrix.Translation(-P)


def about_z(bm, deg):
    """turn a bm about the weapon's z axis (the haft), +x toward +y"""
    bm.transform(Matrix.Rotation(-math.radians(deg), 4, 'Y'))
    return bm


def split_faces(bm, test):
    """(rest, chosen): two copies of bm, faces split by test(centre in the weapon frame)"""
    out = []
    for keep in (False, True):
        b = bm.copy()
        gone = [f for f in b.faces if bool(test(W(f.calc_center_median()))) != keep]
        bmesh.ops.delete(b, geom=gone, context='FACES')
        out.append(b)
    bm.free()
    return out


def W(v):
    """Blender -> weapon frame"""
    return Vector((v.x, v.z, -v.y))


class TwoForm(K.SolidGun):
    """a SolidGun whose notes also carry the form move (each moving node's turn to the other model)"""
    def __init__(self, name, form):
        super().__init__(name)
        self.form = form

    def export(self, out_dir):
        if self.hat: self.spots['hat'] = tuple(round(v, 4) for v in self.hat[0])
        bpy.ops.wm.read_factory_settings(use_empty=True)
        objs = self.to_scene()
        for o in objs:
            base = o.name.split('.')[0].split('_wz')[0]
            if base in self.origins:
                at = K._P(*self.origins[base])
                o.data.transform(Matrix.Translation(-at)); o.matrix_world = Matrix.Translation(at)
        root = bpy.data.objects.new(self.name, None)
        bpy.context.scene.collection.objects.link(root)
        lo, hi = self.bounds()
        meta = {'kind': 'weapon', 'id': self.name[2:], 'set': 'kit', 'lo': lo, 'hi': hi, 'spots': self.spots,
                'pivots': {k: [round(v, 5) for v in at] for k, at in self.origins.items()},
                'hatAt': [[round(v, 4) for v in self.hat[0]], self.hat[1]], 'hat_size': self.hat[1],
                'form': form_notes(self.form)}
        root['jf'] = json.dumps(meta)
        for o in objs: o.parent = root
        path = os.path.join(out_dir, self.name + '.glb')
        bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=False, export_apply=True,
                                  export_animations=False, export_yup=True, export_extras=True,
                                  export_vertex_color='NONE')
        return path, lo, hi, self.tris(), len(self.pieces)


def form_notes(form):
    """each moving node's move from this model to the other: p_other = cf * p (cf as x, y, z, R00 .. R22, file metres,
       the model's own space), and the same as a turn: pivot, axis, degrees, then a move"""
    s = 1 if form == 'scythe' else -1
    a = math.radians(FOLD * s)
    c, n = math.cos(a), math.sin(a)
    R = [[c, 0.0, n], [0.0, 1.0, 0.0], [-n, 0.0, c]]           # (a turn about +y: x' = c x + n z, z' = -n x + c z)
    pin = (PX, Y0, PZ)
    t = [pin[i] - sum(R[i][j] * pin[j] for j in range(3)) for i in range(3)]
    turn = {'pivot': [round(v, 5) for v in pin], 'axis': [0.0, 1.0, 0.0], 'deg': round(FOLD * s, 3), 'move': [0.0, 0.0, 0.0],
            'cf': [round(v, 5) for v in t] + [round(R[i][j], 5) for i in range(3) for j in range(3)]}
    sc = (0.0, AXIS_S if s > 0 else AXIS_R, SCOPE_Z)
    lt = (LX, latch_y(s < 0), LZ)
    slide = lambda piv, d: {'pivot': [round(v, 5) for v in piv], 'axis': [0.0, 1.0, 0.0], 'deg': 0.0, 'move': [0.0, d, 0.0],
                            'cf': [0.0, round(d, 5), 0.0, 1, 0, 0, 0, 1, 0, 0, 0, 1]}
    return {'other': 'scythe_rifle' if s > 0 else 'scythe', 'nodes': ['blade', 'blade_hinge', 'latch', 'scope'],
            'turn': {'blade': turn, 'blade_hinge': turn, 'latch': slide(lt, LATCH_UP * s), 'scope': slide(sc, SCOPE_UP * s)}}


def latch_y(up):
    """the latch's pivot height (the knob's underside)"""
    return 0.058 + (LATCH_UP if up else 0.0)


# ================================================================================================= the static parts
def front(g):
    """the brake, the collar, the barrel, the head with its hinge lugs and pin, the shroud and its ferrules, the fore band"""
    # the ported brake (dark): one turned body with two deep grooves, a thick bar over and under closing them, so each
    # side shows two ports with a dark floor; a clean round bore 14 mm deep (no booleans)
    ri, ro, rg = 0.0105, 0.03, 0.0165
    add(g, 'muzzle_wzN__dark', lathe([(BF, ri), (BF, 0.0265), (BF + 0.0035, ro), (-1.3715, ro), (-1.3715, rg), (-1.3645, rg),
                                      (-1.3645, ro), (-1.3595, ro), (-1.3595, rg), (-1.3525, rg), (-1.3525, ro), (-1.3455, ro),
                                      (-1.342, 0.0265), (-1.342, ri)], sides=40, closed=True))
    arc = [(0.0293 * math.cos(math.radians(a)), 0.0293 * math.sin(math.radians(a))) for a in range(38, 143, 13)]
    for sg in (1, -1):
        add(g, 'muzzle_wzN__dark', slab([(x, y * sg) for x, y in arc], 'xy', -1.373, -1.350))
    add(g, 'muzzle_wzN__void', lathe([(-1.366, 0), (-1.366, 0.0112), (-1.343, 0.0112), (-1.343, 0)], sides=32))
    # the teal collar and the barrel (one tube from the brake to the receiver: bare in front of the head, inside the shroud)
    add(g, 'collar_wzN__teal', lathe([(-1.3425, 0), (-1.3425, 0.0235), (-1.341, 0.0255), (-1.3305, 0.0255), (-1.329, 0.0235),
                                      (-1.329, 0)], sides=40))
    add(g, 'haft_wzN__barrel', lathe([(-1.336, 0), (-1.336, RB), (-1.22, RB), (-1.22, 0)], sides=32))
    add(g, 'haft_wzN__inner', lathe([(-1.225, 0), (-1.225, RBI), (-0.44, RBI), (-0.44, 0)], sides=40))
    # the head: a chunky block round the barrel, both lugs grown out of its left flank round the pin
    block = slab(C([(HZ0, -0.02, 0.004), (HZ0 + 0.018, HY0, 0.006), (HZ1, HY0, 0.008), (HZ1, 0.034, 0.005), (HZ1 - 0.018, HY1, 0.008), (HZ0 + 0.034, HY1, 0.008),
                    (HZ0, 0.024, 0.004)]), 'zy', -HX, HX)
    lug = C([(PZ - 0.034, -0.03), (PZ - 0.026, PX - 0.036, 0.023), (PZ + 0.026, PX - 0.036, 0.023), (PZ + 0.034, -0.03)])
    lugs = [slab(lug, 'zx', y0, y1) for y0, y1 in (LUG_T, LUG_B)]
    # (the knuckle turns between the lugs, 6 mm off the block's flank; the folded blade's root passes 4 mm off it)
    hpan = slab(slot8(HZ0 + 0.026, HZ1 - 0.014, -0.012, 0.026, 0.007), 'zy', HX - 0.003, HX + 0.02)
    corners = [slab(t, 'xy', HZ0 - 0.02, HZ1 + 0.02) for t in (          # (three long corners cut off at 45; the fourth is the lug's)
        [(HX - 0.013, HY1 + 0.01), (HX - 0.013, HY1), (HX, HY1 - 0.013), (HX + 0.01, HY1 - 0.013), (HX + 0.01, HY1 + 0.01)],
        [(HX - 0.012, HY0 - 0.01), (HX - 0.012, HY0), (HX, HY0 + 0.012), (HX + 0.01, HY0 + 0.012), (HX + 0.01, HY0 - 0.01)],
        [(-HX + 0.012, HY0 - 0.01), (-HX + 0.012, HY0), (-HX, HY0 + 0.012), (-HX - 0.01, HY0 + 0.012), (-HX - 0.01, HY0 - 0.01)])]
    corners += [slab(t, 'zx', HY0 - 0.02, HY1 + 0.02) for t in (         # (and its upright corners, but the lugs')
        [(HZ1 - 0.013, HX + 0.01), (HZ1 - 0.013, HX), (HZ1, HX - 0.013), (HZ1 + 0.01, HX - 0.013), (HZ1 + 0.01, HX + 0.01)],
        [(HZ0 + 0.014, HX + 0.01), (HZ0 + 0.014, HX), (HZ0, HX - 0.014), (HZ0 - 0.01, HX - 0.014), (HZ0 - 0.01, HX + 0.01)],
        [(HZ0 + 0.01, -HX - 0.01), (HZ0 + 0.01, -HX), (HZ0, -HX + 0.01), (HZ0 - 0.01, -HX + 0.01), (HZ0 - 0.01, -HX - 0.01)])]
    # (the top ear sits in a square seat cut down into the block's top-left edge, its floor the ear's top)
    seat = slab(C(rect(PZ - 0.034, PZ + 0.034, -HX - 0.02, -HX + 0.012, 0.0)), 'zx', LUG_T[1], HY1 + 0.02)
    add(g, 'head_wzB__metal', hs([block] + lugs, cuts=[hpan, seat] + corners, bevel=0.0042, segs=2, cb=0.001))
    # the pin through both lugs, its teal cap on top, a nut under
    add(g, 'head_wzB__metal', lathe_y([(LUG_B[0] - 0.004, 0.0), (LUG_B[0] - 0.004, 0.0085), (LUG_B[0] - 0.0005, 0.0085),
                                       (LUG_B[0] - 0.0005, 0.0055), (LUG_T[1] + 0.0005, 0.0055), (LUG_T[1] + 0.0005, 0.0)],
                                      sides=16, x=PX, z=PZ))
    add(g, 'head_wzN__teal', lathe_y([(LUG_T[1] - 0.0005, 0.0), (LUG_T[1] - 0.0005, 0.0082), (LUG_T[1] + 0.0045, 0.0082),
                                      (LUG_T[1] + 0.0065, 0.0062), (LUG_T[1] + 0.0065, 0.0)], sides=32, x=PX, z=PZ))
    # the latch's guide on the top lug
    add(g, 'head_wzB__metal', lathe_y([(LUG_T[1] - 0.001, 0.0), (LUG_T[1] - 0.001, 0.0066), (0.0565, 0.0066), (0.0575, 0.0056),
                                       (0.0575, 0.0)], sides=28, x=LX, z=LZ))
    # the vented shroud: a tube over the barrel, two long vents and a short one along each side and the belly, 18 mm wide, cut right
    # through; the keeper's band sits between the last two
    tube = lathe([(HZ1 + 0.004, SRI), (HZ1 + 0.004, SR), (-0.5015, SR), (-0.5015, SRI)], sides=40, closed=True)
    vents = []
    for ang in (14.0, 166.0, 270.0):
        for z0, z1 in ((-1.150, -0.915), (-0.883, -0.655), (-0.573, -0.523)):
            vents.append(about_z(slab(C(rect(z0, z1, -0.009, 0.009, 0.0088)), 'zy', SRI - 0.003, SR + 0.006), ang))
    add(g, 'haft_wzA__shroud', hs([tube], cuts=vents, bevel=0.0012, cb=0))
    # the keeper: a band round the shroud with two short jaws on its left; the folded blade's end lies between them
    add(g, 'haft_wzN__dark', lathe([(KEEP - 0.016, 0), (KEEP - 0.016, 0.0315), (KEEP - 0.014, 0.0335), (KEEP + 0.014, 0.0335),
                                    (KEEP + 0.016, 0.0315), (KEEP + 0.016, 0)], sides=40))
    ring = [(0.0255 * math.cos(math.radians(a)), 0.0255 * math.sin(math.radians(a))) for a in (117, 135, 153, 171)]
    kp = slab(C(ring + [(-0.046, 0.006, 0.008), (-0.0655, 0.006, 0.005), (-0.0655, 0.034, 0.005), (-0.042, 0.034, 0.008)]),
              'xy', KEEP - 0.0115, -0.587)
    slot = slab(C(rect(-0.09, -0.0335, 0.0138, 0.0262, 0.004)), 'xy', KEEP - 0.03, -0.593)     # (closed behind the blade's tip)
    add(g, 'haft_wzN__dark', hs([kp], cuts=[slot], bevel=0.0024, cb=0.0008))
    # the ferrules
    for z0, z1 in ((HZ1 - 0.003, HZ1 + 0.012), (-0.507, -0.494)):
        add(g, 'haft_wzN__metal', lathe([(z0, 0), (z0, SR + 0.0005), (z0 + 0.0015, SR + 0.003), (z1 - 0.0015, SR + 0.003),
                                         (z1, SR + 0.0005), (z1, 0)], sides=36))
    # the fore band: two broad rubber ribs, then a flare into the receiver
    add(g, 'wrap_wzN__rubber', lathe([(-0.496, 0), (-0.496, SR + 0.001), (-0.4925, SR + 0.0035), (-0.4645, SR + 0.0035),
                                      (-0.461, SR + 0.001), (-0.4545, SR + 0.001), (-0.451, SR + 0.0035), (-0.4255, SR + 0.0035),
                                      (-0.422, SR + 0.001), (-0.422, 0)], sides=36))
    add(g, 'receiver_wzB__metal', lathe([(-0.424, 0), (-0.424, SR - 0.001), (-0.412, SR + 0.001), (ZF + 0.004, 0.031),
                                         (ZF + 0.004, 0)], sides=36))


def receiver(g):
    """the bolt gun's action with the scope's channel, the port and bolt, the bolt handle, the panel, the guard and
       trigger, the magazine"""
    body = slab([(-XS, RIM), (-XS, -0.032), (-0.022, -0.052), (0.022, -0.052), (XS, -0.032), (XS, RIM)], 'xy', ZF, ZB)   # (its lower sides cut in)
    chan = slab(C(rect(ZF + 0.015, ZB - 0.015, FLOOR, RIM + 0.03, 0.008)), 'zy', -CH, CH)
    port = slab(C([(-0.302, -0.0095, 0.005), (-0.184, -0.0095, 0.003), (-0.178, -0.0045, 0.003), (-0.1, -0.0045, 0.005),
                   (-0.1, 0.0175, 0.005), (-0.302, 0.0175, 0.005)]), 'zy', -XS - 0.02, -CH + 0.002)      # (right through: the port, then the
                                                                                # handle's slot, under one straight top edge)
    panel = slab(slot8(-0.37, -0.09, -0.024, 0.024, 0.008), 'zy', XS - 0.003, XS + 0.02)
    add(g, 'receiver_wzB__metal', hs([body], cuts=[chan, port, panel], bevel=0.0042, segs=2, cb=0.0012))
    # THE BOLT (node "bolt", pivot on its axis): its body across the port, buried in the wall at both ends; the handle out
    # to the left and down, a dark knob. The rifle's reload lifts it BOLT_LIFT and slides it back BOLT_PULL
    add(g, 'bolt_wzN__barrel', lathe([(-0.315, 0), (-0.315, 0.0062), (-0.3085, 0.0062), (-0.3085, 0.0095), (-0.165, 0.0095), (-0.165, 0)], sides=32, x=BOLT[0], y=BOLT[1]))
    add(g, 'bolt_wzN__metal', cyl((BOLT[0], BOLT[1], -0.198), (-0.066, -0.019, -0.194), 0.0065, k=12))
    add(g, 'bolt_wzN__dark', lathe([(-0.06, 0), (-0.06, 0.0105), (-0.0555, 0.0155), (-0.0825, 0.0155), (-0.0875, 0.0105),
                                    (-0.0875, 0)], sides=32, y=-0.0205, z=-0.1945, axis='x'))
    # (a guide rod on the bolt's axis, so the slot behind it is never empty: the bolt slides back over it)
    add(g, 'receiver_wzN__inner', lathe([(-0.175, 0), (-0.175, 0.0062), (-0.092, 0.0062), (-0.092, 0)], sides=24, x=BOLT[0], y=BOLT[1]))
    g.origins['bolt'] = BOLT
    # the trigger guard (10 mm of stock) and the trigger
    gout = slab(C([(-0.134, -0.044), (-0.054, -0.048), (-0.054, -0.07, 0.012), (-0.07, -0.097, 0.014), (-0.122, -0.097, 0.016),
                   (-0.134, -0.08, 0.01)]), 'zy', -0.0065, 0.0065)
    ghole = slab(C(rect(-0.123, -0.065, -0.087, -0.035, 0.011)), 'zy', -0.02, 0.02)
    add(g, 'guard_wzN__dark', hs([gout], cuts=[ghole], bevel=0.0024, cb=0.0008))
    add(g, 'guard_wzN__metal', hs([slab(C([(-0.0905, -0.049), (-0.0815, -0.049), (-0.0835, -0.062, 0, 's'), (-0.0905, -0.0755, 0.003),
                                             (-0.0975, -0.0745, 0, 's'), (-0.095, -0.062, 0, 's')]), 'zy', -0.0042, 0.0042)],
                                  bevel=0.0012))
    # the box magazine under the action, raked a little, one broad panel a side, a floorplate
    box = slab(C([(-0.29, -0.0445), (-0.182, -0.0445), (-0.186, -0.101, 0.004), (-0.296, -0.104, 0.004)]), 'zy', -0.0185, 0.0185)
    mcut = [slab(slot8(-0.276, -0.198, -0.092, -0.06, 0.006), 'zy', *sorted((s * 0.016, s * 0.04))) for s in (1, -1)]
    add(g, 'mag_wzN__dark', hs([box], cuts=mcut, bevel=0.003, cb=0.0008))
    add(g, 'mag_wzN__dark', hs([slab(C(rect(-0.301, -0.181, -0.112, -0.099, 0.005)), 'zy', -0.022, 0.022)], bevel=0.003))


def rear(g):
    """the flare out of the receiver, the grip wrap, a ferrule, the heel and the back muzzle"""
    add(g, 'receiver_wzB__metal', lathe([(ZB - 0.006, 0), (ZB - 0.006, 0.03), (ZB + 0.004, 0.0295), (ZB + 0.016, 0.026),
                                         (ZB + 0.016, 0)], sides=36))
    gp = [(ZB + 0.014, 0), (ZB + 0.014, 0.0255)]
    for z0, z1 in ((-0.034, -0.006), (-0.002, 0.026), (0.03, 0.056)):
        gp += [(z0, 0.0255), (z0 + 0.0035, 0.0285), (z1 - 0.0035, 0.0285), (z1, 0.0255)]
    gp += [(0.06, 0.0255), (0.06, 0)]
    add(g, 'wrap_wzN__rubber', lathe(gp, sides=36))
    add(g, 'heel_wzN__metal', lathe([(0.057, 0), (0.057, 0.025), (0.0585, 0.0285), (0.0705, 0.0285), (0.072, 0.025),
                                     (0.074, 0.025), (0.074, 0)], sides=36))
    # (r21: the butt's back 11-12 mm in and its top-back corner rounder, for the rifle's first-person hold)
    hl = slab(C([(0.07, 0.03, 0.003), (0.152, 0.03, 0.024), (0.18, -0.006, 0, 's'), (0.187, -0.058, 0.022),
                 (0.175, -0.097, 0.016), (0.125, -0.074, 0, 's'), (0.07, -0.042, 0.012)]), 'zy', -0.031, 0.031)
    pads = [slab(slot8(0.097, 0.167, -0.044, 0.016, 0.01), 'zy', *sorted((s * 0.0245, s * 0.05))) for s in (1, -1)]
    add(g, 'heel_wzN__dark', hs([hl], cuts=pads, bevel=0.0055, segs=2, cb=0.0012))
    for s in (1, -1):         # (a rubber pad in each panel, its face 1 mm under the side)
        pad = slab(slot8(0.098, 0.166, -0.043, 0.015, 0.0095), 'zy', *sorted((s * 0.0235, s * 0.03)))
        add(g, 'heel_wzN__rubber', hs([pad], bevel=0.0018))
    # the back muzzle: a steel collar where it leaves the butt, its neck and a small dark brake like the front one (two
    # rings, a slot between them) round a bore 9.5 mm deep, its face at BACK_Z
    add(g, 'heel_wzN__metal', lathe([(0.151, 0), (0.151, 0.0262), (0.1755, 0.0262), (0.178, 0.0237), (0.178, 0)], sides=44))
    add(g, 'heel_wzN__void', lathe([(0.175, 0), (0.175, 0.0145), (0.1885, 0.0145), (0.1885, 0)], sides=44))
    ro, ri = 0.0205, 0.0135
    for prof in ([(0.1815, ri), (0.1815, ro), (0.1855, ro), (0.1855, ri)],
                 [(0.1895, ri - 0.0015), (0.1895, ro), (BACK_Z - 0.003, ro), (BACK_Z, ro - 0.003), (BACK_Z, ri - 0.0015)]):
        add(g, 'heel_wzN__dark', lathe(prof, sides=44, closed=True))
    add(g, 'heel_wzN__dark', slab(C(rect(-0.0055, 0.0055, 0.0125, 0.0195, 0.001)), 'xy', 0.175, 0.193))
    add(g, 'heel_wzN__dark', slab(C(rect(-0.0055, 0.0055, -0.0195, -0.0125, 0.001)), 'xy', 0.175, 0.193))


# ================================================================================================= the moving parts
def blade_at(x):
    """the blade's section at x: (back z, edge z, thickness, the back's bevel width, the raised back's width, its step, the
       edge band's width, half the height of its outer rim)"""
    u = max(0.0, (-0.15 - x) / 0.55)
    zo, zi = interp(BACK_C, x), interp(EDGE_C, x)
    w = zi - zo
    rw, T = min(0.023, 0.24 * w), 0.0145 * (1 - 0.5 * u)
    t = min(1.0, max(0.0, (SWEDGE[0] - x) / (SWEDGE[0] - SWEDGE[1]))); t = t * t * (3 - 2 * t)
    k = min(1.0, max(0.1, (x - SWEDGE[0]) / 0.08))         # (the plain bevel draws in to a hair at SWEDGE[0], so the
    ch = min(0.003, 0.06 * w) * k * (1 - t) + 0.8 * rw * t   # ground one grows from a point)
    return zo, zi, T, ch, rw, min(0.005, 0.08 * w), min(0.036, 0.37 * w), T * (0.5 - 0.2 * k) * (1 - t) + 0.0008 * t


def blade_bm():
    """the blade in the scythe pose, one loft: a raised back along the outer curve (ground thin toward the tip), hollow
       flats, a wide ground band to the edge on the inner curve"""
    xs = [ROOT_X, CLAMP_X, CLAMP_X - 0.001, -0.1335, -0.1365, -0.140, -0.144, -0.148, EDGE_X + 0.0008, EDGE_X - 0.0008, -0.156]
    arc = [p for p in BACK_C[::-1] if p[0] < -0.160]           # (the rest at even steps along the outer curve)
    run = [0.0]
    for a, b in zip(arc, arc[1:]): run.append(run[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    n = 25
    xs += [interp(list(zip(run, [p[0] for p in arc])), run[-1] * 0.985 * k / n) for k in range(n + 1)]
    secs = []
    for x in xs:
        zo, zi, T, ch, rw, st, bw, yo = blade_at(x)
        Tf, ea = 0.56 * T, min(0.002, 0.04 * (zi - zo))
        blunt = x > EDGE_X                  # (the heel by the clamp is not ground)
        top = [(zi - ea, 0.3 * T if blunt else 0.0008), (zi - bw, Tf / 2 if blunt else 0.8 * Tf / 2), (zo + rw + st, Tf / 2),
               (zo + rw, T / 2), (zo + ch, T / 2), (zo, yo)]
        loop = [(zi, 0.0)] + top + [(z, -y) for z, y in reversed(top)]
        secs.append([(x, Y0 + y, z) for z, y in loop])
    bm = bmesh.new()
    rings = [[bm.verts.new(K._P(*p)) for p in s] for s in secs]
    m = len(rings[0])
    for A, B in zip(rings, rings[1:]):
        for i in range(m):
            bm.faces.new((A[i], A[(i + 1) % m], B[(i + 1) % m], B[i]))
    tip = bm.verts.new(K._P(-0.70, Y0, -1.16))
    for i in range(m): bm.faces.new((rings[-1][i], rings[-1][(i + 1) % m], tip))
    bm.faces.new(rings[0])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K._shade(bm, 34.0)
    return bm


def blade(g):
    bl = blade_bm()
    back = lambda c: c.z < blade_at(c.x)[0] + blade_at(c.x)[4] + blade_at(c.x)[5] - 0.0006
    bevel = lambda c: c.x < SWEDGE[0] and c.z < blade_at(c.x)[0] + blade_at(c.x)[3] * 0.8 and (
        abs(c.y - Y0) > 0.02 * blade_at(c.x)[2] or c.x < SWEDGE[1] + 0.01)
    rest, ground = split_faces(bl, lambda c: c.x < EDGE_X - 0.0004 and c.z > blade_at(c.x)[1] - blade_at(c.x)[6] + 0.0006)
    flat, spine = split_faces(rest, lambda c: back(c) and not bevel(c))
    add(g, 'blade_wzB__steel', flat); add(g, 'blade_wzB__spine', spine); add(g, 'blade_wzN__edge', ground)
    # the eye round the pin and the clamp in one thick piece, filling the fork: the blade's end sits in its mouth, two
    # chunky bolts through both
    y0, y1 = KN_Y
    n = 12
    eye = [(PZ - KN_R * math.cos(math.pi * k / n), PX + KN_R * math.sin(math.pi * k / n)) for k in range(n + 1)]
    key = eye + [(PZ + CLAMP_W, CLAMP_X + 0.022, 0.008), (PZ + CLAMP_W, CLAMP_X, 0.005), (PZ - CLAMP_W, CLAMP_X, 0.005),
                 (PZ - CLAMP_W, CLAMP_X + 0.022, 0.008)]   # (wider at its mouth)
    add(g, 'blade_hinge_wzB__tang', hs([slab(C(key), 'zx', y0, y1)], bevel=0.0022, cb=0.0008))
    for x in (-0.1075, -0.1225):
        add(g, 'blade_wzB__metal', lathe_y([(y0 - 0.0052, 0.0), (y0 - 0.0052, 0.0042), (y0 - 0.004, 0.0054), (y1 + 0.004, 0.0054),
                                           (y1 + 0.0052, 0.0042), (y1 + 0.0052, 0.0)], sides=20, x=x, z=PZ))
    g.origins['blade'] = (PX, Y0, PZ)
    g.origins['blade_hinge'] = (PX, Y0, PZ)


def latch(g):
    """the locking pin, down (locked) in the scythe pose: its rod runs through the guide and the top lug 7 mm into the
       blade's clamp; up LATCH_UP in the rifle its end is back inside the lug and the blade is free to fold"""
    yk = latch_y(False)
    add(g, 'latch_wzN__metal', lathe_y([(yk - 0.0325, 0.0), (yk - 0.0325, 0.0042), (yk + 0.001, 0.0042), (yk + 0.001, 0.0)],
                                       sides=20, x=LX, z=LZ))
    add(g, 'latch_wzN__dark', lathe_y([(yk, 0.0), (yk, 0.0072), (yk + 0.0045, 0.0072), (yk + 0.0065, 0.0055), (yk + 0.0065, 0.0)],
                                      sides=24, x=LX, z=LZ))
    g.origins['latch'] = (LX, yk, LZ)


def scope(g):
    """the short scope on two ring mounts, sunk in the receiver's channel (scythe pose)"""
    A = AXIS_S
    prof = [(SF + 0.010, 0.0), (SF + 0.010, 0.0158), (SF, 0.0158), (SF, 0.019), (SF + 0.0025, 0.0222), (-0.338, 0.0222),
            (-0.326, 0.0142), (-0.166, 0.0142), (-0.154, 0.0188), (SE - 0.0035, 0.0188), (SE, 0.0172), (SE, 0.0138),
            (SE - 0.010, 0.0138), (SE - 0.010, 0.0)]
    add(g, 'scope_wzB__frame', lathe(prof, y=A, sides=28))
    add(g, 'scope_wzN__glass', lathe([(SF + 0.004, 0), (SF + 0.004, 0.0157), (SF + 0.005, 0.0157), (SF + 0.005, 0)], y=A, sides=28))
    add(g, 'scope_wzN__glass', lathe([(SE - 0.005, 0), (SE - 0.005, 0.0137), (SE - 0.004, 0.0137), (SE - 0.004, 0)], y=A, sides=28))
    # the turrets: elevation on top, parallax on the left, each a dark drum with a teal cap
    add(g, 'scope_wzB__frame', lathe_y([(A + 0.006, 0.0), (A + 0.006, 0.0125), (A + 0.016, 0.0125), (A + 0.018, 0.0105), (A + 0.018, 0.0)],
                                       sides=24, z=SCOPE_Z))
    add(g, 'scope_wzN__deck', lathe_y([(A + 0.0175, 0.0), (A + 0.0175, 0.0098), (A + 0.0205, 0.0098), (A + 0.0215, 0.0085),
                                       (A + 0.0215, 0.0)], sides=24, z=SCOPE_Z))
    add(g, 'scope_wzB__frame', lathe([(-0.006, 0), (-0.006, 0.0125), (-0.0165, 0.0125), (-0.0185, 0.0105), (-0.0185, 0)],
                                     y=A, z=SCOPE_Z, axis='x', sides=24))
    add(g, 'scope_wzN__deck', lathe([(-0.018, 0), (-0.018, 0.0098), (-0.021, 0.0098), (-0.022, 0.0085), (-0.022, 0)],
                                    y=A, z=SCOPE_Z, axis='x', sides=24))
    # the two ring mounts: a block in the channel (1 mm off its walls) up into a clamp round the tube
    yb, rc, hw = A - 0.0075, 0.0195, CH - 0.001
    for z0, z1 in ((-0.305, -0.277), (-0.201, -0.173)):
        foot = slab(C([(-hw, FOOT_S, 0.004), (hw, FOOT_S, 0.004), (hw, yb + 0.004, 0.003), (-hw, yb + 0.004, 0.003)]), 'xy', z0, z1)
        add(g, 'scope_wzB__dark', hs([foot], bevel=0.0018))
        add(g, 'scope_wzB__dark', lathe([(z0, 0.0138), (z0, rc), (z1, rc), (z1, 0.0138)], y=A, sides=28, closed=True))
    # the cover plate under the mounts: on the channel's floor in the scythe, flush with the receiver's rim in the rifle,
    # where it shuts the channel the scope came out of
    lid = slab(C(rect(ZF + 0.0153, ZB - 0.0153, RIM - 0.0055 - SCOPE_UP, RIM - 0.0005 - SCOPE_UP, 0.0015)), 'zy', -CH + 0.0003, CH - 0.0003)
    add(g, 'scope_wzB__dark', hs([lid], bevel=0.0012))
    g.origins['scope'] = (0.0, A, SCOPE_Z)


# ================================================================================================= the two models
def _build(form):
    g = TwoForm('w_scythe' if form == 'scythe' else 'w_scythe_rifle', form)
    g.slot('shroud', SHROUD, 's'); g.rough['shroud'] = 0.45
    g.slot('metal', METAL, 's'); g.rough['metal'] = 0.55
    g.slot('barrel', BARREL, 'm'); g.rough['barrel'] = 0.42
    g.slot('inner', '4b5059', 'p'); g.rough['inner'] = 0.8      # (the barrel inside the shroud, the bolt's guide rod)
    g.slot('dark', DARK, 'p'); g.slot('rubber', RUBBER, 'r')
    g.slot('frame', '30333a', 's'); g.rough['frame'] = 0.45     # (the scope's body: v3's piece name)
    # (the blade in flat paint, as v3's: a mirror metal goes the grey of whatever is round it and the edge is lost)
    g.slot('steel', STEEL, 'p'); g.rough['steel'] = 0.42
    g.slot('spine', SPINE, 'p'); g.rough['spine'] = 0.4
    g.slot('edge', EDGE, 'p'); g.rough['edge'] = 0.32
    g.slot('tang', TANG, 's'); g.rough['tang'] = 0.48
    g.slot('teal', TEAL, 'p'); g.rough['teal'] = 0.45
    g.slot('deck', TEAL, 'p'); g.rough['deck'] = 0.45
    g.slot('glass', GLASS, 's'); g.rough['glass'] = 0.12
    g.slot('void', VOID, 'm')
    front(g); receiver(g); rear(g); blade(g); latch(g); scope(g)
    g.hat = HAT
    back = (0.0, 0.0, BACK_Z)
    if form == 'scythe':
        g.spots = {'grip': (0.0, 0.0, 0.0), 'fore': (0.0, 0.0, -0.45), 'mid': (-0.3, 0.02, -1.25), 'muzzle': (-0.7, 0.02, -1.16),
                   'muzzleback': back}
    else:
        g.spots = {'grip': (0.0, 0.0, 0.0), 'fore': (0.0, 0.0, -0.45), 'mid': (0.0, 0.0, -0.6), 'muzzle': (0.0, 0.0, BF),
                   'sight': (0.0, round(AXIS_R, 4), SE), 'muzzleback': back}
        fold(g)
    return g


def fold(g, deg=None):
    """the rifle: the blade and its knuckle turned FOLD about the pin, the latch up, the scope up"""
    M = rot_y(FOLD if deg is None else deg, (PX, Y0, PZ))
    up = lambda d: Matrix.Translation(K._P(0.0, d, 0.0))
    for (node, slot), bm in g.pieces.items():
        base = node.split('_wz')[0]
        if base in ('blade', 'blade_hinge'): bm.transform(M)
        elif base == 'latch': bm.transform(up(LATCH_UP))
        elif base == 'scope': bm.transform(up(SCOPE_UP))
        else: continue
        bm.normal_update()
    g.origins['latch'] = (LX, latch_y(True), LZ)
    g.origins['scope'] = (0.0, AXIS_R, SCOPE_Z)


def scythe():
    """THE SCYTHE MIX, its scythe form (see the file's header)"""
    return _build('scythe')


def scythe_rifle():
    """THE SCYTHE MIX, its rifle form (see the file's header)"""
    return _build('scythe_rifle')


BUILD = {'scythe': scythe, 'scythe_rifle': scythe_rifle}

if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out_dir = argv[0] if argv else '.'
    os.makedirs(out_dir, exist_ok=True)
    for key in argv[1:] or list(BUILD):
        g = BUILD[key]()
        path, lo, hi, tris, n = g.export(out_dir)
        for (node, slot), bm in sorted(g.pieces.items()):
            print('  PIECE %s__%s %d tris' % (node, slot, sum(len(f.verts) - 2 for f in bm.faces)))
        print('SPOTS', json.dumps(g.spots), 'PIVOTS', json.dumps(g.origins))
        print('BUILT', key, tris, 'tris', n, 'pieces', 'lo', lo, 'hi', hi, '->', path)
