# CHRISTMAS SKINS, PAIR B (4 Dec 2026; the owner: "various skins instead of a set", one theme a skin, two colours + one
# accent, BIG sculpted add-ons fused into the weapon, textures for the material reads, no text). Two of the eight
# approved concepts (side-session-notes/.../event-xmas/xmas-skins-concept-8.jpg; style brief XMAS-STYLE-BRIEF.md):
#   katana@katana_hoarfrost  HOARFROST  legendary  high tier: a full remodel plus effects. A katana of clear blue ice:
#                                                  a faceted ice blade (big crystal facets, a deep core ramping to a
#                                                  bright inner glow at the edge, soft frost by the guard) with a glowing
#                                                  cyan edge (Neon); a hoarfrost ridge along the first half of the spine
#                                                  with three clusters of crystals growing out of it, much bigger by the
#                                                  guard, two of them glowing (node frost_spikes: its own piece, so the
#                                                  draw flourish can bloom it); a snowflake guard of ridged crystal
#                                                  spears; a faceted ice collar; a frost-white wrap in flat diamond
#                                                  windows between navy cords; a big faceted glowing ice bead at the end
#   knife@knife_snowman      SNOWMAN    rare       basic tier: the live knife with its handle swapped. The handle is a
#                                                  snowman (ONE moulded piece, sdf_kit.mesh_paint): two round
#                                                  snowballs (sparkle in the texture), a ribbed red scarf wound twice
#                                                  round the neck, its short tail and four tassels hanging at his side,
#                                                  coal buttons, coal eyes and a pebble smile, a drooping carrot nose out
#                                                  to the player's side (-x), a black top hat with a red band as the
#                                                  pommel; the live blade and guard in ice-blue steel, frost fading out
#                                                  of the guard, a frost rim along the guard's top
# THE CRITIC LOOP: rounds 1-6 self-reviewed; round 6 judged by an independent critic on the owner's three lenses
# (Rivals craft, anti-AI, 12-16 player appeal): Hoarfrost 6/6/7, Snowman 7/6/8; round 7 answered its list (the cyan
# glow, crystal-spear snowflake, one hoarfrost ridge instead of mounds, no lightning-like frost lines, flat diamond
# windows, navy cords, a bigger bead; clean snowballs, a thin brim, an even pebble smile, the tail at his side, a
# drooping carrot, the frost rim on the guard)
# Each is a skin like any other (gunskin_kit.py's header: THE CONTRACT): the base weapon's spots, every moving node by
# name (the katana's kat_blade / kat_guard / kat_tsuka / kat_trims; the knife moves nothing), about its size, wrap
# zones in the piece names. Built with the Blender-artist method (artist_kit.py) and baked: export() bakes the atlas
# (AO, the soft gradient, the edge line) WITH each slot's material painted in procedurally (MATS below: frosted ice
# ramping to an inner glow, frost crystals, cloth fibres, twisted cord, snow with sparkle, knit, carrot, coal, felt,
# ice-blue brushed steel with a frost fade). The colour atlas rides in the Route T glb, and the Route S shade
# overlay is recomputed from it, so the material read survives on the flat-colour pieces under the shell too.
#   JF_EXTRA=gun_sets_xmas_b blender -b --factory-startup -P tools/roblox/gun_set.py -- <out> katana@katana_hoarfrost knife@knife_snowman
#   JF_EXTRA=gun_sets_xmas_b blender -b --factory-startup -P tools/roblox/gun_check.py -- katana@katana_hoarfrost knife@knife_snowman
#   blender -b --factory-startup -P tools/roblox/gun_sets_xmas_b.py -- render <K.glb> <out_prefix> <wid>   (the renders)
# No text, letters, numbers, logos, codes or grid patterns anywhere; the snowflake is six crystal arms, nothing else.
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
FROST = 'cbe6f7'    # frost white (cdeeff): the crystals, the snowflake
WRAP = 'dfeaf2'     # the handle's frost-white wrap
CORD = '2b5888'     # the bindings, the collar and the cap: a deep navy ice (critic, round 6: three distinct values)
GLOW = '62dcff'     # the accent: the cyan glow (Neon) on the edge, the bead and two crystals (7fe6ff a step more
                    # saturated: Roblox's Neon pushes a pale colour to white)
SNOW = 'edf1f6'     # snow white (f3f6fa)
ISTEEL = '79b0d6'   # the knife's ice-blue steel (6fb3dc)
CARROT = 'd8772d'   # carrot orange (e8822e)
SCARF = 'a3303a'    # the scarf's red (a small extra)
HAT = '24252b'      # the hat's black (a small extra)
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
        'glow': ('kat_blade_wzN__glow', 'kat_tsuka_wzN__glow', 'frost_spikes_wzN__glow'),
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


def m_ice(b, base):
    """the ice blade: deep blue toward the spine, an inner cyan glow rising from the edge, crystal facets, a white
       frost network creeping from the spine and the guard"""
    v, bx, by, bz = b.xyz()
    t, f, _ = b.blade_frac(by, bz)
    # (critic round 6: the white branching frost lines read as lightning and the cell noise as blotches; the facets are
    # the geometry's now, the texture a clean value ramp from a deep core to a bright edge, soft frost by the guard)
    col = b.mix(b.mul(b.smooth(f, 0.36, 1.0), 0.88), base, b.rgb('245685'))
    col = b.mix(b.mul(b.sub(1.0, b.smooth(f, 0.08, 0.5)), 0.82), col, b.rgb('b8f4ff'))
    # (frost only out of the guard, ragged: critic round 7 found the spine's frost patches evenly spaced, stamped)
    patch = b.smooth(b.add(b.noise(v, 11.0, 3.0), b.mul(b.noise(v, 37.0, 2.0), 0.35)), 0.62, 0.76)
    near = b.sub(1.0, b.smooth(t, 0.04, 0.3))
    return b.mix(b.mul(b.mul(patch, near), 0.65), col, b.rgb('e4f4ff'))


def m_frost(b, base):
    """the spine's ice crystals: clear blue at the root, frost white toward the tips, sparkle"""
    v, bx, by, bz = b.xyz()
    t, f, ys = b.blade_frac(by, bz)
    up = b.smooth(b.sub(bz, ys), -0.004, 0.034)
    col = b.mix(b.sub(1.0, up), base, b.rgb('4f93c4'))
    sp = b.sub(1.0, b.smooth(b.voronoi(v, 260.0).outputs['Distance'], 0.0, 0.16))
    return b.mix(b.mul(sp, 0.55), col, b.rgb('ffffff'))


def m_flake(b, base):
    """the snowflake guard: ice blue at the hub, frost white out to the arm tips (the facets are the geometry's), sparkle"""
    v, bx, by, bz = b.xyz()
    r = b.math('SQRT', b.add(b.mul(bx, bx), b.mul(b.sub(bz, 0.006), b.sub(bz, 0.006))))
    col = b.mix(b.sub(1.0, b.smooth(r, 0.012, 0.05)), base, b.rgb('5c9fcd'))
    sp = b.sub(1.0, b.smooth(b.voronoi(v, 260.0).outputs['Distance'], 0.0, 0.16))
    return b.mix(b.mul(sp, 0.45), col, b.rgb('ffffff'))


def m_crust(b, base):
    """the ice collar at the blade's root: frost white, bluer toward the edge side, sparkle"""
    v, bx, by, bz = b.xyz()
    t, f, ys = b.blade_frac(by, bz)
    col = b.mix(b.mul(b.sub(1.0, b.smooth(f, 0.0, 0.85)), 0.6), base, b.rgb('6aa7d3'))
    sp = b.sub(1.0, b.smooth(b.voronoi(v, 260.0).outputs['Distance'], 0.0, 0.16))
    return b.mix(b.mul(sp, 0.5), col, b.rgb('ffffff'))


def m_wrap(b, base):
    """the handle's frost-white wrap: soft cloth fibres running round the grip (no regular weave: no grid), frost
       specks"""
    v, bx, by, bz = b.xyz()
    fib = b.noise(b.vec(b.mul(bx, 40.0), b.mul(by, 900.0), b.mul(bz, 40.0)), 1.0, 3.0)
    col = b.scale(base, b.add(0.93, b.mul(fib, 0.1)))
    col = b.mix(b.mul(b.smooth(b.noise(v, 120.0, 2.0), 0.6, 0.75), 0.5), col, b.rgb('ffffff'))
    return col


def m_cord(b, base):
    """twisted cord: tight diagonal twists across the band"""
    v, bx, by, bz = b.xyz()
    k = 2 * math.pi / 0.0036
    w = b.math('SINE', b.mul(b.add(b.mul(by, 0.8), b.add(b.mul(bz, 0.6), b.mul(bx, 0.6))), k))
    return b.scale(base, b.add(0.92, b.mul(w, 0.08)))


def m_snow(b, base):
    """packed snow: soft blue-grey patches, a fine grain, sparkles"""
    v, bx, by, bz = b.xyz()
    col = b.mix(b.mul(b.smooth(b.noise(v, 70.0, 3.0), 0.4, 0.68), 0.6), base, b.rgb('c3d2e6'))
    col = b.scale(col, b.add(0.93, b.mul(b.noise(v, 420.0, 1.0), 0.08)))
    # (sparkle: white glints, and a few ice-blue ones, so they show on white snow)
    vo = b.voronoi(v, 430.0)
    r = b.first(vo.outputs['Color'])
    sp = b.mul(b.sub(1.0, b.smooth(vo.outputs['Distance'], 0.0, 0.22)), b.smooth(r, 0.45, 0.58))
    col = b.mix(sp, col, b.rgb('ffffff'))
    blue = b.mul(b.sub(1.0, b.smooth(vo.outputs['Distance'], 0.0, 0.2)), b.smooth(r, 0.92, 0.96))
    return b.mix(blue, col, b.rgb('8fd0ff'))


def m_knit(b, base):
    """knitted wool: ribs along the scarf, rows across, a little fuzz"""
    v, bx, by, bz = b.xyz()
    rib = b.math('SINE', b.mul(by, 2 * math.pi / 0.0026))
    ang = b.math('ARCTAN2', bz, bx)
    row = b.math('SINE', b.mul(ang, 40.0))
    col = b.scale(base, b.add(0.92, b.add(b.mul(rib, 0.05), b.mul(row, 0.04))))
    return b.scale(col, b.add(0.95, b.mul(b.noise(v, 260.0, 2.0), 0.08)))


def m_carrot(b, base):
    """carrot: fine streaks along its length, darker toward the tip"""
    v, bx, by, bz = b.xyz()
    st = b.noise(b.vec(b.mul(bx, 18.0), b.mul(by, 160.0), b.mul(bz, 160.0)), 1.0, 2.0)
    col = b.scale(base, b.add(0.9, b.mul(st, 0.16)))
    return b.mix(b.mul(b.smooth(b.mul(bx, -1.0), 0.022, 0.04), 0.3), col, b.rgb('9c4a17'))


def m_coal(b, base):
    v, bx, by, bz = b.xyz()
    col = b.scale(base, b.add(0.82, b.mul(b.noise(v, 900.0, 2.0), 0.36)))
    return col


def m_felt(b, base):
    v, bx, by, bz = b.xyz()
    return b.scale(base, b.add(0.9, b.mul(b.noise(v, 300.0, 3.0), 0.2)))


def m_isteel(b, base):
    """ice-blue steel: brushed along the blade, frost creeping out of the guard"""
    v, bx, by, bz = b.xyz()
    br = b.noise(b.vec(b.mul(bx, 600.0), by, b.mul(bz, 600.0)), 4.0, 2.0)
    col = b.scale(base, b.add(0.92, b.mul(br, 0.14)))
    near = b.sub(1.0, b.smooth(b.add(by, b.mul(b.noise(v, 90.0, 2.0), 0.02)), 0.045, 0.085))   # (Blender y = -z)
    sp = b.sub(1.0, b.smooth(b.voronoi(v, 700.0).outputs['Distance'], 0.0, 0.2))
    return b.mix(b.mul(near, b.add(0.55, b.mul(sp, 0.35))), col, b.rgb('eef8ff'))


def m_iguard(b, base):
    """the knife's guard: ice-blue steel, brushed across, no frost (a plain second piece beside the blade)"""
    v, bx, by, bz = b.xyz()
    br = b.noise(b.vec(b.mul(bx, 500.0), b.mul(by, 500.0), bz), 4.0, 2.0)
    col = b.scale(base, b.add(0.93, b.mul(br, 0.12)))
    rim = b.smooth(b.add(bz, b.mul(b.noise(v, 110.0, 2.0), 0.008)), 0.014, 0.021)    # a frost rim along its top
    return b.mix(b.mul(rim, 0.85), col, b.rgb('eef8ff'))


MATS = {'ice': m_ice, 'frost': m_frost, 'flake': m_flake, 'crust': m_crust, 'wrap': m_wrap, 'cord': m_cord,
        'snow': m_snow, 'scarf': m_knit, 'carrot': m_carrot, 'coal': m_coal, 'hat': m_felt, 'band': m_knit,
        'isteel': m_isteel, 'iedge': m_isteel, 'ifull': m_isteel, 'iguard': m_iguard}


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
    z, ye, ys, tk = kz(t), kedge(t), kspine(t), 0.0078 - 0.0016 * t
    if t > TY:
        u = (t - TY) / (1 - TY)
        ys2 = ys - 0.005 * u * u
        ye = ye + (ys2 - 0.0028 - ye) * u ** 1.7
        ys, tk = ys2, tk * (1 - 0.72 * u)
    return z, ye, ys, tk


def ice_blade(g):
    """THE ICE BLADE (kat_blade): the live blade's line in crystal facets. Each section: the edge, the glowing lower
       bevel up to the frost line, the ridge (zig-zagging up and down station by station, so the flats break into
       crystal facets), the upper flat, a chamfer, the flat spine. The glow (Neon) is the edge and the lower bevel:
       its own piece, sharing its seam with the ice. Every quad cut on alternating diagonals: diamond facets"""
    E, HG = 0.0014, 0.21
    ts = [0.0] + [0.02 + (TY - 0.02) * i / 10 for i in range(11)] + [TY + (1 - TY) * i / 6 for i in range(1, 6)]
    rings = []
    for i, t in enumerate(ts):
        z, ye, ys, tk = ksec(t)
        h = ys - ye
        rf = 0.65 + (0.1 if i % 2 else -0.09) * (1 - 0.6 * t)
        thk = tk * (1 + (0.1 if i % 2 == 0 else -0.08))
        yr, yg = ye + h * rf, ye + h * HG
        xg = E + (thk - E) * HG / rf
        sx, sy = 0.47 * thk, ys
        cx, cy = 0.82 * thk, ys - min(0.0034, 0.12 * h)
        rings.append([(-E, ye, z), (E, ye, z), (xg, yg, z), (thk, yr, z), (cx, cy, z), (sx, sy, z), (-sx, sy, z),
                      (-cx, cy, z), (-thk, yr, z), (-xg, yg, z)])
    zt, yt = kz(1.0), ksec(1.0)[2] - 0.0012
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
            if (i + k) % 2:
                faces += [(bm.faces.new([A[k], A[j], B[j]]), k), (bm.faces.new([A[k], B[j], B[k]]), k)]
            else:
                faces += [(bm.faces.new([A[k], A[j], B[k]]), k), (bm.faces.new([A[j], B[j], B[k]]), k)]
    for k in range(n):
        faces.append((bm.faces.new([V[-1][k], V[-1][(k + 1) % n], T]), k))
    cap = bm.faces.new(V[0][::-1]); faces.append((cap, 4))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    glow = bm.copy(); ice = bm.copy()
    bm.faces.index_update()
    gl = {f.index for f, k in faces if k in glow_k}
    for b2, keep_glow in ((glow, True), (ice, False)):
        b2.faces.ensure_lookup_table()
        gone = [b2.faces[i] for i in range(len(b2.faces)) if (i in gl) != keep_glow]
        bmesh.ops.delete(b2, geom=gone, context='FACES')
    bm.free()
    fold(g, 'kat_blade_wzN__glow', glow)
    fold(g, 'kat_blade_wzB__ice', ice)


def spine_at(z):
    t = (KZ0 - z) / KL
    return ksec(t)[2]


def frost_ridge(z0, z1, bumps, seed=7):
    """the hoarfrost along the spine: ONE faceted ridge of ice from z0 (in the collar) to z1. It grows out of the
       blade: its flanks meet the blade just inside the spine's chamfer (no lip standing off the flats), its lower
       corners sunk 11 mm into the blade; its height swells where the clusters grow (bumps: [(z, height, half
       length)]), wanders a little between them, and ramps down into the blade over its last third (critic round 7:
       the first ridge stood on the spine like a rail, with a lip and a square step at its end). returns an object"""
    rnd = random.Random(seed)
    N = 30
    rings = []
    for i in range(N + 1):
        z = z0 + (z1 - z0) * i / N
        _, ye, ys, tk = ksec((KZ0 - z) / KL)
        u = i / N
        e = min(1.0, u / 0.08) * min(1.0, (1 - u) / 0.36)
        e = e * e * (3 - 2 * e)
        h = (0.0026 + sum(hb * math.exp(-((z - zb) / lb) ** 2) for zb, hb, lb in bumps) + rnd.uniform(-0.0007, 0.0013)) * e \
            - 0.003 * (1 - e)
        fx = 0.74 * tk
        sw = (0.0052 + rnd.uniform(-0.0007, 0.0007)) * (0.45 + 0.55 * e)
        tx = rnd.uniform(-0.0009, 0.0009) * e
        rings.append([(0.0034, ys - 0.011, z), (fx, ys - 0.0034, z), (sw, ys + 0.45 * h, z), (tx, ys + h, z),
                      (-sw, ys + 0.45 * h, z), (-fx, ys - 0.0034, z), (-0.0034, ys - 0.011, z)])
    return solid(rings)


def crystals(shards, seed):
    """the shards [(z, height, radius, lean toward the point (deg), splay to the side (deg))] rooted on the spine"""
    out = []
    for k, (z, L, r, lean, splay) in enumerate(shards):
        y0 = spine_at(z) + 0.002
        a, s_ = math.radians(lean), math.radians(splay)
        d = Vector((math.sin(s_), math.cos(a) * math.cos(s_), -math.sin(a) * math.cos(s_)))
        out.append(shard((math.sin(s_) * 0.002, y0, z), d, L, r, rot=0.35 * k + 0.2, seed=seed * 31 + k))
    return out


def snowflake(g):
    """THE GUARD (kat_guard): a snowflake in one plane: six arms round a faceted hexagonal hub, two V's of branches
       on each arm, every arm and branch a ridged crystal spear with a faceted point (one solid, flat-shaded facets:
       the same language as the spine's crystals). History: round 2's 3D crystal bars read as a bunch of crystals;
       round 4's chamfered plate read as a snowflake but its square arm ends clashed with the pointed crystals (critic,
       round 6). Then the faceted ice collar round the blade's root"""
    cx, cy = GUARD_C
    z0, z1 = GUARD_Z
    zc = (z0 + z1) / 2
    def spear(ox, oy, a, u0, u1, w, ds, dr, tipk=0.3):
        """a ridged crystal spear in the guard's plane from (ox, oy) along angle a, u0 .. u1: its section a hexagon
           w across, its sides ds deep and a ridge dr deep down the middle of each face; a faceted point over the
           last tipk of it"""
        ca, sa = math.cos(a), math.sin(a)
        def sec(u, k):
            px, py = cx + ox + u * ca, cy + oy + u * sa
            pts = [(w * k, -ds * k), (w * k, ds * k), (0.0, dr * k), (-w * k, ds * k), (-w * k, -ds * k), (0.0, -dr * k)]
            return [(px - q * sa, py + q * ca, zc + e) for q, e in pts]
        us = u1 - (u1 - u0) * tipk
        return solid([sec(u0, 1.0), sec(us, 1.0)], tip=(cx + ox + u1 * ca, cy + oy + u1 * sa, zc))
    parts = []
    for k in range(6):
        a = math.pi / 2 + k * math.pi / 3
        parts.append(spear(0, 0, a, 0.008, 0.071, 0.0068, 0.0042, 0.0086, tipk=0.34))
        for sgn in (-1, 1):
            for bu, L, w in ((0.027, 0.023, 0.0052), (0.046, 0.0135, 0.0041)):
                b2 = a + sgn * math.radians(60)
                ox, oy = math.cos(a) * bu, math.sin(a) * bu
                parts.append(spear(ox, oy, b2, -0.004, L, w, w * 0.62, w * 1.25, tipk=0.45))
    hub = solid([[(cx + r_ * math.cos(math.pi / 6 + k * math.pi / 3), cy + r_ * math.sin(math.pi / 6 + k * math.pi / 3), zc + e) for k in range(6)]
                 for r_, e in ((0.0135, -0.0108), (0.0228, 0.0), (0.0135, 0.0108))])
    fold(g, 'kat_guard_wzN__flake', ev_bm(union(hub, *parts)))
    # the collar (habaki): a crisp faceted ice collar round the blade's root, ahead of the guard and into it
    z, ye, ys, tk = ksec(0.0)
    ym = (ye + ys) / 2
    def octo(z_, a_, b_, t_=0.0):
        return [(a_ * math.cos(math.pi / 8 + t_ + k * math.pi / 4), ym + b_ * math.sin(math.pi / 8 + t_ + k * math.pi / 4), z_) for k in range(8)]
    # (each ring turned half a facet from the last: the sides break into crystal triangles, not a box's flat sides)
    collar = solid([octo(-0.172, 0.0104, 0.0318), octo(-0.164, 0.0142, 0.0382, math.pi / 8), octo(-0.155, 0.0128, 0.0352),
                    octo(-0.146, 0.0138, 0.0372, math.pi / 8)])
    fold(g, 'kat_guard_wzN__crust', ev_bm(collar))


def tsuka(g):
    """THE HANDLE: a frost-white wrapped oval grip, a little waisted (kat_tsuka), crossed by ice-blue bindings in the
       katana's diamond wrap (kat_trims: tilted cord loops, crossing in X's on the flanks with white diamonds between),
       an ice-blue collar at the guard and a cap at the end (kat_tsuka), the glowing ice bead in the cap"""
    # (the flicker rule, gun_zfix: on the katana's 3.9-stud rack 0.02 studs is 5 mm, so a face lying within 5 mm over
    # another of a different look, facing the same way, is a flicker pair. The cords stand 5.6 mm proud of the wrap,
    # which sits in deep diamond windows between them, as a real tsuka's ito does over its hishigami)
    cy = 0.002
    RX, RY = 0.0137, 0.0177
    PROUD, SUNK = 0.0056, 0.0022
    Z0, Z1 = GUARD_Z[0] + 0.0085, 0.106
    n = 16
    def oval(z, k, rx=RX, ry=RY):
        return [(rx * k * math.cos(2 * math.pi * i / n + math.pi / n), cy + ry * k * math.sin(2 * math.pi * i / n + math.pi / n), z) for i in range(n)]
    zs = [Z0 + (Z1 - Z0) * i / 12 for i in range(13)]
    waist = lambda z: 1 - 0.055 * math.sin(math.pi * (z - Z0) / (Z1 - Z0))
    # (an eight-sided wrap, flat-shaded: the white diamonds between the cords lie flat like cloth; on a round wrap
    # they bulged like eggs in cups, critic round 6)
    oct8 = lambda z, k: [(RX * k * math.cos(2 * math.pi * i / 8 + math.pi / 8), cy + RY * k * math.sin(2 * math.pi * i / 8 + math.pi / 8), z) for i in range(8)]
    core = solid([oct8(z, waist(z) * 1.04) for z in zs])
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
    g.slot('ice', ICE); g.slot('frost', FROST); g.slot('flake', FROST); g.slot('wrap', WRAP); g.slot('cord', CORD)
    g.slot('crust', FROST); g.slot('glow', GLOW, 'n')
    ice_blade(g)
    # the spine's hoarfrost (frost_spikes, the flourish blooms it): one faceted ridge from the collar out along the
    # first half of the spine and three clusters of crystals growing out of it, much bigger by the guard, leaning
    # every way (critic round 6: evenly spaced crystals on their own mounds, all leaning alike, looked arrayed and
    # glued on); a glowing cyan crystal in each of the first two clusters (the legendary's glow)
    C1 = [(-0.214, 0.08, 0.0158, 36, 3), (-0.187, 0.054, 0.0125, 12, -19), (-0.247, 0.05, 0.0118, 52, 21),
          (-0.17, 0.034, 0.0096, -10, 15), (-0.233, 0.031, 0.009, 20, -27)]
    C2 = [(-0.33, 0.052, 0.0122, 40, -5), (-0.304, 0.033, 0.0096, 9, 20), (-0.352, 0.028, 0.0088, 55, -15)]
    C3 = [(-0.424, 0.034, 0.0094, 28, 8), (-0.404, 0.02, 0.0076, -6, -17), (-0.446, 0.019, 0.0072, 47, 15)]
    ridge = frost_ridge(-0.172, -0.478, [(-0.205, 0.006, 0.03), (-0.33, 0.0045, 0.025), (-0.425, 0.0032, 0.02)])
    fold(g, 'frost_spikes_wzN__frost', ev_bm(union(ridge, *crystals(C1, 11), *crystals(C2, 12), *crystals(C3, 13))))
    glow_ = crystals([(-0.199, 0.043, 0.0088, 20, -33)], 17) + crystals([(-0.317, 0.03, 0.008, 24, 31)], 18)
    for o in glow_: fold(g, 'frost_spikes_wzN__glow', ev_bm(o))
    snowflake(g)
    tsuka(g)
    return g.done()


# ================================================================================================ KNIFE: Snowman
def _rcyl(c, a, R, H, rr, slope=0.0):
    """a rounded cylinder: centre c, unit axis a, radius R (+ slope x the height along a), half height H, edges rr"""
    c = np.asarray(c, float); a = np.asarray(a, float) / np.linalg.norm(a)
    def f(p):
        q = p - c
        h = q @ a
        rad = np.sqrt(np.maximum((q * q).sum(-1) - h * h, 0.0))
        dx = rad - (R + slope * h) + rr
        dy = np.abs(h) - H + rr
        return np.minimum(np.maximum(dx, dy), 0.0) + np.sqrt(np.maximum(dx, 0) ** 2 + np.maximum(dy, 0) ** 2) - rr
    return f


def _torus(c, a, Rm, rr, rz, ribs=0, rib_h=0.0, phase=0.0, lribs=0.0):
    """a torus round axis a at c: ring radius Rm, an oval tube rr out from the axis by rz along it; `ribs` knit ridges
       across it, rib_h high; lribs: ridges running along it instead (1.5 = three)"""
    c = np.asarray(c, float); a = np.asarray(a, float) / np.linalg.norm(a)
    e1 = np.cross(a, [0, 1, 0] if abs(a[1]) < 0.9 else [1, 0, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(a, e1)
    def f(p):
        q = p - c
        h = q @ a
        x1, x2 = q @ e1, q @ e2
        rad = np.sqrt(x1 * x1 + x2 * x2)
        k = np.sqrt(((rad - Rm) / rr) ** 2 + (h / rz) ** 2)
        d = (k - 1.0) * min(rr, rz)
        if ribs: d = d - rib_h * np.abs(np.sin(ribs * np.arctan2(x2, x1) / 2 + phase))
        if lribs: d = d - rib_h * np.cos(math.pi * lribs * h / rz) ** 2
        return d
    return f


def _gem(c, r, seed, n=16, squash=1.0, jit=0.08):  # noqa
    """a coal lump: a convex polyhedron of n random planes round c (faceted, never two alike)"""
    rnd = np.random.RandomState(seed)
    # (evenly spread planes, each turned a little at random: a rounded, chipped lump; plain random normals left
    # gaps that made it a cube or a wedge)
    k = np.arange(n) + 0.5
    ph, th = np.arccos(1 - 2 * k / n), math.pi * (1 + 5 ** 0.5) * k
    N = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1) + rnd.normal(scale=0.18, size=(n, 3))
    N /= np.linalg.norm(N, axis=1)[:, None]
    rr = r * (1 + rnd.uniform(-jit, jit, size=len(N)))
    c = np.asarray(c, float)
    def f(p):
        return ((p - c) @ N.T - rr).max(-1)
    return f


ZB, RB = -0.0003, 0.0252       # the body's snowball (centre z, radius): the guard's back face is z -0.026
ZH, RH = 0.062, 0.0186         # the head (silhouette check, round 3: the approved block-out's snowballs and hat are
                               # about a tenth bigger against the blade than round 3's)


def snowman_field():
    """THE SNOWMAN: lying along the knife, his up toward the pommel (+z), facing the player's side (-x). returns
       (labels, cls, field, tips)"""
    import sdf_kit as S
    body = S.ellipsoid((0, 0, ZB), (RB, RB, RB))
    head = S.ellipsoid((0, 0, ZH), (RH, RH, RH))
    neck = S.capsule((0, 0, 0.014), (0, 0, 0.05), 0.0124)
    flare = S.capsule((0, 0, -0.0245), (0, 0, -0.006), 0.0094, 0.018)
    # (clean round snowballs: the sparkle is the texture's; round 6's packed-snow lumps read as a scanned blob next to
    # the crisp knife, critic)
    snow = S.union(S.union(body, flare, k=0.006), neck, head, k=0.0085)
    def surf(ang, z, f=snow):   # the snow's surface along a ray from the axis at angle ang (x-y plane) at height z
        lo_, hi_ = 0.0, 0.04
        ca, sa = math.cos(ang), math.sin(ang)
        for _ in range(28):
            m = 0.5 * (lo_ + hi_)
            if f(np.array([[m * ca, m * sa, z]]))[0] < 0: lo_ = m
            else: hi_ = m
        return lo_
    FRONT = math.pi     # -x
    # the scarf: wound twice round the neck (two oval bands a little askew, three knit ribs along each), a knot at
    # his front-low side, a short tail hanging straight down his side (round 6's tail across his front read as an
    # arm hugging him, critic) and four flat tassels fanning from its end
    w1 = _torus((0, 0.0004, 0.0302), (0.06, -0.05, 1.0), 0.0133, 0.0058, 0.0063, rib_h=0.0006, lribs=1.5)
    w2 = _torus((0.0004, 0, 0.0378), (-0.05, 0.07, 1.0), 0.0131, 0.0054, 0.0059, rib_h=0.0006, lribs=1.5)
    TA = math.radians(258)      # (his lower side: on his front the tail and fringe read as an arm and a hand)
    kr = surf(TA, 0.033) + 0.0046
    knot = S.ellipsoid((kr * math.cos(TA), kr * math.sin(TA), 0.033), (0.0068, 0.0068, 0.0074))
    tail, tips = [], []
    for k, z in enumerate((0.027, 0.0195, 0.012, 0.0055)):
        r = surf(TA, z) + 0.0017
        c = (r * math.cos(TA), r * math.sin(TA), z)
        nrm = np.array([math.cos(TA), math.sin(TA), 0.3]); nrm /= np.linalg.norm(nrm)
        along = np.array([0, 0, 1.0]); across = np.cross(nrm, along); across /= np.linalg.norm(across)
        along = np.cross(across, nrm)
        tail.append(S.ellipsoid(c, (0.0024, 0.0072 + 0.0004 * k, 0.0068), np.stack([nrm, across, along], 1)))
    zf = 0.0035
    tassels = []
    # (a short fringe of five strands, nearly parallel: long splayed strands read as fingers)
    for s_ in (-2, -1, 0, 1, 2):
        a = TA + s_ * 0.125
        a1 = TA + s_ * 0.14
        r0 = surf(a, zf) + 0.0016
        r1 = surf(a1, zf - 0.0082) + 0.0014
        c0 = np.array([r0 * math.cos(a), r0 * math.sin(a), zf])
        c1 = np.array([r1 * math.cos(a1), r1 * math.sin(a1), zf - 0.0082])
        nrm = np.array([math.cos(a1), math.sin(a1), 0.3]); nrm /= np.linalg.norm(nrm)
        along = (c1 - c0) / np.linalg.norm(c1 - c0)
        across = np.cross(nrm, along); across /= np.linalg.norm(across)
        nrm = np.cross(along, across)
        tassels.append(S.ellipsoid((c0 + c1) / 2, (0.0016, 0.0014, 0.0056), np.stack([nrm, across, along], 1)))
        tips.append(tuple(c1))
    scarf = S.union(S.union(S.union(w1, w2, k=0.0015), knot, *tail, k=0.0024), *tassels, k=0.0007)
    # coal: three buttons down his front, two eyes side by side between the nose and the hat, a smile of five even
    # pebbles under the nose (round 6's merged into a zigzag, critic)
    coal_parts = []
    for k, z in enumerate((0.0115, -0.0003, -0.012)):
        r = surf(FRONT, z, body) - 0.0012
        coal_parts.append(_gem((-r, 0.0, z), 0.0038, seed=3 + k, jit=0.05))
    def on_head(y, z, proud):   # a point on his head's face at (y, z), `proud` out along the head's normal
        a = FRONT + math.atan2(y, 0.0165)
        r = surf(a, z, head)
        p = np.array([r * math.cos(a), r * math.sin(a), z]); hc = np.array([0.0, 0.0, ZH])
        d = p - hc
        return tuple(hc + d * (np.linalg.norm(d) + proud) / np.linalg.norm(d))
    # (critic round 7: the eyes sat against the brim and looked clipped, the smile's pebbles ranged big to tiny)
    for k, y in enumerate((-0.0072, 0.0072)):
        coal_parts.append(_gem(on_head(y, ZH + 0.0074, 0.0007), 0.0031, seed=9 + k, n=26, jit=0.02))
    for k, y in enumerate((-0.0088, -0.0045, 0.0, 0.0045, 0.0088)):
        zz = ZH - 0.0124 + 0.0036 * (y / 0.0088) ** 2
        coal_parts.append(_gem(on_head(y, zz, 0.0005), 0.0019, seed=14 + k, n=22, jit=0.02))
    coal = S.union(*coal_parts)
    # the carrot: a cone out of his face to -x, drooping toward his body (so the side view shows a cone, not a dot),
    # three grooves round it
    dn = np.array([-1.0, 0.0, -0.44]); dn /= np.linalg.norm(dn)
    nb = (-(RH - 0.0042), -0.0004, ZH + 0.0012)
    nt = tuple(np.add(nb, dn * 0.027))
    cone = S.capsule(nb, nt, 0.0053, 0.0016)
    ax = dn
    cl = 0.027
    grooves = [_torus(np.add(nb, ax * L), ax, 0.0053 + (0.0016 - 0.0053) * L / cl, 0.0007, 0.0006) for L in (0.0098, 0.016, 0.0215)]
    carrot = S.carve(cone, S.union(*grooves), k=0.0004)
    whole = S.union(snow, scarf, k=0.0024)
    whole = S.union(whole, coal, k=0.0009)
    whole = S.union(whole, carrot, k=0.0016)
    labels = ['snow', 'scarf', 'coal', 'carrot']
    comps = [snow, scarf, coal, carrot]
    def cls(p):
        return np.argmin(np.stack([c(p) for c in comps], 0), 0)
    tips = tips + [nt]
    return labels, cls, whole, tips


def top_hat(g):
    """THE TOP HAT (the pommel): crisp hard surface, as a hat is (critic round 7: moulded into the skin it came out
       crumpled, notched by the band, its top dented, and the top is what first person sees most). ONE lathe: a thin
       brim with a rounded lip, a crown flaring a little to a flat top with a clean chamfer, the band a step proud
       round its foot; the band's faces split off as their own piece (one solid in two colours: no face over
       another). Tipped 5 deg, the brim's underside 4 mm below the top of his head (sunk into it)"""
    th = math.radians(5)
    a = Vector((0.0, math.sin(th), math.cos(th)))
    u = Vector((1.0, 0.0, 0.0)); v = a.cross(u)
    o = Vector((0.0, 0.0, ZH)) + a * (RH - 0.0042)
    # (radius, height along the axis)
    prof = [(0.0, 0.0), (0.0196, 0.0), (0.0214, 0.0008), (0.0218, 0.0018), (0.0212, 0.0029), (0.0152, 0.0026),
            (0.0153, 0.0094), (0.0144, 0.0096), (0.0147, 0.0322), (0.0136, 0.0338), (0.0, 0.0338)]
    BAND = (5, 6)          # the profile spans that are the band: its side and its top step
    n = 28
    bm = bmesh.new()
    rings = []
    for r_, h_ in prof:
        if r_ < 1e-7:
            rings.append([bm.verts.new(P(*(o + a * h_)))])
        else:
            rings.append([bm.verts.new(P(*(o + a * h_ + (u * math.cos(2 * math.pi * k / n) + v * math.sin(2 * math.pi * k / n)) * r_))) for k in range(n)])
    band_f = []
    for i, (A_, B_) in enumerate(zip(rings, rings[1:])):
        for k in range(n):
            kk = (k + 1) % n
            if len(A_) == 1: f = bm.faces.new([A_[0], B_[kk], B_[k]])
            elif len(B_) == 1: f = bm.faces.new([A_[k], A_[kk], B_[0]])
            else: f = bm.faces.new([A_[k], A_[kk], B_[kk], B_[k]])
            f.smooth = abs(prof[i + 1][0] - prof[i][0]) < 0.6 * abs(prof[i + 1][1] - prof[i][1]) + 1e-9   # (the sides)
            if i in BAND: band_f.append(f)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.faces.index_update()
    bi = {f.index for f in band_f}
    for slot, keep in (('hat', False), ('band', True)):
        b2 = bm.copy(); b2.faces.ensure_lookup_table()
        bmesh.ops.delete(b2, geom=[b2.faces[i] for i in range(len(b2.faces)) if (i in bi) != keep], context='FACES')
        b2.normal_update()
        me = bpy.data.meshes.new('tmp'); b2.to_mesh(me); b2.free()
        g._bm('grip_wzN__' + slot).from_mesh(me)
        bpy.data.meshes.remove(me)
    bm.free()


def knife_snowman():
    """SNOWMAN (basic tier, rare): see the file's header"""
    import gun_set
    import sdf_kit as S
    base = gun_set.BUILD['knife']()
    gunkit.use_style('C')
    g = XGun('w_knife@knife_snowman')
    g.spots = dict(base.spots)
    g.slot('isteel', ISTEEL); g.slot('iedge', 'cde7f6'); g.slot('ifull', '4f86b3'); g.slot('iguard', '3f709a')
    g.slot('snow', SNOW); g.slot('scarf', SCARF); g.slot('coal', COAL); g.slot('carrot', CARROT); g.slot('hat', HAT)
    g.slot('band', SCARF)
    # the live knife's blade and finger guard as they are, in ice-blue steel
    swap = {'steel': 'isteel', 'edge': 'iedge', 'fuller': 'ifull', 'guard': 'iguard'}
    for (node, slot), bm in base.pieces.items():
        if node.split('_wz')[0] not in ('blade', 'guard'): continue
        g.pieces[(node, swap[slot])] = bm.copy()
    # the handle: the snowman, one moulded skin painted by part
    labels, cls, field, tips = snowman_field()
    zone = {'snow': 'wzA', 'scarf': 'wzN', 'coal': 'wzN', 'carrot': 'wzN'}
    for lab, bm in S.mesh_paint(field, cls, labels, (-0.048, -0.03, -0.036), (0.03, 0.032, 0.118),
                                h=0.0008, tris=5200, name='snowman', hold=tips, seam_k=0.6).items():
        g.pieces[('grip_%s' % zone[lab], lab)] = bm
    top_hat(g)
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
            b.inputs['Roughness'].default_value = 0.55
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
