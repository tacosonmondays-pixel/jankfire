# Textures for the tutorial follow-alongs (10 Dec 2026; the owner: "research YouTube videos and follow tutorials on how
# to create proper Roblox vfx ... Attempt to create it"). Drawn from maths with numpy + Pillow (nothing downloaded),
# white/grey on transparent so a ParticleEmitter's / Beam's Color tints them. Notes in the vault, VFX Tutorials/.
#   vfx_tut_crack.png    512x512  a ground crack (Jam Pro's stomp crack): jagged branches out from a broken centre,
#                                  thick and dark-edged near the middle, hairline at the tips, a few loose chips
#   vfx_tut_energy.png   512x128  an energy strand for a Beam (Jam Pro's beam): 3 wavy filaments with hot cores; the
#                                  beam's LENGTH runs along the image's x (u), as Fx.luau's tracer/pulse strips; tiles
#                                  left to right so TextureSpeed can scroll it
#   vfx_tut_strip.png    512x128  a slash strip for Beams (Twist VFX's beam crescent): length along u, a hard bright
#                                  outer edge on the top row, a body that breaks up toward the inner edge (bottom) in
#                                  torn streaks, so stacked beams read as a broken anime arc
#   py -E -P tools/roblox/vfx/tutorials/tut_tex.py <out dir>
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from bleed import bleed  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(1210)


def save(name, rgb, a):
    rgba = np.zeros(a.shape + (4,), np.uint8)
    rgba[..., :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    rgba[..., 3] = np.clip(a * 255, 0, 255).astype(np.uint8)
    rgba = bleed(rgba)
    Image.fromarray(rgba, 'RGBA').save(os.path.join(OUT, name))
    print('wrote', name, rgba.shape)


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy + 1e-9
    t = np.clip(((px - ax) * dx + (py - ay) * dy) / L2, 0, 1)
    qx, qy = ax + t * dx, ay + t * dy
    return np.hypot(px - qx, py - qy), t


# ---------------------------------------------------------------- the crack
N = 512
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
c = N / 2
D = np.full((N, N), 1e9, np.float32)  # distance to the nearest crack line, minus its half width
segs = []


def branch(x, y, ang, length, width, depth):
    steps = max(2, int(length / 34))
    for i in range(steps):
        ang += rng.normal(0, 0.07) + (rng.choice([-1, 1]) * rng.uniform(0.25, 0.45) if rng.random() < 0.3 else 0)
        L = length / steps
        nx, ny = x + math.cos(ang) * L, y + math.sin(ang) * L
        w0 = width * (1 - i / steps * 0.55)
        w1 = width * (1 - (i + 1) / steps * 0.55)
        segs.append((x, y, nx, ny, w0, w1))
        if depth > 0 and rng.random() < 0.45 and i > 0:
            branch(nx, ny, ang + rng.choice([-1, 1]) * rng.uniform(0.5, 1.0), length * rng.uniform(0.3, 0.5),
                   w1 * 0.6, depth - 1)
        x, y = nx, ny


arms = 7
for k in range(arms):
    a0 = k / arms * 2 * math.pi + rng.uniform(-0.25, 0.25)
    r0 = rng.uniform(10, 22)
    branch(c + math.cos(a0) * r0, c + math.sin(a0) * r0, a0, rng.uniform(150, 215), rng.uniform(7, 10), 2)
# the broken centre: short chords between the arm roots
for k in range(arms):
    a0 = k / arms * 2 * math.pi
    a1 = (k + 1) / arms * 2 * math.pi
    r = 26
    segs.append((c + math.cos(a0) * r, c + math.sin(a0) * r, c + math.cos(a1) * r, c + math.sin(a1) * r, 4.5, 4.5))
for r, w in ((62, 3.0), (118, 2.0)):
    for k in range(arms):
        if rng.random() < 0.35: continue
        a0 = k / arms * 2 * math.pi + rng.uniform(-0.1, 0.1)
        a1 = (k + 1) / arms * 2 * math.pi + rng.uniform(-0.1, 0.1)
        rr0, rr1 = r * rng.uniform(0.85, 1.15), r * rng.uniform(0.85, 1.15)
        mx, my = c + math.cos((a0 + a1) / 2) * r * 1.05, c + math.sin((a0 + a1) / 2) * r * 1.05
        segs.append((c + math.cos(a0) * rr0, c + math.sin(a0) * rr0, mx, my, w, w * 0.8))
        segs.append((mx, my, c + math.cos(a1) * rr1, c + math.sin(a1) * rr1, w * 0.8, w * 0.6))
for (ax, ay, bx, by, w0, w1) in segs:
    d, t = seg_dist(xx, yy, ax, ay, bx, by)
    D = np.minimum(D, d - (w0 + (w1 - w0) * t) / 2)
core = np.clip(1 - D / 1.2, 0, 1)                 # the crack itself (hard edge, 1 px soft)
rim = np.clip(1 - (D - 0) / 7.0, 0, 1) ** 2 * 0.5  # a soft shadow either side (the lip of broken floor)
# loose chips near the centre
chips = np.zeros((N, N), np.float32)
for _ in range(26):
    r = rng.uniform(30, 120); a = rng.uniform(0, 2 * math.pi)
    px, py = c + math.cos(a) * r, c + math.sin(a) * r
    s = rng.uniform(2.5, 5.5); rot = rng.uniform(0, math.pi)
    u = (xx - px) * math.cos(rot) + (yy - py) * math.sin(rot)
    v = -(xx - px) * math.sin(rot) + (yy - py) * math.cos(rot)
    chips = np.maximum(chips, np.clip(1 - (np.abs(u) / s + np.abs(v) / (s * 0.6)), 0, 1) * 4).clip(0, 1)
# fade to nothing before the square's edge (room for squash), and keep the centre fullest
fall = np.clip(1 - (np.hypot(xx - c, yy - c) / (N * 0.48)) ** 4, 0, 1)
alpha = np.maximum(np.maximum(core, rim), chips * 0.85) * fall
# grey value: the crack's floor is darkest (deep), its lip lighter; tinted dark in game. White = lit by Color
val = np.where(core > 0.5, 70, 150) * 1.0
val = np.where(chips > 0.5, 190, val)
save('vfx_tut_crack.png', np.stack([val, val, val], -1), alpha)

# ---------------------------------------------------------------- the energy strand (128 wide, 512 long, tiles in y)
W, H = 128, 512
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
glow = np.zeros((H, W), np.float32)
hot = np.zeros((H, W), np.float32)
for k, (amp, per, ph, w) in enumerate([(18, 1, 0.0, 3.2), (13, 2, 1.7, 2.4), (24, 1, 3.6, 2.0)]):
    # x(y) is periodic over H (integer periods), so the strand tiles top to bottom
    xc = W / 2 + amp * np.sin(2 * math.pi * per * yy / H + ph) + 6 * np.sin(2 * math.pi * (per + 2) * yy / H + ph * 2)
    d = np.abs(xx - xc)
    hot = np.maximum(hot, np.clip(1 - d / w, 0, 1))
    glow = np.maximum(glow, np.exp(-(d / (w * 4.0)) ** 2) * (0.55 if k == 0 else 0.4))
edge = np.clip(1 - (np.abs(xx - W / 2) / (W / 2 - 2)) ** 6, 0, 1)  # nothing touches the strip's side edges
alpha = np.clip(np.maximum(hot, glow), 0, 1) * edge
v = 160 + 95 * hot
save('vfx_tut_energy.png', np.stack([v, v, v], -1), alpha)  # length DOWN the image: Roblox runs image Y along a Beam (uploaded 89315375853227)

# ---------------------------------------------------------------- the slash strip (128 across, 512 along)
W, H = 128, 512
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
u = xx / (W - 1)  # 0 = the outer (+Y) edge, 1 = the inner edge
# torn streaks: each column band gets its own break-up along the length (1D noise per band, smooth along y)
bands = 14
F = []
for b in range(bands + 1):
    f = np.zeros(H, np.float32)
    for o in range(1, 7):
        f += rng.normal(0, 1) * np.sin(2 * math.pi * (np.arange(H) / H) * (o + rng.integers(0, 3)) + rng.uniform(0, 6)) / o ** 0.8
    F.append((f - f.min()) / (f.max() - f.min() + 1e-6))
F = np.stack(F, 1)  # H x (bands+1)
bu = u[0] * bands
i0 = np.clip(np.floor(bu).astype(int), 0, bands - 1)
fr = bu - i0
fr = fr * fr * (3 - 2 * fr)
noise = F[:, i0] * (1 - fr)[None, :] + F[:, i0 + 1] * fr[None, :]
keep = np.clip((noise - u * 0.95) * 3.5, 0, 1)          # near the outer edge almost everything stays, inward it tears
outer = np.clip(1 - np.abs(u - 0.035) / 0.03, 0, 1)      # the hard bright edge line
body = np.clip(1 - u * 1.05, 0, 1) ** 0.6 * keep
alpha = np.maximum(outer, body)
alpha *= np.clip(u * 40, 0, 1)                            # (a pixel of room at the very edge)
v = 120 + 135 * np.maximum(outer, np.clip(1 - u * 2.2, 0, 1))
save('vfx_tut_strip.png', np.stack([v, v, v], -1), alpha)  # length down the image, outer edge = the left column (uploaded 116634528041229)

# --- soft glow band for a beam's wide glow copy (soft across image X, zero at both edges; image Y = the beam's length) ---
H, W = 128, 512
yy = (np.arange(H) + 0.5) / H * 2 - 1           # -1..1 across the band
prof = np.exp(-(yy / 0.42) ** 2) - np.exp(-(1 / 0.42) ** 2)
prof = np.clip(prof / prof.max(), 0, 1)
alpha = np.repeat(prof[:, None], W, 1)
v = np.full((H, W), 255.0)
save('vfx_tut_glow.png', np.stack([v, v, v], -1).transpose(1, 0, 2), alpha.T)  # Roblox beams run image Y along the length: soft across X (uploaded 105150078816068)

# --- soft orb: a round glow with a hot centre, for a beam's boiling source and a hit's core (alpha 0 at the rim) ---
N = 256
yy, xx = np.mgrid[0:N, 0:N]
rr = np.hypot(xx - (N - 1) / 2, yy - (N - 1) / 2) / (N / 2)
glowA = np.clip(np.exp(-(rr / 0.42) ** 2) * 1.08 - 0.08 * rr, 0, 1)
glowA[rr >= 1] = 0
core = np.clip(1 - rr / 0.28, 0, 1) ** 1.5
val = np.clip(200 + 55 * core, 0, 255)
save('vfx_tut_orb.png', np.stack([val, val, val], -1), glowA)  # (upload id: see tutfx.luau TEX.orb)
