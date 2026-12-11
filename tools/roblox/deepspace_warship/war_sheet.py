# compose a warship takes sheet: rows q (front 3/4), h (low hero), r (rear 3/4), then side + top silhouettes
#   py -I war_sheet.py <dir> <prefix C|W> [labels]
import sys, os
from PIL import Image, ImageDraw
D = sys.argv[1]; P = sys.argv[2]
names = ['%s%d' % (P, i) for i in range(1, 5)]
rows = []
for kind in ('q', 'h', 'r'):
    ims = [Image.open(os.path.join(D, '%s_%s.png' % (kind, n))).convert('RGB') for n in names]
    w, h = ims[0].size
    row = Image.new('RGB', (w * 4, h))
    for i, im in enumerate(ims): row.paste(im, (i * w, 0))
    rows.append(row)
W = rows[0].size[0]
for f in ('sil_side.png', 'sil_top.png'):
    s = Image.open(os.path.join(D, f)).convert('RGB')
    s = s.resize((W, int(s.size[1] * W / s.size[0])))
    # crop the white margins top and bottom
    px = s.convert('L').point(lambda v: 255 if v < 128 else 0)
    bb = px.getbbox()
    if bb: s = s.crop((0, max(0, bb[1] - 20), W, min(s.size[1], bb[3] + 20)))
    rows.append(s)
H = sum(r.size[1] for r in rows)
out = Image.new('RGB', (W, H), (255, 255, 255)); y = 0
for r in rows: out.paste(r, (0, y)); y += r.size[1]
d = ImageDraw.Draw(out)
for i, n in enumerate(names): d.text((i * W // 4 + 16, 12), n, fill=(255, 255, 255))
out.save(os.path.join(D, 'sheet.png'))
out.resize((W // 2, H // 2)).save(os.path.join(D, 'sheet_small.png'))
print('SHEET', out.size)
