# The hub playground's worst pieces rebuilt as one-piece models (3 Dec 2026, the prop audit; critic before: pg_shaft 3,
# pg_pod 3, pg_gantry 4). Drop-in replacements for playground_models.py's pieces of the same names: the same sizes,
# anchors and colour keys (structkit frame: z up, the front -Y).
#   pg_shaft   one 16 x 16 x 16 length of pylon, now ONE extruded section (the fins and the rib grooves are in the
#              profile), so Studio stretching it along its height changes nothing but its length (no caps to squash)
#   pg_shaftL, pg_shaftB, pg_collar, pg_collarL, pg_collarB: the same drawn at 32 x 16 and 32 x 32 (StructurePass
#              stretched the 16 ones across, 2 x 1.73 x 3 at worst: the owner's no-squash rule)
#   pg_pod     the grapple pod, 16 x 16 x 16 centred on its block (z -8..8), its clamp to z 10.4: one rounded body,
#              the amber band let into a groove round its middle, the portholes recessed and centred in each half, the
#              clamp one turned piece (old: a plate sandwiched through the body, rings running into it, a stacked knob)
#   pg_gantry  a sign gantry 26 x 2.4 x 15: the posts and the beam one body, pale feet as flush bands, the lit strip let
#              into the beam's underside (old: posts and beam stacked, a loose sliver under the beam)
#   run alone: blender -b --factory-startup -P tools/roblox/playground_props.py -- <out_dir>   (playground_props.glb)
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Matrix, Vector
from structkit import *
import fusekit as F

CONC, PALE, MIDC, RIB, GRAPH, DARK = '8b8d93', 'a9abaf', '7d8088', '6a6e77', '4d515a', '34363d'
TOP, AMBERGLOW, AMBER, WARM = '5c6068', 'f0c468', 'd6a738', 'f2dcc0'

def _extrude_z(pts, z0, z1, round_v=0.0):
    """a closed outline [(x, y), ...] (counter-clockwise from above) extruded up from z0 to z1; thin end rings keep the
    long sides' shading clean, and round_v rounds only the vertical edges (the ends stay sharp: shafts stack)"""
    bm = bmesh.new()
    zs = [z0, z0 + 0.15, z1 - 0.15, z1]                      # (0.15: thinner end bands showed as a sliver on top, where players stand)
    rings = [[bm.verts.new((x, y, z)) for (x, y) in pts] for z in zs]
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    n = len(pts)
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    if round_v > 0:
        vert = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 1.0 and len(e.link_faces) == 2 and e.calc_face_angle(0) > 0.5]
        bmesh.ops.bevel(bm, geom=vert, offset=round_v, offset_type='OFFSET', segments=2, profile=0.5, affect='EDGES', clamp_overlap=True)
    return F.bm_solid(bm)

def _shaft_section(w, d):
    """the pylon's section w x d: rounded corners, two fins near each side's ends, a rib groove between them"""
    pts = []
    r = 1.6
    sides = [((-w / 2, -d / 2), (1, 0), w), ((w / 2, -d / 2), (0, 1), d), ((w / 2, d / 2), (-1, 0), w), ((-w / 2, d / 2), (0, -1), d)]
    for (sx, sy), (dx, dy), L in sides:
        nx, ny = dy, -dx                                       # (the outward normal of this side)
        P = lambda u, v: (sx + dx * u + nx * v, sy + dy * u + ny * v)
        for k in range(5):                                     # the corner's round, from the previous side into this one
            a = math.radians(90 * k / 4)
            u, v = r - r * math.sin(a), -(r - r * math.cos(a))
            pts.append(P(u, v) if k else P(0.0, -r))
        f0 = 2.2                                               # the fins: 2.4 wide, 0.5 out, 2.2 in from the side's ends
        fins = [f0] + ([L / 2 - 1.2] if L > 20 else []) + [L - f0 - 2.4]   # (a long side gets a middle fin: two panels, critic r4)
        for i, fx in enumerate(fins):
            for (u, v) in [(fx, 0.0), (fx, 0.5), (fx + 2.4, 0.5), (fx + 2.4, 0.0)]:
                pts.append(P(u, v))
            if i + 1 < len(fins):                              # the rib groove to the next fin
                g0, g1 = fx + 3.0, fins[i + 1] - 0.6
                for (u, v) in [(g0, 0.0), (g0, -0.3), (g1, -0.3), (g1, 0.0)]:
                    pts.append(P(u, v))
    return pts

def shaft(w=16.0, d=16.0):
    """one 16-long length of pylon of section w x d: ONE extruded section, so stretching it along its height is
    harmless; drawn at each footprint the playground uses (16 x 16, 32 x 16, 32 x 32) instead of stretched across"""
    F.emit_all('concrete', CONC, [_extrude_z(_shaft_section(w, d), 0.0, 16.0, round_v=0.12)])

def collar(w=16.0, d=16.0):
    """the band round a pylon of section w x d: a rounded slab 0.8 x k proud of the shaft and 2.4 x k tall, k =
    sqrt(max(w, d) / 16) as the playground sizes it; drawn at each footprint, never stretched (the owner's rule)"""
    k = math.sqrt(max(w, d) / 16.0)
    W, D, H, R = w + 1.6 * k, d + 1.6 * k, 2.4 * k, 2.0 * k
    pts = []
    for q in range(4):
        cx, cy_ = [(W / 2 - R, D / 2 - R), (-W / 2 + R, D / 2 - R), (-W / 2 + R, -D / 2 + R), (W / 2 - R, -D / 2 + R)][q]
        for j in range(7):
            a = math.radians(90 * q + 90 * j / 6)
            pts.append((cx + R * math.cos(a), cy_ + R * math.sin(a)))
    F.fuse('plastic', PALE, [_extrude_z(pts, 0.0, H)], bevel=0.25, segs=2, angle=40)

def pod():
    F.fuse('plastic', GRAPH, [F.box(-7.8, -7.8, -7.8, 7.8, 7.8, 7.8)], bevel=2.4, segs=4)
    # the amber band: a ring let into the body at its middle (its faces 0.15 proud of the flats, inside the rounded corners)
    band = _extrude_z([(x * 7.95 / 7.8, y * 7.95 / 7.8) for (x, y) in _rrect(7.8, 2.4, 6)], -0.55, 0.55)
    F.emit_all('neon', AMBERGLOW, [band])
    rings = []
    for a in range(4):
        M = Matrix.Rotation(a * math.pi / 2, 4, 'Z')
        for zz in (-3.45, 3.45):                              # a porthole in each half, centred by eye between the band and the
            rings.append(F.lathe_solid([(0.0, 0.0), (1.8, 0.0), (1.8, 0.35), (1.3, 0.35), (1.2, 0.12), (0.0, 0.12)], segs=28,   # rounded edge (critic r4)
                                       M=M @ Matrix.Translation((0, -7.7, zz)) @ Matrix.Rotation(math.pi / 2, 4, 'X')))
    F.emit_all('plastic', PALE, rings)
    F.emit_all('plastic', PALE, [F.lathe_solid([(0.0, 7.5), (2.7, 7.5), (2.7, 8.6), (1.8, 9.2), (1.5, 10.4), (0.0, 10.4)], segs=24)])  # the clamp

def _rrect(h, r, n):
    """a square 2h across with rounded corners of radius r, counter-clockwise, as (x, y) points"""
    pts = []
    for q in range(4):
        cx, cy_ = [(h - r, h - r), (-h + r, h - r), (-h + r, -h + r), (h - r, -h + r)][q]
        for k in range(n + 1):
            a = math.radians(90 * q + 90 * k / n)
            pts.append((cx + r * math.cos(a), cy_ + r * math.sin(a)))
    return pts

def gantry():
    F.fuse('plastic', GRAPH, [F.box(-13.0, -1.2, 13.2, 13.0, 1.2, 15.0, bevel=0.3), F.box(-13.0, -1.2, 0.8, -11.0, 1.2, 14.4, bevel=0.3),
                              F.box(11.0, -1.2, 0.8, 13.0, 1.2, 14.4, bevel=0.3)],
           cuts=[F.box(-10.8, -0.7, 12.9, 10.8, 0.7, 13.35, bevel=0.08)], mode='before')   # (legs full depth, bevels before the groove: critic r3)
    for sx in (-12.0, 12.0):
        F.fuse('plastic', PALE, [F.box(sx - 1.0, -1.0, 0.0, sx + 1.0, 1.0, 0.85)], bevel=0.25, segs=2)
    F.emit_all('neon', WARM, [F.box(-10.75, -0.65, 13.22, 10.75, 0.65, 13.3)])

# ---------------------------------------------------------------- batch 3 (3 Dec): footing, decks, stone, masthead, chevron
def footing():
    """pg_footing, 22 x 22 x 6: ONE concrete plinth, the 22 foot chamfering straight into its 19 top (critic r1: no band,
    no groove: it read as a slab on a base)"""
    F.fuse('concrete', MIDC, [F.sq_lathe([(0.0, 0.0), (11.0, 0.0), (11.0, 2.6), (9.5, 6.0), (0.0, 6.0)])], bevel=0.35, segs=3)   # (r2: one slope to the top)

def _ring_cut(h, depth, z0, z1):
    """a square ring cutter round a square body of half width h: takes depth off its faces between z0 and z1"""
    bm = bmesh.new()
    pts_o = [(-h - 1, -h - 1), (h + 1, -h - 1), (h + 1, h + 1), (-h - 1, h + 1)]
    pts_i = [(-h + depth, -h + depth), (h - depth, -h + depth), (h - depth, h - depth), (-h + depth, h - depth)]
    o0 = [bm.verts.new((x, y, z0)) for (x, y) in pts_o]; o1 = [bm.verts.new((x, y, z1)) for (x, y) in pts_o]
    i0 = [bm.verts.new((x, y, z0)) for (x, y) in pts_i]; i1 = [bm.verts.new((x, y, z1)) for (x, y) in pts_i]
    for k in range(4):
        j = (k + 1) % 4
        bm.faces.new((o0[k], o0[j], o1[j], o1[k])); bm.faces.new((i0[j], i0[k], i1[k], i1[j]))
        bm.faces.new((o1[k], o1[j], i1[j], i1[k])); bm.faces.new((o0[j], o0[k], i0[k], i0[j]))
    return F.bm_solid(bm)

def deck(w, d, foot=1.7, kick=(-4.9, -5.0, -3.6)):
    """pg_deckA..G (w x d, 16 thick, centred on z 0) and pg_stone (16 x 16): ONE concrete body (full size above, a
    recessed foot below), its walking face a pale inlay with the dark tread inside, a lit amber slot let into each side
    (old: a pale plate stacked on a body with a gold seam between, critic 6; the stone's body leaned in like a pot, 5)"""
    hw, hd = w / 2, d / 2
    k_top, t0, t1 = kick                                                               # (the foot's top, the taper's span)
    body = [F.box(-hw, -hd, t1, hw, hd, 8.0),
            _taper(hw, hd, foot, t0, t1),
            F.box(-hw + foot, -hd + foot, -8.0, hw - foot, hd - foot, k_top)]
    sl = 0.5
    cuts = [F.box(-hw + 0.8, -hd + 0.8, 7.75, hw - 0.8, hd - 0.8, 9.0)]                     # the inlay's bed
    for (L, ax, s) in ((w, 'x', -1), (w, 'x', 1), (d, 'y', -1), (d, 'y', 1)):
        m = max(2.4, 0.2 * L)                                                          # (critic r1: shorter, clear of the corners)
        if ax == 'x': cuts.append(F.box(-hw + m, s * hd - 0.4, 5.0, hw - m, s * hd + 0.4, 5.0 + sl))
        else: cuts.append(F.box(s * hw - 0.4, -hd + m, 5.0, s * hw + 0.4, hd - m, 5.0 + sl))
    F.carve('concrete', MIDC, body, cuts, bevel=0.5, segs=3, cut_bevel=0.04)
    F.emit_all('plastic', PALE, [F.box(-hw + 0.84, -hd + 0.84, 7.77, hw - 0.84, hd - 0.84, 7.97, bevel=0.06, segs=2)])
    F.emit_all('plastic', TOP, [F.box(-hw + 2.0, -hd + 2.0, 7.9, hw - 2.0, hd - 2.0, 7.99, bevel=0.03, segs=1)])
    glow, back = [], []
    for (L, ax, s) in ((w, 'x', -1), (w, 'x', 1), (d, 'y', -1), (d, 'y', 1)):
        m = max(2.4, 0.2 * L) + 0.05
        if ax == 'x':
            glow.append(F.box(-hw + m, s * hd - s * 0.27 - 0.05, 5.07, hw - m, s * hd - s * 0.27 + 0.05, 5.43))
            back.append(F.box(-hw + m, s * hd - s * 0.38 - 0.03, 5.03, hw - m, s * hd - s * 0.38 + 0.03, 5.47))
        else:
            glow.append(F.box(s * hw - s * 0.27 - 0.05, -hd + m, 5.07, s * hw - s * 0.27 + 0.05, hd - m, 5.43))
            back.append(F.box(s * hw - s * 0.38 - 0.03, -hd + m, 5.03, s * hw - s * 0.38 + 0.03, hd - m, 5.47))
    F.emit_all('neon', AMBERGLOW, glow)
    F.emit_all('plastic', DARK, back)

def _taper(hw, hd, foot, z0, z1):
    """the chamfer from the deck's foot (inset by foot) at z0 up to its full size at z1"""
    bm = bmesh.new()
    lo = [bm.verts.new((sx * (hw - foot), sy * (hd - foot), z0)) for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    hi = [bm.verts.new((sx * hw, sy * hd, z1)) for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    bm.faces.new(list(reversed(lo))); bm.faces.new(hi)
    for k in range(4):
        j = (k + 1) % 4
        bm.faces.new((lo[k], lo[j], hi[j], hi[k]))
    return F.bm_solid(bm)

def stone(): deck(16.0, 16.0, foot=0.7, kick=(-6.9, -7.0, -6.3))      # (critic r1: a shallow toe-kick, not a box on a box)

def masthead():
    """pg_masthead, 17.6 x 17.6 x 25 (stands on the mast's top): ONE graphite housing (a collar flaring into the lamp
    box, the cap within its width), a floodlight on each face recessed into it as a grid of six lit cells, a thick mast
    rising out of the roof through a blended collar to a pale cup holding the amber beacon (critic r1: no plank slats, no
    pale seams, no thin pin)"""
    hous = [F.sq_lathe([(0.0, 0.0), (8.8, 0.0), (8.8, 1.9), (8.5, 2.4), (8.5, 11.3), (8.8, 11.7), (8.8, 12.8), (0.0, 12.8)]),
            F.lathe_solid([(0.0, 12.0), (3.0, 12.0), (2.4, 12.9), (1.8, 13.6), (1.5, 14.4), (1.4, 15.2), (1.4, 22.6), (0.0, 22.6)], segs=24)]
    cuts = []
    for a in range(4):
        M = Matrix.Rotation(a * math.pi / 2, 4, 'Z')
        cuts.append(F.box(-5.6, -9.5, 4.1, 5.6, -8.1, 9.7, M=M))
    F.carve('plastic', GRAPH, hous, cuts, bevel=0.3, segs=3, cut_bevel=0.05)
    for a in range(4):
        M = Matrix.Rotation(a * math.pi / 2, 4, 'Z')
        F.emit_all('plastic', DARK, [F.box(-5.55, -8.25, 4.15, 5.55, -8.12, 9.65, M=M)])
        cells = []                                                                     # (r2: round lamps, not window panes)
        for (cx, cz) in [(x, z) for x in (-3.6, 0.0, 3.6) for z in (5.65, 8.15)]:
            cells.append(F.cyl(1.05, -8.3, -8.12, x=cx, segs=24, axis='y', M=M @ Matrix.Translation((0, 0, cz))))
        F.emit_all('neon', WARM, cells)
    F.fuse('plastic', PALE, [F.lathe_solid([(0.0, 22.3), (1.6, 22.3), (1.75, 22.9), (1.75, 23.2), (0.0, 23.2)], segs=24)], bevel=0.08, segs=2)
    F.emit_all('neon', AMBERGLOW, [F.lathe_solid([(0.0, 23.0), (1.3, 23.15), (1.4, 23.8), (1.1, 24.6), (0.6, 24.95), (0.0, 25.0)], segs=24)])

def _band_sq(h, z0, z1):
    return F.sq_lathe([(0.0, z0), (h, z0), (h, z1), (0.0, z1)])

def chevron():
    """pg_chevron, 9 x 7 x 0.15: the painted arrow pointing -Y, ONE flat body with its caps triangulated by hand (two
    convex arms; automatic fills bridged the notch), no bevel so the flat top shades flat, the arms equal"""
    P = [(-4.5, 1.0), (0.0, -3.5), (4.5, 1.0), (4.5, 3.5), (0.0, -1.0), (-4.5, 3.5)]
    tris = [(0, 1, 4), (0, 4, 5), (1, 2, 3), (1, 3, 4)]
    bm = bmesh.new()
    lo = [bm.verts.new((u, v, 0.0)) for (u, v) in P]
    hi = [bm.verts.new((u, v, 0.15)) for (u, v) in P]
    for (a_, b_, c_) in tris:
        bm.faces.new((hi[a_], hi[b_], hi[c_])); bm.faces.new((lo[c_], lo[b_], lo[a_]))
    for k in range(6):
        j = (k + 1) % 6
        bm.faces.new((lo[k], lo[j], hi[j], hi[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    from structkit import _emit
    _emit('plastic_' + AMBER, bm, Matrix.Identity(4))

BUILDS = (('pg_shaft', shaft), ('pg_shaftL', lambda: shaft(32.0, 16.0)), ('pg_shaftB', lambda: shaft(32.0, 32.0)),
          ('pg_collar', collar), ('pg_collarL', lambda: collar(32.0, 16.0)), ('pg_collarB', lambda: collar(32.0, 32.0)),
          ('pg_pod', pod), ('pg_gantry', gantry), ('pg_footing', footing), ('pg_stone', stone), ('pg_masthead', masthead),
          ('pg_chevron', chevron)) + tuple(('pg_deck' + n, (lambda w=w, d=d: deck(w, d))) for n, (w, d) in
          (('A', (64, 64)), ('B', (64, 48)), ('C', (48, 48)), ('D', (48, 32)), ('E', (64, 32)), ('F', (64, 16)), ('G', (32, 48))))

if __name__ == '__main__':
    reset()
    for name, fn in BUILDS:
        fn(); keep(name)
    export_all('playground_props.glb')
