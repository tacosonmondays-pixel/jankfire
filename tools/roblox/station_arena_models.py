# STATION (18 Nov 2026): the kit for station_layout.py, a new medium arena. (Not station_models.py: that is the 14 Nov
# show-hub lobby kit. This kit's models are "sa_*" and its kit name "station_arena", so nothing clashes with the old
# "st_*" models in JankfireMeshes.) A small-town terminus at golden hour, a train waiting at the platforms. Warm red-brown
# brick with cream stone trim (the waiting rooms, the goods sheds, the station hall), slate-grey roofs, dark green-grey
# painted iron (the canopy posts and their brackets, the footbridge, the gantry), pale platform paving with a darker stone
# coping at the edges (the floor's own tone a step darker, never a painted line), dark ballast with two rails on sleepers
# in the track bed. The train is the one accent: a muted deep green with a cream band. No text, digits, logos or posters
# anywhere (the hall's clock has hands and ticks only).
#
# run: blender -b --factory-startup -P tools/roblox/station_arena_models.py -- <out_dir> [preview_dir] [--no-glb] [--no-preview] [--views=a,b]
#   writes <out_dir>/station_arena.glb and roblox/studio-tools/StationLayout.luau
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector
import arenakit as K
from arenakit import cyl, cylx, cylz, lathe, ring, plate, light, Tr, Ry, I4
import gut_heart as G
import station_layout as L

OUT_DIR = K.ARGS[0] if K.ARGS else os.path.join(K.HERE, 'out_station')
PREVIEW = K.ARGS[1] if len(K.ARGS) > 1 else None
os.makedirs(OUT_DIR, exist_ok=True)
LAYOUT = os.path.normpath(os.path.join(K.HERE, '..', '..', 'roblox', 'studio-tools', 'StationLayout.luau'))
INFO = dict(name='Station', title='STATION', look='station', mapId='station', kit='station_arena',
            about='a new medium arena: a small-town terminus, a train waiting between two platforms',
            origin=(0, 0, -24000), killY=-150, centreX=0, maxTeam=0)
rnd = random.Random(2424)


def B(*a, **k):   # detail pieces: one bevel segment unless asked (half the triangles of two, the same look at play range)
    k.setdefault('segs', 1)
    return K.B(*a, **k)


BRICK, BRICK2, BRICK3 = '9b6a58', '8c5e4e', '84584a'
STONE, STONE2, STONE3 = 'e2d9c4', 'cfc4ad', 'b8ae98'
SLATE, SLATE2 = '6f7276', '62656a'
IRON, IRON2 = '4f5a55', '5d6863'
POSTC = 'b4b9b0'      # the canopy posts and their brackets (4 Dec: lighter, so the open brackets read under the soffit)
PAVE, PAVE2, PLAT, COPE = 'b5b0a6', 'a9a499', 'cfc8b8', 'aaa395'
BALLAST, SLEEPER, RAIL = '6f6c66', '5a4a3c', '8a8f94'
TRAIN, TRAIN2, CREAM, ROOFT, UNDER, UNDER2 = '4f6b5c', '44594d', 'd8cfb8', '7a7d80', '3e4043', '34363a'
GLASS, DARK = '2e3842', '45484d'
WOOD, WOOD2, FLOORW, TILE = 'a8865f', '8a6c4e', 'a58a6a', 'c9bfae'
SEATC, SEATC2, INNER, SOFFIT = '6f7880', '646c74', 'e3dccb', 'd9d4c8'
LEAF, LEAF2, TRUNK = '6f8a5b', '627d50', '76604b'
LAMP = 'fff1df'
HIT = dict(L.MATS)
T = L.T
# ---------------------------------------------------------------- one-piece builders (3 Dec 2026, the batch 4 prop audit; the owner: "can
# they be one piece? it looks ugly when you can tell they're like 3 different pieces, and they're not even aligned correctly")
from onepiece import fz, fcarve, fall, fb, flathe, fcyY, frod, bush, prism_z, prism_x, stair_profile, FK, UP
import onepiece as OP
from mathutils import Matrix
def crate_body(m, x0, y0, z0, x1, y1, z1, col='9c8160', frame=None):
    """ONE plank crate: a frame proud round every face's edge, planks let in, a diagonal brace (critic: "simple boxes")"""
    frame = frame or WOOD2
    cuts = []
    for yy in [y0 + (y1 - y0) * k / 4 for k in range(1, 4)]:
        cuts += [fb(x0 + 0.35, yy - 0.04, z0 - 1, x1 - 0.35, yy + 0.04, z0 + 0.05), fb(x0 + 0.35, yy - 0.04, z1 - 0.05, x1 - 0.35, yy + 0.04, z1 + 1),
                 fb(x0 - 1, yy - 0.04, z0 + 0.35, x0 + 0.05, yy + 0.04, z1 - 0.35), fb(x1 - 0.05, yy - 0.04, z0 + 0.35, x1 + 1, yy + 0.04, z1 - 0.35)]
    fcarve(m, col, [fb(x0 + 0.1, y0, z0 + 0.1, x1 - 0.1, y1 - 0.1, z1 - 0.1)], cuts, bevel=0.06, segs=1, cut_bevel=0.01)
    fr = []
    for (a, b) in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
        fr.append(fb(a - 0.22, y0 - 0.02, b - 0.22, a + 0.22, y1 + 0.02, b + 0.22))   # (a hair past the rails' planes: no coplanar caps, FUSE TORN)
    for yy in (y0, y1 - 0.4):
        fr += [fb(x0 - 0.15, yy, z0 - 0.15, x1 + 0.15, yy + 0.4, z0 + 0.25), fb(x0 - 0.15, yy, z1 - 0.25, x1 + 0.15, yy + 0.4, z1 + 0.15),
               fb(x0 - 0.15, yy, z0 + 0.2, x0 + 0.25, yy + 0.4, z1 - 0.2), fb(x1 - 0.25, yy, z0 + 0.2, x1 + 0.15, yy + 0.4, z1 - 0.2)]
    # (the brace ends 0.03 off the rails' corners: on them the fuse tore, FUSE TORN in the build log)
    fr.append(frod((x0 + 0.23, y0 + 0.43, z0 - 0.02), (x1 - 0.23, y1 - 0.43, z0 - 0.02), 0.16, segs=6))
    fr.append(frod((x0 + 0.23, y0 + 0.43, z1 + 0.02), (x1 - 0.23, y1 - 0.43, z1 + 0.02), 0.16, segs=6))
    fz(m, frame, fr, bevel=0.05, segs=1)


def tags(kind):
    return [t for t in L.TAGS if t[0] == kind]


def within(b, q, tol=0.01):
    return q[0] - tol <= b[0] and b[3] <= q[3] + tol and q[1] - tol <= b[1] and b[4] <= q[4] + tol and q[2] - tol <= b[2] and b[5] <= q[5] + tol


def solids(mat, q=None):
    return [b for b in L.SOLID if b[6] == mat and (q is None or within(b, q))]


def opens(q, kind=None):
    return [o for o in L.OPENS if within(o, q) and (kind is None or o[6] == kind)]


DONE = set()   # hit boxes already dressed (by id)


def mark(b): DONE.add(id(b))


# ================================================================ the ground: streets, platforms, the track bed
def ground():
    m = 'sa_ground'
    hx, ty = L.TRENCH
    X, Z = L.X_EDGE, L.Z_EDGE
    plats = [(-32.0, L.HALL[1], -hx, 72.0), (hx, L.HALL[1], 32.0, 72.0)]
    for b in solids('paving'):
        if b[1] <= -5.99 and b[4] >= -0.01:
            mark(b)
            rects = [(b[0], b[2], b[3], b[5])]
            for p in plats: rects = L.subtract(rects, p)
            for (x0, z0, x1, z1) in rects: B(m, PAVE, x0, -0.6, z0, x1, 0.0, z1, bev=0.0)
    for (x0, z0, x1, z1) in plats:
        s = 1 if x0 > 0 else -1
        e0, e1 = (x0, x0 + 1.4) if s > 0 else (x1 - 1.4, x1)        # the coping along the track-bed edge
        r0, r1 = (x0 + 1.4, x1) if s > 0 else (x0, x1 - 1.4)
        B(m, PLAT, r0, -0.6, z0, r1, 0.0, z1, bev=0.0)
        B(m, COPE, e0, -0.6, z0, e1, 0.05, z1, bev=0.0)
        fx = x0 if s > 0 else x1
        B(m, STONE3, fx - 0.3 if s > 0 else fx - 0.02, ty, z0, fx + 0.02 if s > 0 else fx + 0.3, -0.02, z1, bev=0.0)   # its face
    # out past the old edge: the same paving under the step, then grass to the town
    for (x0, z0, x1, z1) in ((-X - 40, -Z - 40, X + 40, -Z), (-X - 40, Z, -hx, Z + 40), (hx, Z, X + 40, Z + 40), (-X - 40, -Z, -X, Z), (X, -Z, X + 40, Z)):
        B(m, PAVE2, x0, -0.6, z0, x1, 0.0, z1, bev=0.0)
    mf = 'sa_far'
    for (x0, z0, x1, z1) in ((-900, -900, 900, -Z - 40), (-900, Z + 40, -24, 900), (24, Z + 40, 900, 900), (-900, -Z - 40, -X - 40, Z + 40), (X + 40, -Z - 40, 900, Z + 40)):
        B(mf, '7f8a68', x0, -1.2, z0, x1, -0.7, z1, bev=0.0)


def track():
    m = 'sa_track'
    hx, ty = L.TRENCH
    z0, zend, zfar = L.HALL[1], L.Z_EDGE + 30, 600.0
    for b in solids('ballast'): mark(b)
    B(m, BALLAST, -hx, ty - 0.6, z0, hx, ty, zend, bev=0.0)
    B('sa_far', BALLAST, -hx - 4, -1.0, zend, hx + 4, -0.4, zfar, bev=0.0)      # (on out of town, at grass level)
    z = z0 + 1.2
    while z < zfar:
        inside = z < zend
        y = ty if inside else -0.4
        B(m if inside else 'sa_far', SLEEPER, -3.4, y, z - 0.45, 3.4, y + 0.35, z + 0.45, bev=0.05)
        z += 2.4 if inside else 4.8
    for xr in (-2.15, 2.15):
        B(m, RAIL, xr - 0.2, ty + 0.35, z0, xr + 0.2, ty + 0.85, zend, bev=0.0)
        B('sa_far', RAIL, xr - 0.2, -0.05, zend, xr + 0.2, 0.45, zfar, bev=0.0)
    # the buffer stops at the end of the line, under the hall's middle arch
    for b in solids('iron'):
        if b[2] >= L.HALL[1] - 1.01 and b[5] <= L.HALL[1] + 0.01 and b[1] <= ty + 0.01:
            mark(b)
            B(m, UNDER, b[0] + 1.0, b[1], b[2], b[3] - 1.0, b[4] - 0.6, b[5] - 0.2, bev=0.2)
            B(m, '7d4a40', b[0] + 0.6, b[4] - 1.6, b[2] + 0.2, b[3] - 0.6, b[4], b[5] + 0.25, bev=0.15)
            for xr in (-2.4, 2.4):
                cylz(m, UNDER2, b[5], b[5] + 1.2, xr, b[4] - 0.8, 0.45, segs=12, bev=0.05)
                cylz(m, RAIL, b[5] + 1.2, b[5] + 1.4, xr, b[4] - 0.8, 0.75, segs=14, bev=0.05)
    # the plank crossings over the bed
    for (_, c) in tags('crossing'):
        x0, y0, zz0, x1, y1, zz1 = c
        for b in solids('wood', c): mark(b)
        B(m, WOOD2, x0, y0, zz0, x1, y1 - 0.25, zz1, bev=0.05)
        n = max(1, int((zz1 - zz0) / 0.9))
        for i in range(n):
            a = zz0 + (zz1 - zz0) * i / n
            B(m, WOOD, x0, y1 - 0.25, a + 0.04, x1, y1, a + (zz1 - zz0) / n - 0.04, bev=0.03)
    # the steps out of the bed at its south end
    for st in L.STAIRS:
        if abs(st[7] - ty) < 0.01:
            for b in solids('step'):
                if st[0] - 0.01 <= b[0] and b[3] <= st[2] + 0.01 and st[1] - 0.01 <= b[2] and b[5] <= st[3] + 0.01:
                    mark(b)
                    B(m, STONE3, b[0], b[1], b[2], b[3], b[4] - 0.2, b[5], bev=0.05)
                    B(m, STONE2, b[0], b[4] - 0.2, b[2], b[3], b[4], b[5], bev=0.05)


# ================================================================ the train
NEW_TRAIN = '--box-train' not in K.FLAGS          # (27 Nov 2026, the vehicles pass: the dress below; --box-train: the old)
# (28 Nov 2026, main: every vehicle in Rivals' language: stylised, chamfered, bold flat colour blocks, toy-solid. TOY is
# that dress, over the same hit boxes; --web-train: the 27 Nov dress)
TOY = NEW_TRAIN and '--web-train' not in K.FLAGS
TOYC = dict(body='2f7660', band='ebdfc2', skirt='33373b', roof='a9adb0', door='d4a23e', frame='2c2f33', wheel='2b2d30', rim='aeb3b8')
def train():
    m = 'sa_train'
    mi = 'sa_carin'
    for (_, cb, idx) in tags('car'):
        x0, y0, z0, x1, y1, z1 = cb
        SIDES = {}
        for b in [b for b in L.SOLID if within(b, cb)]:
            bx0, by0, bz0, bx1, by1, bz1, mt = b
            if mt == 'train' and by0 <= y0 + 0.01:                 # the underframe and floor
                mark(b)
                B(m, UNDER, bx0 + 0.3, -1.6, bz0 + 0.4, bx1 - 0.3, 0.3, bz1 - 0.4, bev=0.25)
                B(mi, FLOORW, bx0 + 0.6, 0.3, bz0 + 0.6, bx1 - 0.6, by1, bz1 - 0.6, bev=0.0)
                for zc in (bz0 + 6.5, bz1 - 6.5):                   # bogies: a frame and four wheels on the rails
                    if NEW_TRAIN:
                        # (27 Nov 2026, the vehicles pass: an open bogie you can read, not a black box: two side frames,
                        # a bolster across, an axle box over each wheel, a coil spring each side, the axles)
                        for sx in (-1, 1):
                            if TOY:                                 # (toy: one chunky chamfered side frame, big axle boxes)
                                B(m, TOYC['frame'], sx * 3.05 - 0.45, -3.25, zc - 3.1, sx * 3.05 + 0.45, -1.95, zc + 3.1, bev=0.4)
                                for zz in (zc - 1.7, zc + 1.7):
                                    B(m, TOYC['skirt'], sx * 3.6 - 0.35, -3.45, zz - 0.6, sx * 3.6 + 0.35, -2.3, zz + 0.6, bev=0.25)
                                continue
                            B(m, UNDER2, sx * 3.0 - 0.3, -3.05, zc - 3.0, sx * 3.0 + 0.3, -2.1, zc + 3.0, bev=0.25)
                            for zz in (zc - 1.7, zc + 1.7):
                                B(m, UNDER, sx * 3.45 - 0.25, -3.3, zz - 0.45, sx * 3.45 + 0.25, -2.45, zz + 0.45, bev=0.12)
                            cyl(m, IRON, sx * 3.0, -2.1, zc, 0.38, 0.55, segs=12, bev=0.05)
                        B(m, UNDER2, -3.0, -2.6, zc - 0.7, 3.0, -1.65, zc + 0.7, bev=0.2)
                        for zz in (zc - 1.7, zc + 1.7):
                            for xr in (-2.15, 2.15):                 # (on the rails, as before: Clip, round 1 had them off)
                                cylx(m, TOYC['wheel'] if TOY else '2c2d30', xr - 0.25, xr + 0.25, -2.9, zz, 1.05, segs=12 if TOY else 16, bev=0.08 if TOY else 0.05)
                                if TOY:                                  # a bright steel rim ring on the wheel's outer face
                                    sx_ = 1 if xr > 0 else -1
                                    cylx(m, TOYC['rim'], xr + sx_ * 0.25 - (0.06 if sx_ > 0 else 0.0), xr + sx_ * 0.25 + (0.0 if sx_ > 0 else 0.06), -2.9, zz, 0.72, segs=12, bev=0.03)
                            cylx(m, '5c5f63', -1.9, 1.9, -2.9, zz, 0.22, segs=8, bev=0.0)
                        continue
                    B(m, UNDER2, -3.6, -3.6, zc - 3.0, 3.6, -1.6, zc + 3.0, bev=0.3)
                    for zz in (zc - 1.7, zc + 1.7):
                        for xr in (-2.15, 2.15):
                            cylx(m, '2c2d30', xr - 0.25, xr + 0.25, -2.9, zz, 1.05, segs=14, bev=0.05)
                    for xr in (-3.7, 3.7):
                        B(m, UNDER, xr - 0.2, -3.2, zc - 2.6, xr + 0.2, -2.0, zc + 2.6, bev=0.08)
                if NEW_TRAIN:
                    # the equipment hung under the floor between the bogies: boxes of three lengths
                    if TOY:                                 # (toy: two chunky chamfered boxes)
                        mid = (bz0 + bz1) / 2
                        for (za, zb_) in ((mid - 7.5, mid - 1.2), (mid + 1.2, mid + 7.5)):
                            B(m, TOYC['skirt'], -2.5, -2.9, za, 2.5, -1.5, zb_, bev=0.4)
                    else:
                        z, k = bz0 + 10.5, 0
                        while z < bz1 - 12.5:
                            ln = (3.6, 2.4, 4.2)[k % 3]
                            B(m, (UNDER2, IRON, UNDER)[k % 3], -2.4, -2.85, z, 2.4, -1.6, min(z + ln, bz1 - 10.5), bev=0.2)
                            z += ln + 1.4; k += 1
            elif mt == 'train' and by0 >= y1 - 1.41:                # the roof (you can stand on it)
                mark(b)
                if TOY:
                    # (toy: faceted: the flat walkable top, a big chamfer facet each side, a thick eave overhanging)
                    xa, xb = bx0 - 0.35, bx1 + 0.35
                    w, xc = (xb - xa) / 2, (xa + xb) / 2
                    prof_ = [(xa, by0 - 0.15), (xa, by1 - 0.75), (xc - w * 0.62, by1), (xc + w * 0.62, by1), (xb, by1 - 0.75), (xb, by0 - 0.15)]
                    plate(m, TOYC['roof'], prof_, (bz1 + 0.3) - (bz0 - 0.3), Tr(0, 0, bz0 - 0.3), bev=0.18)
                elif NEW_TRAIN:
                    # a cambered roof (its walkable middle at the box's top, the eaves half a stud lower), a rain
                    # gutter along each eave
                    xa, xb = bx0 - 0.08, bx1 + 0.08
                    w, xc = (xb - xa) / 2, (xa + xb) / 2
                    arc_ = [(xc + w * u, by1 - 0.5 * u * u) for u in [i / 10 - 1 for i in range(21)]]
                    plate(m, ROOFT, [(xa, by0)] + arc_ + [(xb, by0)], (bz1 + 0.05) - (bz0 - 0.05), Tr(0, 0, bz0 - 0.05), bev=0.2)
                    for sx in (-1, 1):
                        B(m, UNDER, xc + sx * (w + 0.02) - 0.14, by1 - 0.72, bz0 + 0.2, xc + sx * (w + 0.02) + 0.14, by1 - 0.5, bz1 - 0.2, bev=0.06)
                else:
                    B(m, ROOFT, bx0 - 0.08, by0, bz0 - 0.05, bx1 + 0.08, by1, bz1 + 0.05, bev=0.9, segs=2)
                B(mi, INNER, bx0 + 0.6, by0 - 0.4, bz0 + T, bx1 - 0.6, by0, bz1 - T, bev=0.0)
                B('sa_glow', LAMP, -0.45, by0 - 0.5, bz0 + 3.0, 0.45, by0 - 0.4, bz1 - 3.0, bev=0.0, kind='neon')
            elif mt == 'train' and TOY and (bx1 - bx0) <= 0.61:    # a side wall piece: drawn per side below, ONE body
                mark(b)
                SIDES.setdefault(1 if bx0 > 0 else -1, []).append(b)
                out = 1 if bx0 > 0 else -1
                xi = bx0 if out > 0 else bx1
                B(mi, INNER, xi - 0.06 if out > 0 else xi, by0, bz0, xi if out > 0 else xi + 0.06, by1, bz1, bev=0.0)
            elif mt == 'train':                                     # walls: green out, cream in, the band
                mark(b)
                B(m, TOYC['body'] if TOY else TRAIN, bx0, by0, bz0, bx1, by1, bz1, bev=0.06)
                if (bx1 - bx0) <= 0.61:                             # a side wall piece
                    out = 1 if bx0 > 0 else -1
                    xo = bx1 if out > 0 else bx0
                    xi = bx0 if out > 0 else bx1
                    B(mi, INNER, xi - 0.06 if out > 0 else xi, by0, bz0, xi if out > 0 else xi + 0.06, by1, bz1, bev=0.0)
                    if TOY:                                         # (toy: a thick chamfered band and a chunky skirt, proud)
                        if by0 <= 2.6 and by1 >= 3.7:
                            B(m, TOYC['band'], xo - 0.02 if out > 0 else xo - 0.2, 2.55, bz0, xo + 0.2 if out > 0 else xo + 0.02, 3.75, bz1, bev=0.12)
                        if by0 <= 0.61 and by1 >= 1.2:
                            B(m, TOYC['skirt'], xo - 0.02 if out > 0 else xo - 0.22, by0 - 0.2, bz0, xo + 0.22 if out > 0 else xo + 0.02, by0 + 1.0, bz1, bev=0.14)
                    elif by0 <= 2.7 and by1 >= 3.5:
                        B(m, CREAM, xo - 0.02 if out > 0 else xo - 0.08, 2.7, bz0, xo + 0.08 if out > 0 else xo + 0.02, 3.5, bz1, bev=0.0)
                    if not TOY and by0 <= 0.61 and by1 >= 1.2:
                        B(m, TRAIN2, xo - 0.02 if out > 0 else xo - 0.1, by0, bz0, xo + 0.1 if out > 0 else xo + 0.02, by0 + 0.5, bz1, bev=0.0)
                else:                                               # an end wall: a gangway door (shut), buffers
                    s = -1 if bz0 <= z0 + 0.01 else 1
                    zo = bz0 if s < 0 else bz1
                    zi = bz1 if s < 0 else bz0
                    B(m, TOYC['door'] if TOY else TRAIN2, -1.6, 0.8, zo - 0.06 if s < 0 else zo - 0.02, 1.6, 8.0, zo + 0.02 if s < 0 else zo + 0.06, bev=0.04)
                    B(mi, INNER, -4.4, 0.6, zi if s < 0 else zi - 0.06, 4.4, by1, zi + 0.06 if s < 0 else zi, bev=0.0)
                    for xr in (-3.2, 3.2):      # (critic r1: "flat discs") a buffer: a stock with a flange, a dished head
                        Mb_ = Tr(xr, 0.0, zo) @ (Matrix.Rotation(math.pi, 4, 'Y') if s < 0 else Matrix.Identity(4))
                        fz(m, UNDER2, [FK.lathe_solid([(0.0, 0.0), (0.55, 0.0), (0.55, 0.12), (0.34, 0.2), (0.32, 0.7), (0.0, 0.7)], segs=14, M=Mb_)], bevel=0.02, segs=1)
                        fz(m, RAIL, [FK.lathe_solid([(0.0, 0.68), (0.62, 0.68), (0.66, 0.8), (0.6, 0.92), (0.3, 0.98), (0.0, 0.95)], segs=16, M=Mb_)], bevel=0.0)
                    if NEW_TRAIN:
                        # the gangway's rubber frame round the end door, two lamps by the buffers, the coupler
                        g0, g1 = (zo + s * 0.02, zo + s * 0.4)
                        gk = 0.35 if TOY else 0.0
                        # (critic r2 7.5: "separate bars with dark corner blocks at the top corners") ONE rubber frame: a slab with
                        # the doorway cut out of it
                        za_, zb_ = min(g0, g1), max(g0, g1) + (s * 0.15 if TOY and s > 0 else 0)
                        fcarve(m, UNDER2, [fb(-2.2 - gk, 0.6, za_, 2.2 + gk, 8.6 + gk, zb_)], [fb(-1.6, 0.0, za_ - 1, 1.6, 8.0, zb_ + 1)], bevel=0.2 if TOY else 0.15, segs=2, cut_bevel=0.06)
                        for xr in (-3.3, 3.3):      # (critic r1: "flat discs") a headlamp: a dark rim and a domed lens
                            Ml_ = Tr(xr, 1.9, zo) @ (Matrix.Rotation(math.pi, 4, 'Y') if s < 0 else Matrix.Identity(4))
                            fz(m, UNDER2, [FK.lathe_solid([(0.0, 0.0), (0.66, 0.0), (0.66, 0.22), (0.5, 0.3), (0.0, 0.3)], segs=16, M=Ml_)], bevel=0.02, segs=1)
                            fall(m, 'f1e6c8', [FK.lathe_solid([(0.0, 0.18), (0.48, 0.18), (0.46, 0.3), (0.3, 0.4), (0.0, 0.43)], segs=16, M=Ml_)])
                        B(m, UNDER2, -0.45, -0.35, min(zo, zo + s * 0.9), 0.45, 0.35, max(zo, zo + s * 0.9), bev=0.12)
            elif mt == 'seat':
                mark(b)
                out = 1 if bx0 > 0 else -1
                B(mi, SEATC, bx0, by0, bz0, bx1, by0 + 1.6, bz1, bev=0.25, segs=2)
                xw = bx1 if out > 0 else bx0
                B(mi, SEATC2, xw - 0.7 if out > 0 else xw, by0 + 1.6, bz0 + 0.1, xw if out > 0 else xw + 0.7, by1 + 0.6, bz1 - 0.1, bev=0.25, segs=2)
        if TOY and SIDES:
            # (critic r1 6: "frames of separate bars with overlapping corner cubes, top bars past the side bars; the cream
            # stripe a stuck-on plate; the open doors slide over the window frames") each side ONE carved body (its openings
            # cut through), each opening's frame ONE ring, the band and the skirt each ONE ring round the whole car (its
            # ends too), cut at the doorways; the doors stand slid into the wall (their yellow shows as the doorway's frame)
            ops_ = opens(cb)
            doors_ = [o for o in ops_ if o[6] != 'window']
            for sd, ws in SIDES.items():
                xa_, xb_ = min(w[0] for w in ws), max(w[3] for w in ws)
                ya_, yb_ = min(w[1] for w in ws), max(w[4] for w in ws)
                za_, zb_ = min(w[2] for w in ws), max(w[5] for w in ws)
                cuts_ = [fb(xa_ - 1, o[1], o[2], xb_ + 1, o[4], o[5]) for o in ops_ if (o[0] > 0) == (sd > 0)]
                fcarve(m, TOYC['body'], [fb(xa_, ya_, za_, xb_, yb_, zb_)], cuts_, bevel=0.08, segs=1, cut_bevel=0.06)
                xo_ = xb_ if sd > 0 else xa_
                for o in ops_:
                    if (o[0] > 0) != (sd > 0): continue
                    fw = 0.45 if o[6] == 'window' else 0.38
                    f0, f1 = (xo_ - 0.1, xo_ + 0.24) if sd > 0 else (xo_ - 0.24, xo_ + 0.1)
                    ring_ = fb(f0, o[1] - (fw if o[6] == 'window' else 0.0), o[2] - fw, f1, o[4] + fw, o[5] + fw)
                    hole_ = fb(f0 - 1, o[1] - (0.0 if o[6] == 'window' else 1.0), o[2], f1 + 1, o[4], o[5])
                    fcarve(m, TOYC['frame'] if o[6] == 'window' else TOYC['door'], [ring_], [], bevel=0.08, segs=1, cuts1=[hole_])
            # the band and the skirt: rings round the car body (sides and ends), cut at the side doorways and the gangway
            bx_a, bx_b = x0 - 0.0, x1
            for (ya, yb, col, out_) in ((2.55, 3.75, TOYC['band'], 0.2), (-0.2, 1.0, TOYC['skirt'], 0.22)):
                dcut = [fb(o[0] - 1, o[1] - 1, o[2] - 0.38, o[3] + 1, o[4] + 1, o[5] + 0.38) for o in doors_] + [fb(-2.25, -1, z0 - 2, 2.25, 10, z1 + 2)]   # (fresh cutters each time: a boolean uses them up)
                fcarve(m, col, [fb(x0 - out_, ya, z0 - out_, x1 + out_, yb, z1 + out_)], dcut, bevel=0.1, segs=1, cut_bevel=0.04,
                       cuts1=[fb(x0 + 0.08, ya - 1, z0 + 0.08, x1 - 0.08, yb + 1, z1 - 0.08)])
        # the openings: dark frames round the windows; door frames and the doors slid open beside them
        for o in (opens(cb) if not (TOY and SIDES) else []):
            ox0, oy0, oz0, ox1, oy1, oz1, kind = o
            out = 1 if ox0 > 0 else -1
            xo = ox1 if out > 0 else ox0
            f0, f1 = (xo - 0.02, xo + 0.14) if out > 0 else (xo - 0.14, xo + 0.02)
            if kind == 'window':
                fw = 0.45 if TOY else 0.3                            # (toy: a thick frame, proud and chamfered)
                ff0, ff1 = ((xo - 0.02, xo + 0.24) if out > 0 else (xo - 0.24, xo + 0.02)) if TOY else (f0, f1)
                for (a0, b0, a1, b1) in ((oz0 - fw, oy1, oz1 + fw, oy1 + fw), (oz0 - fw, oy0 - fw, oz1 + fw, oy0), (oz0 - fw, oy0, oz0, oy1), (oz1, oy0, oz1 + fw, oy1)):
                    B(m, TOYC['frame'] if TOY else DARK, ff0, b0, a0, ff1, b1, a1, bev=0.08 if TOY else 0.0)
                if NEW_TRAIN and not TOY:                           # a sill under the window, standing a little proud
                    s0, s1 = (xo - 0.02, xo + 0.24) if out > 0 else (xo - 0.24, xo + 0.02)
                    B(m, CREAM, s0, oy0 - 0.55, oz0 - 0.45, s1, oy0 - 0.3, oz1 + 0.45, bev=0.06)
            else:
                for (a0, b0, a1, b1) in ((oz0 - 0.35, oy1, oz1 + 0.35, oy1 + 0.35), (oz0 - 0.35, oy0, oz0, oy1), (oz1, oy0, oz1 + 0.35, oy1)):
                    B(m, DARK, f0, b0, a0, f1, b1, a1, bev=0.0)
                # the leaf, slid open over the wall beside the doorway (toward the car's nearer end)
                s = -1 if (oz0 - z0) < (z1 - oz1) else 1
                la, lb = (oz0 - 3.9, oz0 - 0.4) if s < 0 else (oz1 + 0.4, oz1 + 3.9)
                g0, g1 = (xo + 0.15, xo + 0.4) if out > 0 else (xo - 0.4, xo - 0.15)
                B(m, TOYC['door'] if TOY else TRAIN2, g0, oy0 + 0.1, la, g1, oy1 - 0.2, lb, bev=0.12 if TOY else 0.06)
                gx0, gx1 = (g1 - 0.02, g1 + 0.03) if out > 0 else (g0 - 0.03, g0 + 0.02)
                B(m, GLASS, gx0, oy0 + 4.0, la + 0.6, gx1, oy1 - 1.2, lb - 0.6, bev=0.0)
        light('point', 0.0, 7.6, (z0 + z1) / 2, (0, -1, 0), 0.6, 20, 0, 'fff1df')


# ================================================================ the platforms: canopies, benches, a trolley, crates
def canopies():
    m = 'sa_canopy'
    for (_, cb) in tags('canopy'):
        x0, y0, z0, x1, y1, z1 = cb
        s = 1 if x0 > 0 else -1
        edge = x0 if s > 0 else x1                                  # the track-bed side
        for b in solids('canopy', cb): mark(b)
        B(m, '8c9297', x0, y1 - 0.35, z0, x1, y1, z1, bev=0.1)      # the roof sheet (you can stand on it)
        B(m, SOFFIT, x0 + 0.1, y0, z0 + 0.1, x1 - 0.1, y1 - 0.35, z1 - 0.1, bev=0.05)
        z = z0 + 4.0
        while z < z1 - 2.0:                                         # ribs under it
            B(m, IRON, x0 + 0.4, y0 - 0.45, z - 0.2, x1 - 0.4, y0, z + 0.2, bev=0.03)
            z += 8.0
        # the valance along the track-bed edge: rounded boards hanging below the eave
        z = z0 + 0.6
        while z < z1 - 1.0:
            B(m, CREAM, edge - 0.25, y0 - 1.1, z, edge + 0.15, y0 - 0.02, z + 1.5, bev=0.18)
            z += 1.9
        B(m, CREAM, edge - 0.3, y0 - 0.25, z0, edge + 0.2, y0 + 0.1, z1, bev=0.05)
        # posts: round, a base, a capital, two brackets up to the ribs
        for b in solids('iron', (x0 - 8, 0.0, z0 - 1, x1 + 8, y0 + 0.01, z1 + 1)):
            if (b[3] - b[0]) > 1.01 or (b[5] - b[2]) > 1.01 or b[4] < y0 - 1.5: continue
            mark(b)
            cx, cz = (b[0] + b[3]) / 2, (b[2] + b[5]) / 2
            # (critic r1 5: "thin forked brackets like twigs") ONE iron post: a moulded base, the shaft, a capital, and a solid
            # spandrel each side (a web with a curved soffit and a rim) carrying the rib
            top_ = b[4]
            bands_ = []
            ts_ = [math.pi / 2 * k / 10 for k in range(11)]
            for dx in (-1, 1):
                # (critic r2 6: "solid black crescent sails against the lit soffit") an OPEN bracket: a curved iron rib from
                # the shaft up to a flange along the rib's underside, the corner between them left open. (4 Dec: the rib
                # fused with the turned post came out of the boolean empty or torn, faces without a body, which rendered
                # black: each rib is its own solid, its foot sunk in the shaft)
                # (critic r3 6: the flat ribs still read as "solid black crescents": their broad faces look along the platform,
                # where no light reaches under the soffit) a ROUND curved iron rib, lit from every side, along the same arc
                bands_.append([Vector((cx + dx * (2.4 - 2.2 * math.cos(t)), top_ - 2.2 + 2.06 * math.sin(t), cz)) for t in ts_])
            # (critic r2: the brackets face away from the light and read near-black: posts and brackets a lighter painted iron)
            fz(m, POSTC, [flathe([(0.0, 0.0), (0.72, 0.0), (0.72, 0.6), (0.55, 1.1), (0.42, 1.6), (0.42, top_ - 1.0), (0.62, top_ - 0.6), (0.62, top_), (0.0, top_)], cx, 0.0, cz, segs=14),
                          fb(cx - 2.6, top_ - 0.27, cz - 0.17, cx + 2.6, top_ + 0.03, cz + 0.17)], bevel=0.03, segs=1)
            for bd_ in bands_:
                G.tube(m, POSTC, bd_, 0.17, segs=8)
        # hanging lamps under the canopy, every 32 studs, real light from each
        z = z0 + 16.0                  # (critic r3 7.5: "jammed against the canopy's iron": midway between two ribs now)
        while z < z1 - 6.0:
            lx = (x0 + x1) / 2 + s * 4.0
            # (critic r2 7.5: "thin-wire pendants"; the chunky rule: a white panel in a chunky housing) ONE iron lamp: a
            # ceiling plate, a stout square drop, a deep housing; its white panel underneath
            fz(m, IRON2, [fb(lx - 0.55, y0 - 0.75, z - 0.55, lx + 0.55, y0 - 0.45, z + 0.55), fb(lx - 0.22, y0 - 2.3, z - 0.22, lx + 0.22, y0 - 0.7, z + 0.22),
                          fb(lx - 1.0, y0 - 3.15, z - 1.0, lx + 1.0, y0 - 2.25, z + 1.0)], bevel=0.12, segs=2)
            B('sa_glow', LAMP, lx - 0.8, y0 - 3.3, z - 0.8, lx + 0.8, y0 - 3.1, z + 0.8, bev=0.06, kind='neon')
            light('point', lx, y0 - 3.6, z, (0, -1, 0), 0.8, 24, 0, 'ffdcb0')
            z += 32.0


def platform_bits():
    m = 'sa_plat'
    for b in solids('wood'):
        if id(b) in DONE: continue
        x0, y0, z0, x1, y1, z1 = b[:6]
        if 15 < abs((x0 + x1) / 2) < 30 and y1 <= 2.01 and (z1 - z0) >= 5.9 and z0 > -60 and z1 < 50:   # platform benches
            mark(b)
            B(m, WOOD, x0, y1 - 0.35, z0, x1, y1, z1, bev=0.1)
            out = -1 if (x0 + x1) / 2 < 0 else 1                    # the back on the side away from the track
            xb = x0 if out < 0 else x1
            B(m, WOOD, xb if out < 0 else xb - 0.35, y1, z0 + 0.2, xb + 0.35 if out < 0 else xb, y1 + 1.6, z1 - 0.2, bev=0.08)
            for zz in (z0 + 0.6, z1 - 0.9):
                B(m, IRON, x0 + 0.2, 0.0, zz, x1 - 0.2, y1 - 0.35, zz + 0.3, bev=0.03)
    for b in solids('cover'):
        x0, y0, z0, x1, y1, z1 = b[:6]
        if abs((x0 + x1) / 2) < 20 and abs((z0 + z1) / 2) < 60 and id(b) not in DONE:   # the parcels trolley
            mark(b)
            # (critic r1 5.5: "a green box on a plank on four thin wheels") ONE iron trolley: a slatted deck in a frame, a
            # handle hoop, wheels on hubs; a strapped steamer trunk on it with its lid and corner caps
            fcarve(m, WOOD, [fb(x0 + 0.1, 1.0, z0 + 0.1, x1 - 0.1, 1.5, z1 - 0.1)], [fb(xx - 0.05, 1.42, z0 - 1, xx + 0.05, 2, z1 + 1) for xx in [x0 + (x1 - x0) * k / 5 for k in range(1, 5)]], bevel=0.06, segs=1, cut_bevel=0.01)
            fz(m, IRON, [fb(x0, 0.85, z0, x1, 1.1, z0 + 0.25), fb(x0, 0.85, z1 - 0.25, x1, 1.1, z1), fb(x0, 0.86, z0 + 0.2, x0 + 0.25, 1.11, z1 - 0.2), fb(x1 - 0.25, 0.86, z0 + 0.2, x1, 1.11, z1 - 0.2),
                         frod((x0 + 0.3, 1.0, z1 - 0.12), (x0 + 0.3, y1, z1 - 0.12), 0.12, segs=6), frod((x1 - 0.3, 1.0, z1 - 0.12), (x1 - 0.3, y1, z1 - 0.12), 0.12, segs=6),
                         frod((x0 + 0.3, y1, z1 - 0.12), (x1 - 0.3, y1, z1 - 0.12), 0.12, segs=6)] +
                        [fb(xx - 0.12, 0.5, zz - 0.3, xx + 0.12, 0.9, zz + 0.3) for (xx, zz) in ((x0 + 0.5, z0 + 0.6), (x1 - 0.5, z0 + 0.6), (x0 + 0.5, z1 - 0.6), (x1 - 0.5, z1 - 0.6))], bevel=0.03, segs=1)
            for (xx, zz) in ((x0 + 0.5, z0 + 0.6), (x1 - 0.5, z0 + 0.6), (x0 + 0.5, z1 - 0.6), (x1 - 0.5, z1 - 0.6)):
                fz(m, '2c2d30', [FK.cyl(0.5, -0.16, 0.16, segs=14, M=Tr(xx, 0.5, zz) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))], bevel=0.04, segs=1)
                fall(m, '8a8f94', [FK.cyl(0.2, -0.22, 0.22, segs=10, M=Tr(xx, 0.5, zz) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))])
            tx0, tx1, tz0, tz1 = x0 + 0.35, x1 - 0.5, z0 + 0.35, z1 - 0.6
            fz(m, '7d5a3c', [fb(tx0, 1.5, tz0, tx1, 2.45, tz1), FK.cyl((tx1 - tx0) / 2, tz0, tz1, segs=12, M=Tr((tx0 + tx1) / 2, 2.4, 0) @ Matrix.Diagonal((1.0, 0.45, 1.0, 1.0)))], bevel=0.08, segs=1)
            fz(m, '3d3f43', [fb(tx0 - 0.06, 1.48, zz - 0.15, tx1 + 0.06, 2.5, zz + 0.15) for zz in (tz0 + 0.5, tz1 - 0.5)] +
                            [fb(xx - 0.14, 1.48, zz - 0.14, xx + 0.14, 2.5, zz + 0.14) for xx in (tx0, tx1) for zz in (tz0, tz1)], bevel=0.03, segs=1)


def crates():
    m = 'sa_yard'
    for b in solids('crate'):
        if id(b) in DONE: continue
        mark(b)
        x0, y0, z0, x1, y1, z1 = b[:6]
        if (y1 - y0) <= 2.5:     # (critic r1 6: "sack stacks") a pallet with sacks piled on it, one soft body
            fz(m, WOOD2, [fb(x0, y0, z0, x1, y0 + 0.35, z1)], bevel=0.05, segs=1)
            sk = []
            nx_, nz_ = max(1, int((x1 - x0) / 1.9)), max(1, int((z1 - z0) / 1.3))
            for i in range(nx_):
                for j in range(nz_):
                    sx_, sz_ = x0 + (x1 - x0) * (i + 0.5) / nx_, z0 + (z1 - z0) * (j + 0.5) / nz_
                    sk.append(FK.lathe_solid([(0.0, -0.55), (0.75, -0.45), (0.95, 0.0), (0.75, 0.45), (0.0, 0.55)], segs=12,
                                             M=Tr(sx_, y0 + 0.35 + 0.5 + (0.9 if (i + j) % 3 == 0 and y1 - y0 > 1.8 else 0.0), sz_) @ Matrix.Diagonal(((x1 - x0) / nx_ / 1.8, (z1 - z0) / nz_ / 1.8, 1.0, 1.0))))
            fall(m, 'b8a68a', sk)
            continue
        crate_body(m, x0, y0, z0, x1, y1, z1)


# ================================================================ brick buildings: walls, trim, interiors
def brick_building(q, mname, col=BRICK, inner=INNER, floor_col=TILE):
    x0, y0, z0, x1, y1, z1 = q
    m, mi = mname, mname + 'in'
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    for b in solids('brick', q):
        if id(b) in DONE: continue
        bx0, by0, bz0, bx1, by1, bz1 = b[:6]
        if (bx1 - bx0) <= 2.01 and (bz1 - bz0) <= 2.01 and (by1 - by0) > 20: continue   # (the hall's columns: hall())
        mark(b)
        B(m, col, bx0, by0, bz0, bx1, by1, bz1, bev=0.05)
        # the plaster skin on an outer wall's inner face
        # (clipped a wall's thickness short of the corners, so its ends never meet the crossing wall's outer face)
        if (bx1 - bx0) < (bz1 - bz0):
            if bx0 <= x0 + 0.01 or bx1 >= x1 - 0.01:
                za, zb = max(bz0, z0 + T + 0.02), min(bz1, z1 - T - 0.02)
                if zb > za:
                    if bx0 <= x0 + 0.01: B(mi, inner, bx1, by0, za, bx1 + 0.06, by1, zb, bev=0.0)
                    else: B(mi, inner, bx0 - 0.06, by0, za, bx0, by1, zb, bev=0.0)
        else:
            if bz0 <= z0 + 0.01 or bz1 >= z1 - 0.01:
                xa, xb = max(bx0, x0 + T + 0.02), min(bx1, x1 - T - 0.02)
                if xb > xa:
                    if bz0 <= z0 + 0.01: B(mi, inner, xa, by0, bz1, xb, by1, bz1 + 0.06, bev=0.0)
                    else: B(mi, inner, xa, by0, bz0 - 0.06, xb, by1, bz0, bev=0.0)
    # stone trim: a plinth, quoins at the corners, frames round every opening (jambs, a sill, a lintel with a keystone)
    B(m, STONE3, x0 - 0.15, 0.0, z0 - 0.15, x1 + 0.15, 1.2, z1 + 0.15, bev=0.05)
    for xx in (x0, x1):
        for zz in (z0, z1):
            sx = 1 if xx == x1 else -1; sz = 1 if zz == z1 else -1
            k, y = 0, 1.2
            while y < y1 - 1.5:
                w = 1.4 if k % 2 == 0 else 0.9
                xa, xb = (xx - w, xx + 0.12) if sx > 0 else (xx - 0.12, xx + w)
                za, zb = (zz - 0.9, zz + 0.12) if sz > 0 else (zz - 0.12, zz + 0.9)
                B(m, STONE, xa, y, za, xb, y + 1.1, zb, bev=0.06)
                y += 1.25; k += 1
    for o in opens(q):
        ox0, oy0, oz0, ox1, oy1, oz1, kind = o
        thin_x = (ox1 - ox0) < (oz1 - oz0)
        e = 0.2
        # (each piece reaches 0.06 into the opening, so no stone face lies level with the wall's own reveal)
        ys = oy0 - 0.45 if kind == 'window' else oy0
        if thin_x:
            B(m, STONE, ox0 - e, oy1 - 0.06, oz0 - 0.6, ox1 + e, oy1 + 0.7, oz1 + 0.6, bev=0.06)
            B(m, STONE2, ox0 - e - 0.05, oy1 + 0.1, (oz0 + oz1) / 2 - 0.5, ox1 + e + 0.05, oy1 + 0.9, (oz0 + oz1) / 2 + 0.5, bev=0.05)
            if kind == 'window': B(m, STONE, ox0 - e - 0.25, oy0 - 0.45, oz0 - 0.4, ox1 + e + 0.25, oy0 + 0.06, oz1 + 0.4, bev=0.06)
            for (a, c) in ((oz0 - 0.45, oz0 + 0.06), (oz1 - 0.06, oz1 + 0.45)):
                B(m, STONE2, ox0 - e, ys, a, ox1 + e, oy1 - 0.06, c, bev=0.04)
        else:
            B(m, STONE, ox0 - 0.6, oy1 - 0.06, oz0 - e, ox1 + 0.6, oy1 + 0.7, oz1 + e, bev=0.06)
            B(m, STONE2, (ox0 + ox1) / 2 - 0.5, oy1 + 0.1, oz0 - e - 0.05, (ox0 + ox1) / 2 + 0.5, oy1 + 0.9, oz1 + e + 0.05, bev=0.05)
            if kind == 'window': B(m, STONE, ox0 - 0.4, oy0 - 0.45, oz0 - e - 0.25, ox1 + 0.4, oy0 + 0.06, oz1 + e + 0.25, bev=0.06)
            for (a, c) in ((ox0 - 0.45, ox0 + 0.06), (ox1 - 0.06, ox1 + 0.45)):
                B(m, STONE2, a, ys, oz0 - e, c, oy1 - 0.06, oz1 + e, bev=0.04)
    # floors: tiles on the ground inside, wood upstairs, plaster under every ceiling; roofs: slate
    B(mi, floor_col, x0 + T, 0.0, z0 + T, x1 - T, 0.04, z1 - T, bev=0.0)
    for b in solids('floor', q):
        if id(b) in DONE: continue
        mark(b)
        fx0, fz0, fx1, fz1 = max(b[0], x0 + T + 0.06), max(b[2], z0 + T + 0.06), min(b[3], x1 - T - 0.06), min(b[5], z1 - T - 0.06)
        if fx1 > fx0 and fz1 > fz0:
            B(mi, FLOORW, fx0, b[4] - 0.3, fz0, fx1, b[4], fz1, bev=0.0)
            B(mi, inner, fx0, b[1], fz0, fx1, b[4] - 0.3, fz1, bev=0.0)
    for b in solids('roof', q):
        if id(b) in DONE: continue
        mark(b)
        B(m, SLATE, b[0], b[1], b[2], b[3], b[4], b[5], bev=0.05)
        B(mi, inner, b[0] + T, b[1] - 0.05, b[2] + T, b[3] - T, b[1] + 0.01, b[5] - T, bev=0.0)
    # stairs: wooden treads on a dark stringer
    for b in solids('step', q):
        if id(b) in DONE: continue
        mark(b)
        B(mi, WOOD2, b[0], b[1], b[2], b[3], b[4] - 0.3, b[5], bev=0.03)
        B(mi, WOOD, b[0], b[4] - 0.3, b[2], b[3], b[4], b[5], bev=0.04)


def waiting_rooms():
    for (_, q, face) in tags('waiting'):
        x0, y0, z0, x1, y1, z1 = q
        brick_building((x0, y0, z0, x1, 27.5, z1), 'sa_wait')     # (up to the parapet: the roof slab and the parapets too)
        # a cornice under the parapet, a string course between the floors, the parapet's stone coping
        B('sa_wait', STONE, x0 - 0.35, 23.2, z0 - 0.35, x1 + 0.35, 24.0, z1 + 0.35, bev=0.08)
        B('sa_wait', STONE2, x0 - 0.2, L.UPF - 0.4, z0 - 0.2, x1 + 0.2, L.UPF + 0.4, z1 + 0.2, bev=0.05)
        for b in solids('brick', (x0 - 0.1, 24.9, z0 - 0.1, x1 + 0.1, 27.5, z1 + 0.1)):
            B('sa_wait', STONE, b[0] - 0.1, b[4] - 0.3, b[2] - 0.1, b[3] + 0.1, b[4] + 0.05, b[5] + 0.1, bev=0.05)
        # inside: the ticket counter (panelled wood, a stone top, a glass screen), benches, desks upstairs
        for b in solids('wood', q):
            if id(b) in DONE: continue
            mark(b)
            bx0, by0, bz0, bx1, by1, bz1 = b[:6]
            if by1 - by0 > 3.0:
                B('sa_waitin', WOOD2, bx0, by0, bz0, bx1, by1 - 0.3, bz1, bev=0.08)
                B('sa_waitin', STONE2, bx0 - 0.15, by1 - 0.3, bz0 - 0.15, bx1 + 0.15, by1, bz1 + 0.15, bev=0.05)
                B('sa_waitin', '8fa3ad', (bx0 + bx1) / 2 - 0.05, by1, bz0 + 0.2, (bx0 + bx1) / 2 + 0.05, by1 + 3.2, bz1 - 0.2, bev=0.0, kind='glass')
            elif by0 > 1:
                B('sa_waitin', WOOD, bx0, by1 - 0.25, bz0, bx1, by1, bz1, bev=0.08)
                B('sa_waitin', WOOD2, bx0 + 0.2, by0, bz0 + 0.2, bx1 - 0.2, by1 - 0.25, bz1 - 0.2, bev=0.06)
            else:
                B('sa_waitin', WOOD, bx0, by1 - 0.35, bz0, bx1, by1, bz1, bev=0.08)
                for zz in (bz0 + 0.5, bz1 - 0.8):
                    B('sa_waitin', IRON, bx0 + 0.3, 0.0, zz, bx1 - 0.3, by1 - 0.35, zz + 0.3, bev=0.03)
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        for yy in (L.UPF - 2.4, 21.6):
            light('point', cx, yy, cz, (0, -1, 0), 0.7, 26, 0, 'fff1df')
            B('sa_glow', LAMP, cx - 0.8, yy + 1.2, cz - 0.8, cx + 0.8, yy + 1.6, cz + 0.8, bev=0.15, kind='neon')
        # a small glazed awning over each forecourt door (overhead, look only)
        fwd = 1 if face == 'x+' else -1                              # (the platform side, which has the canopy)
        for o in opens(q, 'door'):
            if o[1] > 1.0 or (o[3] - o[0]) > (o[5] - o[2]): continue
            out = -1 if (o[0] + o[3]) / 2 < cx else 1
            if out == fwd: continue
            xo = o[0] if out < 0 else o[3]
            B('sa_wait', IRON, min(xo, xo + out * 3.0), 10.0, o[2] - 0.8, max(xo, xo + out * 3.0), 10.3, o[5] + 0.8, bev=0.05)
            B('sa_wait', '9fb0b8', min(xo, xo + out * 2.9), 10.3, o[2] - 0.7, max(xo, xo + out * 2.9), 10.45, o[5] + 0.7, bev=0.0, kind='glass')


def door_leaf(m, t0, t1, y0, y1, a0, a1, along, out):
    """(critic r1 5: "a flat featureless slab on a thin rail") a sliding leaf: vertical boards let in, a frame, a Z brace,
    a handle; along 'z': t0..t1 is its x thickness and a0..a1 its z run; along 'x': t0..t1 is z, a0..a1 is x"""
    def bx(a_, y_, t_, a2, y2, t2):
        return fb(t_, y_, a_, t2, y2, a2) if along == 'z' else fb(a_, y_, t_, a2, y2, t2)
    tf = t1 if out > 0 else t0
    cuts = [bx(a, y0 + 0.5, tf - 0.05 if out > 0 else tf - 1, a + 0.08, y1 - 0.5, tf + 1 if out > 0 else tf + 0.05) for a in [a0 + 0.9 * k for k in range(1, int((a1 - a0) / 0.9))]]
    fcarve(m, '7a6248', [bx(a0, y0, t0, a1, y1, t1)], cuts, bevel=0.06, segs=1, cut_bevel=0.01)
    to0, to1 = (tf - 0.02, tf + 0.12) if out > 0 else (tf - 0.12, tf + 0.02)
    P0 = (lambda a, y: ((to0 + to1) / 2, y, a)) if along == 'z' else (lambda a, y: (a, y, (to0 + to1) / 2))
    # (critic r2 2 and r3 1: "a giant beam / sheet across the yard": five overlapping bevelled boxes threw a vertex to the
    # origin, or to 1e31, on the z-facing doors, FUSE STRAY) the frame is ONE slab with its two panels cut out of it
    tm0, tm1 = min(to0, to1) - 0.5, max(to0, to1) + 0.5
    fcarve(m, '6a543d', [bx(a0, y0, to0, a1, y1, to1)], [bx(a0 + 0.4, y0 + 0.4, tm0, a1 - 0.4, (y0 + y1) / 2 - 0.2, tm1), bx(a0 + 0.4, (y0 + y1) / 2 + 0.2, tm0, a1 - 0.4, y1 - 0.4, tm1)],
           bevel=0.03, segs=1, cut_bevel=0.02)
    # (critic r3 1: the nudge fixed one door and the bevel then tore the other into "a giant sheet across the yard") the Z
    # brace is its own piece with NO bevel: a bevel on rods meeting the frame is what pulled the stray vertex
    fz(m, '6a543d', [frod(P0(a0 + 0.33, y0 + 0.43), P0(a1 - 0.33, (y0 + y1) / 2 - 0.23), 0.16, segs=6), frod(P0(a0 + 0.33, (y0 + y1) / 2 + 0.23), P0(a1 - 0.33, y1 - 0.43), 0.16, segs=6)], bevel=0.0)
    h0, h1 = (to1 - 0.02, to1 + 0.25) if out > 0 else (to0 - 0.25, to0 + 0.02)
    ah = a0 + 0.5 if True else a1
    fz(m, IRON, [bx(ah - 0.08, (y0 + y1) / 2 - 1.0, h0, ah + 0.08, (y0 + y1) / 2 + 1.0, h1)], bevel=0.03, segs=1)

def goods_sheds():
    for (_, q, face) in tags('shed'):
        x0, y0, z0, x1, y1, z1 = q
        brick_building((x0, y0, z0, x1, y1 + 1.01, z1), 'sa_shed', col=BRICK3, floor_col='a9a59c')   # (and its roof slab)
        B('sa_shed', STONE2, x0 - 0.3, y1 - 0.3, z0 - 0.3, x1 + 0.3, y1 + 1.2, z1 + 0.3, bev=0.08)
        # the big doorways: a timber leaf slid open beside each, on an iron track
        for o in opens(q, 'door'):
            ox0, oy0, oz0, ox1, oy1, oz1, kind = o
            if (ox1 - ox0) < (oz1 - oz0):
                out = -1 if (ox0 + ox1) / 2 < (x0 + x1) / 2 else 1
                xo = ox0 if out < 0 else ox1
                w = oz1 - oz0
                la, lb = oz1 + 0.6, oz1 + w + 0.6
                if lb > z1 - 0.5: la, lb = oz0 - w - 0.6, oz0 - 0.6
                la, lb = max(la, z0 + 1.9), min(lb, z1 - 1.9)         # (critic r4: "the leaf runs past the corner quoins")
                xa, xb = (xo - 0.5, xo - 0.1) if out < 0 else (xo + 0.1, xo + 0.5)
                door_leaf('sa_shed', xa, xb, oy0, oy1 + 0.2, la, lb, 'z', out)
                fz('sa_shed', IRON, [fb(xa - (0.1 if out < 0 else 0), oy1 + 0.4, min(oz0, la) - 0.5, xb + (0.1 if out > 0 else 0), oy1 + 0.7, max(oz1, lb) + 0.5)] +
                   [fb(min(xa, xb) - 0.05, oy1 + 0.1, zz - 0.15, max(xa, xb) + 0.05, oy1 + 0.75, zz + 0.15) for zz in (la + 0.6, lb - 0.6)], bevel=0.03, segs=1)
            else:
                out = -1 if (oz0 + oz1) / 2 < (z0 + z1) / 2 else 1
                zo = oz0 if out < 0 else oz1
                w = ox1 - ox0
                la, lb = ox1 + 0.6, ox1 + w + 0.6
                if lb > x1 - 0.5: la, lb = ox0 - w - 0.6, ox0 - 0.6
                la, lb = max(la, x0 + 1.9), min(lb, x1 - 1.9)
                za, zb = (zo - 0.5, zo - 0.1) if out < 0 else (zo + 0.1, zo + 0.5)
                door_leaf('sa_shed', za, zb, oy0, oy1 + 0.2, la, lb, 'x', out)
        light('point', (x0 + x1) / 2, 12.0, (z0 + z1) / 2, (0, -1, 0), 0.7, 26, 0, 'fff1df')


def dock_and_gantry():
    m = 'sa_yard'
    for b in solids('platform'):
        mark(b)
        x0, y0, z0, x1, y1, z1 = b[:6]
        # (critic r1 4: "a placeholder box with a slab top") ONE brick dock wall, courses scored round it, pilasters; ONE
        # stone coping overhanging it with a nosing
        cuts = []
        for yy in [y0 + 0.5 * k for k in range(1, int((y1 - 0.4 - y0) / 0.5))]:
            cuts += [fb(x0 - 1, yy - 0.04, z0 - 1, x1 + 1, yy + 0.04, z0 + 0.05), fb(x0 - 1, yy - 0.04, z1 - 0.05, x1 + 1, yy + 0.04, z1 + 1),
                     fb(x0 - 1, yy - 0.04, z0 + 0.3, x0 + 0.05, yy + 0.04, z1 - 0.3), fb(x1 - 0.05, yy - 0.04, z0 + 0.3, x1 + 1, yy + 0.04, z1 - 0.3)]
        fcarve(m, BRICK2, [fb(x0, y0, z0, x1, y1 - 0.3, z1)], cuts, bevel=0.08, segs=1, cut_bevel=0.01)
        fz(m, STONE2, [fb(x0 - 0.3, y1 - 0.4, z0 - 0.3, x1 + 0.3, y1, z1 + 0.3)] + [fb(xx - 0.5, y0, zz - 0.25, xx + 0.5, y1 - 0.35, zz + 0.25) for xx in (x0 + 0.5, (x0 + x1) / 2, x1 - 0.5) for zz in (z0,)], bevel=0.08, segs=1)
        xe = x1 if abs(x1) < abs(x0) else x0                         # its track-bed side: a timber rubbing strip
        s = 1 if xe == x1 else -1
        B(m, WOOD2, min(xe, xe + s * 0.4), y1 - 1.6, z0, max(xe, xe + s * 0.4), y1 - 0.3, z1, bev=0.06)
    for b in solids('step'):
        if id(b) in DONE: continue
        if b[2] > 60 and b[1] >= -0.01:
            mark(b)
            B(m, STONE3, b[0], b[1], b[2], b[3], b[4] - 0.2, b[5], bev=0.04)
            B(m, STONE2, b[0], b[4] - 0.2, b[2], b[3], b[4], b[5], bev=0.04)
    # the gantry crane: legs braced, a box girder you can stand on, a hoist block hanging over the bed
    for b in solids('iron'):
        if id(b) in DONE: continue
        x0, y0, z0, x1, y1, z1 = b[:6]
        if z0 >= 83.9 and z1 <= 88.1:
            mark(b)
            if y0 >= 17.9:     # the girder
                B(m, IRON, x0, y0, z0 + 0.4, x1, y1, z1 - 0.4, bev=0.1)
                B(m, IRON2, x0 - 0.2, y1 - 0.3, z0, x1 + 0.2, y1, z1, bev=0.05)
                B(m, IRON2, x0 - 0.2, y0, z0, x1 + 0.2, y0 + 0.3, z1, bev=0.05)
                x = x0 + 3.0
                while x < x1 - 1:
                    for zz in (z0 + 0.25, z1 - 0.25):
                        B(m, IRON2, x - 0.15, y0 + 0.3, zz - 0.15, x + 0.15, y1 - 0.3, zz + 0.15, bev=0.0)
                    x += 6.0
                # (critic r1 5: "an unclear lump") the hoist: a crab on the girder, a pulley block, a chain, a hook, a slung
                # crate on two slings, held over the bed
                fz(m, UNDER, [fb(-1.6, y0 - 1.4, 84.9, 1.6, y0 - 0.02, 87.1), FK.cyl(0.6, -0.5, 0.5, segs=14, M=Tr(0, y0 - 2.3, 86.0) @ Matrix.Rotation(math.pi / 2, 4, 'X')),
                              fb(-0.35, y0 - 3.0, 85.7, 0.35, y0 - 1.4, 86.3)], bevel=0.08, segs=1)
                # (critic r2 7: "the chain stops well above the block: the block, slings and crate hang in mid-air") the chain
                # runs from inside the pulley block into a hook block; the slings hang from the hook block's underside
                fz(m, DARK, [frod((0.0, y0 - 2.9, 86.0), (0.0, y0 - 6.0, 86.0), 0.12, segs=6),
                             fb(-0.45, y0 - 7.0, 85.6, 0.45, y0 - 5.9, 86.4),
                             frod((-0.15, y0 - 6.9, 86.0), (-1.1, y0 - 8.2, 85.4), 0.07, segs=5), frod((0.15, y0 - 6.9, 86.0), (1.1, y0 - 8.2, 85.4), 0.07, segs=5),
                             frod((-0.15, y0 - 6.9, 86.0), (-1.1, y0 - 8.2, 86.6), 0.07, segs=5), frod((0.15, y0 - 6.9, 86.0), (1.1, y0 - 8.2, 86.6), 0.07, segs=5)], bevel=0.0)
                crate_body(m, -1.2, y0 - 10.0, 84.9, 1.2, y0 - 8.15, 87.1)
            else:              # a leg
                # (critic r1 6.5: "thin legs") ONE braced leg frame: two stout posts on a foot, cross braces, a cap
                cx = (x0 + x1) / 2
                lg = [fb(x0 + 0.15, y0, zz - 0.75, x1 - 0.15, y1, zz + 0.75) for zz in (z0 + 0.8, z1 - 0.8)]
                lg.append(fb(x0 - 0.4, y0, z0 - 0.3, x1 + 0.4, y0 + 0.8, z1 + 0.3))
                for k in range(3):
                    ya, yb = 1.5 + k * 5.4, 1.5 + (k + 1) * 5.4
                    lg += [frod((cx, ya, z0 + 0.8), (cx, yb, z1 - 0.8), 0.28, segs=6), frod((cx, ya, z1 - 0.8), (cx, yb, z0 + 0.8), 0.28, segs=6)]
                fz(m, IRON, lg, bevel=0.06, segs=1)


# ================================================================ the station hall
def hall():
    (_, q), = tags('hall')
    x0, y0, z0, x1, y1, z1 = q
    m = 'sa_hall'
    # the lantern's hit box sits on the roof (inside the hall's tag box): dress it below, not as a roof slab
    lqs = [t[1] for t in tags('lantern')]
    for lq in lqs:
        for b in solids('roof', lq): mark(b)
    brick_building(q, 'sa_hall', floor_col=TILE)
    # cast-iron columns inside
    for b in solids('brick', q):
        if (b[3] - b[0]) <= 2.01 and (b[5] - b[2]) <= 2.01 and (b[4] - b[1]) > 20:
            mark(b)
            cx, cz = (b[0] + b[3]) / 2, (b[2] + b[5]) / 2
            cyl(m, IRON, cx, 0.0, cz, 0.75, b[4], segs=14, bev=0.05)
            cyl(m, IRON2, cx, 0.0, cz, 1.05, 1.6, segs=14, bev=0.12)
            lathe(m, IRON2, [(0, b[4] - 2.4), (0.8, b[4] - 2.4), (1.4, b[4] - 0.6), (1.4, b[4]), (0, b[4])], cx, 0, cz, segs=14)
    # pilasters on the long faces, a cornice and its coping
    for xx in range(int(x0) + 14, int(x1) - 6, 14):
        if abs(xx) < 4.5:      # (critic r2 7.5: "the cream pilaster still shows as a band right through the face") the one behind
            # the clock stops short of it, its ends tucked under the clock's dark surround
            B(m, STONE2, xx - 0.9, 1.2, z1 - 0.05, xx + 0.9, 18.5 - 3.6, z1 + 0.5, bev=0.08)
            B(m, STONE2, xx - 0.9, 18.5 + 3.6, z1 - 0.05, xx + 0.9, 28.0, z1 + 0.5, bev=0.08)
        else:
            B(m, STONE2, xx - 0.9, 1.2, z1 - 0.05, xx + 0.9, 28.0, z1 + 0.5, bev=0.08)
        B(m, STONE2, xx - 0.9, 1.2, z0 - 0.5, xx + 0.9, 28.0, z0 + 0.05, bev=0.08)
    B(m, STONE, x0 - 0.6, 28.0, z0 - 0.6, x1 + 0.6, 29.2, z1 + 0.6, bev=0.12)
    B(m, STONE2, x0 - 0.3, 29.2, z0 - 0.3, x1 + 0.3, 30.0, z1 + 0.3, bev=0.06)
    # stone arcs over the gallery windows (on the wall above each opening: nothing hangs over the hole)
    for o in opens(q, 'window'):
        ox0, oy0, oz0, ox1, oy1, oz1, kind = o
        if abs(oz1 - z1) > 0.01: continue
        cxw, r = (ox0 + ox1) / 2, (ox1 - ox0) / 2 + 0.6
        for k in range(9):
            a0, a1 = math.pi * k / 9, math.pi * (k + 1) / 9
            pa = Vector((cxw + r * math.cos(a0), oy1 + 0.9 + 0.3 * r * math.sin(a0), z1 + 0.25))
            pb = Vector((cxw + r * math.cos(a1), oy1 + 0.9 + 0.3 * r * math.sin(a1), z1 + 0.25))
            G.tube(m, STONE, [pa, pb], 0.35, segs=6)
    # the clock between the middle windows: a cream face, a dark rim, twelve ticks, two hands (no digits)
    ccx, ccy, r = 0.0, 18.5, 3.0
    cylz(m, DARK, z1 - 0.1, z1 + 0.3, ccx, ccy, r + 0.35, segs=32, bev=0.06)
    fcarve(m, DARK, [FK.cyl(r + 0.95, z1 - 0.05, z1 + 0.7, segs=32, x=ccx, y=ccy)], [], bevel=0.12, segs=2,
           cuts1=[FK.cyl(r + 0.15, z1 + 0.25, z1 + 1.5, segs=32, x=ccx, y=ccy)])   # (critic r1 7: "the face merges with the pilaster": a deep dark surround round it)
    cylz(m, CREAM, z1 + 0.3, z1 + 0.42, ccx, ccy, r, segs=32, bev=0.0)
    for k in range(12):
        a = 2 * math.pi * k / 12
        tx, ty = ccx + (r - 0.45) * math.sin(a), ccy + (r - 0.45) * math.cos(a)
        B(m, DARK, tx - 0.13, ty - 0.13, z1 + 0.42, tx + 0.13, ty + 0.13, z1 + 0.5, bev=0.0)
    for (ang, ln, w) in ((math.radians(-60), 1.6, 0.24), (math.radians(30), 2.4, 0.16)):
        hx, hy = ccx + ln * math.sin(ang), ccy + ln * math.cos(ang)
        G.tube(m, DARK, [Vector((ccx, ccy, z1 + 0.56)), Vector((hx, hy, z1 + 0.56))], w / 2, segs=6)
    # the roof's glazed lantern: an iron frame, glass panes, a slate ridge cap
    for lq in lqs:
        lx0, ly0, lz0, lx1, ly1, lz1 = lq
        B(m, IRON, lx0, ly0, lz0, lx1, ly0 + 0.8, lz1, bev=0.08)
        B(m, '9fb3bb', lx0 + 0.2, ly0 + 0.8, lz0 + 0.2, lx1 - 0.2, ly1 - 0.6, lz1 - 0.2, bev=0.0, kind='glass')
        x = lx0
        while x <= lx1 + 0.01:
            B(m, IRON, x - 0.15, ly0 + 0.8, lz0 - 0.02, x + 0.15, ly1 - 0.55, lz1 + 0.02, bev=0.0)
            x += 4.0
        B(m, SLATE2, lx0 - 0.3, ly1 - 0.6, lz0 - 0.3, lx1 + 0.3, ly1, lz1 + 0.3, bev=0.12)
    # inside: ticket barriers, the kiosk, benches, the gallery's rail, hanging lamps
    for b in solids('iron', q):
        if id(b) in DONE: continue
        mark(b)
        bx0, by0, bz0, bx1, by1, bz1 = b[:6]
        B(m, IRON, bx0, by0, bz0, bx1, by1, bz1, bev=0.1)
        B(m, '8a8f94', bx0 + 0.15, by1 - 0.2, bz0 - 0.3, bx1 - 0.15, by1, bz1 + 0.3, bev=0.05)
    for b in solids('wood', q):
        if id(b) in DONE: continue
        mark(b)
        bx0, by0, bz0, bx1, by1, bz1 = b[:6]
        if by1 - by0 > 5:          # the kiosk
            # (critic r1 6) ONE kiosk: panelled body, its hatch let in, a cream frieze, a roof over a fascia, a counter
            fcarve(m, WOOD2, [fb(bx0, by0, bz0, bx1, by1 - 1.2, bz1)], [fb(bx0 + 0.6, 3.5, bz1 - 0.4, bx1 - 0.6, 5.3, bz1 + 1)] +
                   [fb(bx0 + 0.5, 0.8, zz - 0.06 - (1 if zz == bz0 else 0), bx1 - 0.5, 2.6, zz + 0.06 + (1 if zz == bz1 else 0)) for zz in (bz0, bz1)], bevel=0.12, segs=2, cut_bevel=0.03)
            fall(m, DARK, [fb(bx0 + 0.65, 3.55, bz1 - 0.38, bx1 - 0.65, 5.25, bz1 - 0.33)])
            fcarve(m, CREAM, [fb(bx0 - 0.1, 5.6, bz0 - 0.1, bx1 + 0.1, 6.4, bz1 + 0.1)], [], bevel=0.05, segs=1, cuts1=[fb(bx0 + 0.3, 5, bz0 + 0.3, bx1 - 0.3, 7, bz1 - 0.3)])
            fz(m, SLATE2, [fb(bx0 - 0.8, by1 - 1.2, bz0 - 0.8, bx1 + 0.8, by1, bz1 + 0.8)], bevel=0.2, segs=2)
            fz(m, WOOD, [fb(bx0 - 0.2, 3.05, bz1 - 0.4, bx1 + 0.2, 3.35, bz1 + 1.0)] + [fb(xx - 0.15, 2.2, bz1 - 0.1, xx + 0.15, 3.1, bz1 + 0.8) for xx in (bx0 + 0.6, bx1 - 0.6)], bevel=0.05, segs=1)
        else:                      # benches
            B(m, WOOD, bx0, by1 - 0.35, bz0, bx1, by1, bz1, bev=0.08)
            B(m, WOOD, bx0, by1, bz0, bx1, by1 + 1.6, bz0 + 0.35, bev=0.06)
            for xx in (bx0 + 0.5, bx1 - 0.8):
                B(m, IRON, xx, 0.0, bz0 + 0.3, xx + 0.3, by1 - 0.35, bz1 - 0.3, bev=0.02)
    for r in L.ROT:
        if r[7] != 'rail': continue
        cx, cy, cz, sx, sy, sz = r[:6]
        if not (x0 <= cx <= x1 and z0 <= cz <= z1) or sx < sz: continue
        yb, yt = cy - sy / 2, cy + sy / 2
        cylx(m, IRON, cx - sx / 2, cx + sx / 2, yt - 0.2, cz, 0.16, segs=8, bev=0.0)
        cylx(m, IRON, cx - sx / 2, cx + sx / 2, yb + 1.6, cz, 0.1, segs=8, bev=0.0)
        n = max(1, int(sx / 2.4))
        for i in range(n + 1):
            cyl(m, IRON2, cx - sx / 2 + sx * i / n, yb, cz, 0.08, sy - 0.2, segs=6, bev=0.0)
    for (lx, lz) in ((-40.0, -88.0), (0.0, -78.0), (40.0, -88.0), (-20.0, -94.0), (20.0, -94.0), (0.0, -96.0)):
        # (critic r2 7.5: "thin-wire pendants") ONE chunky lamp: a ceiling plate, a stout drop, a deep housing, a white panel
        fz(m, IRON2, [fb(lx - 0.6, 29.4, lz - 0.6, lx + 0.6, 29.8, lz + 0.6), fb(lx - 0.25, 22.3, lz - 0.25, lx + 0.25, 29.5, lz + 0.25),
                      fb(lx - 1.2, 21.35, lz - 1.2, lx + 1.2, 22.4, lz + 1.2)], bevel=0.12, segs=2)
        B('sa_glow', LAMP, lx - 1.0, 21.2, lz - 1.0, lx + 1.0, 21.42, lz + 1.0, bev=0.06, kind='neon')
        light('point', lx, 20.6, lz, (0, -1, 0), 0.8, 30, 0, 'ffdcb0')


# ================================================================ the footbridge
def footbridge():
    (_, fq), = tags('footbridge')
    x0, y0, z0, x1, y1, z1 = fq
    m = 'sa_fb'
    box_all = (x0 - 0.01, y0 - 0.01, z0 - 1.01, x1 + 0.01, y1 + 0.01, z1 + 1.01)
    roofs_ = []
    for b in L.SOLID:
        if id(b) in DONE or not within(b, box_all): continue
        mark(b)
        bx0, by0, bz0, bx1, by1, bz1, mt = b
        if mt == 'floor':
            B(m, IRON, bx0, by0, bz0, bx1, by1 - 0.3, bz1, bev=0.05)
            n = int((bx1 - bx0) / 1.2)
            for i in range(n):
                a = bx0 + (bx1 - bx0) * i / n
                B(m, WOOD, a + 0.05, by1 - 0.3, bz0 + 0.1, a + (bx1 - bx0) / n - 0.05, by1, bz1 - 0.1, bev=0.03)
        elif mt == 'roof':
            roofs_.append(b)
            B(m, SLATE, bx0, by0, bz0, bx1, by1, bz1, bev=0.15)
            B(m, SOFFIT, bx0 + 0.6, by0 - 0.05, bz0 + 1.0, bx1 - 0.6, by0 + 0.01, bz1 - 1.0, bev=0.0)
        else:   # the side walls: iron panels
            B(m, IRON, bx0, by0, bz0, bx1, by1, bz1, bev=0.04)
    for zf, s in ((z0 - 1.0, -1), (z1 + 1.0, 1)):            # an X brace in each bay under the windows, outside
        x = x0 + 2.0
        while x < x1 - 5.5:
            ya, yb = y0 + 1.6, y0 + 3.3
            G.tube(m, IRON2, [Vector((x, ya, zf + s * 0.12)), Vector((x + 3.6, yb, zf + s * 0.12))], 0.22, segs=8)     # (critic r1: "thin lines")
            G.tube(m, IRON2, [Vector((x, yb, zf + s * 0.12)), Vector((x + 3.6, ya, zf + s * 0.12))], 0.22, segs=8)
            x += 4.0
        fz(m, IRON2, [fb(x0 + 1.6, y0 + 1.3, min(zf, zf + s * 0.35), x1 - 1.6, y0 + 1.6, max(zf, zf + s * 0.35)), fb(x0 + 1.6, y0 + 3.3, min(zf, zf + s * 0.35), x1 - 1.6, y0 + 3.6, max(zf, zf + s * 0.35))], bevel=0.04, segs=1)
    for o in L.OPENS:
        ox0, oy0, oz0, ox1, oy1, oz1, kind = o
        if kind != 'window' or oy0 < y0 or not (z0 - 1.01 <= oz0 and oz1 <= z1 + 1.01): continue
        for (a0, b0, a1, b1) in ((ox0 - 0.3, oy1, ox1 + 0.3, oy1 + 0.3), (ox0 - 0.3, oy0 - 0.3, ox1 + 0.3, oy0)):
            B(m, IRON2, a0, b0, oz0 - 0.1, a1, b1, oz1 + 0.1, bev=0.0)
        n = max(1, int((ox1 - ox0) / 4.0))
        for i in range(1, n):
            xx = ox0 + (ox1 - ox0) * i / n
            B(m, IRON2, xx - 0.12, oy0, oz0 - 0.05, xx + 0.12, oy1, oz1 + 0.05, bev=0.0)
    for b in roofs_:                                          # a gently curved roof look over the flat top
        pts = [(-(b[2] - 0.2), b[4]), (-(b[2] - 0.2), b[4] + 0.2), (-(b[2] + b[5]) / 2, b[4] + 1.4), (-(b[5] + 0.2), b[4] + 0.2), (-(b[5] + 0.2), b[4])]
        plate(m, SLATE2, pts, b[3] - b[0], Tr(b[0], 0, 0) @ Ry(math.pi / 2), bev=0.1)
    # the piers: round iron columns
    for b in solids('iron'):
        if id(b) in DONE: continue
        if 16 < abs((b[0] + b[3]) / 2) < 20 and b[4] > 15 and z0 - 1 < (b[2] + b[5]) / 2 < z1 + 1:
            mark(b)
            cx, cz = (b[0] + b[3]) / 2, (b[2] + b[5]) / 2
            cyl(m, IRON, cx, 0.0, cz, 1.0, b[4], segs=14, bev=0.08)
            cyl(m, IRON2, cx, 0.0, cz, 1.3, 1.4, segs=14, bev=0.1)
            B(m, IRON2, cx - 1.4, b[4] - 1.0, z0, cx + 1.4, b[4], z1, bev=0.1)
            # (critic r1 5: "the pier lands on, or through, the canopy roof") a flashing collar where it passes through
            for (_, cb_) in tags('canopy'):
                if cb_[0] - 1.5 <= cx <= cb_[3] + 1.5 and cb_[2] <= cz <= cb_[5]:
                    fz(m, IRON2, [flathe([(0.98, 0.0), (1.75, 0.0), (1.75, 0.35), (1.3, 0.75), (0.98, 0.75)], cx, cb_[4] - 0.02, cz, segs=16)], bevel=0.03, segs=1)
    # the stairs up from the forecourts: timber treads on iron, the parapets as iron panels with a top rail
    # (critic r2 7: "big square stepped panels each with an X read like a stack of crates") each stair's two parapets: the
    # stepped wall is ONE iron body with upright flutes let in under a raking handrail that follows the treads, and a cap
    # that steps with it in one run
    for (_, sq) in tags('fbstair'):
        walls = []
        for b in L.SOLID:
            if id(b) in DONE or not within(b, sq): continue
            mark(b)
            if b[6] == 'step':     # (critic r1 4: "stacked boxes, thin treads") the treads: thick timber with a nosing
                fz(m, WOOD, [fb(b[0] - 0.12, b[4] - 0.45, b[2] + 0.05, b[3], b[4] + 0.03, b[5] - 0.05)], bevel=0.06, segs=1)
            else:
                walls.append(b)
        st = [b for b in L.SOLID if within(b, sq) and b[6] == 'step']
        if not st: continue
        fz(m, IRON, [prism_z(stair_profile(st, along='x'), min(b[2] for b in st) + 0.02, max(b[5] for b in st) - 0.02)], bevel=0.05, segs=1)
        n_ = len(st)
        mx_ = sum((b[0] + b[3]) / 2 for b in st) / n_
        my_ = sum(b[4] for b in st) / n_
        slope_ = sum(((b[0] + b[3]) / 2 - mx_) * (b[4] - my_) for b in st) / max(1e-6, sum(((b[0] + b[3]) / 2 - mx_) ** 2 for b in st))
        rail_ = lambda x_: my_ + slope_ * (x_ - mx_) + 2.3
        sides = {}
        for b in walls:
            sides.setdefault(round((b[2] + b[5]) / 2, 1), []).append(b)
        for zc_, ws in sides.items():
            ws = sorted(ws, key=lambda b: b[0])
            z0w, z1w = ws[0][2], ws[0][5]
            parts, cuts, rails, caps = [], [], [], []
            for i, b in enumerate(ws):
                parts.append(fb(b[0] - (0.03 if i % 2 else 0.0), b[1], b[2] + (0.02 if i % 2 else 0.0), b[3] + (0.03 if i % 2 else 0.0), b[4] - 0.3, b[5] - (0.02 if i % 2 else 0.0)))
                k_ = max(1, int((b[3] - b[0]) / 0.95))
                pitch_ = (b[3] - b[0] - 0.6) / k_
                for j in range(k_):
                    xa_ = b[0] + 0.3 + j * pitch_ + 0.17
                    xb_ = b[0] + 0.3 + (j + 1) * pitch_ - 0.17
                    top = min(rail_(xa_), rail_(xb_), b[4] - 0.6) - 0.45
                    bot = max(b[1] + 0.8, top - 4.6)
                    if top - bot < 0.8: continue
                    for zf_ in (z0w, z1w):
                        cuts.append(fb(xa_, bot, zf_ - 0.25, xb_, top, zf_ + 0.25))
                caps.append(fb(b[0] - 0.12 - 0.01 * i, b[4] - 0.32, b[2] - 0.15, b[3] + 0.12 + 0.01 * i, b[4] + 0.02, b[5] + 0.15))
                if i + 1 < len(ws):
                    caps.append(fb(b[3] - 0.2, b[4] - 0.3, b[2] - 0.16, b[3] + 0.22, ws[i + 1][4] - 0.05, b[5] + 0.16))
            xa_, xb_ = ws[0][0] + 0.25, ws[-1][3] - 0.25
            for (zf_, sg_) in ((z0w, -1), (z1w, 1)):
                zz = zf_ + sg_ * 0.12
                rails.append(frod((xa_, rail_(xa_), zz), (xb_, rail_(xb_), zz), 0.2, segs=8))
            bm_ = FK.fuse('plastic', IRON, parts, bevel=0.05, segs=1, emit=False)
            K.put(m, 'plastic', IRON, FK.fuse('plastic', IRON, [FK.bm_solid(bm_)], cuts=cuts, bevel=0.03, segs=1, angle=60, clamp=True, emit=False))
            fz(m, IRON2, rails, bevel=0.0)
            fz(m, IRON2, caps, bevel=0.04, segs=1)


# ================================================================ the forecourts: planters, trees, the shelter, kiosks, lamps
PORCH_WALLS = []
def forecourts():
    m = 'sa_court'
    for b in solids('planter'):
        mark(b)
        fcarve(m, STONE2, [fb(b[0], b[1], b[2], b[3], b[4] - 0.25, b[5])], [], bevel=0.2, segs=2, cuts1=[fb(b[0] + 0.45, b[4] - 1.2, b[2] + 0.45, b[3] - 0.45, b[4] + 1, b[5] - 0.45)])
        fcarve(m, STONE, [fb(b[0] - 0.15, b[4] - 0.3, b[2] - 0.15, b[3] + 0.15, b[4], b[5] + 0.15)], [], bevel=0.08, segs=1, cuts1=[fb(b[0] + 0.5, b[4] - 1, b[2] + 0.5, b[3] - 0.5, b[4] + 1, b[5] - 0.5)])
        fall(m, '6b5a48', [flathe([(0.0, 0.0), ((b[3] - b[0]) / 2 - 0.5, 0.0), ((b[3] - b[0]) / 2 - 0.55, 0.25), (0.6, 0.55), (0.0, 0.6)], (b[0] + b[3]) / 2, b[4] - 0.75, (b[2] + b[5]) / 2, segs=20)])
    for k_, b in enumerate(solids('tree')):
        mark(b)
        cx, cz = (b[0] + b[3]) / 2, (b[2] + b[5]) / 2
        # (critic r1 6: "faceted hexagon trees"; the owner's foliage rule: leaf cards) a flared trunk, boughs, a leaf-card crown
        OP.leaf_tree('sa_tree', 'sa_tree', cx, cz, 0.8, 12.8, 6.0, TRUNK, seed=int(abs(cx) * 7 + abs(cz)) + k_, y0=b[1] - 0.3)
    for b in solids('cover'):
        if id(b) in DONE: continue
        mark(b)
        bx0, by0, bz0, bx1, by1, bz1 = b[:6]
        if by1 - by0 > 6:          # the shelter's back wall (critic r1 4: "a fat pillar, a thin pole, three unrelated pieces"):
            # boarding let into ONE timber frame, its posts carrying the roof's beam; the roof: below
            cuts = [fb(bx0 - 1, y - 0.06, bz0 - 1, bx1 + 1, y + 0.06, bz0 + 0.06) for y in [0.8 + 1.2 * k for k in range(int((by1 - 1.3) / 1.2))]]
            cuts += [fb(bx0 - 1, y - 0.06, bz1 - 0.06, bx1 + 1, y + 0.06, bz1 + 1) for y in [0.8 + 1.2 * k for k in range(int((by1 - 1.3) / 1.2))]]
            fcarve(m, WOOD2, [fb(bx0 + 0.4, by0, bz0, bx1 - 0.4, by1, bz1)], cuts, bevel=0.08, segs=1, cut_bevel=0.01)
            PORCH_WALLS.append(b)
        else:                      # (critic r1 4: "a plain green box with a slab lid") a news kiosk: ONE painted body, its
            # serving hatch let in with a counter flap, panelled sides, a hipped roof over a deep fascia (no papers, no words)
            # (critic r2 7: "the hatch faces neither spawn: from both it is a plain green box") the hatch faces the forecourt
            # and its spawn; the ends and the back get deep panels, the fascia is a cream frieze
            hx_ = bx0 if bx0 < 0 else bx1
            sg_ = -1 if bx0 < 0 else 1
            cuts = [fb(hx_ - sg_ * 0.35 - (0 if sg_ > 0 else 1.0), 1.4, bz0 + 1.0, hx_ - sg_ * 0.35 + (1.0 if sg_ > 0 else 0), 2.75, bz1 - 1.0)]
            for zz in (bz0, bz1):
                cuts.append(fb(bx0 + 0.5, 0.8, zz - 0.15 - (1 if zz == bz0 else 0), bx1 - 0.5, by1 - 1.4, zz + 0.15 + (1 if zz == bz1 else 0)))
            hb_ = bx1 if sg_ < 0 else bx0
            zm_ = (bz0 + bz1) / 2
            for (za_, zb_) in ((bz0 + 0.6, zm_ - 0.3), (zm_ + 0.3, bz1 - 0.6)):
                cuts.append(fb(hb_ - 0.15 if sg_ < 0 else hb_ - 1, 0.8, za_, hb_ + 1 if sg_ < 0 else hb_ + 0.15, by1 - 1.4, zb_))
            fcarve(m, '6f7d70', [fb(bx0, by0, bz0, bx1, by1 - 0.5, bz1)], cuts, bevel=0.15, segs=2, cut_bevel=0.03)
            fall(m, DARK, [fb(min(hx_ - sg_ * 0.33, hx_ - sg_ * 0.29), 1.45, bz0 + 1.05, max(hx_ - sg_ * 0.33, hx_ - sg_ * 0.29), 2.7, bz1 - 1.05)])
            fz(m, WOOD, [fb(min(hx_ - sg_ * 0.4, hx_ + sg_ * 0.9), 1.25, bz0 + 0.8, max(hx_ - sg_ * 0.4, hx_ + sg_ * 0.9), 1.5, bz1 - 0.8)] +
                        [fb(min(hx_, hx_ + sg_ * 0.75), 0.6, zz - 0.1, max(hx_, hx_ + sg_ * 0.75), 1.3, zz + 0.1) for zz in (bz0 + 1.2, bz1 - 1.2)], bevel=0.05, segs=1)
            hip = FK.lathe_solid([(0.0, 0.0), (1.0, 0.0), (1.0, 0.35), (0.25, 1.3), (0.0, 1.35)], segs=4, M=Tr((bx0 + bx1) / 2, by1 - 0.55, (bz0 + bz1) / 2) @ UP @ Matrix.Rotation(math.pi / 4, 4, 'Z') @ Matrix.Diagonal(((bx1 - bx0) / 2 * 1.414 + 0.7, (bz1 - bz0) / 2 * 1.414 + 0.7, 1.0, 1.0)))
            fz(m, SLATE2, [hip], bevel=0.06, segs=1)
            fz(m, CREAM, [fb(bx0 - 0.15, by1 - 1.1, bz0 - 0.15, bx1 + 0.15, by1 - 0.45, bz1 + 0.15)], bevel=0.06, segs=1)
    for b in solids('roof'):
        if id(b) in DONE: continue
        if b[4] < 12:              # the shelter's roof: a slate slab over ONE timber frame (a beam round its edge, posts at
            mark(b)                # its open front and at the back wall's ends, knee braces), all one piece
            fz(m, SLATE2, [fb(b[0] - 0.3, b[1] + 0.25, b[2] - 0.3, b[3] + 0.3, b[4], b[5] + 0.3)], bevel=0.12, segs=2)
            zf = b[5] if abs(b[5]) > abs(b[2]) else b[2]
            sf = 1 if zf > 0 else -1
            fr = [fb(b[0] - 0.1, b[1] - 0.55, b[2] - 0.1, b[3] + 0.1, b[1] + 0.3, b[2] + 0.4), fb(b[0] - 0.1, b[1] - 0.55, b[5] - 0.4, b[3] + 0.1, b[1] + 0.3, b[5] + 0.1),
                  fb(b[0] - 0.1, b[1] - 0.55, b[2] + 0.3, b[0] + 0.4, b[1] + 0.3, b[5] - 0.3), fb(b[3] - 0.4, b[1] - 0.55, b[2] + 0.3, b[3] + 0.1, b[1] + 0.3, b[5] - 0.3)]
            for xx in (b[0] + 0.5, b[3] - 0.5):
                zp = zf - sf * 0.5
                fr.append(fb(xx - 0.4, 0.0, zp - 0.4, xx + 0.4, b[1] - 0.4, zp + 0.4))
                fr.append(frod((xx, b[1] - 2.6, zp), (xx, b[1] - 0.4, zp - sf * 2.2), 0.18, segs=6))
            for w_ in [w for w in PORCH_WALLS if w[0] >= b[0] - 0.1 and w[3] <= b[3] + 0.1]:
                for xx in (w_[0] + 0.4, w_[3] - 0.4):
                    fr.append(fb(xx - 0.42, 0.0, w_[2] - 0.15, xx + 0.42, b[1] - 0.4, w_[5] + 0.15))
                    fr.append(frod((xx, b[1] - 2.4, (w_[2] + w_[5]) / 2), (xx, b[1] - 0.4, b[2] + 0.6 if sf > 0 else b[5] - 0.6), 0.18, segs=6))
            fz(m, WOOD2, fr, bevel=0.06, segs=1)
    for b in solids('wood'):
        if id(b) in DONE: continue
        mark(b)
        bx0, by0, bz0, bx1, by1, bz1 = b[:6]
        # (critic r1 6: "a small bench") ONE bench: slats on iron ends with arms, a back
        longx = (bx1 - bx0) >= (bz1 - bz0)
        fz(m, WOOD, [fb(bx0, by1 - 0.4, bz0, bx1, by1, bz1)] + ([fb(bx0, by1 + 0.4, bz1 - 0.3, bx1, by1 + 1.8, bz1 + 0.05)] if longx else [fb(bx1 - 0.3, by1 + 0.4, bz0, bx1 + 0.05, by1 + 1.8, bz1)]), bevel=0.1, segs=2)
        ends = [(bx0 + 0.3, bz0, bx0 + 0.6, bz1), (bx1 - 0.6, bz0, bx1 - 0.3, bz1)] if longx else [(bx0, bz0 + 0.3, bx1, bz0 + 0.6), (bx0, bz1 - 0.6, bx1, bz1 - 0.3)]
        fz(m, IRON, [fb(a0, 0.0, c0, a1, by1 + 0.9, c1) for (a0, c0, a1, c1) in ends], bevel=0.05, segs=1)
    for (_, (x, top, z)) in tags('lamppost'):
        for b in solids('iron'):
            if abs((b[0] + b[3]) / 2 - x) < 0.01 and abs((b[2] + b[5]) / 2 - z) < 0.01: mark(b)
        # (critic r1 5: "a needle-thin post, a tiny head") a fluted post on a moulded base, a ladder bar, a lantern with a
        # hood, a finial: ONE iron piece; the glow inside it
        fz(m, IRON, [flathe([(0.0, 0.0), (0.85, 0.0), (0.85, 0.5), (0.6, 0.8), (0.55, 1.8), (0.38, 2.4), (0.32, top - 2.3), (0.45, top - 2.0), (0.0, top - 2.0)], x, 0.0, z, segs=12),
                     frod((x - 1.1, top - 2.6, z), (x + 1.1, top - 2.6, z), 0.12, segs=6),
                     flathe([(0.0, 0.0), (0.75, 0.0), (0.75, 0.25), (0.0, 0.25)], x, top - 2.15, z, segs=8),
                     flathe([(0.0, 0.0), (1.05, 0.0), (1.05, 0.2), (0.45, 0.85), (0.18, 1.0), (0.22, 1.35), (0.0, 1.5)], x, top - 0.35, z, segs=8)] +
                    [fb(x + dx * 0.62 - 0.07, top - 2.0, z + dz * 0.62 - 0.07, x + dx * 0.62 + 0.07, top - 0.3, z + dz * 0.62 + 0.07) for (dx, dz) in ((-1, -1), (1, -1), (-1, 1), (1, 1))], bevel=0.0)
        B('sa_glow', LAMP, x - 0.55, top - 1.85, z - 0.55, x + 0.55, top - 0.4, z + 0.55, bev=0.1, kind='neon')
        light('point', x, top - 1.6, z, (0, -1, 0), 0.8, 26, 0, 'ffdcb0')


# ================================================================ the town round it (look only, past the wall box's step)
def town():
    m = 'sa_town'
    X, Z = L.X_EDGE, L.Z_EDGE

    def terrace(x0, z0, x1, z1, h, along_x, front):
        col = [BRICK, BRICK2, 'a3826c', 'b8ad9a'][int(rnd.random() * 4)]
        B(m, col, x0, 0.0, z0, x1, h, z1, bev=0.3)
        if along_x:
            pts = [(-(z0 - 0.8), h - 0.2), (-(z0 - 0.8), h + 0.3), (-(z0 + z1) / 2, h + 7.0), (-(z1 + 0.8), h + 0.3), (-(z1 + 0.8), h - 0.2)]
            plate(m, SLATE, pts, (x1 - x0) + 1.6, Tr(x0 - 0.8, 0, 0) @ Ry(math.pi / 2), bev=0.1)
            n = max(1, int((x1 - x0) / 14))
            for i in range(n):
                cxx = x0 + (x1 - x0) * (i + 0.5) / n
                B(m, BRICK2, cxx - 0.9, h + 3.0, (z0 + z1) / 2 - 0.9, cxx + 0.9, h + 9.0, (z0 + z1) / 2 + 0.9, bev=0.15)
            zf = z0 if front < 0 else z1
            for yy in (3.0, h * 0.55):
                xx = x0 + 3.0
                while xx < x1 - 4.0:
                    B(m, '50565c', xx, yy, zf - 0.06, xx + 2.4, yy + 3.2, zf + 0.06, bev=0.0)
                    xx += 6.0
        else:
            pts = [(x0 - 0.8, h - 0.2), (x0 - 0.8, h + 0.3), ((x0 + x1) / 2, h + 7.0), (x1 + 0.8, h + 0.3), (x1 + 0.8, h - 0.2)]
            plate(m, SLATE, pts, (z1 - z0) + 1.6, Tr(0, 0, z0 - 0.8), bev=0.1)
            xf = x0 if front < 0 else x1
            for yy in (3.0, h * 0.55):
                zz = z0 + 3.0
                while zz < z1 - 4.0:
                    B(m, '50565c', xf - 0.06, yy, zz, xf + 0.06, yy + 3.2, zz + 2.4, bev=0.0)
                    zz += 6.0

    for s in (-1, 1):
        x = -X - 20
        while x < X + 20:
            w = 40 + 30 * rnd.random()
            if s > 0 and x < 30 and x + w > -30: x += w + 10; continue      # (the line out of town, south)
            d = 18 + 8 * rnd.random()
            za = s * (Z + 46 + 10 * rnd.random())
            terrace(x, min(za, za + s * d), x + w, max(za, za + s * d), 14 + 10 * rnd.random(), True, -s)
            x += w + 8 + 10 * rnd.random()
    for s in (-1, 1):
        z = -Z - 10
        while z < Z + 10:
            d = 36 + 24 * rnd.random()
            w = 18 + 8 * rnd.random()
            xa = s * (X + 46 + 10 * rnd.random())
            terrace(min(xa, xa + s * w), z, max(xa, xa + s * w), z + d, 14 + 10 * rnd.random(), False, -s)
            z += d + 8 + 10 * rnd.random()
    for k in range(46):
        a = 2 * math.pi * k / 46 + rnd.random() * 0.1
        rx, rz = (X + 32) * math.cos(a), (Z + 32) * math.sin(a)
        if abs(rx) < 14 and rz > 0: continue
        OP.leaf_tree('sa_tree', 'sa_tree', rx, rz, 0.9, 13.0, 6.5, TRUNK, seed=2400 + k)      # (critic r1 6: "faceted hexagon trees"; the owner's rule: leaf cards)
    z = Z + 40
    while z < 600:                                           # telegraph poles along the line out of town
        cyl('sa_far', '6e5a46', 12.0, 0.0, z, 0.3, 14.0, segs=6, bev=0.0)
        B('sa_far', '6e5a46', 10.6, 12.6, z - 0.15, 13.4, 13.0, z + 0.15, bev=0.0)
        z += 40.0
    for k in range(16):                                      # low hills in the haze
        a = 2 * math.pi * k / 16 + rnd.random() * 0.2
        rr = 600 + 200 * rnd.random()
        K.blob('sa_far', '8a9a78' if k % 2 else '7f9070', rr * math.cos(a), -10, rr * math.sin(a) * 0.9, 90 + 60 * rnd.random(), sy=0.32, sub=2)


# ================================================================ build
ground(); track(); train(); canopies(); platform_bits(); crates(); waiting_rooms(); goods_sheds(); dock_and_gantry(); hall()
footbridge(); forecourts(); town()
left = [b for b in L.SOLID if id(b) not in DONE]
from collections import Counter as _C
print('UNDRESSED', len(left), _C(b[6] for b in left), left[:6])
solid = [(b[0], b[1], b[2], b[3], b[4], b[5]) + HIT[b[6]] for b in L.HIT_SOLID]
rotb = [(r[0], r[1], r[2], r[3], r[4], r[5], r[6]) + HIT[r[7]] + (r[8],) for r in L.HIT_ROT]
INFO.update(L.WALLBOX)
import roofs
solid, rotb, _roofs = roofs.open_up(solid, rotb, L.LID, K.PIECES)
print('ROOFS', _roofs)
K.write_layout(LAYOUT, INFO, solid, [], [tuple(p) for p in L.SPAWNS], L.TEAM, water=[], src='tools/roblox/station_arena_models.py', rot=rotb)
_tri = {}
for (mname, key), items in K.PIECES.items():
    _tri[mname] = _tri.get(mname, 0) + sum(sum(len(f.verts) - 2 for f in bm.faces) for bm, M in items)
print('TRIS BY MODEL', sorted(_tri.items(), key=lambda kv: -kv[1]), 'TOTAL', sum(_tri.values()))
VIEWS = [
    ('over', (-190, 130, 170), (0, 0, -10), 22),
    ('att_out', (-134, 6, 0), (0, 6, 0), 22),
    ('def_out', (134, 6, 0), (0, 6, 0), 22),
    ('platform', (-24, 6, 40), (-4, 6, -30), 22),
    ('carriage', (0.0, 5.6, -19.0), (0.0, 4.0, 14.0), 16),
    ('footbridge', (-38, 25.5, -43), (30, 22, -43), 18),
    ('hall', (-50, 7, -94), (40, 12, -76), 18),
    ('gallery', (-40, 17.6, -77), (20, 8, -40), 20),
    ('yard', (-80, 8, 60), (-20, 6, 90), 22),
    ('canopy_top', (-28, 18, 50), (-14, 12, -40), 20),
    ('train_side', (-26, 7, 30), (0, 5, -10), 26),
    ('train_end', (-14, 9, 70), (0, 4, 50), 30),
    ('train_low', (-18, 2, -8), (0, 2, -40), 26),
]
_pick = [f.split('=', 1)[1].split(',') for f in K.FLAGS if f.startswith('--views=')]
if _pick: VIEWS = [v for v in VIEWS if v[0] in _pick[0]]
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
K.finish('station_arena', OUT_DIR, PREVIEW if '--no-preview' not in K.FLAGS else None, VIEWS, prefix='station', sky=(0.86, 0.74, 0.62), sun_rot=(64, 0, -20), sun_energy=2.8)
