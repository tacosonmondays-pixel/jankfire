# The GROVE foliage kit (the owner's pack, 12 Dec 2026): 17 stylized plants from the vault pack -> one Roblox kit .glb
# plus the hit boxes and tri counts the Studio importer (roblox/studio-tools/GroveKit.luau) reads.
#
# run (headless Blender 5.3):
#   blender -b --factory-startup -P tools/roblox/grove_kit.py -- <pack GLB dir> <out dir> [pack|quiet] [--preview]
# the pack lives in the vault only (Tools/Packs-12dec-grove/unzipped/Grove_Alpine/GLB), never in git.
#
# What it does per plant:
#   - metres -> studs (x3, the web models' scale), ground pivot kept at the origin
#   - colours: the pack's COLOR_0 vertex colours are kept (rbxglb's measured route for scenery: Roblox reads the file's
#     linear number as sRGB, so the sRGB number goes into the linear slot; the MeshPart's Color stays white). tone
#     "quiet" takes the greens a step down (less saturated, a little darker) for the quiet-base look
#   - leaves vs solids: the pack's faces are split per face; welded by position, an OPEN island is a leaf/petal/blade
#     (two-sided, see-through to the back) and a CLOSED island is a core, pot, trunk, berry or flower centre. each plant
#     becomes gv<Plant><n>__leaf and gv<Plant><n>__solid pieces; the importer sets DoubleSided on __leaf
#   - tiny closed balls (berries, flower centres: < 0.2 m and >= 60 tris) are decimated to ~35%; leaflets stay
#   - any piece over 19,500 tris (Roblox's mesh limit is 20k) is cut into chunks by island centre along its long axis
#   - hit boxes: hedges = their cores, pots = the pot footprint to most of the height, shrubs = the cores shrunk a step,
#     trees = the trunk; grass/fern/hosta/daisies none. written in Roblox's frame (studs, pivot at the ground centre)
import bpy, bmesh, sys, os, json, math, colorsys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rbxglb

S = 3.0                 # studs per metre
MAX_TRIS = 19500
SMALL = 0.2 * S         # closed islands smaller than this (bbox diagonal, studs) get decimated
SMALL_RATIO = 0.35

PLANTS = {  # pack file stem -> (kit name, category)
    'Boxwood': ('Boxwood', 'hedge'), 'Corner_Hedge': ('CornerHedge', 'hedge'),
    'Double_Topiary': ('DoubleTopiary', 'pot'), 'Cypress_Pot': ('CypressPot', 'pot'),
    'Round_Privet': ('RoundPrivet', 'shrub'), 'Creeping_Shrub': ('CreepingShrub', 'shrub'),
    'Pink_Hydrangea': ('PinkHydrangea', 'shrub'), 'Winterberry': ('Winterberry', 'shrub'),
    'Old_Oak': ('OldOak', 'tree'), 'Silver_Birch': ('SilverBirch', 'tree'), 'Autumn_Maple': ('AutumnMaple', 'tree'),
    'Mountain_Fir': ('MountainFir', 'tree'), 'Mountain_Fir_Alpine': ('MountainFirAlpine', 'tree'),
    'Fountain_Grass': ('FountainGrass', 'ground'), 'Fern': ('Fern', 'ground'), 'Hosta': ('Hosta', 'ground'),
    'Daisies': ('Daisies', 'ground'),
}


def srgb(c): return rbxglb.srgb(max(0.0, min(1.0, c)))


def is_green(rgb):
    h, s, v = colorsys.rgb_to_hsv(*rgb)
    return 0.17 < h < 0.5 and s > 0.25


def tone_quiet(rgb):
    """one step toward the quiet base (memory less-colourful-look): greens lose ~30% saturation and ~12% value and
       lean a touch toward sage; flowers/berries/maple keep their hue but lose ~20%; bark and pots ~15%"""
    h, s, v = colorsys.rgb_to_hsv(*rgb)
    if 0.14 < h < 0.5 and s > 0.2:      # greens (lime 0.22 .. teal 0.45)
        h = h + (0.29 - h) * 0.25
        s *= 0.70; v *= 0.88
    elif s > 0.45 and v > 0.5:          # flowers, berries, maple, grass plumes
        s *= 0.80; v *= 0.93
    else:                               # bark, pots, white petals
        s *= 0.85
    return colorsys.hsv_to_rgb(h, s, v)


def islands(me):
    """face -> island id, welding corners by position; plus which islands are closed (no boundary edges)"""
    key = {}
    vk = [key.setdefault((round(v.co.x, 4), round(v.co.y, 4), round(v.co.z, 4)), len(key)) for v in me.vertices]
    parent = list(range(len(key)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    for p in me.polygons:
        ks = [vk[i] for i in p.vertices]
        r0 = find(ks[0])
        for k in ks[1:]:
            r = find(k)
            if r != r0: parent[r] = r0
    face_isl = [find(vk[p.vertices[0]]) for p in me.polygons]
    edge_count = {}
    for p in me.polygons:
        ks = [vk[i] for i in p.vertices]
        for a, b in zip(ks, ks[1:] + ks[:1]):
            e = (a, b) if a < b else (b, a)
            edge_count[e] = edge_count.get(e, 0) + 1
    open_isl = set()
    for (a, b), n in edge_count.items():
        if n == 1: open_isl.add(find(a))
    return face_isl, open_isl


def new_obj(name, me):
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def split_faces(src, faces, name):
    """a new object holding only `faces` (polygon indices) of src"""
    bm = bmesh.new(); bm.from_mesh(src.data)
    keep = set(faces)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in keep], context='FACES')
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return new_obj(name, me)


def tris_of(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)


def decimate_small(o):
    """decimate tiny closed islands (berries, flower centres) in place; returns tris saved"""
    me = o.data
    face_isl, open_isl = islands(me)
    box = {}
    for p in me.polygons:
        i = face_isl[p.index]
        for vi in p.vertices:
            c = me.vertices[vi].co
            b = box.setdefault(i, [c.x, c.y, c.z, c.x, c.y, c.z])
            b[0] = min(b[0], c.x); b[1] = min(b[1], c.y); b[2] = min(b[2], c.z)
            b[3] = max(b[3], c.x); b[4] = max(b[4], c.y); b[5] = max(b[5], c.z)
    ntri = {}
    for p in me.polygons: ntri[face_isl[p.index]] = ntri.get(face_isl[p.index], 0) + len(p.vertices) - 2
    small = {i for i, b in box.items() if i not in open_isl and math.dist(b[:3], b[3:]) < SMALL and ntri[i] >= 60}
    sf = [p.index for p in me.polygons if face_isl[p.index] in small]
    if len(sf) < 200: return 0
    before = tris_of(o)
    tiny = split_faces(o, sf, o.name + '_tiny')
    rest = split_faces(o, [p.index for p in me.polygons if face_isl[p.index] not in small], o.name + '_rest')
    m = tiny.modifiers.new('dec', 'DECIMATE'); m.decimate_type = 'COLLAPSE'; m.ratio = SMALL_RATIO
    bpy.context.view_layer.objects.active = tiny
    with bpy.context.temp_override(object=tiny):
        bpy.ops.object.modifier_apply(modifier='dec')
    bpy.ops.object.select_all(action='DESELECT')
    rest.select_set(True); tiny.select_set(True)
    bpy.context.view_layer.objects.active = rest
    bpy.ops.object.join()
    old = o.data
    o.data = rest.data
    bpy.data.objects.remove(rest)
    bpy.data.meshes.remove(old)
    return before - tris_of(o)


def chunk(o, base, kind):
    """cut o into pieces of at most MAX_TRIS by island centre along the longer horizontal axis"""
    n = tris_of(o)
    if n <= MAX_TRIS: return [o]
    k = math.ceil(n / MAX_TRIS)
    me = o.data
    face_isl, _ = islands(me)
    cen, cnt = {}, {}
    for p in me.polygons:
        i = face_isl[p.index]
        c = p.center
        a = cen.setdefault(i, [0.0, 0.0]); a[0] += c.x; a[1] += c.y
        cnt[i] = cnt.get(i, 0) + len(p.vertices) - 2
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]
    ax = 0 if (max(xs) - min(xs)) >= (max(ys) - min(ys)) else 1
    nf = {}
    for p in me.polygons: nf[face_isl[p.index]] = nf.get(face_isl[p.index], 0) + 1
    order = sorted(cen, key=lambda i: cen[i][ax] / nf[i])
    groups, acc, cur = [], 0, []
    for i in order:
        cur.append(i); acc += cnt[i]
        if acc >= n / k and len(groups) < k - 1:
            groups.append(cur); cur, acc = [], 0
    groups.append(cur)
    out = []
    for gi, g in enumerate(groups):
        gs = set(g)
        out.append(split_faces(o, [p.index for p in me.polygons if face_isl[p.index] in gs], '%s_c%d' % (o.name, gi)))
    bpy.data.objects.remove(o)
    return out


def bbox(points):
    xs, ys, zs = zip(*points)
    return [min(xs), min(ys), min(zs), max(xs), max(ys), max(zs)]


def footprint_rects(me, face_isl, isl, cell=0.25):
    """top-down footprint of the given islands' upward faces on a grid (studs), merged greedily into rectangles
       [x0, y0, x1, y1, top]"""
    tris, top = [], 0.0
    for p in me.polygons:
        if face_isl[p.index] not in isl: continue
        vs = [me.vertices[v].co for v in p.vertices]
        top = max(top, max(v.z for v in vs))
        if p.normal.z > 0.05:  # (every face seen from above: top, bevels, upper sides)
            for k in range(1, len(vs) - 1): tris.append((vs[0], vs[k], vs[k + 1]))
    if not tris: return []
    x0 = min(v.x for t in tris for v in t); y0 = min(v.y for t in tris for v in t)
    x1 = max(v.x for t in tris for v in t); y1 = max(v.y for t in tris for v in t)
    nx, ny = max(1, round((x1 - x0) / cell)), max(1, round((y1 - y0) / cell))
    dx, dy = (x1 - x0) / nx, (y1 - y0) / ny

    def inside(px, py, t):
        (ax, ay), (bx, by), (cx, cy) = [(v.x, v.y) for v in t]
        d1 = (px - bx) * (ay - by) - (ax - bx) * (py - by)
        d2 = (px - cx) * (by - cy) - (bx - cx) * (py - cy)
        d3 = (px - ax) * (cy - ay) - (cx - ax) * (py - ay)
        return not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0))
    grid = [[any(inside(x0 + (i + 0.5) * dx, y0 + (j + 0.5) * dy, t) for t in tris) for i in range(nx)] for j in range(ny)]
    # largest empty-free rectangle first, again and again, until what is left is small (an L = two boxes)
    total = sum(map(sum, grid))
    rects = []
    while True:
        best, hist = None, [0] * nx
        for j in range(ny):
            hist = [hist[i] + 1 if grid[j][i] else 0 for i in range(nx)]
            stack = []
            for i in range(nx + 1):
                hh = hist[i] if i < nx else 0
                start = i
                while stack and stack[-1][1] >= hh:
                    st, sh = stack.pop()
                    if best is None or sh * (i - st) > best[0]: best = (sh * (i - st), st, j - sh + 1, i, j + 1)
                    start = st
                stack.append((start, hh))
        if not best or best[0] < max(6, 0.08 * total): break
        _, i0, j0, i1, j1 = best
        for jj in range(j0, j1):
            for ii in range(i0, i1): grid[jj][ii] = False
        rects.append([x0 + i0 * dx, y0 + j0 * dy, x0 + i1 * dx, y0 + j1 * dy, top])
    return rects


def hit_boxes(src, cat, face_isl, open_isl, col_of_face):
    """hit boxes in Blender studs [x0,y0,z0,x1,y1,z1]"""
    me = src.data
    isl_pts, isl_green = {}, {}
    for p in me.polygons:
        i = face_isl[p.index]
        if i in open_isl: continue
        isl_pts.setdefault(i, []).extend(me.vertices[v].co.copy() for v in p.vertices)
        g = isl_green.setdefault(i, [0, 0]); g[0] += is_green(col_of_face[p.index]); g[1] += 1
    closed = {i: bbox(pts) for i, pts in isl_pts.items()}
    green = {i for i, g in isl_green.items() if g[0] * 2 > g[1]}
    allb = bbox([v.co for v in me.vertices])
    height = allb[5]
    out = []
    if cat == 'hedge':
        cores = [i for i, b in closed.items() if i in green and (b[3] - b[0]) > 0.5 * S]
        for r in footprint_rects(me, face_isl, set(cores)):
            out.append([r[0] - 0.08 * S, r[1] - 0.08 * S, 0.0, r[2] + 0.08 * S, r[3] + 0.08 * S, r[4]])
    elif cat == 'pot':
        pots = [b for i, b in closed.items() if i not in green and b[5] < 0.5 * S and (b[3] - b[0]) > 0.6 * S]
        b = max(pots, key=lambda b: b[3] - b[0])
        out.append([b[0], b[1], 0.0, b[3], b[4], height * 0.85])
    elif cat == 'shrub':
        cores = [b for i, b in closed.items() if i in green and (b[3] - b[0]) > 0.3 * S]
        u = bbox([(b[0], b[1], b[2]) for b in cores] + [(b[3], b[4], b[5]) for b in cores])
        sx, sy = (u[3] - u[0]) * 0.12, (u[4] - u[1]) * 0.12
        out.append([u[0] + sx, u[1] + sy, 0.0, u[3] - sx, u[4] - sy, u[5] * 0.9])
    elif cat == 'tree':
        trunk = [i for i, b in closed.items() if i not in green and (b[5] - b[2]) > 0.5 * S and b[2] < 0.15 * S]
        pts = [c for i in trunk for c in isl_pts[i] if 0.6 * S < c.z < 1.4 * S] \
            or [c for i in trunk for c in isl_pts[i] if c.z < 1.4 * S]  # (a plain cone trunk has no middle rings)
        b = bbox(pts)
        cx, cy = (b[0] + b[3]) / 2, (b[1] + b[4]) / 2
        hx, hy = max((b[3] - b[0]) / 2, 0.15 * S), max((b[4] - b[1]) / 2, 0.15 * S)
        canopy = min((cb[2] for i, cb in closed.items() if i in green), default=height * 0.5)
        top = max(canopy, 0.45 * height) if cat == 'tree' else canopy
        out.append([cx - hx, cy - hy, 0.0, cx + hx, cy + hy, top])
    return out, allb


def to_roblox_box(b):
    """Blender studs box -> Roblox (centre, size) after rbxglb's pre-turn: Blender (x,y,z) lands at Roblox (x, z, -y)"""
    cx, cy, cz = (b[0] + b[3]) / 2, (b[1] + b[4]) / 2, (b[2] + b[5]) / 2
    return [round(cx, 3), round(cz, 3), round(-cy, 3)], [round(b[3] - b[0], 3), round(b[5] - b[2], 3), round(b[4] - b[1], 3)]


def build_plant(path, stem, tone):
    name, cat = PLANTS[stem]
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    src = [o for o in new if o.type == 'MESH'][0]
    for o in new:
        if o is not src: bpy.data.objects.remove(o)
    src.parent = None
    bpy.ops.object.select_all(action='DESELECT'); src.select_set(True); bpy.context.view_layer.objects.active = src
    src.scale = (S, S, S)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    me = src.data
    me.materials.clear()
    ca = me.color_attributes['Color']
    # colours: sRGB number into the linear slot, toned if asked; per corner
    vals = []
    for li in range(len(me.loops)):
        c = ca.data[li].color
        rgb = (srgb(c[0]), srgb(c[1]), srgb(c[2]))
        if tone == 'quiet': rgb = tone_quiet(rgb)
        vals.append(rgb)
    col_of_face = [vals[p.loop_indices[0]] for p in me.polygons]
    fc = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    for li, rgb in enumerate(vals): fc.data[li].color = (rgb[0], rgb[1], rgb[2], 1.0)
    me.color_attributes.remove(me.color_attributes['Color'])
    me.color_attributes.active_color = me.color_attributes['Col']
    face_isl, open_isl = islands(me)
    hits, allb = hit_boxes(src, cat, face_isl, open_isl, col_of_face)
    leaf_f = [p.index for p in me.polygons if face_isl[p.index] in open_isl]
    solid_f = [p.index for p in me.polygons if face_isl[p.index] not in open_isl]
    pieces, saved = [], 0
    for kind, faces in (('leaf', leaf_f), ('solid', solid_f)):
        if not faces: continue
        o = split_faces(src, faces, 'gv%s_%s' % (name, kind))
        if kind == 'solid': saved += decimate_small(o)
        pieces += [(kind, p) for p in chunk(o, name, kind)]
    tris_in = tris_of(src)
    bpy.data.objects.remove(src)
    named = []
    for n, (kind, o) in enumerate(pieces, 1):
        nm = 'gv%s%d__%s' % (name, n, kind)
        o.name = nm; o.data.name = nm
        o.data.color_attributes.active_color = o.data.color_attributes['Col']
        for p in o.data.polygons: p.use_smooth = False
        named.append((nm, kind, tris_of(o)))
    info = dict(name='gv' + name, pack=stem, cat=cat, tris_pack=tris_in, tris=sum(t for _, _, t in named), saved=saved,
                pieces=[dict(name=nm, kind=k, tris=t) for nm, k, t in named],
                size=[round(allb[3] - allb[0], 2), round(allb[5] - allb[2], 2), round(allb[4] - allb[1], 2)],
                hits=[dict(zip(('c', 's'), to_roblox_box(b))) for b in hits])
    return info, [o for _, o in pieces]


def main():
    argv = sys.argv[sys.argv.index('--') + 1:]
    glbdir, out = argv[0], argv[1]
    tone = argv[2] if len(argv) > 2 and not argv[2].startswith('--') else 'pack'
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    kit, objs = [], []
    for stem in PLANTS:
        info, os_ = build_plant(os.path.join(glbdir, stem + '.glb'), stem, tone)
        kit.append(info); objs += os_
        print('GROVE', info['name'], info['tris_pack'], '->', info['tris'], [p['tris'] for p in info['pieces']], 'hits', len(info['hits']))
    if '--preview' in argv:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'grove_%s_preview.blend' % tone))
    rbxglb.turn_for_roblox(objs)
    path = os.path.join(out, 'grove_%s.glb' % tone)
    # (Blender 5.3: export_vertex_color 'ACTIVE' writes nothing for a mesh with no material and no render colour;
    #  'NAME' does. rbxglb.export_glb uses ACTIVE, so export here)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=False, export_apply=True,
                              export_animations=False, export_yup=True, export_vertex_color='NAME',
                              export_vertex_color_name='Col', export_all_vertex_colors=False)
    size = os.path.getsize(path)
    json.dump(dict(tone=tone, glb=os.path.basename(path), bytes=size, plants=kit), open(os.path.join(out, 'grove_%s.json' % tone), 'w'), indent=1)
    print('GROVE wrote', path, size, 'bytes,', sum(p['tris'] for p in kit), 'tris in', sum(len(p['pieces']) for p in kit), 'pieces')


main()
