# THE HOUSE (HOUSE HUNT), the owner's play test, 29 Nov 2026: "can the toaster also have remodel? ... oven doesnt open,
# sink isnt hollow it should be able to fill up with water, water comes out above the faucet, sliding door isnt flush
# with the static door, fridge isnt hollow and you can only open top door ... can you make the piano better modeled with
# keys that work, and it can be playable?"  (main routed the modelling here; hunt-mode owns the systems and wires these)
#
# The vehicles session's file, kept apart from hunt-mode's hunt_house_props2.py: hunt-mode imports it.
#   draw functions, DRAW2 shape fn(M), model hp_furn, the same footprints and hit boxes as before:
#     toaster, stove (the oven: a real hollow cavity behind its door), sinkunit, basin (hollow bowls you can fill),
#     fridge (hollow, shelves; drawn at its real 8.5 studs: no SQUASH), piano (the case and the bench; keys apart)
#   templates3() draws the moving pieces, each SHUT, its origin on its pivot (the way hx_grilllid is):
#     hx_toast, hx_ovendoor, hx_fridgetop, hx_fridgebottom, hx_slide2 + hx_slidefixed, hx_keyw, hx_keyb
#   tables for the wiring: TOASTER, OVEN, SINK, BASIN, FRIDGE, SLIDE, PIANO (pivots, axes, angles, travel, the spout tip
#   where the water starts, the bowl's fill box, every key's pivot and note)
# Style: crafted low poly in the house's own palette: shaped silhouettes (lofted rounded bodies, hollow tubs, framed
# doors), one-facet chamfers, flat colours; no box assemblies where a shape reads.
import math
import bmesh
from mathutils import Matrix, Vector
import arenakit as K
from arenakit import Tr, Ry, Rx, Rz
from hunt_house_props import WHITE, OFFWHITE, DARK, STEEL, CHROME, KICK, SLATE, CAB, CABDOOR, APPLIANCE

D = math.radians
MODEL = 'hp_furn'
SEAT, WORKTOP = 1.5, 3.2
GLASSC = 'b8d4dc'

# ---------------------------------------------------------------- helpers
def B(col, x0, y0, z0, x1, y1, z1, M, bev=0.06, kind='plastic', model=MODEL, soft=False):
    K.B(model, col, x0, y0, z0, x1, y1, z1, bev=bev, kind=kind, segs=2 if soft else 1, flat=not soft, M=M)

def cyl(col, x, y0, z, r, h, M, segs=16, bev=0.03, r2=None, kind='plastic', model=MODEL):
    K.cyl(model, col, x, y0, z, r, h, segs=segs, bev=bev, kind=kind, r2=r2, M=M)

def cyl_x(col, x0, x1, y, z, r, M, segs=16, bev=0.02, model=MODEL, kind='plastic'):
    """a cylinder along x from x0 to x1"""
    K.cyl(model, col, 0, 0, 0, r, x1 - x0, segs=segs, bev=bev, kind=kind, M=M @ Tr(x0, y, z) @ Rz(D(-90)))

def cyl_z(col, z0, z1, x, y, r, M, segs=16, bev=0.02, model=MODEL, kind='plastic'):
    """a cylinder along z from z0 to z1"""
    K.cyl(model, col, 0, 0, 0, r, z1 - z0, segs=segs, bev=bev, kind=kind, M=M @ Tr(x, y, z0) @ Rx(D(90)))

def rod(col, a, b, r, M, segs=8, model=MODEL, kind='plastic'):
    a, b = Vector(a), Vector(b)
    d = b - a
    q = Vector((0, 1, 0)).rotation_difference(d.normalized())
    K.cyl(model, col, 0, 0, 0, r, d.length, segs=segs, bev=0.0, kind=kind, M=M @ Tr(*a) @ q.to_matrix().to_4x4())

def ball(col, x, y, z, r, M, segs=12, rings=8, model=MODEL, kind='plastic'):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=r)
    K.put(model, kind, col, bm, M @ Tr(x, y, z))

def rr(w, d, r, n=4):
    """a rounded rectangle's outline, w across u, d across v, centred, counter-clockwise from the +u+v corner"""
    r = max(0.0, min(r, w / 2 - 1e-3, d / 2 - 1e-3))
    hw, hd = w / 2 - r, d / 2 - r
    pts = []
    for (su, sv, a0) in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for k in range(n + 1):
            a = D(a0 + 90 * k / n)
            pts.append((su * hw + r * math.cos(a), sv * hd + r * math.sin(a)))
    return pts

def ring_xz(w, d, r, y, cx=0.0, cz=0.0, n=4): return [(cx + u, y, cz + v) for (u, v) in rr(w, d, r, n)]
def ring_xy(w, h, r, z, cx=0.0, cy=0.0, n=4): return [(cx + u, cy + v, z) for (u, v) in rr(w, h, r, n)]
def ring_yz(h, d, r, x, cy=0.0, cz=0.0, n=4): return [(x, cy + u, cz + v) for (u, v) in rr(h, d, r, n)]

def loft(col, rings, M, bev=0.04, kind='plastic', closed=False, caps=True, model=MODEL, sharp=0.6):
    """a solid (or a closed tube when closed) through rings of the same count; one-facet chamfers where faces meet hard"""
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    n, m = len(rings[0]), len(vs)
    for i in range(m if closed else m - 1):
        A_, B_ = vs[i], vs[(i + 1) % m]
        for j in range(n):
            bm.faces.new((A_[j], A_[(j + 1) % n], B_[(j + 1) % n], B_[j]))
    if not closed and caps:
        bm.faces.new(vs[0][::-1]); bm.faces.new(vs[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bev: K.bevel(bm, bev, 1, sharp=sharp)
    for e in bm.edges: e.smooth = False
    K.put(model, kind, col, bm, M)

def frame_xy(col, w, h, r_out, w_in, h_in, r_in, z0, z1, M, cx=0.0, cy=0.0, icx=None, icy=None, bev=0.03, model=MODEL, n=3):
    """a flat frame in the x-y plane, z0..z1 thick: a rounded outer outline round a rounded hole"""
    icx = cx if icx is None else icx; icy = cy if icy is None else icy
    o0, o1 = ring_xy(w, h, r_out, z0, cx, cy, n), ring_xy(w, h, r_out, z1, cx, cy, n)
    i1, i0 = ring_xy(w_in, h_in, r_in, z1, icx, icy, n), ring_xy(w_in, h_in, r_in, z0, icx, icy, n)
    loft(col, [o0, o1, i1, i0], M, bev=bev, closed=True, model=model)

def lathe(col, prof, M, segs=20, kind='plastic', model=MODEL):
    """a turned solid round +y: prof [(radius, y)], bottom to top"""
    bm = bmesh.new()
    rings = []
    for r, h in prof:
        if r < 1e-5: rings.append([bm.verts.new((0, h, 0))])
        else: rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / segs), h, r * math.sin(2 * math.pi * i / segs))) for i in range(segs)])
    for a_, b_ in zip(rings, rings[1:]):
        for i in range(segs):
            j = (i + 1) % segs
            if len(a_) > 1 and len(b_) > 1: bm.faces.new((a_[i], a_[j], b_[j], b_[i]))
            elif len(a_) > 1: bm.faces.new((a_[i], a_[j], b_[0]))
            elif len(b_) > 1: bm.faces.new((a_[0], b_[j], b_[i]))
    if len(rings[0]) > 1: bm.faces.new(rings[0][::-1])
    if len(rings[-1]) > 1: bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for e in bm.edges: e.smooth = False
    K.put(model, kind, col, bm, M)

def extrude_x(col, prof, x0, x1, M, bev=0.04, model=MODEL, kind='plastic'):
    """a side profile [(z, y)] pushed across x from x0 to x1 (toy_cars.extrude_zy, flat colour, one-facet chamfers)"""
    import toy_cars
    toy_cars.extrude_zy(model, col, prof, x0, x1, M, bev=bev, kind=kind)

# ================================================================ 1. the toaster
# 2.0 x 1.3 x 1.2 (as before), front +z: a rounded loaf of a body on a dark foot, a chrome waist band, two slots with
# chrome rims on top along z at x -0.4 / +0.4, the lever in its track and a browning dial on the +x end, a crumb tray
TOASTER_COLS = dict(body='e9e2d4', dark='45484d', chrome='c9ccce', crust='a86a35', crumb='dcae6a')
TOASTER = {
    'slots': [(-0.4, 0.42, 0.0), (0.4, 0.42, 0.0)],    # where hx_toast's origin sits DOWN (its top just under the slot)
    'pop': 0.5,                                        # up by this much when it pops (0.47 of toast shows)
    'lever': (1.13, 0.85, -0.05),                      # the lever's knob (moves down 0.45 when it's pushed)
    'lever_travel': 0.45,
}

def toaster(M):
    c = TOASTER_COLS
    loft(c['dark'], [ring_xz(1.86, 1.06, 0.3, 0.0), ring_xz(1.92, 1.12, 0.33, 0.1)], M, bev=0.02)
    rings = [ring_xz(1.9, 1.1, 0.33, 0.08), ring_xz(2.0, 1.2, 0.38, 0.35), ring_xz(2.0, 1.2, 0.38, 0.95),
             ring_xz(1.94, 1.14, 0.36, 1.1), ring_xz(1.8, 1.02, 0.3, 1.19), ring_xz(1.62, 0.86, 0.24, 1.235)]
    loft(c['body'], rings, M, bev=0.0)
    loft(c['chrome'], [ring_xz(2.03, 1.23, 0.39, 0.5), ring_xz(2.03, 1.23, 0.39, 0.6)], M, bev=0.01, caps=True)   # the waist band
    for x in (-0.4, 0.4):
        loft(c['dark'], [ring_xz(0.27, 0.9, 0.1, 1.2, cx=x), ring_xz(0.27, 0.9, 0.1, 1.252, cx=x)], M, bev=0.0)      # the slot
        loft(c['chrome'], [ring_xz(0.42, 1.04, 0.16, 1.215, cx=x), ring_xz(0.42, 1.04, 0.16, 1.265, cx=x),
                           ring_xz(0.28, 0.91, 0.1, 1.265, cx=x), ring_xz(0.28, 0.91, 0.1, 1.215, cx=x)], M, bev=0.01, closed=True)
    # the lever: its track on the +x end and a rounded paddle knob
    loft(c['dark'], [ring_yz(0.9, 0.16, 0.07, 0.99, cy=0.6, cz=-0.05), ring_yz(0.9, 0.16, 0.07, 1.03, cy=0.6, cz=-0.05)], M, bev=0.0)
    lx, ly, lz = TOASTER['lever']
    loft(c['dark'], [ring_yz(0.14, 0.3, 0.06, 1.0, cy=ly, cz=lz), ring_yz(0.16, 0.34, 0.07, 1.16, cy=ly, cz=lz),
                     ring_yz(0.12, 0.28, 0.05, 1.24, cy=ly, cz=lz)], M, bev=0.0)
    # the browning dial (a knurled knob with a pointer) and a cancel button
    cyl_x(c['chrome'], 0.99, 1.08, 0.38, 0.3, 0.15, M, segs=14)
    cyl_x(c['dark'], 1.08, 1.15, 0.38, 0.3, 0.12, M, segs=8)
    B(c['body'], 1.14, 0.37, 0.24, 1.17, 0.48, 0.36, M, bev=0.0)
    cyl_x(c['chrome'], 0.99, 1.05, 0.38, -0.32, 0.07, M, segs=10)
    # the crumb tray's lip at the front foot
    B(c['dark'], -0.6, 0.1, 0.55, 0.6, 0.2, 0.63, M, bev=0.02)

def toast(model='hx_toast', M=None):
    """hx_toast: a slice standing in a slot (thin along x), its origin at its bottom middle; 0.82 along z, 0.78 tall"""
    M = M if M is not None else Matrix.Identity(4)
    c = TOASTER_COLS
    prof = [(-0.41, 0.0), (0.41, 0.0), (0.42, 0.55), (0.37, 0.67), (0.25, 0.75), (0.0, 0.78), (-0.25, 0.75), (-0.37, 0.67), (-0.42, 0.55)]
    extrude_x(c['crust'], prof, -0.08, 0.08, M, bev=0.03, model=model)
    inner = [(z * 0.84, 0.06 + y * 0.84) for (z, y) in prof]
    for sx in (-1, 1):
        x0, x1 = (0.08, 0.095) if sx > 0 else (-0.095, -0.08)
        extrude_x(c['crumb'], inner, x0, x1, M, bev=0.0, model=model)

# ================================================================ 2. the oven (the 'stove' kind: a range, 5 x 4, the hob at the worktop)
# A real cavity behind the door (charcoal enamel, two wire racks, a lamp), the door its own piece hinged on its bottom
# edge with a big window, a bar handle; the hob's four burners under cast grates; a backguard with the knobs; the hood
# and its chimney over it as before.
OVEN_COLS = dict(body='4f5359', enamel='34373c', trim='c9ccce', hob='3e4146', grate='2f3236', glass='3a4650', lamp='f3e3c0')
OVEN = {
    'hinge': (0.0, 0.62, 1.86),        # the door's hinge line (local x through here), its bottom front edge
    'axis': (1, 0, 0), 'open_deg': 88,  # open: hinge * CFrame.Angles(math.rad(88), 0, 0) (the top swings out and down)
    'cavity': (-2.15, 0.66, -1.65, 2.15, 2.32, 1.72),   # the hollow inside (climb in)
    'racks': (1.15, 1.75),
    'lamp': (1.6, 2.2, -1.5),
}

def stove(M):
    c = OVEN_COLS
    x0, x1, z0, z1 = -2.5, 2.5, -2.0, 1.86
    B(KICK, -2.45, 0, -1.7, 2.45, 0.35, 1.5, M, bev=0.03)
    # the carcass round the cavity: sides, floor, roof, back (its inner faces are the cavity's walls)
    for (a, b) in ((x0, -2.15), (2.15, x1)): B(c['body'], a, 0.35, z0, b, 2.85, z1, M, bev=0.05)
    B(c['enamel'], -2.15, 0.35, z0, 2.15, 0.66, z1 - 0.02, M, bev=0.02)
    B(c['enamel'], -2.15, 2.32, z0, 2.15, 2.85, z1 - 0.02, M, bev=0.02)
    B(c['enamel'], -2.15, 0.66, z0, 2.15, 2.32, -1.65, M, bev=0.02)
    for (a, b) in ((-2.16, -2.12), (2.12, 2.16)): B(c['enamel'], a, 0.66, -1.65, b, 2.32, 1.7, M, bev=0.0)   # the side liners
    # the front frame round the opening, and the trim strip over it
    frame_xy(c['body'], 5.0, 2.5, 0.1, 4.3, 1.66, 0.08, 1.8, 1.86, M, cy=1.6, icy=1.49, bev=0.02)
    B(c['trim'], -2.45, 2.62, 1.8, 2.45, 2.7, 1.9, M, bev=0.02)
    # racks: wire frames with rods along z, on runners
    for y in OVEN['racks']:
        for (a, b) in (((-2.08, y, -1.55), (2.08, y, -1.55)), ((-2.08, y, 1.55), (2.08, y, 1.55)),
                       ((-2.08, y, -1.55), (-2.08, y, 1.55)), ((2.08, y, -1.55), (2.08, y, 1.55))):
            rod(c['trim'], a, b, 0.035, M, segs=6)
        for k in range(9):
            x = -1.8 + k * 0.45
            rod(c['trim'], (x, y, -1.55), (x, y, 1.55), 0.025, M, segs=5)
        for sx in (-1, 1): B(c['enamel'], sx * 2.12 - 0.04, y - 0.1, -1.6, sx * 2.12 + 0.04, y - 0.04, 1.6, M, bev=0.0)
    B(c['lamp'], 1.45, 2.26, -1.62, 1.75, 2.32, -1.42, M, bev=0.01, kind='neon')
    # the hob: a dark glass-black top, four burners (a steel dish, a dark cap) under two cast grates
    B(c['hob'], x0, 2.85, z0, x1, WORKTOP, 1.9, M, bev=0.06)
    for (x, z) in ((-1.2, -0.85), (1.2, -0.85), (-1.2, 0.85), (1.2, 0.85)):
        cyl(c['trim'], x, WORKTOP, z, 0.46, 0.05, M, segs=16, bev=0.01)
        cyl(c['grate'], x, WORKTOP + 0.05, z, 0.3, 0.1, M, segs=14, bev=0.02)
    for sx in (-1, 1):
        gx0, gx1 = (0.15, 2.4) if sx > 0 else (-2.4, -0.15)
        y = WORKTOP + 0.2
        for (a, b) in (((gx0, y, -1.75), (gx1, y, -1.75)), ((gx0, y, 1.75), (gx1, y, 1.75)), ((gx0, y, -1.75), (gx0, y, 1.75)), ((gx1, y, -1.75), (gx1, y, 1.75)),
                       (((gx0 + gx1) / 2, y, -1.75), ((gx0 + gx1) / 2, y, 1.75)), ((gx0, y, 0.0), (gx1, y, 0.0))):
            rod(c['grate'], a, b, 0.06, M, segs=6)
        for (x, z) in ((sx * 1.2, -0.85), (sx * 1.2, 0.85)):
            for (dx, dz) in ((1, 1), (1, -1)):
                rod(c['grate'], (x - 0.45 * dx, y, z - 0.45 * dz), (x + 0.45 * dx, y, z + 0.45 * dz), 0.045, M, segs=5)
        for (gx, gz) in ((gx0, -1.75), (gx1, -1.75), (gx0, 1.75), (gx1, 1.75)):
            rod(c['grate'], (gx, WORKTOP, gz), (gx, y, gz), 0.05, M, segs=5)
    # the backguard: a raised panel at the back with the four knobs and a blank display
    extrude_x(c['body'], [(-2.0, 3.2), (-1.55, 3.2), (-1.6, 3.95), (-2.0, 4.1)], x0, x1, M, bev=0.04)
    for x in (-1.8, -1.0, 1.0, 1.8):
        K.cyl(MODEL, c['trim'], 0, 0, 0, 0.17, 0.14, segs=14, bev=0.03, M=M @ Tr(x, 3.58, -1.58) @ Rx(D(90)))
        B(c['grate'], x - 0.03, 3.58, -1.46, x + 0.03, 3.72, -1.42, M, bev=0.0)
    B(c['glass'], -0.5, 3.45, -1.585, 0.5, 3.75, -1.55, M, bev=0.02)
    # the hood (2.3 over the hob) and its chimney, as before but shaped: a sloped canopy
    extrude_x(APPLIANCE, [(-2.0, 5.5), (0.25, 5.5), (0.25, 5.75), (-0.6, 6.6), (-2.0, 6.6)], -2.5, 2.5, M, bev=0.06)
    B(SLATE, -2.3, 5.45, -1.8, 2.3, 5.5, 0.1, M, bev=0.0)
    B(APPLIANCE, -1.1, 6.6, -2.0, 1.1, 8.0, -0.8, M, bev=0.06)

def oven_door(model='hx_ovendoor', M=None):
    """hx_ovendoor: drawn SHUT in its own frame: the hinge line on local x through the origin (the door's bottom front edge),
    the door rising up +y to 1.92, 4.6 wide, 0.22 thick toward +z; a framed window, an inner liner, a bar handle"""
    M = M if M is not None else Matrix.Identity(4)
    c = OVEN_COLS
    frame_xy(c['body'], 4.6, 1.92, 0.12, 3.1, 0.95, 0.12, 0.0, 0.2, M, cy=0.96, icy=0.98, bev=0.03, model=model)
    B(c['glass'], -1.6, 0.48, 0.04, 1.6, 1.48, 0.16, M, bev=0.01, kind='glass', model=model)                # the window
    frame_xy(c['enamel'], 4.2, 1.66, 0.08, 3.1, 0.95, 0.1, -0.06, 0.0, M, cy=0.96, icy=0.98, bev=0.0, model=model)   # the inner liner
    B(c['trim'], -1.65, 1.58, 0.2, 1.65, 1.62, 0.22, M, bev=0.0, model=model)                              # a trim line
    for x in (-1.9, 1.9): rod(c['trim'], (x, 1.68, 0.2), (x, 1.68, 0.48), 0.06, M, segs=8, model=model)     # the handle's posts
    cyl_x(c['trim'], -2.05, 2.05, 1.68, 0.5, 0.075, M, segs=12, model=model)                               # the handle bar

# ================================================================ 3. the sinks: hollow bowls, a spout that pours where you see it
SINK_COLS = dict(top='d9d4ca', bowl='b9bfc4', drain='4a4e54', tap=CHROME)
SINK_ZC = -0.15                                    # the bowl's centre (toward the back a little, the tap behind it)
SINK = {
    'spout': (0.0, 4.08, -0.66),                   # the gooseneck's tip: the water starts here, pouring straight down
    'spout_dir': (0, -1, 0),
    'bowl': (-2.2, 2.28, SINK_ZC - 0.9, 2.2, 3.22, SINK_ZC + 0.9),   # the inside of the bowl (fill box: water to 3.0 looks full)
    'full': 3.0, 'drain': (0.0, 2.28, SINK_ZC),
}

def _tub(col, cx, cz, out_w, out_d, lip_w, lip_d, in_w, in_d, y_top, y_lip, y_bot_out, y_bot_in, M, r_out=0.35, r_lip=0.45,
         r_in=0.28, taper=0.2, model=MODEL):
    """a hollow sink tub dropped in a worktop: a lip on the top (y_lip) over a hole of out_w x out_d, its walls down to
    y_bot_out outside and y_bot_in inside (a real bowl, one closed mesh)"""
    rings = [ring_xz(out_w - taper, out_d - taper, r_out * 0.85, y_bot_out, cx, cz),
             ring_xz(out_w, out_d, r_out, y_top - 0.02, cx, cz),
             ring_xz(lip_w, lip_d, r_lip, y_top + 0.005, cx, cz),
             ring_xz(lip_w, lip_d, r_lip, y_lip, cx, cz),
             ring_xz(in_w + 0.06, in_d + 0.06, r_in + 0.03, y_lip, cx, cz),
             ring_xz(in_w, in_d, r_in, y_top + 0.02, cx, cz),
             ring_xz(in_w - taper, in_d - taper, r_in * 0.8, y_bot_in, cx, cz)]
    loft(col, rings, M, bev=0.0, model=model)

def _top_with_hole(col, x0, x1, z0, z1, y0, y1, hw, hd, cx, cz, r, M, n=4, model=MODEL):
    """a worktop slab with a rounded hole for a bowl, one closed ring of a solid: each of the hole's corner arcs is paired
    with its corner of the slab (the arc's first half runs along one side to the corner, its second half on along the
    next), so the slab keeps its square corners"""
    hole = rr(hw * 2, hd * 2, r, n)
    out = []
    for ci, ((su, sv), (X, Z)) in enumerate(zip(((1, 1), (-1, 1), (-1, -1), (1, -1)), ((x1, z1), (x0, z1), (x0, z0), (x1, z0)))):
        ccx, ccz = cx + su * (hw - r), cz + sv * (hd - r)
        start, end = ((X, ccz), (ccx, Z)) if ci % 2 == 0 else ((ccx, Z), (X, ccz))
        for k in range(n + 1):
            s = k / n
            if s <= 0.5: u = s / 0.5; out.append((start[0] + (X - start[0]) * u, start[1] + (Z - start[1]) * u))
            else: u = (s - 0.5) / 0.5; out.append((X + (end[0] - X) * u, Z + (end[1] - Z) * u))
    rings = [[(x, y0, z) for (x, z) in out], [(x, y1, z) for (x, z) in out],
             [(cx + u, y1, cz + v) for (u, v) in hole], [(cx + u, y0, cz + v) for (u, v) in hole]]
    loft(col, rings, M, bev=0.03, closed=True, model=model)

def tube(col, path, r, M, n=10, model=MODEL, kind='plastic'):
    """a smooth tube swept along a path of points (rings square to the path), its ends capped"""
    rings = []
    for i, p in enumerate(path):
        p = Vector(p)
        if i == 0: tg = Vector(path[1]) - p
        elif i == len(path) - 1: tg = p - Vector(path[-2])
        else: tg = Vector(path[i + 1]) - Vector(path[i - 1])
        tg.normalize()
        ref = Vector((1, 0, 0)) if abs(tg.x) < 0.9 else Vector((0, 0, 1))
        u = tg.cross(ref).normalized(); v = tg.cross(u).normalized()
        rings.append([tuple(p + r * (math.cos(2 * math.pi * k / n) * u + math.sin(2 * math.pi * k / n) * v)) for k in range(n)])
    loft(col, rings, M, bev=0.0, model=model, kind=kind)

def _gooseneck(col, base, top_y, reach, M, r=0.08, model=MODEL):
    """a chrome gooseneck: a column up from base (x, y, z) to top_y, one smooth arc forward by reach (+z), a short
    nozzle pointing down; returns the spout tip (where the water starts)"""
    bx, by, bz = base
    cyl(col, bx, by, bz, 0.26, 0.08, M, segs=16, bev=0.02, model=model)                      # the deck plate
    cyl(col, bx, by + 0.08, bz, 0.13, top_y - by - 0.3, M, segs=14, bev=0.02, model=model)   # the column
    R = reach / 2
    path = [(bx, top_y - 0.4, bz)] + [(bx, top_y + R * math.sin(D(a)), bz + R - R * math.cos(D(a))) for a in range(0, 181, 12)]
    path += [(bx, top_y - 0.12, bz + reach)]
    tube(col, path, r, M, n=12, model=model)
    cyl(col, bx, top_y - 0.32, bz + reach, r * 1.3, 0.22, M, segs=14, bev=0.02, model=model)  # the nozzle
    return (bx, top_y - 0.32, bz + reach)

def sinkunit(M):
    c = SINK_COLS
    zc = SINK_ZC
    B(KICK, -6, 0, -1.6, 6, 0.35, 1.4, M, bev=0.03)
    # the cabinet: full height either side, low under the bowl (the bowl hangs in the gap), the doors over the front
    for (a, b) in ((-6, -3.0), (3.0, 6)): B(CAB, a, 0.35, -2, b, 2.85, 1.55, M, bev=0.04)
    B(CAB, -3.0, 0.35, -2, 3.0, 1.9, 1.55, M, bev=0.04)
    for (a, b) in ((-5.85, -3.05), (-2.95, -0.05), (0.05, 2.95), (3.05, 5.85)):
        B(CABDOOR, a, 0.5, 1.55, b, 2.72, 1.68, M, bev=0.05)
        B(CAB, a + 0.25, 0.75, 1.68, b - 0.25, 2.47, 1.74, M, bev=0.05)                   # a raised panel
        hx = b - 0.35 if a < 0 else a + 0.35
        B(STEEL, hx - 0.05, 1.9, 1.74, hx + 0.05, 2.45, 1.86, M, bev=0.02)
    # the worktop with its hole, the tub dropped in, the drain
    hw, hd = 2.42, 1.12
    _top_with_hole(c['top'], -6, 6, -2, 2, 2.85, WORKTOP, hw, hd, 0.0, zc, 0.35, M)
    _tub(c['bowl'], 0.0, zc, hw * 2, hd * 2, hw * 2 + 0.4, hd * 2 + 0.4, 4.4, 1.8, WORKTOP, WORKTOP + 0.07, 2.18, 2.28, M)
    cyl(c['drain'], 0.0, 2.28, zc, 0.22, 0.025, M, segs=14, bev=0.0)
    cyl(c['bowl'], 0.0, 2.285, zc, 0.1, 0.03, M, segs=10, bev=0.0)
    # the gooseneck and its lever
    tip = _gooseneck(c['tap'], (0.0, WORKTOP, -1.66), 4.4, 1.0, M)
    rod(c['tap'], (0.12, 3.9, -1.66), (0.5, 4.02, -1.62), 0.05, M, segs=8)
    ball(c['tap'], 0.52, 4.03, -1.62, 0.07, M)

def basin(M):
    """the bathroom's pedestal basin (4 x 3, its rim at the worktop height): a ceramic bowl, hollow, on a turned pedestal,
    a short mixer at the back"""
    bc = WHITE
    zc = 0.15
    rings = [ring_xz(2.4, 1.7, 0.6, 2.35, 0, zc), ring_xz(3.6, 2.6, 0.85, 2.9, 0, zc), ring_xz(3.95, 2.95, 0.95, WORKTOP, 0, zc - 0.05),
             ring_xz(3.95, 2.95, 0.95, WORKTOP + 0.06, 0, zc - 0.05), ring_xz(3.2, 1.95, 0.75, WORKTOP + 0.06, 0, zc + 0.3),
             ring_xz(3.1, 1.85, 0.72, WORKTOP + 0.02, 0, zc + 0.3), ring_xz(2.1, 1.1, 0.48, 2.68, 0, zc + 0.3)]
    loft(bc, rings, M, bev=0.0)
    cyl(SINK_COLS['drain'], 0, 2.68, zc + 0.3, 0.15, 0.02, M, segs=12, bev=0.0)
    lathe(bc, [(0.0, 0.0), (0.72, 0.0), (0.7, 0.18), (0.5, 0.5), (0.4, 1.3), (0.48, 2.0), (0.7, 2.45), (0.0, 2.45)], M @ Tr(0, 0, -0.1), segs=18)
    # the mixer: a short column on the back deck, the spout forward, a lever on top
    cyl(CHROME, 0, WORKTOP + 0.06, -1.05, 0.17, 0.06, M, segs=14, bev=0.01)
    cyl(CHROME, 0, WORKTOP + 0.12, -1.05, 0.12, 0.5, M, segs=12, bev=0.02)
    rod(CHROME, (0, 3.72, -1.02), (0, 3.68, -0.55), 0.07, M, segs=10)
    cyl(CHROME, 0, 3.56, -0.52, 0.08, 0.14, M, segs=10, bev=0.01)
    rod(CHROME, (0, 3.84, -1.05), (0, 4.0, -1.42), 0.045, M, segs=8)
BASIN = {
    'spout': (0.0, 3.55, -0.52), 'spout_dir': (0, -1, 0),
    'bowl': (-1.5, 2.68, -0.35, 1.5, 3.24, 0.95), 'full': 3.05, 'drain': (0.0, 2.68, 0.45),
}

# ================================================================ 4. the fridge: hollow, two doors
# 6 x 8.5 x 5 at its real height (the layout's SQUASH of the old 12-stud fridge is dropped for it): a white shell open
# at the front, a freezer over the fridge, glass shelves and crisper drawers, a lamp; two doors hinged at the front -x
# edge (the side the old upper door swung from), each with its liner, bins and a bar handle on the +x side
FRIDGE_COLS = dict(body=APPLIANCE, liner='f3f2ee', gasket='9a9da1', shelf='cfe3ea', trim='dcdad3', bin='d6e6ea', handle=STEEL, grille='5a5e64')
FRIDGE = {
    'size': (6, 8.5, 5),
    'axis': (0, 1, 0), 'open_deg': -100,          # open: hinge * CFrame.Angles(0, math.rad(-100), 0), as HuntProps swings it
    'top': {'template': 'hx_fridgetop', 'hinge': (-3.0, 5.86, 2.2), 'size': (6.0, 2.58, 0.36)},
    'bottom': {'template': 'hx_fridgebottom', 'hinge': (-3.0, 0.46, 2.2), 'size': (6.0, 5.34, 0.36)},
    'inside': (-2.72, 0.5, -2.2, 2.72, 8.2, 2.2),  # the hollow (freezer over 6.0, fridge under 5.75)
    'lamp': (0.0, 5.45, -0.6),
}

def fridge(M):
    c = FRIDGE_COLS
    W, H, z0, zf = 3.0, 8.5, -2.5, 2.2
    for (a, b) in ((-W, -2.72), (2.72, W)): B(c['body'], a, 0, z0, b, H, zf, M, bev=0.12)        # the sides
    B(c['body'], -2.72, H - 0.28, z0, 2.72, H, zf, M, bev=0.08)                                    # the top
    B(c['body'], -2.72, 0, z0, 2.72, 0.46, zf, M, bev=0.05)                                         # the floor
    B(c['body'], -2.72, 0.46, z0, 2.72, H - 0.28, -2.2, M, bev=0.02)                                # the back
    B(c['grille'], -2.6, 0.08, zf - 0.02, 2.6, 0.38, zf + 0.06, M, bev=0.02)                        # the kick grille
    for k in range(6): B(c['body'], -2.4 + k * 0.96, 0.12, zf + 0.06, -2.1 + k * 0.96, 0.34, zf + 0.08, M, bev=0.0)
    # the liner's walls inside (a whiter skin off the shell's inner faces)
    for (a, b) in ((-2.72, -2.68), (2.68, 2.72)): B(c['liner'], a, 0.46, -2.2, b, H - 0.28, zf - 0.04, M, bev=0.0)
    B(c['liner'], -2.68, 0.46, -2.2, 2.68, H - 0.28, -2.16, M, bev=0.0)
    # the freezer/fridge divider, with a front trim
    B(c['trim'], -2.68, 5.75, -2.16, 2.68, 6.0, zf - 0.02, M, bev=0.04)
    # the freezer: one wire shelf
    for k in range(8):
        x = -2.4 + k * 0.686
        rod(STEEL, (x, 7.05, -2.05), (x, 7.05, 1.6), 0.025, M, segs=5)
    rod(STEEL, (-2.6, 7.05, 1.6), (2.6, 7.05, 1.6), 0.035, M, segs=6)
    # the fridge: glass shelves with white front trims (they stop short of the door's bins), two crisper drawers
    for y in (2.35, 3.55, 4.65):
        B(c['shelf'], -2.66, y, -2.12, 2.66, y + 0.08, 1.5, M, bev=0.01, kind='glass')
        B(c['trim'], -2.66, y - 0.06, 1.42, 2.66, y + 0.12, 1.55, M, bev=0.02)
    for (a, b) in ((-2.62, -0.06), (0.06, 2.62)):
        loft(c['bin'], [ring_xz(b - a, 3.6, 0.15, 0.5, (a + b) / 2, -0.35), ring_xz(b - a, 3.6, 0.15, 1.55, (a + b) / 2, -0.35)], M, bev=0.02, kind='glass')
        B(c['trim'], a + 0.1, 1.15, 1.45, b - 0.1, 1.55, 1.55, M, bev=0.03)                         # the drawer's front
    B('f6ecd4', -0.5, 5.6, -1.2, 0.5, 5.75, -0.2, M, bev=0.03, kind='neon')                        # the lamp under the divider

def _fridge_door(model, h, bins, handle, M=None):
    """a fridge door drawn SHUT: its origin on the hinge (the door's bottom at the -x edge, the shell's front face), the
    door along +x to 6.0, up to h, 0.36 thick outward (+z); inside, the gasket, the liner and the bins"""
    M = M if M is not None else Matrix.Identity(4)
    c = FRIDGE_COLS
    loft(c['body'], [ring_xy(5.96, h - 0.04, 0.22, 0.04, 3.0, h / 2), ring_xy(5.96, h - 0.04, 0.22, 0.32, 3.0, h / 2),
                     ring_xy(5.84, h - 0.16, 0.18, 0.37, 3.0, h / 2)], M, bev=0.0, model=model)
    frame_xy(c['gasket'], 5.7, h - 0.3, 0.15, 5.2, h - 0.8, 0.12, -0.06, 0.04, M, cx=3.0, cy=h / 2, bev=0.0, model=model)
    B(c['liner'], 0.45, 0.4, -0.08, 5.55, h - 0.4, 0.02, M, bev=0.02, model=model)
    for y in bins:                                                                                     # the door's bins
        loft(c['bin'], [ring_xz(4.8, 0.5, 0.1, y, 3.0, -0.33), ring_xz(4.8, 0.5, 0.1, y + 0.55, 3.0, -0.33)], M, bev=0.01, kind='glass', model=model)
        B(c['trim'], 0.6, y + 0.45, -0.62, 5.4, y + 0.6, -0.54, M, bev=0.02, model=model)
    y0, y1 = handle
    for y in (y0, y1): rod(c['handle'], (5.45, y, 0.36), (5.45, y, 0.62), 0.07, M, segs=8, model=model)
    loft(c['handle'], [ring_xz(0.2, 0.16, 0.06, y0 - 0.12, 5.45, 0.66), ring_xz(0.2, 0.16, 0.06, y1 + 0.12, 5.45, 0.66)], M, bev=0.02, model=model)

def fridge_top(model='hx_fridgetop', M=None):
    _fridge_door(model, FRIDGE['top']['size'][1], [0.5], (0.35, 1.45), M)

def fridge_bottom(model='hx_fridgebottom', M=None):
    _fridge_door(model, FRIDGE['bottom']['size'][1], [0.8, 2.3, 3.8], (3.0, 4.9), M)

# ================================================================ 5. the sliding glass door: one unit, one track
# The door's frame (HuntBuild doors(): origin at the a0 end of the opening on the floor, the wall's middle line at z 0,
# the opening along +x). The fixed half and the moving leaf run in the two channels of ONE track, 0.34 apart (as close as
# a leaf can pass a panel), inside one frame: head, sill with its two rails, jambs. When shut the leaf overlaps the fixed
# panel's stile by 0.3, so the pair reads flush, as one door. hx_slidefixed is static; hx_slide2 moves along +x.
SLIDE = {
    'width': 20.0, 'height': 10.0,
    'axis': (1, 0, 0), 'travel': 9.5,      # open: leaf at CFrame.new(9.5, 0, 0) from shut (behind the fixed panel)
    'leaf_z': -0.17, 'fixed_z': 0.17,      # the two channels' planes (from the wall's middle line)
    'template': 'hx_slide2', 'fixed': 'hx_slidefixed',
}
SLIDE_COLS = dict(frame='f2efe8', track='9da3a8', glass=GLASSC, handle=STEEL)

def _slide_panel(model, x0, x1, zc, M):
    c = SLIDE_COLS
    h0, h1 = 0.27, 9.45
    frame_xy(c['frame'], x1 - x0, h1 - h0, 0.06, x1 - x0 - 0.9, h1 - h0 - 1.0, 0.04, zc - 0.12, zc + 0.12, M,
             cx=(x0 + x1) / 2, cy=(h0 + h1) / 2, icy=(h0 + h1) / 2 + 0.05, bev=0.03, model=model)
    B(c['glass'], x0 + 0.4, h0 + 0.4, zc - 0.04, x1 - 0.4, h1 - 0.4, zc + 0.04, M, bev=0.01, kind='glass', model=model)

def slide_fixed(model='hx_slidefixed', M=None):
    M = M if M is not None else Matrix.Identity(4)
    c = SLIDE_COLS
    W, H = SLIDE['width'], SLIDE['height']
    B(c['frame'], -0.1, 9.48, -0.45, W + 0.1, 9.95, 0.45, M, bev=0.05, model=model)                   # the head
    B(c['frame'], -0.1, 0.0, -0.45, W + 0.1, 0.22, 0.45, M, bev=0.04, model=model)                     # the sill
    for z in (SLIDE['leaf_z'], SLIDE['fixed_z']):                                                     # its two rails
        B(c['track'], 0.3, 0.22, z - 0.04, W - 0.3, 0.29, z + 0.04, M, bev=0.01, model=model)
        B(c['track'], 0.3, 9.42, z - 0.05, W - 0.3, 9.48, z + 0.05, M, bev=0.0, model=model)          # the head's channel
    for (a, b) in ((-0.1, 0.3), (W - 0.3, W + 0.1)): B(c['frame'], a, 0.0, -0.45, b, 9.95, 0.45, M, bev=0.04, model=model)
    _slide_panel(model, W / 2 - 0.15, W - 0.3, SLIDE['fixed_z'], M)

def slide_leaf(model='hx_slide2', M=None):
    """hx_slide2: the moving leaf drawn SHUT over the a0 half (x 0.3..10.15), in the inner channel; a pull each side"""
    M = M if M is not None else Matrix.Identity(4)
    c = SLIDE_COLS
    zc = SLIDE['leaf_z']
    _slide_panel(model, 0.3, SLIDE['width'] / 2 + 0.15, zc, M)
    rod(c['handle'], (0.95, 3.4, zc - 0.12), (0.95, 3.4, zc - 0.36), 0.05, M, segs=6, model=model)
    rod(c['handle'], (0.95, 6.4, zc - 0.12), (0.95, 6.4, zc - 0.36), 0.05, M, segs=6, model=model)
    K.cyl(model, c['handle'], 0, 0, 0, 0.07, 3.3, segs=10, bev=0.02, M=M @ Tr(0.95, 3.25, zc - 0.4))   # the pull bar inside
    B(c['handle'], 0.82, 4.3, zc + 0.12, 1.08, 5.5, zc + 0.16, M, bev=0.02, model=model)               # a flush pull outside

# ================================================================ 6. the piano: an upright with real keys
# The case on the old footprint (x +-5, z -2..2, 4.4 tall) and the bench before it (z 3.2..4.6, its seat at 1.5).
# 25 keys, C4..C6 (15 white, 10 black), each its own piece: hx_keyw / hx_keyb drawn at their own origin = the key's
# PIVOT at its back end on its underside; the key runs toward +z. PIANO['keys'] puts each one; pressing turns it about
# its own x axis by +press_deg (the front goes down).
PIANO_COLS = dict(case='3d3734', panel='4a4340', ivory='efe9dc', ebony='2c2a29', felt='7a3530', brass='c9a23e', seat='4d3f38')
PIANO = {'press_deg': 4.0, 'white': (0.5, 0.2, 1.45), 'black': (0.3, 0.22, 0.9), 'pitch': 0.55, 'keys': []}
_WHITE_NOTES = ['C', 'D', 'E', 'F', 'G', 'A', 'B']
for _i in range(15):
    _o = 4 + _i // 7
    PIANO['keys'].append(dict(note='%s%d' % (_WHITE_NOTES[_i % 7], _o), kind='w', at=(round(-4.125 + 0.275 + _i * 0.55, 4), 2.45, 0.45)))
for _o in range(2):
    for (_after, _name) in ((0, 'C#'), (1, 'D#'), (3, 'F#'), (4, 'G#'), (5, 'A#')):
        _i = _o * 7 + _after
        PIANO['keys'].append(dict(note='%s%d' % (_name, 4 + _o), kind='b', at=(round(-4.125 + (_i + 1) * 0.55, 4), 2.65, 0.45)))
_ORDER = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
PIANO['keys'].sort(key=lambda k: (int(k['note'][-1]), _ORDER.index(k['note'][:-1])))
for _k in PIANO['keys']:          # (the key's pitch as a MIDI number and as a playback rate against C4)
    _k['midi'] = 12 * (int(_k['note'][-1]) + 1) + _ORDER.index(_k['note'][:-1])
    _k['rate'] = round(2 ** ((_k['midi'] - 60) / 12), 5)

def piano(M):
    c = PIANO_COLS
    # the plinth, the lower body and its recessed front with an inset panel, the pedal box and three brass pedals
    B(c['case'], -4.9, 0, -2.0, 4.9, 0.25, -0.35, M, bev=0.04)
    B(c['case'], -4.85, 0.25, -2.0, 4.85, 2.15, -0.6, M, bev=0.05)
    frame_xy(c['panel'], 8.2, 1.5, 0.1, 7.4, 0.9, 0.08, -0.6, -0.52, M, cy=1.2, bev=0.02)
    B(c['case'], -1.0, 0.25, -0.75, 1.0, 0.55, -0.35, M, bev=0.04)
    for x in (-0.55, 0.0, 0.55):
        extrude_x(c['brass'], [(-0.4, 0.36), (0.05, 0.36), (0.12, 0.42), (0.05, 0.47), (-0.4, 0.47)], x - 0.1, x + 0.1, M, bev=0.02)
    # the cheeks (the arms either side of the keys), shaped: a flat top, a rounded front dropping to the legs
    for sx in (-1, 1):
        a, b = (4.35, 5.0) if sx > 0 else (-5.0, -4.35)
        extrude_x(c['case'], [(-0.6, 2.1), (1.55, 2.1), (1.95, 2.35), (2.0, 2.75), (1.85, 3.05), (-0.6, 3.05)], a, b, M, bev=0.05)
        lathe(c['case'], [(0.0, 0.25), (0.22, 0.25), (0.2, 0.5), (0.13, 0.9), (0.16, 1.5), (0.12, 1.9), (0.2, 2.1), (0.0, 2.1)],
              M @ Tr(sx * 4.67, 0, 1.45), segs=12)
        B(c['case'], a + 0.05, 0, -1.9, b - 0.05, 0.25, 1.75, M, bev=0.05)                            # the toe blocks
    # the keybed under the keys, the key slip in front, the red felt strip behind them
    B(c['case'], -4.35, 2.1, -0.6, 4.35, 2.45, 1.92, M, bev=0.03)
    B(c['case'], -4.35, 2.15, 1.92, 4.35, 2.52, 2.02, M, bev=0.03)
    B(c['felt'], -4.35, 2.45, 0.28, 4.35, 2.53, 0.45, M, bev=0.0)
    # the upper case: the body, the top lid, the upper front panel with an inset, the fallboard folded back, the music desk
    B(c['case'], -4.85, 2.45, -2.0, 4.85, 4.22, -0.4, M, bev=0.05)
    B(c['case'], -5.0, 4.2, -2.08, 5.0, 4.4, -0.22, M, bev=0.06)
    B(c['case'], -4.35, 2.95, -0.42, 4.35, 4.2, -0.22, M, bev=0.03)
    frame_xy(c['panel'], 8.3, 1.0, 0.08, 7.6, 0.6, 0.06, -0.22, -0.16, M, cy=3.7, bev=0.01)
    extrude_x(c['case'], [(-0.22, 2.53), (0.28, 2.53), (0.28, 2.6), (0.0, 2.95), (-0.22, 2.95)], -4.35, 4.35, M, bev=0.02)
    extrude_x(c['case'], [(-0.16, 3.15), (0.2, 3.15), (0.2, 3.25), (-0.05, 3.25), (-0.18, 3.95), (-0.24, 3.93)], -3.6, 3.6, M, bev=0.02)
    # the bench: a padded top on a frame with turned legs
    B(c['case'], -2.9, 1.05, 3.25, 2.9, 1.25, 4.55, M, bev=0.05)
    loft(c['seat'], [ring_xz(5.9, 1.4, 0.25, 1.25, 0, 3.9), ring_xz(6.0, 1.5, 0.3, 1.38, 0, 3.9), ring_xz(5.7, 1.2, 0.2, SEAT, 0, 3.9)], M, bev=0.0)
    for (x, z) in ((-2.6, 3.45), (2.6, 3.45), (-2.6, 4.35), (2.6, 4.35)):
        lathe(c['case'], [(0.0, 0.0), (0.14, 0.0), (0.12, 0.3), (0.09, 0.8), (0.13, 1.05), (0.0, 1.05)], M @ Tr(x, 0, z), segs=10)

def key_white(model='hx_keyw', M=None):
    """hx_keyw: one white key; origin = its pivot (the back end, on the underside, centred across); it runs toward +z"""
    M = M if M is not None else Matrix.Identity(4)
    w, h, ln = PIANO['white']
    extrude_x(PIANO_COLS['ivory'], [(0.0, 0.0), (ln - 0.06, 0.0), (ln, 0.06), (ln, h), (0.0, h)], -w / 2, w / 2, M, bev=0.025, model=model)

def key_black(model='hx_keyb', M=None):
    """hx_keyb: one black key; origin = its pivot (back end, underside); it runs toward +z, its front edge sloped"""
    M = M if M is not None else Matrix.Identity(4)
    w, h, ln = PIANO['black']
    extrude_x(PIANO_COLS['ebony'], [(0.0, 0.0), (ln, 0.0), (ln, h * 0.55), (ln - 0.12, h), (0.0, h)], -w / 2, w / 2, M, bev=0.025, model=model)

# ================================================================ the templates and the tables
TEMPLATES3 = ('hx_toast', 'hx_ovendoor', 'hx_fridgetop', 'hx_fridgebottom', 'hx_slide2', 'hx_slidefixed', 'hx_keyw', 'hx_keyb')

def templates3():
    toast('hx_toast')
    oven_door('hx_ovendoor')
    fridge_top('hx_fridgetop')
    fridge_bottom('hx_fridgebottom')
    slide_leaf('hx_slide2')
    slide_fixed('hx_slidefixed')
    key_white('hx_keyw')
    key_black('hx_keyb')

DRAW3 = {'toaster': toaster, 'stove': stove, 'sinkunit': sinkunit, 'basin': basin, 'fridge': fridge, 'piano': piano}

def luau_tables():
    """the tables as Luau, for HuntBuild / HuntProps (paste into hunt-mode's config, or require a generated module)"""
    def v(t): return 'Vector3.new(%s)' % ', '.join(K.fmt(float(x)) for x in t)
    out = ['-- generated by tools/roblox/hunt_props3.py luau_tables() (the vehicles session, 29 Nov 2026)', 'return {']
    out.append('\tTOASTER = { slots = { %s }, pop = %s, lever = %s, leverTravel = %s },' % (
        ', '.join(v(s) for s in TOASTER['slots']), K.fmt(TOASTER['pop']), v(TOASTER['lever']), K.fmt(TOASTER['lever_travel'])))
    out.append('\tOVEN = { hinge = %s, openDeg = %s, cavity = { %s }, lamp = %s },' % (v(OVEN['hinge']), K.fmt(OVEN['open_deg']),
               ', '.join(K.fmt(x) for x in OVEN['cavity']), v(OVEN['lamp'])))
    for name, t in (('SINK', SINK), ('BASIN', BASIN)):
        out.append('\t%s = { spout = %s, bowl = { %s }, full = %s, drain = %s },' % (name, v(t['spout']), ', '.join(K.fmt(x) for x in t['bowl']),
                   K.fmt(t['full']), v(t['drain'])))
    out.append('\tFRIDGE = { openDeg = %s, top = { hinge = %s, size = %s }, bottom = { hinge = %s, size = %s }, inside = { %s }, lamp = %s },' % (
        K.fmt(FRIDGE['open_deg']), v(FRIDGE['top']['hinge']), v(FRIDGE['top']['size']), v(FRIDGE['bottom']['hinge']), v(FRIDGE['bottom']['size']),
        ', '.join(K.fmt(x) for x in FRIDGE['inside']), v(FRIDGE['lamp'])))
    out.append('\tSLIDE = { travel = %s, leafZ = %s, fixedZ = %s, width = %s, height = %s },' % (K.fmt(SLIDE['travel']), K.fmt(SLIDE['leaf_z']),
               K.fmt(SLIDE['fixed_z']), K.fmt(SLIDE['width']), K.fmt(SLIDE['height'])))
    keys = ', '.join('{ note = "%s", kind = "%s", at = %s, rate = %s }' % (k['note'], k['kind'], v(k['at']), K.fmt(k['rate'])) for k in PIANO['keys'])
    out.append('\tPIANO = { pressDeg = %s, keys = { %s } },' % (K.fmt(PIANO['press_deg']), keys))
    out.append('}')
    return '\n'.join(out) + '\n'
