# The animatic's impact frames (the owner: "the impact frame has to come from the canon of the weapon when it fires ... and
# again when the planet explodes"): the rendered frames of those two beats turned two-tone, black and white swapping each
# frame, with radiating lines from the muzzle (fire) or the planet's centre (boom; the X-burst cut through in the other tone).
#   [STEP=4] py -I impact_frames.py <frames dir>        (reads <frames dir>/impact.json written by deepspace_animatic3.py)
import sys, os, math, random, json
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageChops

D = sys.argv[1]
IMP = json.load(open(os.path.join(D, 'impact.json')))
STEP = int(os.environ.get('STEP', 1))   # frames per black/white swap (4 = gentler on flash-sensitive eyes)


def otsu(g):
    h = g.histogram(); tot = sum(h); sm = sum(i * h[i] for i in range(256)); sb = wb = 0; best = (0, 70)
    for t in range(256):
        wb += h[t]
        if wb == 0: continue
        wf = tot - wb
        if wf == 0: break
        sb += t * h[t]; mb = sb / wb; mf = (sm - sb) / wf; v = wb * wf * (mb - mf) ** 2
        if v > best[0]: best = (v, t)
    return max(28, min(120, best[1]))


runs = {}
for k_, (kind, x, y) in IMP.items(): runs.setdefault(kind, []).append(int(k_))
for kind, frames in runs.items():
    frames.sort()
    for k, f in enumerate(frames):
        p = os.path.join(D, 'f_%04d.png' % f)
        im = Image.open(p).convert('RGB'); W, H = im.size
        _, fx, fy = IMP[str(f)]; cx, cy = fx * W, fy * H
        g = im.convert('L').filter(ImageFilter.GaussianBlur(1.0))
        t = otsu(g); two = g.point(lambda v: 255 if v > t else 0)
        lines = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(lines); rnd = random.Random(f * 7 + 3)
        for n in range(52 if kind == 'boom' else 44):
            a = rnd.uniform(0, 2 * math.pi); w_ = rnd.uniform(0.005, 0.028); r0 = rnd.uniform(0.07, 0.2) * W * (1.0 + 0.6 * k / max(1, len(frames) - 1)); r1 = 1.6 * W
            pts = [(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + r1 * math.cos(a - w_), cy + r1 * math.sin(a - w_)),
                   (cx + r1 * math.cos(a + w_), cy + r1 * math.sin(a + w_))]
            dr.polygon(pts, fill=255)
        out = Image.composite(Image.new('L', (W, H), 255), two, lines)
        if kind == 'boom':
            # the X-burst: two tapered streaks crossing at the centre, growing over the beat, cut in the other tone
            xs = Image.new('L', (W, H), 0); dx = ImageDraw.Draw(xs); u = (k + 1) / len(frames)
            L_ = W * (0.25 + 0.75 * u); w0 = W * (0.035 - 0.012 * u)
            for ang in (35, -35, 215, 145):
                a = math.radians(ang); ca, sa = math.cos(a), -math.sin(a); nx, ny = -sa, ca
                dx.polygon([(cx + nx * w0, cy + ny * w0), (cx + ca * L_, cy + sa * L_), (cx - nx * w0, cy - ny * w0)], fill=255)
            out = ImageChops.logical_xor(out.convert('1'), xs.convert('1')).convert('L')
        if (k // STEP) % 2 == 0: out = ImageOps.invert(out)
        out.convert('RGB').save(p)
        print('IMPACT', kind, f, (int(cx), int(cy)), 'thr', t)
