# HOUSE HUNT thumbnail mocap (4 Dec 2026), a variant of tools/blender/mocap_sample.py: also each frame's Head and Spine2 world turn (Roblox axes), so a
# body built from the joints can turn its head the way the clip does. Vault clips stay in the vault; this writes JSON
#   blender -b --factory-startup -P tools/roblox/hunt_thumb_mocap.py -- <vault clip.fbx> <h_<clip>.json>
import bpy, sys, json
from mathutils import Matrix
argv = sys.argv[sys.argv.index('--') + 1:]
src, out = argv[0], argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=src, automatic_bone_orientation=False)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
act = arm.animation_data.action
f0, f1 = int(round(act.frame_range[0])), int(round(act.frame_range[1]))
M = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))
P = 'mixamorig:'
BONES = ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head', 'HeadTop_End', 'LeftArm', 'LeftForeArm', 'LeftHand', 'LeftHandMiddle1',
         'RightArm', 'RightForeArm', 'RightHand', 'RightHandMiddle1', 'LeftUpLeg', 'LeftLeg', 'LeftFoot', 'LeftToeBase',
         'RightUpLeg', 'RightLeg', 'RightFoot', 'RightToeBase']
mw = arm.matrix_world
frames = []
for f in range(f0, f1 + 1):
    bpy.context.scene.frame_set(f)
    pos, rot = {}, {}
    for b in BONES:
        pb = arm.pose.bones.get(P + b)
        if not pb: continue
        p = M @ (mw @ pb.head); pos[b] = [round(v, 5) for v in p]
        if b in ('Head', 'Spine2', 'Hips'):
            m = M @ (mw.to_3x3() @ pb.matrix.to_3x3()) @ M.transposed()
            rot[b] = [[round(m[i][j], 5) for j in range(3)] for i in range(3)]
    frames.append({'f': f, 'pos': pos, 'rot': rot})
json.dump({'src': src, 'frames': frames}, open(out, 'w'))
print('sampled', len(frames), 'frames ->', out)
