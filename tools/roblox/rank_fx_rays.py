# py -3.12 tools/roblox/rank_fx_rays.py <VFX Designer library>/holy/light_rays.png <out fx_rays.png> <backup path>
# (the output is a derivative of a bought pack: it stays out of git, uploaded to Roblox only)
# Apex's ray burst, crisp and thin (main: "keep the rays crisp and thin ... a halo, not an explosion"): the library's
# single painted ray (VFX Designer holy/light_rays.png, top-left cell), fanned round the centre, long and short in turn
import sys, os, shutil
import numpy as np
from PIL import Image
src, out, keep = sys.argv[1], sys.argv[2], sys.argv[3]
if os.path.exists(out) and not os.path.exists(keep): shutil.copy(out, keep)
im = Image.open(src).convert("RGBA")
W, H = im.size
cell = im.crop((0, 0, W // 2, H // 2))
a = np.array(cell).astype(np.float32)
lum = (a[:, :, :3].mean(2) / 255) * (a[:, :, 3] / 255)
ys, xs = np.nonzero(lum > 0.04)
ray = Image.fromarray((lum[ys.min():ys.max() + 1, xs.min():xs.max() + 1] * 255).astype(np.uint8))
N = 512
acc = np.zeros((N, N), np.float32)
for k in range(14):
    L = int(N * (0.47 if k % 2 == 0 else 0.33))
    w = max(6, int(L * 0.085))
    r = ray.resize((w, L), Image.LANCZOS)
    tile = Image.new("L", (N, N), 0)
    tile.paste(r, (N // 2 - w // 2, N // 2 - L))
    tile = tile.rotate(360 * k / 14 + 6, resample=Image.BICUBIC, center=(N / 2, N / 2))
    acc = np.maximum(acc, np.array(tile).astype(np.float32) / 255)
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
rr = np.hypot(xx - N / 2, yy - N / 2) / (N / 2)
acc *= np.clip((rr - 0.12) / 0.18, 0, 1)
acc *= np.clip((1.0 - rr) / 0.12, 0, 1)
rgba = np.dstack([np.full((N, N, 3), 255, np.float32), acc * 255]).astype(np.uint8)
Image.fromarray(rgba, "RGBA").save(out)
bg = Image.new("RGBA", (N, N), (34, 33, 46, 255)); bg.alpha_composite(Image.fromarray(rgba, "RGBA"))
bg.convert("RGB").resize((256, 256)).save(os.path.join(os.path.dirname(out), "fx_rays_look.png"))
print("rays", out)
