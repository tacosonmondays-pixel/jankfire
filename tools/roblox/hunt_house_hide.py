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
import bmesh
from mathutils import Matrix, Vector
import arenakit as K
from arenakit import Tr, Ry, Rx, Rz
from hunt_house_props import WHITE, OFFWHITE, DARK, STEEL, CHROME, KICK, CAB, CABDOOR, APPLIANCE
from hunt_house_props3 import B, cyl, cyl_x, cyl_z, rod, ball, loft, ring_xz, ring_xy, frame_xy, lathe, extrude_x, MODEL, WORKTOP, _top_with_hole, _gooseneck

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

def _panel_door(model, w, h, t, col, frame_col, handle_x, M=None, handle_y=None, depth=0.05):
    """a panelled door drawn SHUT: its origin on the hinge (its bottom corner at the hinge side), the leaf along +x to w
    (a negative w runs along -x), up to h, t thick outward (+z); one raised panel framed in, a bar pull on the free edge"""
    M = M if M is not None else Matrix.Identity(4)
    a, b = (0.0, w) if w > 0 else (w, 0.0)
    B(col, a, 0.0, 0.0, b, h, t, M, bev=0.05, model=model)
    W, Hh = abs(w), h
    frame_xy(frame_col, W - 0.5, Hh - 0.5, 0.06, W - 0.85, Hh - 0.85, 0.05, t, t + depth, M, cx=(a + b) / 2, cy=h / 2, bev=0.0, model=model)
    if handle_x is not None:
        hy = handle_y if handle_y is not None else h * 0.5
        _handle_bar(handle_x, hy - 0.45, hy + 0.45, t + depth, M, model=model)

# ================================================================ 1. the wardrobe (stand 0.85)
WARDROBE = {'size': (8, 8, 4), 'door_h': 6.95, 'door_w': 3.93}   # (critic r1: the centre gap 0.06, like the edges)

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
        _top_with_hole(top, -hw, hw, -2.0, 2.1, WORKTOP - tt, WORKTOP, 1.1, 1.15, 0.0, 0.15, 0.35, M, bev=0.0)   # (critic r1: one top, the bowl cut out)
        loft(STEEL, [ring_xz(2.2, 2.3, 0.35, WORKTOP - 0.02), ring_xz(2.0, 2.1, 0.3, WORKTOP - 0.02), ring_xz(1.9, 2.0, 0.3, 2.45),
                     ring_xz(2.2, 2.3, 0.35, 2.4)], M @ Tr(0, 0, 0.15), bev=0.0)                            # the bowl, hung from the cut-out
        cyl(DARK, 0.0, 2.46, 0.15, 0.14, 0.03, M, segs=12, bev=0.0)                                       # its drain
        _gooseneck(CHROME, (0.0, WORKTOP, -1.55), WORKTOP + 1.25, 1.05, M, r=0.11)                     # the tap (critic r1: thicker)
    else:
        B(top, -hw, WORKTOP - tt, -2.0, hw, WORKTOP, 2.1, M, bev=0.03)                                    # the worktop
    if kind == 'corner':                                                                                 # the blind panel: framed like
        _panel_door(MODEL, BASE['door_w'], BASE['door_h'], 0.16, CABDOOR, CAB, None, M @ Tr(0.02, 0.45, 1.8))   # the doors, square, fixed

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
HIDE['baseCorner'] = _base_entry('hx_baseDoorLeft', None, (-1.83, 0.44, -1.83, 0.6, 2.88, 1.78), (-0.1, 2.2, 1.8), corner=True)   # (the door's side)
HIDE['baseBar'] = _base_entry('hx_barDoorLeft', 'hx_barDoorRight', (-1.83, 0.44, -1.83, 1.83, 2.73, 1.78), (0.0, 2.1, 1.8))

# ================================================================ 3. the dresser (lie 0.55 in its two big drawers)
DRESSER = {'size': (7.6, 4.4, 2.8), 'drawer_w': 3.4, 'drawer_h': 1.62, 'travel': 2.2, 'reveal': 0.06}

def dresser(M):
    """a walnut dresser 7.6 x 4.4 x 2.8 on short feet: ONE face frame (its stiles and rails flush in the front plane),
    two rows of three small drawers set flush in it with even reveals, and the two big bottom bays (their drawers are
    templates, flush in the frame too): each bay a clear box behind its front (critic r1: fronts proud, uneven reveals)"""
    hw, hd, r = 3.8, 1.4, DRESSER['reveal']
    zf = hd                                                                                               # the front plane
    for sx in (-1, 1): B(WOOD, sx * hw - (0.2 if sx > 0 else 0), 0.3, -hd, sx * hw + (0 if sx > 0 else 0.2), 4.2, zf, M, bev=0.04)
    B(WOOD, -hw - 0.08, 4.2, -hd - 0.06, hw + 0.08, 4.4, hd + 0.08, M, bev=0.07)                             # the top
    B(WOOD, -hw + 0.2, 0.3, -hd, hw - 0.2, 0.42, zf, M, bev=0.02)                                          # the bottom rail (the floor)
    B(WOOD2, -hw + 0.2, 0.42, -hd, hw - 0.2, 4.2, -hd + 0.15, M, bev=0.02)                                 # the back
    B(WOOD, -0.06, 0.42, -hd + 0.15, 0.06, 2.3, zf, M, bev=0.02)                                           # the bays' centre stile
    B(WOOD, -hw + 0.2, 2.18, -hd + 0.15, hw - 0.2, 2.3, zf, M, bev=0.02)                                   # the rail over the bays
    B(WOOD, -hw + 0.2, 3.19, zf - 0.15, hw - 0.2, 3.31, zf, M, bev=0.02)                                   # the rail between the rows
    cw = (2 * (hw - 0.2) - 2 * 0.12) / 3                                                                  # the small columns
    for k in (1, 2):
        x = -hw + 0.2 + k * cw + (k - 1) * 0.12
        B(WOOD, x, 2.3, zf - 0.15, x + 0.12, 4.2, zf, M, bev=0.02)                                          # the small columns' stiles
    B(WOODD, -hw + 0.2, 2.3, -hd + 0.15, hw - 0.2, 4.2, zf - 0.16, M, bev=0.0)                              # (the small drawers' bodies)
    for row, (y0, y1) in enumerate(((2.3, 3.19), (3.31, 4.2))):                                             # the small fronts, flush
        for k in range(3):
            x0 = -hw + 0.2 + k * (cw + 0.12)
            B(WOOD2, x0 + r, y0 + r, zf - 0.14, x0 + cw - r, y1 - r, zf, M, bev=0.04)
            _knob(x0 + cw / 2, (y0 + y1) / 2, zf, M)
    for sx in (-1, 1):
        for sz in (-1, 1): cyl(WOODD, sx * (hw - 0.35), 0.0, sz * (hd - 0.3), 0.18, 0.32, M, segs=10, r2=0.14, bev=0.02)   # the feet

def dresser_drawer(model='hx_dresserDrawerLow', M=None):
    """a big drawer drawn SHUT: its origin at the bottom middle of its front's FACE (the dresser's front plane): the
    front flush (it runs back from the plane), the box behind it; it slides out along +z"""
    M = M if M is not None else Matrix.Identity(4)
    w, h = DRESSER['drawer_w'], DRESSER['drawer_h']
    B(WOOD2, -w / 2, 0.0, -0.14, w / 2, h, 0.0, M, bev=0.04, model=model)                                  # the front, flush
    frame_xy(WOOD, w - 0.4, h - 0.4, 0.05, w - 0.7, h - 0.7, 0.04, 0.0, 0.06, M, cy=h / 2, bev=0.0, model=model)
    rod(CHROME, (-0.6, h * 0.55, 0.2), (0.6, h * 0.55, 0.2), 0.05, M, segs=8, model=model)                  # a long pull
    for x in (-0.6, 0.6): rod(CHROME, (x, h * 0.55, 0.04), (x, h * 0.55, 0.22), 0.04, M, segs=6, model=model)
    iw, d = w - 0.2, 2.45                                                                                  # the box behind it
    for sx in (-1, 1): B(WOOD, sx * iw / 2 - (0.08 if sx > 0 else 0), 0.06, -d, sx * iw / 2 + (0 if sx > 0 else 0.08), h - 0.1, -0.14, M, bev=0.02, model=model)
    B(WOOD, -iw / 2, 0.06, -d, iw / 2, h - 0.1, -d + 0.08, M, bev=0.02, model=model)
    B(WOOD, -iw / 2, 0.0, -d, iw / 2, 0.08, -0.14, M, bev=0.01, model=model)

HIDE['dresser'] = {
    'size': (7.6, 4.4, 2.8), 'hit': [(-3.8, 0, -1.4, 3.8, 4.4, 1.4)],
    'parts': [{'template': 'hx_dresserDrawerLow', 'at': (-1.83, 0.48, 1.4), 'slide': (0, 0, 1), 'travel': DRESSER['travel']},
              {'template': 'hx_dresserDrawerLow', 'at': (1.83, 0.48, 1.4), 'slide': (0, 0, 1), 'travel': DRESSER['travel']}],
    'spots': [{'pose': 'lie', 'scale': 0.55, 'inside': (-3.36, 0.58, -0.95, -0.3, 2.0, 1.2), 'peek': (-1.83, 2.12, 1.41), 'door': ['hx_dresserDrawerLow#1']},
              {'pose': 'lie', 'scale': 0.55, 'inside': (0.3, 0.58, -0.95, 3.36, 2.0, 1.2), 'peek': (1.83, 2.12, 1.41), 'door': ['hx_dresserDrawerLow#2']}],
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
    _panel_door(model, 3.08, 6.95, 0.2, WHITE, OFFWHITE, 3.08 - 0.32, M, handle_y=3.6, depth=0.12)   # (critic r1: the panel reads)

HIDE['linen'] = {
    'size': (3.2, 7.6, 2.4), 'hit': [(-1.6, 0, -1.2, 1.6, 7.6, 1.2)],
    'parts': [{'template': 'hx_linenDoor', 'at': (-1.56, 0.42, 1.0), 'axis': (0, 1, 0), 'open_deg': -100}],
    'spots': [{'pose': 'crouch', 'scale': 0.75, 'inside': (-1.38, 0.44, -1.04, 1.38, 5.1, 0.95), 'peek': (1.45, 3.9, 1.02), 'door': ['hx_linenDoor']}],
}

# ================================================================ 5. chests with lids: hamper, trunk, window-seat bench, wicker chest, crate
def _band(col, w0, d0, r0, w1, d1, r1, y0, y1, y, th=0.14, out=0.04, M=None, n=4):
    """a band wrapped round a body that tapers from (w0, d0, r0) at y0 to (w1, d1, r1) at y1: a closed ring (no slab
    across the inside) at height y, th tall, out proud of the body's surface, following its rounded corners"""
    def at(yy):
        f = (yy - y0) / max(1e-6, y1 - y0)
        return w0 + (w1 - w0) * f, d0 + (d1 - d0) * f, r0 + (r1 - r0) * f
    wa, da, ra = at(y); wb, db, rb = at(y + th)
    loft(col, [ring_xz(wa + 2 * out, da + 2 * out, ra + out, y, n=n), ring_xz(wb + 2 * out, db + 2 * out, rb + out, y + th, n=n),
               ring_xz(wb - 0.06, db - 0.06, max(0.02, rb - 0.03), y + th, n=n), ring_xz(wa - 0.06, da - 0.06, max(0.02, ra - 0.03), y, n=n)],
         M, bev=0.0, closed=True, caps=False)

def _lidded(name, w, h, d, body_fn, lid_template, lid_fn, pose, scale, inside, peek):
    HIDE[name] = {'size': (w, h, d), 'hit': [(-w / 2, 0, -d / 2, w / 2, h, d / 2)],
                  'parts': [{'template': lid_template, 'at': (0.0, h - 0.0, -d / 2), 'axis': (1, 0, 0), 'open_deg': -100}],
                  'spots': [{'pose': pose, 'scale': scale, 'inside': inside, 'peek': peek, 'door': [lid_template]}]}

def hamper(M):
    """a laundry hamper 2.4 x 3.0 x 1.8: ONE rounded tapered tub, hollow, its three bands wrapped round its corners and
    fine vertical ribs pressed in between them (critic r1: no sticks glued on, nothing past the corners)"""
    loft(WICKER, [ring_xz(2.2, 1.6, 0.35, 0.0, n=5), ring_xz(2.4, 1.8, 0.42, 3.0, n=5), ring_xz(2.16, 1.56, 0.32, 3.0, n=5),
                  ring_xz(1.96, 1.36, 0.28, 0.12, n=5)], M, bev=0.02)
    for y in (0.35, 1.45, 2.55): _band(WICKER2, 2.2, 1.6, 0.35, 2.4, 1.8, 0.42, 0.0, 3.0, y, M=M, n=5)
    for k in range(7):                                                                                      # ribs on the two long faces
        x = -0.75 + k * 0.25
        for sz in (-1, 1):
            for (ya, yb) in ((0.5, 1.45), (1.6, 2.55)):
                dz = 0.8 + 0.1 * ((ya + yb) / 2) / 3.0
                B(WICKER2, x - 0.035, ya, sz * dz - 0.025, x + 0.035, yb, sz * dz + 0.025, M, bev=0.0)

def hamper_lid(model='hx_hamperLid', M=None):
    M = M if M is not None else Matrix.Identity(4)
    loft(WICKER, [ring_xz(2.5, 1.9, 0.38, 0.0, 0, 0.9), ring_xz(2.5, 1.9, 0.38, 0.12, 0, 0.9), ring_xz(2.3, 1.7, 0.3, 0.24, 0, 0.9)], M, bev=0.0, model=model)
    ball(WICKER2, 0.0, 0.32, 0.9, 0.14, M, model=model)
_lidded('hamper', 2.4, 3.0, 1.8, hamper, 'hx_hamperLid', hamper_lid, 'curl', 0.55, (-0.95, 0.15, -0.62, 0.95, 2.88, 0.62), (0.0, 3.05, 0.85))

def trunk(M):
    """an attic trunk 5 x 2.2 x 2.6: a dark wood box, hollow; steel corner guards and two front straps that carry on over
    the lid (the lid's own straps line up with them), a clasp (critic r1: the ends brown, not grey slabs)"""
    loft(WOODD, [ring_xz(5.0, 2.6, 0.12, 0.0), ring_xz(5.0, 2.6, 0.12, 2.2), ring_xz(4.7, 2.3, 0.08, 2.2), ring_xz(4.7, 2.3, 0.08, 0.15)], M, bev=0.02)
    for sx in (-1, 1):
        for sz in (-1, 1):                                                                                  # the corner guards (L-shaped):
            ex0, ex1 = sorted((sx * 2.5, sx * 2.54)); ez0, ez1 = sorted((sz * 1.3, sz * (1.3 - 0.36)))      # on the end face...
            B(STEEL, ex0, 0.0, ez0, ex1, 2.2, ez1, M, bev=0.01)
            fx0, fx1 = sorted((sx * 2.5, sx * (2.5 - 0.36))); fz0, fz1 = sorted((sz * 1.3, sz * 1.34))      # ...and round onto the front / back
            B(STEEL, fx0, 0.0, fz0, fx1, 2.2, fz1, M, bev=0.01)
        B(STEEL, sx * 1.4 - 0.18, 0.0, 1.3, sx * 1.4 + 0.18, 2.2, 1.35, M, bev=0.02)                          # the front straps
        B(STEEL, sx * 1.4 - 0.18, 0.0, -1.35, sx * 1.4 + 0.18, 2.2, -1.3, M, bev=0.02)                        # ...and at the back
    B(STEEL, -0.22, 1.7, 1.32, 0.22, 2.2, 1.4, M, bev=0.03)                                                   # the clasp
def trunk_lid(model='hx_trunkLid', M=None):
    """the domed lid SHUT, its origin on the back hinge; the straps carry over the dome from the box's straps"""
    M = M if M is not None else Matrix.Identity(4)
    arch = []
    for k in range(17):                                                                                      # a smooth arch (17 rings: critic r2)
        a = math.radians(90 * k / 16)
        arch.append(ring_xz(5.0, max(0.2, 2.6 * math.cos(a)), min(0.12 + 0.3 * math.sin(a), 0.09 + 1.3 * math.cos(a) * 0.5), 0.75 * math.sin(a), 0, 1.3))
    loft(WOODD, arch, M, bev=0.0, model=model)
    for sx in (-1, 1):
        strap = []
        for k in range(17):
            a = math.radians(90 * k / 16)
            strap.append(ring_xz(0.36, max(0.24, 2.7 * math.cos(a)), 0.05, 0.77 * math.sin(a) + 0.02, sx * 1.4, 1.3))
        loft(STEEL, strap, M, bev=0.0, model=model)
_lidded('trunk', 5.0, 2.2, 2.6, trunk, 'hx_trunkLid', trunk_lid, 'curl', 0.6, (-2.2, 0.17, -1.1, 2.2, 2.15, 1.1), (0.0, 2.25, 1.32))

def bench(M):
    """a window-seat storage bench 6 x 1.6 x 2.2 (the seat is the lid): a white panelled box, hollow"""
    loft(WHITE, [ring_xz(6.0, 2.2, 0.1, 0.0), ring_xz(6.0, 2.2, 0.1, 1.6), ring_xz(5.7, 1.9, 0.06, 1.6), ring_xz(5.7, 1.9, 0.06, 0.14)], M, bev=0.02)
    for k in range(3):
        cx = -2.0 + k * 2.0
        frame_xy(OFFWHITE, 1.7, 1.05, 0.05, 1.35, 0.7, 0.04, 1.1, 1.14, M, cx=cx, cy=0.8, bev=0.0)
def bench_lid(model='hx_benchLid', M=None):
    M = M if M is not None else Matrix.Identity(4)
    B(WHITE, -3.05, 0.0, 0.0, 3.05, 0.22, 2.25, M, bev=0.06, model=model)                                    # the board (thicker, critic r1)
    loft('7d8fa3', [ring_xz(5.8, 2.0, 0.3, 0.22, 0, 1.12), ring_xz(5.9, 2.1, 0.35, 0.38, 0, 1.12), ring_xz(5.7, 1.9, 0.3, 0.54, 0, 1.12)], M, bev=0.0, model=model)   # the cushion
_lidded('bench', 6.0, 1.6, 2.2, bench, 'hx_benchLid', bench_lid, 'lie', 0.55, (-2.82, 0.15, -0.92, 2.82, 1.58, 0.92), (0.0, 1.66, 1.1))

def wicker(M):
    """the sunroom's wicker chest 4.6 x 2.1 x 2.2, hollow: one rounded body, bands wrapped round its corners, and a
    basket weave pressed into its faces (alternating short raised strips, inside the silhouette)"""
    loft(WICKER, [ring_xz(4.6, 2.2, 0.3, 0.0, n=5), ring_xz(4.6, 2.2, 0.3, 2.1, n=5), ring_xz(4.3, 1.9, 0.22, 2.1, n=5), ring_xz(4.3, 1.9, 0.22, 0.14, n=5)], M, bev=0.02)
    for y in (0.12, 1.92): _band(WICKER2, 4.6, 2.2, 0.3, 4.6, 2.2, 0.3, 0.0, 2.1, y, th=0.16, M=M, n=5)
    for sx in range(-7, 7):                                                                                 # the stakes: thin, darker, over the
        x = -1.82 + (sx + 7) * 0.28                                                                         # weave (critic r2: read as wicker)
        for sz in (-1, 1): B(WICKER2, x - 0.03, 0.3, sz * 1.1 - 0.05, x + 0.03, 1.9, sz * 1.1 + 0.05, M, bev=0.0)
    for row in range(12):                                                                                   # the weavers: fine strands,
        y = 0.34 + row * 0.13                                                                               # over and under the stakes
        for k in range(15):
            x = -1.96 + k * 0.28 + (0.14 if row % 2 else 0.0)
            if abs(x) > 1.96: continue
            for sz in (-1, 1): B(WICKER, x - 0.12, y, sz * 1.1 - 0.035, x + 0.12, y + 0.1, sz * 1.1 + 0.035, M, bev=0.02)
    for sx in (-1, 1):                                                                                      # and round both ends (critic r3)
        for k in range(6):
            z = -0.7 + k * 0.28
            B(WICKER2, sx * 2.3 - 0.05, 0.3, z - 0.03, sx * 2.3 + 0.05, 1.9, z + 0.03, M, bev=0.0)
        for row in range(12):
            y = 0.34 + row * 0.13
            for k in range(6):
                z = -0.84 + k * 0.28 + (0.14 if row % 2 else 0.0)
                if abs(z) > 0.8: continue
                B(WICKER, sx * 2.3 - 0.035, y, z - 0.12, sx * 2.3 + 0.035, y + 0.1, z + 0.12, M, bev=0.02)

def wicker_lid(model='hx_wickerLid', M=None):
    M = M if M is not None else Matrix.Identity(4)
    loft(WICKER, [ring_xz(4.7, 2.3, 0.22, 0.0, 0, 1.15), ring_xz(4.7, 2.3, 0.22, 0.16, 0, 1.15), ring_xz(4.5, 2.1, 0.16, 0.3, 0, 1.15)], M, bev=0.0, model=model)
    for k in range(5): B(WICKER2, -1.8 + k * 0.9 - 0.05, 0.3, 0.2, -1.8 + k * 0.9 + 0.05, 0.33, 2.1, M, bev=0.0, model=model)
_lidded('wicker', 4.6, 2.1, 2.2, wicker, 'hx_wickerLid', wicker_lid, 'curl', 0.6, (-2.0, 0.16, -0.9, 2.0, 2.05, 0.9), (0.0, 2.15, 1.12))

def crate(M):
    """the storage room's big crate 4.5 x 4 x 4: pine slats on corner posts, a top rim the lid sits on (no gap), hollow
    (the room to curl up in); two hinge straps at the back"""
    for sx in (-1, 1):
        for sz in (-1, 1): B(PINE2, sx * 2.25 - (0.35 if sx > 0 else 0), 0.0, sz * 2.0 - (0.35 if sz > 0 else 0), sx * 2.25 + (0 if sx > 0 else 0.35), 3.9, sz * 2.0 + (0 if sz > 0 else 0.35), M, bev=0.04)
    for y0 in (0.15, 1.35, 2.55):
        for sz in (-1, 1): B(PINEC, -1.9, y0, sz * 2.0 - (0.12 if sz > 0 else 0), 1.9, y0 + 1.05, sz * 2.0 + (0 if sz > 0 else 0.12), M, bev=0.03)
        for sx in (-1, 1): B(PINEC, sx * 2.25 - (0.12 if sx > 0 else 0), y0, -1.65, sx * 2.25 + (0 if sx > 0 else 0.12), y0 + 1.05, 1.65, M, bev=0.03)
    for sz in (-1, 1): B(PINE2, -1.9, 3.62, sz * 2.0 - (0.3 if sz > 0 else 0), 1.9, 3.9, sz * 2.0 + (0 if sz > 0 else 0.3), M, bev=0.03)   # the top rim
    for sx in (-1, 1): B(PINE2, sx * 2.25 - (0.3 if sx > 0 else 0), 3.62, -1.65, sx * 2.25 + (0 if sx > 0 else 0.3), 3.9, 1.65, M, bev=0.03)
    B(PINEC, -1.9, 0.0, -1.65, 1.9, 0.14, 1.65, M, bev=0.02)
    for sx in (-1, 1): B(STEEL, sx * 1.2 - 0.2, 3.3, -2.06, sx * 1.2 + 0.2, 3.92, -1.98, M, bev=0.02)        # the hinge straps (box side)
def crate_lid(model='hx_crateLid', M=None):
    """the lid SHUT on the rim, its origin on the back hinge: four boards, two cleats underneath inside the rim, the
    hinge straps' other halves"""
    M = M if M is not None else Matrix.Identity(4)
    for k in range(4): B(PINEC, -2.22, 0.0, 0.04 + k * 0.99, 2.22, 0.16, 0.97 + k * 0.99, M, bev=0.03, model=model)
    for sx in (-1, 1): B(PINE2, sx * 1.5 - 0.18, -0.14, 0.4, sx * 1.5 + 0.18, 0.0, 3.6, M, bev=0.03, model=model)   # the cleats, under it
    for sx in (-1, 1): B(STEEL, sx * 1.2 - 0.2, 0.16, 0.0, sx * 1.2 + 0.2, 0.2, 0.7, M, bev=0.02, model=model)       # the hinge straps (lid side)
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
    for sx in (-1, 1):                                                                                       # the racks' runners
        for y in (0.95, 1.95): rod(CHROME, (sx * 1.33, y, -1.8), (sx * 1.33, y, 1.6), 0.04, M, segs=6)
def dishwasher_door(model='hx_dishDoor', M=None):
    """the door drawn SHUT: its origin on the hinge line at its foot (the middle), the leaf up along +y; it falls open
    forward about x"""
    M = M if M is not None else Matrix.Identity(4)
    B(STEEL, -1.48, 0.0, 0.0, 1.48, WORKTOP - 0.67, 0.18, M, bev=0.05, model=model)
    B(DARK, -1.3, WORKTOP - 0.95, 0.18, 1.3, WORKTOP - 0.7, 0.22, M, bev=0.03, model=model)                   # the control strip
    rod(CHROME, (-1.0, WORKTOP - 1.15, 0.24), (1.0, WORKTOP - 1.15, 0.24), 0.05, M, segs=8, model=model)        # the handle
    for x in (-1.0, 1.0): rod(CHROME, (x, WORKTOP - 1.15, 0.17), (x, WORKTOP - 1.15, 0.26), 0.04, M, segs=6, model=model)
HIDE['dishwasher'] = {
    'size': (3, WORKTOP, 4), 'hit': [(-1.5, 0, -2, 1.5, WORKTOP, 2.1)],
    'parts': [{'template': 'hx_dishDoor', 'at': (0.0, 0.5, 1.8), 'axis': (1, 0, 0), 'open_deg': 85}],
    'spots': [{'pose': 'lie', 'scale': 0.55, 'inside': (-1.35, 0.47, -1.85, 1.35, 2.88, 1.75), 'peek': (0.0, 2.6, 1.98), 'door': ['hx_dishDoor']}],
}

# ================================================================ BATCH 2 (3 Dec): pool-house booth, doghouse, furnace, boiler,
# arcade cabinet, the tub's curtain, the attic's wardrobe, a dress form, box stacks. hunt-mode: basement ceilings 12 clear;
# the attic 9+ only between the knee walls (keep the wardrobe under 8.5); the booths fit a standing body at 0.85
PAINT, PAINT2, SHINGLE, SHINGLE2, DOGWOOD, DOGWOOD2 = 'e8e4da', 'd7d2c6', '5f554d', '4e4640', 'b48a5e', '9c7650'
ENAMEL, ENAMEL2, PIPE, COPPER = 'b9bdc0', 'a3a8ab', '8d9296', 'a86f4f'
CAB_BODY, CAB_ACC, SCREEN, CREAM = '2e3036', 'b5544a', '14171c', 'e2d9c4'
CARDB, CARDB2, TAPEB = 'a3845e', '957652', 'c2b089'

def _smooth(bm, deg=24):
    """mark the soft edges smooth (the kit shades every edge sharp by default): rounds read round, not banded"""
    for e in bm.edges:
        e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < D(deg)

def _lathe_s(col, prof, M, segs=48, kind='plastic', model=MODEL, deg=24):
    """a smooth-shaded turned solid round +y: prof [(radius, y)], bottom to top"""
    bm = bmesh.new()
    rings = [[bm.verts.new((0, h, 0))] if r < 1e-5 else [bm.verts.new((r * math.cos(2 * math.pi * i / segs), h, r * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
             for (r, h) in prof]
    for a_, b_ in zip(rings, rings[1:]):
        for i in range(segs):
            j = (i + 1) % segs
            if len(a_) > 1 and len(b_) > 1: bm.faces.new((a_[i], a_[j], b_[j], b_[i]))
            elif len(a_) > 1: bm.faces.new((a_[i], a_[j], b_[0]))
            elif len(b_) > 1: bm.faces.new((a_[0], b_[j], b_[i]))
    if len(rings[0]) > 1: bm.faces.new(rings[0][::-1])
    if len(rings[-1]) > 1: bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _smooth(bm, deg)
    K.put(model, kind, col, bm, M)

def _loft_s(col, rings, M, kind='plastic', model=MODEL, deg=30):
    """a smooth-shaded capped solid through rings of the same count"""
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(rings[0])
    for A_, B_ in zip(vs, vs[1:]):
        for j in range(n): bm.faces.new((A_[j], A_[(j + 1) % n], B_[(j + 1) % n], B_[j]))
    bm.faces.new(vs[0][::-1]); bm.faces.new(vs[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _smooth(bm, deg)
    K.put(model, kind, col, bm, M)

def _prism_z(col, pts, z0, z1, M, bev=0.03, kind='plastic', model=MODEL):
    """an outline [(x, y)] in the x-y plane (any winding, concave is fine) pushed along z from z0 to z1"""
    extrude_x(col, pts, -z1, -z0, M @ Ry(D(90)), bev=bev, model=model, kind=kind)

# ---------------------------------------------------------------- the pool-house changing booth (stand 0.85)
BOOTH = {'size': (4.2, 8.0, 4.2), 'door_w': 3.56, 'door_h': 7.14}
def booth(M):
    """a changing booth 4.2 x 8 x 4.2 (front +z open for its louvred door): four square corner posts and a header in white
    paint, slatted side and back walls flush with the posts' outer faces, a bench at the back, a floor board; open above
    the header (pool-house booths are)"""
    hw, hd = 2.1, 2.1
    for sx in (-1, 1):
        for sz in (-1, 1):
            x0, x1 = (hw - 0.3, hw) if sx > 0 else (-hw, -hw + 0.3)
            z0, z1 = (hd - 0.3, hd) if sz > 0 else (-hd, -hd + 0.3)
            B(PAINT, x0, 0.0, z0, x1, 8.0, z1, M, bev=0.05)
            B(PAINT, x0 - 0.04, 8.0, z0 - 0.04, x1 + 0.04, 8.14, z1 + 0.04, M, bev=0.03)   # the post caps
    B(PAINT, -hw + 0.3, 7.4, hd - 0.3, hw - 0.3, 8.0, hd, M, bev=0.04)                                        # the header over the door
    B(PAINT, -hw + 0.3, 7.6, -hd, hw - 0.3, 8.0, -hd + 0.3, M, bev=0.04)                                       # the back rail
    for x0 in (-hw, hw - 0.3): B(PAINT, x0, 7.6, -hd + 0.3, x0 + 0.3, 8.0, hd - 0.3, M, bev=0.04)                # the side rails
    for k in range(13):                                                                                       # clapboards: each lap over the one
        y = 0.25 + k * 0.56                                                                                    # below it, no daylight between
        o = 0.03 * (k % 2)
        B(PAINT2, -hw + 0.3, y, -hd + 0.03 - o, hw - 0.3, y + 0.64, -hd + 0.15 - o, M, bev=0.03)                 # the back wall
        for sx in (-1, 1):
            x0, x1 = (hw - 0.15 + o, hw - 0.03 + o) if sx > 0 else (-hw + 0.03 - o, -hw + 0.15 - o)
            B(PAINT2, x0, y, -hd + 0.3, x1, y + 0.64, hd - 0.3, M, bev=0.03)
    B(PAINT2, -hw + 0.3, 7.72, -hd + 0.3, hw - 0.3, 7.86, hd - 0.3, M, bev=0.02)                              # the ceiling panel
    B(PAINT, -hw + 0.3, 1.55, -hd + 0.15, hw - 0.3, 1.7, -hd + 0.8, M, bev=0.03)                              # the bench
    for sx in (-1, 1): B(PAINT, sx * 1.4 - 0.08, 0.12, -hd + 0.55, sx * 1.4 + 0.08, 1.55, -hd + 0.71, M, bev=0.02)
    B(PAINT2, -hw + 0.3, 0.0, -hd + 0.15, hw - 0.3, 0.12, hd - 0.3, M, bev=0.02)                              # the floor board
    rod(CHROME, (-hw + 0.15, 6.3, -0.9), (-hw + 0.45, 6.3, -0.9), 0.05, M, segs=8); ball(CHROME, -hw + 0.5, 6.3, -0.9, 0.09, M)   # a robe hook
def booth_door(model='hx_boothDoor', M=None):
    """the louvred door drawn SHUT, its origin on the hinge (its bottom-left corner), the leaf along +x: a frame with
    stiles and rails, slanted louvres across both openings (a little see-through), a knob"""
    M = M if M is not None else Matrix.Identity(4)
    w, h = BOOTH['door_w'], BOOTH['door_h']
    B(PAINT, 0.0, 0.0, 0.0, 0.32, h, 0.18, M, bev=0.04, model=model); B(PAINT, w - 0.32, 0.0, 0.0, w, h, 0.18, M, bev=0.04, model=model)
    for (y0, y1) in ((0.0, 0.4), (3.3, 3.7), (h - 0.4, h)): B(PAINT, 0.32, y0, 0.0, w - 0.32, y1, 0.18, M, bev=0.04, model=model)
    for (ya, yb) in ((0.4, 3.3), (3.7, h - 0.4)):
        n = int(round((yb - ya) / 0.24))                                                                      # (even steps; each blade overlaps
        for k in range(n):                                                                                   #  the next in the view: no daylight)
            y = ya + (k + 0.5) * (yb - ya) / n
            K.B(model, PAINT2, 0.32, -0.19, -0.025, w - 0.32, 0.19, 0.025, bev=0.0, segs=1, flat=True, M=M @ Tr(0, y, 0.09) @ Rx(D(-40)))
    _knob(w - 0.4, 3.5, 0.18, M, model=model)
HIDE['booth'] = {
    'size': BOOTH['size'], 'hit': [(-2.1, 0, -2.1, 2.1, 8.0, 2.1)],
    'parts': [{'template': 'hx_boothDoor', 'at': (-1.78, 0.22, 1.82), 'axis': (0, 1, 0), 'open_deg': -100}],
    'spots': [{'pose': 'stand', 'scale': 0.85, 'inside': (-1.6, 0.12, -1.3, 1.6, 7.2, 1.75), 'peek': (0.0, 4.6, 1.9), 'door': ['hx_boothDoor']}],
}

# ---------------------------------------------------------------- the doghouse (curl in through its doorway)
def doghouse(M):
    """a doghouse 4.4 x 4.8 x 5.2: board-and-batten walls on a raised floor, the front wall one piece with an arched
    doorway, gable ends, a two-slope shingle roof (three stepped courses a side) with eaves and a ridge cap"""
    hw, hd = 2.2, 2.6
    B(DOGWOOD2, -hw - 0.05, 0.0, -hd - 0.05, hw + 0.05, 0.35, hd + 0.05, M, bev=0.05)                         # the floor
    for sx in (-1, 1): B(DOGWOOD, sx * hw - (0.2 if sx > 0 else 0), 0.35, -hd, sx * hw + (0.2 if sx < 0 else 0), 3.0, hd - 0.2, M, bev=0.04)
    B(DOGWOOD, -hw + 0.2, 0.35, -hd, hw - 0.2, 3.0, -hd + 0.2, M, bev=0.03)                                   # the back
    arch = [(-0.95, 0.35)] + [(0.95 * math.cos(D(a)), 1.75 + 0.95 * math.sin(D(a))) for a in range(180, -1, -15)] + [(0.95, 0.35)]
    front = [(-hw, 0.35)] + arch + [(hw, 0.35), (hw, 3.0), (0.0, 4.4), (-hw, 3.0)]
    _prism_z(DOGWOOD, [(x * (hw + 0.03) / hw if abs(abs(x) - hw) < 1e-6 else x, y) for (x, y) in front][::-1], hd - 0.21, hd, M, bev=0.03)                                                 # the front: wall + gable, arched door
    _prism_z(DOGWOOD, [(-hw, 3.0), (hw, 3.0), (0.0, 4.4)][::-1], -hd, hd - 0.2, M, bev=0.0)                   # the gable's fill (the ceiling)
    for sx in (-1, 1):                                                                                       # battens on the sides
        for k in range(5):
            z = -hd + 0.5 + k * (2 * hd - 1.0) / 4
            B(DOGWOOD2, sx * hw - (0.0 if sx > 0 else 0.07), 0.4, z - 0.08, sx * hw + (0.07 if sx > 0 else 0.0), 2.95, z + 0.08, M, bev=0.02)
    a = math.atan2(1.4, hw)
    L = math.hypot(hw, 1.4) + 0.45
    for k in range(3):                                                                                       # the courses, top one first
        u0, u1 = k * L / 3 - (0.0 if k == 0 else 0.12), (k + 1) * L / 3
        t = 0.16 + 0.05 * k
        B(SHINGLE if k % 2 == 0 else SHINGLE2, u0, 0.0, -hd - 0.4, u1, t, hd + 0.4, M @ Tr(0, 4.4, 0) @ Rz(-a), bev=0.03)
        B(SHINGLE if k % 2 == 0 else SHINGLE2, -u1, 0.0, -hd - 0.4, -u0, t, hd + 0.4, M @ Tr(0, 4.4, 0) @ Rz(a), bev=0.03)
    cyl_z(SHINGLE2, -hd - 0.45, hd + 0.45, 0.0, 4.55, 0.2, M, segs=12)                                        # the ridge cap
HIDE['doghouse'] = {
    'size': (4.5, 4.8, 5.3), 'hit': [(-2.25, 0, -2.65, 2.25, 3.0, 2.65), (-2.6, 3.0, -3.0, 2.6, 4.8, 3.0)],
    'parts': [],
    'spots': [{'pose': 'curl', 'scale': 0.55, 'inside': (-1.95, 0.36, -2.35, 1.95, 2.9, 2.35), 'peek': (0.0, 1.4, 2.45), 'door': []}],
}

# ---------------------------------------------------------------- the furnace and the boiler (gap spots, no doors)
def furnace(M):
    """the basement furnace 4 x 7.6 x 3: an enamelled cabinet with two screwed-on panels, a louvred vent in the lower one,
    a small burner window, the gas line and its valve on the side, the supply plenum on top, its flue and supply duct up to
    the ceiling (12); the gap spot is beside it, on its +x side"""
    B(ENAMEL, -2.0, 0.0, -1.5, 2.0, 6.0, 1.5, M, bev=0.08)
    B(DARK, -2.05, 0.0, -1.55, 2.05, 0.3, 1.55, M, bev=0.04)                                                   # the plinth
    for (y0, y1) in ((0.45, 2.75), (2.9, 5.8)):
        B(ENAMEL2, -1.8, y0, 1.5, 1.8, y1, 1.58, M, bev=0.03)
        for sx in (-1, 1):
            for yy in (y0 + 0.18, y1 - 0.18): cyl_z(PIPE, 1.58, 1.62, sx * 1.62, yy, 0.05, M, segs=8)          # the screws
    for k in range(6): B(DARK, -1.2, 0.85 + k * 0.26, 1.58, 1.2, 0.97 + k * 0.26, 1.63, M, bev=0.0)             # the vent's louvres
    B(SCREEN, -0.35, 4.2, 1.58, 0.35, 4.6, 1.62, M, bev=0.02); B('e8a84a', -0.25, 4.27, 1.62, 0.25, 4.53, 1.63, M, bev=0.0, kind='neon')   # the burner window
    B(ENAMEL2, -1.8, 6.0, -1.3, 1.8, 7.6, 1.3, M, bev=0.06)                                                   # the plenum
    B(ENAMEL, -1.9, 7.45, -1.4, 1.9, 7.6, 1.4, M, bev=0.03)
    cyl(PIPE, 0.9, 7.6, -0.5, 0.45, 4.4, M, segs=16, bev=0.02)                                               # the flue, up to 12
    cyl(PIPE, 0.9, 7.6, -0.5, 0.55, 0.3, M, segs=16, bev=0.02)
    cyl(PIPE, -1.0, 7.6, 0.2, 0.7, 4.4, M, segs=16, bev=0.02)                                                # the supply duct
    cyl(PIPE, -1.0, 9.4, 0.2, 0.78, 0.25, M, segs=16, bev=0.02)
    rod(COPPER, (-2.0, 1.4, 0.6), (-2.4, 1.4, 0.6), 0.07, M, segs=8); rod(COPPER, (-2.4, 1.4, 0.6), (-2.4, 12.0, 0.6), 0.07, M, segs=8)   # the gas line
    B(CAB_ACC, -2.55, 2.4, 0.5, -2.25, 2.5, 0.9, M, bev=0.02)                                                   # its valve handle
def boiler(M):
    """the boiler 2.6 across, 6.3 tall: an enamelled drum on a dark foot with a top cap, the burner hatch near the foot,
    the hot and cold pipes up to the ceiling (one copper), the relief pipe down its side; the gap spot is behind it"""
    _lathe_s(ENAMEL, [(0.0, 0.0), (1.2, 0.0), (1.3, 0.3), (1.3, 5.85), (1.27, 6.0), (1.18, 6.15), (1.02, 6.26), (0.6, 6.3), (0.0, 6.3)], M, segs=56)
    _lathe_s(DARK, [(0.0, 0.0), (1.32, 0.0), (1.32, 0.3), (0.0, 0.3)], M, segs=56)                               # the foot band
    _lathe_s(ENAMEL2, [(0.0, 5.0), (1.32, 5.0), (1.32, 5.12), (0.0, 5.12)], M, segs=56)                          # a seam band
    K.B(MODEL, DARK, -0.4, 0.55, -0.04, 0.4, 1.25, 0.04, bev=0.04, M=M @ Tr(0, 0, 1.28))                         # the burner hatch
    for x, col in ((-0.5, PIPE), (0.5, COPPER)): cyl(col, x, 6.2, 0.0, 0.14, 5.8, M, segs=10, bev=0.02)
    rod(PIPE, (1.25, 4.8, 0.35), (1.5, 4.8, 0.35), 0.08, M, segs=8); rod(PIPE, (1.5, 4.8, 0.35), (1.5, 0.5, 0.35), 0.08, M, segs=8)
    cyl(CAB_ACC, 1.5, 4.75, 0.35, 0.12, 0.25, M, segs=10, bev=0.02)                                             # the relief valve
HIDE['furnace'] = {'size': (4.0, 7.6, 3.0), 'hit': [(-2.0, 0, -1.5, 2.0, 7.6, 1.5)], 'parts': [],
                   'spots': [{'pose': 'stand', 'scale': 0.85, 'inside': (2.05, 0.0, -1.5, 4.45, 5.8, 1.4), 'peek': (3.25, 4.6, 1.45), 'door': [], 'gap': True}]}
HIDE['boiler'] = {'size': (2.6, 6.3, 2.6), 'hit': [(-1.3, 0, -1.3, 1.3, 6.3, 1.3)], 'parts': [],
                  'spots': [{'pose': 'stand', 'scale': 0.85, 'inside': (-1.25, 0.0, -3.6, 1.25, 5.8, -1.35), 'peek': (1.2, 4.6, -1.4), 'door': [], 'gap': True}]}

# ---------------------------------------------------------------- the arcade cabinet (stand 0.8 behind its back panel)
def arcade(M):
    """an upright arcade cabinet 3.0 x 6.6 x 3.55 (no text, no art: plain panels, one accent): the side panels in the
    classic stepped profile, a coin door, the control panel with a stick and three buttons, a dark screen set in a bezel, a
    lit blank marquee, a top; the back open for its hinged back panel (template); the room behind the screen is the hide"""
    prof = [(1.6, 0.0), (1.6, 2.7), (1.95, 3.05), (1.95, 3.3), (1.35, 3.45), (1.0, 5.2), (1.4, 5.35), (1.4, 6.6), (-1.6, 6.6), (-1.6, 0.0)]
    for sx in (-1, 1):
        x0, x1 = (1.38, 1.5) if sx > 0 else (-1.5, -1.38)
        extrude_x(CAB_BODY, prof, x0, x1, M, bev=0.04)
    B(CAB_BODY, -1.38, 0.0, -1.6, 1.38, 0.25, 1.6, M, bev=0.02)                                               # the base
    B(CAB_BODY, -1.38, 0.25, 1.45, 1.38, 2.7, 1.6, M, bev=0.02)                                               # the lower front
    B(DARK, -0.6, 0.55, 1.6, 0.6, 2.05, 1.65, M, bev=0.03)                                                    # the coin door
    for x in (-0.27, 0.27):                                                                                   # its two coin plates
        B(CHROME, x - 0.17, 1.25, 1.65, x + 0.17, 1.85, 1.69, M, bev=0.02)
        B(DARK, x - 0.025, 1.32, 1.69, x + 0.025, 1.55, 1.7, M, bev=0.0)                                       # the slot
        B(CAB_ACC, x - 0.08, 1.62, 1.69, x + 0.08, 1.76, 1.72, M, bev=0.01, kind='neon')                        # the lit button
    B(CHROME, 0.38, 0.75, 1.65, 0.48, 0.9, 1.7, M, bev=0.01)                                                   # the lock
    extrude_x(CAB_ACC, [(1.45, 2.7), (1.6, 2.7), (1.95, 3.05), (1.95, 3.3), (1.35, 3.45), (1.25, 2.95)], -1.38, 1.38, M, bev=0.03)   # the control panel
    py = lambda z: 3.3 + (1.95 - z) / 0.6 * 0.15                                                               # (its top's height at z)
    rod(DARK, (-0.6, py(1.62) - 0.05, 1.62), (-0.6, py(1.62) + 0.4, 1.62), 0.06, M, segs=8); ball(CAB_ACC, -0.6, py(1.62) + 0.45, 1.62, 0.15, M)
    cyl(DARK, -0.6, py(1.62) - 0.03, 1.62, 0.2, 0.06, M, segs=14, bev=0.01)
    for k, x in enumerate((0.1, 0.5, 0.9)): cyl(CREAM if k != 1 else 'c9b26a', x, py(1.65) - 0.05, 1.65, 0.13, 0.12, M, segs=12, bev=0.02)
    tilt = math.atan2(0.35, 1.75)                                                                              # the screen's lean back
    Ms = M @ Tr(0, 3.45, 1.35) @ Rx(-tilt)                                                                     # (x across, y up the slope, z out)
    Ls = math.hypot(0.35, 1.75)
    frame_xy(CAB_BODY, 2.76, Ls, 0.02, 2.2, 1.38, 0.14, -0.14, 0.0, M=Ms, cy=Ls / 2, bev=0.02)                  # the bezel
    B(SCREEN, -1.12, Ls / 2 - 0.7, -0.2, 1.12, Ls / 2 + 0.7, -0.1, Ms, bev=0.06)                               # the screen (off), opaque
    B(CAB_BODY, -1.38, -0.05, -0.5, 1.38, Ls, -0.14, Ms, bev=0.0)                                              # the screen's back box
    B(CAB_BODY, -1.38, 5.2, 1.0, 1.38, 5.4, 1.4, M, bev=0.03)                                                 # the ledge under the marquee
    B('d8c7a2', -1.3, 5.42, 1.22, 1.3, 6.38, 1.36, M, bev=0.03, kind='neon')                                  # the marquee (lit; no art, no text)
    for (y0, y1, col) in ((5.62, 5.74, CAB_ACC), (5.82, 5.9, 'c9874a'), (5.98, 6.03, 'c9b26a')):              # sunset stripes across it
        B(col, -1.31, y0, 1.36, 1.31, y1, 1.38, M, bev=0.0)
    B(CAB_BODY, -1.38, 6.4, -1.6, 1.38, 6.6, 1.4, M, bev=0.03)                                                 # the top
    B(CAB_BODY, -1.38, 5.4, 1.05, 1.38, 6.4, 1.22, M, bev=0.0)                                                 # the marquee's back
    B(CAB_BODY, -1.38, 0.25, 0.78, 1.38, 6.4, 0.9, M, bev=0.0)                                                 # the bulkhead (closes the inside)
    cord = [(0.9, 0.13, -1.6), (0.9, 0.07, -1.8), (0.86, 0.05, -2.0), (0.74, 0.05, -2.18), (0.56, 0.05, -2.3), (0.36, 0.05, -2.36)]
    for a_, b_ in zip(cord, cord[1:]): rod(DARK, a_, b_, 0.045, M, segs=8)                                    # the power cord, lying on the floor
    for q in cord[1:-1]: ball(DARK, q[0], q[1], q[2], 0.045, M, segs=8, rings=5)
    B(DARK, 0.08, 0.0, -2.44, 0.36, 0.11, -2.28, M, bev=0.03)                                                   # its plug, on its side
def arcade_back(model='hx_arcadeBack', M=None):
    """the back panel drawn SHUT, its origin on the hinge (its bottom corner at -x), the leaf along +x, its face to -z: a
    vent near the top, a finger pull on the free edge"""
    M = M if M is not None else Matrix.Identity(4)
    w, h = 2.76, 6.13
    B(CAB_BODY, 0.0, 0.0, -0.12, w, h, 0.0, M, bev=0.03, model=model)
    for r in range(2):                                                                                       # two rows of round vent holes
        for k in range(7):
            cyl_z(DARK, -0.15, -0.11, 0.6 + k * 0.26, 5.2 + r * 0.3, 0.08, M, segs=10, model=model)
    cyl_z(CHROME, -0.17, -0.11, w - 0.3, 3.2, 0.1, M, segs=12, model=model)                                    # the cam lock
    B(DARK, w - 0.32, 3.14, -0.18, w - 0.28, 3.26, -0.16, M, bev=0.0, model=model)
    for (x, y) in ((0.2, 0.2), (w - 0.2, 0.2), (0.2, h - 0.2), (w - 0.2, h - 0.2)): cyl_z(CHROME, -0.15, -0.11, x, y, 0.05, M, segs=8, model=model)
HIDE['arcade'] = {
    'size': (3.0, 6.6, 3.55), 'hit': [(-1.5, 0, -1.72, 1.5, 6.6, 1.95)],
    'parts': [{'template': 'hx_arcadeBack', 'at': (-1.38, 0.26, -1.6), 'axis': (0, 1, 0), 'open_deg': 100}],
    'spots': [{'pose': 'stand', 'scale': 0.8, 'inside': (-1.35, 0.26, -1.56, 1.35, 6.38, 0.75), 'peek': (1.2, 4.2, -1.62), 'door': ['hx_arcadeBack']}],
}

# ---------------------------------------------------------------- the tub's curtain (hunt_house_props3's bathtub, 7 x 2.04 x 15)
TUBC = 'c9d3d6'
def _curtain(model, gathered, M=None):
    """the rod wall to wall over the tub's outer edge (x 3.4, y 7.7) and the curtain on it: drawn = one pleated sheet the
    tub's length from the rod to just inside the rim; open = gathered in folds at the foot end"""
    M = M if M is not None else Matrix.Identity(4)
    cyl_z(CHROME, -7.6, 7.6, 3.4, 7.75, 0.06, M, segs=10, model=model)
    for z0, z1 in ((-7.6, -7.52), (7.52, 7.6)): cyl_z(CHROME, z0, z1, 3.4, 7.75, 0.16, M, segs=14, model=model)   # the wall flanges
    z0, z1 = (-7.4, -6.2) if gathered else (-7.4, 7.4)
    amp, per = (0.3, 0.35) if gathered else (0.16, 1.1)
    n = int((z1 - z0) / per * 8)
    front = [(3.4 + amp * math.sin(2 * math.pi * (z - z0) / per) + 0.03, z) for z in (z0 + (z1 - z0) * i / n for i in range(n + 1))]
    back = [(x - 0.06, z) for (x, z) in front[::-1]]
    out = front + back
    loft(TUBC, [[(x, 2.25, z) for (x, z) in out], [(x, 7.62, z) for (x, z) in out]], M, bev=0.0, model=model)
    for i in range(0, n + 1, 4 if not gathered else 2):                                                        # the rings on the rod
        z = z0 + (z1 - z0) * i / n
        rod(CHROME, (3.4, 7.62, z), (3.4, 7.82, z), 0.03, M, segs=6, model=model)
def tub_curtain(model='hx_tubCurtain', M=None): _curtain(model, False, M)
def tub_curtain_open(model='hx_tubCurtainOpen', M=None): _curtain(model, True, M)
HIDE['tub'] = {   # (hunt_house_props3's 'bathtub' is the piece; this adds its curtain and its spot)
    'size': (7.0, 2.04, 15.0), 'hit': [(-3.5, 0, -7.5, 3.5, 2.04, 7.5)],
    'parts': [{'template': 'hx_tubCurtain', 'at': (0.0, 0.0, 0.0), 'swap': 'hx_tubCurtainOpen'}],
    'spots': [{'pose': 'lie', 'scale': 1.0, 'inside': (-2.4, 0.5, -6.2, 2.4, 1.9, 6.4), 'peek': (3.2, 2.2, 0.0), 'door': ['hx_tubCurtain']}],
}

# ---------------------------------------------------------------- the attic: an old wardrobe, a dress form, box stacks
ATTIC_W = {'size': (6.0, 7.6, 3.0), 'door_w': 2.93, 'door_h': 6.35}
def attic_wardrobe(M):
    """the attic's old wardrobe 6 x 7.6 x 3 (under the 8.5 the knee walls allow): dark wood carcass on turned bun feet, a
    moulded crown in two steps, a plinth rail, hollow behind its two panelled doors (templates)"""
    hw, hd = 3.0, 1.5
    for sx in (-1, 1):
        x0, x1 = (hw - 0.25, hw) if sx > 0 else (-hw, -hw + 0.25)
        B(WOODD, x0, 0.5, -hd, x1, 7.1, hd - 0.2, M, bev=0.05)
    B(WOODD, -hw - 0.15, 7.1, -hd - 0.08, hw + 0.15, 7.3, hd + 0.1, M, bev=0.06)                              # the crown, two steps
    B(WOOD2, -hw - 0.05, 7.3, -hd - 0.02, hw + 0.05, 7.6, hd + 0.02, M, bev=0.06)
    B(WOODD, -hw + 0.25, 0.5, -hd, hw - 0.25, 0.68, hd - 0.2, M, bev=0.02)                                    # the floor
    B(WOODD, -hw - 0.04, 0.5, hd - 0.2, hw + 0.04, 0.68, hd + 0.04, M, bev=0.03)                              # the plinth rail
    B(WOOD2, -hw + 0.25, 0.68, -hd, hw - 0.25, 7.1, -hd + 0.12, M, bev=0.02)                                  # the back
    cyl_x(CHROME, -hw + 0.25, hw - 0.25, 6.4, -0.6, 0.06, M, segs=10)                                         # an empty rail
    for sx in (-1, 1):
        for sz in (-1, 1): lathe(WOODD, [(0.0, 0.0), (0.2, 0.0), (0.3, 0.18), (0.22, 0.38), (0.28, 0.5), (0.0, 0.5)], M @ Tr(sx * (hw - 0.3), 0, sz * (hd - 0.3)), segs=14)
def attic_door_left(model='hx_atticDoorLeft', M=None):
    _panel_door(model, ATTIC_W['door_w'], ATTIC_W['door_h'], 0.18, WOOD2, WOODD, ATTIC_W['door_w'] - 0.3, M, handle_y=3.4, depth=0.08)
def attic_door_right(model='hx_atticDoorRight', M=None):
    _panel_door(model, -ATTIC_W['door_w'], ATTIC_W['door_h'], 0.18, WOOD2, WOODD, -ATTIC_W['door_w'] + 0.3, M, handle_y=3.4, depth=0.08)
HIDE['atticWardrobe'] = {
    'size': ATTIC_W['size'], 'hit': [(-3.0, 0, -1.5, 3.0, 7.6, 1.5)],
    'parts': [{'template': 'hx_atticDoorLeft', 'at': (-2.96, 0.72, 1.3), 'axis': (0, 1, 0), 'open_deg': -100},
              {'template': 'hx_atticDoorRight', 'at': (2.96, 0.72, 1.3), 'axis': (0, 1, 0), 'open_deg': 100}],
    'spots': [{'pose': 'stand', 'scale': 0.85, 'inside': (-2.7, 0.7, -1.35, 2.7, 6.3, 1.25), 'peek': (0.0, 4.5, 1.5), 'door': ['hx_atticDoorLeft', 'hx_atticDoorRight']}],
}

def dress_form(M):
    """a dress form 5.6 tall (decoration, no hide): a tripod of legs on small feet, a turned pole, an oval linen torso
    (hips, waist, bust, shoulders), a wooden neck cap"""
    for k in range(3):
        a = k * 2 * math.pi / 3 + math.pi / 2
        rod(WOODD, (0.0, 1.0, 0.0), (1.05 * math.cos(a), 0.14, 1.05 * math.sin(a)), 0.11, M, segs=10)
        ball(WOODD, 1.05 * math.cos(a), 0.14, 1.05 * math.sin(a), 0.16, M)
    _lathe_s(WOODD, [(0.0, 0.85), (0.24, 0.85), (0.24, 1.0), (0.17, 1.15), (0.13, 1.3), (0.13, 2.7), (0.0, 2.7)], M, segs=32)
    key = [(0.2, 2.6), (0.62, 2.68), (0.78, 3.0), (0.74, 3.25), (0.6, 3.6), (0.62, 3.85), (0.74, 4.15), (0.8, 4.45), (0.72, 4.72), (0.5, 4.9), (0.22, 5.0), (0.12, 5.02)]
    rings = []                                                                                               # (a Catmull-Rom curve through the
    P = [key[0]] + key + [key[-1]]                                                                           #  keys, four rings a step: no kinks)
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for f in (0.0, 0.25, 0.5, 0.75):
            rings.append(tuple(0.5 * (2 * p1[c] + (-p0[c] + p2[c]) * f + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * f * f
                                      + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * f ** 3) for c in (0, 1)))
    rings.append(key[-1])
    ell = lambda r, y: [(r * math.cos(2 * math.pi * k / 40), y, 0.72 * r * math.sin(2 * math.pi * k / 40)) for k in range(40)]   # (true ellipses)
    _loft_s('c9b9a4', [ell(r, y) for (r, y) in rings], M)
    _lathe_s(WOODD, [(0.0, 4.98), (0.22, 4.98), (0.2, 5.1), (0.17, 5.3), (0.21, 5.38), (0.24, 5.44), (0.2, 5.53), (0.12, 5.58), (0.0, 5.6)], M, segs=36)

def _carton(x, y, z, w, h, d, yaw, M, col):
    Mb = M @ Tr(x, y, z) @ Ry(D(yaw))
    B(col, -w / 2, 0.0, -d / 2, w / 2, h, d / 2, Mb, bev=0.06)
    B(DARK, -0.015, h - 0.01, -d / 2 + 0.05, 0.015, h + 0.004, d / 2 - 0.05, Mb, bev=0.0)                      # the flaps' seam
    B(TAPEB, -0.2, h - 0.01, -d / 2 - 0.015, 0.2, h + 0.015, d / 2 + 0.015, Mb, bev=0.005)                     # the tape along the seam
    for sz in (-1, 1): B(TAPEB, -0.2, h - 0.75, sz * d / 2 - (0.015 if sz < 0 else -0.015), 0.2, h, sz * d / 2 + (0.0 if sz < 0 else 0.0), Mb, bev=0.005)   # and down both faces
def box_stacks(M):
    """two stacks of old cartons with a body-wide gap between them (the gap spot): 3 and 4 boxes of differing sizes, a
    little out of square, the top box of the right stack a lidded one"""
    for (sx, rows) in ((-1, [(3.0, 2.2, 2.6, 4), (2.6, 1.8, 2.3, -6), (2.2, 1.6, 2.0, 9)]),
                       (1, [(2.8, 2.0, 2.6, -3), (2.8, 2.0, 2.4, 5), (2.0, 1.4, 1.8, -8), (1.6, 1.1, 1.5, 12)])):
        y = 0.0
        for i, (w, h, d, yaw) in enumerate(rows):
            _carton(sx * (1.3 + w / 2), y, 0.0, w, h, d, yaw, M, CARDB if i % 2 == 0 else CARDB2)
            y += h - 0.05                                                                                    # (each box seated into the one below)
HIDE['boxStacks'] = {'size': (8.6, 6.5, 2.6), 'hit': [(-4.35, 0, -1.4, -1.25, 5.6, 1.4), (1.25, 0, -1.4, 4.2, 6.5, 1.4)], 'parts': [],
                     'spots': [{'pose': 'stand', 'scale': 0.85, 'inside': (-1.2, 0.0, -1.2, 1.2, 5.4, 1.2), 'peek': (0.0, 4.6, 1.25), 'door': [], 'gap': True}]}

# ================================================================ the tables hunt-mode reads
DRAW_HIDE = {'wardrobeHide': wardrobe, 'baseRun': base_run, 'baseSink': base_sink, 'baseCorner': base_corner, 'baseBar': base_bar,
             'dresserHide': dresser, 'linenTower': linen, 'hamper': hamper, 'trunk': trunk, 'windowBench': bench,
             'wickerChest': wicker, 'storageCrate': crate, 'dishwasher': dishwasher,
             'poolBooth': booth, 'doghouse': doghouse, 'furnace': furnace, 'boiler': boiler, 'arcadeHide': arcade,
             'atticWardrobe': attic_wardrobe, 'dressForm': dress_form, 'boxStacks': box_stacks}
HIDE_KEYS = {'wardrobeHide': 'wardrobe', 'baseRun': 'baseRun', 'baseSink': 'baseSink', 'baseCorner': 'baseCorner', 'baseBar': 'baseBar',
             'dresserHide': 'dresser', 'linenTower': 'linen', 'hamper': 'hamper', 'trunk': 'trunk', 'windowBench': 'bench',
             'wickerChest': 'wicker', 'storageCrate': 'crate', 'dishwasher': 'dishwasher',
             'poolBooth': 'booth', 'doghouse': 'doghouse', 'furnace': 'furnace', 'boiler': 'boiler', 'arcadeHide': 'arcade',
             'atticWardrobe': 'atticWardrobe', 'boxStacks': 'boxStacks', 'tubCurtain': 'tub'}
TEMPLATES_HIDE = ('hx_wardrobeLeft', 'hx_wardrobeRight', 'hx_baseDoorLeft', 'hx_baseDoorRight', 'hx_barDoorLeft', 'hx_barDoorRight',
                  'hx_dresserDrawerLow', 'hx_linenDoor', 'hx_hamperLid', 'hx_trunkLid', 'hx_benchLid', 'hx_wickerLid', 'hx_crateLid', 'hx_dishDoor',
                  'hx_boothDoor', 'hx_arcadeBack', 'hx_tubCurtain', 'hx_tubCurtainOpen', 'hx_atticDoorLeft', 'hx_atticDoorRight')
assert not any(n[-1].isdigit() for n in TEMPLATES_HIDE + tuple(DRAW_HIDE)), 'a name ends in a digit'

def templates_hide():
    """every moving part, SHUT, at its own origin (its hinge or slide start)"""
    wardrobe_left(); wardrobe_right(); base_door_left(); base_door_right(); bar_door_left(); bar_door_right()
    dresser_drawer(); linen_door(); hamper_lid(); trunk_lid(); bench_lid(); wicker_lid(); crate_lid(); dishwasher_door()
    booth_door(); arcade_back(); tub_curtain(); tub_curtain_open(); attic_door_left(); attic_door_right()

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
