# Angel feathers and sakura petals, redrawn in our style from public-domain / CC0 art (vfx session, 4 Dec 2026; the
# owner: "If it doesn't fit our style try to overlay and copy it in ours?" and "For angel skins make the white with glow
# particles and angelic looking!!"). The sources stay in the vault (References/textures-cc0/, LICENCE.md each); only
# the silhouettes are traced here, everything is repainted:
#   ANGEL FEATHER  soft painted white (a cool shade on the far vane and toward the quill, the art's own barbs as a faint
#                  painted texture, a soft highlight), the shaft, a faint warm-gold rim, and a soft warm halo baked
#                  round it (the glow; LightEmission makes it shine). Pointed tips only (the angel-wing rule: no ovals)
#   GOLD FEATHER   the gold plume (F6) repainted in our gold ramp with the halo: the rare / top-tier highlight
#   SAKURA PETAL   flat near-white (the emitters tint it pink) with one accent (a deeper tone at the base), a navy ink
#                  edge (#1c2540) and a soft painted highlight toward the notch
# Each comes as a single sprite (a drop-in for vfx_feather / vfx_petal: same framing, the feather 0.88 of the height
# tip up, the petal 0.8 notch up), a 2x2 sheet of variants (FlipbookMode Random, framerate 0) and a 4x4 flutter (the
# piece turning about its long axis, its back a shade darker: FlipbookMode Loop).
# usage: py -3.14 -I feathers_petals.py <vault References/textures-cc0> <B1 petal renders dir> <out dir>
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

SRC, PETALS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
INK = np.array([28, 37, 64], float)
GOLD_RIM = np.array([255, 206, 120], float)
HALO = np.array([255, 240, 206], float)


# ---------------------------------------------------------------- loading and framing
def upright(im, flip=False):
    """turn a piece so its long axis is vertical (principal axis of its alpha); flip puts the other end up"""
    a = np.asarray(im.getchannel('A'), float) / 255
    ys, xs = np.nonzero(a > 0.5)
    cx, cy = xs.mean(), ys.mean()
    cov = np.cov(np.vstack([xs - cx, ys - cy]))
    w, v = np.linalg.eigh(cov)
    major = v[:, np.argmax(w)]
    ang = math.degrees(math.atan2(major[1], major[0]))  # image angle of the long axis (y down)
    im = im.rotate(ang - 90 if not flip else ang + 90, resample=Image.BICUBIC, expand=True)
    return im.crop(im.getchannel('A').getbbox())


def tip_up(im):
    """the narrow, pointed end up: the end whose last 12 % holds less of the area"""
    a = np.asarray(im.getchannel('A'), float)
    h = a.shape[0]
    top, bot = a[: int(h * 0.12)].sum(), a[int(h * 0.88):].sum()
    return im if top <= bot else im.rotate(180)


def quill_down(im):
    """a feather's quill (a long thin stem) at the bottom: the end with the narrower last 15 %"""
    a = np.asarray(im.getchannel('A'), float) > 128
    h = a.shape[0]
    wt = a[: int(h * 0.15)].sum(1).mean()
    wb = a[int(h * 0.85):].sum(1).mean()
    return im if wb <= wt else im.rotate(180)


def frame(im, size, frac):
    """scale so the longer side is frac of size, centred on a transparent square"""
    s = size * frac / max(im.width, im.height)
    im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    c = Image.new('RGBA', (size, size), (255, 255, 255, 0))
    c.alpha_composite(im, ((size - im.width) // 2, (size - im.height) // 2))
    return c


def arrays(im):
    a = np.asarray(im.getchannel('A'), float) / 255
    rgb = np.asarray(im.convert('RGB'), float) / 255
    L = rgb @ np.array([0.299, 0.587, 0.114])
    # a crisp, smooth silhouette (an upscaled small source gets soft edges: re-sharpen them)
    a = ndi.gaussian_filter(a, 0.8)
    a = np.clip((a - 0.5) * 3 + 0.5, 0, 1)
    return a, L


def to_image(rgb, a):
    out = np.dstack([np.clip(rgb, 0, 255), np.clip(a, 0, 1) * 255]).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')


def row_axis(a):
    """per row: the piece's middle and half-width (for the shaft and the vane shading)"""
    h, w = a.shape
    cx = np.full(h, w / 2.0); hw = np.ones(h)
    xs = np.arange(w)
    for y in range(h):
        r = a[y] > 0.5
        if r.any():
            cx[y] = xs[r].mean(); hw[y] = max(1.0, (xs[r].max() - xs[r].min()) / 2)
    # the middle as a smooth curve (a quadratic through the rows: notches and splits shift a row's middle, and a
    # row-by-row shaft wobbled)
    rows = np.nonzero(a.max(1) > 0.5)[0]
    if len(rows) > 8:
        c = np.polyfit(rows, cx[rows], 2)
        cx = np.polyval(c, np.arange(h))
    hw = ndi.gaussian_filter1d(hw, 6)
    return cx, hw


# ---------------------------------------------------------------- the angel feather
def angel(im, size, frac=0.82, gold=False, detail_k=0.35, splits=None):
    W = size * 2  # (painted at twice the size, brought down at the end)
    im = frame(im, W, frac)
    a, L = arrays(im)
    h, w = a.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    cx, hw = row_axis(a)
    ys = np.nonzero(a.max(1) > 0.5)[0]
    y0, y1 = ys.min(), ys.max()
    # splits: a few thin cuts in from the edge, slanting up toward the tip (a smooth lance read as a leaf)
    if splits:
        img = Image.fromarray((a * 255).astype(np.uint8), 'L')
        dr = ImageDraw.Draw(img)
        span = y1 - y0
        for vv, side in splits:
            y = int(y0 + vv * span)
            ex = cx[y] + side * hw[y] * 1.05
            ix = cx[y] + side * hw[y] * 0.35
            iy = y - span * 0.05
            wd = W * 0.007
            dr.polygon([(ex, y - wd * 2.2), (ex, y + wd * 2.2), (ix, iy)], fill=0)
        a = np.asarray(img, float) / 255
        cx, hw = row_axis(a)
    u = (xx - cx[:, None]) / hw[:, None]  # -1..1 across the vane
    v = np.clip((yy - y0) / max(1, y1 - y0), 0, 1)  # 0 at the tip, 1 at the quill
    # the art's own barbs, as a faint painted texture (high-pass of its luminance inside the piece, scaled by its 98th
    # percentile so a few hard lines don't flatten the rest)
    det = (L - ndi.gaussian_filter(L, W * 0.01)) * (a > 0.5)
    det = np.clip(det / (np.percentile(np.abs(det[a > 0.5]), 98) + 1e-6), -1, 1)
    tone = 0.985 - 0.11 * np.clip(u, 0, 1) ** 1.3 - 0.07 * v ** 2 + detail_k * 0.2 * det
    # the shaft: a fine darker line down the middle, fading out toward the tip
    sw = W * 0.005
    shaft = np.exp(-((xx - cx[:, None]) ** 2) / (2 * sw * sw)) * np.clip((v - 0.06) / 0.2, 0, 1)
    tone -= 0.2 * shaft
    # a soft highlight on the near vane, upper half
    hl = np.exp(-(((u + 0.45) / 0.35) ** 2 + ((v - 0.32) / 0.22) ** 2))
    tone = tone + 0.05 * hl
    t = np.clip(tone, 0, 1)[..., None]
    if gold:
        dark, light = np.array([196, 132, 40.0]), np.array([255, 232, 150.0])
        rgb = dark + (light - dark) * np.clip((t - 0.6) / 0.4, 0, 1)
    else:
        shade, white = np.array([206, 214, 234.0]), np.array([255, 255, 255.0])
        rgb = shade + (white - shade) * np.clip((t - 0.78) / 0.22, 0, 1)
    # the rim: a faint warm-gold edge just inside the silhouette (gold's own: a lighter rim)
    inner = ndi.binary_erosion(a > 0.5, iterations=max(2, int(W * 0.004)))
    edge = np.clip(a - inner, 0, 1)
    edge = ndi.gaussian_filter(edge, 0.7)
    rimc = np.array([255, 246, 200.0]) if gold else GOLD_RIM
    rgb = rgb * (1 - 0.6 * edge[..., None]) + rimc * 0.6 * edge[..., None]
    # the halo: a soft warm glow round it, under the body
    halo = ndi.gaussian_filter(a, W * 0.03)
    halo = np.clip(halo * 1.4, 0, 1) * 0.42
    hc = np.array([255, 226, 150.0]) if gold else HALO
    A = a + halo * (1 - a)
    rgb = (rgb * a[..., None] + hc * (halo * (1 - a))[..., None]) / np.maximum(A, 1e-4)[..., None]
    out = to_image(rgb, A)
    return out.resize((size, size), Image.LANCZOS)


# ---------------------------------------------------------------- the sakura petal
def petal(im, size, frac=0.8, rot=0):
    W = size * 2
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True); im = im.crop(im.getchannel('A').getbbox())
    im = frame(im, W, frac)
    a, L = arrays(im)
    h, w = a.shape
    body = a > 0.5
    # the base (the narrow end, away from the notch): the far end of the piece from its widest part. The petal's
    # base is where its distance-from-edge field is smallest along its long axis: take the point of the outline
    # furthest from the notch side, approximated by the lowest point of an upright petal (rot keeps notch up)
    ys, xs = np.nonzero(body)
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    # the base: the narrow end of the petal's long axis (the notch end is the wide one)
    mx, my = xs.mean(), ys.mean()
    cov = np.cov(np.vstack([xs - mx, ys - my]))
    ev, evec = np.linalg.eigh(cov)
    ax = evec[:, np.argmax(ev)]
    proj = (xs - mx) * ax[0] + (ys - my) * ax[1]
    lo, hi = proj.min(), proj.max()
    nlo = (proj < lo + 0.15 * (hi - lo)).sum()
    nhi = (proj > hi - 0.15 * (hi - lo)).sum()
    end = (proj < lo + 0.02 * (hi - lo)) if nlo < nhi else (proj > hi - 0.02 * (hi - lo))
    bx, by = xs[end].mean(), ys[end].mean()
    span = max(1.0, hi - lo)
    up = np.array([mx - bx, my - by]); up /= np.linalg.norm(up) + 1e-6  # base toward the middle
    d = np.hypot(yy - by, xx - bx) / span  # 0 at the base
    # the accent: a deeper tone rising from the base, eased out over most of the petal (a narrow band read as a smudge),
    # and a few faint veins fanning out from the base
    g = np.clip((0.62 - d) / 0.5, 0, 1)
    accent = g * g * (3 - 2 * g)
    rx, ry = xx - bx, yy - by
    ang = np.arctan2(rx * up[1] - ry * up[0], rx * up[0] + ry * up[1])  # 0 along the petal from its base
    veins = sum(np.exp(-((ang - a0) ** 2) / (2 * 0.018 ** 2)) for a0 in (-0.42, -0.2, 0.0, 0.2, 0.42))
    veins = veins * np.clip(d / 0.1, 0, 1) * np.clip((0.7 - d) / 0.3, 0, 1)
    tone = 0.97 - 0.14 * accent - 0.05 * veins
    hx, hy = bx + up[0] * span * 0.68 - up[1] * span * 0.1, by + up[1] * span * 0.68 + up[0] * span * 0.1
    hl = np.exp(-(((yy - hy) / (span * 0.18)) ** 2 + ((xx - hx) / (span * 0.18)) ** 2))
    tone = np.minimum(1.0, tone + 0.05 * hl)
    rgb = np.repeat(np.clip(tone, 0, 1)[..., None] * 255, 3, axis=2)
    # the ink edge: a thin navy line round it
    inner = ndi.binary_erosion(body, iterations=max(2, int(W * 0.012)))
    edge = ndi.gaussian_filter(np.clip(a - inner, 0, 1), 0.8)
    rgb = rgb * (1 - 0.85 * edge[..., None]) + INK * 0.85 * edge[..., None]
    out = to_image(rgb, a)
    return out.resize((size, size), Image.LANCZOS)


# ---------------------------------------------------------------- sheets
def sheet(cells, n, size):
    c = size // n
    out = Image.new('RGBA', (size, size), (255, 255, 255, 0))
    for i, im in enumerate(cells):
        r, k = divmod(i, n)
        out.alpha_composite(im.resize((c, c), Image.LANCZOS), (k * c, r * c))
    return out


def flutter(im, n=16, back=0.9, sway=7):
    """the piece turning about its long (vertical) axis: its width x |cos|, its back (cos < 0) mirrored and a shade
    darker, a little sway; each frame keeps the cell's size"""
    w, h = im.size
    frames = []
    for i in range(n):
        th = 2 * math.pi * i / n
        s = math.cos(th)
        k = max(0.14, abs(s))
        f = im if s >= 0 else im.transpose(Image.FLIP_LEFT_RIGHT)
        if s < 0:
            r, g, b, a = f.split()
            f = Image.merge('RGBA', [c.point(lambda v: int(v * back)) for c in (r, g, b)] + [a])
        sq = f.resize((max(2, round(w * k)), h), Image.LANCZOS)
        c = Image.new('RGBA', (w, h), (255, 255, 255, 0))
        c.alpha_composite(sq, ((w - sq.width) // 2, 0))
        c = c.rotate(sway * math.sin(th * 2), resample=Image.BICUBIC)
        frames.append(c)
    return frames


def edge_alpha(im, n):
    a = np.asarray(im.getchannel('A'))
    c = im.width // n
    worst = 0
    for r in range(n):
        for k in range(n):
            cell = a[r * c:(r + 1) * c, k * c:(k + 1) * c]
            worst = max(worst, cell[:3].max(), cell[-3:].max(), cell[:, :3].max(), cell[:, -3:].max())
    return worst


def bleed(im):
    """transparent pixels take the nearest visible colour (Roblox filters straight alpha: no dark fringe)"""
    a = np.asarray(im.getchannel('A'))
    rgb = np.asarray(im.convert('RGB')).copy()
    vis = a > 8
    if vis.all() or not vis.any(): return im
    idx = ndi.distance_transform_edt(~vis, return_distances=False, return_indices=True)
    rgb = rgb[idx[0], idx[1]]
    return Image.fromarray(np.dstack([rgb, a]).astype(np.uint8), 'RGBA')


def load(p): return Image.open(p).convert('RGBA')


F = os.path.join(SRC, 'feathers')
f7 = quill_down(upright(load(os.path.join(F, 'F7-duck-feathers-weirdybeardyman', 'ducklingfeather3.png'))))
f7b = quill_down(upright(load(os.path.join(F, 'F7-duck-feathers-weirdybeardyman', 'duckfeather2.png'))))
f1 = quill_down(upright(load(os.path.join(F, 'F1-silver-feather-GDJ', 'silver-feather.png'))))
f3 = quill_down(upright(load(os.path.join(F, 'F3-prismatic-feather-5-GDJ', 'prismatic-feather-5.png'))))
f5 = tip_up(upright(load(os.path.join(F, 'F5-silver-feather-way21', 'plume_argent.png'))))
f6 = tip_up(upright(load(os.path.join(F, 'F6-gold-feather-way21', 'plume_or.png'))))

out = {}
out['angel_feather'] = angel(f7, 512, 0.84)  # (the drop-in: the notched duckling shape, pointed)
SPLITS = [(0.36, 1), (0.52, -1), (0.66, 1)]
cells = [angel(f7, 512), angel(f1, 512, detail_k=0.8, splits=SPLITS), angel(f3, 512, detail_k=0.8, splits=[(0.42, -1), (0.6, 1)]),
         angel(f5, 512, detail_k=0.8)]
out['angel_feathers_2x2'] = sheet(cells, 2, 1024)
out['angel_feather_flutter_4x4'] = sheet(flutter(angel(f7, 256 * 2)), 4, 1024)
out['gold_feather'] = angel(f6, 512, 0.84, gold=True, detail_k=0.9)

P = PETALS
p1 = load(os.path.join(P, 'b1__path4721.png'))  # notched, upright
side = [load(os.path.join(P, 'b1__path%s.png' % n)) for n in ('4736', '4738', '4734')]
out['sakura_petal'] = petal(p1, 256)
pcells = [petal(p1, 512)] + [petal(s, 512, 0.78) for s in side]
out['sakura_petals_2x2'] = sheet(pcells, 2, 1024)
out['sakura_petal_flutter_4x4'] = sheet(flutter(petal(p1, 512), back=0.86, sway=10), 4, 1024)

for name, im in out.items():
    n = 4 if '4x4' in name else 2 if '2x2' in name else 1
    im = bleed(im)
    im.save(os.path.join(OUT, name + '.png'))
    print(name.ljust(28), im.size, 'edge alpha', edge_alpha(im, n), 'KB', os.path.getsize(os.path.join(OUT, name + '.png')) // 1024)
