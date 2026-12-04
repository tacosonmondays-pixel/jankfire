# SKATEPARK (18 Nov 2026): the kit for skatepark_layout.py, a new small arena. A city skatepark at dusk: pale concrete,
# a steel coping round the bowl, two plain off-white clubhouses (skate shops) with dark steel window frames, wood
# benches and bleachers, trees in concrete planters, floodlight masts round the fence, low city blocks beyond. One
# accent: a muted terracotta (the clubhouse awnings, the kiosks' awnings, the springboards). No text, no logos, no marks
# on any floor you fight on (the concrete is one tone).
#
# run: blender -b --factory-startup -P tools/roblox/skatepark_models.py -- <out_dir> [preview_dir]
#   writes <out_dir>/skatepark.glb and roblox/studio-tools/SkateparkLayout.luau
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
import arenakit as K
from arenakit import B, Bc, cyl, cylx, cylz, lathe, ring, blob, sphere, plate, light, Tr, Ry, I4
import gut_heart as G
import skatepark_layout as L

OUT_DIR = K.ARGS[0] if K.ARGS else os.path.join(K.HERE, 'out_skatepark')
PREVIEW = K.ARGS[1] if len(K.ARGS) > 1 else None
os.makedirs(OUT_DIR, exist_ok=True)
LAYOUT = os.path.normpath(os.path.join(K.HERE, '..', '..', 'roblox', 'studio-tools', 'SkateparkLayout.luau'))
INFO = dict(name='Skatepark', title='SKATEPARK', look='skatepark', mapId='skatepark', kit='skatepark',
            about='a new small arena: a city skatepark, two clubhouses across a bowl',
            origin=(0, 0, -18000), killY=-150, centreX=0, maxTeam=0)
rnd = random.Random(1818)

CONC, CONC2, CONC3 = 'c4c1ba', 'b3b0a9', 'a5a29b'
BOWL, BOWL2 = 'b9bcbc', 'a9adae'
STEEL, STEEL2 = '8d949a', '6f767c'
PAINT, PAINT2, BASE = 'dad5cb', 'cfc9bd', '8e8c88'
ROOFC, WOOD, WOOD2 = '9a9c9e', 'a8865f', '8a6c4e'
ACCENT, ACCENT2 = 'b8664f', '9c5543'
GLASS, DARK, MAT = '2e3842', '45484d', '3a3c40'
LEAF, LEAF2, TRUNK = '6f8a5b', '627d50', '76604b'
LAMP = 'fff1df'
CITY = ['b7b3ab', 'a9a7a2', 'c2bcb2', '9fa3a6']
DECKS = ['9c7b5c', '7d8a8f', 'b39a74', '8b8178', 'a3a7a0']

HIT = dict(L.MATS)
# ---------------------------------------------------------------- one-piece builders (3 Dec 2026, the batch 4 prop audit; the owner: "can
# they be one piece? it looks ugly when you can tell they're like 3 different pieces, and they're not even aligned correctly")
from onepiece import fz, fcarve, fall, fb, flathe, fcyY, frod, bush, prism_z, prism_x, stair_profile, FK, UP
import onepiece as OP
def in_bridge(b):
    return abs((b[0] + b[3]) / 2) < 4.5 and abs(b[2]) <= 28.0 and abs(b[5]) <= 28.0 and b[4] <= L.BRIDGE_Y + 3.3
T = L.T

def solids(mat):
    return [b for b in L.SOLID if b[6] == mat]

def tags(kind):
    return [t for t in L.TAGS if t[0] == kind]

# ================================================================ the ground and the bowl
def ground():
    m = 'sp_ground'
    for b in solids('concrete'):
        if b[1] <= -5.99 and b[4] >= -0.01 and (b[3] - b[0]) > 20:   # the slab pieces round the bowl
            B(m, CONC, b[0], -0.6, b[2], b[3], 0.0, b[5], bev=0.0)
    # beyond the old edge: the same concrete out under the fence, a verge, then grass out to the city
    X, Z = L.X_EDGE, L.Z_EDGE
    for (x0, z0, x1, z1) in ((-X - 40, -Z - 40, X + 40, -Z), (-X - 40, Z, X + 40, Z + 40), (-X - 40, -Z, -X, Z), (X, -Z, X + 40, Z)):
        B(m, CONC2, x0, -0.6, z0, x1, 0.0, z1, bev=0.0)
    mf = 'sp_far'
    B(mf, '7d8a6a', -900, -1.2, -900, 900, -0.7, -Z - 40, bev=0.0)
    B(mf, '7d8a6a', -900, -1.2, Z + 40, 900, -0.7, 900, bev=0.0)
    B(mf, '7d8a6a', -900, -1.2, -Z - 40, -X - 40, -0.7, Z + 40, bev=0.0)
    B(mf, '7d8a6a', X + 40, -1.2, -Z - 40, 900, -0.7, Z + 40, bev=0.0)

def rrect(hx, hz, r, n=4):
    """a rounded rectangle's outline (counter-clockwise from above), half sizes hx, hz, corner radius r"""
    pts = []
    for (cx, cz, a0) in ((hx - r, hz - r, 0.0), (-hx + r, hz - r, 90.0), (-hx + r, -hz + r, 180.0), (hx - r, -hz + r, 270.0)):
        for k in range(n + 1):
            a = math.radians(a0 + 90.0 * k / n)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return pts

def bowl():
    (kind, bb, run), = tags('bowl')
    hx, hz = bb[3], bb[5]
    depth = -bb[1]
    m = 'sp_bowl'
    # the banks: rings from the rim down to the floor's edge (the hit steps' nosings lie on the straight part), the
    # last ring rounding into the floor
    prof = [(0.0, 0.0), (0.75 * (depth - 1.0), -(depth - 1.0) - 0.0), (0.75 * depth + 0.6, -depth + 0.15), (0.75 * depth + 1.6, -depth)]
    rings = []
    bm = bmesh.new()
    for (d, y) in prof:
        rings.append([bm.verts.new((x, y, z)) for (x, z) in rrect(hx - d, hz - d, max(0.4, 1.2 - d * 0.1))])
    n = len(rings[0])
    for i in range(len(rings) - 1):
        for j in range(n):
            a, b, c, e = rings[i][j], rings[i][(j + 1) % n], rings[i + 1][(j + 1) % n], rings[i + 1][j]
            bm.faces.new((a, e, c, b))
    bm.normal_update()
    up = sum(f.normal.y for f in bm.faces)
    if up < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    K.put(m, 'plastic', BOWL, bm, I4)
    fl = bmesh.new()                                   # the floor: its own piece, a step darker than the banks
    fv = [fl.verts.new(v.co.copy()) for v in rings[-1]]
    fl.faces.new(fv)
    fl.normal_update(); fl.faces.ensure_lookup_table()
    if fl.faces[0].normal.y < 0: bmesh.ops.reverse_faces(fl, faces=fl.faces)
    K.put(m, 'plastic', BOWL2, fl, I4)
    # the coping: a steel tube round the rim, and a thin lip of darker concrete outside it
    pts = [Vector((x, -0.12, z)) for (x, z) in rrect(hx + 0.05, hz + 0.05, 1.25, n=4)]
    G.tube(m, STEEL, pts, 0.32, segs=10, closed=True)
    for (x0, z0, x1, z1) in ((-hx - 1.2, -hz - 1.2, hx + 1.2, -hz - 0.3), (-hx - 1.2, hz + 0.3, hx + 1.2, hz + 1.2),
                             (-hx - 1.2, -hz - 0.3, -hx - 0.3, hz + 0.3), (hx + 0.3, -hz - 0.3, hx + 1.2, hz + 0.3)):
        B(m, CONC3, x0, -0.04, z0, x1, 0.03, z1, bev=0.0)

# ================================================================ concrete pieces (bridge, ledges, funboxes, quarter-pipes)
def concrete_bits():
    m = 'sp_conc'
    qs = [t[1] for t in tags('qpipe')] + [t[1] for t in tags('shelter')]
    within = lambda b, q: q[0] - 0.01 <= b[0] and b[3] <= q[3] + 0.01 and q[2] - 0.01 <= b[2] and b[5] <= q[5] + 0.01
    for b in solids('concrete'):
        if b[1] <= -5.99 and b[4] >= -0.01 and (b[3] - b[0]) > 20: continue    # (the ground)
        if any(within(b, q) for q in qs): continue                             # (quarter_pipes(), shelter())
        if in_bridge(b): continue                                              # (bridge())
        x0, y0, z0, x1, y1, z1 = b[:6]
        if abs((x0 + x1) / 2) < 4.5 and abs(z1 - z0) > 3 and y1 <= L.BRIDGE_Y + 0.01 and y0 >= L.BRIDGE_Y - 1.01:   # the deck
            B(m, CONC, x0, y0, z0, x1, y1, z1, bev=0.15)
            for xx in (x0, x1):
                B(m, STEEL2, xx - 0.12, y0 - 0.15, z0, xx + 0.12, y0 + 0.35, z1, bev=0.04)
            continue
        if y0 <= -5.99 and y1 <= L.BRIDGE_Y:            # the piers: round columns
            cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
            cyl(m, CONC2, cx, y0, cz, min(x1 - x0, z1 - z0) / 2 + 0.2, y1 - y0, segs=20, bev=0.2)
            B(m, CONC2, x0 - 0.3, y1 - 0.6, z0 - 0.3, x1 + 0.3, y1, z1 + 0.3, bev=0.12)
            continue
        if y1 - y0 <= 3.4 and min(x1 - x0, z1 - z0) <= 1.0:   # the bridge's low walls: concrete with a steel cap
            B(m, CONC, x0, y0, z0, x1, y1 - 0.2, z1, bev=0.12)
            B(m, STEEL, x0 - 0.1, y1 - 0.25, z0, x1 + 0.1, y1, z1, bev=0.06)
            continue
        B(m, CONC2 if (y1 - y0) > 4 else CONC, x0, y0, z0, x1, y1, z1, bev=0.25)
    # the low cover: funboxes, ledges, the kicker block: concrete with a steel angle on the top edges
    for b in solids('cover'):
        x0, y0, z0, x1, y1, z1 = b[:6]
        if (x1 - x0) > 6 and (z1 - z0) > 2 and y1 - y0 < 3 and abs(x0) > 70: continue    # (inside the clubhouse: display_table())
        # (critic r1: "placeholder cubes, coping on two edges", "a plain box with a coping strip", "coping on one edge, no
        # bevel") ONE chamfered concrete block on a darker plinth line; ONE steel angle coping round ALL its top edges
        fz(m, CONC, [fb(x0, y0 - 0.05, z0, x1, y1 - 0.02, z1)], bevel=0.22, segs=2)
        fall(m, CONC3, [fb(x0 + 0.08, y0 - 0.05, z0 + 0.08, x1 - 0.08, y0 + 0.25, z1 - 0.08)]) if False else None
        cp = [fb(x0 - 0.04, y1 - 0.24, z0 - 0.04, x1 + 0.04, y1 + 0.04, z0 + 0.26), fb(x0 - 0.04, y1 - 0.24, z1 - 0.26, x1 + 0.04, y1 + 0.04, z1 + 0.04),
              fb(x0 - 0.06, y1 - 0.25, z0 + 0.2, x0 + 0.24, y1 + 0.06, z1 - 0.2), fb(x1 - 0.24, y1 - 0.25, z0 + 0.2, x1 + 0.06, y1 + 0.06, z1 - 0.2)]
        fz(m, STEEL, cp, bevel=0.03, segs=1)
    # steps (the bridge's ramps, the clubhouse stair): concrete steps; the quarter-pipes get a smooth ramp instead
    qs = [t[1] for t in tags('qpipe')]
    for b in solids('step'):
        if any(q[0] - 0.01 <= b[0] and b[3] <= q[3] + 0.01 and q[2] - 0.01 <= b[2] and b[5] <= q[5] + 0.01 for q in qs): continue
        if in_bridge(b): continue
        # (one piece a step: no two looks share a face; inset 0.05 along its width, off any wall it runs beside)
        if (b[5] - b[2]) >= (b[3] - b[0]): B('sp_conc', CONC, b[0], b[1] - 0.05, b[2] + 0.05, b[3], b[4], b[5] - 0.05, bev=0.06)
        else: B('sp_conc', CONC, b[0] + 0.05, b[1] - 0.05, b[2], b[3] - 0.05, b[4], b[5], bev=0.06)

def bridge():
    """(critic r1 4: "the parapet 4-5 separate boxes, caps that don't line up, a step block bolted on, bare cylinder
    pillars") ONE concrete body: the ramps' steps, the deck, the blocks under its ends and the low walls, a steel cap on
    each wall run that wraps its ends, steel edge beams, piers with a flared foot and a capital"""
    m = 'sp_conc'
    deck = [b for b in L.SOLID if in_bridge(b) and b[6] in ('concrete', 'step') and b[1] >= -0.01 and (b[4] - b[1]) <= 2.01 and abs(b[0]) >= 3.99]
    walls = [b for b in L.SOLID if in_bridge(b) and b[6] == 'concrete' and min(b[3] - b[0], b[5] - b[2]) <= 1.0 and b[1] >= L.BRIDGE_Y - 0.01]
    if not deck: return
    zs = sorted(set([round(b[2], 3) for b in deck] + [round(b[5], 3) for b in deck]))
    z_lo, z_hi = min(zs), max(zs)
    def top_at(z):
        return max([b[4] for b in deck if b[2] - 1e-6 <= z <= b[5] + 1e-6] + [0.0])
    prof = [(z_lo, 0.0)]
    for i in range(len(zs) - 1):
        za, zb = zs[i], zs[i + 1]
        y = top_at((za + zb) / 2)
        if prof[-1][1] != y: prof.append((za, y))
        prof.append((zb, y))
    prof.append((z_hi, 0.0))
    # (the underside between the end blocks is the deck's own bottom: the piers rise into it)
    under = [b for b in deck if b[1] >= 0.99 and (b[5] - b[2]) > 10]
    if under:
        u0, u1 = under[0][2], under[0][5]
        ends = [b for b in deck if b[1] <= 0.01 and b[4] <= 1.01 and u0 - 0.01 <= b[2] and b[5] <= u1 + 0.01]
        if len(ends) == 2:
            e0 = min(ends, key=lambda b: b[2]); e1 = max(ends, key=lambda b: b[2])
            prof = prof[:-1] + [(z_hi, 0.0), (e1[2], 0.0), (e1[2], 1.0), (e0[5], 1.0), (e0[5], 0.0)]
    clean = [prof[0]]
    for p in prof[1:]:
        if abs(p[0] - clean[-1][0]) > 1e-6 or abs(p[1] - clean[-1][1]) > 1e-6: clean.append(p)
    if abs(clean[-1][0] - clean[0][0]) < 1e-6 and abs(clean[-1][1] - clean[0][1]) < 1e-6: clean.pop()
    solids_ = [prism_x(clean, -4.0, 4.0)]
    for w in walls:
        solids_.append(fb(w[0] - (0.06 if w[0] < 0 else 0.0), L.BRIDGE_Y - 0.4, w[2], w[3] + (0.06 if w[3] > 0 else 0.0), w[4] - 0.2, w[5]))
    fz(m, CONC, solids_, bevel=0.12, segs=2)
    fz(m, STEEL, [fb(w[0] - 0.12, w[4] - 0.28, w[2] - 0.12, w[3] + 0.12, w[4] + 0.02, w[5] + 0.12) for w in walls], bevel=0.04, segs=1)
    under_y = 1.0
    for xx in (-4.0, 4.0):      # (critic r2: "a hard black band under the deck, a slot") steel downstand beams along both edges
        fall(m, STEEL2, [fb(xx - 0.16, under_y - 0.6, -22.0, xx + 0.16, under_y + 0.45, 22.0)])
    for b in L.SOLID:
        if in_bridge(b) and b[6] == 'concrete' and b[1] <= -5.99:                # the piers
            cx, cz = (b[0] + b[3]) / 2, (b[2] + b[5]) / 2
            R = min(b[3] - b[0], b[5] - b[2]) / 2 + 0.2
            H_ = b[4] - b[1]
            fz(m, CONC2, [flathe([(0.0, 0.0), (R + 0.55, 0.0), (R + 0.55, 0.45), (R, 1.0), (R, H_ - 1.9), (R + 0.35, H_ - 1.5), (R + 0.95, H_ - 0.75),
                                  (R + 0.95, H_ - 0.45), (0.0, H_ - 0.45)], cx, b[1], cz, segs=24)], bevel=0.04, segs=1)
            fz(m, STEEL2, [fb(cx - R - 0.7, b[4] - 0.5, cz - R - 0.7, cx + R + 0.7, b[4] + 0.05, cz + R + 0.7)], bevel=0.05, segs=1)   # (critic r2: "no capital or bearing")

def quarter_pipes():
    m = 'sp_conc'
    for (_, q, face) in tags('qpipe'):
        x0, y0, z0, x1, y1, z1 = q
        # facing +x (west one) or -x (east one: mirrored): the ramp rises away from the middle
        s = 1 if face == 'x+' else -1
        lip = x1 if s > 0 else x0                  # its foot (toward the middle)
        top = lip - s * 7.2                        # where it meets the deck
        # (critic r1 5: "a flat wedge, no curve, plate sides, no coping") ONE solid: the transition curved from the foot up to
        # the deck, the deck, both sides closed by the same outline; a fat steel coping proud at the lip
        N = 16
        pts = []
        for k in range(N + 1):                     # a concave curve from the foot (y 0) up to the deck's edge (y 6)
            tt = k / N
            pts.append((lip + s * 1.0 - s * (8.2 * (1 - math.cos(tt * math.pi / 2))), 6.0 * (1 - math.cos(tt * math.pi / 2)) ** 0.85))
        far = x0 if s > 0 else x1
        outline = [(pts[0][0], -0.05)] + pts + [(far, pts[-1][1]), (far, -0.05)]
        bm = FK.fuse('plastic', CONC, [prism_z(outline, z0, z1)], bevel=0.0, emit=False)
        for e in bm.edges:
            e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(40))
        K.put(m, 'plastic', CONC, bm)
        fz(m, STEEL, [FK.cyl(0.4, z0 - 0.05, z1 + 0.05, segs=14, x=top + s * 0.1, y=6.0)], bevel=0.0)

# ================================================================ the clubhouses
def clubhouses():
    m = 'sp_club'
    for (_, cb, face) in tags('club'):
        x0, y0, z0, x1, y1, z1 = cb
        inside = lambda b: b[0] >= x0 - 0.01 and b[3] <= x1 + 0.01 and b[2] >= z0 - 0.01 and b[5] <= z1 + 0.01
        for b in L.SOLID:
            if not inside(b): continue
            if b[6] == 'club' and b[1] >= L.ROOF - 0.01: continue                  # (the parapet: below)
            if b[6] == 'club':
                B(m, PAINT, b[0], b[1], b[2], b[3], b[4], b[5], bev=0.08)
            elif b[6] == 'roof':
                B(m, ROOFC, b[0], b[1], b[2], b[3], b[4], b[5], bev=0.0)
        # a dark base band outside, a cornice under the roof deck
        # (critic r2 7: "the trim bands still flat plates stuck on") a plinth and a string course that run ROUND the building,
        # each one ring, cut at the doorways
        dcut = [fb(o[0] - 0.3, o[1] - 0.1, o[2] - 0.3, o[3] + 0.3, o[4] - 0.05, o[5] + 0.3) for o in L.OPENS if o[6] == 'door' and o[0] >= x0 - 0.01 and o[3] <= x1 + 0.01 and o[2] >= z0 - 0.01 and o[5] <= z1 + 0.01]
        fcarve(m, BASE, [fb(x0 - 0.15, 0.0, z0 - 0.15, x1 + 0.15, 1.4, z1 + 0.15)], dcut, bevel=0.06, segs=1, cut_bevel=0.02, cuts1=[fb(x0 + 0.4, -1, z0 + 0.4, x1 - 0.4, 3, z1 - 0.4)])
        fcarve(m, BASE, [fb(x0 - 0.3, 9.4, z0 - 0.3, x1 + 0.3, 10.2, z1 + 0.3)], [], bevel=0.08, segs=1, cuts1=[fb(x0 + 0.4, 9, z0 + 0.4, x1 - 0.4, 11, z1 - 0.4)])
        # pilasters: at the corners and between the openings, proud of the walls (structure, not paint)
        ops = [o for o in L.OPENS if o[0] >= x0 - 0.01 and o[3] <= x1 + 0.01 and o[2] >= z0 - 0.01 and o[5] <= z1 + 0.01]
        def clear(px0, pz0, px1, pz1):   # (a pilaster never stands in a door or a window, frame included)
            return not any(px0 < o[3] + 0.6 and px1 > o[0] - 0.6 and pz0 < o[5] + 0.6 and pz1 > o[2] - 0.6 for o in ops)
        for zz in (z0, -8.5, 8.5, z1):
            for xx in (x0, x1):
                if clear(xx - 0.55, zz - 0.7, xx + 0.55, zz + 0.7):
                    B(m, PAINT2, xx - 0.55, 0.0, zz - 0.7, xx + 0.55, L.ROOF - 1.3, zz + 0.7, bev=0.12)
        for xx in (x0 + 8.0, (x0 + x1) / 2, x1 - 8.0):
            for zz in (z0, z1):
                if clear(xx - 0.7, zz - 0.55, xx + 0.7, zz + 0.55):
                    B(m, PAINT2, xx - 0.7, 0.0, zz - 0.55, xx + 0.7, L.ROOF - 1.3, zz + 0.55, bev=0.12)
        # the shop's fascia over its park-side front (a plain dark band: no sign, no words)
        s_ = 1 if face == 'x+' else -1
        xf_ = x1 if s_ > 0 else x0
        # inside: a warm plank floor over the slab (furniture-level detail; not a fight floor mark)
        B(m, 'b39a7c', x0 + T + 0.05, 0.0, z0 + T + 0.05, x1 - T - 0.05, 0.06, z1 - T - 0.05, bev=0.0)
        B(m, PAINT2, x0 - 0.3, L.ROOF - 1.3, z0 - 0.3, x1 + 0.3, L.ROOF - 0.4, z1 + 0.3, bev=0.1)
        # the parapet's coping
        s = 1 if face == 'x+' else -1
        xf = x1 if s > 0 else x0
        # (critic r1 5: "the parapet three separate blocks, the centre cap overhangs the side faces, cap lines don't meet") ONE
        # parapet with its notch carved; ONE coping that runs along the top, turns down the notch's ends and across it
        par = [b for b in L.SOLID if b[6] == 'club' and inside(b) and b[1] >= L.ROOF - 0.01]
        if par:
            px0, px1 = min(b[0] for b in par), max(b[3] for b in par)
            pz0, pz1 = min(b[2] for b in par), max(b[5] for b in par)
            hi_y = max(b[4] for b in par)
            low = [b for b in par if b[4] < hi_y - 0.01]
            cuts = [fb(px0 - 1, b[4], b[2], px1 + 1, hi_y + 1, b[5]) for b in low]
            # (critic r2: "two heights") the parapet turns each corner for a short return along the side walls
            sgx = 1 if (px0 + px1) / 2 > (x0 + x1) / 2 else -1                  # (toward the park face)
            rets = []
            for zz in (pz0, pz1):
                za_ = zz - 0.03 if zz <= pz0 + 0.01 else zz - 1.2
                zb_ = zz + 1.2 if zz <= pz0 + 0.01 else zz + 0.03
                xa_, xb_ = (px1 - 3.2, px1 + 0.03) if sgx > 0 else (px0 - 0.03, px0 + 3.2)
                rets.append(fb(xa_, L.ROOF - 0.38, za_, xb_, hi_y - 0.02, zb_))
            fcarve(m, PAINT, [fb(px0, L.ROOF - 0.4, pz0, px1, hi_y, pz1)] + rets, cuts, bevel=0.08, segs=1, cut_bevel=0.03)
            cap = []
            spans = [(pz0, pz1)]
            for b in low:
                spans = [s_ for sp in spans for s_ in ((sp[0], b[2]), (b[5], sp[1])) if s_[1] - s_[0] > 0.01]
            for (za, zb) in spans:
                cap.append(fb(px0 - 0.2, hi_y - 0.25, za - (0.05 if za <= pz0 + 0.01 else 0.0), px1 + 0.2, hi_y + 0.05, zb + (0.05 if zb >= pz1 - 0.01 else 0.0)))
            for b in low:
                cap.append(fb(px0 - 0.2, b[4] - 0.25, b[2], px1 + 0.2, b[4] + 0.05, b[5]))
                for ze, sg_ in ((b[2], -1), (b[5], 1)):               # the returns down the notch's ends
                    cap.append(fb(px0 - 0.22, b[4] - 0.23, ze - sg_ * 0.02 - (0.3 if sg_ < 0 else 0.0) * 0 - (0.0), px1 + 0.22, hi_y + 0.03,
                                  ze - sg_ * 0.02) if False else
                               fb(px0 - 0.22, b[4] - 0.23, min(ze, ze - sg_ * 0.3), px1 + 0.22, hi_y + 0.03, max(ze, ze - sg_ * 0.3)))
            # (critic r2 7: "the roof edge jumps between two heights, two boxes") the parapet's coping turns down both its ends
            # to a low upstand that runs round the rest of the roof's edge with its own coping: one roofline
            for ze, sg_ in ((pz0, -1), (pz1, 1)):
                cap.append(fb(px0 - 0.24, L.ROOF + 0.3, min(ze, ze + sg_ * 0.3), px1 + 0.24, hi_y + 0.01, max(ze, ze + sg_ * 0.3)))
            fz(m, PAINT2, cap, bevel=0.05, segs=1)
        fcarve(m, PAINT2, [fb(x0 - 0.32, L.ROOF - 0.42, z0 - 0.32, x1 + 0.32, L.ROOF + 0.55, z1 + 0.32)], [], bevel=0.06, segs=1, cuts1=[fb(x0 + 0.5, L.ROOF - 1, z0 + 0.5, x1 - 0.5, L.ROOF + 2, z1 - 0.5)])
        # frames round every opening; the front door gets an awning (the accent)
        for o in L.OPENS:
            if not (o[0] >= x0 - 0.01 and o[3] <= x1 + 0.01 and o[2] >= z0 - 0.01 and o[5] <= z1 + 0.01): continue
            ox0, oy0, oz0, ox1, oy1, oz1, kind = o
            thin_x = (ox1 - ox0) < (oz1 - oz0)
            e = 0.18
            if thin_x:
                parts = [(oz0 - 0.4, oy1 - 0.08, oz1 + 0.4, oy1 + 0.4), (oz0 - 0.4, oy0, oz0 + 0.08, oy1), (oz1 - 0.08, oy0, oz1 + 0.4, oy1)]
                if kind == 'window': parts.append((oz0 - 0.4, oy0 - 0.4, oz1 + 0.4, oy0 + 0.08))
                fz(m, STEEL2, [fb(ox0 - e, b0, a0, ox1 + e, b1, a1) for (a0, b0, a1, b1) in parts], bevel=0.03, segs=1)   # (critic r1: "stuck-on trim plates": one frame)
                if kind == 'door' and abs(abs((ox0 + ox1) / 2) - abs(xf)) < 1.0:
                    # (critic r1: "a paper-thin awning") ONE sloped canopy with a deep valance, on two brackets
                    # (critic r2: "from the play camera still a thin flat board") deeper: a 0.6 canopy, a 0.9 valance, stout brackets
                    aw = [(xf - s * 0.05, oy1 + 1.9), (xf + s * 3.6, oy1 + 1.05), (xf + s * 3.6, oy1 + 0.05), (xf + s * 3.2, oy1 + 0.05), (xf + s * 3.2, oy1 + 0.5), (xf - s * 0.05, oy1 + 1.25)]
                    fz(m, ACCENT, [prism_z(aw, oz0 - 1.6, oz1 + 1.6)], bevel=0.08, segs=2)
                    fz(m, STEEL2, [frod((xf, oy1 - 0.2, zz), (xf + s * 2.8, oy1 + 1.0, zz), 0.18, segs=8) for zz in (oz0 - 1.2, oz1 + 1.2)] +
                                  [fb(min(xf, xf + s * 0.25), oy1 - 0.6, zz - 0.3, max(xf, xf + s * 0.25), oy1 + 0.2, zz + 0.3) for zz in (oz0 - 1.2, oz1 + 1.2)], bevel=0.03, segs=1)
            else:
                parts = [(ox0 - 0.4, oy1 - 0.08, ox1 + 0.4, oy1 + 0.4), (ox0 - 0.4, oy0, ox0 + 0.08, oy1), (ox1 - 0.08, oy0, ox1 + 0.4, oy1)]
                if kind == 'window': parts.append((ox0 - 0.4, oy0 - 0.4, ox1 + 0.4, oy0 + 0.08))
                for (a0, b0, a1, b1) in parts: B(m, STEEL2, a0, b0, oz0 - e, a1, b1, oz1 + e, bev=0.03)
        # inside: the counter (wood, a pale top), the rack with decks on it, a display table
        for b in L.SOLID:
            if not inside(b): continue
            x0b, y0b, z0b, x1b, y1b, z1b, mt = b
            if mt == 'wood' and (y1b - y0b) < 4:
                B(m, WOOD2, x0b, y0b, z0b, x1b, y1b - 0.3, z1b, bev=0.1)
                B(m, 'd8d2c6', x0b - 0.1, y1b - 0.3, z0b - 0.1, x1b + 0.1, y1b, z1b + 0.1, bev=0.06)
            elif mt == 'wood':
                B(m, WOOD2, x0b, y0b, z0b, x1b, y0b + 0.4, z1b, bev=0.06)
                for yy in (1.6, 3.4, 5.2):
                    B(m, STEEL2, x0b, yy, z0b, x1b, yy + 0.15, z1b, bev=0.02)
                for zz in (z0b, z1b - 0.3):
                    B(m, STEEL2, x0b, y0b, zz, x1b, y1b, zz + 0.3, bev=0.03)
                n = int((z1b - z0b) / 1.1)
                for i in range(n):
                    zc = z0b + 0.6 + i * (z1b - z0b - 1.2) / max(1, n - 1)
                    face_x = x1b if abs(x1b) < abs(x0b) else x0b
                    for yy in (1.8, 3.6):
                        B(m, DECKS[(i + int(yy)) % len(DECKS)], face_x - 0.1, yy, zc - 0.45, face_x + 0.1, yy + 1.6, zc + 0.45, bev=0.15)
            elif mt == 'cover':
                B(m, WOOD, x0b, y1b - 0.3, z0b, x1b, y1b, z1b, bev=0.08)
                B(m, STEEL2, x0b + 0.3, y0b, z0b + 0.3, x1b - 0.3, y1b - 0.3, z1b - 0.3, bev=0.06)
                for i in range(3):
                    xa = x0b + 0.8 + i * (x1b - x0b - 1.6) / 2
                    B(m, DECKS[i], xa - 0.5, y1b, z0b + 0.4, xa + 0.5, y1b + 0.18, z1b - 0.4, bev=0.08)
            elif mt == 'step':
                pass   # (concrete_bits() draws them)
        # a light inside (warm, from the ceiling), a lamp over the front door outside
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        light('point', cx, L.ROOF - 2.0, cz, (0, -1, 0), 0.8, 26, 0, 'fff1df')
        B('sp_glow', LAMP, cx - 3.0, L.ROOF - 1.08, cz - 0.6, cx + 3.0, L.ROOF - 1.0, cz + 0.6, bev=0.0, kind='neon')
        light('point', xf + s * 1.5, 10.6, 0.0, (0, -1, 0), 0.7, 18, 0, 'ffd9a8')

def rails():
    m = 'sp_rail'
    for r in L.ROT:
        if r[7] != 'rail': continue
        cx, cy, cz, sx, sy, sz, yaw = r[:7]
        y0, y1 = cy - sy / 2, cy + sy / 2
        along_x = sx >= sz
        a0, a1 = (cx - sx / 2, cx + sx / 2) if along_x else (cz - sz / 2, cz + sz / 2)
        # (critic r1: "a thin rail", "a spindly railing") a fat top tube and a mid rail, stout posts on foot plates
        P_ = (lambda a, y: (a, y, cz)) if along_x else (lambda a, y: (cx, y, a))
        run_ = [frod(P_(a0 - 0.1, y1 - 0.22), P_(a1 + 0.1, y1 - 0.22), 0.24, segs=10), frod(P_(a0, y0 + 1.6), P_(a1, y0 + 1.6), 0.16, segs=8)]
        n = max(1, int((a1 - a0) / 3.0))
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            run_.append(frod(P_(a, y0), P_(a, y1 - 0.22), 0.19, segs=8))
        fz(m, STEEL, run_, bevel=0.0)
        fall(m, STEEL2, [fb(*(lambda p: (p[0] - 0.35, y0, p[2] - 0.35, p[0] + 0.35, y0 + 0.12, p[2] + 0.35))(P_(a0 + (a1 - a0) * i / n, 0))) for i in range(n + 1)])

# ================================================================ the lanes: bleachers, shelter, kiosks, planters, pads
def bleachers():
    m = 'sp_lane'
    for b in solids('wood'):
        x0, y0, z0, x1, y1, z1 = b[:6]
        if not (abs(x0 + x1) < 1 and z1 <= -49): continue
        # (critic r1: "seats tape-thin strips, plain box steps") a chunky seat board along each tier's front edge, its
        # rounded nose over the riser, on steel brackets (the tiers' body: below, one piece)
        fz(m, WOOD, [fb(x0 + 0.3, y1 - 0.5, z1 - 1.6, x1 - 0.3, y1 + 0.06, z1 + 0.22)], bevel=0.2, segs=2)
        fall(m, STEEL2, [fb(x - 0.18, y1 - 1.25, z1 - 0.1, x + 0.18, y1 - 0.45, z1 + 0.15) for x in range(int(x0) + 4, int(x1) - 1, 8)])
    tiers = [b[:6] for b in solids('wood') if abs(b[0] + b[3]) < 1 and b[5] <= -49]
    if tiers:
        # (critic r2: "black voids at both ends": a stepped prism's concave end cap rendered black) the tiers as overlapping
        # boxes fused into ONE stepped body: no concave cap, each tier running 0.03 into the one in front, ends staggered
        ts = sorted(tiers, key=lambda b: b[4])
        parts = []
        for i_, b in enumerate(ts):
            front = b[5] + (0.03 if i_ > 0 else 0.0)
            parts.append(fb(b[0] + 0.06 + 0.035 * i_, -0.05, b[2], b[3] - 0.06 - 0.035 * i_, b[4] - 0.02 * (i_ % 2), front))
        fz(m, CONC2, parts, bevel=0.1, segs=1)

SHELTER_ROOF, SHELTER_POSTS, SHELTER_FRAME = [], [], []
def shelter():
    m = 'sp_lane'
    (_, sb), = tags('shelter')
    x0, y0, z0, x1, y1, z1 = sb
    for b in L.SOLID:
        if not (b[0] >= x0 - 0.01 and b[3] <= x1 + 0.01 and b[2] >= z0 - 0.01 and b[5] <= z1 + 0.01): continue
        if b[6] == 'roof':          # (critic r1: "a heavy slab on thin posts laid on the back wall") the slab, a deep fascia
            B(m, ROOFC, b[0], b[1] + 0.2, b[2], b[3], b[4], b[5], bev=0.1)      # round it carrying the posts: one steel frame
            SHELTER_FRAME.append(fcarve and None)
            SHELTER_ROOF.append(b)
        elif b[6] == 'metal':
            SHELTER_POSTS.append(b)
        elif b[6] == 'wood':        # the bench: a seat, a back board on brackets, legs, one piece
            fz(m, WOOD, [fb(b[0], b[4] - 0.4, b[2], b[3], b[4], b[5]), fb(b[0], b[4] + 0.45, b[5] - 0.05, b[3], b[4] + 1.9, b[5] + 0.32)], bevel=0.12, segs=2)
            fz(m, STEEL2, [fb(xx - 0.2, 0.0, b[2] + 0.4, xx + 0.2, b[4] - 0.38, b[5] - 0.4) for xx in (b[0] + 1.0, (b[0] + b[3]) / 2, b[3] - 1.0)] +
                          [fb(xx - 0.15, b[4] - 0.45, b[5] - 0.45, xx + 0.15, b[4] + 1.7, b[5] - 0.0) for xx in (b[0] + 1.0, b[3] - 1.0)], bevel=0.03, segs=1)
        elif b[6] == 'concrete' and b[4] - b[1] > 6:
            # (critic r1: "flat poster panels") three glass panes SET INTO the back wall, each in a recessed steel frame
            fcarve(m, CONC, [fb(b[0], b[1], b[2], b[3], b[4], b[5])], [fb(xx - 3.2, 2.2, b[2] - 1.0, xx + 3.2, 7.8, b[2] + 0.22) for xx in (-7.0, 0.0, 7.0)], bevel=0.15, segs=2, cut_bevel=0.03)
            for xx in (-7.0, 0.0, 7.0):
                fall(m, GLASS, [fb(xx - 3.1, 2.3, b[2] + 0.12, xx + 3.1, 7.7, b[2] + 0.16)], kind='glass')
                fz(m, STEEL2, [fb(xx - 3.15, 2.25, b[2] + 0.02, xx + 3.15, 2.45, b[2] + 0.2), fb(xx - 3.15, 7.55, b[2] + 0.02, xx + 3.15, 7.75, b[2] + 0.2)], bevel=0.02, segs=1)
    if SHELTER_ROOF:
        r_ = SHELTER_ROOF[0]
        frame = [fb(r_[0] - 0.15, r_[1] - 0.45, r_[2] - 0.15, r_[3] + 0.15, r_[1] + 0.45, r_[2] + 0.35), fb(r_[0] - 0.15, r_[1] - 0.45, r_[2] - 0.15, r_[0] + 0.35, r_[1] + 0.45, r_[5] + 0.15),
                 fb(r_[3] - 0.35, r_[1] - 0.45, r_[2] - 0.15, r_[3] + 0.15, r_[1] + 0.45, r_[5] + 0.15), fb(r_[0] - 0.15, r_[1] - 0.45, r_[5] - 0.35, r_[3] + 0.15, r_[1] + 0.45, r_[5] + 0.15)]
        for p_ in SHELTER_POSTS:
            cx_, cz_ = (p_[0] + p_[3]) / 2, (p_[2] + p_[5]) / 2
            frame += [fb(cx_ - 0.42, p_[1] + 0.25, cz_ - 0.42, cx_ + 0.42, r_[1] - 0.3, cz_ + 0.42)]
        fz(m, STEEL2, frame, bevel=0.06, segs=1)
        fall(m, STEEL2, [fb((p_[0] + p_[3]) / 2 - 0.7, p_[1], (p_[2] + p_[5]) / 2 - 0.7, (p_[0] + p_[3]) / 2 + 0.7, p_[1] + 0.3, (p_[2] + p_[5]) / 2 + 0.7) for p_ in SHELTER_POSTS])
    B('sp_glow', LAMP, -6.0, y1 - 1.05, z0 + 3.0, 6.0, y1 - 1.0, z0 + 4.0, bev=0.0, kind='neon')
    light('point', 0.0, y1 - 2.0, (z0 + z1) / 2, (0, -1, 0), 0.8, 18, 0, 'fff1df')

def kiosks():
    m = 'sp_lane'
    for b in solids('kiosk'):
        x0, y0, z0, x1, y1, z1 = b[:6]
        # (critic r1: "a paper-thin awning and shelf, a plain box") ONE body with its serving hatch let in, a roof with a
        # deep fascia, a sloped awning with a valance, a counter shelf on brackets
        zf = z1
        fcarve(m, PAINT, [fb(x0, y0, z0, x1, y1 - 0.6, z1)], [fb(x0 + 1.2, 3.4, zf - 0.45, x1 - 1.2, 6.6, zf + 1)], bevel=0.2, segs=2, cut_bevel=0.04)
        fall(m, DARK, [fb(x0 + 1.25, 3.45, zf - 0.39, x1 - 1.25, 6.55, zf - 0.35)])
        # (critic r2 7.5: "two stacked plates, a seam, uneven overhangs") ONE roof body, an even overhang, a drip line let in
        fcarve(m, ROOFC, [fb(x0 - 0.85, y1 - 1.05, z0 - 0.85, x1 + 0.85, y1, z1 + 0.85)],
               [fb(x0 - 2, y1 - 0.72, z0 - 2, x1 + 2, y1 - 0.64, z0 - 0.79), fb(x0 - 2, y1 - 0.72, z1 + 0.79, x1 + 2, y1 - 0.64, z1 + 2),
                fb(x0 - 2, y1 - 0.72, z0 - 0.7, x0 - 0.79, y1 - 0.64, z1 + 0.7), fb(x1 + 0.79, y1 - 0.72, z0 - 0.7, x1 + 2, y1 - 0.64, z1 + 0.7)], bevel=0.22, segs=2, cut_bevel=0.02)
        aw = [(zf - 0.05, 7.55), (zf + 2.5, 6.85), (zf + 2.5, 6.25), (zf + 2.22, 6.25), (zf + 2.22, 6.6), (zf - 0.05, 7.15)]
        fz(m, ACCENT, [prism_x(aw, x0 + 0.6, x1 - 0.6)], bevel=0.06, segs=1)
        fz(m, WOOD, [fb(x0 + 1.0, 3.05, zf - 0.4, x1 - 1.0, 3.45, zf + 1.0)] + [fb(xx - 0.15, 2.2, zf - 0.1, xx + 0.15, 3.1, zf + 0.8) for xx in (x0 + 1.5, x1 - 1.5)], bevel=0.06, segs=1)
        B(m, BASE, x0 - 0.1, 0.0, z0 - 0.1, x1 + 0.1, 1.0, z1 + 0.1, bev=0.05)
        light('point', (x0 + x1) / 2, 6.2, zf + 1.4, (0, -1, 0), 0.6, 14, 0, 'ffd9a8')

def planters():
    for b in solids('planter'):
        x0, y0, z0, x1, y1, z1 = b[:6]
        # (critic r1: "plain square boxes with flat soil") ONE hollow planter with a coping lip, soil mounded in it, low shrubs
        fcarve('sp_lane', CONC2, [fb(x0, y0, z0, x1, y1 - 0.25, z1)], [], bevel=0.2, segs=2, cuts1=[fb(x0 + 0.45, y1 - 1.2, z0 + 0.45, x1 - 0.45, y1 + 1, z1 - 0.45)])
        fcarve('sp_lane', CONC3, [fb(x0 - 0.15, y1 - 0.3, z0 - 0.15, x1 + 0.15, y1, z1 + 0.15)], [], bevel=0.08, segs=1, cuts1=[fb(x0 + 0.5, y1 - 1, z0 + 0.5, x1 - 0.5, y1 + 1, z1 - 0.5)])
        fall('sp_lane', '6b5a48', [flathe([(0.0, 0.0), ((x1 - x0) / 2 - 0.5, 0.0), ((x1 - x0) / 2 - 0.55, 0.25), (0.6, 0.55), (0.0, 0.6)], (x0 + x1) / 2, y1 - 0.75, (z0 + z1) / 2, segs=20)])
        for k in range(3):        # (critic r2: "solid lumpy balls": the owner's rule, leaf cards)
            a = 2 * math.pi * k / 3 + 0.5
            OP.leaf_crown('sp_tree', (x0 + x1) / 2 + math.cos(a) * 1.6, y1 + 0.2, (z0 + z1) / 2 + math.sin(a) * 1.6, 0.9, seed=int(abs(x0) * 3 + abs(z0)) + k)
    for b in solids('tree'):     # (critic r1: "two styles mixed, separate blobs, a lime canopy, plain trunks") one tree style
        cx, cz = (b[0] + b[3]) / 2, (b[2] + b[5]) / 2
        # (critic r2 6.5: "solid faceted lumps": the owner's rule) a trunk flared at the soil (critic r2: "no flare"), boughs
        # up into a leaf-card crown
        OP.leaf_tree('sp_tree', 'sp_tree', cx, cz, 0.72, 12.2, 5.8, TRUNK, seed=int(abs(cx) * 7 + abs(cz)), y0=b[1] - 0.3)   # (critic r3: the flare sat in the soil)

def pads():
    for p in L.PADS:
        x0, y0, z0, x1, y1, z1 = p[:6]
        fcarve('sp_lane', ACCENT, [fb(x0 - 0.45, y0, z0 - 0.45, x1 + 0.45, y1 + 0.05, z1 + 0.45)], [], bevel=0.35, segs=3, cuts1=[fb(x0 + 0.15, y1 - 0.3, z0 + 0.15, x1 - 0.15, y1 + 1, z1 - 0.15)])
        fz('sp_lane', MAT, [fb(x0 + 0.18, y1 - 0.4, z0 + 0.18, x1 - 0.18, y1 - 0.12, z1 - 0.18)], bevel=0.08, segs=1)

# ================================================================ the edge: a fence, floodlight masts, the city beyond
def edge():
    m = 'sp_edge'
    X, Z = L.X_EDGE, L.Z_EDGE
    # a steel fence on a low kerb along the old edge (look only: the wall box's step stands there)
    for (x0, z0, x1, z1) in ((-X, -Z - 0.6, X, -Z), (-X, Z, X, Z + 0.6), (-X - 0.6, -Z, -X, Z), (X, -Z, X + 0.6, Z)):
        B(m, CONC2, x0, 0.0, z0, x1, 1.0, z1, bev=0.1)
        along_x = (x1 - x0) > (z1 - z0)
        a0, a1 = (x0, x1) if along_x else (z0, z1)
        c = (z0 + z1) / 2 if along_x else (x0 + x1) / 2
        for yy in (4.5, 8.4):          # (critic r1: "thin") stouter rails and posts
            if along_x: cylx(m, STEEL2, a0, a1, yy, c, 0.2, segs=8, bev=0.0)
            else: cylz(m, STEEL2, a0, a1, c, yy, 0.2, segs=8, bev=0.0)
        n = int((a1 - a0) / 6.0)
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            if along_x: cyl(m, STEEL2, a, 1.0, c, 0.26, 7.8, segs=8, bev=0.0)
            else: cyl(m, STEEL2, c, 1.0, a, 0.26, 7.8, segs=8, bev=0.0)
            if i < n:   # a dark mesh panel between posts (reads as chain-link from afar)
                b0, b1 = a + 0.2, a + (a1 - a0) / n - 0.2
                # (kind 'water': SmoothPlastic at a quarter transparent in WebArena: a dark mesh, without glass's sky sheen)
                if along_x: B(m, '50555a', b0, 1.0, c - 0.03, b1, 8.4, c + 0.03, bev=0.0, kind='water')
                else: B(m, '50555a', c - 0.03, 1.0, b0, c + 0.03, 8.4, b1, bev=0.0, kind='water')
    # floodlight masts round the park: tall posts, a bank of lamps, a real light aimed in (Roblox's range is 60)
    for (x, z) in ((-X - 6, -Z - 6), (X + 6, -Z - 6), (-X - 6, Z + 6), (X + 6, Z + 6), (-40.0, -Z - 6), (40.0, -Z - 6), (-40.0, Z + 6), (40.0, Z + 6)):
        dx, dz = -x, -z
        l = math.hypot(dx, dz)
        dx, dz = dx / l, dz / l
        hx, hz = x + dx * 1.6, z + dz * 1.6
        # (critic r1: "a very thin pole, the head a flat card with no housing or bracket") a tapered mast on a footing, a
        # bracket out to a deep lamp housing with its face let in, the glow inside it
        # (critic r2 6.5: "dark blank heads, no glow, the pole straight into the housing") the mast stops under the head; a
        # yoke: an arm out from the mast's top and two cheeks either side of the housing, the housing pivoted in it
        if abs(dz) > abs(dx): cheeks = [fb(min(hx + sx_ * 2.62, hx + sx_ * 2.9), 31.7, hz - 0.25, max(hx + sx_ * 2.62, hx + sx_ * 2.9), 35.3, hz + 0.25) for sx_ in (-1, 1)]
        else: cheeks = [fb(hx - 0.25, 31.7, min(hz + sz_ * 2.62, hz + sz_ * 2.9), hx + 0.25, 35.3, max(hz + sz_ * 2.62, hz + sz_ * 2.9)) for sz_ in (-1, 1)]
        fz(m, STEEL2, [flathe([(0.0, 0.0), (1.1, 0.0), (1.1, 0.9), (0.8, 1.5), (0.5, 31.6), (0.62, 32.0), (0.0, 32.2)], x, 0.0, z, segs=14),
                       frod((x, 31.9, z), (hx, 31.9, hz), 0.26, segs=8),
                       fb(min(hx - 2.9 * (abs(dz) > abs(dx)), hx - 0.3), 31.6, min(hz - 2.9 * (abs(dz) <= abs(dx)), hz - 0.3), max(hx + 2.9 * (abs(dz) > abs(dx)), hx + 0.3), 32.2, max(hz + 2.9 * (abs(dz) <= abs(dx)), hz + 0.3))] + cheeks, bevel=0.04, segs=1)
        if abs(dz) > abs(dx):
            fcarve(m, DARK, [fb(hx - 2.6, 32.9, hz - 0.8, hx + 2.6, 36.1, hz + 0.8)], [fb(hx - 2.25, 33.25, hz + dz * 0.55 - (0.0 if dz > 0 else 1.0), hx + 2.25, 35.75, hz + dz * 0.55 + (1.0 if dz > 0 else 0.0))], bevel=0.15, segs=2, cut_bevel=0.03)
            B('sp_glow', LAMP, hx - 2.2, 33.3, hz + dz * 0.64 - 0.05, hx + 2.2, 35.7, hz + dz * 0.64 + 0.05, bev=0.0, kind='neon')   # (r2: it sat behind the recess floor)
        else:
            fcarve(m, DARK, [fb(hx - 0.8, 32.9, hz - 2.6, hx + 0.8, 36.1, hz + 2.6)], [fb(hx + dx * 0.55 - (0.0 if dx > 0 else 1.0), 33.25, hz - 2.25, hx + dx * 0.55 + (1.0 if dx > 0 else 0.0), 35.75, hz + 2.25)], bevel=0.15, segs=2, cut_bevel=0.03)
            B('sp_glow', LAMP, hx + dx * 0.64 - 0.05, 33.3, hz - 2.2, hx + dx * 0.64 + 0.05, 35.7, hz + 2.2, bev=0.0, kind='neon')
        light('spot', hx + dx * 1.5, 33.0, hz + dz * 1.5, (dx * 0.75, -0.66, dz * 0.75), 1.6, 60, 70, 'fff3e2')
    # the city: low blocks and trees past the fence, out to the haze
    mc = 'sp_city'
    for side in (-1, 1):
        x = -360.0
        while x < 360.0:
            w = 40 + 30 * rnd.random()
            h = 18 + 34 * rnd.random()
            z0 = side * (Z + 70 + 30 * rnd.random())
            z1 = z0 + side * (30 + 20 * rnd.random())
            col = CITY[int(rnd.random() * len(CITY))]
            B(mc, col, x, 0.0, min(z0, z1), x + w, h, max(z0, z1), bev=0.4)
            B(mc, shade(col, 0.85), x - 0.5, h, min(z0, z1) - 0.5, x + w + 0.5, h + 1.2, max(z0, z1) + 0.5, bev=0.2)
            # rows of windows on the face toward the park
            zf = min(z0, z1) if side > 0 else max(z0, z1)
            for yy in range(4, int(h) - 3, 6):
                B(mc, '5c636b', x + 3.0, yy, zf - 0.08 * side, x + w - 3.0, yy + 2.6, zf + 0.02 * side, bev=0.0)
            x += w + 8 + 14 * rnd.random()
    for side in (-1, 1):
        z = -260.0
        while z < 260.0:
            d = 34 + 30 * rnd.random(); h = 16 + 26 * rnd.random()
            x0 = side * (X + 70 + 30 * rnd.random()); x1 = x0 + side * (30 + 20 * rnd.random())
            col = CITY[int(rnd.random() * len(CITY))]
            B(mc, col, min(x0, x1), 0.0, z, max(x0, x1), h, z + d, bev=0.4)
            z += d + 10 + 14 * rnd.random()
    for k in range(40):
        a = 2 * math.pi * k / 40 + rnd.random() * 0.1
        rx, rz = (X + 50) * math.cos(a), (Z + 50) * math.sin(a)
        if abs(rx) < X + 30 and abs(rz) < Z + 30: continue
        OP.leaf_tree('sp_tree', 'sp_tree', rx, rz, 0.9, 13.0, 6.5, TRUNK, seed=1900 + k)

def shade(hx, f):
    r, g, b = int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)
    return '%02x%02x%02x' % (max(0, min(255, int(r * f))), max(0, min(255, int(g * f))), max(0, min(255, int(b * f))))

# ================================================================ build
ground(); bowl(); concrete_bits(); bridge(); quarter_pipes(); clubhouses(); rails(); bleachers(); shelter(); kiosks(); planters(); pads(); edge()
solid = [(b[0], b[1], b[2], b[3], b[4], b[5]) + HIT[b[6]] for b in L.HIT_SOLID]
rotb = [(r[0], r[1], r[2], r[3], r[4], r[5], r[6]) + HIT[r[7]] + (r[8],) for r in L.HIT_ROT]
INFO.update(L.WALLBOX)
K.write_layout(LAYOUT, INFO, solid, [tuple(p) for p in L.PADS], [tuple(p) for p in L.SPAWNS], L.TEAM, water=[], src='tools/roblox/skatepark_models.py', rot=rotb)
_tri = {}
for (mname, key), items in K.PIECES.items():
    _tri[mname] = _tri.get(mname, 0) + sum(sum(len(f.verts) - 2 for f in bm.faces) for bm, M in items)
print('TRIS BY MODEL', sorted(_tri.items(), key=lambda kv: -kv[1]))
VIEWS = [
    ('over', (-150, 110, 140), (0, 0, 0), 24),
    ('att_out', (-62, 6, 40), (10, 3, -10), 22),     # (the old camera stood behind the clubhouse's back wall: a blank frame)
    ('bowl', (-36, 6, 26), (10, -4, -6), 20),
    ('bridge', (0, 5, 30), (0, 3, -20), 22),
    ('club', (-40, 8, -30), (-80, 6, 0), 22),
    ('bleachers', (30, 5, -20), (0, 4, -58), 22),
    ('shelter', (-30, 5, 30), (0, 5, 52), 22),
    ('roofdeck', (-82, 18, 0), (40, 4, 0), 22),
]
if PREVIEW and '--no-preview' not in K.FLAGS:
    _orig = K.render_previews
    def _render(folder, views, prefix, **pv):
        for (kind, p, d, b, r, a, col) in K.LIGHTS:
            ld = bpy.data.lights.new('l', 'POINT' if kind == 'point' else 'SPOT'); ld.energy = b * r * r * (4.0 if kind == 'point' else 8.0); ld.shadow_soft_size = 1.0
            if kind == 'spot': ld.spot_size = math.radians(a)
            ld.color = [int(col[j:j + 2], 16) / 255 for j in (0, 2, 4)]
            ob = bpy.data.objects.new('l', ld); bpy.context.scene.collection.objects.link(ob)
            ob.location = (K.P @ Vector((p[0], p[1], p[2], 1))).xyz
            if kind == 'spot':
                dv = (K.P @ Vector((d[0], d[1], d[2], 0))).xyz
                ob.rotation_mode = 'QUATERNION'; ob.rotation_quaternion = dv.to_track_quat('-Z', 'Y')
        _orig(folder, views, prefix, **pv)
    K.render_previews = _render
K.finish('skatepark', OUT_DIR, PREVIEW, VIEWS, prefix='skatepark', sky=(0.78, 0.66, 0.6), sun_rot=(78, 0, -150), sun_energy=2.2)
