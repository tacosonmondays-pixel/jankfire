# THE BIG HOUSE (3 Dec 2026, hunt-mode): HOUSE HUNT's second house, the kit (headless Blender) and the layout Studio builds
# it from (plan step 3: the architecture; furniture is step 4). Everything comes from hunt_house2_layout.py (plain Python,
# every gate at 0); this turns it into
#   roblox/studio-tools/HuntHouse2Layout.luau   the hit boxes, the roof's tilted slabs, lights, water, and the `hunt` table
#                                               HuntBuild reads (doors, hides, spawns, rooms)
#   <out>/<name>.glb                            the kit (hh2_* models)
# run: blender -b --factory-startup -P tools/roblox/hunt_house2_models.py -- <out dir> [<preview dir>] [--name=hunt_big1]
#      [--no-glb] [--tex=<dir>|<dir>]
# The look: THE HOUSE's palette and pictures (the same uploaded surfaces), chunky structure: thick walls with skirting,
# deep framed openings with stone sills, a solid balustrade, treads with nosings on stringers, a shingled steep gable with
# fascias, brick below lap siding outside, a block-walled basement, a boarded attic. Quiet warm whites, greys and woods.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Matrix, Vector
import arenakit as K
from arenakit import Tr, Ry
import hunt_house2_layout as L
from maplayout import subtract

OUT_DIR = K.ARGS[0] if K.ARGS else os.path.join(K.HERE, 'out_hunthouse2')
PREVIEW = K.ARGS[1] if len(K.ARGS) > 1 else None
LAYOUT = os.path.normpath(os.path.join(K.HERE, '..', '..', 'roblox', 'studio-tools', 'HuntHouse2Layout.luau'))
INFO = dict(name='HuntHouse2', title='THE BIG HOUSE', look='hunt_house', mapId='hunthouse2', kit='hunthouse2',
            origin=(0, 300, -97000), killY=-140, centreX=0, maxTeam=0,
            about='HOUSE HUNT\'s second house (tools/roblox/hunt_house2_layout.py; roblox/docs/HUNT.md section 17)')

# ================================================================ colours (THE HOUSE's: the same pictures by colour)
OAKFLOOR, CARPET, KITFLOOR, BATHFLOOR, STONEFLOOR = 'b39a7c', '8c8780', 'a29a8c', 'dedad0', 'cfc6b4'
PLASTER, CEIL, TRIM, BTILE = 'c4baa6', 'efe5d4', 'f2efe8', 'e2e3de'
BRICK, SIDING, SHINGLE, STONE = '7f5446', 'e4dfd3', '6a6e74', 'cfc6b5'
LAWN, PAVERS, CONC, FENCEB, ASPH = '6f8a55', 'b3a897', '97948d', 'ad9476', '55585c'
GLASS, FROST, BLOCK = 'b8d4dc', 'dfe6e8', 'd3d1cb'
WALNUT, DARK, STEEL = '6f5240', '3c3f44', 'a9aeb2'
BOARDS, RUBBER, POOLTILE, WATERC, HEDGE = 'a58a6a', '4c4f53', '9fc3cf', '5f9fb5', '4f6b3d'
TEXS = {   # colour -> (picture name, studs u, studs v, uploaded image id): THE HOUSE's uploads
    OAKFLOOR: ('oakplank', 16, 16, 123980610531995), CARPET: ('carpet', 16, 16, 93910495940944),
    KITFLOOR: ('kittile2', 16, 16, 101846364880605), BATHFLOOR: ('a_hextile', 4, 4, 100342179355756),
    STONEFLOOR: ('a_stone', 8, 8, 113102432800653), PLASTER: ('plaster3', 8, 8, 70827133416344),
    BTILE: ('rtile_wall', 8, 16, 119608007939948), BRICK: ('a_brick', 6, 6, 128782282184054),
    STONE: ('a_stone', 8, 8, 113102432800653), SIDING: ('siding', 8, 8, 127661606333401),
    SHINGLE: ('shingles', 8, 8, 135435899461861), LAWN: ('lawn2', 24, 24, 118128219477802),
    FENCEB: ('fenceboard', 8, 8, 136590475412292), ASPH: ('asphalt', 24, 24, 72215822270952),
    PAVERS: ('pavers', 8, 8, 90576630175655), CONC: ('concrete', 24, 24, 92719214966737),
}
FLOORCOL = {'oak': OAKFLOOR, 'carpet': CARPET, 'tilefloor': KITFLOOR, 'bathtile': BATHFLOOR, 'stone': STONEFLOOR,
            'concrete': CONC, 'rubber': RUBBER, 'boards': BOARDS}
WALLCOL = {'plaster': PLASTER, 'tile': BTILE, 'block': BLOCK, 'brick': PLASTER, 'boards': BOARDS, 'glass': PLASTER}

# the hit boxes' looks: layout material -> (Roblox material for impacts, colour, web mat)
MATS = {
    'plaster': ('SmoothPlastic', PLASTER, 'plaster'), 'brick': ('Brick', BRICK, 'brick'), 'block': ('Concrete', BLOCK, 'concrete'),
    'boards': ('WoodPlanks', BOARDS, 'wood'), 'floor': ('WoodPlanks', OAKFLOOR, 'wood'), 'step': ('WoodPlanks', OAKFLOOR, 'wood'),
    'rail': ('SmoothPlastic', TRIM, 'plaster'), 'ladder': ('WoodPlanks', WALNUT, 'wood'), 'roof': ('Slate', SHINGLE, 'roof'),
    'glassroof': ('Glass', GLASS, 'glass'), 'glass': ('Glass', GLASS, 'glass'), 'lawn': ('Grass', LAWN, 'grass'),
    'invis': ('SmoothPlastic', 'ffffff', 'none'), 'siding': ('WoodPlanks', SIDING, 'wood'), 'deck': ('WoodPlanks', FENCEB, 'wood'),
    'pooltile': ('Marble', POOLTILE, 'tile'), 'coping': ('Slate', STONE, 'stone'),
}
def mat_of(m):
    if m in MATS: return MATS[m]
    if m.startswith('furn_'):
        k = m[5:]
        return ('Grass' if k.startswith('hedge') else 'WoodPlanks', HEDGE if k.startswith('hedge') else 'b8b1a3', 'furniture')
    raise KeyError(m)

LVY = L.LVY

# ================================================================ helpers
def B(model, col, x0, y0, z0, x1, y1, z1, bev=0.06, kind='plastic', flat=False, segs=2):
    if x1 - x0 < 0.02 or y1 - y0 < 0.02 or z1 - z0 < 0.02: return
    K.B(model, col, x0, y0, z0, x1, y1, z1, bev=min(bev, (x1 - x0) / 3, (y1 - y0) / 3, (z1 - z0) / 3), kind=kind, flat=flat, segs=segs)

def oriented(model, col, origin, X, Y, Z, x0, y0, z0, x1, y1, z1, bev=0.15, kind='plastic', segs=2):
    M = Matrix(((X[0], Y[0], Z[0], origin[0]), (X[1], Y[1], Z[1], origin[1]), (X[2], Y[2], Z[2], origin[2]), (0, 0, 0, 1)))
    K.B(model, col, x0, y0, z0, x1, y1, z1, bev=bev, kind=kind, segs=segs, M=M)

def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])

def rects_minus(rects, holes):
    for h in holes: rects = subtract(rects, h)
    return rects

def doors_on(lv, axis, line, tol=0.6):
    return [d for d in L.DOORS if d['lv'] == lv and d['axis'] == axis and abs(d['line'] - line) <= tol]

def run_minus(a0, a1, holes):
    segs = [(a0, a1)]
    for (h0, h1) in holes:
        nxt = []
        for (s0, s1) in segs:
            if h1 <= s0 or h0 >= s1: nxt.append((s0, s1)); continue
            if s0 < h0: nxt.append((s0, h0))
            if h1 < s1: nxt.append((h1, s1))
        segs = nxt
    return [(s0, s1) for (s0, s1) in segs if s1 - s0 > 0.2]

def model_for(lv, what): return 'hh2_%s_%s' % (what, lv)

# ================================================================ floors and ceilings
def floors():
    for r in L.ROOMS:
        x0, z0, x1, z1 = r['r']
        lv = r['lv']
        y = LVY[lv] if r['id'] != 'garage' else L.PATIO
        rects = rects_minus([(x0, z0, x1, z1)], L.VOIDS.get(lv, []))
        for (a, b, c, d) in rects: B(model_for(lv, 'floor'), FLOORCOL.get(r['floor'], OAKFLOOR), a, y - 0.4, b, c, y, d, bev=0.03, flat=True)
    # thresholds through the walls (the floor's own colour inside, stone at the outside doors)
    for d in L.DOORS:
        if d['kind'] in ('hatch',): continue
        y = d['y0']
        th = [w for w in L.WALLS if w[7] == d['lv'] and w[0] == d['axis'] and w[1] - 0.01 <= d['line'] <= w[2] + 0.01]
        if not th: continue
        c0, c1 = th[0][1], th[0][2]
        out = d['kind'] in ('front', 'back', 'slide')
        col = STONE if out else OAKFLOOR
        if d['axis'] == 'x': B(model_for(d['lv'], 'floor'), col, d['a0'], y - 0.4, c0, d['a1'], y + (0.1 if out else 0.0), c1, flat=not out)
        else: B(model_for(d['lv'], 'floor'), col, c0, y - 0.4, d['a0'], c1, y + (0.1 if out else 0.0), d['a1'], flat=not out)

def ceilings():
    above = {'B': 'G', 'G': 'U', 'U': 'A'}
    for r in L.ROOMS:
        lv = r['lv']
        if lv == 'A' or r['id'] in ('garage', 'sunroom'): continue
        x0, z0, x1, z1 = r['r']
        top = LVY[lv] + L.CLEAR
        rects = rects_minus([(x0, z0, x1, z1)], L.VOIDS.get(above[lv], []))
        for (a, b, c, d) in rects: B(model_for(lv, 'ceil'), CEIL, a, top - 0.25, b, c, top, d, flat=True)
    # the foyer's double height: its ceiling is the upper floor's, over the void
    for (a, b, c, d) in L.VOIDS.get('U', []):
        if (c - a) * (d - b) > 40: B(model_for('U', 'ceil'), CEIL, a, L.U0 + L.CLEAR - 0.25, b, c, L.U0 + L.CLEAR, d, flat=True)
    # the garage's ceiling, the sunroom's glass roof
    g = L.GARAGE
    B('hh2_garage', 'e9e7e2', g[0] + 0.5, 14.7, g[1] + 0.5, g[2] - 0.5, 15.0, g[3] - 0.5, flat=True)   # (4 Dec, critic round 1: inset 2 left sky between it and the walls, and it wore the floor's cracked concrete)
    s = L.SUN
    B('hh2_sun', GLASS, s[0] + 0.5, 12.5, s[1] + 0.5, s[2] - 0.5, 13.0, s[3] - 0.5, kind='glass')
    for i in range(7):
        x = s[0] + 1 + (s[2] - s[0] - 2) * i / 6
        B('hh2_sun', TRIM, x - 0.25, 12.4, s[1], x + 0.25, 13.3, s[3], bev=0.06)

# ================================================================ walls
def footprint_of(box):
    for f in L.footprint('G'):
        if f[0] - 0.01 <= box[0] and box[3] <= f[2] + 0.01 and f[1] - 0.01 <= box[2] and box[5] <= f[3] + 0.01: return f
    return (L.OX0, L.OZ0, L.OX1, L.OZ1)

def covered_above(x0, z0, x1, z1, y):
    """(4 Dec, critic round 1: the tops of the walls below showed through the floors as strips) is this wall top under
    something at level y: a room's floor over its middle, or a wall standing on it"""
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    for r in L.ROOMS:
        if abs(LVY[r['lv']] - y) > 0.01: continue
        a, b, c, d = r['r']
        if a - 0.01 <= cx <= c + 0.01 and b - 0.01 <= cz <= d + 0.01: return True
    for w in L.SOLID:
        if w[6] in ('brick', 'plaster', 'block', 'boards') and abs(w[1] - y) < 0.01 and w[0] <= cx <= w[3] and w[2] <= cz <= w[5]:
            return True
    return False

def walls():
    levels = sorted(LVY.values())
    for b in L.SOLID:
        x0, y0, z0, x1, y1, z1, m = b
        if m not in ('brick', 'plaster', 'block', 'boards'): continue
        lv = 'B' if y1 <= L.G0 + 0.01 and y0 < L.G0 - 1 else ('A' if y0 >= L.A0 - 0.01 else ('U' if y0 >= L.U0 - 0.01 else 'G'))
        if m != 'brick':
            # (4 Dec, critic round 1) a wall whose top is a floor's top (0, 13, 26) z-fought with that floor: under a floor
            # or a wall it stops 0.42 down, under the floor's slab; no bevel, so its joins with the next wall leave no
            # groove (the dashed seams along the walls)
            top = y1
            if any(abs(y1 - lvy) < 0.01 for lvy in levels) and covered_above(x0, z0, x1, z1, y1): top = y1 - 0.42
            B(model_for(lv, 'wall'), WALLCOL[m], x0, y0, z0, x1, top, z1, bev=0.0)
            continue
        f = footprint_of(b)
        inside_col = BLOCK if lv == 'B' or f == L.GARAGE else PLASTER
        if lv == 'B':                                        # (the basement's outside walls: block, below the lawn)
            B(model_for(lv, 'wall'), BLOCK, x0, y0, z0, x1, y1, z1, bev=0.04); continue
        if lv == 'A':
            B(model_for(lv, 'wall'), SIDING, x0, y0, z0, x1, y1, z1, bev=0.04)
            continue
        # outside: brick to the string course (y 3 over the ground floor), lap siding above; a plaster liner inside
        out_col_low, out_col_high = BRICK, (SIDING if y1 > 6 else BRICK)
        if f == L.SUN:
            B('hh2_sun', BRICK, x0, y0, z0, x1, min(y1, 3.0), z1, bev=0.06)
            if y1 > 3.0:
                B('hh2_sun', TRIM, x0, 3.0, z0, x1, 3.4, z1, bev=0.06)
                B('hh2_sun', GLASS, x0 + (0.8 if x1 - x0 < 3 else 0), 3.4, z0 + (0.8 if z1 - z0 < 3 else 0), x1 - (0.8 if x1 - x0 < 3 else 0), min(y1, 12.0), z1 - (0.8 if z1 - z0 < 3 else 0), kind='glass')
                B('hh2_sun', TRIM, x0, min(y1, 12.0), z0, x1, y1, z1, bev=0.06)
            continue
        mid = L.U0 if y1 > L.U0 + 1 else 3.0
        B(model_for(lv, 'ext'), out_col_low, x0, y0, z0, x1, min(y1, max(y0 + 0.1, 3.0 if lv == 'G' else y0 + 0.1)), z1, bev=0.05)
        if y1 > 3.0 or lv == 'U':
            yb = max(y0, 3.0) if lv == 'G' else y0
            B(model_for(lv, 'ext'), out_col_high if lv == 'U' else BRICK, x0, yb, z0, x1, y1, z1, bev=0.05)
        # the liner on the inside face (toward the outline's middle); (4 Dec) under the next floor it stops 0.42 down, as
        # the inside walls do, so its top doesn't z-fight with that floor along the walls
        ly1 = y1 - 0.42 if (any(abs(y1 - lvy) < 0.01 for lvy in levels) and lv in ('B', 'G')) else y1
        cx, cz = (f[0] + f[2]) / 2, (f[1] + f[3]) / 2
        # (4 Dec, critic round 1: red brick inside the nook, the garden room, the kitchen) the liner goes on every face that
        # has a room in front of it: the main block's back wall is inside where the extension meets it, both sides
        def room_at(px, pz):
            for r in L.ROOMS:
                if r['lv'] != lv: continue
                a, b_, c, d = r['r']
                if a - 0.01 <= px <= c + 0.01 and b_ - 0.01 <= pz <= d + 0.01: return True
            return False
        if (x1 - x0) >= (z1 - z0):
            mid = (x0 + x1) / 2
            faces = [zf for zf in (z0, z1) if room_at(mid, zf + (-0.6 if zf == z0 else 0.6))]
            if not faces: faces = [z0 if abs(z0 - cz) < abs(z1 - cz) else z1]
            for zi in faces:
                B(model_for(lv, 'wall'), inside_col, x0, max(y0, LVY[lv]), min(zi, zi + (-0.12 if zi == z0 else 0.12)), x1, ly1, max(zi, zi + (-0.12 if zi == z0 else 0.12)), bev=0.0)
        else:
            mid = (z0 + z1) / 2
            faces = [xf for xf in (x0, x1) if room_at(xf + (-0.6 if xf == x0 else 0.6), mid)]
            if not faces: faces = [x0 if abs(x0 - cx) < abs(x1 - cx) else x1]
            for xi in faces:
                B(model_for(lv, 'wall'), inside_col, min(xi, xi + (-0.12 if xi == x0 else 0.12)), max(y0, LVY[lv]), z0, max(xi, xi + (-0.12 if xi == x0 else 0.12)), ly1, z1, bev=0.0)
    # the stone string course round the main block, at the upper floor (a band 0.8 tall, 0.35 proud)
    for (a, b, c, d) in ((L.OX0 - 0.35, L.OZ1, L.OX1 + 0.35, L.OZ1 + 0.35), (L.OX0 - 0.35, L.OZ0 - 0.35, L.OX1 + 0.35, L.OZ0),
                         (L.OX0 - 0.35, L.OZ0, L.OX0, L.OZ1), (L.OX1, L.OZ0, L.OX1 + 0.35, L.OZ1)):
        B('hh2_ext_G', STONE, a, L.U0 - 0.6, b, c, L.U0 + 0.2, d, bev=0.1)

def skirting():
    """a skirting board round every room (0.6 tall, 0.15 proud), broken at its doors"""
    for r in L.ROOMS:
        if r['kind'] in ('crawl',) or r['id'] in ('garage', 'sunroom'): continue
        lv = r['lv']
        y = LVY[lv]
        x0, z0, x1, z1 = r['r']
        for (ax, line, a0, a1, s) in (('x', z0 - 0.5, x0, x1, 1), ('x', z1 + 0.5, x0, x1, -1), ('z', x0 - 0.5, z0, z1, 1), ('z', x1 + 0.5, z0, z1, -1)):
            holes = [(d['a0'] - 0.3, d['a1'] + 0.3) for d in doors_on(lv, ax, line, 1.6)]
            holes += [v[:2] if ax == 'x' else v[1::2] for v in []]
            for (p, q) in run_minus(a0, a1, holes):
                if ax == 'x':
                    zz = z0 if s > 0 else z1
                    B(model_for(lv, 'trim'), TRIM, p, y, min(zz, zz + s * 0.15), q, y + 0.6, max(zz, zz + s * 0.15), bev=0.04)
                else:
                    xx = x0 if s > 0 else x1
                    B(model_for(lv, 'trim'), TRIM, min(xx, xx + s * 0.15), y, p, max(xx, xx + s * 0.15), y + 0.6, q, bev=0.04)

# ================================================================ windows and door frames
def frame(model, ax, c0, c1, a0, a1, y0, y1, w=0.35, depth=0.22, sill=True, col=TRIM):
    """an architrave on both faces of an opening (sides and head), a stone sill outside for a window"""
    for (cf, sgn) in ((c0, -1), (c1, 1)):
        ca, cb = sorted((cf, cf + sgn * depth))
        if ax == 'x':
            B(model, col, a0 - w, y0, ca, a0, y1 + w, cb, bev=0.06); B(model, col, a1, y0, ca, a1 + w, y1 + w, cb, bev=0.06)
            B(model, col, a0 - w, y1, ca, a1 + w, y1 + w, cb, bev=0.06)
        else:
            B(model, col, ca, y0, a0 - w, cb, y1 + w, a0, bev=0.06); B(model, col, ca, y0, a1, cb, y1 + w, a1 + w, bev=0.06)
            B(model, col, ca, y1, a0 - w, cb, y1 + w, a1 + w, bev=0.06)

def windows():
    for wi in L.WINDOWS:
        wr = L._win_rect(wi)
        if not wr: continue
        ax, c0, c1, a0, a1 = wr
        y0, y1, kind, lv = wi[3], wi[4], wi[5], wi[6]
        mdl = model_for(lv, 'win')
        if kind == 'rollup':
            # the garage's roll-up door, shut (HuntBuild may make it work later): panels and their seams
            for k in range(8):
                ya, yb = y0 + (y1 - y0) * k / 8, y0 + (y1 - y0) * (k + 1) / 8
                B('hh2_garage', 'e8e4dc', a0, ya + 0.04, c0 + 0.6, a1, yb - 0.04, c0 + 1.0, bev=0.1)
            frame('hh2_garage', ax, c0, c1, a0, a1, y0, y1, w=0.5, col=TRIM)
            continue
        cm = (c0 + c1) / 2
        gl = FROST if kind == 'frost' else GLASS
        if ax == 'x': B(mdl, gl, a0, y0, cm - 0.08, a1, y1, cm + 0.08, kind='glass', flat=True)
        else: B(mdl, gl, cm - 0.08, y0, a0, cm + 0.08, y1, a1, kind='glass', flat=True)
        # the glazing bars: a cross
        am, ym = (a0 + a1) / 2, (y0 + y1) / 2
        if ax == 'x':
            B(mdl, TRIM, am - 0.12, y0, cm - 0.18, am + 0.12, y1, cm + 0.18); B(mdl, TRIM, a0, ym - 0.12, cm - 0.18, a1, ym + 0.12, cm + 0.18)
        else:
            B(mdl, TRIM, cm - 0.18, y0, am - 0.12, cm + 0.18, y1, am + 0.12); B(mdl, TRIM, cm - 0.18, ym - 0.12, a0, cm + 0.18, ym + 0.12, a1)
        frame(mdl, ax, c0, c1, a0, a1, y0, y1)
        # the stone sill outside, a board sill inside
        outward = 1 if (c0 + c1) / 2 > 0 else -1
        co = c1 if outward > 0 else c0
        ci = c0 if outward > 0 else c1
        if ax == 'x':
            B(mdl, STONE, a0 - 0.5, y0 - 0.45, min(co, co + outward * 0.6), a1 + 0.5, y0, max(co, co + outward * 0.6), bev=0.08)
            B(mdl, TRIM, a0 - 0.3, y0 - 0.2, min(ci, ci - outward * 0.35), a1 + 0.3, y0, max(ci, ci - outward * 0.35), bev=0.05)
        else:
            B(mdl, STONE, min(co, co + outward * 0.6), y0 - 0.45, a0 - 0.5, max(co, co + outward * 0.6), y0, a1 + 0.5, bev=0.08)
            B(mdl, TRIM, min(ci, ci - outward * 0.35), y0 - 0.2, a0 - 0.3, max(ci, ci - outward * 0.35), y0, a1 + 0.3, bev=0.05)

def door_frames():
    for d in L.DOORS:
        th = [w for w in L.WALLS if w[7] == d['lv'] and w[0] == d['axis'] and w[1] - 0.01 <= d['line'] <= w[2] + 0.01
              and w[3] <= d['a0'] + 0.01 and d['a1'] - 0.01 <= w[4]]
        if not th: continue
        c0, c1 = th[0][1], th[0][2]
        mdl = model_for(d['lv'], 'trim')
        col = WALNUT if d['kind'] in ('front',) else TRIM
        frame(mdl, d['axis'], c0, c1, d['a0'], d['a1'], d['y0'], d['y1'], w=0.4 if d['kind'] != 'hatch' else 0.25, col=col)
        # the reveal: the opening's lining through the wall's thickness
        if d['kind'] in ('arch', 'open', 'hatch') or d['leaf']:
            if d['axis'] == 'x':
                B(mdl, TRIM, d['a0'], d['y0'], c0, d['a0'] + 0.12, d['y1'], c1); B(mdl, TRIM, d['a1'] - 0.12, d['y0'], c0, d['a1'], d['y1'], c1)
                B(mdl, TRIM, d['a0'], d['y1'] - 0.12, c0, d['a1'], d['y1'], c1)
            else:
                B(mdl, TRIM, c0, d['y0'], d['a0'], c1, d['y1'], d['a0'] + 0.12); B(mdl, TRIM, c0, d['y0'], d['a1'] - 0.12, c1, d['y1'], d['a1'])
                B(mdl, TRIM, c0, d['y1'] - 0.12, d['a0'], c1, d['y1'], d['a1'])

# ================================================================ stairs, rails, the ladder
def stairs():
    for b in L.SOLID:
        x0, y0, z0, x1, y1, z1, m = b
        if m == 'step':
            if y1 - y0 > 1.05:                          # (a filler under a stair's low end: a panelled plinth)
                B('hh2_stair', PLASTER, x0, y0, z0, x1, y1 - 1.0, z1, bev=0.04)
                continue
            B('hh2_stair', OAKFLOOR, x0, y1 - 0.35, z0 - 0.12, x1, y1, z1 + 0.12, bev=0.08)     # the tread with its nosing
            B('hh2_stair', TRIM, x0, y0, z0 + 0.1, x1, y1 - 0.35, z1 - 0.1, bev=0.03)           # the riser and its soffit
        elif m == 'rail':
            B('hh2_rail', TRIM, x0, y0, z0, x1, y1 - 0.25, z1, bev=0.05)
            B('hh2_rail', WALNUT, x0 - 0.12, y1 - 0.3, z0 - 0.12, x1 + 0.12, y1, z1 + 0.12, bev=0.1)
        elif m == 'ladder':
            B('hh2_stair', WALNUT, x0, y1 - 0.3, z0, x1, y1, z1, bev=0.05)
    # the flights' stringers: a sloped board each side, under the treads' ends
    for s in L.STAIRLIST:
        if s.get('axis') == 'x':
            for z in (s['zb'] - 0.25, s['zt'] + 0.25):
                ln = math.hypot(s['x1'] - s['x0'], s['yt'] - s['yb'])
                X = ((s['x0'] - s['x1']) / ln, (s['yt'] - s['yb']) / ln, 0.0)
                Y = (-X[1], X[0], 0.0); Z = cross(X, Y)
                oriented('hh2_stair', WALNUT, (s['x1'], s['yb'], z), X, Y, Z, 0, -0.5, -0.2, ln + 0.6, 0.0, 0.2, bev=0.06)
            continue
        ln = math.hypot((s['zt'] - s['zb']), s['yt'] - s['yb'])
        X = (0.0, (s['yt'] - s['yb']) / ln, (s['zt'] - s['zb']) / ln)
        Y = (0.0, abs(X[2]), -X[1] * (1 if X[2] > 0 else -1))
        if Y[1] < 0: Y = (0.0, -Y[1], -Y[2])
        Z = cross(X, Y)
        for x in (s['x0'] - 0.2, s['x1'] + 0.2):
            oriented('hh2_stair', TRIM, (x, s['yb'], s['zb']), Z if Z[0] > 0 else (-Z[0], -Z[1], -Z[2]), Y, X, -0.2, -1.1, 0, 0.2, 0.3, ln, bev=0.05)

# ================================================================ the roof
def roof():
    for t in L.TILT:
        cx, cy, cz, rx, ry, rz, ux, uy, uz, sx, sy, sz, m = t
        R, U = (rx, ry, rz), (ux, uy, uz)
        F = cross(R, U)
        oriented('hh2_roof', SHINGLE, (cx, cy, cz), R, U, F, -sx / 2, -sy / 2, -sz / 2, sx / 2, sy / 2, sz / 2, bev=0.15)
        # the fascia along its low edge and the boards under it (inside the attic)
        oriented('hh2_roof', TRIM, (cx, cy, cz), R, U, F, -sx / 2, -sy / 2 - 0.5, sz / 2 - 0.6, sx / 2, sy / 2, sz / 2 + 0.2, bev=0.08)
        oriented('hh2_attic', BOARDS, (cx, cy, cz), R, U, F, -sx / 2 + 2.2, -sy / 2 - 0.15, -sz / 2 + 0.6, sx / 2 - 2.2, -sy / 2, sz / 2 - 2.0, bev=0.02)
    # the ridge cap
    B('hh2_roof', DARK, L.OX0 - 2, L.A0 + L.EAVE_UP + L.RIDGE_UP + 0.9, -0.8, L.OX1 + 2, L.A0 + L.EAVE_UP + L.RIDGE_UP + 1.6, 0.8, bev=0.2)
    # the garage's flat roof: a membrane over a fascia
    g = L.GARAGE
    B('hh2_garage', '7a7d80', g[0], 15.0, g[1], g[2], 16.0, g[3], bev=0.1)
    B('hh2_garage', TRIM, g[0] - 0.3, 15.0, g[1] - 0.3, g[2] + 0.3, 15.5, g[3] + 0.3, bev=0.1)
    # a chimney on the west gable (the living room's), proud of the roof
    B('hh2_roof', BRICK, -70, L.A0, 30, -64, L.A0 + 24, 36, bev=0.2)
    B('hh2_roof', STONE, -70.4, L.A0 + 24, 29.6, -63.6, L.A0 + 24.8, 36.4, bev=0.12)

# ================================================================ the lot
def grounds():
    x0, z0, x1, z1 = L.LOT
    holes = [(L.OX0, L.OZ0, L.OX1, L.OZ1), L.GARAGE, L.SUN, L.POOL]
    for (a, b, c, d) in rects_minus([(x0, z0, x1, z1)], holes):
        B('hh2_ground', LAWN, a, L.GROUND - 0.6, b, c, L.GROUND, d, bev=0.05, flat=True)
    for (oid, name, a, b, c, d, h) in L.OUTSIDE:
        if oid == 'terrace': B('hh2_ground', PAVERS, a, L.GROUND, b, c, L.PATIO + 0.02, d, bev=0.08, flat=True)
        elif oid == 'drive': B('hh2_ground', ASPH, a, L.GROUND, b, c, L.PATIO, d, bev=0.08, flat=True)
        elif oid == 'walk': B('hh2_ground', PAVERS, a, L.GROUND, b, c, L.GROUND + 0.15, d, bev=0.06, flat=True)
        elif oid.startswith('hedge'): B('hh2_garden', HEDGE, a, L.GROUND, b, c, L.GROUND + h, d, bev=0.8)
        elif oid == 'pool':
            px0, pz0, px1, pz1 = L.POOL
            B('hh2_garden', POOLTILE, px0, L.GROUND - 6.5, pz0, px1, L.GROUND - 5.5, pz1, bev=0.05)
            for (p, q, r_, s) in ((px0, pz0, px0 + 1, pz1), (px1 - 1, pz0, px1, pz1), (px0, pz0, px1, pz0 + 1), (px0, pz1 - 1, px1, pz1)):
                B('hh2_garden', POOLTILE, p, L.GROUND - 5.5, q, r_, L.GROUND - 0.2, s, bev=0.03)
                B('hh2_garden', STONE, p - 0.2, L.GROUND - 0.2, q - 0.2, r_ + 0.2, L.GROUND + 0.25, s + 0.2, bev=0.08)
        elif oid == 'poolhouse':
            B('hh2_garden', SIDING, a, L.GROUND, b, c, L.GROUND + h, b + 1, bev=0.08); B('hh2_garden', SIDING, a, L.GROUND, d - 1, c, L.GROUND + h, d, bev=0.08)
            B('hh2_garden', SIDING, a, L.GROUND, b, a + 1, L.GROUND + h, d, bev=0.08)
            B('hh2_garden', SHINGLE, a - 1, L.GROUND + h, b - 1, c + 1, L.GROUND + h + 1, d + 1, bev=0.15)
            B('hh2_garden', STONE, a, L.GROUND, b, c, L.GROUND + 0.2, d, flat=True)
        elif oid == 'treehouse':
            for (px, pz) in ((a + 1, b + 1), (c - 1, b + 1), (a + 1, d - 1), (c - 1, d - 1)):
                B('hh2_garden', WALNUT, px - 0.6, L.GROUND, pz - 0.6, px + 0.6, L.GROUND + 12, pz + 0.6, bev=0.15)
            B('hh2_garden', FENCEB, a, L.GROUND + 12, b, c, L.GROUND + 13, d, bev=0.1)
            B('hh2_garden', FENCEB, a + 3, L.GROUND + 13, b + 3, c - 3, L.GROUND + 19, d - 3, bev=0.12)
            B('hh2_garden', SHINGLE, a + 2, L.GROUND + 19, b + 2, c - 2, L.GROUND + 20, d - 2, bev=0.15)
        elif oid == 'shed':
            B('hh2_garden', FENCEB, a, L.GROUND, b, c, L.GROUND + h, d, bev=0.12)
            B('hh2_garden', SHINGLE, a - 0.8, L.GROUND + h, b - 0.8, c + 0.8, L.GROUND + h + 0.8, d + 0.8, bev=0.12)
        elif oid == 'doghouse':
            B('hh2_garden', 'b58c5e', a, L.GROUND, b, c, L.GROUND + h - 1, d, bev=0.12)
            B('hh2_garden', '8e4b3e', a - 0.4, L.GROUND + h - 1, b - 0.4, c + 0.4, L.GROUND + h, d + 0.4, bev=0.15)
        elif oid == 'trampoline':
            B('hh2_garden', DARK, a, L.GROUND + 2.6, b, c, L.GROUND + 3.0, d, bev=0.3)
            for (px, pz) in ((a + 1, b + 1), (c - 1, b + 1), (a + 1, d - 1), (c - 1, d - 1)):
                B('hh2_garden', STEEL, px - 0.2, L.GROUND, pz - 0.2, px + 0.2, L.GROUND + 2.6, pz + 0.2, bev=0.05)
        elif oid == 'swings':
            for px in (a, c):
                B('hh2_garden', WALNUT, px - 0.4, L.GROUND, (b + d) / 2 - 3, px + 0.4, L.GROUND + h, (b + d) / 2 + 3, bev=0.12)
            B('hh2_garden', WALNUT, a, L.GROUND + h - 0.8, (b + d) / 2 - 0.4, c, L.GROUND + h, (b + d) / 2 + 0.4, bev=0.12)
    for w in L.WATER:
        B('hh2_garden', WATERC, w[0], w[4] - 0.1, w[2], w[3], w[4], w[5], kind='water', flat=True)

# ================================================================ the furniture and the hide pieces' moving parts
def furniture():
    import hunt_house_props as PR
    import hunt_house_hide as HH
    for (kind, cx, y, cz, turn) in L.FURN:
        if kind in HH.DRAW_HIDE: HH.DRAW_HIDE[kind](Tr(cx, y, cz) @ Ry(turn * math.pi / 2))
        else: PR.draw(kind, cx, y, cz, turn)
    # (the hide pieces' doors, lids and drawers, drawn SHUT at their origins: HuntBuild hangs them from HuntHideData; the
    # house's own doors and props3's moving parts are THE HOUSE's templates, which HuntBuild shares)
    HH.templates_hide()

# ================================================================ lights
LIGHTROOMS = []
def lights():
    for (rid, x, y, z, b, rng, col) in L.LIGHTS:
        if rid in ('porch', 'terrace'):
            K.light('point', x, y, z, (0, -1, 0), b, rng, 0, col); LIGHTROOMS.append((rid, x, y, z)); continue
        lv = next((r['lv'] for r in L.ROOMS if r['id'] == rid), 'G')
        yc = y + 0.6
        K.cyl('hh2_lamp_' + lv, 'f4efe6', x, yc - 1.0, z, 2.1, 1.0, segs=24, bev=0.35, r2=1.6)
        K.cyl('hh2_glow_' + rid, 'fff1dc', x, yc - 1.08, z, 1.45, 0.1, segs=24, bev=0.03, kind='neon')
        K.light('spot', x, yc - 1.3, z, (0, -1, 0), 2.0, rng, 130, 'ffdcb8'); LIGHTROOMS.append((rid, x, yc - 1.3, z))

# ================================================================ the layout file
def fmt(v): return K.fmt(v)
def q(s): return '"%s"' % str(s).replace('"', '\\"')

def hunt_luau():
    o = ['\t-- HOUSE HUNT\'s markers for THE BIG HOUSE (hunt_house2_layout.py): HuntBuild reads these. Local studs.', '\thunt = {']
    o.append('\t\tspawns = { %s },' % ', '.join('{ %s }' % ', '.join(fmt(v) for v in s) for s in L.SPAWNS))
    o.append('\t\t-- doors (with a leaf): id, kind, axis (the wall\'s run), line, a0, a1, y0, y1, hinge ("a0" | "a1"), swing (+1 / -1)')
    o.append('\t\tdoors = {')
    for d in L.DOORS:
        if not d['leaf']: continue
        o.append('\t\t\t{ id = %s, kind = %s, axis = %s, line = %s, a0 = %s, a1 = %s, y0 = %s, y1 = %s, hinge = %s, swing = %d },' % (
            q(d['id']), q('int' if d['kind'] == 'door' else d['kind']), q(d['axis']), fmt(d['line']), fmt(d['a0']), fmt(d['a1']),
            fmt(d['y0']), fmt(d['y1']), q(d['hinge']), d['swing']))
    o.append('\t\t},')
    o.append('\t\t-- lights by room: room, x, y, z')
    o.append('\t\tlightRooms = { %s },' % ', '.join('{ %s, %s }' % (q(l[0]), ', '.join(fmt(v) for v in l[1:4])) for l in LIGHTROOMS))
    o.append('\t\t-- the closets you can hide in: id, x0, y0, z0, x1, y1, z1, door id, pose, scale, front x, front z')
    o.append('\t\thides = { %s },' % ', '.join('{ %s, %s, %s, %s, %s, %s, %s }' % (q(h[0]), ', '.join(fmt(v) for v in h[1:7]),
             q(h[7] or ''), q(h[8]), fmt(h[9]), fmt(h[10]), fmt(h[11])) for h in L.HIDES if len(h) < 13))   # (the architecture's: the pieces' are HuntBuild's)
    SEATK = ('sofa3', 'sofa2', 'armchair', 'chair', 'stool', 'bench', 'officechair', 'beanbag', 'sectional')
    def rows(keep):
        return ', '.join('{ %s, %s, %d }' % (q(k), ', '.join(fmt(v) for v in (cx, y, cz)), t) for (k, cx, y, cz, t) in L.FURN if keep(k))
    o.append('\t\t-- seats (HubSeat), beds, TVs, props3 pieces with working parts, fun props: kind, x, y, z, turn')
    o.append('\t\tseats = { %s },' % rows(lambda k: k in SEATK))
    o.append('\t\tbeds = { %s },' % rows(lambda k: k in ('bedking', 'beddouble', 'bunk')))
    o.append('\t\ttvs = { %s },' % ', '.join('{ %s, %d }' % (', '.join(fmt(v) for v in (cx, y, cz)), t) for (k, cx, y, cz, t) in L.FURN if k == 'tvwall'))
    o.append('\t\tp3 = { %s },' % rows(lambda k: k in ('stove', 'fridge', 'toaster', 'sinkunit', 'basin', 'vanity', 'bathtub', 'toilet', 'freezer', 'piano', 'washer', 'dryer', 'toychest')))
    o.append('\t\tfun = { %s },' % rows(lambda k: k in ('washer', 'stove')))
    o.append('\t\t-- the vehicles session\'s hollow hide pieces (HuntBuild hangs their parts from HuntHideData and makes their spots)')
    o.append('\t\tpieces = { %s },' % ', '.join('{ %s, %s, %d }' % (q(k), ', '.join(fmt(v) for v in (cx, y, cz)), t) for (k, cx, y, cz, t) in L.PIECES))
    o.append('\t\t-- (3 Dec) the decoys: their pool, the prop-gun props as real decor (HuntDecoys): model, x, y, z, turn')
    o.append('\t\tdecoys = { %s },' % ', '.join('{ %s, %s, %d }' % (q(d[1]), ', '.join(fmt(v) for v in (d[2], d[3], d[4])), d[5]) for d in L.decoys()))
    o.append('\t\t-- the house\'s zone (its lot: the look, and who is in it): x0, y0, z0, x1, y1, z1')
    o.append('\t\tzone = { %s },' % ', '.join(fmt(v) for v in (L.LOT[0], -20.0, L.LOT[1], L.LOT[2], 70.0, L.LOT[3])))
    o.append('\t\trooms = { %s },' % ', '.join('{ %s, %s, %s, %s }' % (q(r['id']), q(r['name']), q(r['lv']), ', '.join(fmt(v) for v in r['r'])) for r in L.ROOMS))
    o.append('\t},')
    return '\n'.join(o) + '\n'

def write():
    solid = [b[:6] + mat_of(b[6]) for b in L.SOLID]
    tilt = [t[:12] + mat_of(t[12]) + ('b', '') for t in L.TILT]
    spawns = [(s[0], s[1] + 0.1, s[2]) for s in L.SPAWNS]
    K.write_layout(LAYOUT, INFO, solid, [], spawns, {}, water=[tuple(w) for w in L.WATER], src='tools/roblox/hunt_house2_models.py', tilt=tilt)
    with open(LAYOUT, encoding='utf-8') as f: txt = f.read().rstrip()
    assert txt.endswith('}')
    surf = ['["%s"] = "rbxassetid://%d"' % (hx, iid) for hx, (name, tu, tv, iid) in sorted(TEXS.items()) if iid]
    extra = hunt_luau() + '\t-- the kit\'s surfaces: a SurfaceAppearance picture per piece colour\n\tsurfaces = { %s },\n' % ', '.join(surf)
    txt = txt[:-1] + extra + '}\n'
    with open(LAYOUT, 'w', newline='\n') as f: f.write(txt)
    print('LAYOUT %s: %d chars, %d surfaces' % (LAYOUT, len(txt), len(surf)))

# ================================================================ the UVs: world-scaled box projection per textured colour
def add_uvs(objs):
    n = 0
    for ob in objs:
        hx = ob.name.rsplit('_', 1)[-1]
        if hx not in TEXS: continue
        _, tu, tv, _id = TEXS[hx]
        me = ob.data
        uvl = me.uv_layers.new(name='UVMap')
        for poly in me.polygons:
            nb = poly.normal
            rn = (nb.x, nb.z, -nb.y)
            ax = max(range(3), key=lambda i: abs(rn[i]))
            for li in poly.loop_indices:
                v = me.vertices[me.loops[li].vertex_index].co
                r = (v.x, v.z, -v.y)
                if ax == 1: uv = (r[0] / tu, r[2] / tv)
                elif ax == 0: uv = (r[2] / tu, r[1] / tv)
                else: uv = (r[0] / tu, r[1] / tv)
                uvl.data[li].uv = uv
        n += 1
    print('UVS on %d meshes' % n)
_flush_plain = K.flush
def _flush_uv(*a, **k):
    objs = _flush_plain(9000)
    add_uvs(objs)
    return objs
K.flush = _flush_uv

def extent():
    lo, hi = [1e9] * 3, [-1e9] * 3
    for (model, key), items in K.PIECES.items():
        for bm, M in items:
            for v in bm.verts:
                w = M @ v.co
                for k in range(3): lo[k] = min(lo[k], w[k]); hi[k] = max(hi[k], w[k])
    span = max(hi[k] - lo[k] for k in range(3))
    print('KIT EXTENT x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f (largest %.0f)%s' % (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2],
          span, '  TOO BIG' if span > 2040 else ''))

# ================================================================ build
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
floors(); ceilings(); walls(); skirting(); windows(); door_frames(); stairs(); roof(); grounds(); lights(); furniture()
write()
extent()
VIEWS = [
    ('front', (70, 60, 230), (0, 18, 30), 30),
    ('garden', (-20, 60, -260), (-10, 6, -90), 32),
    ('aerial', (230, 280, 260), (10, 0, -40), 35),
    ('foyer', (-4, 7, 38), (10, 9, 20), 26),
]
kitname = ([f.split('=', 1)[1] for f in K.FLAGS if f.startswith('--name=')] or ['hunthouse2'])[0]
# --only=<prefix>,<prefix>: a part kit (uploads cap at 20 MB: the architecture hh2_ in one, the furniture hp_ + hx_ in another)
only = [f.split('=', 1)[1].split(',') for f in K.FLAGS if f.startswith('--only=')]
if only:
    for key in [k for k in K.PIECES if not any(k[0].startswith(pf) for pf in only[0])]: del K.PIECES[key]
    print('ONLY', sorted({k[0] for k in K.PIECES})[:12])
import zfightfix
zfightfix.fix(K.PIECES)
objs = K.flush()
if PREVIEW:
    K.render_previews(PREVIEW, VIEWS, 'big', sky=(0.62, 0.7, 0.8), sun_rot=(52, 0, -140), sun_energy=3.0)
if '--no-glb' not in K.FLAGS:
    import rbxglb
    rbxglb.turn_for_roblox()
    os.makedirs(OUT_DIR, exist_ok=True)
    out = os.path.join(OUT_DIR, kitname + '.glb')
    print('WROTE %s %d bytes' % (out, rbxglb.export_glb(out)))
