"""The Water Pistol's stream (17 Dec 2026): two Beam strips that tile along u, drawn from noise (no AI, no photos).
  vfx_waterrope.png   the near half: one ragged rope of water, streaks and glints along it
  vfx_waterbreak.png  the far half: the same water come apart into threads, blobs and drops
Each is a thickness field; its slope gives the glint on the upper side and the darker lower edge, like real water.
Run: python tools/roblox/vfx/water_strip.py [out folder]   (default roblox/assets/vfx)"""
import os, sys
import numpy as np, cv2

W, H, K = 512, 128, 2          # K: drawn at twice the size, then halved
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', '..', '..', 'roblox', 'assets', 'vfx')
w, h = W * K, H * K

def noise(seed, lu, lv):
    """periodic noise, lu x lv pixels (of the finished strip) across a lump; mean 0, spread 1"""
    r = np.random.default_rng(seed).standard_normal((h, w))
    fu, fv = np.fft.fftfreq(w) * K, np.fft.fftfreq(h) * K
    g = np.exp(-2 * np.pi ** 2 * ((fu[None] * lu / 2.4) ** 2 + (fv[:, None] * lv / 2.4) ** 2))
    n = np.fft.ifft2(np.fft.fft2(r) * g).real
    return (n - n.mean()) / n.std()
def line(seed, lu): return noise(seed, lu, 4000)[0]
def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

v = (np.arange(h) + .5)[:, None] / h - .5
def strip(field, edge, body):
    """field > 0 is water"""
    a = smooth(0, edge, field)
    t = np.sqrt(np.clip(field, 0, None))
    t = cv2.GaussianBlur(np.hstack([t] * 3), (0, 0), 2.2 * K)[:, w:2 * w]
    gy = np.gradient(t, axis=0) * 26; gx = np.gradient(t, axis=1) * 14
    up = np.clip(gy - .25 * gx, -1, 1)                    # >0: the slope facing the sky
    deep, mid, lit = (np.array(c, float) / 255 for c in ((92, 158, 206), (170, 214, 240), (255, 255, 255)))
    # (a Beam turns over when it's fired the other way, so the far slope keeps a thin glint of its own)
    c = mid + (lit - mid) * (smooth(.3, .62, up) + .5 * smooth(.62, .9, -up))[..., None] \
        + (deep - mid) * np.maximum(smooth(.08, .4, -up) * smooth(.95, .6, -up), .55 * smooth(.12, 0, np.abs(up)) * smooth(.3, .8, a))[..., None]
    c = np.clip(c, 0, 1)
    al = a * (body + (1 - body) * np.maximum(smooth(.1, .5, np.abs(up)), smooth(.9, .2, a)))
    al *= smooth(.5, .47, np.abs(v))                      # nothing touches the strip's long edges
    im = np.dstack([c[..., ::-1], al])
    im[..., :3] *= im[..., 3:]                            # halve with the alpha weighed in: no dark fringe
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)
    im[..., :3] = np.where(im[..., 3:] > 1e-3, im[..., :3] / np.maximum(im[..., 3:], 1e-3), np.array(mid)[::-1])
    return (np.clip(im, 0, 1) * 255).round().astype(np.uint8)

c = .05 * line(1, 150)
rope = 1.05 - (np.abs(v - c) / (.25 + .045 * line(2, 70))) ** 2 + .34 * noise(3, 120, 12) + .2 * noise(4, 46, 9)
c2 = .06 * line(11, 110)
brk = .62 - 1.15 * (np.abs(v - c2) / .4) ** 2 + .62 * noise(12, 60, 15) + .3 * noise(13, 20, 11) - .2
cv2.imwrite(os.path.join(out, 'vfx_waterrope.png'), strip(rope, .16, .62))
cv2.imwrite(os.path.join(out, 'vfx_waterbreak.png'), strip(brk, .14, .66))
