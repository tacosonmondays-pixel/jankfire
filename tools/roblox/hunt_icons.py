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

# ---------------------------------------------------------------- hands (chunky, the house's soft skin tone)
def palm(model, M, flip=1.0):
    # an open palm facing +z (the camera), fingers up (+y), thumb out to the side (flip: which side)
    K.B(model, SKIN, -0.55, -0.6, -0.18, 0.55, 0.45, 0.18, bev=0.16, M=M)              # the palm
    for k, (x, h) in enumerate(((-0.41, 0.62), (-0.14, 0.74), (0.14, 0.7), (0.41, 0.56))):
        K.B(model, SKIN, x - 0.12, 0.42, -0.14, x + 0.12, 0.42 + h, 0.14, bev=0.11, M=M)  # four fingers
    Mt = M @ Tr(flip * 0.58, -0.18, 0.0) @ K.Rz(D(-flip * 38)) if hasattr(K, 'Rz') else M @ Tr(flip * 0.58, -0.18, 0.0)
    K.B(model, SKIN, -0.13, -0.05, -0.14, 0.13, 0.55, 0.14, bev=0.11, M=Mt)            # the thumb
    K.B(model, SKIN2, -0.42, -1.25, -0.16, 0.42, -0.55, 0.16, bev=0.14, M=M)            # the wrist

def fist(model, M):
    # a fist punching toward the camera (+z): the knuckles forward, the thumb across the front
    K.B(model, SKIN, -0.6, -0.5, -0.45, 0.6, 0.5, 0.35, bev=0.2, M=M)                   # the back of the hand
    for k, x in enumerate((-0.42, -0.14, 0.14, 0.42)):
        K.B(model, SKIN, x - 0.14, -0.05, 0.25, x + 0.14, 0.5, 0.6, bev=0.12, M=M)      # the knuckles' row
        K.B(model, SKIN2, x - 0.13, -0.5, 0.25, x + 0.13, -0.05, 0.55, bev=0.11, M=M)   # the curled fingers
    K.B(model, SKIN, -0.62, -0.42, 0.45, 0.1, -0.16, 0.72, bev=0.12, M=M)               # the thumb across
    K.B(model, SKIN2, -0.45, -0.45, -1.3, 0.45, 0.4, -0.4, bev=0.14, M=M)               # the wrist, back into the frame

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
for plus in (False, True):
    item_icon('medkit' + ('_plus' if plus else ''), HI.medkit, HI.T_MEDKIT, plus, k, 3.3, 0.75); k += 1
    item_icon('taser' + ('_plus' if plus else ''), HI.taser, HI.T_TASER, plus, k, 2.8, 0.35); k += 1
    item_icon('propgun' + ('_plus' if plus else ''), HI.propgun, HI.T_PROP, plus, k, 3.2, 0.45); k += 1
hand_icon('push', lambda m, x: palm(m, Tr(x, 0, 0)), k, 3.2); k += 1
hand_icon('superpush', lambda m, x: (palm(m, Tr(x - 0.75, 0, 0) @ Ry(D(8)), flip=-1.0), palm(m, Tr(x + 0.75, 0.15, 0.2) @ Ry(D(-8)), flip=1.0)), k, 4.4); k += 1
hand_icon('punch', lambda m, x: fist(m, Tr(x, 0, 0) @ Ry(D(-28)) @ Rx(D(-8))), k, 2.7, cp_off=(1.6, 1.0, 6.5), h=-0.25); k += 1
K.flush()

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
