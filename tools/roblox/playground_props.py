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

BUILDS = (('pg_shaft', shaft), ('pg_shaftL', lambda: shaft(32.0, 16.0)), ('pg_shaftB', lambda: shaft(32.0, 32.0)),
          ('pg_collar', collar), ('pg_collarL', lambda: collar(32.0, 16.0)), ('pg_collarB', lambda: collar(32.0, 32.0)),
          ('pg_pod', pod), ('pg_gantry', gantry))

if __name__ == '__main__':
    reset()
    for name, fn in BUILDS:
        fn(); keep(name)
    export_all('playground_props.glb')
