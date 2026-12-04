# BAZAAR for Roblox (17 Nov 2026), ported from the web map "bazaar": a walled desert market town at the end of the day.
# The owner: "We do need more maps ... We can bring over some of the other ones!!" (the biggest of the three).
#
# The layout is the web's, box for box (tools/roblox/arenas/bazaar.json, x3): the city wall with its corner towers and
# four gatehouses, the covered Grand Bazaar in the middle (its domes, the lamp tower over the fountain, stall islands),
# the caravanserai north, the dye works and the canal south, the spice market, the carpet yard, the tea house and the
# potters in the corners, the gate plazas west and east where the teams come in (the web's own team spawns), every
# house you can go into, its stairs and its roof. The streets' gentle bumps are the web's shaped ground (its boxes merged
# into fewer hit boxes, same surface).
# The look is new and quiet: one family of warm plasters and sandstone, wood, a muted brass, colour only on the awnings
# (dusty), the domes (one muted turquoise) and the dye in the vats; rugs a quiet warm grey (nothing loud on a floor).
#
# run: blender -b --factory-startup -P tools/roblox/bazaar_models.py -- <out_dir> [preview_dir]
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arenakit as K
from arenakit import B, cyl, cylx, cylz, ring, sphere, poly, plate, blob, light, Tr, Ry
# (4 Dec 2026, the batch 4 prop audit: "can they be one piece?") the one-piece builders and the leaf cards
import bmesh, random
from mathutils import Vector, Matrix
from onepiece import fz, fcarve, fall, fb, flathe, fcyY, frod, FK
import onepiece as OP

OUT_DIR = K.ARGS[0] if K.ARGS else os.path.join(K.HERE, 'out_bazaar')
PREVIEW = K.ARGS[1] if len(K.ARGS) > 1 else None
os.makedirs(OUT_DIR, exist_ok=True)
LAYOUT = os.path.normpath(os.path.join(K.HERE, '..', '..', 'roblox', 'studio-tools', 'BazaarLayout.luau'))
D = K.load('bazaar')
S = K.S

INFO = dict(name='Bazaar', title='BAZAAR', look='bazaar', mapId='bazaar', kit='bazaar',
            origin=(0, 0, 54000),     # its own site (Platform z 42000, Crate z 30000, v2 z 18000)
            killY=D['killY'] * S, centreX=0, maxTeam=0)

# ---------------------------------------------------------------- palette (one warm family; colour only on awnings, domes, dye)
PLASTER, PLASTER2 = 'd2c3a7', 'bfae92'
ADOBE, ADOBE2 = 'c09f79', 'a88966'
PAINT = {'plaster': PLASTER, 'sidemint': 'b8bea6', 'sidepink': 'cdb0a0', 'sideorange': 'cca57c', 'sidelemon': 'd0bf8d',
         'sidelilac': 'b6acb3', 'adobe': ADOBE, 'brick': 'a8735a'}
TILE, TILE2, TJOINT = 'b3a284', 'a8977a', '86765e'
ROOF, ROOF2 = 'a88c68', '97805f'
STONE, STONE2, MARBLE = '9e9483', '8a8070', 'd6cfc2'
WOOD, WOOD2 = '86684b', '6e5440'
SAND, SAND2, SJOINT = 'c3a982', 'b89e78', '9e8565'
BRASS, BRASS2 = 'b49250', '957840'
DOME, DOME2 = '5f8c86', '6b7f95'
AWN = {'cloth': 'c4b08c', 'pink': 'b48d82', 'toyteal': '6c918c', 'toyyellow': 'c2a462', 'magenta': '93697a', 'leopard': 'b8996a', 'camo': '7f8566', 'toypink': 'b48d82'}
GOODS = {'pottery': 'a46f58', 'carpet': '7f5d57', 'cloth': 'b9a88a', 'toyyellow': 'c2a462', 'toyred': '9f5f52', 'toyorange': 'bf8656',
         'toygreen': '7c8a62', 'shelfstock': '9a8c74', 'camel': '9e8160', 'barrel': '7a5c42', 'crate': 'a88b68', 'plywood': 'a58d6c',
         'leaves': '6e7f58', 'leaves2': '61724f', 'hedge': '6a7756', 'tire': '3f4247', 'magenta': '93697a', 'yellow': 'c2a462',
         'toyteal': '6c918c', 'toypink': 'b48d82', 'pink': 'b48d82', 'camo': '7f8566', 'leopard': 'b8996a', 'roofg': ROOF2}
RUG = '857a6c'
WATER, DYE = '6f8d8e', {'dyemagenta': '8a5a6e', 'dyeyellow': 'b89a52', 'dyeblue': '5a7090', 'dyemint': '78968a', 'dyetoyred': '965a50', 'dyetoyteal': '5a8a86'}
LAMP, WARM = 'f4efe6', 'f6ddb8'

def colour(mat):
    if mat in PAINT: return PAINT[mat]
    if mat in GOODS: return GOODS[mat]
    if mat in AWN: return AWN[mat]
    return {'tile': TILE, 'roof': ROOF, 'stone': STONE, 'marble': MARBLE, 'wood': WOOD, 'sand': SAND, 'gold': BRASS,
            'roofteal': DOME, 'roofblue': DOME2, 'carpet': GOODS['carpet']}.get(mat, PLASTER2)

HITMAT = {'wood': 'Wood', 'plywood': 'Wood', 'crate': 'Wood', 'barrel': 'Wood', 'sand': 'Sand', 'stone': 'Slate', 'marble': 'Marble',
          'gold': 'Metal', 'cloth': 'Fabric', 'carpet': 'Fabric', 'leaves': 'Grass', 'leaves2': 'Grass', 'hedge': 'Grass', 'camel': 'Fabric',
          'tire': 'Rubber', 'brick': 'Brick', 'pottery': 'Brick'}
def hit(mat): return HITMAT.get(mat, 'SmoothPlastic'), (RUG if mat == 'carpet' else colour(mat))

def sb(b): return K.sb(b)

# ================================================================ the dressing
LEVELS = [0.0, 10.8, 21.6, 32.4]          # a house's storeys (the web's 3.6 m)

def wall_piece(m, x0, y0, z0, x1, y1, z1, col):
    """a plastered wall piece: over a window or a door a stone lintel, under a window a sill, a darker plinth at the foot"""
    B(m, col, x0, y0, z0, x1, y1, z1, bev=0.12, segs=1)
    thinX = (x1 - x0) < (z1 - z0)
    def band(yy0, yy1, c, out):
        if thinX: B(m, c, x0 - out, yy0, z0 + 0.03, x1 + out, yy1, z1 - 0.03, bev=0.08, segs=1)
        else: B(m, c, x0 + 0.03, yy0, z0 - out, x1 - 0.03, yy1, z1 + out, bev=0.08, segs=1)
    lvl = max([v for v in LEVELS if v <= y0 + 0.6] or [0.0])
    if y0 - lvl > 1.5 and y1 - y0 < 9: band(y0, y0 + 0.55, STONE, 0.18)          # a lintel
    if y1 - lvl < 7.5 and y1 - lvl > 1.5 and y0 - lvl < 0.6: band(y1 - 0.35, y1, STONE, 0.28)   # a sill
    if y0 < 0.6 and y1 > 2.5: band(max(y0, -0.2), 1.0, PLASTER2 if col != ADOBE else ADOBE2, 0.1)

def floor_plate(m, x0, y1, z0, x1, z1, col, col2, joint, grid):
    B(m, joint, x0, y1 - 0.5, z0, x1, y1 - 0.04, z1, bev=0.0)
    gx = math.floor(x0 / grid) * grid
    while gx < x1 - 1e-6:
        gz = math.floor(z0 / grid) * grid
        while gz < z1 - 1e-6:
            a0, a1, b0, b1 = max(gx, x0), min(gx + grid, x1), max(gz, z0), min(gz + grid, z1)
            if a1 - a0 > 0.12 and b1 - b0 > 0.12:
                g = 0.06
                c = col if (int(round(gx / grid)) + int(round(gz / grid))) % 2 == 0 else col2
                B(m, c, a0 + (g if a0 > x0 + 1e-6 else 0), y1 - 0.4, b0 + (g if b0 > z0 + 1e-6 else 0),
                  a1 - (g if a1 < x1 - 1e-6 else 0), y1, b1 - (g if b1 < z1 - 1e-6 else 0), bev=0.0, flat=True)
            gz += grid
        gx += grid

def is_dome(b): return b['mat'] in ('roofteal', 'roofblue')

LEAF, LEAF2 = '6f8a5b', '627d50'
def frond(base, yaw, length, width, droop, lift):
    """a palm frond: a leaf closing to a point, folded along its rib (Bazaar v2's, the owner's foliage rule)"""
    bm = bmesh.new()
    n = 12
    top_, bot = [], []
    for i in range(n + 1):
        tt = i / n
        xx = length * tt
        yy = lift * length * tt - droop * length * tt * tt
        w = max(0.012, width * math.sin(math.pi * min(0.97, 0.15 + tt * 0.95)) * (1 - 0.15 * tt) * (1.0 - tt ** 3))
        if 0 < i < n: w *= 0.78 if i % 2 else 1.0
        fold = 0.18 * w
        top_.append([Vector((xx, yy + fold * f, sg * w)) for (sg, f) in ((-1, 0.0), (0, 1.0), (1, 0.0))])
        bot.append([Vector((xx, yy + fold * f - 0.1, sg * w)) for (sg, f) in ((-1, 0.0), (0, 1.0), (1, 0.0))])
    M = Matrix.Translation(base) @ Matrix.Rotation(yaw, 4, 'Y')
    T_ = [[bm.verts.new(M @ v) for v in r_] for r_ in top_]
    B_ = [[bm.verts.new(M @ v) for v in r_] for r_ in bot]
    for i in range(n):
        for k in range(2):
            bm.faces.new((T_[i][k], T_[i + 1][k], T_[i + 1][k + 1], T_[i][k + 1]))
            bm.faces.new((B_[i][k + 1], B_[i + 1][k + 1], B_[i + 1][k], B_[i][k]))
        for k in (0, 2):
            bm.faces.new((T_[i][k], B_[i][k], B_[i + 1][k], T_[i + 1][k]))
    bm.faces.new((T_[0][0], T_[0][1], T_[0][2], B_[0][2], B_[0][1], B_[0][0]))
    bm.faces.new((T_[n][2], T_[n][1], T_[n][0], B_[n][0], B_[n][1], B_[n][2]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm

def clusters(bs, gap):
    """boxes grouped where their footprints come within `gap` of each other"""
    out = []
    for b in bs:
        hit = [c for c in out if any(o[0] - gap < b[3] and b[0] - gap < o[3] and o[2] - gap < b[5] and b[2] - gap < o[5] for o in c)]
        merged = [b]
        for c in hit: merged += c; out.remove(c)
        out.append(merged)
    return out

def palm_crowns():
    """(batch 4 critic r1 3: "four flat green planks in an X on a stick, like a propeller") each palm's leaf boxes become a
    crown of folded fronds drooping from a turned boss"""
    lv = [sb(b) for b in D['boxes'] + D['deco'] if b['mat'] in ('leaves', 'leaves2') and sb(b)[4] > 8.0]
    for c in clusters(lv, 3.0):
        cx = sum((b[0] + b[3]) / 2 for b in c) / len(c); cz = sum((b[2] + b[5]) / 2 for b in c) / len(c)
        top = max(b[4] for b in c)
        span = max(max(b[3] for b in c) - min(b[0] for b in c), max(b[5] for b in c) - min(b[2] for b in c))
        base = Vector((cx, top - 0.6, cz))
        rr = random.Random(int(abs(cx) * 7 + abs(cz) * 3))
        for i in range(9):
            a = 2 * math.pi * i / 9 + rr.random() * 0.3
            L1 = span * 0.5 * (0.85 + rr.random() * 0.25)
            K.put('bz_palm', 'plastic', LEAF if i % 2 else LEAF2, frond(base, math.atan2(-math.sin(a), math.cos(a)), L1, 1.6, 0.75 + (i % 3) * 0.12, 0.7))
        fz('bz_palm', '7d6449', [flathe([(0.0, -1.1), (0.8, -1.0), (1.25, -0.5), (1.3, 0.1), (0.95, 0.5), (0.4, 0.75), (0.0, 0.8)], cx, top - 0.9, cz, segs=14)], bevel=0.0)

def turned_pot(m, cx, cz, r, h, y0, col):
    """a clay pot: ONE closed turned body (Bazaar v2's)"""
    fz(m, col, [flathe([(0.0, 0.0), (r * 0.62, 0.0), (r * 0.8, h * 0.08), (r * 0.95, h * 0.22), (r, h * 0.45), (r * 0.95, h * 0.62), (r * 0.85, h * 0.78),
                        (r * 0.6, h * 0.9), (r * 0.55, h * 0.93), (r * 0.64, h * 0.97), (r * 0.64, h), (r * 0.48, h), (r * 0.42, h * 0.95), (0.0, h * 0.95)], cx, y0, cz, segs=28)], bevel=0.0)

def domes():
    """the web's onion domes (stacks of five boxes, hit boxes kept): one smooth dome over each stack, a brass finial"""
    stacks = {}
    for b in D['boxes'] + D['deco']:
        if not is_dome(b): continue
        x0, y0, z0, x1, y1, z1 = sb(b)
        k = (round((x0 + x1) / 2, 1), round((z0 + z1) / 2, 1))
        stacks.setdefault(k, []).append((y0, y1, (x1 - x0) / 2, b['mat']))
    for (cx, cz), parts in stacks.items():
        parts.sort()
        if max(abs(cx), abs(cz)) + parts[0][2] > 990:       # past the kit's limit: they stay backdrop boxes (a kit reaching
            for (y0_, y1_, rr_, mt_) in parts:              # past 1,000 studs is shrunk whole by Roblox)
                B('bz_far', DOME if mt_ == 'roofteal' else DOME2, cx - rr_, y0_, cz - rr_, cx + rr_, y1_, cz + rr_, bev=0.0)
            continue
        if max(abs(cx), abs(cz)) > 900:                     # the far town's domes (critic r1 4: "blocks with a lid slab"): one turned dome
            base, r = parts[0][0], parts[0][2]; h = parts[-1][1] - base
            K.lathe('bz_far', DOME if parts[0][3] == 'roofteal' else DOME2, [(r, base), (r, base + h * 0.3), (r * 0.8, base + h * 0.65), (r * 0.4, base + h * 0.92), (0, base + h)], cx, 0, cz, segs=12)
            continue
        base, r = parts[0][0], parts[0][2]
        top = parts[-1][1]
        h = top - base
        col = DOME if parts[0][3] == 'roofteal' else DOME2
        prof = [(r * 0.98, base), (r * 1.02, base + h * 0.12), (r * 1.0, base + h * 0.35), (r * 0.86, base + h * 0.58),
                (r * 0.6, base + h * 0.8), (r * 0.3, base + h * 0.95), (r * 0.1, base + h * 1.08), (0, base + h * 1.14)]
        K.lathe('bz_domes', col, prof, cx, 0, cz, segs=32)
        ring('bz_domes', BRASS2, cx, base - 0.1, base + 0.5, cz, r * 0.92, r * 1.06, segs=32)
        # (critic r1 6: "thin stacked gold cylinders") the finial turned as ONE piece: a neck, a bulb, a point
        fr_ = max(0.35, r * 0.06)
        K.lathe('bz_domes', BRASS, [(0, 0), (fr_ * 1.6, 0), (fr_, fr_ * 1.2), (fr_ * 2.0, fr_ * 2.6), (fr_ * 2.2, fr_ * 3.4), (fr_ * 1.4, fr_ * 4.4), (fr_ * 0.5, fr_ * 5.4), (0, fr_ * 6.6)],
                cx, base + h * 1.08, cz, segs=14)

def lamp_tower():
    """the Lamp Tower over the fountain: a tiled shaft with brass bands, a balcony, the giant brass lamp on top"""
    m = 'bz_tower'
    x, z, h = 0.0, 0.0, 18 * S
    for yb in (7.6 * S, 11 * S, 16.2 * S):     # (critic D r3 12: the shaft round; its brass bands round with it)
        K.lathe(m, BRASS2, [(0, yb), (6.3, yb), (6.5, yb + 0.2), (6.5, yb + 1.0), (6.3, yb + 1.2), (0, yb + 1.2)], x, 0, z, segs=32)
    # (critic D r2 12: "two 18 x 18 slabs on four posts round a plain square shaft") ONE round gallery: a corbelled floor
    # ring round the shaft, sixteen turned balusters, a moulded rail
    gal = [flathe([(6.2, -1.6), (7.4, -1.2), (9.0, -0.35), (9.4, 0.0), (9.4, 0.55), (6.2, 0.55)], x, h - 6.85, z, segs=32)]
    rail = [(x + 8.78 * math.cos(2 * math.pi * k / 32), h - 3.3, z + 8.78 * math.sin(2 * math.pi * k / 32)) for k in range(33)]
    gal += [frod(rail[k], rail[k + 1], 0.34, segs=8) for k in range(32)]
    for k in range(16):
        a = 2 * math.pi * k / 16 + 0.1
        gal.append(flathe([(0.0, 0.0), (0.32, 0.0), (0.22, 0.4), (0.3, 1.4), (0.2, 2.6), (0.3, 3.0), (0.0, 3.0)], x + 8.78 * math.cos(a), h - 6.32, z + 8.78 * math.sin(a), segs=8))
    fz(m, MARBLE, gal, bevel=0.0)
    # (batch 4 critic r1 2: the genie lamp's handle and spout read as a "6"/"G" on the skyline) a turned brass lantern: a
    # base, a glowing glass drum between four ribs, a domed cap and a finial
    fz(m, BRASS, [flathe([(0.0, 0.0), (5.2, 0.0), (5.2, 0.8), (4.2, 1.4), (3.6, 1.6), (0.0, 1.6)], x, h - 3.0, z, segs=24),
                  flathe([(0.0, 0.0), (4.4, 0.0), (4.4, 0.5), (4.0, 1.4), (3.0, 2.6), (1.4, 3.4), (0.7, 3.8), (1.0, 4.4), (0.5, 5.6), (0.0, 6.2)], x, h + 1.7, z, segs=24)] +
                 [frod((x + 3.2 * math.cos(a), h - 1.5, z + 3.2 * math.sin(a)), (x + 3.2 * math.cos(a), h + 1.8, z + 3.2 * math.sin(a)), 0.35, segs=8) for a in (0.4, 2.0, 3.5, 5.1)], bevel=0.0)
    K.lathe('bz_tower', 'ffcf8f', [(0, h - 1.4), (3.0, h - 1.4), (3.0, h + 1.7), (0, h + 1.7)], x, 0, z, segs=24, kind='neon')
    light('point', x, h + 0.2, z, (0, 1, 0), 1.2, 30, 0, 'ffbf80')

def heightfield():
    """the streets: the web's shaped ground drawn as it draws it, one smooth surface over the hidden stepped hit boxes
    (shared/terrain.js: a 1 m grid of vertex heights; the cells without ground, the canal's, are left open)"""
    t = D['terrain']
    X0, Z0, nx, nz, H, ok = t['x0'], t['z0'], t['nx'], t['nz'], t['H'], t['ok']
    vz = nz + 1
    bm = K.bmesh.new()
    verts = {}
    def v(i, j):
        k = (i, j)
        if k not in verts: verts[k] = bm.verts.new(((X0 + i) * S, H[i * vz + j] * S + 0.02, (Z0 + j) * S))
        return verts[k]
    for i in range(nx):
        for j in range(nz):
            if not ok[i * nz + j]: continue
            a, b, c, d = v(i, j), v(i + 1, j), v(i + 1, j + 1), v(i, j + 1)
            bm.faces.new((a, d, c, b))
    K.bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.normal.y < 0: f.normal_flip()
    K.put('bz_ground', 'plastic', SAND, bm)

FOUNT, POTS = [], []
JARS, FAR, POSTS, FOUNT_C = [], [], [], []
TRUNKS, CARTS, CART_LOADS = {}, [], []
def _c2(s): return ((s[0] + s[3]) / 2, (s[2] + s[5]) / 2)
def _palm_stacks():
    """(critic D r3 11: the palm centres taken from the leaves missed a palm's foot by 2.8 studs, so its lower segments and
    its planter stayed boxes, and a palm whose leaves made two clusters got a second, crownless trunk) each palm from its
    own trunk: the web's 'palm' boxes chained from the ground up; its crown the leaf cluster nearest the top segment"""
    segs = list(dict.fromkeys(sb(b) for b in D['boxes'] + D['deco'] if b.get('pv') == 'palm' and b['mat'] in ('plywood', 'wood')))
    crowns = clusters([sb(b) for b in D['boxes'] + D['deco'] if b['mat'] in ('leaves', 'leaves2') and sb(b)[4] > 8.0], 3.0)
    def d2(a, b): return math.hypot(_c2(a)[0] - _c2(b)[0], _c2(a)[1] - _c2(b)[1])
    out, seen = [], set()
    for f in sorted(segs, key=lambda s: s[1]):
        if f in seen or any(o != f and abs(o[4] - f[1]) < 0.25 and d2(o, f) < 2.0 for o in segs): continue
        chain = [f]; seen.add(f)
        while True:
            nxt = next((s for s in segs if s not in seen and abs(s[1] - chain[-1][4]) < 0.25 and d2(s, chain[-1]) < 2.0), None)
            if nxt is None: break
            chain.append(nxt); seen.add(nxt)
        tx, tz = _c2(chain[-1])
        if crowns:
            cr = min(crowns, key=lambda c: min(math.hypot(_c2(b)[0] - tx, _c2(b)[1] - tz) for b in c))
            q = [sum(_c2(b)[0] for b in cr) / len(cr), sum(_c2(b)[1] for b in cr) / len(cr), min(b[1] for b in cr)]
        else: q = [tx, tz, chain[-1][4]]
        out.append((q, chain))
    return out
PALMS = _palm_stacks()
PALM_C = [q for (q, ch) in PALMS]
PALM_SEG = {s: i for i, (q, ch) in enumerate(PALMS) for s in ch}
PALM_FOOT = [_c2(ch[0]) for (q, ch) in PALMS]
BEDS = [sb(b) for b in D['boxes'] if b['mat'] == 'wood' and abs((sb(b)[4] - sb(b)[1]) - 2.1) < 0.15 and sorted((round(sb(b)[3] - sb(b)[0], 1), round(sb(b)[5] - sb(b)[2], 1))) == [4.8, 7.2]]
def is_shaft(s_):
    """a handcart's shaft: a thin wood bar running out from under a cart's bed (critic D r3 14: drawn twice, the old bar
    beside the cart's own shafts)"""
    if s_[4] - s_[1] > 0.6 or max(s_[3] - s_[0], s_[5] - s_[2]) < 3.0: return False
    for (x0, y0, z0, x1, y1, z1) in BEDS:
        if s_[0] > x1 + 6 or s_[3] < x0 - 6 or s_[2] > z1 + 6 or s_[5] < z0 - 6 or abs(s_[4] - y0) > 0.6: continue
        if s_[0] >= x0 - 0.1 and s_[3] <= x1 + 0.1 and s_[2] >= z0 - 0.1 and s_[5] <= z1 + 0.1: continue
        return True
    return False
# (critic D r3 4: "the old nub's square top sits in the jar's mouth, a grey plate inside it") the jars' bases; whatever
# stands on a base, inside its footprint and under the jar's top, is a hit box only
JAR_BASES = [s for s in (sb(b) for b in D['boxes'] if b['mat'] == 'brick') if max(s[3] - s[0], s[5] - s[2]) > 7.0 and s[4] < 12 and s[1] < 0.5]
def _jar_top(j):
    return max(b[4] for b in (sb(bb) for bb in D['boxes'] if bb['mat'] == 'brick') if b[0] >= j[0] - 0.5 and b[3] <= j[3] + 0.5 and b[2] >= j[2] - 0.5 and b[5] <= j[5] + 0.5)
JAR_TOPS = [_jar_top(j) for j in JAR_BASES]
def in_jar(s_):
    return any(j[0] - 0.5 <= s_[0] and s_[3] <= j[3] + 0.5 and j[2] - 0.5 <= s_[2] and s_[5] <= j[5] + 0.5 and s_[1] >= j[4] - 0.3 and s_[4] <= t + 0.5
               for j, t in zip(JAR_BASES, JAR_TOPS))
# (critic D r3 9: "each rim four separate chamfered bars butted at the corners, plus a second inner ledge") the vats' rim
# bars: hit boxes only, the vat drawn as ONE carved frame round its dye
DYES = [sb(b) for b in D['deco'] if b['mat'].startswith('dye')]
def _rims(d):
    return [s for s in (sb(b) for b in D['boxes'] if b['mat'] == 'stone') if min(s[3] - s[0], s[5] - s[2]) <= 1.6 and s[0] >= d[0] - 1.6 and s[3] <= d[3] + 1.6
            and s[2] >= d[2] - 1.6 and s[5] <= d[5] + 1.6 and d[4] - 1.0 < s[4] < d[4] + 2.5]
VAT_RIMS = {r for d in DYES for r in _rims(d)}
# (critic D r3 7/17: "a slab roof on posts, a box counter, a bolster and rug laid on top") the stalls, each built whole
STALLS = clusters([sb(b) + (b['mat'],) for b in D['boxes'] if b.get('pv') == 'stall'], 1.0)
STALL_BOXES = {s[:6] for c in STALLS for s in c}
# (critic D r3 "NE goods": "a cushion on a bigger cushion, set back") the spice heaps: a square base with a smaller one on it
HEAP_BASE, HEAP_TOP = {}, set()
for _b in D['deco']:
    _s = sb(_b)
    if _b['mat'] in ('wood', 'water', 'lamp', 'sand', 'gold') or _s[4] > 12.0 or abs((_s[3] - _s[0]) - (_s[5] - _s[2])) > 0.2 or max(_s[3] - _s[0], _s[5] - _s[2]) > 3.0 or _s[4] - _s[1] > 1.2: continue
    for _t in D['deco']:
        _u = sb(_t)
        if _t is not _b and abs(_u[1] - _s[4]) < 0.05 and _u[0] > _s[0] and _u[3] < _s[3] and _u[2] > _s[2] and _u[5] < _s[5]:
            HEAP_BASE[_s] = (_u[4], _b['mat']); HEAP_TOP.add(_u); break
# (critic D r3 "a stepped rug pile: three slabs stacked and stepped") rugs folded on a pile: ONE stack
_carp = [sb(b) for b in D['boxes'] if b['mat'] == 'carpet' and sb(b)[4] - sb(b)[1] > 1.0]
RUG_PILES = [c for c in clusters(_carp, -0.5) if len(c) > 1]
RUG_PILE_BOXES = {s for c in RUG_PILES for s in c}
# (critic D r3 22: "a thin deck with two square-ended curb bars on top") the canal bridges, each ONE stone piece
_canal = [sb(b) for b in D['deco'] if b['mat'] == 'water' and max(sb(b)[3] - sb(b)[0], sb(b)[5] - sb(b)[2]) > 100]
BRIDGES = []
for _d in (sb(b) for b in D['boxes'] if b['mat'] == 'stone'):
    if abs(_d[4] - _d[1] - 0.9) > 0.1 or not any(_d[2] < w[2] and _d[5] > w[5] and _d[0] < w[3] and _d[3] > w[0] for w in _canal): continue
    _cb = [s for s in (sb(b) for b in D['boxes'] if b['mat'] == 'stone') if abs(s[1] - _d[4]) < 0.05 and min(s[3] - s[0], s[5] - s[2]) <= 1.0
           and s[0] >= _d[0] - 0.05 and s[3] <= _d[3] + 0.05 and s[2] >= _d[2] - 0.05 and s[5] <= _d[5] + 0.05]
    BRIDGES.append((_d, _cb))
BRIDGE_BOXES = {s for (d, cb) in BRIDGES for s in [d] + cb}
# (critic D r3 view 1: "the basin a plain box with a water sheet on it and four posts") the court's well: basin, posts and
# a hipped roof in one
WELLS = []
for _r in (sb(b) for b in D['boxes'] if b['mat'] == 'roofg'):
    _p = [s for s in (sb(b) for b in D['boxes'] if b['mat'] == 'wood') if abs(s[4] - _r[1]) < 0.05 and s[0] >= _r[0] and s[3] <= _r[3] and s[2] >= _r[2] and s[5] <= _r[5]]
    _bs = [s for s in (sb(b) for b in D['boxes'] if b['mat'] == 'stone') if _p and abs(s[4] - _p[0][1]) < 0.05 and s[0] <= _r[3] and s[3] >= _r[0] and s[2] <= _r[5] and s[5] >= _r[2]]
    if len(_p) == 4 and _bs: WELLS.append((_r, _p, _bs[0]))
WELL_BOXES = {s for (r, p, b) in WELLS for s in [r, b] + p}
FEET = []
DESERT = []
def desert():
    """(critic D r4-r7, main: "a straight floor seam outside the wall") the desert's boxes fused into ONE slab: drawn as
    separate boxes their tops lay edge to edge in one plane and the flicker fix stepped one, a dark line across the sand.
    Each box overlaps its neighbours a little so the union closes"""
    if DESERT:
        fz('bz_desert', SAND, [fb(b[0] - 0.05, b[1], b[2] - 0.05, b[3] + 0.05, b[4], b[5] + 0.05) for b in DESERT], bevel=0.0)
# (critic D r4: "all 11 grey back panels survived the stall rebuild: blank flat slabs hanging off the ground") a stall's
# back wall: a cloth curtain hung from the stall's rear eave down to the ground, in folds
BACKS = [s for s in (sb(b) + (b['mat'],) for b in D['boxes']) if sorted((round(s[3] - s[0], 2), round(s[5] - s[2], 2))) == [0.15, 9.6] and abs(s[4] - s[1] - 6.0) < 0.05]
BACK_BOXES = {s[:6] for s in BACKS}
GOODS_MATS = set(GOODS) | set(AWN) | {'carpet', 'cloth', 'pottery'}
def on_bed(s_, mat):
    return mat != 'wood' and any(abs(s_[1] - b[4]) < 0.3 and s_[0] >= b[0] - 0.5 and s_[3] <= b[3] + 0.5 and s_[2] >= b[2] - 0.5 and s_[5] <= b[5] + 0.5 for b in BEDS)
FINIALS = [(-42.0, -42.0), (42.0, -42.0), (-42.0, 42.0), (42.0, 42.0)]     # (the side domes: their old brass stick and cube)

def lantern(m, cx, cy, cz, hang_to=None, s=1.0):
    """(4 Dec 2026, Bazaar critic D r2: "glowing cubes under a separate slab cap, floating") ONE turned brass lantern -
    a foot, a cage of four ribs round a glowing glass drum, a domed cap with a ring - hung on a rod or a chain link"""
    y0 = cy - 0.9 * s
    fz(m, BRASS2, [flathe([(0.0, 0.0), (0.75 * s, 0.0), (0.75 * s, 0.18 * s), (0.5 * s, 0.32 * s), (0.0, 0.32 * s)], cx, y0, cz, segs=12),
                   flathe([(0.0, 0.0), (0.85 * s, 0.0), (0.85 * s, 0.15 * s), (0.55 * s, 0.55 * s), (0.22 * s, 0.75 * s), (0.0, 0.8 * s)], cx, y0 + 1.42 * s, cz, segs=12)] +
                  [frod((cx + 0.62 * s * math.cos(a), y0 + 0.25 * s, cz + 0.62 * s * math.sin(a)), (cx + 0.62 * s * math.cos(a), y0 + 1.48 * s, cz + 0.62 * s * math.sin(a)), 0.07 * s, segs=6) for a in (0.785, 2.356, 3.927, 5.498)], bevel=0.0)
    K.lathe(m, WARM, [(0, y0 + 0.3 * s), (0.5 * s, y0 + 0.3 * s), (0.56 * s, y0 + 0.9 * s), (0.5 * s, y0 + 1.45 * s), (0, y0 + 1.45 * s)], cx, 0, cz, segs=12, kind='neon')
    top = y0 + 2.2 * s
    if hang_to is not None and hang_to > top + 0.1:
        fall(m, BRASS2, [frod((cx, top - 0.05, cz), (cx, hang_to + 0.15, cz), 0.06 * s, segs=6)])
    return top

def swag(m, col, p0, p1, sag=1.0, r=0.1, n=10):
    """a rope or cord hung between two points"""
    pts = []
    for k in range(n + 1):
        t = k / n
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t - sag * 4 * t * (1 - t), p0[2] + (p1[2] - p0[2]) * t))
    fall(m, col, [frod(pts[k], pts[k + 1], r, segs=6) for k in range(n)])

def ceiling_over(x, y, z, reach=8.0):
    """the underside of the nearest box over (x, z) within reach above y (a roof to hang from), or None"""
    best = None
    for b in D['boxes']:
        x0, y0, z0, x1, y1, z1 = sb(b)
        if x0 <= x <= x1 and z0 <= z <= z1 and y < y0 <= y + reach:
            best = y0 if best is None else min(best, y0)
    return best

def camel(c):
    """(critic D r2 11: "a boxy body on stick legs") ONE camel over the web's eight camel boxes: a rounded body, the hump
    rising out of it, a curved neck to the head, four jointed legs, a tail"""
    body = max(c, key=lambda b: (b[3] - b[0]) * (b[4] - b[1]) * (b[5] - b[2]))
    x0, y0, z0, x1, y1, z1 = body
    along_x = (x1 - x0) >= (z1 - z0)
    cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
    L_ = max(x1 - x0, z1 - z0); R_ = min(y1 - y0, min(x1 - x0, z1 - z0)) / 2
    head = max(c, key=lambda b: b[4])
    hx, hz = (head[0] + head[3]) / 2, (head[2] + head[5]) / 2
    fwd = (1.0 if hx > cx else -1.0) if along_x else (1.0 if hz > cz else -1.0)
    def P(u, y, v): return (cx + u, y, cz + v) if along_x else (cx + v, y, cz + u)
    Mb = Tr(cx, cy, cz) @ (Matrix.Rotation(math.pi / 2, 4, 'Y') if along_x else Matrix.Identity(4))
    parts = [FK.lathe_solid([(0.0, -L_ / 2), (R_ * 0.7, -L_ / 2 + 0.25), (R_ * 1.02, -L_ * 0.3), (R_, 0.0), (R_ * 1.0, L_ * 0.3), (R_ * 0.72, L_ / 2 - 0.2), (0.0, L_ / 2)], segs=16, M=Mb)]
    # (critic D r4: "the hump a separate cap with a dark crease all round") the hump rising out of the back: wider, lower
    # (r5: "still a cap: its lower edge overhangs the back") the hump's foot inside the body's width, rising out of the back
    # where the two widths meet, so the surfaces run into each other with no lip
    hb = min(R_ * 0.84, 1.3)
    parts.append(flathe([(0.0, 0.0), (hb, 0.0), (hb * 0.97, 0.5), (hb * 0.86, 1.0), (hb * 0.66, 1.55), (hb * 0.38, 1.95), (0.0, 2.1)], *P(-0.3 * fwd, y1 - 1.0, 0.0), segs=18))
    legs = [b for b in c if (b[4] - b[1]) > 3.0 and max(b[3] - b[0], b[5] - b[2]) < 1.0 and b[1] < 0.6]
    for lb in legs:
        lx, lz = (lb[0] + lb[3]) / 2, (lb[2] + lb[5]) / 2
        # (critic D r3 6: "the legs read as straight posts with no knee") a knee a little forward, bulging, the leg tapering
        kn = (lx + (0.16 * fwd if along_x else 0.0), y0 * 0.5, lz + (0.0 if along_x else 0.16 * fwd))
        parts.append(frod((lx, y0 + 0.4, lz), kn, 0.38, segs=8))
        parts.append(flathe([(0.0, -0.36), (0.36, -0.28), (0.44, 0.0), (0.38, 0.26), (0.0, 0.34)], kn[0], kn[1], kn[2], segs=10))
        parts.append(frod(kn, (lx, lb[1] + 0.12, lz), 0.27, segs=8))
        parts.append(flathe([(0.0, 0.0), (0.42, 0.0), (0.36, 0.22), (0.0, 0.25)], lx, lb[1], lz, segs=8))
    nb = [b for b in c if b is not head and b is not body and (b[4] - b[1]) > 3.0 and b[1] > 3.0]
    neck_top = (hx, head[1] + 0.3, hz)
    nbase = P(fwd * (L_ / 2 - 0.6), cy + 0.6, 0.0)
    mid = ((nbase[0] + neck_top[0]) / 2 + (0.5 * fwd if along_x else 0.0), (nbase[1] + neck_top[1]) / 2 - 0.4, (nbase[2] + neck_top[2]) / 2 + (0.0 if along_x else 0.5 * fwd))
    # (critic D r4: "the neck two straight angular tubes") a curve, its joints rounded
    nk = []
    for i in range(7):
        t = i / 6
        nk.append(tuple((1 - t) ** 2 * nbase[j] + 2 * (1 - t) * t * mid[j] + t * t * neck_top[j] for j in range(3)))
    for i in range(6):
        ra = 0.62 - 0.13 * i / 6
        parts.append(frod(nk[i], nk[i + 1], ra, segs=10))
        if 0 < i: parts.append(FK.lathe_solid([(0.0, -ra), (ra * 0.72, -ra * 0.7), (ra, 0.0), (ra * 0.72, ra * 0.7), (0.0, ra)], segs=10, M=Tr(*nk[i]) @ OP.UP))
    hl = max(head[3] - head[0], head[5] - head[2])
    hc = ((head[0] + head[3]) / 2, (head[1] + head[4]) / 2, (head[2] + head[5]) / 2)
    hM = Tr(*hc) @ (Matrix.Rotation(math.pi / 2, 4, 'Y') if along_x else Matrix.Identity(4))
    parts.append(FK.lathe_solid([(0.0, -hl / 2), (0.5, -hl / 2 + 0.25), (0.6, 0.0), (0.42, hl / 2 - 0.15), (0.0, hl / 2)], segs=12, M=hM))
    parts.append(frod(P(-fwd * (L_ / 2 - 0.2), cy + 0.5, 0.0), P(-fwd * (L_ / 2 + 0.3), cy - 1.3, 0.0), 0.16, segs=6))
    fz('bz_goods', GOODS['camel'], parts, bevel=0.16, segs=3)

def dune2(x, z, Ld, Wd, Hd, yaw, col, nu=72, nv=30):
    """(critic D r2 15: "identical buns") a crescent dune (Bazaar v2's): a gentle windward slope to a sharp crest, a steep
    lee face, the crest bending downwind to its horns; a height field sunk into the plain"""
    bm = bmesh.new()
    H = []
    for i in range(nu + 1):
        u = -Ld / 2 + Ld * i / nu
        row = []
        for j in range(nv + 1):
            v = -Wd / 2 + Wd * j / nv
            q = (2 * v / Wd) ** 2
            g = max(0.0, 1 - q) ** 0.6
            c_ = 0.12 * Ld + 0.3 * Ld * q
            tt = u - c_
            f = max(0.0, 1 + tt / (0.62 * Ld)) ** 1.5 if tt < 0 else max(0.0, 1 - tt / (0.1 * Ld + 0.1 * Ld * q))
            row.append(Hd * f * g)
        H.append(row)
    # (critic D r3 18: "the crests a stepped sawtooth, the lee faces dark fans with serrated edges") finer, and smoothed twice
    for _ in range(2):
        H = [[H[i][j] if i in (0, nu) or j in (0, nv) else 0.5 * H[i][j] + 0.125 * (H[i - 1][j] + H[i + 1][j] + H[i][j - 1] + H[i][j + 1]) for j in range(nv + 1)] for i in range(nu + 1)]
    rows = [[bm.verts.new((-Ld / 2 + Ld * i / nu, H[i][j] - 0.6, -Wd / 2 + Wd * j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
    for f_ in bm.faces:
        if f_.normal.y < 0: f_.normal_flip()
    K.put('bz_dunes', 'plastic', col, bm, Tr(x, -0.2, z) @ Ry(yaw))
def dress():
    for b in D['boxes']:
        if b.get('ter') or is_dome(b): continue
        x0, y0, z0, x1, y1, z1 = sb(b)
        sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
        mat = b['mat']
        col = colour(mat)
        s6 = (x0, y0, z0, x1, y1, z1)
        if s6 in STALL_BOXES or s6 in VAT_RIMS or s6 in BRIDGE_BOXES or s6 in WELL_BOXES or s6 in BACK_BOXES: continue      # (drawn whole: stalls(), deco(), bridges(), wells())
        if mat == 'barrel':
            barrel(s6); continue
        if mat in GOODS_MATS and y1 < 12.0 and goods_box(s6, mat): continue
        if b.get('pv') == 'camel': continue                 # (the camels: camel(); critic D r3 6: the blanket plate dropped)
        if mat == 'brick' and in_jar(s6): continue
        if mat != 'sand' and not b.get('ter') and in_jar(s6): continue
        if mat in ('wood', 'plywood') and is_shaft(s6): continue
        if s6 in RUG_PILE_BOXES:
            if s6 == min(next(c for c in RUG_PILES if s6 in c), key=lambda q: q[1]): rug_pile(next(c for c in RUG_PILES if s6 in c))
            continue
        if mat == 'marble' and y0 < 0.1 and (y1 < 2.6 or (sy > 6 and max(sx, sz) < 2.5)) and any(
                w['mat'] == 'water' and abs((w['min'][0] + w['max'][0]) * 1.5 - (x0 + x1) / 2) < 14 and abs((w['min'][2] + w['max'][2]) * 1.5 - (z0 + z1) / 2) < 14 for w in D['deco']):
            FOUNT.append((x0, y0, z0, x1, y1, z1)); continue
        if mat == 'pottery' and max(sx, sz) < 4.0:
            POTS.append((x0, y0, z0, x1, y1, z1)); continue
        if mat == 'gold' and any(abs((x0 + x1) / 2 - fx_) < 2 and abs((z0 + z1) / 2 - fz_) < 2 for (fx_, fz_) in FINIALS) and y0 > 28:
            continue          # (critic D r2 13: the old brass stick and cube left inside the new turned finial: hit box only)
        if s6 in JAR_BASES:
            JARS.append(s6); continue                       # (critic D r2 5: "stepped boxes with a nub": big turned jars)
        if mat == 'pottery' and abs(sx - 4.2) < 0.2 and abs(sz - 4.2) < 0.2 and sy < 2.5:
            # (critic D r3 16: "a 4.1 drum under a 3.4 pot, as tall: a pot on a drum") the pot over it runs down to the
            # ground as ONE tall storage jar: fountains_and_pots()
            FEET.append(s6); continue
        if mat == 'camel': continue                         # (the camels: camel(), one piece each)
        if on_bed((x0, y0, z0, x1, y1, z1), mat): continue  # (a cart's load: carts())
        if mat in ('plywood', 'wood') and s6 in PALM_SEG:    # (critic D r2 11: a palm's trunk, square and round segments
            pc = PALM_C[PALM_SEG[s6]]                        # stepped sideways; r3: chained from its foot)
            TRUNKS.setdefault((pc[0], pc[1]), []).append(s6); continue
        if mat == 'wood' and abs(sy - 2.1) < 0.15 and sorted((round(sx, 1), round(sz, 1))) == [4.8, 7.2]:
            CARTS.append((x0, y0, z0, x1, y1, z1)); continue          # (critic D r2 14: the carts: carts())
        if abs(sx - 5.4) < 0.25 and abs(sz - 5.4) < 0.25 and sy < 3.0 and any(math.hypot((x0 + x1) / 2 - q[0], (z0 + z1) / 2 - q[1]) < 2.0 for q in PALM_FOOT):
            # (critic D r2 11: "palms on plain 5.4 square box plinths") a round turned planter
            fz('bz_stone', STONE, [flathe([(0.0, 0.0), (2.75, 0.0), (2.75, 0.3), (2.45, 0.55), (2.4, sy - 0.3), (2.7, sy - 0.15), (2.7, sy), (0.0, sy)], (x0 + x1) / 2, y0, (z0 + z1) / 2, segs=28)], bevel=0.04, segs=1)
            continue
        if mat == 'tire':                                   # (critic r1 2: a wheel, not a cube)
            r_ = max(sx, sy, sz) / 2
            if sx <= sz and sx <= sy: fz('bz_wood', '3b352f', [FK.cyl(r_, x0, x1, segs=20, axis='x', M=Tr(0, (y0 + y1) / 2, (z0 + z1) / 2))], bevel=0.05, segs=1)
            elif sz <= sx and sz <= sy: fz('bz_wood', '3b352f', [FK.cyl(r_, z0, z1, segs=20, M=Tr((x0 + x1) / 2, (y0 + y1) / 2, 0))], bevel=0.05, segs=1)
            else: fz('bz_wood', '3b352f', [fcyY((x0 + x1) / 2, y0, (z0 + z1) / 2, r_, sy, segs=20)], bevel=0.05, segs=1)
            continue
        if mat == 'cloth' and max(sx, sy, sz) < 5.0 and y1 < 10:      # (critic r1 2/8: a loose bolster and roll) a soft tied bundle
            fz('bz_goods', GOODS['cloth'], [fb(x0, y0, z0, x1, y1, z1)], bevel=min(0.6, min(sx, sy, sz) * 0.45), segs=3); continue
        if mat == 'wood' and sy > 4.0 and max(sx, sz) <= 2.0:        # (critic r1 3: "twig-thin posts", "a stick trunk") round, banded
            rp = max(0.35, max(sx, sz) / 2)
            cx_, cz_ = (x0 + x1) / 2, (z0 + z1) / 2
            # (critic D r2 15: "bare dowels with flat tops") a turned cap on every post; bare pairs get a rope between them
            fz('bz_columns', WOOD, [fcyY(cx_, y0, cz_, rp, sy - 0.02, segs=10), flathe([(0.0, 0.0), (rp + 0.12, 0.0), (rp + 0.12, 0.18), (rp * 0.6, 0.42), (rp * 0.45, 0.6), (0.0, 0.66)], cx_, y1 - 0.05, cz_, segs=10)], bevel=0.04, segs=1)
            POSTS.append((cx_, y1, cz_, rp))
            continue
        if mat == 'sand':                                   # the desert outside the walls (desert(): one piece)
            DESERT.append(s6); continue
        if b.get('rug'):
            B('bz_goods', RUG, x0, y0, z0, x1, y1, z1, bev=0.05, segs=1); continue
        # the walls of houses, the hall, the caravanserai, the city wall
        if mat in PAINT and min(sx, sz) <= 4.0 and sy > 2.0 and max(sx, sz) > 1.2:
            wall_piece('bz_adobe' if mat == 'adobe' else 'bz_walls', x0, y0, z0, x1, y1, z1, col); continue
        # floors and roofs
        if mat in ('tile', 'pottery') and sy <= 0.8 and sx * sz >= 20:
            floor_plate('bz_floors', x0, y1, z0, x1, z1, TILE, TILE2, TJOINT, 6.0)
            if sy > 0.45: B('bz_floors', PLASTER2, x0, y0, z0, x1, y1 - 0.4, z1, bev=0.0)
            continue
        if mat in ('roof', 'wood') and sy <= 1.0 and sx * sz >= 30:
            top = ROOF if mat == 'roof' else WOOD
            B('bz_roofs', ROOF2 if mat == 'roof' else WOOD2, x0, y0, z0, x1, y1 - 0.3, z1, bev=0.1, segs=1)
            B('bz_roofs', top, x0 + 0.05, y1 - 0.32, z0 + 0.05, x1 - 0.05, y1, z1 - 0.05, bev=0.0, flat=True)
            continue
        # posts and pillars: chunky, round where they're plaster or marble
        if max(sx, sz) <= 2.4 and sy > 4.0 and abs(sx - sz) < 0.3:
            if mat in ('plaster', 'marble', 'tile'):
                cyl('bz_columns', MARBLE if mat == 'marble' else PLASTER, (x0 + x1) / 2, y0, (z0 + z1) / 2, sx / 2, sy, segs=16, bev=0.15)
            else:
                B('bz_columns', col, x0, y0, z0, x1, y1, z1, bev=0.12, segs=1)
            continue
        if mat == 'tile' and sy > 30:                           # the lamp tower's shaft (critic D r3 12: round, not square)
            cyl('bz_tower', TILE2, (x0 + x1) / 2, y0, (z0 + z1) / 2, min(sx, sz) / 2, sy, segs=32, bev=0.3); continue
        # awnings and canopies: thin cloth overhead, a soft scalloped edge
        if mat in AWN and sy <= 1.0 and y0 > 5:
            awning('bz_awnings', x0, y0, z0, x1, y1, z1, AWN[mat])
            continue
        if mat == 'carpet' and max(sx, sz) > 3.5 * max(min(sx, sz), sy) and sy < 1.5:
            # (critic D r2 13: "rugs stacked like sausages") a rolled rug: round along its length, its end showing the roll
            r_ = min(min(sx, sz), sy) / 2 + 0.15
            yc_ = y0 + r_
            if sx > sz:
                cylx('bz_goods', GOODS['carpet'], x0, x1, yc_, (z0 + z1) / 2, r_, segs=14, bev=0.05)
                for e_ in (x0 - 0.02, x1 - 0.04): cylx('bz_goods', '5e423e', e_, e_ + 0.06, yc_, (z0 + z1) / 2, r_ * 0.55, segs=12, bev=0.0)
            else:
                cylz('bz_goods', GOODS['carpet'], z0, z1, (x0 + x1) / 2, yc_, r_, segs=14, bev=0.05)
                for e_ in (z0 - 0.02, z1 - 0.04): cylz('bz_goods', '5e423e', e_, e_ + 0.06, (x0 + x1) / 2, yc_, r_ * 0.55, segs=12, bev=0.0)
            continue
        if mat in ('wood', 'plywood') and 1.8 <= sy <= 4.2 and max(sx, sz) >= 3.0 and min(sx, sz) >= 1.2 and y0 < 1.0:
            # (critic D r2 7/13: "box counters") a market counter in one piece: a top overhanging a little, a plinth, its
            # long faces with sunk panels
            along_x = sx >= sz
            parts = [fb(x0 + 0.12, y0, z0 + 0.12, x1 - 0.12, y1 - 0.25, z1 - 0.12), fb(x0, y1 - 0.25, z0, x1, y1, z1), fb(x0 + 0.05, y0, z0 + 0.05, x1 - 0.05, y0 + 0.3, z1 - 0.05)]
            cuts = []
            np_ = max(1, int((sx if along_x else sz) / 2.6))
            for k in range(np_):
                a_ = (x0 if along_x else z0) + 0.35 + ((sx if along_x else sz) - 0.7) * k / np_
                b_ = (x0 if along_x else z0) + 0.35 + ((sx if along_x else sz) - 0.7) * (k + 1) / np_ - 0.3
                for (c_a, c_b) in (((z0 - 1.0, z0 + 0.2), (z1 - 0.2, z1 + 1.0)) if along_x else ((x0 - 1.0, x0 + 0.2), (x1 - 0.2, x1 + 1.0))):
                    if along_x: cuts.append(fb(a_, y0 + 0.55, c_a[0] if False else c_a, b_, y1 - 0.6, c_b) if False else fb(a_, y0 + 0.55, c_a, b_, y1 - 0.6, c_b))
                    else: cuts.append(fb(c_a, y0 + 0.55, a_, c_b, y1 - 0.6, b_))
            fz('bz_wood', WOOD, parts, cuts=cuts, bevel=0.05, segs=1, mode='before')
            continue
        if mat in ('stone', 'marble'):
            B('bz_stone', col, x0, y0, z0, x1, y1, z1, bev=0.2, segs=1); continue
        if mat in ('wood', 'plywood', 'crate', 'barrel'):
            B('bz_wood', col, x0, y0, z0, x1, y1, z1, bev=0.15, segs=1); continue
        if mat == 'gold':
            B('bz_brass', BRASS, x0, y0, z0, x1, y1, z1, bev=0.15, segs=1); continue
        if mat in ('leaves', 'leaves2') and y1 > 8.0: continue       # (palm crowns: palm_crowns())
        if mat in ('leaves', 'leaves2', 'hedge'):
            bush_box(x0, y0, z0, x1, y1, z1, int(abs(x0) * 7 + abs(z0))); continue
        if mat in PAINT:
            B('bz_walls', col, x0, y0, z0, x1, y1, z1, bev=0.15, segs=1); continue
        B('bz_goods', col, x0, y0, z0, x1, y1, z1, bev=min(0.3, min(sx, sy, sz) * 0.3), segs=1)

def fountains_and_pots():
    for c in clusters(FOUNT, 3.0):
        # (critic r1 3: "a plus of white slabs at uneven heights with black gaps round a cylinder; no bowl, water or spout")
        # ONE turned basin over the rim's boxes, water in it, the column a pedestal with a bowl and a spout
        cols = [b for b in c if b[4] - b[1] > 6]
        if cols: cx, cz = (cols[0][0] + cols[0][3]) / 2, (cols[0][2] + cols[0][5]) / 2
        else: cx, cz = sum((b[0] + b[3]) / 2 for b in c) / len(c), sum((b[2] + b[5]) / 2 for b in c) / len(c)
        R = max(math.hypot(px - cx, pz - cz) for b in c for px in (b[0], b[3]) for pz in (b[2], b[5]))
        rim = [b for b in c if b not in cols]
        Ri = max(1.5, min(min(math.hypot(px - cx, pz - cz) for px in (b[0], b[3]) for pz in (b[2], b[5])) for b in rim) - 0.2) if rim else R * 0.6
        # (critic D r2 10: "a solid drum, flat at 2.5 out to r 12.4; only a thin well holds water") the whole bowl hollow:
        # a lip 1 thick, water across it 0.5 under the lip; one turned body, the lip's edges crisp
        FOUNT_C.append((cx, cz))
        fz('bz_stone', MARBLE, [flathe([(0.0, 0.0), (R + 0.2, 0.0), (R + 0.2, 1.9), (R - 0.1, 2.5), (R - 1.0, 2.5), (R - 1.15, 1.1), (R - 1.6, 0.9), (0.0, 0.9)], cx, 0.0, cz, segs=48)], bevel=0.0)
        K.lathe('bz_water', WATER, [(0, 1.85), (R - 1.08, 1.85), (R - 1.08, 2.0), (0, 2.0)], cx, 0, cz, segs=48)
        if cols:
            top = cols[0][4]
            fz('bz_stone', MARBLE, [flathe([(0.0, 0.0), (1.6, 0.0), (1.6, 0.8), (1.0, 1.4), (0.9, top - 2.0), (2.4, top - 1.0), (2.6, top - 0.6), (0.6, top - 0.4), (0.5, top + 0.6), (0.0, top + 0.9)], cx, 0.0, cz, segs=24)], bevel=0.0)
            K.lathe('bz_water', WATER, [(0, top - 0.7), (2.3, top - 0.7), (2.3, top - 0.5), (0, top - 0.5)], cx, 0, cz, segs=24)
    used = set()
    for c in clusters(POTS, 0.2):
        # (critic r1 4: "stacked discs, not a pot"; 3: "stepped stacks") each stack ONE turned pot over its boxes
        cx = sum((b[0] + b[3]) / 2 for b in c) / len(c); cz = sum((b[2] + b[5]) / 2 for b in c) / len(c)
        r_ = max(max(b[3] - b[0], b[5] - b[2]) for b in c) / 2 + 0.05
        y0_ = min(b[1] for b in c); y1_ = max(b[4] for b in c)
        ft = next((f for f in FEET if f[0] <= cx <= f[3] and f[2] <= cz <= f[5] and abs(f[4] - y0_) < 0.3), None)
        if ft is not None:
            # (critic D r3 16) a pot on its foot: ONE tall storage jar from the ground, its belly in the foot's width
            used.add(ft)
            R_ = min(2.0, (ft[3] - ft[0]) / 2 - 0.05); h = y1_ - ft[1]
            fz('bz_goods', GOODS['pottery'], [flathe([(0.0, 0.0), (R_ * 0.62, 0.0), (R_ * 0.8, h * 0.06), (R_ * 0.97, h * 0.24), (R_, h * 0.4), (R_ * 0.9, h * 0.62), (R_ * 0.7, h * 0.8),
                                                       (R_ * 0.58, h * 0.9), (R_ * 0.68, h * 0.96), (R_ * 0.68, h), (R_ * 0.5, h), (R_ * 0.47, h * 0.95), (0.0, h * 0.95)], cx, ft[1], cz, segs=28)], bevel=0.0)
            continue
        turned_pot('bz_goods', cx, cz, r_, y1_ - y0_, y0_, GOODS['pottery'])
    for f in FEET:
        if f in used: continue
        fz('bz_goods', '8d5f4c', [flathe([(0.0, 0.0), (2.05, 0.0), (2.05, 0.25), (1.75, 0.45), (1.6, f[4] - f[1] - 0.3), (1.85, f[4] - f[1] - 0.12), (1.85, f[4] - f[1]), (0.0, f[4] - f[1])], (f[0] + f[3]) / 2, f[1], (f[2] + f[5]) / 2, segs=24)], bevel=0.03, segs=1)

PLACED_DUNES = []
def dunes():
    """the web's dunes, each four flat layers of sand smaller as they go up (they read as stepped pyramids from the
    walls): one smooth squashed dome each instead. returns the dunes' footprints so deco() skips their layers"""
    feet = []
    for b in D['deco']:
        if b['mat'] != 'sand' or abs(b['min'][1] + 0.05) > 0.02: continue
        x0, y0, z0, x1, y1, z1 = sb(b)
        w, h, d = x1 - x0, (y1 - y0) * 4, z1 - z0
        if h < 1.0: continue
        if max(abs(x0), abs(x1), abs(z0), abs(z1)) * 1.12 > 980: continue    # (near the kit's edge: stays layered, in the backdrop)
        rr_ = random.Random(int(abs(x0) * 3 + abs(z0) * 7))
        # (critic D r4: "black creases where crescent dunes cut into each other") a dune that would sink into one already
        # laid is left out (its layers stay undrawn: flat sand there)
        R_ = max(w, d) * 0.6
        feet.append((x0, z0, x1, z1))
        if any(math.hypot((x0 + x1) / 2 - px, (z0 + z1) / 2 - pz) < 0.85 * (R_ + pr) for (px, pz, pr) in PLACED_DUNES): continue
        PLACED_DUNES.append(((x0 + x1) / 2, (z0 + z1) / 2, R_))
        dune2((x0 + x1) / 2, (z0 + z1) / 2, max(w, d) * 1.15, min(w, d) * 1.25, h * 1.15, 0.35 + rr_.uniform(-0.35, 0.35), SAND2 if rr_.random() < 0.5 else SAND)
    return feet

def deco(feet=()):
    """the web's render-only boxes that matter: the canal's water, the dye in the vats, awnings, lamps, hanging goods"""
    for b in D['deco']:
        if b['mat'] == 'sand' and b['min'][1] > -0.1 and any(f[0] - 1 <= (b['min'][0] + b['max'][0]) * 1.5 <= f[2] + 1 and f[1] - 1 <= (b['min'][2] + b['max'][2]) * 1.5 <= f[3] + 1 for f in feet):
            continue                                            # (a dune's layer: drawn by dunes())
        if b.get('fit') or is_dome(b) or b['mat'].startswith('ad') or b['mat'].startswith('neon') or b['mat'] == 'camel': continue
        if b.get('pv') in ('palm', 'camel'): continue                # (drawn by palm_trunks()/palm_crowns() and camel())
        x0, y0, z0, x1, y1, z1 = sb(b)
        s6 = (x0, y0, z0, x1, y1, z1)
        if on_bed(s6, b['mat']): continue
        if s6 in HEAP_TOP or s6 in WELL_BOXES or (b['mat'] in ('wood', 'plywood') and is_shaft(s6)): continue
        sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
        mat = b['mat']
        if s6 in HEAP_BASE:
            spice_heap(s6, *HEAP_BASE[s6]); continue
        if mat == 'barrel':
            barrel(s6); continue
        if mat in GOODS_MATS and y1 < 12.0 and goods_box(s6, mat): continue
        if mat == 'water' and any(math.hypot((x0 + x1) / 2 - fx_, (z0 + z1) / 2 - fz_) < 14 for (fx_, fz_) in FOUNT_C):
            continue                                         # (critic D r2 10/r3: the fountain's buried water box; its water is drawn)
        if mat == 'water' and any(w[0] - 0.5 <= x0 and x1 <= w[3] + 0.5 and w[2] - 0.5 <= z0 and z1 <= w[5] + 0.5 and abs(y0 - w[4]) < 0.2 for (r_, p_, w) in WELLS):
            continue                                         # (the well's water: wells())
        if mat == 'water':
            B('bz_water', WATER, x0, y0, z0, x1, y1, z1, bev=0.0, flat=True); continue
        if mat.startswith('dye'):
            # (critic r1 5: "saturated squares flush in the street read as floor marks") a darker dye, sunk a little, in a
            # raised stone rim
            dc = DYE.get(mat, WATER)
            dk = '%02x%02x%02x' % tuple(int(int(dc[i:i + 2], 16) * 0.7) for i in (0, 2, 4))
            # (critic D r2 9: "the inner stone top sits over the dye") the vat's floor 0.6 under the dye's surface
            # (critic D r3 9: "four separate bars butted at the corners, a second inner ledge") ONE closed frame: the rim
            # bars' outline carved round the dye, no ledge inside
            rims = _rims(s6)
            ox0, oz0 = min([x0] + [r[0] for r in rims]), min([z0] + [r[2] for r in rims])
            ox1, oz1 = max([x1] + [r[3] for r in rims]), max([z1] + [r[5] for r in rims])
            rt = max([y1 + 0.6] + [r[4] for r in rims])
            ix0, iz0, ix1, iz1 = (x0, z0, x1, z1) if rims else (x0 + 0.3, z0 + 0.3, x1 - 0.3, z1 - 0.3)
            B('bz_water', dk, ix0 + 0.02, y1 - 0.75, iz0 + 0.02, ix1 - 0.02, y1 - 0.12, iz1 - 0.02, bev=0.0, flat=True)
            fcarve('bz_stone', STONE, [fb(ox0, min([0.0] + [r[1] for r in rims]), oz0, ox1, rt, oz1)], [], bevel=0.14, segs=2, cuts1=[fb(ix0, y1 - 0.72, iz0, ix1, rt + 2.0, iz1)])
            continue
        if mat in ('hedge', 'leaves', 'leaves2') and y1 < 8.0:
            # (critic r1 3: "a green rounded brick"; critic D r2 1: "19 solid dark-olive blobs") every small planting a leaf-card
            # bush, a rounder upright crown (r2 21: "a low flat pile like dropped cuttings")
            bush_box(x0, y0, z0, x1, y1, z1, int(abs(x0) * 7 + abs(z0)))
            continue
        if mat == 'water' and any(math.hypot((x0 + x1) / 2 - fx_, (z0 + z1) / 2 - fz_) < 14 for (fx_, fz_) in FOUNT_C):
            continue                                         # (critic D r2 10: the fountain's buried water box; its water is drawn)
        if (abs((x0 + x1) / 2) < 12 and abs((z0 + z1) / 2) < 12 and 44 < y0 < 52):
            continue                                         # (critic D r2 12: the old gallery, drawn by lamp_tower now)
        if mat == 'wood' and sy < 0.2 and max(sx, sz) > 25 and 9 < y0 < 11:
            # (critic D r2 3: lamps with nothing above them) the square's cords, strung post top to post top (r3: "37 long
            # where the posts stand 32.1 apart: each cord ends in mid-air, 0.6 beside the posts"): cords()
            continue
        if mat == 'gold' and abs((x0 + x1) / 2) < 14 and abs((z0 + z1) / 2) < 14 and y0 > 45:
            continue                                         # (the old lamp's handle: the turned lantern replaces it)
        if mat == 'lamp':
            cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
            ceil_ = ceiling_over(cx, y1, cz)
            if ceil_ is not None: lantern('bz_lamps', cx, cy, cz, hang_to=ceil_, s=1.1)       # (a rod up to the roof)
            else:
                cd = next((c for c in CORDS if c[3](cx, cz) is not None), None)          # (hung from its cord, on the cord's line)
                if cd is not None:
                    cx, cz, cyy = cd[3](cx, cz)
                    lantern('bz_lamps', cx, min(6.4, cyy - 1.6), cz, hang_to=cyy, s=0.85)
                else: lantern('bz_lamps', cx, 6.4, cz, hang_to=7.5, s=0.85)
            continue
        if min(sx, sy, sz) < 0.45: continue                       # strings, flags, trims, eyes
        if abs((x0 + x1) / 2) > 400 or abs((z0 + z1) / 2) > 400:
            FAR.append((x0, y0, z0, x1, y1, z1, colour(mat))); continue      # (fused per cluster below: critic D r2 12)
        if mat in AWN:
            B('bz_awnings', AWN[mat], x0, y0, z0, x1, y1, z1, bev=min(0.3, sy * 0.4), segs=1); continue
        if mat in ('wood', 'plywood'):
            B('bz_wood', WOOD, x0, y0, z0, x1, y1, z1, bev=0.12, segs=1); continue
        if mat == 'gold':
            B('bz_brass', BRASS, x0, y0, z0, x1, y1, z1, bev=0.12, segs=1); continue
        if mat in ('carpet',):
            B('bz_goods', GOODS['carpet'], x0, y0, z0, x1, y1, z1, bev=0.05, segs=1); continue
        B('bz_deco', colour(mat), x0, y0, z0, x1, y1, z1, bev=min(0.25, min(sx, sy, sz) * 0.3), segs=1)

def bush_box(x0, y0, z0, x1, y1, z1, seed, core='5e6e4a'):
    """(critic D r3 1/21 and view 3: "the dark core shows as a smooth black ball", "the cards a hoop to one side", a long
    hedge drawn as ONE ball 24 across that ran into a wall) leaf-card shrubs that keep to their hit box: a long box a row of
    them; each core small and near the leaves' colour, cards all round, none lying on the ground"""
    sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
    W, L_ = min(sx, sz), max(sx, sz)
    r = max(1.0, min(W * 0.6, 3.0, max(sy, 1.2) * 0.9 + 0.6))
    n = max(1, int(round(L_ / (r * 1.75))))
    ry = max(0.6, min(0.9, (sy + 0.7) / (2 * r)))
    for k in range(n):
        t = 0.5 if n == 1 else k / (n - 1)
        a_ = (x0 if sx >= sz else z0) + min(r * 0.85, L_ / 2); b_ = (x1 if sx >= sz else z1) - min(r * 0.85, L_ / 2)
        u = a_ + (b_ - a_) * t
        cx, cz = (u, (z0 + z1) / 2) if sx >= sz else ((x0 + x1) / 2, u)
        OP.leaf_bush_light('bz_plants', cx, y0 + r * ry * 0.8, cz, r, seed=seed + 13 * k, n=int(18 + 5 * r), ry=ry, core=core, core_r=0.5, core_k=0.8, fringe=False, floor=-0.6)
        # (critic D r4: "hollow arches, sand visible through the middle") an inner layer of cards round the core, low down
        OP.leaf_bush_light('bz_plants', cx, y0 + r * ry * 0.55, cz, r * 0.6, seed=seed + 13 * k + 7, n=int(8 + 3 * r), ry=ry, core=core, core_r=0.3, core_k=0.8, fringe=False, floor=-0.7)

def rug_pile(c):
    """(critic D r3: "three mauve slabs stacked and stepped: the 3-pieces-not-aligned look") rugs folded on a pile: ONE soft
    stack the bottom rug's size, its folds shallow grooves along the long sides"""
    c = sorted(c, key=lambda q: q[1])
    x0, y0, z0, x1, y1, z1 = c[0][0], c[0][1], c[0][2], c[0][3], max(q[4] for q in c), c[0][5]
    along_x = (x1 - x0) >= (z1 - z0)
    cuts = []
    for q in c[:-1]:          # (critic D r4: "the folds show only on the end face") a fold line all the way round
        yb = q[4]
        cuts += [fb(x0 - 1.0, yb - 0.07, z0 - 1.0, x1 + 1.0, yb + 0.07, z0 + 0.14), fb(x0 - 1.0, yb - 0.07, z1 - 0.14, x1 + 1.0, yb + 0.07, z1 + 1.0),
                 fb(x0 - 1.0, yb - 0.07, z0 - 1.0, x0 + 0.14, yb + 0.07, z1 + 1.0), fb(x1 - 0.14, yb - 0.07, z0 - 1.0, x1 + 1.0, yb + 0.07, z1 + 1.0)]
    # and the top rug's end turned back on itself, a little lifted
    if along_x: flap = fb(x1 - (x1 - x0) * 0.34, y1 - 0.2, z0 + 0.25, x1 - 0.2, y1 + 0.28, z1 - 0.25)
    else: flap = fb(x0 + 0.25, y1 - 0.2, z1 - (z1 - z0) * 0.34, x1 - 0.25, y1 + 0.28, z1 - 0.2)
    fz('bz_goods', GOODS['carpet'], [fb(x0 + 0.05, max(y0, 0.0), z0 + 0.05, x1 - 0.05, y1 - 0.1, z1 - 0.05), flap], cuts=cuts, bevel=0.4, segs=3, mode='before')

def spice_heap(s_, top, mat):
    """(critic D r3 NE goods: "a cushion on a bigger cushion, set back") a woven basket with its spice heaped in it"""
    x0, y0, z0, x1, y1, z1 = s_
    cx, cz, r = (x0 + x1) / 2, (z0 + z1) / 2, min(x1 - x0, z1 - z0) / 2
    fz('bz_goods', WOOD2, [flathe([(0.0, 0.0), (r * 0.92, 0.0), (r, 0.42), (r * 0.9, 0.42), (r * 0.86, 0.14), (0.0, 0.14)], cx, y0, cz, segs=16)], bevel=0.0)
    h = top - y0
    fz('bz_goods', GOODS.get(mat, colour(mat)), [flathe([(0.0, 0.1), (r * 0.88, 0.1), (r * 0.82, 0.38), (r * 0.55, h * 0.72), (r * 0.25, h * 0.96), (0.0, h)], cx, y0, cz, segs=16)], bevel=0.0)

def counter(x0, y0, z0, x1, y1, z1):
    """(critic D r2 7/13: "box counters") a market counter in one piece: a top overhanging a little, a plinth, its long
    faces with sunk panels"""
    sx, sz = x1 - x0, z1 - z0
    along_x = sx >= sz
    parts = [fb(x0 + 0.12, y0, z0 + 0.12, x1 - 0.12, y1 - 0.25, z1 - 0.12), fb(x0, y1 - 0.25, z0, x1, y1, z1), fb(x0 + 0.05, y0, z0 + 0.05, x1 - 0.05, y0 + 0.3, z1 - 0.05)]
    cuts = []
    L_ = sx if along_x else sz
    np_ = max(1, int(L_ / 2.6))
    for k in range(np_):
        a_ = (x0 if along_x else z0) + 0.35 + (L_ - 0.7) * k / np_
        b_ = (x0 if along_x else z0) + 0.35 + (L_ - 0.7) * (k + 1) / np_ - 0.3
        for (c_a, c_b) in (((z0 - 1.0), (z0 + 0.2)), ((z1 - 0.2), (z1 + 1.0))) if along_x else (((x0 - 1.0), (x0 + 0.2)), ((x1 - 0.2), (x1 + 1.0))):
            cuts.append(fb(a_, y0 + 0.55, c_a, b_, y1 - 0.6, c_b) if along_x else fb(c_a, y0 + 0.55, a_, c_b, y1 - 0.6, b_))
    fz('bz_wood', WOOD, parts, cuts=cuts, bevel=0.05, segs=1, mode='before')

def stall_goods(s_, mat, ytop):
    """a stall's goods standing on its counter: a pot, a tied sack, or a basket heaped"""
    x0, y0, z0, x1, y1, z1 = s_
    cx, cz, r, h = (x0 + x1) / 2, (z0 + z1) / 2, min(x1 - x0, z1 - z0) / 2, y1 - y0
    col = GOODS.get(mat, colour(mat))
    if mat == 'pottery': turned_pot('bz_goods', cx, cz, r, h, ytop, col); return
    if h >= 0.9:
        fz('bz_goods', col, [flathe([(0.0, 0.0), (r * 0.78, 0.0), (r, h * 0.22), (r * 0.97, h * 0.6), (r * 0.66, h * 0.82), (r * 0.42, h * 0.88), (r * 0.5, h), (0.0, h)], cx, ytop, cz, segs=14)], bevel=0.0)
    else:
        spice_heap((x0, ytop, z0, x1, ytop + h, z1), ytop + h + 0.25, mat)

def stalls():
    """(critic D r3 7/17: "a 0.45 slab roof on posts, a box counter, a bolster and rug laid on top") each stall whole: a
    gabled cloth canopy with its valance, carried on a wooden frame (four turned posts and the eave rails, one piece), a
    carved counter standing on the ground, its goods on the counter's top"""
    for c in STALLS:
        posts = [s for s in c if s[6] == 'wood' and s[4] - s[1] > 4.0 and max(s[3] - s[0], s[5] - s[2]) <= 1.0]
        roof = next((s for s in c if s[4] - s[1] <= 0.6 and s[1] > 5.0), None)
        cnt = next((s for s in c if s[6] in ('wood', 'plywood') and 1.8 <= s[4] - s[1] <= 4.2 and max(s[3] - s[0], s[5] - s[2]) >= 3.0), None)
        if not posts or roof is None: continue
        g = min(p[1] for p in posts)
        along_x = (roof[3] - roof[0]) >= (roof[5] - roof[2])
        RIDGE = 1.3
        awning('bz_awnings', roof[0], roof[1], roof[2], roof[3], roof[4], roof[5], AWN.get(roof[6], AWN['cloth']), ridge=RIDGE)
        def under(px, pz):          # (the cloth's underside over a point: each post runs up into it)
            v_ = (pz - roof[2]) / (roof[5] - roof[2]) if along_x else (px - roof[0]) / (roof[3] - roof[0])
            return roof[4] + RIDGE * (1 - abs(2 * v_ - 1)) - 0.14
        pc = [((p[0] + p[3]) / 2, (p[2] + p[5]) / 2) for p in posts]
        parts = []
        for (px, pz) in pc:
            parts.append(fcyY(px, g + 0.04, pz, 0.3, under(px, pz) + 0.02 - g, segs=10))      # (its foot off the base's floor plane: no tear)
            parts.append(flathe([(0.0, 0.0), (0.46, 0.0), (0.46, 0.2), (0.32, 0.42), (0.0, 0.42)], px, g, pz, segs=10))
        # the eave rails along the long sides, just under the cloth
        for i, (ax, az) in enumerate(pc):
            for (bx, bz) in pc[i + 1:]:
                if (abs(az - bz) < 0.2 and along_x) or (abs(ax - bx) < 0.2 and not along_x):
                    parts.append(frod((ax, under(ax, az) - 0.14, az), (bx, under(bx, bz) - 0.14, bz), 0.16, segs=8))
        fz('bz_columns', WOOD, parts, bevel=0.0)
        if cnt is not None:
            counter(cnt[0], g, cnt[2], cnt[3], cnt[4], cnt[5])
            for s in c:
                if s is cnt or s in posts or s is roof: continue
                if s[1] >= cnt[4] - 0.05 and cnt[0] - 0.5 <= (s[0] + s[3]) / 2 <= cnt[3] + 0.5 and cnt[2] - 0.5 <= (s[2] + s[5]) / 2 <= cnt[5] + 0.5:
                    stall_goods(s[:6], s[6], cnt[4])
                else:
                    B('bz_goods', colour(s[6]), *s[:6], bev=min(0.3, min(s[3] - s[0], s[4] - s[1], s[5] - s[2]) * 0.3), segs=1)

def bridges():
    """(critic D r3 22) each canal bridge ONE stone piece: the deck, its two parapets with a moulded coping, turned newels
    at the parapets' ends"""
    for (d, cb) in BRIDGES:
        parts = [fb(*d)]
        for c in cb:
            along_z = (c[5] - c[2]) >= (c[3] - c[0])
            if along_z:
                parts += [fb(c[0] - 0.03, c[1] - 0.05, c[2] + 0.4, c[3] + 0.03, c[4] - 0.3, c[5] - 0.4), fb(c[0] - 0.1, c[4] - 0.32, c[2] + 0.4, c[3] + 0.1, c[4], c[5] - 0.4)]
                ends = [((c[0] + c[3]) / 2, c[2] + 0.6), ((c[0] + c[3]) / 2, c[5] - 0.6)]
            else:
                parts += [fb(c[0] + 0.4, c[1] - 0.05, c[2] - 0.03, c[3] - 0.4, c[4] - 0.3, c[5] + 0.03), fb(c[0] + 0.4, c[4] - 0.32, c[2] - 0.1, c[3] - 0.4, c[4], c[5] + 0.1)]
                ends = [(c[0] + 0.6, (c[2] + c[5]) / 2), (c[3] - 0.6, (c[2] + c[5]) / 2)]
            for (ex, ez) in ends:
                parts.append(flathe([(0.0, 0.0), (0.66, 0.0), (0.66, c[4] - d[1] + 0.1), (0.78, c[4] - d[1] + 0.22), (0.78, c[4] - d[1] + 0.38), (0.42, c[4] - d[1] + 0.62), (0.0, c[4] - d[1] + 0.72)], ex, d[1] + 0.06, ez, segs=14))
        fz('bz_stone', STONE, parts, bevel=0.08, segs=2)

def wells():
    """(critic D r3 view 1: "a plain box with a water sheet 0.02 over its top and four posts standing on it") the court's
    well whole: a carved basin with its water sunk inside the rim, four turned posts, a hipped tiled roof"""
    for (r, p, b) in WELLS:
        x0, y0, z0, x1, y1, z1 = b
        # (critic D r4: "a plain cool-grey box: no lip or moulding") a carved basin: a moulded rim over a sunk band, a plinth
        WST = 'a99880'
        fcarve('bz_stone', WST, [fb(x0 + 0.18, y0, z0 + 0.18, x1 - 0.18, y1 - 0.4, z1 - 0.18), fb(x0, y0, z0, x1, y0 + 0.45, z1), fb(x0 - 0.02, y1 - 0.42, z0 - 0.02, x1 + 0.02, y1, z1 + 0.02),
                                 fb(x0 + 0.1, y0 + 0.45, z0 + 0.1, x1 - 0.1, y0 + 0.62, z1 - 0.1)], [], bevel=0.12, segs=2, cuts1=[fb(x0 + 0.95, y1 - 0.75, z0 + 0.95, x1 - 0.95, y1 + 2.0, z1 - 0.95)])
        B('bz_water', WATER, x0 + 0.97, y1 - 0.5, z0 + 0.97, x1 - 0.97, y1 - 0.38, z1 - 0.97, bev=0.0, flat=True)
        parts = []
        for q in p:
            px, pz = (q[0] + q[3]) / 2, (q[2] + q[5]) / 2
            parts += [fcyY(px, q[1], pz, 0.27, q[4] - q[1] + 0.1, segs=10), flathe([(0.0, 0.0), (0.4, 0.0), (0.4, 0.22), (0.27, 0.4), (0.0, 0.4)], px, q[1], pz, segs=10)]
        fz('bz_columns', WOOD, parts, bevel=0.0)
        cx, cz = (r[0] + r[3]) / 2, (r[2] + r[5]) / 2
        R_ = max(r[3] - r[0], r[5] - r[2]) / 2 * math.sqrt(2)
        Mr = Tr(cx, r[1], cz) @ Matrix.Rotation(math.pi / 4, 4, 'Y') @ OP.UP
        fz('bz_roofs', ROOF2, [FK.lathe_solid([(0.0, 0.0), (R_, 0.0), (R_, 0.32), (R_ * 0.12, 2.9), (0.0, 3.0)], segs=4, M=Mr)], bevel=0.06, segs=1)
        fz('bz_brass', BRASS, [flathe([(0.0, 0.0), (0.32, 0.0), (0.38, 0.4), (0.12, 1.1), (0.0, 1.25)], cx, r[1] + 2.85, cz, segs=10)], bevel=0.0)

def crate_shelves():
    """(critic D r3 view 2: "a crate floats at 3.8 to 7.2 over the ground") a crate with nothing under it stands on a
    bracket shelf fixed to the pillar beside it"""
    allb = [sb(b) for b in D['boxes']]
    for c in (sb(b) for b in D['boxes'] if b.get('pv') == 'crate'):
        if c[1] < 0.6: continue
        if any(abs(o[4] - c[1]) < 0.2 and o[0] < c[3] and o[3] > c[0] and o[2] < c[5] and o[5] > c[2] for o in allb if o != c): continue
        wall = next((o for o in allb if o != c and o[1] <= c[1] and o[4] >= c[1] + 0.5 and o[0] < c[3] and o[3] > c[0] and (abs(o[5] - c[2]) < 0.5 or abs(o[2] - c[5]) < 0.5)), None)
        if wall is None: continue
        fz_ = wall[5] if abs(wall[5] - c[2]) < 0.5 else wall[2]
        sgn = 1.0 if fz_ == wall[5] else -1.0
        z_out = c[5] + 0.1 if sgn > 0 else c[2] - 0.1
        xa, xb = max(wall[0] + 0.25, c[0]), min(wall[3] - 0.25, c[3])
        parts = [fb(c[0] - 0.1, c[1] - 0.3, min(fz_, z_out), c[3] + 0.1, c[1], max(fz_, z_out))]
        for xx in (xa, xb):
            parts.append(frod((xx, c[1] - 0.25, z_out - sgn * 0.4), (xx, c[1] - 2.2, fz_ - sgn * 0.05), 0.14, segs=8))
        fz('bz_wood', WOOD, parts, bevel=0.05, segs=1)

def barrel(s_):
    """(critic D r4: "plain 2.25 x 3.6 crate boxes in front of the stalls": the web's barrels) a turned barrel: bulging
    staves, raised hoops, a sunk head"""
    x0, y0, z0, x1, y1, z1 = s_
    r, h = min(x1 - x0, z1 - z0) / 2, y1 - y0
    prof = [(0.0, 0.0), (r * 0.84, 0.0), (r * 0.86, h * 0.06), (r * 0.9, h * 0.06), (r * 0.9, h * 0.12), (r * 0.94, h * 0.2), (r * 0.99, h * 0.38), (r, h * 0.5),
            (r * 0.99, h * 0.62), (r * 0.94, h * 0.8), (r * 0.9, h * 0.88), (r * 0.9, h * 0.94), (r * 0.86, h * 0.94), (r * 0.84, h), (r * 0.78, h), (r * 0.78, h - 0.12), (0.0, h - 0.12)]
    fz('bz_wood', GOODS['barrel'], [flathe(prof, (x0 + x1) / 2, y0, (z0 + z1) / 2, segs=20)], bevel=0.0)
    for t in (0.2, 0.8):
        rr_ = r * (0.94 if t != 0.5 else 1.0) + 0.04
        K.lathe('bz_wood', '4a3d31', [(rr_ - 0.06, y0 + h * t - 0.09), (rr_, y0 + h * t - 0.09), (rr_, y0 + h * t + 0.09), (rr_ - 0.06, y0 + h * t + 0.09)], (x0 + x1) / 2, 0, (z0 + z1) / 2, segs=20)

def goods_box(s_, mat):
    """(critic D r4: "long rug bolsters still plain boxes on the counters", "two 17.4 rug bars per counter and a plain
    13.2 x 6.45 block between them") goods drawn as what they are: a long low box on a counter a row of pots, sacks,
    baskets or rolled rugs; a tall box standing on the floor a shelf rack of them. False: not a goods box"""
    x0, y0, z0, x1, y1, z1 = s_
    sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
    L_, W_ = max(sx, sz), min(sx, sz)
    along_x = sx >= sz
    col = GOODS.get(mat, colour(mat))
    def at(u, w=0.5):        # a point u along the long axis, w across
        return (x0 + sx * u, z0 + sz * w) if along_x else (x0 + sx * w, z0 + sz * u)
    if y0 > 0.5 and y1 < 6.5 and L_ >= 2.5 * W_ and sy <= 1.6:        # (under the awnings: an awning is never goods)
        if mat == 'carpet':
            k = max(1, int(math.ceil(L_ / 4.4))); seg = L_ / k
            r = min(sy, W_) / 2 + 0.06
            for i in range(k):
                a_, b_ = i * seg + 0.12, (i + 1) * seg - 0.12
                cx_, cz_ = at(0.5)
                if along_x:
                    cylx('bz_goods', col, x0 + a_, x0 + b_, y0 + r, cz_, r, segs=14, bev=0.05)
                    for e_ in (x0 + a_ - 0.02, x0 + b_ - 0.04): cylx('bz_goods', '5e423e', e_, e_ + 0.06, y0 + r, cz_, r * 0.55, segs=12, bev=0.0)
                else:
                    cylz('bz_goods', col, z0 + a_, z0 + b_, cx_, y0 + r, r, segs=14, bev=0.05)
                    for e_ in (z0 + a_ - 0.02, z0 + b_ - 0.04): cylz('bz_goods', '5e423e', e_, e_ + 0.06, cx_, y0 + r, r * 0.55, segs=12, bev=0.0)
            return True
        n = max(1, int(L_ / 2.2))
        for i in range(n):
            cx_, cz_ = at((i + 0.5) / n)
            r = min(W_ / 2, L_ / n / 2) - 0.08
            q = (cx_ - r, y0, cz_ - r, cx_ + r, y1, cz_ + r)
            if mat == 'pottery': turned_pot('bz_goods', cx_, cz_, r, max(sy, 1.3), y0, col)
            elif mat in ('cloth', 'toyred', 'toyorange', 'toygreen', 'camo', 'magenta'):
                h = max(sy, 1.2) + 0.2
                fz('bz_goods', col, [flathe([(0.0, 0.0), (r * 0.78, 0.0), (r, h * 0.22), (r * 0.97, h * 0.6), (r * 0.66, h * 0.82), (r * 0.42, h * 0.88), (r * 0.5, h), (0.0, h)], cx_, y0, cz_, segs=14)], bevel=0.0)
            else: spice_heap(q, y0 + max(sy, 0.9), mat)
        return True
    if y0 < 0.5 and sy > 4.0 and L_ >= 3.0 * W_ and W_ <= 3.0:
        # a shelf rack: two end uprights, four boards, a back; its goods on the three lower boards
        boards = [y0 + 0.35, y0 + sy * 0.34, y0 + sy * 0.64, y1 - 0.12]
        e0, e1 = (x0, x1) if along_x else (z0, z1)
        parts = []
        for e_ in (e0 + 0.15, e1 - 0.15):
            if along_x: parts.append(fb(e_ - 0.15, y0, z0, e_ + 0.15, y1, z1))
            else: parts.append(fb(x0, y0, e_ - 0.15, x1, y1, e_ + 0.15))
        for yb in boards:
            parts.append(fb(x0 + 0.05, yb - 0.12, z0, x1 - 0.05, yb + 0.02, z1) if along_x else fb(x0, yb - 0.12, z0 + 0.05, x1, yb + 0.02, z1 - 0.05))
        parts.append(fb(x0 + 0.1, y0 + 0.2, (z0 + z1) / 2 - 0.06, x1 - 0.1, y1 - 0.1, (z0 + z1) / 2 + 0.06) if along_x else fb((x0 + x1) / 2 - 0.06, y0 + 0.2, z0 + 0.1, (x0 + x1) / 2 + 0.06, y1 - 0.1, z1 - 0.1))
        fz('bz_wood', WOOD2, parts, bevel=0.04, segs=1)
        n = max(2, int((L_ - 0.6) / 1.9))
        for yb in boards[:3]:
            gap = (boards[boards.index(yb) + 1] - yb) - 0.25
            for i in range(n):
                cx_, cz_ = at(0.08 + 0.84 * (i + 0.5) / n)
                for side in (0.27, 0.73):
                    px, pz = (cx_, z0 + sz * side) if along_x else (x0 + sx * side, cz_)
                    r = min(W_ * 0.23, 0.6)
                    if mat == 'pottery': turned_pot('bz_goods', px, pz, r, min(gap, r * 2.2), yb + 0.02, col)
                    elif mat == 'carpet':
                        if along_x: cylz('bz_goods', col, pz - W_ * 0.22, pz + W_ * 0.22, px, yb + 0.02 + r * 0.9, r * 0.9, segs=12, bev=0.04)
                        else: cylx('bz_goods', col, px - W_ * 0.22, px + W_ * 0.22, yb + 0.02 + r * 0.9, pz, r * 0.9, segs=12, bev=0.04)
                    elif mat in ('cloth',): fz('bz_goods', col, [fb(px - r, yb + 0.02, pz - r, px + r, yb + 0.02 + min(gap * 0.6, 0.9), pz + r)], bevel=0.22, segs=3)
                    else: spice_heap((px - r, yb + 0.02, pz - r, px + r, yb + 0.6, pz + r), yb + 0.02 + min(gap * 0.7, 1.0), mat)
        return True
    return False

def back_curtains():
    """the stalls' back walls as cloth curtains hung from the canopy, in folds, down to a hand above the ground"""
    for (x0, y0, z0, x1, y1, z1, mat) in BACKS:
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        st = next((c for c in STALLS if any(s[4] - s[1] <= 0.6 and s[1] > 5.0 and s[0] <= cx <= s[3] and s[2] <= cz <= s[5] for s in c)), None)
        roof = next((s for s in st if s[4] - s[1] <= 0.6 and s[1] > 5.0), None) if st else None
        top = roof[1] if roof is not None else y1 + 1.0
        g = min((s[1] for s in st if s[6] == 'wood' and s[4] - s[1] > 4.0), default=0.0) if st else 0.0
        bot = g + 0.45
        along_x = (x1 - x0) >= (z1 - z0)
        Lc = (x1 - x0) if along_x else (z1 - z0)
        bm = bmesh.new()
        n = 48
        fr, bk = [], []
        for i in range(n + 1):
            u = Lc * i / n
            w = 0.13 * math.sin(2 * math.pi * u / 1.15)
            row_f, row_b = [], []
            for yy in (bot, top):
                p = (x0 + u, yy, cz + w) if along_x else (cx + w, yy, z0 + u)
                q = (x0 + u, yy, cz + w - 0.07) if along_x else (cx + w - 0.07, yy, z0 + u)
                row_f.append(bm.verts.new(p)); row_b.append(bm.verts.new(q))
            fr.append(row_f); bk.append(row_b)
        for i in range(n):
            bm.faces.new((fr[i][0], fr[i + 1][0], fr[i + 1][1], fr[i][1])); bm.faces.new((bk[i][0], bk[i][1], bk[i + 1][1], bk[i + 1][0]))
            bm.faces.new((fr[i][1], fr[i + 1][1], bk[i + 1][1], bk[i][1])); bm.faces.new((fr[i][0], bk[i][0], bk[i + 1][0], fr[i + 1][0]))
        for i in (0, n):
            bm.faces.new((fr[i][0], fr[i][1], bk[i][1], bk[i][0]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        # (critic D r5: "most curtains do not match their canopy; the plum ones the loudest colour") the canopy's cloth, a shade deeper
        K.put('bz_awnings', 'plastic', OP._shade(AWN.get(roof[6], AWN['cloth']) if roof is not None else 'b09e7e', 0.9), bm)

def awning(m, x0, y0, z0, x1, y1, z1, col, nu=12, nv=8, ridge=0.0):
    """(critic D r2 7/13: "slab roofs on sticks") a cloth canopy: the sheet sagging a little between its edges, a scalloped
    valance hanging along both long sides; one closed sheet, its hit box the web's slab"""
    along_x = (x1 - x0) >= (z1 - z0)
    bm = bmesh.new()
    sag = min(0.45, 0.04 * max(x1 - x0, z1 - z0)) if ridge <= 0 else 0.0
    def yat(u, v): return y1 - sag * math.sin(math.pi * u) * math.sin(math.pi * v) + ridge * (1 - abs(2 * (v if along_x else u) - 1))
    top, bot = [], []
    for i in range(nu + 1):
        rt, rb = [], []
        for j in range(nv + 1):
            u, v = i / nu, j / nv
            x, z = x0 + (x1 - x0) * u, z0 + (z1 - z0) * v
            rt.append(bm.verts.new((x, yat(u, v), z))); rb.append(bm.verts.new((x, yat(u, v) - 0.14, z)))
        top.append(rt); bot.append(rb)
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((top[i][j], top[i][j + 1], top[i + 1][j + 1], top[i + 1][j]))
            bm.faces.new((bot[i][j], bot[i + 1][j], bot[i + 1][j + 1], bot[i][j + 1]))
    for i in range(nu):
        bm.faces.new((top[i][0], top[i + 1][0], bot[i + 1][0], bot[i][0])); bm.faces.new((top[i][nv], bot[i][nv], bot[i + 1][nv], top[i + 1][nv]))
    for j in range(nv):
        bm.faces.new((top[0][j], bot[0][j], bot[0][j + 1], top[0][j + 1])); bm.faces.new((top[nu][j], top[nu][j + 1], bot[nu][j + 1], bot[nu][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K.put(m, 'plastic', col, bm)
    # the valance: scallops hanging from both long edges, the cloth's own colour
    L_ = (x1 - x0) if along_x else (z1 - z0)
    n = max(2, int(L_ / 2.2))
    for e in ((z0, z1) if along_x else (x0, x1)):
        pts = [(0.0, 0.0)]
        for k in range(n):
            a_, b_ = L_ * k / n, L_ * (k + 1) / n
            for q in range(5):
                t = (q + 0.5) / 5
                pts.append((a_ + (b_ - a_) * t, -0.35 - 0.35 * math.sin(math.pi * t)))
        pts.append((L_, 0.0))
        yb = y1 - 0.14
        if along_x: K.plate(m, col, pts, 0.08, Tr(x0, yb, e - 0.04), bev=0.0)
        else: K.plate(m, col, pts, 0.08, Tr(e - 0.04, yb, z0) @ Ry(-math.pi / 2), bev=0.0)
    if ridge > 0:        # (the gable ends closed with the same cloth)
        W_ = (z1 - z0) if along_x else (x1 - x0)
        tri = [(0.0, 0.0), (W_, 0.0), (W_ / 2, ridge)]
        for e in ((x0, x1) if along_x else (z0, z1)):
            if along_x: K.plate(m, col, tri, 0.1, Tr(e - 0.05, y1 - 0.14, z1) @ Ry(math.pi / 2), bev=0.0)
            else: K.plate(m, col, tri, 0.1, Tr(x0, y1 - 0.14, e - 0.05), bev=0.0)

def palm_trunks():
    """ONE tapered, gently curved trunk from the ground to each crown (the boxes it replaces stay hit boxes)"""
    for (cx, cz), segs in TRUNKS.items():
        y0 = min(b[1] for b in segs); pc = next(q for q in PALM_C if abs(q[0] - cx) < 1e-6 and abs(q[1] - cz) < 1e-6)
        top = pc[2] + 0.6
        base = [((b[0] + b[3]) / 2, (b[2] + b[5]) / 2) for b in sorted(segs, key=lambda b: b[1])]
        bx, bz = base[0]
        n = 6
        pts = []
        for k in range(n + 1):
            t = k / n
            pts.append((bx + (cx - bx) * t + 0.35 * math.sin(math.pi * t), y0 + (top - y0) * t, bz + (cz - bz) * t + 0.2 * math.sin(math.pi * t)))
        # (critic D r7: the fused chain of cylinders came out with a third of its faces wound inward: holes in Roblox) ONE
        # swept tube instead, no booleans: rings along the curve from the flared foot to the crown, capped both ends
        rings = [((bx, y0, bz), 1.25), ((bx, y0 + 0.3, bz), 1.0), ((bx, y0 + 0.8, bz), 0.86)]
        for k in range(1, n + 1):
            rings.append((pts[k], 0.82 - 0.26 * k / n))
        bm = bmesh.new(); segs_ = 12; loops = []
        for i, (p_, r_) in enumerate(rings):
            a_ = Vector(rings[max(0, i - 1)][0]); b_ = Vector(rings[min(len(rings) - 1, i + 1)][0])
            t_ = (b_ - a_).normalized() if (b_ - a_).length > 1e-6 else Vector((0, 1, 0))
            if i < 3: t_ = Vector((0, 1, 0))
            u_ = t_.cross(Vector((1, 0, 0))).normalized(); v_ = t_.cross(u_)
            loops.append([bm.verts.new(Vector(p_) + r_ * (math.cos(2 * math.pi * q / segs_) * u_ + math.sin(2 * math.pi * q / segs_) * v_)) for q in range(segs_)])
        for i in range(len(loops) - 1):
            for q in range(segs_):
                bm.faces.new((loops[i][q], loops[i][(q + 1) % segs_], loops[i + 1][(q + 1) % segs_], loops[i + 1][q]))
        bm.faces.new(list(reversed(loops[0]))); bm.faces.new(loops[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        K.put('bz_palm', 'plastic', '8a6d4f', bm)

def carts():
    """(critic D r2 14: "a plain box bed; the shafts separate bars just under it, read as a loose bar") ONE cart: a tray of
    boards (its inside sunk), the shafts run in under it and joined, whatever it carries a soft tied load"""
    for (x0, y0, z0, x1, y1, z1) in CARTS:
        along_x = (x1 - x0) >= (z1 - z0)
        parts = [fb(x0, y0, z0, x1, y1, z1)]
        shafts = []
        for b in D['boxes'] + D['deco']:
            s_ = sb(b)
            if b['mat'] not in ('wood', 'plywood'): continue
            if s_[4] - s_[1] > 0.6 or max(s_[3] - s_[0], s_[5] - s_[2]) < 3.0: continue
            if s_[0] > x1 + 6 or s_[3] < x0 - 6 or s_[2] > z1 + 6 or s_[5] < z0 - 6 or abs(s_[4] - y0) > 0.6: continue
            if s_[0] >= x0 - 0.1 and s_[3] <= x1 + 0.1 and s_[2] >= z0 - 0.1 and s_[5] <= z1 + 0.1: continue
            shafts.append(s_)
        bx, bz = (x0 + x1) / 2, (z0 + z1) / 2
        for s_ in shafts:     # (critic D r3 14: "a flat plank slid under the tray, a dark slit between") each shaft a pole
            sx_ = (s_[3] - s_[0]) >= (s_[5] - s_[2])                                    # running in under the bed
            cy_, cz_, cx_ = (s_[1] + s_[4]) / 2, (s_[2] + s_[5]) / 2, (s_[0] + s_[3]) / 2
            if sx_:
                far_ = s_[0] if abs(s_[0] - bx) > abs(s_[3] - bx) else s_[3]
                parts.append(frod((far_, cy_, cz_), (bx, y0 + 0.12, cz_), 0.22, segs=8))
            else:
                far_ = s_[2] if abs(s_[2] - bz) > abs(s_[5] - bz) else s_[5]
                parts.append(frod((cx_, cy_, far_), (cx_, y0 + 0.12, bz), 0.22, segs=8))
        cut = fb(x0 + 0.3, y1 - 0.9, z0 + 0.3, x1 - 0.3, y1 + 1.0, z1 - 0.3)
        fz('bz_wood', WOOD, parts, cuts=[cut], bevel=0.08, segs=1, mode='before')
        for b in D['boxes'] + D['deco']:                       # its load: a soft bundle
            s_ = sb(b)
            if abs(s_[1] - y1) < 0.3 and s_[0] >= x0 - 0.5 and s_[3] <= x1 + 0.5 and s_[2] >= z0 - 0.5 and s_[5] <= z1 + 0.5 and b['mat'] not in ('wood',):
                CART_LOADS.append(s_)
                fz('bz_goods', GOODS.get(b['mat'], GOODS['cloth']), [fb(s_[0], y1 - 0.85, s_[2], s_[3], s_[4], s_[5])], bevel=min(0.9, (s_[4] - s_[1]) * 0.4), segs=3)
                # (the critic D r4 "covered cart" was a stall canopy seen from above: the ropes tried in r5 are gone again)

def far_mesas():
    """(critic D r2 12/r3 5: "every tower still has a separate lid slab that overhangs on one side") each far cluster ONE
    body: its main block run up to the cluster's full height, no lid; a small piece on top a turned finial"""
    for c in clusters([f[:6] for f in FAR], 0.6):
        big = max(c, key=lambda b: (b[3] - b[0]) * (b[5] - b[2]))
        A_ = (big[3] - big[0]) * (big[5] - big[2])
        col = next(f[6] for f in FAR if f[:6] == big)
        if col in (SAND, SAND2) and max(abs(big[0]), abs(big[3]), abs(big[2]), abs(big[5])) <= 985:
            # (critic D r6: "black slits: up-facing step tops with inverted normals" on the stepped sand mounds at the
            # backdrop's edge) a dune's layers left by the kit's edge: ONE smooth turned mound, no steps, no finials
            R_ = min(max(big[3] - big[0], big[5] - big[2]) / 2, 985 - max(abs((big[0] + big[3]) / 2), abs((big[2] + big[5]) / 2)))
            h_ = max(b[4] for b in c) - min(0.0, min(b[1] for b in c))
            # (r6: the base ring's smoothed normal, shared with a flat bottom, pointed down: a black band at the foot) the
            # profile starts with a short wall underground, so the shared ring is out of sight
            fz('bz_far', col, [flathe([(0.0, -3.0), (R_, -3.0), (R_, 0.0), (R_ * 0.93, h_ * 0.18), (R_ * 0.72, h_ * 0.55), (R_ * 0.4, h_ * 0.86), (0.0, h_)], (big[0] + big[3]) / 2, min(0.0, min(b[1] for b in c)) - 0.3, (big[2] + big[5]) / 2, segs=24)], bevel=0.0)
            continue
        body = [b for b in c if (b[3] - b[0]) * (b[5] - b[2]) >= 0.25 * A_]
        y0_, y1_ = min(b[1] for b in body), max(b[4] for b in body)
        if y1_ - y0_ < 1.5 and y0_ < 0.5:      # (critic D r5: "black slits with straight edges": a 0.6 plate given a 0.6 bevel)
            y0_ = min(y0_, -0.5)                   # a flat far plate sunk into the desert, a little thicker
        if max(abs(big[0]), abs(big[3]), abs(big[2]), abs(big[5])) > 985: B('bz_far', col, big[0], y0_, big[2], big[3], y1_, big[5], bev=0.0)
        else: fz('bz_far', col, [fb(big[0], y0_, big[2], big[3], y1_, big[5])], bevel=min(0.6, (y1_ - y0_) * 0.3), segs=2)
        for b in c:
            if b in body or b[4] <= y1_ + 0.3 or max(abs(b[0]), abs(b[3]), abs(b[2]), abs(b[5])) > 985: continue   # (past the kit's limit: no finial)
            r_ = max(0.4, min(b[3] - b[0], b[5] - b[2]) / 2)
            K.lathe('bz_far', next(f[6] for f in FAR if f[:6] == b), [(0, y1_ - 3.0), (r_ * 1.5, y1_ - 3.0), (r_ * 1.5, y1_ - 0.2), (r_, y1_ + (b[4] - y1_) * 0.35), (r_ * 0.45, b[4] - 0.3), (0, b[4])], (b[0] + b[3]) / 2, 0, (b[2] + b[5]) / 2, segs=8)   # (a skirt under the body's top: the shared ring's normal out of sight)

def jars_and_camels_and_ropes():
    for (x0, y0, z0, x1, y1, z1) in JARS:
        # the jar over the stack's two boxes (its neck the old top box): a wide belly, a shoulder, a neck, a rolled lip
        top = max(b[4] for b in [sb(bb) for bb in D['boxes'] if bb['mat'] == 'brick'] if b[0] >= x0 - 0.5 and b[3] <= x1 + 0.5 and b[2] >= z0 - 0.5 and b[5] <= z1 + 0.5)
        R = (x1 - x0) / 2; h = top - y0
        fz('bz_goods', GOODS['pottery'], [flathe([(0.0, 0.0), (R * 0.7, 0.0), (R * 0.9, h * 0.1), (R, h * 0.32), (R * 0.96, h * 0.55), (R * 0.78, h * 0.7), (R * 0.62, h * 0.78),
                                                  (R * 0.6, h * 0.92), (R * 0.7, h * 0.97), (R * 0.7, h), (R * 0.52, h), (R * 0.5, h * 0.94), (0.0, h * 0.94)], (x0 + x1) / 2, y0, (z0 + z1) / 2, segs=36)], bevel=0.06, segs=2)
    cam = [sb(b) for b in D['boxes'] + D['deco'] if b['mat'] == 'camel']
    for c in clusters(cam, 1.2):
        camel(c)
    # posts with nothing on them, in pairs: a rope between their caps
    def covered(px, py, pz):
        for b in D['boxes'] + D['deco']:
            x0, y0, z0, x1, y1, z1 = sb(b)
            if x0 - 0.3 <= px <= x1 + 0.3 and z0 - 0.3 <= pz <= z1 + 0.3 and py - 0.4 <= y0 <= py + 3.0 and b['mat'] != 'wood': return True
        return False
    # (critic D r3 15: "the canal-side posts stand as lone stakes with nothing between them") ropes along each row: every
    # post tied to its nearest neighbour and to the nearest one the other way, up to 25 apart
    free = [p for p in POSTS if not covered(p[0], p[1], p[2]) and p not in CORD_POSTS]
    edges = set()
    for i, p in enumerate(free):
        near = sorted((math.hypot(p[0] - q[0], p[2] - q[2]), j) for j, q in enumerate(free) if j != i and abs(p[1] - q[1]) < 1.0 and 3.0 < math.hypot(p[0] - q[0], p[2] - q[2]) < 25.0)
        if not near: continue
        d0, j0 = near[0]; edges.add((min(i, j0), max(i, j0)))
        u0 = ((free[j0][0] - p[0]) / d0, (free[j0][2] - p[2]) / d0)
        for (d1, j1) in near[1:]:
            if ((free[j1][0] - p[0]) * u0[0] + (free[j1][2] - p[2]) * u0[1]) / d1 < -0.7: edges.add((min(i, j1), max(i, j1))); break
    for (i, j) in sorted(edges):
        p, q = free[i], free[j]
        d = math.hypot(p[0] - q[0], p[2] - q[2])
        swag('bz_columns', 'a08c6a', (p[0], p[1] + 0.3, p[2]), (q[0], q[1] + 0.3, q[2]), sag=0.3 + 0.04 * d, r=0.12)

CORDS, CORD_POSTS = [], []
def cords():
    """(critic D r3 3: "the cords 37 long where the posts stand 32.1 apart: each runs 2.4 past its end posts into mid-air,
    0.6 beside the posts, under the caps") each square cord tied into the caps of the posts it runs between; its lanterns
    hang from it (deco())"""
    for b in D['deco']:
        if b['mat'] != 'wood': continue
        x0, y0, z0, x1, y1, z1 = sb(b)
        if not (y1 - y0 < 0.2 and max(x1 - x0, z1 - z0) > 25 and 9 < y0 < 11): continue
        ax = (x1 - x0) > (z1 - z0)
        line = (z0 + z1) / 2 if ax else (x0 + x1) / 2
        ps = sorted([p for p in POSTS if abs((p[2] if ax else p[0]) - line) < 1.5 and ((x0 - 1 <= p[0] <= x1 + 1) if ax else (z0 - 1 <= p[2] <= z1 + 1))], key=lambda p: p[0] if ax else p[2])
        if len(ps) < 2:
            if ax: swag('bz_lamps', '4a4038', (x0 + 1.0, 7.95, line), (x1 - 1.0, 7.95, line), sag=0.5, r=0.08)
            else: swag('bz_lamps', '4a4038', (line, 7.95, z0 + 1.0), (line, 7.95, z1 - 1.0), sag=0.5, r=0.08)
            continue
        a, c = ps[0], ps[-1]
        CORD_POSTS.extend(ps)
        p0, p1, sag = (a[0], a[1] + 0.35, a[2]), (c[0], c[1] + 0.35, c[2]), 0.6
        swag('bz_lamps', '4a4038', p0, p1, sag=sag, r=0.08)
        def on(cx, cz, p0=p0, p1=p1, sag=sag, ax=ax, line=line):
            if abs((cz if ax else cx) - line) > 1.5: return None
            t = (cx - p0[0]) / (p1[0] - p0[0]) if ax else (cz - p0[2]) / (p1[2] - p0[2])
            if not -0.15 <= t <= 1.15: return None
            t = min(0.94, max(0.06, t))
            return (p0[0] + (p1[0] - p0[0]) * t, p0[2] + (p1[2] - p0[2]) * t, p0[1] + (p1[1] - p0[1]) * t - sag * 4 * t * (1 - t))
        CORDS.append((p0, p1, sag, on))

def lights_():
    for (x, z) in ((-8, 0), (8, 0), (0, -8), (0, 8), (-16, 0), (16, 0), (0, -16), (0, 16)):     # under the hall's roof
        light('point', x * S, 5.0 * S, z * S, (0, -1, 0), 0.7, 24, 0, 'ffd9a8')

# ================================================================ the layout
def merged_ground():
    """the shaped ground's hit boxes merged: on the web's 1 m grid each cell's top is the highest ground box over it, and
    cells with the same top become one rectangle, one box from the ground's bottom up to that top (the same surface,
    solid under it, as before; 2,004 web boxes to a few hundred)"""
    ter = [b for b in D['boxes'] if b.get('ter')]
    x0 = math.floor(min(b['min'][0] for b in ter)); x1 = math.ceil(max(b['max'][0] for b in ter))
    z0 = math.floor(min(b['min'][2] for b in ter)); z1 = math.ceil(max(b['max'][2] for b in ter))
    bottom = min(b['min'][1] for b in ter)
    nx, nz = x1 - x0, z1 - z0
    top = [[None] * nz for _ in range(nx)]
    for b in ter:
        for i in range(max(0, math.floor(b['min'][0] - x0)), min(nx, math.ceil(b['max'][0] - x0))):
            cx = x0 + i + 0.5
            if not (b['min'][0] < cx < b['max'][0]): continue
            for j in range(max(0, math.floor(b['min'][2] - z0)), min(nz, math.ceil(b['max'][2] - z0))):
                cz = z0 + j + 0.5
                if not (b['min'][2] < cz < b['max'][2]): continue
                t = round(b['max'][1], 3)
                if top[i][j] is None or t > top[i][j]: top[i][j] = t
    used = [[False] * nz for _ in range(nx)]
    out = []
    for i in range(nx):
        for j in range(nz):
            if used[i][j] or top[i][j] is None: continue
            t = top[i][j]
            w = 1
            while i + w < nx and not used[i + w][j] and top[i + w][j] == t: w += 1
            h = 1
            while j + h < nz and all(not used[i + k][j + h] and top[i + k][j + h] == t for k in range(w)): h += 1
            for k in range(w):
                for l in range(h): used[i + k][j + l] = True
            out.append(((x0 + i) * S, bottom * S, (z0 + j) * S, (x0 + i + w) * S, t * S, (z0 + j + h) * S, 'sand'))
    return out

def layout(ground_boxes):
    solid = []
    for b in D['boxes']:
        if b.get('ter'): continue
        x0, y0, z0, x1, y1, z1 = sb(b)
        mat, col = hit(b['mat'])
        solid.append((x0, y0, z0, x1, y1, z1, mat, col, b['mat']))
    for (x0, y0, z0, x1, y1, z1, mat) in ground_boxes:
        solid.append((x0, y0, z0, x1, y1, z1, 'Sand', SAND, 'sand'))
    spawns = [tuple(v * S for v in p) for p in D['spawns']]
    ts = D['teamSpawns']
    team = {'att': [tuple(v * S for v in p) for p in ts['att']], 'def': [tuple(v * S for v in p) for p in ts['def']],
            # (1v1v1's third side: the caravanserai's yard north, the dye works' front south: the web's own spawns)
            'mid': [(0, 0.2 * S, -40 * S), (0, 0.2 * S, 42 * S)]}
    return solid, [], spawns, team

VIEWS = [
    ('overview', (260, 200, 300), (0, 0, 0), 22),
    ('att', (-172, 5.6, -6), (-60, 6, 4), 18),
    ('hall', (-50, 5.6, -28), (40, 12, 30), 18),
    ('street', (-150, 25, -190), (-60, 0, -110), 20),     # (4 Dec: the old cameras stood inside a wall or under roofs:
    ('street2', (150, 25, 190), (60, 0, 110), 20),        # black frames; raised over the lanes and stalls)
    ('yard', (190, 25, -190), (110, 0, -110), 20),
    # (critic D r2's requested views, at player height)
    ('court', (0, 8, -105), (0, 3, -140), 20), ('vats', (0, 7, 108), (0, 0.5, 121), 22), ('lamps', (-112, 6, -135), (-140, 6, -135), 20), ('cart', (106, 5, 18), (100, 2, 26), 24),
    ('palm', (90, 5, -72), (90, 10, -90), 20), ('hall_stalls', (60, 6, 60), (36, 3, 36), 20),
    # (critic D r3's requested views)
    ('court2', (6, 8, -105), (0, 4, -135), 20), ('crate', (44, 6.5, -133), (44, 5, -144), 22), ('bushwall', (-110, 5, 158), (-135, 2, 152), 20),
    ('palm2', (-90, 6, 75), (-90, 10, 90), 20), ('stall', (-152, 7, -16), (-141, 5, -33), 20), ('bridge', (135, 6, 157), (135, 1.5, 138), 20),
]

# (4 Dec 2026) the previews light the covered hall with the layout's own lamps (the sun alone left it black); the preview
# lamps are taken out again before the export
_render_plain = K.render_previews
def _render_lit(folder, views, prefix, **pv):
    added = []
    for (kind, (x, y, z), d, b, rng, ang, col) in K.LIGHTS:
        ld = bpy.data.lights.new('pvlamp', 'POINT'); ld.energy = 2500.0 * b; ld.shadow_soft_size = 1.5
        ld.color = tuple(int(col[i:i + 2], 16) / 255 for i in (0, 2, 4))
        lo = bpy.data.objects.new('pvlamp', ld); bpy.context.scene.collection.objects.link(lo)
        lo.location = (x, -z, y); added.append(lo)
    try: _render_plain(folder, views, prefix, **pv)
    finally:
        for lo in added: bpy.data.objects.remove(lo, do_unlink=True)
K.render_previews = _render_lit

import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
G = merged_ground()
print('GROUND: %d web boxes -> %d merged' % (sum(1 for b in D['boxes'] if b.get('ter')), len(G)))
dress(); desert(); stalls(); back_curtains(); bridges(); wells(); crate_shelves(); carts(); fountains_and_pots(); palm_crowns(); palm_trunks(); domes(); lamp_tower(); heightfield(); cords(); deco(dunes()); far_mesas(); jars_and_camels_and_ropes(); lights_()
for (_m, _k), _items in K.PIECES.items():       # (critic D r6: the far pieces' faces all wound outward)
    if _m.startswith('bz_far'):
        for _bm, _M in _items: bmesh.ops.recalc_face_normals(_bm, faces=_bm.faces)
solid, pads_, spawns, team = layout(G)
K.write_layout(LAYOUT, INFO, solid, pads_, spawns, team, src='tools/roblox/bazaar_models.py')
K.finish('bazaar', OUT_DIR, PREVIEW, VIEWS, prefix='bazaar', sky=(0.8, 0.74, 0.66), sun_rot=(62, 0, -60), samples=40, denoise=True)
