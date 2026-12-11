# xmas_icon_sheet.py out.jpg "label=icon.png" ... [--thumb thumb.png]: each icon at 512, 150 and 64 px (the small ones with
# Roblox-style rounded corners), on the site's dark grey, plus the thumbnail small for the "same set" check
import sys
from PIL import Image, ImageDraw, ImageFont
args = sys.argv[2:]
thumb = None
if '--thumb' in args:
    i = args.index('--thumb'); thumb = args[i + 1]; args = args[:i] + args[i + 2:]
items = [a.split('=', 1) for a in args]
try: font = ImageFont.truetype('arial.ttf', 22)
except Exception: font = ImageFont.load_default()
BG = (25, 26, 31); M = 24
def rounded(im, n):
    im = im.resize((n, n), Image.LANCZOS)
    mask = Image.new('L', (n * 4, n * 4), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, n * 4 - 1, n * 4 - 1), radius=int(n * 4 * 0.1), fill=255)
    out = Image.new('RGB', (n, n), BG); out.paste(im, (0, 0), mask.resize((n, n), Image.LANCZOS))
    return out
rowh = 512 + 2 * M + 30
W = M + 512 + M + 150 + M + 64 + M + (480 + M if thumb else 0)
sheet = Image.new('RGB', (W, rowh * len(items)), BG)
d = ImageDraw.Draw(sheet)
for r, (label, path) in enumerate(items):
    im = Image.open(path).convert('RGB')
    y = r * rowh + M
    d.text((M, y), label, fill=(225, 228, 236), font=font)
    y += 30
    sheet.paste(im.resize((512, 512), Image.LANCZOS), (M, y))
    x = M + 512 + M
    sheet.paste(rounded(im, 150), (x, y)); d.text((x, y + 156), '150 px', fill=(150, 155, 170), font=font)
    x += 150 + M
    sheet.paste(rounded(im, 64), (x, y)); d.text((x, y + 70), '64', fill=(150, 155, 170), font=font)
    if thumb and r == 0:
        x += 64 + M
        t = Image.open(thumb).convert('RGB'); t = t.resize((480, 270), Image.LANCZOS)
        sheet.paste(t, (x, y)); d.text((x, y + 276), 'the Christmas thumbnail', fill=(150, 155, 170), font=font)
sheet.save(sys.argv[1], quality=92)
print('SHEET', sys.argv[1], sheet.size)
