# ZOMBIES special outfits (3 Dec 2026, zombies-fix stage 4 part C; the owner: "more bosses like ones that spit throw
# bombs charge etc", each with "own model"; the plan: "Looks: Blender pieces welded onto the zombie rig in our kit style,
# like the dressed zombies"). Three of the school's staff, turned:
#   sp  SPITTER  the lunch lady       mob cap, a pear-shaped goitre hanging under the jaw (veins; drool from the mouth
#                                     down over it), bib apron and skirt, rolled sleeves, a ladle of green slop
#   bo  BOMBER   the chem teacher     lab coat (a skirt to mid-thigh, longer at the back), goggles, tie and pens, a
#                                     bandolier with three corked round-bottom flasks of glowing brew, a big long-necked
#                                     flask held by its neck
#   ch  CHARGER  the linebacker       helmet + face-mask cage, a grey jersey (navy collar and hem) under navy gear: chest
#                                     and back plates, domed shoulder caps, deltoid cups and sleeve stripes, forearm
#                                     guards, curved thigh pads. No numbers
# Run (Blender 5.3, headless):
#   blender -b --factory-startup -P tools/roblox/zm_special_models.py -- <out_dir> [--pv <preview_dir>] [--only sp,bo,ch]
# writes <out_dir>/zm_specials.glb (all three sets + three markers) and, with --pv, Cycles previews of every set on a
# stand-in R15 body: front, side and back in the zombie idle (arms reaching forward), a three-quarter walk, arms down
# ("rest", rare in game) and a close-up. The stand-in body is for fit and previews only: it is never exported.
#
# THE BODY: Roblox's default R15 from a HumanoidDescription, measured in Studio 3 Dec (BODY below): the HumanoidRootPart's
# centre is the origin, no part turned, Roblox +Y up, the body facing Roblox -Z, its right Roblox +X. Every shape here is
# written in that ROBLOX BODY FRAME (x right, y up, z BACK; studs). sdf_kit's "weapon frame" is the same frame.
# THE BLENDER FRAME: body (x, y, z) -> Blender (x, -z, y): the body faces Blender +Y, its right is +X, up is +Z.
# rbxglb.turn_for_roblox turns every piece half round Blender's up axis just before export, so in the .glb the front is
# Blender -Y, and the upload lands in Roblox exactly in the body frame: Roblox (x, y, z) = body (x, y, z), no mirror,
# 1 unit = 1 stud. (rbxglb's header has the measured facing.)
# MARKERS (0.2-stud cubes; LoadAsset centres the model, so read the offset and axes off them after the upload):
#   MARK_origin  the HumanoidRootPart's centre      MARK_front  1 stud toward the body's front (Roblox -Z)
#   MARK_up      1 stud up (Roblox +Y)
#
# PIECE NAMES (object and mesh alike): "<AttachPart>__<set>_<piece>__<kind>_<hex>", e.g.
#   "RightHand__sp_ladle__plastic_98a0a8"   "UpperTorso__bo_brew__neon_ff8a3c"   "Head__ch_mask__plastic_aeb2b8"
#   Luau: local part, set, piece, kind, hex = string.match(name, "^(%a+)__(%a+)_(%a+)__(%a+)_(%x%x%x%x%x%x)$")
#   (chunky.flush's "<model><n>__<kind>_<hex>" cannot carry the attach part, so the importers' "^(.-)%d+__" pattern does
#   not apply; set and piece names are letters only.) kinds: plastic = SmoothPlastic; neon = Neon; glass = Glass at
#   about Transparency 0.45 (the flasks; the brew inside shows through). Each piece is welded rigidly to its one part.
# HELD PROPS are set up for the pose the zombies are seen in: Roblox's Zombie package walk and idles reach the arms
# forward, so the hand's back face (+z at rest) points at the ground and its front face (-z) up. The ladle leaves the
# fist 50 degrees below level, its bowl level; the flask's neck runs up through the fist (cork above), the bulb hanging
# below it. Arms down, both lie behind the hand.
# JOINTS: no piece crosses onto a part that moves on its own. Coat and apron split at the waist (the LowerTorso piece
# tucks under the UpperTorso one); sleeves split at the elbow (the forearm piece starts flush inside the upper one) and
# are flat on the torso side (|x| 0.992-0.997, the arm's inner face is at 0.9995); torso pieces stay inside |x| 0.99; the
# coat skirt's sides are at 0.999 above the hanging hand's bottom (the thigh's outer face is at 0.9965, the hand's at
# 1.008). Skirts and legs: the bomber's coat skirt flares just enough for a thigh swung 18 degrees either way, the apron
# hangs near-straight and clears 15 degrees; bigger swings graze the inside of the hem (rigid pieces on a walking rig).
# SHOULDER PADS: nothing of the charger's pads or caps goes into x 0.995..2.065 below y 1.40, the swept volume of an arm in its
# sleeve raised forward. That holds for a shoulder pivot up to y 0.85 (SHOULDER_Y below): the rig's own
# RightShoulderRigAttachment (1, 0.563, 0) on a 1.6-tall UpperTorso, scaled to this 1.698-tall one, puts it at y 0.80.
# If the pivot were at 0.9, a fully raised sleeve's top corner would graze the caps' underside by about 0.05.
# LOOK (owner's rules: chunky-model-style, less-colourful-look, upload content rules): Rivals-style crafted low poly,
# every item one closed skin. Hard pieces are lofts, lathes and sweeps (built round, clean rings, rounded ends) joined by
# exact-boolean unions (fusekit), pre-bevelled where they are applied patches (pockets, lapels); edges sharper than a
# piece's `sharp` angle shade hard, the rest smooth. The goitre is turned rings (matte, the body's skin); the slop an
# sdf_kit smooth union. The slime (drool, slop) wants SmoothPlastic's gloss (or Reflectance ~0.1). Muted colours, colour only
# on each set's accent (spitter green 8fbf3f, bomber orange glow, charger navy 2f3a5e); no text, numbers or
# logos; uniform scale only (the game scales a set 1 / 1.05 / 1.25); about 4k triangles a set.
import bpy, bmesh, sys, os, math
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rbxglb
import sdf_kit as S
import fusekit as F      # (fusekit imports chunky, which reads and makes the output folder after "--")

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0]
def _opt(name, default=None):
    for i, a in enumerate(argv):
        if a == name and i + 1 < len(argv): return argv[i + 1]
    return default
PV = _opt('--pv')
ONLY = (_opt('--only') or 'sp,bo,ch').split(',')
RENDER = PV is not None
os.makedirs(OUT, exist_ok=True)
if PV: os.makedirs(PV, exist_ok=True)

# ------------------------------------------------------------------------------------------------ the measured body
BODY = {  # part: (size, centre), studs, the HumanoidRootPart's centre at the origin (Studio, 3 Dec 2026)
    'Head': ((1.159, 1.182, 1.161), (0, 1.586, 0)),
    'UpperTorso': ((1.943, 1.698, 1.004), (0, 0.2, 0)),
    'LowerTorso': ((1.991, 0.401, 1.004), (0, -0.8, 0)),
}
for side, sx in (('Right', 1), ('Left', -1)):
    BODY[side + 'UpperArm'] = ((1.001, 1.242, 1.002), (1.5 * sx, 0.369, 0))
    BODY[side + 'LowerArm'] = ((1.001, 1.118, 1.002), (1.5 * sx, -0.224, 0))
    BODY[side + 'Hand'] = ((0.984, 0.316, 1.028), (1.5 * sx, -0.85, 0))
    BODY[side + 'UpperLeg'] = ((0.993, 1.363, 0.973), (0.5 * sx, -1.421, 0))
    BODY[side + 'LowerLeg'] = ((0.993, 1.301, 0.973), (0.5 * sx, -2.201, 0))
    BODY[side + 'Foot'] = ((1.009, 0.312, 1.001), (0.5 * sx, -2.85, 0))
HEAD_R = 0.58          # the head is the classic rounded cylinder (radius ~0.58, its rims rounded ~0.25)
SIDE_X = 0.99          # torso pieces stay inside this: the hanging arms' inner faces are at |x| 0.9995 (sleeves start at 0.992)
SKIN, SHIRT, PANTS, SHOES = '68745c', '565048', '2c2e34', '22201e'   # the dressed zombies' muted palette (Zombies.dress)

K = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))   # body frame -> Blender frame
I4 = Matrix.Identity(4)
def KB(v): return (v[0], -v[2], v[1])
def unit(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
def V(*v): return np.asarray(v, float)
def Rx(a): return Matrix.Rotation(a, 4, 'X')
def Ry(a): return Matrix.Rotation(a, 4, 'Y')
def Rz(a): return Matrix.Rotation(a, 4, 'Z')
def Tr(*v): return Matrix.Translation(Vector(v))

# ------------------------------------------------------------------------------------------------ hard solids (body frame)
# Each builder returns a closed bmesh in the BODY frame; solid() turns it into a Blender-frame object for fusekit.
def solid(bm, bevel=0.0, segs=2):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return F._obj(bm, K, bevel, segs)

def box_bm(lo, hi, cuts=0, M=I4):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    if cuts: bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    lo, hi = Vector(lo), Vector(hi)
    bmesh.ops.scale(bm, vec=hi - lo, verts=bm.verts)
    bmesh.ops.translate(bm, vec=(lo + hi) / 2, verts=bm.verts)
    if M is not I4: bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    return bm

def box(lo, hi, bevel=0.0, segs=2, M=I4): return solid(box_bm(lo, hi, M=M), bevel, segs)

def cyl_bm(a, b, r, segs=16, r2=None):
    """a cylinder (or cone) from a to b"""
    a, b = Vector(a), Vector(b); d = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r if r2 is None else r2, depth=d.length)
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    bmesh.ops.transform(bm, matrix=Tr(*((a + b) / 2)) @ q.to_matrix().to_4x4(), verts=bm.verts)
    return bm

def cyl(a, b, r, segs=16, r2=None, bevel=0.0, bsegs=2): return solid(cyl_bm(a, b, r, segs, r2), bevel, bsegs)

def ell_bm(c, rad, u=16, v=10, M=I4):
    """an ellipsoid, its poles on the body's up axis"""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=1.0)
    bmesh.ops.transform(bm, matrix=Rx(-math.pi / 2), verts=bm.verts)
    bmesh.ops.scale(bm, vec=rad, verts=bm.verts)
    if M is not I4: bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    bmesh.ops.translate(bm, vec=c, verts=bm.verts)
    return bm

def prism_bm(poly, z0, z1):
    """an outline in the x-y plane pushed along z from z0 to z1"""
    bm = bmesh.new()
    a = [bm.verts.new((x, y, z0)) for (x, y) in poly]; b = [bm.verts.new((x, y, z1)) for (x, y) in poly]
    bm.faces.new(a); bm.faces.new(b[::-1])
    n = len(poly)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    return bm

def _frame(up):
    up = unit(up)
    a = unit(np.cross(up, (1, 0, 0) if abs(up[0]) < 0.9 else (0, 0, 1))); b = np.cross(up, a)
    return up, a, b

def lathe_bm(prof, c, up=(0, 1, 0), segs=16, bm=None, radial=None):
    """a turned solid: prof [(r, h)] from one pole to the other (r 0 at both ends) round the axis `up` through c.
       radial(i, j, r, h) -> a factor on r, or (factor, lift along the axis) (pleats, ruffles); j the segment index"""
    bm = bm or bmesh.new()
    c = np.asarray(c, float); up, a, b = _frame(up)
    rings = []
    for i, (r, h) in enumerate(prof):
        if r < 1e-6:
            rings.append([bm.verts.new(tuple(c + up * h))])
        else:
            ring = []
            for j in range(segs):
                t = 2 * math.pi * j / segs
                f = radial(i, j, r, h) if radial else 1.0
                f, dh = f if isinstance(f, tuple) else (f, 0.0)
                ring.append(bm.verts.new(tuple(c + up * (h + dh) + r * f * (math.cos(t) * a + math.sin(t) * b))))
            rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(segs):
            k = (j + 1) % segs
            if len(r0) == 1 and len(r1) == 1: continue
            if len(r0) == 1: bm.faces.new((r0[0], r1[k], r1[j]))
            elif len(r1) == 1: bm.faces.new((r0[j], r0[k], r1[0]))
            else: bm.faces.new((r0[j], r0[k], r1[k], r1[j]))
    if len(rings[0]) > 1: bm.faces.new(rings[0][::-1])
    if len(rings[-1]) > 1: bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm

def ring_bm(prof, c, up=(0, 1, 0), segs=24, wave=None):
    """a closed section [(r, h)] (a loop, not touching the axis) turned round `up` through c: collars, bands, loops.
       wave(j, r, h) -> (factor on r, lift along the axis) per segment j: a ruffle"""
    bm = bmesh.new()
    c = np.asarray(c, float); up, a, b = _frame(up)
    rings = []
    for (r, h) in prof:
        ring = []
        for j in range(segs):
            f, dh = wave(j, r, h) if wave else (1.0, 0.0)
            t = 2 * math.pi * j / segs
            ring.append(bm.verts.new(tuple(c + up * (h + dh) + r * f * (math.cos(t) * a + math.sin(t) * b))))
        rings.append(ring)
    n = len(rings)
    for i in range(n):
        r0, r1 = rings[i], rings[(i + 1) % n]
        for j in range(segs):
            k = (j + 1) % segs
            bm.faces.new((r0[j], r0[k], r1[k], r1[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm

def sweep_bm(pts, prof, nrms, closed=False, scale=None, profs=None):
    """a section prof [(u, v)] (a loop) swept along pts; at point i the section's v axis points along nrms[i]
       (squared up against the path), u along tangent x normal. scale[i] grows the section at point i"""
    pts = [np.asarray(p, float) for p in pts]; n = len(pts)
    bm = bmesh.new(); rings = []
    for i in range(n):
        if closed: t = pts[(i + 1) % n] - pts[i - 1]
        else: t = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]
        t = unit(t); nv = np.asarray(nrms[i], float); nv = unit(nv - nv.dot(t) * t); u = np.cross(t, nv)
        s = scale[i] if scale else 1.0
        rings.append([bm.verts.new(tuple(pts[i] + s * (pu * u + pv * nv))) for (pu, pv) in (profs[i] if profs else prof)])
    m = len(rings[0])
    for i in range(n if closed else n - 1):
        r0, r1 = rings[i], rings[(i + 1) % n]
        for j in range(m):
            k = (j + 1) % m
            bm.faces.new((r0[j], r0[k], r1[k], r1[j]))
    if not closed:
        bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm

def rect(w, t, cham=0.0):
    """a strap's section, w wide (u) and t thick (v), its corners chamfered"""
    hw, ht = w / 2, t / 2
    if cham <= 0: return [(-hw, -ht), (hw, -ht), (hw, ht), (-hw, ht)]
    c = min(cham, hw * 0.45, ht * 0.45)
    return [(-hw + c, -ht), (hw - c, -ht), (hw, -ht + c), (hw, ht - c), (hw - c, ht), (-hw + c, ht), (-hw, ht - c), (-hw, -ht + c)]

def circle(r, n=8): return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]

def path_round(pts, r, steps=2, nrms=None):
    """a polyline with its inner corners rounded (each corner replaced by a short arc of `steps` + 1 points);
       with nrms (one per point), returns (points, normals)"""
    pts = [np.asarray(p, float) for p in pts]; out = [pts[0]]; on = [nrms[0]] if nrms else None
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]
        da, dc = unit(a - b), unit(c - b)
        la, lc = np.linalg.norm(a - b), np.linalg.norm(c - b)
        rr = min(r, la * 0.45, lc * 0.45)
        p0, p2 = b + da * rr, b + dc * rr
        for k in range(steps + 1):
            t = k / steps
            out.append((1 - t) ** 2 * p0 + 2 * (1 - t) * t * b + t * t * p2)
            if nrms: on.append(nrms[i])
    out.append(pts[-1])
    if nrms:
        on.append(nrms[-1])
        return out, on
    return out

def deform(bm, fn):
    """move every vertex: fn(np (3,)) -> new position (body frame)"""
    for v in bm.verts: v.co = Vector(fn(np.asarray(v.co[:], float)))
    return bm

def fused(solids, cuts=(), bevel=0.02, segs=2, angle=50, shallow=(), cut_bevel=0.006):
    """the solids as ONE closed skin (exact-boolean union, the cuts taken out, then one bevel over the whole, so joins
       get fillets). The bevel takes only edges sharper than `angle`: boxes and boolean seams, not the facets of the
       lathes, sweeps and spheres (they are built round). Shallow cuts (grooves, slits) go in after the big bevel with
       their own small one. bevel 0: crisp welds (tube cages, cups)"""
    bm = F.fuse('plastic', '000000', list(solids), cuts=list(cuts), bevel=bevel, segs=segs, angle=angle, emit=False)
    if shallow:
        bm = F.fuse('plastic', '000000', [F.bm_solid(bm)], cuts=list(shallow), bevel=cut_bevel, segs=1, angle=60, emit=False)
    return bm

def prism_x_bm(poly, x0, x1):
    """an outline in the y-z plane [(y, z)] pushed along x from x0 to x1 (coat tails, side profiles)"""
    bm = prism_bm(poly, x0, x1)
    for v in bm.verts: v.co = Vector((v.co.z, v.co.x, v.co.y))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm

def to_blender(bm):
    bmesh.ops.transform(bm, matrix=K, verts=bm.verts)
    return bm

def smooth_bm(bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for fc in bm.faces: fc.smooth = True
    return bm

# ------------------------------------------------------------------------------------------------ organic fields (sdf_kit)
def L(v): return np.sqrt((v * v).sum(-1))
def ell(c, rad, rot=None): return S.ellipsoid(c, rad, rot)
def sph(c, r):
    c = np.asarray(c, float)
    return lambda p: L(p - c) - r
def rboxf(c, hs, r=0.0):
    c = np.asarray(c, float); hs = np.asarray(hs, float)
    def f(p):
        q = np.abs(p - c) - (hs - r)
        return L(np.maximum(q, 0.0)) + np.minimum(q.max(-1), 0.0) - r
    return f
def U(*fs, k=0.0): return S.union(*fs, k=k)
def I(a, b, k=0.0): return S.intersect(a, b, k)
def C(a, b, k=0.0): return S.carve(a, b, k)

# ------------------------------------------------------------------------------------------------ the pieces
PIECES = []    # dicts: set, part, piece, kind, hex, bm (Blender frame)

def piece(st, part, name, kind, hexc, bm, wn=True, sharp=None):
    """sharp: edges sharper than this many degrees shade hard (split normals), the rest smooth"""
    PIECES.append(dict(set=st, part=part, piece=name, kind=kind, hex=hexc, bm=bm, wn=wn, sharp=sharp))

def deform_bl(bm, fn):
    """deform a Blender-frame bmesh with a body-frame function"""
    for v in bm.verts:
        q = fn(V(v.co.x, v.co.z, -v.co.y))
        v.co = Vector((q[0], -q[2], q[1]))
    return bm

def loft_rr_bm(levels, xin, sx, corner=3):
    """a sleeve or guard lofted round an arm: rounded-rectangle sections along y, the side facing the torso flat at
       |x| = xin. levels [(y, w, hz, r)]: w how far out from xin, hz the half depth, r the corner radius; sx the side"""
    bm = bmesh.new(); rings = []
    for (y, w, hz, r) in levels:
        pts = []
        for (cu, cz, a0) in ((w - r, -hz + r, -0.5), (w - r, hz - r, 0.0), (r, hz - r, 0.5), (r, -hz + r, 1.0)):
            for k in range(corner):
                a = math.pi * (a0 + 0.5 * k / (corner - 1))
                pts.append((cu + r * math.cos(a), cz + r * math.sin(a)))
        rings.append([bm.verts.new((sx * (xin + u), y, z)) for (u, z) in pts])
    m = len(rings[0])
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(m):
            k = (j + 1) % m
            bm.faces.new((r0[j], r0[k], r1[k], r1[j]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm

def loft_box_bm(levels, sx=1, corner=3, xsplit=0):
    """a shape lofted along y through rounded-rectangle sections: levels [(y, x0, x1, z0, z1, r)], written for the
       body's right side (sx -1 mirrors it); both ends closed. Garments round a body part, pads, guards"""
    bm = bmesh.new(); rings = []
    for (y, x0, x1, z0, z1, r) in levels:
        pts = []
        for ci, (cx, cz, a0) in enumerate(((x1 - r, z0 + r, -0.5), (x1 - r, z1 - r, 0.0), (x0 + r, z1 - r, 0.5), (x0 + r, z0 + r, 1.0))):
            for k in range(corner):
                ang = math.pi * (a0 + 0.5 * k / (corner - 1))
                pts.append((cx + r * math.cos(ang), cz + r * math.sin(ang)))
            if xsplit and ci == 1:      # along the back face, right to left
                pts += [(x1 - r - (x1 - x0 - 2 * r) * (k + 1) / (xsplit + 1), z1) for k in range(xsplit)]
            if xsplit and ci == 3:      # along the front face, left to right
                pts += [(x0 + r + (x1 - x0 - 2 * r) * (k + 1) / (xsplit + 1), z0) for k in range(xsplit)]
        rings.append([bm.verts.new((sx * x, y, z)) for (x, z) in pts])
    m = len(rings[0])
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(m):
            k = (j + 1) % m
            bm.faces.new((r0[j], r0[k], r1[k], r1[j]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm

def mirror_x_bm(bm):
    """a copy mirrored across x = 0 (body frame)"""
    b = bm.copy()
    bmesh.ops.scale(b, vec=(-1, 1, 1), verts=b.verts)
    bmesh.ops.reverse_faces(b, faces=b.faces[:])
    return b

def round_ends(levels, b0=0.0, b1=0.0, segs=2, keep_x0=False):
    """loft_box_bm levels with quarter-round bevels added past the first level (radius b0) and the last (b1): ends that
       read as clean rounded rims, the end face small and flat. keep_x0: the flat side facing the torso stays put"""
    def ring(L, a, i):
        y, x0, x1, z0, z1, r = L
        return (y + a, x0 if keep_x0 else x0 + i, x1 - i, z0 + i, z1 - i, max(0.008, r - i))
    def bev(L, N, b, order):
        sg = 1.0 if L[0] > N[0] else -1.0
        return [ring(L, sg * b * math.sin(math.pi / 2 * k / segs), b * (1 - math.cos(math.pi / 2 * k / segs))) for k in order]
    out = list(levels)
    if b0 > 0: out = bev(levels[0], levels[1], b0, range(segs, 0, -1)) + out
    if b1 > 0: out = out + bev(levels[-1], levels[-2], b1, range(1, segs + 1))
    return out

def loft_rings_bm(rings):
    """rings of 3D points (body frame; the same count each, ordered alike) joined in order, both ends capped; a
       one-point ring is a pole. An open arc as a ring closes along its chord (a flat underside)"""
    bm = bmesh.new()
    vr = [[bm.verts.new(tuple(p)) for p in r] for r in rings]
    m = max(len(r) for r in vr)
    for r0, r1 in zip(vr, vr[1:]):
        for j in range(m):
            k = (j + 1) % m
            if len(r0) == 1: bm.faces.new((r0[0], r1[k], r1[j]))
            elif len(r1) == 1: bm.faces.new((r0[j], r0[k], r1[0]))
            else: bm.faces.new((r0[j], r0[k], r1[k], r1[j]))
    if len(vr[0]) > 1: bm.faces.new(vr[0][::-1])
    if len(vr[-1]) > 1: bm.faces.new(vr[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm

def smin(a, b, k):
    h = max(k - abs(a - b), 0.0) / k
    return min(a, b) - h * h * k * 0.25

def smooth01(t):
    t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)

def c_outline(cl, t_in, t_out):
    """a closed 2D outline round an open centre-line cl [(a, b)]: t_out to the right of its run, t_in to the left,
       each end a half-round (one mid point). Curved pads"""
    cl = [np.asarray(p, float) for p in cl]; n = len(cl)
    R = []
    for i in range(n):
        t = unit(cl[min(i + 1, n - 1)] - cl[max(i - 1, 0)]); R.append(np.array([t[1], -t[0]]))
    out = [cl[i] + t_out * R[i] for i in range(n)]
    out.append(cl[-1] + (t_out - t_in) / 2 * R[-1] + (t_out + t_in) / 2 * unit(cl[-1] - cl[-2]))
    out += [cl[i] - t_in * R[i] for i in range(n - 1, -1, -1)]
    out.append(cl[0] + (t_out - t_in) / 2 * R[0] - (t_out + t_in) / 2 * unit(cl[1] - cl[0]))
    return out

ARM = (0.9995, 2.0005, 0.501, 0.12)    # an arm: x from its torso side out, half depth, corner radius (the stand-in's)

def arm_ring(y, o, sx, o_in=0.0075, k_out=3, k_in=4):
    """a ring round an arm at height y: the arm's rounded rectangle offset by o on its outer, front and back faces and
       by o_in on the face toward the torso. The corners stay centred on the arm's own, so no corner cuts into the arm
       (a chamfer did: the skin showed through); k points a corner"""
    X0, X1, Zh, rc = ARM
    pts = []
    for (cx, cz, ax, az, a0, k) in ((X1 - rc, -Zh + rc, rc + o, rc + o, -0.5, k_out), (X1 - rc, Zh - rc, rc + o, rc + o, 0.0, k_out),
                                   (X0 + rc, Zh - rc, rc + o_in, rc + o, 0.5, k_in), (X0 + rc, -Zh + rc, rc + o_in, rc + o, 1.0, k_in)):
        for i in range(k):
            a = math.pi * (a0 + 0.5 * i / (k - 1))
            pts.append(V(sx * (cx + ax * math.cos(a)), y, cz + az * math.sin(a)))
    return pts

def catmull(pts, n):
    """n points along a Catmull-Rom curve through pts (both ends included): smooth bars and veins, no kinks"""
    P = [np.asarray(p, float) for p in pts]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    segs = len(pts) - 1; out = []
    for k in range(n):
        u = k / (n - 1) * segs; i = min(int(u), segs - 1); t = u - i
        p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
        out.append(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return out

# ================================================================================================ held props
# The walk and idle reach the arms forward, so the pose a zombie is seen in has the hand's BACK face (+z at rest)
# pointing at the ground and its FRONT face (-z at rest) pointing up. Props that hang from a fist leave it through the
# back face; what shows above the fist comes out of the front face. (Arms down, they stick out behind the hand.)
GRIP = V(1.5, -0.86, 0.0)            # the right hand's middle

def on_ell(c, R, d):
    """the point on an ellipsoid (centre c, radii R) in direction d"""
    d = unit(d); return np.asarray(c, float) + np.asarray(R, float) * d

def tilt_up(a):
    """an up axis leaning `a` radians toward +x"""
    return (math.sin(a), math.cos(a), 0.0)

def frame_m(origin, u, v):
    """a 4x4 whose x axis is u, y axis is v (both body frame), z = u x v, at origin"""
    u = unit(u); v = unit(v - np.dot(v, u) * u); w = np.cross(u, v)
    M = Matrix.Identity(4)
    for i in range(3):
        M[i][0], M[i][1], M[i][2], M[i][3] = u[i], v[i], w[i], origin[i]
    return M


# ================================================================================================ SPITTER (lunch lady)
SP_ACC = '8fbf3f'          # the accent: the slop and the drool
SP_CAP, SP_APRON, SP_STEEL = 'd6d2c6', 'b9b5a6', '98a0a8'
SP_SKIN = SKIN             # the goitre: the dressed zombies' base skin (repainted to the body's own skin at runtime)
SP_VEIN, SP_CUFF = '5e4652', '6e675d'   # the goitre's veins (dark purple-red); the rolled-up sleeves (the shirt's inside)
HOLD = unit((0, -0.87, 0.5))   # a held prop's handle: along the fingers, leaning 30 degrees toward the hand's back:
                               # forward and 30 degrees down in the arms-forward idle, down and back arms-down
HOLD_L = unit((0, -0.64, 0.77))   # the ladle's handle: 50 degrees below level in the idle (a real grip, not a spear)

def spitter():
    st = 'sp'
    # --- Head: a mob cap: a turned crown gathered by five soft pucker creases, a bun pushing its back out, an elastic
    #     cord bead where it meets a thick brim frill that droops 14 degrees and ruffles in ten soft waves; sits
    #     low on the head, tipped back 5 degrees. Two turned solids in one union
    tilt = Tr(0, 1.70, 0) @ Rx(math.radians(5)) @ Tr(0, -1.70, 0)
    crown = [(0.0, 1.66), (0.60, 1.66), (0.672, 1.708), (0.688, 1.73), (0.672, 1.752), (0.69, 1.79), (0.705, 1.875),
             (0.688, 1.975), (0.62, 2.075), (0.48, 2.165), (0.25, 2.215), (0.0, 2.225)]    # (2-4: the elastic cord; the
    #                                                  dome as low and slim as the head's top, 2.177, allows)
    def pucker(i, j, r, h):
        if 5 <= i <= 10:
            c = max(0.0, math.cos(5 * 2 * math.pi * j / 15)) ** 4
            return 1.0 - 0.05 * c * math.sin(math.pi * min(1.0, max(0.0, (h - 1.78) / 0.42)))
        return 1.0
    cb = lathe_bm(crown, (0, 0, 0.02), segs=15, radial=pucker)
    def bun(p):
        d = p - V(0, 1.95, 0.02); ln = np.linalg.norm(d)
        w = max(0.0, (d / ln).dot(unit((0, 0.3, 1.0))) - 0.55) / 0.45
        return p + (d / ln) * 0.13 * w * w
    deform(cb, bun)
    frill = [(0.58, 1.722), (0.84, 1.655), (0.872, 1.627), (0.83, 1.615), (0.58, 1.682)]
    def ruffle(j, r, h):
        w = max(0.0, (r - 0.62) / 0.25); c = math.cos(10 * 2 * math.pi * j / 30)
        return (1.0 + 0.012 * c * w, 0.04 * c * w)
    fb = ring_bm(frill, (0, 0, 0.02), segs=30, wave=ruffle)
    for b_ in (cb, fb): bmesh.ops.transform(b_, matrix=tilt, verts=b_.verts)
    piece(st, 'Head', 'cap', 'plastic', SP_CAP, fused([solid(cb), solid(fb)], bevel=0.0))

    # --- UpperTorso: the goitre (the spit's source): ONE matte, sagging, pear-shaped sack of the body's own skin
    #     (sp_skin, repainted to the body at runtime) hanging from under the jaw, centred: a narrow top tucked under the
    #     chin (in front of z -0.61 above y 0.95: a nod past about 20 degrees would touch it), swelling to a heavy
    #     bottom resting on the bib, fuller and sagging on its right. Turned rings, no seam
    GL = [(1.08, 0.0, -0.735, 0.0, 0.0), (1.065, 0.0, -0.735, 0.12, 0.10), (1.00, 0.0, -0.75, 0.20, 0.145),
          (0.90, 0.01, -0.78, 0.26, 0.19), (0.78, 0.02, -0.82, 0.34, 0.25), (0.64, 0.035, -0.85, 0.42, 0.32),
          (0.50, 0.05, -0.87, 0.47, 0.36), (0.37, 0.055, -0.875, 0.45, 0.34), (0.27, 0.05, -0.865, 0.35, 0.26),
          (0.21, 0.045, -0.85, 0.20, 0.15), (0.185, 0.04, -0.84, 0.0, 0.0)]      # (y, centre x, centre z, half width, half depth)
    gy = [g[0] for g in GL][::-1]
    def sack_pt(y, th, lift=0.0):
        """the sack's surface at height y, th radians round it (0 the front, +90 degrees the body's right)"""
        cx, cz, rx, rz = [float(np.interp(y, gy, [g[i] for g in GL][::-1])) for i in (1, 2, 3, 4)]
        s_, c_ = math.sin(th), math.cos(th)
        lop = 1.0 + 0.09 * s_ * smooth01((0.85 - y) / 0.35)
        sag = -0.035 * max(0.0, s_) * smooth01((0.80 - y) / 0.4)
        return V(cx + (rx * lop + lift) * s_, y + sag, cz - (rz * (1.0 + 0.05 * c_) + lift) * c_)
    rings = [[sack_pt(GL[0][0], 0.0)]] + [[sack_pt(g[0], 2 * math.pi * j / 16) for j in range(16)] for g in GL[1:-1]] + \
            [[sack_pt(GL[-1][0], 0.0)]]
    piece(st, 'UpperTorso', 'skin', 'plastic', SP_SKIN, smooth_bm(to_blender(loft_rings_bm(rings))), wn=False)
    # two dark purple-red veins and a branch over its front, low and flat, half sunk into the skin
    def vein(keys, rads):
        pts = catmull([sack_pt(y, math.radians(a), 0.004) for y, a in keys], len(rads))
        nr = [unit(sack_pt(y, math.radians(a), 0.05) - sack_pt(y, math.radians(a))) for y, a in keys]
        nr = [nr[min(len(nr) - 1, int(i * (len(nr) - 1) / (len(pts) - 1) + 0.5))] for i in range(len(pts))]
        return solid(sweep_bm(pts, [(math.cos(a), 0.45 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 6)[:-1]], nr, scale=rads))
    veins = [vein([(0.95, 25), (0.82, 38), (0.68, 30), (0.54, 44), (0.40, 36)], [0.008, 0.019, 0.024, 0.024, 0.022, 0.016, 0.008]),
             vein([(0.93, -22), (0.80, -36), (0.66, -28), (0.52, -42)], [0.008, 0.019, 0.023, 0.020, 0.014, 0.007]),
             vein([(0.80, -36), (0.70, -18), (0.58, -10)], [0.007, 0.015, 0.016, 0.011, 0.006])]
    piece(st, 'UpperTorso', 'veins', 'plastic', SP_VEIN, fused(veins, bevel=0.0), wn=False)
    # --- the drool (the bright lime): from the mouth line down the chin, dripping off it (Head); and on down over the
    #     sack's front, one strand dripping off its bottom (UpperTorso)
    hd = [solid(sweep_bm([V(0.10, 1.37, -0.586), V(0.104, 1.29, -0.594), V(0.11, 1.21, -0.604), V(0.112, 1.15, -0.625)],
                         circle(1.0, 6), [(0, 0, -1)] * 4, scale=[0.024, 0.03, 0.034, 0.032])),
          solid(ell_bm((0.112, 1.112, -0.632), (0.044, 0.052, 0.044), u=6, v=4)),
          solid(sweep_bm([V(-0.07, 1.36, -0.586), V(-0.072, 1.29, -0.592), V(-0.073, 1.245, -0.597)],
                         circle(1.0, 6), [(0, 0, -1)] * 3, scale=[0.02, 0.025, 0.025])),
          solid(ell_bm((-0.073, 1.218, -0.60), (0.032, 0.038, 0.032), u=6, v=4))]
    piece(st, 'Head', 'drool', 'plastic', SP_ACC, fused(hd, bevel=0.0), wn=False)
    s1 = [sack_pt(y, math.radians(a), 0.022) for y, a in ((1.03, 28), (0.92, 18), (0.78, 13), (0.62, 11), (0.46, 10), (0.34, 10))]
    s1.append(s1[-1] + V(0.0, -0.13, 0.02))
    s2 = [sack_pt(y, math.radians(a), 0.018) for y, a in ((1.00, -20), (0.90, -15), (0.78, -11), (0.67, -9))]
    dr = [solid(sweep_bm(s1, circle(1.0, 6), [(0, 0, -1)] * len(s1), scale=[0.026, 0.032, 0.038, 0.042, 0.042, 0.038, 0.032])),
          solid(ell_bm(tuple(s1[-1] + V(0, -0.04, 0.0)), (0.054, 0.064, 0.054), u=6, v=4)),
          solid(sweep_bm(s2, circle(1.0, 6), [(0, 0, -1)] * len(s2), scale=[0.022, 0.028, 0.03, 0.026])),
          solid(ell_bm(tuple(s2[-1] + V(0, -0.03, -0.006)), (0.038, 0.046, 0.038), u=6, v=4))]
    piece(st, 'UpperTorso', 'drool', 'plastic', SP_ACC, fused(dr, bevel=0.0), wn=False)

    # --- UpperTorso: the bib apron: a bib that narrows to the top and bows 0.08 over the chest, a rolled top hem, a
    #     patch pocket with a rolled lip, a gathered seam where the bib meets a thin tie band hugging the waist,
    #     straps hugging the shoulders and crossing on the back, a bow at the back
    bib = loft_box_bm([(-0.50, -0.50, 0.50, -0.590, -0.478, 0.04), (0.30, -0.43, 0.43, -0.590, -0.478, 0.04),
                       (0.515, -0.40, 0.40, -0.592, -0.478, 0.04), (0.54, -0.40, 0.40, -0.612, -0.478, 0.045),
                       (0.582, -0.39, 0.39, -0.608, -0.478, 0.045), (0.60, -0.375, 0.375, -0.585, -0.478, 0.03)], xsplit=3)
    deform(bib, lambda p: V(p[0], p[1], p[2] - (0.08 * max(0.0, 1 - (p[0] / 0.5) ** 2) * min(1.0, max(0.0, (p[1] + 0.02) / 0.45)) if p[2] < -0.53 else 0.0)))
    # (the bow starts above the pocket, so the pocket sits on a flat face: a pocket on the bowed part left 3 bad edges)
    parts = [solid(bib),
             solid(prism_bm([(-0.32, -0.33), (0.32, -0.33), (0.28, -0.05), (-0.28, -0.05)], -0.634, -0.578), bevel=0.02, segs=1),   # patch pocket
             cyl((-0.305, -0.055, -0.628), (0.305, -0.055, -0.628), 0.022, segs=6),          # its rolled lip
             cyl((-0.48, -0.475, -0.60), (0.48, -0.475, -0.60), 0.03, segs=6)]               # gathered seam over the band
    sp_path = [(0.36, 0.50, -0.521), (0.52, 0.96, -0.521), (0.57, 1.035, -0.49), (0.62, 1.071, -0.40),
               (0.62, 1.071, 0.40), (0.57, 1.035, 0.49), (0.52, 0.96, 0.521), (-0.46, -0.50, 0.521)]
    sp_n = [(0, 0, -1), (0, 0, -1), (0, 0.7, -0.7), (0, 1, 0), (0, 1, 0), (0, 0.7, 0.7), (0, 0, 1), (0, 0, 1)]
    sb = sweep_bm(sp_path, rect(0.15, 0.05, 0.014), sp_n)
    sbm = mirror_x_bm(sb)
    parts += [solid(sb), solid(sbm)]
    parts.append(solid(loft_box_bm([(-0.558, -0.978, 0.978, -0.540, 0.540, 0.03), (-0.546, -0.983, 0.983, -0.555, 0.555, 0.035),
                                    (-0.465, -0.983, 0.983, -0.555, 0.555, 0.035), (-0.453, -0.978, 0.978, -0.540, 0.540, 0.03)])))   # tie band
    parts.append(box((-0.075, -0.565, 0.515), (0.075, -0.445, 0.635), bevel=0.03, segs=1))   # the bow's knot
    for sx in (1, -1):
        lb = ell_bm((0, 0, 0), (0.22, 0.11, 0.06), u=7, v=4, M=Rz(0.30 * sx))
        bmesh.ops.translate(lb, vec=(0.21 * sx, -0.46, 0.585), verts=lb.verts)
        parts.append(solid(lb))
        parts.append(box((-0.05, -0.40, -0.018), (0.05, 0.0, 0.018), M=Tr(0.05 * sx, -0.53, 0.575) @ Rz(0.22 * sx), bevel=0.012, segs=1))
    piece(st, 'UpperTorso', 'apron', 'plastic', SP_APRON, fused(parts, bevel=0.0))

    # --- LowerTorso: the apron's skirt, a front panel gathered under the tie band: 0.035 thick, falling in a soft
    #     curve over the belly and hanging near-straight over the thighs (A-line, 1.52 wide at the band, 1.80 at the
    #     hem), bowed out across its middle, three soft folds pinched at the band and opening toward a level, rolled
    #     hem; its sides wrap a little round the hips. Inner face at z -0.585 at the hem: a thigh swung 15 degrees stays behind it (22 grazes it)
    Y0, Y1 = -0.49, -1.205
    def zin(t): return -0.505 - 0.08 * (1 - (1 - t) ** 2)
    lev = []
    for y, th in ((-0.49, 0.02), (-0.62, 0.03), (-0.88, 0.035), (-1.135, 0.035), (-1.155, 0.062), (-1.205, 0.062)):
        t = (Y0 - y) / (Y0 - Y1); X = 0.76 + 0.14 * t
        lev.append((y, -X, X, zin(t) - th, zin(t), 0.01))
    sk = loft_box_bm(round_ends(lev, 0.0, 0.02, segs=1), corner=2, xsplit=11)
    def drape(p):       # folds drifting a little with the fall; the panel bowed out across its middle
        t = min(1.0, max(0.0, (Y0 - p[1]) / (Y0 - Y1)))
        fold = (0.014 + 0.042 * t) * (0.5 + 0.5 * math.cos(2 * math.pi * (p[0] + 0.06 * t) / 0.55))
        bow = 0.045 * max(0.0, 1 - (p[0] / 0.92) ** 2) * (0.3 + 0.7 * t)
        return V(p[0], p[1], p[2] - fold - bow + 0.02 * (p[0] / 0.9) ** 2 * t)
    deform(sk, drape)
    piece(st, 'LowerTorso', 'apron', 'plastic', SP_APRON, smooth_bm(to_blender(sk)))

    # --- RightUpperArm / LeftUpperArm: the shirt sleeves rolled up: a soft roll flush with the sleeve at its edges,
    #     swelling 0.035 between (a lighter shade of the shirt, its inside showing)
    for side, sx in (('Right', 1), ('Left', -1)):
        cf = loft_box_bm([(-0.272, 0.992, 2.0125, -0.5135, 0.5135, 0.132), (-0.25, 0.992, 2.033, -0.534, 0.534, 0.15),
                          (-0.215, 0.992, 2.037, -0.538, 0.538, 0.155), (-0.18, 0.992, 2.033, -0.534, 0.534, 0.15),
                          (-0.155, 0.992, 2.0125, -0.5135, 0.5135, 0.132)], sx, corner=3)
        piece(st, side + 'UpperArm', 'cuff', 'plastic', SP_CUFF, smooth_bm(to_blender(cf)))

    # --- RightHand: a ladle gripped at the END of its handle (a smooth flattened hook curls out of the fist), the handle
    #     leaving the fist along HOLD_L, 50 degrees below level in the idle (arms down, back and down), 0.8 long; the
    #     bowl hangs at its end with its opening up and level in the idle (arms down it faces forward)
    G = GRIP; d = HOLD_L
    nh = unit(V(0, 0, -1) - np.dot(V(0, 0, -1), d) * d)      # the hook's curl (up in the idle)
    n, ub = V(0, 0, -1), V(0, -1, 0)                         # the bowl's opening (up in the idle) and its reach (forward)
    Rb = 0.33
    E = G + 0.80 * d; B = E + (Rb - 0.02) * ub - 0.03 * n
    hk = [G - 0.31 * d + 0.16 * nh, G - 0.355 * d + 0.10 * nh, G - 0.33 * d + 0.03 * nh, G - 0.24 * d, G + 0.18 * d, G + 0.50 * d, E + 0.03 * d]
    ovl = [(math.cos(2 * math.pi * k / 8), 0.72 * math.sin(2 * math.pi * k / 8)) for k in range(8)]
    hb = sweep_bm(hk, ovl, [(1, 0, 0)] * len(hk), scale=[0.036, 0.04, 0.046, 0.058, 0.066, 0.06, 0.054])
    tip = ell_bm(tuple(hk[0]), (0.036, 0.036, 0.036), u=8, v=5)
    ro = Rb; ri = Rb - 0.036
    bowl = [(0.0, -ro)] + [(ro * math.cos(t), ro * math.sin(t)) for t in (-1.1, -0.6, -0.2)] + \
           [(ro + 0.008, 0.008), (ro + 0.006, 0.026), (ro - 0.014, 0.038), (ri + 0.002, 0.022), (ri, 0.0)] + \
           [(ri * math.cos(t), ri * math.sin(t)) for t in (-0.4, -0.9)] + [(0.0, -ri)]
    bb = lathe_bm(bowl, B, up=n, segs=10)
    piece(st, 'RightHand', 'ladle', 'plastic', SP_STEEL, fused([solid(hb), solid(tip), solid(bb)], bevel=0.012, segs=1))

    # --- RightHand: the slop heaped above the rim, a two-lobe drip down the far side of the bowl
    xv = V(1, 0, 0); far = ub
    fill = I(sph(B, ri + 0.004), lambda p: (p - B) @ n - 0.05, k=0.03)
    w2 = np.cross(n, xv)
    lumps = U(sph(B + 0.07 * n + 0.10 * xv, 0.11), sph(B + 0.08 * n - 0.09 * xv + 0.05 * w2, 0.10),
              sph(B + 0.06 * n - 0.10 * w2 - 0.02 * xv, 0.09), sph(B + 0.10 * n + 0.02 * w2, 0.085), k=0.06)
    d1 = [B + (Rb + 0.006) * (math.cos(t) * far - math.sin(t) * n) + 0.06 * xv for t in (0.0, 0.35, 0.7, 1.0)]
    d2 = [B + (Rb + 0.006) * (math.cos(t) * far - math.sin(t) * n) - 0.10 * xv for t in (0.0, 0.25, 0.45)]
    drip = U(S.tube(d1, [0.055, 0.047, 0.04, 0.034], k=0.02), sph(d1[-1] + 0.04 * (-n), 0.046),
             S.tube(d2, [0.048, 0.04, 0.034], k=0.02), sph(d2[-1] + 0.03 * (-n), 0.038), k=0.04)
    slop = U(U(fill, lumps, k=0.06), drip, k=0.05)
    piece(st, 'RightHand', 'slop', 'plastic', SP_ACC, S.mesh(slop, B - 0.5, B + 0.5, h=0.011, tris=230, name='slop', relax_steps=3))


# ================================================================================================ BOMBER (chem teacher)
BO_COAT, BO_FRAME, BO_LENS, BO_STRAP = 'e6e4dc', '464b52', 'a3b9bd', '6a5646'
BO_GLASS, BO_BREW, BO_TIE, BO_CORK, BO_BUCKLE = 'b8c8d2', 'ff6e1a', '4d5360', 'a8865c', '8a8f96'
BO_HOT = 'e8702a'          # the hand flask's brew: a step hotter than the bandolier's, glowing a step less than before

def flask_prof(R, rn, neck_top, mouth=True, n=6):
    """a round-bottom flask (bulb centre at h 0): the bulb, a fillet into the neck, a rolled lip, the mouth"""
    a1 = math.acos(min(0.95, 1.45 * rn / R))
    pts = [(R * math.cos(t), R * math.sin(t)) for t in (-math.pi / 2 + (a1 + math.pi / 2) * i / n for i in range(n + 1))]
    pts[0] = (0.0, -R)
    y1 = R * math.sin(a1)
    lip = 0.4 * rn
    pts += [(rn * 1.15, y1 + 0.5 * rn), (rn, neck_top - 2.2 * lip), (rn + lip, neck_top - 1.4 * lip), (rn + 0.5 * lip, neck_top)]
    if mouth: pts += [(rn - 0.6 * lip, neck_top), (rn - 0.6 * lip, neck_top - 1.5 * lip), (0.0, neck_top - 1.5 * lip)]
    else: pts += [(0.0, neck_top)]
    return pts

def liquid_prof(R, level, n=5):
    """the brew inside a bulb of radius R: a ball cut flat at `level` (above the bulb's centre)"""
    a1 = math.asin(max(-0.95, min(0.95, level / R)))
    return [(0.0, -R)] + [(R * math.cos(t), R * math.sin(t)) for t in
                          (-math.pi / 2 + (a1 + math.pi / 2) * i / n for i in range(1, n + 1))] + [(0.0, level)]

def cork_prof(rb, rt, h0, h1):
    return [(0.0, h0), (rb, h0), (rt, h1 - 0.012), (rt - 0.012, h1), (0.0, h1)]

def strap_sec(W, T):
    """a strap's section W wide and T thick, its outer edges chamfered"""
    c = min(0.02, 0.45 * T)
    return [(-W / 2, -T / 2), (W / 2, -T / 2), (W / 2, T / 2 - c), (W / 2 - c, T / 2), (-W / 2 + c, T / 2), (-W / 2, T / 2 - c)]

def bomber():
    st = 'bo'
    # --- UpperTorso: the lab coat's body, lofted with rounded shoulders, its hem flush with the skirt below: notch
    #     lapels round a deep V (the shirt and tie show in it, below the bandolier too), a turned-down collar, a placket
    #     with two buttons, a patch breast pocket with a welt. Sides inside the arms' plane
    body = loft_box_bm([(-0.665, -0.99, 0.99, -0.553, 0.553, 0.08),
                        (0.90, -0.99, 0.99, -0.552, 0.552, 0.08), (1.04, -0.975, 0.975, -0.545, 0.545, 0.10),
                        (1.08, -0.93, 0.93, -0.52, 0.52, 0.12), (1.10, -0.84, 0.84, -0.46, 0.46, 0.12)])
    parts = [solid(body)]
    parts.append(solid(ring_bm([(0.62, 0.99), (0.672, 0.992), (0.692, 1.05), (0.682, 1.125), (0.645, 1.15),
                                (0.62, 1.125)], (0, 0, 0.02), segs=9)))
    lap = [(0.012, -0.30), (0.37, 1.11), (0.52, 1.115), (0.50, 0.95), (0.62, 0.915), (0.21, -0.30)]
    lb = prism_bm(lap, -0.600, -0.50)
    lbm = mirror_x_bm(lb)
    parts += [solid(lb, bevel=0.022, segs=1), solid(lbm, bevel=0.022, segs=1)]
    parts.append(box((-0.02, -0.665, -0.567), (0.10, -0.29, -0.54), bevel=0.012, segs=1))             # placket
    for y in (-0.42, -0.60):
        parts.append(cyl((0.04, y, -0.586), (0.04, y, -0.53), 0.05, segs=7))
    parts.append(box((-0.84, 0.22, -0.590), (-0.52, 0.52, -0.541), bevel=0.018, segs=1))              # breast pocket
    parts.append(box((-0.855, 0.50, -0.598), (-0.505, 0.545, -0.546), bevel=0.012, segs=1))           # its welt
    cuts = [solid(prism_bm([(-0.46, 1.40), (0.46, 1.40), (0.0, -0.30)], -1.0, -0.462)),
            cyl((0, 1.03, 0.0), (0, 1.45, 0.0), 0.555, segs=9)]
    piece(st, 'UpperTorso', 'coat', 'plastic', BO_COAT, fused(parts, cuts=cuts, bevel=0.0))

    # --- UpperTorso: a long wide tie down the V (showing below the bandolier; its sides run on under the coat) and two
    #     pens standing in the breast pocket
    tie = [box((-0.10, 0.935, -0.548), (0.10, 1.05, -0.49), bevel=0.014, segs=1),
           solid(prism_bm([(-0.09, 0.96), (0.09, 0.96), (0.20, 0.0), (0.0, -0.27), (-0.20, 0.0)], -0.532, -0.492), bevel=0.008, segs=1),
           cyl((-0.75, 0.44, -0.568), (-0.75, 0.665, -0.568), 0.026, segs=6),
           cyl((-0.665, 0.44, -0.566), (-0.665, 0.63, -0.566), 0.026, segs=6)]
    piece(st, 'UpperTorso', 'tie', 'plastic', BO_TIE, fused(tie, bevel=0.0))

    # --- LowerTorso: the coat's skirt, ONE flared piece hanging from the hips with one clean rolled hem, a front
    #     opening under the placket and a back vent: a lab coat's length at the back (hem at y -1.65, above the knee at
    #     -2.1), curving up round the sides to a shorter front (-1.30). Its sides hug the hips (x 0.999 above the
    #     hanging hand's bottom, 1.008); front and back hang nearly straight down, close to the legs (inner face at
    #     z -0.58 at the front hem, +0.59 at the back hem): a thigh swung past about 15 degrees forward or 10 back
    #     grazes the inside of the hem. A 0.05 shell, open below, its top tucked inside the coat's body
    lv = [(-0.53, 0.985, 0.540, 0.540, 0.07), (-0.68, 0.9965, 0.552, 0.552, 0.07),
          (-0.75, 0.999, 0.556, 0.556, 0.07), (-1.0, 1.0, 0.572, 0.575, 0.08), (-1.30, 1.03, 0.595, 0.605, 0.09),
          (-1.62, 1.055, 0.63, 0.64, 0.10), (-1.65, 1.045, 0.62, 0.63, 0.09)]
    outer = loft_box_bm([(y, -x, x, -zf, zb, r) for (y, x, zf, zb, r) in lv], corner=2)
    inner = loft_box_bm([(y, -(x - 0.05), x - 0.05, -(zf - 0.05), zb - 0.05, max(0.03, r - 0.04)) for (y, x, zf, zb, r) in
                         [(-0.48, 0.985, 0.540, 0.540, 0.07)] + lv[1:-1] + [(-1.75, 1.03, 0.62, 0.63, 0.09)]], corner=2)
    def hemline(p):     # below y -1.0 the length shrinks toward the front: the back keeps it all, the front 46 percent
        if p[1] >= -1.0: return p
        return V(p[0], -1.0 + (p[1] + 1.0) * (0.46 + 0.54 * smooth01((p[2] + 0.75) / 1.30)), p[2])
    deform(outer, hemline); deform(inner, hemline)
    plk = [(-0.53, -0.556), (-0.75, -0.572), (-1.0, -0.601), (-1.04, -0.64), (-1.04, -0.60), (-1.0, -0.56), (-0.75, -0.53), (-0.53, -0.51)]
    parts = [solid(outer), solid(prism_x_bm(plk, -0.02, 0.10), bevel=0.01, segs=1),
             cyl((0.04, -0.82, -0.60), (0.04, -0.82, -0.555), 0.05, segs=7, bevel=0.012, bsegs=1)]
    cuts = [solid(inner), solid(prism_bm([(-0.04, -1.40), (0.04, -1.40), (0.0, -1.04)], -1.2, -0.3)),
            solid(prism_bm([(-0.035, -1.80), (0.035, -1.80), (0.0, -1.25)], 0.3, 1.2))]
    piece(st, 'LowerTorso', 'coat', 'plastic', BO_COAT, fused(parts, cuts=cuts, bevel=0.0))

    # --- the sleeves: one tapered piece per arm segment (the elbow bends, so two pieces), soft and round like the
    #     body's own parts: rings round the arm with its rounded corners, smooth shading; a rounded shoulder, an even
    #     taper to the elbow (the forearm piece starts flush inside the upper one), ONE rolled cuff at the wrist. Close
    #     on the side facing the torso
    for side, sx in (('Right', 1), ('Left', -1)):
        up = loft_rings_bm([arm_ring(y, o, sx) for (y, o) in ((1.03, -0.09), (0.975, 0.025), (0.89, 0.062), (-0.25, 0.054), (-0.27, 0.034))])
        piece(st, side + 'UpperArm', 'sleeve', 'plastic', BO_COAT, smooth_bm(to_blender(up)), wn=False)
        lo = loft_rings_bm([arm_ring(y, o, sx, o_in=0.006) for (y, o) in ((-0.20, 0.046), (-0.555, 0.04), (-0.574, 0.06), (-0.596, 0.072),
                                                                          (-0.69, 0.072), (-0.722, 0.036))])
        piece(st, side + 'LowerArm', 'sleeve', 'plastic', BO_COAT, smooth_bm(to_blender(lo)), wn=False)

    # --- Head: goggles over the eyes (the head has no face: they are its face): a band round the head, two turned cups
    #     with a bridge, a buckle each side; the lenses are their own piece
    parts = [solid(ring_bm([(0.55, 1.60), (0.604, 1.603), (0.612, 1.66), (0.604, 1.717), (0.55, 1.72)], (0, 0, 0), segs=12))]   # (fewer and the head shows between)
    cupp = [(0.0, 0.0), (0.185, 0.0), (0.192, 0.20), (0.205, 0.215), (0.19, 0.245), (0.135, 0.245),
            (0.13, 0.222), (0.0, 0.222)]
    for sx in (1, -1):
        parts.append(solid(lathe_bm(cupp, (0.25 * sx, 1.655, -0.50), up=(0, 0, -1), segs=8)))
        parts.append(box((0.585 if sx > 0 else -0.645, 1.575, -0.17), (0.645 if sx > 0 else -0.585, 1.745, 0.05)))
    parts.append(cyl((-0.09, 1.655, -0.665), (0.09, 1.655, -0.665), 0.045, segs=7))
    piece(st, 'Head', 'goggles', 'plastic', BO_FRAME, fused(parts, bevel=0.0))
    lp = [(0.0, 0.212), (0.132, 0.212), (0.132, 0.228), (0.09, 0.245), (0.0, 0.252)]
    lens = lathe_bm(lp, (0.25, 1.655, -0.50), up=(0, 0, -1), segs=8)
    lathe_bm(lp, (-0.25, 1.655, -0.50), up=(0, 0, -1), segs=8, bm=lens)
    piece(st, 'Head', 'lens', 'plastic', BO_LENS, smooth_bm(to_blender(lens)))

    # --- UpperTorso: the bandolier: ONE unbroken loop, left shoulder down the front to the right hip, round the coat's
    #     front corner, across the right side rising toward the back, round the back corner, up the back. On the side
    #     it thins to 0.012 (squeezed under the arm: outer face 0.996, the arm's inner face 0.9995); elsewhere 0.07
    #     thick and 0.24 wide. Three leather rings sit flush on the strap and hold the flasks round the shoulder of
    #     the bulb (no stalks); a buckle sits near the hip
    xs, W = -0.82, 0.24
    zc_ax, xc_ax, rc = 0.472, 0.91, 0.08                 # the coat's vertical front/back corner: axis and radius
    pts, nrm, thk = [], [], []
    def add(p, n_, t_): pts.append(V(*p)); nrm.append(unit(n_)); thk.append(t_)
    add((xs, 1.128, 0.32), (0, 1, 0), 0.07); add((xs, 1.128, -0.32), (0, 1, 0), 0.07)
    add((xs, 1.115, -0.45), (0, 0.9, -0.44), 0.07); add((xs, 1.08, -0.535), (0, 0.6, -0.8), 0.07)
    add((xs, 1.02, -0.578), (0, 0, -1), 0.07)
    add((0.78, -0.49, -0.578), (0, 0, -1), 0.07)
    corner = [(0, 0.07), (30, 0.05), (60, 0.028), (90, 0.012)]
    for ang, t_ in corner:                                 # round the front corner
        a = math.radians(ang); r_ = rc + t_ / 2 - 0.006
        add((xc_ax + r_ * math.sin(a), -0.49 + 0.01 * ang / 90, -zc_ax - r_ * math.cos(a)), (math.sin(a), 0, -math.cos(a)), t_)
    add((0.99, -0.38, 0.0), (1, 0, 0), 0.012)             # (rising toward the back, about 12 degrees)
    for ang, t_ in reversed(corner):                       # round the back corner
        a = math.radians(ang); r_ = rc + t_ / 2 - 0.006
        add((xc_ax + r_ * math.sin(a), -0.27 - 0.01 * ang / 90, zc_ax + r_ * math.cos(a)), (math.sin(a), 0, math.cos(a)), t_)
    add((0.78, -0.27, 0.578), (0, 0, 1), 0.07)
    add((xs, 1.02, 0.578), (0, 0, 1), 0.07); add((xs, 1.08, 0.535), (0, 0.6, 0.8), 0.07)
    add((xs, 1.115, 0.45), (0, 0.9, 0.44), 0.07)
    parts = [solid(sweep_bm(pts, None, nrm, closed=True, profs=[strap_sec(W, t_) for t_ in thk]))]
    A0, A1 = V(xs, 1.02, -0.578), V(0.78, -0.49, -0.578)
    R, rn, top = 0.21, 0.062, 0.50
    zc = -0.613 - R + 0.012                               # (the bulb's back just into the strap's front)
    flasks = []
    for t, tilt_a in ((0.22, -0.22), (0.43, 0.05), (0.70, 0.12)):    # (clear of the tie below the strap)
        P = A0 + t * (A1 - A0)
        up = tilt_up(tilt_a)
        c = V(P[0], P[1] - 0.10, zc)
        parts.append(solid(ring_bm([(R - 0.012, 0.045), (R + 0.016, 0.045), (R + 0.016, 0.115), (R - 0.034, 0.115)], c, up=up, segs=10)))   # leather ring
        flasks.append((c, up))
    piece(st, 'UpperTorso', 'bandolier', 'plastic', BO_STRAP, fused(parts, bevel=0.0))
    u = unit(A1 - A0); P = A0 + 0.92 * (A1 - A0) + V(0, 0, -0.04)
    vv = V(-u[1], u[0], 0.0)
    Mb = frame_m(P, u, vv)
    bk = fused([box((-0.09, -0.16, -0.018), (0.09, 0.16, 0.018), M=Mb)], cuts=[box((-0.045, -0.11, -0.05), (0.045, 0.11, 0.05), M=Mb)], bevel=0.0)
    piece(st, 'UpperTorso', 'buckle', 'plastic', BO_BUCKLE, bk)

    # --- the flasks: round-bottom flasks, pale grey-blue glass with a hot glowing brew filling the lower half to a
    #     flat liquid line (its own neon piece), a cork in each mouth
    gl, br, ck = bmesh.new(), bmesh.new(), bmesh.new()
    for (c, up) in flasks:
        lathe_bm(flask_prof(R, rn, top, mouth=False, n=4), c, up=up, segs=10, bm=gl)
        lathe_bm(liquid_prof(R - 0.018, 0.02, n=3), c, up=up, segs=8, bm=br)
        lathe_bm(cork_prof(rn * 0.82, rn * 1.12, top - 0.04, top + 0.085), c, up=up, segs=6, bm=ck)
    # in the right hand, the hero (1.7 times the bandolier's): held by its long neck, upright in the idle (the arms
    # reach forward), the neck running up through the fist with the cork above it and a stretch of clear neck below,
    # the bulb hanging under the fist; the brew fills only its bottom half, clear glass above. Arms down it lies level
    # behind the hand, clear of the thigh and the coat
    RH, rnH = 0.35, 0.08
    upH = V(0, 0, -1)                    # rest front = idle up
    dH = 1.10                            # the bulb's centre behind the hand's back face (below the fist in the idle)
    cH = GRIP - dH * upH
    topH = dH + 0.514 + 0.05             # the neck's top just past the fist's far face
    gh = lathe_bm(flask_prof(RH, rnH, topH, mouth=False, n=7), cH, up=tuple(upH), segs=14)
    bh = lathe_bm(liquid_prof(RH - 0.024, -0.04, n=4), cH, up=tuple(upH), segs=14)
    kh = lathe_bm(cork_prof(rnH * 0.82, rnH * 1.15, topH - 0.05, topH + 0.12), cH, up=tuple(upH), segs=8)
    piece(st, 'UpperTorso', 'flasks', 'glass', BO_GLASS, smooth_bm(to_blender(gl)))
    piece(st, 'UpperTorso', 'brew', 'neon', BO_BREW, smooth_bm(to_blender(br)))
    piece(st, 'UpperTorso', 'corks', 'plastic', BO_CORK, smooth_bm(to_blender(ck)))
    piece(st, 'RightHand', 'flask', 'glass', BO_GLASS, smooth_bm(to_blender(gh)))
    piece(st, 'RightHand', 'brew', 'neon', BO_HOT, smooth_bm(to_blender(bh)), wn=False)
    piece(st, 'RightHand', 'cork', 'plastic', BO_CORK, smooth_bm(to_blender(kh)))


# ================================================================================================ CHARGER (linebacker)
CH_NAVY, CH_MASK, CH_GUARD, CH_JERSEY = '2f3a5e', 'aeb2b8', '474e5e', '8f8c86'

def charger():
    st = 'ch'
    # --- Head: the helmet shell: one smooth turned solid (an oval drum under a dome, the oval by scaling z), the face
    #     opening and ear holes cut out, a raised ridge from brow to nape, a neck guard bringing the back rim down over
    #     the base of the head (behind the pads' back notch, clear of the plate when the head tips back); a rolled
    #     rubber lip runs round the face opening's edge: the one lip line, over the cut
    hp = [(0.0, 1.12), (0.70, 1.12), (0.75, 1.15), (0.758, 1.34), (0.755, 1.55), (0.75, 1.74), (0.725, 1.92),
          (0.655, 2.10), (0.535, 2.26), (0.36, 2.38), (0.18, 2.43), (0.0, 2.445)]
    ZS = 0.83 / 0.75
    hb = lathe_bm(hp, (0, 0, 0), segs=16)
    deform(hb, lambda p: V(p[0], p[1], 0.05 + p[2] * ZS))
    line = [(0.05 - r * ZS, y) for (r, y) in hp[5:-1]] + [(0.05, 2.445)] + [(0.05 + r * ZS, y) for (r, y) in reversed(hp[4:-1])]
    ridge, rn = [], []
    for i, (z, y) in enumerate(line):
        z0, y0 = line[max(0, i - 1)]; z1, y1 = line[min(len(line) - 1, i + 1)]
        tz, ty = z1 - z0, y1 - y0
        nz, ny = -ty, tz
        if nz * (z - 0.05) + ny * (y - 1.74) < 0: nz, ny = -nz, -ny
        nn = math.hypot(nz, ny); nz, ny = nz / nn, ny / nn
        ridge.append(V(0, y + 0.012 * ny, z + 0.012 * nz)); rn.append((0, ny, nz))
    rg = sweep_bm(ridge, rect(0.15, 0.07), rn)
    face = box_bm((-0.40, 1.04, -1.3), (0.40, 1.84, -0.28))
    ears = [cyl((0.64 * s, 1.46, 0.04), (0.86 * s, 1.46, 0.04), 0.10, segs=6) for s in (1, -1)]
    guard = box((-0.36, 1.03, 0.47), (0.36, 1.22, 0.80), bevel=0.06, segs=1)
    shell = fused([solid(hb), solid(rg), guard], cuts=[solid(face, bevel=0.20, segs=2)] + ears, bevel=0.0)
    def Rh(y):
        for (r0, y0), (r1, y1) in zip(hp[1:-1], hp[2:]):
            if y0 <= y <= y1: return r0 + (r1 - r0) * (y - y0) / (y1 - y0)
        return hp[1][0]
    def on_shell(x, y):
        r = Rh(y); w = math.sqrt(max(1e-6, r * r - x * x))
        return V(x, y, 0.05 - ZS * w), unit(V(x / r, 0.0, -w / r / ZS))
    ol = [(-0.40, 1.13), (-0.40, 1.64)] + \
         [(-0.20 - 0.20 * math.cos(a), 1.64 + 0.20 * math.sin(a)) for a in (math.pi / 8, math.pi / 4, 3 * math.pi / 8)] + \
         [(-0.20, 1.84), (0.0, 1.84), (0.20, 1.84)] + \
         [(0.20 + 0.20 * math.cos(a), 1.64 + 0.20 * math.sin(a)) for a in (3 * math.pi / 8, math.pi / 4, math.pi / 8)] + \
         [(0.40, 1.64), (0.40, 1.13)]
    lp, ln = [], []
    for x, y in ol:
        q, n = on_shell(x, y); lp.append(q - 0.002 * n); ln.append(n)
    lsec = [(-0.054, -0.004), (-0.038, -0.026), (0.014, -0.026), (0.030, -0.004), (0.014, 0.020), (-0.038, 0.020)]   # (curling in)
    piece(st, 'Head', 'helmet', 'plastic', CH_NAVY, fused([F.bm_solid(shell), solid(sweep_bm(lp, lsec, ln))], bevel=0.0),
          wn=False, sharp=40)

    # --- Head: the face-mask cage: a clean symmetric grid of round tubes on smooth curves: three bars round the face
    #     (brow, mouth, chin; the brow bar close under the opening's lip, the lower ones standing further out) and one
    #     down the middle; each bar's ends run into the shell's sides through a round mount sunk into it. No chin cup
    #     (a thick navy collar fills the space under the chin). One welded piece
    sec = circle(1.0, 5)
    def tube(pts, r=0.036):
        pts = [np.asarray(p, float) for p in pts]; nr = []
        for i in range(len(pts)):
            t = unit(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
            nr.append((0, 1, 0) if abs(t[1]) < 0.9 else (0, 0, -1))
        return solid(sweep_bm(pts, sec, nr, scale=[r] * len(pts)))
    def hbar(y0, a, b, dy=0.0, n=8, pe=88.0):
        out = []
        for k in range(n):
            ph = math.radians(-pe + 2 * pe * k / (n - 1))
            out.append(V(a * math.sin(ph), y0 + dy * (ph / math.radians(pe)) ** 2, -0.20 - b * math.cos(ph)))
        return out
    def at_x(y0, a, b, dy, x):
        ph = math.asin(x / a)
        return V(x, y0 + dy * (ph / math.radians(88.0)) ** 2, -0.20 - b * math.cos(ph))
    def mount(p0, p1):     # where p0 (in front of the shell) -> p1 (inside it) crosses the shell: a round clip sunk in
        lo, hi = 0.0, 1.0
        for _ in range(30):
            m = (lo + hi) / 2; q = p0 + m * (p1 - p0)
            if q[2] < on_shell(q[0], q[1])[0][2]: lo = m
            else: hi = m
        q = p0 + lo * (p1 - p0); n = on_shell(q[0], q[1])[1]
        return cyl(tuple(q - 0.03 * n), tuple(q + 0.034 * n), 0.068, segs=8)
    BARS = ((1.80, 0.69, 0.60, 0.0), (1.42, 0.71, 0.77, 0.0), (1.13, 0.69, 0.72, 0.11))
    parts = []
    for (y0, a, b, dy) in BARS:
        hb_ = hbar(y0, a, b, dy)
        parts.append(tube(hb_))
        parts += [mount(hb_[-2], hb_[-1]), mount(hb_[1], hb_[0])]
    top_, mid_, bot_ = [at_x(*bb, 0.0) for bb in BARS]
    vb = catmull([top_, mid_, bot_], 5)
    parts.append(tube([top_ + 0.1 * (top_ - mid_)] + vb + [bot_ + 0.1 * (bot_ - mid_)], r=0.034))
    piece(st, 'Head', 'mask', 'plastic', CH_MASK, fused(parts, bevel=0.0))

    # --- UpperTorso: the jersey (a muted grey, so the navy gear reads on it): lofted with rounded shoulders, the neck
    #     opening cut; navy trim: a ribbed collar round the neck (it shows in the pads' notches) and a waist hem band
    jer = loft_box_bm([(-0.665, -0.975, 0.975, -0.537, 0.537, 0.07), (0.95, -0.975, 0.975, -0.537, 0.537, 0.10),
                       (1.03, -0.90, 0.90, -0.48, 0.48, 0.10)])
    piece(st, 'UpperTorso', 'jersey', 'plastic', CH_JERSEY, fused([solid(jer)], cuts=[cyl((0, 1.0, 0), (0, 1.3, 0), 0.555, segs=10)], bevel=0.0))
    col = ring_bm([(0.553, 0.975), (0.655, 0.975), (0.69, 1.02), (0.672, 1.085), (0.62, 1.105), (0.553, 1.105)], (0, 0, 0), segs=8)
    hem = loft_box_bm(round_ends([(-0.672, -0.989, 0.989, -0.586, 0.586, 0.09), (-0.582, -0.989, 0.989, -0.586, 0.586, 0.09)],
                                 0.014, 0.014, segs=1))
    piece(st, 'UpperTorso', 'trim', 'plastic', CH_NAVY, fused([solid(col), solid(hem)], bevel=0.0))

    # --- UpperTorso: the pads, one fused yoke over the jersey: chest and back plates (bowed, their lower edges curving
    #     up at the sides, a lacing ridge down the chest) sweep up into sloped yokes, and on each shoulder a domed
    #     shell: the upper half of an ellipsoid built as rings across it (so its rim is one clean curve), flat on the
    #     side facing the helmet (x 0.90), its outer end rolling down past the arm; ONE rolled lip runs along its rim,
    #     front, round the outer end, back. Navy side panels on the jersey. Over the arm (x 0.995..2.065) nothing goes
    #     below y 1.40: a raised arm in its sleeve (half depth 0.515, top 1.0) round a shoulder pivot at y 0.82 reaches
    #     1.37; the deltoid cup on the arm tucks under it. Shells keep 0.15 from the helmet; a deep U notch front and
    #     back clears it when the head nods
    def plate(z0, z1, front):
        pb = box_bm((-0.82, 0.42, z0), (0.82, 1.07, z1), cuts=1)
        def bow(p):
            out = (p[2] < (z0 + z1) / 2) if front else (p[2] > (z0 + z1) / 2)
            dz = 0.06 * (1 - (p[0] / 0.82) ** 2) if out else 0.0
            dy = 0.10 * (p[0] / 0.82) ** 2 if p[1] < 0.5 else 0.0
            return V(p[0], p[1] + dy, p[2] + (-dz if front else dz))
        return solid(deform(pb, bow), bevel=0.04, segs=1)
    parts = [plate(-0.65, -0.50, True), plate(0.50, 0.65, False),
             box((-0.035, 0.50, -0.735), (0.035, 0.96, -0.66), bevel=0.015, segs=1)]                       # lacing ridge
    yoke = [(0.55, 0.96), (0.99, 0.96), (0.99, 1.45), (0.92, 1.50), (0.86, 1.12), (0.55, 1.10)]
    CX, RX, RY, RZ, Y0 = 1.25, 1.04, 0.36, 0.70, 1.46
    def roll(p):
        e = max(0.0, abs(p[0]) - 2.0)
        return V(p[0] - math.copysign(0.3 * e * e, p[0]), p[1] - 1.8 * e * e, p[2])
    psi0 = math.acos((0.90 - CX) / RX)
    caps = []
    for s in (1, -1):
        parts.append(solid(prism_bm([(x * s, y) for (x, y) in yoke], -0.62, 0.62), bevel=0.04, segs=1))
        rings = []
        for i in range(9):
            psi = psi0 * (1 - i / 8)
            if i == 8: rings.append([roll(V(s * (CX + RX), Y0, 0.0))]); continue
            x, sp = CX + RX * math.cos(psi), math.sin(psi)
            rings.append([roll(V(s * x, Y0 + RY * sp * math.sin(th), -RZ * sp * math.cos(th))) for th in np.linspace(0, math.pi, 9)])
        rim = [r[0] for r in rings[:-1:2]] + [rings[-1][0]] + [r[-1] for r in reversed(rings[:-1:2])]
        caps.append(fused([solid(loft_rings_bm(rings)), solid(sweep_bm(catmull(rim, 13), circle(1.0, 6), [(0, 1, 0)] * 13, scale=[0.045] * 13))], bevel=0.0))
        parts.append(box((min(0.976 * s, 0.992 * s), -0.60, -0.30), (max(0.976 * s, 0.992 * s), 0.40, 0.30)))   # side panel
    cuts = [cyl((0, 1.0, 0), (0, 1.6, 0), 0.555, segs=12),
            solid(ell_bm((0, 1.17, -0.62), (0.62, 0.32, 0.30), u=10, v=6)), solid(ell_bm((0, 1.17, 0.62), (0.62, 0.30, 0.30), u=10, v=6))]
    piece(st, 'UpperTorso', 'pads', 'plastic', CH_NAVY, fused(parts, cuts=cuts, bevel=0.0), sharp=50)
    piece(st, 'UpperTorso', 'caps', 'plastic', CH_NAVY, fused([F.bm_solid(c) for c in caps], bevel=0.0), wn=False, sharp=65)

    # --- each arm: the jersey sleeve (grey) down to the elbow with a cuff band; one navy piece holding the deltoid cup
    #     (a rounded block whose top is a cylinder about the shoulder pivot, so it tucks right under the shell at rest
    #     and never rises into it when the arm lifts) and a stripe near the sleeve's cuff; a padded forearm guard
    #     (dark navy-grey) with clean rounded ends and one strap, its corners round the arm's own so the forearm never
    #     shows through. All close on the torso side
    for side, s in (('Right', 1), ('Left', -1)):
        sl = loft_box_bm(round_ends([(0.95, 0.992, 2.04, -0.54, 0.54, 0.14), (-0.155, 0.992, 2.04, -0.54, 0.54, 0.14),
                                     (-0.17, 0.992, 2.056, -0.556, 0.556, 0.15), (-0.23, 0.992, 2.056, -0.556, 0.556, 0.15)],
                                    0.06, 0.016, segs=1, keep_x0=True), s, corner=2)
        piece(st, side + 'UpperArm', 'sleeve', 'plastic', CH_JERSEY, smooth_bm(to_blender(sl)))
        def cup_ring(x, ins):
            rho = 0.55 - ins; yc = 1.0 + ins
            a = math.acos((yc - SHOULDER_Y) / rho)
            return [V(x * s, SHOULDER_Y + rho * math.cos(t), rho * math.sin(t)) for t in np.linspace(-a, a, 7)]
        cup = loft_rings_bm([cup_ring(x, i) for x, i in ((1.17, 0.10), (1.19, 0.04), (1.225, 0.01), (1.985, 0.01), (2.02, 0.04), (2.04, 0.10))])
        stp = loft_rings_bm([arm_ring(y, 0.052, s, o_in=0.016) for y in (-0.10, -0.045)])     # one stripe round the sleeve
        piece(st, side + 'UpperArm', 'flap', 'plastic', CH_NAVY, fused([solid(cup), solid(stp)], bevel=0.0), sharp=50)
        g = loft_rings_bm([arm_ring(y, o, s, o_in=0.006) for (y, o) in ((-0.73, 0.02), (-0.712, 0.048), (-0.52, 0.054), (-0.508, 0.074),
                                                                       (-0.432, 0.074), (-0.42, 0.058), (-0.27, 0.064), (-0.252, 0.022))])
        piece(st, side + 'LowerArm', 'guard', 'plastic', CH_GUARD, smooth_bm(to_blender(g)))
        # thigh pad: a domed pad on the front of the thigh at mid-thigh, inside the leg's width: thickest in the
        # middle (0.1), thinning to its edges and to its top and bottom, its back sunk just into the leg
        def lens(y, T):
            pts = [V(s * (0.07 + 0.86 * i / 8), y, -0.494 - T * math.sin(math.pi * i / 8) ** 0.7) for i in range(9)]
            return pts + [V(s * 0.93, y, -0.47), V(s * 0.07, y, -0.47)]
        th = loft_rings_bm([lens(y, T) for (y, T) in ((-1.10, 0.0), (-1.20, 0.07), (-1.36, 0.10), (-1.52, 0.07), (-1.62, 0.0))])
        piece(st, side + 'UpperLeg', 'thighpad', 'plastic', CH_NAVY, smooth_bm(to_blender(th)), wn=False, sharp=60)


# ================================================================================================ build
def build_objects():
    objs = []
    for pc in PIECES:
        name = '%s__%s_%s__%s_%s' % (pc['part'], pc['set'], pc['piece'], pc['kind'], pc['hex'])
        me = bpy.data.meshes.new(name)
        bm = pc['bm']
        for f in bm.faces: f.smooth = True
        if pc.get('sharp'):
            lim = math.radians(pc['sharp'])
            for e in bm.edges:
                if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > lim: e.smooth = False
        bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        if pc.get('wn', True):
            wn = ob.modifiers.new('wn', 'WEIGHTED_NORMAL'); wn.keep_sharp = bool(pc.get('sharp')); wn.weight = 60
        mt = bpy.data.materials.new(name)
        mt.use_nodes = True
        bsdf = mt.node_tree.nodes['Principled BSDF']
        r, g, b = [rbxglb.lin(c) for c in rbxglb.hex_rgb(pc['hex'])]
        bsdf.inputs['Base Color'].default_value = (r, g, b, 1)
        bsdf.inputs['Roughness'].default_value = 0.55
        me.materials.append(mt)
        pc['ob'], pc['name'] = ob, name
        objs.append(ob)
    return objs

def markers():
    out = []
    mt = bpy.data.materials.new('MARK')
    for name, at in (('MARK_origin', (0, 0, 0)), ('MARK_front', (0, 0, -1)), ('MARK_up', (0, 1, 0))):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=0.2)
        bmesh.ops.translate(bm, vec=KB(at), verts=bm.verts)
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        me.materials.append(mt)
        ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
        out.append(ob)
    return out

def tri_count(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    me = ob.evaluated_get(dg).to_mesh()
    n = sum(len(p.vertices) - 2 for p in me.polygons)
    ob.evaluated_get(dg).to_mesh_clear()
    return n

def manifold(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bad = [e for e in bm.edges if len(e.link_faces) != 2]
    if bad:
        print('   open edges at (body frame):', [tuple(round(c, 3) for c in (e.verts[0].co.x, e.verts[0].co.z, -e.verts[0].co.y)) for e in bad[:4]])
    n = len(bad); bm.free()
    return n


# ================================================================================================ previews
def preview_scene():
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 24
    sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    sc.view_settings.view_transform = 'Standard'
    sc.render.resolution_x, sc.render.resolution_y = 640, 800
    sc.render.image_settings.file_format = 'PNG'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (0.36, 0.38, 0.41, 1); bg.inputs['Strength'].default_value = 0.9
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
    sun.data.energy = 3.2; sun.data.angle = math.radians(8)
    sun.rotation_euler = (Vector((0, 0, 0)) - Vector((0.55, 0.75, 1.1))).to_track_quat('-Z', 'Y').to_euler()
    fme = bpy.data.meshes.new('zz_floor')
    fme.from_pydata([(-30, -30, -3.006), (30, -30, -3.006), (30, 30, -3.006), (-30, 30, -3.006)], [], [(0, 1, 2, 3)])
    floor = bpy.data.objects.new('zz_floor', fme); sc.collection.objects.link(floor)
    fm = bpy.data.materials.new('zz_floor'); fm.use_nodes = True
    fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.20, 0.205, 0.21, 1)
    fm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.8
    fme.materials.append(fm)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.lens = 60
    return cam

def body_objects():
    """the stand-in R15 body (previews only, never exported): rounded boxes, the head a rounded cylinder. Parts that
       overlap their neighbour (forearms in upper arms, shins in thighs) are inset 0.012 so the render shows no fight"""
    mats = {}
    def mat(hexc):
        if hexc not in mats:
            m = bpy.data.materials.new('zz_body_' + hexc); m.use_nodes = True
            b = m.node_tree.nodes['Principled BSDF']
            b.inputs['Base Color'].default_value = tuple(rbxglb.lin(c) for c in rbxglb.hex_rgb(hexc)) + (1,)
            b.inputs['Roughness'].default_value = 0.7
            mats[hexc] = m
        return mats[hexc]
    out = {}
    for part, (size, c) in BODY.items():
        bm = bmesh.new()
        if part == 'Head':
            bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=HEAD_R, radius2=HEAD_R, depth=size[1])
            rims = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6 and len(e.link_faces) == 2 and e.calc_face_angle(0) > 0.5]
            bmesh.ops.bevel(bm, geom=rims, offset=0.25, offset_type='OFFSET', segments=5, profile=0.5, affect='EDGES', clamp_overlap=True)
        else:
            inset = 0.024 if ('LowerArm' in part or 'LowerLeg' in part or part == 'LowerTorso') else 0.0
            sx, sy, sz = size[0] - inset, size[1], size[2] - inset
            bmesh.ops.create_cube(bm, size=1.0)
            bmesh.ops.scale(bm, vec=(sx, sz, sy), verts=bm.verts)
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(0.12, min(size) * 0.4), offset_type='OFFSET', segments=3, profile=0.5, affect='EDGES', clamp_overlap=True)
        bmesh.ops.translate(bm, vec=KB(c), verts=bm.verts)
        me = bpy.data.meshes.new('zz_' + part); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        ob = bpy.data.objects.new('zz_' + part, me); bpy.context.scene.collection.objects.link(ob)
        col = (SKIN if part in ('Head', 'RightHand', 'LeftHand', 'RightLowerArm', 'LeftLowerArm') else
               SHIRT if part in ('UpperTorso', 'RightUpperArm', 'LeftUpperArm') else
               SHOES if part.endswith('Foot') else PANTS)
        me.materials.append(mat(col))
        out[part] = ob
    return out

WET = ('drool', 'slop')

def preview_material(pc):
    b = pc['ob'].data.materials[0].node_tree.nodes['Principled BSDF']
    col = tuple(rbxglb.lin(c) for c in rbxglb.hex_rgb(pc['hex'])) + (1,)
    if pc['piece'] in WET:        # wet skin and slime: SmoothPlastic's gloss in Studio (or Reflectance ~0.1)
        b.inputs['Roughness'].default_value = 0.28
    if pc['kind'] == 'glass':
        b.inputs['Alpha'].default_value = 0.55
        b.inputs['Roughness'].default_value = 0.08
    elif pc['kind'] == 'neon':
        b.inputs['Emission Color'].default_value = col
        b.inputs['Emission Strength'].default_value = 3.0

SHOULDER_Y = 0.82     # the shoulder pivot: the rig's RightShoulderRigAttachment (1, 0.563, 0) on a 1.6-tall torso,
                      # scaled to this 1.698-tall one, sits at y 0.80; the brief says "near 0.9"
def pose_mats(mode):
    """preview poses: 'idle' the zombie idle / walk's arms reaching forward 85 degrees, 'walk' the same with the right
       leg forward and the left back 22 degrees, 'rest' arms down (rare in game)"""
    def about(axis_y, ang):
        Tm = Matrix.Translation((0, axis_y, 0))
        return K @ (Tm @ Matrix.Rotation(ang, 4, 'X') @ Tm.inverted()) @ K.inverted()
    out = {p: Matrix.Identity(4) for p in BODY}
    if mode in ('idle', 'walk'):
        for side in ('Right', 'Left'):
            for p in ('UpperArm', 'LowerArm', 'Hand'): out[side + p] = about(SHOULDER_Y, math.radians(85))
    if mode == 'walk':
        for p in ('UpperLeg', 'LowerLeg', 'Foot'):
            out['Right' + p] = about(-1.0, math.radians(22))
            out['Left' + p] = about(-1.0, math.radians(-22))
    return out

VIEWS = [('front', 'idle', (0, 1, 0.03), 11.4, (0, 0, -0.28)), ('side', 'idle', (1, 0, 0.03), 11.4, (0, 0.6, -0.28)),
         ('back', 'idle', (0, -1, 0.03), 11.4, (0, 0, -0.28)), ('walk', 'walk', (0.62, 0.78, 0.22), 11.4, (0, 0.3, -0.28)),
         ('rest', 'rest', (0.74, 0.64, 0.20), 11.4, (0, 0, -0.28)), ('close', 'idle', (0.66, 0.72, 0.28), 5.4, (0, 0.2, 1.0))]

def render_set(st, body, cam):
    for pc in PIECES: pc['ob'].hide_render = pc['set'] != st
    for vname, mode, d, dist, tgt in VIEWS:
        P = pose_mats(mode)
        for part, ob in body.items(): ob.matrix_world = P[part]
        for pc in PIECES: pc['ob'].matrix_world = P[pc['part']]
        tgt = Vector(tgt); d = Vector(d).normalized()
        cam.location = tgt + d * dist
        cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
        bpy.context.scene.render.filepath = os.path.join(PV, '%s_%s.png' % (st, vname))
        bpy.ops.render.render(write_still=True)
        print('RENDERED', st, vname)
    for ob in body.values(): ob.matrix_world = Matrix.Identity(4)
    for pc in PIECES: pc['ob'].matrix_world = Matrix.Identity(4)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    PIECES.clear()
    if 'sp' in ONLY: spitter()
    if 'bo' in ONLY: bomber()
    if 'ch' in ONLY: charger()
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)   # (fusekit's leftovers, if any)
    objs = build_objects()
    per = {}
    for pc in PIECES:
        n = tri_count(pc['ob']); per[pc['set']] = per.get(pc['set'], 0) + n
        print('PIECE %-46s tris %5d  open edges %d' % (pc['name'], n, manifold(pc['ob'])))
    for st, n in per.items(): print('SET %s tris %d' % (st, n))
    if RENDER:
        cam = preview_scene()
        body = body_objects()
        for pc in PIECES: preview_material(pc)
        for st in ('sp', 'bo', 'ch'):
            if st in ONLY: render_set(st, body, cam)
        for ob in list(bpy.data.objects):
            if ob.name.startswith('zz_') or ob.type != 'MESH':
                bpy.data.objects.remove(ob, do_unlink=True)
    for pc in PIECES:     # the export's materials: plain colour (an upload drops them anyway; Studio paints by name)
        b = pc['ob'].data.materials[0].node_tree.nodes['Principled BSDF']
        b.inputs['Alpha'].default_value = 1.0
        b.inputs['Emission Strength'].default_value = 0.0
    marks = markers()
    rbxglb.turn_for_roblox(objs + marks)
    out = os.path.join(OUT, 'zm_specials.glb')
    size = rbxglb.export_glb(out)
    print('WROTE %s %d bytes, %d pieces + 3 markers' % (out, size, len(objs)))

main()
