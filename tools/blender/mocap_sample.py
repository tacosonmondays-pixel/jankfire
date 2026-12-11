"""Mixamo clip (.fbx) -> every frame's joint positions and hand turns as JSON (Roblox axes, metres), headless.

run:  blender.exe -b --factory-startup -P tools/blender/mocap_sample.py -- <in.fbx> <out.json>

(18 Nov 2026, the scythe's mocap attacks) the pose strips (tools/roblox/mocap_strip.py) and the first-person clips
(tools/roblox/mocap_vm.py) are drawn from this: where each joint is, frame by frame, and how each hand is turned.
  * Blender (x, y, z) -> Roblox (-x, z, y), as mixamo_r15.py: Mixamo faces Blender -Y, so the body faces Roblox -Z.
  * positions are each bone's head (its joint), in metres; "end" bones give the hands' and the head's tips.
  * hands: each hand bone's world turn (columns = its x, y, z axes in Roblox space); a Mixamo hand bone's y runs
    from the wrist to the fingers.
"""
import bpy, sys, json
from mathutils import Matrix

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
src, out = argv[0], argv[1]
def opt(k, d):
    return argv[argv.index(k) + 1] if k in argv else d
# (11 Dec 2026, the knife's feel pass) --rig mixamo|quaternius|kevin (found from the bone names when left out) and
# --action NAME (one clip of a file holding many: Quaternius' .glb), as tools/blender/mixamo_r15.py: the other rigs'
# bones are read under Mixamo's names, each frame in the frame of the bone above the hips with its turn and scale taken
# out and the rest stood up facing -Y (mixamo_r15.py's U S Root^-1; a rig that already stands so comes to nothing)
RIG, ACTION = opt('--rig', ''), opt('--action', '')
bpy.ops.wm.read_factory_settings(use_empty=True)
if src.lower().endswith(('.glb', '.gltf')):
    bpy.context.scene.render.fps = int(opt('--src-fps', '30'))
    bpy.ops.import_scene.gltf(filepath=src)
else:
    bpy.ops.import_scene.fbx(filepath=src, automatic_bone_orientation=False)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
ad = arm.animation_data_create()
if ACTION:
    act = bpy.data.actions.get(ACTION) or next((a for a in bpy.data.actions if ACTION in a.name), None)
    if act is None:
        print('no action %r in: %s' % (ACTION, ', '.join(a.name for a in bpy.data.actions))); sys.exit(1)
    for t in list(ad.nla_tracks): ad.nla_tracks.remove(t)
    ad.action = act
    if getattr(act, 'slots', None) and hasattr(ad, 'action_slot'):
        ad.action_slot = next((s for s in act.slots if s.target_id_type == 'OBJECT'), act.slots[0])
act = ad.action
if not RIG:
    names = { b.name for b in arm.data.bones }
    RIG = 'kevin' if 'B-hips' in names else 'quaternius' if 'pelvis' in names and 'upperarm_l' in names else 'mixamo'
f0, f1 = int(round(act.frame_range[0])), int(round(act.frame_range[1]))
fps = bpy.context.scene.render.fps / bpy.context.scene.render.fps_base
M = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))
P = 'mixamorig:'
def _sides(d):
    o = {}
    for k, v in d.items():
        if k.startswith('L:'): o['Left' + k[2:]] = v % ('l', 'L'); o['Right' + k[2:]] = v % ('r', 'R')
        else: o[k] = v
    return o
RIGS = {
    'quaternius': _sides({ 'Hips': 'pelvis', 'Spine': 'spine_01', 'Spine1': 'spine_02', 'Spine2': 'spine_03', 'Neck': 'neck_01',
                           'Head': 'Head', 'L:Shoulder': 'clavicle_%s%.0s', 'L:Arm': 'upperarm_%s%.0s', 'L:ForeArm': 'lowerarm_%s%.0s',
                           'L:Hand': 'hand_%s%.0s', 'L:UpLeg': 'thigh_%s%.0s', 'L:Leg': 'calf_%s%.0s', 'L:Foot': 'foot_%s%.0s' }),
    'kevin': _sides({ 'Hips': 'B-hips', 'Spine1': 'B-spine', 'Spine2': 'B-chest', 'Neck': 'B-neck', 'Head': 'B-head',
                      'L:Shoulder': 'B-shoulder.%.0s%s', 'L:Arm': 'B-upperArm.%.0s%s', 'L:ForeArm': 'B-forearm.%.0s%s',
                      'L:Hand': 'B-hand.%.0s%s', 'L:UpLeg': 'B-thigh.%.0s%s', 'L:Leg': 'B-shin.%.0s%s', 'L:Foot': 'B-foot.%.0s%s' }),
}
def bn(b):
    return RIGS[RIG].get(b, '#') if RIG in RIGS else P + b
BONES = ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head', 'HeadTop_End',
         'LeftShoulder', 'LeftArm', 'LeftForeArm', 'LeftHand', 'LeftHandMiddle1',
         'RightShoulder', 'RightArm', 'RightForeArm', 'RightHand', 'RightHandMiddle1',
         'LeftUpLeg', 'LeftLeg', 'LeftFoot', 'LeftToeBase', 'RightUpLeg', 'RightLeg', 'RightFoot', 'RightToeBase']
have = [b for b in BONES if bn(b) in arm.pose.bones]
mw = arm.matrix_world
mwf = lambda: mw
if RIG in RIGS:
    from mathutils import Vector
    top = arm.data.bones[bn('Hips')]
    while top.parent: top = top.parent
    TOP = None if top.name == bn('Hips') else top.name
    def ref(at_rest):
        if TOP is None: return arm.matrix_world.copy()
        return arm.matrix_world @ (arm.data.bones[TOP].matrix_local if at_rest else arm.pose.bones[TOP].matrix)
    R0 = ref(True)
    S0 = Matrix.Scale(sum(R0.col[i].xyz.length for i in range(3)) / 3, 4)
    g0 = S0 @ R0.inverted() @ arm.matrix_world
    def snap(v):
        i = max(range(3), key=lambda k: abs(v[k])); w = Vector((0, 0, 0)); w[i] = 1 if v[i] > 0 else -1
        return w
    bone_at = lambda b, tail=False: g0 @ (arm.data.bones[bn(b)].tail_local if tail else arm.data.bones[bn(b)].head_local)
    up = snap(bone_at('Head') - bone_at('Hips'))
    fw = bone_at('LeftFoot', True) - bone_at('LeftFoot'); fw -= up * fw.dot(up); fw = snap(fw)
    yv = -fw
    U = Matrix((yv.cross(up), yv, up)).to_4x4()
    mwf = lambda: U @ S0 @ ref(False).inverted() @ arm.matrix_world
def rot3(m4):
    m = m4.to_3x3()
    return Matrix([c.normalized() for c in m.transposed()]).transposed()
frames = []
for f in range(f0, f1 + 1):
    bpy.context.scene.frame_set(f)
    mw = mwf()
    pos = {}
    for b in have:
        p = M @ (mw @ arm.pose.bones[bn(b)].head)
        pos[b] = [round(p.x, 5), round(p.y, 5), round(p.z, 5)]
    hands = {}
    for b in ('LeftHand', 'RightHand', 'Head', 'Spine2', 'Hips'):
        if bn(b) in arm.pose.bones:
            R = M @ rot3(mw @ arm.pose.bones[bn(b)].matrix) @ M.transposed()
            hands[b] = [[round(R[i][j], 5) for j in range(3)] for i in range(3)]
    frames.append({ 'f': f, 'pos': pos, 'rot': hands })
json.dump({ 'src': src.replace('\\', '/').split('/')[-1], 'fps': fps, 'f0': f0, 'f1': f1, 'frames': frames }, open(out, 'w'))
print('sampled %d frames at %g fps, %d bones (rig %s%s) -> %s' % (len(frames), fps, len(have), RIG, (', action ' + act.name) if ACTION else '', out))
