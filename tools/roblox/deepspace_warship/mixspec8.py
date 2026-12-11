# The v10 sound layout (the kitchen cut in), real recordings only (owner 11 Dec: "No ai sfx"; no synth or sound-designed clips):
#   843295 "Air Return Vent (loop)" by NickTayloe (CC0, MKH 60 into a Zoom F3) and 271370 "singing bowl strike sound"
#   by inoshirodesign (CC0, a struck Tibetan bowl). Both at their own speed (no pitch tricks). FIRE and BOOM stay silent
#   until real thunder recordings are approved (THUNDER env = a JSON of {"fire": wav, "boom": wav, "roll": wav} once on disk).
#   py -I mixspec8.py <frames dir> <out spec.json> <vent.wav> <bowl.wav>
import sys, json, os
D, OUT, vent, bowl = sys.argv[1:5]
J = json.load(open(os.path.join(D, 'shots.json'))); FPS = J['fps']; SH = {n: (a, b) for (n, a, b) in J['shots']}
t = {n: a / FPS for n, (a, b) in SH.items()}; END = (J['shots'][-1][2] + 1) / FPS
a6, b6 = SH['S6_charge']; hush = (a6 + 0.86 * (b6 - a6)) / FPS; lock = (SH['S5_raise'][0] + 12) / FPS
L = [
 {'path': vent, 'at': 0.0, 'gain': 0.22, 'gain_to': 0.3, 'fade_in': 0.6, 'end': t['K1_cook'] + 0.02, 'fade_out': 0.05},
 {'path': vent, 'at': t['K1_cook'], 'gain': 0.06, 'fade_in': 0.03, 'end': t['S4_eyes'] + 0.02, 'fade_out': 0.05, 'src_start': 0.5},
 {'path': bowl, 'at': t['S4_eyes'] - 0.01, 'gain': 0.75},
 {'path': bowl, 'at': lock, 'gain': 0.5},
 {'path': vent, 'at': t['S5_raise'] - 0.1, 'gain': 0.1, 'gain_to': 0.6, 'fade_in': 0.4, 'end': hush, 'fade_out': 0.04, 'src_start': 0.5},
 {'path': vent, 'at': t['S7_land'] - 0.05, 'gain': 0.2, 'gain_to': 0.5, 'fade_in': 0.15, 'end': t['F2_boom'], 'fade_out': 0.04, 'src_start': 2.5},
 {'path': vent, 'at': t['S8_after'], 'gain': 0.4, 'gain_to': 0.0, 'fade_in': 0.3, 'src_start': 4.0},
]
LAB = ['bed: real air vent 843295 (MKH 60), shots 1-3, cut off on the kitchen cut', 'kitchen: the same vent, quiet (the cooker hood fan)', 'eye sting: real singing bowl strike 271370', 'ring lights: the bowl again, softer',
       'charge: the vent rising in level', 'landing: the vent again', 'after: the vent fading out',
       'FIRE + BOOM silent here; in game: Pro Sound Effects (real) Metal Tank Impact 9116892160 + Small Explosion 9119236749 / Dirt Explosion 3 9114087096 + Dumpster Rumble 9114206844']
TH = os.environ.get('THUNDER')
if TH:
    th = json.loads(TH); LAB = LAB[:-1]
    L += [{'path': th['fire'], 'at': t['F1_fire'], 'gain': 1.0}, {'path': th['boom'], 'at': t['F2_boom'], 'gain': 1.0},
          {'path': th['roll'], 'at': t['F2_boom'] + 0.15, 'gain': 0.6, 'fade_in': 0.2}]
    LAB += ['FIRE: real thunder clap', 'BOOM: real thunder clap', 'roll: real distant thunder']
json.dump({'sr': 44100, 'length_s': END, 'layers': L, 'master_fade_out': 0.35, 'labels': LAB}, open(OUT, 'w'), indent=1)
print('SPEC', OUT, 'hush %.2f lock %.2f end %.2f' % (hush, lock, END))
