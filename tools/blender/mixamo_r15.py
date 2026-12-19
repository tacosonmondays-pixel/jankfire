"""Mixamo clip (.fbx, mixamorig skeleton) -> a Roblox R15 KeyframeSequence (.rbxmx), headless.

run:  blender.exe -b --factory-startup -P tools/blender/mixamo_r15.py -- <in.fbx | in.json> <out.rbxm> [--name N] [--hip 2.2]
      [--priority idle|movement|action|core] [--no-loop] [--blend 6] [--every 1] [--keep-drift]
      [--from F] [--to F] [--warp "s:t,s:t,..."] [--upper] [--mirror]
then: upload <out.rbxm> through Open Cloud as assetType "Animation" (approved at once; the id plays on any R15 Animator).
      Open Cloud refuses an XML file for an Animation ("not supported yet"), so a .rbxm out is built from the .rbxmx it
      writes beside it with Rojo (ROJO, or ~/.aftman/tool-storage/rojo-rbx/rojo/7.7.1/rojo.exe). an .rbxmx out is just
      the XML.

how (17 Nov 2026, the shopkeeper's and the hub regulars' mocap idles):
  * each R15 part follows one Mixamo bone: LowerTorso Hips, UpperTorso Spine2 (Spine and Spine1 fold into the waist),
    Head Head (Neck folds in), the arms Arm / ForeArm / Hand, the legs UpLeg / Leg / Foot (shoulders and toes fold in).
  * a bone's turn this frame is its world rotation against its rest (Mixamo's T-pose), D = R(t) R(rest)^-1. the R15
    part gets that turn on top of where it would be if the R15 rig stood in Mixamo's rest pose: its arms raised to the
    T (R15's rest has them down), everything else as R15's rest. so W(part) = D Q(part), and a joint's pose is
    W(parent)^-1 W(child) (R15's joints have no turn of their own at rest).
  * Blender (x, y, z) -> Roblox (-x, z, y): Mixamo faces Blender -Y, Roblox characters face -Z.
  * the hips' movement goes on the Root pose (HumanoidRootPart -> LowerTorso), scaled from metres by hip / Mixamo's hip
    height (hip = an R15 avatar's LowerTorso over the floor, studs). its sideways drift is taken out: the line from the
    first frame to the last is removed (so it loops), then the middle (so it sways about where he stands). up and down
    stays. --keep-drift keeps it all. THE RULE (4 Dec 2026, the owner on the victory walk: "the walk would loop instead
    of being continuous so they'd teleport back"): a cycle loops the ANIMATION only, the game moves the body - so the
    drift comes out BEFORE the loop's easing (eased first, the last frames were pulled back to the first, the line
    measured ~0 and a walk with root motion kept its travel: 3.7 studs forward each cycle, then a slide back).
  * looping clips (last frame = the first; with the drift taken out, judged on the turns alone, so a walk with root
    motion counts) drop the last frame; others get their last --blend frames eased into the first.
  * prints a summary: frames, length, how far the hips sway, each part's largest turn.
  (18 Nov 2026, the scythe's mocap attacks) --from / --to keep only those source frames; --warp maps each keyframe's
  time (seconds from --from) through a piecewise-linear line of source:clip pairs, so a strike's hit can land when
  the game judges it; --upper keys only the waist, the head and the arms (the hips, the legs and the root are left
  unkeyed: weight 0), so the legs keep walking under it.
  (10 Dec 2026, the karambit's attacks) --mirror: the whole body mirrored across its own middle (Roblox x), left and
  right swapped, so a lead-hand (left) punch is thrown with the right hand: a part's world turn W'(p) = X W(p~) X with
  X = diag(-1, 1, 1) and p~ its other side (the arms' rest turns RZ(+-90) mirror into each other), the hips' x negated.
  (19 Dec 2026, stiff R6 limbs) --r6 --free: an R6 arm or leg moves off its joint as well as turning on it, so its end
  lands where the mocap's hand or foot is (see FREE below). --free-k 0.65 how far the block takes the forearm's or the
  shin's turn; --free-max 0.7 the most it slides, in studs (a leg's lift off the floor comes on top, 0.6 at most).
  without --r6, --free does it for R15: the chest, the head and the shoulders move off their joints the way the mocap's
  do (a spine bends along its length, a shoulder rises and reaches; turns alone lose 0.06-0.13 studs on average over 241
  clips, up to 0.7). --free-gain 1 scales it; --free-max is 0.35 here. elbows, knees and feet stay jointed.
  (11 Dec 2026, the free packs: Quaternius' Universal Animation Library 1/2 (CC0) and Kevin Iglesias' Human Soldier /
  Melee FREE) --rig mixamo|quaternius|kevin (found from the bone names when left out): each R15 part follows that
  rig's own bone (pelvis / upperarm_l... ; B-hips / B-upperArm.L...), the UpperTorso all their spine bones averaged.
  Both are T-poses; they are read in their root bone's frame and stood up facing -Y (see where `rest` is made), then
  the method is Mixamo's. Their arms' and legs' Q is measured from the rig's own rest (the turn that takes R15's
  straight-down limb onto that bone's rest line: Kevin's legs stand 4 degrees apart, his arms dip 4). Mixamo files
  convert exactly as before (checked byte for byte). --action NAME picks one clip from a file holding many (Quaternius ships every clip in one .glb or .fbx; NLA
  tracks are dropped so nothing else mixes in); a .glb is read at --src-fps 30 (their clips' own rate: at 24 a 2.93 s
  loop ends between frames).
"""
import bpy, sys, math, json
from mathutils import Matrix, Vector, Quaternion

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if len(argv) < 2:
    print('usage: blender -b --factory-startup -P mixamo_r15.py -- in.fbx out.rbxmx [--name N] [--hip 2.2]'); sys.exit(1)
src, out = argv[0], argv[1]
def opt(name, default):
    return argv[argv.index(name) + 1] if name in argv else default
NAME = opt('--name', out.replace('\\', '/').split('/')[-1].rsplit('.', 1)[0])
HIP = float(opt('--hip', '2.2'))
EVERY = max(1, int(opt('--every', '1')))
BLEND = int(opt('--blend', '6'))
LOOP = '--no-loop' not in argv
KEEP_DRIFT = '--keep-drift' in argv
PRIORITY = { 'idle': 0, 'movement': 1, 'action': 2, 'core': 1000 }[opt('--priority', 'idle')]
UPPER = '--upper' in argv or '--head-only' in argv
# (27 Nov 2026, HOUSE HUNT's scared walk: --head-only keys the head alone, the parts above it unkeyed at weight 0, so a
# glance round can lie over another upper-body pose)
HEAD_ONLY = '--head-only' in argv
# (HOUSE HUNT's top-down snap: --no-arms leaves the arms unkeyed, so a raised fist can't cover the face; the arms
# come from whatever plays under it)
NO_ARMS = '--no-arms' in argv
ARMS = { 'LeftUpperArm', 'RightUpperArm', 'Left Arm', 'Right Arm' }
WARP = [tuple(float(x) for x in kv.split(':')) for kv in opt('--warp', '').split(',') if kv]
MIRROR = '--mirror' in argv
MX = Matrix(((-1, 0, 0), (0, 1, 0), (0, 0, 1)))

# (19 Nov 2026, the MotionBricks trial) a .json in = tools/motionbricks/mixamo_rot_sample.py's shape (every bone's world
# turn per frame and the hips' head, Blender axes, with the rest), e.g. mb_gen.py's takes: no Blender import needed
JS = json.load(open(src)) if src.lower().endswith('.json') else None
RIG = opt('--rig', '')
ACTION = opt('--action', '')
if JS is None:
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
else:
    f0, f1 = 0, len(JS['frames']) - 1
if '--from' in argv: f0 = max(f0, int(opt('--from', f0)))
if '--to' in argv: f1 = min(f1, int(opt('--to', f1)))
fps = bpy.context.scene.render.fps / bpy.context.scene.render.fps_base if JS is None else JS['fps']

M = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))  # Blender world -> Roblox world
P = 'mixamorig:'
# the other rigs' bones under Mixamo's names (Spine1 is only for R6's Torso)
def _sides(d):
    out = {}
    for k, v in d.items():
        if k.startswith('L:'):
            out['Left' + k[2:]] = v % ('l', 'L'); out['Right' + k[2:]] = v % ('r', 'R')
        else:
            out[k] = v
    return out
RIGS = {
    'quaternius': _sides({ 'Hips': 'pelvis', 'Spine': 'spine_01', 'Spine1': 'spine_02', 'Spine2': 'spine_03', 'Neck': 'neck_01', 'Head': 'Head',
                           'L:Arm': 'upperarm_%s%.0s', 'L:ForeArm': 'lowerarm_%s%.0s', 'L:Hand': 'hand_%s%.0s',
                           'L:UpLeg': 'thigh_%s%.0s', 'L:Leg': 'calf_%s%.0s', 'L:Foot': 'foot_%s%.0s' }),
    'kevin': _sides({ 'Hips': 'B-hips', 'Spine1': 'B-spine', 'Spine2': 'B-chest', 'Neck': 'B-neck', 'Head': 'B-head',
                      'L:Arm': 'B-upperArm.%.0s%s', 'L:ForeArm': 'B-forearm.%.0s%s', 'L:Hand': 'B-hand.%.0s%s',
                      'L:UpLeg': 'B-thigh.%.0s%s', 'L:Leg': 'B-shin.%.0s%s', 'L:Foot': 'B-foot.%.0s%s' }),
}
def bn(bone):
    return RIGS[RIG][bone] if RIG in RIGS else P + bone
# R15 part -> its Mixamo bone, its parent part, and Q (where it stands when the R15 rig takes Mixamo's rest pose)
RZ = lambda deg: Matrix.Rotation(math.radians(deg), 3, 'Z')
PARTS = [
    ('LowerTorso', 'Hips', 'HumanoidRootPart', Matrix.Identity(3)),
    ('UpperTorso', 'Spine2', 'LowerTorso', Matrix.Identity(3)),
    ('Head', 'Head', 'UpperTorso', Matrix.Identity(3)),
    ('LeftUpperArm', 'LeftArm', 'UpperTorso', RZ(-90)), ('LeftLowerArm', 'LeftForeArm', 'LeftUpperArm', RZ(-90)), ('LeftHand', 'LeftHand', 'LeftLowerArm', RZ(-90)),
    ('RightUpperArm', 'RightArm', 'UpperTorso', RZ(90)), ('RightLowerArm', 'RightForeArm', 'RightUpperArm', RZ(90)), ('RightHand', 'RightHand', 'RightLowerArm', RZ(90)),
    ('LeftUpperLeg', 'LeftUpLeg', 'LowerTorso', Matrix.Identity(3)), ('LeftLowerLeg', 'LeftLeg', 'LeftUpperLeg', Matrix.Identity(3)), ('LeftFoot', 'LeftFoot', 'LeftLowerLeg', Matrix.Identity(3)),
    ('RightUpperLeg', 'RightUpLeg', 'LowerTorso', Matrix.Identity(3)), ('RightLowerLeg', 'RightLeg', 'RightUpperLeg', Matrix.Identity(3)), ('RightFoot', 'RightFoot', 'RightLowerLeg', Matrix.Identity(3)),
]
TREE = { 'HumanoidRootPart': ['LowerTorso'], 'LowerTorso': ['UpperTorso', 'LeftUpperLeg', 'RightUpperLeg'],
         'UpperTorso': ['Head', 'LeftUpperArm', 'RightUpperArm'], 'LeftUpperArm': ['LeftLowerArm'], 'LeftLowerArm': ['LeftHand'],
         'RightUpperArm': ['RightLowerArm'], 'RightLowerArm': ['RightHand'], 'LeftUpperLeg': ['LeftLowerLeg'], 'LeftLowerLeg': ['LeftFoot'],
         'RightUpperLeg': ['RightLowerLeg'], 'RightLowerLeg': ['RightFoot'] }

# (20 Nov 2026, R6 emotes: the owner keeps R6 allowed) --r6: the same clip for an R6 body. R6 has six rigid parts, so
# the Torso follows Spine1 (between the hips and the chest) and each arm or leg follows its upper bone turned a third of
# the way toward its lower one (the limb can't bend: this points it about where the whole limb points). R6's Motor6Ds
# have turned frames (C0 and C1 share one rotation Rc per joint), so Part1 = Part0 C0 T C1^-1 gives a joint's pose
# T = Rc^T (W(parent)^T W(part)) Rc; the Root pose also carries the hips' offset, as Rc^T off. --hip 2 is R6's leg length
R6 = '--r6' in argv
if R6:
    PARTS = [
        ('Torso', 'Spine1', 'HumanoidRootPart', Matrix.Identity(3)),
        ('Head', 'Head', 'Torso', Matrix.Identity(3)),
        ('Left Arm', ('LeftArm', 'LeftForeArm', 0.35), 'Torso', RZ(-90)),
        ('Right Arm', ('RightArm', 'RightForeArm', 0.35), 'Torso', RZ(90)),
        ('Left Leg', ('LeftUpLeg', 'LeftLeg', 0.35), 'Torso', Matrix.Identity(3)),
        ('Right Leg', ('RightUpLeg', 'RightLeg', 0.35), 'Torso', Matrix.Identity(3)),
    ]
    TREE = { 'HumanoidRootPart': ['Torso'], 'Torso': ['Head', 'Left Arm', 'Right Arm', 'Left Leg', 'Right Leg'] }
    _root = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))  # RootJoint and Neck
    _right = Matrix(((0, 0, 1), (0, 1, 0), (-1, 0, 0)))  # Right Shoulder, Right Hip
    _left = Matrix(((0, 0, -1), (0, 1, 0), (1, 0, 0)))  # Left Shoulder, Left Hip
    RC = { 'Torso': _root, 'Head': _root, 'Right Arm': _right, 'Right Leg': _right, 'Left Arm': _left, 'Left Leg': _left }
    if '--hip' not in argv: HIP = 2.0
# (19 Dec 2026, the owner: stiff R6 limbs) --free: an R6 arm or leg MOVES as well as turns. the block stands for the
# forearm or the shin: turned FREE_K of the way from the upper bone to the lower one, then slid off its joint so its end
# lands where the mocap's hand or foot is. a straight limb stays on its joint; --free-max caps the slide, in studs. the
# Torso leans from the hips, not about its own middle, so a lean doesn't drag the feet back. without --free: as before
FREE = '--free' in argv
FREE_K = float(opt('--free-k', '0.65'))
FREE_MAX = float(opt('--free-max', '0.7' if R6 else '0.35'))
FREE_GAIN = float(opt('--free-gain', '1'))  # (R15)
LIMBS = { 'Left Arm': ('LeftArm', 'LeftForeArm', 'LeftHand', 1.5), 'Right Arm': ('RightArm', 'RightForeArm', 'RightHand', 1.5),
          'Left Leg': ('LeftUpLeg', 'LeftLeg', 'LeftFoot', 2.0), 'Right Leg': ('RightUpLeg', 'RightLeg', 'RightFoot', 2.0) }  # (the bones; joint to end, studs)
if FREE and R6:
    PARTS = [(p, (b[0], b[1], FREE_K) if p in LIMBS else b, par, Q) for p, b, par, Q in PARTS]

def rot3(m4):
    m = m4.to_3x3()
    return Matrix([c.normalized() for c in m.transposed()]).transposed()  # (columns to unit length: the armature is at 0.01)
if JS is None:
    mw = arm.matrix_world
    mwf = lambda: mw  # the matrix that takes this frame's pose into the world it is read in (Mixamo: the object's)
    if RIG in RIGS:
        # (11 Dec 2026, the other rigs) read every bone in the frame of the top bone above the hips (root / B-root),
        # its turn and scale taken out, then stood up. Kevin's soldier .fbx files need it: their action keys the
        # armature object every frame, the rest lies head along -Y, and the B-root pose turns it upright at scale 100,
        # where his melee files stand plainly. A bone's place = U S Root^-1 (object) X: Root this frame's root (its
        # rest for the rest), S the root's rest scale (back to metres), U the turn that stands the rest up: its
        # hips-to-head line and its foot, each snapped to the nearest axis (so a leaning spine tilts nothing), onto
        # +Z and -Y. On a rig that already stands facing -Y it all comes to nothing.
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
            i = max(range(3), key=lambda k: abs(v[k])); s = Vector((0, 0, 0)); s[i] = 1 if v[i] > 0 else -1
            return s
        bone_at = lambda b, tail=False: g0 @ (arm.data.bones[bn(b)].tail_local if tail else arm.data.bones[bn(b)].head_local)
        up = snap(bone_at('Head') - bone_at('Hips'))
        fw = bone_at('LeftFoot', True) - bone_at('LeftFoot'); fw -= up * fw.dot(up); fw = snap(fw)
        yv = -fw
        U = Matrix((yv.cross(up), yv, up)).to_4x4()  # rows: where this frame's x, y, z go -> the world's x, y, z
        mw = U @ g0
        mwf = lambda: U @ S0 @ ref(False).inverted() @ arm.matrix_world
    rest = { b.name: rot3(mw @ b.matrix_local) for b in arm.data.bones }
    hips_rest = mw @ arm.data.bones[bn('Hips')].head_local
    if RIG in RIGS:  # (the other rigs) an arm's or a leg's Q from the bone's own rest line
        # and the UpperTorso follows all their spine bones' turns averaged: one rigid chest on the top bone alone bent a
        # crouch's back flat (Quaternius' sneaking crouch: the back leans 49 degrees, spine_03 alone ~80). Against the
        # waist-to-neck line over 8 clips: top bone 19.5 degrees out on average (33 at worst), the average 2.6 (4.4)
        if not R6:
            chest = [b for b in ('Spine', 'Spine1', 'Spine2') if b in RIGS[RIG]]
            PARTS = [(part, chest if part == 'UpperTorso' else bone, parent, Q) for part, bone, parent, Q in PARTS]
        LIMB = { 'Arm', 'ForeArm', 'Hand', 'UpLeg', 'Leg' }
        def q_of(bone, Q):
            if isinstance(bone, list): return Q
            b = bone[0] if isinstance(bone, tuple) else bone
            if b.replace('Left', '').replace('Right', '') not in LIMB: return Q
            d = arm.data.bones[bn(b)]
            line = (M @ (mw @ d.tail_local - mw @ d.head_local)).normalized()
            return Vector((0, -1, 0)).rotation_difference(line).to_matrix()
        PARTS = [(part, bone, parent, q_of(bone, Q)) for part, bone, parent, Q in PARTS]
else:
    RIG = 'mixamo'
    rest = { P + b: Matrix(r['rot']) for b, r in JS['rest'].items() }
    hips_rest = Vector(JS['rest']['Hips']['head'])
mix_hip = hips_rest.z  # metres over the floor (Mixamo stands at z = 0)
scale = HIP / mix_hip

frames = list(range(f0, f1 + 1, EVERY))
raw = []  # per frame: { part: world rotation (Roblox) }, hips offset (Roblox, studs)
slides = []  # (--free) per frame: { limb: its slide off the joint, in the Torso's space }
def limb_slides(W, f):
    def at(b): return (MWF @ arm.pose.bones[bn(b)].head) if JS is None else Vector(JS['frames'][f]['head'][b])
    S = {}
    for part, (a, b, c, L) in LIMBS.items():
        u, l = M @ (at(b) - at(a)), M @ (at(c) - at(b))
        # (the end part: a hand adds about half a forearm's length again, an ankle a tenth of the shin)
        l = l * (1.45 if 'Arm' in part else 1.1)
        n = u.length + l.length
        S[part] = W['Torso'].transposed() @ ((u + l) * (L / n) - W[part] @ Vector((0, -L, 0)))
    return S
SLID = LIMBS if R6 else ('UpperTorso', 'Head', 'LeftUpperArm', 'RightUpperArm')
def body_slides(W, f):  # (R15) { part: its joint's move, in its parent's space }: where the mocap has it, less where a turn alone puts it
    def at(b): return M @ ((MWF @ arm.pose.bones[bn(b)].head) if JS is None else Vector(JS['frames'][f]['head'][b]))
    def r0(b): return M @ ((mw @ arm.data.bones[bn(b)].head_local) if JS is None else Vector(JS['rest'][b]['head']))
    H, C = W['LowerTorso'].transposed(), W['UpperTorso'].transposed()
    low = 'Spine' if RIG == 'mixamo' or 'Spine' in RIGS[RIG] else 'Spine1'
    ks = 1.6 / (r0('Neck') - r0(low)).length  # (an R15 chest, waist to neck)
    S = { 'UpperTorso': (H @ (at('Neck') - at(low)) - H @ W['UpperTorso'] @ (r0('Neck') - r0(low))) * ks,
          'Head': (C @ (at('Head') - at('Neck')) - (r0('Head') - r0('Neck'))) * ks }
    for s in ('Left', 'Right'):
        arm_len = (r0(s + 'ForeArm') - r0(s + 'Arm')).length + (r0(s + 'Hand') - r0(s + 'ForeArm')).length
        S[s + 'UpperArm'] = (C @ (at(s + 'Arm') - at('Neck')) - (r0(s + 'Arm') - r0('Neck'))) * (1.488 / arm_len)
    return { p: v * FREE_GAIN for p, v in S.items() }
for f in frames:
    if JS is None: bpy.context.scene.frame_set(f); MWF = mwf()
    W = { 'HumanoidRootPart': Matrix.Identity(3) }
    def turn_of(bone):
        if isinstance(bone, tuple):  # (R6) an upper bone turned part of the way toward its lower one
            a, b, k = bone
            return turn_of(a).to_quaternion().slerp(turn_of(b).to_quaternion(), k).to_matrix()
        if isinstance(bone, list):  # (the other rigs' chest) the bones' turns averaged, one by one
            q = turn_of(bone[0]).to_quaternion()
            for i, b in enumerate(bone[1:], 2): q = q.slerp(turn_of(b).to_quaternion(), 1 / i)
            return q.to_matrix()
        if JS is None:
            return rot3(MWF @ arm.pose.bones[bn(bone)].matrix) @ rest[bn(bone)].transposed()
        return Matrix(JS['frames'][f]['rot'][bone]) @ rest[P + bone].transposed()
    for part, bone, parent, Q in PARTS:
        W[part] = M @ turn_of(bone) @ M.transposed() @ Q
    h = MWF @ arm.pose.bones[bn('Hips')].head if JS is None else Vector(JS['frames'][f]['head']['Hips'])
    off = M @ (h - hips_rest) * scale
    if FREE:
        S = limb_slides(W, f) if R6 else body_slides(W, f)
        if R6: off = off + W['Torso'] @ Vector((0, 1, 0)) - Vector((0, 1, 0))
        if MIRROR: S = { k.replace('Left', '#').replace('Right', 'Left').replace('#', 'Right'): Vector((-v.x, v.y, v.z)) for k, v in S.items() }
        slides.append(S)
    if MIRROR:
        sw = lambda k: k.replace('Left', '#').replace('Right', 'Left').replace('#', 'Right')
        W = { p: MX @ W[sw(p)] @ MX for p in W }
        off = Vector((-off.x, off.y, off.z))
    raw.append((W, Vector(off)))

def joint_poses(W):
    if R6:
        return { part: RC[part].transposed() @ (W[parent].transposed() @ W[part]) @ RC[part] for part, bone, parent, Q in PARTS }
    return { part: W[parent].transposed() @ W[part] for part, bone, parent, Q in PARTS }

# looping: a clip whose last frame is its first drops it; another eases its last BLEND frames into the first
def same(a, b, pos=True):
    for p in a[0]:
        if a[0][p].to_quaternion().rotation_difference(b[0][p].to_quaternion()).angle > 0.02: return False
    return (not pos) or (a[1] - b[1]).length < 0.02
looped_already = len(raw) > 2 and same(raw[0], raw[-1], pos=KEEP_DRIFT)
if LOOP and looped_already:
    raw = raw[:-1]; frames = frames[:-1]; slides = slides[:-1]
poses = [(joint_poses(W), off) for W, off in raw]
# (11 Dec 2026, the knives' third person) --damp Part:k,Part:k scales those joints' turns by k (a slerp from the rest:
# UpperTorso:0.6 keeps a knife slash's waist from bowing the body, and its head hit box, as far as the mocap swings)
DAMP = { kv.split(':')[0]: float(kv.split(':')[1]) for kv in opt('--damp', '').split(',') if kv }
if DAMP:
    _I = Quaternion()
    poses = [({ p: (_I.slerp(m.to_quaternion(), DAMP[p]).to_matrix() if p in DAMP else m) for p, m in r.items() }, off) for r, off in poses]
# the hips' sideways drift out (x and z): the first-to-last line, then the middle
if not KEEP_DRIFT and len(poses) > 1:
    a, b = poses[0][1], poses[-1][1]
    n = len(poses)
    lined = []
    for i, (r, off) in enumerate(poses):
        t = i / (n - 1)
        o = off.copy(); o.x -= a.x + (b.x - a.x) * t; o.z -= a.z + (b.z - a.z) * t
        lined.append((r, o))
    mx = sum(o.x for _, o in lined) / n
    mz = sum(o.z for _, o in lined) / n
    poses = [(r, Vector((o.x - mx, o.y, o.z - mz))) for r, o in lined]
    # (26 Nov 2026, HOLDOUT's lie down: --no-rise holds the hips at their first frame's height: the game lowers the
    # whole body itself (Body.sink, so its collision fits under a bed), and the clip keeps only the turns)
    if '--no-rise' in argv:
        y0 = poses[0][1].y
        poses = [(r, Vector((o.x, y0, o.z))) for r, o in poses]
    # (3 Dec 2026, HOUSE HUNT's belly crawl: --hips-y T moves the hips' height so its mean is T studs off the rest
    # height, keeping the clip's own bob: the game sinks the body's root to the floor (Body.sink) and the prone hips
    # must then lie on it, not under it)
    if '--hips-y' in argv:
        T = float(opt('--hips-y', '0'))
        my = sum(o.y for _, o in poses) / len(poses)
        poses = [(r, Vector((o.x, o.y - my + T, o.z))) for r, o in poses]
    # (20 Nov, the emotes: --max-sway S scales the hips' sideways and forward travel down to S studs at most, so a dance
    # that crosses a stage stays on the spot; up and down untouched)
    if '--max-sway' in argv:
        S = float(opt('--max-sway', '1.5'))
        far = max(max(abs(o.x) for _, o in poses), max(abs(o.z) for _, o in poses))
        if far > S:
            k = S / far
            poses = [(r, Vector((o.x * k, o.y, o.z * k))) for r, o in poses]

# (then the loop: the last frames eased into the first - after the drift, so the travel never comes back into the hips)
if LOOP and not looped_already and BLEND > 0 and len(poses) > BLEND + 2:
    first = poses[0]
    n = len(poses)
    for k in range(BLEND):
        i = n - BLEND + k
        a = (k + 1) / (BLEND + 1)
        a = a * a * (3 - 2 * a)
        rots = { p: poses[i][0][p].to_quaternion().slerp(first[0][p].to_quaternion(), a).to_matrix() for p in poses[i][0] }
        poses[i] = (rots, poses[i][1].lerp(first[1], a))
        if FREE: slides[i] = { p: slides[i][p].lerp(slides[0][p], a) for p in slides[i] }
if FREE:  # (the cap, eased in so a limb never stops dead against it)
    soft = lambda d: d if d < FREE_MAX * 0.6 else FREE_MAX * (0.6 + 0.4 * math.tanh((d / FREE_MAX - 0.6) / 0.4))
    slides = [{ p: (v * (soft(v.length) / v.length) if v.length > 1e-6 else v) for p, v in S.items() } for S in slides]
    # (the soles stay on the floor, 3 studs under the root: a tilted leg block is lifted until its lowest corner is back
    # up, its top going into the Torso. not when the game lowers the body itself: --no-rise, --hips-y)
    if R6 and '--no-rise' not in argv and '--hips-y' not in argv:
        for (rots, hips), S in zip(poses, slides):
            T = RC['Torso'] @ rots['Torso'] @ RC['Torso'].transposed()
            for p, x in (('Left Leg', -1), ('Right Leg', 1)):
                R = RC[p] @ rots[p] @ RC[p].transposed()
                c = Vector((x, -1, 0)) + S[p]
                low = min((hips + T @ (c + R @ Vector((a - 0.5 * x, -2, b)))).y for a in (-0.5, 0.5) for b in (-0.5, 0.5))
                if low < -3.05: S[p] = S[p] + T.transposed() @ Vector((0, min(-3.05 - low, 0.6), 0))
    for (rots, _), S in zip(poses, slides): rots['slide'] = S

# ---------------------------------------------------------------- the .rbxmx
ref = [0]
def nref():
    ref[0] += 1
    return 'RBX%08X' % ref[0]
def cf_xml(name, pos, R):
    v = [pos.x, pos.y, pos.z] + [R[i][j] for i in range(3) for j in range(3)]
    tags = ['X', 'Y', 'Z', 'R00', 'R01', 'R02', 'R10', 'R11', 'R12', 'R20', 'R21', 'R22']
    return '<CoordinateFrame name="%s">%s</CoordinateFrame>' % (name, ''.join('<%s>%.6f</%s>' % (t, x, t) for t, x in zip(tags, v)))
UNKEYED = { 'HumanoidRootPart', 'LowerTorso' } if UPPER else set()
if HEAD_ONLY: UNKEYED = { 'HumanoidRootPart', 'LowerTorso', 'UpperTorso', 'Torso' }
HEAD_PATH = { 'LowerTorso', 'UpperTorso', 'Torso', 'Head' }
LEGS = { 'LeftUpperLeg', 'RightUpperLeg' }
def pose_xml(part, rots, hips):
    R = Matrix.Identity(3) if part == 'HumanoidRootPart' or part in UNKEYED else rots[part]
    if R6:
        pos = RC['Torso'].transposed() @ hips if part == 'Torso' else RC[part].transposed() @ rots['slide'][part] if FREE and part in SLID else Vector((0, 0, 0))
    else:
        pos = hips if part == 'LowerTorso' and not UPPER else rots['slide'][part] if FREE and part in SLID and part not in UNKEYED else Vector((0, 0, 0))
    kids = ''.join(pose_xml(c, rots, hips) for c in TREE.get(part, []) if not (UPPER and c in LEGS) and not (HEAD_ONLY and c not in HEAD_PATH) and not (NO_ARMS and c in ARMS))
    wt = 0 if part in UNKEYED else 1
    return ('<Item class="Pose" referent="%s"><Properties><string name="Name">%s</string>%s<float name="Weight">%d</float>'
            '<token name="EasingStyle">0</token><token name="EasingDirection">0</token></Properties>%s</Item>') % (nref(), part, cf_xml('CFrame', pos, R), wt, kids)
def warp(t):
    if not WARP: return t
    if t <= WARP[0][0]: return WARP[0][1] + (t - WARP[0][0])
    for (s0, d0), (s1, d1) in zip(WARP, WARP[1:]):
        if t <= s1: return d0 + (t - s0) * (d1 - d0) / (s1 - s0)
    return WARP[-1][1] + (t - WARP[-1][0])
items = []
for i, (rots, hips) in enumerate(poses):
    t = warp((frames[i] - frames[0]) / fps)
    items.append('<Item class="Keyframe" referent="%s"><Properties><string name="Name">Keyframe</string><float name="Time">%.5f</float></Properties>%s</Item>'
                 % (nref(), t, pose_xml('HumanoidRootPart', rots, hips)))
length = warp((frames[-1] - frames[0]) / fps) + (EVERY / fps if LOOP else 0)
if LOOP:  # (the loop's last key: the first pose again at the full length, so the track's Length is the whole cycle)
    rots, hips = poses[0]
    items.append('<Item class="Keyframe" referent="%s"><Properties><string name="Name">Keyframe</string><float name="Time">%.5f</float></Properties>%s</Item>'
                 % (nref(), length, pose_xml('HumanoidRootPart', rots, hips)))
xml = ('<roblox xmlns:xmime="http://www.w3.org/2005/05/xmlmime" version="4"><Item class="KeyframeSequence" referent="%s"><Properties>'
       '<string name="Name">%s</string><bool name="Loop">%s</bool><token name="Priority">%d</token></Properties>%s</Item></roblox>'
       % (nref(), NAME, 'true' if LOOP else 'false', PRIORITY, ''.join(items)))
binary = out.lower().endswith('.rbxm')
xml_path = out + 'x' if binary else out
open(xml_path, 'w', encoding='utf-8').write(xml)
if binary:
    import os, subprocess
    rojo = os.environ.get('ROJO') or os.path.join(os.path.expanduser('~'), '.aftman', 'tool-storage', 'rojo-rbx', 'rojo', '7.7.1', 'rojo.exe')
    proj = out + '.project.json'
    open(proj, 'w', encoding='utf-8').write(json.dumps({ 'name': NAME, 'tree': { '$path': os.path.basename(xml_path) } }))
    subprocess.run([rojo, 'build', proj, '-o', out], check=True)
    os.remove(proj)

# ---------------------------------------------------------------- the summary
turn = {}
for rots, _ in poses:
    for p, R in rots.items():
        if p == 'slide': continue
        turn[p] = max(turn.get(p, 0), math.degrees(R.to_quaternion().angle))
xs = [o.x for _, o in poses]; ys = [o.y for _, o in poses]; zs = [o.z for _, o in poses]
summary = { 'name': NAME, 'rig': RIG, 'action': act.name if JS is None else None, 'keyframes': len(items), 'length': round(length, 3), 'fps': fps, 'looped_already': looped_already,
            'scale_studs_per_m': round(scale, 3), 'hips_sway_studs': { 'x': [round(min(xs), 3), round(max(xs), 3)], 'y': [round(min(ys), 3), round(max(ys), 3)], 'z': [round(min(zs), 3), round(max(zs), 3)] },
            'largest_turn_deg': { p: round(v, 1) for p, v in sorted(turn.items(), key=lambda kv: -kv[1]) } }
if FREE:
    summary['largest_slide_studs'] = { p: round(max(S[p].length for S in slides), 2) for p in SLID }
print('MIXAMO_R15 ' + json.dumps(summary))
