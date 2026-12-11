# The 0.2 s hush before the shot: the last frames of the charge shot dimmed toward a centre glow (a breath in before the hit).
#   py -I hushdim.py <frames dir> [shot name S6_charge] [from u 0.86] [dim 0.42]
import sys, os, json
from PIL import Image, ImageDraw, ImageFilter, ImageChops
D = sys.argv[1]; NAME = sys.argv[2] if len(sys.argv) > 2 else 'S6_charge'; U0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.86; DIM = float(sys.argv[4]) if len(sys.argv) > 4 else 0.42
a, b = next((a, b) for (n, a, b) in json.load(open(os.path.join(D, 'shots.json')))['shots'] if n == NAME)
fr = [f for f in range(a, b + 1) if (f - a) / max(1, b - a) > U0]
for k, f in enumerate(fr):
    p = os.path.join(D, 'f_%04d.png' % f); im = Image.open(p).convert('RGB'); W, H = im.size
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse([W * 0.32, H * 0.22, W * 0.68, H * 0.78], fill=255); m = m.filter(ImageFilter.GaussianBlur(W * 0.08))
    lvl = DIM - 0.06 * k                                   # darker each frame into the cut
    dark = im.point(lambda v: int(v * lvl)); im = Image.composite(im.point(lambda v: int(v * min(1.0, lvl + 0.35))), dark, m); im.save(p)
print('HUSH', NAME, fr)
