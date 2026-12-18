# HOARFROST (katana@katana_hoarfrost, LEGENDARY, the Christmas case's top skin; 17 Dec 2026, guns-remodel). A rebuild
# of the 4 Dec try (gun_sets_xmas_b.py: stopped at 5-6) on the live katana (gun_set.katana: C's blade on B's handle) to
# the 17 Dec briefs; round 4 after critics' 5/5/5, 6/5/6, 6/6/6. Every frost idea is in the SHAPE: no lines drawn.
#   the blade (kat_blade)   the live blade's curve, length, root and width, cut like a gem in two colours: the glowing
#                           cutting edge (its bevel, the top a gentle wave), two pale frosted planes meeting at a sharp
#                           fold, the deeper ice-blue core plane standing up to the raised ridge (shinogi) and down off
#                           it, pale again to the spine. Four long segments, each with its own fold (so its own light and
#                           dark), joined by long shallow diagonal seams. Past the yokote the point's planes step in (a
#                           crisp fold) and run on, core and all, to the point. One jagged pale-ice crest runs the whole
#                           back from just ahead of the collar to the point: a wide faceted seat by the guard for the one
#                           big eruption of five crystals (4, 5 and 6 sides, different thickness and tilt, two off the
#                           faces, one snapped, one worn blunt), then a low sharp ridge with few uneven sawn-off teeth,
#                           dwindling to almost nothing at the point. Roots filleted (one exact union).
#   the guard (kat_guard)   a SNOWFLAKE tsuba as a thick bevelled plate, 32 mm at the root tapering outward: six arms
#                           ending in faceted crystal points, one pair of short pointed branches each, a pale ice-blue
#                           body, white rims on the arms, a raised hexagonal hub (never a six-pointed star, never four
#                           arms); a shaped frosted-silver collar (habaki) round the blade's root.
#   the handle (kat_tsuka)  an oval grip at the live handle's size wound with four raised navy cords (the one dark
#                           accent), two of each hand, crossing over and under each other on the flanks and over the
#                           edges, riding up and turning where they pass over (a real tsuka's wrap); frosted-silver
#                           fittings at both ends (fuchi, kashira ring); a hexagonal crystal pommel whose faces glow and
#                           white ice in turn.
#   kat_trims               the core under the cords: the small sunk ice-blue windows between them.
# Colours: pale ice, a deeper ice blue, frost white, muted cyans, navy, frosted silver; one muted cyan glow (kind 'n'):
# the cutting edge and the pommel. Nodes as the live katana's (kat_blade, kat_guard, kat_tsuka, kat_trims); spots as its.
# kat_blade stretches with kills about z -0.139 (WeaponModels.setKatana): the blade's root stays there inside the collar,
# the crystals are in kat_blade so they ride the stretch with the spine they grow from.
#   build:   blender -b --factory-startup -P tools/roblox/gun_xmas_hoarfrost.py -- <out_dir> [katana@katana_hoarfrost]
#   renders: blender -b --factory-startup -P tools/roblox/gun_xmas_hoarfrost.py -- render <glb_dir> <out_dir> [key ...]
#            (writes <skin>_34, _front, _inhand, _top, _card, _previewcard .png; key "katana" renders w_katana.glb)
#   live:    blender -b --factory-startup -P tools/roblox/gun_xmas_hoarfrost.py -- base <out_dir>   (the live katana's glb)
#   close:   blender -b --factory-startup -P tools/roblox/gun_xmas_hoarfrost.py -- close <glb> <out.png>   (my close-ups)
import bpy, bmesh, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from mathutils import Vector, Matrix
import curvekit as K
from curvekit import slab, add, SolidGun
from gunkit import P as _P


def V(x, y, z): return Vector((x, y, z))


# ------------------------------------------------------------------------------------------------ the live katana
Z0, L, RISE = -0.139, 0.6967, 0.066        # the blade's root (the stretch pivot), length, the curve's rise (C's)
KIS = 0.074                                # the kissaki's length
TY = 1 - KIS / L                           # where it starts (the yokote), as a fraction of the blade
SPOTS = {'muzzle': (0, 0.0829, -0.8357), 'grip': (0, 0, -0.083), 'fore': (0, 0, 0.085)}


def sec(t):
    """the live blade's section at t (0 the root .. 1 the point): z, edge height, back height, half thickness at the
       ridge (gun_models_c3.katana's own numbers, so the curve, length and width are the live blade's)"""
    z = Z0 - L * t
    ye = RISE * t * t - 0.022
    ys = ye + 0.056 - 0.013 * t
    tk = 0.0075 - 0.0015 * t
    if t > TY:
        u = (t - TY) / (1 - TY)
        ys2 = ys - 0.005 * u * u
        ye = ye + (ys2 - 0.0028 - ye) * u ** 1.7
        ys, tk = ys2, tk * (1 - 0.72 * u)
    return z, ye, ys, tk


def spine_at(t):
    z, ye, ys, tk = sec(t)
    return V(0.0, ys, z)


def blade_dir(t, dt=0.002):
    """the blade's forward direction (toward the point) at t, and its up (toward the spine) in the y-z plane"""
    a, b = spine_at(max(0.0, t - dt)), spine_at(min(1.0, t + dt))
    f = (b - a).normalized()
    up = V(0, f.z, -f.y) if f.z < 0 else V(0, -f.z, f.y)
    if up.y < 0: up = -up
    return f, up.normalized()


# ------------------------------------------------------------------------------------------------ fusing with colours
MAT = {}       # slot name -> material index while fusing (fuse() splits the result back into slots)


def _ob(bm, nmat):
    me = bpy.data.meshes.new('m'); bm.to_mesh(me); bm.free()
    for i in range(nmat):
        m = bpy.data.materials.get('_fm%d' % i) or bpy.data.materials.new('_fm%d' % i)
        me.materials.append(m)
    ob = bpy.data.objects.new('m', me); bpy.context.scene.collection.objects.link(ob)
    return ob


def _bake(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bm = bmesh.new(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    return bm


def _drop(*obs):
    for o in obs:
        d = o.data; bpy.data.objects.remove(o, do_unlink=True)
        if d.users == 0: bpy.data.meshes.remove(d)


def fuse(parts, nmat, weight, width=0.004, segs=3, bevel_mat=-1, clamp=True):
    """closed bms whose faces carry material indices -> ONE closed body: an exact union (each face keeps its index),
       then a bevel only where weight(edge, mat_a, mat_b, angle) > 0 (its width times that weight; the new faces take
       bevel_mat, or the adjacent face's with -1). returns the bm (material indices kept)"""
    obs = [_ob(b, nmat) for b in parts]
    main = obs[0]
    for o in obs[1:]:
        m = main.modifiers.new('u', 'BOOLEAN'); m.operation = 'UNION'; m.solver = 'EXACT'; m.object = o
        m.material_mode = 'INDEX'
    bm = _bake(main); _drop(*obs)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    lay = bm.edges.layers.float.get('bevel_weight_edge') or bm.edges.layers.float.new('bevel_weight_edge')
    nw = 0
    for e in bm.edges:
        fs = e.link_faces
        if len(fs) != 2: continue
        w = weight(e, fs[0].material_index, fs[1].material_index, math.degrees(fs[0].normal.angle(fs[1].normal, 0)))
        if w > 0: e[lay] = w; nw += 1
    if nw:
        ob = _ob(bm, nmat)
        bv = ob.modifiers.new('b', 'BEVEL'); bv.width = width; bv.segments = segs; bv.limit_method = 'WEIGHT'
        bv.profile = 0.5; bv.miter_outer = 'MITER_ARC'; bv.use_clamp_overlap = clamp; bv.material = bevel_mat
        bv.harden_normals = False
        bm = _bake(ob); _drop(ob)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def split(g, bm, pieces, sharp=30.0):
    """the fused body's faces into pieces by material index: pieces {index: 'node__slot'}"""
    for mi, piece in pieces.items():
        out = bmesh.new()
        vm = {}
        for f in bm.faces:
            if f.material_index != mi: continue
            vs = []
            for v in f.verts:
                if v not in vm: vm[v] = out.verts.new(v.co)
                vs.append(vm[v])
            try: out.faces.new(vs)
            except ValueError: pass
        if not out.faces: out.free(); continue
        K._shade(out, sharp)
        add(g, piece, out)
    bm.free()


def loft(rings, mats=None, cap0=True, cap1=True, tip0=None, tip1=None, tipmat=None):
    """rings of weapon-frame points (all the same count, each a closed loop) -> a closed bm. mats(i_ring, k_side) ->
       material index of the face between ring i and i+1 on side k (k to k+1). tip0 / tip1: a point the first / last
       ring closes to (a fan) instead of a flat cap"""
    bm = bmesh.new()
    R = [[bm.verts.new(_P(*p)) for p in ring] for ring in rings]
    m = len(rings[0])
    for i in range(len(R) - 1):
        for k in range(m):
            f = bm.faces.new((R[i][k], R[i][(k + 1) % m], R[i + 1][(k + 1) % m], R[i + 1][k]))
            if mats: f.material_index = mats(i, k)
    for ends, tip, cap, i in ((R[0], tip0, cap0, 0), (R[-1], tip1, cap1, len(R) - 2)):
        if tip is not None:
            vt = bm.verts.new(_P(*tip))
            for k in range(m):
                f = bm.faces.new((ends[k], ends[(k + 1) % m], vt))
                if tipmat is not None and tip is tip1: f.material_index = tipmat(k) if callable(tipmat) else tipmat
                elif mats: f.material_index = mats(i, k)
        elif cap:
            f = bm.faces.new(ends)
            if mats: f.material_index = mats(i, 0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


# ------------------------------------------------------------------------------------------------ the blade
GLOW, ICE, CORE, CRYS, CRYS2, CTIP, CREST = range(7)
BODY, ICY = (GLOW, ICE, CORE), (CRYS, CRYS2, CTIP)
RF = 0.66          # the ridge line (shinogi), as a share of the height from the edge
YK = 0.0025        # the yokote: how far (share of the blade) the point's planes take to step in, a crisp fold


def glow_top(t):
    """the top of the glowing cutting edge (its bevel): a gentle uneven wave along the blade (two long swells, never a
       zigzag), rising a little over the point"""
    f = 0.205 + 0.020 * (0.55 * math.sin(2 * math.pi * 1.35 * t + 0.9) + 0.45 * math.sin(2 * math.pi * 2.45 * t + 2.4))
    if t > TY:
        u = (t - TY) / (1 - TY)
        f += (0.30 - f) * u ** 1.3
    return f


# the blade is cut like a gem in four long segments, each with its own planes, joined by long shallow diagonal seams
# (each ~110 mm long, ~4 degrees off the blade): (t, the cut: 0 = the seam low and the lower plane short and steep,
# 1 = the seam high and the lower plane long and gentle)
CUT = [(0.00, 0.0), (0.14, 0.0), (0.30, 1.0), (0.42, 1.0), (0.58, 0.0), (0.68, 0.0), (0.84, 1.0), (1.00, 1.0)]


def cut_at(t):
    for (t0, s0), (t1, s1) in zip(CUT, CUT[1:]):
        if t <= t1: return s0 + (s1 - s0) * (t - t0) / (t1 - t0)
    return CUT[-1][1]


def flank(t):
    """the left flank's section at t, edge (0) to spine (1): (share of the height, half thickness as a share of the
       ridge's). Cut ice in two colours: the glowing edge bevel, two pale planes meeting at a sharp fold (where the
       fold sits, and so both planes' angles, change from segment to segment), the deeper core plane standing up to
       the raised ridge (shinogi) and down off it, then pale again to the spine. Past the yokote the point's planes
       step in (a crisp fold across the blade) and run on, core and all, to the point"""
    fg = glow_top(t)
    w = RF - fg
    c = cut_at(t)
    k = 0.0 if t <= TY else min(1.0, (t - TY) / YK)
    return [(0.0, 0.08), (fg, 0.30 - 0.06 * k), (fg + w * (0.20 + 0.32 * c), 0.72 + 0.14 * c - 0.12 * k),
            (fg + 0.66 * w, 0.89 - 0.08 * k), (RF, 1.0), (RF + (1 - RF) * (0.54 + 0.08 * c), 0.76), (0.93, 0.45)]


# (left faces: the glowing edge bevel, two pale planes, the core up to the ridge and down off it, pale to the spine's
# roof; then the right flank back down, and the edge itself)
_LM = [GLOW, ICE, ICE, CORE, CORE, ICE, ICE]
SEG_MAT = _LM + _LM[::-1] + [GLOW]


def thick_at(t, f):
    fl = flank(t) + [(1.0, 0.0)]
    for (f0, a0), (f1, a1) in zip(fl, fl[1:]):
        if f <= f1: return a0 + (a1 - a0) * (f - f0) / max(1e-9, f1 - f0)
    return 0.0


def blade_ring(t):
    z, ye, ys, tk = sec(t)
    h = ys - ye
    fl = flank(t)
    left = [(-a * tk, ye + f * h, z) for f, a in fl]
    right = [(a * tk, ye + f * h, z) for f, a in reversed(fl)]
    return left + [(0.0, ys, z)] + right


def blade_body():
    N, M = 40, 10
    ts = sorted(set([round(TY * i / N, 6) for i in range(N + 1)] + [ct for ct, _ in CUT if ct < TY]))
    ts = [t for i, t in enumerate(ts) if i == 0 or t - ts[i - 1] > 0.004 or t in [ct for ct, _ in CUT]]
    ts += [TY + YK] + [TY + (1 - TY) * j / M for j in range(1, M)]
    rings = [blade_ring(t) for t in ts]
    z1, ye1, ys1, _ = sec(1.0)
    return loft(rings, mats=lambda i, k: SEG_MAT[k], tip1=(0.0, ys1 - 0.0008, z1))


def _rnd(i, k):
    """a fixed pseudo-random number in [-1, 1] for (i, k)"""
    x = math.sin(12.9898 * i + 78.233 * k + 3.1) * 43758.5453
    return 2.0 * (x - math.floor(x)) - 1.0


# THE ICE CREST: one jagged, sharp-faceted pale-ice ridge along the whole back, from just ahead of the collar to the
# point. By the guard it is a wide faceted seat for the big cluster; beyond, a low sharp ridge carrying sawn-off crystal
# teeth of uneven size and spacing, each raked toward the point (a steep back, a slanted cut top, a short front), the
# ridge and its teeth tapering to almost nothing at the point.
CREST_BASE = [(0.060, 0.0060, 0.0012, 0.0040), (0.072, 0.0105, 0.0080, 0.0080), (0.100, 0.0118, 0.0094, 0.0100),
              (0.135, 0.0110, 0.0086, 0.0085), (0.170, 0.0098, 0.0078, 0.0070), (0.205, 0.0084, 0.0066, 0.0055),
              (0.232, 0.0060, 0.0040, 0.0040)]                    # (t, half width, height over the spine, depth)


# the teeth: few, uneven in length, height and spacing, tallest by the cluster and dwindling toward the point:
# (t where it starts, its length (m), its height over the ridge (m))
TEETH = [(0.245, 0.030, 0.0055), (0.300, 0.017, 0.0032), (0.338, 0.044, 0.0047), (0.418, 0.021, 0.0026),
         (0.468, 0.034, 0.0031), (0.556, 0.019, 0.0017), (0.640, 0.028, 0.0015), (0.748, 0.017, 0.0009),
         (0.862, 0.021, 0.0006)]


def teeth():
    """the crest's height profile past the cluster: [(t, height over the spine)], a low sharp ridge thinning toward
       the point with the teeth on it (each raked toward the point: a steep back, a slanted cut top, a short front)"""
    ridge = lambda t: 0.0003 + 0.0026 * max(0.0, 1 - (t - 0.240) / 0.75) ** 1.3
    out = [(0.240, ridge(0.240))]
    for t0, ln, tall in TEETH:
        d = ln / L
        out += [(t0, ridge(t0)), (t0 + 0.18 * d, ridge(t0) + tall), (t0 + 0.74 * d, ridge(t0) + 0.68 * tall),
                (t0 + d, ridge(t0 + d))]
        nxt = [q for q, _, _ in TEETH if q > t0]
        if nxt and nxt[0] - (t0 + d) > 0.05:                      # (long gaps keep the ridge's taper)
            m = 0.5 * (t0 + d + nxt[0]); out.append((m, ridge(m)))
    out += [(0.930, ridge(0.930)), (0.990, 0.0002)]
    return out


def crest():
    rings = []
    prof = [(t, W, H, D) for t, W, H, D in CREST_BASE]
    for t, H in teeth():
        z, ye, ys, tk = sec(t)
        prof.append((t, 0.55 * tk + 0.40 * H, H, min(0.0025, 0.3 * (ys - ye))))
    for i, (t, W, H, D) in enumerate(prof):
        f, up = blade_dir(t)
        S = spine_at(t)
        j = 1.0 + (0.08 * _rnd(i, 5) if 0 < i < len(prof) - 1 else 0.0)
        W *= j
        sh = 0.18 * W * _rnd(i, 7)
        pts = [(-W, -D), (-0.95 * W, 0.15 * H), (-0.48 * W + sh, 0.62 * H), (sh, H), (0.48 * W + sh, 0.62 * H),
               (0.95 * W, 0.15 * H), (W, -D)]
        rings.append([tuple(S + V(a_, 0, 0) + up * b_) for a_, b_ in pts])
    return loft(rings, mats=lambda i, k: CREST)


def prism(base, ax, r, length, term, twist, squash=1.0, sides=6, ref=None, top='point', white=True):
    """an ice crystal from base along ax: a flared root sunk below base, an uneven prism of 4, 5 or 6 sides, and a top:
       'point' an off-centre pointed termination with a ragged shoulder (its facets white and cyan in turn, or cyan
       and deep cyan when not white), 'broken' snapped off in a slanted break, 'blunt' worn down to a low flat end"""
    ax = ax.normalized()
    ref = ref or V(1, 0, 0)
    u = (ref - ax * ax.dot(ref)).normalized(); v = ax.cross(u)
    tw = math.radians(twist)
    jit = [1.0, 0.92, 1.05, 0.96, 1.03, 0.94]
    rag = [0.0, 0.9, 0.3, -0.6, 0.55, -0.35]

    def ring(at, rad, ragged=0.0, slant=0.0):
        out = []
        for k in range(sides):
            ang = tw + 2 * math.pi * k / sides + (0.07 if k % 2 else -0.05)
            q = rad * jit[k]
            c = base + ax * (at + ragged * rag[k] + slant * r * math.cos(ang))
            out.append(tuple(c + u * (q * math.cos(ang)) + v * (q * squash * math.sin(ang))))
        return out
    sh = length * (1 - term)
    rings = [ring(-1.4 * r, 0.35 * r), ring(-0.45 * r, 1.20 * r), ring(0.25 * r, 1.0 * r), ring(sh * 0.6, r)]
    side_mat = lambda i, k: CRYS if k % 2 else CRYS2
    if top == 'point':
        rings.append(ring(sh, 0.93 * r, ragged=0.09 * length))
        tip = tuple(base + ax * length + u * (0.28 * r) + v * (0.12 * r))
        tm = (lambda k: CTIP if k % 2 == 0 else CRYS) if white else (lambda k: CRYS2 if k % 2 == 0 else CRYS)
        return loft(rings, mats=side_mat, tip1=tip, tipmat=tm)
    if top == 'broken':
        rings += [ring(sh, 0.96 * r, ragged=0.04 * length), ring(0.86 * length, 0.84 * r, slant=0.85)]
        cap = CRYS2
    else:
        rings += [ring(sh, 0.95 * r), ring(sh + 0.30 * (length - sh), 0.52 * r)]
        cap = CRYS2
    bm = loft(rings, mats=side_mat)
    end = base + ax * length
    far = max((f for f in bm.faces if len(f.verts) == sides), key=lambda f: ax.dot(f.calc_center_median()))
    far.material_index = cap
    return bm


def spine_crystal(t, fwd, side, r, length, term, twist, squash=1.0, sides=6, top='point', white=True):
    """a crystal rooted in the spine at t, leaning fwd degrees from upright toward the point and side degrees off the
       left face (- = the right)"""
    f, up = blade_dir(t)
    a = math.radians(fwd); s_ = math.radians(side)
    ax = up * math.cos(a) + f * math.sin(a)
    ax = (ax * math.cos(s_) + V(-1, 0, 0) * math.sin(s_)).normalized()
    return prism(spine_at(t), ax, r, length, term, twist, squash, sides, top=top, white=white)


# the one big eruption by the guard, seated in the crest: five crystals of different thickness, side count and tilt,
# two leaning well off the faces, two tips broken or worn: (t, lean toward the point, lean off the left face (- the
# right), radius, length, termination share, turn, squash, sides, top, white tip facets)
CLUSTER = [(0.108, 28.0, 5.0, 0.0240, 0.128, 0.30, 8.0, 1.10, 6, 'point', True),      # the hero
           (0.078, 16.0, 32.0, 0.0165, 0.062, 0.32, 27.0, 1.00, 5, 'broken', False),   # stubby, off the left face
           (0.160, 44.0, -30.0, 0.0150, 0.080, 0.34, 41.0, 1.30, 4, 'point', False),   # flat, four-sided, off the right
           (0.136, 36.0, 15.0, 0.0085, 0.040, 0.36, 14.0, 1.00, 5, 'blunt', False),    # small, worn blunt
           (0.205, 56.0, -8.0, 0.0090, 0.064, 0.36, 22.0, 1.00, 6, 'point', True)]     # slender, low along the back


def blade(g):
    parts = [blade_body(), crest()]
    parts += [spine_crystal(*c) for c in CLUSTER]

    def weight(e, ma, mb, ang):
        t = (Z0 + 0.5 * (e.verts[0].co.y + e.verts[1].co.y)) / L      # (weapon z = -Blender y)
        if t > 0.24: return 0.0                                     # (the crest's teeth stay crisp)
        if (ma in BODY) != (mb in BODY): return 1.0                 # every root filleted into the blade
        if CREST in (ma, mb) and ma != mb: return 0.9               # the crystals' roots seated wide in the crest
        return 0.0
    bm = fuse(parts, 7, weight, width=0.0042, segs=2, bevel_mat=CREST)
    split(g, bm, {GLOW: 'kat_blade_wzN__glow', ICE: 'kat_blade_wzB__ice', CORE: 'kat_blade_wzB__core',
                  CRYS: 'kat_blade_wzN__crys', CRYS2: 'kat_blade_wzN__crysmid', CTIP: 'kat_blade_wzN__ctip',
                  CREST: 'kat_blade_wzN__pale'}, sharp=3.0)


# ------------------------------------------------------------------------------------------------ the snowflake guard
GY, GZ = 0.004, -0.1345      # the guard's middle (the live tsuba's) and its plane
GB, GW, GT, GC = 0, 1, 2, 3   # the pale ice-blue body, its white rim (the chamfers), the crystal ends, their deep facets
PLATE_MAT = [GW, GB, GW, GB, GW, GB, GW, GB]


def plate_section(w, ef, ew, c):
    """a thick plate arm's section: flat front and back faces, chamfered into its side walls"""
    return [(-w, -ew), (-w + c, -ef), (w - c, -ef), (w, -ew), (w, ew), (w - c, ef), (-w + c, ef), (-w, ew)]


def spoke(c, d, stations, tip, tip_from=None):
    """a plate arm from c (x, y) along d (unit, x-y): stations [(r, half width, face, wall, chamfer)], ending in a
       faceted point. From station tip_from on it is a crystal like the blade's (its point's facets cyan and deep cyan
       in turn: no white facets, edge-on they drew little triangles); without tip_from: a branch, all the body's blue"""
    n = (-d[1], d[0])
    rings = []
    for r, w, ef, ew, ch in stations:
        rings.append([(c[0] + d[0] * r + n[0] * a, c[1] + d[1] * r + n[1] * a, GZ + b)
                      for a, b in plate_section(w, ef, ew, ch)])
    tp = (c[0] + d[0] * tip, c[1] + d[1] * tip, GZ)
    if tip_from is None:
        return loft(rings, tip1=tp, mats=lambda i, k: GB)
    return loft(rings, tip1=tp, mats=lambda i, k: GT if i >= tip_from else PLATE_MAT[k],
                tipmat=lambda k: GC if k % 2 else GT)


# a thick bevelled plate, 32 mm at the root tapering to 19 mm where the arm turns into its crystal, which narrows at a
# neck, swells, and ends in a long faceted point; the branches taper to points
ARM = [(0.008, 0.0108, 0.0158, 0.0098, 0.0048), (0.034, 0.0098, 0.0136, 0.0086, 0.0042),
       (0.054, 0.0088, 0.0114, 0.0072, 0.0036), (0.060, 0.0099, 0.0106, 0.0068, 0.0034),
       (0.071, 0.0090, 0.0096, 0.0060, 0.0030)]
ARM_TIP = 0.0900
BRANCH = [(0.0, 0.0074, 0.0114, 0.0072, 0.0034), (0.010, 0.0066, 0.0100, 0.0064, 0.0031),
          (0.015, 0.0062, 0.0092, 0.0058, 0.0029)]
BRANCH_TIP = 0.0260
BRANCH_AT, BRANCH_ANG = 0.040, 55.0


def guard(g):
    parts = []
    for k in range(6):
        th = math.radians(90 + 60 * k)
        d = (math.cos(th), math.sin(th))
        parts.append(spoke((0.0, GY), d, ARM, ARM_TIP, tip_from=2))
        for sgn in (1, -1):
            tb = th + sgn * math.radians(BRANCH_ANG)
            db = (math.cos(tb), math.sin(tb))
            c = (d[0] * BRANCH_AT, GY + d[1] * BRANCH_AT)
            parts.append(spoke(c, db, BRANCH, BRANCH_TIP))
    # the hub: a raised hexagonal boss, corners on the arms, standing well proud of the plate front and back
    hub = []
    for zz, rr in ((-0.0240, 0.0190), (-0.0195, 0.0315), (0.0195, 0.0315), (0.0240, 0.0190)):
        hub.append([(rr * math.cos(math.radians(90 + 60 * k)), GY + rr * math.sin(math.radians(90 + 60 * k)), GZ + zz)
                    for k in range(6)])
    hb = loft(hub, mats=lambda i, k: GB if i == 1 else GW)
    for f in hb.faces:
        if abs(f.normal.y) > 0.99: f.material_index = GB          # (its front and back faces the body's blue)
    parts.append(hb)
    bm = fuse(parts, 4, lambda e, ma, mb, ang: 0.0)
    split(g, bm, {GB: 'kat_guard_wzN__mid', GW: 'kat_guard_wzN__frost', GT: 'kat_guard_wzN__crys',
                  GC: 'kat_guard_wzN__crysmid'}, sharp=30.0)
    # the collar (habaki): frosted silver, shaped: a raised band at the back, a tapered chamfered sleeve, a bevelled
    # front raked forward at the top like the blade's back
    rings = []
    for z0, zt, y0, y1, xw, c in ((-0.1530, -0.1530, -0.0262, 0.0372, 0.0122, 0.0040),
                                  (-0.1540, -0.1540, -0.0270, 0.0380, 0.0130, 0.0042),
                                  (-0.1580, -0.1582, -0.0270, 0.0380, 0.0130, 0.0042),
                                  (-0.1590, -0.1593, -0.0260, 0.0370, 0.0120, 0.0040),
                                  (-0.1735, -0.1775, -0.0250, 0.0360, 0.0105, 0.0036),
                                  (-0.1752, -0.1795, -0.0240, 0.0350, 0.0094, 0.0040)):
        pts = [(-xw, y0 + c), (-xw + c, y0), (xw - c, y0), (xw, y0 + c), (xw, y1 - c), (xw - c, y1), (-xw + c, y1),
               (-xw, y1 - c)]
        rings.append([(x, y, z0 + (zt - z0) * (y - y0) / (y1 - y0)) for x, y in pts])
    hk = loft(rings, mats=lambda i, k: 0)
    K._shade(hk, 30.0)
    add(g, 'kat_guard_wzN__silver', hk)


# ------------------------------------------------------------------------------------------------ the handle
HYC = 0.002                      # the grip's middle height (the live handle's)
AX, BY = 0.0175, 0.0225          # the oval's half width and height over the cords: the live handle's 35 x 45 mm
CT, CW = 0.0022, 0.0215          # the cords' thickness and width (a third wider over the edges)
AX0, BY0 = AX - CT, BY - CT      # the core under them (the windows' floor)
PZ, ZC = 0.076, -0.093           # one cord's turn along the grip; a crossing on the flanks (they repeat every PZ / 2)
GZA, GZB = -0.107, 0.1065        # the wrap's run, from inside the collar by the guard (fuchi) into the cap


def _smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def cord(hand, ph, n=52):
    """one flat cord wound round the core as a helix of the given hand (+1 / -1) and phase. Two of each hand cross on
       both flanks (every PZ / 2) and over the top and bottom edges between: the +1 cords pass OVER at the flanks and
       under at the edges, the -1 cords the other way; where a cord passes over it rides up and twists (a turned
       cord, like a real tsuka's), where it passes under it sinks"""
    sec_ = [(-1.0, -1.5), (-1.0, 0.35), (-0.55, 1.0), (0.55, 1.0), (1.0, 0.35), (1.0, -1.5)]

    def at(z):
        th = hand * 2 * math.pi * (z - ZC) / PZ + ph
        c = math.cos(2 * math.pi * (z - ZC) / (PZ / 2))     # +1 at the flank crossings, -1 at the edge crossings
        c = c if hand > 0 else -c
        over, under = _smooth((c + 0.5) / 0.9), _smooth((0.5 - c) / 0.9)
        lift = CT * (0.5 + 0.7 * over - 0.35 * under)
        nx, ny = math.cos(th) / AX0, math.sin(th) / BY0
        nl = math.hypot(nx, ny); nx /= nl; ny /= nl
        p = V(AX0 * math.cos(th) + nx * lift, HYC + BY0 * math.sin(th) + ny * lift, z)
        return p, V(nx, ny, 0.0), over, 1.0 + 0.35 * math.sin(th) ** 2
    rings = []
    for i in range(n):
        z = GZA + (GZB - GZA) * i / (n - 1)
        p, nrm, over, wide = at(z)
        T = (at(z + 1e-4)[0] - p).normalized()
        W = nrm.cross(T).normalized()
        U = T.cross(W).normalized()
        if U.dot(nrm) < 0: U = -U
        m = round((z - ZC) / (PZ / 4))                      # which crossing it is near: the twist turns either way
        phi = math.radians(14.0) * over * (1 if m % 4 < 2 else -1)
        cs, sn = math.cos(phi), math.sin(phi)
        ring = []
        for u, v in sec_:
            uu, vv = u * 0.5 * CW * wide, v * 0.5 * CT
            ring.append(tuple(p + W * (uu * cs - vv * sn) + U * (uu * sn + vv * cs)))
        rings.append(ring)
    return loft(rings)


def oval(a, b, z, n=24, yc=HYC):
    return [(a * math.cos(2 * math.pi * k / n), yc + b * math.sin(2 * math.pi * k / n), z) for k in range(n)]


def handle(g):
    # the core: an oval at the live size less the cords, its surface the sunk windows' ice-blue floor
    cr = loft([oval(AX0, BY0, -0.110), oval(AX0, BY0, 0.106)])
    K._shade(cr, 40.0)
    add(g, 'kat_trims_wzN__wind', cr)
    # the wrap: four raised twisted cords, two of each hand, crossing over and under each other
    for hand in (1, -1):
        for ph in (0.0, math.pi):
            cb = cord(hand, ph)
            K._shade(cb, 50.0)
            add(g, 'kat_tsuka_wzA__navy', cb)
    # frosted-silver fittings: a collar (fuchi) where the wrap meets the guard, and a ring (kashira) at the pommel
    fu = loft([oval(0.0196, 0.0246, -0.1120), oval(0.0212, 0.0262, -0.1105), oval(0.0212, 0.0262, -0.1015),
               oval(0.0196, 0.0246, -0.1000)])
    K._shade(fu, 30.0)
    add(g, 'kat_tsuka_wzN__silver', fu)
    ka = loft([oval(AX0 + 0.0010, BY0 + 0.0010, 0.1030), oval(0.0197, 0.0247, 0.1052), oval(0.0197, 0.0247, 0.1160),
               oval(0.0172, 0.0222, 0.1185)])
    K._shade(ka, 30.0)
    add(g, 'kat_tsuka_wzN__silver', ka)
    # the pommel: a hexagonal ice crystal like the blade's, its faces glow and white ice in turn
    rings = []
    for zz, rr in ((0.110, 0.0150), (0.1175, 0.0196), (0.1315, 0.0203), (0.1395, 0.0188)):
        rings.append([(rr * math.cos(math.radians(90 + 60 * k + 4)), 0.002 + 1.12 * rr * math.sin(math.radians(90 + 60 * k + 4)), zz)
                      for k in range(6)])
    pm = loft(rings, mats=lambda i, k: k % 2, tip1=(0.0009, 0.0026, 0.1595))
    for f in pm.faces:
        if f.material_index == 0 and abs(f.normal.y) > 0.99: f.material_index = 1
    for mi, piece in ((0, 'kat_tsuka_wzN__glow'), (1, 'kat_tsuka_wzN__ctip')):
        out = bmesh.new(); vm = {}
        for f in pm.faces:
            if f.material_index != mi: continue
            vs = []
            for v in f.verts:
                if v not in vm: vm[v] = out.verts.new(v.co)
                vs.append(vm[v])
            out.faces.new(vs)
        K._shade(out, 30.0)
        add(g, piece, out)
    pm.free()


# ------------------------------------------------------------------------------------------------ HOARFROST
def hoarfrost():
    g = SolidGun('w_katana@katana_hoarfrost')
    g.spots = dict(SPOTS)
    g.slot('glow', '58c3e6', 'n')                                 # the one glow, muted cyan: the cutting edge, the pommel
    g.slot('ice', 'dcebf4', 'p'); g.rough['ice'] = 0.28           # the blade's pale frosted planes
    g.slot('core', '6a9ec6', 'p'); g.rough['core'] = 0.16         # the blade's deeper core plane along the ridge
    g.slot('pale', 'c3dfee', 'p'); g.rough['pale'] = 0.24         # pale ice: the crest along the back
    g.slot('mid', 'a9cde3', 'p'); g.rough['mid'] = 0.22           # the snowflake's body
    g.slot('frost', 'eff4f8', 'p'); g.rough['frost'] = 0.45       # white: the snowflake's rims
    g.slot('crys', '5ea8cc', 'p'); g.rough['crys'] = 0.08         # the crystals and the snowflake's points: a deeper muted cyan ...
    g.slot('crysmid', '4a8fb6', 'p'); g.rough['crysmid'] = 0.08   # ... cut in two
    g.slot('ctip', 'dcf1fa', 'p'); g.rough['ctip'] = 0.10         # ... with some white facets
    g.slot('silver', 'c5cdd6', 's'); g.rough['silver'] = 0.42     # frosted silver: the collar (habaki), the fuchi, the pommel ring
    g.slot('wind', '4a8fb6', 'p'); g.rough['wind'] = 0.60         # the grip's sunk windows: matt
    g.slot('navy', '1e2a44', 'r'); g.rough['navy'] = 0.70         # the dark accent: the cords
    blade(g)
    guard(g)
    handle(g)
    return g


SKINS = {'katana@katana_hoarfrost': hoarfrost}


# ------------------------------------------------------------------------------------------------ renders
# the katana in first person (Weapons.luau katana.vm and Holds.katana's rest fix, as Viewmodel lays them:
# held = CFrame(vm.p + fix.pos) * euler(vm.r) * fix.rot, drawn at vm.s x Holds.size)
VM_P, VM_R, VM_S, VM_SIZE = (0.1, -0.185, -0.44), (0.85, -0.7, 0.25), 0.85, 1.25
FIX_R = ((0.64211, 0.74727, 0.17115), (-0.62116, 0.63798, -0.45512), (-0.44929, 0.18593, 0.87383))
FIX_P = (-0.04983, -0.05813, -0.02298)


GLOW_LIT = 1.3     # the neon slot's emission in the renders (the glb's own 2.0 washes to white under Standard)


def _glow_lit():
    """light the neon slot ('glow') with its own colour, strong enough to read as a lit cyan core"""
    for m in bpy.data.materials:
        if not m.name.startswith('glow') or not m.use_nodes: continue
        b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if b is None: continue
        col = b.inputs['Base Color'].default_value
        (b.inputs.get('Emission Color') or b.inputs.get('Emission')).default_value = (col[0], col[1], col[2], 1)
        b.inputs['Emission Strength'].default_value = GLOW_LIT


def render_cards(glb_dir, out_dir, keys, inhand_full=False):
    """the critics' views (gun_xmas_mix's, the glb's own materials): <skin>_34, _front (the left flank), _inhand (as
       first person draws it, cropped to the blade), _card (320 x 200), _top, and _previewcard (all four)"""
    from mathutils import Euler
    os.makedirs(out_dir, exist_ok=True)
    C_ = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    BG = np.array([0.20, 0.21, 0.24], dtype=np.float32)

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

    def load(path_, at=Matrix.Identity(4)):
        before = set(bpy.context.scene.objects)
        bpy.ops.import_scene.gltf(filepath=path_)
        root = bpy.data.objects.new('r', None); bpy.context.scene.collection.objects.link(root)
        for o in list(bpy.context.scene.objects):
            if o not in before and o.parent is None and o is not root: o.parent = root
        root.matrix_world = at
        bpy.context.view_layer.update()
        pts = [o.matrix_world @ Vector(c) for o in bpy.context.scene.objects if o.type == 'MESH' for c in o.bound_box]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        return lo, hi

    def sun(sc, rot, strength):
        _glow_lit()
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
        cd.clip_start = 0.005; cd.clip_end = 100
        sc.camera = o

    def shoot(path_, W, H, border=None):
        r = bpy.context.scene.render
        r.filepath = path_
        if border:      # (x0, x1, y0, y1) of the whole frame, the frame sized so the crop is W x H
            x0, x1, y0, y1 = border
            r.resolution_x, r.resolution_y = round(W / (x1 - x0)), round(H / (y1 - y0))
            r.use_border = True; r.use_crop_to_border = True
            r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, y0, y1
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

    def hold_matrix():
        rot = Matrix.Rotation(VM_R[0], 4, 'X') @ Matrix.Rotation(VM_R[1], 4, 'Y') @ Matrix.Rotation(VM_R[2], 4, 'Z')
        fr = Matrix(FIX_R).to_4x4()
        p = Vector(VM_P) + Vector(FIX_P)
        return C_ @ (Matrix.Translation(p) @ rot @ fr @ Matrix.Scale(VM_S * VM_SIZE, 4)) @ C_.inverted()

    tmp = os.path.join(out_dir, '_tmp.png')
    for key in keys:
        wid, skin_ = (key.split('@') + [key])[:2]
        path_ = os.path.join(glb_dir, 'w_%s.glb' % key)
        views = {}
        for nm, (W, H) in (('34', (900, 560)), ('card', (320, 200))):
            sc = reset(W, H); lo, hi = load(path_); sun(sc, Euler((math.radians(50), 0, math.radians(-40))), 3.0)
            mid = (lo + hi) / 2; L_ = hi.y - lo.y
            camera(sc, mid + Vector((-0.75 * L_, 0.80 * L_, 0.42 * L_)) * (0.92 if nm == '34' else 0.86), mid, fov_y=42)
            views[nm] = shoot(tmp, W, H)
        sc = reset(900, 560); lo, hi = load(path_); sun(sc, Euler((math.radians(60), 0, math.radians(-90))), 3.0)
        mid = (lo + hi) / 2; L_ = hi.y - lo.y
        camera(sc, Vector((-3, mid.y, mid.z)), Vector((0, mid.y, mid.z)), ortho=max(L_ * 1.08, (hi.z - lo.z) * 1.08 * 900 / 560))
        views['front'] = shoot(tmp, 900, 560)
        sc = reset(900, 560); load(path_, hold_matrix()); sun(sc, Euler((math.radians(35), 0, math.radians(20))), 3.0)
        camera(sc, Vector((0, 0, 0)), Vector((0, 1, 0)), fov_y=70)
        views['inhand'] = shoot(tmp, 900, 560, border=None if inhand_full else INHAND_BORDER)
        sc = reset(900, 560); lo, hi = load(path_); sun(sc, Euler((math.radians(30), 0, math.radians(-30))), 3.0)
        mid = (lo + hi) / 2; L_ = hi.y - lo.y
        camera(sc, mid + Vector((-0.28 * L_, -0.85 * L_, 0.55 * L_)), mid + Vector((0, 0.1 * L_, 0)), fov_y=40)
        views['top'] = shoot(tmp, 900, 560)
        for nm in ('34', 'front', 'inhand', 'card', 'top'):
            save(views[nm], os.path.join(out_dir, '%s_%s.png' % (skin_, nm)))
        top = np.concatenate([views['34'], views['inhand']], axis=1)
        bot = np.concatenate([views['front'], views['top']], axis=1)
        save(np.concatenate([bot, top], axis=0), os.path.join(out_dir, '%s_previewcard.png' % skin_))
        print('RENDERED', key, '->', out_dir)
    if os.path.exists(tmp): os.remove(tmp)


def render_close(glb_path, out_path):
    """my own craft check (not a critic view): six close-ups of the guard, the crystals, the handle and the point,
       weapon-frame targets and eye offsets, in a 3 x 2 sheet"""
    from mathutils import Euler
    C_ = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    BG = np.array([0.20, 0.21, 0.24], dtype=np.float32)
    shots = [((0, 0.04, -0.19), (-0.22, 0.10, -0.32)), ((0, 0.04, -0.19), (0.24, 0.12, -0.10)),
             ((0, 0.0, -0.135), (-0.12, 0.06, 0.20)), ((0, 0.0, -0.135), (-0.10, 0.03, -0.32)),
             ((0, 0.0, -0.085), (-0.13, 0.05, 0.03)), ((0, 0.06, -0.74), (-0.16, 0.06, 0.05))]
    tiles = []
    for tgt, off in shots:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 40; sc.cycles.use_denoising = True
        sc.render.resolution_x, sc.render.resolution_y = 600, 420
        sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'
        w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
        w.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.78, 0.85, 1)
        w.node_tree.nodes['Background'].inputs[1].default_value = 0.55
        bpy.ops.import_scene.gltf(filepath=glb_path)
        _glow_lit()
        d = bpy.data.lights.new('sun', 'SUN'); d.energy = 3.0; d.angle = 0.2
        o = bpy.data.objects.new('sun', d); o.rotation_euler = Euler((math.radians(50), 0, math.radians(-40))); sc.collection.objects.link(o)
        T = C_ @ Vector(tgt).to_4d(); E = C_ @ (Vector(tgt) + Vector(off)).to_4d()
        T, E = T.to_3d(), E.to_3d()
        cd = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co)
        co.location = E
        f = (T - E).normalized(); r = f.cross(Vector((0, 0, 1))).normalized(); u = r.cross(f)
        co.rotation_euler = Matrix((r, u, -f)).transposed().to_euler()
        cd.sensor_fit = 'VERTICAL'; cd.angle_y = math.radians(30); cd.clip_start = 0.005; sc.camera = co
        tmp = out_path + '_tmp.png'
        sc.render.filepath = tmp
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(tmp)
        px = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4); bpy.data.images.remove(im)
        a = px[..., 3:4]
        tiles.append(np.concatenate([px[..., :3] * a + BG * (1 - a), np.ones_like(a)], axis=2))
        os.remove(tmp)
    rows = [np.concatenate(tiles[i:i + 3], axis=1) for i in (3, 0)]
    arr = np.concatenate(rows, axis=0)
    H, W = arr.shape[:2]
    im = bpy.data.images.new('o', W, H, alpha=False); im.pixels = arr.ravel().tolist()
    im.filepath_raw = out_path; im.file_format = 'PNG'; im.save()
    print('CLOSE', out_path)


INHAND_BORDER = (0.1, 1.0, 0.0, 1.0)     # the right 90 % of a 16:9 first-person frame, full height (the blade runs up out of it)


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if argv and argv[0] == 'render':      # render <glb_dir> <out_dir> [key ...] [--full]
        keys = [a for a in argv[3:] if not a.startswith('--')] or list(SKINS)
        render_cards(argv[1], argv[2], keys, inhand_full='--full' in argv)
    elif argv and argv[0] == 'close':     # close <glb> <out.png>: my close-ups
        render_close(argv[1], argv[2])
    elif argv and argv[0] == 'base':      # base <out_dir>: the live katana's glb (gun_set.katana, z-fixed)
        import gun_set
        os.makedirs(argv[1], exist_ok=True)
        g = gun_set.BUILD['katana']()
        path, lo, hi, tris, n = g.export(argv[1])
        print('BUILT katana', tris, 'tris', n, 'pieces', sorted(set(k[0] for k in g.pieces)), 'lo', lo, 'hi', hi, '->', path)
    else:                                 # <out_dir> [key ...]
        out_dir = argv[0] if argv else '.'
        os.makedirs(out_dir, exist_ok=True)
        for key in argv[1:] or list(SKINS):
            g = SKINS[key]()
            path, lo, hi, tris, n = g.export(out_dir)
            for (node, slot), bm in sorted(g.pieces.items()):
                print('  PIECE %s__%s %d tris' % (node, slot, sum(len(f.verts) - 2 for f in bm.faces)))
            print('BUILT', key, tris, 'tris', n, 'pieces', 'lo', lo, 'hi', hi, '->', path)
