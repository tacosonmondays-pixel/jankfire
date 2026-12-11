# THE DEEP SPACE FINISHER'S SHIP (10 Dec 2026; the owner's storyboard for the Deep Space bundle; the owner on the A8 grey
# sheet: "Keep it"). Our own design: a hooked hull ending in a heavy muzzle with one deep socket (the black-hole core),
# a fat round-section halo band leaned with the nose (the bundle's halo), jaws top and bottom that open before it fires,
# a raked one-seat canopy on the spine, one tapered body with two flared trumpet bells, thick swept blades.
#   blender -b --factory-startup -P tools/roblox/deepspace_ship.py -- <out dir>
# Writes <out>/deepspace_ship.glb (pieces: ds_hull, ds_halo, ds_jawU, ds_jawL, ds_core, ds_lip, ds_canopy, ds_bells,
# ds_blades, ds_pylon; the jaws closed, the rest pose) and <out>/deepspace_ship.json (the jaw hinges, the muzzle, the
# seat, the halo centre and axis, in the ship's own studs, Roblox axes after the upload's turn). Paint is applied in
# Studio from the bundle's wrap pictures (SurfaceAppearance on the UV'd pieces); the plumes and glows are particles.
# Blender axes while building: x forward (nose), y left, z up; 1 unit = 1 stud. Sketches and rounds: side-session notes
# space-finisher/ (A1-A8 sheets, critics), ship_paint.py there for the look.
import bpy, bmesh, sys, os, math, json
from mathutils import Vector, Matrix

for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene
TAKES = {}


def _fin(o, take, bev=0.0, segs=3, smooth=True, angle=40):
    if bev > 0:
        m = o.modifiers.new('bev', 'BEVEL'); m.width = bev; m.segments = segs; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(angle)
    for p in o.data.polygons: p.use_smooth = smooth
    TAKES.setdefault(take, []).append(o)
    return o


def rbox(take, size, loc, bev=0.6, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=[math.radians(a) for a in rot])
    o = bpy.context.active_object; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    return _fin(o, take, min(bev, min(size) * 0.45))


def sph(take, r, loc, scl=(1, 1, 1), rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=32, ring_count=16, rotation=[math.radians(a) for a in rot])
    o = bpy.context.active_object; o.scale = scl
    bpy.ops.object.transform_apply(scale=True)
    return _fin(o, take)


def cone(take, r1, r2, length, loc, rot=(0, 90, 0), bev=0.3, verts=32):
    bpy.ops.mesh.primitive_cone_add(radius1=r1, radius2=r2, depth=length, location=loc, rotation=[math.radians(a) for a in rot], vertices=verts)
    return _fin(bpy.context.active_object, take, bev)


def torus(take, R, r, loc, rot=(0, 90, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=[math.radians(a) for a in rot], major_segments=56, minor_segments=16)
    return _fin(bpy.context.active_object, take)


def slab(take, pts, z0, z1, M=Matrix.Identity(4), bev=0.35):
    """a 2D outline [(x, y), ...] (counter-clockwise, seen from +z) extruded from z0 to z1, then placed by M"""
    me = bpy.data.meshes.new('slab'); bm = bmesh.new()
    lo = [bm.verts.new((x, y, z0)) for x, y in pts]; hi = [bm.verts.new((x, y, z1)) for x, y in pts]
    n = len(pts)
    bm.faces.new(list(reversed(lo))); bm.faces.new(hi)
    for k in range(n): bm.faces.new((lo[k], lo[(k + 1) % n], hi[(k + 1) % n], hi[k]))
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('slab', me); sc.collection.objects.link(o); o.matrix_world = M
    return _fin(o, take, bev, angle=30, smooth=False)


def hull_loft(take, sections, bev=0.0):
    """a hull lofted through rounded-rectangle sections [(x, half-width, z-bottom, z-top, round), ...] (nose last)"""
    me = bpy.data.meshes.new('hull'); bm = bmesh.new()
    rings = []
    N = 28
    for (x, hw, zb, zt, rr) in sections:
        cz = (zb + zt) / 2; hh = (zt - zb) / 2
        ring = []
        for k in range(N):
            a = 2 * math.pi * k / N
            # a superellipse: rr = 2 round, higher = boxier
            c, s = math.cos(a), math.sin(a)
            y = hw * math.copysign(abs(c) ** (2 / rr), c)
            z = cz + hh * math.copysign(abs(s) ** (2 / rr), s)
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for k in range(N):
            a, b = rings[i][k], rings[i][(k + 1) % N]; c, d = rings[i + 1][(k + 1) % N], rings[i + 1][k]
            bm.faces.new((a, b, c, d))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('hull', me); sc.collection.objects.link(o)
    return _fin(o, take, bev)


def horn(t, pts, r0, r1, N=18):
    """a round-section horn along a polyline pts (root first), its radius tapering r0 -> r1, capped"""
    me = bpy.data.meshes.new('horn'); bm = bmesh.new()
    P = [Vector(p) for p in pts]; rings = []
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        a = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((0, 1, 0))
        u = d.cross(a).normalized(); v = d.cross(u).normalized()
        r = r0 + (r1 - r0) * i / (len(P) - 1)
        rings.append([bm.verts.new(p + (u * math.cos(2 * math.pi * k / N) + v * math.sin(2 * math.pi * k / N)) * r) for k in range(N)])
    for i in range(len(rings) - 1):
        for k in range(N):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % N], rings[i + 1][(k + 1) % N], rings[i + 1][k]))
    bm.faces.new(list(reversed(rings[0]))); tip = bm.verts.new(P[-1] + (P[-1] - P[-2]).normalized() * r1 * 1.2)
    for k in range(N): bm.faces.new((rings[-1][k], rings[-1][(k + 1) % N], tip))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('horn', me); sc.collection.objects.link(o)
    return _fin(o, t)


BAND_EXP = 0.5


def band(t, R, th, depth, loc, lean=0.0, N=64):
    """a halo band: a rounded-rectangle section (th radial x depth axial) swept round an axis along x, leaned lean deg"""
    prof = []
    for k in range(12):
        a = 2 * math.pi * k / 12
        c, s_ = math.cos(a), math.sin(a)
        prof.append((th / 2 * math.copysign(abs(c) ** BAND_EXP, c), depth / 2 * math.copysign(abs(s_) ** BAND_EXP, s_)))
    me = bpy.data.meshes.new('band'); bm = bmesh.new(); rings = []
    for i in range(N):
        a = 2 * math.pi * i / N
        rings.append([bm.verts.new((ax, (R + rr) * math.cos(a), (R + rr) * math.sin(a))) for (rr, ax) in prof])
    for i in range(N):
        for k in range(12):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % 12], rings[(i + 1) % N][(k + 1) % 12], rings[(i + 1) % N][k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('band', me); sc.collection.objects.link(o)
    o.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(math.radians(-lean), 4, 'Y')
    return _fin(o, t)


def bell(t, r0, r1, length, loc):
    cone(t, r0, r1, length, loc, bev=0.3)
    torus(t, r1 - 0.25, 0.55, (loc[0] - length / 2, loc[1], loc[2]))  # (the rounded lip)


def trumpet(t, r0, r1, length, loc, lip=0.7, N=40):
    """a solid flared bell along -x from loc: a lathe whose radius flares r0 -> r1 with a thick rounded lip"""
    prof = []
    for k in range(13):
        u = k / 12.0
        prof.append((loc[0] - length * u, r0 + (r1 - r0) * u ** 2.2))
    prof.append((loc[0] - length - lip * 0.4, r1 + lip * 0.5)); prof.append((loc[0] - length - lip, r1 - lip * 0.2))
    prof.append((loc[0] - length - lip * 0.6, r1 - lip * 1.6)); prof.append((loc[0] - length * 0.3, r0 * 0.4))
    me = bpy.data.meshes.new('trumpet'); bm = bmesh.new(); rings = []
    for (x, r) in prof:
        rings.append([bm.verts.new((x, loc[1] + r * math.cos(2 * math.pi * k / N), loc[2] + r * math.sin(2 * math.pi * k / N))) for k in range(N)])
    for i in range(len(rings) - 1):
        for k in range(N):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % N], rings[i + 1][(k + 1) % N], rings[i + 1][k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('trumpet', me); sc.collection.objects.link(o)
    return _fin(o, t)


def side_slab(t, pts, y0, y1, bev=0.5):
    """an outline in the side plane [(x, z), ...] extruded across y0..y1"""
    me = bpy.data.meshes.new('ss'); bm = bmesh.new()
    a = [bm.verts.new((x, y0, z)) for x, z in pts]; b = [bm.verts.new((x, y1, z)) for x, z in pts]
    n = len(pts)
    bm.faces.new(a); bm.faces.new(b[::-1])
    for k in range(n): bm.faces.new((a[k], b[k], b[(k + 1) % n], a[(k + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('ss', me); sc.collection.objects.link(o)
    return _fin(o, t, bev, angle=30, smooth=False)


def build(t, ringR=10.0, th=1.5, depth=6.4, lean=-32, ring_x=4.6, open_=1.0, cant=25, bell_r=5.0):
    global BAND_EXP
    BAND_EXP = 0.85                                                   # (round section: edge-on a rounded lozenge)
    hull_loft(t, [(-13.0, 3.6, 3.4, 8.8, 2.6), (-9.0, 5.2, 2.2, 10.4, 2.8), (-3.0, 5.9, 1.2, 11.2, 2.8), (2.0, 5.5, 1.4, 11.0, 2.7),
                  (6.5, 4.8, 1.4, 10.2, 2.6), (9.8, 4.5, 0.6, 9.2, 2.5), (12.4, 4.4, -1.0, 7.8, 2.4), (14.6, 4.4, -2.8, 5.8, 2.3),
                  (16.0, 4.4, -3.8, 4.6, 2.4)])
    # a bigger mouth: the muzzle face, one wide deep socket, the core in it
    sph(t, 1.0, (16.2, 0, 0.4), (1.7, 4.5, 4.6))
    sph(t, 1.0, (17.6, 0, 0.4), (2.2, 2.7, 2.7))
    torus(t, 3.4, 0.7, (17.7, 0, 0.4))
    # the cockpit, aft of the halo on the spine: a raked canopy breaking the top line
    side_slab(t, [(2.6, 11.0), (0.6, 12.8), (-3.6, 13.6), (-6.2, 12.6), (-6.4, 10.8)], -2.4, 2.4, bev=0.7)
    # THE HALO: a fat round-section band leaned with the hooked nose; one belly pylon
    band(t, ringR, th, depth, (ring_x, 0, 5.6), lean=lean)
    rbox(t, (4.0, 3.0, ringR - 4.0), (ring_x - 0.8, 0, 5.6 - (ringR + 4.0) / 2 + 1.6), bev=1.2)
    # the jaws, top and bottom, their roots fused into the mouth's rim (fillet balls), as thick as the rim, round tips
    for sgn in (1, -1):
        root = (16.4, 0.0, 0.4 + sgn * 3.9)
        sph(t, 2.4, root)
        pts_ = []
        for k in range(11):
            u = k / 10.0
            x = root[0] + 9.0 * u
            if open_ > 0.3:
                z = root[2] + sgn * (3.6 * math.sin(math.pi * u * 0.8) * open_) - sgn * 4.6 * u ** 1.6
            else:
                z = root[2] - sgn * 3.6 * u ** 1.2
            pts_.append((x, 0.0, z))
        horn(t, pts_, 2.3, 1.15)
        sph(t, 1.2, pts_[-1])                                         # (the rounded tip)
    for yy in (3.0, -3.0):
        trumpet(t, 2.6, bell_r, 4.6, (-12.4, yy, 6.0))
    # the blades: 2-3x thicker, rounded, canted down so they show under the hull in profile
    for s_ in (1, -1):
        pts2 = [(-12.0, 0), (1.0, 0), (-8.0, 7.0), (-13.0, 7.0)]
        pts2 = [(x, s_ * y) for x, y in pts2]
        if s_ < 0: pts2 = list(reversed(pts2))
        M = Matrix.Translation((0, s_ * 5.0, 5.0)) @ Matrix.Rotation(math.radians(-s_ * cant), 4, 'X')
        slab(t, pts2, -1.3, 1.3, M, bev=1.2)




ARGS_ = sys.argv[sys.argv.index('--') + 1:]
OUTD = ARGS_[0]; os.makedirs(OUTD, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rbxglb
build('S', open_=0.0)
ROLE = ['hull', 'muzzle', 'core', 'lip', 'canopy', 'halo', 'pylon', 'jawroot', 'jaw', 'jawtip', 'jawroot', 'jaw', 'jawtip',
        'bell', 'bell', 'blade', 'blade']
GROUP = {'hull': 'ds_hull', 'muzzle': 'ds_hull', 'core': 'ds_core', 'lip': 'ds_lip', 'canopy': 'ds_canopy', 'halo': 'ds_halo',
         'pylon': 'ds_pylon', 'bell': 'ds_bells', 'blade': 'ds_blades'}
objs = TAKES['S']
groups = {}
jaw_i = 0
for o, role in zip(objs, ROLE):
    if role in ('jawroot', 'jaw', 'jawtip'):
        g = 'ds_jawU' if jaw_i < 3 else 'ds_jawL'; jaw_i += 1
    else:
        g = GROUP[role]
    groups.setdefault(g, []).append(o)
bpy.ops.object.select_all(action='DESELECT')
final = []
for g, obs in groups.items():
    for o in obs:
        bpy.context.view_layer.objects.active = o
        for m in list(o.modifiers):
            with bpy.context.temp_override(object=o, active_object=o):
                bpy.ops.object.modifier_apply(modifier=m.name)
    if len(obs) > 1:
        with bpy.context.temp_override(active_object=obs[0], selected_editable_objects=obs, selected_objects=obs):
            bpy.ops.object.join()
    o = obs[0]; o.name = g; o.data.name = g
    # UVs: a box projection in studs (the wrap pictures tile across the ship): each face on its dominant axis
    bm_ = bmesh.new(); bm_.from_mesh(o.data); uvl = bm_.loops.layers.uv.verify(); mw = o.matrix_world
    for fc in bm_.faces:
        nrm = (mw.to_3x3() @ fc.normal); ax = max(range(3), key=lambda i: abs(nrm[i]))
        for lp in fc.loops:
            w_ = mw @ lp.vert.co
            u, v = [w_[i] for i in range(3) if i != ax]
            lp[uvl].uv = (u / 8.0, v / 8.0)
    bm_.to_mesh(o.data); bm_.free()
    mat = bpy.data.materials.new(g); o.data.materials.clear(); o.data.materials.append(mat)
    final.append(o)
# the hinges and marks, measured in the build's Blender frame, given in Roblox axes: turn_for_roblox turns the kit half
# way round its up axis before export, and an upload arrives as file (-x, y, -z), so a Blender point (x, y, z) lands at
# Roblox (x, z, -y) (nose toward Roblox +x, up +y)
def rb(p): return [round(p[0], 3), round(p[2], 3), round(-p[1], 3)]
info = {'units': 'studs, Roblox axes, the ship model\'s own frame (nose +x, up +y)',
        'jawU_hinge': rb((16.4, 0, 0.4 + 3.9)), 'jawL_hinge': rb((16.4, 0, 0.4 - 3.9)), 'jaw_axis': [0, 0, 1], 'jaw_open_deg': 34,
        'muzzle': rb((18.6, 0, 0.4)), 'core': rb((17.6, 0, 0.4)), 'halo_centre': rb((4.6, 0, 5.6)), 'halo_lean_deg': 32,
        'seat': rb((-1.8, 0, 11.4)), 'bells': [rb((-17.0, 3.0, 6.0)), rb((-17.0, -3.0, 6.0))], 'nose': [1, 0, 0]}
json.dump(info, open(os.path.join(OUTD, 'deepspace_ship.json'), 'w'), indent=1)
for o in list(bpy.data.objects):
    if o not in final: bpy.data.objects.remove(o, do_unlink=True)
rbxglb.turn_for_roblox()
out = os.path.join(OUTD, 'deepspace_ship.glb')
print('WROTE', out, rbxglb.export_glb(out))
