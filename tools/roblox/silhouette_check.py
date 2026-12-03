# the SILHOUETTE CHECK (owner, 3 Dec 2026: "do the silhouette method which is overlaying something over the references
# until it's almost a perfect match"): our model's render laid over a reference at the same angle, the best fit found,
# and the match scored. a critic agent then judges the overlay (docs: roblox/docs/SILHOUETTE-CHECK.md).
#
# WHAT A REFERENCE MAY BE (main's IP call, 3 Dec): a real-world gun photo or OUR OWN concept sheet. Rivals images are for
# style only (proportions, chunkiness, bevel size, where detail goes): this tool refuses any reference whose path or
# name says rivals, so no Rivals model is ever traced or matched near-exactly (references-are-examples).
#
#   py -3.13 tools/roblox/silhouette_check.py --ours render.png --ref concept.png [--ref-crop x0,y0,x1,y1]
#       [--ours-crop ...] [--flip] [--tol 38] [--fill-holes] [--out <prefix>]
#   -> <prefix>_overlay.png (reference only = cyan, ours only = magenta, both = grey), <prefix>.json (the scores)
#
# masks: the alpha channel if the picture has one, else everything not the border's colour (within --tol). the fit:
# ours scaled to the reference's length and centred, then a search over scale, shift and a few degrees of turn for the
# best IoU. scores: IoU (overlap / union), the outline distance (mean and 95th percentile, % of the reference's
# length), and where ours is too fat (extra) or too thin (missing), % of the reference's area.
import argparse, json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw

SIDE = 640  # the working canvas (px across the reference's length)

def refuse_style_only(path: str):
    low = path.replace('\\', '/').lower()
    if 'rivals' in low:
        sys.exit('REFUSED: %s looks like a Rivals reference. Rivals images are for STYLE only (proportions, chunkiness, '
                 'bevels, where detail goes); match silhouettes against real-world guns or our own concept sheets.' % path)

def load_mask(path: str, crop, tol: float, fill_holes: bool) -> np.ndarray:
    im = Image.open(path)
    if crop: im = im.crop(crop)
    im = im.convert('RGBA')
    big = max(im.size)
    if big > 1400: im = im.resize((round(im.size[0] * 1400 / big), round(im.size[1] * 1400 / big)), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    alpha = a[..., 3]
    if alpha.min() < 200:
        m = alpha > 128
    else:
        rgb = a[..., :3]
        border = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]])
        bg = np.median(border, axis=0)
        m = np.sqrt(((rgb - bg) ** 2).sum(-1)) > tol
    m = open_close(m)
    if fill_holes:
        m = ~flood_from_border(~m)
    return keep_big(m)

def shift(m, dy, dx):
    out = np.zeros_like(m)
    h, w = m.shape
    ys, yd = (slice(0, h - dy), slice(dy, h)) if dy >= 0 else (slice(-dy, h), slice(0, h + dy))
    xs, xd = (slice(0, w - dx), slice(dx, w)) if dx >= 0 else (slice(-dx, w), slice(0, w + dx))
    out[yd, xd] = m[ys, xs]
    return out

def dilate(m):
    return m | shift(m, 1, 0) | shift(m, -1, 0) | shift(m, 0, 1) | shift(m, 0, -1)

def erode(m):
    return m & shift(m, 1, 0) & shift(m, -1, 0) & shift(m, 0, 1) & shift(m, 0, -1)

def open_close(m):
    return erode(dilate(dilate(erode(m))))  # (specks off, hairline gaps shut)

def flood_from_border(cand):
    reach = np.zeros_like(cand)
    reach[0], reach[-1], reach[:, 0], reach[:, -1] = cand[0], cand[-1], cand[:, 0], cand[:, -1]
    while True:
        nxt = dilate(reach) & cand
        if (nxt == reach).all(): return reach
        reach = nxt

def keep_big(m):
    # drop specks: keep pixels whose 9x9 neighbourhood is at least a fifth filled (cheap, no labelling library)
    f = m.astype(np.float32)
    c = np.cumsum(np.cumsum(np.pad(f, ((5, 4), (5, 4))), 0), 1)
    s = c[9:, 9:] - c[:-9, 9:] - c[9:, :-9] + c[:-9, :-9]
    return m & (s >= 16)

def bbox(m):
    ys, xs = np.nonzero(m)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1

def place(m, scale, rot_deg, cx, cy, W, H):
    """m (bool) turned by rot about its bbox centre, scaled, its centre put at (cx, cy) on a W x H canvas"""
    x0, y0, x1, y1 = bbox(m)
    im = Image.fromarray((m[y0:y1, x0:x1] * 255).astype(np.uint8))
    im = im.resize((max(1, round((x1 - x0) * scale)), max(1, round((y1 - y0) * scale))), Image.BILINEAR)
    if abs(rot_deg) > 1e-6: im = im.rotate(rot_deg, resample=Image.BILINEAR, expand=True)
    can = Image.new('L', (W, H), 0)
    can.paste(im, (round(cx - im.size[0] / 2), round(cy - im.size[1] / 2)))
    return np.asarray(can) > 127

def outline(m):
    return m & ~erode(m)

def outline_dist(a, b, n=1600):
    pa, pb = np.argwhere(outline(a)), np.argwhere(outline(b))
    if len(pa) == 0 or len(pb) == 0: return float('inf'), float('inf')
    rng = np.random.default_rng(7)
    if len(pa) > n: pa = pa[rng.choice(len(pa), n, replace=False)]
    if len(pb) > 4 * n: pb = pb[rng.choice(len(pb), 4 * n, replace=False)]
    d = []
    for i in range(0, len(pa), 200):
        dd = np.sqrt(((pa[i:i + 200, None, :] - pb[None, :, :]) ** 2).sum(-1)).min(1)
        d.append(dd)
    d = np.concatenate(d)
    return float(d.mean()), float(np.percentile(d, 95))

def iou(a, b):
    u = (a | b).sum()
    return float((a & b).sum() / u) if u else 0.0

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ours', required=True); ap.add_argument('--ref', required=True)
    ap.add_argument('--ref-crop'); ap.add_argument('--ours-crop')
    ap.add_argument('--flip', action='store_true', help='mirror ours left-right first')
    ap.add_argument('--tol', type=float, default=38)
    ap.add_argument('--fill-holes', action='store_true', help='count enclosed holes as solid (both pictures)')
    ap.add_argument('--out', default=None)
    a = ap.parse_args()
    refuse_style_only(a.ref)
    crop = lambda s: tuple(int(v) for v in s.split(',')) if s else None
    ref = load_mask(a.ref, crop(a.ref_crop), a.tol, a.fill_holes)
    ours = load_mask(a.ours, crop(a.ours_crop), a.tol, a.fill_holes)
    # the reference on the working canvas, its length = SIDE
    rx0, ry0, rx1, ry1 = bbox(ref)
    rs = SIDE / (rx1 - rx0)
    W, H = round(SIDE * 1.3), round((ry1 - ry0) * rs + SIDE * 0.3)
    R = place(ref, rs, 0, W / 2, H / 2, W, H)
    rc = np.argwhere(R).mean(0)

    def fit(m):
        ox0, oy0, ox1, oy1 = bbox(m)
        base = SIDE / (ox1 - ox0)
        def fitted(s, rot):
            # ours at this scale and turn, its centre of mass on the reference's
            O0 = place(m, base * s, rot, W / 2, H / 2, W, H)
            oc = np.argwhere(O0).mean(0) if O0.any() else rc
            return O0, int(round(rc[1] - oc[1])), int(round(rc[0] - oc[0]))
        best = (-1, None)
        # coarse then fine: scale, turn, then the shift around the centres of mass (a shift is cheap: no re-render)
        for s in np.linspace(0.85, 1.15, 7):
            for rot in range(-30, 31, 3):
                O0, bx, by = fitted(s, rot)
                for dx in range(-48, 49, 16):
                    for dy in range(-48, 49, 16):
                        v = iou(R, shift(O0, by + dy, bx + dx))
                        if v > best[0]: best = (v, (s, rot, bx + dx, by + dy))
        s0, r0, x0, y0 = best[1]
        for s in np.linspace(s0 - 0.03, s0 + 0.03, 7):
            for rot in np.linspace(r0 - 1.5, r0 + 1.5, 7):
                O0, bx, by = fitted(s, rot)
                for dx in range(x0 - bx - 10, x0 - bx + 11, 2):
                    for dy in range(y0 - by - 10, y0 - by + 11, 2):
                        v = iou(R, shift(O0, by + dy, bx + dx))
                        if v > best[0]: best = (v, (s, rot, bx + dx, by + dy))
        s, rot, dx, dy = best[1]
        return best[0], s, rot, dx, dy, shift(place(m, base * s, rot, W / 2, H / 2, W, H), dy, dx)

    # both ways round unless --flip says which (a render can face either way)
    tries = [(True, ours[:, ::-1])] if a.flip else [(False, ours), (True, ours[:, ::-1])]
    got = max(((fl,) + fit(m) for fl, m in tries), key=lambda t: t[1])
    a.flip, _, s, rot, dx, dy, O = got
    md, p95 = outline_dist(O, R)
    area = R.sum()
    res = {
        'ours': a.ours, 'ref': a.ref, 'ref_crop': a.ref_crop, 'flip': a.flip,
        'iou': round(iou(R, O), 4),
        'outline_mean_pct': round(100 * md / SIDE, 2), 'outline_p95_pct': round(100 * p95 / SIDE, 2),
        'extra_pct': round(100 * float((O & ~R).sum()) / area, 2), 'missing_pct': round(100 * float((R & ~O).sum()) / area, 2),
        'fit': {'scale': round(float(s), 4), 'turn_deg': round(float(rot), 2), 'dx_px': dx, 'dy_px': dy},
    }
    res['band'] = ('near-match' if res['iou'] >= 0.92 and res['outline_p95_pct'] <= 2.0 else
                   'close' if res['iou'] >= 0.85 and res['outline_p95_pct'] <= 4.0 else 'off')
    prefix = a.out or os.path.splitext(a.ours)[0] + '_silhouette'
    img = np.zeros((H, W, 3), np.uint8); img[:] = (24, 26, 32)
    img[R & ~O] = (40, 220, 235)   # reference only: cyan (ours is too thin here)
    img[O & ~R] = (235, 60, 200)   # ours only: magenta (ours is too fat here)
    img[R & O] = (150, 152, 160)
    pic = Image.fromarray(img)
    d = ImageDraw.Draw(pic)
    d.text((10, 8), 'IoU %.3f   outline mean %.2f%%  p95 %.2f%%   extra %.1f%%  missing %.1f%%   [%s]' % (
        res['iou'], res['outline_mean_pct'], res['outline_p95_pct'], res['extra_pct'], res['missing_pct'], res['band']),
        fill=(235, 235, 235))
    d.text((10, H - 18), 'cyan = reference only (too thin)   magenta = ours only (too fat)   grey = both', fill=(200, 200, 200))
    pic.save(prefix + '_overlay.png')
    json.dump(res, open(prefix + '.json', 'w'), indent=1)
    print(json.dumps(res))

if __name__ == '__main__':
    main()
