# BACKROOMS for Roblox (18 Nov 2026): the kit for the layout in backrooms_layout.py (the web map "backrooms", its middle
# 40 x 40 cells, box for box x3). The owner: "We need more map variety ... bring back spooky forest and back room!!"
#
# The liminal yellow rooms, our own: no picture, pattern or texture from anyone's artwork, no image textures at all.
# Everything is built in geometry and flat colour in the chunky kit style:
#   walls: a muted mustard, a deeper lower band (wainscot), a pale chair rail, a dark baseboard, and a slightly darker
#          seam every 6 studs on the upper band (the wallpaper's panels), the same rhythm through every doorway
#   floor: one damp beige-brown carpet (nothing on it that reads as a mark)
#   ceiling: an off-white drop ceiling on a 6-stud T-bar grid, one flush fluorescent panel (neon, warm white) in the
#            middle of every cell; dead panels where the web's rooms were dark; the flickering ones in their own model
#            (br_flickA/B/C, the web's three groups) so the client can flicker them
#   the hall: the same walls 27 studs high, its pillars, big panels in its high ceiling
#   site A, the Office: grey-blue carpet, fabric cubicle partitions with pale frames, desks, dark monitors
#   site B, the Wet Room and the pool rooms under the west side: white tile with pale grout, a tiled ceiling over the
#            water, steel handrails on tiled half walls round the stairs down
# No text, logos, digits or signs anywhere.
#
# run: blender -b --factory-startup -P tools/roblox/backrooms_models.py -- <out_dir> [preview_dir] [--no-glb] [--no-preview]
#   writes <out_dir>/backrooms.glb and roblox/studio-tools/BackroomsLayout.luau
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import arenakit as K
from arenakit import cyl, cylx, cylz, light
import backrooms_layout as L
# (4 Dec 2026, the batch 4 prop audit: "can they be one piece?") the one-piece builders
from onepiece import fz, fcarve, fall, fb, fcyY, frod
from arenakit import Tr

def B(model, col, x0, y0, z0, x1, y1, z1, bev=0.3, kind='plastic', segs=2, flat=None, M=None):
    """arenakit's box, but an unbevelled one gets sharp edges (flat): smooth shading across a plain box's corners bends
    the small faces' normals toward the big ones (a wall's end face, a jamb, went black in the previews)"""
    return K.B(model, col, x0, y0, z0, x1, y1, z1, bev=bev, kind=kind, segs=segs, flat=(bev <= 0.0) if flat is None else flat, M=M)

OUT_DIR = K.ARGS[0] if K.ARGS else os.path.join(K.HERE, 'out_backrooms')
PREVIEW = K.ARGS[1] if len(K.ARGS) > 1 else None
os.makedirs(OUT_DIR, exist_ok=True)
LAYOUT = os.path.normpath(os.path.join(K.HERE, '..', '..', 'roblox', 'studio-tools', 'BackroomsLayout.luau'))
INFO = dict(name='Backrooms', title='BACKROOMS', look='backrooms', mapId='backrooms', kit='backrooms',
            about='ported from the web map "backrooms": its middle 40 x 40 cells, sealed (no wall box)',
            origin=(0, 0, -48000), killY=-60, centreX=0, maxTeam=0)

S = L.S
CELL = L.U * S                 # 12 studs
H, HH, PY = L.H * S, L.HH * S, L.PY * S     # 12.6, 27, -13.5
CEIL = H                       # the drop ceiling's face
HALL = (L.gx(22) * S, L.gx(22) * S, L.gx(38) * S, L.gx(38) * S)    # (x0, z0, x1, z1): -96..96
EDGE = L.CROP * S              # 240

# ---------------------------------------------------------------- palette (one warm family; colour only where it tells)
WALL, WALL_LO, SEAM, RAIL, BASE = 'c4ae63', 'b39f58', 'a99451', 'd4c68e', '8f7c4c'
CARPET, CARPET_EDGE = '958660', '857756'
CEILC, TBAR, LAMP, DEAD = 'e2dbc9', 'cbc2ab', 'f4eddb', 'b6af9d'
CONC = 'a29d91'
TILE, GROUT, STEEL = 'e4e6e1', 'c3cbc8', 'aeb1ae'
OCARPET, CUBE, CUBEF, DESK, SCREEN = '78828d', '8a939c', 'c9c7c0', 'd6d0c2', '3b4047'
COOLER, BOTTLE = 'ebebe6', 'a9cdd2'

def in_rect(x, z, r, pad=0.0):
    return r[0] - pad <= x <= r[3] + pad and r[2] - pad <= z <= r[5] + pad

DARK = [d for d in L.DECO if d[6] == 'ceildark']
FLICK = [d for d in L.DECO if d[6].startswith('ceilflick')]

# ================================================================ floors and the slab
def floors():
    for b in L.SOLID:
        x0, y0, z0, x1, y1, z1, m = b
        if m == 'carpetb': B('br_floor', CARPET, x0, y0, z0, x1, y1, z1, bev=0.0)
        elif m == 'officecarpet': B('br_office', OCARPET, x0, y0, z0, x1, y1, z1, bev=0.0)
        elif m == 'concrete': B('br_floor', CONC, x0, y0, z0, x1, y1 - 0.02, z1, bev=0.0)

# ================================================================ walls: core, wainscot, chair rail, baseboard, seams
BASE_H, WAIN_H, RAIL0, RAIL1 = 0.6, 3.35, 3.3, 3.62
SEAM_EVERY = 6.0
def wall_trims(x0, y0, z0, x1, y1, z1, top_face=None, model='br_wall', col=WALL, lo=WALL_LO):
    """dress one wallpaper box. The trims are boxes a little thicker than the wall (both faces at once), a little
    shorter than it along its length (0.1 at each end: their ends never come near a plane of the wall's)"""
    sx, sz = x1 - x0, z1 - z0
    tall = y1 - y0
    B(model, col, x0, y0, z0, x1, y1, z1, bev=0.0)
    pillar = min(sx, sz) >= 1.5 and max(sx, sz) / min(sx, sz) <= 4.0     # (a short wall stub is still a wall)
    def band(ya, yb, d, c, bev=0.0):
        ya, yb = max(ya, y0), min(yb, y1)
        if yb - ya < 0.05: return
        if pillar:
            # (critic B r2/r3: "a black notch where the column's rail meets the wall's rail") a pillar standing against a
            # wall: its band stops at the face of the wall's band (the same depth d), the two meeting edge to edge; wrapped
            # round into the wall, the two bands' tops lay in one plane and the flicker fix stepped one of them
            bx0, bz0, bx1, bz1 = x0 - d, z0 - d, x1 + d, z1 + d
            for w in WALLS:
                wx0, wy0, wz0, wx1, wy1, wz1 = w[:6]
                if min(wx1 - wx0, wz1 - wz0) >= 1.5 or wy1 < ya or wy0 > yb: continue
                if wx1 - wx0 > wz1 - wz0:          # (only a wall running along most of that side: not one touching a corner)
                    if min(wx1, x1) - max(wx0, x0) < 0.5 * (x1 - x0): continue
                    if wz0 - 0.01 <= z0 < wz1: bz0 = max(bz0, wz1 + d)
                    if wz0 < z1 <= wz1 + 0.01: bz1 = min(bz1, wz0 - d)
                else:
                    if min(wz1, z1) - max(wz0, z0) < 0.5 * (z1 - z0): continue
                    if wx0 - 0.01 <= x0 < wx1: bx0 = max(bx0, wx1 + d)
                    if wx0 < x1 <= wx1 + 0.01: bx1 = min(bx1, wx0 - d)
            B(model, c, bx0, ya, bz0, bx1, yb, bz1, bev=bev)
        elif sx < sz:
            B(model, c, x0 - d, ya, z0 + 0.1, x1 + d, yb, z1 - 0.1, bev=bev)
        else:
            B(model, c, x0 + 0.1, ya, z0 - d, x1 - 0.1, yb, z1 + d, bev=bev)
    if y0 < RAIL1:
        band(-0.05, BASE_H, 0.09, BASE)
        band(BASE_H - 0.05, WAIN_H, 0.05, lo)
        band(RAIL0, RAIL1, 0.12, RAIL)
    # (19 Nov 2026: the upper band's dark seams every 6 studs and the pillars' dark corner strips are gone. With them
    # the walls read as boarding: the owner, "it looks like wood plank walls". The wallpaper's own fine repeat carries
    # the band now)

WALLS = [b for b in L.SOLID if b[6] == 'wallpaper']
def _in_other(b, p):
    for o in WALLS:
        if o is b: continue
        if o[0] <= p[0] <= o[3] and o[1] <= p[1] <= o[4] and o[2] <= p[2] <= o[5]: return True
    return False
def _tuck(b):
    """a wall whose end stops on (or in) another wall: pull that end back into the other wall, so the two never show
    a face in one plane (the previews drew such an end as a black slit beside the seam)"""
    x0, y0, z0, x1, y1, z1, m = b
    ym = (y0 + y1) / 2
    if x1 - x0 >= z1 - z0:
        zc = (z0 + z1) / 2
        if _in_other(b, (x0 + 0.01, ym, zc)): x0 += 0.06
        if _in_other(b, (x1 - 0.01, ym, zc)): x1 -= 0.06
    else:
        xc = (x0 + x1) / 2
        if _in_other(b, (xc, ym, z0 + 0.01)): z0 += 0.06
        if _in_other(b, (xc, ym, z1 - 0.01)): z1 -= 0.06
    return (x0, y0, z0, x1, y1, z1, m)

def screen(x0, y0, z0, x1, y1, z1):
    """(critic r1 4: "free-standing slabs read as placeholder cover blocks") a free-standing hall screen in the walls' own
    palette: ONE wallpapered body with framed panels let into both faces, a dark plinth, a rounded cream cap rail"""
    along_x = (x1 - x0) >= (z1 - z0)
    a0, a1 = (x0, x1) if along_x else (z0, z1)
    c0, c1 = (z0, z1) if along_x else (x0, x1)
    Ln = a1 - a0
    n = max(1, int(round(Ln / 4.0)))
    cuts = []
    for i in range(n):
        u0, u1 = a0 + Ln * i / n + 0.4, a0 + Ln * (i + 1) / n - 0.4
        ya, yb = y0 + 1.0, y1 - 0.95
        if u1 - u0 < 0.8 or yb - ya < 0.8: continue
        for (f0, f1) in ((c0 - 1.0, c0 + 0.1), (c1 - 0.1, c1 + 1.0)):
            cuts.append(fb(u0, ya, f0, u1, yb, f1) if along_x else fb(f0, ya, u0, f1, yb, u1))
    fcarve('br_wall', WALL, [fb(x0, y0, z0, x1, y1 - 0.2, z1)], cuts, bevel=0.05, segs=1, cut_bevel=0.03)
    if along_x: fz('br_wall', BASE, [fb(a0 + 0.03, y0, c0 - 0.08, a1 - 0.03, y0 + 0.6, c1 + 0.08)], bevel=0.04, segs=1)
    else: fz('br_wall', BASE, [fb(c0 - 0.08, y0, a0 + 0.03, c1 + 0.08, y0 + 0.6, a1 - 0.03)], bevel=0.04, segs=1)
    rc = (c1 - c0) / 2 + 0.1
    if along_x: cylx('br_wall', RAIL, a0 + 0.03, a1 - 0.03, y1 - rc + 0.05, (c0 + c1) / 2, rc, segs=12, bev=0.0)
    else: cylz('br_wall', RAIL, a0 + 0.03, a1 - 0.03, (c0 + c1) / 2, y1 - rc + 0.05, rc, segs=12, bev=0.0)

def walls():
    hx0, hz0, hx1, hz1 = HALL
    for b0 in WALLS:
        b = _tuck(b0) if min(b0[3] - b0[0], b0[5] - b0[2]) < 1.5 else b0
        x0, y0, z0, x1, y1, z1, m = b
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        in_hall = hx0 - 0.5 <= cx <= hx1 + 0.5 and hz0 - 0.5 <= cz <= hz1 + 0.5
        inside_hall = hx0 + 1 < cx < hx1 - 1 and hz0 + 1 < cz < hz1 - 1
        top = (HH if in_hall else CEIL) if y1 > CEIL - 0.1 else None
        if inside_hall and y1 < 6.0:
            screen(x0, y0, z0, x1, y1, z1)
            continue
        wall_trims(x0, y0, z0, x1, y1, z1, top_face=top)
        # a top cap on what stands free in the hall (its tops show) and on the low cover walls everywhere
        if (inside_hall and y1 < HH - 0.5) or y1 < 6.0:
            sx, sz = x1 - x0, z1 - z0
            if sx < sz: B('br_wall', RAIL, x0 - 0.1, y1, z0 - 0.06, x1 + 0.1, y1 + 0.22, z1 + 0.06, bev=0.0)
            else: B('br_wall', RAIL, x0 - 0.06, y1, z0 - 0.1, x1 + 0.06, y1 + 0.22, z1 + 0.1, bev=0.0)

# ================================================================ the drop ceiling, the panels
TB = 0.3      # T-bar width
def ceilings():
    hx0, hz0, hx1, hz1 = HALL
    for b in L.SOLID:
        x0, y0, z0, x1, y1, z1, m = b
        if m == 'ceiltile': B('br_ceil', CEILC, x0, y0, z0, x1, y1, z1, bev=0.0)
    # T-bars on lines 3 and 9 studs into every cell (so one tile sits in each cell's middle, its panel in it); their ends
    # stop a hair short of the ceiling's edges (an end in the plane of the slab's edge face fought it)
    def strips(y, x0, z0, x1, z1):
        k = math.ceil((x0 - 3) / 6.0)
        while 3 + 6 * k < x1:
            u = 3 + 6 * k
            if u > x0 + 0.2: B('br_ceil', TBAR, u - TB / 2, y - 0.12, z0 + 0.05, u + TB / 2, y + 0.02, z1 - 0.05, bev=0.0)
            k += 1
        k = math.ceil((z0 - 3) / 6.0)
        while 3 + 6 * k < z1:
            u = 3 + 6 * k
            if u > z0 + 0.2: B('br_ceil', TBAR, x0 + 0.05, y - 0.1, u - TB / 2, x1 - 0.05, y + 0.03, u + TB / 2, bev=0.0)
            k += 1
    # the low ceiling: the crop minus the hall, as four rectangles round it
    for (x0, z0, x1, z1) in ((-EDGE, -EDGE, EDGE, hz0), (-EDGE, hz1, EDGE, EDGE), (-EDGE, hz0, hx0, hz1), (hx1, hz0, EDGE, hz1)):
        strips(CEIL, x0, z0, x1, z1)
    strips(HH, hx0, hz0, hx1, hz1)
    # one panel in the middle of every cell (the hall: a big one per 2 x 2 cells, on the odd corners, clear of its pillars)
    n = dict(lamp=0, dead=0, flick=0)
    for i in range(L.I0, L.I1):
        for j in range(L.I0, L.I1):
            cx, cz = L.mid(i) * S, L.mid(j) * S
            if hx0 < cx < hx1 and hz0 < cz < hz1: continue
            panel(cx, cz, 2.7, CEIL, n)
    for i in range(23, 38, 2):
        for j in range(23, 38, 2):
            panel(L.gx(i) * S, L.gx(j) * S, 4.2, HH, n, big=True)
    print('PANELS', n)

def panel(cx, cz, r, y, n, big=False):
    dead = any(in_rect(cx, cz, d) for d in DARK)
    # (the web's three flicker groups, each dying on its own: br_flickA / B / C, one mesh each for the client to flicker)
    fk = None if dead else next((d[6] for d in FLICK if in_rect(cx, cz, d)), None)
    flick = fk is not None
    # the housing: a shallow box flush with the ceiling (its face 0.1 below), the diffuser inset in it
    B('br_ceil', TBAR, cx - r - 0.25, y - 0.1, cz - r - 0.25, cx + r + 0.25, y + 0.05, cz + r + 0.25, bev=0.0)
    # (critic r1 7: "flush rectangles with no frame lip") a lip framing the diffuser, a little below the ceiling
    fall('br_ceil', TBAR, [fb(cx - r - 0.3, y - 0.3, cz - r - 0.3, cx + r + 0.3, y - 0.12, cz - r + 0.02), fb(cx - r - 0.3, y - 0.3, cz + r - 0.02, cx + r + 0.3, y - 0.12, cz + r + 0.3),
                          fb(cx - r - 0.3, y - 0.3, cz - r + 0.02, cx - r + 0.02, y - 0.12, cz + r - 0.02), fb(cx + r - 0.02, y - 0.3, cz - r + 0.02, cx + r + 0.3, y - 0.12, cz + r - 0.02)])
    if dead:
        B('br_dead', DEAD, cx - r, y - 0.16, cz - r, cx + r, y - 0.05, cz + r, bev=0.0); n['dead'] += 1
    else:
        B(('br_flick' + {'ceilflick': 'A', 'ceilflick2': 'B', 'ceilflick3': 'C'}[fk]) if flick else 'br_lamp', LAMP, cx - r, y - 0.16, cz - r, cx + r, y - 0.05, cz + r, bev=0.0, kind='neon')
        n['flick' if flick else 'lamp'] += 1
    if big:  # a cross bar over the big panel (two diffusers' frames)
        B('br_ceil', TBAR, cx - 0.15, y - 0.2, cz - r, cx + 0.15, y - 0.04, cz + r, bev=0.0)

# ================================================================ tile: the Wet Room, the stairs, the pool rooms
def tiled(model, x0, y0, z0, x1, y1, z1, rows=3.0, col=TILE):
    """a tiled box: white with pale grout bands round it every `rows` studs up (a little thicker than the box)"""
    B(model, col, x0, y0, z0, x1, y1, z1, bev=0.0)
    k = math.ceil((y0 + 0.4) / rows)
    while k * rows < y1 - 0.4:
        y = k * rows
        B(model, GROUT, x0 - 0.03, y - 0.06, z0 - 0.03, x1 + 0.03, y + 0.06, z1 + 0.03, bev=0.0)
        k += 1

def tile_floor(model, x0, y1, z0, x1, z1, thick=0.15, every=3.0):
    """a tiled floor: white tiles, pale grout lines a hair proud every `every` studs (the floor's own joints)"""
    B(model, TILE, x0, y1 - thick, z0, x1, y1, z1, bev=0.0)
    k = math.ceil((x0 + 0.3) / every)
    while k * every < x1 - 0.3:
        u = k * every; B(model, GROUT, u - 0.06, y1 - 0.05, z0, u + 0.06, y1 + 0.02, z1, bev=0.0); k += 1
    k = math.ceil((z0 + 0.3) / every)
    while k * every < z1 - 0.3:
        u = k * every; B(model, GROUT, x0, y1 - 0.05, u - 0.06, x1, y1 + 0.025, u + 0.06, bev=0.0); k += 1

def tile_and_stairs():
    pools = [(w[0], w[2], w[3], w[5]) for w in L.WATER]
    for b in L.SOLID:
        x0, y0, z0, x1, y1, z1, m = b
        if m == 'pooltile':
            if y1 - y0 <= 0.2 and abs(y1) < 0.05:        # the Wet Room's floor
                tile_floor('br_tile', x0, y1, z0, x1, z1)
            elif abs(y1 - PY) < 0.05 and y1 - y0 <= 1.6:   # a pool room's floor
                tile_floor('br_pool', x0, y1, z0, x1, z1, thick=y1 - y0)
            elif y1 < 0:                                   # the pool rooms' walls and pillars
                tiled('br_pool', x0, y0, z0, x1, y1, z1)
            else:                                          # the Wet Room's half walls and pillars
                tiled('br_tile', x0, y0, z0, x1, y1, z1, rows=1.5)
                # (critic r2 7) the vertical joints too, on the floor's 3-stud grid
                if x1 - x0 >= z1 - z0:
                    u = math.ceil((x0 + 0.4) / 3.0) * 3.0
                    while u < x1 - 0.4:
                        B('br_tile', GROUT, u - 0.05, y0 + 0.02, z0 - 0.03, u + 0.05, y1 - 0.02, z1 + 0.03, bev=0.0); u += 3.0
                else:
                    u = math.ceil((z0 + 0.4) / 3.0) * 3.0
                    while u < z1 - 0.4:
                        B('br_tile', GROUT, x0 - 0.03, y0 + 0.02, u - 0.05, x1 + 0.03, y1 - 0.02, u + 0.05, bev=0.0); u += 3.0
                if y1 < 6.0:     # (critic r1 6: "plain tiled blocks with a slab cap") a rounded bullnose cap along a thin wall
                    if min(x1 - x0, z1 - z0) <= 1.6:
                        rb = min(x1 - x0, z1 - z0) / 2 + 0.08
                        if x1 - x0 >= z1 - z0: cylx('br_tile', GROUT, x0 + 0.02, x1 - 0.02, y1 - rb + 0.12, (z0 + z1) / 2, rb, segs=12, bev=0.0)
                        else: cylz('br_tile', GROUT, z0 + 0.02, z1 - 0.02, (x0 + x1) / 2, y1 - rb + 0.12, rb, segs=12, bev=0.0)
                    else:
                        fz('br_tile', GROUT, [fb(x0 - 0.12, y1 - 0.05, z0 - 0.12, x1 + 0.12, y1 + 0.25, z1 + 0.12)], bevel=0.12, segs=2)
        elif m == 'step':
            B('br_stair', TILE, x0, y0, z0, x1, y1, z1, bev=0.0)
            # the nosing on the step's low side (+z: these stairs climb toward -z)
            B('br_stair', GROUT, x0 + 0.02, y1 - 0.25, z1 - 0.35, x1 - 0.02, y1 + 0.03, z1 + 0.06, bev=0.0)
        elif m == 'metal':
            # the rails round the stair holes: a tiled half wall with a steel handrail on top (the hit box is solid)
            tiled('br_stair', x0, y0, z0, x1, y1 - 0.3, z1, rows=1.6)
            if x1 - x0 > z1 - z0: cylx('br_stair', STEEL, x0, x1, y1 - 0.15, (z0 + z1) / 2, 0.3, segs=10, bev=0.0)
            else: cylz('br_stair', STEEL, z0, z1, (x0 + x1) / 2, y1 - 0.15, 0.3, segs=10, bev=0.0)
    # the stair holes' sides through the floor: plain concrete edges (the slab), already drawn by floors()
    # the pool rooms' tiled ceiling under the slab, a strip light down the middle of each room
    for (x0, z0, x1, z1) in pools:
        B('br_pool', TILE, x0, -2.0, z0, x1, -1.8, z1, bev=0.0)
        k = math.ceil((x0 + 0.3) / 3.0)
        while k * 3.0 < x1 - 0.3:
            u = k * 3.0; B('br_pool', GROUT, u - 0.06, -2.04, z0, u + 0.06, -1.95, z1, bev=0.0); k += 1
        along_z = (z1 - z0) >= (x1 - x0)
        if along_z:
            cx = (x0 + x1) / 2
            for zz in frange(z0 + 6, z1 - 3, 12.0):
                lamp_strip(cx, zz, True)
        else:
            cz = (z0 + z1) / 2
            for xx in frange(x0 + 6, x1 - 3, 12.0):
                lamp_strip(xx, cz, False)
    # the Wet Room's puddles (look only, a hair over the floor). (4 Dec 2026, main's ruling in the batch 4 audit: no coloured
    # marks on match floors: the blue water is now a darker, glossy damp patch in the floor's own carpet tone)
    for d in L.DECO:
        if d[6] == 'poolwater' and d[1] > -0.5:
            # (critic r2 6: "razor-straight edges read as a shadow or a hole") a few overlapping round pools inside the old
            # patch: a soft, irregular edge
            import random as _r
            rr_ = _r.Random(int(abs(d[0]) * 13 + abs(d[2]) * 7))
            w_, l_ = d[3] - d[0], d[5] - d[2]
            rad = max(0.5, min(w_, l_) * 0.5)
            n_ = max(2, int(max(w_, l_) / max(rad, 0.5)))
            circ = []
            for k in range(n_):
                t = (k + 0.5) / n_
                px = d[0] + (w_ * t if w_ >= l_ else w_ / 2) + rr_.uniform(-0.25, 0.25) * rad
                pz = d[2] + (l_ * t if l_ > w_ else l_ / 2) + rr_.uniform(-0.25, 0.25) * rad
                circ.append((px, pz, rad * rr_.uniform(0.75, 1.05)))
            # (critic r3 7 / r4: "faceted rims and an overlap line" after the fused pools) ONE outline round the pools'
            # union, traced from their middle and smoothed: no inner rim, no step; the water kind is see-through in game,
            # so the tile's grout shows through it
            pool_outline('br_tile', 'b6bbb5', circ, 0.04, 0.03)

def pool_outline(model, col, circ, y, h, n=96, kind='water'):
    """a flat pool: the outline of a union of circles [(x, z, r)], traced by rays from their middle, smoothed, h thick"""
    import bmesh as _bm
    mx = sum(c[0] for c in circ) / len(circ); mz = sum(c[1] for c in circ) / len(circ)
    rs = []
    for i in range(n):
        a = 2 * math.pi * i / n
        dx, dz = math.cos(a), math.sin(a)
        best = 0.0
        for (cx, cz, r) in circ:
            ox, oz = cx - mx, cz - mz
            b = dx * ox + dz * oz
            disc = b * b - (ox * ox + oz * oz) + r * r
            if disc >= 0: best = max(best, b + math.sqrt(disc))
        rs.append(best)
    for _ in range(3):
        rs = [(rs[i - 1] + 2 * rs[i] + rs[(i + 1) % n]) / 4 for i in range(n)]
    bm = _bm.new()
    lo = [bm.verts.new((mx + math.cos(2 * math.pi * i / n) * rs[i], y, mz + math.sin(2 * math.pi * i / n) * rs[i])) for i in range(n)]
    hi = [bm.verts.new((v.co.x, y + h, v.co.z)) for v in lo]
    bm.faces.new(lo[::-1]); bm.faces.new(hi)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    _bm.ops.recalc_face_normals(bm, faces=bm.faces)
    _bm.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method='BEAUTY', ngon_method='EAR_CLIP')
    K.put(model, kind, col, bm)

# ================================================================ the light dressing pass (4 Dec 2026, main: "true to the
# genre, its emptiness is the point, no clutter, no text or signs"). The cover pieces are hit boxes in the layout
# (backrooms_layout.DRESS_COVER, drawn by walls() like the map's own low walls and pillars); these are look only
CHAIR_FRAME, CHAIR_SEAT, STAIN, GAP = '3e4146', '5f666e', '7d714f', '2c2822'
def chair(x, z, yaw, tipped=False):
    """an office chair, two pieces: the frame (five-star base with casters, gas post, back post) and the cushions"""
    import mathutils
    M = Tr(x, 0, z) @ mathutils.Matrix.Rotation(yaw, 4, 'Y')
    if tipped: M = M @ Tr(0, 0.95, 0) @ mathutils.Matrix.Rotation(math.radians(88), 4, 'Z') @ Tr(0, -0.95, 0)
    fr = [fcyY(0, 0.35, 0, 0.16, 1.15, segs=10), fcyY(0, 0.28, 0, 0.32, 0.2, segs=12)]
    for k in range(5):
        a = 2 * math.pi * k / 5
        fr.append(frod((0.0, 0.4, 0.0), (1.05 * math.cos(a), 0.3, 1.05 * math.sin(a)), 0.09, segs=6))
        fr.append(fcyY(1.05 * math.cos(a), 0.0, 1.05 * math.sin(a), 0.14, 0.24, segs=8))
    # (critic B: "the back post runs up across the backrest's front face", "it doesn't meet the seat") a mount block
    # under the seat's back edge, the post curving out behind the backrest and up into its back
    fr.append(fb(-0.32, 1.3, -0.78, 0.32, 1.5, -0.42))
    fr.append(frod((0.0, 1.4, -0.7), (0.0, 1.62, -1.06), 0.09, segs=6))
    fr.append(frod((0.0, 1.6, -1.06), (0.0, 2.75, -1.06), 0.09, segs=6))
    fr.append(fb(-0.28, 2.3, -1.12, 0.28, 2.9, -0.95))
    for o in fr: o.data.transform(M)
    fall('br_dress', CHAIR_FRAME, fr)
    cu = [fb(-0.8, 1.45, -0.75, 0.8, 1.8, 0.75), fb(-0.78, 2.1, -0.95, 0.78, 3.25, -0.72)]
    for o in cu: o.data.transform(M)
    fz('br_dress', CHAIR_SEAT, cu, bevel=0.14, segs=2)

def dressing():
    # office chairs, left where someone stood up: two in each team's spawn room, one in the third side's, one tipped over
    # in the hall (all 4.7+ studs clear of the spawn points, 2 off the walls)
    for (x, z, yaw) in ((-22.0, 182.0, 0.6), (10.0, 202.0, 3.5), (-46.0, -202.0, 0.8), (-14.0, -182.0, 3.9), (202.0, -2.0, 4.2)):
        chair(x, z, yaw)
    chair(40.0, -40.0, 1.1, tipped=True)
    # a ceiling tile come loose in the long hall, hanging from one edge over a water-stained patch of carpet, its hole dark
    tx0, tz0 = 117.0, 207.0
    B('br_dress', GAP, tx0 + 0.1, CEIL - 0.07, tz0 + 0.1, tx0 + 5.9, CEIL - 0.03, tz0 + 5.9, bev=0.0)
    import mathutils
    Mt = Tr(tx0 + 3.0, CEIL - 0.12, tz0 + 0.12) @ mathutils.Matrix.Rotation(math.radians(38), 4, 'X')
    B('br_dress', CEILC, -2.85, -0.09, 0.0, 2.85, 0.09, 5.7, bev=0.04, M=Mt)
    pool_outline('br_dress', STAIN, [(tx0 + 3.0, tz0 + 4.5, 2.6), (tx0 + 4.6, tz0 + 2.8, 2.0), (tx0 + 1.6, tz0 + 3.4, 1.7)], 0.02, 0.02, kind='plastic')
    # a tile fallen in the hall, lying askew on the carpet, and the dark hole it left in the high ceiling
    B('br_dress', GAP, -38.9, HH - 0.07, 39.1, -33.1, HH - 0.03, 44.9, bev=0.0)
    # (critic B: "a flat unmarked square flush on the carpet reads as a floor mat") broken: a corner snapped off and lying by
    # it, the tile propped on its broken piece at a tilt
    # (critic B r2: "the snapped corner lies well away, the raised edge stands clear with nothing propping it") one edge
    # rests on the carpet, the other on its snapped corner and a second chunk lying under it
    tilt = math.radians(4.0)
    Rt = mathutils.Matrix.Rotation(math.radians(23), 4, 'Y') @ mathutils.Matrix.Rotation(tilt, 4, 'X')
    Mf = Tr(-35.5, 0.02 + 2.85 * math.sin(tilt), 43.0) @ Rt
    tile_pts = [(-2.85, -2.85), (2.85, -2.85), (2.85, 0.9), (1.1, 2.85), (-2.85, 2.85)]
    K.plate('br_dress', CEILC, [(u, v) for (u, v) in tile_pts], 0.18, Mf @ mathutils.Matrix.Rotation(math.radians(-90), 4, 'X'), bev=0.03)
    hi_ = Mf @ mathutils.Vector((0.0, 0.0, -2.2))                 # (under the raised edge)
    for (dx_, dz_, yy_, sz_, yaw_) in ((-0.5, 0.2, 0.0, 1.7, 61), (0.6, -0.1, 0.17, 1.3, 140)):
        Mc = Tr(hi_.x + dx_, yy_, hi_.z + dz_) @ mathutils.Matrix.Rotation(math.radians(yaw_), 4, 'Y')
        K.plate('br_dress', CEILC, [(0.0, 0.0), (sz_, 0.0), (0.0, sz_ * 1.1)], 0.17, Mc @ mathutils.Matrix.Rotation(math.radians(-90), 4, 'X'), bev=0.03)
    # (critic B r2: "a black notch where the column's rail meets the wall's rail"; r3: the fillet blocks added for it stood
    # taller and prouder than both rails) no fillet: the column's rail wraps the pillar and runs into the wall rail's face,
    # the two boxes meeting in a clean inside corner

def frange(a, b, step):
    out, v = [], a
    while v <= b + 1e-6: out.append(v); v += step
    return out

def lamp_strip(cx, cz, along_z):
    a, b = (0.9, 4.0) if along_z else (4.0, 0.9)
    B('br_pool', GROUT, cx - a - 0.2, -2.12, cz - b - 0.2, cx + a + 0.2, -1.98, cz + b + 0.2, bev=0.0)
    B('br_lamp', LAMP, cx - a, -2.22, cz - b, cx + a, -2.1, cz + b, bev=0.0, kind='neon')

# ================================================================ the Office
def office():
    for b in L.SOLID:
        x0, y0, z0, x1, y1, z1, m = b
        if m == 'cubicle':
            # a fabric partition in a pale frame, a cap along its top, posts at its ends
            B('br_office', CUBE, x0 - 0.1, y0 + 0.3, z0 + 0.25, x1 + 0.1, y1 - 0.3, z1 - 0.25, bev=0.0) if (z1 - z0) > (x1 - x0) else \
                B('br_office', CUBE, x0 + 0.25, y0 + 0.3, z0 - 0.1, x1 - 0.25, y1 - 0.3, z1 + 0.1, bev=0.0)
            ax_ = (x1 - x0) >= (z1 - z0)
            ox, oz = (0.0, 0.15) if ax_ else (0.15, 0.0)
            B('br_office', CUBEF, x0 - ox, y1 - 0.3, z0 - oz, x1 + ox, y1, z1 + oz, bev=0.08)
            B('br_office', CUBEF, x0 - ox * 0.8, y0, z0 - oz * 0.8, x1 + ox * 0.8, y0 + 0.32, z1 + oz * 0.8, bev=0.0)
            for zz in ((z0, z0 + 0.35), (z1 - 0.35, z1)) if (z1 - z0) > (x1 - x0) else ():
                B('br_office', CUBEF, x0 - 0.16, y0, zz[0], x1 + 0.16, y1 - 0.02, zz[1], bev=0.05)
            for xx in ((x0, x0 + 0.35), (x1 - 0.35, x1)) if (x1 - x0) >= (z1 - z0) else ():
                B('br_office', CUBEF, xx[0], y0, z0 - 0.16, xx[1], y1 - 0.02, z1 + 0.16, bev=0.05)
        elif m == 'plaster':
            # a desk: a top over a solid modesty panel and two end panels (the hit box is solid to the top)
            B('br_office', DESK, x0 - 0.1, y1 - 0.25, z0 - 0.1, x1 + 0.1, y1, z1 + 0.1, bev=0.08)
            # (Backrooms critic r2: "the lower grey box reads as a placeholder") ONE desk body: a kneehole let into its long
            # face, a drawer pedestal beside it with three drawer lines
            ax_ = (x1 - x0) >= (z1 - z0)
            if ax_:
                kx0, kx1 = x0 + (x1 - x0) * 0.42, x1 - 0.35
                zf_, sg_ = (z1, 1) if (z0 + z1) / 2 < 0 else (z0, -1)          # (the face toward the room, not the wall)
                zi_, zo_ = (zf_ - 0.5, zf_ + 1) if sg_ > 0 else (zf_ - 1, zf_ + 0.5)
                zd0, zd1 = (zf_ - 0.1, zf_ + 1) if sg_ > 0 else (zf_ - 1, zf_ + 0.1)
                cuts = [fb(kx0, y0 - 1, zi_, kx1, y1 - 0.55, zo_)] + [fb(x0 + 0.45, yy - 0.04, zd0, kx0 - 0.4, yy + 0.04, zd1) for yy in (y0 + 0.9, y0 + 1.7)]
            else:
                kz0, kz1 = z0 + (z1 - z0) * 0.42, z1 - 0.35
                xf_, sg_ = (x1, 1) if (x0 + x1) / 2 < 0 else (x0, -1)
                xi_, xo_ = (xf_ - 0.5, xf_ + 1) if sg_ > 0 else (xf_ - 1, xf_ + 0.5)
                xd0, xd1 = (xf_ - 0.1, xf_ + 1) if sg_ > 0 else (xf_ - 1, xf_ + 0.1)
                cuts = [fb(xi_, y0 - 1, kz0, xo_, y1 - 0.55, kz1)] + [fb(xd0, yy - 0.04, z0 + 0.45, xd1, yy + 0.04, kz0 - 0.4) for yy in (y0 + 0.9, y0 + 1.7)]
            fcarve('br_office', CUBEF, [fb(x0 + 0.05, y0, z0 + 0.05, x1 - 0.05, y1 - 0.25, z1 - 0.05)], cuts, bevel=0.05, segs=1, cut_bevel=0.02)
        elif m == 'glass':
            # a monitor: a dark screen on a stand
            B('br_office', SCREEN, x0, y0 + 0.25, z0 - 0.1, x1, y1, z1 + 0.1, bev=0.06)
            cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
            B('br_office', CUBEF, cx - 0.12, y0, cz - 0.12, cx + 0.12, y0 + 0.3, cz + 0.12, bev=0.0)
            B('br_office', CUBEF, cx - 0.5, y0, cz - 0.35, cx + 0.5, y0 + 0.06, cz + 0.35, bev=0.0)
        elif m == 'white':
            # (critic r1 5: "a tiny white box with a teal cap, no bottle shape") ONE cabinet: its dispenser bay let in, two taps,
            # a drip tray
            fcarve('br_office', COOLER, [fb(x0, y0, z0, x1, y1, z1)], [fb(x0 + 0.2, y1 - 1.5, z0 - 1.0, x1 - 0.2, y1 - 0.5, z0 + 0.35)], bevel=0.15, segs=2, cut_bevel=0.05)
            cx_ = (x0 + x1) / 2
            fz('br_office', STEEL, [fb(cx_ + dx - 0.1, y1 - 0.75, z0 + 0.1, cx_ + dx + 0.1, y1 - 0.55, z0 + 0.42) for dx in (-0.35, 0.35)] + [fb(x0 + 0.25, y1 - 1.5, z0 + 0.05, x1 - 0.25, y1 - 1.38, z0 + 0.4)], bevel=0.02, segs=1)
        elif m == 'water':
            r_, cx_, cz_ = (x1 - x0) / 2, (x0 + x1) / 2, (z0 + z1) / 2
            K.lathe('br_office', BOTTLE, [(0.0, y0 - 0.2), (r_ * 0.32, y0 - 0.2), (r_ * 0.36, y0 + 0.35), (r_ * 0.9, y0 + 0.75), (r_, y0 + 1.1), (r_, y1 - 0.35), (r_ * 0.9, y1 - 0.08), (0.0, y1)], cx_, 0, cz_, segs=18, kind='glass')

# ================================================================ lights (Roblox Light instances: about 160 at most)
def lights():
    hx0, hz0, hx1, hz1 = HALL
    n = 0
    # the low rooms: every third cell, offset so the rows land in cell middles; none where the panels are dead
    for i in range(L.I0 + 1, L.I1, 3):
        for j in range(L.I0 + 1, L.I1, 3):
            cx, cz = L.mid(i) * S, L.mid(j) * S
            if hx0 - 6 < cx < hx1 + 6 and hz0 - 6 < cz < hz1 + 6: continue
            if any(in_rect(cx, cz, d, 6.0) for d in DARK + FLICK): continue
            light('point', cx, CEIL - 1.2, cz, (0, -1, 0), 0.85, 34, 0, 'fff0d2'); n += 1
    # the hall: a 4 x 4 grid high up, wider and brighter
    for x in (-64.0, 0.0, 64.0):
        for z in (-64.0, 0.0, 64.0):
            light('point', x + 6, HH - 2.0, z + 6, (0, -1, 0), 1.0, 56, 0, 'fff0d2'); n += 1
    # the pool rooms: along each room's middle every 24 studs
    for w in L.WATER:
        x0, z0, x1, z1 = w[0], w[2], w[3], w[5]
        along_z = (z1 - z0) >= (x1 - x0)
        if along_z:
            for zz in frange(z0 + 14, z1 - 6, 36.0): light('point', (x0 + x1) / 2, -4.0, zz, (0, -1, 0), 0.8, 26, 0, 'eef4f0'); n += 1
        else:
            for xx in frange(x0 + 14, x1 - 6, 36.0): light('point', xx, -4.0, (z0 + z1) / 2, (0, -1, 0), 0.8, 26, 0, 'eef4f0'); n += 1
    print('LIGHTS', n)

# ================================================================ surfaces (18 Nov 2026; the owner: "Can you add texture to the back rooms map!!")
# the wallpaper, carpet, ceiling-tile and pool-tile meshes get world-scaled box-projected UVs (one picture repeat per
# TEX size in studs; the wallpaper's repeat is floor to ceiling, so its damp stain sits on the floor), and the layout
# names a picture per colour (L.surfaces): WebArena puts a SurfaceAppearance with it on those meshes.
# The pictures: tools/roblox/backrooms_textures.py (low contrast, no text, no code-like grids)
TEX = {WALL: (6.3, 12.6), WALL_LO: (6.3, 4.2), CARPET: (24.0, 24.0), CEILC: (8.0, 8.0), TILE: (3.0, 3.0)}   # (WALL_LO: the lower panel, 19 Nov)
# (19 Nov 2026: the wallpaper redrawn as fine-patterned paper with a baseboard; the first, 134099267801892, read as planks)
SURFACES = {WALL: 'rbxassetid://92583302593824', WALL_LO: 'rbxassetid://98849919072655', CARPET: 'rbxassetid://100786749937660', CEILC: 'rbxassetid://72927483684048', TILE: 'rbxassetid://122749145143312'}

def add_uvs(objs):
    n = 0
    for ob in objs:
        hx = ob.name.rsplit('_', 1)[-1]
        if hx not in TEX: continue
        tu, tv = TEX[hx]
        me = ob.data
        uvl = me.uv_layers.new(name='UVMap')
        for poly in me.polygons:
            nb = poly.normal
            rn = (nb.x, nb.z, -nb.y)                     # (Blender -> Roblox axes, before turn_for_roblox)
            ax = max(range(3), key=lambda i: abs(rn[i]))
            for li in poly.loop_indices:
                v = me.vertices[me.loops[li].vertex_index].co
                r = (v.x, v.z, -v.y)
                if ax == 1: uv = (r[0] / tu, r[2] / tv)          # floors and ceilings
                elif ax == 0: uv = (r[2] / tu, r[1] / tv)        # walls facing x
                else: uv = (r[0] / tu, r[1] / tv)                # walls facing z
                uvl.data[li].uv = uv
        n += 1
    print('UVS on %d meshes' % n)

_flush_plain = K.flush
def _flush_uv(*a, **k):
    objs = _flush_plain(*a, **k)
    add_uvs(objs)
    return objs
K.flush = _flush_uv

# ================================================================ build
floors(); walls(); ceilings(); tile_and_stairs(); office(); dressing(); lights()
solid = [(b[0], b[1], b[2], b[3], b[4], b[5]) + L.MATS[b[6]] for b in L.SOLID]
K.write_layout(LAYOUT, INFO, solid, [], [tuple(p) for p in L.SPAWNS], L.TEAM, water=[tuple(w) for w in L.WATER],
               src='tools/roblox/backrooms_models.py', rot=[])
if os.path.exists(LAYOUT) and 'WALLPAPER_ID' not in ''.join(SURFACES.values()):   # (the pictures' ids into the layout)
    with open(LAYOUT, encoding='utf-8') as f: _txt = f.read()
    _txt = _txt.rstrip()
    assert _txt.endswith('}')
    _txt = _txt[:-1] + ('\t-- the kit\'s surfaces: a SurfaceAppearance picture per piece colour (WebArena; the meshes carry world UVs)\n'
                        '\tsurfaces = { %s },\n}\n' % ', '.join('["%s"] = "%s"' % (k, v) for k, v in SURFACES.items()))
    with open(LAYOUT, 'w', newline='\n') as f: f.write(_txt)
_tri = {}
for (mname, key), items in K.PIECES.items():
    _tri[mname] = _tri.get(mname, 0) + sum(sum(len(f.verts) - 2 for f in bm.faces) for bm, M in items)
print('TRIS BY MODEL', sorted(_tri.items(), key=lambda kv: -kv[1]), 'total', sum(_tri.values()))

# local studs: (name, camera, look at, lens mm)
VIEWS = [
    ('hall', (-84, 6.0, 84), (30, 9.0, -30), 18),
    ('corridor', (-170, 5.5, 210), (60, 5.5, 210), 22),
    ('office', (140, 6.5, -110), (200, 2.0, -168), 20),
    ('wetroom', (-138, 6.5, -112), (-196, 1.0, -160), 20),
    ('pools', (-186, -8.5, 160), (-186, -10.5, 40), 20),
    ('pools_stair', (-186, -8.0, -100), (-198, -6.0, -140), 20),
    ('att_spawn', (-6, 5.5, 200), (-30, 5.0, 150), 20),
    ('def_spawn', (-44, 5.5, -200), (-30, 5.0, -150), 20),
    ('pillars', (112, 5.5, 112), (186, 4.0, 176), 20),
    ('dress_hall', (-70, 7.0, 70), (20, 2.0, -20), 18),
    ('dress_longhall', (80, 5.5, 210), (150, 4.0, 210), 22),
]
_only = [f[8:].split(',') for f in K.FLAGS if f.startswith('--views=')]
if _only: VIEWS = [v for v in VIEWS if v[0] in _only[0]]
if PREVIEW and '--no-preview' not in K.FLAGS:
    _orig = K.render_previews
    def _render(folder, views, prefix, **pv):
        for (kind, p, d, b, r, a, col) in K.LIGHTS:
            ld = bpy.data.lights.new('l', 'POINT'); ld.energy = b * r * r * 2.2; ld.shadow_soft_size = 1.5
            ld.color = [int(col[j:j + 2], 16) / 255 for j in (0, 2, 4)]
            ob = bpy.data.objects.new('l', ld); bpy.context.scene.collection.objects.link(ob)
            ob.location = (K.P @ Vector((p[0], p[1], p[2], 1))).xyz
        _orig(folder, views, prefix, **pv)
        # (and the panels glow: arenakit's neon emission)
    K.render_previews = _render
K.finish('backrooms', OUT_DIR, PREVIEW, VIEWS, prefix='backrooms', sky=(0.75, 0.68, 0.45), sun_rot=(60, 0, -130), sun_energy=0.0)
