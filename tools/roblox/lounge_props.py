# THE GRAND'S LOUNGE PROPS (3 Dec 2026; hub's ask, routed by main from the owner: "three different lounges for the
# Grand, staged for the owner to pick": A a hotel bar, B a games room, C a modern lounge with a sunken pit). One-piece
# models at the prop audit's bar (fusekit: one closed body per colour, a second colour only let in), the structkit frame
# (z up, the front -Y = +Z in Roblox after the import, the floor z 0, centred on x 0 y 0), one kit, keyed colours so hub
# can recolour (piece kinds: wood, fabric, plastic, neon: all in HubKit's KIT_MAT): wood 5b4434 / 6e5340, leather or fabric 4d6a58, brass a89466, stone cdc2b1, the accent ff6a3d, the pool
# felt 2f6b4a (its own key), the lamps' light ffe2b8, dark iron 2e2a26.
#   lg_booth        a booth bench, 7.0 (x) x 2.8, seat top 1.75, a channelled back to 4.6; the seat faces +Z
#   lg_boothtable   its table, top 5.6 x 2.6 at 2.9, two heavy pedestals
#   lg_barstool     seat top 2.8, seat 1.6 across, a brass footring, a chunky iron base
#   lg_pooltable    bed 9.0 x 4.8, rail top 3.0, six pockets, the felt keyed apart, six chunky legs
#   lg_poollamp     a long pendant shade 7 x 1.6 with a lit underside on two rods; HUNG: its origin on the ceiling (z 0)
#   lg_jukebox      3.2 x 2.2 x 5.6, an arched top with the lit accent band, a brass grille
#   lg_floorlamp    an arc floor lamp 7.5 tall on a weighted stone base
#   lg_pendantring  a ring pendant 8 across with a lit underside; HUNG: its origin on the ceiling (z 0)
#   run: blender -b --factory-startup -P tools/roblox/lounge_props.py -- <out_dir>   (writes lounge_props.glb)
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Matrix, Vector
from structkit import *
import fusekit as F
from hotel_props import _tube

WOOD, WOOD2, FAB, BRASS, STONE, ACC = '5b4434', '6e5340', '4d6a58', 'a89466', 'cdc2b1', 'ff6a3d'
FELT, WARM, IRON = '2f6b4a', 'ffe2b8', '2e2a26'
Tm = lambda x, y, z: Matrix.Translation((x, y, z))

def _revolve(sec, segs=64, M=Matrix.Identity(4)):
    """a closed ring solid: the section [(r, z), ...] (a closed loop off the axis) swept round z"""
    bm = bmesh.new()
    rings = [[bm.verts.new((r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), z)) for (r, z) in sec] for i in range(segs)]
    n = len(sec)
    for i in range(segs):
        a, b = rings[i], rings[(i + 1) % segs]
        for j in range(n):
            bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
    return F.bm_solid(bm, M=M)

def _spline(pts, per=6):
    """a Catmull-Rom curve through 3D points, per samples a span"""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = (Vector(P[i - 1]), Vector(P[i]), Vector(P[i + 1]), Vector(P[i + 2]))
        for k in range(per):
            f = k / per
            out.append(0.5 * (2 * p1 + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (-p0 + 3 * p1 - 3 * p2 + p3) * f ** 3))
    out.append(Vector(pts[-1]))
    return [tuple(v) for v in out]

def _rect_ring(x0, x1, y0, y1, inset, z0, z1, out=1.0):
    """a rectangular frame between the rectangle shrunk by inset and grown by out (a groove cutter or a let-in band)"""
    bm = bmesh.new()
    po = [(x0 - out, y0 - out), (x1 + out, y0 - out), (x1 + out, y1 + out), (x0 - out, y1 + out)]
    pi = [(x0 + inset, y0 + inset), (x1 - inset, y0 + inset), (x1 - inset, y1 - inset), (x0 + inset, y1 - inset)]
    o0 = [bm.verts.new((x, y, z0)) for (x, y) in po]; o1 = [bm.verts.new((x, y, z1)) for (x, y) in po]
    i0 = [bm.verts.new((x, y, z0)) for (x, y) in pi]; i1 = [bm.verts.new((x, y, z1)) for (x, y) in pi]
    for k in range(4):
        j = (k + 1) % 4
        bm.faces.new((o0[k], o0[j], o1[j], o1[k])); bm.faces.new((i0[j], i0[k], i1[k], i1[j]))
        bm.faces.new((o1[k], o1[j], i1[j], i1[k])); bm.faces.new((o0[j], o0[k], i0[k], i0[j]))
    return F.bm_solid(bm)

# ------------------------------------------------------------------ 1. the booth
def booth():
    """lg_booth, 7.0 x 2.8, seat top 1.75, back to 4.6 (the seat faces -Y here, +Z in Roblox): ONE wood frame (the
    plinth with its kick recessed, two thick end panels sweeping in one curve from arm height up to the back's top, the
    back board with two deep sunk panels holding lighter raised fields, a rounded top rail), ONE upholstered body (the seat
    cushion and eight even channels under a header roll across their tops, each a soft roll seated into the next)"""
    sweep = [(-0.9 + 1.45 * math.cos(math.radians(a)), 4.45 + 1.95 * math.sin(math.radians(a))) for a in range(0, -91, -10)]
    side = [(-1.4, 0.0), (1.4, 0.0), (1.4, 4.6), (0.62, 4.6)] + sweep + [(-1.4, 2.5)]
    frame = [F.prism_x(side, -3.5, -3.2), F.prism_x(side, 3.2, 3.5),
             F.box(-3.22, -1.3, 0.03, 3.22, 1.37, 1.02),                                    # the plinth (no face shared with the
             F.box(-3.22, 1.1, 0.9, 3.22, 1.38, 4.48),                                      #  end panels: coplanar faces shattered
             F.prism_x([(0.5, 4.34), (1.36, 4.34), (1.36, 4.57), (0.6, 4.57)], -3.22, 3.22)]   #  the union), the back board, the top rail
    panels = [(sx * 1.6 - 1.35, sx * 1.6 + 1.35) for sx in (-1, 1)]
    F.carve('wood', WOOD, frame, [F.box(-3.15, -1.6, -1.0, 3.15, -1.12, 0.28)] +
            [F.box(x0, 1.27, 1.35, x1, 1.8, 4.1) for (x0, x1) in panels], bevel=0.18, segs=3, cut_bevel=0.04)
    F.emit_all('wood', WOOD2, [F.box(x0 + 0.12, 1.29, 1.47, x1 - 0.12, 1.36, 3.98, bevel=0.05, segs=2) for (x0, x1) in panels])   # the raised fields
    up = [F.box(-3.24, -1.32, 0.98, 3.24, 0.78, 1.75, bevel=0.22, segs=4)]                 # the seat cushion (into the end panels)
    tilt = Tm(0, 1.1, 1.75) @ Matrix.Rotation(math.radians(-7), 4, 'X') @ Tm(0, -1.1, -1.75)   # (the back reclines 7 degrees)
    for k in range(8):
        x = -3.2 + 0.4 + k * 0.8
        up.append(F.box(x - 0.41, 0.45, 1.7, x + 0.41, 0.9, 4.12, bevel=0.2, segs=4, M=tilt))
    up.append(F.box(-3.24, 0.42, 3.9, 3.24, 0.88, 4.36, bevel=0.22, segs=4, M=tilt))     # the header roll (closes the tops)
    F.emit_all('fabric', FAB, up)                                                          # (rolls: a union of eight shattered)

# ------------------------------------------------------------------ 2. the booth table
def boothtable():
    """lg_boothtable, top 5.6 x 2.6 at 2.9: a thick bullnosed top (lighter wood) with a brass line let in round it, on
    two stout turned pedestals tied by a rail and cleats under the top and a low stretcher between the feet (one dark
    wood body)"""
    F.carve('wood', WOOD2, [F.box(-2.8, -1.3, 2.46, 2.8, 1.3, 2.9)], [_rect_ring(-2.8, 2.8, -1.3, 1.3, 0.39, 2.86, 3.0, out=-0.3)],
            bevel=0.15, segs=4, cut_bevel=0.01)
    F.emit_all('plastic', BRASS, [_rect_ring(-2.8, 2.8, -1.3, 1.3, 0.38, 2.865, 2.895, out=-0.31)])
    ped = []
    for x in (-1.55, 1.55):
        ped.append(F.sq_lathe([(0.0, 0.2), (0.42, 0.2), (0.38, 0.45), (0.31, 0.72), (0.31, 2.1), (0.4, 2.3), (0.4, 2.47), (0.0, 2.47)], M=Tm(x, 0, 0)))
        ped.append(F.prism_x([(-1.05, 0.0), (1.05, 0.0), (1.05, 0.16), (0.4, 0.4), (-0.4, 0.4), (-1.05, 0.16)], x - 0.38, x + 0.38))
        ped.append(F.box(x - 0.26, -1.0, 2.26, x + 0.26, 1.0, 2.48))                        # the cleat under the top
    ped.append(F.box(-1.9, -0.24, 2.0, 1.9, 0.24, 2.4))                                     # the rail between the posts
    ped.append(F.box(-1.6, -0.2, 0.18, 1.6, 0.2, 0.46))                                     # the stretcher between the feet
    F.fuse('wood', WOOD, ped, bevel=0.08, segs=3, angle=35)

# ------------------------------------------------------------------ 3. the bar stool
def _torus(R, r, z, segs=64, rsegs=14):
    return _revolve([(R + r * math.cos(2 * math.pi * k / rsegs), z + r * math.sin(2 * math.pi * k / rsegs)) for k in range(rsegs)], segs)

def barstool():
    """lg_barstool, seat top 2.8, 1.6 across: one smooth rounded leather puck flush on a wooden seat pan, ONE brass body
    (a broad domed base, the column with collars top and bottom, the footring on four stout spokes)"""
    F.fuse('fabric', FAB, [F.lathe_solid([(0.0, 2.5), (0.7, 2.5), (0.77, 2.53), (0.8, 2.59), (0.8, 2.68), (0.78, 2.74),
                                          (0.72, 2.785), (0.6, 2.8), (0.0, 2.8)], segs=64)], bevel=0.0)
    F.fuse('wood', WOOD, [F.lathe_solid([(0.0, 2.32), (0.5, 2.32), (0.74, 2.38), (0.81, 2.43), (0.79, 2.47), (0.66, 2.5), (0.0, 2.5)], segs=64)], bevel=0.0)   # (its lip just under the cushion: no ragged seam)
    br = [F.lathe_solid([(0.0, 0.0), (1.0, 0.0), (1.04, 0.06), (1.0, 0.15), (0.72, 0.24), (0.38, 0.32), (0.3, 0.42), (0.36, 0.5),
                         (0.2, 0.56), (0.2, 2.2), (0.34, 2.24), (0.36, 2.36), (0.0, 2.36)], segs=64), _torus(0.68, 0.09, 1.05)]
    for a in range(4):
        th = a * math.pi / 2 + math.pi / 4
        br.append(F.cyl(0.075, 0.12, 0.64, segs=12, axis='x', M=Tm(0, 0, 1.05) @ Matrix.Rotation(th, 4, 'Z')))
    F.fuse('plastic', BRASS, br, bevel=0.0)

# ------------------------------------------------------------------ 4. the pool table
def pooltable():
    """lg_pooltable, bed 9.0 x 4.8, rail top 3.0 (10.2 x 6.0 over the rails): ONE wood body (the rails, the apron and
    six turned legs) with the six pockets cut through it; ONE felt body (the bed and the cushions lining the rails, keyed
    2f6b4a) cut back clear of each pocket; a dark tapered liner in each pocket with its rim on the rail top; brass sights"""
    pockets = [(sx * 4.45, sy * 2.35, 0.37) for sx in (-1, 1) for sy in (-1, 1)] + [(0.0, sy * 2.45, 0.33) for sy in (-1, 1)]   # (r2: clear of the apron)
    legs = []
    for (x, y) in [(sx * 4.35, sy * 2.15) for sx in (-1, 1) for sy in (-1, 1)] + [(0.0, sy * 2.15) for sy in (-1, 1)]:
        legs.append(F.sq_lathe([(0.0, 0.0), (0.5, 0.0), (0.5, 0.22), (0.4, 0.36), (0.33, 1.0), (0.42, 1.5), (0.42, 2.05), (0.0, 2.05)], M=Tm(x, y, 0)))
    wood = [F.box(-5.1, -3.0, 2.55, 5.1, 3.0, 3.0), F.box(-4.9, -2.8, 1.9, 4.9, 2.8, 2.7)] + legs
    F.carve('wood', WOOD2, wood, [F.cyl(r, 2.72, 3.6, x=x, y=y, segs=32) for (x, y, r) in pockets], bevel=0.14, segs=3,
            cut_bevel=0.04, cuts1=[F.box(-4.5, -2.4, 2.75, 4.5, 2.4, 3.5)])
    F.carve('fabric', FELT, [F.box(-4.52, -2.42, 2.5, 4.52, 2.42, 2.8), F.box(-4.52, -2.42, 2.78, 4.52, 2.42, 2.95)],
            [F.cyl(r + 0.08, 2.2, 3.6, x=x, y=y, segs=32) for (x, y, r) in pockets], bevel=0.04, segs=2, cut_bevel=0.02,
            cuts1=[F.prism_solid([(-4.3, 2.8), (4.3, 2.8), (4.3, 3.1), (-4.3, 3.1)], -2.2, 2.2)])
    liners = []
    for (x, y, r) in pockets:
        b0 = 0.7 * r
        liners.append(F.lathe_solid([(0.0, 2.1), (b0, 2.1), (b0, 2.6), (r, 2.9), (r + 0.07, 2.99), (r + 0.07, 3.008), (r - 0.04, 3.008),
                                     (r - 0.04, 2.92), (b0 - 0.05, 2.62), (b0 - 0.05, 2.2), (0.0, 2.2)], segs=32, M=Tm(x, y, 0)))   # (r2: the rim flush)
    F.emit_all('plastic', IRON, liners)
    sights = [F.cyl(0.07, 2.97, 3.02, x=x, y=sy * 2.72, segs=12) for x in (-3.375, -2.25, -1.125, 1.125, 2.25, 3.375) for sy in (-1, 1)]
    sights += [F.cyl(0.07, 2.97, 3.02, x=sx * 4.82, y=y, segs=12) for sx in (-1, 1) for y in (-1.2, 0.0, 1.2)]
    F.emit_all('plastic', BRASS, sights)

# ------------------------------------------------------------------ 5. the pool lamp (hung from the ceiling, z 0)
def poollamp():
    """lg_poollamp: a long hooded shade 7 x 1.6 (one leather-green body) split into three by two brass bands, brass end
    caps and a brass ridge seated on its top, a lit diffuser filling the opening just inside the rim (what players see
    from below), two stout brass rods with collars to ceiling canopies; the ceiling at z 0, the shade's rim at -4.9"""
    hood = [(-0.45, -4.0), (0.45, -4.0), (0.8, -4.9), (-0.8, -4.9)]
    inner = [(-0.36, -4.12), (0.36, -4.12), (0.69, -5.0), (-0.69, -5.0)]
    grow = [(-0.49, -3.97), (0.49, -3.97), (0.835, -4.89), (-0.835, -4.89)]                 # (r2: ends on the rim line, no nubs)
    F.fuse('fabric', FAB, [F.prism_x(hood, -3.5, 3.5)], bevel=0.06, segs=2, cuts=[F.prism_x(inner, -3.38, 3.38)])
    for x in (-1.17, 1.17):                                                                  # the bands: shade breaks
        F.fuse('plastic', BRASS, [F.prism_x(grow, x - 0.07, x + 0.07)], cuts=[F.prism_x(inner, x - 0.2, x + 0.2)], bevel=0.02, segs=1)
    br = [F.prism_x(grow, -3.58, -3.48), F.prism_x(grow, 3.48, 3.58),                       # the end caps
          F.box(-3.58, -0.3, -4.02, 3.58, 0.3, -3.82)]                                       # the ridge, seated on the top
    for sx in (-1, 1):
        br += [F.cyl(0.1, -3.9, -0.1, x=sx * 2.4, segs=16),
               F.lathe_solid([(0.0, -3.84), (0.22, -3.84), (0.18, -3.66), (0.0, -3.66)], segs=20, M=Tm(sx * 2.4, 0, 0)),   # the collars
               F.lathe_solid([(0.0, -0.2), (0.4, -0.2), (0.45, -0.06), (0.45, 0.0), (0.0, 0.0)], segs=24, M=Tm(sx * 2.4, 0, 0))]
    F.fuse('plastic', BRASS, br, bevel=0.03, segs=2, angle=40)
    F.emit_all('neon', WARM, [F.box(-3.37, -0.62, -4.86, 3.37, 0.62, -4.82, bevel=0.01, segs=1)])

# ------------------------------------------------------------------ 6. the jukebox
def jukebox():
    """lg_jukebox, 3.2 x 2.2 x 5.6: ONE wood cabinet with the arched top. The lit accent runs round the arch and on down
    the front corners as tubes; under the arch a dark window with a record tilted on its turntable; a selector panel of
    blank pale cards with a row of brass buttons under it; the brass grille below; the kick recessed"""
    arcpts = lambda R, a0, a1, s: [(R * math.cos(math.radians(a)), 4.0 + R * math.sin(math.radians(a))) for a in range(a0, a1 + (1 if s > 0 else -1), s)]
    body = F.prism_solid([(-1.6, 0.0), (1.6, 0.0)] + arcpts(1.6, 0, 180, 10) + [(-1.6, 4.0)], -1.1, 1.1)
    groove = [(1.4, 0.5)] + arcpts(1.4, 0, 180, 10) + [(-1.4, 0.5), (-1.18, 0.5)] + arcpts(1.18, 180, 0, -10) + [(1.18, 0.5)]   # (r2: one run, floor to floor)
    cuts = [F.prism_solid(groove, -1.5, -0.97),
            F.prism_solid([(1.05, 2.72)] + arcpts(1.05, 0, 180, 10) + [(-1.05, 2.72)], -1.5, -0.6),        # the window (deep: the record stands in it)
            F.box(-0.95, -1.5, 1.95, 0.95, -0.97, 2.45),                                     # the selector panel
            F.box(-1.02, -1.5, 0.55, 1.02, -0.95, 1.72),                                     # the grille
            F.box(-1.4, -1.5, -1.0, 1.4, -0.92, 0.3)]                                        # the kick
    F.carve('wood', WOOD, [body], cuts, bevel=0.14, segs=3, cut_bevel=0.03)
    F.emit_all('neon', ACC, [F.prism_solid([(1.38, 0.52)] + arcpts(1.38, 0, 180, 10) + [(-1.38, 0.52), (-1.2, 0.52)] + arcpts(1.2, 180, 0, -10)
                                           + [(1.2, 0.52)], -1.05, -0.99)])
    F.emit_all('plastic', IRON, [F.prism_solid([(1.03, 2.74)] + arcpts(1.03, 0, 180, 10) + [(-1.03, 2.74)], -0.66, -0.6),
                                 F.box(-0.98, -1.0, 1.97, 0.98, -0.95, 2.43, bevel=0.02, segs=1),            # the selector's dark frame
                                 F.cyl(0.6, 0.02, 0.06, segs=48, M=Tm(0, -0.86, 3.5) @ Matrix.Rotation(math.radians(75), 4, 'X'))])   # the record (dark), leaning back
    F.emit_all('plastic', 'e8dcc0', [F.box(-0.85 + 0.35 * k, -1.03, z, -0.85 + 0.35 * k + 0.28, -0.99, z + 0.17, bevel=0.01, segs=1)
                                     for k in range(5) for z in (2.0, 2.22)]                                  # blank title cards
             + [F.cyl(0.2, 0.06, 0.075, segs=32, M=Tm(0, -0.86, 3.5) @ Matrix.Rotation(math.radians(75), 4, 'X'))])   # the record's label
    br = [F.cyl(0.05, 0.0, 0.11, segs=12, M=Tm(0, -0.86, 3.5) @ Matrix.Rotation(math.radians(75), 4, 'X')),     # the spindle
          F.box(-0.18, -0.95, 2.72, 0.18, -0.7, 2.95, bevel=0.04, segs=2),                                       # its stand
          F.box(-0.06, -0.86, 2.9, 0.06, -0.78, 2.98, bevel=0.02, segs=1)]
    br += [F.box(-0.91 + 0.26 * k - 0.07, -1.0, 0.6, -0.91 + 0.26 * k + 0.07, -0.93, 1.67, bevel=0.03, segs=1) for k in range(8)]   # the grille bars
    br += [F.cyl(0.075, -1.2, -1.05, x=-0.78 + 0.26 * k, segs=12, axis='y', M=Tm(0, 0, 1.84)) for k in range(7)]          # buttons, between the bars
    F.emit_all('plastic', BRASS, br)

# ------------------------------------------------------------------ 7. the arc floor lamp
def floorlamp():
    """lg_floorlamp, 7.6 tall: a big weighted stone block, a stout brass arm rising out of a collar and arcing over 3.75
    out, a deep brass dome shade with a rolled rim, its lit face filling the underside"""
    F.fuse('plastic', STONE, [F.box(-1.3, -1.3, 0.0, 1.3, 1.3, 0.8)], bevel=0.25, segs=3)
    path = _spline([(0.0, 0.0, 0.6), (0.0, 0.0, 2.6), (0.08, 0.0, 4.4), (0.5, 0.0, 5.9), (1.25, 0.0, 6.95), (2.2, 0.0, 7.45),
                    (3.0, 0.0, 7.4), (3.55, 0.0, 7.1), (3.75, 0.0, 6.85)], per=6)
    tube = _tube(path, [0.16] * len(path), segs=16)
    collar = F.lathe_solid([(0.0, 0.7), (0.36, 0.7), (0.36, 0.9), (0.26, 1.08), (0.0, 1.08)], segs=24)
    dome = [(0.06 + 1.04 * math.sin(math.radians(a)), 0.62 - 0.6 * (1 - math.cos(math.radians(a)))) for a in range(0, 91, 6)]   # (r2: smooth)
    sh = F.lathe_solid([(0.0, 0.62)] + dome + [(1.14, -0.22), (1.2, -0.3), (1.2, -0.36), (1.08, -0.37), (1.0, -0.24), (0.0, -0.24)], segs=72, M=Tm(3.75, 0, 6.3))   # (a flat inner ceiling)
    F.fuse('plastic', BRASS, [tube, collar, sh], bevel=0.0)
    F.emit_all('neon', WARM, [F.cyl(0.95, -0.3, -0.25, segs=72, M=Tm(3.75, 0, 6.3))])                       # (r2: a flat lit disc under it: no pinch, no jagged edge)

# ------------------------------------------------------------------ 8. the ring pendant (hung from the ceiling, z 0)
def pendantring():
    """lg_pendantring, 8 across: ONE brass ring (a rounded section 0.65 wide and 0.48 deep) with a wide lit band let into
    its underside, almost its full width, flush; three stout brass rods with collars to ceiling canopies; the ceiling at
    z 0, the ring at -4.0 .. -4.48"""
    sec = [(3.35, -4.48), (4.0, -4.48), (4.0, -4.14), (3.93, -4.03), (3.8, -4.0), (3.55, -4.0), (3.42, -4.03), (3.35, -4.14)]
    parts = [_revolve(sec, 128)]
    for a in range(3):
        th = a * 2 * math.pi / 3 + math.pi / 2
        x, y = 3.68 * math.cos(th), 3.68 * math.sin(th)
        parts += [F.cyl(0.1, -4.02, -0.1, x=x, y=y, segs=16),
                  F.lathe_solid([(0.0, -4.02), (0.22, -4.02), (0.18, -3.84), (0.0, -3.84)], segs=20, M=Tm(x, y, 0)),
                  F.lathe_solid([(0.0, -0.2), (0.4, -0.2), (0.45, -0.06), (0.45, 0.0), (0.0, 0.0)], segs=24, M=Tm(x, y, 0))]
    F.carve('plastic', BRASS, parts, [_revolve([(3.43, -4.7), (3.92, -4.7), (3.92, -4.42), (3.43, -4.42)], 128),
                                      _revolve([(3.2, -4.36), (3.41, -4.36), (3.41, -4.12), (3.2, -4.12)], 128)], bevel=0.05, segs=2, cut_bevel=0.015)
    F.emit_all('neon', WARM, [_revolve([(3.445, -4.47), (3.905, -4.47), (3.905, -4.43), (3.445, -4.43)], 128),
                              _revolve([(3.37, -4.34), (3.4, -4.34), (3.4, -4.14), (3.37, -4.14)], 128)])   # (r2: the inner wall lit as well)

BUILDS = (('lg_booth', booth), ('lg_boothtable', boothtable), ('lg_barstool', barstool), ('lg_pooltable', pooltable),
          ('lg_poollamp', poollamp), ('lg_jukebox', jukebox), ('lg_floorlamp', floorlamp), ('lg_pendantring', pendantring))
assert not any(n[-1].isdigit() for n, _ in BUILDS)

if __name__ == '__main__':
    reset()
    for name, fn in BUILDS:
        fn(); keep(name)
    export_all('lounge_props.glb')
