# Damage-number DIGIT SPRITES (4 Dec 2026, the owner: "What about the better more stylized numbers over their head?").
# Three styles drawn here as our own sprites, one digit per image (main's upload exception: single digits only, 0-9, no
# words, nothing combined), from fonts already on this PC (Roblox's install ships them; nothing downloaded). Licences,
# checked 4 Dec 2026; both allow rendering the glyphs into our own images for a commercial game (the OFL does not
# cover what is made with a font; Reserved Font Names only bind renamed copies of the font files themselves):
#   Bangers           SIL Open Font License 1.1   (c) 2010 The Bangers Project Authors (googlefonts/bangers)
#   Montserrat Black  SIL Open Font License 1.1   (c) 2011 The Montserrat Project Authors (JulietaUla/Montserrat)
#   Oswald Bold       SIL Open Font License 1.1   (c) The Oswald Project Authors, Reserved Font Name Oswald
#   Denk One          SIL Open Font License 1.1   (c) 2012 Sorkin Type Co, Reserved Font Name Denk
#   Luckiest Guy      Apache License 2.0          (c) 2010 Brian J. Bonislawsky DBA Astigmatic
# The game puts the digits together per hit (HitPop), with the pop, drift and running total.
#   A RANSOM   each digit on its own tile with cut, jagged edges, black and white tiles taking turns, the fonts mixed;
#              a crit's tiles red and black over a burst. our own take on cut-out letters, not any game's letterforms
#   B COMIC    a heavy round digit, white with a thick black edge and a hard shadow down-right; a crit red on a burst
#   C SWIPE    white heavy digits on a rough brush-stroke band (black; a crit red, with a second stroke across)
#   python dmg_digits.py sheet <out.png> <scene_pc.jpg>     the owner's style sheet (1080p + phone, normal/crit/total)
#   python dmg_digits.py sprites <out folder> <A|B|C>       the 0-9 digit images for one style (normal and crit)
import math, os, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

FD = "C:/Users/soup2/AppData/Local/Roblox/Versions/version-6896a655bea04c9f/content/fonts/"
F = {
    "lucky": FD + "LuckiestGuy-Regular.ttf", "bangers": FD + "Bangers-Regular.ttf", "mont": FD + "Montserrat-Black.ttf",
    "oswald": FD + "Oswald-Bold.ttf", "denk": FD + "DenkOne-Regular.ttf",
}
RED, BLACK, WHITE = (232, 32, 40), (14, 12, 16), (250, 248, 244)


def font(name, size):
    return ImageFont.truetype(F[name], size)


def glyph(ch, fname, size, fill, stroke=0, stroke_fill=BLACK):
    f = font(fname, size)
    bb = f.getbbox(ch, stroke_width=stroke)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    im = Image.new("RGBA", (w + 4, h + 4), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((2 - bb[0], 2 - bb[1]), ch, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return im


def jag_poly(w, h, rnd, notch=0.12):
    # a cut-out tile: a quad with a few cuts along each edge
    pts = []
    corners = [(0, 0), (w, 0), (w, h), (0, h)]
    for i in range(4):
        (x0, y0), (x1, y1) = corners[i], corners[(i + 1) % 4]
        n = rnd.randint(1, 3)
        pts.append((x0 + rnd.uniform(-w, w) * 0.03, y0 + rnd.uniform(-h, h) * 0.03))
        for k in range(1, n + 1):
            t = k / (n + 1) + rnd.uniform(-0.08, 0.08)
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            nx, ny = -(y1 - y0), (x1 - x0)
            ln = math.hypot(nx, ny) or 1
            d = rnd.uniform(-1, 1) * notch * min(w, h)
            pts.append((x + nx / ln * d, y + ny / ln * d))
    return pts


def burst(w, h, seed, fill=BLACK, rim=WHITE):
    rnd = random.Random(seed)
    S = 3
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # (round 2, the critic: a round symmetric star is stock "POW" clip art, and with red tiles too close to one game's
    # look. ours is lopsided: swept back to the left like a hit's spray, a few long uneven points, short on the right)
    cx, cy, n = w * S * 0.54, h * S / 2, 9
    pts = []
    for i in range(n * 2):
        a = 0.2 + math.pi * i / n + rnd.uniform(-0.12, 0.12)
        sweep = 1.0 + 0.45 * max(0.0, -math.cos(a))  # longer points out to the left
        k = ((1.0 + rnd.uniform(-0.6, 0.6) * 0.5) * sweep) if i % 2 == 0 else (0.58 + rnd.uniform(-0.6, 0.6) * 0.2)
        pts.append((cx + math.cos(a) * w * S * 0.42 * k, cy + math.sin(a) * h * S * 0.47 * k))
    # (fit inside its own canvas: the swept points ran off the left edge)
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    m = 0.03
    sx = (w * S * (1 - 2 * m)) / (max(xs) - min(xs)); sy = (h * S * (1 - 2 * m)) / (max(ys) - min(ys))
    k2 = min(1.0, sx, sy)
    mx, my = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    pts = [((x - mx) * k2 + w * S / 2, (y - my) * k2 + h * S / 2) for x, y in pts]
    cx, cy = w * S / 2, h * S / 2
    d.polygon(pts, fill=rim + (255,))
    d.polygon([(cx + (x - cx) * 0.86, cy + (y - cy) * 0.82) for x, y in pts], fill=fill + (255,))
    return im.resize((w, h), Image.LANCZOS)


# ---------------------------------------------------------------- one digit, as a sprite
def digit_A(ch, size, crit, i, seed):
    rnd = random.Random(seed * 31 + i * 7 + ord(ch))
    fname = ["mont", "oswald", "denk", "bangers", "lucky"][(ord(ch) + i) % 5]
    dark = (i % 2 == 0)
    if crit:
        tile, ink = (RED, WHITE) if dark else (BLACK, RED)
    else:
        tile, ink = (BLACK, WHITE) if dark else (WHITE, BLACK)
    g = glyph(ch, fname, int(size * rnd.uniform(0.95, 1.1)), ink + (255,))
    pad = int(size * 0.16)
    w, h = g.width + pad * 2, g.height + pad * 2
    S = 3
    t = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    ImageDraw.Draw(t).polygon([(x * S, y * S) for x, y in jag_poly(w, h, rnd)], fill=tile + (255,))
    t = t.resize((w, h), Image.LANCZOS)
    # a thin edge so a white tile reads on a light wall
    edge = t.getchannel("A").filter(ImageFilter.MaxFilter(3))
    out = Image.new("RGBA", (w + 4, h + 4), (0, 0, 0, 0))
    e = Image.new("RGBA", (w + 4, h + 4), BLACK + (0,)); e.putalpha(Image.new("L", (w + 4, h + 4), 0)); e.paste(Image.new("RGBA", (w, h), BLACK + (255,)), (2, 2), edge)
    out.alpha_composite(e)
    out.alpha_composite(t, (2, 2))
    out.alpha_composite(g, (2 + pad, 2 + pad))
    return out.rotate((1 if i % 2 else -1) * rnd.uniform(2, 6), resample=Image.BICUBIC, expand=True) # (round 2: a steadier line)


def digit_B(ch, size, crit, i, seed):
    rnd = random.Random(seed * 17 + i * 5 + ord(ch))
    s = int(size * rnd.uniform(0.88, 1.16))
    st = max(3, int(s * 0.1))
    col = RED if crit else WHITE
    main = glyph(ch, "lucky", s, col + (255,), stroke=st)
    shadow = glyph(ch, "lucky", s, BLACK + (255,), stroke=st)
    off = max(3, int(s * 0.09))
    out = Image.new("RGBA", (main.width + off, main.height + off), (0, 0, 0, 0))
    out.alpha_composite(shadow, (off, off))
    out.alpha_composite(main, (0, 0))
    return out.rotate((1 if i % 2 else -1) * rnd.uniform(5, 12), resample=Image.BICUBIC, expand=True)


def digit_C(ch, size, crit, i, seed):
    rnd = random.Random(seed * 13 + i * 3 + ord(ch))
    s = int(size * rnd.uniform(0.92, 1.1))
    g = glyph(ch, "denk", s, WHITE + (255,), stroke=max(3, s // 10), stroke_fill=BLACK)
    # a forward lean, as if written fast
    w, h = g.size
    lean = 0.22
    g = g.transform((int(w + h * lean), h), Image.AFFINE, (1, lean, -h * lean, 0, 1, 0), resample=Image.BICUBIC)
    return g


def swipe(w, h, seed, color):
    # a rough brush stroke: a band with a ragged top and bottom and a dry, broken tail
    rnd = random.Random(seed)
    S = 3
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    top, bot = [], []
    n = 40
    for k in range(n + 1):
        x = w * S * k / n
        # (round 2: a full, even band that thins out only at its tail; small ragged edges, not tears)
        thick = h * S * (0.8 + 0.06 * math.sin(k * 0.5 + seed)) * (1 - 0.7 * max(0, (k - n * 0.82) / (n * 0.18)))
        mid = h * S * 0.5 + h * S * 0.04 * math.sin(k * 0.3 + seed * 2)
        top.append((x, mid - thick / 2 + rnd.uniform(-1, 1) * h * S * 0.018))
        bot.append((x, mid + thick / 2 + rnd.uniform(-1, 1) * h * S * 0.018))
    d.polygon(top + bot[::-1], fill=color + (255,))
    for k in range(6):  # dry bristle streaks off the tail
        y = h * S * rnd.uniform(0.3, 0.7)
        x0 = w * S * rnd.uniform(0.7, 0.85)
        d.line([(x0, y), (x0 + w * S * rnd.uniform(0.1, 0.2), y + rnd.uniform(-3, 3) * S)], fill=color + (255,), width=int(S * rnd.uniform(1.5, 3.5)))
    return im.resize((w, h), Image.LANCZOS).rotate(rnd.uniform(-6, 6), resample=Image.BICUBIC, expand=True)


# ---------------------------------------------------------------- a whole number, as the game would put it together
def number(style, text, crit, size, seed=1):
    fn = {"A": digit_A, "B": digit_B, "C": digit_C}[style]
    ds = [fn(ch, size, crit, i, seed) for i, ch in enumerate(text)]
    lap = {"A": 0.12, "B": 0.22, "C": 0.12}[style]
    W = sum(d.width for d in ds) - int(sum(d.width for d in ds[1:]) * lap)
    H = max(d.height for d in ds)
    pad = int(size * 1.0)
    out = Image.new("RGBA", (W + pad * 2, H + pad * 2), (0, 0, 0, 0))
    cx, cy = out.width / 2, out.height / 2
    if style == "C":
        sw = swipe(int(W * 1.35), int(H * 0.95), seed + len(text), RED if crit else BLACK)
        out.alpha_composite(sw, (int(cx - sw.width / 2), int(cy - sw.height / 2)))
        if crit:
            sw2 = swipe(int(W * 1.1), int(H * 0.45), seed + 9, BLACK).rotate(-14, resample=Image.BICUBIC, expand=True)
            out.alpha_composite(sw2, (int(cx - sw2.width / 2), int(cy - sw2.height / 2 + H * 0.18)))
    elif crit:
        b = burst(int(W * 1.9), int(H * 1.75), seed + len(text))
        out.alpha_composite(b, (int(cx - b.width / 2), int(cy - b.height / 2)))
    x = cx - W / 2
    for i, dimg in enumerate(ds):
        out.alpha_composite(dimg, (int(x), int(cy - dimg.height / 2 + (i % 2) * size * 0.04)))
        x += dimg.width * (1 - lap)
    return out


def sheet(out_path, scene_path):
    scene = Image.open(scene_path).convert("RGBA")
    pc = scene.resize((1920, int(scene.height * 1920 / scene.width)), Image.LANCZOS)
    # (the dummies sit round x 0.5, y 0.5 of the frame: a 1080p window of 920 x 430 there, at true pixel size)
    cx, cy = int(pc.width * 0.52), int(pc.height * 0.47)
    pc = pc.crop((cx - 520, cy - 250, cx + 520, cy + 180))
    ph = scene.resize((844, int(scene.height * 844 / scene.width)), Image.LANCZOS).crop((0, 0, 844, 390))
    k_pc, k_ph = 1.2, 0.62  # (HitPop's own size scale: 1080 / 900, and a phone's floor)
    TF = ImageFont.truetype(FD + "Montserrat-Black.ttf", 26)
    SF = ImageFont.truetype(FD + "Montserrat-Bold.ttf", 17)
    rows = []
    for st, name in (("A", "A  RANSOM"), ("B", "B  COMIC"), ("C", "C  SWIPE")):
        a = pc.copy()
        # (over the dummies' heads: the left one, the right one, the far group)
        for (txt, crit, x, y) in (("33", False, 492, 236), ("79", True, 812, 228), ("128", False, 612, 160)):
            n = number(st, txt, crit, int((46 if crit else 38) * k_pc), seed=len(txt) * 3 + x)
            a.alpha_composite(n, (x - n.width // 2, y - n.height // 2))
        b = ph.copy()
        for (txt, crit, x, y) in (("33", False, 422, 196), ("79", True, 553, 190), ("128", False, 470, 150)):
            n = number(st, txt, crit, int((46 if crit else 38) * k_ph), seed=len(txt) * 3 + x)
            b.alpha_composite(n, (x - n.width // 2, y - n.height // 2))
        row = Image.new("RGBA", (a.width + b.width + 60, max(a.height, b.height) + 46), (20, 18, 26, 255))
        d = ImageDraw.Draw(row)
        d.text((20, 10), name, font=TF, fill=WHITE)
        d.text((a.width + 40, 16), "phone 844 x 390", font=SF, fill=(190, 184, 210))
        d.text((300, 16), "1080p, true size: 33 body / 79 crit / 128 running total", font=SF, fill=(190, 184, 210))
        row.alpha_composite(a, (20, 40)); row.alpha_composite(b, (a.width + 40, 40))
        rows.append(row)
    W = max(r.width for r in rows); H = sum(r.height for r in rows) + 10 * (len(rows) - 1)
    out = Image.new("RGBA", (W, H), (12, 10, 16, 255))
    y = 0
    for r in rows:
        out.alpha_composite(r, (0, y)); y += r.height + 10
    out.convert("RGB").save(out_path, quality=92)
    print("sheet", out.size)


def sprites(folder, style):
    os.makedirs(folder, exist_ok=True)
    for crit in (False, True):
        for i, ch in enumerate("0123456789"):
            im = {"A": digit_A, "B": digit_B, "C": digit_C}[style](ch, 96, crit, i, 1)
            im.save(os.path.join(folder, f"{style}_{'crit' if crit else 'norm'}_{ch}.png"))
    print("sprites", style)


def game_b(folder):
    # (4 Dec 2026, the owner's pick: "B comic!! Easily") the game's digit images: B's heavy round digit, upright (the
    # game tips each one), a thick black edge and a hard shadow down-right baked in, every image the same height so the
    # digits share a baseline. white for a body hit, red for a crit; one digit per image (main's upload exception). and
    # the crit's lopsided burst. prints each digit's width / height, for HitPop's table
    os.makedirs(folder, exist_ok=True)
    size, H = 112, 152
    st = 11
    off = 10
    asp = {}
    for colname, col in (("white", WHITE), ("red", RED)):
        for ch in "0123456789":
            main = glyph(ch, "lucky", size, col + (255,), stroke=st)
            shadow = glyph(ch, "lucky", size, BLACK + (255,), stroke=st)
            f = font("lucky", size)
            asc = f.getbbox("0", stroke_width=st)
            w = main.width + off + 6
            im = Image.new("RGBA", (w, H), (0, 0, 0, 0))
            # one baseline for all: every digit's box top where "0"'s is
            bb = f.getbbox(ch, stroke_width=st)
            y = 6 + (bb[1] - asc[1])
            im.alpha_composite(shadow, (3 + off, y + off))
            im.alpha_composite(main, (3, y))
            im.save(os.path.join(folder, f"dmg_{colname}_{ch}.png"))
            asp[ch] = round(w / H, 3)
    b = burst(420, 300, 7)
    b.save(os.path.join(folder, "dmg_burst.png"))
    print("aspect", asp)


if __name__ == "__main__":
    if sys.argv[1] == "game":
        game_b(sys.argv[2]); sys.exit(0)
    if sys.argv[1] == "sheet":
        sheet(sys.argv[2], sys.argv[3])
    else:
        sprites(sys.argv[2], sys.argv[3])
