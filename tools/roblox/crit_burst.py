# The crit damage number's backing (4 Dec 2026, the owner: "Could the number above their head be more stylized like
# persona 5 font normal is white crit is red?"): a jagged comic burst, our own shape: a black star with uneven spikes
# and a white rim, wider than tall to sit behind a number. Solid shapes only, no text (the number is a live TextLabel).
#   python crit_burst.py <out.png>
import math, random, sys
from PIL import Image, ImageDraw, ImageFilter

W, H, SS = 256, 160, 4


def star(cx, cy, rx, ry, n, jag, rot, seed):
    rnd = random.Random(seed)
    pts = []
    for i in range(n * 2):
        a = rot + math.pi * i / n + rnd.uniform(-0.09, 0.09)  # (uneven spacing)
        outer = i % 2 == 0
        k = (1.0 + rnd.uniform(-jag, jag) * 0.6) if outer else (0.62 + rnd.uniform(-jag, jag) * 0.25)
        pts.append((cx + math.cos(a) * rx * k, cy + math.sin(a) * ry * k))
    return pts


def burst() -> Image.Image:
    big = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    cx, cy = W * SS / 2, H * SS / 2
    # (critic round 1: an even star read as stock "POW" clip art: spikes now uneven in length and spacing)
    rim = star(cx, cy, W * SS * 0.49, H * SS * 0.49, 11, 0.75, 0.37, 19)
    d.polygon(rim, fill=(255, 255, 255, 255))  # the white rim (the black inside is drawn over it, smaller)
    inner = [(cx + (x - cx) * 0.86, cy + (y - cy) * 0.82) for x, y in rim]
    d.polygon(inner, fill=(14, 10, 14, 255))
    return big.resize((W, H), Image.LANCZOS)


if __name__ == "__main__":
    burst().save(sys.argv[1])
    print("ok")
