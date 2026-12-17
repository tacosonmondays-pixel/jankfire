# Readies a baked Route T skin (artist_kit's K.glb, its colour atlas inside) for upload (17 Dec 2026, the two Christmas
# skins): the atlas's unused flat grey is filled with the nearest painted colour, so no UV island stands out as a shape
# of its own on the uploaded picture (two rope loops read as a figure), and, asked for, two plain defects are mended:
#   --specks              the bake's stray bright pixels on a flat colour (a 5 px median where a pixel stands alone)
#   --bore z,r,y          a black disc facing the muzzle (file metres): a bore that showed the pale slide behind it
# run: py tools/roblox/atlas_clean.py <in.glb> <out.glb> [--specks] [--bore=-0.2487,0.0074,0.03]
#   smg@smg_evergreen        xmas-c/w_smg@smg_evergreen.glb -> src/
#   pistol@pistol_candycane  gun_sets_xmas_a.py -- build's bake -> src/, --specks --bore=-0.2487,0.0074,0.03
import sys, json, struct, io, math
import numpy as np
from PIL import Image
from scipy import ndimage

GREY = (92, 92, 92)  # (artist_kit's unused texels)


def load(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]
    return json.loads(b[20:20 + n]), b[28 + n:28 + n + struct.unpack('<I', b[20 + n:24 + n])[0]]


def save(p, j, views):
    out = b''
    for w, d in zip(j['bufferViews'], views):
        while len(out) % 4: out += b'\0'
        w['byteOffset'] = len(out); w['byteLength'] = len(d); out += d
    while len(out) % 4: out += b'\0'
    j['buffers'][0]['byteLength'] = len(out)
    js = json.dumps(j, separators=(',', ':')).encode()
    while len(js) % 4: js += b' '
    with open(p, 'wb') as fh:
        fh.write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(out)) + struct.pack('<II', len(js), 0x4E4F534A) + js
                 + struct.pack('<II', len(out), 0x004E4942) + out)


def clean(png, specks):
    a = np.array(Image.open(io.BytesIO(png)).convert('RGB'))
    if specks:
        m = np.stack([ndimage.median_filter(a[..., c], 5) for c in range(3)], 2)
        d = np.abs(a.astype(int) - m).max(2) > 14
        a = np.where((d & (ndimage.uniform_filter(d.astype(float), 7) < 0.16))[..., None], m, a)
    hole = np.abs(a.astype(int) - np.array(GREY)).max(2) <= 2
    lab, k = ndimage.label(hole)
    hole = np.isin(lab, 1 + np.where(ndimage.sum(hole, lab, range(1, k + 1)) >= 12)[0])
    i = ndimage.distance_transform_edt(hole, return_distances=False, return_indices=True)
    o = a[i[0], i[1]]
    for _ in range(6): o = np.where(hole[..., None], ndimage.uniform_filter(o.astype(float), (9, 9, 1)).astype(np.uint8), o)
    buf = io.BytesIO(); Image.fromarray(o).save(buf, 'PNG', optimize=True)
    print('atlas', a.shape[:2], 'filled', int(hole.sum()), 'px')
    return buf.getvalue()


def bore(j, views, z, r, y, n=24):
    p = np.array([(0, y, z)] + [(r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n), z) for k in range(n)], '<f4')
    nm = np.tile(np.array([0, 0, -1], '<f4'), (n + 1, 1))
    ix = np.array([v for k in range(n) for v in (0, 1 + (k + 1) % n, 1 + k)], '<u2')
    acc = []
    for d, kind, ct, t in ((p, 'VEC3', 5126, 34962), (nm, 'VEC3', 5126, 34962), (ix, 'SCALAR', 5123, 34963)):
        j['bufferViews'].append({'buffer': 0, 'target': t}); views.append(d.tobytes())
        a = {'bufferView': len(views) - 1, 'componentType': ct, 'count': len(d), 'type': kind}
        if d is p: a['min'], a['max'] = p.min(0).tolist(), p.max(0).tolist()
        j['accessors'].append(a); acc.append(len(j['accessors']) - 1)
    mat = next(k for k, m in enumerate(j['materials']) if m['name'] == 'black')
    j['meshes'].append({'name': 'body_wzN.009', 'primitives': [{'attributes': {'POSITION': acc[0], 'NORMAL': acc[1]}, 'indices': acc[2], 'material': mat}]})
    j['nodes'].append({'name': 'body_wzN.009', 'mesh': len(j['meshes']) - 1})
    next(x for x in j['nodes'] if x.get('children'))['children'].append(len(j['nodes']) - 1)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    j, bb = load(args[0])
    views = [bb[w.get('byteOffset', 0):w.get('byteOffset', 0) + w['byteLength']] for w in j['bufferViews']]
    k = j['images'][0]['bufferView']
    views[k] = clean(views[k], '--specks' in sys.argv)
    for a in sys.argv[1:]:
        if a.startswith('--bore='): bore(j, views, *map(float, a[7:].split(',')))
    save(args[1], j, views)
    print('wrote', args[1])
