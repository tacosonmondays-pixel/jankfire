# Deep Space finisher ship, WARSHIP round 1 (the owner, 10 Dec, on the detailed A8: "Make it more ship like, It doesnt
# look like a proper ship, I want it to look like an actual like space war ship! I want it to look epic").
# Four hard-surface warship takes, each keeping the finisher's parts: the black-hole core in a bow that opens to fire
# (two hinged prongs/mandibles), the gold accelerator ring, a bridge with the cockpit (the boarding shot), big engines.
#   W1 Cleaver  - a dagger hull whose bow splits into armoured upper/lower mandibles round the core; the ring a collar
#   W2 Lancer   - a heavy armoured aft body, a long cannon spine through three accelerator rings, swept wings
#   W3 Twinhull - two armoured hulls whose prongs close round the core; the ring stands between them as a gate
#   W4 Warbird  - a cranked flying-wing warship with a beaked bow and the ring round its neck
#   blender -b --factory-startup -P warship_takes.py -- <out dir> [samples]
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index('--') + 1:]
OUT = ARGS[0]; os.makedirs(OUT, exist_ok=True)
SAMPLES = int(ARGS[1]) if len(ARGS) > 1 else 16
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene
TAKES = {}
ROLE = {}          # object name -> role (hull, ring, core, canopy, jawU, jawL, engine, ...)
I4 = Matrix.Identity(4)


def T(x, y, z): return Matrix.Translation((x, y, z))
def Rx(d): return Matrix.Rotation(math.radians(d), 4, 'X')
def Ry(d): return Matrix.Rotation(math.radians(d), 4, 'Y')
def Rz(d): return Matrix.Rotation(math.radians(d), 4, 'Z')


def hs(o, t, role='hull', bev=0.22, segs=2, angle=32):
    """hard-surface finish: angle-limited chamfers, smooth shading, weighted normals (crisp edges, clean faces)"""
    if bev > 0:
        m = o.modifiers.new('bev', 'BEVEL'); m.width = bev; m.segments = segs; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(angle)
    for p in o.data.polygons: p.use_smooth = True
    w = o.modifiers.new('wn', 'WEIGHTED_NORMAL'); w.keep_sharp = True; w.weight = 100
    TAKES.setdefault(t, []).append(o); ROLE[o.name] = role
    return o


def obj(me, M, name='p'):
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.matrix_world = M; return o


def sec(hw, zb, zt, ridge=0.0, keel=0.0, ch=0.3, flare=1.0, yc=0.0):
    """a warship cross-section (y, z): flat-topped with a dorsal ridge and a keel, chamfered shoulders, the lower half
    narrowed by flare"""
    h = zt - zb; lo = hw * flare
    P = [(0, zt + ridge), (-hw * (1 - ch), zt), (-hw, zt - h * ch), (-lo, zb + h * ch), (-lo * (1 - ch), zb), (0, zb - keel),
         (lo * (1 - ch), zb), (lo, zb + h * ch), (hw, zt - h * ch), (hw * (1 - ch), zt)]
    return [(y + yc, z) for (y, z) in P]


def flipz(P): return [(y, -z) for (y, z) in P]


def loft(t, secs, M=I4, role='hull', bev=0.22, sub=0, panel=None):
    """loft through sections [(x, [(y, z)...])]; sub = interpolated rings between them; panel = (border, height): each
    big side face becomes a raised armour plate (inset with a border, lifted by height)"""
    if sub:
        S = []
        for (xa, pa), (xb, pb) in zip(secs, secs[1:]):
            for k in range(sub + 1):
                u = k / (sub + 1)
                S.append((xa + (xb - xa) * u, [(ya + (yb - ya) * u, za + (zb - za) * u) for (ya, za), (yb, zb) in zip(pa, pb)]))
        S.append(secs[-1]); secs = S
    me = bpy.data.meshes.new('loft'); bm = bmesh.new()
    tl = bm.faces.layers.float.new('tone')          # (made before any face: a new layer invalidates held faces)
    rings = [[bm.verts.new((x, y, z)) for (y, z) in pts] for x, pts in secs]
    n = len(secs[0][1])
    for a, b in zip(rings, rings[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(rings[0]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if panel:
        big = [f for f in bm.faces if len(f.verts) == 4 and min(e.calc_length() for e in f.edges) > panel[0] * 3.2]
        bmesh.ops.inset_individual(bm, faces=big, thickness=panel[0], depth=panel[1], use_even_offset=True)
        bev = min(bev, 0.1)
        rnd = random.Random(len(bpy.data.meshes))
        for f in bm.faces: f[tl] = 0.0                  # seams
        for f in big: f[tl] = rnd.uniform(0.25, 1.0)    # plates
    else:
        for f in bm.faces: f[tl] = 0.5
    bm.to_mesh(me); bm.free()
    return hs(obj(me, M), t, role, bev)


def plate(t, pts, thick, M=I4, role='hull', bev=0.18, taper=1.0):
    """a 2D outline [(u, v)] extruded +-thick/2 along local z (top face scaled about its centroid by taper), placed by M"""
    me = bpy.data.meshes.new('plate'); bm = bmesh.new()
    cu = sum(p[0] for p in pts) / len(pts); cv = sum(p[1] for p in pts) / len(pts)
    lo = [bm.verts.new((u, v, -thick / 2)) for u, v in pts]
    hi = [bm.verts.new((cu + (u - cu) * taper, cv + (v - cv) * taper, thick / 2)) for u, v in pts]
    n = len(pts); bm.faces.new(lo); bm.faces.new(hi)
    for k in range(n): bm.faces.new((lo[k], lo[(k + 1) % n], hi[(k + 1) % n], hi[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    return hs(obj(me, M), t, role, bev)


def fin(t, pts_xz, thick, y, cant=0.0, M=I4, role='hull', bev=0.15):
    """a vertical plate: outline in (x, z), standing at y, canted about x by cant degrees"""
    return plate(t, pts_xz, thick, M @ T(0, y, 0) @ Rx(cant) @ Rx(90), role, bev, taper=0.7)


def lathe(t, prof, M=I4, N=48, role='hull', bev=0.12):
    """revolve a closed profile [(dx, r)] round the local x axis"""
    me = bpy.data.meshes.new('lathe'); bm = bmesh.new(); n = len(prof)
    R_ = []
    for k in range(N):
        a = 2 * math.pi * k / N
        R_.append([bm.verts.new((dx, r * math.cos(a), r * math.sin(a))) for (dx, r) in prof])
    for k in range(N):
        A, B = R_[k], R_[(k + 1) % N]
        for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    return hs(obj(me, M), t, role, bev)


def box(t, size, M=I4, role='hull', bev=0.12):
    sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
    return plate(t, [(-sx, -sy), (sx, -sy), (sx, sy), (-sx, sy)], size[2], M, role, bev)


def cyl(t, r, L, M=I4, role='hull', N=16, bev=0.05):
    """a cylinder along local x from 0 to L"""
    return lathe(t, [(0, r * 0.001), (0, r), (L, r), (L, r * 0.001)], M, N, role, bev)


def ring(t, R0, R1, d, M=I4, role='ring', ch=0.35):
    """an angular band: a chamfered rectangle section from radius R0 to R1, x from -d to d"""
    c = min(R1 - R0, 2 * d) * ch
    prof = [(-d, R0 + c), (-d + c, R0), (d - c, R0), (d, R0 + c), (d, R1 - c), (d - c, R1), (-d + c, R1), (-d, R1 - c)]
    return lathe(t, prof, M, 72, role, 0.08)


def nozzle(t, r0, r1, L, M=I4, role='engine'):
    """an engine bell pointing -x from the local origin: a flared shell with a thick lip and an inner cone"""
    prof = [(0.4, r0 * 0.95), (-L, r1), (-L - 0.3, r1 * 0.97), (-L - 0.3, r1 * 0.86), (-0.2, r0 * 0.72), (0.4, r0 * 0.72)]
    lathe(t, prof, M, 40, role, 0.06)
    lathe(t, [(-0.2, 0.01), (-0.2, r0 * 0.6), (-L * 0.55, r0 * 0.2), (-L * 0.55, 0.01)], M, 24, 'engine_core', 0.02)
    ring(t, r0 * 0.98, r0 * 1.18, 0.5, M @ T(0.3, 0, 0), 'hull')


def turret(t, M, s=1.0):
    """a twin-gun turret: an octagonal base, a chamfered wedge housing, two barrels with muzzle collars"""
    lathe(t, [(0, 0.01), (0, 1.7 * s), (0.25 * s, 1.75 * s), (0.6 * s, 1.5 * s), (0.6 * s, 0.01)], M @ Ry(-90), 8, 'hull', 0.05)
    loft(t, [(-1.4 * s, sec(1.2 * s, 0.6 * s, 1.5 * s, 0.15 * s, 0, 0.35, 1.0)), (0.5 * s, sec(1.25 * s, 0.6 * s, 1.75 * s, 0.2 * s, 0, 0.35, 1.0)),
             (1.5 * s, sec(0.9 * s, 0.6 * s, 1.3 * s, 0.1 * s, 0, 0.35, 1.0))], M, 'hull', 0.08)
    for yy in (-0.5 * s, 0.5 * s):
        cyl(t, 0.2 * s, 3.4 * s, M @ T(1.2 * s, yy, 1.05 * s), 'hull', 12, 0.02)
        cyl(t, 0.3 * s, 0.6 * s, M @ T(4.2 * s, yy, 1.05 * s), 'hull', 12, 0.03)


def greebles(t, rect, z, n, seed, M=I4, hmax=0.9):
    """small machined blocks on a flat deck rect (x0, x1, y0, y1) at height z"""
    rnd = random.Random(seed)
    for _ in range(n):
        sx, sy, sz = rnd.uniform(0.6, 2.2), rnd.uniform(0.5, 1.6), rnd.uniform(0.25, hmax)
        x = rnd.uniform(rect[0] + sx / 2, rect[1] - sx / 2); y = rnd.uniform(rect[2] + sy / 2, rect[3] - sy / 2)
        box(t, (sx, sy, sz), M @ T(x, y, z + sz / 2), 'hull', 0.06)


def core(t, M, r=3.0):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=48, ring_count=24)
    o = bpy.context.active_object; o.matrix_world = M
    for p in o.data.polygons: p.use_smooth = True
    TAKES.setdefault(t, []).append(o); ROLE[o.name] = 'core'; return o


def jaw(t, secs, hinge, open_deg, up, M):
    """a hinged prong/mandible: lofted, opened by rotating about y through the hinge (x, z)"""
    hx, hz = hinge
    Mo = M @ T(hx, 0, hz) @ Ry(-open_deg * up) @ T(-hx, 0, -hz)
    return loft(t, secs, Mo, 'jawU' if up > 0 else 'jawL', 0.2)


def yaw_jaw(t, secs, hinge, open_deg, side, M):
    """a prong opening sideways (about z through the hinge (x, y))"""
    hx, hy = hinge
    Mo = M @ T(hx, hy, 0) @ Rz(open_deg * side) @ T(-hx, -hy, 0)
    return loft(t, secs, Mo, 'jawU' if side > 0 else 'jawL', 0.2)


def canopy(t, secs, M):
    return loft(t, secs, M, 'canopy', 0.15)




def side_y(hw, zb, zt, ch, flare, z):
    """the flank's y at height z on a sec() section (between its widest upper and lower points)"""
    h = zt - zb; za, ya = zt - h * ch, hw; zb_, yb = zb + h * ch, hw * flare
    if z >= za: return ya
    if z <= zb_: return yb
    return ya + (yb - ya) * (za - z) / (za - zb_)


def windows(t, x0, x1, n, y, z, M=I4, w=0.9, h=0.45, side=1):
    for k in range(n):
        x = x0 + (x1 - x0) * k / max(1, n - 1)
        box(t, (w, 0.3, h), M @ T(x, side * (y + 0.05), z), 'window', 0.0)


def pd_row(t, x0, x1, n, y, z, M=I4, s=0.5, flip=False):
    for k in range(n):
        x = x0 + (x1 - x0) * k / max(1, n - 1)
        turret(t, M @ T(x, y, z) @ (Rx(180) if flip else I4), s)


def heavy_turret(t, M, s=1.0):
    """a heavy triple turret: a stepped round base, an armoured housing with a raked face, three barrels"""
    lathe(t, [(0, 0.01), (0, 2.3 * s), (0.4 * s, 2.4 * s), (0.7 * s, 2.0 * s), (0.7 * s, 0.01)], M @ Ry(-90), 12, 'hull', 0.05)
    loft(t, [(-2.2 * s, sec(1.9 * s, 0.6 * s, 1.9 * s, 0.25 * s, 0, 0.3, 1.0)), (0.8 * s, sec(2.0 * s, 0.6 * s, 2.3 * s, 0.3 * s, 0, 0.3, 1.0)),
             (2.2 * s, sec(1.6 * s, 0.6 * s, 1.5 * s, 0.15 * s, 0, 0.3, 1.0))], M, 'hull', 0.08)
    for yy in (-0.8 * s, 0.0, 0.8 * s):
        cyl(t, 0.24 * s, 5.0 * s, M @ T(1.8 * s, yy, 1.2 * s), 'hull', 12, 0.02)
        cyl(t, 0.34 * s, 0.7 * s, M @ T(6.4 * s, yy, 1.2 * s), 'hull', 12, 0.03)


def hangar(t, x0, x1, z0, z1, y, M=I4, side=1):
    """a dark hangar mouth with an armoured frame on a flank"""
    box(t, (x1 - x0, 0.4, z1 - z0), M @ T((x0 + x1) / 2, side * (y + 0.1), (z0 + z1) / 2), 'window', 0.0)
    for (cx, cz, sx, sz) in (((x0 + x1) / 2, z1 + 0.35, x1 - x0 + 1.4, 0.7), ((x0 + x1) / 2, z0 - 0.35, x1 - x0 + 1.4, 0.7),
                             (x0 - 0.35, (z0 + z1) / 2, 0.7, z1 - z0), (x1 + 0.35, (z0 + z1) / 2, 0.7, z1 - z0)):
        box(t, (sx, 0.8, sz), M @ T(cx, side * (y + 0.3), cz), 'hull', 0.08)


def radiators(t, x0, x1, n, y, z, M=I4, L=6.0, H=0.25, side=1):
    """a row of thin heat-sink blades sticking out of a flank"""
    for k in range(n):
        x = x0 + (x1 - x0) * k / max(1, n - 1)
        box(t, (0.35, L, H * 8), M @ T(x, side * (y + L / 2), z), 'hull', 0.04)


def figure(t, M):
    """a 5.5-stud person for scale"""
    box(t, (1.0, 2.0, 2.0), M @ T(0, 0, 1.0), 'figure', 0.1); box(t, (1.0, 2.0, 2.0), M @ T(0, 0, 3.0), 'figure', 0.1)
    box(t, (1.1, 1.1, 1.1), M @ T(0, 0, 4.6), 'figure', 0.2)


def hullrows(H, yc=0.0): return [(r[0], sec(r[1], r[2], r[3], r[4], r[5], r[6], r[7], yc)) for r in H]


def at(H, x):
    if x <= H[0][0]: return H[0]
    for a, b in zip(H, H[1:]):
        if a[0] <= x <= b[0]:
            u = (x - a[0]) / (b[0] - a[0]); return tuple(a[i] + (b[i] - a[i]) * u for i in range(8))
    return H[-1]


def flank(H, x, z): r = at(H, x); return side_y(r[1], r[2], r[3], r[6], r[7], z)
def topz(H, x): r = at(H, x); return r[3]


def multi_box(t, items, role):
    """many small boxes [(size, matrix)] as one mesh"""
    me = bpy.data.meshes.new('mb'); bm = bmesh.new()
    for (sx, sy, sz), Mx in items:
        V = [bm.verts.new(Mx @ Vector((x * sx / 2, y * sy / 2, z * sz / 2))) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): bm.faces.new([V[i] for i in f])
    bm.to_mesh(me); bm.free()
    return hs(obj(me, I4), t, role, 0)


def winrow(t, M, H, x0, x1, z, yc=0.0, step=1.5, sides=(1, -1)):
    n = int((x1 - x0) / step) + 1; items = []
    for s in sides:
        for k in range(n):
            x = x0 + k * step
            items.append(((0.75, 0.3, 0.38), M @ T(x, yc + s * (flank(H, x, z) + 0.3), z)))
    multi_box(t, items, 'window')


def belt(t, M, H, z, yc=0.0, sides=(1, -1)):
    for s in sides:
        loft(t, [(r[0], sec(0.42, z - 0.55, z + 0.55, 0, 0, 0.4, 1.0, yc + s * (flank(H, r[0], z) + 0.12))) for r in H], M, 'hull', 0.08)


def barbette(t, M, x, y, z0, z1, r):
    lathe(t, [(0, 0.01), (0, r), (z1 - z0, r), (z1 - z0, 0.01)], M @ T(x, y, z0) @ Ry(-90), 24, 'hull', 0.08)


def bridge(t, M, xb, z0, hw=3.0, wing=4.5):
    """a command tower standing on z0 with its front at xb: the tower, an overhanging bridge with a lit window band,
    bridge wings, a mast with a yard and aerials"""
    loft(t, [(xb - 10, sec(hw * 0.9, z0, z0 + 4.4, .2, 0, .3, 1.15)), (xb - 4, sec(hw, z0, z0 + 5.0, .2, 0, .3, 1.15)),
             (xb - 0.6, sec(hw * 0.8, z0, z0 + 4.4, .1, 0, .3, 1.15))], M)
    zb = z0 + 4.2
    loft(t, [(xb - 8, sec(hw * 1.4, zb, zb + 2.0, .2, 0, .3, .9)), (xb - 2.2, sec(hw * 1.8, zb - .2, zb + 2.8, .3, 0, .3, .85)),
             (xb + 0.2, sec(hw * 1.55, zb + .4, zb + 2.0, .1, 0, .35, .8))], M)
    box(t, (0.3, hw * 2.6, 0.55), M @ T(xb + 0.3, 0, zb + 1.2), 'window', 0)
    for s in (1, -1):
        plate(t, [(xb - 5.2, s * hw * 1.6), (xb - 2.0, s * hw * 1.6), (xb - 2.8, s * (hw * 1.6 + wing)), (xb - 4.8, s * (hw * 1.6 + wing))], 0.8,
              M @ T(0, 0, zb + 1.2), 'hull', 0.1)
    fin(t, [(xb - 9, zb + 2.0), (xb - 4, zb + 2.4), (xb - 6, zb + 8.0), (xb - 7.5, zb + 8.3)], 0.6, 0, 0, M)
    for yy in (-0.7, 0.7): cyl(t, 0.07, 4.0, M @ T(xb - 6.6, yy, zb + 7.6) @ Ry(-90), 'hull', 8, 0)
    plate(t, [(xb - 7.6, -3.0), (xb - 6.4, -3.0), (xb - 6.4, 3.0), (xb - 7.6, 3.0)], 0.3, M @ T(0, 0, zb + 6.0), 'hull', 0.05)


def prow_jaws(t, M, x0, x1, hw, ztop, gap, open_, xcore):
    """the split prow: an upper and a lower armoured jaw that together make a pointed bow; the cavity between them holds
    the core; hinged at x0"""
    L = x1 - x0
    U = [(x0, sec(hw, 0.2, ztop * 0.8, 0.6, 0, .3, .9)),
         (x0 + L * 0.22, sec(hw * 1.02, gap * 0.85, ztop, 0.8, 0, .3, .9)),
         (xcore, sec(hw * 0.86, gap, ztop * 0.95, 0.6, 0, .3, .9)),
         (x0 + L * 0.72, sec(hw * 0.55, gap * 0.7, ztop * 0.7, 0.4, 0, .3, .9)),
         (x0 + L * 0.92, sec(hw * 0.22, 0.6, ztop * 0.32, 0.15, 0, .3, .9)),
         (x1, sec(hw * 0.06, 0.3, 0.8, 0.03, 0, .3, 1.0))]
    jaw(t, U, (x0, 0.2), open_, 1, M)
    jaw(t, [(x, flipz(p)) for x, p in U], (x0, -0.2), open_, -1, M)


def render_takes(BUILDS, GAP=150, shots=True):
    OPEN = float(os.environ.get('WAR_OPEN', '0'))
    for k, (t, f) in enumerate(BUILDS): f(t, T(k * GAP, 0, 0), OPEN)
    global cam, cam_d
    def emis(name, col, s=1.0):
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
        for n in list(nt.nodes): nt.nodes.remove(n)
        e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = col + (1,); e.inputs['Strength'].default_value = s
        o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); return m
    
    
    def pbr(name, col, rough=0.5, metal=0.0):
        m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
        p.inputs['Base Color'].default_value = col + (1,); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
        return m
    
    
    BLACK = emis('black', (0, 0, 0))
    MAT = {'hull': pbr('grey', (0.42, 0.44, 0.5), 0.5), 'ring': pbr('ringgrey', (0.72, 0.62, 0.42), 0.35, 0.6), 'canopy': pbr('glass', (0.05, 0.06, 0.08), 0.15),
           'core': BLACK, 'engine': pbr('dark', (0.2, 0.21, 0.25), 0.45), 'engine_core': emis('glow', (0.62, 0.42, 1.0), 6.0),
           'window': emis('win', (1.0, 0.78, 0.5), 5.0), 'figure': pbr('fig', (0.9, 0.4, 0.1)),
           'dark': pbr('recess', (0.03, 0.03, 0.04), 0.7), 'trim': pbr('trimgrey', (0.72, 0.62, 0.42), 0.35, 0.6)}
    ALL = [o for v in TAKES.values() for o in v]
    sc.render.engine = 'CYCLES'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
    sc.view_settings.view_transform = 'AgX'
    w = bpy.data.worlds.new('w'); w.use_nodes = True; sc.world = w; bg = w.node_tree.nodes['Background']
    cam_d = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cam_d); sc.collection.objects.link(cam); sc.camera = cam
    sc.render.image_settings.file_format = 'PNG'
    
    
    def shoot(path, loc, look, ortho=None, res=(2000, 520), lens=50):
        cam.location = loc; cam.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        cam_d.type = 'ORTHO' if ortho else 'PERSP'
        if ortho: cam_d.ortho_scale = ortho
        cam_d.lens = lens; cam_d.clip_end = 3000
        sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = path
        bpy.ops.render.render(write_still=True); print('RENDERED', path)
    
    
    for o in ALL: o.data.materials.clear(); o.data.materials.append(BLACK)
    bg.inputs['Color'].default_value = (1, 1, 1, 1)
    sc.view_settings.view_transform = 'Standard'
    cx = 1.5 * GAP
    shoot(os.path.join(OUT, 'sil_side.png'), (cx, -500, 0), (cx, 0, 0), ortho=4 * GAP, res=(2400, 420))
    shoot(os.path.join(OUT, 'sil_top.png'), (cx, 0, 500), (cx, 0.001, 0), ortho=4 * GAP, res=(2400, 640))
    sc.view_settings.view_transform = 'AgX'
    for o in ALL:
        r = ROLE.get(o.name, 'hull'); r = 'hull' if r in ('jawU', 'jawL') else r
        o.data.materials.clear(); o.data.materials.append(MAT.get(r, MAT['hull']))
    bg.inputs['Color'].default_value = (0.012, 0.014, 0.028, 1)
    for nm, en, rot, col in (('key', 4.0, (40, -20, 35), (1, 0.97, 0.92)), ('rim', 3.0, (-60, 10, 150), (0.7, 0.75, 1.0)), ('fill', 0.6, (70, 30, -150), (0.8, 0.8, 1.0))):
        L = bpy.data.lights.new(nm, 'SUN'); L.energy = en; L.color = col; lo = bpy.data.objects.new(nm, L); sc.collection.objects.link(lo)
        lo.rotation_euler = [math.radians(a) for a in rot]
    for k, (t, _) in enumerate(BUILDS):
        for tt, _ in BUILDS:
            for o in TAKES[tt]: o.hide_render = (tt != t)
        x = k * GAP
        shoot(os.path.join(OUT, 'q_%s.png' % t), (x + 82, -88, 42), (x + 2, 0, 0), res=(1100, 700), lens=35)
        shoot(os.path.join(OUT, 'h_%s.png' % t), (x + 78, -50, -16), (x - 4, 0, 5), res=(1100, 700), lens=26)
        shoot(os.path.join(OUT, 'r_%s.png' % t), (x - 86, 66, 34), (x - 4, 0, 0), res=(1100, 700), lens=35)
    
    print('WARSHIPS DONE')
