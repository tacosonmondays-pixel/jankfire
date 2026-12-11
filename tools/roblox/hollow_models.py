# HOLLOWFRAME's machines in Blender (owner, 11 Dec 2026: "Let's build these in blender, have agents critique them
# based off gundam and super mecha champions designs. If we can't get solid mechs we'll pause this project").
# Original designs: the genre's language (layered armour over a visible frame, real joints, a strong chest and
# shoulder read, a clear silhouette), never a named machine's features. Docs: roblox/docs/HOLLOWFRAME.md sections 2-3.
#
# Every part is built in its SEGMENT's own space, Roblox axes (x right, y up, z back, the front at -z), with the
# registry's mounts and sockets (roblox/src/shared/HollowParts.luau) so the meshes drop onto the rig as they are.
# Arms and legs are drawn as the RIGHT side; the left is the mirror (as HollowRig does). Materials are named by paint
# channel so the game repaints them (primary, secondary, frame, accent, emissive).
# Armour is LOFTED: chamfered (octagon) sections stacked along an axis, keel-front lofts for the V chest and shins,
# plates laid on those surfaces, then a one-segment bevel and weighted normals so every edge catches the light.
#   blender -b --factory-startup -P tools/roblox/hollow_models.py -- <out_dir> [sheet|sil] [build]
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = ARGS[0] if ARGS else os.path.abspath('.')
MODE = ARGS[1] if len(ARGS) > 1 else 'sheet'
BUILD = ARGS[2] if len(ARGS) > 2 else 'medium'
os.makedirs(OUT, exist_ok=True)

# the game's starter paint (shared/HollowConfig.DEFAULT_PAINT)
PAINT = {'primary': (150, 154, 158), 'secondary': (86, 90, 96), 'frame': (46, 48, 52),
         'accent': (214, 150, 52), 'emissive': (120, 220, 255)}

R2B = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))   # Roblox (x, y, z) -> Blender (x, -z, y)
MIR = Matrix.Diagonal((-1, 1, 1, 1))


def T(x, y, z): return Matrix.Translation((x, y, z))
def RX(d): return Matrix.Rotation(math.radians(d), 4, 'X')
def RY(d): return Matrix.Rotation(math.radians(d), 4, 'Y')
def RZ(d): return Matrix.Rotation(math.radians(d), 4, 'Z')


# ---------------------------------------------------------------------------------------------------- materials
def lin(c):
    def f(u):
        u /= 255.0
        return u / 12.92 if u <= 0.04045 else ((u + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), 1.0)


MATS = {}
def mat(ch):
    if ch in MATS: return MATS[ch]
    m = bpy.data.materials.new('hf__' + ('neon' if ch == 'emissive' else 'plastic') + '_' + ch)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = lin(PAINT[ch])
    b.inputs['Roughness'].default_value = 0.4 if ch != 'frame' else 0.5
    if 'Specular IOR Level' in b.inputs: b.inputs['Specular IOR Level'].default_value = 0.45
    if ch == 'emissive':
        b.inputs['Emission Color'].default_value = lin(PAINT[ch])
        b.inputs['Emission Strength'].default_value = 6.0
    MATS[ch] = m
    return m


# ---------------------------------------------------------------------------------------------------- outlines
def ol_rect(x0, x1, z0, z1, cf=0.3, cb=None):
    """a rectangle with its corners cut: cf on the z0 (front) side, cb on the z1 side. 8 points"""
    cb = cf if cb is None else cb
    return [(x0 + cf, z0), (x1 - cf, z0), (x1, z0 + cf), (x1, z1 - cb), (x1 - cb, z1), (x0 + cb, z1), (x0, z1 - cb),
            (x0, z0 + cf)]


def ol_keel(hw, z0, z1, cf=0.4, cb=0.4, keel=0.3):
    """a V-front section: the centre at z0, the front corners keel behind it, corners cut. 9 points"""
    return [(0.0, z0), (hw - cf, z0 + keel), (hw, z0 + keel + cf), (hw, z1 - cb), (hw - cb, z1), (-hw + cb, z1),
            (-hw, z1 - cb), (-hw, z0 + keel + cf), (-hw + cf, z0 + keel)]


def ol_shrink(ol, k):
    cx = sum(p[0] for p in ol) / len(ol)
    cy = sum(p[1] for p in ol) / len(ol)
    return [(cx + (p[0] - cx) * k, cy + (p[1] - cy) * k) for p in ol]


def kz(secs, x, y):
    """the front surface's z of a keel loft (secs = [(y, (hw, z0, z1, cf, cb, keel)), ...]) at (x, y)"""
    p = None
    for (ya, pa), (yb, pb) in zip(secs, secs[1:]):
        if ya <= y <= yb:
            t = (y - ya) / (yb - ya)
            p = [a + (b - a) * t for a, b in zip(pa, pb)]
            break
    if p is None: p = list(secs[0][1] if y < secs[0][0] else secs[-1][1])
    hw, z0, z1, cf, cb, keel = p
    ax = abs(x)
    if ax <= hw - cf: return z0 + keel * ax / (hw - cf)
    return z0 + keel + (ax - (hw - cf))


# ---------------------------------------------------------------------------------------------------- the kit
COLL = None
OBJS = []           # (object, segment key)


class Seg:
    """one segment's pieces, in its own space (Roblox axes)"""
    def __init__(self, key, part):
        self.key, self.part, self.obs = key, part, []
        self.M = None       # when set, every piece made is moved by it (built in a local frame)
        self.F = None       # when set, a deformation applied to every vertex after M (tapers)
        self.empty = bpy.data.objects.new('seg_' + part + '_' + key, None)
        COLL.objects.link(self.empty)

    def _ob(self, bm, ch, bev, segs=1):
        me = bpy.data.meshes.new(self.part + '_' + self.key)
        if self.M is not None: bmesh.ops.transform(bm, matrix=self.M, verts=list(bm.verts))
        if self.F is not None:
            for v in bm.verts: v.co = self.F(v.co)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons: p.use_smooth = True
        try: me.set_sharp_from_angle(angle=math.radians(30))
        except Exception: pass
        ob = bpy.data.objects.new('%s_%s__%s_%s' % (self.part, self.key, 'neon' if ch == 'emissive' else 'plastic', ch), me)
        COLL.objects.link(ob)
        ob.parent = self.empty
        me.materials.append(mat(ch))
        if ch == 'emissive':
            # glow parts light nothing around them in the renders (Neon in Roblox casts no light either)
            for a in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_volume_scatter', 'visible_shadow'):
                try: setattr(ob, a, False)
                except Exception: pass
        if bev > 0:
            m = ob.modifiers.new('bev', 'BEVEL')
            m.width, m.segments, m.limit_method = bev, segs, 'ANGLE'
            m.angle_limit = math.radians(30)
            m.harden_normals = True
        wn = ob.modifiers.new('wn', 'WEIGHTED_NORMAL')
        wn.keep_sharp = True
        self.obs.append(ob)
        OBJS.append((ob, self.key))
        return ob

    def hull(self, pts, ch='primary', bev=0.06, segs=1):
        bm = bmesh.new()
        vs = [bm.verts.new(Vector(p)) for p in pts]
        bmesh.ops.convex_hull(bm, input=vs)
        for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.5), verts=list(bm.verts), edges=list(bm.edges))
        return self._ob(bm, ch, bev, segs)

    def loft(self, secs, axis='y', ch='primary', bev=0.06, segs=1):
        """sections [(h, outline)] stacked along an axis; outlines all have the same count. 'y': (x, z); 'z': (x, y);
           'x': (z, y)"""
        def P(u, v, h):
            if axis == 'y': return Vector((u, h, v))
            if axis == 'z': return Vector((u, v, h))
            return Vector((h, v, u))
        bm = bmesh.new()
        rings = [[bm.verts.new(P(u, v, h)) for (u, v) in ol] for (h, ol) in secs]
        n = len(rings[0])
        for A, B in zip(rings, rings[1:]):
            for i in range(n):
                j = (i + 1) % n
                bm.faces.new([A[i], A[j], B[j], B[i]])
        bm.faces.new(rings[0])
        bm.faces.new(list(reversed(rings[-1])))
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.5), verts=list(bm.verts), edges=list(bm.edges))
        return self._ob(bm, ch, bev, segs)

    def kloft(self, secs, ch='primary', bev=0.07):
        return self.loft([(y, ol_keel(*p)) for (y, p) in secs], 'y', ch, bev)

    def kplate(self, secs, ol, t=0.12, e=0.2, ch='primary', bev=0.04):
        """a plate laid on a keel loft's front: ol = (x, y) points; t proud of the surface, e sunk into it"""
        pts = []
        for (x, y) in ol:
            z = kz(secs, x, y)
            pts += [(x, y, z - t), (x, y, z + e)]
        # the front sampled inside the outline too: on a bulging surface a hull of the outline alone cuts a chord
        # through the bulge and the plate sinks in the middle
        n = len(ol)
        def inside(px, py):
            c = False
            for i in range(n):
                (x1, y1), (x2, y2) = ol[i], ol[(i + 1) % n]
                if (y1 > py) != (y2 > py) and px < x1 + (py - y1) * (x2 - x1) / (y2 - y1): c = not c
            return c
        xs, ys = [p[0] for p in ol], [p[1] for p in ol]
        for i in range(1, 8):
            for j in range(1, 8):
                px = min(xs) + (max(xs) - min(xs)) * i / 8
                py = min(ys) + (max(ys) - min(ys)) * j / 8
                if inside(px, py): pts.append((px, py, kz(secs, px, py) - t))
        for (y, _) in secs:
            if min(ys) < y < max(ys):
                for px in (min(xs) + 1e-3, 0.0, max(xs) - 1e-3):
                    if inside(px, y): pts.append((px, y, kz(secs, px, y) - t))
        return self.hull(pts, ch, bev)

    def cbox(self, x0, x1, y0, y1, z0, z1, c=0.1, cv=0.2, ch='primary', bev=0.04, top=1.0):
        """a box with every edge chamfered (cv on the upright edges, c top and bottom); top scales the top face"""
        full = ol_rect(x0, x1, z0, z1, cv)
        tp = ol_shrink(full, top)
        inner = lambda ol: ol_rect(min(p[0] for p in ol) + c, max(p[0] for p in ol) - c,
                                   min(p[1] for p in ol) + c, max(p[1] for p in ol) - c, max(0.02, cv - c * 0.6))
        return self.loft([(y0, inner(full)), (y0 + c, full), (y1 - c, tp), (y1, inner(tp))], 'y', ch, bev)

    def prism(self, outline, plane, a0, a1, ch='primary', bev=0.05, segs=1):
        """an outline pushed out along an axis: 'zy' -> (z, y) along x; 'xy' -> (x, y) along z; 'xz' -> (x, z) along y"""
        def P(u, v, w):
            if plane == 'zy': return Vector((w, v, u))
            if plane == 'xy': return Vector((u, v, w))
            return Vector((u, w, v))
        bm = bmesh.new()
        n = len(outline)
        lo = [bm.verts.new(P(u, v, a0)) for (u, v) in outline]
        hi = [bm.verts.new(P(u, v, a1)) for (u, v) in outline]
        bm.faces.new(lo)
        bm.faces.new(list(reversed(hi)))
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new([lo[i], lo[j], hi[j], hi[i]])
        return self._ob(bm, ch, bev, segs)

    def plate(self, ol, o, U, V, into, t, ch='primary', bev=0.04, out=0.0, mirror=False):
        """a flat plate: outline (u, v) on the plane o + uU + vV, pushed t along `into`; out lifts it off the plane"""
        o, U, V, I = Vector(o), Vector(U).normalized(), Vector(V).normalized(), Vector(into).normalized()
        o = o - I * out
        front = [o + U * u + V * v for (u, v) in ol]
        back = [p + I * t for p in front]
        pts = front + back
        if mirror: pts = [Vector((-p.x, p.y, p.z)) for p in pts]
        bm = bmesh.new()
        n = len(ol)
        a = [bm.verts.new(p) for p in pts[:n]]
        b = [bm.verts.new(p) for p in pts[n:]]
        bm.faces.new(a)
        bm.faces.new(list(reversed(b)))
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new([a[i], a[j], b[j], b[i]])
        return self._ob(bm, ch, bev)

    def lathe(self, prof, axis='y', at=(0, 0, 0), sides=16, ch='frame', bev=0.0, closed=False, segs=1, rot=0.0):
        bm = bmesh.new()
        rings = []
        for (r, h) in prof:
            ring = []
            for i in range(sides):
                a = 2 * math.pi * i / sides + rot
                c, s = math.cos(a) * r, math.sin(a) * r
                if axis == 'y': p = (at[0] + c, at[1] + h, at[2] + s)
                elif axis == 'x': p = (at[0] + h, at[1] + c, at[2] + s)
                else: p = (at[0] + c, at[1] + s, at[2] + h)
                ring.append(bm.verts.new(Vector(p)))
            rings.append(ring)
        m = len(rings)
        for k in range(m if closed else m - 1):
            A, B = rings[k], rings[(k + 1) % m]
            for i in range(sides):
                j = (i + 1) % sides
                bm.faces.new([A[i], A[j], B[j], B[i]])
        if not closed:
            bm.faces.new(rings[0])
            bm.faces.new(list(reversed(rings[-1])))
        return self._ob(bm, ch, bev, segs)

    def cyl(self, r, h0, h1, axis='y', at=(0, 0, 0), sides=16, ch='frame', bev=0.04):
        return self.lathe([(r, h0), (r, h1)], axis, at, sides, ch, bev, rot=math.pi / sides)

    def ball(self, r, at, axis='x', sides=14, ch='frame'):
        k = [(-1.0, 0.45), (-0.8, 0.8), (-0.4, 0.98), (0.0, 1.0), (0.4, 0.98), (0.8, 0.8), (1.0, 0.45)]
        return self.lathe([(r * c, r * h) for (h, c) in k], axis, at, sides, ch, 0.0)

    def beam(self, p0, p1, w, d, ch='frame', bev=0.03, up=(0, 0, 1)):
        p0, p1 = Vector(p0), Vector(p1)
        ax = (p1 - p0).normalized()
        upv = Vector(up)
        if abs(ax.dot(upv.normalized())) > 0.95: upv = Vector((1, 0, 0))
        u = ax.cross(upv).normalized() * (w / 2)
        v = ax.cross(u).normalized() * (d / 2)
        pts = [p + su * u + sv * v for p in (p0, p1) for su in (-1, 1) for sv in (-1, 1)]
        return self.hull([tuple(p) for p in pts], ch, bev)


# ---------------------------------------------------------------------------------------------------- MEDIUM family
# the registry's numbers for each segment (mount, sockets) -- kept in step with HollowParts.luau
REG = {
    'H_M': {'Head': dict(mount=T(0, -1.2, 0.1))},
    'C_M': {'UpperTorso': dict(mount=T(0, -3.0, 0), sockets=dict(NeckSocket=T(0, 3.0, -0.2), Shoulder_R=T(4.5, 1.6, 0),
                                                                   Shoulder_L=T(-4.5, 1.6, 0), BackMount=T(0, 0.6, 2.1)))},
    'W_M': {'LowerTorso': dict(mount=T(0, 0, 0), sockets=dict(WaistSocket=T(0, 1.2, 0), Hip_R=T(1.9, -0.7, 0), Hip_L=T(-1.9, -0.7, 0)))},
    'A_M': {'UpperArm': dict(mount=T(-0.3, 1.5, 0), sockets=dict(ElbowSocket=T(0, -1.7, 0))),
            'LowerArm': dict(mount=T(0, 1.7, 0), sockets=dict(WristSocket=T(0, -1.8, 0))),
            'Hand': dict(mount=T(0, 0.8, 0), sockets=dict(WeaponMount=T(0, -0.4, -0.3) @ RX(-90)))},
    'L_M': {'UpperLeg': dict(mount=T(-0.1, 2.3, 0), sockets=dict(KneeSocket=T(0, -2.3, 0))),
            'LowerLeg': dict(mount=T(0, 2.55, 0), sockets=dict(AnkleSocket=T(0, -2.55, 0))),
            'Foot': dict(mount=T(0, 1.0, 0.4))},
    'B_M': {'Backpack': dict(mount=T(0, 0, -1.0))},
    'WP_RIFLE': {'Weapon': dict(mount=T(0, -1.1, 1.4))},
    'WP_MISSILE': {'Weapon': dict(mount=T(0, -1.9, 2.2))},
}


def head_m(g):
    # a low, wide wedge helm: a side profile lofted across (its ends cut back), the top sloping down to a brow beak
    # that overhangs a recessed dark face; an off-centre sensor cluster (one main lens, two small) on the right; a chin
    # guard jutting forward; flared cheek plates; one swept-back crest blade set to the left; a sensor box on the right
    g.cyl(0.52, -1.45, -0.05, 'y', (0, 0, 0.1), 12, 'frame')
    HM = T(0, 0.6, 0) @ Matrix.Scale(1.2, 4)
    g.M = HM
    g.F = lambda co: Vector((co.x * (1.0 - 0.22 * min(1.0, max(0.0, (co.z + 0.3) / 2.0))), co.y, co.z))
    pr = [(-1.88, 0.02), (-1.35, 0.52), (0.0, 0.98), (0.9, 0.95), (1.55, 0.25), (1.3, -0.74), (-0.2, -0.8), (-0.45, -0.2), (-1.3, -0.1)]
    g.loft([(-1.12, ol_shrink(pr, 0.8)), (-0.92, pr), (0.92, pr), (1.12, ol_shrink(pr, 0.8))], 'x', 'primary', 0.06)
    g.cbox(-0.8, 0.8, -0.78, -0.08, -1.32, -0.2, c=0.06, cv=0.16, ch='frame')
    g.lathe([(0.23, -1.36), (0.23, -1.26)], 'z', (0.36, -0.42, 0), 14, 'frame')
    g.lathe([(0.15, -1.39), (0.15, -1.34)], 'z', (0.36, -0.42, 0), 14, 'emissive')
    for (x, y) in ((0.02, -0.28), (0.02, -0.56)):
        g.lathe([(0.065, -1.37), (0.065, -1.3)], 'z', (x, y, 0), 10, 'emissive')
    g.hull([(-0.62, -0.78, -0.95), (0.62, -0.78, -0.95), (-0.45, -1.02, -1.62), (0.45, -1.02, -1.62),
            (-0.62, -0.55, -1.52), (0.62, -0.55, -1.52), (-0.55, -1.0, -0.6), (0.55, -1.0, -0.6)], 'secondary', 0.05)
    for s in (-1, 1):
        a0, a1 = sorted((s * 1.05, s * 1.3))
        g.prism([(-1.6, 0.12), (-1.05, 0.52), (0.5, 0.62), (0.92, 0.12), (0.45, -0.34), (-1.12, -0.3)], 'zy', a0, a1, 'primary', 0.04)
    g.M = HM @ T(-0.53, 0.86, 0) @ RZ(18) @ T(0.53, -0.86, 0)
    g.prism([(-1.25, 0.62), (0.2, 1.2), (1.7, 2.05), (1.95, 1.92), (0.85, 1.06), (0.4, 0.86)], 'zy', -0.69, -0.37, 'secondary', 0.03)
    g.M = HM
    g.cbox(1.24, 1.54, -0.12, 0.45, -0.42, 0.6, c=0.05, cv=0.1, ch='frame')
    g.lathe([(0.08, -0.47), (0.08, -0.41)], 'z', (1.39, 0.17, 0), 10, 'emissive')
    g.M = None
    g.F = None


CH = [(-1.95, (2.2, -1.85, 1.5, 0.55, 0.45, 0.32)), (-0.6, (2.8, -2.3, 1.95, 0.75, 0.5, 0.45)),
      (1.1, (3.6, -2.8, 2.1, 0.95, 0.55, 0.6)), (2.3, (3.65, -2.72, 2.1, 0.95, 0.55, 0.6)),
      (2.95, (3.0, -2.0, 1.85, 0.75, 0.45, 0.45))]


def core_m(g):
    # one V-tapered mass in the second colour, light armour laid over it: wide pec plates angled with the keel, a short
    # keel ridge, ONE raised central intake with louvres, two overlapping armour bands round the abdomen (the frame
    # shows only as gaps); collar wings and a gorget round the head; back plates under the pack; a lumbar plate
    g.loft([(-3.05, ol_rect(-1.45, 1.45, -1.15, 1.15, 0.35)), (-1.8, ol_rect(-1.7, 1.7, -1.3, 1.35, 0.4))], 'y', 'frame', 0.06)
    g.kloft([(-3.65, (1.85, -1.72, 1.42, 0.4, 0.42, 0.28)), (-2.75, (1.98, -1.85, 1.5, 0.42, 0.44, 0.3))], 'primary', 0.05)
    g.kloft([(-2.85, (2.08, -1.98, 1.55, 0.44, 0.46, 0.32)), (-1.85, (2.2, -2.1, 1.6, 0.46, 0.48, 0.34))], 'primary', 0.05)
    g.hull([(-1.6, -3.3, 1.45), (1.6, -3.3, 1.45), (-1.75, -1.9, 1.6), (1.75, -1.9, 1.6),
            (-1.6, -3.3, 1.8), (1.6, -3.3, 1.8), (-1.75, -1.9, 1.95), (1.75, -1.9, 1.95)], 'secondary', 0.05)
    g.kloft(CH, 'secondary', 0.08)
    for s in (-1, 1):
        f = lambda ol: [(s * x, y) for (x, y) in ol]
        g.kplate(CH, f([(0.5, 0.78), (2.45, 0.88), (2.62, 1.15), (2.62, 2.42), (2.3, 2.72), (0.5, 2.72)]), 0.26, 0.2, 'primary', 0.05)
        g.hull([(s * 1.2, 2.75, -1.75), (s * 2.6, 2.75, -1.55), (s * 1.2, 2.75, 1.4), (s * 2.6, 2.75, 1.3),
                (s * 1.22, 3.75, -1.0), (s * 2.25, 3.35, -1.0), (s * 1.22, 3.75, 1.0), (s * 2.25, 3.35, 0.95)], 'primary', 0.06)
        a0, a1 = sorted((s * 2.85, s * 3.95))
        g.cyl(0.9, a0, a1, 'x', (0, 1.6, 0), 16, 'frame')
        g.hull([(s * 0.5, 0.4, 2.05), (s * 3.0, 0.6, 1.95), (s * 0.5, 2.75, 1.85), (s * 2.9, 2.6, 1.75),
                (s * 0.5, 0.4, 2.45), (s * 3.0, 0.6, 2.3), (s * 0.5, 2.75, 2.2), (s * 2.9, 2.6, 2.1)], 'primary', 0.05)
    g.kplate(CH, [(-0.3, 0.78), (0.0, 0.62), (0.3, 0.78), (0.3, 2.95), (0.0, 2.95), (-0.3, 2.95)], 0.22, 0.2, 'primary', 0.04)
    g.kplate(CH, [(-1.3, 0.52), (0.0, 0.52), (1.3, 0.52), (1.3, 0.2), (0.85, -1.6), (0.0, -1.6), (-0.85, -1.6), (-1.3, 0.2)], 0.46, 0.2, 'primary', 0.06)
    g.kplate(CH, [(-0.95, 0.3), (0.0, 0.3), (0.95, 0.3), (0.62, -1.38), (0.0, -1.38), (-0.62, -1.38)], 0.5, 0.0, 'frame', 0.02)
    for k in range(4):
        y = -1.18 + k * 0.36
        w = 0.5 + (y + 1.38) * 0.196
        g.kplate(CH, [(-w, y), (0.0, y), (w, y), (w, y + 0.14), (0.0, y + 0.14), (-w, y + 0.14)], 0.57, -0.47, 'secondary', 0.015)
    g.hull([(-1.15, 2.7, -2.4), (1.15, 2.7, -2.4), (-1.0, 3.35, -2.05), (1.0, 3.35, -2.05),
            (-1.15, 2.7, -1.6), (1.15, 2.7, -1.6), (-1.0, 3.35, -1.65), (1.0, 3.35, -1.65)], 'primary', 0.05)
    g.cyl(0.95, 2.6, 3.2, 'y', (0, 0, -0.2), 16, 'frame')
    g.cbox(-2.4, 2.4, -1.5, 2.5, 1.85, 2.25, c=0.08, cv=0.3, ch='frame')


GD = [(-0.55, (2.55, -2.0, 1.75, 0.6, 0.6, 0.42)), (0.0, (2.68, -2.12, 1.85, 0.62, 0.62, 0.45)),
      (0.85, (2.5, -1.95, 1.7, 0.58, 0.58, 0.42))]


def waist_m(g):
    # the waist drum and a frame pelvis; ONE armoured girdle wrapping the hips (front, sides and back); a dark crotch
    # block under it; two short front tassets angled out; big side plates on chunky hip hubs; rear plates angled out
    # with a gap between them
    g.cyl(1.4, 0.5, 1.25, 'y', (0, 0, 0), 18, 'frame')
    g.loft([(-1.3, ol_rect(-1.15, 1.15, -1.0, 1.0, 0.35)), (0.6, ol_rect(-1.75, 1.75, -1.3, 1.3, 0.45))], 'y', 'frame', 0.06)
    g.kloft(GD, 'primary', 0.06)
    g.prism([(-0.72, -0.4), (0.72, -0.4), (0.56, -1.25), (0.0, -1.55), (-0.56, -1.25)], 'xy', -1.8, -0.5, 'frame', 0.06)
    for s in (-1, 1):
        a0, a1 = sorted((s * 1.3, s * 1.95))
        g.cyl(0.72, a0, a1, 'x', (0, -0.7, 0), 14, 'frame')
        m = s < 0
        U, V, I = (1, 0, 0.24), (0.1, -1, -0.24), (-0.2, 0.2, 1)
        o = (0.32, -0.35, -2.12)
        g.plate([(0, 0), (1.72, 0), (1.85, 1.25), (1.32, 1.72), (0.08, 1.58)], o, U, V, I, 0.28, 'primary', 0.05, mirror=m)
        a0, a1 = sorted((s * 2.5, s * 3.2))
        g.cyl(0.6, a0, a1, 'x', (0, -0.1, 0.05), 14, 'frame')
        U, V, I = (0, 0, 1), (0.27, -1, 0), (-1, -0.27, 0)
        o = (3.2, 0.3, -1.4)
        g.plate([(0, 0), (2.85, 0), (2.98, 1.8), (2.3, 2.6), (0.4, 2.45), (-0.15, 1.4)], o, U, V, I, 0.3, 'primary', 0.06, mirror=m)
        g.plate([(0.4, 0.35), (2.5, 0.35), (2.6, 1.6), (2.05, 2.2), (0.6, 2.1), (0.25, 1.3)], o, U, V, I, 0.1, 'primary', 0.03, out=0.1, mirror=m)
        U, V, I = (1, 0, -0.18), (0, -1, 0.3), (0, 0, -1)
        o = (0.1, -0.1, 1.95)
        g.plate([(0, 0), (2.5, 0), (2.65, 1.75), (2.05, 2.3), (0.05, 2.15)], o, U, V, I, 0.28, 'primary', 0.05, mirror=m)


def upperarm_m(g):
    # the shoulder ball under a big pauldron (its lower back corner cut away so the rifle shows): a chamfered shell,
    # a flared lower lip as a second layer, a front plate stepping out, a stepped outer plate carrying the accent
    # stripe, a top cap; a wide bicep shell with a piston behind; an elbow cap at the back; the elbow drum
    g.ball(0.85, (-0.3, 1.5, 0), 'x', 16, 'frame')
    g.loft([(0.5, ol_rect(-0.8, 2.2, -1.8, 1.5, 0.5, 0.75)), (1.0, ol_rect(-0.9, 2.3, -1.88, 1.62, 0.55, 0.72)),
            (2.6, ol_rect(-0.85, 2.05, -1.62, 1.55, 0.55, 0.6)), (3.2, ol_rect(-0.7, 1.25, -1.15, 1.1, 0.4))], 'y', 'primary', 0.05)
    g.loft([(0.32, ol_rect(-0.95, 2.48, -2.02, 1.62, 0.55, 0.8)), (0.62, ol_rect(-0.92, 2.42, -1.98, 1.6, 0.55, 0.78))], 'y', 'secondary', 0.04)
    dn = Vector((0.4, -1.6, 0)).normalized()
    inn = Vector((-1.6, -0.25, 0)).normalized()
    o = Vector((2.05 + (2.6 - 2.45) / 1.6 * 0.25, 2.45, 0))
    g.plate([(-1.25, 0), (1.1, 0), (1.3, 0.32), (1.38, 2.05), (1.0, 2.42), (-1.15, 2.45), (-1.5, 2.15), (-1.42, 0.32)],
            o, (0, 0, 1), dn, inn, 0.24, 'primary', 0.04, out=0.16)
    g.plate([(-1.05, 0.55), (0.9, 0.55), (0.9, 0.75), (-1.05, 0.75)], o, (0, 0, 1), dn, inn, 0.2, 'accent', 0.01, out=0.21)
    fv = Vector((0, -1.6, -0.26)).normalized()
    g.plate([(-0.95, 0), (0.95, 0), (0.95, 1.3), (0.62, 1.62), (-0.95, 1.62)], (0.6, 2.45, -1.645), (1, 0, 0), fv, (0, -0.16, 0.987), 0.3, 'primary', 0.04, out=0.18)
    g.loft([(3.12, ol_rect(-0.52, 1.32, -0.92, 0.92, 0.35)), (3.42, ol_rect(-0.36, 1.08, -0.66, 0.66, 0.25))], 'y', 'secondary', 0.04)
    g.cyl(0.68, -1.55, 0.5, 'y', (0.1, 0, 0), 14, 'frame')
    g.loft([(-1.15, ol_rect(-0.85, 1.15, -1.05, 1.05, 0.35)), (0.3, ol_rect(-0.92, 1.22, -1.1, 1.1, 0.37))], 'y', 'primary', 0.05)
    g.cyl(0.17, -1.35, 0.1, 'y', (0.15, 0, 1.18), 8, 'frame', 0.02)
    g.cyl(0.09, -1.75, -1.3, 'y', (0.15, 0, 1.18), 8, 'secondary', 0.0)
    g.hull([(-0.62, -1.35, 0.9), (0.92, -1.35, 0.9), (-0.55, -2.3, 0.85), (0.85, -2.3, 0.85),
            (-0.62, -1.35, 1.3), (0.92, -1.35, 1.3), (-0.5, -2.2, 1.35), (0.8, -2.2, 1.35)], 'primary', 0.05)
    g.cyl(0.66, -0.74, 0.96, 'x', (0, -1.7, 0), 16, 'frame')


def lowerarm_m(g):
    # a gauntlet: the elbow drum and guard, a forearm shell widest at the middle, a dark front guard, a stepped outer
    # plate, the wrist cuff
    g.cyl(0.6, -0.7, 0.9, 'x', (0, 1.7, 0), 14, 'frame')
    g.hull([(-0.8, 1.0, 0.55), (0.9, 1.0, 0.55), (-0.8, 1.05, 1.45), (0.9, 1.05, 1.45),
            (-0.7, 2.25, 0.5), (0.8, 2.25, 0.5), (-0.55, 1.95, 1.05), (0.65, 1.95, 1.05)], 'primary', 0.06)
    g.loft([(-1.45, ol_rect(-0.98, 1.18, -1.08, 1.08, 0.4)), (0.1, ol_rect(-1.1, 1.3, -1.2, 1.2, 0.45)),
            (1.2, ol_rect(-0.85, 1.0, -0.95, 0.95, 0.35))], 'y', 'primary', 0.07)
    g.hull([(-0.72, 0.85, -1.22), (0.9, 0.85, -1.22), (-0.78, 0.0, -1.42), (0.98, 0.0, -1.42), (-0.62, -1.35, -1.28), (0.85, -1.35, -1.28),
            (-0.72, 0.85, -0.85), (0.9, 0.85, -0.85), (-0.62, -1.35, -0.9), (0.85, -1.35, -0.9)], 'secondary', 0.05)
    g.hull([(1.46, 0.0, -0.8), (1.46, 0.0, 0.8), (1.34, -1.32, -0.72), (1.34, -1.32, 0.72),
            (1.1, 0.0, -0.8), (1.1, 0.0, 0.8), (1.0, -1.32, -0.72), (1.0, -1.32, 0.72)], 'primary', 0.04)
    g.cyl(0.84, -1.98, -1.4, 'y', (0.08, 0, 0), 16, 'frame')


def hand_m(g):
    # a fist round the weapon's grip (which runs along z through (0, -0.4)): the palm beside it with armour on the
    # back of the hand, four two-joint fingers wrapping under and round it, the thumb over the top
    g.cbox(0.22, 0.78, -0.95, 0.62, -0.66, 0.62, c=0.06, cv=0.14, ch='frame')
    g.cbox(0.74, 0.96, -0.85, 0.55, -0.6, 0.58, c=0.05, cv=0.12, ch='primary', top=0.92)
    cx, cy, R = 0.0, -0.4, 0.6
    pt = lambda a: (cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a)))
    for i in range(4):
        z = -0.5 + i * 0.31
        k, m, t = pt(-48), pt(-118), pt(-190)
        g.beam((k[0], k[1], z), (m[0], m[1], z), 0.27, 0.28, 'frame', 0.03)
        g.beam((m[0], m[1], z), (t[0], t[1], z), 0.25, 0.26, 'frame', 0.03)
    g.beam((0.5, 0.05, -0.68), (0.0, 0.25, -0.78), 0.3, 0.28, 'frame', 0.03)
    g.beam((0.0, 0.25, -0.78), (-0.42, 0.0, -0.72), 0.27, 0.26, 'frame', 0.03)


def upperleg_m(g):
    # the hip ball, the thigh drum, a chamfered thigh shell, a stepped pointed front plate, a stepped outer plate, a
    # back-of-knee guard, the knee drum
    g.ball(0.85, (-0.1, 2.3, 0), 'x', 16, 'frame')
    g.cyl(0.78, -2.0, 1.9, 'y', (0, 0, 0), 14, 'frame')
    g.loft([(-1.6, ol_rect(-1.0, 1.1, -1.2, 1.1, 0.42)), (0.2, ol_rect(-1.18, 1.32, -1.38, 1.28, 0.48)),
            (1.5, ol_rect(-1.08, 1.28, -1.28, 1.22, 0.48))], 'y', 'primary', 0.06)
    g.hull([(-0.5, 1.3, -1.46), (0.62, 1.3, -1.46), (-0.52, 0.2, -1.56), (0.64, 0.2, -1.56),
            (-0.45, -1.15, -1.42), (0.58, -1.15, -1.42), (0.06, -1.58, -1.34),
            (-0.5, 1.3, -1.1), (0.62, 1.3, -1.1), (-0.45, -1.15, -1.0), (0.58, -1.15, -1.0), (0.06, -1.58, -1.0)], 'primary', 0.04)
    g.hull([(1.48, 1.15, -0.78), (1.48, 1.15, 0.78), (1.48, -1.05, -0.7), (1.48, -1.05, 0.7),
            (1.15, 1.15, -0.78), (1.15, 1.15, 0.78), (1.08, -1.05, -0.7), (1.08, -1.05, 0.7)], 'primary', 0.04)
    g.hull([(-0.75, -1.2, 0.95), (0.85, -1.2, 0.95), (-0.65, -2.25, 0.85), (0.75, -2.25, 0.85),
            (-0.75, -1.2, 1.4), (0.85, -1.2, 1.4), (-0.6, -2.15, 1.15), (0.7, -2.15, 1.15)], 'primary', 0.05)
    g.cyl(0.76, -0.92, 0.98, 'x', (0, -2.3, 0), 16, 'frame')


SH = [(-2.75, (2.0, -2.2, 1.85, 0.55, 0.6, 0.45)), (-2.1, (1.6, -1.85, 1.55, 0.46, 0.5, 0.42)),
      (0.35, (1.25, -1.48, 1.3, 0.4, 0.44, 0.34)), (1.65, (1.02, -1.22, 1.1, 0.36, 0.4, 0.26))]


def lowerleg_m(g):
    # a pointed knee guard (lofted across, its sides cut back), a V-front shin flaring at the ankle with a dark shin
    # plate and the accent chevron, a deep calf carrying a raised thruster housing with two nozzles, a piston behind
    # the knee, a stepped outer plate, the ankle
    kn = [(-0.6, 3.2), (-1.45, 2.75), (-1.85, 1.95), (-1.62, 1.12), (-1.1, 0.98), (-0.75, 1.9)]
    g.loft([(-1.0, ol_shrink(kn, 0.8)), (-0.75, kn), (0.75, kn), (1.0, ol_shrink(kn, 0.8))], 'x', 'primary', 0.06)
    g.kloft(SH, 'primary', 0.08)
    g.kplate(SH, [(-0.82, -1.72), (0.0, -1.88), (0.82, -1.72), (0.66, 1.2), (0.0, 1.24), (-0.66, 1.2)], 0.12, 0.2, 'secondary', 0.04)
    g.loft([(-1.7, ol_rect(-0.95, 1.0, 0.9, 1.9, 0.25, 0.42)), (0.25, ol_rect(-1.05, 1.1, 0.9, 2.3, 0.25, 0.5)),
            (1.6, ol_rect(-0.85, 0.9, 0.8, 1.55, 0.2, 0.32))], 'y', 'primary', 0.07)
    g.hull([(-0.78, -0.25, 2.0), (0.83, -0.25, 2.0), (-0.78, -0.25, 2.42), (0.83, -0.25, 2.42),
            (-0.85, -2.05, 1.72), (0.9, -2.05, 1.72), (-0.85, -2.05, 2.55), (0.9, -2.05, 2.55)], 'secondary', 0.05)
    for x in (-0.4, 0.45):
        g.M = T(x, -2.0, 2.12) @ RX(-24)
        g.lathe([(0.3, 0.2), (0.3, 0.0), (0.37, -0.45), (0.31, -0.47), (0.24, -0.1), (0.12, -0.05)], 'y', (0, 0, 0), 12, 'frame', closed=True)
        g.lathe([(0.24, -0.12), (0.24, -0.08)], 'y', (0, 0, 0), 12, 'emissive')
        g.M = None
    g.beam((0.05, 1.25, 1.5), (0.05, 2.45, 1.05), 0.26, 0.26, 'frame', 0.03)
    g.beam((0.05, 2.3, 1.1), (0.05, 3.0, 0.82), 0.14, 0.14, 'secondary', 0.0)
    g.hull([(1.82, -1.75, -0.6), (1.82, -1.75, 0.8), (1.55, 0.1, -0.5), (1.55, 0.1, 0.7),
            (1.5, -1.75, -0.6), (1.5, -1.75, 0.8), (1.25, 0.1, -0.5), (1.25, 0.1, 0.7)], 'primary', 0.04)
    for s in (-1, 1):
        a0, a1 = sorted((s * 1.02, s * 1.26))
        g.prism([(-0.9, 2.55), (-0.45, 3.33), (0.45, 3.33), (0.9, 2.55), (0.45, 1.77), (-0.45, 1.77)], 'zy', a0, a1, 'primary', 0.04)
        a0, a1 = sorted((s * 1.24, s * 1.32))
        g.prism([(-0.5, 2.55), (-0.25, 2.98), (0.25, 2.98), (0.5, 2.55), (0.25, 2.12), (-0.25, 2.12)], 'zy', a0, a1, 'frame', 0.02)
    g.ball(0.7, (0, -2.55, 0), 'x', 14, 'frame')


def foot_m(g):
    # a long, tall foot: the frame core, a raised lofted toe wedge, the instep, a heel with a light spur rising behind
    # the shin, ankle guards, side plates, the sole
    g.prism([(3.2, -0.72), (3.0, -0.1), (1.4, 0.6), (0.3, 0.9), (-0.7, 0.75), (-2.8, 0.05), (-3.35, -0.72)], 'zy', -1.15, 1.15, 'frame', 0.06)
    toe = lambda w, top, c: [(-w, -0.72), (w, -0.72), (w, top - c), (w - c, top), (-w + c, top), (-w, top - c)]
    g.loft([(-3.6, toe(1.05, -0.1, 0.2)), (-2.5, toe(1.5, 0.52, 0.3)), (-1.2, toe(1.52, 0.78, 0.32))], 'z', 'primary', 0.06)
    g.loft([(-1.4, toe(1.06, 0.88, 0.26)), (0.6, toe(1.02, 0.98, 0.26))], 'z', 'primary', 0.05)
    g.loft([(1.1, toe(1.25, 0.72, 0.26)), (2.5, toe(1.25, 0.5, 0.24)), (3.4, toe(1.1, 0.12, 0.2))], 'z', 'primary', 0.05)
    g.prism([(1.9, 0.3), (2.7, 0.35), (3.42, 1.45), (3.06, 1.56), (2.2, 0.85)], 'zy', -0.3, 0.3, 'primary', 0.04)
    for s in (-1, 1):
        a0, a1 = sorted((s * 1.2, s * 1.44))
        g.prism([(-1.9, -0.62), (2.0, -0.62), (1.7, 0.3), (-1.4, 0.42)], 'zy', a0, a1, 'secondary', 0.03)
        a0, a1 = sorted((s * 1.24, s * 1.48))
        g.prism([(-0.6, 0.15), (1.0, 0.15), (1.25, 0.72), (0.9, 1.4), (-0.2, 1.5), (-0.75, 0.8)], 'zy', a0, a1, 'primary', 0.04)
    g.cbox(-1.28, 1.28, -0.84, -0.62, -3.5, 3.3, c=0.03, cv=0.14, ch='frame', bev=0.02)


def pack_m(g):
    # a stepped core with a spine and the accent; two tall thruster pods raked out and back, rising a stud above the
    # shoulders, each with a stepped outer plate, a big bell below and a vented cap on top
    core = [(-1.3, -2.1), (1.3, -2.1), (1.45, -1.6), (1.45, 1.9), (1.1, 2.3), (-1.1, 2.3), (-1.45, 1.9), (-1.45, -1.6)]
    g.prism(core, 'xy', -1.0, 0.95, 'primary', 0.08)
    g.cbox(-1.15, 1.15, -1.95, 0.05, 0.9, 1.3, c=0.06, cv=0.14, ch='frame')
    for k in range(4):
        y = -1.75 + k * 0.45
        g.cbox(-1.0, 1.0, y, y + 0.2, 1.22, 1.38, c=0.02, cv=0.05, ch='secondary', bev=0.01)
    g.prism([(-1.15, 0.15), (1.15, 0.15), (1.22, 1.75), (0.85, 2.15), (-0.85, 2.15), (-1.22, 1.75)], 'xy', 0.9, 1.75, 'secondary', 0.05)
    g.cbox(-0.3, 0.3, 0.35, 2.0, 1.7, 1.98, c=0.05, cv=0.1, ch='frame')
    g.cbox(-0.09, 0.09, 0.6, 1.8, 1.94, 2.04, c=0.02, cv=0.04, ch='accent', bev=0.01)
    for s in (-1, 1):
        g.M = T(s * 2.0, -1.0, 0.55) @ RZ(-s * 21) @ RX(14)
        g.loft([(-2.3, ol_rect(-0.55, 0.55, -0.6, 0.6, 0.2)), (-1.9, ol_rect(-0.68, 0.68, -0.72, 0.72, 0.24)),
                (3.2, ol_rect(-0.62, 0.62, -0.66, 0.66, 0.22))], 'y', 'primary', 0.06)
        g.hull([(0.62, 3.15, -0.66), (-0.62, 3.15, -0.66), (0.62, 3.15, 0.66), (-0.62, 3.15, 0.66),
                (-s * 0.62, 3.45, -0.6), (-s * 0.62, 3.45, 0.6), (s * 0.6, 4.95, -0.22), (s * 0.6, 4.8, 0.38)], 'primary', 0.05)
        a0, a1 = sorted((s * 0.64, s * 0.8))
        g.prism([(-0.5, -1.6), (0.55, -1.6), (0.55, 3.2), (0.3, 4.0), (-0.3, 4.0), (-0.5, 3.4)], 'zy', a0, a1, 'secondary', 0.03)
        g.lathe([(0.5, -2.2), (0.6, -2.4), (1.05, -3.35), (0.92, -3.38), (0.55, -2.65), (0.32, -2.55)], 'y', (0, 0, 0), 16, 'frame', closed=True)
        g.lathe([(0.52, -2.67), (0.52, -2.63)], 'y', (0, 0, 0), 16, 'emissive')
        g.M = None


def rifle(g):
    # a long mech rifle: chamfered receiver and upper, a vented handguard, the barrel and a slotted brake, a box
    # magazine fed from the RIGHT side (it shows past the arm from the game camera), the grip, a long skeleton stock, a
    # tall optic on a riser
    rx = lambda w, y0, y1, c: [(-w, y0), (w, y0), (w, y1 - c), (w - c, y1), (-w + c, y1), (-w, y1 - c)]
    g.prism(rx(0.62, -0.7, 0.92, 0.22), 'xy', -1.8, 1.8, 'frame', 0.06)
    g.prism(rx(0.52, 0.85, 1.3, 0.14), 'xy', -1.55, 1.5, 'secondary', 0.04)
    oc = [(-0.55, -0.4), (0.55, -0.4), (0.6, -0.18), (0.6, 0.55), (0.44, 0.76), (-0.44, 0.76), (-0.6, 0.55), (-0.6, -0.18)]
    g.prism(oc, 'xy', -4.5, -1.7, 'secondary', 0.05)
    for k in range(4):
        z = -4.1 + k * 0.6
        g.cbox(-0.64, 0.64, 0.02, 0.36, z, z + 0.32, c=0.02, cv=0.04, ch='frame', bev=0.01)
    g.cyl(0.28, -6.9, -4.4, 'z', (0, 0.2, 0), 12, 'frame')
    g.prism([(-0.4, -0.2), (0.4, -0.2), (0.4, 0.6), (-0.4, 0.6)], 'xy', -7.6, -6.8, 'frame', 0.05)
    g.cbox(-0.43, 0.43, 0.1, 0.32, -7.42, -6.98, c=0.02, cv=0.04, ch='secondary', bev=0.01)
    g.cbox(0.55, 0.9, -0.6, 0.8, -1.75, -0.15, c=0.04, cv=0.08, ch='frame')
    g.cbox(0.85, 2.45, -1.05, 0.9, -1.65, -0.25, c=0.06, cv=0.14, ch='secondary')
    g.prism([(0.85, -0.65), (1.6, -0.65), (1.92, -2.0), (1.25, -2.05)], 'zy', -0.3, 0.3, 'frame', 0.05)
    g.prism([(0.2, -0.7), (0.82, -0.7), (0.82, -0.83), (0.34, -0.83), (0.3, -1.2), (0.2, -1.2)], 'zy', -0.1, 0.1, 'frame', 0.01)
    g.cbox(0.5, 1.6, -0.1, 0.6, 1.7, 2.6, c=0.05, cv=0.1, ch='frame')
    g.prism([(1.9, 1.0), (4.8, 0.8), (5.1, -1.3), (4.55, -1.4), (4.3, -0.55), (2.6, -0.3), (1.9, -0.45)], 'zy', 1.5, 2.25, 'secondary', 0.05)
    g.cbox(1.45, 2.3, -1.4, 0.95, 4.85, 5.2, c=0.04, cv=0.1, ch='frame')
    g.cbox(-0.25, 0.25, 1.25, 1.62, -0.9, 0.4, c=0.04, cv=0.08, ch='frame')
    g.prism([(-0.3, 1.55), (0.3, 1.55), (0.44, 1.72), (0.44, 2.1), (0.3, 2.26), (-0.3, 2.26), (-0.44, 2.1), (-0.44, 1.72)], 'xy', -1.55, 0.8, 'secondary', 0.04)
    g.prism([(-0.26, 1.66), (0.26, 1.66), (0.34, 1.78), (0.34, 2.04), (0.26, 2.16), (-0.26, 2.16), (-0.34, 2.04), (-0.34, 1.78)], 'xy', -1.62, -1.5, 'emissive', 0.0)


def missile_pod(g):
    # a long launcher riding over the forearm: a chamfered body tapering at the back, a dark face with four tube rims
    # and the missiles' noses, a hood, frame rails, a raked fin on top (it shows over the shoulder), a louvred rear,
    # the grip, a sensor
    g.prism([(1.65, -0.8), (2.5, -0.8), (2.62, -2.65), (1.95, -2.65)], 'zy', -0.3, 0.3, 'frame', 0.05)
    g.cbox(-1.0, 0.38, -1.02, -0.78, 0.6, 3.1, c=0.04, cv=0.08, ch='frame')
    g.M = T(-1.3, 0.4, 0)
    body = ol_rect(-1.3, 1.3, -1.25, 1.25, 0.38)
    g.loft([(-2.05, body), (3.2, body), (3.7, ol_shrink(body, 0.84))], 'z', 'primary', 0.08)
    g.prism(ol_rect(-1.12, 1.12, -1.1, 1.1, 0.3), 'xy', -2.25, -2.0, 'frame', 0.03)
    for sx in (-1, 1):
        for sy in (-1, 1):
            at = (0.6 * sx, 0.6 * sy, 0)
            g.lathe([(0.44, -2.45), (0.44, -2.2), (0.32, -2.2), (0.32, -2.45)], 'z', at, 14, 'frame', closed=True)
            g.lathe([(0.32, -2.3), (0.32, -2.22)], 'z', at, 14, 'frame')
            g.lathe([(0.26, -2.25), (0.22, -2.38), (0.08, -2.48), (0.02, -2.5)], 'z', at, 12, 'secondary')
    g.loft([(-2.58, ol_rect(-1.3, 1.3, 1.22, 1.45, 0.08)), (3.25, ol_rect(-1.42, 1.42, 1.18, 1.52, 0.1))], 'z', 'secondary', 0.05)
    g.prism([(0.6, 1.45), (2.9, 1.45), (3.45, 2.6), (2.45, 2.66), (1.1, 1.95)], 'zy', -0.13, 0.13, 'secondary', 0.03)
    for s in (-1, 1):
        for y in (-0.55, 0.35):
            a0, a1 = sorted((s * 1.26, s * 1.42))
            g.prism([(-1.85, y), (3.1, y), (3.1, y + 0.22), (-1.85, y + 0.22)], 'zy', a0, a1, 'frame', 0.03)
    g.prism(ol_rect(-0.85, 0.85, -0.78, 0.78, 0.2), 'xy', 3.6, 3.85, 'frame', 0.03)
    for k in range(3):
        y = -0.6 + k * 0.48
        g.cbox(-0.75, 0.75, y, y + 0.2, 3.65, 3.93, c=0.02, cv=0.04, ch='secondary', bev=0.01)
    g.cbox(0.45, 0.95, 1.42, 1.75, -1.95, -1.2, c=0.03, cv=0.08, ch='frame')
    g.lathe([(0.11, -1.99), (0.11, -1.94)], 'z', (0.7, 1.6, 0), 10, 'emissive')
    g.M = None


BUILDERS = {
    ('H_M', 'Head'): head_m, ('C_M', 'UpperTorso'): core_m, ('W_M', 'LowerTorso'): waist_m,
    ('A_M', 'UpperArm'): upperarm_m, ('A_M', 'LowerArm'): lowerarm_m, ('A_M', 'Hand'): hand_m,
    ('L_M', 'UpperLeg'): upperleg_m, ('L_M', 'LowerLeg'): lowerleg_m, ('L_M', 'Foot'): foot_m,
    ('B_M', 'Backpack'): pack_m, ('WP_RIFLE', 'Weapon'): rifle, ('WP_MISSILE', 'Weapon'): missile_pod,
}

BUILDS = {
    'medium': dict(HEAD='H_M', CORE='C_M', WAIST='W_M', ARM_L='A_M', ARM_R='A_M', LEGS='L_M', BOOSTER='B_M',
                   WEAPON_L='WP_MISSILE', WEAPON_R='WP_RIFLE'),
}

# poses (Roblox joint rotations in each socket's frame, the RIGHT side; the left is mirrored)
POSES = {
    # the game's ready stance: weapons forward, knees soft
    'ready': {'Waist': RY(-6), 'Neck': RY(4) @ RX(-4),
              'RightShoulder': RX(22) @ RZ(8), 'RightElbow': RX(66), 'RightWrist': RX(2),
              'LeftShoulder': RX(18) @ RZ(8), 'LeftElbow': RX(70), 'LeftWrist': RX(0),
              'RightHip': RX(10) @ RZ(5), 'RightKnee': RX(-20), 'RightAnkle': RX(10) @ RZ(-5),
              'LeftHip': RX(-4) @ RZ(5), 'LeftKnee': RX(-12), 'LeftAnkle': RX(16) @ RZ(-5)},
    # the design turnaround: arms a little out, weapons down at the sides
    'rest': {'Waist': RY(0), 'Neck': RY(0),
             'RightShoulder': RZ(12) @ RX(6), 'RightElbow': RX(14), 'RightWrist': RX(0),
             'LeftShoulder': RZ(12) @ RX(6), 'LeftElbow': RX(14), 'LeftWrist': RX(0),
             'RightHip': RZ(4), 'RightKnee': RX(0), 'RightAnkle': RZ(-4),
             'LeftHip': RZ(4), 'LeftKnee': RX(0), 'LeftAnkle': RZ(-4)},
}


def mirror(m): return MIR @ m @ MIR


REST_AT = (-60.0, -120.0)


def assemble(build, pose, at=(0, 0, 0)):
    """builds every segment and places it with the rig's joint rule p1 = p0 * socket * pose * mount^-1; stands the
       machine on the ground at `at` (Blender)"""
    placed = {}
    P = POSES[pose]

    def make(part, key, side):
        seg = Seg(key if side is None else side + key, part)
        BUILDERS[(part, key)](seg)
        return seg

    def reg(part, key, side):
        r = REG[part][key]
        mount = r['mount']
        socks = dict(r.get('sockets', {}))
        if side == 'Left':
            mount = mirror(mount)
            socks = {k: mirror(v) for k, v in socks.items()}
        return mount, socks

    def put(seg, world, side):
        seg.world = world
        seg.mirrored = side == 'Left'
        placed[seg.key] = seg

    lt = make(build['WAIST'], 'LowerTorso', None)
    lt_m, lt_s = reg(build['WAIST'], 'LowerTorso', None)
    put(lt, Matrix.Identity(4), None)
    ut = make(build['CORE'], 'UpperTorso', None)
    ut_m, ut_s = reg(build['CORE'], 'UpperTorso', None)
    put(ut, lt.world @ lt_s['WaistSocket'] @ P['Waist'] @ ut_m.inverted(), None)
    hd = make(build['HEAD'], 'Head', None)
    hd_m, _ = reg(build['HEAD'], 'Head', None)
    put(hd, ut.world @ ut_s['NeckSocket'] @ P['Neck'] @ hd_m.inverted(), None)
    pk = make(build['BOOSTER'], 'Backpack', None)
    pk_m, _ = reg(build['BOOSTER'], 'Backpack', None)
    put(pk, ut.world @ ut_s['BackMount'] @ pk_m.inverted(), None)
    for side, s in (('Right', 'R'), ('Left', 'L')):
        arm = build['ARM_' + s]
        pose = lambda j: P[side + j] if side == 'Right' else mirror(P[side + j])
        ua = make(arm, 'UpperArm', side); ua_m, ua_s = reg(arm, 'UpperArm', side)
        put(ua, ut.world @ ut_s['Shoulder_' + s] @ pose('Shoulder') @ ua_m.inverted(), side)
        la = make(arm, 'LowerArm', side); la_m, la_s = reg(arm, 'LowerArm', side)
        put(la, ua.world @ ua_s['ElbowSocket'] @ pose('Elbow') @ la_m.inverted(), side)
        hn = make(arm, 'Hand', side); hn_m, hn_s = reg(arm, 'Hand', side)
        put(hn, la.world @ la_s['WristSocket'] @ pose('Wrist') @ hn_m.inverted(), side)
        wp = build['WEAPON_' + s]
        w = Seg('Weapon' + s, wp)
        BUILDERS[(wp, 'Weapon')](w)
        w_m, _ = reg(wp, 'Weapon', None)
        put(w, hn.world @ hn_s['WeaponMount'] @ w_m.inverted(), None)
        legs = build['LEGS']
        ul = make(legs, 'UpperLeg', side); ul_m, ul_s = reg(legs, 'UpperLeg', side)
        put(ul, lt.world @ lt_s['Hip_' + s] @ pose('Hip') @ ul_m.inverted(), side)
        ll = make(legs, 'LowerLeg', side); ll_m, ll_s = reg(legs, 'LowerLeg', side)
        put(ll, ul.world @ ul_s['KneeSocket'] @ pose('Knee') @ ll_m.inverted(), side)
        ft = make(legs, 'Foot', side); ft_m, _ = reg(legs, 'Foot', side)
        put(ft, ll.world @ ll_s['AnkleSocket'] @ pose('Ankle') @ ft_m.inverted(), side)
    for seg in placed.values():
        seg.empty.matrix_world = R2B @ seg.world @ (MIR if seg.mirrored else Matrix.Identity(4))
    bpy.context.view_layer.update()
    low = 1e9
    for seg in placed.values():
        for ob in seg.obs:
            for v in ob.data.vertices:
                low = min(low, (ob.matrix_world @ v.co).z)
    for seg in placed.values():
        seg.empty.matrix_world = Matrix.Translation((at[0], at[1], at[2] - low)) @ seg.empty.matrix_world
    return placed


def human(x, y=0.0):
    # a 5.5-stud person for scale (R15 proportions, plain grey)
    g = Seg('Person', 'scale')
    g.cbox(-0.45, 0.45, 0.0, 2.0, -0.25, 0.25, 0.05, 0.1, 'secondary')
    g.cbox(-0.5, 0.5, 2.0, 4.1, -0.3, 0.3, 0.05, 0.1, 'secondary')
    g.lathe([(0.42, 4.15), (0.45, 4.6), (0.42, 5.1), (0.3, 5.5)], 'y', (0, 0, 0), 12, 'secondary')
    g.cbox(-0.85, -0.52, 2.1, 4.0, -0.22, 0.22, 0.04, 0.08, 'secondary')
    g.cbox(0.52, 0.85, 2.1, 4.0, -0.22, 0.22, 0.04, 0.08, 'secondary')
    g.empty.matrix_world = Matrix.Translation((x, y, 0)) @ R2B


# ---------------------------------------------------------------------------------------------------- the stage
def stage(sil=False):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 40
    sc.cycles.use_denoising = True
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    if sil:
        bg.inputs['Color'].default_value = (1, 1, 1, 1)
        bg.inputs['Strength'].default_value = 1.0
        black = bpy.data.materials.new('sil')
        black.use_nodes = True
        nt = black.node_tree
        for n in list(nt.nodes): nt.nodes.remove(n)
        e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (0, 0, 0, 1)
        o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0])
        for ob, _ in OBJS:
            ob.data.materials.clear(); ob.data.materials.append(black)
        sc.cycles.samples = 4
        return
    bg.inputs['Color'].default_value = (0.55, 0.57, 0.6, 1)
    bg.inputs['Strength'].default_value = 0.55
    floor = bpy.data.meshes.new('floor')
    floor.from_pydata([(-300, -300, 0), (300, -300, 0), (300, 300, 0), (-300, 300, 0)], [], [(0, 1, 2, 3)])
    fo = bpy.data.objects.new('floor', floor)
    COLL.objects.link(fo)
    fm = bpy.data.materials.new('floor')
    fm.use_nodes = True
    fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = lin((118, 120, 124))
    fm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.8
    floor.materials.append(fm)
    def light(name, kind, loc, rot, energy, size=10):
        ld = bpy.data.lights.new(name, kind)
        ld.energy = energy
        if kind == 'AREA': ld.size = size
        if kind == 'SUN': ld.angle = math.radians(3)
        lo = bpy.data.objects.new(name, ld)
        lo.location, lo.rotation_euler = loc, rot
        COLL.objects.link(lo)
    def aim(loc, at=(0, 0, 10)):
        return (Vector(at) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    light('sun', 'SUN', (0, 0, 50), Vector((-0.55, -0.3, -0.78)).to_track_quat('-Z', 'Y').to_euler(), 3.0)
    for (nm, loc, e, sz) in (('fill_f', (-35, 35, 22), 9000, 30), ('fill_b', (-35, -35, 22), 7000, 30),
                             ('rim', (30, -30, 34), 6000, 20), ('rim_f', (30, 30, 30), 4000, 20)):
        lo_ = loc
        light(nm, 'AREA', lo_, aim(lo_), e, sz)
    X, Y = REST_AT
    for (nm, loc, e, sz) in (('fill_f2', (X - 35, Y + 35, 22), 9000, 30), ('fill_b2', (X - 35, Y - 35, 22), 7000, 30),
                             ('rim2', (X + 30, Y - 30, 34), 6000, 20), ('rim_f2', (X + 30, Y + 30, 30), 4000, 20)):
        light(nm, 'AREA', loc, aim(loc, (X, Y, 10)), e, sz)


def shoot(name, loc, target, lens=50, ortho=None, res=(1100, 1100), vfov=None):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    if vfov:
        cd.sensor_fit = 'VERTICAL'
        cd.angle_y = math.radians(vfov)
    if ortho:
        cd.type = 'ORTHO'; cd.ortho_scale = ortho
    co = bpy.data.objects.new(name, cd)
    COLL.objects.link(co)
    co.location = loc
    d = Vector(target) - Vector(loc)
    co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    sc.render.filepath = os.path.join(OUT, name + '.png')
    bpy.ops.render.render(write_still=True)


def tris(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    n = 0
    per = {}
    for ob, key in objs:
        e = ob.evaluated_get(dg)
        m = e.to_mesh()
        m.calc_loop_triangles()
        k = len(m.loop_triangles)
        n += k
        per[key] = per.get(key, 0) + k
        e.to_mesh_clear()
    return n, per


def main():
    global COLL
    bpy.ops.wm.read_factory_settings(use_empty=True)
    COLL = bpy.context.scene.collection
    if MODE == 'parts':
        # one GLB per part group in the rest pose (head, core, pack, right arm with its rifle, right leg, whole),
        # for side-by-side sheets against other sources
        assemble(BUILDS[BUILD], 'rest', (0, 0, 0))
        groups = {'head': ('Head',), 'core': ('UpperTorso', 'LowerTorso'), 'pack': ('Backpack',),
                  'arm': ('RightUpperArm', 'RightLowerArm', 'RightHand', 'WeaponR'),
                  'leg': ('RightUpperLeg', 'RightLowerLeg', 'RightFoot'), 'whole': None}
        for name, keys in groups.items():
            bpy.ops.object.select_all(action='DESELECT')
            for ob, key in OBJS:
                if keys is None or key in keys: ob.select_set(True)
            bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + '.glb'), use_selection=True,
                                      export_apply=True, export_format='GLB')
        return
    assemble(BUILDS[BUILD], 'ready', (0, 0, 0))
    mine = list(OBJS)
    n, per = tris(mine)
    print('HOLLOW tris', n, sorted(per.items()))
    with open(os.path.join(OUT, 'tris.txt'), 'w') as f:
        f.write('%d\n%s\n' % (n, sorted(per.items())))
    X, Y = REST_AT   # the rest-pose machine: behind the game camera and off every other camera's line
    assemble(BUILDS[BUILD], 'rest', (X, Y, 0))
    h = 23.0     # the game camera (HollowDrive): pivot 0.9h up, offset (0.34h, 0.08h, 1.3h), vertical FOV 80
    gc = (0.34 * h, -1.3 * h, 0.9 * h + 0.08 * h)
    if MODE == 'sil':
        stage(sil=True)
        shoot('sil_game', gc, (gc[0], 100, gc[2]), res=(1600, 900), vfov=80)
        shoot('sil_front', (X, Y + 90, 11), (X, Y, 11), ortho=27)
        shoot('sil_side', (X + 90, Y, 11), (X, Y, 11), ortho=27)
        shoot('sil_back', (X, Y - 90, 11), (X, Y, 11), ortho=27)
        return
    human(X + 8.0, Y - 7.0)
    stage()
    shoot('game_view', gc, (gc[0], 100, gc[2]), res=(1600, 900), vfov=80)
    shoot('game_close', (11, -25, 19), (0.5, 0, 12.5), lens=45)
    shoot('front34', (-19, 28, 15), (0.5, 0, 11.5), lens=48)
    shoot('rest_front', (X + 2, Y + 75, 11.5), (X + 2, Y, 11), lens=80)
    shoot('rest_side', (X + 75, Y, 11.5), (X, Y, 11), lens=80)
    shoot('rest_back', (X - 2, Y - 75, 11.5), (X - 2, Y, 11), lens=80)


main()
