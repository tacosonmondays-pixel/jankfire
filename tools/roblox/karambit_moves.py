# the Karambit's attacks (gun-models, 10 Dec 2026; the owner, from a phone playtest: "it seems like karambit doesn't have
# proper attack animations!"). A claw-grip karambit is fought with punches, so its moves are Mixamo boxing mocap (the
# vault's Assets/mixamo-18nov-boxing, the owner's account, never in git), never hand-posed:
#   swing_knife_karambit   06 back-hand hook: a rising rip from right-low across the crosshair to the upper left
#   swing_knife_karambit2  09 back-hand uppercut: up from low, up the left side
#   swing_knife_karambit3  13 lead-hand body hook, mirrored to the right hand: dips low right, sweeps across
#   stab_knife_karambit    04 long lead-hand jab, mirrored: the claw driven straight in, held, ripped back out (heavy)
# Each move's window (source seconds) is warped so the strike lands on the knife's hit time (Weapons knife hitT 0.1, the
# heavy's 0.29): first person from tools/roblox/mocap_hold.py (the karambit's own rest: --skin; the eye held still at the
# cocked frame: --eyefix; the reach toward the eye damped: --zk; the turn toned down: --devk), third person the same
# window and warp as an R15 upper-body upload (tools/blender/mixamo_r15.py --upper, --mirror for the lead-hand ones).
#   py karambit_moves.py fp <samples dir> <clips.json>    (samples: tools/blender/mocap_sample.py per clip, <clip>.json)
#   py karambit_moves.py tp <fbx dir> <out dir>           (then upload each .rbxm as an Animation; ids into MOVES)
# then the Anims rows (shared/Anims.luau + anims.mjs) carry the keys and the tp ids. A light chain link is 0.4 s (the
# knife's cd 0.42), the heavy 0.85 s.
import sys, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BLENDER = r'D:\SteamLibrary\steamapps\common\Blender\blender.exe'
FPS = 30.0
# (superseded 11 Dec 2026: the karambit's moves now come from knife_feel_moves.py, first and third person; these
# are the 10 Dec boxing takes and their uploads, kept to swap back)
# name: (clip, mirror, eye/rest frame s, window s, warp [(source s, clip s)], dur, tp id)
MOVES = {
    'swing_knife_karambit': ('06_hook_back_hand', False, 0.47, (0.47, 1.05),
                             [(0.47, 0), (0.53, 0.05), (0.60, 0.10), (0.70, 0.16), (0.85, 0.25), (1.05, 0.4)], 0.4, 90153030831150),
    'swing_knife_karambit2': ('09_upper_back_hand', False, 0.50, (0.50, 1.10),
                              [(0.50, 0), (0.55, 0.05), (0.63, 0.10), (0.73, 0.16), (0.90, 0.26), (1.10, 0.4)], 0.4, 99636324442903),
    'swing_knife_karambit3': ('13_body_hook_mid', True, 0.80, (0.80, 1.45),
                              [(0.80, 0), (0.86, 0.05), (0.95, 0.10), (1.07, 0.16), (1.25, 0.26), (1.45, 0.4)], 0.4, 95126135246820),
    'stab_knife_karambit': ('04_jab_long_head', True, 0.10, (0.10, 1.20),
                            [(0.10, 0), (0.30, 0.2), (0.45, 0.29), (0.55, 0.40), (0.95, 0.70), (1.20, 0.85)], 0.85, 87989020615694),
}
# (the uploads, 10 Dec, started their window a little before the rest frame for the lights: 0.43 / 0.45 / 0.75 s; the
# strike's timing is the same)
# FIRST PERSON is cut shorter than the upload (re-cut 10 Dec after the Studio check): the first-person forearm runs from
# the wrist to an elbow fixed low-right in camera space (AvatarArms), so every bit the hand rises drags a thick blocky
# forearm across the view; the first cut raised the hand 1.25 studs and the arm filled the top of the screen. So the
# window ends at the follow-through (no wind-back), the strike lands by 0.24 s and blends out to rest by the clip's end
# (--blend), the rise is scaled (--yk) and soft-capped (--up, metres), the reach toward the eye capped (--toward), and the
# karambit's rest itself sits lower (holds.json shift). Checked in Studio by raycasting the arm's boxes on a 41x21 grid:
# rest 17% of the middle of the screen, crosshair clear; worst frame 36-39% (the stock knife swing on the same arms:
# 46-60%). FP_CUT: name -> (window s, warp [(source s, clip s)], blend 'in,out' s)
FP_CUT = {
    'swing_knife_karambit': ((0.47, 0.85), [(0.47, 0), (0.53, 0.05), (0.60, 0.10), (0.70, 0.16), (0.85, 0.24)], '0,0.16'),
    'swing_knife_karambit2': ((0.50, 0.90), [(0.50, 0), (0.55, 0.05), (0.63, 0.10), (0.73, 0.16), (0.90, 0.24)], '0,0.16'),
    'swing_knife_karambit3': ((0.80, 1.25), [(0.80, 0), (0.86, 0.05), (0.95, 0.10), (1.07, 0.16), (1.25, 0.24)], '0,0.16'),
    'stab_knife_karambit': ((0.10, 0.95), [(0.10, 0), (0.30, 0.2), (0.45, 0.29), (0.55, 0.40), (0.95, 0.65)], '0,0.2'),
}
FP = ['--posk', '0.45', '--devk', '0.5', '--yk', '0.35', '--up', '0.06', '--toward', '0.02']
ZK = {'stab_knife_karambit': '0.5'}  # (the heavy's reach toward the target is the point of it; the slashes stay 0.25)

if __name__ == '__main__':
    mode, src, out = sys.argv[1:4]
    for name, (clip, mir, ref, (a, e), warp, dur, tp) in MOVES.items():
        if mode == 'fp':
            (fa, fe), fwarp, blend = FP_CUT[name]
            cmd = ['py', os.path.join(HERE, 'mocap_hold.py'), os.path.join(src, clip + '.json'), name, '--wid', 'knife',
                   '--skin', 'knife_karambit', '--eyefix', str(ref), '--ref', str(ref), '--win', '%g,%g' % (fa, fe),
                   '--warp', ','.join('%g:%g' % w for w in fwarp), '--dur', str(dur), '--every', '1', '--slerp',
                   '--blend', blend, '--zk', ZK.get(name, '0.25'), '--json', out] + FP + (['--hand', 'L'] if mir else [])
        else:
            f0, f1 = int(round(a * FPS)), int(round(e * FPS))
            cmd = [BLENDER, '-b', '--factory-startup', '-P', os.path.join(ROOT, 'tools', 'blender', 'mixamo_r15.py'), '--',
                   os.path.join(src, clip + '.fbx'), os.path.join(out, 'karambit_%s.rbxm' % name), '--name', 'karambit_' + name,
                   '--priority', 'action', '--no-loop', '--upper', '--from', str(f0), '--to', str(f1),
                   '--warp', ','.join('%.4f:%.4f' % (s - f0 / FPS, t) for s, t in warp)] + (['--mirror'] if mir else [])
        r = subprocess.run(cmd, capture_output=True, text=True)
        print(name, r.returncode, (r.stdout.strip().splitlines() or [''])[-1][:200])
