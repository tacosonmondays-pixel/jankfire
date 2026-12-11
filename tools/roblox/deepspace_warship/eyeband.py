# The eye smash-cut as a band: black bars over the top and bottom of shot 4's frames (an anime eye-band; the rest of the
# frame goes away so only the eyes and their glint remain).   py -I eyeband.py <frames dir> [shot name] [band 0.38]
import sys, os, json
from PIL import Image, ImageDraw
D = sys.argv[1]; NAME = sys.argv[2] if len(sys.argv) > 2 else 'S4_eyes'; BAND = float(sys.argv[3]) if len(sys.argv) > 3 else 0.38
a, b = next((a, b) for (n, a, b) in json.load(open(os.path.join(D, 'shots.json')))['shots'] if n == NAME)
for f in range(a, b + 1):
    p = os.path.join(D, 'f_%04d.png' % f); im = Image.open(p).convert('RGB'); W, H = im.size; dr = ImageDraw.Draw(im)
    h = int(H * (1 - BAND) / 2); dr.rectangle([0, 0, W, h], fill=(0, 0, 0)); dr.rectangle([0, H - h, W, H], fill=(0, 0, 0)); im.save(p)
print('EYEBAND', NAME, a, b)
