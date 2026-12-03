# The ring hubs' gym and lounge props rebuilt as one-piece models (3 Dec 2026, the prop audit: the owner, "can they be one
# piece? it looks ugly when you can tell they're like 3 different pieces"). Replaces rotunda_props.py's weakest models
# by name (critic before: duckTrophy 4, planter 4, tyres 4, coffeetable 5, bench 5, punchbag 5). Same footprints, the
# same frame (structkit: z up, the front faces -Y, the floor z 0) and the same colour keys, so B.put's colour maps (the
# duck's METAL b0b4ba painted gold / silver / bronze) still work. Adds rk_benchLong, 7.4 long, drawn natively for the
# Grand, whose warp stretched the 4.6 bench 1.6 times along its length (the owner's no-squash rule).
#   run: blender -b --factory-startup -P tools/roblox/ring_props.py -- <out_dir>   (writes rk_props.glb)
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Matrix, Vector
from structkit import *
import fusekit as F
from hotel_props import _frond, _tube

SLATE, SLATE2, DARK, CREAM, CREAM2 = '68707c', '5a616d', '4c535e', 'c4bfb5', 'b3aea4'
WOOD, WOOD2, LEAF, LEAF2, LEAF3, SOIL = 'a48f6c', '8c7758', '7f8f70', '6e7f62', '8e9c7c', '5e5650'
LEAF3B = '75876a'   # (critic r2: LEAF3 looked pale and see-through on the cards)
BAG, BAND, TYRE, HUB, IRON = '7e4a46', 'c4bfb5', '565b63', '8e939a', '5a616d'
METAL = 'b0b4ba'

def planter():
    """rk_planter, 3.4 x 3.4, about 4.7 tall: one pot (the body and its foot joined), soil under the rim, a bush of
    leaf cards arching out of it (the owner's foliage rule)"""
    F.fuse('plastic', CREAM, [F.box(-1.7, -1.7, 0.0, 1.7, 1.7, 2.25)],                    # (critic r2: no stepped foot)
           cuts=[F.box(-1.35, -1.35, 2.05, 1.35, 1.35, 3.0)], bevel=0.2, segs=3)
    F.emit_all('plastic', SOIL, [F.box(-1.36, -1.36, 1.95, 1.36, 1.36, 2.1)])
    fr = []                                                                                # (critic r2: fuller, wider cards in two layers)
    for i in range(14):                                                                    # the outer layer, low and spreading
        yaw = i * 2 * math.pi / 14 + (0.22 if i % 2 else 0.0)
        r0 = 1.0
        fr.append((i, _frond(Vector((r0 * math.cos(yaw) * 0.9, r0 * math.sin(yaw) * 0.9, 2.05)), yaw, 1.3 + (i % 3) * 0.2, 0.55, droop=0.75, lift=1.1)))
    for i in range(12):                                                                    # the middle layer
        yaw = i * 2 * math.pi / 12 + 0.12
        fr.append((20 + i, _frond(Vector((0.5 * math.cos(yaw), 0.5 * math.sin(yaw), 2.05)), yaw, 1.7 + (i % 2) * 0.25, 0.52, droop=0.5, lift=1.6)))
    for i in range(6):                                                                     # an upright heart
        yaw = i * 2 * math.pi / 6 + 0.4
        fr.append((40 + i, _frond(Vector((0, 0, 2.05)), yaw, 2.0, 0.46, droop=0.3, lift=2.2)))
    F.emit_all('plastic', LEAF, [f for i, f in fr if i % 3 == 0])
    F.emit_all('plastic', LEAF2, [f for i, f in fr if i % 3 == 1])
    F.emit_all('plastic', LEAF3B, [f for i, f in fr if i % 3 == 2])

def _ring_solid(R, prof, segs=40, M=Matrix.Identity(4)):
    """a closed ring: the 2D section prof [(dr, z), ...] (a closed loop, counter-clockwise) swept round the z axis at
    radius R"""
    bm = bmesh.new()
    rings = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        c, s = math.cos(a), math.sin(a)
        rings.append([bm.verts.new(((R + dr) * c, (R + dr) * s, z)) for (dr, z) in prof])
    n = len(prof)
    for i in range(segs):
        a_, b_ = rings[i], rings[(i + 1) % segs]
        for k in range(n):
            bm.faces.new((a_[k], b_[k], b_[(k + 1) % n], a_[(k + 1) % n]))
    return F.bm_solid(bm, M)

def tyres():
    """rk_tyres, two training tyres stacked, 4.2 across, 2.3 tall: real tyres (a rounded section with a tread of
    blocks), the holes open"""
    sec = [(-0.52, -0.38), (-0.36, -0.53), (0.36, -0.53), (0.52, -0.38), (0.52, 0.38), (0.36, 0.53), (-0.36, 0.53), (-0.52, 0.38)]
    for i, z in enumerate((0.55, 1.68)):
        M = Matrix.Translation((0.12 * i, -0.08 * i, z)) @ Matrix.Rotation(math.radians(7.5 * i), 4, 'Z')   # (half a tread out of step)
        parts = [_ring_solid(1.55, sec, segs=40, M=M)]
        for k in range(24):                                                               # the tread blocks
            a = 2 * math.pi * k / 24
            Mk = M @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((2.08, 0, 0))
            parts.append(F.box(-0.06, -0.16, -0.32, 0.12, 0.16, 0.32, M=Mk, bevel=0.05, segs=2))
        F.fuse('plastic', TYRE, parts, mode='before')

def coffeetable():
    """rk_coffeetable, 4.6 x 2.6, 1.7 tall: one timber body, the top on two slab legs with the shelf through them"""
    F.fuse('plastic', WOOD, [F.box(-2.3, -1.3, 1.25, 2.3, 1.3, 1.7, bevel=0.14), F.box(-1.95, -1.05, 0.0, -1.35, 1.05, 1.3, bevel=0.08),
                             F.box(1.35, -1.05, 0.0, 1.95, 1.05, 1.3, bevel=0.08),
                             F.box(-1.4, -1.0, 0.34, 1.4, 1.0, 0.5, bevel=0.03, segs=2)], mode='before')   # (critic r2: a real flat shelf board)

def _frustum(x, y, z0, bw, bd, tw, td, h):
    """a tapered post: bw x bd at the floor, tw x td at the top, h tall, its foot's middle at (x, y, z0)"""
    bm = bmesh.new()
    lo = [bm.verts.new((x + sx * bw / 2, y + sy * bd / 2, z0)) for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    hi = [bm.verts.new((x + sx * tw / 2, y + sy * td / 2, z0 + h)) for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    bm.faces.new(list(reversed(lo))); bm.faces.new(hi)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    return F.bm_solid(bm, bevel=0.1, segs=3)                 # (critic r3: rounded like the rest of the kit)

def _bench(L):
    hw = L / 2
    legs = [-hw + 0.7, hw - 0.7] + ([0.0] if L > 6 else [])
    fr = [F.box(-hw + 0.2, -0.55, 1.18, hw - 0.2, 0.55, 1.4)]                                 # the board
    for x in legs:                                                                         # a tapered post, wide at the floor: one piece
        fr.append(_frustum(x, 0.0, 0.0, 0.9, 1.4, 0.5, 1.0, 1.3))                          # (critic r2: no stepped foot)
    F.fuse('plastic', SLATE, fr, bevel=0.08, segs=3)
    F.fuse('plastic', BAG, [F.box(-hw, -0.75, 1.36, hw, 0.75, 1.88)], bevel=0.2, segs=3)      # the pad, sat on the board

def bench(): _bench(4.6)
def benchLong(): _bench(7.4)

def punchbag():
    """rk_punchbag, 3.2 across, 7.4 tall: the weighted base and the bag joined by a thick neck as one body; two straps"""
    F.fuse('plastic', DARK, [F.lathe_solid([(0.0, 0.0), (1.6, 0.0), (1.6, 0.3), (1.2, 0.62), (0.75, 0.75), (0.62, 1.7), (0.0, 1.7)], segs=40)], bevel=0.06, segs=2, angle=40)
    F.fuse('plastic', BAG, [F.lathe_solid([(0.0, 1.5), (0.75, 1.52), (1.02, 1.75), (1.12, 2.15), (1.12, 6.3), (1.09, 6.52), (1.02, 6.7), (0.9, 6.84), (0.72, 6.94), (0.48, 7.0), (0.24, 7.03), (0.0, 7.04)], segs=40)], bevel=0.0)
    F.emit_all('plastic', BAND, [_ring_solid(1.12, [(-0.02, -0.18), (0.06, -0.18), (0.06, 0.18), (-0.02, 0.18)], segs=40, M=Matrix.Translation((0, 0, z))) for z in (2.6, 5.7)])
    # (critic r4: no cap; the bag's own leather dome is its top, one piece)

def _meta_mesh(elems, res=0.02):
    """a metaball blob (one smooth body: the parts blend into each other) baked to a closed mesh"""
    mb = bpy.data.metaballs.new('m'); mb.resolution = res; mb.render_resolution = res; mb.threshold = 0.3
    ob = bpy.data.objects.new('m', mb); bpy.context.scene.collection.objects.link(ob)
    for (kind, co, r, size) in elems:
        e = mb.elements.new(type=kind); e.co = co; e.radius = r
        if size: e.size_x, e.size_y, e.size_z = size
        e.stiffness = 2.0
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob, do_unlink=True); bpy.data.metaballs.remove(mb)
    # (critic r2: the voxel ripple read as melted) smooth it, then thin it to a few thousand triangles
    ob2 = bpy.data.objects.new('m2', me); bpy.context.scene.collection.objects.link(ob2)
    sm = ob2.modifiers.new('s', 'SMOOTH'); sm.factor = 0.8; sm.iterations = 24
    de = ob2.modifiers.new('d', 'DECIMATE'); de.ratio = 0.11
    dg = bpy.context.evaluated_depsgraph_get()
    me2 = bpy.data.meshes.new_from_object(ob2.evaluated_get(dg))
    bpy.data.objects.remove(ob2, do_unlink=True); bpy.data.meshes.remove(me)
    bm = bmesh.new(); bm.from_mesh(me2); bpy.data.meshes.remove(me2)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    return F.bm_solid(bm)

def duckTrophy():
    """rk_duckTrophy, 1.3 across, 2.4 tall: a slate plinth with a blank plate, the foot, stem and dish in METAL, and
    ONE duck body (metaballs: the head, tail and wings blend into it) with its beak, all in METAL (painted per copy)"""
    F.fuse('plastic', DARK, [F.box(-0.65, -0.65, 0.0, 0.65, 0.65, 0.5)], bevel=0.14, segs=3)
    F.fuse('plastic', CREAM2, [F.box(-0.36, -0.7, 0.14, 0.36, -0.62, 0.38)], bevel=0.03, segs=2)
    # (critic r3: a rubber duck's side profile, the wings shallow raised panels, a smaller beak, no saucer under it)
    # (a metaball's surface sits well inside its radius at this threshold: the radii are ~1.4x the shape wanted)
    duck = _meta_mesh([('ELLIPSOID', (0.0, 0.08, 1.42), 0.74, (0.9, 1.25, 0.72)),           # the body
                       ('BALL', (0.0, -0.2, 1.74), 0.4, None),                                # the neck
                       ('BALL', (0.0, -0.32, 2.0), 0.52, None),                               # the head
                       ('ELLIPSOID', (0.0, 0.6, 1.62), 0.38, (0.7, 0.9, 1.0))])               # the tail
    F.emit_all('plastic', METAL, [duck])
    def egg(c, s, rx=0.0):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=1.0)
        bmesh.ops.scale(bm, vec=s, verts=bm.verts)
        return F.bm_solid(bm, Matrix.Translation(c) @ Matrix.Rotation(rx, 4, 'X'))
    F.emit_all('plastic', METAL, [egg((0.29, 0.16, 1.44), (0.1, 0.3, 0.16), math.radians(-14)),   # the wings, low panels on the sides
                                  egg((-0.29, 0.16, 1.44), (0.1, 0.3, 0.16), math.radians(-14)),
                                  egg((0.0, -0.74, 1.92), (0.19, 0.17, 0.07))])                   # the beak (60% of round 3's)
    F.emit_all('plastic', METAL, [F.lathe_solid([(0.0, 0.5), (0.5, 0.5), (0.47, 0.6), (0.26, 0.68), (0.18, 0.8), (0.2, 0.94), (0.3, 1.06), (0.0, 1.16)], segs=40)])   # the stem, flaring into the duck (no dish)

def lockers():
    """rk_lockers (batch 3; critic 7: the top cap overhung a little), 6.4 x 2.0 x 7.9: ONE slate carcass, its kick
    recessed and its crown moulding run within the body's width (no overhang); three cream doors set into recesses, each
    with three vent slots let in and a bar pull"""
    body = [F.box(-3.2, -1.0, 0.0, 3.2, 1.0, 7.6),
            F.prism_x([(-1.0, 7.6), (-1.0, 7.66), (-1.12, 7.72), (-1.12, 7.9), (1.0, 7.9), (1.0, 7.6)], -3.2, 3.2)]   # the crown, front only
    cuts = [F.box(-3.4, -1.3, -1.0, 3.4, -0.85, 0.55)]                                          # the kick
    doors = []
    for i in range(3):
        x = -2.1 + 2.1 * i
        cuts.append(F.box(x - 0.92, -1.3, 0.75, x + 0.92, -0.88, 7.3))
        doors.append(x)
    F.carve('plastic', SLATE, body, cuts, bevel=0.14, segs=3, cut_bevel=0.03)
    for x in doors:
        door = F.box(x - 0.86, -0.97, 0.8, x + 0.86, -0.88, 7.25)
        vents = [F.box(x - 0.5, -1.2, 5.9 + 0.32 * k - 0.07, x + 0.5, -0.93, 5.9 + 0.32 * k + 0.07) for k in range(3)]
        F.carve('plastic', CREAM, [door], vents, bevel=0.04, segs=2, cut_bevel=0.015)
        F.emit_all('plastic', DARK, [F.box(x - 0.48, -0.95, 5.9 + 0.32 * k - 0.05, x + 0.48, -0.9, 5.9 + 0.32 * k + 0.05, bevel=0.01, segs=1) for k in range(3)])
        F.emit_all('plastic', SLATE2, [F.box(x + 0.52, -1.16, 3.45, x + 0.68, -0.9, 4.35, bevel=0.06, segs=2)])

def _dumbbell(x, y, z, r, L=1.1):
    """one dumbbell lying along x: two chamfered heads and the grip, one turned body (IRON), the grip's knurled sleeve"""
    h = L / 2
    prof = [(0.0, -h), (r * 0.78, -h), (r, -h + 0.06), (r, -h + 0.2), (r * 0.78, -h + 0.26), (0.13, -h + 0.26),
            (0.11, -h + 0.32), (0.11, h - 0.32), (0.13, h - 0.26), (r * 0.78, h - 0.26), (r, h - 0.2), (r, h - 0.06),
            (r * 0.78, h), (0.0, h)]
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    F.emit_all('plastic', IRON, [F.lathe_solid(prof, segs=28, M=M)])
    F.emit_all('plastic', HUB, [F.cyl(0.125, -h + 0.36, h - 0.36, segs=16, M=M)])

def dumbbells():
    """rk_dumbbells (batch 3; critic 6: blobby end frames; r1: doorstop wedges, plates through the rails), 4.8 x 1.8 x
    2.6: the rack one rounded slate body (two A-frame ends, two U-channel trays stepped, the back one higher), three
    pairs of chamfered dumbbells resting on the trays' lips (their plates hang into the channel, clear of its floor)"""
    fr = []
    for sx in (-1, 1):
        x0, x1 = (1.9, 2.4) if sx > 0 else (-2.4, -1.9)
        fr.append(F.prism_x([(-0.9, 0.0), (0.9, 0.0), (0.9, 0.12), (0.7, 1.95), (-0.7, 1.95), (-0.9, 0.12)], x0, x1))
    trays = ((-0.38, 1.3), (0.34, 1.65))
    for (y, z) in trays:                                                         # U channels: lips at y +-0.26, floor 0.2 down
        fr.append(F.prism_x([(y - 0.33, z - 0.32), (y + 0.33, z - 0.32), (y + 0.33, z), (y + 0.26, z), (y + 0.26, z - 0.2),
                             (y - 0.26, z - 0.2), (y - 0.26, z), (y - 0.33, z)], -2.0, 2.0))
    F.fuse('plastic', SLATE, fr, bevel=0.14, segs=3, angle=40)
    for i in range(3):
        x = -1.35 + 1.35 * i
        r = 0.32 + 0.04 * i
        for (y, z) in trays:
            _dumbbell(x, y, z + math.sqrt(r * r - 0.26 * 0.26) + 0.02, r)

BUILDS = (('rk_planter', planter), ('rk_tyres', tyres), ('rk_coffeetable', coffeetable), ('rk_bench', bench),
          ('rk_benchLong', benchLong), ('rk_punchbag', punchbag), ('rk_duckTrophy', duckTrophy), ('rk_lockers', lockers),
          ('rk_dumbbells', dumbbells))

if __name__ == '__main__':
    reset()
    for name, fn in BUILDS:
        fn(); keep(name)
    export_all('rk_props.glb')
