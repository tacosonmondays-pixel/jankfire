# The comic-ink pictures (gun_ink.py's two layers), drawn by code: round dots on a 45-degree lattice, never a grid of
# squares. One set serves every gun:
#   ink_A<s>.png  the outline strip at lattice half-step s px: 1024 wide, solid black from the left to 40 %, breaking
#                 into shrinking dots, clear from 82 % (the hull's U runs along it, stock -> muzzle)
#   ink_DA.png    the shading atlas: 10 tiles of even tone steps (dot radius), 192 px each with a 24 px repeat gutter
# Black dots on a transparent ground (alpha only).
# run: py -3 gun_ink_pics.py <out_dir>          (numpy + PIL)
import math, sys, os
import numpy as np

# lattice half-steps (px) on offer, about 1.2x apart: a gun takes the one nearest its own (gun_ink.py: 1024 px along the
# gun on screen, so a short gun seen from outside wants big ones). A strip repeats down its height: 2 s x periods(s),
# about 256 px.
S_SET = [8, 10, 12, 14, 16, 18, 21, 24, 28, 33, 40, 48, 57, 68, 80, 96]
def periods(s):
    return max(1, round(128 / s))
DOTMAX = 0.42
PROF_A = dict(solid=0.40, gone=0.82, curve=1.2)

def dots_alpha(X, Y, tone, s):
    r = s * 1.06 * np.sqrt(tone)
    A = np.floor((X + Y) / (2 * s) + 0.5); B = np.floor((X - Y) / (2 * s) + 0.5)
    dx = X - s * (A + B); dy = Y - s * (A - B)
    al = np.clip(r - np.sqrt(dx * dx + dy * dy) + 0.5, 0, 1)
    return np.where(tone >= 0.999, 1.0, np.where(tone <= 0, 0.0, al))

def strip(s, W=1024):
    H = 2 * s * periods(s)
    X = np.arange(W)[None, :] + 0.5; Y = np.arange(H)[:, None] + 0.5
    u = X / W
    p = PROF_A
    tone = np.where(u <= p["solid"], 1.0, np.where(u >= p["gone"], 0.0,
           DOTMAX * (1 - np.clip((u - p["solid"]) / (p["gone"] - p["solid"]), 0, 1)) ** p["curve"]))
    return dots_alpha(X, Y, np.broadcast_to(tone, (H, W)), s)

NLEV = 10
T_MIN, T_MAX = 0.03, 0.40
LEVELS = [float(x) for x in np.linspace(math.sqrt(T_MIN), math.sqrt(T_MAX), NLEV) ** 2]
TILE, TS, GUT, COLS, ROWS = 192, 12, 24, 4, 3
REG = TILE + 2 * GUT
ATW, ATH = COLS * REG, ROWS * REG
def reg_xy(li):
    r, c = divmod(li, COLS)
    if r % 2 == 1: c = COLS - 1 - c
    return c * REG + GUT, r * REG + GUT
def atlas():
    X = np.arange(ATW)[None, :] + 0.5; Y = np.arange(ATH)[:, None] + 0.5
    tone = np.zeros((ATH, ATW))
    for li, t in enumerate(LEVELS):
        x0, y0 = reg_xy(li)
        tone[y0 - GUT:y0 + TILE + GUT, x0 - GUT:x0 + TILE + GUT] = t
    return dots_alpha(X, Y, tone, TS)

if __name__ == "__main__":
    from PIL import Image
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    def save(al, name):
        a = (np.clip(al, 0, 1) * 255 + 0.5).astype(np.uint8)
        rgba = np.zeros(a.shape + (4,), np.uint8); rgba[..., 3] = a
        Image.fromarray(rgba, "RGBA").save(os.path.join(out, name))
        print(name, a.shape[1], "x", a.shape[0])
    for s in S_SET: save(strip(s), f"ink_A{s}.png")
    save(atlas(), "ink_DA.png")
