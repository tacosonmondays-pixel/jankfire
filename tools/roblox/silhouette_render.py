# our model's flat silhouette for the SILHOUETTE CHECK (tools/roblox/silhouette_check.py): a .glb rendered white on
# transparent, orthographic, straight down each axis (x, y, z), so the side view can be laid over a reference.
#   blender.exe -b --factory-startup -P tools/roblox/silhouette_render.py -- <model.glb> <out_dir> [px]
# -> <out_dir>/<name>_x.png, _y.png, _z.png (and prints which view has the biggest area: a gun's or knife's side)
import bpy, sys, os
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
glb, out = argv[0], argv[1]
px = int(argv[2]) if len(argv) > 2 else 1200
os.makedirs(out, exist_ok=True)
name = os.path.splitext(os.path.basename(glb))[0].replace('@', '_')

for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=glb)
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
lo = Vector((1e9, 1e9, 1e9)); hi = Vector((-1e9, -1e9, -1e9))
for o in meshes:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        lo = Vector((min(lo.x, w.x), min(lo.y, w.y), min(lo.z, w.z))); hi = Vector((max(hi.x, w.x), max(hi.y, w.y), max(hi.z, w.z)))
mid = (lo + hi) / 2
size = max(hi - lo)

white = bpy.data.materials.new('sil_white')
white.use_nodes = True
nt = white.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (1, 1, 1, 1)
mo = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], mo.inputs[0])
for o in meshes:
    o.data.materials.clear(); o.data.materials.append(white)

sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = 4
sc.cycles.use_denoising = False
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = px
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'
sc.view_settings.view_transform = 'Standard'
cam_data = bpy.data.cameras.new('sil_cam'); cam_data.type = 'ORTHO'; cam_data.ortho_scale = size * 1.15
cam = bpy.data.objects.new('sil_cam', cam_data); sc.collection.objects.link(cam); sc.camera = cam
views = {'x': ((1, 0, 0), (0, 0, 1)), 'y': ((0, -1, 0), (0, 0, 1)), 'z': ((0, 0, 1), (0, 1, 0))}
for k, (d, up) in views.items():
    d = Vector(d); up = Vector(up)
    cam.location = mid + d * size * 3
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(out, '%s_%s.png' % (name, k))
    bpy.ops.render.render(write_still=True)
print('SIL_DONE', name, 'size', tuple(round(v, 4) for v in (hi - lo)))
