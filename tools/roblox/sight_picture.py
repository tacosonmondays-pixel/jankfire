# The aimed sight picture, read from fp_audit.py --ads renders (12 Dec 2026, the owner: "some of the aimdown signs on the
# base guns like the smg are hard to see through"). Render first (Blender, the alpha is the gun, --ids adds a flat
# colour per piece):
#   blender -b --factory-startup -P tools/roblox/fp_audit.py -- <dir> --size 1920x1080 --ads [--ids] <key ...>
#   py tools/roblox/sight_picture.py <dir> <key ...>
# Per gun, in % of the screen WIDTH (16:9, the crosshair at the middle):
#   cover    the share of the screen the gun covers
#   rows     going out from the crosshair along the rows 0.2 % and 0.6 % above it: c = clear (the hole / notch / sky),
#            S = solid (a ring wall, a notch block's ear). A ring gun reads c<half opening> S<wall> c..., a notch gun
#            c<half notch> S<ear> c...
#   column   (with an _ids render) the pieces met going down the centre column from 3 % above the crosshair, where they
#            start: the front post's tip should be the first solid at +0.00, with clear sky above it
#   zoom.jpg each gun's middle at 1:1 and x4 with the crosshair marked
# Rivals' targets (vault Research/Rivals sights.md): a rear ring 12-13 % wide, its wall 0.10-0.15 of that, the opening
# at least 0.75 of it; a notch block 7-16 % wide, its top on the crosshair line, the notch about 0.3 of its width; the
# post's tip on the crosshair with light either side; the gun under ~13.5 % cover.
import sys, os
import numpy as np
from PIL import Image, ImageDraw

D = sys.argv[1]; keys = sys.argv[2:]
BG = (158, 168, 189)


def srgb(c):
    c = c / 255.0
    return 255 * np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def legend():
    """fp_audit --ids prints 'IDS key piece r g b' (linear); keep that output in <dir>/ids.txt"""
    leg = {}
    p = os.path.join(D, 'ids.txt')
    if not os.path.exists(p): return leg
    for l in open(p):
        q = l.split()
        if len(q) == 6 and q[0] == 'IDS':
            leg.setdefault(q[1], []).append((q[2].split('__p')[0].split('__s')[0], srgb(np.array([int(x) for x in q[3:6]], float))))
    return leg


def runs(seq, W):
    r, cur, n = [], seq[0], 0
    for v in seq[1:]:
        if v == cur: n += 1
        else: r.append(('S' if cur else 'c') + '%.2f' % (100 * n / W)); cur, n = v, 1
    r.append(('S' if cur else 'c') + '%.2f' % (100 * n / W))
    return ' '.join(r[:4])


LEG = legend()
tiles = []
for key in keys:
    im = Image.open(os.path.join(D, key + '_ads.png')).convert('RGBA')
    a = np.asarray(im)[:, :, 3] > 40
    H, W = a.shape; cy, cx = H // 2, W // 2
    print('%-12s cover %5.1f' % (key, 100 * a.mean()))
    for up in (0.2, 0.6):
        y = cy - int(W * up / 100)
        print('    row %.1f above   right: %-32s left: %s' % (up, runs(a[y, cx:], W), runs(a[y, cx::-1], W)))
    ip = os.path.join(D, key + '_ads_ids.png')
    if key in LEG and os.path.exists(ip):
        ids = np.asarray(Image.open(ip).convert('RGBA')).astype(float)
        def who(px):
            best = min(LEG[key], key=lambda e: np.abs(e[1] - px[:3]).sum())
            return best[0] if np.abs(best[1] - px[:3]).sum() < 40 else '?'
        col, last = [], None
        for y in range(cy - int(W * 0.03), cy + int(W * 0.03)):
            n = who(ids[y, cx]) if ids[y, cx, 3] > 128 else 'sky'
            if n != last: col.append('%s@%+.2f' % (n, 100 * (y - cy) / W)); last = n
        print('    column', ' '.join(col))
    bg = Image.new('RGBA', im.size, BG + (255,)); bg.alpha_composite(im)
    full = bg.convert('RGB')
    for name, half in (('', 240), (' x4', 60)):
        z = full.crop((cx - half, cy - half * 9 // 16, cx + half, cy + half * 9 // 16)).resize((480, 270), Image.LANCZOS)
        d = ImageDraw.Draw(z)
        d.line((234, 135, 246, 135), fill=(255, 0, 0)); d.line((240, 129, 240, 141), fill=(255, 0, 0))
        d.text((5, 4), key + name, fill=(255, 255, 0))
        tiles.append(z)
if tiles:
    cols = 4; rows = (len(tiles) + cols - 1) // cols
    sh = Image.new('RGB', (480 * cols, 270 * rows))
    for i, t in enumerate(tiles): sh.paste(t, ((i % cols) * 480, (i // cols) * 270))
    sh.save(os.path.join(D, 'zoom.jpg'), quality=88)
