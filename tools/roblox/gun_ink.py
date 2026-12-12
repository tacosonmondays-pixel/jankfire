# Comic ink for the guns (owner, 11 Dec 2026: "how about can you add both outline and shading but let players disable
# or enable one both or none"). Bakes, for ONE gun, the two layers as plain meshes in one .glb (uploaded as a Model and
# installed in Edit by roblox/studio-tools/InkBook.luau; drawn by client/GunInk.client.luau):
#   A  OUTLINE: an inverted hull, thick on the back/bottom (shadow) side, solid from the stock and breaking into
#      shrinking round dots towards the muzzle, then clear (the strip pictures A<s>, one per lattice step).
#   D  SHADING: halftone dots printed on the gun's own faces (its triangles pushed out a hair). Tone = a fixed key light
#      in gun space + height (60 % the piece's own, 40 % the whole gun, power 1.5 so the upper part of each side stays
#      clean) + soft occlusion (only darkens what is already in shadow), sampled at the kit's vertices and cut into 10
#      bands along its own contour lines; every band draws from ONE atlas of 10 dot tiles (picture DA).
# Per GROUP: each moving node of the gun (Weapons.luau mdl.parts: mag, charge, pump, slide, cylinder ... and the
# Redline's needle) gets its own pieces so they ride with it; everything else is "body". The sights' shading is its own
# first-person group "sight" (faded while aiming).
# Per VIEW: fp (your own gun, from the first-person eye) and tp (every gun seen from outside).
# Piece names: "<A|D>~<fp|tp>~<group>~<line|sh>" + "inkorigin" (a 4 mm cube at the file origin: the import scale).
# Frames: the gun file's (metres, +y up, -z muzzle, +x charge-handle side); Blender = (-X, Z, Y).
# Per gun (gun_ink_guns.json): move = its moving nodes, kfp / ktp (the AR's first-person / third-person K over this
#   gun's), eye = [px,py,pz, fx,fy,fz, ux,uy,uz] (the first-person hip camera in file metres; null = the AR's).
# run: blender -b --factory-startup -P gun_ink.py -- <gun> [render_dir|-] [out_dir]
#   reads roblox/assets/weapons-kit/w_<gun>.glb, writes <out_dir or roblox/assets/ink>/ink_<gun>.glb + _info.json
# Pictures: gun_ink_pics.py (same maths; the strip steps it draws are S_SET below).
#
# SWAPPABLE SIGHTS (12 Dec 2026, guns-remodel's optics; shared/GunOptics.luau is read for this gun's row):
#   group "iron" = the pieces GunOptics hides while an optic is on (its `hide` list: a node, "sight", or one slot of a
#     node, "slide__plate"): their own hull and dots, so GunInk can hide them with the irons (their carrier is an iron
#     piece, which GunOptics makes Transparency 1)
#   group "mount" and "opt_<sight>" = the mount (in the gun's frame) and each sight's optic (its model at the row's seat,
#     scaled by s), baked in the gun's frame with the gun as context: the same strip, widths, light and dots as the gun.
#     The lens and glass panes get no ink and don't shade (the window stays clear). GunInk moves them onto OpticRoot.
import bpy, bmesh, sys, json, math, os, re
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
GID = argv[0]
CFG = dict(json.load(open(os.path.join(HERE, "gun_ink_guns.json")))[GID], id=GID)
GUN = os.path.join(ROOT, "roblox", "assets", "weapons-kit", f"w_{GID}.glb")
RENDER = argv[1] if len(argv) > 1 and argv[1] != "-" else None
OUT = os.path.join(argv[2] if len(argv) > 2 else os.path.join(ROOT, "roblox", "assets", "ink"), f"ink_{GID}.glb")
MOVE = set(CFG.get("move", []))
SKIP = tuple(CFG.get("skip", []))   # node prefixes left without ink (glass, belt links, a duo's per-hand tags); they still shade the rest
KF = {"fp": float(CFG.get("kfp", 1.0)), "tp": float(CFG.get("ktp", 1.0))}
AIMHIDE = tuple(CFG.get("aimhide", []))   # pieces the gun fades while aiming (Holds ads.hide): their fp shading goes in "sight"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gun_ink_pics as GP                            # the strips on offer and their heights (one table for both)
S_SET = GP.S_SET

def unit(v):
    v = np.asarray(v, float); return v / np.linalg.norm(v)
def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
LT = unit([0, 0.8, -0.6])          # outline light: top-front
LD = unit([-0.30, 0.85, -0.35])    # shading key light: above, from the left (the side first person sees) and front
def shadow(n, L=LT):
    return np.clip(0.5 - 0.5 * (np.asarray(n) @ L), 0, 1)
def node_of(name):                 # = GunParts.nodeOf (lower case)
    n = re.sub(r"\.\d+$", "", name).lower()
    return re.sub(r"_wz[a-z]+$", "", n.split("__")[0])
def is_sight(node):
    return "sight" in node or node in ("scope", "optic", "post", "notch")
def aim_faded(name):
    n = re.sub(r"\.\d+$", "", name).lower()
    return is_sight(node_of(name)) or any(n == p or n.startswith(p + "__") for p in AIMHIDE)
def slot_of(name):
    p = re.sub(r"\.\d+$", "", name).lower().split("__")
    return p[1] if len(p) > 1 else ""

# ---------------------------------------------------------------- this gun's sights (shared/GunOptics.luau)
def gun_optics(gid):   # (read by name, not by layout: the rows grow fields)
    src = open(os.path.join(ROOT, "roblox", "src", "shared", "GunOptics.luau"), encoding="utf-8").read()
    tm = dict(re.findall(r'\n\t(\w+) = \{ tmpl = "(\w+)"', src))
    ow = {k: (float(ax), float(wn)) for k, ax, wn in
          re.findall(r'\n\t(\w+) = \{ tmpl = "\w+", axis = ([\d.]+), lens = [-\d.]+, win = ([\d.]+)', src)}
    a = src.find("GunOptics.GUNS = {"); b = src.find("} :: { [string]: Gun }", a)
    if a < 0 or b < 0: raise SystemExit("GunOptics.GUNS not found")
    blk = src[a:b]
    heads = [(mm.start(), mm.group(1)) for mm in re.finditer(r'\n\t(\w+) = \{', blk)]
    row = None
    for i, (at, name) in enumerate(heads):
        if name == gid: row = blk[at:heads[i + 1][0] if i + 1 < len(heads) else len(blk)]
    if row is None: return None
    mo = re.search(r'\bmount = "(\w+)"', row); hi = re.search(r'\bhide = \{([^}]*)\}', row)
    si = row.find("sights = {")
    sights = {}
    for ln in re.finditer(r'\n\t\t(\w+) = \{(.*)\}', row[si:]):
        body = ln.group(2)
        se = re.search(r'seat = Vector3\.new\(([-\d.]+), ([-\d.]+), ([-\d.]+)\)', body)
        sc = re.search(r'\bs = ([\d.]+)', body)
        if not (se and sc): continue
        md = re.search(r'\bmodel = "(\w+)"', body)
        mdl = md.group(1) if md else ln.group(1)
        sights[ln.group(1)] = dict(tmpl=tm[mdl], seat=[float(se.group(k)) for k in (1, 2, 3)], s=float(sc.group(1)),
                                   axis=ow[mdl][0], win=ow[mdl][1])
    return dict(mount=mo.group(1) if mo else None, hide=[h.lower() for h in re.findall(r'"(\w+)"', hi.group(1))] if hi else [],
                sights=sights)
OPT = None if CFG.get("nooptics") else gun_optics(GID)
IRON = tuple(OPT["hide"]) if OPT else ()
def is_iron(o):
    nd, sl = node_of(o.name), slot_of(o.name)
    return any(e == nd or e == nd + "__" + sl for e in IRON)
print("OPTICS", json.dumps(OPT))

# ---------------------------------------------------------------- the gun
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GUN)
gun_objs = [o for o in bpy.data.objects if o.type == 'MESH']
def skipped(o):
    return node_of(o.name).startswith(SKIP) if SKIP else False
def group_of(o):
    if IRON and is_iron(o): return "iron"
    nd = node_of(o.name)
    return nd if nd in MOVE else "body"
SHTRI = []; OBJY = {}
for o in gun_objs:
    m = o.matrix_world; me = o.data; me.calc_loop_triangles()
    vs = [m @ v.co for v in me.vertices]
    if not vs: continue
    ys = [v.z for v in vs]; OBJY[o.name] = (min(ys), max(ys))
    g = None if skipped(o) else group_of(o)
    for t in me.loop_triangles:
        SHTRI.append((g, o.name, np.array([[-vs[i].x, vs[i].z, vs[i].y] for i in t.vertices], float)))
ALLT = np.array([t for _, _, t in SHTRI])
ALL0 = list(SHTRI)   # (every triangle with its group: the optics pass's context leaves the hidden irons out)
SHTRI = [x for x in SHTRI if x[0] is not None]
BVH = BVHTree.FromPolygons([Vector(p) for p in ALLT.reshape(-1, 3)], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(ALLT))])
Y_G = (float(ALLT[:, :, 1].min()), float(ALLT[:, :, 1].max()))
GROUPS = sorted(set(g for g, _, _ in SHTRI))
print("GROUPS", GROUPS, "tris", len(ALLT), "y", Y_G)

# ---------------------------------------------------------------- hull bases (fused smooth surface per group)
TARGET = {"body": 2600, "mount": 400}
def hull_base(g, objs=None):
    if objs is None: objs = [o for o in gun_objs if group_of(o) == g and not skipped(o)]
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.duplicate()
    dup = bpy.context.selected_objects
    bpy.context.view_layer.objects.active = dup[0]
    if len(dup) > 1: bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    ob.parent = None
    rm = ob.modifiers.new("rm", 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.004 * min(1.0, KF["fp"]); rm.adaptivity = 0.0
    bpy.ops.object.modifier_apply(modifier="rm")
    n0 = len(ob.data.polygons)
    tgt = TARGET.get(g, 500 if g == "mag" else 900 if g.startswith("opt_") else 220)
    dc = ob.modifiers.new("dc", 'DECIMATE'); dc.decimate_type = 'COLLAPSE'
    dc.ratio = min(1.0, tgt / max(1, n0 * 2)); dc.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier="dc")
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.normal_update()
    V = np.array([[-v.co.x, v.co.z, v.co.y] for v in bm.verts]).reshape(-1, 3)
    N = np.array([unit([-v.normal.x, v.normal.z, v.normal.y]) for v in bm.verts]).reshape(-1, 3)
    bm.verts.index_update()
    F = np.array([[f.verts[0].index, f.verts[1].index, f.verts[2].index] for f in bm.faces], int).reshape(-1, 3)
    bm.free(); bpy.data.objects.remove(ob, do_unlink=True)
    return V, N, F
G = {g: hull_base(g) for g in GROUPS}
allP = np.concatenate([G[g][0] for g in G])

# ---------------------------------------------------------------- views
EYE = CFG.get("eye") or [-0.232, 0.173, 0.426, 0.040, 0.0, -0.999, 0.008, 1.0, 0.0]   # the AR's, measured in Play
FOV_FP = 80.0
E_POS = np.array(EYE[0:3]); E_F = unit(EYE[3:6]); E_U = np.array(EYE[6:9]); E_R = unit(np.cross(E_F, E_U)); E_U = np.cross(E_R, E_F)
D0 = 0.5
HALF_H = D0 * math.tan(math.radians(FOV_FP / 2)); HALF_W = HALF_H * 16 / 9
def persp(P):
    q = np.asarray(P) - E_POS
    z = np.maximum(q @ E_F, 0.06)
    return np.stack([(q @ E_R) / z * D0, (q @ E_U) / z * D0], axis=1), q @ E_F
VIEWS = {"fp": (1.0, "persp"), "tp": (1.6, unit([1.0, 0.0, 0.0]))}
PITCH = {"fp": {"A": 0.0105, "D": 0.0090}, "tp": {"A": 0.028, "D": 0.016}}
DOTMAX = 0.42   # dots never touch (they would at 0.445 and leave square star-shaped gaps): solid jumps straight to dots
def screen2(P, d):
    if isinstance(d, str): return persp(P)[0]
    e1 = unit(np.cross([0, 1, 0], d)) if abs(d[1]) < 0.9 else unit(np.cross([1, 0, 0], d))
    e2 = np.cross(d, e1)
    P = np.asarray(P); return np.stack([P @ e1, P @ e2], axis=1)
def along(P, g, d):
    c = allP.mean(axis=0)
    s2 = screen2(np.stack([c, c + 0.1 * g]), d)
    gs = unit(s2[1] - s2[0]); gn = np.array([-gs[1], gs[0]])
    sa = screen2(allP, d)
    if isinstance(d, str):
        _, za = persp(allP)
        vis = (za > 0.12) & (np.abs(sa[:, 0]) < HALF_W) & (np.abs(sa[:, 1]) < HALF_H)
        if vis.sum() > 20: sa = sa[vis]
    lo, hi = (sa @ gs).min(), (sa @ gs).max()
    sp = screen2(P, d)
    a = sp @ gs - lo
    span = hi - lo
    return np.clip(a, 0.0005 * span, 0.9995 * span), sp @ gn, span, a / span

# ---------------------------------------------------------------- A: the outline hull
# (an optic's window, gun frame: its axis runs along z at (cx, cy) and its outline is the panes' (lens + glass) outline
# seen along the axis. The bore's or hood's inner wall, and any face the decimation laid across the opening, sit inside
# that outline (grown by a hair): their outline and dots would show through the window, so they're left out. Outer
# walls sit outside it, or face away from the axis, and stay)
WIN = {}   # group -> (cx, cy, convex outline [(x, y)...] counter-clockwise, margin)
def hull2d(pts):
    pts = sorted(set(pts))
    if len(pts) < 3: return pts
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for q in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], q) <= 0: lo.pop()
        lo.append(q)
    for q in reversed(pts):
        while len(hi) >= 2 and cr(hi[-2], hi[-1], q) <= 0: hi.pop()
        hi.append(q)
    return lo[:-1] + hi[:-1]
def in_win(q, n, g):
    cx, cy, poly, mg = WIN[g]
    x, y = q[0] - cx, q[1] - cy
    rr = math.hypot(x, y)
    if rr < 1e-6: return True
    nr = (n[0] * x + n[1] * y) / rr   # (+1: faces straight out from the axis)
    reach = max(math.hypot(a, b) for a, b in poly)
    if rr < 1.6 * reach and nr < -0.5: return True   # (a bore's flared mouth, wider than its panes; a concave foot joint)
    for i in range(len(poly)):
        (ax, ay), (bx, by) = poly[i], poly[(i + 1) % len(poly)]
        ex, ey = bx - ax, by - ay; ln = math.hypot(ex, ey)
        if ln < 1e-9: continue
        if (ex * (y - ay) - ey * (x - ax)) / ln < -mg: return False   # (outside this edge by more than the margin)
    return nr < 0.5
PROF_A = dict(solid=0.40, gone=0.82, curve=1.2, tmax=1.0)
def width_A(U, n):
    return (0.0045 + 0.0080 * shadow(n)) * (1 - smooth(0.30, 0.48, U)) + 0.0085 * smooth(0.30, 0.48, U)
objects = []      # (name, verts, faces, uv or None)
PIECES = {}       # name -> picture key
counts = {}
def build_hull(view, gname):
    mult, d = VIEWS[view]
    kf = KF[view]
    P, N, F = G[gname]
    if len(F) == 0: print("EMPTY HULL", view, gname); return 0
    a, b, span, U = along(P, LT, d)
    U = np.clip(U, 0, 1)
    Q = P + N * (width_A(U, N) * mult * kf)[:, None]
    keep = [f for f in F if not (U[f[0]] > 0.90 and U[f[1]] > 0.90 and U[f[2]] > 0.90)]
    if gname in WIN:   # (a face is the window's if its middle is, or all its corners are: a long one across the mouth too)
        keep = [f for f in keep if not (in_win(P[f].mean(axis=0), unit(N[f].sum(axis=0) + 1e-9), gname)
                                        or all(in_win(P[i], N[i], gname) for i in f))]
    if not keep: return 0
    faces = [(f[0], f[2], f[1]) for f in keep]  # inverted: inward-facing
    tpm = 1024 / span
    s_raw = PITCH[view]["A"] * kf * tpm / math.sqrt(2)
    s = min(S_SET, key=lambda x: abs(math.log(x / max(s_raw, 1e-6))))
    H = 2 * s * GP.periods(s)
    print("STRIP", view, gname, "s_raw %.1f -> A%d" % (s_raw, s))
    uv = np.stack([a / span, b * tpm / H], axis=1)
    name = f"A~{view}~{gname}~line"
    objects.append((name, Q, faces, uv)); PIECES[name] = f"A{s}"
    counts[name] = len(faces)
    return len(faces)

# ---------------------------------------------------------------- D: the shading
NLEV = 10
T_MIN, T_MAX = 0.03, 0.40
LEVELS = [float(x) for x in np.linspace(math.sqrt(T_MIN), math.sqrt(T_MAX), NLEV) ** 2]   # even steps in dot RADIUS
TILE, TS, GUT, COLS, ROWS = 192, 12, 24, 4, 3
REG = TILE + 2 * GUT
ATW, ATH = COLS * REG, ROWS * REG     # 960 x 720
def reg_xy(li):
    r, c = divmod(li, COLS)
    if r % 2 == 1: c = COLS - 1 - c
    return c * REG + GUT, r * REG + GUT
NDIR = 24
DIRS = []
for i in range(NDIR):
    ph = i * 2.39996; ct = math.sqrt(1 - (i + 0.5) / NDIR)
    st = math.sqrt(1 - ct * ct); DIRS.append((st * math.cos(ph), st * math.sin(ph), ct))
DIRS = np.array(DIRS)
R_AO = 0.04 * KF["fp"]
RAW_FULL = 0.85
K_SH, K_H, K_HS, K_AO = 0.20, 0.55, 0.20, 0.12
H_POW = 1.5
AO_LO, AO_HI = 0.35, 0.85
def frame(n):
    t = np.cross(n, [0, 1, 0]) if abs(n[1]) < 0.9 else np.cross(n, [1, 0, 0])
    t = unit(t); return t, np.cross(n, t)
def occl(P, n):
    t, bb = frame(n); o = Vector(P + n * 0.0015 * KF["fp"]); w8 = 0.0; near = 0
    for dd in DIRS:
        w = dd[0] * t + dd[1] * bb + dd[2] * n
        loc, _, _, dist = BVH.ray_cast(o, Vector(w), R_AO)
        if loc is not None:
            w8 += 1 - dist / R_AO
            if dist < 0.875 * R_AO: near += 1
    return w8 / NDIR, near / NDIR
def raw_at(P, n, obj, ao):
    sh = float(smooth(0.30, -0.55, float(n @ LD)))
    y0, y1 = OBJY[obj]
    hl = float(np.clip((P[1] - y0) / max(1e-4, y1 - y0), 0, 1))
    hg = float(np.clip((P[1] - Y_G[0]) / max(1e-4, Y_G[1] - Y_G[0]), 0, 1))
    hy = 0.6 * hl + 0.4 * hg
    return K_SH * sh + K_H * (1 - hy) ** H_POW * (K_HS + (1 - K_HS) * sh) + K_AO * float(smooth(AO_LO, AO_HI, ao)) * (0.25 + 0.75 * sh)
def level_of(raw):
    return NLEV * float(np.clip(raw / RAW_FULL, 0, 1))
SUB = []   # (group, sight?, normal, [3 x (x, y, z, L)])
def prep_shade():
    cache = {}; nb = 0
    def Lp(P, n, obj):
        key = (tuple(np.round(P, 5)), tuple(np.round(n, 3)), obj)
        L = cache.get(key)
        if L is None:
            ao, _ = occl(P, n); L = level_of(raw_at(P, n, obj, ao)); cache[key] = L
        return L
    for g, obj, tri in SHTRI:
        cr = np.cross(tri[1] - tri[0], tri[2] - tri[0]); ln = np.linalg.norm(cr)
        if ln < 1e-10: continue
        n = cr / ln
        _, near = occl(tri.mean(axis=0) + n * 0.0005, n)
        if near > 0.9: nb += 1; continue                    # buried inside another piece
        L = [Lp(q, n, obj) for q in tri]
        if max(L) < 0.5 and Lp(tri.mean(axis=0), n, obj) < 0.5: continue   # all lit: no dots
        SUB.append((g, g == "body" and aim_faded(obj), n, [[*tri[k], L[k]] for k in range(3)]))
    print("SHADE samples", len(cache), "pieces", len(SUB), "buried", nb)
def clip(poly, f):
    out = []; m = len(poly)
    for i in range(m):
        a, b = poly[i], poly[(i + 1) % m]
        fa, fb = f(a), f(b)
        if fa >= 0: out.append(a)
        if (fa >= 0) != (fb >= 0):
            t = fa / (fa - fb); out.append(a + (b - a) * t)
    return out
def build_shade(view):
    kf = KF[view]
    tpm = TS * math.sqrt(2) / (PITCH[view]["D"] * kf)   # atlas pixels per metre
    cpm = tpm / TILE                                     # tiles per metre
    off = (0.0009 if view == "fp" else 0.0022) * kf
    SL = 0.6 * GUT / TILE      # a bit may reach this far past its tile's edge: the gutter repeats the tile there
    SMALL = 0.012 * kf         # bits smaller than this take their mean band instead of being cut along contours
    acc = {}
    def emit(V, UV, pb, band, ix, iy, n):
        x0, y0 = reg_xy(band - 1)
        for j in range(1, len(pb) - 1):
            tr = (pb[0], pb[j], pb[j + 1])
            if np.linalg.norm(np.cross(tr[1][:3] - tr[0][:3], tr[2][:3] - tr[0][:3])) < 2e-9: continue
            for q in tr:
                V.append(q[:3] + n * off)
                UV.append(((x0 + (q[3] - ix) * TILE) / ATW, 1 - (y0 + (q[4] - iy) * TILE) / ATH))
    for g, sight, n, tri in SUB:
        gg = "sight" if (view == "fp" and sight) else g
        k = int(np.argmax(np.abs(n))); a1, a2 = {0: (2, 1), 1: (0, 2), 2: (0, 1)}[k]
        poly = [np.array([v[0], v[1], v[2], v[a1] * cpm, v[a2] * cpm, v[3]]) for v in tri]
        V, UV = acc.setdefault(gg, ([], []))
        cxs = [p[3] for p in poly]; cys = [p[4] for p in poly]
        ix0, iy0 = math.floor(sum(cxs) / 3), math.floor(sum(cys) / 3)
        if min(cxs) >= ix0 - SL and max(cxs) <= ix0 + 1 + SL and min(cys) >= iy0 - SL and max(cys) <= iy0 + 1 + SL:
            cells = [(ix0, iy0, poly)]
        else:
            cells = []
            for ix in range(math.floor(min(cxs)), math.floor(max(cxs)) + 1):
                px = clip(clip(poly, lambda v: v[3] - ix), lambda v: ix + 1 - v[3])
                if len(px) < 3: continue
                for iy in range(math.floor(min(cys)), math.floor(max(cys)) + 1):
                    pc = clip(clip(px, lambda v: v[4] - iy), lambda v: iy + 1 - v[4])
                    if len(pc) >= 3: cells.append((ix, iy, pc))
        for ix, iy, pc in cells:
            Ls = [p[5] for p in pc]
            lo, hi = math.floor(min(Ls) + 0.5), math.floor(max(Ls) + 0.5)
            emax = max(np.linalg.norm(pc[(i + 1) % len(pc)][:3] - pc[i][:3]) for i in range(len(pc)))
            if lo == hi or emax < SMALL:
                band = min(NLEV, math.floor(sum(Ls) / len(Ls) + 0.5))
                if band >= 1: emit(V, UV, pc, band, ix, iy, n)
                continue
            for band in range(max(1, lo), min(NLEV, hi) + 1):
                pb = clip(pc, lambda v: v[5] - (band - 0.5))
                if band < NLEV: pb = clip(pb, lambda v: (band + 0.5) - v[5])
                if len(pb) >= 3: emit(V, UV, pb, band, ix, iy, n)
    for gg, (V, UV) in acc.items():
        if not V: continue
        idx = {}; VV = []; UU = []; F = []
        for i in range(0, len(V), 3):
            f = []
            for j in range(3):
                key = (tuple(np.round(V[i + j], 6)), round(UV[i + j][0], 6), round(UV[i + j][1], 6))
                if key not in idx: idx[key] = len(VV); VV.append(V[i + j]); UU.append(UV[i + j])
                f.append(idx[key])
            F.append(tuple(f))
        name = f"D~{view}~{gg}~sh"
        objects.append((name, np.array(VV), F, np.array(UU))); PIECES[name] = "DA"
        counts[name] = len(F)

for view in VIEWS:
    for g in GROUPS: build_hull(view, g)
prep_shade()
for view in VIEWS: build_shade(view)

# ---------------------------------------------------------------- the optics pass (GunOptics: mount + each sight)
# in the gun's frame, after the gun's own pieces: the strip and its U run (along: allP, the gun's own hulls) stay the
# gun's; the context (occlusion) is the gun without its hidden irons + the mount + that optic
MOUNT_OBJS = []; EXTRA = {}; SIGHTS = {}
def lensy(o): return slot_of(o.name) in ("lens", "glass")
def import_kit(tmpl, seat, s):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, "roblox", "assets", "weapons-kit", tmpl + ".glb"))
    new = [o for o in bpy.data.objects if o not in before]
    T = Matrix.Translation(Vector((-seat[0], seat[2], seat[1]))) @ Matrix.Scale(s, 4)
    for o in new:
        if o.parent is None: o.matrix_world = T @ o.matrix_world
    bpy.context.view_layer.update()
    return [o for o in new if o.type == 'MESH']
def tris_of(objs, grp):
    out = []
    for o in objs:
        m = o.matrix_world; me = o.data; me.calc_loop_triangles()
        vs = [m @ v.co for v in me.vertices]
        if not vs: continue
        ys = [v.z for v in vs]; OBJY[o.name] = (min(ys), max(ys))
        g = None if lensy(o) else grp
        for t in me.loop_triangles:
            out.append((g, o.name, np.array([[-vs[i].x, vs[i].z, vs[i].y] for i in t.vertices], float)))
    return out
if OPT and OPT["sights"]:
    MOUNT_OBJS = import_kit(OPT["mount"], [0.0, 0.0, 0.0], 1.0) if OPT["mount"] else []
    MOUNT_T = tris_of(MOUNT_OBJS, "mount")
    first = True
    for sid, row in OPT["sights"].items():
        objs = import_kit(row["tmpl"], row["seat"], row["s"])
        EXTRA[sid] = objs
        gname = "opt_" + sid
        OT = tris_of(objs, gname)
        ctx = [t for g, _, t in ALL0 if g != "iron"] + [t for _, _, t in MOUNT_T] + [t for g, _, t in OT if g is not None]
        CT = np.array(ctx)
        BVH = BVHTree.FromPolygons([Vector(p) for p in CT.reshape(-1, 3)], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(CT))])
        cx, cy = row["seat"][0], row["seat"][1] + row["axis"] * row["s"]
        poly = hull2d([(round(float(q[0] - cx), 5), round(float(q[1] - cy), 5)) for g, _, t in OT if g is None for q in t])
        if len(poly) < 3:   # (no panes: GunOptics' window size)
            h = row["win"] / 2 * row["s"]; poly = [(-h, -h), (h, -h), (h, h), (-h, h)]
        WIN[gname] = (cx, cy, poly, 0.0012 * row["s"])
        G[gname] = hull_base(gname, [o for o in objs if not lensy(o)])
        def fnorm(t):
            c = np.cross(t[1] - t[0], t[2] - t[0]); ln = np.linalg.norm(c)
            return c / ln if ln > 1e-12 else np.array([0.0, 1.0, 0.0])
        todo = [x for x in OT if x[0] is not None and not in_win(x[2].mean(axis=0), fnorm(x[2]), gname)]
        print("WINDOW", gname, (round(cx, 4), round(cy, 4), len(poly)), "shading tris inside left out", sum(1 for x in OT if x[0] is not None) - len(todo))
        if first and MOUNT_OBJS:
            G["mount"] = hull_base("mount", MOUNT_OBJS)
            todo = [x for x in MOUNT_T if x[0] is not None] + todo
        for view in VIEWS:
            build_hull(view, gname)
            if first and MOUNT_OBJS: build_hull(view, "mount")
        SHTRI = todo; SUB.clear(); prep_shade()
        for view in VIEWS: build_shade(view)
        SIGHTS[sid] = row
        GROUPS = GROUPS + ([gname] + (["mount"] if first and MOUNT_OBJS else []))
        first = False
tot = {}
for k, v in counts.items():
    key = k.split("~")[0] + "_" + k.split("~")[1]
    tot[key] = tot.get(key, 0) + v
print("TRIS", json.dumps(tot), "PIECES", len(objects))

# ---------------------------------------------------------------- blender objects
def to_blender(P): return [(-p[0], p[2], p[1]) for p in P]
coll = bpy.data.collections.new("ink"); bpy.context.scene.collection.children.link(coll)
made = []
for name, V, F, UV in objects:
    me = bpy.data.meshes.new(name)
    used = sorted(set(i for f in F for i in f))
    remap = {o: i for i, o in enumerate(used)}
    me.from_pydata(to_blender([V[i] for i in used]), [], [tuple(remap[i] for i in f) for f in F])
    me.update()
    lay = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = used[me.loops[li].vertex_index]
            lay.data[li].uv = (float(UV[vi][0]), float(UV[vi][1]))
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob); made.append(ob)
mk = bpy.data.meshes.new("inkorigin"); s = 0.002
mk.from_pydata([(-s, -s, -s), (s, -s, -s), (s, s, -s), (-s, s, -s), (-s, -s, s), (s, -s, s), (s, s, s), (-s, s, s)], [],
               [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
mko = bpy.data.objects.new("inkorigin", mk); coll.objects.link(mko)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
info = {"id": CFG.get("id"), "groups": GROUPS, "pieces": PIECES, "tris": tot, "levels": LEVELS,
        "atlas": dict(tile=TILE, s=TS, gut=GUT, cols=COLS, rows=ROWS, w=ATW, h=ATH)}
if OPT:   # (the irons' list, and each sight's seat and scale as baked: GunInk moves opt_<sight> onto OpticRoot by them)
    info["iron"] = list(IRON); info["mount"] = OPT["mount"] if MOUNT_OBJS else None
    info["sights"] = {sid: dict(seat=r["seat"], s=r["s"], tmpl=r["tmpl"]) for sid, r in SIGHTS.items()}
with open(OUT.replace(".glb", "_info.json"), "w") as fh: json.dump(info, fh, indent=1)

# ---------------------------------------------------------------- previews (pictures from gun_ink_pics.py's maths)
if RENDER:
    os.makedirs(RENDER, exist_ok=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 16; sc.cycles.use_denoising = False
    sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.62, 0.62, 0.6, 1)
    IMG = {}
    def pic(key):
        if key in IMG: return IMG[key]
        al = GP.atlas() if key == "DA" else GP.strip(int(key[1:]))
        H, W = al.shape
        img = bpy.data.images.new("pic_" + key, W, H, alpha=True)
        px = np.zeros((H, W, 4), np.float32); px[..., 3] = al[::-1]
        img.pixels.foreach_set(px.ravel()); img.pack(); IMG[key] = img
        return img
    def inkmat(name, img):
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (0, 0, 0, 1)
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        mix = nt.nodes.new("ShaderNodeMixShader")
        uvn = nt.nodes.new("ShaderNodeUVMap"); uvn.uv_map = "UVMap"
        it = nt.nodes.new("ShaderNodeTexImage"); it.image = img; it.interpolation = 'Linear'; it.extension = 'REPEAT'
        nt.links.new(uvn.outputs[0], it.inputs[0])
        inv = nt.nodes.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
        nt.links.new(it.outputs["Alpha"], inv.inputs[1])
        mx = nt.nodes.new("ShaderNodeMath"); mx.operation = 'MAXIMUM'
        nt.links.new(geo.outputs["Backfacing"], mx.inputs[0]); nt.links.new(inv.outputs[0], mx.inputs[1])
        nt.links.new(mx.outputs[0], mix.inputs[0])
        nt.links.new(em.outputs[0], mix.inputs[1]); nt.links.new(tr.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs[0])
        return m
    for ob in made:
        ob.data.materials.append(inkmat("m_" + ob.name, pic(PIECES[ob.name])))
        ob.visible_shadow = False; ob.visible_diffuse = False; ob.visible_glossy = False; ob.visible_transmission = False
    KIT = MOUNT_OBJS + [o for objs in EXTRA.values() for o in objs]
    for o in gun_objs + KIT:
        if not o.data.materials or o.data.materials[0] is None:
            m = bpy.data.materials.new("g_" + o.name); m.use_nodes = True; o.data.materials.append(m)
    sun = bpy.data.lights.new("sun", 'SUN'); sun.energy = 3.0
    so = bpy.data.objects.new("sun", sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(50), 0, math.radians(30))
    cam = bpy.data.cameras.new("cam"); co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co
    lo = ALLT.reshape(-1, 3).min(axis=0); hi = ALLT.reshape(-1, 3).max(axis=0); c = (lo + hi) / 2; L = float(np.linalg.norm(hi - lo))
    def shoot(fname, eye_r, look_r, fov_deg, res):
        eye = Vector(to_blender([eye_r])[0]); look = Vector(to_blender([look_r])[0])
        co.location = eye
        co.rotation_euler = (look - eye).to_track_quat('-Z', 'Y').to_euler()
        cam.sensor_fit = 'VERTICAL'; cam.angle = math.radians(fov_deg)
        sc.render.resolution_x, sc.render.resolution_y = res
        sc.render.filepath = os.path.join(RENDER, fname)
        bpy.ops.render.render(write_still=True)
    mko.hide_render = True
    # (cfg None: the irons, no optic; cfg = a sight: its optic and the mount on, the irons and their ink hidden. the
    # panes are hidden in every picture: Cycles draws them opaque)
    def set_cfg(cfg):
        for o in gun_objs: o.hide_render = bool(cfg is not None and IRON and is_iron(o))
        for o in MOUNT_OBJS: o.hide_render = cfg is None
        for sid, objs in EXTRA.items():
            for o in objs: o.hide_render = sid != cfg or lensy(o)
    def ink_ok(ob, cfg):
        g = ob.name.split("~")[2]
        if g == "iron": return cfg is None
        if g == "mount": return cfg is not None
        if g.startswith("opt_"): return g == "opt_" + str(cfg)
        return True
    def shown(view, parts, cfg):
        for ob in made: ob.hide_render = not (any(ob.name.startswith(p + "~" + view + "~") for p in parts) and ink_ok(ob, cfg))
    set_cfg(None)
    for tag, parts in (("plain", ()), ("A", ("A",)), ("D", ("D",)), ("E", ("A", "D"))):
        shown("fp", parts, None)
        shoot(f"{tag}_fp.png", EYE[0:3], list(E_POS + E_F), FOV_FP, (1161, 573))
        shown("tp", parts, None)
        shoot(f"{tag}_side.png", list(c + np.array([2.2 * L, 0, 0])), list(c), 30, (1000, 560))
        shoot(f"{tag}_q34.png", list(c + np.array([-0.75 * L, 0.35 * L, -0.6 * L])), list(c), 40, (1000, 640))
    for sid in EXTRA:
        set_cfg(sid)
        for tag, parts in (("plain", ()), ("E", ("A", "D"))):
            shown("fp", parts, sid)
            shoot(f"{tag}_{sid}_fp.png", EYE[0:3], list(E_POS + E_F), FOV_FP, (1161, 573))
            shown("tp", parts, sid)
            shoot(f"{tag}_{sid}_side.png", list(c + np.array([2.2 * L, 0, 0])), list(c), 30, (1000, 560))
            shoot(f"{tag}_{sid}_q34.png", list(c + np.array([-0.75 * L, 0.35 * L, -0.6 * L])), list(c), 40, (1000, 640))
        oc = np.array(SIGHTS[sid]["seat"]) + np.array([0, SIGHTS[sid]["axis"] * SIGHTS[sid]["s"], 0])
        for tag, parts in (("plain", ()), ("A", ("A",)), ("D", ("D",)), ("E", ("A", "D"))):   # (close: the window stays clear)
            shown("tp", parts, sid)
            shoot(f"{tag}_{sid}_zoom.png", list(oc + np.array([-0.10, 0.06, -0.16])), list(oc), 30, (800, 600))
            shown("fp", parts, sid)
            shoot(f"{tag}_{sid}_back.png", list(oc + np.array([0.0, 0.02, 0.30])), list(oc), 22, (800, 600))

# ---------------------------------------------------------------- export (ink pieces + marker only)
for o in gun_objs + MOUNT_OBJS + [o for objs in EXTRA.values() for o in objs]: bpy.data.objects.remove(o, do_unlink=True)
for o in list(bpy.data.objects):
    if o.type != 'MESH': bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=False, export_apply=True,
                          export_normals=True, export_materials='NONE', export_texcoords=True)
print("wrote", OUT, len(made), "pieces")
