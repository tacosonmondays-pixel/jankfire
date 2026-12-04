# the Spitter's goo textures (4 Dec 2026): the VFX Designer library's painted water (grey heat scale on black) recoloured
# through a toxic-green ramp; the black floor becomes alpha. Out: drops (4x4 random), splash (4x4 flipbook), puddle
# (the splat star from above, single 512), steam (4x4 flipbook, pale)
import sys, os
import numpy as np
from PIL import Image
L = 'C:/Users/soup2/.claude/skills/vfx-designer/assets/library/'
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

RAMP = [(0.0, (18, 62, 8)), (0.25, (52, 140, 22)), (0.5, (104, 206, 44)), (0.75, (178, 250, 96)), (1.0, (240, 255, 214))]
def ramp(t):
    t = np.clip(t, 0, 1)
    out = np.zeros(t.shape + (3,))
    for (a, ca), (b, cb) in zip(RAMP, RAMP[1:]):
        m = (t >= a) & (t <= b)
        u = ((t - a) / (b - a))[..., None]
        out[m] = (np.array(ca) * (1 - u) + np.array(cb) * u)[m]
    return out
def smooth(e0, e1, x):
    u = np.clip((x - e0) / (e1 - e0), 0, 1)
    return u * u * (3 - 2 * u)
def load(rel):
    return np.asarray(Image.open(L + rel).convert('L')).astype(float) / 255
def save(name, rgb, alpha):
    img = np.dstack([np.clip(rgb, 0, 255), np.clip(alpha * 255, 0, 255)]).astype(np.uint8)
    Image.fromarray(img, 'RGBA').save(os.path.join(OUT, name))
    print(name, img.shape)

def goo(l, solid):
    # body green for the clear area (no dark fringe), the painting's light as the goo's shine; lift the dim glassy body
    t = np.where(l > 0.02, 0.28 + 0.72 * np.power(l, 0.8), 0.3)
    a = smooth(0.02, solid, l)
    return ramp(t), a

d = load('water/droplets.png')
rgb, a = goo(d, 0.16)
save('zm_goo_drops.png', rgb, a)

s = load('water/splash_sheet.png')
rgb, a = goo(s, 0.22)
save('zm_goo_splash.png', rgb, a)

# the puddle: the splat star from above (cell 9), twice the size, nearly solid inside, the highlights kept
c9 = d[512:768, 256:512]
big = np.asarray(Image.fromarray((c9 * 255).astype(np.uint8)).resize((512, 512), Image.BICUBIC)).astype(float) / 255
rgb, a = goo(big, 0.1)
save('zm_goo_puddle.png', rgb, a * 0.96)

w = load('smoke/smoke_wisp_sheet.png')
tint = np.array([196, 232, 186])
rgb = np.ones(w.shape + (3,)) * tint
save('zm_goo_steam.png', rgb, smooth(0.0, 0.85, w) * 0.9)

# the Bomber's flask: glass bits (particles/shards, 4x4 random) as pale glass, light edges, see-through bodies
sh = load('particles/shards.png')
t = np.clip(sh, 0, 1)
glass = np.array([200, 228, 240]) * (0.55 + 0.45 * t[..., None])
save('zm_glass_shards.png', glass, smooth(0.03, 0.35, sh) * (0.55 + 0.45 * t))
