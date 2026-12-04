# Rank emblems, flat 3D (3 Dec 2026; the owner via main: "can the ranked icons be flat 3d? like the rivals ones?").
# Our own designs, built as chunky low-poly models and rendered with a stylised look: flat colour bands from one fixed
# light (camera space, so every tier is lit the same), a hot specular spot on curved metal, a rim band, soft bevels, a
# 3/4 tilt. The dark outline and the part lines are drawn afterwards from an ID pass (rank_emblems_post.py), so their
# width is the same on every emblem. No text or numbers in any of it: divisions stay live pips in RankedStyle.
#
#   blender.exe -b --factory-startup -P tools/roblox/rank_emblems.py -- <outdir> [tier ...]
# writes <outdir>/<tier>_shade.png and <tier>_id.png at 1024 px; then py -3.12 tools/roblox/rank_emblems_post.py
#
# v2 (round-1 critics: AI-look 5/5, 32 px 6/5): each tier has its own shield cut and its own silhouette, metals are
# domed so the bands follow the form, the footprint grows up the ladder, one camera for the whole joke ladder.
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix, Euler

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else os.path.abspath("rank_emblems_out")
ONLY = set(argv[1:])
os.makedirs(OUT, exist_ok=True)
RES = 1024

# ------------------------------------------------------------------ palettes
def rgb(r, g, b): return (r / 255, g / 255, b / 255)
def lerp(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
def lin(c):  # sRGB -> linear, so an emission colour shows as its sRGB value under the Standard view
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)

WHITE = (1, 1, 1)
BLACK = (0, 0, 0)
# the tier metals (Shared.Ranks.TIERS: color, deep)
TIER = {
    "iron": (rgb(138, 144, 152), rgb(70, 74, 82)),
    "bronze": (rgb(196, 136, 92), rgb(98, 62, 40)),
    "silver": (rgb(206, 212, 220), rgb(104, 110, 122)),
    "gold": (rgb(236, 190, 78), rgb(128, 92, 26)),
    "platinum": (rgb(126, 210, 200), rgb(38, 102, 98)),
    "diamond": (rgb(128, 178, 246), rgb(40, 74, 136)),
    "master": (rgb(184, 140, 238), rgb(78, 48, 128)),
    "apex": (rgb(246, 236, 214), rgb(150, 112, 50)),
}

def pal(mid, deep, lift=0.38, hot=0.82, rim=None, shade=0.3):
    """three bands and a hot spot: shadow, mid, light; the specular is near white"""
    return {"sh": lerp(deep, mid, shade), "mid": mid, "li": lerp(mid, WHITE, lift), "hot": lerp(mid, WHITE, hot),
            "rim": rim or lerp(mid, WHITE, 0.7)}

def metal(tier, **k): return pal(*TIER[tier], **k)

# ------------------------------------------------------------------ the toon material (emission only)
# (Cycles' camera space, measured on a sphere: X right, Y up, Z AWAY from the viewer, so a face toward the camera is
# Z = -1)
LIGHT = Vector((-0.42, 0.62, -0.66)).normalized()  # from the upper left, in front
HALF = (LIGHT + Vector((0, 0, -1))).normalized()   # the specular's half vector
RIMD = Vector((0.86, -0.38, 0.12)).normalized()    # the rim catches edges facing right and down
MATS = {}
ID_MATS = []

# (round 12, the Rivals-craft critic: "a narrow plastic value range", "lit from the front and soft", no gem gloss) real
# materials under a key light from the top left, a fill from the right, a rim from behind and softbox strips that streak
# across polished metal. what a part is made of comes from its name: metal by default
METAL = ("crown", "rivet", "slug", "rim")
# (round 12 critic: "back pieces the same value as the shield": wings, crowns, blades, laurels, side crystals, struts sit
# 30-40% darker and duller than the front plate, so the plate pops)
BACK = ("gold_blade", "gold_crown", "silver_wing", "platinum_leaf", "platinum_stem", "diamond_crystal2", "master_bat",
        "master_strut", "apex_wing")
GLOW_OF = {}   # an emissive part's strength, by material name (the crosshair's core climbs with the tier)
L_GEM = Vector((-0.45, 0.6, 0.66)).normalized()
def desat(c, k):
    g = 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
    return tuple(g + (x - g) * (1 - k) for x in c)
GEM = ("stone", "crystal", "gem", "glass_front", "glass_back", "napkin_drop", "master_face", "apex_face", "diamond_face", "core_")
MATTE = ("napkin", "cardboard", "paperbag", "medal_face", "wet", "stain")
PLASTIC = ("duck", "ducttape", "bill", "eye", "pupil", "fire", "flame", "horn", "crack", "web", "tape")
def toon(name, p, bands=None, hot=None, rim=None, glow=0.0):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    N.clear()
    out = N.new("ShaderNodeOutputMaterial")
    b = N.new("ShaderNodeBsdfPrincipled")
    def setin(k, v):
        if k in b.inputs: b.inputs[k].default_value = v
    low = name.lower()
    kind = "metal"
    if any(k in low for k in METAL): kind = "metal"
    elif any(k in low for k in GEM): kind = "gem"
    elif any(k in low for k in PLASTIC): kind = "plastic"
    elif any(k in low for k in MATTE): kind = "matte"
    if low.startswith("mark_core") or low.startswith("focal_"): kind = "emit"
    if low.startswith("medal_face"): kind = "matte"
    base = p["mid"]
    back = any(low.startswith(k) for k in BACK)
    if kind == "metal":
        col, rough = lerp(base, p["li"], 0.12), 0.2
        if low.startswith("iron") or low == "mark_iron": col, rough = tuple(x * 0.82 for x in col), 0.45   # worn, not chrome
        elif low.startswith("bronze") or low == "mark_bronze": rough = 0.32                              # no env stripes
        elif low.startswith("gold") or low == "mark_gold": col = lerp(col, rgb(255, 236, 170), 0.3)       # less orange
        elif low.startswith("platinum_face") or low.startswith("platinum_rim"): col, rough = lerp(col, WHITE, 0.3), 0.15
        elif low.startswith("sheetmetal"): rough = 0.32
        elif low.startswith("medal_"): rough = MEDAL_ROUGH.get(low, 0.3)
        # (0.64 crushed the laurel to black ovals: polished metal against a dark world darkens fast, so 0.8 and satin)
        if back: col, rough = tuple(x * 0.62 for x in desat(col, 0.18)), 0.3
        setin("Base Color", (*lin(col), 1)); setin("Metallic", 1.0); setin("Roughness", rough)
    elif kind == "gem" and low.startswith("glass_"):
        # (a real pane: the dark medallion shows through, tinted, the edges and the sheen bright)
        setin("Base Color", (*lin(lerp(base, WHITE, 0.2)), 1)); setin("Metallic", 0.0); setin("Roughness", 0.02)
        setin("Transmission Weight", 1.0); setin("IOR", 1.5); setin("Coat Weight", 1.0); setin("Coat Roughness", 0.02)
    elif kind == "gem":
        k = 0.7 if back else 1.0
        geo = N.new("ShaderNodeNewGeometry"); dt = N.new("ShaderNodeVectorMath"); dt.operation = "DOT_PRODUCT"
        dt.inputs[1].default_value = L_GEM
        rp = N.new("ShaderNodeValToRGB"); rp.color_ramp.interpolation = "CONSTANT"
        E = rp.color_ramp.elements
        E[0].position = 0.0; E[0].color = (*lin(tuple(x * k for x in lerp(p["sh"], BLACK, 0.25))), 1)
        E[1].position = 0.34; E[1].color = (*lin(tuple(x * k for x in base)), 1)
        e3 = E.new(0.7); e3.color = (*lin(tuple(x * k for x in p["li"])), 1)
        e4 = E.new(0.88); e4.color = (*lin(tuple(min(1, x * k) for x in lerp(base, WHITE, 0.78))), 1)
        L.new(geo.outputs["Normal"], dt.inputs[0]); L.new(dt.outputs["Value"], rp.inputs["Fac"])
        em = N.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.25 + 0.45 * GLOW_OF.get(name, 0.0)
        L.new(rp.outputs["Color"], em.inputs["Color"])
        setin("Base Color", (0, 0, 0, 1)); setin("Metallic", 0.0); setin("Roughness", 0.04)
        add = N.new("ShaderNodeAddShader")
        L.new(em.outputs[0], add.inputs[0]); L.new(b.outputs[0], add.inputs[1]); L.new(add.outputs[0], out.inputs["Surface"])
        MATS[name] = m
        return m
    elif kind == "plastic":
        setin("Base Color", (*lin(base), 1)); setin("Metallic", 0.0); setin("Roughness", 0.3); setin("Coat Weight", 0.4)
        if "fire" in low or "flame" in low:
            setin("Emission Color", (*lin(p["li"]), 1)); setin("Emission Strength", 0.7)
    elif kind == "matte":
        setin("Base Color", (*lin(base), 1)); setin("Metallic", 0.0); setin("Roughness", 0.62)
    else:
        setin("Base Color", (*lin(base), 1)); setin("Roughness", 0.3)
        setin("Emission Color", (*lin(p["li"]), 1)); setin("Emission Strength", GLOW_OF.get(name, 1.1))
    if glow > 0:
        setin("Emission Color", (*lin(p["li"]), 1)); setin("Emission Strength", glow)
    L.new(b.outputs[0], out.inputs["Surface"])
    MATS[name] = m
    return m

def id_mat(i):
    while len(ID_MATS) <= i:
        k = len(ID_MATS)
        m = bpy.data.materials.new("ID%d" % k)
        m.use_nodes = True
        N = m.node_tree.nodes; N.clear()
        o = N.new("ShaderNodeOutputMaterial"); em = N.new("ShaderNodeEmission")
        r = ((k * 67) % 251) / 255; g = ((k * 131 + 40) % 241) / 255; b = ((k * 199 + 90) % 239) / 255
        em.inputs["Color"].default_value = (r, g, b, 1)
        m.node_tree.links.new(em.outputs[0], o.inputs["Surface"])
        ID_MATS.append(m)
    return ID_MATS[i]

# ------------------------------------------------------------------ geometry
ROOT = None
PARTS = []
IDOF = {}  # a part name -> the part whose ID it borrows (no part line round thin details)

def link(obj, mat, bevel=0.035, segs=2, angle=40, smooth=False):
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    if smooth:
        for p in obj.data.polygons: p.use_smooth = True
    if bevel > 0:
        b = obj.modifiers.new("Bevel", "BEVEL")
        b.width = bevel; b.segments = segs; b.limit_method = "ANGLE"; b.angle_limit = math.radians(angle)
        b.use_clamp_overlap = True
    obj.parent = ROOT
    PARTS.append(obj)
    return obj

def mesh_obj(name, bm):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    return bpy.data.objects.new(name, me)

def xf(pts, at=(0, 0), rot=0.0, sx=1.0):
    c, s = math.cos(rot), math.sin(rot)
    return [(at[0] + x * sx * c - y * s, at[1] + x * sx * s + y * c) for x, y in pts]

NUDGE = 0
def prism(name, pts, depth, mat, z=0.0, bevel=0.035, segs=2, at=(0, 0), rot=0.0, angle=40, idof=None):
    """an outline (XY) pushed out along Z: the front face at z + depth/2 faces the camera"""
    global NUDGE
    NUDGE = (NUDGE + 1) % 6
    z += 0.003 * NUDGE   # (round 13: coplanar parts block each other's reflections: a hair apart, never level)
    bm = bmesh.new()
    P = xf(pts, at, rot)
    fr = [bm.verts.new((x, y, z + depth / 2)) for x, y in P]
    bk = [bm.verts.new((x, y, z - depth / 2)) for x, y in P]
    bm.faces.new(fr)
    bm.faces.new(list(reversed(bk)))
    n = len(P)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bk[i], bk[j], fr[j], fr[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if idof: IDOF[name] = idof
    return link(mesh_obj(name, bm), mat, bevel, segs, angle)

def dome(name, pts, depth, bulge, mat, z=0.0, rings=7, centre=None, bevel=0.03):
    """an outline pushed out along Z with its front face domed: rings drawn in toward the centre, rising; smooth front,
    so the colour bands sweep across it with the form (round 1: flat faces read as one flat colour)"""
    bm = bmesh.new()
    n = len(pts)
    cx = centre[0] if centre else sum(p[0] for p in pts) / n
    cy = centre[1] if centre else sum(p[1] for p in pts) / n
    bk = [bm.verts.new((x, y, z - depth / 2)) for x, y in pts]
    loops = []
    for k in range(rings):
        f = 1 - k / rings
        h = z + depth / 2 + bulge * (1 - f * f)
        loops.append([bm.verts.new((cx + (x - cx) * f, cy + (y - cy) * f, h)) for x, y in pts])
    bm.faces.new(list(reversed(bk)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bk[i], bk[j], loops[0][j], loops[0][i]))
    front = []
    for a, b in zip(loops, loops[1:]):
        for i in range(n):
            j = (i + 1) % n
            front.append(bm.faces.new((a[i], a[j], b[j], b[i])))
    front.append(bm.faces.new(loops[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in front: f.smooth = True
    bm.edges.ensure_lookup_table()
    edge0 = set()
    for i in range(n):
        e = bm.edges.get((loops[0][i], loops[0][(i + 1) % n]))
        if e: e.smooth = False
    return link(mesh_obj(name, bm), mat, bevel, 2, 50)

def smooth_by_angle(obj, deg=32):
    bm = bmesh.new(); bm.from_mesh(obj.data)
    for f in bm.faces: f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(deg): e.smooth = False
    bm.to_mesh(obj.data); bm.free()
    return obj

def ring(name, outer, inner, depth, mat, z=0.0, bevel=0.03, segs=2):
    """a frame between two outlines with the same point count"""
    bm = bmesh.new()
    of = [bm.verts.new((x, y, z + depth / 2)) for x, y in outer]
    ob = [bm.verts.new((x, y, z - depth / 2)) for x, y in outer]
    inf = [bm.verts.new((x, y, z + depth / 2)) for x, y in inner]
    ib = [bm.verts.new((x, y, z - depth / 2)) for x, y in inner]
    n = len(outer)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((inf[i], inf[j], of[j], of[i]))
        bm.faces.new((ob[i], ob[j], ib[j], ib[i]))
        bm.faces.new((ob[i], of[i], of[j], ob[j]))
        bm.faces.new((ib[j], inf[j], inf[i], ib[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = link(mesh_obj(name, bm), mat, bevel, segs)
    if len(outer) >= 32: smooth_by_angle(o)
    return o

def ridge_ring(name, outer, inner, depth, rise, mat, z=0.0, at=0.45):
    """a frame with a ridge: each edge slopes up to a crest a little in from the outside, so one slope faces the light
    and the other turns from it (round 10, Rivals' craft bar: bevels that catch the light, not a flat band)"""
    bm = bmesh.new()
    n = len(outer)
    mid = [(o[0] + (i[0] - o[0]) * at, o[1] + (i[1] - o[1]) * at) for o, i in zip(outer, inner)]
    top = z + depth / 2
    of = [bm.verts.new((x, y, top)) for x, y in outer]
    rf = [bm.verts.new((x, y, top + rise)) for x, y in mid]
    inf = [bm.verts.new((x, y, top - rise * 0.2)) for x, y in inner]
    ob = [bm.verts.new((x, y, z - depth / 2)) for x, y in outer]
    ib = [bm.verts.new((x, y, z - depth / 2)) for x, y in inner]
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new((of[k], of[j], rf[j], rf[k]))
        bm.faces.new((rf[k], rf[j], inf[j], inf[k]))
        bm.faces.new((ob[k], ob[j], of[j], of[k]))
        bm.faces.new((ib[j], ib[k], inf[k], inf[j]))
        bm.faces.new((ob[j], ob[k], ib[k], ib[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return link(mesh_obj(name, bm), mat, 0.015, 1, 20)

def plateau(name, pts, depth, rise, mat, z=0.0, inset=0.8, centre=None):
    """a face with a chamfer: from the outline up a sloped ring of facets to a flat raised top (cut-metal look)"""
    bm = bmesh.new()
    n = len(pts)
    cx = centre[0] if centre else sum(q[0] for q in pts) / n
    cy = centre[1] if centre else sum(q[1] for q in pts) / n
    top = z + depth / 2
    bk = [bm.verts.new((x, y, z - depth / 2)) for x, y in pts]
    of = [bm.verts.new((x, y, top)) for x, y in pts]
    tf = [bm.verts.new((cx + (x - cx) * inset, cy + (y - cy) * inset, top + rise)) for x, y in pts]
    bm.faces.new(list(reversed(bk)))
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new((bk[k], bk[j], of[j], of[k]))
        bm.faces.new((of[k], of[j], tf[j], tf[k]))
    bm.faces.new(tf)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return link(mesh_obj(name, bm), mat, 0.012, 1, 20)

def circle(r, n=32, at=(0, 0), start=math.pi / 2):
    return [(at[0] + r * math.cos(start + 2 * math.pi * i / n), at[1] + r * math.sin(start + 2 * math.pi * i / n)) for i in range(n)]

def ball(name, r, mat, at=(0, 0), z=0.0, seg=20, rings=12):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector((at[0], at[1], z)))
    return link(mesh_obj(name, bm), mat, 0, smooth=True)

def loft(name, path, radii, mat, sides=14, z=0.0, depth=None, smooth=True):
    """a swept tube along a 2D path (XY); radii per point as r or (r_in_plane, r_depth); a 0 radius makes a point"""
    bm = bmesh.new()
    P = [Vector((x, y, z)) for x, y in path]
    rings = []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        nrm = Vector((-t.y, t.x, 0)).normalized(); bi = Vector((0, 0, 1))
        r = radii[i]
        ra, rb = (r, r) if not isinstance(r, tuple) else r
        if ra <= 1e-5:
            rings.append([bm.verts.new(p)])
        else:
            rings.append([bm.verts.new(p + nrm * ra * math.cos(2 * math.pi * k / sides) + bi * rb * math.sin(2 * math.pi * k / sides)) for k in range(sides)])
    for a, b in zip(rings, rings[1:]):
        if len(b) == 1:
            for k in range(sides): bm.faces.new((a[k], a[(k + 1) % sides], b[0]))
        elif len(a) == 1:
            for k in range(sides): bm.faces.new((b[(k + 1) % sides], b[k], a[0]))
        else:
            for k in range(sides):
                bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))
    if len(rings[0]) > 1: bm.faces.new(list(reversed(rings[0])))
    if len(rings[-1]) > 1: bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return link(mesh_obj(name, bm), mat, 0, smooth=smooth)

def facet_gem(name, outline, h, mat, z=0.0, table=0.55, back=0.5):
    """a cut stone on any outline: a flat table, a ring of crown facets, a pavilion behind (flat facets, each a band)"""
    bm = bmesh.new()
    n = len(outline)
    cx = sum(p[0] for p in outline) / n; cy = sum(p[1] for p in outline) / n
    g = [bm.verts.new((x, y, z)) for x, y in outline]
    t = [bm.verts.new((cx + (x - cx) * table, cy + (y - cy) * table, z + h)) for x, y in outline]
    b = bm.verts.new((cx, cy, z - h * back))
    bm.faces.new(t)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((g[i], g[j], t[j], t[i]))
        bm.faces.new((g[j], g[i], b))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return link(mesh_obj(name, bm), mat, 0)

def crystal(name, w, up, down, mat, at=(0, 0), z=0.0, sides=6, rot=0.0, mid=0.12):
    """a long crystal: a point above, a point below, a ring of facets round it (rot leans it, radians)"""
    bm = bmesh.new()
    ringv = [bm.verts.new((w * math.cos(2 * math.pi * i / sides + 0.3), up * mid, w * 0.8 * math.sin(2 * math.pi * i / sides + 0.3))) for i in range(sides)]
    t = bm.verts.new((0, up, 0)); b = bm.verts.new((0, -down, 0))
    for i in range(sides):
        j = (i + 1) % sides
        bm.faces.new((ringv[i], ringv[j], t)); bm.faces.new((ringv[j], ringv[i], b))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=Vector((0, 0, 0)), matrix=Matrix.Rotation(rot, 3, "Z"))
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector((at[0], at[1], z)))
    return link(mesh_obj(name, bm), mat, 0)

def sheet(name, nu, nv, fpos, thick, mat, smooth=True, bevel=0.0):
    """a thick curved sheet: fpos(u, v) -> (x, y, z) of its front, u and v in [0, 1]; the back is thick behind"""
    bm = bmesh.new()
    F = [[bm.verts.new(fpos(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
    B = [[bm.verts.new(Vector(fpos(i / nu, j / nv)) - Vector((0, 0, thick))) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((F[i][j], F[i + 1][j], F[i + 1][j + 1], F[i][j + 1]))
            bm.faces.new((B[i][j + 1], B[i + 1][j + 1], B[i + 1][j], B[i][j]))
    edge = [(i, 0) for i in range(nu)] + [(nu, j) for j in range(nv)] + [(i, nv) for i in range(nu, 0, -1)] + [(0, j) for j in range(nv, 0, -1)]
    nxt = edge[1:] + edge[:1]
    for (i, j), (k, l) in zip(edge, nxt):
        bm.faces.new((F[i][j], B[i][j], B[k][l], F[k][l]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return link(mesh_obj(name, bm), mat, bevel, smooth=smooth)

def torus(name, R, r, mat, at=(0, 0), z=0.0, seg=40, sides=10, tilt=0.0):
    bm = bmesh.new()
    rings = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        c = Vector((at[0] + R * math.cos(a), at[1] + R * math.sin(a), z))
        rad = Vector((math.cos(a), math.sin(a), 0))
        rings.append([bm.verts.new(c + (rad * math.cos(2 * math.pi * k / sides) + Vector((0, 0, 1)) * math.sin(2 * math.pi * k / sides)) * r) for k in range(sides)])
    for i in range(seg):
        a, b = rings[i], rings[(i + 1) % seg]
        for k in range(sides):
            k2 = (k + 1) % sides
            bm.faces.new((a[k], b[k], b[k2], a[k2]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if tilt:
        bmesh.ops.rotate(bm, verts=bm.verts, cent=Vector((at[0], at[1], z)), matrix=Matrix.Rotation(math.radians(tilt), 3, "X"))
    return link(mesh_obj(name, bm), mat, 0, smooth=True)

# ------------------------------------------------------------------ outlines
def bez(p0, p1, p2, n):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
            for t in [i / n for i in range(n + 1)]]

def mirror(right):
    """right half from the bottom centre (x = 0) up to the top centre (x = 0) -> a full CCW outline"""
    left = [(-x, y) for x, y in reversed(right)]
    return right + left[1:-1]

def heater(W, top, bottom, top_edge=None, corner=0.14, n=14):
    """a heater shield: round shoulders, sides curving to a point; top_edge = right-half points from the corner inward
    (x > 0 down to x = 0), or a flat top"""
    hw = W / 2
    right = bez((0, bottom), (hw * 1.04, bottom * 0.4), (hw, top * 0.2), n)
    right += [(hw, top - corner)]
    right += [(hw - corner + corner * math.cos(a), top - corner + corner * math.sin(a)) for a in [math.pi * k / 8 for k in range(1, 4)]]
    right += [(hw - corner, top)]
    right += top_edge if top_edge else [(0, top)]
    return mirror(right)

def kite(W, top, bottom, n=12):
    """a kite shield: a round top over a long taper to a point"""
    hw = W / 2
    right = bez((0, bottom), (hw * 0.62, bottom * 0.2), (hw, top * 0.35), n)
    right += [(hw * math.cos(a), top * 0.35 + (top - top * 0.35) * math.sin(a)) for a in [math.pi / 2 * k / 8 for k in range(1, 9)]]
    return mirror(right[:-1] + [(0, top)])

def hexcrest(W, top, bottom, shoulder, hip):
    hw = W / 2
    return [(0, bottom), (hw, hip), (hw, shoulder), (0, top), (-hw, shoulder), (-hw, hip)]

def arrowhead(W, top, bottom, barb, n=6):
    """an upward arrowhead: a tall point, two barbs swept back at the bottom, a notch between them"""
    hw = W / 2
    right = [(0, bottom + barb * 0.9), (hw * 0.55, bottom), (hw, bottom - barb * 0.15)]
    right += bez((hw, bottom - barb * 0.15), (hw * 0.82, top * 0.45), (0, top), n)[1:]
    return mirror(right)

def feather(root, ang, length, width, curl=0.18):
    """a curved pointed feather from root along ang (degrees), its spine bending up by curl"""
    a = math.radians(ang)
    d = Vector((math.cos(a), math.sin(a))); n = Vector((-d.y, d.x))
    r = Vector(root)
    spine = [r + d * length * t + n * (curl * length * t * t) for t in (0, 0.35, 0.7, 1.0)]
    lower = [spine[0] - n * width * 0.5, spine[1] - n * width * 0.48, spine[2] - n * width * 0.34]
    upper = [spine[2] + n * width * 0.3, spine[1] + n * width * 0.5, spine[0] + n * width * 0.5]
    return [tuple(p) for p in lower + [spine[3]] + upper]

def flipx(pts): return [(-x, y) for x, y in reversed(pts)]

def wing(prefix, mat, mat2, root, feathers, z=-0.2, depth=0.12, arm=None, armmat=None):
    """feathers = [(dx, dy, ang, length, width)] from root; alternate feathers take mat2, so the layers read.
    an arm (path, radii) is the bone the feathers grow from"""
    for side in (1, -1):
        for k, (dx, dy, ang, L, w) in enumerate(feathers):
            pts = feather((root[0] + dx, root[1] + dy), ang, L, w)
            if side < 0: pts = flipx(pts)
            prism("%s_f%d%s" % (prefix, k, "r" if side > 0 else "l"), pts, depth, mat if k % 2 == 0 else mat2, z=z - 0.035 * k, bevel=0.03)
        if arm:
            path, radii = arm
            p = path if side > 0 else [(-x, y) for x, y in path]
            loft("%s_arm%s" % (prefix, "r" if side > 0 else "l"), p, radii, armmat or mat, z=z + 0.08)

def star(n, r1, r2, at=(0, 0), rot=math.pi / 2):
    return [(at[0] + (r1 if i % 2 == 0 else r2) * math.cos(rot + math.pi * i / n), at[1] + (r1 if i % 2 == 0 else r2) * math.sin(rot + math.pi * i / n)) for i in range(2 * n)]

def flame(h, w, at, lean=0.0):
    x0, y0 = at
    right = bez((x0, y0), (x0 + w * 0.95, y0 + h * 0.15), (x0 + w * 0.42, y0 + h * 0.62), 6)
    right += bez((x0 + w * 0.42, y0 + h * 0.62), (x0 + w * 0.2 + lean * 0.5, y0 + h * 0.85), (x0 + lean, y0 + h), 4)[1:]
    left = bez((x0 + lean, y0 + h), (x0 - w * 0.35 + lean * 0.3, y0 + h * 0.66), (x0 - w * 0.5, y0 + h * 0.35), 4)[1:]
    left += bez((x0 - w * 0.5, y0 + h * 0.35), (x0 - w * 0.62, y0 + h * 0.05), (x0, y0), 5)[1:-1]
    return right + left

def leaf(at, ang, L, w):
    """an almond leaf: round-bellied, pointed at the tip (round 7: a four-point diamond read as arrow fletching)"""
    a = math.radians(ang); d = Vector((math.cos(a), math.sin(a))); n = Vector((-d.y, d.x)); r = Vector(at)
    pts = [r]
    for t in (0.15, 0.35, 0.55, 0.75, 0.9):
        pts.append(r + d * L * t - n * w * 0.5 * math.sin(math.pi * min(1, t * 1.15)) ** 0.8)
    pts.append(r + d * L)
    for t in (0.9, 0.75, 0.55, 0.35, 0.15):
        pts.append(r + d * L * t + n * w * 0.5 * math.sin(math.pi * min(1, t * 1.15)) ** 0.8)
    return [tuple(p) for p in pts]

def rr(w, h, r, n=4, at=(0, 0)):
    pts = []
    for cx, cy, a0 in ((w / 2 - r, -h / 2 + r, -math.pi / 2), (w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, math.pi / 2), (-w / 2 + r, -h / 2 + r, math.pi)):
        for k in range(n + 1):
            a = a0 + (math.pi / 2) * k / n
            pts.append((at[0] + cx + r * math.cos(a), at[1] + cy + r * math.sin(a)))
    return pts

def shrink(pts, f, centre=None):
    n = len(pts)
    cx = centre[0] if centre else sum(p[0] for p in pts) / n
    cy = centre[1] if centre else sum(p[1] for p in pts) / n
    return [(cx + (x - cx) * f, cy + (y - cy) * f) for x, y in pts]

def rivets(prefix, pts, r, mat, z):
    for i, (x, y) in enumerate(pts):
        ball("%s_rv%d" % (prefix, i), r, mat, at=(x, y), z=z, seg=12, rings=8)

def framed(tier, outline, depth=0.36, bulge=0.16, rimw=0.11, rim_pal=None, face_pal=None, centre=None):
    """a shield: a raised rim frame round a domed face"""
    inner = shrink(outline, 1 - rimw * 1.6, centre)
    ridge_ring(tier + "_rim", outline, inner, depth + 0.06, 0.1, toon(tier + "_rim", rim_pal or metal(tier, lift=0.5)), z=0.04)
    # (one height for every tier's plateau, so the crosshair on it always sits proud of it)
    plateau(tier + "_face", inner, depth, 0.1, toon(tier + "_face", face_pal or metal(tier)), centre=centre, inset=0.72)
    return inner

# ------------------------------------------------------------------ the main ladder
# (round 2 critics: Iron and Silver both grey, Platinum and Diamond both pale cool, Master washed out, Gold buttery,
# Bronze like wood. the emblems' own metals: further apart, brighter and more saturated going up)
EM = {
    "iron": (rgb(112, 112, 116), rgb(48, 48, 54)),       # dark gunmetal
    "bronze": (rgb(208, 118, 58), rgb(104, 46, 16)),     # orange-brown metal
    "silver": (rgb(226, 234, 246), rgb(116, 128, 150)),  # bright, cool
    "gold": (rgb(252, 198, 38), rgb(150, 94, 8)),        # saturated
    "platinum": (rgb(176, 232, 214), rgb(70, 140, 124)),  # pale mint (main, round 9: away from Diamond's blue)
    "diamond": (rgb(40, 96, 236), rgb(12, 26, 140)),     # deep royal blue
    "master": (rgb(150, 82, 232), rgb(56, 18, 118)),     # rich violet
}
def em_metal(tier, **k): return pal(*EM[tier], **k)

def reticle(prefix, mat, r, at=(0, 0), z=0.0, ticks=True, dot=True, w=0.07, depth=0.08):
    """the game's mark, a crosshair, raised on a face: a ring, four ticks across it, a dot (one ID: no lines inside it)"""
    ring(prefix + "_ring", circle(r, 32, at), circle(r - w, 32, at), depth, mat, z=z, bevel=0.015)
    if ticks:
        L = r * 0.62
        for k in range(4):
            a = k * math.pi / 2 + math.pi / 2
            d = Vector((math.cos(a), math.sin(a))); n = Vector((-d.y, d.x)) * w * 0.5
            p0 = Vector(at) + d * (r - L * 0.55); p1 = Vector(at) + d * (r + L * 0.45)
            prism("%s_tick%d" % (prefix, k), [tuple(p0 - n), tuple(p1 - n), tuple(p1 + n), tuple(p0 + n)], depth, mat, z=z + 0.02, bevel=0.012, idof=prefix + "_ring")
    if dot:
        ball(prefix + "_dot", w * 0.95, mat, at=at, z=z + depth * 0.4, seg=12, rings=8)
        IDOF[prefix + "_dot"] = prefix + "_ring"

# (round 8 critics: the crosshair changed size, rings and centre from tier to tier, so the set looked made one badge at a
# time. now ONE crosshair, the same size and place on every tier; only its metal climbs: steel, bronze, silver, gold,
# then a glowing core for Master and Apex)
MARK = {
    "iron": pal(rgb(196, 200, 208), rgb(100, 104, 112), lift=0.3),
    "bronze": pal(rgb(250, 186, 124), rgb(150, 80, 30), lift=0.35),
    "silver": pal(rgb(150, 164, 190), rgb(70, 80, 104), lift=0.35),
    "gold": pal(rgb(255, 232, 140), rgb(170, 120, 20), lift=0.4, hot=0.9),
    "white": pal(rgb(232, 236, 246), rgb(120, 126, 142), lift=0.4, hot=0.9),
    "platinum": pal(rgb(214, 250, 236), rgb(90, 150, 130), lift=0.4, hot=0.9),
    "diamond": pal(rgb(206, 226, 255), rgb(90, 120, 180), lift=0.4, hot=0.9),
    "master": pal(rgb(224, 204, 252), rgb(110, 80, 160), lift=0.4, hot=0.9),
}
MARK_OF = {"iron": "iron", "bronze": "bronze", "silver": "silver", "gold": "gold", "platinum": "platinum", "diamond": "diamond", "master": "master", "apex": "gold"}
CORE = pal(rgb(255, 250, 230), rgb(255, 200, 90), lift=0.2, hot=0.6, rim=WHITE)

FOCAL = {"iron": rgb(170, 176, 188), "bronze": rgb(255, 190, 130), "silver": rgb(214, 228, 250), "gold": rgb(255, 236, 150),
         "platinum": rgb(210, 255, 236), "diamond": rgb(150, 200, 255), "master": rgb(220, 160, 255), "apex": rgb(255, 150, 120)}
GEMC = {"iron": rgb(150, 160, 176), "bronze": rgb(236, 120, 60), "silver": rgb(150, 196, 250), "gold": rgb(255, 200, 40),
        "platinum": rgb(80, 230, 190), "diamond": rgb(80, 150, 255), "master": rgb(190, 110, 255), "apex": rgb(255, 60, 70)}
GEM_R = {"iron": 0.14, "bronze": 0.155, "silver": 0.17, "gold": 0.19, "platinum": 0.205, "diamond": 0.225, "master": 0.245, "apex": 0.27}
CORE_GLOW = {"iron": 0.0, "bronze": 0.0, "silver": 0.5, "gold": 1.0, "platinum": 1.6, "diamond": 2.4, "master": 3.2, "apex": 4.0}
def mark(tier, at=(0, -0.06), z=0.36, r=0.44):
    # (round 12, the critic: "the centre is the dullest part": a lit disc behind the crosshair, the crosshair thicker)
    # (round 13, the next critic: "about 15% of the width, a speck at 32": the crosshair to ~30% of the width, an
    # emissive core on every tier whose glow climbs: none on Iron and Bronze, up to 4 on Apex)
    # (round 14: a lit disc behind a gem drowned the gem's table: the centre is a dark well now, the jewel bright on it)
    well = lerp(GEMC[tier], BLACK, 0.78)
    fp = pal(well, lerp(well, BLACK, 0.5), lift=0.2)
    GLOW_OF["focal_" + tier] = 0.0
    prism(tier + "_focal", circle(r * 0.86, 40, at), 0.02, toon("focal_" + tier, fp), z=z - 0.035, bevel=0.0)
    m = toon("mark_" + MARK_OF[tier], MARK[MARK_OF[tier]])
    reticle(tier + "_ret", m, r, at=at, z=z, w=0.13, dot=False, depth=0.1)
    GLOW_OF["core_" + tier] = CORE_GLOW[tier]
    cp = pal(GEMC[tier], lerp(GEMC[tier], BLACK, 0.6), lift=0.5)
    gr = GEM_R[tier]
    facet_gem(tier + "_core", circle(gr, 8, at, start=math.pi / 8), gr * 0.65, toon("core_" + tier, cp), z=z + 0.04, table=0.5)

def em_iron():
    # the floor: a plain heater shield, riveted, a dent bitten out of its top edge, the crosshair in steel
    out = heater(1.42, 0.92, -1.12, top_edge=[(0.38, 0.92), (0.3, 0.82), (0.22, 0.92), (0, 0.92)])
    framed("iron", out, depth=0.5, bulge=0.12, face_pal=em_metal("iron"), rim_pal=em_metal("iron", lift=0.45))
    rm = toon("iron_rivet", em_metal("iron", lift=0.55))
    rivets("iron", [(-0.56, 0.78), (0.56, 0.78), (-0.6, 0.0), (0.6, 0.0), (0.0, -0.9)], 0.07, rm, 0.33)
    mark("iron", z=0.43)

def em_bronze():
    # a round buckler: a domed face, a riveted rim, the crosshair in bronze round its boss
    out = circle(1.0, 40)
    framed("bronze", out, depth=0.5, bulge=0.2, rimw=0.1, face_pal=em_metal("bronze"), rim_pal=em_metal("bronze", lift=0.45))
    rm = toon("bronze_rivet", em_metal("bronze", lift=0.55))
    rivets("bronze", circle(0.92, 8, start=math.pi / 8), 0.075, rm, 0.32)
    mark("bronze", at=(0, 0), z=0.45)

def longshield(W, top, waist, bottom, chamfer=0.16):
    """a tall kite shield: a flat top with clipped corners, straight sides down to the waist, straight to a point"""
    hw = W / 2
    right = [(0, bottom), (hw, waist), (hw, top - chamfer), (hw - chamfer, top), (0, top)]
    return mirror(right)

def em_silver():
    # a kite shield on a pair of SMALL grey-steel wings (round 8: white wings made it a little Apex)
    wm, wm2 = toon("silver_wing", pal(rgb(170, 182, 204), rgb(80, 90, 112), lift=0.35)), toon("silver_wing2", pal(rgb(148, 160, 184), rgb(70, 80, 102)))
    wing("silver", wm, wm2, (0.44, 0.4), [(0.0, 0.0, 30, 0.72, 0.28), (0.0, -0.18, 6, 0.6, 0.26)],
         arm=([(0.42, 0.48), (0.72, 0.62), (0.98, 0.84)], [0.08, 0.07, 0.0]), armmat=toon("silver_rim", em_metal("silver", lift=0.4)))
    # (main, round 9: a white teardrop with a ring read as a map pin) a straight-sided kite, a flat top
    out = longshield(1.36, 1.0, -0.36, -1.32)
    framed("silver", out, depth=0.5, bulge=0.15, rimw=0.1, centre=(0, 0.1), face_pal=em_metal("silver"), rim_pal=em_metal("silver", lift=0.4))
    mark("silver", at=(0, 0.06), z=0.43)

def em_gold():
    # a crowned shield with two short swept blades at its shoulders (round 8: its feather fan read like Master's wings)
    bm = toon("gold_blade", em_metal("gold", lift=0.4, hot=0.9))
    for side in (1, -1):
        for k, pts in enumerate(([(0.62, 0.7), (1.2, 1.0), (1.38, 1.26), (1.1, 1.08), (0.64, 0.88)],
                                 [(0.66, 0.38), (1.26, 0.44), (1.44, 0.62), (1.06, 0.6), (0.64, 0.52)])):
            if side < 0: pts = flipx(pts)
            prism("gold_blade%d%s" % (k, "r" if side > 0 else "l"), pts, 0.16, bm, z=-0.1 - 0.03 * k, bevel=0.03)
    out = heater(1.5, 0.9, -1.12)
    framed("gold", out, depth=0.5, bulge=0.16, rimw=0.1, face_pal=em_metal("gold"), rim_pal=em_metal("gold", lift=0.45))
    cm = toon("gold_crown", em_metal("gold", lift=0.45, hot=0.9))
    prism("gold_band", [(-0.56, 0.86), (0.56, 0.86), (0.56, 1.08), (-0.56, 1.08)], 0.36, cm, z=0.1)
    for i, x in enumerate((-0.4, 0.0, 0.4)):
        h = 0.5 if i == 1 else 0.36
        prism("gold_cp%d" % i, [(x - 0.17, 1.06), (x + 0.17, 1.06), (x, 1.06 + h)], 0.28, cm, z=0.08, bevel=0.02)
        ball("gold_cb%d" % i, 0.085, cm, at=(x, 1.1 + h), z=0.08, seg=10, rings=6)
    mark("gold", z=0.43)

def em_platinum():
    # a tall hex crest in a clean laurel wreath, an emerald-cut stone at the crosshair's heart
    lm, lm2 = toon("platinum_leaf", pal(rgb(196, 240, 222), rgb(80, 150, 130))), toon("platinum_leaf2", pal(rgb(160, 220, 198), rgb(60, 128, 110)))
    stem = toon("platinum_stem", pal(rgb(140, 200, 180), rgb(50, 110, 96)))
    C, R = (0.0, -0.12), 1.0
    for side in (1, -1):
        arc = [(C[0] + R * math.cos(math.radians(a)), C[1] + R * math.sin(math.radians(a))) for a in range(-98, 11, 18)]
        p = arc if side > 0 else [(-x, y) for x, y in arc]
        loft("platinum_stem" + ("r" if side > 0 else "l"), p, [0.05] * (len(p) - 1) + [0.0], stem, z=-0.12, sides=8)
        for k, a in enumerate(range(-80, 11, 30)):
            ar = math.radians(a)
            pos = Vector((C[0] + R * math.cos(ar), C[1] + R * math.sin(ar)))
            tang = math.degrees(ar) + 90
            for j, (off, tilt) in enumerate(((0.08, 30), (-0.08, -30))):
                q = pos + Vector((math.cos(ar), math.sin(ar))) * off
                pts = leaf((q.x, q.y), tang + tilt, 0.5, 0.26)
                if side < 0: pts = flipx(pts)
                prism("platinum_leaf%d%d%s" % (k, j, "r" if side > 0 else "l"), pts, 0.08, lm if j == 0 else lm2, z=-0.08 - 0.01 * k - 0.03 * j, bevel=0.02,
                      idof="platinum_stem" + ("r" if side > 0 else "l"))
    out = hexcrest(1.36, 1.2, -1.2, 0.6, -0.5)
    framed("platinum", out, depth=0.5, bulge=0.18, rimw=0.1, face_pal=em_metal("platinum"), rim_pal=em_metal("platinum", lift=0.45))
    mark("platinum", at=(0, 0), z=0.42)
    pass

def em_diamond():
    # a crystal crown grown out of a framed crest, wider and lighter than before (round 8: it looked smaller than Platinum)
    cp = toon("diamond_crystal", pal(rgb(70, 120, 250), rgb(12, 30, 150), lift=0.5, hot=0.9, rim=rgb(200, 220, 255)))
    cp2 = toon("diamond_crystal2", pal(rgb(44, 88, 230), rgb(10, 22, 130), lift=0.5, hot=0.9, rim=rgb(180, 206, 255)))
    out = hexcrest(1.64, 0.5, -1.3, 0.2, -0.66)
    framed("diamond", out, depth=0.5, bulge=0.12, rimw=0.11, face_pal=pal(rgb(40, 66, 170), rgb(14, 24, 96), lift=0.35),
           rim_pal=em_metal("diamond", lift=0.45))
    mark("diamond", at=(0, -0.6), z=0.4)
    crystal("diamond_c0", 0.36, 1.7, 0.5, cp, at=(0, 0.3), z=0.5)
    crystal("diamond_c1", 0.27, 1.25, 0.36, cp2, at=(-0.5, 0.16), z=0.38, rot=0.4)
    crystal("diamond_c2", 0.27, 1.25, 0.36, cp2, at=(0.5, 0.16), z=0.38, rot=-0.4)
    crystal("diamond_c3", 0.21, 0.95, 0.26, cp, at=(-0.92, -0.02), z=0.26, rot=0.86)
    crystal("diamond_c4", 0.21, 0.95, 0.26, cp, at=(0.92, -0.02), z=0.26, rot=-0.86)

def em_master():
    # a horned crest on BIG bat wings, taller horns, flames behind; the gold crosshair with a glowing core
    bw = toon("master_bat", pal(rgb(124, 60, 200), rgb(46, 14, 96), lift=0.35))
    strut = toon("master_strut", pal(rgb(196, 150, 250), rgb(86, 40, 150), lift=0.45))
    for side in (1, -1):
        tips = [(1.86, 1.3), (2.06, 0.46), (1.7, -0.38)]
        pts = [(0.5, 0.62), (1.16, 1.18), tips[0]]
        pts += bez(tips[0], (1.46, 0.78), tips[1], 4)[1:]
        pts += bez(tips[1], (1.38, 0.1), tips[2], 4)[1:]
        pts += bez(tips[2], (1.1, -0.36), (0.55, -0.34), 4)[1:]
        if side < 0: pts = flipx(pts)
        prism("master_bat" + ("r" if side > 0 else "l"), pts, 0.1, bw, z=-0.28, bevel=0.03)
        for k, tp in enumerate(tips):
            path = [(0.62, 0.42), ((0.62 + tp[0]) / 2, (0.42 + tp[1]) / 2 + 0.14), tp]
            if side < 0: path = [(-x, y) for x, y in path]
            loft("master_strut%d%s" % (k, "r" if side > 0 else "l"), path, [0.075, 0.06, 0.0], strut, z=-0.2, sides=10)
    fp = pal(rgb(118, 56, 200), rgb(46, 14, 100), lift=0.4, hot=0.85, rim=rgb(220, 180, 255))
    for i, (x, h, w, ln) in enumerate(((0.0, 1.0, 0.36, 0.0), (-0.38, 0.78, 0.3, -0.08), (0.38, 0.78, 0.3, 0.08))):
        prism("master_flame%d" % i, flame(h, w, (x, 0.62), ln), 0.14, toon("master_fire", fp), z=-0.34 - 0.03 * i, bevel=0.02)
    out = heater(1.4, 0.86, -1.12)
    framed("master", out, depth=0.5, bulge=0.16, rimw=0.1, face_pal=pal(rgb(122, 52, 214), rgb(44, 12, 110), lift=0.4), rim_pal=pal(rgb(150, 150, 172), rgb(64, 62, 84), lift=0.45))
    bone = toon("master_horn", pal(rgb(240, 226, 200), rgb(150, 122, 90), lift=0.35, hot=0.85))
    for side in (1, -1):
        path = [(0.52, 0.76), (0.86, 1.02), (1.04, 1.42), (0.96, 1.86), (0.76, 2.06)]
        if side < 0: path = [(-x, y) for x, y in path]
        loft("master_horn" + ("r" if side > 0 else "l"), path, [0.18, 0.15, 0.11, 0.065, 0.0], bone, z=0.2)
    mark("master", z=0.43)

def em_apex():
    # the peak: a crimson four-point star crest in a gold frame, broad GOLD wings, the crosshair with a glowing core
    # (round 8: the red delta in a white frame read as a Starfleet badge, and its white wings echoed Silver)
    # (main, round 9: at 32 px Apex read as a fancier Gold) the wings a warmer, darker orange-gold on a crimson arm, the
    # red face bigger in its frame
    wm, wm2 = toon("apex_wing", pal(rgb(236, 170, 60), rgb(140, 80, 14), lift=0.38, hot=0.88)), toon("apex_wing2", pal(rgb(220, 140, 40), rgb(120, 60, 8)))
    crim = toon("apex_crimson", pal(rgb(190, 24, 48), rgb(90, 6, 20), lift=0.35, hot=0.8))
    edge = toon("apex_gold", pal(rgb(252, 206, 90), rgb(150, 96, 22), lift=0.45, hot=0.9))
    wing("apex", wm, wm2, (0.5, 0.1), [(0.0, 0.36, 66, 1.34, 0.42), (0.0, 0.16, 42, 1.48, 0.42), (0.0, -0.04, 18, 1.42, 0.4), (0.0, -0.24, -6, 1.16, 0.36)],
         arm=([(0.5, 0.2), (0.94, 0.52), (1.2, 1.12)], [0.12, 0.1, 0.0]), armmat=crim)
    out = star(4, 1.42, 0.62, rot=math.pi / 2)
    out = [p for i in range(len(out)) for p in ((out[i],) if i % 2 == 0 else bez(out[i - 1], out[i], out[(i + 1) % len(out)], 4)[1:-1])]
    inner = shrink(out, 0.86, (0, 0))
    ridge_ring("apex_frame", out, inner, 0.5, 0.1, edge, z=0.04)
    plateau("apex_face", inner, 0.44, 0.24, toon("apex_face", pal(rgb(214, 36, 60), rgb(110, 10, 30), lift=0.38, hot=0.8, rim=rgb(255, 150, 160))), centre=(0, 0), inset=0.72)
    mark("apex", at=(0, 0), z=0.5)

# ------------------------------------------------------------------ the party ladder: what each tier is made of
def em_napkin():
    # a white cloth napkin draped over a bar: soft pleats, a wavy hem, water dripping off it
    # (round 6: a flat sheet under a roll read as a paper towel) no roll now: a soggy napkin hung by its top edge, sagging
    # into a belly and drooping at the corners, a grey-blue wet stain, two big drops
    w = toon("napkin", pal(rgb(232, 236, 242), rgb(150, 166, 190), lift=0.0, hot=0.0, shade=0.45, rim=rgb(255, 255, 255)))
    def f(u, v):
        x = -0.85 + 1.7 * u
        sag = math.sin(u * math.pi)                      # the middle hangs lower
        y = 0.9 - 1.8 * (1 - v) - 0.32 * sag * (1 - v) + 0.06 * (1 - v) * math.sin(u * math.pi * 5 + 0.4)
        x += (0.5 - u) * 0.22 * (1 - v)                  # the bottom corners curl in
        z = 0.2 * math.sin(u * math.pi * 5) * (1 - v) ** 1.2 + 0.18 * sag * (1 - v)
        return (x, y, z)
    sheet("napkin_cloth", 30, 12, f, 0.06, w)
    stain = toon("napkin_wet", pal(rgb(176, 196, 220), rgb(110, 136, 170), lift=0.0, hot=0.0, shade=0.45))
    def g(u, v):
        x, y, z = f(0.3 + 0.4 * u, 0.06 + 0.34 * v)
        return (x, y, z + 0.012)
    # (round 14 critic: the stain read as a pale square label: gone)
    dp = toon("napkin_drop", pal(rgb(110, 186, 246), rgb(26, 86, 170), lift=0.45, hot=0.9, rim=WHITE))
    for i, (x, y, r) in enumerate(((-0.12, -1.42, 0.15), (0.24, -1.62, 0.12))):
        pts = [(x, y + r * 2.3)] + [(x + r * math.cos(math.radians(v)), y + r * math.sin(math.radians(v))) for v in range(150, 391, 20)]
        dome("napkin_drop%d" % i, pts, 0.08, 0.07, dp, centre=(x, y))

def em_cardboard():
    # a taped-up box: darker brown, tape across the top seam and down the front
    m = toon("cardboard", pal(rgb(166, 112, 62), rgb(96, 60, 30), lift=0.3))
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((1.6, 1.15, 1.2)), verts=bm.verts)
    link(mesh_obj("cardboard_box", bm), m, 0.04)
    tp = toon("cardboard_tape", pal(rgb(226, 204, 160), rgb(150, 120, 80), lift=0.35))
    for nm, sz, at in (("top", (0.36, 0.03, 1.22), (0, 0.585, 0)), ("front", (0.36, 0.62, 0.03), (0, 0.27, 0.6))):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector(sz), verts=bm.verts); bmesh.ops.translate(bm, vec=Vector(at), verts=bm.verts)
        link(mesh_obj("cardboard_tape_" + nm, bm), tp, 0.008)
    # the flaps' seam either side of the tape on the top
    sm = toon("cardboard_seam", pal(rgb(120, 78, 40), rgb(80, 50, 24)))
    for sx in (-1, 1):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector((0.5, 0.01, 0.02)), verts=bm.verts); bmesh.ops.translate(bm, vec=Vector((sx * 0.48, 0.58, 0)), verts=bm.verts)
        link(mesh_obj("cardboard_seam%d" % sx, bm), sm, 0)
    for o in PARTS:
        if o.name.startswith("cardboard"):
            for v in o.data.vertices: v.co *= 0.86

def em_paperbag():
    # a light kraft bag, a big crinkled top, the side's fold
    m = toon("paperbag", pal(rgb(232, 204, 148), rgb(166, 130, 76), lift=0.3))
    # (round 6: three big teeth, a darker folded band, the side's gusset pleat)
    teeth = 3
    top = []
    for i in range(teeth * 2 + 1):
        x = 0.66 - 1.32 * i / (teeth * 2)
        top.append((x, 1.0 + (0.3 if i % 2 else 0.0)))
    prism("paperbag_body", [(-0.66, -1.05), (0.66, -1.05)] + top, 0.72, m, bevel=0.03)
    prism("paperbag_band", [(-0.68, 0.46), (0.68, 0.46), (0.68, 0.7), (-0.68, 0.7)], 0.76, toon("paperbag_band", pal(rgb(196, 156, 96), rgb(130, 94, 50))), bevel=0.02)
    # the gusset: a V pleat pressed into the right side
    gm = toon("paperbag_gusset", pal(rgb(186, 150, 96), rgb(120, 88, 48)))
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in ((0.675, -1.0, 0.3), (0.675, 0.44, 0.3), (0.62, 0.44, 0.0), (0.62, -1.0, 0.0), (0.675, -1.0, -0.3), (0.675, 0.44, -0.3))]
    bm.faces.new((v[0], v[1], v[2], v[3])); bm.faces.new((v[3], v[2], v[5], v[4]))
    link(mesh_obj("paperbag_gusset", bm), gm, 0)

def em_ducttape():
    # a roll of warm grey tape, a wide hole, the end peeled off flat along the bottom with a torn edge
    m = toon("ducttape", pal(rgb(176, 180, 186), rgb(90, 94, 100), lift=0.38))
    ring("ducttape_roll", circle(0.86, 40), circle(0.5, 40), 0.6, m, bevel=0.04)
    ring("ducttape_core", circle(0.5, 40), circle(0.42, 40), 0.62, toon("ducttape_core", pal(rgb(204, 168, 120), rgb(124, 92, 56))), bevel=0.02)
    # (round 13 critic: the roll and its flat tab read as the letter Q, against the no-text rule) the torn end is a short
    # lifted step on the roll's rim, inside its round outline
    a0, a1 = math.radians(-70), math.radians(-28)
    lip = [(0.86 * math.cos(a0 + (a1 - a0) * i / 8), 0.86 * math.sin(a0 + (a1 - a0) * i / 8)) for i in range(9)]
    lip += [(0.94 * math.cos(a1 - (a1 - a0) * i / 8) , 0.94 * math.sin(a1 - (a1 - a0) * i / 8)) for i in range(9)]
    prism("ducttape_end", lip, 0.6, m, z=0.0, bevel=0.012)

def em_sheetmetal():
    # a corrugated steel sheet, its top corner bent up, a row of rivets along the top and bottom
    # (round 6: many thin ridges and holes read as a radiator or film strip) three wide ridges, big rivets on their crests,
    # the same count top and bottom
    m = toon("sheetmetal", pal(rgb(146, 156, 170), rgb(70, 78, 92), lift=0.42, hot=0.85))
    def f(u, v):
        x = -0.9 + 1.8 * u
        y = -0.72 + 1.44 * v
        # (r15 upload check: eleven even stripes read as a barcode; round 14: three as "III") five wide ribs, their height
        # uneven, a dent knocked into the sheet
        z = 0.12 * (0.75 + 0.45 * math.sin(u * 3.3 + 0.4)) * math.sin(u * math.pi * 10 - math.pi / 2)
        z -= 0.1 * math.exp(-((u - 0.36) ** 2 + (v - 0.42) ** 2) / 0.018)
        bend = max(0.0, (u + v) - 1.5)
        z += bend * bend * 2.4
        return (x, y, z)
    turn = math.radians(-14)
    def fr(u, v):
        x, y, z = f(u, v)
        return (x * math.cos(turn) - y * math.sin(turn), x * math.sin(turn) + y * math.cos(turn), z)
    sheet("sheetmetal_sheet", 96, 14, fr, 0.07, m)
    rm = toon("sheetmetal_rivet", pal(rgb(210, 216, 228), rgb(100, 110, 126), lift=0.5))
    corner = [(-0.75, 0.58), (-0.75, -0.58), (0.45, -0.58)]
    rivets("sheetmetal", [(x * math.cos(turn) - y * math.sin(turn), x * math.sin(turn) + y * math.cos(turn)) for x, y in corner], 0.085, rm, 0.12)

def em_glass():
    # a thick pane of laminated glass, its layers showing on the edge, a bullet hole with a spiderweb crack
    layers = [("glass_back", rgb(110, 196, 214), rgb(40, 110, 136)), ("glass_mid", rgb(150, 220, 200), rgb(50, 130, 120)), ("glass_front", rgb(170, 232, 246), rgb(60, 140, 166))]
    # (round 6: rounded stacked panes with a hole read as a smashed phone) a smaller square-cut slab, a flattened bullet
    # stuck in its face (bulletproof: it didn't go through), fewer bolder cracks
    pane = rr(1.3, 1.5, 0.03, n=1)
    # (round 8: a stack read as books; one thick bevelled pane, its thick edge showing in the tilt)
    nm, c, d = layers[2]
    prism(nm, pane, 0.46, toon(nm, pal(c, d, lift=0.35, hot=0.9, rim=WHITE)), z=-0.12, bevel=0.07, segs=3)
    cx, cy = 0.12, 0.08
    slug = toon("glass_slug", pal(rgb(214, 160, 86), rgb(120, 76, 30), lift=0.4, hot=0.9))
    lump = [(cx + (0.15 + 0.025 * math.sin(k * 2.7)) * math.cos(2 * math.pi * k / 11), cy + (0.15 + 0.025 * math.sin(k * 2.7)) * math.sin(2 * math.pi * k / 11)) for k in range(11)]
    dome("glass_slug", lump, 0.06, 0.06, slug, z=0.14, centre=(cx, cy), bevel=0.01)
    wl = toon("glass_crack", pal(rgb(226, 242, 250), rgb(150, 190, 210), lift=0.2, hot=0.0, rim=WHITE))
    hw, hh, margin = 0.65, 0.75, 0.12
    def room(c, d):
        t = []
        if d.x: t.append(((hw - margin) * (1 if d.x > 0 else -1) - c.x) / d.x)
        if d.y: t.append(((hh - margin) * (1 if d.y > 0 else -1) - c.y) / d.y)
        return min(x for x in t if x > 0)
    # (r15 upload check: six spokes joined by a ring read as a star symbol) seven uneven spokes of different lengths, no
    # closed shape, three short side cracks branching off
    angles = [8, 57, 101, 163, 214, 262, 321]
    lens = [0.62, 0.34, 0.55, 0.28, 0.6, 0.4, 0.5]
    for k, deg in enumerate(angles):
        a = math.radians(deg)
        d = Vector((math.cos(a), math.sin(a))); n = Vector((-d.y, d.x)) * 0.04
        c = Vector((cx, cy)) + d * 0.14
        L = min(lens[k], room(c, d))
        prism("glass_crack%d" % k, [tuple(c - n), tuple(c + d * L), tuple(c + n)], 0.02, wl, z=0.13, bevel=0.0, idof="glass_front")
        if k in (0, 2, 4):
            side = 1 if k != 2 else -1
            q = c + d * (L * 0.55)
            a2 = a + side * math.radians(38)
            d2 = Vector((math.cos(a2), math.sin(a2))); n2 = Vector((-d2.y, d2.x)) * 0.025
            prism("glass_branch%d" % k, [tuple(q - n2), tuple(q + d2 * min(0.17, room(q, d2))), tuple(q + n2)], 0.02, wl, z=0.13, bevel=0.0, idof="glass_front")

def em_duck():
    # a rubber duck with a crown: a boat-shaped body with an upturned tail, a broad bill, a big eye
    yp = pal(rgb(255, 210, 60), rgb(214, 136, 24), lift=0.32, hot=0.88, rim=rgb(255, 244, 190))
    m = toon("duck", yp)
    # (round 6: the tail flicks up now, the eye sits inside the head's outline, the crown is orange-gold, not body yellow)
    path = [(-1.0, 0.24), (-0.88, -0.06), (-0.62, -0.36), (-0.1, -0.5), (0.4, -0.42), (0.66, -0.22), (0.72, -0.08)]
    radii = [(0.0, 0.0), (0.16, 0.22), (0.4, 0.5), (0.52, 0.6), (0.48, 0.56), (0.34, 0.42), (0.0, 0.0)]
    loft("duck_body", path, radii, m, sides=18)
    ball("duck_head", 0.46, m, at=(0.42, 0.44), seg=24, rings=14)
    op = toon("duck_bill", pal(rgb(255, 136, 40), rgb(196, 70, 16), lift=0.35, hot=0.85))
    loft("duck_bill", [(0.74, 0.34), (0.98, 0.32), (1.18, 0.3)], [(0.13, 0.2), (0.12, 0.2), (0.0, 0.0)], op, sides=12)
    ball("duck_eye", 0.12, toon("duck_eyew", pal(WHITE, rgb(190, 196, 210), lift=0.0, hot=0.0)), at=(0.5, 0.56), z=0.36, seg=14, rings=10)
    ball("duck_pupil", 0.07, toon("duck_pupil", pal(rgb(30, 30, 40), rgb(10, 10, 14), lift=0.2, hot=0.6, rim=rgb(120, 120, 140))), at=(0.54, 0.58), z=0.45, seg=12, rings=8)
    loft("duck_wing", [(-0.62, -0.06), (-0.3, -0.22), (0.12, -0.24), (0.28, -0.16)], [(0.0, 0.0), (0.16, 0.1), (0.18, 0.12), (0.0, 0.0)],
         toon("duck_wing", pal(rgb(255, 196, 40), rgb(200, 116, 16), lift=0.32, hot=0.88)), z=0.46, sides=12)
    cm = toon("duck_crown", pal(rgb(255, 150, 30), rgb(160, 70, 10), lift=0.45, hot=0.9))
    prism("duck_band", [(0.12, 0.84), (0.72, 0.84), (0.72, 1.0), (0.12, 1.0)], 0.3, cm, z=0.0)
    for i, x in enumerate((0.18, 0.42, 0.66)):
        prism("duck_cp%d" % i, [(x - 0.1, 0.99), (x + 0.1, 0.99), (x, 1.26 + (0.08 if i == 1 else 0))], 0.24, cm, z=0.0, bevel=0.02)

# (round 8: the joke ladder read as inventory icons) every one sits on the same dark medallion, its rim climbing from
# grey through bronze and silver to gold, so they read as ranks of one ladder
MEDAL_RIM = {"napkin": "grey", "cardboard": "grey", "paperbag": "bronze", "ducttape": "bronze", "sheetmetal": "silver", "glass": "silver", "duck": "gold"}
MEDAL_PAL = {"grey": pal(rgb(104, 106, 116), rgb(50, 50, 58), lift=0.3), "bronze": pal(rgb(208, 118, 58), rgb(104, 46, 16), lift=0.45),
             "silver": pal(rgb(214, 222, 236), rgb(110, 120, 140), lift=0.45), "gold": pal(rgb(252, 198, 38), rgb(150, 94, 8), lift=0.45, hot=0.9)}
MEDAL_ROUGH = {}
MEDAL_STEP = {"napkin": 0, "cardboard": 1, "paperbag": 2, "ducttape": 3, "sheetmetal": 4, "glass": 5, "duck": 6}
def medallion(tier):
    # (round 12 critic: "all seven discs the same; only the rim colour changes") the rim widens, rises and polishes up the
    # ladder (satin and thin at the napkin, a mirror gold bevel at the duck); the face lifts a little each step
    k = MEDAL_STEP[tier]
    R = 1.22
    rw = 0.1 + 0.014 * k
    out = circle(R, 64)
    inner = circle(R - rw, 64)
    nm = "medal_%s_%d" % (MEDAL_RIM[tier], k)
    MEDAL_ROUGH[nm] = 0.5 - 0.065 * k
    ring("medal_rim", out, inner, 0.2 + 0.03 * k, toon(nm, MEDAL_PAL[MEDAL_RIM[tier]]), z=-0.62, bevel=0.03 + 0.008 * k, segs=3)
    face = lerp(rgb(46, 46, 58), rgb(72, 62, 54), k / 6)
    if tier == "glass": face = rgb(120, 140, 152)   # (a lighter disc behind the pane, so the glass reads clear at 32)
    dome("medal_face", inner, 0.18, 0.05, toon("medal_face_" + tier, pal(face, lerp(face, BLACK, 0.55), lift=0.25, hot=0.5)), z=-0.64, centre=(0, 0))

EMBLEMS = {
    "iron": em_iron, "bronze": em_bronze, "silver": em_silver, "gold": em_gold, "platinum": em_platinum,
    "diamond": em_diamond, "master": em_master, "apex": em_apex,
    "napkin": em_napkin, "cardboard": em_cardboard, "paperbag": em_paperbag, "ducttape": em_ducttape,
    "sheetmetal": em_sheetmetal, "glass": em_glass, "duck": em_duck,
}
MAIN = ["iron", "bronze", "silver", "gold", "platinum", "diamond", "master", "apex"]
PARTY = ["napkin", "cardboard", "paperbag", "ducttape", "sheetmetal", "glass", "duck"]
# the tilt: top leans back, turned to the right so a side shows; one camera for each ladder (round 1: the joke ladder's
# angles differed per piece)
# (round 10, the owner: "can the rank things face forward?") straight on to the camera; the thickness shows as lit bevels
# round the front. the box and the tape roll keep a small turn (10-15 degrees) so they still read as a box and a roll
TILT_MAIN = (0, 0)
TILT_PARTY = (0, 0)
TILT_OF = {"cardboard": (-12, 14), "ducttape": (-14, 15), "paperbag": (-4, 8)}
# the footprint grows up each ladder (round 1: winged middle tiers came out smaller than Iron)
def fill(tier):
    # (round 10, main: one frame size for every tier, so a row of them lines up; each fills it the same)
    return 0.92

# ------------------------------------------------------------------ render
def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for d in list(bpy.data.lights): bpy.data.lights.remove(d)
    for me in list(bpy.data.meshes): bpy.data.meshes.remove(me)
    PARTS.clear()
    IDOF.clear()

def setup():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4; sc.cycles.glossy_bounces = 3; sc.cycles.diffuse_bounces = 1; sc.cycles.transparent_max_bounces = 8
    sc.render.film_transparent = True
    sc.render.resolution_x = RES; sc.render.resolution_y = RES; sc.render.resolution_percentage = 100
    try:
        sc.view_settings.view_transform = "AgX"
        for look in ("AgX - Medium High Contrast", "Medium High Contrast", "AgX - High Contrast", "High Contrast"):
            try:
                sc.view_settings.look = look; break
            except Exception:
                pass
    except Exception:
        sc.view_settings.view_transform = "Standard"
    sc.render.dither_intensity = 0.0  # (the ID pass must be exact colours: dither made every pixel a "part line")
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
    if sc.world is None: sc.world = bpy.data.worlds.new("W")
    # the world: dark below, a soft grey above, so polished metal has something to reflect
    w = sc.world; w.use_nodes = True
    N = w.node_tree.nodes; Lk = w.node_tree.links; N.clear()
    o = N.new("ShaderNodeOutputWorld"); bg = N.new("ShaderNodeBackground"); tc = N.new("ShaderNodeTexCoord")
    dot = N.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"; ramp = N.new("ShaderNodeValToRGB")
    dot.inputs[1].default_value = Vector((-0.35, 0.6, 0.72)).normalized()
    Lk.new(tc.outputs["Generated"], dot.inputs[0]); Lk.new(dot.outputs["Value"], ramp.inputs["Fac"])
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.012, 0.012, 0.016, 1)
    ramp.color_ramp.elements[1].position = 0.95; ramp.color_ramp.elements[1].color = (0.3, 0.3, 0.33, 1)
    Lk.new(ramp.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 1.0
    Lk.new(bg.outputs[0], o.inputs["Surface"])

def studio():
    """the lights, in camera space (the camera looks down -Z from +Z): a key from the top left, a fill from the right, a
    rim from behind and above; and long softbox strips, seen only in reflections, so a highlight streaks across metal"""
    def sun(name, rot, energy, color=(1, 1, 1)):
        d = bpy.data.lights.new(name, "SUN"); d.energy = energy; d.color = color; d.angle = math.radians(3)
        o = bpy.data.objects.new(name, d); o.rotation_euler = Euler(rot, "XYZ"); bpy.context.scene.collection.objects.link(o)
    sun("key", (math.radians(-42), math.radians(-38), 0), 6.0)
    sun("fill", (math.radians(-8), math.radians(55), 0), 0.6, (0.9, 0.94, 1.0))
    sun("rim", (math.radians(-140), math.radians(25), 0), 3.0)
    def strip(name, loc, rot, size, strength):
        bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1.0)
        bmesh.ops.scale(bm, vec=Vector((size[0], size[1], 1)), verts=bm.verts)
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(name, me); o.location = loc; o.rotation_euler = Euler(rot, "XYZ")
        mt = bpy.data.materials.new(name); mt.use_nodes = True
        Nn = mt.node_tree.nodes; Nn.clear(); em = Nn.new("ShaderNodeEmission"); ou = Nn.new("ShaderNodeOutputMaterial")
        em.inputs["Strength"].default_value = strength; mt.node_tree.links.new(em.outputs[0], ou.inputs["Surface"])
        me.materials.append(mt)
        o.visible_camera = False; o.visible_shadow = False; o.visible_diffuse = False
        bpy.context.scene.collection.objects.link(o)
    strip("box_key", (-4.5, 5.0, 6.0), (math.radians(-35), math.radians(-30), math.radians(-35)), (6.0, 1.2), 9.0)
    strip("box_top", (0.0, 7.5, 4.0), (math.radians(-62), 0, 0), (9.0, 1.6), 4.0)
    strip("box_low", (5.0, -5.0, 6.0), (math.radians(35), math.radians(30), math.radians(-35)), (6.0, 0.8), 1.6)
    # (close to the face, so the polished faces' blur keeps it a band, not a haze: a wide streak and a thin one)
    strip("sheen", (-0.5, 0.45, 1.5), (0, 0, math.radians(40)), (5.0, 0.15), 3.0)
    strip("sheen2", (-0.28, 0.72, 1.5), (0, 0, math.radians(40)), (5.0, 0.05), 3.0)

def frame(cam, tier):
    """fit the orthographic camera to everything, a margin round it; lower tiers get more margin"""
    bpy.context.view_layer.update()
    inv = cam.matrix_world.inverted()
    dg = bpy.context.evaluated_depsgraph_get()
    xs, ys = [], []
    for o in PARTS:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        for v in me.vertices:
            p = inv @ (o.matrix_world @ v.co)
            xs.append(p.x); ys.append(p.y)
        ev.to_mesh_clear()
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    cam.data.ortho_scale = max(w, h) * 1.12 / fill(tier)
    cam.location = cam.matrix_world @ Vector((cx, cy, 0))

def render(tier):
    global ROOT
    clear()
    ROOT = bpy.data.objects.new("root", None)
    bpy.context.scene.collection.objects.link(ROOT)
    studio()
    if tier in PARTY: medallion(tier)
    EMBLEMS[tier]()
    tx, ty = TILT_OF.get(tier, TILT_MAIN if tier in MAIN else TILT_PARTY)
    ROOT.rotation_euler = Euler((math.radians(tx), math.radians(ty), 0), "XYZ")
    camd = bpy.data.cameras.new("cam"); camd.type = "ORTHO"; camd.clip_start = 0.01; camd.clip_end = 100
    cam = bpy.data.objects.new("cam", camd)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = (0, 0, 20)
    bpy.context.scene.camera = cam
    frame(cam, tier)
    sc = bpy.context.scene
    sc.cycles.samples = 48; sc.cycles.filter_width = 1.2
    sc.render.filepath = os.path.join(OUT, tier + "_shade.png")
    bpy.ops.render.render(write_still=True)
    # (round 12: no ID pass. the critic: Rivals parts its pieces by light and dark, not by drawn lines)
    old = os.path.join(OUT, tier + "_id.png")
    if os.path.exists(old): os.remove(old)
    bpy.data.objects.remove(cam, do_unlink=True)

setup()
for t in EMBLEMS:
    if ONLY and t not in ONLY: continue
    render(t)
    print("RENDERED", t)
