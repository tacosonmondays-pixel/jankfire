# The lounges' painted fire (4 Dec 2026, HubLounge LG.FIRE): the VFX Designer skill's library flames made into game
# images. The fire sheets are painted in colour on black: kept in their colours (unpremultiplied), their brightness (the
# strongest channel) as the alpha. The embers are greyscale: white, the painting as the alpha (tinted by the emitter).
#   flame   fire/flame_sheet       one flame licking up and tearing into wisps (4x4 flipbook, one life)
#   flames  fire/flames_variety    16 single flames (4x4 random)
#   embers  particles/embers       16 embers and flecks (4x4 random)
#   run: py tools/roblox/lounge_fire_textures.py <out_dir>
import os, sys
import numpy as np
from PIL import Image

LIB = os.path.expanduser(r'~/.claude/skills/vfx-designer/assets/library/')
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)


def colour_alpha(src, out):
    im = np.asarray(Image.open(LIB + src).convert('RGB')).astype(np.float32) / 255
    a = im.max(axis=2)
    rgb = np.where(a[..., None] > 1e-3, np.clip(im / np.maximum(a[..., None], 1e-3), 0, 1), 1.0)
    o = np.zeros(im.shape[:2] + (4,), np.uint8)
    o[..., :3] = (rgb * 255 + .5).astype(np.uint8)
    o[..., 3] = (a * 255 + .5).astype(np.uint8)
    Image.fromarray(o, 'RGBA').save(os.path.join(OUT, out + '.png'))
    print(out, o.shape, 'alpha mean %.3f' % a.mean())


def white_alpha(src, out):
    a = np.asarray(Image.open(LIB + src).convert('L')).astype(np.float32) / 255
    o = np.zeros(a.shape + (4,), np.uint8)
    o[..., :3] = 255
    o[..., 3] = (a * 255 + .5).astype(np.uint8)
    Image.fromarray(o, 'RGBA').save(os.path.join(OUT, out + '.png'))
    print(out, o.shape, 'alpha mean %.3f' % a.mean())


colour_alpha('fire/flame_sheet.png', 'flame')
colour_alpha('fire/flames_variety.png', 'flames')
white_alpha('particles/embers.png', 'embers')
