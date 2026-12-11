# Review sheets for an animatic (critics judge flow from stills): (1) every cut as the last 3 frames of a shot beside the
# first 3 of the next, (2) a flipbook of every Nth frame.   py -I cuts_sheet.py <frames dir> <out prefix> [every=4]
import sys, os, json
from PIL import Image, ImageDraw
D, OUT = sys.argv[1], sys.argv[2]; EV = int(sys.argv[3]) if len(sys.argv) > 3 else 4
SH = json.load(open(os.path.join(D, 'shots.json')))['shots']; TW, TH = 320, 180
def th(f): return Image.open(os.path.join(D, 'f_%04d.png' % f)).convert('RGB').resize((TW, TH))
cuts = list(zip(SH, SH[1:]))
im = Image.new('RGB', (6 * (TW + 4) + 4, len(cuts) * (TH + 22) + 4), (14, 14, 18)); dr = ImageDraw.Draw(im)
for r, ((n0, a0, b0), (n1, a1, b1)) in enumerate(cuts):
    y = 4 + r * (TH + 22); dr.text((6, y), 'CUT %s -> %s  (frames %d | %d)' % (n0, n1, b0, a1), fill=(255, 220, 120))
    for c, f in enumerate([b0 - 2, b0 - 1, b0, a1, a1 + 1, a1 + 2]):
        x = 4 + c * (TW + 4) + (6 if c >= 3 else 0); im.paste(th(f), (x if c < 3 else x - 6, y + 16)); dr.text((x + 3 if c < 3 else x - 3, y + 18), str(f), fill=(200, 200, 210))
    dr.line([(4 + 3 * (TW + 4) - 3, y + 14), (4 + 3 * (TW + 4) - 3, y + 16 + TH)], fill=(255, 80, 80), width=3)
im.save(OUT + '_cuts.png')
last = SH[-1][2]; fr = list(range(0, last + 1, EV)); cols = 8; TW2, TH2 = 240, 135
im2 = Image.new('RGB', (cols * (TW2 + 3), ((len(fr) + cols - 1) // cols) * (TH2 + 3)), (14, 14, 18)); d2 = ImageDraw.Draw(im2)
for i, f in enumerate(fr):
    x, y = (i % cols) * (TW2 + 3), (i // cols) * (TH2 + 3); im2.paste(Image.open(os.path.join(D, 'f_%04d.png' % f)).convert('RGB').resize((TW2, TH2)), (x, y))
    nm = next(n for (n, a, b) in SH if a <= f <= b); d2.text((x + 3, y + 2), '%d %s' % (f, nm), fill=(255, 220, 120))
im2.save(OUT + '_flipbook.png'); print('SHEETS', OUT + '_cuts.png', OUT + '_flipbook.png', len(fr), 'flipbook frames')
