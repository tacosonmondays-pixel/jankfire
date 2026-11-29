# HOUSE HUNT's product pictures (29 Nov 2026; the owner's unlocks, shop-gui's products): the items kit's own models
# (hunt_items2.py) and chunky hands, each alone on a dark backdrop, no text, no logos (upload rules). The "+" items are
# the same item with a warm gold ring behind it. 512 x 512 PNGs.
#   blender -b --factory-startup -P tools/roblox/hunt_icons.py -- <out dir>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Matrix
import arenakit as K
from arenakit import Tr, Ry, Rx
import hunt_items2 as HI

OUT = K.ARGS[0] if K.ARGS else os.path.join(K.HERE, 'out_hunt_icons')
D = math.radians
SKIN, SKIN2 = 'd9b796', 'c49f7e'
GOLD = 'e0b45a'
DARKDISC = '23262c'

for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)

SPOTS = {}  # icon -> (subject centre, camera offset, lens)
def spot(name, i):
    x = i * 60.0
    SPOTS[name] = x
    return x

def disc(model, col, x, y, z, r, t, M=None):
    # a flat round backdrop facing +z (toward the camera)
    K.cyl(model, col, 0, -t / 2, 0, r, t, segs=48, bev=0.02, M=Tr(x, y, z) @ Rx(D(90)))

def ring(model, col, x, y, z, R, r):
    HI.torus(model, col, R, r, Tr(x, y, z) @ Rx(D(90)), seg=48, rseg=12)

# ---------------------------------------------------------------- hands: ONE fused form each (main, 29 Nov, the owner's
# rule: "fuse the fingers so its all one piece"): a skeleton of points and edges, a Skin modifier round it, subdivided,
# voxel-remeshed (the joins fill in) and smoothed. Fingers grow out of the palm, a thumb mound, the wrist tapers in
HANDS = []   # (points, edges, radii, M, root): built after K.flush, as their own Blender objects
def hand_open(M, flip=1.0):
    # a tree, no loops (the Skin modifier tears a palm built as a closed grid): the wrist, the palm's middle, a branch to
    # each finger's base (their fat overlap is the palm), the fingers, the thumb's mound; flattened after the remesh
    pts, ed, rad = [], [], []
    def v(x, y, z, r):
        pts.append((flip * x, y, z)); rad.append(r); return len(pts) - 1
    w0 = v(0.0, -1.4, 0.0, 0.22); w1 = v(0.0, -1.0, 0.0, 0.25)                 # the wrist, tapering in
    c = v(0.0, -0.42, 0.0, 0.36)                                                 # the palm's middle
    ed += [(w0, w1), (w1, c)]
    for k, (x, L) in enumerate(((-0.4, 0.62), (-0.135, 0.74), (0.135, 0.7), (0.4, 0.55))):
        mid = v(x * 0.6, -0.12, 0.0, 0.3)
        b = v(x, 0.2, 0.0, 0.17)
        ed += [(c, mid), (mid, b)]
        prev = b
        for t in (0.35, 0.68, 1.0):
            n = v(x * (1 + 0.07 * t), 0.2 + L * t, 0.0, 0.115 - 0.024 * t)
            ed.append((prev, n)); prev = n
    m0 = v(0.36, -0.5, 0.06, 0.27); t1 = v(0.62, -0.2, 0.1, 0.14); t2 = v(0.78, 0.06, 0.12, 0.12); t3 = v(0.86, 0.28, 0.12, 0.105)
    ed += [(c, m0), (m0, t1), (t1, t2), (t2, t3)]
    HANDS.append((pts, ed, rad, M, w0, 0.58))

def hand_fist(M):
    pts, ed, rad = [], [], []
    def v(x, y, z, r):
        pts.append((x, y, z)); rad.append(r); return len(pts) - 1
    w0 = v(0.0, -0.2, -1.3, 0.25); w1 = v(0.0, -0.1, -0.85, 0.28)               # the wrist, back into the frame
    ed.append((w0, w1))
    back = [[v(x, y, -0.35, 0.22) for x in (-0.32, 0.0, 0.32)] for y in (-0.25, 0.18)]
    ed.append((w1, back[0][1])); ed.append((w1, back[1][1]))
    for r in back:
        for a, b in zip(r, r[1:]): ed.append((a, b))
    for a in range(3): ed.append((back[0][a], back[1][a]))
    # the four fingers, curled: knuckle forward, then down, then back under into the palm
    for k, x in enumerate((-0.4, -0.135, 0.135, 0.4)):
        kn = v(x, 0.3, 0.05, 0.15)
        ed.append((back[1][min(2, max(0, round((x + 0.4) / 0.4)))], kn))
        a = v(x, 0.34, 0.38, 0.135); b = v(x, 0.05, 0.5, 0.13); c = v(x, -0.22, 0.32, 0.12)
        ed += [(kn, a), (a, b), (b, c)]
    # the thumb, wrapped across the front of the curled fingers
    m0 = v(0.48, -0.3, -0.1, 0.2); t1 = v(0.5, -0.3, 0.3, 0.14); t2 = v(0.2, -0.27, 0.56, 0.13); t3 = v(-0.12, -0.24, 0.58, 0.115)
    ed += [(back[0][2], m0), (m0, t1), (t1, t2), (t2, t3)]
    HANDS.append((pts, ed, rad, M, w0, 1.0))

def build_hands():
    import rbxglb
    mt = bpy.data.materials.new('skin'); mt.use_nodes = True
    rgb = [rbxglb.lin(c) for c in rbxglb.hex_rgb(SKIN)]
    bs = mt.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (rgb[0], rgb[1], rgb[2], 1); bs.inputs['Roughness'].default_value = 0.6
    try: bs.inputs['Subsurface Weight'].default_value = 0.08
    except Exception: pass
    for n, (pts, ed, rad, M, root, flat) in enumerate(HANDS):
        me = bpy.data.meshes.new('hand%d' % n)
        # (built at the origin, flattened in its own depth after the remesh, then placed: P @ M @ P^-1)
        me.from_pydata([tuple((K.P @ Vector((p[0], p[1], p[2], 1))).xyz) for p in pts], ed, [])
        ob = bpy.data.objects.new('hand%d' % n, me); bpy.context.scene.collection.objects.link(ob)
        ob.modifiers.new('skin', 'SKIN')
        for i, r in enumerate(rad):
            me.skin_vertices[0].data[i].radius = (r, r)
        me.skin_vertices[0].data[root].use_root = True
        sub = ob.modifiers.new('sub', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
        rem = ob.modifiers.new('rem', 'REMESH'); rem.mode = 'VOXEL'; rem.voxel_size = 0.018
        sm = ob.modifiers.new('sm', 'CORRECTIVE_SMOOTH'); sm.iterations = 12; sm.factor = 0.6
        sm2 = ob.modifiers.new('sm2', 'SMOOTH'); sm2.iterations = 6; sm2.factor = 0.5
        for mname in ('skin', 'sub', 'rem', 'sm', 'sm2'):
            with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
                bpy.ops.object.modifier_apply(modifier=mname)
        if flat != 1.0: ob.data.transform(Matrix.Diagonal((1.0, flat, 1.0, 1.0)))   # (the hand's z is Blender's -y)
        ob.matrix_world = K.P @ M @ K.P.inverted()
        for p in ob.data.polygons: p.use_smooth = True
        ob.data.materials.append(mt)

# ---------------------------------------------------------------- the pictures
# (an orthographic camera fitted to each subject: `size` studs across the square; the "+" ring stands behind the subject
# square to the view, fully inside the frame)
ICONS = []
def faced_ring(model, col, cp, tp, R, r):
    c, t = Vector(cp), Vector(tp)
    d = (t - c).normalized()
    at = t + d * 3.0
    rot = Vector((0, 1, 0)).rotation_difference(d).to_matrix().to_4x4()
    HI.torus(model, col, R, r, Tr(at.x, at.y, at.z) @ rot, seg=64, rseg=14)

def item_icon(name, fn, M, plus, i, size, h, elev=0.5):
    x = spot(name, i)
    fn('ic_' + name, Tr(x, 0, 0) @ M)
    cp, tp = (x + 0.0, h + 6.0 * elev, 6.0), (x, h, 0.0)
    if plus:
        faced_ring('ic_' + name + '_ring', GOLD, cp, tp, size * 0.43, size * 0.022)
    ICONS.append((name, cp, tp, size))

def hand_icon(name, build, i, size, cp_off=(0.0, 0.6, 7.0), h=0.1):
    x = spot(name, i)
    build('ic_' + name, x)
    ICONS.append((name, (x + cp_off[0], cp_off[1], cp_off[2]), (x, h, 0), size))

# the table pieces, as they lie on a table: medkit, taser, prop gun, and each again with the gold ring (the "+")
k = 0
def golden(fn, swaps):
    # the same builder with some of its colours gold (the module's colour names, swapped for the call; main, 29 Nov: the
    # ring alone gets lost at a shop tile's size, so the item itself carries gold parts)
    def run(m, M):
        old = {n: getattr(HI, n) for n in swaps}
        for n in swaps: setattr(HI, n, GOLD)
        try: fn(m, M)
        finally:
            for n, v in old.items(): setattr(HI, n, v)
    return run
PLUS = {'medkit': golden(HI.medkit, ('RUBBER', 'STEEL')),            # the bumper band and the clasps
        'taser': golden(HI.taser, ('TYELLOW', 'STEEL')),             # the head, the panels and the prongs
        'propgun': golden(HI.propgun, ('TOYCREAM',))}                # the rings, the fin, the cradle
for plus in (False, True):
    item_icon('medkit' + ('_plus' if plus else ''), PLUS['medkit'] if plus else HI.medkit, HI.T_MEDKIT, plus, k, 3.3, 0.75); k += 1
    item_icon('taser' + ('_plus' if plus else ''), PLUS['taser'] if plus else HI.taser, HI.T_TASER, plus, k, 2.8, 0.35); k += 1
    item_icon('propgun' + ('_plus' if plus else ''), PLUS['propgun'] if plus else HI.propgun, HI.T_PROP, plus, k, 3.2, 0.45); k += 1
hand_icon('push', lambda m, x: hand_open(Tr(x, 0, 0)), k, 3.1, h=-0.15); k += 1
hand_icon('superpush', lambda m, x: (hand_open(Tr(x - 0.8, 0, 0) @ Ry(D(10)), flip=-1.0), hand_open(Tr(x + 0.8, 0.12, 0.2) @ Ry(D(-10)), flip=1.0)), k, 4.3, h=-0.1); k += 1
hand_icon('punch', lambda m, x: hand_fist(Tr(x, 0, 0) @ Ry(D(-30)) @ Rx(D(-10))), k, 2.6, cp_off=(1.4, 0.9, 6.5), h=-0.05); k += 1
K.flush()
build_hands()
# the "+" items' gold reads as metal (the kit's materials are named model#__kind_hex)
for mt in bpy.data.materials:
    if mt.name.endswith('_' + GOLD) and mt.use_nodes:
        b = mt.node_tree.nodes.get('Principled BSDF')
        if b: b.inputs['Metallic'].default_value = 0.85; b.inputs['Roughness'].default_value = 0.32

# ---------------------------------------------------------------- render: a dark world, a soft key, a cool rim
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = 64
try: sc.cycles.use_denoising = True
except Exception: pass
sc.render.resolution_x = sc.render.resolution_y = 512
sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.file_format = 'PNG'
w = bpy.data.worlds.new('w'); w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.045, 0.048, 0.056, 1)
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.0
sc.world = w
cam_data = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cam_data); sc.collection.objects.link(cam); sc.camera = cam
def light(name, kind, energy, col, size=None):
    L = bpy.data.lights.new(name, kind); L.energy = energy; L.color = col
    if size is not None: L.size = size
    o = bpy.data.objects.new(name, L); sc.collection.objects.link(o)
    return o
key = light('key', 'AREA', 900, (1.0, 0.95, 0.88), 5.0)
rim = light('rim', 'AREA', 500, (0.75, 0.85, 1.0), 3.0)
fill = light('fill', 'AREA', 220, (1.0, 1.0, 1.0), 6.0)
os.makedirs(OUT, exist_ok=True)
def aim(o, at):
    o.rotation_euler = (at - o.location).to_track_quat('-Z', 'Y').to_euler()
cam_data.type = 'ORTHO'
for (name, cp, tp, size) in ICONS:
    c = (K.P @ Vector((cp[0], cp[1], cp[2], 1))).xyz; t = (K.P @ Vector((tp[0], tp[1], tp[2], 1))).xyz
    cam.location = c; aim(cam, t); cam_data.ortho_scale = size
    key.location = (K.P @ Vector((tp[0] - 4, tp[1] + 6, tp[2] + 5, 1))).xyz; aim(key, t)
    rim.location = (K.P @ Vector((tp[0] + 5, tp[1] + 3, tp[2] - 4, 1))).xyz; aim(rim, t)
    fill.location = (K.P @ Vector((tp[0] + 3, tp[1] + 1, tp[2] + 7, 1))).xyz; aim(fill, t)
    sc.render.filepath = os.path.join(OUT, 'hunt_icon_%s.png' % name)
    bpy.ops.render.render(write_still=True)
    print('RENDERED', sc.render.filepath)
