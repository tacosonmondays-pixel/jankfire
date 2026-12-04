# THE HOUSE's furniture at the avatar's scale (owner, 28 Nov 2026: "a lot of furniture is super tall!!", "Beanbags look
# super ugly..", the grill "needs to get remodeled"; the vehicles session, for main). hunt_house_props.py draws the house
# 1.5x a real house (its rooms and doors are generous for the game's 30 stud/s running), and its furniture rose with it:
# worktops at 5.4, chair seats at 3.2, dining tables at 5.4, beds at 4.9, against an R15 player 5.2 tall (hip 2.0, elbow
# 3.0: r15_standin.LANDMARKS). hunt-mode's SQUASH (28 Nov) brought the tall storage down; this brings down the rest:
#   seats      1.5 (an R15's thighs level, feet near the floor), counter stools 2.25
#   tables     3.1 (a seated R15's elbow; and 2.7 clear under them, so a lying hider, 2.4 tall, still rolls under: the
#              house's rule for beds and tables), desks and nook tables the same
#   worktops   3.2 (a standing R15's elbow), sideboards and dressers 3.0, coffee tables 1.4, media units 1.8
#   beds       3.85 on top with 2.7 clear under (the hide rule again; a real bed would be about 2.1)
#   bath 2.0, toilet seat 1.45, basins 3.2, the shower's glass 7.5; the garage's bench 3.2, chest freezer 3.05, washer 3.3
# Footprints stay as they were (so the layout's checks, doors, spots and paths stay valid); pieces that stand against a wall
# keep their back on it. Same palette and language as hunt_house_props (chunky bevelled boxes, flat quiet colours).
# New: the beanbag (one soft fused mesh, SDF, with folds and two seams), the grill (a barrel cart grill whose lid is its own
# hinged piece, hx_grilllid, and whose coal bed has its own glow piece, hx_grillember).
#
# How hunt-mode takes it (it owns the house's files; nothing here edits them):
#   hunt_house_props.py   DRAW.update(hunt_house_props2.DRAW2) (and draw() skips SQUASH for kinds in DRAW2: piano)
#   hunt_house_layout.py  KINDS.update(KINDS2) before the F(...) lines; the worktop props' y 5.4 -> WORKTOP (3.2)
#   HuntBuild.luau        SEATS2, BEDS2 tops, FUNSIZE2, the store tables' top (STORE_TOP), the grill's lid and glow
#                         (GRILL: hinge, fire spot), all printed by `py tools/roblox/hunt_house_props2.py`
#   hunt_house_models.py  templates(): GRILL_TEMPLATES (the lid and the glow), drawn by templates2()
import math
import arenakit as K
from arenakit import Tr, Ry, Rx, Rz
import hunt_house_props as P0
from hunt_house_props import (OAK, WALNUT, PINE, BIRCH, WHITE, OFFWHITE, CREAM, SOFA, SOFA2, CUSHION, DARK, STEEL, CHROME,
                              APPLIANCE, DUVET, BLANKET, PILLOW, STONE, KICK, SLATE, CANVAS, CAB, CABDOOR, CHAIRWOOD, M_)

B, C = P0.B, P0.C
SEAT, TOP, CLEAR, WORKTOP = 1.5, 3.1, 2.7, 3.2
D = math.radians

# ---------------------------------------------------------------- living
SOFA3_W, SOFA2_W, ARM_W = 14.0, 9.5, 5.6   # (narrower than their 18 / 12 / 7 slots, centred in them: at the avatar's height the
                                         #  old widths read as low benches; a seat is 3.9 wide, an R15 with its arms 4)
def seat_xs(w):
    n = int(round(w / 4.6)) or 1; cw = (w - 2.2) / n
    return [-w / 2 + 1.1 + (i + 0.5) * cw for i in range(n)], cw

def sofa(M, w, col=SOFA):
    # back on the wall at z -3.5 as before; 4.5 deep now (the old seat was 5.3 deep: a player sat a stud off the back)
    hw = w / 2
    for sx in (-1, 1):
        for z in (-3.0, 0.5): B(WALNUT, sx * (hw - 0.9) - 0.3, 0, z - 0.3, sx * (hw - 0.9) + 0.3, 0.35, z + 0.3, M, bev=0.1)
    B(col, -hw + 0.5, 0.3, -3.3, hw - 0.5, 1.05, 0.9, M, bev=0.35)                    # the base
    xs, cw = seat_xs(w); n = len(xs)
    for i in range(n):                                                               # seat cushions
        x0 = -hw + 1.1 + i * cw
        B(col, x0 + 0.08, 1.05, -2.3, x0 + cw - 0.08, SEAT, 1.0, M, bev=0.3)
    B(col, -hw, 0.3, -3.5, hw, 3.3, -2.3, M, bev=0.45)                               # the back
    for sx in (-1, 1):                                                               # the arms
        B(col, sx * hw - (1.1 if sx > 0 else 0), 0.3, -3.5, sx * hw + (0 if sx > 0 else 1.1), 2.2, 1.0, M, bev=0.4)
    for i in range(n):                                                               # back cushions
        x0 = -hw + 1.1 + i * cw
        B(CUSHION if col == SOFA2 else col, x0 + 0.12, SEAT, -2.35, x0 + cw - 0.12, 3.05, -1.75, M, bev=0.3)

def armchair(M): sofa(M, ARM_W, SOFA2)

def sectional(M):
    sofa(M @ Tr(0, 0, -4.5), 22.0)                                                   # (its back at z -8)
    B(SOFA, 4.0, 0.3, -3.6, 9.9, 1.05, 7.8, M, bev=0.35)                             # the chaise
    B(SOFA, 4.1, 1.05, -3.6, 9.9, SEAT, 7.9, M, bev=0.3)
    B(SOFA, 9.9, 0.3, -8.0, 11.0, 2.2, 8.0, M, bev=0.4)                              # its outer arm

def coffee(M):
    B(WALNUT, -5, 1.0, -3, 5, 1.4, 3, M, bev=0.18)
    B(WALNUT, -4.4, 0.2, -2.4, 4.4, 0.36, 2.4, M, bev=0.08)
    P0.legs4(WALNUT, 5, 3, 1.0, M, t=0.55, inset=0.55)

def media(M):
    B(DARK, -7.6, 0, -1.5, 7.6, 0.25, 1.5, M, bev=0.05)
    B(WALNUT, -8, 0.25, -1.75, 8, 1.8, 1.75, M, bev=0.18)
    for x in (-5.4, 0, 5.4): B(OAK, x - 2.5, 0.42, 1.62, x + 2.5, 1.63, 1.8, M, bev=0.07)

def pingpong(M):
    B('4d6b5a', -7.5, 2.85, -4.25, 7.5, 3.15, 4.25, M, bev=0.08)                     # (2.85 clear under it)
    B(WHITE, -0.08, 3.15, -4.25, 0.08, 3.19, 4.25, M, bev=0.0)
    B(DARK, -0.12, 3.15, -4.6, 0.12, 3.75, 4.6, M, bev=0.04)                         # the net
    for x in (-6, 6):
        B(DARK, x - 0.4, 0, -3.4, x + 0.4, 2.85, -2.6, M, bev=0.12); B(DARK, x - 0.4, 0, 2.6, x + 0.4, 2.85, 3.4, M, bev=0.12)
        B(DARK, x - 0.35, 0.3, -3.0, x + 0.35, 0.6, 3.0, M, bev=0.08)

def piano(M):
    # an upright: 4.4 tall (1.25 m), the keys at 2.65 (a seated R15's hands), its bench seat at 1.5
    PI = '2e2c2b'
    B(PI, -5, 0, -2, 5, 4.4, 0.4, M, bev=0.25)
    B(PI, -5, 2.2, 0.4, 5, 2.5, 1.95, M, bev=0.12)                                   # the keybed
    B(WHITE, -4.6, 2.5, 0.5, 4.6, 2.66, 1.85, M, bev=0.04)
    for i in range(14):
        if i % 7 in (2, 6): continue
        B('1d1c1c', -4.4 + i * 0.66, 2.66, 0.6, -4.12 + i * 0.66, 2.78, 1.25, M, bev=0.02)
    for sx in (-1, 1): B(PI, sx * 4.7 - 0.3, 0, 0.4, sx * 4.7 + 0.3, 2.3, 1.9, M, bev=0.08)   # the cheeks / legs
    B(PI, -4.6, 3.0, 0.38, 4.6, 3.9, 0.5, M, bev=0.05)                               # the music rest
    B(PI, -3, 0, 3.2, 3, SEAT, 4.6, M, bev=0.18)                                     # the bench

def toychest(M):
    B(PINE, -3, 0, -1.5, 3, 1.45, 1.5, M, bev=0.25)
    B(BIRCH, -3.1, 1.45, -1.6, 3.1, 1.8, 1.6, M, bev=0.18)
    for sx in (-1, 1): B(DARK, sx * 3.05 - 0.12, 0.8, -0.45, sx * 3.05 + 0.12, 1.15, 0.45, M, bev=0.04)

# ---------------------------------------------------------------- the beanbag: one soft fused mesh
BEAN, BEAN_SEAM = '6d8b88', '5c7673'

def _bean_field():
    import numpy as np
    import sdf_kit as SD
    base = SD.ellipsoid((0.0, 1.0, 0.15), (2.15, 1.05, 1.95))
    back = SD.ellipsoid((0.0, 2.0, -1.05), (1.8, 1.4, 0.95))
    sack = SD.union(base, back, k=0.7)
    dip = SD.ellipsoid((0.0, 2.45, 0.45), (1.3, 1.25, 1.2))
    seat = SD.carve(sack, dip, k=0.55)                         # the hollow you sit in
    floor = SD.half((0, -1, 0), -0.02)                         # (flat on the floor: y > 0.02)
    body = SD.intersect(seat, floor, k=0.3)
    def f(p):
        d = body(p)
        # gentle folds: shallow creases round the lower sack and a few across the front of the seat, fading out high up
        a = np.arctan2(p[:, 2], p[:, 0])
        low = np.clip((1.35 - p[:, 1]) / 1.0, 0.0, 1.0)
        d = d + 0.045 * low * np.sin(7.0 * a + 0.6 * p[:, 1])
        front = np.clip((p[:, 2] - 0.3) / 1.2, 0.0, 1.0) * np.clip((p[:, 1] - 0.6) / 0.8, 0.0, 1.0)
        d = d + 0.03 * front * np.sin(5.5 * p[:, 0])
        # the seams: a shallow groove round its waist and one over its back, top to bottom
        g1 = np.exp(-((p[:, 1] - 0.95) / 0.05) ** 2)
        g2 = np.exp(-(p[:, 0] / 0.05) ** 2) * np.clip((-0.35 - p[:, 2]) / 0.3, 0.0, 1.0) * (p[:, 1] > 1.0)
        return d + 0.022 * np.maximum(g1, g2)
    def cls(p):
        s1 = np.abs(p[:, 1] - 0.95) < 0.055
        s2 = (np.abs(p[:, 0]) < 0.055) & (p[:, 2] < -0.5) & (p[:, 1] > 1.0)
        return np.where(s1 | s2, 1, 0)
    return f, cls

def beanbag(M):
    import sdf_kit as SD
    from mathutils import Vector
    import bmesh
    f, cls = _bean_field()
    pieces = SD.mesh_paint(f, cls, ['bag', 'seam'], (-2.5, -0.1, -2.2), (2.5, 3.5, 2.4), h=0.075, tris=1400, floor=60, name='bean')
    for lab, col in (('bag', BEAN), ('seam', BEAN_SEAM)):
        bm = pieces[lab]
        for v in bm.verts:
            x, y, z = v.co
            v.co = Vector((x, z, -y))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        # (4 Dec 2026, the room critic: "the beanbag looks glassy and see-through": an open shell's recalc can turn it
        # inside out; the bag's faces must point away from its middle)
        ctr = sum((v.co for v in bm.verts), Vector()) / max(1, len(bm.verts))
        out_ = sum(((f.calc_center_median() - ctr).dot(f.normal) * f.calc_area()) for f in bm.faces)
        if out_ < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        K.put(M_, 'plastic', col, bm, M)

# ---------------------------------------------------------------- kitchen and dining
def counter(M, w=4.0, top='d9d4ca'):
    hw = w / 2
    B(KICK, -hw, 0, -1.6, hw, 0.35, 1.4, M, bev=0.05)
    B(CAB, -hw, 0.35, -2, hw, 2.85, 1.6, M, bev=0.1)
    B(CABDOOR, -hw + 0.2, 0.5, 1.55, hw - 0.2, 2.7, 1.75, M, bev=0.08)
    B(STEEL, -0.6, 2.32, 1.75, 0.6, 2.47, 1.95, M, bev=0.05)                           # the handle (a bar near its top)
    B(top, -hw, 2.85, -2, hw, WORKTOP, 2.0, M, bev=0.07)

def island(M):
    B(CAB, -7.6, 0.35, -3.1, 7.6, 2.85, 3.1, M, bev=0.12)
    B(KICK, -7.2, 0, -2.8, 7.2, 0.35, 2.8, M, bev=0.05)
    B('d9d4ca', -8, 2.85, -3.5, 8, WORKTOP, 3.5, M, bev=0.08)
    for sx in (-1, 1): B('d9d4ca', sx * 8 - (0.45 if sx > 0 else 0), 0, -3.5, sx * 8 + (0 if sx > 0 else 0.45), 2.85, 3.5, M, bev=0.07)
    for x in (-5, 0, 5):
        B(CABDOOR, x - 2.2, 0.5, -3.25, x + 2.2, 2.3, -3.05, M, bev=0.07)
        B(CABDOOR, x - 2.2, 0.5, 3.05, x + 2.2, 2.3, 3.3, M, bev=0.07)
    B('d9d4ca', -7.6, 2.4, 3.0, 7.6, 2.85, 3.35, M, bev=0.07)                           # the drawer rail under the top
    B('d9d4ca', -7.6, 2.4, -3.35, 7.6, 2.85, -3.0, M, bev=0.07)

def stool(M):
    C(WALNUT, 0, 1.95, 0, 1.0, 0.3, M, bev=0.14)                                        # seat top 2.25: a worktop stool
    C('6e747c', 0, 0.25, 0, 0.3, 1.7, M, segs=12, bev=0.06)
    C('6e747c', 0, 0, 0, 0.95, 0.25, M, segs=18, bev=0.08)
    C('6e747c', 0, 0.85, 0, 0.75, 0.15, M, segs=16, bev=0.04)

def stove(M):
    counter(M, 5.0, '2f3135')
    B(SLATE, -2.4, 0.55, 1.7, 2.4, 2.6, 1.9, M, bev=0.07)                              # the oven door
    B('3a3e44', -1.7, 1.0, 1.85, 1.7, 2.1, 1.95, M, bev=0.05)                           # its window
    for (x, z) in ((-1.2, -0.9), (1.2, -0.9), (-1.2, 0.9), (1.2, 0.9)): C('1c1d20', x, WORKTOP, z, 0.75, 0.08, M, segs=16, bev=0.02)
    B(APPLIANCE, -2.5, 5.5, -2.0, 2.5, 6.6, 0.2, M, bev=0.18)                          # the hood (2.3 over the hob)
    B(APPLIANCE, -1.1, 6.6, -2.0, 1.1, 8.0, -0.8, M, bev=0.12)                         # its chimney

def sinkunit(M):
    counter(M, 12.0)
    B('aeb3b6', -2.8, 2.8, -1.3, 2.8, 3.25, 1.3, M, bev=0.12)                          # the basin's rim
    B('6d7276', -2.4, 2.62, -1.0, 2.4, 3.22, 1.0, M, bev=0.08)
    C(CHROME, 0, WORKTOP, -1.6, 0.22, 1.45, M, segs=10, bev=0.05)                       # the tap
    B(CHROME, -0.18, 4.4, -1.7, 0.18, 4.65, -0.75, M, bev=0.07)

def banquette(M):
    B(OFFWHITE, -6, 0, -1.5, 6, 1.1, 1.5, M, bev=0.18)
    B(KICK, -5.8, 0, 1.1, 5.8, 0.35, 1.55, M, bev=0.05)
    B(OFFWHITE, -6, 0, -1.5, 6, 3.6, -0.6, M, bev=0.22)
    B(SOFA, -5.8, 1.1, -0.6, 5.8, SEAT, 1.5, M, bev=0.28)
    for x in (-3, 3): B(CUSHION, x - 2.8, SEAT, -0.6, x + 2.8, 3.3, 0.05, M, bev=0.3)
    for sx in (-1, 1): B(OFFWHITE, sx * 6 - (0.6 if sx > 0 else 0), 0, -1.5, sx * 6 + (0 if sx > 0 else 0.6), 2.3, 1.6, M, bev=0.18)

def nooktable(M):
    B(OAK, -5, CLEAR, -2.2, 5, TOP, 2.2, M, bev=0.18)
    for x in (-3, 3):
        C(SLATE, x, 0.3, 0, 0.4, CLEAR - 0.3, M, segs=12, bev=0.06)
        B(SLATE, x - 0.55, 0, -1.7, x + 0.55, 0.3, 1.7, M, bev=0.12)

def diningtable(M):
    B(OAK, -9, CLEAR, -4, 9, TOP, 4, M, bev=0.2)
    for (x, z) in ((-8.1, -3.1), (8.1, -3.1), (-8.1, 3.1), (8.1, 3.1)): B(OAK, x - 0.4, 0, z - 0.4, x + 0.4, CLEAR, z + 0.4, M, bev=0.1)
    for sz in (-1, 1): B(OAK, -7.7, 2.45, sz * 3.1 - 0.15, 7.7, CLEAR, sz * 3.1 + 0.15, M, bev=0.05)   # the aprons
    for sx in (-1, 1): B(OAK, sx * 8.1 - 0.15, 2.45, -2.7, sx * 8.1 + 0.15, CLEAR, 2.7, M, bev=0.05)

def chair(M):
    for (x, z) in ((-1.05, -1.05), (1.05, -1.05), (-1.05, 1.05), (1.05, 1.05)): B(CHAIRWOOD, x - 0.22, 0, z - 0.22, x + 0.22, 1.15, z + 0.22, M, bev=0.07)
    B(CHAIRWOOD, -1.4, 1.15, -1.4, 1.4, 1.4, 1.4, M, bev=0.12)
    B('b9ae9c', -1.25, 1.4, -1.2, 1.25, 1.58, 1.25, M, bev=0.08)                        # the seat pad
    B(CHAIRWOOD, -1.4, 1.4, -1.4, 1.4, 3.55, -1.05, M, bev=0.15)                        # the back
    B(CHAIRWOOD, -1.2, 2.85, -1.48, 1.2, 3.35, -1.3, M, bev=0.08)                       # its rail

def sideboard(M):
    B(WALNUT, -7, 0.35, -1.5, 7, 3.0, 1.5, M, bev=0.18)
    for x in (-4.6, 0, 4.6): B(OAK, x - 2.1, 0.55, 1.42, x + 2.1, 2.8, 1.6, M, bev=0.07)
    for x in (-6.4, 6.4): B(DARK, x - 0.25, 0, -1.2, x + 0.25, 0.35, 1.2, M, bev=0.05)
    C('c6b8a0', -3.5, 3.0, 0, 0.8, 1.5, M, r2=0.55, bev=0.1)                           # a vase
    C('8d9c95', 3.0, 3.0, 0, 0.65, 0.8, M, bev=0.1)                                    # a bowl

# ---------------------------------------------------------------- bathrooms
def toilet(M):
    # close-coupled: a rounded bowl on its foot, the seat on it, the cistern sitting on the bowl's back
    C(WHITE, 0, 0, 0.35, 0.85, 0.85, M, r2=0.62, segs=18, bev=0.15)                    # the foot
    B(WHITE, -1.0, 0, -2.2, 1.0, 1.0, -0.4, M, bev=0.3)                                 # the back of the base
    B(WHITE, -1.3, 0.75, -1.45, 1.3, 1.32, 2.1, M, bev=0.48)                            # the bowl
    B(OFFWHITE, -1.28, 1.32, -1.3, 1.28, 1.45, 2.15, M, bev=0.42)                       # the seat
    B(WHITE, -1.35, 1.25, -2.5, 1.35, 2.9, -1.4, M, bev=0.3)                            # the cistern
    B(WHITE, -1.4, 2.85, -2.55, 1.4, 3.0, -1.35, M, bev=0.08)                           # its lid
    B(CHROME, -0.25, 3.0, -2.1, 0.25, 3.06, -1.8, M, bev=0.03)                          # the flush button

def basin(M):
    B(WHITE, -2, 2.45, -1.5, 2, WORKTOP, 1.5, M, bev=0.4)
    C(WHITE, 0, 0, -0.6, 0.55, 2.45, M, r2=0.4, segs=14, bev=0.08)
    C(CHROME, 0, WORKTOP, -1.1, 0.18, 0.75, M, segs=10, bev=0.04)

def vanity(M):
    B(WALNUT, -5, 0.3, -2, 5, 2.85, 1.8, M, bev=0.18)
    for x in (-2.4, 2.4): B(OAK, x - 2.2, 0.55, 1.75, x + 2.2, 2.65, 1.95, M, bev=0.07)
    B(WHITE, -5, 2.85, -2, 5, WORKTOP, 2.0, M, bev=0.1)
    for x in (-2.4, 2.4):
        B('d6d8d8', x - 1.6, 3.0, -1.2, x + 1.6, 3.26, 1.2, M, bev=0.15)
        C(CHROME, x, WORKTOP, -1.6, 0.17, 0.75, M, segs=10, bev=0.04)
    B('c9d2d6', -4.6, 4.3, -2.0, 4.6, 7.4, -1.8, M, bev=0.12)                          # the mirror (flat, no picture)
    B(WHITE, -4.9, 4.1, -2.0, 4.9, 4.3, -1.7, M, bev=0.05)

def bathtub(M):
    B(WHITE, -3.5, 0, -7.5, 3.5, 2.0, 7.5, M, bev=0.45)
    B('dfe2e2', -2.75, 0.6, -6.75, 2.75, 2.05, 6.75, M, bev=0.5)                       # the inside
    C(CHROME, 0, 2.0, -7.0, 0.2, 0.9, M, segs=10, bev=0.05)
    B(CHROME, -0.16, 2.7, -7.1, 0.16, 2.9, -6.4, M, bev=0.06)

def shower(M):
    # a corner of glass 7.5 tall on a low tray; the head over it (HuntFun's RUN: its water)
    B(WHITE, -4, 0, -4, 4, 0.25, 4, M, bev=0.1)
    B('c9d6da', -4, 0.25, -4, 4, 7.5, -3.6, M, bev=0.05, kind='glass')
    B('c9d6da', -4, 0.25, -3.6, -3.6, 7.5, 4, M, bev=0.05, kind='glass')
    B(CHROME, -0.15, 6.4, -3.6, 0.15, 6.6, -2.4, M, bev=0.05)
    C(CHROME, 0, 6.2, -2.2, 0.55, 0.2, M, segs=16, bev=0.05)

# ---------------------------------------------------------------- bedrooms
BED_TOP = 3.85

# (29 Nov, hunt-mode, the owner on the props sheet: "the bed looks really flat") the beds as soft volume, the Rivals way:
# a thick rounded mattress, ONE fused duvet (a puffed top, a turned-down fold at the head, drapes down the sides and the
# foot to ~1.75 so the legs read short), two shaped pillows, a padded headboard of tufted panels. Signed distance fields
# (sdf_kit), meshed like the beanbag. The top stays at BED_TOP (the hit boxes, the bounce and the 2.7 clear under it
# unchanged: a lying hider still rolls under, through the drape, which never collides)
def _soft_put(f, lo, hi, col, h, tris, name, M):
    import sdf_kit as SD
    from mathutils import Vector
    import bmesh
    bm = SD.mesh(f, lo, hi, h=h, tris=tris, name=name)
    for v in bm.verts:
        x, y, z = v.co
        v.co = Vector((x, z, -y))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    K.put(M_, 'plastic', col, bm, M)

def _rbox(x0, y0, z0, x1, y1, z1, r):
    import sdf_kit as SD
    return SD.slab([(z0, y0), (z1, y0), (z1, y1), (z0, y1)], (x1 - x0) / 2, r, x0=(x0 + x1) / 2)

def _soft_bed(M, hw, hl, y0, duvet, pillows=2, drape=1.0, head_fold=3.3, name='bed'):
    """the soft layer of a bed whose frame's top is at y0: the mattress, the duvet and its drapes, the pillows"""
    import numpy as np
    import sdf_kit as SD
    yt = y0 + 0.85                                                     # the duvet's top (BED_TOP over a frame at 3.0)
    _soft_put(_rbox(-hw + 0.22, y0 - 0.05, -hl + 0.22, hw - 0.22, y0 + 0.55, hl - 0.22, 0.26),
              (-hw, y0 - 0.2, -hl), (hw, y0 + 0.7, hl), 'ece8de', 0.07, 1200, name + '_mat', M)
    zh = -hl + head_fold
    yd = yt - drape                                                    # how low the drapes hang
    top = _rbox(-hw - 0.04, yt - 0.34, zh, hw + 0.04, yt, hl + 0.1, 0.16)
    puff = SD.ellipsoid((0.0, yt - 0.1, (zh + hl) / 2), (hw * 0.82, 0.2, (hl - zh) * 0.48))
    sides = [_rbox(sx * (hw + 0.02) - 0.08, yd, zh, sx * (hw + 0.02) + 0.08, yt - 0.05, hl + 0.08, 0.06) for sx in (-1, 1)]
    foot = _rbox(-hw - 0.06, yd, hl + 0.0, hw + 0.06, yt - 0.05, hl + 0.16, 0.06)
    roll = SD.capsule((-hw - 0.02, yt - 0.05, zh + 0.12), (hw + 0.02, yt - 0.05, zh + 0.12), 0.26)
    body = SD.union(top, puff, *sides, foot, roll, k=0.22)
    def f(p):
        d = body(p)
        # soft folds down the drapes, fading out toward the top
        low = np.clip((yt - 0.3 - p[:, 1]) / max(0.3, drape - 0.3), 0.0, 1.0)
        return d + 0.035 * low * np.sin(3.1 * (p[:, 0] + p[:, 2]))
    _soft_put(f, (-hw - 0.4, yd - 0.15, zh - 0.5), (hw + 0.4, yt + 0.3, hl + 0.5), duvet, 0.07, 3600, name + '_duvet', M)
    n = max(1, pillows); pw = (2 * hw - 1.2) / n
    for k in range(n):
        xc = -hw + 0.6 + pw * (k + 0.5)
        core = _rbox(xc - pw * 0.42, y0 + 0.5, -hl + 0.75, xc + pw * 0.42, y0 + 0.95, -hl + 2.55, 0.2)
        pil = SD.union(core, SD.ellipsoid((xc, y0 + 0.78, -hl + 1.65), (pw * 0.44, 0.3, 0.92)), k=0.18)
        _soft_put(pil, (xc - pw * 0.6, y0 + 0.3, -hl + 0.4), (xc + pw * 0.6, y0 + 1.25, -hl + 2.9), PILLOW, 0.045, 700, name + '_pil%d' % k, M)

def bed(M, w, l, head=6.0, frame=WALNUT, duvet='dcd6ca', name='bed'):   # (29 Nov, hunt-mode: DUVET e6e2d8 blew out under the
                                                                          #  bedroom lamp in Studio: a greyer, warmer off-white lets the puff show)
    hw, hl = w / 2, l / 2
    for (x, z) in ((-hw + 0.55, -hl + 0.55), (hw - 0.55, -hl + 0.55), (-hw + 0.55, hl - 0.55), (hw - 0.55, hl - 0.55)):
        B(frame, x - 0.42, 0, z - 0.42, x + 0.42, CLEAR, z + 0.42, M, bev=0.12)
    B(frame, -hw, CLEAR, -hl, hw, BED_TOP - 0.85, hl, M, bev=0.18)                       # the frame (2.7 clear under it)
    _soft_bed(M, hw, hl, BED_TOP - 0.85, duvet, pillows=2, drape=2.1, name=name)
    # the headboard: a wooden back and a padded front of tufted panels (one SDF, the channels left open)
    B(frame, -hw - 0.3, 0, -hl - 0.65, hw + 0.3, head, -hl - 0.15, M, bev=0.28)
    import sdf_kit as SD
    npn = 4 if w > 12 else 3
    pw = (w - 0.4) / npn
    panels = [_rbox(-hw + 0.2 + k * pw + 0.05, BED_TOP - 0.2, -hl - 0.3, -hw + 0.2 + (k + 1) * pw - 0.05, head - 0.4, -hl + 0.12, 0.26)
              for k in range(npn)]
    _soft_put(SD.union(*panels, k=0.0), (-hw - 0.2, BED_TOP - 0.5, -hl - 0.6), (hw + 0.2, head, -hl + 0.5), SOFA, 0.05, 1600, name + '_head', M)

def bedking(M): bed(M, 14, 17, 6.0, name='bedking')
def beddouble(M): bed(M, 11, 15, 5.6, OAK, 'dcd8cc', name='beddouble')

BUNK_TOPS = (3.9, 7.8)
def bunk(M):
    for (x, z) in ((-3.6, -7.1), (3.6, -7.1), (-3.6, 7.1), (3.6, 7.1)): B(PINE, x - 0.4, 0, z - 0.4, x + 0.4, 9.4, z + 0.4, M, bev=0.12)
    for (yd, duv, t) in ((CLEAR, '8aa0a8', BUNK_TOPS[0]), (6.6, 'b9a07e', BUNK_TOPS[1])):
        B(PINE, -4, yd, -7.5, 4, t - 0.85, 7.5, M, bev=0.15)                            # the deck
        _soft_bed(M, 3.7, 7.25, t - 0.85, duv, pillows=1, drape=0.95 if yd < 5 else 0.75, head_fold=2.6, name='bunk%d' % int(yd))
    B(PINE, -4, 8.2, -7.5, 4, 8.8, -7.0, M, bev=0.08); B(PINE, -4, 8.2, 7.0, 4, 8.8, 7.5, M, bev=0.08)
    B(PINE, 3.6, 8.2, -7.1, 4.0, 8.8, 2.0, M, bev=0.08)                                 # the top bunk's rail
    for y in (1.3, 2.6, 3.9, 5.2, 6.5): B(PINE, 3.7, y, 3.4, 4.2, y + 0.3, 6.8, M, bev=0.06)   # the ladder's rungs

def nightstand(M):
    B(WALNUT, -1.75, 0, -1.5, 1.75, 2.0, 1.5, M, bev=0.18)
    B(OAK, -1.5, 1.05, 1.4, 1.5, 1.85, 1.6, M, bev=0.07)
    C(CREAM, 0.4, 2.0, -0.3, 0.55, 0.22, M, bev=0.05); C(STEEL, 0.4, 2.22, -0.3, 0.09, 0.75, M, segs=8, bev=0.02)
    C(CREAM, 0.4, 2.85, -0.3, 0.8, 0.95, M, r2=0.55, bev=0.07)

def dresser(M):
    B(OAK, -5, 0.3, -1.75, 5, 3.0, 1.75, M, bev=0.18)
    for y in (0.5, 1.35, 2.2):
        for x in (-2.45, 2.45): B(BIRCH, x - 2.3, y, 1.7, x + 2.3, y + 0.7, 1.9, M, bev=0.07)
    for x in (-4.6, 4.6): B(DARK, x - 0.3, 0, -1.5, x + 0.3, 0.3, 1.5, M, bev=0.05)

def desk(M):
    B(OAK, -6, CLEAR, -3, 6, TOP, 3, M, bev=0.18)
    for x in (-5.5, 5.5): B(WHITE, x - 0.5, 0, -2.8, x + 0.5, CLEAR, 2.8, M, bev=0.12)
    B(WHITE, 2.0, 0.3, -2.8, 5.0, CLEAR, 2.6, M, bev=0.12)                              # the drawers
    for y in (0.5, 1.25, 2.0): B('e6e2da', 2.15, y, 2.55, 4.85, y + 0.6, 2.7, M, bev=0.05)
    B(DARK, -2.2, TOP + 0.3, -2.4, 2.2, TOP + 2.0, -2.1, M, bev=0.1)                   # a screen
    B('2f3236', -1.9, TOP + 0.5, -2.12, 1.9, TOP + 1.8, -2.05, M, bev=0.02)
    B(DARK, -0.3, TOP, -2.6, 0.3, TOP + 0.45, -2.0, M, bev=0.05)
    B(DARK, -1.3, TOP, -1.0, 1.3, TOP + 0.1, -0.2, M, bev=0.04)                         # the keyboard

def officechair(M):
    C(DARK, 0, 0, 0, 1.25, 0.3, M, segs=10, bev=0.08)
    C(STEEL, 0, 0.3, 0, 0.18, 0.85, M, segs=8, bev=0.04)
    B('4b5157', -1.3, 1.1, -1.3, 1.3, 1.55, 1.3, M, bev=0.25)
    B('4b5157', -1.2, 1.75, -1.6, 1.2, 3.7, -1.1, M, bev=0.3)
    B(STEEL, -0.15, 1.2, -1.45, 0.15, 1.9, -1.2, M, bev=0.04)

def filing(M):
    B('9aa0a6', -1.5, 0, -2, 1.5, 3.4, 2, M, bev=0.14)
    for (y0, y1) in ((0.3, 1.6), (1.8, 3.1)):
        B('aeb4b9', -1.3, y0, 1.95, 1.3, y1, 2.1, M, bev=0.06)
        B(STEEL, -0.5, y1 - 0.45, 2.1, 0.5, y1 - 0.3, 2.25, M, bev=0.04)

def shoeisland(M):
    B(WHITE, -4, 0, -2.5, 4, 2.7, 2.5, M, bev=0.18); B(OAK, -4.2, 2.7, -2.7, 4.2, 3.0, 2.7, M, bev=0.14)

def pooltable(M):
    B('4f6e5f', -6.4, 2.75, -3.4, 6.4, 3.0, 3.4, M, bev=0.08)                          # the cloth
    B(WALNUT, -7, 2.4, -4, 7, 3.25, -3.4, M, bev=0.18); B(WALNUT, -7, 2.4, 3.4, 7, 3.25, 4, M, bev=0.18)
    B(WALNUT, -7, 2.4, -4, -6.4, 3.25, 4, M, bev=0.18); B(WALNUT, 6.4, 2.4, -4, 7, 3.25, 4, M, bev=0.18)
    B(WALNUT, -6, 0, -3, 6, 2.4, 3, M, bev=0.35)
    for (x, z, c) in ((-2, 0.5, 'e8e4da'), (2.5, -1, 'c8643c'), (3.2, 0.6, '3c5a8c'), (1.8, 1.4, 'd0a23c')):
        C(c, x, 3.0, z, 0.3, 0.58, M, segs=12, bev=0.22)

def bench(M):
    B(OAK, -4, 1.2, -1.25, 4, SEAT, 1.25, M, bev=0.15)
    for x in (-3.4, 3.4): B(OAK, x - 0.3, 0, -1.0, x + 0.3, 1.2, 1.0, M, bev=0.08)
    B(OAK, -3.4, 0.35, -0.9, 3.4, 0.55, 0.9, M, bev=0.06)

# ---------------------------------------------------------------- the garage
def workbench(M):
    B(OAK, -7, 2.85, -2, 7, WORKTOP, 2, M, bev=0.15)
    for x in (-6.4, 6.4): B('7a7f84', x - 0.4, 0, -1.6, x + 0.4, 2.85, 1.6, M, bev=0.08)
    B('7a7f84', -6.4, 0.6, -1.6, 6.4, 0.9, 1.6, M, bev=0.05)
    B('9aa0a6', -6.8, WORKTOP, -2.0, 6.8, 7.4, -1.7, M, bev=0.08)                      # the pegboard
    B('b85c3c', -4, WORKTOP, -1.2, -1.8, 4.0, 0.4, M, bev=0.2)                          # a toolbox
    B(DARK, 1.5, WORKTOP, -0.8, 3.3, 3.65, 0.8, M, bev=0.12)

def freezer(M):
    B(APPLIANCE, -4, 0, -2.25, 4, 2.75, 2.25, M, bev=0.3); B('dcdad3', -4.05, 2.75, -2.3, 4.05, 3.05, 2.3, M, bev=0.2)
    B(STEEL, -1.0, 2.55, 2.3, 1.0, 2.7, 2.45, M, bev=0.04)

WASHER_TOP = 3.3
def _rod(model, col, a, b, r, M, segs=6, bev=0.0, kind='plastic'):
    from mathutils import Vector
    a, b = Vector(a), Vector(b)
    d = b - a
    q = Vector((0, 1, 0)).rotation_difference(d.normalized())
    K.cyl(model, col, 0, 0, 0, r, d.length, segs=segs, bev=bev, kind=kind, M=M @ Tr(*a) @ q.to_matrix().to_4x4())

def _ring(model, col, R, r, M, seg=28, rseg=8, kind='plastic'):
    """a torus round +y (in the x-z plane)"""
    import bmesh
    bm = bmesh.new()
    rings = [[bm.verts.new(((R + r * math.cos(2 * math.pi * j / rseg)) * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * j / rseg),
                            (R + r * math.cos(2 * math.pi * j / rseg)) * math.sin(2 * math.pi * i / seg))) for j in range(rseg)] for i in range(seg)]
    for i in range(seg):
        A_, B_ = rings[i], rings[(i + 1) % seg]
        for j in range(rseg): bm.faces.new((A_[j], A_[(j + 1) % rseg], B_[(j + 1) % rseg], B_[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K.put(model, kind, col, bm, M)

def _lathe(model, col, prof, M, segs=24, kind='plastic'):
    import bmesh
    bm = bmesh.new()
    rings = []
    for r, h in prof:
        if r < 1e-5: rings.append([bm.verts.new((0, h, 0))])
        else: rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / segs), h, r * math.sin(2 * math.pi * i / segs))) for i in range(segs)])
    for a_, b_ in zip(rings, rings[1:]):
        for i in range(segs):
            j = (i + 1) % segs
            if len(a_) > 1 and len(b_) > 1: bm.faces.new((a_[i], a_[j], b_[j], b_[i]))
            elif len(a_) > 1: bm.faces.new((a_[i], a_[j], b_[0]))
            elif len(b_) > 1: bm.faces.new((a_[0], b_[j], b_[i]))
    if len(rings[0]) > 1: bm.faces.new(rings[0][::-1])
    if len(rings[-1]) > 1: bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K.put(model, kind, col, bm, M)

def washer(M, h=WASHER_TOP, model=None):
    # a front loader: a rounded cabinet on four feet, a round door (a chunky grey ring round a domed glass, a handle),
    # a detergent drawer, a backsplash with a dial and two buttons. HuntFun's glass dome sits on the door's middle: the
    # anchor's middle, 0.1 up (h / 2 + 0.1)
    mdl = model or M_
    W_ = APPLIANCE
    K.B(mdl, W_, -2.45, 0.18, -2.45, 2.45, h, 2.4, bev=0.35, M=M)
    for (x, z) in ((-2.0, -2.0), (2.0, -2.0), (-2.0, 2.0), (2.0, 2.0)): K.cyl(mdl, '8f9499', x, 0, z, 0.22, 0.2, segs=10, bev=0.05, M=M)
    cy = h / 2 + 0.1
    dr = min(1.5, cy - 0.35)                                     # the door ring's outer radius
    Md = M @ Tr(0, cy, 2.4) @ Rx(D(90))                          # (the ring round +y turned to face +z)
    _lathe(mdl, 'b9bec3', [(dr - 0.02, -0.02), (dr, 0.08), (dr - 0.05, 0.28), (dr - 0.2, 0.34), (dr - 0.32, 0.3), (dr - 0.38, 0.12), (dr - 0.38, -0.02)], Md, segs=32)   # the thick ring
    _ring(mdl, '8a9096', dr - 0.36, 0.05, Md @ Tr(0, 0.12, 0), seg=30, rseg=6)                                                  # its chrome lip
    _lathe(mdl, '3c4a55', [(0.0, 0.1), (dr * 0.45, 0.08), (dr - 0.38, 0.0), (dr - 0.38, -0.04), (0.0, -0.04)], Md, segs=28, kind='glass')   # the dark glass, set back
    K.B(mdl, '8f9499', dr - 0.12, cy - 0.45, 2.45, dr + 0.18, cy + 0.45, 2.75, bev=0.1, M=M)   # the handle on its right
    K.B(mdl, '6f7479', -2.25, h - 0.8, 2.3, -0.75, h - 0.2, 2.42, bev=0.06, M=M)       # the drawer's recess
    K.B(mdl, 'dcdad3', -2.18, h - 0.74, 2.32, -0.82, h - 0.26, 2.46, bev=0.06, M=M)     # the drawer
    K.B(mdl, '8f9499', -1.85, h - 0.6, 2.44, -1.15, h - 0.5, 2.52, bev=0.04, M=M)       # its pull
    # the console: one raised block along the back of the top, its face sloping toward you (display, dial, buttons on it)
    Mc = M @ Tr(0, h - 0.1, -2.45) @ Rx(D(-24))
    K.B(mdl, W_, -2.45, 0.0, 0.0, 2.45, 0.75, 1.0, bev=0.28, M=Mc)
    K.B(mdl, '3e4247', -1.9, 0.18, 0.96, 1.2, 0.5, 1.04, bev=0.05, M=Mc)                 # the display strip
    K.cyl(mdl, 'c9ccce', 0, 0, 0, 0.25, 0.14, segs=16, bev=0.05, M=Mc @ Tr(1.75, 0.36, 0.98) @ Rx(D(90)))   # the dial
    for x in (-1.3, -0.7): K.cyl(mdl, '8f9499', 0, 0, 0, 0.1, 0.07, segs=10, bev=0.03, M=Mc @ Tr(x, 0.6, 0.98) @ Rx(D(90)))

def golfbag(M):
    C('3f5a4c', 0, 0, 0, 0.75, 3.0, M, segs=14, bev=0.18)
    C('344a3f', 0, 2.75, 0, 0.8, 0.3, M, segs=14, bev=0.08)
    for (x, z) in ((-0.3, -0.22), (0.24, -0.3), (0.0, 0.3)):
        B(STEEL, x - 0.06, 3.0, z - 0.06, x + 0.06, 3.85, z + 0.06, M, bev=0.02); B(DARK, x - 0.24, 3.75, z - 0.16, x + 0.24, 4.15, z + 0.24, M, bev=0.1)

def bins(M):
    for x in (-1.8, 1.8):
        B('4f5d55', x - 1.45, 0.15, -1.45, x + 1.45, 3.3, 1.45, M, bev=0.3); B('44514a', x - 1.6, 3.3, -1.6, x + 1.6, 3.6, 1.6, M, bev=0.18)
        for sx in (-1, 1): C(DARK, 0, 0, 0, 0.32, 0.3, M @ Tr(x + sx * 1.0, 0.32, -1.3) @ Rz(D(90)) @ Tr(0, -0.15, 0), segs=12, bev=0.06)   # wheels

# ---------------------------------------------------------------- the worktop's fun props (hunt-mode, 28 Nov: HuntFun)
def coffeemaker(M):
    # 1.6 x 2.4 x 1.6 on the worktop: a rounded dark tower at the back with a pale water window, an overhanging head
    # with its spout, a warming plate on the base and a glass carafe with a dark handle and lid, a small lit button
    DK, DK2 = '33363b', '4a4e55'
    K.B(M_, DK, -0.8, 0, -0.8, 0.8, 0.22, 0.8, bev=0.08, M=M)                       # the base
    K.B(M_, DK, -0.8, 0.2, -0.8, 0.8, 2.25, -0.25, bev=0.18, M=M)                   # the tower
    K.B(M_, 'a9b8c0', -0.5, 0.8, -0.82, 0.5, 1.9, -0.7, bev=0.05, kind='glass', M=M)   # its water window (the back)
    K.B(M_, DK, -0.8, 1.85, -0.8, 0.8, 2.4, 0.72, bev=0.2, M=M)                     # the head
    K.cyl(M_, DK2, 0, 1.68, 0.25, 0.18, 0.2, segs=12, bev=0.04, M=M)                 # the spout
    K.cyl(M_, '1f2023', 0, 0.22, 0.25, 0.55, 0.05, segs=20, bev=0.02, M=M)           # the warming plate
    _lathe(M_, 'b7c8d0', [(0.0, 0.27), (0.42, 0.27), (0.5, 0.45), (0.48, 0.9), (0.36, 1.15), (0.3, 1.3), (0.0, 1.3)], M @ Tr(0, 0, 0.25), segs=20, kind='glass')
    _lathe(M_, '3a2a20', [(0.0, 0.3), (0.44, 0.3), (0.5, 0.45), (0.49, 0.72), (0.0, 0.72)], M @ Tr(0, 0, 0.25), segs=20)   # the coffee
    K.cyl(M_, DK, 0, 1.24, 0.25, 0.33, 0.12, segs=16, bev=0.04, M=M)                  # the carafe's lid
    _rod(M_, DK, (0.0, 1.05, 0.72), (0.0, 1.05, 0.95), 0.06, M); _rod(M_, DK, (0.0, 1.05, 0.95), (0.0, 0.55, 0.95), 0.07, M)
    _rod(M_, DK, (0.0, 0.55, 0.95), (0.0, 0.55, 0.74), 0.06, M)                         # its handle
    K.cyl(M_, 'c8572e', 0, 0, 0, 0.07, 0.04, segs=10, bev=0.01, kind='neon', M=M @ Tr(0.5, 0.11, 0.8) @ Rx(D(90)))   # the button

def toaster(M):
    # 2 x 1.3 x 1.2: a rounded cream body on a dark foot, two slots on top along x at +-0.4, a lever and a dial on the side
    BODY_, DK = 'e4ddd0', '3a3c40'
    K.B(M_, DK, -0.95, 0, -0.55, 0.95, 0.12, 0.55, bev=0.05, M=M)
    K.B(M_, BODY_, -1.0, 0.1, -0.6, 1.0, 1.2, 0.6, bev=0.32, M=M)
    for x in (-0.4, 0.4):
        K.B(M_, DK, x - 0.15, 1.12, -0.44, x + 0.15, 1.23, 0.44, bev=0.05, M=M)          # the slots
        K.B(M_, 'c9ccce', x - 0.2, 1.17, -0.5, x + 0.2, 1.21, 0.5, bev=0.04, M=M)       # their rims
    K.B(M_, DK, 0.98, 0.2, -0.25, 1.06, 1.0, -0.1, bev=0.02, M=M)                        # the lever's track
    K.B(M_, DK, 0.98, 0.75, -0.32, 1.22, 0.9, -0.03, bev=0.05, M=M)                      # the lever
    K.cyl(M_, 'c9ccce', 0, 0, 0, 0.13, 0.1, segs=12, bev=0.03, M=M @ Tr(1.0, 0.45, 0.25) @ Rz(D(-90)))   # the dial

def mug(model='hx_mug', M=None):
    """hx_mug: 0.55 wide, 0.7 tall, its foot on y 0 at the origin (a cream cup, a sage band, a round handle on +x)"""
    M = M if M is not None else Tr(0, 0, 0)
    _lathe(model, 'e9e3d7', [(0.0, 0.0), (0.2, 0.0), (0.235, 0.04), (0.25, 0.65), (0.27, 0.7), (0.23, 0.7), (0.22, 0.12), (0.0, 0.12)], M, segs=18)
    K.cyl(model, '7d9a84', 0, 0.42, 0, 0.255, 0.12, segs=18, bev=0.02, M=M)
    _ring(model, 'e9e3d7', 0.14, 0.04, M @ Tr(0.32, 0.37, 0) @ Rx(D(90)), seg=14, rseg=6)
    K.cyl(model, '4a3226', 0, 0.55, 0, 0.21, 0.04, segs=16, bev=0.0, M=M)                     # the coffee

def hoop(M):
    # on the garage's front over the door: a wall plate and two struts, a framed backboard with a painted target square
    # (raised strips, nothing written), the orange rim on its mount with twelve hooks, and a real net: a diamond lattice
    # of off-white cord hanging from the hooks, tapering and sagging a little
    BOARD, FRAME, RIM, NET = 'f2f0ea', '4a4d52', 'c4673a', 'efeae0'
    B(FRAME, -1.9, 12.2, -0.25, 1.9, 13.0, 0.05, M, bev=0.08)                         # the wall plate
    for x in (-1.5, 1.5):
        _rod(M_, STEEL, (x, 12.6, 0.0), (x * 0.9, 13.4, 2.0), 0.14, M, segs=8, bev=0.03)
        _rod(M_, STEEL, (x, 12.6, 0.0), (x * 0.9, 15.8, 2.0), 0.12, M, segs=8, bev=0.03)
    B(BOARD, -3.0, 12.9, 2.0, 3.0, 17.0, 2.35, M, bev=0.12)                           # the board
    for (x0, y0, x1, y1) in ((-3.0, 16.75, 3.0, 17.0), (-3.0, 12.9, 3.0, 13.15), (-3.0, 12.9, -2.75, 17.0), (2.75, 12.9, 3.0, 17.0)):
        B(FRAME, x0, y0, 2.3, x1, y1, 2.45, M, bev=0.05)                               # its frame
    for (x0, y0, x1, y1) in ((-1.0, 15.05, 1.0, 15.2), (-1.0, 13.6, -0.85, 15.2), (0.85, 13.6, 1.0, 15.2)):
        B('c4673a', x0, y0, 2.34, x1, y1, 2.39, M, bev=0.02)                           # the target square
    B(FRAME, -0.55, 13.35, 2.35, 0.55, 14.0, 2.55, M, bev=0.06)                        # the rim's mount
    _rod(M_, RIM, (0.0, 13.75, 2.5), (0.0, 13.75, 2.65), 0.12, M, segs=8)
    cz, ry, R = 4.1, 13.75, 1.45
    _ring(M_, RIM, R, 0.08, M @ Tr(0, ry, cz), seg=32, rseg=8)                        # the rim
    n, rows = 12, 6
    pts = []
    for k in range(rows + 1):
        u = k / rows
        rr = R - 0.02 - 0.55 * u - 0.05 * math.sin(math.pi * u)                       # (tapering, a slight belly)
        yy = ry - 0.12 - 2.15 * u - 0.06 * math.sin(math.pi * u)
        off = 0.5 * (k % 2)
        pts.append([(rr * math.cos(2 * math.pi * (i + off) / n), yy, cz + rr * math.sin(2 * math.pi * (i + off) / n)) for i in range(n)])
    for i in range(n):                                                                  # the hooks under the rim
        a = 2 * math.pi * i / n
        _rod(M_, RIM, (R * math.cos(a), ry - 0.05, cz + R * math.sin(a)), pts[0][i], 0.04, M, segs=5)
    for k in range(rows):
        for i in range(n):
            a = pts[k][i]
            b1 = pts[k + 1][i]
            b2 = pts[k + 1][(i - 1) % n] if k % 2 == 0 else pts[k + 1][(i + 1) % n]
            _rod(M_, NET, a, b1, 0.045, M, segs=5)
            _rod(M_, NET, a, b2, 0.045, M, segs=5)
    for i in range(n):                                                                  # the bottom loop
        _rod(M_, NET, pts[rows][i], pts[rows][(i + 1) % n], 0.045, M, segs=5)

# ---------------------------------------------------------------- the patio and the garden
STORE_TOP = 3.1
def storetable(M, tab='items'):
    acc = '8a6f50'
    B(OAK, -5, 2.75, -2.5, 5, STORE_TOP, 2.5, M, bev=0.18)
    for x in (-4.4, 4.4): B(OAK, x - 0.35, 0, -2.0, x + 0.35, 2.75, 2.0, M, bev=0.08)
    B(OAK, -4.9, 1.0, 2.2, 4.9, 2.75, 2.45, M, bev=0.07)                               # the skirts
    B(OAK, -4.9, 1.0, -2.45, 4.9, 2.75, -2.2, M, bev=0.07)
    B(acc, -4.95, 2.0, 2.35, 4.95, 2.6, 2.6, M, bev=0.07)                              # its one colour: a band
    B(acc, -4.95, 2.0, -2.6, 4.95, 2.6, -2.35, M, bev=0.07)

def umbrella(M, tab='items'):
    import bmesh
    C(WHITE, 0, 0, 0, 0.28, 7.6, M, segs=10, bev=0.07)
    C(STONE, 0, 0, 0, 1.2, 0.45, M, segs=16, bev=0.14)
    bm = bmesh.new()
    prof = [(0.25, 8.6), (1.4, 8.35), (6.0, 6.6), (6.05, 6.25)]                         # (its rim 6.25 up: over heads)
    segs = 8
    rings = [[bm.verts.new((r * math.cos(2 * math.pi * i / segs), h, r * math.sin(2 * math.pi * i / segs))) for i in range(segs)] for r, h in prof]
    top = bm.verts.new((0, 8.75, 0))
    for i in range(segs): bm.faces.new((top, rings[0][(i + 1) % segs], rings[0][i]))
    for a, b in zip(rings, rings[1:]):
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bot = bm.verts.new((0, 6.25, 0))
    for i in range(segs): bm.faces.new((bot, rings[-1][i], rings[-1][(i + 1) % segs]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K.put(M_, 'plastic', CANVAS, bm, M)

def patiotable(M):
    C('e6dccb', 0, 2.25, 0, 3.0, 0.55, M, segs=24, bev=0.25)
    C('e6dccb', 0, 0, 0, 0.7, 2.25, M, segs=14, bev=0.12)
    C('d8cebd', 0, 0, 0, 1.6, 0.4, M, segs=18, bev=0.15)

def patiochair(M):
    B('e6dccb', -1.5, 0, -1.5, 1.5, 1.2, 1.5, M, bev=0.42)                            # a tub chair
    B(CUSHION, -1.2, 1.2, -0.8, 1.2, SEAT, 1.3, M, bev=0.18)
    B('e6dccb', -1.5, 1.2, -1.5, 1.5, 3.2, -0.75, M, bev=0.35)
    for sx in (-1, 1): B('e6dccb', sx * 1.5 - (0.45 if sx > 0 else 0), 1.2, -1.5, sx * 1.5 + (0 if sx > 0 else 0.45), 2.2, 1.3, M, bev=0.2)

def lounger(M):
    # (its sitter faces +z, as HuntBuild's seats do: the backrest is behind, at -z, raised and leaning back)
    B(WHITE, -2, 0.8, -3.0, 2, 1.05, 5, M, bev=0.15)                                   # the frame
    B(CUSHION, -1.8, 1.05, -2.85, 1.8, 1.4, 4.8, M, bev=0.25)                           # the seat and leg cushion
    Mb = M @ Tr(0, 1.05, -3.0) @ Rx(D(38))                                             # the backrest, hinged at -3.0
    B(WHITE, -2, -0.25, -2.4, 2, 0.0, 0.0, Mb, bev=0.15)
    B(CUSHION, -1.8, 0.0, -2.3, 1.8, 0.35, -0.1, Mb, bev=0.2)
    for (x, z) in ((-1.7, -4.2), (1.7, -4.2), (-1.7, 4.6), (1.7, 4.6)): B(WHITE, x - 0.18, 0, z - 0.18, x + 0.18, 0.8, z + 0.18, M, bev=0.05)
    B(WHITE, -1.9, 0.4, -4.4, 1.9, 0.8, -4.0, M, bev=0.08)                              # the back legs' rail

def treebench(M):
    for k in range(6):
        Mr = M @ Ry(k * math.pi / 3)
        B(OAK, -2.2, 1.2, 3.2, 2.2, SEAT, 5.6, Mr, bev=0.12)
        B(OAK, -0.3, 0, 4.1, 0.3, 1.2, 4.7, Mr, bev=0.07)

def firepit(M):
    import bmesh
    segs = 28
    bm = bmesh.new()
    vs = []
    for k in range(segs):
        a = 2 * math.pi * k / segs
        ca, sa = math.cos(a), math.sin(a)
        vs.append([bm.verts.new((rr * ca, yy, rr * sa)) for (rr, yy) in ((2.4, 0.0), (3.6, 0.0), (3.6, 1.2), (2.4, 1.2))])
    for k in range(segs):
        a_, b_ = vs[k], vs[(k + 1) % segs]
        for j in range(4): bm.faces.new((a_[j], a_[(j + 1) % 4], b_[(j + 1) % 4], b_[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K.put(M_, 'plastic', 'a59d90', bm, M)
    C('4a4744', 0, 0, 0, 2.45, 0.45, M, segs=24, bev=0.05)
    for k in range(3):
        Mr = M @ Ry(k * math.pi / 3)
        B(P0.BARK, -1.8, 0.45, -0.35, 1.8, 1.1, 0.35, Mr, bev=0.28)
    for (x0, z0, x1, z1) in ((-9.6, -9.6, -2.6, -7.8), (2.6, -9.6, 9.6, -7.8), (-9.6, 7.8, -2.6, 9.6), (2.6, 7.8, 9.6, 9.6),
                             (-9.6, -7.8, -7.8, 7.8), (7.8, -7.8, 9.6, 7.8)):             # seat walls at seat height now
        B(STONE, x0, 0, z0, x1, 1.15, z1, M, bev=0.25)
        B('8d7c6b', x0 - 0.15, 1.15, z0 - 0.15, x1 + 0.15, SEAT, z1 + 0.15, M, bev=0.2)

# ---------------------------------------------------------------- the grill: a barrel cart grill (owner, 28 Nov: "needs to
# get remodeled"; HuntFun: LID opens and shuts, FIRE lights it). Footprint as before (6 x 3.5), front +z. The firebox and
# the lid are the two halves of one barrel along x (its axis GRILL['axis'] up, radius GRILL['r']); the lid is a template,
# hx_grilllid, hinged on the barrel's back edge; the coal bed's glow is hx_grillember (on with the fire)
GRILL = {'x0': -2.3, 'x1': 1.5, 'axis': 3.0, 'r': 1.2}
GBODY, GLID, GSTEEL, GDARK, GCOAL = '45484d', 'a3473e', 'aeb3b8', '2c2d31', '3a3735'
GRILL['hinge'] = ((GRILL['x0'] + GRILL['x1']) / 2, GRILL['axis'], -GRILL['r'])         # the lid's pivot (its x axis)
GRILL['fire'] = ((GRILL['x0'] + GRILL['x1']) / 2, GRILL['axis'] - 0.35, 0.0)          # the coal bed's middle (the flame)
GRILL['grate'] = GRILL['axis'] - 0.12                                                  # the grate's height
GRILL_TOP = GRILL['axis'] + GRILL['r'] + 0.2                                           # (the lid's handle)

def _half_shell(model, col, x0, x1, r_out, r_in, a0, a1, M, segs=18):
    """part of a tube along x: radii r_out..r_in, angles a0..a1 (radians, from +z toward +y round the x axis), its ends
       capped, its long edges closed"""
    import bmesh
    bm = bmesh.new()
    def ring(x):
        out_, in_ = [], []
        for k in range(segs + 1):
            a = a0 + (a1 - a0) * k / segs
            out_.append(bm.verts.new((x, r_out * math.sin(a), r_out * math.cos(a))))
            in_.append(bm.verts.new((x, r_in * math.sin(a), r_in * math.cos(a))))
        return out_, in_
    oa, ia = ring(x0); ob, ib = ring(x1)
    for k in range(segs):
        bm.faces.new((oa[k], oa[k + 1], ob[k + 1], ob[k]))
        bm.faces.new((ia[k], ib[k], ib[k + 1], ia[k + 1]))
        bm.faces.new((oa[k], ia[k], ia[k + 1], oa[k + 1]))          # the end at x0
        bm.faces.new((ob[k], ob[k + 1], ib[k + 1], ib[k]))          # the end at x1
    for k in (0, segs):                                              # the long edges
        bm.faces.new((oa[k], ob[k], ib[k], ia[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K.put(model, 'plastic', col, bm, M)

def _half_disc(model, col, x, r, a0, a1, t, M, segs=18):
    """the barrel's end: a disc segment (angles a0..a1) at x, t thick toward the inside"""
    pts = [(0.0, 0.0)] + [(r * math.cos(a0 + (a1 - a0) * k / segs), r * math.sin(a0 + (a1 - a0) * k / segs)) for k in range(segs + 1)]
    # (u = z, v = y in the end's plane; the plate's depth along +x)
    K.plate(model, col, pts, t, M @ Tr(x, 0, 0) @ Ry(D(-90)) @ Rz(0), bev=0.03)

def lump(model, col, x, y, z, r, M, kind='plastic'):
    """a low rounded lump (a coal): an icosphere of one subdivision, squashed"""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
    bmesh.ops.scale(bm, vec=(1.0, 0.55, 0.85), verts=bm.verts)
    K.put(model, kind, col, bm, M @ Tr(x, y, z))

def grill(M):
    g = GRILL
    x0, x1, ay, r = g['x0'], g['x1'], g['axis'], g['r']
    Mb = M @ Tr(0, ay, 0)
    # the firebox: the barrel's lower half (a shell, its ends capped)
    _half_shell(M_, GBODY, x0, x1, r, r - 0.1, D(180), D(360), Mb)
    for x in (x0, x1 - 0.12):
        K.plate(M_, GBODY, [(r * math.cos(a), r * math.sin(a)) for a in [D(180 + 10 * k) for k in range(19)]], 0.12,
                Mb @ Tr(x, 0, 0) @ Ry(D(90)), bev=0.03)
    # a rim round the barrel's seam (it hides the lid's edge when shut)
    B(GBODY, x0 - 0.05, -0.08, -r - 0.07, x1 + 0.05, 0.04, -r + 0.05, Mb, bev=0.03)
    B(GBODY, x0 - 0.05, -0.08, r - 0.05, x1 + 0.05, 0.04, r + 0.07, Mb, bev=0.03)
    # inside: the coal tray and the coals, then the grate's bars
    B(GDARK, x0 + 0.15, -0.62, -0.75, x1 - 0.15, -0.5, 0.75, Mb, bev=0.04)
    for k in range(6):
        cx = x0 + 0.5 + k * (x1 - x0 - 1.0) / 5
        for (cz, dy) in ((-0.38, 0.0), (0.12, 0.05), (0.52, -0.02)):
            lump(M_, GCOAL, cx + 0.14 * ((k + int(cz * 10)) % 3 - 1), -0.42 + dy, cz, 0.26, Mb)
    for k in range(11):
        z = -0.9 + k * 0.18
        K.B(M_, GSTEEL, x0 + 0.08, -0.16, z - 0.03, x1 - 0.08, -0.1, z + 0.03, bev=0.01, segs=1, M=Mb)
    K.B(M_, GSTEEL, x0 + 0.08, -0.17, -0.95, x0 + 0.2, -0.09, 0.95, bev=0.01, segs=1, M=Mb)
    K.B(M_, GSTEEL, x1 - 0.2, -0.17, -0.95, x1 - 0.08, -0.09, 0.95, bev=0.01, segs=1, M=Mb)
    # the cart: four square legs, a lower shelf, two wheels on the left, feet on the right
    for x in (x0 + 0.3, x1 - 0.3):
        for z in (-0.95, 0.95):
            B(GBODY, x - 0.14, 0.2, z - 0.14, x + 0.14, ay - 0.6, z + 0.14, M, bev=0.05)
    B(GBODY, x0 + 0.2, 0.75, -1.0, x1 - 0.2, 0.9, 1.0, M, bev=0.04)                    # the lower shelf
    for z in (-1.18, 1.18):
        C(GDARK, 0, -0.1, 0, 0.48, 0.2, M @ Tr(x0 + 0.3, 0.48, z) @ Rx(D(90)), segs=18, bev=0.06)       # a wheel
        C(GSTEEL, 0, -0.12, 0, 0.16, 0.24, M @ Tr(x0 + 0.3, 0.48, z) @ Rx(D(90)), segs=10, bev=0.03)
    for z in (-0.95, 0.95): B(GDARK, x1 - 0.48, 0, z - 0.2, x1 - 0.12, 0.2, z + 0.2, M, bev=0.05)   # feet
    # the side shelf (wood slats on two brackets) on the right, a tool bar on the left
    for k in range(4):
        z = -1.05 + k * 0.7
        B(OAK, x1 + 0.1, ay - 0.08, z - 0.28, 2.95, ay + 0.06, z + 0.28, M, bev=0.04)
    for z in (-0.8, 0.8): B(GBODY, x1, ay - 0.45, z - 0.06, 2.8, ay - 0.08, z + 0.06, M, bev=0.03)
    B(GSTEEL, -2.95, ay - 0.1, -0.7, x0, ay + 0.02, 0.7, M, bev=0.03)
    for z in (-0.4, 0.15, 0.55):                                                         # tools hanging off it
        B(GSTEEL, -2.82, ay - 1.25, z - 0.05, -2.72, ay - 0.05, z + 0.05, M, bev=0.02)
        B(GDARK, -2.86, ay - 1.6, z - 0.12, -2.68, ay - 1.2, z + 0.12, M, bev=0.04)
    # the chimney on the lid's left end is the lid's; a vent on the firebox's front
    B(GDARK, -0.4, -0.85, r - 0.12, 0.4, -0.65, r + 0.02, Mb, bev=0.03)

def grill_lid(model, M=None):
    """hx_grilllid: the barrel's upper half, drawn SHUT, its origin on the hinge (GRILL['hinge']) with the hinge's axis
       along x: open = CFrame.Angles(math.rad(-100), 0, 0) about it (the front lifts up and back)"""
    g = GRILL
    x0, x1, r = g['x0'], g['x1'], g['r']
    hx, hy, hz = g['hinge']
    Mh = (M if M is not None else Tr(0, 0, 0)) @ Tr(-hx, -hy, -hz) @ Tr(0, g['axis'], 0)   # (the barrel's axis in the hinge's frame)
    _half_shell(model, GLID, x0 - 0.02, x1 + 0.02, r + 0.02, r - 0.08, D(0), D(180), Mh, segs=20)
    for x in (x0 - 0.02, x1 - 0.1):
        K.plate(model, GLID, [(r * math.cos(a), r * math.sin(a)) for a in [D(10 * k) for k in range(19)]], 0.12,
                Mh @ Tr(x, 0, 0) @ Ry(D(90)), bev=0.03)
    # the handle: a steel bar on two standoffs across the lid's front
    for x in (x0 + 0.5, x1 - 0.5):
        K.B(model, GDARK, x - 0.09, 0.35, r - 0.05, x + 0.09, 0.55, r + 0.32, bev=0.04, M=Mh)
    K.B(model, GSTEEL, x0 + 0.35, 0.36, r + 0.22, x1 - 0.35, 0.56, r + 0.42, bev=0.08, M=Mh)
    # a plain round dial (no numbers) and a short chimney on the left end
    K.cyl(model, GSTEEL, 0, 0, 0, 0.2, 0.1, segs=16, bev=0.03, M=Mh @ Tr((x0 + x1) / 2, r * 0.7, r * 0.72) @ Rx(D(45)))
    K.cyl(model, GDARK, 0, 0, 0, 0.17, 0.55, segs=12, bev=0.04, M=Mh @ Tr(x0 + 0.45, r - 0.05, -0.2))

def grill_ember(model, M=None):
    """hx_grillember: the coal bed's glow (Neon), in the grill's own frame: show it with the fire"""
    g = GRILL
    x0, x1, ay = g['x0'], g['x1'], g['axis']
    Mb = (M if M is not None else Tr(0, 0, 0)) @ Tr(0, ay, 0)
    for k in range(6):
        cx = x0 + 0.5 + k * (x1 - x0 - 1.0) / 5
        for (cz, dy) in ((-0.14, 0.0), (0.33, 0.03)):
            lump(model, 'e2753a', cx + 0.1 * (k % 3 - 1), -0.34 + dy, cz, 0.15, Mb, kind='neon')
    K.B(model, 'c8572e', x0 + 0.3, -0.5, -0.6, x1 - 0.3, -0.42, 0.6, bev=0.04, kind='neon', M=Mb)

GRILL_TEMPLATES = ('hx_grilllid', 'hx_grillember', 'hx_mug')
def templates2():
    grill_lid('hx_grilllid')
    grill_ember('hx_grillember')
    mug('hx_mug')

# ---------------------------------------------------------------- the table of kinds, the hit boxes, the data
DRAW2 = {
    'sofa3': lambda M: sofa(M, SOFA3_W), 'sofa2': lambda M: sofa(M, SOFA2_W, SOFA2), 'armchair': armchair, 'sectional': sectional,
    'coffee': coffee, 'media': media, 'pingpong': pingpong, 'piano': piano, 'toychest': toychest, 'beanbag': beanbag,
    'counter': counter, 'island': island, 'stool': stool, 'stove': stove, 'sinkunit': sinkunit, 'banquette': banquette,
    'nooktable': nooktable, 'diningtable': diningtable, 'chair': chair, 'sideboard': sideboard,
    'toilet': toilet, 'basin': basin, 'vanity': vanity, 'bathtub': bathtub, 'shower': shower,
    'bedking': bedking, 'beddouble': beddouble, 'bunk': bunk, 'nightstand': nightstand, 'dresser': dresser, 'desk': desk,
    'officechair': officechair, 'filing': filing, 'shoeisland': shoeisland, 'pooltable': pooltable, 'bench': bench,
    'workbench': workbench, 'freezer': freezer, 'washer': washer, 'golfbag': golfbag, 'bins': bins,
    'grill': grill, 'patiotable': patiotable, 'patiochair': patiochair, 'lounger': lounger, 'treebench': treebench,
    'firepit': firepit, 'hoop': hoop, 'coffeemaker': coffeemaker, 'toaster': toaster,
    # (28 Nov: the garage car was rebuilt in Rivals' language, toy_cars.hatch, and won the blind critics, but the owner on
    # the sheet: "Web port car looked better": the web port, hunt_house_props.car, draws it again; the toy behind --toy-car)
    **({'car': lambda M: __import__('toy_cars').hatch(M, M_)} if '--toy-car' in K.FLAGS else {}),
}
# storetable and umbrella take a tab: draw2() routes them
DRAW2_TAB = {'storetable': storetable, 'umbrella': umbrella}

def draw2(kind, cx, y, cz, turn, tab=None):
    M = Tr(cx, y, cz) @ Ry(turn * math.pi / 2)
    if kind in DRAW2_TAB: DRAW2_TAB[kind](M, tab); return True
    fn = DRAW2.get(kind)
    if fn: fn(M); return True
    return False

def _sofa_hb(hw): return [(-hw, 0, -3.5, hw, SEAT, 1.0), (-hw, 0, -3.5, hw, 3.3, -2.3)]
# kind -> (size x, y, z, hit boxes): hunt_house_layout.KINDS entries for the kinds above (footprints as before)
KINDS2 = {
    'sofa3':      ((SOFA3_W, 3.3, 7), _sofa_hb(SOFA3_W / 2)),
    'sofa2':      ((SOFA2_W, 3.3, 7), _sofa_hb(SOFA2_W / 2)),
    'armchair':   ((ARM_W, 3.3, 7), _sofa_hb(ARM_W / 2)),
    'sectional':  ((22, 3.3, 16), [(-11, 0, -8, 11, SEAT, -3.5), (-11, 0, -8, 11, 3.3, -6.8), (4, 0, -3.6, 11, SEAT, 8), (9.9, 0, -8, 11, 2.2, 8)]),
    'coffee':     ((10, 1.4, 6), [(-5, 0, -3, 5, 1.4, 3)]),
    'media':      ((16, 1.8, 3.5), [(-8, 0, -1.75, 8, 1.8, 1.75)]),
    'pingpong':   ((15, 3.75, 8.5), [(-7.5, 2.85, -4.25, 7.5, 3.15, 4.25), (-6.4, 0, -3.4, -5.6, 2.85, 3.4), (5.6, 0, -3.4, 6.4, 2.85, 3.4)]),
    'beanbag':    ((4.4, 3.3, 4.2), None),
    'piano':      ((10, 4.4, 4), [(-5, 0, -2, 5, 4.4, 2)]),
    'toychest':   ((6, 1.8, 3), [(-3, 0, -1.5, 3, 1.8, 1.5)]),
    'counter':    ((4, WORKTOP, 4), [(-2, 0, -2, 2, WORKTOP, 2)]),
    'island':     ((16, WORKTOP, 7), [(-8, 0, -3.5, 8, WORKTOP, 3.5)]),
    'stool':      ((2.4, 2.25, 2.4), None),
    'stove':      ((5, 8.0, 4), [(-2.5, 0, -2, 2.5, WORKTOP, 2)]),
    'sinkunit':   ((12, WORKTOP, 4), [(-6, 0, -2, 6, WORKTOP, 2)]),
    'banquette':  ((12, 3.6, 3), [(-6, 0, -1.5, 6, SEAT, 1.5), (-6, 0, -1.5, 6, 3.6, -0.6)]),
    'nooktable':  ((10, TOP, 4.4), [(-5, CLEAR, -2.2, 5, TOP, 2.2)]),
    'diningtable':((18, TOP, 8), [(-9, CLEAR, -4, 9, TOP, 4), (-8.5, 0, -3.5, -7.7, CLEAR, -2.7), (7.7, 0, -3.5, 8.5, CLEAR, -2.7),
                                   (-8.5, 0, 2.7, -7.7, CLEAR, 3.5), (7.7, 0, 2.7, 8.5, CLEAR, 3.5)]),
    'chair':      ((2.8, 3.55, 2.8), [(-1.4, 0, -1.4, 1.4, 1.58, 1.4)]),
    'sideboard':  ((14, 3.0, 3), [(-7, 0, -1.5, 7, 3.0, 1.5)]),
    'toilet':     ((3, 3.06, 5), [(-1.5, 0, -2.5, 1.5, 1.45, 2.5), (-1.5, 0, -2.5, 1.5, 3.0, -1.3)]),
    'basin':      ((4, WORKTOP, 3), [(-2, 0, -1.5, 2, WORKTOP, 1.5)]),
    'vanity':     ((10, 7.4, 4), [(-5, 0, -2, 5, WORKTOP, 2)]),
    'bathtub':    ((7, 2.0, 15), [(-3.5, 0, -7.5, 3.5, 2.0, 7.5)]),
    'shower':     ((8, 7.5, 8), [(-4, 0, -4, 4, 7.5, -3.6), (-4, 0, -4, -3.6, 7.5, 4)]),
    'bedking':    ((14, BED_TOP, 17), [(-7, CLEAR, -8.5, 7, BED_TOP, 8.5), (-7, 0, -8.5, 7, 6.0, -7.5)]),
    'beddouble':  ((11, BED_TOP, 15), [(-5.5, CLEAR, -7.5, 5.5, BED_TOP, 7.5), (-5.5, 0, -7.5, 5.5, 5.6, -6.5)]),
    'bunk':       ((8, 9.4, 15), [(-4, CLEAR, -7.5, 4, BUNK_TOPS[0], 7.5), (-4, 6.6, -7.5, 4, BUNK_TOPS[1], 7.5), (-4, 0, -7.5, 4, 9.4, -7.0),
                                  (-4, 0, 7.0, 4, 9.4, 7.5)]),
    'nightstand': ((3.5, 2.0, 3), [(-1.75, 0, -1.5, 1.75, 2.0, 1.5)]),
    'dresser':    ((10, 3.0, 3.5), [(-5, 0, -1.75, 5, 3.0, 1.75)]),
    'desk':       ((12, TOP, 6), [(-6, CLEAR, -3, 6, TOP, 3), (-6, 0, -3, -5, CLEAR, 3), (5, 0, -3, 6, CLEAR, 3)]),
    'officechair':((3, 3.7, 3), None),
    'filing':     ((3, 3.4, 4), [(-1.5, 0, -2, 1.5, 3.4, 2)]),
    'shoeisland': ((8, 3.0, 5), [(-4, 0, -2.5, 4, 3.0, 2.5)]),
    'pooltable':  ((14, 3.25, 8), [(-7, 2.4, -4, 7, 3.25, 4), (-6, 0, -3, 6, 2.4, 3)]),
    'bench':      ((8, SEAT, 2.5), [(-4, 0, -1.25, 4, SEAT, 1.25)]),
    'workbench':  ((14, 7.4, 4), [(-7, 0, -2, 7, WORKTOP, 2)]),
    'freezer':    ((8, 3.05, 4.5), [(-4, 0, -2.25, 4, 3.05, 2.25)]),
    'washer':     ((5, WASHER_TOP, 5), [(-2.5, 0, -2.5, 2.5, WASHER_TOP, 2.5)]),
    'golfbag':    ((2.2, 4.15, 2.2), None),
    'bins':       ((7, 3.6, 3.5), [(-3.5, 0, -1.75, 3.5, 3.6, 1.75)]),
    'storetable': ((10, STORE_TOP, 5), [(-5, 0, -2.5, 5, STORE_TOP, 2.5)]),
    'umbrella':   ((12, 8.75, 12), [(-0.4, 0, -0.4, 0.4, 7.6, 0.4)]),
    'grill':      ((6, GRILL_TOP, 3.5), [(-3, 0, -1.75, 3, GRILL['axis'] + GRILL['r'], 1.75)]),
    'patiotable': ((6, 2.8, 6), [(-3, 2.25, -3, 3, 2.8, 3), (-0.4, 0, -0.4, 0.4, 2.25, 0.4)]),
    'patiochair': ((3, 3.2, 3), None),
    'lounger':    ((4, 3.2, 10), None),
    'treebench':  ((12, SEAT, 12), None),
    'firepit':    ((20, SEAT, 20), [(-3.6, 0, -3.6, 3.6, 1.2, 3.6), (-9.6, 0, -9.6, -2.6, SEAT, -7.8), (2.6, 0, -9.6, 9.6, SEAT, -7.8),
                                  (-9.6, 0, 7.8, -2.6, SEAT, 9.6), (2.6, 0, 7.8, 9.6, SEAT, 9.6), (-9.6, 0, -7.8, -7.8, SEAT, 7.8),
                                  (7.8, 0, -7.8, 9.6, SEAT, 7.8)]),
}
# HuntBuild's SEATS (the cushion top of each, local to the piece, front +z)
SEATS2 = {
    'sofa3': [(round(x, 2), SEAT, -0.65) for x in seat_xs(SOFA3_W)[0]], 'sofa2': [(round(x, 2), SEAT, -0.65) for x in seat_xs(SOFA2_W)[0]],
    'armchair': [(0, SEAT, -0.65)], 'chair': [(0, 1.58, 0.1)], 'stool': [(0, 2.25, 0)], 'bench': [(-2, SEAT, 0), (2, SEAT, 0)],
    'patiochair': [(0, SEAT, 0.25)], 'lounger': [(0, 1.4, -1.6)], 'officechair': [(0, 1.55, 0)], 'beanbag': [(0, 1.25, 0.45)],
}
BEDS2 = {'bedking': (BED_TOP,), 'beddouble': (BED_TOP,), 'bunk': BUNK_TOPS}   # HuntBuild's bounce tops (were 4.9; bunk 4.6, 9.8)
FUNSIZE2 = {'washer': (5, WASHER_TOP, 5), 'stove': (5, WORKTOP, 4), 'grill': (6, round(GRILL_TOP, 2), 3.5), 'shower': (8, 7.5, 8)}
# (the grill: hang hx_grilllid at the piece's CFrame * CFrame.new(GRILL['hinge']) and turn it about its own x axis; the
# fire's flame, light and smoke at GRILL['fire']; hx_grillember is drawn in the grill's own frame: place it at the
# piece's CFrame and show it while the fire is on. The anchor keeps the whole grill's size for its prompts)

def report():
    o = ['THE HOUSE furniture at the avatar scale (hunt_house_props2)', '',
         'WORKTOP %.2f  (the coffee maker and toaster stand on it: their y 5.4 -> %.2f)' % (WORKTOP, WORKTOP),
         'STORE_TOP %.2f  (HuntProps: "the top is 5.2 up" -> %.2f; HuntBuild Table prompt part y +4.0 -> +%.1f)' % (STORE_TOP, STORE_TOP, STORE_TOP - 1.2),
         'BEDS2 %s' % BEDS2, 'FUNSIZE2 %s' % FUNSIZE2,
         'GRILL hinge %s (open = CFrame.Angles(math.rad(-100), 0, 0) about its x axis), fire spot %s, grate y %.2f, top %.2f' % (
             tuple(round(v, 3) for v in GRILL['hinge']), tuple(round(v, 3) for v in GRILL['fire']), GRILL['grate'], GRILL_TOP),
         'SEATS2 (Luau):']
    for k, v in SEATS2.items():
        o.append('\t%s = { %s },' % (k, ', '.join('{ %s, %s, %s }' % tuple(K.fmt(c) for c in s) for s in v)))
    return '\n'.join(o)

if __name__ == '__main__':
    import sys
    sys.argv = sys.argv[:1]
    print(report())
