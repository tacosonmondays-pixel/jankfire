# Mirror one shot's frames left-right (K1: the cook then faces screen-left like K2 opens, so the cut keeps the screen direction;
# nothing in the kitchen reads as text, so a mirror is safe).   py -I flipshot.py <frames dir> [shot K1_cook]
import sys, os, json
from PIL import Image, ImageOps
D = sys.argv[1]; NAME = sys.argv[2] if len(sys.argv) > 2 else 'K1_cook'
a, b = next((a, b) for (n, a, b) in json.load(open(os.path.join(D, 'shots.json')))['shots'] if n == NAME)
for f in range(a, b + 1):
    p = os.path.join(D, 'f_%04d.png' % f); ImageOps.mirror(Image.open(p)).save(p)
print('FLIP', NAME, a, b)
