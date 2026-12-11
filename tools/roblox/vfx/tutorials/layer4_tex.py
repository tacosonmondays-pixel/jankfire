# The four-layer method (11 Dec 2026; the owner sent a TikTok tip via main: draw every effect as four WHITE layers,
# a soft glow, a rim, a mid and a hard core, across 16 frames; tint each layer in game and fire all four on the same
# frame). Our own shapes, drawn from maths with numpy + Pillow (nothing traced, nothing downloaded): white on
# transparent, 4x4 flipbooks (16 frames of 256 px, read left to right, top row first) for a ParticleEmitter with
# FlipbookLayout Grid4x4 + FlipbookMode OneShot, coloured by its Color.
#   l4_glow.png  a soft round bloom: swells fast, fades from frame 2
#   l4_rim.png   a ring with 11 uneven hard spikes thrown outward (a few short ones inward), spikes shrinking as the
#                ring opens
#   l4_mid.png   a thin ring racing out past the rim, broken in four places, thinning as it goes
#   l4_core.png  the hard centre: a solid disc with four needles, gone by frame 8
#   l4_preview.png  the four stacked and tinted three ways (warm, teal, gold) on a dark ground, frames 0-15
#   py -E -P tools/roblox/vfx/tutorials/layer4_tex.py <out dir>
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from bleed import bleed  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(1211)

CELL = 256
SS = 2  # supersampling for clean edges
N = CELL * SS
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
cx = cy = (N - 1) / 2
dx = (xx - cx) / (N / 2)
dy = (yy - cy) / (N / 2)
D = np.sqrt(dx * dx + dy * dy)  # 1 = the cell's edge (the particle's half-width)
ANG = np.arctan2(dy, dx)
PX = 1.0 / (N / 2)  # one supersampled pixel in these units


def sstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def ease_out(t):
    return 1 - (1 - t) ** 3


def angdist(a, b):
    d = (a - b + math.pi) % (2 * math.pi) - math.pi
    return np.abs(d)


def down(a):
    return a.reshape(CELL, SS, CELL, SS).mean(axis=(1, 3))


def glow(f):
    t = f / 15
    r = 0.32 + 0.42 * ease_out(t)
    inten = min(1.0, (f + 1) / 2.0) * (1 - t) ** 1.6
    return inten * np.exp(-((D / r) ** 2) * 2.4) * sstep(1.0, 0.9, D)


RIM_SPIKES = [(a, l, w, inward) for a, l, w, inward in zip(
    np.linspace(0, 2 * math.pi, 11, endpoint=False) + rng.uniform(-0.22, 0.22, 11),
    rng.uniform(0.22, 0.55, 11), rng.uniform(0.06, 0.1, 11), rng.random(11) < 0.3)]


def rim(f):
    t = f / 15
    r = 0.22 + 0.5 * ease_out(t)
    w = 0.045 * (1 - t) ** 2 + 0.006  # (first draw: a thick ring that lingered read as a badge)
    ring = sstep(w + 2 * PX, w, np.abs(D - r))
    spikes = np.zeros_like(D)
    grow = min(1.0, (f + 1) / 2.0)
    for a, l, w0, inward in RIM_SPIKES:
        L = l * grow * (1 - t) ** 1.4
        if L < 0.01:
            continue
        if inward:
            s = (r - D) / (L * 0.45)  # 0 at the ring, 1 at the tip
        else:
            s = (D - r) / L
        half = w0 * (1 - s) * (0.6 + 0.4 * (1 - t))  # radians, tapering to the tip
        inside = (s >= -0.05) & (s <= 1)
        spikes = np.maximum(spikes, np.where(inside, sstep(half + 0.02, half, angdist(ANG, a + 0.05 * t)), 0))
    fade = 1.0 if f < 3 else (1 - (f - 3) / 13) ** 1.8
    return np.clip(np.maximum(ring, spikes), 0, 1) * fade * sstep(1.0, 0.95, D)


MID_GAPS = rng.uniform(0, 2 * math.pi, 4)


def mid(f):
    t = f / 15
    r = 0.16 + 0.78 * ease_out(min(1.0, t * 1.15))
    w = 0.022 * (1 - t) + 0.005
    ring = sstep(w + 2 * PX, w, np.abs(D - r))
    gaps = np.ones_like(D)
    for g in MID_GAPS:
        gaps *= sstep(0.08, 0.2, angdist(ANG, g + 0.3 * t))
    fade = (1 - t) ** 1.6
    return ring * gaps * fade * sstep(1.0, 0.96, D)


def core(f):
    if f > 8:
        return np.zeros_like(D)
    t = f / 8
    rd = 0.2 * (1 - t) ** 0.8
    disc = sstep(rd + 2 * PX, rd, D) if rd > 0.004 else np.zeros_like(D)
    needles = np.zeros_like(D)
    L = 0.62 * (1 - t) ** 1.2
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        s = D / max(L, 1e-3)
        half = 0.09 * (1 - s)
        needles = np.maximum(needles, np.where(s <= 1, sstep(half + 0.015, half, angdist(ANG, a)), 0))
    return np.clip(np.maximum(disc, needles * (1 - t * 0.5)), 0, 1)


LAYERS = {'glow': glow, 'rim': rim, 'mid': mid, 'core': core}
frames = {}
for name, fn in LAYERS.items():
    sheet = np.zeros((CELL * 4, CELL * 4), np.float32)
    cells = []
    for f in range(16):
        a = down(fn(f).astype(np.float32))
        cells.append(a)
        r, c = divmod(f, 4)
        sheet[r * CELL:(r + 1) * CELL, c * CELL:(c + 1) * CELL] = a
    frames[name] = cells
    rgba = np.zeros(sheet.shape + (4,), np.uint8)
    rgba[..., :3] = 255
    rgba[..., 3] = np.clip(sheet * 255, 0, 255).astype(np.uint8)
    rgba = bleed(rgba)
    Image.fromarray(rgba, 'RGBA').save(os.path.join(OUT, f'l4_{name}.png'))
    print('wrote', f'l4_{name}.png', rgba.shape)

# preview: the stack, additive like LightEmission 1, tinted three ways, on a dark blue-grey ground
TINTS = {
    'warm': {'glow': (255, 120, 50), 'rim': (255, 196, 120), 'mid': (255, 236, 205), 'core': (255, 255, 255)},
    'teal': {'glow': (30, 150, 170), 'rim': (110, 235, 235), 'mid': (214, 255, 250), 'core': (255, 255, 255)},
    'gold': {'glow': (210, 150, 50), 'rim': (255, 214, 130), 'mid': (255, 236, 180), 'core': (255, 255, 255)},
}
GAIN = {'glow': 0.9, 'rim': 1.0, 'mid': 0.9, 'core': 1.0}
rows = []
for tint in TINTS.values():
    row = []
    for f in range(16):
        img = np.zeros((CELL, CELL, 3), np.float32)
        img[:] = (18, 20, 28)
        for name in ('glow', 'rim', 'mid'):
            a = frames[name][f][..., None]
            img += a * np.array(tint[name], np.float32) * GAIN[name]
        a = frames['core'][f][..., None]
        img = img * (1 - a) + a * np.array(tint['core'], np.float32)
        row.append(np.clip(img, 0, 255))
    rows.append(np.concatenate(row, axis=1))
prev = np.concatenate(rows, axis=0).astype(np.uint8)
Image.fromarray(prev, 'RGB').resize((prev.shape[1] // 2, prev.shape[0] // 2), Image.LANCZOS).save(
    os.path.join(OUT, 'l4_preview.png'))
print('wrote l4_preview.png', prev.shape)
