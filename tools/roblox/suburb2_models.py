# SUBURB v2, "CUL-DE-SAC" (17 Nov 2026): the kit for the layout in suburb2_layout.py. The owner: "can you create an
# entirely new bazar desert, suburb, make the shape unique, give it like unique properties ... theyre all v2 versions".
# A quiet pastel suburb in our chunky style: houses in four soft pastels with grey gable roofs and white trim, white
# picket fences, muted lawns, grey asphalt, cars as rounded cover, big simple trees. One accent: a dusty teal on the
# front doors and the trampolines' frames. No text, no logos, no marks on any floor you fight on.
#
# run: blender -b --factory-startup -P tools/roblox/suburb2_models.py -- <out_dir> [preview_dir]
#   writes <out_dir>/suburb2.glb and roblox/studio-tools/SuburbV2Layout.luau
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
import arenakit as K
from arenakit import B, Bc, cyl, cylx, cylz, lathe, ring, blob, sphere, plate, light, Tr, Ry, Rx, Rz
import gut_heart as G
import suburb2_layout as L

OUT_DIR = K.ARGS[0] if K.ARGS else os.path.join(K.HERE, 'out_suburb2')
PREVIEW = K.ARGS[1] if len(K.ARGS) > 1 else None
os.makedirs(OUT_DIR, exist_ok=True)
LAYOUT = os.path.normpath(os.path.join(K.HERE, '..', '..', 'roblox', 'studio-tools', 'SuburbV2Layout.luau'))
INFO = dict(name='SuburbV2', title='SUBURB: CUL-DE-SAC', look='suburb2', mapId='suburb2', kit='suburb2',
            about='a new arena: a suburb shaped like a dumbbell, a cul-de-sac at each end',
            origin=(0, 0, 102000), killY=-150, centreX=0, maxTeam=0)
rnd = random.Random(2002)

# ---------------------------------------------------------------- palette
ASPH, CONC, KERB, LAWN, DRIVE = '5f6267', 'c4c0b8', 'aeaaa2', '7c9067', 'bbb6ac'
SIDING = ['dcd6c8', 'c9d0cb', 'ccd2d8', 'd9cfc6']           # cream, sage-grey, blue-grey, peach-grey
TRIM, ROOF, ROOF2, GLASS, INWALL = 'f2efe8', '676a70', '5c5f65', '2e3842', 'ebe5da'
DOOR = '5f8b89'                                             # the one accent: a dusty teal
FLOORW, STEPW, CEIL = 'b6987a', 'a98a69', 'efe9df'
GDOOR, GROOFC = 'e2dfd7', 'a6a8a7'
FENCEC, HEDGE, LEAF, LEAF2, TRUNK = 'efece5', '5c7552', '6c8758', '617c4f', '78604a'
CARS = ['a9aeb4', 'e4e1da', '7c8995', '8e8178']
CARGLASS, TYRE = '39434d', '2c2d30'
COPING, POOLT = 'ddd7cb', 'a9c5ca'
WOOD, WOOD2 = 'a5835f', '8a6c4e'
TRAMP, TRAMPMAT = '5f8b89', '2f3134'
LAMPC, LAMPG = 'd7d4cd', 'fff1df'
BBQ = '3d3f43'

HIT = {k: v for k, v in L.MATS.items()}

# ---------------------------------------------------------------- one-piece builders (3 Dec 2026, the batch 4 prop audit)
from onepiece import fz, fcarve, fall, fb, flathe, fcyY, frod, bush, prism_z, prism_x, stair_profile, FK, UP
import onepiece as OP

def siding_for(x0, z0):
    i = int(abs(round(x0 / 7.0)) + abs(round(z0 / 11.0))) % len(SIDING)
    return SIDING[i]

def M_bulb(cx, cz, face):
    """a frame at (cx, cz) whose local +z points along the facing angle (radians, world xz)"""
    return Tr(cx, 0, cz) @ Ry(math.pi / 2 - face)

# ================================================================ the ground
def ground():
    m = 'sb_ground'
    holes = [(p[0] - 1.2, p[1] - 1.2, p[2] + 1.2, p[3] + 1.2) for p in L.POOLS]
    rects = [(-L.X_EDGE, -L.Z_EDGE, L.X_EDGE, L.Z_EDGE)]
    for h in holes: rects = L.subtract(rects, h)
    for (x0, z0, x1, z1) in rects: B(m, LAWN, x0, -0.6, z0, x1, 0.0, z1, bev=0.0)
    # the street and the plaza round the green: asphalt; the turning circles
    # (no two road pieces share a plane where they overlap: the street's two arms stop at the plaza, the plaza and the
    # turning circles sit 0.02 lower)
    for s in (-1, 1):
        B(m, ASPH, s * 32.0, -0.5, -12, s * 94.0, 0.0, 12, bev=0.0)
    B(m, ASPH, -32, -0.5, -32, 32, -0.02, 32, bev=0.0)
    for s in (-1, 1):
        lathe(m, ASPH, [(0, -0.5), (L.BULB[2], -0.5), (L.BULB[2], -0.02), (0, -0.02)], s * L.BULB[0], 0, L.BULB[1], segs=48)
        # sidewalks with a kerb along the street (not round the circles: lawn meets the road there)
        for zz in (-1, 1):
            B(m, CONC, s * 32.5, -0.45, zz * 12.0, s * 90.0, 0.0, zz * 18.0, bev=0.0)
            B(m, KERB, s * 32.5, -0.45, zz * 12.0 - 0.3, s * 90.0, 0.02, zz * 12.0 + 0.3, bev=0.0)
    # the green's lawn (over the plaza's asphalt)
    B(m, LAWN, -18, -0.45, -18, 18, 0.0, 18, bev=0.0)
    # driveways to the garages, paths to the front doors
    for (x0, z0, x1, z1, fr) in L.GARAGES:
        zz = (z1, z1 + 6.0) if fr > 0 else (z0 - 6.0, z0)
        B(m, DRIVE, x0 + 0.5, -0.45, zz[0], x1 - 0.5, 0.0, zz[1], bev=0.0)
    for (x0, z0, x1, z1, fr, gs, ss, en) in L.HOUSES:
        if not en: continue
        mid = (x0 + x1) / 2
        zz = (z1, z1 + 6.0) if fr > 0 else (z0 - 6.0, z0)
        if abs(mid) < 32: zz = (z1, z1 + 6.0) if fr > 0 else (z0 - 6.0, z0)
        B(m, CONC, mid - 1.6, -0.45, zz[0], mid + 1.6, 0.0, zz[1], bev=0.0)

# ================================================================ houses
def window_panel(m, axis, c, sgn, u0, u1, y0, y1):
    """a dark window with a white frame on a wall face. axis 'x': the face is at z = c facing sgn*z; 'z': at x = c"""
    if axis == 'x':
        B(m, GLASS, u0, y0, c - 0.05 * sgn, u1, y1, c + 0.06 * sgn, bev=0.0)
        for (a0, a1, b0, b1) in ((u0 - 0.4, u1 + 0.4, y1, y1 + 0.45), (u0 - 0.4, u1 + 0.4, y0 - 0.45, y0), (u0 - 0.4, u0, y0, y1), (u1, u1 + 0.4, y0, y1), ((u0 + u1) / 2 - 0.15, (u0 + u1) / 2 + 0.15, y0, y1)):
            B(m, TRIM, a0, b0, c - 0.02 * sgn, a1, b1, c + 0.2 * sgn, bev=0.0)
    else:
        B(m, GLASS, c - 0.05 * sgn, y0, u0, c + 0.06 * sgn, y1, u1, bev=0.0)
        for (a0, a1, b0, b1) in ((u0 - 0.4, u1 + 0.4, y1, y1 + 0.45), (u0 - 0.4, u1 + 0.4, y0 - 0.45, y0), (u0 - 0.4, u0, y0, y1), (u1, u1 + 0.4, y0, y1), ((u0 + u1) / 2 - 0.15, (u0 + u1) / 2 + 0.15, y0, y1)):
            B(m, TRIM, c - 0.02 * sgn, b0, a0, c + 0.2 * sgn, b1, a1, bev=0.0)

def gable(m, col, x0, x1, z0, z1, y, h, over=1.2, M=None):
    """a gable roof along x over x0..x1, z0..z1 from height y, ridge h higher; eaves `over` past the walls"""
    pts = [(-(z0 - over), y - 0.3), (-(z0 - over), y + 0.4), (-(z0 + z1) / 2, y + h + 0.4), (-(z1 + over), y + 0.4), (-(z1 + over), y - 0.3), (-(z0 + z1) / 2, y + h - 0.3)]
    Mx = Tr(x0 - over, 0, 0) @ Ry(math.pi / 2)
    plate(m, col, pts, (x1 - x0) + 2 * over, (M @ Mx) if M is not None else Mx, bev=0.15)

def gable_ends(m, col, x0, x1, z0, z1, y, h, M=None):
    tri = [(-z0, y), (-(z0 + z1) / 2, y + h - 0.35), (-z1, y)]
    for xx, d in ((x0 - 0.15, 0.3), (x1 - 0.15, 0.3)):
        Mx = Tr(xx, 0, 0) @ Ry(math.pi / 2)
        plate(m, col, tri, d, (M @ Mx) if M is not None else Mx, bev=0.0)

def house_solid_look(m, col, x0, z0, x1, z1, fr, M=None, door=True):
    """a house you cannot enter: its body, windows on every face, a door and porch on its front, the gable roof"""
    def BB(c, a0, b0, c0, a1, b1, c1, bev=0.0):
        B(m, c, a0, b0, c0, a1, b1, c1, bev=bev, M=M if M is not None else None) if M is not None else B(m, c, a0, b0, c0, a1, b1, c1, bev=bev)
    BB(col, x0, 0, z0, x1, L.WALLTOP, z1, bev=0.25)
    BB(TRIM, x0 - 0.2, L.WALLTOP - 1.0, z0 - 0.2, x1 + 0.2, L.WALLTOP, z1 + 0.2)
    BB(TRIM, x0 - 0.15, 0, z0 - 0.15, x1 + 0.15, 1.2, z1 + 0.15)
    zf = z1 if fr > 0 else z0
    sgn = 1 if fr > 0 else -1
    zb = z0 if fr > 0 else z1
    for (zface, sg) in ((zf, sgn), (zb, -sgn)):
        n = max(1, int((x1 - x0) // 8))
        for i in range(n):
            u = x0 + (x1 - x0) * (i + 0.5) / n
            for (y0, y1) in ((3.5, 8.5), (14.5, 19.5)):
                if door and zface == zf and y0 < 10 and abs(u - (x0 + x1) / 2) < 5: continue
                if M is None: window_panel(m, 'x', zface, sg, u - 2.2, u + 2.2, y0, y1)
                else: _wp_M(m, M, 'x', zface, sg, u - 2.2, u + 2.2, y0, y1)
    for (xface, sg) in ((x0, -1), (x1, 1)):
        n = max(1, int((z1 - z0) // 10))
        for i in range(n):
            u = z0 + (z1 - z0) * (i + 0.5) / n
            if M is None: window_panel(m, 'z', xface, sg, u - 2.0, u + 2.0, 14.5, 19.5)
            else: _wp_M(m, M, 'z', xface, sg, u - 2.0, u + 2.0, 14.5, 19.5)
    if door:
        mid = (x0 + x1) / 2
        BB(DOOR, mid - 2.2, 0, zf - 0.1 * sgn, mid + 2.2, 8.6, zf + 0.15 * sgn)
        porch(m, mid, zf, sgn, M)
    gable(m, ROOF, x0, x1, z0, z1, L.WALLTOP, 9.0, M=M)
    gable_ends(m, col, x0, x1, z0, z1, L.WALLTOP, 9.0, M=M)
    cx = x0 + (x1 - x0) * 0.75
    BB(KERB, cx - 1.6, L.WALLTOP + 2, (z0 + z1) / 2 - 1.6 - 3, cx + 1.6, L.WALLTOP + 11.5, (z0 + z1) / 2 + 1.6 - 3, bev=0.2)

def _wp_M(m, M, axis, c, sgn, u0, u1, y0, y1):
    if axis == 'x':
        B(m, GLASS, u0, y0, c - 0.05 * sgn, u1, y1, c + 0.06 * sgn, bev=0.0, M=M)
        for (a0, a1, b0, b1) in ((u0 - 0.4, u1 + 0.4, y1, y1 + 0.45), (u0 - 0.4, u1 + 0.4, y0 - 0.45, y0), (u0 - 0.4, u0, y0, y1), (u1, u1 + 0.4, y0, y1)):
            B(m, TRIM, a0, b0, c - 0.02 * sgn, a1, b1, c + 0.2 * sgn, bev=0.0, M=M)
    else:
        B(m, GLASS, c - 0.05 * sgn, y0, u0, c + 0.06 * sgn, y1, u1, bev=0.0, M=M)
        for (a0, a1, b0, b1) in ((u0 - 0.4, u1 + 0.4, y1, y1 + 0.45), (u0 - 0.4, u1 + 0.4, y0 - 0.45, y0), (u0 - 0.4, u0, y0, y1), (u1, u1 + 0.4, y0, y1)):
            B(m, TRIM, c - 0.02 * sgn, b0, a0, c + 0.2 * sgn, b1, a1, bev=0.0, M=M)

def porch(m, mid, zf, sgn, M=None):
    """a small roof over the front door on two posts"""
    z_out = zf + sgn * 4.0
    kw = dict(M=M) if M is not None else {}
    B(m, TRIM, mid - 4.0, 9.6, min(zf, z_out), mid + 4.0, 10.3, max(zf, z_out), bev=0.2, **kw)
    B(m, ROOF2, mid - 4.3, 10.3, min(zf, z_out) - 0.2, mid + 4.3, 10.8, max(zf, z_out) + 0.2, bev=0.15, **kw)
    for dx in (-3.5, 3.5):
        if M is None: cyl(m, TRIM, mid + dx, 0, zf + sgn * 3.5, 0.3, 9.6, segs=8, bev=0.05)
        else: B(m, TRIM, mid + dx - 0.3, 0, zf + sgn * 3.5 - 0.3, mid + dx + 0.3, 9.6, zf + sgn * 3.5 + 0.3, bev=0.05, M=M)

def house_enterable_look(h, col):
    x0, z0, x1, z1, fr, gs, ss, en = h
    m, mi = 'sb_house', 'sb_inside'
    inside = lambda b: b[0] >= x0 - 0.01 and b[3] <= x1 + 0.01 and b[2] >= z0 - 0.01 and b[5] <= z1 + 0.01 and b[4] <= L.WALLTOP + 0.01
    for b in L.SOLID:
        if not inside(b): continue
        if b[6] == 'house': B(m, col, b[0], b[1], b[2], b[3], b[4], b[5], bev=0.0)
        elif b[6] == 'floor':
            B(mi, FLOORW, b[0], b[1], b[2], b[3], b[4], b[5], bev=0.0)
        elif b[6] == 'step':
            B(mi, STEPW, b[0], b[1], b[2], b[3], b[4] - 0.25, b[5], bev=0.0)
            B(mi, TRIM, b[0], b[4] - 0.25, b[2], b[3], b[4], b[5], bev=0.0)
    # trims: base and eaves band; the ceiling upstairs
    B(m, TRIM, x0 - 0.2, L.WALLTOP - 1.0, z0 - 0.2, x1 + 0.2, L.WALLTOP, z1 + 0.2, bev=0.0)
    B(mi, CEIL, x0 + L.T, L.WALLTOP - 0.4, z0 + L.T, x1 - L.T, L.WALLTOP - 0.02, z1 - L.T, bev=0.0)
    # door and window frames round every opening of this house; the front door's leaf stands open against the wall
    for o in L.OPENS:
        if not (o[0] >= x0 - 0.01 and o[3] <= x1 + 0.01 and o[2] >= z0 - 0.01 and o[5] <= z1 + 0.01): continue
        ox0, oy0, oz0, ox1, oy1, oz1, kind = o
        thin_z = (oz1 - oz0) < (ox1 - ox0)
        e = 0.2
        if thin_z:
            parts = [(ox0 - 0.5, oy1, ox1 + 0.5, oy1 + 0.5), (ox0 - 0.5, oy0, ox0, oy1), (ox1, oy0, ox1 + 0.5, oy1)]
            if kind == 'window': parts.append((ox0 - 0.5, oy0 - 0.5, ox1 + 0.5, oy0))
            for (a0, b0, a1, b1) in parts: B(m, TRIM, a0, b0, oz0 - e, a1, b1, oz1 + e, bev=0.0)
        else:
            parts = [(oz0 - 0.5, oy1, oz1 + 0.5, oy1 + 0.5), (oz0 - 0.5, oy0, oz0, oy1), (oz1, oy0, oz1 + 0.5, oy1)]
            if kind == 'window': parts.append((oz0 - 0.5, oy0 - 0.5, oz1 + 0.5, oy0))
            for (a0, b0, a1, b1) in parts: B(m, TRIM, ox0 - e, b0, a0, ox1 + e, b1, a1, bev=0.0)
    # fake windows on the ground floor's solid stretches (front and back), and upstairs on the plain side
    zf = z1 if fr > 0 else z0
    sgn = 1 if fr > 0 else -1
    mid = (x0 + x1) / 2
    for (zface, sg) in ((zf, sgn), (z0 if fr > 0 else z1, -sgn)):
        for u in (x0 + 5.0, x1 - 5.0):
            window_panel(m, 'x', zface, sg, u - 2.2, u + 2.2, 3.5, 8.0)
    plain = 'x-' if gs == 'x+' else 'x+'
    xface, sg = (x0, -1) if plain == 'x-' else (x1, 1)
    window_panel(m, 'z', xface, sg, (z0 + z1) / 2 - 2.0, (z0 + z1) / 2 + 2.0, 14.5, 19.5)
    # the front door's leaf, open against the inside wall; a porch; the roof; a chimney
    B(m, DOOR, mid + 3.0, 0, zf - sgn * (L.T + 4.4), mid + 3.4, 8.6, zf - sgn * L.T, bev=0.05)
    porch(m, mid, zf, sgn)
    gable(m, ROOF, x0, x1, z0, z1, L.WALLTOP, 9.0)
    gable_ends(m, col, x0, x1, z0, z1, L.WALLTOP, 9.0)
    cx = x0 + (x1 - x0) * 0.75
    B(m, KERB, cx - 1.6, L.WALLTOP + 2, (z0 + z1) / 2 - 4.6, cx + 1.6, L.WALLTOP + 11.5, (z0 + z1) / 2 - 1.4, bev=0.2)
    # a warm light on each floor
    light('point', mid, 8.0, (z0 + z1) / 2, (0, -1, 0), 0.7, 18, 0, 'fff1df')
    light('point', mid, L.UP + 8.0, (z0 + z1) / 2, (0, -1, 0), 0.7, 18, 0, 'fff1df')
    # the stair's side rail (a white handrail along its open side)
    for st in L.STAIRS:
        sx0, sz0, sx1, sz1, ax, d, n = st
        if sx0 >= x0 and sx1 <= x1 and sz0 >= z0 and sz1 <= z1:
            rx = sx1 if ss == 'x-' else sx0
            low = Vector((rx, 3.4, sz1 if d < 0 else sz0)); high = Vector((rx, L.UP + 3.4, sz0 if d < 0 else sz1))
            G.tube(mi, TRIM, [low, high], 0.3, segs=10)
            # (batch 4: "a floating rail") newel posts at its ends, balusters down to each step under it
            posts = [fb(low.x - 0.38, 0.0, low.z - 0.38, low.x + 0.38, low.y + 0.55, low.z + 0.38), fb(high.x - 0.38, L.UP - 0.2, high.z - 0.38, high.x + 0.38, high.y + 0.55, high.z + 0.38),
                     FK.sq_lathe([(0.5, 0.0), (0.5, 0.15), (0.28, 0.4), (0.001, 0.62)], M=Tr(low.x, low.y + 0.5, low.z) @ UP),
                     FK.sq_lathe([(0.5, 0.0), (0.5, 0.15), (0.28, 0.4), (0.001, 0.62)], M=Tr(high.x, high.y + 0.5, high.z) @ UP)]
            for k in range(1, 10):
                p_ = low.lerp(high, k / 10)
                posts.append(fb(p_.x - 0.15, p_.y - 3.2, p_.z - 0.15, p_.x + 0.15, p_.y, p_.z + 0.15))
            fz(mi, TRIM, posts, bevel=0.03, segs=1)

def houses():
    for h in L.HOUSES:
        x0, z0, x1, z1, fr, gs, ss, en = h
        col = siding_for(x0, z0)
        if en: house_enterable_look(h, col)
        else: house_solid_look('sb_house', col, x0, z0, x1, z1, fr)
    for (cx, cz, face, w, dpt) in L.BULB_HOUSES:
        col = siding_for(cx, cz)
        house_solid_look('sb_house', col, -w / 2, -dpt / 2, w / 2, dpt / 2, +1, M=M_bulb(cx, cz, face))
    for (x0, z0, x1, z1, fr) in L.GARAGES:
        m = 'sb_house'
        col = siding_for(x0 - 26.0, z0 if fr < 0 else z0 - 6.0)
        B(m, col, x0, 0, z0, x1, L.GROOF - 0.25, z1, bev=0.15)
        B(m, GROOFC, x0, L.GROOF - 0.25, z0, x1, L.GROOF, z1, bev=0.0)
        zf = z1 if fr > 0 else z0
        sgn = 1 if fr > 0 else -1
        B(m, col, x0, L.GROOF, (zf - 0.8) if fr > 0 else zf, x1, L.GROOF + 2.2, zf if fr > 0 else zf + 0.8, bev=0.1)
        B(m, TRIM, x0 - 0.1, L.GROOF + 2.0, (zf - 0.9) if fr > 0 else zf - 0.1, x1 + 0.1, L.GROOF + 2.4, (zf + 0.1) if fr > 0 else zf + 0.9, bev=0.05)
        # the garage door: a panel with horizontal grooves, a frame
        B(m, GDOOR, x0 + 1.2, 0.2, zf - 0.05 * sgn, x1 - 1.2, 8.6, zf + 0.12 * sgn, bev=0.05)
        for k in range(1, 5):
            y = 0.2 + k * 8.4 / 5
            B(m, KERB, x0 + 1.4, y - 0.08, zf + 0.1 * sgn, x1 - 1.4, y + 0.08, zf + 0.18 * sgn, bev=0.0)
        B(m, TRIM, x0 + 0.6, 8.6, zf - 0.02 * sgn, x1 - 0.6, 9.2, zf + 0.22 * sgn, bev=0.0)
    # the outside stair up to the north garages' roofs: wooden steps
    for st in L.STAIRS:
        sx0, sz0, sx1, sz1, ax, d, n = st
        if n == int(L.GROOF):
            for b in L.SOLID:
                if b[6] == 'step' and b[0] >= sx0 - 0.01 and b[3] <= sx1 + 0.01 and b[2] >= sz0 - 0.01 and b[5] <= sz1 + 0.01:
                    B('sb_yard', WOOD2, b[0], b[1], b[2], b[3], b[4] - 0.3, b[5], bev=0.0)
                    B('sb_yard', WOOD, b[0], b[4] - 0.3, b[2], b[3], b[4], b[5], bev=0.05)

# ================================================================ fences, hedges, garden walls
POSTS_DONE = []
def fences():
    m = 'sb_fence'
    for (x0, z0, x1, z1) in L.FENCES:
        along_x = (x1 - x0) > (z1 - z0)
        a0, a1 = (x0, x1) if along_x else (z0, z1)
        c = (z0 + z1) / 2 if along_x else (x0 + x1) / 2
        for y in (0.9, 2.4):        # two rails
            if along_x: B(m, FENCEC, a0, y, c - 0.12, a1, y + 0.35, c + 0.12, bev=0.0)
            else: B(m, FENCEC, c - 0.12, y, a0, c + 0.12, y + 0.35, a1, bev=0.0)
        n = max(2, int((a1 - a0) / 0.95))
        pk = []
        for i in range(n):          # (critic r1: "flat-thin pickets"): a pointed picket with some depth
            u = a0 + (a1 - a0) * (i + 0.5) / n
            out_ = [(u - 0.24, 0.0), (u + 0.24, 0.0), (u + 0.24, L.FENCE - 0.35), (u, L.FENCE + 0.05), (u - 0.24, L.FENCE - 0.35)]
            if along_x: pk.append(prism_z(out_, c - 0.13, c + 0.13))
            else: pk.append(prism_x([(p[0], p[1]) for p in out_], c - 0.13, c + 0.13))
        fall(m, FENCEC, pk)
        for u in (a0, a1):          # posts at the ends (gate posts); (critic r1: "doubled at junctions") one per spot
            px, pz = (u, c) if along_x else (c, u)
            if any(abs(px - q[0]) < 0.7 and abs(pz - q[1]) < 0.7 for q in POSTS_DONE): continue
            POSTS_DONE.append((px, pz))
            fz(m, FENCEC, [fb(px - 0.32, 0, pz - 0.32, px + 0.32, L.FENCE + 0.3, pz + 0.32),
                           FK.sq_lathe([(0.42, 0.0), (0.42, 0.18), (0.26, 0.42), (0.001, 0.62)], M=Tr(px, L.FENCE + 0.28, pz) @ UP)], bevel=0.05, segs=1)
    # the tall board walls closing the gaps between the cul-de-sac's houses
    for r in L.ROT:
        if r[7] == 'fence':
            Bc(m, FENCEC, r[0], r[1], r[2], r[3], r[4], r[5], bev=0.1, yaw=math.radians(r[6]))
    mh = 'sb_hedge'
    # (batch 4: "holes at the hedges' joints": each box bevelled on its own) the hedges that meet are ONE body, each
    # piece run a little into its neighbour, no two sharing a face
    def in_set(b):     # (critic r1: "raised planters with black tops": street_sets drew these hedges again, tops level: z-fighting)
        return any(min(s[0], s[2]) - 0.1 <= b[0] and b[3] <= max(s[0], s[2]) + 0.1 and s[1] - 0.1 <= b[2] and b[5] <= s[3] + 0.1 for s in L.STREETSETS)
    # (12 Dec 2026: the eight low front hedges, 8 or 6 x 3 x 1.2, are the Grove kit's boxwood in Studio now, GroveKit's
    # suburb list: SUBURB_GROVE=1 leaves their look out of the kit; their hit boxes stay the layout's)
    def grove_swap(b):
        return os.environ.get('SUBURB_GROVE') == '1' and abs(b[4] - b[1] - 3.0) < 0.01 and min(b[3] - b[0], b[5] - b[2]) < 1.3 and max(b[3] - b[0], b[5] - b[2]) in (6.0, 8.0)
    hs = [list(b[:6]) for b in L.SOLID if b[6] == 'hedge' and not in_set(b) and not grove_swap(b)]
    for h_ in hs: h_[4] = min(h_[4], 12.0 if h_[4] > 20 else h_[4])
    def touch(a, b, e=0.3):
        return a[0] - e <= b[3] and b[0] - e <= a[3] and a[2] - e <= b[5] and b[2] - e <= a[5]
    grp = list(range(len(hs)))
    def root(i):
        while grp[i] != i: i = grp[i]
        return i
    for i in range(len(hs)):
        for j in range(i + 1, len(hs)):
            if touch(hs[i], hs[j]): grp[root(i)] = root(j)
    groups = {}
    for i in range(len(hs)): groups.setdefault(root(i), []).append(i)
    for g in groups.values():
        parts = []
        for n_, i in enumerate(g):
            x0, y0, z0, x1, y1, z1 = hs[i]
            e, d = 0.25 + 0.03 * n_, 0.02 * n_
            if (x1 - x0) >= (z1 - z0): parts.append(fb(x0 - e, y0, z0 - d, x1 + e, y1 - 0.013 * n_, z1 + d))
            else: parts.append(fb(x0 - d, y0, z0 - e, x1 + d, y1 - 0.013 * n_, z1 + e))
        # (the owner's foliage rule, 27 Nov 2026: leaf cards, not lumps) the fused body as a dark core, leaf cards over it
        K.put(mh, 'plastic', OP.CORE, FK.fuse('plastic', OP.CORE, parts, bevel=0.7, segs=2, emit=False))
        rr_ = random.Random(len(g) * 31 + int(abs(hs[g[0]][0]) * 3 + abs(hs[g[0]][2])))
        pts_ = []
        for i in g:
            x0_, y0_, z0_, x1_, y1_, z1_ = hs[i]
            pts_ += OP.box_skin_points(x0_ - 0.05, y0_, z0_ - 0.05, x1_ + 0.05, y1_ + 0.02, z1_ + 0.05, 0.5, rr_, bottom_y=y0_ + 0.4)   # (critic r4/r5: too sparse; the cards sat inside the core's faces: now on them)
        OP.leaf_cards(mh, pts_, seed=len(g) + int(abs(hs[g[0]][0])), size=(2.0, 3.2), lift=(0.05, 0.35))

# ================================================================ trees, cars, lamps, yard things
def trees():
    for (cx, cz, r, y0, y1, mm) in L.ROUNDS:
        if mm != 'tree' or (abs(cx) < 1 and abs(cz + 91.5) < 1): continue     # (the tree house's own tree: tree_house())
        m = 'sb_tree'
        h = 15.0 if r < 1.8 else 13.0
        big = 7.0 if r < 1.8 else 10.0
        OP.leaf_tree(m, m, cx, cz, r, h + 4, big, TRUNK, seed=int(abs(cx) * 7 + abs(cz) * 3))     # (the owner's foliage rule: leaf cards)

BRICK, BIN1, BIN2, MAILC, MAILD = 'b3a596', '4f5b54', '676b70', 'cfccc4', 'a9a69f'
def street_sets():
    """where the cars were (the owner: "remove the cars on suburb"): garden walls with clipped hedges in front of the
    spawns; along the kerbs a brick planter with a hedge, a mailbox cluster and two wheelie bins"""
    for (x0, z0, x1, z1, kind) in L.STREETSETS:
        if kind == 'wall':
            m = 'sb_hedge'
            B('sb_yard', COPING, x0 - 0.1, 0, z0 - 0.1, x1 + 0.1, 0.6, z1 + 0.1, bev=0.15)
            OP.leaf_hedge(m, x0 + 0.1, 0.45, z0 + 0.1, x1 - 0.1, 5.38, z1 - 0.1, seed=int(abs(x0) * 3 + abs(z0)), bevel=0.9)   # (drawn once: fences() leaves it)
            xs = x1 if abs(x1) < abs(x0) else x0                     # (the wall on its street side)
            B('sb_yard', BRICK, min(xs, xs + (0.9 if xs == x0 else -0.9)), 0, z0, max(xs, xs + (0.9 if xs == x0 else -0.9)), 3.0, z1, bev=0.2)
            B('sb_yard', COPING, min(xs, xs + (0.9 if xs == x0 else -0.9)) - 0.1, 3.0, z0 - 0.1, max(xs, xs + (0.9 if xs == x0 else -0.9)) + 0.1, 3.35, z1 + 0.1, bev=0.1)
        else:
            a, b = (x0, x1) if abs(x0) > abs(x1) else (x1, x0)
            sg = 1.0 if b > a else -1.0
            u = lambda t: a + sg * t
            lo, hi = lambda p, q: min(p, q), lambda p, q: max(p, q)
            # the planter: brick, a coping, a clipped hedge on it
            # (critic r1: "the hedge block sits on the rim, two stacked boxes") ONE brick planter with its coping, hollow, the
            # hedge growing up out of it
            pa, pb = lo(u(0), u(7)), hi(u(0), u(7))
            fcarve('sb_yard', BRICK, [fb(pa, 0, z0, pb, 2.2, z1)], [], bevel=0.15, segs=2, cuts1=[fb(pa + 0.45, 1.2, z0 + 0.45, pb - 0.45, 3.0, z1 - 0.45)])
            fcarve('sb_yard', COPING, [fb(pa - 0.12, 2.17, z0 - 0.12, pb + 0.12, 2.5, z1 + 0.12)], [], bevel=0.08, segs=1, cuts1=[fb(pa + 0.5, 1.9, z0 + 0.5, pb - 0.5, 3.0, z1 - 0.5)])
            OP.leaf_hedge('sb_hedge', pa + 0.58, 1.6, z0 + 0.58, pb - 0.58, 5.38, z1 - 0.58, seed=int(abs(pa) * 3 + abs(z0)), bevel=0.8, bottom_y=2.4)
            # the mailbox cluster: a pale metal cabinet on a short plinth, door panels (no writing)
            B('sb_yard', MAILD, lo(u(7.4), u(9.0)), 0, z0 + 1.6, hi(u(7.4), u(9.0)), 0.6, z1 - 1.6, bev=0.1)
            B('sb_yard', MAILC, lo(u(7.2), u(9.2)), 0.6, z0 + 1.2, hi(u(7.2), u(9.2)), 5.0, z1 - 1.2, bev=0.25)
            for k in range(3):
                zz0 = z0 + 1.6 + k * (z1 - z0 - 3.2) / 3
                for yy in (1.4, 2.9):
                    face = hi(u(7.2), u(9.2)) if sg > 0 else lo(u(7.2), u(9.2))
                    xx0, xx1 = face - 0.05, face + 0.04
                    B('sb_yard', MAILD, lo(xx0, xx1), yy, zz0 + 0.12, hi(xx0, xx1), yy + 1.2, zz0 + (z1 - z0 - 3.2) / 3 - 0.12, bev=0.0)
            # two wheelie bins side by side, lids and small wheels
            for k, col in enumerate((BIN1, BIN2)):          # (batch 4: "a wheelie bin, two boxes") ONE tapered body with its lid lip
                za, zb = (z0 + 0.6, (z0 + z1) / 2 - 0.1) if k == 0 else ((z0 + z1) / 2 + 0.1, z1 - 0.6)
                xa, xb = lo(u(9.5), u(11.9)), hi(u(9.5), u(11.9))
                zc_, hz_ = (za + zb) / 2, (zb - za) / 2
                bmb = bmesh.new()
                lo_r = [bmb.verts.new(v) for v in ((xa + 0.15, 0.4, zc_ - hz_ + 0.15), (xb - 0.15, 0.4, zc_ - hz_ + 0.15), (xb - 0.15, 0.4, zc_ + hz_ - 0.15), (xa + 0.15, 0.4, zc_ + hz_ - 0.15))]
                hi_r = [bmb.verts.new(v) for v in ((xa, 3.8, zc_ - hz_), (xb, 3.8, zc_ - hz_), (xb, 3.8, zc_ + hz_), (xa, 3.8, zc_ + hz_))]
                bmb.faces.new(lo_r[::-1]); bmb.faces.new(hi_r)
                for i_ in range(4):
                    j_ = (i_ + 1) % 4
                    bmb.faces.new((lo_r[i_], lo_r[j_], hi_r[j_], hi_r[i_]))
                body = FK.bm_solid(bmb)
                fz('sb_yard', col, [body, fb(xa - 0.08, 3.72, za - 0.08, xb + 0.08, 4.15, zb + 0.08)], bevel=0.12, segs=2)
                back = u(11.9)
                fz('sb_yard', '3a3c40', [frod((back + sg * 0.15, 3.6, za + 0.2), (back + sg * 0.15, 3.6, zb - 0.2), 0.12, segs=8),
                                         FK.cyl(0.45, za + 0.05, za + 0.35, segs=14, x=back - sg * 0.2, y=0.45), FK.cyl(0.45, zb - 0.35, zb - 0.05, segs=14, x=back - sg * 0.2, y=0.45),
                                         frod((back - sg * 0.2, 0.45, za + 0.1), (back - sg * 0.2, 0.45, zb - 0.1), 0.1, segs=8)], bevel=0.03, segs=1)

def cars_removed():
    m = 'sb_car'
    for i, (x0, z0, x1, z1) in enumerate(L.CARS):
        col = CARS[(int(abs(x0)) // 7 + int(abs(z0)) // 5) % len(CARS)]
        along_x = (x1 - x0) > (z1 - z0)
        B(m, col, x0, 0.9, z0, x1, 3.6, z1, bev=1.0)
        if along_x:
            B(m, col, x0 + 2.4, 3.4, z0 + 0.4, x1 - 3.4, 5.4, z1 - 0.4, bev=0.8)
            B(m, CARGLASS, x0 + 2.8, 3.7, z0 + 0.3, x1 - 3.8, 5.0, z1 - 0.3, bev=0.3)
            for xx in (x0 + 2.4, x1 - 2.4):
                for zz in (z0 + 0.35, z1 - 0.35):
                    cylz(m, TYRE, zz - 0.55, zz + 0.55, xx, 1.25, 1.25, segs=14, bev=0.1)
        else:
            B(m, col, x0 + 0.4, 3.4, z0 + 2.4, x1 - 0.4, 5.4, z1 - 3.4, bev=0.8)
            B(m, CARGLASS, x0 + 0.3, 3.7, z0 + 2.8, x1 - 0.3, 5.0, z1 - 3.8, bev=0.3)
            for zz in (z0 + 2.4, z1 - 2.4):
                for xx in (x0 + 0.35, x1 - 0.35):
                    cylx(m, TYRE, xx - 0.55, xx + 0.55, 1.25, zz, 1.25, segs=14, bev=0.1)

def lamps():
    m = 'sb_lamp'
    for (cx, cz, r, y0, y1, mm) in L.ROUNDS:
        if mm == 'rail' and y1 > 10:
            out = -1.0 if cz > 0 else 1.0
            # (critic r1: "a pencil-thin arm, a bare globe, no base") ONE lamp: a stepped foot, a tapering pole, an arm curving
            # out to a hood over the globe
            arm = [Vector((cx, y1 - 1.6 + 1.3 * math.sin(math.pi / 2 * k / 6), cz + out * 2.6 * (1 - math.cos(math.pi / 2 * k / 6)))) for k in range(7)]
            fz(m, LAMPC, [flathe([(0.0, 0.0), (0.85, 0.0), (0.85, 0.5), (0.55, 0.9), (0.42, 2.2), (0.3, y1 - 0.2), (0.0, y1 - 0.2)], cx, 0, cz, segs=14)] +
                         [frod(tuple(a_), tuple(b_), 0.17, segs=8) for a_, b_ in zip(arm, arm[1:])] +
                         [flathe([(0.0, -0.1), (0.95, -0.1), (0.9, 0.08), (0.35, 0.5), (0.0, 0.62)], cx, y1 - 0.35, cz + out * 2.6, segs=14)], bevel=0.0)
            sphere('sb_glow', LAMPG, cx, y1 - 0.85, cz + out * 2.6, 0.62, segs=12, rings_=6, kind='neon')
            light('point', cx, y1 - 1.5, cz + out * 2.6, (0, -1, 0), 0.7, 24, 0, 'ffe2c4')

def yards():
    m = 'sb_yard'
    # pools: coping, tiled walls and floor
    for (x0, z0, x1, z1) in L.POOLS:
        for (a0, c0, a1, c1) in ((x0 - 1.2, z0 - 1.2, x1 + 1.2, z0), (x0 - 1.2, z1, x1 + 1.2, z1 + 1.2), (x0 - 1.2, z0, x0, z1), (x1, z0, x1 + 1.2, z1)):
            B(m, COPING, a0, -0.6, c0, a1, 0.12, c1, bev=0.15)
        B(m, POOLT, x0, -6.6, z0, x1, -6.0, z1, bev=0.0)
        for (a0, c0, a1, c1) in ((x0, z0, x1, z0 + 0.3), (x0, z1 - 0.3, x1, z1), (x0, z0, x0 + 0.3, z1), (x1 - 0.3, z0, x1, z1)):
            B(m, POOLT, a0, -6.0, c0, a1, -0.6, c1, bev=0.0)
        # a ladder out
        xm = x1 - 3.0                  # (critic r1: "hairline ladder rails") two rails along the wall, each bending out over the coping
        lad = []
        for dx in (-0.9, 0.9):
            path_ = [Vector((xm + dx, -5.0, z0 + 0.75)), Vector((xm + dx, 1.3, z0 + 0.75))] + \
                    [Vector((xm + dx, 1.3 + 0.9 * math.sin(math.pi * k / 6), z0 + 0.75 - 1.6 * (1 - math.cos(math.pi * k / 6)) / 2)) for k in range(1, 7)] + \
                    [Vector((xm + dx, 0.12, z0 - 0.85))]
            lad += [frod(tuple(a_), tuple(b_), 0.17, segs=10) for a_, b_ in zip(path_, path_[1:])]
        for yy in (-4.2, -3.0, -1.8):
            lad.append(fb(xm - 0.9, yy - 0.08, z0 + 0.55, xm + 0.9, yy + 0.08, z0 + 1.05))
        fz(m, LAMPC, lad, bevel=0.0)
    # trampolines (the pads): a dark mat in a teal frame on short legs
    for p in L.PADS:
        x0, y0, z0, x1, y1, z1 = p[:6]
        cx, cz, r = (x0 + x1) / 2, (z0 + z1) / 2, min(x1 - x0, z1 - z0) / 2 + 0.4
        G.tube('sb_tramp', TRAMP, [Vector((cx + r * math.cos(t), y1 - 0.1, cz + r * math.sin(t))) for t in (2 * math.pi * k / 28 for k in range(28))], 0.35, segs=8, closed=True)
        lathe('sb_tramp', TRAMPMAT, [(0, y1 - 0.3), (r - 0.2, y1 - 0.3), (r - 0.2, y1 - 0.1), (0, y1 - 0.1)], cx, 0, cz, segs=28)
        legs = []
        for k in range(4):           # (critic r1: "stubby legs") four bent W legs, each two uprights and a foot along the ground
            t = 2 * math.pi * k / 4 + math.pi / 4
            for dt in (-0.22, 0.22):
                legs.append(frod((cx + r * math.cos(t + dt), y1 - 0.1, cz + r * math.sin(t + dt)), (cx + (r + 0.25) * math.cos(t + dt * 0.6), y0 + 0.18, cz + (r + 0.25) * math.sin(t + dt * 0.6)), 0.17, segs=8))
            legs.append(frod((cx + (r + 0.25) * math.cos(t - 0.15), y0 + 0.18, cz + (r + 0.25) * math.sin(t - 0.15)), (cx + (r + 0.25) * math.cos(t + 0.15), y0 + 0.18, cz + (r + 0.25) * math.sin(t + 0.15)), 0.18, segs=8))
        fz('sb_tramp', TRAMP, legs, bevel=0.0)
    # cover pieces: planters, loungers, barbecues, the hot tub
    for b in L.SOLID:
        if b[6] == 'cover' and b[1] >= 0:
            if abs(b[0] + b[3]) < 30 and abs(b[2] + b[5]) < 20 and b[4] <= 2.1: continue     # (the green's benches: green())
            x0, y0, z0, x1, y1, z1 = b[:6]
            if b[4] <= 1.3:      # (batch 4: "a white lawn slab") a sandpit: ONE timber frame, sand in it, a bucket
                fcarve(m, WOOD, [fb(x0, 0.0, z0, x1, y1, z1)], [], bevel=0.12, segs=2, cuts1=[fb(x0 + 0.5, 0.35, z0 + 0.5, x1 - 0.5, y1 + 1, z1 - 0.5)])
                fall(m, 'd8c8a4', [fb(x0 + 0.52, 0.3, z0 + 0.52, x1 - 0.52, y1 - 0.3, z1 - 0.52)])
                fz(m, DOOR, [flathe([(0.0, 0.0), (0.4, 0.0), (0.55, 0.75), (0.0, 0.75)], x0 + 1.6, y1 - 0.3, z0 + 1.6, segs=14)], bevel=0.0)
            elif (x1 - x0) < 3.5 and (z1 - z0) < 3.5:     # (batch 4) a brick barbecue: ONE brick body, its fire opening, a grill and a hood
                fcarve(m, '9a7f6c', [fb(x0, 0.0, z0, x1, y1 - 0.9, z1)], [fb(x0 + 0.5, 0.6, z0 - 1, x1 - 0.5, y1 - 1.6, z0 + 0.4)], bevel=0.15, segs=2)
                fz(m, BBQ, [fb(x0 + 0.2, y1 - 0.95, z0 + 0.2, x1 - 0.2, y1 - 0.75, z1 - 0.2), fb(x0 + 0.3, y1 - 0.75, z0 + 1.2, x1 - 0.3, y1, z1 - 0.3)], bevel=0.12, segs=2)
                fall(m, COPING, [fb(x0 - 0.12, y1 - 0.92, z0 - 0.12, x1 + 0.12, y1 - 0.85, z1 + 0.12)])
            elif (y1 - y0) >= 3.8:                        # a utility cabinet: ONE body on a plinth, louvres and doors set in
                if (z1 - z0) >= (x1 - x0):                # (the doors on its long faces)
                    cuts = [fb(x0 - 1, 1.0, z0 + 0.3, x0 + 0.2, y1 - 0.8, z1 - 0.3), fb(x1 - 0.2, 1.0, z0 + 0.3, x1 + 1, y1 - 0.8, z1 - 0.3)]
                    doors = [fb(x0 + 0.18, 1.05, z0 + 0.35, x0 + 0.22, y1 - 0.85, z1 - 0.35), fb(x1 - 0.22, 1.05, z0 + 0.35, x1 - 0.18, y1 - 0.85, z1 - 0.35)]
                    seams = [fb(x0 - 1, 1.0, (z0 + z1) / 2 - 0.05, x0 + 0.26, y1 - 0.8, (z0 + z1) / 2 + 0.05), fb(x1 - 0.26, 1.0, (z0 + z1) / 2 - 0.05, x1 + 1, y1 - 0.8, (z0 + z1) / 2 + 0.05)]
                else:
                    cuts = [fb(x0 + 0.3, 1.0, z0 - 1, x1 - 0.3, y1 - 0.8, z0 + 0.2), fb(x0 + 0.3, 1.0, z1 - 0.2, x1 - 0.3, y1 - 0.8, z1 + 1)]
                    doors = [fb(x0 + 0.35, 1.05, z0 + 0.18, x1 - 0.35, y1 - 0.85, z0 + 0.22), fb(x0 + 0.35, 1.05, z1 - 0.22, x1 - 0.35, y1 - 0.85, z1 - 0.18)]
                    seams = []
                fcarve(m, '8f978c', [fb(x0, 0.5, z0, x1, y1, z1)], cuts, bevel=0.2, segs=2, cut_bevel=0.03)
                fcarve(m, '7e857b', doors, seams, bevel=0.0, cut_bevel=0.01) if seams else fall(m, '7e857b', doors)
                fz(m, KERB, [fb(x0 - 0.2, 0.0, z0 - 0.2, x1 + 0.2, 0.55, z1 + 0.2)], bevel=0.1, segs=2)
            else:                                         # a low garden wall: ONE brick wall, a coping
                fz(m, '9a7f6c', [fb(x0, 0.0, z0, x1, y1 - 0.35, z1)], bevel=0.12, segs=2)
                fz(m, COPING, [fb(x0 - 0.15, y1 - 0.4, z0 - 0.15, x1 + 0.15, y1, z1 + 0.15)], bevel=0.1, segs=2)
    for (cx, cz, r, y0, y1, mm) in L.ROUNDS:
        if mm == 'cover':
            if r > 5.5:     # the turning circle's island (batch 4: "a planter with a black hole for a top"): a kerb ring, a lawn
                            # mound in it, clipped shrubs round its edge, the tree coming out of the grass
                fcarve(m, KERB, [flathe([(0.0, 0.0), (r, 0.0), (r, y1 - 0.3), (r - 0.25, y1), (0.0, y1)], cx, 0, cz, segs=40)], [], bevel=0.0,
                       cuts1=[fcyY(cx, y1 - 0.6, cz, r - 0.6, 2.0, segs=40)])
                fz(m, LAWN, [flathe([(0.0, y1 + 0.9), (r * 0.5, y1 + 0.6), (r - 0.55, y1 - 0.1), (r - 0.55, y1 - 0.65), (0.0, y1 - 0.65)], cx, 0, cz, segs=40)], bevel=0.0)
                for k in range(7):
                    a = 2 * math.pi * k / 7
                    OP.leaf_crown('sb_hedge', cx + (r - 1.7) * math.cos(a), y1 + 0.35, cz + (r - 1.7) * math.sin(a), 1.05, seed=k + int(abs(cx)))
            else:           # the hot tub (batch 4: "a brown cylinder"): ONE stave tub, iron bands, a rim, water, a step
                fcarve(m, WOOD, [flathe([(0.0, 0.0), (r - 0.1, 0.0), (r, 0.3), (r, y1 - 0.3), (r + 0.15, y1 - 0.2), (r + 0.15, y1), (0.0, y1)], cx, 0, cz, segs=36)],
                       [fb(cx + (r - 0.05) * math.cos(2 * math.pi * k / 24) - 0.06, 0.4, cz + (r - 0.05) * math.sin(2 * math.pi * k / 24) - 0.06,
                           cx + (r + 0.3) * math.cos(2 * math.pi * k / 24) + 0.06, y1 - 0.45, cz + (r + 0.3) * math.sin(2 * math.pi * k / 24) + 0.06) for k in range(24)],
                       bevel=0.0, cut_bevel=0.02, cuts1=[fcyY(cx, y1 - 1.6, cz, r - 0.45, 3.0, segs=36)])
                fall(m, '4a4c50', [FK.lathe_solid([(r - 0.02, 0.0), (r + 0.06, 0.0), (r + 0.06, 0.28), (r - 0.02, 0.28)], segs=36, M=Tr(cx, yy, cz) @ UP) for yy in (0.7, y1 - 1.2)])
                fall(m, POOLT, [fcyY(cx, y1 - 1.0, cz, r - 0.44, 0.08, segs=36)], kind='glass')
                fz(m, WOOD2, [fb(cx - 1.4, 0.0, cz + r - 0.2, cx + 1.4, 1.5, cz + r + 1.1), fb(cx - 1.4, 0.0, cz + r + 0.9, cx + 1.4, 0.8, cz + r + 2.1)], bevel=0.1, segs=2)
    # the shed: plank walls, a door, a pent roof
    for b in L.SOLID:
        if b[6] == 'wood' and b[4] - b[1] >= 9.5 and b[1] == 0:
            # (critic r1: "a plain box with a roof slab laid on, a flat door") ONE plank body rising to a pent roof's slope,
            # boards grooved all round, the door let into its front; the roof one slab with even eaves
            x0, y0, z0, x1, y1, z1 = b[:6]
            xm_ = (x0 + x1) / 2
            body = [prism_x([(z0, 0.0), (z1, 0.0), (z1, y1 + 1.4), (z0, y1 + 0.02)], x0, x1)]          # (one solid: no faces shared in a union)
            cuts = [fb(x0 - 1, yy - 0.06, z0 - 1, x1 + 1, yy + 0.06, z0 + 0.08) for yy in (1.6, 3.2, 4.8, 6.4, 8.0, 9.4)]
            cuts += [fb(x0 - 1, yy - 0.06, z1 - 0.08, x1 + 1, yy + 0.06, z1 + 1) for yy in (1.6, 3.2, 4.8, 6.4, 8.0, 9.4)]
            cuts += [fb(x0 - 1, yy - 0.06, z0 + 0.3, x0 + 0.08, yy + 0.06, z1 - 0.3) for yy in (1.6, 3.2, 4.8, 6.4, 8.0, 9.4)]
            cuts += [fb(x1 - 0.08, yy - 0.06, z0 + 0.3, x1 + 1, yy + 0.06, z1 - 0.3) for yy in (1.6, 3.2, 4.8, 6.4, 8.0, 9.4)]
            cuts.append(fb(xm_ - 2.2, 0.05, z0 - 1, xm_ + 2.2, 7.8, z0 + 0.25))
            fcarve(m, WOOD, body, cuts, bevel=0.15, segs=2, cut_bevel=0.02)
            fcarve(m, WOOD2, [fb(xm_ - 2.0, 0.08, z0 + 0.1, xm_ + 2.0, 7.6, z0 + 0.3)], [fb(xm_ - 0.06, 0.3, z0 - 1, xm_ + 0.06, 7.3, z0 + 0.16)], bevel=0.06, segs=1, cut_bevel=0.01)
            fz(m, ROOF2, [prism_x([(z0 - 0.9, y1 - 0.35), (z1 + 0.9, y1 + 1.4), (z1 + 0.9, y1 + 1.9), (z0 - 0.9, y1 + 0.15)], x0 - 0.7, x1 + 0.7)], bevel=0.12, segs=2)

# ================================================================ the green, the tree house, the play fort
def green():
    m = 'sb_green'
    # (critic r1: "thin columns") ONE white body: the octagonal deck, eight turned columns with a foot and a capital, the
    # ring beam they carry; the roof over it with its fascia; a finial
    col_ = [FK.lathe_solid([(0.0, 0.0), (7.0, 0.0), (7.0, 1.2), (0.0, 1.2)], segs=8, M=Tr(0, 0, 0) @ UP @ Matrix.Rotation(math.pi / 8, 4, 'Z'))]
    for k in range(8):
        a = 2 * math.pi * k / 8 + math.pi / 8
        col_.append(flathe([(0.0, 0.0), (0.82, 0.0), (0.82, 0.45), (0.6, 0.75), (0.55, 8.2), (0.82, 8.6), (0.82, 9.1), (0.0, 9.1)], 6.2 * math.cos(a), 1.15, 6.2 * math.sin(a), segs=12))
    col_.append(FK.lathe_solid([(6.8, 0.0), (7.3, 0.0), (7.3, 0.75), (6.8, 0.75)], segs=8, M=Tr(0, 9.55, 0) @ UP @ Matrix.Rotation(math.pi / 8, 4, 'Z')))
    col_.append(FK.lathe_solid([(5.6, 0.0), (6.1, 0.0), (6.1, 0.75), (5.6, 0.75)], segs=8, M=Tr(0, 9.56, 0) @ UP @ Matrix.Rotation(math.pi / 8, 4, 'Z')))
    fz(m, TRIM, col_, bevel=0.06, segs=1)
    fz(m, ROOF, [FK.lathe_solid([(0.0, 10.25), (8.6, 10.25), (8.6, 10.9), (0.45, 15.45), (0.0, 15.45)], segs=8, M=UP @ Matrix.Rotation(math.pi / 8, 4, 'Z'))], bevel=0.1, segs=1)
    fz(m, TRIM, [flathe([(0.0, 0.0), (0.45, 0.0), (0.3, 0.6), (0.55, 1.0), (0.3, 1.5), (0.0, 1.75)], 0.0, 15.2, 0.0, segs=12)], bevel=0.0)
    for (r0) in ((-13.0, -9.0, -10.0, -3.0), (10.0, 3.0, 13.0, 9.0), (-13.0, 3.0, -10.0, 9.0), (10.0, -9.0, 13.0, -3.0)):
        B(m, WOOD, r0[0], 1.2, r0[1], r0[2], 1.7, r0[3], bev=0.15)
        B(m, WOOD2, r0[0] + 0.3, 0, r0[1] + 0.3, r0[2] - 0.3, 1.2, r0[3] - 0.3, bev=0.1)

def tree_house():
    m = 'sb_treehouse'
    for b in L.SOLID:
        x0, y0, z0, x1, y1, z1, mm = b
        if mm == 'wood' and abs((x0 + x1) / 2) < 10 and z1 <= -82 and y1 >= 13:
            if y1 - y0 <= 1.5:      # the platform: planks over a frame
                B(m, WOOD2, x0, y0, z0, x1, y1 - 0.3, z1, bev=0.1)
                n = int((x1 - x0) / 1.5)
                for i in range(n):
                    B(m, WOOD, x0 + i * (x1 - x0) / n + 0.05, y1 - 0.3, z0, x0 + (i + 1) * (x1 - x0) / n - 0.05, y1, z1, bev=0.04)
            else:                   # the hut
                # (critic r1: "a plain-box hut") ONE plank hut: boards grooved round it, its door and a window let in, gable ends
                cuts = [fb(x0 - 1, yy - 0.06, z0 - 1, x1 + 1, yy + 0.06, z0 + 0.08) for yy in [y0 + 1.4 * k for k in range(1, int((y1 - y0) / 1.4) + 1)]]
                cuts += [fb(x0 - 1, yy - 0.06, z1 - 0.08, x1 + 1, yy + 0.06, z1 + 1) for yy in [y0 + 1.4 * k for k in range(1, int((y1 - y0) / 1.4) + 1)]]
                cuts += [fb(-1.6, y0 + 0.05, z1 - 0.3, 1.6, y0 + 4.9, z1 + 1), fb(x1 - 0.3, y0 + 2.0, (z0 + z1) / 2 - 1.3, x1 + 1, y0 + 4.2, (z0 + z1) / 2 + 1.3)]
                fcarve(m, WOOD, [fb(x0, y0, z0, x1, y1, z1)], cuts, bevel=0.18, segs=2, cut_bevel=0.02)
                fall(m, WOOD2, [fb(-1.45, y0 + 0.08, z1 - 0.25, 1.45, y0 + 4.75, z1 - 0.12)])
                fall(m, '39434d', [fb(x1 - 0.25, y0 + 2.1, (z0 + z1) / 2 - 1.2, x1 - 0.15, y0 + 4.1, (z0 + z1) / 2 + 1.2)])
                gable(m, ROOF2, x0, x1, z0, z1, y1, 3.5, over=0.8)
                gable_ends(m, WOOD, x0, x1, z0, z1, y1, 3.5)
        if mm == 'step' and abs((x0 + x1) / 2) < 3 and z1 <= -60:      # (critic r1: "a row of stakes") the treads; the body below
            fall(m, WOOD, [fb(x0 - 0.05, y1 - 0.3, z0 - 0.1, x1 + 0.05, y1 + 0.04, z1 + 0.02)])
    st = [b[:6] for b in L.SOLID if b[6] == 'step' and abs((b[0] + b[3]) / 2) < 3 and b[5] <= -60]
    if st:                                                     # ONE stepped stair body, its side boards proud of it
        fz(m, WOOD2, [prism_x(stair_profile(st), min(s[0] for s in st) + 0.02, max(s[3] for s in st) - 0.02)], bevel=0.08, segs=1)
        ss_ = sorted(st, key=lambda s: s[4])
        for xs_ in (min(s[0] for s in st) - 0.1, max(s[3] for s in st) + 0.1):     # the steps show from the side: a handrail on posts
            tops = [(xs_, s[4] + 3.2, (s[2] + s[5]) / 2) for s in ss_]
            hr = [frod(tops[0], tops[-1], 0.2, segs=8)]
            for s in ss_[::3] + [ss_[-1]]:
                hr.append(fb(xs_ - 0.2, s[4] - 0.2, (s[2] + s[5]) / 2 - 0.2, xs_ + 0.2, s[4] + 3.25, (s[2] + s[5]) / 2 + 0.2))
            fz(m, WOOD, hr, bevel=0.04, segs=1)
    # stout posts under the platform with knee braces, rails round it
    pp = []
    for (x, z) in ((-8.5, -99.5), (8.5, -99.5), (-8.5, -83.7), (8.5, -83.7)):
        pp.append(fb(x - 0.55, 0, z - 0.55, x + 0.55, L.TH_Y - 0.95, z + 0.55))
        sx_ = -1 if x > 0 else 1
        pp.append(frod((x, L.TH_Y - 4.5, z), (x + sx_ * 3.0, L.TH_Y - 1.1, z), 0.22, segs=6))
    fz(m, WOOD2, pp, bevel=0.08, segs=1)
    for r in L.ROT:
        if r[7] == 'rail' and abs(r[1] - (L.TH_Y + 1.8)) < 0.1:
            cx, cy, cz, sx, sy, sz = r[:6]
            B(m, WOOD, cx - sx / 2, L.TH_Y + 2.9, cz - sz / 2, cx + sx / 2, L.TH_Y + 3.4, cz + sz / 2, bev=0.08)
            n = max(1, int(max(sx, sz) / 2.2))
            for i in range(n + 1):
                u = i / n
                px = cx - sx / 2 + sx * u if sx > sz else cx
                pz = cz - sz / 2 + sz * u if sz >= sx else cz
                B(m, WOOD2, px - 0.18, L.TH_Y, pz - 0.18, px + 0.18, L.TH_Y + 2.9, pz + 0.18, bev=0.04)
    # the big tree it is built round: a fat trunk through the platform, a crown over it
    cyl(m, TRUNK, 0.0, 0, -91.5, 2.1, 30.0, segs=14, bev=0.3)
    for k in range(5):
        a = 2 * math.pi * k / 5
        OP.leaf_crown(m, 7.0 * math.cos(a), 31.0 + 2 * (k % 2), -91.5 + 7.0 * math.sin(a), 7.0, seed=600 + k)
    OP.leaf_crown(m, 0.0, 36.0, -91.5, 8.5, seed=610)

def play_fort():
    m = 'sb_fort'
    for b in L.SOLID:
        x0, y0, z0, x1, y1, z1, mm = b
        if mm == 'wood' and abs((x0 + x1) / 2) < 8 and z0 >= 78 and y1 <= L.PF_Y + 3.5 and y1 >= 2:
            if y1 - y0 < 2:          # (critic r2 7: "plain unplanked boxes") the deck: planks let in, a fascia joist round it
                fcarve(m, WOOD, [fb(x0, y0, z0, x1, y1, z1)], [fb(xx - 0.06, y1 - 0.08, z0 - 1, xx + 0.06, y1 + 1, z1 + 1) for xx in [x0 + 1.15 * k for k in range(1, int((x1 - x0) / 1.15))]] +
                       [fb(x0 - 1, y0 + 0.45, z0 - 1, x1 + 1, y0 + 0.55, z0 + 0.06), fb(x0 - 1, y0 + 0.45, z1 - 0.06, x1 + 1, y0 + 0.55, z1 + 1),
                        fb(x0 - 1, y0 + 0.45, z0 + 0.2, x0 + 0.06, y0 + 0.55, z1 - 0.2), fb(x1 - 0.06, y0 + 0.45, z0 + 0.2, x1 + 1, y0 + 0.55, z1 - 0.2)], bevel=0.08, segs=1, cut_bevel=0.01)
            else:                    # the box on the deck: a toy chest, boards, corner posts, a lid with its lip
                fcarve(m, WOOD2, [fb(x0, y0, z0, x1, y1 - 0.45, z1)], [fb(x0 - 1, yy - 0.05, z0 - 1, x1 + 1, yy + 0.05, z0 + 0.06) for yy in (y0 + 0.85, y0 + 1.7)] +
                       [fb(x0 - 1, yy - 0.05, z1 - 0.06, x1 + 1, yy + 0.05, z1 + 1) for yy in (y0 + 0.85, y0 + 1.7)], bevel=0.1, segs=1, cut_bevel=0.01)
                fz(m, WOOD, [fb(x0 - 0.12, y1 - 0.5, z0 - 0.12, x1 + 0.12, y1, z1 + 0.12)] + [fb(xx - 0.2, y0, zz - 0.2, xx + 0.2, y1 - 0.4, zz + 0.2) for xx in (x0, x1) for zz in (z0, z1)], bevel=0.08, segs=1)
        if mm == 'step' and abs((x0 + x1) / 2) < 3 and z0 >= 90:
            fall(m, WOOD, [fb(x0 - 0.05, y1 - 0.3, z0 - 0.02, x1 + 0.05, y1 + 0.04, z1 + 0.1)])
    fz(m, WOOD2, [fb(cx - 0.5, 0, cz - 0.5, cx + 0.5, L.PF_Y + 6.05, cz + 0.5) for (cx, cz, r, y0, y1, mm) in L.ROUNDS if mm == 'wood' and r < 1 and cz > 70], bevel=0.08, segs=1)   # (critic r1: "thin posts")
    st = [b[:6] for b in L.SOLID if b[6] == 'step' and abs((b[0] + b[3]) / 2) < 3 and b[2] >= 90]
    if st: fz(m, WOOD2, [prism_x(stair_profile(st), min(s[0] for s in st) + 0.02, max(s[3] for s in st) - 0.02)], bevel=0.08, segs=1)
    # a canopy roof on the posts, rails, and a slide down its north side
    B(m, ROOF2, -7.6, L.PF_Y + 6.0, 79.4, 7.6, L.PF_Y + 6.5, 92.6, bev=0.2)
    for r in L.ROT:
        if r[7] == 'rail' and abs(r[1] - (L.PF_Y + 1.25)) < 0.1:
            cx, cy, cz, sx, sy, sz = r[:6]
            B(m, WOOD, cx - sx / 2, L.PF_Y + 2.1, cz - sz / 2, cx + sx / 2, L.PF_Y + 2.5, cz + sz / 2, bev=0.08)
    # (critic r1: "a flat slide strip") ONE chute: the bed and its two side walls running down with it, a lip at the foot
    bed = [(80.0, L.PF_Y - 0.6), (80.0, L.PF_Y), (70.0, 1.2), (67.0, 0.6), (67.0, 0.0), (70.0, 0.6)]
    wall = [(80.2, L.PF_Y - 0.6), (80.2, L.PF_Y + 0.9), (70.0, 2.1), (66.8, 1.4), (66.8, 0.0), (70.0, 0.6)]
    fz(m, TRAMP, [prism_x(bed, -1.5, 1.5), prism_x(wall, -1.82, -1.42), prism_x(wall, 1.42, 1.82)], bevel=0.1, segs=2)
    # (critic r2 7: "the chute's top end butts into the deck corner") a hood over its top: an arch over the entry, side cheeks
    arch = [(-1.82, L.PF_Y - 0.1), (1.82, L.PF_Y - 0.1), (1.82, L.PF_Y + 1.6)] + [(1.82 * math.cos(math.pi * k / 8), L.PF_Y + 1.6 + 1.0 * math.sin(math.pi * k / 8)) for k in range(1, 8)] + [(-1.82, L.PF_Y + 1.6)]
    inner = [(-1.42, L.PF_Y - 0.5), (1.42, L.PF_Y - 0.5), (1.42, L.PF_Y + 1.6)] + [(1.42 * math.cos(math.pi * k / 8), L.PF_Y + 1.6 + 0.7 * math.sin(math.pi * k / 8)) for k in range(1, 8)] + [(-1.42, L.PF_Y + 1.6)]
    fcarve(m, TRAMP, [prism_z(arch, 79.3, 80.4)], [prism_z(inner, 79.0, 80.7)], bevel=0.08, segs=1, cut_bevel=0.03)

# ================================================================ the backdrop round the arena
def edge():
    m = 'sb_edge'
    # rows of house roofs and trees beyond the back hedges, a few beyond the ends
    for zz, sgn in ((-130.0, -1), (130.0, 1)):
        x = -200.0
        while x < 200.0:
            w = 22.0 + 6 * rnd.random()
            col = SIDING[int(rnd.random() * len(SIDING))]
            B(m, col, x, 0, zz - 10, x + w, 18.0, zz + 10, bev=0.3)
            gable(m, ROOF, x, x + w, zz - 10, zz + 10, 18.0, 7.0)
            gable_ends(m, col, x, x + w, zz - 10, zz + 10, 18.0, 7.0)          # (critic r1: "a dark gap under every roof at the gable")
            if rnd.random() < 0.6:
                tx = x + w + 4
                OP.leaf_tree('sb_tree', 'sb_tree', tx, zz - sgn * 14, 1.2, 16.0, 7.5, TRUNK, seed=int(abs(tx) * 5 + abs(zz)))
            x += w + 9.0
    for xx in (-200.0, 200.0):
        for zz in (-80.0, -30.0, 20.0, 70.0):
            OP.leaf_tree('sb_tree', 'sb_tree', xx, zz, 1.3, 18.0, 9.0, TRUNK, seed=int(abs(xx) + abs(zz) * 3))   # (critic r1: "lollipop trees")
    # the ground out to the far hills, and low hills in the haze
    mf = 'sb_far'
    B(mf, '7a8c66', -900, -1.4, -900, 900, -0.8, -112, bev=0.0)
    B(mf, '7a8c66', -900, -1.4, 112, 900, -0.8, 900, bev=0.0)
    B(mf, '7a8c66', -900, -1.4, -112, -176, -0.8, 112, bev=0.0)
    B(mf, '7a8c66', 176, -1.4, -112, 900, -0.8, 112, bev=0.0)
    for k in range(18):
        a = 2 * math.pi * k / 18 + rnd.random() * 0.2
        rr = 520 + 260 * rnd.random()
        blob(mf, '8a9a78' if k % 2 else '7f9070', rr * math.cos(a), -10, rr * math.sin(a) * 0.9, 90 + 60 * rnd.random(), sy=0.35, sub=2)

# ================================================================ build
ground(); houses(); fences(); trees(); street_sets(); lamps(); yards(); green(); tree_house(); play_fort(); edge()
import suburb2_detail; suburb2_detail.dress(L)   # (the detail pass, 18 Nov 2026: fronts, interiors, yards, garages)
# (the hit boxes with the wall box applied: no lid, the walls pushed out, the step: wallbox.py)
solid = [(b[0], b[1], b[2], b[3], b[4], b[5]) + HIT[b[6]] for b in L.HIT_SOLID]
rotb = [(r[0], r[1], r[2], r[3], r[4], r[5], r[6]) + HIT[r[7]] + (r[8],) for r in L.HIT_ROT]
INFO.update(L.WALLBOX)
# (the buildings solid to the old lid: since 18 Nov 2026 open roofs you can stand on, the kit's own shape and nothing
# above it, measured against this kit: roofs.open_up. the owner: "Suburb we should be able to get on roofs, gut map too!!")
import roofs, json
solid, rotb, _roofs = roofs.open_up(solid, rotb, L.LID, K.PIECES, slide=lambda cx, cz, y0: abs(cx) > 120.0)   # (the houses round the turning circles, over the spawns, shed you)
print('ROOFS', _roofs)
if os.environ.get('ROOF_DUMP'):   # (the roof tops, for tools/roblox/roof_sight.py)
    with open(os.environ['ROOF_DUMP'], 'w') as _f: json.dump(roofs.TOPS, _f)
pads = [tuple(p) for p in L.PADS]
water = [tuple(w) for w in L.WATER]
K.write_layout(LAYOUT, INFO, solid, pads, [tuple(p) for p in L.SPAWNS], L.TEAM, water=water, src='tools/roblox/suburb2_models.py', rot=rotb)
_tri = {}
for (mname, key), items in K.PIECES.items():
    _tri[mname] = _tri.get(mname, 0) + sum(sum(len(f.verts) - 2 for f in bm.faces) for bm, M in items)
print('TRIS BY MODEL', sorted(_tri.items(), key=lambda kv: -kv[1]))
VIEWS = [
    ('over', (-230, 200, 230), (0, 0, 0), 24),
    ('bulb', (-150, 6, 8), (-60, 10, 0), 22),
    ('street', (-80, 6, 0), (40, 12, 0), 22),
    ('house', (-72, 6, -20), (-73, 14, -38), 22),
    ('yards_n', (-100, 8, -70), (0, 8, -88), 22),
    ('yards_s', (-100, 8, 70), (0, 8, 86), 22),
    ('upstairs', (-80, 17, -30), (-74, 14, 0), 22),
]
if PREVIEW and '--no-preview' not in K.FLAGS:
    _orig = K.render_previews
    def _render(folder, views, prefix, **pv):
        for (kind, p, d, b, r, a, col) in K.LIGHTS:
            ld = bpy.data.lights.new('l', 'POINT'); ld.energy = b * r * r * 4.0; ld.shadow_soft_size = 1.0
            ld.color = [int(col[j:j + 2], 16) / 255 for j in (0, 2, 4)]
            ob = bpy.data.objects.new('l', ld); bpy.context.scene.collection.objects.link(ob)
            ob.location = (K.P @ Vector((p[0], p[1], p[2], 1))).xyz
        _orig(folder, views, prefix, **pv)
    K.render_previews = _render
K.finish('suburb2', OUT_DIR, PREVIEW, VIEWS, prefix='suburb2', sky=(0.52, 0.66, 0.84), sun_rot=(52, 0, -140), sun_energy=3.0)
