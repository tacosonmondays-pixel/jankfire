# CHRISTMAS SKINS, PAIR B (4 Dec 2026; the owner: "various skins instead of a set", one theme a skin, two colours + one
# accent, BIG sculpted add-ons fused into the weapon, textures for the material reads, no text). Two of the eight
# approved concepts (side-session-notes/.../event-xmas/xmas-skins-concept-8.jpg; style brief XMAS-STYLE-BRIEF.md):
#   katana@katana_hoarfrost  HOARFROST  legendary  high tier: a full remodel plus effects. A katana of glossy ice: a
#                                                  faceted blade ramping from a deep blue spine to a bright cyan edge
#                                                  (the Neon edge's glow fading up into it), two crisp glints and five
#                                                  snowflakes frozen inside; one bevelled ice crust along the spine with
#                                                  four bold crystals growing out of it, stepping down in size from the
#                                                  guard (node frost_spikes: its own piece, so the draw flourish can
#                                                  bloom it) and a smaller ice line carried on to the point; ONE chunky
#                                                  six-pointed crystal star guard, cut like a gem, round a bevelled navy
#                                                  collar; a frost-white wrap in flat diamond windows between navy cords;
#                                                  a big faceted glowing ice bead at the end
#   knife@knife_snowman      SNOWMAN    rare       basic tier: the live knife's blade, its finger guard swapped for a
#                                                  snow drift with icicles along its foot and its handle for a snowman:
#                                                  ONE moulded skin (sdf_kit.mesh_paint): the drift, two clean balls
#                                                  stacked with a crisp crease, faceted coal buttons, eyes and smile and
#                                                  a tiny carrot, his face turned round the handle (PHI) to look back at
#                                                  the first-person camera; a hand-built red knit scarf (crisp ribs, a
#                                                  flat folded tail lying on his body, a four-strand fringe) and a crisp
#                                                  deep-navy top hat with a red band as the pommel; the blade ice-blue
#                                                  steel with a frosted spine. White and ice blue, red the one accent
# THE CRITIC LOOP: rounds 1-6 self-reviewed; round 6 judged by one independent critic agent on the owner's three
# lenses (Rivals craft, anti-AI, 12-16 player appeal): Hoarfrost 6/6/7, Snowman 7/6/8; rounds 7-8 answered it (8/8/8
# both). The FORMAL round 1 (three fresh critics a skin, gun-models): Hoarfrost 5/5/6, Snowman 5/6/7; round 9 is the
# rebuild on the points all three shared (stuck-on repeated crystals, a spike-ball guard, a matte smeared blade, puffy
# diamonds; two styles on the knife, a noodly scarf, a slab guard, too many colours, the face hidden in hand)
# Each is a skin like any other (gunskin_kit.py's header: THE CONTRACT): the base weapon's spots, every moving node by
# name (the katana's kat_blade / kat_guard / kat_tsuka / kat_trims; the knife moves nothing), about its size, wrap
# zones in the piece names. Built with the Blender-artist method (artist_kit.py) and baked: export() bakes the atlas
# (AO, the soft gradient, the edge line) WITH each slot's material painted in procedurally (MATS below: glossy ice with
# its glints and frozen snowflakes, frost crystals, cloth fibres, twisted cord, clean snow, knit, ice-blue steel with a
# frosted spine). The colour atlas rides in the Route T glb, and the Route S shade
# overlay is recomputed from it, so the material read survives on the flat-colour pieces under the shell too.
#   JF_EXTRA=gun_sets_xmas_b blender -b --factory-startup -P tools/roblox/gun_set.py -- <out> katana@katana_hoarfrost knife@knife_snowman
#   JF_EXTRA=gun_sets_xmas_b blender -b --factory-startup -P tools/roblox/gun_check.py -- katana@katana_hoarfrost knife@knife_snowman
#   blender -b --factory-startup -P tools/roblox/gun_sets_xmas_b.py -- render <K.glb> <out_prefix> <wid>   (the renders)
# No text, letters, numbers, logos, codes or grid patterns anywhere; the snowflakes are six crystal arms, nothing else.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
import gunkit
from gunkit import P
import artist_kit as K
from artist_kit import ArtGun, outline, xprism, cyl, cut, union, soft, _obj, KEEP
from gun_skins_3 import KZ0, KL, KRISE, kz, kedge, kspine

NAMES = {'katana@katana_hoarfrost': 'Hoarfrost', 'knife@knife_snowman': 'Snowman'}
RARITY = {'katana@katana_hoarfrost': 'legendary', 'knife@knife_snowman': 'rare'}
TIER = {'katana@katana_hoarfrost': 'high', 'knife@knife_snowman': 'basic'}
EVENT = 'xmas'

# ------------------------------------------------------------------------------------------------ the palettes
# (a step calmer and darker than the concept's swatches: the hall's lamps push colour; the brief's values in brackets)
ICE = '62a6d2'      # ice blue (6fb3dc): the blade
FROST = 'c4e5f7'    # the crystals' clear ice (cdeeff a touch bluer: glossy, see-through, apart from the guard)
STAR = 'eef5fa'     # the star guard's matte snow white
WRAP = 'dfeaf2'     # the handle's frost-white wrap
CORD = '2b5888'     # the bindings, the collar and the cap: a deep navy ice (critic, round 6: three distinct values)
GLOW = '62dcff'     # the accent: the cyan glow (Neon) on the edge, the bead and two crystals (7fe6ff a step more
                    # saturated: Roblox's Neon pushes a pale colour to white)
SNOW = 'edf1f6'     # snow white (f3f6fa)
ISTEEL = '79b0d6'   # the knife's ice-blue steel (6fb3dc)
CARROT = 'd8772d'   # carrot orange (e8822e)
SCARF = 'a3303a'    # the scarf's red (a small extra)
HAT = '1f3253'      # the hat's deep navy, brim and crown (formal critic round 1: white + ice blue, red the one accent)
COAL = '2c2c31'

# THE LEGENDARY'S EFFECTS AND FLOURISH (proposals for the VFX / sound / animation sessions; points in the weapon frame,
# metres, x right, y up, z back; the muzzle spot is the blade's point)
FX = {
    'katana@katana_hoarfrost': {
        'flourish_node': 'frost_spikes',
        # the spike clusters' pivot: the blade's spine where the first cluster grows (scale it from 0 there along the
        # spine to bloom the frost: the draw); kat_blade stretches with kills, frost_spikes does not (it stays near
        # the guard: the ridge is sunk 12 mm into the blade and spills over its flats, so a few kills' stretch, which
        # lowers the spine under it a little, opens no gap)
        'flourish_pivot': (0.0, 0.0336, -0.168),
        'draw': 'frost blooms along the blade: frost_spikes grows from the pivot (scale 0 -> 1.08 -> 1, 0.35 s, the '
                'clusters in turn from the guard out), a cold puff off the edge',
        'inspect': 'a breath of frost: mist curls off the blade, the edge glow swells and settles',
        'idle': 'a few snow sparkles drift off the spikes; the edge glow breathes 85-100 %',
        'trail': 'snow sparkle (white and pale cyan glints) along the swing',
        'sounds': 'an ice chime and crackle on draw, a crisp crackle on inspect (recorded sounds only)',
        'glow': ('kat_blade_wzN__glow', 'kat_tsuka_wzN__glow'),
        # the ice reads as ice only glossy and a little see-through: give these pieces Glass (or Ice) with some
        # Reflectance and a little Transparency; the star guard, the wrap and the cords stay matte
        'materials': {'kat_blade_wzB__ice': 'Glass, Reflectance 0.15, Transparency 0.15',
                      'kat_blade_wzN__frost': 'Glass, Reflectance 0.2, Transparency 0.2',
                      'frost_spikes_wzN__frost': 'Glass, Reflectance 0.2, Transparency 0.2'},
    },
    'knife@knife_snowman': {
        'materials': {'blade_wzB__isteel': 'Glass, Reflectance 0.15, Transparency 0.12',
                      'blade_wzB__ifull': 'Glass, Reflectance 0.15, Transparency 0.12',
                      'blade_wzB__iedge': 'Glass, Reflectance 0.2, Transparency 0.08',
                      'blade_wzN__icicle': 'Glass, Reflectance 0.2, Transparency 0.2',
                      'guard_wzN__icicle': 'Glass, Reflectance 0.2, Transparency 0.2'},
    },
}


# ================================================================================================ the material bake
class _NB:
    """a tiny shader-node builder for the bake's procedural materials (every coordinate the Blender frame: x, -z, y)"""
    def __init__(s, nodes, links): s.n, s.l = nodes, links

    def _in(s, sock, v):
        if isinstance(v, (int, float)): sock.default_value = v
        else: s.l.new(v, sock)

    def math(s, op, a, b=0.0, clamp=False):
        m = s.n.new('ShaderNodeMath'); m.operation = op; m.use_clamp = clamp
        s._in(m.inputs[0], a); s._in(m.inputs[1], b)
        return m.outputs[0]

    def add(s, a, b): return s.math('ADD', a, b)
    def mul(s, a, b): return s.math('MULTIPLY', a, b)
    def sub(s, a, b): return s.math('SUBTRACT', a, b)

    def smooth(s, v, a, b):
        m = s.n.new('ShaderNodeMapRange'); m.interpolation_type = 'SMOOTHSTEP'; m.clamp = True
        s._in(m.inputs['Value'], v)
        m.inputs['From Min'].default_value = a; m.inputs['From Max'].default_value = b
        return m.outputs['Result']

    def xyz(s):
        t = s.n.new('ShaderNodeTexCoord'); sp = s.n.new('ShaderNodeSeparateXYZ')
        s.l.new(t.outputs['Object'], sp.inputs[0])
        return t.outputs['Object'], sp.outputs[0], sp.outputs[1], sp.outputs[2]

    def vec(s, x, y, z):
        c = s.n.new('ShaderNodeCombineXYZ')
        for i, v in enumerate((x, y, z)): s._in(c.inputs[i], v)
        return c.outputs[0]

    def rgb(s, h):
        c = s.n.new('ShaderNodeRGB')
        r, g, b = [gunkit.lin(x) for x in gunkit.hex_rgb(h)]
        c.outputs[0].default_value = (r, g, b, 1)
        return c.outputs[0]

    def mix(s, f, a, b):
        m = s.n.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = 'MIX'; m.clamp_factor = True
        s._in(m.inputs['Factor'], f)
        sa = [x for x in m.inputs if x.name == 'A' and x.type == 'RGBA'][0]
        sb = [x for x in m.inputs if x.name == 'B' and x.type == 'RGBA'][0]
        s.l.new(a, sa); s.l.new(b, sb)
        return [x for x in m.outputs if x.type == 'RGBA'][0]

    def scale(s, col, f):
        """a colour times a float"""
        m = s.n.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = 'MULTIPLY'
        m.inputs['Factor'].default_value = 1.0
        sa = [x for x in m.inputs if x.name == 'A' and x.type == 'RGBA'][0]
        sb = [x for x in m.inputs if x.name == 'B' and x.type == 'RGBA'][0]
        s.l.new(col, sa)
        c = s.n.new('ShaderNodeCombineColor')
        for i in range(3): s._in(c.inputs[i], f)
        s.l.new(c.outputs[0], sb)
        return [x for x in m.outputs if x.type == 'RGBA'][0]

    def voronoi(s, v, scale, feature='F1', rand=1.0):
        t = s.n.new('ShaderNodeTexVoronoi'); t.voronoi_dimensions = '3D'; t.feature = feature
        s.l.new(v, t.inputs['Vector']); t.inputs['Scale'].default_value = scale
        t.inputs['Randomness'].default_value = rand
        return t

    def noise(s, v, scale, detail=4.0, rough=0.5):
        t = s.n.new('ShaderNodeTexNoise'); t.noise_dimensions = '3D'
        s.l.new(v, t.inputs['Vector']); t.inputs['Scale'].default_value = scale
        t.inputs['Detail'].default_value = detail; t.inputs['Roughness'].default_value = rough
        return t.outputs['Fac']

    def first(s, col):
        sp = s.n.new('ShaderNodeSeparateColor'); s.l.new(col, sp.inputs[0])
        return sp.outputs[0]

    def blade_frac(s, by, bz):
        """the katana blade: (t along it 0..1, f = height from the edge 0 to the spine 1) at a point"""
        t = s.math('DIVIDE', s.add(by, KZ0), KL, clamp=True)
        ye = s.sub(s.mul(s.mul(t, t), KRISE), 0.022)
        h = s.sub(0.056, s.mul(t, 0.013))
        f = s.math('DIVIDE', s.sub(bz, ye), h)
        return t, f, s.add(ye, h)


# the blade's frozen-in snowflakes: (z, y, radius, turn) in the weapon frame, along the blade's middle, smaller toward
# the point (the player critic, formal round 1: "see-through glowing ice with snowflakes frozen inside")
FLAKES = [(-0.262, 0.0045, 0.0125, 0.2), (-0.372, 0.0085, 0.0112, 0.9), (-0.482, 0.0165, 0.0102, 0.4),
          (-0.588, 0.0262, 0.0092, 1.1), (-0.688, 0.0372, 0.0078, 0.6)]


def _flake(b, by, bz, zc, yc, R, turn, w):
    """one six-armed snowflake drawn in the blade's side plane (0..1): six arms, a V of branches on each at 45 % and
       a smaller one at 70 % of the arm, a small hexagonal heart"""
    dz = b.sub(b.mul(by, -1.0), zc); dy = b.sub(bz, yc)
    r = b.math('SQRT', b.add(b.mul(dz, dz), b.mul(dy, dy)))
    th = b.add(b.math('ARCTAN2', dy, dz), turn + math.pi / 6)
    thf = b.sub(b.math('FLOORED_MODULO', th, math.pi / 3), math.pi / 6)
    u = b.mul(r, b.math('COSINE', thf)); v = b.math('ABSOLUTE', b.mul(r, b.math('SINE', thf)))
    line = lambda d: b.sub(1.0, b.smooth(d, w * 0.55, w))
    arm = b.mul(line(v), b.sub(1.0, b.smooth(u, R * 0.9, R)))
    out = arm
    for u0, L in ((0.42 * R, 0.34 * R), (0.68 * R, 0.2 * R)):
        sp = b.math('MINIMUM', b.math('MAXIMUM', b.add(b.mul(b.sub(u, u0), 0.5), b.mul(v, 0.866)), 0.0), L)
        du = b.sub(b.sub(u, u0), b.mul(sp, 0.5)); dv = b.sub(v, b.mul(sp, 0.866))
        out = b.math('MAXIMUM', out, line(b.math('SQRT', b.add(b.mul(du, du), b.mul(dv, dv)))))
    heart = b.sub(1.0, b.smooth(r, R * 0.1, R * 0.16))
    return b.math('MAXIMUM', out, heart)


def _cracks(b, v, scale, keep, seed):
    """a few branching frost cracks deep in the ice (0 none .. 1 a crack's bright core): the edges of a warped Voronoi,
       most of them masked away by a noise so only a handful of long branching lines stay; a thin bright core and a soft
       halo (the glow). No decal, no repeat"""
    t = b.n.new('ShaderNodeTexNoise'); t.noise_dimensions = '3D'
    b.l.new(v, t.inputs['Vector']); t.inputs['Scale'].default_value = scale * 1.7; t.inputs['Detail'].default_value = 2.0
    vm = b.n.new('ShaderNodeVectorMath'); vm.operation = 'MULTIPLY_ADD'
    b.l.new(t.outputs['Color'], vm.inputs[0]); vm.inputs[1].default_value = (0.55 / scale,) * 3
    off = b.n.new('ShaderNodeVectorMath'); off.operation = 'ADD'; b.l.new(v, off.inputs[0]); off.inputs[1].default_value = (seed, seed * 0.7, seed * 1.3)
    b.l.new(off.outputs[0], vm.inputs[2])
    d = b.voronoi(vm.outputs[0], scale, 'DISTANCE_TO_EDGE').outputs['Distance']
    mask = b.smooth(b.noise(off.outputs[0], scale * 0.55, 1.0), keep, keep + 0.06)
    core = b.sub(1.0, b.smooth(d, 0.012, 0.03))
    halo = b.mul(b.sub(1.0, b.smooth(d, 0.03, 0.1)), 0.45)
    return b.mul(b.math('MAXIMUM', core, halo), mask)


def m_ice(b, base):
    """SEE-THROUGH ICE WITH GLOWING CRACKS (the critics' one shared point, final pass): a deep blue core under the spine
       to a clear ice blue lower down, a few branching cracks glowing cyan inside, a crisp pale bevel band riding just
       above the Neon edge, so the edge stays the brightest thing on the blade. (In the game: a glossy, slightly
       see-through material on this slot: FX notes)"""
    v, bx, by, bz = b.xyz()
    t, f, _ = b.blade_frac(by, bz)
    col = b.mix(b.smooth(f, 0.3, 1.0), b.rgb('4a9ed2'), b.rgb('16416f'))
    band = b.mul(b.smooth(f, 0.205, 0.215), b.sub(1.0, b.smooth(f, 0.255, 0.265)))
    col = b.mix(band, col, b.rgb('a2e4f6'))
    inside = b.mul(b.smooth(f, 0.3, 0.38), b.sub(1.0, b.smooth(f, 0.86, 0.93)))
    cr = b.mul(_cracks(b, v, 26.0, 0.5, 3.1), inside)
    return b.mix(cr, col, b.rgb('8ff0ff'))


def m_frost(b, base):
    """the spine's crystals and crust: clear ice a touch bluer than white (the star guard stays a matte snow white),
       bluer where they root (glossy and slightly see-through in the game: FX notes)"""
    v, bx, by, bz = b.xyz()
    t, f, ys = b.blade_frac(by, bz)
    up = b.smooth(b.sub(bz, ys), -0.004, 0.05)
    return b.mix(b.mul(b.sub(1.0, up), 0.75), base, b.rgb('5aa2d4'))


def m_star(b, base):
    """the star guard: frost white, ice blue toward the collar"""
    v, bx, by, bz = b.xyz()
    r = b.math('SQRT', b.add(b.mul(bx, bx), b.mul(b.sub(bz, 0.006), b.sub(bz, 0.006))))
    return b.mix(b.mul(b.sub(1.0, b.smooth(r, 0.016, 0.042)), 0.55), base, b.rgb('7fb8e0'))


def m_wrap(b, base):
    """the handle's frost-white wrap: soft cloth fibres running round the grip (no regular weave: no grid)"""
    v, bx, by, bz = b.xyz()
    fib = b.noise(b.vec(b.mul(bx, 40.0), b.mul(by, 900.0), b.mul(bz, 40.0)), 1.0, 3.0)
    return b.scale(base, b.add(0.95, b.mul(fib, 0.07)))


def m_cord(b, base):
    """twisted cord: tight diagonal twists across the band"""
    v, bx, by, bz = b.xyz()
    k = 2 * math.pi / 0.0036
    w = b.math('SINE', b.mul(b.add(b.mul(by, 0.8), b.add(b.mul(bz, 0.6), b.mul(bx, 0.6))), k))
    return b.scale(base, b.add(0.92, b.mul(w, 0.08)))


def m_snow(b, base):
    """packed snow: a soft, large, low-contrast unevenness (no speckle: formal round 1 read speckle as noise; round 2
       read the bare white as plastic)"""
    v, bx, by, bz = b.xyz()
    return b.mix(b.mul(b.smooth(b.noise(v, 38.0, 2.0, 0.4), 0.4, 0.75), 0.35), base, b.rgb('d4e1ee'))


def m_knit(b, base):
    """knitted wool: the ribs are modelled; a faint row texture across them"""
    v, bx, by, bz = b.xyz()
    ang = b.math('ARCTAN2', bz, bx)
    row = b.math('SINE', b.mul(by, 2 * math.pi / 0.0022))
    return b.scale(base, b.add(0.95, b.mul(row, 0.04)))


def m_flat(b, base):
    return base


def m_isteel(b, base):
    """the knife's blade, SEE-THROUGH ICE WITH GLOWING CRACKS (final pass): deep ice blue at the spine to clear ice
       blue at the grind line, a few branching cracks glowing cyan inside; the bevel below the grind line (the edge
       piece) a bright pale cyan, the crisp band and the brightest part of the blade"""
    v, bx, by, bz = b.xyz()
    col = b.mix(b.smooth(bz, -0.004, 0.016), b.rgb('5aa8d8'), b.rgb('225684'))
    cr = b.mul(_cracks(b, v, 70.0, 0.48, 1.7), b.sub(1.0, b.smooth(bz, 0.011, 0.015)))
    return b.mix(cr, col, b.rgb('8ff0ff'))


def m_iedge(b, base):
    """the knife's edge bevel: bright pale cyan, a little brighter toward the very edge"""
    v, bx, by, bz = b.xyz()
    return b.mix(b.sub(1.0, b.smooth(bz, -0.016, -0.008)), base, b.rgb('f0fdff'))


MATS = {'ice': m_ice, 'frost': m_frost, 'star': m_star, 'wrap': m_wrap, 'cord': m_cord,
        'snow': m_snow, 'scarf': m_knit, 'carrot': m_flat, 'coal': m_flat, 'hat': m_flat, 'band': m_knit,
        'isteel': m_isteel, 'iedge': m_iedge, 'ifull': m_isteel, 'icicle': m_flat, 'ferrule': m_flat}


def bake_mat(g, out_dir, ao=None):
    """artist_kit.bake_gun with each slot's material (MATS) painted into the albedo, and the Route S shade overlay
       recomputed so that, laid over the flat colours, it gives the textured colour atlas (its material read too)"""
    emit0, save0 = K._bake_emit, K._save_png
    st = {}

    def emit(objs, img, build, margin=10):
        if build.__name__ != 'albedo':
            return emit0(objs, img, build, margin)
        flat = bpy.data.images.new('flat', img.size[0], img.size[1], float_buffer=True)
        emit0(objs, flat, build, margin)
        st['flat'] = K._pixels(flat)[..., :3].copy(); bpy.data.images.remove(flat)

        def albedo(nodes, links, m):
            base = build(nodes, links, m)
            rec = MATS.get(m.name.split('.')[0])
            return rec(_NB(nodes, links), base) if rec else base
        return emit0(objs, img, albedo, margin)

    def save(path, rgba, colorspace='sRGB'):
        if path.endswith('_color.png'):
            st['color'] = np.array(rgba[..., :3])
        elif path.endswith('_shade.png') and 'color' in st and 'flat' in st:
            T = st['color']; F = K._srgb(st['flat'])
            lum = lambda a: a[..., 0] * 0.2126 + a[..., 1] * 0.7152 + a[..., 2] * 0.0722
            lT, lF = lum(T), lum(F)
            have = lF > 1e-4
            dark = lT <= lF
            a = np.where(dark, 1 - lT / np.maximum(lF, 1e-4), (lT - lF) / np.maximum(1 - lF, 1e-3))
            c = np.where(dark, 0.0, 1.0)
            a = np.clip(a, 0, 1)
            out = rgba.copy()
            out[..., 0] = np.where(have, c, rgba[..., 0]); out[..., 1] = out[..., 0]; out[..., 2] = out[..., 0]
            out[..., 3] = np.where(have, a, rgba[..., 3])
            rgba = out
        return save0(path, rgba, colorspace)

    K._bake_emit, K._save_png = emit, save
    try:
        return K.bake_gun(g, out_dir, ao=ao)
    finally:
        K._bake_emit, K._save_png = emit0, save0


class XGun(ArtGun):
    """an ArtGun baked with its materials (bake_mat)"""
    def export(self, out_dir):
        return bake_mat(self, out_dir, ao=self.ao)


# ================================================================================================ shared helpers
def ev_bm(o):
    """an object with its modifier stack -> a bmesh (Blender frame)"""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world)
    bm = bmesh.new(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    return bm


def fold(g, piece, bm, smooth=False):
    """a finished bmesh (Blender frame) into a piece, every face flat (crystal facets) or every face smooth"""
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces: f.smooth = smooth
    me = bpy.data.meshes.new('tmp'); bm.to_mesh(me); bm.free()
    g._bm(piece).from_mesh(me)
    bpy.data.meshes.remove(me)


def fold_keep(g, piece, bm):
    """a finished bmesh into a piece, its own smooth / sharp flags kept (smooth bands, crisp ridge lines)"""
    bm.normal_update()
    me = bpy.data.meshes.new('tmp'); bm.to_mesh(me); bm.free()
    g._bm(piece).from_mesh(me)
    bpy.data.meshes.remove(me)


def frame(d):
    d = Vector(d).normalized()
    up = Vector((1, 0, 0)) if abs(d.x) < 0.9 else Vector((0, 1, 0))
    u = (up - d * d.dot(up)).normalized()
    return d, u, d.cross(u)


def shard(root, d, L, r, n=6, tip=0.42, bury=0.3, flat=0.86, jit=0.13, rot=0.0, seed=0):
    """an ice crystal: a six-sided prism from `bury` x L under its root to its shoulder, then a faceted point, every
       corner a little off (no two crystals alike), weapon frame. returns an object"""
    rnd = random.Random(seed)
    d, u, v = frame(d)
    R = Vector(root)
    bm = bmesh.new()
    def ring(c, rad):
        out = []
        for i in range(n):
            a = rot + 2 * math.pi * i / n
            k = 1 + rnd.uniform(-jit, jit)
            out.append(bm.verts.new(P(*(c + (u * math.cos(a) + v * math.sin(a) * flat) * rad * k))))
        return out
    A = ring(R - d * min(L * bury, 0.012), r * 0.62)
    B = ring(R + d * L * (1 - tip) * rnd.uniform(0.9, 1.08), r)
    T = bm.verts.new(P(*(R + d * L + (u * rnd.uniform(-1, 1) + v * rnd.uniform(-1, 1)) * r * 0.12)))
    bm.faces.new(A[::-1])
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([A[i], A[j], B[j], B[i]])
        bm.faces.new([B[i], B[j], T])
    return _obj(bm, 'shard')


def lump(c, r, sub=1, jit=0.12, seed=0):
    """a faceted lump (an icosphere, its corners a little off): an ice crust, weapon frame, r = (rx, ry, rz)"""
    rnd = random.Random(seed)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    for vt in bm.verts:
        k = 1 + rnd.uniform(-jit, jit)
        x, y, z = vt.co.x * r[0] * k, vt.co.z * r[1] * k, -vt.co.y * r[2] * k
        vt.co = P(c[0] + x, c[1] + y, c[2] + z)
    return _obj(bm, 'lump')


def solid(rings, tip=None, base_tip=None):
    """a closed solid through rings of weapon-frame points (all the same count): caps flat, or closed on tip points"""
    bm = bmesh.new()
    V = [[bm.verts.new(P(*p)) for p in r] for r in rings]
    n = len(rings[0])
    for A, B in zip(V, V[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new([A[i], A[j], B[j], B[i]])
    if base_tip is None: bm.faces.new(V[0][::-1])
    else:
        T = bm.verts.new(P(*base_tip))
        for i in range(n): bm.faces.new([V[0][(i + 1) % n], V[0][i], T])
    if tip is None: bm.faces.new(V[-1])
    else:
        T = bm.verts.new(P(*tip))
        for i in range(n): bm.faces.new([V[-1][i], V[-1][(i + 1) % n], T])
    return _obj(bm, 'solid')


# ================================================================================================ KATANA: Hoarfrost
GUARD_Z = (-0.1495, -0.1285)      # the snowflake's faces (its middle -0.139: the live guard's)
GUARD_C = (0.0, 0.006)            # the snowflake's centre (x, y): the middle of the blade's root
KIS = 0.074
TY = 1 - KIS / KL


def ksec(t):
    """the live katana's blade at t (0 the collar .. 1 the point): z, edge y, spine y, half thickness at the ridge"""
    z, ye, tk = kz(t), kedge(t), 0.0078 - 0.0018 * t
    ys = ye + 0.059 - 0.021 * t       # (formal round 2: "one width all the way along": it tapers 59 -> 40 mm)
    if t > TY:
        u = (t - TY) / (1 - TY)
        ys2 = ys - 0.005 * u * u
        ye = ye + (ys2 - 0.0012 - ye) * u ** 1.7
        ys, tk = ys2, tk * (1 - 0.72 * u)
    return z, ye, ys, tk


def ice_blade(g):
    """THE ICE BLADE (kat_blade): the live blade's edge line, its spine tapering toward the point. Each section: the
       edge, the glowing lower bevel, a clear ridge, the upper flat, a chamfer, the flat spine; each side one smooth band
       with crisp lines between (formal round 2: round 9's zig-zag facets smeared across the flats). The glow (Neon) is
       the edge and the lower bevel: its own piece, sharing its seam with the ice"""
    E, HG, RF = 0.0014, 0.21, 0.62
    ts = [0.0] + [0.015 + (TY - 0.015) * i / 22 for i in range(23)] + [TY + (1 - TY) * i / 7 for i in range(1, 7)]
    rings = []
    for t in ts:
        z, ye, ys, tk = ksec(t)
        h = ys - ye
        yr, yg = ye + h * RF, ye + h * HG
        xg = E + (tk - E) * HG / RF
        sx, sy = 0.47 * tk, ys
        cx, cy = 0.82 * tk, ys - min(0.0034, 0.12 * h)
        rings.append([(-E, ye, z), (E, ye, z), (xg, yg, z), (tk, yr, z), (cx, cy, z), (sx, sy, z), (-sx, sy, z),
                      (-cx, cy, z), (-tk, yr, z), (-xg, yg, z)])
    zt, yt = kz(1.0), ksec(1.0)[1] + 0.0004
    bm = bmesh.new()
    V = [[bm.verts.new(P(*p)) for p in r] for r in rings]
    T = bm.verts.new(P(0, yt, zt))
    n = 10
    glow_k = {9, 0, 1}     # the sides from point k to k + 1 that glow: the lower bevels and the edge
    faces = []
    for i in range(len(V) - 1):
        A, B = V[i], V[i + 1]
        for k in range(n):
            j = (k + 1) % n
            faces.append((bm.faces.new([A[k], A[j], B[j], B[k]]), k))
    for k in range(n):
        faces.append((bm.faces.new([V[-1][k], V[-1][(k + 1) % n], T]), k))
    cap = bm.faces.new(V[0][::-1]); faces.append((cap, -1))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    side = {f: k for f, k in faces}
    for f in bm.faces: f.smooth = side[f] >= 0
    for e in bm.edges:
        fs = e.link_faces
        e.smooth = len(fs) == 2 and side[fs[0]] == side[fs[1]] and side[fs[0]] >= 0
    glow = bm.copy(); ice = bm.copy()
    bm.faces.index_update()
    gl = {f.index for f, k in faces if k in glow_k}
    for b2, keep_glow in ((glow, True), (ice, False)):
        b2.faces.ensure_lookup_table()
        gone = [b2.faces[i] for i in range(len(b2.faces)) if (i in gl) != keep_glow]
        bmesh.ops.delete(b2, geom=gone, context='FACES')
    bm.free()
    fold_keep(g, 'kat_blade_wzN__glow', glow)
    fold_keep(g, 'kat_blade_wzB__ice', ice)


def spine_at(z):
    t = (KZ0 - z) / KL
    return ksec(t)[2]


def frost_crust(z0, z1, h0, h1, seed=7, bumps=None):
    """THE CRUST the spine's shards grow from (frost_spikes): ONE bevelled ice crust along the spine from z0 (inside the
       collar) to z1, h0 tall by the guard easing to h1, its flanks meeting the blade just inside the spine's chamfer
       (it grows out of the blade: no lip), a flat top with bevelled shoulders, ramping down into the blade at its far
       end. returns an object"""
    rnd = random.Random(seed)
    N = 24
    rings = []
    for i in range(N + 1):
        z = z0 + (z1 - z0) * i / N
        _, ye, ys, tk = ksec((KZ0 - z) / KL)
        u = i / N
        e = min(1.0, (1 - u) / 0.22)
        e = e * e * (3 - 2 * e)
        mass = sum(hb * math.exp(-((z - zb) / lb) ** 2) for zb, hb, lb in (bumps or ()))
        h = (h0 + (h1 - h0) * u ** 0.8 + mass + rnd.uniform(-0.0005, 0.0005)) * e - 0.0026 * (1 - e)
        # (final pass: where the crust stood wider than the spine its wall overhung the chamfer, a thin white strip
        # over a dark gap ahead of the collar; now its wall comes down onto the blade's flat 9 mm under the spine,
        # 0.3 mm proud, and widens no further than that foot)
        foot = 0.874 * tk + 0.0003
        sw = min((0.0058 + mass * 0.55) * (0.55 + 0.45 * e), foot + 0.0009)
        rings.append([(0.0034, ys - 0.013, z), (foot, ys - 0.009, z), (sw, ys + 0.55 * h, z), (sw * 0.62, ys + h, z),
                      (0.0, ys + h + 0.0012, z), (-sw * 0.62, ys + h, z), (-sw, ys + 0.55 * h, z), (-foot, ys - 0.009, z),
                      (-0.0034, ys - 0.013, z)])
    return solid(rings)


def bold_shard(z, L, wl, wx, lean, seed, twist=0.0):
    """ONE BOLD CRYSTAL rooted on the spine at z: a long six-sided section (wl along the blade, wx across), rising L along
       a line leaning `lean` degrees toward the point, a shoulder at 60 % and a faceted point set a little forward;
       its root 12 mm down in the crust. returns an object"""
    rnd = random.Random(seed)
    ys = spine_at(z)
    a = math.radians(lean)
    d = Vector((0.0, math.cos(a), -math.sin(a)))
    al = Vector((0.0, math.sin(a), math.cos(a)))       # along the blade, square to d (toward the guard)
    X = Vector((1.0, 0.0, 0.0))
    al, X = al * math.cos(twist) + X * math.sin(twist), X * math.cos(twist) - al * math.sin(twist)
    root = Vector((0.0, ys + 0.002, z))
    def ring(c, k, j=0.0):
        pts = [(1.0, 0.0), (0.45, 0.92), (-0.62, 0.86), (-1.0, 0.0), (-0.62, -0.86), (0.45, -0.92)]
        return [tuple(c + al * (wl * k * pu * (1 + rnd.uniform(-j, j))) + X * (wx * k * pv)) for pu, pv in pts]
    rings = [ring(root - d * 0.012, 0.8), ring(root + d * L * 0.08, 1.0), ring(root + d * L * 0.6, 0.9, 0.06)]
    tip = tuple(root + d * L - al * wl * 0.25)
    return solid(rings, tip=tip)


def ice_line(z0, z1):
    """the smaller ice line carried on along the spine to the point (kat_blade: it stretches with the blade): a low
       ridge 2.2 mm proud, sunk into the spine, easing in at z0 and out to nothing near the point"""
    N = 22
    rings = []
    for i in range(N + 1):
        z = z0 + (z1 - z0) * i / N
        _, ye, ys, tk = ksec((KZ0 - z) / KL)
        u = i / N
        e = min(1.0, u / 0.12, (1 - u) / 0.3)
        e = max(0.0, e) ** 0.8
        h = 0.0022 * e - 0.0012 * (1 - e)
        w = 0.0024 * (0.5 + 0.5 * e)
        rings.append([(w, ys - 0.0034, z), (w * 0.9, ys + 0.4 * h, z), (0.0, ys + h, z), (-w * 0.9, ys + 0.4 * h, z),
                      (-w, ys - 0.0034, z)])
    return solid(rings)


def star_guard(g):
    """THE GUARD (kat_guard; formal critic round 1: the snowflake read as a spike-ball and a sliver from the side): ONE
       designed crystal star. A six-pointed star cut like a gem: its outline pushed 8.8 mm each way, each face rising in
       facets to a ridge down every point and to a raised middle (39 mm thick at the collar, 18 mm at the tips), so it
       is chunky from every angle; round the blade's root a solid bevelled navy collar runs through it, standing out
       ahead (the habaki) and behind (into the handle's collar)"""
    cx, cy = GUARD_C
    zc = (GUARD_Z[0] + GUARD_Z[1]) / 2
    RO, RI, DE, DC, CH = 0.062, 0.031, 0.0118, 0.0255, 0.0032
    n = 6
    outline = []
    for k in range(2 * n):
        r_ = RO if k % 2 == 0 else RI
        a = math.pi / 2 + k * math.pi / n
        outline.append((cx + r_ * math.cos(a), cy + r_ * math.sin(a)))
    inset = [(cx + (x - cx) * 0.86, cy + (y - cy) * 0.86) for x, y in outline]
    bm = bmesh.new()
    F = [bm.verts.new(P(x, y, zc - DE)) for x, y in outline]
    B = [bm.verts.new(P(x, y, zc + DE)) for x, y in outline]
    Fi = [bm.verts.new(P(x, y, zc - DE - CH)) for x, y in inset]
    Bi = [bm.verts.new(P(x, y, zc + DE + CH)) for x, y in inset]
    cf, cb = bm.verts.new(P(cx, cy, zc - DC)), bm.verts.new(P(cx, cy, zc + DC))
    # the rim (the outline's band), the chamfer up to the inset, then each face's facets to the raised middle: a
    # ridge down every point
    m = 2 * n
    for k in range(m):
        kk = (k + 1) % m
        bm.faces.new([F[k], F[kk], B[kk], B[k]])
        bm.faces.new([F[k], Fi[k], Fi[kk], F[kk]]); bm.faces.new([B[kk], Bi[kk], Bi[k], B[k]])
        bm.faces.new([cf, Fi[kk], Fi[k]]); bm.faces.new([cb, Bi[k], Bi[kk]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    fold(g, 'kat_guard_wzN__star', bm)
    # the collar: an eight-sided bevelled sleeve round the blade's root, through the star
    z, ye, ys, tk = ksec(0.0)
    ym = (ye + ys) / 2
    def octo(z_, a_, b_):
        return [(a_ * math.cos(math.pi / 8 + k * math.pi / 4), ym + b_ * math.sin(math.pi / 8 + k * math.pi / 4), z_) for k in range(8)]
    # (a fitted habaki: narrow at its front, swelling to meet the star; formal round 2 read a box ring)
    col = solid([octo(-0.182, 0.0104, 0.0318), octo(-0.176, 0.0122, 0.0352), octo(-0.166, 0.0138, 0.0384),
                 octo(-0.1505, 0.0142, 0.0392)])
    g.put('kat_guard_wzN__cord', soft(col, 0.0018, seg=2, angle=25))


def tsuka(g):
    """THE HANDLE: a frost-white wrapped oval grip, a little waisted (kat_tsuka), crossed by ice-blue bindings in the
       katana's diamond wrap (kat_trims: tilted cord loops, crossing in X's on the flanks with white diamonds between),
       an ice-blue collar at the guard and a cap at the end (kat_tsuka), the glowing ice bead in the cap"""
    # (the flicker rule, gun_zfix: on the katana's 3.9-stud rack 0.02 studs is 5 mm, so a face lying within 5 mm over
    # another of a different look, facing the same way, is a flicker pair. The cords stand 5.6 mm proud of the wrap,
    # which sits in deep diamond windows between them, as a real tsuka's ito does over its hishigami)
    cy = 0.002
    RX, RY = 0.0137, 0.0177
    PROUD, SUNK = 0.006, 0.0022
    Z0, Z1 = GUARD_Z[0] + 0.0085, 0.106
    n = 16
    def oval(z, k, rx=RX, ry=RY):
        return [(rx * k * math.cos(2 * math.pi * i / n + math.pi / n), cy + ry * k * math.sin(2 * math.pi * i / n + math.pi / n), z) for i in range(n)]
    zs = [Z0 + (Z1 - Z0) * i / 12 for i in range(13)]
    waist = lambda z: 1 - 0.055 * math.sin(math.pi * (z - Z0) / (Z1 - Z0))
    # (an eight-sided wrap, flat-shaded: the white diamonds between the cords lie flat like cloth; on a round wrap
    # they bulged like eggs in cups, critic round 6)
    # (formal critic round 1: the diamonds still read as puffed pebbles; the wrap is a chamfered rectangle now, its
    # flanks and top single flat faces, so every diamond window shows one flat plane)
    cr = lambda z, k: [(x_ * RX * k, cy + y_ * RY * k, z) for x_, y_ in
                       ((1.0, -0.6), (1.0, 0.6), (0.6, 1.0), (-0.6, 1.0), (-1.0, 0.6), (-1.0, -0.6), (-0.6, -1.0), (0.6, -1.0))]
    core = solid([cr(z, waist(z)) for z in zs])
    fold(g, 'kat_tsuka_wzA__wrap', ev_bm(core))
    # the bindings: tilted cord loops round the grip in crossing pairs
    A = math.radians(38)
    pitch = 0.0358
    loops = []
    for i in range(6):
        zc = -0.0995 + pitch * i
        for sgn in (-1, 1):
            a = sgn * A
            ca, sa = math.cos(a), math.sin(a)
            k = waist(zc)
            def lring(rx, ry, off):
                # an oval in the loop's tilted plane (x across, the tilted y), pushed `off` along its normal
                out = []
                for j in range(n):
                    th = 2 * math.pi * j / n + math.pi / n
                    x, yy = rx * math.cos(th), ry * math.sin(th)
                    out.append((x, cy + yy * ca + off * sa, zc - yy * sa + off * ca))
                return out
            w = 0.0042
            ro = (RX * k + PROUD, (RY * k + PROUD) / ca)
            ri = (RX * k - SUNK, (RY * k - SUNK) / ca)
            bm = bmesh.new()
            O0 = [bm.verts.new(P(*p)) for p in lring(ro[0], ro[1], -w)]
            O1 = [bm.verts.new(P(*p)) for p in lring(ro[0], ro[1], w)]
            I0 = [bm.verts.new(P(*p)) for p in lring(ri[0], ri[1], -w)]
            I1 = [bm.verts.new(P(*p)) for p in lring(ri[0], ri[1], w)]
            for j in range(n):
                jj = (j + 1) % n
                bm.faces.new([O0[j], O0[jj], O1[jj], O1[j]]); bm.faces.new([I0[j], I1[j], I1[jj], I0[jj]])
                bm.faces.new([O0[j], I0[j], I0[jj], O0[jj]]); bm.faces.new([O1[j], O1[jj], I1[jj], I1[j]])
            loops.append(_obj(bm, 'loop'))
    o = union(loops[0], *loops[1:])
    g.put('kat_trims_wzN__cord', soft(o, 0.0009, seg=1, angle=40))
    # the collar at the guard (fuchi) and the cap (kashira), ice blue; the bead
    FX_, FY_ = RX + PROUD + 0.0009, RY + PROUD + 0.0009      # the collar and the cap: as wide as the cords
    fu = solid([oval(GUARD_Z[1] - 0.004, 1.0, FX_, FY_), oval(GUARD_Z[1] + 0.0075, 1.0, FX_, FY_), oval(GUARD_Z[1] + 0.0115, 0.9, FX_, FY_)])
    g.put('kat_tsuka_wzN__cord', soft(fu, 0.001, seg=1))
    ka = solid([oval(Z1 - 0.006, 0.9, FX_, FY_), oval(Z1 - 0.002, 1.0, FX_, FY_), oval(Z1 + 0.011, 1.0, FX_, FY_), oval(Z1 + 0.016, 0.8, FX_, FY_)])
    g.put('kat_tsuka_wzN__cord', soft(ka, 0.0012, seg=1))
    bz0 = Z1 + 0.009
    m = 8
    rg = lambda r_, z_, t_: [(r_ * math.cos(2 * math.pi * i / m + t_), cy + r_ * math.sin(2 * math.pi * i / m + t_), z_) for i in range(m)]
    bead = solid([rg(0.0118, bz0, 0.0), rg(0.0176, bz0 + 0.0125, 0.39), rg(0.0128, bz0 + 0.0235, 0.0)], tip=(0.0, cy, bz0 + 0.036))
    fold(g, 'kat_tsuka_wzN__glow', ev_bm(bead))


def katana_hoarfrost():
    """HOARFROST (high tier, legendary): see the file's header"""
    import gun_set
    base = gun_set.BUILD['katana']()
    gunkit.use_style('C')
    g = XGun('w_katana@katana_hoarfrost')
    g.spots = dict(base.spots)
    g.slot('ice', ICE); g.slot('frost', FROST); g.slot('star', STAR); g.slot('wrap', WRAP); g.slot('cord', CORD)
    g.slot('glow', GLOW, 'n')
    ice_blade(g)
    # the spine (formal critic round 1: the crystals looked stuck on and repeated, one hex prism randomly scaled in
    # even clumps): ONE bevelled ice crust fused along the spine with four bold crystals growing out of it, each its own
    # shape, stepping down in size from the guard toward the point (frost_spikes: the flourish blooms it), and a
    # smaller ice line carried on to the point (kat_blade: it stretches with the blade)
    # (formal round 2: four even single shards read as pegs; all three critics: bigger, clustered, uneven, swept back,
    # growing out of a frost mass) two clusters by the guard rise from swellings of the crust that wrap over the
    # spine, mixed lengths and leans, the biggest by the guard breaking the outline; a small cluster near the point
    # rides on the ice line (kat_blade: it stretches with the blade)
    crust = frost_crust(-0.168, -0.47, 0.0048, 0.0024, bumps=((-0.215, 0.0048, 0.034), (-0.352, 0.0036, 0.026)))
    A = [bold_shard(-0.207, 0.088, 0.0142, 0.0098, 34, 1, 0.12), bold_shard(-0.233, 0.06, 0.0115, 0.0082, 50, 2, -0.3),
         bold_shard(-0.184, 0.046, 0.0098, 0.0072, 18, 3, 0.35), bold_shard(-0.252, 0.034, 0.0085, 0.0064, 62, 4, 0.25)]
    B = [bold_shard(-0.346, 0.056, 0.0112, 0.0080, 40, 5, -0.18), bold_shard(-0.366, 0.036, 0.0092, 0.0068, 56, 6, 0.3),
         bold_shard(-0.33, 0.026, 0.0078, 0.0058, 24, 7, -0.35)]
    g.put('frost_spikes_wzN__frost', soft(union(crust, *A, *B), 0.0011, seg=1, angle=28))
    C = [bold_shard(-0.625, 0.028, 0.0078, 0.0055, 44, 8, 0.15), bold_shard(-0.641, 0.018, 0.0064, 0.0047, 58, 9, -0.3)]
    fold(g, 'kat_blade_wzN__frost', ev_bm(union(ice_line(-0.455, -0.8), *C)))
    star_guard(g)
    tsuka(g)
    return g.done()


# ================================================================================================ KNIFE: Snowman
# THE SNOWMAN'S LAYOUT (formal critic round 1): a snow-drift guard (z -0.0415 .. -0.014) the body melts into; two
# clean balls stacked with a crisp crease (no neck); his face turned round the handle to PHI and tipped up, so it looks
# back at the first-person camera (which sees the knife from about 103 deg round the handle, 33 deg off its axis: the
# viewmodel pose in Weapons.luau) and still shows in the shop's side view (from -x, 180 deg)
ZB, RB = 0.0005, 0.0222        # (final pass: narrower, the balls and the collar blended into one sculpt)
ZH, RH = 0.0325, 0.0178
PHI = math.radians(125)
LOOK_UP = math.tan(math.radians(36))   # (formal round 2: the face still hid behind the hat in first person; it now
                                       # looks up the handle toward the camera, the hat tipped back off it)
COLLAR = ((0.0, -0.002, -0.028), 0.0262, 0.0098, 0.0058)   # the packed-snow collar: centre, radius, half thickness, round


def _rcyl(c, a, R, H, rr):
    """a rounded cylinder: centre c, axis a, radius R, half height H, its edges rounded rr"""
    c = np.asarray(c, float); a = np.asarray(a, float) / np.linalg.norm(a)
    def f(p):
        q = p - c
        h = q @ a
        rad = np.sqrt(np.maximum((q * q).sum(-1) - h * h, 0.0))
        dx = rad - R + rr; dy = np.abs(h) - H + rr
        return np.minimum(np.maximum(dx, dy), 0.0) + np.sqrt(np.maximum(dx, 0) ** 2 + np.maximum(dy, 0) ** 2) - rr
    return f


def _rbox(c, h, r):
    """a rounded box: centre c, half sizes h, edges rounded r"""
    c = np.asarray(c, float); h = np.asarray(h, float)
    def f(p):
        q = np.abs(p - c) - (h - r)
        return np.sqrt((np.maximum(q, 0) ** 2).sum(-1)) + np.minimum(q.max(-1), 0.0) - r
    return f


def _gem(c, r, seed, n=10, jit=0.06, wob=0.12):
    """a coal lump: a convex polyhedron of n evenly spread planes, each turned a little (clear facets, never two alike)"""
    rnd = np.random.RandomState(seed)
    k = np.arange(n) + 0.5
    ph, th = np.arccos(1 - 2 * k / n), math.pi * (1 + 5 ** 0.5) * k
    N = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1) + rnd.normal(scale=wob, size=(n, 3))
    N /= np.linalg.norm(N, axis=1)[:, None]
    rr = r * (1 + rnd.uniform(-jit, jit, size=n))
    c = np.asarray(c, float)
    return lambda p: ((p - c) @ N.T - rr).max(-1)


def face_frame():
    """his face's frame: look (out of the face, tipped up 20 deg), up (toward his hat), side"""
    L = np.array([math.cos(PHI), math.sin(PHI), LOOK_UP]); L /= np.linalg.norm(L)
    up = np.array([0.0, 0.0, 1.0]) - L * L[2]; up /= np.linalg.norm(up)
    return L, up, np.cross(L, up)


def snowman_field():
    """THE SNOWMAN'S SKIN (one moulded piece, painted by part): the snow-drift guard with its drips, the body ball
       melted into it, the head stacked on the body with a crisp crease, faceted coal (three buttons, two eyes, a
       five-pebble smile) and a tiny carrot. returns (labels, cls, field, tips)"""
    import sdf_kit as S
    # (formal round 2: the drift read as a box or a marshmallow; all three critics: a deliberate packed-snow collar the
    # blade seats into, with a clean rim and two or three big icicles growing out of it) a thick round snow collar,
    # pressed by hand (a gentle unevenness, its rim crisp and rounded), three big tapered icicles growing out of its
    # lower rim with a fillet
    cc, cR, cH, cr = COLLAR
    base_c = _rcyl(cc, (0, 0, 1), cR, cH, cr)
    def collar(p, f=base_c):
        return f(p) - 0.00045 * (np.sin(260 * p[:, 0] + 0.7) * np.sin(230 * p[:, 1] + 1.9) + 0.6 * np.sin(410 * p[:, 1] + 3.1 * np.sign(p[:, 0])))
    icicles, tips = [], []
    for ang, dz, L_, r0 in ((-104, 0.0025, 0.0205, 0.0058), (-76, -0.0035, 0.0158, 0.005), (-52, 0.0015, 0.0118, 0.0044)):
        a_ = math.radians(ang)
        x, y = cR * 0.84 * math.cos(a_), cc[1] + cR * 0.84 * math.sin(a_)
        d = np.array([math.cos(a_) * 0.25, -1.0, 0.0]); d /= np.linalg.norm(d)
        p0 = np.array([x, y, cc[2] + dz]); p1 = p0 + d * L_
        icicles.append(S.capsule(tuple(p0), tuple(p1), r0, 0.00045))
        tips.append(tuple(p1 + d * 0.00045))
    ice_ = S.union(*icicles)
    drift = collar
    body = S.ellipsoid((0, 0, ZB), (RB, RB, RB))
    head = S.ellipsoid((0, 0, ZH), (RH, RH, RH))
    snow = S.union(S.union(drift, body, k=0.0105), head, k=0.0042)
    snow_ice = S.union(snow, ice_, k=0.0032)
    L, up, side = face_frame()
    hc = np.array([0.0, 0.0, ZH]); bc = np.array([0.0, 0.0, ZB])
    def on(c, R, d, proud):
        d = np.asarray(d, float); d = d / np.linalg.norm(d)
        return tuple(c + d * (R + proud))
    coal_parts = []
    FD = np.array([math.cos(PHI), math.sin(PHI), 0.0])
    for k, el in enumerate((-4, -32)):    # (two, small and low: three read as a second face)
        e = math.radians(el)
        coal_parts.append(_gem(on(bc, RB, FD * math.cos(e) + np.array([0, 0, math.sin(e)]), 0.0009), 0.0028, seed=3 + k, n=12, jit=0.03, wob=0.06))
    # (regular faceted pebbles, round 9's irregular ones read as angry wedges and a zigzag)
    for k, a in enumerate((-0.37, 0.37)):
        coal_parts.append(_gem(on(hc, RH, L + side * a + up * 0.36, 0.0009), 0.0027, seed=9 + k, n=12, jit=0.02, wob=0.04))
    for k, a in enumerate((-0.46, -0.23, 0.0, 0.23, 0.46)):
        coal_parts.append(_gem(on(hc, RH, L + side * a + up * (-0.44 + 0.13 * (a / 0.46) ** 2), 0.0007), 0.0015, seed=14 + k, n=12, jit=0.02, wob=0.04))
    coal = S.union(*coal_parts)
    nd = L - up * 0.08; nd /= np.linalg.norm(nd)
    nb = on(hc, RH, L + up * 0.0, -0.002)
    nt = tuple(np.add(nb, nd * 0.0135))
    carrot = S.capsule(nb, nt, 0.003, 0.001)
    whole = S.union(snow_ice, coal, k=0.0008)
    whole = S.union(whole, carrot, k=0.0012)
    labels = ['snow', 'coal', 'carrot', 'icicle']
    comps = [snow, coal, carrot, ice_]
    def cls(p):
        return np.argmin(np.stack([c(p) for c in comps], 0), 0)
    return labels, cls, whole, tips + [nt]


def scarf(g):
    """THE SCARF, built by hand (formal critic round 1: the moulded one read as a noodly wobble with a melted knot): a
       clean knit band sitting in the crease, 28 crisp ribs round it, a little askew; a flat tail folding out from under
       it and lying down his side on the body (its underside just meets the snow: a visible contact edge), ending in
       four flat strands of fringe. One solid (exact unions)"""
    d_ = ZH - ZB
    zi = ZB + (d_ * d_ + RB * RB - RH * RH) / (2 * d_)         # the crease's height
    tilt = math.radians(6)
    def tl(x, y, z):   # tipped about x round the crease's centre
        yy, zz = y, z - zi
        return (x, yy * math.cos(tilt) - zz * math.sin(tilt), zi + yy * math.sin(tilt) + zz * math.cos(tilt))
    # (formal round 2: 28 fine pleats read as a bottle cap; two thick rolled folds with a crease between)
    K, H = 72, 0.0039
    sec = [(r_ * 0.9, h_) for r_, h_ in ((0.0112, -H), (0.0174, -H), (0.0193, -0.74 * H), (0.0199, -0.38 * H), (0.0187, -0.03 * H),
                                          (0.0185, 0.07 * H), (0.0194, 0.42 * H), (0.0189, 0.78 * H), (0.0172, H), (0.0112, H))]
    bm = bmesh.new()
    rings = []
    for k in range(K):
        th = 2 * math.pi * k / K
        ring = []
        for j_, (r_, h_) in enumerate(sec):
            rr_ = r_ * (1 + 0.012 * math.sin(3 * th + 0.8))
            ring.append(bm.verts.new(P(*tl(rr_ * math.cos(th), rr_ * math.sin(th), zi + h_))))
        rings.append(ring)
    m = len(sec)
    for k in range(K):
        A_, B_ = rings[k], rings[(k + 1) % K]
        for j_ in range(m):
            jj = (j_ + 1) % m
            bm.faces.new([A_[j_], B_[j_], B_[jj], A_[jj]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    band = _obj(bm, 'band')
    # the tail: down his side at PHI + 58 deg, a flat strip 9.6 mm wide and 2.6 mm thick lying on the body
    ps = PHI + math.radians(58)
    bc = Vector((0.0, 0.0, ZB))
    def on_body(z, a, lift):
        dz = z - ZB
        rr_ = math.sqrt(max(RB * RB - dz * dz, 1e-9))
        n_ = Vector((math.cos(a) * rr_, math.sin(a) * rr_, dz)).normalized()
        return bc + n_ * (RB + lift), n_
    path = [(zi + 0.0015, 0.0), (zi - 0.004, 0.002), (zi - 0.0095, 0.004), (zi - 0.016, 0.006), (zi - 0.0225, 0.008)]
    W2, T = 0.0047, 0.0029
    srings = []
    pts = [on_body(z, ps + da, T * 0.5 - 0.0003) for z, da in path]
    pts[0] = (pts[0][0] - pts[0][1] * 0.004, pts[0][1])        # (its root tucked under the band)
    for i_, (c, n_) in enumerate(pts):
        tg = (pts[min(i_ + 1, len(pts) - 1)][0] - pts[max(i_ - 1, 0)][0]).normalized()
        ac = tg.cross(n_).normalized(); nn = ac.cross(tg).normalized()
        wk = W2 * (1 - 0.22 * i_ / (len(pts) - 1))              # (draped: it narrows as it hangs)
        srings.append([tuple(c + ac * wk * su + nn * T * 0.5 * sv) for su, sv in ((1, -1), (1, 1), (-1, 1), (-1, -1))])
    parts = [solid(srings)]
    # the fringe: four flat strands from the tail's end, small gaps between, lying on the body as the tail does
    c_end, n_end = pts[-1]
    tg = (pts[-1][0] - pts[-2][0]).normalized()
    ac = tg.cross(n_end).normalized()
    for q in (-1.5, -0.5, 0.5, 1.5):
        sr = []
        for s_ in (-0.0009, 0.0062):
            cc = c_end + ac * q * 0.0021 + tg * s_
            nn_ = (cc - bc).normalized()
            cc = bc + nn_ * (RB + T * 0.42 - 0.0003)
            sr.append([tuple(cc + ac * 0.0008 * su + nn_ * T * 0.38 * sv) for su, sv in ((1, -1), (1, 1), (-1, 1), (-1, -1))])
        parts.append(solid(sr))
    g.put('grip_wzN__scarf', union(band, *parts))


def top_hat(g, k=0.8):
    """THE TOP HAT (the pommel): crisp hard surface, deep navy, brim and crown one colour, the red band a step proud.
       ONE lathe, k times round 8's size (formal critic round 1: a little smaller); the band's faces split off as their
       own piece (one solid in two colours: no face over another). Tipped 5 deg, the brim's underside sunk into his
       head's crown"""
    back = Vector((-math.cos(PHI), -math.sin(PHI), 0.0))
    a = (Vector((0.0, 0.0, 1.0)) + back * math.tan(math.radians(24))).normalized()
    u = Vector((0.0, 0.0, 1.0)).cross(a); u = u.normalized() if u.length > 1e-6 else Vector((1.0, 0.0, 0.0)); v = a.cross(u)
    o = Vector((0.0, 0.0, ZH)) + a * (RH - 0.0052 * k)
    prof = [(0.0, 0.0), (0.0196, 0.0), (0.0214, 0.0008), (0.0218, 0.0018), (0.0212, 0.0029), (0.0152, 0.0026),
            (0.0153, 0.0094), (0.0144, 0.0096), (0.0147, 0.0322), (0.0136, 0.0338), (0.0, 0.0338)]
    prof = [(r_ * k, h_ * k) for r_, h_ in prof]
    BAND = (5, 6)
    n = 28
    bm = bmesh.new()
    rings = []
    for r_, h_ in prof:
        if r_ < 1e-7:
            rings.append([bm.verts.new(P(*(o + a * h_)))])
        else:
            rings.append([bm.verts.new(P(*(o + a * h_ + (u * math.cos(2 * math.pi * q / n) + v * math.sin(2 * math.pi * q / n)) * r_))) for q in range(n)])
    band_f = []
    for i_, (A_, B_) in enumerate(zip(rings, rings[1:])):
        for q in range(n):
            qq = (q + 1) % n
            if len(A_) == 1: f = bm.faces.new([A_[0], B_[qq], B_[q]])
            elif len(B_) == 1: f = bm.faces.new([A_[q], A_[qq], B_[0]])
            else: f = bm.faces.new([A_[q], A_[qq], B_[qq], B_[q]])
            f.smooth = abs(prof[i_ + 1][0] - prof[i_][0]) < 0.6 * abs(prof[i_ + 1][1] - prof[i_][1]) + 1e-9
            if i_ in BAND: band_f.append(f)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.faces.index_update()
    bi = {f.index for f in band_f}
    for slot, keep in (('hat', False), ('band', True)):
        b2 = bm.copy(); b2.faces.ensure_lookup_table()
        bmesh.ops.delete(b2, geom=[b2.faces[q] for q in range(len(b2.faces)) if (q in bi) != keep], context='FACES')
        b2.normal_update()
        me = bpy.data.meshes.new('tmp'); b2.to_mesh(me); b2.free()
        g._bm('grip_wzN__' + slot).from_mesh(me)
        bpy.data.meshes.remove(me)
    bm.free()


def knife_frost(g):
    """THE BLADE'S WINTER (formal round 2: the blade read as a stock bowie painted blue; two critics: frost crystals
       along the spine, a proper seat): a steel ferrule the blade seats in, half sunk into the snow collar; a frost bead
       along the spine over the sawback, wrapping over the spine's edges into the flats (no lip), with five crystals
       growing out of it, swept toward the point, mixed sizes"""
    ZG0 = -0.036
    # the ferrule: an eight-sided bevelled sleeve round the blade's root
    def oc(z, a_, b_):
        return [(a_ * math.cos(math.pi / 8 + k * math.pi / 4), -0.0008 + b_ * math.sin(math.pi / 8 + k * math.pi / 4), z) for k in range(8)]
    fer = solid([oc(-0.0488, 0.0052, 0.0196), oc(-0.0478, 0.0062, 0.0214), oc(-0.0362, 0.0062, 0.0214)])
    g.put('guard_wzN__ferrule', soft(fer, 0.0012, seg=2, angle=25))
    # the frost bead and its crystals (the spine's flat run: y 0.0166 from the guard to 56 mm ahead)
    H = 0.0166
    rings = []
    N = 16
    z0, z1 = ZG0 - 0.012, ZG0 - 0.062
    for i in range(N + 1):
        u = i / N
        z = z0 + (z1 - z0) * u
        e = min(1.0, u / 0.15, (1 - u) / 0.2)
        e = max(e, 0.0)
        h = 0.0024 * e - 0.001 * (1 - e)
        rings.append([(0.0026, H - 0.0045, z), (0.0047, H - 0.0011, z), (0.0034, H + 0.65 * h, z), (0.0, H + h + 0.0006, z),
                      (-0.0034, H + 0.65 * h, z), (-0.0047, H - 0.0011, z), (-0.0026, H - 0.0045, z), (0.0, H - 0.0068, z)])
    bead = solid(rings)      # (its hidden underside a V, never a flat lying over the blade's own faces: the flicker rule)
    parts = []
    rnd = random.Random(31)
    for k, (zz, L, w, lean, tw) in enumerate(((-0.054, 0.0105, 0.0032, 38, 0.2), (-0.063, 0.0072, 0.0026, 50, -0.3),
                                               (-0.075, 0.0088, 0.0029, 42, 0.35), (-0.084, 0.0055, 0.0022, 56, -0.2),
                                               (-0.0465, 0.006, 0.0023, 28, 0.0))):
        a = math.radians(lean)
        d = Vector((0.0, math.cos(a), -math.sin(a))); al = Vector((0.0, math.sin(a), math.cos(a))); X = Vector((1.0, 0.0, 0.0))
        al, X = al * math.cos(tw) + X * math.sin(tw), X * math.cos(tw) - al * math.sin(tw)
        root = Vector((0.0, H + 0.0012, zz))
        def ring(c, k_):
            return [tuple(c + al * (w * 1.5 * k_ * pu) + X * (w * k_ * pv)) for pu, pv in
                    ((1.0, 0.0), (0.45, 0.92), (-0.62, 0.86), (-1.0, 0.0), (-0.62, -0.86), (0.45, -0.92))]
        parts.append(solid([ring(root - d * 0.004, 0.8), ring(root + d * L * 0.1, 1.0), ring(root + d * L * 0.6, 0.88)],
                           tip=tuple(root + d * L - al * w * 0.3)))
    g.put('blade_wzN__icicle', union(bead, *parts))


def knife_snowman():
    """SNOWMAN (basic tier, rare): see the file's header"""
    import gun_set
    import sdf_kit as S
    base = gun_set.BUILD['knife']()
    gunkit.use_style('C')
    g = XGun('w_knife@knife_snowman')
    g.spots = dict(base.spots)
    g.slot('isteel', ISTEEL); g.slot('iedge', 'bfeefc'); g.slot('ifull', '4f92c4'); g.slot('ferrule', '3f6f9a')
    g.slot('snow', SNOW); g.slot('scarf', SCARF); g.slot('coal', COAL); g.slot('carrot', CARROT); g.slot('hat', HAT)
    g.slot('band', SCARF); g.slot('icicle', 'a9d8f2')
    # the live knife's blade as it is, in ice-blue steel with a frosted spine (its finger guard gives way to the drift)
    swap = {'steel': 'isteel', 'edge': 'iedge', 'fuller': 'ifull'}
    for (node, slot), bm in base.pieces.items():
        if node.split('_wz')[0] != 'blade': continue
        g.pieces[(node, swap[slot])] = bm.copy()
    labels, cls, field, tips = snowman_field()
    zone = {'snow': 'wzA', 'coal': 'wzN', 'carrot': 'wzN', 'icicle': 'wzN'}
    node = {'snow': 'grip', 'coal': 'grip', 'carrot': 'grip', 'icicle': 'guard'}
    for lab, bm in S.mesh_paint(field, cls, labels, (-0.036, -0.062, -0.05), (0.036, 0.036, 0.076),
                                h=0.0008, tris=5200, name='snowman', hold=tips, seam_k=0.6).items():
        g.pieces[('%s_%s' % (node[lab], zone[lab]), lab)] = bm
    scarf(g)
    top_hat(g)
    knife_frost(g)
    return g.done()


SKINS = {'katana@katana_hoarfrost': katana_hoarfrost, 'knife@knife_snowman': knife_snowman}


# ================================================================================================ the renders
def _vm(wid):
    import re
    here = os.path.dirname(os.path.abspath(__file__))
    src = open(os.path.join(here, '..', '..', 'roblox', 'src', 'shared', 'Weapons.luau'), encoding='utf8').read()
    for m in re.finditer(r'\n\t(\w+) = \{\n\t\tid = "(\w+)"(.*?)\n\t\},', src, re.S):
        if m.group(2) != wid: continue
        v = re.search(r'vm = \{ p = Vector3\.new\(([^)]*)\) \* S, r = Vector3\.new\(([^)]*)\), s = ([\d.]+)', m.group(3))
        if v: return [float(x) for x in v.group(1).split(',')], [float(x) for x in v.group(2).split(',')], float(v.group(3))
    return [0.2, -0.2, -0.38], [0, 0.04, 0], 0.7


def render_views(glb, prefix, wid, W=900, H=560):
    """the textured model (a Route T glb) at gun-card size on a neutral dark ground: <prefix>_front.png (the left side,
       flat on), _34.png (three-quarter), _inhand.png (the game's first-person pose), _card.png (the three plus a
       close-up of the hero part, 2 x 2)"""
    C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    def scene():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48; sc.cycles.use_denoising = True
        sc.render.resolution_x, sc.render.resolution_y = W, H
        sc.render.film_transparent = True
        sc.view_settings.view_transform = 'Standard'
        w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
        w.node_tree.nodes['Background'].inputs[0].default_value = (0.72, 0.76, 0.84, 1)
        w.node_tree.nodes['Background'].inputs[1].default_value = 0.6
        bpy.ops.import_scene.gltf(filepath=glb)
        root = bpy.data.objects.new('root', None); sc.collection.objects.link(root)
        for o in list(sc.objects):
            if o.parent is None and o is not root: o.parent = root
        for m in bpy.data.materials:
            if not m.use_nodes: continue
            b = m.node_tree.nodes.get('Principled BSDF')
            if b is None: continue
            em = b.inputs.get('Emission Strength')
            if em is not None and em.default_value > 0.0:
                em.default_value = 1.6
            # (gloss on the ice and steel: in the game, give these slots a glossy material, e.g. Glass or Ice with
            # some Reflectance; the rest stays matte)
            nm = m.name.split('.')[0]
            ice = nm in ('ice', 'frost', 'isteel', 'iedge', 'ifull', 'icicle')
            glossy = ice or nm in ('hat', 'ferrule')
            b.inputs['Roughness'].default_value = 0.1 if ice else (0.2 if glossy else 0.55)
            if glossy and b.inputs.get('Specular IOR Level') is not None: b.inputs['Specular IOR Level'].default_value = 0.8
            if ice:   # (Glass-like: a little see-through, as the FX notes ask of the game)
                tw = b.inputs.get('Transmission Weight')
                if tw is not None: tw.default_value = 0.22
                b.inputs['IOR'].default_value = 1.31
        return sc, root
    def sun(sc, rot, e, ang=0.2):
        d = bpy.data.lights.new('s', 'SUN'); d.energy = e; d.angle = ang
        o = bpy.data.objects.new('s', d); o.rotation_euler = rot; sc.collection.objects.link(o)
    def cam(sc, loc, look, ortho=None, fov=40):
        from mathutils import Euler
        cd = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', cd); sc.collection.objects.link(o)
        o.location = loc
        f = (Vector(look) - Vector(loc)).normalized(); up = Vector((0, 0, 1))
        r = f.cross(up).normalized(); u = r.cross(f)
        o.rotation_euler = Matrix((r, u, -f)).transposed().to_euler()
        if ortho: cd.type = 'ORTHO'; cd.ortho_scale = ortho
        else: cd.sensor_fit = 'VERTICAL'; cd.angle_y = math.radians(fov)
        cd.clip_start = 0.005; cd.clip_end = 50
        sc.camera = o
    def bounds(root):
        lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
        for o in root.children_recursive:
            if o.type != 'MESH': continue
            for v in o.data.vertices:
                p = o.matrix_world @ v.co
                lo = Vector(map(min, lo, p)); hi = Vector(map(max, hi, p))
        return lo, hi
    def shoot(path, crop=False):
        r = bpy.context.scene.render
        r.filepath = path
        if crop:
            r.resolution_x, r.resolution_y = round(W / 0.58), round(H / 0.66)
            r.use_border = True; r.use_crop_to_border = True
            r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0.42, 1.0, 0.0, 0.66
        bpy.ops.render.render(write_still=True)
    def ground(path):
        im = bpy.data.images.load(path)
        w_, h_ = im.size
        px = np.array(im.pixels[:], dtype=np.float32).reshape(h_, w_, 4)
        bpy.data.images.remove(im)
        yy, xx = np.mgrid[0:h_, 0:w_]
        v = 1 - 0.35 * (((xx - w_ / 2) / w_) ** 2 + ((yy - h_ * 0.55) / h_) ** 2)
        bg = np.stack([0.085 * v, 0.09 * v, 0.105 * v], -1)
        a = px[..., 3:4]
        out = np.concatenate([px[..., :3] * a + bg * (1 - a), np.ones_like(a)], -1)
        canvas = np.zeros((H, W, 4), np.float32); canvas[..., :3] = bg[:1, :1]; canvas[..., 3] = 1
        hh, ww = min(H, h_), min(W, w_)
        canvas[:hh, :ww] = out[:hh, :ww]
        return canvas
    def save(arr, path):
        im = bpy.data.images.new('o', arr.shape[1], arr.shape[0], alpha=False)
        im.pixels.foreach_set(arr.ravel()); im.filepath_raw = path; im.file_format = 'PNG'; im.save()
        bpy.data.images.remove(im)
    from mathutils import Euler
    out = {}
    tmp = prefix + '_tmp.png'
    # front: the left side flat on (muzzle to the left)
    sc, root = scene(); lo, hi = bounds(root); mid = (lo + hi) / 2; L = hi.y - lo.y; Hh = hi.z - lo.z
    sun(sc, Euler((math.radians(55), 0, math.radians(-100))), 3.2); sun(sc, Euler((math.radians(70), 0, math.radians(80))), 0.9)
    cam(sc, mid + Vector((-3, 0, 0)), mid, ortho=max(L * 1.1, Hh * 1.1 * W / H))
    shoot(tmp); out['front'] = ground(tmp)
    # three-quarter, from the front left and above, pulled back until the whole weapon sits inside the frame's
    # middle 90 % (a long katana ran off the edge at a fixed distance)
    sc, root = scene()
    sun(sc, Euler((math.radians(50), 0, math.radians(-40))), 3.2); sun(sc, Euler((math.radians(65), 0, math.radians(140))), 1.0)
    from bpy_extras.object_utils import world_to_camera_view
    corners = [o.matrix_world @ v.co for o in root.children_recursive if o.type == 'MESH' for v in list(o.data.vertices)[::7]]
    k = 0.75
    for _ in range(12):
        cam(sc, mid + Vector((-0.62, 0.68, 0.36)) * L * k, mid, fov=34)
        bpy.context.view_layer.update()
        pts = [world_to_camera_view(sc, sc.camera, c) for c in corners]
        span = max(max(abs(p.x - 0.5), abs(p.y - 0.5)) for p in pts)
        if 0.4 <= span <= 0.45: break
        bpy.data.objects.remove(sc.camera, do_unlink=True)
        k *= span / 0.43
    shoot(tmp); out['34'] = ground(tmp)
    # in hand: the game's viewmodel pose (Weapons.luau vm p / r / s), the camera at the eye
    p, r, s = _vm(wid)
    rot = Matrix.Rotation(r[0], 4, 'X') @ Matrix.Rotation(r[1], 4, 'Y') @ Matrix.Rotation(r[2], 4, 'Z')
    sc, root = scene()
    # (the glb's root is in Blender's frame: weapon frame -> Blender is C; the hold is a weapon-frame matrix)
    root.matrix_world = C @ (Matrix.Translation(Vector(p)) @ rot @ Matrix.Scale(s, 4)) @ C.inverted()
    sun(sc, Euler((math.radians(35), 0, math.radians(20))), 3.2); sun(sc, Euler((math.radians(60), 0, math.radians(-150))), 0.8)
    cam(sc, Vector((0, 0, 0)), Vector((0, 1, 0)), fov=70)
    shoot(tmp, crop=True); out['inhand'] = ground(tmp)
    # a close-up of the hero part: the guard and the first cluster (katana), the snowman (knife)
    sc, root = scene()
    sun(sc, Euler((math.radians(50), 0, math.radians(-35))), 3.2); sun(sc, Euler((math.radians(65), 0, math.radians(150))), 1.0)
    if wid == 'katana':
        f = P(0.0, 0.01, -0.19)
        cam(sc, f + Vector((-0.2, 0.14, 0.09)), f, fov=34)
    else:
        f = P(-0.006, 0.0, 0.035)
        cam(sc, f + Vector((-0.17, 0.07, 0.07)), f, fov=34)
    shoot(tmp); out['close'] = ground(tmp)
    if os.path.exists(tmp): os.remove(tmp)
    for k in ('front', '34', 'inhand'): save(out[k], '%s_%s.png' % (prefix, k))
    top = np.concatenate([out['34'], out['inhand']], 1); bot = np.concatenate([out['front'], out['close']], 1)
    save(np.concatenate([bot, top], 0), prefix + '_card.png')
    print('RENDERED', prefix)


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if argv and argv[0] == 'render':      # render <K.glb> <out_prefix> <wid>
        render_views(argv[1], argv[2], argv[3])
