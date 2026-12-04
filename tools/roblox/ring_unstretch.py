# THE GRAND ROTUNDA's ring without stretched kit pieces (3 Dec 2026; the owner: "smaller/bigger never means squash or
# stretch; shorter legs or uniform scale"). The ring's plan warp (HubRotunda R.WARP_MODE "stretch") draws the kit's wall
# piers far deeper than wide and its balcony rails longer and deeper. Two kit pieces drawn to the ring's own sizes, so
# studio-tools/HubRotHotel.luau's HRH.unstretch can set them at one scale. Both are ring_lights.py's one-piece hb_pier
# and hb_rail (vehicles' prop audit batch 3B: the same solids, cuts and let-in bands), redrawn:
#   hb_pierdeep  the pier with every face that meets the wall carried back by DEEP (its front, foot, light slots,
#                capital and head as they are); placed at the ring's height scale (U_PIER) it is as deep as the
#                stretched one (B.put's 4.4/3.6 deep, then the warp's 1.6)
#   hb_railrun   the rail drawn at the ring's run (RUN long, the stretched one's length): its handrail, infill and base
#                at that length, its posts repeated at their own size about 4.45 apart, the end posts flush with the ends
# The same frame as ring_lights (z up, the front -Y, the wall behind the pier at +Y).
#   run: blender -b --factory-startup -P tools/roblox/ring_unstretch.py -- <out_dir> [deep run suffix]   (hb_railrun<suffix>.glb
#        holds both). No more arguments: THE GRAND ROTUNDA's (deep 5.56, run 14.5345). THE ROTUNDA (Map.Hub.Classic, no
#        warp, only B.put's stretch): deep 4.121 (its piers 4.4 deep at 0.5729; 4.130 broke the carve), run 9.084, suffix C
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chunky import *
import chunky
import fusekit as F
from ring_lights import _rect_ring, PALE, MID, LENS, RAILC

U_PIER = 28.5765 / 37.5                 # (the stretched pier's height over the kit's: 0.762, measured 3 Dec)
DEPTH = 3.55 * (4.4 / 3.6) * 1.6        # (the stretched pier's depth: the kit's 3.55, B.put's stretch, the warp)
DEEP = DEPTH / U_PIER - 3.55            # (what the kit pier needs at the back to be that deep at U_PIER)
RUN = 14.5345                           # (the ring's rail run)
SUFFIX = ''
_a = sys.argv[sys.argv.index('--') + 1:]
if len(_a) >= 4:                        # (another hub's: its own depth, run and a letter for the names)
    DEEP, RUN, SUFFIX = float(_a[1]), float(_a[2]), _a[3]


def pierdeep(E):
    B = lambda y: y + E  # (a face on the wall's side, carried back)
    solids = [F.box(-2.1, -1.6, 0.6, 2.1, B(1.6), 45.0),
              F.box(-2.6, -1.95, 0.0, 2.6, B(1.58), 1.3),
              F.prism_solid([(-2.6, 1.2), (2.6, 1.2), (2.6, 1.3), (2.1, 2.3), (-2.1, 2.3), (-2.6, 1.3)], -1.95, B(1.56)),
              F.prism_x([(-1.95, 1.28), (B(1.54), 1.28), (B(1.54), 2.3), (-1.6, 2.3)], -2.05, 2.05),
              F.prism_solid([(-2.1, 43.4), (2.1, 43.4), (2.8, 45.1), (-2.8, 45.1)], -1.6, B(1.57)),
              F.prism_x([(-1.6, 43.4), (B(1.53), 43.4), (B(1.53), 45.1), (-1.9, 45.1)], -2.05, 2.05),
              F.box(-2.8, -1.9, 45.0, 2.8, B(1.59), 48.0)]
    cuts = [F.box(-0.8, -2.2, zc - 4.6, 0.8, -1.3, zc + 4.6) for zc in (10.5, 32.5)]
    cuts += [_rect_ring(-2.6, 2.6, -1.95, B(1.58), 0.14, 0.35, 0.95), _rect_ring(-2.8, 2.8, -1.9, B(1.6), 0.14, 46.2, 46.9)]
    F.carve('plastic', PALE, solids, cuts, bevel=0.4, segs=3, cut_bevel=0.03)
    for zc in (10.5, 32.5):
        F.emit_all('plastic', DARK, [F.box(-0.76, -1.36, zc - 4.56, 0.76, -1.28, zc + 4.56, bevel=0.02, segs=1)])
        F.emit_all('neon', LENS, [F.box(-0.5, -1.46, zc - 4.3, 0.5, -1.36, zc + 4.3, bevel=0.04, segs=1)])
    F.emit_all('plastic', DARK, [_rect_ring(-2.6, 2.6, -1.95, B(1.58), 0.1, 0.38, 0.92, out=-0.04)])
    F.emit_all('plastic', MID, [_rect_ring(-2.8, 2.8, -1.9, B(1.6), 0.1, 46.23, 46.87, out=-0.04)])


def railrun(L):
    h = L / 2
    n = max(1, round((L - 0.6) / 4.45))
    xs = [-(h - 0.3) + i * (L - 0.6) / n for i in range(n + 1)]
    F.emit_all('plastic', DARK, [F.box(x - 0.3, -0.3, 0.0, x + 0.3, 0.3, 3.0, bevel=0.12, segs=2) for x in xs])
    F.fuse('plastic', RAILC, [F.prism_x([(-0.4, 2.7), (0.4, 2.7), (0.4, 3.05), (0.32, 3.28), (0.15, 3.38), (-0.15, 3.38), (-0.32, 3.28), (-0.4, 3.05)], -h, h)],
           bevel=0.08, segs=2, angle=40)
    F.emit_all('plastic', MID, [F.box(-(h - 0.25), -0.15, 0.35, h - 0.25, 0.15, 2.78, bevel=0.08, segs=2)])
    F.emit_all('plastic', INK, [F.box(-h, -0.2, 0.0, h, 0.2, 0.45, bevel=0.08, segs=2)])
    return n + 1


reset()
pierdeep(DEEP)
flush('hb_pierdeep' + SUFFIX)
chunky.PIECES.clear()   # (the pier stays in the scene: this second file holds both)
posts = railrun(RUN)
flush('hb_railrun' + SUFFIX)
print('DEEP %.4f U_PIER %.5f DEPTH %.4f RUN %.4f posts %d' % (DEEP, U_PIER, DEPTH, RUN, posts))
