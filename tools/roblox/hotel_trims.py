# The hotel kit's trim and structure pieces rebuilt as one-piece models (3 Dec 2026, the prop audit, batch 3; critic
# before: cornice 5, door surrounds 5-6, lift 5, pilasters / pier / balustrade / vault rib / trophy 5-6, desk 4: "three-
# block stacking", "a stacked cap and header", "a light leak between the leaves"). Drop-in replacements for
# hotel_models.py's pieces of the same names: the same outer sizes, anchors and colour keys (structkit frame: z up, the
# front -Y; wall pieces stand out from y 0 toward -Y; ceiling pieces hang from z 0).
#   pier, pilaster(H)   one moulded body each (base, shaft, capital in one outline; the capital's step a let-in band)
#   cornice             ONE extruded moulding profile (corona, ogee, bed, frieze) with a dentil row let in under it
#   door_surround(W, H) one carved frame (jambs, head, a stepped architrave round the opening, the cap moulding), the
#                       plinth blocks fused in; the opening exactly W x H as before
#   balustrade          one extruded section (moulded base, dado, bullnose cap) with sunk fields both sides
#   doors               a fused frame, two leaves that meet behind an astragal (no light between them)
#   lift                a square-opening surround with the brass leaves flush inside it, the indicator let into the head
#   vault rib           the rib and its springers one body; trophy plinth one stepped body
#   desk                one wood body: the front, its return and the built-in work ledge carved from one block
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Matrix, Vector
import fusekit as F

CREAM, CREAM2, STONE, STONE2 = 'e3d9c7', 'd2c6b2', 'cdc2b1', 'b5aa98'
WOOD, WOOD2, BRASS, DARK = '6e5340', '5b4434', 'a89466', '3a3530'
WARM = 'ffe2b8'
Tm = lambda x, y, z: Matrix.Translation((x, y, z))
Rz = lambda a: Matrix.Rotation(a, 4, 'Z')

carve = F.carve

def along_x(pts, x0, x1, bevel=0.0):
    """a section [(d, z)] (d = how far out from the wall, toward -Y) pushed along x from x0 to x1"""
    return F.prism_solid([(d, z) for (d, z) in pts], x0, x1, M=Rz(-math.pi / 2), bevel=bevel)
    # (prism_solid runs its outline's x along -y after the turn, and its depth y along +x)

def sq_lathe(prof, M=Matrix.Identity(4)):
    """a square-section turned solid: prof [(half width, z)], its faces square to x and y"""
    return F.lathe_solid([(h * math.sqrt(2), z) for (h, z) in prof], segs=4, M=M @ Rz(math.pi / 4))

# ------------------------------------------------------------------ the pier and the pilasters
def pier():
    """ht_pier, 3.4 x 3.4 x 13.05: a moulded base, the shaft 2.6, a capital that steps out twice; the capital's lower
    step (CREAM2) a band let into the body"""
    prof = [(0.0, 0.0), (1.7, 0.0), (1.7, 0.7), (1.55, 0.85), (1.3, 1.1), (1.3, 11.9), (1.5, 12.05), (1.5, 12.45),
            (1.7, 12.6), (1.7, 13.05), (0.0, 13.05)]
    carve('plastic', CREAM, [sq_lathe(prof)], [sq_lathe([(0.0, 12.08), (1.6, 12.08), (1.6, 12.42), (0.0, 12.42)])], bevel=0.12, segs=3)
    F.emit_all('plastic', CREAM2, [sq_lathe([(0.0, 12.1), (1.47, 12.1), (1.47, 12.4), (0.0, 12.4)])])

def pilaster(H):
    """ht_pilaster (26), Mid (18), Low (14): a wall pilaster, its back at y 0.1 (into the wall); the base 3.6 wide and
    1.5 proud, the shaft 2.8 and 1.0 proud with a sunk panel, the capital 3.6 and 1.6 proud, one moulded body"""
    def sect(hw, d0, d1, z0, z1):
        return F.box(-hw, -d1, z0, hw, 0.1, z1) if d0 is None else None
    solids = [F.box(-1.8, -1.5, 0.0, 1.8, 0.1, 0.95),                                    # the base
              F.prism_solid([(-1.8, 0.95), (1.8, 0.95), (1.4, 1.25), (-1.4, 1.25)], -1.3, 0.1),   # its splay into the shaft
              F.box(-1.4, -1.0, 0.9, 1.4, 0.1, H - 1.0),                                  # the shaft
              F.prism_solid([(-1.4, H - 1.7), (1.4, H - 1.7), (1.6, H - 1.5), (1.6, H - 1.05), (-1.6, H - 1.05), (-1.6, H - 1.5)], -1.3, 0.1),
              F.box(-1.8, -1.6, H - 1.0, 1.8, 0.1, H)]                                    # the capital's top
    cuts = [F.box(-0.85, -1.3, 2.2, 0.85, -0.88, H - 2.6),                                # the sunk panel on the shaft
            F.box(-1.7, -1.6, H - 1.48, 1.7, -1.22, H - 1.08)]                            # the capital's band groove
    carve('plastic', CREAM, solids, cuts, bevel=0.14, segs=3)
    F.emit_all('plastic', CREAM2, [F.box(-0.8, -0.93, 2.25, 0.8, -0.85, H - 2.65, bevel=0.02, segs=1),   # the panel's field
                                   F.box(-1.65, -1.27, H - 1.46, 1.65, -1.2, H - 1.1, bevel=0.02, segs=1)])   # the band

# ------------------------------------------------------------------ the cornice
def cornice():
    """ht_cornice, 8 long, 2.5 high, 1.7 proud, its top at z 0: ONE moulding profile (a frieze, the bed moulding, an
    ogee up to the corona with its drip), and a row of dentils (CREAM2) under the corona, let in"""
    og = [(0.85 + 0.45 * (1 - math.cos(math.pi / 2 * k / 6)), -1.0 + 0.4 * math.sin(math.pi / 2 * k / 6)) for k in range(7)]
    prof = [(-0.05, -2.5), (0.5, -2.5), (0.62, -2.38), (0.62, -1.25), (0.85, -1.15)] + og[1:] + [(1.35, -0.55), (1.7, -0.5),
            (1.7, -0.08), (1.62, 0.0), (-0.05, 0.0)]
    F.fuse('plastic', CREAM, [along_x(prof, -4.0, 4.0)], bevel=0.05, segs=2, angle=40)
    dent = []
    for i in range(10):
        x = -3.6 + i * 0.8
        dent.append(F.box(x - 0.22, -0.95, -1.15, x + 0.22, -0.4, -0.7, bevel=0.04, segs=2))
    F.emit_all('plastic', CREAM2, dent)

# ------------------------------------------------------------------ door surrounds
def door_surround(W, H, slant=True, cap=True):
    """ht_doorS (8 x 10) and ht_doorL (16 x 14): the opening exactly W x H with its foot middle at the origin; one carved
    frame (jambs 1.4 wide, 1.2 proud, the head 1.6 high) with a stepped architrave round the opening (the inner 0.5 stands
    0.2 further out), slanted top corners, the cap moulding run along the head, the plinth blocks (CREAM2) let in at the
    feet"""
    hw = W / 2
    outer = F.box(-hw - 1.4, -0.9, 0.0, hw + 1.4, 0.1, H + 1.6)
    inner = F.box(-hw - 0.5, -1.1, 0.0, hw + 0.5, 0.1, H + 0.5)
    cm = [(0.0, 0.0), (1.35, 0.0), (1.35, 0.12), (1.7, 0.4), (1.7, 0.55), (0.0, 0.55)]   # the cap: an ovolo-ish section
    capb = along_x([(d - 0.05, H + 1.6 + z) for (d, z) in cm], -hw - 1.8, hw + 1.8) if cap else None
    s = 1.1 if slant else 0.0
    opening = F.prism_solid([(-hw, -1.0), (hw, -1.0), (hw, H - s), (hw - s, H), (-hw + s, H), (-hw, H - s)], -3.0, 1.0)
    F.fuse('plastic', CREAM, [outer, inner] + ([capb] if cap else []), cuts=[opening], bevel=0.16, segs=3)
    F.emit_all('plastic', CREAM2, [F.box(sx * (hw + 0.7) - 0.9, -1.4, 0.0, sx * (hw + 0.7) + 0.9, 0.05, 1.0, bevel=0.12, segs=3) for sx in (-1, 1)])

# ------------------------------------------------------------------ the balustrade (solid parapet)
def balustrade():
    """ht_baluster, 8 long, 1.6 deep, 3.4 high, centred on y 0: ONE extruded section (a moulded base 1.5, the dado 1.1,
    a bullnose cap 1.6) with a sunk field on both faces (CREAM2 at its floor)"""
    sec = [(-0.75, 0.0), (0.75, 0.0), (0.75, 0.55), (0.62, 0.7), (0.55, 0.85), (0.55, 2.7), (0.68, 2.8), (0.8, 2.92),
           (0.8, 3.2), (0.72, 3.33), (0.6, 3.4), (-0.6, 3.4), (-0.72, 3.33), (-0.8, 3.2), (-0.8, 2.92), (-0.68, 2.8),
           (-0.55, 2.7), (-0.55, 0.85), (-0.62, 0.7), (-0.75, 0.55)]
    body = along_x([(-y, z) for (y, z) in sec], -4.0, 4.0)
    cuts = [F.box(-3.3, sy * 0.55 - 0.25, 1.2, 3.3, sy * 0.55 + 0.25, 2.4) for sy in (-1, 1)]
    for c, sy in zip(cuts, (-1, 1)):                                       # (only 0.15 deep into each face)
        c.location.y += sy * 0.1
    carve('plastic', CREAM, [body], cuts, bevel=0.03, segs=2)
    F.emit_all('plastic', CREAM2, [F.box(-3.25, sy * 0.4 - 0.02, 1.25, 3.25, sy * 0.4 + 0.02, 2.35, bevel=0.01, segs=1) for sy in (-1, 1)])

# ------------------------------------------------------------------ double doors and the lift
def doors():
    """ht_doors, 7 x 9.6 (wall piece): the door surrounds' language at this size (jambs 0.9, a stepped architrave round
    the 5.2 x 8.7 opening, the cap moulding along the head, plinth blocks), two wooden leaves meeting behind an astragal,
    each with two raised panels let in, brass pulls"""
    outer = F.box(-3.5, -0.75, 0.0, 3.5, 0.1, 9.25)
    inner = F.box(-2.95, -0.92, 0.0, 2.95, 0.1, 9.05)
    cm = [(0.0, 0.0), (0.85, 0.0), (0.85, 0.08), (1.0, 0.22), (1.0, 0.35), (0.0, 0.35)]
    capb = F.prism_x([(-d + 0.05, 9.25 + z) for (d, z) in cm], -3.5, 3.5)
    F.fuse('plastic', CREAM, [outer, inner, capb], cuts=[F.box(-2.6, -3.0, -1.0, 2.6, 1.0, 8.7)], bevel=0.12, segs=3)
    F.emit_all('plastic', CREAM2, [F.box(sx * 3.05 - 0.45, -1.0, 0.0, sx * 3.05 + 0.45, 0.05, 0.75, bevel=0.08, segs=2) for sx in (-1, 1)])
    for sx in (-1, 1):
        x0, x1 = (0.0, 2.6) if sx > 0 else (-2.6, 0.0)
        leaf = F.box(x0, -0.42, 0.0, x1, 0.0, 8.7)
        cuts = [F.box(sx * 1.32 - 0.85, -0.6, z - 1.4, sx * 1.32 + 0.85, -0.3, z + 1.4) for z in (2.3, 6.2)]
        carve('wood', WOOD, [leaf], cuts, bevel=0.06, segs=2, cut_bevel=0.03)
        F.emit_all('wood', WOOD2, [F.box(sx * 1.32 - 0.7, -0.38, z - 1.25, sx * 1.32 + 0.7, -0.25, z + 1.25, bevel=0.06, segs=2) for z in (2.3, 6.2)])
        F.emit_all('plastic', BRASS, [F.box(sx * 0.35 - 0.1, -0.62, 3.7, sx * 0.35 + 0.1, -0.35, 4.9, bevel=0.06, segs=2)])
    F.emit_all('wood', WOOD2, [F.box(-0.09, -0.52, 0.0, 0.09, -0.3, 8.7, bevel=0.04, segs=2)])   # the astragal over the meeting edges

def lift():
    """ht_lift (wall piece, 11.6 x 12.15): the door surround with a square opening 8 x 10, two brass leaves flush inside
    it meeting at the middle, the floor indicator let into the head"""
    door_surround(8, 10, slant=False)
    for sx in (-1, 1):
        x0, x1 = (0.01, 3.97) if sx > 0 else (-3.97, -0.01)                  # (0.03 clear of the opening's faces: they flickered)
        F.fuse('plastic', BRASS, [F.box(x0, -0.35, 0.0, x1, 0.05, 9.97)], bevel=0.05, segs=2)
    F.fuse('plastic', DARK, [F.box(-1.5, -1.16, 10.35, 1.5, -0.6, 11.25)], bevel=0.06, segs=2)   # the indicator's plate, set in the head
    F.emit_all('neon', WARM, [F.box(-1.1, -1.2, 10.6, 1.1, -1.1, 11.0, bevel=0.02, segs=1)])

# ------------------------------------------------------------------ the vault rib and the trophy's plinth
def vault_rib(R=46.25, ZC=-20.25, n=44, rb=2.0, foot=15.0):
    """ht_vaultrib: ONE sweep, no joins. A moulded section (a chamfered step down each side to a narrower soffit with a
    rounded bead along its middle) runs round the vault's arc; toward the ends the moulding fades out into a plain, deeper
    section, which bends down (radius rb) into a vertical corbel leg against the wall (its back at x 26.2, its face at
    23.4 like the old springer block) that narrows to its foot at z foot. The section is carried by the path's own
    normal, so there is no ledge or fin where the rib meets its springer (critic r2)"""
    ro0, ri0 = R + 0.05, R - 1.8
    def sec(e, w, ui, uo):
        s, bd = 0.3 * (1 - e), 0.12 * (1 - e)                                 # (the step and the bead fade out; points stay distinct)
        return [(-w, uo), (w, uo), (w, ui + 0.55), (w - s, ui + 0.25), (w - s, ui), (0.42, ui), (0.3, ui - bd), (0.0, ui - 1.2 * bd),
                (-0.3, ui - bd), (-0.42, ui), (-(w - s), ui), (-(w - s), ui + 0.25), (-w, ui + 0.55)]
    ri_e = ri0 - 0.9
    rc_e = (ri_e + ro0) / 2                                                   # the centreline's radius at the plain ends
    hu = (ro0 - ri_e) / 2
    xv = 26.2 - hu                                                            # the vertical leg's centreline
    tb = math.asin((xv - rb * (1 - math.sin(math.asin(0.53)))) / rc_e)        # (first guess) ...
    for _ in range(20):                                                       # ... then solve rc_e sin(tb) + rb (1 - sin tb) = xv
        tb = math.asin(max(-1.0, min(1.0, (xv - rb * (1 - math.sin(tb))) / rc_e)))
    rows = []                                                                 # (P(x, z), N(x, z), e, w, ui, uo)
    for i in range(n + 1):                                                    # the arc
        th = -tb + 2 * tb * i / n
        e = min(1.0, max(0.0, (abs(th) / tb - 0.72) / 0.26)); e = e * e * (3 - 2 * e)
        ri = ri0 - 0.9 * e; rc = (ri + ro0) / 2
        N = (math.sin(th), math.cos(th))
        rows.append(((rc * N[0], ZC + rc * N[1]), N, e, 1.2 + 0.05 * e, ri - rc, ro0 - rc))
    def end(sx):
        Pb = (sx * rc_e * math.sin(tb), ZC + rc_e * math.cos(tb))
        C = (Pb[0] - sx * rb * math.sin(tb), Pb[1] - rb * math.cos(tb))
        out = []
        for k in range(1, 9):                                                 # the bend
            ph = tb + (math.pi / 2 - tb) * k / 8
            N = (sx * math.sin(ph), math.cos(ph))
            out.append(((C[0] + rb * N[0], C[1] + rb * N[1]), N, 1.0, 1.25, -hu, hu))
        z_top = out[-1][0][1]
        for k in range(1, 6):                                                 # the corbel leg, narrowing to its foot
            f = k / 5
            g = f * f                                                         # (eased in: no pinch where the bend meets the leg)
            out.append(((sx * xv, z_top + (foot - z_top) * f), (sx * 1.0, 0.0), 1.0, 1.25 - 0.2 * g, -hu + 0.75 * g, hu))
        return out
    rows = list(reversed(end(-1))) + rows + end(1)
    bm = bmesh.new()
    rings = []
    for (P, N, e, w, ui, uo) in rows:
        rings.append([bm.verts.new((P[0] + N[0] * u, y, P[1] + N[1] * u)) for (y, u) in sec(e, w, ui, uo)])
    for a_, b_ in zip(rings, rings[1:]):
        k = len(a_)
        for j in range(k): bm.faces.new((a_[j], a_[(j + 1) % k], b_[(j + 1) % k], b_[j]))
    bm.faces.new(rings[0]); bm.faces.new(list(reversed(rings[-1])))
    F.fuse('plastic', CREAM2, [F.bm_solid(bm, bevel=0.1, segs=3)], mode='before')

def trophy_plinth():
    """the trophy's plinth (8 x 8 x 2.8): ONE stepped stone body (the lower step chamfering into the upper), the upper
    step's top a lighter stone inlay that the cup stands on (old: two slabs stacked)"""
    F.carve('plastic', STONE2, [F.sq_lathe([(0.0, 0.0), (4.0, 0.0), (4.0, 1.35), (3.55, 1.6), (3.2, 1.6), (3.2, 2.8), (0.0, 2.8)])],
            [F.box(-2.9, -2.9, 2.68, 2.9, 2.9, 3.5)], bevel=0.25, segs=3, cut_bevel=0.03)
    F.emit_all('plastic', STONE, [F.box(-2.86, -2.86, 2.7, 2.86, 2.86, 2.79, bevel=0.03, segs=1)])

# ------------------------------------------------------------------ the reception desk
def desk():
    """ht_desk, 15 x 3.2 x 3.75: ONE wood body carved from a block. The guests' front has five sunk panels holding raised
    fields, a dark kick let in at the foot and the stone counter over it. The staff's side is a worktop over two knee
    spaces between three drawer pedestals, every end in one plane with the front"""
    L = 15.0
    body = [F.box(-L / 2, -0.7, 0.0, L / 2, 0.9, 3.4), F.box(-L / 2, 0.85, 0.0, L / 2, 2.2, 2.8)]
    cuts = [F.box(-L / 2 + 1.5 + i * 3.0 - 1.2, -0.9, 0.7, -L / 2 + 1.5 + i * 3.0 + 1.2, -0.55, 2.9) for i in range(5)]
    cuts.append(F.box(-L / 2 - 1, -0.95, -1.0, L / 2 + 1, -0.45, 0.4))                     # the kick's recess
    for x0, x1 in ((-5.8, -1.95), (1.95, 5.8)):                                           # the knee spaces
        cuts.append(F.box(x0, 1.15, -1.0, x1, 3.0, 2.42))
    fronts = []                                                                          # drawer recesses on the pedestals
    for (xa, xb) in ((-7.3, -6.0), (-1.75, -0.08), (0.08, 1.75), (6.0, 7.3)):
        for (za, zb) in ((0.3, 0.95), (1.07, 1.72), (1.84, 2.38)):
            cuts.append(F.box(xa, 2.06, za, xb, 3.0, zb))
            fronts.append((xa, xb, za, zb))
    carve('wood', WOOD, body, cuts, bevel=0.14, segs=3, cut_bevel=0.03)
    F.emit_all('wood', WOOD2, [F.box(-L / 2 + 1.5 + i * 3.0 - 1.0, -0.62, 0.9, -L / 2 + 1.5 + i * 3.0 + 1.0, -0.5, 2.7, bevel=0.06, segs=2) for i in range(5)])
    F.emit_all('wood', WOOD2, [F.box(xa + 0.05, 2.08, za + 0.05, xb - 0.05, 2.17, zb - 0.05, bevel=0.03, segs=2) for (xa, xb, za, zb) in fronts])
    F.emit_all('plastic', DARK, [F.box((xa + xb) / 2 - 0.22, 2.15, (za + zb) / 2 - 0.05, (xa + xb) / 2 + 0.22, 2.27, (za + zb) / 2 + 0.05, bevel=0.03, segs=1) for (xa, xb, za, zb) in fronts])
    F.emit_all('plastic', DARK, [F.box(-L / 2 + 0.05, -0.5, 0.0, L / 2 - 0.05, -0.4, 0.38, bevel=0.03, segs=1)])
    F.fuse('plastic', STONE, [F.box(-L / 2 - 0.3, -1.0, 3.38, L / 2 + 0.3, 1.0, 3.75)], bevel=0.12, segs=3)
