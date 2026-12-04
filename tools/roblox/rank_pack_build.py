# Rank emblems from the RhosGFX "Vector Ranks" pack (CC0, no credit required; the owner's pick "pack A", 4 Dec 2026;
# our Blender set, rank_emblems.py, is retired but kept). Picks one outlined shape family per ladder, a colourway and a
# rising rank step per tier, renders each from its SVG (rank_pack_raster.py: crisp at any size), crops, centres, and
# writes the upload-ready pictures:
#   <tier>.png        512 px, the emblem filling 80% (Iron) to 96% (Apex) of the frame: the big ones still grow a little
#   <tier>_small.png  512 px, filling 94% at every tier plus a thin light keyline: RankedStyle shows it at 48 px and under
#   <tier>_shine.png  the effect tiers' white silhouettes (no outline): the shine sweep's mask
#   sheet.png         every tier at 128 and 32 px on dark, light and busy backgrounds, plus a 64 px panel row
#   py -3.12 tools/roblox/rank_pack_build.py <pack dir (…/rhosgfx-vector-ranks)> <out dir>
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rank_pack_raster import render

PACK, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
# tier: (family, colourway, rank step). the main ladder on shields, the party ladder on hexagons, so the two never mix
PICK = {
    "iron": ("Shield", "Onyx", 1), "bronze": ("Shield", "Bronze", 2), "silver": ("Shield", "Silver", 4),
    "gold": ("Shield", "Gold", 5), "platinum": ("Shield", "Platinum", 7), "diamond": ("Shield", "Sapphire", 9),
    "master": ("Shield", "Amethyst", 11), "apex": ("Shield", "Ruby", 12),
    "napkin": ("Hexagon", "Silver", 1), "cardboard": ("Hexagon", "Wood", 3), "paperbag": ("Hexagon", "Bronze", 5),
    "ducttape": ("Hexagon", "Onyx", 6), "sheetmetal": ("Hexagon", "Sapphire", 8), "glass": ("Hexagon", "Platinum", 10),
    "duck": ("Hexagon", "Gold", 12),
}
MAIN = ["iron", "bronze", "silver", "gold", "platinum", "diamond", "master", "apex"]
PARTY = ["napkin", "cardboard", "paperbag", "ducttape", "sheetmetal", "glass", "duck"]
ORDER = MAIN + PARTY
FX_TIERS = ["gold", "platinum", "diamond", "master", "apex", "glass", "duck"]
N = 512

def svg(tier):
    fam, col, step = PICK[tier]
    return os.path.join(PACK, "v1", fam, f"{fam} (outline)", col, f"{fam.lower()}-{col.lower()}-{step}.svg")

def bbox(im):
    a = np.array(im)[:, :, 3]
    ys, xs = np.nonzero(a > 6)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1

def framed(tier, fill):
    # measure at 256, then render big enough that the emblem's longer side is fill * N, crop, centre on N x N
    probe = render(svg(tier), 256, ss=2)
    x0, y0, x1, y1 = bbox(probe)
    frac = max(x1 - x0, y1 - y0) / 256
    R = int(round(N * fill / frac))
    im = render(svg(tier), R, ss=3)
    x0, y0, x1, y1 = bbox(im)
    crop = im.crop((x0, y0, x1, y1))
    out = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    out.alpha_composite(crop, ((N - crop.width) // 2, (N - crop.height) // 2))
    return out

KEY = (190, 190, 206)
def keyline(im, px=12):
    # (the r9 readability lesson: a dark outline vanishes on dark panels at 32 px) a thin light line outside the pack's
    # own dark outline, about half a pixel at 32: the small pictures only
    a = im.split()[3].point(lambda v: 255 if v > 100 else 0)
    k = a
    for _ in range(px // 2): k = k.filter(ImageFilter.MaxFilter(3))
    k = k.filter(ImageFilter.GaussianBlur(1.0)).point(lambda v: int(v * 0.85))
    out = Image.new("RGBA", im.size, KEY + (0,)); out.putalpha(k)
    out.alpha_composite(im)
    return out

def grow_fill(tier):
    lad = MAIN if tier in MAIN else PARTY
    return 0.80 + 0.16 * lad.index(tier) / (len(lad) - 1)

pics, smalls = {}, {}
for t in ORDER:
    pics[t] = framed(t, grow_fill(t)); pics[t].save(os.path.join(OUT, t + ".png"))
    smalls[t] = keyline(framed(t, 0.94)); smalls[t].save(os.path.join(OUT, t + "_small.png"))
    print("emblem", t, PICK[t])
for t in FX_TIERS:
    a = pics[t].split()[3]
    # pulled in past the pack's dark outline (about 4% of the emblem), so the shine never rides the outline
    a = a.point(lambda v: 255 if v > 128 else 0).filter(ImageFilter.MinFilter(15)).filter(ImageFilter.GaussianBlur(1.2))
    w = Image.new("RGBA", (N, N), (255, 255, 255, 0)); w.putalpha(a)
    w.save(os.path.join(OUT, t + "_shine.png"))
    print("shine", t)

# the sheet (the r15 layout)
def busy_bg(w, h):
    im = Image.new("RGB", (w, h), (196, 172, 140))
    dr = ImageDraw.Draw(im)
    for i in range(0, w, 18): dr.rectangle([i, 0, i + 8, h], fill=(170, 140, 104))
    for j in range(0, h, 40): dr.rectangle([0, j, w, j + 10], fill=(232, 220, 196))
    dr.ellipse([w * 0.6, h * 0.1, w * 1.1, h * 0.7], fill=(40, 60, 110))
    return im
big, small, pad = 128, 32, 16
bgs = [("dark", (21, 20, 28)), ("light", (232, 228, 218)), ("busy", None)]
colw = big + pad
W = pad + 120 + len(ORDER) * colw
rowh = big + small + pad * 3
H = pad + 28 + len(bgs) * rowh + 200
im = Image.new("RGB", (W, H), (36, 36, 44))
dr = ImageDraw.Draw(im)
try: font = ImageFont.truetype("arial.ttf", 13)
except Exception: font = ImageFont.load_default()
for i, t in enumerate(ORDER):
    dr.text((pad + 120 + i * colw + 4, pad), t.upper(), fill=(230, 230, 240), font=font)
for r, (name, col) in enumerate(bgs):
    y0 = pad + 28 + r * rowh
    dr.text((pad, y0 + 50), name, fill=(200, 200, 210), font=font)
    x0 = pad + 120; bw = len(ORDER) * colw
    if col: dr.rectangle([x0 - 8, y0 - 6, x0 + bw, y0 + rowh - pad], fill=col)
    else: im.paste(busy_bg(bw + 8, rowh - pad + 6), (x0 - 8, y0 - 6))
    for i, t in enumerate(ORDER):
        b = pics[t].resize((big, big), Image.LANCZOS)
        s = smalls[t].resize((small, small), Image.LANCZOS)
        im.paste(b, (x0 + i * colw, y0), b)
        im.paste(s, (x0 + i * colw + (big - small) // 2, y0 + big + pad // 2), s)
y0 = pad + 28 + len(bgs) * rowh
dr.rectangle([pad + 112, y0 - 6, W - pad, y0 + 84], fill=(34, 33, 46))
dr.text((pad, y0 + 28), "panel 64", fill=(200, 200, 210), font=font)
for i, t in enumerate(ORDER):
    m = pics[t].resize((64, 64), Image.LANCZOS)
    im.paste(m, (pad + 120 + i * colw + 32, y0 + 4), m)
im = im.crop((0, 0, W, y0 + 100))
im.save(os.path.join(OUT, "sheet.png"))
print("sheet", os.path.join(OUT, "sheet.png"))
