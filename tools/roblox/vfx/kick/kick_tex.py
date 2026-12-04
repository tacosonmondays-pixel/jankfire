# KickFx's foot streak from the owner's VFX Designer 2.0 pack (full licence): hits/trail_b, white, alpha from the
# pack's grey painting with a contrast curve, the bright line kept on the strip's middle row. Run with -I.
import os, sys
from PIL import Image

L = r'C:\Users\soup2\Documents\JANKFIRE Vault\Assets\bought\vfx-designer-2.0\VFX-Designer\vfx-designer\assets\library'
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

g = Image.open(os.path.join(L, 'hits', 'trail_b.png')).convert('L')
W, H = g.size
# the row of the hard bright line
rows = [sum(g.crop((0, y, W, y + 1)).getdata()) for y in range(H)]
cy = max(range(H), key=lambda y: rows[y])
half = min(cy, H - 1 - cy)
g = g.crop((0, cy - half, W, cy + half + 1))
print('line row', cy, 'crop', g.size)


def curve(v, lo=0.05, hi=0.55, gamma=0.85):
    x = min(1.0, max(0.0, (v / 255 - lo) / (hi - lo)))
    return int(255 * x ** gamma)


a = g.point(curve).resize((512, 128), Image.LANCZOS)
# the core: a solid band along the middle (the pack's line is 1-2 px, lost on a trail half a stud wide), its brightness
# along the strip from the line itself; the wisps stay at 60 %; nothing touches the strip's top and bottom
import math
line = g.resize((512, g.height)).crop((0, half, 512, half + 1)).point(curve).load()
px = a.load()
for y in range(128):
    k = min(1.0, min(y, 127 - y) / 10)
    d = abs(y - 63.5)
    band = min(1.0, max(0.0, (6.5 - d) / 2.5))
    for x in range(512):
        lv = line[x, 0] / 255
        core = 255 * band * (0.82 + 0.18 * lv)
        px[x, y] = int(min(255, max(px[x, y] * 0.6, core)) * k)
out = Image.new('RGBA', a.size, (255, 255, 255, 0))
out.putalpha(a)
out.save(os.path.join(OUT, 'kick_streak.png'))
print('alpha extrema', a.getextrema(), 'KB', os.path.getsize(os.path.join(OUT, 'kick_streak.png')) // 1024)

# a preview on grey and black
pv = Image.new('RGB', (512, 300), (118, 121, 128))
pv.paste((20, 20, 24), (0, 150, 512, 300))
pv.paste(Image.new('RGB', (512, 128), (255, 255, 255)), (0, 11), a)
pv.paste(Image.new('RGB', (512, 128), (255, 255, 255)), (0, 161), a)
pv.save(os.path.join(OUT, 'kick_streak_preview.png'))
