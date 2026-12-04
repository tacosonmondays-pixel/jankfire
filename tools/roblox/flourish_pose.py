# hand-and-weapon flourish clips for any held weapon (gun-models, 4 Dec 2026): the karambit's method (flourish_hand.py,
# the owner: "karambit looks really good!") for the pistol inspect, the knives' class inspect and the butterfly knife's
# hand under its balisong flips. Timing and angles from reference footage studied frame by frame in the browser pane
# (screenshots only), 4 Dec:
#   * CS2 pistol inspect: up to the centre-right with the barrel turned left and a little up, side-on to you (the back of
#     the hand showing), held with a slow drift; the forearm rolls about the barrel to show the other side, still pointing
#     left; rolls back; down. The barrel never points at you, the forearm stays on the right
#   * CS2 classic knife inspect: the wrist brings the knife up to upright, blade up, one face to you, a slow drift; the
#     forearm rolls to show the other face, leaning right; rolls back; down
#   * CS2 butterfly knife: the hand comes up high, palm turned to you, while the knife flips; real flippers alternate the
#     forearm's roll with each whip of a handle (the balisong's own whips: GunParts BAL_OPEN / BAL_INSPECT)
# A key: t; a target for the weapon's long axis in camera space (fwd: its -z, the barrel / blade) and which way its +x
# side points (side), or None (rest); roll (rad, about the long axis after that); flick / froll (rad: about the knuckle
# line / the forearm, the karambit's terms); bob (camera metres). Everything turns about the wrist.
#   py flourish_pose.py <out.luau> <out.mjs>
import sys, os, math, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from holds_lib import read_vm

def from_xyz(e):
    a, b, c = e
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return X @ Y @ Z
def euler_xyz(R):
    b = math.asin(max(-1, min(1, R[0][2])))
    return np.array([math.atan2(-R[1][2], R[2][2]), b, math.atan2(-R[0][1], R[0][0])])
def nearest(e, prev):
    alt = np.array([e[0] + math.pi, math.pi - e[1], e[2] + math.pi])
    best = None
    for cand in (e, alt):
        c = cand + 2 * math.pi * np.round((prev - cand) / (2 * math.pi))
        if best is None or np.sum((c - prev) ** 2) < np.sum((best - prev) ** 2): best = c
    return best
def rot(axis, a):
    w = np.array(axis, float); w /= np.linalg.norm(w)
    K = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]])
    return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
def unit(v): v = np.array(v, float); return v / np.linalg.norm(v)

holds = json.load(open(os.path.join(HERE, 'holds.json'), encoding='utf-8'))
VM = read_vm()
def rest(wid, skin=None):
    row = holds.get(wid, {})
    look = row.get('looks', {}).get(row.get('use', ''), row)
    if skin: look = dict(look, **row.get('skins', {}).get(skin, {}))
    p_vm, r_vm, s_vm = VM[wid]
    P0 = np.array(p_vm) + np.array(look.get('shift', [0, 0, 0]))
    r0 = np.array(r_vm) + np.radians(look.get('tilt', [0, 0, 0]))
    R0 = from_xyz(r0)
    k = s_vm * holds.get('_size', 1) * look.get('scale', 1)  # (file metres -> viewmodel metres)
    hand = np.array((look.get('R') or row.get('R') or {}).get('at', [0, 0, 0]), float)
    return P0, r0, R0, k, hand

F_ARM = unit([0.35, -0.55, 0.75])  # the forearm from the fist back toward the elbow (camera: right, down, back)
def keys_of(wid, moves, skin=None, pivot=None):
    P0, r0, R0, k, hand = rest(wid, skin)
    W = P0 + R0 @ (hand * k) + 0.07 * F_ARM
    if pivot is not None:  # (a share of the way from the wrist to the weapon's middle: a big roll about the long axis
        # pivots at the wrist would swing a gun that sits above the fist right down out of view)
        W = W + (P0 - W) * pivot
    X = R0 @ np.array([1.0, 0, 0]); X = X - F_ARM * np.dot(X, F_ARM); X /= np.linalg.norm(X)
    out, prev = [], r0.copy()
    for i, m in enumerate(moves):
        if m.get('fwd') is not None:
            z = -unit(m['fwd'])
            x = unit(m['side']); x = unit(x - z * np.dot(x, z))
            y = np.cross(z, x)
            Rt = np.stack([x, y, z], axis=-1)
            Rt = rot(unit(m['fwd']), m.get('roll', 0.0)) @ Rt
            D = Rt @ R0.T
        else:
            D = np.eye(3)
        D = rot(-F_ARM, m.get('froll', 0.0)) @ rot(X, m.get('flick', 0.0)) @ D
        R = D @ R0
        P = W + D @ (P0 - W) + np.array(m.get('bob', (0, 0, 0)))
        e = nearest(euler_xyz(R), prev); prev = e
        out.append({'t': m['t'], 'p': [round(float(v), 4) for v in P - P0], 'r': [round(float(v), 4) for v in e - r0], 'e': 'smooth'})
    out[0]['p'] = out[0]['p'] if moves[0].get('keep') else [0, 0, 0]; out[0]['r'] = out[0]['r'] if moves[0].get('keep') else [0, 0, 0]
    out[-1]['p'] = [0, 0, 0]; out[-1]['r'] = [0, 0, 0]
    return out, r0, R0

L = math.pi
# -- the pistol: barrel left and a little up, its left side to you (+x away), then rolled about the barrel to the other
A_FWD, A_SIDE = unit([-0.85, 0.4, -0.3]), [0, 0, -1]
PISTOL = [
    {'t': 0},
    {'t': 0.3, 'fwd': A_FWD, 'side': A_SIDE, 'roll': -0.15, 'bob': (-0.02, 0.04, -0.05)},
    {'t': 0.75, 'fwd': unit([-0.88, 0.36, -0.3]), 'side': A_SIDE, 'roll': -0.05, 'bob': (-0.025, 0.045, -0.05)},
    {'t': 1.05, 'fwd': unit([-0.9, 0.33, -0.28]), 'side': A_SIDE, 'roll': 1.4, 'bob': (-0.025, 0.06, -0.05)},
    {'t': 1.3, 'fwd': unit([-0.9, 0.25, -0.3]), 'side': A_SIDE, 'roll': 2.75, 'bob': (-0.025, 0.07, -0.05)},
    {'t': 1.85, 'fwd': unit([-0.88, 0.22, -0.35]), 'side': A_SIDE, 'roll': 2.85, 'bob': (-0.022, 0.068, -0.05)},
    {'t': 2.1, 'fwd': unit([-0.88, 0.32, -0.3]), 'side': A_SIDE, 'roll': 1.3, 'bob': (-0.02, 0.055, -0.05)},
    {'t': 2.3, 'fwd': A_FWD, 'side': A_SIDE, 'roll': 0.0, 'bob': (-0.015, 0.035, -0.04)},
    {'t': 2.65},
]
# -- the knife (every knife skin with no inspect of its own): it rests nearly upright already, its -x face to you; up
# straighter toward the middle, that face held, rolled to the other face, leaning right, back
KNIFE = [
    {'t': 0},
    {'t': 0.28, 'fwd': unit([-0.12, 0.98, 0.1]), 'side': [0, 0, -1], 'roll': 0.25, 'bob': (-0.02, 0.04, 0.0)},
    {'t': 0.85, 'fwd': unit([-0.1, 0.98, 0.12]), 'side': [0, 0, -1], 'roll': 0.4, 'bob': (-0.022, 0.042, 0.0)},
    {'t': 1.05, 'fwd': unit([0.05, 0.98, 0.1]), 'side': [0, 0, -1], 'roll': -1.2, 'bob': (-0.018, 0.04, 0.0)},
    {'t': 1.25, 'fwd': unit([0.22, 0.95, 0.1]), 'side': [0, 0, -1], 'roll': -2.6, 'bob': (-0.012, 0.038, 0.0)},
    {'t': 1.8, 'fwd': unit([0.25, 0.94, 0.12]), 'side': [0, 0, -1], 'roll': -2.75, 'bob': (-0.012, 0.038, 0.0)},
    {'t': 2.0, 'fwd': unit([0.05, 0.98, 0.1]), 'side': [0, 0, -1], 'roll': -1.2, 'bob': (-0.018, 0.04, 0.0)},
    {'t': 2.15, 'fwd': unit([-0.1, 0.98, 0.1]), 'side': [0, 0, -1], 'roll': 0.3, 'bob': (-0.015, 0.03, 0.0)},
    {'t': 2.45},
]
# -- the butterfly knife. Round 1 (4 Dec): CS2 and a real trainer's footage. Round 2 (4 Dec, the owner: "Can you
# reference the Rivals one?"): re-timed to the FEEL and framing of Rivals' own balisong (its block hands are like ours),
# studied frame by frame in the browser pane (watch only): its own rest (holds.json knife.skins.knife_butterfly: bigger,
# low on the right, the blade angled up-left toward the middle); big, slow-ish fans low on the right (about 0.15-0.25 s a
# whip), the hand rising to the centre-right between them to SHOW the knife upright, held still with a slow turn; the
# closed knife shown handles-up; a short pullout (about 0.9 s) with one held-up beat before the drop to rest. Our own
# sequence, timed to GunParts' BAL_OPEN / BAL_INSPECT / BAL_KILL (see there). Per whip of a handle, as before: the wrist
# cocks the other way, flicks as the handle is let go, the forearm rolls, the catch dips
S_FACE = [0, 0, -1]                    # its -x face to you (the knife's)
UP = unit([-0.3, 0.92, -0.25])         # the show: upright, a little left
MID = unit([-0.62, 0.68, -0.32])       # between rest and the show (the fans)
DOWN = unit([0.18, -0.93, -0.3])       # (handles-up: unused since Play showed the forearm crossing the view)
CLOSED = unit([-0.22, 0.94, -0.26])    # the closed knife shown upright, its pivot end up
LEFT = unit([-0.95, 0.12, -0.3])       # the turn's way between up and down (the slerp's path)
SHOW = (-0.11, 0.18, 0.0)              # the centre-right, camera metres from rest
def bwhip(t0, t1, sgn, base, at, aim=None, amp=0.55, roll=0.0):
    """one whip from t0 to t1: wind-up, throw with the roll, catch. sgn: which way the handle goes over; at: the bob
    (camera metres) it's thrown at; aim: the knife's long axis meanwhile (None: its rest)"""
    x, y, z = at
    k = (lambda d: dict(d, fwd=aim, side=S_FACE, roll=roll)) if aim is not None else (lambda d: d)
    return [k({'t': t0 + 0.01, 'froll': base - 0.12 * sgn, 'flick': 0.14, 'bob': (x, y - 0.008, z)}),
            k({'t': (t0 + t1) / 2, 'froll': base + amp * sgn, 'flick': -0.28, 'bob': (x, y + 0.012, z)}),
            k({'t': t1 + 0.025, 'froll': base + 0.1 * sgn, 'flick': 0.09, 'bob': (x, y - 0.01, z)})]
def held(t, aim, at, roll=0.0, froll=0.0, flick=0.0):
    return {'t': t, 'fwd': aim, 'side': S_FACE, 'roll': roll, 'froll': froll, 'flick': flick, 'bob': at}
# the draw, 0.95 s (BAL_OPEN from 0.10: open 0.10-0.28, bite in 0.32-0.44, latch 0.47; fan over 0.60-0.72, back
# 0.75-0.87, latch 0.90): up from below into two fans, one held-up beat, a fan on the way down, rest
BFLY_DRAW = ([{'t': 0, 'flick': 0.5, 'bob': (0.03, -0.2, 0.02), 'keep': True},
              held(0.09, MID, (-0.02, -0.01, 0), froll=0.35)]
             + bwhip(0.10, 0.28, 1, 0.4, (-0.05, 0.07, 0), MID, 0.7)
             + bwhip(0.32, 0.44, -1, 0.25, (-0.05, 0.14, 0), UP, 0.55)
             # (the framing critic: the held-up beat sat on the crosshair; 0.08 of the screen further right)
             + [held(0.50, UP, (-0.06, 0.165, 0), roll=0.15), held(0.58, UP, (-0.06, 0.167, 0), roll=0.3)]
             + bwhip(0.60, 0.72, 1, 0.3, (-0.06, 0.08, 0), MID, 0.6)
             + bwhip(0.75, 0.87, -1, 0.15, (-0.02, 0.025, 0), None, 0.45)
             + [{'t': 0.95}])
# the inspect, 3.4 s (BAL_INSPECT: unlatch 0.06; fans 0.08-0.24 over, 0.28-0.44 fold, 0.48-0.64 out, 0.68-0.84 in;
# latch 0.88; SHOW open 0.9-1.6; unlatch 1.62, fans 1.62-1.78 over, 1.82-1.98 fold; SHOW closed handles-up 2.0-2.6;
# fans 2.62-2.78 out, 2.82-2.98 in; latch 3.02; down by 3.4)
BFLY_INSPECT = ([{'t': 0}]
                + bwhip(0.08, 0.24, 1, 0.35, (-0.03, 0.05, 0), MID, 0.75)
                + bwhip(0.28, 0.44, -1, 0.3, (-0.05, 0.03, 0), MID, 0.75)
                + bwhip(0.48, 0.64, 1, 0.3, (-0.06, 0.06, 0), MID, 0.7)
                + bwhip(0.68, 0.84, -1, 0.25, (-0.09, 0.15, 0), UP, 0.55)
                # (the framing critic: the open show 1.35x closer, nearer the middle, its face to you, to sell the skin)
                + [held(0.95, UP, (-0.13, 0.17, 0.1), roll=0.1), held(1.25, UP, (-0.133, 0.175, 0.105), roll=-0.15),
                   held(1.55, UP, (-0.135, 0.178, 0.105), roll=-0.4)]
                + bwhip(1.62, 1.78, 1, 0.3, (-0.08, 0.13, 0), MID, 0.7, roll=-0.3)
                + bwhip(1.82, 1.98, -1, 0.2, (-0.1, 0.17, 0), MID, 0.5)
                # (Play, round 2: handles-up (DOWN) turned the wrist 140 degrees and the avatar's forearm swung across
                # the screen; the closed knife is shown upright instead, rolled slowly to show both faces)
                # (further back and lower, the arm kept low right)
                + [held(2.12, CLOSED, (-0.07, 0.13, -0.04), roll=0.5), held(2.4, CLOSED, (-0.072, 0.135, -0.04), roll=-0.2),
                   held(2.58, CLOSED, (-0.07, 0.13, -0.04), roll=-0.55)]
                + bwhip(2.62, 2.78, 1, 0.25, (-0.09, 0.16, 0), MID, 0.6)
                + bwhip(2.82, 2.98, -1, 0.3, (-0.06, 0.1, 0), MID, 0.6)
                + [held(3.08, MID, (-0.03, 0.04, 0), flick=0.08), {'t': 3.2, 'flick': -0.05, 'bob': (0, -0.012, 0)},
                   {'t': 3.3, 'flick': 0.015, 'bob': (0, 0.003, 0)}, {'t': 3.4}])
# the kill, 0.62 s (BAL_KILL: fans 0.08-0.22 over, 0.26-0.40 back, latch 0.49): lifted toward the show and back
BFLY_KILL = ([{'t': 0}] + bwhip(0.08, 0.22, 1, 0.3, (-0.04, 0.07, 0), MID, 0.65)
             + bwhip(0.26, 0.40, -1, 0.25, (-0.05, 0.08, 0), MID, 0.6)
             + [{'t': 0.5, 'flick': 0.1, 'bob': (0, -0.01, 0)}, {'t': 0.62}])
# idle (BAL_KILL's fan, every so often holding it): the same fan kept low and small, no lift
BFLY_IDLE = ([{'t': 0}] + bwhip(0.08, 0.22, 1, 0.2, (-0.01, 0.02, 0), None, 0.5)
             + bwhip(0.26, 0.40, -1, 0.15, (-0.01, 0.02, 0), None, 0.45)
             + [{'t': 0.5, 'flick': 0.06, 'bob': (0, -0.006, 0)}, {'t': 0.62}])

PIVOT = {'inspect_pistol': 0.7}
SKIN = {'fl_butterfly_draw': 'knife_butterfly', 'fl_butterfly_inspect': 'knife_butterfly', 'fl_butterfly_kill': 'knife_butterfly',
        'fl_butterfly_idle': 'knife_butterfly'}
CLIPS = [('inspect_pistol', 'pistol', PISTOL), ('inspect_knife', 'knife', KNIFE),
         ('fl_butterfly_draw', 'knife', BFLY_DRAW), ('fl_butterfly_inspect', 'knife', BFLY_INSPECT),
         ('fl_butterfly_kill', 'knife', BFLY_KILL), ('fl_butterfly_idle', 'knife', BFLY_IDLE)]

def js(x):
    x = round(float(x), 5)
    if x == 0: return '0'
    s = repr(x); return s[:-2] if s.endswith('.0') else s
if __name__ == '__main__':
    lu, mj, report = [], ['  // ---- (gun-models, 4 Dec 2026) reference-timed hand-and-weapon flourishes: tools/roblox/flourish_pose.py'], {}
    for name, wid, moves in CLIPS:
        ks, r0, R0 = keys_of(wid, moves, SKIN.get(name), PIVOT.get(name))
        sl = ', '.join(js(x) for x in r0)
        lu += ['\t%s = {' % name, '\t\tslerp = { %s },' % sl, '\t\tdur = %s,' % js(ks[-1]['t']), '\t\tkeys = {']
        for kk in ks:
            lu.append('\t\t\t{ t = %s, p = { %s }, r = { %s }, e = "%s" },' % (js(kk['t']), ', '.join(js(x) for x in kk['p']), ', '.join(js(x) for x in kk['r']), kk['e']))
        lu += ['\t\t},', '\t\tevents = {  },', '\t},']
        mj.append('  %s: { slerp: [%s], keys: [' % (name, sl))
        for kk in ks:
            mj.append("    K(%s, [%s], [%s], '%s')," % (js(kk['t']), ', '.join(js(x) for x in kk['p']), ', '.join(js(x) for x in kk['r']), kk['e']))
        mj.append('  ] },')
        # the pass checks (main, 3 Dec, the pistol): never end-on (|long axis . camera z| over the held keys), both sides
        # shown (the +x side's camera z changes sign), the grip never left of the middle
        endon, side, xs, big = [], [], [], 0
        P0 = rest(wid, SKIN.get(name))[0]
        for kk in ks[1:-1]:
            R = from_xyz(r0 + np.array(kk['r']))
            endon.append(abs((R @ [0, 0, -1])[2])); side.append((R @ [1, 0, 0])[2]); xs.append(P0[0] + kk['p'][0])
            big = max(big, math.degrees(math.acos(max(-1, min(1, (np.trace(R.T @ R0) - 1) / 2)))))
        ys = [P0[1] + kk['p'][1] for kk in ks]; zs = [P0[2] + kk['p'][2] for kk in ks]
        print('%s (%s): %d keys, %.2f s, biggest turn %.0f deg | end-on max %.2f, side %+.2f..%+.2f, grip x min %.3f, y %.3f..%.3f, z %.3f..%.3f' % (
            name, wid, len(ks), ks[-1]['t'], big, max(endon), min(side), max(side), min(xs), min(ys), max(ys), min(zs), max(zs)))
    open(sys.argv[1], 'w', encoding='utf-8', newline='').write('\n'.join(lu) + '\n')
    open(sys.argv[2], 'w', encoding='utf-8', newline='').write('\n'.join(mj) + '\n')
