# ReelFx's focus lines: anime speed lines converging on the centre, white needles (sharp at the inside, wider at the
# rim), a clear middle, drawn 4x and brought down for clean edges. 1024 square; the corners filled too (a rotated
# square still covers the screen). Run with -I. Writes reel_lines.png + a preview over a grey frame.
import math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
S = 4
N = 1024 * S
C = N / 2
rng = random.Random(41)
im = Image.new('L', (N, N), 0)
d = ImageDraw.Draw(im)

angles = []
while len(angles) < 110:
    a = rng.uniform(0, 2 * math.pi)
    if all(abs((a - b + math.pi) % (2 * math.pi) - math.pi) > 0.012 for b in angles):
        angles.append(a)
for a in angles:
    # how far in its point reaches (a few long ones), its width at the rim, how strong
    r0 = (rng.uniform(150, 200) if rng.random() < 0.1 else rng.uniform(210, 370)) * S
    r1 = 760 * S
    w = rng.uniform(5, 19) * S * (1.3 if rng.random() < 0.1 else 1)
    alpha = int(255 * rng.uniform(0.62, 1.0))
    ca, sa = math.cos(a), math.sin(a)
    px, py = -sa, ca
    tip = (C + ca * r0, C + sa * r0)
    b1 = (C + ca * r1 + px * w / 2, C + sa * r1 + py * w / 2)
    b2 = (C + ca * r1 - px * w / 2, C + sa * r1 - py * w / 2)
    # (a slight belly: the side points a quarter of the way out, so it reads drawn, not ruled)
    m = r0 + (r1 - r0) * 0.3
    bw = w * 0.3 * 0.62
    s1 = (C + ca * m + px * bw, C + sa * m + py * bw)
    s2 = (C + ca * m - px * bw, C + sa * m - py * bw)
    d.polygon([tip, s1, b1, b2, s2], fill=alpha)

a = im.resize((1024, 1024), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.5))
out = Image.new('RGBA', a.size, (255, 255, 255, 0))
out.putalpha(a)
out.save(os.path.join(OUT, 'reel_lines.png'))
print('KB', os.path.getsize(os.path.join(OUT, 'reel_lines.png')) // 1024, 'alpha', a.getextrema())

# preview: a 16:9 screen (960x540) with the image at the size ReelFx draws it at full strength (2 x the centre-to-corner
# distance), one copy and a second turned 7 degrees at 60 %
W, H = 960, 540
far = math.hypot(W / 2, H / 2)
for k, name in ((1.0, 'full'), (0.35, 'faint')):
    D = int(2 * far * (1 + 0.6 * (1 - k)))
    bg = Image.new('RGB', (W, H), (128, 134, 142))
    bg.paste((92, 98, 104), (0, int(H * 0.62), W, H))
    for rot, op in ((0, 0.85), (7, 0.4)):
        L = a.resize((D, D), Image.LANCZOS).rotate(rot)
        L = L.point(lambda v: int(v * op * (0.25 + 0.75 * k)))
        bg.paste(Image.new('RGB', (D, D), (255, 255, 255)), (W // 2 - D // 2, H // 2 - D // 2), L)
    bg.save(os.path.join(OUT, 'reel_lines_preview_%s.png' % name))
