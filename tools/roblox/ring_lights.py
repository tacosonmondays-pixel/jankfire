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

# ---------------------------------------------------------------- batch 3 (3 Dec): the ring's structure pieces
PALE, MID, LENS, RAILC = 'a4aab8', '5b6478', 'f4f8ff', 'c4c8d4'

def _rect_ring(x0, x1, y0, y1, inset, z0, z1, out=1.0):
    """a rectangular frame (a ring cutter, or a let-in band): from the rectangle inset by inset out to out beyond it"""
    bm = bmesh.new()
    po = [(x0 - out, y0 - out), (x1 + out, y0 - out), (x1 + out, y1 + out), (x0 - out, y1 + out)]
    pi = [(x0 + inset, y0 + inset), (x1 - inset, y0 + inset), (x1 - inset, y1 - inset), (x0 + inset, y1 - inset)]
    o0 = [bm.verts.new((x, y, z0)) for (x, y) in po]; o1 = [bm.verts.new((x, y, z1)) for (x, y) in po]
    i0 = [bm.verts.new((x, y, z0)) for (x, y) in pi]; i1 = [bm.verts.new((x, y, z1)) for (x, y) in pi]
    for k in range(4):
        j = (k + 1) % 4
        bm.faces.new((o0[k], o0[j], o1[j], o1[k])); bm.faces.new((i0[j], i0[k], i1[k], i1[j]))
        bm.faces.new((o1[k], o1[j], i1[j], i1[k])); bm.faces.new((o0[j], o0[k], i0[k], i0[j]))
    return F.bm_solid(bm)

def pier():
    """hb_pier, a wall pier 48 tall, its back on the wall at y +1.6 (critic 6: the corbel read as a collar; r1: a glued-on
    corbel, a cap and a shoe): ONE pale body: a moulded foot chamfering into the shaft, the shaft with its two light slots
    recessed, the capital flaring out of the shaft to the head (no corbel: the hubs stretch the pier, so nothing sits on it). The
    old colours come back as let-in bands only: the dark skirting band at the foot, the MID abacus band in the head"""
    solids = [F.box(-2.1, -1.6, 0.6, 2.1, 1.6, 45.0),                                  # the shaft (faces staggered: no coplanar unions)
              F.box(-2.6, -1.95, 0.0, 2.6, 1.58, 1.3),                                 # the foot
              F.prism_solid([(-2.6, 1.2), (2.6, 1.2), (2.6, 1.3), (2.1, 2.3), (-2.1, 2.3), (-2.6, 1.3)], -1.95, 1.56),   # (overlaps the foot: touching faces broke the cut)
              F.prism_x([(-1.95, 1.28), (1.54, 1.28), (1.54, 2.3), (-1.6, 2.3)], -2.05, 2.05),
              F.prism_solid([(-2.1, 43.4), (2.1, 43.4), (2.8, 45.1), (-2.8, 45.1)], -1.6, 1.57),   # the capital's flare
              F.prism_x([(-1.6, 43.4), (1.53, 43.4), (1.53, 45.1), (-1.9, 45.1)], -2.05, 2.05),
              F.box(-2.8, -1.9, 45.0, 2.8, 1.59, 48.0)]                                # the head
    cuts = [F.box(-0.8, -2.2, zc - 4.6, 0.8, -1.3, zc + 4.6) for zc in (10.5, 32.5)]
    cuts += [_rect_ring(-2.6, 2.6, -1.95, 1.58, 0.14, 0.35, 0.95), _rect_ring(-2.8, 2.8, -1.9, 1.6, 0.14, 46.2, 46.9)]
    F.carve('plastic', PALE, solids, cuts, bevel=0.4, segs=3, cut_bevel=0.03)
    for zc in (10.5, 32.5):
        F.emit_all('plastic', DARK, [F.box(-0.76, -1.36, zc - 4.56, 0.76, -1.28, zc + 4.56, bevel=0.02, segs=1)])
        F.emit_all('neon', LENS, [F.box(-0.5, -1.46, zc - 4.3, 0.5, -1.36, zc + 4.3, bevel=0.04, segs=1)])
    F.emit_all('plastic', DARK, [_rect_ring(-2.6, 2.6, -1.95, 1.58, 0.1, 0.38, 0.92, out=-0.04)])      # the skirting band
    F.emit_all('plastic', MID, [_rect_ring(-2.8, 2.8, -1.9, 1.6, 0.1, 46.23, 46.87, out=-0.04)])      # the abacus band

def portal():
    """hb_portal, a door surround the same both sides, opening 14.2 x 16.9 (critic 5: the head stacked on the posts and
    overhanging): ONE pale frame carved from a block, the room's colour band let into the head on both faces, the light
    bar recessed into the head's underside, dark plinth blocks at the feet"""
    F.carve('plastic', PALE, [F.box(-8.8, -1.6, 0.0, 8.8, 1.6, 19.6)],
            [F.box(-6.0, sy * 1.6 - 0.14 if sy > 0 else -2.2, 17.9, 6.0, 2.2 if sy > 0 else -1.6 + 0.14, 18.7) for sy in (-1, 1)] +
            [F.box(-4.8, -1.0, 16.0, 4.8, 1.0, 17.25)] +
            [_rect_ring(sx * 7.95 - 0.85, sx * 7.95 + 0.85, -1.6, 1.6, 0.14, 0.27, 0.93) for sx in (-1, 1)],   # (critic r1: the feet are the frame's own, a dark band let in)
            bevel=0.45, segs=3, cut_bevel=0.04, cuts1=[F.box(-7.1, -3.0, -1.0, 7.1, 3.0, 16.9)])
    F.emit_all('plastic', PINK, [F.box(-5.95, sy * 1.5 - 0.04, 17.95, 5.95, sy * 1.5 + 0.04, 18.65, bevel=0.02, segs=1) for sy in (-1, 1)])
    F.emit_all('plastic', DARK, [F.box(-4.76, -0.96, 17.12, 4.76, 0.96, 17.22, bevel=0.02, segs=1)])
    F.emit_all('neon', LENS, [F.box(-4.3, -0.6, 17.02, 4.3, 0.6, 17.12, bevel=0.03, segs=1)])
    F.emit_all('plastic', DARK, [_rect_ring(sx * 7.95 - 0.85, sx * 7.95 + 0.85, -1.6, 1.6, 0.1, 0.3, 0.9, out=-0.04) for sx in (-1, 1)])   # the skirting bands

def rail():
    """hb_rail, 9.5 of balcony rail on z 0, along x (critic 6: the handrail ran past the end post): end posts flush with
    the rail's ends (their outer faces at +-4.75), a middle post, the rounded handrail on top, the infill panel run into
    the posts, the base strip under them; every part seated in the next"""
    F.emit_all('plastic', DARK, [F.box(x - 0.3, -0.3, 0.0, x + 0.3, 0.3, 3.0, bevel=0.12, segs=2) for x in (-4.45, 0.0, 4.45)])
    F.fuse('plastic', RAILC, [F.prism_x([(-0.4, 2.7), (0.4, 2.7), (0.4, 3.05), (0.32, 3.28), (0.15, 3.38), (-0.15, 3.38), (-0.32, 3.28), (-0.4, 3.05)], -4.75, 4.75)],
           bevel=0.08, segs=2, angle=40)
    F.emit_all('plastic', MID, [F.box(-4.5, -0.15, 0.35, 4.5, 0.15, 2.78, bevel=0.08, segs=2)])   # (r1: run into the base and the rail: no gaps)
    F.emit_all('plastic', INK, [F.box(-4.75, -0.2, 0.0, 4.75, 0.2, 0.45, bevel=0.08, segs=2)])

if __name__ == '__main__':
    for name, fn in (('hb_screen', screen), ('hb_walllight', walllight), ('hb_droplight', droplight), ('hb_pier', pier),
                     ('hb_portal', portal), ('hb_rail', rail)):
        reset(); fn(); flush(name)
