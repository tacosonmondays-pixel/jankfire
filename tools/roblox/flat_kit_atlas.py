# The hub dock and top bar, FLAT (11 Dec 2026). The owner: "can those icons be models and not 3d 3d ends up looking like
# ai!" and, the same day, "everything is still purple": the soft-3D lavender icons and the glossy purple plates of
# hub_kit_atlas.py give way to flat glyphs drawn here from plain shapes (no picture from anywhere, no AI), white on a
# quiet charcoal, the dock PLAY's red (226, 36, 44) the one accent (the lit plate, the "+" square). The plates keep the
# shape of the owner's kit backplate (its alpha only). One atlas, the cells hub_kit_atlas.py had (HubLook.CELLS keeps
# its names), plus the counters' "bar" 9-slice, so the whole look is one upload. No text, digits, codes or logos in any
# cell (memory roblox-upload-content-rules).
#   python flat_kit_atlas.py <Separated_Icons folder> <V3_Blank folder> <outdir>
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SEP, KIT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]

WHITE = (242, 242, 246)
RED = (226, 36, 44)
CHAR = (28, 28, 31)
PANEL_A = 160           # (the dark pieces stay see-through, KitStyle.PANEL_T's 0.4)
RIM = (255, 255, 255, 30)
GOLD, GOLD_DK = (250, 194, 62), (204, 140, 30)
ICON = 128              # (each glyph cut to its own edges, its longer side 128: the game fits it, wide or tall)
S = 4                   # (drawn 4x and cut down: smooth edges)
G = 512                 # (the glyph canvas, 100 units = 512 px)

def u(v): return v * G / 100.0

class Glyph:
    """a white glyph on a 512 canvas: add shapes, cut shapes (holes), all in 0-100 units"""
    def __init__(self):
        self.m = Image.new("L", (G, G), 0)
        self.d = ImageDraw.Draw(self.m)
    def _ink(self, cut): return 0 if cut else 255
    def circle(self, cx, cy, r, cut=False):
        self.d.ellipse([u(cx - r), u(cy - r), u(cx + r), u(cy + r)], fill=self._ink(cut))
    def ring(self, cx, cy, r, w, cut=False):
        self.d.ellipse([u(cx - r), u(cy - r), u(cx + r), u(cy + r)], outline=self._ink(cut), width=round(u(w)))
    def rect(self, x0, y0, x1, y1, r=0, cut=False):
        self.d.rounded_rectangle([u(x0), u(y0), u(x1), u(y1)], radius=u(r), fill=self._ink(cut))
    def poly(self, pts, r=0, cut=False):
        # (a polygon with round corners: filled, then its edge stroked 2r wide with round joins, so the points are the
        # middle of the rounding)
        P = [(u(x), u(y)) for x, y in pts]
        self.d.polygon(P, fill=self._ink(cut))
        if r > 0:
            self.d.line(P + [P[0]], fill=self._ink(cut), width=round(u(2 * r)), joint="curve")
            for p in P: self.d.ellipse([p[0] - u(r), p[1] - u(r), p[0] + u(r), p[1] + u(r)], fill=self._ink(cut))
    def line(self, pts, w, cut=False):
        P = [(u(x), u(y)) for x, y in pts]
        self.d.line(P, fill=self._ink(cut), width=round(u(w)), joint="curve")
        for p in (P[0], P[-1]): self.d.ellipse([p[0] - u(w / 2), p[1] - u(w / 2), p[0] + u(w / 2), p[1] + u(w / 2)], fill=self._ink(cut))
    def mask(self, other: "Glyph", grow=0):
        # cut another glyph's shape (grown by `grow` units) out of this one: the gap between two overlapping figures
        m = other.m
        if grow: m = m.filter(ImageFilter.MaxFilter(2 * round(u(grow)) + 1))
        self.m = Image.fromarray(np.minimum(np.array(self.m), 255 - np.array(m)), "L")
        self.d = ImageDraw.Draw(self.m)
    def add(self, other: "Glyph"):
        self.m = Image.fromarray(np.maximum(np.array(self.m), np.array(other.m)), "L")
        self.d = ImageDraw.Draw(self.m)
    def image(self, colour=WHITE) -> Image.Image:
        out = Image.new("RGBA", (G, G), colour + (0,)); out.putalpha(self.m)
        return out

def trim(im: Image.Image) -> Image.Image:
    bb = im.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox()
    pad = 8
    im = im.crop((max(0, bb[0] - pad), max(0, bb[1] - pad), min(im.width, bb[2] + pad), min(im.height, bb[3] + pad)))
    k = ICON / max(im.size)
    return im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)

def person(g: Glyph, dx=0.0, dy=0.0, k=1.0):
    g.circle(50 + dx, 30 * k + dy + (1 - k) * 20, 17 * k)
    body = Glyph()
    body.circle(50 + dx, 92 * k + dy + (1 - k) * 20, 34 * k)
    body.rect(0, 88 * k + dy + (1 - k) * 20, 100, 100, cut=True)
    g.add(body)

def g_play():
    g = Glyph(); g.poly([(30, 20), (30, 80), (82, 50)], r=7); return g
def g_profile():
    g = Glyph(); person(g); return g
def g_party():
    front, back = Glyph(), Glyph()
    person(front, dx=12, dy=6, k=0.86)
    person(back, dx=-14, dy=-2, k=0.74)
    back.mask(front, grow=5)
    back.add(front); return back
def g_shop():
    g = Glyph()
    g.ring(50, 34, 17, 7)
    g.rect(0, 34, 100, 100, cut=True)       # (only the handle's top half shows)
    g.poly([(20, 38), (80, 38), (84, 86), (16, 86)], r=5)
    g.circle(36, 50, 3.6, cut=True); g.circle(64, 50, 3.6, cut=True)
    return g
def g_loadout():
    g = Glyph()
    g.rect(8, 28, 92, 46, r=4)                            # the slide
    g.poly([(12, 44), (38, 44), (31, 88), (7, 84)], r=4)   # the grip, raked back
    g.ring(48, 50, 11, 5)                                 # the trigger guard (its top half hides in the slide)
    g.rect(46, 44, 49.5, 56, r=1)                         # the trigger
    for x in (15, 20, 25): g.rect(x, 31, x + 2, 43, cut=True)   # the slide's grip lines
    return g
def g_quests():
    g = Glyph()
    g.rect(18, 14, 82, 94, r=8)
    g.rect(32, 8, 68, 24, r=6, cut=True)
    g.rect(38, 4, 62, 19, r=4)
    g.line([(33, 58), (45, 70), (68, 42)], 8, cut=True)
    return g
def g_hubs():
    g = Glyph()
    g.circle(50, 38, 28)
    g.poly([(27, 52), (73, 52), (50, 92)], r=3)
    g.circle(50, 38, 11, cut=True)
    return g
def g_gear():
    g = Glyph()
    for k in range(8):
        a = math.radians(k * 45)
        ca, sa = math.cos(a), math.sin(a)
        pts = []
        for (r, w) in ((24, -8), (45, -6.5), (45, 6.5), (24, 8)):
            pts.append((50 + r * ca - w * sa, 50 + r * sa + w * ca))
        g.poly(pts, r=2)
    g.circle(50, 50, 33)
    g.circle(50, 50, 13, cut=True)
    return g
def g_grid():
    g = Glyph()
    for x, y in ((10, 10), (55, 10), (10, 55), (55, 55)): g.rect(x, y, x + 35, y + 35, r=9)
    return g
def g_close():
    g = Glyph(); g.line([(22, 22), (78, 78)], 15); g.line([(78, 22), (22, 78)], 15); return g
def g_ticket():
    g = Glyph()
    g.rect(6, 24, 94, 76, r=7)
    g.circle(6, 50, 10, cut=True); g.circle(94, 50, 10, cut=True)
    for y in (31, 41, 51, 61): g.rect(66, y, 70, y + 5, r=1.5, cut=True)
    return g

def coin() -> Image.Image:
    a, b = Glyph(), Glyph()
    a.circle(50, 50, 46)
    b.ring(50, 50, 33, 6)
    out = a.image(GOLD); out.alpha_composite(b.image(GOLD_DK))
    return out

def load_alpha(path, size=None) -> Image.Image:
    im = Image.open(path).convert("RGBA")
    if size: im = im.resize(size, Image.LANCZOS)
    return im.getchannel("A").point(lambda v: 0 if v < 12 else v)

def fill_shape(alpha: Image.Image, colour, a=255, rim=None, rim_w=3) -> Image.Image:
    out = Image.new("RGBA", alpha.size, colour + (0,))
    out.putalpha(alpha.point(lambda v: v * a // 255))
    if rim:
        hard = alpha.point(lambda v: 255 if v > 128 else 0)
        inner = hard.filter(ImageFilter.MinFilter(2 * rim_w + 1))
        edge = np.clip(np.array(hard).astype(np.int16) - np.array(inner).astype(np.int16), 0, 255).astype(np.uint8)
        e = Image.new("RGBA", alpha.size, rim[:3] + (0,)); e.putalpha(Image.fromarray(edge, "L").point(lambda v: v * rim[3] // 255))
        out.alpha_composite(e)
    return out

def rounded(w, h, r) -> Image.Image:
    m = Image.new("L", (w * S, h * S), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=r * S, fill=255)
    return m.resize((w, h), Image.LANCZOS)

plate_a = load_alpha(f"{SEP}/Backplates/Backplate_Dark.png")        # 320 x 256, the owner's kit plate's shape

def outline() -> Image.Image:
    pad = 16
    m = Image.new("L", (plate_a.width + 2 * pad, plate_a.height + 2 * pad), 0)
    m.paste(plate_a.point(lambda v: 255 if v > 128 else 0), (pad, pad))
    outer = m.filter(ImageFilter.MaxFilter(19)); inner = m.filter(ImageFilter.MaxFilter(9))
    ring = np.clip(np.array(outer).astype(np.int16) - np.array(inner).astype(np.int16), 0, 255).astype(np.uint8)
    ring = Image.fromarray(ring, "L").filter(ImageFilter.GaussianBlur(0.8))
    out = Image.new("RGBA", m.size, WHITE + (0,)); out.putalpha(ring)
    return out

cells = [
    ("plate", fill_shape(plate_a, CHAR, PANEL_A, RIM)),
    ("plate_lit", fill_shape(plate_a, RED)),
    ("shine", fill_shape(plate_a, (255, 255, 255))),
    ("outline", outline()),
]
for name, fn in (("loadout", g_loadout), ("shop", g_shop), ("quests", g_quests), ("party", g_party), ("hubs", g_hubs),
                 ("profile", g_profile), ("play", g_play), ("gear", g_gear), ("grid", g_grid), ("close", g_close)):
    cells.append((name, trim(fn().image(WHITE))))
cells.append(("ticket", trim(g_ticket().image(WHITE))))
cells.append(("coin", trim(coin())))
disc = Image.new("RGBA", (128, 128), CHAR + (0,)); dm = Glyph(); dm.circle(50, 50, 49)
cells.append(("disc", fill_shape(dm.m.resize((128, 128), Image.LANCZOS), CHAR, PANEL_A, RIM)))
cells.append(("sq_purple", fill_shape(rounded(96, 96, 22), RED)))       # (the name stays: HubLook.PLUS points at it)
cells.append(("sq_green", fill_shape(rounded(96, 96, 22), (44, 156, 84))))
cells.append(("bar", fill_shape(rounded(768, 100, 50), CHAR, PANEL_A, RIM)))   # (the counters' pill, a 9-slice)

# skyline packing into 1024 wide (Roblox shrinks anything past 1024)
AW = 1024
sky = [0] * AW
place = {}
for name, im in sorted(cells, key=lambda c: -c[1].height):
    w, h = im.width + 2, im.height + 2
    best = None
    for x in range(0, AW - w + 1, 2):
        y = max(sky[x:x + w])
        if best is None or y < best[1]: best = (x, y)
    x, y = best
    for i in range(x, x + w): sky[i] = y + h
    place[name] = [x, y, im.width, im.height]
AH = max(sky)
assert AH <= 1024, AH
atlas = Image.new("RGBA", (AW, AH), (0, 0, 0, 0))
for name, im in cells: atlas.alpha_composite(im, tuple(place[name][:2]))
atlas.save(f"{OUT}/atlas.png")
for name, im in cells: im.save(f"{OUT}/cell_{name}.png")

# the phone's fight buttons, flat too (TouchGlyphs.KIT, KITCELLS' order, 128 px cells five a row). White only: these sit
# beside the damage and low-HP reds, so no red here (main, 11 Dec)
def g_fire():
    g = Glyph()
    g.circle(50, 66, 27)
    g.poly([(24, 62), (30, 38), (42, 26), (48, 6), (60, 22), (66, 16), (76, 40), (77, 62)], r=3)
    g.circle(50, 74, 11, cut=True)
    g.poly([(40, 72), (50, 50), (60, 72)], cut=True)
    return g
def g_aim():
    g = Glyph()
    g.ring(50, 50, 31, 7)
    for (x0, y0, x1, y1) in ((50, 4, 50, 30), (50, 70, 50, 96), (4, 50, 30, 50), (70, 50, 96, 50)): g.line([(x0, y0), (x1, y1)], 7)
    g.circle(50, 50, 6)
    return g
def g_jump():
    g = Glyph(); g.poly([(50, 10), (86, 48), (14, 48)], r=4); g.rect(37, 42, 63, 90, r=4); return g
def g_slide():
    g = Glyph(); g.line([(20, 20), (46, 50), (20, 80)], 12); g.line([(52, 20), (78, 50), (52, 80)], 12); return g
def g_hook():
    g = Glyph()
    g.ring(62, 12, 7, 5)
    g.line([(62, 19), (62, 62)], 10)
    arc = Glyph(); arc.ring(46, 62, 16, 10); arc.rect(0, 0, 100, 62, cut=True); g.add(arc)
    g.line([(30, 62), (30, 50)], 10)
    g.poly([(30, 36), (21, 52), (39, 52)], r=2)
    return g
def g_reload():
    g = Glyph()
    cx, cy, r = 50, 50, 31
    g.ring(cx, cy, r, 9)
    def P(a, rr): return (cx + rr * math.cos(math.radians(a)), cy + rr * math.sin(math.radians(a)))
    for gap in (330, 150):
        g.poly([(cx, cy), P(gap - 20, 60), P(gap + 20, 60)], cut=True)
    for head in (310, 130):
        g.poly([P(head, r - 12), P(head, r + 12), P(head + 24, r)], r=1.5)
    return g
def g_swap():
    g = Glyph()
    g.rect(12, 28, 70, 40, r=4); g.poly([(64, 18), (90, 34), (64, 50)], r=3)
    g.rect(30, 60, 88, 72, r=4); g.poly([(36, 50), (10, 66), (36, 82)], r=3)
    return g
def g_emote():
    g = Glyph()
    g.ring(50, 50, 42, 8)
    g.circle(36, 40, 6.5); g.circle(64, 40, 6.5)
    smile = Glyph(); smile.ring(50, 50, 24, 8); smile.rect(0, 0, 100, 56, cut=True); g.add(smile)
    return g
TOUCH = (("fire", g_fire), ("aim", g_aim), ("jump", g_jump), ("crouch", g_slide), ("hook", g_hook),
         ("reload", g_reload), ("swap", g_swap), ("emote", g_emote), ("settings", g_gear))
TC, COLS = 128, 5
sheet = Image.new("RGBA", (TC * COLS, TC * ((len(TOUCH) + COLS - 1) // COLS)), (0, 0, 0, 0))
for i, (key, fn) in enumerate(TOUCH):
    im = fn().image(WHITE)
    bb = im.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox()
    im = im.crop(bb)
    k = (TC * 0.86) / max(im.size)
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    sheet.alpha_composite(im, ((i % COLS) * TC + (TC - im.width) // 2, (i // COLS) * TC + (TC - im.height) // 2))
sheet.save(f"{OUT}/touch.png")

MAP = {"atlas": [AW, AH], "cells": place, "bar_slice": [50, 0, 718, 100], "touch": [k for k, _ in TOUCH]}
json.dump(MAP, open(f"{OUT}/map.json", "w"), indent=1)
print(json.dumps(MAP))
