# THE GRAND ROTUNDA's ring without stretched kit pieces (3 Dec 2026; the owner: "smaller/bigger never means squash or
# stretch; shorter legs or uniform scale"). The ring's plan warp (HubRotunda R.WARP_MODE "stretch") had drawn the kit's
# wall piers 1.96 deep against 0.76 across and up, and its balcony rails 1.53 long and 1.6 deep. Two kit pieces drawn
# to the ring's own sizes instead, so studio-tools/HubRotHotel.luau's HRH.unstretch can set them at one scale:
#   hb_pierdeep  hub_models.py's hb_pier, every piece that meets the wall carried back to it by DEEP more (the front,
#                its lit slots, plinth, corbel and head as they are); placed at the ring's height scale (0.762) it is
#                as deep as the stretched one was (7.04)
#   hb_railrun   hub_models.py's hb_rail drawn at the ring's run (RUN long): its bars at that length, its posts
#                repeated at their own size about 4.3 apart; placed at its own size
# 1 unit = 1 stud, Z up, the front faces -Y (the wall behind the pier at +Y), the floor at z 0.
#   run: blender -b --factory-startup -P tools/roblox/ring_unstretch.py -- <out_dir>   (hb_railrun.glb holds both)
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chunky import *

PALE, MID, LENS = 'a4aab8', '5b6478', 'f4f8ff'
U_PIER = 28.5765 / 37.5            # (the stretched pier's height over the kit's: the scale it is set at)
DEEP = 7.04 / U_PIER - 3.6         # (what the kit pier's 3.6 of depth needs to reach the stretched one's 7.04)
RUN = 14.5345                      # (the ring's rail run, the stretched rail's length)


def slot(x, y, z, h, w=1.0, face=-1):
    """a light slot on a face looking along Y: a dark housing and a white lens (hub_models.py's)"""
    box('plastic', DARK, w + 1.0, 0.36, h + 1.4, x, y, z, bevel=0.12)
    box('neon', LENS, w, 0.36, h, x, y + face * 0.1, z, bevel=0.1)


def deep(kind, hexc, sx, sy, sz, x, y, z, bevel):
    """a hub_models box whose back is on the wall (y + sy/2 = 1.6), carried back DEEP further"""
    box(kind, hexc, sx, sy + DEEP, sz, x, y + DEEP / 2, z, bevel=bevel)


reset()
# ------------------------------------------------------------------ hb_pierdeep (the wall is at y 1.6 + DEEP)
deep('plastic', DARK, 6.2, 3.6, 3.0, 0, -0.2, 1.5, bevel=0.5)
deep('plastic', PALE, 4.2, 3.2, 42.4, 0, 0, 24.0, bevel=0.6)
deep('plastic', MID, 5.4, 3.5, 1.3, 0, -0.15, 18.7, bevel=0.3)            # the corbel under the balcony
deep('plastic', MID, 5.6, 3.5, 2.8, 0, -0.15, 46.6, bevel=0.6)            # the head
slot(0, -1.6, 10.5, 8.6)
slot(0, -1.6, 32.5, 8.6)
flush('hb_pierdeep')

# ------------------------------------------------------------------ hb_railrun (stands on z 0, runs along X)
PIECES.clear()   # (the pier stays in the scene: this second file holds both)
n = max(1, round((RUN - 0.9) / 4.3))
for i in range(n + 1):
    box('plastic', DARK, 0.6, 0.6, 3.1, -(RUN / 2 - 0.45) + i * (RUN - 0.9) / n, 0, 1.55, bevel=0.14)
box('plastic', 'c4c8d4', RUN, 0.8, 0.7, 0, 0, 3.05, bevel=0.24)
box('plastic', MID, RUN - 0.5, 0.3, 1.7, 0, 0, 1.45, bevel=0.1)
box('plastic', INK, RUN, 0.4, 0.45, 0, 0, 0.23, bevel=0.08)
flush('hb_railrun')
print('DEEP %.4f U_PIER %.5f RUN %.4f posts %d' % (DEEP, U_PIER, RUN, n + 1))
