# First-person audit of the live kit guns (owner, 11 Dec 2026: "something about some of these gun models dont look very
# good.." / "Can you merge parts to make a solid gun?"). Renders each live model (roblox/assets/weapons-kit/w_<key>.glb,
# the uploaded file, turned back from rbxglb.PRE_TURN) exactly where the game holds it at rest:
#   camera * (vm.p + shift) * Euler(vm.r + tilt), the file's metres times vm.s * holds._size * look scale
# (the same maths as hold_screen.py / Viewmodel.luau), a skin's `near` shrink applied, at the game's default vertical FOV
# of 80 on a 16:9 screen. No hands (they're the avatar's own). Also prints, per model, what "stacked pieces" looks like
# in numbers:
#   pieces   the file's pieces (one per node + colour)
#   islands  loose solids (every box, tube and plate that only touches the next one)
#   axis     the share of the surface facing straight along x, y or z (a box gun is near 1.0)
#   facets   metres of hard edges turning 8-40 degrees between flat faces: round things made of few flat sides
#   blender -b --factory-startup -P tools/roblox/fp_audit.py -- <out_dir> [--fov 80] [--size 960x540] [--samples 16]
#           [--file <glb> --as <key>] [key ...]          (key = id or id@skin; out: <out_dir>/<key>.png + audit.json)
#           [--views]   (also <key>_q.png, a three-quarter, <key>_side.png, flat from the left, <key>_low.png, from below)
#           [--ads]     (12 Dec 2026, the owner: "some of the aimdown signs on the base guns like the smg are hard to see
#                       through": the AIMED view instead, as Viewmodel.adsPos places it: the aim line on the screen's centre,
#                       no turn, 0.17 m + aimZ from the eye pushed back by the zoom, the camera at fov / zoom, the weapon's and
#                       the skin's ads.hide pieces left out; out: <key>_ads.png)
#           [--aimz V]  (the aimed view at this aimZ instead of holds.json's: to fit one before writing it)
#           [--ids]     (each piece flat in its own colour, no light, the colours printed as 'IDS key piece r g b': to tell
#                       which piece is where, e.g. what hides a front post; out: <key>[_ads]_ids.png)
import bpy, bmesh, sys, os, json, math
from mathutils import Matrix, Vector, Euler
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from holds_lib import read_vm
import rbxglb

argv = sys.argv[sys.argv.index('--') + 1:]
out_dir = argv[0]; rest = argv[1:]
fov, W, H, SAMPLES, files = 80.0, 960, 540, 16, {}
def opt(name, conv):
    global rest
    if name in rest:
        i = rest.index(name); v = conv(rest[i + 1]); del rest[i:i + 2]; return v
v = opt('--fov', float); fov = v if v else fov
v = opt('--size', str)
if v: W, H = [int(x) for x in v.split('x')]
v = opt('--samples', int); SAMPLES = v if v else SAMPLES
while '--file' in rest:
    i = rest.index('--file'); f = rest[i + 1]; key = rest[i + 3]; del rest[i:i + 4]; files[key] = f
if '--aimz' in rest: i = rest.index('--aimz'); del rest[i:i + 2]
keys = [k for k in rest if not k.startswith('--')] + list(files)
os.makedirs(out_dir, exist_ok=True)

VM = read_vm()
HOLDS = json.load(open(os.path.join(HERE, 'holds.json'), encoding='utf-8'))
C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # the weapon / camera frame -> Blender


def row_of(wid):
    row = dict(HOLDS.get(wid, {}))
    if row.get('looks'): row.update(row['looks'][row.get('use', 'combined')])
    return row


def hold(key):
    """the file frame (metres) -> camera space (metres, x right, y up, -z ahead), as Blender matrices"""
    wid = key.split('@')[0]
    p, r, s = VM.get(wid, ([0.2, -0.2, -0.38], [0, 0.04, 0], 0.7))
    row = row_of(wid)
    k = s * HOLDS.get('_size', 1) * row.get('scale', 1)
    sh = row.get('shift') or [0, 0, 0]
    tl = row.get('tilt') or [0, 0, 0]
    rr = [r[i] + math.radians(tl[i]) for i in range(3)]
    R = Matrix.Rotation(rr[0], 4, 'X') @ Matrix.Rotation(rr[1], 4, 'Y') @ Matrix.Rotation(rr[2], 4, 'Z')
    return C @ (Matrix.Translation(Vector([p[i] + sh[i] for i in range(3)])) @ R @ Matrix.Scale(k, 4)) @ C.inverted()


def near_of(key):
    if '@' not in key: return None
    wid, skin = key.split('@', 1)
    return ((HOLDS.get(wid, {}).get('ads') or {}).get('skins') or {}).get(skin, {}).get('near')


ADS = '--ads' in sys.argv


def ads_of(key):
    """(sight file point or None, zoom) from Weapons.luau, the aim row (holds ads + the skin's own) and the hidden
       piece prefixes, for the aimed view"""
    import re
    wid, skin = (key.split('@') + [None])[:2]
    src = open(os.path.join(ROOT, 'roblox/src/shared/Weapons.luau'), encoding='utf-8').read()
    ids = [(m.start(), m.group(1)) for m in re.finditer(r'\bid = "(\w+)"', src)]
    sight, zoom = None, 1.0
    for i, (at, w) in enumerate(ids):
        if w != wid: continue
        body = src[at:ids[i + 1][0] if i + 1 < len(ids) else len(src)]
        z = re.search(r'ads = \{ zoom = ([\d.]+)', body)
        sg = re.search(r'sight = Vector3\.new\(([^)]*)\)', body)
        if z: zoom = float(z.group(1))
        if sg: sight = [float(x) for x in sg.group(1).split(',')]
    a = HOLDS.get(wid, {}).get('ads') or {}
    sk = (a.get('skins') or {}).get(skin, {}) if skin else {}
    sight = sk.get('sight') or a.get('sight') or sight
    hide = list(a.get('hide') or []) + list(sk.get('hide') or [])
    az = sk.get('aimZ', a.get('aimZ', 0))
    if '--aimz' in sys.argv: az = float(sys.argv[sys.argv.index('--aimz') + 1])  # (try an aimZ before writing it)
    return sight, zoom, az, hide


def ads_hold(key):
    """the file frame (metres) -> camera space aimed (Viewmodel.adsPos: no turn, the sight on the centre line)"""
    wid = key.split('@')[0]
    p, r, s = VM.get(wid, ([0.2, -0.2, -0.38], [0, 0.04, 0], 0.7))
    row = row_of(wid)
    k = s * HOLDS.get('_size', 1) * row.get('scale', 1)
    sight, zoom, az, _ = ads_of(key)
    f = fov / zoom
    back = (0.17 + az) * math.tan(math.radians(fov) / 2) / math.tan(math.radians(f) / 2)
    if sight: pos = Vector((0, -sight[1] * k, -back - sight[2] * k))
    else: pos = Vector((0.06, min(-0.1, -0.03 - 0.1479 * k), -back - 0.13))
    return C @ (Matrix.Translation(pos) @ Matrix.Scale(k, 4)) @ C.inverted(), f


def hidden(name, hide):
    """the game's match (Viewmodel): a piece whose name is the prefix, or the prefix and an underscore on"""
    n = name.split('.')[0].lower()  # (the game lowers both sides: holds.json writes _wzn__, the files _wzN__)
    return any(n == h.lower() or n.startswith(h.lower() + '_') for h in hide)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.view_settings.view_transform = 'Standard'
    wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True
    bg = wd.node_tree.nodes['Background']
    bg.inputs[0].default_value = (0.62, 0.66, 0.74, 1); bg.inputs[1].default_value = 0.6
    d = bpy.data.lights.new('sun', 'SUN'); d.energy = 3.0; d.angle = 0.2
    o = bpy.data.objects.new('sun', d); o.rotation_euler = Euler((math.radians(35), 0, math.radians(20)))
    sc.collection.objects.link(o)
    cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam)
    cam.rotation_euler = Euler((math.radians(90), 0, 0))          # looking along Blender +y (the camera's -z)
    cd.sensor_fit = 'VERTICAL'; cd.angle_y = math.radians(fov); cd.clip_start = 0.01; cd.clip_end = 50
    sc.camera = cam
    return sc


REPORT = None


def paint_from_report(objs, key):
    """a live model painted the way the game paints it (Studio's WeaponImport reads each piece's look from
       export_report.json): its colour, metal and roughness on a plain material, so nothing the file carries for the web
       (vertex colours on the fused pieces import black in Blender) shows here"""
    global REPORT
    if REPORT is None:
        REPORT = json.load(open(os.path.join(ROOT, 'roblox', 'assets', 'weapons-kit', 'export_report.json'), encoding='utf-8'))
    looks = {p['name']: p['look'] for p in (REPORT.get('w_' + key) or {}).get('pieces', [])}
    for o in objs:
        lk = looks.get('__'.join(o.name.split('.')[0].split('__')[:2]))    # (the upload name adds __<paint>)
        if not lk: continue
        h = lk['color']
        rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        rgb = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
        mat = bpy.data.materials.new('p_' + o.name); mat.use_nodes = True
        b = mat.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (*rgb, 1)
        b.inputs['Metallic'].default_value = lk.get('metal', 0.0); b.inputs['Roughness'].default_value = lk.get('rough', 0.75)
        if lk.get('alpha', 1.0) < 1: b.inputs['Alpha'].default_value = lk['alpha']
        o.data.materials.clear(); o.data.materials.append(mat)


def views(sc, objs, key):
    """--views: <key>_q.png (three-quarter from the front left, above: the loadout's look) and <key>_side.png (flat on
       from the left, orthographic: the silhouette the player knows) and <key>_low.png (from below at the front right:
       where the underside parts join), the model as it sits in its file"""
    lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
    mid, size = (lo + hi) / 2, max(hi - lo)
    cam0 = sc.camera
    cd = bpy.data.cameras.new('v'); cam = bpy.data.objects.new('v', cd); sc.collection.objects.link(cam)
    sc.camera = cam
    for tag, d, ortho in (('q', Vector((-0.78, 0.5, 0.38)), False), ('side', Vector((-1, 0, 0)), True),
                          ('low', Vector((0.7, 0.55, -0.45)), False)):     # (from below, front right: how parts join)
        d = d.normalized()
        cd.type = 'ORTHO' if ortho else 'PERSP'
        ext = hi - lo
        if ortho: cd.ortho_scale = max(ext.y, ext.z * W / H) * 1.12     # (the gun's length runs along Blender y)
        else: cd.angle = math.radians(28)
        cam.location = mid + d * (size * 2.9)
        cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(out_dir, '%s_%s.png' % (key, tag))
        bpy.ops.render.render(write_still=True)
    sc.camera = cam0
    bpy.data.objects.remove(cam, do_unlink=True)


def metrics(objs):
    """pieces, loose islands, axis-facing share, metres of facet edges (8-40 degree turns between flat faces)"""
    islands, area, axis, facet = 0, 0.0, 0.0, 0.0
    for o in objs:
        bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bm.normal_update()
        seen = set()
        for f in bm.faces:
            if f.index in seen: continue
            islands += 1
            stack = [f]; seen.add(f.index)
            while stack:
                x = stack.pop()
                for e in x.edges:
                    for y in e.link_faces:
                        if y.index not in seen: seen.add(y.index); stack.append(y)
        sharp = set()
        for e in bm.edges:
            if len(e.link_faces) == 2:
                a = math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0))
                if 8 <= a <= 40: facet += e.calc_length()
        for f in bm.faces:
            ar = f.calc_area(); area += ar
            n = f.normal
            if max(abs(n.x), abs(n.y), abs(n.z)) > 0.996: axis += ar
        bm.free()
    return {'pieces': len(objs), 'islands': islands, 'axis': round(axis / max(area, 1e-9), 3), 'facets': round(facet, 2)}


results = {}
rp = os.path.join(out_dir, 'audit.json')
if os.path.exists(rp): results = json.load(open(rp))
for key in keys:
    f = files.get(key) or os.path.join(ROOT, 'roblox', 'assets', 'weapons-kit', 'w_%s.glb' % key)
    if not os.path.exists(f): print('NO FILE', key); continue
    sc = reset()
    bpy.ops.import_scene.gltf(filepath=f)
    objs = [o for o in sc.objects if o.type == 'MESH']
    turned = key not in files or '--turned' in f
    unturn = Matrix.Rotation(-rbxglb.PRE_TURN, 4, 'Z') if turned else Matrix.Identity(4)
    for o in objs:
        o.matrix_world = unturn @ o.matrix_world
    bpy.context.view_layer.update()
    if key not in files: paint_from_report(objs, key)
    m = metrics(objs)                   # (in the file frame, metres)
    if '--views' in sys.argv: views(sc, objs, key)
    near = near_of(key)
    if near:
        piv = C @ Vector(near['pivot'])
        shrink = Matrix.Translation(piv) @ Matrix.Scale(near['scale'], 4) @ Matrix.Translation(-piv)
        for o in objs:
            if any(o.name.startswith(pfx) for pfx in near['pieces']): o.matrix_world = shrink @ o.matrix_world
    if ADS:
        M, f = ads_hold(key)
        sc.camera.data.angle_y = math.radians(f)
        sc.render.film_transparent = True  # (the alpha is the exact cover mask; lay it over any sky to look)
        hide = ads_of(key)[3]
        for o in objs:
            if hidden(o.name, hide): o.hide_render = True
    else:
        M = hold(key)
    for o in objs: o.matrix_world = M @ o.matrix_world
    if ADS:  # the nearest visible point (metres in front of the eye): Roblox clips at 0.1 studs = 0.033 m
        cam_inv = sc.camera.matrix_world.inverted(); best = (9e9, '')
        for o in objs:
            if o.hide_render or o.type != 'MESH': continue
            mw = cam_inv @ o.matrix_world
            for v in o.data.vertices:
                d = -(mw @ v.co).z
                if d < best[0]: best = (d, o.name.split('.')[0])
        print('NEAR %s %.4f %s%s' % (key, best[0], best[1], '   << CLIPS (under 0.033 m)' if best[0] < 0.034 else ''))
    if '--ids' in sys.argv:
        sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.render.filter_size = 0.01
        sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0
        for i, o in enumerate(sorted(objs, key=lambda o: o.name)):
            c = ((i * 0.618034) % 1.0)
            import colorsys
            rgb = colorsys.hsv_to_rgb(c, 0.85 if i % 2 else 0.55, 1.0 if (i // 2) % 2 else 0.7)
            mt = bpy.data.materials.new('id%d' % i); mt.use_nodes = True
            nt = mt.node_tree; nt.nodes.clear()
            em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = rgb + (1,)
            out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], out.inputs[0])
            o.data.materials.clear(); o.data.materials.append(mt)
            print('IDS', key, o.name.split('.')[0], ' '.join(str(round(v * 255)) for v in rgb))
    sc.render.filepath = os.path.join(out_dir, key + ('_ads' if ADS else '') + ('_ids' if '--ids' in sys.argv else '') + '.png')
    bpy.ops.render.render(write_still=True)
    results[key] = m
    print('AUDIT', key, json.dumps(m))
with open(rp, 'w') as fh: json.dump(results, fh, indent=1)
