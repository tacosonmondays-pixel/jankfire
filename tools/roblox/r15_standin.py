# A plain R15 stand-in for preview renders (28 Nov 2026, HOUSE HUNT's items and furniture: "measure against the R15
# avatar"): the place's own R15 rig (part sizes and joint attachments as tools/roblox/finisher_r15.py read them, 19 Nov)
# solved forward from a pose, every part a soft block. Roblox axes (x right, y up, the body facing -z), studs.
#   cf = body(model, M, pose)     M: where the HumanoidRootPart stands (its middle is 3 studs up when standing)
#   pose: {joint name: a turn (4 x 4)}, e.g. {'RightShoulder': Rx(90 degrees)} raises the right arm straight ahead
# Also an R6 stand-in (body6) and the landmark heights (LANDMARKS) used by the furniture check.
import math
from mathutils import Matrix
import arenakit as K
from arenakit import Tr, Rx

SIZE = {'HumanoidRootPart': (2, 2, 1), 'LowerTorso': (2, 0.4, 1), 'UpperTorso': (2, 1.6, 1), 'Head': (1.2, 1.2, 1.2),
        'RightUpperArm': (1, 1.1687, 1), 'RightLowerArm': (1, 1.0519, 1), 'RightHand': (1, 0.3, 1),
        'LeftUpperArm': (1, 1.1687, 1), 'LeftLowerArm': (1, 1.0519, 1), 'LeftHand': (1, 0.3, 1),
        'RightUpperLeg': (1, 1.2166, 1), 'RightLowerLeg': (1, 1.1931, 1), 'RightFoot': (1, 0.3, 1),
        'LeftUpperLeg': (1, 1.2166, 1), 'LeftLowerLeg': (1, 1.1931, 1), 'LeftFoot': (1, 0.3, 1)}
JOINTS = [('Root', 'HumanoidRootPart', 'LowerTorso', (0, -1, 0), (0, -0.2, 0)),
          ('Waist', 'LowerTorso', 'UpperTorso', (0, 0.2, 0), (0, -0.8, 0)),
          ('Neck', 'UpperTorso', 'Head', (0, 0.8, 0), (0, -0.586, 0)),
          ('RightShoulder', 'UpperTorso', 'RightUpperArm', (1, 0.563, 0), (-0.5, 0.3943, 0)),
          ('RightElbow', 'RightUpperArm', 'RightLowerArm', (0, -0.3342, 0), (0, 0.2586, 0)),
          ('RightWrist', 'RightLowerArm', 'RightHand', (0, -0.5009, 0), (0, 0.125, 0)),
          ('LeftShoulder', 'UpperTorso', 'LeftUpperArm', (-1, 0.563, 0), (0.5, 0.3943, 0)),
          ('LeftElbow', 'LeftUpperArm', 'LeftLowerArm', (0, -0.3341, 0), (0, 0.2587, 0)),
          ('LeftWrist', 'LeftLowerArm', 'LeftHand', (0, -0.5009, 0), (0, 0.125, 0)),
          ('RightHip', 'LowerTorso', 'RightUpperLeg', (0.5, -0.2, 0), (0, 0.4208, 0)),
          ('RightKnee', 'RightUpperLeg', 'RightLowerLeg', (0, -0.4009, 0), (0, 0.3792, 0)),
          ('RightAnkle', 'RightLowerLeg', 'RightFoot', (0, -0.5472, 0), (0, 0.1019, 0)),
          ('LeftHip', 'LowerTorso', 'LeftUpperLeg', (-0.5, -0.2, 0), (0, 0.4208, 0)),
          ('LeftKnee', 'LeftUpperLeg', 'LeftLowerLeg', (0, -0.4011, 0), (0, 0.379, 0)),
          ('LeftAnkle', 'LeftLowerLeg', 'LeftFoot', (0, -0.5472, 0), (0, 0.1019, 0))]
# standing, solved from the above (studs over the floor): the ones furniture is measured by
LANDMARKS = {'ankle': 0.25, 'knee': 1.18, 'hip': 2.0, 'hand': 2.15, 'waist': 2.4, 'elbow': 3.04, 'shoulder': 3.76,
             'neck': 4.0, 'eye': 4.6, 'top': 5.19}
SKIN, SHIRT, PANTS = 'd9c6aa', '8f9aa6', '5d6470'
COL = {'Head': SKIN, 'UpperTorso': SHIRT, 'LowerTorso': PANTS, 'RightUpperArm': SHIRT, 'LeftUpperArm': SHIRT,
       'RightLowerArm': SKIN, 'LeftLowerArm': SKIN, 'RightHand': SKIN, 'LeftHand': SKIN}

def solve(M, pose=None):
    pose = pose or {}
    cf = {'HumanoidRootPart': M}
    for (name, p0, p1, a0, a1) in JOINTS:
        R = pose.get(name, Matrix.Identity(4))
        cf[p1] = cf[p0] @ Tr(*a0) @ R @ Tr(*a1).inverted()
    return cf

def body(model, M, pose=None):
    cf = solve(M, pose)
    for part, P in cf.items():
        if part == 'HumanoidRootPart': continue
        sx, sy, sz = SIZE[part]
        col = COL.get(part, PANTS)
        if part == 'Head':
            K.cyl(model, col, 0, -0.6, 0, 0.6, 1.2, segs=20, bev=0.3, M=P)
        else:
            K.B(model, col, -sx / 2, -sy / 2, -sz / 2, sx / 2, sy / 2, sz / 2, bev=0.14, M=P)
    return cf

def body6(model, M):
    """an R6 stand-in standing at M (its feet on M's origin): legs 2, torso 2, head 1"""
    for (x0, y0, x1, y1, col) in ((-1, 0, 0, 2, PANTS), (0, 0, 1, 2, PANTS), (-1, 2, 1, 4, SHIRT), (-2, 2, -1, 4, SKIN), (1, 2, 2, 4, SKIN)):
        K.B(model, col, x0, y0, -0.5, x1, y1, 0.5, bev=0.14, M=M)
    K.cyl(model, SKIN, 0, 4.0, 0, 0.6, 1.2, segs=20, bev=0.3, M=M)

def stood(x, z, turn=0.0):
    """the HumanoidRootPart's matrix for a body standing at (x, 0, z), turned `turn` radians"""
    from arenakit import Ry
    return Tr(x, 3.0, z) @ Ry(turn)

def sat(x, seat_top, z, turn=0.0):
    """a seated pose: the hips on a seat whose top is seat_top (the thighs' underside on it), thighs level ahead and the
       lower legs hanging; the matrix to give body() and the pose"""
    from arenakit import Ry
    # the hip joint stands half a thigh (0.5) above the seat; the HumanoidRootPart's middle is 1.0 over the hip joint
    M = Tr(x, seat_top + 0.5 + 1.0, z) @ Ry(turn)
    pose = {'RightHip': Rx(math.radians(90)), 'LeftHip': Rx(math.radians(90)),
            'RightKnee': Rx(math.radians(-90)), 'LeftKnee': Rx(math.radians(-90))}
    return M, pose
