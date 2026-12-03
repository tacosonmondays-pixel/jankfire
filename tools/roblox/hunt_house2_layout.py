# THE BIG HOUSE (3 Dec 2026, hunt-mode): HOUSE HUNT's second, bigger house, the blockout (step 1 of the owner-approved plan,
# side-session-notes holdout/new-house-plan-03dec.md). The current house (hunt_house_layout.py) stays live until this one
# passes every gate and the owner has seen it; the live switch is one line (HuntConfig.MAP_ONLY).
#
# The owner's rules, built in as gates: "chunky but if there's depth and detail add it, don't cheap out", "Holes in
# fridges tubs toilets sinks etc!", "Nothing blocks doorways unless intended, doors fit in their frames, nothing over
# windows unless intended, no floating objects, don't make the same mistakes I had you correct before", things face the
# right way, "smaller" never means squashed (no piece scaled on one axis).
#
# A main block of 150 x 104 on four levels: the BASEMENT (B, its floor top at -13), the GROUND floor (G, 0), the UPPER
# floor (U, 13) and the ATTIC (A, 26) under a steep gable with the eaves' crawl spaces either side; an attached two-car
# garage east, a sunroom off the back; a 280 x 320 lot with the pool and its pool house, the treehouse, the shed, a
# doghouse, the trampoline and the swing set. Same units as THE HOUSE: studs, x east, z south (the front door faces +z,
# the garden is at -z), y up; a storey 13 (12 clear, a 1-stud slab); outside walls 2, inside 1; doors 6 x 9.5; window
# sill 3.5, head 9.5; the 1.5x house scale; halls 8+ wide so eight or more players never jam.
#
# The walls aren't typed by hand: each level's rooms are drawn as rectangles with a stud between neighbours, and every
# stud of the building's footprint that no room covers becomes wall (rasterised at half a stud, merged into runs), so a
# wall always meets its rooms exactly. Doors and windows are holes in those runs.
#
#   py tools/roblox/hunt_house2_layout.py           the gates (each prints its count; nothing ships unless all are 0)
#   py tools/roblox/hunt_house2_layout.py --svg D   also a top-down plan per level, as SVG, into folder D
import os, sys, math

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from maplayout import SOLID, ROT, OPENS, STAIRS, box, wall, slab, subtract

TITLE = 'THE BIG HOUSE'
B0, G0, U0, A0 = -13.0, 0.0, 13.0, 26.0          # the floors' tops
LVY = {'B': B0, 'G': G0, 'U': U0, 'A': A0}
LEVELS = ('B', 'G', 'U', 'A')
CLEAR = 12.0                                      # a storey's clear height
DOOR_W, DOOR_H = 6.0, 9.5
SILL, HEAD = 3.5, 9.5
GROUND = -1.5                                     # the lawn
PATIO = -1.0                                      # the garage floor, the driveway, the terrace
OX0, OX1, OZ0, OZ1 = -75.0, 75.0, -52.0, 52.0     # the main block's outside faces (walls 2 thick: inside faces +-73, +-50)
GARAGE = (75.0, -6.0, 125.0, 52.0)                # its outside faces (G only)
SUN = (15.0, -78.0, 45.0, -52.0)                  # the sunroom's outside faces (G only)
LOT = (-130.0, -200.0, 150.0, 120.0)              # the lot's invisible walls (x0, z0, x1, z1)
RIDGE_UP = 20.0                                   # the gable: eaves 1 over the attic floor at z +-52, the ridge 20 over it at z 0
EAVE_UP = 1.0
KNEE = 31.0                                       # the attic's knee walls (|z|), 8.7 tall: the eaves' crawl spaces behind

# ================================================================ rooms
ROOMS = []
def room(rid, name, lv, r, floor='oak', wall='plaster', light=True, kind='room'):
    ROOMS.append(dict(id=rid, name=name, lv=lv, r=tuple(float(v) for v in r), floor=floor, wall=wall, light=light, kind=kind))

# ---- the basement (B): the rec room, storage, the furnace room, the workshop, the wine cellar, the chute's landing
room('bstair', 'Stair', 'B', (-14, -17, -5, 7), 'concrete', 'block', kind='stair')
room('bhall', 'Basement Hall', 'B', (-14, -40, 14, -18), 'concrete', 'block', kind='hall')
room('bcorr', 'Basement Corridor', 'B', (-4, -17, 14, 50), 'concrete', 'block', kind='hall')
room('rec', 'Rec Room', 'B', (-73, 8, -5, 50), 'carpet')
room('storage', 'Storage Room', 'B', (-73, -50, -32, 7), 'concrete', 'block')
room('furnace', 'Furnace Room', 'B', (-31, -50, -15, -22), 'concrete', 'block')
room('chute', 'Chute Landing', 'B', (-31, -21, -15, 7), 'concrete', 'block')
room('wine', 'Wine Cellar', 'B', (15, 18, 44, 50), 'stone', 'brick')
room('bstore', 'Pantry Store', 'B', (45, 18, 73, 50), 'concrete', 'block')
room('gym', 'Gym', 'B', (15, -17, 73, 17), 'rubber', 'block')
room('workshop', 'Workshop', 'B', (15, -50, 73, -18), 'concrete', 'block')
room('bsouth', 'Boiler Store', 'B', (-14, -50, 14, -41), 'concrete', 'block')

# ---- the ground floor (G)
room('foyer', 'Foyer', 'G', (-14, 18, 14, 50), 'stone', kind='hall')                  # double height (the void over x -14..14, z 28..50)
room('coats', 'Coat Closet', 'G', (-14, 41, -8, 50), 'oak', kind='closet')
room('understair', 'Under the Stair', 'G', (6, 28.5, 14, 42), 'oak', kind='closet')
room('living', 'Living Room', 'G', (-73, 18, -15, 50), 'oak')
room('study', 'Library', 'G', (15, 18, 44, 50), 'oak')
room('dining', 'Dining Room', 'G', (45, 18, 73, 50), 'oak')
room('hall', 'Hall', 'G', (-73, 8, 73, 17), 'oak', kind='hall')
room('family', 'Family Room', 'G', (-73, -50, -32, 7), 'oak')
room('laundry', 'Laundry', 'G', (-31, -50, -15, -22), 'tilefloor', 'tile')
room('utility', 'Utility Closet', 'G', (-31, -21, -15, -8), 'tilefloor', kind='closet')
room('wc', 'Powder Room', 'G', (-31, -7, -15, 7), 'bathtile', 'tile')
room('gstair', 'Basement Stair', 'G', (-14, -17, -5, 7), 'oak', kind='stair')
room('bpass', 'Back Passage', 'G', (-4, -17, 5, 7), 'stone', kind='hall')
room('pantry', 'Pantry', 'G', (6, -17, 14, 7), 'tilefloor', kind='closet')
room('backhall', 'Back Hall', 'G', (-14, -50, 14, -18), 'stone')
room('kitchen', 'Kitchen', 'G', (15, -28, 73, 7), 'tilefloor')
room('gardenroom', 'Garden Room', 'G', (15, -50, 39, -29), 'stone')
room('nook', 'Breakfast Nook', 'G', (40, -50, 73, -29), 'tilefloor')
room('sunroom', 'Sunroom', 'G', (17, -76, 43, -51), 'stone', 'glass')
room('garage', 'Garage', 'G', (77, -4, 123, 50), 'concrete', 'block')

# ---- the upper floor (U)
room('landing', 'Landing', 'U', (-14, 18, 14, 27), 'carpet', kind='hall')
room('mainbed', 'Main Bedroom', 'U', (-73, 18, -30, 50), 'carpet')
room('walkin', 'Walk-in Closet', 'U', (-29, 18, -15, 28), 'carpet', kind='closet')
room('ensuite', 'Main Bathroom', 'U', (-29, 29, -15, 50), 'bathtile', 'tile')
room('teen', 'Teen Room', 'U', (15, 18, 44, 50), 'carpet')
room('guest', 'Guest Room', 'U', (45, 18, 73, 50), 'carpet')
room('uhall', 'Upper Hall', 'U', (-73, 8, 73, 17), 'carpet', kind='hall')
room('kids', "Kids' Room", 'U', (-73, -50, -40, 7), 'carpet')
room('game', 'Game Room', 'U', (-39, -50, -12, -18), 'carpet')
room('uback', 'Back Corridor', 'U', (-11, -50, -2, 7), 'carpet', kind='hall')
room('bath', 'Family Bathroom', 'U', (-39, -17, -20, 7), 'bathtile', 'tile')
room('linen', 'Linen Closet', 'U', (-19, -17, -12, 7), 'carpet', kind='closet')
room('office', 'Home Office', 'U', (-11, -17, 30, 7), 'oak')
room('music', 'Music Room', 'U', (-1, -50, 30, -18), 'oak')
room('cinema', 'Home Cinema', 'U', (31, -50, 73, 7), 'carpet')

# ---- the attic (A): one room under the ridge between the knee walls, the eaves' crawl spaces behind them
room('attic', 'Attic', 'A', (-73, -KNEE, 73, KNEE), 'boards', 'boards')
room('eavesN', 'Eaves (north)', 'A', (-73, KNEE + 1, 73, 50), 'boards', 'boards', light=False, kind='crawl')
room('eavesS', 'Eaves (south)', 'A', (-73, -50, 73, -KNEE - 1), 'boards', 'boards', light=False, kind='crawl')

# the open-to-below areas (no floor on that level): the foyer's double height, the stairs' openings
VOIDS = {
    'U': [(-14, 27, 14, 50), (6, 25.2, 14, 27)],  # the foyer's void (the landing's rail along z 27), the main stair's top
    'G': [(-13, -15, -6, 6)],                     # the basement stair's opening
    'A': [(-13.5, 19, -3, 22)],                   # the attic ladder's hatch (over the landing's west end)
}

# ================================================================ doors and windows (all openings, per level)
DOORS = []        # dict(id, kind, axis, line, a0, a1, y0, y1, hinge, swing, rooms, lv)
def door(did, kind, lv, axis, line, a0, a1, rooms=(), hinge='a0', swing=1, h=DOOR_H, leaf=True):
    """an opening in the wall along `axis` ('x': the wall runs along x, its centre line z = line; 'z' the other way), a0..a1
    along it; kind door / front / back / slide / arch / open (arch and open have no leaf); hinge on a0's or a1's side"""
    b = LVY[lv]
    DOORS.append(dict(id=did, kind=kind, axis=axis, line=float(line), a0=float(a0), a1=float(a1), y0=b, y1=b + h,
                      hinge=hinge, swing=swing, rooms=tuple(rooms), lv=lv, leaf=leaf and kind not in ('arch', 'open', 'hatch')))

# ---- B
door('b_stair', 'open', 'B', 'x', -17.5, -12, -6, ('bstair', 'bhall'), h=10.5, leaf=False)
door('b_corr', 'arch', 'B', 'z', -4.5, -10, -2, ('bstair', 'bcorr'), h=10.0)  # (the stair's foot also opens east)
door('b_rec', 'door', 'B', 'z', -4.5, 30, 36, ('rec', 'bcorr'), 'a0', -1)
door('b_storage', 'door', 'B', 'x', 7.5, -60, -54, ('rec', 'storage'), 'a0', -1)
door('b_furnace', 'door', 'B', 'z', -14.5, -32, -26, ('furnace', 'bhall'), 'a1', -1)
door('b_chute', 'door', 'B', 'x', 7.5, -26, -20, ('chute', 'rec'), 'a1', 1)
door('b_storefurn', 'door', 'B', 'z', -31.5, -46, -40, ('storage', 'furnace'), 'a0', 1)
door('b_wine', 'door', 'B', 'z', 14.5, 26, 32, ('bcorr', 'wine'), 'a0', 1)
door('b_bstore', 'door', 'B', 'z', 44.5, 30, 36, ('wine', 'bstore'), 'a0', 1)
door('b_gym', 'arch', 'B', 'z', 14.5, -6, 4, ('bcorr', 'gym'), h=10.0)
door('b_workshop', 'door', 'B', 'z', 14.5, -32, -26, ('bhall', 'workshop'), 'a0', 1)
door('b_bsouth', 'door', 'B', 'x', -40.5, -3, 3, ('bhall', 'bsouth'), 'a0', 1)
# ---- G
door('front', 'front', 'G', 'x', 51, -4, 4, ('foyer',), 'a0', -1, h=10.5)
door('g_coats', 'door', 'G', 'z', -7.5, 42.5, 48.5, ('foyer', 'coats'), 'a1', -1)
door('g_under', 'door', 'G', 'z', 5.5, 30, 36, ('foyer', 'understair'), 'a0', -1)
door('g_living', 'arch', 'G', 'z', -14.5, 22, 34, ('living', 'foyer'), h=10.5)
door('g_study', 'door', 'G', 'z', 14.5, 20, 26, ('foyer', 'study'), 'a0', 1)
door('g_foyerhall', 'arch', 'G', 'x', 17.5, -12, 4, ('foyer', 'hall'), h=10.5)
door('g_dining', 'arch', 'G', 'x', 17.5, 50, 66, ('hall', 'dining'), h=10.5)
door('g_livhall', 'door', 'G', 'x', 17.5, -60, -54, ('hall', 'living'), 'a0', 1)
door('g_family', 'arch', 'G', 'x', 7.5, -62, -44, ('family', 'hall'), h=10.5)
door('g_laundry', 'door', 'G', 'z', -31.5, -40, -34, ('family', 'laundry'), 'a0', 1)
door('g_back_w', 'back', 'G', 'x', -51, -27, -21, ('laundry',), 'a0', 1)
door('g_utility', 'door', 'G', 'x', -21.5, -26, -20, ('laundry', 'utility'), 'a1', 1)
door('g_wc', 'door', 'G', 'x', 7.5, -26, -20, ('wc', 'hall'), 'a1', 1)
door('g_bstair', 'door', 'G', 'x', 7.5, -12, -6.5, ('gstair', 'hall'), 'a0', 1)
door('g_bpass', 'arch', 'G', 'x', 7.5, -3, 4, ('bpass', 'hall'), h=10.5)
door('g_bpass2', 'arch', 'G', 'x', -17.5, -3, 4, ('bpass', 'backhall'), h=10.5)
door('g_pantry', 'door', 'G', 'z', 14.5, -6, 0, ('pantry', 'kitchen'), 'a0', 1)
door('g_back', 'back', 'G', 'x', -51, -3, 3, ('backhall',), 'a0', 1)
door('g_kitchen', 'arch', 'G', 'x', 7.5, 24, 44, ('hall', 'kitchen'), h=10.5)
door('g_gardenroom', 'arch', 'G', 'x', -28.5, 18, 36, ('kitchen', 'gardenroom'), h=10.0)
door('g_ghall', 'door', 'G', 'z', 14.5, -36, -30, ('backhall', 'gardenroom'), 'a0', 1)
door('g_nook', 'arch', 'G', 'x', -28.5, 46, 68, ('kitchen', 'nook'), h=10.0)
door('g_nookgarden', 'arch', 'G', 'z', 39.5, -46, -34, ('gardenroom', 'nook'), h=10.0)
door('g_sunroom', 'slide', 'G', 'x', -51, 24, 36, ('gardenroom', 'sunroom'), 'a1', -1, h=10.0)
door('g_garage', 'door', 'G', 'z', 74, 10, 16, ('hall', 'garage'), 'a1', 1)
# ---- U
door('u_main', 'door', 'U', 'x', 17.5, -54, -48, ('uhall', 'mainbed'), 'a0', 1)
door('u_walkin', 'door', 'U', 'z', -29.5, 20, 26, ('mainbed', 'walkin'), 'a0', 1)
door('u_ensuite', 'door', 'U', 'z', -29.5, 38, 44, ('mainbed', 'ensuite'), 'a1', 1)
door('u_landing', 'open', 'U', 'x', 17.5, -2, 12, ('uhall', 'landing'), h=10.5, leaf=False)
door('u_teen', 'door', 'U', 'x', 17.5, 24, 30, ('uhall', 'teen'), 'a0', 1)
door('u_guest', 'door', 'U', 'x', 17.5, 56, 62, ('uhall', 'guest'), 'a0', 1)
door('u_kids', 'door', 'U', 'x', 7.5, -58, -52, ('kids', 'uhall'), 'a0', -1)
door('u_game', 'door', 'U', 'z', -11.5, -36, -30, ('game', 'uback'), 'a1', 1)
door('u_back', 'arch', 'U', 'x', 7.5, -10, -3, ('uback', 'uhall'), h=10.5)
door('u_bath', 'door', 'U', 'x', 7.5, -32, -26, ('bath', 'uhall'), 'a0', -1)
door('u_linen', 'door', 'U', 'x', 7.5, -18.5, -12.5, ('linen', 'uhall'), 'a1', -1)
door('u_office', 'door', 'U', 'x', 7.5, 4, 10, ('office', 'uhall'), 'a0', -1)
door('u_music', 'door', 'U', 'z', -1.5, -36, -30, ('uback', 'music'), 'a0', 1)
door('u_cinema', 'door', 'U', 'x', 7.5, 50, 56, ('cinema', 'uhall'), 'a0', -1)
door('u_gamebath', 'arch', 'U', 'z', -39.5, -30, -22, ('kids', 'game'), h=10.0)
# ---- A: the knee walls' crawl hatches (3 tall: lie down to get through)
door('a_eavesN', 'hatch', 'A', 'x', KNEE + 0.5, -4, 2, ('attic', 'eavesN'), h=3.0, leaf=False)
door('a_eavesS', 'hatch', 'A', 'x', -KNEE - 0.5, -2, 4, ('attic', 'eavesS'), h=3.0, leaf=False)

WINDOWS = []      # (axis, c0, c1, a0, a1, y0, y1, kind, lv, meant): the kit's frames and glass
def win(lv, side, a0, a1, kind='win', s=SILL, t=HEAD, meant=None):
    """a window in the outside wall `side` ('n' z +52, 's' z -52, 'w' x -75, 'e' x +75, or 'gn' / 'ge' the garage's,
    'sun' the sunroom's three glass sides); meant: a piece allowed in front of it (a window seat)"""
    b = LVY[lv]
    WINDOWS.append((side, float(a0), float(a1), b + s, b + t, kind, lv, meant))
for lv in ('G', 'U'):
    # (the main bedroom's front window 5 west upstairs: the king bed's headboard wants the wall between it and the next)
    for (a0, a1) in ((-66, -56) if lv == 'G' else (-71, -63), (-44, -34), (20, 30), (34, 40), (52, 62)): win(lv, 'n', a0, a1)
    for (a0, a1) in ((-66, -56), (-50, -42), (-22, -14) if lv == 'U' else (-12, -6), (52, 62)): win(lv, 's', a0, a1)
    for (a0, a1) in ((-44, -34), (-14, -6), (26, 36), (40, 46)): win(lv, 'w', a0, a1)
    for (a0, a1) in ((-44, -34), (-20, -10), (26, 36), (40, 46)) if lv == 'U' else ((-44, -34), (-20, -10), (26, 36), (40, 46)):
        if lv == 'G' and a0 > -6: continue                          # (the garage covers the east wall's front half on G)
        win(lv, 'e', a0, a1, meant=('windowseat' if (lv, a0) == ('U', -20) else None))
win('G', 'n', -12, -7, 'side', 1.0, 9.0); win('G', 'n', 7, 12, 'side', 1.0, 9.0)      # the front door's sidelights
win('U', 'n', -8, 8, 'win', 2.0, 10.0)                                                 # the foyer's tall window over the door
win('U', 'e', 10, 15, 'win', 2.0, 9.5, meant='windowseat')                             # the upper hall's end: the window seat
for (a0, a1) in ((-60, -54), (54, 60)): win('B', 'n', a0, a1, 'frost', 8.5, 11.5)        # the basement's high little windows
for (a0, a1) in ((-30, -20), (20, 30)): win('B', 's', a0, a1, 'frost', 8.5, 11.5)
for (a0, a1) in ((-22, -12), (12, 22)): win('A', 'w', a0, a1, 'win', 2.0, 8.0)           # the gable ends' attic windows
for (a0, a1) in ((-22, -12), (12, 22)): win('A', 'e', a0, a1, 'win', 2.0, 8.0)
win('G', 'gn', 82, 118, 'rollup', 0.0, 10.0)                                            # the garage's roll-up door
win('G', 'ge', 10, 20, 'win', 4.0, 9.0)

# ================================================================ the walls (rasterised from the rooms)
RES = 0.5
WALLS = []        # (axis, c0, c1, a0, a1, y0, holes, lv): for wall_base()
WALLRECTS = {}    # lv -> [(x0, z0, x1, z1, outside)]

def footprint(lv):
    """the level's building outlines (outside faces): the main block on every level, the garage and sunroom on G"""
    out = [(OX0, OZ0, OX1, OZ1)]
    if lv == 'G': out += [GARAGE, SUN]
    return out

def _cells(lv):
    fp = footprint(lv)
    xs = (min(r[0] for r in fp), max(r[2] for r in fp))
    zs = (min(r[1] for r in fp), max(r[3] for r in fp))
    nx, nz = int(round((xs[1] - xs[0]) / RES)), int(round((zs[1] - zs[0]) / RES))
    rooms = [r['r'] for r in ROOMS if r['lv'] == lv] + VOIDS.get(lv, [])
    # a closet drawn inside a bigger room (the foyer's coat closet, the stair's) keeps a 1-stud wall round it
    rings = []
    for c in ROOMS:
        if c['lv'] != lv or c['kind'] != 'closet': continue
        a = c['r']
        for o in ROOMS:
            if o is c or o['lv'] != lv: continue
            b = o['r']
            if b[0] <= a[0] and a[2] <= b[2] and b[1] <= a[1] and a[3] <= b[3]:
                rings.append((a, b))
    def ringed(x, z):
        for (a, b) in rings:
            if a[0] - 1 < x < a[2] + 1 and a[1] - 1 < z < a[3] + 1 and not (a[0] < x < a[2] and a[1] < z < a[3]) \
               and b[0] < x < b[2] and b[1] < z < b[3]:
                return True
        return False
    grid = {}
    for i in range(nx):
        x = xs[0] + (i + 0.5) * RES
        for j in range(nz):
            z = zs[0] + (j + 0.5) * RES
            if not any(r[0] < x < r[2] and r[1] < z < r[3] for r in fp): continue
            if ringed(x, z): grid[(i, j)] = True; continue
            if any(r[0] < x < r[2] and r[1] < z < r[3] for r in rooms): continue
            grid[(i, j)] = True
    return grid, xs[0], zs[0]

def _merge(grid, x0, z0):
    """wall cells into rectangles: runs along x per row, then rows with the same run stacked"""
    rows = {}
    for (i, j) in grid: rows.setdefault(j, []).append(i)
    runs = {}
    for j, iis in rows.items():
        iis.sort()
        s = p = iis[0]
        for i in iis[1:] + [None]:
            if i is not None and i == p + 1: p = i; continue
            runs.setdefault((s, p), []).append(j)
            if i is not None: s = p = i
    rects = []
    for (s, p), js in runs.items():
        js.sort()
        a = b = js[0]
        for j in js[1:] + [None]:
            if j is not None and j == b + 1: b = j; continue
            rects.append((x0 + s * RES, z0 + a * RES, x0 + (p + 1) * RES, z0 + (b + 1) * RES))
            if j is not None: a = b = j
    return rects

def _outside(lv, r):
    """is this wall run part of an outline's outer 2 studs?"""
    for f in footprint(lv):
        if (r[0] < f[0] + 2.01 or r[2] > f[2] - 2.01 or r[1] < f[1] + 2.01 or r[3] > f[3] - 2.01) and \
           f[0] - 0.01 <= r[0] and r[2] <= f[2] + 0.01 and f[1] - 0.01 <= r[1] and r[3] <= f[3] + 0.01:
            return True
    return False

def _win_rect(w):
    side, a0, a1, y0, y1, kind, lv, meant = w
    if side == 'n': return ('x', OZ1 - 2, OZ1, a0, a1)
    if side == 's': return ('x', OZ0, OZ0 + 2, a0, a1)
    if side == 'w': return ('z', OX0, OX0 + 2, a0, a1)
    if side == 'e': return ('z', OX1 - 2, OX1, a0, a1)
    if side == 'gn': return ('x', GARAGE[3] - 2, GARAGE[3], a0, a1)
    if side == 'ge': return ('z', GARAGE[2] - 2, GARAGE[2], a0, a1)
    return None

def build_walls():
    for lv in LEVELS:
        grid, x0, z0 = _cells(lv)
        rects = _merge(grid, x0, z0)
        WALLRECTS[lv] = []
        b = LVY[lv]
        if lv == 'A':
            # (the gable ends run along z under the roof's two slopes: cut into 2-stud pieces, each as high as the roof
            # over its outer edge, so no wall pokes through the slope)
            cut = []
            for r in rects:
                if (r[3] - r[1]) > (r[2] - r[0]) and (r[3] - r[1]) > 4:
                    z = r[1]
                    while z < r[3] - 1e-6:
                        z2 = min(r[3], z + 2.0); cut.append((r[0], z, r[2], z2)); z = z2
                else: cut.append(r)
            rects = cut
        for r in rects:
            out = _outside(lv, r)
            WALLRECTS[lv].append(r + (out,))
            w, d = r[2] - r[0], r[3] - r[1]
            axis = 'x' if w >= d else 'z'
            c0, c1, a0, a1 = (r[1], r[3], r[0], r[2]) if axis == 'x' else (r[0], r[2], r[1], r[3])
            holes = []
            for dd in DOORS:
                if dd['lv'] != lv or dd['axis'] != axis: continue
                if not (c0 - 0.01 <= dd['line'] <= c1 + 0.01): continue
                h0, h1 = max(a0, dd['a0']), min(a1, dd['a1'])
                if h1 - h0 > 0.01: holes.append((h0, h1, dd['y0'], dd['y1'], dd['kind']))
            for wi in WINDOWS:
                if wi[6] != lv: continue
                wr = _win_rect(wi)
                if not wr or wr[0] != axis or not (c0 - 0.01 <= (wr[1] + wr[2]) / 2 <= c1 + 0.01): continue
                h0, h1 = max(a0, wr[3]), min(a1, wr[4])
                if h1 - h0 > 0.01: holes.append((h0, h1, wi[3], wi[4], wi[5]))
            y0 = (GROUND if (out and lv == 'G') else b)
            y1 = b + CLEAR + (1.0 if lv != 'A' else 0.0)
            if lv == 'A': y1 = b + _roof_at(max(abs(r[1]), abs(r[3])), inner=True)
            if lv == 'G' and out and _in(r, GARAGE): y1 = 15.0
            if lv == 'G' and out and _in(r, SUN): y1 = 12.5
            under = _stair_under(r, b)
            if under is not None: y1 = min(y1, under)
            m = ('brick' if out else ('block' if lv == 'B' else ('boards' if lv == 'A' else 'plaster')))
            WALLS.append((axis, c0, c1, a0, a1, y0, holes, lv))
            wall(axis, c0, c1, a0, a1, y0, y1, holes, m)

def _stair_under(r, b):
    """the lowest underside of a stair's treads over a wall run (a closet's wall under the stair stops there)"""
    low = None
    for (sid, x0, x1, zb, d, yb, yt, run) in STAIRPLAN:
        if not (x0 < r[2] and x1 > r[0]): continue
        n = int(round(yt - yb))
        for k in range(1, n + 1):
            za, zb2 = sorted((zb + d * (k - 1) * run, zb + d * k * run))
            if za < r[3] and zb2 > r[1]:
                u = yb + k * (yt - yb) / n - 1.0
                if u > b + 0.5: low = u if low is None else min(low, u)
    return low

# the flights the walls must know about before they're built: (id, x0, x1, foot z, direction, y foot, y top, run)
STAIRPLAN = [('main', 6.0, 14.0, 46.0, -1, G0, U0, 1.6)]

def _in(r, f):
    return f[0] - 0.01 <= r[0] and r[2] <= f[2] + 0.01 and f[1] - 0.01 <= r[1] and r[3] <= f[3] + 0.01

def _roof_at(z, inner=False):
    """the gable's underside over the attic floor at z (its height above A0)"""
    return EAVE_UP + RIDGE_UP * (1 - abs(z) / OZ1)

# ================================================================ floors, ceilings, the roof
TILT = []        # turned slabs (the roof): (cx, cy, cz, rx, ry, rz, ux, uy, uz, sx, sy, sz, mat)
def floors():
    for lv in LEVELS:
        b = LVY[lv]
        for f in footprint(lv):
            fy = PATIO if (lv == 'G' and f == GARAGE) else b
            holes = [v for v in VOIDS.get(lv, [])]
            slab(f[0], f[1], f[2], f[3], fy - 1.0, fy, 'floor', holes=holes)
    # the basement's floor sits on the ground; the garage's and sunroom's roofs are flat
    slab(GARAGE[0], GARAGE[1], GARAGE[2], GARAGE[3], 15.0, 16.0, 'roof')
    slab(SUN[0], SUN[1], SUN[2], SUN[3], 12.5, 13.3, 'glassroof')
    # the gable: two slabs from the eaves (z +-52, A0 + 1) up to the ridge (z 0, A0 + 21), 1.2 thick, past the gable ends
    ln = math.hypot(OZ1, RIDGE_UP)
    for s in (1, -1):
        cz = s * OZ1 / 2
        cy = A0 + EAVE_UP + RIDGE_UP / 2 + 0.6
        ny, nz = OZ1 / ln, s * RIDGE_UP / ln               # the slab's normal (up and out)
        TILT.append((0.0, cy, cz, 1.0, 0.0, 0.0, 0.0, ny, nz, OX1 - OX0 + 4, 1.2, ln + 2.0, 'roof'))

# ================================================================ the stairs (treads with open undersides)
STAIRLIST = []    # dict(id, x0, x1, z_bottom, z_top, y_bottom, y_top, n, run, closet_under)
def flight(sid, x0, x1, zb, direction, yb, yt, run=1.6, under=None, solid_low=0.0):
    """a straight flight across x0..x1 from z zb (its foot, at yb) going `direction` in z up to yt; each tread 1 thick
    (a hit box), so the space under it stays open (a closet, or filled where it's low: solid_low)"""
    n = int(round((yt - yb) / 1.0))
    step = (yt - yb) / n
    for k in range(1, n + 1):
        za, zb2 = zb + direction * (k - 1) * run, zb + direction * k * run
        top = yb + k * step
        box(x0, top - 1.0, min(za, zb2), x1, top, max(za, zb2), 'step')
    zt = zb + direction * n * run
    if solid_low > 0:                               # (the low end: nothing open under a stair unless it's a closet)
        zl = zb + direction * solid_low
        box(x0, yb, min(zb, zl), x1, yb + solid_low / run * step, max(zb, zl), 'step')
    STAIRLIST.append(dict(id=sid, x0=x0, x1=x1, zb=zb, zt=zt, yb=yb, yt=yt, n=n, run=run, dir=direction, under=under))
    STAIRS.append((x0, min(zb, zt), x1, max(zb, zt), 'z', direction, n, yb))
    return zt

def stairs():
    # the main stair: up the foyer's east side, from the front (z 48) to the landing (z 27.2), the closet under it
    flight('main', 6.0, 14.0, 46.0, -1, G0, U0, run=1.6, under='understair', solid_low=4.0)
    # the basement stair: from the basement up to the ground floor's opening (its top at z 6, by the hall's door)
    flight('basement', -13.0, -6.0, -14.8, 1, B0, G0, run=1.6, solid_low=12.0)
    # the attic's pull-down ladder in the upper hall: steep, along x from x 28 up through the hatch at x 28..38
    n = 13
    for k in range(1, n + 1):
        xa, xb = -3.25 - k * 0.75, -3.25 - (k - 1) * 0.75
        box(xa, U0 + k - 0.4, 19.2, xb, U0 + k, 21.8, 'ladder')
    STAIRLIST.append(dict(id='ladder', x0=-13.0, x1=-3.25, zb=19.2, zt=21.8, yb=U0, yt=A0, n=n, run=0.75, dir=-1, under=None, axis='x'))
    # rails: the landing's edge over the foyer, the basement stair's opening
    box(-14.0, U0, 27.0, 6.0, U0 + 3.4, 27.5, 'rail')
    for (x0, z0, x1, z1) in ((-13.5, -15.5, -13.0, 6.0), (-6.0, -15.5, -5.5, 6.0), (-13.5, -15.5, -5.5, -15.0)):
        box(x0, G0, z0, x1, G0 + 3.4, z1, 'rail')
    box(-14.0, A0, 18.5, -2.5, A0 + 3.4, 19.0, 'rail'); box(-14.0, A0, 22.0, -2.5, A0 + 3.4, 22.5, 'rail')

# ================================================================ the laundry chute (U game room -> B chute landing)
CHUTE = (-30.0, -21.0, -27.0, -18.0)              # x0, z0, x1, z1: a shaft through G's utility closet
def chute():
    x0, z0, x1, z1 = CHUTE
    # the shaft's walls on G (the utility closet's corner), open at the U floor (a hatch) and into the B landing
    for (a, b, c, d) in ((x0 - 0.5, z0 - 0.5, x1 + 0.5, z0), (x0 - 0.5, z1, x1 + 0.5, z1 + 0.5), (x0 - 0.5, z0, x0, z1), (x1, z0, x1 + 0.5, z1)):
        box(a, G0, b, c, U0 - 1.0, d, 'block')
    VOIDS.setdefault('U', []).append(CHUTE)
    VOIDS.setdefault('G', []).append(CHUTE)

# ================================================================ the lot: the garden's pieces (blockout boxes)
OUTSIDE = []      # (id, name, x0, z0, x1, z1, height): for the plan and the reach check
POOL = (-100.0, -170.0, -50.0, -125.0)
WATER = []        # (x0, y0, z0, x1, y1, z1): the pool's water
def out(oid, name, r, h):
    OUTSIDE.append((oid, name) + tuple(float(v) for v in r) + (float(h),))
def lot():
    x0, z0, x1, z1 = LOT
    for (a, b, c, d) in ((x0 - 1, z0, x0, z1), (x1, z0, x1 + 1, z1), (x0, z0 - 1, x1, z0), (x0, z1, x1, z1 + 1)):
        box(a, GROUND, b, c, GROUND + 220, d, 'invis')
    slab(x0, z0, x1, z1, GROUND - 2, GROUND, 'lawn', holes=[(OX0, OZ0, OX1, OZ1), GARAGE[:2] + GARAGE[2:], SUN, POOL])
    # the pool: a basin 4.5 deep under the lawn, its coping a stud wide round it (the water's top 0.6 under the lawn)
    px0, pz0, px1, pz1 = POOL
    box(px0, GROUND - 6.5, pz0, px1, GROUND - 5.5, pz1, 'pooltile')
    for (a, b, c, d) in ((px0, pz0, px0 + 1, pz1), (px1 - 1, pz0, px1, pz1), (px0, pz0, px1, pz0 + 1), (px0, pz1 - 1, px1, pz1)):
        box(a, GROUND - 5.5, b, c, GROUND + 0.2, d, 'coping')
    WATER.append((px0 + 1, GROUND - 5.5, pz0 + 1, px1 - 1, GROUND - 0.6, pz1 - 1))
    out('pool', 'Pool', (-100, -170, -50, -125), -5)
    out('poolhouse', 'Pool House', (-122, -195, -96, -175), 11)
    out('treehouse', 'Treehouse', (70, -175, 90, -155), 20)
    out('shed', 'Shed', (118, -195, 142, -178), 10)
    out('doghouse', 'Doghouse', (100, -120, 108, -112), 4.5)
    out('trampoline', 'Trampoline', (-20, -150, 0, -130), 3)
    out('swings', 'Swing Set', (30, -140, 54, -130), 10.5)
    out('terrace', 'Terrace', (-75, -70, 15, -52), 0.5)
    out('drive', 'Driveway', (77, 52, 123, 120), 0.0)
    out('walk', 'Front Walk', (-4, 52, 4, 120), 0.0)
    out('hedgeW', 'Hedge', (-128, -60, -124, 60), 5)
    out('hedgeE', 'Hedge', (144, -60, 148, 40), 5)
    for (oid, name, a, b, c, d, h) in OUTSIDE:
        if oid in ('pool', 'drive', 'walk', 'terrace'): continue
        if oid == 'poolhouse':                       # (its three changing booths inside: hide spots with doors)
            for (p, q, r_, s) in ((a, b, c, b + 1), (a, d - 1, c, d), (a, b, a + 1, d)):
                box(p, GROUND, q, r_, GROUND + h, s, 'siding')
            box(a, GROUND + h, b, c, GROUND + h + 1, d, 'roof')
            continue
        if oid == 'treehouse':
            box(a, GROUND + 12, b, c, GROUND + 13, d, 'deck')
            continue
        box(a, GROUND, b, c, GROUND + h, d, 'furn_' + oid)

# ================================================================ lights (a ceiling fitting every ~32 studs of a lit room)
LIGHTS = []       # (room id, x, y, z, brightness, range, colour)
def lights():
    for r in ROOMS:
        if not r['light'] or r['kind'] in ('crawl', 'stair', 'closet'): continue
        x0, z0, x1, z1 = r['r']
        y = LVY[r['lv']] + (CLEAR - 0.6 if r['lv'] != 'A' else 9.0)
        if r['id'] == 'foyer': y = U0 + CLEAR - 0.6
        if r['id'] == 'garage': y = 14.2
        nx, nz = min(3, max(1, int(round((x1 - x0) / 32.0)))), min(3, max(1, int(round((z1 - z0) / 32.0))))   # (about one per 32 studs, at most 9)
        for i in range(nx):
            for j in range(nz):
                LIGHTS.append((r['id'], x0 + (x1 - x0) * (i + 0.5) / nx, y, z0 + (z1 - z0) * (j + 0.5) / nz, 0.9, 26.0, 'ffe6c8'))
    LIGHTS.append(('porch', 0.0, 11.2, 56.0, 0.8, 18.0, 'ffd9a8'))
    LIGHTS.append(('terrace', -30.0, 9.8, -54.0, 0.7, 24.0, 'ffd9a8'))

# ================================================================ spawns, hide spots
SPAWNS = []       # the lobby's: (x, y, z, face x, face z)
for (x, z) in ((-8, 36), (2, 22), (-8, 22), (0, 44)): SPAWNS.append((x, G0, z, 0, -1))
for x in (-66, -54, -42, -30, -18, 18, 30, 42, 54, 66): SPAWNS.append((x, G0, 12.5, 0, -1))
for x in (-6, 6): SPAWNS.append((x, G0, 12.5, 0, 1))
ROUND_HIDERS = [(x, G0, z) for (x, _y, z, *_r) in SPAWNS] + [
    (-50, U0, 12), (-10, U0, 12), (20, U0, 12), (50, U0, 12), (-50, U0, 30), (30, U0, 30), (60, U0, 30), (-55, U0, -20),
    (-20, U0, -35), (10, U0, -30), (50, U0, -20), (-40, B0, 30), (-20, B0, 20), (6, B0, 30), (40, B0, 0), (40, B0, -35),
    (-50, B0, -20), (0, A0, 0), (40, A0, -10), (-40, A0, 10)]
GUNMAN = (0.0, GROUND, 90.0, 0, -1)               # his intro's end: the front walk, facing the door

# (id, x0, y0, z0, x1, y1, z1, door id, pose, scale, front x, front z): the architecture's own hides (closets, eaves: the
# walk-in and the linen closet hide in their wardrobe and linen tower instead, hunt_house2_furnish); the
# pieces' insides (wardrobes, cabinets, drawers, fridges...) come with the vehicles session's hollow models
HIDES = [
    ('coats', -13.6, G0, 41.4, -8.4, G0 + 9.0, 49.6, 'g_coats', 'stand', 1.0, 1, 0),
    ('understair', 6.4, G0, 29.0, 13.6, G0 + 6.4, 34.0, 'g_under', 'stand', 1.0, -1, 0),
    ('utility', -30.6, G0, -16.0, -16.4, G0 + 9.0, -8.4, 'g_utility', 'stand', 1.0, 0, -1),
    ('pantry', 6.4, G0, -16.6, 13.6, G0 + 9.0, -8.0, 'g_pantry', 'stand', 1.0, 1, 0),
    ('eavesN', -40.0, A0, 40.0, 40.0, A0 + 3.4, 47.0, None, 'lie', 1.0, 0, -1),
    ('eavesS', -40.0, A0, -47.0, 40.0, A0 + 3.4, -40.0, None, 'lie', 1.0, 0, 1),
]

# ================================================================ build it
build_walls(); floors(); stairs(); chute(); lot(); lights()
# (the chute's voids go in after the floors were cut: cut them now)
for lv in ('G', 'U'):
    x0, z0, x1, z1 = CHUTE
    keep = []
    for b in list(SOLID):
        if b[6] == 'floor' and abs(b[4] - LVY[lv]) < 0.01 and b[0] < x1 and b[3] > x0 and b[2] < z1 and b[5] > z0:
            SOLID.remove(b)
            for (a, c, e, f) in subtract([(b[0], b[2], b[3], b[5])], CHUTE): keep.append((a, b[1], c, e, b[4], f, 'floor'))
    for k in keep: SOLID.append(k)

# ================================================================ the furniture (plan step 4: hunt_house2_furnish's auto-placer)
import hunt_house2_furnish as FU
FURNISHER = FU.furnish(sys.modules[__name__])
FURN, PIECES, FURN_MISSES = FU.FURN, FU.PIECES, FU.MISSES

# ================================================================ the decoys (3 Dec, the owner: "Make sure those props can be
# found on the map so it's not so obvious because I'm sure people can memorize maps!"): every prop-gun disguise also
# stands round the house as real decor, a random part of each pool every round (server/HuntDecoys)
DECOY_ROOMS = {
    # boxes in the garage, the attic and the basement; stools at the bar and the kitchen; bins in the kitchen, the bathrooms
    # and the garage; baskets in the laundry and the bedrooms; plants and lamps in the living spaces
    'garage': ['box', 'bin', 'box'], 'attic': ['box', 'box', 'basket', 'lamp'], 'storage': ['box', 'box'], 'workshop': ['box', 'bin', 'stool'],
    'bstore': ['box'], 'rec': ['stool', 'plant', 'lamp', 'box'], 'gym': ['bin', 'plant'], 'wine': ['box'], 'bhall': ['box', 'plant'],
    'kitchen': ['stool', 'bin', 'plant'], 'nook': ['plant', 'lamp', 'stool'], 'pantry': ['box', 'bin'], 'laundry': ['basket', 'bin', 'basket'],
    'foyer': ['plant', 'lamp'], 'living': ['plant', 'lamp', 'basket'], 'family': ['plant', 'lamp', 'box'], 'study': ['lamp', 'plant', 'bin'],
    'dining': ['plant', 'lamp'], 'hall': ['plant', 'lamp'], 'backhall': ['box', 'basket', 'plant'], 'gardenroom': ['plant', 'lamp', 'basket'],
    'sunroom': ['plant', 'basket'], 'wc': ['bin'], 'uhall': ['plant', 'lamp'], 'landing': ['plant'], 'mainbed': ['basket', 'lamp', 'plant'],
    'ensuite': ['bin', 'basket'], 'walkin': ['basket', 'box'], 'teen': ['basket', 'lamp', 'bin'], 'guest': ['basket', 'lamp'],
    'kids': ['basket', 'box', 'lamp'], 'game': ['stool', 'box', 'plant'], 'bath': ['bin', 'basket'], 'office': ['bin', 'lamp', 'plant', 'box'],
    'music': ['plant', 'lamp', 'stool'], 'cinema': ['plant', 'lamp', 'bin'],
}
def decoy_inputs():
    import hunt_decoys as DC
    furn = [(f[0], f[4], f[1], f[2], f[5], f[3]) for f in FU.FEET]
    avoid = [(x, y, z, 2.2) for (x, y, z, *_r) in SPAWNS] + [(x, y, z, 2.2) for (x, y, z) in ROUND_HIDERS]
    for h in HIDES: avoid.append(((h[1] + h[4]) / 2, h[2], (h[3] + h[6]) / 2, max(h[4] - h[1], h[6] - h[3]) / 2 + 1.0))
    # (the stairs' feet and tops: a body steps off there)
    for st in STAIRLIST:
        for (z, y) in ((st['zb'], st['yb']), (st['zt'], st['yt'])):
            avoid.append(((st['x0'] + st['x1']) / 2, y, z, 5.0))
    wins = []
    for w in WINDOWS:
        wr = _win_rect(w)
        if wr: wins.append((wr[0], wr[1], wr[2], wr[3], wr[4], w[3], w[4]))
    return DC, furn, avoid, wins
def decoys():
    DC, furn, avoid, wins = decoy_inputs()
    return DC.spots(ROOMS, LVY, SOLID, [d for d in DOORS if d['leaf']], wins, DECOY_ROOMS, furn, avoid, opens=OPENS)
def decoy_gate():
    DC, furn, avoid, wins = decoy_inputs()
    pool = decoys()
    lf = [d for d in DOORS if d['leaf']]
    return pool, DC.check(pool, SOLID, lf, wins, furn, avoid, OPENS), DC.seeds(pool, SOLID, lf, wins, furn, avoid, opens=OPENS)

# ================================================================ the gates
def floor_at(x, z, y, tol=1.2):
    best = None
    for b in SOLID:
        if b[6] in ('invis',): continue
        if b[0] - 1e-6 <= x <= b[3] + 1e-6 and b[2] - 1e-6 <= z <= b[5] + 1e-6 and -tol <= y - b[4] <= tol:
            best = b[4] if best is None else max(best, b[4])
    return best

def blocked_at(x, y, z, r=1.6, h0=0.45, h1=6.5, skip=()):
    for b in SOLID:
        if b[6] in skip: continue
        if b[0] < x + r and b[3] > x - r and b[2] < z + r and b[5] > z - r and b[1] < y + h1 and b[4] > y + h0:
            return b
    return None

def spawn_clear():
    bad = []
    pts = [('lobby', x, y, z) for (x, y, z, *_r) in SPAWNS] + [('survivor',) + p for p in ROUND_HIDERS] + [('gunman',) + GUNMAN[:3]]
    for (kind, x, y, z) in pts:
        f = floor_at(x, z, y, tol=1.6)
        hit = blocked_at(x, (f if f is not None else y), z)
        if f is None or hit: bad.append((kind, x, y, z, 'no floor' if f is None else hit[6]))
    return bad, len(pts)

def door_fit():
    """every opening sits in a wall run of its level and axis, spans rooms on both sides (one for an outside door), its
    leaf the opening minus 0.1, nothing solid in the opening itself"""
    bad = []
    for d in DOORS:
        lv, ax = d['lv'], d['axis']
        hosts = [w for w in WALLS if w[7] == lv and w[0] == ax and w[1] - 0.01 <= d['line'] <= w[2] + 0.01 and w[3] <= d['a0'] + 0.01 and d['a1'] - 0.01 <= w[4]]
        if not hosts: bad.append((d['id'], 'not in one wall run')); continue
        for rid in d['rooms']:
            if not any(r['id'] == rid for r in ROOMS): bad.append((d['id'], 'no room ' + rid))
        # the leaf: the opening less 0.1 (HuntBuild's leaf = w - 0.1), never wider than the opening
        if d['leaf'] and d['kind'] != 'slide' and not (5.0 <= d['a1'] - d['a0'] <= 8.5): bad.append((d['id'], 'odd width %.1f' % (d['a1'] - d['a0'])))
        # nothing solid inside the opening (from 0.1 over its floor to its head)
        w = hosts[0]
        for b in SOLID:
            if b[6] in ('floor', 'lawn', 'invis', 'roof'): continue
            if ax == 'x': inside = b[0] < d['a1'] - 0.05 and b[3] > d['a0'] + 0.05 and b[2] < w[2] - 0.05 and b[5] > w[1] + 0.05
            else: inside = b[2] < d['a1'] - 0.05 and b[5] > d['a0'] + 0.05 and b[0] < w[2] - 0.05 and b[3] > w[1] + 0.05
            if inside and b[1] < d['y1'] - 0.05 and b[4] > d['y0'] + 0.1: bad.append((d['id'], 'blocked by ' + b[6])); break
    return bad

def door_approach():
    """2.5 studs either side of every opening, floor to 7 up, clear of everything but walls and floors"""
    bad = []
    for d in DOORS:
        for s in (-1, 1):
            if d['kind'] in ('front', 'back') and s == (1 if d['line'] > 0 else -1): continue  # (outside: the porch's own)
            if d['axis'] == 'x': x0, x1, z0, z1 = d['a0'] + 0.3, d['a1'] - 0.3, *sorted((d['line'] + s * 1.2, d['line'] + s * 3.7))
            else: z0, z1, x0, x1 = d['a0'] + 0.3, d['a1'] - 0.3, *sorted((d['line'] + s * 1.2, d['line'] + s * 3.7))
            for b in SOLID:
                if b[6] in ('floor', 'lawn', 'invis', 'roof', 'brick', 'plaster', 'block', 'boards', 'step') or b[6].startswith('furn_terrace'): continue
                if b[0] < x1 and b[3] > x0 and b[2] < z1 and b[5] > z0 and b[1] < d['y0'] + 7 and b[4] > d['y0'] + 0.2:
                    bad.append((d['id'], s, b[6])); break
    return bad

def stair_fit():
    """every flight: headroom of at least 7.5 over each tread up to whatever is above it (a slab, a beam), the flight's
    foot and top each on a floor of its own level, and the space under it either a closet's or filled where it's under
    6.5 high (nothing open under a stair unless it's a closet)"""
    bad = []
    for s in STAIRLIST:
        if s.get('axis') == 'x': continue
        x0, x1 = s['x0'] + 0.5, s['x1'] - 0.5
        for k in range(1, s['n'] + 1):
            zc = s['zb'] + s['dir'] * (k - 0.5) * s['run']
            top = s['yb'] + k * (s['yt'] - s['yb']) / s['n']
            for b in SOLID:
                if b[6] in ('step', 'rail'): continue
                if b[0] < x1 and b[3] > x0 and b[2] <= zc <= b[5] and top + 0.05 < b[1] < top + 7.5:
                    bad.append((s['id'], k, 'headroom %.1f under %s' % (b[1] - top, b[6]))); break
        for (zz, yy, what) in ((s['zb'] - s['dir'] * 0.8, s['yb'], 'foot'), (s['zt'] + s['dir'] * 0.8, s['yt'], 'top')):
            if floor_at((s['x0'] + s['x1']) / 2, zz, yy, tol=0.3) is None: bad.append((s['id'], what + ': no floor'))
        if s['under'] is None:
            # open under it and low (under 6.5) where no filler stands: a trap for a body
            for k in range(1, s['n'] + 1):
                zc = s['zb'] + s['dir'] * (k - 0.5) * s['run']
                top = s['yb'] + k * (s['yt'] - s['yb']) / s['n']
                low = top - 1.0 - s['yb']
                if 0.3 < low < 6.5:
                    filled = any(b[6] == 'step' and b[1] <= s['yb'] + 0.01 and b[2] <= zc <= b[5] and b[0] <= x0 and b[3] >= x1 for b in SOLID)
                    if not filled: bad.append((s['id'], k, 'open under, %.1f high' % low)); break
    return bad

def hide_fit():
    """every architectural hide spot: on a floor, nothing solid inside its box but its own piece, room for a body in its
    pose (stand: 5.6 tall, 2.6 across; crouch 4.0; lie: 1.6 tall, 5.6 long)"""
    bad = []
    need = {'stand': (5.6, 2.6, 1.3), 'crouch': (4.0, 2.6, 1.6), 'curl': (2.6, 2.0, 2.0), 'lie': (1.6, 5.6, 2.4)}
    for h in HIDES:
        hid, x0, y0, z0, x1, y1, z1, did, pose = h[:9]
        own = ('furn_' + h[12]) if len(h) > 12 else None
        if pose != 'auto':
            H, L, W = need[pose]
            dims = sorted((x1 - x0, z1 - z0))
            if y1 - y0 < H or dims[1] < (L if pose == 'lie' else W) or dims[0] < (W if pose == 'lie' else min(W, 1.3)):
                bad.append((hid, 'too small for ' + pose)); continue
        if own is None and floor_at((x0 + x1) / 2, (z0 + z1) / 2, y0, tol=0.3) is None: bad.append((hid, 'no floor'))
        for b in SOLID:
            if b[6] in ('floor', 'lawn', 'invis') or b[6] == own: continue
            if b[0] < x1 - 0.05 and b[3] > x0 + 0.05 and b[2] < z1 - 0.05 and b[5] > z0 + 0.05 and b[1] < y1 - 0.05 and b[4] > y0 + 0.1:
                bad.append((hid, 'blocked by ' + b[6])); break
        if did and not any(d['id'] == did for d in DOORS): bad.append((hid, 'no door ' + did))
    return bad

def window_clear():
    """nothing solid in front of a window (2.5 studs in from its glass, its sill to its head) unless the window says it's
    meant (a window seat)"""
    bad = []
    for w in WINDOWS:
        wr = _win_rect(w)
        if not wr: continue
        ax, c0, c1, a0, a1 = wr
        y0, y1, meant = w[3], w[4], w[7]
        inward = -1 if (c0 + c1) / 2 > 0 else 1
        if w[0] in ('gn',): inward = -1
        if w[0] in ('ge',): inward = -1
        ci = (c0 if inward < 0 else c1)
        lo, hi = sorted((ci, ci + inward * 2.5))
        for b in SOLID:
            if b[6] in ('floor', 'lawn', 'invis', 'roof', 'glass', 'brick', 'plaster', 'block', 'boards', 'siding'): continue
            if meant and b[6] == 'furn_' + meant: continue
            if ax == 'x': hit = b[0] < a1 and b[3] > a0 and b[2] < hi and b[5] > lo
            else: hit = b[2] < a1 and b[5] > a0 and b[0] < hi and b[3] > lo
            if hit and b[1] < y1 and b[4] > y0: bad.append((w[0], a0, a1, w[6], b[6])); break
    return bad

def reach():
    """per level: 1-stud cells with a floor at the level and nothing from 0.6 to 5 up, flooded from the level's stair
    arrival; every room (crawl spaces with a 3-high hatch excepted) mostly reached"""
    import collections
    miss, info = [], []
    seeds = {'B': (-8, -19), 'G': (0, 30), 'U': (0, 20), 'A': (-1, 20)}
    for lv in LEVELS:
        y = LVY[lv]
        floor, occ = set(), set()
        for b in SOLID:
            x0, y0, z0, x1, y1, z1, m = b
            if m in ('invis',): continue
            if y - 1.6 <= y1 <= y + 0.05:
                for i in range(int(math.floor(x0)), int(math.ceil(x1))):
                    for j in range(int(math.floor(z0)), int(math.ceil(z1))):
                        if x0 <= i + 0.5 <= x1 and z0 <= j + 0.5 <= z1: floor.add((i, j))
            top = 3.0 if lv == 'A' else 5.0
            if y1 > y + 0.6 and y0 < y + top:
                for i in range(int(math.floor(x0 + 0.05)), int(math.ceil(x1 - 0.05))):
                    for j in range(int(math.floor(z0 + 0.05)), int(math.ceil(z1 - 0.05))): occ.add((i, j))
        free = floor - occ
        s = seeds[lv]
        seen = {s} if s in free else set()
        q = collections.deque(seen)
        while q:
            i, j = q.popleft()
            for (a, b_) in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if (a, b_) in free and (a, b_) not in seen: seen.add((a, b_)); q.append((a, b_))
        for r in ROOMS:
            if r['lv'] != lv: continue
            x0, z0, x1, z1 = (int(math.floor(v)) for v in r['r'])
            cells = [(i, j) for i in range(x0, x1) for j in range(z0, z1) if (i, j) in free]
            got = sum(1 for c in cells if c in seen)
            if r['kind'] in ('stair',): continue
            if not cells or got < 0.5 * len(cells): miss.append((lv, r['id'], got, len(cells)))
        info.append('%s: %d free cells, %d reached from the stair' % (lv, len(free), len(seen)))
    return miss, info

def room_sizes():
    """halls at least 8 wide; every room at least 6 by 6 (closets 5)"""
    bad = []
    for r in ROOMS:
        x0, z0, x1, z1 = r['r']
        w, d = x1 - x0, z1 - z0
        least = 5.0 if r['kind'] in ('closet', 'crawl') else 6.0
        if min(w, d) < least: bad.append((r['id'], w, d))
        if r['kind'] == 'hall' and min(w, d) < 8.0: bad.append((r['id'], 'hall under 8', w, d))
    return bad

def map_rule(exempt_floors=False):
    """(3 Dec, the owner: "Maps must have multiple rooms with props to hide in and multiple floors"; the Backrooms is the
    exception on floors) at least two levels with walkable rooms, and every room (not a stair, closet or crawl space) with
    at least one hide spot inside it: an architectural one (HIDES) or a hide piece's (HIDES from the pieces' data)"""
    bad = []
    lvls = sorted({r['lv'] for r in ROOMS if r['kind'] == 'room'})
    if len(lvls) < 2 and not exempt_floors: bad.append(('floors', len(lvls)))
    for r in ROOMS:
        if r['kind'] != 'room': continue
        x0, z0, x1, z1 = r['r']
        y = LVY[r['lv']]
        if not any(x0 - 0.5 <= (h[1] + h[4]) / 2 <= x1 + 0.5 and z0 - 0.5 <= (h[3] + h[6]) / 2 <= z1 + 0.5 and abs(h[2] - y) < 3 for h in HIDES):
            bad.append((r['id'], 'no hide spot'))
    return bad

def gates():
    out = {}
    sc, n = spawn_clear(); out['spawn_clear (%d spawns)' % n] = sc
    out['door_fit'] = door_fit()
    out['door_approach'] = door_approach()
    out['stair_fit'] = stair_fit()
    out['hide_fit'] = hide_fit()
    out['window_clear'] = window_clear()
    out['room_sizes'] = room_sizes()
    m, info = reach(); out['rooms_not_reached'] = m
    pool, dc, ds = decoy_gate()
    out['decoy_check (%d spots)' % len(pool)] = dc
    out['decoy_seeds (8 rounds)'] = ds
    out['map_rule (2+ floors, a hide in every room)'] = map_rule()
    out['furniture with no spot'] = list(FURN_MISSES)
    return out, info

# ================================================================ the plan (SVG per level)
def svg(lv, path):
    S = 3.0 if lv == 'G' else 4.0
    x0, z0, x1, z1 = LOT if lv == 'G' else (OX0 - 10, OZ0 - 10, OX1 + 10, OZ1 + 10)
    if lv == 'G': x0, z0, x1, z1 = -135, -205, 155, 125
    W, H = (x1 - x0) * S, (z1 - z0) * S
    def X(x): return (x - x0) * S
    def Z(z): return (z1 - z) * S                       # (north up: +z, the front, at the top)
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="Arial" font-size="11">' % (W, H + 30, W, H + 30),
         '<rect width="100%%" height="100%%" fill="#f4f1ea"/>',
         '<text x="8" y="%d" font-size="16" font-weight="bold">%s, %s (floor %+.0f)</text>' % (H + 22, TITLE, {'B': 'BASEMENT', 'G': 'GROUND', 'U': 'UPPER', 'A': 'ATTIC'}[lv], LVY[lv])]
    if lv == 'G':
        for (oid, name, a, b, c, d, h) in OUTSIDE:
            col = {'pool': '#9cc9e0', 'terrace': '#ddd2bd', 'drive': '#cfcac0', 'walk': '#cfcac0'}.get(oid, '#b9cf9c')
            o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="#7a8a6a"/>' % (X(a), Z(d), (c - a) * S, (d - b) * S, col))
            o.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#334">%s</text>' % (X((a + c) / 2), Z((b + d) / 2), name))
    for r in ROOMS:
        if r['lv'] != lv: continue
        a, b, c, d = r['r']
        col = {'closet': '#e9dcc4', 'stair': '#d9d9d9', 'crawl': '#d8cbb0'}.get(r['kind'], '#ffffff')
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (X(a), Z(d), (c - a) * S, (d - b) * S, col))
        o.append('<text x="%.1f" y="%.1f" text-anchor="middle" font-weight="bold" fill="#222">%s</text>' % (X((a + c) / 2), Z((b + d) / 2) - 2, r['name']))
        o.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#666" font-size="9">%dx%d</text>' % (X((a + c) / 2), Z((b + d) / 2) + 10, c - a, d - b))
    for v in VOIDS.get(lv, []):
        a, b, c, d = v
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="#888" stroke-dasharray="6,4"/>' % (X(a), Z(d), (c - a) * S, (d - b) * S))
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#aaa"/>' % (X(a), Z(d), X(c), Z(b)))
    for (a, b, c, d, outside) in WALLRECTS.get(lv, []):
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (X(a), Z(d), (c - a) * S, (d - b) * S, '#5b4a3a' if outside else '#8a7a6a'))
    for w in WINDOWS:
        if w[6] != lv: continue
        wr = _win_rect(w)
        if not wr: continue
        ax, c0, c1, a0, a1 = wr
        if ax == 'x': o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#8fd0f0"/>' % (X(a0), Z(c1), (a1 - a0) * S, (c1 - c0) * S))
        else: o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#8fd0f0"/>' % (X(c0), Z(a1), (c1 - c0) * S, (a1 - a0) * S))
    for d in DOORS:
        if d['lv'] != lv: continue
        col = '#e08a3a' if d['leaf'] else '#f4f1ea'
        if d['axis'] == 'x': o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (X(d['a0']), Z(d['line'] + 0.9), (d['a1'] - d['a0']) * S, 1.8 * S, col))
        else: o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (X(d['line'] - 0.9), Z(d['a1']), 1.8 * S, (d['a1'] - d['a0']) * S, col))
    for s in STAIRLIST:
        on = (s['yb'] == LVY[lv]) or (s['yt'] == LVY[lv])
        if not on: continue
        if s.get('axis') == 'x':
            o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="#2a6" stroke-width="2"/>' % (X(s['x0']), Z(s['zt']), (s['x1'] - s['x0']) * S, (s['zt'] - s['zb']) * S))
            continue
        za, zb = sorted((s['zb'], s['zt']))
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="#2a6" stroke-width="2"/>' % (X(s['x0']), Z(zb), (s['x1'] - s['x0']) * S, (zb - za) * S))
        for k in range(s['n'] + 1):
            z = s['zb'] + s['dir'] * k * s['run']
            o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#2a6" stroke-width="0.6"/>' % (X(s['x0']), Z(z), X(s['x1']), Z(z)))
        o.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#2a6" font-weight="bold">%s</text>' % (X((s['x0'] + s['x1']) / 2), Z((za + zb) / 2), 'UP' if s['yb'] == LVY[lv] else 'DOWN'))
    for h in HIDES:
        if abs(h[2] - LVY[lv]) > 0.01: continue
        o.append('<circle cx="%.1f" cy="%.1f" r="6" fill="#c33"/>' % (X((h[1] + h[4]) / 2), Z((h[3] + h[6]) / 2)))
    for (x, y, z, *_r) in SPAWNS:
        if abs(y - LVY[lv]) < 0.01: o.append('<circle cx="%.1f" cy="%.1f" r="4" fill="#36c"/>' % (X(x), Z(z)))
    o.append('<text x="%d" y="%d" text-anchor="end" fill="#444">red: hide spots, blue: lobby spawns, green: stairs, orange: doors, blue strips: windows</text>' % (W - 8, H + 22))
    o.append('</svg>')
    open(path, 'w', encoding='utf-8').write('\n'.join(o))

if __name__ == '__main__':
    res, info = gates()
    print('%s: %d rooms (%s), %d doors, %d windows, %d hit boxes, %d tilted, %d hide spots, %d lobby spawns' % (
        TITLE, len(ROOMS), ', '.join('%s %d' % (lv, sum(1 for r in ROOMS if r['lv'] == lv)) for lv in LEVELS), len(DOORS),
        len(WINDOWS), len(SOLID), len(TILT), len(HIDES), len(SPAWNS)))
    print('\n'.join(info))
    for k, v in res.items(): print('%s %d %s' % (k.upper(), len(v), v[:12]))
    for f in sys.argv[1:]:
        if f.startswith('--svg='):
            d = f.split('=', 1)[1]
            os.makedirs(d, exist_ok=True)
            for lv in LEVELS: svg(lv, os.path.join(d, 'house2_plan_%s.svg' % lv))
            print('plans in', d)
