# The K3 -> S4 transition: black bars close over the last N frames of a shot to the eye band S4 opens on, so the enemy's
# eyes (framed where S4 puts the player's) carry straight across the cut.   py -I barclose.py <frames dir> [shot K3_face] [N 6] [band 0.38]
import sys, os, json
from PIL import Image, ImageDraw
D = sys.argv[1]; NAME = sys.argv[2] if len(sys.argv) > 2 else 'K3_face'; N = int(sys.argv[3]) if len(sys.argv) > 3 else 6
BAND = float(sys.argv[4]) if len(sys.argv) > 4 else 0.38
a, b = next((a, b) for (n, a, b) in json.load(open(os.path.join(D, 'shots.json')))['shots'] if n == NAME)
for i, f in enumerate(range(b - N + 1, b + 1)):
    u = (i + 1) / N; u = u * u * (3 - 2 * u)
    p = os.path.join(D, 'f_%04d.png' % f); im = Image.open(p).convert('RGB'); W, H = im.size; dr = ImageDraw.Draw(im)
    h = int(H * (1 - BAND) / 2 * u); dr.rectangle([0, 0, W, h], fill=(0, 0, 0)); dr.rectangle([0, H - h, W, H], fill=(0, 0, 0)); im.save(p)
print('BARCLOSE', NAME, b - N + 1, b)
