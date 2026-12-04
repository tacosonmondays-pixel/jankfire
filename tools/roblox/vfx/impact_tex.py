# The impact explosion's textures (vfx session, 4 Dec 2026; main for the owner, "Like impact explosion vfx?"): the owner's
# VFX Designer 2.0 pack (full licence; the pack stays in the vault), made ready for Roblox particles:
#   flash        fire/fire_flash            the hot core flash, colour kept (alpha from brightness, colour un-premultiplied)
#   fireball     fire/fireball_violent_sheet  a ragged fireball blooming out, 4x4 one-shot, colour kept
#   shockwave    explosions/shockwave_sheet  a broken ring racing out, 4x4 one-shot, white (laid flat on the floor)
#   dustring     earth/dust_ring             a dusty ring, white (laid flat, grows)
#   edgedust     explosions/explosion_dust_sheet  dust thrown up off the ground, 4x4 one-shot, white
#   rubble       earth/rubble               16 rock chunks, 4x4 random, their shading kept (tinted dark in game)
#   scorch       fire/scorch_soot           the soot mark: black, alpha from its darkness (a floor Decal)
# usage: py -3.14 -E -P impact_tex.py <out dir>
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

L = r'C:\Users\soup2\Documents\JANKFIRE Vault\Assets\bought\vfx-designer-2.0\VFX-Designer\vfx-designer\assets\library'
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)


def load(p, mode):
    return np.asarray(Image.open(os.path.join(L, p)).convert(mode), float) / 255


def clear_cells(a, n, px=4):
    c = a.shape[0] // n
    for i in range(n):
        a[i * c:i * c + px, :] = 0; a[(i + 1) * c - px:(i + 1) * c, :] = 0
        a[:, i * c:i * c + px] = 0; a[:, (i + 1) * c - px:(i + 1) * c] = 0
    return a


def save(name, rgb, a, n):
    a = clear_cells(np.clip(a, 0, 1), n)
    arr = np.dstack([np.clip(rgb, 0, 1) * 255, a * 255]).astype(np.uint8)
    vis = arr[..., 3] > 8
    if vis.any() and not vis.all():
        idx = ndi.distance_transform_edt(~vis, return_distances=False, return_indices=True)
        arr[..., :3] = arr[idx[0], idx[1], :3]
    im = Image.fromarray(arr, 'RGBA')
    im.save(os.path.join(OUT, name + '.png'))
    print(name.ljust(22), im.size, os.path.getsize(os.path.join(OUT, name + '.png')) // 1024, 'KB')


def colour_on_black(p, lo=0.02, hi=0.75, gamma=0.85):
    rgb = load(p, 'RGB')
    m = rgb.max(2)
    a = np.clip((m - lo) / (hi - lo), 0, 1) ** gamma
    col = rgb / np.maximum(m, 1e-3)[..., None]  # (the colour at full strength; brightness goes to alpha)
    col = col * np.clip(m / np.maximum(a * hi, 1e-3), 0.6, 1.0)[..., None]
    return col, a


def white_from_grey(p, lo=0.03, hi=0.6, gamma=0.9):
    g = load(p, 'L')
    a = np.clip((g - lo) / (hi - lo), 0, 1) ** gamma
    return np.ones(g.shape + (3,)), a


col, a = colour_on_black('fire/fire_flash.png')
save('vfx_impact_flash', col, a, 1)
col, a = colour_on_black('fire/fireball_violent_sheet.png')
save('vfx_impact_fireball_4x4', col, a, 4)
w, a = white_from_grey('explosions/shockwave_sheet.png', 0.04, 0.5)
save('vfx_impact_shockwave_4x4', w, a, 4)
w, a = white_from_grey('earth/dust_ring.png', 0.03, 0.55)
save('vfx_impact_dustring', w, a, 1)
w, a = white_from_grey('explosions/explosion_dust_sheet.png', 0.03, 0.6)
save('vfx_impact_edgedust_4x4', w, a, 4)
g = load('earth/rubble.png', 'L')
a = np.clip((g - 0.04) / 0.08, 0, 1)
shade = np.clip(0.35 + 0.65 * g / max(g.max(), 1e-3), 0, 1)
save('vfx_impact_rubble_4x4', np.dstack([shade] * 3), a, 4)
g = load('fire/scorch_soot.png', 'L')
a = np.clip((0.92 - g) / 0.7, 0, 1) ** 0.9
save('vfx_impact_scorch', np.zeros(g.shape + (3,)), a, 1)

# a preview on a mid grey floor colour
pv = Image.new('RGB', (4 * 260, 2 * 260), (118, 122, 128))
names = ['vfx_impact_flash', 'vfx_impact_fireball_4x4', 'vfx_impact_shockwave_4x4', 'vfx_impact_dustring',
         'vfx_impact_edgedust_4x4', 'vfx_impact_rubble_4x4', 'vfx_impact_scorch']
tints = [None, None, (220, 212, 198), (210, 200, 186), (196, 188, 176), (70, 66, 62), None]
for i, (n, t) in enumerate(zip(names, tints)):
    im = Image.open(os.path.join(OUT, n + '.png')).convert('RGBA').resize((256, 256), Image.LANCZOS)
    if t:
        r_, g_, b_, a_ = im.split()
        im = Image.merge('RGBA', (r_.point(lambda v, k=t[0]: v * k // 255), g_.point(lambda v, k=t[1]: v * k // 255), b_.point(lambda v, k=t[2]: v * k // 255), a_))
    base = Image.new('RGBA', (256, 256), (118, 122, 128, 255))
    base.alpha_composite(im)
    pv.paste(base.convert('RGB'), ((i % 4) * 260 + 2, (i // 4) * 260 + 2))
pv.save(os.path.join(OUT, 'impact_preview.png'))
