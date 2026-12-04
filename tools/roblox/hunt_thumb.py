# HOUSE HUNT thumbnail (4 Dec 2026): a crowd of blank R6 block bodies with the prop gun's disguises mixed in, one box
# that's a hider (feet under it), seen from above like a security camera; white line art on royal blue, light-blue
# halftone on the shaded faces, yellow viewfinder brackets. Everything is a render: emission toon shader (Cycles, the
# shading worked out from a fixed light in the shader, the halftone a screen-space dot grid), Freestyle lines, brackets
# as flat meshes on a plane in front of the camera.
#   blender -b --factory-startup -P tools/roblox/hunt_thumb.py -- <config.json> <out.png>   (configs: hunt_thumb_layouts.py)
# Traps (4 Dec): a glTF import's custom split normals override flat shading (cleared on the box copies); the fused kit
# box has an inner face Freestyle draws as a crease (the hider is its convex hull); a big flat overlay hides Freestyle
# lines behind it, so the beam and the brackets are a second transparent pass laid over in the sequencer
import bpy, sys, os, math, random, json
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

args = sys.argv[sys.argv.index('--') + 1:]
cfg = json.load(open(args[0]))
OUT = args[1]
W, H = cfg['res']
rnd = random.Random(cfg.get('seed', 7))


def lin(hexs):
    c = tuple(int(hexs[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return tuple(((v / 12.92) if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c) + (1.0,)


BLUE, DOT, PALE, YEL, LINEW, LINEB = (lin(cfg['col'][k]) for k in ('blue', 'dot', 'pale', 'yellow', 'line', 'lineb'))

for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene
crowd = bpy.data.collections.new('Crowd'); sc.collection.children.link(crowd)
single = bpy.data.collections.new('Single'); sc.collection.children.link(single)
flat = bpy.data.collections.new('Flat'); sc.collection.children.link(flat)
decal = bpy.data.collections.new('Decal'); sc.collection.children.link(decal)  # (flat shapes on a model, no lines)

# ---------------------------------------------------------------- the toon shader
LDIR = Vector(cfg.get('light', (-0.6, -0.35, 0.72))).normalized()


def toon(name, base, dot, cells, thr=0.2, rmin=0.14, rmax=0.44, top=None, top_thr=0.62):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    N = nt.nodes.new; L = nt.links.new
    out = N('ShaderNodeOutputMaterial')
    em = N('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.0
    L(em.outputs[0], out.inputs['Surface'])
    # the light: d = n . L
    geo = N('ShaderNodeNewGeometry')
    dotp = N('ShaderNodeVectorMath'); dotp.operation = 'DOT_PRODUCT'
    dotp.inputs[1].default_value = LDIR
    L(geo.outputs['Normal'], dotp.inputs[0])
    shade = N('ShaderNodeMath'); shade.operation = 'LESS_THAN'; shade.inputs[1].default_value = thr
    L(dotp.outputs['Value'], shade.inputs[0])
    # the dot size grows as the face turns away
    mr = N('ShaderNodeMapRange'); mr.clamp = True
    mr.inputs['From Min'].default_value = -0.7; mr.inputs['From Max'].default_value = thr
    mr.inputs['To Min'].default_value = rmax; mr.inputs['To Max'].default_value = rmin
    L(dotp.outputs['Value'], mr.inputs['Value'])
    # the screen's dot grid, 45 degrees, square cells
    tc = N('ShaderNodeTexCoord')
    sep = N('ShaderNodeSeparateXYZ'); L(tc.outputs['Window'], sep.inputs[0])
    ax = N('ShaderNodeMath'); ax.operation = 'MULTIPLY'; ax.inputs[1].default_value = W / H * cells
    L(sep.outputs['X'], ax.inputs[0])
    ay = N('ShaderNodeMath'); ay.operation = 'MULTIPLY'; ay.inputs[1].default_value = cells
    L(sep.outputs['Y'], ay.inputs[0])
    comb = N('ShaderNodeCombineXYZ'); L(ax.outputs[0], comb.inputs['X']); L(ay.outputs[0], comb.inputs['Y'])
    rot = N('ShaderNodeVectorRotate'); rot.rotation_type = 'Z_AXIS'; rot.inputs['Angle'].default_value = math.radians(45)
    L(comb.outputs[0], rot.inputs['Vector'])
    fr = N('ShaderNodeVectorMath'); fr.operation = 'FRACTION'; L(rot.outputs[0], fr.inputs[0])
    sub = N('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = (0.5, 0.5, 0.0)
    L(fr.outputs[0], sub.inputs[0])
    sub2 = N('ShaderNodeVectorMath'); sub2.operation = 'MULTIPLY'; sub2.inputs[1].default_value = (1.0, 1.0, 0.0)
    L(sub.outputs[0], sub2.inputs[0])
    ln = N('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L(sub2.outputs[0], ln.inputs[0])
    isdot = N('ShaderNodeMath'); isdot.operation = 'LESS_THAN'
    L(ln.outputs['Value'], isdot.inputs[0]); L(mr.outputs['Result'], isdot.inputs[1])
    mask = N('ShaderNodeMath'); mask.operation = 'MULTIPLY'
    L(isdot.outputs[0], mask.inputs[0]); L(shade.outputs[0], mask.inputs[1])
    mix = N('ShaderNodeMix'); mix.data_type = 'RGBA'
    mix.inputs['B'].default_value = dot
    if top is not None:
        # (a third tone: faces turned up to the light one step lighter than the floor)
        istop = N('ShaderNodeMath'); istop.operation = 'GREATER_THAN'; istop.inputs[1].default_value = top_thr
        L(dotp.outputs['Value'], istop.inputs[0])
        tmix = N('ShaderNodeMix'); tmix.data_type = 'RGBA'
        tmix.inputs['A'].default_value = base; tmix.inputs['B'].default_value = top
        L(istop.outputs[0], tmix.inputs['Factor'])
        L(tmix.outputs['Result'], mix.inputs['A'])
    else:
        mix.inputs['A'].default_value = base
    L(mask.outputs[0], mix.inputs['Factor'])
    L(mix.outputs['Result'], em.inputs['Color'])
    return m


def flatmat(name, col):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = col; em.inputs['Strength'].default_value = 1.0
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    return m


CELLS = cfg.get('cells', 100)
TOP = lin(cfg['col']['top']) if cfg['col'].get('top') else None
OBJ = lin(cfg['col']['obj']) if cfg['col'].get('obj') else BLUE
M_CROWD = toon('crowd', OBJ, DOT, CELLS, top=TOP)
M_SINGLE = toon('single', PALE, DOT, CELLS, thr=cfg.get('single_thr', 0.2), rmax=cfg.get('single_rmax', 0.44))
M_LEG = flatmat('leg', PALE)
M_SLOT = flatmat('slot', BLUE)
M_YEL = flatmat('yellow', YEL)


def setmat(o, m):
    o.data.materials.clear(); o.data.materials.append(m)


# ---------------------------------------------------------------- the block body (r15_standin.body6's numbers, Blender z up)
def boxmesh(name, x0, y0, z0, x1, y1, z1):
    me = bpy.data.meshes.new(name)
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me.from_pydata(v, [], f); me.update()
    return me


def headmesh():
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.62, depth=1.24, location=(0, 0, 0))
    o = bpy.context.active_object
    bev = o.modifiers.new('bev', 'BEVEL'); bev.width = 0.3; bev.segments = 6; bev.limit_method = 'ANGLE'
    bpy.ops.object.modifier_apply(modifier='bev')
    bpy.ops.object.shade_smooth()
    me = o.data
    bpy.data.objects.remove(o, do_unlink=True)
    return me


PARTS = {
    'legL': boxmesh('legL', -1, -0.5, 0, 0, 0.5, 2), 'legR': boxmesh('legR', 0, -0.5, 0, 1, 0.5, 2),
    'torso': boxmesh('torso', -1, -0.5, 2, 1, 0.5, 4),
    'armL': boxmesh('armL', -2, -0.5, 2, -1, 0.5, 4), 'armR': boxmesh('armR', 1, -0.5, 2, 2, 0.5, 4),
}
HEAD = headmesh()


def place(me, coll, mat, M, name):
    o = bpy.data.objects.new(name, me)
    o.matrix_world = M
    coll.objects.link(o)
    setmat(o, mat)
    return o


def body(x, y, yaw, coll=None, mat=None, pose=None):
    coll = coll or crowd; mat = mat or M_CROWD
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(yaw, 4, 'Z')
    obs = []
    pose = pose or {}
    for k, me in PARTS.items():
        Mk = M
        if k in pose:  # a swing about the part's top (shoulder / hip)
            ang, pivz = pose[k]
            piv = Vector(((-1.5 if k == 'armL' else 1.5 if k == 'armR' else -0.5 if k == 'legL' else 0.5), 0, pivz))
            Mk = M @ Matrix.Translation(piv) @ Matrix.Rotation(ang, 4, 'X') @ Matrix.Translation(-piv)
        obs.append(place(me, coll, mat, Mk, 'b_' + k))
    obs.append(place(HEAD, coll, mat, M @ Matrix.Translation((0, 0, 4.62)), 'b_head'))
    return obs


# ---------------------------------------------------------------- the kit's disguises (tools/roblox/hunt_propgun.py)
bpy.ops.import_scene.gltf(filepath=cfg['kit'])
KIT = {}
for o in list(bpy.context.scene.objects):
    if o.type != 'MESH' or '__' not in o.name: continue
    key = o.name.split('__')[0].rstrip('0123456789')
    KIT.setdefault(key, []).append(o)
for obs in KIT.values():
    for o in obs:
        for c in o.users_collection: c.objects.unlink(o)


SKIP = cfg.get('skip_parts', ['neon'])  # (the lamp's bulb ring read as a letter from above)


def prop(key, x, y, yaw, z=0.0, coll=None, mat=None, tilt=0.0, skip=(), hull=False):
    coll = coll or crowd; mat = mat or M_CROWD
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'Y')
    out = []
    for src in KIT[key]:
        if any(s in src.name for s in SKIP) or any(s in src.name for s in skip): continue
        me = src.data.copy()
        trim = cfg.get('trim', {}).get(src.name.split('__')[0])
        if trim is not None:
            # (the lamp's pole top above the shade read as a letter from above: cut away)
            import bmesh
            bm = bmesh.new(); bm.from_mesh(me)
            mw = src.matrix_world
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if min((mw @ v.co).z for v in f.verts) > trim], context='FACES')
            bm.to_mesh(me); bm.free()
        if key in cfg.get('flat_props', ['hpg_box']):
            # (round 4: the kit box's faces are two not-quite-flat triangles, and the fold between them read as a crease
            # across the hider's face: near-flat edges dissolved, each side one flat face)
            import bmesh
            bm = bmesh.new(); bm.from_mesh(me)
            bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(3), verts=bm.verts, edges=bm.edges)
            # (and one triangle of the kit box's front faces inward: its edge drew as a silhouette, its side took dots)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(me); bm.free()
            # (the real cause, 4 Dec: the glTF import's custom split normals override flat shading - the box's faces
            # shaded smooth, a gradient across the front that the halftone threshold cut diagonally)
            if getattr(me, 'has_custom_normals', False):
                tmp = bpy.data.objects.new('tmpn', me); sc.collection.objects.link(tmp)
                with bpy.context.temp_override(object=tmp, active_object=tmp, selected_objects=[tmp], selected_editable_objects=[tmp]):
                    bpy.ops.mesh.customdata_custom_splitnormals_clear()
                bpy.data.objects.remove(tmp, do_unlink=True)
        if hull:
            # (4 Dec: the fused kit box has a face inside it meeting the front at a sharp angle - Freestyle drew it as a
            # crease across the hider's face. The hider's copy is the convex hull of the same vertices: same size and
            # chamfers, nothing inside; its lid seam goes back on as a flat strip)
            import bmesh
            bm = bmesh.new(); bm.from_mesh(me)
            res = bmesh.ops.convex_hull(bm, input=bm.verts)
            bmesh.ops.delete(bm, geom=res.get('geom_interior', []) + res.get('geom_unused', []), context='VERTS')
            bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(2), verts=bm.verts, edges=bm.edges)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(key, me)
        o.matrix_world = M @ src.matrix_world
        coll.objects.link(o)
        setmat(o, mat)
        for p in o.data.polygons: p.use_smooth = key not in cfg.get('flat_props', ['hpg_box'])
        out.append(o)
    return out


# ---------------------------------------------------------------- THE HOUSE, a line-art silhouette behind (optional)
def prism(name, x0, x1, y0, y1, z0, z1):
    """a gable roof along x: ridge at the middle of y, from z0 (eaves) to z1 (ridge)"""
    me = bpy.data.meshes.new(name)
    ym = (y0 + y1) / 2
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, ym, z1), (x1, ym, z1)]
    f = [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)]
    me.from_pydata(v, [], f); me.update()
    return me


if cfg.get('house'):
    hx, hy = cfg['house']['at']; hw, hd, hh, rh = cfg['house'].get('size', (60, 20, 14, 11))
    Mh = Matrix.Translation((hx, hy, 0)) @ Matrix.Rotation(math.radians(cfg['house'].get('yaw', 0)), 4, 'Z')
    hm = M_CROWD
    place(boxmesh('hbody', -hw / 2, -hd / 2, 0, hw / 2, hd / 2, hh), crowd, hm, Mh, 'house')
    place(prism('hroof', -hw / 2 - 1.5, hw / 2 + 1.5, -hd / 2 - 1.5, hd / 2 + 1.5, hh, hh + rh), crowd, hm, Mh, 'roof')
    place(boxmesh('chim', hw * 0.22, -1.5, hh + rh * 0.3, hw * 0.22 + 3, 1.5, hh + rh + 3), crowd, hm, Mh, 'chimney')
    for (wx, wz, ww, wh) in cfg['house'].get('windows', [(-20, 6, 5, 4.5), (-8, 6, 5, 4.5), (8, 6, 5, 4.5), (20, 6, 5, 4.5)]):
        place(boxmesh('win', wx - ww / 2, -hd / 2 - 0.3, wz, wx + ww / 2, -hd / 2, wz + wh), crowd, hm, Mh, 'window')
    dw = cfg['house'].get('door', (0, 4, 8))
    place(boxmesh('door', dw[0] - dw[1] / 2, -hd / 2 - 0.3, 0, dw[0] + dw[1] / 2, -hd / 2, dw[2]), crowd, hm, Mh, 'door')

# ---------------------------------------------------------------- the crowd
targets = {}
groups = []
contacts = []
for it in cfg['items']:
    kind = it['kind']; x, y = it['at']; yaw = math.radians(it.get('yaw', 0))
    if kind == 'body':
        groups.append(body(x, y, yaw, pose=({k: (math.radians(a), pz) for k, (a, pz) in it['pose'].items()} if it.get('pose') else None)))
    elif kind == 'hider':
        # the disguise lifted off the floor, two block feet under it, one a step ahead
        lift = it.get('lift', 0.75)
        obs = prop(it['prop'], x, y, yaw, z=lift, coll=single, mat=M_SINGLE, tilt=math.radians(it.get('tilt', 0)), skip=it.get('skip', ()), hull=it.get('hull', False))
        if it.get('hull') and it.get('seam'):
            sw_, top_ = it['seam']  # the lid seam: its width, the box's top height
            Ms = Matrix.Translation((x, y, lift)) @ Matrix.Rotation(yaw, 4, 'Z')
            place(boxmesh('seam', -sw_ / 2, -it.get('half', 1.75) + 0.15, top_, sw_ / 2, it.get('half', 1.75) - 0.15, top_ + 0.03), decal, M_SLOT, Ms, 'seam')
        M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(yaw, 4, 'Z')
        # (two short R6 legs under the box's front edge - from above, the box's front face covers anything further in -
        # one a step ahead: the box is walking)
        half = it.get('half', 1.75)  # the box's half depth
        legh = lift + 0.5
        lw = it.get('legw', 0.75)  # (a clear gap between the legs: they read as two at a small size)
        fl = boxmesh('legL', -0.15 - lw, -0.45, 0, -0.15, 0.45, legh)
        fr = boxmesh('legR', 0.15, -0.45, 0, 0.15 + lw, 0.45, legh)
        s0, s1 = it.get('step', (0.0, 0.55))
        stepA = math.radians(it.get('stride', 14))
        ly = it.get('under', -half + 0.5)
        Ma = M @ Matrix.Translation((0, ly - s0, 0))
        Mb = M @ Matrix.Translation((0, ly - s1, legh)) @ Matrix.Rotation(stepA, 4, 'X') @ Matrix.Translation((0, 0, -legh))
        contacts.append((x, y, it.get('contact', (2.1, 1.6))))
        LM = M_SINGLE if it.get('legs_shaded') else M_LEG
        a = place(fl, single, LM, Ma, 'legL')
        b = place(fr, single, LM, Mb, 'legR')
        extra = [a, b]
        if it.get('slot'):
            # a peek slot in the box's front face, two eyes in it (the box's own hand-hole, held up to look out)
            sw, sh, sz = it['slot']  # width, height, height of its middle above the box's base
            Mf = Matrix.Translation((x, y, lift)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(math.radians(it.get('tilt', 0)), 4, 'Y')
            extra.append(place(boxmesh('slot', -sw / 2, -half - 0.06, sz - sh / 2, sw / 2, -half + 0.2, sz + sh / 2), single, M_SLOT, Mf, 'slot'))
            ew = it.get('eye', 0.32)
            for ex in (-sw * 0.22, sw * 0.22):
                extra.append(place(boxmesh('eye', ex - ew / 2, -half - 0.1, sz - ew * 0.7, ex + ew / 2, -half + 0.1, sz + ew * 0.7), single, M_LEG, Mf, 'eye'))
        if it.get('eyes'):
            bw, bh, bz, ew, eh, pw, ph, pdx = it['eyes']
            Mf = Matrix.Translation((x, y, lift)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(math.radians(it.get('tilt', 0)), 4, 'Y')
            extra.append(place(boxmesh('band', -bw / 2, -half - 0.02, bz - bh / 2, bw / 2, -half + 0.2, bz + bh / 2), decal, M_SLOT, Mf, 'band'))
            for ex in (-bw * 0.24, bw * 0.24):
                extra.append(place(boxmesh('eye', ex - ew / 2, -half - 0.04, bz - eh / 2, ex + ew / 2, -half + 0.1, bz + eh / 2), decal, M_LEG, Mf, 'eye'))
                px = ex + pdx
                extra.append(place(boxmesh('pupil', px - pw / 2, -half - 0.06, bz - ph / 2, px + pw / 2, -half + 0.1, bz + ph / 2), decal, M_SLOT, Mf, 'pupil'))
        targets[it.get('name', 'hider')] = obs + [a, b]
        groups.append(obs + extra)
        continue
    elif kind == 'seeker':
        # the hunter, seen from behind, a flashlight held out at the hider (a light, not a weapon: the mode's rule)
        arm = math.radians(it.get('arm', 80))
        obs = body(x, y, yaw, pose={'armR': (arm, 4.0)})
        M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Translation((1.5, 0, 4.0)) @ Matrix.Rotation(arm, 4, 'X')
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.32, depth=1.6, location=(0, 0, 0))
        fo = bpy.context.active_object; fme = fo.data; bpy.data.objects.remove(fo, do_unlink=True)
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.55, radius2=0.34, depth=0.5, location=(0, 0, 0))
        ho = bpy.context.active_object; hme = ho.data; bpy.data.objects.remove(ho, do_unlink=True)
        obs.append(place(fme, crowd, M_CROWD, M @ Matrix.Translation((0, 0, -2.3)), 'torch'))
        obs.append(place(hme, crowd, M_CROWD, M @ Matrix.Translation((0, 0, -3.25)) @ Matrix.Rotation(math.pi, 4, 'X'), 'torchhead'))
        groups.append(obs)
        continue
    elif kind == 'pool':
        # the flashlight's pool on the floor round the hider: dense pale dots, the light's own halftone
        rx, ry = it.get('r', (4.5, 3.4))
        n = 48
        vs = [(rx * math.cos(2 * math.pi * k / n), ry * math.sin(2 * math.pi * k / n), 0.01) for k in range(n)]
        me = bpy.data.meshes.new('pool'); me.from_pydata(vs, [], [tuple(range(n))]); me.update()
        po = bpy.data.objects.new('pool', me); flat.objects.link(po); po.location = (x, y, 0)
        if it.get('soft'):
            m = toon('poolsoft', BLUE, lin(cfg['col'].get('pool', 'dde3ff')), CELLS, thr=9.0, rmin=0.0, rmax=it.get('dot', 0.45))
            nt = m.node_tree
            mr = next(nd for nd in nt.nodes if nd.bl_idname == 'ShaderNodeMapRange')
            tc = nt.nodes.new('ShaderNodeTexCoord'); sepo = nt.nodes.new('ShaderNodeSeparateXYZ')
            nt.links.new(tc.outputs['Object'], sepo.inputs[0])
            ux = nt.nodes.new('ShaderNodeMath'); ux.operation = 'DIVIDE'; ux.inputs[1].default_value = rx
            uy = nt.nodes.new('ShaderNodeMath'); uy.operation = 'DIVIDE'; uy.inputs[1].default_value = ry
            nt.links.new(sepo.outputs['X'], ux.inputs[0]); nt.links.new(sepo.outputs['Y'], uy.inputs[0])
            cv = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(ux.outputs[0], cv.inputs['X']); nt.links.new(uy.outputs[0], cv.inputs['Y'])
            ln2 = nt.nodes.new('ShaderNodeVectorMath'); ln2.operation = 'LENGTH'; nt.links.new(cv.outputs[0], ln2.inputs[0])
            for l in list(mr.inputs['Value'].links): nt.links.remove(l)
            nt.links.new(ln2.outputs['Value'], mr.inputs['Value'])
            mr.inputs['From Min'].default_value = it.get('core', 0.25); mr.inputs['From Max'].default_value = 1.0
            mr.inputs['To Min'].default_value = it.get('dot', 0.45); mr.inputs['To Max'].default_value = 0.0
            setmat(po, m)
        else:
            setmat(po, flatmat('pool', lin(it['flat'])) if it.get('flat') else toon('pool', BLUE, lin(cfg['col'].get('pool', 'b9c5ff')), CELLS, thr=9.0, rmin=it.get('dot', 0.36), rmax=it.get('dot', 0.36)))
        continue
    elif kind == 'decoy':
        obs = prop(it['prop'], x, y, yaw, coll=single, mat=M_SINGLE)
        if it.get('name'): targets[it['name']] = obs
        groups.append(obs)
    else:
        obs = prop(kind, x, y, yaw)
        if it.get('name'): targets[it['name']] = obs
        groups.append(obs)

# the cast shadows: each group's box corners pushed down the light onto the floor, their outline (convex hull) a flat
# polygon of dots - the shaded side's halftone, always on; no lines


def hull(pts):
    pts = sorted(set(pts))
    if len(pts) < 3: return pts
    def cross(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0: hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


M_SHADOW = toon('shadow', BLUE, DOT, CELLS, thr=9.0, rmin=cfg.get('shadow_r', 0.3), rmax=cfg.get('shadow_r', 0.3))
SDIR = Vector(cfg.get('shadow_light', cfg.get('light', (-0.6, -0.35, 0.72)))).normalized()
for (cx, cy, (crx, cry)) in contacts:
    n = 40
    vs = [(cx + crx * math.cos(2 * math.pi * k / n), cy + cry * math.sin(2 * math.pi * k / n), 0.015) for k in range(n)]
    me = bpy.data.meshes.new('contact'); me.from_pydata(vs, [], [tuple(range(n))]); me.update()
    co_ = bpy.data.objects.new('contact', me); flat.objects.link(co_); setmat(co_, M_SHADOW)
if cfg.get('shadows', True):
    sh = bpy.data.collections.new('Shadows'); sc.collection.children.link(sh)
    for obs in groups:
        for o in obs:  # one hull per piece: a body's limbs and head each throw their own
            pts = []
            for c in o.bound_box:
                p = o.matrix_world @ Vector(c)
                q = p - SDIR * (max(p.z, 0.0) / SDIR.z)
                pts.append((round(q.x, 4), round(q.y, 4)))
            hp = hull(pts)
            if len(hp) < 3: continue
            me = bpy.data.meshes.new('sh')
            me.from_pydata([(u, v, 0.02) for (u, v) in hp], [], [tuple(range(len(hp)))]); me.update()
            so = bpy.data.objects.new('sh', me); sh.objects.link(so); setmat(so, M_SHADOW)

# ---------------------------------------------------------------- the camera
cam = bpy.data.cameras.new('cam'); cam.lens = cfg['lens']; cam.clip_start = 0.5; cam.clip_end = 2000
co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
tgt = Vector(cfg['look']); el = math.radians(cfg['elev']); az = math.radians(cfg.get('azim', 0)); dist = cfg['dist']
pos = tgt + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * dist
co.location = pos
d = (tgt - pos).normalized()
co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
co.rotation_euler.rotate_axis('Z', math.radians(cfg.get('roll', 0)))
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
if cfg.get('shift'): cam.shift_x, cam.shift_y = cfg['shift']
bpy.context.view_layer.update()

# ---------------------------------------------------------------- the brackets: flat yellow on a plane in front of the camera
fr = cam.view_frame(scene=sc)  # top right, bottom right, bottom left, top left (camera space, at the frame's depth)
zf = fr[0].z
left, right, top, bot = fr[2].x, fr[0].x, fr[0].y, fr[1].y
PX = (right - left) / W


def to_local(u, v):
    return Vector((left + (right - left) * u, bot + (top - bot) * v, zf))


def rect_of(obs, pad):
    us, vs = [], []
    for o in obs:
        for c in o.bound_box:
            p = world_to_camera_view(sc, co, o.matrix_world @ Vector(c))
            us.append(p.x); vs.append(p.y)
    u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)
    du, dv = (u1 - u0) * pad, (v1 - v0) * pad
    return u0 - du, u1 + du, v0 - dv, v1 + dv


verts, faces = [], []


def quad(u0, v0, u1, v1):  # a screen-space rectangle, in pixels
    i = len(verts)
    for (u, v) in ((u0, v0), (u1, v0), (u1, v1), (u0, v1)):
        verts.append(to_local(u / W, v / H))
    faces.append((i, i + 1, i + 2, i + 3))


def bracket(r, arm_px, th_px, plus):
    u0, u1, v0, v1 = r[0] * W, r[1] * W, r[2] * H, r[3] * H
    t = th_px
    for (cx, cy, sx, sy) in ((u0, v0, 1, 1), (u1, v0, -1, 1), (u1, v1, -1, -1), (u0, v1, 1, -1)):
        quad(min(cx, cx + sx * arm_px), min(cy, cy + sy * t), max(cx, cx + sx * arm_px), max(cy, cy + sy * t))
        quad(min(cx, cx + sx * t), min(cy, cy + sy * arm_px), max(cx, cx + sx * t), max(cy, cy + sy * arm_px))
    for (pu, pv, s) in plus:  # small + marks (u, v in 0..1 of the bracket), s px
        cx, cy = u0 + (u1 - u0) * pu, v0 + (v1 - v0) * pv
        quad(cx - s / 2, cy - t / 2, cx + s / 2, cy + t / 2)
        quad(cx - t / 2, cy - s / 2, cx + t / 2, cy + s / 2)


for b in cfg.get('brackets', []):
    r = rect_of(targets[b['target']], b.get('pad', 0.12))
    if b.get('square'):
        cu, cv = (r[0] + r[1]) / 2, (r[2] + r[3]) / 2
        hw = max((r[1] - r[0]) * W, (r[3] - r[2]) * H) / 2
        r = (cu - hw / W, cu + hw / W, cv - hw / H, cv + hw / H)
    bracket(r, b.get('arm', 40), b.get('th', 6), b.get('plus', []))
for p in cfg.get('marks', []):  # loose + marks (u, v in 0..1 of the frame)
    cx, cy, s, t = p[0] * W, p[1] * H, p[2], p[3]
    quad(cx - s / 2, cy - t / 2, cx + s / 2, cy + t / 2)
    quad(cx - t / 2, cy - s / 2, cx + t / 2, cy + s / 2)
if verts:
    me = bpy.data.meshes.new('brackets'); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    bo = bpy.data.objects.new('brackets', me); flat.objects.link(bo); setmat(bo, M_YEL)
    BRACKETS = bo
    bo.parent = co; bo.matrix_parent_inverse = Matrix.Identity(4); bo.matrix_basis = Matrix.Identity(4)
    bo.location = (0, 0, 0)
    # (slightly toward the camera from the frame's depth, still past clip start)
    s = 0.98
    bo.scale = (s, s, s)

# ---------------------------------------------------------------- the world, the lines, the render
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = BLUE
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.0
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'; sc.cycles.samples = cfg.get('samples', 6); sc.cycles.use_denoising = False
sc.cycles.max_bounces = 0
sc.render.filter_size = cfg.get('filter', 1.0)
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
sc.render.use_freestyle = True
sc.render.line_thickness_mode = 'ABSOLUTE'
vl = sc.view_layers[0]; vl.use_freestyle = True
fs = vl.freestyle_settings
fs.crease_angle = math.radians(cfg.get('crease', 140))
for ls in list(fs.linesets): fs.linesets.remove(ls)


DNEAR, DFAR = cfg.get('depth', (cfg['dist'] * 0.7, cfg['dist'] * 1.6))


def lineset(name, coll, col, th, outline=True):
    """outline: silhouettes, borders, outer contours (heavy); else the creases inside a shape (light)"""
    ls = fs.linesets.new(name)
    ls.select_by_visibility = True; ls.visibility = 'VISIBLE'
    ls.select_by_edge_types = True
    ls.select_silhouette = outline; ls.select_border = cfg.get('borders', False); ls.select_external_contour = False  # (round 5: the kit box's open seam drew a diagonal across the hider's face)
    ls.select_crease = not outline
    ls.select_by_collection = True; ls.collection = coll; ls.collection_negation = 'INCLUSIVE'
    st = bpy.data.linestyles.new(name); ls.linestyle = st
    st.color = col[:3]; st.thickness = th; st.caps = 'ROUND'
    st.use_chaining = True
    # (thinner further off: the near figures carry the weight, the back rows recede)
    m = st.thickness_modifiers.new('depth', 'DISTANCE_FROM_CAMERA')
    m.blend = 'MULTIPLY'; m.range_min = DNEAR; m.range_max = DFAR; m.value_min = 1.0; m.value_max = cfg.get('far_k', 0.55)
    return ls


LT = cfg.get('line_px', 3.0); LTS = cfg.get('line_px_single', LT)
lineset('crowd_o', crowd, LINEW, LT * cfg.get('outline_k', 1.35))
lineset('crowd_c', crowd, LINEW, LT * cfg.get('crease_k', 0.7), outline=False)
lineset('single_o', single, LINEB, LTS * cfg.get('outline_k', 1.35))
lineset('single_c', single, LINEB, LTS * cfg.get('crease_k', 0.7), outline=False)
sc.render.image_settings.file_format = 'PNG'
if cfg.get('debug_normals'):
    dm = bpy.data.materials.new('dbg'); dm.use_nodes = True; nt = dm.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    o_ = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); g_ = nt.nodes.new('ShaderNodeNewGeometry')
    vm = nt.nodes.new('ShaderNodeVectorMath'); vm.operation = 'MULTIPLY_ADD'; vm.inputs[1].default_value = (0.5, 0.5, 0.5); vm.inputs[2].default_value = (0.5, 0.5, 0.5)
    nt.links.new(g_.outputs['Normal'], vm.inputs[0]); nt.links.new(vm.outputs[0], em.inputs['Color']); nt.links.new(em.outputs[0], o_.inputs['Surface'])
    for o in sc.objects:
        if o.type == 'MESH' and o.data.materials: o.data.materials.clear(); o.data.materials.append(dm)
    sc.render.use_freestyle = False
beam = None
BR = globals().get('BRACKETS')
if cfg.get('beam'):
    bm_ = cfg['beam']
    tr = rect_of(targets[bm_['target']], 0.0)
    u1 = (tr[0] + tr[1]) / 2 + bm_.get('off', (0, 0))[0]; v1 = (tr[2] + tr[3]) / 2 + bm_.get('off', (0, 0))[1]
    p0 = Vector((bm_['from'][0] * W, bm_['from'][1] * H)); p1 = Vector((u1 * W, v1 * H))
    dvec = (p1 - p0).normalized(); nrm = Vector((-dvec.y, dvec.x))
    w0, w1 = bm_.get('w0', 30) / 2, bm_.get('w1', 300) / 2
    pts = [p0 + nrm * w0, p0 - nrm * w0]
    for k in range(17):  # the far end rounded: a half ellipse past p1
        a = math.pi / 2 - math.pi * k / 16
        pts.append(p1 + dvec * (w1 * 0.55 * math.cos(a)) - nrm * (w1 * math.sin(a)))
    vv = [to_local(q.x / W, q.y / H) for q in pts]
    me = bpy.data.meshes.new('beam'); me.from_pydata([tuple(v) for v in vv], [], [tuple(range(len(vv)))]); me.update()
    beam = bpy.data.objects.new('beam', me); flat.objects.link(beam)
    m = bpy.data.materials.new('beam'); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    o_ = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); tp = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = bm_.get('alpha', 0.3)
    em.inputs['Color'].default_value = lin(bm_.get('col', 'e6ebff'))
    nt.links.new(tp.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o_.inputs['Surface'])
    setmat(beam, m)
    beam.parent = co; beam.matrix_parent_inverse = Matrix.Identity(4); beam.matrix_basis = Matrix.Identity(4)
    beam.scale = (0.97, 0.97, 0.97)
    beam.hide_render = True
if BR is not None and beam is not None: BR.hide_render = True
base = OUT if beam is None else OUT[:-4] + '_base.png'
sc.render.filepath = base
bpy.ops.render.render(write_still=True)
if beam is not None:
    over = OUT[:-4] + '_beam.png'
    for o in sc.objects: o.hide_render = not (o is beam or o is BR)
    beam.hide_render = False
    if BR is not None: BR.hide_render = False
    sc.render.film_transparent = True; sc.render.use_freestyle = False
    sc.render.image_settings.color_mode = 'RGBA'
    sc.render.filepath = over
    bpy.ops.render.render(write_still=True)
    # laid over in the sequencer (alpha over), still Blender
    cs = bpy.data.scenes.new('comp')
    cs.render.resolution_x, cs.render.resolution_y, cs.render.resolution_percentage = W, H, 100
    cs.view_settings.view_transform = 'Standard'
    se = cs.sequence_editor_create()
    st = se.strips if hasattr(se, 'strips') else se.sequences
    a = st.new_image('base', base, 1, 1); b = st.new_image('beam', over, 2, 1)
    b.blend_type = 'ALPHA_OVER'
    cs.frame_start = cs.frame_end = 1
    cs.render.use_sequencer = True
    cs.render.image_settings.file_format = 'PNG'; cs.render.image_settings.color_mode = 'RGB'
    cs.render.filepath = OUT
    bpy.ops.render.render(write_still=True, scene=cs.name)
print('RENDERED', OUT)
