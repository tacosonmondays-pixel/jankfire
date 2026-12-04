# CHRISTMAS SKINS, PAIR D (4 Dec 2026, the owner: "crafted low poly the Rivals way: real shapes, tapers, bevels,
# sculpted add-ons fused into the gun ... textures for the material reads ... no text"). Two single skins, one theme
# each (side-session-notes/XMAS-STYLE-BRIEF.md; concept event-xmas/xmas-skins-concept-8.jpg), both EPIC = mid tier (a
# new model), built with the Blender-artist method (artist_kit.py: curve slabs, sweeps, lathes, exact booleans, bevels
# and weighted normals) plus a few moulded one-colour pieces (sdf_kit.py fields: the shako's badge, the pompom, the
# beard), and baked (artist_kit.bake_gun: AO, a soft top-down gradient, a light edge line) with THE MATERIAL baked into
# the same atlas procedurally (mat_network: lacquer gloss, a deep black lacquer, brushed brass, polished gold, satin):
#   shotgun@shotgun_nutcracker   NUTCRACKER     epic  a nutcracker soldier toy, head to boots from muzzle to butt: the
#                                                     muzzle his black shako (a brass rim round a recessed crown, a
#                                                     brass muzzle ring, a back band, a brass sunburst badge each side,
#                                                     a brass cockade and a red pompom); the pump his brass lever-jaw
#                                                     with his face on each side (a big smooth white handlebar
#                                                     moustache over a black mouth of four white teeth, a chunky white
#                                                     spade beard under the chin); the receiver his red-lacquered
#                                                     jacket on the black body (a white sash with gold piping over the
#                                                     top, three big brass buttons, a gold epaulette on the right back
#                                                     corner, out of the first-person view); the stock his red
#                                                     trousers with a gold-piped panel; the black butt his boot; a red
#                                                     magazine tube, brass bands
#   revolver@revolver_midnight   MIDNIGHT GOLD  epic  New Year's Eve: deep gloss-black lacquer, gold
#                                                     scrollwork inlaid in engraved channels on the barrel flats, a
#                                                     polished fluted gold cylinder, gold barrel bands, faceted gold
#                                                     starbursts with soft champagne-glow middles on the grip (in a gold
#                                                     border) and on the frame (seen in first person), and at the muzzle
#                                                     one big thick faceted gold twinkle star (four long diagonal
#                                                     points, four short ones) grown from the collar round a glowing
#                                                     ring
# Each keeps its gun's CONTRACT (gunskin_kit.py): the live gun's spots, the moving nodes (pump; cylinder six-fold round
# (x 0, y 0.009), hammer), about its size, wrap zones in the piece names. No text, numbers, logos or code-like patterns.
#   JF_EXTRA=gun_sets_xmas_d blender -b --factory-startup -P tools/roblox/gun_set.py -- <out> shotgun@shotgun_nutcracker
#   JF_EXTRA=gun_sets_xmas_d blender -b --factory-startup -P tools/roblox/gun_check.py -- shotgun@shotgun_nutcracker
#   blender -b --factory-startup -P tools/roblox/gun_sets_xmas_d.py -- build <out> [key ...]   (the same, standalone)
#   blender -b --factory-startup -P tools/roblox/gun_sets_xmas_d.py -- render <out> <K.glb> <key> <skinid>
# gun_set's build calls the gun's export(): bake_gun with the material (see XGun) -> <out>/K.glb (ROUTE T: the colour
# atlas with the material on every painted piece), K_sh.glb (ROUTE S: flat pieces + shade shells; the shade overlay
# carries the material's light and dark too), K_color.png, K_ao.png, K_shade.png, K_bake.json.
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
import artist_kit as K
from artist_kit import (ArtGun, outline, path, rrect, prism, xprism, oprism, cyl, tube, capsule, curve_slab,
                        curve_sweep, cut, union, soft, _link, to_mesh, SIDE)
import sdf_kit as S
import gunkit
from gunkit import P
import gun_sights as SG

NAMES = {'shotgun@shotgun_nutcracker': 'Nutcracker', 'revolver@revolver_midnight': 'Midnight Gold'}
RARITY = {'shotgun@shotgun_nutcracker': 'epic', 'revolver@revolver_midnight': 'epic'}
TIER = {'shotgun@shotgun_nutcracker': 'mid', 'revolver@revolver_midnight': 'mid'}

# the palettes (a step calmer and darker than the concept: the game's lamps push warm colours to orange)
NUT = {'red': '9c2427', 'lacq': '2b2629', 'brass': 'ad883a', 'white': 'ddd5c5', 'teeth': 'ebe5d6',
       'iron': '2e2b31', 'bore': '121114'}
MID = {'night': '2a2630', 'gold': 'b8942f', 'glow': 'dcc58c', 'bore': '121114'}

# effects notes for the VFX session (nothing reads them yet): points in the gun's frame (metres, x right, y up, z back)
EFFECTS = {
    'revolver@revolver_midnight': {
        'flash': 'a sparkler burst: 6-10 short gold-white (fff3c4) spark streaks thrown out along the crown rays, 0.15 s',
        'tracer': 'pale champagne (fff3c4), thin, with a few trailing sparks',
        'glow': 'the starburst core (slot glow) breathes 85-100 % every 2 s',
    },
    'shotgun@shotgun_nutcracker': {
        'flash': 'warm brass-white, a puff of white smoke out of the shako crown',
    },
}


# ================================================================================================ the material bake
# Each slot of a skin names a material (XGun.mats). The bake's flat-colour pass (artist_kit.bake_gun's "albedo") is
# swapped for a procedural network per material, baked on the same atlas, so AO, gradient and edge line lie over it as
# usual. ROUTE S gets it too: the material's light/dark against the flat colour is folded into the shade overlay.
class NB:
    """a small shader-node expression builder"""
    def __init__(s, nodes, links):
        s.n, s.l = nodes, links
        s.geo = nodes.new('ShaderNodeNewGeometry')
        s.tc = nodes.new('ShaderNodeTexCoord')
        sn = nodes.new('ShaderNodeSeparateXYZ'); links.new(s.geo.outputs['Normal'], sn.inputs[0])
        s.nx, s.ny, s.nz = sn.outputs['X'], sn.outputs['Y'], sn.outputs['Z']
        sg = nodes.new('ShaderNodeSeparateXYZ'); links.new(s.tc.outputs['Generated'], sg.inputs[0])
        s.gx, s.gy, s.gz = sg.outputs['X'], sg.outputs['Y'], sg.outputs['Z']
        s.pos = s.geo.outputs['Position']

    def _in(s, sock, v):
        if isinstance(v, (int, float)): sock.default_value = v
        else: s.l.new(v, sock)

    def m(s, op, a, b=None, clamp=False):
        x = s.n.new('ShaderNodeMath'); x.operation = op; x.use_clamp = clamp
        s._in(x.inputs[0], a)
        if b is not None: s._in(x.inputs[1], b)
        return x.outputs[0]

    def ramp(s, v, a, b):
        """0 below a, 1 above b, smooth between (a > b runs the other way)"""
        x = s.n.new('ShaderNodeMapRange'); x.interpolation_type = 'SMOOTHSTEP'; x.clamp = True
        s._in(x.inputs['Value'], v)
        if a > b: a, b, lo, hi = b, a, 1.0, 0.0
        else: lo, hi = 0.0, 1.0
        x.inputs['From Min'].default_value = a; x.inputs['From Max'].default_value = b
        x.inputs['To Min'].default_value = lo; x.inputs['To Max'].default_value = hi
        return x.outputs['Result']

    def rgb(s, c):
        x = s.n.new('ShaderNodeRGB'); x.outputs[0].default_value = (c[0], c[1], c[2], 1.0)
        return x.outputs[0]

    def mix(s, fac, a, b):
        x = s.n.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.clamp_factor = True
        ins = [i for i in x.inputs if i.type == 'RGBA']
        s._in(x.inputs['Factor'], fac)
        for sock, v in ((ins[0], a), (ins[1], b)):
            if isinstance(v, tuple): sock.default_value = (v[0], v[1], v[2], 1.0)
            else: s.l.new(v, sock)
        return [o for o in x.outputs if o.type == 'RGBA'][0]

    def scale(s, col, f):
        x = s.n.new('ShaderNodeVectorMath'); x.operation = 'SCALE'
        s.l.new(col, x.inputs[0]); s._in(x.inputs['Scale'], f)
        return x.outputs['Vector']

    def noise(s, scale_xyz, scale=1.0, detail=2.0, rough=0.5, vec=None):
        mp = s.n.new('ShaderNodeMapping'); s.l.new(vec or s.pos, mp.inputs['Vector'])
        mp.inputs['Scale'].default_value = scale_xyz
        nz = s.n.new('ShaderNodeTexNoise'); s.l.new(mp.outputs['Vector'], nz.inputs['Vector'])
        nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = detail
        nz.inputs['Roughness'].default_value = rough
        return nz.outputs['Fac']

    def lerp(s, t, a, b):   # a + (b - a) t on floats
        return s.m('ADD', a, s.m('MULTIPLY', t, b - a))


def _toward(c, w, k): return tuple(a + (b - a) * k for a, b in zip(c, w))


def mat_network(kind, C, nb):
    """the colour socket for material `kind` over flat linear colour C"""
    up = nb.nz
    side = nb.ramp(nb.m('ABSOLUTE', nb.nx), 0.55, 0.85)          # faces looking left or right
    if kind == 'lacquer_night':
        # MIDNIGHT: the near-black lacquer with sparse fine gold flecks under the coat (a night sky of New Year sparks)
        col = mat_network('lacquer_dark', C, nb)
        vo = nb.n.new('ShaderNodeTexVoronoi'); vo.voronoi_dimensions = '3D'; vo.feature = 'F1'
        nb.l.new(nb.pos, vo.inputs['Vector']); vo.inputs['Scale'].default_value = 45.0
        sep = nb.n.new('ShaderNodeSeparateColor'); nb.l.new(vo.outputs['Color'], sep.inputs[0])
        dot = nb.ramp(vo.outputs['Distance'], 0.15, 0.12)          # (a fleck up to about 6 mm across, crisp-edged)
        keep = nb.ramp(sep.outputs[0], 0.89, 0.91)                 # (about one cell in ten: few)
        f = nb.m('MULTIPLY', dot, keep)
        return nb.mix(f, col, (0.95, 0.78, 0.38))
    if kind in ('lacquer', 'lacquer_dark', 'enamel'):
        # a glossy carved-and-lacquered toy: a crisp reflection on every upward shoulder and chamfer, a narrow window
        # reflection across the upper part of each side, the lower part of each side a little deeper, a faint
        # cloudiness under the coat. lacquer_dark: a near-black coat, deeper than its flat colour, cool reflections
        dark = kind == 'lacquer_dark'
        base = tuple(c * (0.34 if dark else 1.0) for c in C)
        if dark: hi = _toward(base, (0.5, 0.55, 0.7), 0.3)
        else: hi = _toward(tuple(min(1.0, c * 2.6) for c in C), (1.0, 1.0, 1.0), 0.3 if kind == 'lacquer' else 0.15)
        shoulder = nb.m('MULTIPLY', nb.ramp(up, 0.32, 0.56), nb.ramp(up, 0.9, 0.74))
        top = nb.ramp(up, 0.9, 1.0)
        win = nb.m('MULTIPLY', side, nb.m('MULTIPLY', nb.ramp(nb.gz, 0.64, 0.69), nb.ramp(nb.gz, 0.82, 0.77)))
        lift = nb.m('ADD', nb.m('MULTIPLY', shoulder, 0.55), nb.m('ADD', nb.m('MULTIPLY', top, 0.0 if dark else 0.06),
                                                                 nb.m('MULTIPLY', win, 0.07 if dark else 0.16)))
        col = nb.mix(lift, base, hi)
        deep = nb.lerp(nb.m('MULTIPLY', side, nb.ramp(nb.gz, 0.35, 0.05)), 1.0, 0.86)
        cloud = nb.lerp(nb.noise((9, 9, 9), 1.0, 2.0), 0.96, 1.04)
        return nb.scale(nb.scale(col, deep), cloud)
    if kind == 'brass':
        # brushed brass: fine streaks along the gun, a warm pale highlight on what faces up, a deep tone below
        hi = _toward(C, (1.0, 0.88, 0.55), 0.6)
        lo = tuple(c * 0.48 for c in C)
        streak = nb.lerp(nb.noise((150, 3.0, 150), 1.0, 3.0, 0.6), 0.8, 1.18)
        col = nb.mix(nb.ramp(up, 0.2, 0.75), C, hi)
        col = nb.mix(nb.ramp(up, 0.0, -0.65), col, lo)
        return nb.scale(col, streak)
    if kind == 'gold':
        # polished gold, toon-metal style: a dark horizon band where faces turn level, bright sky above it, a warm
        # deep tone below; level side faces lighter at the top of their piece than at the bottom
        cr = nb.n.new('ShaderNodeValToRGB')
        x = nb.m('MULTIPLY', nb.m('ADD', up, 1.0), 0.5)   # 0 down .. 1 up
        nb.l.new(x, cr.inputs['Fac'])
        pale = _toward(C, (1.0, 0.94, 0.7), 0.7)
        stops = [(0.0, tuple(c * 0.3 for c in C)), (0.36, tuple(c * 0.6 for c in C)), (0.47, tuple(c * 0.34 for c in C)),
                 (0.55, tuple(min(1.0, c * 1.12) for c in C)), (0.7, _toward(C, (1.0, 0.96, 0.78), 0.78)),
                 (0.86, _toward(C, (1.0, 0.93, 0.66), 0.4)), (1.0, _toward(C, (1.0, 0.97, 0.82), 0.62))]
        el = cr.color_ramp.elements
        while len(el) < len(stops): el.new(0.5)
        for e, (pos, c) in zip(el, stops):
            e.position = pos; e.color = (c[0], c[1], c[2], 1.0)
        col = cr.outputs['Color']
        level = nb.ramp(nb.m('ABSOLUTE', up), 0.35, 0.12)
        grad = nb.lerp(nb.m('MULTIPLY', level, nb.ramp(nb.gz, 0.2, 0.75)), 0.78, 1.42)
        grad = nb.m('ADD', nb.m('MULTIPLY', nb.m('SUBTRACT', 1.0, level), 1.0), nb.m('MULTIPLY', level, grad))
        fine = nb.lerp(nb.noise((40, 40, 40), 1.0, 1.0), 0.97, 1.03)
        return nb.scale(nb.scale(col, grad), fine)
    if kind == 'satin':
        # a woven satin sash: a fine twill and a soft sheen on what faces up
        tw = nb.lerp(nb.noise((520, 520, 520), 1.0, 0.0), 0.95, 1.04)
        col = nb.mix(nb.m('MULTIPLY', nb.ramp(up, 0.3, 0.8), 0.35), C, _toward(C, (1, 1, 1), 0.5))
        return nb.scale(col, tw)
    if kind == 'feather':
        # a plume: strands running up it
        st = nb.lerp(nb.noise((260, 260, 5.0), 1.0, 3.0, 0.6), 0.72, 1.2)
        col = nb.mix(nb.m('MULTIPLY', nb.ramp(up, 0.2, 0.9), 0.4), C, _toward(C, (1.0, 0.7, 0.66), 0.45))
        return nb.scale(col, st)
    return nb.rgb(C)


class ShellSet(set):
    """XGun.shell: while the atlas is laid out every painted piece is in it (all of them carry the material on ROUTE
       T); afterwards only the members get a ROUTE S shade shell (the big masses: a shell doubles what it covers)"""
    atlas = True

    def __contains__(self, k):
        return True if self.atlas else set.__contains__(self, k)


class XGun(ArtGun):
    """an ArtGun whose bake carries the material (mats: {slot: kind})"""

    def __init__(self, name):
        super().__init__(name)
        self.mats = {}

    def export(self, out_dir):
        g = self
        orig_emit, orig_save = K._bake_emit, K._save_png
        store = {}

        def proc(nodes, links, m):
            slot = m.name.split('.')[0]
            C = tuple(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value)[:3]
            return mat_network(g.mats.get(slot, 'flat'), C, NB(nodes, links))

        def emit(objs, img, build, margin=10):
            if build.__name__ == 'albedo' and g.mats:
                orig_emit(objs, img, build, margin)
                store['flat'] = K._pixels(img)[..., :3].copy()
                orig_emit(objs, img, proc, margin)
                store['proc'] = K._pixels(img)[..., :3].copy()
            else:
                orig_emit(objs, img, build, margin)

        def save(pth, rgba, colorspace='sRGB'):
            if pth.endswith('_shade.png') and 'flat' in store:
                rgba = fold_material(rgba, store['flat'], store['proc'])
            orig_save(pth, rgba, colorspace)
        orig_uvs = K.atlas_uvs

        def uvs(*a, **kw):
            out = orig_uvs(*a, **kw)
            if isinstance(g.shell, ShellSet): g.shell.atlas = False
            return out
        if isinstance(g.shell, ShellSet): g.shell.atlas = True
        K._bake_emit, K._save_png, K.atlas_uvs = emit, save, uvs
        try:
            return K.bake_gun(g, out_dir, ao=g.ao)
        finally:
            K._bake_emit, K._save_png, K.atlas_uvs = orig_emit, orig_save, orig_uvs


def fold_material(rgba, flat, proc):
    """ROUTE S's overlay (out = under (1 - a) + c a ~ under * mult + the edge line) with the material folded in: where
       the material is darker than the flat colour the overlay darkens more, where lighter it lifts toward white"""
    srgb = K._srgb
    w = np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    lf, lp = srgb(flat @ w), srgb(proc @ w)
    ok = (flat @ w) > 1e-5
    R = np.where(ok, lp / np.maximum(lf, 1e-5), 1.0)
    cc, al = rgba[..., 0], rgba[..., 3]
    L = cc * al
    mlt = np.clip(1 - al + L, 0, 1)
    m2 = mlt * np.minimum(R, 1.0)
    target = np.clip(lf * np.maximum(R, 1.0), 0, 1)
    ah = np.where(ok, np.clip((target - lf) / np.maximum(1 - lf, 1e-3), 0, 1), 0.0)
    L2 = L + ah * (1 - L)
    a2 = np.clip((1 - m2) + L2, 0, 1)
    c2 = np.where(a2 > 1e-4, L2 / np.maximum(a2, 1e-4), 0.0)
    out = rgba.copy()
    out[..., 0] = out[..., 1] = out[..., 2] = c2
    out[..., 3] = a2
    return out


# ================================================================================================ moulded pieces
def smin_all(fs, k):
    def f(p):
        d = fs[0](p)
        for g in fs[1:]: d = S.smin(d, g(p), k)
        return d
    return f


def add_bm(g, key, bm):
    """a finished bmesh into piece `key` ('node_wzX__slot'), next to whatever it holds"""
    node, slot = key.split('__')
    g.slots[slot]
    if (node, slot) in g.pieces:
        me = bpy.data.meshes.new('add'); bm.to_mesh(me); bm.free()
        g.pieces[(node, slot)].from_mesh(me); bpy.data.meshes.remove(me)
    else:
        g.pieces[(node, slot)] = bm


def sdf_solid(g, key, f, lo, hi, h, tris, relax=3):
    """a moulded one-colour solid: the field f's surface (sdf_kit.mesh) into piece `key`"""
    add_bm(g, key, S.mesh(f, lo, hi, h=h, tris=tris, relax_steps=relax))


def lathe(prof, c, ax, segs=32, turn=0.0):
    """a solid of revolution: prof [(t, r)] along the axis ax (unit, weapon frame) from c. an open profile runs from the
       axis (r 0) to the axis (r 0); a closed one (no point on the axis) makes a ring"""
    c, ax = Vector(c), Vector(ax).normalized()
    up = Vector((0, 1, 0)) if abs(ax.y) < 0.9 else Vector((0, 0, 1))
    u = (up - ax * ax.dot(up)).normalized(); v = ax.cross(u)
    bm = bmesh.new()
    rings = []
    for t, r in prof:
        if r < 1e-7: rings.append([bm.verts.new(P(*(c + ax * t)))])
        else:
            rings.append([bm.verts.new(P(*(c + ax * t + (u * math.cos(turn + 2 * math.pi * i / segs) +
                                                         v * math.sin(turn + 2 * math.pi * i / segs)) * r)))
                          for i in range(segs)])
    closed = all(len(rg) > 1 for rg in rings)
    n = len(rings)
    for k in range(n if closed else n - 1):
        A, B = rings[k], rings[(k + 1) % n]
        if len(A) == 1 and len(B) == 1: continue
        for i in range(segs):
            j = (i + 1) % segs
            if len(A) == 1: bm.faces.new([A[0], B[j], B[i]])
            elif len(B) == 1: bm.faces.new([A[i], A[j], B[0]])
            else: bm.faces.new([A[i], A[j], B[j], B[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return K._obj(bm)


def wsolid(verts, faces):
    """a mesh object from weapon-frame verts and faces (index lists)"""
    bm = bmesh.new()
    vs = [bm.verts.new(P(*v)) for v in verts]
    for f in faces: bm.faces.new([vs[i] for i in f])
    return K._obj(bm)


# ================================================================================================ NUTCRACKER
# (frame: x right, y up, z back, metres; the live Shotgun (A): bore y 0.025, magazine tube under it, aim line y 0.0712)
# Every layer is placed so that no two faces of different colours lie within the flicker scan's reach facing one way
# (6 mm on this gun's rack): the jacket panels sit in pockets 7.5 mm deep, the sash is a strap cut into whatever it
# crosses (7 mm under its face), the shako's crown is recessed 6.5 mm inside its brass rim, the teeth stand 7 mm proud,
# round things (buttons, piping, cords, the stripe) are never flat on flat.
NUT_BY, NUT_TY, NUT_SY = 0.025, -0.031, 0.0712
REC = [(-0.203, 0.06, 0.006), (0.012, 0.06, 0.016), (0.036, 0.034, 0.012), (0.036, -0.03, 0.012), (0.004, -0.064, 0.012),
       (-0.203, -0.064, 0.006)]
REC_W = 0.078
PANEL = outline(rrect(-0.19, 0.012, -0.052, 0.05, 0.012))          # the red jacket panel on each side (z, y)
PAN_TOP = -0.0425                                                   # its face (left side x); the body's side is -0.039
POCKET = -0.035                                                     # the pocket under it (floor 7.5 mm under its face)
SASH_A, SASH_B, SASH_HW = (-0.168, 0.075), (-0.062, -0.075), 0.0135  # the sash's middle line on the side (z, y), half width
SASH_END = -0.044                                                   # (where it ends low on the side: y)
STRAP_IN, STRAP_OUT = 0.0036, 0.0036                                # the strap: from 3.6 mm under the jacket's face to over it
# the shako (the muzzle), its axis below the bore so the crown can be big and its top stay under the aim line
HAT_Y, HAT_ZB, HAT_ZF, HAT_RB, HAT_RF = 0.012, -0.628, -0.772, 0.044, 0.0555
PUMP_PROF = outline([(-0.506, 0.001, 0.008), (-0.304, 0.001, 0.008), (-0.304, -0.058, 0.014), (-0.322, -0.074, 0.012),
                     (-0.408, -0.085, 's'), (-0.494, -0.075, 0.012), (-0.512, -0.045, 's'), (-0.509, -0.015, 0.008)])
FACE_Z = -0.408                                                    # (the jaw's face: its middle along the pump)


def hat_r(z):
    u = np.clip((HAT_ZB - np.asarray(z, float)) / (HAT_ZB - HAT_ZF), 0, 1)
    return HAT_RB + (HAT_RF - HAT_RB) * u ** 1.5


def sash_line():
    a, b = np.array(SASH_A), np.array(SASH_B)
    d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]])
    if n[0] < 0: n = -n
    return a, b, d, n


def sash_z(y):
    """the sash's middle line on the side: its z at height y"""
    a, b = SASH_A, SASH_B
    return a[0] + (b[0] - a[0]) * (a[1] - y) / (a[1] - b[1])


def pompom_field(c, r):
    """the shako's pompom: a round yarn ball, its surface tufted (many small round bumps)"""
    c = np.asarray(c, float)
    k = 2 * math.pi / 0.0062
    def f(p):
        q = p - c
        d = np.sqrt((q * q).sum(-1)) - r
        tuft = (np.sin(k * q[:, 0] + 1.3) * np.sin(k * q[:, 1] + 0.4) * np.sin(k * q[:, 2] + 2.1))
        return d - 0.0011 * tuft
    return f


def beard_field():
    """the nutcracker's white beard: ONE chunky spade hanging under the jaw's chin, right under the mouth's middle,
       its cap wrapping the jaw's belly (it rides on the pump)"""
    z = FACE_Z
    parts = [S.ellipsoid((0.0, -0.08, z), (0.045, 0.012, 0.05)),
             S.ellipsoid((0.0, -0.098, z - 0.002), (0.036, 0.024, 0.04)),
             S.tube([(0.0, -0.104, z - 0.003), (0.0, -0.118, z - 0.006), (0.0, -0.128, z - 0.01)], [0.017, 0.011, 0.005], k=0.0)]
    return smin_all(parts, 0.008)


def plate_field():
    """the shako's brass plate on both sides: a sunburst badge lying on the hat's round side, sixteen chunky rays
       (long and short by turns) round a domed boss in a raised ring"""
    zc, yc = -0.692, HAT_Y + 0.002
    R = float(hat_r(zc))
    parts = []
    for i in range(12):
        a = 2 * math.pi * i / 12 + math.pi / 12
        Lr = 0.0255 if i % 2 == 0 else 0.0185
        za, ya = zc + 0.0075 * math.cos(a), yc + 0.0075 * math.sin(a)
        zb, yb = zc + Lr * math.cos(a), yc + Lr * math.sin(a)
        def onhat(z, y, lift):
            rr = float(hat_r(z)) + lift
            return (-math.sqrt(max(rr * rr - (y - HAT_Y) ** 2, 1e-8)), y, z)
        parts.append(S.capsule(onhat(za, ya, 0.0014), onhat(zb, yb, 0.0005), 0.0038 if i % 2 == 0 else 0.0032, 0.0018))
    ring = lambda p: np.hypot(np.hypot(p[:, 2] - zc, p[:, 1] - yc) - 0.0098, p[:, 0] + (R + 0.003)) - 0.0027
    boss = S.ellipsoid((-R - 0.0028, yc, zc), (0.0058, 0.0078, 0.0078))
    left = smin_all(parts + [ring, boss], 0.0014)
    return (lambda p: np.minimum(left(p), left(p * np.array([-1.0, 1, 1])))), (zc, yc)


def tube3d(pts, radii, r, res=2, caps=True):
    """a round tube along a 3D path pts [(x, y, z)] (weapon frame), radius r times the per-point factor radii: a POLY
       curve with a round bevel, its ends capped"""
    cu = bpy.data.curves.new('t3', 'CURVE'); K.KEEP.append(cu)
    cu.dimensions = '3D'; cu.bevel_mode = 'ROUND'; cu.bevel_depth = r; cu.bevel_resolution = res
    cu.use_fill_caps = caps; cu.twist_mode = 'MINIMUM'
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for q, p, rf in zip(sp.points, pts, radii):
        q.co = (*P(*p), 1); q.radius = rf
    return to_mesh(_link(bpy.data.objects.new('t3', cu)))


def blob(c, radii, rot=None, segs=16, rings=8):
    """an ellipsoid solid at c (weapon frame) with radii (x, y, z); rot: a 3 x 3 turn (its columns the own axes)"""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    R = np.eye(3) if rot is None else np.asarray(rot, float)
    for v in bm.verts:
        q = np.array([v.co.x * radii[0], v.co.y * radii[1], v.co.z * radii[2]])
        w = R @ q + np.asarray(c, float)
        v.co = P(*w)
    return K._obj(bm)


def arc_band(cx, cy, r0, r1, a0, a1, z0, z1, segs=8):
    """a bent band: the ring sector between radii r0 and r1 round the line (x cx, y cy) along z, from angle a0 to a1
       (degrees in the x-y plane), z0 .. z1 long"""
    bm = bmesh.new()
    rows = []
    for i in range(segs + 1):
        a = math.radians(a0 + (a1 - a0) * i / segs)
        ca, sa = math.cos(a), math.sin(a)
        rows.append([bm.verts.new(P(cx + r * ca, cy + r * sa, z)) for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))])
    for i in range(segs):
        A, B = rows[i], rows[i + 1]
        for j in range(4):
            k = (j + 1) % 4
            bm.faces.new([A[j], A[k], B[k], B[j]])
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return K._obj(bm)


SASH_TOP_Y = 0.06            # the receiver's top
SASH_RC = 0.007              # the corner the sash bends round (x -(0.0425 - rc), y 0.06 - rc)


def sash_parts():
    """THE SASH, a clean bevelled strap: a flat band diagonal down each side over the jacket (7.2 mm thick, its face
       3.6 mm over the jacket), bent round the receiver's top corners and straight across the top. returns (the white
       strap object, the two edge paths for the gold piping)"""
    a, b, d, n = sash_line()
    w = SASH_HW / abs(n[0])
    hx = -PAN_TOP
    yk = 0.05                                      # where the side band turns from diagonal to straight up
    zt0, zt1 = sash_z(yk) - w, sash_z(yk) + w
    yb = SASH_END
    zb = sash_z(yb)
    yc = SASH_TOP_Y - SASH_RC
    parts = []
    for sx in (-1, 1):
        reg = outline([(zb - w, yb, 0.004), (zb + w, yb, 0.004), (zt1, yk, 'c'), (zt1, yc, 'c'), (zt0, yc, 'c'), (zt0, yk, 'c')])
        parts.append(prism(reg, STRAP_IN + STRAP_OUT, x=sx * (hx + (STRAP_OUT - STRAP_IN) / 2)))
        # (over the jacket the band runs right through the panel to the pocket's floor and past it: no floor of a slot
        # is left lying over the pocket's within the flicker scan's reach)
        deep = hx - 0.029
        yd = 0.047
        w2, yb2 = w - 0.0005, yb + 0.0007     # (a hair inside the band: no wall of the two shares a plane)
        reg_d = outline([(sash_z(yb2) - w2, yb2, 0.0035), (sash_z(yb2) + w2, yb2, 0.0035), (sash_z(yd) + w2, yd, 'c'),
                         (sash_z(yd) - w2, yd, 'c')])
        parts.append(prism(reg_d, deep + STRAP_OUT - 0.0004, x=sx * (hx + (STRAP_OUT - 0.0004 - deep) / 2)))
        a0, a1 = (180, 90) if sx < 0 else (0, 90)
        parts.append(arc_band(sx * (hx - SASH_RC), yc, SASH_RC - STRAP_IN, SASH_RC + STRAP_OUT, a0, a1, zt0, zt1, segs=6))
    parts.append(xprism([(-(hx - SASH_RC), SASH_TOP_Y - STRAP_IN), (hx - SASH_RC, SASH_TOP_Y - STRAP_IN),
                         (hx - SASH_RC, SASH_TOP_Y + STRAP_OUT), (-(hx - SASH_RC), SASH_TOP_Y + STRAP_OUT)], zt0, zt1))
    strap = union(parts[0], *parts[1:])
    edges = []
    for zs in (-1, 1):
        pts = []
        for t in np.linspace(0, 1, 6):
            y = yb + 0.003 + (yk - yb - 0.003) * t
            pts.append((-(hx + STRAP_OUT), y, sash_z(y) + zs * w))
        zc = zt1 if zs > 0 else zt0
        pts.append((-(hx + STRAP_OUT), yc, zc))
        for t in np.linspace(0.2, 0.8, 3):
            ang = math.pi * (1 - t / 2)
            pts.append((-(hx - SASH_RC) + (SASH_RC + STRAP_OUT) * math.cos(ang), yc + (SASH_RC + STRAP_OUT) * math.sin(ang), zc))
        pts.append((-(hx - SASH_RC), SASH_TOP_Y + STRAP_OUT, zc))
        edges.append(pts + [(-x, y, z) for x, y, z in reversed(pts)])
    return strap, edges


def epaulette(g, piece, sx):
    """an epaulette where the stock meets the receiver (sx -1 the left): a smooth oval shoulder board lying on the side
       at the receiver's back end (all of it under the top edge: nothing in the first-person sightline), a bullion roll
       along its lower edge, a fringe of seven cords hanging from it, each with a round knob"""
    g.put(piece, blob((sx * 0.0405, 0.041, 0.011), (0.0062, 0.011, 0.016), segs=12, rings=6))
    roll = [(sx * 0.0428, 0.0345, -0.0015), (sx * 0.0452, 0.0318, 0.008), (sx * 0.0458, 0.031, 0.018),
            (sx * 0.0452, 0.0318, 0.0275), (sx * 0.043, 0.034, 0.0335)]
    g.put(piece, tube3d(roll, [0.75, 0.95, 1.0, 0.95, 0.75], 0.0062, res=1))
    for i, z in enumerate(np.linspace(0.002, 0.03, 7)):
        ybot = 0.0085 + 0.004 * abs(i - 3) / 3
        g.put(piece, cyl(0.0029, (sx * 0.0452, 0.031, z), (sx * 0.0458, ybot, z), sides=6))
        g.put(piece, blob((sx * 0.0458, ybot - 0.0016, z), (0.004, 0.0045, 0.0038), segs=6, rings=3))


def moustache(sx):
    """the nutcracker's big white handlebar moustache on one side of the jaw, centred over the mouth: thickest in the
       middle, sweeping out both ways along the upper lip and curling up into a tip at each end. smooth shaded"""
    half = [(0.0, -0.0165, 0.047, 0.92), (0.016, -0.0185, 0.0475, 1.0), (0.033, -0.0205, 0.048, 0.95),
            (0.048, -0.021, 0.0485, 0.82), (0.061, -0.0185, 0.049, 0.66), (0.0705, -0.0135, 0.049, 0.52),
            (0.0735, -0.0075, 0.049, 0.42), (0.0695, -0.003, 0.0495, 0.34), (0.0635, -0.0045, 0.0495, 0.28)]
    seq = [(-d, y, x, r) for d, y, x, r in reversed(half[1:])] + half
    pts = [(sx * x, y, FACE_Z + d) for d, y, x, r in seq]
    o = tube3d(pts, [r for *_, r in seq], 0.0135, res=3)
    bm = bmesh.new(); bm.from_mesh(o.data)
    for f in bm.faces: f.smooth = True
    return bm


def shotgun_nutcracker():
    """NUTCRACKER (mid, epic): the pump shotgun as a nutcracker soldier toy (see the file's header)"""
    import gun_set
    g = XGun('w_shotgun@shotgun_nutcracker')
    g.spots = dict(gun_set.BUILD['shotgun']().spots)
    for k, v in NUT.items(): g.slot(k, v)
    g.mats = {'red': 'lacquer', 'lacq': 'lacquer_dark', 'brass': 'brass', 'white': 'satin', 'teeth': 'enamel',
              'iron': 'flat'}
    gunkit.use_style('C')
    BY, TY, SY = NUT_BY, NUT_TY, NUT_SY
    # ---- the sash first (it is let into the receiver and the jacket panels it crosses)
    strap, edges = sash_parts()
    sme = to_mesh(strap).data
    def cutter():
        o = _link(bpy.data.objects.new('cut', sme.copy()))
        return o
    g.put('sash_wzN__white', soft(_link(bpy.data.objects.new('sash', sme.copy())), 0.0015, seg=1))
    for e in edges:
        g.put('sash_wzN__brass', tube3d(e, [1.0] * len(e), 0.0029, res=1))
    # ---- the receiver (black lacquer): a pocket on each side for the jacket, the sash let in
    rec = prism(outline(REC), REC_W)
    pockets = [prism(PANEL, 0.03, x=sx * (abs(POCKET) + 0.015)) for sx in (-1, 1)]
    g.put('body_wzB__lacq', cut(soft(rec, 0.0045), *pockets, cutter()))
    # ---- the jacket, each side: the red panel in its pocket (the sash let into it); three thick gold braids across
    # the chest behind the sash, a big domed button in the middle of each and a knot at each end; the epaulette over
    # the receiver's back top corner
    for side, sx in (('L', -1), ('R', 1)):
        pan = curve_slab(PANEL, abs(PAN_TOP - (POCKET + 0.0005)), 0.0025, x=sx * abs(PAN_TOP + POCKET + 0.0005) / 2)
        g.put('jacket%s_wzA__red' % side, cut(pan, cutter()))
        for y in (0.027, 0.0, -0.027):   # (a row of three big domed buttons beside the sash; cone backs: no flat back
            z = sash_z(y) + 0.0405       # lies over the panel's back)
            g.put('jacket%s_wzN__brass' % side, lathe([(-0.003, 0.0), (0.0, 0.0122), (0.0046, 0.0122), (0.0068, 0.0107),
                                                        (0.0108, 0.0068), (0.0131, 0.0)],
                                                       (sx * abs(PAN_TOP + 0.0046), y, z), (sx, 0, 0), segs=10))
        if sx > 0:   # (the right side only: the left one sat in the first-person view)
            epaulette(g, 'jacket%s_wzN__brass' % side, sx)
    # ---- the barrel (black lacquer with a red lacquer band between two gold rings over the pump), the magazine tube
    # under it (red lacquer), the brass band that holds them. (The rings are arcs over the top: the pump runs under them)
    zb0, zb1 = -0.468, -0.292
    g.put('barrel_wzB__lacq', cyl(0.031, (0, BY, -0.64), (0, BY, zb0), sides=20))
    g.put('barrel_wzA__red', cyl(0.031, (0, BY, zb0), (0, BY, zb1), sides=20))
    g.put('barrel_wzB__lacq', cyl(0.031, (0, BY, zb1), (0, BY, -0.198), sides=20))
    for zk in (zb0, zb1):
        arc = [(0.0322 * math.cos(math.radians(a)), BY + 0.0322 * math.sin(math.radians(a)), zk) for a in np.linspace(-38, 218, 11)]
        g.put('band_wzN__brass', tube3d(arc, [1.0] * len(arc), 0.0042, res=1))
    g.put('barrel_wzA__red', soft(cyl(0.027, (0, TY, -0.612), (0, TY, -0.198), sides=20), 0.006, seg=2))
    g.put('band_wzN__brass', soft(xprism(outline(rrect(-0.0352, 0.0352, -0.0625, 0.0602, 0.03)), -0.557, -0.537), 0.0035, seg=1))
    # ---- THE SHAKO at the muzzle (turned about its axis under the bore): its body flaring to the crown, the crown
    # recessed 6.5 mm in a brass rim, a brass muzzle ring round the bore in it, a brass band round its back standing
    # 7 mm behind it, a brass sunburst plate each side, the cockade and a tall plume on top at the front
    zr = HAT_ZF + 0.0065
    side = [(z, float(hat_r(z)), 'c') for z in np.linspace(zr + 0.004, HAT_ZB - 0.004, 7)]
    prof = path([(HAT_ZB, 0.0, 'c'), (zr, 0.0, 'c'), (zr, float(hat_r(zr)) - 0.002, 'c')] + side +
                [(HAT_ZB, HAT_RB, 'c')], step=0.01)
    hat = lathe(prof + [(HAT_ZB, 0.0)], (0, HAT_Y, 0), (0, 0, 1), segs=30)
    g.put('hat_wzB__lacq', cut(hat, cyl(0.0158, (0, BY, HAT_ZF - 0.01), (0, BY, zr + 0.03), sides=20)))
    g.put('hat_wzN__brass', lathe([(zr, 0.016), (zr, 0.0235), (zr - 0.002, 0.0228), (zr - 0.0034, 0.0198), (zr - 0.002, 0.0167)],
                                  (0, BY, 0), (0, 0, 1), segs=16))
    rf, rf2 = float(hat_r(HAT_ZF)), float(hat_r(HAT_ZF + 0.0135))
    ring = [(HAT_ZF, rf - 0.0045), (HAT_ZF, rf + 0.0012), (HAT_ZF + 0.0018, rf + 0.003), (HAT_ZF + 0.0117, rf2 + 0.003),
            (HAT_ZF + 0.0135, rf2 + 0.0012), (HAT_ZF + 0.0135, rf2 - 0.0045)]
    g.put('hat_wzN__brass', lathe(ring, (0, HAT_Y, 0), (0, 0, 1), segs=20))
    rb = float(hat_r(HAT_ZB - 0.012))
    band = [(HAT_ZB - 0.012, HAT_RB - 0.006), (HAT_ZB - 0.012, rb + 0.0012), (HAT_ZB - 0.0102, rb + 0.003),
            (HAT_ZB + 0.0052, HAT_RB + 0.003), (HAT_ZB + 0.007, HAT_RB + 0.0012), (HAT_ZB + 0.007, HAT_RB - 0.006)]
    g.put('hat_wzN__brass', lathe(band, (0, HAT_Y, 0), (0, 0, 1), segs=20))
    pf, (zc, yc) = plate_field()
    sdf_solid(g, 'hat_wzN__brass', pf, (-0.072, yc - 0.03, zc - 0.03), (0.072, yc + 0.03, zc + 0.03), h=0.0005, tris=380)
    ztop = -0.745
    ytop = HAT_Y + float(hat_r(ztop))
    g.put('plume_wzN__brass', lathe([(-0.006, 0.0), (-0.006, 0.0142), (0.0016, 0.0152), (0.0046, 0.0132), (0.0068, 0.0086),
                                     (0.0078, 0.0)], (0, ytop, ztop), (0, 1, 0), segs=16))
    pc = (0.0, ytop + 0.0215, ztop + 0.002)
    sdf_solid(g, 'plume_wzN__red', pompom_field(pc, 0.0172), (-0.024, pc[1] - 0.024, pc[2] - 0.024),
              (0.024, pc[1] + 0.024, pc[2] + 0.024), h=0.0005, tris=460)
    # the front sight: a brass bead on a short black post on the shako's top, its top on the aim line
    zf = -0.702
    SG.bead(g, 'sight_wzN__brass', zf, SY - 0.0036, HAT_Y + float(hat_r(zf)) - 0.0005, r=0.0036,
            stem_piece='sight_wzN__lacq')
    # ---- THE PUMP, the nutcracker's brass lever-jaw (node "pump"): a deep mouth cut along each top edge, black
    # inside, four big white teeth standing in it over the jaw's brass lower lip, the white moustache rolled over them
    # and curling up at the back; the jaw's pivot boss at its back with a black pin
    mz0, mz1, my0, my1 = FACE_Z - 0.067, FACE_Z + 0.067, -0.058, -0.026
    mouths = [prism(outline(rrect(mz0, mz1, my0, my1, 0.008)), 0.04, x=sx * 0.05) for sx in (-1, 1)]
    g.put('pump_wzB__brass', cut(curve_slab(PUMP_PROF, 0.087, 0.0075, res=1), *mouths))
    tw = (0.026, 0.032, 0.032, 0.026)                   # (the four upper teeth: the middle two bigger, hanging lower)
    tb = (-0.046, -0.0505, -0.0505, -0.046)
    zs = FACE_Z - (sum(tw) + 3 * 0.0035) / 2
    for sx in (-1, 1):
        g.put('pump_wzN__lacq', soft(prism(outline(rrect(mz0 + 0.0008, mz1 - 0.0008, my0 + 0.0008, my1 - 0.0008, 0.0072)),
                                           0.0085, x=sx * 0.03475), 0.0012, seg=1))
        z = zs
        for w, yb in zip(tw, tb):
            zt, hw = z + w / 2, w / 2
            z += w + 0.0035
            g.put('pump_wzN__teeth', prism([(zt - hw, -0.0215), (zt + hw, -0.0215), (zt + hw * 0.96, yb + 0.009),
                                            (zt + hw * 0.72, yb + 0.0025), (zt + hw * 0.37, yb), (zt - hw * 0.37, yb),
                                            (zt - hw * 0.72, yb + 0.0025), (zt - hw * 0.96, yb + 0.009)], 0.0132, x=sx * 0.0434))
            # (6.5 mm proud of the jaw's face: their roots under the moustache are no flicker pair with it)
        add_bm(g, 'pump_wzN__white', moustache(sx))
    sdf_solid(g, 'pump_wzN__white', beard_field(), (-0.056, -0.136, FACE_Z - 0.062), (0.056, -0.064, FACE_Z + 0.062),
              h=0.0007, tris=480)
    # ---- the stock (red lacquer) with a raised gold piping round each side's panel (the uniform's trousers), its
    # black boot of a butt
    stock = outline([(0.022, 0.04, 0.014), (0.1, 0.0445, 0.04), (0.364, 0.009, 0.014), (0.364, -0.134, 0.014),
                     (0.29, -0.123, 's'), (0.205, -0.104, 's'), (0.15, -0.09, 0.03), (0.098, -0.108, 0.016),
                     (0.068, -0.099, 0.013), (0.024, -0.046, 0.014)])
    g.put('stock_wzA__red', curve_slab(stock, 0.058, 0.012, res=1))
    panel_st = [(0.131, 0.0275), (0.326, 0.003), (0.335, -0.006), (0.335, -0.104), (0.326, -0.112), (0.27, -0.104),
                (0.2, -0.088), (0.148, -0.0735), (0.136, -0.066), (0.122, 0.018)]
    for sx in (-1, 1):
        g.put('stock_wzN__brass', relief_line(panel_st, [1.0] * len(panel_st), 0.0031, sx * 0.029, sx, closed=True))
    g.put('stock_wzB__lacq', curve_slab(outline([(0.352, 0.0175, 0.014), (0.405, 0.0175, 0.014), (0.405, -0.1435, 0.014),
                                                 (0.352, -0.1435, 0.014)]), 0.064, 0.013, res=2))
    # ---- the trigger guard (brass), the trigger (black lacquer)
    g.put('guard_wzB__brass', soft(cut(prism(outline(rrect(-0.052, 0.012, -0.099, -0.056, 0.012)), 0.022),
                                       prism(outline(rrect(-0.041, 0.001, -0.088, -0.048, 0.006)), 0.05)), 0.002, seg=1))
    g.put('guard_wzB__lacq', curve_slab(outline([(-0.024, -0.058, 'c'), (-0.008, -0.058, 'c'), (-0.007, -0.07, 's'),
                                                 (-0.011, -0.079, 's'), (-0.017, -0.0855, 0.005), (-0.021, -0.078, 's'),
                                                 (-0.019, -0.067, 's')]), 0.011, 0.0028, res=1))
    # ---- the rear sight: a low notch block on the receiver's top (its top on the aim line)
    SG.notch(g, 'sight_wzN__iron', -0.0386, SY, 0.06, 0.04, depth=0.009, nw=0.36, nd=0.005, c=0.0025)
    g.done()
    g.shell = ShellSet({'body_wzB__lacq', 'stock_wzA__red', 'hat_wzB__lacq'})   # (route S shells on the big masses only)
    return g


# ================================================================================================ MIDNIGHT GOLD
# (the live Revolver: bore y 0.03, the cylinder's axis (x 0, y 0.009), the hammer's pivot (y 0.033, z 0.052), the aim
# line y 0.0833. On its 3.9-stud rack (9 studs a metre) the flicker scan reaches 2.2 mm: the bands stand 3 mm proud)
REV_BY, REV_CY, REV_R = 0.03, 0.009, 0.0465
BSEC = [(0.0075, 0.0665, 0.0015), (0.0075, 0.0585, 'c'), (0.0115, 0.0585, 'c'), (0.0195, 0.0505, 'c'), (0.0195, 0.006, 'c'),
        (0.0125, -0.006, 'c'), (-0.0125, -0.006, 'c'), (-0.0195, 0.006, 'c'), (-0.0195, 0.0505, 'c'), (-0.0115, 0.0585, 'c'),
        (-0.0075, 0.0585, 'c'), (-0.0075, 0.0665, 0.0015)]                 # the barrel's section (x, y): flats, rib, a short lug
BSEC_G = [(0.0105, 0.0695, 0.002), (0.0105, 0.0615, 'c'), (0.0127, 0.0615, 'c'), (0.0225, 0.0517, 'c'), (0.0225, 0.0052, 'c'),
          (0.0142, -0.009, 'c'), (-0.0142, -0.009, 'c'), (-0.0225, 0.0052, 'c'), (-0.0225, 0.0517, 'c'), (-0.0127, 0.0615, 'c'),
          (-0.0105, 0.0615, 'c'), (-0.0105, 0.0695, 0.002)]                 # ... grown 3 mm: the gold bands
FRAME = [(-0.12, 0.07, 0.012), (0.042, 0.07, 0.006), (0.057, 0.058, 's'), (0.071, 0.034, 's'), (0.082, 0.004, 's'),
         (0.09, -0.03, 'c'), (0.064, -0.047, 0.004), (0.03, -0.05, 'c'), (-0.1, -0.05, 0.008), (-0.12, -0.03, 0.01)]
GRIP = [(0.03, -0.044, 0.012), (0.086, -0.036, 0.016), (0.104, -0.07, 's'), (0.12, -0.125, 's'), (0.136, -0.178, 's'),
        (0.137, -0.2, 0.014), (0.118, -0.213, 0.014), (0.082, -0.211, 0.014), (0.068, -0.19, 's'), (0.054, -0.145, 's'),
        (0.042, -0.11, 's'), (0.03, -0.085, 's'), (0.027, -0.062, 0.012)]
STAR_C = (0.0855, -0.13)                                                   # the starburst's middle on the grip (z, y)


def _nrm(v):
    l = math.hypot(*v)
    return (v[0] / l, v[1] / l)


def _rot(v, deg):
    a = math.radians(deg)
    return (v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a))


def spiral(E, T, sense, R0, R1, turns, step):
    """from E heading T, rolling (sense +1 to the left) in a spiral from radius R0 to R1 over `turns` turns"""
    T = _nrm(T); left = (-T[1], T[0])
    C = (E[0] + sense * R0 * left[0], E[1] + sense * R0 * left[1])
    a0 = math.atan2(E[1] - C[1], E[0] - C[0])
    Th = 2 * math.pi * turns
    n = max(10, int(Th * R0 / step))
    return [(C[0] + R0 * (R1 / R0) ** (Th * i / n / Th) * math.cos(a0 + sense * Th * i / n),
             C[1] + R0 * (R1 / R0) ** (Th * i / n / Th) * math.sin(a0 + sense * Th * i / n)) for i in range(1, n + 1)]


def rinceau(L, H, n, amp, R0, turns=1.15, step=0.0042, phase=1, lead=0.22, bend=40.0, tail=0.12):
    """THE SCROLLWORK: a running vine scroll along a strip L long and H high (origin at its lower front corner): a stem
       waving n half waves (amp its half height) and, past every crest, a branch bending into the hollow under it and
       rolling into a spiral (R0 -> R0/4.5). Abstract flourishes only: no shape that reads as a letter or a number.
       returns [(path [(u, v)], radius factors [..])]"""
    cy = H / 2
    lam = L / n
    def stem(u): return cy + phase * amp * math.sin(math.pi * u / lam)
    def dstem(u): return phase * amp * math.pi / lam * math.cos(math.pi * u / lam)
    m = max(24, int((L + 2 * tail * lam) / (1.8 * step)))
    S_ = [(-tail * lam + (L + 2 * tail * lam) * i / m, 0.0) for i in range(m + 1)]
    S_ = [(u, stem(u)) for u, _ in S_]
    # (a stem that ends in the open tapers to a point; one that runs under a band keeps its width)
    out = [(S_, [1.0 if tail > 0 else min(1.0, 0.4 + 0.6 * min(i, m - i) / (0.14 * m)) for i in range(m + 1)])]
    for i in range(n):
        uc = (i + 0.5) * lam
        s = 1 if math.sin(math.pi * (i + 0.5)) * phase > 0 else -1
        ub = uc + lead * lam
        p = (ub, stem(ub)); T = _nrm((1.0, dstem(ub)))
        D = _rot(T, -s * bend)
        Lb = 0.18 * lam
        e = (p[0] + D[0] * Lb, p[1] + D[1] * Lb)
        br = [p, ((p[0] + e[0]) / 2 + T[0] * 0.02 * lam, (p[1] + e[1]) / 2 + T[1] * 0.02 * lam), e]
        br += spiral(e, D, -s, R0, R0 * 0.22, turns, step)
        k = len(br)
        out.append((br, [1.0 if j < k * 0.55 else 1.0 - 0.5 * (j - k * 0.55) / (k * 0.45) for j in range(k)]))
    return out


def relief_line(pts, rads, r, x, side, closed=False):
    """a raised half-round line (radius r, its round standing out to the side: -1 left (-x), +1 right) lying on the flat
       face at x, along pts [(z, y)] with a radius factor per point: a curve swept by a half-round profile"""
    prof = [(r * math.cos(math.pi * i / 4), r * math.sin(math.pi * i / 4) * 0.92 - 0.0002) for i in range(5)]   # (no facet lies flat over the face: a flat top would be a flicker pair with the face under it)
    prof += [(-r, -0.0012), (r, -0.0012)]
    pc = bpy.data.curves.new('hr', 'CURVE'); K.KEEP.append(pc)
    pc.dimensions = '2D'
    s = pc.splines.new('POLY'); s.points.add(len(prof) - 1)
    for q, (u, v) in zip(s.points, prof): q.co = (u, -side * v, 0, 1)
    s.use_cyclic_u = True
    po = _link(bpy.data.objects.new('hr', pc)); po.hide_render = True
    cu = bpy.data.curves.new('line', 'CURVE'); K.KEEP.append(cu)
    cu.dimensions = '2D'
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for q, (z, y), rf in zip(sp.points, pts, rads):
        q.co = (z, y, 0, 1); q.radius = rf
    cu.bevel_mode = 'OBJECT'; cu.bevel_object = po; cu.use_fill_caps = not closed
    sp.use_cyclic_u = closed
    o = _link(bpy.data.objects.new('line', cu))
    m = SIDE.copy(); m[0][3] = x
    o.matrix_world = m
    return to_mesh(o)


def inset(poly, d):
    """a closed outline [(u, v)] pushed in by d (each point along its corner's inward bisector), smoothed once"""
    n = len(poly)
    area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    sgn = 1 if area > 0 else -1
    out = []
    for i in range(n):
        a, b, c = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        t = ((b - a).normalized() + (c - b).normalized()).normalized()
        nrm = Vector((-t.y, t.x)) * sgn
        out.append(tuple(b + nrm * d))
    return [tuple((Vector(out[i - 1]) + 2 * Vector(out[i]) + Vector(out[(i + 1) % n])) / 4) for i in range(n)]


def scrollwork(g, piece, x, side, z0, y0, L, H, along='z', r=0.0014, groove=0.0005, cutters=False, **kw):
    """the running scroll inlaid in a flat face at x: along z (a barrel's flat: strip from (z0, y0), L long, H high) or
       along y (a frame's side: L up from y0, H along z from z0). Each line is a half-round gold wire sitting in an
       engraved channel `groove` wider each side than it and 1 mm deep. returns the channel cutters (cut them from the
       face's solid) when `cutters`"""
    want, out = cutters, []
    for pts, rads in rinceau(L, H, **kw):
        if along == 'z': w = [(z0 + u, y0 + v) for u, v in pts]
        else: w = [(z0 + v, y0 + u) for u, v in pts]
        g.put(piece, relief_line(w, rads, r, x, side))
        if want: out.append(relief_line(w, [max(0.0, rf) for rf in rads], r + groove, x, side))
    return out


def starburst(sx, c, xs, n=12, RL=0.031, RS=0.021, rv=0.0095, h=0.0068, sink=0.0014, turn=90.0):
    """the faceted gold starburst on a flat face at xs (sx -1 the left side): n rays round c (z, y), long (RL) and
       short (RS) by turns, each ray two facets meeting at a ridge from the raised middle to its tip"""
    verts, faces = [], []
    def W(z, y, out): return (xs + sx * out, y, z)
    top = []
    for i in range(2 * n):
        a = math.radians(turn + 180.0 * i / n)
        R = (RL if (i // 2) % 2 == 0 else RS) if i % 2 == 0 else rv
        top.append((c[0] + R * math.cos(a), c[1] + R * math.sin(a), 0.0008 if i % 2 == 0 else 0.0012))
    m = len(top)
    verts.append(W(c[0], c[1], h))                                          # 0: the raised middle
    for z, y, o in top: verts.append(W(z, y, o))                            # 1..m: the outline on the face
    for z, y, o in top: verts.append(W(z, y, -sink))                        # m+1..2m: its foot, sunk
    verts.append(W(c[0], c[1], -sink))                                      # 2m+1: the back's middle
    for i in range(m):
        j = (i + 1) % m
        faces.append([0, 1 + i, 1 + j])
        faces.append([1 + i, 1 + m + i, 1 + m + j, 1 + j])
        faces.append([2 * m + 1, 1 + m + j, 1 + m + i])
    return wsolid(verts, faces)


def star_flange(cx, cy, z_face, n=8, RL=0.06, RS=0.043, rv=0.022, rin=0.0128, h=0.018, turn=0.0):
    """a faceted star burst standing in front of a face (z_face, facing -z) round a bore at (cx, cy): n rays long and
       short by turns, leaning forward like a firework opening (long tips 10 mm ahead of the face, the raised middle h);
       each ray two facets meeting at a ridge from its tip to the raised ring round the bore; a sloped back 5 mm behind
       the front, sunk into the face at the middle; the bore open through it. One closed solid. returns (the solid, the
       long tips [(point, angle)])"""
    m = 2 * n
    ang = [math.radians(turn + 180.0 * i / n) for i in range(m)]
    R = [((RL if (i // 2) % 2 == 1 else RS) if i % 2 == 0 else rv) for i in range(m)]   # (long on the diagonals)
    zf = [z_face - ((0.012 if (i // 2) % 2 == 1 else 0.010) if i % 2 == 0 else 0.006) for i in range(m)]
    zb = [z_face + ((0.008 if (i // 2) % 2 == 1 else 0.006) if i % 2 == 0 else 0.003) for i in range(m)]
    vs, fs = [], []
    def add(x, y, z):
        vs.append((x, y, z)); return len(vs) - 1
    of = [add(cx + R[i] * math.sin(ang[i]), cy + R[i] * math.cos(ang[i]), zf[i]) for i in range(m)]
    inf = [add(cx + rin * math.sin(ang[i]), cy + rin * math.cos(ang[i]), z_face - h) for i in range(m)]
    ob = [add(cx + R[i] * math.sin(ang[i]), cy + R[i] * math.cos(ang[i]), zb[i]) for i in range(m)]
    ib = [add(cx + rin * math.sin(ang[i]), cy + rin * math.cos(ang[i]), z_face + 0.002) for i in range(m)]
    for i in range(m):
        j = (i + 1) % m
        fs += [[inf[i], of[i], of[j]], [inf[i], of[j], inf[j]], [of[i], ob[i], ob[j], of[j]], [inf[j], ib[j], ib[i], inf[i]],
               [ob[j], ob[i], ib[i], ib[j]]]
    return wsolid(vs, fs), [(vs[of[i]], ang[i]) for i in range(2, m, 4)]


def crown(g):
    """THE MUZZLE CROWN, a twinkle star: a gold collar round the barrel's end (the third gold ring, its edges well
       rounded) growing into ONE big thick faceted gold star of eight points (four long on the diagonals, four short;
       nothing straight up past the front sight), its points' backs sloping back over the collar; a softly glowing
       champagne ring round the bore at the star's raised middle; a dark liner in the bore"""
    Z0, Z1 = -0.2935, -0.2655
    bore = cyl(0.0125, (0, REV_BY, Z0 - 0.02), (0, REV_BY, Z1 + 0.012), sides=16)
    g.put('crown_wzN__gold', cut(soft(xprism(outline(BSEC_G), Z0, Z1), 0.0034, seg=2), bore))
    star, tips = star_flange(0.0, REV_BY, Z0)
    g.put('crown_wzN__gold', soft(star, 0.0009, seg=1, angle=50))
    h = 0.016
    g.put('crown_wzN__glow', lathe([(0.0, 0.0128), (0.0, 0.0188), (-0.0016, 0.0183), (-0.0026, 0.0158), (-0.0016, 0.0133)],
                                   (0, REV_BY, Z0 - h + 0.0012), (0, 0, 1), segs=16))
    g.put('crown_wzN__bore', tube(0.0125, 0.0094, (0, REV_BY, Z0 - h + 0.0006), (0, REV_BY, Z1 + 0.01), sides=16))   # (a wall over 2.3 mm: its inner face and the bore's are not a flicker pair)


def revolver_midnight():
    """MIDNIGHT GOLD (mid, epic): the Revolver dressed for New Year's Eve (see the file's header)"""
    import gun_set
    g = XGun('w_revolver@revolver_midnight')
    g.spots = dict(gun_set.BUILD['revolver']().spots)
    for k, v in MID.items(): g.slot(k, v, 'n' if k == 'glow' else 'p')
    g.mats = {'night': 'lacquer_dark', 'gold': 'gold'}
    gunkit.use_style('C')
    SY, BY, CY, R = g.spots['sight'][1], REV_BY, REV_CY, REV_R
    # ---- the barrel (black lacquer): flat sides, a top rib, a short underlug; the bore. ONE bold gold scroll along each
    # flat, a wave with two big curls, its wire set deep in the flat (about 1.3 mm of it stands proud)
    for sx in (-1, 1):
        scrollwork(g, 'barrel_wzN__gold', sx * (0.0195 - 0.0007), sx, -0.2635, 0.0078, 0.1295, 0.041, along='z',
                   n=2, amp=0.0105, R0=0.0118, phase=sx, tail=0.0, turns=1.0, r=0.0027, step=0.0042)
    barrel = xprism(outline(BSEC), -0.272, -0.106)
    g.put('barrel_wzA__night', cut(soft(barrel, 0.0024, seg=2), cyl(0.0125, (0, BY, -0.3), (0, BY, -0.25), sides=16)))
    # the gold band where the barrel meets the frame (the crown's collar is the ring at the muzzle)
    g.put('barrel_wzN__gold', soft(xprism(outline(BSEC_G), -0.131, -0.1195), 0.0018, seg=2))
    # the muzzle crown
    crown(g)
    # the front sight: a ramp on the rib, the slim blade (near-black)
    g.put('sight_wzN__night', soft(prism([(-0.262, 0.0655), (-0.236, 0.0655), (-0.246, 0.0745), (-0.262, 0.0745)], 0.012), 0.0015))
    SG.blade(g, 'sight_wzN__night', -0.254, SY, 0.0745, w=0.0055, depth=0.012)
    # ---- the frame (black lacquer): the cylinder's window, a bar under the drum (the live gun's line), the hammer slot
    fr = prism(outline(FRAME), 0.05)
    window = prism(outline(rrect(-0.1013, 0.0013, CY - R - 0.002, CY + R + 0.0015, 0.02), step=0.02), 0.12)
    hslot = prism([(0.042, 0.028), (0.066, 0.028), (0.066, 0.1), (0.042, 0.1)], 0.019)   # (closed at the back)
    g.put('body_wzA__night', cut(soft(fr, 0.0068, seg=2), window, hslot))
    # the trigger guard (black), the trigger (gold)
    g.put('body_wzA__night', curve_sweep(path([(-0.064, -0.047, 'c'), (-0.072, -0.07, 's'), (-0.062, -0.091, 's'), (-0.035, -0.102, 's'),
                                               (0.0, -0.101, 's'), (0.024, -0.09, 's'), (0.034, -0.072, 'c')], step=0.012),
                                          0.015, 0.024, 0.0025))
    g.put('body_wzN__gold', curve_slab(outline([(-0.036, -0.047, 'c'), (-0.02, -0.047, 'c'), (-0.019, -0.063, 's'), (-0.023, -0.08, 's'),
                                                (-0.03, -0.089, 0.005), (-0.035, -0.08, 's'), (-0.032, -0.063, 's')]), 0.011, 0.0028, res=2))
    # ---- THE CYLINDER (node "cylinder", it turns 60 degrees a shot about (x 0, y CY): six-fold round that axis): a
    # polished gold drum with six deep round flutes, six chambers with dark bottoms in its front face, the centre pin
    body = cyl(R, (0, CY, -0.1), (0, CY, 0.001), sides=24)
    cutters = []
    for k in range(6):
        th = math.radians(60.0 * k)
        dx, dy = math.sin(th), math.cos(th)
        # (a flute: a round-ended slot 4 mm deep, cut square into the drum's face)
        cutters.append(oprism(outline(rrect(-0.086, -0.016, -0.0075, 0.0075, 0.0072), step=0.03),
                              (dx * R, CY + dy * R, 0.0), (0, 0, 1), (-dy, dx, 0), -0.004, 0.0042))
        tc = math.radians(60.0 * k + 30.0)
        cx_, cy_ = 0.028 * math.sin(tc), CY + 0.028 * math.cos(tc)
        cutters.append(cyl(0.0085, (cx_, cy_, -0.106), (cx_, cy_, -0.086), sides=8))
        g.put('cylinder_wzN__bore', cyl(0.006, (cx_, cy_, -0.0905), (cx_, cy_, -0.084), sides=8))
    g.put('cylinder_wzB__gold', cut(soft(body, 0.0032, seg=2, angle=40), *cutters))   # (the drum's rims rounded, the flutes crisp)
    g.put('cylinder_wzB__gold', soft(cyl(0.0055, (0, CY, -0.115), (0, CY, 0.006), sides=12), 0.0012))
    # ---- the hammer (black lacquer, node "hammer": it tips about x through (y 0.033, z 0.052)), a curved spur, its foot
    # set into the slot's floor
    g.put('hammer_wzN__night', curve_slab(outline([(0.044, 0.027, 'c'), (0.06, 0.027, 0.005), (0.072, 0.039, 's'), (0.083, 0.052, 's'),
                                                  (0.094, 0.0615, 0.0045), (0.089, 0.0672, 0.0042), (0.075, 0.0605, 's'),
                                                  (0.06, 0.0565, 's'), (0.044, 0.052, 'c')]), 0.014, 0.0028, res=2))
    # ---- the rear sight: the low notch on the top strap's back
    SG.notch(g, 'sight_wzN__night', 0.032, SY, 0.07, 0.028, depth=0.01, nw=0.3, nd=0.0055)
    # ---- the grip (black lacquer) and the starburst medallion on each side: faceted gold rays, a gold bezel, a soft
    # champagne glow in its middle
    g.put('grip_wzA__night', curve_slab(outline(GRIP, step=0.012), 0.058, 0.012, res=2))
    for sx in (-1, 1):
        xs = sx * 0.029
        g.put('grip_wzN__gold', starburst(sx, STAR_C, xs, RL=0.0285, RS=0.0195, rv=0.0092))
        g.put('grip_wzN__gold', lathe([(0.0024, 0.0062), (0.0024, 0.0088), (0.0078, 0.0088), (0.0094, 0.0074), (0.0086, 0.0062)],
                                      (xs, STAR_C[1], STAR_C[0]), (sx, 0, 0), segs=16))
        border = inset(outline(GRIP, step=0.024), 0.0095)
        g.put('grip_wzN__gold', relief_line(border, [1.0] * len(border), 0.0024, xs, sx, closed=True))
        g.put('grip_wzN__glow', lathe([(0.0, 0.0), (0.0, 0.0066), (0.0066, 0.0066), (0.0092, 0.0048), (0.0104, 0.0)],
                                      (xs + sx * 0.0016, STAR_C[1], STAR_C[0]), (sx, 0, 0), segs=16))
    # ---- a four-point spark on each side of the frame behind the cylinder (the one the player sees in first person),
    # its glowing middle in a gold bezel (not a copy of the grip's star: four long points, four short)
    FS = (0.034, 0.0135)
    for sx in (-1, 1):
        xs = sx * 0.025
        g.put('body_wzN__gold', starburst(sx, FS, xs, n=8, RL=0.021, RS=0.0098, rv=0.0052, h=0.0048, turn=90.0))
        g.put('body_wzN__gold', lathe([(0.0018, 0.0042), (0.0018, 0.0062), (0.0056, 0.0062), (0.0068, 0.0052), (0.0062, 0.0042)],
                                      (xs, FS[1], FS[0]), (sx, 0, 0), segs=14))
        g.put('body_wzN__glow', lathe([(0.0, 0.0), (0.0, 0.0046), (0.0046, 0.0046), (0.0066, 0.0034), (0.0076, 0.0)],
                                      (xs + sx * 0.0012, FS[1], FS[0]), (sx, 0, 0), segs=14))
    g.done()
    g.shell = ShellSet({'body_wzA__night', 'barrel_wzA__night', 'grip_wzA__night'})   # (route S shells on the big masses only)
    return g


SKINS = {'shotgun@shotgun_nutcracker': shotgun_nutcracker, 'revolver@revolver_midnight': revolver_midnight}


# ================================================================================================ renders
def _vm(wid):
    import re
    src = open(os.path.join(K.HERE, '..', '..', 'roblox', 'src', 'shared', 'Weapons.luau'), encoding='utf8').read()
    for m in re.finditer(r'\n\t(\w+) = \{\n\t\tid = "(\w+)"(.*?)\n\t\},', src, re.S):
        if m.group(2) != wid: continue
        v = re.search(r'vm = \{ p = Vector3\.new\(([^)]*)\) \* S, r = Vector3\.new\(([^)]*)\), s = ([\d.]+)', m.group(3))
        if v: return [float(x) for x in v.group(1).split(',')], [float(x) for x in v.group(2).split(',')], float(v.group(3))
    return [0.2, -0.2, -0.38], [0, 0.04, 0], 0.7


def _hold(wid):
    p, r, s = _vm(wid)
    C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    rot = Matrix.Rotation(r[0], 4, 'X') @ Matrix.Rotation(r[1], 4, 'Y') @ Matrix.Rotation(r[2], 4, 'Z')
    return C @ (Matrix.Translation(Vector(p)) @ rot @ Matrix.Scale(s, 4)) @ C.inverted()


BG = np.array([0.105, 0.11, 0.125], dtype=np.float32)   # the neutral dark card background (sRGB)
ROUGH = {'red': 0.34, 'lacq': 0.3, 'night': 0.3, 'gold': 0.36, 'brass': 0.4, 'teeth': 0.4, 'white': 0.6}


def render_views(glb, out, key, skinid, W=900, H=560, samples=48):
    """the textured (ROUTE T) model: <skinid>_front.png (left side, flat on), _34.png (three-quarter), _inhand.png (the
       game's first-person hold), _card.png (a card: three-quarter, in hand, left side, and the three-quarter at shop
       card size), all on a neutral dark background"""
    from mathutils import Euler
    wid = key.split('@')[0]
    os.makedirs(out, exist_ok=True)

    def scene(at=None):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = True
        sc.render.resolution_x, sc.render.resolution_y = W, H
        sc.render.film_transparent = True
        sc.view_settings.view_transform = 'Standard'
        w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
        w.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.78, 0.85, 1)
        w.node_tree.nodes['Background'].inputs[1].default_value = 0.55
        bpy.ops.import_scene.gltf(filepath=glb)
        objs = [o for o in sc.objects if o.type == 'MESH']
        for o in objs:
            for m in o.data.materials:
                if m and m.node_tree and 'Principled BSDF' in m.node_tree.nodes:
                    b = m.node_tree.nodes['Principled BSDF']
                    # (the game's pieces are SmoothPlastic: a plastic sheen, no metal; the texture carries the material)
                    slot = m.name.split('.')[0]
                    b.inputs['Roughness'].default_value = ROUGH.get(slot, 0.55); b.inputs['Metallic'].default_value = 0.0
        root = bpy.data.objects.new('root', None); sc.collection.objects.link(root)
        for o in list(sc.objects):
            if o.parent is None and o is not root: o.parent = root
        if at is not None: root.matrix_world = at
        bpy.context.view_layer.update()
        lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
        for o in objs:
            for c in o.bound_box:
                wv = o.matrix_world @ Vector(c)
                lo = Vector(map(min, lo, wv)); hi = Vector(map(max, hi, wv))
        return sc, lo, hi

    def sun(sc, rot, e):
        d = bpy.data.lights.new('sun', 'SUN'); d.energy = e; d.angle = 0.2
        o = bpy.data.objects.new('sun', d); o.rotation_euler = rot; sc.collection.objects.link(o)

    def cam(sc, loc, look, ortho=None, fov=40, up=Vector((0, 0, 1))):
        cd = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', cd); sc.collection.objects.link(o)
        o.location = loc
        f = (Vector(look) - Vector(loc)).normalized(); r = f.cross(up).normalized(); u = r.cross(f)
        o.rotation_euler = Matrix((r, u, -f)).transposed().to_euler()
        if ortho: cd.type = 'ORTHO'; cd.ortho_scale = ortho
        else: cd.sensor_fit = 'VERTICAL'; cd.angle_y = math.radians(fov)
        cd.clip_start = 0.005; cd.clip_end = 100
        sc.camera = o

    def shot(pth, crop=False):
        r = bpy.context.scene.render
        r.filepath = pth
        if crop:
            r.resolution_x, r.resolution_y = round(W / 0.58), round(H / 0.66)
            r.use_border = True; r.use_crop_to_border = True
            r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0.42, 1.0, 0.0, 0.66
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(pth)
        px = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)
        bpy.data.images.remove(im)
        a = px[..., 3:4]
        rgb = px[..., :3] * a + BG * (1 - a)
        o = np.tile(np.append(BG, 1.0).astype(np.float32), (H, W, 1))
        hh, ww = min(H, rgb.shape[0]), min(W, rgb.shape[1])
        o[:hh, :ww, :3] = rgb[:hh, :ww]
        return o

    def save(arr, pth):
        im = bpy.data.images.new('o', arr.shape[1], arr.shape[0], alpha=False)
        im.pixels.foreach_set(np.ascontiguousarray(arr, dtype=np.float32).ravel())
        im.filepath_raw = pth; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)

    base = os.path.join(out, skinid)
    # left side, flat on (muzzle to the left)
    sc, lo, hi = scene()
    mid = (lo + hi) / 2; L = max(hi - lo)
    sun(sc, Euler((math.radians(58), 0, math.radians(-90))), 3.0)
    cam(sc, Vector((lo.x - 3, mid.y, mid.z)), Vector((0, mid.y, mid.z)), ortho=max(hi.y - lo.y, (hi.z - lo.z) * W / H) * 1.1)
    front = shot(base + '_front.png')
    save(front, base + '_front.png')
    # three-quarter, from the front left and above
    sc, lo, hi = scene()
    mid = (lo + hi) / 2; L = hi.y - lo.y
    sun(sc, Euler((math.radians(50), 0, math.radians(-40))), 3.0)
    dirv = Vector((-0.75, 0.80, 0.42)).normalized()
    look, dist = mid.copy(), L
    from bpy_extras.object_utils import world_to_camera_view
    corners = [o.matrix_world @ v.co for o in sc.objects if o.type == 'MESH' for v in list(o.data.vertices)[::7]]
    for _ in range(4):   # (frame it: the gun's box filling 86 % of the picture, centred)
        cam(sc, look + dirv * dist, look, fov=30)
        bpy.context.view_layer.update()
        pr = [world_to_camera_view(sc, sc.camera, c) for c in corners]
        xs, ys = [q_.x for q_ in pr], [q_.y for q_ in pr]
        k = max((max(xs) - min(xs)) / 0.86, (max(ys) - min(ys)) / 0.86)
        cx, cy = (max(xs) + min(xs)) / 2 - 0.5, (max(ys) + min(ys)) / 2 - 0.5
        M3 = sc.camera.matrix_world.to_3x3()
        wv = 2 * dist * math.tan(sc.camera.data.angle_y / 2)
        look = look + M3 @ Vector((cx * wv * W / H, cy * wv, 0))
        dist *= k
        bpy.data.objects.remove(sc.camera)
    cam(sc, look + dirv * dist, look, fov=30)
    q = shot(base + '_34.png')
    save(q, base + '_34.png')
    # in hand: the game's hold, camera at the eye
    sc, lo, hi = scene(_hold(wid))
    sun(sc, Euler((math.radians(35), 0, math.radians(20))), 3.0)
    cam(sc, Vector((0, 0, 0)), Vector((0, 1, 0)), fov=70)
    ih = shot(base + '_inhand.png', crop=True)
    save(ih, base + '_inhand.png')
    # the card: three-quarter | in hand over left side | the three-quarter at shop-card size (a quarter of the area)
    small = np.tile(np.append(BG, 1.0).astype(np.float32), (H, W, 1))
    sw, sh = W // 3, H // 3
    ys = (np.arange(sh) * H / sh).astype(int); xs = (np.arange(sw) * W / sw).astype(int)
    thumb = q[ys][:, xs]
    y0, x0 = (H - sh) // 2, (W - sw) // 2
    small[y0:y0 + sh, x0:x0 + sw] = thumb
    top = np.concatenate([q, ih], axis=1); bot = np.concatenate([front, small], axis=1)
    save(np.concatenate([bot, top], axis=0), base + '_card.png')
    print('RENDERED', base)


# ================================================================================================ command line
def build(keys, out_dir):
    import gun_zfix
    os.makedirs(out_dir, exist_ok=True)
    for key in keys:
        g = SKINS[key]()
        if not os.environ.get('JF_NOZFIX'): gun_zfix.zfix(g)
        p, lo, hi, tris, n = g.export(out_dir)
        print('BUILT', key, tris, 'tris', n, 'pieces', 'lo', lo, 'hi', hi, '->', p)


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if argv and argv[0] == 'build':
        build(argv[2:] or list(SKINS), argv[1])
    elif argv and argv[0] == 'render':
        render_views(argv[2], argv[1], argv[3], argv[4], samples=int(os.environ.get('JF_SAMPLES', '48')))
