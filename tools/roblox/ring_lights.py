# The ring hubs' screen bezel and lamps rebuilt as one-piece models (3 Dec 2026, the prop audit; critic before: hb_screen
# 2, hb_walllight 3, hb_droplight 4). Drop-in replacements for hub_models.py's pieces of the same names: the same
# pipeline (chunky.flush, one .glb per model, written raw like the rest of that kit), the same frame (z up, the front
# -Y), the same sizes and the same colour keys, so B.put's maps (2e3140 to the pier colour, fff1d6 to the warm light)
# still work.
#   hb_screen     the bezel round a 22 x 11 screen (z 2.1 .. 13.3), 25.4 x 1.6 x 15.4: ONE carved frame, the
#                 no indicator lights (old: 4 loose bars, overhangs, corners that didn't meet, coloured dots)
#   hb_walllight  a wall lamp, 1.5 x 0.45 x 3 (the wall at y +0.45): one plate with the glowing lens recessed, centred
#   hb_droplight  a hanging lamp, the ceiling at z 0: a canopy, a round rod, a deep shade with its glowing face inside
#   run: blender -b --factory-startup -P tools/roblox/ring_lights.py -- <out_dir>
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chunky import *
from chunky import _emit
import fusekit as F

WARM = 'fff1d6'

def screen():
    F.fuse('plastic', DARK, [F.box(-12.7, -0.8, 0.0, 12.7, 0.8, 15.4)],
           cuts=[F.box(-11.0, -2.0, 2.1, 11.0, 2.0, 13.3)], bevel=0.45, segs=3)
    # (no indicator lights: the owner's rule for the hubs; the old bezel's cyan and pink dots are gone)

def walllight():
    F.fuse('plastic', DARK, [F.box(-0.75, 0.0, 0.0, 0.75, 0.45, 3.0, bevel=0.16)],
           cuts=[F.box(-0.47, -0.5, 0.32, 0.47, 0.12, 2.68, bevel=0.08)], mode='before')
    F.emit_all('neon', 'ffcf8a', [F.box(-0.44, 0.06, 0.35, 0.44, 0.2, 2.65, bevel=0.06, segs=2)])

def droplight():
    F.fuse('plastic', '3a3d4a', [F.lathe_solid([(0.0, -0.45), (0.55, -0.45), (0.85, -0.25), (0.9, 0.0), (0.0, 0.0)], segs=40)], bevel=0.08, segs=3)  # the canopy
    F.emit_all('plastic', INK, [F.cyl(0.16, -4.5, -0.35, segs=14)])                                       # the rod
    F.fuse('plastic', DARK, [F.lathe_solid([(0.0, -4.4), (0.35, -4.4), (0.5, -4.6), (1.05, -5.1), (1.5, -5.7), (1.62, -6.0), (1.45, -6.05), (1.3, -5.8), (0.0, -5.6)], segs=32)], bevel=0.05, segs=2)  # the shade (deep, open under)
    F.emit_all('neon', WARM, [F.lathe_solid([(0.0, -5.72), (1.28, -5.78), (1.28, -5.68), (0.0, -5.6)], segs=32)])   # its glowing face, up inside

if __name__ == '__main__':
    for name, fn in (('hb_screen', screen), ('hb_walllight', walllight), ('hb_droplight', droplight)):
        reset(); fn(); flush(name)
