# Mocap JSON (the same format as tools/roblox/hunt_thumb_mocap.py: Mixamo joint names, Roblox axes) from a Quaternius
# Universal Animation Library clip (CC0; every clip in one .fbx, picked by --action). Head 'rot' column 1 = the head's
# forward, found from whichever head-bone axis faces the body's forward on the clip's first frame.
#   blender -b --factory-startup -P quat_mocap.py -- <UAL .fbx> <out.json> <action name>
import bpy, sys, json
from mathutils import Matrix, Vector
argv = sys.argv[sys.argv.index('--') + 1:]
src, out, ACTION = argv[0], argv[1], argv[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=src, automatic_bone_orientation=False)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
act = bpy.data.actions.get(ACTION) or next(a for a in bpy.data.actions if ACTION in a.name)
ad = arm.animation_data or arm.animation_data_create(); ad.action = act
if getattr(act, 'slots', None) and hasattr(ad, 'action_slot'):
    ad.action_slot = next((s for s in act.slots if s.target_id_type == 'OBJECT'), act.slots[0])
f0, f1 = int(round(act.frame_range[0])), int(round(act.frame_range[1]))
M = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))
MAP = {'Hips': 'pelvis', 'Spine': 'spine_01', 'Spine1': 'spine_02', 'Spine2': 'spine_03', 'Neck': 'neck_01', 'Head': 'Head'}
for side, s in (('Left', 'l'), ('Right', 'r')):
    MAP.update({side + 'Arm': 'upperarm_' + s, side + 'ForeArm': 'lowerarm_' + s, side + 'Hand': 'hand_' + s, side + 'HandMiddle1': 'middle_01_' + s,
                side + 'UpLeg': 'thigh_' + s, side + 'Leg': 'calf_' + s, side + 'Foot': 'foot_' + s, side + 'ToeBase': 'ball_' + s})
names = set(arm.pose.bones.keys())
miss = [v for v in MAP.values() if v not in names]
if miss: print('MISSING', miss, 'HAVE', sorted(names))
mw = arm.matrix_world
AX = None
frames = []
for f in range(f0, f1 + 1):
    bpy.context.scene.frame_set(f)
    pos, rot = {}, {}
    for k, bn in MAP.items():
        pb = arm.pose.bones.get(bn)
        if pb: pos[k] = [round(v, 5) for v in M @ (mw @ pb.head)]
    hb = arm.pose.bones['Head']; pos['HeadTop_End'] = [round(v, 5) for v in M @ (mw @ (hb.head + (hb.tail - hb.head) * 2.2))]
    R = mw.to_3x3() @ hb.matrix.to_3x3()
    if AX is None:      # the head axis that faces the body's forward (avatar_kit's own forward rule), on the first frame
        P = {k: Vector(v) for k, v in pos.items()}
        up = (P['Neck'] - P['Spine1']).normalized(); rt = P['RightArm'] - P['LeftArm']; rt = (rt - up * rt.dot(up)).normalized(); fwd = up.cross(rt)
        cands = [Vector(c) * sg for c in ((1, 0, 0), (0, 1, 0), (0, 0, 1)) for sg in (1, -1)]
        AX = max(cands, key=lambda a: (M @ (R @ a)).normalized().dot(fwd)); print('HEAD AXIS', tuple(AX), 'fwd', tuple(round(x, 3) for x in fwd))
    hf = M @ (R @ AX); up_ = M @ (R @ Vector((0, 1, 0)))
    rot['Head'] = [[round(up_[i], 5), round(hf[i], 5), 0.0] for i in range(3)]
    frames.append({'f': f, 'pos': pos, 'rot': rot})
json.dump({'src': src.split('/')[-1] + '#' + act.name, 'frames': frames}, open(out, 'w'))
print('sampled', len(frames), 'frames ->', out)
