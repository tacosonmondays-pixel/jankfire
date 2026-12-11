# Contact sheets of fp_audit.py's first-person renders: each render cut to the gun's corner of the screen, packed into
# sheets with its key and its numbers, in the order asked (default: the "stacked pieces" score, worst first).
#   py tools/roblox/fp_compose.py <audit_dir> <out_prefix> [--cols 6] [--rows 6] [--order key1,key2,...]
#   -> <out_prefix>_1.png, _2.png ...
import sys, os, json, math
from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1], sys.argv[2]
args = sys.argv[3:]
def opt(name, d):
    return args[args.index(name) + 1] if name in args else d
COLS, ROWS = int(opt('--cols', 6)), int(opt('--rows', 6))
TW, TH = 330, 190
audit = json.load(open(os.path.join(src, 'audit.json')))


def font(size):
    for name in ('segoeuib.ttf', 'arial.ttf'):
        try: return ImageFont.truetype(os.path.join(os.environ.get('WINDIR', 'C:/Windows'), 'Fonts', name), size)
        except OSError: pass
    return ImageFont.load_default()


def score(m):
    """higher = more 'stacked': loose solids per piece, box-facing surface, facet edges"""
    return m['islands'] / max(1, m['pieces']) * 0.5 + m['axis'] * 4 + m['facets'] * 0.08


order = opt('--order', None)
keys = order.split(',') if order else sorted(audit, key=lambda k: -score(audit[k]))
keys = [k for k in keys if os.path.exists(os.path.join(src, k + '.png'))]
per = COLS * ROWS
for s in range(math.ceil(len(keys) / per)):
    sheet = Image.new('RGB', (COLS * TW, ROWS * TH), (24, 25, 30))
    d = ImageDraw.Draw(sheet)
    for i, k in enumerate(keys[s * per:(s + 1) * per]):
        im = Image.open(os.path.join(src, k + '.png')).convert('RGB')
        w, h = im.size
        cut = im.crop((int(w * 0.42), int(h * 0.42), w, h)).resize((TW - 4, TH - 4), Image.LANCZOS)
        x, y = (i % COLS) * TW, (i // COLS) * TH
        sheet.paste(cut, (x + 2, y + 2))
        m = audit.get(k, {})
        n = s * per + i + 1
        d.rectangle((x + 2, y + 2, x + TW - 3, y + 22), fill=(24, 25, 30))
        d.text((x + 6, y + 3), '%d %s' % (n, k), font=font(15), fill=(240, 240, 244))
        if m:
            d.text((x + 6, y + TH - 22), 'isl %d/%d  axis %.2f  facet %.0f m' % (m['islands'], m['pieces'], m['axis'], m['facets']),
                   font=font(13), fill=(255, 220, 120))
    p = '%s_%d.png' % (out, s + 1)
    sheet.save(p)
    print('SHEET', p, len(keys[s * per:(s + 1) * per]))
