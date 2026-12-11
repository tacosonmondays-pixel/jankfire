# Deep Space finisher -> Roblox (11 Dec): bakes the v10 bodies into R15 KeyframeSequences (plain Python, no Blender).
# The poses are the animatic's own (avatar_kit: mocap clips cross-faded, additive glances, never hand-posed), read from
# the exporters' per-frame part frames; each R15 joint gets the rotation between its two parts, so any R15 avatar plays the
# same acting. The LowerTorso pose (the Root joint) carries the hips: the clip's own sideways and forward travel, and a
# height that keeps the R15's feet on the floor every frame (the kit's legs are longer than R15's: the kit grounds its own
# lowest point, this grounds the R15 feet the same way). Hands and feet follow their arms and legs.
#   python deepspace_rbx_bake.py <space.json> <kitchen.json> <out dir> [<keys dir>]
# writes deepspace_player_film.rbxm (frames 0..LAST at 24 fps, the player on the bridge roof) and deepspace_cook_film.rbxm
# (K1A..K3B: K1 the mirrored cook, K2-K3 as shot; a held key at the K1|K2 cut so the switch never blends), plus
# film_places.json: where each body's HumanoidRootPart stands (stage / kitchen space) for FinisherDeepData.
import json, math, os, subprocess, sys

SPACE, KITCHEN, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)


def m9(a): return [[a[0], a[1], a[2]], [a[3], a[4], a[5]], [a[6], a[7], a[8]]]
def mm(A, B): return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def mt(A): return [[A[j][i] for j in range(3)] for i in range(3)]
def mv(A, v): return [sum(A[i][k] * v[k] for k in range(3)) for i in range(3)]
def add(a, b): return [a[i] + b[i] for i in range(3)]
def sub(a, b): return [a[i] - b[i] for i in range(3)]


XA = [[-1, 0, 0], [0, 1, 0], [0, 0, 1]]
I3 = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]


def orth(R):
    """re-orthonormalise (Gram-Schmidt on the columns: up first, then back), so rounding never shears a joint"""
    up = [R[i][1] for i in range(3)]; n = math.sqrt(sum(x * x for x in up)); up = [x / n for x in up]
    bk = [R[i][2] for i in range(3)]; d = sum(bk[i] * up[i] for i in range(3)); bk = [bk[i] - d * up[i] for i in range(3)]
    n = math.sqrt(sum(x * x for x in bk)); bk = [x / n for x in bk]
    rt = [up[1] * bk[2] - up[2] * bk[1], up[2] * bk[0] - up[0] * bk[2], up[0] * bk[1] - up[1] * bk[0]]
    return [[rt[i], up[i], bk[i]] for i in range(3)]


# R15: (part, parent part, the kit's part name or None for a held identity)
TREE = [('LowerTorso', 'HumanoidRootPart', 'LowerTorso'), ('UpperTorso', 'LowerTorso', 'UpperTorso'), ('Head', 'UpperTorso', 'Head'),
        ('RightUpperArm', 'UpperTorso', 'RightUpperArm'), ('RightLowerArm', 'RightUpperArm', 'RightLowerArm'), ('RightHand', 'RightLowerArm', None),
        ('LeftUpperArm', 'UpperTorso', 'LeftUpperArm'), ('LeftLowerArm', 'LeftUpperArm', 'LeftLowerArm'), ('LeftHand', 'LeftLowerArm', None),
        ('RightUpperLeg', 'LowerTorso', 'RightUpperLeg'), ('RightLowerLeg', 'RightUpperLeg', 'RightLowerLeg'), ('RightFoot', 'RightLowerLeg', None),
        ('LeftUpperLeg', 'LowerTorso', 'LeftUpperLeg'), ('LeftLowerLeg', 'LeftUpperLeg', 'LeftLowerLeg'), ('LeftFoot', 'LeftLowerLeg', None)]
KIDS = {}
for p, par, _ in TREE: KIDS.setdefault(par, []).append(p)
HRP_Y = 3.0           # an R15's HumanoidRootPart over its soles (HipHeight 2 + half the root's 2)
SWAP = lambda n: n.replace('Left', '#').replace('Right', 'Left').replace('#', 'Right')


def r15_low(c, F):
    """the lowest sole point of an R15 posed by part frames F with its LowerTorso centre at c (avatar space)"""
    lo = 1e9
    for s, hx in (('Right', 0.5), ('Left', -0.5)):
        hip = add(c, mv(F['LowerTorso'], [hx, -0.2, 0]))
        Ru, Rl = F[s + 'UpperLeg'], F[s + 'LowerLeg']
        knee = add(add(hip, mv(Ru, [0, -0.4208, 0])), mv(Ru, [0, -0.4009, 0]))
        ankle = add(add(knee, mv(Rl, [0, -0.3792, 0])), mv(Rl, [0, -0.5472, 0]))
        foot = add(ankle, mv(Rl, [0, -0.1019, 0]))
        for dx in (-0.45, 0.45):
            for dz in (-0.5, 0.5):
                lo = min(lo, add(foot, mv(Rl, [dx, -0.15, dz]))[1])
    return lo


def joint_poses(F, c):
    """R15 Pose CFrames (pos, R) per part from avatar-space part frames F and the LowerTorso centre c"""
    c = [c[0], -r15_low([c[0], 0.0, c[2]], F), c[2]]   # the kit's sideways / forward hips, the R15's soles on y = 0
    out = {}
    FL = F['LowerTorso']
    out['LowerTorso'] = (sub(sub(c, [0, HRP_Y - 1.0, 0]), mv(FL, [0, 0.2, 0])), FL)
    for p, par, kit in TREE[1:]:
        out[p] = ([0, 0, 0], mm(mt(F[par]), F[p]) if kit else I3)
    return out, c


def frames_of(F9, mirror=False):
    F = {k: orth(m9(v)) for k, v in F9.items()}
    if mirror:   # the pose's mirror image: each side takes the other's frame, flipped across the body's own x
        F = {SWAP(k): mm(mm(XA, R), XA) for k, R in F.items()}
    for p, par, kit in TREE:
        if not kit: F[p] = F[par]
    return F


ref = [0]
def nref(): ref[0] += 1; return 'RBX%08X' % ref[0]


def cf_xml(pos, R):
    v = list(pos) + [R[i][j] for i in range(3) for j in range(3)]
    tags = ['X', 'Y', 'Z', 'R00', 'R01', 'R02', 'R10', 'R11', 'R12', 'R20', 'R21', 'R22']
    return '<CoordinateFrame name="CFrame">%s</CoordinateFrame>' % ''.join('<%s>%.5f</%s>' % (t, x, t) for t, x in zip(tags, v))


def pose_xml(part, P, ease):
    pos, R = P.get(part, ([0, 0, 0], I3))
    kids = ''.join(pose_xml(k, P, ease) for k in KIDS.get(part, []))
    wt = 0 if part == 'HumanoidRootPart' else 1
    return ('<Item class="Pose" referent="%s"><Properties><string name="Name">%s</string>%s<float name="Weight">%d</float>'
            '<token name="EasingStyle">%d</token><token name="EasingDirection">0</token></Properties>%s</Item>') % (nref(), part, cf_xml(pos, R), wt, ease, kids)


def write_kfs(name, keys, path):
    """keys: [(time, poses, ease)]; ease 0 = linear, 1 = constant (held to the next key)"""
    if len(sys.argv) > 4:   # a readable copy of the keys (for a Studio pose check without uploading)
        os.makedirs(sys.argv[4], exist_ok=True)
        json.dump([[t, {p: [[round(x, 4) for x in P[p][0]], [round(x, 5) for r in P[p][1] for x in r]] for p in P}] for (t, P, e) in keys],
                  open(os.path.join(sys.argv[4], name + '_keys.json'), 'w'))
    items = ''.join('<Item class="Keyframe" referent="%s"><Properties><string name="Name">Keyframe</string><float name="Time">%.5f</float></Properties>%s</Item>'
                    % (nref(), t, pose_xml('HumanoidRootPart', P, e)) for (t, P, e) in keys)
    xml = ('<roblox xmlns:xmime="http://www.w3.org/2005/05/xmlmime" version="4"><Item class="KeyframeSequence" referent="%s"><Properties>'
           '<string name="Name">%s</string><bool name="Loop">false</bool><token name="Priority">5</token></Properties>%s</Item></roblox>' % (nref(), name, items))
    xp = path + 'x'; open(xp, 'w', encoding='utf-8').write(xml)
    rojo = os.environ.get('ROJO') or os.path.join(os.path.expanduser('~'), '.aftman', 'tool-storage', 'rojo-rbx', 'rojo', '7.7.1', 'rojo.exe')
    proj = path + '.project.json'
    open(proj, 'w', encoding='utf-8').write(json.dumps({'name': name, 'tree': {'$path': os.path.basename(xp)}}))
    subprocess.run([rojo, 'build', proj, '-o', path], check=True, capture_output=True); os.remove(proj)
    print('KFS', path, len(keys), 'keys', os.path.getsize(path), 'bytes')


def cf_out(pos, R): return [round(x, 4) for x in pos] + [round(R[i][j], 5) for i in range(3) for j in range(3)]


places = {}
# ---------------------------------------------------------------- the player (stage space)
sj = json.load(open(SPACE)); fx = sj['fixed']; fps = fx['fps']; p0 = fx['p0']
keys = []; rav0 = None; lows = []
for fr in sj['frames']:
    F = frames_of(fr['parts'])
    lt = fr['lt']; ltR = m9(lt[3:]); rav = mm(ltR, mt(F['LowerTorso']))
    if rav0 is None: rav0 = rav
    c = mv(mt(rav), sub(lt[:3], p0))
    P, c2 = joint_poses(F, c); lows.append(round(c2[1] - c[1], 3))
    keys.append((fr['f'] / fps, P, 0))
drift = max(abs(rav[i][j] - rav0[i][j]) for i in range(3) for j in range(3))
print('player: avatar frame drift', round(drift, 5), '| R15 hip drop vs the kit: min', min(lows), 'max', max(lows))
write_kfs('DeepSpacePlayerFilm', keys, os.path.join(OUT, 'deepspace_player_film.rbxm'))
places['player'] = {'hrp': cf_out(add(p0, mv(rav0, [0, HRP_Y, 0])), rav0), 'origin': p0, 'rav': cf_out([0, 0, 0], rav0)[3:]}

# ---------------------------------------------------------------- the cook (kitchen space); K1 mirrored in its own room
kj = json.load(open(KITCHEN)); rav = m9(kj['rav']); org = kj['origin']
mc = kj['mirror']['c']; n = kj['mirror']['n']; off = kj['mir_off']
MR = [[(1 if i == j else 0) - 2 * n[i] * n[j] for j in range(3)] for i in range(3)]
mrav = mm(mm(MR, rav), XA); morg = add(add(mc, mv(MR, sub(org, mc))), off)
k1a = kj['k1'][0]; k1b = kj['k1'][1]
keys = []
for fr in kj['frames']:
    mir = bool(fr.get('mir')); F = frames_of(fr['parts'], mirror=mir)
    c = fr['c']
    if mir: c = [-c[0], c[1], c[2]]
    P, _ = joint_poses(F, c)
    keys.append(((fr['f'] - k1a) / fps, P, 1 if fr['f'] == k1b else 0))
write_kfs('DeepSpaceCookFilm', keys, os.path.join(OUT, 'deepspace_cook_film.rbxm'))
places['cook'] = {'hrp': cf_out(add(org, mv(rav, [0, HRP_Y, 0])), rav), 'origin': org,
                  'hrp_k1': cf_out(add(morg, mv(mrav, [0, HRP_Y, 0])), mrav), 'origin_k1': morg, 'k1_len': (k1b - k1a + 1) / fps}
json.dump(places, open(os.path.join(OUT, 'film_places.json'), 'w'), indent=1)
print('BAKE DONE', places)
