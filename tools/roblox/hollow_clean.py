# HOLLOWFRAME: clean an AI mech mesh into crisp flat armour plates while keeping its design.
#   blender -b --factory-startup -P tools/roblox/hollow_clean.py -- <config.json>
# config: {"jobs": [{"in": glb, "out": glb, "rot": [x, y, z] degrees (Meshy files need z 180 to face +Y),
#                    "height": studs (23.6), "k": plates on the kept half, "side": 1 keeps +X (its right) / -1 keeps -X,
#                    "lam": 0.03 (how hard a vertex holds its place), "dmax": 0.35 (largest snap, studs),
#                    "sharp": 25 (shading split, degrees), "min_shell": 40 (loose bits under this many faces go),
#                    "paint": true (armour / inner frame by occlusion), "occl": 0.45}]}
# Steps: orient + scale (feet on 0, the mirror plane found by matching the mesh with its own reflection), cut the
# better half, drop debris, split the surface into k near-flat regions (variational shape approximation, L2,1:
# Lloyd flooding + adding plates where the error is worst), snap every vertex onto its regions' planes (one plane:
# projected; two: onto their crease; three: onto the corner), merge each region into one flat polygon, mirror back.
# Result: the AI's soft, lumpy surface becomes straight-edged plates with crisp creases; the outline stays its own.
# AI files and their cleaned copies stay in the vault; only this script is in git.
import bpy, bmesh, heapq, json, math, random, sys, time
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

CFG = json.load(open(sys.argv[sys.argv.index('--') + 1]))


def lin(c):
    return tuple(((v / 255.0 + 0.055) / 1.055) ** 2.4 if v / 255.0 > 0.04045 else v / 255.0 / 12.92 for v in c) + (1,)


def mat(name, rgb, rough=0.5):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(rgb)
    b.inputs['Roughness'].default_value = rough
    return m


def load_one(path, rot):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == 'MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes: o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
    if len(meshes) > 1: bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    for o in new:
        if o is not ob and o.name in bpy.data.objects: bpy.data.objects.remove(o)
    ob.matrix_world = Matrix.Rotation(math.radians(rot[2]), 4, 'Z') @ Matrix.Rotation(math.radians(rot[1]), 4, 'Y') @ \
        Matrix.Rotation(math.radians(rot[0]), 4, 'X') @ ob.matrix_world
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return ob


def mirror_plane(P):
    """x of the plane the mesh best matches itself across (mean nearest distance of a reflected sample)"""
    kd = KDTree(len(P))
    for i, p in enumerate(P): kd.insert(p, i)
    kd.balance()
    rng = np.random.default_rng(3)
    S = P[rng.choice(len(P), min(3000, len(P)), replace=False)]
    best = None
    for c in np.linspace(-0.6, 0.6, 49):
        err = 0.0
        for p in S:
            err += kd.find((2 * c - p[0], p[1], p[2]))[2]
        if best is None or err < best[0]: best = (err, c)
    return best[1]


def shells(bm):
    """face index lists of each connected piece"""
    seen = [False] * len(bm.faces)
    out = []
    for f0 in bm.faces:
        if seen[f0.index]: continue
        comp, stack = [], [f0]
        seen[f0.index] = True
        while stack:
            f = stack.pop(); comp.append(f.index)
            for e in f.edges:
                for g in e.link_faces:
                    if not seen[g.index]: seen[g.index] = True; stack.append(g)
        out.append(comp)
    return out


def vsa(bm, k, rng):
    """returns (label per face, plane normals, plane points)"""
    bm.faces.ensure_lookup_table()
    F = len(bm.faces)
    N = np.array([f.normal[:] for f in bm.faces])
    A = np.maximum(np.array([f.calc_area() for f in bm.faces]), 1e-9)
    C = np.array([f.calc_center_median()[:] for f in bm.faces])
    nbr = [[] for _ in range(F)]
    for e in bm.edges:
        lf = [f.index for f in e.link_faces]
        for i in lf:
            for j in lf:
                if i != j: nbr[i].append(j)
    Nl = [tuple(n) for n in N]; Al = A.tolist()

    def flood(seeds, PN):
        lab = [-1] * F
        heap = []
        for i, s in enumerate(seeds): lab[s] = i
        for i, s in enumerate(seeds):
            nx, ny, nz = PN[i]
            for j in nbr[s]:
                if lab[j] < 0:
                    n = Nl[j]; heap.append((Al[j] * (2 - 2 * (n[0] * nx + n[1] * ny + n[2] * nz)), j, i))
        heapq.heapify(heap)
        pop, push = heapq.heappop, heapq.heappush
        while heap:
            _, f, i = pop(heap)
            if lab[f] >= 0: continue
            lab[f] = i
            nx, ny, nz = PN[i]
            for j in nbr[f]:
                if lab[j] < 0:
                    n = Nl[j]; push(heap, (Al[j] * (2 - 2 * (n[0] * nx + n[1] * ny + n[2] * nz)), j, i))
        return np.array(lab)

    def fit(lab, K, oldPN):
        PN = np.zeros((K, 3)); np.add.at(PN, lab, A[:, None] * N)
        ln = np.linalg.norm(PN, axis=1)
        bad = ln < 1e-9
        PN[~bad] /= ln[~bad, None]; PN[bad] = oldPN[bad]
        W = np.bincount(lab, A, minlength=K)
        PX = np.zeros((K, 3)); np.add.at(PX, lab, A[:, None] * C); PX /= np.maximum(W, 1e-12)[:, None]
        return PN, PX

    def err_of(lab, PN):
        return A * (2 - 2 * np.einsum('ij,ij->i', N, PN[lab]))

    def first_per_label(key, lab, K):
        order = np.lexsort((key, lab))
        sl = lab[order]
        first = np.ones(len(sl), bool); first[1:] = sl[1:] != sl[:-1]
        out = np.full(K, -1); out[sl[first]] = order[first]
        return out

    # seeds: one per piece, then farthest-point spread over position + normal
    comps = shells(bm)
    seeds = [max(c, key=lambda i: Al[i]) for c in comps]
    feat = np.hstack([C / 2.0, N * 1.5])
    d = np.full(F, np.inf)
    for s in seeds: d = np.minimum(d, np.sum((feat - feat[s]) ** 2, 1))
    k0 = max(len(seeds), int(0.35 * k))
    while len(seeds) < k0:
        s = int(np.argmax(d)); seeds.append(s); d = np.minimum(d, np.sum((feat - feat[s]) ** 2, 1))
    PN = N[seeds].copy()

    def lloyd(seeds, PN, n):
        for _ in range(n):
            lab = flood(seeds, [tuple(p) for p in PN])
            PN, PX = fit(lab, len(seeds), PN)
            e = err_of(lab, PN)
            seeds = first_per_label(e, lab, len(seeds)).tolist()
        return lab, seeds, PN, PX, e

    lab, seeds, PN, PX, e = lloyd(seeds, PN, 3)
    while len(seeds) < k:
        K = len(seeds)
        m = min(k - K, max(1, int(0.2 * K)))
        D = np.bincount(lab, e, minlength=K)
        size = np.bincount(lab, minlength=K)
        worst = first_per_label(-e, lab, K)
        add = []
        for r in np.argsort(-D):
            if len(add) >= m: break
            if size[r] < 3 or worst[r] == seeds[r]: continue
            add.append(int(worst[r]))
        if not add: break
        seeds = seeds + add
        PN = np.vstack([PN, N[add]])
        lab, seeds, PN, PX, e = lloyd(seeds, PN, 2)
    lab, seeds, PN, PX, e = lloyd(seeds, PN, 6)
    return lab, PN, PX


def snap(bm, lab, PN, PX, lam, dmax, axis_verts):
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    V = len(bm.verts)
    P0 = np.array([v.co[:] for v in bm.verts])
    pv, pl = [], []
    for f in bm.faces:
        for v in f.verts: pv.append(v.index); pl.append(lab[f.index])
    pv, pl = np.array(pv), np.array(pl)
    key = np.unique(pv.astype(np.int64) * (len(PN) + 1) + pl)
    pv, pl = key // (len(PN) + 1), key % (len(PN) + 1)
    n = PN[pl]; dd = np.einsum('ij,ij->i', n, PX[pl])
    M = np.zeros((V, 3, 3)); b = np.zeros((V, 3))
    np.add.at(M, pv, n[:, :, None] * n[:, None, :]); np.add.at(b, pv, n * dd[:, None])
    M += lam * np.eye(3)[None]; b += lam * P0
    X = np.linalg.solve(M, b[..., None])[..., 0]
    D = X - P0; L = np.linalg.norm(D, axis=1)
    far = L > dmax
    X[far] = P0[far] + D[far] * (dmax / L[far])[:, None]
    X[axis_verts, 0] = 0.0
    for v in bm.verts: v.co = X[v.index]
    return float(np.mean(L)), int(far.sum())


def panels(bm, lab, PN, PX, job):
    """'panels' mode: neighbouring plates whose planes differ by less than `smooth_deg` join into one smooth panel;
       vertices on a crease between panels snap onto the plates' planes (crisp, straight creases), the rest of each
       panel is relaxed (Taubin) with the creases held, so lumps melt into one even surface. Returns panel per face."""
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); bm.edges.ensure_lookup_table()
    K = len(PN)
    par = list(range(K))

    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]; a = par[a]
        return a
    # a crease is where the surface turns sharply (measured across each boundary edge on normals smoothed over the
    # faces around it, inside each side's plate), not where two plates of a gently curved panel meet
    FN = np.array([f.normal[:] for f in bm.faces])
    SN = FN.copy()
    for f in bm.faces:
        acc = Vector((0, 0, 0)); r = lab[f.index]
        for v in f.verts:
            for g in v.link_faces:
                if lab[g.index] == r: acc += g.normal
        if acc.length > 1e-9: SN[f.index] = acc.normalized()[:]
    pair_ang = {}
    for e in bm.edges:
        lf = e.link_faces
        if len(lf) != 2: continue
        a, b = int(lab[lf[0].index]), int(lab[lf[1].index])
        if a == b: continue
        key = (a, b) if a < b else (b, a)
        ang = math.degrees(math.acos(max(-1.0, min(1.0, float(SN[lf[0].index] @ SN[lf[1].index])))))
        s = pair_ang.setdefault(key, [0.0, 0])
        s[0] += ang * e.calc_length(); s[1] += e.calc_length()
    loc_t, plane_t = job.get('crease_local', 14), job.get('smooth_deg', 25)
    cpairs = set()
    for (a, b), (sa, sl) in pair_ang.items():
        local = sa / max(sl, 1e-9)
        plane = math.degrees(math.acos(max(-1.0, min(1.0, float(PN[a] @ PN[b])))))
        if plane < plane_t or local < loc_t:
            ra, rb = find(a), find(b)
            if ra != rb: par[ra] = rb
        else:
            cpairs.add((a, b))
    patch = np.array([find(int(lab[f.index])) for f in bm.faces])
    V = len(bm.verts)
    P0 = np.array([v.co[:] for v in bm.verts])
    vp = [set() for _ in range(V)]
    vr = [set() for _ in range(V)]
    for f in bm.faces:
        for v in f.verts:
            vp[v.index].add(patch[f.index]); vr[v.index].add(int(lab[f.index]))
    def is_crease(rs):
        rs = sorted(rs)
        return any((rs[i], rs[j]) in cpairs for i in range(len(rs)) for j in range(i + 1, len(rs)))
    crease = np.array([len(s) > 1 and is_crease(s) for s in vr])
    axis = np.array([abs(v.co.x) < 1e-6 for v in bm.verts])
    X = P0.copy()
    lam, dmax = job.get('lam', 0.03), job.get('dmax', 0.35)
    for i in np.nonzero(crease)[0]:
        M = lam * np.eye(3); b = lam * P0[i]
        for r in vr[i]:
            n = PN[r]; M += np.outer(n, n); b += n * float(n @ PX[r])
        x = np.linalg.solve(M, b); d = x - P0[i]; L = np.linalg.norm(d)
        X[i] = P0[i] + (d * dmax / L if L > dmax else d)
    X[axis, 0] = 0.0
    ea = np.array([(e.verts[0].index, e.verts[1].index) for e in bm.edges])
    deg = np.bincount(ea.ravel(), minlength=V).astype(float)
    free = ~crease
    # boundary verts of the cut half stay on the mirror plane but may slide along it
    for it in range(job.get('smooth_iters', 40)):
        for w in (0.5, -0.53):
            S = np.zeros((V, 3)); np.add.at(S, ea[:, 0], X[ea[:, 1]]); np.add.at(S, ea[:, 1], X[ea[:, 0]])
            Lp = S / np.maximum(deg, 1)[:, None] - X
            X[free] += w * Lp[free]
            X[axis, 0] = 0.0
    for v in bm.verts: v.co = X[v.index]
    for e in bm.edges:
        lf = e.link_faces
        if len(lf) != 2: continue
        a, b = int(lab[lf[0].index]), int(lab[lf[1].index])
        e.smooth = ((a, b) if a < b else (b, a)) not in cpairs
    return patch, int(crease.sum())


def denoise(bm, job, axis):
    """'denoise' mode: rolling-guidance bilateral normal filtering, then vertices refit to the filtered normals
       (Sun et al. update). Surface direction is averaged over `radius` studs, but only among faces facing nearly the
       same way (`sigma_r`), so lumps and soft melted edges become flat panels meeting at crisp creases."""
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    V, F = len(bm.verts), len(bm.faces)
    FV = np.array([[v.index for v in f.verts] for f in bm.faces])
    X = np.array([v.co[:] for v in bm.verts])

    def geo(X):
        a, b, c = X[FV[:, 0]], X[FV[:, 1]], X[FV[:, 2]]
        cr = np.cross(b - a, c - a); ar = np.linalg.norm(cr, axis=1)
        return cr / np.maximum(ar, 1e-12)[:, None], ar * 0.5, (a + b + c) / 3
    N0, A, C = geo(X)
    R = job.get('radius', 0.45)
    kd = KDTree(F)
    for i, c in enumerate(C): kd.insert(c, i)
    kd.balance()
    I, J, D = [], [], []
    for i in range(F):
        for _, j, d in kd.find_range(C[i], R):
            I.append(i); J.append(j); D.append(d)
    I, J, D = np.array(I), np.array(J), np.array(D)
    Ws = A[J] * np.exp(-D ** 2 / (2 * (R / 2) ** 2))
    sr = job.get('sigma_r', 0.35)

    def filt(G):
        if G is None: w = Ws
        else:
            dn = G[I] - G[J]; w = Ws * np.exp(-np.einsum('ij,ij->i', dn, dn) / (2 * sr ** 2))
        out = np.zeros((F, 3)); np.add.at(out, I, w[:, None] * N0[J])
        return out / np.maximum(np.linalg.norm(out, axis=1), 1e-12)[:, None]
    G = filt(None)
    for _ in range(job.get('rg_iters', 6)): G = filt(G)
    fid = np.repeat(np.arange(F), 3); vid = FV.ravel()
    cnt = np.maximum(np.bincount(vid, minlength=V), 1)[:, None]
    X0 = X.copy()
    for _ in range(job.get('v_iters', 30)):
        _, _, C = geo(X)
        d = np.einsum('ij,ij->i', G[fid], C[fid] - X[vid])
        U = np.zeros((V, 3)); np.add.at(U, vid, G[fid] * d[:, None])
        X += U / cnt
        X[axis, 0] = 0.0
    for v in bm.verts: v.co = X[v.index]
    return float(np.mean(np.linalg.norm(X - X0, axis=1))), len(I)


def hull_bm(P):
    """convex hull of points as a temporary bmesh (None when the points are flat or too few)"""
    if len(P) < 4: return None
    tb = bmesh.new()
    vs = [tb.verts.new(p) for p in P]
    try:
        res = bmesh.ops.convex_hull(tb, input=vs, use_existing_faces=False)
    except Exception:
        tb.free(); return None
    junk = list({g for g in res['geom_interior'] + res['geom_unused'] if isinstance(g, bmesh.types.BMVert)})
    if junk: bmesh.ops.delete(tb, geom=junk, context='VERTS')
    if len(tb.faces) < 4:
        tb.free(); return None
    return tb


def dop_bm(P, center, job):
    """the piece as a designed block: an oriented box (the piece's own main axes, snapped to the body's axes when
       within `snap_deg`) with even 45-degree chamfers on its edges (and corners with dop_dirs 26). Chamfer width is
       the data's, clamped to [chamfer_min, chamfer_frac x the shorter side] so every edge gets a similar bevel."""
    M0 = P.mean(0); Cc = P - M0
    w, E = np.linalg.eigh(Cc.T @ Cc)
    E = E[:, ::-1].copy()
    if center:
        ix = int(np.argmax(np.abs(E[0, :])))
        E = np.column_stack([E[:, ix]] + [E[:, j] for j in range(3) if j != ix])
        E[:, 0] = (1, 0, 0)
        for j in (1, 2): E[0, j] = 0.0
    cs = math.cos(math.radians(job.get('snap_deg', 14)))
    for k in range(3):
        e = E[:, k]; j = int(np.argmax(np.abs(e)))
        if abs(e[j]) > cs:
            u = np.zeros(3); u[j] = np.sign(e[j]); E[:, k] = u
    q, _ = np.linalg.qr(E)
    for k in range(3):
        if q[:, k] @ E[:, k] < 0: q[:, k] *= -1
    E = q
    faces_d = [E[:, k] * sg for k in range(3) for sg in (1, -1)]
    sup = {}
    for k in range(3):
        for sg in (1, -1): sup[(k, sg)] = float(np.max(P @ (E[:, k] * sg)))
    ext = [sup[(k, 1)] + sup[(k, -1)] for k in range(3)]
    D, S = [], []
    for k in range(3):
        for sg in (1, -1): D.append(E[:, k] * sg); S.append(sup[(k, sg)])
    cmin, cfrac = job.get('chamfer_min', 0.08), job.get('chamfer_frac', 0.3)
    for i in range(3):
        for j in range(i + 1, 3):
            for si in (1, -1):
                for sj in (1, -1):
                    d = (E[:, i] * si + E[:, j] * sj) / math.sqrt(2)
                    corner = (sup[(i, si)] + sup[(j, sj)]) / math.sqrt(2)
                    wd = (corner - float(np.max(P @ d))) * math.sqrt(2)
                    wv = min(max(wd, cmin), cfrac * min(ext[i], ext[j]))
                    D.append(d); S.append(corner - wv / math.sqrt(2))
    if job.get('dop_dirs', 18) == 26:
        for si in (1, -1):
            for sj in (1, -1):
                for sk in (1, -1):
                    d = (E[:, 0] * si + E[:, 1] * sj + E[:, 2] * sk) / math.sqrt(3)
                    D.append(d); S.append(float(np.max(P @ d)))
    D, S = np.array(D), np.array(S)
    m = len(D)
    tri = np.array([(a, b, c) for a in range(m) for b in range(a + 1, m) for c in range(b + 1, m)])
    A = D[tri]; bb = S[tri]
    det = np.linalg.det(A)
    ok = np.abs(det) > 1e-6
    pts = np.linalg.solve(A[ok], bb[ok][..., None])[..., 0]
    feas = np.all(pts @ D.T <= S[None, :] + 1e-5, axis=1)
    pts = pts[feas]
    if len(pts) < 4: return None
    pts = np.unique(np.round(pts, 5), axis=0)
    tb = hull_bm(pts)
    if tb is None: return None
    bmesh.ops.dissolve_limit(tb, angle_limit=math.radians(1), verts=tb.verts[:], edges=tb.edges[:])
    return tb


def hulls(bm, bvh_full, job, rng):
    """'hulls' mode: rebuild the machine as solid armour pieces. The surface is split into plates (VSA), then
       neighbouring plates merge into one piece while the convex hull of the piece would fill no more than `tol`
       studs of open air (hull points inside the body are free: a limb's front and back join into one block, while
       a pauldron never fuses with the chest across the crease between them). Each piece is output as its convex
       hull with near-flat faces merged (`hull_flat` degrees). Pieces on the mirror plane are hulled whole."""
    lab, PN, PX = vsa(bm, job.get('k', 600), rng)
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    X = np.array([v.co[:] for v in bm.verts])
    K = len(PN)
    verts = [set() for _ in range(K)]
    faces = [[] for _ in range(K)]
    for f in bm.faces:
        r = int(lab[f.index]); faces[r].append(f.index)
        for v in f.verts: verts[r].add(v.index)
    nb = [set() for _ in range(K)]
    for e in bm.edges:
        lf = e.link_faces
        if len(lf) == 2:
            a, b = int(lab[lf[0].index]), int(lab[lf[1].index])
            if a != b: nb[a].add(b); nb[b].add(a)
    tol = job.get('tol', 0.2)
    cap = job.get('sample', 500)

    def air(vids):
        P = X[list(vids)]
        if len(P) > cap: P = P[rng.choice(len(P), cap, replace=False)]
        tb = hull_bm(P)
        if tb is None: return 0.0
        pts = [v.co.copy() for v in tb.verts] + [f.calc_center_median() for f in tb.faces] + \
              [(e.verts[0].co + e.verts[1].co) / 2 for e in tb.edges]
        tb.free()
        worst = 0.0
        for p in pts:
            q, n, _, d = bvh_full.find_nearest(p)
            if q is not None and d > worst and (p - q).dot(n) > 0: worst = d
        return worst
    ver = [0] * K
    alive = [True] * K
    heap = []
    for a in range(K):
        for b in nb[a]:
            if a < b: heap.append((air(verts[a] | verts[b]), a, b, 0, 0))
    heapq.heapify(heap)
    merges = 0
    while heap:
        c, a, b, va, vb = heapq.heappop(heap)
        if c > tol: break
        if not (alive[a] and alive[b]) or ver[a] != va or ver[b] != vb: continue
        verts[a] |= verts[b]; faces[a] += faces[b]; alive[b] = False
        verts[b] = set(); faces[b] = []
        for x in nb[b]:
            if x != a: nb[x].discard(b); nb[x].add(a); nb[a].add(x)
        nb[a].discard(b); nb[b] = set()
        ver[a] += 1; merges += 1
        for x in nb[a]:
            if alive[x]:
                heapq.heappush(heap, (air(verts[a] | verts[x]), min(a, x), max(a, x),
                                      ver[min(a, x)], ver[max(a, x)]))
    # small leftovers (under `min_piece` studs across) join whichever neighbour fills the least air with them
    def span(i):
        P = X[list(verts[i])]
        return float(np.linalg.norm(P.max(0) - P.min(0))) if len(P) else 0.0
    small = sorted((i for i in range(K) if alive[i] and span(i) < job.get('min_piece', 0.6)), key=span)
    for i in small:
        if not alive[i] or not nb[i]: continue
        best = min((air(verts[i] | verts[x]), x) for x in nb[i] if alive[x])
        a = best[1]
        verts[a] |= verts[i]; faces[a] += faces[i]; alive[i] = False; verts[i] = set(); faces[i] = []
        for x in nb[i]:
            if x != a: nb[x].discard(i); nb[x].add(a); nb[a].add(x)
        nb[a].discard(i); nb[i] = set(); merges += 1
    # a piece whose hull mostly sits inside another piece's hull only shows as chips through it: merge the two
    def planes(i):
        tb = hull_bm(X[list(verts[i])])
        if tb is None: return None
        tb.normal_update()
        Nn = np.array([f.normal[:] for f in tb.faces]); Dd = np.array([f.normal.dot(f.verts[0].co) for f in tb.faces])
        S = np.array([v.co[:] for v in tb.verts] + [f.calc_center_median()[:] for f in tb.faces])
        tb.free()
        return Nn, Dd, S
    for _round in range(3):
        live = [i for i in range(K) if alive[i]]
        H = {i: planes(i) for i in live}
        lo = {i: X[list(verts[i])].min(0) for i in live}; hi = {i: X[list(verts[i])].max(0) for i in live}
        done = set(); n_in = 0
        for i in sorted(live, key=lambda i: len(verts[i])):
            if H[i] is None or i in done: continue
            S = H[i][2]
            best = (0.0, None)
            for j in live:
                if j == i or H[j] is None or j in done: continue
                if np.any(lo[i] > hi[j] + 0.05) or np.any(hi[i] < lo[j] - 0.05): continue
                inside = np.all(S @ H[j][0].T <= H[j][1][None, :] + 0.03, axis=1).mean()
                if inside > best[0]: best = (inside, j)
            if best[0] >= job.get('contain', 0.6):
                a = best[1]
                verts[a] |= verts[i]; faces[a] += faces[i]; alive[i] = False; verts[i] = set(); faces[i] = []
                for x in nb[i]:
                    if x != a: nb[x].discard(i); nb[x].add(a); nb[a].add(x)
                nb[a].discard(i); nb[i] = set(); merges += 1; n_in += 1
                done.add(a); done.add(i)
        if not n_in: break
    pieces = [i for i in range(K) if alive[i]]
    # paint: inner frame where a piece's own faces see little open sky
    dirs = []
    rr = random.Random(7)
    for _ in range(16):
        u, v = rr.random(), rr.random()
        r, t = math.sqrt(u), 2 * math.pi * v
        dirs.append((r * math.cos(t), r * math.sin(t), math.sqrt(1 - u)))
    tone = {}
    for i in pieces:
        fl = faces[i]
        ar = np.array([bm.faces[j].calc_area() for j in fl])
        pick = rng.choice(len(fl), min(12, len(fl)), replace=False, p=ar / ar.sum())
        fs = [bm.faces[fl[j]] for j in pick]
        if span(i) > job.get('armour_span', 3.5):
            tone[i] = 0; continue
        hit = tot = 0
        for f in fs:
            n = f.normal; t1 = n.orthogonal().normalized(); t2 = n.cross(t1)
            o = f.calc_center_median() + n * 0.03
            for x, y, z in dirs:
                if bvh_full.ray_cast(o, t1 * x + t2 * y + n * z, 3.0)[0] is not None: hit += 1
                tot += 1
        tone[i] = 1 if hit / max(tot, 1) > job.get('occl', 0.55) else 0
    out = bmesh.new()
    reg = out.faces.layers.int.new('region')
    side_faces = []
    flat = math.radians(job.get('hull_flat', 6))
    for i in pieces:
        P = X[list(verts[i])]
        center = bool(np.any(np.abs(P[:, 0]) < 1e-4))
        if center: P = np.vstack([P, P * np.array([-1, 1, 1])])
        tb = hull_bm(P)
        if tb is None:
            continue
        bmesh.ops.dissolve_limit(tb, angle_limit=flat, verts=tb.verts[:], edges=tb.edges[:])
        shape = job.get('shape', 'hull')
        dw = job.get('dop_where')
        if dw and float(P[:, 2].mean()) < dw.get('zmax', 99) and float(np.linalg.norm(P.max(0) - P.min(0))) >= dw.get('min_span', 0):
            shape = 'dop'
        if shape in ('dop', 'mixed'):
            db = dop_bm(P, center, job)
            if db is not None:
                if shape == 'dop' or db.calc_volume() <= job.get('dop_ratio', 1.35) * max(tb.calc_volume(), 1e-6):
                    tb.free(); tb = db
                else:
                    db.free()
        # tuck smaller pieces a little under bigger ones (no chips where two pieces cross at a shallow angle)
        sp = float(np.linalg.norm(P.max(0) - P.min(0)))
        ins = max(0.0, min(job.get('tuck', 0.05), job.get('tuck', 0.05) * (job.get('tuck_span', 4.0) - sp) / job.get('tuck_span', 4.0)))
        if ins > 1e-4:
            tb.normal_update()
            pl = {f: (f.normal.copy(), f.normal.dot(f.calc_center_median()) - ins) for f in tb.faces}
            newco = {}
            for v in tb.verts:
                M = 0.02 * np.eye(3); b = 0.02 * np.array(v.co[:])
                for f in v.link_faces:
                    n, d = pl[f]; nn = np.array(n[:]); M += np.outer(nn, nn); b += nn * d
                newco[v] = np.linalg.solve(M, b)
            for v, c in newco.items(): v.co = c
        bmesh.ops.triangulate(tb, faces=tb.faces[:])
        vm = {v: out.verts.new(v.co) for v in tb.verts}
        for f in tb.faces:
            try:
                nf = out.faces.new([vm[v] for v in f.verts])
            except ValueError:
                continue
            nf[reg] = i
            if not center: side_faces.append(nf)
        tb.free()
    if side_faces:
        sv = {v for f in side_faces for v in f.verts}
        se = {e for f in side_faces for e in f.edges}
        res = bmesh.ops.mirror(out, geom=list(sv) + list(se) + side_faces, axis='X', merge_dist=0.0)
        for g in res['geom']:
            if isinstance(g, bmesh.types.BMFace): g[reg] = g[reg] + 100000
    return out, tone, {'plates': K, 'pieces': len(pieces), 'merges': merges}


def paint_by_occlusion(bm, reg, thr, rng):
    """region -> 1 (inner frame, dark) when its faces see little sky within 2.5 studs, else 0 (armour)"""
    bvh = BVHTree.FromBMesh(bm)
    by = {}
    for f in bm.faces: by.setdefault(f[reg], []).append(f)
    dirs = []
    for _ in range(20):
        u, v = rng.random(), rng.random()
        r, t = math.sqrt(u), 2 * math.pi * v
        dirs.append((r * math.cos(t), r * math.sin(t), math.sqrt(1 - u)))
    out = {}
    for rid, fs in by.items():
        fs = sorted(fs, key=lambda f: -f.calc_area())[:3]
        hit = tot = 0
        for f in fs:
            n = f.normal
            t1 = n.orthogonal().normalized(); t2 = n.cross(t1)
            o = f.calc_center_median() + n * 0.03
            for x, y, z in dirs:
                d = t1 * x + t2 * y + n * z
                if bvh.ray_cast(o, d, 2.5)[0] is not None: hit += 1
                tot += 1
        out[rid] = 1 if hit / max(tot, 1) > thr else 0
    return out


def run(job):
    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ob = load_one(job['in'], job.get('rot', [0, 0, 180]))
    me = ob.data
    P = np.array([v.co[:] for v in me.vertices])
    h = job.get('height', 23.6)
    k_s = h / (P[:, 2].max() - P[:, 2].min())
    P = P * k_s; P[:, 2] -= P[:, 2].min(); P[:, 1] -= (P[:, 1].max() + P[:, 1].min()) / 2
    c = mirror_plane(P)
    P[:, 0] -= c
    for v, p in zip(me.vertices, P): v.co = p
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.003)
    bm.normal_update()
    bvh_full = BVHTree.FromBMesh(bm)
    side = job.get('side', 1)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-4, plane_co=(0, 0, 0),
                           plane_no=(side, 0, 0), clear_inner=True)
    for v in bm.verts:
        if abs(v.co.x) < 2e-4: v.co.x = 0.0
    bm.faces.ensure_lookup_table()
    small = [i for c in shells(bm) if len(c) < job.get('min_shell', 40) for i in c]
    bmesh.ops.delete(bm, geom=[bm.faces[i] for i in small], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    mode = job.get('mode', 'plates')
    if job.get('pre_tris'):
        bm.to_mesh(me); bm.free()
        me.calc_loop_triangles()
        dm = ob.modifiers.new('dec', 'DECIMATE'); dm.ratio = min(1.0, job['pre_tris'] / len(me.loop_triangles))
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.modifier_apply(modifier='dec')
        bm = bmesh.new(); bm.from_mesh(me)
        for v in bm.verts:
            if abs(v.co.x) < 0.02 and any(len(e.link_faces) == 1 for e in v.link_edges): v.co.x = 0.0
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.normal_update()
    bm.verts.index_update(); bm.faces.index_update()
    rng = np.random.default_rng(job.get('seed', 1))
    axis = np.array([abs(v.co.x) < 1e-6 for v in bm.verts])
    reg = bm.faces.layers.int.new('region')
    tone = None
    if mode == 'hulls':
        out, tone, st = hulls(bm, bvh_full, job, rng)
        bm.free(); bm = out
        reg = bm.faces.layers.int.get('region')
        mean_move, clamped = st['pieces'], st['plates']
    elif mode == 'denoise':
        mean_move, clamped = denoise(bm, job, axis)
        if job.get('post_tris'):
            bm.to_mesh(me); bm.free()
            me.calc_loop_triangles()
            dm = ob.modifiers.new('dec', 'DECIMATE'); dm.ratio = min(1.0, job['post_tris'] / len(me.loop_triangles))
            bpy.context.view_layer.objects.active = ob
            bpy.ops.object.modifier_apply(modifier='dec')
            bm = bmesh.new(); bm.from_mesh(me)
            reg = bm.faces.layers.int.get('region') or bm.faces.layers.int.new('region')
            for v in bm.verts:
                if abs(v.co.x) < 0.02 and any(len(e.link_faces) == 1 for e in v.link_edges): v.co.x = 0.0
            bmesh.ops.triangulate(bm, faces=bm.faces[:])
            bm.normal_update()
        bm.faces.index_update()
        for f in bm.faces: f[reg] = f.index
    elif mode == 'panels':
        lab, PN, PX = vsa(bm, job.get('k', 1400), rng)
        patch, mean_move = panels(bm, lab, PN, PX, job)
        clamped = len(set(patch.tolist()))
        for f in bm.faces: f[reg] = int(patch[f.index])
    else:
        lab, PN, PX = vsa(bm, job.get('k', 1400), rng)
        mean_move, clamped = snap(bm, lab, PN, PX, job.get('lam', 0.03), job.get('dmax', 0.35), axis)
        for f in bm.faces: f[reg] = int(lab[f.index])
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.004)
        bmesh.ops.dissolve_degenerate(bm, dist=0.002, edges=bm.edges[:])
        for e in bm.edges:
            lf = e.link_faces
            e.seam = len(lf) == 2 and lf[0][reg] != lf[1][reg]
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(job.get('flat', 4)), use_dissolve_boundaries=False,
                                 verts=bm.verts[:], edges=bm.edges[:], delimit={'SEAM'})
        bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY', ngon_method='BEAUTY')
        bmesh.ops.dissolve_degenerate(bm, dist=0.002, edges=bm.edges[:])
    if mode != 'hulls':
        for v in bm.verts:
            if abs(v.co.x) < 1e-3: v.co.x = 0.0
        bmesh.ops.mirror(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], axis='X', merge_dist=0.002)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.normal_update()
    paint = job.get('paint', True)
    if paint and tone is None:
        tone = paint_by_occlusion(bm, reg, job.get('occl', 0.45), random.Random(7))
    bm.to_mesh(me); bm.free()
    me.materials.clear()
    me.materials.append(mat('armour', job.get('armour', [196, 199, 204]), 0.45))
    me.materials.append(mat('frame', job.get('frame', [72, 76, 84]), 0.6))
    rl = me.attributes['region'].data
    for p in me.polygons:
        p.use_smooth = True
        p.material_index = tone.get(rl[p.index].value, 0) if paint else 0
    if mode != 'panels': me.set_sharp_from_angle(angle=math.radians(job.get('sharp', 25)))
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    wn = ob.modifiers.new('wn', 'WEIGHTED_NORMAL'); wn.keep_sharp = True
    bpy.ops.object.modifier_apply(modifier='wn')
    me.calc_loop_triangles()
    tris = len(me.loop_triangles)
    if job.get('split') and mode == 'hulls':
        # one object per armour piece: p<id> (its right or centre half), p<id>_L (the mirrored left copy)
        rl = [a.value for a in me.attributes['region'].data]
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
        groups = {}
        for p_ in me.polygons: groups.setdefault(rl[p_.index], []).append(p_.index)
        src = ob
        made = []
        for rid, fl in groups.items():
            bm2 = bmesh.new(); bm2.from_mesh(me)
            bm2.faces.ensure_lookup_table()
            keep = set(fl)
            bmesh.ops.delete(bm2, geom=[f for f in bm2.faces if f.index not in keep], context='FACES')
            bmesh.ops.delete(bm2, geom=[v for v in bm2.verts if not v.link_faces], context='VERTS')
            m2 = bpy.data.meshes.new('p'); bm2.to_mesh(m2); bm2.free()
            for mt in me.materials: m2.materials.append(mt)
            o2 = bpy.data.objects.new('p%03d' % (rid % 100000) + ('_L' if rid >= 100000 else ''), m2)
            bpy.context.scene.collection.objects.link(o2); made.append(o2)
        bpy.data.objects.remove(src)
        for o2 in made:
            if 'region' in o2.data.attributes: o2.data.attributes.remove(o2.data.attributes['region'])
        bpy.ops.object.select_all(action='DESELECT')
        for o2 in made: o2.select_set(True)
    else:
        me.attributes.remove(me.attributes['region'])
    bpy.ops.export_scene.gltf(filepath=job['out'], use_selection=True, export_format='GLB')
    print('CLEAN', json.dumps({'out': job['out'], 'k': job.get('k', 1400), 'tris': tris, 'mirror_x': round(float(c), 3),
                               'mean_move': round(mean_move, 4), 'clamped': clamped,
                               'frame_regions': sum(tone.values()) if paint else 0, 'secs': round(time.time() - t0, 1)}))


for job in CFG['jobs']:
    run(job)
