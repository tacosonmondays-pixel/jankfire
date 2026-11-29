# Detailed cars (owner, 28 Nov 2026: "Car looks ugly too vehicles need to look better!! ... chunky was more for structure",
# main: real geometry detail where it reads, see-through glass with a simple interior, wheels with sidewalls and proper
# rims, SurfaceAppearance maps of our own, no text anywhere, plates blank). Built on the web game's own traffic cars
# (public/models/p_car_*.glb, tools/blender/make_traffic.py: a lofted body with its door and panel seams painted in, a
# trim atlas of plastic / chrome / rubber / tread, lamps, five-spoke wheels), then:
#   - the trim atlas's plate and sticker cells blanked (no words: the plates are plain);
#   - the painted-cabin glass replaced by tinted see-through glass (its own mesh, both faces) with a simple interior
#     behind it (seats, a dash, a steering wheel, a floor, an inner liner so the cabin is never see-through);
#   - everything else joined into ONE mesh with a new UV layout and baked (Cycles) into one atlas: colour (paint x the
#     painted seams x baked AO, a little dust low down or more wear for a wreck), normal (rounded edges from a bevel
#     shader, the seams as grooves, a faint orange-peel on the paint), roughness and metalness: one SurfaceAppearance;
#   - scaled into the prop's footprint (the old hit boxes stay).
# Out (one folder per car): <id>.glb (body + glass, Roblox's axes, front +z, feet on y 0, centred) and <id>_color.png,
# <id>_normal.png, <id>_rough.png, <id>_metal.png (1024). The body MeshPart takes a SurfaceAppearance with those four;
# the glass MeshPart is Material Glass, Transparency about 0.35, its colour as named.
#   blender -b --factory-startup -P tools/roblox/car_detail.py -- <out dir> <car id> [--preview]
#   car ids: huntcar (the HOUSE HUNT garage hatchback), forestcar (the Forest's broken-down saloon)
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
FLAGS = [a for a in ARGS if a.startswith('--')]
ARGS = [a for a in ARGS if not a.startswith('--')]
OUT = ARGS[0]
CID = ARGS[1] if len(ARGS) > 1 else 'huntcar'
HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.normpath(os.path.join(HERE, '..', '..', 'public', 'models'))
RES = 1024

def srgb_to_lin(c): return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def hexlin(h): return tuple(srgb_to_lin(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (1.0,)

# each car: its web model, the footprint (studs, Roblox axes: x0, y0, z0, x1, y1, z1), the paint, the glass, the wear
CARS = {
    'huntcar': dict(src='p_car_hatch', box=(-4.5, 0.0, -10.0, 4.5, 7.0, 10.0), paint='4e6b85', glass='1d262d', wear=0.05,
                    seats=dict(front=0.25, rear=-0.72, cushion=0.56, back=1.12, dash=1.02, wheel_x=0.36, wheel_z=0.82)),
    'forestcar': dict(src='p_car_sedan', box=None, paint='b5afa3', glass='2b3236', wear=0.3, wreck=True, neon_ind='ffa448',
                      seats=dict(front=0.3, rear=-0.7, cushion=0.56, back=1.12, dash=1.12, wheel_x=0.38, wheel_z=0.92)),
}
CAR = CARS[CID]

# ---------------------------------------------------------------- load the web car (lod0 only)
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(MODELS, CAR['src'] + '.glb'))
for o in list(bpy.data.objects):
    if o.name.startswith('lod1'): bpy.data.objects.remove(o, do_unlink=True)
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
for o in meshes:                                      # bake every parent transform in; drop the empties
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
for o in list(bpy.data.objects):
    if o.type == 'EMPTY': bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
for o in meshes:
    o.select_set(True); bpy.context.view_layer.objects.active = o
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

def img(name):
    for im in bpy.data.images:
        if im.name.startswith(name): return im
    return None

# ---------------------------------------------------------------- the trim atlas: plates and stickers blank
trim = img('trim_t')
W, H = trim.size
px = np.array(trim.pixels[:], dtype=np.float32).reshape(H, W, 4)   # (Blender rows run bottom to top)
def cell_fill(x0, y0, x1, y1, col=None):
    """a cell given top-down (as an image viewer shows it) filled with its own most common colour (or col)"""
    r0, r1 = H - y1, H - y0
    reg = px[r0:r1, x0:x1, :3]
    if col is None:
        q = (reg * 255).astype(int).reshape(-1, 3)
        vals, counts = np.unique(q, axis=0, return_counts=True)
        col = vals[counts.argmax()] / 255.0
    px[r0:r1, x0:x1, :3] = col
# (critics: the cells' pixel grain read as photo grime) every 16-px cell of the atlas flattened to its own most common
# colour, but the grille's and the tread's patterned cells (which carry their shapes in pixels)
KEEP = set()                                          # (critics round 2: the grille's honeycomb too: plain dark plastic)
for cy in range(H // 16):
    for cx in range(W // 16):
        if (cx, cy) in KEEP: continue
        cell_fill(cx * 16, cy * 16, cx * 16 + 16, cy * 16 + 16)
cell_fill(48, 16, 96, 32)                             # the plate: its cream, no characters
for (cx, cy, c_) in ((5, 0, (0.74, 0.76, 0.79)), (7, 2, (0.55, 0.57, 0.6))):   # (the rim's face and its dish, measured) clean silver
    cell_fill(cx * 16, cy * 16, cx * 16 + 16, cy * 16 + 16, col=np.array(c_))
cell_fill(47, 32, 128, 48, col=np.array([0.07, 0.07, 0.08]))   # the sticker: gone into the black trim
trim.pixels[:] = px.ravel()
trim.update()

# the body's painted seams were drawn as pixel staircases (the arches read as crumpled): soften them, a light blur
tint = img('tint_t')
tw, th = tint.size
tp = np.array(tint.pixels[:], dtype=np.float32).reshape(th, tw, 4)
for _ in range(2):
    tp[:, :, :3] = (tp[:, :, :3] * 2 + np.roll(tp[:, :, :3], 1, 0) + np.roll(tp[:, :, :3], -1, 0) + np.roll(tp[:, :, :3], 1, 1) + np.roll(tp[:, :, :3], -1, 1)) / 6
tint.pixels[:] = tp.ravel(); tint.update()

# ---------------------------------------------------------------- materials for the bake (paint, trim, lamps, interior)
def mk(name, base=None, tex=None, mult=None, rough=0.5, metal=0.0, rough_tex=None, seam=False):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    bs = N['Principled BSDF']
    uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'
    col_out = None
    if tex is not None:
        t = N.new('ShaderNodeTexImage'); t.image = tex; t.interpolation = 'Linear' if seam else 'Closest'   # (the paint: no stair-steps)
        L.new(uv.outputs['UV'], t.inputs['Vector'])
        col_out = t.outputs['Color']
        if seam:                                       # (critics: no photo grain; the painted seams only, a clean dark line)
            bw = N.new('ShaderNodeRGBToBW'); L.new(col_out, bw.inputs['Color'])
            ramp = N.new('ShaderNodeValToRGB'); L.new(bw.outputs['Val'], ramp.inputs['Fac'])
            ramp.color_ramp.elements[0].position = 0.55; ramp.color_ramp.elements[0].color = (0.32, 0.32, 0.32, 1)
            ramp.color_ramp.elements[1].position = 0.7; ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
            col_out = ramp.outputs['Color']
        if mult is not None:
            mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
            L.new(col_out, mx.inputs['A']); mx.inputs['B'].default_value = mult
            col_out = mx.outputs['Result']
        L.new(col_out, bs.inputs['Base Color'])
    elif base is not None:
        bs.inputs['Base Color'].default_value = base
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metal
    if rough_tex is not None:                          # glTF metal/rough: G = roughness, B = metallic
        t2 = N.new('ShaderNodeTexImage'); t2.image = rough_tex; t2.interpolation = 'Closest'; t2.image.colorspace_settings.name = 'Non-Color'
        L.new(uv.outputs['UV'], t2.inputs['Vector'])
        sp = N.new('ShaderNodeSeparateColor'); L.new(t2.outputs['Color'], sp.inputs['Color'])
        L.new(sp.outputs['Green'], bs.inputs['Roughness']); L.new(sp.outputs['Blue'], bs.inputs['Metallic'])
    return m

PAINT = hexlin(CAR['paint'])
M_PAINT = mk('b_paint', tex=img('tint_t'), mult=PAINT, rough=0.62, seam=True)
M_TRIM = mk('b_trim', tex=trim, rough=0.6, rough_tex=img('trim_mr'))
M_LAMP = mk('b_lamp', base=hexlin('eee6cf'), rough=0.3)
M_TAIL = mk('b_tail', base=hexlin('a3221f'), rough=0.4)
M_IND = mk('b_ind', base=hexlin('d6873a'), rough=0.2)
M_INT = mk('b_int', base=hexlin('3b3e43'), rough=0.85)
M_SEAT = mk('b_seat', base=hexlin('4f4c48'), rough=0.9)
M_PRIMER = mk('b_primer', base=hexlin('7a7c7f'), rough=0.75)   # (the inside of a bonnet or a door: primer grey)
SWAP = {'tint': M_PAINT, 'trim': M_TRIM, 'lamp': M_LAMP, 'tail': M_TAIL, 'ind': M_IND}

glass_faces = []
for o in meshes:
    for i, slot in enumerate(o.material_slots):
        nm = slot.material.name.split('.')[0] if slot.material else ''
        if nm in SWAP: slot.material = SWAP[nm]

# ---------------------------------------------------------------- the glass: out of the shell into its own mesh
shell = next(o for o in meshes if o.name.startswith('shell'))
gi = next(i for i, s in enumerate(shell.material_slots) if s.material and s.material.name.startswith('glass'))
bm = bmesh.new(); bm.from_mesh(shell.data)
gb = bmesh.new()
gfaces = [f for f in bm.faces if f.material_index == gi]
# copy the glass faces out
vmap = {}
for f in gfaces:
    vs = []
    for v in f.verts:
        if v not in vmap: vmap[v] = gb.verts.new(v.co)
        vs.append(vmap[v])
    try: gb.faces.new(vs)
    except ValueError: pass
bmesh.ops.delete(bm, geom=gfaces, context='FACES')
bm.to_mesh(shell.data); bm.free()
# both faces of the glass (Roblox draws fronts only: from inside the far window must show)
back = gb.copy()
for f in back.faces: f.normal_flip()
gme = bpy.data.meshes.new('glass'); gb.to_mesh(gme)
tmp = bpy.data.meshes.new('glass_back'); back.to_mesh(tmp)
gb.free(); back.free()
gobj = bpy.data.objects.new('glass', gme); bpy.context.scene.collection.objects.link(gobj)
tobj = bpy.data.objects.new('glass_back', tmp); bpy.context.scene.collection.objects.link(tobj)
bpy.ops.object.select_all(action='DESELECT')
gobj.select_set(True); tobj.select_set(True); bpy.context.view_layer.objects.active = gobj
bpy.ops.object.join()
GLASS = gobj
mg = bpy.data.materials.new('b_glass'); mg.use_nodes = True
mg.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = hexlin(CAR['glass'])
mg.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.05
mg.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.45
GLASS.data.materials.clear(); GLASS.data.materials.append(mg)

# ---------------------------------------------------------------- a wreck (the Forest's broken-down car, as the web map
# tells it: the bonnet stood up, the rear door on the road's south side swung open, a front tyre flat, the hazards on).
# Web sedan metres (three axes: x left, y up, z front; Blender (x, -z, y)): the windscreen's foot at z 1.30, y 0.91;
# the sides at x +-0.91; the B-pillar's back edge at z 0.02; the rear door from z -0.85; its sill at y 0.28
def blender(x, y, z): return Vector((x, -z, y))
def bisect(o, co, no):
    b_ = bmesh.new(); b_.from_mesh(o.data)
    geom = b_.verts[:] + b_.edges[:] + b_.faces[:]
    bmesh.ops.bisect_plane(b_, geom=geom, plane_co=co, plane_no=no)
    b_.to_mesh(o.data); b_.free()
def split_off(o, name, pick):
    """the faces pick(face centre in three axes, its normal in three axes, its material name) says, out into their own
       object, with a back face each (both sides show once it's moved)"""
    b_ = bmesh.new(); b_.from_mesh(o.data)
    picked = []
    for f in b_.faces:
        c = f.calc_center_median(); n = f.normal
        c3 = Vector((c.x, c.z, -c.y)); n3 = Vector((n.x, n.z, -n.y))
        mname = o.material_slots[f.material_index].material.name if f.material_index < len(o.material_slots) else ''
        if pick(c3, n3, mname): picked.append(f)
    nb = bmesh.new()
    vm = {}
    for f in picked:
        vs = []
        for v in f.verts:
            if v not in vm: vm[v] = nb.verts.new(v.co)
            vs.append(vm[v])
        try:
            nf = nb.faces.new(vs); nf.material_index = f.material_index
        except ValueError: pass
    bmesh.ops.delete(b_, geom=picked, context='FACES')
    b_.to_mesh(o.data); b_.free()
    back = nb.copy()
    back.normal_update()                                   # (a bmesh built by hand has no normals until asked)
    for v in back.verts: v.co = v.co - v.normal * 0.05     # behind the panel (a thick panel)...
    for f in back.faces:
        f.normal_flip(); f.material_index = 0              # ...and facing the other way
    me = bpy.data.meshes.new(name); nb.to_mesh(me); nb.free()
    mb = bpy.data.meshes.new(name + '_in'); back.to_mesh(mb); back.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    for s in o.material_slots: ob.data.materials.append(s.material)
    oi = bpy.data.objects.new(name + '_in', mb); bpy.context.scene.collection.objects.link(oi); oi.data.materials.append(M_PRIMER)
    return ob, oi
if CAR.get('wreck'):
    ZH, YH, XS, ZB, ZD, YS = 1.30, 0.907, 0.913, 0.017, -0.85, 0.283
    for (co, no) in ((blender(0, 0, ZH), Vector((0, 1, 0))), (blender(0.783, 0, 0), Vector((1, 0, 0))), (blender(-0.783, 0, 0), Vector((1, 0, 0))),
                     (blender(0, 0, ZB), Vector((0, 1, 0))), (blender(0, 0, ZD), Vector((0, 1, 0))), (blender(0, YS, 0), Vector((0, 0, 1)))):
        bisect(shell, co, no)
    hood, hood_in = split_off(shell, 'hood', lambda c, n, mn: mn.startswith('b_paint') and c.z > ZH and abs(c.x) < 0.783 and n.y > 0.3 and c.y > 0.77)
    door, door_in = split_off(shell, 'door', lambda c, n, mn: c.x < -0.6 and n.x < -0.45 and ZD < c.z < ZB and c.y > YS)
    def turn(objs, pivot, axis, ang):
        R = Matrix.Translation(pivot) @ Matrix.Rotation(ang, 4, axis) @ Matrix.Translation(-pivot)
        for ob in objs:
            ob.data.transform(R); ob.data.update()
    turn((hood, hood_in), blender(0, YH, ZH), 'X', -math.radians(86))
    turn((door, door_in), blender(-XS, 0, ZB), 'Z', math.radians(88))
    wfl = next((o for o in meshes if o.name.startswith('wheel_fl')), None)
    if wfl:                                                 # the flat tyre: squashed onto the road, a little wider
        S_ = Matrix.Translation((0.79, 0, 0)) @ Matrix.Diagonal((1.1, 1.0, 0.74, 1.0)) @ Matrix.Translation((-0.79, 0, 0))
        wfl.data.transform(S_); wfl.data.update()
    # the engine bay under the raised bonnet: a dark floor, the engine block, a battery
    bay = []
    def bay_box(name, cx, cy, cz, sx, sy, sz, col, bev=0.04):
        b_ = bmesh.new(); bmesh.ops.create_cube(b_, size=1.0)
        bmesh.ops.scale(b_, vec=(sx, sz, sy), verts=b_.verts)
        bmesh.ops.bevel(b_, geom=b_.edges[:], offset=min(bev, min(sx, sy, sz) * 0.4), segments=2, affect='EDGES', clamp_overlap=True)
        bmesh.ops.translate(b_, verts=b_.verts, vec=blender(cx, cy, cz))
        me = bpy.data.meshes.new(name); b_.to_mesh(me); b_.free()
        ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); ob.data.materials.append(col)
    M_ENG = mk('b_engine', base=hexlin('55595f'), rough=0.6, metal=0.4)
    # (critics round 3: the bay is the focal point: a few chunky readable parts, one muted accent on the valve cover)
    M_VALVE = mk('b_valve', base=hexlin('9a4a3e'), rough=0.5)
    M_RAD = mk('b_rad', base=hexlin('6c7075'), rough=0.55, metal=0.3)
    M_CAP = mk('b_cap', base=hexlin('c9a23e'), rough=0.4)
    bay_box('bay_floor', 0, 0.36, 1.85, 1.45, 0.06, 1.05, M_INT, bev=0.01)
    bay_box('bay_block', 0.05, 0.62, 1.78, 0.64, 0.46, 0.6, M_ENG, bev=0.07)
    bay_box('bay_head', 0.05, 0.9, 1.78, 0.56, 0.14, 0.52, M_VALVE, bev=0.05)
    bay_box('bay_rad', 0.0, 0.66, 2.2, 1.2, 0.5, 0.1, M_RAD, bev=0.03)
    bay_box('bay_cap', 0.42, 0.95, 2.2, 0.1, 0.06, 0.1, M_CAP, bev=0.02)
    bay_box('bay_filter', -0.45, 0.88, 1.62, 0.34, 0.12, 0.34, M_INT, bev=0.06)
    bay_box('bay_batt', 0.55, 0.6, 1.55, 0.26, 0.24, 0.34, M_INT, bev=0.03)
    bay_box('bay_term', 0.55, 0.74, 1.47, 0.05, 0.04, 0.05, M_CAP, bev=0.01)

# ---------------------------------------------------------------- the cabin inside (car metres, three.js axes: x left, y up, z front)
lo = Vector((1e9, 1e9, 1e9)); hi = Vector((-1e9, -1e9, -1e9))
for v in GLASS.data.vertices:
    lo = Vector(map(min, lo, v.co)); hi = Vector(map(max, hi, v.co))
# (Blender axes after the glTF import: three (x, y, z) -> Blender (x, -z, y))
def T(x, y, z): return Vector((x, -z, y))
gx = (hi.x - lo.x) / 2 * 0.92                          # half the cabin's inner width at the belt
belt = lo.z                                            # the glass's lowest edge (Blender z = three y)
roof = hi.z
S = dict(CAR['seats'])
# (from the glass: the windscreen's base is the front-most glass point near the belt; everything sits behind it)
low = [v.co for v in GLASS.data.vertices if v.co.z < belt + 0.12]
ws = -min(c.y for c in low)                            # three z of the windscreen's base
S.update(dash=belt + 0.02, wheel_z=ws - 0.42, front=ws - 0.95, rear=ws - 1.85)
parts = []
def cube(name, cx, cy, cz, sx, sy, sz, mat, bev=0.03, rx=0.0):
    b = bmesh.new(); bmesh.ops.create_cube(b, size=1.0)
    bmesh.ops.scale(b, vec=(sx, sz, sy), verts=b.verts)          # three (sx, sy, sz) -> Blender (sx, sz, sy)
    edges = [e for e in b.edges]
    bmesh.ops.bevel(b, geom=edges, offset=min(bev, min(sx, sy, sz) * 0.4), segments=2, affect='EDGES', clamp_overlap=True)
    if rx: bmesh.ops.rotate(b, verts=b.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(rx, 3, 'X'))
    bmesh.ops.translate(b, verts=b.verts, vec=T(cx, cy, cz))
    me = bpy.data.meshes.new(name); b.to_mesh(me); b.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat); parts.append(o)
    return o
floor_y = 0.32
cube('int_floor', 0, floor_y, (S['front'] + S['rear']) / 2, gx * 2, 0.06, 2.2, M_INT, bev=0.01)
for x in (-gx * 0.48, gx * 0.48):                      # the front seats: a cushion and a leaning back each
    cube('int_seatf', x, S['cushion'] - 0.07, S['front'], 0.52, 0.18, 0.52, M_SEAT, bev=0.085)
    cube('int_backf', x, (S['cushion'] + S['back']) / 2, S['front'] - 0.3, 0.5, S['back'] - S['cushion'], 0.16, M_SEAT, bev=0.075, rx=math.radians(-12))
    cube('int_headf', x, S['back'] + 0.08, S['front'] - 0.4, 0.28, 0.17, 0.12, M_SEAT, bev=0.06)
    cube('int_basef', x, (floor_y + S['cushion']) / 2 - 0.05, S['front'], 0.4, S['cushion'] - floor_y - 0.12, 0.4, M_INT, bev=0.02)
cube('int_seatr', 0, S['cushion'] - 0.07, S['rear'], gx * 1.9, 0.16, 0.52, M_SEAT, bev=0.075)   # the rear bench
cube('int_backr', 0, (S['cushion'] + S['back']) / 2 - 0.03, S['rear'] - 0.28, gx * 1.9, S['back'] - S['cushion'] - 0.05, 0.16, M_SEAT, bev=0.075, rx=math.radians(-10))
cube('int_dash', 0, S['dash'] - 0.16, ws - 0.2, gx * 2, 0.3, 0.36, M_INT, bev=0.08)
cube('int_dashtop', 0, S['dash'] - 0.02, ws - 0.16, gx * 1.9, 0.06, 0.3, M_INT, bev=0.03)
cube('int_binnacle', S['wheel_x'], S['dash'] + 0.02, ws - 0.34, 0.34, 0.08, 0.14, M_INT, bev=0.03)
# the steering wheel: a ring on a column, tipped toward the driver (the car's left, +x)
ring = bpy.data.meshes.new('int_wheel')
b = bmesh.new()
R_, r_ = 0.17, 0.025
rings = []
for i in range(16):
    a = 2 * math.pi * i / 16
    rings.append([b.verts.new(((R_ + r_ * math.cos(2 * math.pi * j / 6)) * math.cos(a), r_ * math.sin(2 * math.pi * j / 6), (R_ + r_ * math.cos(2 * math.pi * j / 6)) * math.sin(a))) for j in range(6)])
for i in range(16):
    A_, B_ = rings[i], rings[(i + 1) % 16]
    for j in range(6):
        b.faces.new((A_[j], A_[(j + 1) % 6], B_[(j + 1) % 6], B_[j]))
bmesh.ops.create_cone(b, cap_ends=True, segments=10, radius1=0.045, radius2=0.045, depth=0.04)
bmesh.ops.rotate(b, verts=b.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-62), 3, 'X'))
bmesh.ops.translate(b, verts=b.verts, vec=T(S['wheel_x'], S['dash'] - 0.02, S['wheel_z']))
b.to_mesh(ring); b.free()
wo = bpy.data.objects.new('int_wheel', ring); bpy.context.scene.collection.objects.link(wo); wo.data.materials.append(M_INT); parts.append(wo)
cube('int_column', S['wheel_x'], S['dash'] - 0.14, S['wheel_z'] + 0.16, 0.06, 0.06, 0.24, M_INT, bev=0.02, rx=math.radians(28))
# the inner liner: the shell's faces copied inward and turned to face in (a dark cabin from every window)
lb = bmesh.new(); lb.from_mesh(shell.data)
# (critics round 3: a liner of the whole shell poked through every concave curve, the arches and the mirror's root,
# as dark creases: only the cabin's walls and roof get one, from 0.3 below the belt up)
bmesh.ops.delete(lb, geom=[f for f in lb.faces if f.calc_center_median().z < belt - 0.3], context='FACES')
for v in lb.verts: v.co = v.co - v.normal * 0.035
for f in lb.faces: f.normal_flip()
for f in lb.faces: f.material_index = 0
lme = bpy.data.meshes.new('int_liner'); lb.to_mesh(lme); lb.free()
lo_ = bpy.data.objects.new('int_liner', lme); bpy.context.scene.collection.objects.link(lo_)
lo_.data.materials.clear(); lo_.data.materials.append(M_INT); parts.append(lo_)

# (the hazards: the indicators stay their own mesh, Neon in that colour, for the Forest's blinker)
IND = None
if CAR.get('neon_ind'):
    IND = next((o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('inds')), None)
    if IND:
        mi = bpy.data.materials.new('b_indneon'); mi.use_nodes = True
        mi.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = hexlin(CAR['neon_ind'])
        mi.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = hexlin(CAR['neon_ind'])
        mi.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 2.0
        IND.data.materials.clear(); IND.data.materials.append(mi)
# ---------------------------------------------------------------- one body mesh: everything but the glass
bpy.ops.object.select_all(action='DESELECT')
body_parts = [o for o in bpy.data.objects if o.type == 'MESH' and o is not GLASS and o is not IND]
for o in body_parts: o.select_set(True)
bpy.context.view_layer.objects.active = shell
bpy.ops.object.join()
BODY = shell; BODY.name = 'body'
for a in list(BODY.data.color_attributes): BODY.data.color_attributes.remove(a)
# the bake's UV layout (the old 'UVMap' stays for the source textures)
bake_uv = BODY.data.uv_layers.new(name='bake')
BODY.data.uv_layers.active = bake_uv
bpy.ops.object.select_all(action='DESELECT'); BODY.select_set(True); bpy.context.view_layer.objects.active = BODY
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.002, area_weight=0.0)
bpy.ops.object.mode_set(mode='OBJECT')
# the cabin's inside is dark and seen through glass: its islands get a third of the room; then a tight pack
small = {i for i, s in enumerate(BODY.material_slots) if s.material in (M_INT, M_SEAT)}
uvd = BODY.data.uv_layers['bake'].data
for p in BODY.data.polygons:
    if p.material_index in small:
        cu = sum((uvd[li].uv for li in p.loop_indices), Vector((0, 0))) / len(p.loop_indices)
        for li in p.loop_indices: uvd[li].uv = cu + (uvd[li].uv - cu) * 0.35
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.select_all(action='SELECT')
try: bpy.ops.uv.pack_islands(rotate=True, margin=0.0025, shape_method='CONCAVE')
except TypeError: bpy.ops.uv.pack_islands(rotate=True, margin=0.0025)
bpy.ops.object.mode_set(mode='OBJECT')
for p in BODY.data.polygons: p.use_smooth = True
# (critics round 3: the web body's folded arch shaded as crumpled smooth surfaces: hard creases stay sharp, by angle)
bpy.ops.object.select_all(action='DESELECT'); BODY.select_set(True); bpy.context.view_layer.objects.active = BODY
try: bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38), keep_sharp_edges=True)
except Exception as e: print('SMOOTH BY ANGLE', e)

# ---------------------------------------------------------------- the bake
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.use_denoising = False
try: sc.cycles.device = 'GPU'
except Exception: pass

def target(name, colorspace='sRGB'):
    im = bpy.data.images.new(name, RES, RES, alpha=False, float_buffer=False)
    im.colorspace_settings.name = colorspace
    return im

def prep(im):
    """every material of the body: an image node on the bake UV, active (the bake writes there)"""
    for slot in BODY.material_slots:
        m = slot.material; N = m.node_tree.nodes; L = m.node_tree.links
        for n in [n for n in N if n.name.startswith('BAKE_')]: N.remove(n)
        u = N.new('ShaderNodeUVMap'); u.uv_map = 'bake'; u.name = 'BAKE_uv'
        t = N.new('ShaderNodeTexImage'); t.image = im; t.name = 'BAKE_img'
        L.new(u.outputs['UV'], t.inputs['Vector'])
        N.active = t

def bake(kind, im, **kw):
    prep(im)
    bpy.ops.object.select_all(action='DESELECT'); BODY.select_set(True); bpy.context.view_layer.objects.active = BODY
    bpy.ops.object.bake(type=kind, margin=6, uv_layer='bake', **kw)
    return np.array(im.pixels[:], dtype=np.float32).reshape(RES, RES, 4)

def normal_detail(on):
    """the normal-map detail on every material: rounded edges (a bevel), the paint's seams as grooves and a faint
       orange-peel, or nothing (off)"""
    for slot in BODY.material_slots:
        m = slot.material; N = m.node_tree.nodes; L = m.node_tree.links
        bs = N['Principled BSDF']
        for n in [n for n in N if n.name.startswith('ND_')]: N.remove(n)
        for l in list(bs.inputs['Normal'].links): L.remove(l)
        if not on: continue
        bv = N.new('ShaderNodeBevel'); bv.name = 'ND_bev'; bv.inputs['Radius'].default_value = 0.004; bv.samples = 8
        out = bv.outputs['Normal'] if m is not M_PAINT else None
        if m is M_PAINT:
            tex = next(n for n in N if n.type == 'TEX_IMAGE' and not n.name.startswith('BAKE_'))
            bw = N.new('ShaderNodeRGBToBW'); bw.name = 'ND_bw'; L.new(tex.outputs['Color'], bw.inputs['Color'])
            nz = N.new('ShaderNodeTexNoise'); nz.name = 'ND_nz'; nz.inputs['Scale'].default_value = 260.0
            ad = N.new('ShaderNodeMath'); ad.name = 'ND_add'; ad.operation = 'MULTIPLY_ADD'
            L.new(nz.outputs['Fac'], ad.inputs[0]); ad.inputs[1].default_value = 0.0; L.new(bw.outputs['Val'], ad.inputs[2])
            bp = N.new('ShaderNodeBump'); bp.name = 'ND_bump'; bp.inputs['Strength'].default_value = 0.6; bp.inputs['Distance'].default_value = 0.004
            L.new(ad.outputs['Value'], bp.inputs['Height'])
            out = bp.outputs['Normal']
        if out is not None: L.new(out, bs.inputs['Normal'])

def metal_to_emit(on):
    for slot in BODY.material_slots:
        m = slot.material; N = m.node_tree.nodes; L = m.node_tree.links
        bs = N['Principled BSDF']
        for n in [n for n in N if n.name.startswith('ME_')]: N.remove(n)
        if not on:
            bs.inputs['Emission Strength'].default_value = 0.0
            continue
        src = bs.inputs['Metallic'].links[0].from_socket if bs.inputs['Metallic'].links else None
        if src is not None: L.new(src, bs.inputs['Emission Color'])
        else:
            v = bs.inputs['Metallic'].default_value
            bs.inputs['Emission Color'].default_value = (v, v, v, 1)
        bs.inputs['Emission Strength'].default_value = 1.0

os.makedirs(OUT, exist_ok=True)
col = bake('DIFFUSE', target('t_col'), pass_filter={'COLOR'})
sc.cycles.samples = 256
ao = bake('AO', target('t_ao', 'Non-Color'))
sc.cycles.samples = 8
rough = bake('ROUGHNESS', target('t_rough', 'Non-Color'))
metal_to_emit(True); metal = bake('EMIT', target('t_metal', 'Non-Color')); metal_to_emit(False)
normal_detail(True); nrm = bake('NORMAL', target('t_nrm', 'Non-Color'), normal_space='TANGENT'); normal_detail(False)

# the colour map: base x soft AO, a little dust low down (the wreck: dirt, rust tint and faded paint)
uvl = BODY.data.uv_layers['bake'].data
zs = [v.co.z for v in BODY.data.vertices]; zmin, zmax = min(zs), max(zs)
hmap = np.full((RES, RES), -1.0, np.float32)
for p in BODY.data.polygons:
    us = [uvl[li].uv for li in p.loop_indices]
    h = sum(BODY.data.vertices[v].co.z for v in p.vertices) / len(p.vertices)
    x0, x1 = int(min(u.x for u in us) * RES), int(max(u.x for u in us) * RES) + 1
    y0, y1 = int(min(u.y for u in us) * RES), int(max(u.y for u in us) * RES) + 1
    hmap[max(0, y0):min(RES, y1), max(0, x0):min(RES, x1)] = (h - zmin) / max(zmax - zmin, 1e-6)
hmap[hmap < 0] = 0.5
for _ in range(2):                                     # (a light blur on the AO: no speckle)
    ao = (ao + np.roll(ao, 1, 0) + np.roll(ao, -1, 0) + np.roll(ao, 1, 1) + np.roll(ao, -1, 1)) / 5
a = 0.78 + 0.22 * ao[:, :, :1]
lin = col[:, :, :3] * a
dust = np.clip((0.32 - hmap) / 0.32, 0, 1)[:, :, None] * CAR['wear']
dirt = np.array([0.20, 0.17, 0.13])
lin = lin * (1 - dust) + dirt * dust
if CAR['wear'] > 0.3:                                  # the wreck: noisy grime patches over everything
    rng = np.random.default_rng(7)
    nz = rng.random((RES // 32, RES // 32)).astype(np.float32)
    nz = np.kron(nz, np.ones((32, 32), np.float32))
    for _ in range(6):                                 # (soften the blocks: a few box blurs)
        nz = (np.roll(nz, 4, 0) + np.roll(nz, -4, 0) + np.roll(nz, 4, 1) + np.roll(nz, -4, 1) + nz) / 5
    g = np.clip((nz - 0.6) * 1.6, 0, 1)[:, :, None] * 0.18     # (critics: grime soft and sparing)
    lin = lin * (1 - g) + np.array([0.16, 0.12, 0.09]) * g
def save(arr, name, srgb=False):
    """a (RES, RES, 3) array in Blender's row order (bottom first) to <id>_<name>.png"""
    a_ = np.clip(arr, 0, 1)
    if srgb: a_ = np.where(a_ <= 0.0031308, 12.92 * a_, 1.055 * np.power(a_, 1 / 2.4) - 0.055)
    im = bpy.data.images.new('save_' + name, RES, RES, alpha=False)
    im.colorspace_settings.name = 'Non-Color'
    rgba = np.concatenate([a_, np.ones((RES, RES, 1), np.float32)], 2)
    im.pixels[:] = rgba.astype(np.float32).ravel()
    im.filepath_raw = os.path.join(OUT, '%s_%s.png' % (CID, name)); im.file_format = 'PNG'; im.save()
    return im
save(lin, 'color', srgb=True)
save(nrm[:, :, :3], 'normal')
save(rough[:, :, :3].mean(2, keepdims=True).repeat(3, 2), 'rough')
save(metal[:, :, :3].mean(2, keepdims=True).repeat(3, 2), 'metal')

# ---------------------------------------------------------------- the export mesh: the bake UV only, into the footprint
for u in [u for u in BODY.data.uv_layers if u.name != 'bake']: BODY.data.uv_layers.remove(u)
BODY.data.uv_layers['bake'].name = 'UVMap'
fm = bpy.data.materials.new('car_body'); fm.use_nodes = True
N = fm.node_tree.nodes; L = fm.node_tree.links; bs = N['Principled BSDF']
def tnode(path, cs):
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path); t.image.colorspace_settings.name = cs; return t
tc = tnode(os.path.join(OUT, CID + '_color.png'), 'sRGB'); L.new(tc.outputs['Color'], bs.inputs['Base Color'])
tr = tnode(os.path.join(OUT, CID + '_rough.png'), 'Non-Color'); L.new(tr.outputs['Color'], bs.inputs['Roughness'])
tm = tnode(os.path.join(OUT, CID + '_metal.png'), 'Non-Color'); L.new(tm.outputs['Color'], bs.inputs['Metallic'])
tn = tnode(os.path.join(OUT, CID + '_normal.png'), 'Non-Color'); nm_ = N.new('ShaderNodeNormalMap'); L.new(tn.outputs['Color'], nm_.inputs['Color']); L.new(nm_.outputs['Normal'], bs.inputs['Normal'])
BODY.data.materials.clear(); BODY.data.materials.append(fm)
# into studs and the footprint (Blender axes: Roblox (x, y, z) -> (x, -z, y)); the web car is in metres, front +z
def bounds(objs):
    lo = Vector((1e9, 1e9, 1e9)); hi = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
    return lo, hi
lo, hi = bounds([BODY])
if CAR['box']:
    x0, y0, z0, x1, y1, z1 = CAR['box']
    sx = sy = sz = min((x1 - x0) / (hi.x - lo.x), (z1 - z0) / (hi.y - lo.y))   # (one scale: no squash; the aerial may stand over)
    cx, cy = (x0 + x1) / 2, -(z0 + z1) / 2
else:
    sx = sy = sz = 3.0; cx = cy = 0.0; y0 = 0.0
for o in [x for x in (BODY, GLASS, IND) if x]:
    for v in o.data.vertices:
        v.co = Vector((cx + (v.co.x - (lo.x + hi.x) / 2) * sx, cy + (v.co.y - (lo.y + hi.y) / 2) * sy, y0 + (v.co.z - lo.z) * sz))
    o.data.update()
print('CAR %s studs: %s' % (CID, tuple(round(v, 2) for v in (hi - lo) * 1.0)), 'scale', round(sx, 3), round(sy, 3), round(sz, 3))
print('TRIS body %d glass %d' % (sum(len(p.vertices) - 2 for p in BODY.data.polygons), sum(len(p.vertices) - 2 for p in GLASS.data.polygons)))
if '--preview' in FLAGS:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, CID + '.blend'))
import rbxglb
BODY.name = 'body'; GLASS.name = 'glass'
if IND: IND.name = 'ind_neon_' + CAR['neon_ind']
rbxglb.turn_for_roblox([x for x in (BODY, GLASS, IND) if x])
print('WROTE', os.path.join(OUT, CID + '.glb'), rbxglb.export_glb(os.path.join(OUT, CID + '.glb'), tangents=True))
