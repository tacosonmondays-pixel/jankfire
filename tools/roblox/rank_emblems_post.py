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
# (round 10, next to Rivals' craft: the big pictures lose the heavy black sticker line: a thin dark-violet outline, faint part
# lines. the small ones keep the heavy outline and the light keyline, for 32 px)
INK_BIG = (34, 26, 50)
# (round 1 critics: the outline was under 1 px at 32 and the part lines hairline and broken: 18 px and 6 px at 512 now)
# (round 6: the thick outline filled the gaps between feathers and wings, so winged tiers went to blobs at 32 px; the
# part lines want about half the outline's weight)
OUTLINE_PX = 16     # at 1024: 10 px at 512, about 2% of the width (round 12 critic, next to Rivals' even line)
LINE_PX = 7         # the part lines at 1024

ORDER = ["iron", "bronze", "silver", "gold", "platinum", "diamond", "master", "apex",
         "napkin", "cardboard", "paperbag", "ducttape", "sheetmetal", "glass", "duck"]

def grow(mask: Image.Image, px: int) -> Image.Image:
    # (round 12 critic: square max filters stair-stepped the outline) a near-round dilation: one pixel a step,
    # alternating a cross and a square neighbourhood, which grows an octagon instead of a square
    a = np.array(mask).astype(np.uint8)
    for i in range(px):
        b = a.copy()
        np.maximum(b[1:, :], a[:-1, :], out=b[1:, :]); np.maximum(b[:-1, :], a[1:, :], out=b[:-1, :])
        np.maximum(b[:, 1:], a[:, :-1], out=b[:, 1:]); np.maximum(b[:, :-1], a[:, 1:], out=b[:, :-1])
        if i % 2:
            np.maximum(b[1:, 1:], a[:-1, :-1], out=b[1:, 1:]); np.maximum(b[:-1, :-1], a[1:, 1:], out=b[:-1, :-1])
            np.maximum(b[1:, :-1], a[:-1, 1:], out=b[1:, :-1]); np.maximum(b[:-1, 1:], a[1:, :-1], out=b[:-1, 1:])
        a = b
    return Image.fromarray(a)

def padded(im, pad):
    if pad <= 0: return im
    W, H = im.size
    c = Image.new(im.mode, (W + 2 * pad, H + 2 * pad), (0, 0, 0, 0))
    c.paste(im, (pad, pad))
    return c

KEY = (190, 190, 206)  # the light keyline (the round-9 readability critic: the dark outline vanished on dark panels)

def emblem(tier, outline=None, suffix="", keyline=0, pad=0, line_alpha=0.45, ink=None):
    sh = padded(Image.open(os.path.join(D, tier + "_shade.png")).convert("RGBA"), pad)
    a = np.array(sh)[:, :, 3]
    idf = os.path.join(D, tier + "_id.png")
    if not os.path.exists(idf):
        # (round 12: no part lines; the outline takes each emblem's own darkest shade, the critic's "Rivals inks in the
        # tier's darkest tone, not one black")
        if ink is None:
            px = np.array(sh)[:, :, :3][a > 220].astype(np.float32)
            if len(px):
                lum = px @ np.array([0.3, 0.59, 0.11], np.float32)
                dark = px[lum <= np.percentile(lum, 12)].mean(0)
                ink = tuple(int(v) for v in np.clip(dark * 0.22 + np.array((14, 12, 20)) * 0.78, 0, 255))
        line_alpha = 0
        idp = Image.new("RGBA", sh.size, (0, 0, 0, 0))
    else:
        idp = padded(Image.open(idf).convert("RGBA"), pad)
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
    out = grow(sil, outline or OUTLINE_PX).filter(ImageFilter.GaussianBlur(0.6))
    W, H = sh.size
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if keyline > 0:
        # a thin light line outside the dark one, so the badge holds on dark panels too
        kl = grow(sil, (outline or OUTLINE_PX) + keyline).filter(ImageFilter.GaussianBlur(1.0))
        kl = Image.fromarray((np.array(kl).astype(np.float32) * 0.8).astype(np.uint8))
        canvas.paste(Image.new("RGBA", (W, H), KEY + (255,)), (0, 0), kl)
    inkc = ink or INK_BIG
    canvas.paste(Image.new("RGBA", (W, H), inkc + (255,)), (0, 0), out)
    canvas = Image.alpha_composite(canvas, sh)
    la = np.array(lines).astype(np.float32) / 255 * (a.astype(np.float32) / 255) * line_alpha
    lmask = Image.fromarray((la * 255).astype(np.uint8))
    canvas.paste(Image.new("RGBA", (W, H), inkc + (255,)), (0, 0), lmask)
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
        # (round 13: the light keyline down to under half a pixel at 32: the round-9 critic's light edge, the round-12
        # critic's "drop the grey ring")
        SMALLS[t] = emblem(t, 48, "_small", keyline=18, pad=110, line_alpha=0.35, ink=INK)
        print("emblem", t)
if SHEET: sheet(pics, SHEET); print("sheet", SHEET)
