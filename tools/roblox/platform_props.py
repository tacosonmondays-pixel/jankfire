# Platform's dedicated props (3 Dec 2026, the batch 4 prop audit; the owner: "can they be one piece? it looks ugly when
# you can tell they're like 3 different pieces, and they're not even aligned correctly"). Each prop the critics flagged
# on the oil rig is drawn here as its own model, in one fused body per colour, ON the web map's boxes for it (named by
# shared/map.js: chopper(), the helideck's windsock, the flare boom, xmasTree(), the pig launcher, the pumps...). The
# boxes they replace are CLAIMED: platform_models' generic dressing skips them (their hit boxes stay the web's).
# Coordinates: the web's metres x S (3 studs), Roblox space (y up), like platform_models.
import math
import bmesh, bpy
from mathutils import Matrix, Vector
import arenakit as K
from arenakit import Tr, Rx, Ry, Rz
import fusekit as FK

S = K.S
I4 = Matrix.Identity(4)
UP = Rx(-math.pi / 2)                  # (fusekit's lathes turn round z; this stands one up on y)
ALONG_X = Ry(math.pi / 2)              # (... and this lays one along x)

# ---------------------------------------------------------------- adapter
def fz(m, col, solids, cuts=(), bevel=0.15, segs=3, mode='after', angle=30, kind='plastic'):
    K.put(m, kind, col, FK.fuse(kind, col, list(solids), cuts=list(cuts), bevel=bevel, segs=segs, angle=angle, mode=mode, emit=False))
def fcarve(m, col, solids, cuts, bevel=0.2, segs=3, cut_bevel=0.04, cuts1=(), kind='plastic'):
    bm = FK.fuse(kind, col, list(solids), cuts=list(cuts1), bevel=bevel, segs=segs, emit=False)
    K.put(m, kind, col, FK.fuse(kind, col, [FK.bm_solid(bm)], cuts=list(cuts), bevel=cut_bevel, segs=2, angle=60, clamp=True, emit=False))
def fall(m, col, solids, kind='plastic'):
    for o in solids:
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        d = o.data; bpy.data.objects.remove(o, do_unlink=True)
        if d.users == 0: bpy.data.meshes.remove(d)
        K.put(m, kind, col, bm)
def fb(x0, y0, z0, x1, y1, z1, M=None):
    return FK.box(min(x0, x1), min(y0, y1), min(z0, z1), max(x0, x1), max(y0, y1), max(z0, z1), M=M if M is not None else I4)
def fcy(x, y0, z, r, h, segs=24, r2=None):
    """a cylinder standing on y0"""
    return FK.cyl(r, y0, y0 + h, segs=segs, axis='y', r2=r2, M=Tr(x, 0, z))
def fcx(x0, x1, y, z, r, segs=24, r2=None):
    """a cylinder lying along x"""
    return FK.cyl(r, x0, x1, segs=segs, axis='x', r2=r2, M=Tr(0, y, z))
def fcz(z0, z1, x, y, r, segs=24, r2=None):
    """a cylinder lying along z"""
    return FK.cyl(r, z0, z1, segs=segs, x=x, y=y, r2=r2)
def lathe_y(prof, x, y, z, segs=28):
    """a turned body standing up: prof [(r, height)]"""
    return FK.lathe_solid(prof, segs=segs, M=Tr(x, y, z) @ UP)
def lathe_x(prof, x, y, z, segs=28, M=None):
    """a turned body lying along +x: prof [(r, distance along x)]"""
    return FK.lathe_solid(prof, segs=segs, M=(M if M is not None else I4) @ Tr(x, y, z) @ ALONG_X)
def bar(a, b, w, h=None):
    """a square bar w wide (h deep) from point a to point b"""
    a, b = Vector(a), Vector(b)
    L = (b - a).length
    q = Vector((0, 1, 0)).rotation_difference((b - a).normalized()).to_matrix().to_4x4()
    hh = (h or w) / 2
    return FK.box(-w / 2, -L / 2, -hh, w / 2, L / 2, hh, M=Tr(*((a + b) / 2)) @ q)
def rod(a, b, r, segs=12):
    """a round bar from point a to point b"""
    a, b = Vector(a), Vector(b)
    L = (b - a).length
    q = Vector((0, 1, 0)).rotation_difference((b - a).normalized()).to_matrix().to_4x4()
    return FK.cyl(r, -L / 2, L / 2, segs=segs, axis='y', M=Tr(*((a + b) / 2)) @ q)
def wheel_x(x, y, z, R, t, w=0.35, spokes=4, segs=28):
    """a handwheel in the y-z plane at x: its rim (R, tube t), spokes, a hub: solids to fuse"""
    rim = FK.fuse('plastic', '000000', [fcx(x - w / 2, x + w / 2, y, z, R + t, segs=segs)], cuts=[fcx(x - w, x + w, y, z, R - t, segs=segs)], bevel=0.0, emit=False)
    out = [FK.bm_solid(rim), fcx(x - w * 0.8, x + w * 0.8, y, z, R * 0.22, segs=14)]
    for k in range(spokes // 2):
        a = math.pi * k / (spokes // 2)
        out.append(FK.box(x - w * 0.3, -R + t * 0.5, -t * 0.55, x + w * 0.3, R - t * 0.5, t * 0.55, M=Tr(0, y, z) @ Rx(a)))
    return out

# ---------------------------------------------------------------- the claims: web boxes a model here replaces
CLAIMS = []   # (x0, y0, z0, x1, y1, z1, mats or None), studs
def claim(x0, y0, z0, x1, y1, z1, mats=None):
    CLAIMS.append((min(x0, x1), min(y0, y1), min(z0, z1), max(x0, x1), max(y0, y1), max(z0, z1), set(mats) if mats else None))
def claimed(b):
    """is web box b (metres) inside a claim (by its centre, and its material when the claim names some)?"""
    x0, y0, z0, x1, y1, z1 = K.sb(b)
    cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
    for (a0, b0, c0, a1, b1, c1, mats) in CLAIMS:
        if a0 <= cx <= a1 and b0 <= cy <= b1 and c0 <= cz <= c1 and (mats is None or b['mat'] in mats):
            return True
    return False

# ---------------------------------------------------------------- palette (platform_models' own)
STEEL, STEEL2, DARK = '7f858c', '676d74', '41464d'
YEL, YEL2 = 'b89b4e', '9a8243'
WHITE, WHITE2 = 'd2d0ca', 'bebcb6'
RED, RED2 = '8e534a', '6f423c'
BLUE, BLUE2 = '5f7283', '4d5d6b'
ORANGE, PALE = 'c07a45', 'dcd6cb'
PIPE, PIPE2 = '8a8f94', '6e7378'
WOOD = '9d8467'
GLASS = '8fa3ad'
FLAME, FLAME2 = 'ff9a3c', 'ffd27a'

# ================================================================ the helideck: the windsock, the helicopter
def windsock():
    """the helideck's windsock (the web's thin pole and a floating orange box, critic 2): a steel mast on a bracket at
    the net's corner, a pivot collar, a hoop and the sock itself, tapering and drooping a little, in banded orange and
    pale"""
    m = 'pf_helideck'
    mx, mz = 52.675 * S, -10.225 * S
    y0, top = 10.05 * S, 14.0 * S
    claim(mx - 1.0, y0 - 0.5, mz - 1.5, 54.4 * S, top + 1.0, mz + 1.5, ('metal', 'lifeboat'))
    fz(m, STEEL2, [fb(mx - 0.7, y0 - 0.2, mz - 0.7, mx + 0.7, y0 + 0.45, mz + 0.7),
                   lathe_y([(0.0, 0.0), (0.55, 0.0), (0.42, 0.8), (0.32, 1.4), (0.32, top - y0 - 1.4), (0.46, top - y0 - 1.3), (0.46, top - y0 - 0.8), (0.32, top - y0 - 0.7),
                            (0.32, top - y0 + 0.2), (0.5, top - y0 + 0.4), (0.0, top - y0 + 0.75)], mx, y0, mz, segs=16)], bevel=0.06, segs=2, angle=35)
    # the sock: off the collar on a short arm, its mouth held open by a hoop, five bands to the tail, drooping 12 degrees
    yc = top - 0.8 * S / 3 * 2
    Msock = Tr(mx + 0.55, yc, mz) @ Rz(-0.21)
    fz(m, DARK, [fb(-0.1, -0.12, -0.12, 0.62, 0.12, 0.12, M=Tr(mx, yc, mz) @ Rz(-0.21)), _ring_x(1.0, 1.18, 0.22, Msock)], bevel=0.03, segs=1)
    L, r0, r1 = 4.6, 0.98, 0.42
    for k in range(5):
        a, b_ = k / 5, (k + 1) / 5
        ra, rb = r0 + (r1 - r0) * a, r0 + (r1 - r0) * b_
        fall(m, ORANGE if k % 2 == 0 else PALE, [lathe_x([(0.0, L * a), (ra, L * a), (rb, L * b_), (0.0, L * b_)], 0.12, 0.0, 0.0, segs=24, M=Msock)])

def chopper():
    """the parked helicopter on the helideck's H (the web's chopper(): a box cabin, a glass box, a plank tail, critic 3):
    ONE red body (a rounded cabin running into the tapering tail boom, the fin and the tailplane), a canopy shell over
    the nose, ONE dark skid set (two tubes, upturned at the front, four struts), ONE rotor (mast, hub, four blades) and a
    tail rotor"""
    m = 'pf_helideck'
    X, Y, Z = 45.5 * S, (10.8 + 0.03) * S, 0.5 * S
    claim(X - 30.0, Y - 0.1, Z - 21.0, X + 12.0, Y + 14.0, Z + 21.0, ('toyred', 'glass', 'metal', 'tire'))
    cy = Y + 5.1                                        # the cabin's axis
    fin = FK.bm_solid(_prism_xy([(-23.2, cy - Y + 0.4), (-26.4, 12.0), (-27.9, 12.0), (-26.9, cy - Y)], -0.3, 0.3), M=Tr(X, Y, Z))
    body = [lathe_x([(0.0, -8.6), (1.6, -8.4), (2.6, -6.4), (3.25, -3.0), (3.4, 1.0), (3.2, 4.8), (2.7, 7.4), (1.8, 9.3), (0.0, 10.4)], X, cy, Z, segs=32),
            lathe_x([(0.0, -26.0), (0.62, -26.0), (1.35, -6.5), (0.0, -6.0)], X, cy + 0.9, Z, segs=20),             # the tail boom
            fin,
            fb(X - 22.6, cy + 0.65, Z - 2.6, X - 19.8, cy + 1.05, Z + 2.6),                                          # the tailplane
            lathe_x([(0.0, -1.6), (1.6, -1.6), (1.9, -0.6), (1.9, 1.6), (1.4, 2.6), (0.0, 2.6)], X, cy + 2.3, Z, segs=20)]   # the engine fairing
    nose = (X + 3.0, cy - 0.6)                           # the canopy takes the nose's upper front
    fz(m, RED, body, cuts=[fb(nose[0], nose[1], Z - 9, X + 12, cy + 9, Z + 9)], bevel=0.12, segs=2, angle=40)
    glass = FK.fuse('plastic', GLASS, [lathe_x([(0.0, 2.6), (3.39, 2.6), (3.27, 4.8), (2.76, 7.4), (1.84, 9.3), (0.0, 10.55)], X, cy, Z, segs=32)],
                    cuts=[fb(X - 1, cy - 9, Z - 9, X + 12, nose[1], Z + 9), fb(X - 1, nose[1] - 1, Z - 9, nose[0], cy + 9, Z + 9)], bevel=0.0, emit=False)
    K.put(m, 'glass', GLASS, glass)
    sk = []
    for s in (-1, 1):
        zs = Z + s * 3.9
        sk.append(fcx(X - 7.8, X + 6.6, Y + 0.3, zs, 0.32, segs=12))
        sk.append(rod((X + 6.5, Y + 0.3, zs), (X + 8.6, Y + 1.2, zs), 0.32))                                    # its upturned toe
        for xk in (-4.2, 4.2):
            sk.append(rod((X + xk, Y + 0.3, zs), (X + xk + 0.4, cy - 2.6, Z + s * 1.9), 0.24))
    fz(m, DARK, sk, bevel=0.05, segs=1)
    rot = [lathe_y([(0.0, 0.0), (0.7, 0.0), (0.55, 1.1), (0.55, 1.6), (1.05, 1.7), (1.05, 2.15), (0.0, 2.3)], X, cy + 3.4, Z, segs=16)]
    for k in range(2):
        a = math.pi / 4 + k * math.pi / 2
        rot.append(FK.box(-17.5, -0.12, -0.55, 17.5, 0.12, 0.55, M=Tr(X, cy + 5.55, Z) @ Ry(a)))
    fz(m, DARK, rot, bevel=0.06, segs=1)
    tr = [fcz(Z + 0.3, Z + 0.95, X - 26.3, cy + 1.2, 0.35, segs=12)]
    for k in range(2):
        tr.append(FK.box(-0.11, -2.4, -0.06, 0.11, 2.4, 0.06, M=Tr(X - 26.3, cy + 1.2, Z + 0.85) @ Rz(math.pi / 4 + k * math.pi / 2)))
    fz(m, DARK, tr, bevel=0.03, segs=1)

def _prism_xy(pts, z0, z1):
    """an outline [(x, y)] pushed along z from z0 to z1: a bmesh"""
    bm = bmesh.new()
    a = [bm.verts.new((x, y, z0)) for (x, y) in pts]
    b = [bm.verts.new((x, y, z1)) for (x, y) in pts]
    bm.faces.new(a); bm.faces.new(b)
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm

# ================================================================ the flare boom and its flame
def flare():
    """the flare boom out west (the web's stepped 'truss' boxes under its catwalk, a red box stack, box flames, critic
    3): a lattice boom under the catwalk (four chords, verticals and diagonals on its sides and bottom), the flare stack
    round with its flanges and a flared wind shield at the tip, the flame a leaning glow in two layers"""
    m = 'pf_flare'
    claim(-187.0, -7.0, 63.0, -106.0, 36.0, 69.5, ('truss',))
    claim(-199.0, 35.0, 59.0, -186.0, 72.0, 73.0, ('flame', 'neonyellow', 'neonred', 'rigred'))
    z0, z1 = 21.45 * S, 22.55 * S
    def ytop(x): return (-0.35 + 0.45 * (-36.0 - x / S)) * S        # the boom's top chord under the stair's treads
    xs = [(-36.0 - 1.625 * k) * S for k in range(17)]                  # nodes every 1.625 m
    members = []
    for zz in (z0, z1):
        members.append(bar((xs[0], ytop(xs[0]), zz), (xs[-1], ytop(xs[-1]), zz), 0.55))
        members.append(bar((xs[0], ytop(xs[0]) - 4.35, zz), (xs[-1], ytop(xs[-1]) - 4.35, zz), 0.55))
        for k in range(len(xs)):
            members.append(bar((xs[k], ytop(xs[k]), zz), (xs[k], ytop(xs[k]) - 4.35, zz), 0.4))
            if k + 1 < len(xs):
                a, b_ = (xs[k], ytop(xs[k]) - (0 if k % 2 == 0 else 4.35), zz), (xs[k + 1], ytop(xs[k + 1]) - (4.35 if k % 2 == 0 else 0), zz)
                members.append(bar(a, b_, 0.36))
    for k in range(len(xs) - 1):                                      # the bottom's zigzag
        za, zb = (z0, z1) if k % 2 == 0 else (z1, z0)
        members.append(bar((xs[k], ytop(xs[k]) - 4.35, za), (xs[k + 1], ytop(xs[k + 1]) - 4.35, zb), 0.32))
    fall(m, YEL, members)
    # the stack on the tip platform (the web's red box: its hit box stays)
    sx, sz, sy0, sy1 = -64.5 * S, 22.0 * S, 11.7 * S, 15.5 * S
    h = sy1 - sy0
    fz(m, RED, [lathe_y([(0.0, 0.0), (2.0, 0.0), (2.0, 0.45), (1.45, 0.6), (1.45, h * 0.45), (1.7, h * 0.45 + 0.1), (1.7, h * 0.45 + 0.45), (1.45, h * 0.45 + 0.55),
                         (1.45, h - 1.5), (2.45, h - 0.2), (2.45, h + 0.3), (1.2, h + 0.3), (0.0, h + 0.1)], sx, sy0, sz, segs=28)], bevel=0.06, segs=2, angle=35)
    fz(m, DARK, [lathe_y([(0.0, 0.0), (0.42, 0.0), (0.42, 1.4), (0.6, 1.6), (0.0, 1.7)], sx + 1.6, sy1 - 0.4, sz, segs=12)], bevel=0.03, segs=1)   # the pilot
    # the flame: a teardrop leaning down-wind (to -x), a hotter core inside it, two small tongues
    tear = [(0.0, 0.0), (1.6, 0.5), (2.9, 2.2), (3.4, 4.6), (3.15, 7.6), (2.4, 11.0), (1.3, 14.6), (0.45, 17.2), (0.0, 18.4)]
    Ml = Tr(sx, sy1 + 0.2, sz) @ Rz(0.16)
    fall(m, FLAME, [FK.lathe_solid(tear, segs=24, M=Ml @ UP)], kind='neon')
    fall(m, FLAME2, [FK.lathe_solid([(r * 0.55, y * 0.6) for (r, y) in tear], segs=20, M=Ml @ Tr(0, 0.4, 0) @ UP)], kind='neon')
    for (dx, dz, sc) in ((-2.4, 1.4, 0.32), (1.9, -1.6, 0.26)):
        fall(m, FLAME, [FK.lathe_solid([(r * sc, y * sc) for (r, y) in tear], segs=16, M=Ml @ Tr(dx, 1.2, dz) @ Rz(0.3 if dx < 0 else -0.25) @ UP)], kind='neon')

# ================================================================ the cellar deck: the wellhead christmas trees
BAUBLE = ('b9858b', '6e8384', 'c9a95a')
def xmas_trees():
    """the six wellhead christmas trees (the web's red pillar and crossbar with cube baubles, critic 4): ONE red valve
    stack (spools and flanges up to the cap, the cross with its wing valves' flanges), ONE yellow pair of handwheels and
    the tree cap, a star on top, round baubles on the stack, two tinsel rings"""
    m = 'pf_xmas'
    y = -7.2 * S
    for x0 in (-4.5, 0.0, 4.5):
        for z0 in (-2.7, 2.7):
            x, z = x0 * S, z0 * S
            claim(x - 3.9, y - 0.1, z - 1.6, x + 3.9, y + 9.5, z + 1.6, ('rigred', 'rigyellow', 'neonyellow', 'toypink', 'toyteal', 'toyyellow', 'neongreen', 'neonpink'))
            stack = lathe_y([(0.0, 0.0), (1.65, 0.0), (1.65, 0.45), (1.15, 0.55), (1.15, 1.0), (1.5, 1.0), (1.5, 1.35), (1.15, 1.45), (1.15, 2.55), (1.5, 2.55), (1.5, 2.9),
                             (1.1, 3.0), (1.1, 4.5), (1.45, 4.5), (1.45, 4.85), (1.05, 4.95), (1.05, 6.4), (1.35, 6.4), (1.35, 6.75), (0.0, 6.75)], x, y, z, segs=28)
            cross = [fcx(x - 2.95, x + 2.95, y + 3.75, z, 0.72, segs=20)]
            for s in (-1, 1):
                cross.append(fcx(x + s * 2.05 - 0.2, x + s * 2.05 + 0.2, y + 3.75, z, 1.0, segs=20))       # the wing valves' flanges
                cross.append(fb(x + s * 2.55 - 0.45, y + 3.0, z - 0.75, x + s * 2.55 + 0.45, y + 4.5, z + 0.75))  # their bodies
            fz(m, RED, [stack] + cross, bevel=0.08, segs=2, angle=35)
            hw = []
            for s in (-1, 1):
                hw += wheel_x(x + s * 3.35, y + 3.75, z, 1.05, 0.17)
                hw.append(fcx(min(x + s * 2.9, x + s * 3.35), max(x + s * 2.9, x + s * 3.35), y + 3.75, z, 0.22, segs=12))
            hw.append(lathe_y([(0.0, 0.0), (1.4, 0.0), (1.4, 0.3), (0.9, 0.55), (0.0, 0.6)], x, y + 6.7, z, segs=24))   # the tree cap
            fz(m, YEL, hw, bevel=0.04, segs=1)
            st = [FK.prism_solid(_star(1.0, 0.45), -0.2, 0.2, M=Tr(x, y + 8.25, z) @ Rx(math.pi / 2))]
            st.append(FK.prism_solid(_star(1.0, 0.45), -0.2, 0.2, M=Tr(x, y + 8.25, z) @ Rz(math.pi / 2) @ Rx(math.pi / 2)))
            fz(m, FLAME2, st, bevel=0.03, segs=1, kind='neon')
            for k in range(6):
                a = k * 2 * math.pi / 6 + (0.4 if x0 > 0 else 0.0)
                hb = (0.9, 2.1, 5.3, 1.7, 3.3, 5.7)[k]
                r = 1.28 if hb < 4.5 else 1.18
                fall(m, BAUBLE[k % 3], [lathe_y([(0.0, -0.4), (0.3, -0.3), (0.42, 0.0), (0.3, 0.3), (0.0, 0.4)], x + math.cos(a) * r, y + hb, z + math.sin(a) * r, segs=12)])
            for (yy, col) in ((5.55, 'a7c79a'), (1.75, 'e0b9a0')):
                fall(m, col, [_ring_y(x, y + yy, z, 1.1, 1.3, 0.16)], kind='neon')

def _star(R, r):
    """a five-pointed star outline [(x, y)] in its own plane (prism_solid pushes along y: callers turn it upright)"""
    return [((R if k % 2 == 0 else r) * math.sin(math.pi * k / 5), (R if k % 2 == 0 else r) * math.cos(math.pi * k / 5)) for k in range(10)]

def _ring_y(x, y, z, r0, r1, h, segs=32):
    """a flat ring (an annulus r0..r1, h tall) round a vertical axis"""
    bm = bmesh.new()
    prof = [(r0, 0.0), (r1, 0.0), (r1, h), (r0, h)]
    rings = [[bm.verts.new((x + r * math.cos(2 * math.pi * k / segs), y + yy, z + r * math.sin(2 * math.pi * k / segs))) for (r, yy) in prof] for k in range(segs)]
    for k in range(segs):
        a_, b_ = rings[k], rings[(k + 1) % segs]
        for j in range(4): bm.faces.new((a_[j], b_[j], b_[(j + 1) % 4], a_[(j + 1) % 4]))
    return FK.bm_solid(bm)

def _ring_x(r0, r1, w, M, segs=28):
    """a hoop round the x axis (r0..r1, w long along x), placed by M"""
    bm = bmesh.new()
    prof = [(r0, 0.0), (r1, 0.0), (r1, w), (r0, w)]
    rings = [[bm.verts.new((xx, r * math.cos(2 * math.pi * k / segs), r * math.sin(2 * math.pi * k / segs))) for (r, xx) in prof] for k in range(segs)]
    for k in range(segs):
        a_, b_ = rings[k], rings[(k + 1) % segs]
        for j in range(4): bm.faces.new((a_[j], b_[j], b_[(j + 1) % 4], a_[(j + 1) % 4]))
    return FK.bm_solid(bm, M=M)

# ================================================================ small deck props (critic 4-5: "a grey skid slab", "a maroon box with a slab",
# "deck cargo"): each its own model on its web box
def pig_launcher():
    """the pig launcher on the cellar deck (the web's long grey box and a yellow plate): a barrel on three saddles, the
    closure door at its east end (a flange, a domed door, its hinge arm), a reducer at the west end into the line going
    down through the deck, two valves with handwheels"""
    m = 'pf_cellar'
    y = -7.2 * S
    x0, x1, z0, z1 = 8.0 * S, 18.0 * S, -16.0 * S, -15.0 * S
    zc, r = (z0 + z1) / 2, 1.25
    yc = y + 1.6
    claim(x0 - 1.0, y - 0.1, z0 - 1.5, x1 + 1.5, y + 4.0, z1 + 1.5, ('rigsteel', 'rigyellow', 'metal'))
    body = [lathe_x([(0.0, 0.0), (0.7, 0.0), (0.7, 1.4), (r, 3.2), (r, x1 - x0 - 2.2), (r + 0.35, x1 - x0 - 2.2), (r + 0.35, x1 - x0 - 1.5), (0.0, x1 - x0 - 1.5)], x0, yc, zc, segs=24)]
    for xs in (x0 + 5.0, (x0 + x1) / 2 + 2.0, x1 - 4.5):
        body.append(fb(xs - 0.45, y, zc - 1.1, xs + 0.45, yc - 0.6, zc + 1.1))                     # saddles
    body.append(fcy(x0 + 0.7, y - 0.2, zc, 0.7, yc - y + 0.2, segs=16))                            # the line down into the deck
    fz(m, STEEL, body, bevel=0.1, segs=2, angle=35)
    door = [lathe_x([(0.0, 0.0), (r + 0.35, 0.0), (r + 0.35, 0.45), (r, 0.6), (r * 0.6, 1.15), (0.0, 1.3)], x1 - 1.5, yc, zc, segs=24),
            fb(x1 - 1.4, yc - 0.18, zc + r + 0.1, x1 - 0.3, yc + 0.18, zc + r + 0.75)]                     # the hinge arm
    fz(m, YEL, door, bevel=0.05, segs=2)
    vv = []
    for xv in (x0 + 7.0, x0 + 17.0):
        vv.append(fcy(xv, yc + r - 0.3, zc, 0.45, 1.3, segs=14))
        vv += [FK.bm_solid(FK.fuse('plastic', YEL, [fcy(xv, yc + r + 1.0, zc, 0.95, 0.22, segs=24)], cuts=[fcy(xv, yc + r + 0.9, zc, 0.72, 0.5, segs=24)], bevel=0.0, emit=False)),
               fb(xv - 0.85, yc + r + 1.02, zc - 0.12, xv + 0.85, yc + r + 1.2, zc + 0.12), fb(xv - 0.12, yc + r + 1.02, zc - 0.85, xv + 0.12, yc + r + 1.2, zc + 0.85)]
    fz(m, DARK, vv, bevel=0.04, segs=1)

def cellar_pumps():
    """the three pumps on the cellar deck (the web's blue boxes): each a skid with a motor (a ribbed drum, an end cap)
    coupled to a pump casing (a short drum, its outlet up), one blue body on a dark skid"""
    m = 'pf_cellar'
    y = -7.2 * S
    for (a0, a1, c0, c1, h) in ((-22, -18, -18, -15.5, 1.6), (18, 22, 15.5, 18, 1.6), (-26, -23, 10, 13, 2.2)):
        x0, x1, z0, z1 = a0 * S, a1 * S, c0 * S, c1 * S
        claim(x0 - 0.3, y - 0.1, z0 - 0.3, x1 + 0.3, y + h * S + 0.5, z1 + 0.3, ('rigblue',))
        alongX = (x1 - x0) >= (z1 - z0)
        L, W = (x1 - x0, z1 - z0) if alongX else (z1 - z0, x1 - x0)
        Mw = Tr((x0 + x1) / 2, y, (z0 + z1) / 2) @ (I4 if alongX else Ry(math.pi / 2))
        r = min(W * 0.4, h * S * 0.42)
        yc = 0.7 + r
        fz(m, DARK, [fb(-L / 2, 0.0, -W / 2, L / 2, 0.7, W / 2, M=Mw)], bevel=0.12, segs=2)
        motor = [lathe_x([(0.0, 0.0), (r * 0.8, 0.0), (r, 0.4), (r, L * 0.5), (r * 0.85, L * 0.55), (0.0, L * 0.55)], -L / 2 + 0.4, yc, 0.0, segs=24, M=Mw),
                 fb(-L / 2 + 1.0, 0.6, -r * 0.7, -L / 2 + L * 0.5, yc, r * 0.7, M=Mw)]                     # its feet
        fz(m, BLUE, motor, bevel=0.12, segs=2)
        fall(m, BLUE2, [_ring_x(r - 0.1, r + 0.12, 0.3, Mw @ Tr(-L / 2 + 1.4 + k * 0.9, yc, 0.0)) for k in range(int((L * 0.5 - 1.6) / 0.9))])   # its cooling ribs
        pump = [fcz(-r * 0.75, r * 0.75, L / 2 - r * 1.1, yc, r * 1.05, segs=24), fcy(L / 2 - r * 1.1, yc, 0.0, r * 0.4, r * 1.7, segs=16),
                fb(L / 2 - r * 2.0, 0.6, -r * 0.6, L / 2 - 0.2, yc, r * 0.6), fcx(-L / 2 + L * 0.55 - 0.3, L / 2 - r * 1.9, yc, 0.0, r * 0.45, segs=16)]
        fz(m, BLUE2, [_place(o, Mw) for o in pump], bevel=0.08, segs=2)

def _place(o, M):
    """move a fusekit solid by M (its mesh baked)"""
    o.data.transform(M); return o

def cargo_baskets():
    """two cargo baskets on the laydown deck (the web's maroon boxes with a slab on top, critic 4): ONE red basket (a
    frame of posts and rails round open mesh sides, its lifting eyes) with three pipes lying in it on bearers"""
    m = 'pf_cargo'
    for (a, c) in ((8.5, 15.0), (8.5, 18.6)):
        x0, x1, z0, z1, h = a * S, (a + 2.6) * S, c * S, (c + 2.0) * S, 0.9 * S
        claim(x0 - 0.3, -0.1, z0 - 0.3, x1 + 0.3, h + 2.5, z1 + 0.3, ('rigred', 'pipe'))
        body = [fb(x0, 0.0, z0, x1, h, z1)]
        cuts = [fb(x0 + 0.35, 0.35, z0 + 0.35, x1 - 0.35, h + 1.0, z1 - 0.35)]                    # the open top
        for k in range(4):                                                                       # the mesh sides: slots
            u0 = x0 + 0.7 + k * (x1 - x0 - 1.4) / 4
            cuts.append(fb(u0 + 0.15, 0.6, z0 - 1, u0 + (x1 - x0 - 1.4) / 4 - 0.15, h - 0.5, z0 + 0.5))
            cuts.append(fb(u0 + 0.15, 0.6, z1 - 0.5, u0 + (x1 - x0 - 1.4) / 4 - 0.15, h - 0.5, z1 + 1))
        for k in range(2):
            v0 = z0 + 0.7 + k * (z1 - z0 - 1.4) / 2
            cuts.append(fb(x0 - 1, 0.6, v0 + 0.15, x0 + 0.5, h - 0.5, v0 + (z1 - z0 - 1.4) / 2 - 0.15))
            cuts.append(fb(x1 - 0.5, 0.6, v0 + 0.15, x1 + 1, h - 0.5, v0 + (z1 - z0 - 1.4) / 2 - 0.15))
        eyes = [FK.bm_solid(FK.fuse('plastic', RED, [fb(ex - 0.45, h - 0.1, ez - 0.12, ex + 0.45, h + 0.75, ez + 0.12)], cuts=[fcz(ez - 1, ez + 1, ex, h + 0.35, 0.22, segs=12)], bevel=0.0, emit=False))
                for ex in (x0 + 0.5, x1 - 0.5) for ez in (z0 + 0.17, z1 - 0.17)]
        fcarve(m, RED, [body[0]] + eyes, cuts[1:], bevel=0.12, segs=2, cut_bevel=0.04, cuts1=cuts[:1])
        fall(m, WOOD, [fb(x0 + 0.5, 0.35, zz - 0.3, x1 - 0.5, 0.75, zz + 0.3) for zz in (z0 + 1.5, z1 - 1.5)])
        pp = []
        for (dx, dy) in ((-0.95, 0.0), (0.95, 0.0), (0.0, 1.55)):
            xc = (x0 + x1) / 2 + dx
            pp.append(fcz(z0 + 0.6, z1 - 0.6, xc, 0.75 + 0.9 + dy, 0.9, segs=18))
        fz(m, PIPE, pp, bevel=0.05, segs=1)

def gas_quad():
    """the gas bottle quad on the laydown deck (a yellow slab and green sticks): a yellow frame (base, corner posts, a
    top rail) round seven bottles (body, shoulder, neck, a dark valve cap)"""
    m = 'pf_cargo'
    x0, x1, z0, z1 = -1.0 * S, 3.0 * S, 24.2 * S, 25.6 * S
    claim(x0 - 0.3, -0.1, z0 - 0.4, x1 + 0.3, 6.6, z1 + 0.3, ('rigyellow', 'toygreen'))
    fr = [fb(x0 + 0.08, 0.0, z0 + 0.08, x1 - 0.08, 0.9, z1 - 0.08)]                                  # (no face shared: the union broke)
    for (px, pz) in ((x0, z0), (x1 - 0.5, z0), (x0, z1 - 0.5), (x1 - 0.5, z1 - 0.5)):
        fr.append(fb(px, 0.5, pz, px + 0.5, 5.4, pz + 0.5))
    fr += [fb(x0 + 0.12, 4.4, z0 - 0.06, x1 - 0.12, 4.8, z0 + 0.38), fb(x0 + 0.12, 4.4, z1 - 0.38, x1 - 0.12, 4.8, z1 + 0.06)]
    fz(m, YEL, fr, bevel=0.1, segs=2)
    bo, caps = [], []
    for k in range(7):
        bx = x0 + 1.3 + k * (x1 - x0 - 2.6) / 6
        bz = (z0 + z1) / 2
        bo.append(lathe_y([(0.0, 0.0), (0.62, 0.0), (0.68, 0.2), (0.68, 3.9), (0.55, 4.35), (0.28, 4.55), (0.28, 4.8), (0.0, 4.8)], bx, 0.85, bz, segs=18))
        caps.append(lathe_y([(0.0, 0.0), (0.36, 0.0), (0.36, 0.45), (0.2, 0.6), (0.0, 0.6)], bx, 5.6, bz, segs=12))
    fall(m, '7c8a6e', bo)
    fall(m, DARK, caps)

def pipe_stacks():
    """the drill pipe stacked either side of the V-door ramp (the web's flat 'pipe' slabs): timber bearers across, two
    layers of round pipe nested, their ends capped dark"""
    m = 'pf_cargo'
    for z00 in (-7.5, 4.0):
        x0, x1, z0, z1 = -12.5 * S, -5.0 * S, z00 * S, (z00 + 3.5) * S
        claim(x0 - 0.5, -0.1, z0 - 0.5, x1 + 0.5, 3.2, z1 + 0.5, ('pipe',))
        fall(m, WOOD, [fb(xb - 0.4, 0.0, z0 - 0.2, xb + 0.4, 0.35, z1 + 0.2) for xb in (x0 + 2.0, (x0 + x1) / 2, x1 - 2.0)])
        r, pp, ends = 0.62, [], []
        n0 = 7
        for layer in (0, 1):
            n = n0 - layer
            for k in range(n):
                zc = z0 + 0.95 + layer * r + k * 2 * r * 1.06
                yc = 0.35 + r + layer * r * 1.75
                xa, xb = x0 + 0.3 + layer * 0.5, x1 - 0.3 - (k % 3) * 0.4
                pp.append(fcx(xa, xb, yc, zc, r, segs=14))
                ends += [fcx(xa - 0.12, xa + 0.15, yc, zc, r * 0.92, segs=14), fcx(xb - 0.15, xb + 0.12, yc, zc, r * 0.92, segs=14)]
        fall(m, PIPE2, pp)
        fall(m, DARK, ends)

def mud_pumps():
    """the two mud pumps under the drill floor (the web's maroon boxes with a slab, critic 4): ONE red triplex pump (the
    crankcase with its curved top, the fluid end in front with three caps), a steel skid, the big pulley on its side"""
    m = 'pf_drill'
    for s in (-1, 1):
        x0, x1, z0, z1 = -22.0 * S, -18.0 * S, (s * 6.5 - 1) * S, (s * 6.5 + 1) * S
        claim(x0 - 0.5, -0.1, z0 - 0.5, x1 + 0.5, 2.6 * S + 0.5, z1 + 0.5, ('rigred', 'rigsteel'))
        zc, W = (z0 + z1) / 2, (z1 - z0)
        fz(m, STEEL2, [fb(x0, 0.0, z0, x1, 0.8, z1)], bevel=0.12, segs=2)
        arch = [(x0 + 0.5, 0.7), (x0 + 7.0, 0.7), (x0 + 7.0, 4.2)] + [(x0 + 3.75 + 3.25 * math.cos(math.pi * k / 12), 4.2 + 2.4 * math.sin(math.pi * k / 12)) for k in range(1, 12)] + [(x0 + 0.5, 4.2)]
        crank = [FK.bm_solid(_prism_xy(arch, z0 + 0.6, z1 - 0.6))]                                   # the crankcase: ONE arched body
        fluid = [fb(x0 + 6.8, 0.7, z0 + 0.9, x1 - 0.6, 3.8, z1 - 0.9)]
        for k in range(3):
            zz = z0 + 1.4 + k * (W - 2.8) / 2
            fluid.append(fcx(x1 - 1.0, x1 - 0.1, 2.6, zz, 0.75, segs=16))                               # the three valve caps
        fz(m, RED, crank, bevel=0.2, segs=3)                                                     # (two bodies: their union left black faces)
        fz(m, RED, fluid, bevel=0.12, segs=2)
        fz(m, DARK, [FK.cyl(2.2, z1 - 0.6 if s > 0 else z0 + 0.25, z1 - 0.25 if s > 0 else z0 + 0.6, segs=32, x=x0 + 3.75, y=3.6)], bevel=0.08, segs=2)   # the pulley
        fz(m, STEEL, [fb(x0 + 6.6, 3.8, z0 + 0.6, x1 - 0.4, 4.3, z1 - 0.6)], bevel=0.1, segs=2)                     # the suction manifold over it

def bop():
    """the blowout preventer under the drill floor (the web's red boxes and a grey spool): ONE red stack: the annular on
    top (round, domed), two ram blocks with their round bonnets out to both sides, the spool flanges, down into the
    cellar deck"""
    m = 'pf_drill'
    cx, cz = -24.0 * S, 0.0
    claim(cx - 4.5, -7.2 * S - 0.1, cz - 4.5, cx + 4.5, 7.0 * S - 0.6, cz + 4.5, ('bop', 'rigsteel', 'rigyellow'))
    st = [lathe_y([(0.0, 0.0), (2.1, 0.0), (2.1, 0.5), (1.6, 0.7), (1.6, 6.0), (2.2, 6.3), (2.6, 7.2), (2.6, 9.8), (2.0, 10.8), (1.4, 11.3), (1.1, 11.6), (1.35, 11.6),
                   (1.35, 12.1), (0.9, 12.2), (0.9, 20.9), (0.0, 20.9)], cx, 0.0, cz, segs=28),          # the annular over the rams, a spool up into the drill floor
          lathe_y([(0.0, 0.0), (1.7, 0.0), (1.7, 0.5), (1.3, 0.7), (1.3, 20.3), (0.0, 20.3)], cx, -21.6, cz, segs=24)]   # the riser down to the cellar deck
    for yb in (0.8, 3.5):                                                                  # two ram blocks
        st.append(fb(cx - 2.2, yb, cz - 2.2, cx + 2.2, yb + 2.3, cz + 2.2))
        for s in (-1, 1):
            st.append(fcz(cz + s * 2.0, cz + s * 4.1, cx, yb + 1.15, 0.95, segs=18) if s > 0 else fcz(cz - 4.1, cz - 2.0, cx, yb + 1.15, 0.95, segs=18))   # the bonnets
            st.append(fcz(cz + 4.0, cz + 4.3, cx, yb + 1.15, 1.2, segs=18) if s > 0 else fcz(cz - 4.3, cz - 4.0, cx, yb + 1.15, 1.2, segs=18))
    fz(m, RED, st, bevel=0.12, segs=2, angle=35)
    fz(m, YEL, [_ring_y(cx, yy, cz, 2.5, 2.78, 0.45) for yy in (7.6, 9.1)], bevel=0.04, segs=1)

# ================================================================ THE SNACK RUN, the supply boat (critic 4: "a red box hull, a white box bridge")
def supply_boat():
    """the supply boat moored below (shared/map.js snackRun(): a red box hull and stepped bow boxes, flat crash barriers,
    a white box bridge): ONE red hull with a rounded, raked bow and a pale band let along it, ONE red bulwark (the crash
    barriers with a rounded rail cap and ribs inside), ONE white bridge block with its window band set in and the
    wheelhouse on it (wrap-round windows, a visor), a mast with its radar bar and light, round tyre fenders on the
    landing side, the mooring ropes"""
    m = 'pf_boat'
    y = -12.0 * S
    claim(-76.0, y - 13.0, 91.5, 79.0, y + 26.0, 133.0, ('rigred', 'rigwhite', 'metal', 'neonred', 'glass', 'tire', 'rigsteel'))
    # the hull: the main run (x -72..42) and the bow out to x 75.5, bottom -48, the deck -37.2 (the bow's top flush at -36)
    plan = [(42.0, 93.0), (51.0, 93.9), (60.0, 97.0), (67.5, 102.0), (73.0, 107.5), (75.5, 111.75), (73.0, 116.0), (67.5, 121.5), (60.0, 126.5), (51.0, 129.6), (42.0, 130.5)]
    bow = FK.prism_solid([(x, z) for (x, z) in plan], y - 12.0, y + 0.0)
    rake = FK.prism_solid([(60.0, 80.0), (80.0, 80.0), (80.0, 140.0), (60.0, 140.0)], y - 13.0, y - 5.0, M=Tr(76.0, y - 12.0, 0) @ Rz(0.5) @ Tr(-76.0, -(y - 12.0), 0))
    hull = [fb(-72.0, y - 12.0, 93.0, 43.0, y - 1.2, 130.5), bow]
    fcarve(m, RED, hull, [rake], bevel=0.35, segs=3, cut_bevel=0.05)
    fall(m, PALE, [fb(-71.5, y - 7.8, 92.94, 42.0, y - 6.6, 93.3), fb(-71.5, y - 7.8, 130.2, 42.0, y - 6.6, 130.56),
                   fb(-72.06, y - 7.8, 93.3, -71.7, y - 6.6, 130.2)])                                        # the band, painted just proud
    # the bulwarks: the web's crash barriers (z 93..93.9 either side of the landing gap, z 129.6..130.5, the stern), a cap rail
    bw = [fb(-72.0, y - 0.2, 93.0, -36.0, y + 6.6, 93.9), fb(24.0, y - 0.2, 93.0, 42.6, y + 6.6, 93.9), fb(-72.0, y - 0.2, 129.6, 42.6, y + 6.6, 130.5),
          fb(-72.0, y - 0.2, 93.4, -71.1, y + 6.6, 130.1)]
    caps = [fcx(-72.4, -35.6, y + 6.6, 93.45, 0.62, segs=12), fcx(23.6, 43.0, y + 6.6, 93.45, 0.62, segs=12), fcx(-72.4, 43.0, y + 6.6, 130.05, 0.62, segs=12),
            fcz(93.0, 130.5, -71.55, y + 6.6, 0.62, segs=12)]
    ribs = []
    for x in range(-69, 42, 9):
        for (zi, s) in ((93.9, 1), (129.6, -1)):
            if zi < 100 and -36.0 < x < 24.0: continue
            ribs.append(fb(x - 0.3, y - 0.1, min(zi, zi + s * 0.9), x + 0.3, y + 6.2, max(zi, zi + s * 0.9)))
    fz(m, RED, bw + caps + ribs, bevel=0.15, segs=2, angle=40)
    # the bridge block (x 42..60, up 7.2 m) and the wheelhouse on it
    bx0, bx1, bz0, bz1, btop = 42.0, 60.0, 95.4, 128.1, y + 21.6
    win = []
    for (yy0, yy1) in ((y + 3.4, y + 5.6), (y + 10.6, y + 12.8), (y + 17.8, y + 20.0)):
        win.append(fb(bx1 - 0.4, yy0, bz0 + 3.0, bx1 + 1.0, yy1, bz1 - 3.0))                              # a band across the front
        for (zf, s) in ((bz0, -1), (bz1, 1)):
            for k in range(3):
                xa = bx0 + 2.5 + k * 5.0
                win.append(fb(xa, yy0, zf - s * 0.4, xa + 3.2, yy1, zf + s * 1.0))
    deck_lines = [fb(bx0 - 1, yy - 0.15, bz0 - 1, bx1 + 1, yy + 0.15, bz0 + 0.25) for yy in (y + 7.2, y + 14.4)] + \
                 [fb(bx0 - 1, yy - 0.15, bz1 - 0.25, bx1 + 1, yy + 0.15, bz1 + 1) for yy in (y + 7.2, y + 14.4)]
    wh = [fb(43.5, btop - 0.3, 97.8, 58.5, btop + 6.6, 125.7)]
    wwin = [fb(58.1, btop + 2.2, 99.0, 59.5, btop + 5.4, 124.5), fb(42.5, btop + 2.2, 99.6, 43.9, btop + 5.4, 123.9)] + \
           [fb(44.6, btop + 2.2, zf - s * 0.4, 57.4, btop + 5.4, zf + s * 1.2) for (zf, s) in ((97.8, -1), (125.7, 1))]
    fcarve(m, WHITE, [fb(bx0, y - 0.3, bz0, bx1, btop, bz1)] + wh + [fb(57.6, btop + 6.5, 96.8, 60.6, btop + 7.0, 126.7)], win + wwin + deck_lines, bevel=0.3, segs=3, cut_bevel=0.05)
    gl = [fb(bx1 - 0.36, yy0 + 0.05, bz0 + 3.05, bx1 - 0.3, yy1 - 0.05, bz1 - 3.05) for (yy0, yy1) in ((y + 3.4, y + 5.6), (y + 10.6, y + 12.8), (y + 17.8, y + 20.0))]
    for (yy0, yy1) in ((y + 3.4, y + 5.6), (y + 10.6, y + 12.8), (y + 17.8, y + 20.0)):
        for (zf, s) in ((bz0, -1), (bz1, 1)):
            for k in range(3):
                xa = bx0 + 2.5 + k * 5.0
                gl.append(fb(xa + 0.05, yy0 + 0.05, zf - s * 0.36, xa + 3.15, yy1 - 0.05, zf - s * 0.3))
    gl += [fb(58.14, btop + 2.25, 99.05, 58.2, btop + 5.35, 124.45), fb(43.8, btop + 2.25, 99.65, 43.86, btop + 5.35, 123.85)]
    gl += [fb(44.65, btop + 2.25, zf - s * 0.36, 57.35, btop + 5.35, zf - s * 0.3) for (zf, s) in ((97.8, -1), (125.7, 1))]
    fall(m, '34404b', gl, kind='glass')
    mx, mz = 51.0, 111.75
    fz(m, STEEL2, [fcy(mx, btop + 6.4, mz, 0.5, 12.8, segs=12), fb(mx - 0.25, btop + 15.6, mz - 3.6, mx + 0.25, btop + 16.2, mz + 3.6),
                   fb(mx - 0.6, btop + 9.5, mz - 2.4, mx + 0.6, btop + 10.1, mz + 2.4)], bevel=0.08, segs=1)
    fz(m, DARK, [fb(mx - 3.0, btop + 19.3, mz - 0.4, mx + 3.0, btop + 19.8, mz + 0.4), fcy(mx, btop + 19.0, mz, 0.4, 0.4, segs=10)], bevel=0.06, segs=1)   # the radar bar
    fall(m, 'ff5a4a', [lathe_y([(0.0, 0.0), (0.35, 0.0), (0.35, 0.5), (0.0, 0.7)], mx, btop + 19.8, mz, segs=10)], kind='neon')
    # fenders: tyres hung on the landing side (z 93), two runs
    ty = []
    for (xa, xb) in ((-30.0, -6.0), (6.0, 30.0)):
        for k in range(4):
            x = xa + 3.0 + k * (xb - xa - 6.0) / 3
            ty.append(_ring_x(0.55, 1.35, 0.8, Tr(x, y - 2.4, 92.6) @ Ry(math.pi / 2)))
    fall(m, DARK, ty)
    fall(m, '7a6f5e', [rod((-72.0, y + 1.9, 92.4), (-60.0, y - 0.6, 85.0), 0.22), rod((54.0, y + 1.9, 94.2), (63.0, y - 0.6, 86.0), 0.22)])   # the mooring ropes

# ================================================================ the cranes (critic 5)
def cranes():
    """the two pedestal cranes (shared/map.js pedCrane(): a square yellow pedestal, a white box cab, a concrete slab, a
    hook box): a round yellow pedestal with its foot and head flanges and a ladder up it, a dark slew ring, ONE white cab
    and machinery house (windows set in, a visor), the counterweight on its back, an A-frame with pendants out to the
    boom's head, a sheave at the head, the falls down to a round hook block and its hook. (The walkable boom stays the
    lattice platform_models draws on the web's box.)"""
    m = 'pf_cranes'
    for (cx, cz, alongX, ln) in ((-28.0, -20.0, True, 34.0), (13.0, 21.0, False, 22.0)):
        X, Z, Lb = cx * S, cz * S, ln * S
        Mw = Tr(X, 0.0, Z) @ (I4 if alongX else Ry(-math.pi / 2))
        def W(o): return _place(o, Mw)
        def wpt(u, y, v): return tuple(Mw @ Vector((u, y, v)))
        # claims: the pedestal's box, the cab, counterweight and glass, the hook at the boom's head, the ladder's rungs
        claim(*_wbox(Mw, -4.5, -0.1, -4.5, 4.5, 27.1, 4.5), mats=('rigyellow', 'rigsteel'))
        claim(*_wbox(Mw, -7.5, 27.5, -6.5, 2.0, 36.0, 6.5), mats=('rigwhite', 'concrete', 'glass'))
        claim(*_wbox(Mw, Lb - 2.0, 15.0, -2.0, Lb + 2.0, 31.5, 2.0), mats=('tire', 'rigred'))
        fz(m, YEL, [W(lathe_y([(0.0, 0.0), (5.2, 0.0), (5.2, 0.6), (4.4, 1.2), (4.0, 1.8), (4.0, 24.6), (4.6, 25.2), (4.6, 26.0), (0.0, 26.0)], 0.0, 0.0, 0.0, segs=32))], bevel=0.08, segs=2, angle=35)
        lad = [W(fb(-1.0 + s * 0.0, 1.8, 3.95, -0.8, 25.0, 4.7)) for s in (0,)] + [W(fb(0.8, 1.8, 3.95, 1.0, 25.0, 4.7))]
        lad += [W(fb(-0.9, yy, 4.15, 0.9, yy + 0.22, 4.4)) for yy in [2.6 + k * 2.4 for k in range(10)]]
        fz(m, STEEL2, lad, bevel=0.04, segs=1)
        fz(m, DARK, [W(lathe_y([(0.0, 0.0), (4.9, 0.0), (4.9, 1.0), (0.0, 1.0)], 0.0, 26.0, 0.0, segs=32))], bevel=0.06, segs=1)
        # the cab and machinery house: the web's cab box (u -4.8..1.2, y 27.9..34.8, v +-3.3)
        cab = [W(fb(-4.8, 27.9, -3.3, 1.2, 34.8, 3.3)), W(fb(0.6, 34.6, -3.6, 2.2, 35.1, 3.6))]          # its body, the visor
        cw = [W(fb(1.0, 31.2, -2.7, 2.5, 33.9, 2.7)), W(fb(-1.6, 31.2, 3.0, 0.6, 33.9, 4.5)), W(fb(-1.6, 31.2, -4.5, 0.6, 33.9, -3.0))]
        fcarve(m, WHITE, cab, cw, bevel=0.3, segs=3, cut_bevel=0.05)
        fall(m, '34404b', [W(fb(1.04, 31.25, -2.65, 1.1, 33.85, 2.65)), W(fb(-1.55, 31.25, 3.04, 0.55, 33.85, 3.1)), W(fb(-1.55, 31.25, -3.1, 0.55, 33.85, -3.04))], kind='glass')
        fz(m, STEEL2, [W(fb(-6.8, 27.9, -5.4, -4.6, 31.8, 5.4))], bevel=0.25, segs=2)                           # the counterweight
        # the A-frame and its pendants to the boom's head (the boom's top at y 34.8)
        apex = (-2.6, 46.0)
        af = []
        for v in (-2.6, 2.6):
            af.append(rod(wpt(-0.6, 34.6, v), wpt(apex[0], apex[1], v * 0.25), 0.42))
            af.append(rod(wpt(-5.4, 31.7, v), wpt(apex[0], apex[1], v * 0.25), 0.42))
        af.append(rod(wpt(apex[0], apex[1], -0.9), wpt(apex[0], apex[1], 0.9), 0.55))
        fz(m, YEL2, af, bevel=0.04, segs=1)
        fall(m, DARK, [rod(wpt(apex[0], apex[1], v * 0.25), wpt(Lb - 0.6, 34.8, v * 0.3), 0.14) for v in (-2.6, 2.6)])
        # the head: a sheave, the falls, the hook block and its hook
        fz(m, DARK, [W(FK.cyl(1.25, -0.35, 0.35, segs=20, x=Lb - 0.3, y=33.6))], bevel=0.05, segs=1)
        fall(m, DARK, [rod(wpt(Lb - 0.3 + dx, 33.0, 0.0), wpt(Lb - 0.3 + dx, 22.6, 0.0), 0.12) for dx in (-0.45, 0.45)])
        fz(m, DARK, [W(lathe_y([(0.0, 0.0), (1.0, 0.0), (1.25, 0.5), (1.25, 2.2), (0.9, 2.8), (0.0, 2.9)], Lb - 0.3, 19.8, 0.0, segs=20))], bevel=0.05, segs=1)
        hk = [rod(wpt(Lb - 0.3, 19.9, 0.0), wpt(Lb - 0.3, 18.4, 0.0), 0.28), rod(wpt(Lb - 0.3, 18.4, 0.0), wpt(Lb + 0.5, 17.2, 0.0), 0.28),
              rod(wpt(Lb + 0.5, 17.2, 0.0), wpt(Lb + 0.1, 16.5, 0.0), 0.28), rod(wpt(Lb + 0.1, 16.5, 0.0), wpt(Lb - 0.7, 17.0, 0.0), 0.28),
              rod(wpt(Lb - 0.7, 17.0, 0.0), wpt(Lb - 0.75, 17.8, 0.0), 0.26)]
        fz(m, RED, hk, bevel=0.03, segs=1)

def _wbox(M, u0, y0, v0, u1, y1, v1):
    """the world box round a local box placed by M (for claims)"""
    pts = [M @ Vector((u, y, v)) for u in (u0, u1) for y in (y0, y1) for v in (v0, v1)]
    return (min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts), max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))

# ================================================================ the separators (critic 5: "pressure tanks")
def separators():
    """the two separators on the process deck (the web's octagon of steel boxes, yellow saddles, red nozzles): ONE steel
    vessel each with dished heads and its girth seams, ONE yellow saddle pair cradling it, three red nozzles with
    flanges and yellow handwheels on top, the manway on its west head with a davit arm, a level gauge in its frame"""
    m = 'pf_process'
    r = 1.7 * S
    for c in (-10.0 * S, 10.0 * S):
        x0, x1, L = 0.0, 14.0 * S, 14.0 * S
        yc = 0.6 * S + r
        claim(x0 - 3.0, -0.1, c - 7.0, x1 + 3.0, yc + r + 6.0, c + 7.0, ('rigyellow', 'rigred'))
        fz(m, STEEL, [lathe_x([(0.0, 0.0), (2.6, 0.15), (4.2, 0.75), (4.95, 1.7), (r, 2.6), (r, L - 2.6), (4.95, L - 1.7), (4.2, L - 0.75), (2.6, L - 0.15), (0.0, L)], x0, yc, c, segs=36)], bevel=0.0)
        fall(m, STEEL2, [_ring_x(r - 0.1, r + 0.1, 0.35, Tr(xx, yc, c)) for xx in (2.6, L / 3, 2 * L / 3, L - 2.95)])
        sad = []
        for xs in (x0 + 5.4, x1 - 5.4):
            sad.append(FK.bm_solid(FK.fuse('plastic', YEL, [fb(xs - 1.35, 0.0, c - 4.4, xs + 1.35, yc - 1.2, c + 4.4)], cuts=[fcx(xs - 2, xs + 2, yc, c, r + 0.05, segs=36)], bevel=0.0, emit=False)))
            sad.append(fb(xs - 1.8, 0.0, c - 4.8, xs + 1.8, 0.5, c + 4.8))
        fz(m, YEL, sad, bevel=0.12, segs=2)
        nz, hw = [], []
        for xx in (x0 + 10.5, (x0 + x1) / 2, x1 - 10.5):
            nz += [fcy(xx, yc + r - 0.6, c, 0.75, 2.0, segs=16), fcy(xx, yc + r + 1.3, c, 1.2, 0.35, segs=20)]
            hw += [_ring_y(xx, yc + r + 2.4, c, 0.85, 1.15, 0.22), fb(xx - 1.0, yc + r + 2.42, c - 0.11, xx + 1.0, yc + r + 2.6, c + 0.11),
                   fb(xx - 0.11, yc + r + 2.42, c - 1.0, xx + 0.11, yc + r + 2.6, c + 1.0), fcy(xx, yc + r + 1.6, c, 0.22, 1.0, segs=10)]
        fz(m, RED, nz, bevel=0.06, segs=1)
        fz(m, YEL, hw, bevel=0.03, segs=1)
        # the manway on the west head, its davit
        fz(m, YEL2, [fcx(x0 - 0.9, x0 + 0.8, yc - 0.6, c, 1.75, segs=24), fcx(x0 - 1.15, x0 - 0.75, yc - 0.6, c, 1.95, segs=24),
                     rod((x0 - 0.6, yc + 1.3, c + 1.4), (x0 - 0.6, yc + 2.8, c + 1.4), 0.2), rod((x0 - 0.6, yc + 2.8, c + 1.4), (x0 - 1.2, yc + 2.8, c), 0.2)], bevel=0.05, segs=1)
        # the level gauge on its south face
        gz = c - r - 0.2
        fz(m, DARK, [fb((x0 + x1) / 2 - 4.4, yc - 3.4, gz - 0.35, (x0 + x1) / 2 + 4.4, yc - 1.8, gz + 0.5)], bevel=0.08, segs=1)
        fall(m, GLASS, [fb((x0 + x1) / 2 - 3.9, yc - 3.0, gz - 0.42, (x0 + x1) / 2 + 3.9, yc - 2.2, gz - 0.3)], kind='glass')

# ================================================================ the pipe rack (critic 5)
def pipe_rack():
    """the pipe rack along the process deck (the web's long square 'pipe' and yellow bars on frames): round pipes in two
    bundles either side of the walkway, flanged between bents, sitting in shoes on each bent's beam; each bent ONE steel
    frame (two posts, the beam, knee braces)"""
    m = 'pf_process'
    x0, x1, yb = -2.0 * S, 18.0 * S, 3.6 * S
    claim(x0 - 2.0, -0.1, -9.6, x1 + 2.0, 12.0, 9.6, ('pipe', 'rigyellow', 'rigsteel'))
    for xf in [(-2.0 + 0.3 + 5 * k) * S for k in range(4)]:
        fr = [fb(xf - 0.55, 0.0, zs - 0.55, xf + 0.55, yb - 1.8, zs + 0.55) for zs in (-8.6, 8.6)]
        fr.append(fb(xf - 0.55, yb - 1.95, -9.15, xf + 0.55, yb - 0.9, 9.15))
        for s in (-1, 1):
            fr.append(bar((xf, yb - 4.6, s * 8.6), (xf, yb - 1.6, s * 6.0), 0.42))
        fr += [fb(xf - 0.8, 0.0, zs - 0.8, xf + 0.8, 0.35, zs + 0.8) for zs in (-8.6, 8.6)]           # base plates
        fz(m, STEEL2, fr, bevel=0.08, segs=2)
    gap = (4.0 * S, 5.6 * S)
    runs = []
    for s in (-1, 1):
        for (zc, r, col) in ((1.45 * S, 0.75, PIPE), (2.05 * S, 0.72, YEL), (2.675 * S, 0.8, PIPE)):
            spans = [(x0, gap[0]), (gap[1], x1)] if s > 0 else [(x0, x1)]
            for (a, b_) in spans:
                runs.append((col, a, b_, s * zc, r))
    yp = yb - 0.15 + 0.0
    by_col = {}
    for (col, a, b_, zc, r) in runs:
        by_col.setdefault(col, []).append(fcx(a, b_, yp, zc, r, segs=16))
        by_col.setdefault('fl', [])
        for xf in [(-2.0 + 2.8 + 5 * k) * S for k in range(4)]:
            if a + 1.0 < xf < b_ - 1.0:
                by_col['fl'].append(_ring_x(r - 0.05, r + 0.22, 0.5, Tr(xf - 0.25, yp, zc)))
    for col, solids in by_col.items():
        if col == 'fl': fall(m, DARK, solids)
        else: fall(m, col, solids)
    fall(m, DARK, [fb(xf - 0.6, yb - 0.92, s * zc - 0.55, xf + 0.6, yp - 0.55, s * zc + 0.55) for xf in [(-2.0 + 0.3 + 5 * k) * S for k in range(4)]
                   for s in (-1, 1) for zc in (1.45 * S, 2.05 * S, 2.675 * S)])                       # the shoes

# ================================================================ containers (critic 6-7)
def container(m, x0, y0, z0, x1, y1, z1, col):
    """a shipping container (the web's coloured box with ribs stuck on): ONE body with its corrugations pressed IN down
    the long sides, the door end with two doors, four locking bars and handles, dark corner castings at the eight
    corners"""
    alongX = (x1 - x0) >= (z1 - z0)
    Mw = Tr((x0 + x1) / 2, y0, (z0 + z1) / 2) @ (I4 if alongX else Ry(math.pi / 2))
    L, Wd, H = (x1 - x0, z1 - z0, y1 - y0) if alongX else (z1 - z0, x1 - x0, y1 - y0)
    def W(o): return _place(o, Mw)
    n = max(4, int((L - 2.0) / 1.6))
    cuts = []
    for k in range(n):
        t = -L / 2 + 1.2 + (k + 0.5) * (L - 2.4) / n
        for s in (-1, 1):
            cuts.append(W(fb(t - 0.32, 0.65, s * Wd / 2 - 0.16 if s > 0 else -Wd / 2 - 1.0, t + 0.32, H - 0.65, s * Wd / 2 + 1.0 if s > 0 else -Wd / 2 + 0.16)))
    cuts.append(W(fb(L / 2 - 0.12, 0.6, -Wd / 2 + 0.6, L / 2 + 1.0, H - 0.6, -0.06)))                      # the doors' recess, left
    cuts.append(W(fb(L / 2 - 0.12, 0.6, 0.06, L / 2 + 1.0, H - 0.6, Wd / 2 - 0.6)))                        # ... right
    fcarve(m, col, [W(fb(-L / 2 + 0.1, 0.0, -Wd / 2 + 0.1, L / 2 - 0.1, H - 0.1, Wd / 2 - 0.1))], cuts, bevel=0.2, segs=2, cut_bevel=0.04)
    dark = K.rbxglb.rgb_hex([c * 0.7 for c in K.rbxglb.hex_rgb(col)])
    bars = []
    for v in (-Wd / 2 + 1.4, -1.0, 1.0, Wd / 2 - 1.4):
        bars.append(W(fcy(L / 2 - 0.02, 0.45, v, 0.14, H - 0.9, segs=8)))
        bars.append(W(fb(L / 2 - 0.1, H * 0.45, v - 0.12, L / 2 + 0.25, H * 0.45 + 0.28, v + 0.6)))
    fz(m, dark, bars, bevel=0.03, segs=1)
    cc = []
    for u in (-L / 2, L / 2 - 0.8):
        for v in (-Wd / 2, Wd / 2 - 0.8):
            for yy in (0.0, H - 0.8):
                cc.append(W(fb(u - 0.03, yy - 0.03, v - 0.03, u + 0.83, yy + 0.83, v + 0.83)))
    fall(m, '41464d', cc)

# ================================================================ the drill floor's machinery, the compressors (critic 6-7: "blue module")
def doghouse():
    """the driller's doghouse on the drill floor (the web's blue box, a glass strip, a slab): ONE blue cabin with its
    window band and door set in, a roof with a drip edge, an A/C unit on its back, steps at the door"""
    m = 'pf_drill'
    y = 7.2 * S
    x0, x1, z0, z1, h = -18.5 * S, -14.3 * S, 5.6 * S, 9.7 * S, 2.8 * S
    claim(x0 - 0.5, y - 0.1, z0 - 0.5, x1 + 0.5, y + h + 1.5, z1 + 0.5, ('rigblue', 'glass', 'rigsteel'))
    cuts = [fb(x0 - 1, y + 3.6, z0 + 1.6, x0 + 0.3, y + 6.6, z1 - 1.6),                                  # the window band toward the derrick
            fb(x0 + 1.4, y + 3.6, z0 - 1, x1 - 4.6, y + 6.6, z0 + 0.3),                                   # a window over the floor
            fb(x1 - 3.6, y + 0.25, z0 - 1, x1 - 1.0, y + 6.6, z0 + 0.3)]                                 # the door (onto the floor)
    fcarve(m, BLUE, [fb(x0, y, z0, x1, y + h, z1)], cuts, bevel=0.25, segs=3, cut_bevel=0.04)
    fall(m, '34404b', [fb(x0 + 0.24, y + 3.65, z0 + 1.65, x0 + 0.3, y + 6.55, z1 - 1.65), fb(x0 + 1.45, y + 3.65, z0 + 0.24, x1 - 4.65, y + 6.55, z0 + 0.3)], kind='glass')
    fz(m, BLUE2, [fb(x1 - 3.5, y + 0.3, z0 + 0.2, x1 - 1.1, y + 6.5, z0 + 0.32), fb(x1 - 1.6, y + 3.0, z0 - 0.15, x1 - 1.3, y + 3.5, z0 + 0.3)], bevel=0.04, segs=1)
    fz(m, STEEL2, [fb(x0 - 0.35, y + h - 0.05, z0 - 0.35, x1 + 0.35, y + h + 0.55, z1 + 0.35)], bevel=0.12, segs=2)
    fz(m, STEEL, [fb(x0 + 2.0, y + 1.2, z1 - 0.05, x0 + 6.0, y + 4.4, z1 + 1.5)], bevel=0.2, segs=2)          # the A/C unit on its back
    fall(m, DARK, [FK.cyl(1.2, z1 + 1.45, z1 + 1.56, segs=24, x=x0 + 4.0, y=y + 2.8)])
    fz(m, STEEL2, [fb(x1 - 3.8, y, z0 - 1.4, x1 - 0.8, y + 0.4, z0)], bevel=0.08, segs=1)                   # the step

def drawworks():
    """the drawworks behind the rotary (the web's red box with a dark slab): ONE red housing with its drum bay open on
    top, the dark wire drum in it with its flanges, the brake bands"""
    m = 'pf_drill'
    y = 7.2 * S
    x0, x1, z0, z1 = -31.4 * S, -28.8 * S, -2.0 * S, 2.0 * S
    claim(x0 - 0.5, y - 0.1, z0 - 0.5, x1 + 0.5, y + 7.5, z1 + 0.5, ('rigred', 'tire'))
    xc = (x0 + x1) / 2
    fcarve(m, RED, [fb(x0, y, z0, x1, y + 4.8, z1)], [fb(x0 + 0.6, y + 2.4, z0 + 0.9, x1 - 0.6, y + 6.0, z1 - 0.9)], bevel=0.25, segs=3, cut_bevel=0.05)
    fz(m, DARK, [FK.cyl(2.0, z0 + 1.0, z1 - 1.0, segs=28, x=xc, y=y + 4.6), FK.cyl(2.7, z0 + 0.95, z0 + 1.4, segs=28, x=xc, y=y + 4.6),
                 FK.cyl(2.7, z1 - 1.4, z1 - 0.95, segs=28, x=xc, y=y + 4.6)], bevel=0.05, segs=1)
    fall(m, STEEL2, [FK.cyl(2.85, zz - 0.25, zz + 0.25, segs=28, x=xc, y=y + 4.6) for zz in (z0 + 1.7, z1 - 1.7)])

def mud_tanks():
    """the mud tanks under the drill floor (the web's long blue box): ONE blue tank with its rim and a walkway round its
    top, three agitator motors standing on it"""
    m = 'pf_drill'
    x0, x1, z0, z1, h = (-34 + 0.2) * S, -31.4 * S, -8.0 * S, 8.0 * S, 3.2 * S
    claim(x0 - 0.5, -0.1, z0 - 0.5, x1 + 0.5, h + 5.0, z1 + 0.5, ('rigblue',))
    ribs = [fb(x0 - 0.2, 0.6, zz - 0.35, x1 + 0.2, h - 0.6, zz + 0.35) for zz in [z0 + 4.0 + k * 8.0 for k in range(6)]]
    fz(m, BLUE, [fb(x0, 0.0, z0, x1, h, z1), fb(x0 - 0.3, h - 0.5, z0 - 0.3, x1 + 0.3, h, z1 + 0.3)] + ribs, bevel=0.2, segs=2)
    ag = []
    for zz in (z0 + 8.0, (z0 + z1) / 2, z1 - 8.0):
        xc = (x0 + x1) / 2
        ag += [fb(xc - 1.6, h, zz - 1.6, xc + 1.6, h + 0.5, zz + 1.6), fcy(xc, h + 0.5, zz, 1.2, 2.6, segs=18), fcy(xc, h + 3.1, zz, 1.35, 0.4, segs=18)]
    fz(m, BLUE2, ag, bevel=0.08, segs=1)

def compressors():
    """the two compressors in the compressor house (the web's yellow boxes, a slab and a pipe): each ONE yellow skid unit
    (the frame, the compressor drum on it, the motor at its end) with its discharge pipe up through a flange"""
    m = 'pf_process'
    for x0 in (0.0, 8.5):
        a0, a1, c0, c1 = x0 * S, (x0 + 4.0) * S, -22.0 * S, -17.6 * S
        claim(a0 - 0.5, -0.1, c0 - 0.5, a1 + 0.5, 4.8 * S, c1 + 0.5, ('rigyellow', 'rigsteel', 'pipe'))
        zc = (c0 + c1) / 2
        fz(m, STEEL2, [fb(a0, 0.0, c0, a1, 0.9, c1)], bevel=0.12, segs=2)
        fz(m, YEL, [lathe_x([(0.0, 0.0), (3.6, 0.0), (4.2, 0.8), (4.2, 6.6), (3.6, 7.4), (0.0, 7.4)], a0 + 0.6, 5.0, zc, segs=28),
                    fb(a0 + 1.2, 0.8, zc - 3.0, a0 + 7.4, 2.4, zc + 3.0)], bevel=0.12, segs=2)
        fz(m, BLUE, [lathe_x([(0.0, 0.0), (2.6, 0.0), (2.9, 0.5), (2.9, 3.6), (2.4, 4.0), (0.0, 4.0)], a0 + 7.8, 4.0, zc, segs=24),
                     fb(a0 + 8.2, 0.8, zc - 2.2, a0 + 11.4, 2.0, zc + 2.2)], bevel=0.1, segs=2)
        fall(m, PIPE2, [fcy(a0 + 4.3, 8.6, zc, 0.9, 5.4, segs=16)])
        fall(m, DARK, [fcy(a0 + 4.3, 9.0, zc, 1.35, 0.4, segs=18)])

def substructure():
    """the drill floor's red substructure (the web's square red legs and thin red girders): I-section columns on base
    plates with cap plates under the floor, I-beam girders between them, X-braces in the long bays"""
    m = 'pf_drill'
    claim(-103.5, -0.1, -31.5, -40.5, 21.0, 31.5, ('rigred',))
    def col_i(cx, cz, y0, y1, f=1.5, t=0.4, w=0.3):
        pts = [(-f, -f), (f, -f), (f, -f + t), (w, -f + t), (w, f - t), (f, f - t), (f, f), (-f, f), (-f, f - t), (-w, f - t), (-w, -f + t), (-f, -f + t)]
        return FK.prism_solid([(cx + a, cz + b) for (a, b) in pts], y0, y1)
    def beam_x(x0, x1, yc, zc, h=1.2, f=0.6, t=0.25, w=0.18):
        pts = [(-h / 2, -f), (-h / 2 + t, -f), (-h / 2 + t, -w), (h / 2 - t, -w), (h / 2 - t, -f), (h / 2, -f), (h / 2, f), (h / 2 - t, f), (h / 2 - t, w), (-h / 2 + t, w), (-h / 2 + t, f), (-h / 2, f)]
        return FK.prism_x([(yc + a, zc + b) for (a, b) in pts], x0, x1)
    def beam_z(z0, z1, yc, xc, h=1.2):
        L = z1 - z0
        return _place(beam_x(-L / 2, L / 2, 0.0, 0.0, h), Tr(xc, yc, (z0 + z1) / 2) @ Ry(math.pi / 2))
    parts, plates = [], []
    xs, zs = (-100.5, -72.0, -43.5), (-28.5, 28.5)
    for x in xs:
        for z in zs:
            parts.append(col_i(x, z, 0.4, 20.0))
            plates += [fb(x - 2.0, 0.0, z - 2.0, x + 2.0, 0.45, z + 2.0), fb(x - 1.8, 19.95, z - 1.8, x + 1.8, 20.4, z + 1.8)]
    for z in zs:
        parts.append(beam_x(xs[0] + 1.2, xs[-1] - 1.2, 10.5, z))
        parts.append(beam_x(xs[0] + 1.2, xs[-1] - 1.2, 19.3, z))
    for x in (xs[0], xs[-1]):
        parts.append(beam_z(zs[0] + 1.2, zs[1] - 1.2, 10.5, x))
    fall(m, RED, parts)
    fall(m, RED2, plates)
    br = []
    for z in zs:
        for (xa, xb) in ((xs[0], xs[1]), (xs[1], xs[2])):
            for (ya, yb) in ((1.2, 9.6), (11.4, 18.6)):
                br += [rod((xa + 1.2, ya, z), (xb - 1.2, yb, z), 0.32), rod((xa + 1.2, yb, z), (xb - 1.2, ya, z), 0.32)]
    fall(m, RED2, br)
