# Timing strip for the owner's shot-list cut (animatic v4): shot blocks to scale with seconds, one frame from each,
# and the sound lane (the eye sting).   py -I strip4.py <frames dir> <out.png> <sting start frame> <sting len s> <sting label>
import sys, os, json
import wave as _wave


def _wav_len(p):
    try:
        w_ = _wave.open(p); return w_.getnframes() / float(w_.getframerate())
    except Exception:
        return 2.0
from PIL import Image, ImageDraw
D, OUT = sys.argv[1], sys.argv[2]; SST, SLEN, SLAB = int(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
J = json.load(open(os.path.join(D, 'shots.json'))); FPS = J['fps']; SH = J['shots']
LABEL = {'S1_wide': ['1 rail', 'super wide'], 'S2_overhead': ['2 overhead', 'ship + planet'], 'S3_arms': ['3 push off,', 'arms cross'],
         'S4_eyes': ['4 EYES', 'smash cut'], 'S5_raise': ['5 behind:', 'hand raised, held'], 'S6_charge': ['6 cannon', 'charges'],
         'F1_fire': ['IMPACT 1', 'fire'], 'S7_land': ['7 overhead:', 'beam lands'], 'F2_boom': ['IMPACT 2', 'planet bursts'], 'S8_after': ['8 colour', 'aftermath']}
LABEL.update(json.loads(os.environ.get('LABELS', '{}')))
total = (SH[-1][2] + 1) / FPS; Wd = 2800; H = 400
im = Image.new('RGB', (Wd, H), (18, 18, 24)); dr = ImageDraw.Draw(im); scale = (Wd - 40) / total
cols = [(70, 60, 140), (90, 70, 160)]; hot = (225, 225, 225)
for i, (n, a, b) in enumerate(SH):
    x = 20 + a / FPS * scale; w = (b - a + 1) / FPS * scale; imp_ = n.startswith('F')
    dr.rectangle([x, 20, x + w - 2, 84], fill=hot if imp_ else cols[i % 2]); tc_ = (10, 10, 14) if imp_ else (240, 240, 250)
    dr.text((x + 4, 24), LABEL[n][0], fill=tc_); dr.text((x + 4, 40), LABEL[n][1], fill=tc_); dr.text((x + 4, 62), '%.2f s' % ((b - a + 1) / FPS), fill=tc_)
    fm = (a + b) // 2 if imp_ else a + (b - a) * 2 // 3
    th = Image.open(os.path.join(D, 'f_%04d.png' % fm)).convert('RGB'); tw = int(min(w - 4, 260)); thh = int(tw * th.height / th.width)
    if tw > 10: im.paste(th.resize((tw, thh)), (int(x), 94))
MIX = os.environ.get('MIX')                       # a mix_audio.py spec: one lane per recorded layer
if MIX:
    LAB = json.loads(os.environ.get('MIXLAB', '[]')); lay = json.load(open(MIX))['layers']; H2 = 240 + 26 * len(lay) + 60
    im2 = Image.new('RGB', (Wd, max(H, H2)), (18, 18, 24)); im2.paste(im, (0, 0)); im = im2; dr = ImageDraw.Draw(im)
    dr.rectangle([0, 236, Wd, H2], fill=(18, 18, 24))
    for k, L in enumerate(lay):
        y = 240 + 26 * k; xs = 20 + L['at'] * scale; ln = min(L.get('end', total) - L['at'], 99)
        nm = os.path.basename(L['path']); n_src = _wav_len(L['path'])
        ln = min(ln, n_src / ((L.get('speed', 1) + L.get('speed_to', L.get('speed', 1))) / 2), total - L['at'])
        dr.rectangle([xs, y, xs + ln * scale, y + 20], fill=(200, 150, 60)); dr.text((xs + 4, y + 4), LAB[k] if k < len(LAB) else nm, fill=(10, 10, 14))
    yb = H2 - 40
else:
    xs = 20 + SST / FPS * scale; xe = xs + SLEN * scale
    dr.rectangle([xs, 270, xe, 300], fill=(200, 150, 60)); dr.text((xs + 4, 278), 'SFX', fill=(10, 10, 14)); dr.text((xe + 8, 278), SLAB, fill=(230, 210, 170)); yb = 340
dr.text((20, yb), 'owner shot list cut: %.2f s, %d frames at %d fps (shots to scale; one frame from each; slow 1-2, snappy 3-4, 5 breathes, charge-hit-payoff)' % (total, SH[-1][2] + 1, FPS), fill=(220, 220, 230))
im.save(OUT); print('STRIP', OUT)
