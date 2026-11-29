# The basketball's maps for hunt_house_props3.basketball (hx_bball): an equirectangular colour map (orange pebbled leather,
# black seams) and a matching normal map (the pebbles and the seams' grooves). Our own, drawn here: no logos, no text.
#   blender -b --factory-startup -P tools/roblox/basketball_tex.py -- <out dir>   (numpy; saved through bpy)
#   -> basketball_color.png, basketball_normal.png (1024 x 512)
# Seams (the classic eight-panel ball): two great circles crossing at the +-x poles (the planes y = 0 and z = 0) and the
# two curved side seams, each a long oval looping round one of the +-z poles between them, crossed only by the y = 0
# circle, reaching out toward the crossings and narrow across (|z| = 0.62 + 0.82 y^2 - 0.31 x^2). (29 Nov, main: the
# first map had the ovals round the crossings, so a ball read as two straight seams only.)
import sys, os, math
import numpy as np

W, H = 1024, 512

def save(arr, path, srgb=True):
    """arr: H x W x 3 floats 0..1, row 0 the TOP of the picture; saved as a PNG through Blender"""
    import bpy
    img = bpy.data.images.new(os.path.basename(path), W, H, alpha=False)
    img.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    rgba = np.concatenate([arr[::-1], np.ones((H, W, 1))], -1).astype(np.float32)   # (Blender's rows run bottom up)
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw = path; img.file_format = 'PNG'
    img.save()

def main(out):
    u = (np.arange(W) + 0.5) / W
    v = (np.arange(H) + 0.5) / H
    U, V = np.meshgrid(u, v)
    lon = 2 * math.pi * U - math.pi
    lat = math.pi / 2 - math.pi * V
    x, y, z = np.cos(lat) * np.cos(lon), np.sin(lat), np.cos(lat) * np.sin(lon)
    # distance to each seam (on the unit sphere, roughly in radians)
    d_gy = np.abs(y)                                                   # the great circle y = 0
    d_gz = np.abs(z)                                                   # the great circle z = 0
    f = np.abs(z) - 0.62 - 0.82 * y * y + 0.31 * x * x                  # the curved side seams (round +-z)
    gx, gy, gz = 0.62 * x, -1.64 * y, np.sign(z)
    gn = np.sqrt(gx * gx + gy * gy + gz * gz)
    d_c = np.abs(f) / gn
    d = np.minimum(np.minimum(d_gy, d_gz), d_c)
    seam = np.clip((0.016 - d) / 0.006, 0.0, 1.0)                       # the black line (soft 0.006 edge)
    groove = np.clip((0.034 - d) / 0.034, 0.0, 1.0)                     # the groove the seam sits in
    # pebbles: a field of small round bumps (3D, so no seam at the map's edge or the poles)
    rng = np.random.default_rng(7)
    P = np.stack([x, y, z], -1)
    bump = np.zeros_like(x)
    for k in range(3):
        freq = (38.0, 55.0, 80.0)[k]
        R = np.linalg.qr(rng.normal(size=(3, 3)))[0]
        q = (P @ R.T) * freq
        cell = q - np.floor(q) - 0.5
        bump += (1.0 - np.clip(np.sqrt((cell * cell).sum(-1)) / 0.5, 0, 1)) ** 2 * (0.6 if k == 0 else 0.3)
    bump /= bump.max()
    hgt = 0.7 * bump - 1.6 * groove                                    # the height: pebbles up, the seams' groove down
    # colour: a warm basketball orange, a little darker in the pebbles' valleys, a soft worn mottling
    base = np.array([196, 104, 46], float) / 255.0
    mott = 0.94 + 0.06 * np.sin(5 * x + 3 * y) * np.cos(4 * z - 2 * x)
    col = base[None, None, :] * (0.86 + 0.14 * bump)[..., None] * mott[..., None]
    col = col * (1 - 0.25 * groove)[..., None]
    col = col * (1 - seam)[..., None] + np.array([28, 24, 22], float)[None, None, :] / 255.0 * seam[..., None]
    save(np.clip(col, 0, 1), os.path.join(out, 'basketball_color.png'))
    # the normal map (tangent space, OpenGL +y): from the height's slopes along u and v
    du = np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1)
    dv = np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0)
    dv[0, :] = 0; dv[-1, :] = 0
    s = 2.2
    nx, ny, nz = -du * s, dv * s, np.ones_like(hgt)
    n = np.sqrt(nx * nx + ny * ny + nz * nz)
    nrm = np.stack([nx / n, ny / n, nz / n], -1) * 0.5 + 0.5
    save(np.clip(nrm, 0, 1), os.path.join(out, 'basketball_normal.png'), srgb=False)
    print('WROTE', out)

if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    main(args[0] if args else '.')
