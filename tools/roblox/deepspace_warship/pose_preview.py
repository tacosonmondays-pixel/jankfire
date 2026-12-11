# Contact sheet of mocap clips on the blocky R15 avatar: one row per clip, 5 moments each, 3/4 front view (Workbench).
#   blender -b --factory-startup -P pose_preview.py -- <out.png> clipA clipB ...
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); ARGS = sys.argv[sys.argv.index('--') + 1:]
OUT, CLIPS = ARGS[0], ARGS[1:]
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene; MOCAP = os.path.join(os.path.dirname(HERE), 'thumb', 'mocap')
exec(open(os.path.join(HERE, 'avatar_kit.py'), encoding='utf-8').read())
TONES = {'skin': (0.93, 0.94, 1.0), 'shirt': (0.55, 0.6, 0.9), 'pants': (0.3, 0.32, 0.5)}
for r, c in enumerate(CLIPS):
    n = len(clip(c))
    NF = int(os.environ.get('NF', 5)); YAW = float(os.environ.get('YAW', 0))
    for k in range(NF):
        fi = int(round((n - 1) * k / (NF - 1)))
        A = Avatar('a%d_%d' % (r, k), TONES, face=True)
        A.key(1, c, fi, Vector((k * 6.0, 0, -r * 7.5)), YAW)
        print('CELL', c, k, fi)
cam_d = bpy.data.cameras.new('c'); cam_d.type = 'ORTHO'; cam_d.ortho_scale = max(6.5 * int(os.environ.get('NF', 5)), len(CLIPS) * 7.5 * 1.15)
cam = bpy.data.objects.new('c', cam_d); sc.collection.objects.link(cam); sc.camera = cam
cx, cz = 3.0 * (int(os.environ.get('NF', 5)) - 1), -(len(CLIPS) - 1) * 7.5 / 2 + 2.5
cam.location = (cx + float(os.environ.get('CAMX', -30)), float(os.environ.get('CAMY', -40)), cz + 14); cam.rotation_euler = (Vector((cx, 0, cz)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'MATERIAL'
sc.render.resolution_x = 1400; sc.render.resolution_y = int(1400 * max(1.0, len(CLIPS) * 7.5 * 1.15 / 32.0) * 0.75)
sc.render.filepath = OUT; sc.frame_set(1); bpy.ops.render.render(write_still=True); print('SHEET', OUT)
