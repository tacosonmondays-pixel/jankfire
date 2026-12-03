# The hub playground's worst pieces rebuilt as one-piece models (3 Dec 2026, the prop audit; critic before: pg_shaft 3,
# pg_pod 3, pg_gantry 4). Drop-in replacements for playground_models.py's pieces of the same names: the same sizes,
# anchors and colour keys (structkit frame: z up, the front -Y).
#   pg_shaft   one 16 x 16 x 16 length of pylon, now ONE extruded section (the fins and the rib grooves are in the
#              profile), so Studio stretching it along its height changes nothing but its length (no caps to squash)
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
    zs = [z0, z0 + 0.04, z1 - 0.04, z1]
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

def shaft():
    """the pylon's section: a 16 square with rounded corners, two fins on each face, a rib groove between them"""
    pts = []
    h, r = 8.0, 1.6
    for q in range(4):                                       # one side at a time, counter-clockwise, front (-Y) first
        M = Matrix.Rotation(q * math.pi / 2, 2)
        side = []
        for k in range(5):                                   # the corner's round, from the previous side into this one
            a = math.radians(180 + 90 * k / 4)
            side.append((-h + r + r * math.cos(a), -h + r + r * math.sin(a)))
        for (x, y) in [(-5.8, -h), (-5.8, -h - 0.5), (-3.4, -h - 0.5), (-3.4, -h), (-2.8, -h), (-2.8, -h + 0.3),
                       (2.8, -h + 0.3), (2.8, -h), (3.4, -h), (3.4, -h - 0.5), (5.8, -h - 0.5), (5.8, -h)]:
            side.append((x, y))
        for (x, y) in side:
            v = M @ Vector((x, y))
            pts.append((v.x, v.y))
    body = _extrude_z(pts, 0.0, 16.0, round_v=0.12)
    F.emit_all('concrete', CONC, [body])

def pod():
    F.fuse('plastic', GRAPH, [F.box(-7.8, -7.8, -7.8, 7.8, 7.8, 7.8)], bevel=2.4, segs=4)
    # the amber band: a ring let into the body at its middle (its faces 0.15 proud of the flats, inside the rounded corners)
    band = _extrude_z([(x * 7.95 / 7.8, y * 7.95 / 7.8) for (x, y) in _rrect(7.8, 2.4, 6)], -0.55, 0.55)
    F.emit_all('neon', AMBERGLOW, [band])
    rings = []
    for a in range(4):
        M = Matrix.Rotation(a * math.pi / 2, 4, 'Z')
        for zz in (-4.0, 4.0):                                # a porthole in each half, clear of the band
            rings.append(F.lathe_solid([(0.0, 0.0), (2.4, 0.0), (2.4, 0.35), (1.7, 0.35), (1.6, 0.12), (0.0, 0.12)], segs=28,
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
    F.fuse('plastic', GRAPH, [F.box(-13.0, -1.2, 13.2, 13.0, 1.2, 15.0), F.box(-13.0, -1.0, 0.8, -11.0, 1.0, 14.0),
                              F.box(11.0, -1.0, 0.8, 13.0, 1.0, 14.0)],
           cuts=[F.box(-10.8, -0.7, 12.9, 10.8, 0.7, 13.35)], bevel=0.35, segs=3)
    for sx in (-12.0, 12.0):
        F.fuse('plastic', PALE, [F.box(sx - 1.0, -1.0, 0.0, sx + 1.0, 1.0, 0.85)], bevel=0.25, segs=2)
    F.emit_all('neon', WARM, [F.box(-10.75, -0.65, 13.22, 10.75, 0.65, 13.3)])

BUILDS = (('pg_shaft', shaft), ('pg_pod', pod), ('pg_gantry', gantry))

if __name__ == '__main__':
    reset()
    for name, fn in BUILDS:
        fn(); keep(name)
    export_all('playground_props.glb')
