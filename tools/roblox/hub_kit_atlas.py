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
#   python hub_kit_atlas.py <Separated_Icons folder> <V3_Blank folder> <outdir>
import json, sys
import numpy as np
from PIL import Image, ImageFilter

SEP, KIT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]

def load(path, size=None):
    im = Image.open(path).convert("RGBA")
    a = np.array(im); a[a[..., 3] < 12] = 0
    im = Image.fromarray(a, "RGBA")
    return im.resize(size, Image.LANCZOS) if size else im

def plate_with_glow() -> Image.Image:
    plate = load(f"{SEP}/Backplates/Backplate_Purple.png")          # 320 x 256
    W, H = plate.width + 72, plate.height + 72
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # the glow: the plate's own shape, purple, blurred
    shape = Image.new("RGBA", plate.size, (150, 92, 255, 0))
    shape.putalpha(plate.getchannel("A"))
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0)); halo.alpha_composite(shape, (36, 36))
    halo = halo.filter(ImageFilter.GaussianBlur(14))
    out.alpha_composite(halo); out.alpha_composite(halo)            # (twice: a fuller glow)
    out.alpha_composite(plate, (36, 36))
    return out

ICON = 128

def trimmed(path):
    # (each icon cut to its own edges, then its longer side to ICON: the game fits it into one box on the tile, so wide
    # ones (the gun, the pad) and tall ones fill the tile alike: the owner's "as much as this", 29 Nov)
    im = load(path)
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
    ("plate", load(f"{SEP}/Backplates/Backplate_Dark.png")),
    ("plate_lit", load(f"{SEP}/Backplates/Backplate_Purple.png")),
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
sq = load(f"{KIT}/Common/Card_Selected.png", (96, 96))
cells.append(("disc", load(f"{KIT}/Lobby/Button_Blank.png", (128, 128))))
cells.append(("sq_purple", sq))
cells.append(("sq_green", recolor(sq, (128, 224, 150), (34, 150, 82))))
cells.append(("grid", trimmed(f"{SEP}/Icons/Grid.png")))
cells.append(("close", trimmed(f"{SEP}/Icons/Close.png")))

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
    for c, (a, b) in enumerate(((44, 26), (45, 27), (58, 36))):
        g[..., c] = (a * (1 - t) + b * t).astype(np.uint8)
    g[..., 3] = 240
    grad = Image.fromarray(g, "RGBA")
    edge = Image.new("RGBA", (W * S, H * S), (181, 138, 255, 120))
    out = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    out.paste(edge, (0, 0), m)
    out.paste(grad, (0, 0), rim)
    return out.resize((W, H), Image.LANCZOS)

slices = {}
tz = trapezoid(); tz.save(f"{OUT}/trap.png")
slices["trap"] = [tz.width, tz.height, 60, 0, tz.width - 60, tz.height]
for name, rel, inset in (("bar", "Lobby/XP_Pill.png", 50), ("xp_track", "Common/Bar_Track.png", 18), ("xp_fill", "Common/Bar_Fill_XP.png", 18)):
    im = load(f"{KIT}/{rel}")
    im.save(f"{OUT}/{name}.png")
    slices[name] = [im.width, im.height, inset, 0, im.width - inset, im.height]

# the phone's fight buttons: each icon cut to its edges, centred in a square cell with a little room round it
TOUCH = (("fire", "Fire"), ("aim", "Aim"), ("jump", "Jump"), ("crouch", "Slide"), ("hook", "Grapple"),
         ("reload", "Reload"), ("swap", "WeaponSelection"), ("emote", "Emote"), ("settings", "Settings"))
TC, COLS = 128, 5
sheet = Image.new("RGBA", (TC * COLS, TC * ((len(TOUCH) + COLS - 1) // COLS)), (0, 0, 0, 0))
for i, (key, file) in enumerate(TOUCH):
    im = load(f"{SEP}/Icons/{file}.png")
    bb = im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
    im = im.crop(bb)
    k = (TC * 0.9) / max(im.size)
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    sheet.alpha_composite(im, ((i % COLS) * TC + (TC - im.width) // 2, (i // COLS) * TC + (TC - im.height) // 2))
sheet.save(f"{OUT}/touch.png")

MAP = {"atlas": [AW, AH], "cells": place, "slices": slices, "touch": [k for k, _ in TOUCH]}
json.dump(MAP, open(f"{OUT}/map.json", "w"), indent=1)
print(json.dumps(MAP))
