# ROOFTOP V3 (16 Nov 2026): v1's layout kept exactly, redressed to the design principles of 16 Nov.
# The owner: "rooftop v3 can it follow ther layout of v1 just updated with the new principles, loike the props but keep
# the layout the same yk what I mean I really like v2 too keep working on it".
#
# What this does: reads v1's collision as it stood (tools/roblox/rooftop3_v1.json: every Solid box of
# workspace.Map.Rooftop, the structure pass's DressSolid cover, the six pads) and dresses every box with new bevelled
# flat-colour meshes, plus look-only structure that keeps clear of where a player can stand (piers on the outside of
# parapets, frames round the penthouse glass, deep lintels, ceiling beams, the towers' facades). The collision itself
# is NOT made here: ServerStorage.PolishBackup.RooftopV3 copies it live from v1, so v3 plays exactly like v1.
# One Blender run writes one .glb (one upload, kit "rooftop3", models "r3_*") and RooftopV3Layout.luau (origin, lights).
#
# Coordinates: Roblox studs in v1's own frame (v1 stands round the world origin); the builder moves it all to ORIGIN.
# Piece names follow the kit rule "<model><n>__<kind>_<hex>" (kind plastic | neon | glass | water).
#
# run: blender -b --factory-startup -P tools/roblox/rooftop3_models.py -- <out_dir> [preview_dir]
import bpy, bmesh, sys, os, math, json
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rbxglb

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
FLAGS = [a for a in ARGS if a.startswith('--')]
ARGS = [a for a in ARGS if not a.startswith('--')]
OUT_DIR = ARGS[0] if ARGS else os.path.join(HERE, 'out_rooftop3')
PREVIEW = ARGS[1] if len(ARGS) > 1 else None
os.makedirs(OUT_DIR, exist_ok=True)
LUAU_OUT = os.path.normpath(os.path.join(HERE, '..', '..', 'roblox', 'studio-tools', 'RooftopV3Layout.luau'))

ORIGIN = (0, 0, -30000)  # far from v1 (0, 0, 0), the hub (z -10000) and v2 (z 18000); same Y, so v1's KillY holds
KILL_Y = -484.8
I4 = Matrix.Identity(4)
P = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # Roblox (x, y, z) -> Blender (x, -z, y)
def Tr(x, y, z): return Matrix.Translation((x, y, z))
def Ry(a): return Matrix.Rotation(a, 4, 'Y')
def Rx(a): return Matrix.Rotation(a, 4, 'X')
def Rz(a): return Matrix.Rotation(a, 4, 'Z')

DATA = json.load(open(os.path.join(HERE, 'rooftop3_v1.json')))
BX = {b['i']: b for b in DATA['boxes']}
DONE = set()

# ---------------------------------------------------------------- palette (v2's family: one quiet set of stones)
# (16 Nov, after the first look in Studio: Roblox's midday sun turned v2's values almost white on flat tops, so the
# floors are a clear mid grey and the walls a step down from v2's)
STONE, STONE2, TRIM = 'b4ada2', '999388', 'c9c3b8'     # walls, parapets / piers, steps, plant / copings, frames
SLATE, MID, DARK = '555b64', '8a8882', '474c54'          # copings, housings, plinths / plant / recesses
PAVE, PAVE2, APRON = '76726b', '67645e', '8e8981'        # spawn decks / runners, borders / the spawn apron
DECK, FLOORIN, FLOORUP = '8c867c', 'aca79d', 'b0aa9f'   # (round 3: the penthouse floors a lighter warm grey)    # the pool deck / penthouse ground floor / its upper floor
CEIL, BEAM = 'c9c3b8', 'aaa499'                          # ceilings and their beams
SAGE, SAGE2, BARK = '76866a', '687a5e', '8a7f70'         # planting (the one muted tone)
BODY, BODYG = 'a39a8c', '535c67'          # (round 2: warm mid stone, darker glass: the arena stands out of the city)                         # the towers: stone bands and piers / glass
GLASS, WATER, POOL = '9a968c', '7fb2b5', 'b3cbc7'   # (round 4: a light warm-grey glass: the centre reads solid)
FRAME = '6b717a'                                          # (round 4: window frames mid slate; near black inside before)        # smoked glass / water / the pool's lining
FAB, CUSH, CRATE = 'c2bbaf', 'aaa296', '8f8370'          # screens and upholstery / cushions / crates
AMBER, LAMP, WARM = 'b8913f', 'f4efe6', 'f2dcc0'         # the one accent / light panels / warm light panels
PINK, CYAN = 'e05cc4', '37d6ff'                          # attackers' band (west) / defenders' band (east) and pads
TEAM = {-1: 'd65bbd', 1: '2a93ad'}   # (round 3: matte, never glowing: the bright cyan glow means "pad" only)   # (round 2: the defenders' marks a deeper matte cyan; the pads keep the bright glow)
GROUT, BORDER = '55565a', '505257'
STRIPE = {-1: 'b463a0', 1: '45879a'}                     # (unused since 16 Nov: no colour on floors) the old floor stripes                      # the joints under the tiles / the band round each deck

PIECES = {}      # (model, 'kind_hex') -> [(bmesh, matrix in Roblox space)]
LIGHTS = []      # ('spot' | 'point', (x, y, z), (dx, dy, dz), brightness, range, angle, colour)

# ================================================================ primitives (all in Roblox space)
def bevel(bm, amount, segs=2, sharp=0.9):
    if amount <= 0: return
    edges = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > sharp]
    if edges:
        bmesh.ops.bevel(bm, geom=edges, offset=amount, offset_type='OFFSET', segments=segs, profile=0.5,
                        affect='EDGES', clamp_overlap=True)

def put(model, kind, col, bm, M=I4):
    PIECES.setdefault((model, kind + '_' + col), []).append((bm, M))

def B(model, col, x0, y0, z0, x1, y1, z1, bev=0.3, kind='plastic', segs=2, flat=False):
    sx, sy, sz = abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)
    if min(sx, sy, sz) < 1e-3: return
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    bevel(bm, min(bev, min(sx, sy, sz) * 0.42), segs)
    if flat:
        for e in bm.edges: e.smooth = False
    put(model, kind, col, bm, Tr((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))

def chamfer(model, col, x0, y0, z0, x1, y1, z1, ch=0.45):
    """a pier: the four upright edges cut at 45 degrees, the rest softly rounded"""
    sx, sy, sz = abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    up = [e for e in bm.edges if abs(e.verts[0].co.y - e.verts[1].co.y) > 1e-4]
    bmesh.ops.bevel(bm, geom=up, offset=min(ch, min(sx, sz) * 0.3), offset_type='OFFSET', segments=1, profile=0.5,
                    affect='EDGES', clamp_overlap=True)
    bevel(bm, 0.1, 1, sharp=0.6)
    put(model, 'plastic', col, bm, Tr((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))

def cyl(model, col, x, y0, z, r, h, segs=24, bev=0.2, kind='plastic', r2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r if r2 is None else r2, depth=h)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(-math.pi / 2, 4, 'X'))
    bevel(bm, min(bev, h * 0.42, r * 0.42))
    put(model, kind, col, bm, Tr(x, y0 + h / 2, z))

def lathe(model, col, prof, x, y, z, segs=28, kind='plastic'):
    """spin a profile [(r, y), ...] round the up axis (r 0 closes it)"""
    bm = bmesh.new()
    rings = []
    for r, h in prof:
        if r < 1e-5: rings.append([bm.verts.new((0, h, 0))])
        else: rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / segs), h, r * math.sin(2 * math.pi * i / segs))) for i in range(segs)])
    for a, b in zip(rings, rings[1:]):
        for i in range(segs):
            j = (i + 1) % segs
            if len(a) > 1 and len(b) > 1: bm.faces.new((a[i], a[j], b[j], b[i]))
            elif len(a) > 1: bm.faces.new((a[i], a[j], b[0]))
            elif len(b) > 1: bm.faces.new((a[0], b[j], b[i]))
    if len(rings[0]) > 1: bm.faces.new(rings[0][::-1])
    if len(rings[-1]) > 1: bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    put(model, kind, col, bm, Tr(x, y, z))

def ring(model, col, cx, y0, y1, cz, r0, r1, segs=40):
    """a flat ring (inner radius r0, outer r1) from y0 to y1"""
    bm = bmesh.new()
    vs = []
    for k in range(segs):
        a = 2 * math.pi * k / segs
        ca, sa = math.cos(a), math.sin(a)
        vs.append([bm.verts.new((r * ca, y, r * sa)) for (r, y) in ((r0, y0), (r1, y0), (r1, y1), (r0, y1))])
    for k in range(segs):
        a, b = vs[k], vs[(k + 1) % segs]
        for j in range(4):
            bm.faces.new((a[j], a[(j + 1) % 4], b[(j + 1) % 4], b[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    put(model, 'plastic', col, bm, Tr(cx, 0, cz))

def blob(model, col, x, y, z, r, sy=0.7, sub=2):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    bmesh.ops.scale(bm, vec=(1, sy, 1), verts=bm.verts)
    put(model, 'plastic', col, bm, Tr(x, y, z))

def poly(model, col, pts, y0, y1, bev=0.1, kind='plastic', segs=1):
    """a flat outline [(x, z), ...] stood up from y0 to y1"""
    bm = bmesh.new()
    a = [bm.verts.new((x, y0, z)) for x, z in pts]
    b = [bm.verts.new((x, y1, z)) for x, z in pts]
    bm.faces.new(a); bm.faces.new(b)
    n = len(a)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bevel(bm, bev, segs)
    put(model, kind, col, bm)

def light(kind, x, y, z, d=(0, -1, 0), b=1.2, rng=16, ang=0, col='fff1df'):
    LIGHTS.append((kind, (x, y, z), d, b, rng, ang, col))

def bb(i):
    """the bounds of v1's box i (and mark it dressed)"""
    b = BX[i]; DONE.add(i)
    c, s = b['c'], b['s']
    return (c[0] - s[0] / 2, c[1] - s[1] / 2, c[2] - s[2] / 2, c[0] + s[0] / 2, c[1] + s[1] / 2, c[2] + s[2] / 2)

def dbb(d):
    c, s = d['c'], d['s']
    return (c[0] - s[0] / 2, c[1] - s[1] / 2, c[2] - s[2] / 2, c[0] + s[0] / 2, c[1] + s[1] / 2, c[2] + s[2] / 2)

def tiles(m, x0, x1, z0, z1, top, colf, grid=8.0, thick=0.5, holes=(), offx=0.0, offz=0.0, cut=None, gap=0.055):
    """big flat paving slabs with dark joints between them (round 2: plain boxes over a grout slab; bevelled tiles
    showed light and dark spikes where four corners met). cut: a rectangle (x0, x1, z0, z1) cut out of the floor"""
    if cut:
        c0, c1, d0, d1 = cut
        for (a0, a1, b0, b1) in ((x0, x1, z0, d0), (x0, x1, d1, z1), (x0, c0, d0, d1), (c1, x1, d0, d1)):
            if a1 - a0 > 0.05 and b1 - b0 > 0.05: B(m, GROUT, a0, top - thick, b0, a1, top - 0.035, b1, bev=0.0)
    else:
        B(m, GROUT, x0, top - thick, z0, x1, top - 0.035, z1, bev=0.0)
    gx = math.floor((x0 - offx) / grid) * grid + offx
    while gx < x1 - 1e-6:
        gz = math.floor((z0 - offz) / grid) * grid + offz
        while gz < z1 - 1e-6:
            a0, a1, b0, b1 = max(gx, x0), min(gx + grid, x1), max(gz, z0), min(gz + grid, z1)
            cells = [(a0, a1, b0, b1)]
            if cut:
                c0, c1, d0, d1 = cut
                if not (c1 <= a0 or c0 >= a1 or d1 <= b0 or d0 >= b1):
                    cells = []
                    if b0 < d0: cells.append((a0, a1, b0, d0))
                    if d1 < b1: cells.append((a0, a1, d1, b1))
                    if a0 < c0: cells.append((a0, c0, max(b0, d0), min(b1, d1)))
                    if c1 < a1: cells.append((c1, a1, max(b0, d0), min(b1, d1)))
            for (p0, p1, q0, q1) in cells:
                if p1 - p0 < 0.2 or q1 - q0 < 0.2: continue
                cx, cz = (p0 + p1) / 2, (q0 + q1) / 2
                if any(h[0] <= cx <= h[1] and h[2] <= cz <= h[3] for h in holes): continue
                g0 = gap if p0 > x0 + 1e-6 else 0.0
                g1 = gap if p1 < x1 - 1e-6 else 0.0
                h0 = gap if q0 > z0 + 1e-6 else 0.0
                h1 = gap if q1 < z1 - 1e-6 else 0.0
                B(m, colf(cx, cz), p0 + g0, top - 0.4, q0 + h0, p1 - g1, top, q1 - h1, bev=0.0, flat=True)
            gz += grid
        gx += grid

def _slab_z(pts, z0, z1, bev=0.15):
    """an outline [(x, y), ...] drawn along the arena and made z0..z1 deep"""
    bm = bmesh.new()
    a = [bm.verts.new((x, y, z0)) for x, y in pts]
    b = [bm.verts.new((x, y, z1)) for x, y in pts]
    bm.faces.new(a); bm.faces.new(b)
    n = len(a)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bevel(bm, bev, 2)
    return bm

def _slab_y(pts, y0, y1):
    """a flat outline [(x, z), ...] from y0 to y1, no bevel (floor inlays)"""
    bm = bmesh.new()
    a = [bm.verts.new((x, y0, z)) for x, z in pts]
    b = [bm.verts.new((x, y1, z)) for x, z in pts]
    bm.faces.new(a); bm.faces.new(b)
    n = len(a)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm

def _slab_x(pts, x0, x1, bev=0.15):
    """an outline [(z, y), ...] drawn across the arena and made x0..x1 deep"""
    bm = bmesh.new()
    a = [bm.verts.new((x0, y, z)) for z, y in pts]
    b = [bm.verts.new((x1, y, z)) for z, y in pts]
    bm.faces.new(a); bm.faces.new(b)
    n = len(a)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bevel(bm, bev, 2)
    return bm

# a stroke font for signs (our own name): bars on a 2 x 4 grid, one list per letter
FONT = {
    'A': [(0, 0, 0, 4), (2, 0, 2, 4), (0, 4, 2, 4), (0, 2, 2, 2)], 'E': [(0, 0, 0, 4), (0, 4, 2, 4), (0, 2, 1.6, 2), (0, 0, 2, 0)],
    'F': [(0, 0, 0, 4), (0, 4, 2, 4), (0, 2, 1.6, 2)], 'H': [(0, 0, 0, 4), (2, 0, 2, 4), (0, 2, 2, 2)],
    'I': [(1, 0, 1, 4), (0.3, 4, 1.7, 4), (0.3, 0, 1.7, 0)], 'J': [(2, 0, 2, 4), (0.8, 4, 2, 4), (0, 0, 2, 0), (0, 0, 0, 1.3)],
    'K': [(0, 0, 0, 4), (0, 2, 2, 4), (0.6, 2.6, 2, 0)], 'N': [(0, 0, 0, 4), (2, 0, 2, 4), (0, 4, 2, 0)],
    'O': [(0, 0, 0, 4), (2, 0, 2, 4), (0, 4, 2, 4), (0, 0, 2, 0)], 'P': [(0, 0, 0, 4), (0, 4, 2, 4), (2, 4, 2, 2), (0, 2, 2, 2)],
    'R': [(0, 0, 0, 4), (0, 4, 1.7, 4), (2, 3.8, 2, 2.5), (0, 2.3, 1.7, 2.3), (0.9, 2.3, 2.2, 0)], 'S': [(0, 4, 2, 4), (0, 4, 0, 2), (0, 2, 2, 2), (2, 2, 2, 0), (0, 0, 2, 0)],
    'T': [(1, 0, 1, 4), (0, 4, 2, 4)], 'U': [(0, 0, 0, 4), (2, 0, 2, 4), (0, 0, 2, 0)],
}
def sign_text(m, col, text, x0, y0, z, sc, face=1, depth=0.3, kind='neon', t=0.55, adv=3.0):
    """letters in the plane z (facing +z when face 1: read along +x), lower-left corner at (x0, y0), sc studs per unit.
    (critic r3: "the ends of the diagonal strokes are square boxes poking past the letter line; a nub at the R's leg join")
    a diagonal runs only to the middle of the stroke it joins (no overrun there); a free end overruns and is cut flat on
    the letter's cap or base line"""
    def on_stroke(p, strokes, skip):
        for (a0, b0, a1, b1) in strokes:
            if (a0, b0, a1, b1) == skip: continue
            dx, dy = a1 - a0, b1 - b0
            ll = dx * dx + dy * dy
            f = 0.0 if ll < 1e-9 else max(0.0, min(1.0, ((p[0] - a0) * dx + (p[1] - b0) * dy) / ll))
            if math.hypot(a0 + dx * f - p[0], b0 + dy * f - p[1]) < 0.05: return True
        return False
    for k, ch in enumerate(text):
        if ch == ' ': continue
        ox = x0 + k * adv * sc if face > 0 else x0 - k * adv * sc
        strokes = FONT[ch]
        vt = y0 + max(max(s_[1], s_[3]) for s_ in strokes) * sc + t * sc / 2
        vb = y0 + min(min(s_[1], s_[3]) for s_ in strokes) * sc - t * sc / 2
        for st in strokes:
            (u0, v0, u1, v1) = st
            diag = abs(u1 - u0) > 1e-6 and abs(v1 - v0) > 1e-6
            ln = math.hypot(u1 - u0, v1 - v0) * sc
            if diag:
                o0 = 0.0 if on_stroke((u0, v0), strokes, st) else t * sc / 2
                o1 = 0.0 if on_stroke((u1, v1), strokes, st) else t * sc / 2
            else:
                o0 = o1 = t * sc / 2
            a = math.atan2(v1 - v0, (u1 - u0) * face)
            cxl = ox + face * (u0 + u1) / 2 * sc + math.cos(a) * (o1 - o0) / 2
            cyl_ = y0 + (v0 + v1) / 2 * sc + math.sin(a) * (o1 - o0) / 2
            bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
            bmesh.ops.scale(bm, vec=(ln + o0 + o1, t * sc, depth), verts=bm.verts)
            bevel(bm, min(0.06, t * sc * 0.3), 1)
            Mx = Tr(cxl, cyl_, z + face * depth / 2) @ Rz(a)
            if not diag:
                put(m, kind, col, bm, Mx); continue
            bmesh.ops.transform(bm, matrix=Mx, verts=bm.verts)
            for (co, no) in (((0.0, vt, 0.0), (0.0, 1.0, 0.0)), ((0.0, vb, 0.0), (0.0, -1.0, 0.0))):
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=True)
                bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            put(m, kind, col, bm)

def louvre_z(m, x0, x1, y0, y1, z, face, n=5):
    """a louvred grille set in a slate frame on a face at z (looking +z when face 1): the frame stands 0.14 proud, the
    blades sit inside it on a dark back (batch 4: not bars stuck across the face)"""
    zi, zo = z - face * 0.1, z + face * 0.14
    fz(m, SLATE, [fb(x0, y0, zi, x1, y1, zo)], cuts=[fb(x0 + 0.22, y0 + 0.22, zi + face * 0.04, x1 - 0.22, y1 - 0.22, zo + face * 0.5)], bevel=0.05, segs=2, angle=40)
    fall(m, DARK, [fb(x0 + 0.2, y0 + 0.2, zi, x1 - 0.2, y1 - 0.2, zi + face * 0.06)])
    bl = []
    for k in range(n):
        yy = y0 + 0.22 + (y1 - y0 - 0.44) * (k + 0.5) / n
        bl.append(fb(-(x1 - x0) / 2 + 0.24, -0.16, -0.03, (x1 - x0) / 2 - 0.24, 0.16, 0.03, M=Tr((x0 + x1) / 2, yy, z + face * 0.04) @ Rx(face * -0.6)))
    fall(m, MID, bl)

def louvre_x(m, z0, z1, y0, y1, x, face, n=5):
    xi, xo = x - face * 0.1, x + face * 0.14
    fz(m, SLATE, [fb(xi, y0, z0, xo, y1, z1)], cuts=[fb(xi + face * 0.04, y0 + 0.22, z0 + 0.22, xo + face * 0.5, y1 - 0.22, z1 - 0.22)], bevel=0.05, segs=2, angle=40)
    fall(m, DARK, [fb(xi, y0 + 0.2, z0 + 0.2, xi + face * 0.06, y1 - 0.2, z1 - 0.2)])
    bl = []
    for k in range(n):
        yy = y0 + 0.22 + (y1 - y0 - 0.44) * (k + 0.5) / n
        bl.append(fb(-0.03, -0.16, -(z1 - z0) / 2 + 0.24, 0.03, 0.16, (z1 - z0) / 2 - 0.24, M=Tr(x + face * 0.04, yy, (z0 + z1) / 2) @ Rz(face * 0.6)))
    fall(m, MID, bl)

def fan_top(m, x, y0, z, r):
    """a fan unit on a roof: ONE turned housing with its throat, a dark well, the hub and two blades down in it"""
    fz(m, STONE2, [flathe([(0.0, 0.0), (r, 0.0), (r, 0.5), (r - 0.12, 0.7), (r - 0.4, 0.7), (r - 0.4, 0.2), (0.0, 0.2)], x, y0, z, segs=32)], bevel=0.05, segs=2, angle=40)
    fall(m, DARK, [fc(x, y0 + 0.18, z, r - 0.42, 0.06, segs=32)])
    hub = [flathe([(0.0, 0.0), (0.55, 0.0), (0.55, 0.25), (0.3, 0.45), (0.0, 0.48)], x, y0 + 0.22, z, segs=16)]
    for a in (math.pi / 4, 3 * math.pi / 4):
        hub.append(fb(-(r - 0.55), -0.05, -0.3, r - 0.55, 0.05, 0.3, M=Tr(x, y0 + 0.4, z) @ Ry(a) @ Rx(0.35)))
    fz(m, MID, hub, bevel=0.03, segs=1, angle=40)

def wall_lamp(m, x, y, z, face, warm=True, b=1.0, rng=14):
    """a chunky slate housing with a white panel facing (dx, dz), a real light in front"""
    dx, dz = face
    if abs(dx) > 0.5:
        B(m, SLATE, x - (0.8 if dx < 0 else 0), y - 0.55, z - 1.1, x + (0.8 if dx > 0 else 0), y + 0.55, z + 1.1, bev=0.2)
        px = x + dx * 0.82
        B(m, WARM if warm else LAMP, px - 0.1, y - 0.33, z - 0.85, px + 0.1, y + 0.33, z + 0.85, bev=0.05, kind='neon')
    else:
        B(m, SLATE, x - 1.1, y - 0.55, z - (0.8 if dz < 0 else 0), x + 1.1, y + 0.55, z + (0.8 if dz > 0 else 0), bev=0.2)
        pz = z + dz * 0.82
        B(m, WARM if warm else LAMP, x - 0.85, y - 0.33, pz - 0.1, x + 0.85, y + 0.33, pz + 0.1, bev=0.05, kind='neon')
    light('point', x + dx * 1.6, y, z + dz * 1.6, (dx, 0, dz), b, rng, 0, WARM if warm else 'fff1df')

def ceiling_panel(m, x, y, z, w=3.0, d=3.0, b=1.1, rng=16, ang=70, warm=False):
    B(m, SLATE, x - w / 2 - 0.3, y - 0.3, z - d / 2 - 0.3, x + w / 2 + 0.3, y + 0.1, z + d / 2 + 0.3, bev=0.1)
    B(m, WARM if warm else LAMP, x - w / 2, y - 0.4, z - d / 2, x + w / 2, y - 0.22, z + d / 2, bev=0.05, kind='neon')
    light('spot', x, y - 0.6, z, (0, -1, 0), b, rng, ang, 'fff6ec' if warm else 'fff8f0')

def low_wall(m, x0, y0, z0, x1, y1, z1, col=STONE, cop=SLATE, grow=0.2):
    """a chest-high wall on a thin box: a little thicker than its hit box, a slate coping"""
    if (x1 - x0) < (z1 - z0): x0 -= grow; x1 += grow
    else: z0 -= grow; z1 += grow
    B(m, col, x0, y0, z0, x1, y1 - 0.42, z1, bev=0.18)
    B(m, cop, x0 - 0.12, y1 - 0.48, z0 - 0.12, x1 + 0.12, y1 + 0.04, z1 + 0.12, bev=0.14)

# ---------------------------------------------------------------- one-piece bodies (3 Dec 2026, the prop audit batch 4; the
# owner: "it looks ugly when you can tell they're like 3 different pieces"): fusekit's closed bodies, handed to put()
import fusekit as F
from hotel_props import _tube, _frond
# (4 Dec 2026, the owner's foliage sweep: "replace all the hedges and shrubs with our new foliage plan") leaf-card bushes
# from tools/roblox/onepiece.py, their pieces put into THIS kit's PIECES; kind 'leaf' (RooftopV3.import lays the atlas on)
import onepiece as OP
OP.K.put = lambda model, kind, col, bm, M=I4: put(model, kind, col, bm, M)
PLANT_TINT = 'dfe3d6'
def leaf_bush(m, x, y, z, r, seed, n=12, ry=0.7):
    OP.leaf_bush_light(m, x, y, z, r, seed=seed, n=n, core=SAGE2, ry=ry, segs=10, tint=PLANT_TINT)
UP = Matrix.Rotation(-math.pi / 2, 4, 'X')                 # (fusekit's lathes turn round z; up here is y)
def fz(m, col, solids, cuts=(), bevel=0.15, segs=3, mode='after', angle=30, kind='plastic'):
    put(m, kind, col, F.fuse(kind, col, solids, cuts=cuts, bevel=bevel, segs=segs, angle=angle, mode=mode, emit=False))
def fcarve(m, col, solids, cuts, bevel=0.2, segs=3, cut_bevel=0.04, cuts1=(), kind='plastic'):
    bm = F.fuse(kind, col, solids, cuts=cuts1, bevel=bevel, segs=segs, emit=False)
    put(m, kind, col, F.fuse(kind, col, [F.bm_solid(bm)], cuts=cuts, bevel=cut_bevel, segs=2, angle=60, clamp=True, emit=False))
def fall(m, col, solids, kind='plastic'):
    for o in solids:
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        d = o.data; bpy.data.objects.remove(o, do_unlink=True)
        if d.users == 0: bpy.data.meshes.remove(d)
        put(m, kind, col, bm)
def fb(x0, y0, z0, x1, y1, z1, bev=0.0, M=None):
    return F.box(min(x0, x1), min(y0, y1), min(z0, z1), max(x0, x1), max(y0, y1), max(z0, z1), M=M if M is not None else I4, bevel=bev, segs=2)
def fc(x, y0, z, r, h, segs=24, r2=None):
    return F.cyl(r, y0, y0 + h, segs=segs, axis='y', r2=r2, M=Tr(x, 0, z))
def flathe(prof, x, y, z, segs=28):
    return F.lathe_solid(prof, segs=segs, M=Tr(x, y, z) @ UP)
def fsq(prof, x, y, z):
    """a square-section turned body: prof [(half width, height)] bottom to top, faces square to x and z"""
    return F.sq_lathe(prof, M=Tr(x, y, z) @ UP)
def xform(o, M):
    o.data.transform(M); return o
def lantern(m, cx, y0, cz, hw, h, glass=None):
    """a lantern head: ONE slate frame (a base, four corner posts, a hipped cap) with the warm glass inside it"""
    parts = [fsq([(0.0, 0.0), (hw + 0.12, 0.0), (hw + 0.12, 0.22), (hw, 0.3), (0.0, 0.3)], cx, y0, cz),
             fsq([(0.0, 0.0), (hw + 0.14, 0.0), (hw + 0.14, 0.16), (hw * 0.45, 0.55), (0.0, 0.6)], cx, y0 + h - 0.3, cz)]
    for (sx, sz) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        parts.append(fb(cx + sx * hw - 0.1, y0 + 0.2, cz + sz * hw - 0.1, cx + sx * hw + 0.1, y0 + h - 0.2, cz + sz * hw + 0.1))
    fz(m, SLATE, parts, bevel=0.05, segs=2, angle=40)
    fall(m, glass or WARM, [fb(cx - hw + 0.08, y0 + 0.28, cz - hw + 0.08, cx + hw - 0.08, y0 + h - 0.28, cz + hw - 0.08, bev=0.04)], kind='neon')

# ================================================================ the towers under it all (look only)
def facade(m, x0, x1, z0, z1, top, bottom=-470.0, pier_top=None, step=13.5, faces='nsew', skip=(), skipfaces='ew', solid=24.0):
    """a tower's outside: glass between stone floor bands, stone piers that run up through the parapet. round 3: the
    top `solid` studs are solid warm stone over a slate string course (the arena's towers stand out of the city's glass)"""
    B(m, BODYG, x0 + 0.5, bottom, z0 + 0.5, x1 - 0.5, top - solid, z1 - 0.5, bev=0.0)
    B(m, BODY, x0 + 0.15, top - solid, z0 + 0.15, x1 - 0.15, top, z1 - 0.15, bev=0.2)
    B(m, SLATE, x0 - 0.2, top - solid - 1.2, z0 - 0.2, x1 + 0.2, top - solid, z1 + 0.2, bev=0.15)
    y = top - solid - 3.0
    while y > bottom:
        B(m, BODY, x0, y - 1.3, z0, x1, y, z1, bev=0.2)
        y -= 12.0
    pt = top if pier_top is None else pier_top
    for (a0, a1, fixed, axis, f) in ((x0, x1, z0, 'x', 'n'), (x0, x1, z1, 'x', 's'), (z0, z1, x0, 'z', 'w'), (z0, z1, x1, 'z', 'e')):
        if f not in faces: continue
        n = max(2, round((a1 - a0) / step))
        out = -1 if f in 'nw' else 1
        for k in range(n + 1):
            v = a0 + (a1 - a0) * k / n
            v = min(max(v, a0 + 0.8), a1 - 0.8)
            if f in skipfaces and any(k0 - 0.9 <= v <= k1 + 0.9 for (k0, k1) in skip): continue
            f0, f1 = fixed + out * 0.25, fixed + out * 1.75
            if axis == 'x': chamfer(m, BODY, v - 1.1, bottom, min(f0, f1), v + 1.1, pt, max(f0, f1), ch=0.4)
            else: chamfer(m, BODY, min(f0, f1), bottom, v - 1.1, max(f0, f1), pt, v + 1.1, ch=0.4)

GAPS = ((-49.0, -35.0), (-20.5, -6.5), (33.5, 47.5))   # where the bridge and the stairs meet the towers' inner faces
def towers():
    m = 'r3_towers'
    for s in (-1, 1):
        x0, x1 = (-174.0, -90.0) if s < 0 else (90.0, 174.0)
        bb(4 if s < 0 else 136)
        facade(m, x0, x1, -54.0, 54.0, -1.5, pier_top=2.45, skip=GAPS, skipfaces='e' if s < 0 else 'w')
        # the roof slab's edge: a stone cornice band (the slab overhangs the body by 1.2)
        for (a0, b0, a1, b1) in ((x0 - 1.2, -55.2, x1 + 1.2, -54.0), (x0 - 1.2, 54.0, x1 + 1.2, 55.2), (x0 - 1.2, -55.2, x0, 55.2), (x1, -55.2, x1 + 1.2, 55.2)):
            B(m, SLATE, a0, -4.2, b0, a1, -1.5, b1, bev=0.2)
            B(m, STONE, a0, -1.5, b0, a1, -0.05, b1, bev=0.12)
    for i in (157, 158, 118, 172, 97): bb(i)
    facade(m, -66.0, 66.0, -84.0, 84.0, -13.5, pier_top=-9.55, skip=GAPS)
    for (a0, b0, a1, b1) in ((-67.2, -85.2, 67.2, -84.0), (-67.2, 84.0, 67.2, 85.2), (-67.2, -85.2, -66.0, 85.2), (66.0, -85.2, 67.2, 85.2)):
        B(m, SLATE, a0, -16.2, b0, a1, -13.5, b1, bev=0.2)
        B(m, STONE, a0, -13.5, b0, a1, -12.05, b1, bev=0.12)

# ================================================================ floors
def spawn_deck_colour(s):
    def f(x, z):
        ax = abs(x)
        if ax > 174.0 - 6.0 or abs(z) > 54.0 - 6.0 or ax < 89.0 + 6.0: return BORDER         # the band round the deck
        if 135.0 <= ax <= 166.0 and abs(z) <= 17.0: return APRON                              # the team's apron
        if ax < 108.0 and (abs(z + 13.5) < 6.0 or abs(z - 40.5) < 6.0 or abs(z + 42.0) < 6.0): return PAVE2  # runners
        return PAVE
    return f

def floors():
    for s in (-1, 1):
        bb(1 if s < 0 else 132)
        x0, x1 = (-175.2, -88.8) if s < 0 else (88.8, 175.2)
        tiles('r3_deck%s' % ('W' if s < 0 else 'E'), x0, x1, -55.2, 55.2, 0.0, spawn_deck_colour(s), grid=8.0)
        m = 'r3_deck%s' % ('W' if s < 0 else 'E')
        a0, a1 = (-166.0, -135.0) if s < 0 else (135.0, 166.0)
        for (p0, q0, p1, q1) in ((a0, -18.6, a1, -17.0), (a0, 17.0, a1, 18.6), (a0, -17.0, a0 + 1.6, 17.0), (a1 - 1.6, -17.0, a1, 17.0)):
            B(m, SLATE, p0, -0.1, q0, p1, 0.03, q1, bev=0.04, flat=True)
        # (round 3) a landing in front of the spawn house's door, framed in slate
        l0, l1 = (-135.0, -126.7) if s < 0 else (126.7, 135.0)
        for (p0, q0, p1, q1) in ((l0, -7.0, l1, -5.8), (l0, 5.8, l1, 7.0)):
            B(m, SLATE, p0, -0.1, q0, p1, 0.03, q1, bev=0.04, flat=True)
        B(m, '6c6a65', l0, -0.1, -5.8, l1, 0.02, 5.8, bev=0.0, flat=True)            # (round 4) a darker landing, two big tiles
        B(m, GROUT, l0, -0.1, -0.06, l1, 0.025, 0.06, bev=0.0, flat=True)
        # (16 Nov, the owner: "remove he colored marks on the floor for rooftop, inhub its okay but not on matches") no
        # team stripe or chevron on the floor any more: no colour on any walkable floor, only the floor's own greys.
        # The team colour stays on the spawn house (the lintel panel, the beacon), not underfoot
        for zz in (-17.8, 17.8):                         # light strips set flush into the apron's long border
            xx = a0 + 3.0                             # (critic r2: "lane lines") short inset deck lights, warm-white
            while xx + 1.4 <= a1 - 2.0:
                B(m, WARM, xx, -0.05, zz - 0.18, xx + 1.4, 0.03, zz + 0.18, bev=0.02, kind='neon', flat=True)
                xx += 6.0
    # the middle roof (the pool deck, the penthouse's sides, the service roof to the north)
    for i in (43, 62, 66, 114): bb(i)
    def mid(x, z):
        if abs(x) > 66.0 - 6.0 or abs(z) > 84.0 - 6.0: return BORDER
        if z > 18.6: return DECK
        if z < -30.6: return PAVE2
        return PAVE
    tiles('r3_deckM', -67.2, 67.2, -85.2, 85.2, -12.0, mid, grid=8.0, holes=((-30.0, 30.0, -30.0, 18.0),), cut=(-22.8, 22.8, 37.2, 64.8))
    # the pool's coping (v1's four tile strips) and its lining, its water
    # KEEP AS IS (the owner, 16 Nov 2026: "keep the amazing water look"): the TRIM coping, the pale POOL lining, the six
    # lamp strips under the water and the point light below are part of how the water reads. The water itself is the
    # game's terrain water, its settings pinned in HubLook.looks.rooftop_v3.Terrain
    for i in (170, 171, 175, 387):
        x0, y0, z0, x1, y1, z1 = bb(i)
        B('r3_pool', TRIM, x0, -12.4, z0, x1, y1, z1, bev=0.18)
    for i in (337, 340, 355, 361, 117):
        x0, y0, z0, x1, y1, z1 = bb(i)
        B('r3_pool', POOL, x0, y0, z0, x1, y1 - 0.4 if i != 117 else y1, z1, bev=0.05)
    for zz in (44.0, 51.0, 58.0):                 # a soft glow under the water at the long sides
        for xx in (-20.7, 20.7):
            B('r3_pool', LAMP, xx - 0.12, -15.2, zz - 1.0, xx + 0.12, -14.6, zz + 1.0, bev=0.05, kind='neon')
    light('point', 0, -14.5, 51.0, (0, 1, 0), 0.8, 18, 0, 'dff4f2')

# ================================================================ parapets
SPAWN_PAR = (13, 70, 73, 416, 79, 349, 77, 102, 124, 126, 351, 358, 365, 366)
MID_PAR = (28, 123, 33, 36, 38, 57, 61, 63)
def parapets():
    for i in SPAWN_PAR + MID_PAR:
        x0, y0, z0, x1, y1, z1 = bb(i)
        m = 'r3_par' + ('M' if i in MID_PAR else ('W' if x0 < 0 else 'E'))
        # 0.25 thicker toward the drop (nobody stands there), a slate coping that overhangs both faces
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        roofx = 0.0 if i in MID_PAR else (-132.0 if cx < 0 else 132.0)
        if (x1 - x0) < (z1 - z0):
            if cx < roofx: x0 -= 0.25
            else: x1 += 0.25
        else:
            if cz < 0: z0 -= 0.25
            else: z1 += 0.25
        B(m, STONE, x0, y0, z0, x1, y1 - 0.45, z1, bev=0.2)
        B(m, SLATE, x0 - 0.18, y1 - 0.5, z0 - 0.18, x1 + 0.18, y1 + 0.06, z1 + 0.18, bev=0.15)
    # corner lanterns on the spawn roofs' outer corners (on the coping, light thrown inward)
    for s in (-1, 1):
        for zz in (-54.6, 54.6):
            x = s * 174.6
            m = 'r3_parW' if s < 0 else 'r3_parE'
            B(m, SLATE, x - 0.9, 3.0, zz - 0.9, x + 0.9, 3.5, zz + 0.9, bev=0.15)
            B(m, WARM, x - 0.55, 3.5, zz - 0.55, x + 0.55, 4.6, zz + 0.55, bev=0.15, kind='neon')
            B(m, SLATE, x - 0.8, 4.6, zz - 0.8, x + 0.8, 5.0, zz + 0.8, bev=0.15)
            light('point', x - s * 1.5, 4.2, zz - math.copysign(1.5, zz), (0, 0, 0), 0.9, 16, 0, WARM)

# ================================================================ the stairs down to the middle roof, the bridge
STEPS = (17, 35, 42, 52, 67, 107, 139, 145, 184, 189, 207, 208, 210, 211, 213, 216, 217, 222, 223, 226, 227, 231,
         232, 237, 238, 240, 252, 256, 258, 262, 263, 266, 267, 269, 316, 49)
def stairs():
    m = 'r3_stairs'
    for i in STEPS:
        x0, y0, z0, x1, y1, z1 = bb(i)
        lo = 1 if x0 < 0 else -1                       # the nosing overhangs toward the low side (the middle)
        B(m, STONE2, x0 + 0.02, y0, z0 + 0.3, x1 - 0.02, y1 - 0.3, z1 - 0.3, bev=0.05, segs=1, flat=True)
        B(m, STONE2, x0 - (0.1 if lo < 0 else 0), y1 - 0.3, z0 + 0.3, x1 + (0.1 if lo > 0 else 0), y1, z1 - 0.3, bev=0.08, segs=1)
    rails = {}
    for b in DATA['boxes']:
        if b['n'] == 'metal' and abs(b['s'][0] - 2.4) < 0.01 and abs(b['s'][2] - 0.3) < 0.01 and 66 < abs(b['c'][0]) < 89:
            bb(b['i'])
            rails.setdefault((b['c'][0] < 0, round(b['c'][2], 1)), []).append(b)
    # (round 2: the stepped balustrade pieces read as many thin navy edges) one chamfered side wall per flight side,
    # its top a straight slope through v1's rail tops, a slate coping along it
    for (west, zc), rs in rails.items():
        rs.sort(key=lambda b: b['c'][0])
        xa, ta = rs[0]['c'][0], rs[0]['c'][1] + rs[0]['s'][1] / 2
        xb, tb = rs[-1]['c'][0], rs[-1]['c'][1] + rs[-1]['s'][1] / 2
        k = (tb - ta) / (xb - xa)
        e0, e1 = (-88.8, -67.2) if west else (67.2, 88.8)
        t0, t1 = ta + (e0 - xa) * k, ta + (e1 - xa) * k
        z0, z1 = zc - 0.35, zc + 0.35
        put(m, 'plastic', STONE, _slab_z([(e0, -15.0), (e1, -15.0), (e1, t1 - 0.4), (e0, t0 - 0.4)], z0, z1, 0.15))
        put(m, 'plastic', SLATE, _slab_z([(e0, t0 - 0.45), (e1, t1 - 0.45), (e1, t1 + 0.1), (e0, t0 + 0.1)], z0 - 0.15, z1 + 0.15, 0.12))
    for s_ in (-1, 1):                                  # a deck beam under each flight (it stands on y -12 over the gap)
        for zc in (-13.5, 40.5):
            x0, x1 = (-88.8, -67.2) if s_ < 0 else (67.2, 88.8)
            B(m, STONE2, x0, -15.0, zc - 6.0, x1, -12.0, zc + 6.0, bev=0.2)

BRIDGE_RAIL = (147, 251, 234, 254, 140, 137, 241)
def bridge():
    m = 'r3_bridge'
    x0, y0, z0, x1, y1, z1 = bb(259)
    tiles(m, x0, x1, z0, z1, 0.0, lambda x, z: PAVE if abs(z + 42.0) < 3.0 else PAVE2, grid=6.0, offz=0.0)
    for zz in (z0, z1):                               # slate fascia beams along both edges
        B(m, SLATE, x0, -2.6, zz - 0.35, x1, -0.45, zz + 0.35, bev=0.15)
    xx = -84.0                                        # ribs under the deck every 8
    while xx <= 84.0:
        B(m, BEAM, xx - 0.6, -2.4, z0 + 0.3, xx + 0.6, -1.2, z1 - 0.3, bev=0.15)
        xx += 8.0
    B(m, STONE2, x0, -1.5, z0 + 0.3, x1, -1.2, z1 - 0.3, bev=0.05)
    nl = 0
    for i in BRIDGE_RAIL:
        bx0, by0, bz0, bx1, by1, bz1 = bb(i)
        bx0, bx1 = max(bx0, -87.6), min(bx1, 87.6)    # (critic r3: the wall and its coping end inside the gate pillar)
        low_wall(m, bx0, by0, bz0, bx1, by1, bz1, grow=0.25)
        n = max(1, round((bx1 - bx0) / 12.0))
        for k in range(n + 1):                        # pier-caps along each run (round 2: "no piers, no lights")
            ex = min(max(bx0 + (bx1 - bx0) * k / n, bx0 + 0.6), bx1 - 0.6)
            cz_ = (bz0 + bz1) / 2
            if abs(ex) > 85.0: continue                   # (no pier pressed against a gate pillar)
            fz(m, STONE2, [fsq([(0.0, 0.0), (0.62, 0.0), (0.62, by1 - by0 + 0.04), (0.5, by1 - by0 + 0.2), (0.0, by1 - by0 + 0.24)], ex, by0, cz_)], bevel=0.08, segs=2, angle=35)   # (batch 4: one pier, its top just over the coping)
            if k % 2 == 0 and abs(ex) < 86.0:
                lantern(m, ex, by1 + 0.18, cz_, 0.42, 1.25)
                if nl < 8 and k % 4 == 0:
                    light('point', ex, by1 + 1.0, (bz0 + bz1) / 2 + (2.0 if bz0 > -42 else -2.0), (0, 0, 0), 0.7, 12, 0, WARM); nl += 1
    # a gateway at each end of the bridge, on axis with the lane (look only; its lintel is above a jump)
    for ex in (-87.6, 87.6):                          # (critic r2: "a rail stub over the cap, bumpers glued to the feet")
        gate, cuts = [fb(ex - 1.0, 11.5, -49.0, ex + 1.0, 13.4, -35.0)], []
        for zc in (-47.9, -36.1):
            gate.append(fsq([(0.0, 0.0), (1.2, 0.0), (1.2, 0.4), (0.95, 0.75), (0.9, 1.0), (0.9, 11.6), (0.0, 11.6)], ex, 0.0, zc))
            cuts.append(_rect_cut(ex, zc, 0.9, 0.12, 6.25, 6.75))                                   # the band's groove
            for fx in (-1, 1):                                                                          # sunk panels, not fins
                cuts.append(fb(ex + fx * 0.78, 1.6, zc - 0.5, ex + fx * 1.3, 5.4, zc + 0.5))
                cuts.append(fb(ex + fx * 0.78, 7.6, zc - 0.5, ex + fx * 1.3, 10.8, zc + 0.5))
        fcarve(m, STONE, gate, cuts, bevel=0.22, segs=3, cut_bevel=0.04)
        for zc in (-47.9, -36.1):
            fall(m, SLATE, [_rect_cut(ex, zc, 0.9, 0.1, 6.28, 6.72, out=-0.02)])
        fz(m, SLATE, [fb(ex - 1.2, 13.35, -49.2, ex + 1.2, 13.9, -34.8)], bevel=0.15, segs=2)
        B(m, WARM, ex - 0.5, 11.35, -46.6, ex + 0.5, 11.6, -37.4, bev=0.08, kind='neon')
        light('spot', ex, 11.0, -42.0, (0, -1, 0), 1.0, 16, 70, WARM)
    for i in (253, 243, 246):                         # the posts: chunky piers with a capital
        px0, py0, pz0, px1, py1, pz1 = bb(i)
        cxp, czp = (px0 + px1) / 2, (pz0 + pz1) / 2
        fz(m, STONE, [fsq([(0.0, 0.0), (1.7, 0.0), (1.7, 0.4), (1.3, 0.85), (1.2, 1.1), (1.2, 8.6), (1.35, 8.8), (0.0, 8.8)], cxp, -12.0, czp),
                      fb(cxp - 1.6, -3.3, czp - 2.6, cxp + 1.6, -1.5, czp + 2.6)], bevel=0.14, segs=2, angle=35)   # (batch 4: one pier with its capital)
        wall_lamp(m, cxp, -4.6, czp + 1.2, (0, 1), b=0.9, rng=16)
    # the spur to the penthouse's upper door
    x0, y0, z0, x1, y1, z1 = bb(255)
    tiles(m, x0, x1, z0, z1, 0.0, lambda x, z: PAVE, grid=6.0)
    B(m, SLATE, x0 - 0.3, -2.0, z0, x0 + 0.3, -0.4, z1, bev=0.12)
    B(m, SLATE, x1 - 0.3, -2.0, z0, x1 + 0.3, -0.4, z1, bev=0.12)
    for i in (135, 144):
        bx0, by0, bz0, bx1, by1, bz1 = bb(i)
        low_wall(m, bx0, by0, bz0, bx1, by1, bz1, grow=0.25)

# ================================================================ the penthouse: a stone frame with glass in it
PANES = (81, 84, 125, 128, 130, 133, 141, 151, 154, 163, 320, 329, 347, 353, 354, 363)
LINTELS = (78, 160, 149, 167, 153, 162, 336, 345)
SILLS = (161, 166, 334)
ROOFRAIL = (305, 314, 315, 326)
def pane(m, i):
    x0, y0, z0, x1, y1, z1 = bb(i)
    alongx = (x1 - x0) > (z1 - z0)
    L = (x1 - x0) if alongx else (z1 - z0)
    if alongx:
        cz = (z0 + z1) / 2
        B(m, GLASS, x0 + 0.05, y0, cz - 0.12, x1 - 0.05, y1, cz + 0.12, bev=0.0, kind='glass')
        B(m, FRAME, x0, y0, cz - 0.6, x1, y0 + 0.7, cz + 0.6, bev=0.15)                 # sill rail
        B(m, FRAME, x0, y1 - 0.6, cz - 0.6, x1, y1, cz + 0.6, bev=0.15)                 # head rail
    else:
        cx = (x0 + x1) / 2
        B(m, GLASS, cx - 0.12, y0, z0 + 0.05, cx + 0.12, y1, z1 - 0.05, bev=0.0, kind='glass')
        B(m, FRAME, cx - 0.6, y0, z0, cx + 0.6, y0 + 0.7, z1, bev=0.15)
        B(m, FRAME, cx - 0.6, y1 - 0.6, z0, cx + 0.6, y1, z1, bev=0.15)
    n = max(1, math.ceil(L / 5.2))
    for k in range(n + 1):
        f = k / n
        if alongx:
            v = min(max(x0 + L * f, x0 + 0.4), x1 - 0.4)
            B(m, FRAME, v - 0.4, y0, cz - 0.6, v + 0.4, y1, cz + 0.6, bev=0.12)
        else:
            v = min(max(z0 + L * f, z0 + 0.4), z1 - 0.4)
            B(m, FRAME, cx - 0.6, y0, v - 0.4, cx + 0.6, y1, v + 0.4, bev=0.12)

def penthouse():
    m = 'r3_pent'
    for i in PANES: pane(m, i)
    for i in LINTELS:                                 # deep stone heads over every door and window
        x0, y0, z0, x1, y1, z1 = bb(i)
        if (x1 - x0) > (z1 - z0): B(m, STONE, x0 - 0.3, y0 - 0.2, z0 - 0.35, x1 + 0.3, y1, z1 + 0.35, bev=0.22)
        else: B(m, STONE, x0 - 0.35, y0 - 0.2, z0 - 0.3, x1 + 0.35, y1, z1 + 0.3, bev=0.22)
    for i in SILLS:                                   # chest-high stone sills under the open windows
        x0, y0, z0, x1, y1, z1 = bb(i)
        low_wall(m, x0, y0, z0, x1, y1, z1, grow=0.3)
    for i in ROOFRAIL:                                # the roof terrace's parapet
        x0, y0, z0, x1, y1, z1 = bb(i)
        low_wall(m, x0, y0, z0, x1, y1, z1, grow=0.3)
    # corner piers, floor band, cornice: the frame that holds the glass
    for (x, z) in ((-30.0, -30.0), (30.0, -30.0), (-30.0, 18.0), (30.0, 18.0)):
        chamfer(m, STONE, x - 0.9, -12.0, z - 0.9, x + 0.9, 14.7, z + 0.9, ch=0.35)
        B(m, SLATE, x - 1.1, -12.0, z - 1.1, x + 1.1, -11.2, z + 1.1, bev=0.15)
    for (y0, y1, grow, col) in ((-1.35, 0.35, 0.45, SLATE), (9.9, 12.5, 1.4, SLATE)):
        B(m, col, -30.45 - grow, y0, -30.45 - grow, 30.45 + grow, y1, -30.45, bev=0.22)
        B(m, col, -30.45 - grow, y0, 17.55 + 0.9, 30.45 + grow, y1, 18.45 + grow, bev=0.22)
        B(m, col, -30.45 - grow, y0, -30.45, -30.45, y1, 18.45, bev=0.22)
        B(m, col, 30.45, y0, -30.45, 30.45 + grow, y1, 18.45, bev=0.22)
    # (round 3: "a cream box with a label") a deep slate cornice, the name set into its face in bold lit letters
    sign_text(m, WARM, 'PENTHOUSE', -5.85, 10.3, 18.45 + 1.4, 0.45, depth=0.25, t=0.75)
    # warm lit niches on the back (north) wall of both floors, seen through the south glass from the pool deck
    for (xa_, xb_, y0_, y1_) in ((7.4, 25.0, -11.7, -3.6), (-28.0, -7.2, 2.4, 9.4), (7.2, 28.0, 2.4, 9.4)):
        B(m, STONE2, xa_, y0_, -29.5, xb_, y1_, -28.95, bev=0.2)
        n = 3
        w = (xb_ - xa_) / n
        for k in range(n):
            c0 = xa_ + w * k + 0.8
            c1 = xa_ + w * (k + 1) - 0.8
            yb = y0_ + (1.6 if y0_ < -5 else 1.2)
            B(m, FRAME, c0, yb, -29.0, c1, y1_ - 0.9, -28.6, bev=0.15)
            B(m, 'e3dccf', c0 + 0.55, yb + 0.55, -28.75, c1 - 0.55, y1_ - 1.45, -28.5, bev=0.06)
            B(m, LAMP, c0 + 0.55, y1_ - 1.45, -28.75, c1 - 0.55, y1_ - 1.3, -28.45, bev=0.03, kind='neon')
        light('point', (xa_ + xb_) / 2, (y0_ + y1_) / 2, -26.5, (0, 0, 0), 1.1, 16, 0, 'fff6ec')
    B(m, SLATE, -30.95, -12.0, -30.95, 30.95, -11.6, -30.45, bev=0.1)   # a slate plinth along the foot
    B(m, SLATE, -30.95, -12.0, 18.45, 30.95, -11.6, 18.95, bev=0.1)
    B(m, SLATE, -30.95, -12.0, -30.45, -30.45, -11.6, 18.45, bev=0.1)
    B(m, SLATE, 30.45, -12.0, -30.45, 30.95, -11.6, 18.45, bev=0.1)
    # floors: the ground floor, the upper floor (v1's slabs), the roof
    bb(127)
    tiles(m, -29.55, 29.55, -29.55, 17.55, -11.7, lambda x, z: FLOORIN, grid=6.0, thick=0.4)
    for i in (330, 338, 339, 321): bb(i)
    tiles(m, -29.55, 29.55, -29.55, 17.55, 0.0, lambda x, z: FLOORUP, grid=6.0, thick=0.4, holes=((22.5, 29.55, -3.0, 10.5),))
    # (round 4: "an empty middle") a flush inlaid field in the upper floor's middle, framed in slate
    for (p0, q0, p1, q1) in ((-13.0, -14.0, 13.0, -13.0), (-13.0, 7.0, 13.0, 8.0), (-13.0, -13.0, -12.0, 7.0), (12.0, -13.0, 13.0, 7.0)):
        B(m, FRAME, p0, -0.05, q0, p1, 0.035, q1, bev=0.0, flat=True)
    B(m, '958f84', -12.0, -0.05, -13.0, 12.0, 0.03, 7.0, bev=0.0, flat=True)
    for i in (307, 322, 325, 283): bb(i)
    tiles(m, -29.55, 29.55, -29.55, 17.55, 11.7, lambda x, z: PAVE, grid=8.0, thick=0.4, holes=((-29.55, -22.5, -15.0, -1.45),))
    # ceilings with beams (never a flat lid), lights in them
    def ceiling(y, holes):
        rects = [(-29.55, 29.55, -29.55, 17.55)]
        for (h0, h1, k0, k1) in holes:
            out = []
            for (a0, a1, b0, b1) in rects:
                if h1 <= a0 or h0 >= a1 or k1 <= b0 or k0 >= b1: out.append((a0, a1, b0, b1)); continue
                if b0 < k0: out.append((a0, a1, b0, k0))
                if k1 < b1: out.append((a0, a1, k1, b1))
                if a0 < h0: out.append((a0, h0, max(b0, k0), min(b1, k1)))
                if h1 < a1: out.append((h1, a1, max(b0, k0), min(b1, k1)))
            rects = out
        for (a0, a1, b0, b1) in rects: B(m, CEIL, a0, y - 0.3, b0, a1, y, b1, bev=0.0)
        for xx in (-18.0, -6.0, 6.0, 18.0):
            segs = [(-29.55, 17.55)]
            for (h0, h1, k0, k1) in holes:
                if h0 <= xx <= h1: segs = [(-29.55, k0), (k1, 17.55)]
            for (s0, s1) in segs:
                if s1 - s0 > 1: B(m, BEAM, xx - 0.55, y - 1.1, s0, xx + 0.55, y - 0.3, s1, bev=0.15)
    ceiling(-0.8, ((22.5, 29.55, -3.0, 10.5),))
    ceiling(10.8, ((-29.55, -22.5, -15.0, -1.45),))
    for (x, z) in ((-12.0, -18.0), (12.0, -18.0), (0.0, -14.0), (16.0, 8.0)):
        ceiling_panel(m, x, -1.1, z, 2.6, 2.6, b=1.5, rng=18, ang=80)
    for (x, z) in ((-12.0, -18.0), (12.0, -18.0), (-12.0, 6.0), (12.0, 6.0), (0.0, -6.0)):
        ceiling_panel(m, x, 10.5, z, 2.6, 2.6, b=1.5, rng=18, ang=80)
    # (round 2: "big and empty") drop panels over the seating, each with a warm cove and a light in it
    for (a0, a1, b0, b1) in ((-23.0, -12.5, -4.0, 7.0), (-9.0, 13.0, -4.0, 11.5)):
        B(m, CEIL, a0, -2.6, b0, a1, -1.9, b1, bev=0.2)
        for (p0, q0, p1, q1) in ((a0 - 0.1, b0 - 0.1, a1 + 0.1, b0 + 0.45), (a0 - 0.1, b1 - 0.45, a1 + 0.1, b1 + 0.1), (a0 - 0.1, b0 + 0.45, a0 + 0.45, b1 - 0.45), (a1 - 0.45, b0 + 0.45, a1 + 0.1, b1 - 0.45)):
            B(m, SLATE, p0, -2.85, q0, p1, -2.55, q1, bev=0.08)                      # a slate rim, a pale underside
        B(m, CEIL, a0 + 0.45, -2.75, b0 + 0.45, a1 - 0.45, -2.55, b1 - 0.45, bev=0.0)
        for (p0, q0, p1, q1) in ((a0 + 0.5, b0 + 0.5, a1 - 0.5, b0 + 0.8), (a0 + 0.5, b1 - 0.8, a1 - 0.5, b1 - 0.5), (a0 + 0.5, b0 + 0.8, a0 + 0.8, b1 - 0.8), (a1 - 0.8, b0 + 0.8, a1 - 0.5, b1 - 0.8)):
            B(m, LAMP, p0, -2.95, q0, p1, -2.85, q1, bev=0.03, kind='neon')
        cxp, czp = (a0 + a1) / 2, (b0 + b1) / 2
        B(m, SLATE, cxp - 1.9, -3.1, czp - 1.9, cxp + 1.9, -2.8, czp + 1.9, bev=0.1)
        B(m, LAMP, cxp - 1.5, -3.2, czp - 1.5, cxp + 1.5, -3.05, czp + 1.5, bev=0.04, kind='neon')
        light('spot', (a0 + a1) / 2, -3.2, (b0 + b1) / 2, (0, -1, 0), 1.4, 16, 90, 'fff8f0')
    for (x, z) in ((-18.0, 1.5), (-4.5, 7.5), (9.0, 0.0)):     # slate rugs under the table groups
        cyl(m, SLATE, x, -11.72, z, 4.4, 0.08, segs=32, bev=0.03)
    # the bar's back: a tall stone wall with lit shelves, between the bar and the north glass
    B(m, STONE2, -25.8, -11.7, -29.5, -7.2, -3.6, -28.95, bev=0.2)
    for yy in (-8.6, -6.6, -4.6):
        B(m, FRAME, -25.2, yy - 0.95, -29.0, -7.8, yy, -27.95, bev=0.15)            # a chunky shelf housing, its light under it
        B(m, LAMP, -24.8, yy - 1.05, -28.7, -8.2, yy - 0.9, -28.2, bev=0.03, kind='neon')
    light('point', -16.5, -5.5, -27.0, (0, 0, 0), 0.9, 12, 0, 'fff6ec')
    # (round 2: the stairs read as a bar chart) one stone side wall on the open side of each inner stair
    put(m, 'plastic', STONE, _slab_x([(-2.95, -11.7), (10.55, -11.7), (10.55, 0.6), (-2.95, -11.1)], 22.4, 22.8, 0.12))
    B(m, SLATE, 22.35, -11.7, -2.95, 22.85, -11.2, 10.55, bev=0.08)
    put(m, 'plastic', STONE, _slab_x([(-14.95, 0.0), (-1.45, 0.0), (-1.45, 0.6), (-14.95, 12.3)], -22.8, -22.4, 0.12))
    # the two inner stairs: stone steps, low walls round the holes they come up through
    for i in (90, 93, 94, 95, 100, 110, 156, 332, 348, 197, 284, 295, 297, 301, 302, 309, 341, 343):
        x0, y0, z0, x1, y1, z1 = bb(i)
        B(m, STONE, x0, y0, z0 + 0.02, x1, y1 - 0.45, z1 - 0.02, bev=0.1, segs=1)
        B(m, STONE2, x0 + 0.05, y1 - 0.45, z0 - 0.08, x1 - 0.05, y1, z1 + 0.08, bev=0.08, segs=1, flat=True)
    for i in (99, 328, 298, 317):
        x0, y0, z0, x1, y1, z1 = bb(i)
        low_wall(m, x0, y0, z0, x1, y1, z1, grow=0.15)
    # the roof: a raised slate pad with a pale ring in it (the middle's high point), a mast with a lamp
    x0, y0, z0, x1, y1, z1 = bb(303)
    c = 4.0
    poly(m, SLATE, [(x0 + c, z0), (x1 - c, z0), (x1, z0 + c), (x1, z1 - c), (x1 - c, z1), (x0 + c, z1), (x0, z1 - c), (x0, z0 + c)], y0 - 0.1, y1, bev=0.12)
    ring(m, PAVE2, 0.0, y1 - 0.05, y1 + 0.06, -6.0, 7.9, 9.2)                          # (main, 3 Dec: the helipad ring a deck grey, no colour)
    x0, y0, z0, x1, y1, z1 = bb(327)
    cxm, czm = (x0 + x1) / 2, (z0 + z1) / 2
    B(m, SLATE, cxm - 0.9, y0, czm - 0.9, cxm + 0.9, y0 + 0.8, czm + 0.9, bev=0.15)
    chamfer(m, STONE2, cxm - 0.45, y0 + 0.8, czm - 0.45, cxm + 0.45, y1 - 0.8, czm + 0.45, ch=0.15)
    B(m, SLATE, cxm - 0.7, y1 - 0.8, czm - 0.7, cxm + 0.7, y1 - 0.5, czm + 0.7, bev=0.1)
    B(m, WARM, cxm - 0.5, y1 - 0.5, czm - 0.5, cxm + 0.5, y1 + 0.2, czm + 0.5, bev=0.15, kind='neon')
    light('point', cxm, y1, czm, (0, 0, 0), 0.8, 12, 0, WARM)
    furniture()

def sofa(m, seat, back, facing):
    """v1's seat box and back box: ONE upholstered frame (the base, the arms and the back run together, a recessed kick),
    the seat cushion seated in it"""
    x0, y0, z0, x1, y1, z1 = seat
    bx0, by0, bz0, bx1, by1, bz1 = back
    lo_z, hi_z = min(z0, bz0), max(z1, bz1)
    # (critic r4: the union of base, arms and back broke into slivers; r5: tiny offsets then choked the bevel to hard
    # boxes) each part its own rounded block, overlapping the next by a clear margin, no face shared
    fz(m, FAB, [fb(x0 + 0.15, y0 + 0.25, lo_z + 0.15, x1 - 0.15, y0 + 0.75, hi_z - 0.2)], bevel=0.2, segs=2)          # the base
    fz(m, FAB, [fb(bx0 + 0.3, y0 + 0.35, bz0 - 0.05, bx1 - 0.3, by1, bz1)], bevel=0.35, segs=3)                        # the back
    for ex in (x0, x1 - 0.9):
        fz(m, FAB, [fb(ex, y0 + 0.28, lo_z, ex + 0.9, y1 + 0.5, hi_z - 0.15)], bevel=0.32, segs=3)                   # a rolled arm
    fz(m, SLATE, [fb(x0 + 0.25, y0, lo_z + 0.25, x1 - 0.25, y0 + 0.3, hi_z - 0.25)], bevel=0.08, segs=2)
    fz(m, CUSH, [fb(x0 + 0.95, y0 + 0.7, z0 - 0.08, x1 - 0.95, y1, z1 + 0.1)], bevel=0.3, segs=3)   # (critic r4: proud of the frame's front, no shared face)

def round_table(m, top, base):
    """ONE turned stone pedestal (a broad foot, a waisted stem, a collar), the round top seated on it"""
    x0, y0, z0, x1, y1, z1 = top
    bx0, by0, bz0, bx1, by1, bz1 = base
    cxt, czt = (x0 + x1) / 2, (z0 + z1) / 2
    h = y0 - by0
    fall(m, STONE2, [flathe([(0.0, 0.0), (1.4, 0.0), (1.4, 0.15), (1.25, 0.25), (0.92, 0.38), (0.64, 0.5), (0.64, 0.64), (0.46, 0.68), (0.4, 0.9), (0.38, h - 0.45), (0.6, h - 0.15), (0.6, h + 0.02), (0.0, h + 0.02)], cxt, by0, czt, segs=48)])   # (critic r4: a collar; the lathe as is: a fuse merged its flat rings into star-shaped slivers)
    R, tt = (x1 - x0) / 2, y1 - y0 + 0.1                            # (critic r3: "plain discs") a moulded top, a slate ring let in
    fcarve(m, TRIM, [flathe([(0.0, -0.05), (R - 0.4, -0.05), (R - 0.05, tt * 0.45), (R, tt * 0.7), (R, tt), (0.0, tt)], cxt, y0, czt, segs=40)],
           [_ring_cut(cxt, czt, R - 0.75, R - 0.5, y0 + tt - 0.06, y0 + tt + 1.0)], bevel=0.04, segs=2, cut_bevel=0.02)
    fall(m, SLATE, [_ring_body(cxt, czt, R - 0.74, R - 0.51, y0 + tt - 0.07, y0 + tt - 0.02)])

def tub_chair(m, d, face=(0.0, 1.0)):
    """ONE upholstered tub chair (critic r3: "drums"; the chairs read as buckets): a round body whose back sweeps down to
    the arms, the front open down to the seat, the seat cushion in it; turned to face its table (or its partner)"""
    x0, y0, z0, x1, y1, z1 = dbb(d)
    cxc, czc = (x0 + x1) / 2, (z0 + z1) / 2
    r, h = (x1 - x0) / 2, y1 - y0
    Mc = Tr(cxc, y0, czc) @ Ry(math.atan2(face[0], face[1]))
    ya = 0.6 * h                                                   # the arms' height at the front
    th = math.atan((h + 0.05 - ya) / (2 * r))
    cut = F.fuse('plastic', FAB, [F.cyl(r - 0.42, 0.75, h + 2.0, segs=32, axis='y', M=Mc),
                                  fb(-2 * r, 0.0, -3 * r, 2 * r, 3 * h, 3 * r, M=Mc @ Tr(0, (ya + h + 0.05) / 2, 0) @ Rx(-th)),
                                  fb(-(r - 0.42) * 0.82, 0.75, 0.1 * r, (r - 0.42) * 0.82, 3 * h, 2 * r, M=Mc)], bevel=0.0, emit=False)
    fcarve(m, FAB, [flathe([(0.0, 0.0), (r - 0.15, 0.0), (r, 0.25), (r, h - 0.2), (r - 0.15, h), (0.0, h)], cxc, y0, czc, segs=48)],
           [F.bm_solid(cut)], bevel=0.0, segs=2, cut_bevel=0.2)   # (critic r4: the cut edges were sharp)
    fz(m, CUSH, [fc(cxc, y0 + 0.7, czc, r - 0.46, 0.4, segs=32)], bevel=0.12, segs=3)

def furniture():
    m = 'r3_lounge'
    # ground floor: the bar, its stools, three round tables with tub chairs, two sofas, the drinks cabinet
    x0, y0, z0, x1, y1, z1 = bb(159); bb(168)
    B(m, STONE2, x0, y0, z0, x1, y1 - 0.4, z1, bev=0.25)
    B(m, SLATE, x0, y0, z1 - 0.1, x1, y0 + 0.5, z1 + 0.15, bev=0.1)
    B(m, '6b717a', x0 - 0.2, y1 - 0.4, z0 - 0.1, x1 + 0.2, y1 + 0.05, z1 + 0.35, bev=0.15)
    for i in (80, 68, 87, 69):
        sx0, sy0, sz0, sx1, sy1, sz1 = bb(i)
        cxs, czs = (sx0 + sx1) / 2, (sz0 + sz1) / 2
        cyl(m, SLATE, cxs, sy0, czs, 0.7, 0.25, segs=16, bev=0.1)
        cyl(m, STONE2, cxs, sy0 + 0.25, czs, 0.25, sy1 - sy0 - 0.75, segs=10, bev=0.05)
        cyl(m, CUSH, cxs, sy1 - 0.5, czs, 0.8, 0.5, segs=16, bev=0.2)
    for (t, b) in ((64, 85), (76, 88), (113, 115)): round_table(m, bb(t), bb(b))
    for d in DATA['dress']:
        if d['n'] == 'Lounge' and abs(d['s'][0] - 2.8) < 0.01:
            # (each chair turns to its table; the upper floor's pairs to each other)
            tabs = [bb(i) for i in (64, 76, 113)]
            tgt = [((tb[0] + tb[3]) / 2, (tb[2] + tb[5]) / 2) for tb in tabs if abs(tb[1] - d['c'][1]) < 3.0]
            tgt += [(e['c'][0], e['c'][2]) for e in DATA['dress'] if e['n'] == 'Lounge' and abs(e['s'][0] - 2.8) < 0.01 and e is not d and abs(e['c'][1] - d['c'][1]) < 0.5] if not tgt or min(math.hypot(a_ - d['c'][0], b_ - d['c'][2]) for (a_, b_) in tgt) > 6.0 else []
            tx, tz = min(tgt, key=lambda q: math.hypot(q[0] - d['c'][0], q[1] - d['c'][2]))
            dl = math.hypot(tx - d['c'][0], tz - d['c'][2]) or 1.0
            tub_chair(m, d, ((tx - d['c'][0]) / dl, (tz - d['c'][2]) / dl))
    sofa(m, bb(72), bb(74), -1); sofa(m, bb(116), bb(111), -1)
    x0, y0, z0, x1, y1, z1 = bb(105)
    B(m, SLATE, x0, y0, z0, x1, y1, z1, bev=0.3)
    B(m, LAMP, x0 + 0.4, y0 + 1.0, z1 - 0.05, x1 - 0.4, y1 - 0.6, z1 + 0.08, bev=0.05, kind='neon')
    # upper floor: two long sofas facing the window, low tables, the planter table, the pool table, sideboards, pots
    sofa(m, bb(294), bb(344), 1); sofa(m, bb(356), bb(350), 1)
    x0, y0, z0, x1, y1, z1 = bb(311); bb(359)
    B(m, STONE2, x0, y0, z0, x1, y1 - 0.2, z1, bev=0.3)
    B(m, SLATE, x0 + 0.4, y1 - 0.25, z0 + 0.4, x1 - 0.4, y1 + 0.02, z1 - 0.4, bev=0.05)
    for k in range(4):
        leaf_bush(m, x0 + 1.6 + k * 2.9, y1 + 0.35, (z0 + z1) / 2, 1.35, seed=311 + k, n=11, ry=0.55)
    for d in DATA['dress']:
        if d['n'] != 'Lounge': continue
        x0, y0, z0, x1, y1, z1 = dbb(d)
        sx, sy, sz = d['s']
        if abs(sx - 2.8) < 0.01 and y0 > -1: continue  # (tub chairs: done above)
        if abs(sx - 7.0) < 0.01:                       # low table
            B(m, STONE2, x0 + 0.5, y0, z0 + 0.5, x1 - 0.5, y1 - 0.35, z1 - 0.5, bev=0.2)
            fcarve(m, TRIM, [fb(x0, y1 - 0.45, z0, x1, y1, z1)], [fb(x0 + 0.6, y1 - 0.08, z0 + 0.6, x1 - 0.6, y1 + 1.0, z1 - 0.6)], bevel=0.16, segs=3, cut_bevel=0.03)   # (critic r4: a table, not a pad)
            fall(m, SLATE, [fb(x0 + 0.62, y1 - 0.1, z0 + 0.62, x1 - 0.62, y1 - 0.04, z1 - 0.62)])
        elif abs(sx - 9.0) < 0.01:                     # pool table
            B(m, FRAME, x0 + 0.9, y0, z0 + 0.9, x1 - 0.9, y1 - 0.9, z1 - 0.9, bev=0.25)
            B(m, STONE2, x0, y1 - 0.95, z0, x1, y1, z1, bev=0.25)
            B(m, SAGE2, x0 + 0.7, y1 - 0.1, z0 + 0.7, x1 - 0.7, y1 + 0.02, z1 - 0.7, bev=0.04)
        elif abs(sx - 16.2) < 0.01:                    # sideboard
            B(m, STONE2, x0, y0, z0, x1, y1 - 0.3, z1, bev=0.22)
            B(m, SLATE, x0 - 0.1, y1 - 0.3, z0 - 0.1, x1 + 0.1, y1, z1 + 0.1, bev=0.1)
            for k in range(4):
                xx = x0 + 2.0 + k * 4.05
                B(m, CEIL, xx - 1.6, y0 + 0.5, z1 - 0.05, xx + 1.6, y1 - 0.6, z1 + 0.06, bev=0.06)
    for i in (352, 362):
        x0, y0, z0, x1, y1, z1 = bb(i)
        cxp, czp = (x0 + x1) / 2, (z0 + z1) / 2
        cyl(m, STONE2, cxp, y0, czp, 1.2, y1 - y0, segs=20, bev=0.25, r2=1.0)
        leaf_bush(m, cxp, y1 + 0.65, czp, 1.35, seed=i, n=13, ry=0.85)

# ================================================================ the pool deck
def _frond_pt(base, yaw, length, width, droop, lift=0.5):
    """hotel_props' leaf card with a toothed edge, but closing to a point (critic r2: "square-cut tips")"""
    bm = bmesh.new()
    n = 17
    top, bot = [], []
    for i in range(n + 1):
        tt = i / n
        x = length * tt
        z = lift * length * tt - droop * length * tt * tt
        w = max(0.012, width * math.sin(math.pi * min(0.97, 0.15 + tt * 0.95)) * (1 - 0.15 * tt) * (1.0 - tt ** 3))
        if 0 < i < n: w *= 0.78 if i % 2 else 1.0
        fold = 0.18 * w
        top.append([Vector((x, s * w, z + fold * f)) for (s, f) in ((-1, 0.0), (0, 1.0), (1, 0.0))])
        bot.append([Vector((x, s * w, z + fold * f - 0.08)) for (s, f) in ((-1, 0.0), (0, 1.0), (1, 0.0))])
    M = Matrix.Translation(base) @ Matrix.Rotation(yaw, 4, 'Z')
    T_ = [[bm.verts.new(M @ v) for v in r] for r in top]
    B_ = [[bm.verts.new(M @ v) for v in r] for r in bot]
    for i in range(n):
        for k in range(2):
            bm.faces.new((T_[i][k], T_[i + 1][k], T_[i + 1][k + 1], T_[i][k + 1]))
            bm.faces.new((B_[i][k + 1], B_[i + 1][k + 1], B_[i + 1][k], B_[i][k]))
        for k in (0, 2):
            bm.faces.new((T_[i][k], B_[i][k], B_[i + 1][k], T_[i + 1][k]) if k == 0 else (T_[i][k], T_[i + 1][k], B_[i + 1][k], B_[i][k]))
    bm.faces.new((T_[0][0], T_[0][1], T_[0][2], B_[0][2], B_[0][1], B_[0][0]))
    bm.faces.new((T_[n][2], T_[n][1], T_[n][0], B_[n][0], B_[n][1], B_[n][2]))
    return F.bm_solid(bm)

def tree(cx, cz):
    """v1's palm (a stone planter, stacked trunk boxes, frond boxes) as a PALM again (batch 4: "blob clusters"): a round
    stone planter (one body) with its soil, a curved tapering trunk to the crown, leaf-card fronds arching out over v1's
    frond boxes"""
    m = 'r3_trees'
    near = [b for b in DATA['boxes'] if math.hypot(b['c'][0] - cx, b['c'][2] - cz) < 13.5 and b['c'][1] > -12.5]
    pl, trunk, leaves = None, [], []
    for b in near:
        if b['n'] == 'stone': pl = bb(b['i'])
        elif b['n'] in ('wood', 'plywood') and abs(b['s'][1] - 3.8) < 0.1: trunk.append(bb(b['i']))
        elif b['n'] in ('leaves', 'leaves2'): leaves.append(bb(b['i']))
    if pl:
        x0, y0, z0, x1, y1, z1 = pl
        pcx, pcz = (x0 + x1) / 2, (z0 + z1) / 2
        h = y1 - y0
        fz(m, STONE2, [flathe([(0.0, 0.0), (3.4, 0.0), (3.4, 0.45), (3.1, 0.7), (3.1, h - 0.3), (3.3, h - 0.15), (3.3, h), (2.75, h), (2.75, h - 0.35), (0.0, h - 0.35)], pcx, y0, pcz, segs=40)], bevel=0.06, segs=2, angle=35)
        fall(m, '6f675c', [fc(pcx, y1 - 0.4, pcz, 2.78, 0.3, segs=40)])
        base = Vector((pcx, y1 - 0.3, pcz))
    else:
        base = Vector((cx, -12.0, cz))
    top_y = max([b[4] for b in trunk] or [base.y + 9.0])
    crown = Vector((cx + 0.35, top_y + 0.2, cz + 0.2))
    pts = [base.lerp(crown, f) + Vector((0.25 * math.sin(f * math.pi), 0.0, 0.15 * math.sin(f * math.pi))) for f in (0.0, 0.25, 0.5, 0.75, 1.0)]
    fz(m, BARK, [_tube([tuple(p) for p in pts], [1.25, 0.9, 0.78, 0.68, 0.6], segs=16)] +
                [flathe([(0.0, -0.18), (r + 0.12, -0.12), (r + 0.12, 0.12), (0.0, 0.18)], p.x, p.y, p.z, segs=16) for (p, r) in ((pts[1], 0.9), (pts[2], 0.78), (pts[3], 0.68))],
       bevel=0.0)                                                                        # (critic r2: a flared foot, growth rings)
    reach = max([math.hypot((b[0] + b[3]) / 2 - cx, (b[2] + b[5]) / 2 - cz) for b in leaves] or [5.0])
    fr = []
    for k in range(14):                                                              # (a full crown: 14 broad cards)
        yaw = k * 2 * math.pi / 14 + (0.11 if k % 2 else 0.0)
        up = k % 3 == 0
        ln = (reach * 0.8 if up else reach + 1.2) + (k % 2) * 0.6
        o = _frond_pt((0.0, 0.0, 0.0), yaw, ln, 1.75 if up else 2.0, droop=(0.5 if up else 0.9), lift=(1.5 if up else 0.85))
        fr.append((k, xform(o, Tr(*crown) @ UP)))
    fall(m, SAGE, [o for k, o in fr if k % 2 == 0])
    fall(m, SAGE2, [o for k, o in fr if k % 2 == 1])
    fz(m, BARK, [flathe([(0.0, -1.4), (0.95, -1.35), (1.55, -0.7), (1.7, 0.1), (1.35, 0.75), (0.7, 1.1), (0.0, 1.15)], crown.x, crown.y, crown.z, segs=18)], bevel=0.0)   # (critic r2: the boss the fronds spring from)

def cabana(xs, zs):
    """v1's cabana (four thin posts, two cloth sides, a daybed): ONE stone frame (the four posts with their feet and the
    roof beams), the roof slab, padded screens, ONE daybed (base and cushion) with a full-width back bolster"""
    m = 'r3_cabanas'
    a0, a1, b0, b1 = xs[0] - 1.1, xs[1] + 1.1, zs[0] - 1.1, zs[1] + 1.1
    CABANA_RECTS.append((a0, a1, b0, b1))
    posts = [b for b in DATA['boxes'] if b['n'] == 'wood' and abs(b['s'][1] - 8.4) < 0.1 and xs[0] - 1 <= b['c'][0] <= xs[1] + 1 and zs[0] - 1 <= b['c'][2] <= zs[1] + 1]
    frame = []
    for b in posts:
        x0, y0, z0, x1, y1, z1 = bb(b['i'])
        cxp, czp = (x0 + x1) / 2, (z0 + z1) / 2
        frame.append(fsq([(0.0, 0.0), (0.75, 0.0), (0.75, 0.3), (0.55, 0.55), (0.5, 0.75), (0.5, -3.5 - y0), (0.0, -3.5 - y0)], cxp, y0, czp))
    frame += [fb(a0 + 0.3, -4.15, b0 + 0.3, a1 - 0.3, -3.5, b0 + 0.9), fb(a0 + 0.3, -4.15, b1 - 0.9, a1 - 0.3, -3.5, b1 - 0.3),
              fb(a0 + 0.3, -4.15, b0 + 0.3, a0 + 0.9, -3.5, b1 - 0.3), fb(a1 - 0.9, -4.15, b0 + 0.3, a1 - 0.3, -3.5, b1 - 0.3)]
    fz(m, STONE, frame, bevel=0.12, segs=2, angle=35)
    fz(m, TRIM, [fb(a0, -3.55, b0, a1, -2.8, b1)], bevel=0.25, segs=3)
    fz(m, FAB, [fb(a0 + 0.8, -2.85, b0 + 0.8, a1 - 0.8, -2.4, b1 - 0.8)], bevel=0.18, segs=2)
    cxc, czc = (xs[0] + xs[1]) / 2, (zs[0] + zs[1]) / 2
    fall(m, WARM, [fb(cxc - 0.9, -4.42, czc - 0.9, cxc + 0.9, -4.12, czc + 0.9, bev=0.1)], kind='neon')
    light('point', cxc, -5.2, czc, (0, -1, 0), 0.8, 12, 0, WARM)
    for b in DATA['boxes']:
        if b['n'] == 'cloth' and xs[0] - 1 <= b['c'][0] <= xs[1] + 1 and zs[0] - 1 <= b['c'][2] <= zs[1] + 1:
            x0, y0, z0, x1, y1, z1 = bb(b['i'])
            low_wall(m, x0, y0, z0, x1, y1, z1, col=FAB, cop=STONE2, grow=0.25)
        if b['n'] == 'toyteal' and abs(b['s'][0] - 7.2) < 0.01 and xs[0] <= b['c'][0] <= xs[1] and zs[0] <= b['c'][2] <= zs[1]:
            x0, y0, z0, x1, y1, z1 = bb(b['i'])
            fz(m, SLATE, [fb(x0 + 0.2, y0, z0 + 0.2, x1 - 0.2, y0 + 0.55, z1 - 0.2)], bevel=0.1, segs=2)
            fz(m, CUSH, [fb(x0, y0 + 0.45, z0, x1, y1, z1, bev=0.32),
                         fb(x0 + 0.1, y1 - 0.25, z0 + 0.05, x1 - 0.1, y1 + 0.75, z0 + 1.15, bev=0.42)], mode='before')   # (one bolster, full width)

def lounger(i, back_low_z, m='r3_pooldeck', recline=0.62):
    x0, y0, z0, x1, y1, z1 = bb(i)
    lounger_at(m, x0, y0, z0, x1, y1, z1, 'z', -1 if back_low_z else 1, recline)

def lounger_at(m, x0, y0, z0, x1, y1, z1, axis, head, recline=0.62):
    """a sun lounger on v1's box (batch 4: "a mattress on the floor"): ONE slate frame (four legs, side rails, the slatted
    bed), ONE cushion body with its backrest raised at the head"""
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    L, W = (z1 - z0, x1 - x0) if axis == 'z' else (x1 - x0, z1 - z0)
    ang = (0.0 if axis == 'z' else math.pi / 2) + (0.0 if head > 0 else math.pi)
    Mw = Tr(cx, y0, cz) @ Ry(ang)
    top = y1 - y0
    fr = []
    for su in (-1, 1):
        for sv in (-1, 1):
            fr.append(fb(sv * (W / 2 - 0.3) - 0.14, 0.0, su * (L / 2 - 0.35) - 0.14, sv * (W / 2 - 0.3) + 0.14, 0.62, su * (L / 2 - 0.35) + 0.14, M=Mw))
        fr.append(fb(su * (W / 2 - 0.3) - 0.12, 0.38, -L / 2 + 0.15, su * (W / 2 - 0.3) + 0.12, 0.62, L / 2 - 0.15, M=Mw))
    fr.append(fb(-W / 2 + 0.3, 0.48, -L / 2 + 0.2, W / 2 - 0.3, 0.6, L / 2 - 0.2, M=Mw))
    fz(m, SLATE, fr, bevel=0.06, segs=2, angle=40)
    seat = fb(-W / 2 + 0.12, 0.58, -L / 2 + 0.1, W / 2 - 0.12, max(0.95, top - 0.05), L / 2 - 1.75, bev=0.2, M=Mw)
    back = fb(-W / 2 + 0.12, -0.42, 0.0, W / 2 - 0.12, 0.0, 1.95, bev=0.2, M=Mw @ Tr(0, max(0.95, top - 0.05), L / 2 - 1.95) @ Rx(-recline))
    fz(m, CUSH, [seat, back], mode='before')

CABANA_RECTS = []                                          # (filled by cabana(): a lamp post must not grow into a cabana roof)
def lamp_post(m, x, y0, z, top, head=True):
    """ONE stone post (a flared foot, a stout shaft) with a lantern head; where v1's pole stands in a cabana's corner the
    post stops under the cabana's roof and carries no head (batch 4: "jammed into the cabana")"""
    for (a0, a1, b0, b1) in CABANA_RECTS:
        if a0 - 1.2 <= x <= a1 + 1.2 and b0 - 1.2 <= z <= b1 + 1.2:
            top, head = min(top, -4.2), False
    hs = top - y0 - (1.75 if head else 0.0)
    fz(m, STONE2, [fsq([(0.0, 0.0), (0.72, 0.0), (0.72, 0.22), (0.5, 0.48), (0.42, 0.75), (0.42, hs), (0.0, hs)], x, y0, z)], bevel=0.08, segs=2, angle=35)
    if head:
        lantern(m, x, top - 1.8, z, 0.55, 1.9)
        light('point', x, top - 0.8, z, (0, 0, 0), 0.7, 13, 0, WARM)

def pooldeck():
    for (cx, cz) in ((-60.0, 22.5), (60.0, 22.0), (-60.0, 77.0), (60.5, 78.5)): tree(cx, cz)
    for xs in ((-54.0, -42.0), (42.0, 54.0)):
        for zs in ((21.0, 33.0), (67.5, 79.5)): cabana(xs, zs)
    for i in (176, 183, 405, 418): lounger(i, True)
    for i in (403, 281, 177, 410): lounger(i, False, recline=0.3 if i in (281, 177) else 0.62)
    m = 'r3_pooldeck'
    # the bar counter (v1's DJ desk) between two lantern pillars (its speakers), lamp posts behind
    x0, y0, z0, x1, y1, z1 = bb(8); bb(417)
    # (batch 4: "a slab between two pedestals, cube stools") ONE stone counter with its panels sunk and a recessed kick,
    # the slate top a thick moulded slab seated on it; the speakers are lantern pillars: a stone pier with a lantern head
    cuts = [fb(x0 - 1, y0 - 1, z0 - 1, x1 + 1, y0 + 0.6, z0 + 0.22), fb(x0 - 1, y0 - 1, z1 - 0.22, x1 + 1, y0 + 0.6, z1 + 1)]
    n = max(1, int((x1 - x0) / 3.2))
    for k in range(n):
        a = x0 + 0.5 + k * (x1 - x0 - 1.0) / n
        b = a + (x1 - x0 - 1.0) / n - 0.4
        cuts += [fb(a, y0 + 0.95, z0 - 1, b, y1 - 1.0, z0 + 0.1), fb(a, y0 + 0.95, z1 - 0.1, b, y1 - 1.0, z1 + 1)]
    fcarve(m, STONE2, [fb(x0, y0, z0, x1, y1 - 0.4, z1)], cuts, bevel=0.25, segs=3, cut_bevel=0.04)
    fz(m, SLATE, [fb(x0 - 0.18, y1 - 0.45, z0 - 0.18, x1 + 0.18, y1 + 0.3, z1 + 0.18)], bevel=0.14, segs=3)
    for i in (11, 18):
        x0, y0, z0, x1, y1, z1 = bb(i)
        cxp, czp, hw = (x0 + x1) / 2, (z0 + z1) / 2, min(x1 - x0, z1 - z0) / 2
        fz(m, STONE, [fsq([(0.0, 0.0), (hw + 0.2, 0.0), (hw + 0.2, 0.35), (hw, 0.6), (hw - 0.1, 0.85), (hw - 0.1, y1 - y0 - 1.6), (hw + 0.05, y1 - y0 - 1.35), (0.0, y1 - y0 - 1.35)], cxp, y0, czp)], bevel=0.1, segs=2, angle=35)
        lantern(m, cxp, y1 - 1.4, czp, hw - 0.2, 1.65)
        light('point', cxp, y1 - 0.5, czp, (0, 0, 0), 0.8, 14, 0, WARM)
    for i in (190, 20, 155, 389, 148, 150):
        x0, y0, z0, x1, y1, z1 = bb(i)
        lamp_post(m, (x0 + x1) / 2, y0, (z0 + z1) / 2, y1)

# ================================================================ the service roof north of the penthouse
def ac_unit(m, i, grille):
    """a condenser on v1's box: a slate pad, ONE housing with its louvred grilles set into both long faces and the fan
    sunk into its top (batch 4: "slats stuck on, fans half hidden")"""
    x0, y0, z0, x1, y1, z1 = bb(i)
    fz(m, SLATE, [fb(x0 - 0.2, y0, z0 - 0.2, x1 + 0.2, y0 + 0.45, z1 + 0.2)], bevel=0.1, segs=2)
    cuts = [fb(x0 + 0.6, y0 + 1.0, z1 - 0.18, x1 - 0.6, y1 - 0.8, z1 + 1.0), fb(x0 + 0.6, y0 + 1.0, z0 - 1.0, x1 - 0.6, y1 - 0.8, z0 + 0.18)]
    fan = None
    if grille:
        gx0, gy0, gz0, gx1, gy1, gz1 = bb(grille)
        fan = ((gx0 + gx1) / 2, (gz0 + gz1) / 2, min((gx1 - gx0) / 2, (z1 - z0) / 2 - 0.35))
        cuts.append(fc(fan[0], y1 - 0.45, fan[1], fan[2], 2.0, segs=32))
    fcarve(m, MID, [fb(x0, y0 + 0.35, z0, x1, y1, z1)], cuts, bevel=0.4, segs=3, cut_bevel=0.04)
    for (zf, face) in ((z1, 1), (z0, -1)):
        fall(m, DARK, [fb(x0 + 0.62, y0 + 1.02, zf - face * 0.17, x1 - 0.62, y1 - 0.82, zf - face * 0.12)])
        bl = []
        for k in range(4):
            yy = y0 + 1.0 + (y1 - 1.8 - y0) * (k + 0.5) / 4
            bl.append(fb(-(x1 - x0) / 2 + 0.66, -0.17, -0.03, (x1 - x0) / 2 - 0.66, 0.17, 0.03, M=Tr((x0 + x1) / 2, yy, zf - face * 0.08) @ Rx(face * -0.6)))
        fall(m, STONE2, bl)
    if fan:
        fx, fzc, r = fan
        fall(m, DARK, [fc(fx, y1 - 0.47, fzc, r - 0.02, 0.06, segs=32)])
        hub = [flathe([(0.0, 0.0), (0.5, 0.0), (0.5, 0.2), (0.25, 0.36), (0.0, 0.38)], fx, y1 - 0.42, fzc, segs=16)]
        for a in (math.pi / 4, 3 * math.pi / 4):
            hub.append(fb(-(r - 0.3), -0.05, -0.28, r - 0.3, 0.05, 0.28, M=Tr(fx, y1 - 0.25, fzc) @ Ry(a) @ Rx(0.35)))
        fz(m, STONE2, hub, bevel=0.03, segs=1, angle=40)

def crate(m, i):
    """a wooden crate on v1's box: ONE body with its edges framed and each side panel sunk, a diagonal brace across
    each panel (batch 4: plain boxes)"""
    crate_at(m, *bb(i))

def crate_at(m, x0, y0, z0, x1, y1, z1):
    a0, a1, c0, c1 = x0 + 0.1, x1 - 0.1, z0 + 0.1, z1 - 0.1
    f = 0.42
    cuts = [fb(a0 + f, y0 + f, c1 - 0.1, a1 - f, y1 - f, c1 + 1), fb(a0 + f, y0 + f, c0 - 1, a1 - f, y1 - f, c0 + 0.1),
            fb(a0 - 1, y0 + f, c0 + f, a0 + 0.1, y1 - f, c1 - f), fb(a1 - 0.1, y0 + f, c0 + f, a1 + 1, y1 - f, c1 - f),
            fb(a0 + f, y1 - 0.1, c0 + f, a1 - f, y1 + 1, c1 - f)]
    fcarve(m, CRATE, [fb(a0, y0, c0, a1, y1, c1)], cuts, bevel=0.14, segs=2, cut_bevel=0.03)
    br = []
    w, h = a1 - a0 - 2 * f, y1 - y0 - 2 * f
    ang = math.atan2(h, w)
    for (zf, s) in ((c1, 1), (c0, -1)):
        br.append(fb(-math.hypot(w, h) / 2 + 0.25, -0.17, -0.06, math.hypot(w, h) / 2 - 0.25, 0.17, 0.06, M=Tr((a0 + a1) / 2, (y0 + y1) / 2, zf - s * 0.06) @ Rz(s * ang)))
    d = c1 - c0 - 2 * f
    ang2 = math.atan2(h, d)
    for (xf, s) in ((a1, 1), (a0, -1)):
        br.append(fb(-0.06, -0.17, -math.hypot(d, h) / 2 + 0.25, 0.06, 0.17, math.hypot(d, h) / 2 - 0.25, M=Tr(xf - s * 0.06, (y0 + y1) / 2, (c0 + c1) / 2) @ Rx(-s * ang2)))
    fall(m, '857a66', br)

def service():
    m = 'r3_service'
    for (i, g) in ((106, 122), (324, 228), (299, 346), (292, 331)): ac_unit(m, i, g)
    for i in (164, 169, 173, 179): crate(m, i)
    # (critic r2: v1's top crate (179) hangs a third past the one under it): a low crate under its overhang, on the stand
    x0, y0, z0, x1, y1, z1 = bb(179)
    k0 = bb(169)
    if x1 > k0[3] + 0.5 and y0 > k0[1] + 0.5:
        crate_at(m, k0[3] + 0.05, 0.0, z0 + 0.3, min(x1 - 0.2, 49.3), y0 - 0.02, z1 - 0.3)   # (critic r3: "a placeholder box")
    # v1's three crates at x 36..49 float 12 over the roof (nothing under them, measured in Studio): a raised plant deck
    # on four legs under them, look only, so they read as meant (their hit boxes stay v1's)
    # (batch 4: "crates balanced on a thin-legged stool") ONE braced platform: four stout legs with feet, a deep deck
    # frame and X-braces on its long sides, the deck plate let in on top
    st = [fb(35.0, -1.5, -74.4, 50.0, 0.0, -68.8)]
    for (lx, lz) in ((36.0, -73.4), (49.0, -73.4), (36.0, -69.8), (49.0, -69.8), (42.5, -73.4), (42.5, -69.8)):
        st.append(fsq([(0.0, 0.0), (1.0, 0.0), (1.0, 0.35), (0.75, 0.6), (0.7, 11.0), (0.0, 11.0)], lx, -12.0, lz))
    for lz in (-73.4, -69.8):
        for (xa, xb) in ((36.0, 42.5), (42.5, 49.0)):
            span, hgt = xb - xa, 9.6
            ang = math.atan2(hgt, span)
            for s in (1, -1):
                st.append(fb(-math.hypot(span, hgt) / 2, -0.2, -0.2, math.hypot(span, hgt) / 2, 0.2, 0.2, M=Tr((xa + xb) / 2, -6.7, lz) @ Rz(s * ang)))
    fcarve(m, MID, st, [fb(35.6, -0.12, -73.8, 49.4, 1.0, -69.4)], bevel=0.12, segs=2, cut_bevel=0.03)   # (critic r2: a steel grey, not a dark box)
    fall(m, STONE2, [fb(35.65, -0.14, -73.75, 49.35, -0.04, -69.45)])
    # the plant house west of the penthouse
    x0, y0, z0, x1, y1, z1 = bb(165)
    B(m, SLATE, x0 - 0.3, y0, z0 - 0.3, x1 + 0.3, y0 + 0.7, z1 + 0.3, bev=0.15)
    B(m, STONE2, x0, y0 + 0.6, z0, x1, y1 - 0.5, z1, bev=0.35)
    B(m, SLATE, x0 - 0.2, y1 - 0.55, z0 - 0.2, x1 + 0.2, y1, z1 + 0.2, bev=0.15)
    louvre_z(m, x0 + 1.2, x0 + 6.5, y0 + 1.6, y1 - 1.6, z1 + 0.02, 1)
    louvre_z(m, x1 - 6.5, x1 - 1.2, y0 + 1.6, y1 - 1.6, z1 + 0.02, 1)
    louvre_x(m, z0 + 1.2, z1 - 1.2, y0 + 1.6, y1 - 1.6, x1 + 0.02, 1)
    fan_top(m, x0 + 4.0, y1, (z0 + z1) / 2, 2.6)
    fan_top(m, x1 - 4.0, y1, (z0 + z1) / 2, 2.6)
    # the big sign at the north edge: a stone frame round a louvred screen, lit from above, on two piers
    x0, y0, z0, x1, y1, z1 = bb(304)
    B(m, STONE2, x0 - 0.6, y0 - 0.6, z0 - 0.3, x1 + 0.6, y1 + 0.6, z1 + 0.3, bev=0.3)
    B(m, SLATE, x0 + 0.8, y0 + 0.8, z1 + 0.0, x1 - 0.8, y1 - 0.8, z1 + 0.35, bev=0.08)
    sign_text(m, WARM, 'JANKFIRE', x0 + 2.0, y0 + 5.0, z1 + 0.35, 1.25, depth=0.4, t=0.85, adv=3.4)
    for xx in (-12.0, 12.0):
        B(m, SLATE, xx - 0.8, y1 + 0.6, z1 - 0.2, xx + 0.8, y1 + 1.4, z1 + 2.2, bev=0.15)
        B(m, LAMP, xx - 0.6, y1 + 0.5, z1 + 0.6, xx + 0.6, y1 + 0.62, z1 + 2.0, bev=0.04, kind='neon')
        light('spot', xx, y1 + 0.3, z1 + 2.4, (0, -1, 0.35), 1.0, 20, 60, 'fff1df')
    # (critic r2: "a flat featureless back, plain posts") the back framed as a grid (one carved plate), a rail along
    # v1's walkway behind it (box 193), knee braces from the piers up under the board (fused into the piers below)
    xs, ys = [-18.5, -9.25, 0.0, 9.25, 18.5], [3.02, 8.2, 13.35, 18.5]
    win = [fb(xs[a] + (0.7 if a == 0 else 0.35), ys[b] + (0.7 if b == 0 else 0.35), z0 - 1.5, xs[a + 1] - (0.7 if a == 3 else 0.35), ys[b + 1] - (0.7 if b == 2 else 0.35), z0 + 0.2) for a in range(4) for b in range(3)]
    fcarve(m, STONE2, [fb(-18.5, 3.02, z0 - 0.75, 18.5, 18.5, z0 - 0.26)], win, bevel=0.1, segs=2, cut_bevel=0.03)
    w0 = bb(193)
    fz(m, SLATE, [fb(xx - 0.12, w0[4] - 0.05, w0[2] + 0.13, xx + 0.12, 5.5, w0[2] + 0.37) for xx in range(-17, 18, 4)] +
                 [fb(-17.3, 5.3, w0[2] + 0.1, 17.3, 5.6, w0[2] + 0.4), fb(-17.3, 4.1, w0[2] + 0.15, 17.3, 4.3, w0[2] + 0.35)], bevel=0.05, segs=1)
    for i in (313, 191):
        px0, py0, pz0, px1, py1, pz1 = bb(i)
        cxp, czp = (px0 + px1) / 2, (pz0 + pz1) / 2
        braces = []
        for s in (-1, 1):                                                               # (critic r2: knee braces)
            ax_, ay_, bx_, by_ = cxp, y0 - 5.0, cxp + s * 6.0, y0 - 0.45
            L = math.hypot(bx_ - ax_, by_ - ay_)
            braces.append(fb(-L / 2, -0.42, -0.42, L / 2, 0.42, 0.42, M=Tr((ax_ + bx_) / 2, (ay_ + by_) / 2, czp) @ Rz(math.atan2(by_ - ay_, bx_ - ax_))))
        cxp, czp = (px0 + px1) / 2, (pz0 + pz1) / 2
        fz(m, STONE, [fsq([(0.0, 0.0), (1.45, 0.0), (1.45, 0.4), (1.15, 0.75), (1.05, 1.0), (1.05, y0 - 0.6 - py0), (0.0, y0 - 0.6 - py0)], cxp, py0, czp)] + braces, bevel=0.12, segs=2, angle=35)   # (critic r2: braced)
    x0, y0, z0, x1, y1, z1 = bb(193)
    B(m, SLATE, x0, y0, z0, x1, y1, z1, bev=0.12)

# ================================================================ the spawn roofs (dressed box by box, v1's own)
def by_pos(name, x, z, tol=1.0):
    for b in DATA['boxes']:
        if b['n'] == name and abs(b['c'][0] - x) < tol and abs(b['c'][2] - z) < tol: return b['i']
    return None

def dress_at(x, z, tol=1.0):
    return [d for d in DATA['dress'] if d['n'] == 'Solids' and abs(d['c'][0] - x) < tol and abs(d['c'][2] - z) < tol]

def hut(s):
    """v1's lift hut (a solid block) as the team's spawn house: plinth, pilasters, a cornice, a portal with the lift
    doors facing the team's spawns, the team's band over it, two lamps"""
    m = 'r3_hut' + ('W' if s < 0 else 'E')
    x0, y0, z0, x1, y1, z1 = bb(75 if s < 0 else 202)
    rx0, ry0, rz0, rx1, ry1, rz1 = bb(83 if s < 0 else 364)
    B(m, SLATE, x0 - 0.3, y0, z0 - 0.3, x1 + 0.3, y0 + 0.9, z1 + 0.3, bev=0.15)
    B(m, STONE, x0, y0 + 0.8, z0, x1, y1 - 1.2, z1, bev=0.3)
    B(m, TRIM, x0 - 0.35, y1 - 1.3, z0 - 0.35, x1 + 0.35, y1, z1 + 0.35, bev=0.25)        # cornice
    B(m, SLATE, rx0, ry0, rz0, rx1, ry1, rz1, bev=0.2)                                       # the roof slab
    B(m, STONE2, rx0 + 1.2, ry1 - 0.05, rz0 + 1.2, rx1 - 1.2, ry1 + 0.6, rz1 - 1.2, bev=0.2)
    # pilasters every ~5 on the long faces, every ~4.5 on the short ones
    for zz in (z0 + 0.8, -10.0, -5.0, 0.0, 5.0, 10.0, z1 - 0.8):
        for (xf, out) in ((x0, -1), (x1, 1)):
            if out == -s and abs(zz) < 6.0: continue        # (the portal face: the portal stands there)
            if out == s and abs(zz) < 4.0: continue         # (the louvre on the face toward the middle)
            B(m, STONE2, xf - (0.35 if out < 0 else 0), y0 + 0.9, zz - 0.7, xf + (0.35 if out > 0 else 0), y1 - 1.3, zz + 0.7, bev=0.15)
    for xx in (x0 + 0.8, x1 - 0.8):
        for (zf, out) in ((z0, -1), (z1, 1)):
            B(m, STONE2, xx - 0.7, y0 + 0.9, zf - (0.35 if out < 0 else 0), xx + 0.7, y1 - 1.3, zf + (0.35 if out > 0 else 0), bev=0.15)
    # louvres on the long face toward the middle and the two short faces
    xf = x1 if s < 0 else x0
    louvre_x(m, -3.5, 3.5, 4.0, 9.5, xf + (0.02 if s < 0 else -0.02), -s)
    for zf, out in ((z0, -1), (z1, 1)):
        louvre_z(m, (x0 + x1) / 2 - 3.0, (x0 + x1) / 2 + 3.0, 4.0, 9.5, zf + out * 0.02, out)
    # the portal on the face toward the team's spawns
    pf = x0 if s < 0 else x1
    o = -1 if s < 0 else 1                             # outward along x
    def X(a, b): return (min(pf + o * a, pf + o * b), max(pf + o * a, pf + o * b))
    xa, xb = X(-0.1, 1.1)                                                                     # (round 4: a deeper reveal)
    B(m, TRIM, xa, y0 + 0.9, -5.8, xb, 8.8, -3.6, bev=0.25)                                   # jambs
    B(m, TRIM, xa, y0 + 0.9, 3.6, xb, 8.8, 5.8, bev=0.25)
    B(m, TRIM, xa, 8.8, -5.8, xb, 11.6, 5.8, bev=0.25)                                        # a deep lintel
    xa, xb = X(0.0, 1.0)                                                                      # its lit soffit over the door
    B(m, LAMP, xa, 8.65, -3.2, xb, 8.82, 3.2, bev=0.03, kind='neon')
    light('spot', pf + o * 0.8, 8.4, 0.0, (o * 0.3, -1, 0), 1.2, 14, 80, 'fff6ec')
    # (round 2: "the band reads as a sticker") the team's colour as a panel set into the lintel, a slate chevron on it
    xa, xb = X(0.85, 1.17)
    B(m, TEAM[s], xa, 9.25, -4.4, xb, 10.95, 4.4, bev=0.12)
    xa, xb = X(1.1, 1.35)
    put(m, 'plastic', SLATE, _slab_x([(-2.0, 9.45), (0.0, 10.8), (2.0, 9.45), (1.05, 9.45), (0.0, 10.15), (-1.05, 9.45)], xa, xb, 0.06))
    xa, xb = X(-0.35, 0.05)
    B(m, '6d7178', xa, y0 + 0.9, -3.6, xb, 8.8, 3.6, bev=0.08)                                # the lift's doors
    xa, xb = X(0.0, 0.12)
    B(m, '585d64', xa, y0 + 0.9, -0.08, xb, 8.8, 0.08, bev=0.02)
    xa, xb = X(0.0, 0.7)
    B(m, SLATE, xa, y0, -4.8, xb, y0 + 0.95, 4.8, bev=0.15)                                   # a slate sill
    # (the team stripe in the floor: drawn with the deck, round 3)
    for zz in (-8.2, 8.2):
        wall_lamp(m, pf, 7.2, zz, (o, 0), b=1.0, rng=16)
    # the mast on the roof (v1's thin pole): a stone pylon with a beacon
    x0, y0, z0, x1, y1, z1 = bb(192 if s < 0 else 98)
    cxm, czm = (x0 + x1) / 2, (z0 + z1) / 2
    # (round 2: "a thin chimney") a chunky pylon with a beacon housing: the team's colour on all four sides
    hh = y1 - 3.0 - y0
    fz(m, STONE2, [fsq([(0.0, 0.0), (2.4, 0.0), (2.4, 0.5), (1.95, 1.0), (1.75, 1.3), (1.75, 5.0), (1.95, 5.2), (1.95, 5.6), (1.75, 5.8),
                        (1.75, 10.0), (1.95, 10.2), (1.95, 10.6), (1.75, 10.8), (1.75, hh), (0.0, hh)], cxm, y0, czm)], bevel=0.1, segs=2, angle=35)
    bc, pan = [], []
    for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if dx:
            bc.append(fb(cxm + dx * 2.04, y1 - 2.45, czm - 1.25, cxm + dx * 3.2, y1 - 0.35, czm + 1.25))
            pan.append(fb(cxm + dx * 2.05, y1 - 2.42, czm - 1.22, cxm + dx * 2.11, y1 - 0.38, czm + 1.22))
        else:
            bc.append(fb(cxm - 1.25, y1 - 2.45, czm + dz * 2.04, cxm + 1.25, y1 - 0.35, czm + dz * 3.2))
            pan.append(fb(cxm - 1.22, y1 - 2.42, czm + dz * 2.05, cxm + 1.22, y1 - 0.38, czm + dz * 2.11))
    fcarve(m, TEAM[s], [fb(cxm - 2.2, y1 - 3.1, czm - 2.2, cxm + 2.2, y1 + 0.3, czm + 2.2)], bc, bevel=0.3, segs=3, cut_bevel=0.04)
    fall(m, LAMP, pan, kind='neon')
    fz(m, SLATE, [fsq([(0.0, 0.0), (2.5, 0.0), (2.5, 0.35), (2.1, 0.6), (0.0, 0.7)], cxm, y1 + 0.28, czm)], bevel=0.08, segs=2, angle=35)

def light_mast(m, i, s):
    """a floodlight mast: ONE stone pylon (a flared foot, a chamfered shaft), its slate head with the lamp let in"""
    x0, y0, z0, x1, y1, z1 = bb(i)
    cxm, czm = (x0 + x1) / 2, (z0 + z1) / 2
    fz(m, STONE2, [fsq([(0.0, 0.0), (1.65, 0.0), (1.65, 0.45), (1.3, 0.9), (1.15, 1.3), (1.15, y1 - y0 - 1.6), (0.0, y1 - y0 - 1.6)], cxm, y0, czm)], bevel=0.12, segs=2, angle=35)   # (critic r2: stouter)
    fcarve(m, SLATE, [fb(cxm - 1.6, y1 - 1.8, czm - 1.0, cxm + 1.6, y1 + 0.4, czm + 1.9)], [fb(cxm - 1.32, y1 - 2.5, czm - 0.62, cxm + 1.32, y1 - 1.66, czm + 1.62)], bevel=0.25, segs=3, cut_bevel=0.04)
    fall(m, LAMP, [fb(cxm - 1.3, y1 - 1.72, czm - 0.6, cxm + 1.3, y1 - 1.66, czm + 1.6)], kind='neon')
    light('spot', cxm, y1 - 2.2, czm + 1.0, (0, -1, 0.55), 1.4, 34, 60, 'fff1df')

def vent_box(m, i):
    """a roof vent on v1's cube (critic r2: "plain cubes"): ONE stone body: a square curb flaring up into a round neck,
    the mushroom cowl over it, a dark gap under the cowl's lip with a slatted band"""
    x0, y0, z0, x1, y1, z1 = bb(i)
    cx, cz, hw, h = (x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) / 2, y1 - y0
    fz(m, STONE2, [fsq([(0.0, 0.0), (hw, 0.0), (hw, 0.5), (hw - 0.15, 0.7), (0.0, 0.7)], cx, y0, cz),
                   flathe([(0.0, 0.6), (hw * 0.55, 0.6), (hw * 0.55, h - 1.05), (0.0, h - 1.05)], cx, y0, cz, segs=28),
                   flathe([(0.0, h - 0.85), (hw * 0.62, h - 0.85), (hw * 0.95, h - 0.6), (hw * 0.95, h - 0.45), (hw * 0.7, h - 0.1), (0.0, h)], cx, y0, cz, segs=32)],
       bevel=0.06, segs=2, angle=35)
    fall(m, DARK, [flathe([(0.0, h - 1.08), (hw * 0.6, h - 1.08), (hw * 0.6, h - 0.84), (0.0, h - 0.84)], cx, y0, cz, segs=28)])

def spawn_roof(s):
    m = 'r3_roof' + ('W' if s < 0 else 'E')
    hut(s)
    for i in ((382, 395) if s < 0 else (388, 400)): light_mast(m, i, s)
    for (x, z) in ((156, -34.5), (156, -25.5)):
        i = by_pos('metal', s * x, z); g = by_pos('grid', s * x, z)
        ac_unit(m, i, g)
    for (x, z) in ((99, -30.0), (132, 39.0), (168, -48.0)):
        i = by_pos('metal', s * x, z)
        if i: vent_box(m, i)
    # the low duct along the south parapet (v1's), and the structure pass's cover, each on its own footprint
    i = 199 if s < 0 else 108
    x0, y0, z0, x1, y1, z1 = bb(i)
    B(m, STONE2, x0, y0, z0, x1, y1 - 0.3, z1, bev=0.3)
    B(m, SLATE, x0 - 0.1, y1 - 0.35, z0 - 0.1, x1 + 0.1, y1, z1 + 0.1, bev=0.12)
    for d in DATA['dress']:
        if d['n'] != 'Solids' or (d['c'][0] < 0) != (s < 0): continue
        x0, y0, z0, x1, y1, z1 = dbb(d)
        ax, az, sx, sy, sz = abs(d['c'][0]), d['c'][2], d['s'][0], d['s'][1], d['s'][2]
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        if abs(ax - 166.2) < 0.1 and sy > 5:          # the stair house in the north corner
            B(m, SLATE, x0 - 0.3, 0, z0 - 0.3, x1 + 0.3, 0.8, z1 + 0.3, bev=0.15)
            B(m, STONE, x0, 0.7, z0, x1, 8.6, z1, bev=0.3)
            B(m, TRIM, x0 - 0.3, 8.6, z0 - 0.3, x1 + 0.3, 9.4, z1 + 0.3, bev=0.2)
            B(m, SLATE, x0 - 0.1, 9.4, z0 - 0.1, x1 + 0.1, 10.05, z1 + 0.1, bev=0.15)
            for xx in (x0 + 0.7, cx, x1 - 0.7):
                B(m, STONE2, xx - 0.6, 0.8, z1, xx + 0.6, 8.6, z1 + 0.3, bev=0.12)
            xf = x1 if s < 0 else x0                   # the face the high bridge ends on: piers, a lit panel
            for zz in (z0 + 0.7, cz - 3.0, cz + 3.0, z1 - 0.7):
                B(m, STONE2, xf - 0.3 if s > 0 else xf, 0.8, zz - 0.6, xf + 0.3 if s < 0 else xf, 8.6, zz + 0.6, bev=0.12)
            B(m, SLATE, xf - 0.4 if s > 0 else xf - 0.05, 3.0, cz - 2.2, xf + 0.4 if s < 0 else xf + 0.05, 7.4, cz + 2.2, bev=0.15)
            B(m, WARM, xf - 0.5 if s > 0 else xf + 0.3, 3.5, cz - 1.7, xf - 0.3 if s > 0 else xf + 0.5, 6.9, cz + 1.7, bev=0.08, kind='neon')
            light('point', xf - s * 2.0, 5.0, cz, (0, 0, 0), 0.8, 14, 0, WARM)
            dx = cx - s * 3.0
            B(m, TRIM, dx - 2.6, 0.8, z1 - 0.05, dx + 2.6, 7.6, z1 + 0.45, bev=0.2)
            B(m, '6d7178', dx - 1.8, 0.8, z1 + 0.3, dx + 1.8, 6.8, z1 + 0.5, bev=0.08)
            wall_lamp(m, dx, 8.0, z1 + 0.3, (0, 1), b=0.8, rng=12)
        elif abs(ax - 166.2) < 0.1:
            pass                                       # (its cap: the house above reaches it)
        elif abs(ax - 148.5) < 0.1 and sy < 1.5:      # the kerbed plinth
            B(m, SLATE, x0, y0, z0, x1, y1, z1, bev=0.2)
            B(m, TRIM, x0 + 0.5, y1 - 0.1, z0 + 0.5, x1 - 0.5, y1 + 0.02, z1 - 0.5, bev=0.05)
        elif abs(ax - 148.5) < 0.1:                   # its roof fan
            B(m, MID, x0, 1.0, z0, x1, y1 - 0.7, z1, bev=0.35)
            fan_top(m, cx, y1 - 0.75, cz, 2.6)
        elif abs(ax - 141.6) < 0.1:                   # the flue stack
            B(m, STONE2, x0, 1.0, z0, x1, y1 - 1.2, z1, bev=0.35)
            B(m, SLATE, x0 - 0.2, y1 - 1.25, z0 - 0.2, x1 + 0.2, y1 - 0.8, z1 + 0.2, bev=0.12)
            for zf, out in ((z0, -1), (z1, 1)): louvre_z(m, x0 + 0.7, x1 - 0.7, 2.0, y1 - 2.4, zf + out * 0.02, out, n=6)
            for xf, out in ((x0, -1), (x1, 1)): louvre_x(m, z0 + 0.7, z1 - 0.7, 2.0, y1 - 2.4, xf + out * 0.02, out, n=6)
            for (ox, oz) in ((-1.2, -1.2), (1.2, -1.2), (0.0, 1.2)):
                cyl(m, MID, cx + ox, y1 - 0.85, cz + oz, 0.75, 0.85, segs=14, bev=0.12)
                cyl(m, DARK, cx + ox, y1 - 0.1, cz + oz, 0.5, 0.12, segs=14, bev=0.02)
        elif abs(ax - 116.0) < 0.1:                   # the big chiller north of the hut
            B(m, SLATE, x0 - 0.2, 0, z0 - 0.2, x1 + 0.2, 0.6, z1 + 0.2, bev=0.12)
            B(m, STONE2, x0, 0.5, z0, x1, y1 - 0.5, z1, bev=0.4)
            B(m, SLATE, x0 - 0.15, y1 - 0.55, z0 - 0.15, x1 + 0.15, y1, z1 + 0.15, bev=0.12)
            for k in range(3):
                xx = x0 + 1.0 + k * (x1 - x0 - 2.0) / 3
                louvre_z(m, xx + 0.3, xx + (x1 - x0 - 2.0) / 3 - 0.3, 1.4, y1 - 1.4, z1 + 0.02, 1, n=4)
                louvre_z(m, xx + 0.3, xx + (x1 - x0 - 2.0) / 3 - 0.3, 1.4, y1 - 1.4, z0 - 0.02, -1, n=4)
            for xx in (cx - 5.0, cx + 5.0): fan_top(m, xx, y1, cz, 2.8)
        elif abs(ax - 141.0) < 0.1:                   # the small chiller at the north edge
            B(m, MID, x0, y0, z0, x1, y1 - 0.4, z1, bev=0.4)
            B(m, SLATE, x0 - 0.1, y1 - 0.45, z0 - 0.1, x1 + 0.1, y1, z1 + 0.1, bev=0.12)
            louvre_z(m, x0 + 0.6, x1 - 0.6, 1.0, y1 - 1.0, z1 + 0.02, 1, n=4)
        elif abs(ax - 171.9) < 0.2 or abs(ax - 146.0) < 0.1:   # duct runs
            B(m, STONE2, x0, y0, z0, x1, y1 - 0.35, z1, bev=0.35)
            B(m, SLATE, x0 - 0.1, y1 - 0.4, z0 - 0.1, x1 + 0.1, y1, z1 + 0.1, bev=0.12)
        elif abs(ax - 144.0) < 0.1 or abs(ax - 138.0) < 0.1:   # the L of planters south of the spawns
            B(m, SLATE, x0 - 0.15, 0, z0 - 0.15, x1 + 0.15, 0.6, z1 + 0.15, bev=0.12)
            B(m, STONE2, x0, 0.5, z0, x1, y1 - 0.2, z1, bev=0.3)
            B(m, '6f675c', x0 + 0.35, y1 - 0.25, z0 + 0.35, x1 - 0.35, y1 + 0.02, z1 - 0.35, bev=0.05)
            L = max(x1 - x0, z1 - z0); n = max(1, int(L / 2.0))
            for k in range(n):                                                          # (the foliage sweep: leaf-card shrubs)
                f = (k + 0.5) / n
                bx_, bz_ = (x0 + (x1 - x0) * f, cz) if (x1 - x0) > (z1 - z0) else (cx, z0 + (z1 - z0) * f)
                leaf_bush(m, bx_, y1 + 0.7 + 0.15 * (k % 2), bz_, 1.25, seed=int(abs(bx_ * 7 + bz_ * 3)), n=10, ry=0.75)
        elif abs(ax - 122.0) < 0.1:                   # the vent cluster's base
            B(m, SLATE, x0, y0, z0, x1, y1, z1, bev=0.2)
            # (critic r3: "a thin pipe against the hut's wall beside a plain box with an overhanging cap") the cluster as
            # ONE plant unit: a stone plinth tying the tall cabinet, the low cabinet and a stout flue together (a bracket
            # from the flue into the tall one), a slate lid just proud of the tall one, framed grilles on its faces
            parts = [dbb(e) for e in DATA['dress'] if e['n'] == 'Solids' and (e['c'][0] < 0) == (s < 0) and 119.0 < abs(e['c'][0]) < 125.5
                     and abs(e['c'][0]) != ax and z0 - 0.5 < e['c'][2] < z1 + 0.5]
            stk = [p for p in parts if (p[3] - p[0]) < 2.0]
            tall = [p for p in parts if (p[3] - p[0]) >= 2.0 and (p[4] - p[1]) > 5.0]
            low = [p for p in parts if (p[3] - p[0]) >= 2.0 and 2.0 <= (p[4] - p[1]) <= 5.0]
            body = [fb(x0 + 0.3, 0.7, z0 + 0.3, x1 - 0.3, 1.4, z1 - 0.3)]
            for p in tall: body.append(fb(p[0], 1.0, p[2], p[3], 6.65, p[5]))
            for p in low: body.append(fb(p[0], 1.02, p[2], p[3], p[4] - 0.35, p[5]))
            for p in stk:
                scx, scz, sh = (p[0] + p[3]) / 2, (p[2] + p[5]) / 2 + 0.4, p[4]
                body.append(flathe([(0.0, 0.0), (1.2, 0.0), (1.2, 0.3), (1.0, 0.6), (0.95, 0.9), (0.95, sh - 1.4), (1.1, sh - 1.25), (1.1, sh - 0.9), (0.0, sh - 0.9)], scx, 0.0, scz, segs=24))
                if tall:
                    tz = tall[0][2] if tall[0][2] > scz else tall[0][5]
                    body.append(fb(scx - 0.3, 5.3, scz, scx + 0.3, 5.9, tz + (0.3 if tz > scz else -0.3)))
                fz(m, SLATE, [flathe([(0.0, sh - 0.95), (1.15, sh - 0.95), (1.3, sh - 0.7), (1.3, sh - 0.55), (0.85, sh - 0.2), (0.0, sh)], scx, 0.0, scz, segs=24)], bevel=0.04, segs=2, angle=35)
            fz(m, STONE2, body, bevel=0.2, segs=2, angle=35)
            for p in tall:
                fz(m, SLATE, [fb(p[0] - 0.2, 6.55, p[2] - 0.2, p[3] + 0.2, 7.15, p[5] + 0.2)], bevel=0.12, segs=2)
                for zf, out in ((p[2], -1), (p[5], 1)): louvre_z(m, p[0] + 0.5, p[3] - 0.5, 1.8, 5.8, zf + out * 0.02, out, n=5)
            for p in low:
                fz(m, SLATE, [fb(p[0] - 0.12, p[4] - 0.4, p[2] - 0.12, p[3] + 0.12, p[4], p[5] + 0.12)], bevel=0.1, segs=2)
                fan_top(m, (p[0] + p[3]) / 2, p[4], (p[2] + p[5]) / 2, 1.2)
        elif 119.0 < ax < 125.5 and any(abs(abs(e['c'][0]) - 122.0) < 0.1 and abs(e['c'][2] - az) < 5.0 for e in DATA['dress'] if e['n'] == 'Solids'):
            pass                                       # (drawn with the cluster's base, above)
        elif 119.0 < ax < 125.0:                      # its stacks
            if sx < 2.0:                              # (critic r2: thin) a stout stack: a flared foot, two bands, a cowled top
                fz(m, STONE2, [flathe([(0.0, 0.0), (1.35, 0.0), (1.35, 0.3), (1.1, 0.6), (1.05, 0.9), (1.05, y1 - 1.4), (1.2, y1 - 1.25), (1.2, y1 - 0.9), (0.0, y1 - 0.9)], cx, 0.8 - 0.8, cz, segs=24)], bevel=0.05, segs=2, angle=35)
                fz(m, SLATE, [flathe([(0.0, y1 - 0.95), (1.25, y1 - 0.95), (1.4, y1 - 0.7), (1.4, y1 - 0.55), (0.9, y1 - 0.2), (0.0, y1)], cx, 0.0, cz, segs=24)], bevel=0.04, segs=2, angle=35)
            elif sy < 2.0:
                B(m, SLATE, x0, y0, z0, x1, y1, z1, bev=0.25)
            else:
                B(m, MID, x0, 0.8, z0, x1, y1 - 0.4, z1, bev=0.35)
                B(m, SLATE, x0 - 0.1, y1 - 0.45, z0 - 0.1, x1 + 0.1, y1, z1 + 0.1, bev=0.12)
        elif abs(ax - 102.0) < 0.1:                   # the roof fan over v1's hidden box
            B(m, MID, x0, 0, z0, x1, y1 - 0.7, z1, bev=0.4)
            fan_top(m, cx, y1 - 0.75, cz, 2.6)
        elif abs(ax - 114.0) < 0.1:                   # the ridge rooflight (critic r2: "loose slats on a box"): ONE stone curb,
            fcarve(m, STONE2, [fb(x0, y0, z0, x1, y1 - 0.2, z1)], [fb(x0 + 0.55, y1 - 0.65, z0 + 0.55, x1 - 0.55, y1 + 1, z1 - 0.55)], bevel=0.2, segs=2, cut_bevel=0.03)   # the glazing set in it,
            fall(m, GLASS, [fb(x0 + 0.57, y1 - 0.62, z0 + 0.57, x1 - 0.57, y1 - 0.5, z1 - 0.57)], kind='glass')                                                          # its bars running
            fz(m, SLATE, [fb(x0 + 0.4, y1 - 0.52, zz - 0.16, x1 - 0.4, y1 - 0.3, zz + 0.16) for zz in [z0 + 0.55 + k * (z1 - z0 - 1.1) / 4 for k in range(1, 4)]] +   # into the curb
                         [fb(cx - 0.16, y1 - 0.52, z0 + 0.4, cx + 0.16, y1 - 0.3, z1 - 0.4)], bevel=0.05, segs=1)
        else:
            cabinet(m, x0, y0, z0, x1, y1, z1)
            print('DRESS (cabinet)', d)
    for i in ((58, 357) if s < 0 else (119,)):        # v1's hidden boxes under the rooflight and the fan
        x0, y0, z0, x1, y1, z1 = bb(i)
        B(m, STONE2, x0, y0, z0, x1, y1, z1, bev=0.25)
    if s < 0: water_tower(m)
    else: east_extras(m)

def cabinet(m, x0, y0, z0, x1, y1, z1):
    """a service cabinet on a plain box (batch 4: "bare cubes as clutter"): ONE body with a sunk door on its long faces
    (a handle in each), a drip cap; a low box becomes a roof hatch: a curb with its lid let in"""
    if y1 - y0 < 1.2:
        fcarve(m, MID, [fb(x0, y0, z0, x1, y1, z1)], [fb(x0 + 0.35, y1 - 0.12, z0 + 0.35, x1 - 0.35, y1 + 1, z1 - 0.35)], bevel=0.15, segs=2, cut_bevel=0.03)
        fall(m, STONE2, [fb(x0 + 0.38, y1 - 0.13, z0 + 0.38, x1 - 0.38, y1 - 0.06, z1 - 0.38)])
        return
    along_x = (x1 - x0) >= (z1 - z0)
    cuts, doors = [], []
    for s in (-1, 1):
        if along_x:
            zf = z1 if s > 0 else z0
            cuts.append(fb(x0 + 0.35, y0 + 0.45, zf - s * 0.1, x1 - 0.35, y1 - 0.6, zf + s * 1.0))
            doors.append((s, zf))
        else:
            xf = x1 if s > 0 else x0
            cuts.append(fb(xf - s * 0.1, y0 + 0.45, z0 + 0.35, xf + s * 1.0, y1 - 0.6, z1 - 0.35))
            doors.append((s, xf))
    fcarve(m, MID, [fb(x0, y0, z0, x1, y1 - 0.25, z1), fb(x0 - 0.12, y1 - 0.3, z0 - 0.12, x1 + 0.12, y1, z1 + 0.12)], cuts, bevel=0.15, segs=2, cut_bevel=0.03)
    for (s, f) in doors:
        if along_x:
            fall(m, STONE2, [fb(x0 + 0.38, y0 + 0.48, f - s * 0.09, x1 - 0.38, y1 - 0.63, f - s * 0.05)])
            fall(m, DARK, [fb(x1 - 0.75, (y0 + y1) / 2 - 0.3, f - s * 0.06, x1 - 0.62, (y0 + y1) / 2 + 0.3, f + s * 0.06, bev=0.03)])
        else:
            fall(m, STONE2, [fb(f - s * 0.09, y0 + 0.48, z0 + 0.38, f - s * 0.05, y1 - 0.63, z1 - 0.38)])
            fall(m, DARK, [fb(f - s * 0.06, (y0 + y1) / 2 - 0.3, z1 - 0.75, f + s * 0.06, (y0 + y1) / 2 + 0.3, z1 - 0.62, bev=0.03)])

def _rect_cut(cx, cz, hw, inset, y0, y1, out=1.0):
    """a square frame round a pier of half width hw: from hw - inset out to hw + out (a groove cutter, or with a negative
    out a let-in band)"""
    bm = bmesh.new()
    a, b = hw - inset, hw + out
    po = [(-b, -b), (b, -b), (b, b), (-b, b)]; pi = [(-a, -a), (a, -a), (a, a), (-a, a)]
    o0 = [bm.verts.new((cx + x, y0, cz + z)) for (x, z) in po]; o1 = [bm.verts.new((cx + x, y1, cz + z)) for (x, z) in po]
    i0 = [bm.verts.new((cx + x, y0, cz + z)) for (x, z) in pi]; i1 = [bm.verts.new((cx + x, y1, cz + z)) for (x, z) in pi]
    for k in range(4):
        j = (k + 1) % 4
        bm.faces.new((o0[k], o0[j], o1[j], o1[k])); bm.faces.new((i0[j], i0[k], i1[k], i1[j]))
        bm.faces.new((o1[k], o1[j], i1[j], i1[k])); bm.faces.new((o0[j], o0[k], i0[k], i0[j]))
    return F.bm_solid(bm)

def water_tower(m):
    """the water tower: ONE stone stand (four legs with feet, the ring beam, X-braces seated in the legs), the tank with
    its banding and roof"""
    legs = []
    stand = []
    for i in (335, 360, 367, 390):
        x0, y0, z0, x1, y1, z1 = bb(i)
        cxl, czl = (x0 + x1) / 2, (z0 + z1) / 2
        legs.append((cxl, czl, y0, y1))
        stand.append(fsq([(0.0, 0.0), (1.0, 0.0), (1.0, 0.35), (0.85, 0.6), (0.82, y1 - y0), (0.0, y1 - y0)], cxl, y0, czl))
    stand += [fb(-160.6, 12.3, 31.4, -151.4, 13.3, 32.8), fb(-160.6, 12.3, 39.2, -151.4, 13.3, 40.6),   # (the ring beam: the short
              fb(-160.5, 12.34, 32.7, -159.3, 13.26, 39.3), fb(-152.7, 12.34, 32.7, -151.5, 13.26, 39.3)]   #  sides a hair inside: no coplanar faces)
    mx, mz = sum(l[0] for l in legs) / 4, sum(l[1] for l in legs) / 4
    legs.sort(key=lambda l: math.atan2(l[1] - mz, l[0] - mx))                        # (round the square, so braces span its sides)
    ly0 = min(l[2] for l in legs)
    for (a, b) in ((0, 1), (1, 2), (2, 3), (3, 0)):
        (xa, za, _, _), (xb, zb, _, _) = legs[a], legs[b]
        span = math.hypot(xb - xa, zb - za)
        if span < 1.0: continue
        yaw = math.atan2(zb - za, xb - xa)
        hgt = 12.3 - (ly0 + 1.0)
        dia = math.hypot(span, hgt)
        tilt = math.atan2(hgt, span)
        for s in (1, -1):
            stand.append(fb(-dia / 2, -0.22, -0.22, dia / 2, 0.22, 0.22, M=Tr((xa + xb) / 2, (ly0 + 1.0 + 12.3) / 2, (za + zb) / 2) @ Ry(-yaw) @ Rz(s * tilt)))
    fz(m, STONE2, stand, bevel=0.1, segs=2, angle=35)
    x0, y0, z0, x1, y1, z1 = bb(9)
    fz(m, TRIM, [fb(x0, y0, z0, x1, y1, z1)], bevel=0.2, segs=2)
    x0, y0, z0, x1, y1, z1 = bb(23)
    cxt, czt = (x0 + x1) / 2, (z0 + z1) / 2
    fcarve(m, MID, [fc(cxt, y0, czt, 4.9, y1 - y0, segs=40)], [_ring_cut(cxt, czt, 4.75, 6.0, yy, yy + 0.7) for yy in (y0 + 2.5, y0 + 6.5)],
           bevel=0.35, segs=3, cut_bevel=0.03)
    for yy in (y0 + 2.5, y0 + 6.5):
        fall(m, SLATE, [_ring_body(cxt, czt, 4.78, 4.95, yy + 0.03, yy + 0.67)])
    bb(333)
    fz(m, SLATE, [flathe([(0.0, 0.0), (5.2, 0.0), (5.2, 0.4), (3.0, 1.9), (0.9, 2.6), (0.0, 2.7)], cxt, y1, czt, segs=40)], bevel=0.06, segs=2, angle=35)

def _ring_body(cx, cz, r0, r1, y0, y1, segs=40):
    """a closed annulus r0..r1 from y0 to y1 (a cutter or a let-in band)"""
    bm = bmesh.new()
    prof = [(r0, y0), (r1, y0), (r1, y1), (r0, y1)]
    rings = [[bm.verts.new((cx + r * math.cos(2 * math.pi * k / segs), y, cz + r * math.sin(2 * math.pi * k / segs))) for (r, y) in prof] for k in range(segs)]
    for k in range(segs):
        a_, b_ = rings[k], rings[(k + 1) % segs]
        for j in range(4): bm.faces.new((a_[j], b_[j], b_[(j + 1) % 4], a_[(j + 1) % 4]))
    return F.bm_solid(bm)

def _ring_cut(cx, cz, r0, r1, y0, y1): return _ring_body(cx, cz, r0, r1, y0, y1)

def east_extras(m):
    # the hot tub: stone walls round it, a coping, water
    walls = [bb(i) for i in (82, 120, 121, 409)]
    lo = [min(w[k] for w in walls) for k in range(3)]; hi = [max(w[k + 3] for w in walls) for k in range(3)]
    fz(m, STONE, [fb(w[0] - 0.15, w[1], w[2] - 0.15, w[3] + 0.15, w[4] - 0.35, w[5] + 0.15) for w in walls], bevel=0.2, segs=2)   # (critic r2: one tub)
    fcarve(m, TRIM, [fb(lo[0] - 0.4, hi[1] - 0.4, lo[2] - 0.4, hi[0] + 0.4, hi[1] + 0.04, hi[2] + 0.4)],
           [], bevel=0.15, segs=2, cuts1=[fb(lo[0] + 1.15, hi[1] - 2.0, lo[2] + 1.15, hi[0] - 1.15, hi[1] + 1.0, hi[2] - 1.15)])     # ONE coping
    fz(m, STONE2, [fb(145.02, 0.0, 28.02, 146.4, 0.95, 37.98)], bevel=0.1, segs=2); fz(m, STONE2, [fb(153.6, 0.0, 28.02, 154.98, 0.95, 37.98)], bevel=0.1, segs=2)     # the seat ledges inside
    fz(m, STONE2, [fb(147.0, 0.0, hi[2] + 0.05, 153.0, 0.9, hi[2] + 2.0), fb(147.5, 0.3, hi[2] + 0.1, 152.5, 1.8, hi[2] + 1.0)], bevel=0.12, segs=2)   # two steps outside
    B(m, POOL, 145.0, 0.0, 28.0, 155.0, 0.4, 38.0, bev=0.05)
    light('point', 150, 2.6, 33, (0, 1, 0), 0.6, 10, 0, 'dff4f2')
    # loungers under parasols by the east parapet
    for i in (50, 103, 53):
        x0, y0, z0, x1, y1, z1 = bb(i)
        lounger_at(m, x0, y0, z0, x1, y1, z1, 'x', 1)
    for i in (143, 384, 385):
        x0, y0, z0, x1, y1, z1 = bb(i)
        cxp, czp = (x0 + x1) / 2, (z0 + z1) / 2
        fz(m, SLATE, [flathe([(0.0, 0.0), (0.85, 0.0), (0.85, 0.2), (0.4, 0.45), (0.3, 0.55), (0.3, y1 - y0 - 0.45), (0.0, y1 - y0 - 0.45)], cxp, y0, czp, segs=20)], bevel=0.04, segs=2, angle=35)   # (a stouter pole on a weighted base)
        fz(m, FAB, [flathe([(0.0, y1 - 0.8), (2.95, y1 - 0.8), (2.95, y1 - 0.55), (1.7, y1 - 0.08), (0.45, y1 + 0.14), (0.0, y1 + 0.2)], cxp, 0.0, czp, segs=32)], bevel=0.0)
    # the plant room (v1's shed)
    x0, y0, z0, x1, y1, z1 = bb(96)
    B(m, SLATE, x0 - 0.3, y0, z0 - 0.3, x1 + 0.3, y0 + 0.7, z1 + 0.3, bev=0.15)
    B(m, STONE, x0, y0 + 0.6, z0, x1, y1, z1, bev=0.3)
    rx0, ry0, rz0, rx1, ry1, rz1 = bb(44)
    B(m, SLATE, rx0, ry0 - 0.2, rz0, rx1, ry1, rz1, bev=0.18)
    B(m, TRIM, x0 + 3.0, y0 + 0.7, z0 - 0.4, x0 + 8.0, y0 + 6.6, z0 + 0.05, bev=0.18)
    B(m, '6d7178', x0 + 3.6, y0 + 0.7, z0 - 0.5, x0 + 7.4, y0 + 6.0, z0 - 0.2, bev=0.06)
    louvre_x(m, z0 + 2.0, z1 - 2.0, y0 + 2.0, y1 - 1.5, x0 - 0.02, -1)
    wall_lamp(m, x0 + 5.5, 7.0, z0, (0, -1), b=0.8, rng=12)

# ================================================================ pads
def pads():
    m = 'r3_pads'
    for (x, y, z, vx, vy, vz) in DATA['pads']:
        B(m, SLATE, x - 4.3, y, z - 4.3, x + 4.3, y + 0.32, z + 4.3, bev=0.3)
        B(m, TRIM, x - 4.0, y + 0.28, z - 4.0, x + 4.0, y + 0.4, z + 4.0, bev=0.12)
        B(m, CYAN, x - 3.3, y + 0.36, z - 3.3, x + 3.3, y + 0.46, z + 3.3, bev=0.18, kind='neon')
        a = math.atan2(vz, vx)                          # a chevron on the pad, pointing where it throws you
        ca, sa = math.cos(a), math.sin(a)
        def R(u, v): return (x + u * ca - v * sa, z + u * sa + v * ca)
        for off in (-1.1, 0.9):
            pts = [R(off - 0.7, -2.0), R(off + 0.5, 0.0), R(off - 0.7, 2.0), R(off - 1.5, 2.0), R(off - 0.3, 0.0), R(off - 1.5, -2.0)]
            poly(m, '1f8fb0', pts, y + 0.45, y + 0.5, bev=0.0)
        light('point', x, y + 1.6, z, (0, 1, 0), 0.9, 10, 0, '9fe8ff')

# ================================================================ build it all
def build_all():
    towers(); floors(); parapets(); stairs(); bridge(); penthouse(); pooldeck(); service()
    for s in (-1, 1): spawn_roof(s)
    pads()
    left = sorted(set(BX) - DONE)
    for i in left:                                     # anything not dressed yet: a plain bevelled block, and say so
        b = BX[i]
        x0, y0, z0, x1, y1, z1 = bb(i)
        if b['t'] >= 1: continue
        B('r3_misc', MID, x0, y0, z0, x1, y1, z1, bev=0.25)
    print('UNDRESSED (plain)', [(i, BX[i]['n']) for i in left])

# ================================================================ output
def fmt(v):
    s = ('%.3f' % v).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '', '-') else s

def write_luau(path):
    L = ['-- GENERATED by tools/roblox/rooftop3_models.py: do not edit by hand. Rooftop v3\'s origin and lights, in studs',
         '-- local to the arena (v1\'s own frame). ServerStorage.PolishBackup.RooftopV3 builds the arena from this, the kit',
         '-- "rooftop3" (the meshes the same script made) and v1\'s own collision (copied live from workspace.Map.Rooftop).',
         'return {',
         '\torigin = Vector3.new(%s, %s, %s),' % tuple(fmt(v) for v in ORIGIN),
         '\tkillY = %s,' % fmt(KILL_Y),
         '\tv1Boxes = %d, -- v1\'s Solid boxes the kit was dressed from (R.check() compares)' % len(DATA['boxes']),
         '\t-- { "spot" | "point", x, y, z, direction x, y, z, brightness, range, angle, colour }',
         '\tlights = {']
    for (k, p, d, b, r, a, col) in LIGHTS: L.append('\t\t{ "%s", %s, "%s" },' % (k, ', '.join(fmt(x) for x in (*p, *d, b, r, a)), col))
    L.append('\t},')
    L.append('}')
    with open(path, 'w', newline='\n') as f: f.write('\n'.join(L) + '\n')
    print('WROTE %s: %d lights' % (path, len(LIGHTS)))

def flush(budget=15000):
    """every (model, look) pile into meshes of at most `budget` triangles: '<model><n>__<kind>_<hex>'"""
    count, objs, total = {}, [], 0
    for (model, key), items in sorted(PIECES.items()):
        groups, tris = [[]], 0
        for bm, M in items:
            t = sum(len(f.verts) - 2 for f in bm.faces)
            if groups[-1] and tris + t > budget: groups.append([]); tris = 0
            groups[-1].append((bm, M)); tris += t
        for g in groups:
            n = count.get(model, 0); count[model] = n + 1
            name = '%s%d__%s' % (model, n, key)
            bmain = bmesh.new()
            for bm, M in g:
                tmp = bpy.data.meshes.new('tmp'); bm.to_mesh(tmp); tmp.transform(P @ M)
                bmain.from_mesh(tmp); bpy.data.meshes.remove(tmp)
            me = bpy.data.meshes.new(name); bmain.to_mesh(me); bmain.free()
            for p in me.polygons: p.use_smooth = True
            ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
            wn = ob.modifiers.new('wn', 'WEIGHTED_NORMAL'); wn.keep_sharp = True; wn.weight = 60
            mt = bpy.data.materials.new(name); mt.use_nodes = True
            kind, h = key.split('_')
            rgb = [rbxglb.lin(c) for c in rbxglb.hex_rgb(h)]
            bsdf = mt.node_tree.nodes['Principled BSDF']
            bsdf.inputs['Base Color'].default_value = (rgb[0], rgb[1], rgb[2], 1)
            bsdf.inputs['Roughness'].default_value = 0.75 if kind == 'plastic' else 0.15
            if kind == 'neon':
                bsdf.inputs['Emission Color'].default_value = (rgb[0], rgb[1], rgb[2], 1)
                bsdf.inputs['Emission Strength'].default_value = 3.0
            if kind in ('glass', 'water'):
                bsdf.inputs['Alpha'].default_value = 0.55
            if kind == 'leaf':
                bsdf.inputs['Roughness'].default_value = 0.95
                atlas = OP.K.LEAF_ATLAS('leaf')
                if atlas:
                    nt = mt.node_tree
                    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = bpy.data.images.load(atlas, check_existing=True)
                    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
                    mix.inputs['Factor'].default_value = 1.0
                    nt.links.new(tex.outputs['Color'], mix.inputs[6])
                    mix.inputs[7].default_value = (min(1, rgb[0] * 2.2), min(1, rgb[1] * 2.2), min(1, rgb[2] * 2.2), 1)
                    nt.links.new(mix.outputs[2], bsdf.inputs['Base Color'])
                    nt.links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
                mt.use_backface_culling = False
                for p_ in me.polygons: p_.use_smooth = False
            me.materials.append(mt)
            objs.append(ob)
            ntri = sum(len(p.vertices) - 2 for p in me.polygons); total += ntri
    print('MESHES %d, triangles %d, models: %s' % (len(objs), total, ', '.join('%s x%d' % kv for kv in sorted(count.items()))))
    return objs

VIEWS = [  # name, camera (Roblox, v1 frame), look at, lens
    ('T', (60, 150, 190), (0, -10, 0), 24),
    ('A', (-168, 5.5, 0), (-60, 2, 0), 18),
    ('M', (-55, -6.5, 60), (0, -4, -2), 18),
    ('S', (-128, 5.5, -40), (-100, 1, 25), 18),
    ('B', (-100, 5.5, -42), (40, 0, -42), 20),
    ('P', (-24, -6.5, 12), (10, -8, -24), 16),
    ('D', (168, 5.5, 0), (60, 2, 0), 18),
]
def render_previews(folder):
    os.makedirs(folder, exist_ok=True)
    sc = bpy.context.scene
    cam_data = bpy.data.cameras.new('cam'); cam_data.clip_end = 4000
    cam = bpy.data.objects.new('cam', cam_data); sc.collection.objects.link(cam)
    sc.camera = cam
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.2; sun.angle = 0.15; sun.color = (1.0, 0.92, 0.82)
    so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(50), 0, math.radians(-130))
    w = bpy.data.worlds.new('w'); w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.55, 0.6, 0.7, 1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.9
    sc.world = w
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = False
    sc.render.resolution_x, sc.render.resolution_y = 1000, 560
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'JPEG'
    for (name, cp, tp, lens) in VIEWS:
        if '--views' in FLAGS and name not in os.environ.get('R3VIEWS', name): continue
        c = P @ Vector((cp[0], cp[1], cp[2], 1)); t = P @ Vector((tp[0], tp[1], tp[2], 1))
        cam.location = c.xyz
        cam.rotation_euler = (t.xyz - c.xyz).to_track_quat('-Z', 'Y').to_euler()
        cam_data.lens = lens
        sc.render.filepath = os.path.join(folder, 'v3_%s.jpg' % name)
        bpy.ops.render.render(write_still=True)
        print('RENDERED', sc.render.filepath)

bpy.ops.wm.read_factory_settings(use_empty=True)
build_all()
write_luau(LUAU_OUT)
# no flicker: faces of different looks that share a plane are pushed apart (tools/roblox/zfightfix.py, 16 Nov)
import zfightfix
leaves = {k_: PIECES.pop(k_) for k_ in [k_ for k_ in PIECES if k_[1].startswith('leaf_')]}     # (cards cross by design)
zfightfix.fix(PIECES)
PIECES.update(leaves)
flush()
if PREVIEW:
    try: render_previews(PREVIEW)
    except Exception as e: print('PREVIEW FAILED', e)
for mt in bpy.data.materials:              # (the leaf picture never goes into the upload)
    if mt.use_nodes and '__leaf_' in mt.name:
        for nd in [nd for nd in mt.node_tree.nodes if nd.type in ('TEX_IMAGE', 'MIX')]: mt.node_tree.nodes.remove(nd)
if '--no-glb' not in FLAGS:
    rbxglb.turn_for_roblox()
    out = os.path.join(OUT_DIR, 'rooftop3.glb')
    print('WROTE %s %d bytes' % (out, rbxglb.export_glb(out)))
