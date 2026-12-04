# Rank emblems, flat 3D: the lines and the final pictures (after rank_emblems.py).
#   py -3.12 tools/roblox/rank_emblems_post.py <dir> [sheet.png]
# For each <tier>_shade.png + <tier>_id.png (1024 px): a crisp dark outline round the whole emblem (its silhouette,
# grown), thin dark lines where one part meets another (from the ID pass), then down to 512 px -> <tier>.png.
# With a sheet path: every tier big (128) and small (32) on a dark, a light and a busy background, for the critics.
import sys, os, glob
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont

D = sys.argv[1]
SHEET = sys.argv[2] if len(sys.argv) > 2 else None
INK = (22, 20, 30)
# (round 1 critics: the outline was under 1 px at 32 and the part lines hairline and broken: 18 px and 6 px at 512 now)
# (round 6: the thick outline filled the gaps between feathers and wings, so winged tiers went to blobs at 32 px; the
# part lines want about half the outline's weight)
OUTLINE_PX = 28     # at 1024: 14 px at 512, under 1 px at 32
LINE_PX = 13        # the part lines at 1024, about half the outline

ORDER = ["iron", "bronze", "silver", "gold", "platinum", "diamond", "master", "apex",
         "napkin", "cardboard", "paperbag", "ducttape", "sheetmetal", "glass", "duck"]

def grow(mask: Image.Image, px: int) -> Image.Image:
    # a round dilation: max filters of odd size, repeated (keeps the outline even round corners)
    m = mask
    step = 5
    done = 0
    while done < px:
        k = min(step, (px - done) * 2 + 1)
        if k % 2 == 0: k += 1
        m = m.filter(ImageFilter.MaxFilter(k))
        done += k // 2
    return m

def emblem(tier, outline=None, suffix=""):
    sh = Image.open(os.path.join(D, tier + "_shade.png")).convert("RGBA")
    idp = Image.open(os.path.join(D, tier + "_id.png")).convert("RGBA")
    a = np.array(sh)[:, :, 3]
    ida = np.array(idp)
    idc = ida[:, :, :3].astype(np.int32)
    key = idc[:, :, 0] * 65536 + idc[:, :, 1] * 256 + idc[:, :, 2]
    solid = ida[:, :, 3] > 200
    # part lines: a pixel whose right or lower neighbour is another part (both solid)
    edge = np.zeros(key.shape, bool)
    dx = (key[:, 1:] != key[:, :-1]) & solid[:, 1:] & solid[:, :-1]
    dy = (key[1:, :] != key[:-1, :]) & solid[1:, :] & solid[:-1, :]
    edge[:, 1:] |= dx; edge[1:, :] |= dy
    lines = Image.fromarray((edge * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(LINE_PX))
    lines = lines.filter(ImageFilter.GaussianBlur(0.8))
    # the outline: the silhouette grown, soft edge kept
    sil = Image.fromarray(a)
    out = grow(sil, outline or OUTLINE_PX).filter(ImageFilter.GaussianBlur(1.0))
    W, H = sh.size
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ink = Image.new("RGBA", (W, H), INK + (255,))
    canvas.paste(ink, (0, 0), out)
    canvas = Image.alpha_composite(canvas, sh)
    la = np.array(lines).astype(np.float32) / 255 * (a.astype(np.float32) / 255)
    lmask = Image.fromarray((la * 255).astype(np.uint8))
    canvas.paste(Image.new("RGBA", (W, H), INK + (255,)), (0, 0), lmask)
    # keep the alpha from the outline + emblem (paste above wrote full alpha inside)
    final = canvas.resize((512, 512), Image.LANCZOS)
    final.save(os.path.join(D, tier + suffix + ".png"))
    return final

def busy_bg(w, h):
    # a stand-in for the hub behind a card: warm stripes and blocks, so the outline has to work
    im = Image.new("RGB", (w, h), (196, 172, 140))
    dr = ImageDraw.Draw(im)
    for i in range(0, w, 18): dr.rectangle([i, 0, i + 8, h], fill=(170, 140, 104))
    for j in range(0, h, 40): dr.rectangle([0, j, w, j + 10], fill=(232, 220, 196))
    dr.ellipse([w * 0.6, h * 0.1, w * 1.1, h * 0.7], fill=(40, 60, 110))
    return im

def sheet(pics, path):
    tiers = [t for t in ORDER if t in pics]
    big, small, pad = 128, 32, 16
    bgs = [("dark", (21, 20, 28)), ("light", (232, 228, 218)), ("busy", None)]
    colw = big + pad
    W = pad + 120 + len(tiers) * colw
    rowh = big + small + pad * 3
    H = pad + 28 + len(bgs) * rowh + 200
    im = Image.new("RGB", (W, H), (36, 36, 44))
    dr = ImageDraw.Draw(im)
    try: font = ImageFont.truetype("arial.ttf", 13)
    except Exception: font = ImageFont.load_default()
    for i, t in enumerate(tiers):
        dr.text((pad + 120 + i * colw + 4, pad), t.upper(), fill=(230, 230, 240), font=font)
    for r, (name, col) in enumerate(bgs):
        y0 = pad + 28 + r * rowh
        dr.text((pad, y0 + 50), name, fill=(200, 200, 210), font=font)
        x0 = pad + 120
        bw = len(tiers) * colw
        if col: dr.rectangle([x0 - 8, y0 - 6, x0 + bw, y0 + rowh - pad], fill=col)
        else: im.paste(busy_bg(bw + 8, rowh - pad + 6), (x0 - 8, y0 - 6))
        for i, t in enumerate(tiers):
            p = pics[t]
            b = p.resize((big, big), Image.LANCZOS)
            s = SMALLS.get(t, p).resize((small, small), Image.LANCZOS)
            im.paste(b, (x0 + i * colw, y0), b)
            im.paste(s, (x0 + i * colw + (big - small) // 2, y0 + big + pad // 2), s)
    # one row at 64 on the panel colour the UI uses
    y0 = pad + 28 + len(bgs) * rowh
    dr.rectangle([pad + 112, y0 - 6, W - pad, y0 + 84], fill=(34, 33, 46))
    dr.text((pad, y0 + 28), "panel 64", fill=(200, 200, 210), font=font)
    for i, t in enumerate(tiers):
        m = pics[t].resize((64, 64), Image.LANCZOS)
        im.paste(m, (pad + 120 + i * colw + 32, y0 + 4), m)
    im = im.crop((0, 0, W, y0 + 100))
    im.save(path)

pics = {}
SMALLS = {}
for t in ORDER:
    if os.path.exists(os.path.join(D, t + "_shade.png")):
        pics[t] = emblem(t)
        # (round 8: a heavier outline for 48 px and under, about 2 px at 32: RankedStyle picks it for small badges)
        SMALLS[t] = emblem(t, 56, "_small")
        print("emblem", t)
if SHEET: sheet(pics, SHEET); print("sheet", SHEET)
