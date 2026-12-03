# HOUSE HUNT's prop gun disguises (3 Dec 2026). The owner: "the prop gun turns you into a random pre selected prop from
# the given map!" (lamps, boxes, chairs, plants, the bin, a stool, a laundry basket). HuntConfig's house `props` list
# picks one of these from the items kit and stands it on the player's feet at its own size (uniform, never squashed):
# each is about player-sized, so it hides a body and still looks natural in the house. One-piece models (fusekit: each
# colour one closed body), no text, muted house colours. The base at z 0 round the origin, the front -Y (Roblox +Z).
#   hpg_box        a cardboard box 3.5 x 3.5 x 3, its top flaps shut and taped
#   hpg_plant      a big potted floor plant about 5 tall, broad leaf cards on stems
#   hpg_bin        a kitchen pedal bin 2.2 across, 3.6 tall: a steel drum, a domed lid on a hinge, the pedal
#   hpg_stool      a bar stool 3.4 tall: a padded round seat, a chrome post, a footrest ring, a round base
#   hpg_basket     a laundry basket 3.2 x 2.2 x 2.2 heaped with clothes, slots and hand holes
#   hpg_floorlamp  a standing lamp 6.3 tall: a weighted base, a stout pole, a big drum shade over a glowing bulb
#   run: blender -b --factory-startup -P tools/roblox/hunt_propgun.py -- <out_dir>   (writes hunt_propgun.glb)
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Matrix, Vector
from structkit import *
import fusekit as F
from hotel_props import _frond, _tube

CARD, CARD2, TAPE = 'a3845e', '957652', 'c2b089'      # (critic r1: a duller brown)
POT, SOIL, LEAF, LEAF2, STEM = 'a8846a', '4a3f36', '5d7a4e', '6e8c5c', '5b6b45'
STEEL, DARKP, PEDAL = 'a9afb5', '3c4046', '2e3135'
CUSH, CHROME = '5a6370', 'c4c9ce'
BASKET, CL1, CL2, CL3 = 'd8d2c6', '7d8fa3', 'c0a58a', '8a9a7c'
SHADE, WARM, BASE = 'e8dfcf', 'ffe2b8', '4a4d52'

def box():
    """hpg_box: a cardboard box 3.5 x 3.5 x 3, its top flaps shut flush (a seam down the middle, no lid lip: critic r1),
    a strip of tape along the seam and down the two ends"""
    F.fuse('plastic', CARD, [F.box(-1.75, -1.75, 0.0, 1.75, 1.75, 3.0)],
           cuts=[F.box(-0.03, -2.0, 2.94, 0.03, 2.0, 3.2), F.box(-2.0, -2.0, 2.94, 2.0, -1.69, 3.2) if False else F.box(-0.03, -2.0, 2.94, 0.03, 2.0, 3.2)], bevel=0.07, segs=2)
    tape = [F.box(-0.34, -1.79, 2.97, 0.34, 1.79, 3.03),                  # along the seam...
            F.box(-0.34, -1.79, 2.2, 0.34, -1.73, 3.03), F.box(-0.34, 1.73, 2.2, 0.34, 1.79, 3.03)]   # ...and down the two ends
    F.fuse('plastic', TAPE, tape, bevel=0.02, segs=1)

def plant():
    """hpg_plant: a big potted floor plant about 5 tall: a tapered pot with a rim, dark soil, a few stems rising out of
    it, broad leaf cards fanning off them (the owner's foliage rule)"""
    F.fuse('plastic', POT, [F.lathe_solid([(0.0, 0.0), (0.85, 0.0), (1.05, 1.5), (1.2, 1.6), (1.2, 1.85), (1.02, 1.85), (1.02, 1.7), (0.0, 1.7)], segs=28)], bevel=0.05, segs=2)
    F.emit_all('plastic', SOIL, [F.cyl(1.02, 1.55, 1.74, segs=28)])
    stems, leaves = [], []
    for i in range(5):
        a = i * 2 * math.pi / 5 + 0.4
        top = Vector((0.6 * math.cos(a), 0.6 * math.sin(a), 4.4 + 0.4 * (i % 3)))          # (critic r1: twice the pot's height)
        stems.append(_tube([(0.1 * math.cos(a), 0.1 * math.sin(a), 1.6), (0.3 * math.cos(a), 0.3 * math.sin(a), 3.0), tuple(top)], [0.08, 0.07, 0.05], segs=6))
        for k in range(4):                                               # four leaves up each stem
            yaw = a + (k - 1.5) * 0.8
            z = 2.5 + k * 0.62 + 0.22 * (i % 2)
            base = Vector((0.35 * math.cos(a), 0.35 * math.sin(a), z))
            leaves.append((i * 4 + k, _frond(base, yaw, 1.4 + 0.15 * (k % 2), 0.58, droop=0.55, lift=0.7)))
        leaves.append((100 + i, _frond(top, a, 1.2, 0.5, droop=0.35, lift=0.9)))
    F.emit_all('plastic', STEM, stems)
    F.emit_all('plastic', LEAF, [f for i, f in leaves if i % 2 == 0])
    F.emit_all('plastic', LEAF2, [f for i, f in leaves if i % 2 == 1])

def bin_():
    """hpg_bin: a kitchen pedal bin 2.2 across, 3.6 tall: a steel drum tapering a little to its foot, a dark band at
    the foot, a domed steel lid hinged at the back, the pedal out the front"""
    F.fuse('plastic', STEEL, [F.lathe_solid([(0.0, 0.25), (1.0, 0.25), (1.1, 3.15), (1.05, 3.22), (0.0, 3.22)], segs=36)], bevel=0.03, segs=2)
    F.fuse('plastic', DARKP, [F.lathe_solid([(0.0, 0.0), (1.02, 0.0), (1.02, 0.3), (0.0, 0.3)], segs=36),
                              F.lathe_solid([(0.0, 3.18), (1.13, 3.18), (1.13, 3.3), (0.0, 3.3)], segs=36),   # the lid's rim band
                              F.box(-0.3, 1.0, 3.12, 0.3, 1.16, 3.34)], bevel=0.03, segs=2)                     # the hinge, set into the rim (critic r1)
    F.emit_all('plastic', STEEL, [F.lathe_solid([(0.0, 3.3), (1.08, 3.3), (1.02, 3.42), (0.75, 3.55), (0.4, 3.6), (0.0, 3.61)], segs=36)])  # the lid's dome, sat on the band (no crossing)
    F.fuse('plastic', PEDAL, [F.box(-0.42, -1.45, 0.06, 0.42, -1.05, 0.2), F.box(-0.1, -1.12, 0.1, 0.1, -0.85, 0.24)], bevel=0.04, segs=2)   # the pedal and its arm, into the band

def stool():
    """hpg_stool: a bar stool 3.4 tall: a padded round seat on a chrome cup, a post, a footrest ring on three short arms,
    a round weighted base"""
    F.fuse('plastic', CUSH, [F.lathe_solid([(0.0, 2.82), (0.55, 2.82), (0.85, 2.95), (0.97, 3.12), (0.97, 3.26), (0.86, 3.38), (0.0, 3.4)], segs=32)], bevel=0.0)   # (critic r1: the seat one piece)
    ch = [F.cyl(0.21, 0.15, 2.9, segs=20),                                                   # the post (thicker)
          F.lathe_solid([(0.0, 0.0), (0.95, 0.0), (0.95, 0.08), (0.6, 0.2), (0.25, 0.28), (0.0, 0.3)], segs=32)]   # the base
    R = 0.72
    ring = bmesh.new()
    rings = []
    for i in range(32):
        a = 2 * math.pi * i / 32
        c = Vector((R * math.cos(a), R * math.sin(a), 1.25)); out = Vector((math.cos(a), math.sin(a), 0))
        rings.append([ring.verts.new(c + (out * math.cos(2 * math.pi * k / 8) + Vector((0, 0, 1)) * math.sin(2 * math.pi * k / 8)) * 0.07) for k in range(8)])
    for i in range(32):
        a_, b_ = rings[i], rings[(i + 1) % 32]
        for k in range(8): ring.faces.new((a_[k], b_[k], b_[(k + 1) % 8], a_[(k + 1) % 8]))
    ch.append(F.bm_solid(ring))
    for k in range(3):
        a = k * 2 * math.pi / 3 + math.pi / 2
        ch.append(_tube([(0.1 * math.cos(a), 0.1 * math.sin(a), 1.25), (R * math.cos(a), R * math.sin(a), 1.25)], [0.05, 0.05], segs=6))
    F.emit_all('plastic', CHROME, ch)

def basket():
    """hpg_basket: a laundry basket 3.2 x 2.2 x 2.2 heaped with clothes: one plastic tub (its walls let through with
    slots, a hand hole each end), the clothes a soft heap over the rim in three colours"""
    hw, hd, h, t = 1.6, 1.1, 1.55, 0.12
    cuts = [F.box(-hw + t, -hd + t, 0.12, hw - t, hd - t, h + 1)]                          # the hollow inside
    for k in range(-3, 4):                                                                  # slots in the long walls
        x = k * 0.36
        cuts.append(F.box(x - 0.09, -hd - 1, 0.45, x + 0.09, hd + 1, 1.15))
    for sx in (-1, 1):                                                                      # a hand hole each end
        cuts.append(F.box(sx * hw - 1, -0.38, 1.2, sx * hw + 1, 0.38, 1.4))
    F.fuse('plastic', BASKET, [F.box(-hw, -hd, 0.0, hw, hd, h)], cuts=cuts, bevel=0.04, segs=2)   # (one light bevel after the cuts: critic r2's streaks)
    # the clothes (critic r1: not pillow blobs): folded shirts stacked flat and tilted, a towel hung over the front rim
    def shirt(x, y, z, w, d, yaw, tilt):
        """a folded shirt: a crisp flat body, its folded-over top layer a little short of the front, a collar notch"""
        M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(tilt), 4, 'X')
        return [F.box(-w / 2, -d / 2, 0.0, w / 2, d / 2, 0.16, bevel=0.04, segs=2, M=M),
                F.box(-w / 2 + 0.06, -d / 2 + 0.12, 0.14, w / 2 - 0.06, d / 2, 0.26, bevel=0.04, segs=2, M=M),
                F.box(-0.2, d / 2 - 0.22, 0.24, 0.2, d / 2 - 0.02, 0.32, bevel=0.04, segs=2, M=M)]
    F.emit_all('plastic', CL1, shirt(-0.65, -0.05, 1.2, 1.3, 1.0, 6, 3) + shirt(0.55, 0.15, 1.44, 1.2, 0.95, -14, -4))   # (lower: about at the rim)
    F.emit_all('plastic', CL2, shirt(0.6, 0.0, 1.18, 1.3, 1.05, -4, 2) + shirt(-0.5, 0.12, 1.43, 1.15, 0.9, 18, 4))
    towel = [(-0.02, 1.62), (0.02, 1.62), (0.1, 1.55), (0.16, 1.0), (0.18, 0.62), (0.12, 0.62), (0.1, 1.0), (0.04, 1.5)]   # (y out from the rim, z)
    bm = bmesh.new()
    xs = [-0.7, 0.7]
    rings = [[bm.verts.new((x, -1.1 - yy, zz)) for (yy, zz) in towel] for x in xs]
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[1])
    n = len(towel)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((rings[0][i], rings[0][j], rings[1][j], rings[1][i]))
    F.emit_all('plastic', CL3, [F.bm_solid(bm), F.box(-0.7, -1.12, 1.5, 0.7, -0.6, 1.66, bevel=0.06, segs=2)])   # the towel and its fold on the rim

def floorlamp():
    """hpg_floorlamp: a standing lamp 6.2 tall: a weighted round base, a pole, a drum shade (open, its inside lit) over
    a glowing bulb"""
    F.fuse('plastic', BASE, [F.lathe_solid([(0.0, 0.0), (1.1, 0.0), (1.1, 0.08), (1.02, 0.22), (0.5, 0.4), (0.0, 0.42)], segs=32), F.cyl(0.2, 0.3, 4.75, segs=16),
                             F.lathe_solid([(0.0, 4.55), (0.3, 4.55), (0.36, 4.7), (0.22, 4.82), (0.0, 4.82)], segs=20),          # the fitting under the shade
                             F.lathe_solid([(0.0, 6.25), (0.1, 6.25), (0.13, 6.38), (0.0, 6.5)], segs=12)], bevel=0.03, segs=2, angle=40)   # the finial (critic r2)
    F.emit_all('plastic', SHADE, [F.lathe_solid([(0.0, 4.7), (1.25, 4.7), (1.0, 6.3), (0.0, 6.3)], segs=40)])   # (a quarter of the height: critic r2)
    F.emit_all('neon', WARM, [F.lathe_solid([(0.0, 4.66), (1.18, 4.66), (1.18, 4.72), (0.0, 4.72)], segs=32)])   # its glowing underside

BUILDS = (('hpg_box', box), ('hpg_plant', plant), ('hpg_bin', bin_), ('hpg_stool', stool), ('hpg_basket', basket),
          ('hpg_floorlamp', floorlamp))

if __name__ == '__main__':
    reset()
    for name, fn in BUILDS:
        fn(); keep(name)
    export_all('hunt_propgun.glb')
