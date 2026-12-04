# the hand and forearm under a weapon flourish (gun-models, 4 Dec 2026). The owner, on the karambit's spins: "can
# your hand move with the karambit to match it? ... otherwise its just static looking". GunParts turns the knife round
# its ring (shared/Flourish.luau); these Anims clips move the whole viewmodel with it (your own Roblox hand rides the
# model), timed against the knife's keys.
#
# Not invented poses: the timing and the angles come from reference footage studied frame by frame (4 Dec): a real
# karambit trainer spun round the index finger (a flipping tutorial, the front spin at full speed) and the CS2 karambit
# draw / inspect. What a spin does there, and what each key below stands for:
#   wind-up   the wrist dips the other way and the arm drops a little (about 0.05 s before the knife goes)
#   throw     the wrist flicks with the spin and the forearm rolls palm-up (about 90 degrees in the footage; our hand
#             has no fingers to open, so the roll carries it, toned down to keep the knife in view), the arm lifts
#   catch     the roll comes back and the wrist overshoots a little the other way as the fist closes on the handle,
#             a small dip (recoil)
#   settle    back to rest
# The CS2 draw adds: the arm comes up high with the hand turned while the knife whips round, then drops to rest. Its
# inspect: the hand comes up toward the middle and the forearm rolls to show the blade, held, then back.
#
# Each key: t (s from the move's start, its delay included), flick (rad about the knuckle line: the ring's own axis,
# the spin's sign: negative throws), roll (rad about the forearm), bob (camera metres). The turn pivots at the wrist.
# Out: Anims rows (slerp: whole turns) for shared/Anims.luau and tools/roblox/anims.mjs.
#   py flourish_hand.py <out.luau> <out.mjs>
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

# the karambit's rest in first person (Weapons vm + holds.json knife skin knife_karambit look)
holds = json.load(open(os.path.join(HERE, 'holds.json'), encoding='utf-8'))
look = holds['knife']['skins']['knife_karambit']
p_vm, r_vm, s_vm = read_vm()['knife']
P0 = np.array(p_vm) + np.array(look['shift'])
r0 = np.array(r_vm) + np.radians(look['tilt'])
R0 = from_xyz(r0)
# the knuckle line = the ring's axis (the model's x), the forearm from the fist back toward the elbow (camera: right,
# down, back), the wrist a little way along it
X = R0 @ np.array([1.0, 0, 0])
F = np.array([0.35, -0.55, 0.75]); F /= np.linalg.norm(F)
X = X - F * np.dot(X, F); X /= np.linalg.norm(X)
W = P0 + 0.07 * F

# moves: (t, flick, roll, (bx, by, bz)). spins line up with Flourish.SKIN.knife_karambit's keys
def spin(t0, d, sgn=1.0, k=1.0):
    """one turn of the knife starting at t0 lasting d: wind-up, throw, catch (sgn -1: a reverse spin)"""
    return [(t0 + 0.02, 0.15 * sgn * k, 0.0, (0, -0.006 * k, 0)),
            (t0 + d * 0.45, -0.35 * sgn * k, 0.45 * sgn * k, (0, 0.012 * k, 0)),
            (t0 + d * 0.9, 0.08 * sgn * k, 0.05 * sgn * k, (0, -0.005 * k, 0))]
REST = (0.0, 0.0, (0, 0, 0))
MOVES = {
    # the draw: delay 0.1, two turns to 0.46, a catch at 0.58. comes up from below (draw_knife's start), high with the
    # hand turned through the spins (the CS2 draw lifts the hand about a third of the screen), drops to rest with a settle
    'fl_karambit_draw': [(0, 0.5, 0.0, (0.01, -0.16, 0.02))] + [
        (0.12, -0.3, 0.4, (0.0, 0.07, 0)), (0.24, 0.1, 0.1, (0.0, 0.06, 0)),
        (0.33, -0.3, 0.45, (-0.005, 0.075, 0)), (0.47, 0.08, 0.0, (0, -0.01, 0)),
        (0.58, -0.02, 0.0, (0, 0.003, 0)), (0.68,) + REST],
    # the inspect: two spins forward (0-0.5), one back (0.62-1.0), the flip into the other grip (1.12-1.44) held up
    # toward the middle with the blade rolled to show (to 1.8), back (to 2.0), settle (2.24)
    'fl_karambit_inspect': [(0,) + REST] + spin(0.0, 0.25) + spin(0.25, 0.25) + [(0.58,) + REST] + spin(0.62, 0.38, -1.0)
        + [(1.06,) + REST,
           (1.14, 0.15, 0.0, (0, -0.008, 0)),
           (1.28, -0.3, 0.6, (-0.03, 0.03, 0)),
           (1.44, 0.06, 0.7, (-0.035, 0.035, -0.01)),
           (1.8, 0.0, 0.75, (-0.035, 0.032, -0.01)),
           (1.92, -0.2, 0.3, (-0.015, 0.015, 0)),
           (2.02, 0.08, 0.0, (0, -0.006, 0)),
           (2.14, -0.02, 0.0, (0, 0.002, 0)),
           (2.3,) + REST],
    # the idle: one lazy turn (0-0.48)
    'fl_karambit_idle': [(0,) + REST] + spin(0.0, 0.42, 1.0, 0.8) + [(0.58,) + REST],
    # the kill: one quick turn (0-0.36)
    'fl_karambit_kill': [(0,) + REST] + spin(0.0, 0.3) + [(0.44,) + REST],
}

def keys_of(name):
    out, prev = [], r0.copy()
    for i, k in enumerate(MOVES[name]):
        t, fl, ro, b = k
        D = rot(-F, ro) @ rot(X, fl)
        R = D @ R0
        P = W + D @ (P0 - W) + np.array(b)
        e = nearest(euler_xyz(R), prev); prev = e
        out.append({'t': t, 'p': [round(float(x), 4) for x in P - P0], 'r': [round(float(x), 4) for x in e - r0],
                    'e': 'smooth' if i in (0, len(MOVES[name]) - 1) else 'smooth'})
    out[-1]['p'] = [0, 0, 0]; out[-1]['r'] = [0, 0, 0]
    return out

def js(x):
    x = round(float(x), 5)
    if x == 0: return '0'
    s = repr(x); return s[:-2] if s.endswith('.0') else s
lu, mj = [], ['  // ---- (gun-models, 4 Dec 2026) the hand under the karambit\'s spins: tools/roblox/flourish_hand.py (reference-timed)']
for name in MOVES:
    ks = keys_of(name)
    sl = ', '.join(js(x) for x in r0)
    lu += ['\t%s = {' % name, '\t\tslerp = { %s },' % sl, '\t\tdur = %s,' % js(ks[-1]['t']), '\t\tkeys = {']
    for k in ks:
        lu.append('\t\t\t{ t = %s, p = { %s }, r = { %s }, e = "%s" },' % (js(k['t']), ', '.join(js(x) for x in k['p']), ', '.join(js(x) for x in k['r']), k['e']))
    lu += ['\t\t},', '\t\tevents = {  },', '\t},']
    mj.append('  %s: { slerp: [%s], keys: [' % (name, sl))
    for k in ks:
        mj.append("    K(%s, [%s], [%s], '%s')," % (js(k['t']), ', '.join(js(x) for x in k['p']), ', '.join(js(x) for x in k['r']), k['e']))
    mj.append('  ] },')
    big = max(math.degrees(math.acos(max(-1, min(1, (np.trace(from_xyz(r0 + np.array(k['r'])).T @ R0) - 1) / 2)))) for k in ks)
    print('%s: %d keys, %.2f s, biggest turn %.0f deg, biggest move %.3f m' % (name, len(ks), ks[-1]['t'], big, max(np.linalg.norm(k['p']) for k in ks)))
open(sys.argv[1], 'w', encoding='utf-8', newline='').write('\n'.join(lu) + '\n')
open(sys.argv[2], 'w', encoding='utf-8', newline='').write('\n'.join(mj) + '\n')
