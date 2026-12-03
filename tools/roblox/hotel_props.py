# The hotel lobby's props rebuilt as one-piece models (3 Dec 2026, the prop audit: the owner, "can they be one piece? it
# looks ugly when you can tell they're like 3 different pieces, and they're not even aligned correctly"). Critic scores
# before: sconce 2, chandelier 2, coffer 2, palm 3, wall panel 3, table 4, newel 4, fountain 4. Each colour of a model is
# ONE closed body (fusekit.fuse), so nothing reads as stacked pillows. Same footprints, pivots and wall/ceiling anchors as
# hotel_models' old pieces, so HubHotel places them unchanged. hotel_models.py builds these through hotel_props.
# structkit frame: z up, the front faces -Y (Roblox +Z), the floor or the wall/ceiling anchor as noted per piece.
#   run alone: blender -b --factory-startup -P tools/roblox/hotel_props.py -- <out_dir>   (ht_props.glb, these 8 only)
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Matrix, Vector
from structkit import *
import fusekit as F

CREAM, CREAM2, STONE, STONE2 = 'e3d9c7', 'd2c6b2', 'cdc2b1', 'b5aa98'
WOOD, WOOD2, BRASS, DARK = '6e5340', '5b4434', 'a89466', '3a3530'
POT, LEAF, LEAF2, TRUNK, SOIL = 'b8a48a', '4f7044', '5f7a4c', '7a6a55', '4a4038'
WARM, WATER, SHADE = 'ffe2b8', '9fbcc0', 'efe6d2'

def table():
    """ht_table, 4.4 x 2.6 x 1.3, its foot on the floor: one wood body, the top, an apron and four square legs joined"""
    hw, hd, top = 2.2, 1.3, 1.3
    parts = [F.box(-hw, -hd, top - 0.21, hw, hd, top, bevel=0.09),                      # the top (critic r2: rounder edge)
             F.box(-hw + 0.22, -hd + 0.22, top - 0.5, hw - 0.22, hd - 0.22, top - 0.2, bevel=0.04)]  # the apron
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (hw - 0.42), sy * (hd - 0.42)
            parts.append(F.box(x - 0.17, y - 0.17, 0.0, x + 0.17, y + 0.17, top - 0.2, bevel=0.05))
    parts.append(F.box(-hw + 0.3, -hd + 0.3, 0.26, hw - 0.3, hd - 0.3, 0.4, bevel=0.04))  # the shelf, through the legs
    F.fuse('wood', WOOD, parts, mode='before')

def sconce():
    """ht_sconce, a wall lamp: its middle at the origin, the wall at y 0 (the plate from y -0.2 to 0). A brass plate and a
    swan-neck arm as one piece, holding a smooth shade clear of the wall, the bulb's glow under it"""
    p = [F.box(-0.4, -0.2, -0.66, 0.4, 0.0, 0.46, bevel=0.1)]                             # the plate (as wide as the shade)
    def bez(a, b, c, d, n=10):
        return [tuple(((1 - s) ** 3) * a[k] + 3 * ((1 - s) ** 2) * s * b[k] + 3 * (1 - s) * s * s * c[k] + s ** 3 * d[k] for k in range(3)) for s in [i / n for i in range(n + 1)]]
    arm = bez((0, -0.12, -0.32), (0, -0.75, -0.4), (0, -0.8, 0.0), (0, -0.8, 0.36))       # the swan neck, into the cup's middle
    p.append(_tube(arm, [0.1] * len(arm), segs=12))
    p.append(F.lathe_solid([(0.0, 0.3), (0.15, 0.3), (0.21, 0.44), (0.0, 0.44)], segs=14, M=Matrix.Translation((0, -0.8, 0))))  # the cup
    F.fuse('plastic', BRASS, p, bevel=0.03, segs=2, angle=40)
    F.fuse('plastic', SHADE, [F.lathe_solid([(0.0, 0.46), (0.36, 0.46), (0.26, 0.88), (0.0, 0.88)], segs=40, M=Matrix.Translation((0, -0.8, 0)))], bevel=0.05, segs=3)
    F.emit_all('neon', WARM, [F.cyl(0.3, 0.42, 0.47, 0, -0.8, segs=20)])                  # the glow on the shade's underside

def coffer():
    """ht_coffer, one 14 x 16 ceiling cell, its top at z 0 (hung under a ceiling): ONE mitred frame of beams 1.4 wide
    and 2.0 deep round a recessed field, a square lamp housing centred in the field with a warm panel in it"""
    F.fuse('plastic', CREAM, [F.box(-7.0, -8.0, -2.0, 7.0, 8.0, 0.0)],
           cuts=[F.box(-5.6, -6.6, -3.0, 5.6, 6.6, -0.35)], bevel=0.22, segs=3)
    F.fuse('plastic', CREAM2, [F.box(-2.9, -2.9, -0.95, 2.9, 2.9, -0.3)], cuts=[F.box(-2.3, -2.3, -1.5, 2.3, 2.3, -0.6)], bevel=0.12, segs=2)
    F.emit_all('neon', WARM, [F.box(-2.3, -2.3, -0.62, 2.3, 2.3, -0.5)])

def wallpanel():
    """ht_wallpanel, a raised moulded panel 6 wide and 10 high for a bare plaster field: its foot at the origin, the wall
    at y 0. One body: a frame block with the field let into it"""
    F.fuse('plastic', CREAM, [F.box(-3.0, -0.35, 0.0, 3.0, 0.0, 10.0, bevel=0.12)],
           cuts=[F.box(-2.35, -0.6, 0.65, 2.35, -0.07, 9.35, bevel=0.07)], mode='before')   # (critic r2: twice as deep)

def newel():
    """ht_newel, a newel post 1.8 x 1.8 x 3.9: plinth, shaft, a neck and the cap as one body"""
    cap = F.prism_solid([(-0.9, 0.0), (0.9, 0.0), (1.05, 0.18), (1.05, 0.5), (-1.05, 0.5), (-1.05, 0.18)], -1.05, 1.05, M=Matrix.Translation((0, 0, 3.4)))
    cap2 = F.prism_solid([(-0.9, 0.0), (0.9, 0.0), (1.05, 0.18), (1.05, 0.5), (-1.05, 0.5), (-1.05, 0.18)], -1.05, 1.05, M=Matrix.Translation((0, 0, 3.4)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'))
    F.fuse('plastic', CREAM, [F.box(-1.0, -1.0, 0.0, 1.0, 1.0, 0.42), F.box(-0.8, -0.8, 0.0, 0.8, 0.8, 3.3),
                              F.box(-0.9, -0.9, 3.12, 0.9, 0.9, 3.42), cap, cap2], bevel=0.14, segs=3)   # (critic r2: the cap slimmer, chamfered under)

def _tube(pts, radii, segs=10):
    """a closed tapering tube through 3D points (the palm's trunk): one ring per point, capped"""
    bm = bmesh.new()
    rings = []
    u = None
    for i, (p, r) in enumerate(zip(pts, radii)):
        p = Vector(p)
        d = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        if u is None:                                     # (the first ring's frame; then carried along, no flips)
            a = Vector((1, 0, 0)) if abs(d.x) < 0.9 else Vector((0, 1, 0))
            u = d.cross(a).normalized()
        else:
            u = (u - d * u.dot(d)).normalized()
        v = d.cross(u).normalized()
        rings.append([bm.verts.new(p + (u * math.cos(2 * math.pi * k / segs) + v * math.sin(2 * math.pi * k / segs)) * r) for k in range(segs)])
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(segs):
            bm.faces.new((a_[k], a_[(k + 1) % segs], b_[(k + 1) % segs], b_[k]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    return F.bm_solid(bm)

def _frond(base, yaw, length, width, droop, lift=0.5, notch=False):
    """one leaf card: a strip along an arc out of the crown, folded down its middle (a shallow V) and 0.08 thick,
    tapering to a point; a closed solid"""
    bm = bmesh.new()
    n = 17 if notch else 9
    top, bot = [], []
    for i in range(n + 1):
        t = i / n
        x = length * t
        z = lift * length * t - droop * length * t * t
        w = max(0.04, width * math.sin(math.pi * min(0.97, 0.15 + t * 0.95)) * (1 - 0.15 * t))
        if notch and 0 < i < n: w *= 0.78 if i % 2 else 1.0                                 # (the leaflets: a toothed edge, half the depth, critic r4)
        fold = 0.18 * w
        row_t, row_b = [], []
        for (s, f) in ((-1, 0.0), (0, 1.0), (1, 0.0)):
            row_t.append(Vector((x, s * w, z + fold * f)))
            row_b.append(Vector((x, s * w, z + fold * f - 0.08)))
        top.append(row_t); bot.append(row_b)
    M = Matrix.Translation(base) @ Matrix.Rotation(yaw, 4, 'Z')
    T_ = [[bm.verts.new(M @ v) for v in r] for r in top]
    B_ = [[bm.verts.new(M @ v) for v in r] for r in bot]
    for i in range(n):
        for k in range(2):
            bm.faces.new((T_[i][k], T_[i + 1][k], T_[i + 1][k + 1], T_[i][k + 1]))
            bm.faces.new((B_[i][k + 1], B_[i + 1][k + 1], B_[i + 1][k], B_[i][k]))
        for k in (0, 2):
            bm.faces.new((T_[i][k], B_[i][k], B_[i + 1][k], T_[i + 1][k]) if k == 0 else (T_[i][k], T_[i + 1][k], B_[i + 1][k], B_[i][k]))
    bm.faces.new((T_[0][0], T_[0][1], T_[0][2], B_[0][2], B_[0][1], B_[0][0]))
    bm.faces.new((T_[n][2], T_[n][1], T_[n][0], B_[n][0], B_[n][1], B_[n][2]))
    return F.bm_solid(bm)

def palm():
    """ht_palm, about 8 high in a big pot: a curved tapering trunk out of the pot's middle, leaf-card fronds arching off
    the crown (the owner's foliage rule), the soil just under the pot's rim"""
    F.fuse('plastic', POT, [F.lathe_solid([(0.0, 0.0), (1.2, 0.0), (1.55, 1.9), (1.75, 2.0), (1.75, 2.4), (1.5, 2.4), (1.5, 2.2), (0.0, 2.2)], segs=24)], bevel=0.06, segs=2)
    F.emit_all('plastic', SOIL, [F.cyl(1.5, 2.05, 2.25, segs=24)])
    pts = [(0.0, 0.0, 2.0), (0.05, 0.0, 3.4), (0.15, 0.0, 4.8), (0.28, 0.0, 6.0), (0.38, 0.0, 6.9)]   # (critic r2: the crown over the pot)
    rad = [0.62, 0.56, 0.5, 0.44, 0.4]                                                    # (critic r3: 1.5x thicker)
    F.emit_all('plastic', TRUNK, [_tube(pts, rad, segs=12)])
    crown = Vector((0.38, 0.0, 6.8))
    fr = []
    for i in range(12):                                                                   # (critic r3: varied: 4 near upright, the rest lower)
        yaw = i * 2 * math.pi / 12 + (0.13 if i % 2 else 0.0)
        up = i % 3 == 0
        ln = (2.6 + (i % 2) * 0.4) if up else (3.4 + (i % 4) * 0.35)
        fr.append((i, _frond(crown, yaw, ln, 0.66 if up else 0.72, droop=(0.55 if up else 1.05 + 0.08 * (i % 2)), lift=(1.7 if up else 0.95), notch=True)))   # (critic r4: none runs down the trunk)
    F.emit_all('plastic', LEAF, [f for i, f in fr if i % 2 == 0])
    F.emit_all('plastic', LEAF2, [f for i, f in fr if i % 2 == 1] + [F.lathe_solid([(0.0, 6.55), (0.42, 6.6), (0.3, 7.15), (0.0, 7.2)], segs=12, M=Matrix.Translation((0.38, 0, 0)))])

def chandelier():
    """ht_chandelier, about 9 across and 1.8 deep under the ceiling (z 0 down to -1.8, the hub's sight-line rule): a
    canopy and a short stem, a turned central body, eight chunky arms that curve down and out and rise to a candle cup
    with a bulb, a finial under it. No outer ring (critic: a ring with spokes reads as a wheel or a saucer)"""
    R = 4.0
    br = [F.lathe_solid([(0.0, -0.3), (0.9, -0.3), (1.2, -0.12), (1.2, 0.0), (0.0, 0.0)], segs=28)]          # the canopy
    br.append(F.cyl(0.2, -0.6, -0.25, segs=14))                                                          # the stem
    br.append(F.lathe_solid([(0.0, -1.3), (0.4, -1.3), (0.82, -1.24), (1.12, -1.08), (1.2, -0.92), (1.08, -0.76), (0.7, -0.64), (0.45, -0.58), (0.5, -0.5), (0.0, -0.48)], segs=36))  # the urn, a rounded bulge (critic r5)
    br.append(F.lathe_solid([(0.0, -1.8), (0.1, -1.72), (0.3, -1.62), (0.4, -1.5), (0.34, -1.38), (0.2, -1.3), (0.24, -1.26), (0.0, -1.24)], segs=24))   # its drop: a ball and a point (critic r5)
    def bez(a, b, c, d, n=12):
        return [tuple(((1 - s) ** 3) * a[k] + 3 * ((1 - s) ** 2) * s * b[k] + 3 * (1 - s) * s * s * c[k] + s ** 3 * d[k] for k in range(3)) for s in [i / n for i in range(n + 1)]]
    tips = []
    for i in range(8):
        a = i * math.pi / 4 + math.pi / 8
        u = (math.cos(a), math.sin(a))
        P = lambda r, z: (r * u[0], r * u[1], z)
        br.append(_tube(bez(P(0.7, -1.05), P(2.3, -1.66), P(R - 0.1, -1.62), P(R, -1.1)), [0.22] * 13, segs=12))   # (rooted inside the urn)   # the arm: out, down, up to the cup
        br.append(F.lathe_solid([(0.0, -1.2), (0.16, -1.2), (0.28, -0.98), (0.26, -0.9), (0.0, -0.9)], segs=12, M=Matrix.Translation(P(R, 0))))  # the cup
        br.append(F.lathe_solid([(0.0, -0.95), (0.42, -0.95), (0.46, -0.88), (0.0, -0.86)], segs=16, M=Matrix.Translation(P(R, 0))))   # its drip pan (critic r4)
        tips.append(P(R, 0))
    F.emit_all('plastic', BRASS, br)              # (the arms plunge into the body and the cups: one piece without a boolean,
                                                  # which failed on eight tubes meeting the turned body)
    F.emit_all('neon', WARM, [F.lathe_solid([(0.0, -0.92), (0.17, -0.86), (0.2, -0.7), (0.12, -0.56), (0.0, -0.52)], segs=12, M=Matrix.Translation(p)) for p in tips])   # the bulbs

def fountain():
    """ht_fountain, the lobby's centre: a basin 18 across with a raised wall 1.8 high and water in it, a column with
    two thick bowls, water standing in each; the stone is one body"""
    st = [F.lathe_solid([(0.0, 0.0), (9.0, 0.0), (9.0, 1.45), (8.75, 1.8), (7.85, 1.8), (7.6, 1.45), (7.6, 0.4), (0.0, 0.4)], segs=48)]
    st.append(F.lathe_solid([(0.0, 0.3), (2.3, 0.3), (2.3, 1.1), (1.8, 1.6), (1.45, 2.6), (1.4, 3.9), (1.7, 4.3), (0.0, 4.3)], segs=32))   # the pedestal
    st.append(F.lathe_solid([(0.0, 3.9), (0.9, 3.9), (1.9, 4.2), (2.9, 4.65), (3.6, 5.2), (3.95, 5.55), (3.95, 6.05), (3.55, 6.1), (3.3, 5.8), (0.0, 5.6)], segs=40))  # bowl 1 (a real bowl)
    st.append(F.lathe_solid([(0.0, 5.5), (0.95, 5.5), (0.75, 6.4), (0.7, 7.3), (0.95, 7.55), (0.0, 7.55)], segs=24))
    st.append(F.lathe_solid([(0.0, 7.4), (0.6, 7.4), (1.3, 7.62), (1.95, 8.0), (2.35, 8.35), (2.35, 8.7), (2.0, 8.72), (1.8, 8.45), (0.0, 8.35)], segs=32))  # bowl 2
    st.append(F.lathe_solid([(0.0, 8.3), (0.45, 8.3), (0.35, 9.5), (0.6, 9.75), (0.0, 10.1)], segs=14))                  # the finial
    F.fuse('plastic', STONE, st, bevel=0.08, segs=2)
    F.emit_all('glass', WATER, [F.cyl(7.62, 0.38, 1.35, segs=48), F.cyl(3.4, 5.55, 5.85, segs=36), F.cyl(1.9, 8.3, 8.48, segs=28)])

BUILDS = (('ht_table', table), ('ht_sconce', sconce), ('ht_coffer', coffer), ('ht_wallpanel', wallpanel),
          ('ht_newel', newel), ('ht_palm', palm), ('ht_chandelier', chandelier), ('ht_fountain', fountain))

if __name__ == '__main__':
    reset()
    for name, fn in BUILDS:
        fn(); keep(name)
    export_all('ht_props.glb')
