# The kill marks' icons (4 Dec 2026, the owner: "Can there be an icon for no scope and airborne shot with a sniper and
# have distance marker if it's a long shot?"). Two solid silhouettes, white with a thin dark edge so they read on the
# kill feed's dark line and on the world under the banner; tinted in the game (ImageColor3). Solid shapes at the
# weight of the guns, not strokes (the critics: stroked glyphs read as a stock icon set). The distance is a live
# TextLabel in the game: nothing written in here.
# Content rules (memory roblox-upload-content-rules): no text, no digits, plain shapes only.
#   python kill_marks.py <out folder> [--preview <big.png>]
import math, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops

CELL = 128
SS = 4
C = CELL * SS


def P(x, y):
    return (x * C, y * C)


def capsule(d, a, b, w, fill=255):
    (ax, ay), (bx, by) = P(*a), P(*b)
    d.line([(ax, ay), (bx, by)], fill=fill, width=int(w * C))
    r = w * C / 2
    for x, y in ((ax, ay), (bx, by)):
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def disc(d, x, y, r, fill=255):
    d.ellipse([P(x - r, y - r), P(x + r, y + r)], fill=fill)


def poly(d, pts, fill=255):
    d.polygon([P(*p) for p in pts], fill=fill)


def band(d, a, b, w, fill):
    # a straight band from a to b, square ends, w wide (cell units)
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    n = math.hypot(dx, dy)
    nx, ny = -dy / n * w / 2, dx / n * w / 2
    poly(d, [(ax + nx, ay + ny), (bx + nx, by + ny), (bx - nx, by - ny), (ax - nx, ay - ny)], fill)


def no_scope(d):
    # a sniper's reticle: a heavy ring with the crosshair running out past it (the long-gun look, not a target or a
    # refresh ring), struck through top left to bottom right with a clear gap either side of the bar. (round 3: the
    # critic read round 1's ticks as arrows, "sync disabled", and round 2's side-on scope was a bow tie)
    # (round 4: heavier ring and crosshair, so the ticks still show at 18 px in the feed)
    disc(d, 0.5, 0.5, 0.34)
    disc(d, 0.5, 0.5, 0.235, 0)
    for a, b in (((0.5, 0.03), (0.5, 0.39)), ((0.5, 0.61), (0.5, 0.97)), ((0.03, 0.5), (0.39, 0.5)), ((0.61, 0.5), (0.97, 0.5))):
        band(d, a, b, 0.088, 255)
    band(d, (0.13, 0.13), (0.87, 0.87), 0.16, 0)  # the gap round the bar
    band(d, (0.15, 0.15), (0.85, 0.85), 0.085, 255)  # the bar


def airborne(d):
    # a figure caught mid-leap, leaning into it (front knee driven up, back leg trailing, an arm thrown forward and one
    # back) with its shadow on the ground well apart under it: off the floor. (round 3: the critic read round 1's
    # upright star-jump over bars as a sign's pictogram; round 2's swoosh made it a surfer)
    # (round 4: a bigger head and thicker limbs, so it holds together at 18 px)
    disc(d, 0.61, 0.13, 0.1)  # head
    capsule(d, (0.55, 0.27), (0.45, 0.45), 0.17)  # body
    capsule(d, (0.57, 0.29), (0.74, 0.21), 0.095)  # front arm
    capsule(d, (0.74, 0.21), (0.81, 0.09), 0.09)
    capsule(d, (0.52, 0.3), (0.36, 0.28), 0.095)  # back arm
    capsule(d, (0.36, 0.28), (0.27, 0.18), 0.09)
    capsule(d, (0.47, 0.47), (0.63, 0.5), 0.115)  # front thigh, knee up
    capsule(d, (0.63, 0.5), (0.6, 0.65), 0.105)
    capsule(d, (0.44, 0.48), (0.33, 0.6), 0.115)  # back leg trailing
    capsule(d, (0.33, 0.6), (0.2, 0.65), 0.105)
    d.ellipse([P(0.24, 0.84), P(0.76, 0.94)], fill=255)  # its shadow on the ground


def render(fn) -> Image.Image:
    m = Image.new("L", (C, C), 0)
    fn(ImageDraw.Draw(m))
    m = m.resize((CELL, CELL), Image.LANCZOS)
    # the dark edge: the shape grown by 3 px, under the white
    edge = m.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(0.8))
    out = Image.new("RGBA", (CELL, CELL), (20, 16, 30, 0))
    out.putalpha(edge.point(lambda v: int(v * 0.85)))
    white = Image.new("RGBA", (CELL, CELL), (255, 255, 255, 0))
    white.putalpha(m)
    out.alpha_composite(white)
    return out


if __name__ == "__main__":
    folder = sys.argv[1]
    os.makedirs(folder, exist_ok=True)
    imgs = {"noscope": render(no_scope), "airborne": render(airborne)}
    for k, im in imgs.items():
        im.save(os.path.join(folder, f"kill_{k}.png"))
    if "--preview" in sys.argv:
        big = sys.argv[sys.argv.index("--preview") + 1]
        # the icons at three sizes on a feed-dark line and on a light world colour
        W, H = 760, 300
        pv = Image.new("RGB", (W, H), (20, 20, 24))
        ImageDraw.Draw(pv).rectangle([0, 150, W, H], fill=(196, 180, 150))
        x = 20
        for s in (128, 48, 22):
            for k in ("noscope", "airborne"):
                for y0 in (11, 161):
                    pv.paste(imgs[k].resize((s, s), Image.LANCZOS), (x, y0 + (128 - s) // 2), imgs[k].resize((s, s), Image.LANCZOS))
                x += s + 24
        pv.save(big)
    print("ok", list(imgs))
