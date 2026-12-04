# DESERT v2: CANYON for Roblox (17 Nov 2026): the kit for desert2_layout.py. The owner: "can you create an entirely
# new bazar desert, suburb, make the shape unique, give it like unique properties ... theyre all v2 versions".
# A winding canyon between two mesas: sandstone strata in big bevelled bands, rock-cut stairs, rock spires and ruined
# walls up top, broken wagons and crates down below, faded canvas tents in the two camps (the one muted accent), a rope
# bridge over the basin, tall cliffs round the outside and far buttes in the haze. Quiet colours, nothing painted on a
# floor you fight on, no text. The sandstorm is DesertStorm.client/server.
#
# writes <out>/desert2.glb (one Model upload) and roblox/studio-tools/DesertV2Layout.luau
# run: blender -b --factory-startup -P tools/roblox/desert2_models.py -- <out_dir> [preview_dir]
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
import arenakit as K
from arenakit import B, Bc, cyl, cylx, cylz, lathe, blob, sphere, poly, plate, light, Tr, Ry
import gut_heart as G
import desert2_layout as L

OUT_DIR = K.ARGS[0] if K.ARGS else os.path.join(K.HERE, 'out_desert2')
PREVIEW = K.ARGS[1] if len(K.ARGS) > 1 else None
os.makedirs(OUT_DIR, exist_ok=True)
LAYOUT = os.path.normpath(os.path.join(K.HERE, '..', '..', 'roblox', 'studio-tools', 'DesertV2Layout.luau'))
INFO = dict(name='DesertV2', title='DESERT: CANYON', look='desert2', mapId='desert2', kit='desert2',
            about='a new arena: a winding canyon between two mesas',
            origin=(0, 0, 90000), killY=-150, centreX=0, maxTeam=0)
rnd = random.Random(2026)

# ---------------------------------------------------------------- palette: sandstone, ochre, dusty rock; one accent
SAND, SAND2, MUD = 'd9b98a', 'cfae7f', 'd3b385'           # the canyon floor, its ripples, the dry riverbed's cracked mud
ROCK1, ROCK2, ROCK3, CAP = 'c39a6c', 'b48a5d', 'cca576', 'd4b083'   # strata bands, the mesa tops' cap
DEEP = '9c7552'                                             # deep rock: spires' shadow bands, the outer cliffs' base
STEP = 'cba274'
WOOD, WOOD2, ROPE = '8d6a4a', '6f5239', 'a48863'
CRATE, IRON = 'a07c56', '5a5048'
CANVAS, CANVAS2 = '7f9590', '6d827d'                       # the faded canvas (the accent)
STONE = 'bfa17a'
FAR, FAR2 = 'c9a57c', 'bf9a70'

HIT = {k: (v[0], v[1], v[2]) for k, v in L.MATS.items()}
M_ = L.MESA

# ---------------------------------------------------------------- one-piece builders (3 Dec 2026, the batch 4 prop audit; the owner: "can
# they be one piece? it looks ugly when you can tell they're like 3 different pieces")
import fusekit as FK
I4 = Matrix.Identity(4)
UPm = Matrix.Rotation(-math.pi / 2, 4, 'X')
def fz(m, col, solids, cuts=(), bevel=0.15, segs=3, mode='after', angle=30, kind='plastic'):
    K.put(m, kind, col, FK.fuse(kind, col, list(solids), cuts=list(cuts), bevel=bevel, segs=segs, angle=angle, mode=mode, emit=False))
def fcarve(m, col, solids, cuts, bevel=0.2, segs=3, cut_bevel=0.04, cuts1=(), kind='plastic'):
    bm = FK.fuse(kind, col, list(solids), cuts=list(cuts1), bevel=bevel, segs=segs, emit=False)
    K.put(m, kind, col, FK.fuse(kind, col, [FK.bm_solid(bm)], cuts=list(cuts), bevel=cut_bevel, segs=2, angle=60, clamp=True, emit=False))
def fall(m, col, solids, kind='plastic'):
    for o in solids:
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        d = o.data; bpy.data.objects.remove(o, do_unlink=True)
        if d.users == 0: bpy.data.meshes.remove(d)
        K.put(m, kind, col, bm)
def fb(x0, y0, z0, x1, y1, z1, M=None):
    return FK.box(min(x0, x1), min(y0, y1), min(z0, z1), max(x0, x1), max(y0, y1), max(z0, z1), M=M if M is not None else I4)
def flathe(prof, x, y, z, segs=28):
    return FK.lathe_solid(prof, segs=segs, M=Tr(x, y, z) @ UPm)
def frod(a, b, r, segs=10):
    a, b = Vector(a), Vector(b)
    q = Vector((0, 1, 0)).rotation_difference((b - a).normalized()).to_matrix().to_4x4()
    Ln = (b - a).length
    return FK.cyl(r, -Ln / 2, Ln / 2, segs=segs, axis='y', M=Tr(*((a + b) / 2)) @ q)

def crate_one(m, x0, y0, z0, x1, y1, z1):
    """a wooden crate (batch 4: "a plain cube with two plates"): ONE body with its edges framed and each side panel
    sunk, a diagonal brace across each panel"""
    f = 0.85                                                                  # (critic r1: "thin, low-contrast frame")
    cuts = [fb(x0 + f, y0 + f, z1 - 0.25, x1 - f, y1 - f, z1 + 1), fb(x0 + f, y0 + f, z0 - 1, x1 - f, y1 - f, z0 + 0.25),
            fb(x0 - 1, y0 + f, z0 + f, x0 + 0.25, y1 - f, z1 - f), fb(x1 - 0.25, y0 + f, z0 + f, x1 + 1, y1 - f, z1 - f),
            fb(x0 + f, y1 - 0.25, z0 + f, x1 - f, y1 + 1, z1 - f)]
    fcarve(m, CRATE, [fb(x0, y0, z0, x1, y1, z1)], cuts, bevel=0.3, segs=2, cut_bevel=0.05)
    br = []
    w, h = x1 - x0 - 2 * f, y1 - y0 - 2 * f
    for (zf, s) in ((z1, 1), (z0, -1)):
        br.append(frod((x0 + f + 0.2, y0 + f + 0.2, zf - s * 0.2), (x1 - f - 0.2, y1 - f - 0.2, zf - s * 0.2), 0.24, segs=6))
    for (xf, s) in ((x1, 1), (x0, -1)):
        br.append(frod((xf - s * 0.2, y0 + f + 0.2, z0 + f + 0.2), (xf - s * 0.2, y1 - f - 0.2, z1 - f - 0.2), 0.24, segs=6))
    fall(m, 'b8936a', br)

def _crisp(bm):
    for e in bm.edges: e.smooth = False
    return bm

def rock_column(m, x, z, y0, segs_y, r0, r1, h, seed, col, cap=None, lean=(0.0, 0.0)):
    """a hoodoo (batch 4: "stacked rotated boxes"; r1: "an even twisted column with a pancake lid"): ONE faceted rock
    column, broad at its foot, narrowing to a waist under the cap, its strata stepping in and out; a chunky faceted cap
    rock wider than the waist sitting on it"""
    rr = random.Random(seed)
    n = 8
    bm = bmesh.new()
    rings = []
    for i in range(segs_y + 1):
        tt = i / segs_y
        y = y0 + h * tt
        prof = (1.35 - 0.8 * tt) if tt < 0.75 else (0.75 - 0.25 * (tt - 0.75) / 0.17) if tt < 0.92 else (0.5 + 0.2 * (tt - 0.92) / 0.08)   # (a foot, a taper, the waist under the cap)
        band = 1.0 + (0.1 if i % 3 == 1 else -0.05 if i % 3 == 2 else 0.0)
        ring = []
        for k in range(n):
            a = 2 * math.pi * k / n + rr.uniform(-0.12, 0.12)                    # (critic r1: no twist)
            rad = r0 * prof * band * rr.uniform(0.85, 1.1)
            lx, lz = lean[0] * tt ** 1.5, lean[1] * tt ** 1.5                       # (critic r2: "a colonnade": each leans its own way)
            ring.append(bm.verts.new((x + lx + rad * math.cos(a), y + rr.uniform(-0.35, 0.35) * (0 < i < segs_y), z + lz + rad * math.sin(a))))
        rings.append(ring)
    for i in range(segs_y):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((rings[i][k], rings[i][j], rings[i + 1][j], rings[i + 1][k]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K.put(m, 'plastic', col, _crisp(bm))
    if cap:
        boulder(m, x + lean[0] + rr.uniform(-0.5, 0.5), y0 + h - 1.0, z + lean[1] + rr.uniform(-0.5, 0.5), r0 * rr.uniform(1.9, 2.2), rr.uniform(3.2, 4.8),
                r0 * rr.uniform(1.75, 2.0), seed + 77, cap)                         # (critic r2: "small pale caps like capitals": wider, rock-toned)
def boulder(m, x, y0, z, w, h, d, seed, col, sub=2):
    """a rock (batch 4: two stacked boxes): ONE faceted jittered rock, crisp-edged (the map's one rock style), its
    bottom flat on the ground"""
    rr = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)            # (critic r2: small rocks "blurry lumps": sub=1, bigger facets)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(14.0), verts=bm.verts, edges=bm.edges)
    for v in bm.verts:
        j = rr.uniform(0.9, 1.06)
        v.co = Vector((v.co.x * w / 2 * j, (max(v.co.y, -0.45) + 0.45) / 1.45 * h * j, v.co.z * d / 2 * j))
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K.put(m, 'plastic', col, _crisp(bm), Tr(x, y0, z))
# ================================================================ the canyon floor
def floor():
    m = 'ds_floor'
    for (x0, z0, x1, z1) in L.CANYON:
        B(m, SAND, x0, -0.6, z0, x1, 0.0, z1, bev=0.0)
    # (critic r1: a white seam at the walls' foot) one base under it all, a hair lower: the walls' bevelled feet meet sand
    B(m, SAND, -L.CLIFF_X - 2.0, -0.9, min(L.CLIFF_N, L.CLIFF_S) - 2.0, L.CLIFF_X + 2.0, -0.07, max(L.CLIFF_N, L.CLIFF_S) + 2.0, bev=0.0)
    # sand drifts against the walls (low soft heaps: never in the walkway's middle)
    for (x0, z0, x1, z1) in L.CANYON:
        for _ in range(int((x1 - x0) * (z1 - z0) / 900) + 1):
            side = rnd.randint(0, 3)
            if side == 0: x, z = x0 + 1.5, rnd.uniform(z0 + 4, z1 - 4)
            elif side == 1: x, z = x1 - 1.5, rnd.uniform(z0 + 4, z1 - 4)
            elif side == 2: x, z = rnd.uniform(x0 + 4, x1 - 4), z0 + 1.5
            else: x, z = rnd.uniform(x0 + 4, x1 - 4), z1 - 1.5
            blob(m, SAND2, x, -0.4, z, 3.5 + 2 * rnd.random(), sy=0.18, sub=2)
    # the dry riverbed: a chain of cracked mud plates down the canyon's middle, a hair proud of the sand
    path = [(-150, 0), (-115, 0), (-98, -10), (-92, -40), (-80, -57), (-55, -57), (-40, -50), (-33, -20), (-33, 15), (-25, 30), (0, 34)]
    pts = path + [(-x, z) for (x, z) in reversed(path[:-1])]
    # (critic r2: "a trail of outlined regular hexagons, like a decal"; r3: "even flat cells, uniform hairline cracks, a
    # clean-edged band: a flagstone path") the bed is a power diagram of sites along the path, five across: big cells down
    # its middle, small broken ones at its edges (some missing), each cell shrunk off its neighbours by a crack of its
    # own width, its edges curled up round a dished middle; loose flakes past the edge fade it into the sand. The sand's
    # tones (main, 3 Dec), the tops a hair apart
    sites = []
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        d = math.hypot(bx - ax, bz - az)
        tx, tz = (bx - ax) / d, (bz - az) / d
        nst = max(1, int(d // 2.0))
        for k in range(nst):
            f = min(1.0, max(0.0, (k + 0.5 + rnd.uniform(-0.3, 0.3)) / nst))
            cx, cz = ax + (bx - ax) * f, az + (bz - az) * f
            for lat in (-3.3, -1.65, 0.0, 1.65, 3.3):
                edge = abs(lat) > 3.0
                if edge and rnd.random() < 0.4: continue
                if not edge and abs(lat) > 1 and rnd.random() < 0.3: continue        # (some big ones take two slots)
                jj = 0.45 if edge else 0.95                                           # (critic r4: "near-regular hexagons": the middle jittered harder)
                p_ = (cx - tz * lat + rnd.uniform(-jj, jj), cz + tx * lat + rnd.uniform(-jj, jj))
                R = rnd.uniform(0.7, 1.25) if edge else rnd.uniform(1.3, 2.9)
                if all((p_[0] - q[0]) ** 2 + (p_[1] - q[1]) ** 2 > 0.7 for q in sites[-20:]): sites.append((p_[0], p_[1], R))
            for _ in range(2):                                                    # loose flakes past the edge
                if rnd.random() < 0.55:
                    lat = rnd.choice((-1, 1)) * rnd.uniform(4.4, 6.2)
                    fx, fz_ = cx - tz * lat + rnd.uniform(-0.9, 0.9), cz + tx * lat + rnd.uniform(-0.9, 0.9)
                    fr = rnd.uniform(0.22, 0.5); a0 = rnd.random() * 6.3; ns_ = rnd.randint(5, 7)
                    if any((fx - q[0]) ** 2 + (fz_ - q[1]) ** 2 < (q[2] + fr + 0.3) ** 2 for q in sites[-30:]): continue   # (critic r4: a black void: never on a cell)
                    poly(m, ('d3b386', 'cdae82', 'd6b98c')[rnd.randint(0, 2)], [(fx + fr * math.cos(a0 + 2 * math.pi * q / ns_), fz_ + fr * math.sin(a0 + 2 * math.pi * q / ns_)) for q in range(ns_)], 0.0, 0.07, bev=0.0)   # (above zfightfix's reach: a thin flake pushed down turned inside out)
    def clip(pl, nx_, nz_, c_):
        out = []
        for i in range(len(pl)):
            a_, b_ = pl[i], pl[(i + 1) % len(pl)]
            da, db = a_[0] * nx_ + a_[1] * nz_ - c_, b_[0] * nx_ + b_[1] * nz_ - c_
            if da <= 0: out.append(a_)
            if (da <= 0) != (db <= 0):
                f_ = da / (da - db); out.append((a_[0] + (b_[0] - a_[0]) * f_, a_[1] + (b_[1] - a_[1]) * f_))
        return out
    def dish(col, cell, h):
        n_ = len(cell)
        mx, mz = sum(p[0] for p in cell) / n_, sum(p[1] for p in cell) / n_
        bm = bmesh.new()
        bot = [bm.verts.new((x, 0.0, z)) for (x, z) in cell]
        rim = [bm.verts.new((x, h, z)) for (x, z) in cell]
        inn = [bm.verts.new((mx + (x - mx) * 0.6, h - 0.022, mz + (z - mz) * 0.6)) for (x, z) in cell]
        ctr = bm.verts.new((mx, h - 0.027, mz))
        bm.faces.new(bot[::-1])
        for i in range(n_):
            j = (i + 1) % n_
            bm.faces.new((bot[i], bot[j], rim[j], rim[i])); bm.faces.new((rim[i], rim[j], inn[j], inn[i])); bm.faces.new((inn[i], inn[j], ctr))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        K.put(m, 'plastic', col, _crisp(bm))
    ncell = 0
    for i, (sx_, sz_, Ri) in enumerate(sites):
        a0 = rnd.random()
        cell = [(sx_ + Ri * math.cos(a0 + 2 * math.pi * k / 11), sz_ + Ri * math.sin(a0 + 2 * math.pi * k / 11)) for k in range(11)]
        wi = (Ri * 0.55) ** 2
        for j, (ox, oz, Rj) in enumerate(sites):
            if j == i: continue
            dx_, dz_ = ox - sx_, oz - sz_
            dl = math.hypot(dx_, dz_)
            if dl > 6.0 or dl < 1e-6: continue
            nx_, nz_ = dx_ / dl, dz_ / dl
            wj = (Rj * 0.55) ** 2
            # the power bisector: |p-si|^2 - wi = |p-sj|^2 - wj, then this cell's own half of the crack
            c_ = (ox * ox + oz * oz - sx_ * sx_ - sz_ * sz_ + wi - wj) / (2 * dl) - rnd.uniform(0.04, 0.17)
            cell = clip(cell, nx_, nz_, c_)
            if len(cell) < 3: break
        if len(cell) < 3: continue
        ar = 0.5 * abs(sum(cell[k][0] * cell[(k + 1) % len(cell)][1] - cell[(k + 1) % len(cell)][0] * cell[k][1] for k in range(len(cell))))
        if ar < 0.25: continue
        dish(('d3b386', 'cdae82', 'd6b98c')[i % 3], cell, 0.085 + 0.014 * (i % 3) + (0.0 if Ri > 1.4 else -0.01))   # (r4: the dish's middle stays 0.045+ off the sand: zfightfix)
        ncell += 1
    print('MUD BED: %d cells' % ncell)

# ================================================================ the mesas: strata in bands, a cap on top
# the canyon's walls are dressed run by run (each stretch of a canyon edge that has mesa behind it), so a band runs
# unbroken along the whole wall; the mesa tops are flat cap plates (their seams are invisible on a flat top)
BANDS = [(0.0, 5.5, ROCK1, 0.0), (5.5, 11.0, ROCK2, 0.9), (11.0, 15.5, ROCK3, 0.3), (15.5, 21.0, ROCK1, 1.1), (21.0, 25.4, ROCK3, 0.2)]
def inside_mesa(x, z):
    for (x0, z0, x1, z1) in L.MESA_RECTS:
        if x0 < x < x1 and z0 < z < z1: return True
    return False
def in_canyon(x, z):
    for (x0, z0, x1, z1) in L.CANYON:
        if x0 < x < x1 and z0 < z < z1: return True
    return False
def near_stair(x, z, pad=3.0):
    for (a, b, c0, c1, ax) in L.STAIRS:
        if ax == 'x':
            if min(a, b) - pad < x < max(a, b) + pad and c0 - pad < z < c1 + pad: return True
        else:
            if min(a, b) - pad < z < max(a, b) + pad and c0 - pad < x < c1 + pad: return True
    return False
def wall_runs():
    """[(x0, z0, x1, z1, nx, nz)]: every stretch of canyon edge with mesa behind it; n points into the mesa"""
    runs = []
    for (x0, z0, x1, z1) in L.CANYON:
        for (ax, az, bx, bz, nx, nz) in ((x0, z0, x1, z0, 0, -1), (x0, z1, x1, z1, 0, 1), (x0, z0, x0, z1, -1, 0), (x1, z0, x1, z1, 1, 0)):
            length = abs(bx - ax) + abs(bz - az)
            n = max(1, int(round(length)))
            flags = []
            for i in range(n):
                t = (i + 0.5) / n
                px, pz = ax + (bx - ax) * t + nx * 1.5, az + (bz - az) * t + nz * 1.5
                flags.append(inside_mesa(px, pz) and not in_canyon(px, pz))
            i = 0
            while i < n:
                if not flags[i]: i += 1; continue
                j = i
                while j + 1 < n and flags[j + 1]: j += 1
                t0, t1 = i / n, (j + 1) / n
                runs.append((ax + (bx - ax) * t0, az + (bz - az) * t0, ax + (bx - ax) * t1, az + (bz - az) * t1, nx, nz))
                i = j + 1
    return runs
def mesas():
    m = 'ds_mesa'
    for (x0, z0, x1, z1) in L.MESA_RECTS:
        B(m, CAP, x0, 25.4, z0, x1, M_, z1, bev=0.0)
    D = 4.0                                            # (each band's depth into the rock)
    runs = wall_runs()
    for (ax, az, bx, bz, nx, nz) in runs:
        for (y0, y1, col, inset) in BANDS:
            f0, f1 = inset, inset + D
            if nx:
                B(m, col, ax + nx * f0, y0, min(az, bz) - 0.6, ax + nx * f1, y1, max(az, bz) + 0.6, bev=0.6)
            else:
                B(m, col, min(ax, bx) - 0.6, y0, az + nz * f0, max(ax, bx) + 0.6, y1, az + nz * f1, bev=0.6)
            # (critic r1: "white bars": the sky through the bevelled seam where two runs meet) a filler set back behind
            # each run's ends, never level with a face
            for e_ in ((az, bz) if nx else (ax, bx)):
                if nx: B(m, col, ax + nx * (f0 + 0.45), y0 + 0.3, e_ - 1.6, ax + nx * (f1 - 0.3), y1 - 0.3, e_ + 1.6, bev=0.0)
                else: B(m, col, e_ - 1.6, y0 + 0.3, az + nz * (f0 + 0.45), e_ + 1.6, y1 - 0.3, az + nz * (f1 - 0.3), bev=0.0)
    # fallen blocks and rock fins at the foot of the walls (half set in: at most 0.6 proud of the wall's face)
    # (critic r2: "blurry lumps near the wall's tone, lone evenly spaced singles") little piles at uneven gaps: one bigger
    # rock with two or three small ones on its canyon side, a paler, greyer stone than the wall, coarse facets
    for (ax, az, bx, bz, nx, nz) in runs:
        length = abs(bx - ax) + abs(bz - az)
        tt = rnd.uniform(4.0, 16.0)
        while tt < length - 4.0:
            f = tt / length
            x, z = ax + (bx - ax) * f, az + (bz - az) * f
            tt += rnd.uniform(15.0, 42.0)
            if near_stair(x, z, 4.0): continue
            s_ = rnd.uniform(1.9, 2.7)
            cxp, czp = x - nx * (s_ * 0.45), z - nz * (s_ * 0.45)
            sd = int(abs(x) * 7 + abs(z) * 13)
            boulder(m, cxp, -0.1, czp, s_ * 1.25, s_ * rnd.uniform(0.75, 0.95), s_, sd, 'c4a780')
            for kk in range(rnd.randint(2, 3)):
                a = rnd.uniform(0, 2 * math.pi); ox, oz = math.cos(a), math.sin(a)
                dn = ox * nx + oz * nz
                if dn > 0: ox, oz = ox - 2 * dn * nx, oz - 2 * dn * nz              # (always on the canyon's side)
                ss = rnd.uniform(0.7, 1.3); dd = s_ * 0.55 + ss * 0.6
                boulder(m, cxp + ox * dd, -0.08, czp + oz * dd, ss * 1.2, ss * 0.75, ss, sd + 31 * (kk + 1), ('b89c77', 'c4a780')[kk % 2], sub=1)

# ================================================================ the outer cliffs and far buttes
def cliffs():
    m = 'ds_cliff'
    # big terraced masses along the playable bands' outer lines: each band steps back as it climbs, 50 to 90 high
    def mass(a0, a1, line, sgn, along_x):
        top = rnd.uniform(52, 90)
        y, back, k = 0.0, 0.0, 0
        while y < top - 1:
            y1 = min(top, y + rnd.uniform(12, 20))
            col = (ROCK1, ROCK2, ROCK3, DEEP)[k % 4] if y > 0 else ROCK2
            if along_x:
                B(m, col, a0 + back * 0.5, y, line + sgn * back, a1 - back * 0.5, y1, line + sgn * 40.0, bev=1.4)
            else:
                B(m, col, line + sgn * back, y, a0 + back * 0.5, line + sgn * 40.0, y1, a1 - back * 0.5, bev=1.4)
            y, k = y1, k + 1
            back += rnd.uniform(1.0, 3.5) if y > L.MESA else 0.0
        # (the cliff never steps back below the mesa tops: the hit box's face is the face up to there)
    def face(lo, hi, line, sgn, along_x):
        a = lo
        while a < hi - 1:
            b = min(hi, a + rnd.uniform(45, 85))
            mass(a - 1.0, b + 1.0, line, sgn, along_x)
            a = b
    face(-L.CLIFF_X - 40, L.CLIFF_X + 40, L.CLIFF_N, -1, True)
    face(-L.CLIFF_X - 40, L.CLIFF_X + 40, L.CLIFF_S, 1, True)
    face(L.CLIFF_N, L.CLIFF_S, -L.CLIFF_X, -1, False)
    face(L.CLIFF_N, L.CLIFF_S, L.CLIFF_X, 1, False)
    # far buttes in the haze, a desert floor out to them
    mf = 'ds_far'
    for k in range(22):
        a = 2 * math.pi * k / 22 + rnd.random() * 0.2
        rr = rnd.uniform(330, 620)
        x, z = rr * math.cos(a), rr * math.sin(a) * 0.8
        w, h = rnd.uniform(50, 120), rnd.uniform(40, 110)
        d = rnd.uniform(40, 90)
        B(mf, FAR if k % 2 else FAR2, x - w / 2, -1, z - d / 2, x + w / 2, h * 0.75, z + d / 2, bev=3.0)
        B(mf, FAR2 if k % 2 else FAR, x - w / 2 + 6, h * 0.75 - 0.5, z - d / 2 + 5, x + w / 2 - 6, h, z + d / 2 - 5, bev=2.5)
    for (x0, z0, x1, z1) in ((-900, -900, 900, -150), (-900, 150, 900, 900), (-900, -150, -210, 150), (210, -150, 900, 150)):
        B(mf, SAND2, x0, -1.6, z0, x1, -1.0, z1, bev=0.0)

# ================================================================ stairs, spires, ruins, boulders, wagons, crates, tents
def stairs():
    m = 'ds_stair'
    # each stair: a solid carved body under the steps (one wedge, so its open side reads as rock, not slats) and a
    # tread on every step
    for (b0, b1, c0, c1, ax) in L.STAIRS:
        top = L.MESA - 1.0
        if ax == 'x':
            plate(m, ROCK2, [(b0, 0.0), (b1, 0.0), (b1, top)], c1 - c0 - 0.1, Tr(0, 0, c0 + 0.05), bev=0.2)
        else:
            plate(m, ROCK2, [(b0, 0.0), (b1, 0.0), (b1, top)], c1 - c0 - 0.1, Tr(c1 - 0.05, 0, 0) @ Ry(-math.pi / 2), bev=0.2)
    for b in L.SOLID:
        if b[6] == 'step':
            B(m, STEP, b[0], b[4] - 1.0, b[2], b[3], b[4], b[5], bev=0.12)
def spires():
    m = 'ds_spire'
    for i, (x, z, r, h) in enumerate(L.SPIRES):
        # (critic r2: "nine identical columns spaced like a colonnade") each its own height and lean (the hit box is solid to
        # the lid whatever the rock's height), a cap in the rock's own tone, two to four fallen rocks round its foot
        rr = random.Random(4400 + i)
        hv = h * rr.uniform(0.68, 1.12)
        la = rr.uniform(0, 2 * math.pi); lm = r * rr.uniform(0.08, 0.22)
        rock_column(m, x, z, M_ - 0.4, max(6, int(hv / 3)), r * rr.uniform(0.95, 1.12), r * 0.72, hv, 900 + i, (ROCK1, ROCK3)[i % 2], cap=(ROCK2, ROCK1)[i % 2],
                    lean=(lm * math.cos(la), lm * math.sin(la)))
        for k in range(rr.randint(2, 4)):
            a = rr.uniform(0, 2 * math.pi); s_ = rr.uniform(1.4, 3.0)
            boulder(m, x + (r + 0.4 + s_ * 0.4) * math.cos(a), M_ - 0.15, z + (r + 0.4 + s_ * 0.4) * math.sin(a), s_ * 1.2, s_ * 0.7, s_, 950 + i * 4 + k, ROCK2, sub=1 if s_ < 2.2 else 2)
def ruins():
    """the ruined walls (batch 4: separate blocks): ONE stone wall each, its top broken in steps, block joints scored"""
    m = 'ds_ruin'
    for (x0, z0, x1, z1, h) in L.RUINS:
        x0, x1 = min(x0, x1), max(x0, x1); z0, z1 = min(z0, z1), max(z0, z1)   # (critic r2: "a blank slab": the east half's walls run x1 < x0, so their joints were cut on the ends)
        long_x = (x1 - x0) >= (z1 - z0)
        n = max(1, int(max(x1 - x0, z1 - z0) // 2.2))
        parts = [fb(x0, M_ - 0.2, z0, x1, M_ + h * 0.7, z1)]
        for k in range(n):
            if rnd.random() < 0.25: continue
            hh = M_ + h * rnd.uniform(0.75, 1.0)
            if long_x:
                a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
                parts.append(fb(a - 0.02, M_ + h * 0.7 - 0.3, z0 + 0.04 * (k % 2), b + 0.02, hh, z1 - 0.04 * ((k + 1) % 2)))
            else:
                a, b = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n
                parts.append(fb(x0 + 0.04 * (k % 2), M_ + h * 0.7 - 0.3, a - 0.02, x1 - 0.04 * ((k + 1) % 2), hh, b + 0.02))
        cuts = []                                                                  # (critic r1: coursed, joints both ways, none through the ends)
        L0, L1 = (x0, x1) if long_x else (z0, z1)
        courses = [M_ + h * f for f in (0.0, 0.25, 0.5, 0.7)]
        for ci, yy in enumerate(courses[1:]):
            if long_x: cuts += [fb(x0 + 0.3, yy - 0.07, z0 - 1, x1 - 0.3, yy + 0.07, z0 + 0.1), fb(x0 + 0.3, yy - 0.07, z1 - 0.1, x1 - 0.3, yy + 0.07, z1 + 1)]
            else: cuts += [fb(x0 - 1, yy - 0.07, z0 + 0.3, x0 + 0.1, yy + 0.07, z1 - 0.3), fb(x1 - 0.1, yy - 0.07, z0 + 0.3, x1 + 1, yy + 0.07, z1 - 0.3)]
        for ci in range(3):
            ya, yb = courses[ci] + 0.12, courses[ci + 1] - 0.12
            u = L0 + 1.1 + (0.9 if ci % 2 else 0.0)
            while u < L1 - 0.9:
                if long_x: cuts += [fb(u - 0.07, ya, z0 - 1, u + 0.07, yb, z0 + 0.1), fb(u - 0.07, ya, z1 - 0.1, u + 0.07, yb, z1 + 1)]
                else: cuts += [fb(x0 - 1, ya, u - 0.07, x0 + 0.1, yb, u + 0.07), fb(x1 - 0.1, ya, u - 0.07, x1 + 1, yb, u + 0.07)]
                u += 1.8
        fcarve(m, '977b5c', parts, cuts, bevel=0.25, segs=2, cut_bevel=0.03)            # (critic r2: "barely deeper than the deck")
def boulders():
    m = 'ds_rock'
    for i, (x, y0, z, w, h, d) in enumerate(L.BOULDERS):
        boulder(m, x, y0, z, w, h, d, 700 + i, (ROCK1, ROCK2)[i % 2])
        rr = random.Random(7700 + i)                                               # (critic r2: "evenly spaced singles": a few small rocks by each)
        for k in range(rr.randint(2, 3)):
            a = rr.uniform(0, 2 * math.pi); ss = rr.uniform(0.7, 1.4)
            boulder(m, x + math.cos(a) * (w / 2 + ss * 0.45), y0 - 0.12, z + math.sin(a) * (d / 2 + ss * 0.45), ss * 1.25, ss * 0.7, ss, 7800 + i * 4 + k, (ROCK2, ROCK1)[(i + k) % 2], sub=1)
# the broken wagons (27 Nov 2026, the vehicles pass: "Can the vehicles on all maps be made a bit better?"): the web
# game's own farm wagon over each wagon box; --box-wagons brings back the old plank dressing
WEB_WAGONS = '--box-wagons' not in K.FLAGS
def web_wagons():
    """each wagon box dressed as the web game's open wagon (public/models/p_wagon_open.glb, every face one flat colour
    sampled from its atlas, in the canyon's woods: vehicle_port), broken: no tongue, its front right wheel off and lying
    flat beside it, the bed dropped a little onto that side. The box (10 x 4.5 x 6) stays the cover."""
    import vehicle_port as VP
    from mathutils import Matrix
    # (round 2, the critics: the near wheels read black on the sand: a lighter wood, the iron a step lighter too)
    raw = VP.port('p_wagon_open', VP.WAGON_RULES(bed=WOOD, floor=WOOD2, wheel=WOOD, iron='6e6359', wood=CRATE, cargo=CANVAS, dark='4a3f36'))
    body, tongue = VP.wagon_parts(raw)
    lo, hi = VP.bounds(body)
    zc = (lo[2] + hi[2]) / 2
    off, body = VP.split(body, lambda t: VP.centre(t).x > 2.88 and VP.centre(t).z > zc)
    if off:
        olo, ohi = VP.bounds(off)
        hub = Vector(((olo[0] + ohi[0]) / 2, (olo[1] + ohi[1]) / 2, (olo[2] + ohi[2]) / 2))
        r = (ohi[1] - olo[1]) / 2
        # flat on the ground, out from the wagon's side and toward its front
        off = VP.transform(off, Matrix.Translation((hi[0] + r * 0.9, (ohi[0] - olo[0]) / 2 + 0.02, hub.z + 1.0))
                           @ Matrix.Rotation(-math.pi / 2, 4, 'Z') @ Matrix.Translation(-hub))
    # dropped onto the wheel-less side: rolled about the left wheels' line on the ground
    body = VP.hinge(body, (lo[0], 0.0, 0.0), (0, 0, 1), -math.radians(4.0))
    n = 0
    for (x, z, s) in L.WAGONS:
        b = [bb for bb in L.SOLID if bb[6] == 'wood' and abs((bb[0] + bb[3]) / 2 - x) < 0.1 and abs((bb[2] + bb[5]) / 2 - z) < 0.1][0]
        x0, y0, z0, x1, y1, z1 = b[:6]
        along_x = (x1 - x0) >= (z1 - z0)
        yaw = (math.pi / 2 if s > 0 else -math.pi / 2) if along_x else (0.0 if s > 0 else math.pi)
        if '--web-wagons' in K.FLAGS:
            M = VP.fit(body, (x0, y0, z0, x1, y1, z1), yaw=yaw)
            n += VP.place('ds_wagon', body + off, M)
        else:                                       # (28 Nov 2026, main: Rivals' language: toy_vehicles.wagon, broken)
            import toy_vehicles as TV
            M_, L_, W_, H_ = TV.place_box((x0, y0, z0, x1, y1, z1), yaw)
            TV.wagon('ds_wagon', M_, L_, W_, H_, broken=True, cols=dict(wheel='7c5c3e', rim='4a3f36', iron='4a3f36'), onebox=True)   # (critic r2: slab rails, grey-green posts)   # (critic r1: "loud red spokes")
    print('WAGONS: %d, the web open wagon, broken (%d triangles placed)' % (len(L.WAGONS), n))

def wagons():
    if WEB_WAGONS: return web_wagons()
    m = 'ds_wagon'
    for (x, z, s) in L.WAGONS:
        # the box hit is 10 x 4.5 x 6 (or 6 x 4.5 x 10): lay the wagon along its long side
        b = [bb for bb in L.SOLID if bb[6] == 'wood' and abs((bb[0] + bb[3]) / 2 - x) < 0.1 and abs((bb[2] + bb[5]) / 2 - z) < 0.1][0]
        x0, y0, z0, x1, y1, z1 = b[:6]
        along_x = (x1 - x0) >= (z1 - z0)
        B(m, WOOD, x0 + 0.3, 1.4, z0 + 0.3, x1 - 0.3, 2.2, z1 - 0.3, bev=0.15)                       # the bed
        if along_x:
            B(m, WOOD2, x0 + 0.3, 2.2, z0 + 0.3, x1 - 0.3, 4.3, z0 + 0.8, bev=0.15)                  # one side board up
            B(m, WOOD2, x0 + 0.3, 2.2, z1 - 0.8, x0 + 4.5, 3.3, z1 - 0.3, bev=0.15)                  # the other broken
            for wx in (x0 + 2.0, x1 - 2.0):
                cylz(m, WOOD2, z0 - 0.1, z0 + 0.5, wx, 1.4, 1.4, segs=12, bev=0.1)
            cylz(m, WOOD2, z1 - 0.5, z1 + 0.1, x0 + 2.0, 1.4, 1.4, segs=12, bev=0.1)
            B(m, WOOD2, x1 - 3.0, 0, z1 - 1.3, x1 - 0.4, 0.5, z1 - 0.3, bev=0.1)                    # a fallen wheel lying flat
        else:
            B(m, WOOD2, x0 + 0.3, 2.2, z0 + 0.3, x0 + 0.8, 4.3, z1 - 0.3, bev=0.15)
            B(m, WOOD2, x1 - 0.8, 2.2, z0 + 0.3, x1 - 0.3, 3.3, z0 + 4.5, bev=0.15)
            for wz in (z0 + 2.0, z1 - 2.0):
                cylx(m, WOOD2, x0 - 0.1, x0 + 0.5, 1.4, wz, 1.4, segs=12, bev=0.1)
            cylx(m, WOOD2, x1 - 0.5, x1 + 0.1, 1.4, z0 + 2.0, 1.4, segs=12, bev=0.1)
def crates():
    m = 'ds_crate'
    for (x, z, h) in L.CRATES:
        crate_one(m, x - 2.5, 0.0, z - 2.5, x + 2.5, h, z + 2.5)
def tents():
    m = 'ds_tent'
    for b in L.SOLID:
        if b[6] != 'canvas': continue
        x0, y0, z0, x1, y1, z1 = b[:6]
        cx = (x0 + x1) / 2
        # a ridge tent along z: canvas prism, a darker flap, two poles
        poly(m, CANVAS, [(x0 + 0.1, z0 + 0.2), (x1 - 0.1, z0 + 0.2), (x1 - 0.1, z1 - 0.2), (x0 + 0.1, z1 - 0.2)], 0.0, 0.3, bev=0.0)
        bm = bmesh.new()
        v = [bm.verts.new(p) for p in ((x0, 0.0, z0), (x1, 0.0, z0), (cx, y1, z0), (x0, 0.0, z1), (x1, 0.0, z1), (cx, y1, z1))]
        for f in ((0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2)):
            bm.faces.new([v[i] for i in f])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        K.put(m, 'plastic', CANVAS, bm)
        for zz in (z0 - 0.3, z1 + 0.3):
            cyl(m, WOOD2, cx, 0, zz, 0.18, y1 + 0.6, segs=6, bev=0.0)
        B(m, CANVAS2, cx - 1.2, 0.0, z1 - 0.05, cx + 1.2, y1 * 0.55, z1 + 0.15, bev=0.05)
def camps():
    m = 'ds_camp'
    for s in (1, -1):
        X = lambda v: s * v
        # the overhang's underside and lip (its body is the mesa band boxes? it is its own hit box: dress it)
        # (batch 4: "a stacked seat": three bands) ONE rock overhang with its strata scored, the cap on top
        xa, xb = sorted((X(-160.0), X(-146.0)))
        fcarve('ds_mesa', ROCK2, [fb(xa, 16.0, -14.0, xb, 25.3, 14.0)],
               [fb(xa - 1, yy - 0.18, -15.0, xb + 1, yy + 0.18, -13.75) for yy in (18.2, 20.5, 22.9)] + [fb(xa - 1, yy - 0.18, 13.75, xb + 1, yy + 0.18, 15.0) for yy in (18.2, 20.5, 22.9)] +
               [fb((xb if s > 0 else xa) - 0.25 * s - (0 if s > 0 else 0), yy - 0.18, -13.5, (xb if s > 0 else xa) + 1.0 * s, yy + 0.18, 13.5) for yy in (18.2, 20.5, 22.9)],
               bevel=1.0, segs=2, cut_bevel=0.05)
        fz('ds_mesa', CAP, [fb(xa - 0.1, 25.2, -14.1, xb + 0.1, M_, 14.1)], bevel=0.35, segs=2)
        # a ring of stones for a fire (cold), barrels and a lantern on a post
        for i in range(8):
            a = 2 * math.pi * i / 8
            blob(m, STONE, X(-140.0) + 1.6 * math.cos(a), 0.2, 7.0 + 1.6 * math.sin(a), 0.45, sy=0.7, sub=1)
        for (x, z) in ((-157.0, -3.0), (-157.0, 3.0)):                        # (batch 4: "jars with pillow lids") stave barrels
            fz(m, WOOD, [flathe([(0.0, 0.0), (0.86, 0.0), (0.98, 0.5), (1.06, 1.3), (0.98, 2.1), (0.86, 2.6), (0.7, 2.6), (0.7, 2.45), (0.0, 2.45)], X(x), 0.0, z, segs=16)], bevel=0.0)
            fall(m, IRON, [FK.lathe_solid([(0.88, 0.0), (1.08, 0.0), (1.1, 0.22), (0.9, 0.22)], segs=16, M=Tr(X(x), yy, z) @ UPm) for yy in (0.35, 2.05)])
        # a lantern on a post with its bracket arm (batch 4: "a stick and a bulb")
        px = X(-146.5)
        fz(m, WOOD2, [fb(px - 0.3, 0.0, -15.8, px + 0.3, 9.4, -15.2), fb(px - 0.3, 8.9, -15.8, px + 0.3, 9.3, -13.6), fb(px - 0.55, 0.0, -16.05, px + 0.55, 0.5, -14.95)], bevel=0.08, segs=1)
        fz(m, IRON, [flathe([(0.0, 0.0), (0.5, 0.0), (0.42, 0.2), (0.0, 0.25)], px, 7.1, -14.0, segs=12), flathe([(0.0, 0.0), (0.58, 0.0), (0.4, 0.35), (0.1, 0.6), (0.0, 0.65)], px, 8.35, -14.0, segs=12),
                     frod((px, 8.95, -14.0), (px, 8.9, -14.0), 0.05, segs=4)] + [frod((px + 0.45 * math.cos(a_), 7.25, -14.0 + 0.45 * math.sin(a_)), (px + 0.45 * math.cos(a_), 8.4, -14.0 + 0.45 * math.sin(a_)), 0.05, segs=5) for a_ in (0.6, 2.7, 4.8)], bevel=0.02, segs=1)
        fall('ds_lamp', 'ffcf8a', [flathe([(0.0, 0.0), (0.32, 0.05), (0.38, 0.55), (0.3, 1.0), (0.0, 1.05)], px, 7.3, -14.0, segs=8)], kind='neon')
        light('point', X(-146.5), 7.6, -14.0, (0, -1, 0), 0.7, 18, 0, 'ffcf8a')
        light('point', X(-153.0), 13.0, 0.0, (0, -1, 0), 0.5, 20, 0, 'ffd9a8')

# ================================================================ the rope bridge
def bridge():
    m = 'ds_bridge'
    W = L.BRIDGE_W
    z0, z1 = L.BRIDGE_Z0, L.BRIDGE_Z1
    n = int((z1 - z0) / 1.0)
    for k in range(n):
        za, zb = z0 + k * 1.0 + 0.06, z0 + (k + 1) * 1.0 - 0.06
        zc = (za + zb) / 2
        # (the deck's hit boxes are steps; each plank sits on the step under it, a hair proud)
        top = [t for (a, b, t) in L.BRIDGE_DECK if a <= zc <= b][0]
        B(m, WOOD if k % 3 else WOOD2, -W + 0.1, top - 0.45, za, W - 0.1, top + 0.02, zb, bev=0.06)
    for sx in (-1, 1):
        # two long stringers under the planks, the hand rope and the foot rope, and hangers between them
        G.tube(m, ROPE, [Vector((sx * (W - 0.3), L.bridge_y(z) - 0.65, z)) for z in (z0 + (z1 - z0) * i / 30 for i in range(31))], 0.3, segs=8)
        hand = [Vector((sx * (W + 0.15), L.bridge_y(z) + 3.4 + 0.6 * math.sin(math.pi * (z - z0) / (z1 - z0)), z)) for z in (z0 + (z1 - z0) * i / 30 for i in range(31))]
        G.tube(m, ROPE, hand, 0.38, segs=8)                        # (critic r1: ropes that vanished at distance; r2: thicker still)
        for i in range(0, 31, 2):
            p = hand[i]
            G.tube(m, ROPE, [Vector((p.x, L.bridge_y(p.z) - 0.4, p.z)), p], 0.24, segs=6)   # (critic r2: "pencil-thin hangers")
        # the posts at both ends, on the mesa edges, and the ropes' anchors
        for zz, d in ((z0 - 0.9, -1), (z1 + 0.9, 1)):
            # (batch 4: "thin rope posts") a stout squared post with a carved knob, the rope's wraps, a squat anchor stake
            fz(m, WOOD2, [fb(sx * (W + 0.15) - 0.55, M_ - 0.6, zz - 0.55, sx * (W + 0.15) + 0.55, M_ + 4.6, zz + 0.55),
                          FK.sq_lathe([(0.62, 0.0), (0.7, 0.35), (0.42, 0.8), (0.001, 1.0)], M=Tr(sx * (W + 0.15), M_ + 4.55, zz) @ UPm)], bevel=0.12, segs=2)   # (critic r1: both ends' knobs alike)
            fall(m, ROPE, [FK.lathe_solid([(0.56, 0.0), (0.72, 0.0), (0.72, 0.55), (0.56, 0.55)], segs=4, M=Tr(sx * (W + 0.15), M_ + yy, zz) @ UPm @ Matrix.Rotation(math.pi / 4, 4, 'Z')) for yy in (3.0, 4.0)])
            G.tube(m, ROPE, [Vector((sx * (W + 0.15), M_ + 4.2, zz)), Vector((sx * (W + 1.6), M_ + 0.9, zz + d * 4.0))], 0.16, segs=5)
            fz(m, WOOD2, [fb(sx * (W + 1.6) - 0.45, M_ - 0.4, zz + d * 4.0 - 0.45, sx * (W + 1.6) + 0.45, M_ + 1.2, zz + d * 4.0 + 0.45)], bevel=0.12, segs=2)

# ================================================================ build
floor(); mesas(); cliffs(); stairs(); spires(); ruins(); boulders(); wagons(); crates(); tents(); camps(); bridge()
# a little warm light down in the canyon's bends (the sun does the rest)
for (x, z) in ((-92.0, -45.0), (-33.0, 0.0), (0.0, 30.0), (92.0, -45.0), (33.0, 0.0)):
    light('point', x, 10.0, z, (0, -1, 0), 0.25, 26, 0, 'ffe2bd')

# (the hit boxes with the wall box applied: no lid, the walls pushed out, the step: wallbox.py)
solid = [(b[0], b[1], b[2], b[3], b[4], b[5]) + HIT[b[6]] for b in L.HIT_SOLID]
rotb = [(r[0], r[1], r[2], r[3], r[4], r[5], r[6]) + HIT[r[7]] + (r[8],) for r in L.HIT_ROT]
INFO.update(L.WALLBOX)
# (the buildings solid to the old lid: ray-blind above their real roofs, measured against this kit: roofs.py)
import roofs
solid, rotb, _roofs = roofs.split(solid, rotb, L.LID, K.PIECES)
print('ROOFS', _roofs)
K.write_layout(LAYOUT, INFO, solid, [], [tuple(p) for p in L.SPAWNS], L.TEAM, src='tools/roblox/desert2_models.py', rot=rotb)

_tri = {}
for (mname, key), items in K.PIECES.items():
    _tri[mname] = _tri.get(mname, 0) + sum(sum(len(f.verts) - 2 for f in bm.faces) for bm, M in items)
print('TRIS BY MODEL', sorted(_tri.items(), key=lambda kv: -kv[1]))
VIEWS = [
    ('over', (-230, 230, 230), (0, 0, 0), 22),
    ('camp', (-156, 6, 0), (-60, 14, -20), 22),
    ('northleg', (-100, 6, -22), (-90, 10, -70), 22),
    ('basin', (-28, 5, 14), (10, 20, 36), 20),
    ('mesa', (-120, M_ + 6, -86), (40, M_ + 4, 40), 22),
    ('bridge', (0, M_ + 5, 2), (0, M_ + 2, 44), 26),
    ('wagon', (-46, 8, -42), (-60, 2, -57), 40),
    ('wagon2', (-38, 7, 40), (-25, 2, 27), 40),
]
K.finish('desert2', OUT_DIR, PREVIEW, VIEWS, prefix='desert2', sky=(0.78, 0.66, 0.52), sun_rot=(52, 0, -140), sun_energy=3.4)
