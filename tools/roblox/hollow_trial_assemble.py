# HOLLOWFRAME AI trial: one machine from the best take of each part, cleaned the way a game part would be.
#   blender -b --factory-startup -P tools/roblox/hollow_trial_assemble.py -- <config.json>
# config: {"out": glb path, "budget": {part: triangles}, "paint": {part: [r, g, b]},
#          "parts": {"head"|"core"|"pack"|"arm"|"leg": {"glb": path, "rot": [x, y, z] degrees}},
#          "whole": {"glb": path, "rot": [...], "out": glb path, "budget": triangles}   (optional)}
# The machine stands on the r7 rest-pose layout (Blender units = studs, front +Y, its right +X): core 9.9-20.1 high,
# legs 0-12.4 at x +-2.55, shoulders at the core's sides with the arm tops at 20.6, the head's collar sunk over the
# neck, the pack against the core's back. Arms and legs are drawn once and mirrored for the left side.
# Cleaning: weld, decimate (collapse) to each part's triangle budget, smooth shading with a 30-degree sharp split,
# one flat colour per part. AI files stay in the vault; only this script is in git.
import bpy, bmesh, json, math, sys
from mathutils import Vector, Matrix

CFG = json.load(open(sys.argv[sys.argv.index('--') + 1]))


def lin(c):
    return tuple(((v / 255.0 + 0.055) / 1.055) ** 2.4 if v / 255.0 > 0.04045 else v / 255.0 / 12.92 for v in c) + (1,)


def mat(name, rgb):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(rgb)
    b.inputs['Roughness'].default_value = 0.5
    return m


def load_one(path, rot):
    """imports a GLB, joins its meshes into one object, applies the rotation, returns the object"""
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


def bbox(ob):
    vs = [ob.matrix_world @ v.co for v in ob.data.vertices]
    lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    return lo, hi


def place(ob, height=None, maxdim=None, **anchor):
    """uniform scale so the z extent is `height` (or the largest size is `maxdim`), then move so the named bbox
       edges/centres land where asked: x/y/z = centre, x0/x1/y0/y1/z0/z1 = min/max edges"""
    lo, hi = bbox(ob)
    k = height / (hi.z - lo.z) if height else maxdim / max(hi - lo)
    ob.matrix_world = Matrix.Scale(k, 4) @ ob.matrix_world
    bpy.context.view_layer.update()
    lo, hi = bbox(ob)
    ctr = (lo + hi) / 2
    d = Vector((0, 0, 0))
    for i, a in enumerate('xyz'):
        if a in anchor: d[i] = anchor[a] - ctr[i]
        if a + '0' in anchor: d[i] = anchor[a + '0'] - lo[i]
        if a + '1' in anchor: d[i] = anchor[a + '1'] - hi[i]
    ob.matrix_world = Matrix.Translation(d) @ ob.matrix_world
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return bbox(ob)


def clean(ob, budget, rgb, name):
    ob.name = name
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002)
    bm.to_mesh(ob.data); bm.free()
    ob.data.calc_loop_triangles()
    n = len(ob.data.loop_triangles)
    if n > budget:
        m = ob.modifiers.new('dec', 'DECIMATE'); m.ratio = budget / n; m.use_collapse_triangulate = True
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.modifier_apply(modifier='dec')
    for p in ob.data.polygons: p.use_smooth = True
    try: ob.data.set_sharp_from_angle(angle=math.radians(30))
    except Exception: pass
    wn = ob.modifiers.new('wn', 'WEIGHTED_NORMAL'); wn.keep_sharp = True
    bpy.ops.object.modifier_apply(modifier='wn')
    ob.data.materials.clear(); ob.data.materials.append(mat(name + '_paint', rgb))
    ob.data.calc_loop_triangles()
    return len(ob.data.loop_triangles)


def mirror_copy(ob, name):
    c = ob.copy(); c.data = ob.data.copy(); c.name = name
    bpy.context.scene.collection.objects.link(c)
    c.matrix_world = Matrix.Diagonal((-1, 1, 1, 1)) @ c.matrix_world
    bpy.ops.object.select_all(action='DESELECT'); c.select_set(True); bpy.context.view_layer.objects.active = c
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    c.data.flip_normals()
    return c


def export(path, obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format='GLB')


bpy.ops.wm.read_factory_settings(use_empty=True)
P, B, C = CFG['parts'], CFG['budget'], CFG['paint']
report = {}
core = load_one(P['core']['glb'], P['core'].get('rot', [0, 0, 180]))
clo, chi = place(core, height=10.2, x=0.0, y=0.3, z0=9.9)
legR = load_one(P['leg']['glb'], P['leg'].get('rot', [0, 0, 180]))
place(legR, height=CFG.get('leg_h', 12.6), x=CFG.get('leg_x', 2.45), y=0.5, z0=0.0)
armR = load_one(P['arm']['glb'], P['arm'].get('rot', [0, 0, 180]))
place(armR, height=CFG.get('arm_h', 11.8), x0=chi.x - CFG.get('arm_in', 0.8), y=(clo.y + chi.y) / 2, z1=chi.z + 0.4)
head = load_one(P['head']['glb'], P['head'].get('rot', [0, 0, 180]))
place(head, height=CFG.get('head_h', 4.4), x=0.0, y=(clo.y + chi.y) / 2 + CFG.get('head_dy', 0.2), z0=chi.z - CFG.get('head_sink', 1.4))
pack = load_one(P['pack']['glb'], P['pack'].get('rot', [0, 0, 0]))
place(pack, maxdim=CFG.get('pack_size', 8.6), x=0.0, y1=clo.y + CFG.get('pack_in', 0.5), z=chi.z - CFG.get('pack_drop', 3.6))
obs = []
for name, ob in (('core', core), ('legR', legR), ('armR', armR), ('head', head), ('pack', pack)):
    key = name.rstrip('R')
    report[name] = clean(ob, B[key], C[key], name)
    obs.append(ob)
legL = mirror_copy(legR, 'legL'); armL = mirror_copy(armR, 'armL')
obs += [legL, armL]
report['total'] = sum(v for k, v in report.items()) + report['legR'] + report['armR']
export(CFG['out'], obs)
print('ASSEMBLY', json.dumps(report))

if CFG.get('whole'):
    W = CFG['whole']
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    w = load_one(W['glb'], W.get('rot', [0, 0, 180]))
    place(w, height=23.6, x=0.0, y=0.3, z0=0.0)
    n = clean(w, W['budget'], C['core'], 'whole')
    export(W['out'], [w])
    print('WHOLE', n)
