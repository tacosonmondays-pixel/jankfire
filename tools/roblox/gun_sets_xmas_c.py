# CHRISTMAS SKINS, pair C (4 Dec 2026, the owner: "various skins instead of a set"; one theme a skin, two colours and
# one accent, big sculpted add-ons fused into the gun, textures for the material reads, no text anywhere). The approved
# block-outs: side-session-notes/<session>/event-xmas/xmas-skins-concept-8.jpg; the style brief XMAS-STYLE-BRIEF.md.
#   ar@ar_gingerbread    GINGERBREAD  Assault Rifle  EPIC  (mid tier: a new model)
#       the rifle baked from gingerbread: every mass a soft, puffy slab of dough with rounded baked edges (one moulded
#       skin, the parts pressed together with real fillets), a BITE out of the stock's top back corner (tooth scallops,
#       a crumbly edge, the crumb showing). The icing in a hierarchy, piped by hand: royal icing flooded over the dust
#       cover and the stock's top with uneven drips down the sides; piping along the edges of the big panels (thinner on
#       grip and magazine, broken by the bite, blobs where lines start and stop, its foot flaring into the dough); glue
#       beads along every join; a bead border down the handguard; wandering waves on the receiver and stock, dots by the
#       butt; bands round the brake; the magazine's foot dipped in icing with a drip edge; squat red sugared gumdrops each
#       set in a dab of icing. Texture: a gingerbread bake (warm brown, golden patches, toasted darker on every edge, a
#       few dark speckles and pale flecks, lighter crumb in the bite), matte icing, sugar on the gumdrops. A red
#       hard-candy rear ring on a gingerbread stem, a gingerbread front post with an icing dot; a chocolate trigger.
#   smg@smg_evergreen    EVERGREEN    SMG            RARE  (basic tier: the base SMG, parts swapped and trims)
#       the live SMG in one pine green (its receiver, cover and handguard re-cut with soft edges on their own
#       outlines), bark-brown wooden grip and stock moulded soft (long grain with a few knots on the sides, end-grain
#       rings on the butt); a cut pine branch laid low along the receiver's upper left flank (seven sprigs of broad flat
#       needles in a darker green, short needles along the bough), tied on with knotted twine; two red baubles on fluted
#       gold caps (a round one hanging by its loop from the flank sprig, a teardrop under the handguard's nose); a thick
#       puffy gold star as the front sight in a cup on a topper spike; gold rivets.
# Every skin keeps its gun's CONTRACT (gunskin_kit.py): the live gun's spots, the moving nodes (mag, charge) where the
# base has them, about its size, wrap zones in the piece names (_wzA the big shell, _wzB dark, _wzN trims).
#
#   build (JF_EXTRA loads this file into gun_set's SKINS; gun_set wraps the builder in gun_zfix and its export() is
#   this file's textured bake):
#     JF_EXTRA=gun_sets_xmas_c blender -b --factory-startup -P tools/roblox/gun_set.py -- <out_dir> ar@ar_gingerbread smg@smg_evergreen
#     blender -b --factory-startup -P tools/roblox/gun_sets_xmas_c.py -- <out_dir> [key ...]         (the same, on its own)
#   check:
#     JF_EXTRA=gun_sets_xmas_c blender -b --factory-startup -P tools/roblox/gun_check.py -- ar@ar_gingerbread smg@smg_evergreen
#   renders (the baked K.glb, route T, on a dark ground: _34, _front, _inhand, _card, _previewcard):
#     blender -b --factory-startup -P tools/roblox/gun_sets_xmas_c.py -- render <glb_dir> <out_dir> [key ...]
#
# THE BAKE (bake_xmas): artist_kit.bake_gun's atlas bake (AO, the soft top-down gradient, edges), plus each slot's
# MATERIAL painted in from baked position and normal maps (numpy value noise, no node trees): gingerbread, icing,
# gumdrop sugar, pine paint, wood grain and end grain, needles, brushed gold. Gingerbread's edges are TOASTED (darker,
# warmer) instead of lifted. Writes K_color.png (route T: K.glb wears it), K_shade.png (route S: the material's light
# and dark folded into the shade overlay), K_ao.png, K_sh.glb, K_bake.json, like bake_gun.
#
# For holds.json (the hold session's file; not edited here): smg_evergreen's upright sprigs rise beside the aim line
# (left of it, never across it); to keep the aimed view clean:
#   "smg": ads.skins.smg_evergreen = {"hide": ["sprig_wzN"]}   (the garland: needles, bark and twine)
import sys, os, math, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
import gunkit
from gunkit import P, raked
import artist_kit as AK
from artist_kit import ArtGun, SG, outline, path, rrect, prism, xprism, cyl, tube, curve_slab, curve_sweep, cut, soft
import sdf_kit as S

HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------------------------------------ the skins' rows
META = {
    'ar@ar_gingerbread': {'name': 'Gingerbread', 'weapon': 'ar', 'rarity': 'epic', 'tier': 'mid', 'event': 'xmas'},
    'smg@smg_evergreen': {'name': 'Evergreen', 'weapon': 'smg', 'rarity': 'rare', 'tier': 'basic', 'event': 'xmas'},
}

# the palettes (a step calmer and darker than they look in Blender: the game's lamps push warm colours to orange)
GINGER, ICING, GUM, CHOC, CANDY = '7d4a25', 'e4d7c0', 'b52a33', '3a2418', '9c1b25'
PINE, PINEDK, BARK, BARKD, NEEDLE, GOLD, RED, BLACKG, TWINE = '2f5a37', '1c3323', '6a4a2c', '34231a', '2c5e36', 'a8853e', 'b0262f', '18201a', '9c8660'

# effects notes for the effects session (none needed: an epic and a rare carry no idle effects)
FX = {}


# ================================================================================================ distance fields
# sdf_kit's moulded skins, with every field carrying the box its shape lies in, so a union of hundreds of parts
# (piping, beads, needles) evaluates each part only near its box; nets_fast samples the field coarse first and exactly
# only near the surface (a whole rifle at 1 mm in memory a laptop has). The surface, the paint and the decimate are
# sdf_kit.mesh_paint's own.
BIG = 1.0
MARGIN = 0.0065   # (a union's lower bound never under this: footed() reads distances up to its reach as true)
from concurrent.futures import ThreadPoolExecutor
POOL = ThreadPoolExecutor(max_workers=max(2, min(12, (os.cpu_count() or 4) // 2)))   # (numpy lets go of the GIL)


class Fd:
    """a distance field (weapon frame, metres): f(p (N, 3)) -> (N,), negative inside, and its shape's box"""
    __slots__ = ('f', 'lo', 'hi', 'inner')

    def __init__(self, f, lo, hi):
        self.f = f; self.lo = np.asarray(lo, float); self.hi = np.asarray(hi, float); self.inner = None

    def __call__(self, p): return self.f(p)


def threaded(fd, chunk=12000):
    """the same field, a big batch of points split over the thread pool"""
    def f(p):
        if len(p) <= chunk: return fd(p)
        return np.concatenate(list(POOL.map(fd, [p[i:i + chunk] for i in range(0, len(p), chunk)])))
    out = Fd(f, fd.lo, fd.hi); out.inner = fd
    return out


def _boxd(p, lo, hi):
    return S._len(np.maximum(np.maximum(lo - p, p - hi), 0.0))


def U(*fs, k=0.0, m=None):
    """the smooth union (fillet k) of boxed fields; each is evaluated only within its box + m, elsewhere its box's
       distance stands in (a lower bound)"""
    fs = [f for f in fs if f is not None]
    if len(fs) == 1: return fs[0]
    if len(fs) > 8:   # (many fields: a tree of boxes, a few at each level)
        lo_ = np.min([f.lo for f in fs], 0); hi_ = np.max([f.hi for f in fs], 0)
        ax = int(np.argmax(hi_ - lo_))
        fs = sorted(fs, key=lambda f: f.lo[ax] + f.hi[ax])
        n = len(fs); g_ = 4 if n <= 32 else 6
        fs = [U(*fs[i * n // g_:(i + 1) * n // g_], k=k, m=m) for i in range(g_)]
    m = max(3.0 * k, MARGIN) if m is None else max(m, MARGIN)
    lo = np.min([f.lo for f in fs], 0); hi = np.max([f.hi for f in fs], 0)
    ax = int(np.argmax(hi - lo))
    wins = [(c, c.lo[ax] - m, c.hi[ax] + m) for c in fs]

    def f(p):
        # every point starts at a lower bound (its distance to the whole box, at least m: a point further than m outside
        # every child's box is at least that far from all of them); each child is evaluated only on the points inside
        # its own box + m, found through the points sorted along the long axis
        d = np.maximum(_boxd(p, lo, hi), m)
        if len(p) < 64:
            for c, _, _ in wins:
                sel = np.nonzero(np.all((p > c.lo - m) & (p < c.hi + m), 1))[0]
                if len(sel): d[sel] = S.smin(d[sel], c(p[sel]), k)
            return d
        order = np.argsort(p[:, ax], kind='stable')
        key = p[order, ax]
        for c, a0, a1 in wins:
            i0 = np.searchsorted(key, a0); i1 = np.searchsorted(key, a1, 'right')
            if i1 <= i0: continue
            idx = order[i0:i1]
            q = p[idx]
            idx = idx[np.all((q > c.lo - m) & (q < c.hi + m), 1)]
            if len(idx): d[idx] = S.smin(d[idx], c(p[idx]), k)
        return d
    return Fd(f, lo, hi)


def carve(a, b, k=0.0):
    """b taken out of a (the edge rounded k)"""
    m = max(3.0 * k, 0.003)

    def f(p):
        da = a(p)
        sel = np.all((p > b.lo - m) & (p < b.hi + m), 1)
        db = _boxd(p, b.lo, b.hi)
        if sel.any(): db[sel] = b(p[sel])
        return -S.smin(-da, db, k)
    return Fd(f, a.lo, a.hi)


def clip(a, cut_f, lo=None, hi=None):
    """a where cut_f(p) < 0 (a plain intersection with any field, e.g. a wavy half space)"""
    return Fd(lambda p: np.maximum(a(p), cut_f(p)), a.lo if lo is None else lo, a.hi if hi is None else hi)


def fslab(poly, hx, r, x0=0.0, bulge=0.0, ramp=0.025, grow=0.0):
    """a side-view polygon [(z, y)] pushed out +-hx across x (about x0), every edge rounded r (its convex side-view
       corners too: a cookie cut out and baked). bulge: the two broad faces swell out this much toward their middles
       (over `ramp` in from the edge): puffy baked dough. hx may be a function (z, y) -> half width (a taper). grow:
       the side outline grown out this much (a coat over a slab: with hx + grow and r + grow, it stands grow off it)"""
    p2 = S.polygon2(poly)
    zs = [q[0] for q in poly]; ys = [q[1] for q in poly]
    hmax = hx if not callable(hx) else float(np.max(hx(np.array(zs), np.array(ys))))
    lo = (x0 - hmax - bulge, min(ys) - grow, min(zs) - grow); hi = (x0 + hmax + bulge, max(ys) + grow, max(zs) + grow)

    def f(p):
        d2 = p2(p[:, 2], p[:, 1]) + r - grow
        e = (hx(p[:, 2], p[:, 1]) if callable(hx) else hx) - r
        if bulge:
            t = np.clip(-d2 / ramp, 0.0, 1.0)
            e = e + bulge * t * t * (3 - 2 * t)
        dx = np.abs(p[:, 0] - x0) - e
        w0 = np.maximum(d2, 0.0); w1 = np.maximum(dx, 0.0)
        return np.minimum(np.maximum(d2, dx), 0.0) + np.sqrt(w0 * w0 + w1 * w1) - r
    return Fd(f, lo, hi)


def _segs(P_, R_):
    A, B, RA, RB = P_[:-1], P_[1:], R_[:-1], R_[1:]

    def f(p):
        d = np.full(len(p), BIG)
        for a, b, ra, rb in zip(A, B, RA, RB):
            ba = b - a; L2 = max(float(ba @ ba), 1e-14)
            pa = p - a
            h = np.clip((pa @ ba) / L2, 0.0, 1.0)
            d = np.minimum(d, S._len(pa - h[:, None] * ba) - (ra + (rb - ra) * h))
        return d
    return f


def ftube(pts, radii, chunk=8):
    """a round tube through the points [(x, y, z)], its radius per point (round ends): piping, a twig, a guard"""
    pts = np.asarray(pts, float)
    radii = np.broadcast_to(np.asarray(radii, float), (len(pts),)).copy()
    parts = []
    for i in range(0, len(pts) - 1, chunk):
        P_ = pts[i:i + chunk + 1]; R_ = radii[i:i + chunk + 1]
        parts.append(Fd(_segs(P_, R_), P_.min(0) - R_.max(), P_.max(0) + R_.max()))
    return U(*parts, k=0.0, m=0.002)


def fball(c, r):
    c = np.asarray(c, float)
    return Fd(lambda p: S._len(p - c) - r, c - r, c + r)


def fcone(a, b, ra, rb):
    """a round cone: spheres ra at a and rb at b, swept (a gumdrop, a needle)"""
    a = np.asarray(a, float); b = np.asarray(b, float)
    e = max(ra, rb)
    return Fd(S.capsule(a, b, ra, rb), np.minimum(a, b) - e, np.maximum(a, b) + e)


def frcyl(a, b, R, rr=0.0, flutes=0, fdepth=0.0):
    """a cylinder from a to b (radius R) with its two rims rounded rr; flutes: that many soft ridges round it"""
    a = np.asarray(a, float); b = np.asarray(b, float)
    ax = b - a; L = float(np.linalg.norm(ax)); ax = ax / L
    c = (a + b) / 2
    up = np.array([0.0, 1.0, 0.0]) if abs(ax[1]) < 0.9 else np.array([1.0, 0.0, 0.0])
    u = up - ax * (up @ ax); u /= np.linalg.norm(u); v = np.cross(ax, u)

    def f(p):
        q = p - c; t = q @ ax
        w = q - t[:, None] * ax
        rad = S._len(w)
        Rr = R
        if flutes:
            ang = np.arctan2(w @ v, w @ u)
            Rr = R - fdepth * (0.5 - 0.5 * np.cos(flutes * ang))
        dx = rad - (Rr - rr); dy = np.abs(t) - (L / 2 - rr)
        return np.minimum(np.maximum(dx, dy), 0.0) + np.sqrt(np.maximum(dx, 0) ** 2 + np.maximum(dy, 0) ** 2) - rr
    e = R + L / 2
    return Fd(f, c - e, c + e)


def fbox(lo, hi, r):
    """a box with every edge rounded r"""
    lo = np.asarray(lo, float); hi = np.asarray(hi, float)
    c = (lo + hi) / 2; hb = (hi - lo) / 2 - r

    def f(p):
        q = np.abs(p - c) - hb
        return S._len(np.maximum(q, 0.0)) + np.minimum(q.max(1), 0.0) - r
    return Fd(f, lo, hi)


def ftorus(c, n, R, r):
    c = np.asarray(c, float); n = np.asarray(n, float); n = n / np.linalg.norm(n)

    def f(p):
        q = p - c; t = q @ n
        rad = S._len(q - t[:, None] * n)
        return np.sqrt((rad - R) ** 2 + t * t) - r
    e = R + r
    return Fd(f, c - e, c + e)


def fellip(c, r, rot=None):
    c = np.asarray(c, float); e = max(r)
    return Fd(S.ellipsoid(c, r, rot), c - e, c + e)


def blend(a, b, k):
    return Fd(lambda p: S.smin(a(p), b(p), k), np.minimum(a.lo, b.lo), np.maximum(a.hi, b.hi))


def nets_fast(f, lo, hi, h, K=4):
    """sdf_kit.nets (surface nets, the same grid, the same quads) for big shapes: the field on a grid K times coarser
       first, then exactly only where the coarse one says the surface may be near (a lower-bound field is safe:
       a sample skipped is surely on the side its estimate says); vertices and quads only for the cells the surface
       passes through"""
    f = f.inner if getattr(f, 'inner', None) is not None else f    # (the slices themselves go over the thread pool)
    lo = np.asarray(lo, float) - 2 * h; hi = np.asarray(hi, float) + 2 * h
    axes = [np.arange(lo[i], hi[i] + h, h) for i in range(3)]
    nx, ny, nz = (len(a) for a in axes)
    cn = [(len(a) - 1) // K + 2 for a in axes]
    cax = [lo[i] + K * h * np.arange(cn[i]) for i in range(3)]
    CY, CZ = np.meshgrid(cax[1], cax[2], indexing='ij')
    C = np.empty(cn, np.float64)

    def coarse(i):
        C[i] = f(np.stack([np.full(CY.size, cax[0][i]), CY.ravel(), CZ.ravel()], 1)).reshape(cn[1], cn[2])
    list(POOL.map(coarse, range(cn[0])))
    F = np.empty((nx, ny, nz), np.float32)
    jy = np.arange(ny) / K; y0 = np.floor(jy).astype(int); ty = (jy - y0)[:, None]
    jz = np.arange(nz) / K; z0 = np.floor(jz).astype(int); tz = (jz - z0)[None, :]
    Y, Z = np.meshgrid(axes[1], axes[2], indexing='ij')
    band = 2.2 * K * h

    def fine(i):
        xi = i / K; x0 = int(xi); tx = xi - x0
        S2 = C[x0] * (1 - tx) + C[x0 + 1] * tx
        A = S2[y0][:, z0]; B = S2[y0 + 1][:, z0]; Cc = S2[y0][:, z0 + 1]; D = S2[y0 + 1][:, z0 + 1]
        Fi = (A * (1 - ty) + B * ty) * (1 - tz) + (Cc * (1 - ty) + D * ty) * tz
        near = np.abs(Fi) < band
        if near.any():
            Fi[near] = f(np.stack([np.full(int(near.sum()), axes[0][i]), Y[near], Z[near]], 1))
        F[i] = Fi
    list(POOL.map(fine, range(nx)))
    ins = F < 0
    corners = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    sl = lambda a, b, c: ins[a:nx - 1 + a, b:ny - 1 + b, c:nz - 1 + c]
    anyin = sl(0, 0, 0).copy(); allin = anyin.copy()
    for a, b, c in corners[1:]:
        v = sl(a, b, c); anyin |= v; allin &= v
    has = anyin & ~allin
    del anyin, allin
    cells = np.argwhere(has)
    idx = np.full(has.shape, -1, np.int32); idx[has] = np.arange(len(cells))
    acc = np.zeros((len(cells), 3)); cnt = np.zeros(len(cells))
    edges = [(a, b) for a in corners for b in corners if a < b and sum(abs(a[t] - b[t]) for t in range(3)) == 1]
    for a, b in edges:
        fa = F[cells[:, 0] + a[0], cells[:, 1] + a[1], cells[:, 2] + a[2]].astype(np.float64)
        fb = F[cells[:, 0] + b[0], cells[:, 1] + b[1], cells[:, 2] + b[2]].astype(np.float64)
        m = (fa < 0) != (fb < 0)
        t = np.where(m, fa / np.where(m, fa - fb, 1.0), 0.0)
        pa, pb = np.array(a, float), np.array(b, float)
        acc += np.where(m[:, None], pa + t[:, None] * (pb - pa), 0.0)
        cnt += m
    verts = lo + (cells + acc / cnt[:, None]) * h
    quads = []
    ex = ins[:-1, :, :] != ins[1:, :, :]
    i, j, k = np.nonzero(ex)
    ok = (j > 0) & (j < ny - 1) & (k > 0) & (k < nz - 1); i, j, k = i[ok], j[ok], k[ok]
    q = np.stack([idx[i, j - 1, k - 1], idx[i, j, k - 1], idx[i, j, k], idx[i, j - 1, k]], 1)
    quads.append(np.where(ins[i, j, k][:, None], q, q[:, ::-1]))
    ey = ins[:, :-1, :] != ins[:, 1:, :]
    i, j, k = np.nonzero(ey)
    ok = (i > 0) & (i < nx - 1) & (k > 0) & (k < nz - 1); i, j, k = i[ok], j[ok], k[ok]
    q = np.stack([idx[i - 1, j, k - 1], idx[i - 1, j, k], idx[i, j, k], idx[i, j, k - 1]], 1)
    quads.append(np.where(ins[i, j, k][:, None], q, q[:, ::-1]))
    ez = ins[:, :, :-1] != ins[:, :, 1:]
    i, j, k = np.nonzero(ez)
    ok = (i > 0) & (i < nx - 1) & (j > 0) & (j < ny - 1); i, j, k = i[ok], j[ok], k[ok]
    q = np.stack([idx[i - 1, j - 1, k], idx[i, j - 1, k], idx[i, j, k], idx[i - 1, j, k]], 1)
    quads.append(np.where(ins[i, j, k][:, None], q, q[:, ::-1]))
    return verts, np.concatenate(quads, 0)


def orient(bm, f):
    """every face of a moulded piece wound the way the field says is out (its normal along the field's gradient at its
       middle), and the shading normals set again from the field. (sdf_kit leaves the winding to recalc_face_normals,
       which guesses wrong on thin fused parts, a needle or a piping foot: a face wound inward is culled in Roblox)"""
    bm.faces.ensure_lookup_table(); bm.normal_update()
    if not len(bm.faces): return bm
    c = S._W(np.array([tuple(fc.calc_center_median()) for fc in bm.faces]))
    nrm = S._W(np.array([tuple(fc.normal) for fc in bm.faces]))
    gr = S._grad(f, c, 1e-4)
    flip = [fc for fc, d in zip(bm.faces, (nrm * gr).sum(1)) if d < 0]
    if flip: bmesh.ops.reverse_faces(bm, faces=flip)
    me = bpy.data.meshes.new('orient'); bm.to_mesh(me); bm.free()
    v = S._W(np.array([tuple(x.co) for x in me.vertices]))
    gv = S._grad(f, v, 1e-4); gv /= np.maximum(S._len(gv), 1e-12)[:, None]
    for p_ in me.polygons: p_.use_smooth = True
    me.normals_split_custom_set_from_vertices([tuple(x) for x in S._P(gv)])
    out = bmesh.new(); out.from_mesh(me); bpy.data.meshes.remove(me)
    return out


def mould(g, layers, h=0.001, tris=6000, name='mould', hold=(), lo=None, hi=None, relax=0):
    """ONE moulded skin into g.pieces, painted by part. layers: [(k, kin, [(piece, field), ...]), ...] (or a 4th item
       'carve': the layer's fields taken OUT of everything before, its cut faces painted as its pieces): each layer's
       fields are joined among themselves with fillet kin and onto everything before with fillet k. Each face is painted
       as the piece of the part field nearest it. Pieces of one name are merged with what g already has"""
    whole = None
    comps = []
    for layer in layers:
        k, kin, parts = layer[:3]
        op = layer[3] if len(layer) > 3 else 'join'
        lf = U(*[fd for _, fd in parts], k=kin)
        if whole is None: whole = lf
        elif op == 'carve': whole = carve(whole, lf, k)
        else: whole = blend(whole, lf, k)
        comps += list(parts)
    labels = []
    for pc, _ in comps:
        if pc not in labels: labels.append(pc)
    li = [labels.index(pc) for pc, _ in comps]
    fields = [fd for _, fd in comps]

    def cls(p):
        best = np.full(len(p), np.inf); lab = np.zeros(len(p), int)
        order = np.argsort(p[:, 2], kind='stable'); key = p[order, 2]
        for n_, fd in enumerate(fields):
            i0 = np.searchsorted(key, fd.lo[2] - 0.004); i1 = np.searchsorted(key, fd.hi[2] + 0.004, 'right')
            if i1 <= i0: continue
            idx = order[i0:i1]; q = p[idx]
            idx = idx[np.all((q > fd.lo - 0.004) & (q < fd.hi + 0.004), 1)]
            if not len(idx): continue
            v = np.abs(fd(p[idx]))
            up = v < best[idx]
            best[idx[up]] = v[up]; lab[idx[up]] = li[n_]
        return lab
    lo = whole.lo - 0.004 if lo is None else np.asarray(lo)
    hi = whole.hi + 0.004 if hi is None else np.asarray(hi)
    old = S.nets
    S.nets = nets_fast
    t0 = time.time()
    try:
        out = S.mesh_paint(threaded(whole), threaded(Fd(cls, lo, hi)) if len(labels) > 1 else (lambda p: np.zeros(len(p), int)),
                           labels, lo, hi, h=h, tris=tris, name=name, hold=hold, relax_steps=relax)
    finally:
        S.nets = old
    wt = threaded(whole)
    out = {lab: orient(bm, wt) for lab, bm in out.items()}
    for lab, bm in out.items():
        node, slot = lab.split('__')
        g.slots[slot]
        key = (node, slot)
        if hasattr(g, 'organic'): g.organic.add(lab)
        if key in g.pieces:
            me = bpy.data.meshes.new('mm'); bm.to_mesh(me); bm.free()
            g.pieces[key].from_mesh(me); bpy.data.meshes.remove(me)
        else:
            g.pieces[key] = bm
    print('MOULD %s: %d pieces, %.1fs' % (name, len(out), time.time() - t0))
    return out


# ------------------------------------------------------------------------------------------------ paths
def _area(poly):
    n = len(poly)
    return sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n)) / 2


def inset(poly, d):
    """a closed polygon [(u, v)] moved in by d (out for d < 0), its corners mitred"""
    n = len(poly)
    s = 1.0 if _area(poly) > 0 else -1.0
    out = []
    for i in range(n):
        a, b, c = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        e0 = (b - a).normalized(); e1 = (c - b).normalized()
        n0 = Vector((-e0.y, e0.x)) * s; n1 = Vector((-e1.y, e1.x)) * s
        p0, p1 = b + n0 * d, b + n1 * d
        den = e0.x * e1.y - e0.y * e1.x
        if abs(den) < 1e-9: out.append((p0.x, p0.y)); continue
        t = ((p1 - p0).x * e1.y - (p1 - p0).y * e1.x) / den
        q = p0 + e0 * t
        out.append((q.x, q.y))
    return out


def convex(poly):
    n = len(poly); s = 1.0 if _area(poly) > 0 else -1.0
    out = []
    for i in range(n):
        a, b, c = poly[i - 1], poly[i], poly[(i + 1) % n]
        cr = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
        out.append(cr * s > 0)
    return out


def body_poly(corners, step=0.004):
    """the side outline of a dough slab from its corners [(z, y, R)]: R > 0 rounds that corner R in the side view (the
       slab's own edge round covers convex corners up to its r), 's' a smooth point"""
    return AK.outline([(z, y, (R if (isinstance(R, str) or R > 0) else 'c')) for z, y, R in corners], step)


def edge_path(corners, hx, r, rt, theta=40.0, x0=0.0, side=-1, step=0.004):
    """the line ALONG THE EDGE of a dough slab (fslab of body_poly(corners), hx, r) where the piping lies: on the
       rounded edge's shoulder `theta` degrees round from the broad face, the tube's middle 0.4 rt off the surface;
       on the side `side` (-1 left). returns [(x, y, z)] closed (first point repeated)"""
    st, ct = math.sin(math.radians(theta)), math.cos(math.radians(theta))
    rho = (r + 0.4 * rt) * st
    d = r - rho
    sparse = [(z, y) for z, y, _ in corners]
    q = inset(sparse, d)
    cv = convex(sparse)
    tags = []
    for (z, y, R), c in zip(corners, cv):
        if isinstance(R, str): tags.append(R); continue
        rc = (max(R, r) - d) if c else (R + d)
        tags.append(max(rc, 0.0008))
    pth = AK.outline([(u, v, t) for (u, v), t in zip(q, tags)], step)
    x = x0 + side * (hx - r + (r + 0.4 * rt) * ct)
    pts = [(x, v, u) for u, v in pth]
    return pts + [pts[0]]


def runs(pts, keep, closed=True):
    """the continuous runs of a path where keep((x, y, z)) holds (a closed path's run across its start is joined)"""
    flags = [bool(keep(p)) for p in pts]
    out, cur = [], []
    for p, f in zip(pts, flags):
        if f: cur.append(p)
        elif cur:
            out.append(cur); cur = []
    if cur:
        if closed and out and flags[0]:
            out[0] = cur + out[0]
        else:
            out.append(cur)
    return [r_ for r_ in out if len(r_) >= 2]


def piped(pts, rt, seed=0, wob=0.06):
    """a piped icing line along the path: a round tube of radius rt that swells and thins a little along its length,
       as a hand squeezes it (two slow waves, never the same twice)"""
    pts = np.asarray(pts, float)
    s = np.concatenate([[0.0], np.cumsum(S._len(pts[1:] - pts[:-1]))])
    ph = 1.7 * seed + 0.3
    rad = rt * (1 + wob * np.sin(2 * math.pi * s / 0.061 + ph) + 0.5 * wob * np.sin(2 * math.pi * s / 0.023 + 2.1 * ph))
    return ftube(pts, rad)


def footed(icing, dough, lift=0.0016, reach=0.0034, k=0.0014, depth=0.0045):
    """icing whose foot flares into the dough it lies on (one closed skin of its own, so no seam to hold): a pad hugging
       the dough's surface beside the icing, `lift` proud where it meets the icing and diving under the dough `reach`
       away from it, a few millimetres deep (a skin thinner than the sampling grid comes out non-manifold and the
       decimate cannot touch it), joined to the icing with a fillet k"""
    lo, hi = icing.lo - reach, icing.hi + reach

    def f(p):
        di = icing(p); dd = dough(p)
        t = lift * np.clip(1 - di / reach, 0, 1) - 0.0006
        pad = np.maximum(np.maximum(dd - t, di - reach), -dd - depth)
        return S.smin(di, pad, k)
    return Fd(f, lo, hi)


def sine_path(z0, z1, y, amp, periods, x, n=48, phase=0.0):
    return [(x, y + amp * math.sin(phase + 2 * math.pi * periods * i / n), z0 + (z1 - z0) * i / n) for i in range(n + 1)]


def gumdrop(c, n, rb, h, sink=0.003):
    """a gumdrop standing on a surface at c (its outward normal n): a rounded cone, the base rb, the top 0.55 rb round,
       h tall; and the dab of icing it is set in (a ring round its foot). returns (gum field, icing field)"""
    c = np.asarray(c, float); n = np.asarray(n, float); n = n / np.linalg.norm(n)
    rt = 0.64 * rb
    gum = fcone(c - n * sink, c + n * max(h - rt, 0.002), rb, rt)
    ring = ftorus(c + n * 0.0004, n, rb * 0.98, 0.0031)
    return gum, ring


# ================================================================================================ the textured bake
def _lin(hx_):
    return np.array([gunkit.lin(c) for c in gunkit.hex_rgb(hx_)])


def _hash(ix, iy, iz, seed):
    h = (ix * np.int64(73856093)) ^ (iy * np.int64(19349663)) ^ (iz * np.int64(83492791)) ^ np.int64(seed * 2654435761 % 2147483647)
    h = (h ^ (h >> 13)) * np.int64(1274126177)
    h = h ^ (h >> 16)
    return (h & 0xffffff).astype(np.float64) / float(0xffffff)


def vnoise(p, seed=0):
    """value noise in [0, 1] at points p (N, 3) (one lattice cell per unit)"""
    i = np.floor(p).astype(np.int64); f = p - i
    u = f * f * (3 - 2 * f)
    out = np.zeros(len(p))
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (u[:, 0] if dx else 1 - u[:, 0]) * (u[:, 1] if dy else 1 - u[:, 1]) * (u[:, 2] if dz else 1 - u[:, 2])
                out += w * _hash(i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz, seed)
    return out


def fbm(p, oct=3, seed=0):
    a, s, tot, out = 1.0, 1.0, 0.0, np.zeros(len(p))
    for o in range(oct):
        out += a * vnoise(p * s, seed + 17 * o); tot += a
        a *= 0.5; s *= 2.03
    return out / tot


def _sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# each material: (pos (N, 3) weapon frame, nrm (N, 3) weapon frame, base linear rgb) -> linear rgb (N, 3)
CRUMB = []   # (z, y, r): the tooth arcs of a bite (set by the bake from g.crumb): the crumb shows there
MAN = None   # (zc, yc, xface): the gingerbread man relief (set by the bake from g.man): baked darker than the stock


def m_gingerbread(p, n, c):
    m = 1 + 0.2 * (fbm(p * 22, 3, 1) - 0.5) + 0.06 * (fbm(p * 110, 2, 2) - 0.5)
    col = c[None, :] * m[:, None]
    warm = np.clip(fbm(p * 14, 2, 3) - 0.42, 0, 1)[:, None]          # golden-baked patches, a touch lighter and warmer
    col = col * (1 + 0.35 * warm * np.array([0.5, 0.32, 0.05])[None, :])
    dark = _sstep(0.9, 0.935, vnoise(p * 130, 4)) * _sstep(0.5, 0.68, fbm(p * 9, 2, 41))   # a few dark spice flecks, in patches
    col *= (1 - 0.4 * dark)[:, None]
    if CRUMB:
        d = np.min(np.stack([np.abs(np.hypot(p[:, 2] - z, p[:, 1] - y) - r) for z, y, r in CRUMB]), 0)
        cr = _sstep(0.0045, 0.0012, d)
        crumb = c[None, :] * np.array([1.4, 1.32, 1.18])[None, :] * (1 - 0.1 * _sstep(0.55, 0.8, vnoise(p * 300, 33)))[:, None]
        col = col * (1 - cr)[:, None] + crumb * cr[:, None]
    if MAN:
        zc, yc, xf = MAN
        on_ = _sstep(xf + 0.0024, xf + 0.0036, np.abs(p[:, 0])) * _sstep(0.0012, -0.0008, man_d2(man_shape(zc, yc), p[:, 2], p[:, 1]))
        col = col * (1 - 0.12 * on_)[:, None]
    return col


def m_icing(p, n, c):
    m = 1 + 0.035 * (fbm(p * 160, 2, 6) - 0.5)
    return c[None, :] * m[:, None]


def m_gumdrop(p, n, c):
    m = 1 + 0.06 * (fbm(p * 60, 2, 7) - 0.5)
    col = c[None, :] * m[:, None]
    sug = _sstep(0.62, 0.8, vnoise(p * 900, 8))                       # sugar crystals
    col = col + (np.array([0.75, 0.25, 0.25])[None, :] - col) * (0.3 * sug)[:, None]
    return col


def m_choc(p, n, c):
    return c[None, :] * (1 + 0.06 * (fbm(p * 80, 2, 9) - 0.5))[:, None]


def m_paint(p, n, c):
    m = 1 + 0.07 * (fbm(p * 22, 3, 10) - 0.5) + 0.03 * (vnoise(p * 260, 11) - 0.5)
    return c[None, :] * m[:, None]


def m_wood(p, n, c):
    """long grain along the gun (z) on the sides and top, end-grain rings on faces looking along the gun"""
    q = p * np.array([1.0, 1.0, 0.08])
    warp = fbm(q * 40, 3, 12)
    grain = np.sin(2 * math.pi * (p[:, 1] * 95 + p[:, 0] * 30 + warp * 3.2))
    lines = _sstep(0.55, 0.95, grain)
    streak = fbm(q * 160, 2, 13)
    m = 0.95 + 0.12 * (streak - 0.5) - 0.28 * lines
    fiss = _sstep(0.72, 0.82, fbm(q * np.array([90, 90, 90]), 2, 14))  # bark fissures
    m -= 0.18 * fiss
    # a few knots: on a coarse lattice (7 cm cells along the gun) about one cell in three holds one; the grain lines
    # bend round it and it shows as a dark oval with a ring or two
    cell = np.floor(p * np.array([1 / 0.05, 1 / 0.05, 1 / 0.07])).astype(np.int64)
    kn = np.zeros(len(p))
    for dz in (-1, 0, 1):
        for dy in (-1, 0, 1):
            cc = cell + np.array([0, dy, dz])
            has = _hash(cc[:, 0] * 0, cc[:, 1], cc[:, 2], 21) < 0.36
            ky = (cc[:, 1] + 0.2 + 0.6 * _hash(cc[:, 0] * 0, cc[:, 1], cc[:, 2], 22)) * 0.05
            kz = (cc[:, 2] + 0.2 + 0.6 * _hash(cc[:, 0] * 0, cc[:, 1], cc[:, 2], 23)) * 0.07
            rr = np.sqrt(((p[:, 1] - ky) / 0.0055) ** 2 + ((p[:, 2] - kz) / 0.011) ** 2)
            kn = np.maximum(kn, np.where(has, np.clip(1.6 - rr, 0, 1) * 0.6 + 0.4 * _sstep(0.55, 0.95, np.sin(2 * math.pi * rr * 0.9) * (rr < 2.6)), 0))
    m -= 0.3 * kn
    col = c[None, :] * m[:, None]
    end = _sstep(0.7, 0.85, np.abs(n[:, 2]))
    if end.any():
        cz = np.array([0.0, -0.04])
        rr = np.sqrt((p[:, 0] - cz[0]) ** 2 + (p[:, 1] - cz[1]) ** 2 * 1.4)
        rings = np.sin(2 * math.pi * (rr * 170 + 0.6 * fbm(p * 60, 2, 15)))
        rl = _sstep(0.4, 0.95, rings)
        endc = np.array([0.42, 0.27, 0.13]) * (1 - 0.32 * rl)[:, None] * (1 - 0.35 * _sstep(0.08, 0.02, np.abs(rr - 0.0)))[:, None]
        col = col * (1 - end)[:, None] + endc * end[:, None]
    return col


STEMS = None   # (N, 3) points along the garland's stems (set by the bake from g.stems): needle tips are lighter


def m_needle(p, n, c):
    if STEMS is not None and len(p):
        dmin = np.empty(len(p))
        for i0 in range(0, len(p), 4000):
            q = p[i0:i0 + 4000]
            dmin[i0:i0 + 4000] = np.sqrt(((q[:, None, :] - STEMS[None, :, :]) ** 2).sum(-1)).min(1)
        up = _sstep(0.006, 0.03, dmin)                                   # fresh lighter needle tips
    else:
        up = _sstep(0.036, 0.062, -p[:, 0])
    col = c[None, :] * (0.86 + 0.62 * up)[:, None]
    col = col * (1 + 0.1 * (fbm(p * 140, 2, 16) - 0.5))[:, None]
    col = col + (np.array([0.12, 0.24, 0.08])[None, :] - col) * (0.1 * up)[:, None]
    return col


def m_gold(p, n, c):
    br = fbm(p * np.array([300, 300, 25]), 2, 17)
    return c[None, :] * (1 + 0.14 * (br - 0.5))[:, None]


def m_bark(p, n, c):
    """rough dark bark: blotches and fine dark cracks"""
    m = 0.9 + 0.22 * (fbm(p * 160, 3, 25) - 0.5) - 0.3 * _sstep(0.66, 0.78, fbm(p * 420, 2, 26))
    return c[None, :] * m[:, None]


def m_twine(p, n, c):
    """twisted twine: lighter and darker strands winding across it"""
    tw = np.sin(2 * math.pi * ((p[:, 0] + p[:, 1]) * 150 + p[:, 2] * 190))
    return c[None, :] * (1 + 0.22 * tw + 0.06 * (fbm(p * 300, 2, 24) - 0.5))[:, None]


def m_plain(p, n, c):
    return c[None, :] * (1 + 0.03 * (fbm(p * 90, 2, 18) - 0.5))[:, None]


MATERIALS = {'gingerbread': m_gingerbread, 'icing': m_icing, 'gumdrop': m_gumdrop, 'choc': m_choc, 'paint': m_paint,
             'wood': m_wood, 'needle': m_needle, 'gold': m_gold, 'plain': m_plain, 'twine': m_twine, 'bark': m_bark}
TOAST = 0.82   # how much darker a gingerbread edge bakes (instead of the light edge line)


def atlas_x(objs, organic):
    """the atlas UVs: the kit's flat projections (artist_kit.atlas_uvs) on the hard pieces, Blender's smart projection on
       the moulded ones (a moulded skin cut into flat families falls into hundreds of crumbs that waste the atlas), then
       every island scaled to one texel density and packed together, turned where it fits better (route T's picture
       and route S's shells only: a wrap never reads these UVs). returns (texels per metre, atlas used, overlap)"""
    hard = [o for o in objs if o not in organic]
    if hard: AK.atlas_uvs(hard)
    for o in organic:
        me = o.data
        while len(me.uv_layers): me.uv_layers.remove(me.uv_layers[0])
        me.uv_layers.new(name='UVMap')
        bpy.ops.object.select_all(action='DESELECT')
        o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0, area_weight=0.0, scale_to_bounds=False)
        bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.context.scene.tool_settings.use_uv_select_sync = True
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, margin=0.0035, margin_method='FRACTION', shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')
    return AK._uv_stats(objs)


def bake_xmas(g, out_dir, ao=None):
    """artist_kit.bake_gun with each slot's material painted in (g.tex: slot -> MATERIALS key; g.toast: the slots whose
       edges bake darker). Same files, same routes"""
    os.makedirs(out_dir, exist_ok=True)
    t0 = time.time()
    ao = ao or AK.ao_reach(g)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    dev = AK._gpu()
    objs = g.to_scene()
    lo, hi = g.bounds()
    slotname = lambda o: o.data.materials[0].name.split('.')[0]

    def lum(h): return sum(w * gunkit.lin(c) for w, c in zip((0.2126, 0.7152, 0.0722), gunkit.hex_rgb(h)))
    painted = [o for o in objs if g.slots[slotname(o)]['kind'] == 'p' and lum(g.slots[slotname(o)]['color']) > 0.015]
    flat = [o for o in objs if o not in painted]
    density, used, over = atlas_x(painted, {o for o in painted if '%s__%s' % (o.name.split('.')[0], slotname(o)) in g.organic})
    w = bpy.data.worlds.new('w'); sc.world = w; w.light_settings.distance = ao
    bpy.ops.object.select_all(action='DESELECT')
    for o in painted: o.select_set(True)
    bpy.context.view_layer.objects.active = painted[0]
    N = AK.ATLAS
    keys = ('cover', 'albedo', 'mask1', 'mask2', 'pos', 'nrm', 'slot')
    imgs = {k: bpy.data.images.new(k, N, N, float_buffer=True) for k in keys}
    slots = sorted({slotname(o) for o in painted})
    lo_ = np.array(lo) - 0.01; span = (np.array(hi) + 0.01) - lo_

    def albedo(nodes, links, m):
        rgb = nodes.new('ShaderNodeRGB')
        rgb.outputs[0].default_value = m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value
        return rgb.outputs[0]

    def mask1(nodes, links, m):
        a = nodes.new('ShaderNodeAmbientOcclusion'); a.samples = 16; a.inputs['Distance'].default_value = ao
        geo = nodes.new('ShaderNodeNewGeometry')
        sn = nodes.new('ShaderNodeSeparateXYZ'); links.new(geo.outputs['Normal'], sn.inputs[0])
        up = nodes.new('ShaderNodeMapRange'); up.inputs['From Min'].default_value = -1; up.inputs['From Max'].default_value = 1
        links.new(sn.outputs['Z'], up.inputs['Value'])
        tc = nodes.new('ShaderNodeTexCoord'); sg = nodes.new('ShaderNodeSeparateXYZ')
        links.new(tc.outputs['Generated'], sg.inputs[0])
        hh = nodes.new('ShaderNodeMapRange'); links.new(sg.outputs['Z'], hh.inputs['Value'])
        c = nodes.new('ShaderNodeCombineXYZ')
        links.new(a.outputs['AO'], c.inputs['X']); links.new(up.outputs['Result'], c.inputs['Y']); links.new(hh.outputs['Result'], c.inputs['Z'])
        return c.outputs[0]

    def mask2(nodes, links, m):
        ai = nodes.new('ShaderNodeAmbientOcclusion'); ai.samples = 16; ai.inside = True; ai.only_local = True
        ai.inputs['Distance'].default_value = g.edge_d
        a = nodes.new('ShaderNodeAmbientOcclusion'); a.samples = 16; a.inputs['Distance'].default_value = 0.008
        c = nodes.new('ShaderNodeCombineXYZ')
        links.new(ai.outputs['AO'], c.inputs['X']); links.new(a.outputs['AO'], c.inputs['Y'])
        return c.outputs[0]

    def pos(nodes, links, m):
        # (Blender frame -> 0..1 over the gun's box: x_w = x, y_w = z_b, z_w = -y_b)
        geo = nodes.new('ShaderNodeNewGeometry')
        sp = nodes.new('ShaderNodeSeparateXYZ'); links.new(geo.outputs['Position'], sp.inputs[0])
        out = nodes.new('ShaderNodeCombineXYZ')
        for src, dst, k in (('X', 'X', 0), ('Z', 'Y', 1)):
            mr = nodes.new('ShaderNodeMapRange'); mr.clamp = False
            mr.inputs['From Min'].default_value = lo_[k]; mr.inputs['From Max'].default_value = lo_[k] + span[k]
            links.new(sp.outputs[src], mr.inputs['Value']); links.new(mr.outputs['Result'], out.inputs[dst])
        neg = nodes.new('ShaderNodeMath'); neg.operation = 'MULTIPLY'; neg.inputs[1].default_value = -1.0
        links.new(sp.outputs['Y'], neg.inputs[0])
        mr = nodes.new('ShaderNodeMapRange'); mr.clamp = False
        mr.inputs['From Min'].default_value = lo_[2]; mr.inputs['From Max'].default_value = lo_[2] + span[2]
        links.new(neg.outputs[0], mr.inputs['Value']); links.new(mr.outputs['Result'], out.inputs['Z'])
        return out.outputs[0]

    def nrm(nodes, links, m):
        geo = nodes.new('ShaderNodeNewGeometry')
        sp = nodes.new('ShaderNodeSeparateXYZ'); links.new(geo.outputs['Normal'], sp.inputs[0])
        out = nodes.new('ShaderNodeCombineXYZ')
        for src, dst, sgn in (('X', 'X', 1), ('Z', 'Y', 1), ('Y', 'Z', -1)):
            mr = nodes.new('ShaderNodeMapRange')
            mr.inputs['From Min'].default_value = -1 * sgn; mr.inputs['From Max'].default_value = 1 * sgn
            links.new(sp.outputs[src], mr.inputs['Value']); links.new(mr.outputs['Result'], out.inputs[dst])
        return out.outputs[0]

    def slot(nodes, links, m):
        rgb = nodes.new('ShaderNodeRGB')
        k = slots.index(m.name.split('.')[0]) if m.name.split('.')[0] in slots else 0
        rgb.outputs[0].default_value = ((k + 0.5) / 32.0, 0, 0, 1)
        return rgb.outputs[0]

    def cover(nodes, links, m):
        rgb = nodes.new('ShaderNodeRGB'); rgb.outputs[0].default_value = (1, 1, 1, 1)
        return rgb.outputs[0]

    sc.cycles.samples = 8
    # (every map baked with NO margin: Blender pads each object's bake over the whole picture, so on a shared atlas one
    # object's margin paints over another's small islands. Each map is padded here instead, every island growing a
    # 2-texel rim of its own values, and that rim counts as the island's own: an island smaller than a texel keeps its
    # own colour)
    AK._bake_emit(painted, imgs['cover'], cover, margin=0)
    for key, fn, smp in (('albedo', albedo, 8), ('pos', pos, 4), ('nrm', nrm, 4), ('slot', slot, 1),
                         ('mask1', mask1, AK.SAMPLES), ('mask2', mask2, AK.SAMPLES)):
        sc.cycles.samples = smp
        AK._bake_emit(painted, imgs[key], fn, margin=0)
    on0 = AK._pixels(imgs['cover'])[..., 0] > 0.5
    rim = lambda a: AK._pad(a, on0, n=2)
    A = rim(AK._pixels(imgs['albedo'])[..., :3])
    M1, M2 = rim(AK._pixels(imgs['mask1'])[..., :3]), rim(AK._pixels(imgs['mask2'])[..., :3])
    PO = rim(AK._pixels(imgs['pos'])[..., :3]) * span + lo_
    NO = rim(AK._pixels(imgs['nrm'])[..., :3]) * 2 - 1
    SLr = AK._pixels(imgs['slot'])[..., :1]
    SLr = np.where(on0[..., None], SLr, -1.0)
    for _ in range(2):   # (the slot index grows by the nearest island's own value, never an average of two)
        grow = SLr.copy()
        for sh in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            nb = np.roll(SLr, sh, axis=(0, 1))
            grow = np.where((grow < 0) & (nb >= 0), nb, grow)
        SLr = grow
    on = SLr[..., 0] >= 0
    SL = np.clip((np.maximum(SLr[..., 0], 0) * 32.0).astype(int), 0, len(slots) - 1)
    aom, upf, hgt = M1[..., 0], M1[..., 1], M1[..., 2]
    inside, crease = M2[..., 0], M2[..., 1]
    edge = np.clip((0.86 - inside) / 0.5, 0, 1) ** 1.2
    # the material picture (linear), per slot
    global CRUMB, MAN, STEMS
    CRUMB = list(getattr(g, 'crumb', []))
    MAN = getattr(g, 'man', None)
    STEMS = getattr(g, 'stems', None)
    T = A.copy()
    valid = on
    for k, sname in enumerate(slots):
        sel = valid & (SL == k)
        if not sel.any(): continue
        base = _lin(g.slots[sname]['color'])
        fn = MATERIALS.get(g.tex.get(sname, 'plain'), m_plain)
        T[sel] = np.clip(fn(PO[sel], NO[sel], base), 0, 4)
    toast = np.zeros(on.shape, bool)
    for k, sname in enumerate(slots):
        if sname in g.toast: toast |= (SL == k)
    # compose as bake_gun: AO and the soft top-down gradient over the colours (linear), then the edge line (sRGB);
    # toasted slots get their edges darker and warmer instead
    shade = (1 - AK.AO_K * (1 - aom)) * (1 - AK.CREASE_K * (1 - crease))
    face = np.where(upf >= 0.5, AK.SIDE_ + (AK.TOP - AK.SIDE_) * ((upf - 0.5) * 2) ** 1.2,
                    AK.SIDE_ - (AK.SIDE_ - AK.BOTTOM) * ((0.5 - upf) * 2) ** 1.2)
    grad = face * (1 + AK.FALL * (hgt - 0.5))
    mult = shade * grad
    lumA = A[..., 0] * 0.2126 + A[..., 1] * 0.7152 + A[..., 2] * 0.0722
    mult = 1 + (mult - 1) * (1 + AK.DARK_K * np.clip((0.09 - lumA) / 0.05, 0, 1) - AK.LIGHT_K * np.clip((lumA - 0.25) / 0.25, 0, 1))
    mult = np.clip(mult * AK.MEAN / max(float(mult[on].mean()), 1e-3), AK.FLOOR, 1.12)
    tk = np.where(toast, (1 - TOAST * edge) * (1 + 0.12 * (1 - edge) * (aom > 0.9)), 1.0)
    T = T * tk[..., None]
    T = np.where(toast[..., None], T * (1 - 0.35 * edge[..., None] * np.array([0.0, 0.35, 0.6])), T)
    col = AK._srgb(T * mult[..., None])
    lift = np.where(toast, 0.0, edge * AK.LIFT)
    col = col + (1 - col) * lift[..., None]
    one = np.ones_like(aom)
    base_ = os.path.join(out_dir, g.name)
    AK._save_png(base_ + '_color.png', np.concatenate([AK._pad(np.clip(col, 0, 1), on), one[..., None]], axis=2))
    aoi = AK._pad(np.clip(1 - AK.AO_K * (1 - aom), 0, 1)[..., None], on)[..., 0]
    AK._save_png(base_ + '_ao.png', np.stack([aoi, aoi, aoi, one], axis=2), 'Non-Color')
    # ROUTE S: the material's own light and dark (its luminance against the flat colour) folded into the multiply
    lumT = T[..., 0] * 0.2126 + T[..., 1] * 0.7152 + T[..., 2] * 0.0722
    matk = np.clip(lumT / np.maximum(lumA, 1e-4), 0.3, 1.6)
    ms = mult * matk
    L = lift * 0.8 + np.clip(ms - 1.0, 0, 1) * 0.5
    al = np.clip((1 - np.minimum(ms, 1.0)) + L, 0, 1)
    cc = np.where(al > 1e-4, L / np.maximum(al, 1e-4), 0.0)
    AK._save_png(base_ + '_shade.png', AK._pad(np.stack([cc, cc, cc, al], axis=2), on))
    for im in imgs.values(): bpy.data.images.remove(im)
    # ---- ROUTE T: every painted slot wears the colour atlas; every material carries its flat colour
    cimg = bpy.data.images.load(base_ + '_color.png')
    for m in {o.data.materials[0] for o in objs}:
        m['jf_color'] = g.slots[m.name.split('.')[0]]['color']
    shared = {o.data.materials[0] for o in flat} & {o.data.materials[0] for o in painted}
    copies = {m: m.copy() for m in shared}
    for o in painted:
        if o.data.materials[0] in copies: o.data.materials[0] = copies[o.data.materials[0]]
    for m in {o.data.materials[0] for o in painted}:
        nt = m.node_tree
        tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = cimg
        nt.links.new(tn.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])
    root = bpy.data.objects.new(g.name, None); sc.collection.objects.link(root)
    meta = {'kind': 'weapon', 'id': g.name[2:], 'set': 'kit', 'lo': lo, 'hi': hi, 'spots': g.spots, 'baked': 'atlas'}
    root['jf'] = json.dumps(meta)
    for o in objs: o.parent = root
    AK._export(base_ + '.glb')
    pieces = {'%s__%s' % (o.name.split('.')[0], slotname(o)): sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs}
    # ---- ROUTE S: the pieces flat with no UVs, plus a shell per node on the atlas UVs wearing the shade overlay
    simg = bpy.data.images.load(base_ + '_shade.png')
    sm = bpy.data.materials.new('shade'); sm.use_nodes = True
    b = sm.node_tree.nodes['Principled BSDF']
    tn = sm.node_tree.nodes.new('ShaderNodeTexImage'); tn.image = simg
    sm.node_tree.links.new(tn.outputs['Color'], b.inputs['Base Color']); sm.node_tree.links.new(tn.outputs['Alpha'], b.inputs['Alpha'])
    b.inputs['Roughness'].default_value = 1.0
    sm['jf_color'] = '000000'
    try: sm.surface_render_method = 'BLENDED'
    except Exception: pass
    shells = {}
    want = getattr(g, 'shell', None)   # (route S shells only on these pieces "node_wzX__slot" or nodes; None = all)
    for o in painted:
        node = o.name.split('.')[0]
        if want is not None and '%s__%s' % (node, slotname(o)) not in want and node.split('_wz')[0] not in want: continue
        shells.setdefault(node.split('_wz')[0], bmesh.new()).from_mesh(o.data)
    shell_tris = 0
    for nodeb, bm in shells.items():
        bm.normal_update()
        for vt in bm.verts: vt.co += vt.normal * AK.SHELL
        me = bpy.data.meshes.new(nodeb + '_wzN'); bm.to_mesh(me); bm.free()
        me.materials.clear(); me.materials.append(sm)
        so = bpy.data.objects.new(nodeb + '_wzN', me); sc.collection.objects.link(so); so.parent = root
        n_ = sum(len(p.vertices) - 2 for p in me.polygons)
        pieces['%s_wzN__shade' % nodeb] = n_; shell_tris += n_
    for o in painted:
        o.data.uv_layers.remove(o.data.uv_layers[0])
    for m in {o.data.materials[0] for o in painted}:
        nt = m.node_tree
        for nd in [nd for nd in nt.nodes if nd.type == 'TEX_IMAGE']: nt.nodes.remove(nd)
    meta['baked'] = 'shell'; meta['id'] = g.name[2:] + '_sh'
    root['jf'] = json.dumps(meta); root.name = g.name + '_sh'
    AK._export(base_ + '_sh.glb')
    tris = g.tris()
    info = {'key': g.name[2:], 'tris': tris, 'shell_tris': shell_tris, 'pieces': pieces, 'lo': lo, 'hi': hi, 'spots': g.spots,
            'atlas': N, 'texels_per_m': round(density, 1), 'atlas_used': round(used, 3), 'uv_overlap': round(over, 4),
            'ao_distance': ao, 'device': dev, 'seconds': round(time.time() - t0, 1), 'shell_offset': AK.SHELL,
            'materials': dict(g.tex), 'toast': sorted(g.toast)}
    with open(base_ + '_bake.json', 'w') as fh: json.dump(info, fh, indent=1)
    print('BAKED %s on %s in %.1fs: %d tris (+%d shell), %.0f texels/m, atlas %.0f%% used, %.2f%% overlap' %
          (g.name, dev, time.time() - t0, tris, shell_tris, density, used * 100, over * 100))
    return base_ + '.glb', lo, hi, tris, len(g.pieces)


class XGun(ArtGun):
    """an ArtGun whose export() is the textured bake (tex: slot -> material, toast: slots with toasted edges)"""

    def __init__(self, name):
        super().__init__(name)
        self.tex = {}
        self.toast = set()
        self.edge_d = AK.EDGE_D
        self.organic = set()   # (the moulded pieces: smart-projected UVs in the atlas, not the kit's flat families)
        self.shell = None      # (route S: the pieces that get a shade shell; None = every painted piece)

    def export(self, out_dir):
        return bake_xmas(self, out_dir, ao=self.ao)


def keep(g, base, slots, drop=()):
    """the base gun's own pieces into the skin (a basic skin), every node but `drop`, slots renamed {base: skin}"""
    for (node, slot), bm in base.pieces.items():
        if node.split('_wz')[0] in drop: continue
        me = bpy.data.meshes.new('tmp')
        c = bm.copy(); c.to_mesh(me); c.free()
        g._bm('%s__%s' % (node, slots.get(slot, slot))).from_mesh(me)
        bpy.data.meshes.remove(me)


# ================================================================================ AR: GINGERBREAD (mid tier, epic)
def wave_path(z0, z1, y, amp, periods, x, n=60, seed=0.0):
    """a hand-piped wave along z on a face at x: its height and spacing wander a little (never an exact sine)"""
    out = []
    for i in range(n + 1):
        t = i / n
        a = amp * (1 + 0.3 * math.sin(2 * math.pi * 1.3 * t + seed) + 0.12 * math.sin(2 * math.pi * 3.1 * t + 2.3 * seed))
        ph = 2 * math.pi * periods * t + 0.35 * math.sin(2 * math.pi * 0.7 * t + 2 * seed)
        out.append((x, y + a * math.sin(ph) + 0.0015 * math.sin(2 * math.pi * 0.5 * t + seed), z0 + (z1 - z0) * t))
    return out


def _span(poly, y):
    """where a closed side outline [(z, y)] crosses the height y: (front z, back z)"""
    zs = []
    for i in range(len(poly)):
        (z0, y0), (z1, y1) = poly[i], poly[(i + 1) % len(poly)]
        if (y0 - y) * (y1 - y) <= 0 and y0 != y1: zs.append(z0 + (z1 - z0) * (y - y0) / (y1 - y0))
    return min(zs), max(zs)


def bead_loop(u0, u1, v0, v1, r, at, plane='xy'):
    """a glue bead's path round a rounded rectangle: in the x-y plane at z = at, or the x-z plane at y = at"""
    pts = AK.outline(rrect(u0, u1, v0, v1, r), 0.004)
    pts = pts + [pts[0]]
    return [(u, v, at) for u, v in pts] if plane == 'xy' else [(u, at, v) for u, v in pts]


def bold_line(pts, rt, seed=0, blob=1.45, lumps=3):
    """a BOLD hand-piped line: fat in its middle, thinning toward both ends, a few lumps where the hand paused, a blob
       where it began. returns [field]"""
    pts = np.asarray(pts, float)
    s_ = np.concatenate([[0.0], np.cumsum(S._len(pts[1:] - pts[:-1]))]); t = s_ / s_[-1]
    rng = np.random.RandomState(seed)
    bump = np.zeros_like(t)
    for _ in range(lumps):
        bump += rng.uniform(0.1, 0.2) * np.exp(-((t - rng.uniform(0.15, 0.85)) / 0.06) ** 2)
    rad = rt * (0.45 + 0.7 * np.sin(math.pi * np.clip(t, 0, 1)) ** 0.6) * (1 + bump)
    return [ftube(pts, rad), fball(pts[0], rt * blob * 0.8)]


MAN_S, MAN_P = 1.12, 0.0075   # the gingerbread man's scale, how far he stands proud of the stock


def man_shape(zc, yc, s=None):
    """a gingerbread man seen from the side [(kind, ...)]: a round head, a fat body, one arm waving up and one down, two
       legs a little apart (capsules and a circle in the (z, y) plane), MAN_S times his first size"""
    s = MAN_S if s is None else s
    P = lambda dz, dy: (zc + s * dz, yc + s * dy)
    return [('c', P(0, 0.04), 0.021 * s), ('s', P(0, 0.012), P(0, -0.05), 0.026 * s),
            ('s', P(0, 0.004), P(-0.04, 0.022), 0.0132 * s), ('s', P(0, 0.004), P(0.035, -0.012), 0.0132 * s),
            ('s', P(-0.011, -0.05), P(-0.024, -0.098), 0.0145 * s), ('s', P(0.011, -0.05), P(0.025, -0.097), 0.0145 * s)]


def man_d2(parts, z, y):
    """the 2D distance (z, y) to a man_shape"""
    d = None
    for pt in parts:
        if pt[0] == 'c':
            v = np.hypot(z - pt[1][0], y - pt[1][1]) - pt[2]
        else:
            (z0, y0), (z1, y1), r = pt[1], pt[2], pt[3]
            bz, by = z1 - z0, y1 - y0; L2 = bz * bz + by * by
            h = np.clip(((z - z0) * bz + (y - y0) * by) / L2, 0, 1)
            v = np.hypot(z - z0 - h * bz, y - y0 - h * by) - r
        d = v if d is None else np.minimum(d, v)
    return d


def fman(zc, yc, xface, proud=0.005, rr=0.0019):
    """the gingerbread man RELIEF moulded into both sides of a slab whose faces stand at +-xface: his outline raised
       `proud` off them, his edges rounded rr"""
    parts = man_shape(zc, yc)

    def f(p):
        q0 = man_d2(parts, p[:, 2], p[:, 1]) + rr
        q1 = np.abs(p[:, 0]) - (xface + proud) + rr
        return np.sqrt(np.maximum(q0, 0) ** 2 + np.maximum(q1, 0) ** 2) + np.minimum(np.maximum(q0, q1), 0) - rr
    e = xface + proud
    return Fd(f, (-e, yc - 0.14, zc - 0.07), (e, yc + 0.08, zc + 0.07))


def ar_gingerbread():
    """GINGERBREAD (mid: a new model). The rifle baked from gingerbread, ONE BIG IDEA a few bold strokes deep: soft,
       puffy dough slabs moulded into one skin (receiver with a stacked top layer, the raked grip, the two-tier handguard,
       the gas block, the buffer rod and the big stock cookie); A GINGERBREAD MAN RELIEF moulded into both sides of the
       stock (one arm waving), icing eyes, smile and buttons; A BITE out of the stock's top back corner (tooth scallops,
       the lighter crumb). The icing in a few bold, hand-piped strokes that swell and thin: royal icing poured over the
       dust cover (a gentle dome, three big drips), a scalloped eave piped along the receiver's flank, one wave along
       the handguard under its two big gumdrops, an icing rope for the trigger guard, the magazine's and the grip's feet
       dipped. Big red sugared gumdrops: two a side on the handguard, two on top. A plain dark barrel and brake, a small
       red hard-candy rear ring on a gingerbread stem, a gingerbread front post with an icing dot. The magazine (node
       mag) and the charging knob (node charge) as the live rifle's"""
    import gun_set
    g = XGun('w_ar@ar_gingerbread')
    g.spots = dict(gun_set.BUILD['ar']().spots)
    g.slot('ginger', GINGER); g.slot('icing', ICING); g.slot('gum', GUM); g.slot('choc', CHOC); g.slot('candy', CANDY)
    g.tex = {'ginger': 'gingerbread', 'icing': 'icing', 'gum': 'gumdrop', 'choc': 'choc', 'candy': 'plain'}
    g.toast = {'ginger', 'candy'}
    g.edge_d = 0.013
    g.shell = {'body_wzA__ginger', 'guard_wzA__ginger', 'stock_wzA__ginger'}   # (route S: the three big masses only)
    gunkit.use_style('C')
    SY, BY = g.spots['sight'][1], 0.015
    D, I, G = [], [], []                           # (piece, field): dough, icing, gum
    REC = ([(-0.198, 0.058, 0), (0.222, 0.058, 0), (0.222, -0.014, 0.014), (0.19, -0.042, 0), (0.02, -0.042, 0.004),
            (0.004, -0.062, 0), (-0.158, -0.062, 0), (-0.198, -0.032, 0)], 0.034, 0.011, 0.0036)
    COV = ([(-0.128, 0.046, 0), (0.248, 0.046, 0), (0.248, 0.092, 0), (-0.106, 0.092, 0), (-0.128, 0.072, 0)], 0.0285, 0.0095, 0.0)
    gp = raked(0.0961, -0.1014, 0.24, 0.066, -0.3, taper=0.005)
    GRP = ([(gp[0][0], gp[0][1], 0.016), (gp[1][0], gp[1][1], 0.016), (gp[2][0], gp[2][1], 0), (gp[3][0], gp[3][1], 0)], 0.027, 0.0115, 0.002)
    HG1 = ([(-0.494, -0.043, 0), (-0.214, -0.043, 0), (-0.194, -0.03, 0), (-0.194, 0.034, 0), (-0.494, 0.034, 0)], 0.039, 0.013, 0.0036)
    HG2 = ([(-0.47, 0.02, 0), (-0.198, 0.02, 0), (-0.198, 0.074, 0), (-0.452, 0.074, 0), (-0.47, 0.058, 0)], 0.03, 0.011, 0.0)
    GAS = ([(-0.55, -0.006, 0), (-0.486, -0.006, 0), (-0.486, 0.068, 0), (-0.536, 0.068, 0), (-0.55, 0.052, 0)], 0.024, 0.008, 0.0)
    STK = ([(0.284, -0.018, 0), (0.284, 0.078, 0.014), (0.462, 0.086, 0.016), (0.462, -0.156, 0.016), (0.394, -0.156, 0.012),
            (0.336, -0.042, 0.03)], 0.030, 0.013, 0.0026)
    # THE BITE out of the stock's top back corner: a round notch, clean tooth scallops round its rim
    BC = (0.474, 0.094)
    BITE = [(BC[0], BC[1], 0.034)] + [(BC[0] + 0.039 * math.cos(math.radians(a)), BC[1] + 0.039 * math.sin(math.radians(a)), r)
                                     for a, r in ((171, 0.0158), (203, 0.0166), (236, 0.0154), (267, 0.0162))]
    g.crumb = BITE
    BITEF = U(*[fcone((-0.06, y, z), (0.06, y, z), r, r) for z, y, r in BITE], k=0.0)

    def slab(spec):
        corners, hx, r, bu = spec
        return fslab(body_poly(corners), hx, r, bulge=bu)
    D.append(('body_wzA__ginger', slab(REC)))
    D.append(('body_wzA__ginger', slab(COV)))
    D.append(('body_wzA__ginger', slab(GRP)))
    gpth = [(0.0, y, z) for z, y in AK.path([(-0.004, -0.048, 'c'), (-0.007, -0.078, 's'), (0.006, -0.096, 's'), (0.03, -0.101, 's'),
                                              (0.06, -0.099, 's'), (0.082, -0.09, 'c')], 0.004)]
    D.append(('body_wzN__icing', ftube(gpth, 0.0082)))   # (the trigger guard: a rope of icing)
    D.append(('guard_wzA__ginger', slab(HG1)))
    D.append(('guard_wzA__ginger', slab(HG2)))
    D.append(('guard_wzA__ginger', slab(GAS)))
    D.append(('stock_wzA__ginger', fcone((0, 0.03, 0.212), (0, 0.03, 0.3), 0.025, 0.025)))
    D.append(('stock_wzA__ginger', slab(STK)))
    MZ, MY = 0.398, 0.0035                           # the gingerbread man filling the stock's sides
    xface = STK[1] + STK[3]
    D.append(('stock_wzA__ginger', fman(MZ, MY, xface, proud=MAN_P)))
    g.man = (MZ, MY, xface)
    mould(g, [(0, 0.004, D), (0.0022, 0.0, [('stock_wzA__ginger', BITEF)], 'carve')], h=0.0014, tris=3900, name='ar_dough')
    DOUGH = carve(U(*[fd for _, fd in D], k=0.004), BITEF, 0.0022)
    if os.environ.get('XMAS_DOUGH_ONLY'): return g    # (a debug hook: the dough skin alone, not finished)

    # ---- THE ICING, a few bold strokes
    FL = 0.0042   # (an icing coat stands this far off the dough: past gun_zfix's 0.02 studs, so its hidden twin is no pair)
    def drips(base, spec_l, spec_r):
        def f(p):
            y = base(p[:, 2]).copy()
            for side, spec in ((-1, spec_l), (1, spec_r)):
                on = (p[:, 0] < 0) if side < 0 else (p[:, 0] >= 0)
                for zc, depth, w, *_ in spec:
                    y = np.where(on, y - depth * np.exp(-((p[:, 2] - zc) / w) ** 2), y)
            return y - p[:, 1]
        return f
    cov_corners, cov_hx, cov_r, _ = COV
    COV_L = [(-0.104, 0.021, 0.0105, 0.001), (0.13, 0.017, 0.0095, 0.001)]   # (z, depth on the cover, width, run on below)
    COV_R = [(-0.004, 0.02, 0.01, 0.001)]                                     # (each ends over a swag's dip, clear of it)
    edge = lambda z: 0.0836 + 0.0022 * np.sin(np.asarray(z) * 41 + 0.6) + 0.0012 * np.sin(np.asarray(z) * 97 + 2.0)
    cov_coat = clip(fslab(body_poly(cov_corners), cov_hx + FL, cov_r + FL, grow=FL), drips(edge, COV_L, COV_R))
    crown = clip(fcone((0, 0.0828, -0.118), (0, 0.0828, 0.246), 0.0162, 0.0162), lambda p: 0.086 - p[:, 1])
    coat0 = U(cov_coat, crown, k=0.006)
    tongue = lambda p: p[:, 2] - (0.188 + 0.017 * (1 - np.clip(p[:, 0] / 0.034, -1, 1) ** 2))
    coat = Fd(lambda p: -S.smin(-coat0(p), -tongue(p), 0.004), coat0.lo, coat0.hi)
    spread = Fd(lambda p: coat(p) - 0.0013 * (0.6 * np.sin(p[:, 2] * 52 + 2.2 * np.sin(p[:, 0] * 70 + 0.4))
                                              + 0.4 * np.sin(p[:, 2] * 21 + 1.3)), coat.lo - 0.002, coat.hi + 0.002)
    I.append(('body_wzN__icing', spread))
    for side, spec in ((-1, COV_L), (1, COV_R)):
        for zc, depth, w, run in spec:
            y0 = float(edge(zc)) - depth
            xc, xm, xr = side * (cov_hx + FL - 0.0008), side * 0.0335, side * (REC[1] + REC[3] + 0.0018)
            pts = [(xc, y0 + 0.007, zc), (xc, 0.0628, zc + 0.0006), (xm, 0.0566, zc + 0.0012), (xr, 0.0505, zc + 0.0018),
                   (xr, 0.049 - run, zc + 0.0024)]
            I.append(('body_wzN__icing', ftube(pts, [0.0068, 0.006, 0.0056, 0.0058, 0.0064])))
            I.append(('body_wzN__icing', fball((xr + side * 0.0008, 0.049 - run - 0.002, zc + 0.0024), 0.0082)))
    # a scalloped eave piped along the receiver's flank, both sides: three swags, a blob at each cusp
    for side in (-1, 1):
        xs = side * (REC[1] + REC[3] + 0.0004)
        cusps = [-0.168, -0.052, 0.07, 0.19] if side < 0 else [-0.168, -0.06, 0.05, 0.19]
        pts = []
        for a, b_ in zip(cusps, cusps[1:]):
            dep = 0.016 + 0.05 * (b_ - a)
            for i in range(30):
                t = i / 30.0
                pts.append((xs, 0.049 - dep * abs(math.sin(math.pi * t)) ** 0.75, a + (b_ - a) * t))
        pts.append((xs, 0.049, cusps[-1]))
        I.append(('body_wzN__icing', bold_line(pts, 0.0054, seed=80 + side)[0]))
        for k, zc in enumerate(cusps):
            I.append(('body_wzN__icing', fball((xs, 0.049, zc), 0.0068 if k in (0, len(cusps) - 1) else 0.0058)))
    # one bold wave along the handguard, under its gumdrops (both sides)
    # the grip's foot dipped in icing
    gpoly = body_poly(GRP[0])
    def gripcut(p):
        return p[:, 1] - (-0.193 + 0.003 * np.sin(p[:, 2] * 160 + np.where(p[:, 0] < 0, 0.0, 1.7)))
    I.append(('body_wzN__icing', clip(fslab(gpoly, GRP[1] + GRP[3] + FL, GRP[2] + FL, grow=0.0058), gripcut)))
    # the gingerbread man's icing: two eyes, a smile, three buttons (both sides)
    for side in (-1, 1):
        xm = side * (xface + MAN_P + 0.0003)
        Sm = MAN_S
        for dz in (-0.0072, 0.0072):
            I.append(('stock_wzN__icing', fball((xm, MY + 0.045 * Sm, MZ + dz * Sm), 0.0036)))
        smile = [(xm, MY + Sm * (0.034 - 0.0045 * math.sin(math.pi * t)), MZ + Sm * (-0.0078 + 0.0156 * t)) for t in np.linspace(0, 1, 9)]
        I.append(('stock_wzN__icing', ftube(smile, 0.0024)))
        for dy, r_ in ((0.006, 0.0046), (-0.017, 0.0049), (-0.04, 0.0044)):
            I.append(('stock_wzN__icing', fball((xm, MY + dy * Sm, MZ), r_)))
        # icing cuffs across his wrists and ankles (a short zigzag each)
        for (za, ya), (zb, yb) in (((MZ - 0.04 * Sm, MY + 0.022 * Sm), (MZ, MY + 0.004 * Sm)), ((MZ + 0.035 * Sm, MY - 0.012 * Sm), (MZ, MY + 0.004 * Sm)),
                                   ((MZ - 0.024 * Sm, MY - 0.098 * Sm), (MZ - 0.011 * Sm, MY - 0.05 * Sm)),
                                   ((MZ + 0.025 * Sm, MY - 0.097 * Sm), (MZ + 0.011 * Sm, MY - 0.05 * Sm))):
            dz, dy = zb - za, yb - ya; Ln = math.hypot(dz, dy); dz, dy = dz / Ln, dy / Ln
            cz, cy = za + dz * 0.0095, ya + dy * 0.0095
            zig = [(xm, cy + dz * w + dy * (0.0028 if k % 2 else -0.0028), cz - dy * w + dz * (0.0028 if k % 2 else -0.0028))
                   for k, w in enumerate((-0.0125, -0.0042, 0.0042, 0.0125))]
            I.append(('stock_wzN__icing', ftube(zig, 0.0025)))
    # ---- big gumdrops, each set in a dab of icing: two a side on the handguard, two on the top (on the icing: no dab)
    def drop_on(piece_g, piece_i, c, n, rb, h, ring=True):
        gm, rg = gumdrop(c, n, rb, h)
        G.append((piece_g, gm))
        if ring: I.append((piece_i, rg))
    for side in (-1, 1):
        xg = side * (HG1[1] + HG1[3])
        drop_on('guard_wzN__gum', 'guard_wzN__icing', (xg, -0.002, -0.41 - 0.02 * side), (side, 0.18, 0.08 * side), 0.028, 0.03, ring=False)
    # (sunk in the top icing as broad domes: their tops (y 0.106) stay well under the aim line (y 0.114) and the front
    # post's tip, so nothing on the top blocks the sight picture)
    for z, y, rb, h, n in ((0.03, 0.0865, 0.026, 0.02, (0.05, 1, -0.03)), (-0.07, 0.0875, 0.019, 0.0185, (-0.04, 1, 0.03))):
        drop_on('body_wzN__gum', 'body_wzN__icing', (0, y, z), n, rb, h, ring=False)
    BUDGET = {'body_wzN__icing': 1440, 'stock_wzN__icing': 640, 'body_wzN__gum': 330, 'guard_wzN__gum': 420}
    for piece in BUDGET:
        parts = [fd for pc, fd in I + G if pc == piece]
        fld = U(*parts, k=0.0014)
        if piece.endswith('icing'): fld = footed(fld, DOUGH)
        mould(g, [(0, 0, [(piece, fld)])], h=0.0012 if piece.endswith('icing') else 0.001, tris=BUDGET[piece],
              name='ar_' + piece.split('__')[0] + '_' + piece.split('__')[1])
    # ---- the magazine (node mag: it drops from (0, -0.05, -0.105)): its own cookie, its foot dipped in icing
    MAG = ([(-0.165, -0.028, 0), (-0.172, -0.165, 's'), (-0.235, -0.298, 0.012), (-0.115, -0.31, 0.012), (-0.055, -0.165, 's'),
            (-0.045, -0.028, 0)], 0.028, 0.0095, 0.002)
    mpoly = body_poly(MAG[0], step=0.01)
    dough = fslab(mpoly, MAG[1], MAG[2], bulge=MAG[3])
    def dipcut(p):
        yb = -0.298 + (p[:, 2] + 0.235) / 0.12 * (-0.012) + 0.03
        return p[:, 1] - (yb + 0.003 * np.sin(p[:, 2] * 140 + np.where(p[:, 0] < 0, 0.6, 2.4)))
    coat = clip(fslab(mpoly, MAG[1] + 0.0042, MAG[2] + 0.0042, grow=0.0042), dipcut)
    mould(g, [(0, 0, [('mag_wzA__ginger', dough)])], h=0.0014, tris=600, name='ar_mag_dough')
    mould(g, [(0, 0, [('mag_wzN__icing', footed(coat, dough))])], h=0.0012, tris=460, name='ar_mag_icing')
    # ---- the charging knob on the right (node charge): a dough knob, an icing dot on its end
    mould(g, [(0, 0, [('charge_wzA__ginger', fbox((0.024, 0.026, 0.118), (0.056, 0.05, 0.162), 0.0085))]),
              (0.0012, 0, [('charge_wzN__icing', fball((0.0565, 0.038, 0.14), 0.0055))])], h=0.001, tris=320, name='ar_ginger_charge')
    # ---- a plain dark barrel and brake (chocolate-dark, a bore), out of the gas block
    g.put('barrel_wzB__choc', soft(cyl(0.024, (0, BY, -0.665), (0, BY, -0.53), sides=16), 0.002))
    brk = carve(frcyl((0, BY, -0.72), (0, BY, -0.652), 0.031, 0.006), frcyl((0, BY, -0.74), (0, BY, -0.69), 0.0115, 0.0), 0.002)
    mould(g, [(0, 0, [('barrel_wzB__choc', brk)])], h=0.0012, tris=380, name='ar_brake')
    dip = clip(carve(frcyl((0, BY, -0.7242), (0, BY, -0.652), 0.0352, 0.009), frcyl((0, BY, -0.75), (0, BY, -0.69), 0.0115, 0.0), 0.002),
               lambda p: (p[:, 2] + 0.7) - 0.004 * np.sin(np.arctan2(p[:, 1] - BY, p[:, 0]) * 3 + 0.7))
    mould(g, [(0, 0, [('barrel_wzN__icing', dip)])], h=0.0011, tris=380, name='ar_brake_icing')
    # ---- the sights (the live rifle's sight line): a small ring of red hard candy on a gingerbread stem at the back,
    # the gingerbread hooded post with an icing dot at the front; a gingerbread trigger
    SG.rifle_rear(g, 'sight_wzN__candy', 0.234, SY, 0.0922, w=0.026, stem_z=(0.2288, 0.2392), stem_piece='sight_wzN__ginger', sides=24)
    SG.rifle_front(g, 'sight_wzN__ginger', -0.515, SY, 0.066, w=0.032, dot_piece='dot_wzN__icing')
    g.put('body_wzN__ginger', curve_slab(outline([(0.026, -0.03, 'c'), (0.043, -0.03, 'c'), (0.041, -0.06, 's'), (0.037, -0.084, 0.006),
                                                  (0.027, -0.072, 0.004), (0.03, -0.055, 's')]), 0.012, 0.0025, res=2))
    return g.done()


# ===================================================================================== SMG: EVERGREEN (basic, rare)
def fblade(a, b, wa, wb, n, thick):
    """a broad tapered blade (a stylised pine needle) from a to b: wa wide at its foot tapering to wb at its round tip,
       flattened to `thick` across n (its flat faces look along n). The field is the round cone's in a space squashed
       across n, scaled back down (a lower bound: safe for the coarse pass)"""
    a = np.asarray(a, float); b = np.asarray(b, float)
    u = b - a; L = float(np.linalg.norm(u)); u /= L
    n = np.asarray(n, float); n = n - u * (u @ n); n /= np.linalg.norm(n)
    v = np.cross(n, u)
    sc = wa / (thick / 2)
    cone = S.capsule(np.zeros(3), np.array([L, 0.0, 0.0]), wa, wb)

    def f(p):
        q = p - a
        loc = np.stack([q @ u, q @ v, (q @ n) * sc], 1)
        return cone(loc) / sc
    e = max(wa, wb)
    return Fd(f, np.minimum(a, b) - e, np.maximum(a, b) + e)


GARLAND_Z = (0.07, -0.17)    # where the SMG's garland runs (its back end, its front end)


def bough_r(z):
    """the bough's radius at z: thick at its cut back end, tapering to its tip at the front, both ends rounded off"""
    z0, z1 = GARLAND_Z
    u = (z0 - z) / (z0 - z1)
    end = min(1.0, (z0 - z) / 0.012) * min(1.0, (z - z1) / 0.008 + 0.35)
    return (0.0092 - 0.0036 * u) * (0.55 + 0.45 * max(0.0, end))


def garland_path(z):
    """the garland's bough laid LOW along the receiver's upper left flank (the side the player sees, well under the aim
       line), at z, laid by hand (a slow wander), its inner side sunk a little in the flank"""
    t = 0.0 if z > -0.164 else min(1.0, (-0.164 - z) / 0.018)
    x = -(0.0232 + bough_r(z)) + 0.0007 * math.sin(60 * z) + 0.004 * t
    y = 0.019 + 0.0026 * math.sin(22 * z + 1.0) - 0.004 * t
    return np.array([x, y, z])


# THE GARLAND'S SPRIGS: (where on the bough (0 back .. 1 front), length, which way round the bough it reaches (degrees:
# 0 out to the left, negative down the left flank), how far it leans out of the bough's line (degrees)). Three flat fir
# sprays draping forward and down the flank, a little out to the left; the middle one carries the bauble; the lashings
# (z -0.054, -0.1625) bind the middle and front sprigs' feet
SPRIGS = [(0.0, 0.08, 2, 20), (0.5, 0.104, -58, 30), (0.955, 0.066, -20, 22)]
SPRAY_LOOK = [(0.0078, 0.86, 0.68), (0.0066, 1.08, 0.8), (0.0072, 0.94, 0.76)]   # (needle spacing, needle length, upper row)
BAUBLE_SPRIG = 0
SPRAY_N = np.array([-1.0, 0.3, 0.0]) / math.hypot(1.0, 0.3)   # the way a spray's flat face looks: out left, a touch up


def _frame(T):
    """a sideways (out-left) and an up axis square to a direction T"""
    Sx = np.array([-1.0, 0.0, 0.0]); Sx = Sx - T * (Sx @ T); Sx /= np.linalg.norm(Sx)
    Uy = np.cross(T, Sx); Uy *= np.sign(Uy[1]) if abs(Uy[1]) > 1e-6 else 1.0; Uy /= np.linalg.norm(Uy)
    return Sx, Uy


def sprig_stem(i):
    """the stem of sprig i: [(x, y, z)] from its foot on the bough to its tip, sagging a little"""
    z0, z1 = GARLAND_Z
    f, L, th, lean = SPRIGS[i]
    z = z0 + (z1 - z0) * f
    c = garland_path(z)
    T = np.array([0.0, 0.0, -1.0])
    Sx, Uy = _frame(T)
    a, l_ = math.radians(th), math.radians(lean)
    rd = Sx * math.cos(a) + Uy * math.sin(a)
    d = T * math.cos(l_) + rd * math.sin(l_)
    return [c + d * L * t - np.array([0, 0.003, 0]) * math.sin(math.pi * t) for t in np.linspace(0, 1, 7)]


def _needle(c, nd, ln, along, wa=0.0072, wb=0.0024, thick=0.0038):
    """one broad flat needle from c along nd, ln long, its flat faces square to the stem it grows from (along)"""
    flat = np.cross(nd, along)
    if np.linalg.norm(flat) < 1e-6: flat = np.cross(nd, [0, 1.0, 0])
    return fblade(c, c + nd * ln, wa, wb, flat, thick)


def _spray_axes(d):
    """a spray's row direction W (square to its stem d, in the spray's face, the upper side) and its face normal"""
    W = np.cross(SPRAY_N, d); W /= np.linalg.norm(W)
    if W[1] < 0: W = -W
    Nn = np.cross(d, W); Nn /= np.linalg.norm(Nn)
    if Nn @ SPRAY_N < 0: Nn = -Nn
    return W, Nn


def garland_field(seed=5):
    """THE PINE GARLAND laid low along the SMG's upper left flank, as a cut branch: a thick bark bough tapering to its
       tip, three FLAT FIR SPRAYS draping forward and down the flank (two rows of broad flat needles, one each side of
       the stem in the spray's plane, alternating, the upper row shorter so the spray hangs; a tuft at the tip), a short
       tuft over the bough's cut back end. returns (needles [(piece, field)], bark [(piece, field)])"""
    rng = np.random.RandomState(seed)
    z0, z1 = GARLAND_Z
    zs = np.linspace(z0, z1, 40)
    P_ = np.array([garland_path(z) for z in zs])
    bark = [('sprig_wzN__barkd', ftube(P_, np.array([bough_r(z) for z in zs])))]
    needles = []
    for i in range(len(SPRIGS)):
        st = np.array(sprig_stem(i))
        L = SPRIGS[i][1]
        bark.append(('sprig_wzN__barkd', ftube(st, np.linspace(0.0052, 0.0028, len(st)))))
        sp, lk, up = SPRAY_LOOK[i]
        n_st = max(6, int(L / sp))
        for k in range(n_st):
            t = 0.16 + 0.76 * k / (n_st - 1)
            j = min(int(t * 6), 5)
            c = st[j] + (st[j + 1] - st[j]) * (t * 6 - j)
            d = st[j + 1] - st[j]; d /= np.linalg.norm(d)
            W, Nn = _spray_axes(d)
            ln0 = (0.045 - 0.023 * t) * lk
            for s_, sc in ((1, up), (-1, 1.0)):
                cc = c + d * (0.5 * sp if (k % 2) == (s_ > 0) else 0.0)
                fan = 0.16 + (0.12 if (k + (s_ > 0)) % 3 == 0 else 0.0)        # (a few lift off the spray's plane)
                nd = W * s_ * 0.8 + d * (0.5 + 0.12 * t) + Nn * fan; nd /= np.linalg.norm(nd)
                needles.append(('sprig_wzN__needle', _needle(cc, nd, ln0 * sc * rng.uniform(0.88, 1.12), d,
                                                             wa=0.0038 * (1.06 - 0.2 * t), wb=0.0016, thick=0.0033)))
        if i == 1:      # the middle spray's side shoot, off its lower side
            a0 = st[2]; d0 = st[3] - st[2]; d0 /= np.linalg.norm(d0)
            W0, N0 = _spray_axes(d0)
            ds = d0 * 0.72 - W0 * 0.69; ds /= np.linalg.norm(ds)
            sst = [a0 + ds * 0.042 * q for q in np.linspace(0, 1, 5)]
            bark.append(('sprig_wzN__barkd', ftube(sst, np.linspace(0.0034, 0.0022, 5))))
            Ws, Ns = _spray_axes(ds)
            for k in range(6):
                t = 0.2 + 0.7 * k / 5
                c = a0 + ds * 0.042 * t
                for s_, sc in ((1, 0.8), (-1, 1.0)):
                    nd = Ws * s_ * 0.8 + ds * 0.6 + Ns * 0.18; nd /= np.linalg.norm(nd)
                    needles.append(('sprig_wzN__needle', _needle(c + ds * (0.003 if (k % 2) == (s_ > 0) else 0.0), nd,
                                                                 (0.027 - 0.012 * t) * sc, ds, wa=0.0034, wb=0.0015, thick=0.0031)))
        d = st[-1] - st[-2]; d /= np.linalg.norm(d)
        W, Nn = _spray_axes(d)
        for a_, ln in ((-0.45, 0.018), (0.0, 0.023), (0.45, 0.019)):
            nd = d + W * a_ + Nn * 0.1; nd /= np.linalg.norm(nd)
            needles.append(('sprig_wzN__needle', _needle(st[-1], nd, ln, d, wa=0.0038, wb=0.0017, thick=0.0034)))
    c = garland_path(z0 - 0.004); d = np.array([0.0, -0.25, 1.0]); d /= np.linalg.norm(d)
    W, Nn = _spray_axes(d)
    for a_, ln in ((-0.55, 0.017), (0.05, 0.021), (0.6, 0.016)):
        nd = d + W * a_ + Nn * 0.12; nd /= np.linalg.norm(nd)
        needles.append(('sprig_wzN__needle', _needle(c, nd, ln, d, wa=0.0038, wb=0.0017, thick=0.0034)))
    return needles, bark


def twine(z, r=0.0058):
    """a twine lashing round the SMG's receiver at z, over the garland's bough (and the sprig's foot there): it ties the
       garland on. Its loop runs round the whole receiver where nothing hangs under it, a knot on the bough's outside.
       returns [field]"""
    b = garland_path(z); rb = bough_r(z)
    sec = [(-0.0318, -0.036, 's'), (-0.0302, b[1] - rb - 0.0064, 's'), (b[0] - rb - 0.0042, b[1] - 0.001, 's'),
           (b[0] + 0.0008, b[1] + rb + 0.0046, 's'), (-0.0262, 0.0418, 's'), (-0.0212, 0.0452, 's'), (-0.0172, 0.0508, 's'),
           (-0.009, 0.0522, 's'), (0.009, 0.0522, 's'), (0.0172, 0.0508, 's'), (0.0212, 0.0452, 's'), (0.0268, 0.04, 's'),
           (0.0318, -0.036, 's'), (0.0, -0.0386, 's')]
    loop = AK.outline(sec, 0.003)
    pts = [(x, y, z) for x, y in loop] + [(loop[0][0], loop[0][1], z)]
    k = np.array([b[0] - rb - 0.0052, b[1] - 0.0058, z])
    return [ftube(pts, r), fellip(k, (0.0072, 0.0082, 0.0078)),
            ftube([k, k + np.array([-0.003, -0.009, 0.0035]), k + np.array([-0.004, -0.017, 0.006])], [0.0042, 0.0036, 0.0028]),
            ftube([k, k + np.array([-0.0025, -0.008, -0.004]), k + np.array([-0.0035, -0.0135, -0.0075])], [0.0042, 0.0034, 0.0026])]


def wedge(profile, w, wtop, z0, z1, bev, y0=None, y1=None, cutters=()):
    """an artist solid with a side outline (artist_kit.outline input) whose width runs from w at its bottom to wtop at
       its top (a wedge section, as the kit's prisms), its edges softly bevelled"""
    o = AK.outline(profile)
    ys = [q[1] for q in o]
    y0 = min(ys) if y0 is None else y0; y1 = max(ys) if y1 is None else y1
    sec = [(-w / 2, y0 - 0.002), (w / 2, y0 - 0.002), (wtop / 2, y1 + 0.002), (-wtop / 2, y1 + 0.002)]
    bar = xprism(sec, z0 - 0.01, z1 + 0.01)
    side_ = prism(o, max(w, wtop) + 0.01)
    o_ = cut(side_, bar, op='INTERSECT')
    if cutters: o_ = cut(o_, *cutters)
    return soft(o_, bev)


def star_poly(cz, cy, R, r, pts=5):
    out = []
    for k in range(2 * pts):
        a = math.pi / 2 + math.pi * k / pts
        rr = R if k % 2 == 0 else r
        out.append((cz + rr * math.cos(a), cy + rr * math.sin(a)))
    return out[::-1]


def smg_evergreen():
    """EVERGREEN (basic: the live SMG with parts swapped and trims). The whole gun in one pine green (receiver, cover,
       handguard moulded soft and tapering to the muzzle, barrel, cocking tube, magazine, trigger pack, guard), bark-brown
       WOOD furniture moulded soft and puffy: the grip and the stock (long grain with a few knots on the sides, end-grain
       rings on the butt). THE GARLAND (node sprig): a cut pine branch laid along the receiver's top left edge, seven
       sprigs of different lengths (out to the left, up, one down the flank) with broad flat needles in a cooler green,
       leaning toward each tip and shortening toward it, short needles all along the bough between them, tied on with
       twine (two lashings with knots, each right round the receiver); hidden while aiming (it rises beside the aim
       line). A thick puffy gold star as the front sight (its top point the aim point) in a cup on a gold topper spike
       and collar round the barrel; two red baubles (node bauble), not twins: a round one hanging by its loop from the
       flank sprig, where first person sees it, and a teardrop one on a rigid cap under the handguard's nose; gold
       rivets"""
    import gun_set
    base = gun_set.BUILD['smg']()
    g = XGun('w_smg@smg_evergreen')
    g.spots = dict(base.spots)
    for k_, v_ in (('pine', PINE), ('pinedk', PINEDK), ('bark', BARK), ('barkd', BARKD), ('needle', NEEDLE), ('gold', GOLD),
                   ('red', RED), ('black', BLACKG), ('twine', TWINE)):
        g.slot(k_, v_)
    g.tex = {'pine': 'paint', 'pinedk': 'paint', 'bark': 'wood', 'barkd': 'bark', 'needle': 'needle', 'gold': 'gold', 'red': 'plain',
             'twine': 'twine'}
    g.shell = {'body_wzB__pine', 'stock_wzA__bark', 'fore_wzA__pine'}   # (route S: the three big masses only)
    gunkit.use_style('C')
    SY, BY = g.spots['sight'][1], 0.01
    # the live gun in one green: its barrel, magazine, charging handle, rivets (gold) and slots as they are; its
    # receiver, cover and handguard re-cut on their own outlines (below); sights, grip pack and stock rebuilt
    keep(g, base, {'frame': 'pine', 'deck': 'pine', 'body': 'pine', 'dark': 'pinedk', 'black': 'black', 'steel': 'gold'},
         drop=('sight', 'grip', 'stock', 'mark', 'body', 'cover', 'fore'))
    # the receiver: the live wedge, a long groove let into each side; the magazine well; the cocking tube; the cover
    grooves = [prism(outline(rrect(-0.15, 0.1, -0.0065, 0.0065, 0.006)), 0.008, x=sx * 0.0275) for sx in (-1, 1)]
    g.put('body_wzB__pine', wedge([(-0.168, -0.034, 'c'), (0.128, -0.034, 0.004), (0.128, 0.03, 0.006), (0.116, 0.041, 0.004),
                                   (-0.168, 0.041, 'c')], 0.056, 0.046, -0.168, 0.128, 0.0055, cutters=grooves))
    g.put('body_wzB__pine', soft(prism(outline(rrect(-0.158, -0.058, -0.07, -0.026, 0.008)), 0.05), 0.004))
    g.put('body_wzB__pinedk', soft(cyl(0.0125, (0, 0.03, -0.304), (0, 0.03, -0.158), sides=16), 0.002))
    g.put('cover_wzA__pine', wedge([(-0.164, 0.035, 'c'), (0.114, 0.035, 'c'), (0.114, 0.048, 0.004), (-0.164, 0.048, 0.004)],
                                   0.04, 0.031, -0.164, 0.114, 0.003))
    g.put('body_wzB__pinedk', soft(xprism(outline(rrect(-0.0135, 0.0135, BY - 0.0145, 0.044, 0.006)), -0.306, -0.293), 0.002))
    SG.notch(g, 'sight_wzN__black', 0.102, SY, 0.048, 0.03, depth=0.008, nw=0.34, nd=0.0035)
    # the trigger pack, the guard, the trigger
    g.put('grip_wzB__pinedk', soft(prism(outline([(-0.05, -0.026, 'c'), (0.128, -0.026, 'c'), (0.128, -0.046, 0.008), (0.106, -0.062, 0.008),
                                                (-0.042, -0.062, 0.008), (-0.05, -0.054, 0.005)]), 0.054), 0.005))
    g.put('grip_wzB__pinedk', curve_sweep(path([(-0.042, -0.058, 'c'), (-0.046, -0.08, 0.013), (-0.03, -0.097, 0.011), (0.03, -0.097, 0.01),
                                              (0.052, -0.085, 'c')], 0.004), 0.019, 0.03, 0.0045))
    g.put('grip_wzB__pinedk', soft(prism(outline(rrect(-0.046, -0.028, -0.09, -0.055, 0.004)), 0.027), 0.003))
    g.put('grip_wzN__black', curve_slab(outline([(-0.004, -0.058, 'c'), (0.011, -0.058, 'c'), (0.009, -0.07, 's'), (0.005, -0.086, 0.005),
                                                 (-0.004, -0.078, 0.004), (-0.002, -0.068, 's')]), 0.011, 0.0025, res=2))
    # the handguard (node fore) moulded soft and puffy, tapering to the muzzle and toward its top, in the body's green;
    # THE WOOD: the grip on the live grip's rake, the A2 stock (its butt shows the end grain: the bake)
    hg = lambda z, y: (0.0305 - 0.012 * np.clip((y + 0.047) / 0.077, 0, 1)) * (1 - 0.1 * np.clip((-0.166 - z) / 0.13, 0, 1))
    mould(g, [(0, 0, [('fore_wzA__pine', fslab(body_poly([(-0.166, 0.03, 0), (-0.166, -0.047, 0), (-0.27, -0.032, 0.012),
                                                          (-0.281, -0.039, 0.008), (-0.296, -0.035, 0.008), (-0.296, 0.019, 0.012),
                                                          (-0.287, 0.028, 0.006)]), hg, 0.0095, bulge=0.0016, ramp=0.02))])],
          h=0.001, tris=600, name='smg_fore')
    gp = raked(0.07, -0.1, 0.15, 0.058, -0.244, taper=0.005)
    fz = lambda t: (gp[3][0] + (gp[0][0] - gp[3][0]) * t, gp[3][1] + (gp[0][1] - gp[3][1]) * t)   # (along the front edge, top down)
    grooves = [(fz(t)[0] + 0.0042, fz(t)[1], 's') for t in (0.34, 0.6, 0.84)]
    ridges = [(fz(t)[0] - 0.0004, fz(t)[1], 's') for t in (0.22, 0.47, 0.72)]
    front = sorted(grooves + ridges, key=lambda q: -q[1])
    mould(g, [(0, 0, [('grip_wzA__bark', fslab(body_poly([(gp[0][0], gp[0][1], 0.014), (gp[1][0], gp[1][1], 0.014),
                                                          (gp[2][0], gp[2][1], 0), (gp[3][0], gp[3][1], 0)] + front,
                                                         step=0.004), 0.025, 0.0115, bulge=0.0016))])],
          h=0.001, tris=520, name='smg_grip')
    # THE SHAPED STOCK in wood: a comb rising along its top, a sweeping underline into the grip, a window cut through it
    stk = fslab(body_poly([(0.112, -0.058, 0), (0.112, 0.043, 0), (0.2, 0.049, 's'), (0.272, 0.041, 0.016), (0.288, 0.022, 0.012),
                           (0.289, -0.106, 0.014), (0.274, -0.122, 0.012), (0.236, -0.12, 0.012), (0.176, -0.078, 's')], step=0.005),
                0.027, 0.0125, bulge=0.0022)
    window = fslab(body_poly([(0.158, 0.02, 0.014), (0.246, 0.02, 0.012), (0.246, -0.084, 0.014)]), 0.06, 0.004)
    mould(g, [(0, 0, [('stock_wzA__bark', stk)]), (0.004, 0, [('stock_wzA__bark', window)], 'carve')], h=0.001, tris=900,
          name='smg_stock')
    # the gold star front sight, thick and puffy, seated in a cup on a topper spike over its collar round the barrel:
    # its top point the aim point
    FZ, SR, SRI, RS = -0.33, 0.0245, 0.0102, 0.0026
    half = math.atan2(SRI * math.cos(math.radians(36)), SR - SRI * math.sin(math.radians(126)))   # (a point's half angle)
    tipl = RS / math.sin(half) - RS                             # (a round tip ends this far inside the sharp one)
    cyy = SY - (SR - tipl)
    star = fslab(star_poly(FZ, cyy, SR, SRI), 0.0064, RS, bulge=0.0018, ramp=0.008)
    collar = U(frcyl((0, BY, FZ - 0.0146), (0, BY, FZ + 0.0146), 0.0178, 0.0032),
               fcone((0, BY + 0.012, FZ), (0, cyy - 0.012, FZ), 0.0078, 0.0052),
               frcyl((0, cyy - 0.016, FZ), (0, cyy - 0.0085, FZ), 0.0088, 0.0025), k=0.004)
    mould(g, [(0, 0, [('sight_wzN__gold', collar)]), (0.0024, 0, [('sight_wzN__gold', star)])], h=0.0007, tris=640, name='smg_star')
    # THE GARLAND (node sprig): the bough and the sprigs' stems in bark, the needles one skin of their own (their feet
    # sunk in the stems: no long paint seam to hold through the decimate), two twine lashings with knots
    needles, bark = garland_field()
    sp_ = [garland_path(z) for z in np.linspace(GARLAND_Z[0], GARLAND_Z[1], 60)]
    for i_ in range(len(SPRIGS)):
        st_ = sprig_stem(i_)
        sp_ += [st_[j] + (st_[j + 1] - st_[j]) * u for j in range(6) for u in np.linspace(0, 1, 5, endpoint=False)]
    a0 = sprig_stem(1)[2]; d0 = sprig_stem(1)[3] - a0; d0 /= np.linalg.norm(d0)
    W0, _ = _spray_axes(d0); ds = d0 * 0.72 - W0 * 0.69; ds /= np.linalg.norm(ds)
    sp_ += [a0 + ds * 0.042 * q for q in np.linspace(0, 1, 9)]
    g.stems = np.array(sp_)
    mould(g, [(0, 0.0016, bark)], h=0.0009, tris=420, name='smg_bark')
    mould(g, [(0, 0.0011, needles)], h=0.0008, tris=2700, name='smg_needles')
    mould(g, [(0, 0.0014, [('sprig_wzN__twine', f_) for z_ in (-0.054, -0.1625) for f_ in twine(z_)])], h=0.0008, tris=460,
          name='smg_twine')
    # the baubles (node bauble), not twins, each on a rigid fluted gold cap: a round one hanging by its loop from the
    # flank sprig, where first person sees it; a teardrop one under the handguard's nose, its cap's top sunk in it
    def cap(x, ytop, z, h=0.0105, R=0.0075):
        return [frcyl((x, ytop - h, z), (x, ytop, z), R, 0.0016, flutes=10, fdepth=0.0009),
                ftorus((x, ytop - h + 0.0006, z), (0, 1, 0), R - 0.0002, 0.0016)]
    st = sprig_stem(BAUBLE_SPRIG)
    c = st[0] + (st[-1] - st[0]) * 0.88
    d = st[-1] - st[0]; d[1] = 0.0; d /= np.linalg.norm(d)
    lc = c - np.array([0, 0.0042, 0])
    ytop = lc[1] - 0.0062 + 0.0012
    r1 = 0.018
    mould(g, [(0, 0, [('bauble_wzN__red', fball((c[0], ytop - 0.0105 - r1 + 0.003, c[2]), r1))]),
              (0.0016, 0, [('bauble_wzN__gold', f_) for f_ in cap(c[0], ytop, c[2])] +
                          [('bauble_wzN__gold', ftorus(lc, d, 0.0068, 0.002))])], h=0.0008, tris=440, name='smg_bauble1')
    z2, yb = -0.287, -0.0372
    ytop2 = yb + 0.0032
    r2 = 0.0168
    cy2 = ytop2 - 0.0115 - r2 + 0.003
    drop2 = U(fball((0, cy2, z2), r2), fcone((0, cy2, z2), (0, cy2 - 0.027, z2), r2 * 0.92, 0.0026), k=0.007)
    mould(g, [(0, 0, [('bauble_wzN__red', drop2)]), (0.0016, 0, [('bauble_wzN__gold', f_) for f_ in cap(0.0, ytop2, z2, h=0.0115)])],
          h=0.0008, tris=440, name='smg_bauble2')
    return g.done()


SKINS = {'ar@ar_gingerbread': ar_gingerbread, 'smg@smg_evergreen': smg_evergreen}


# ================================================================================================ renders
def _vm_poses():
    import re
    src = open(os.path.join(HERE, '..', '..', 'roblox', 'src', 'shared', 'Weapons.luau'), encoding='utf8').read()
    out = {}
    for m in re.finditer(r'\n\t(\w+) = \{\n\t\tid = "(\w+)"(.*?)\n\t\},', src, re.S):
        v = re.search(r'vm = \{ p = Vector3\.new\(([^)]*)\) \* S, r = Vector3\.new\(([^)]*)\), s = ([\d.]+)', m.group(3))
        if v: out[m.group(2)] = ([float(x) for x in v.group(1).split(',')], [float(x) for x in v.group(2).split(',')], float(v.group(3)))
    return out


def render_cards(glb_dir, out_dir, keys):
    """gun_preview's views of the BAKED model (route T: the material shows), on a dark ground: <skin>_34.png and
       <skin>_front.png (900 x 560), <skin>_inhand.png (gun_preview's in-hand view, 900 x 560), <skin>_card.png (a shop
       card, 320 x 200) and <skin>_previewcard.png (gun_preview's card: three-quarter, in hand, left side, top)"""
    from mathutils import Euler
    os.makedirs(out_dir, exist_ok=True)
    VM = _vm_poses()
    C_ = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    BG = np.array([0.20, 0.21, 0.24], dtype=np.float32)
    LOOK = {'icing': (0.55, 0.0), 'gum': (0.32, 0.0), 'choc': (0.5, 0.0), 'ginger': (0.72, 0.0), 'gold': (0.36, 0.75),
            'red': (0.22, 0.0), 'pine': (0.55, 0.0), 'pinedk': (0.5, 0.15), 'bark': (0.75, 0.0), 'needle': (0.7, 0.0),
            'black': (0.5, 0.0), 'twine': (0.85, 0.0)}

    def reset(W, H):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48; sc.cycles.use_denoising = True
        sc.render.resolution_x, sc.render.resolution_y = W, H
        sc.render.film_transparent = True
        sc.view_settings.view_transform = 'Standard'
        w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
        w.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.78, 0.85, 1)
        w.node_tree.nodes['Background'].inputs[1].default_value = 0.55
        return sc

    def load(key, at=Matrix.Identity(4)):
        wid, skin_ = key.split('@')
        bpy.ops.import_scene.gltf(filepath=os.path.join(glb_dir, 'w_%s.glb' % key))
        root = bpy.data.objects.new('r', None); bpy.context.scene.collection.objects.link(root)
        for o in list(bpy.context.scene.objects):
            if o.parent is None and o is not root: o.parent = root
        # (the glb is y-up; its importer turns it to Blender's z-up, the weapon frame's P())
        root.matrix_world = at
        for m in bpy.data.materials:
            b = m.node_tree.nodes.get('Principled BSDF') if m.use_nodes else None
            if not b: continue
            rough, metal = LOOK.get(m.name.split('.')[0], (0.6, 0.0))
            b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
        bpy.context.view_layer.update()
        pts = [o.matrix_world @ Vector(c) for o in bpy.context.scene.objects if o.type == 'MESH' for c in o.bound_box]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        return lo, hi

    def sun(sc, rot, strength):
        d = bpy.data.lights.new('sun', 'SUN'); d.energy = strength; d.angle = 0.2
        o = bpy.data.objects.new('sun', d); o.rotation_euler = rot; sc.collection.objects.link(o)

    def camera(sc, loc, look, ortho=None, fov_y=None, up=Vector((0, 0, 1))):
        cd = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', cd); sc.collection.objects.link(o)
        o.location = loc
        f = (Vector(look) - Vector(loc)).normalized()
        r = f.cross(up).normalized(); u = r.cross(f)
        o.rotation_euler = Matrix((r, u, -f)).transposed().to_euler()
        if ortho: cd.type = 'ORTHO'; cd.ortho_scale = ortho
        else: cd.sensor_fit = 'VERTICAL'; cd.angle_y = math.radians(fov_y or 40)
        cd.clip_start = 0.01; cd.clip_end = 100
        sc.camera = o

    def shoot(path_, W, H, crop=False):
        r = bpy.context.scene.render
        r.filepath = path_
        if crop:
            r.resolution_x, r.resolution_y = round(W / 0.58), round(H / 0.66)
            r.use_border = True; r.use_crop_to_border = True
            r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0.42, 1.0, 0.0, 0.66
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(path_)
        px = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)
        bpy.data.images.remove(im)
        a = px[..., 3:4]
        img = np.concatenate([px[..., :3] * a + BG * (1 - a), np.ones_like(a)], axis=2)
        out = np.tile(np.append(BG, 1.0).astype(np.float32), (H, W, 1))
        hh, ww = min(H, img.shape[0]), min(W, img.shape[1])
        out[:hh, :ww] = img[:hh, :ww]
        return out

    def save(arr, path_):
        H, W = arr.shape[:2]
        im = bpy.data.images.new('o', W, H, alpha=False); im.pixels = arr.ravel().tolist()
        im.filepath_raw = path_; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)

    def hold_matrix(wid):
        p, r, s = VM.get(wid, ([0.2, -0.2, -0.38], [0, 0.04, 0], 0.7))
        rot = Matrix.Rotation(r[0], 4, 'X') @ Matrix.Rotation(r[1], 4, 'Y') @ Matrix.Rotation(r[2], 4, 'Z')
        return C_ @ (Matrix.Translation(Vector(p)) @ rot @ Matrix.Scale(s, 4)) @ C_.inverted()

    tmp = os.path.join(out_dir, '_tmp.png')
    for key in keys:
        wid, skin_ = key.split('@')
        views = {}
        # three-quarter (front left, above) and the shop card
        for nm, (W, H) in (('34', (900, 560)), ('card', (320, 200))):
            sc = reset(W, H); lo, hi = load(key); sun(sc, Euler((math.radians(50), 0, math.radians(-40))), 3.0)
            mid = (lo + hi) / 2; L = hi.y - lo.y
            camera(sc, mid + Vector((-0.75 * L, 0.80 * L, 0.42 * L)) * (0.92 if nm == '34' else 0.86), mid, fov_y=42)
            views[nm] = shoot(tmp, W, H)
        # the left side, flat on (muzzle to the left)
        sc = reset(900, 560); lo, hi = load(key); sun(sc, Euler((math.radians(60), 0, math.radians(-90))), 3.0)
        mid = (lo + hi) / 2; L = hi.y - lo.y
        camera(sc, Vector((-3, mid.y, mid.z)), Vector((0, mid.y, mid.z)), ortho=max(L * 1.08, (hi.z - lo.z) * 1.08 * 900 / 560))
        views['front'] = shoot(tmp, 900, 560)
        # in hand (gun_preview's camera and the game's viewmodel pose)
        sc = reset(900, 560); load(key, hold_matrix(wid)); sun(sc, Euler((math.radians(35), 0, math.radians(20))), 3.0)
        camera(sc, Vector((0, 0, 0)), Vector((0, 1, 0)), fov_y=70)
        views['inhand'] = shoot(tmp, 900, 560, crop=True)
        # from above and behind (what first person looks along)
        sc = reset(900, 560); lo, hi = load(key); sun(sc, Euler((math.radians(30), 0, math.radians(-30))), 3.0)
        mid = (lo + hi) / 2; L = hi.y - lo.y
        camera(sc, mid + Vector((-0.28 * L, -0.85 * L, 0.55 * L)), mid + Vector((0, 0.1 * L, 0)), fov_y=40)
        views['top'] = shoot(tmp, 900, 560)
        for nm in ('34', 'front', 'inhand', 'card'):
            save(views[nm], os.path.join(out_dir, '%s_%s.png' % (skin_, nm)))
        top = np.concatenate([views['34'], views['inhand']], axis=1)
        bot = np.concatenate([views['front'], views['top']], axis=1)
        save(np.concatenate([bot, top], axis=0), os.path.join(out_dir, '%s_previewcard.png' % skin_))
        print('RENDERED', key, '->', out_dir)
    if os.path.exists(tmp): os.remove(tmp)


def zf_where(g, K):
    """where gun_zfix's pairs are: each pair's faces' centres and extent in the weapon frame (metres)"""
    import gun_zfix, zfightfix
    P = gun_zfix._pieces(g, K)
    old = zfightfix.MIN_AREA; zfightfix.MIN_AREA = 1e-6
    try:
        pieces, tris = zfightfix._tris(P, lambda m: 'all')
        _, hits, _ = zfightfix.find(P)
    finally:
        zfightfix.MIN_AREA = old
    for (pa, pb, nk), (ar, n, da, db, na, nb) in hits.items():
        if ar < gun_zfix.HIT_AREA: continue
        for pid, d in ((pa, da), (pb, db)):
            cs = np.array([[c_ for c_ in (t[0] + t[1] + t[2]) / 3] for t in tris
                           if t[5] == pid and t[3].dot(n) > 0.999 and abs(t[4] - d) < 0.003]) / K
            if len(cs): print('   where %-30s n=%d  lo %s hi %s' % (pieces[pid][0].split('|')[1], len(cs),
                                                                     np.round(cs.min(0), 4), np.round(cs.max(0), 4)))


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if argv and argv[0] == 'render':      # render <glb_dir> <out_dir> [key ...]
        render_cards(argv[1], argv[2], argv[3:] or list(SKINS))
    elif argv:                            # <out_dir> [key ...]: build, gun_zfix (as gun_set does), bake
        import gun_zfix
        out_dir = argv[0]
        for key in (argv[1:] or list(SKINS)):
            g = SKINS[key]()
            K_, lines = gun_zfix.report(g)
            print('ZF %s before the fix: %d pairs' % (key, len(lines)))
            for ln in lines[:12]: print(ln)
            if lines: zf_where(g, K_)
            if os.environ.get('JF_ZFONLY'): continue    # (the pair check alone, no bake)
            if not os.environ.get('JF_NOZFIX'): gun_zfix.zfix(g, log=print)
            p, lo, hi, tris, n = g.export(out_dir)
            print('BUILT', key, tris, 'tris', n, 'pieces', 'lo', lo, 'hi', hi, '->', p)
