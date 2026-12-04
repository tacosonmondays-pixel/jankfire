# The blast's smoke (vfx session, 4 Dec 2026; main: Fx.explosion's soot "reads as a single round grey ball"): the owner's
# VFX Designer 2.0 pack's painted smoke flipbooks (full licence; the pack stays in the vault), lit for a blast:
#   puff_a  smoke/smoke_soft_sheet (a puff that billows out and thins), 4x4 one-shot
#   puff_b  smoke/smoke_puff_sheet (a rounder puff, the same life), 4x4 one-shot
#   haze    earth/../smoke/ground_dust_sheet (low dust rolling along the floor), 4x4 one-shot
# The puffs get a light from above baked in: each frame's top lit (1.0) with a rim of light on its upper edges, its underside in shade (0.32), the painting's
# own density on top, so a puff kept upright (Rotation +-12 in game) reads sunlit on top, dark below. White to grey,
# alpha from the painting's brightness; the emitters tint them. usage: py -3.14 -E -P blast_smoke.py <out dir>
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

L = r'C:\Users\soup2\Documents\JANKFIRE Vault\Assets\bought\vfx-designer-2.0\VFX-Designer\vfx-designer\assets\library\smoke'
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)


def sheet_cells(path, n=4):
    g = np.asarray(Image.open(os.path.join(L, path)).convert('L'), float) / 255
    c = g.shape[0] // n
    return [g[r * c:(r + 1) * c, k * c:(k + 1) * c] for r in range(n) for k in range(n)], c


def lit(cell, lo=0.03, hi=0.62, under=0.32):
    a = np.clip((cell - lo) / (hi - lo), 0, 1) ** 0.9
    m = a > 0.08
    h, w = cell.shape
    yy = np.mgrid[0:h, 0:w][0].astype(float)
    if m.any():
        ys = np.nonzero(m.any(1))[0]
        y0, y1 = ys.min(), ys.max()
        yr = np.clip((yy - y0) / max(1.0, y1 - y0), 0, 1)  # 0 at the puff's top, 1 at its underside
    else:
        yr = yy / h
    dens = ndi.gaussian_filter(cell, 2) / (cell.max() + 1e-6)
    shade = (under + (1 - under) * (1 - yr) ** 0.7) * (0.8 + 0.2 * dens)
    # (a rim of light along the upper edges: where the puff ends going up)
    rim = np.clip(a - ndi.shift(a, (6, 0), order=1, mode='constant'), 0, 1)
    shade = shade + 0.3 * ndi.gaussian_filter(rim, 1.5)
    rgb = np.clip(shade, 0, 1)[..., None] * 255 * np.ones(3)
    # (no edge within 4 px of a cell)
    a[:4] = 0; a[-4:] = 0; a[:, :4] = 0; a[:, -4:] = 0
    return np.dstack([rgb, a * 255])


def flat(cell, lo=0.03, hi=0.55):
    a = np.clip((cell - lo) / (hi - lo), 0, 1) ** 0.9
    a[:4] = 0; a[-4:] = 0; a[:, :4] = 0; a[:, -4:] = 0
    rgb = (0.86 + 0.14 * cell / (cell.max() + 1e-6))[..., None] * 255 * np.ones(3)
    return np.dstack([rgb, a * 255])


def build(name, cells, c, fn):
    out = np.zeros((c * 4, c * 4, 4))
    for i, cell in enumerate(cells):
        r, k = divmod(i, 4)
        out[r * c:(r + 1) * c, k * c:(k + 1) * c] = fn(cell)
    im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA')
    # (alpha-bleed: invisible pixels take the nearest visible colour, so no dark fringe)
    arr = np.asarray(im).copy()
    vis = arr[..., 3] > 8
    if vis.any():
        idx = ndi.distance_transform_edt(~vis, return_distances=False, return_indices=True)
        arr[..., :3] = arr[idx[0], idx[1], :3]
    im = Image.fromarray(arr, 'RGBA')
    im.save(os.path.join(OUT, name + '.png'))
    print(name, im.size, os.path.getsize(os.path.join(OUT, name + '.png')) // 1024, 'KB')


a, c = sheet_cells('smoke_soft_sheet.png')
build('vfx_blast_puff_a_4x4', a, c, lit)
b, c = sheet_cells('smoke_puff_sheet.png')
build('vfx_blast_puff_b_4x4', b, c, lit)
h, c = sheet_cells('ground_dust_sheet.png')
build('vfx_blast_haze_4x4', h, c, flat)

# a preview: each sheet on a mid grey, tinted the blast's smoke grey
pv = Image.new('RGB', (3 * 520, 520), (126, 130, 138))
for i, n in enumerate(['vfx_blast_puff_a_4x4', 'vfx_blast_puff_b_4x4', 'vfx_blast_haze_4x4']):
    im = Image.open(os.path.join(OUT, n + '.png')).convert('RGBA').resize((512, 512), Image.LANCZOS)
    r_, g_, b_, a_ = im.split()
    tint = (150, 146, 140)
    im = Image.merge('RGBA', (r_.point(lambda v: v * tint[0] // 255), g_.point(lambda v: v * tint[1] // 255), b_.point(lambda v: v * tint[2] // 255), a_))
    base = Image.new('RGBA', (512, 512), (126, 130, 138, 255))
    base.alpha_composite(im)
    pv.paste(base.convert('RGB'), (i * 520 + 4, 4))
pv.save(os.path.join(OUT, 'blast_smoke_preview.png'))
