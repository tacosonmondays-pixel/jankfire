# Deep Space finisher (11 Dec): code-made planet surfaces and a star-field sky, no source pictures, no AI. Plain maths:
# seamless 3D value noise sampled on the sphere (no seam, no pinched poles), random craters, a muted colour ramp.
#   py planet_gen.py <out dir> [--seed=7]
# writes  planet_rock.png   2048x1024 lat-long map: a dusky rock world (basalt plains, dust highlands, craters)
#         planet_dune.png   2048x1024 lat-long map: a dim sand-and-ash world (wind bands, dark rifts)
#         sky_<face>.png    six 1024 cube faces (Bk Dn Ft Lf Rt Up): sparse stars, a faint band, a very faint violet haze
import os, sys, math
import numpy as np
from PIL import Image

OUT = sys.argv[1]
SEED = int(next((a.split('=')[1] for a in sys.argv if a.startswith('--seed=')), 7))
os.makedirs(OUT, exist_ok=True)


def hash3(ix, iy, iz, s):
    h = (ix * 374761393 + iy * 668265263 + iz * 2147483647 + s * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0


def vnoise(p, s):
    """3D value noise, p: (..., 3) float; smooth trilinear"""
    f = np.floor(p); t = p - f; i = f.astype(np.int64)
    u = t * t * (3 - 2 * t)
    out = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (u[..., 0] if dx else 1 - u[..., 0]) * (u[..., 1] if dy else 1 - u[..., 1]) * (u[..., 2] if dz else 1 - u[..., 2])
                out = out + w * hash3(i[..., 0] + dx, i[..., 1] + dy, i[..., 2] + dz, s)
    return out


def fbm(p, s, oct=6, lac=2.03, gain=0.5):
    a, tot, norm = 1.0, 0.0, 0.0
    for o in range(oct):
        tot = tot + a * vnoise(p, s + o * 101)
        norm += a; a *= gain; p = p * lac
    return tot / norm


def ramp(v, stops):
    """v in 0..1 -> rgb via (pos, (r,g,b)) stops"""
    v = np.clip(v, 0, 1)
    out = np.zeros(v.shape + (3,))
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        m = (v >= p0) & (v <= p1)
        k = ((v - p0) / max(p1 - p0, 1e-6))[m][:, None]
        out[m] = np.array(c0) * (1 - k) + np.array(c1) * k
    return out


W, H = 2048, 1024
lon = (np.arange(W) + 0.5) / W * 2 * math.pi - math.pi
lat = math.pi / 2 - (np.arange(H) + 0.5) / H * math.pi
LON, LAT = np.meshgrid(lon, lat)
P = np.stack([np.cos(LAT) * np.cos(LON), np.sin(LAT), np.cos(LAT) * np.sin(LON)], -1)  # unit sphere points
rng = np.random.default_rng(SEED)


def craters(n, rmin, rmax, seed):
    r_ = np.random.default_rng(seed)
    h = np.zeros(P.shape[:2])
    for _ in range(n):
        c = r_.normal(size=3); c /= np.linalg.norm(c)
        rad = rmin * (rmax / rmin) ** (r_.random() ** 2.2)  # many small, few big
        d = np.arccos(np.clip(P @ c, -1, 1)) / rad
        bowl = np.where(d < 1, -(1 - d * d) * 0.9, 0)
        rim = np.exp(-((d - 1.0) / 0.18) ** 2) * 0.35
        h += (bowl + rim) * (0.4 + 0.6 * r_.random())
    return h


# --- rock world: basalt plains (dark), dust highlands, craters, faint ray streaks
base = fbm(P * 2.2 + 3.1, SEED, 7)
plains = np.clip((fbm(P * 1.1 + 9.7, SEED + 5, 4) - 0.47) * 6, 0, 1)  # big dark seas
detail = fbm(P * 18 + 1.3, SEED + 9, 4)
cr = craters(420, 0.006, 0.12, SEED + 11)
v = 0.52 + (base - 0.5) * 0.9 + (detail - 0.5) * 0.18 - plains * 0.30 + cr * 0.10
rock = ramp(v, [(0.0, (34, 31, 31)), (0.30, (58, 53, 50)), (0.55, (96, 88, 79)), (0.78, (132, 121, 106)), (1.0, (164, 152, 134))])
# ambient-occlusion-like crater shading from the height field's slope (east-west), so craters read without light
sh = np.roll(cr, -2, axis=1) - np.roll(cr, 2, axis=1)
rock *= (1 + np.clip(sh, -0.6, 0.6) * 0.35)[..., None]
Image.fromarray(np.clip(rock, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'planet_rock.png'))
print('planet_rock.png')

# --- dune world: wind-streaked sand and ash in latitude bands, dark rifts
warp = np.stack([fbm(P * 1.7 + k, SEED + 20 + k, 4) for k in (0, 1, 2)], -1) - 0.5
Q = P + warp * 0.6
bands = 0.5 + 0.5 * np.sin(Q[..., 1] * 9.0 + fbm(Q * 3.0, SEED + 30, 5) * 5.0)
rift = np.clip(1 - np.abs(fbm(Q * 2.4 + 4.4, SEED + 40, 5) - 0.5) * 14, 0, 1) ** 2
fine = fbm(Q * 22, SEED + 50, 3)
v = 0.45 + (bands - 0.5) * 0.35 + (fine - 0.5) * 0.15 - rift * 0.35 + craters(90, 0.005, 0.05, SEED + 60) * 0.06
dune = ramp(v, [(0.0, (30, 27, 26)), (0.3, (66, 57, 48)), (0.55, (112, 96, 76)), (0.8, (150, 130, 104)), (1.0, (176, 158, 130))])
Image.fromarray(np.clip(dune, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'planet_dune.png'))
print('planet_dune.png')

# --- the sky: six cube faces. Stars scattered on the sphere (seeded), a faint band of more stars, a very faint violet haze.
N = 1024
g = (np.arange(N) + 0.5) / N * 2 - 1
A, B = np.meshgrid(g, -g)  # A: right, B: up on each face image
# face -> direction of pixel (Roblox: Ft looks along -Z, Bk +Z, Rt +X, Lf -X, Up +Y, Dn -Y)
FACES = {
    'Ft': lambda a, b: np.stack([a, b, -np.ones_like(a)], -1),
    'Bk': lambda a, b: np.stack([-a, b, np.ones_like(a)], -1),
    'Rt': lambda a, b: np.stack([np.ones_like(a), b, a], -1),
    'Lf': lambda a, b: np.stack([-np.ones_like(a), b, -a], -1),
    'Up': lambda a, b: np.stack([a, np.ones_like(a), b], -1),
    'Dn': lambda a, b: np.stack([a, -np.ones_like(a), -b], -1),
}
band_n = np.array([0.35, 0.82, 0.45]); band_n /= np.linalg.norm(band_n)
srng = np.random.default_rng(SEED + 99)
NS = 9000
sd = srng.normal(size=(NS, 3)); sd /= np.linalg.norm(sd, axis=1, keepdims=True)
# (more stars near the band)
keep = srng.random(NS) < (0.35 + 0.65 * np.exp(-(sd @ band_n / 0.22) ** 2))
sd = sd[keep]
mag = srng.random(len(sd)) ** 7  # most faint, a few bright
tint = srng.random(len(sd))
for name, fn in FACES.items():
    d = fn(A, B); d = d / np.linalg.norm(d, axis=-1, keepdims=True)
    haze = np.clip((fbm(d * 2.6 + 7.0, SEED + 70, 5) - 0.55) * 2.2, 0, 1) ** 1.6
    bandg = np.exp(-((d @ band_n) / 0.16) ** 2) * (0.6 + 0.4 * fbm(d * 6, SEED + 80, 4))
    img = np.zeros((N, N, 3))
    img += haze[..., None] * np.array([16, 9, 26]) + bandg[..., None] * np.array([9, 8, 12])
    # stars on this face: the star direction's dominant axis matches the face's
    for (x, y, z), m, t in zip(sd, mag, tint):
        v3 = np.array([x, y, z])
        # project the star into this face's (a, b)
        if name == 'Ft' and -z > max(abs(x), abs(y)): a, b = x / -z, y / -z
        elif name == 'Bk' and z > max(abs(x), abs(y)): a, b = -x / z, y / z
        elif name == 'Rt' and x > max(abs(y), abs(z)): a, b = z / x, y / x
        elif name == 'Lf' and -x > max(abs(y), abs(z)): a, b = -z / -x, y / -x
        elif name == 'Up' and y > max(abs(x), abs(z)): a, b = x / y, z / y
        elif name == 'Dn' and -y > max(abs(x), abs(z)): a, b = x / -y, -z / -y
        else: continue
        px, py = (a + 1) / 2 * N, (1 - b) / 2 * N
        col = np.array([255, 244, 232]) if t < 0.55 else (np.array([214, 226, 255]) if t < 0.85 else np.array([255, 222, 190]))
        br = 0.25 + 0.75 * m
        rad = 0.6 + 1.8 * m
        x0, x1 = int(max(px - 3, 0)), int(min(px + 4, N)); y0, y1 = int(max(py - 3, 0)), int(min(py + 4, N))
        if x1 <= x0 or y1 <= y0: continue
        yy, xx = np.mgrid[y0:y1, x0:x1]
        k = np.exp(-(((xx + 0.5 - px) ** 2 + (yy + 0.5 - py) ** 2) / (rad * rad)))
        img[y0:y1, x0:x1] += k[..., None] * col * br
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'sky_%s.png' % name))
    print('sky_%s.png' % name)
