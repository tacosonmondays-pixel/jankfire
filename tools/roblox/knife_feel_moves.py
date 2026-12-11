# The knives' first-person attacks, livelier (gun-models, 11 Dec 2026). The owner, on the Karambit's boxing-mocap chain
# (v1901): "look at csgo stab animations for karmabit and knives current one is still too staic, you can also compare
# from rivals knife clips!". The gap, trait by trait, is in the vault: Assets/knife-feel-refs-11dec/GAP.md (CS:GO, CS2
# and Rivals frames were watched in the browser, nothing downloaded). In short, those slashes cock back first, sweep most
# of the screen's width with the wrist rolling, overshoot and settle, and the heavy rises and drives down; ours rolled the
# fist in place (posk 0.45, yk 0.35, up 0.06, the strike landed by 0.24 s and blended straight back).
# Every move is still mocap, never hand-posed (poses-from-references), from vault clips that sweep across the body:
#   swing_knife_karambit   Kevin Iglesias' Human Melee FREE  Attack1H01_R  a one-hand forehand: cocks back right, sweeps
#                          right to left across the whole view, holds, comes back (CS:GO's karambit primary)
#   swing_knife_karambit2  the same pack's Attack1H01_L, mirrored to the right hand: pulls in to the left, backhands out
#                          to the right (the chain alternates, as CS:GO's does)
#   swing_knife_karambit3  Quaternius UAL2 Zombie_Scratch: raised up by the head, rips down to the lower left, wrist
#                          turning about 170 degrees (a claw rip)
#   stab_knife_karambit    Quaternius UAL2 OverhandThrow: rises high, drives down and forward, held, back (CS:GO's
#                          overhead heavy)
#   swing_knife            Mixamo 05_axe_horizontal (vault mixamo-18nov): raised, then a wide flat forehand
#   swing_knife2           Attack1H01_L mirrored (as karambit2), on the knife's own grip
#   stab_knife             the karambit heavy's OverhandThrow on the knife's own grip (round 1's Mixamo 04_jab_long_head
#                          was a short poke: 3/10)
# Hit times stay the knife's (Weapons: lights 0.1, the heavy 0.29); each window is warped so the strike crosses on them,
# the wind-up squeezed before it and the return after. The Quaternius / Kevin clips take the eye from the body
# (--eyelevel); the Mixamo ones keep the head's (as karambit_moves.py).
#   py knife_feel_moves.py sample <samples dir>          (Blender: tools/blender/mocap_sample.py on each vault clip)
#   py knife_feel_moves.py fp <samples dir> <clips.json> (tools/roblox/mocap_hold.py per move)
# then the Anims rows (shared/Anims.luau + anims.mjs) carry the keys (knife_feel_rows.py in the guns-remodel notes).
# The Kevin and Quaternius files stay in the vault (packs-11dec, never git; Kevin's licence: no resale, never the raw
# files); only the sampled motion lands in the rows.
import sys, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BLENDER = r'D:\SteamLibrary\steamapps\common\Blender\blender.exe'
VAULT = os.path.expanduser(r'~\Documents\JANKFIRE Vault\Assets')
UAL2 = os.path.join(VAULT, 'packs-11dec', 'quaternius-ual2-standard', 'extracted', 'Universal Animation Library 2[Standard]',
                    'Unreal-Godot', 'UAL2_Standard.glb')
KM = os.path.join(VAULT, 'packs-11dec', 'kevin-melee-free', 'extracted', 'Animations', 'Male', 'Combat', '1H')
SAMPLES = {  # sample name: (source file, extra mocap_sample args)
    'k_attack1h_r': (os.path.join(KM, 'HumanM@Attack1H01_R.fbx'), []),
    'k_attack1h_l': (os.path.join(KM, 'HumanM@Attack1H01_L.fbx'), []),
    'q2_Zombie_Scratch': (UAL2, ['--action', 'Zombie_Scratch']),
    'q2_OverhandThrow': (UAL2, ['--action', 'OverhandThrow']),
    'm_05_axe_horizontal': (os.path.join(VAULT, 'mixamo-18nov', '05_axe_horizontal.fbx'), []),
    '04_jab_long_head': (os.path.join(VAULT, 'mixamo-18nov-boxing', '04_jab_long_head.fbx'), []),
}
LIVE = ['--posk', '0.7', '--devk', '0.85', '--yk', '0.6', '--zk', '0.4', '--up', '0.3', '--toward', '0.01', '--away', '0.15,0.35']
# name: (sample, mirror, skin, eye/ref s, window s, warp [(source s, clip s)], dur, blend 'in,out', body eye, extra flags
# (before LIVE, so they win: mocap_hold reads a flag's first use)). Round 2 (the critic, 4.5/10 on round 1): the fist
# kept off the lens (--toward 0.01, --away), and a --bump layer on top of the mocap: after each slash the hand drops out
# of the bottom and comes back up into rest instead of freezing, the backhand's path lifted to the crosshair's height,
# the heavies rise out of the top right before they drive in (the overhand's own path rises to the top middle)
DROP = 0.3  # (how far the hand drops out of view after a slash, viewmodel units)
# Round 4 (the critic, 6/10 on round 3): the karambit's hook rolled to face you through the cut (--rbump, camera axes,
# picked by eye in Studio from seven rolls: +Z on the forehand, +X on the rip and the heavy), the light cuts cross the
# crosshair just before the hit frame instead of on it (warps a little earlier, the backhands wider), the rip rises
# straight up out of the frame, and both heavies recoil hard out of the bottom right after the stab (their hold
# squeezed, a bigger, earlier drop) instead of sinking
# Round 5 (6.5/10 on round 4): the wind-ups held further off the lens (the critic: CS:GO's hand stays about 15% of the
# screen wide, ours swelled to 26-43% cocking back), the cuts keep sliding through their follow-through, the knife
# heavy's tip held on the crosshair at the hit, the heavies' return eased (quick off the bottom, slow into rest)
# Round 6 (7/10 on round 5: the lights 7-7.5, the heavies the weakest): each heavy lands with the fist below right of
# the crosshair and the blade into it (a roll picked in Studio from seven at the hit: +Y turns the hook in, -X tips the
# knife's blade up), reaching rest by about 0.75 s; the drops carry on out of the frame before the hand turns back; the
# karambit's rest moved lower and right (holds.json shift [-0.03, 0.1, 0.02], was [-0.075, 0.188, 0.08]: the critic
# saw its ring by the crosshair every round; three rests compared in Studio, the forearm stays out of the view)
# Round 7 (7.5/10 on round 6; karambit1 and knife2 at 8): the heavies' pull-back goes up and out past the top-right
# edge (out by ~0.12 s, back in at ~0.22 s, the arm leading) instead of holding a knuckle face in view, then falls
# into the hit, shrinking as it
# goes; smaller light wind-ups; the fist passes under the crosshair so the hook or blade is what crosses; drops sink the
# blade out of the bottom edge too
# Round 8 (8/10 on round 7): the karambit heavy's first frames go away from the lens as it rises; the knife heavy
# instead slides out past the right edge first (pushed away, its forearm from the low elbow read as a slab; three
# takes compared in Studio) and its hit is lifted so the tip lands on the crosshair
HEAVY_WARP = [(0, 0), (0.133, 0.1), (0.267, 0.22), (0.333, 0.27), (0.40, 0.31), (0.467, 0.34), (0.733, 0.44), (0.95, 0.52), (1.333, 0.72)]
BACK_WARP = [(0, 0), (0.133, 0.045), (0.20, 0.065), (0.267, 0.088), (0.333, 0.115), (0.45, 0.18), (1.067, 0.4)]
MOVES = {
    'swing_knife_karambit': ('k_attack1h_r', False, 'knife_karambit', 0.0, (0.0, 1.10),
                             [(0, 0), (0.10, 0.045), (0.20, 0.072), (0.267, 0.094), (0.333, 0.127), (0.50, 0.2), (1.10, 0.4)],
                             0.4, '0,0', True, ['--posk', '0.45', '--bump', '0,0.09,0,0,-0.15', '--bump', '0.10,0.40,-0.08,-0.45,0',
                                                '--rbump', '0.05,0.27,0,0,0.8']),
    'swing_knife_karambit2': ('k_attack1h_l', True, 'knife_karambit', 0.0, (0.0, 1.067), BACK_WARP,
                              0.4, '0,0', True, ['--posk', '0.6', '--xk', '0.9', '--bump', '0,0.10,-0.04,-0.02,-0.4', '--bump', '0.04,0.11,0,0.15,0',
                                                 '--bump', '0.06,0.20,0.2,0.15,0', '--bump', '0.11,0.40,0.15,-0.42,0']),
    'swing_knife_karambit3': ('q2_Zombie_Scratch', False, 'knife_karambit', 0.0, (0.0, 1.20),
                              [(0, 0), (0.50, 0.055), (0.567, 0.085), (0.667, 0.125), (0.90, 0.22), (1.20, 0.3)],
                              0.4, '0,0.1', True, ['--posk', '0.5', '--away', '0.15,1.0', '--bump', '0,0.1,0.1,0.35,-0.35',
                                                   '--bump', '0.11,0.32,-0.12,-0.3,-0.1', '--bump', '0.04,0.12,0,-0.12,0', '--rbump', '0.04,0.24,0.9,0,0']),
    'stab_knife_karambit': ('q2_OverhandThrow', False, 'knife_karambit', 0.0, (0.0, 1.333), HEAVY_WARP, 0.85, '0,0.13', True,
                            ['--posk', '0.5', '--xk', '0.5', '--yk', '0.45', '--zk', '0.6', '--away', '0.15,1.0',
                             '--bump', '0,0.13,0,0,-0.3', '--bump', '0.01,0.31,0.5,0.8,-0.05', '--bump', '0.16,0.38,0.42,-0.1,0',
                             '--bump', '0.30,0.56,0.04,-0.5,0', '--rbump', '0.04,0.42,0.8,0,0', '--rbump', '0.20,0.40,0,0.9,0']),
    'swing_knife': ('m_05_axe_horizontal', False, None, 0.0, (0.0, 0.967),
                    [(0, 0), (0.70, 0.05), (0.80, 0.065), (0.867, 0.078), (0.967, 0.12)],
                    0.4, '0,0.27', True, ['--devk', '0.5', '--away', '0.35,0.35', '--bump', '0,0.11,0,0,-0.45', '--bump', '0.04,0.12,0,-0.1,0', '--bump', '0.10,0.38,-0.12,-0.65,0']),  # (ends at the sweep's far end: after it the axe's haft turns over)
    'swing_knife2': ('k_attack1h_l', True, None, 0.0, (0.0, 1.067), BACK_WARP,
                     0.4, '0,0', True, ['--posk', '1.0', '--away', '0.35,0.35', '--bump', '0,0.08,0,0,-0.25', '--bump', '0.05,0.17,0.1,0.25,0',
                                        '--bump', '0.13,0.40,0.15,-0.55,0']),
    'stab_knife': ('q2_OverhandThrow', False, None, 0.0, (0.0, 1.333), HEAVY_WARP, 0.85, '0,0.13', True,
                   ['--posk', '0.7', '--xk', '0.5', '--yk', '0.45', '--zk', '0.6', '--away', '0.15,1.0',
                    '--bump', '0,0.12,0.35,0.2,0', '--bump', '0.01,0.31,0.5,0.9,0.0', '--bump', '0.16,0.40,0.4,0.12,0',
                    '--bump', '0.31,0.57,0.04,-0.5,0', '--rbump', '0.20,0.40,-0.9,0,0']),
}

# Third person (11 Dec 2026, the owner on the before/after clips: "After better and yes third person rebuilt"): each move
# as an R15 upper-body upload (tools/blender/mixamo_r15.py --upper: the legs keep walking) from the SAME clip as its
# first person, at the clip's whole travel (first person damps it: posk/yk), with the same warp up to the strike so it
# crosses on the knife's hit time. The first-person layers (drops, pushes away from the lens, rolls) are viewmodel-only
# and stay out; the waist and neck turn at 0.6 (--damp: the whole-body clips bowed the body up to 83 deg, which
# reads floppy and moves the head hit box). Each runs on past the first-person window into the clip's own return,
# and ThirdPerson fades the body back over the last 0.14 s of tpDur. name: (window s, warp [(source s, clip s)], tpDur s, tp id: uploaded 11 Dec;
# the karambit's replace its 10 Dec boxing uploads 90153030831150 / 99636324442903 / 95126135246820 / 87989020615694,
# the knife had none: its clip played round the grip)
TP = {
    'swing_knife_karambit': ((0.0, 1.10), MOVES['swing_knife_karambit'][5], 0.42, 122259682871259),
    'swing_knife_karambit2': ((0.0, 1.067), BACK_WARP, 0.42, 91283195234274),
    'swing_knife_karambit3': ((0.0, 1.733), MOVES['swing_knife_karambit3'][5] + [(1.733, 0.4)], 0.42, 96561212960501),
    'stab_knife_karambit': ((0.0, 1.333), HEAVY_WARP, 0.85, 103208242797154),
    # (the axe's sweep ends at its far side, 0.967 s: after it the haft turns over, so the body holds the follow-through
    # a little longer and fades back)
    'swing_knife': ((0.0, 0.967), [(0, 0), (0.70, 0.05), (0.80, 0.065), (0.867, 0.078), (0.919, 0.1), (0.967, 0.2)], 0.34, 81732543809639),
    'swing_knife2': ((0.0, 1.067), BACK_WARP, 0.42, 97523882361402),
    'stab_knife': ((0.0, 1.333), HEAVY_WARP, 0.85, 104088907463460),
}

if __name__ == '__main__':
    mode, src = sys.argv[1:3]
    if mode == 'sample':
        for name, (path, extra) in SAMPLES.items():
            cmd = [BLENDER, '-b', '--factory-startup', '-P', os.path.join(ROOT, 'tools', 'blender', 'mocap_sample.py'), '--',
                   path, os.path.join(src, name + '.json')] + extra
            r = subprocess.run(cmd, capture_output=True, text=True)
            print(name, r.returncode, [l for l in r.stdout.splitlines() if 'sampled' in l or 'Error' in l][-1:])
        sys.exit(0)
    out = sys.argv[3]
    only = sys.argv[4:]
    if mode == 'tp':  # py knife_feel_moves.py tp <samples dir> <out dir> [names]: the .rbxm uploads (then ids into TP)
        import json
        for name, ((a, e), warp, tpdur, _) in TP.items():
            if only and name not in only: continue
            clip, mir = MOVES[name][0], MOVES[name][1]
            path, extra = SAMPLES[clip]
            sm = json.load(open(os.path.join(src, clip + '.json')))
            f0 = sm['f0'] + int(round(a * sm['fps']))
            f1 = sm['f0'] + int(round(e * sm['fps']))
            cmd = [BLENDER, '-b', '--factory-startup', '-P', os.path.join(ROOT, 'tools', 'blender', 'mixamo_r15.py'), '--',
                   path, os.path.join(out, 'kf_%s.rbxm' % name), '--name', 'kf_' + name, '--priority', 'action', '--no-loop',
                   '--upper', '--damp', 'UpperTorso:0.6,Head:0.6', '--from', str(f0), '--to', str(f1), '--warp', ','.join('%.4f:%.4f' % (s0 - a, t) for s0, t in warp)] + \
                  extra + (['--mirror'] if mir else [])
            r = subprocess.run(cmd, capture_output=True, text=True)
            print(name, r.returncode, [l for l in r.stdout.splitlines() if 'length' in l or 'Error' in l or 'rror' in l][-1:][0][:300] if r.stdout else r.stderr[-300:])
        sys.exit(0)
    for name, (clip, mir, skin, ref, (a, e), warp, dur, blend, level, extra) in MOVES.items():
        if only and name not in only: continue
        cmd = ['py', os.path.join(HERE, 'mocap_hold.py'), os.path.join(src, clip + '.json'), name, '--wid', 'knife',
               '--eyefix', str(ref), '--ref', str(ref), '--win', '%g,%g' % (a, e),
               '--warp', ','.join('%g:%g' % w for w in warp), '--dur', str(dur), '--every', '1', '--slerp',
               '--blend', blend, '--json', out] + extra + LIVE + (['--skin', skin] if skin else []) + \
              (['--eyelevel'] if level else []) + (['--hand', 'L'] if mir else [])
        r = subprocess.run(cmd, capture_output=True, text=True)
        print(name, r.returncode, (r.stdout.strip().splitlines() or [''])[-1][:200], r.stderr.strip()[-300:])
