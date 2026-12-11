# xmas_thumb_stitch.py (from the Christmas thumbnail, 11 Dec 2026: Studio tiles -> one 1920x1080 frame; example spec: xmas_thumb_spec.json)
# stitch.py spec.json out.png : tiles taken from ONE eye point with the lens turned (pure rotations) -> one pinhole
# image (homography: exact for a still scene). spec: {"vfov": target vertical fov deg, "w": 1920, "h": 1080,
#  "tile_vfov": deg, "tiles": [{"file": x.jpg, "yaw": deg, "pitch": deg}]}  (yaw +right, pitch +up, about the
#  target camera's axes; Roblox FieldOfView is vertical)
import sys, json, math
import numpy as np
from PIL import Image
spec = json.load(open(sys.argv[1]))
W, H = spec['w'], spec['h']
tv = math.tan(math.radians(spec['vfov']) / 2)
# target rays (camera space: x right, y up, z back; looking down -z)
xs = (np.arange(W) + 0.5) / W * 2 - 1
ys = 1 - (np.arange(H) + 0.5) / H * 2
X, Y = np.meshgrid(xs * tv * W / H, ys * tv)
D = np.stack([X, Y, -np.ones_like(X)], -1)
out = np.zeros((H, W, 3), np.float64); best = np.full((H, W), np.inf)
def rot(yaw, pitch):
    y, p = math.radians(yaw), math.radians(pitch)
    Ry = np.array([[math.cos(y), 0, -math.sin(y)], [0, 1, 0], [math.sin(y), 0, math.cos(y)]])   # turn right
    Rx = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]])  # tilt up
    return Ry @ Rx   # tile camera axes in target space (columns): yaw then pitch
for t in spec['tiles']:
    im = np.asarray(Image.open(t['file']).convert('RGB'), np.float64)
    th, tw = im.shape[:2]
    ttv = math.tan(math.radians(spec['tile_vfov']) / 2)
    R = rot(t['yaw'], t['pitch'])
    L = D @ R            # rays in the tile's camera space (R orthonormal: R^T applied as row-vector @ R)
    z = -L[..., 2]
    ok = z > 1e-6
    u = L[..., 0] / np.where(ok, z, 1) / (ttv * tw / th)
    v = L[..., 1] / np.where(ok, z, 1) / ttv
    px = (u + 1) / 2 * tw - 0.5; py = (1 - v) / 2 * th - 0.5
    inside = ok & (px >= 1) & (px <= tw - 2) & (py >= 1) & (py <= th - 2)
    score = np.maximum(np.abs(u), np.abs(v))   # prefer the tile where the point is most central
    take = inside & (score < best)
    x0 = np.clip(np.floor(px).astype(int), 0, tw - 2); y0 = np.clip(np.floor(py).astype(int), 0, th - 2)
    fx = (px - x0)[..., None]; fy = (py - y0)[..., None]
    smp = (im[y0, x0] * (1 - fx) * (1 - fy) + im[y0, x0 + 1] * fx * (1 - fy) + im[y0 + 1, x0] * (1 - fx) * fy + im[y0 + 1, x0 + 1] * fx * fy)
    out[take] = smp[take]; best[take] = score[take]
miss = np.isinf(best).sum()
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(sys.argv[2])
print('STITCH', sys.argv[2], 'uncovered px', int(miss))
