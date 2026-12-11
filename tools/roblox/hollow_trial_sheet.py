# HOLLOWFRAME part trial sheets: renders GLB takes flat grey, side by side, the way the critics judge them.
#   blender -b --factory-startup -P tools/roblox/hollow_trial_sheet.py -- <config.json>
# config: {"out": dir, "res": front/back render size in pixels (520), "fit": studs (each take is scaled so its largest size equals this; an item's own "fit"
#          wins; null keeps the file's scale),
#          "items": [{"label": str, "glb": path, "rot": [x, y, z] degrees (optional)}]}
# Every take faces Blender +Y after "rot" (the r7 machine's front). Renders per item into <out>/<index>_<view>.png:
#   front34, back34 (the game side: behind-right, a little above), sil_front, sil_side (black on white),
#   game (behind-right at the game camera's real size: 17.9 px per stud, from HollowDrive's 80-degree view of a
#   23-stud machine 1.3 heights back). Item flags: "keep_materials" renders the file's own paint, "persp" adds
#   <index>_gameview.png from the real game camera (1600x900, 80-degree vertical view).
import bpy, json, math, os, sys
from mathutils import Vector, Matrix

CFG = json.load(open(sys.argv[sys.argv.index('--') + 1]))
OUT = CFG['out']
os.makedirs(OUT, exist_ok=True)
PX_PER_STUD = 17.9


def lin(c):
    return tuple(((v / 255.0 + 0.055) / 1.055) ** 2.4 if v / 255.0 > 0.04045 else v / 255.0 / 12.92 for v in c) + (1,)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 24
    sc.cycles.use_denoising = True
    sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    return sc


def grey_mat():
    m = bpy.data.materials.new('grey'); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin((150, 152, 156))
    b.inputs['Roughness'].default_value = 0.55
    return m


def black_mat():
    m = bpy.data.materials.new('black'); m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (0, 0, 0, 1)
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0])
    return m


def load(item, fit):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=item['glb'])
    obs = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    root = bpy.data.objects.new('root', None); bpy.context.scene.collection.objects.link(root)
    for o in bpy.data.objects:
        if o not in before and o.parent is None and o is not root: o.parent = root
    r = item.get('rot', [0, 0, 0])
    root.rotation_euler = [math.radians(a) for a in r]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in obs for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    fit = item.get('fit', fit)
    k = 1.0 if not fit else fit / max(hi - lo)   # no fit: keep the file's own scale (studs)
    ctr = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    root.matrix_world = Matrix.Scale(k, 4) @ Matrix.Translation(-ctr) @ root.matrix_world
    bpy.context.view_layer.update()
    tris = 0
    for o in obs:
        o.data.calc_loop_triangles(); tris += len(o.data.loop_triangles)
    return obs, (hi - lo) * k, tris


def lights(size):
    def light(name, kind, loc, energy, sz=10):
        ld = bpy.data.lights.new(name, kind); ld.energy = energy
        if kind == 'AREA': ld.size = sz
        if kind == 'SUN': ld.angle = math.radians(4)
        lo = bpy.data.objects.new(name, ld); bpy.context.scene.collection.objects.link(lo)
        lo.location = loc
        lo.rotation_euler = (Vector((0, 0, size[2] * 0.55)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    d = max(size) * 2.2
    light('sun', 'SUN', (-d, d, d * 1.4), 3.2)
    light('fill', 'AREA', (d, d * 0.6, d * 0.5), 260 * d * d / 25, d)
    light('back', 'AREA', (d * 0.3, -d, d * 0.9), 300 * d * d / 25, d)


def shoot(name, direction, size, res, ortho_scale=None, elev=0.0):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    cd = bpy.data.cameras.new(name); cd.type = 'ORTHO'
    ctr = Vector((0, 0, size[2] / 2))
    dvec = Vector(direction).normalized()
    cd.ortho_scale = ortho_scale or max(size) * 1.18
    co = bpy.data.objects.new(name, cd); sc.collection.objects.link(co)
    co.location = ctr + dvec * (max(size) * 4 + 50)
    co.rotation_euler = (-dvec).to_track_quat('-Z', 'Y').to_euler()
    cd.clip_end = max(size) * 10 + 200
    sc.camera = co
    sc.render.filepath = os.path.join(OUT, name + '.png')
    bpy.ops.render.render(write_still=True)


report = []
for i, item in enumerate(CFG['items']):
    sc = reset()
    bg = sc.world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.42, 0.44, 0.47, 1); bg.inputs['Strength'].default_value = 0.6
    obs, size, tris = load(item, item.get('fit', CFG.get('fit')))
    if not item.get('keep_materials'):
        g = grey_mat()
        for o in obs:
            o.data.materials.clear(); o.data.materials.append(g)
            for p in o.data.polygons: p.use_smooth = True
    lights(size)
    p = '%02d_' % i
    if item.get('persp'):
        # the real game camera (HollowDrive): 80-degree vertical view from 1.3 heights behind, 0.34 heights right,
        # at 0.98 heights up, looking straight ahead (front is +Y here)
        h = size[2]
        sc.render.resolution_x, sc.render.resolution_y = 1600, 900
        cd = bpy.data.cameras.new('gp'); cd.sensor_fit = 'VERTICAL'; cd.angle_y = math.radians(80)
        co = bpy.data.objects.new('gp', cd); sc.collection.objects.link(co)
        co.location = (0.34 * h, -1.3 * h, 0.98 * h)
        co.rotation_euler = Vector((0, 1, 0)).to_track_quat('-Z', 'Y').to_euler()
        sc.camera = co
        sc.render.filepath = os.path.join(OUT, p + 'gameview.png')
        bpy.ops.render.render(write_still=True)
    R = CFG.get('res', 520)
    shoot(p + 'front34', (-0.62, 0.78, 0.22), size, (R, R))
    shoot(p + 'back34', (0.27, -0.96, 0.16), size, (R, R))
    gw = int(max(size) * 1.18 * PX_PER_STUD) + 2
    shoot(p + 'game', (0.25, -0.97, 0.1), size, (gw, gw), ortho_scale=gw / PX_PER_STUD)
    bg.inputs['Color'].default_value = (1, 1, 1, 1); bg.inputs['Strength'].default_value = 1.0
    b = black_mat()
    for o in obs:
        o.data.materials.clear(); o.data.materials.append(b)
    sc.cycles.samples = 8; sc.cycles.use_denoising = False
    shoot(p + 'sil_front', (0, 1, 0), size, (260, 260))
    shoot(p + 'sil_side', (1, 0, 0), size, (260, 260))
    report.append({'label': item['label'], 'tris': tris, 'size': [round(v, 2) for v in size]})

json.dump(report, open(os.path.join(OUT, 'report.json'), 'w'), indent=1)
