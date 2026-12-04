# THE GRAND ROTUNDA's fountain, "more fountainy" (4 Dec 2026, the owner): its water effects from the VFX Designer
# skill's painted library (~/.claude/skills/vfx-designer/assets/library: one painted style, greyscale on black, its
# brightness the water's body) made into game images: white everywhere, the painting's brightness as the alpha, so a
# ParticleEmitter's or Beam's Color tints them (the quiet pale water of the hub). No bleeding needed: no dark RGB anywhere.
#   torrent     beam_water: a band cut round the torrent (sheets, foam, spray), for the falls, the spouts and the jet
#   droplets    droplets: 16 drops, beads, streaks and sprays (4x4 random)
#   splash      splash_sheet: a crown splash rising and falling into drops (4x4 flipbook, one life)
#   ripples     ripple_sheet: ripples from above, born one after another (4x4 flipbook)
#   foam        foam: four foam patches from above (2x2 random)
#   mist        smoke_puff_sheet: a soft white puff growing and thinning (4x4 flipbook)
#   glints      glints: 4-, 6-, 8-point glints and a soft cross (2x2 random)
# and one drawn here, a plain radial ramp (not a shape): the pool's depth, darker at the rim and the column's foot,
# lighter in the ring where the falls land, for a Decal on the water disc's top.
#   run: py tools/roblox/fountain_fx_textures.py <out_dir>
import os, sys, json
from PIL import Image
import numpy as np

LIB = os.path.expanduser(r'~/.claude/skills/vfx-designer/assets/library')
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
lib = {it['name']: it for it in json.load(open(os.path.join(LIB, 'library.json'), encoding='utf-8'))['sprites']}


def white_alpha(name, out, crop=None, size=None, gamma=1.0, lift=0.0):
    im = Image.open(os.path.join(LIB, lib[name]['file'])).convert('L')
    if crop:
        im = im.crop(crop)
    if size:
        im = im.resize(size, Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255.0
    a = np.clip((a - lift) / (1 - lift), 0, 1) ** gamma
    rgba = np.zeros(a.shape + (4,), np.uint8)
    rgba[..., :3] = 255
    rgba[..., 3] = (a * 255 + 0.5).astype(np.uint8)
    Image.fromarray(rgba, 'RGBA').save(os.path.join(OUT, out + '.png'))
    print(out, rgba.shape[1], 'x', rgba.shape[0], 'alpha mean %.3f' % a.mean())


white_alpha('beam_water', 'torrent', crop=(0, 70, 1024, 470), size=(1024, 400), gamma=0.9)
white_alpha('droplets', 'droplets')
white_alpha('splash_sheet', 'splash')
white_alpha('ripple_sheet', 'ripples')
white_alpha('foam', 'foam', gamma=1.1)
white_alpha('smoke_puff_sheet', 'mist', lift=0.04)
white_alpha('glints', 'glints', size=(512, 512))

# the depth ramp: r 0 at the middle .. 1 at the bowl's inner wall (7.2); the column's foot (r < 0.31) and the rim dark,
# the falls' landing ring (r ~0.69) the lightest
n = 512
y, x = np.mgrid[0:n, 0:n]
r = np.hypot(x - (n - 1) / 2, y - (n - 1) / 2) / ((n - 1) / 2)
deep, mid, light = np.array([22, 74, 84]), np.array([40, 118, 128]), np.array([86, 170, 176])
t_ring = np.exp(-((r - 0.69) / 0.16) ** 2)       # the light ring under the falls
t_rim = np.clip((r - 0.82) / 0.18, 0, 1) ** 1.5  # darker into the rim
t_foot = np.clip((0.40 - r) / 0.12, 0, 1)        # darker round the column's foot
col = mid[None, None, :] * (1 - t_ring[..., None]) + light[None, None, :] * t_ring[..., None]
col = col * (1 - 0.55 * t_rim[..., None]) + deep[None, None, :] * 0.55 * t_rim[..., None]
col = col * (1 - 0.45 * t_foot[..., None]) + deep[None, None, :] * 0.45 * t_foot[..., None]
alpha = np.where(r <= 1.0, 0.62 + 0.18 * t_rim, 0.0)
rgba = np.zeros((n, n, 4), np.uint8)
rgba[..., :3] = np.clip(col, 0, 255).astype(np.uint8)
rgba[..., 3] = (alpha * 255).astype(np.uint8)
Image.fromarray(rgba, 'RGBA').save(os.path.join(OUT, 'depth.png'))
print('depth', n)
