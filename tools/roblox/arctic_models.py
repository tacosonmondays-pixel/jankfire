# ARCTIC CABIN (18 Nov 2026): the kit for the layout in arctic_layout.py. The owner: "make an artic cabin".
# A quiet snowed-in compound in our chunky style: snow off-white with a cool grey-blue shade (never pure white), ice a
# pale grey-blue, grey rock, weathered log browns with light chinking, dark green pines frosted on top. One accent: a
# muted barn red on the outbuildings' doors and trims, the cabin's shutters and the boat. Warm lamps inside. No text,
# logos or digits anywhere; nothing painted on a floor you fight on.
#
# run: blender -b --factory-startup -P tools/roblox/arctic_models.py -- <out_dir> [preview_dir] [--no-glb] [--no-preview]
#   writes <out_dir>/arctic.glb and roblox/studio-tools/ArcticCabinLayout.luau
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
import arenakit as K
from arenakit import B, Bc, cyl, cylx, cylz, lathe, poly, plate, light, put, Tr, Ry
import arctic_layout as L

OUT_DIR = K.ARGS[0] if K.ARGS else os.path.join(K.HERE, 'out_arctic')
PREVIEW = K.ARGS[1] if len(K.ARGS) > 1 else None
os.makedirs(OUT_DIR, exist_ok=True)
LAYOUT = os.path.normpath(os.path.join(K.HERE, '..', '..', 'roblox', 'studio-tools', 'ArcticCabinLayout.luau'))
INFO = dict(name='ArcticCabin', title='ARCTIC CABIN', look='arctic', mapId='arctic', kit='arctic',
            about='a new arena: a snowed-in log cabin compound in a mountain valley, a ridge, a frozen pond',
            origin=(0, 0, -54000), killY=-150, centreX=0, maxTeam=0)
rnd = random.Random(1812)
for _ob in list(bpy.data.objects): bpy.data.objects.remove(_ob, do_unlink=True)

def B1(*a, **k):
    """a small detail box: one bevel segment (half the triangles)"""
    k.setdefault('segs', 1)
    return B(*a, **k)

# ---------------------------------------------------------------- palette (quiet: snow, rock, wood; one muted barn red)
SNOW, SNOW2, SNOWLIP, FROST = 'd6dbdf', 'cdd3d8', 'dde1e4', 'd2d9dd'
ICE, ICE2 = 'abbdc7', '9fb2bd'
ROCK, ROCK2, ROCKD = '80848a', '75797f', '696d73'
LOG, LOG2, CHINK = '7a5c44', '6f533e', 'b3a896'
PLANK, PLANK2, PLANK3 = '9a7c60', '86694f', 'a88b6e'
BOARD, BOARD2 = '7b6a5c', '6c5d51'
ACCENT, ACCENT2 = '8a4b44', '7a433d'
TRIMD = '574233'
STONE, STONE2 = '8a8b8e', '7a7b7f'
IRON = '46474a'
PINE, PINE2, TRUNK = '45584a', '4e6250', '5b4637'
FABRIC, WOOL = 'b4ada3', '8c877f'
GLOW, EMBER = 'f3d6aa', 'e09a5e'
ENDGRAIN = 'b49671'
FAR, FAR2, FARROCK = 'cfd6dc', 'c2cad1', 'a4abb3'

HIT = {k: v for k, v in L.MATS.items()}
P0 = L.POND
# ---------------------------------------------------------------- one-piece builders (3 Dec 2026, the batch 4 prop audit; the owner: "can
# they be one piece? it looks ugly when you can tell they're like 3 different pieces, and they're not even aligned correctly")
from onepiece import fz, fcarve, fall, fb, flathe, fcyY, frod, prism_z, prism_x, FK, UP as OUP
import onepiece as OP
from mathutils import noise

def facet_rock(m, col, x0, y0, z0, x1, y1, z1, seed, sub=2, snow=True, yaw=0.0):
    """a rock (critic r1: "crumpled facets", "concrete boxes with a slab"): ONE faceted, crisp boulder filling the box
    (never past it), its bottom flat; a snow mantle following its top facets, not a slab"""
    rr = random.Random(seed)
    w, h, d = x1 - x0, y1 - y0, z1 - z0
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(13.0), verts=bm.verts, edges=bm.edges)
    for v in bm.verts:
        j = rr.uniform(0.88, 1.0)
        v.co = Vector((v.co.x * j, (max(v.co.y, -0.5) + 0.5) / 1.5 * j, v.co.z * j))
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    cap = bm.copy() if snow else None
    for e in bm.edges: e.smooth = False
    M = Tr((x0 + x1) / 2, y0, (z0 + z1) / 2) @ Ry(yaw) @ Matrix.Diagonal((w / 2, h, d / 2, 1.0))
    put(m, 'plastic', col, bm, M)
    if cap is not None:
        # the snow: the rock's own skin, a hair bigger, cut off below its shoulders and closed: it lies ON the facets
        for v in cap.verts: v.co = Vector((v.co.x * 1.035, v.co.y * 1.02 + 0.03, v.co.z * 1.035))
        cut = 0.62 + rr.uniform(-0.06, 0.06)
        res = bmesh.ops.bisect_plane(cap, geom=cap.verts[:] + cap.edges[:] + cap.faces[:], plane_co=(0, cut, 0), plane_no=(0, 1, 0), clear_inner=True)
        edges = [e for e in res['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
        if edges: bmesh.ops.edgeloop_fill(cap, edges=edges)
        bmesh.ops.recalc_face_normals(cap, faces=cap.faces)
        for e in cap.edges: e.smooth = False
        put('ac_snow', 'plastic', SNOW, cap, M)


# ================================================================ helpers
def hemi(model, col, cx, cz, rx, rz, h, yaw=0.0, y0=0.0, us=16, vs=8, lean=0.0):
    """a dome (a drift, a mound): the top half of an ellipsoid rx x h x rz standing on y0, turned yaw degrees, its top
    leaning `lean` of rx along its local x (a windswept drift)"""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=us, v_segments=vs, radius=1.0)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(-math.pi / 2, 4, 'X'))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -1e-4], context='VERTS')
    if lean:
        for v in bm.verts: v.co.x += lean * v.co.y
    M = Tr(cx, y0, cz) @ Ry(math.radians(yaw)) @ Matrix.Diagonal((rx, h, rz, 1.0))
    put(model, 'plastic', col, bm, M)

def rockbox(model, col, x0, y0, z0, x1, y1, z1, rng_, cuts=1, jit=0.16, capy=None, capz=None, cap=1.2):
    """a rock block inside the box x0..x1, y0..y1, z0..z1: the box cut into a grid and every point on its faces pulled
    in (edges and corners more), so it reads as rock and never pokes out of its hit box. capy / capz: the most a top or
    front face may sink (a rock you stand on, a cliff face)"""
    sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
    if min(sx, sy, sz) < 1e-3: return
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    hs = (sx / 2, sy / 2, sz / 2)
    caps = [cap, cap if capy is None else capy, cap if capz is None else capz]
    for v in bm.verts:
        on = [abs(abs(v.co[k]) - hs[k]) < 1e-4 for k in range(3)]
        amt = jit * (0.35 + 0.65 * rng_.random()) * (1.0 if sum(on) >= 2 else 0.45)
        for k in range(3):
            if on[k]:
                d = min(amt * hs[k], caps[k], hs[k] * 0.4)
                v.co[k] -= math.copysign(d, v.co[k])
    put(model, 'plastic', col, bm, Tr((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))

def peak(cx, cz, R, H, yaw, y0=-2.0):
    """a far mountain: a seven-sided rock cone, snow on its upper half"""
    M = Tr(cx, 0, cz) @ Ry(yaw)
    cyl('ac_far', FARROCK, 0, y0, 0, R, H, segs=7, bev=0.0, r2=R * 0.05, M=M)
    f = 0.3
    cyl('ac_far', FAR, 0, y0 + H * f, 0, R * 0.74, H * (1 - f) + 0.6, segs=7, bev=0.0, r2=R * 0.045, M=M)

def up_faces(bm):
    for f in bm.faces:
        f.normal_update()
        if f.normal.y < 0: f.normal_flip()

def ell(a, b, t, cx=P0[0], cz=P0[1]):
    return (cx + a * math.cos(t), cz + b * math.sin(t))

def band(model, col, rings, n=96):
    """a ring band round the pond: rings [(d, y)] are ellipses (a + d, b + d) at height y, joined by quads"""
    bm = bmesh.new()
    vs = []
    for (d, y) in rings:
        ring_ = []
        for i in range(n):
            px, pz = ell(P0[2] + d, P0[3] + d, 2 * math.pi * i / n)
            ring_.append(bm.verts.new((px, y, pz)))
        vs.append(ring_)
    for r0, r1 in zip(vs, vs[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    up_faces(bm)
    put(model, 'plastic', col, bm)

def snowcap(x0, y1, z0, x1, z1, th=0.35, inset=0.15, col=FROST, model='ac_snow', bev=0.18):
    """a soft snow cap on top of something whose top is y1"""
    B1(model, col, x0 + inset, y1 - 0.05, z0 + inset, x1 - inset, y1 + th, z1 - inset, bev=min(bev, th * 0.45))

# ================================================================ the ground: a band round the pond out to the edge, the rim, the ice
def ground():
    m = 'ac_ground'
    a, b = P0[2] + 3.0, P0[3] + 3.0
    cx, cz = P0[0], P0[1]
    X, Z0, Z1 = L.X_EDGE, L.CLIFF, L.Z_EDGE
    corners = [math.atan2(Z0 - cz, X - cx), math.atan2(Z1 - cz, X - cx), math.atan2(Z1 - cz, -X - cx), math.atan2(Z0 - cz, -X - cx)]
    angs = sorted(set([2 * math.pi * i / 128 for i in range(128)] + [c % (2 * math.pi) for c in corners]))
    bm = bmesh.new()
    inner, outer = [], []
    for t in angs:
        dx, dz = math.cos(t), math.sin(t)
        # the inner ring: the ellipse along this ray
        r_e = 1.0 / math.sqrt((dx / a) ** 2 + (dz / b) ** 2)
        inner.append(bm.verts.new((cx + r_e * dx, 0.0, cz + r_e * dz)))
        ts = []
        if abs(dx) > 1e-9: ts += [(X - cx) / dx, (-X - cx) / dx]
        if abs(dz) > 1e-9: ts += [(Z1 - cz) / dz, (Z0 - cz) / dz]
        tt = min(v for v in ts if v > 0)
        outer.append(bm.verts.new((cx + tt * dx, 0.0, cz + tt * dz)))
    n = len(angs)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((inner[i], inner[j], outer[j], outer[i]))
    up_faces(bm)
    put(m, 'plastic', SNOW, bm)
    # the ground past the old edge out beyond the walls (under the snowbanks and the pines), level with it
    E, ZE = L.X_EDGE, L.Z_EDGE
    for (x0, z0, x1, z1) in ((-E - 60, -ZE - 60, E + 60, -ZE), (-E - 60, ZE, E + 60, ZE + 60), (-E - 60, -ZE, -E, ZE), (E, -ZE, E + 60, ZE)):
        if z1 <= L.CLIFF and x0 > -E - 1 and x1 < E + 1: continue    # (behind the ridge: its rock covers it)
        B(m, SNOW2, x0, -1.0, z0, x1, 0.0, z1, bev=0.0)
    # the pond's rim (a soft snow lip) and the ice a little under the snow
    band(m, SNOWLIP, [(-0.8, -0.3), (0.6, 0.32), (2.0, 0.22), (3.0, 0.03), (3.8, -0.05)])
    pts = [ell(P0[2] + 0.2, P0[3] + 0.2, 2 * math.pi * i / 96) for i in range(96)]
    poly('ac_ice', ICE, pts, -0.8, -0.25, bev=0.0)
    # the island: a low snowy mound (its top flat at the hit box's 1.0)
    lathe('ac_ground', SNOWLIP, [(0, 1.0), (8.4, 1.0), (9.4, 0.7), (10.3, 0.2), (10.8, -0.3), (0, -0.3)], L.ISLAND[0], 0, L.ISLAND[1], segs=40)

# ================================================================ the ridge: three strata of rock, snow on every ledge, the knoll
def strata(x0, x1, y0, y1, face, depth, rng_, cols=(ROCK, ROCK2, ROCKD), m='ac_rock'):
    """a stratum's front: blocks along x, each a little recessed (0..0.45 behind the face) and its own grey"""
    x = x0
    while x < x1 - 0.01:
        w = min(x1 - x, 9.0 + rng_.random() * 13.0)
        if x1 - (x + w) < 4.0: w = x1 - x
        rec = rng_.random() * 0.45
        rockbox(m, cols[int(rng_.random() * len(cols))], x, y0, face - depth, x + w, y1, face - rec * 0.3, rng_, cuts=2, jit=0.18, capy=0.35, capz=0.45)
        x += w

def ridge():
    rr = random.Random(77)
    E = L.X_EDGE
    faces = [(-0.5, 5.0, L.CLIFF), (5.0, 10.0, L.CLIFF - 0.8), (10.0, L.RIDGE - 0.35, L.CLIFF - 1.6)]
    for (y0, y1, f) in faces:
        strata(-E, E, y0, y1, f, 12.0, rr)
    # snow on the two ledges and the whole top (a soft lip over the face)
    B('ac_snow', SNOW, -E, 4.9, L.CLIFF - 0.85, E, 5.25, L.CLIFF + 0.05, bev=0.12)
    B('ac_snow', SNOW, -E, 9.9, L.CLIFF - 1.65, E, 10.25, L.CLIFF - 0.75, bev=0.12)
    B('ac_snow', SNOW, -E, L.RIDGE - 0.4, -L.Z_EDGE, E, L.RIDGE, L.CLIFF - 1.3, bev=0.25)
    # the knoll: rock blocks on its four sides, snow on top
    k0, k1, kz0, kz1 = -14.0, 14.0, -96.0, -78.0
    strata(k0, k1, L.RIDGE - 0.2, L.KNOLL - 0.35, kz1, 18.0, rr)
    for x in (k0, k1 - 3.0):
        rockbox('ac_rock', ROCK2, x, L.RIDGE - 0.2, kz0, x + 3.0, L.KNOLL - 0.35, kz1 - 0.5, rr, capy=0.3, capz=0.4)
    rockbox('ac_rock', ROCKD, k0 + 3.0, L.RIDGE - 0.2, kz0, k1 - 3.0, L.KNOLL - 0.35, kz0 + 3.0, rr, capy=0.3, capz=0.4)
    B('ac_snow', SNOW, k0 - 0.1, L.KNOLL - 0.4, kz0 - 0.1, k1 + 0.1, L.KNOLL, kz1 + 0.2, bev=0.25)

# ================================================================ the cabin
CX, CZ0, CZ1, T, UP, WT, PART = L.CX, L.CZ0, L.CZ1, L.T, L.UP, L.WALLTOP, L.PART
CO = L.COURSE

def in_cabin(x0, z0, x1, z1):
    return x0 >= -CX - 0.01 and x1 <= CX + 0.01 and z0 >= CZ0 - 0.01 and z1 <= CZ1 + 0.01

def logs():
    m = 'ac_cabin'
    for b in L.SOLID:
        if b[6] != 'log': continue
        x0, y0, z0, x1, y1, z1 = b[:6]
        along_x = (x1 - x0) >= (z1 - z0)
        th = (z1 - z0) if along_x else (x1 - x0)
        r = max(0.62, th / 2)
        # the chinking behind the logs (seen in the grooves)
        if along_x: B(m, CHINK, x0, y0, z0 + 0.25, x1, y1, z1 - 0.25, bev=0.0)
        else: B(m, CHINK, x0 + 0.25, y0, z0, x1 - 0.25, y1, z1, bev=0.0)
        i0, i1 = int(round(y0 / CO)), int(round(y1 / CO))
        for i in range(i0, i1):
            yc = (i + 0.5) * CO
            col = LOG if (i + int(abs(x0 + z0))) % 3 else LOG2
            if along_x:
                a0, a1 = x0, x1
                outer = z1 <= CZ0 + T + 0.01 or z0 >= CZ1 - T - 0.01
                if outer and i % 2 == 0:            # the corners: these courses run past the side walls
                    if abs(a0 + CX) < 0.01: a0 -= 1.3
                    if abs(a1 - CX) < 0.01: a1 += 1.3
                cylx(m, col, a0, a1, yc, (z0 + z1) / 2, r, segs=8, bev=0.0)
            else:
                a0, a1 = z0, z1
                outer = x1 <= -CX + T + 0.01 or x0 >= CX - T - 0.01
                if outer and i % 2 == 1:
                    if abs(a0 - (CZ0 + T)) < 0.01: a0 = CZ0 - 1.3
                    if abs(a1 - (CZ1 - T)) < 0.01: a1 = CZ1 + 1.3
                cylz(m, col, a0, a1, (x0 + x1) / 2, yc, r, segs=8, bev=0.0)

def frames():
    """trim round every opening; shutters beside the cabin's outside windows; frames in the accent on the outbuildings"""
    for o in L.OPENS:
        ox0, oy0, oz0, ox1, oy1, oz1, kind = o
        cab = in_cabin(ox0, oz0, ox1, oz1)
        m, col = ('ac_trim', TRIMD) if cab else ('ac_out', ACCENT)
        thin_z = (oz1 - oz0) < (ox1 - ox0)
        e = 0.18
        w = 0.45
        if thin_z:
            parts = [(ox0 - w, oy1, ox1 + w, oy1 + w), (ox0 - w, oy0, ox0, oy1), (ox1, oy0, ox1 + w, oy1)]
            if kind == 'window': parts.append((ox0 - w, oy0 - w, ox1 + w, oy0))
            for (a0, b0, a1, b1) in parts: B1(m, col, a0, max(0.0, b0), oz0 - e, a1, b1, oz1 + e, bev=0.06)
        else:
            parts = [(oz0 - w, oy1, oz1 + w, oy1 + w), (oz0 - w, oy0, oz0, oy1), (oz1, oy0, oz1 + w, oy1)]
            if kind == 'window': parts.append((oz0 - w, oy0 - w, oz1 + w, oy0))
            for (a0, b0, a1, b1) in parts: B1(m, col, ox0 - e, max(0.0, b0), a0, ox1 + e, b1, a1, bev=0.06)
        # a plank lining in the cabin openings' reveals (over the logs' cut ends)
        if cab:
            lw = 0.22
            if thin_z:
                for (a0, a1) in ((ox0, ox0 + lw), (ox1 - lw, ox1)):
                    B1('ac_trim', PLANK2, a0, oy0, oz0 - 0.02, a1, oy1, oz1 + 0.02, bev=0.0)
                B1('ac_trim', PLANK2, ox0, oy1 - lw, oz0 - 0.02, ox1, oy1, oz1 + 0.02, bev=0.0)
                if oy0 > 0.5: B1('ac_trim', PLANK3, ox0 - 0.1, oy0, oz0 - 0.1, ox1 + 0.1, oy0 + lw, oz1 + 0.1, bev=0.0)
            else:
                for (a0, a1) in ((oz0, oz0 + lw), (oz1 - lw, oz1)):
                    B1('ac_trim', PLANK2, ox0 - 0.02, oy0, a0, ox1 + 0.02, oy1, a1, bev=0.0)
                B1('ac_trim', PLANK2, ox0 - 0.02, oy1 - lw, oz0, ox1 + 0.02, oy1, oz1, bev=0.0)
                if oy0 > 0.5: B1('ac_trim', PLANK3, ox0 - 0.1, oy0, oz0 - 0.1, ox1 + 0.1, oy0 + lw, oz1 + 0.1, bev=0.0)
        # shutters on the cabin's outside windows (the accent), open against the wall
        if cab and kind == 'window':
            hw = ((ox1 - ox0) if thin_z else (oz1 - oz0)) / 2
            if thin_z:
                if oz1 <= CZ0 + T + 0.01: c, s = oz0, -1
                elif oz0 >= CZ1 - T - 0.01: c, s = oz1, 1
                else: continue
                for (a0, a1) in ((ox0 - w - hw, ox0 - w), (ox1 + w, ox1 + w + hw)):
                    B1('ac_trim', ACCENT, a0, oy0, c + s * 0.02, a1, oy1, c + s * 0.3, bev=0.05)
                    for yy in (oy0 + (oy1 - oy0) * 0.3, oy0 + (oy1 - oy0) * 0.7):
                        B1('ac_trim', ACCENT2, a0 + 0.15, yy - 0.12, c + s * 0.28, a1 - 0.15, yy + 0.12, c + s * 0.38, bev=0.0)
            else:
                if ox1 <= -CX + T + 0.01: c, s = ox0, -1
                elif ox0 >= CX - T - 0.01: c, s = ox1, 1
                else: continue
                for (a0, a1) in ((oz0 - w - hw, oz0 - w), (oz1 + w, oz1 + w + hw)):
                    B1('ac_trim', ACCENT, c + s * 0.02, oy0, a0, c + s * 0.3, oy1, a1, bev=0.05)
                    for yy in (oy0 + (oy1 - oy0) * 0.3, oy0 + (oy1 - oy0) * 0.7):
                        B1('ac_trim', ACCENT2, c + s * 0.28, yy - 0.12, a0 + 0.15, c + s * 0.38, yy + 0.12, a1 - 0.15, bev=0.0)

def floors():
    m = 'ac_in'
    # the ground floor's boards, a hair over the snow plane under the house
    B(m, PLANK, -CX + T, 0.0, CZ0 + T, CX - T, 0.12, CZ1 - T, bev=0.0)
    # every upper floor, the gallery and the balcony: boards on top, joists under
    for b in L.SOLID:
        if b[6] != 'floor' or b[4] < 1.0: continue
        x0, y0, z0, x1, y1, z1 = b[:6]
        B(m, PLANK, x0, y1 - 0.35, z0, x1, y1, z1, bev=0.0)
        B(m, PLANK2, x0, y0, z0, x1, y1 - 0.35, z1, bev=0.0)
        if x1 - x0 > 8 and z1 - z0 > 5:
            x = x0 + 2.0
            while x < x1 - 1.0:
                B(m, PLANK2, x - 0.35, y0 - 0.7, z0 + 0.05, x + 0.35, y0, z1 - 0.05, bev=0.08)
                x += 4.0
    # the porch deck under the balcony
    B('ac_in', PLANK2, L.BAL[0], 0.0, L.BAL[1], L.BAL[2], 0.4, L.BAL[3], bev=0.06)
    for k in range(int((L.BAL[2] - L.BAL[0]) / 1.6)):
        x = L.BAL[0] + 0.8 + k * 1.6
        B('ac_in', PLANK, x - 0.72, 0.4, L.BAL[1], x + 0.72, 0.45, L.BAL[3], bev=0.0)
    # the ceiling under the roof, beams across the great room
    B(m, PLANK3, -CX + T, WT - 0.4, CZ0 + T, CX - T, WT, CZ1 - T, bev=0.0)
    for z in (-44.0, -38.0, -32.0, -26.0, -20.0, -14.0):
        B(m, PLANK2, -PART + 0.6, WT - 1.3, z - 0.45, PART - 0.6, WT - 0.4, z + 0.45, bev=0.12)

def stairs():
    for (x0, z0, x1, z1, ax, d, n, yf, mat) in L.STAIRS:
        stone = mat == 'stone' or (yf == 0 and n == int(L.RIDGE))
        m = 'ac_rock' if stone else ('ac_in' if in_cabin(x0, z0, x1, z1) else 'ac_yard')
        body, tread = (ROCK2, STONE) if stone else (PLANK2, PLANK)
        st_ = [b for b in L.SOLID if b[6] in ('step', 'stone') and b[0] >= x0 - 0.01 and b[3] <= x1 + 0.01 and b[2] >= z0 - 0.01 and b[5] <= z1 + 0.01 and b[4] - b[1] <= 20]
        outdoor_wood = (not stone) and (not in_cabin(x0, z0, x1, z1)) and len(st_) > 2
        for b in st_:
            if not outdoor_wood:
                B(m, body, b[0], b[1] - (0.3 if b[1] < 0.5 else 0.0), b[2], b[3], b[4] - 0.3, b[5], bev=0.0)
            B(m, tread, b[0], b[4] - 0.3, b[2], b[3], b[4], b[5], bev=0.08)
            if stone or not in_cabin(x0, z0, x1, z1):
                snowcap(b[0], b[4], b[2], b[3], b[5], th=0.12, inset=0.35, bev=0.05)
        if outdoor_wood:
            # (critic r2 6: "the step slabs stick out of a board skirt, no stringers") ONE stepped body under the treads, set
            # in and dark (the space under a stair), and a sloped stringer board along each side following the treads
            from onepiece import stair_profile
            ax_x = ax == 'x'
            c0_ = min((b[2] if ax_x else b[0]) for b in st_); c1_ = max((b[5] if ax_x else b[3]) for b in st_)
            prof = [(u, y - 0.3) if y > 0.5 else (u, y) for (u, y) in stair_profile(st_, along=ax)]
            if ax_x: fall(m, '3e3127', [prism_z(prof, c0_ + 0.3, c1_ - 0.3)])
            else: fall(m, '3e3127', [prism_x(prof, c0_ + 0.3, c1_ - 0.3)])
            us = [((b[0] + b[3]) / 2 if ax_x else (b[2] + b[5]) / 2, b[4]) for b in st_]
            mu = sum(u for u, _ in us) / len(us); my = sum(y for _, y in us) / len(us)
            sl = sum((u - mu) * (y - my) for u, y in us) / max(1e-6, sum((u - mu) ** 2 for u, _ in us))
            fit = lambda u: my + sl * (u - mu)
            ua = min((b[0] if ax_x else b[2]) for b in st_); ub = max((b[3] if ax_x else b[5]) for b in st_)
            u_bot, u_top = (ua, ub) if sl > 0 else (ub, ua)
            y_g = min(b[1] for b in st_)
            pts = [(u_bot, y_g), (u_bot, max(y_g + 0.5, fit(u_bot) + 0.3)), (u_top, fit(u_top) + 0.3)]
            if fit(u_top) - 1.3 > y_g + 0.2:
                ug = mu + (y_g + 1.3 - my) / sl
                pts += [(u_top, fit(u_top) - 1.3), (ug, y_g)]
            else:
                pts += [(u_top, y_g)]
            for (f0, f1) in ((c0_ - 0.06, c0_ + 0.26), (c1_ - 0.26, c1_ + 0.06)):
                if ax_x: fz(m, PLANK2, [prism_z(pts, f0, f1)], bevel=0.05, segs=1)
                else: fz(m, PLANK2, [prism_x(pts, f0, f1)], bevel=0.05, segs=1)
    # the ridge stairs' landings (cut into the strata)
    for b in L.SOLID:
        if b[6] == 'step' and b[4] - b[1] > 13 and abs(b[5] - L.CLIFF) < 0.01:
            B('ac_rock', ROCK2, b[0], 0.0, b[2], b[3], b[4] - 0.3, b[5], bev=0.0)
            B('ac_rock', STONE, b[0], b[4] - 0.3, b[2], b[3], b[4], b[5], bev=0.0)

def rails():
    """every rail (balcony, gallery, stairwells): posts, a top rail, a mid rail; snow on the outside ones"""
    for r in L.ROT:
        if r[7] != 'rail': continue
        cx, cy, cz, sx, sy, sz = r[:6]
        y0, y1 = cy - sy / 2, cy + sy / 2
        inside = in_cabin(cx - sx / 2, cz - sz / 2, cx + sx / 2, cz + sz / 2)
        m = 'ac_in' if inside else 'ac_trim'
        col = PLANK2 if inside else LOG2
        along_x = sx >= sz
        n = max(1, int(round(max(sx, sz) / 2.4)))
        for i in range(n + 1):
            u = -0.5 + i / n
            px, pz = (cx + u * sx, cz) if along_x else (cx, cz + u * sz)
            B1(m, col, px - 0.2, y0, pz - 0.2, px + 0.2, y1 - 0.2, pz + 0.2, bev=0.06)
        if along_x:
            cylx(m, col, cx - sx / 2, cx + sx / 2, y1 - 0.25, cz, 0.25, segs=8, bev=0.0)
            cylx(m, col, cx - sx / 2, cx + sx / 2, y0 + 1.6, cz, 0.15, segs=6, bev=0.0)
            if not inside: B1('ac_snow', FROST, cx - sx / 2, y1 - 0.05, cz - 0.2, cx + sx / 2, y1 + 0.18, cz + 0.2, bev=0.08)
        else:
            cylz(m, col, cz - sz / 2, cz + sz / 2, cx, y1 - 0.25, 0.25, segs=8, bev=0.0)
            cylz(m, col, cz - sz / 2, cz + sz / 2, cx, y0 + 1.6, 0.15, segs=6, bev=0.0)

def hearth():
    m = 'ac_stone'
    # the hearth's stack: coursed stone with its joints let in (critic r1: "a plain box")
    hcuts = []
    y_ = 1.2 + 1.3
    k_ = 0
    while y_ < WT - 0.8:
        for (a, b) in ((-6, -4.94), (4.94, 6)):
            hcuts.append(fb(a, y_ - 0.06, -33.8, b, y_ + 0.06, -16.2))
        for (c_, d_) in ((-35, -33.94), (-16.06, -15)):
            hcuts.append(fb(-4.8, y_ - 0.06, c_, 4.8, y_ + 0.06, d_))
        xq = -4.8 + (1.1 if k_ % 2 else 2.2)              # (critic r2 7: the hearth's stack, its z faces' joints too)
        while xq < 4.4:
            for (c_, d_) in ((-35, -33.94), (-16.06, -15)): hcuts.append(fb(xq - 0.06, y_ - 1.22, c_, xq + 0.06, y_ - 0.08, d_))
            xq += 2.2
        zz = -34.0 + (1.1 if k_ % 2 else 2.2)
        while zz < -16.6:
            if not (-29.5 < zz < -20.5 and y_ < 7.6):
                for (a, b) in ((-6, -4.94), (4.94, 6)): hcuts.append(fb(a, y_ - 1.22, zz - 0.06, b, y_ - 0.08, zz + 0.06))
            zz += 2.2
        y_ += 1.3; k_ += 1
    fcarve(m, STONE, [fb(-5.0, 0.0, -34.0, 5.0, WT - 0.4, -16.0)], hcuts, bevel=0.25, segs=2, cut_bevel=0.03)
    B(m, STONE2, -5.3, 0.0, -34.3, 5.3, 1.2, -15.7, bev=0.15)                  # its plinth
    for s in (-1, 1):
        x = s * 5.0
        B(m, IRON, min(x, x + s * 0.06), 1.2, -28.6, max(x, x + s * 0.06), 6.4, -21.4, bev=0.0)    # the fire openings (dark)
        B(m, STONE2, min(x, x + s * 0.35), 6.4, -29.4, max(x, x + s * 0.35), 7.2, -20.6, bev=0.1)   # their lintel
        B('ac_in', PLANK2, min(x, x + s * 0.6), 8.4, -31.0, max(x, x + s * 0.6), 9.2, -19.0, bev=0.12)  # the mantel
        B('ac_glow', EMBER, min(x, x + s * 0.12), 1.25, -26.5, max(x, x + s * 0.12), 1.9, -23.5, bev=0.1, kind='neon')
        light('point', s * 7.0, 3.0, -25.0, (0, -1, 0), 0.9, 14, 0, 'ffb070')
    # the chimney through the roof, its cap, snow on it
    # (critic r1 5: "a plain grey box with a cap band") coursed stone (beds and staggered joints let in), a corbelled cap,
    # two clay pots, a soft snow cushion between them
    def coursed(x0, y0, z0, x1, y1, z1, step=1.3):
        cuts = []
        k = 0
        y = y0 + step
        while y < y1 - 0.3:
            for (a, b, c_, d_) in ((x0 - 1, x1 + 1, z0 - 1, z0 + 0.06), (x0 - 1, x1 + 1, z1 - 0.06, z1 + 1)):
                cuts.append(fb(a, y - 0.06, c_, b, y + 0.06, d_))
            for (a, b) in ((x0 - 1, x0 + 0.06), (x1 - 0.06, x1 + 1)):
                cuts.append(fb(a, y - 0.06, z0 + 0.2, b, y + 0.06, z1 - 0.2))
            u = x0 + (1.1 if k % 2 else 2.0)
            while u < x1 - 0.6:
                for (c_, d_) in ((z0 - 1, z0 + 0.06), (z1 - 0.06, z1 + 1)):
                    cuts.append(fb(u - 0.06, y - step + 0.08, c_, u + 0.06, y - 0.08, d_))
                u += 2.2
            # (critic r2 7: "the front face shows only horizontal course lines") the joints on the x faces too
            w = z0 + (2.0 if k % 2 else 1.1)
            while w < z1 - 0.6:
                for (a, b) in ((x0 - 1, x0 + 0.06), (x1 - 0.06, x1 + 1)):
                    cuts.append(fb(a, y - step + 0.08, w - 0.06, b, y - 0.08, w + 0.06))
                w += 2.2
            y += step; k += 1
        return cuts
    fcarve(m, STONE, [fb(-3.5, WT - 0.4, -28.0, 3.5, 35.4, -22.0)], coursed(-3.5, WT - 0.4, -28.0, 3.5, 35.4, -22.0), bevel=0.2, segs=2, cut_bevel=0.03)
    fz(m, STONE2, [fb(-3.85, 34.5, -28.35, 3.85, 35.0, -21.65), fb(-4.1, 34.95, -28.6, 4.1, 35.6, -21.4)], bevel=0.1, segs=2)
    for xp in (-1.6, 1.6):
        fz(m, 'a06a52', [flathe([(0.0, 0.0), (0.8, 0.0), (0.8, 0.3), (0.6, 0.45), (0.55, 1.5), (0.7, 1.65), (0.7, 1.9), (0.0, 1.9)], xp, 35.5, -25.0, segs=14)], bevel=0.0)
        fall(m, '2b2a28', [flathe([(0.0, 0.0), (0.45, 0.0), (0.45, 0.1), (0.0, 0.1)], xp, 37.35, -25.0, segs=12)])
    fz('ac_snow', SNOW, [fb(-3.6, 35.55, -28.1, 3.6, 35.95, -21.9)], bevel=0.25, segs=3)

def roof():
    """the low-pitched snow roof: a snow slab whose top is the surface the terraces follow, a board deck under it, the
    fascia and the gable ends"""
    zr, top, s = L.ROOF_RIDGE_Z, L.ROOF_TOP, L.ROOF_S
    z0, z1, X = L.ROOF_Z0, L.ROOF_Z1, L.ROOF_X
    yN, yS = L.roof_y(z0), L.roof_y(z1)
    M = Tr(-X, 0, 0) @ Ry(math.pi / 2)
    # (profile points (u = -z, v = y), the plate runs from x = -X along +x)
    snow = [(-(z0 - 0.3), yN - 0.55), (-(z0 - 0.3), yN), (-zr, top), (-(z1 + 0.3), yS), (-(z1 + 0.3), yS - 0.55), (-zr, top - 0.55)]
    plate('ac_roof', SNOW, snow, 2 * X + 0.4, Tr(-X - 0.2, 0, 0) @ Ry(math.pi / 2), bev=0.2)
    deck = [(-z0, yN - 1.45), (-z0, yN - 0.55), (-zr, top - 0.55), (-z1, yS - 0.55), (-z1, yS - 1.45), (-zr, top - 1.45)]
    plate('ac_roof', PLANK2, deck, 2 * X, M, bev=0.05)
    # snow-stop logs lying across the slopes near both eaves, a rounded snow ridge, a stovepipe over each wing
    for zz in (z0 + 4.0, z1 - 5.0):    # (critic r1 4: "a loose board on the roof") a snow guard: a log on iron brackets, snow banked up behind it
        yz = L.roof_y(zz)
        cylx('ac_trim', LOG2, -X + 1.0, X - 1.0, yz + 0.3, zz, 0.32, segs=10, bev=0.0)
        fz('ac_trim', IRON, [fb(xb - 0.1, yz - 0.1, zz - 0.25, xb + 0.1, yz + 0.75, zz + 0.25) for xb in [-X + 2.0 + 6.0 * k for k in range(int((2 * X - 3.0) / 6.0) + 1)]], bevel=0.03, segs=1)
        up_ = 1 if zz < L.ROOF_RIDGE_Z else -1
        fall('ac_roof', SNOWLIP, [prism_x([(zz - 0.05 * up_, yz - 0.05), (zz - 0.05 * up_, yz + 0.75), (zz - up_ * 1.6, yz + 0.1 + abs(L.roof_y(zz - up_ * 1.6) - yz) * 0.0 + 0.05)], -X + 1.0, X - 1.0)])
    cylx('ac_roof', SNOWLIP, -X - 0.1, X + 0.1, top - 0.12, zr, 0.55, segs=10, bev=0.0)
    for xs in (-24.0, 24.0):           # (critic r1 5: "reads as a giant bolt") a pipe, a flashing cone, a rain cap on legs
        zp = -38.0
        yr = L.roof_y(zp)
        fz('ac_trim', IRON, [fcyY(xs, yr - 0.6, zp, 0.32, 3.6, segs=14), flathe([(0.32, 0.0), (0.9, 0.0), (0.34, 0.55), (0.32, 0.55)], xs, yr - 0.1, zp, segs=14)] +
                            [frod((xs + 0.3 * math.cos(a), yr + 2.95, zp + 0.3 * math.sin(a)), (xs + 0.3 * math.cos(a), yr + 3.45, zp + 0.3 * math.sin(a)), 0.05, segs=5) for a in (0.0, 2.1, 4.2)] +
                            [flathe([(0.0, 0.0), (0.85, 0.0), (0.0, 0.45)], xs, yr + 3.4, zp, segs=14)], bevel=0.0)
    # the fascia boards along both eaves
    for (z, y) in ((z0, yN), (z1, yS)):
        B('ac_trim', TRIMD, -X, y - 1.6, z - 0.25, X, y - 0.5, z + 0.25, bev=0.06)
    # the gable ends above the walls: boards
    for xg in (-CX, CX - T):
        tri = [(-CZ0, WT - 0.05), (-zr, top - 1.5), (-CZ1, WT - 0.05)]
        plate('ac_cabin', BOARD, tri, T, Tr(xg, 0, 0) @ Ry(math.pi / 2), bev=0.0)
        for k in range(-7, 8):                                  # battens
            zz = zr + k * 2.4
            yb = L.roof_y(zz) - 1.5
            if yb - WT < 0.6 or zz < CZ0 + 0.5 or zz > CZ1 - 0.5: continue
            xo = xg - 0.12 if xg < 0 else xg + T
            B('ac_cabin', BOARD2, xo, WT, zz - 0.18, xo + 0.12, yb, zz + 0.18, bev=0.0)

def porches():
    # the balcony's posts (log posts to the roof) with knee braces
    for r in L.ROT:
        if r[7] == 'wood' and abs(r[2] - (L.BAL[3] + 0.5)) < 0.01:
            x, z = r[0], r[2]
            ytop = L.roof_y(z) - 1.45
            cyl('ac_trim', LOG2, x, 0.0, z, 0.48, ytop, segs=10, bev=0.08)
            B('ac_trim', LOG2, x - 0.5, UP - 1.4, z - 0.4, x + 0.5, UP - 0.8, z + 0.4, bev=0.05)
    # the balcony's front beam
    B('ac_trim', LOG2, L.BAL[0], UP - 1.6, L.BAL[3] - 0.1, L.BAL[2], UP - 0.8, L.BAL[3] + 0.6, bev=0.12)
    # the little roofs over the side doors (hit boxes 10..10.8): boards, brackets, snow
    for b in L.SOLID:
        if b[6] == 'roof' and abs(b[4] - 10.8) < 0.01 and abs(b[1] - 10.0) < 0.01 and b[3] - b[0] < 4.0:
            x0, y0, z0, x1, y1, z1 = b[:6]
            B('ac_trim', PLANK2, x0, y0, z0, x1, y1 - 0.3, z1, bev=0.08)
            snowcap(x0, y1 - 0.3, z0, x1, z1, th=0.3, inset=0.05)
            xw = x1 if x0 < 0 else x0                  # (the wall side)
            xb = xw - 2.4 if x0 < 0 else xw + 2.4
            for zz in (z0 + 0.6, z1 - 0.6):
                B('ac_trim', TRIMD, min(xw, xb), y0 - 2.2, zz - 0.2, max(xw, xb), y0, zz + 0.2, bev=0.05)
            light('point', (x0 + x1) / 2, y0 - 1.0, (z0 + z1) / 2, (0, -1, 0), 0.6, 14, 0, 'ffd9a8')

def rowboat(x0, z0, x1, z1, y1):
    """the yard's rowboat, laid upturned on the snow for the winter (27 Nov 2026, the vehicles pass: "Can the vehicles on
    all maps be made a bit better?"; there is no web rowboat, so it is lofted here, in the kit's way): a clinker hull in
    the muted barn red, its stern a flat transom at -x, its bow lifting off the snow at +x, a dark gunwale rail along the
    snow line, a keel and stem along the top. Everything inside the boat's cover box but the oars, flat on the floor."""
    m = 'ac_boat'
    L_, W_ = x1 - x0, (z1 - z0) / 2 - 0.1
    zc = (z0 + z1) / 2
    top = y1 - 0.3                                       # (the keel, under its snow)
    NS, NU = 24, 12                                      # sections along, points round
    def half_w(t):                                       # stern (t 0) a transom 0.72 wide, fullest at 0.42, the bow a point
        return W_ * (0.72 + 0.28 * math.sin(math.pi / 2 * t / 0.42) if t < 0.42 else max(0.0, math.cos(math.pi / 2 * (t - 0.42) / 0.58)) ** 0.75)
    def gun(t): return 0.18 + 0.85 * t ** 3                         # the gunwale on the snow, the bow's sheer lifting it
    def keel(t): return top - 0.25 * (2 * t - 1) ** 2 + 0.25 * t ** 4 # a little rocker, the stem rising
    # round the section: a thin rail band at each gunwale, then the planks up to the keel (the angles, 0 .. pi)
    PHI = [0.0, 0.09] + [0.09 + (math.pi - 0.18) * j / (NU - 2) for j in range(1, NU - 2)] + [math.pi - 0.09, math.pi]
    NU = len(PHI) - 1
    def pt(i, k):
        t = i / NS
        w, g, h = max(half_w(t), 0.02), gun(t), keel(t)
        phi = PHI[k]
        s, c = max(0.0, math.sin(phi)), math.cos(phi)
        # (the sides flare out to the gunwale and the bottom, up here, is narrower and flatter: a boat, not a pill)
        return Vector((x0 + 0.15 + (L_ - 0.3) * t, g + (h - g) * s ** 0.8, zc + w * c * (1.0 - 0.22 * s)))
    # the strakes: planks a side in two reds (clinker), the lowest one a dark rail at the snow line
    def look(k):
        b = min(k, NU - 1 - k)
        return TRIMD if b == 0 else (ACCENT if b % 2 else '6f3d37')
    by = {}
    for i in range(NS):
        for k in range(NU):
            by.setdefault(look(k), []).append((pt(i, k), pt(i + 1, k), pt(i + 1, k + 1), pt(i, k + 1)))
    for col, quads in by.items():
        bm = bmesh.new()
        for q in quads:
            vs = [bm.verts.new(v) for v in q]
            try: bm.faces.new(vs)
            except ValueError: pass
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)    # (the winding already faces out: no recalc on an open hull)
        put(m, 'plastic', col, bm)
    # the transom: the stern's section closed by a board
    bm = bmesh.new()
    vs = [bm.verts.new(pt(0, k) - Vector((0.02, 0, 0))) for k in range(NU + 1)]
    bm.faces.new(vs)                                     # (faces -x, out of the stern)
    put(m, 'plastic', TRIMD, bm)
    # the keel along the top to the stem: one swept bar (its sides and top), capped at both ends
    mid = NU // 2
    kh, kw = 0.3, 0.17
    bm = bmesh.new()
    ring_ = []
    for i in range(NS + 1):
        c = pt(i, mid)
        ring_.append([bm.verts.new(c + Vector((0, -0.05, -kw))), bm.verts.new(c + Vector((0, kh, -kw))),
                      bm.verts.new(c + Vector((0, kh, kw))), bm.verts.new(c + Vector((0, -0.05, kw)))])
    for i in range(NS):
        a, b = ring_[i], ring_[i + 1]
        for j in range(3):
            bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    bm.faces.new(ring_[0]); bm.faces.new(ring_[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    put(m, 'plastic', TRIMD, bm)
    # (no snow on it: it lies in the boathouse, under a roof. Round 1 had a strip of snow along the top; both critics read
    # it as a decal)
    # the oars, laid on the snow by its side
    for dz in (-0.35, 0.35):
        Bc(m, PLANK3, (x0 + x1) / 2 + 0.5, 0.12, z0 - 0.9 + dz, L_ * 0.62, 0.16, 0.18, bev=0.05, segs=1)
        Bc(m, PLANK3, (x0 + x1) / 2 + 0.5 + L_ * 0.31, 0.1, z0 - 0.9 + dz, 1.3, 0.12, 0.5, bev=0.05, segs=1)

def furniture():
    for (x0, y0, z0, x1, y1, z1, kind) in L.FURNITURE:
        m = 'ac_in'
        if kind == 'counter':
            B(m, PLANK2, x0, y0, z0, x1, y1 - 0.3, z1, bev=0.1)
            B(m, PLANK3, x0 - 0.1, y1 - 0.3, z0 - 0.1, x1 + 0.1, y1, z1 + 0.1, bev=0.08)
            xf = x1 if x0 < 0 else x0
            for k in range(int((z1 - z0) / 1.8)):
                zz = z0 + 0.9 + k * 1.8
                B(m, TRIMD, xf - 0.06, 0.6, zz - 0.75, xf + 0.06, y1 - 0.7, zz + 0.75, bev=0.0)
        elif kind == 'table':
            B(m, PLANK3, x0, y1 - 0.4, z0, x1, y1, z1, bev=0.12)
            for (lx, lz) in ((x0 + 0.5, z0 + 0.5), (x1 - 0.5, z0 + 0.5), (x0 + 0.5, z1 - 0.5), (x1 - 0.5, z1 - 0.5)):
                B(m, PLANK2, lx - 0.25, y0, lz - 0.25, lx + 0.25, y1 - 0.4, lz + 0.25, bev=0.05)
        elif kind == 'bed':
            # (critic r2 5: "a plain grey-brown box with a slab lid") ONE timber bed: a panelled headboard against the side
            # wall, a footboard, side rails, stout legs; a mattress, a wool blanket over its foot two-thirds, a pillow
            sx = 1 if x0 < 0 else -1                          # (head at the wall, toward the foot)
            xh = x0 if x0 < 0 else x1
            xf = x1 if x0 < 0 else x0
            yb = y0 + 0.95
            fr = [fb(min(xh, xh + sx * 0.36), y0, z0, max(xh, xh + sx * 0.36), y1, z1),
                  fb(min(xf, xf - sx * 0.3), y0, z0 + 0.02, max(xf, xf - sx * 0.3), y0 + 1.55, z1 - 0.02),
                  fb(x0 + 0.1, y0 + 0.42, z0 + 0.03, x1 - 0.1, yb, z0 + 0.33), fb(x0 + 0.1, y0 + 0.42, z1 - 0.33, x1 - 0.1, yb, z1 - 0.03)]
            fcarve(m, PLANK2, fr, [fb(min(xh, xh + sx * 0.36) - 0.5 if sx < 0 else max(xh, xh + sx * 0.36) - 0.06, yb + 0.25, zz0, max(xh, xh + sx * 0.36) + 0.5 if sx > 0 else min(xh, xh + sx * 0.36) + 0.06, y1 - 0.25, zz1)
                                   for (zz0, zz1) in ((z0 + 0.3, (z0 + z1) / 2 - 0.12), ((z0 + z1) / 2 + 0.12, z1 - 0.3))], bevel=0.08, segs=1, cut_bevel=0.02)
            xm0, xm1 = (x0 + 0.38, x1 - 0.32) if sx > 0 else (x0 + 0.32, x1 - 0.38)
            fz(m, FABRIC, [fb(xm0, yb - 0.12, z0 + 0.22, xm1, yb + 0.55, z1 - 0.22)], bevel=0.22, segs=2)
            bl0, bl1 = (xm0 + 1.45, xm1 + 0.06) if sx > 0 else (xm0 - 0.06, xm1 - 1.45)
            fz(m, WOOL, [fb(bl0, yb + 0.1, z0 + 0.1, bl1, yb + 0.72, z1 - 0.1)], bevel=0.24, segs=2)
            px0, px1 = (xm0 + 0.15, xm0 + 1.2) if sx > 0 else (xm1 - 1.2, xm1 - 0.15)
            fz(m, 'e4e0d6', [fb(px0, yb + 0.5, z0 + 0.5, px1, yb + 0.98, z1 - 0.5)], bevel=0.2, segs=2)
        elif kind == 'wardrobe':
            B(m, PLANK2, x0, y0, z0, x1, y1, z1, bev=0.15)
            xf = x1 if x0 < 0 else x0
            B(m, TRIMD, xf - 0.05, y0 + 0.8, (z0 + z1) / 2 - 0.06, xf + 0.05, y1 - 0.8, (z0 + z1) / 2 + 0.06, bev=0.0)
        elif kind == 'bench':       # (critic r1 5: "a plain box") a blanket chest: ONE planked body, a lid with its lip, iron straps and corners
            cuts = [fb(x0 - 1, yy - 0.04, z0 - 1, x1 + 1, yy + 0.04, z0 + 0.05) for yy in (y0 + 0.75, y0 + 1.5)] + [fb(x0 - 1, yy - 0.04, z1 - 0.05, x1 + 1, yy + 0.04, z1 + 1) for yy in (y0 + 0.75, y0 + 1.5)]
            fcarve(m, PLANK2, [fb(x0 + 0.1, y0, z0 + 0.1, x1 - 0.1, y1 - 0.45, z1 - 0.1)], cuts, bevel=0.08, segs=1, cut_bevel=0.01)
            fz(m, PLANK3, [fb(x0 - 0.02, y1 - 0.5, z0 - 0.02, x1 + 0.02, y1, z1 + 0.02)], bevel=0.12, segs=2)
            fz(m, IRON, [fb(xx - 0.15, y0 + 0.2, z0 + 0.04, xx + 0.15, y1 + 0.02, z1 - 0.04) for xx in (x0 + 0.8, x1 - 0.8)] +
                        [fb(a - 0.18, y0, b - 0.18, a + 0.18, y0 + 0.5, b + 0.18) for (a, b) in ((x0 + 0.1, z0 + 0.1), (x1 - 0.1, z0 + 0.1), (x0 + 0.1, z1 - 0.1), (x1 - 0.1, z1 - 0.1))], bevel=0.03, segs=1)
        elif kind == 'sauna_bench':
            B('ac_out', PLANK3, x0, y1 - 0.4, z0, x1, y1, z1, bev=0.1)
            B('ac_out', PLANK2, x0 + 0.3, y0, z0 + 0.3, x1 - 0.3, y1 - 0.4, z1 - 0.3, bev=0.08)
        elif kind == 'stove':
            B('ac_out', IRON, x0, y0, z0, x1, y1 - 0.6, z1, bev=0.15)
            B('ac_out', ROCK2, x0 + 0.2, y1 - 0.6, z0 + 0.2, x1 - 0.2, y1, z1 - 0.2, bev=0.25)
            cyl('ac_out', IRON, (x0 + x1) / 2, y1, (z0 + z1) / 2 + 0.6, 0.35, 10.5, segs=10, bev=0.0)
            light('point', (x0 + x1) / 2 - 2.0 * (1 if x0 < 0 else -1), 5.0, (z0 + z1) / 2, (0, -1, 0), 0.6, 12, 0, 'ffbf86')
        elif kind == 'boat' and '--box-boat' not in K.FLAGS and '--loft-boat' not in K.FLAGS:
            # (28 Nov 2026, main: Rivals' language: toy_vehicles.rowboat on the boat's cover box, along x, the bow +x)
            import toy_vehicles as TV
            M_, L_, W_, H_ = TV.place_box((x0, 0.0, z0, x1, y1, z1), math.pi / 2)
            TV.rowboat('ac_boat', M_, L_, W_, H_)
        elif kind == 'boat' and '--box-boat' not in K.FLAGS:
            rowboat(x0, z0, x1, z1, y1)
        elif kind == 'boat':
            hemi('ac_out', ACCENT, (x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) / 2, (z1 - z0) / 2, y1, us=20, vs=8)
            B('ac_out', TRIMD, x0 + 0.3, 0.0, (z0 + z1) / 2 - 0.2, x1 - 0.3, y1 + 0.15, (z0 + z1) / 2 + 0.2, bev=0.1)
        elif kind == 'logbench':
            along_z = (z1 - z0) > (x1 - x0)
            r = min(x1 - x0, z1 - z0) / 2
            for zz in ((z0 + 1.2, z1 - 1.2) if along_z else (x0 + 1.2, x1 - 1.2)):
                if along_z: cyl('ac_yard', TRUNK, (x0 + x1) / 2, 0.0, zz, r * 0.8, y1 - r * 1.2, segs=10, bev=0.05)
            if along_z: cylz('ac_yard', LOG, z0, z1, (x0 + x1) / 2, y1 - r * 0.85, r * 0.85, segs=10, bev=0.08)
            if along_z:             # (critic r1 6: "a flat slab snow strip") a soft snow roll hugging the log's top
                fall('ac_snow', SNOW, [FK.cyl(1.0, z0 + 0.35, z1 - 0.35, segs=14, M=Tr((x0 + x1) / 2, y1 - r * 0.1, 0) @ Matrix.Diagonal((r * 0.75, r * 0.32, 1.0, 1.0)))])

def cabin_lights():
    for s in (-1, 1):
        light('point', s * 24.0, 9.0, -30.0, (0, -1, 0), 0.8, 22, 0, 'ffdcae')
        light('point', s * 24.0, 20.5, -30.0, (0, -1, 0), 0.75, 20, 0, 'ffdcae')
        # pendant lamps (a warm glass globe under a shade) in the wings, upstairs and down
        for y in (WT - 0.4, UP - 0.8):
            # (critic r1 5: "a bare ball pressed into the ceiling, no fixture") a ceiling rose, a rod, an iron cone shade
            fz('ac_in', IRON, [flathe([(0.0, 0.0), (0.45, 0.0), (0.35, -0.2), (0.0, -0.22)], s * 24.0, y, -30.0, segs=12),
                               fcyY(s * 24.0, y - 1.5, -30.0, 0.06, 1.35, segs=6),
                               flathe([(0.0, 0.25), (0.22, 0.25), (0.95, -0.45), (0.9, -0.5), (0.18, 0.18), (0.0, 0.18)], s * 24.0, y - 1.7, -30.0, segs=16)], bevel=0.0)
            OP_sphere = flathe([(0.0, -0.32), (0.22, -0.24), (0.32, 0.0), (0.22, 0.2), (0.0, 0.26)], s * 24.0, y - 2.0, -30.0, segs=12)
            fall('ac_glow', GLOW, [OP_sphere], kind='neon')
        # lanterns on the balcony posts (porch and balcony level)
        for (x, y) in ((s * 15.0, 8.6), (s * 15.0, 19.6)):
            z = L.BAL[3] + 0.5 + 0.7
            # (critic r1 6: "plain") a lantern: a base, four corner posts round the glow, a hipped hood with a ring on top
            parts_ = [fb(x - 0.5, y - 0.2, z - 0.5, x + 0.5, y + 0.02, z + 0.5)]
            for (dx, dz) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                parts_.append(fb(x + dx * 0.4 - 0.06, y, z + dz * 0.4 - 0.06, x + dx * 0.4 + 0.06, y + 1.15, z + dz * 0.4 + 0.06))
            parts_.append(FK.sq_lathe([(0.62, 0.0), (0.62, 0.12), (0.15, 0.55), (0.16, 0.62), (0.001, 0.75)], M=Tr(x, y + 1.1, z) @ OUP))
            fz('ac_trim', IRON, parts_, bevel=0.03, segs=1)
            Bc('ac_glow', GLOW, x, y + 0.57, z, 0.6, 0.95, 0.6, bev=0.1, kind='neon')
            light('point', x, y + 0.5, z + 0.6, (0, -1, 0), 0.6, 16, 0, 'ffd9a8')
    light('point', 0.0, 18.0, -44.0, (0, -1, 0), 0.7, 20, 0, 'ffdcae')
    light('point', 0.0, 9.0, -13.0, (0, -1, 0), 0.6, 18, 0, 'ffdcae')
    light('point', 0.0, 9.0, -38.0, (0, -1, 0), 0.6, 18, 0, 'ffdcae')
    # a chandelier ring over the great room's south half (iron, warm globes)
    from arenakit import ring
    ring('ac_in', IRON, 0.0, 17.0, 17.3, -13.6 + 0.0, 2.4, 2.8, segs=24)
    for k in range(6):
        a = 2 * math.pi * k / 6
        Bc('ac_glow', GLOW, 2.6 * math.cos(a), 17.6, -13.6 + 2.6 * math.sin(a), 0.5, 0.6, 0.5, bev=0.12, kind='neon')
    cyl('ac_in', IRON, 0.0, 17.3, -13.6, 0.06, WT - 17.7, segs=6, bev=0.0)

# ================================================================ outbuildings
def boards(m, x0, y0, z0, x1, y1, z1, col=BOARD, battens=True):
    """a plank wall piece: the boards, vertical battens on both faces"""
    B1(m, col, x0, y0, z0, x1, y1, z1, bev=0.06)
    if not battens: return
    along_x = (x1 - x0) >= (z1 - z0)
    a0, a1 = (x0, x1) if along_x else (z0, z1)
    n = int((a1 - a0) / 2.2)
    for i in range(n):
        u = a0 + (a1 - a0) * (i + 0.5) / n
        if along_x:
            for (c, s) in ((z0, -1), (z1, 1)):
                B1(m, BOARD2, u - 0.14, y0 + 0.1, min(c, c + s * 0.12), u + 0.14, y1 - 0.1, max(c, c + s * 0.12), bev=0.0)
        else:
            for (c, s) in ((x0, -1), (x1, 1)):
                B1(m, BOARD2, min(c, c + s * 0.12), y0 + 0.1, u - 0.14, max(c, c + s * 0.12), y1 - 0.1, u + 0.14, bev=0.0)

PITCH = 2.2      # the battens' pitch, in world studs: every wall piece's battens in step with its neighbours'

def plank_wall(m, boxes, col=BOARD, bcol=BOARD2):
    """(critic r2 5: "one plank split in two with an offset seam, dark voids behind the planks": every wall box was its own
    bevelled board with its own batten spacing) the wall boxes of one plane joined into ONE flat body (no bevel at the
    joins, so no seam), battens at one world pitch across all of them, each batten one run over the boxes stacked there"""
    # (critic r3 6: "a full-height black slit at the corner": the corner square sat in two perpendicular wall boxes, their
    # faces coplanar, and the z-fight fix tore it) a wall running along z stops at the face of a wall running along x
    xs = [b for b in boxes if (b[3] - b[0]) >= (b[5] - b[2])]
    trimmed = []
    for b in boxes:
        b = list(b[:6])
        if (b[3] - b[0]) < (b[5] - b[2]):
            for o in xs:
                if o[0] < b[3] - 0.01 and o[3] > b[0] + 0.01 and o[1] < b[4] - 0.01 and o[4] > b[1] + 0.01:
                    if o[2] <= b[2] + 0.01 < o[5]: b[2] = o[5]
                    if o[2] < b[5] - 0.01 <= o[5]: b[5] = o[2]
        if b[5] - b[2] > 0.05: trimmed.append(tuple(b))
    boxes = trimmed
    groups = {}
    for b in boxes:
        ax = (b[3] - b[0]) >= (b[5] - b[2])
        key = (ax, round(b[2], 2), round(b[5], 2)) if ax else (ax, round(b[0], 2), round(b[3], 2))
        groups.setdefault(key, []).append(b)
    for (ax, c0, c1), bs in groups.items():
        fall(m, col, [fb(*b[:6]) for b in bs])
        a0 = min((b[0] if ax else b[2]) for b in bs)
        a1 = max((b[3] if ax else b[5]) for b in bs)
        bat = []
        u = math.ceil((a0 + 0.45) / PITCH) * PITCH
        while u < a1 - 0.45:
            ivs = sorted((b[1], b[4]) for b in bs if (b[0] if ax else b[2]) + 0.3 <= u <= (b[3] if ax else b[5]) - 0.3)
            runs = []
            for (ya, yb) in ivs:
                if runs and ya <= runs[-1][1] + 0.05: runs[-1][1] = max(runs[-1][1], yb)
                else: runs.append([ya, yb])
            for (ya, yb) in runs:
                for (f0, f1) in ((c0 - 0.12, c0 + 0.02), (c1 - 0.02, c1 + 0.12)):
                    bat.append(fb(u - 0.15, ya + 0.06, f0, u + 0.15, yb - 0.06, f1) if ax else fb(f0, ya + 0.06, u - 0.15, f1, yb - 0.06, u + 0.15))
            u += PITCH
        if bat: fz(m, bcol, bat, bevel=0.03, segs=1)

def plank_box(m, x0, y0, z0, x1, y1, z1, col=BOARD, bcol=BOARD2):
    """a solid hut's walls: ONE board body, battens at the world pitch on all four faces, one batten piece"""
    fz(m, col, [fb(x0, y0, z0, x1, y1, z1)], bevel=0.08, segs=1)
    bat = []
    for (a0, a1, ax) in ((x0, x1, True), (z0, z1, False)):
        u = math.ceil((a0 + 0.45) / PITCH) * PITCH
        while u < a1 - 0.45:
            if ax: bat += [fb(u - 0.15, y0 + 0.06, z0 - 0.12, u + 0.15, y1 - 0.06, z0 + 0.02), fb(u - 0.15, y0 + 0.06, z1 - 0.02, u + 0.15, y1 - 0.06, z1 + 0.12)]
            else: bat += [fb(x0 - 0.12, y0 + 0.06, u - 0.15, x0 + 0.02, y1 - 0.06, u + 0.15), fb(x1 - 0.02, y0 + 0.06, u - 0.15, x1 + 0.12, y1 - 0.06, u + 0.15)]
            u += PITCH
    if bat: fz(m, bcol, bat, bevel=0.03, segs=1)

def gable_x(m, x0, x1, z0, z1, y_eave, y_ridge, over=0.6, thick=0.5, deck=PLANK2):
    """a gable roof along x over z0..z1: a snow slab over a board deck, the snow's top the walkable surface"""
    zr = (z0 + z1) / 2
    M = Tr(x0 - over, 0, 0) @ Ry(math.pi / 2)
    za, zb = z0 - over, z1 + over
    slope = (y_ridge - y_eave) / (zr - z0)
    ya, yb = y_eave - slope * over, y_eave - slope * over
    snow = [(-za, ya - thick), (-za, ya), (-zr, y_ridge), (-zb, yb), (-zb, yb - thick), (-zr, y_ridge - thick)]
    plate('ac_roof', SNOW, snow, (x1 - x0) + 2 * over, M, bev=0.15)
    dk = [(-za, ya - thick - 0.5), (-za, ya - thick), (-zr, y_ridge - thick), (-zb, yb - thick), (-zb, yb - thick - 0.5), (-zr, y_ridge - thick - 0.5)]
    plate(m, deck, dk, (x1 - x0) + 2 * over, M, bev=0.04)
    # (critic r2 4: seen from the cabin's roof the boathouse's bare deck edge and gable read as "a loose board leaning")
    # a dark bargeboard over each end of the deck, along both rakes, a hair proud of the snow's end
    bg = [(-za, ya - thick - 0.75), (-za, ya - thick + 0.08), (-zr, y_ridge - thick + 0.08), (-zb, yb - thick + 0.08), (-zb, yb - thick - 0.75), (-zr, y_ridge - thick - 0.75)]
    for xb_ in (x0 - over - 0.22, x1 + over - 0.02):
        plate(m, TRIMD, bg, 0.24, Tr(xb_, 0, 0) @ Ry(math.pi / 2), bev=0.04)
    return slope

def gable_ends_x(m, x0, x1, z0, z1, y_eave, y_ridge, th=0.8, col=BOARD):
    zr = (z0 + z1) / 2
    tri = [(-z0, y_eave - 0.05), (-zr, y_ridge - 0.7), (-z1, y_eave - 0.05)]
    for xx in (x0, x1 - th):
        plate(m, col, tri, th, Tr(xx, 0, 0) @ Ry(math.pi / 2), bev=0.0)
    # battens up the gables at the walls' pitch, outside, up to the rake
    bat = []
    u = math.ceil((z0 + 0.45) / PITCH) * PITCH
    while u < z1 - 0.45:
        yt = y_eave + (y_ridge - 0.7 - y_eave) * (1.0 - abs(u - zr) / (zr - z0)) - 0.25
        if yt - y_eave > 0.5:
            bat += [fb(x0 - 0.12, y_eave - 0.04, u - 0.15, x0 + 0.02, yt, u + 0.15), fb(x1 - 0.02, y_eave - 0.04, u - 0.15, x1 + 0.12, yt, u + 0.15)]
        u += PITCH
    if bat: fz(m, BOARD2, bat, bevel=0.03, segs=1)

def outbuildings():
    for (x0, z0, x1, z1, kind) in L.HUTS:
        if kind == 'sauna':
            plank_wall('ac_out', [b for b in L.SOLID if b[6] == 'wood' and b[0] >= x0 - 0.01 and b[3] <= x1 + 0.01 and b[2] >= z0 - 0.01 and b[5] <= z1 + 0.01])
            B('ac_out', PLANK, x0 + 1.2, 0.0, z0 + 1.2, x1 - 1.2, 0.12, z1 - 1.2, bev=0.0)
            B('ac_out', PLANK3, x0 + 1.2, 9.6, z0 + 1.2, x1 - 1.2, 10.0, z1 - 1.2, bev=0.0)
            # the roof (its terraces top at 10.8 / 11.8 / 12.6; the snow surface 13.2 - 0.37 |dz| passes through them)
            gable_x('ac_out', x0, x1, z0, z1, 13.2 - 0.37 * 7.0, 13.2, over=0.8, thick=0.45)
            gable_ends_x('ac_out', x0, x1, z0, z1, 10.0, 13.2 - 0.45)
            # (critic r3/r4 6: "a full-height black slit at the corner": the two walls meet 1.2 in from the corner, past the old
            # 0.8 post) the corner boards wrap the whole wall thickness and a little more
            for (xa, xb) in ((x0 - 0.3, x0 + 1.55), (x1 - 1.55, x1 + 0.3)):
                for (za, zb) in ((z0 - 0.3, z0 + 1.55), (z1 - 1.55, z1 + 0.3)):
                    B('ac_out', ACCENT, xa, 0.0, za, xb, 10.0, zb, bev=0.08)
            light('point', (x0 + x1) / 2, 7.5, (z0 + z1) / 2, (0, -1, 0), 0.6, 14, 0, 'ffcf9a')
        elif kind == 'woodshed':
            plank_wall('ac_out', [(b[0], b[1], max(b[2], L.CLIFF - 0.4), b[3], b[4], b[5]) for b in L.SOLID if b[6] == 'wood' and b[0] >= x0 - 0.01 and b[3] <= x1 + 0.01 and b[2] >= z0 - 1.7 and b[5] <= z1 + 0.01])
            # the lean-to roof: snow over boards, falling to the south (the terraces top 12.4 / 11.4 / 10.4)
            za, zb = L.CLIFF - 1.6, z1 + 0.8
            yf = lambda z: 12.4 - 0.253 * (z + 64.1)
            snow = [(-za, yf(za) - 0.45), (-za, yf(za)), (-zb, yf(zb)), (-zb, yf(zb) - 0.45)]
            plate('ac_roof', SNOW, snow, (x1 - x0) + 1.2, Tr(x0 - 0.6, 0, 0) @ Ry(math.pi / 2), bev=0.2)
            # (critic r2 7: "a crisp flat white slab, reads as a board") soft rolls of snow along both edges of the slope
            for (zq, dy) in ((zb - 0.25, -0.12), (za + 0.25, -0.12)):
                fall('ac_roof', SNOW, [FK.cyl(1.0, x0 - 0.75, x1 + 0.75, segs=14, axis='x', M=Tr(0, yf(zq) + dy, zq) @ Matrix.Diagonal((1.0, 0.42, 0.62, 1.0)))])
            dk = [(-za, yf(za) - 0.95), (-za, yf(za) - 0.45), (-zb, yf(zb) - 0.45), (-zb, yf(zb) - 0.95)]
            plate('ac_out', PLANK2, dk, (x1 - x0) + 1.2, Tr(x0 - 0.6, 0, 0) @ Ry(math.pi / 2), bev=0.04)
            for xx in (x0 + 0.5, x1 - 0.5):
                B('ac_out', ACCENT, xx - 0.35, 0.0, z1 - 0.7, xx + 0.35, yf(z1) - 0.95, z1, bev=0.06)
        elif kind == 'toolshed':
            plank_box('ac_out', x0, 0.0, z0, x1, 10.0, z1)
            B('ac_out', PLANK2, x0 - 0.6, 10.0, z0 - 0.6, x1 + 0.6, 10.5, z1 + 0.6, bev=0.08)
            snowcap(x0 - 0.6, 10.5, z0 - 0.6, x1 + 0.6, z1 + 0.6, th=0.3, inset=0.0, col=SNOW)
            # its door (closed, the accent) and a lamp over it on the south face, a small window on the yard side
            xm = (x0 + x1) / 2
            B('ac_out', ACCENT, xm - 2.2, 0.0, z1, xm + 2.2, 7.6, z1 + 0.2, bev=0.08)
            B('ac_out', ACCENT2, xm - 2.4, 7.6, z1, xm + 2.4, 8.1, z1 + 0.28, bev=0.05)
            Bc('ac_glow', GLOW, xm, 8.9, z1 + 0.5, 0.6, 0.6, 0.4, bev=0.12, kind='neon')
            light('point', xm, 8.6, z1 + 1.4, (0, -1, 0), 0.6, 16, 0, 'ffd9a8')
            xw = x1 if x0 > 0 else x0
            s = 1 if x0 > 0 else -1
            B('ac_out', '3a3f45', min(xw, xw + s * 0.06), 4.0, (z0 + z1) / 2 - 1.5, max(xw, xw + s * 0.06), 6.8, (z0 + z1) / 2 + 1.5, bev=0.0)
            B('ac_out', ACCENT, min(xw, xw + s * 0.2), 3.6, (z0 + z1) / 2 - 1.9, max(xw, xw + s * 0.2), 7.2, (z0 + z1) / 2 + 1.9, bev=0.05)
        elif kind == 'boathouse':
            plank_wall('ac_out', [b for b in L.SOLID if b[6] == 'wood' and b[0] >= x0 - 0.01 and b[3] <= x1 + 0.01 and b[2] >= z0 - 0.01 and b[5] <= z1 + 0.01])
            B('ac_out', PLANK, x0 + 1.2, 0.0, z0 + 1.2, x1 - 1.2, 0.12, z1 - 1.2, bev=0.0)
            gable_x('ac_out', x0, x1, z0, z1, 13.0, 21.0, over=0.8, thick=0.5)
            gable_ends_x('ac_out', x0, x1, z0, z1, 13.0, 21.0)
            B('ac_out', PLANK3, x0 + 1.2, 12.6, z0 + 1.2, x1 - 1.2, 13.0, z1 - 1.2, bev=0.0)
            # (critic r3/r4 6: "a full-height black slit at the corner": the two walls meet 1.2 in from the corner, past the old
            # 0.8 post) the corner boards wrap the whole wall thickness and a little more
            for (xa, xb) in ((x0 - 0.3, x0 + 1.55), (x1 - 1.55, x1 + 0.3)):
                for (za, zb) in ((z0 - 0.3, z0 + 1.55), (z1 - 1.55, z1 + 0.3)):
                    B('ac_out', ACCENT, xa, 0.0, za, xb, 12.3, zb, bev=0.08)     # (critic r3: its top poked through the eave)
            # (critic r3: "the gable and the wall below break at a horizontal seam") a dark belt board along each gable's foot
            for xg_ in (x0 - 0.2, x1 - 0.05):
                B('ac_out', TRIMD, xg_, 12.55, z0 + 0.4, xg_ + 0.25, 13.35, z1 - 0.4, bev=0.05)
            # oars on the back wall
            xw = x0 + 1.25 if x0 < 0 else x1 - 1.25
            for zz in (35.5, 36.6):
                Bc('ac_out', PLANK3, xw, 6.0, zz, 0.18, 8.0, 0.3, bev=0.05)
            light('point', (x0 + x1) / 2, 10.5, (z0 + z1) / 2, (0, -1, 0), 0.6, 20, 0, 'ffd9a8')
        elif kind == 'icehut':
            # (critic r2 3: "plain tall brown boxes with a crisp snow-slab lid and a pale slab at the base") a fishing hut:
            # board-and-batten walls, a pitched roof with snow and bargeboards, a framed door (north, toward the cabin), a
            # framed window and sill (south), corner boards, a stovepipe with a cap; one windswept drift against its west wall
            xm, zm = (x0 + x1) / 2, (z0 + z1) / 2
            plank_box('ac_out', x0, 0.0, z0, x1, 6.2, z1)
            gable_x('ac_out', x0, x1, z0, z1, 6.4, 7.6, over=0.5, thick=0.35)
            gable_ends_x('ac_out', x0, x1, z0, z1, 6.2, 7.6, th=0.4)
            fz('ac_out', TRIMD, [fb(xx - 0.2, 0.0, zz - 0.2, xx + 0.2, 6.3, zz + 0.2) for xx in (x0, x1) for zz in (z0, z1)], bevel=0.05, segs=1)
            fcarve('ac_out', TRIMD, [fb(xm - 1.45, 0.0, z0 - 0.2, xm + 1.45, 5.35, z0 + 0.02)], [fb(xm - 1.1, -1.0, z0 - 1.0, xm + 1.1, 5.0, z0 + 1.0)], bevel=0.06, segs=1, cut_bevel=0.03)
            fcarve('ac_out', ACCENT, [fb(xm - 1.08, 0.02, z0 - 0.1, xm + 1.08, 4.98, z0 + 0.01)], [fb(xx - 0.04, 0.3, z0 - 1.0, xx + 0.04, 4.7, z0 - 0.05) for xx in (xm - 0.36, xm + 0.36)], bevel=0.05, segs=1, cut_bevel=0.01)
            fz('ac_out', IRON, [fb(xm + 0.62, 2.3, z0 - 0.28, xm + 0.78, 2.95, z0 - 0.06)], bevel=0.03, segs=1)
            fcarve('ac_out', TRIMD, [fb(xm - 1.25, 3.2, z1 - 0.02, xm + 1.25, 5.25, z1 + 0.2)], [fb(xm - 0.9, 3.55, z1 - 1.0, xm + 0.9, 4.9, z1 + 1.0)], bevel=0.05, segs=1, cut_bevel=0.03)
            B1('ac_out', '3a3f45', xm - 0.92, 3.53, z1 - 0.02, xm + 0.92, 4.92, z1 + 0.06, bev=0.0)
            fz('ac_out', PLANK2, [fb(xm - 1.4, 2.95, z1 - 0.02, xm + 1.4, 3.25, z1 + 0.42)], bevel=0.05, segs=1)
            xp_, zp_ = x1 - 1.1, z1 - 1.3
            fz('ac_out', IRON, [fcyY(xp_, 6.0, zp_, 0.26, 2.9, segs=10)], bevel=0.0)
            fz('ac_out', IRON, [flathe([(0.0, 0.0), (0.62, 0.0), (0.0, 0.42)], xp_, 9.05, zp_, segs=10)] +
                               [frod((xp_ + 0.2 * math.cos(a), 8.75, zp_ + 0.2 * math.sin(a)), (xp_ + 0.2 * math.cos(a), 9.12, zp_ + 0.2 * math.sin(a)), 0.04, segs=4) for a in (0.3, 2.4, 4.5)], bevel=0.0)
            drift('ac_drift', SNOWLIP, x0 - 1.0, zm + 0.4, 1.7, (z1 - z0) / 2 + 0.4, 1.5, 0.0, 0.15, 4100 + int(abs(x0) + abs(z0)))

def crates():
    # (critic r1 3: "plain brown boxes, a sharp snow-slab lid, a pale plate poking out under the base") ONE crate each:
    # planks let in, a frame round every face's edge, a diagonal brace; a soft snow cushion on its lid
    for (x0, y0, z0, x1, y1, z1) in L.CRATES:
        cuts = []
        for yy in [y0 + (y1 - y0) * k / 4 for k in range(1, 4)]:
            cuts += [fb(x0 + 0.35, yy - 0.04, z0 - 1, x1 - 0.35, yy + 0.04, z0 + 0.05), fb(x0 + 0.35, yy - 0.04, z1 - 0.05, x1 - 0.35, yy + 0.04, z1 + 1),
                     fb(x0 - 1, yy - 0.04, z0 + 0.35, x0 + 0.05, yy + 0.04, z1 - 0.35), fb(x1 - 0.05, yy - 0.04, z0 + 0.35, x1 + 1, yy + 0.04, z1 - 0.35)]
        fcarve('ac_yard', PLANK, [fb(x0 + 0.1, y0, z0 + 0.1, x1 - 0.1, y1 - 0.1, z1 - 0.1)], cuts, bevel=0.06, segs=1, cut_bevel=0.01)
        fr = [fb(a - 0.2, y0 - 0.02, b - 0.2, a + 0.2, y1 + 0.02, b + 0.2) for (a, b) in ((x0 + 0.1, z0 + 0.1), (x1 - 0.1, z0 + 0.1), (x0 + 0.1, z1 - 0.1), (x1 - 0.1, z1 - 0.1))]   # (a hair past the rails' planes: FUSE STRAY)
        for yy in (y0, y1 - 0.38):
            fr += [fb(x0 - 0.04, yy, z0 - 0.04, x1 + 0.04, yy + 0.38, z0 + 0.3), fb(x0 - 0.04, yy, z1 - 0.3, x1 + 0.04, yy + 0.38, z1 + 0.04),
                   fb(x0 - 0.04, yy, z0 + 0.25, x0 + 0.3, yy + 0.38, z1 - 0.25), fb(x1 - 0.3, yy, z0 + 0.25, x1 + 0.04, yy + 0.38, z1 - 0.25)]
        fz('ac_yard', PLANK2, fr, bevel=0.05, segs=1)
        # (the braces their own piece, no bevel: bevelled with the frame they threw a vertex to 1e31, FUSE STRAY)
        fz('ac_yard', PLANK2, [frod((x0 + 0.35, y0 + 0.45, z0 + 0.03), (x1 - 0.35, y1 - 0.45, z0 + 0.03), 0.15, segs=6), frod((x0 + 0.35, y0 + 0.45, z1 - 0.03), (x1 - 0.35, y1 - 0.45, z1 - 0.03), 0.15, segs=6)], bevel=0.0)
        fz('ac_snow', SNOW, [fb(x0 + 0.3, y1 - 0.1, z0 + 0.3, x1 - 0.3, y1 + 0.32, z1 - 0.3)], bevel=0.2, segs=3)

def firewoods():
    """every woodpile: logs lying along the pile in rows (its long faces show the logs, its ends the cut grain), a dark
    core behind them, snow on top. everything inside the hit box"""
    rr = random.Random(9)
    for (x0, y0, z0, x1, y1, z1) in L.FIREWOOD:
        h = y1
        long_x = (x1 - x0) >= (z1 - z0)
        a0, a1 = (x0, x1) if long_x else (z0, z1)
        c0, c1 = (z0, z1) if long_x else (x0, x1)
        # (critic r1 5: "half crib, half flat panel box") the core set well back, dark; log ends fill the pile's END faces
        if long_x: B1('ac_yard', '3e3127', x0 + 0.9, 0.0, z0 + 0.9, x1 - 0.9, h - 0.6, z1 - 0.9, bev=0.0)
        else: B1('ac_yard', '3e3127', x0 + 0.9, 0.0, z0 + 0.9, x1 - 0.9, h - 0.6, z1 - 0.9, bev=0.0)
        nn = max(1, int((c1 - c0) / 1.05))
        for k2 in range(max(1, int((h - 0.45) / 1.04))):
            for j2 in range(nn):
                cc2 = c0 + (c1 - c0) * (j2 + 0.5) / nn
                yc2 = 0.52 + k2 * 1.04
                for (e_, s_) in ((a0 + 0.35, -1), (a1 - 0.35, 1)):
                    if long_x: cylx('ac_yard', (LOG, LOG2)[(j2 + k2) % 2], e_ - 0.3, e_ + 0.3, yc2, cc2, 0.5, segs=8, bev=0.0)
                    else: cylz('ac_yard', (LOG, LOG2)[(j2 + k2) % 2], e_ - 0.3, e_ + 0.3, cc2, yc2, 0.5, segs=8, bev=0.0)
        rows = max(1, int((h - 0.45) / 1.04))
        for k in range(rows):
            for side in (0, 1):
                r = 0.5 + rr.random() * 0.06
                yc = r + k * 1.04
                cc = (c0 + r) if side == 0 else (c1 - r)
                e0, e1 = a0 + rr.random() * 0.4, a1 - rr.random() * 0.4
                col = (LOG, LOG2, '836349')[int(rr.random() * 3)]
                if a1 - a0 > 10.0:      # (critic r3 7, the spawn walls: "the far ends taper to points", "rows don't line up") square ends, even rows
                    r = 0.53; yc = r + k * 1.04; cc = (c0 + r) if side == 0 else (c1 - r); e0, e1 = a0 + 0.08, a1 - 0.08
                if long_x:
                    cylx('ac_yard', col, e0, e1, yc, cc, r, segs=8, bev=0.0)
                    cylx('ac_yard', ENDGRAIN, e0 - 0.05, e0 + 0.01, yc, cc, r * 0.82, segs=8, bev=0.0)
                    cylx('ac_yard', ENDGRAIN, e1 - 0.01, e1 + 0.05, yc, cc, r * 0.82, segs=8, bev=0.0)
                else:
                    cylz('ac_yard', col, e0, e1, cc, yc, r, segs=8, bev=0.0)
                    cylz('ac_yard', ENDGRAIN, e0 - 0.05, e0 + 0.01, cc, yc, r * 0.82, segs=8, bev=0.0)
                    cylz('ac_yard', ENDGRAIN, e1 - 0.01, e1 + 0.05, cc, yc, r * 0.82, segs=8, bev=0.0)
        top = rows * 1.04
        # (4 Dec 2026, critic B on the moved spawn stacks: "the rows don't end together" where a stack runs into a drift) the
        # snow heaped up against that end, over the whole end, inside the stack's own hit box: every row ends square into it
        for (dcx, dcz, drx, drz, dh, dyaw, dlean) in L.DRIFTS:
            dc_a, dc_c = (dcx, dcz) if long_x else (dcz, dcx)
            if not (c0 - drx <= dc_c <= c1 + drx): continue
            for (end, sg) in ((a0, -1), (a1, 1)):
                if abs(dc_a - end) < max(drx, drz) * 0.8:
                    # (critic B r2: "a hard-edged rectangular white block") ONE rounded drift: a half-buried smooth mound over
                    # the end, no vertical faces, sloping away into the snowbank and over the crib logs' ends
                    ca, cc = end - sg * 0.4, (c0 + c1) / 2
                    ha, hc = 3.4, (c1 - c0) / 2 + 1.5
                    if long_x: K.blob('ac_snow', SNOW, ca, 0.0, cc, 1.0, sy=h + 0.55, sub=3, sx=ha, sz=hc)
                    else: K.blob('ac_snow', SNOW, cc, 0.0, ca, 1.0, sy=h + 0.55, sub=3, sx=hc, sz=ha)
        # snow lying on the top row (its top is the hit box's)
        # (critic r1: "a hard snow slab") a soft snow roll lying along the top logs
        hh = h - min(top - 0.2, h - 0.45)
        if a1 - a0 > 10.0:
            # (critic r2 6, the spawn walls: "only one end of each stack staggered", "the snow cap a uniform slab") a crib of
            # cross logs at BOTH ends, every other row; the snow in uneven drifts along the top, not one roll
            for k in range(1, rows, 2):
                yk = 0.5 + k * 1.04
                for e_ in (a0 + 0.55, a1 - 0.55):    # (critic r3: "the crib logs read as small dark nubs": they stand proud of both faces now)
                    if long_x: cylz('ac_yard', LOG2, c0 - 0.35, c1 + 0.35, e_, yk, 0.5, segs=8, bev=0.0)
                    else: cylx('ac_yard', LOG2, c0 - 0.35, c1 + 0.35, yk, e_, 0.5, segs=8, bev=0.0)
                    if long_x:
                        for cq in (c0 - 0.36, c1 + 0.31): cylz('ac_yard', ENDGRAIN, cq, cq + 0.05, e_, yk, 0.41, segs=8, bev=0.0)
                    else:
                        for cq in (c0 - 0.36, c1 + 0.31): cylx('ac_yard', ENDGRAIN, cq, cq + 0.05, yk, e_, 0.41, segs=8, bev=0.0)
            nseg = int((a1 - a0) / 6.0) + 1
            for s_ in range(nseg):
                sa = max(a0 + 0.2, a0 + (a1 - a0) * s_ / nseg - 0.7)
                sb = min(a1 - 0.2, a0 + (a1 - a0) * (s_ + 1) / nseg + 0.7)
                hs = hh * rr.uniform(0.42, 0.68)
                wq = (c1 - c0) / 2 - rr.uniform(0.1, 0.4)
                if long_x: fall('ac_snow', SNOW, [FK.cyl(1.0, sa, sb, segs=14, axis='x', M=Tr(0, h - hh * 0.55, (z0 + z1) / 2 + rr.uniform(-0.2, 0.2)) @ Matrix.Diagonal((1.0, hs, wq, 1.0)))])
                else: fall('ac_snow', SNOW, [FK.cyl(1.0, sa, sb, segs=14, M=Tr((x0 + x1) / 2 + rr.uniform(-0.2, 0.2), h - hh * 0.55, 0) @ Matrix.Diagonal((wq, hs, 1.0, 1.0)))])
        elif long_x: fall('ac_snow', SNOW, [FK.cyl(1.0, x0 + 0.2, x1 - 0.2, segs=14, axis='x', M=Tr(0, h - hh * 0.55, (z0 + z1) / 2) @ Matrix.Diagonal((1.0, hh * 0.6, (z1 - z0) / 2 - 0.15, 1.0)))])
        else: fall('ac_snow', SNOW, [FK.cyl(1.0, z0 + 0.2, z1 - 0.2, segs=14, M=Tr((x0 + x1) / 2, h - hh * 0.55, 0) @ Matrix.Diagonal(((x1 - x0) / 2 - 0.15, hh * 0.6, 1.0, 1.0)))])

def fences():
    for (x0, z0, x1, z1) in L.FENCES:
        along_x = (x1 - x0) > (z1 - z0)
        a0, a1 = (x0, x1) if along_x else (z0, z1)
        c = (z0 + z1) / 2 if along_x else (x0 + x1) / 2
        n = max(1, int(round((a1 - a0) / 4.5)))
        for i in range(n + 1):
            u = a0 + (a1 - a0) * i / n
            if along_x: cyl('ac_yard', LOG2, u, 0.0, c, 0.28, 2.75, segs=8, bev=0.06)
            else: cyl('ac_yard', LOG2, c, 0.0, u, 0.28, 2.75, segs=8, bev=0.06)
        for y in (1.25, 2.25):
            if along_x: cylx('ac_yard', LOG, a0, a1, y, c + 0.15, 0.2, segs=7, bev=0.0)
            else: cylz('ac_yard', LOG, a0, a1, c + 0.15, y, 0.2, segs=7, bev=0.0)
        # (critic r2 7: "short orphan segments that start and stop in the snow") each run ends in a stout capped end post,
        # snow banked against it
        for u in (a0, a1):
            px_, pz_ = (u, c) if along_x else (c, u)
            fz('ac_yard', LOG2, [flathe([(0.0, 0.0), (0.42, 0.0), (0.42, 3.05), (0.3, 3.3), (0.0, 3.35)], px_, 0.0, pz_, segs=10)], bevel=0.0)
            hemi('ac_drift', SNOWLIP, px_, pz_, 0.95, 0.95, 0.85, 0.0, us=12, vs=4)
        # half buried: a long low drift along it
        L_ = a1 - a0
        cxm = (a0 + a1) / 2
        if along_x: hemi('ac_drift', SNOWLIP, cxm, c, L_ / 2 + 0.6, 1.3, 1.05, 0.0, us=20, vs=6)
        else: hemi('ac_drift', SNOWLIP, c, cxm, 1.3, L_ / 2 + 0.6, 1.05, 0.0, us=20, vs=6)

def rocks():
    rr = random.Random(31)
    for i, (x0, y0, z0, x1, y1, z1) in enumerate(L.ROCKS):
        col = (ROCK, ROCK2)[int(abs(x0 * 7 + z0)) % 2]
        facet_rock('ac_rock', col, x0, y0 - 0.2, z0, x1, y1, z1, 3100 + i, sub=2 if (x1 - x0) > 4 else 1)

def drift(model, col, cx, cz, rx, rz, h, yaw, lean, seed, y0=0.0):
    """(critic r1 6: "perfect hemispheres, an igloo look") a windswept drift: a long low back slope, a steeper lee face
    under a crest, its skin rippled by noise; it stays inside its rx x h x rz"""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=10, radius=1.0)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(-math.pi / 2, 4, 'X'))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -1e-4], context='VERTS')
    off = Vector((seed * 3.1, seed * 1.7, seed * 0.9))
    for v in bm.verts:
        x, y, z = v.co; y = max(0.0, y)
        y2 = y ** (0.85 if x > 0 else 1.35)                    # (a steep lee side at +x, a long back slope)
        crest = 0.12 * max(0.0, 1 - abs(x - 0.25) * 3) * y     # (a lip along the crest)
        n_ = noise.noise(Vector((x * 2.2, y * 2.2, z * 2.2)) + off) * 0.06
        v.co = Vector((x * (0.92 + 0.08 * y) + lean * y, min(1.0, (y2 + crest + n_ * y) * 0.97), z * (1.0 - 0.1 * y)))
    for f in bm.faces: f.smooth = True
    M = Tr(cx, y0, cz) @ Ry(math.radians(yaw)) @ Matrix.Diagonal((rx, h, rz, 1.0))
    put(model, 'plastic', col, bm, M)

def drifts():
    for i, (cx, cz, rx, rz, h, yaw, lean) in enumerate(L.DRIFTS):
        drift('ac_drift', SNOWLIP if (int(cx) + int(cz)) % 2 else SNOW, cx, cz, rx, rz, h, yaw, lean, 3700 + i)

def pine(x, z, r, h, y0=0.0, m='ac_tree', segs=10, cheap=False, high=False):
    """a chunky pine: a trunk, stacked cone tiers, snow lying on each tier's upper part"""
    # (critic r1 6: "stacked flat-bottomed cone tiers, a fat plain trunk, faceted") a slim trunk flaring at its foot; each
    # tier a star of drooping boughs round a hollowed underside, snow lying on its upper boughs
    fall(m, TRUNK, [flathe([(0.0, 0.0), (r * 1.25, 0.0), (r * 0.8, 0.6), (r * 0.62, h * 0.3), (r * 0.42, h * 0.6), (0.0, h * 0.62)], x, y0, z, segs=8)])
    tiers = [(0.2, 0.52, 7.6), (0.38, 0.68, 6.2), (0.54, 0.82, 4.7), (0.7, 0.95, 3.2), (0.84, 1.08, 1.8)]
    if high:      # (in play: the lowest branches clear of heads and sight lines, about 10 up)
        tiers = [(0.3, 0.56, 7.0), (0.44, 0.7, 5.8), (0.58, 0.84, 4.5), (0.72, 0.96, 3.1), (0.85, 1.08, 1.8)]
    # (critic B: "a second tree type, solid dark cones with no snow, its top cone floating over a gap") the far pines keep
    # every tier and their snow too, with fewer cards
    sc = (h / 30.0) * (0.9 + 0.2 * rnd.random())
    rot = rnd.random() * 6.28
    for i, (a, b, R) in enumerate(tiers):
        R *= sc
        ya, yb = y0 + h * a, y0 + h * b
        # (4 Dec 2026, the owner's foliage sweep: "replace all the hedges and shrubs with our new foliage plan") each tier a
        # slim dark core (the shade inside the boughs) and needle-tuft cards round its slope and over its rim, so the
        # boughs are see-through needles, not a solid faceted star; the snow still lies on the upper boughs
        # (critic B: "white snow saucers on a thin dark pole, far skinnier than the old trees") the old tier's own
        # silhouette as the dark core, and many bigger cards round and under it, attached at its rim
        # (4 Dec 2026, main: "harsh black holes between the card tiers") the core a deep needle green, not near-black: the
        # gaps between the cards read as shade inside the boughs, not as voids
        put(m, 'plastic', '2b4535', star_tier(x, ya, z, R * 0.86, yb - ya, 9 if not cheap else 7, rot + i * 0.35))
        pts = []
        nc = int((14 + 4.0 * R) * (0.7 if cheap else 1.0))
        for k in range(nc):
            t = rnd.random() ** 0.8
            a_ = rnd.uniform(0, 2 * math.pi)
            rad = R * 0.86 * (1 - t) + 0.15
            pts.append((Vector((x + math.cos(a_) * rad, ya + (yb - ya) * t * 0.9, z + math.sin(a_) * rad)), Vector((math.cos(a_), 0.5, math.sin(a_))).normalized()))
        for k in range(max(3, nc // 3)):
            a_ = rnd.uniform(0, 2 * math.pi)
            pts.append((Vector((x + math.cos(a_) * R * 0.9, ya - 0.1, z + math.sin(a_) * R * 0.9)), Vector((math.cos(a_) * 0.7, -0.7, math.sin(a_) * 0.7)).normalized()))
        OP.leaf_cards(m, pts, seed=int(abs(x * 13 + z * 7)) + i, size=(max(1.6, R * 0.5), max(2.4, R * 0.78)), lift=(0.0, 0.2), tilt=24.0, tint='eef3ea' if i % 2 == 0 else 'e4ebe0', kind='needle')
        yc = ya + (yb - ya) * 0.4
        put('ac_tsnow', 'plastic', FROST, star_tier(x, yc + 0.1, z, R * 0.62, (yb - yc) * 0.72, 9, rot + i * 0.35, droop=0.06, hollow=0.0))

def star_tier(x, y, z, R, H, n, rot, droop=0.12, hollow=0.3):
    """one pine tier: an apex, a star skirt of n drooping bough tips (out to R) and notches between (0.7 R), the
    underside hollowed up into the tier (not a flat plate)"""
    bm = bmesh.new()
    apex = bm.verts.new((x, y + H, z))
    rim = []
    for k in range(2 * n):
        a = rot + math.pi * k / n
        tip = k % 2 == 0
        rr_ = R if tip else R * 0.7
        yy = y - (droop * R if tip else -0.04 * R)
        rim.append(bm.verts.new((x + rr_ * math.cos(a), yy, z + rr_ * math.sin(a))))
    under = bm.verts.new((x, y + H * hollow, z))
    for k in range(2 * n):
        j = (k + 1) % (2 * n)
        bm.faces.new((apex, rim[k], rim[j]))
        bm.faces.new((under, rim[j], rim[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for e in bm.edges: e.smooth = False
    return bm

def trees():
    for (x, z, r, h, y0) in L.TREES:
        pine(x, z, r, h + 4.0, y0, high=True)

def firepit():
    # (critic r1 4: "a pile of grey balls, no ring or ash") a ring of faceted stones set shoulder to shoulder, a dished ash
    # bed inside it, three charred logs crossed over it, glowing ends
    cx, cz, r = L.FIREPIT
    n = 12
    rr_ = random.Random(77)
    for k in range(n):
        # (4 Dec: twelve equal icosahedra read as dice) each stone its own size, longer along the ring, turned to it, low
        a = 2 * math.pi * k / n + rr_.uniform(-0.06, 0.06)
        px, pz = cx + (r - 0.65) * math.cos(a), cz + (r - 0.65) * math.sin(a)
        w_, d_, h_ = rr_.uniform(1.45, 1.8), rr_.uniform(0.95, 1.2), rr_.uniform(0.8, 1.15)
        facet_rock('ac_yard', (STONE, STONE2)[k % 2], px - w_ / 2, -0.1, pz - d_ / 2, px + w_ / 2, h_, pz + d_ / 2, 3500 + k, sub=2, snow=(k % 4 == 0), yaw=-(a + math.pi / 2))
    fall('ac_yard', '3d3936', [flathe([(0.0, 0.0), (r - 0.9, 0.0), (r - 0.95, 0.22), (r * 0.4, 0.12), (0.0, 0.1)], cx, 0.0, cz, segs=24)])
    # (critic r2 7: "a perfect thin six-spoke asterisk of equal rods reads as a symbol") a fire lay: three thick, uneven logs
    # leaning in together, their tops a little apart, and a split log lying across the front; embers glowing under them
    logs_ = []
    for (a, l, r_, lift, tw) in ((0.5, 1.95, 0.34, 1.15, 2.3), (2.6, 1.7, 0.3, 0.95, 2.0), (4.35, 1.85, 0.32, 1.25, 2.6)):
        bx_, bz_ = cx + math.cos(a) * l, cz + math.sin(a) * l
        tx_, tz_ = cx + math.cos(a + tw) * 0.28, cz + math.sin(a + tw) * 0.28
        logs_.append(frod((bx_, 0.32, bz_), (tx_, lift, tz_), r_, segs=8))
    logs_.append(frod((cx - 1.25, 0.34, cz + 0.75), (cx + 1.05, 0.38, cz + 1.05), 0.27, segs=8))
    fz('ac_yard', '3a3330', logs_, bevel=0.0)
    Bc('ac_glow', EMBER, cx, 0.26, cz, 1.1, 0.16, 0.9, bev=0.08, kind='neon', yaw=0.4)
    Bc('ac_glow', EMBER, cx + 0.35, 0.3, cz - 0.3, 0.5, 0.2, 0.4, bev=0.08, kind='neon', yaw=1.3)

# ================================================================ the edge: snowbanks at the old edge, pines past it, the rock wall behind the ridge
def edge():
    E, ZE = L.X_EDGE, L.Z_EDGE
    rr = random.Random(5)
    m = 'ac_edge'
    # snowbank walls standing right on the old edge (the step's face), 10 high, rounded
    # (critic r1 5: "dark slivers where pieces don't meet") the banks run past each other at the corners
    B(m, SNOW2, -E - 9.0, -0.5, ZE - 2.5, E + 9.0, 10.0, ZE + 7.0, bev=2.2)
    for s in (-1, 1):
        x0, x1 = (E - 0.3, E + 7.0) if s > 0 else (-E - 7.0, -E + 0.3)
        B(m, SNOW2, x0, -0.5, L.CLIFF - 2.5, x1, 9.95, ZE + 2.0, bev=2.2)
        B(m, SNOW2, x0, L.RIDGE - 0.5, -ZE, x1, L.RIDGE + 10.0, L.CLIFF + 1.0, bev=2.2)
        B(m, ROCK2, min(x0, x1), -0.5, -ZE, max(x0, x1), L.RIDGE - 0.3, L.CLIFF + 0.3, bev=0.6)
    # the mountainside behind the ridge: rock masses of their own heights, each a little back from the edge, snow on top
    x = -E - 45.0
    while x < E + 45.0:
        w = 10.0 + rr.random() * 14.0
        top = 24.0 + rr.random() * 24.0
        back = rr.random() * 2.5
        d = 12.0 + rr.random() * 12.0
        # (critic r1 3: "crumpled flat-shaded facets, trees pass through, a broken-geometry look") each mass a crisp faceted
        # crag with snow lying on its top facets; the pines that stood through them are gone
        facet_rock(m, (ROCK, ROCK2, ROCKD)[int(rr.random() * 3)], x - 1.5, L.RIDGE - 2.5, -ZE - back - d - 2.0, x + w + 2.5, top, -ZE - back, 3300 + int(x * 3))
        rr.random()
        x += w
    # a loose row of pines on the ridge top just past the edge, in front of the rock
    u = -E - 30.0 + rr.random() * 5.0
    while u < E + 30.0:
        pine(u, -ZE - 3.5 - rr.random() * 3.0, 1.3, 28.0 + rr.random() * 10.0, L.RIDGE - 0.4, m='ac_etree', segs=7, cheap=True)
        u += 11.0 + rr.random() * 7.0
    # lumps along the snowbanks' tops, low drifts against their faces
    for (ax, a0, a1, c, s, ybase) in (('x', -E, E, ZE, 1, 0.0), ('z', L.CLIFF, ZE, E, 1, 0.0), ('z', L.CLIFF, ZE, -E, -1, 0.0),
                                      ('z', -ZE, L.CLIFF, E, 1, L.RIDGE), ('z', -ZE, L.CLIFF, -E, -1, L.RIDGE)):
        u = a0 + 4.0
        while u < a1 - 4.0:
            r1 = 5.0 + rr.random() * 5.0
            if ax == 'x':
                hemi(m, SNOW2, u, c + 3.8, r1, 3.6, 2.0 + rr.random() * 2.5, 0.0, y0=ybase + 9.0, us=12, vs=5)
                if rr.random() < 0.6: hemi('ac_drift', SNOWLIP, u + 4.0, c, 4.0 + rr.random() * 3.0, 2.4, 1.4 + rr.random() * 0.9, 0.0, y0=ybase, us=12, vs=5)
            else:
                hemi(m, SNOW2, c + s * 3.8, u, 3.6, r1, 2.0 + rr.random() * 2.5, 0.0, y0=ybase + 9.0, us=12, vs=5)
                if rr.random() < 0.6: hemi('ac_drift', SNOWLIP, c, u + 4.0, 2.4, 4.0 + rr.random() * 3.0, 1.4 + rr.random() * 0.9, 0.0, y0=ybase, us=12, vs=5)
            u += 10.0 + rr.random() * 6.0
    # pines on the step past the snowbanks (cheap ones), two loose rows
    for row, off in ((0, 13.0), (1, 24.0)):
        for (ax, a0, a1, fixed, sgn) in (('x', -E - 30, E + 30, ZE, 1), ('z', L.CLIFF, ZE + 30, E, 1), ('z', L.CLIFF, ZE + 30, -E, -1)):
            u = a0 + rr.random() * 6.0
            while u < a1:
                if ax == 'x': x, z = u, fixed + off + rr.random() * 4.0
                else: x, z = fixed + sgn * (off + rr.random() * 4.0), u
                pine(x, z, 1.3, 30.0 + rr.random() * 12.0, 0.0, m='ac_etree', segs=7, cheap=True)
                u += 13.0 + rr.random() * 7.0
    # beyond the walls: dark tree masses, the snow plane, the mountains in the haze
    mf = 'ac_far'
    B(mf, FAR2, -900, -2.0, -900, 900, -1.2, 900, bev=0.0)
    # the forest past the walls: two rows of tall cheap pines round the south, east and west
    for off in (48.0, 76.0):
        for (ax, a0, a1, fixed, sgn) in (('x', -E - 90, E + 90, ZE, 1), ('z', L.CLIFF - 20, ZE + 90, E, 1), ('z', L.CLIFF - 20, ZE + 90, -E, -1)):
            u = a0 + rr.random() * 8.0
            while u < a1:
                if ax == 'x': x, z = u, fixed + off + rr.random() * 8.0
                else: x, z = fixed + sgn * (off + rr.random() * 8.0), u
                pine(x, z, 1.6, 36.0 + rr.random() * 16.0, -1.2, m='ac_ftree', segs=7, cheap=True)
                u += 19.0 + rr.random() * 10.0
    # the mountains round the valley
    for k in range(15):
        a = 2 * math.pi * k / 15 + rr.random() * 0.25
        R = 520.0 + rr.random() * 230.0
        rad = 110.0 + rr.random() * 60.0
        peak(R * math.cos(a), R * math.sin(a), rad, 190.0 + rr.random() * 170.0, rr.random() * 6.28)
        if rr.random() < 0.6:
            a2 = a + 0.12
            peak((R + 40) * math.cos(a2), (R + 40) * math.sin(a2), rad * 0.6, 120.0 + rr.random() * 80.0, rr.random() * 6.28)

# ================================================================ build
ground(); ridge(); logs(); frames(); floors(); stairs(); rails(); hearth(); roof(); porches(); furniture(); cabin_lights()
outbuildings(); crates(); firewoods(); fences(); rocks(); drifts(); trees(); firepit(); edge()

solid = [(b[0], b[1], b[2], b[3], b[4], b[5]) + HIT[b[6]] for b in L.HIT_SOLID]
rotb = [(r[0], r[1], r[2], r[3], r[4], r[5], r[6]) + HIT[r[7]] + (r[8],) for r in L.HIT_ROT]
INFO.update(L.WALLBOX)
# (the boathouses solid to the old lid: open roofs you can stand on, the kit's own shape and nothing above it, as on the
# Gut and Suburb v2 since 18 Nov 2026: roofs.open_up)
import roofs
solid, rotb, _roofs = roofs.open_up(solid, rotb, L.LID, K.PIECES)
print('ROOFS', _roofs)
K.write_layout(LAYOUT, INFO, solid, [tuple(p) for p in L.PADS], [tuple(p) for p in L.SPAWNS], L.TEAM,
               water=[tuple(w) for w in L.WATER], src='tools/roblox/arctic_models.py', rot=rotb)
_tri = {}
for (mname, key), items in K.PIECES.items():
    _tri[mname] = _tri.get(mname, 0) + sum(sum(len(f.verts) - 2 for f in bm.faces) for bm, M in items)
print('TRIS BY MODEL', sorted(_tri.items(), key=lambda kv: -kv[1]), 'TOTAL', sum(_tri.values()))
VIEWS = [
    ('over', (-250, 190, 250), (0, 0, -10), 22),
    ('att_spawn', (-147, 6.5, 2), (-30, 8, -8), 20),
    ('def_spawn', (147, 6.5, 2), (30, 8, -8), 20),
    ('cabin_out', (-62, 11, 34), (0, 12, -26), 22),
    ('upstairs', (-27, 17.4, -21), (-20, 15.5, -44), 18),
    ('gallery', (-11, 17.4, -45), (8, 6, -16), 18),
    ('pond', (-84, 6, 44), (30, 4, 54), 20),
    ('ridge', (-124, 20.5, -84), (10, 18, -82), 20),
    ('roof', (-31, 32.5, -40), (20, 26, -20), 18),
    ('woods', (-60, 6, 104), (40, 6, 70), 20),
    ('boat', (-80, 7, 50), (-94, 1.2, 39), 36),
    ('boat2', (-106, 5, 30), (-94, 1.2, 39), 36),
    ('boat3', (-90.5, 4.8, 47.5), (-94, 1.0, 39), 30),        # (28 Nov 2026: inside the boathouse; boat2 stands outside its wall)
]
if os.environ.get('ARCTIC_VIEWS'):
    VIEWS = [v for v in VIEWS if v[0] in os.environ['ARCTIC_VIEWS'].split(',')]
if PREVIEW and '--no-preview' not in K.FLAGS:
    _orig = K.render_previews
    def _render(folder, views, prefix, **pv):
        for (kind, p, d, b, r, a, col) in K.LIGHTS:
            ld = bpy.data.lights.new('l', 'POINT'); ld.energy = b * r * r * 4.0; ld.shadow_soft_size = 1.0
            ld.color = [int(col[j:j + 2], 16) / 255 for j in (0, 2, 4)]
            ob = bpy.data.objects.new('l', ld); bpy.context.scene.collection.objects.link(ob)
            ob.location = (K.P @ Vector((p[0], p[1], p[2], 1))).xyz
        _orig(folder, views, prefix, **pv)
    K.render_previews = _render
K.finish('arctic', OUT_DIR, PREVIEW, VIEWS, prefix='arctic', sky=(0.66, 0.73, 0.82), sun_rot=(62, 0, -18), sun_energy=2.6)
