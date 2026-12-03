# Prop audit renders (3 Dec 2026, the owner: "have agents rate the props and assets and fix what needs to be fixed"):
# every model in one or more kit .glb files rendered ALONE, framed to its own size, from the front three-quarter
# (and optionally from behind), one PNG per model named after it, for critic sheets. Kit pieces are named
# "<model><n>__<kind>_<hex>" (arenakit / structkit / chunky), so a model is every piece sharing the prefix.
# run: blender -b --factory-startup -P tools/roblox/kit_sheet.py -- <out_dir> <kit.glb> [<kit2.glb> ...] [--back] [--only=a,b] [--raw] [--below=ceiling,models]
import bpy, sys, os, re, math
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rbxglb

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]
GLBS = [a for a in argv[1:] if not a.startswith('--')]
BACK = '--back' in argv
ONLY = ([a.split('=', 1)[1].split(',') for a in argv if a.startswith('--only=')] or [None])[0]
BELOW = ([a.split('=', 1)[1].split(',') for a in argv if a.startswith('--below=')] or [[]])[0]
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
groups = {}
# the export turned every kit for Roblox (about the up axis); undo it so the fronts face -Y again
# (--raw: kits written straight by chunky.flush, e.g. hub_models' hb_ pieces, were never turned: leave them as they are)
UNDO = Matrix.Identity(4) if '--raw' in sys.argv else Matrix.Rotation(-rbxglb.PRE_TURN, 4, 'Z')
for g in GLBS:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=g)
    for o in [o for o in bpy.data.objects if o not in before]:
        if o.type != 'MESH': continue
        mw = o.matrix_world.copy(); o.parent = None
        o.data.transform(UNDO @ mw); o.matrix_world = Matrix.Identity(4)
        m = re.match(r'^(.*?)\d+__', o.name)
        name = m.group(1) if m else re.sub(r'\.\d+$', '', o.name)
        if ONLY and name not in ONLY: continue
        groups.setdefault(name, []).append(o)
    for o in [o for o in bpy.data.objects if o not in before and o.type != 'MESH']:
        bpy.data.objects.remove(o, do_unlink=True)
for o in bpy.data.objects:
    if o.type == 'MESH' and not any(o in v for v in groups.values()): o.hide_render = True

sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_shadows = True; sh.shadow_intensity = 0.45
sh.show_cavity = '--plain' not in argv; sh.cavity_type = 'BOTH'; sh.show_specular_highlight = True
if '--plain' in argv: sh.show_shadows = False      # (--plain: no shadows or cavity, to tell a model fault from a render one)
sc.display.shadow_shift = 0.1
sc.render.resolution_x, sc.render.resolution_y = 640, 480
sc.render.film_transparent = False
w = bpy.data.worlds.new('w'); sc.world = w; w.color = (0.55, 0.57, 0.6)
sh.background_type = 'WORLD'
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 50

# a floor under each model (a grey slab at its foot) so floating or sunk pieces show
fme = bpy.data.meshes.new('floor')
fme.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)])
floor = bpy.data.objects.new('floor', fme); sc.collection.objects.link(floor)
fm = bpy.data.materials.new('floor'); fm.diffuse_color = (0.42, 0.42, 0.44, 1); fme.materials.append(fm)
for ob in bpy.data.objects:
    if ob.type == 'MESH' and ob is not floor:
        for m in ob.data.materials:
            if m and m.use_nodes:
                b = m.node_tree.nodes.get('Principled BSDF')
                if b: m.diffuse_color = b.inputs['Base Color'].default_value[:]

names = sorted(groups)
print('MODELS %d: %s' % (len(names), ', '.join(names)))
fname, low = {}, {}
for name in names:                     # (Windows file names ignore case: ht_doors and ht_doorS would overwrite)
    k = name.lower(); low[k] = low.get(k, 0) + 1
    fname[name] = name if low[k] == 1 else '%s~%d' % (name, low[k])
for name in names:
    objs = groups[name]
    for o in bpy.data.objects:
        if o.type == 'MESH' and o is not floor: o.hide_render = o not in objs
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    c = (lo + hi) / 2; size = hi - lo; r = max(size.length / 2, 0.5)
    fs = max(size.x, size.y) * 1.6 + 4
    floor.scale = (fs / 2, fs / 2, 1); floor.location = (c.x, c.y, 0.0 if lo.z > -0.5 else lo.z)
    floor.hide_render = '--no-floor' in argv or name in BELOW
    up = -1.3 if name in BELOW else 1.0                      # (ceiling pieces: shot from below, the way players see them)
    views = [('', Vector((0.62, -1.0, 0.55 * up)))] + ([('_back', Vector((-0.62, 1.0, 0.5 * up)))] if BACK else [])
    for suf, d in views:
        d = d.normalized()
        dist = r / math.tan(math.radians(14.5)) * 1.05      # (14.5: inside the 4:3 frame's vertical half-angle, so tall pieces are not cropped)
        cam.location = c + d * dist
        cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
        cam.data.clip_end = dist * 4
        sc.render.filepath = os.path.join(OUT, fname[name] + suf + '.png')
        bpy.ops.render.render(write_still=True)
    print('SHOT %s %.1f x %.1f x %.1f (y %.2f..%.2f)' % (name, size.x, size.y, size.z, lo.z, hi.z))
