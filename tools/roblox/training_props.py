# The training compound's props rebuilt as one-piece models (3 Dec 2026, the prop audit; the owner: "can they be one
# piece? it looks ugly when you can tell they're like 3 different pieces"). The critic's read of the old kit: nearly every
# piece was a cap on a body on a plinth, each its own colour, with oversized overhangs. Here each piece's outline is ONE
# carved body (fusekit); a second colour is a flush band or a let-in inlay, never a slab stacked on top. The same names,
# sizes, anchors and colour keys as before (TrainingCompound picks a MaterialVariant per piece colour), so these drop in:
#   tr_ (training_redo_models.py's palette): tr_portal, tr_portalBig, tr_parapet, tr_post, tr_crown, tr_desk, tr_lamp
#   tv_ (training_models.py's palette): tv_cover, tv_target, tv_hoop
# structkit frame: z up, the front faces -Y (Roblox +Z), the floor z 0 unless said.
#   run alone: blender -b --factory-startup -P tools/roblox/training_props.py -- <out_dir>   (training_props.glb)
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Matrix, Vector
from structkit import *
import fusekit as F

# training_redo_models' palette (the tr_ pieces)
WALL, WALL2, PIER, PIER2, TRIM = 'c9c3b8', 'd3cec4', '8e9197', '7b7f87', 'e4e0d6'
SLATE, DEEP, AMBER, WHITE, TEAL = '5f646e', '4f545d', 'f0a53a', 'f4f6f8', '8fd8cf'
# training_models' palette (the tv_ pieces)
V_WALL2, V_PIER, V_TRIM, V_DARK, V_DEEP, V_AMBER = 'c4c0b8', '8f9299', 'e2ded5', '4a4e57', '3d414a', 'f0a53a'
V_SLATE, V_SLATE2 = '62666f', '5f646e'

def _chamfer_cap(x0, x1, y0, y1, z0, z1, ch, chv=None):
    """a block whose underside steps in by ch on every side, over a run of chv (a cap growing out of what it sits on)"""
    chv = ch if chv is None else chv
    bm = bmesh.new()
    lo = [bm.verts.new((x, y, z0)) for (x, y) in ((x0 + ch, y0 + ch), (x1 - ch, y0 + ch), (x1 - ch, y1 - ch), (x0 + ch, y1 - ch))]
    mid = [bm.verts.new((x, y, z0 + chv)) for (x, y) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    hi = [bm.verts.new((x, y, z1)) for (x, y) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    bm.faces.new(list(reversed(lo))); bm.faces.new(hi)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((lo[i], lo[j], mid[j], mid[i])); bm.faces.new((mid[i], mid[j], hi[j], hi[i]))
    return F.bm_solid(bm)

def _extrude_x(prof, x0, x1):
    """a closed profile [(y, z), ...] (counter-clockwise seen from +x) run along x; thin end rings keep the long faces'
    shading clean and the ends flat (runs join end to end)"""
    bm = bmesh.new()
    xs = [x0, x0 + 0.04, x1 - 0.04, x1]
    rings = [[bm.verts.new((x, y, z)) for (y, z) in prof] for x in xs]
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    n = len(prof)
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    return F.bm_solid(bm)

# ------------------------------------------------------------------ tr_portal, tr_portalBig
def portal(W, H, jamb, head, cut, depth):
    """a deep framed opening W x H inside: ONE frame (jambs and head, the top corners cut), its slate feet a flush band at
    the jambs' foot, the pale reveal let into the head's soffit, the sill moulding cut to the frame's width"""
    pts = [(-W / 2 - jamb, 0.0), (-W / 2 - jamb, H + head), (W / 2 + jamb, H + head), (W / 2 + jamb, 0.0),
           (W / 2, 0.0), (W / 2, H - cut), (W / 2 - cut, H), (-W / 2 + cut, H), (-W / 2, H - cut), (-W / 2, 0.0)]
    body = F.prism_solid(pts, -depth / 2, depth / 2)
    L = W / 2 + jamb - 0.6                                                                 # the rail's half length (centred)
    zr0, zr1 = H + head - 0.95, H + head - 0.35
    F.fuse('plastic', PIER, [body], cuts=[F.box(-W / 2 - jamb - 1, -depth / 2 - 1, -1, -W / 2 + 0.01, depth / 2 + 1, 1.4),   # (room for the feet)
                                          F.box(W / 2 - 0.01, -depth / 2 - 1, -1, W / 2 + jamb + 1, depth / 2 + 1, 1.4),
                                          F.box(-L, -depth / 2 - 1, zr0, L, -depth / 2 + 0.25, zr1),       # the rails' grooves (critic r2:
                                          F.box(-L, depth / 2 - 0.25, zr0, L, depth / 2 + 1, zr1),     # sunk, centred)
                                          F.box(-W / 2 + cut - 0.03, -depth / 2 + 0.27, H - 1.0, W / 2 - cut + 0.03, depth / 2 - 0.27, H + 0.1)],   # the reveal's recess
           bevel=0.3, segs=3)
    for sx in (-1, 1):                                                                     # the feet: the jamb's own section, slate
        a, b = (W / 2, W / 2 + jamb) if sx > 0 else (-W / 2 - jamb, -W / 2)
        F.fuse('plastic', SLATE, [F.box(a, -depth / 2, 0.0, b, depth / 2, 1.42)], bevel=0.2, segs=2)
    F.fuse('plastic', TRIM, [F.box(-W / 2 + cut, -depth / 2 + 0.3, H + 0.03, W / 2 - cut, depth / 2 - 0.3, H + 0.09)], bevel=0.0)   # the reveal, up in its recess
    # (training-v2's flicker check, 3 Dec: the reveal's underside lay 0.02 from the soffit; now the soffit is cut away over it and
    #  every face of the reveal is 0.03 or more from the body's)
    for sy in (-1, 1):                                                                     # the rail, let into its groove
        y0, y1 = (depth / 2 - 0.27, depth / 2 + 0.06) if sy > 0 else (-depth / 2 - 0.06, -depth / 2 + 0.27)
        F.fuse('plastic', TRIM, [F.box(-L + 0.02, y0, zr0 + 0.02, L - 0.02, y1, zr1 - 0.02)], bevel=0.08, segs=2)

def portal_small(): portal(16.0, 14.0, 3.0, 3.0, 3.0, 6.0)
def portal_big(): portal(24.0, 16.0, 3.6, 3.4, 4.0, 6.0)

# ------------------------------------------------------------------ tr_parapet (an 8-long run; joins end to end)
def parapet():
    """an 8-long run: ONE pale profile, its top a full round of the body's own width (no overhanging coping, critic r2),
    on a slate base band of the same width, flush; the ends flat and clean, so runs join"""
    # (tiny chamfers at the profile's corners keep the long faces' shading clean under the kit's smooth normals)
    # (4 Dec 2026, training-v2's flicker scan: the body started at 0.62 under the band's 0.64 top, so the end caps overlapped
    # in a 0.02 strip, 22 visible pairs: the body now starts at the band's top, the caps meet along an edge)
    prof = [(-0.86, 0.64), (0.86, 0.64), (0.9, 0.68), (0.9, 2.55)] +            [(0.9 * math.cos(math.radians(a)), 2.55 + 0.5 * math.sin(math.radians(a))) for a in range(15, 166, 15)] + [(-0.9, 2.55), (-0.9, 0.68)]
    F.emit_all('plastic', WALL2, [_extrude_x(prof, -4.0, 4.0)])
    F.emit_all('plastic', SLATE, [_extrude_x([(-0.86, 0.0), (0.86, 0.0), (0.9, 0.04), (0.9, 0.6), (0.86, 0.64), (-0.86, 0.64), (-0.9, 0.6), (-0.9, 0.04)], -4.0, 4.0)])

# ------------------------------------------------------------------ tr_post (front -Y: the plate faces the firing line)
def post():
    """a distance post 2.4 x 2.4 x 6.6: the shaft and its chamfered cap one body, on a slate foot of the cap's width, the
    dark plate let into the shaft's front"""
    F.fuse('plastic', PIER, [F.box(-0.9, -0.9, 0.4, 0.9, 0.9, 6.0), _chamfer_cap(-1.15, 1.15, -1.15, 1.15, 5.5, 6.6, 0.25, 0.6)],
           cuts=[F.box(-0.6, -1.5, 3.2, 0.6, -0.78, 5.4)], bevel=0.14, segs=3)
    F.fuse('plastic', SLATE, [F.box(-1.15, -1.15, 0.0, 1.15, 1.15, 0.55)], bevel=0.14, segs=2)
    F.emit_all('plastic', DEEP, [F.box(-0.58, -0.84, 3.22, 0.58, -0.6, 5.38, bevel=0.05, segs=2)])

# ------------------------------------------------------------------ tr_crown (the TOP's arch, front -Y)
def crown():
    """the TOP's arch, 24 wide x 17.5 high x 4 deep: the two legs and the lintel ONE body, a chamfered crest along its
    top, slate plinths at the legs' feet, the amber strip let into the lintel's soffit"""
    F.fuse('plastic', PIER, [F.box(-12.0, -2.0, 14.2, 12.0, 2.0, 17.6), F.box(-12.0, -2.0, 1.1, -8.0, 2.0, 15.0),
                             F.box(8.0, -2.0, 1.1, 12.0, 2.0, 15.0), _chamfer_cap(-12.2, 12.2, -2.2, 2.2, 17.2, 17.9, 0.3)],
           cuts=[F.box(-7.8, -1.5, 13.9, 7.8, 1.5, 14.35)], bevel=0.3, segs=3, angle=25)
    for sx in (-1, 1):
        F.fuse('plastic', SLATE, [F.box(sx * 10.0 - 2.25, -2.25, 0.0, sx * 10.0 + 2.25, 2.25, 1.2)], bevel=0.25, segs=2)
    F.emit_all('neon', AMBER, [F.box(-7.75, -1.45, 14.25, 7.75, 1.45, 14.36)])

# ------------------------------------------------------------------ tr_desk (the screen and lights are the builder's)
def desk():
    """the tutorial console's desk, 8.4 x 3 x 3.05: one slate body, its top a flush pale slab of the same footprint, a
    dark kick band, the panel let into its front"""
    F.fuse('plastic', SLATE, [F.box(-4.1, -1.4, 0.45, 4.1, 1.4, 2.8)], cuts=[F.box(-2.8, -2.0, 0.95, 2.8, -1.28, 2.2)], bevel=0.16, segs=3)   # (its top inside the slab, under the slab's rounded edge: critic r3)
    F.fuse('plastic', DEEP, [F.box(-4.0, -1.3, 0.0, 4.0, 1.3, 0.5)], bevel=0.1, segs=2)
    F.fuse('plastic', PIER2, [F.box(-4.2, -1.5, 2.62, 4.2, 1.5, 3.05)], bevel=0.14, segs=3)
    F.emit_all('plastic', PIER, [F.box(-2.78, -1.32, 0.97, 2.78, -1.2, 2.18, bevel=0.04, segs=2)])

# ------------------------------------------------------------------ tr_lamp (front -Y; its back on the wall at y 0.55)
def lamp():
    """a wall light 3.2 x 1.1 x 4.2: one housing with the white panel recessed into its face"""
    F.fuse('plastic', PIER2, [F.box(-1.6, -0.55, 0.0, 1.6, 0.55, 4.2, bevel=0.14)], cuts=[F.box(-1.2, -1.2, 0.45, 1.2, -0.38, 3.75, bevel=0.06)], mode='before')   # (tighter, critic r2)
    F.emit_all('neon', WHITE, [F.box(-1.18, -0.43, 0.47, 1.18, -0.3, 3.73, bevel=0.06, segs=2)])

# ------------------------------------------------------------------ tv_cover (a chest-high cover wall, 10 x 2.4 x 4.7)
def cover():
    """a barricade 10 x 2.4 x 4.7: ONE body in its own colour with chamfered top edges (no end posts: critic r2 read
    them as bumpers), its dark base a flush band of the same footprint, a pale panel let into each long face"""
    F.fuse('plastic', V_PIER, [F.box(-5.0, -1.2, 0.5, 5.0, 1.2, 4.7)],
           cuts=[F.box(-3.9, -2.0, 1.3, 3.9, -1.02, 3.95), F.box(-3.9, 1.02, 1.3, 3.9, 2.0, 3.95)], bevel=0.25, segs=3)
    F.emit_all('plastic', V_DEEP, [_extrude_x([(-1.16, 0.0), (1.16, 0.0), (1.2, 0.04), (1.2, 0.52), (1.16, 0.56), (-1.16, 0.56), (-1.2, 0.52), (-1.2, 0.04)], -5.0, 5.0)])
    F.emit_all('plastic', V_WALL2, [F.box(-3.88, -1.06, 1.32, 3.88, -0.96, 3.93, bevel=0.05, segs=2),
                                    F.box(-3.88, 0.96, 1.32, 3.88, 1.06, 3.93, bevel=0.05, segs=2)])

# ------------------------------------------------------------------ tv_target (an end-wall bullseye, centred, front -Y)
def _ring_cut(r0, r1, y0=-0.6, y1=-0.38, n=48):
    """a groove cutter in the target's face: the annulus r0..r1 (r0 0: a disc) from y0 to y1"""
    if r0 <= 0: return F.cyl(r1, y0, y1, segs=n, axis='y')
    bm = bmesh.new()
    prof = [(r0, y0), (r1, y0), (r1, y1), (r0, y1)]
    rings = [[bm.verts.new((r * math.cos(2 * math.pi * i / n), y, r * math.sin(2 * math.pi * i / n))) for (r, y) in prof] for i in range(n)]
    for i in range(n):
        a_, b_ = rings[i], rings[(i + 1) % n]
        for k in range(4): bm.faces.new((a_[k], b_[k], b_[(k + 1) % 4], a_[(k + 1) % 4]))
    return F.bm_solid(bm)

def target():
    """a big round bullseye 16 across: ONE thick disc with a rolled rim, the rings painted on as flush inlays on its face"""
    F.carve('plastic', V_TRIM, [F.cyl(8.0, -0.5, 0.5, segs=48, axis='y')],                  # (training-v2's flicker check: the rings
            [_ring_cut(4.97, 6.53), _ring_cut(0.0, 3.43)], bevel=0.3, segs=3, cut_bevel=0.0)   #  sit in grooves, 0.03 clear of the walls)
    def ring(r0, r1, col, y):
        th = 0.14 if r0 > 7 else 0.02
        prof = [(r0, -th), (r1, -th), (r1, th), (r0, th)]
        bm = bmesh.new()
        n = 48
        rings = []
        for i in range(n):
            a = 2 * math.pi * i / n
            rings.append([bm.verts.new((r * math.cos(a), y + yy, r * math.sin(a))) for (r, yy) in prof])
        for i in range(n):
            a_, b_ = rings[i], rings[(i + 1) % n]
            for k in range(4): bm.faces.new((a_[k], b_[k], b_[(k + 1) % 4], a_[(k + 1) % 4]))
        return F.bm_solid(bm)
    face = -0.52
    F.emit_all('plastic', V_TRIM, [ring(7.15, 7.95, V_TRIM, face - 0.12)])                 # a raised rim (critic r2: depth)
    F.emit_all('plastic', V_DARK, [ring(5.0, 6.5, V_DARK, -0.46), ring(1.8, 3.4, V_DARK, -0.46)])   # (fronts 0.03 behind the face plane)
    F.emit_all('plastic', V_AMBER, [F.cyl(1.77, -0.48, -0.42, segs=40, axis='y')])

# ------------------------------------------------------------------ tv_hoop (z 0 = the beam's underside; it hangs 1.3)
def hoop():
    """a grapple point: a chunky amber hoop hung flat under the beam from a square slate plate on four short lugs at the
    hoop itself (no hub, no spokes: the critic read hub + spokes as a burner). z 0 = the beam's underside"""
    R, r = 2.4, 0.42
    lugs = []
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        x, y = R * math.cos(a), R * math.sin(a)
        Ms = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, 'Z')                   # (local x: outward, local y: along the ring)
        lugs.append(F.box(-0.32, -0.45, -0.85, 0.32, 0.45, -0.2, M=Ms))                     # a strap down from the plate...
        lugs.append(F.box(-0.66, -0.45, -1.62, 0.66, 0.45, -0.85, M=Ms, bevel=0.18, segs=3))   # ...ending in a clamp round the tube (critic r3)
    F.fuse('plastic', V_SLATE2, [F.box(-2.9, -2.9, -0.4, 2.9, 2.9, 0.0)] + lugs, bevel=0.12, segs=3)
    bm = bmesh.new()
    n, m = 40, 12
    rings = []
    for i in range(n):
        a = 2 * math.pi * i / n
        c = Vector((R * math.cos(a), R * math.sin(a), -0.85)); out = Vector((math.cos(a), math.sin(a), 0))
        rings.append([bm.verts.new(c + (out * math.cos(2 * math.pi * k / m) + Vector((0, 0, 1)) * math.sin(2 * math.pi * k / m) * 1.2) * r) for k in range(m)])
    for i in range(n):
        a_, b_ = rings[i], rings[(i + 1) % n]
        for k in range(m): bm.faces.new((a_[k], b_[k], b_[(k + 1) % m], a_[(k + 1) % m]))
    F.emit_all('plastic', V_AMBER, [F.bm_solid(bm)])

BUILDS = (('tr_portal', portal_small), ('tr_portalBig', portal_big), ('tr_parapet', parapet), ('tr_post', post),
          ('tr_crown', crown), ('tr_desk', desk), ('tr_lamp', lamp), ('tv_cover', cover), ('tv_target', target), ('tv_hoop', hoop))

if __name__ == '__main__':
    reset()
    for name, fn in BUILDS:
        fn(); keep(name)
    export_all('training_props.glb')
