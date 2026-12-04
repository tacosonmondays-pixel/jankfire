# CRATE for Roblox (17 Nov 2026), ported from the web map "crate": a toy chest floating on a tower of giant toy blocks
# in a giant child's playroom. The owner: "We do need more maps, we technically have really pretty rooftop maps v2 and
# v3!! We can bring over some of the other ones!!" (passed on by the main session: port three, the small one first).
#
# The layout is the web's, box for box (tools/roblox/arenas/crate.json, x3): a 90 x 90 stud lid to fight on, a corner
# crate and a small toy block at each corner, a long crate north and south, the shape sorter in the middle (its lid
# overhangs), two pads that throw you onto the lid, four perches 45 studs up and a gold plate 64 up. The look is new:
# chunky bevelled flat-colour toys in quiet tones (natural wood, cream, one muted colour each), structure over colour,
# nothing painted on a floor you fight on. The playroom round it is look only, made big and simple.
#
# run: blender -b --factory-startup -P tools/roblox/crate_models.py -- <out_dir> [preview_dir]
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arenakit as K
from arenakit import B, Bc, cyl, cylx, cylz, ring, sphere, poly, plate, light, Tr, Ry, Rx, Rz, sb
from arenakit import star_pts, circle_pts, tri_pts, square_pts

OUT_DIR = K.ARGS[0] if K.ARGS else os.path.join(K.HERE, 'out_crate')
PREVIEW = K.ARGS[1] if len(K.ARGS) > 1 else None
os.makedirs(OUT_DIR, exist_ok=True)
LAYOUT = os.path.normpath(os.path.join(K.HERE, '..', '..', 'roblox', 'studio-tools', 'CrateLayout.luau'))
D = K.load('crate')
S = K.S

INFO = dict(name='Crate', title='CRATE', look='crate', mapId='crate', kit='crate',
            origin=(0, 0, 30000),      # its own site: far from v1 (z 0), the hub (z -10000), v2 (z 18000) and v3 (z -30000)
            killY=D['killY'] * S, centreX=0, maxTeam=3)

# ---------------------------------------------------------------- palette (quiet: natural wood, cream, one muted colour each)
WOOD, WOOD2, GROOVE = 'b39674', '8a6f55', '5f4c3d'      # the chest's lid / its frame and rim / the joints
PANEL = 'a3855f'                                         # the chest's side panels
CRATE, CRATE2 = 'a88b68', '7d654c'                       # crates / their battens
CREAM, CREAM2 = 'd6cdbd', 'c3b9a8'                       # toy bodies
BLUE, CLAY, SAGE, MUSTARD = '7f8f9c', 'a3877a', '8f9b88', 'b3a27c'   # the muted toy colours (one per toy; one step greyer after the first look in Studio)
LID = '5d8f8e'                                           # the sorter's lid: the one accent
SLATE, TRIM, DARK = '4f555e', 'c9c3b8', '3d4249'
GOLD, GOLD2 = 'c9a24e', 'a8843c'
LAMP, WARM = 'f4efe6', 'f2dcc0'
CYAN, CHEV = '37d6ff', '1f8fb0'
# the room (look only)
WALL, WALL2, SKIRT = 'd3c9bb', 'c4b9a9', 'b0a38c'        # (critic r3: the trim painted, so it reads on every wall, not floor-brown)
FLOOR, FLOOR2, FJOINT = '957a5f', '8b7158', '6b5644'
CEIL, RUG, RUG2 = 'e2dbd0', '8796a3', 'c9bfae'
FRAME, CURTAIN = 'e6e0d5', '9fab9a'
DUVET, SHEET, PILLOW = 'a6b2be', 'ddd6ca', 'ebe5da'

# the web material -> (Roblox material for impacts, its colour)
HIT = {
    'rubber': ('Wood', WOOD), 'dirt': ('Wood', WOOD2), 'crate': ('Wood', CRATE), 'toyred': ('SmoothPlastic', CLAY),
    'toyblue': ('SmoothPlastic', BLUE), 'toyface': ('Wood', CREAM), 'toyteal': ('Wood', LID),
    'toypink': ('SmoothPlastic', CREAM), 'gold': ('Metal', GOLD),
}

# ---------------------------------------------------------------- one-piece bodies (3 Dec 2026, the prop audit batch 4)
import bmesh, bpy
from mathutils import Matrix, Vector
import fusekit as FK                                     # (F is the room's floor height here)
I4 = Matrix.Identity(4)
def fz(m, col, solids, cuts=(), bevel=0.15, segs=3, mode='after', angle=30, kind='plastic'):
    K.put(m, kind, col, FK.fuse(kind, col, solids, cuts=cuts, bevel=bevel, segs=segs, angle=angle, mode=mode, emit=False))
def fcarve(m, col, solids, cuts, bevel=0.2, segs=3, cut_bevel=0.04, cuts1=(), kind='plastic'):
    bm = FK.fuse(kind, col, solids, cuts=list(cuts1), bevel=bevel, segs=segs, emit=False)
    K.put(m, kind, col, FK.fuse(kind, col, [FK.bm_solid(bm)], cuts=list(cuts), bevel=cut_bevel, segs=2, angle=60, clamp=True, emit=False))
def fall(m, col, solids, kind='plastic'):
    for o in solids:
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        d = o.data; bpy.data.objects.remove(o, do_unlink=True)
        if d.users == 0: bpy.data.meshes.remove(d)
        K.put(m, kind, col, bm)
def fb(x0, y0, z0, x1, y1, z1, bev=0.0, M=None):
    return FK.box(min(x0, x1), min(y0, y1), min(z0, z1), max(x0, x1), max(y0, y1), max(z0, z1), M=M if M is not None else I4, bevel=bev, segs=2)
def fplate(pts, w0, w1, M, bev=0.0):
    """an outline [(u, v), ...] from w0 to w1 (u -> x, v -> y, w -> z), placed by M: shapes on a face"""
    bm = bmesh.new()
    a = [bm.verts.new((u, v, w0)) for u, v in pts]
    b = [bm.verts.new((u, v, w1)) for u, v in pts]
    bm.faces.new(a); bm.faces.new(b)
    n = len(a)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method='BEAUTY', ngon_method='EAR_CLIP')
    return FK.bm_solid(bm, M=M, bevel=bev, segs=2)
def fcylY(x, y0, z, r, h, segs=32):
    return FK.cyl(r, y0, y0 + h, segs=segs, axis='y', M=Tr(x, 0, z))
def fring(cx, cy, cz, r0, r1, y0, y1, segs=40):
    bm = bmesh.new()
    prof = [(r0, y0), (r1, y0), (r1, y1), (r0, y1)]
    rings = [[bm.verts.new((cx + r * math.cos(2 * math.pi * k / segs), y, cz + r * math.sin(2 * math.pi * k / segs))) for (r, y) in prof] for k in range(segs)]
    for k in range(segs):
        a_, b_ = rings[k], rings[(k + 1) % segs]
        for j in range(4): bm.faces.new((a_[j], b_[j], b_[(j + 1) % 4], a_[(j + 1) % 4]))
    return FK.bm_solid(bm)

# ================================================================ the arena
def chest():
    """the lid you fight on (90 x 90, top at 0), the chest's sides (to -9) and its plinth (60 x 60, to -21)"""
    m = 'cr_chest'
    # the lid: long planks along x over dark joints, a frame round them, all flush with the hit box's top
    B(m, GROOVE, -45, -0.6, -45, 45, -0.04, 45, bev=0.0)
    rim = 4.5
    zs = [-45 + rim + k * 6.75 for k in range(13)]           # 12 planks of 6.75 between the frame's long sides
    for k in range(12):
        z0, z1 = zs[k] + (0.08 if k > 0 else 0.0), zs[k + 1] - (0.08 if k < 11 else 0.0)
        # each plank is two boards with a staggered butt joint
        cut = -12.0 if k % 2 == 0 else 14.0
        B(m, WOOD, -45 + rim + 0.08, -0.5, z0, cut - 0.06, 0.0, z1, bev=0.0, flat=True)
        B(m, WOOD, cut + 0.06, -0.5, z0, 45 - rim - 0.08, 0.0, z1, bev=0.0, flat=True)
    # the frame: four mitred boards, a shade darker
    B(m, WOOD2, -45, -0.5, -45, 45, 0.0, -45 + rim, bev=0.0, flat=True)
    B(m, WOOD2, -45, -0.5, 45 - rim, 45, 0.0, 45, bev=0.0, flat=True)
    B(m, WOOD2, -45, -0.5, -45 + rim + 0.08, -45 + rim, 0.0, 45 - rim - 0.08, bev=0.0, flat=True)
    B(m, WOOD2, 45 - rim, -0.5, -45 + rim + 0.08, 45, 0.0, 45 - rim - 0.08, bev=0.0, flat=True)
    # the sides: a rounded rail under the lid's edge, corner posts, a framed panel on each side, iron corner brackets
    B(m, WOOD2, -45.6, -2.4, -45.6, 45.6, -0.08, 45.6, bev=0.6)
    B(m, PANEL, -44.6, -8.6, -44.6, 44.6, -2.4, 44.6, bev=0.3)
    for sx in (-1, 1):
        for sz in (-1, 1):
            B(m, WOOD2, sx * 43.7 - 2.3, -9.4, sz * 43.7 - 2.3, sx * 43.7 + 2.3, -2.2, sz * 43.7 + 2.3, bev=0.7)   # (critic r2: under the rail's corner, not past it)
            B(m, SLATE, sx * 43.6 - 2.65, -7.4, sz * 43.6 - 2.65, sx * 43.6 + 2.65, -4.2, sz * 43.6 + 2.65, bev=0.3)
    for f in range(4):                                     # a raised frame and panel on each side, a handle in the middle
        M = Tr(0, 0, 0) @ Ry(f * math.pi / 2)
        B(m, WOOD2, -36, -7.8, 44.4, 36, -3.2, 45.4, bev=0.35, M=M)
        B(m, PANEL, -34, -7.0, 44.9, 34, -4.0, 45.6, bev=0.3, M=M)
        # (critic r2: "a dark bar, unexplained") the handle ONE iron piece: a back plate, two stand-offs, the grip
        fz(m, SLATE, [fb(-7.5, -7.0, 45.3, 7.5, -4.0, 45.85, M=M), fb(-6.0, -6.2, 45.6, -4.6, -4.8, 47.0, M=M), fb(4.6, -6.2, 45.6, 6.0, -4.8, 47.0, M=M),
                      fb(-6.4, -6.0, 46.2, 6.4, -5.0, 47.2, M=M)], bevel=0.25, segs=2)
    # the plinth: a dark wood base on four bun feet (they stand on the giant block under it)
    B(m, WOOD2, -30.5, -12.0, -30.5, 30.5, -8.6, 30.5, bev=0.8)
    B(m, PANEL, -29.5, -18.2, -29.5, 29.5, -12.0, 29.5, bev=0.5)
    B(m, WOOD2, -30.5, -19.6, -30.5, 30.5, -18.0, 30.5, bev=0.5)
    for sx in (-1, 1):
        for sz in (-1, 1):
            K.lathe(m, WOOD2, [(0, -21.2), (2.6, -21.2), (3.4, -20.4), (3.4, -19.8), (2.8, -19.4), (0, -19.4)], sx * 26.0, 0, sz * 26.0, segs=20)

def crate_box(m, x0, y0, z0, x1, y1, z1, col=CRATE, bat=CRATE2):
    """a chunky wooden crate exactly on its hit box: plank faces, battens round every edge, a brace on the long sides"""
    B(m, col, x0 + 0.05, y0, z0 + 0.05, x1 - 0.05, y1 - 0.05, z1 - 0.05, bev=0.25)
    w = min(x1 - x0, z1 - z0, y1 - y0) * 0.14
    o = 0.22                                                # the battens stand this proud of the faces (outward only)
    # upright battens at the four corners
    for x in (x0, x1):
        for z in (z0, z1):
            B(m, bat, x - o if x == x0 else x - w, y0, z - o if z == z0 else z - w, x + w if x == x0 else x + o, y1, z + w if z == z0 else z + o, bev=0.18)
    # the rims top and bottom, all round
    for (yy0, yy1) in ((y0, y0 + w), (y1 - w, y1)):
        B(m, bat, x0 + w, yy0, z0 - o, x1 - w, yy1, z0 + 0.1, bev=0.15)
        B(m, bat, x0 + w, yy0, z1 - 0.1, x1 - w, yy1, z1 + o, bev=0.15)
        B(m, bat, x0 - o, yy0, z0 + w, x0 + 0.1, yy1, z1 - w, bev=0.15)
        B(m, bat, x1 - 0.1, yy0, z0 + w, x1 + o, yy1, z1 - w, bev=0.15)
    # plank joints on the side faces (shallow dark grooves, proud 0.04: no shared planes)
    ny = max(2, int(round((y1 - y0) / 2.0)))
    for k in range(1, ny):
        yy = y0 + (y1 - y0) * k / ny
        B(m, GROOVE, x0 + w, yy - 0.06, z0 - 0.04, x1 - w, yy + 0.06, z0 + 0.02, bev=0.0)
        B(m, GROOVE, x0 + w, yy - 0.06, z1 - 0.02, x1 - w, yy + 0.06, z1 + 0.04, bev=0.0)
        B(m, GROOVE, x0 - 0.04, yy - 0.06, z0 + w, x0 + 0.02, yy + 0.06, z1 - w, bev=0.0)
        B(m, GROOVE, x1 - 0.02, yy - 0.06, z0 + w, x1 + 0.04, yy + 0.06, z1 - w, bev=0.0)
    # a diagonal brace on each face (between the rims), proud like the battens
    def brace(face):
        if face in ('z0', 'z1'):
            L, H = x1 - x0 - 2 * w, y1 - y0 - 2 * w
            ang = math.atan2(H, L)
            z = (z0 - o / 2 + 0.05) if face == 'z0' else (z1 + o / 2 - 0.05)
            bm_len = math.hypot(L, H) - w * 0.6
            M = Tr((x0 + x1) / 2, (y0 + y1) / 2, z) @ Rz(ang)
            B(m, bat, -bm_len / 2, -w * 0.45, -(o + 0.1) / 2, bm_len / 2, w * 0.45, (o + 0.1) / 2, bev=0.12, M=M)
        else:
            L, H = z1 - z0 - 2 * w, y1 - y0 - 2 * w
            ang = math.atan2(H, L)
            x = (x0 - o / 2 + 0.05) if face == 'x0' else (x1 + o / 2 - 0.05)
            bm_len = math.hypot(L, H) - w * 0.6
            M = Tr(x, (y0 + y1) / 2, (z0 + z1) / 2) @ Rx(-ang)
            B(m, bat, -(o + 0.1) / 2, -w * 0.45, -bm_len / 2, (o + 0.1) / 2, w * 0.45, bm_len / 2, bev=0.12, M=M)
    for f in ('z0', 'z1', 'x0', 'x1'): brace(f)
    # the top: planks, the battens' rim round them stays flush with the top
    nz = max(2, int(round((z1 - z0) / 2.2)))
    for k in range(1, nz):
        zz = z0 + (z1 - z0) * k / nz
        B(m, GROOVE, x0 + w, y1 - 0.05, zz - 0.06, x1 - w, y1 + 0.0, zz + 0.06, bev=0.0)

def relief(m, col, shape, M, r, depth=0.35):
    """a raised shape on a face: M puts (u, v) on the face, +w out of it"""
    pts = {'star': star_pts(r, r * 0.45), 'circle': circle_pts(r), 'tri': tri_pts(r * 1.1), 'square': square_pts(r * 0.8)}[shape]
    plate(m, col, pts, depth, M, bev=min(0.12, depth * 0.4))

def toy_block(m, x0, y0, z0, x1, y1, z1, body, col, shapes=('circle', 'star', 'tri', 'square'), frame=True):
    """a wooden toy block on its hit box: a cream body, a raised frame round each side face, a shape in the middle"""
    B(m, body, x0, y0, z0, x1, y1, z1, bev=min(0.6, (y1 - y0) * 0.12))
    sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
    cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
    r = min(sx, sy, sz) * 0.26
    fr = min(sx, sy, sz) * 0.07
    d = max(0.12, min(sx, sy, sz) * 0.03)
    for k, (nx, nz) in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0))):
        yaw = math.atan2(nx, nz)
        half = (sz if nz else sx) / 2
        wid = (sx if nz else sz)
        M = Tr(cx + nx * half, cy, cz + nz * half) @ Ry(yaw)
        if frame:
            for (u0, v0, u1, v1) in ((-wid / 2 + fr, sy / 2 - 2 * fr, wid / 2 - fr, sy / 2 - fr), (-wid / 2 + fr, -sy / 2 + fr, wid / 2 - fr, -sy / 2 + 2 * fr),
                                     (-wid / 2 + fr, -sy / 2 + 2 * fr, -wid / 2 + 2 * fr, sy / 2 - 2 * fr), (wid / 2 - 2 * fr, -sy / 2 + 2 * fr, wid / 2 - fr, sy / 2 - 2 * fr)):
                plate(m, col, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], d, M, bev=min(0.08, d * 0.4))
        relief(m, col, shapes[k % len(shapes)], M, r, depth=d * 1.4)

def crates():
    m = 'cr_crates'
    for b in D['boxes']:
        if b['mat'] == 'crate': crate_box(m, *K.sb(b))
    # the small toy blocks beside the corner crates (the web's red and blue): one muted colour each
    for b in D['boxes']:
        if b['mat'] in ('toyred', 'toyblue'):
            x0, y0, z0, x1, y1, z1 = K.sb(b)
            # (it touches its crate: the side toward the crate stands 0.3 off, clear of the crate's battens, no flicker)
            if x0 > 0: x0 += 0.3
            else: x1 -= 0.3
            toy_block('cr_blocks', x0, y0, z0, x1, y1, z1, CREAM, CLAY if b['mat'] == 'toyred' else BLUE, frame=False)

def sorter():
    """the shape sorter in the middle (batch 4: "a hut: a slab roof on a box, a flat dark door"): ONE cream body (a moulded
    foot) with a raised rim round each side's shape and the shape a real hole into it, dark inside; ONE thick lid with a
    rounded lip (the accent), its overhang kept"""
    m = 'cr_sorter'
    shp = {'star': (star_pts(2.9, 1.3), star_pts(3.65, 1.75)), 'circle': (circle_pts(2.6), circle_pts(3.35)),
           'tri': (tri_pts(2.7), tri_pts(3.5)), 'square': (square_pts(2.2), square_pts(2.95))}   # (critic r2: the triangle crowded the lid)
    HOLE = '26221f'                                       # (critic r2: "the hole reads as an almond / a glass pane": dark all the way in)
    solids = [fb(-7.5, 0.0, -7.5, 7.5, 9.0, 7.5, bev=0.7), fb(-7.85, 0.0, -7.85, 7.85, 0.9, 7.85, bev=0.3)]
    cuts, floors = [], []
    for k, shape in enumerate(('circle', 'star', 'tri', 'square')):
        M = Tr(0, 4.25 if shape == 'tri' else 4.6, 0) @ Ry(k * math.pi / 2) @ Tr(0, 0, 7.5)
        hole, rim = shp[shape]
        solids.append(fplate(rim, -0.3, 0.3, M, bev=0.1))
        cuts.append(fplate(hole, -1.4, 1.2, M))
        floors.append(fplate(hole, -1.4, -1.3, M))
        liner = FK.fuse('plastic', HOLE, [fplate([(u * 1.04, v * 1.04) for (u, v) in hole], -1.38, 0.18, M)], cuts=[fplate([(u * 0.95, v * 0.95) for (u, v) in hole], -2.0, 1.0, M)], bevel=0.0, emit=False)
        K.put(m, 'plastic', HOLE, liner)
    fz(m, CREAM, solids, cuts=cuts, mode='before')
    fall(m, HOLE, floors)
    fz(m, LID, [fb(-10.5, 9.0, -10.5, 10.5, 10.5, 10.5)], bevel=0.6, segs=4)

def pads():
    m = 'cr_pads'
    for b in D['boxes']:
        if not b.get('pad'): continue
        x0, y0, z0, x1, y1, z1 = K.sb(b)
        x, z, y = (x0 + x1) / 2, (z0 + z1) / 2, y0
        vx, vy, vz = (v * S for v in b['pad'])
        h = (x1 - x0) / 2
        B(m, SLATE, x - h, y, z - h, x + h, y + 0.6, z + h, bev=0.3)
        B(m, TRIM, x - h + 0.3, y + 0.55, z - h + 0.3, x + h - 0.3, y + 0.75, z + h - 0.3, bev=0.12)
        B(m, CYAN, x - h + 0.9, y + 0.7, z - h + 0.9, x + h - 0.9, y + 0.86, z + h - 0.9, bev=0.15, kind='neon')
        a = math.atan2(vz, vx)                          # a chevron on the pad, pointing where it throws you
        ca, sa = math.cos(a), math.sin(a)
        def R(u, v): return (x + u * ca - v * sa, z + u * sa + v * ca)
        for off in (-0.7, 0.6):
            pts = [R(off - 0.5, -1.4), R(off + 0.35, 0.0), R(off - 0.5, 1.4), R(off - 1.05, 1.4), R(off - 0.2, 0.0), R(off - 1.05, -1.4)]
            poly(m, CHEV, pts, y + 0.84, y + 0.9, bev=0.0)
        light('point', x, y + 2.0, z, (0, 1, 0), 0.9, 10, 0, '9fe8ff')

def perches():
    """the four perches 45 studs up and the gold plate over the middle (batch 4: "a box with a glowing ring floating under
    it, a halo"; round 2: "the band reads as a gap, two stacked slabs; the dark underside still makes the ring a halo"): ONE
    toy plate each, a painted stripe wrapped round its lower sides (proud, no groove), its whole underside a lit panel"""
    for b in D['boxes']:
        if b['mat'] in ('toypink', 'gold'):
            x0, y0, z0, x1, y1, z1 = K.sb(b)
            cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
            gold = b['mat'] == 'gold'
            m = 'cr_gold' if gold else 'cr_perch'
            col = GOLD if gold else CREAM
            parts = [fb(x0, y0, z0, x1, y1, z1)]
            if gold:
                for k in range(4):
                    M = Tr(0, (y0 + y1) / 2, 0) @ Ry(k * math.pi / 2) @ Tr(0, 0, (z1 - z0) / 2 - 0.02)
                    parts.append(fplate(star_pts(1.0, 0.45), -0.1, 0.25, M, bev=0.05))
            fcarve(m, col, parts, [fb(x0 + 0.9, y0 - 1.0, z0 + 0.9, x1 - 0.9, y0 + 0.14, z1 - 0.9)], bevel=0.55, segs=3, cut_bevel=0.04)
            fall(m, 'a5825a', [fb(x0 + 0.95, y0 + 0.05, z0 + 0.95, x1 - 0.95, y0 + 0.1, z1 - 0.95)], kind='neon')   # (critic r3: a soft amber glow, not a blown-out ceiling light)
            if not gold:
                hx, hz = (x1 - x0) / 2, (z1 - z0) / 2
                K.put(m, 'plastic', SAGE, FK.fuse('plastic', SAGE, [_rring(cx, cz, hx, hz, 0.55, 0.04, 0.25, y0 + 0.62, y0 + 1.22)], bevel=0.03, segs=1, emit=False))
            light('point', cx, y0 - 1.5, cz, (0, -1, 0), 0.7 if gold else 0.6, 16 if gold else 14, 0, WARM)

def _rring(cx, cz, hx, hz, r, out, inn, y0, y1, n=6):
    """a band round a rounded box (half sizes hx, hz, corner radius r): from inn inside its faces to out outside, y0..y1"""
    def rr(ax, az, rad):
        pts = []
        for (ccx, ccz, a0) in ((ax - rad, az - rad, 0.0), (-ax + rad, az - rad, 90.0), (-ax + rad, -az + rad, 180.0), (ax - rad, -az + rad, 270.0)):
            for k in range(n + 1):
                a_ = math.radians(a0 + 90.0 * k / n)
                pts.append((ccx + rad * math.cos(a_), ccz + rad * math.sin(a_)))
        return pts
    bm = bmesh.new()
    po = rr(hx + out, hz + out, r + out); pi = rr(hx - inn, hz - inn, max(0.05, r - inn))
    o0 = [bm.verts.new((cx + x, y0, cz + z)) for (x, z) in po]; o1 = [bm.verts.new((cx + x, y1, cz + z)) for (x, z) in po]
    i0 = [bm.verts.new((cx + x, y0, cz + z)) for (x, z) in pi]; i1 = [bm.verts.new((cx + x, y1, cz + z)) for (x, z) in pi]
    nn = len(po)
    for k in range(nn):
        j = (k + 1) % nn
        bm.faces.new((o0[k], o0[j], o1[j], o1[k])); bm.faces.new((i0[j], i0[k], i1[k], i1[j]))
        bm.faces.new((o1[k], o1[j], i1[j], i1[k])); bm.faces.new((o0[j], o0[k], i0[k], i0[j]))
    return FK.bm_solid(bm)

# ================================================================ the room round it (look only)
F = -270.0            # the room's floor (web -90 m)
RW, TOP = 990.0, 900.0     # (the web's room is 2,520 across; 1,980 keeps the kit under Roblox's 2,048 upload limit)

def giant_block(m, cx, y0, cz, w, h, yaw, col, shape_col, shapes):
    """one of the giant wooden blocks: the body, a raised frame on each side (ONE frame, mitred corners), a big shape in
    it (batch 4: the frame's strips overlapped and stuck out at the corners)"""
    M0 = Tr(cx, 0, cz) @ Ry(yaw)
    fz(m, col, [fb(-w / 2, y0, -w / 2, w / 2, y0 + h, w / 2, M=M0)], bevel=3.5, segs=3)
    fr = w * 0.06
    d = 1.6
    frames, shp = [], []
    for k in range(4):
        M = M0 @ Ry(k * math.pi / 2) @ Tr(0, y0 + h / 2, w / 2)
        frames.append(FK.bm_solid(FK.fuse('plastic', shape_col, [fplate([(-w / 2 + fr, -h / 2 + fr), (w / 2 - fr, -h / 2 + fr), (w / 2 - fr, h / 2 - fr), (-w / 2 + fr, h / 2 - fr)], -0.5, d, M)],
                                        cuts=[fplate([(-w / 2 + 2 * fr, -h / 2 + 2 * fr), (w / 2 - 2 * fr, -h / 2 + 2 * fr), (w / 2 - 2 * fr, h / 2 - 2 * fr), (-w / 2 + 2 * fr, h / 2 - 2 * fr)], -1.0, d + 1.0, M)],
                                        bevel=0.6, segs=2, emit=False)))
        r = min(w, h) * 0.28
        pts = {'star': star_pts(r, r * 0.45), 'circle': circle_pts(r, 40), 'tri': tri_pts(r * 1.1), 'square': square_pts(r * 0.8)}[shapes[k % len(shapes)]]
        shp.append(fplate(pts, -0.5, d * 1.3, M, bev=0.7))
    fall(m, shape_col, frames + shp)

def tower():
    """the web's three giant blocks (deco toytower), x3"""
    m = 'cr_tower'
    giant_block(m, 0, -87.0, 0, 78.0, 66.0, 0.0, CREAM, BLUE, ('circle', 'tri', 'star', 'square'))
    giant_block(m, 1.5, -201.0, -1.5, 72.0, 114.0, -0.2, 'cbbfa9', CLAY, ('star', 'square', 'circle', 'tri'))
    giant_block(m, -3.0, -270.0, 3.0, 108.0, 72.0, 0.0, CREAM, SAGE, ('square', 'circle', 'tri', 'star'))

def room():
    m = 'cr_room'
    # the floor: wide boards over dark joints, a big round rug under the tower
    B(m, FJOINT, -RW, F - 6, -RW, RW, F - 0.2, RW, bev=0.0)
    w = 84.0
    x = -RW
    k = 0
    while x < RW - 1:
        x1 = min(RW, x + w)
        cut = -300.0 + (k * 397.0) % 900.0
        col = FLOOR if k % 2 == 0 else FLOOR2
        B(m, col, x + 0.6, F - 4, -RW, x1 - 0.6, F, cut - 0.6, bev=0.0, flat=True)
        B(m, col, x + 0.6, F - 4, cut + 0.6, x1 - 0.6, F, RW, bev=0.0, flat=True)
        x = x1; k += 1
    cyl(m, RUG2, 0, F, 0, 330, 1.2, segs=64, bev=0.6)
    cyl(m, RUG, 0, F + 0.6, 0, 300, 1.2, segs=64, bev=0.6)
    ring(m, RUG2, 0, F + 1.25, F + 1.5, 0, 200, 216, segs=64)
    # the walls: plaster over a tall wooden skirting and a rail, the window in the north wall
    for f in range(4):
        M = Ry(f * math.pi / 2)
        z0 = -RW - 8
        if f == 0:                                        # north (-z): the window x -480..480, y 120..690 stays open
            for (a0, a1, b0, b1) in ((-RW, -480, F, TOP), (480, RW, F, TOP), (-480, 480, F, 120), (-480, 480, 690, TOP)):
                B(m, WALL, a0, b0, z0, a1, b1, -RW, bev=0.0, M=M)
        else:
            B(m, WALL, -RW, F, z0, RW, TOP, -RW, bev=0.0, M=M)
        fz(m, SKIRT, [fb(-RW - 0.5, F, -RW - 0.5, RW + 0.5, F + 30, -RW + 4, M=M), fb(-RW - 1.0, F + 29, -RW - 1.0, RW + 1.0, F + 34, -RW + 2.6, M=M),
                      fb(-RW - 1.5, F + 33.5, -RW - 1.5, RW + 1.5, F + 36.5, -RW + 1.8, M=M)], bevel=0.6, segs=2)   # (critic r2: a moulded skirting)
        B(m, WALL2, -RW, F + 36, -RW, RW, F + 150, -RW + 1.5, bev=0.4, M=M)
        B(m, SKIRT, -RW, F + 150, -RW, RW, F + 158, -RW + 3, bev=1.0, M=M)
        B(m, CEIL, -RW, TOP - 30, -RW, RW, TOP, -RW + 6, bev=2.0, M=M)        # a cornice
    B(m, CEIL, -RW - 8, TOP, -RW - 8, RW + 8, TOP + 12, RW + 8, bev=0.0)
    # the ceiling lamp: a round warm-white panel in a cream rim
    cyl(m, CEIL, 0, TOP - 14, 0, 170, 14, segs=64, bev=4.0)
    cyl(m, LAMP, 0, TOP - 18, 0, 150, 6, segs=64, bev=2.0, kind='neon')
    # the window: a deep cream frame, mullions, a sill; curtains each side (the pane is open: the sky shows through)
    zf = -RW
    B(m, FRAME, -500, 100, zf - 4, 500, 120, zf + 26, bev=3.0)            # the sill
    B(m, FRAME, -500, 690, zf - 4, 500, 712, zf + 14, bev=3.0)
    for xx in (-500, 480):
        B(m, FRAME, xx, 100, zf - 4, xx + 20, 712, zf + 14, bev=3.0)
    for xx in (-170, 150):
        B(m, FRAME, xx, 120, zf - 2, xx + 20, 690, zf + 8, bev=2.0)
    B(m, FRAME, -480, 395, zf - 2, 480, 410, zf + 8, bev=2.0)
    for sx in (-1, 1):
        x0 = sx * 520
        for k in range(5):                                # folds: soft rounded verticals
            xx = x0 + sx * k * 26
            B(m, CURTAIN, xx - 15, F + 8, zf + 14, xx + 15, 760, zf + 40 + (k % 2) * 8, bev=10.0)   # (batch 4: floor-length)
    B(m, SKIRT, -680, 760, zf + 8, 680, 774, zf + 26, bev=4.0)                 # the curtain rail
    # structure on the big walls: pilasters every 220 studs (not across the window), a picture rail, raised panels below
    for f in range(4):
        M = Ry(f * math.pi / 2)
        for k in range(-4, 5):
            px = k * 220.0
            if f == 0 and -560 < px < 560: continue
            B(m, WALL2, px - 16, F + 36, -RW, px + 16, TOP - 30, -RW + 7, bev=2.5, M=M)
            B(m, SKIRT, px - 20, F, -RW, px + 20, F + 40, -RW + 9, bev=2.0, M=M)
        B(m, WALL2, -RW, F + 470, -RW, RW, F + 480, -RW + 3, bev=1.0, M=M)
        for k in range(-4, 4):
            a0, a1 = k * 220.0 + 34, (k + 1) * 220.0 - 34
            if f == 0 and a1 > -560 and a0 < 560: continue
            B(m, WALL, a0, F + 54, -RW, a1, F + 134, -RW + 2.5, bev=1.5, M=M)

def furniture():
    m = 'cr_furn'
    # the bed (web x -380..-120, z 120..380 m): a wooden frame, mattress, duvet, pillows, a tall headboard
    x0, x1, z0, z1 = -900, -300, 300, 900
    B(m, WOOD2, x0, F + 30, z0, x1, F + 210, z1, bev=10.0)                    # the frame, on four legs
    for (px, pz) in ((x0, z0), (x1 - 50, z0), (x0, z1 - 50), (x1 - 50, z1 - 50)):
        B(m, WOOD2, px, F, pz, px + 50, F + 230, pz + 50, bev=8.0)
    B(m, SHEET, x0 + 20, F + 200, z0 + 20, x1 - 20, F + 270, z1 - 60, bev=18.0)   # the mattress (the web's, top at 0)
    B(m, DUVET, x0 + 6, F + 236, z0 + 6, x1 - 6, F + 292, z1 - 300, bev=24.0)
    for px in (-960, -560):
        B(m, PILLOW, px - 150, F + 262, z1 - 280, px + 150, F + 318, z1 - 80, bev=24.0)
    B(m, WOOD, x0, F, z1 - 50, x1, F + 360, z1, bev=10.0)                      # the headboard (web 0..90 studs)
    B(m, WOOD2, x0 + 40, F + 250, z1 - 56, x1 - 40, F + 336, z1 - 46, bev=6.0)
    # the big ball (web 180..300, 140..260 m)
    # (batch 4: "a plain sphere in a white collar") a beach ball: six gores in two toy colours, a cap at each pole, tilted
    Ma = Tr(560, F + 160, 480) @ Rz(0.35) @ Rx(0.25)
    for g in range(6):
        bm = K.bmesh.new()
        a0, a1 = g * math.pi / 3, (g + 1) * math.pi / 3
        rows = []
        for i in range(1, 24):
            th = math.pi * i / 24
            rows.append([bm.verts.new((160 * math.sin(th) * math.cos(a0 + (a1 - a0) * j / 8), 160 * math.cos(th), 160 * math.sin(th) * math.sin(a0 + (a1 - a0) * j / 8))) for j in range(9)])
        top, bot = bm.verts.new((0, 160, 0)), bm.verts.new((0, -160, 0))
        for i in range(len(rows) - 1):
            for j in range(8): bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
        for j in range(8):
            bm.faces.new((top, rows[0][j + 1], rows[0][j])); bm.faces.new((bot, rows[-1][j], rows[-1][j + 1]))
        for f in bm.faces:                                # (an open shell: no inner faces to drag the seams' normals in)
            if f.calc_center_median().dot(f.normal) < 0: f.normal_flip()
        K.put('cr_ball', 'plastic', CLAY if g % 2 == 0 else CREAM, bm, Ma)
    for sy in (1, -1):
        cap = K.bmesh.new()
        K.bmesh.ops.create_cone(cap, cap_ends=True, segments=32, radius1=34, radius2=30, depth=8)
        K.put('cr_ball', 'plastic', MUSTARD, cap, Ma @ Tr(0, sy * 157, 0) @ Rx(math.pi / 2))
    # three crayons lying along z (web x 140..218, z -160..0 m): a hexagonal body, a paper wrap, a cone tip
    for (x, zc, col, yaw) in ((303, -220, BLUE, 0.0), (393, -110, SAGE, 0.07), (483, -250, MUSTARD, -0.06)):   # (critic r2: "three sleeves merge into one slab")
        xm = x + 27
        bm_y = F + 24.1                                   # (a flat on the floor)
        hexp = [(27 * math.cos(math.pi / 3 * i), 27 * math.sin(math.pi / 3 * i)) for i in range(6)]
        tip = [(4.0 * math.cos(math.pi / 3 * i), 4.0 * math.sin(math.pi / 3 * i)) for i in range(6)]
        bmt = K.bmesh.new()                               # (batch 4: the tip and the body ONE crayon; the wrap a thin sleeve)
        ra = [bmt.verts.new((u, v, zc + 180)) for (u, v) in hexp]; rb = [bmt.verts.new((u, v, zc - 212)) for (u, v) in hexp]
        rc = [bmt.verts.new((u, v, zc - 268)) for (u, v) in tip]
        bmt.faces.new(ra); bmt.faces.new(rc[::-1])
        for i in range(6):
            j = (i + 1) % 6
            bmt.faces.new((ra[i], ra[j], rb[j], rb[i])); bmt.faces.new((rb[i], rb[j], rc[j], rc[i]))
        bmesh.ops.recalc_face_normals(bmt, faces=bmt.faces)
        Mc = Tr(xm, bm_y, zc) @ Ry(yaw) @ Tr(0, 0, -zc)
        fz(m, col, [FK.bm_solid(bmt, M=Mc)], bevel=2.0, segs=2, angle=25)
        wrap = [(27.7 * math.cos(math.pi / 3 * i), 27.7 * math.sin(math.pi / 3 * i)) for i in range(6)]
        fz(m, CREAM, [fplate(wrap, zc - 120, zc + 90, Mc)], bevel=0.5, segs=2, angle=25)
    # the block pile (web -260..-200 x -220..-160 m, one on another)
    giant_block('cr_pile', -690, F, -570, 180.0, 180.0, 0.0, CREAM2, '8a6c60', ('tri', 'circle', 'square', 'star'))
    giant_block('cr_pile', -690, F + 180, -570, 120.0, 120.0, 0.2, CREAM, BLUE, ('star', 'square', 'circle', 'tri'))
    # the toy train on its track (web x 60..260, z -330..-240 m). Since 27 Nov 2026 (the vehicles pass: "Can the
    # vehicles on all maps be made a bit better?") it is the web game's own toy train (public/models/p_toytrain.glb,
    # 600 x 270 studs, exactly this track's footprint: every face one flat colour sampled from its atlas, in the room's
    # muted toy colours: vehicle_port); --box-train brings back the boxes below
    if '--box-train' not in K.FLAGS and '--web-train' not in K.FLAGS:
        # (28 Nov 2026, main: Rivals' language: the track as before, chamfered; toy_vehicles.toytrain on the old train's
        # spot, its engine toward -x)
        import toy_vehicles as TV
        # (batch 4: "two rods crossing in an X") a wooden toy track: ONE plank with its two grooves, the ends rounded
        # (critic r2: "one short plank, no peg-and-socket ends: a display board; faint grooves") four pieces, peg into socket
        zc_, xs = -655.0, [30.0, 257.0, 484.0, 711.0, 938.0]
        for k in range(4):
            a0, a1 = xs[k], xs[k + 1] - 2.0
            sol = [fb(a0, F, zc_ - 90, a1, F + 12, zc_ + 90)]
            sol += [fb(a1 - 2, F + 0.5, zc_ - 6, a1 + 14, F + 11.5, zc_ + 6), fcylY(a1 + 22, F + 0.5, zc_, 13.0, 11.0)]
            cuts = [fb(a0 - 10, F + 3, zz - 8, a1 + 40, F + 20, zz + 8) for zz in (zc_ - 62, zc_ + 62)]
            sock = FK.fuse('plastic', WOOD, [fb(a0 - 1, F - 1, zc_ - 8, a0 + 15, F + 13, zc_ + 8), fcylY(a0 + 20, F - 1, zc_, 15.0, 14.0)], bevel=0.0, emit=False)
            cuts.append(FK.bm_solid(sock))
            fz(m, WOOD, sol, cuts=cuts, bevel=3.0, segs=3)
            fall(m, GROOVE, [fb(a0 + 6, F + 2.9, zz - 7.0, a1 - 6, F + 3.25, zz + 7.0) for zz in (zc_ - 62, zc_ + 62)])
        M_, L_, W_, H_ = TV.place_box((300, F + 6, -715, 560, F + 171, -595), -math.pi / 2)   # (the wheels down in the grooves)
        TV.toytrain(m, M_, L_, W_, H_, cols=dict(body=CLAY, trim=MUSTARD, accent=BLUE))
        return
    if '--box-train' not in K.FLAGS:
        import vehicle_port as VP
        rules = {'*': [('ff60df', 'plastic', '7d8389'), ('ff60bf', 'plastic', '7d8389'),                # the rails
                       ('ff2040', 'plastic', CLAY), ('df2040', 'plastic', CLAY), ('df4040', 'plastic', CLAY),
                       ('bf9f60', 'plastic', WOOD2), ('df9f60', 'plastic', WOOD2), ('df9f80', 'plastic', WOOD2),
                       ('df9f40', 'plastic', WOOD2), ('dfbf80', 'plastic', WOOD2),                    # the sleepers
                       ('202020', 'plastic', DARK), ('dfbf20', 'plastic', MUSTARD), ('ffbf20', 'plastic', MUSTARD),
                       ('dfbf40', 'plastic', MUSTARD)]}
        # (round 2, a critic: the boiler's bands and the dome came out speckled, faces of the atlas's yellow-with-grain
        # snapping to the sleepers' wood: above the sleepers, anything wood is the bands' mustard)
        pal = rules['*']
        def above(t):
            if VP.centre(t).y > 14.0:
                e = VP.snap(t['tex'] or (0.5, 0.5, 0.5), pal)
                if e[2] == WOOD2: return ('plastic', MUSTARD)
            return None
        rules = {'*': [above, pal]}
        train = VP.port('p_toytrain', rules)
        VP.place(m, train, Tr(480, F, -655))
        return
    for zz in (-790, -550):
        B(m, '7d8389', 180, F, zz, 780, F + 12, zz + 30, bev=3.0)
    for x in range(198, 780, 42):
        B(m, WOOD2, x, F, -790, x + 12, F + 8, -520, bev=2.0)
    B(m, CLAY, 300, F + 24, -715, 450, F + 96, -595, bev=10.0)          # the engine's body
    B(m, BLUE, 390, F + 96, -715, 450, F + 150, -595, bev=8.0)           # its cab
    B(m, SLATE, 384, F + 150, -721, 456, F + 160, -589, bev=4.0)
    cyl(m, SLATE, 330, F + 96, -655, 14, 40, segs=16, bev=3.0)            # the funnel
    B(m, MUSTARD, 450, F + 24, -705, 540, F + 84, -605, bev=8.0)         # the wagon
    for (xw, zw) in ((330, -715), (420, -715), (330, -595), (420, -595), (470, -705), (520, -705), (470, -605), (520, -605)):
        cylz(m, DARK, zw - 8, zw + 8, xw, F + 24, 24, segs=20, bev=2.0)

# ================================================================ the layout (what the builder makes hit boxes of)
def layout():
    solid, pads_ = [], []
    for b in D['boxes']:
        x0, y0, z0, x1, y1, z1 = K.sb(b)
        if b.get('pad'):
            pads_.append((x0, y0, z0, x1, y1, z1, *(v * S for v in b['pad'])))
            continue
        mat, col = HIT.get(b['mat'], ('SmoothPlastic', CREAM))
        solid.append((x0, y0, z0, x1, y1, z1, mat, col, b['mat']))
    spawns = [tuple(v * S for v in p) for p in D['spawns']]
    # the web's Crate has no team spawns (it was free-for-all): attackers along the west edge, defenders along the east
    # (each behind its corner crates first), the third side of a 1v1v1 behind the long crates north and south
    team = {
        'att': [(-33, 0.3, -33), (-33, 0.3, 33), (-39, 0.3, -12), (-39, 0.3, 12)],
        'def': [(33, 0.3, 33), (33, 0.3, -33), (39, 0.3, 12), (39, 0.3, -12)],
        'mid': [(0, 0.3, -39), (0, 0.3, 39)],
    }
    # (each one faces the middle of the lid: a round opens on the sorter and the crates, not on the room)
    for k in team:
        team[k] = [(x, y, z, -x / math.hypot(x, z), -z / math.hypot(x, z)) for (x, y, z) in team[k]]
    return solid, pads_, spawns, team

VIEWS = [
    ('overview', (95, 62, 120), (0, 2, 0), 22),
    ('att', (-38, 5.4, -38), (10, 3, 10), 18),
    ('mid', (-14, 5.4, 22), (16, 4, -14), 18),
    ('lid', (-8, 15.6, -8), (30, 3, 30), 18),
    ('room', (30, 6, 40), (-500, -150, -900), 16),
    ('train', (30, 8, -40), (480, -230, -655), 22),
    ('train_close', (230, -110, -330), (480, -220, -655), 30),
]

import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
chest(); crates(); sorter(); pads(); perches(); tower(); room(); furniture()
solid, pads_, spawns, team = layout()
K.write_layout(LAYOUT, INFO, solid, pads_, spawns, team, src='tools/roblox/crate_models.py')
K.finish('crate', OUT_DIR, PREVIEW, VIEWS, prefix='crate', sky=(0.8, 0.78, 0.75), sun_rot=(68, 0, 180))
