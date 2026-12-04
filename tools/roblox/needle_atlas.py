# the needle-card picture for conifers (4 Dec 2026, the batch 4 prop audit; the Forest critic: "the cards are broad lobed
# leaves, like maple, which is wrong for a pine: they need needle sprays"). Drawn here, no source picture, like
# leaf_atlas.py: four 512 px cells (a 2 x 2 atlas), each a drooping conifer spray on a transparent ground: a twig with side
# shoots, short thin needles along every shoot, muted blue-greens with a lit and a shaded side. No text, no symbols.
# run: python tools/roblox/needle_atlas.py <out.png>
import sys, math, random
from PIL import Image, ImageDraw

out = sys.argv[1]
S = 2048                      # (drawn at twice the size, then halved: soft edges)
C = S // 2
TINTS = [(52, 78, 58), (60, 86, 62), (46, 70, 54), (66, 92, 66)]
img = Image.new('RGBA', (S, S), (54, 80, 60, 0))     # (the clear ground in the needles' own colour: no dark fringe)
d = ImageDraw.Draw(img)
rnd = random.Random(4122026)

def shoot(x0, y0, ang, length, base, width, needles=True, depth=0):
    """a shoot: a slightly drooping line with needles both sides; side shoots off the main ones"""
    pts = []
    n = 24
    for i in range(n + 1):
        t = i / n
        a = ang + 0.22 * t * t                         # (curls a little toward its tip)
        if i == 0: x, y = x0, y0
        else: x, y = pts[-1][0] + math.cos(a) * length / n, pts[-1][1] + math.sin(a) * length / n
        pts.append((x, y, a))
    twig = tuple(int(c * 0.55) for c in base)
    d.line([(p[0], p[1]) for p in pts], fill=twig + (255,), width=max(3, int(width)))
    if needles:
        for i, (x, y, a) in enumerate(pts[1:], 1):
            t = i / n
            nl = length * (0.2 - 0.1 * t) * rnd.uniform(0.85, 1.15)
            for sgn in (-1, 1):
                na = a + sgn * rnd.uniform(0.55, 0.85) + 0.25
                lit = tuple(min(255, int(c * (1.22 if sgn < 0 else 0.86) + rnd.uniform(-5, 5))) for c in base)
                d.line([(x, y), (x + math.cos(na) * nl, y + math.sin(na) * nl)], fill=lit + (255,), width=max(5, int(width * 0.6)))
    if depth == 0:
        for k in range(1, 7):
            t = k / 7.5
            x, y, a = pts[int(t * n)]
            for sgn in (-1, 1):
                shoot(x, y, a + sgn * rnd.uniform(0.6, 0.9), length * (0.42 - 0.25 * t) * rnd.uniform(0.85, 1.1), base, width * 0.7, True, 1)

for cell, tint in enumerate(TINTS):
    ox, oy = (cell % 2) * C, (cell // 2) * C
    cx0, cy0 = ox + C / 2, oy + C / 2
    # a tuft: six to eight sprays out from the cell's middle (a card reads as a needle mass, like the leaf cards'
    # round clusters, not one thin frond); the back ones darker; every tip kept inside the cell
    k = rnd.randint(6, 8)
    a0 = rnd.uniform(0, 2 * math.pi)
    for j in range(k):
        a = a0 + j * 2 * math.pi / k + rnd.uniform(-0.4, 0.4)
        dark = 0.82 if j % 2 else 1.0
        base = tuple(int(c * dark) for c in tint)
        shoot(cx0 - math.cos(a) * C * 0.04, cy0 - math.sin(a) * C * 0.04, a, C * rnd.uniform(0.24, 0.38), base, 16)

img = img.resize((S // 2, S // 2), Image.LANCZOS)
img.save(out)
print('WROTE', out, img.size)
