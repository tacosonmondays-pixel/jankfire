# Lays out noprim_sheet.py's panels as one side-by-side sheet: the live Hat Trick on top, the no-primitives one under
# it; three-quarter, in hand, flat from the left. A working sheet for the owner, never an upload.
#   py tools/roblox/noprim_compose.py <panel_dir> <out.png> [live caption] [new caption]
import sys, os
from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1], sys.argv[2]
cap_live = sys.argv[3] if len(sys.argv) > 3 else 'LIVE: kit boxes'
cap_np = sys.argv[4] if len(sys.argv) > 4 else 'NEW: drawn curves, no primitives'
PW, PH = 620, 386           # a panel (the renders are 900 x 560)
LW, TOP, GAP = 190, 52, 10
BG, CARD, INK, SUB = (28, 29, 34), (206, 209, 216), (236, 237, 240), (150, 153, 162)


def font(size, bold=False):
    for name in (('segoeuib.ttf' if bold else 'segoeui.ttf'), 'arial.ttf'):
        try: return ImageFont.truetype(os.path.join(os.environ.get('WINDIR', 'C:/Windows'), 'Fonts', name), size)
        except OSError: pass
    return ImageFont.load_default()


cols = [('q', 'three-quarter'), ('hand', 'in hand (game pose)'), ('side', 'left side, same scale')]
rows = [('live', cap_live), ('np', cap_np)]
W = LW + len(cols) * (PW + GAP) + GAP
H = TOP + len(rows) * (PH + GAP) + GAP
sheet = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(sheet)
for c, (key, title) in enumerate(cols):
    d.text((LW + GAP + c * (PW + GAP) + 8, 14), title, font=font(22, True), fill=INK)
for r, (tag, caption) in enumerate(rows):
    y = TOP + GAP + r * (PH + GAP)
    head, _, rest = caption.partition(':')
    d.text((16, y + 12), head, font=font(26, True), fill=INK)
    words, line, ly = rest.split(), '', y + 52
    for w in words:
        if d.textlength((line + ' ' + w).strip(), font=font(17)) > LW - 26:
            d.text((16, ly), line, font=font(17), fill=SUB); ly += 22; line = w
        else: line = (line + ' ' + w).strip()
    if line: d.text((16, ly), line, font=font(17), fill=SUB)
    for c, (key, _) in enumerate(cols):
        x = LW + GAP + c * (PW + GAP)
        card = Image.new('RGBA', (900, 560), CARD + (255,))
        p = Image.open(os.path.join(src, '%s_%s.png' % (tag, key))).convert('RGBA')
        card.alpha_composite(p)
        sheet.paste(card.convert('RGB').resize((PW, PH), Image.LANCZOS), (x, y))
sheet.save(out)
print('SHEET', out, sheet.size)
