# THE NEW HOUSE's hide pieces (3 Dec 2026; hunt-mode's plan, holdout/new-house-plan-03dec.md, section 5). The owner:
# "hiding INSIDE drawers, fridges, closets etc. You clip in and it hides you, but you can still be shot." Every piece is
# hollow with a REAL inside (the hide_fit gate test-places a body there), its doors / lids / drawers are templates drawn
# SHUT with their origin on the hinge (or the slide's start), and HIDE (dumped by dump_data) carries per piece:
#   size, hit           its footprint and hit boxes (hunt-mode marks them shoot-through while someone is inside)
#   parts               each moving part: template, at (its origin in the piece's frame), and either axis + open_deg
#                       (a hinge, swung as HuntProps swings the fridge's doors) or slide (axis) + travel (a drawer)
#   spots               each hide spot: pose (stand / crouch / curl / lie), scale (the upper bound; HuntHide fits the
#                       real one to the box), inside (x0, y0, z0, x1, y1, z1: clear of every solid), peek (the eye's
#                       point at the gap), door (the part that shuts it, if any)
# Fit numbers (hunt-mode, 3 Dec): an R15 at scale 1 is 2.2-2.4 x 5.3 x 1.2; fits pad 0.12, so ~0.15 clear each side.
# Frame (arenakit, like hunt_house_props3): x right, y up, the front +z; the floor y 0. Names never end in a digit.
import math
from mathutils import Matrix, Vector
import arenakit as K
from arenakit import Tr, Ry, Rx, Rz
from hunt_house_props import WHITE, OFFWHITE, DARK, STEEL, CHROME, KICK, CAB, CABDOOR, APPLIANCE
from hunt_house_props3 import B, cyl, cyl_x, cyl_z, rod, ball, loft, ring_xz, ring_xy, frame_xy, lathe, extrude_x, MODEL, WORKTOP

D = math.radians
WOOD, WOOD2, WOODD = 'a07d5c', '8c6b4d', '6e5440'               # a mid walnut, its darker grain, the darkest
TOPC, WICKER, WICKER2, PINEC, PINE2 = 'c9c2b4', 'b89a6e', '9c8058', 'c9a46e', 'b38f5c'
CLOTHES = ['8a8f96', 'b0a089', '6f7d74', 'c2b7a4', '7d6f66', '9aa3ab']
HIDE = {}

def _handle_bar(x, y0, y1, z, M, model=MODEL):
    """a bar pull: two posts and the bar, standing off a door's face at z"""
    for y in (y0, y1): rod(CHROME, (x, y, z), (x, y, z + 0.22), 0.05, M, segs=8, model=model)
    loft(CHROME, [ring_xz(0.12, 0.12, 0.04, y0 - 0.08, x, z + 0.24), ring_xz(0.12, 0.12, 0.04, y1 + 0.08, x, z + 0.24)], M, bev=0.01, model=model)

def _knob(x, y, z, M, model=MODEL):
    cyl_z(CHROME, z, z + 0.18, x, y, 0.06, M, segs=10, model=model)
    ball(CHROME, x, y, z + 0.22, 0.1, M, segs=10, rings=6, model=model)

def _panel_door(model, w, h, t, col, frame_col, handle_x, M=None, handle_y=None):
    """a panelled door drawn SHUT: its origin on the hinge (its bottom corner at the hinge side), the leaf along +x to w
    (a negative w runs along -x), up to h, t thick outward (+z); one raised panel framed in, a bar pull on the free edge"""
    M = M if M is not None else Matrix.Identity(4)
    a, b = (0.0, w) if w > 0 else (w, 0.0)
    B(col, a, 0.0, 0.0, b, h, t, M, bev=0.05, model=model)
    W, Hh = abs(w), h
    frame_xy(frame_col, W - 0.5, Hh - 0.5, 0.06, W - 0.85, Hh - 0.85, 0.05, t, t + 0.05, M, cx=(a + b) / 2, cy=h / 2, bev=0.0, model=model)
    hy = handle_y if handle_y is not None else h * 0.5
    _handle_bar(handle_x, hy - 0.45, hy + 0.45, t + 0.05, M, model=model)

# ================================================================ 1. the wardrobe (stand 0.85)
WARDROBE = {'size': (8, 8, 4), 'door_h': 6.95, 'door_w': 3.88}

def wardrobe(M):
    """a wardrobe 8 x 8 x 4, hollow: a white carcass (sides, crown, plinth, back), a hat shelf, the rail at the back with
    clothes hung on it, the front open for its two doors (templates); room to stand in front of the clothes"""
    hw, zf = 4.0, 2.0
    for sx in (-1, 1): B(WHITE, sx * hw - (0.3 if sx > 0 else 0), 0.0, -2.0, sx * hw + (0 if sx > 0 else 0.3), 7.55, 1.75, M, bev=0.06)   # the sides
    B(WHITE, -hw - 0.1, 7.55, -2.05, hw + 0.1, 8.0, 2.05, M, bev=0.1)                                     # the crown
    B(WHITE, -hw + 0.3, 0.0, -2.0, hw - 0.3, 0.55, 1.6, M, bev=0.04)                                      # the plinth and floor
    B(OFFWHITE, -hw + 0.3, 0.55, -2.0, hw - 0.3, 7.55, -1.78, M, bev=0.02)                                # the back
    B(WHITE, -hw + 0.3, 6.95, -1.78, hw - 0.3, 7.08, 1.0, M, bev=0.02)                                    # the hat shelf
    cyl_x(CHROME, -hw + 0.3, hw - 0.3, 6.55, -1.15, 0.07, M, segs=10)                                     # the rail
    for i in range(8):                                                                                     # clothes on hangers, at the back
        x = -3.2 + i * 0.9
        rod(CHROME, (x, 6.35, -1.15), (x, 6.62, -1.15), 0.025, M, segs=5)
        y0 = 3.6 + (i % 3) * 0.5
        extrude_x(CLOTHES[i % len(CLOTHES)], [(-1.6, y0), (-0.7, y0), (-0.65, 5.9), (-0.95, 6.35), (-1.35, 6.35), (-1.65, 5.9)], x - 0.38, x + 0.38, M, bev=0.1)
    B(KICK, -hw + 0.35, 0.0, 1.55, hw - 0.35, 0.5, 1.62, M, bev=0.02)                                     # the kick's face

def wardrobe_left(model='hx_wardrobeLeft', M=None):
    _panel_door(model, WARDROBE['door_w'], WARDROBE['door_h'], 0.22, WHITE, OFFWHITE, WARDROBE['door_w'] - 0.35, M, handle_y=3.9)
def wardrobe_right(model='hx_wardrobeRight', M=None):
    _panel_door(model, -WARDROBE['door_w'], WARDROBE['door_h'], 0.22, WHITE, OFFWHITE, -WARDROBE['door_w'] + 0.35, M, handle_y=3.9)

HIDE['wardrobe'] = {
    'size': (8, 8, 4), 'hit': [(-4, 0, -2, 4, 8, 2)],
    'parts': [{'template': 'hx_wardrobeLeft', 'at': (-3.96, 0.58, 1.76), 'axis': (0, 1, 0), 'open_deg': -100},
              {'template': 'hx_wardrobeRight', 'at': (3.96, 0.58, 1.76), 'axis': (0, 1, 0), 'open_deg': 100}],
    'spots': [{'pose': 'stand', 'scale': 0.85, 'inside': (-3.55, 0.6, -0.45, 3.55, 6.3, 1.7), 'peek': (0.0, 4.6, 1.98),
               'door': ['hx_wardrobeLeft', 'hx_wardrobeRight']}],
}

# ================================================================ 2. the base cabinets (curl 0.55): run, sink, corner, bar
BASE = {'width': 4.0, 'door_h': 2.55, 'door_w': 1.95, 'top': WORKTOP}

def _base(M, kind='run', body=CAB, top=TOPC):
    """a base unit 4 wide, 4 deep, its worktop at WORKTOP: a hollow carcass on a recessed kick, the worktop over it; the
    front open for its doors (templates). kind: run (two doors), sink (a bowl and a tap in the top: the inside lower),
    corner (one door and a blind panel; the inside runs on into the blind corner), bar (darker wood, a thick top)"""
    hw = 2.0
    for sx in (-1, 1): B(body, sx * hw - (0.15 if sx > 0 else 0), 0.3, -2.0, sx * hw + (0 if sx > 0 else 0.15), WORKTOP - 0.15, 1.8, M, bev=0.03)
    B(body, -hw + 0.15, 0.3, -2.0, hw - 0.15, 0.42, 1.8, M, bev=0.02)                                     # the floor
    B(body, -hw + 0.15, 0.42, -2.0, hw - 0.15, WORKTOP - 0.15, -1.85, M, bev=0.02)                        # the back
    B(KICK, -hw, 0.0, -2.0, hw, 0.3, 1.55, M, bev=0.02)                                                   # the kick, set back
    B(body, -hw + 0.15, WORKTOP - 0.3, 1.62, hw - 0.15, WORKTOP - 0.15, 1.8, M, bev=0.02)                 # the rail under the top
    tt = 0.3 if kind == 'bar' else 0.15
    if kind == 'sink':
        # the worktop with a bowl dropped in it and a tap behind (the bowl's underside 2.35 up: the hide is under it)
        B(top, -hw, WORKTOP - tt, -2.0, hw, WORKTOP, -1.0, M, bev=0.03)                                   # the top behind the bowl
        B(top, -hw, WORKTOP - tt, 1.3, hw, WORKTOP, 2.1, M, bev=0.03)                                     # in front of it
        for sx in (-1, 1): B(top, sx * 1.55 - 0.45, WORKTOP - tt, -1.0, sx * 1.55 + 0.45, WORKTOP, 1.3, M, bev=0.03)   # either side
        loft(STEEL, [ring_xz(2.2, 2.3, 0.35, WORKTOP - 0.05), ring_xz(2.2, 2.3, 0.35, WORKTOP + 0.02),
                     ring_xz(2.0, 2.1, 0.3, WORKTOP - 0.02), ring_xz(1.9, 2.0, 0.3, 2.45), ring_xz(2.2, 2.3, 0.35, 2.4)], M @ Tr(0, 0, 0.15), bev=0.0)   # the bowl
        cyl(DARK, 0.0, 2.46, 0.15, 0.14, 0.03, M, segs=12, bev=0.0)                                       # its drain
        rod(CHROME, (0.0, WORKTOP, -1.55), (0.0, WORKTOP + 1.1, -1.55), 0.07, M, segs=10)                 # the tap
        rod(CHROME, (0.0, WORKTOP + 1.1, -1.55), (0.0, WORKTOP + 1.15, -0.85), 0.06, M, segs=10)
        rod(CHROME, (0.0, WORKTOP + 1.15, -0.85), (0.0, WORKTOP + 0.85, -0.7), 0.05, M, segs=10)
    else:
        B(top, -hw, WORKTOP - tt, -2.0, hw, WORKTOP, 2.1, M, bev=0.03)                                    # the worktop
    if kind == 'corner':
        B(CABDOOR if body == CAB else WOOD2, 0.03, 0.45, 1.8, hw - 0.05, WORKTOP - 0.32, 1.95, M, bev=0.04)   # the blind panel (fixed)

def base_run(M): _base(M, 'run')
def base_sink(M): _base(M, 'sink')
def base_corner(M): _base(M, 'corner')
def base_bar(M): _base(M, 'bar', body=WOOD, top=WOODD)

def base_door_left(model='hx_baseDoorLeft', M=None):
    _panel_door(model, BASE['door_w'], BASE['door_h'], 0.16, CABDOOR, CAB, BASE['door_w'] - 0.28, M, handle_y=BASE['door_h'] - 0.55)
def base_door_right(model='hx_baseDoorRight', M=None):
    _panel_door(model, -BASE['door_w'], BASE['door_h'], 0.16, CABDOOR, CAB, -BASE['door_w'] + 0.28, M, handle_y=BASE['door_h'] - 0.55)
def bar_door_left(model='hx_barDoorLeft', M=None):
    _panel_door(model, BASE['door_w'], BASE['door_h'], 0.16, WOOD, WOOD2, BASE['door_w'] - 0.28, M, handle_y=BASE['door_h'] - 0.55)
def bar_door_right(model='hx_barDoorRight', M=None):
    _panel_door(model, -BASE['door_w'], BASE['door_h'], 0.16, WOOD, WOOD2, -BASE['door_w'] + 0.28, M, handle_y=BASE['door_h'] - 0.55)

def _base_entry(left, right, inside, peek, corner=False):
    parts = [{'template': left, 'at': (-1.98, 0.45, 1.8), 'axis': (0, 1, 0), 'open_deg': -100}]
    if not corner: parts.append({'template': right, 'at': (1.98, 0.45, 1.8), 'axis': (0, 1, 0), 'open_deg': 100})
    return {'size': (4, WORKTOP, 4), 'hit': [(-2, 0, -2, 2, WORKTOP, 2.1)], 'parts': parts,
            'spots': [{'pose': 'curl', 'scale': 0.55, 'inside': inside, 'peek': peek, 'door': [p['template'] for p in parts]}]}

HIDE['baseRun'] = _base_entry('hx_baseDoorLeft', 'hx_baseDoorRight', (-1.83, 0.44, -1.83, 1.83, 2.88, 1.78), (0.0, 2.2, 1.8))
HIDE['baseSink'] = _base_entry('hx_baseDoorLeft', 'hx_baseDoorRight', (-1.83, 0.44, -1.83, 1.83, 2.3, 1.78), (0.0, 1.9, 1.8))
HIDE['baseCorner'] = _base_entry('hx_baseDoorLeft', None, (-1.83, 0.44, -1.83, 1.83, 2.88, 1.78), (-0.1, 2.2, 1.8), corner=True)
HIDE['baseBar'] = _base_entry('hx_barDoorLeft', 'hx_barDoorRight', (-1.83, 0.44, -1.83, 1.83, 2.73, 1.78), (0.0, 2.1, 1.8))

# ================================================================ 3. the dresser (lie 0.55 in its two big drawers)
DRESSER = {'size': (7.6, 4.4, 2.8), 'drawer_w': 3.6, 'drawer_h': 1.75, 'travel': 2.2}

def dresser(M):
    """a walnut dresser 7.6 x 4.4 x 2.8: a carcass on short feet, two rows of three small drawers (shut fronts), and the
    two big bottom drawers' bays (the drawers are templates): each bay a clear box behind its front"""
    hw, hd = 3.8, 1.4
    for sx in (-1, 1): B(WOOD, sx * hw - (0.2 if sx > 0 else 0), 0.3, -hd, sx * hw + (0 if sx > 0 else 0.2), 4.2, hd, M, bev=0.05)
    B(WOOD, -hw - 0.08, 4.2, -hd - 0.06, hw + 0.08, 4.4, hd + 0.08, M, bev=0.07)                             # the top
    B(WOOD, -hw + 0.2, 0.3, -hd, hw - 0.2, 0.42, hd, M, bev=0.02)                                          # the floor
    B(WOOD2, -hw + 0.2, 0.42, -hd, hw - 0.2, 4.2, -hd + 0.15, M, bev=0.02)                                 # the back
    B(WOOD, -0.06, 0.42, -hd + 0.15, 0.06, 2.3, hd, M, bev=0.02)                                           # the divider between the bays
    B(WOOD, -hw + 0.2, 2.18, -hd + 0.15, hw - 0.2, 2.3, hd, M, bev=0.02)                                   # the deck over the bays
    for sx in (-1, 1):
        for sz in (-1, 1): cyl(WOODD, sx * (hw - 0.35), 0.0, sz * (hd - 0.3), 0.18, 0.32, M, segs=10, r2=0.14, bev=0.02)   # the feet
    for row, y0 in enumerate((2.35, 3.28)):                                                                 # the small drawers' fronts
        for k in range(3):
            x0 = -hw + 0.25 + k * 2.43
            B(WOOD2, x0, y0, hd - 0.02, x0 + 2.35, y0 + 0.85, hd + 0.12, M, bev=0.05)
            _knob(x0 + 1.175, y0 + 0.43, hd + 0.12, M)
    B(WOOD, -hw + 0.2, 2.3, -hd + 0.15, hw - 0.2, 4.2, hd - 0.04, M, bev=0.02)                              # (the small drawers: solid)

def dresser_drawer(model='hx_dresserDrawerLow', M=None):
    """a big drawer drawn SHUT: its origin at the bottom middle of its front's back face (the dresser's front plane),
    the box running back along -z; it slides out along +z"""
    M = M if M is not None else Matrix.Identity(4)
    w, h = DRESSER['drawer_w'], DRESSER['drawer_h']
    B(WOOD2, -w / 2, 0.0, 0.0, w / 2, h, 0.14, M, bev=0.05, model=model)                                   # the front
    frame_xy(WOOD, w - 0.4, h - 0.4, 0.05, w - 0.7, h - 0.7, 0.04, 0.14, 0.18, M, cy=h / 2, bev=0.0, model=model)
    rod(CHROME, (-0.6, h * 0.55, 0.18), (0.6, h * 0.55, 0.18), 0.05, M, segs=8, model=model)                # a long pull
    for x in (-0.6, 0.6): rod(CHROME, (x, h * 0.55, 0.14), (x, h * 0.55, 0.2), 0.04, M, segs=6, model=model)
    iw, d = w - 0.28, 2.45                                                                                 # the box behind it
    for sx in (-1, 1): B(WOOD, sx * iw / 2 - (0.08 if sx > 0 else 0), 0.08, -d, sx * iw / 2 + (0 if sx > 0 else 0.08), h - 0.12, 0.0, M, bev=0.02, model=model)
    B(WOOD, -iw / 2, 0.08, -d, iw / 2, h - 0.12, -d + 0.08, M, bev=0.02, model=model)
    B(WOOD, -iw / 2, 0.02, -d, iw / 2, 0.1, 0.0, M, bev=0.01, model=model)

HIDE['dresser'] = {
    'size': (7.6, 4.4, 2.8), 'hit': [(-3.8, 0, -1.4, 3.8, 4.4, 1.4)],
    'parts': [{'template': 'hx_dresserDrawerLow', 'at': (-1.86, 0.44, 1.4), 'slide': (0, 0, 1), 'travel': DRESSER['travel']},
              {'template': 'hx_dresserDrawerLow', 'at': (1.86, 0.44, 1.4), 'slide': (0, 0, 1), 'travel': DRESSER['travel']}],
    'spots': [{'pose': 'lie', 'scale': 0.55, 'inside': (-3.47, 0.56, -1.0, -0.25, 1.98, 1.35), 'peek': (-1.86, 2.2, 1.42), 'door': ['hx_dresserDrawerLow#1']},
              {'pose': 'lie', 'scale': 0.55, 'inside': (0.25, 0.56, -1.0, 3.47, 1.98, 1.35), 'peek': (1.86, 2.2, 1.42), 'door': ['hx_dresserDrawerLow#2']}],
}

# ================================================================ 4. the linen tower (crouch)
def linen(M):
    """the ensuite's linen tower 3.2 x 7.6 x 2.4: a white carcass, towels folded on two shelves up top, the bottom clear
    (a crouching hider), one tall door (template)"""
    hw, hd = 1.6, 1.2
    for sx in (-1, 1): B(WHITE, sx * hw - (0.18 if sx > 0 else 0), 0.0, -hd, sx * hw + (0 if sx > 0 else 0.18), 7.4, 1.0, M, bev=0.05)
    B(WHITE, -hw - 0.06, 7.4, -hd - 0.05, hw + 0.06, 7.6, hd + 0.05, M, bev=0.07)
    B(WHITE, -hw + 0.18, 0.0, -hd, hw - 0.18, 0.42, 0.85, M, bev=0.03)
    B(OFFWHITE, -hw + 0.18, 0.42, -hd, hw - 0.18, 7.4, -hd + 0.12, M, bev=0.02)
    B(KICK, -hw + 0.2, 0.0, 0.82, hw - 0.2, 0.38, 0.88, M, bev=0.02)
    towels = ['d8d2c6', '9fb4bf', 'c9b8a3']
    for s, y in enumerate((5.25, 6.35)):
        B(WHITE, -hw + 0.18, y - 0.1, -hd + 0.12, hw - 0.18, y, 0.9, M, bev=0.02)                             # a shelf
        for k in range(2):
            for j in range(3):
                x0 = -1.25 + k * 1.3
                B(towels[(s + k + j) % 3], x0, y + j * 0.24, -0.9, x0 + 1.15, y + j * 0.24 + 0.22, 0.6, M, bev=0.07, soft=True)

def linen_door(model='hx_linenDoor', M=None):
    _panel_door(model, 3.08, 6.95, 0.2, WHITE, OFFWHITE, 3.08 - 0.32, M, handle_y=3.6)

HIDE['linen'] = {
    'size': (3.2, 7.6, 2.4), 'hit': [(-1.6, 0, -1.2, 1.6, 7.6, 1.2)],
    'parts': [{'template': 'hx_linenDoor', 'at': (-1.56, 0.42, 1.0), 'axis': (0, 1, 0), 'open_deg': -100}],
    'spots': [{'pose': 'crouch', 'scale': 0.75, 'inside': (-1.38, 0.44, -1.04, 1.38, 5.1, 0.95), 'peek': (1.45, 3.9, 1.02), 'door': ['hx_linenDoor']}],
}

# ================================================================ 5. chests with lids: hamper, trunk, window-seat bench, wicker chest, crate
def _lidded(name, w, h, d, body_fn, lid_template, lid_fn, pose, scale, inside, peek):
    HIDE[name] = {'size': (w, h, d), 'hit': [(-w / 2, 0, -d / 2, w / 2, h, d / 2)],
                  'parts': [{'template': lid_template, 'at': (0.0, h - 0.0, -d / 2), 'axis': (1, 0, 0), 'open_deg': -100}],
                  'spots': [{'pose': pose, 'scale': scale, 'inside': inside, 'peek': peek, 'door': [lid_template]}]}

def hamper(M):
    """a laundry hamper 2.4 x 3.2 x 1.8: a woven-look tub (vertical ribs round a tapered body), hollow"""
    loft(WICKER, [ring_xz(2.2, 1.6, 0.3, 0.0), ring_xz(2.4, 1.8, 0.35, 3.0), ring_xz(2.16, 1.56, 0.25, 3.0), ring_xz(1.96, 1.36, 0.22, 0.12)], M, bev=0.02)
    for k in range(9):
        x = -1.0 + k * 0.25
        for sz in (-1, 1): B(WICKER2, x - 0.04, 0.15, sz * 0.86 - 0.03, x + 0.04, 2.85, sz * 0.86 + 0.03, M, bev=0.0)
    for y in (0.6, 1.5, 2.4): B(WICKER2, -1.17, y, -0.87, 1.17, y + 0.12, 0.87, M, bev=0.02)              # woven bands
def hamper_lid(model='hx_hamperLid', M=None):
    M = M if M is not None else Matrix.Identity(4)
    loft(WICKER, [ring_xz(2.5, 1.9, 0.38, 0.0, 0, 0.9), ring_xz(2.5, 1.9, 0.38, 0.12, 0, 0.9), ring_xz(2.3, 1.7, 0.3, 0.24, 0, 0.9)], M, bev=0.0, model=model)
    ball(WICKER2, 0.0, 0.32, 0.9, 0.14, M, model=model)
_lidded('hamper', 2.4, 3.0, 1.8, hamper, 'hx_hamperLid', hamper_lid, 'curl', 0.55, (-0.95, 0.15, -0.62, 0.95, 2.88, 0.62), (0.0, 3.05, 0.85))

def trunk(M):
    """an attic trunk 5 x 2.2 x 2.6: a dark wood box with steel corner straps and a clasp, hollow"""
    loft(WOODD, [ring_xz(5.0, 2.6, 0.12, 0.0), ring_xz(5.0, 2.6, 0.12, 2.2), ring_xz(4.7, 2.3, 0.08, 2.2), ring_xz(4.7, 2.3, 0.08, 0.15)], M, bev=0.02)
    for sx in (-1, 1):
        B(STEEL, sx * 2.5 - 0.06, 0.0, -1.33, sx * 2.5 + 0.06, 2.2, 1.33, M, bev=0.02)                         # the end straps
        B(STEEL, sx * 1.4 - 0.18, 0.0, 1.29, sx * 1.4 + 0.18, 2.2, 1.34, M, bev=0.02)                         # the front straps
    B(STEEL, -0.22, 1.7, 1.31, 0.22, 2.2, 1.38, M, bev=0.03)                                                  # the clasp
def trunk_lid(model='hx_trunkLid', M=None):
    M = M if M is not None else Matrix.Identity(4)
    arch = [ring_xz(5.0, 2.6, 0.12, 0.0, 0, 1.3), ring_xz(5.0, 2.5, 0.15, 0.35, 0, 1.3), ring_xz(5.0, 2.0, 0.4, 0.62, 0, 1.3), ring_xz(5.0, 1.1, 0.4, 0.78, 0, 1.3)]
    loft(WOODD, arch, M, bev=0.0, model=model)
    for sx in (-1, 1): B(STEEL, sx * 1.4 - 0.18, 0.0, 2.58, sx * 1.4 + 0.18, 0.4, 2.64, M, bev=0.02, model=model)
_lidded('trunk', 5.0, 2.2, 2.6, trunk, 'hx_trunkLid', trunk_lid, 'curl', 0.6, (-2.2, 0.17, -1.1, 2.2, 2.15, 1.1), (0.0, 2.25, 1.32))

def bench(M):
    """a window-seat storage bench 6 x 1.6 x 2.2 (the seat is the lid): a white panelled box, hollow"""
    loft(WHITE, [ring_xz(6.0, 2.2, 0.1, 0.0), ring_xz(6.0, 2.2, 0.1, 1.6), ring_xz(5.7, 1.9, 0.06, 1.6), ring_xz(5.7, 1.9, 0.06, 0.14)], M, bev=0.02)
    for k in range(3):
        cx = -2.0 + k * 2.0
        frame_xy(OFFWHITE, 1.7, 1.05, 0.05, 1.35, 0.7, 0.04, 1.1, 1.14, M, cx=cx, cy=0.8, bev=0.0)
def bench_lid(model='hx_benchLid', M=None):
    M = M if M is not None else Matrix.Identity(4)
    B(WHITE, -3.05, 0.0, 0.0, 3.05, 0.14, 2.25, M, bev=0.05, model=model)                                    # the board
    loft('7d8fa3', [ring_xz(5.8, 2.0, 0.3, 0.14, 0, 1.12), ring_xz(5.9, 2.1, 0.35, 0.3, 0, 1.12), ring_xz(5.7, 1.9, 0.3, 0.46, 0, 1.12)], M, bev=0.0, model=model)   # the cushion
_lidded('bench', 6.0, 1.6, 2.2, bench, 'hx_benchLid', bench_lid, 'lie', 0.55, (-2.82, 0.15, -0.92, 2.82, 1.58, 0.92), (0.0, 1.66, 1.1))

def wicker(M):
    """the sunroom's wicker chest 4.6 x 2.2 x 2.2, hollow: a woven-look box"""
    loft(WICKER, [ring_xz(4.6, 2.2, 0.2, 0.0), ring_xz(4.6, 2.2, 0.2, 2.1), ring_xz(4.3, 1.9, 0.14, 2.1), ring_xz(4.3, 1.9, 0.14, 0.14)], M, bev=0.02)
    for y in (0.5, 1.05, 1.6): B(WICKER2, -2.32, y, -1.12, 2.32, y + 0.14, 1.12, M, bev=0.03)
    for k in range(7): B(WICKER2, -1.95 + k * 0.65 - 0.05, 0.1, 1.08, -1.95 + k * 0.65 + 0.05, 2.0, 1.13, M, bev=0.0)
def wicker_lid(model='hx_wickerLid', M=None):
    M = M if M is not None else Matrix.Identity(4)
    loft(WICKER, [ring_xz(4.7, 2.3, 0.22, 0.0, 0, 1.15), ring_xz(4.7, 2.3, 0.22, 0.16, 0, 1.15), ring_xz(4.5, 2.1, 0.16, 0.3, 0, 1.15)], M, bev=0.0, model=model)
    for k in range(5): B(WICKER2, -1.8 + k * 0.9 - 0.05, 0.3, 0.2, -1.8 + k * 0.9 + 0.05, 0.33, 2.1, M, bev=0.0, model=model)
_lidded('wicker', 4.6, 2.1, 2.2, wicker, 'hx_wickerLid', wicker_lid, 'curl', 0.6, (-2.0, 0.16, -0.9, 2.0, 2.05, 0.9), (0.0, 2.15, 1.12))

def crate(M):
    """the storage room's big crate 4.5 x 4 x 4: pine slats on corner posts, hollow (the room to curl up in)"""
    for sx in (-1, 1):
        for sz in (-1, 1): B(PINE2, sx * 2.25 - (0.35 if sx > 0 else 0), 0.0, sz * 2.0 - (0.35 if sz > 0 else 0), sx * 2.25 + (0 if sx > 0 else 0.35), 3.9, sz * 2.0 + (0 if sz > 0 else 0.35), M, bev=0.04)
    for y0 in (0.15, 1.35, 2.55):
        for sz in (-1, 1): B(PINEC, -1.9, y0, sz * 2.0 - (0.12 if sz > 0 else 0), 1.9, y0 + 1.05, sz * 2.0 + (0 if sz > 0 else 0.12), M, bev=0.03)
        for sx in (-1, 1): B(PINEC, sx * 2.25 - (0.12 if sx > 0 else 0), y0, -1.65, sx * 2.25 + (0 if sx > 0 else 0.12), y0 + 1.05, 1.65, M, bev=0.03)
    B(PINEC, -1.9, 0.0, -1.65, 1.9, 0.14, 1.65, M, bev=0.02)
def crate_lid(model='hx_crateLid', M=None):
    M = M if M is not None else Matrix.Identity(4)
    for k in range(4): B(PINEC, -2.25, 0.0, 0.05 + k * 1.0, 2.25, 0.16, 0.95 + k * 1.0, M, bev=0.03, model=model)
    for sx in (-1, 1): B(PINE2, sx * 1.7 - 0.2, 0.16, 0.1, sx * 1.7 + 0.2, 0.3, 3.9, M, bev=0.03, model=model)
_lidded('crate', 4.5, 3.9, 4.0, crate, 'hx_crateLid', crate_lid, 'curl', 0.6, (-1.85, 0.16, -1.6, 1.85, 3.85, 1.6), (0.0, 3.0, 2.02))
HIDE['crate']['spots'][0]['peek'] = (0.0, 2.45, 2.02)                       # (the crack between two slats)

def dishwasher(M):
    """a dishwasher 3 x WORKTOP x 4 under the counter, hollow (its racks out: a lying hider): a steel shell, a dark tub
    inside, the worktop over it; the door is a template hinged at its foot"""
    for sx in (-1, 1): B(APPLIANCE, sx * 1.5 - (0.1 if sx > 0 else 0), 0.3, -2.0, sx * 1.5 + (0 if sx > 0 else 0.1), WORKTOP - 0.15, 1.8, M, bev=0.03)
    B(APPLIANCE, -1.4, 0.3, -2.0, 1.4, 0.45, 1.8, M, bev=0.02)
    B(APPLIANCE, -1.4, 0.45, -2.0, 1.4, WORKTOP - 0.15, -1.88, M, bev=0.02)
    B(APPLIANCE, -1.4, WORKTOP - 0.3, -2.0, 1.4, WORKTOP - 0.15, 1.8, M, bev=0.02)
    for sx in (-1, 1): B('b8bec4', sx * 1.4 - (0.03 if sx > 0 else 0), 0.45, -1.88, sx * 1.4 + (0 if sx > 0 else 0.03), WORKTOP - 0.3, 1.75, M, bev=0.0)   # the steel tub's walls
    B(KICK, -1.5, 0.0, -2.0, 1.5, 0.3, 1.55, M, bev=0.02)
    B(TOPC, -1.5, WORKTOP - 0.15, -2.0, 1.5, WORKTOP, 2.1, M, bev=0.03)
def dishwasher_door(model='hx_dishDoor', M=None):
    """the door drawn SHUT: its origin on the hinge line at its foot (the middle), the leaf up along +y; it falls open
    forward about x"""
    M = M if M is not None else Matrix.Identity(4)
    B(STEEL, -1.48, 0.0, 0.0, 1.48, WORKTOP - 0.62, 0.18, M, bev=0.05, model=model)
    B(DARK, -1.3, WORKTOP - 0.95, 0.18, 1.3, WORKTOP - 0.7, 0.22, M, bev=0.03, model=model)                   # the control strip
    rod(CHROME, (-1.0, WORKTOP - 1.15, 0.24), (1.0, WORKTOP - 1.15, 0.24), 0.05, M, segs=8, model=model)        # the handle
    for x in (-1.0, 1.0): rod(CHROME, (x, WORKTOP - 1.15, 0.17), (x, WORKTOP - 1.15, 0.26), 0.04, M, segs=6, model=model)
HIDE['dishwasher'] = {
    'size': (3, WORKTOP, 4), 'hit': [(-1.5, 0, -2, 1.5, WORKTOP, 2.1)],
    'parts': [{'template': 'hx_dishDoor', 'at': (0.0, 0.45, 1.8), 'axis': (1, 0, 0), 'open_deg': 85}],
    'spots': [{'pose': 'lie', 'scale': 0.55, 'inside': (-1.35, 0.47, -1.85, 1.35, 2.88, 1.75), 'peek': (0.0, 2.6, 1.98), 'door': ['hx_dishDoor']}],
}

# ================================================================ the tables hunt-mode reads
DRAW_HIDE = {'wardrobeHide': wardrobe, 'baseRun': base_run, 'baseSink': base_sink, 'baseCorner': base_corner, 'baseBar': base_bar,
             'dresserHide': dresser, 'linenTower': linen, 'hamper': hamper, 'trunk': trunk, 'windowBench': bench,
             'wickerChest': wicker, 'storageCrate': crate, 'dishwasher': dishwasher}
HIDE_KEYS = {'wardrobeHide': 'wardrobe', 'baseRun': 'baseRun', 'baseSink': 'baseSink', 'baseCorner': 'baseCorner', 'baseBar': 'baseBar',
             'dresserHide': 'dresser', 'linenTower': 'linen', 'hamper': 'hamper', 'trunk': 'trunk', 'windowBench': 'bench',
             'wickerChest': 'wicker', 'storageCrate': 'crate', 'dishwasher': 'dishwasher'}
TEMPLATES_HIDE = ('hx_wardrobeLeft', 'hx_wardrobeRight', 'hx_baseDoorLeft', 'hx_baseDoorRight', 'hx_barDoorLeft', 'hx_barDoorRight',
                  'hx_dresserDrawerLow', 'hx_linenDoor', 'hx_hamperLid', 'hx_trunkLid', 'hx_benchLid', 'hx_wickerLid', 'hx_crateLid', 'hx_dishDoor')
assert not any(n[-1].isdigit() for n in TEMPLATES_HIDE + tuple(DRAW_HIDE)), 'a name ends in a digit'

def templates_hide():
    """every moving part, SHUT, at its own origin (its hinge or slide start)"""
    wardrobe_left(); wardrobe_right(); base_door_left(); base_door_right(); bar_door_left(); bar_door_right()
    dresser_drawer(); linen_door(); hamper_lid(); trunk_lid(); bench_lid(); wicker_lid(); crate_lid(); dishwasher_door()

def _fits(inside):
    """the body scale each pose would get in this box with hunt-mode's fit numbers (R15 2.4 x 5.3 x 1.2 at scale 1,
    0.15 clear each side): 'upright' (stand / crouch / curl) and 'lie' (on the back along the longest horizontal side)"""
    x0, y0, z0, x1, y1, z1 = inside
    w, h, d = x1 - x0, y1 - y0, z1 - z0
    up = min((h - 0.3) / 5.3, (w - 0.3) / 2.4, (d - 0.3) / 1.2)
    L, W = max(w, d), min(w, d)
    lie = min((L - 0.3) / 5.3, (W - 0.3) / 2.4, (h - 0.3) / 1.2)
    return {'upright': round(up, 3), 'lie': round(lie, 3)}

for _e in HIDE.values():
    for _s in _e['spots']: _s['fit'] = _fits(_s['inside'])    # (low chests and cabinets fit a lying body bigger than an upright one)

def data():
    return dict(DRAW_HIDE_KINDS=sorted(DRAW_HIDE), TEMPLATES_HIDE=list(TEMPLATES_HIDE),
                HIDE={k: HIDE[v] for k, v in HIDE_KEYS.items()})

def dump_data(py_path, luau_path):
    import pprint, hunt_house_props3 as P3
    d = data()
    open(py_path, 'w', encoding='utf-8').write('# generated by tools/roblox/hunt_house_hide.py dump_data(): the new house\'s hide pieces\n' +
                                               ''.join('%s = %s\n' % (k, pprint.pformat(v, width=120)) for k, v in d.items()))
    def lua(v):
        if v is None: return 'false'
        if isinstance(v, dict):
            return '{ %s }' % ', '.join('%s = %s' % (k if str(k).isidentifier() else '["%s"]' % k, lua(x)) for k, x in v.items())
        if isinstance(v, bool): return 'true' if v else 'false'
        if isinstance(v, (list, tuple)):
            if len(v) == 3 and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in v):
                return 'Vector3.new(%s)' % ', '.join(K.fmt(float(x)) for x in v)
            return '{ %s }' % ', '.join(lua(x) for x in v)
        if isinstance(v, (int, float)): return K.fmt(float(v))
        return '"%s"' % v
    lu = '-- generated by tools/roblox/hunt_house_hide.py dump_data() (the vehicles session): the new house\'s hide pieces\nreturn {\n'
    lu += ''.join('\t%s = %s,\n' % (k, lua(v)) for k, v in d.items()) + '}\n'
    open(luau_path, 'w', encoding='utf-8', newline='\n').write(lu)
