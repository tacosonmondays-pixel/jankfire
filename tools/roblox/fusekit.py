# One-piece models for the structkit kits (3 Dec 2026, the prop audit; the owner: "can they be one piece? it looks ugly
# when you can tell they're like 3 different pieces"). Most failing props were rounded boxes stacked like pillows: each
# part bevelled on its own, so every join showed as a seam or step. Here the parts of one colour become ONE closed body:
#   fuse(kind, hex, solids, cuts=(), bevel, mode)
#     solids: closed shapes made with box() / cyl() / lathe_solid() / prism_solid() / bm_solid() below (bpy objects)
#     cuts:   shapes taken away (let them overshoot the body: a cut face lying ON a body face leaves slivers)
#     mode 'after':  union first, then one bevel over the whole body, so the inside corners get a fillet and edges flow
#                    round the joins (best for blocky things). A shallow cut clamps EVERY bevel to its depth, so use
#                    'before' when there are shallow recesses
#     mode 'before': bevel each solid first, then union and cut: crisp creases where parts meet, rounded outer edges
# The body goes to the kit as one piece (structkit's PIECES), so keep() writes one MeshPart for it.
import bpy, bmesh, math
from mathutils import Matrix, Vector
from chunky import _emit

I4 = Matrix.Identity(4)

def _obj(bm, M=I4, bevel=0.0, segs=3, angle=30):
    me = bpy.data.meshes.new('f')
    bm.to_mesh(me); bm.free()
    me.transform(M)
    ob = bpy.data.objects.new('f', me)
    bpy.context.scene.collection.objects.link(ob)
    if bevel > 0:
        _bake_bevel(ob, bevel, segs, angle)
    return ob

def _bake_bevel(ob, width, segs, angle, clamp=True):
    bv = ob.modifiers.new('b', 'BEVEL'); bv.width = width; bv.segments = segs; bv.limit_method = 'ANGLE'
    bv.angle_limit = math.radians(angle); bv.profile = 0.5; bv.miter_outer = 'MITER_ARC'; bv.use_clamp_overlap = clamp
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    old = ob.data
    ob.modifiers.clear(); ob.data = me
    bpy.data.meshes.remove(old)

def box(x0, y0, z0, x1, y1, z1, M=I4, bevel=0.0, segs=3):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(x1 - x0, y1 - y0, z1 - z0), verts=bm.verts)
    bmesh.ops.translate(bm, vec=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), verts=bm.verts)
    return _obj(bm, M, bevel, segs)

def cyl(r, z0, z1, x=0.0, y=0.0, r2=None, segs=24, M=I4, bevel=0.0, axis='z'):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r if r2 is None else r2, depth=z1 - z0)
    rot = I4 if axis == 'z' else (Matrix.Rotation(-math.pi / 2, 4, 'X') if axis == 'y' else Matrix.Rotation(math.pi / 2, 4, 'Y'))   # (z0..z1 run along +y / +x)
    return _obj(bm, M @ Matrix.Translation((x, y, 0)) @ rot @ Matrix.Translation((0, 0, (z0 + z1) / 2)), bevel, min(segs, 3))

def lathe_solid(prof, segs=24, M=I4):
    """a closed solid of revolution about z from a profile [(r, z), ...] going up the outside; both ends are closed on
    the axis (the first and last points should sit on r = 0, or they get a flat cap)"""
    bm = bmesh.new()
    rings = []
    pts = list(prof)
    for (r, z) in pts:
        ring = []
        if r < 1e-6:
            ring = [bm.verts.new((0, 0, z))]
        else:
            for i in range(segs):
                a = 2 * math.pi * i / segs
                ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
        rings.append(ring)
    for a_, b_ in zip(rings, rings[1:]):
        if len(a_) == 1 and len(b_) == 1: continue
        for i in range(segs):
            j = (i + 1) % segs
            if len(a_) == 1: bm.faces.new((a_[0], b_[i], b_[j]))
            elif len(b_) == 1: bm.faces.new((a_[i], b_[0], a_[j]))
            else: bm.faces.new((a_[i], b_[i], b_[j], a_[j]))
    if len(rings[0]) > 1: bm.faces.new(list(reversed(rings[0])))
    if len(rings[-1]) > 1: bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(bm, M)

def prism_solid(pts, y0, y1, M=I4, bevel=0.0, segs=3):
    """a 2D outline [(x, z), ...] (counter-clockwise seen from -y) extruded along y from y0 to y1: mouldings, frames"""
    bm = bmesh.new()
    a = [bm.verts.new((x, y0, z)) for (x, z) in pts]
    b = [bm.verts.new((x, y1, z)) for (x, z) in pts]
    n = len(pts)
    bm.faces.new(a); bm.faces.new(list(reversed(b)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(bm, M, bevel, segs)

def bm_solid(bm, M=I4, bevel=0.0, segs=3):
    """any closed bmesh you built yourself"""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(bm, M, bevel, segs)

def fuse(kind, hexc, solids, cuts=(), bevel=0.15, segs=3, angle=30, mode='after', clamp=True, emit=True):
    """the solids of one colour as ONE closed body (see the top of this file); returns the bmesh when emit=False"""
    main = solids[0]
    for o in solids[1:]:
        m = main.modifiers.new('u', 'BOOLEAN'); m.operation = 'UNION'; m.solver = 'EXACT'; m.object = o
    for o in cuts:
        m = main.modifiers.new('c', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.object = o
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(main.evaluated_get(dg))
    for o in list(solids) + list(cuts):
        d = o.data; bpy.data.objects.remove(o, do_unlink=True)
        if d.users == 0: bpy.data.meshes.remove(d)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1.0), verts=bm.verts, edges=bm.edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('f', me); bpy.context.scene.collection.objects.link(ob)
    if mode == 'after' and bevel > 0:
        _bake_bevel(ob, bevel, segs, angle, clamp)
    tr = ob.modifiers.new('t', 'TRIANGULATE')
    dg = bpy.context.evaluated_depsgraph_get()
    me2 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bm = bmesh.new(); bm.from_mesh(me2)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    d = ob.data; bpy.data.objects.remove(ob, do_unlink=True)
    for x in (d, me2):
        if x.users == 0: bpy.data.meshes.remove(x)
    if emit:
        _emit(kind + '_' + hexc, bm, I4)
    return bm

def emit_all(kind, hexc, solids):
    """several separate closed bodies of one colour into the same kit piece, with no boolean (leaves, flames, water:
    pieces that only touch or barely overlap, where a union would only add slivers)"""
    for o in solids:
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        d = o.data; bpy.data.objects.remove(o, do_unlink=True)
        if d.users == 0: bpy.data.meshes.remove(d)
        _emit(kind + '_' + hexc, bm, I4)

def carve(kind, hexc, solids, cuts, bevel=0.2, segs=3, cut_bevel=0.05, cuts1=()):
    """one body rounded all over FIRST (union, one bevel), THEN shallow recesses cut into it with their own small bevel:
    the big bevel is never clamped to a recess's depth (fuse 'after' would) and the joins still flow. Keep the cutters
    apart: two cutters that overlap or share a face can break the exact boolean (the desk, 3 Dec)"""
    bm = fuse(kind, hexc, solids, cuts=cuts1, bevel=bevel, segs=segs, emit=False)   # (cuts1: big openings, rounded with the body)
    body = bm_solid(bm)
    return fuse(kind, hexc, [body], cuts=cuts, bevel=cut_bevel, segs=2, angle=60, clamp=True)

def sq_lathe(prof, M=I4):
    """a square-section turned solid: prof [(half width, z)] bottom to top, its faces square to x and y"""
    return lathe_solid([(h * math.sqrt(2), z) for (h, z) in prof], segs=4, M=M @ Matrix.Rotation(math.pi / 4, 4, 'Z'))

def prism_x(pts, x0, x1, M=I4, bevel=0.0, segs=3):
    """a section [(y, z)] pushed along x from x0 to x1 (prism_solid turned a quarter about z)"""
    return prism_solid(pts, -x1, -x0, M=M @ Matrix.Rotation(math.pi / 2, 4, 'Z'), bevel=bevel, segs=segs)
