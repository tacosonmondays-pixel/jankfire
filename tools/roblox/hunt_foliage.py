# THE HOUSE's yard foliage as leaf cards (4 Dec 2026; main for the owner: the yard's trees and hedges were "chunky lumps",
# and the owner's 27 Nov rule for foliage is leaf cards: zombies-fix's school hedges B, "B!!! A looks gross"). Every
# hedge (hedge, hedgetall, hedge42) and every tree's crown in hunt_house_layout's FURN becomes a dark soft core
# (hedgekit.body: a metaball union, so no see-through gaps) wrapped in leaf cards: quads standing out of its skin at
# varied angles and sizes, each one cell of the 2 x 2 leaf atlas (tools/roblox/leaf_atlas.py; on Roblox the school's
# Image 112495419517618, put on as a SurfaceAppearance by HuntBuild.importFoliage, as ZmGate.importHedgesB does).
# The trees' trunks stay in the furniture kit (hunt_house_props.LEAF_CROWNS: the crown blobs and the hedges are left out
# of it); the hit boxes are the layout's, unchanged; all of this is look only.
# Writes <out>/<name>.glb: "hf_core<n>__<hex>" (flat, painted from its name) and "hf_leaf<n>".
# run: blender -b --factory-startup -P tools/roblox/hunt_foliage.py -- <out dir> [--name hunt_foliage1]
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rbxglb
import hedgekit as HK
import hunt_house_layout as L

ARGS = sys.argv[sys.argv.index('--') + 1:]
OUT = ARGS[0]
NAME = ARGS[ARGS.index('--name') + 1] if '--name' in ARGS else 'hunt_foliage1'
os.makedirs(OUT, exist_ok=True)
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)

HEDGE_CORE = '4f6a3b'      # (the school's B core: where the cards leave a gap it reads as leaves in shade, not a hole)
CROWN_CORE = '4a6537'
# the crown of hunt_house_props.tree: (x, y, z, radius) of its blobs (sy 0.78), on top of a 15-stud trunk
CROWN = [(0, 21, 0, 11), (6.5, 18, 3.5, 7.5), (-6.5, 18.5, -2.5, 8), (2.5, 26.5, -2.0, 7.5), (-3, 17, 6, 6.5), (4, 17.5, -6.5, 6.5)]
SKIN = 0.66                # (the skin of one metaball ellipsoid at threshold 0.6, stiffness 2: 0.66 of its radius)

def hedge_plan(x0, y0, z0, x1, y1, z1, rnd):
    """the hedge's body: ellipsoids in rows along it, sized to its hit box (low hedges two rows, tall ones three)"""
    along_x = (x1 - x0) >= (z1 - z0)
    a0, a1 = (x0, x1) if along_x else (z0, z1)
    c = (z0 + z1) / 2 if along_x else (x0 + x1) / 2
    depth = (z1 - z0) if along_x else (x1 - x0)
    h = y1 - y0
    rows = ((0.36, 0.44, 1.5), (0.70, 0.36, 1.6)) if h < 6 else ((0.30, 0.31, 1.6), (0.56, 0.29, 1.7), (0.80, 0.24, 1.9))
    elems = []
    Lh = a1 - a0
    for (fy, fr, step) in rows:
        n = max(2, int(round(Lh / step)) + 1)
        for i in range(n):
            u = a0 + 0.4 + (Lh - 0.8) * i / (n - 1) + rnd.uniform(-0.3, 0.3)
            r = h * fr * rnd.uniform(0.9, 1.1) / SKIN
            yy = y0 + h * fy + rnd.uniform(-0.2, 0.2)
            s_ac = min(1.0, (depth / 2) / (r * SKIN)) * rnd.uniform(0.86, 0.96)
            x, z = (u, c + rnd.uniform(-0.15, 0.15)) if along_x else (c + rnd.uniform(-0.15, 0.15), u)
            elems.append((x, yy, z, r, 1.0, rnd.uniform(0.84, 0.95), s_ac))
    return elems, along_x, Lh

def crown_plan(cx, y, cz, turn):
    M = Matrix.Rotation(turn * math.pi / 2, 3, 'Z')    # (in Roblox terms a turn about y: x, z swap with signs)
    elems = []
    for (x, yy, z, r) in CROWN:
        a = turn * math.pi / 2
        rx, rz = x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)
        elems.append((cx + rx, y + yy, cz + rz, r / SKIN, 1.0, 0.78, 1.0))
    return elems

def cards_for(elems, along_x, n, rnd, smin, smax, top_bias):
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new('UVMap')
    for (pt, nrm) in HK.surface_points(elems, along_x, n, rnd, top_bias=top_bias):
        nv = Vector(nrm)
        tilt = Matrix.Rotation(math.radians(rnd.uniform(-55, 55)), 3, Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized())
        f = (tilt @ nv).normalized()
        t1 = f.cross(Vector((0, 1, 0)) if abs(f.y) < 0.9 else Vector((1, 0, 0))).normalized()
        t2 = f.cross(t1).normalized()
        spin = rnd.uniform(0, 2 * math.pi)
        t1, t2 = (t1 * math.cos(spin) + t2 * math.sin(spin)), (-t1 * math.sin(spin) + t2 * math.cos(spin))
        s = rnd.uniform(smin, smax) / 2
        c = Vector(pt) + nv * rnd.uniform(0.1, 0.5)
        vs = [bm.verts.new(c + (-t1 - t2) * s), bm.verts.new(c + (t1 - t2) * s), bm.verts.new(c + (t1 + t2) * s), bm.verts.new(c + (-t1 + t2) * s)]
        face = bm.faces.new(vs)
        cell = rnd.randrange(4)
        u0, v0 = (cell % 2) * 0.5, (cell // 2) * 0.5
        for lp, (u, v) in zip(face.loops, ((u0, v0), (u0 + 0.5, v0), (u0 + 0.5, v0 + 0.5), (u0, v0 + 0.5))):
            lp[uv].uv = (u, v)
    return bm

hedge_cores, crown_cores, cards = [], [], []
rnd = random.Random(41226)
nh = nt = 0
for (kind, cx, y, cz, turn) in L.FURN:
    if kind in ('hedge', 'hedgetall', 'hedge42'):
        sx, sy, sz = L.KINDS[kind][0]
        if turn % 2: sx, sz = sz, sx
        elems, ax, Lh = hedge_plan(cx - sx / 2, y, cz - sz / 2, cx + sx / 2, y + sy, cz + sz / 2, rnd)
        hedge_cores.append(HK.body(elems, ax, tris=int(60 * Lh + 250)))
        cards.append(cards_for(elems, ax, int(9 * Lh) + 16, random.Random(9000 + nh), 2.0, 3.4, 0.7))
        nh += 1
    elif kind == 'tree':
        elems = crown_plan(cx, y, cz, turn)
        crown_cores.append(HK.body(elems, True, tris=1600, res=0.5))
        cards.append(cards_for(elems, True, 520, random.Random(7000 + nt), 3.0, 5.2, 0.6))
        nt += 1
print('HEDGES %d, TREES %d' % (nh, nt))

def to_object(name, bms, mat):
    out = bmesh.new()
    for bm in bms:
        tmp = bpy.data.meshes.new('tmp'); bm.to_mesh(tmp); tmp.transform(HK.P)
        out.from_mesh(tmp); bpy.data.meshes.remove(tmp)
    me = bpy.data.meshes.new(name); out.to_mesh(me); out.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob

def flat(hexc):
    m = bpy.data.materials.new('c' + hexc); m.use_nodes = True
    rgb = [rbxglb.lin(c) for c in rbxglb.hex_rgb(hexc)]
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (rgb[0], rgb[1], rgb[2], 1)
    return m

def grouped(bms, per_face, cap=15000):
    groups, cur, tris = [], [], 0
    for bm in bms:
        t = len(bm.faces) * per_face
        if cur and tris + t > cap: groups.append(cur); cur, tris = [], 0
        cur.append(bm); tris += t
    if cur: groups.append(cur)
    return groups

objs, k = [], 0
for (bms, hexc) in ((hedge_cores, HEDGE_CORE), (crown_cores, CROWN_CORE)):
    mat = flat(hexc)
    for g in grouped(bms, 1):
        objs.append(to_object('hf_core%d__%s' % (k, hexc), g, mat)); k += 1
leaf_mat = flat('6f8a55')      # (Roblox gets the leaves' picture as a SurfaceAppearance: HuntBuild.importFoliage)
for i, g in enumerate(grouped(cards, 2)):
    objs.append(to_object('hf_leaf%d' % i, g, leaf_mat))
print('CORES %d meshes, %d tris; LEAVES %d meshes, %d cards' % (
    sum(1 for o in objs if o.name.startswith('hf_core')), sum(len(o.data.polygons) for o in objs if o.name.startswith('hf_core')),
    sum(1 for o in objs if o.name.startswith('hf_leaf')), sum(len(o.data.polygons) for o in objs if o.name.startswith('hf_leaf'))))
rbxglb.turn_for_roblox()
out = os.path.join(OUT, NAME + '.glb')
print('WROTE %s %d bytes' % (out, rbxglb.export_glb(out)))
