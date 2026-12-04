# CHRISTMAS SKINS, PAIR A (gun-models, 4 Dec 2026). The owner: "various skins instead of a set", one theme a skin, two
# colours + one accent, BIG sculpted add-ons fused into the gun, textures for the material reads, no text (concept:
# side-session-notes/<main>/event-xmas/xmas-skins-concept-8.jpg; style brief: side-session-notes/XMAS-STYLE-BRIEF.md;
# nothing of Rivals' own designs or names). Two skins:
#   sniper@sniper_giftbox    GIFT BOX     legendary  high tier, a full remodel: the sniper wrapped as a present. Its action
#                                                    is a gift box (a base and a lid lapping over it) tied with a ribbon
#                                                    cross, one big moulded bow on its left flank (node xmas_bow, pivot at
#                                                    the knot: PIVOTS); the fore-end and stock in the same pine-green
#                                                    paper, the stock tied with its own ribbon cross; a red satin ribbon
#                                                    wound round the paper barrel (node xmas_ribbon); gold on the scope's
#                                                    rims and rings, the muzzle and the fore-end cap; a jingle-bell bolt
#                                                    knob; the magazine a little present of its own. The body ribbons'
#                                                    edges glow gold (the top tier's glow)
#   pistol@pistol_candycane  CANDY CANE   rare       basic tier: the live Plan B itself, repainted, three parts swapped:
#                                                    the slide a glossy hard-candy bar with bold red stripes twisting
#                                                    round it (raised bands), a mint-and-white peppermint swirl in a red
#                                                    rim set into each grip panel, the hammer a striped candy-cane hook
# THE CONTRACT (gunskin_kit.py): the live gun's spots, its moving nodes where they were (sniper: bolt; pistol: slide,
# mag, hammer), about its size, wrap zones (_wzA paper / candy shells, _wzB dark, _wzN trims).
# THE LOOK: masses from artist_kit (filleted curve slabs with a round edge, booleans); the ribbons and stripes are
# DRAPED on the finished surfaces (rays onto the solid: they follow every bevel and slope), a domed section with no flat
# facet parallel to the face under it (so gun_zfix sees no pair and moves nothing); the bow and the cane hook are one
# moulded skin each (sdf_kit, painted by part; orient() turns any patch a normals pass left inside out back again); the
# peppermint swirl is a twisted polar grid (every colour edge a grid line, a groove along it).
# TEXTURES: bake(g, out_dir) is artist_kit.bake_gun with a material in the albedo (TEX below): wrapping-paper sheen and a
# few long fold creases, satin sheen along the ribbon's dome, brushed gold, glossy hard candy. Files stay local.
#   JF_EXTRA=gun_sets_xmas_a blender -b --factory-startup -P tools/roblox/gun_set.py -- <out_dir> sniper@sniper_giftbox
#   JF_EXTRA=gun_sets_xmas_a blender -b --factory-startup -P tools/roblox/gun_check.py -- sniper@sniper_giftbox
#   blender -b --factory-startup -P tools/roblox/gun_sets_xmas_a.py -- build <src_dir|-> <bake_dir|-> [key ...]
#        (built through gun_set, so gun_zfix runs as in the game's build: the plain kit glb into src_dir, the baked set
#        (K.glb ROUTE T, K_sh.glb ROUTE S, K_color / _ao / _shade.png, K_bake.json) into bake_dir. The bake runs on the
#        GPU when there is one; JF_BAKE_DEVICE=CPU forces the CPU, about 5 minutes a gun)
#   blender -b --factory-startup -P tools/roblox/gun_sets_xmas_a.py -- render <bake_dir> <out_dir> [key ...]
#        (<skin>_front / _34 / _inhand / _card.png of the baked ROUTE T model on a dark ground)
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import gunkit
from gunkit import Gun, P, raked
import artist_kit as AK
import sdf_kit as SDF
import gun_sights as SG
from gun_models import guard, trigger
from gunkit_c import bez

# ------------------------------------------------------------------------------------------------ the skins
SKIN_INFO = {
    'sniper@sniper_giftbox': {'name': 'Gift Box', 'weapon': 'sniper', 'rarity': 'legendary', 'tier': 'high',
                              'event': 'xmas'},
    'pistol@pistol_candycane': {'name': 'Candy Cane', 'weapon': 'pistol', 'rarity': 'rare', 'tier': 'basic',
                                'event': 'xmas'},
}

# the palettes (a step calmer and darker than they look here: the game's lamps push warm colours to orange)
GB = dict(paper='1e5535', ribbon='9e1a26', gold='c6a03f', dark='222826', black='121514', glow=('ffd27a', 'n'),
          glass=('5f7484', 'g', 0.7), glint=('b9d6e6', 'n'))
CC = dict(white='ebe7df', red='b8202b', mint='4cb390', dark='2b2528', black='141213', mintglow=('8ff0c8', 'n'))

# the Legendary's moving decorations for its own draw / inspect (Flourish rows: file metres, the model's own frame,
# x right, y up, z back): the bow springs up about its knot (its loops stand out of the flank toward -x), the barrel
# ribbon cinches about the bore. The builder writes these again from what it builds
PIVOTS = {'sniper@sniper_giftbox': {'xmas_bow': (-0.0801, 0.02, -0.132), 'xmas_ribbon': (0.0, 0.02, -1.007)}}

# a proposal for the effects / flourish sessions (nothing here reads it)
EFFECTS = {
    'sniper@sniper_giftbox': {
        'draw': 'the bow (node xmas_bow) springs up about its knot (PIVOTS): scale 0.6 -> 1.12 -> 1.0 over 0.35 s, a '
                'small turn about x; sound: a ribbon pop, a paper rustle',
        'inspect': 'the barrel ribbon (node xmas_ribbon) cinches: scale about the bore 1.0 -> 0.94 -> 1.0, the bow '
                   'squeezes with it; sound: a satin tug',
        'glow': 'the glow slot (the ribbon edge lines) breathes 80-100 %, slowly',
        'trail': 'red-gold confetti and a few paper flecks',
        'bolt': 'the bolt knob is a jingle bell: a bell jingle layered on the bolt cycle',
    },
}


# ================================================================================================ shared tools
def _bl(p):
    """weapon frame -> Blender (gunkit.P), for points and directions"""
    return Vector((p[0], -p[2], p[1]))


def _wp(v):
    return Vector((v[0], v[2], -v[1]))


def tree_of(*objs):
    """a BVH (Blender frame) of finished mesh objects (curve_slab / to_mesh results: world = local) or bmeshes"""
    verts, polys = [], []
    for o in objs:
        if isinstance(o, bmesh.types.BMesh):
            o.verts.index_update()
            base = len(verts)
            verts += [v.co.copy() for v in o.verts]
            polys += [[base + v.index for v in f.verts] for f in o.faces]
        else:
            me = o.data
            base = len(verts)
            verts += [o.matrix_world @ v.co for v in me.vertices]
            polys += [[base + i for i in p.vertices] for p in me.polygons]
    return BVHTree.FromPolygons(verts, polys)


def cast(tree, origin, d):
    """the first hit of a ray (weapon frame) on the tree: (point, normal) in the weapon frame, or None"""
    loc, nor, idx, dist = tree.ray_cast(_bl(origin), _bl(d))
    if loc is None: return None
    n = _wp(nor)
    if n.dot(Vector(d)) > 0: n = -n
    return _wp(loc), n


def lattice(g, piece, grid, close_i=False, close_j=False, cap=True, inside=None):
    """a solid (or a closed skin) through a grid of points grid[i][j] (weapon frame): quads between neighbours, j wrapped
       when close_j, i wrapped when close_i, else the two end rings capped (cap). every face shades smooth. inside: a
       point (weapon frame) every face turns away from (an open patch, where a normals recalculation can't tell)"""
    bm = bmesh.new()
    V = [[bm.verts.new(P(*p)) for p in row] for row in grid]
    ni, nj = len(V), len(V[0])
    for i in range(ni if close_i else ni - 1):
        i2 = (i + 1) % ni
        for j in range(nj if close_j else nj - 1):
            j2 = (j + 1) % nj
            try: bm.faces.new([V[i][j], V[i2][j], V[i2][j2], V[i][j2]])
            except ValueError: pass
    if not close_i and cap and close_j:
        for row in (V[0], V[-1][::-1]):
            try: bm.faces.new(row)
            except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-7)
    if inside is None:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    else:
        bm.normal_update()
        c0 = P(*inside)
        bad = [f for f in bm.faces if f.normal.dot(f.calc_center_median() - c0) < 0]
        if bad: bmesh.ops.reverse_faces(bm, faces=bad)
    g._add(piece, bm, smooth=lambda f: True)


# the ribbon's section across its width: (position -1 .. 1, height as a share of its thickness). A dome with no facet
# flat to the face under it (every facet leans 3.5 degrees or more), the sides near upright, the edges sunk in
RIB_A = [-1.0, -0.94, -0.62, -0.3, 0.0, 0.3, 0.62, 0.94, 1.0]
RIB_F = [None, 0.52, 0.80, 0.95, 1.0, 0.95, 0.80, 0.52, None]


def band(g, piece, grid, th, sink=0.0018, closed=False, glow=None, glow_r=0.0021, ends=None, glow_skip=None):
    """a ribbon laid on a surface: grid[i] = [(S, N) at each RIB_A across] (S on the surface, N out; weapon frame), i
       along the ribbon. th its thickness. glow: a piece for two glowing edge lines along it (tubes half sunk into its
       top edges; glow_skip(S) -> True leaves a row out of them: where another ribbon crosses). ends: (k0, k1) rows over
       which its thickness eases in at the start and out at the end (a tucked end)"""
    rings = []
    n = len(grid)
    def ease(i):
        k = 1.0
        if ends:
            k0, k1 = ends
            if k0 and i < k0: k = 0.35 + 0.65 * math.sin(0.5 * math.pi * i / k0)
            if k1 and i > n - 1 - k1: k = 0.35 + 0.65 * math.sin(0.5 * math.pi * (n - 1 - i) / k1)
        return k
    for i, row in enumerate(grid):
        k = ease(i)
        top = [S + N * (-sink if f is None else f * th * k) for (S, N), f in zip(row, RIB_F)]
        inner = [S - N * sink for (S, N) in row[1:-1]][::-1]
        rings.append([tuple(p) for p in top + inner])
    lattice(g, piece, rings, close_i=closed, close_j=True)
    if glow:
        for jj in (1, len(RIB_A) - 2):
            pipe = []
            for i, row in enumerate(grid):
                S, N = row[jj]
                if glow_skip and glow_skip(row[len(row) // 2][0]):
                    pipe.append(None); continue
                S2 = row[jj + (1 if jj == 1 else -1)][0]
                A = (S - S2).normalized()
                N2 = (N - A * N.dot(A)).normalized()
                c = S + N2 * (0.5 * th * ease(i)) + A * 0.0004
                pipe.append([tuple(c + (N2 * math.cos(a) + A * math.sin(a)) * glow_r)
                             for a in (2 * math.pi * q / 6 for q in range(6))])
            if all(p is not None for p in pipe):
                lattice(g, glow, pipe, close_i=closed, close_j=True)
            else:
                for run in runs(pipe, closed)[0]: lattice(g, glow, run, close_j=True)


def thin(rows, ang=3.0, gap=0.02):
    """drop rows of a dense draped ribbon where the surface is flat (keep one where the normal has turned `ang` degrees
       since the last kept row, or every `gap` metres)"""
    out = [rows[0]]
    for r in rows[1:-1]:
        mid = len(r) // 2
        S, N = r[mid]
        S0, N0 = out[-1][mid]
        if N.angle(N0, 0.0) > math.radians(ang) or (S - S0).length > gap: out.append(r)
    out.append(rows[-1])
    return out


def ring_rows(tree, centre, z, w, half=0.4, steps=720, axis='z', valid=None):
    """the rows of a ribbon tied ROUND a part: rays from all round the line through centre (x, y) (axis 'z': the ring
       lies across the gun at z) toward it; each row across the ribbon's width w at the RIB_A offsets. returns the rows
       (closed loop), or the open runs between rows `valid` rejects"""
    rows = []
    for k in range(steps):
        a = 2 * math.pi * k / steps
        d = Vector((math.cos(a), math.sin(a), 0.0))
        row = []
        for u in RIB_A:
            o = Vector((centre[0], centre[1], z + u * w / 2)) + d * half
            h = cast(tree, o, -d)
            if h is None: row = None; break
            row.append(h)
        if row and all(row) and (valid is None or valid(row)): rows.append(row)
        else: rows.append(None)
    return rows


def runs(rows, closed=True):
    """split a list of rows at the None gaps -> ([runs], whether it is one closed loop). closed: the list wraps round
       (a ring), so a run may go on across its end"""
    if all(r is not None for r in rows): return [rows], closed
    if closed:
        k = next(i for i, r in enumerate(rows) if r is None)
        rows = rows[k:] + rows[:k]
    out, cur = [], []
    for r in rows:
        if r is None:
            if len(cur) > 3: out.append(cur)
            cur = []
        else: cur.append(r)
    if len(cur) > 3: out.append(cur)
    return out, False


# ------------------------------------------------------------------------------------------------ the bow
def orient(out, f, h):
    """mesh_paint's pieces are open patches, and a normals recalculation can turn one inside out: turn every connected
       island whose faces mostly face against the field's outward direction back the right way round"""
    for bm in out.values():
        bm.normal_update(); bm.faces.ensure_lookup_table(); bm.faces.index_update()
        cs = SDF._W(np.array([tuple(fc.calc_center_median()) for fc in bm.faces]))
        ns = SDF._W(np.array([tuple(fc.normal) for fc in bm.faces]))
        gr = SDF._grad(f, cs, h * 0.25)
        dots = (ns * gr).sum(-1)
        par = list(range(len(bm.faces)))
        def find(i):
            while par[i] != i:
                par[i] = par[par[i]]; i = par[i]
            return i
        for e in bm.edges:
            fs = e.link_faces
            for a in fs[1:]:
                x, y = find(fs[0].index), find(a.index)
                if x != y: par[x] = y
        isl = {}
        for fc in bm.faces: isl.setdefault(find(fc.index), []).append(fc)
        for fs in isl.values():
            if sum(dots[fc.index] for fc in fs) < 0:
                bmesh.ops.reverse_faces(bm, faces=fs)
    for k in list(out):
        bm = out[k]
        # (the field's normals set again: custom normals are stored against the faces' own, so a turned face's
        # normals come out inside out)
        bm.verts.index_update()
        co = SDF._W(np.array([tuple(vt.co) for vt in bm.verts]))
        gr = SDF._grad(f, co, h * 0.25); gr /= np.maximum(np.sqrt((gr * gr).sum(-1)), 1e-12)[:, None]
        me = bpy.data.meshes.new('or'); bm.to_mesh(me); bm.free()
        for p_ in me.polygons: p_.use_smooth = True
        me.normals_split_custom_set_from_vertices([tuple(c) for c in SDF._P(gr)])
        nb = bmesh.new(); nb.from_mesh(me); bpy.data.meshes.remove(me)
        out[k] = nb
    return out


# ------------------------------------------------------------------------------------------------ the ribbon bow
def _loop_pts(knot, ang, L, H, n=44, pinch=0.72):
    """a bow loop's outline seen flat [(u, v)]: a teardrop from the knot out along ang (degrees), L long, H across,
       pinched tight into the knot (gun_sets_cute3.loop_uv's shape, finer)"""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        u = L / 2 * (1 - math.cos(t))
        k = 1 - pinch * (1 - u / L) ** 2
        v = H / 2 * math.sin(t) * k
        out.append((knot[0] + u * ca - v * sa, knot[1] + u * sa + v * ca))
    return out


def ribbon_bow(g, node, O, U, V, knot, loops, W, T, tails, tail_w=(0.034, 0.04), sl='ribbon', glow=None, glow_r=0.0026,
               knot_r=(0.025, 0.031)):
    """a gift bow tied from one ribbon W wide and T thick, on a face (O, U, V: the face's frame, N = U x V out of it;
       outlines (u, v) in it): each loop [(angle, length, across)] a band of ribbon round a teardrop, standing W out of
       the face (a little wider and flared at its far end), open at the front so its inside shows, closed behind by the
       ribbon lying on the face; a wrapped knot standing proud of the loops; tails [(path [(u, v)])] lying on the face
       with notched ends. glow: a piece for a glowing line round each loop's front rim (the top tier's glow). returns
       the knot's centre (weapon frame): the bow's pivot"""
    from gun_sets_cute3 import tail_poly
    O, U, V = Vector(O), Vector(U).normalized(), Vector(V).normalized()
    N = U.cross(V).normalized()
    def at(u, v, n): return tuple(O + U * u + V * v + N * n)
    e = min(0.0022, T * 0.4)
    for ang, L, H in loops:
        pts = _loop_pts(knot, ang, L, H)
        m = len(pts)
        cu = sum(p[0] for p in pts) / m; cv = sum(p[1] for p in pts) / m
        rows, rim = [], []
        for k in range(m):
            pu, pv = pts[k]
            a_, b_ = pts[k - 1], pts[(k + 1) % m]
            tu, tv = b_[0] - a_[0], b_[1] - a_[1]
            nu, nv = tv, -tu
            if (pu - cu) * nu + (pv - cv) * nv < 0: nu, nv = -nu, -nv
            ln = math.hypot(nu, nv) or 1.0; nu, nv = nu / ln, nv / ln
            along = math.hypot(pu - knot[0], pv - knot[1]) / L
            Wk = W * (0.86 + 0.26 * min(1.0, along))
            def P_(o, h):
                fl = 1.0 + 0.14 * max(0.0, h) / W                   # (the loop flares toward its front)
                uu = cu + (pu - cu) * fl + nu * o; vv = cv + (pv - cv) * fl + nv * o
                return at(uu, vv, h)
            h0 = -0.002
            sec = [(-e, h0), (-T + e, h0), (-T, h0 + e), (-T, Wk - e), (-T + e, Wk), (-e, Wk), (0.0, Wk - e), (0.0, h0 + e)]
            rows.append([P_(o, h) for o, h in sec])
            if glow:
                c = Vector(P_(-T * 0.5, Wk + 0.0004))
                rim.append((c, Vector(P_(0.0, Wk)) - Vector(P_(-T, Wk))))
        lattice(g, node + '__' + sl, rows, close_i=True, close_j=True)
        # the ribbon lying on the face inside the loop (the loop's back: what shows through its open front)
        inner = [(cu + (pu - cu) * 0.97, cv + (pv - cv) * 0.97) for pu, pv in pts]
        g.put(node + '__' + sl, AK.soft(AK.oprism(inner, tuple(O), tuple(U), tuple(V), -0.002, T * 0.8), 0.0012, seg=1))
        if glow:
            tubes = []
            for c, side in rim:
                sd = side.normalized()
                tubes.append([tuple(c + (N * math.cos(q) + sd * math.sin(q)) * glow_r) for q in (2 * math.pi * j / 6 for j in range(6))])
            lattice(g, node + '__' + glow, tubes, close_i=True, close_j=True)
    # the tails, lying on the face, notched
    for path in tails:
        poly = tail_poly(path, tail_w[0], tail_w[1], 0.4 * tail_w[1])
        g.put(node + '__' + sl, AK.soft(AK.oprism(poly, tuple(O), tuple(U), tuple(V), -0.002, T * 1.05), 0.0018, seg=2))
    # the knot: a rounded lozenge standing a little proud of the loops, the ribbon wrapped round it
    ka, kb = knot_r
    prof = [(-0.002, 0.92), (0.003, 1.0), (W * 0.5, 1.04), (W + 0.002, 1.0), (W + 0.009, 0.78), (W + 0.0125, 0.3)]
    rings = [[at(knot[0] + ka * f * math.cos(2 * math.pi * j / 20), knot[1] + kb * f * math.sin(2 * math.pi * j / 20), h)
              for j in range(20)] for h, f in prof]
    lattice(g, node + '__' + sl, rings, close_j=True)
    c = Vector(at(knot[0], knot[1], W * 0.5))
    return tuple(round(x, 4) for x in c)


# ================================================================================ SNIPER: Gift Box (high, legendary)
def sniper_giftbox():
    """GIFT BOX (high tier): the sniper wrapped as a present. Its action is a gift box (a base and a lid lapping over it)
       tied with a ribbon cross, a big ribbon bow tied on its left flank (node xmas_bow, pivot = its knot: two open
       loops standing out of the flank, a wrapped knot, notched tails); the fore-end and the stock in the same paper,
       the stock tied with its own ribbon cross under a lid lapping over its butt; the barrel a paper tube with a red
       satin ribbon wound round it (node xmas_ribbon) between a gold muzzle band and a gold ferrule; a short ribbon
       wound round the scope between its gold rings; the ribbons' edges and the bow's rims glow gold; the bolt's knob
       a gold jingle bell; the magazine a little present tied with a ribbon cross. Paper green, ribbon red, gold"""
    import gun_set
    base = gun_set.BUILD['sniper']()
    gunkit.use_style('C')
    g = AK.ArtGun('w_sniper@sniper_giftbox')
    g.spots = dict(base.spots)
    for k, v in GB.items():
        if isinstance(v, tuple): g.slot(k, *v)
        else: g.slot(k, v)
    BY, SY = 0.02, g.spots['sight'][1]
    TH = 0.0062                               # the ribbon's thickness
    BW = 0.034                                # ... and width on the body
    # ---- the gift box (the action): a base and a lid lapping 6 mm over it, crisp box edges
    BZ0, BZ1, BYB, BYT, BHW = -0.345, 0.05, -0.096, 0.07, 0.047
    LY0 = 0.045
    ZK, YC = -0.132, 0.016                    # the ribbon round the box where the bow is tied, the box's flank ribbon
    box = AK.curve_slab(AK.outline(AK.rrect(BZ0, BZ1, BYB, LY0 + 0.012, 0.01)), BHW * 2, 0.0055)   # (its top hidden in the lid)
    lid = AK.curve_slab(AK.outline(AK.rrect(BZ0 - 0.006, BZ1 + 0.006, LY0, BYT, 0.01)), BHW * 2 + 0.012, 0.0055)
    g.put('body_wzA__paper', box, lid)
    TB = tree_of(box, lid)
    # ---- the fore-end (under the barrel, into the box) and the stock (out of the box's back), a lid over its butt
    FHW, SHW = 0.035, 0.037
    fore = AK.curve_slab(AK.outline([(-0.664, 0.008, 0.012), (-0.664, -0.05, 0.016), (-0.62, -0.074, 0.05),
                                     (-0.42, -0.086, 0.05), (-0.3, -0.086, 0.01), (-0.3, 0.008, 0.01)]), FHW * 2, 0.008)
    g.put('fore_wzA__paper', fore)
    stock = AK.curve_slab(AK.outline([(0.03, -0.07, 0.01), (0.2, -0.076, 's'), (0.3, -0.114, 's'), (0.43, -0.184, 's'),
                                      (0.594, -0.255, 0.012), (0.594, 0.088, 0.012), (0.33, 0.088, 0.03), (0.24, 0.062, 0.03),
                                      (0.03, 0.062, 0.01)]), SHW * 2, 0.006)
    slid = AK.curve_slab(AK.outline([(0.512, -0.226, 0.008), (0.6, -0.263, 0.008), (0.6, 0.094, 0.008), (0.512, 0.094, 0.008)]),
                         SHW * 2 + 0.012, 0.0055)
    g.put('stock_wzA__paper', stock, slid)
    TS = tree_of(stock, slid)
    grip = AK.curve_slab(AK.outline([(z, y, 0.012) for z, y in raked(0.135, -0.15, 0.215, 0.072, -0.14, taper=0.007)]),
                         0.058, 0.008)
    g.put('grip_wzA__paper', grip)
    # ---- the barrel: a paper tube tapering to the muzzle; the gold muzzle band and ferrule; the dark brake
    def rb(z): return 0.0405 + 0.004 * (z + 1.34) / 1.04
    NB = 28
    rings = []
    for z in [-1.342 + (1.042 * i / 26) for i in range(27)]:
        rings.append([(rb(z) * math.cos(2 * math.pi * j / NB), BY + rb(z) * math.sin(2 * math.pi * j / NB), z) for j in range(NB)])
    lattice(g, 'barrel_wzA__paper', rings, close_j=True)
    def gold_ring(piece, z0, z1, r, rr=0.0035, y=BY):
        """a gold band round the bore: rounded ends, its facets turned half a facet from the tube's"""
        prof = [(z0, r - 0.004), (z0, r - rr), (z0 + rr * 0.3, r - rr * 0.3), (z0 + rr, r), (z1 - rr, r),
                (z1 - rr * 0.3, r - rr * 0.3), (z1, r - rr), (z1, r - 0.004)]
        n = 32
        rings = [[(rr_ * math.cos(math.pi / n + 2 * math.pi * j / n), y + rr_ * math.sin(math.pi / n + 2 * math.pi * j / n), zz)
                  for j in range(n)] for zz, rr_ in prof]
        lattice(g, piece, rings, close_j=True)
    gold_ring('barrel_wzN__gold', -1.352, -1.31, 0.0505)
    gold_ring('fore_wzN__gold', -0.708, -0.662, rb(-0.69) + 0.0095)
    brake = AK.cyl(0.05, (0, BY, -1.482), (0, BY, -1.352), sides=24)
    vents = [AK.prism(AK.outline(AK.rrect(z0, z0 + 0.016, BY - 0.0175, BY + 0.0175, 0.0079)), 0.2) for z0 in (-1.458, -1.43, -1.402)]
    bore = AK.cyl(0.017, (0, BY, -1.5), (0, BY, -1.44), sides=16)
    g.put('barrel_wzB__dark', AK.soft(AK.cut(brake, bore, *vents), 0.004, seg=2))
    g.cyl('barrel_wzN__gold', 0.027, (0, BY, -1.4895), (0, BY, -1.476), sides=16, bev=0.002, hole=(0.017, 0.02))
    # ---- the ribbon wound round the barrel (node xmas_ribbon): three and a half turns of wide satin
    def helix(piece, R_of, axis_y, z0, z1, turns, W, th, m, a0=-0.25 * math.pi, taper=0.0, ends=(4, 4)):
        rows = []
        for i in range(m + 1):
            t = i / m
            z = z0 + (z1 - z0) * t
            th0 = a0 + 2 * math.pi * turns * t
            R = R_of(z)
            al = math.atan2((z1 - z0) / turns, 2 * math.pi * R)
            row = []
            for u in RIB_A:
                a = u * W / 2
                th_ = th0 - a * math.sin(al) / R
                zz = z + a * math.cos(al)
                Rz = R_of(zz)
                Nv = Vector((math.cos(th_), math.sin(th_), -taper)).normalized()
                row.append((Vector((Rz * math.cos(th_), axis_y + Rz * math.sin(th_), zz)), Nv))
            rows.append(row)
        band(g, piece, rows, th, ends=ends)
        return rows
    z0, z1 = -1.324, -0.69
    helix('xmas_ribbon_wzN__ribbon', rb, BY, z0, z1, 3.5, 0.048, TH * 1.15, 110, taper=0.004 / 1.04)
    # ---- the box's ribbon cross: one lengthwise round its flanks (tucked in where the fore-end and stock go in), one
    # round it where the bow is tied (laid over the first, a little thicker)
    def flat_ring(tree, centre_z, yc, w, half=0.5, steps=1200):
        rows = []
        for k in range(steps):
            a = 2 * math.pi * k / steps
            d = Vector((math.cos(a), 0.0, math.sin(a)))
            row = [cast(tree, Vector((0.0, yc + u * w / 2, centre_z)) + d * half, -d) for u in RIB_A]
            rows.append(row if all(row) else None)
        return rows
    rr = flat_ring(TB, (BZ0 + BZ1) / 2, YC, BW)
    rr = [r_ if r_ is None or abs(r_[4][0].x) > FHW + 0.004 or BZ0 + 0.012 < r_[4][0].z < BZ1 - 0.012 else None for r_ in rr]
    cross_k = lambda S: abs(S.z - ZK) < BW / 2 + 0.005
    for r_ in runs(rr)[0]:
        band(g, 'body_wzN__ribbon', thin(r_, 4.0, 0.03), TH, glow='body_wzN__glow', glow_r=0.0028, glow_skip=cross_k, ends=(4, 4))
    rr = ring_rows(TB, (0.0, (BYB + BYT) / 2), ZK, BW, steps=1200)
    run, closed = runs(rr)
    for r_ in run: band(g, 'body_wzN__ribbon', thin(r_, 4.0, 0.03), TH * 1.45, closed=closed)
    # ---- the stock's ribbon cross: lengthwise round the butt (over its lid, its ends in the box), across at ZS
    ZS, YS = 0.385, YC
    def flank(z, sx):
        return [cast(TS, Vector((sx * 0.3, YS + u * BW / 2, z)), Vector((-sx, 0, 0))) for u in RIB_A]
    cross_s = lambda S: abs(S.z - ZS) < BW / 2 + 0.005
    for sx in (-1, 1):
        rows = [flank(0.045 + (0.518 - 0.045) * i / 48, sx) for i in range(49)]
        band(g, 'stock_wzN__ribbon', thin(rows, 4.0, 0.03), TH, glow='stock_wzN__glow', glow_r=0.0028, glow_skip=cross_s, ends=(0, 3))
    rr = ring_rows(TS, (0.0, -0.04), ZS, BW, steps=1200)
    run, closed = runs(rr)
    for r_ in run: band(g, 'stock_wzN__ribbon', thin(r_, 4.0, 0.03), TH * 1.45, closed=closed)
    # ---- the bow, tied on the box's left flank over the crossing (node xmas_bow)
    XF = -(BHW + TH * 1.3)
    knot = ribbon_bow(g, 'xmas_bow_wzN', (XF, 0.0, 0.0), (0, 0, 1), (0, 1, 0), (ZK, YC + 0.004),
                      [(148.0, 0.19, 0.11), (32.0, 0.19, 0.11)], W=0.05, T=0.0072,
                      tails=[bez((ZK - 0.012, YC - 0.006), (ZK - 0.036, YC - 0.05), (ZK - 0.066, YC - 0.095), 12),
                             bez((ZK + 0.012, YC - 0.006), (ZK + 0.034, YC - 0.048), (ZK + 0.062, YC - 0.09), 12)],
                      tail_w=(0.034, 0.04), glow='glow', knot_r=(0.027, 0.034))
    PIVOTS['sniper@sniper_giftbox'] = {'xmas_bow': knot, 'xmas_ribbon': (0.0, BY, round((z0 + z1) / 2, 4))}
    # ---- the scope: chunky, dark, on the aim line; gold rims front and back, gold rings on dark legs, a ribbon wound
    # round it between the rings
    SZ0, SZ1 = -0.43, 0.175
    def turned(piece, prof, n=24, turn=0.0, loop=False):
        rings = [[(r * math.cos(turn + 2 * math.pi * j / n), SY + r * math.sin(turn + 2 * math.pi * j / n), z) for j in range(n)]
                 for z, r in prof]
        lattice(g, piece, rings, close_i=loop, close_j=True)
    turned('scope_wzA__paper', [(SZ0 + 0.012, 0.028), (SZ0 + 0.012, 0.0345), (SZ0 + 0.016, 0.0355), (SZ0 + 0.052, 0.0355),
                               (SZ0 + 0.064, 0.033), (SZ0 + 0.092, 0.0265), (SZ1 - 0.09, 0.0265), (SZ1 - 0.07, 0.0305),
                               (SZ1 - 0.06, 0.033), (SZ1 - 0.016, 0.033), (SZ1 - 0.012, 0.032), (SZ1 - 0.012, 0.026)])
    turned('scope_wzN__gold', [(SZ0, 0.0262), (SZ0, 0.0352), (SZ0 + 0.003, 0.0372), (SZ0 + 0.011, 0.0374),
                               (SZ0 + 0.014, 0.0352), (SZ0 + 0.014, 0.0262)], turn=math.pi / 24, loop=True)
    turned('scope_wzN__gold', [(SZ1 - 0.014, 0.0245), (SZ1 - 0.014, 0.033), (SZ1 - 0.011, 0.0352), (SZ1 - 0.003, 0.0352),
                               (SZ1, 0.033), (SZ1, 0.0245)], turn=math.pi / 24, loop=True)
    g.cylz('lens_wzN__glass', 0.0272, SZ0 + 0.002, SZ0 + 0.006, y=SY, sides=24, bev=0)
    g.cylz('lens_wzN__glass', 0.0252, SZ1 - 0.006, SZ1 - 0.002, y=SY, sides=24, bev=0)
    g.cyl('scope_wzB__dark', 0.0115, (0, SY + 0.02, -0.118), (0, SY + 0.0395, -0.118), sides=12, bev=0.0025)
    g.cyl('scope_wzN__gold', 0.0125, (0, SY + 0.039, -0.118), (0, SY + 0.0445, -0.118), sides=12, bev=0.0018)
    g.cyl('scope_wzB__dark', 0.0095, (0.02, SY, -0.118), (0.0385, SY, -0.118), sides=12, bev=0.0022)
    for zm in (-0.215, 0.0):
        turned('scope_wzN__gold', [(zm - 0.01, 0.0262), (zm - 0.01, 0.0322), (zm - 0.007, 0.0348), (zm + 0.007, 0.0348),
                                   (zm + 0.01, 0.0322), (zm + 0.01, 0.0262)], turn=math.pi / 24, loop=True)
        leg = AK.curve_slab(AK.outline([(zm - 0.017, BYT - 0.006, 0.005), (zm + 0.017, BYT - 0.006, 0.005),
                                        (zm + 0.011, SY - 0.024, 0.005), (zm - 0.011, SY - 0.024, 0.005)]), 0.026, 0.005)
        g.put('scope_wzN__gold', leg)
    helix('scope_wzN__ribbon', lambda z: 0.0265, SY, -0.213, -0.002, 2.0, 0.018, 0.0048, 60, a0=0.6 * math.pi,
          ends=(4, 4))
    # ---- the bolt (node "bolt"): the base gun's, out of the box's right flank, its knob a gold jingle bell
    g.cylz('bolt_wzB__dark', 0.017, -0.06, 0.08, y=BY, x=0.04, sides=10, bev=0.002)
    g.cyl('bolt_wzB__dark', 0.0125, (0.046, BY, 0.045), (0.092, BY - 0.03, 0.062), sides=10, bev=0.002)
    BC = Vector((0.101, BY - 0.038, 0.064))
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=0.0215)
    for v in bm.verts: v.co = _bl(BC + _wp(v.co))
    bell = AK._obj(bm, 'bell')
    slit = AK.prism([(BC.z - 0.03, BC.y - 0.03), (BC.z + 0.03, BC.y - 0.03), (BC.z + 0.03, BC.y - 0.0085),
                     (BC.z - 0.03, BC.y - 0.0085)], 0.0068, x=BC.x)
    holes = [AK.cyl(0.0056, (BC.x, BC.y - 0.03, BC.z + sz * 0.0125), (BC.x, BC.y - 0.0075, BC.z + sz * 0.0125), sides=14) for sz in (-1, 1)]
    g.put('bolt_wzN__gold', AK.cut(bell, slit, *holes))
    g.ring('bolt_wzN__gold', 0.0234, 0.018, tuple(BC + Vector((0, 0.004, 0))), tuple(BC + Vector((0, 0.0075, 0))), sides=24, bev=0.0012)
    # ---- the magazine: a little present of its own (static on the sniper, where the base gun's is), a ribbon cross
    MZ0, MZ1 = -0.236, -0.104
    mag = AK.curve_slab(AK.outline(AK.rrect(MZ0, MZ1, -0.156, -0.08, 0.012)), 0.066, 0.006)
    g.put('mag_wzA__paper', mag)
    MT = tree_of(mag)
    MZ = (MZ0 + MZ1) / 2
    rr = ring_rows(MT, (0.0, -0.118), MZ, 0.02, half=0.2, steps=600, valid=lambda row: row[4][0].y < BYB + 0.002)
    for run in runs(rr)[0]: band(g, 'mag_wzN__ribbon', thin(run, 4.0, 0.03), 0.0046, ends=(3, 3))
    rows = []
    for k in range(600):
        a = 2 * math.pi * k / 600
        d = Vector((0.0, math.sin(a), math.cos(a)))
        row = [cast(MT, Vector((u * 0.01, -0.118, MZ)) + d * 0.2, -d) for u in RIB_A]
        rows.append(row if all(row) and row[4][0].y < BYB + 0.002 else None)
    for run in runs(rows)[0]: band(g, 'mag_wzN__ribbon', thin(run, 4.0, 0.03), 0.0062, ends=(3, 3))
    # ---- the trigger guard and trigger (dark)
    g.put('guard_wzB__dark', AK.curve_sweep(AK.path([(-0.008, -0.09, 'c'), (-0.008, -0.12, 0.016), (0.008, -0.136, 0.03),
                                                       (0.112, -0.136, 'c')]), 0.016, 0.026, 0.006))
    trigger(g, 'guard_wzB__dark', 0.055, -0.066, -0.118)
    return g.done()


# ============================================================================ PISTOL: Candy Cane (basic, rare)
def cane_tube(g, node, pts, r, sl_a, sl_b, turn=0.03, k=2, NP=24, step=0.0022, cap_end=True, cap_start=False,
              lift=0.0006, groove=0.0004):
    """a candy-cane rod along a path [(x, y, z)] (radius r): 2k stripes twisting round it one turn every `turn` metres,
       sl_a raised `lift` over sl_b, a fine groove where they meet; the end(s) rounded. Built on a grid that twists with
       the stripes, so every colour edge is a grid line (crisp, no smear) and the stripe pieces share their edges"""
    V = [Vector(p) for p in pts]
    # (resampled evenly along the path)
    L = [0.0]
    for a, b in zip(V, V[1:]): L.append(L[-1] + (b - a).length)
    n = max(4, int(L[-1] / step))
    C, S = [], []
    for q in range(n + 1):
        sq = L[-1] * q / n
        i = min(len(V) - 2, max(0, next((t for t in range(len(L) - 1) if L[t + 1] >= sq), len(L) - 2)))
        u = (sq - L[i]) / max(L[i + 1] - L[i], 1e-9)
        C.append(V[i].lerp(V[i + 1], u)); S.append(sq)
    T = [(C[min(n, q + 1)] - C[max(0, q - 1)]).normalized() for q in range(n + 1)]
    up = Vector((1, 0, 0)) if abs(T[0].x) < 0.9 else Vector((0, 1, 0))
    Nn = [(up - T[0] * up.dot(T[0])).normalized()]
    for q in range(1, n + 1):
        w = Nn[-1] - T[q] * Nn[-1].dot(T[q]); Nn.append(w.normalized())
    Bn = [T[q].cross(Nn[q]) for q in range(n + 1)]
    per = NP // (2 * k)
    def rad(j, scale=1.0):
        if j % per == 0: return (r - groove) * scale
        return (r + (lift if (j // per) % 2 == 0 else 0.0)) * scale
    rows = []          # [(centre, N, B, radius scale, arc length)]
    if cap_start:
        for t in (4, 3, 2, 1):
            th = math.pi / 2 * t / 4.6
            rows.append((C[0] - T[0] * r * math.sin(th), Nn[0], Bn[0], math.cos(th), S[0] - r * math.sin(th)))
    for q in range(n + 1): rows.append((C[q], Nn[q], Bn[q], 1.0, S[q]))
    if cap_end:
        for t in (1, 2, 3, 4):
            th = math.pi / 2 * t / 4.6
            rows.append((C[n] + T[n] * r * math.sin(th), Nn[n], Bn[n], math.cos(th), S[n] + r * math.sin(th)))
    grid = []
    for c, nn, bb, sc, sq in rows:
        ring = []
        for j in range(NP + 1):
            ph = 2 * math.pi * j / NP + 2 * math.pi * sq / turn
            ring.append(c + (nn * math.cos(ph) + bb * math.sin(ph)) * rad(j % NP, sc))
        grid.append(ring)
    for w in range(2 * k):
        bm = bmesh.new()
        Vs = [[bm.verts.new(P(*row[j])) for j in range(w * per, (w + 1) * per + 1)] for row in grid]
        for a in range(len(Vs) - 1):
            for b in range(per):
                f = bm.faces.new([Vs[a][b], Vs[a + 1][b], Vs[a + 1][b + 1], Vs[a][b + 1]])
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-7)
        bm.normal_update()
        bad = []
        for f in bm.faces:
            fc = _wp(f.calc_center_median())
            q = min(range(len(rows)), key=lambda t: (rows[t][0] - fc).length_squared)
            if _wp(f.normal).dot(fc - rows[q][0]) < 0: bad.append(f)
        if bad: bmesh.ops.reverse_faces(bm, faces=bad)
        g._add(node + '__' + (sl_a if w % 2 == 0 else sl_b), bm, smooth=lambda f: True)


def swirl_disc(g, node, centre, sx, R, sl_a, sl_b, sl_rim, wedges=8, twist=3.4, rk=0.0, NR=13, NP=64):
    """a peppermint swirl set into a flat face at |x| = |centre.x| (side sx): a low domed disc R across, `wedges`
       wedges in two colours (sl_a, sl_b) twisted `twist` radians from the middle to the rim, a shallow groove where
       they meet, a rounded rim round it (sl_rim) running down into the face. Built on a twisted polar grid, so every
       colour edge is a grid line (clean, no staircase) and the pieces share their edges exactly"""
    cx, cy, cz = centre
    Ri = R - 0.0032
    H0, H1 = 0.0046, 0.0028                       # the dome's height at the middle and at the rim's inner edge
    per = NP // wedges
    def P3(r, th, n):
        return (cx + sx * n, cy + r * math.sin(th), cz + r * math.cos(th))
    def th_of(r, j):
        return 2 * math.pi * j / NP + rk - twist * r / R
    def top(r, j):
        n = H0 - (H0 - H1) * (r / Ri) ** 2
        if j % per == 0 and r > 0.0025: n -= 0.0006 * min(1.0, (r - 0.0025) / 0.002)
        return n
    rs = [Ri * (i / NR) ** 0.85 for i in range(NR + 1)]
    for w in range(wedges):
        grid = []
        for i, r in enumerate(rs):
            grid.append([P3(r, th_of(r, j), top(r, j)) for j in range(w * per, (w + 1) * per + 1)])
        lattice(g, node + '__' + (sl_a if w % 2 == 0 else sl_b), grid, cap=False, inside=(cx - sx * 0.008, cy, cz))
    # the rim: from the dome's edge up over a rounded lip and down into the face
    prof = [(Ri, H1), (Ri + 0.0006, H1 + 0.0009), (Ri + 0.0016, H1 + 0.0014), (R - 0.0012, H1 + 0.0012),
            (R - 0.0002, H1 - 0.0004), (R, H1 - 0.0022), (R, -0.0042)]
    grid = []
    for r, n in prof:
        grid.append([P3(r, th_of(min(r, Ri), j), n if r > Ri else top(Ri, j)) for j in range(NP)])
    lattice(g, node + '__' + sl_rim, grid, close_j=True, cap=False, inside=(cx - sx * 0.008, cy, cz))


def pistol_candycane():
    """CANDY CANE (basic tier): the live Plan B itself, its parts in their places, repainted, softened to one rounded
       candy language and three parts swapped. The slide a rounded bar of glossy hard candy wound with bold red stripes
       that twist round it (raised bands draped on it, round the nose in front of the frame, end to end); the frame,
       grip and magazine base the base gun's outlines with round edges, red and white; the trigger guard a candy cane
       bent round the trigger; each grip panel white with a mint-and-white peppermint swirl in a red rim set into it;
       the hammer a little striped candy-cane hook out of the tang; a mint glow on the front sight, a dark bore.
       Candy white, candy red, mint"""
    from gun_sets_cute3 import rebase, pb_tag
    gunkit.use_style('C')
    g = AK.ArtGun('w_pistol@pistol_candycane')
    for k, v in CC.items():
        if isinstance(v, tuple): g.slot(k, *v)
        else: g.slot(k, v)
    # the base gun: its spots and moving nodes; only the barrel and the hidden magazine body are kept as they are, the
    # rest is rebuilt below on the base's own outlines (round edges instead of chamfers)
    rebase(g, 'pistol', pb_tag, dict(slide=None, sights=None, grooves=None, slideblack=None, hammer=None, bushing=None,
                                     plug=None, barrel='body_wzB__dark', frame=None, tguard=None, trigger=None,
                                     stop=None, safety=None, grip=None, tang=None, panels=None, screws=None,
                                     mag='mag_wzB__red', magbase=None))
    BY, SY = 0.03, g.spots['sight'][1]
    RK = -0.297
    def slab(piece, pts, w, r, x=0.0, fil=0.006):
        g.put(piece, AK.curve_slab(AK.outline([(z, y, fil) for z, y in pts]), w, r, x=x))
    # ---- the frame (red): the rails and dust cover, the grip, the grip safety's tail; the magazine base (white)
    slab('body_wzB__red', [(-0.19, -0.017), (0.0, -0.017), (0.03, -0.024), (0.056, -0.012), (0.056, 0.005), (-0.19, 0.005)],
         0.04, 0.0045)
    slab('grip_wzB__red', raked(0.032, -0.072, 0.142, 0.06, -0.297, taper=0.003), 0.044, 0.006, fil=0.012)
    g.put('grip_wzB__red', AK.curve_slab(AK.outline([(0.038, 0.004, 0.005), (0.06, 0.004, 0.006), (0.077, -0.002, 0.008),
                                                     (0.086, -0.01, 0.005), (0.082, -0.019, 0.005), (0.066, -0.019, 0.004),
                                                     (0.052, -0.032, 0.005), (0.04, -0.028, 0.005)]), 0.034, 0.0045))
    slab('grip_wzA__white', raked(0.0325, -0.0745, 0.108, 0.043, -0.297), 0.052, 0.004, fil=0.008)
    slab('mag_wzN__white', raked(0.0545, -0.1445, 0.014, 0.066, -0.297), 0.048, 0.0045, fil=0.006)
    # the trigger (white) and a round candy button for the slide stop
    g.put('body_wzN__white', AK.curve_slab(AK.outline([(-0.051, -0.016, 0.004), (-0.035, -0.016, 0.004), (-0.034, -0.034, 's'),
                                                       (-0.037, -0.05, 's'), (-0.043, -0.0605, 0.005), (-0.053, -0.0595, 0.005),
                                                       (-0.049, -0.047, 's'), (-0.047, -0.031, 's')]), 0.013, 0.003))   # (a curved blade)
    g.cyl('body_wzN__white', 0.0068, (-0.018, -0.004, -0.08), (-0.0246, -0.004, -0.08), sides=16, bev=0.0018)
    # the barrel's dark bore
    g.cylz('body_wzN__black', 0.0057, -0.2365, -0.2315, y=BY, sides=12, bev=0)
    # ---- the trigger guard: a candy cane bent from the dust cover round the trigger into the grip
    gp = [(0.0, -0.01, -0.0995), (0.0, -0.028, -0.1008), (0.0, -0.046, -0.0995), (0.0, -0.058, -0.0935),
          (0.0, -0.066, -0.083), (0.0, -0.0698, -0.068), (0.0, -0.0705, -0.04), (0.0, -0.0705, -0.01), (0.0, -0.0705, 0.014)]
    cane_tube(g, 'body_wzN', gp, 0.0072, 'red', 'white', turn=0.04, k=2, cap_end=False)
    # ---- the slide (node "slide"): the base's outline, a candy bar with every edge rounded; the red bushing
    slide = AK.curve_slab(AK.outline([(-0.248, -0.017, 0.011), (-0.19, -0.017, 0.0095), (-0.19, 0.004, 0.003),
                                      (0.054, 0.004, 0.0095), (0.054, 0.052, 0.0105), (-0.248, 0.052, 0.013)]), 0.044, 0.0088)
    g.put('slide_wzA__white', slide)
    TSL = tree_of(slide)
    g.put('slide_wzN__red', AK.soft(AK.tube(0.0165, 0.0094, (0, BY, -0.2545), (0, BY, -0.243), sides=24), 0.0016, seg=2))
    # (the sights stand on the slide as on the base gun, their feet sunk 6 mm: clear of the stripes' undersides)
    SG.blade(g, 'slide_wzN__dark', -0.226, SY, 0.046, w=0.0055, depth=0.012, glow_piece='slide_wzN__mintglow')
    SG.notch(g, 'slide_wzN__dark', 0.044, SY, 0.046, 0.03, depth=0.008, nw=0.3, nd=0.0036)
    # ---- the stripes: bold red bands twisting round the slide, 2.6 mm proud
    AXY = 0.028
    def hit(th, z):
        d = Vector((-math.sin(th), math.cos(th), 0.0))            # (th 0 = straight up, + toward the left side)
        return cast(TSL, Vector((0.0, AXY, z)) + d * 0.2, -d)
    # the arc length round the slide's section (at the middle of the slide) as a function of the angle
    M = 1440
    ths = [-math.pi + 2 * math.pi * i / M for i in range(M + 1)]
    pts = [hit(t, -0.08)[0] for t in ths]
    cum = [0.0]
    for i in range(1, len(pts)): cum.append(cum[-1] + (pts[i] - pts[i - 1]).length)
    mid = cum[M // 2]
    sarr = np.array(cum) - mid; tharr = np.array(ths)
    PER = cum[-1]
    def th_of(s_):   # (s from the top centre, + over the left side; wraps round)
        s_ = (s_ + PER / 2) % PER - PER / 2
        return float(np.interp(s_, sarr, tharr))
    SLOPE, WZ, STH = 0.92, 0.019, 0.0021
    D = SLOPE * PER / 4                       # (four stripes to a turn: a stripe meets itself round the nose)
    def valid(S):
        if S.z > 0.0515 or S.z < -0.2455: return False
        return S.y > 0.0068 or S.z < -0.1925
    for kk in range(-3, 14):
        zk = -0.262 + kk * D
        rows = []
        for i in range(0, 241):
            s_ = -PER * 0.5 + PER * i / 240              # (one turn, from the bottom round to the bottom)
            th = th_of(s_)
            zc = zk - SLOPE * s_
            row = []
            for u in RIB_A:
                h_ = hit(th, zc + u * WZ / 2)
                if h_ is None: row = None; break
                row.append(h_)
            rows.append(row if row and all(valid(S) for S, N in row) else None)
        for run in runs(rows, closed=False)[0]:
            mid_ = [r_[len(r_) // 2][0] for r_ in run]
            if sum((b_ - a_).length for a_, b_ in zip(mid_, mid_[1:])) < 0.04: continue   # (no stray scraps at the ends)
            band(g, 'slide_wzN__red', thin(run, 9.0, 0.014), STH, sink=0.0012, ends=(2, 2))
    # ---- the hammer (node "hammer", about its pin (0, 0.0048, 0.0545)): a little striped candy-cane hook curling back,
    # kept under the slide's top line, growing out of the frame's tang
    hp = [(0.0, -0.008, 0.0612), (0.0, 0.002, 0.0622), (0.0, 0.012, 0.0645), (0.0, 0.02, 0.0668)]
    hc, hr = (0.0795, 0.024), 0.0115
    for a in range(168, -46, -6):
        t = math.radians(a)
        hp.append((0.0, hc[1] + hr * math.sin(t), hc[0] + hr * math.cos(t)))
    cane_tube(g, 'hammer_wzN', hp, 0.0062, 'red', 'white', turn=0.036, k=2)
    # ---- the grip panels: a peppermint swirl set into each, in a red rim
    for sx in (-1, 1):
        swirl_disc(g, 'grip_wzN', (sx * 0.026, -0.0745, 0.0325), sx, 0.0222, 'mint', 'white', 'red', rk=0.6 if sx < 0 else 2.2)
    return g.done()


SKINS = {'sniper@sniper_giftbox': sniper_giftbox, 'pistol@pistol_candycane': pistol_candycane}



# ================================================================================================ the materials
# what each slot is made of (exported with the models: export_weapons.py reads metal / rough into each piece's look)
MATS = {'gold': (0.85, 0.3), 'ribbon': (0.0, 0.36), 'paper': (0.0, 0.72), 'dark': (0.15, 0.45), 'black': (0.0, 0.6),
        'white': (0.0, 0.16), 'red': (0.0, 0.18), 'mint': (0.0, 0.16)}


def _mat_pass(render=False):
    """every material in the scene set to its slot's metal / roughness (MATS); render: the satin's sheen and the glow
       slots' light turned up for the renders (Roblox's Neon blooms by itself)"""
    for m in bpy.data.materials:
        if not m.node_tree: continue
        b = m.node_tree.nodes.get('Principled BSDF')
        if not b: continue
        slot = m.name.split('.')[0]
        if slot in MATS:
            b.inputs['Metallic'].default_value, b.inputs['Roughness'].default_value = MATS[slot]
        if render:
            if slot == 'ribbon' and 'Sheen Weight' in b.inputs:
                b.inputs['Sheen Weight'].default_value = 0.6; b.inputs['Sheen Roughness'].default_value = 0.35
            if slot in ('white', 'red', 'mint') and 'Coat Weight' in b.inputs:
                b.inputs['Coat Weight'].default_value = 0.35; b.inputs['Coat Roughness'].default_value = 0.08
            if b.inputs['Emission Strength'].default_value > 0: b.inputs['Emission Strength'].default_value = 7.0


def export_kit(g, out_dir):
    """gunkit's Gun.export with the materials (MATS) on: <out_dir>/<name>.glb, the plain kit model"""
    import json
    bpy.ops.wm.read_factory_settings(use_empty=True)
    objs = g.to_scene()
    _mat_pass()
    root = bpy.data.objects.new(g.name, None)
    bpy.context.scene.collection.objects.link(root)
    lo, hi = g.bounds()
    root['jf'] = json.dumps({'kind': 'weapon', 'id': g.name[2:], 'set': 'kit', 'lo': lo, 'hi': hi, 'spots': g.spots})
    for o in objs: o.parent = root
    path = os.path.join(out_dir, g.name + '.glb')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=False, export_apply=True,
                              export_animations=False, export_yup=True, export_extras=True, export_vertex_color='NONE')
    return path, lo, hi, g.tris(), len(g.pieces)


# ================================================================================================ the material bake
# each slot's material, painted into the albedo before artist_kit's AO, gradient and edge line go over it:
#   paper   wrapping paper: a soft uneven sheen and a few long fold creases (a dark fold line with a lit side)
#   ribbon  satin: a lit sheen along the dome of the ribbon, a fine weave shimmer
#   gold    brushed gold: streaks along the gun, a warm lit sheen
#   dark    a faint grain
#   white / red / mint   glossy hard candy: a crisp lit highlight on the rounded tops, a faint sugar grain
TEX = {
    'paper': dict(kind='paper'), 'ribbon': dict(kind='satin'), 'gold': dict(kind='gold'), 'dark': dict(kind='grain'),
    'white': dict(kind='candy', hl=0.55), 'red': dict(kind='candy', hl=0.42), 'mint': dict(kind='candy', hl=0.5),
}
LIGHT = (-0.42, 0.35, 0.84)   # (Blender frame: from the left, a little behind, above) the baked sheen's light


def _albedo(nodes, links, m, g):
    """the albedo network of one slot's material (see TEX): returns the colour socket"""
    slot = m.name.split('.')[0]
    col = m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value
    rec = TEX.get(slot)
    rgb = nodes.new('ShaderNodeRGB'); rgb.outputs[0].default_value = col
    if not rec: return rgb.outputs[0]
    kind = rec['kind']
    tc = nodes.new('ShaderNodeTexCoord')
    def math_(op, a, b=None, clamp=False):
        n = nodes.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: links.new(v, n.inputs[i])
        return n.outputs[0]
    def vmath(op, a, b=None, s=None):
        n = nodes.new('ShaderNodeVectorMath'); n.operation = op
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, tuple): n.inputs[i].default_value = v
            else: links.new(v, n.inputs[i])
        if s is not None:
            if isinstance(s, (int, float)): n.inputs['Scale'].default_value = s
            else: links.new(s, n.inputs['Scale'])
        return n.outputs['Value' if op in ('DOT_PRODUCT', 'LENGTH', 'DISTANCE') else 'Vector']
    def noise(scale, detail=2.0, rough=0.5, vec=None):
        n = nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough
        links.new(vec or tc.outputs['Object'], n.inputs['Vector'])
        return n.outputs['Fac']
    def ramp(x, a, b):   # 0 below a, 1 above b, smooth between
        n = nodes.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'
        n.inputs['From Min'].default_value = a; n.inputs['From Max'].default_value = b
        links.new(x, n.inputs['Value'])
        return n.outputs['Result']
    def toward(c, target, k):   # c + (target - c) k
        return vmath('ADD', c, vmath('SCALE', vmath('SUBTRACT', target, c), s=k))
    geo = nodes.new('ShaderNodeNewGeometry')
    L = Vector(LIGHT).normalized()
    ndl = vmath('DOT_PRODUCT', geo.outputs['Normal'], tuple(L))
    base = rgb.outputs[0]
    if kind == 'paper':
        sheen = math_('ADD', 0.955, math_('MULTIPLY', noise(3.5, 3.0, 0.55), 0.09))
        vor = nodes.new('ShaderNodeTexVoronoi'); vor.feature = 'DISTANCE_TO_EDGE'
        vor.inputs['Scale'].default_value = 2.6; vor.inputs['Randomness'].default_value = 0.8
        st = nodes.new('ShaderNodeMapping'); st.inputs['Scale'].default_value = (2.4, 0.55, 2.4)   # (long folds along the gun)
        links.new(tc.outputs['Object'], st.inputs['Vector']); links.new(st.outputs['Vector'], vor.inputs['Vector'])
        dist = vor.outputs['Distance']
        dark = math_('SUBTRACT', 1.0, ramp(dist, 0.003, 0.011))             # 1 on the fold line
        lit = math_('MULTIPLY', ramp(dist, 0.008, 0.014), math_('SUBTRACT', 1.0, ramp(dist, 0.018, 0.034)))
        mult = math_('MULTIPLY', sheen, math_('ADD', math_('SUBTRACT', 1.0, math_('MULTIPLY', dark, 0.17)), math_('MULTIPLY', lit, 0.08)))
        c = vmath('SCALE', base, s=mult)
        hl = ramp(ndl, 0.62, 0.98)
        return toward(c, tuple(min(1.0, x * 1.6 + 0.02) for x in col[:3]), math_('MULTIPLY', hl, 0.22))
    if kind == 'satin':
        weave = math_('ADD', 0.965, math_('MULTIPLY', noise(160.0, 1.0, 0.4), 0.07))
        c = vmath('SCALE', base, s=weave)
        hl = ramp(ndl, 0.45, 0.95)
        lite = tuple(min(1.0, x * 2.1 + 0.035) for x in col[:3])
        return toward(c, lite, math_('MULTIPLY', hl, 0.5))
    if kind == 'gold':
        mp = nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (14.0, 1.2, 14.0)
        links.new(tc.outputs['Object'], mp.inputs['Vector'])
        streak = math_('ADD', 0.9, math_('MULTIPLY', noise(30.0, 4.0, 0.6, mp.outputs['Vector']), 0.2))
        c = vmath('SCALE', base, s=streak)
        hl = ramp(ndl, 0.35, 0.92)
        return toward(c, (1.0, 0.86, 0.52), math_('MULTIPLY', hl, 0.45))
    if kind == 'grain':
        return vmath('SCALE', base, s=math_('ADD', 0.97, math_('MULTIPLY', noise(60.0, 2.0, 0.5), 0.06)))
    if kind == 'candy':
        c = vmath('SCALE', base, s=math_('ADD', 0.985, math_('MULTIPLY', noise(220.0, 1.0, 0.4), 0.03)))
        hl = ramp(ndl, 0.74, 0.93)
        return toward(c, (1.0, 1.0, 1.0), math_('MULTIPLY', hl, rec.get('hl', 0.5)))
    return base


def bake(g, out_dir):
    """artist_kit.bake_gun with the materials (TEX) painted into the albedo"""
    orig = AK._bake_emit
    def patched(objs, img, build, margin=10):
        if img.name.startswith('albedo'):
            build = lambda nodes, links, m: _albedo(nodes, links, m, g)
        return orig(objs, img, build, margin)
    orig_x = AK._export
    def exported(path):
        _mat_pass()
        return orig_x(path)
    AK._bake_emit = patched; AK._export = exported
    try:
        return AK.bake_gun(g, out_dir, ao=getattr(g, 'ao', None))
    finally:
        AK._bake_emit = orig; AK._export = orig_x


# ================================================================================================ the renders
def _studio(W, H, samples=48):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    try:
        pr = bpy.context.preferences.addons['cycles'].preferences
        pr.compute_device_type = 'OPTIX'; pr.get_devices()
        for d in pr.devices: d.use = d.type == 'OPTIX'
        sc.cycles.device = 'GPU' if any(d.type == 'OPTIX' for d in pr.devices) else 'CPU'
    except Exception:
        sc.cycles.device = 'CPU'
    if os.environ.get('JF_BAKE_DEVICE', '').upper() == 'CPU': sc.cycles.device = 'CPU'
    sc.cycles.samples = samples; sc.cycles.use_denoising = True
    sc.cycles.sample_clamp_indirect = 3.0; sc.cycles.sample_clamp_direct = 12.0
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); sc.world = w
    nt = w.node_tree if w.node_tree else None
    if nt is None:
        w.use_nodes = True; nt = w.node_tree
    nt.nodes['Background'].inputs[0].default_value = (0.055, 0.06, 0.075, 1)
    nt.nodes['Background'].inputs[1].default_value = 1.0
    try:   # (a soft bloom on what is brighter than white: the Neon glow, as Roblox draws it)
        ng = bpy.data.node_groups.new('comp', 'CompositorNodeTree')
        ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        sc.compositing_node_group = ng
        rl = ng.nodes.new('CompositorNodeRLayers'); gl = ng.nodes.new('CompositorNodeGlare'); go = ng.nodes.new('NodeGroupOutput')
        gl.inputs['Type'].default_value = 'Bloom'; gl.inputs['Threshold'].default_value = 2.2
        gl.inputs['Strength'].default_value = 0.6; gl.inputs['Size'].default_value = 0.4
        ng.links.new(rl.outputs['Image'], gl.inputs['Image']); ng.links.new(gl.outputs[0], go.inputs[0])
    except Exception as ex:
        print('BLOOM off:', ex)
    return sc


def _lights(sc, ctr, size):
    for name, loc, en, sz in (('key', (-1.6, -1.0, 2.2), 150, 1.6), ('fill', (1.8, 1.2, 0.8), 45, 2.0),
                              ('rim', (0.4, 2.6, 1.4), 110, 1.2), ('low', (-1.2, 0.3, -1.4), 20, 2.0)):
        L = bpy.data.lights.new(name, 'AREA'); L.energy = en * size * size; L.size = sz * size
        o = bpy.data.objects.new(name, L); sc.collection.objects.link(o)
        o.location = ctr + Vector(loc) * size
        o.rotation_euler = (ctr - o.location).to_track_quat('-Z', 'Y').to_euler()


def _load(path, at=None):
    bpy.ops.import_scene.gltf(filepath=path)
    objs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    roots = [o for o in bpy.context.scene.objects if o.parent is None and o.type != 'LIGHT' and o.type != 'CAMERA']
    if at is not None:
        holder = bpy.data.objects.new('hold', None); bpy.context.scene.collection.objects.link(holder)
        for r in roots: r.parent = holder
        holder.matrix_world = at
    bpy.context.view_layer.update()
    lo = Vector((1e9,) * 3); hi = -lo
    for o in objs:
        for v in o.bound_box:
            w = o.matrix_world @ Vector(v); lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
    _mat_pass(render=True)
    return lo, hi


def _cam(sc, loc, look, lens=50.0, ortho=None):
    cd = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', cd); sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if ortho: cd.type = 'ORTHO'; cd.ortho_scale = ortho
    else: cd.lens = lens
    cd.clip_start = 0.005; cd.clip_end = 100
    sc.camera = o


def _hold_matrix(wid):
    import re
    here = os.path.dirname(os.path.abspath(__file__))
    src = open(os.path.join(here, '..', '..', 'roblox', 'src', 'shared', 'Weapons.luau'), encoding='utf8').read()
    p, r, s = [0.2, -0.2, -0.38], [0, 0.04, 0], 0.7
    for m in re.finditer(r'\n\t(\w+) = \{\n\t\tid = "(\w+)"(.*?)\n\t\},', src, re.S):
        if m.group(2) != wid: continue
        v = re.search(r'vm = \{ p = Vector3\.new\(([^)]*)\) \* S, r = Vector3\.new\(([^)]*)\), s = ([\d.]+)', m.group(3))
        if v: p, r, s = [float(x) for x in v.group(1).split(',')], [float(x) for x in v.group(2).split(',')], float(v.group(3))
    C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    rot = Matrix.Rotation(r[0], 4, 'X') @ Matrix.Rotation(r[1], 4, 'Y') @ Matrix.Rotation(r[2], 4, 'Z')
    return C @ (Matrix.Translation(Vector(p)) @ rot @ Matrix.Scale(s, 4)) @ C.inverted()


def _png(path):
    im = bpy.data.images.load(path)
    a = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)
    bpy.data.images.remove(im)
    return a


def _save(path, a):
    H, W = a.shape[:2]
    im = bpy.data.images.new(os.path.basename(path), W, H, alpha=False)
    im.pixels.foreach_set(np.ascontiguousarray(a, dtype=np.float32).ravel())
    im.filepath_raw = path; im.file_format = 'PNG'; im.save()
    bpy.data.images.remove(im)


def _fit(a, W, H, bg=(0.055, 0.06, 0.075)):
    """a picture scaled (nearest-box) to fit W x H, centred on the background"""
    h, w = a.shape[:2]
    k = min(W / w, H / h)
    nw, nh = max(1, int(w * k)), max(1, int(h * k))
    ys = (np.arange(nh) / k).astype(int).clip(0, h - 1); xs = (np.arange(nw) / k).astype(int).clip(0, w - 1)
    # (box filter when shrinking: average the source block under each target pixel)
    if k < 1:
        f = int(round(1 / k))
        hh, ww = (h // f) * f, (w // f) * f
        small = a[:hh, :ww].reshape(hh // f, f, ww // f, f, 4).mean(axis=(1, 3))
        a = small; h, w = a.shape[:2]
        k2 = min(W / w, H / h)
        nw, nh = max(1, int(w * k2)), max(1, int(h * k2))
        ys = (np.arange(nh) / k2).astype(int).clip(0, h - 1); xs = (np.arange(nw) / k2).astype(int).clip(0, w - 1)
    out = np.zeros((H, W, 4), np.float32); out[..., :3] = bg; out[..., 3] = 1
    y0, x0 = (H - nh) // 2, (W - nw) // 2
    out[y0:y0 + nh, x0:x0 + nw] = a[ys][:, xs]
    return out


def render_set(bake_dir, out_dir, key, W=900, H=560):
    """<skinid>_front.png (the left side, flat on), _34.png (three-quarter from the front left), _inhand.png (the
       first-person view, the game's own hold), _card.png (the three on one card, with the shop-tile size in the
       corner) from the baked ROUTE T model (its atlas on), on a neutral dark ground"""
    wid, skinid = key.split('@')
    glb = os.path.join(bake_dir, 'w_%s.glb' % key)
    os.makedirs(out_dir, exist_ok=True)
    paths = {}
    # front (left side)
    sc = _studio(W, H); lo, hi = _load(glb)
    ctr = (lo + hi) / 2; size = max(hi - lo)
    _lights(sc, ctr, size)
    L = hi.y - lo.y
    _cam(sc, ctr + Vector((-3.0, 0, 0)), ctr, ortho=max(L * 1.1, (hi.z - lo.z) * 1.1 * W / H))
    paths['front'] = os.path.join(out_dir, skinid + '_front.png'); sc.render.filepath = paths['front']
    bpy.ops.render.render(write_still=True)
    # three-quarter
    sc = _studio(W, H); lo, hi = _load(glb)
    _lights(sc, ctr, size)
    d = Vector((-0.75, 0.8, 0.42)).normalized()
    _cam(sc, ctr + d * size * (1.38 if size > 1.0 else 1.85), ctr, lens=50)
    paths['34'] = os.path.join(out_dir, skinid + '_34.png'); sc.render.filepath = paths['34']
    bpy.ops.render.render(write_still=True)
    # in hand (the game's viewmodel pose: Weapons.luau vm; the lower right of a 16:9 view, as gun_preview)
    sc = _studio(W, H); lo, hi = _load(glb, at=_hold_matrix(wid))
    for name, loc, en in (('key', (-0.6, -0.2, 0.9), 34), ('fill', (0.8, 0.2, 0.2), 11), ('rim', (0.3, 1.2, 0.6), 26)):
        Lg = bpy.data.lights.new(name, 'AREA'); Lg.energy = en; Lg.size = 0.8
        o = bpy.data.objects.new(name, Lg); sc.collection.objects.link(o); o.location = loc
        o.rotation_euler = (Vector((0.15, 0.5, -0.15)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    cd = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', cd); sc.collection.objects.link(o)
    o.rotation_euler = Vector((0, 1, 0)).to_track_quat('-Z', 'Y').to_euler()
    cd.sensor_fit = 'VERTICAL'; cd.angle_y = math.radians(70); cd.clip_start = 0.01; sc.camera = o
    r = sc.render
    r.resolution_x, r.resolution_y = round(W / 0.58), round(H / 0.66)
    r.use_border = True; r.use_crop_to_border = True
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0.42, 1.0, 0.0, 0.66
    paths['inhand'] = os.path.join(out_dir, skinid + '_inhand.png'); r.filepath = paths['inhand']
    bpy.ops.render.render(write_still=True)
    # the card: three-quarter | in hand / left side | the shop tile (the three-quarter at 260 x 160)
    A = {k: _png(v) for k, v in paths.items()}
    hw, hh = W // 2, H // 2
    q34 = _fit(A['34'], hw, hh); qin = _fit(A['inhand'], hw, hh); qfr = _fit(A['front'], hw, hh)
    tile = np.zeros((hh, hw, 4), np.float32); tile[..., :3] = (0.035, 0.038, 0.048); tile[..., 3] = 1
    small = _fit(A['34'], 260, 160)
    tile[(hh - 160) // 2:(hh - 160) // 2 + 160, (hw - 260) // 2:(hw - 260) // 2 + 260] = small   # (the shop tile, actual size)
    card = np.concatenate([np.concatenate([qfr, tile], 1), np.concatenate([q34, qin], 1)], 0)   # (rows bottom up)
    _save(os.path.join(out_dir, skinid + '_card.png'), card)
    print('RENDERED', key, '->', out_dir)


def _build_all(keys, src_dir, bake_dir):
    """build through gun_set (so gun_zfix runs as it will in the game's build), write the plain kit glb to src_dir and
       the baked set to bake_dir"""
    os.environ['JF_EXTRA'] = ','.join(x for x in (os.environ.get('JF_EXTRA', ''), 'gun_sets_xmas_a') if x)
    import gun_set
    for key in keys:
        g = gun_set.SKINS[key]()
        pieces = sorted(((sum(len(f.verts) - 2 for f in bm.faces), '%s__%s' % k) for k, bm in g.pieces.items()), reverse=True)
        print('TRIS', key, g.tris(), pieces[:12])
        if src_dir:
            path, lo, hi, tris, n = export_kit(g, src_dir)
            print('BUILT', key, tris, 'tris', n, 'pieces', 'lo', lo, 'hi', hi, '->', path)
        if bake_dir:
            bake(g, bake_dir)
        import gun_sets_xmas_a as M
        if key in M.PIVOTS: print('PIVOTS', key, M.PIVOTS[key])


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if argv and argv[0] == 'build':      # build <src_dir|-> <bake_dir|-> [key ...]
        _build_all(argv[3:] or list(SKINS), None if argv[1] == '-' else argv[1], None if argv[2] == '-' else argv[2])
    elif argv and argv[0] == 'render':   # render <bake_dir> <out_dir> [key ...]
        for key in argv[3:] or list(SKINS): render_set(argv[1], argv[2], key)
