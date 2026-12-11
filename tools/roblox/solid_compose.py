# The before/after sheet for the solid rebuilds (tools/roblox/gun_solid.py) against the live models: per gun two rows,
# LIVE then SOLID, each four panels from tools/roblox/fp_audit.py --views: in hand (the game's first-person hold, cut
# to the gun's corner of the screen), the three-quarter, the flat side, from below (where the parts join).
#   py tools/roblox/solid_compose.py <live_dir> <new_dir> <out.png> key [key ...] [--note key=text ...] [--label NEW]
import sys, os
from PIL import Image, ImageDraw, ImageFont

args = sys.argv[1:]
live, new, out = args[0], args[1], args[2]
keys, notes, label = [], {}, 'SOLID'
i = 3
while i < len(args):
    if args[i] == '--note':
        k, t = args[i + 1].split('=', 1); notes[k] = t; i += 2
    elif args[i] == '--label':
        label = args[i + 1]; i += 2
    else:
        keys.append(args[i]); i += 1


def font(px):
    for f in ('C:/Windows/Fonts/segoeuib.ttf', 'C:/Windows/Fonts/arialbd.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f, px)
    return ImageFont.load_default()


PW, PH = 560, 315          # one panel (16:9)
HEAD, LAB = 46, 34
F1, F2 = font(26), font(20)


def panel(path, kind):
    im = Image.open(path).convert('RGB')
    if kind == 'hand':      # the gun's corner of the screen
        im = im.crop((int(im.width * 0.45), int(im.height * 0.4), im.width, im.height))
    return im.resize((PW, PH), Image.LANCZOS) if kind != 'hand' else im.resize(
        (PW, int(PW * im.height / im.width)), Image.LANCZOS).crop((0, 0, PW, PH))


rows = len(keys) * 2
VIEWS = (('hand', ''), ('q', '_q'), ('side', '_side'), ('low', '_low'))
sheet = Image.new('RGB', (LAB + len(VIEWS) * PW + (len(VIEWS) + 1) * 6, rows * (PH + 6) + len(keys) * HEAD + 8), (24, 25, 29))
d = ImageDraw.Draw(sheet)
y = 4
for k in keys:
    d.text((10, y + 8), k + ('   ' + notes[k] if k in notes else ''), font=F1, fill=(235, 235, 240))
    y += HEAD
    for tag, src, col in (('LIVE', live, (200, 120, 120)), (label, new, (130, 200, 140))):
        x = LAB
        for kind, suf in VIEWS:
            sheet.paste(panel(os.path.join(src, k + suf + '.png'), kind), (x, y)); x += PW + 6
        tl = Image.new('RGB', (PH, LAB - 6), (24, 25, 29))
        ImageDraw.Draw(tl).text((PH // 2 - 6 * len(tag), 4), tag, font=F2, fill=col)
        sheet.paste(tl.rotate(90, expand=True), (2, y))
        y += PH + 6
sheet.save(out)
print('SHEET', out, sheet.size)
