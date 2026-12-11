# Deep Space finisher -> Roblox (11 Dec): the v10 kitchen shots (K1 cook, K2 turn, K3 face), exported instead of rendered.
# Runs deepspace_kitchen.py unchanged up to its render and writes <out>/kitchen.json:
#   prims   every piece of the room, the street outside and the sky ring as a primitive (box, cylinder, sphere, torus,
#           cone) with its kitchen CFrame (studs: the kitchen script already works in avatar units), its size and its
#           material's colour (sRGB) and glow; the game builds them out of parts with Roblox materials
#   mprims  the same room MIRRORED about K1's camera plane, set 400 studs over: v10's K1 frames were mirrored in post so
#           the cook faces the way K2 opens (screen direction); a game can't flip a picture, so K1 plays in a mirrored
#           copy of the room, with a mirrored camera and the cook's pose mirrored (the bake swaps left and right)
#   frames  per frame (K1A..K3B): the camera (CFrame + vertical fov, the depth of field), the cook's part rotations (avatar
#           space, for the animation bake) and LowerTorso / Head CFrames, the spoon, the ring's light, the steam
#   blender -b --factory-startup -P deepspace_rbx_kitchen.py -- <out dir> <space.json>
import os, sys, json, math
_here = os.path.dirname(os.path.abspath(__file__))
_args = sys.argv[sys.argv.index('--') + 1:]
OUT_DIR, SPACE = _args[0], _args[1]
os.makedirs(OUT_DIR, exist_ok=True)
sj = json.load(open(SPACE))['fixed']
os.makedirs(os.path.join(OUT_DIR, '_k'), exist_ok=True)
json.dump({'shots': sj['shots'], 'fps': sj['fps'], 'names': sj['names'], 'dur': sj['dur']}, open(os.path.join(OUT_DIR, '_k', 'shots.json'), 'w'))
src = open(os.path.join(_here, 'deepspace_kitchen.py'), encoding='utf-8').read()
CUT = "sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('SAMPLES', 16))"
assert CUT in src
src = src[:src.index(CUT)]
src = src.replace("MOCAP = os.path.join(os.path.dirname(_here), 'thumb', 'mocap')",
                  "MOCAP = os.environ.get('MOCAP_DIR') or os.path.join(os.path.dirname(_here), 'thumb', 'mocap')")
sys.argv = [sys.argv[0], '--', os.path.join(OUT_DIR, '_k')]
exec(compile(src, 'deepspace_kitchen', 'exec'))

MB = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))
MIR_OFF = Vector((400.0, 0.0, 0.0))   # the mirrored room, in Roblox kitchen space (x over)


def lin2s(c): return round(255 * max(0.0, min(1.0, 1.055 * (c ** (1 / 2.4)) - 0.055 if c > 0.0031308 else 12.92 * c)))


def kp(v): v = Vector(v); return Vector((v.x, v.z, -v.y))
def kR(R3): return MB @ R3


def cf_list(p, R):
    return [round(p.x, 4), round(p.y, 4), round(p.z, 4)] + [round(R[i][j], 5) for i in range(3) for j in range(3)]


def vfov(lens):
    hf = 2 * math.atan(36.0 / (2 * lens)); return round(math.degrees(2 * math.atan(math.tan(hf / 2) * 9 / 16)), 4)


def mat_info(m):
    if m is None: return {'name': '-', 'col': [128, 128, 128]}
    info = {'name': m.name.split('.')[0]}
    nt = m.node_tree; p = nt.nodes.get('Principled BSDF') if nt else None
    col = None; glow = 0.0; gcol = None
    if p is not None:
        bc = p.inputs['Base Color']
        if bc.is_linked:
            br = next((n for n in nt.nodes if n.bl_idname == 'ShaderNodeTexBrick'), None)
            col = br.inputs['Color1'].default_value[:3] if br else (0.5, 0.5, 0.5)
            if br: info['mortar'] = [lin2s(c) for c in br.inputs['Mortar'].default_value[:3]]
        else: col = bc.default_value[:3]
        info['rough'] = round(p.inputs['Roughness'].default_value, 3); info['metal'] = round(p.inputs['Metallic'].default_value, 3)
        es = p.inputs['Emission Strength'].default_value
        if es > 0 and not p.inputs['Emission Strength'].is_linked:
            glow = es; gcol = p.inputs['Emission Color'].default_value[:3]
    else:
        em = next((n for n in nt.nodes if n.bl_idname == 'ShaderNodeEmission'), None) if nt else None
        if em: glow = em.inputs['Strength'].default_value; gcol = em.inputs['Color'].default_value[:3]; col = gcol
    info['col'] = [lin2s(c) for c in (col or (0.5, 0.5, 0.5))]
    if glow > 0: info['glow'] = round(glow, 2); info['gcol'] = [lin2s(c) for c in gcol]
    return info


SKIP = set(ENEMY.obs.values()) | {ENEMY.root, SP, spb, ap1, ap2, STEAM, CAM}
SKIP |= {o for o in bpy.data.objects if o.parent in ENEMY.obs.values()}
prims = []
bpy.context.view_layer.update()
for o in bpy.data.objects:
    if o in SKIP or o.type != 'MESH': continue
    base = o.data.name.split('.')[0]
    M = o.matrix_world; loc, rot, scl = M.decompose(); R = rot.to_matrix()
    m = mat_info(o.data.materials[0] if o.data.materials else None)
    bb = [Vector(c) for c in o.bound_box]   # local, before the object's scale
    lo = Vector([min(v[i] for v in bb) for i in range(3)]); hi = Vector([max(v[i] for v in bb) for i in range(3)])
    ext = Vector([(hi[i] - lo[i]) * scl[i] for i in range(3)]); cen = M @ ((lo + hi) / 2)
    kind = {'Cube': 'box', 'Cylinder': 'cyl', 'Torus': 'torus', 'Sphere': 'sphere', 'Icosphere': 'sphere', 'Cone': 'cone'}.get(base, 'box')
    pr = {'kind': kind, 'name': o.name.split('.')[0], 'cf': cf_list(kp(cen), kR(R)), 'size': [round(x, 4) for x in ext], 'mat': m}
    if kind == 'torus':
        pr['major'] = round((ext.x - (ext.z)) / 2, 4); pr['minor'] = round(ext.z / 2, 4)
    if kind == 'cone':
        pr['r1'] = 0.95; pr['r2'] = 0.25; pr['h'] = 0.8
    prims.append(pr)
print('PRIMS', len(prims))

# ---------------------------------------------------------------- per frame
PART_OF = {'LT': 'LowerTorso', 'UT': 'UpperTorso', 'HD': 'Head', 'UAR': 'RightUpperArm', 'LAR': 'RightLowerArm',
           'UAL': 'LeftUpperArm', 'LAL': 'LeftLowerArm', 'ULR': 'RightUpperLeg', 'LLR': 'RightLowerLeg',
           'ULL': 'LeftUpperLeg', 'LLL': 'LeftLowerLeg'}
frames = []
for f in range(K1A, K3B + 1):
    sc.frame_set(f); cn = epose(f)
    fr = {'f': f, 'shot': 'K1_cook' if f <= K1B else ('K2_turn' if f <= K2B else 'K3_face')}
    Mc = CAM.matrix_world
    fr['cam'] = cf_list(kp(Mc.to_translation()), kR(Mc.to_3x3().normalized())); fr['fov'] = vfov(cam_d.lens)
    fr['dof'] = [round(cam_d.dof.aperture_fstop, 3), round(cam_d.dof.focus_distance, 3)] if cam_d.dof.use_dof else 0
    parts = {}
    for (pname, key, Fm, c) in pose(cn, 0):
        parts[PART_OF[pname]] = [round(Fm[i][j], 5) for i in range(3) for j in range(3)]
        if pname in ('LT', 'HD'):
            wp = _C @ (_TE @ c); wR = _C @ (_TE @ Fm)
            fr['lt' if pname == 'LT' else 'hd'] = cf_list(kp(wp), kR(wR))
        if pname == 'LT': fr['c'] = [round(x, 5) for x in c]   # the LowerTorso's centre in avatar space (feet on y = 0)
    fr['parts'] = parts
    # the spoon in the stirring hand's frame (the lower arm's axes, from the hand point): the game welds it to LeftHand
    pw_ = parts_world(cn); RLA, _ = pw_['LAL']; hp_, sd_ = hand_of(pw_)
    Rsp = SP.matrix_world.to_3x3().normalized(); psp = SP.matrix_world.to_translation()
    fr['spoonrel'] = [round(x, 5) for x in (RLA.transposed() @ (psp - hp_))] + [round((RLA.transposed() @ Rsp)[i][j], 5) for i in range(3) for j in range(3)]
    Ms = SP.matrix_world; fr['spoon'] = cf_list(kp(Ms.to_translation()), kR(Ms.to_3x3().normalized()))
    gd = glow_o.matrix_world.to_3x3() @ Vector((0, 0, -1))
    fr['glow'] = [round(glow_d.energy, 2)] + [round(x, 4) for x in kp(glow_o.location)] + [round(x, 5) for x in kp(gd)]
    fr['fill'] = round(fill_d.energy, 2); fr['steam'] = 0 if STEAM.hide_render else 1
    fr['sring'] = round(SRING_EM.inputs['Strength'].default_value, 3); fr['halo'] = round(HALO_EM.inputs['Strength'].default_value, 3)
    frames.append(fr)

# ---------------------------------------------------------------- K1 mirrored: about the plane through K1's middle camera
km = [fr for fr in frames if fr['shot'] == 'K1_cook']; mid = km[len(km) // 2]['cam']
C0 = Vector(mid[:3]); RT = Vector((mid[3], mid[6], mid[9])).normalized()   # the camera's right (first column)
Mr = Matrix([[(1.0 if i == j else 0.0) - 2 * RT[i] * RT[j] for j in range(3)] for i in range(3)])
X = Matrix.Diagonal((-1.0, 1.0, 1.0))


def mir_p(p): p = Vector(p); return C0 + Mr @ (p - C0) + MIR_OFF


def mir_cf(c, flip_x=True):
    p = mir_p(c[:3]); R = Matrix(((c[3], c[4], c[5]), (c[6], c[7], c[8]), (c[9], c[10], c[11])))
    R2 = Mr @ R @ (X if flip_x else Matrix.Identity(3)); return cf_list(p, R2)


def mir_cam(c):
    """the mirror image of the view: forward and up mirrored, right = forward x up again (the picture flips)"""
    p = mir_p(c[:3]); R = Matrix(((c[3], c[4], c[5]), (c[6], c[7], c[8]), (c[9], c[10], c[11])))
    back = Mr @ R.col[2]; up = Mr @ R.col[1]; rt = up.cross(back)
    R2 = Matrix((rt, up, back)).transposed(); return cf_list(p, R2)


mprims = []
for pr in prims:
    q = dict(pr); q['cf'] = mir_cf(pr['cf']); mprims.append(q)
for fr in frames:
    if fr['shot'] != 'K1_cook': continue
    fr['mir'] = 1; fr['lt0'] = fr['lt']; fr['hd0'] = fr['hd']
    fr['cam'] = mir_cam(fr['cam']); fr['lt'] = mir_cf(fr['lt']); fr['hd'] = mir_cf(fr['hd']); fr['spoon'] = mir_cf(fr['spoon'])
    g = fr['glow']; gp = mir_p(g[1:4]); gd = Mr @ Vector(g[4:7]); fr['glow'] = [g[0]] + [round(x, 4) for x in gp] + [round(x, 5) for x in gd]

RAV = kR(_C @ _TE)
json.dump({'rav': [round(RAV[i][j], 5) for i in range(3) for j in range(3)], 'origin': [0.0, 0.0, 0.0], 'prims': prims, 'mprims': mprims, 'mir_off': list(MIR_OFF), 'mirror': {'c': list(C0), 'n': list(RT)},
           'frames': frames, 'k1': [K1A, K1B], 'k2': [K2A, K2B], 'k3': [K3A, K3B],
           'win': [round(x, 4) for x in kp(WIN)], 'pot': [round(x, 4) for x in kp(POT)], 'lamp': [round(x, 4) for x in kp(LP)],
           'hood': [round(x, 4) for x in kp(Vector((HX, YB - 0.9, HZ - 0.3)))], 'skyring': [round(x, 4) for x in kp(SKYP)],
           'room': {'xl': XL, 'xr': XR, 'yf': YF, 'yb': YB, 'zc': ZC, 'wt': WT}},
          open(os.path.join(OUT_DIR, 'kitchen.json'), 'w'))
print('KITCHEN EXPORT DONE', len(prims), 'prims', len(frames), 'frames')
