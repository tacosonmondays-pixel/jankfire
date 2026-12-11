# The hub dock and top bar from the owner's UI kit (29 Nov 2026, vault References/UI kit 29 Nov):
#   - Jankfire_Separated_Icons: the slanted backplates (dark, purple) and the lavender icons, one per file
#   - Jankfire_UI_V3_Blank: the top bar's pill, the XP track and fill
# Packs the owner's own pieces into one atlas plus three stretching images; only the PLAY tile gets something added: a
# soft purple glow behind its purple plate, as the owner's 28 Nov mock had round its PLAY, and a white cut of the plate's
# shape that the game sweeps a shine across (the owner, 29 Nov: "can it have shine go across the button?"). Each icon's near-invisible
# alpha (under 12) is cleared. No text, digits or badges in any output (memory roblox-upload-content-rules); the "!" badge
# and every word stay live in the game.
# It also writes touch.png: the owner's icons for the phone's fight buttons (the owner, 29 Nov: "Some of those icons
# replace the gameplay buttons, that's why they're separated"), one per 128 px cell, five a row, in TouchGlyphs.KITCELLS'
# order.
#   python hub_kit_atlas.py <Separated_Icons folder> <V3_Blank folder> <outdir> [purple|red]
# (11 Dec 2026, the owner: "keep the old icons, just change the color using like a hue color changers no?" after "everything
# is still purple": "red" keeps every kit picture and its shading but recolours it: the lavender icons light grey/white,
# the purple plates and rims a plain charcoal, the lit plate, the selection ring and the "+" the dock PLAY's red, the
# phone's fight buttons white (no red beside the damage reds). "purple" (the default) is the kit as it was: one run
# and one id swap brings it back)
import json, sys
import numpy as np
from PIL import Image, ImageFilter

SEP, KIT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
MODE = sys.argv[4] if len(sys.argv) > 4 else "purple"
RED = MODE == "red"

def _lum(a): return a[..., 0] * 0.3 + a[..., 1] * 0.59 + a[..., 2] * 0.11
def grey(im: Image.Image, lift: float = 1.12) -> Image.Image:
    # the hue out, the light kept: each pixel its own brightness in grey, lifted a little so lavender reads white
    if not RED: return im
    a = np.array(im).astype(np.float32); l = np.clip(_lum(a) * lift, 0, 255)
    for c in range(3): a[..., c] = l
    return Image.fromarray(a.astype(np.uint8), "RGBA")
RAMP = ((0.0, (52, 6, 10)), (0.5, (190, 16, 24)), (0.78, (232, 38, 46)), (1.0, (255, 168, 168)))
def red(im: Image.Image) -> Image.Image:
    # a purple piece onto the PLAY red: its brightness (against its own brightest) along a dark-to-light red ramp, so
    # the gloss and the shading stay where they were
    if not RED: return im
    a = np.array(im).astype(np.float32); l = _lum(a); op = a[..., 3] > 128
    hi = np.percentile(l[op], 97) if op.any() else 255.0
    t = np.clip(l / max(hi, 1.0), 0, 1)
    xs = [p for p, _ in RAMP]
    for c in range(3): a[..., c] = np.interp(t, xs, [col[c] for _, col in RAMP])
    return Image.fromarray(a.astype(np.uint8), "RGBA")

def load(path, size=None):
    im = Image.open(path).convert("RGBA")
    a = np.array(im); a[a[..., 3] < 12] = 0
    im = Image.fromarray(a, "RGBA")
    return im.resize(size, Image.LANCZOS) if size else im

# (3 Dec 2026, the owner's rule for all our UI, client/KitStyle.luau has the same numbers for Frames: "can the gradient go
# darker to lighter and the lightest being a little lighter to make it shiny, also can you make the back be a little more
# transparent? Transparent UI also have gradients!")
# (round 2, both critics: the bottoms went near-black, the see-through let the floor tint the plates; the bottom now
# keeps about two thirds of the top's light, a crisp white strip along the top edge, the dark pieces cooler and 20%
# see-through, KitStyle.PANEL_T)
GLOSS_TOP, GLOSS_BOTTOM, GLOSS_BAND = 1.22, 1.1, 0.36  # a coloured piece: brighter at the top, darker at the bottom, a white strip
PANEL_ALPHA, PANEL_TOP, PANEL_BOTTOM = 0.62, 14, -4    # a dark piece: see-through, a little lighter at the top (3 Dec: the
                                                       # owner, "Can the black or like dark gray parts be more transparent")
PANEL_COOL, PANEL_MIX = (28, 25, 36), 0.3
if RED: PANEL_COOL = (28, 28, 31)              # (and pulled toward a cool charcoal, so it reads one colour over any floor)
TRAP_ALPHA = 0.7                                       # (the top bar's backing; the owner's more see-through, 3 Dec)

def _rows(im):
    a = np.array(im).astype(np.float32)
    al = a[..., 3]
    ys = np.where(al.max(axis=1) > 40)[0]
    return a, (int(ys.min()) if len(ys) else 0), (int(ys.max()) if len(ys) else im.height - 1)

def style_gloss(im: Image.Image) -> Image.Image:
    a, y0, y1 = _rows(im)
    h = max(1, y1 - y0)
    t = np.clip((np.arange(im.height) - y0) / h, 0, 1)[:, None]     # 0 at the top, 1 at the bottom
    mul = GLOSS_TOP * (1 - t) + GLOSS_BOTTOM * t
    for c in range(3): a[..., c] = np.clip(a[..., c] * mul, 0, 255)
    band = np.where(t < 0.09, GLOSS_BAND, np.clip((0.15 - t) / 0.06, 0, 1) * GLOSS_BAND)   # the crisp strip along the top edge
    for c in range(3): a[..., c] = a[..., c] * (1 - band) + 255 * band
    return Image.fromarray(a.astype(np.uint8), "RGBA")

def style_panel(im: Image.Image) -> Image.Image:
    a, y0, y1 = _rows(im)
    h = max(1, y1 - y0)
    t = np.clip((np.arange(im.height) - y0) / h, 0, 1)[:, None]
    add = PANEL_TOP * (1 - t) + PANEL_BOTTOM * t
    # (the see-through is for the dark body only: a coloured rim, the backplates' lavender edge, stays solid)
    mx, mn = a[..., :3].max(axis=2), a[..., :3].min(axis=2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
    keep = np.clip((sat - 0.22) / 0.2, 0, 1) * np.clip((mx - 90) / 60, 0, 1)
    if RED: keep = keep * 0 # (red: the rims go charcoal with the body)
    for c in range(3):
        cool = a[..., c] * (1 - PANEL_MIX) + PANEL_COOL[c] * PANEL_MIX
        a[..., c] = np.clip((a[..., c] * keep + cool * (1 - keep)) + add * (1 - keep), 0, 255)
    a[..., 3] = a[..., 3] * (PANEL_ALPHA + (1 - PANEL_ALPHA) * keep)
    return Image.fromarray(a.astype(np.uint8), "RGBA")

def plate_with_glow() -> Image.Image:
    plate = style_gloss(red(load(f"{SEP}/Backplates/Backplate_Purple.png")))     # 320 x 256
    W, H = plate.width + 72, plate.height + 72
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # the glow: the plate's own shape, a light lavender, blurred (round 2: the deeper purple read as a dark smudge)
    shape = Image.new("RGBA", plate.size, (255, 120, 120, 0) if RED else (200, 166, 255, 0))
    shape.putalpha(plate.getchannel("A"))
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0)); halo.alpha_composite(shape, (36, 36))
    halo = halo.filter(ImageFilter.GaussianBlur(10))
    out.alpha_composite(halo)
    out.alpha_composite(plate, (36, 36))
    return out

ICON = 128

def trimmed(path):
    # (each icon cut to its own edges, then its longer side to ICON: the game fits it into one box on the tile, so wide
    # ones (the gun, the pad) and tall ones fill the tile alike: the owner's "as much as this", 29 Nov)
    im = load(path)
    if not path.endswith("Coin.png"): im = grey(im) # (red: the icons white; the coin stays gold)
    bb = im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
    im = im.crop((max(0, bb[0] - 2), max(0, bb[1] - 2), min(im.width, bb[2] + 2), min(im.height, bb[3] + 2)))
    k = ICON / max(im.size)
    return im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)

def shine_mask() -> Image.Image:
    # the purple plate's shape in white: the game lays it over PLAY and moves a narrow bright band across it (a UIGradient)
    plate = load(f"{SEP}/Backplates/Backplate_Purple.png")
    out = Image.new("RGBA", plate.size, (255, 255, 255, 0)); out.putalpha(plate.getchannel("A"))
    return out

cells = [
    ("plate", style_panel(grey(load(f"{SEP}/Backplates/Backplate_Dark.png"), 1.0))),
    ("plate_lit", style_gloss(red(load(f"{SEP}/Backplates/Backplate_Purple.png")))),
    ("shine", shine_mask()),
    ("plate_play", plate_with_glow()),
]
for name, file in (("loadout", "Loadout"), ("shop", "Shop"), ("quests", "Quests"), ("party", "Party"), ("hubs", "Hubs"),
                   ("profile", "Profile"), ("play", "Play"), ("gear", "Settings"), ("coin", "Coin"), ("ticket", "Ticket")):
    cells.append((name, trimmed(f"{SEP}/Icons/{file}.png")))

# (3 Dec 2026, the top bar's counters, the owner: "just show your coins and tickets!" with Rivals' structure in our
# kit's look) the kit's dark disc under each currency icon, the "+" button's rounded square (the kit's purple card; a
# green one beside it, the owner's reference colour, one switch away), and the HOUSE HUNT tuck button's two icons
def recolor(im: Image.Image, top: tuple, bottom: tuple) -> Image.Image:
    a = np.array(im).astype(np.float32)
    h = a.shape[0]
    lum = (a[..., 0] * 0.3 + a[..., 1] * 0.59 + a[..., 2] * 0.11) / 255.0
    t = np.linspace(0, 1, h)[:, None]
    for c in range(3):
        g = top[c] * (1 - t) + bottom[c] * t
        a[..., c] = np.clip(g * (0.75 + 0.5 * lum), 0, 255)
    return Image.fromarray(a.astype(np.uint8), "RGBA")
def rounded_square(top: tuple, bottom: tuple, edge: tuple) -> Image.Image:
    # (round 2, both critics: the kit card's near-square corners and brighter violet sat apart from the dock; the + is
    # now the dock plates' purple, their rounder corners and their lavender edge)
    from PIL import ImageDraw
    S, Z, R = 4, 96, 22
    m = Image.new("L", (Z * S, Z * S), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, Z * S - 1, Z * S - 1], radius=R * S, fill=255)
    inner = m.filter(ImageFilter.MinFilter(13))
    g = np.zeros((Z * S, Z * S, 4), np.uint8)
    t = np.linspace(0, 1, Z * S)[:, None]
    for c in range(3): g[..., c] = (top[c] * (1 - t) + bottom[c] * t).astype(np.uint8)
    g[..., 3] = 255
    fill = Image.fromarray(g, "RGBA")
    out = Image.new("RGBA", (Z * S, Z * S), (0, 0, 0, 0))
    out.paste(Image.new("RGBA", (Z * S, Z * S), edge + (255,)), (0, 0), m)
    out.paste(fill, (0, 0), inner)
    return style_gloss(out.resize((Z, Z), Image.LANCZOS))
def plate_colors(im: Image.Image) -> tuple:
    a = np.array(im).astype(np.float32); al = a[..., 3] > 200
    ys = np.where(al.any(axis=1))[0]; y0, y1 = ys.min() + 12, ys.max() - 12
    cx = im.width // 2
    return tuple(int(v) for v in a[y0, cx, :3]), tuple(int(v) for v in a[y1, cx, :3])
ptop, pbot = plate_colors(red(load(f"{SEP}/Backplates/Backplate_Purple.png")))
cells.append(("disc", style_panel(grey(load(f"{KIT}/Lobby/Button_Blank.png", (128, 128)), 1.0))))
cells.append(("sq_purple", rounded_square(ptop, pbot, (255, 130, 130) if RED else (181, 138, 255)))) # ("sq_purple": the red in red)
cells.append(("sq_green", rounded_square((92, 214, 128), (26, 128, 66), (150, 240, 172))))
cells.append(("grid", trimmed(f"{SEP}/Icons/Grid.png")))
cells.append(("close", trimmed(f"{SEP}/Icons/Close.png")))

def plate_outline() -> Image.Image:
    # (live critics, 3 Dec: a pad's selection was Roblox's upright box round a slanted plate) the plate's own shape as a
    # thin light ring, 4-9 px outside its edge, for the dock's SelectionImageObject; 16 px of room each side
    plate = load(f"{SEP}/Backplates/Backplate_Dark.png")
    pad = 16
    m = Image.new("L", (plate.width + 2 * pad, plate.height + 2 * pad), 0)
    m.paste(plate.getchannel("A").point(lambda v: 255 if v > 128 else 0), (pad, pad))
    outer = m.filter(ImageFilter.MaxFilter(19)); inner = m.filter(ImageFilter.MaxFilter(9))
    ring = np.clip(np.array(outer).astype(np.int16) - np.array(inner).astype(np.int16), 0, 255).astype(np.uint8)
    ring = Image.fromarray(ring, "L").filter(ImageFilter.GaussianBlur(0.8))
    out = Image.new("RGBA", m.size, (255, 86, 86, 0) if RED else (233, 221, 255, 0)); out.putalpha(ring)
    return out
cells.append(("outline", plate_outline()))

AW, x, y, rowh = 1024, 0, 0, 0
place = {}
for name, im in cells:
    if x + im.width > AW: x = 0; y += rowh + 2; rowh = 0
    place[name] = [x, y, im.width, im.height]
    x += im.width + 2; rowh = max(rowh, im.height)
AH = y + rowh
atlas = Image.new("RGBA", (AW, AH), (0, 0, 0, 0))
for name, im in cells:
    atlas.alpha_composite(im, tuple(place[name][:2]))
atlas.save(f"{OUT}/atlas.png")

def trapezoid() -> Image.Image:
    # the soft rounded trapezoid under the counters (hangs from the screen's top edge: wide at the top, narrower at the
    # bottom), charcoal with the kit's gradient and a faint lavender rim; the slants sit inside its 9-slice ends
    S, W, H, inset = 4, 512, 120, 34
    from PIL import ImageDraw
    P = 80 * S # (drawn on a bigger canvas and cut back: the blur reads black past the edges, which would round the top)
    m = Image.new("L", (W * S + 2 * P, H * S + 2 * P), 0)
    up = 80 # (the sides carried on above the top edge, so only the bottom corners round)
    k = inset / (H - 3)
    ImageDraw.Draw(m).polygon([(P - up * k * S, P - up * S), (P + (W + up * k) * S, P - up * S), (P + (W - inset) * S, P + (H - 3) * S),
        (P + inset * S, P + (H - 3) * S)], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(9 * S)).point(lambda v: 255 if v > 128 else 0)
    m = m.crop((P, P, P + W * S, P + H * S))
    rim = m.filter(ImageFilter.MinFilter(9))
    grad = Image.new("RGBA", (W * S, H * S))
    g = np.zeros((H * S, W * S, 4), np.uint8)
    t = np.linspace(0, 1, H * S)[:, None]
    for c, (a, b) in enumerate(((50, 22), (50, 22), (54, 25)) if RED else ((52, 22), (54, 23), (70, 31))):   # (KitStyle's panel: lighter at the top)
        g[..., c] = (a * (1 - t) + b * t).astype(np.uint8)
    g[..., 3] = int(240 * TRAP_ALPHA)
    grad = Image.fromarray(g, "RGBA")
    edge = Image.new("RGBA", (W * S, H * S), (255, 255, 255, 50) if RED else (181, 138, 255, 120))
    out = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    out.paste(edge, (0, 0), m)
    out.paste(grad, (0, 0), rim)
    return out.resize((W, H), Image.LANCZOS)

slices = {}
tz = trapezoid(); tz.save(f"{OUT}/trap.png")
slices["trap"] = [tz.width, tz.height, 60, 0, tz.width - 60, tz.height]
for name, rel, inset in (("bar", "Lobby/XP_Pill.png", 50), ("xp_track", "Common/Bar_Track.png", 18), ("xp_fill", "Common/Bar_Fill_XP.png", 18)):
    im = load(f"{KIT}/{rel}")
    im = red(im) if name == "xp_fill" else grey(im, 1.0)
    if name == "bar": im = style_panel(im)   # (the count bars: see-through like the panels)
    im.save(f"{OUT}/{name}.png")
    slices[name] = [im.width, im.height, inset, 0, im.width - inset, im.height]

# the phone's fight buttons: each icon cut to its edges, centred in a square cell with a little room round it
TOUCH = (("fire", "Fire"), ("aim", "Aim"), ("jump", "Jump"), ("crouch", "Slide"), ("hook", "Grapple"),
         ("reload", "Reload"), ("swap", "WeaponSelection"), ("emote", "Emote"), ("settings", "Settings"))
TC, COLS = 128, 5
sheet = Image.new("RGBA", (TC * COLS, TC * ((len(TOUCH) + COLS - 1) // COLS)), (0, 0, 0, 0))
for i, (key, file) in enumerate(TOUCH):
    im = grey(load(f"{SEP}/Icons/{file}.png"))
    bb = im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
    im = im.crop(bb)
    k = (TC * 0.9) / max(im.size)
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    sheet.alpha_composite(im, ((i % COLS) * TC + (TC - im.width) // 2, (i // COLS) * TC + (TC - im.height) // 2))
sheet.save(f"{OUT}/touch.png")

MAP = {"atlas": [AW, AH], "cells": place, "slices": slices, "touch": [k for k, _ in TOUCH]}
json.dump(MAP, open(f"{OUT}/map.json", "w"), indent=1)
print(json.dumps(MAP))
