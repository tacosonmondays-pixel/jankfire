# HOUSE HUNT's survivor items, second models (owner, 28 Nov 2026: "The new props need new models!!"; the first ones are
# the blocky hiT_ pieces in hunt_intro_models.py). Built in headless Blender on the arena kit (arenakit), in studs.
# Each item is drawn ONCE, in its HOLD frame, and placed twice:
#   hiH_<id>   the held version, at the avatar's scale (an R15 hand is a 1 x 0.3 x 1 block): the origin is the middle of the
#              closed fist, the handle runs along +Y (+Y = the thumb's end, the item's top), the item points along -Z (a
#              barrel, a nozzle, the probes; a carried case hangs that way), +X to the right. Weld it to the hand with
#                  R15: Part0 = RightHand, C0 = CFrame.Angles(math.rad(-90), 0, 0)
#                  R6:  Part0 = Right Arm, C0 = CFrame.new(0, -0.8, 0) * CFrame.Angles(math.rad(-90), 0, 0)
#              (Part1 = an invisible "Grip" part at the template's origin, identity turn). With the arm raised forward
#              (Roblox's tool pose) a bat stands up out of the fist and a taser points ahead; with the arm hanging they
#              point at the floor and the handle runs front to back, as a real hand carries them.
#   hiT_<id>   the table version (HuntItems' pick tables): the same model laid out to be seen, its feet on y 0 and its middle
#              over the origin, in the old pieces' size class (HuntItems still scales them by PICKS.itemScale)
#   hiP_beartrap / hiP_beartrap_shut   the trap as it lies on the floor, set and sprung, at the avatar's scale
# THE LOOK: chunky-model-style and less-colourful-look: a few big rounded masses, flat calm colours, one accent each, soft
# bevels; no text, no logos, no emblems (the medkit's mark is a plain pale plus on red, the gadget medkit's language).
#   blender -b --factory-startup -P tools/roblox/hunt_items2.py -- <out dir> [<preview dir>]   (with a preview dir: the
#   pieces are spread out, an R15 stand-in holds each held version, previews render and no .glb is written)
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Matrix, Vector
import numpy as np
import arenakit as K
from arenakit import Tr, Ry, Rx, Rz
import sdf_kit as SD

OUT_DIR = K.ARGS[0] if K.ARGS else os.path.join(K.HERE, 'out_hunt_items2')
PREVIEW = K.ARGS[1] if len(K.ARGS) > 1 else None
I4 = Matrix.Identity(4)
def Sc(s): return Matrix.Scale(s, 4)
def D(a): return math.radians(a)

# the hold weld (documented above; the in-hand previews use the same numbers)
C0_R15 = Rx(D(-90))
C0_R6 = Tr(0, -0.8, 0) @ Rx(D(-90))

# ---------------------------------------------------------------- shapes
def box(m, col, x0, y0, z0, x1, y1, z1, M, bev=0.05, kind='plastic', segs=2):
    K.B(m, col, x0, y0, z0, x1, y1, z1, bev=bev, kind=kind, segs=segs, M=M)

def cyl(m, col, r, y0, y1, M, x=0.0, z=0.0, r2=None, segs=20, bev=0.03, kind='plastic'):
    K.cyl(m, col, x, y0, z, r, y1 - y0, segs=segs, bev=bev, kind=kind, r2=r2, M=M)

def along(a, b):
    """the turn taking +Y onto a -> b, placed at a; and the length"""
    a, b = Vector(a), Vector(b)
    d = b - a
    q = Vector((0, 1, 0)).rotation_difference(d.normalized())
    return Tr(*a) @ q.to_matrix().to_4x4(), d.length

def rod(m, col, a, b, r, M, r2=None, segs=14, bev=0.02, kind='plastic'):
    A, L = along(a, b)
    K.cyl(m, col, 0, 0, 0, r, L, segs=segs, bev=bev, kind=kind, r2=r2, M=M @ A)

def lathe(m, col, prof, M, segs=24, kind='plastic'):
    """a profile [(r, y)] spun round +Y (r 0 closes it), placed by M"""
    bm = bmesh.new()
    rings = []
    for r, h in prof:
        if r < 1e-5: rings.append([bm.verts.new((0, h, 0))])
        else: rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / segs), h, r * math.sin(2 * math.pi * i / segs))) for i in range(segs)])
    for a, b in zip(rings, rings[1:]):
        for i in range(segs):
            j = (i + 1) % segs
            if len(a) > 1 and len(b) > 1: bm.faces.new((a[i], a[j], b[j], b[i]))
            elif len(a) > 1: bm.faces.new((a[i], a[j], b[0]))
            elif len(b) > 1: bm.faces.new((a[0], b[j], b[i]))
    if len(rings[0]) > 1: bm.faces.new(rings[0][::-1])
    if len(rings[-1]) > 1: bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K.put(m, kind, col, bm, M)

def torus(m, col, R, r, M, seg=28, rseg=10, arc=None, kind='plastic'):
    """a ring round +Y (in the x-z plane): R to the tube's middle, r its half thickness; arc (a0, a1) radians from +x
       toward +z for a part of it (its ends capped)"""
    bm = bmesh.new()
    a0, a1 = arc if arc else (0.0, 2 * math.pi)
    closed = arc is None
    n = seg if closed else seg + 1
    rings = []
    for i in range(n):
        t = a0 + (a1 - a0) * i / seg
        c, s = math.cos(t), math.sin(t)
        rings.append([bm.verts.new(((R + r * math.cos(2 * math.pi * j / rseg)) * c, r * math.sin(2 * math.pi * j / rseg),
                                    (R + r * math.cos(2 * math.pi * j / rseg)) * s)) for j in range(rseg)])
    for i in range(n if closed else n - 1):
        A, B_ = rings[i], rings[(i + 1) % n]
        for j in range(rseg):
            k = (j + 1) % rseg
            bm.faces.new((A[j], A[k], B_[k], B_[j]))
    if not closed:
        bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K.put(m, kind, col, bm, M)

def plate(m, col, pts, depth, M, bev=0.02, kind='plastic'):
    """an outline [(u, v)] in the x-y plane, depth thick toward +z (centred on z 0), placed by M"""
    K.plate(m, col, pts, depth, M @ Tr(0, 0, -depth / 2), bev=bev, kind=kind)

def sdf_put(m, col, bm, M, kind='plastic'):
    """an sdf_kit skin (Blender's frame) into the kit (sdf_kit's frame is ours: x right, y up, z back)"""
    for v in bm.verts:
        x, y, z = v.co
        v.co = Vector((x, z, -y))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    # (29 Nov 2026, the owner's screenshot: the prop gun's grip rendered see-through. A painted piece of a skin is OPEN at
    # its seam, so recalc can turn it inside out (Roblox then culls its outside). Orient it by its signed volume: an
    # outward skin encloses a positive one.)
    bm.verts.ensure_lookup_table()
    c = sum((v.co for v in bm.verts), Vector()) / max(1, len(bm.verts))
    vol = 0.0
    for f in bm.faces:
        vs = [v.co - c for v in f.verts]
        for i in range(1, len(vs) - 1): vol += vs[0].dot(vs[i].cross(vs[i + 1]))
    if vol < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    K.put(m, kind, col, bm, M)

def rrect(hw, hh, rad, n=5):
    """a rounded rectangle's outline (counter-clockwise)"""
    pts = []
    for (cx, cy, a0) in ((hw - rad, -hh + rad, -90), (hw - rad, hh - rad, 0), (-hw + rad, hh - rad, 90), (-hw + rad, -hh + rad, 180)):
        for k in range(n + 1):
            a = D(a0 + 90 * k / n)
            pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    return pts

# ---------------------------------------------------------------- the palette (the house's quiet colours, one accent each)
RED, PALE, RUBBER, STEEL, HANDLE = 'b4473f', 'e4e1d8', '3a3c41', 'a9aeb3', '2f3034'
BAND, BAND2, SAGE, SAGE2 = 'ece6d6', 'd9d0bc', '7f9a86', '6c8572'
WOOD, WOOD2, TAPE = 'b98c5c', 'a47a4e', '3d3f45'
CAN, CANBAND = 'c4743c', 'e3d8c4'
TBODY, TYELLOW, TDARK = '44474d', 'd3b247', '2c2d31'
TRAP, TRAP2, TRAPD, RUST = 'a3a8ae', '5f646b', '50555c', 'a1623f'
TOY, TOYCREAM, TOYDARK, ORB = '5c9497', 'e6dfcf', '34373c', 'a98bd6'

# ---------------------------------------------------------------- the items, each in its HOLD frame
def medkit(m, M):
    # a chunky hard case in medkit red (the gadget medkit's language): a charcoal rubber bumper round the seam, two steel
    # clasps over it on each big face, a raised pale plus on both big faces, a fat dark handle on top. In the hold frame
    # the case hangs from the fist along -z: its top (the handle's side) toward +z, its long side along y, its big faces
    # toward +-x
    zt, zb, zs = -0.42, -1.5, -0.72                  # the case's top, bottom and the lid's seam
    box(m, RED, -0.3, -0.8, zb, 0.3, 0.8, zs - 0.02, M, bev=0.12)
    box(m, RED, -0.29, -0.79, zs + 0.02, 0.29, 0.79, zt, M, bev=0.11)      # the lid, a hair narrower
    box(m, RUBBER, -0.335, -0.835, zs - 0.07, 0.335, 0.835, zs + 0.06, M, bev=0.05)   # the bumper
    for sx in (-1, 1):
        x0, x1 = (0.3, 0.37) if sx > 0 else (-0.37, -0.3)
        for y in (-0.48, 0.48):
            box(m, STEEL, x0, y - 0.1, zs - 0.16, x1, y + 0.1, zs + 0.13, M, bev=0.03)   # a clasp
        # the plus: two rounded bars (a hair apart in depth where they cross: no coplanar faces)
        xa, xb = (0.29, 0.325) if sx > 0 else (-0.325, -0.29)
        xc, xd = (0.29, 0.33) if sx > 0 else (-0.33, -0.29)
        box(m, PALE, xa, -0.27, -1.18, xb, 0.27, -1.02, M, bev=0.02)
        box(m, PALE, xc, -0.08, -1.37, xd, 0.08, -0.83, M, bev=0.02)
    # the handle: one fused arch (two posts and the bar the fist closes on)
    f = SD.tube([(0.0, -0.46, zt + 0.02), (0.0, -0.46, -0.12), (0.0, -0.3, 0.02), (0.0, 0.3, 0.02), (0.0, 0.46, -0.12), (0.0, 0.46, zt + 0.02)],
                [0.1, 0.11, 0.125, 0.125, 0.11, 0.1], k=0.12)
    sdf_put(m, HANDLE, SD.mesh(f, (-0.3, -0.7, -0.6), (0.3, 0.7, 0.3), h=0.025, tris=900, name='mk_handle'), M)
    for y in (-0.46, 0.46):
        box(m, HANDLE, -0.14, y - 0.13, zt - 0.03, 0.14, y + 0.13, zt + 0.07, M, bev=0.04)   # its feet

def bandage_roll(m, M, r=0.24, w=0.8, unroll=0.0):
    """an elastic bandage roll along x (its middle at the origin): tan crepe, its edges a shade deeper, two faint weave
       ridges; unroll: a strip that long hangs off it, held by a small steel clip"""
    Mx = M @ Rz(D(-90))                              # (+y of the cylinder along +x)
    cyl(m, BAND, r, -w / 2 + 0.04, w / 2 - 0.04, Mx, segs=22, bev=0.04)
    for s in (-1, 1):
        y0 = w / 2 - 0.05 if s > 0 else -w / 2
        cyl(m, BAND2, r * 0.97, y0, y0 + 0.05, Mx, segs=22, bev=0.02)
    cyl(m, 'b9a789', r * 0.32, -w / 2 - 0.01, w / 2 + 0.01, Mx, segs=12, bev=0.01)   # the core
    if unroll > 0:
        # the loose end: a strip leaving the roll's underside and curling away along -z, a clip near its end
        pts = []
        n = 8
        for k in range(n + 1):
            t = k / n
            pts.append((0.0, -r - 0.01 - 0.3 * t * t, -0.02 - unroll * t))
        for k in range(n):
            A, L = along(pts[k], pts[k + 1])
            K.B(m, BAND, -w / 2 + 0.05, 0, -0.028, w / 2 - 0.05, L + 0.01, 0.028, bev=0.015, segs=1, M=M @ A)
        A, L = along(pts[n - 2], pts[n - 1])
        K.B(m, STEEL, -0.16, L * 0.3, -0.035, 0.16, L * 0.7, 0.035, bev=0.015, segs=1, M=M @ A)

def bandage_held(m, M):
    # the roll in the fist's fingers, just past the knuckles along the arm, its loose end hanging off
    bandage_roll(m, M @ Tr(0, 0.04, -0.42), unroll=0.85)

def bandage_table(m, M):
    # a soft sage pouch (one fused pillow: SDF) with a darker seam round its lid, two rolls standing by it and one lying
    # with its end out
    f = SD.slab([(-0.5, 0.0), (0.5, 0.0), (0.5, 0.62), (-0.5, 0.62)], 0.62, 0.2, grow=0.0)
    sdf_put(m, SAGE, SD.mesh(f, (-0.75, -0.25, -0.75), (0.75, 0.9, 0.75), h=0.03, tris=1200, name='bd_pouch'), M @ Tr(-0.55, 0.0, -0.1))
    box(m, SAGE2, -1.15, 0.44, 0.38, 0.05, 0.5, 0.42, M, bev=0.02)        # the lid's seam along the front
    for (x, z) in ((0.42, -0.25), (0.98, -0.05)):
        cyl(m, BAND, 0.3, 0.0, 0.75, M, x=x, z=z, segs=22, bev=0.05)
        cyl(m, BAND2, 0.292, 0.69, 0.755, M, x=x, z=z, segs=22, bev=0.02)
        # a loose tail: one strip peeling off its side, bending out and lying on the table
        a_ = D(35)
        cx, cz = x + 0.305 * math.cos(a_), z + 0.305 * math.sin(a_)
        Mt = M @ Tr(cx, 0.0, cz) @ Ry(-a_ + math.pi / 2)
        pts = [(0.0, 0.6, 0.0), (0.0, 0.3, 0.02), (0.0, 0.1, 0.08), (0.0, 0.015, 0.22), (0.0, 0.015, 0.5)]
        for k in range(len(pts) - 1):
            A_, L_ = along(pts[k], pts[k + 1])
            K.B(m, BAND, -0.17, -0.01, -0.03, 0.17, L_ + 0.01, 0.03, bev=0.02, segs=1, M=Mt @ A_)
        cyl(m, 'b9a789', 0.095, 0.0, 0.76, M, x=x, z=z, segs=12, bev=0.01)
    bandage_roll(m, M @ Tr(0.55, 0.3, 0.55) @ Ry(D(12)), r=0.3, w=0.75)
    K.B(m, BAND, 0.62, 0.0, 0.62, 1.35, 0.03, 0.95, bev=0.008, segs=1, M=M @ Ry(D(12)))   # its strip, flat on the table

def bat(m, M):
    # a wooden bat: the knob, the taped handle through the fist, the taper, the barrel with a rounded end. Along +y
    prof = [(0.0, -0.92), (0.14, -0.92), (0.21, -0.9), (0.248, -0.86), (0.255, -0.82), (0.235, -0.78), (0.19, -0.74), (0.158, -0.7), (0.15, -0.64),
            (0.15, 0.55), (0.165, 0.85), (0.21, 1.25), (0.275, 1.7), (0.322, 2.15), (0.334, 2.55), (0.334, 2.86),
            (0.318, 2.98), (0.27, 3.05), (0.15, 3.09), (0.0, 3.1)]
    lathe(m, WOOD, prof, M, segs=24)
    # the grip tape (a sleeve a hair proud of the handle) and its spiral wraps
    lathe(m, TAPE, [(0.0, -0.68), (0.156, -0.68), (0.168, -0.64), (0.168, 0.4), (0.158, 0.46), (0.0, 0.46)], M, segs=20)
    for k in range(7):
        y = -0.5 + k * 0.14
        torus(m, '34363b', 0.168, 0.016, M @ Tr(0, y, 0) @ Rx(D(10)), seg=20, rseg=6)

def spray(m, M):
    # a pepper-spray canister in the fist: a slim orange can, a pale band near its top, a chunky dark actuator wider than
    # the can with the spout facing forward (-z) and a thumb tab, a dark flip-top guard stood back on its hinge, a steel
    # belt clip down its back (+z)
    lathe(m, CAN, [(0.0, -0.66), (0.15, -0.66), (0.19, -0.63), (0.2, -0.57), (0.2, 0.42), (0.19, 0.5), (0.16, 0.56), (0.13, 0.6), (0.0, 0.6)], M, segs=22)
    lathe(m, CANBAND, [(0.0, 0.2), (0.206, 0.2), (0.208, 0.23), (0.208, 0.4), (0.206, 0.43), (0.0, 0.43)], M, segs=22)
    lathe(m, TDARK, [(0.0, -0.68), (0.17, -0.68), (0.208, -0.64), (0.208, -0.5), (0.0, -0.5)], M, segs=22)   # the foot
    lathe(m, TDARK, [(0.0, 0.55), (0.15, 0.55), (0.165, 0.6), (0.2, 0.66), (0.0, 0.66)], M, segs=18)   # the collar, flaring
    box(m, TDARK, -0.21, 0.62, -0.3, 0.21, 0.96, 0.2, M, bev=0.09)        # the actuator
    rod(m, TDARK, (0, 0.79, -0.26), (0, 0.79, -0.4), 0.09, M, segs=14)    # the spout...
    cyl(m, '1f2023', 0.045, 0.0, 0.02, M @ Tr(0, 0.79, -0.4) @ Rx(D(-90)), segs=10, bev=0.005)   # ...its hole
    box(m, '4d5056', -0.14, 0.95, -0.24, 0.14, 1.0, 0.06, M, bev=0.03)     # the finger pad
    box(m, '5b5e63', -0.1, 0.995, -0.2, 0.1, 1.02, 0.02, M, bev=0.01)
    box(m, TDARK, -0.2, 0.9, 0.16, 0.2, 1.24, 0.22, M @ Tr(0, 0.93, 0.2) @ Rx(D(14)) @ Tr(0, -0.93, -0.2), bev=0.04)   # the guard
    # the clip: down the can's back, its top looped over the collar
    box(m, STEEL, -0.07, -0.25, 0.215, 0.07, 0.6, 0.25, M, bev=0.02)
    box(m, STEEL, -0.07, 0.58, 0.16, 0.07, 0.64, 0.25, M, bev=0.02)
    box(m, STEEL, -0.07, -0.28, 0.19, 0.07, -0.22, 0.25, M, bev=0.02)

def taser(m, M):
    # a chunky stun gun held like a pistol, moulded as ONE skin (sdf_kit): a body that flares into a wide yellow head with
    # two steel probe tips, big yellow panels moulded into its flanks, a raked dark grip with three finger grooves, a
    # trigger in its guard, a safety on top
    body = SD.slab([(0.42, 0.5), (0.42, 1.1), (-0.9, 1.14), (-1.02, 1.24), (-1.34, 1.22), (-1.34, 0.36), (-1.02, 0.36), (-0.9, 0.46)], 0.27, 0.08, grow=0.02)
    grip = SD.slab([(0.22, 0.58), (-0.2, 0.58), (-0.02, -0.66), (0.42, -0.66)], 0.2, 0.09, grow=0.02)
    for y in (-0.36, -0.08, 0.2):                                      # finger grooves down the grip's front
        grip = SD.carve(grip, SD.capsule((-0.25, y, -0.12 - 0.13 * (0.2 - y)), (0.25, y, -0.12 - 0.13 * (0.2 - y)), 0.09), k=0.05)
    f = SD.union(body, grip, k=0.12)
    for sx in (-1, 1):                                                 # the panels' shallow pockets in the flanks
        f = SD.carve(f, SD.slab([(-0.84, 0.6), (0.28, 0.6), (0.28, 1.0), (-0.84, 1.0)], 0.06, 0.03, x0=sx * 0.29), k=0.02)
    f = SD.carve(f, SD.slab([(-1.45, 0.48), (-1.28, 0.48), (-1.28, 1.1), (-1.45, 1.1)], 0.19, 0.05), k=0.03)   # the recessed face
    def cls(p):
        import numpy as np
        head = (p[:, 2] < -0.99) & ~((p[:, 2] < -1.26) & (np.abs(p[:, 0]) < 0.2) & (p[:, 1] > 0.5) & (p[:, 1] < 1.08))
        panel = (np.abs(p[:, 0]) > 0.2) & (p[:, 2] > -0.83) & (p[:, 2] < 0.27) & (p[:, 1] > 0.62) & (p[:, 1] < 0.98)
        return np.where(head | panel, 1, np.where(p[:, 1] < 0.48, 2, 0))
    pieces = SD.mesh_paint(f, cls, ['body', 'yellow', 'grip'], (-0.45, -0.8, -1.5), (0.45, 1.4, 0.6), h=0.02, tris=2600, name='tz')
    sdf_put(m, TBODY, pieces['body'], M); sdf_put(m, TYELLOW, pieces['yellow'], M); sdf_put(m, TDARK, pieces['grip'], M)
    for y in (0.62, 0.96):                                             # the probes: big steel prongs out of the recessed face
        cyl(m, TDARK, 0.12, 0.0, 0.06, M @ Tr(0, y, -1.28) @ Rx(D(-90)), segs=12, bev=0.02)
        rod(m, STEEL, (0, y, -1.3), (0, y, -1.62), 0.065, M, r2=0.04, segs=10)
        cyl(m, STEEL, 0.085, 0.0, 0.04, M @ Tr(0, y, -1.62) @ Rx(D(-90)), segs=10, bev=0.015)
    box(m, TDARK, -0.1, 1.12, 0.0, 0.1, 1.24, 0.28, M, bev=0.04)              # the safety
    f2 = SD.tube([(0.0, 0.48, -0.62), (0.0, 0.08, -0.6), (0.0, 0.0, -0.36), (0.0, 0.1, -0.22)], [0.055, 0.055, 0.055, 0.055], k=0.1)
    sdf_put(m, TDARK, SD.mesh(f2, (-0.15, -0.15, -0.8), (0.15, 0.6, -0.05), h=0.012, tris=500, name='tz_guard'), M)
    box(m, '5b5e63', -0.05, 0.18, -0.4, 0.05, 0.47, -0.3, M @ Tr(0, 0.32, -0.35) @ Rx(D(18)) @ Tr(0, -0.32, 0.35), bev=0.03)

def propgun(m, M):
    # a chunky toy ray gun: a round teal bulb and barrel fused with a dark raked grip (one SDF skin, painted: no stuck-on
    # parts), three cream rings down the barrel, a cream ring at the muzzle round a glowing ball, a cream fin on the bulb's
    # back and the glowing lilac orb riding on top in a cream cradle
    bulb = SD.ellipsoid((0.0, 0.95, 0.12), (0.38, 0.38, 0.55))
    barrel = SD.capsule((0.0, 0.93, -0.2), (0.0, 0.9, -1.22), 0.21, 0.15)
    grip = SD.capsule((0.0, -0.38, 0.18), (0.0, 0.62, 0.02), 0.19, 0.21)
    tb = SD.union(bulb, barrel, k=0.18)
    f = SD.union(tb, grip, k=0.14)
    pieces = SD.mesh_paint(f, SD.nearest(tb, grip, bias=[0.0, 0.03]), ['body', 'grip'],
                           (-0.5, -0.8, -1.5), (0.5, 1.45, 0.8), h=0.022, tris=2600, name='pg')
    sdf_put(m, TOY, pieces['body'], M); sdf_put(m, TOYDARK, pieces['grip'], M)
    for (z, R) in ((-0.5, 0.22), (-0.78, 0.205), (-1.04, 0.19)):
        torus(m, TOYCREAM, R, 0.055, M @ Tr(0, 0.92 - 0.03 * (z + 0.5), z) @ Rx(D(90)), seg=22, rseg=8)
    torus(m, TOYCREAM, 0.17, 0.07, M @ Tr(0, 0.9, -1.3) @ Rx(D(90)), seg=22, rseg=8)
    lathe(m, ORB, [(0.0, -0.13), (0.09, -0.11), (0.13, 0.0), (0.09, 0.11), (0.0, 0.13)], M @ Tr(0, 0.9, -1.4), segs=16, kind='neon')
    # the fin on the bulb's back and top
    plate(m, TOYCREAM, [(0.25, 1.1), (0.62, 1.05), (0.72, 1.55), (0.5, 1.5)], 0.09, M @ Ry(D(-90)) @ Tr(0, 0, 0), bev=0.03)
    # the orb in its cradle on top
    torus(m, TOYCREAM, 0.22, 0.055, M @ Tr(0, 1.3, -0.08), seg=24, rseg=8)
    lathe(m, ORB, [(0.0, -0.2), (0.13, -0.17), (0.19, -0.1), (0.21, 0.0), (0.19, 0.1), (0.13, 0.17), (0.0, 0.2)], M @ Tr(0, 1.44, -0.08), segs=20, kind='neon')
    # the trigger
    box(m, TOYCREAM, -0.07, 0.3, -0.36, 0.07, 0.6, -0.24, M, bev=0.04)

# ---------------------------------------------------------------- the bear trap (its own frame: lying on y 0, the jaws'
# hinge line along x)
def band(m, col, R, hh, hw, M, a0=0.0, a1=math.pi, seg=24, bev=0.25):
    """a curved band (a jaw): a rounded-rectangle section hh tall and hw thick swept round +y at radius R, from angle a0
       to a1 (toward +z from +x), its ends capped"""
    # (a rounded rectangle: a superellipse through eight points)
    sec = [(hw * math.cos(ang) / max(abs(math.cos(ang)), abs(math.sin(ang))) ** 0.35, hh * math.sin(ang) / max(abs(math.cos(ang)), abs(math.sin(ang))) ** 0.35)
           for ang in [math.pi / 8 + k * math.pi / 4 for k in range(8)]]
    bm = bmesh.new()
    rings = []
    for i in range(seg + 1):
        t_ = a0 + (a1 - a0) * i / seg
        c, s = math.cos(t_), math.sin(t_)
        rings.append([bm.verts.new(((R + u) * c, v, (R + u) * s)) for (u, v) in sec])
    n = len(sec)
    for i in range(seg):
        A_, B_ = rings[i], rings[i + 1]
        for j in range(n): bm.faces.new((A_[j], A_[(j + 1) % n], B_[(j + 1) % n], B_[j]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K.put(m, 'plastic', col, bm, M)

def coil(m, col, x0, x1, rc, rt, turns, M, y=0.0, z=0.0, seg=10):
    """a coiled spring along x from x0 to x1: coil radius rc, wire radius rt"""
    n = int(turns * seg)
    pts = [Vector((x0 + (x1 - x0) * k / n, y + rc * math.sin(2 * math.pi * turns * k / n), z + rc * math.cos(2 * math.pi * turns * k / n))) for k in range(n + 1)]
    for k in range(n):
        rod(m, col, tuple(pts[k]), tuple(pts[k + 1] + (pts[k + 1] - pts[k]) * 0.08), rt, M, segs=6, bev=0.0)

def beartrap(m, M, shut=False, chain=True, stake='down', links=4):
    R, HY = 0.95, 0.16                                                # the jaws' radius, the hinge line's height
    # the frame: a chamfered bar with round bosses at the hinges
    box(m, TRAPD, -1.15, 0.0, -0.2, 1.15, 0.2, 0.2, M, bev=0.08)
    for sx in (-1, 1):
        cyl(m, TRAPD, 0.17, -0.12, 0.12, M @ Tr(sx * R, HY, 0) @ Rz(D(90)), segs=14, bev=0.04)
        # a coiled spring off each end, its far end on a round eye
        coil(m, TRAP2, sx * 1.12, sx * 1.72, 0.22, 0.095, 2.5, M, y=0.23)
        torus(m, TRAP2, 0.19, 0.075, M @ Tr(sx * 1.95, 0.16, 0) @ Rx(D(90)), seg=16, rseg=7)
    # the pan (the round trigger plate): a rimmed disc in the one accent, its dog bar
    cyl(m, RUST, 0.4, 0.04, 0.17, M, segs=24, bev=0.04)
    torus(m, '8a5236', 0.37, 0.045, M @ Tr(0, 0.17, 0), seg=24, rseg=6)
    box(m, TRAPD, -0.05, 0.12, -0.06, 0.55, 0.2, 0.06, M, bev=0.03)
    # the two jaws: solid curved bands with a row of chunky teeth; shut, each turns 90 degrees up about the hinge line
    for sz in (-1, 1):
        ang = 90 if shut else 32                                       # (set: the jaws stand a little open, as a cartoon trap)
        J = M @ Tr(0, HY, 0) @ Rx(D(-ang) if sz > 0 else D(ang))
        a0, a1 = (0.0, math.pi) if sz > 0 else (math.pi, 2 * math.pi)
        band(m, TRAP, R, 0.12, 0.11, J, a0, a1, seg=26)
        n = 6
        for k in range(n):
            t_ = a0 + (a1 - a0) * (k + (0.55 if sz > 0 else 1.05)) / (n + 0.6)
            x, z = R * math.cos(t_), R * math.sin(t_)
            T = J @ Tr(x, 0.09, z) @ Ry(-t_ + math.pi / 2)
            plate(m, STEEL, [(-0.16, 0.0), (0.16, 0.0), (0.05, 0.36), (-0.05, 0.36)], 0.16, T, bev=0.03)
    if chain:
        # stretched oval links off the right spring's eye to a ring and the stake
        x = 2.15
        for k in range(links):
            T = M @ Tr(x + k * 0.36, 0.16 if k % 2 == 0 else 0.07, 0.0) @ (Rx(D(90)) if k % 2 == 0 else I4) @ Matrix.Diagonal((1.5, 1.0, 1.0, 1.0))
            torus(m, TRAP2, 0.14, 0.07, T, seg=14, rseg=7)
        xe = x + links * 0.36 + 0.12
        torus(m, TRAPD, 0.19, 0.05, M @ Tr(xe, 0.06, 0.0), seg=16, rseg=7)
        if stake == 'down':                                            # driven into the ground: its head and a little shank
            cyl(m, TRAPD, 0.07, 0.0, 0.34, M, x=xe + 0.16, z=0.0, segs=10, bev=0.02)
            cyl(m, TRAPD, 0.13, 0.32, 0.42, M, x=xe + 0.16, z=0.0, segs=12, bev=0.03)
        else:                                                          # lying beside it
            rod(m, TRAPD, (xe + 0.12, 0.07, 0.0), (xe + 0.12, 0.07, 0.95), 0.07, M, r2=0.02, segs=10)
            cyl(m, TRAPD, 0.13, 0.0, 0.1, M @ Tr(xe + 0.12, 0.07, -0.02) @ Rx(D(90)), segs=12, bev=0.03)

# ---------------------------------------------------------------- how each sits on the pick table (its HOLD frame -> the
# table: feet on y 0, its middle over the origin) and its scale (the old hiT_ pieces' size class)
def lay(rot, up, s):
    return Sc(s) @ Tr(0, up, 0) @ rot

def m3(cols):
    """a turn from the images of the hold frame's x, y, z axes"""
    (a, b, c) = cols
    return Matrix(((a[0], b[0], c[0], 0), (a[1], b[1], c[1], 0), (a[2], b[2], c[2], 0), (0, 0, 0, 1)))

# the medkit upright, its handle on top, a big face (with the plus) toward the front
T_MEDKIT = lay(m3(((0, 0, 1), (1, 0, 0), (0, 1, 0))), 1.5, 1.12)
# the bat on its side along x, tipped so the knob and the barrel both touch
T_BAT = Ry(D(-8)) @ Tr(0.1, 0.0, 0.0) @ Tr(0, 0.334, 0) @ Rz(D(1.3)) @ m3(((0, 0, 1), (1, 0, 0), (0, -1, 0))) @ Tr(0, -1.1, 0)
# the spray standing on its base
T_SPRAY = lay(I4, 0.66, 1.25)
# the taser and the prop gun lying on their left flank (the right one's panel up), pointing left
T_TASER = Ry(D(180)) @ lay(m3(((0, 1, 0), (0, 0, -1), (-1, 0, 0))), 0.31, 0.95) @ Tr(0, -0.4, 0.45)
T_PROP = Ry(D(180)) @ lay(m3(((0, 1, 0), (0, 0, -1), (-1, 0, 0))), 0.36, 1.0) @ Tr(0, -0.5, 0.4)

ITEMS = ('medkit', 'bandage', 'bat', 'spray', 'taser', 'propgun', 'beartrap')

def build(spread=False, hand=None):
    """every piece; spread: each table piece at its own spot for the previews (else all at the origin, as the import
       wants them); hand(id) -> the matrix of the fist holding item id (the previews' stand-ins), else the origin"""
    at = {}
    def where(name, x, z):
        at[name] = (x, z)
        return Tr(x, 0, z) if spread else I4
    H = (lambda i: hand(i)) if hand else (lambda i: I4)
    # held
    medkit('hiH_medkit', H('medkit'))
    bandage_held('hiH_bandage', H('bandage'))
    bat('hiH_bat', H('bat'))
    spray('hiH_spray', H('spray'))
    taser('hiH_taser', H('taser'))
    propgun('hiH_propgun', H('propgun'))
    # the shut trap in the hand: its frame's x along the fist's axis (+y), its up (+y) back toward the wrist (+z): the
    # closed jaws' top (y 0.14 + 0.95) at the fist
    Hm = m3(((0, 1, 0), (0, 0, 1), (1, 0, 0))) @ Tr(0, -1.09, 0)
    beartrap('hiH_beartrap', H('beartrap') @ Hm, shut=True, chain=False)
    # the table versions
    medkit('hiT_medkit', where('hiT_medkit', -12, 0) @ T_MEDKIT)
    bandage_table('hiT_bandage', where('hiT_bandage', -8, 0))
    bat('hiT_bat', where('hiT_bat', -2, 0) @ T_BAT)
    spray('hiT_spray', where('hiT_spray', 3, 0) @ T_SPRAY)
    taser('hiT_taser', where('hiT_taser', 6, 0) @ T_TASER)
    propgun('hiT_propgun', where('hiT_propgun', 10, 0) @ T_PROP)
    beartrap('hiT_beartrap', where('hiT_beartrap', 15, 0) @ Tr(-0.2, 0, -0.2) @ Sc(0.5), shut=False, chain=True, stake='flat', links=2)
    # on the floor (the avatar's scale)
    beartrap('hiP_beartrap', where('hiP_beartrap', 22, 0), shut=False, chain=True, stake='down')
    beartrap('hiP_beartrap_shut', where('hiP_beartrap_shut', 28, 0), shut=True, chain=True, stake='down')
    return at

if __name__ == '__main__':
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    build(spread=False)
    K.finish('hunt_items2', OUT_DIR)
