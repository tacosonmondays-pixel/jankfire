# The side-by-side sheet for the no-primitives Hat Trick (tools/roblox/gun_noprim.py) against the live one
# (gun_set.py BUILD['burst']): each in three views, the loadout's three-quarter, in hand (the game's viewmodel pose,
# as gun_preview.py), and flat from the left (the side the player sees). Panels only; noprim_compose.py lays them out.
#   blender -b --factory-startup -P tools/roblox/noprim_sheet.py -- <out_dir> [--hold 1.25] [--fov 70]
#   -> <out_dir>/{live,np}_{q,hand,side}.png
import bpy, sys, os, math, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Matrix, Vector, Euler
import gunkit

argv = sys.argv[sys.argv.index('--') + 1:]
out_dir = argv[0]; rest = argv[1:]
W, H = 900, 560; fov = 70.0; hold = 1.25
if '--hold' in rest: hold = float(rest[rest.index('--hold') + 1])
if '--fov' in rest: fov = float(rest[rest.index('--fov') + 1])
os.makedirs(out_dir, exist_ok=True)


def vm_pose(wid):
    here = os.path.dirname(os.path.abspath(__file__))
    src = open(os.path.join(here, '..', '..', 'roblox', 'src', 'shared', 'Weapons.luau'), encoding='utf8').read()
    for m in re.finditer(r'\n\t(\w+) = \{\n\t\tid = "(\w+)"(.*?)\n\t\},', src, re.S):
        if m.group(2) != wid: continue
        v = re.search(r'vm = \{ p = Vector3\.new\(([^)]*)\) \* S, r = Vector3\.new\(([^)]*)\), s = ([\d.]+)', m.group(3))
        if v: return [float(x) for x in v.group(1).split(',')], [float(x) for x in v.group(2).split(',')], float(v.group(3))
    return [0.2, -0.2, -0.38], [0, 0.04, 0], 0.7


C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


def hold_matrix(wid):
    p, r, s = vm_pose(wid)
    rot = Matrix.Rotation(r[0], 4, 'X') @ Matrix.Rotation(r[1], 4, 'Y') @ Matrix.Rotation(r[2], 4, 'Z')
    return C @ (Matrix.Translation(Vector(p)) @ rot @ Matrix.Scale(s * hold, 4)) @ C.inverted()


def reset(w=W, h=H):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 32; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.film_transparent = True
    sc.view_settings.view_transform = 'Standard'
    wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True
    wd.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.78, 0.85, 1)
    wd.node_tree.nodes['Background'].inputs[1].default_value = 0.55
    return sc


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


def render(path, crop=False):
    r = bpy.context.scene.render
    r.filepath = path
    if crop:
        r.resolution_x, r.resolution_y = round(W / 0.58), round(H / 0.66)
        r.use_border = True; r.use_crop_to_border = True
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0.42, 1.0, 0.0, 0.66
    bpy.ops.render.render(write_still=True)


def shoot(tag, build, side_len):
    g = build()
    lo, hi = g.bounds()
    cz, cy = (lo[2] + hi[2]) / 2, (lo[1] + hi[1]) / 2
    L = hi[2] - lo[2]
    sc = reset(); g.to_scene(); sun(sc, Euler((math.radians(50), 0, math.radians(-40))), 3.0)
    mid = gunkit.P(0, cy, cz)
    camera(sc, mid + Vector((-0.75 * L, 0.80 * L, 0.42 * L)), mid, fov_y=42)
    render(os.path.join(out_dir, tag + '_q.png'))
    sc = reset(); g.to_scene(at=hold_matrix('burst')); sun(sc, Euler((math.radians(35), 0, math.radians(20))), 3.0)
    camera(sc, Vector((0, 0, 0)), Vector((0, 1, 0)), fov_y=fov)
    render(os.path.join(out_dir, tag + '_hand.png'), crop=True)
    # flat from the left, the same scale for both guns (side_len metres across), centred on the grip
    sc = reset(); g.to_scene(); sun(sc, Euler((math.radians(60), 0, math.radians(-90))), 3.0)
    camera(sc, gunkit.P(-3, -0.03, -0.18), gunkit.P(0, -0.03, -0.18), ortho=side_len)
    render(os.path.join(out_dir, tag + '_side.png'))
    print('SHOT', tag, 'tris', g.tris(), 'pieces', len(g.pieces), 'bounds', lo, hi)


import gun_set, gun_noprim
shoot('live', gun_set.BUILD['burst'], 1.45)
shoot('np', gun_noprim.burst, 1.45)
