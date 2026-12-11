# THE CONNECTION CHECK (owner, 11 Dec 2026: "make sure pieces connect and make sense"): every loose solid (island) in
# a gun model must touch, cross or sit inside another one. A part that floats, even a hair clear of the body,
# reads as a stuck-on piece in first person. This finds them; whether a part makes SENSE is still the critics' job.
#   blender -b --factory-startup -P tools/roblox/connect_check.py -- <model.glb> [...] [--gap 0.0006] [--why]
# prints per model: the islands, then FLOAT lines (island, its piece, where, its size, the nearest other part and
# the gap), then CONNECT <name> ok | <n> floating
import bpy, bmesh, sys, os, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index('--') + 1:]
gap = 0.0006
if '--gap' in argv:
    i = argv.index('--gap'); gap = float(argv[i + 1]); del argv[i:i + 2]
WHY = '--why' in argv
files = [a for a in argv if a != '--why']


def islands_of(o):
    """the object's loose parts in world space: [(bm, BVHTree, verts [Vector])]"""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    seen, out = set(), []
    for f in bm.faces:
        if f.index in seen: continue
        stack, group = [f], []
        seen.add(f.index)
        while stack:
            x = stack.pop(); group.append(x)
            for e in x.edges:
                for y in e.link_faces:
                    if y.index not in seen: seen.add(y.index); stack.append(y)
        vs = sorted({v.index for x in group for v in x.verts})
        remap = {vi: k for k, vi in enumerate(vs)}
        pts = [bm.verts[vi].co.copy() for vi in vs]
        polys = [[remap[v.index] for v in x.verts] for x in group]
        out.append((pts, polys, BVHTree.FromPolygons(pts, polys)))
    bm.free()
    return out


def _crossings(p, tree, d):
    n, at = 0, p.copy()
    for _ in range(64):
        hit = tree.ray_cast(at, d)
        if hit[0] is None: break
        n += 1; at = hit[0] + d * 1e-6
    return n


def inside(p, tree, box):
    """is the point inside the closed solid the tree holds: inside its box, and an odd number of surface crossings
       along two different rays"""
    lo, hi = box
    if any(p[a] < lo[a] or p[a] > hi[a] for a in range(3)): return False
    return all(_crossings(p, tree, d) % 2 == 1 for d in (Vector((0.577, 0.577, 0.577)), Vector((-0.6, 0.0, 0.8))))


for f in files:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=f)
    parts = []                                    # (piece name, island index, pts, polys, tree)
    for o in bpy.context.scene.objects:
        if o.type != 'MESH': continue
        nm = '__'.join(o.name.split('.')[0].split('__')[:2])
        for k, (pts, polys, tree) in enumerate(islands_of(o)):
            box = (Vector([min(q[a] for q in pts) for a in range(3)]), Vector([max(q[a] for q in pts) for a in range(3)]))
            parts.append((nm, k, pts, box, tree))
    name = os.path.splitext(os.path.basename(f))[0]
    print('ISLANDS', name, len(parts))
    floating = 0
    for i, (nm, k, pts, box, tree) in enumerate(parts):
        ok, best = False, (1e9, None)
        for j, (nm2, k2, pts2, box2, tree2) in enumerate(parts):
            if i == j: continue
            why = None
            if tree.overlap(tree2): why = 'crosses'
            else:
                step = max(1, len(pts) // 400)
                for p in pts[::step]:
                    hit = tree2.find_nearest(p)
                    if hit[0] is None: continue
                    if hit[3] <= gap: why = 'touches'; break
                    if inside(p, tree2, box2): why = 'inside'; break
                    if hit[3] < best[0]: best = (hit[3], '%s#%d' % (nm2, k2))
            if why:
                ok = True
                if WHY: print('  %s#%d %s %s#%d' % (nm, k, why, nm2, k2))
                break
        if not ok:
            floating += 1
            lo = Vector([min(p[a] for p in pts) for a in range(3)]); hi = Vector([max(p[a] for p in pts) for a in range(3)])
            c = (lo + hi) / 2
            # (Blender frame -> weapon frame: x, y = up, z = back)
            print('  FLOAT %s#%d at x %.3f y %.3f z %.3f, size %.0f mm; nearest %s, %.1f mm away'
                  % (nm, k, c.x, c.z, -c.y, max(hi - lo) * 1000, best[1], best[0] * 1000))
    print('CONNECT', name, 'ok' if not floating else '%d floating' % floating)
