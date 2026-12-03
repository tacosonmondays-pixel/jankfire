# THE HOTEL hub's kit (20 Nov 2026; the owner: "try 3 new ones, on elike the previous hub one thats like a full hotel
# look"; "by old design I meant lke the chunker structes you know? we just add subtle texture to them now"). The chunky
# structure and furniture of a hotel interior: few big shapes, every sharp edge bevelled (2 steps) under a Weighted
# Normal; the subtle textures go on the big Studio surfaces (plaster walls, stone and carpet floors, wood dado) in
# HubHotel. Vault plan: Hubs/Hotel hub plan.md. 1 unit = 1 stud, Z up, a model's front faces -Y (+Z in Roblox).
# Origins: free-standing pieces at the middle of their footprint on the floor; WALL pieces at the wall's face (y 0),
# standing out toward -Y; CEILING pieces at the ceiling's underside (z 0), hanging down.
#   ht_pier        a square pier under the mezzanine, 3.4 x 3.4 x 13.05 (base, shaft 2.6, two-step capital)
#   ht_pilaster    a wall pilaster, the full 26 (base 3.6 wide, shaft 2.8, capital 3.6; 1.0 / 1.6 proud)
#   ht_pilasterMid the same, 18 high (the ballroom's walls, under the vault)
#   ht_pilasterLow the same, 14 high (the bar, the corridors)
#   ht_cornice     a cornice run, 8 long, 2.5 high, 1.7 proud; its top at z 0 (hang it under a ceiling)
#   ht_doorS       a deep surround for an 8 x 10 opening (its foot middle at the origin): jambs, head, cap, plinths
#   ht_doorL       the same for 16 x 14 (the ballroom's doors)
#   ht_baluster    a solid parapet run, 8 long: plinth, a framed recessed field, a rounded cap; 3.4 high, 1.6 deep
#   ht_newel       a newel post, 1.8 x 1.8 x 3.9 with a cap
#   ht_coffer      a coffer cell, 14 x 16, beams 1.4 wide and 2.0 deep, a recessed lamp housing in the middle (ceiling)
#   ht_chandelier  (round 3) a ceiling ring light, 10 across and 1.8 deep: one thick brass ring, a glowing ring inside
#   ht_palm        a palm in a big pot, about 8 high
#   ht_sofa        a sofa, 7.4 x 3.3 x 3.05 (hotel_seats.py: one shell in the hotel's accent, cushions a shade lighter)
#   ht_armchair    an armchair, 3.6 x 3.3 x 3.05 (hotel_seats.py)
#   ht_table       a low table, 4.4 x 2.6 x 1.3
#   ht_desk        the reception desk, 15 x 3.4 x 3.9: a panelled front, a stone top, a back shelf
#   ht_fountain    the fountain, the lobby's centre object: a basin 18 across (a 2-wide rim, 1.8 high), two tiers to 10
#   ht_dado        a panelled wood dado, 8 long, 4.6 high: skirting, two raised panels, a rail (wall piece)
#   ht_doors       closed panelled double doors in a frame, 7 x 9.6 (wall piece)
#   ht_sconce      a wall lamp, 1.2 x 0.9 x 1.8, its middle at the origin (wall piece)
#   ht_lift        lift doors in a deep surround, 11.6 x 12.15 (wall piece; HUBS travel stands in front)
#   ht_vault       one 17-long bay of the ballroom's barrel vault: the shell from the walls' top (18) up to 26.6
#   ht_vaultrib    a vault rib, 2.4 wide and 1.8 deep, from wall to wall, with a springer block each end
#   ht_trophy      (round 3) the ballroom's end piece: a big two-handled cup on a stepped stone plinth, 16 high
#   ht_wallpanel   a raised moulded panel, 6 x 10 (wall piece) for the bare plaster fields
# run: blender -b --factory-startup -P tools/roblox/hotel_models.py -- <out_dir> [preview.jpg]
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from structkit import *

CREAM, CREAM2, STONE, STONE2 = 'e3d9c7', 'd2c6b2', 'cdc2b1', 'b5aa98'
WOOD, WOOD2, BRASS, DARK = '6e5340', '5b4434', 'a89466', '3a3530'
VAULT = 'cbbfab'                                        # (judge round 1: the ballroom's vault a step darker)
ACC, ACC2, FAB = '4d6a58', '5d7a67', '8a8072'          # the hotel's one accent (a quiet green) on the upholstery
POT, LEAF, LEAF2, TRUNK, SOIL = 'b8a48a', '4f7044', '5f7a4c', '7a6a55', '4a4038'
WARM, BASIN = 'ffe2b8', '8f9a98'
reset()

# ------------------------------------------------------------------ structure
# (3 Dec 2026, the prop audit batch 3: the pier, pilasters, cornice, door surrounds, balustrade, double doors, lift, vault
# rib, desk and the trophy's plinth are hotel_trims.py's one-piece models; the old stacked blocks are in git history)
import hotel_trims
hotel_trims.pier(); keep('ht_pier')
hotel_trims.pilaster(26); keep('ht_pilaster')
hotel_trims.pilaster(18); keep('ht_pilasterMid')
hotel_trims.pilaster(14); keep('ht_pilasterLow')
hotel_trims.cornice(); keep('ht_cornice')
hotel_trims.door_surround(8, 10); keep('ht_doorS')
hotel_trims.door_surround(16, 14); keep('ht_doorL')
hotel_trims.balustrade(); keep('ht_baluster')
import hotel_props
hotel_props.newel(); keep('ht_newel')

hotel_props.coffer(); keep('ht_coffer')

hotel_props.chandelier(); keep('ht_chandelier')

# ------------------------------------------------------------------ furniture and planting
hotel_props.palm(); keep('ht_palm')

# the sofa and armchair: since 3 Dec 2026 the fused seats of hotel_seats.py (one carved shell, cushions one shade
# lighter, wooden feet; the owner: "can they be one piece?"). The old stack of four soft boxes is in git history (499c78e)
import hotel_seats
hotel_seats.seat(7.4, 3); keep('ht_sofa')
hotel_seats.seat(3.6, 1); keep('ht_armchair')

hotel_props.table(); keep('ht_table')

hotel_trims.desk(); keep('ht_desk')

hotel_props.fountain(); keep('ht_fountain')

# ------------------------------------------------------------------ wall pieces
def dado():
    bx('plastic', DARK, 8.0, 0.4, 0.6, 0, -0.15, 0.3, bevel=0.08)            # skirting
    bx('wood', WOOD, 8.0, 0.35, 3.6, 0, -0.12, 2.4, bevel=0.06)              # the boarding
    for s in (-1, 1):
        bx('wood', WOOD2, 3.2, 0.25, 2.6, s * 2.0, -0.35, 2.4, bevel=0.1)       # raised panels
    bx('wood', WOOD, 8.0, 0.6, 0.4, 0, -0.25, 4.4, bevel=0.12)               # the rail
dado(); keep('ht_dado')

hotel_trims.doors(); keep('ht_doors')

hotel_props.sconce(); keep('ht_sconce')

hotel_trims.lift(); keep('ht_lift')

hotel_props.wallpanel(); keep('ht_wallpanel')

# ------------------------------------------------------------------ the ballroom's barrel vault (52 wide, walls 18 high, crown 26)
R, ZC = 46.25, -20.25
A = math.asin(26.0 / R)
def arc(r, n=18):
    return [(r * math.sin(-A + 2 * A * i / n), ZC + r * math.cos(-A + 2 * A * i / n)) for i in range(n + 1)]
shell = arc(R) + arc(R + 0.7)[::-1]
prism('plastic', VAULT, shell, 17.0, bevel=0.0)
keep('ht_vault')
hotel_trims.vault_rib(R, ZC); keep('ht_vaultrib')

# ------------------------------------------------------------------ the ballroom's end piece (round 3: ONE big thing on axis)
GOLD, GOLD2 = 'c9a254', 'b08c45'
hotel_trims.trophy_plinth()                                                      # (one stepped body, an inlaid top)
lathe('plastic', GOLD, [(0.0, 2.8), (2.5, 2.8), (2.5, 3.5), (1.7, 4.1), (0.85, 4.9), (0.7, 6.9), (1.15, 7.4), (1.25, 7.9),
                       (1.6, 8.2), (3.3, 9.0), (4.5, 10.5), (5.0, 12.4), (5.1, 13.9), (5.45, 14.3), (5.45, 14.8),
                       (4.7, 14.8), (4.5, 14.3), (0.0, 13.8)], segs=40)
lathe('plastic', GOLD2, ring_prof(1.3, 0.35, 10), M=T(0, 0, 7.6), segs=28, cap=False)  # the knot on the stem
for sx in (-1, 1):
    lathe('plastic', GOLD, ring_prof(1.9, 0.55, 12), M=T(sx * 5.0, 0, 11.6) @ RX(math.pi / 2), segs=24, cap=False)
keep('ht_trophy')

export_all('hotel.glb')
if len(sys.argv) > sys.argv.index('--') + 2:
    preview(sys.argv[sys.argv.index('--') + 2], cols=6)
