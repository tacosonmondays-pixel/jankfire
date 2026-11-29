# Stylised toy cars in Rivals' language (main, 28 Nov 2026, after the owner: "Car looks ugly too vehicles need to look
# better!!": "build a new hatchback from scratch ... hard-surface stylised low poly, chamfered facets, bold flat colour
# blocks, toy-solid proportions"). Built from scratch in the arena kit (flat colours, no textures, few triangles):
#   - the body: ONE side profile with the wheel arches cut cleanly into it, extruded across the car and chamfered (one
#     crisp facet on every hard edge), tapered in plan toward the nose and the tail;
#   - a tall, short cabin: a dark solid glass house with body-colour pillars and roof laid on it, one light highlight band
#     across the glass (no see-through, no grain);
#   - chunky flared arch trims, charcoal cladding along the sills and bumpers, one cream accent stripe down each side;
#   - big wheels: chamfered tyres, a five-spoke star rim and a hub;
#   - chunky lights (headlights in dark bezels, wrap-round tails with an amber strip), a slatted grille, blank plates,
#     mirrors, handles and door seams as thin raised lines.
# Each car is drawn in its own frame: studs, front +z, feet on y 0, centred, as the house's draw(kind, M) passes it.
#   hatch(M, model, cols)  the HOUSE HUNT garage car on its footprint x +-4.5, y 0..7, z +-10 (hit boxes unchanged)
import math
import bmesh
from mathutils import Matrix, Vector
import arenakit as K
from arenakit import Tr, Ry, Rx, Rz

D = math.radians

HATCH_COLS = dict(body='3f8598', clad='34373c', stripe='ebe3d1', glass='202b34', hi='56697a', light='f1ead6', bezel='26292d',
                  tail='b93a2f', amber='e0892f', tyre='2b2d31', rim='c8ccd1', hub='8e949b', plate='e6e0d0', grille='2b2e33')

def extrude_zy(model, col, poly, x0, x1, M, bev=0.2, taper=None, kind='plastic'):
    """a side profile [(z, y)] (counter-clockwise seen from +x) pushed across x from x0 to x1, every hard edge chamfered
       (one facet); taper(z, y) -> a scale for x (the plan's taper toward the ends), about x 0"""
    bm = bmesh.new()
    a = [bm.verts.new((x0, y, z)) for (z, y) in poly]
    b = [bm.verts.new((x1, y, z)) for (z, y) in poly]
    n = len(poly)
    bm.faces.new(a[::-1]); bm.faces.new(b)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if taper:
        for v in bm.verts:
            v.co.x *= taper(v.co.z, v.co.y)
    caps = [f for f in bm.faces if len(f.verts) > 4]
    bmesh.ops.triangulate(bm, faces=caps, quad_method='BEAUTY', ngon_method='EAR_CLIP')
    K.bevel(bm, bev, 1, sharp=0.6)
    for e in bm.edges: e.smooth = False
    K.put(model, kind, col, bm, M)

def arc(cz, cy, r, a0, a1, n):
    """points on a side-view arc round (cz, cy), angles in degrees from +z toward +y"""
    return [(cz + r * math.cos(D(a0 + (a1 - a0) * k / n)), cy + r * math.sin(D(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]

def side_plate(model, col, poly, x, depth, M, bev=0.05, kind='plastic'):
    """a thin plate on a side face: its outline [(z, y)] in the side view, depth thick outward from x (+x side if x > 0)"""
    sgn = 1 if x > 0 else -1
    extrude_zy(model, col, poly, x, x + sgn * depth, M, bev=bev, kind=kind)

def wheel(model, cols, x, y, z, r, w, M, side):
    """a big wheel: a chamfered tyre, a five-spoke star rim on its outer face, a hub; side +1 = its face toward +x"""
    Mw = M @ Tr(x, y, z) @ Rz(D(-90 if side > 0 else 90))          # (the cylinder's +y turned to face outward)
    K.cyl(model, cols['tyre'], 0, -w / 2, 0, r, w, segs=16, bev=0.32, M=Mw)
    K.cyl(model, '1f2124', 0, w / 2 - 0.02, 0, r * 0.66, 0.06, segs=16, bev=0.01, M=Mw)          # (the dark wheel well behind the rim)
    pts = K.star_pts(r * 0.6, r * 0.33, 5, rot=math.pi / 2)
    K.plate(model, cols['rim'], pts, 0.16, Mw @ Tr(0, w / 2 - 0.02, 0) @ Rx(D(-90)), bev=0.04)   # the star rim
    _ring_x(model, cols['rim'], r * 0.63, 0.07, Mw @ Tr(0, w / 2 + 0.04, 0))                       # the rim's lip
    K.cyl(model, cols['hub'], 0, w / 2 + 0.1, 0, r * 0.18, 0.14, segs=10, bev=0.04, M=Mw)        # the hub

def _ring_x(model, col, R, r, M, seg=20, rseg=6):
    bm = bmesh.new()
    rings = [[bm.verts.new(((R + r * math.cos(2 * math.pi * j / rseg)) * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * j / rseg),
                            (R + r * math.cos(2 * math.pi * j / rseg)) * math.sin(2 * math.pi * i / seg))) for j in range(rseg)] for i in range(seg)]
    for i in range(seg):
        A_, B_ = rings[i], rings[(i + 1) % seg]
        for j in range(rseg): bm.faces.new((A_[j], A_[(j + 1) % rseg], B_[(j + 1) % rseg], B_[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K.put(model, 'plastic', col, bm, M)

def hatch(M, model='hp_furn', cols=None):
    c = dict(HATCH_COLS, **(cols or {}))
    WZ, WY, WR, WW = 6.1, 1.9, 1.9, 1.7                         # big wheels: centres z +-6.1, y 1.9, radius 1.9, 1.7 wide
    AR = WR + 0.25                                              # the arch cut's radius (its flare stays under the bonnet)
    by = 1.0                                                    # the body's underside
    # ---- the body: the side profile with the arches cut into it, chamfered, tapered toward the nose and the tail
    dz = math.sqrt(max(AR * AR - (WY - by) ** 2, 0.0))
    ang = math.degrees(math.asin((by - WY) / AR))               # (where the arch meets the underside, below the centre)
    rear_arch = arc(-WZ, WY, AR, 180 - ang, ang, 10)            # (from its back foot over the top to its front foot)
    front_arch = arc(WZ, WY, AR, 180 - ang, ang, 10)
    prof = [(-9.75, 1.3)] + [(-WZ - dz, by)] + rear_arch[1:-1] + [(-WZ + dz, by), (WZ - dz, by)] + front_arch[1:-1] + [(WZ + dz, by),
            (9.7, 1.3), (10.0, 1.8), (10.0, 3.05), (9.55, 3.85), (6.6, 4.5), (4.3, 4.68), (-8.9, 4.72), (-9.75, 4.3), (-10.0, 3.4), (-10.0, 1.85)]
    # (the arcs run counter-clockwise seen from +x only if they go back to front over the top: arc() from 180-ang to ang
    # sweeps through 90 degrees, i.e. over the top, from the back foot to the front foot)
    def taper(z, y):
        t = 1.0
        if z > 8.0: t -= 0.07 * (z - 8.0) / 2.0
        if z < -8.6: t -= 0.06 * (-8.6 - z) / 1.4
        return t
    extrude_zy(model, c['body'], prof, -4.4, 4.4, M, bev=0.5, taper=taper)
    # ---- the cabin: a dark glass house (tall, short), the roof and the pillars laid on in the body colour
    cab = [(-9.0, 4.65), (4.3, 4.65), (1.9, 6.95), (-6.6, 7.0), (-7.7, 6.85), (-9.1, 4.85)]
    def ctaper(z, y): return 1.0 - 0.1 * max(0.0, (y - 4.65) / 2.35)            # (tumblehome: narrower at the roof)
    extrude_zy(model, c['glass'], cab, -3.95, 3.95, M, bev=0.34, taper=ctaper)
    # the roof: a body-colour cap over the glass house (a slightly bigger copy of its top), the A-, B- and D-pillars
    # (critics: no lid sitting on top: the roof is the glass house's own top, cut at y 6.5 and a hair proud of it, with the
    # same tumblehome, chamfered with it)
    yr = 6.5
    zf = 4.3 - (yr - 4.65) / (6.95 - 4.65) * (4.3 - 1.9)
    zb = -7.7 - (6.85 - yr) / (6.85 - 4.85) * (9.1 - 7.7)
    roof = [(zb, yr), (zf, yr), (1.9, 6.97), (-6.6, 7.02), (-7.7, 6.87)]
    extrude_zy(model, c['body'], roof, -3.99, 3.99, M, bev=0.34, taper=ctaper)
    for sx in (-1, 1):
        xo = sx * 3.95 * ctaper(0, 5.6) + sx * 0.02
        # (the pillars on each side face, as raised strips following the glass house's slope)
        side_plate(model, c['body'], [(-0.5, 4.65), (0.3, 4.65), (0.25, 6.85), (-0.45, 6.85)], xo, 0.09, M, bev=0.04)          # B
        side_plate(model, c['body'], [(-9.0, 4.65), (-6.6, 4.65), (-6.9, 6.85), (-7.7, 6.85), (-9.1, 4.85)], xo, 0.09, M, bev=0.04)   # D
        side_plate(model, c['body'], [(3.75, 4.65), (4.3, 4.65), (2.0, 6.9), (1.5, 6.9)], xo, 0.09, M, bev=0.04)               # A
        # the highlight band across the side glass (one light diagonal stripe)
        # (critics: no diagonal glare stripes; one thin highlight band along the glass's top edge)
        side_plate(model, c['hi'], [(-6.7, 6.18), (2.15, 6.18), (2.0, 6.34), (-6.85, 6.34)], xo + sx * 0.005, 0.03, M, bev=0.0)
    # the windscreen's highlight band (on the sloped front face of the glass house)
    # ---- charcoal cladding: the sills between the arches, the arch flares, the bumpers
    for sx in (-1, 1):
        xo = sx * 4.4
        side_plate(model, c['clad'], [(-WZ + dz + 0.1, by), (WZ - dz - 0.1, by), (WZ - dz - 0.3, 1.9), (-WZ + dz + 0.3, 1.9)], xo, 0.12, M, bev=0.05)
        for cz in (-WZ, WZ):
            outer = arc(cz, WY, AR + 0.32, 180 - ang + 2, ang - 2, 10)
            inner = arc(cz, WY, AR, ang - 2, 180 - ang + 2, 10)
            side_plate(model, c['clad'], outer + inner, xo * 0.995, 0.28, M, bev=0.1)                # the flare
        # the accent stripe, the door seams, the handles
        side_plate(model, c['stripe'], [(-9.2, 3.35), (7.7, 3.35), (7.4, 4.0), (-9.2, 4.0)], xo + sx * 0.02, 0.06, M, bev=0.03)   # the trim band (over the seams)
        for z0 in (-3.0, 1.9):
            side_plate(model, '2c3e47', [(z0, 2.0), (z0 + 0.07, 2.0), (z0 + 0.07, 4.6), (z0, 4.6)], xo, 0.025, M, bev=0.0)
        for z0 in (-1.6, 3.2):
            side_plate(model, c['clad'], [(z0, 4.12), (z0 + 0.75, 4.12), (z0 + 0.75, 4.32), (z0, 4.32)], xo, 0.08, M, bev=0.03)
    K.B(model, c['clad'], -4.35, by - 0.1, 9.55, 4.35, 1.95, 10.25, bev=0.22, M=M)                 # the front bumper
    K.B(model, c['clad'], -4.35, by - 0.1, -10.25, 4.35, 1.95, -9.55, bev=0.22, M=M)               # the rear one
    K.B(model, c['plate'], -1.25, 1.15, 10.22, 1.25, 1.75, 10.32, bev=0.05, M=M)                   # the plates (blank)
    K.B(model, c['plate'], -1.25, 1.15, -10.32, 1.25, 1.75, -10.22, bev=0.05, M=M)
    K.B(model, '1f2124', -4.0, 0.62, -8.6, 4.0, by + 0.02, 8.6, bev=0.05, M=M)                    # the underside
    # ---- the nose: headlights in dark bezels, the slatted grille; the tail: wrap-round lights with an amber strip
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 1.75, sx * 3.85))
        K.B(model, c['bezel'], x0 - 0.12, 2.15, 9.6, x1 + 0.12, 3.2, 10.05, bev=0.18, M=M)
        K.B(model, c['light'], x0, 2.28, 9.75, x1, 3.07, 10.12, bev=0.16, M=M)
        K.B(model, c['amber'], x0 + (0.0 if sx > 0 else 1.5), 1.98, 9.8, x0 + (0.6 if sx > 0 else 2.1), 2.12, 10.1, bev=0.03, M=M)
        tx0, tx1 = sorted((sx * 2.3, sx * 4.25))
        K.B(model, c['tail'], tx0, 2.6, -10.12, tx1, 3.95, -9.55, bev=0.16, M=M)
        K.B(model, c['amber'], tx0, 2.3, -10.08, tx1, 2.55, -9.65, bev=0.05, M=M)
    K.B(model, c['grille'], -1.55, 1.95, 9.75, 1.55, 2.95, 10.12, bev=0.12, M=M)
    for y in (2.25, 2.62): K.B(model, '4a4e55', -1.35, y - 0.06, 10.08, 1.35, y + 0.06, 10.16, bev=0.03, M=M)
    # ---- the hatch: a spoiler over the rear glass, its seam; the bonnet's seam; the mirrors; the wipers
    K.B(model, c['body'], -3.5, 6.75, -8.35, 3.5, 7.05, -7.25, bev=0.12, M=M)
    K.B(model, '2c3e47', -3.95, 4.69, 4.05, 3.95, 4.74, 4.2, bev=0.0, M=M)
    for sx in (-1, 1):
        K.B(model, c['body'], sx * 4.0 - 0.45, 4.85, 3.15, sx * 4.0 + 0.45, 5.4, 3.85, bev=0.14, M=M @ Tr(sx * 0.35, 0, 0))   # mirror
        K.B(model, c['clad'], sx * 4.0 - 0.15, 4.65, 3.4, sx * 4.0 + 0.15, 4.9, 3.6, bev=0.04, M=M)
    # ---- the wheels
    for sx in (-1, 1):
        for cz in (-WZ, WZ):
            wheel(model, c, sx * (4.45 - WW / 2), WY, cz, WR, WW, M, sx)
