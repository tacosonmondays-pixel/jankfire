# SPOOKY FOREST for Roblox (18 Nov 2026): the kit for the layout in forest_layout.py (the web's "Scary Forest", cropped).
# The owner: "We need more map variety ... bring back spooky forest and back room!!".
# A pine wood at night by a lake, in our chunky style: stylised pines from a few rounded tiers, white birches, grey dead
# trees, rounded boulders, a log cabin built from round logs, a timber lookout tower, a lattice radio mast in muted red and
# white, a rusted sedan, a dock. Flat colours in mid values (night light is dim: dark paint would go black), greens and
# bark browns, one accent (the mast's red). Warm light only where something makes it: the cabin's lamp through its
# windows and the porch light, the camp lantern, the car's hazards, the lookout's lamp, a lamp at the dock's end, the
# mast's red beacons. No text, no logos, no marks on the ground but the trails' own worn earth.
#
# run: blender -b --factory-startup -P tools/roblox/forest_models.py -- <out_dir> [preview_dir] [--no-glb] [--no-preview] [--day] [--views=a,b]
#   writes <out_dir>/forest.glb and roblox/studio-tools/ForestLayout.luau
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
import arenakit as K
import onepiece as OP
from onepiece import fz, fcarve, fall, fb, flathe, frod, FK
from arenakit import B, Bc, cyl, cylx, cylz, lathe, blob, sphere, plate, light, Tr, Ry
import forest_layout as L

OUT_DIR = K.ARGS[0] if K.ARGS else os.path.join(K.HERE, 'out_forest')
PREVIEW = K.ARGS[1] if len(K.ARGS) > 1 else None
os.makedirs(OUT_DIR, exist_ok=True)
LAYOUT = os.path.normpath(os.path.join(K.HERE, '..', '..', 'roblox', 'studio-tools', 'ForestLayout.luau'))
INFO = dict(name='Forest', title='SPOOKY FOREST', look='forest', mapId='forest', kit='forest',
            about='the web map "forest" (Scary Forest), cropped to its middle',
            origin=(0, 0, -42000), killY=-150, centreX=0, maxTeam=0)
rnd = random.Random(6660)
S, D, C = K.S, L.D, L.COL

# ---------------------------------------------------------------- palette (mid values: night light is dim)
GROUND, GROUND2, TRAIL = '6f6953', '6f6953', '776e59'
PINE = ['587752', '4f6c4b', '62805a']
PINE_FAR = ['2f4033', '34463a']      # (r5: the plain far cones read as light-green cones in clear view: dark silhouettes)
BARK, BARK2, DEAD, BIRCH, BIRCHBAND, BIRCHLEAF = '6c5948', '614f42', '8e8a84', 'dcd8d0', '55524d', '7d905e'
FERN, BUSH, BUSH2 = '5e7a4b', '587049', '62784f'
LOG, LOGEND, PLANK, PLANK2 = '7b6047', 'b39572', '8a7056', '7d6550'
ROOF, ROOF2 = '625e59', '6e6964'
STONE, STONE2 = '8f8a82', '7f7a73'
ROCK, MOSS = '87847b', '7b7b72'      # (4 Dec 2026, the Forest critic r2 1: the green 'mossy' boulders read as old bush lumps: grey stone)
TOWER = '7c6b56'
MUD, MUD2, BED = '5d5547', '544d41', '48463f'
WARM, WARM2 = 'ffcf8c', 'ffb870'
RED_LAMP = 'ff5a46'

def M_of(p0, p1):
    """a frame at p0 whose +x points at p1 (for bars in any direction)"""
    d = Vector(p1) - Vector(p0)
    q = d.to_track_quat('X', 'Z' if abs(d.normalized().z) < 0.95 else 'Y')
    return Tr(*p0) @ q.to_matrix().to_4x4(), d.length

def bar(m, col, p0, p1, t=0.3, kind='plastic'):
    M, ln = M_of(p0, p1)
    if ln < 1e-3: return
    B(m, col, 0, -t / 2, -t / 2, ln, t / 2, t / 2, bev=0.0, kind=kind, M=M)

def ocyl(m, col, x, y0, z, r, h, segs=7, r2=None):
    """an open cylinder (no caps: trunks start under the ground and end inside a canopy)"""
    bm = bmesh.new()
    r2 = r if r2 is None else r2
    lo = [bm.verts.new((r * math.cos(2 * math.pi * k / segs), 0, r * math.sin(2 * math.pi * k / segs))) for k in range(segs)]
    hi = [bm.verts.new((r2 * math.cos(2 * math.pi * k / segs), h, r2 * math.sin(2 * math.pi * k / segs))) for k in range(segs)]
    for k in range(segs):
        j = (k + 1) % segs
        bm.faces.new((lo[k], lo[j], hi[j], hi[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K.put(m, 'plastic', col, bm, Tr(x, y0, z))

# ================================================================ the ground: the web's heightfield, smooth, every 2 m
T = L.T
TX0, TZ0, TNX, TNZ = L.TX0, L.TZ0, L.TNX, L.TNZ
def noise2(x, z):
    return (math.sin(x * 0.021 + 1.3) * math.cos(z * 0.027 - 0.4) + 0.6 * math.sin(x * 0.053 + z * 0.041 + 2.0))

def ground():
    STEP = 2
    vs = {}
    bms = {GROUND: bmesh.new(), GROUND2: bmesh.new()}
    dev = 0.0
    def v(bm, i, j):
        k = (id(bm), i, j)
        if k not in vs: vs[k] = bm.verts.new((L.lx(TX0 + i), L.h2(i, j) * S + 0.03, L.lz(TZ0 + j)))
        return vs[k]
    for i in range(0, TNX, STEP):
        for j in range(0, TNZ, STEP):
            i2, j2 = min(TNX, i + STEP), min(TNZ, j + STEP)
            cx, cz = L.lx(TX0 + (i + i2) / 2), L.lz(TZ0 + (j + j2) / 2)
            col = GROUND
            bm = bms[col]
            bm.faces.new((v(bm, i, j), v(bm, i, j2), v(bm, i2, j2), v(bm, i2, j)))
            # (how far the 2 m surface strays from the 1 m one in its middle)
            if i2 - i == 2 and j2 - j == 2:
                mid = (L.h_at(i, j) + L.h_at(i2, j) + L.h_at(i, j2) + L.h_at(i2, j2)) / 4
                dev = max(dev, abs(mid - L.h_at(i + 1, j + 1)) * S)
    for col, bm in bms.items():
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        for f in bm.faces:
            if f.normal.y < 0: f.normal_flip()
        K.put('fo_ground', 'plastic', col, bm)
    print('GROUND: the 2 m surface (which the hit boxes follow) is at most %.2f studs off the web 1 m one' % dev)
    # the flat forest floor round the shaped part, out to the kit's edge (the web's own ground there is flat)
    ex0, ex1, ez0, ez1 = L.lx(TX0), L.lx(TX0 + TNX), L.lz(TZ0), L.lz(TZ0 + TNZ)
    for (a0, c0, a1, c1) in ((-900, -900, L.SHORE, ez0), (-900, ez1, L.SHORE, 900), (-900, ez0, ex0, ez1)):
        B('fo_ground', GROUND, a0, -1.0, c0, a1, 0.0, c1, bev=0.0, flat=True)
    # the trails: the web's worn paths (flat ground there), a hair over it, the earth's own tone
    for i, b in enumerate(bb for bb in D['deco'] if bb['mat'] == 'trail'):
        cx, cz = (b['min'][0] + b['max'][0]) / 2, (b['min'][2] + b['max'][2]) / 2
        sx, sz = (b['max'][0] - b['min'][0]), (b['max'][2] - b['min'][2])
        a = b.get('rot', 0.0)
        # (each a hair higher than the last, as the web does: where trails cross, no two share a plane)
        # (4 Dec 2026, the Forest critic r1 4: "thin black gap lines across the floor": the strips stood 0.1-0.3 proud on
        # 0.04 sides) a deeper strip sunk into the ground, its top a hair over it, each a little higher where they cross
        # (critic r2 2/15: "a crisp thin dark line" and "black triangles" where the strip's sides stood over a dip) a sheet
        # laid on the shaped floor, 3-stud cells, no sides at all, its rim sunk into the floor
        lay_trail(L.lx(cx), L.lz(cz), sx * S, sz * S, a, 0.09 + (i % 9) * 0.01)

def lay_trail(cx, cz, w, l, yaw, lift):
    M = Tr(cx, 0, cz) @ Ry(yaw)
    nu, nv = max(2, int(math.ceil(w / 3.0))), max(2, int(math.ceil(l / 3.0)))
    bm = bmesh.new()
    vs = {}
    for i in range(nu + 1):
        for j in range(nv + 1):
            p = M @ Vector((-w / 2 + w * i / nu, 0.0, -l / 2 + l * j / nv))
            g = L.ground_y(p.x, p.z)
            # (the outer ring dips under the floor: the sheet meets the ground with no step to cast a shadow line)
            edge = i in (0, nu) or j in (0, nv)
            vs[i, j] = bm.verts.new((p.x, (g if g is not None else 0.0) + (-0.08 if edge else lift), p.z))
    for i in range(nu):
        for j in range(nv):
            f = bm.faces.new((vs[i, j], vs[i, j + 1], vs[i + 1, j + 1], vs[i + 1, j]))
            if f.normal.y < 0: f.normal_flip()
    bmesh.ops.triangulate(bm, faces=bm.faces)
    K.put('fo_ground', 'plastic', TRAIL, bm)

# ================================================================ the lake: a bed that shelves away, the far shore
def lake():
    m = 'fo_lake'
    X, Z, P = L.X_EDGE, L.Z_EDGE, 30.0
    cols = [MUD, MUD2, BED, BED]
    for k, (xa, xb, top, _) in enumerate(L.SHELVES):
        xb2 = 680.0 if k == len(L.SHELVES) - 1 else xb
        B(m, cols[k], xa, top - 2.0, -900, xb2, top, 900, bev=0.0, flat=True)
    # the far shore: a strip of forest floor, its woods (trees()) and the water up to it
    B(m, GROUND, 672, -1.0, -900, 900, 0.6, 900, bev=0.0, flat=True)
    B(m, MUD, 664, -3.0, -900, 676, -0.4, 900, bev=0.0, flat=True)
    # (4 Dec 2026, the Forest critic r1-r3 "a guard rail lying on the sand": ray-cast, it was the sky through a slit: the
    # shaped floor is a sheet ending at the shore, 0.7 over the first lake shelf, so a low camera saw under it) a bank
    # sloping from the floor's edge down onto the shelf, the whole length of the shaped floor
    bm = bmesh.new()
    xe = L.lx(TX0 + TNX)
    top, bot = [], []
    for j in range(0, TNZ + 1, 2):
        z = L.lz(TZ0 + j)
        top.append(bm.verts.new((xe - 0.05, L.h2(TNX, j) * S + 0.02, z)))
        bot.append(bm.verts.new((xe + 1.6, L.SHELVES[0][2] - 0.05, z)))
    for k in range(len(top) - 1):
        f = bm.faces.new((top[k], top[k + 1], bot[k + 1], bot[k]))
        if f.normal.y < 0: f.normal_flip()
    K.put('fo_lake', 'plastic', MUD, bm)
    # reeds along the shore (the web's)
    for b in D['deco']:
        if b['mat'] != 'reed': continue
        cx, cz = (b['min'][0] + b['max'][0]) / 2, (b['min'][2] + b['max'][2]) / 2
        h = (b['max'][1] - b['min'][1]) * S
        x, z = L.lx(cx), L.lz(cz)
        if abs(z) > 880: continue
        # (4 Dec 2026, the Forest critic r2 3: "thin dark sticks scattered over the dry sand") only where the floor is under
        # the water, and a clump of tapering blades fanned out from one root, not two poles
        gy = L.ground_y(x, z)
        if (gy is not None and gy > -0.4) or x < L.SHORE + 3.0: continue      # (critic r3: clumps on the dry strip)
        reed_clump(x, -1.2, z, h, seed=int(abs(x * 7 + z * 11)))

def reed_clump(x, y, z, h, seed=0):
    rr = random.Random(seed)
    bm = bmesh.new()
    for k in range(7):
        a = rr.uniform(0, 2 * math.pi)
        lean = rr.uniform(0.12, 0.35)
        hh = h * rr.uniform(0.7, 1.15)
        w = rr.uniform(0.16, 0.24)
        d = Vector((math.cos(a), 0.0, math.sin(a)))
        side = Vector((-d.z, 0.0, d.x)) * w
        root = Vector((x + d.x * 0.25, y, z + d.z * 0.25))
        tip = root + Vector((d.x * hh * lean, hh, d.z * hh * lean))
        mid = root + (tip - root) * 0.55 + d * 0.15
        nrm = side.cross(tip - root).normalized() * 0.03
        outline = [root - side, root + side, mid + side * 0.7, tip, mid - side * 0.7]
        bm.faces.new([bm.verts.new(p_ + nrm) for p_ in outline])                  # (both faces: a blade seen from either side)
        bm.faces.new([bm.verts.new(p_ - nrm) for p_ in outline[::-1]])
    K.put('fo_reeds', 'plastic', '80804f', bm)

# ================================================================ trees
def pine(m, x, y, z, ht, r0, col, tiers=3, segs=7, trunk_r=0.9, tsegs=7, simple=False):
    yb = y + ht * 0.3
    span = ht - ht * 0.3
    if trunk_r > 0:
        ocyl('fo_trunks' if m == 'fo_trees' else m, BARK, x, y - 1.5, z, trunk_r, ht * 0.62 + 1.5, segs=tsegs, r2=trunk_r * 0.6)
    for k in range(tiers):
        f = k / max(1, tiers - 1) if tiers > 1 else 0
        y0 = yb + k * span * (0.6 / max(1, tiers - 1)) if tiers > 1 else yb
        th = span * (0.5 if tiers > 2 else 0.62)
        r = r0 * (1.0 - f * 0.55)
        prof = [(0, y0 - 0.4), (r, y0 + th * 0.1), (r * 0.82, y0 + th * 0.3), (0, y0 + th + (0.6 if k == tiers - 1 else 0))]
        if simple: prof = [(0, y0 - 0.4), (r, y0 + th * 0.1), (0, y0 + th)]
        lathe(m, col, prof, x, 0, z, segs=segs)

def birch(x, y, z, ht, yaw):
    m = 'fo_birch'
    ocyl(m, BIRCH, x, y - 1.0, z, 0.62, ht * 0.85 + 1.0, segs=8, r2=0.45)
    for k, hh in enumerate((0.26, 0.55)):
        ocyl(m, BIRCHBAND, x, y + ht * hh, z, 0.64, 0.4, segs=8)
    # (critic r1 2: "two stacked flat green hexagonal slabs on a stick") a leaf-card crown; (r2 8: "one round ball on a tall
    # white pole: a lollipop") two or three uneven clumps on short branches up the top third of the trunk
    sd = int(abs(x * 5 + z * 3))
    rr = random.Random(sd)
    k_n = 3 if ht > 16 else 2
    for k in range(k_n):
        a = yaw + k * 2.3 + rr.uniform(-0.4, 0.4)
        yb = y + ht * (0.6 + 0.12 * k)
        ln = 1.6 + rr.uniform(0.0, 1.2) - 0.3 * k
        tip = (x + ln * math.cos(a), yb + ln * 0.8, z + ln * math.sin(a))
        bar(m, BIRCH, (x, yb, z), tip, t=0.34)
        rad = 2.9 - 0.4 * k + rr.uniform(-0.3, 0.3)
        OP.leaf_bush_light('fo_leaves', tip[0], tip[1] + rad * 0.3, tip[2], rad * rr.uniform(0.9, 1.15), seed=sd + k, n=24, ry=rr.uniform(0.55, 0.9), core='67804f', segs=8, tint='f2f6ea')   # (r3: "bowls with a dark core"; r4: "saucers along a pole": each clump its own height and roundness, cards hanging under it)
    OP.leaf_bush_light('fo_leaves', x, y + ht * 0.88, z, 2.2, seed=sd + 7, n=14, ry=0.6, core='67804f', segs=8, tint='f2f6ea')

def dead(x, y, z, ht, yaw, branches=True):
    m = 'fo_dead'
    ocyl(m, DEAD, x, y - 1.0, z, 0.85, ht + 1.0, segs=6, r2=0.45)
    for k in range(3 if branches else 0):
        a = yaw + k * 1.7 + 0.3
        yy = y + ht * (0.45 + k * 0.12)
        ln = (3.6 + 2.0 * ((k * 7) % 3) / 2) * (1 - k * 0.12)
        # (critic r1 3: "right-angle stick branches, a coat rack") branches rise at an angle and fork, thicker at the trunk
        p0 = (x, yy, z); p1 = (x + ln * math.cos(a), yy + ln * 0.55, z + ln * math.sin(a))
        bar(m, DEAD, p0, p1, t=0.85)     # (critic r2 14: "the branches are still thin")
        p2 = (p1[0] + 1.2 * math.cos(a + 0.6), p1[1] + 1.6, p1[2] + 1.2 * math.sin(a + 0.6))
        bar(m, DEAD, p1, p2, t=0.58)

def trees():
    cleared = L.CLEARED
    n = {'play': 0, 'band': 0, 'far': 0}
    def skip(wx, wz):
        return any(abs(wx - cx) < 0.3 and abs(wz - cz) < 0.3 for (cx, cz) in cleared)
    for p in D['props']:
        kind = p['id']
        if kind not in ('pine', 'birch', 'deadtree'): continue
        wx, wy, wz = p['a']
        if skip(wx, wz): continue
        x, y, z = L.lx(wx), wy * S, L.lz(wz)
        ht = p['hi'][1] * S
        r0 = max(p['hi'][0], p['hi'][2]) * S
        yaw = p.get('y', 0.0)
        where = 'play' if L.in_crop(wx, wz) else ('band' if L.in_crop(wx, wz, 16) else 'far')
        n[where] += 1
        if kind == 'pine':
            tw = 0.9
            # (4 Dec 2026, the Forest critic r1 4 and the owner's foliage rule: "solid faceted cones stacked in tiers") the
            # play area's and the band's pines are leaf-card conifers; the far ones stay plain cones in the fog
            sd = int(abs(wx * 7 + wz * 3) * 10)
            if where == 'play':
                OP.leaf_conifer('fo_trees', x, y, z, ht, r0, trunk=BARK, mt='fo_trunks', seed=sd, tiers=3, density=0.28, core_segs=7, core_k=0.07, card=1.9)   # (a kit under 20 MB; r2 5: needle cards, kind 'needle')
            elif where == 'band':
                OP.leaf_conifer('fo_trees', x, y, z, ht, r0, trunk=BARK, mt='fo_trunks', seed=sd, tiers=3, density=0.066, core_segs=6, core_k=0.22, card=1.9, core='26372a', tip=3, top_boost=1.5)   # (r7: three overlapping tiers, no bare trunk between crown and skirt)   # (r5: "bare poles across the road": a dark-green body the needles break up)
                if n['band'] <= 3: print('BAND TREE %.1f %.1f %.1f ht %.1f r %.1f' % (x, y, z, ht, r0))
            elif L.in_crop(wx, wz, 40):
                # (critic r2 5: "in road_car the band across the road still has plain smooth cones in clear view") the next ring
                OP.leaf_conifer('fo_trees', x, y, z, ht, r0, trunk=BARK, mt='fo_trunks', seed=sd, tiers=3, density=0.03, core_segs=5, core_k=0.24, card=1.9, core='26372a', tip=2, top_boost=1.5)
            else:
                pine('fo_far', x, y, z, ht, r0, PINE_FAR[int(abs(wx + wz)) % 2], tiers=2, segs=6, trunk_r=0.8, tsegs=4, simple=True)
        elif kind == 'birch':
            birch(x, y, z, p['hi'][1] * S, yaw)
        else:
            dead(x, y, z, p['hi'][1] * S * 0.95, yaw, branches=(where != 'far'))
    # the woods past the edge (the web's render-only pines), thinned with distance; the far shore's tree line
    kept = 0
    for p in D['decoProps']:
        if p['id'] != 'pine': continue
        wx, wy, wz = p['a']
        x, z = L.lx(wx), L.lz(wz)
        if abs(x) > 960 or abs(z) > 940: continue
        far_shore = wx > 200
        dx = max(0.0, abs(x) - L.X_EDGE) if x < 0 else 0.0
        dz = max(0.0, abs(z) - L.Z_EDGE)
        d = math.hypot(dx, dz)
        keep = 0.85 if d < 150 else (0.42 if d < 330 else 0.2)
        if far_shore: keep = 0.6
        if rnd.random() > keep: continue
        kept += 1
        ht = p['hi'][1] * S
        pine('fo_far', x, wy * S, z, ht, max(p['hi'][0], p['hi'][2]) * S, PINE_FAR[kept % 2], tiers=2, segs=5, trunk_r=0.0, simple=True)
    print('TREES: play %d, band %d, far %d, woods past the edge %d' % (n['play'], n['band'], n['far'], kept))

def undergrowth():
    """the web's ferns and bushes (only drawn: bullets go through, eyes don't), near the play area"""
    nf = nb = 0
    for p in D['decoProps']:
        if p['id'] not in ('fern', 'bush'): continue
        wx, wy, wz = p['a']
        if not L.in_crop(wx, wz, 16): continue
        x, y, z = L.lx(wx), wy * S, L.lz(wz)
        s = max(p['hi'][0], p['hi'][2]) * S
        a = p.get('y', 0.0)
        if p['id'] == 'fern':
            nf += 1
            OP.leaf_fern('fo_brush', x, y, z, s * 1.6, seed=int(abs(x * 7 + z * 3)))      # (critic r1 4: "a flat X-star of planks")
        else:
            nb += 1
            OP.leaf_bush_light('fo_brush', x, y + s * 0.3, z, s * 0.85, seed=int(abs(x * 5 + z * 7)), n=26)     # (critic r1 2: lumps)
    print('UNDERGROWTH: ferns %d, bushes %d' % (nf, nb))

# ================================================================ the web's boxes, dressed
def disc_or_log(m, col, b, endcol=None):
    """a box that is a log (long one way) or a disc (thin one way): the round thing it stands for"""
    x0, y0, z0, x1, y1, z1 = b
    sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
    cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
    big = max(sx, sy, sz)
    if sy == big and sy > 2.5 * max(sx, sz):           # an upright post
        cyl(m, col, cx, y0, cz, max(sx, sz) / 2 * 1.05, sy, segs=8, bev=0.0); return
    if sx == big:
        if col == LOG: bark_log(m, col, 'x', x0, x1, cy, cz, min(sy, sz) / 2)     # (critic r2 16: "smooth barkless cylinders")
        else: cylx(m, col, x0, x1, cy, cz, min(sy, sz) / 2, segs=10, bev=0.0)
        if col == LOG:                     # (critic r1 6: "no end-grain rings") pale cut ends, a hair proud
            for (a0, a1) in ((x0 - 0.04, x0 + 0.02), (x1 - 0.02, x1 + 0.04)): cylx(m, LOGEND, a0, a1, cy, cz, min(sy, sz) / 2 * 0.86, segs=10, bev=0.0)
    elif sz == big:
        if col == LOG: bark_log(m, col, 'z', z0, z1, cx, cy, min(sx, sy) / 2)
        else: cylz(m, col, z0, z1, cx, cy, min(sx, sy) / 2, segs=10, bev=0.0)
        if col == LOG:
            for (a0, a1) in ((z0 - 0.04, z0 + 0.02), (z1 - 0.02, z1 + 0.04)): cylz(m, LOGEND, a0, a1, cx, cy, min(sx, sy) / 2 * 0.86, segs=10, bev=0.0)
    else:
        B(m, col, *b, bev=0.15)

def bark_log(m, col, ax, a0, a1, c1, c2, r):
    """a log with bark: its outline ridged (sixteen furrows, a little uneven), run the length of the log"""
    rr = random.Random(int(abs(a0 * 13 + c1 * 7 + c2 * 3)))
    n = 16
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        rk = r * (1.0 if k % 2 == 0 else 0.9) * rr.uniform(0.97, 1.03)
        pts.append((rk * math.cos(a), rk * math.sin(a)))
    if ax == 'x': plate(m, col, pts, a1 - a0, Tr(a0, c1, c2) @ Ry(math.pi / 2), bev=0.0)
    else: plate(m, col, pts, a1 - a0, Tr(c1, c2, a0), bev=0.0)

def thin_axis(b):
    s = (b[3] - b[0], b[4] - b[1], b[5] - b[2])
    return s.index(min(s)), s

def logwall(b):
    """a log wall: round logs stacked along its length, their ends past the corners"""
    m = 'fo_cabin'
    x0, y0, z0, x1, y1, z1 = b
    along_x = (x1 - x0) >= (z1 - z0)
    th = min(x1 - x0, z1 - z0)
    r = th * 0.62
    n = max(1, int(round((y1 - y0) / (r * 1.75))))
    step = (y1 - y0) / n
    for k in range(n):
        yy = y0 + step * (k + 0.5)
        col = LOG if k % 2 == 0 else '735a43'
        if along_x: cylx(m, col, x0 - 0.5, x1 + 0.5, yy, (z0 + z1) / 2, r, segs=8, bev=0.0)
        else: cylz(m, col, z0 - 0.5, z1 + 0.5, (x0 + x1) / 2, yy, r, segs=8, bev=0.0)

CL_POSTS = set()
def chainlink(b):
    """a chain-link run: rails top and bottom, the mesh as a diamond lattice"""
    m = 'fo_fence'
    x0, y0, z0, x1, y1, z1 = b
    along_x = (x1 - x0) >= (z1 - z0)
    c = (z0 + z1) / 2 if along_x else (x0 + x1) / 2
    a0, a1 = (x0, x1) if along_x else (z0, z1)
    P = lambda u, y: (u, y, c) if along_x else (c, y, u)
    # (4 Dec 2026, the Forest critic r2 19: "gaps where panels meet at corners") a round post at each end of the run,
    # one per spot where runs meet
    for u_ in (a0, a1):
        key_ = (round(P(u_, 0)[0] * 2), round(P(u_, 0)[2] * 2))
        if key_ in CL_POSTS: continue
        CL_POSTS.add(key_)
        px_, _, pz_ = P(u_, 0)
        fz(m, '8d9196', [flathe([(0.0, 0.0), (0.24, 0.0), (0.24, y1 - y0 + 0.15), (0.16, y1 - y0 + 0.3), (0.0, y1 - y0 + 0.32)], px_, y0 - 0.3, pz_, segs=10)], bevel=0.0)
    for yy in (y0 + 0.25, y1):
        bar(m, '8d9196', P(a0, yy), P(a1, yy), t=0.28)
    h = y1 - y0
    u = a0 - h
    while u < a1:
        for sgn in (1, -1):
            ua, ub = (u, u + h) if sgn > 0 else (u + h, u)
            # clip the diagonal to the run
            pa, pb = [ua, y0], [ub, y1]
            for q in (pa, pb):
                pass
            t0, t1 = 0.0, 1.0
            du = ub - ua
            if abs(du) > 1e-6:
                for lim, lo in ((a0, True), (a1, False)):
                    t = (lim - ua) / du
                    if (du > 0) == lo: t0 = max(t0, t)
                    else: t1 = min(t1, t)
            if t1 - t0 > 0.02:
                bar(m, 'a3a7ab', P(ua + du * t0, y0 + h * t0), P(ua + du * t1, y0 + h * t1), t=0.13)
        u += 2.2

def rock(m, col, b, seed, sub=2):
    """a boulder over a box: a lumpy rounded mass a little bigger than the box, its foot sunk into the ground"""
    bm, M = rock_mesh(b, seed, sub)
    K.put(m, 'plastic', col, bm, M)

def rock_mesh(b, seed, sub=2):
    x0, y0, z0, x1, y1, z1 = b
    sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
    bm = bmesh.new()
    # (4 Dec 2026, the Forest critic r2 1/4/17: "green eggs", "a lumpy faceted dome", "flat-shaded facets") one step finer
    # than the hit hull's surface (forest_layout.rock_surface: a finer mesh sits further out, so the hulls stay inside),
    # and a few flat chisel faces on its sides and top so it reads as split stone, not an egg; their depth stays inside
    # the coarse mesh's own inset (sub 1: faces 0.795 of the way out; 2: 0.934)
    bmesh.ops.create_icosphere(bm, subdivisions=sub + 1, radius=1.0)
    r = random.Random(seed)
    ph = [r.random() * 6.28 for _ in range(4)]
    cut_k = 0.82 if sub < 2 else 0.89
    planes = []
    for _ in range(7 if seed >= 2000 else 6):
        a_, e_ = r.uniform(0, 2 * math.pi), r.uniform(-0.1, 0.9)
        planes.append(Vector((math.cos(a_) * math.cos(e_), math.sin(e_), math.sin(a_) * math.cos(e_))))
    for v in bm.verts:
        d = v.co.normalized()
        n = 0.09 * math.sin(3.1 * d.x + ph[0]) * math.cos(2.7 * d.z + ph[1]) + 0.06 * math.sin(5.3 * d.y + ph[2]) + 0.05 * math.cos(4.1 * (d.x + d.z) + ph[3])
        v.co = d * (1.0 + n)
        for pn in planes:
            t_ = v.co.dot(pn)
            if t_ > cut_k: v.co = v.co - pn * (t_ - cut_k)
        v.co.x *= sx * 0.58; v.co.y *= sy * 0.62; v.co.z *= sz * 0.58
        if v.co.y < -sy * 0.3: v.co.y = -sy * 0.3 - (v.co.y + sy * 0.3) * 0.2     # (a flatter foot)
    for e in bm.edges:                     # (the chisel faces keep a crisp edge: split stone, not a smooth egg)
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(28): e.smooth = False
    return bm, Tr((x0 + x1) / 2, y0 + sy * 0.42, (z0 + z1) / 2)

def rocks(items):
    """the web's boulders (a big block, a smaller one on it, a mossy one shoved against them: touching boxes are one
    boulder), standing stones (one tall box), the camp's ring stones. which boxes make one boulder, its seed and its
    detail: forest_layout.rock_groups (19 Nov 2026: the boulders' hit shapes are made from the same list)"""
    for (bb, mat, seed, sub) in L.rock_groups(items):
        rock('fo_rocks', ROCK if mat == 'rockf' else MOSS, bb, seed, sub=sub)

# the broken-down car (27 Nov 2026, the vehicles pass: "Can the vehicles on all maps be made a bit better?"): the web
# game's own sedan over the web car's boxes (broken_car below); --box-car brings back the old dressed boxes
WEB_CAR = '--box-car' not in K.FLAGS
# (28 Nov 2026) which car: the owner, on the sheet: "Forest car looked better before": the detailed bake (car_detail.py's
# forestcar: one baked mesh with a 4-map SurfaceAppearance, see-through glass, the Neon hazards) is the default, over the
# critics' pick; --toy-car: the toy saloon (toy_cars.saloon_wreck); --web-car: the flat web sedan port (broken_car())
CAR_MODE = 'toy' if '--toy-car' in K.FLAGS else ('web' if '--web-car' in K.FLAGS else 'detail')
TOY_CAR = CAR_MODE == 'toy'
FORESTCAR = ([f.split('=', 1)[1] for f in K.FLAGS if f.startswith('--forestcar=')]
             or [os.path.join(K.HERE, 'out_cars', 'forestcar', 'forestcar.glb')])[0]
# the bake's four maps once uploaded (the layout's surfaces read them; WebArena puts the SurfaceAppearance on the body)
FORESTCAR_MAPS = dict(color='rbxassetid://112075395837770', normal='rbxassetid://80387353617633',      # (uploaded 29 Nov 2026)
                      roughness='rbxassetid://104193174530250', metalness='rbxassetid://138004952223882')
CAR_BODY = 'b5afa4'      # (the body piece's colour key: one no other Forest piece uses, so `surfaces` finds only it)
CAR_REGION = (L.lx(-10.45), -1.0, L.lz(55.0), L.lx(-5.55), 7.0, L.lz(58.4))    # (local studs: the car's boxes)
CAR_MATS = ('carrust', 'glassdark', 'chrome', 'tire', 'hazard2')
def in_car(b):
    r = CAR_REGION
    return r[0] - 0.01 <= b[0] and b[3] <= r[3] + 0.01 and r[2] - 0.01 <= b[2] and b[5] <= r[5] + 0.01 and b[4] <= r[4]

ROOFS = []
FLIGHTS = {}
TW_RAILS = []
FOOT = []
LANTERNS = [b for (b, mat, w) in L.KEPT if mat == 'lantern']
def dress():
    tents = {}
    rocks_in = []
    for (b, mat, w) in L.KEPT:
        if w.get('pv') in ('pine', 'birch', 'deadtree'): continue        # (trees: trees())
        if WEB_CAR and mat in CAR_MATS and in_car(b): continue          # (the car: broken_car())
        if WEB_CAR and CAR_MODE != 'web' and mat == 'metal' and in_car(b): continue   # (the engine block, web box 1416: the bake and
                                                                              # the toy carry their own engine bay; it stays collision)
        x0, y0, z0, x1, y1, z1 = b
        sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
        cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
        col = C.get(mat, 'b0aca4')
        if mat in ('tentorange', 'tentgreen'):
            tents.setdefault(mat, []).append(b); continue
        if mat == 'logwall': logwall(b); continue
        if mat == 'chainlink': chainlink(b); continue
        if mat == 'lantern':
            # (critic r2 10: "a glowing cube") a hurricane lantern: a glowing globe in a wire guard between a base and a
            # vented cap, a bail handle on top
            r_ = min(sx, sz) / 2
            cyl('fo_glow', col, cx, y0 + sy * 0.14, cz, r_ * 0.72, sy * 0.62, segs=12, bev=0.0, kind='neon')
            fz('fo_camp', '2f2e2b', [flathe([(0.0, 0.0), (r_ * 1.05, 0.0), (r_ * 1.05, sy * 0.16), (0.0, sy * 0.16)], cx, y0, cz, segs=12)], bevel=0.04, segs=1)
            fz('fo_camp', '2f2e2b', [flathe([(0.0, 0.0), (r_ * 1.08, 0.0), (r_ * 1.08, sy * 0.06), (r_ * 0.45, sy * 0.2), (r_ * 0.3, sy * 0.26), (0.0, sy * 0.26)], cx, y0 + sy * 0.74, cz, segs=12)], bevel=0.03, segs=1)
            for k_ in range(4):
                a_ = k_ * math.pi / 2 + math.pi / 4
                gx_, gz_ = cx + math.cos(a_) * r_ * 0.86, cz + math.sin(a_) * r_ * 0.86
                bar('fo_camp', '2f2e2b', (gx_, y0 + sy * 0.15, gz_), (gx_, y0 + sy * 0.76, gz_), t=0.07)
            bar('fo_camp', '2f2e2b', (cx - r_ * 0.8, y0 + sy * 0.8, cz), (cx, y0 + sy * 1.15, cz), t=0.06)
            bar('fo_camp', '2f2e2b', (cx, y0 + sy * 1.15, cz), (cx + r_ * 0.8, y0 + sy * 0.8, cz), t=0.06)
            continue
        if mat in ('mastlight', 'hazard2'):
            B('fo_glow', col, x0, y0, z0, x1, y1, z1, bev=min(0.15, min(sx, sy, sz) * 0.4), kind='neon')
            continue
        if mat in ('rockf', 'rockmoss'):
            rocks_in.append((b, mat)); continue
        if mat == 'deadbark' and sy < 0.6 and y0 > 15 and 145 < cz < 162:
            continue        # (the web's crossarm ran along the wires: road_extras draws one across them, with insulators)
        if mat in ('logside', 'logend', 'deadbark', 'bark', 'bark2', 'rootball', 'cable'):
            ax, s = thin_axis(b)
            if mat == 'rootball':
                blob('fo_logs', C['rootball'], cx, cy, cz, 1.0, sy=sy * 0.6, sub=1, sx=sx * 0.62, sz=sz * 0.62); continue
            if mat == 'logend' and min(s) < 0.5 and sorted(s)[1] > 1.5:     # a log's cut end or a cable drum's flange: a disc
                r = sorted(s)[1] / 2
                if ax == 0: cylx('fo_logs', LOGEND, x0, x1, cy, cz, r, segs=10, bev=0.0)
                elif ax == 2: cylz('fo_logs', LOGEND, z0, z1, cx, cy, r, segs=10, bev=0.0)
                else: cyl('fo_logs', LOGEND, cx, y0, cz, r, sy, segs=10, bev=0.0)
                continue
            if mat == 'logend' and sy < 0.5:                               # firewood rows in the shed: a stack
                B('fo_logs', LOGEND, *b, bev=0.12); continue
            disc_or_log('fo_logs' if mat not in ('deadbark',) else 'fo_road', DEAD if mat == 'deadbark' else (C['cable'] if mat == 'cable' else (LOGEND if mat == 'logend' else LOG)), b)
            continue
        if mat in ('mastred', 'mastwhite'):
            cyl('fo_mast', col, cx, y0, cz, 0.42, sy, segs=6, bev=0.0); continue
        if mat == 'metal' and max(sx, sz) > 4.0 and sy < 0.5 and y0 > 3.0:   # the mast's braces: a little thicker than the boxes
            if sx > sz: bar('fo_mast', '8f9398', (x0, cy, cz), (x1, cy, cz), t=0.34)
            else: bar('fo_mast', '8f9398', (cx, cy, z0), (cx, cy, z1), t=0.34)
            continue
        if mat == 'metal' and sy > 2.0 and max(sx, sz) < 0.6:              # posts: round
            # (critic r1 3: "twig-thin posts") at least a hand's width, a cap on top
            rp = max(0.4, max(sx, sz) / 2 * 1.2)        # (critic r2 10: "a twig-thin pole")
            for lb in LANTERNS:                         # (a lantern on its top: the post stops under it)
                if lb[0] - 0.1 <= cx <= lb[3] + 0.1 and lb[2] - 0.1 <= cz <= lb[5] + 0.1 and y0 < lb[1] < y1: sy = lb[1] - y0 - 0.2
            fz('fo_yard', '8d9196', [flathe([(0.0, 0.0), (rp, 0.0), (rp, sy - 0.1), (rp + 0.12, sy - 0.05), (rp + 0.12, sy + 0.12), (0.0, sy + 0.18)], cx, y0, cz, segs=8)], bevel=0.0); continue
        if mat == 'metal' and max(sx, sz) > 4.0 and sy < 0.6 and y0 <= 3.0:   # (critic r1 5: "a guard rail lying on the ground, no posts") a rail on posts
            along_x = sx > sz
            a0_, a1_ = (x0, x1) if along_x else (z0, z1)
            # (critic r2 6: "still one long bar lying on the ground, no posts show") a W-section beam (two ridges) bolted
            # to the face of round posts that stand behind it and rise 0.7 above it, each with a cap
            parts = [fb(x0, y0, z0, x1, y1, z1)]
            th_ = (z1 - z0) if along_x else (x1 - x0)
            for f_ in (0.25, 0.75):
                yy_ = y0 + (y1 - y0) * f_
                parts.append(fb(x0, yy_ - 0.05, z0 - 0.06, x1, yy_ + 0.05, z1 + 0.06) if along_x else fb(x0 - 0.06, yy_ - 0.05, z0, x1 + 0.06, yy_ + 0.05, z1))
            fall('fo_yard', '8d9196', parts)
            n_ = max(1, int((a1_ - a0_) / 3.0))
            off = th_ / 2 + 0.2
            for k_ in range(n_ + 1):
                u = a0_ + 0.25 + (a1_ - a0_ - 0.5) * k_ / n_
                px_, pz_ = (u, cz + off) if along_x else (cx + off, u)
                g_ = L.ground_y(px_, pz_)
                g_ = min(y0, g_ if g_ is not None else 0.0) - 0.3
                top_ = y1 + 0.7
                fz('fo_yard', '7b7f84', [flathe([(0.0, 0.0), (0.2, 0.0), (0.2, top_ - g_ - 0.08), (0.27, top_ - g_ - 0.04), (0.27, top_ - g_ + 0.06), (0.0, top_ - g_ + 0.12)], px_, g_, pz_, segs=8)], bevel=0.0)
            continue
        if mat == 'tire':
            ax, s = thin_axis(b)
            r = sy / 2
            if sx < sz: cylx('fo_road', C['tire'], x0, x1, cy, cz, r, segs=12, bev=0.05)
            else: cylz('fo_road', C['tire'], z0, z1, cx, cy, r, segs=12, bev=0.05)
            continue
        if mat == 'towerwood' and sy <= 0.8 and max(sx, sz) > 2.0 and min(sx, sz) < 1.0:
            TW_RAILS.append(b); continue                 # (the frame's rails: drawn after the flights, stopped at them)
        if mat == 'towerwood' and abs(min(sx, sz) - 1.5) < 0.05 and sy > 1.0 and max(sx, sz) < 5.0:
            FLIGHTS.setdefault((round(x0, 2), round(x1, 2), round(y0, 2)) if sx > sz else (round(z0, 2), round(z1, 2), round(y0, 2), 'x'), []).append(b); continue
        model = {'carrust': 'fo_road', 'glassdark': 'fo_road', 'chrome': 'fo_road', 'dirtroad': 'fo_ground',
                 'towerwood': 'fo_tower', 'cabinroof': 'fo_cabin', 'cabinroof2': 'fo_cabin', 'stonebase': 'fo_cabin',
                 'shedmetal': 'fo_yard', 'roofg': 'fo_yard', 'generator': 'fo_yard', 'concrete': 'fo_yard', 'gravel': 'fo_ground',
                 'boatwood': 'fo_dock', 'canoe': 'fo_dock'}.get(mat, 'fo_props')
        if mat == 'dirtroad':
            B('fo_ground', C['dirtroad'], x0, y0 - 0.4, z0, x1, y1, z1, bev=0.0, flat=True); continue
        if mat == 'gravel':
            B('fo_ground', C['gravel'], x0, y0 - 0.3, z0, x1, y1 + 0.02, z1, bev=0.0, flat=True); continue
        if mat in ('cabinroof', 'cabinroof2'):
            ROOFS.append(b); continue
        if mat == 'carrust':
            B(model, col, *b, bev=min(0.7, min(sx, sy, sz) * 0.4)); continue
        if mat in ('crate', 'cooler'):
            # (critic r1 3: "featureless green slabs"; 6: "a teal box with a separate white lid slab") ONE case: a lid seam let in
            # round it, end handles and two latches
            yl = y0 + sy * 0.72
            # a raised lid band round it, fused with the body (grooves cut at the four corners threw a vertex: FUSE STRAY)
            fz(model, col, [fb(*b), fb(x0 - 0.05, yl - 0.08, z0 - 0.05, x1 + 0.05, yl + 0.08, z1 + 0.05)], bevel=min(0.12, min(sx, sy, sz) * 0.25), segs=1)
            along_x = sx >= sz
            hw = []
            for e in ((x0, x1) if along_x else (z0, z1)):
                if along_x: hw.append(fb(e - 0.12 if e == x1 else e - 0.12, yl - 0.35, cz - 0.4, e + 0.12, yl - 0.15, cz + 0.4))
                else: hw.append(fb(cx - 0.4, yl - 0.35, e - 0.12, cx + 0.4, yl - 0.15, e + 0.12))
            for f in (0.3, 0.7):
                if along_x: hw.append(fb(x0 + sx * f - 0.12, yl - 0.25, z0 - 0.08, x0 + sx * f + 0.12, yl + 0.2, z0 + 0.02))
                else: hw.append(fb(x0 - 0.08, yl - 0.25, z0 + sz * f - 0.12, x0 + 0.02, yl + 0.2, z0 + sz * f + 0.12))
            fall(model, '3a3c3e', hw); continue
        if mat == 'shedmetal' and max(sx, sz) > 3.0 and sy > 2.0:
            # (critic r1 4: "a plain grey box") corrugated sheet: ribs let into its long faces
            along_x = sx >= sz
            cuts = []
            u = (x0 if along_x else z0) + 0.5
            while u < (x1 if along_x else z1) - 0.4:
                if along_x: cuts += [fb(u - 0.08, y0 + 0.2, z0 - 1, u + 0.08, y1 - 0.2, z0 + 0.06), fb(u - 0.08, y0 + 0.2, z1 - 0.06, u + 0.08, y1 - 0.2, z1 + 1)]
                else: cuts += [fb(x0 - 1, y0 + 0.2, u - 0.08, x0 + 0.06, y1 - 0.2, u + 0.08), fb(x1 - 0.06, y0 + 0.2, u - 0.08, x1 + 1, y1 - 0.2, u + 0.08)]
                u += 0.7
            fcarve(model, col, [fb(*b)], cuts, bevel=0.08, segs=1, cut_bevel=0.02); continue
        if mat == 'stonebase' and sy > 6.0:
            # (critic r1 6: "the chimney is a plain grey box with no stones or cap") stones in staggered courses over a dark
            # mortar core (laid, no boolean: a carve with every joint tore), a corbelled cap
            B(model, '55524d', x0 + 0.06, y0, z0 + 0.06, x1 - 0.06, y1 - 0.6, z1 - 0.06, bev=0.0, flat=True)
            stones = []
            yy, k_ = y0, 0
            while yy < y1 - 0.7:
                y2 = min(yy + 1.0, y1 - 0.7)
                for (fa, fb_, ca, cb, ax) in ((x0, x1, z0, z0 + 0.5, 'x'), (x0, x1, z1 - 0.5, z1, 'x'), (z0 + 0.5, z1 - 0.5, x0, x0 + 0.5, 'z'), (z0 + 0.5, z1 - 0.5, x1 - 0.5, x1, 'z')):
                    u = fa + (0.0 if k_ % 2 else 0.7)
                    first = True
                    while u < fb_ - 0.05:
                        u2 = min(fb_, u + (0.7 if first and k_ % 2 == 0 else 1.4))
                        first = False
                        if ax == 'x': stones.append(fb(max(fa, u) + 0.05, yy + 0.05, ca, u2 - 0.05, y2 - 0.05, cb))
                        else: stones.append(fb(ca, yy + 0.05, max(fa, u) + 0.05, cb, y2 - 0.05, u2 - 0.05))
                        u = u2
                yy = y2; k_ += 1
            fall(model, col, stones)
            fz(model, '7d7972', [fb(x0 - 0.3, y1 - 0.7, z0 - 0.3, x1 + 0.3, y1, z1 + 0.3)], bevel=0.1, segs=1); continue
        if mat == 'planks' and sy < 0.9 and sx * sz > 20:                   # floors and decks: boards
            along_x = sx >= sz
            n = max(1, int((sz if along_x else sx) / 1.6))
            for k in range(n):
                if along_x: B(model, PLANK if k % 2 else PLANK2, x0, y0, z0 + k * sz / n + 0.05, x1, y1, z0 + (k + 1) * sz / n - 0.05, bev=0.08, segs=1)
                else: B(model, PLANK if k % 2 else PLANK2, x0 + k * sx / n + 0.05, y0, z0, x0 + (k + 1) * sx / n - 0.05, y1, z1, bev=0.08, segs=1)
            continue
        B(model, col, *b, bev=min(0.3, min(sx, sy, sz) * 0.35), segs=1)
    rocks(rocks_in)
    for key, st in FLIGHTS.items():
        # (critic r1 4: "the stair flights are stacks of plank blocks, like books on a shelf") ONE stepped body under thin
        # treads with a nosing, set in and dark (the space under a stair), and a sloped stringer board each side
        along = 'z' if len(key) == 3 else 'x'
        ax_ = along == 'x'
        c0_ = min((b[2] if ax_ else b[0]) for b in st); c1_ = max((b[5] if ax_ else b[3]) for b in st)
        # (critic r2 7: "each flight's solid body hangs under the landings as a dark triangle or box": no body; an open
        # stair, treads between the two stringers)
        for b in st:
            B('fo_tower', C['towerwood'], b[0] - (0.08 if ax_ else 0.0), b[4] - 0.3, b[2] - (0.0 if ax_ else 0.08), b[3] + (0.08 if ax_ else 0.0), b[4], b[5] + (0.0 if ax_ else 0.08), bev=0.06, segs=1)
        us = [((b[0] + b[3]) / 2 if ax_ else (b[2] + b[5]) / 2, b[4]) for b in st]
        mu = sum(u for u, _ in us) / len(us); my = sum(y for _, y in us) / len(us)
        sl = sum((u - mu) * (y - my) for u, y in us) / max(1e-6, sum((u - mu) ** 2 for u, _ in us))
        fit = lambda u: my + sl * (u - mu)
        ua = min((b[0] if ax_ else b[2]) for b in st); ub = max((b[3] if ax_ else b[5]) for b in st)
        u_bot, u_top = (ua, ub) if sl > 0 else (ub, ua)
        yg = st[0][1]
        pts = [(u_bot, yg), (u_bot, fit(u_bot) + 0.35), (u_top, fit(u_top) + 0.35), (u_top, max(yg, fit(u_top) - 1.4))]
        if fit(u_top) - 1.4 > yg + 0.2: pts.append((mu + (yg + 1.4 - my) / sl, yg))
        for (f0, f1) in ((c0_ - 0.05, c0_ + 0.3), (c1_ - 0.3, c1_ + 0.05)):
            fz('fo_tower', C['towerwood'], [OP.prism_z(pts, f0, f1) if ax_ else OP.prism_x(pts, f0, f1)], bevel=0.05, segs=1)
        # (where it runs, for the frame's rails: along x?, its along range, its cross range, its slope line)
        FOOT.append((ax_, ua, ub, c0_ - 0.1, c1_ + 0.1, mu, my, sl))
    # (the Forest critic r3 3: "the frame's horizontal rails run straight through the stair stringers") each rail stops
    # at the flights it crosses
    for b in TW_RAILS:
        x0, y0, z0, x1, y1, z1 = b
        along_x = (x1 - x0) >= (z1 - z0)
        segs_ = [(x0, x1) if along_x else (z0, z1)]
        cr0, cr1 = (z0, z1) if along_x else (x0, x1)              # (the rail's cross range)
        for (fax, ua, ub, fc0, fc1, mu, my, sl) in FOOT:
            fit = lambda u: my + sl * (u - mu)
            if fax == along_x:                                   # alongside: cut where a stringer's height meets the rail
                if cr1 < fc0 or cr0 > fc1 or abs(sl) < 1e-6: continue
                ua_, ub_ = mu + (y0 - 0.45 - my) / sl, mu + (y1 + 1.5 - my) / sl
                c0, c1 = max(ua, min(ua_, ub_)), min(ub, max(ua_, ub_))
                if c1 <= c0: continue
            else:                                                # across: cut the flight's width if the stair is at its height
                um = (cr0 + cr1) / 2
                if not (ua - 0.2 <= um <= ub + 0.2): continue
                if y1 < fit(um) - 1.6 or y0 > fit(um) + 0.5: continue
                c0, c1 = fc0, fc1
            nxt = []
            for (a, b_) in segs_:
                if b_ <= c0 or a >= c1: nxt.append((a, b_)); continue
                if a < c0 - 0.3: nxt.append((a, c0))
                if b_ > c1 + 0.3: nxt.append((c1, b_))
            segs_ = nxt
        for (a, b_) in segs_:
            if along_x: B('fo_tower', C['towerwood'], a, y0, z0, b_, y1, z1, bev=min(0.3, min(y1 - y0, z1 - z0) * 0.35), segs=1)
            else: B('fo_tower', C['towerwood'], x0, y0, a, x1, y1, b_, bev=min(0.3, min(y1 - y0, x1 - x0) * 0.35), segs=1)
    groups_ = []
    for b in ROOFS:                        # (one roof per building: the cabin's and the tower's are apart)
        g = next((g for g in groups_ if any(o[0] - 1 < b[3] and b[0] - 1 < o[3] and o[2] - 1 < b[5] and b[2] - 1 < o[5] for o in g)), None)
        if g is None: groups_.append([b])
        else: g.append(b)
    for G_ in groups_:
        # (critic r1 6: "the roof is four flat dark slabs stacked in steps") ONE gable roof through the steps' outer top corners
        rx0 = min(b[0] for b in G_); rx1 = max(b[3] for b in G_); rz0 = min(b[2] for b in G_); rz1 = max(b[5] for b in G_)
        ry0 = min(b[1] for b in G_); ry1 = max(b[4] for b in G_)
        along_x = (rx1 - rx0) >= (rz1 - rz0)
        c0, c1 = (rz0, rz1) if along_x else (rx0, rx1)
        cm = (c0 + c1) / 2
        o = 0.6
        prof = [(c0 - o, ry0 - 0.35), (c0 - o, ry0 + 0.1), (cm, ry1 + 0.25), (c1 + o, ry0 + 0.1), (c1 + o, ry0 - 0.35), (cm, ry1 - 0.35)]
        if along_x: fz('fo_cabin', ROOF, [OP.prism_x([(c, y) for (c, y) in prof], rx0 - o, rx1 + o)], bevel=0.08, segs=1)
        else: fz('fo_cabin', ROOF, [OP.prism_z([(c, y) for (c, y) in prof], rz0 - o, rz1 + o)], bevel=0.08, segs=1)
    # the tents: an A-frame over each one's stepped boxes, a dark door flap at its end (the flap's box is dressed above)
    for mat, bs in tents.items():
        x0 = min(b[0] for b in bs); x1 = max(b[3] for b in bs); z0 = min(b[2] for b in bs); z1 = max(b[5] for b in bs)
        y0 = min(b[1] for b in bs); y1 = max(b[4] for b in bs)
        tent_canvas('fo_camp', C[mat], x0, x1, z0, z1, y0, y1, (x1 - x0) >= (z1 - z0))
        # (critic r1 4: "plain trapezoid prisms with no door, poles, guy lines") a pole at each end, a guy line from each pole's
        # top to a stake, a dark door panel on the front end
        along_x = (x1 - x0) >= (z1 - z0)
        mid = (z0 + z1) / 2 if along_x else (x0 + x1) / 2
        for e, sg in (((x0, -1), (x1, 1)) if along_x else ((z0, -1), (z1, 1))):
            top = (e + sg * 0.15, y1 + 0.55, mid) if along_x else (mid, y1 + 0.55, e + sg * 0.15)
            base = (top[0], y0, top[2])
            bar('fo_camp', '3b3a36', base, top, t=0.16)
            stake = (e + sg * 2.4, y0 + 0.05, mid) if along_x else (mid, y0 + 0.05, e + sg * 2.4)
            bar('fo_camp', 'cfc8b6', top, stake, t=0.06)
        if along_x:
            dpts = [(-(mid - 1.0), y0 + 0.02), (-mid, y0 + (y1 - y0) * 0.72), (-(mid + 1.0), y0 + 0.02)]
            plate('fo_camp', '2c2a27', dpts, 0.06, Tr(x1 + 0.02, 0, 0) @ Ry(math.pi / 2), bev=0.0)
        else:
            dpts = [(mid - 1.0, y0 + 0.02), (mid, y0 + (y1 - y0) * 0.72), (mid + 1.0, y0 + 0.02)]
            plate('fo_camp', '2c2a27', dpts, 0.06, Tr(0, 0, z1 + 0.02), bev=0.0)

def shade(h, k):
    return ''.join('%02x' % max(0, min(255, int(int(h[i:i + 2], 16) * k))) for i in (0, 2, 4))

def tent_canvas(m, col, x0, x1, z0, z1, y0, y1, along_x):
    """(4 Dec 2026, the Forest critic r2 9: "a flat orange board between two sticks: one smooth slab, no ridge sag or
    seams") the canvas as one piece: its ridge sagging between the poles, each slope a little hollow, a darker hem along
    the foot, seams over it in thirds and a piping strip along the ridge"""
    a0, a1 = (x0, x1) if along_x else (z0, z1)
    c0, c1 = ((z0, z1) if along_x else (x0, x1))
    c0, c1 = c0 - 0.3, c1 + 0.3
    cm = (c0 + c1) / 2
    top = y1 + 0.3
    P = (lambda u, c, y: Vector((u, y, c))) if along_x else (lambda u, c, y: Vector((c, y, u)))
    N = 12
    def section(u):
        t = (u - a0) / (a1 - a0)
        ry = top - 0.38 * math.sin(math.pi * t)
        hollow = 0.16 * math.sin(math.pi * t) + 0.05
        ml = ((c0 + cm) / 2 + hollow * 0.6, (y0 + ry) / 2 - hollow)
        mr = ((c1 + cm) / 2 - hollow * 0.6, (y0 + ry) / 2 - hollow)
        return [(c0, y0), ml, (cm, ry), mr, (c1, y0)]
    bm = bmesh.new()
    rings = []
    for k in range(N + 1):
        u = a0 + (a1 - a0) * k / N
        rings.append([bm.verts.new(P(u, c, y)) for (c, y) in section(u)])
    for k in range(N):
        A_, B_ = rings[k], rings[k + 1]
        for i in range(5):
            j = (i + 1) % 5
            bm.faces.new((A_[i], A_[j], B_[j], B_[i]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K.put(m, 'plastic', col, bm)
    dk = shade(col, 0.72)
    def on(u, c, y, out):
        return P(u, c, y) + out
    for f in (1 / 3, 2 / 3):
        u = a0 + (a1 - a0) * f
        sec = section(u)
        for (i, j, sg) in ((0, 1, -1), (1, 2, -1), (2, 3, 1), (3, 4, 1)):
            o = (P(0, sg * 0.04, 0.03) - P(0, 0, 0))
            bar(m, dk, tuple(P(u, *sec[i]) + o), tuple(P(u, *sec[j]) + o), t=0.09)
    for k in range(N):
        ua, ub = a0 + (a1 - a0) * k / N, a0 + (a1 - a0) * (k + 1) / N
        ra, rb = section(ua)[2], section(ub)[2]
        bar(m, dk, tuple(P(ua, ra[0], ra[1] + 0.03)), tuple(P(ub, rb[0], rb[1] + 0.03)), t=0.1)
    for c in (c0, c1):
        sg = -1 if c == c0 else 1
        bar(m, dk, tuple(P(a0, c + sg * 0.02, y0 + 0.12)), tuple(P(a1, c + sg * 0.02, y0 + 0.12)), t=0.2)

# ================================================================ set pieces the boxes don't carry
CAB = (L.lx(-50), L.lz(-24))
def cabin_extras():
    m = 'fo_cabin'
    cx, cz = CAB
    F = 0.35 * S
    # window and door frames (the web's openings), white-grey boards proud of the logs both sides
    def frame_x(zf, a0, a1, y0, y1, sill=True):
        for zz in (zf - 0.95, zf + 0.95):
            for (u0, u1, v0, v1) in ((a0 - 0.35, a1 + 0.35, y1, y1 + 0.35), (a0 - 0.35, a0, y0, y1), (a1, a1 + 0.35, y0, y1)) + (((a0 - 0.45, a1 + 0.45, y0 - 0.3, y0),) if sill else ()):
                B(m, '9a8a75', cx + u0, v0, zz - 0.18, cx + u1, v1, zz + 0.18, bev=0.06)
    def frame_z(xf, a0, a1, y0, y1):
        for xx in (xf - 0.95, xf + 0.95):
            for (u0, u1, v0, v1) in ((a0 - 0.35, a1 + 0.35, y1, y1 + 0.35), (a0 - 0.35, a0, y0, y1), (a1, a1 + 0.35, y0, y1), (a0 - 0.45, a1 + 0.45, y0 - 0.3, y0)):
                B(m, '9a8a75', xx - 0.18, v0, cz + u0, xx + 0.18, v1, cz + u1, bev=0.06)
    hd, hw = 4.5 * S, 6.5 * S
    frame_x(cz + hd, 0, 2.0 * S, F, F + 2.3 * S, sill=False)
    for (a0, a1) in ((-4.6, -3.0), (2.8, 4.4)): frame_x(cz + hd, a0 * S, a1 * S, F + 1.0 * S, F + 2.1 * S)
    frame_x(cz - hd, 3.0 * S, 5.0 * S, F, F + 2.3 * S, sill=False)
    frame_x(cz - hd, -3.6 * S, -2.2 * S, F + 1.0 * S, F + 2.1 * S)
    frame_z(cx - hw, -0.8 * S, 0.8 * S, F + 1.0 * S, F + 2.1 * S)
    frame_z(cx + hw, 1.4 * S, 2.6 * S, F + 1.0 * S, F + 2.1 * S)
    # a lamp on the table, a warm light inside each room, the porch light by the door
    B('fo_glow', WARM, cx + 2.4 * S - 0.35, F + 0.85 * S, cz - 0.1 * S - 0.35, cx + 2.4 * S + 0.35, F + 0.85 * S + 1.1, cz - 0.1 * S + 0.35, bev=0.15, kind='neon')
    light('point', cx + 2.4 * S, F + 0.85 * S + 1.6, cz - 0.1 * S, (0, -1, 0), 1.1, 24, 0, 'ffc98a')
    light('point', cx - 4.5 * S, F + 2.2 * S, cz - 1.5 * S, (0, -1, 0), 0.5, 16, 0, 'ffc98a')
    B('fo_glow', WARM, cx + 2.6 * S, F + 2.0 * S, cz + hd + 1.1, cx + 2.6 * S + 0.7, F + 2.0 * S + 0.9, cz + hd + 1.6, bev=0.12, kind='neon')
    light('point', cx + 2.6 * S + 0.35, F + 2.0 * S + 0.4, cz + hd + 2.6, (0, -1, 0), 0.8, 18, 0, 'ffcf96')

def camp_extras():
    cx, cz = L.lx(-30), L.lz(30)
    # charcoal from the dead fire (the web's), the lantern's light. (4 Dec 2026, the Forest critic r2 11: "pebbles and a
    # black slab") an ash bed in the ring and the charred logs leaning in to the middle, their ends burnt pale
    ch = [b for b in D['deco'] if b['mat'] == 'charcoal']
    if ch:
        fx = sum(L.lx((b['min'][0] + b['max'][0]) / 2) for b in ch) / len(ch)
        fzz = sum(L.lz((b['min'][2] + b['max'][2]) / 2) for b in ch) / len(ch)
        fy = min(b['min'][1] for b in ch) * S
        fz('fo_camp', '6d6a64', [flathe([(0.0, -0.1), (1.7, -0.1), (1.55, 0.12), (0.6, 0.2), (0.0, 0.18)], fx, fy, fzz, segs=14)], bevel=0.0)
        n_ = max(4, len(ch) + 2)
        for k in range(n_):
            a = 2 * math.pi * k / n_ + 0.3
            p0 = (fx + math.cos(a) * 1.5, fy + 0.22, fzz + math.sin(a) * 1.5)
            p1 = (fx + math.cos(a) * 0.22, fy + 1.75, fzz + math.sin(a) * 0.22)     # (r3: "lie flat in a star": lean in)
            bar('fo_camp', '3e3b38', p0, p1, t=0.42)
            bar('fo_camp', '8a8680', p1, (fx + math.cos(a) * 0.1, fy + 1.9, fzz + math.sin(a) * 0.1), t=0.3)
    light('point', L.lx(-33), 2.0 * S, L.lz(33.4), (0, -1, 0), 0.9, 24, 0, 'ffc27a')

def tower_extras():
    tx, tz = L.lx(24), L.lz(-50)
    B('fo_glow', WARM, tx + 1.5 * S - 0.3, L.TOWER_FLOOR + 2.4, tz - 0.3, tx + 1.5 * S + 0.3, L.TOWER_FLOOR + 3.2, tz + 0.3, bev=0.1, kind='neon')
    light('point', tx + 1.5 * S, L.TOWER_FLOOR + 4.5, tz, (0, -1, 0), 0.7, 20, 0, 'ffc98a')

def mast_extras():
    # the red beacons (their boxes are dressed as neon): a red light at each
    for (b, mat, w) in L.KEPT:
        if mat == 'mastlight':
            cx, cy, cz = (b[0] + b[3]) / 2, (b[1] + b[4]) / 2, (b[2] + b[5]) / 2
            light('point', cx, cy, cz, (0, -1, 0), 1.0 if cy > 100 else 0.7, 26, 0, 'ff5a46')
    # a lamp in the radio shed
    sx, sz = L.lx(47), L.lz(3)
    light('point', sx, 2.4 * S, sz, (0, -1, 0), 0.5, 14, 0, 'e6ecff')

WIRES = []
def road_extras():
    # the car's hazards blink orange (their boxes are neon): a soft light front and back
    car = (L.lx(-8), L.lz(56.2))
    for dx in (-2.4, 2.4):
        light('point', car[0] + dx * S, 0.75 * S, car[1], (0, -1, 0), 0.5, 12, 0, 'ffa448')
    # the power line: wires between the poles (the web's two wires, only over the crop and a little past)
    for b in D['deco']:
        if b['mat'] != 'tire' or b['min'][1] < 5: continue
        y = (b['min'][1] + b['max'][1]) / 2 * S
        z = (b['min'][2] + b['max'][2]) / 2 * S + L.OFFZ
        x0, x1 = max(L.lx(b['min'][0]), -420.0), L.lx(b['max'][0])
        bar('fo_road', '3b3c3f', (x0, y, z), (x1, y, z), t=0.18)
        WIRES.append((y, z, x0, x1))
    # (4 Dec 2026, the Forest critic r2 12: "no crossarm") on each pole under the wires: a crossarm, two braces, an
    # insulator under each wire
    for (b, mat, w) in L.KEPT:
        if mat != 'deadbark': continue
        sx, sy, sz = b[3] - b[0], b[4] - b[1], b[5] - b[2]
        if not (sy > 8 and sy > 2.5 * max(sx, sz)): continue
        px, pz = (b[0] + b[3]) / 2, (b[2] + b[5]) / 2
        ws = [wr for wr in WIRES if wr[2] - 3 <= px <= wr[3] + 3 and abs(wr[1] - pz) < 6]
        if not ws: continue
        ya = min(wr[0] for wr in ws) - 0.5
        za = min(min(wr[1] for wr in ws) - 0.9, pz - 1.4); zb = max(max(wr[1] for wr in ws) + 0.9, pz + 1.4)
        B('fo_road', '6e5c4b', px - 0.26, ya - 0.5, za, px + 0.26, ya, zb, bev=0.08, segs=1)
        for zz in (za + 0.5, zb - 0.5):
            bar('fo_road', '6e5c4b', (px, ya - 2.0, pz), (px, ya - 0.45, zz), t=0.18)
        for wr in ws:
            fz('fo_road', 'a7aca4', [flathe([(0.0, 0.0), (0.18, 0.0), (0.18, 0.12), (0.26, 0.16), (0.26, 0.24), (0.14, 0.3), (0.14, wr[0] - ya - 0.05), (0.0, wr[0] - ya)], px, ya, wr[1], segs=8)], bevel=0.0)

def broken_car():
    """the broken-down car on the road: the web game's own sedan (public/models/p_car_sedan.glb, every face one flat
    colour sampled from its textures, the plates blank: vehicle_port) laid over the web car's boxes the way they tell
    it: the bonnet stood up (web box 1415), the rear door on the road's south side swung open (1417, hinged at the
    B-pillar), the front tyre on the north side flat (1413), the hazards blinking (its indicators are neon ffa448, the
    colour ForestLife's blinker finds). The boxes stay the collision; the engine block (1416) keeps its own dressing.
    Inside, where the open door and the bonnet let you look: a dark cabin with seats, a dark engine bay."""
    import vehicle_port as VP
    # (round 2, the critics: the rust-brown car sank into the brown road at night; an aged off-white reads, quietly)
    DARK_IN, SEAT, BODY = '3e4045', '595e67', 'b5afa3'
    tris = VP.port('p_car_sedan', VP.CAR_RULES(body=BODY, ind='ffa448', ind_kind='neon'))
    # (the sedan's own frame, studs, front +Z: the windscreen's foot at z 3.91, y 2.72; the B-pillar's back edge at z
    # 0.05; the body's sides at x +-2.74; the wheels' centres at z 4.27 and -3.98)
    ZH, YH = 3.91, 2.72
    for (p, n) in (((0, 0, ZH), (0, 0, 1)), ((2.35, 0, 0), (1, 0, 0)), ((-2.35, 0, 0), (1, 0, 0)),
                   ((0, 0, 0.05), (0, 0, 1)), ((0, 0, -2.55), (0, 0, 1)), ((0, 0.85, 0), (0, 1, 0))):
        tris = VP.clip(tris, p, n)
    def is_hood(t):
        c = VP.centre(t)
        return t['mat'] == 'tint' and c.z > ZH and abs(c.x) < 2.35 and t['n'].y > 0.3 and c.y > 2.3
    def is_door(t):
        c = VP.centre(t)
        return c.x < -1.8 and t['n'].x < -0.45 and -2.55 < c.z < 0.05 and c.y > 0.85 and t['obj'] not in ('wheel_rr', 'wheel_fr')
    hood, tris = VP.split(tris, is_hood)
    door, tris = VP.split(tris, is_door)
    hood = VP.hinge(VP.thicken(hood, 0.12), (0, YH, ZH), (1, 0, 0), -math.radians(86))
    door = VP.hinge(VP.thicken(door, 0.15, look=('plastic', '4a4d52')), (-2.74, 0, 0.05), (0, 1, 0), math.radians(88))
    # the flat tyre: squashed onto the road, a little wider
    fl, tris = VP.split(tris, lambda t: t['obj'] == 'wheel_fl')
    fl = VP.transform(fl, Matrix.Translation((2.38, 0, 0)) @ Matrix.Diagonal((1.1, 0.74, 1.0, 1)) @ Matrix.Translation((-2.38, 0, 0)))
    # where the openings let you look in, the shell gets a dark inner skin (Roblox draws only a face's front, so a bare
    # shell would show the road through the car), with a rim round the cut edges; floors and seats inside
    def near(t):
        c = VP.centre(t)
        return t['obj'] == 'shell' and abs(c.x) < 2.76 and -2.75 < c.z < 7.3 and c.y > 0.6
    inside, tris = VP.split(tris, near)
    inside = VP.thicken(inside, 0.08, look=('plastic', DARK_IN))
    room = (VP.box(-2.6, 0.7, -2.6, 2.6, 1.0, 3.4, ('plastic', DARK_IN))                # the cabin floor
            + VP.box(-2.4, 0.95, ZH - 0.1, 2.4, 1.2, 6.7, ('plastic', DARK_IN))         # the engine bay's floor
            + VP.box(-2.2, 1.0, -2.4, 2.2, 1.95, -0.7, ('plastic', SEAT))              # the back seat
            + VP.box(-2.2, 1.95, -2.45, 2.2, 3.3, -1.95, ('plastic', SEAT))
            + VP.box(-2.05, 1.0, 0.35, -0.35, 3.35, 1.0, ('plastic', SEAT))            # the front seats' backs
            + VP.box(0.35, 1.0, 0.35, 2.05, 3.35, 1.0, ('plastic', SEAT)))
    car = tris + inside + hood + door + fl + room
    # onto the web car's body box (x -10.3..-5.7, z 55.25..57.15 m), front +X: a touch wider and taller than the
    # sedan (the box car was), the wheels on the road
    cx, cz = L.lx(-8.0), L.lz(56.2)
    M = Tr(cx, 0.0, cz) @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Diagonal((5.7 / 5.48, 1.08, 13.8 / 14.3, 1))
    n = VP.place('fo_road', car, M)
    print('BROKEN CAR: the web sedan, %d triangles' % n)

CAR_SCALE = 1.0          # (uniform, on every axis: the bake at its own size)

def detail_car():
    """the detailed bake (tools/roblox/car_detail.py -- <dir> forestcar: forestcar.glb + 4 maps) laid on the web car's spot the
    way broken_car() lays the web sedan: centred on its own body (the fenders across, the bumpers along: the open door and
    the stood-up bonnet stay out of the sums), front +X, onto the same 5.7 x 13.8 footprint, 1.08 tall. Three pieces in
    fo_road: the body (colour key CAR_BODY, the bake's UVs; WebArena's surfaces give it the maps), the glass (Glass),
    the indicators (Neon ffa448, for ForestLife's blinker). (3 Dec 2026, the owner's rule: never squash or stretch one
    axis. The fit was 1.025 across, 1.08 up, 0.966 along; the bake now keeps its own size and proportions, CAR_SCALE on
    every axis: about 5.56 wide and 14.3 long on the 5.7 x 13.8 spot.)"""
    import rbxglb
    if not os.path.exists(FORESTCAR):
        raise SystemExit('no %s: build it first: blender -b --factory-startup -P tools/roblox/car_detail.py -- <dir> forestcar' % FORESTCAR)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=FORESTCAR)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = {o.name.split('.')[0]: o for o in new if o.type == 'MESH'}
    for o in new:
        if o.type != 'MESH': bpy.data.objects.remove(o, do_unlink=True)
    Pi = K.P.inverted()
    back = K.P @ Matrix.Rotation(-rbxglb.PRE_TURN, 4, 'Y') @ Pi        # (undo the export's turn: about Roblox's up)
    for o in meshes.values():
        o.parent = None
        o.data.transform(back @ o.matrix_world); o.matrix_world = Matrix.Identity(4)
    body = meshes['body']
    pts = [Pi @ v.co for v in body.data.vertices]                    # (Roblox axes, the car's own frame)
    side = [p.x for p in pts if 3.0 < p.z < 6.5 and 1.6 < p.y < 2.6]  # (the front wings, above the wheels)
    cx0, cz0 = (min(side) + max(side)) / 2, (min(p.z for p in pts) + max(p.z for p in pts)) / 2
    wid, ln = max(side) - min(side), max(p.z for p in pts) - min(p.z for p in pts)
    cx, cz = L.lx(-8.0), L.lz(56.2)
    s = CAR_SCALE
    Mr = Tr(cx, 0.0, cz) @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Diagonal((s, s, s, 1)) @ Tr(-cx0, 0.0, -cz0)
    W_ = K.P @ Mr @ Pi
    names = {'body': 'fo_road90__plastic_' + CAR_BODY, 'glass': 'fo_road91__glass_2b3236', 'ind_neon_ffa448': 'fo_road92__neon_ffa448'}
    out = []
    for k, o in meshes.items():
        if k not in names: bpy.data.objects.remove(o, do_unlink=True); continue
        o.data.transform(W_)
        o.name = o.data.name = names[k]
        kind, h = names[k].split('__')[1].split('_')
        mt = bpy.data.materials.new(names[k]); mt.use_nodes = True                     # (plain, like every kit piece: no images in
        rgb = [rbxglb.lin(c) for c in rbxglb.hex_rgb(h)]                               # the kit; the maps come from `surfaces`)
        mt.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (rgb[0], rgb[1], rgb[2], 1)
        o.data.materials.clear(); o.data.materials.append(mt)
        out.append(o)
    lo = [min((Pi @ (o.matrix_world @ v.co))[i] for o in out for v in o.data.vertices) for i in range(3)]
    hi = [max((Pi @ (o.matrix_world @ v.co))[i] for o in out for v in o.data.vertices) for i in range(3)]
    r = CAR_REGION
    print('BROKEN CAR: the detailed bake (body %.2f wide, %.2f long), placed x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f; region x %.1f..%.1f z %.1f..%.1f'
          % (wid, ln, lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], r[0], r[3], r[2], r[5]))
    return out

def toy_car():
    """the broken-down car in Rivals' language (28 Nov 2026, main: "bring the Forest wreck up to the same stylised
    language too, if two critics prefer it"): toy_cars.saloon_wreck, built at its size (5.5 x 13.8 studs, about 4.4
    tall) on the web car's body box, front +X, the wheels on the road; the same story: the bonnet up over an open bay,
    the rear door on the road's south side open, the north front tyre flat, the hazards Neon ffa448 for ForestLife"""
    import toy_cars as TC
    cx, cz = L.lx(-8.0), L.lz(56.2)
    TC.saloon_wreck(Tr(cx, 0.0, cz) @ Matrix.Rotation(math.pi / 2, 4, 'Y'), model='fo_road')
    print('BROKEN CAR: the toy saloon')

def dock_extras():
    # posts down to the lake bed (their boxes stop just under the water), a lamp on a post at the dock's end
    for (b, mat, w) in L.KEPT:
        if mat == 'logside' and b[0] > L.SHORE - 15 and b[1] < 0 and (b[4] - b[1]) < 6:
            cx, cz = (b[0] + b[3]) / 2, (b[2] + b[5]) / 2
            bed = -14.0 if cx > L.SHORE + 42 else (-4.5 if cx > L.SHORE + 27 else -1.5)
            cyl('fo_dock', LOG, cx, bed, cz, max(0.6, (b[3] - b[0]) / 2 * 1.1), b[1] - bed + 0.2, segs=10, bev=0.0)   # (critic r2 13: "spindly posts")
    for (b, mat, w) in L.KEPT:
        # (critic r2 13: "a thin deck") a stringer beam under each long edge of the deck's boards
        if mat == 'planks' and b[0] > L.SHORE - 15 and (b[4] - b[1]) < 0.9 and (b[3] - b[0]) * (b[5] - b[2]) > 20:
            along_x = (b[3] - b[0]) >= (b[5] - b[2])
            for e in ((b[2], b[5]) if along_x else (b[0], b[3])):
                if along_x: B('fo_dock', '5e4a38', b[0], b[1] - 0.7, e - 0.3, b[3], b[1] - 0.02, e + 0.3, bev=0.08, segs=1)
                else: B('fo_dock', '5e4a38', e - 0.3, b[1] - 0.7, b[2], e + 0.3, b[1] - 0.02, b[5], bev=0.08, segs=1)
    x, z = L.lx(72 + 17.6), L.lz(-30.9)
    cyl('fo_dock', LOG, x, 0.9, z, 0.3, 7.0, segs=8, bev=0.05)
    B('fo_dock', '4a4b4d', x - 0.55, 7.6, z - 0.55, x + 0.55, 8.0, z + 0.55, bev=0.1)
    B('fo_glow', WARM, x - 0.42, 6.6, z - 0.42, x + 0.42, 7.6, z + 0.42, bev=0.12, kind='neon')
    light('point', x, 6.8, z, (0, -1, 0), 0.8, 22, 0, 'ffc98a')

# ================================================================ the edge: a rail fence on the crop's line, a thicket past it
def edge():
    X, Z, SH = L.X_EDGE, L.Z_EDGE, L.SHORE
    road = (L.lz(52) - 3, L.lz(60) + 3)
    runs = [((-X, -Z), (SH - 4, -Z)), ((-X, Z), (SH - 4, Z)), ((-X, -Z), (-X, Z))]
    m = 'fo_edge'
    for (a, b) in runs:
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        n = max(1, int(ln / 12))
        for k in range(n + 1):
            t = k / n
            x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            if a[0] == b[0] and road[0] < z < road[1]: continue
            cyl(m, '6f5c4a', x, -0.5, z, 0.45, 5.0, segs=6, bev=0.0)
        for yy in (2.0, 3.8):
            # the rails, broken at the road (its gate)
            if a[0] == b[0]:
                for (z0, z1) in ((a[1], road[0]), (road[1], b[1])):
                    bar(m, '7a6450', (a[0], yy, z0), (a[0], yy, z1), t=0.42)
            else:
                bar(m, '7a6450', (a[0], yy, a[1]), (b[0], yy, b[1]), t=0.42)
        # the thicket: low bushes just past the line
        k = 0.0
        while k < ln:
            t = k / ln
            x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            ox = -1 if a[0] == b[0] else 0
            oz = 0 if a[0] == b[0] else (1 if z > 0 else -1)
            d = 4.0 + rnd.random() * 5
            if not (a[0] == b[0] and road[0] - 4 < z < road[1] + 4):
                OP.leaf_bush_light(m, x + ox * d, 1.2, z + oz * d, 3.6 + rnd.random() * 1.6, seed=int(abs(x) * 3 + abs(z) * 5 + k), n=22, ry=0.6, segs=7)
            k += 8.0 + rnd.random() * 4
    # the road's gate at the west edge: two posts, a timber bar and a brace across the road
    gx = -X
    for zz in (road[0], road[1]):
        cyl(m, '6f5c4a', gx, -0.5, zz, 0.7, 6.0, segs=8, bev=0.1)
    bar(m, '8a7056', (gx, 3.6, road[0]), (gx, 3.6, road[1]), t=0.8)
    bar(m, '8a7056', (gx, 1.2, road[0] + 1), (gx, 3.4, road[1] - 1), t=0.5)
    bar(m, '8a7056', (gx, 1.2, road[0] + 1), (gx, 1.2, road[1] - 1), t=0.5)

# ================================================================ build
bpy.ops.wm.read_factory_settings(use_empty=True)
ground(); lake(); trees(); undergrowth(); dress()
cabin_extras(); camp_extras(); tower_extras(); mast_extras(); road_extras(); dock_extras(); edge()
if WEB_CAR and CAR_MODE == 'toy': toy_car()
elif WEB_CAR and CAR_MODE == 'web': broken_car()
elif WEB_CAR:                                     # (the bake joins the kit after the flush: its own UVs, its own names)
    _flush_plain = K.flush
    def _flush_car(*a, **k):
        objs = _flush_plain(*a, **k)
        only = [f.split('=', 1)[1].split(',') for f in K.FLAGS if f.startswith('--only=')]
        if not only or 'fo_road' in only[0]: objs += detail_car()
        return objs
    K.flush = _flush_car
    K.TANGENTS = True

HIT = L.MATS
solid = [(b[0], b[1], b[2], b[3], b[4], b[5]) + HIT[b[6]] for b in L.HIT_SOLID]
rotb = [(r[0], r[1], r[2], r[3], r[4], r[5], r[6]) + HIT[r[7]] + (r[8],) for r in L.HIT_ROT]
cylb = [tuple(c[:7]) + HIT[c[7]] + (c[8],) for c in L.HIT_CYL]
tiltb = [tuple(t[:12]) + HIT[t[12]] + (t[13], t[14]) for t in L.HIT_TILT]
INFO.update(L.WALLBOX)
water = [tuple(w) for w in L.WATER + L.WATER_FAR]
K.write_layout(LAYOUT, INFO, solid, [], [tuple(p) for p in L.SPAWNS], L.TEAM, water=water, src='tools/roblox/forest_models.py', rot=rotb, cyl=cylb, tilt=tiltb)
if WEB_CAR and CAR_MODE == 'detail' and all(FORESTCAR_MAPS.values()) and os.path.exists(LAYOUT):
    # (the baked car's four maps into the layout: WebArena puts one SurfaceAppearance with them on the CAR_BODY piece)
    with open(LAYOUT, encoding='utf-8') as f: _txt = f.read().rstrip()
    assert _txt.endswith('}') and 'surfaces' not in _txt
    _txt = _txt[:-1] + ('\t-- the kit\'s surfaces: the baked car\'s SurfaceAppearance maps on its body piece (WebArena)\n'
                        '\tsurfaces = { ["%s"] = { color = "%s", normal = "%s", roughness = "%s", metalness = "%s" } },\n}\n'
                        % (CAR_BODY, FORESTCAR_MAPS['color'], FORESTCAR_MAPS['normal'], FORESTCAR_MAPS['roughness'], FORESTCAR_MAPS['metalness']))
    with open(LAYOUT, 'w', newline='\n') as f: f.write(_txt)

# (19 Nov 2026) the boulders' hit cylinders must sit inside the drawn rocks: points on each cylinder's side, tested
# against the rock's own mesh (inside when the nearest face looks away from the point)
BADS = []
def hull_check():
    from mathutils.bvhtree import BVHTree
    worst, bad, n, under, uworst = 0.0, 0, 0, 0, 0.0
    for (bb, mat, seed, sub, hgt, fl) in L.ROCKS:
        bm, M = rock_mesh(bb, seed, sub)
        cy = M.translation.y
        foot = min(v.co.y for v in bm.verts if v.co.y >= -(bb[4] - bb[1]) * 0.3 - 1e-6) + cy   # (its lowest edge: the dish's rim)
        bm.transform(M)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        tree = BVHTree.FromBMesh(bm)
        x0, y0, z0, x1, y1, z1 = bb
        for c in L.CYL:
            if c[7] != mat or not (x0 - 0.5 <= c[0] <= x1 + 0.5 and z0 - 0.5 <= c[2] <= z1 + 0.5) or abs(c[0] - c[3]) > 1e-6: continue
            lo, hi, r = min(c[1], c[4]), max(c[1], c[4]), c[6]
            for k in range(5):
                yy = lo + (hi - lo) * (k + 0.5) / 5
                for a in range(16):
                    pt = Vector((c[0] + r * math.cos(a * math.pi / 8), yy, c[2] + r * math.sin(a * math.pi / 8)))
                    hit = tree.find_nearest(pt)
                    if hit[0] is None: continue
                    n += 1
                    out = (pt - hit[0]).dot(hit[1])
                    if out > 0.02:
                        # (under the rock's foot, between the floor and the rock's lowest edge, the rock overhangs it:
                        # counted apart; only what's beside the rock's sides counts as showing)
                        g = L.floor_min([(pt.x, pt.z)])
                        if yy <= foot + 0.05 or yy <= g + 0.1: under += 1; uworst = max(uworst, out)
                        else:
                            bad += 1; worst = max(worst, out)
                            if len(BADS) < 400: BADS.append((round(out, 2), round(yy - foot, 2), round(hi - yy, 2), round(r, 2), mat, sub, round(c[0], 1), round(c[2], 1)))
        bm.free()
    print('HULL CHECK: %d points on the boulders\' hit cylinders, %d outside the drawn rock\'s sides (worst %.2f studs), %d under its foot (worst %.2f)' % (n, bad, worst, under, uworst))
hull_check()
for _b in sorted(BADS, reverse=True)[:3]: print('HULL OUT (worst: out, over the foot, under the top, radius, mat, sub, x, z)', _b)
print('LAYOUT SIZE %d characters' % os.path.getsize(LAYOUT))
_tri = {}
for (mname, key), items in K.PIECES.items():
    _tri[mname] = _tri.get(mname, 0) + sum(sum(len(f.verts) - 2 for f in bm.faces) for bm, M in items)
print('TRIS BY MODEL', sorted(_tri.items(), key=lambda kv: -kv[1]), 'TOTAL', sum(_tri.values()))

# local studs: (name, camera, look at, lens)
A0 = L.TEAM['att'][3]; D0 = L.TEAM['def'][3]
VIEWS = [
    ('overview', (-470, 300, 420), (0, -20, -10), 24),
    ('att_spawn', (A0[0], 6.0, A0[2]), (D0[0], 8.0, D0[2]), 20),
    ('def_spawn', (D0[0], 6.0, D0[2]), (A0[0], 8.0, A0[2]), 20),
    ('cabin', (-112, 9, -18), (-168, 7, -69), 20),
    ('clearing', (34, 9, 20), (-18, 4, -27), 20),
    ('tower', (6, 10, -96), (54, 22, -147), 20),
    ('mastyard_dock', (205, 8, 70), (140, 14, -30), 20),
    ('campsite', (-58, 9, 128), (-108, 3, 90), 20),
    ('road_car', (30, 7, 150), (-42, 3, 171), 20),
    ('car_close', (-20, 10, 158), (-42, 3, 171.6), 55),
    ('car_door', (-60, 9, 194), (-42, 3, 172), 55),
    ('clearing_high', (-30, 60, 40), (-18, 0, -27), 22),
]
DAY = '--day' in K.FLAGS

def render_night(folder, views, prefix, **pv):
    os.makedirs(folder, exist_ok=True)
    sc = bpy.context.scene
    cam_data = bpy.data.cameras.new('cam'); cam_data.clip_end = 8000
    cam = bpy.data.objects.new('cam', cam_data); sc.collection.objects.link(cam); sc.camera = cam
    moon = bpy.data.lights.new('moon', 'SUN'); moon.energy = 3.0 if DAY else 1.1; moon.angle = 0.1
    moon.color = (1.0, 0.95, 0.88) if DAY else (0.72, 0.8, 1.0)
    mo = bpy.data.objects.new('moon', moon); sc.collection.objects.link(mo); mo.rotation_euler = tuple(math.radians(a) for a in (48, 0, -150))
    w = bpy.data.worlds.new('w'); w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.5, 0.55, 0.62, 1) if DAY else (0.16, 0.2, 0.3, 1)
    bg.inputs['Strength'].default_value = 1.0 if DAY else 0.55
    sc.world = w
    if not DAY:
        # a thin fog volume so the far woods fall back the way the game's haze will do it
        vol = bpy.data.materials.new('fog'); vol.use_nodes = True
        nt = vol.node_tree; nt.nodes.clear()
        out = nt.nodes.new('ShaderNodeOutputMaterial'); sv = nt.nodes.new('ShaderNodeVolumeScatter')
        sv.inputs['Density'].default_value = 0.0016; sv.inputs['Color'].default_value = (0.42, 0.5, 0.66, 1)
        nt.links.new(sv.outputs['Volume'], out.inputs['Volume'])
        bpy.ops.mesh.primitive_cube_add(size=1)
        cube = bpy.context.active_object; cube.scale = (2400, 2400, 400); cube.location = (0, 0, 150)
        cube.data.materials.append(vol)
    # (preview only: the lake's water, which in the game is terrain water from the layout's water boxes)
    wm = bpy.data.materials.new('lakewater'); wm.use_nodes = True
    bs = wm.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (0.03, 0.05, 0.07, 1); bs.inputs['Roughness'].default_value = 0.08
    wme = bpy.data.meshes.new('lakewater')
    wme.from_pydata([(-240, -720, 0), (240, -720, 0), (240, 720, 0), (-240, 720, 0)], [], [(0, 1, 2, 3)])
    wp = bpy.data.objects.new('lakewater', wme); sc.collection.objects.link(wp)
    wp.location = (K.P @ Vector((440, L.WATER_Y, 0, 1))).xyz
    wme.materials.append(wm)
    if not DAY:
        for (kind, p, d, b, r, a, col) in K.LIGHTS:
            ld = bpy.data.lights.new('l', 'POINT'); ld.energy = b * r * r * 6.0; ld.shadow_soft_size = 0.8
            ld.color = [int(col[j:j + 2], 16) / 255 for j in (0, 2, 4)]
            ob = bpy.data.objects.new('l', ld); sc.collection.objects.link(ob)
            ob.location = (K.P @ Vector((p[0], p[1], p[2], 1))).xyz
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = False
    sc.cycles.volume_step_rate = 4.0
    sc.render.resolution_x, sc.render.resolution_y = 1000, 560
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.exposure = 0.0 if DAY else 1.2
    sc.render.image_settings.file_format = 'JPEG'
    for (name, cp, tp, lens) in views:
        c = K.P @ Vector((cp[0], cp[1], cp[2], 1)); t = K.P @ Vector((tp[0], tp[1], tp[2], 1))
        cam.location = c.xyz
        cam.rotation_euler = (t.xyz - c.xyz).to_track_quat('-Z', 'Y').to_euler()
        cam_data.lens = lens
        sc.render.filepath = os.path.join(folder, '%s_%s%s.jpg' % (prefix, name, '_day' if DAY else ''))
        bpy.ops.render.render(write_still=True)
        print('RENDERED', sc.render.filepath)

if PREVIEW and '--no-preview' not in K.FLAGS:
    K.render_previews = render_night
    PICK = [a.split('=', 1)[1] for a in K.FLAGS if a.startswith('--views=')]
    if PICK: VIEWS = [v for v in VIEWS if v[0] in PICK[0].split(',')]
K.finish('forest', OUT_DIR, PREVIEW if '--no-preview' not in K.FLAGS else None, VIEWS, prefix='forest')
