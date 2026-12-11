# a first-person flourish clip (Anims key format) from a Mixamo clip of a gun held in the hand: a draw or an inspect
# (gun-models, 3 Dec 2026: the flourish system, plan in side-session-notes/<main>/flourish-system-plan-3dec.md).
# mocap_vm.py does the same for a mocap swing with the scythe; this one is for a gun in the fist, and the eye follows
# the head (an inspect shows what the body looks at)
#   py mocap_hold.py <clip.json from tools/blender/mocap_sample.py> <name> --wid ar --win a,e --dur d
#        [--ref t | --grip <clip.json>@t] [--rotref t] [--hand L] [--posk 0.6] [--rotk 1] [--turnk 1] [--devk 1] [--slerp] [--blend 0.3,0.3] [--every 2]
#        [--warp s:t,s:t,...] [--event t,name ...] [--mjs out.txt] [--json out.json] [--skin id] [--eyefix t] [--eyelevel]
#        [--xk 1] [--away kx,ky] [--bump t0,t1,dx,dy,dz ...] [--rbump t0,t1,rx,ry,rz ...]
# how:
#   * the gun sits rigidly in the fist (the hand bone's frame times a fixed turn O; the grip point is the fist's middle,
#     mocap_lib.grip_frames' g). O is found at a reference frame where the gun is at the ready: --ref t (a time in this
#     clip), or --grip other.json@t (another clip's frame: the Mixamo pistol draw's end, for a clip with no ready pose)
#   * at the reference the gun is where the viewmodel holds it at rest (Weapons vm + holds look: shift, tilt), so a key
#     is that frame's change: p = the grip's move in the eye's space (body metres shrunk to the viewmodel's size, times
#     posk), r = the gun's turn as an XYZ euler less the rest's (as Viewmodel.sample adds them; nearest to the last key)
#   * the eye: the head joint, turned with the head (its bone's x right, y forward, z up)
#   * --hand L: the clip holds it in the LEFT hand (Mixamo's one-hand examine holds a bow there): the whole body is
#     mirrored across x first, so it reads as the right hand
#   * --blend a,b: the window doesn't start or end at the ready (a gun raised to the face): the clip eases from rest into
#     the window's first frame over a s and back out over b s. without it the window's ends are taken as rest
#   * keys every --every source frames, linear between (the source is 30 fps); the first and last are smooth
#   * --skin id: the weapon's rest with that skin's own place in the hand (holds.json <wid>.skins.<id>: shift, tilt,
#     scale), so a skin's own clip (gun-models, 10 Dec 2026: the karambit's attacks) starts and ends where it is held
#   * --eyefix t: the eye stays where the head was at t (its place and its turn) for the whole clip, instead of riding
#     the head: an attack, where your camera holds still on the target while your body twists through the strike
#   * --zk k: the grip's travel toward and away from the eye, of posk's (a punch drives the fist half a metre ahead, and
#     a knife that far off shrinks to nothing on the screen; across and up and down stay posk)
#   * --xk k: the grip's travel across, of posk's; --away kx,ky: the fist pushed off the lens by kx of its travel across
#     and ky of its rise (11 Dec 2026, the knife feel critic: a fist swung across or raised at rest depth swelled to fill
#     the screen); --bump / --rbump: see BUMPS below
#   * --yk k: the grip's travel up and down, of posk's; --up m / --toward m: soft ceilings (metres) on how far it rises
#     above its rest and comes toward the eye. (10 Dec 2026, the karambit: your forearm runs from the wrist to an elbow
#     fixed low in camera space, so a fist raised to head height drags the whole forearm across the view)
import sys, math, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mocap_lib as L
from holds_lib import read_vm

args = sys.argv[1:]
src, name = args[0], args[1]
def opt(k, d):
    return args[args.index(k) + 1] if k in args else d
wid = opt('--wid', 'ar')
wa, we = [float(x) for x in opt('--win', '0,1').split(',')]
dur = float(opt('--dur', '1'))
posk = float(opt('--posk', '0.6'))
rotk = float(opt('--rotk', '1'))
every = int(opt('--every', '2'))
blend = [float(x) for x in opt('--blend', '0,0').split(',')]
left = opt('--hand', 'R').upper() == 'L'
MIR = np.diag([-1.0, 1.0, 1.0])

def body(path, mirror):
    d, pos, rot = L.load(path)
    if mirror:  # mirror across x: positions flip x, turns become M R M (still turns), left and right swap
        pos = {k: v * np.array([-1.0, 1.0, 1.0]) for k, v in pos.items()}
        rot = {k: np.einsum('ij,njk,kl->nil', MIR, v, MIR) for k, v in rot.items()}
        sw = lambda k: k.replace('Left', '#').replace('Right', 'Left').replace('#', 'Right')
        pos = {sw(k): v for k, v in pos.items()}; rot = {sw(k): v for k, v in rot.items()}
    return d, pos, rot

def frames(pos, rot):
    """per frame: the grip point, the fist's turn, the eye point and the eye's camera axes (x right, y up, z back)"""
    H = rot['RightHand']
    g = pos['RightHand'] + 0.085 * H[:, :, 1]  # the fist's middle (mocap_lib.grip_frames)
    Hd = rot['Head']
    eye = pos['Head'] + 0.08 * Hd[:, :, 1] + 0.07 * Hd[:, :, 2]
    Rc = np.stack([Hd[:, :, 0], Hd[:, :, 2], -Hd[:, :, 1]], axis=-1)
    if '--eyelevel' in args:  # (11 Dec 2026, the knife feel pass: rigs whose head bone rolls its own way, Quaternius and
        # Kevin) the eye's axes from the body instead: right = the shoulder line made level, up = the world's up, looking
        # straight ahead; the eye a little above and ahead of the head joint
        x = pos['RightArm'] - pos['LeftArm']; x[:, 1] = 0; x /= np.linalg.norm(x, axis=1)[:, None]
        y = np.zeros_like(x); y[:, 1] = 1
        z = np.cross(x, y)
        Rc = np.stack([x, y, z], axis=-1)
        eye = pos['Head'] + 0.08 * y - 0.08 * z
    return g, H, eye, Rc

d, pos, rot = body(src, left)
fps = d['fps']; n = len(d['frames'])
g, H, eye, Rc = frames(pos, rot)
if '--eyefix' in args:
    jf = min(n - 1, int(round(float(opt('--eyefix', '0')) * fps)))
    eye = np.repeat(eye[jf:jf + 1], n, axis=0); Rc = np.repeat(Rc[jf:jf + 1], n, axis=0)

holds = json.load(open(os.path.join(HERE, 'holds.json'), encoding='utf-8'))
row = holds.get(wid, {})
look = row.get('looks', {}).get(row.get('use', ''), row)
if '--skin' in args: look = dict(look, **row.get('skins', {}).get(opt('--skin', ''), {}))
p_vm, r_vm, s_vm = read_vm()[wid]
shrink = s_vm * holds.get('_size', 1) * look.get('scale', 1)
p_rest = np.array(p_vm) + np.array(look.get('shift', [0, 0, 0]))
r_rest = np.array(r_vm) + np.radians(look.get('tilt', [0, 0, 0]))

def euler_xyz(R):
    b = math.asin(max(-1, min(1, R[0][2])))
    a = math.atan2(-R[1][2], R[2][2])
    c = math.atan2(-R[0][1], R[0][0])
    return np.array([a, b, c])
def from_xyz(e):
    a, b, c = e
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return X @ Y @ Z
def rquat(R):
    w = math.sqrt(max(0, 1 + R[0][0] + R[1][1] + R[2][2])) / 2
    x = math.copysign(math.sqrt(max(0, 1 + R[0][0] - R[1][1] - R[2][2])) / 2, R[2][1] - R[1][2])
    y = math.copysign(math.sqrt(max(0, 1 - R[0][0] + R[1][1] - R[2][2])) / 2, R[0][2] - R[2][0])
    z = math.copysign(math.sqrt(max(0, 1 - R[0][0] - R[1][1] + R[2][2])) / 2, R[1][0] - R[0][1])
    return np.array([w, x, y, z])
def qmat(q):
    w, x, y, z = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def nearest(e, prev):
    alt = np.array([e[0] + math.pi, math.pi - e[1], e[2] + math.pi])
    best = None
    for cand in (e, alt):
        c = cand + 2 * math.pi * np.round((prev - cand) / (2 * math.pi))
        if best is None or np.sum((c - prev) ** 2) < np.sum((best - prev) ** 2): best = c
    return best

# the reference: the gun at the ready. O = the gun's turn in the fist; pc_ref = the grip in the eye's space there
R_rest = from_xyz(r_rest)
if '--grip' in args:
    gpath, gt = opt('--grip', '').rsplit('@', 1)
    _, gpos, grot = body(gpath, False)
    gg, gH, geye, gRc = frames(gpos, grot)
    j = min(len(gg) - 1, int(round(float(gt) * fps)))
else:
    gg, gH, geye, gRc = g, H, eye, Rc
    j = int(round(float(opt('--ref', str(wa))) * fps))
O = gH[j].T @ gRc[j] @ R_rest
pc_ref = gRc[j].T @ (gg[j] - geye[j]) * shrink
if '--rotref' in args:  # (the gun's turn in the fist from this clip's own frame instead: a clip whose fist holds
    # something else, the bow of the one-hand examine. the gun is square to the eye there and turns with the fist after)
    jr = int(round(float(opt('--rotref', '0')) * fps))
    O = H[jr].T @ Rc[jr] @ R_rest

ia, ie = int(round(wa * fps)), min(n - 1, int(round(we * fps)))
if '--warp' in args:
    pairs = [tuple(float(x) for x in s.split(':')) for s in opt('--warp', '').split(',')]
else:
    pairs = [(wa, blend[0]), (we, dur - blend[1])]
times = np.arange(n) / fps
tw = L.warp(times, pairs)

# --bump t0,t1,dx,dy,dz (any number): a smooth offset over clip time t0..t1, sin^2 shaped, on top of the mocap (the
# procedural layer: the hand dropping out of the bottom after a slash and coming back up into rest, a strike's path
# lifted to the crosshair's height, a wind-up carried out of the frame's top right). the motion stays the clip's
BUMPS = [[float(v) for v in args[k + 1].split(',')] for k, a in enumerate(args) if a == '--bump']
def bump(t):
    o = np.zeros(3)
    for t0, t1, bx, by, bz in BUMPS:
        if t0 < t < t1: o += np.array([bx, by, bz]) * math.sin(math.pi * (t - t0) / (t1 - t0)) ** 2
    return o
# --rbump t0,t1,rx,ry,rz (any number): the same for the turn, a roll about the camera's own axes (rx,ry,rz radians, an
# axis-angle) laid on the mocap's turn: the karambit's hook rolled to face you through the cut (11 Dec 2026, the knife
# feel critic: the back of the fist hid the curved blade, so the slashes read as punches; picked by eye in Studio
# from seven rolls at the strike's middle frame)
RBUMPS = [[float(v) for v in args[k + 1].split(',')] for k, a in enumerate(args) if a == '--rbump']
def rbump(R, t):
    w = np.zeros(3)
    for t0, t1, rx, ry, rz in RBUMPS:
        if t0 < t < t1: w += np.array([rx, ry, rz]) * math.sin(math.pi * (t - t0) / (t1 - t0)) ** 2
    th = float(np.linalg.norm(w))
    if th < 1e-9: return R
    w = w / th
    K = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]])
    return (np.eye(3) + math.sin(th) * K + (1 - math.cos(th)) * K @ K) @ R

keys = []
prev = r_rest.copy()
if blend[0] > 0: keys.append({'t': 0, 'p': [0, 0, 0], 'r': [0, 0, 0], 'e': 'smooth'})
idx = list(range(ia, ie + 1, every))
if idx[-1] != ie: idx.append(ie)
near = 0.0
turnk = float(opt('--turnk', '1'))
devk = float(opt('--devk', '1'))
Rv0 = None
wPrev = None
for i in idx:
    dp = posk * (Rc[i].T @ (g[i] - eye[i]) * shrink - pc_ref) * np.array([float(opt('--xk', '1')), float(opt('--yk', '1')), float(opt('--zk', '1'))])
    if '--up' in args and dp[1] > 0: u = float(opt('--up', '1')); dp[1] = u * math.tanh(dp[1] / u)
    if '--toward' in args and dp[2] > 0: u = float(opt('--toward', '1')); dp[2] = u * math.tanh(dp[2] / u)
    if '--away' in args:  # (the fist held off the lens as it crosses or rises: your camera sits right behind the fist)
        ax, ay = [float(v) for v in opt('--away', '0,0').split(',')]
        dp[2] -= ax * abs(dp[0]) + ay * max(0.0, dp[1])
    dp = dp + bump(float(tw[i]))
    pc = p_rest + dp
    near = max(near, -pc[2])
    pc[2] = min(pc[2], -0.18)  # (never into the camera)
    Rv = Rc[i].T @ H[i] @ O
    if turnk != 1:  # (--turnk: the turn since the window's first frame, scaled along its own axis; real mocap, toned down)
        if Rv0 is None: Rv0 = Rv
        D = Rv @ Rv0.T
        ca = max(-1.0, min(1.0, (np.trace(D) - 1) / 2)); th = math.acos(ca)
        if th > 1e-6:
            w = np.array([D[2, 1] - D[1, 2], D[0, 2] - D[2, 0], D[1, 0] - D[0, 1]])
            w = w / max(1e-9, np.linalg.norm(w))
            if wPrev is not None and np.dot(w, wPrev) < 0:  # (past half a turn the axis flips: keep it going the same way)
                w, th = -w, 2 * math.pi - th
            wPrev = w
            K = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]])
            a = th * turnk
            Rv = (np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K) @ Rv0
    if devk != 1:  # (--devk: how far the gun is turned from where it rests, scaled along that turn's own axis: a draw
        # toned down. real mocap, less of it)
        D = Rv @ R_rest.T
        th = math.acos(max(-1.0, min(1.0, (np.trace(D) - 1) / 2)))
        if th > 1e-6:
            w = np.array([D[2, 1] - D[1, 2], D[0, 2] - D[2, 0], D[1, 0] - D[0, 1]]); w = w / max(1e-9, np.linalg.norm(w))
            K = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]])
            a = th * devk
            Rv = (np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K) @ R_rest
    Rv = rbump(Rv, float(tw[i]))
    e = nearest(euler_xyz(Rv), prev); prev = e
    dr = (e - r_rest) * rotk
    first, last = i == idx[0], i == idx[-1]
    keys.append({'t': round(float(tw[i]), 4), 'p': [round(float(x), 3) for x in pc - p_rest], 'r': [round(float(x), 3) for x in dr],
                 'e': 'smooth' if (first or last) else 'linear'})
if blend[1] > 0:
    if BUMPS or RBUMPS:  # (a bump reaching into the blend back to rest: keys every 1/30 s along it, the turn slerped, eased)
        k0 = keys[-1]; t0 = k0['t']
        q0 = rquat(from_xyz(r_rest + np.array(k0['r']) / rotk)); q1 = rquat(R_rest)
        if np.dot(q0, q1) < 0: q1 = -q1
        n_in = int((dur - t0) * 30)
        for m in range(1, n_in):
            t = t0 + (dur - t0) * m / n_in
            u = m / n_in; e = u * u * (3 - 2 * u)
            q = q0 + (q1 - q0) * e
            ee = nearest(euler_xyz(rbump(qmat(q), t)), prev); prev = ee
            pp = np.array(k0['p']) * (1 - e) + bump(t)
            keys.append({'t': round(t, 4), 'p': [round(float(x), 3) for x in pp], 'r': [round(float(x), 3) for x in (ee - r_rest) * rotk],
                         'e': 'linear'})
    keys.append({'t': dur, 'p': [0, 0, 0], 'r': [0, 0, 0], 'e': 'smooth'})
else:  # (the window ends at the ready: snap its last key to rest so the clip ends exactly where the gun sits)
    keys[-1]['p'] = [0, 0, 0]; keys[-1]['r'] = [0, 0, 0]; keys[-1]['t'] = dur
if blend[0] == 0:
    keys[0]['p'] = [0, 0, 0] if not keys[0]['p'] else keys[0]['p']
events = []
for k in [a for a in args if a.startswith('--event')]:
    t, nm = args[args.index(k) + 1].split(',')
    events.append([float(t), nm])

clip = {'dur': dur, 'keys': keys, 'events': events, 'src': d['src'], 'win': [wa, we], 'wid': wid}
if '--slerp' in args: clip['slerp'] = [round(float(x), 5) for x in r_rest]
big = max(abs(x) for kk in keys for x in kk['r'])
print('%s: %d keys over %.2f s from %s %.2f-%.2f s%s; biggest turn %.0f deg, nearest the eye %.2f m' % (
    name, len(keys), dur, d['src'], wa, we, ' (left hand, mirrored)' if left else '', math.degrees(big), near))
if '--json' in args:
    path = opt('--json', '')
    old = json.load(open(path)) if os.path.exists(path) else {}
    old[name] = clip; json.dump(old, open(path, 'w'), indent=1)
if '--mjs' in args:  # the anims.mjs row (K(t, p, r, ease))
    fmt = lambda v: '[%s]' % ', '.join('%g' % x for x in v)
    lines = ['  %s: { %skeys: [' % (name, ('slerp: %s, ' % fmt(clip['slerp'])) if 'slerp' in clip else '')]
    for kk in keys: lines.append('    K(%g, %s, %s, %r),' % (kk['t'], fmt(kk['p']), fmt(kk['r']), kk['e']))
    lines.append('  ], events: [%s] },' % ', '.join('[%g, %r]' % (t, nm) for t, nm in events))
    open(opt('--mjs', ''), 'w', encoding='utf-8').write('\n'.join(lines).replace("'", "'") + '\n')
