# Deep Space finisher -> Roblox (11 Dec): the v10 animatic's space shots, exported instead of rendered. The owner OK'd v10
# as the cut ("okay lets build the cutscne in roblox lets make it look pretty"), so the game plays THE SAME shots, timing
# and cameras: this runs deepspace_animatic10.py unchanged up to its render and writes, in place of the frames:
#   <out>/space.json   per frame (24 fps): the camera (stage CFrame + vertical fov), the player's parts (avatar-space
#                      rotations for the animation bake, the LowerTorso's stage CFrame), the effect values the animatic
#                      keys (jaw state, ring spin, halo / core glow, beam, landing, cracks, burst), the sun / rim lights;
#                      and the fixed things: the planet, the target, the crack network, the lifted rocks, the railing
#   <glb>              the ship as Roblox mesh pieces (deepspace_ship.glb): per take (body, J0..J6) and role; the hull
#                      banded by its plate tone (the paint's ramp) and cut into pieces of at most 9000 triangles
# Stage space (studs): the ship's own frame (its pitch taken out), Blender (x, y, z) -> Roblox (x, z, -y), 1 / AV_S studs
# per ship unit (the avatar is R15 size at AV_S). FinisherDeep places the stage; the planet keeps its true size.
#   blender -b --factory-startup -P deepspace_rbx_space.py -- <out dir> <ship.glb | none>
# The upload (asset 72613822824764, 11 Dec) comes into Studio mirrored in x and turned a quarter (each piece in its own
# <name>_Node model, plus the unused planet_sphere). Fix, once, on the template: A = piece.CFrame * CFrame.new(its export
# centre):Inverse() from any piece; every piece CFrame = CFrame.Angles(0, pi, 0) * A:Inverse() * piece.CFrame (x-mirror +
# half-turn = a z-mirror, which the left-right symmetric ship doesn't show; all 42 land within 0.1 stud of ship_pieces.json);
# pieces straight into the model, Node models / planet_sphere / PackageLink removed, WorldPivot = identity.
import os, sys
_here = os.path.dirname(os.path.abspath(__file__))
_args = sys.argv[sys.argv.index('--') + 1:]
OUT_DIR, GLB = _args[0], (_args[1] if len(_args) > 1 else 'none')
os.makedirs(OUT_DIR, exist_ok=True)
src = open(os.path.join(_here, 'deepspace_animatic10.py'), encoding='utf-8').read()
CUT = "sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('SAMPLES', 10))"
assert CUT in src
src = src[:src.index(CUT)]
src = src.replace("MOCAP = os.path.join(os.path.dirname(_here), 'thumb', 'mocap')",
                  "MOCAP = os.environ.get('MOCAP_DIR') or os.path.join(os.path.dirname(_here), 'thumb', 'mocap')")
sys.argv = [sys.argv[0], '--', os.path.join(OUT_DIR, '_frames')]
exec(compile(src, 'deepspace_animatic10', 'exec'))

import bmesh
SI = SHIP_M.inverted(); SI3 = SI.to_3x3()
MB = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))   # Blender vector -> Roblox vector
K = 1.0 / AV_S


def sp(v):
    """a Blender world point -> stage studs"""
    l = SI @ Vector(v); return [round(l.x * K, 4), round(l.z * K, 4), round(-l.y * K, 4)]


def sv(v):
    """a Blender world direction -> stage (unit)"""
    l = (MB @ (SI3 @ Vector(v))).normalized(); return [round(l.x, 5), round(l.y, 5), round(l.z, 5)]


def srot(R3):
    """a Blender world rotation (columns = the thing's own x, y, z) -> a stage rotation, row-major 9"""
    R = MB @ SI3 @ R3; return [round(R[i][j], 5) for i in range(3) for j in range(3)]


def cf12(p, R3):
    return sp(p) + srot(R3)


def vfov(lens):
    hf = 2 * math.atan(36.0 / (2 * lens)); return round(math.degrees(2 * math.atan(math.tan(hf / 2) * 9 / 16)), 4)


PART_OF = {'LT': 'LowerTorso', 'UT': 'UpperTorso', 'HD': 'Head', 'UAR': 'RightUpperArm', 'LAR': 'RightLowerArm',
           'UAL': 'LeftUpperArm', 'LAL': 'LeftLowerArm', 'ULR': 'RightUpperLeg', 'LLR': 'RightLowerLeg',
           'ULL': 'LeftUpperLeg', 'LLL': 'LeftLowerLeg'}
VIS = ('S1_far', 'S2_roof', 'S2_lean', 'S3_arms', 'S4_eyes', 'S5_raise')
frames = []
spin_ = 0.0
for f in range(0, LAST + 1):
    sc.frame_set(f)
    name, u, ts = shot_at(f)
    t9 = (f - SH['F2_boom'][0]) / FPS
    fr = {'f': f, 'shot': name, 'u': round(u, 5)}
    M_ = CAM.matrix_world
    fr['cam'] = cf12(M_.to_translation(), M_.to_3x3().normalized()); fr['fov'] = vfov(cam_d.lens)
    # the player: avatar-space part frames (for the bake) and the LowerTorso placed on the stage
    PP = ppose(f)
    parts = {}
    for (pname, key, Fm, c) in pose(PP[0], PP[1]):
        parts[PART_OF[pname]] = [round(Fm[i][j], 5) for i in range(3) for j in range(3)]
        if pname == 'LT':
            wp = P0 + (SR @ (_C @ (_TURN @ c))) * AV_S; wR = SR @ (_C @ (_TURN @ Fm))
            fr['lt'] = cf12(wp, wR)
        if pname == 'HD':
            wp = P0 + (SR @ (_C @ (_TURN @ c))) * AV_S; wR = SR @ (_C @ (_TURN @ Fm))
            fr['hd'] = cf12(wp, wR)
    fr['parts'] = parts
    fr['vis'] = 1 if (name in VIS or f >= OTS0) else 0
    # the keyed effect values, read back from the scene at this frame
    js = next((k_ for k_, objs in JAWS.items() if not objs[0].hide_render), 0)
    fr['js'] = js
    fr['spin'] = round(math.degrees(RING_OBJS[0].rotation_euler.x), 3)
    fr['hk'] = round(HALO_MR.inputs['To Max'].default_value, 3); fr['ck'] = round(CORE_EM.inputs['Strength'].default_value, 3)
    fr['beam'] = 0 if BEAM.hide_render else 1
    if not BEAM.hide_render:
        mw = BEAM.matrix_world; sx = mw.to_scale()
        fr['blen'] = round(sx.z * K, 3); fr['br'] = round(sx.x * K, 4)
        cw = SHIP_M @ core_local(JSTATES[js])[0]; fr['core'] = sp(cw)
    fr['hit'] = 0 if HIT.hide_render else round(HIT.scale[0] * K, 2)
    fr['grow'] = round(GROW.outputs[0].default_value, 4)
    fr['cnet'] = 0 if CNET.hide_render else 1
    fr['planet'] = 0 if planet.hide_render else 1
    fr['t9'] = round(t9, 4)
    fr['flash'] = 0 if FLASH.hide_render else round(FLASH.scale[0] * K, 2)
    fr['flashk'] = round(FLASH_EM.inputs['Strength'].default_value, 3)
    fr['x'] = 0 if XS[0].hide_render else [round(XS[0].scale[0] * K, 2), round(XS[0].scale[1] * K, 3)]
    fr['xk'] = round(X_EM.inputs['Strength'].default_value, 3)
    fr['shock'] = 0 if SHOCK.hide_render else round(SHOCK.scale[0] * K, 2)
    fr['shockk'] = round(RING_EM.inputs['Strength'].default_value, 3)
    fr['dust'] = 0 if DUST.hide_render else round(DUST.scale[0] * K, 2)
    fr['dustk'] = round(DUST_K.inputs[1].default_value * max(1.0, DUST.scale[0]), 4)
    fr['rim'] = [round(rim_d.energy, 2)] + [round(x, 3) for x in rim_d.color]
    fr['rimat'] = sp(rim_o.location)
    fr['pract'] = [round(pl_d.energy, 2)] + sp(pl_o.location)
    fr['sunup'] = 0 if SUNB.hide_render else 1
    fr['sun'] = sv(SUNB.location - (_CL if name == 'S2_lean' else _C2))
    fr['sunsc'] = round(SUNB.scale[0] / SUN_SC0[0][0], 3)
    fr['dawn'] = [round(dawn_d.energy, 3)] + sv(dawn_o.matrix_world.to_3x3() @ Vector((0, 0, -1)))
    fr['dawnp'] = round(dawnp_d.energy, 3)
    fr['suns'] = [round(sd_.energy, 3) for sd_, en_ in SUNS]
    fr['city'] = round(CITYK.outputs[0].default_value, 3)
    frames.append(fr)
    if f % 50 == 0: print('EXPORT frame', f, name)

# the fixed things
crack = []
for (pts, b0) in paths:
    tot = max(1, len(pts) - 1)
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        p0, d0 = on_sphere(x0, y0); p1, d1 = on_sphere(x1, y1)
        w0 = 2.2 * KS * (1 - 0.7 * (i / tot)) * (0.7 if b0 > 0 else 1.0)
        bt = min(1.0, b0 + (1 - b0) * (i / tot) * 0.9 + 0.02)
        crack.append({'a': sp(p0), 'b': sp(p1), 'w': round(w0 * K, 2), 'birth': round(bt, 4), 'n': sv(d0)})
lift = [{'p': sp(p_), 'd': sv(d_), 'birth': round(bt, 4), 'sp': round(sp_, 3), 'r': round(ch.dimensions.x * K / 2, 2)} for (ch, p_, d_, bt, sp_) in LIFT]
suns_fixed = [{'dir': sv(lo.matrix_world.to_3x3() @ Vector((0, 0, -1))), 'col': [round(x, 3) for x in lo.data.color], 'e': round(e, 3)} for lo, e in [(next(o for o in bpy.data.objects if o.data == sd_), en_) for sd_, en_ in SUNS]]
ring_o = RING_OBJS[0]
fixed = {
    'fps': FPS, 'shots': SHOTS, 'names': NAMES, 'dur': DUR, 'last': LAST, 'ots0': OTS0, 'lock': 12, 's5a': S5A,
    'studs_per_unit': K, 'pitch': PITCH,
    'planet': {'c': sp(PL), 'r': round(PR * K, 2)}, 'tgt': sp(TGT), 'dir': sv(DIR), 'face': sv(FACE), 'ks': round(KS * K, 4),
    'core_fire': sp(CORE_FIRE_W), 'cores': [sp(SHIP_M @ core_local(op)[0]) + [round(core_local(op)[1] * K, 3)] for op in JSTATES],
    'ring': {'origin': sp(ring_o.matrix_world.to_translation()), 'axis': sv(SR @ Vector((1, 0, 0))), 'box': sp(RINGW)},
    'p0': sp(P0), 'f': sv(F_), 'l': sv(L_), 'up': sv(U_),
    'rail': {'x': round(RAILX, 4), 'deckz': round(DECKZ, 4), 'rh': round(RH, 4), 'rw': round(RW, 4), 'py': round(PY_, 4),
             'posts': [sp(SHIP_M @ Vector((RAILX, k_ * RW / 4.0, DECKZ + RH / 2))) for k_ in range(-4, 5)],
             'post_r': round(0.045 * K, 4), 'post_h': round(RH * K, 4),
             'bars': [[sp(SHIP_M @ Vector((RAILX, 0.0, DECKZ + z_))), round(r_ * K, 4), round(RW * 2 * K, 4)] for z_, r_ in ((RH, 0.05), (RH * 0.56, 0.032))]},
    'suns': suns_fixed, 'crack': crack, 'lift': lift,
    'sun_disc_deg': 0.42, 'dawn_l': sv(DAWNL), 'lean_sun': sv(LEAN_SUN),
}
json.dump({'fixed': fixed, 'frames': frames}, open(os.path.join(OUT_DIR, 'space.json'), 'w'))
print('EXPORT space.json', len(frames), 'frames,', len(crack), 'crack segments,', len(lift), 'rocks')

if GLB == 'none':
    print('EXPORT DONE (no glb)'); sys.exit(0)

# ---------------------------------------------------------------- the ship as Roblox pieces
for o in RING_OBJS: o.rotation_euler = (0.0, 0.0, 0.0)   # the ring goes out unspun: the frames' spin turns it
bpy.context.view_layer.update()
RING_ORIGIN = Vector(sp(ring_o.matrix_world.to_translation()))
RING_BASIS = srot(ring_o.matrix_world.to_3x3().normalized())
print('RING', list(RING_ORIGIN), RING_BASIS)
dg = bpy.context.evaluated_depsgraph_get()
XF = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1))) @ Matrix.Diagonal((K, K, K, 1)) @ SI
TONES = [0.0, 0.25, 0.5, 0.75, 1.01]
groups = {}   # (take, group) -> [(verts, faces)] in stage space


def tone_of(me, poly):
    a = me.attributes.get('tone')
    if a is None: return 0.5
    if a.domain == 'FACE': return a.data[poly.index].value
    if a.domain == 'POINT': return sum(a.data[v].value for v in poly.vertices) / len(poly.vertices)
    if a.domain == 'CORNER': return sum(a.data[l].value for l in poly.loop_indices) / len(poly.loop_indices)
    return 0.5


for t, objs in TAKES.items():
    for o in objs:
        if o.type != 'MESH': continue
        role = ROLE.get(o.name, '?'); mat = o.data.materials[0].name if o.data.materials else '-'
        if mat in ('plume',): continue
        if role == '?' and mat == 'disc': role = 'disc'
        if role in ('jawU', 'jawL'): role = 'hull'
        ev = o.evaluated_get(dg); me = ev.to_mesh(); M = XF @ o.matrix_world
        vs = [M @ v.co for v in me.vertices]
        for p in me.polygons:
            g = role
            if role == 'hull':
                tv = tone_of(me, p); b = next(i for i in range(4) if tv < TONES[i + 1]); g = 'hull%d' % b
            if role == 'ring': g = 'ring'
            key = (t, g)
            groups.setdefault(key, []).append([vs[i] for i in p.vertices])
        ev.to_mesh_clear()
# the planet's sphere (unit diameter, UVs for its picture)
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
coll = bpy.context.scene.collection
made = []
CAP = 9000
for (t, g), polys in sorted(groups.items()):
    tris = [(pl[0], pl[i], pl[i + 1]) for pl in polys for i in range(1, len(pl) - 1)]
    if g == 'ring':
        chunks = [tris]   # the ring turns as one piece about its own centre
    else:
        ax = max(range(3), key=lambda i: max(v[i] for tr in tris for v in tr) - min(v[i] for tr in tris for v in tr))
        tris.sort(key=lambda tr: (tr[0][ax] + tr[1][ax] + tr[2][ax]))
        n = max(1, math.ceil(len(tris) / CAP)); per = math.ceil(len(tris) / n)
        chunks = [tris[i * per:(i + 1) * per] for i in range(n)]
    for ci, ch in enumerate(chunks):
        if not ch: continue
        lo = Vector([min(v[i] for tr in ch for v in tr) for i in range(3)]); hi = Vector([max(v[i] for tr in ch for v in tr) for i in range(3)])
        cen = (lo + hi) / 2
        if g == 'ring':
            cen = RING_ORIGIN
        bm = bmesh.new(); vmap = {}
        for tr in ch:
            vv = []
            for v in tr:
                k_ = (round(v.x, 4), round(v.y, 4), round(v.z, 4))
                if k_ not in vmap: vmap[k_] = bm.verts.new(v - cen)
                vv.append(vmap[k_])
            try: bm.faces.new(vv)
            except ValueError: pass
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
        me = bpy.data.meshes.new('%s_%s_%d' % (t, g, ci)); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = False
        o = bpy.data.objects.new(me.name, me); coll.objects.link(o)
        # glTF is y-up and Roblox reads it as is: our stage coords are already y-up, so they go out as glTF's own.
        # Blender's exporter turns z-up (x, y, z) into (x, z, -y): hand it (x, -z, y) so it lands on the stage's (x, y, z)
        me.transform(Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
        o.matrix_world = Matrix.Translation(Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))) @ cen)
        made.append((me.name, len(me.polygons), [round(x, 2) for x in cen]))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, segments=96, ring_count=48)
ps_ = bpy.context.active_object; ps_.name = 'planet_sphere'; bpy.ops.object.shade_smooth()
made.append(('planet_sphere', len(ps_.data.polygons), [0, 0, 0]))
for nm, n, c in made: print('PIECE', nm, n, c)
json.dump({'ring_origin': list(RING_ORIGIN), 'ring_basis': RING_BASIS, 'pieces': made}, open(os.path.join(OUT_DIR, 'ship_pieces.json'), 'w'))
bpy.ops.export_scene.gltf(filepath=GLB, export_format='GLB', use_selection=False, export_apply=True, export_yup=True,
                          export_normals=True, export_materials='NONE', export_texcoords=True)
print('EXPORT DONE', GLB, len(made), 'pieces')
