"""one-piece prop builders for the arena kits (3 Dec 2026, the batch 4 prop audit; the owner: "can they be one piece? it
looks ugly when you can tell they're like 3 different pieces, and they're not even aligned correctly").

Thin wrappers over fusekit that put the fused result straight into an arenakit model. Arena coords: y is up.
  fz      - union of solids (+ optional cuts), bevelled after, into one body
  fcarve  - bevel a body first, then cut it with a small bevel on the cut edges (grooves, louvres, recesses)
  fall    - several solids as they are (no union, no bevel): thin rods, plates, things already rounded
  fb      - a box from two corners
  flathe  - a lathe about the up (y) axis from a profile [(r, y), ...]
  fcyY    - an upright cylinder from y0, h high
  frod    - a rod between two points
  prism_z - a 2D outline [(x, y), ...] extruded along z
  bush    - a clipped shrub: one bumpy body of overlapping puffs
Rules learned on the way (exact booleans): no two solids may share a face or lie coplanar; stagger them by a few
hundredths. Detail must stand more than 0.02 off any face or zfightfix pushes it behind.
"""
import math, random
import bmesh
from mathutils import Vector, Matrix
import arenakit as K
import fusekit as FK

I4 = Matrix.Identity(4)
UP = Matrix.Rotation(-math.pi / 2, 4, 'X')          # lathe/cyl z axis -> arena +y


def Tr(x, y, z):
    return Matrix.Translation((x, y, z))


def _box(solids):
    """the input solids' bounds (they are objects whose mesh is already in place)"""
    lo, hi = [1e9] * 3, [-1e9] * 3
    for o in solids:
        for v in o.data.vertices:
            for k in range(3):
                lo[k] = min(lo[k], v.co[k]); hi[k] = max(hi[k], v.co[k])
    return lo, hi


def _check(bm, m, col, n, box=None):
    """(4 Dec 2026: Station's canopy brackets, a rib fused with a turned post, came out of the boolean empty or as loose
    faces with no body, which render black; a door's bevel pulled a vertex to the origin, a sheet across the yard; nothing
    said so) say so in the build log: FUSE EMPTY / FUSE TORN / FUSE STRAY (a vertex outside the solids' bounds)"""
    if len(bm.verts) == 0:
        print('FUSE EMPTY', m, col, '(%d solids)' % n)
        return bm
    torn = sum(1 for e in bm.edges if not e.is_manifold)
    if torn: print('FUSE TORN', m, col, '(%d solids, %d open edges)' % (n, torn))
    if box:
        lo, hi = box
        out = [v for v in bm.verts if any(v.co[k] < lo[k] - 0.3 or v.co[k] > hi[k] + 0.3 for k in range(3))]
        if out: print('FUSE STRAY', m, col, '(%d solids, %d vertices outside, e.g. %s)' % (n, len(out), tuple(round(c, 2) for c in out[0].co)))
    return bm


def fz(m, col, solids, cuts=(), bevel=0.15, segs=3, mode='after', angle=30, kind='plastic'):
    solids = list(solids)
    box = _box(solids)
    K.put(m, kind, col, _check(FK.fuse(kind, col, solids, cuts=list(cuts), bevel=bevel, segs=segs, angle=angle, mode=mode, emit=False), m, col, len(solids), box))


def fcarve(m, col, solids, cuts, bevel=0.2, segs=3, cut_bevel=0.04, cuts1=(), kind='plastic'):
    solids = list(solids)
    box = _box(solids)
    bm = FK.fuse(kind, col, solids, cuts=list(cuts1), bevel=bevel, segs=segs, emit=False)
    if not cuts:
        K.put(m, kind, col, _check(bm, m, col, len(solids), box)); return
    K.put(m, kind, col, _check(FK.fuse(kind, col, [FK.bm_solid(bm)], cuts=list(cuts), bevel=cut_bevel, segs=2, angle=60, clamp=True, emit=False), m, col, len(solids), box))


def fall(m, col, solids, kind='plastic'):
    import bpy
    for o in solids:
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        d = o.data; bpy.data.objects.remove(o, do_unlink=True)
        if d.users == 0: bpy.data.meshes.remove(d)
        K.put(m, kind, col, bm)


def fb(x0, y0, z0, x1, y1, z1, M=None):
    return FK.box(min(x0, x1), min(y0, y1), min(z0, z1), max(x0, x1), max(y0, y1), max(z0, z1), M=M if M is not None else I4)


def flathe(prof, x, y, z, segs=28):
    return FK.lathe_solid(prof, segs=segs, M=Tr(x, y, z) @ UP)


def fcyY(x, y0, z, r, h, segs=24, r2=None):
    return FK.cyl(r, y0, y0 + h, segs=segs, axis='y', r2=r2, M=Tr(x, 0, z))


def frod(a, b, r, segs=10):
    a, b = Vector(a), Vector(b)
    q = Vector((0, 1, 0)).rotation_difference((b - a).normalized()).to_matrix().to_4x4()
    Ln = (b - a).length
    return FK.cyl(r, -Ln / 2, Ln / 2, segs=segs, axis='y', M=Tr(*((a + b) / 2)) @ q)


def prism_z(pts, z0, z1, M=None):
    bm = bmesh.new()
    a = [bm.verts.new((x, y, z0)) for (x, y) in pts]
    b = [bm.verts.new((x, y, z1)) for (x, y) in pts]
    n = len(pts)
    fa = bm.faces.new(a); fb_ = bm.faces.new(list(reversed(b)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.triangulate(bm, faces=[fa, fb_], quad_method='BEAUTY', ngon_method='EAR_CLIP')   # (concave outlines: a ramp's curve)
    _sharp(bm)
    return FK.bm_solid(bm, M=M if M is not None else I4)


def prism_x(pts, x0, x1, M=None):
    """a 2D outline [(z, y), ...] (a side profile: a stair, a slide, a pent roof) extruded along x from x0 to x1; its
    big faces triangulated (a stair's outline is not convex)"""
    bm = bmesh.new()
    a = [bm.verts.new((x0, y, z)) for (z, y) in pts]
    b = [bm.verts.new((x1, y, z)) for (z, y) in pts]
    n = len(pts)
    fa = bm.faces.new(a); fb_ = bm.faces.new(list(reversed(b)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.triangulate(bm, faces=[fa, fb_], quad_method='BEAUTY', ngon_method='EAR_CLIP')
    _sharp(bm)
    return FK.bm_solid(bm, M=M if M is not None else I4)


def _sharp(bm, deg=35.0):
    """hard edges stay hard (a triangulated stair cap smooth-shaded into its steps showed dark wedges)"""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for e in bm.edges:
        e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(deg))


def stair_profile(steps, along='z'):
    """the side outline [(u, y)] of a flight built as solid step blocks [(x0, y0, z0, x1, y1, z1)] standing on y0: a
    stepped body from the ground up, one piece (critic: "stairs as a row of stakes")"""
    ss = sorted(steps, key=lambda s: s[4])
    i0, i1 = (2, 5) if along == 'z' else (0, 3)
    first, last = ss[0], ss[-1]
    up = 1.0 if (last[i0] + last[i1]) > (first[i0] + first[i1]) else -1.0
    lo_ = lambda s: s[i0] if up > 0 else s[i1]          # the edge of a step toward the bottom of the flight
    hi_ = lambda s: s[i1] if up > 0 else s[i0]
    y0 = min(s[1] for s in ss)
    pts = [(lo_(first), y0)]
    for s in ss:
        pts += [(lo_(s), s[4]), (hi_(s), s[4])]
    pts.append((hi_(last), y0))
    out = [pts[0]]
    for p in pts[1:]:
        if abs(p[0] - out[-1][0]) > 1e-6 or abs(p[1] - out[-1][1]) > 1e-6: out.append(p)
    if up < 0: out = list(reversed(out))
    return out


def tree(m, mt, cx, cz, r, h, big, leaf, trunk, seed=0, n=6):
    """a tree (critic: "a sphere on a spindly stick", "bare trunks plugged in", "faceted crowns"): a trunk flared at its
    foot with two or three boughs running up into ONE bumpy rounded crown"""
    rr = random.Random(seed)
    parts = [flathe([(0.0, 0.0), (r * 1.75, 0.0), (r * 1.3, 0.7), (r * 1.08, 2.4), (r * 0.9, h), (0.0, h)], cx, 0.0, cz, segs=14)]
    for k in range(rr.randint(2, 3)):
        a = rr.uniform(0, 2 * math.pi)
        y_ = h * rr.uniform(0.72, 0.86)
        parts.append(frod((cx, y_, cz), (cx + math.cos(a) * big * 0.42, h + big * 0.25, cz + math.sin(a) * big * 0.42), r * 0.45, segs=8))
    fall(mt, trunk, parts)
    bush(m, leaf, cx, h - big * 0.35, cz, big, n=n, seed=seed, segs=18)


def lumpy(bm, step=1.1, amp=0.2, seed=0):
    """a clipped-hedge skin on a fused body (critic: "smooth green-sponge boxes"): sliced into a grid about `step` apart,
    each vertex pushed in or out along its normal by smooth noise; smooth-shaded"""
    from mathutils import noise
    xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]; zs = [v.co.z for v in bm.verts]
    for axis, lo, hi in ((Vector((1, 0, 0)), min(xs), max(xs)), (Vector((0, 1, 0)), min(ys), max(ys)), (Vector((0, 0, 1)), min(zs), max(zs))):
        n = int((hi - lo) / step)
        for k in range(1, n + 1):
            c = lo + (hi - lo) * k / (n + 1)
            bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), plane_co=axis * c, plane_no=axis)
    bm.normal_update()
    off = Vector((seed * 13.1, seed * 7.7, seed * 3.3))
    for v in bm.verts:
        d = noise.noise(v.co * 0.42 + off) * amp + noise.noise(v.co * 1.05 + off) * amp * 0.35
        v.co += v.normal * d
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method='BEAUTY', ngon_method='EAR_CLIP')
    for e in bm.edges: e.smooth = True
    for f in bm.faces: f.smooth = True
    return bm


def cloth(m, col, x, ytop_at, z0, z1, h, belly, seed=0, nu=6, nv=4, th=0.07):
    """a piece of washing hanging from a cord: its top follows ytop_at(z), it bellies out in x toward its foot and its hem
    curls (critic: "flat, paper-thin planes")"""
    rr = random.Random(seed)
    sgn = 1 if rr.random() < 0.5 else -1
    bm = bmesh.new()
    front, back = [], []
    for i in range(nu + 1):
        z = z0 + (z1 - z0) * i / nu
        u = i / nu
        rf, rb = [], []
        for j in range(nv + 1):
            v = j / nv
            yy = ytop_at(z) - h * v * (1 - 0.06 * math.sin(math.pi * u))
            xx = x + sgn * belly * math.sin(math.pi * u) * v ** 1.3 + sgn * 0.12 * v ** 3
            rf.append(bm.verts.new((xx + th / 2, yy, z))); rb.append(bm.verts.new((xx - th / 2, yy, z)))
        front.append(rf); back.append(rb)
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((front[i][j], front[i + 1][j], front[i + 1][j + 1], front[i][j + 1]))
            bm.faces.new((back[i][j + 1], back[i + 1][j + 1], back[i + 1][j], back[i][j]))
    for i in range(nu):
        bm.faces.new((back[i][0], back[i + 1][0], front[i + 1][0], front[i][0]))
        bm.faces.new((front[i][nv], front[i + 1][nv], back[i + 1][nv], back[i][nv]))
    for j in range(nv):
        bm.faces.new((front[0][j], front[0][j + 1], back[0][j + 1], back[0][j]))
        bm.faces.new((back[nu][j], back[nu][j + 1], front[nu][j + 1], front[nu][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for e in bm.edges:
        e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(60))
    K.put(m, 'plastic', col, bm)


def puff(s):
    """a soft round puff's profile, radius s, centred on 0"""
    return [(0.0, -s * 0.85), (s * 0.7, -s * 0.75), (s, -s * 0.2), (s * 0.98, s * 0.25), (s * 0.7, s * 0.72), (0.0, s * 0.9)]


def bush(m, col, cx, y0, cz, r, n=5, seed=0, segs=14):
    """a clipped shrub (batch 4: "lawn lumps", "blobs"): ONE bumpy body of overlapping rounded puffs, sitting on y0"""
    rr = random.Random(seed)
    parts = [flathe(puff(r), cx, y0 + r * 0.8, cz, segs=segs)]
    for k in range(n):
        a = 2 * math.pi * k / n + rr.random() * 0.5
        s = r * rr.uniform(0.48, 0.62)
        parts.append(flathe(puff(s), cx + math.cos(a) * r * 0.6, y0 + r * rr.uniform(0.75, 1.15), cz + math.sin(a) * r * 0.6, segs=segs - 2))
    # (no boolean: a union's dissolve flattened the puffs into big facets, "faceted crowns"; overlapping smooth puffs read
    # as one soft body)
    fall(m, col, parts)


# ---------------------------------------------------------------- leaf cards (the owner's foliage rule, 27 Nov 2026: "leaf cards, not chunky
# lumps": the zombies school's shrubs B, "B!!! A looks gross"). A dark solid core (where the cards leave a gap it reads as
# foliage in shade) wrapped in see-through cards, each showing one cell of the 2 x 2 leaf atlas (leaf_atlas.py). The cards
# are kind 'leaf': arenakit previews them with the atlas, WebArena lays the atlas Image on them as a SurfaceAppearance.
# Look only: hit boxes are the layout's. Keep the counts modest (phones pay for see-through overdraw).
CORE = '506b3c'
LEAF_TINTS = ('f4f7ef', 'e8efe0', 'ffffff', 'dfe8d6')


def leaf_cards(m, pts, seed=0, size=(2.0, 3.4), lift=(0.1, 0.5), tilt=55.0, tint=None, kind='leaf'):
    """one card per (point, outward normal) on a core's skin: a quad facing out (tilted up to `tilt` degrees, spun at
    random), standing `lift` off the skin, showing one atlas cell"""
    rr = random.Random(seed)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new('UVMap')
    for (pt, nrm) in pts:
        nv = Vector(nrm).normalized()
        ax = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1)))
        if ax.length < 1e-6: ax = Vector((1, 0, 0))
        f = (Matrix.Rotation(math.radians(rr.uniform(-tilt, tilt)), 3, ax.normalized()) @ nv).normalized()
        t1 = f.cross(Vector((0, 1, 0)) if abs(f.y) < 0.9 else Vector((1, 0, 0))).normalized()
        t2 = f.cross(t1).normalized()
        sp = rr.uniform(0, 2 * math.pi)
        t1, t2 = (t1 * math.cos(sp) + t2 * math.sin(sp)), (-t1 * math.sin(sp) + t2 * math.cos(sp))
        s = rr.uniform(*size) / 2
        c = Vector(pt) + nv * rr.uniform(*lift)
        vs = [bm.verts.new(c + (-t1 - t2) * s), bm.verts.new(c + (t1 - t2) * s), bm.verts.new(c + (t1 + t2) * s), bm.verts.new(c + (-t1 + t2) * s)]
        face = bm.faces.new(vs)
        cell = rr.randrange(4)
        u0, v0 = (cell % 2) * 0.5, (cell // 2) * 0.5
        for lp, (u, v) in zip(face.loops, ((u0, v0), (u0 + 0.5, v0), (u0 + 0.5, v0 + 0.5), (u0, v0 + 0.5))):
            lp[uv].uv = (u, v)
    K.put(m, kind, tint or LEAF_TINTS[seed % len(LEAF_TINTS)], bm)


def ellipsoid_points(c, rx, ry, rz, n, rr, top_bias=0.6, floor=-0.35):
    """n points on an ellipsoid's skin with their normals, more on top, none far underneath"""
    out = []
    while len(out) < n:
        v = Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1)))
        if v.length < 1e-6: continue
        v.normalize()
        if v.y < 0 and rr.random() < top_bias: v.y = -v.y
        if v.y < floor: continue
        p = Vector((c[0] + v.x * rx, c[1] + v.y * ry, c[2] + v.z * rz))
        out.append((p, Vector((v.x / rx, v.y / ry, v.z / rz)).normalized()))
    return out


def leaf_crown(m, cx, cy, cz, r, seed=0, n=None, ry=0.85, core=CORE):
    """a tree crown or a bush: a few overlapping core puffs (dark, smooth, no boolean) and leaf cards over them, so the
    outline stays lumpy and soft"""
    rr = random.Random(seed)
    nl = 4 if r > 2.5 else 2
    lobes = [(cx, cy, cz, r * 0.78)]
    for k in range(nl):
        a = 2 * math.pi * k / nl + rr.random() * 0.6
        lobes.append((cx + math.cos(a) * r * 0.42, cy + r * rr.uniform(-0.1, 0.22), cz + math.sin(a) * r * 0.42, r * rr.uniform(0.5, 0.62)))
    # (Suburb critic r4: "bald smooth-core patches on the sunlit flanks") the core sits 15% inside the card shell
    fall(m, core, [FK.lathe_solid(puff(lr * 0.85), segs=12, M=Tr(lx, ly, lz) @ UP @ Matrix.Diagonal((1.0, 1.0, ry, 1.0))) for (lx, ly, lz, lr) in lobes])
    n = n or int(min(300, 14 + 5.6 * r * r))           # (the core showed through: denser, bigger cards, all round)
    tot = sum(lr * lr for (_, _, _, lr) in lobes)
    pts = []
    for (lx, ly, lz, lr) in lobes:          # (Suburb critic r3: "cards only cap the top third: a green bowl with a wig")
        pts += ellipsoid_points((lx, ly, lz), lr * 0.98, lr * 0.98 * ry, lr * 0.98, max(3, int(n * lr * lr / tot)), rr, top_bias=0.15, floor=-1.0)
    # and a fringe hanging under the crown's rim, facing down and out, so no core shows from below
    for k in range(max(4, int(n * 0.18))):
        a = rr.uniform(0, 2 * math.pi); d_ = r * rr.uniform(0.45, 0.85)
        pts.append((Vector((cx + math.cos(a) * d_, cy - r * ry * rr.uniform(0.35, 0.6), cz + math.sin(a) * d_)), Vector((math.cos(a) * 0.6, -1.0, math.sin(a) * 0.6)).normalized()))
    sz = (max(1.3, min(2.6, r * 0.38)), max(1.9, min(4.0, r * 0.64)))
    leaf_cards(m, pts, seed=seed, size=sz, lift=(0.05, 0.35 + r * 0.04))


def leaf_conifer(m, x, y, z, ht, r0, trunk=None, mt=None, seed=0, tiers=3, core='1b271a', tint='f2f6ec', density=1.0, core_segs=10, kind='needle', core_k=0.14, card=1.45, fringe=0.3, tilt=30.0, tip=0, top_boost=1.0):
    """(4 Dec 2026, the Forest critic r1 4: "three or four solid faceted cones stacked into tiers, each with a hard rim")
    a conifer under the owner's foliage rule: a tapering trunk; per tier a dark cone core set inside a skin of leaf cards
    that stand out from its slope and hang over its rim, the tiers overlapping so no hard rim shows. (the Forest critic r2:
    "the solid dark cone tiers still dominate... the cards are broad lobed leaves, wrong for a pine": needle-tuft cards,
    kind 'needle', and the cores slimmer, core_k of the tier's radius, so the cards make the outline; r3: "the cone tiers
    show as solid green faces, the tufts as dark blotches on them": the core a deep shade under cards tinted lighter)"""
    rr = random.Random(seed)
    if trunk: K.lathe(mt or m, trunk, [(0.0, -1.2), (0.85, -1.2), (0.5, ht * 0.75), (0.0, ht * 0.75)], x, y, z, segs=7)
    yb, span = y + ht * 0.22, ht * 0.78
    cores, pts = [], []
    for k in range(tiers):
        f = k / max(1, tiers - 1)
        y0 = yb + span * 0.6 * f
        th = span * (0.5 - 0.12 * f) if tiers > 1 else span * 0.9
        r = r0 * (1.0 - 0.55 * f)
        cores.append(flathe([(0.0, -0.2), (r * 1.6 * core_k, th * 0.12), (r * core_k, th * 0.5), (0.0, th * 0.9)], x, y0, z, segs=core_segs))
        n = int(density * (6 + 1.3 * r * th) * (top_boost if (k == tiers - 1 and tiers > 1) else 1.0))   # (top_boost: the Forest critic r6, the top tier's few cards)
        for i in range(n):
            t = rr.random() ** 0.8
            a = rr.uniform(0, 2 * math.pi)
            rad = r * 0.8 * (1 - t) + 0.15
            pts.append((Vector((x + math.cos(a) * rad, y0 + th * 0.12 + t * th * 0.8, z + math.sin(a) * rad)), Vector((math.cos(a), 0.55, math.sin(a))).normalized()))
        for i in range(max(2, int(n * fringe))):
            a = rr.uniform(0, 2 * math.pi)
            pts.append((Vector((x + math.cos(a) * r * 0.78, y0 + th * 0.06, z + math.sin(a) * r * 0.78)), Vector((math.cos(a) * 0.45, -0.9, math.sin(a) * 0.45)).normalized()))
        if tip and k == tiers - 1:
            # (4 Dec 2026, the Forest critic r6: "the tall band trees show a bare dark spine at the top": the last tier's
            # core runs on above its few cards) a leader tuft: cards round the top of the core, pointing up and out
            for i in range(tip):
                a = rr.uniform(0, 2 * math.pi)
                pts.append((Vector((x + math.cos(a) * r * 0.16, y0 + th * rr.uniform(0.55, 0.78), z + math.sin(a) * r * 0.16)), Vector((math.cos(a) * 0.9, 0.7, math.sin(a) * 0.9)).normalized()))   # (r7: part of the crown, not a sprig on it)
    fall(m, core, cores)
    leaf_cards(m, pts, seed=seed, size=(max(1.4, r0 * 0.3) * card, max(2.2, r0 * 0.5) * card), lift=(0.05, 0.3), tilt=tilt, tint=tint, kind=kind)   # (r3: bigger cards, a thinner core: the cards make the tree)


def _shade(h, k):
    return ''.join('%02x' % max(0, min(255, int(int(h[i:i + 2], 16) * k))) for i in (0, 2, 4))

def leaf_bush_light(m, x, y, z, r, seed=0, n=26, core='3f5a35', ry=0.65, segs=8, tint=None, core_r=0.6, core_k=0.62, fringe=True, floor=-0.95):
    """a light bush for big counts (a forest's edge, undergrowth): ONE dark core puff and a few leaf cards over it (a full
    leaf_crown is five lathed lobes: about 1,200 triangles a bush). (4 Dec 2026, the foliage sweep's critics: "the
    dark-green cores still show through the cards as smooth, shiny balls" / "cards only on the top, the lower half a bare
    ball") the core well inside the card shell and a deep shade of its colour; cards all round, under it too, and a
    fringe hanging from the rim"""
    rr = random.Random(seed)
    # (core_r, core_k, fringe, floor: the Bazaar critic r3, "the core a smooth black ball", "flat cards lying on the sand":
    # a smaller core nearer the leaves' colour, no cards hanging to the ground)
    fall(m, _shade(core, core_k), [FK.lathe_solid(puff(r * core_r), segs=segs, M=Tr(x, y, z) @ UP @ Matrix.Diagonal((1.0, 1.0, ry, 1.0)))])
    pts = ellipsoid_points((x, y, z), r * 0.92, r * 0.92 * ry, r * 0.92, n, rr, top_bias=0.12, floor=floor)
    for k in range(max(3, n // 5) if fringe else 0):
        a = rr.uniform(0, 2 * math.pi); d_ = r * rr.uniform(0.45, 0.8)
        pts.append((Vector((x + math.cos(a) * d_, y - r * ry * rr.uniform(0.45, 0.7), z + math.sin(a) * d_)), Vector((math.cos(a) * 0.6, -1.0, math.sin(a) * 0.6)).normalized()))
    leaf_cards(m, pts, seed=seed, size=(max(1.2, r * 0.42), max(1.8, r * 0.7)), lift=(0.05, 0.3), tilt=45.0, tint=tint)


def leaf_fern(m, x, y, z, s, seed=0, tint='d2e0c4', n=9):
    """a fern: a fan of leaf cards standing out and up from its root, no core (the Forest critic r1: "a flat X-star of planks")"""
    rr = random.Random(seed)
    a0 = rr.uniform(0, 2 * math.pi)
    pts = [(Vector((x + math.cos(a0 + 2 * math.pi * k / n) * s * 0.42, y + s * 0.14, z + math.sin(a0 + 2 * math.pi * k / n) * s * 0.42)),
            Vector((math.cos(a0 + 2 * math.pi * k / n) * 0.8, 1.0, math.sin(a0 + 2 * math.pi * k / n) * 0.8)).normalized()) for k in range(n)]
    leaf_cards(m, pts, seed=seed, size=(s * 0.6, s * 1.15), lift=(0.0, 0.08), tilt=15.0, tint=tint)


def leaf_tree(m, mt, cx, cz, r, h, big, trunk, seed=0, y0=0.0):
    """a tree: a trunk flared at its foot with boughs up into a leaf-card crown"""
    rr = random.Random(seed)
    parts = [flathe([(0.0, 0.0), (r * 2.1, 0.0), (r * 1.5, 0.45), (r * 1.15, 1.6), (r * 0.9, h), (0.0, h)], cx, y0, cz, segs=14)]   # (a root flare you can see)
    for k in range(rr.randint(2, 3)):
        a = rr.uniform(0, 2 * math.pi)
        y_ = y0 + h * rr.uniform(0.72, 0.86)
        parts.append(frod((cx, y_, cz), (cx + math.cos(a) * big * 0.42, y0 + h + big * 0.25, cz + math.sin(a) * big * 0.42), r * 0.45, segs=8))
    fall(mt, trunk, parts)
    leaf_crown(m, cx, y0 + h + big * 0.5, cz, big, seed=seed, ry=1.0)              # (Skatepark critic r3: "wide and flat": a rounder crown)


def box_skin_points(x0, y0, z0, x1, y1, z1, density, rr, sides=True, bottom_y=None):
    """points with normals over a box's top and sides (above bottom_y), leaning round its top edges"""
    out = []
    by = y0 if bottom_y is None else bottom_y
    faces = [((x1 - x0) * (z1 - z0), 'top')]
    if sides:
        faces += [((x1 - x0) * (y1 - by), 'z0'), ((x1 - x0) * (y1 - by), 'z1'), ((z1 - z0) * (y1 - by), 'x0'), ((z1 - z0) * (y1 - by), 'x1')]
    for (area, f) in faces:
        for _ in range(int(area * density) + 1):
            u, v = rr.random(), rr.random()
            if f == 'top': p, nrm = Vector((x0 + (x1 - x0) * u, y1, z0 + (z1 - z0) * v)), Vector((0, 1, 0))
            elif f == 'z0': p, nrm = Vector((x0 + (x1 - x0) * u, by + (y1 - by) * v, z0)), Vector((0, 0, -1))
            elif f == 'z1': p, nrm = Vector((x0 + (x1 - x0) * u, by + (y1 - by) * v, z1)), Vector((0, 0, 1))
            elif f == 'x0': p, nrm = Vector((x0, by + (y1 - by) * v, z0 + (z1 - z0) * u)), Vector((-1, 0, 0))
            else: p, nrm = Vector((x1, by + (y1 - by) * v, z0 + (z1 - z0) * u)), Vector((1, 0, 0))
            ex = min(p.x - x0, x1 - p.x); ez = min(p.z - z0, z1 - p.z); ey = y1 - p.y
            if f == 'top' and min(ex, ez) < 0.8:
                nrm = nrm + (Vector((-1 if p.x - x0 < x1 - p.x else 1, 0, 0)) if ex < 0.8 else Vector()) + (Vector((0, 0, -1 if p.z - z0 < z1 - p.z else 1)) if ez < 0.8 else Vector())
            elif f != 'top' and ey < 0.8:
                nrm = nrm + Vector((0, 1, 0))
            out.append((p, nrm.normalized()))
    return out


def leaf_hedge(m, x0, y0, z0, x1, y1, z1, seed=0, density=0.62, core=CORE, bevel=0.6, core_solids=None, bottom_y=None):
    """a clipped hedge: its body as a dark core (a rounded box a little inside the hit box, or the solids given) and leaf
    cards over its top and sides"""
    rr = random.Random(seed)
    fz(m, core, core_solids or [fb(x0 + 0.2, y0, z0 + 0.2, x1 - 0.2, y1 - 0.25, z1 - 0.2)], bevel=bevel, segs=2)
    pts = box_skin_points(x0 + 0.15, y0, z0 + 0.15, x1 - 0.15, y1 - 0.3, z1 - 0.15, density, rr, bottom_y=bottom_y if bottom_y is not None else y0 + 0.6)
    leaf_cards(m, pts, seed=seed, size=(2.0, 3.2), lift=(0.05, 0.35))
