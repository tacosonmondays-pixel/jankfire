# The arenas' vehicles in Rivals' language (main, 28 Nov 2026: "carry on with the other vehicles in the same Rivals
# language: stylised, chamfered, bold flat colour blocks, toy-solid proportions, same footprints and collision"). The
# same build as toy_cars.py: chamfered extruded profiles (one crisp facet on every hard edge), chunky parts, flat colours,
# one accent each, few triangles. Each is drawn in its own frame (front +z, feet on y 0, centred) at the size of the
# collision box it dresses, and placed with place_box(), the way vehicle_port.fit placed the web ports:
#   wagon(model, M, L, W, H, cols, broken=False)       a farm wagon (Desert v2: broken; Bazaar v2: under its load)
#   lifeboat(model, M, L, W, H, cols)                  an enclosed lifeboat (Platform)
#   rowboat(model, M, L, W, H, cols)                   a rowing boat (Arctic Cabin)
#   toytrain(model, M, L, W, H, cols)                  the giant toy train (Crate's backdrop)
import math
import bmesh
from mathutils import Matrix, Vector
import arenakit as K
from arenakit import Tr, Ry, Rx, Rz
from toy_cars import extrude_zy, arc, side_plate, _ring_x

D = math.radians

def place_box(box, yaw):
    """(M, L, W, H): the frame that puts a vehicle drawn front +z, centred, feet on y 0 over the box, turned yaw; its
       length L along its own z and width W along its own x, the box's sizes as the yaw lays them"""
    x0, y0, z0, x1, y1, z1 = box
    side = abs(math.sin(yaw)) > 0.5
    L, W = ((x1 - x0), (z1 - z0)) if side else ((z1 - z0), (x1 - x0))
    return Tr((x0 + x1) / 2, y0, (z0 + z1) / 2) @ Ry(yaw), L, W, y1 - y0

def spoke_wheel(model, col, rimcol, r, w, M, spokes=6, hubcol=None):
    """a chunky wooden-style wheel round local +x: a squarish tyre ring, a hub, `spokes` chunky spokes"""
    Mw = M @ Rz(D(-90))                                         # (local +y of the parts turned to +x)
    _ring_x(model, rimcol, r - 0.16 * r / 1.2, 0.16 * r / 1.2 + 0.04, Mw, seg=18, rseg=6)
    K.cyl(model, hubcol or col, 0, -w * 0.6, 0, r * 0.22, w * 1.2, segs=10, bev=0.08, M=Mw)
    for k in range(spokes):
        a = 2 * math.pi * k / spokes
        K.B(model, col, -w * 0.18, -r * 0.08, r * 0.15, w * 0.18, r * 0.08, r * 0.85, bev=0.05, segs=1, flat=True, M=Mw @ Ry(a))

# ---------------------------------------------------------------- the farm wagon
WAGON_COLS = dict(bed='7e5234', board='c99358', cap='5e3b27', iron='4a4642', wheel='a8473c', rim='3e3a36', groove='8a5a36')
# (28 Nov 2026, critics against Rivals: "one bold accent, such as red hubs and spokes": the wheels are it; round 2: "split the
# wood into a clean two-tone: lighter plank faces, darker top rim and rails")

def _wagon_onebox(model, c, Mb, bx, bed0, bed1, top, L):
    """(3 Dec 2026, Desert's critic r2: "the top rails flat slabs laid on with uneven overhangs, a separate short end rail;
    grey-green corner posts") the wagon's box as ONE body: floor, sides and ends one carved box with its plank grooves
    let in all round, one rim of even overhang round its top, two thin iron straps on each side in the wood's dark"""
    import fusekit as FK
    def fbx(x0, y0, z0, x1, y1, z1):
        return FK.box(min(x0, x1), min(y0, y1), min(z0, z1), max(x0, x1), max(y0, y1), max(z0, z1))
    hz, t_ = L / 2 - 0.3, 0.32
    grooves = []
    for y in (bed1 + (top - bed1) * 0.36, bed1 + (top - bed1) * 0.68):
        for sx in (-1, 1):
            grooves.append(fbx(sx * (bx + 1.0), y - 0.05, -hz + 0.45, sx * (bx - 0.05), y + 0.05, hz - 0.45))
        for sz in (-1, 1):
            grooves.append(fbx(-bx + 0.45, y - 0.05, sz * (hz + 1.0), bx - 0.45, y + 0.05, sz * (hz - 0.05)))
    bm = FK.fuse('plastic', c['board'], [fbx(-bx, bed0, -hz, bx, top, hz)], cuts=[fbx(-bx + t_, bed1, -hz + t_, bx - t_, top + 1.0, hz - t_)], bevel=0.14, segs=2, emit=False)
    bm = FK.fuse('plastic', c['board'], [FK.bm_solid(bm)], cuts=grooves, bevel=0.02, segs=1, angle=60, clamp=True, emit=False)
    K.put(model, 'plastic', c['board'], bm, Mb)
    K.B(model, c['bed'], -bx + t_ + 0.03, bed1 - 0.05, -hz + t_ + 0.03, bx - t_ - 0.03, bed1 + 0.07, hz - t_ - 0.03, bev=0.03, segs=1, M=Mb)
    K.put(model, 'plastic', c['cap'], FK.fuse('plastic', c['cap'], [_rring_y(bx, hz, 0.16, 0.09, t_ - 0.07, top - 0.03, top + 0.22)], bevel=0.05, segs=1, emit=False), Mb)
    for sx in (-1, 1):
        for z in (-L / 4, L / 4):
            K.B(model, c['iron'], sx * bx - 0.05, bed0 + 0.12, z - 0.17, sx * (bx + 0.06), top - 0.06, z + 0.17, bev=0.03, segs=1, M=Mb)

def wagon(model, M, L, W, H, cols=None, broken=False, onebox=False):
    c = dict(WAGON_COLS, **(cols or {}))
    def _KB(*a, **k): k.setdefault('segs', 1); k.setdefault('flat', True); return K.B(*a, **k)
    hw = W / 2
    R_ = min(H * 0.36, 1.75)                                    # (big wheels, the rear a touch bigger)
    Rf = R_ * 0.86
    zr, zf = -L / 2 + R_ + 0.2, L / 2 - Rf - 0.4
    bed0, bed1 = R_ * 0.95, R_ * 0.95 + 0.5                     # the bed's underside and top
    top = min(H * 0.82, bed1 + 1.6)                             # the boards' top
    Mb = M
    if broken:                                                  # (3 Dec 2026, Desert's critic: "one corner floats") the bed tips
        A = Vector((hw - 0.3, 0.0, zr)); Bv = Vector((-(hw - 0.3), 0.0, zf))   # about the line from the rear-right wheel's foot
        axv = (Bv - A).normalized()                             # to the front-left's, until the front-right axle end rests on the ground
        best, found = Matrix.Identity(4), False
        for sgn in (1, -1):
            for k in range(1, 61):
                R = Tr(*A) @ Matrix.Rotation(sgn * D(k * 0.5), 4, axv) @ Tr(*(-A))
                if (R @ Vector((hw - 0.4, Rf - 0.18, zf))).y <= 0.18:
                    best, found = R, True; break
            if found: break
        Mb = M @ best
    bx = hw * 0.66                                              # the bed's half width (the wheels outboard of it)
    if onebox:
        _wagon_onebox(model, c, Mb, bx, bed0, bed1, top, L)
    else:
        # the bed and its side and end boards, chamfered, with plank grooves and iron straps
        _KB(model, c['bed'], -bx, bed0, -L / 2 + 0.3, bx, bed1, L / 2 - 0.3, bev=0.18, M=Mb)
        for sx in (-1, 1):
            _KB(model, c['board'], sx * bx - (0.32 if sx > 0 else 0), bed1, -L / 2 + 0.3, sx * bx + (0 if sx > 0 else 0.32), top, L / 2 - 0.3, bev=0.14, M=Mb)
            for y in (bed1 + (top - bed1) * 0.36, bed1 + (top - bed1) * 0.68):      # plank grooves on the board's outer face
                gx0, gx1 = (bx - 0.01, bx + 0.04) if sx > 0 else (-bx - 0.04, -bx + 0.01)
                _KB(model, c['groove'], gx0, y - 0.05, -L / 2 + 0.45, gx1, y + 0.05, L / 2 - 0.45, bev=0.0, M=Mb)
            for z in (-L / 2 + 0.9, 0.0, L / 2 - 0.9):              # iron straps over the boards
                _KB(model, c['iron'], sx * bx - (0.05 if sx > 0 else 0.33), bed0 + 0.1, z - 0.22, sx * bx + (0.33 if sx > 0 else 0.05), top + 0.06, z + 0.22, bev=0.06, M=Mb)
        for sz in (-1, 1):
            _KB(model, c['board'], -bx, bed1, sz * (L / 2 - 0.3) - (0.32 if sz > 0 else 0), bx, top - 0.35, sz * (L / 2 - 0.3) + (0 if sz > 0 else 0.32), bev=0.14, M=Mb)
            _KB(model, c['cap'], -bx + 0.3, top - 0.4, sz * (L / 2 - 0.3) - (0.38 if sz > 0 else -0.06), bx - 0.3, top - 0.18, sz * (L / 2 - 0.3) + (0.06 if sz > 0 else 0.38), bev=0.07, M=Mb)
        for sx in (-1, 1):                                          # the dark rim cap along each side board's top
            _KB(model, c['cap'], sx * bx - (0.4 if sx > 0 else 0.36), top, -L / 2 + 0.24, sx * bx + (0.36 if sx > 0 else 0.4), top + 0.24, L / 2 - 0.24, bev=0.08, M=Mb)
    # the axles and the wheels outboard of the bed
    for (z, r) in ((zr, R_), (zf, Rf)):
        _KB(model, c['iron'], -hw + 0.4, r - 0.18, z - 0.2, hw - 0.4, r + 0.18, z + 0.2, bev=0.08, M=Mb)
        for sx in (-1, 1):
            if broken and sx > 0 and z == zf: continue          # (this one is off, lying beside)
            spoke_wheel(model, c['wheel'], c['rim'], r, 0.42, Mb @ Tr(sx * (hw - 0.3), r, z))
    for (z, r) in ((zr, R_), (zf, Rf)):                         # (Desert's critic: "no axle or hub") hub caps out past each wheel
        for sx in (-1, 1):
            if broken and sx > 0 and z == zf: continue
            K.cyl(model, c['iron'], 0, -0.25, 0, 0.3, 0.5, segs=10, bev=0.06, M=Mb @ Tr(sx * (hw - 0.3 + 0.45), r, z) @ Rz(D(-90 if sx > 0 else 90)))
    if broken:                                                   # the off wheel, flat on the ground beside the front; the tongue dropped
        spoke_wheel(model, c['wheel'], c['rim'], Rf, 0.42, M @ Tr(hw + Rf * 0.75, 0.25, zf + 0.8) @ Rz(D(90)))   # (its axle upright)
        _KB(model, c['bed'], -0.22, 0.0, zf, 0.22, 0.4, zf + L * 0.5, bev=0.1, M=M @ Tr(-0.4, 0, 0) @ Ry(D(8)))

# ---------------------------------------------------------------- the enclosed lifeboat
LIFEBOAT_COLS = dict(hull='d9662e', band='f1ebdf', canopy=None, glass='2b3640', rub='3d4045', hatch='d9662e')   # (canopy: the hull's orange, lighter)

def lifeboat(model, M, L, W, H, cols=None):
    c = dict(LIFEBOAT_COLS, **(cols or {}))
    if not c.get('canopy'):                                      # (an enclosed lifeboat is one orange capsule: the canopy
        h_ = c['hull']                                           # the hull's orange a step lighter, not a white superstructure)
        c['canopy'] = ''.join('%02x' % min(255, int(int(h_[i:i + 2], 16) * 1.12 + 8)) for i in (0, 2, 4))
    hl, hw = L / 2, W / 2
    hy = H * 0.5                                                 # the hull's sheer line
    # (3 Dec 2026, Platform's critic: "hard low-poly facets") a rounded keel line: 18 points from stern to bow
    hull = [(-hl, hy)] + [(-hl + (2 * hl) * k / 15, hy * (1 - math.sin(math.pi * k / 15) ** 0.45)) for k in range(1, 15)] + [(hl, hy)]
    hull = [(z, max(0.0, min(hy, y))) for (z, y) in hull]
    def taper(z, y):
        u = abs(z) / hl
        return max(0.18, 1.0 - 0.85 * max(0.0, (u - 0.45) / 0.55) ** 2) * (0.72 + 0.28 * min(1.0, y / hy))
    # (3 Dec 2026, Platform's critic r3: "hard facets on the canopy ends, streaky triangles down the hull side": the
    # tapered extrusion bent its big side caps) the hull and the canopy LOFTED through rounded sections, smooth-shaded
    def ykeel(z): return hy * (1 - max(0.0, math.sin(math.pi * (z + hl) / (2 * hl))) ** 0.45)
    rings = []
    for k in range(25):
        z = -hl * 0.985 + 2 * hl * 0.985 * k / 24
        yk = min(hy - 0.05, ykeel(z))
        ring_ = []
        for j in range(13):
            ph = math.radians(-90 + 180 * j / 12)
            y = yk + (hy - yk) * (1 - math.cos(ph)) ** 0.75
            ring_.append((hw * taper(z, y) * math.sin(ph), y, z))
        rings.append(ring_)
    _loft_smooth(model, c['hull'], rings, M)
    # the dark rubbing strake round the sheer (Platform's critic r4: "the gunwale band sticks out past the hull at bow and
    # stern as a flat tab, a white strip floats under it"): ONE band that follows the hull's own outline at the sheer
    zs_ = [-hl * 0.985 + 2 * hl * 0.985 * k / 24 for k in range(25)]
    sheer = [(hw * taper(z, hy), z) for z in zs_] + [(-hw * taper(z, hy), z) for z in reversed(zs_)]
    _plan_band(model, c['rub'], sheer, 0.14, 0.3, hy - 0.12, hy + 0.2, M)
    # the canopy: one rounded, chamfered cap over the hull, a raised steering hump, a row of dark windows each side
    cw = hw * 0.86
    can = [(-hl * 0.86, hy + 0.2), (hl * 0.86, hy + 0.2)] + [(hl * (0.7 + 0.16 * math.cos(math.pi / 2 * k / 5)), hy + 0.2 + (H * 0.86 - hy - 0.2) * math.sin(math.pi / 2 * k / 5)) for k in range(1, 6)] + \
          [(-hl * (0.7 + 0.16 * math.cos(math.pi / 2 * k / 5)), hy + 0.2 + (H * 0.86 - hy - 0.2) * math.sin(math.pi / 2 * k / 5)) for k in range(5, 0, -1)]
    def ctaper(z, y): return taper(z, hy) * (1.0 - 0.32 * max(0.0, (y - hy) / (H * 0.36)))
    hc = H * 0.86 - hy - 0.2
    crings = []
    for k in range(21):
        z = -hl * 0.86 + 2 * hl * 0.86 * k / 20
        e = max(0.08, 1 - (abs(z) / (hl * 0.865)) ** 6) ** 0.35
        ring_ = []
        for j in range(11):
            ph = math.pi * j / 10
            y = hy + 0.2 + hc * e * max(0.0, math.sin(ph)) ** 0.6
            ring_.append((cw * ctaper(z, y) * e * math.cos(ph), y, z))
        crings.append(ring_)
    _loft_smooth(model, c['canopy'], crings, M)
    # (Platform's critic r4: "the roof hatch a hard chamfered box on the smooth canopy") a rounded steering hump, lofted
    hz_, hb_, ht_ = hl * 0.2, H * 0.8, H * 1.0
    hrings = []
    for k in range(13):
        z = -hz_ + 2 * hz_ * k / 12
        e = max(0.08, 1 - (abs(z) / (hz_ * 1.005)) ** 4) ** 0.35
        hrings.append([(cw * 0.42 * e * math.cos(math.pi * j / 10), hb_ + (ht_ - hb_) * e * max(0.0, math.sin(math.pi * j / 10)) ** 0.5, z) for j in range(11)])
    _loft_smooth(model, c['canopy'], hrings, M)
    # the canopy's own surface: fn(z, ph) -> its point and outward normal, so the windows and hatches lie ON it
    def can_at(z, ph):
        e = max(0.08, 1 - (abs(z) / (hl * 0.865)) ** 6) ** 0.35
        def P_(z_, ph_):
            y = hy + 0.2 + hc * e * max(0.0, math.sin(ph_)) ** 0.6
            return Vector((cw * ctaper(z_, y) * e * math.cos(ph_), y, z_))
        p = P_(z, ph)
        du = P_(z + 0.05, ph) - P_(z - 0.05, ph); dv = P_(z, ph + 0.02) - P_(z, ph - 0.02)
        nrm = du.cross(dv).normalized()
        if nrm.dot(Vector((p.x, p.y - (hy + 0.2), 0.0))) < 0: nrm = -nrm
        return p, nrm
    def ph_at(y, z, sx):                                         # the angle round the canopy at height y (this side)
        e = max(0.08, 1 - (abs(z) / (hl * 0.865)) ** 6) ** 0.35
        s_ = min(1.0, max(0.0, (y - hy - 0.2) / (hc * e))) ** (1 / 0.6)
        a_ = math.asin(s_)
        return a_ if sx > 0 else math.pi - a_
    for sx in (-1, 1):
        for k in range(5):
            z = -hl * 0.55 + k * hl * 0.275
            pa, pb = ph_at(H * 0.66, z, sx), ph_at(H * 0.76, z, sx)
            _surf_patch(model, c['glass'], can_at, z - 0.42, z + 0.42, min(pa, pb), max(pa, pb), 0.05, 0.08, M, nu=4, nv=3)
        # the boarding hatch (the dark frame), each side: on the canopy too
        pa, pb = ph_at(hy + 0.35, 0.0, sx), ph_at(H * 0.6, 0.0, sx)
        _surf_patch(model, c['rub'], can_at, -0.9, 0.9, min(pa, pb), max(pa, pb), 0.06, 0.08, M, nu=5, nv=4)
    for z in (-hl * 0.62, hl * 0.62):                            # the hoist hooks
        K.B(model, c['rub'], -0.25, H * 0.84, z - 0.25, 0.25, H + 0.35, z + 0.25, bev=0.1, M=M)
        _ring_x(model, c['rub'], 0.32, 0.09, M @ Tr(0, H + 0.55, z) @ Rx(D(90)))

# ---------------------------------------------------------------- the rowing boat
ROWBOAT_COLS = dict(hull='4f7a8c', band='ece5d6', inside='a7855e', floor='5e4632', seat='c9a06a', oar='b8935f', dark='34383d')

def _dense(poly, step, closed=True):
    """the outline with points added along its long edges, so a taper(z, y) bends the long sides too (a taper only moves
       the outline's own points: on 28 Nov 2026 the rowboat's walls ran straight from stern to bow at the top and its
       seats poked out through them)"""
    out = []
    n = len(poly)
    for i in range(n if closed else n - 1):
        (z0, y0), (z1, y1) = poly[i], poly[(i + 1) % n]
        k = max(1, int(math.ceil(math.hypot(z1 - z0, y1 - y0) / step)))
        out += [(z0 + (z1 - z0) * j / k, y0 + (y1 - y0) * j / k) for j in range(k)]
    if not closed: out.append(poly[-1])
    return out

def _loft_smooth(model, col, rings, M, deg=55.0, kind='plastic'):
    """a solid through cross-sections (as _loft), smooth-shaded: only edges sharper than deg stay hard"""
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(rings[0])
    for i in range(len(vs) - 1):
        A_, B_ = vs[i], vs[i + 1]
        for j in range(n):
            bm.faces.new((A_[j], A_[(j + 1) % n], B_[(j + 1) % n], B_[j]))
    bm.faces.new(vs[0][::-1]); bm.faces.new(vs[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method='BEAUTY', ngon_method='EAR_CLIP')
    for e in bm.edges:
        e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(deg))
    K.put(model, kind, col, bm, M)

def _plan_band(model, col, loop, out, inn, y0, y1, M, kind='plastic'):
    """a band round a closed plan outline loop [(x, z), ...] (counter-clockwise or not): from inn inside it to out
    outside, y0..y1; hard edges stay crisp, the run round the curve smooth"""
    n = len(loop)
    area = sum(loop[i][0] * loop[(i + 1) % n][1] - loop[(i + 1) % n][0] * loop[i][1] for i in range(n))
    sg = 1.0 if area > 0 else -1.0
    def off(d):
        res = []
        for i in range(n):
            (ax, az), (bx, bz), (cx_, cz_) = loop[i - 1], loop[i], loop[(i + 1) % n]
            n1 = Vector((az - bz, bx - ax)); n2 = Vector((bz - cz_, cx_ - bx))
            n1 = n1.normalized() if n1.length > 1e-9 else n2.normalized(); n2 = n2.normalized() if n2.length > 1e-9 else n1
            nv = (n1 + n2); nv = nv.normalized() if nv.length > 1e-9 else n1
            k_ = 1.0 / max(0.5, nv.dot(n1))
            res.append((bx - sg * nv.x * d * k_, bz - sg * nv.y * d * k_))
        return res
    po, pi = off(out), off(-inn)
    bm = bmesh.new()
    o0 = [bm.verts.new((x, y0, z)) for (x, z) in po]; o1 = [bm.verts.new((x, y1, z)) for (x, z) in po]
    i0 = [bm.verts.new((x, y0, z)) for (x, z) in pi]; i1 = [bm.verts.new((x, y1, z)) for (x, z) in pi]
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new((o0[k], o0[j], o1[j], o1[k])); bm.faces.new((i0[j], i0[k], i1[k], i1[j]))
        bm.faces.new((o1[k], o1[j], i1[j], i1[k])); bm.faces.new((o0[j], o0[k], i0[k], i0[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for e in bm.edges:
        e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(50))
    K.put(model, kind, col, bm, M)

def _surf_patch(model, col, fn, u0, u1, v0, v1, out, inn, M, nu=5, nv=4, kind='plastic'):
    """a thin plate lying ON a curved surface: fn(u, v) -> (point, outward normal); out above it, inn under it.
    (Platform's critic r4: "flat window plates stand off the curved canopy like fins")"""
    bm = bmesh.new()
    top, bot = [], []
    for i in range(nu + 1):
        rt, rb = [], []
        for j in range(nv + 1):
            p, nrm = fn(u0 + (u1 - u0) * i / nu, v0 + (v1 - v0) * j / nv)
            rt.append(bm.verts.new(p + nrm * out)); rb.append(bm.verts.new(p - nrm * inn))
        top.append(rt); bot.append(rb)
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]))
            bm.faces.new((bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j], bot[i][j]))
    for i in range(nu):
        bm.faces.new((bot[i][0], bot[i + 1][0], top[i + 1][0], top[i][0]))
        bm.faces.new((top[i][nv], top[i + 1][nv], bot[i + 1][nv], bot[i][nv]))
    for j in range(nv):
        bm.faces.new((top[0][j], top[0][j + 1], bot[0][j + 1], bot[0][j]))
        bm.faces.new((bot[nu][j], bot[nu][j + 1], top[nu][j + 1], top[nu][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for e in bm.edges:
        e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(50))
    K.put(model, kind, col, bm, M)

def _loft(model, col, rings, M, bev=0.08, kind='plastic'):
    """a solid through cross-sections: rings = [[(x, y, z), ...] per station], each the same count, quads between
       stations, the two ends capped; chamfered where faces meet at a hard angle (one facet), flat-shaded"""
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(rings[0])
    for i in range(len(vs) - 1):
        A_, B_ = vs[i], vs[i + 1]
        for j in range(n):
            bm.faces.new((A_[j], A_[(j + 1) % n], B_[(j + 1) % n], B_[j]))
    bm.faces.new(vs[0][::-1]); bm.faces.new(vs[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    K.bevel(bm, bev, 1, sharp=0.6)
    for e in bm.edges: e.smooth = False
    K.put(model, kind, col, bm, M)

def _lerp_pts(pts, z):
    for (z0, y0), (z1, y1) in zip(pts, pts[1:]):
        if z0 <= z <= z1: return y0 + (y1 - y0) * (z - z0) / max(z1 - z0, 1e-9)
    return pts[0][1] if z < pts[0][0] else pts[-1][1]

def rowboat(model, M, L, W, H, cols=None):
    """an open boat, upright and flat-bottomed: thick side walls lofted station by station (so their faces follow the
       plan's curve: 28 Nov 2026, an extruded profile's triangulated sides cut corners and the seats showed through),
       sweeping in to a pointed bow (+z); a square transom; a chunky cream gunwale capping the walls; inside, a solid
       bottom to the floor boards, two thwarts between the walls, the oars lying along them, dark rowlocks"""
    c = dict(ROWBOAT_COLS, **(cols or {}))
    hl, hw = L / 2, W / 2
    ytop = lambda z: H * 0.8 + (H * 0.2 - 0.1) * ((z + hl) / L) ** 2.2        # the sheer, rising to a raked bow (the rim's top at H)
    def taper(z, y):
        u = z / hl
        bow = max(0.03, 1.0 - max(0.0, (u + 0.05) / 1.05) ** 1.35)             # (pointed at the bow, +z; 4 Dec, the Arctic critic r2:
                                                                                #  "blunt at both ends, a bathtub": the taper runs from midships)
        stern = 1.0 - 0.22 * max(0.0, (-u - 0.55) / 0.45)                     # (a narrower square transom)
        return bow * stern * (0.8 + 0.2 * min(1.0, max(0.0, y) / H))           # (the sides nearly upright)
    keel = [(-hl, H * 0.4), (-hl + 0.1, H * 0.33), (-hl + L * 0.22, 0.0), (hl - L * 0.34, 0.0), (hl - L * 0.14, H * 0.3), (hl, ytop(hl) - 0.05)]
    ylo = lambda z: _lerp_pts(keel, z)
    zs = [-hl + L * k / 28 for k in range(29)]
    wt = 0.24                                                                   # the walls' thickness (4 Dec: 0.34 read as slab sides)
    fy = H * 0.36                                                               # the floor's height
    for sx in (-1, 1):
        rings = []
        for z in zs:
            y0, y1 = ylo(z), ytop(z)
            xi0, xo0 = (hw - wt) * taper(z, y0), hw * taper(z, y0)
            xi1, xo1 = (hw - wt) * taper(z, y1), hw * taper(z, y1)
            rings.append([(sx * xi0, y0, z), (sx * xo0, y0, z), (sx * xo1, y1, z), (sx * xi1, y1, z)])
        _loft(model, c['hull'], rings, M, bev=0.1)
        # the gunwale: a chunky cream cap over the wall's top, proud of it both sides
        rings = []
        for z in zs:
            y1 = ytop(z); k = taper(z, y1)
            xi, xo = (hw - wt) * k - 0.04, hw * k + 0.07                    # (4 Dec: a slimmer rim, "a thick uniform rim")
            rings.append([(sx * xi, y1 - 0.22, z), (sx * xo, y1 - 0.22, z), (sx * xo, y1 + 0.07, z), (sx * xi, y1 + 0.07, z)])
        _loft(model, c['band'], rings, M, bev=0.08)
        # a wood lining on the wall's inside, floor to rim, and a dark strip inlaid under the rim outside
        rings = []
        for z in zs:
            y0, y1 = max(ylo(z), fy), ytop(z) - 0.3
            if y1 - y0 < 0.1: continue
            rings.append([(sx * ((hw - wt) * taper(z, y0) - 0.07), y0, z), (sx * ((hw - wt) * taper(z, y0) + 0.03), y0, z),
                          (sx * ((hw - wt) * taper(z, y1) + 0.03), y1, z), (sx * ((hw - wt) * taper(z, y1) - 0.07), y1, z)])
        if len(rings) > 1: _loft(model, c['inside'], rings, M, bev=0.03)
        rings = []
        for z in zs[:-1]:
            y0, y1 = ytop(z) - 0.62, ytop(z) - 0.42
            if y0 < ylo(z) + 0.05: continue
            rings.append([(sx * (hw * taper(z, y0) - 0.03), y0, z), (sx * (hw * taper(z, y0) + 0.05), y0, z),
                          (sx * (hw * taper(z, y1) + 0.05), y1, z), (sx * (hw * taper(z, y1) - 0.03), y1, z)])
        if len(rings) > 1: _loft(model, c['dark'], rings, M, bev=0.02)
    # the bottom, solid between the walls up to the floor
    rings = []
    zb = [z for z in zs if ylo(z) < fy - 0.05]
    for z in zb:
        y0 = ylo(z); k0, k1 = taper(z, y0), taper(z, fy)
        x0, x1 = (hw - wt * 0.5) * k0, (hw - wt * 0.5) * k1
        rings.append([(-x0, y0, z), (x0, y0, z), (x1, fy, z), (-x1, fy, z)])
    _loft(model, c['hull'], rings, M, bev=0.05)
    # the transom across the stern, inside the walls' ends, capped
    zt = -hl + 0.02
    rings = []
    for z in (zt, zt + 0.32):
        y0, y1 = ylo(z) - 0.02, ytop(z) - 0.05
        rings.append([(-(hw - wt * 0.5) * taper(z, y0), y0, z), ((hw - wt * 0.5) * taper(z, y0), y0, z), ((hw - wt * 0.5) * taper(z, y1), y1, z), (-(hw - wt * 0.5) * taper(z, y1), y1, z)])
    _loft(model, c['hull'], rings, M, bev=0.08)
    rings = []
    for z in (-hl - 0.06, -hl + 0.4):
        y1 = ytop(-hl); k = taper(z, y1)
        rings.append([(-hw * k - 0.06, y1 - 0.3, z), (hw * k + 0.06, y1 - 0.3, z), (hw * k + 0.06, y1 + 0.1, z), (-hw * k - 0.06, y1 + 0.1, z)])
    _loft(model, c['band'], rings, M, bev=0.08)
    # floor boards on the bottom, between the walls
    rings = []
    for z in [-hl * 0.8 + (hl * 1.3) * k / 10 for k in range(11)]:
        x = (hw - wt - 0.1) * taper(z, fy)
        rings.append([(-x, fy - 0.03, z), (x, fy - 0.03, z), (x, fy + 0.09, z), (-x, fy + 0.09, z)])
    _loft(model, c['floor'], rings, M, bev=0.04)
    # two thwarts, wall to wall (their ends in the walls), and the rowlocks on the gunwale beside the forward one
    ys0, ys1 = H * 0.5, H * 0.61
    for z in (-hl * 0.35, hl * 0.15):
        w_ = (hw - wt) * min(taper(z - 0.45, ys0), taper(z + 0.45, ys0)) - 0.02
        K.B(model, c['seat'], -w_, ys0, z - 0.45, w_, ys1, z + 0.45, bev=0.08, segs=1, flat=True, M=M)
    zr = hl * 0.15 - 0.9
    for sx in (-1, 1):
        xr = sx * (hw - wt / 2) * taper(zr, ytop(zr))
        # (4 Dec, the Arctic critic r2: "the oarlocks are pegs") a rowlock: a fork on a stem
        y_ = ytop(zr)
        K.B(model, c['dark'], xr - 0.1, y_ + 0.04, zr - 0.1, xr + 0.1, y_ + 0.26, zr + 0.1, bev=0.03, segs=1, flat=True, M=M)
        K.B(model, c['dark'], xr - 0.09, y_ + 0.22, zr - 0.3, xr + 0.09, y_ + 0.34, zr + 0.3, bev=0.03, segs=1, flat=True, M=M)
        for zq in (zr - 0.3, zr + 0.22): K.B(model, c['dark'], xr - 0.09, y_ + 0.3, zq, xr + 0.09, y_ + 0.62, zq + 0.08, bev=0.02, segs=1, flat=True, M=M)
    # the oars, laid along inside on the thwarts, blades toward the stern
    for sx in (-1, 1):
        xo = sx * 0.55
        K.B(model, c['oar'], xo - 0.11, ys1, -hl * 0.55, xo + 0.11, ys1 + 0.2, hl * 0.36, bev=0.05, segs=1, flat=True, M=M)
        K.B(model, c['oar'], xo - 0.3, ys1 - 0.02, -hl * 0.82, xo + 0.3, ys1 + 0.16, -hl * 0.52, bev=0.06, segs=1, flat=True, M=M)
        K.B(model, c['dark'], xo - 0.14, ys1 - 0.02, hl * 0.3, xo + 0.14, ys1 + 0.23, hl * 0.42, bev=0.05, segs=1, flat=True, M=M)    # (the grip)

# ---------------------------------------------------------------- the giant toy train (Crate's backdrop)
TOYTRAIN_COLS = dict(body='b8473f', trim='d8a43c', rim='ece5d6', dark='2c2f33')
# (28 Nov 2026, both critics against Rivals: "too many colours ... soft, clay-like bevels": one base colour, the dark, one
# accent and the rims' cream; every block chamfered with ONE crisp facet and flat-shaded)

def _zplate(pts, z0, z1, M=None):
    """an outline [(x, y)] pushed along z from z0 to z1 (a closed solid for fusekit)"""
    import fusekit as FK
    bm = bmesh.new()
    a = [bm.verts.new((x, y, z0)) for (x, y) in pts]
    b = [bm.verts.new((x, y, z1)) for (x, y) in pts]
    bm.faces.new(a); bm.faces.new(b)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method='BEAUTY', ngon_method='EAR_CLIP')
    return FK.bm_solid(bm, M=M if M is not None else Matrix.Identity(4))

def _rrect(hx, hz, r, n=6):
    """a rounded rectangle [(x, z)] of half sizes hx, hz, corner radius r, counter-clockwise"""
    pts = []
    for (cx, cz, a0) in ((hx - r, hz - r, 0.0), (-hx + r, hz - r, 90.0), (-hx + r, -hz + r, 180.0), (hx - r, -hz + r, 270.0)):
        for k in range(n + 1):
            a = math.radians(a0 + 90.0 * k / n)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return pts

def _rring_y(hx, hz, r, out, inn, y0, y1, cz=0.0):
    """a band round a rounded box (half sizes hx, hz, corner radius r): from inn inside its faces to out outside, y0..y1"""
    import fusekit as FK
    bm = bmesh.new()
    po = _rrect(hx + out, hz + out, r + out); pi = _rrect(hx - inn, hz - inn, max(0.05, r - inn))
    o0 = [bm.verts.new((x, y0, cz + z)) for (x, z) in po]; o1 = [bm.verts.new((x, y1, cz + z)) for (x, z) in po]
    i0 = [bm.verts.new((x, y0, cz + z)) for (x, z) in pi]; i1 = [bm.verts.new((x, y1, cz + z)) for (x, z) in pi]
    n = len(po)
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new((o0[k], o0[j], o1[j], o1[k])); bm.faces.new((i0[j], i0[k], i1[k], i1[j]))
        bm.faces.new((o1[k], o1[j], i1[j], i1[k])); bm.faces.new((o0[j], o0[k], i0[k], i0[j]))
    return FK.bm_solid(bm)

def _zring(r0, r1, z0, z1, cy, segs=24):
    """a band round the boiler (axis z at height cy): radii r0..r1, z0..z1"""
    import fusekit as FK
    bm = bmesh.new()
    prof = [(r0, z0), (r1, z0), (r1, z1), (r0, z1)]
    rings = [[bm.verts.new((r * math.cos(2 * math.pi * k / segs), cy + r * math.sin(2 * math.pi * k / segs), z)) for (r, z) in prof] for k in range(segs)]
    for k in range(segs):
        a_, b_ = rings[k], rings[(k + 1) % segs]
        for j in range(4): bm.faces.new((a_[j], b_[j], b_[(j + 1) % 4], a_[(j + 1) % 4]))
    return FK.bm_solid(bm)

def toytrain(model, M, L, W, H, cols=None):
    """an engine (front +z) coupled to an open wagon of toy blocks, end to end along z, the whole thing L long.
    (3 Dec 2026, the batch 4 prop audit, the owner: "can they be one piece? it looks ugly when you can tell they're like 3
    different pieces"; a critic: "the smokebox disc stuck on its front, a cowcatcher lump hanging onto the track, a flat
    black slab of a cab roof, a loose stack of blocks on the tender, a thin black bar for a coupling") the engine is ONE
    body (footplate, round boiler with its smokebox collar, dome, cab with an arched top, the windows and the smokebox
    door set INTO it), the funnel and the arched cab roof sit in it, the cowcatcher is one V plough with the buffer beam,
    the wagon is one open box with a band let round it and four blocks packed square in it (one more on top), and the two
    cars meet at a real coupling: two buffer beams, a drawbar, two round couplers touching"""
    import fusekit as FK
    c = dict(TOYTRAIN_COLS, **(cols or {}))
    UPY = Rx(D(-90))                                             # (fusekit's lathes turn round z; this stands one up on y)
    def put(col, bm): K.put(model, 'plastic', col, bm, M)
    def _carve(col, solids, cuts, bevel, segs=3, cut_bevel=0.05, cuts1=()):
        bm = FK.fuse('plastic', col, solids, cuts=list(cuts1), bevel=bevel, segs=segs, emit=False)
        return FK.fuse('plastic', col, [FK.bm_solid(bm)], cuts=list(cuts), bevel=cut_bevel, segs=2, angle=60, clamp=True, emit=False)
    def fb(x0, y0, z0, x1, y1, z1, Mx=None):
        return FK.box(min(x0, x1), min(y0, y1), min(z0, z1), max(x0, x1), max(y0, y1), max(z0, z1), M=Mx if Mx is not None else Matrix.Identity(4))
    hw = W / 2
    s = H / 10.0                                                 # (proportions on a 10-tall train)
    Le = L * 0.58                                                # the engine's length; the wagon takes the rest
    ez0, ez1 = L / 2 - Le, L / 2
    wz0, wz1 = -L / 2, ez0 - 1.3 * s
    R_ = 1.6 * s                                                 # the drive wheels
    ch0, ch1 = R_ * 0.9, R_ * 0.9 + 1.0 * s                      # the footplate
    br = 1.9 * s
    by = ch1 + br - 0.1 * s                                      # the boiler's axis (it sits 0.1 into the footplate)
    cz0, cz1 = ez0 + 0.2 * s, ez0 + Le * 0.36                    # the cab
    zf = ez1 - 0.7 * s                                           # the smokebox's front face
    cw, ctop, crise = hw * 0.92, H * 0.84, 0.5 * s
    # --- the engine: ONE body, the windows and the smokebox door set into it
    arch = [(-cw, ch1 - 0.1 * s), (cw, ch1 - 0.1 * s)] + [(x, ctop + crise * (1 - (x / cw) ** 2)) for x in [cw * (1 - 2 * k / 16) for k in range(17)]]
    body = [fb(-hw * 0.95, ch0, ez0, hw * 0.95, ch1, ez1 - 0.6 * s),
            FK.lathe_solid([(0.0, cz1 - 0.5 * s), (br, cz1 - 0.5 * s), (br, zf - 1.6 * s), (br * 1.07, zf - 1.5 * s), (br * 1.07, zf), (0.0, zf)], segs=28, M=Tr(0, by, 0)),
            FK.lathe_solid([(0.0, 0.0), (0.95 * s, 0.0), (0.95 * s, 0.55 * s), (0.7 * s, 1.05 * s), (0.0, 1.2 * s)], segs=20, M=Tr(0, by + br * 0.72, ez1 - Le * 0.42) @ UPY),
            _zplate(arch, cz0, cz1)]
    cuts = [FK.cyl(br * 0.8, zf - 0.25 * s, zf + 1.0 * s, segs=28, M=Tr(0, by, 0))]            # the smokebox door's recess
    for sx in (-1, 1):                                           # the cab's side windows (blind: dark plates fill them)
        cuts.append(fb(sx * (cw - 0.45 * s), H * 0.55, cz0 + 0.45 * s, sx * (cw + 1.0 * s), H * 0.78, cz1 - 0.45 * s))
        cuts.append(FK.cyl(0.5 * s, cz1 - 0.45 * s, cz1 + 1.0 * s, x=sx * hw * 0.5, y=H * 0.72, segs=20))   # the spectacles
    put(c['body'], _carve(c['body'], body, cuts, bevel=0.28 * s, segs=3, cut_bevel=0.05 * s))
    dk = []
    for sx in (-1, 1):
        dk.append(fb(sx * (cw - 0.5 * s), H * 0.55 + 0.03 * s, cz0 + 0.48 * s, sx * (cw - 0.4 * s), H * 0.78 - 0.03 * s, cz1 - 0.48 * s))
        dk.append(FK.cyl(0.47 * s, cz1 - 0.5 * s, cz1 - 0.4 * s, x=sx * hw * 0.5, y=H * 0.72, segs=20))
    dk.append(FK.cyl(br * 0.78, zf - 0.3 * s, zf - 0.12 * s, segs=28, M=Tr(0, by, 0)))          # the smokebox door
    for o in dk: put(c['dark'], FK.fuse('plastic', c['dark'], [o], bevel=0.02 * s, segs=1, emit=False))
    put(c['trim'], FK.fuse('plastic', c['trim'], [FK.lathe_solid([(0.0, zf - 0.2 * s), (0.32 * s, zf - 0.2 * s), (0.32 * s, zf + 0.05 * s), (0.18 * s, zf + 0.2 * s), (0.0, zf + 0.22 * s)], segs=16, M=Tr(0, by, 0))], bevel=0.0, emit=False))   # the door's knob
    for zb in (cz1 + 0.6 * s, zf - 2.0 * s):                     # two bands round the boiler (clear of the dome and the smokebox), just proud
        put(c['trim'], FK.fuse('plastic', c['trim'], [_zring(br * 0.97, br * 1.035, zb - 0.25 * s, zb + 0.25 * s, by, segs=28)], bevel=0.04 * s, segs=1, emit=False))
    # the funnel: flared at the foot (sunk in the boiler) and at the crown
    put(c['dark'], FK.fuse('plastic', c['dark'], [FK.lathe_solid([(0.0, 0.0), (0.9 * s, 0.0), (0.72 * s, 0.7 * s), (0.68 * s, 1.9 * s), (0.98 * s, 2.5 * s), (1.12 * s, 2.85 * s), (0.0, 2.85 * s)], segs=20,
                                                                    M=Tr(0, by + br * 0.6, ez1 - 1.75 * s) @ UPY)], bevel=0.08 * s, segs=2, emit=False))
    # the cab roof: an arched shell sitting on the cab's arched top, its eaves over the sides and ends
    outer = [(x, ctop + crise * (1 - (x / cw) ** 2) + 0.38 * s) for x in [hw * 1.02 * (1 - 2 * k / 16) for k in range(17)]]
    inner = [(x, ctop + crise * (1 - (x / cw) ** 2) - 0.04 * s) for x in [-hw * 1.02 * (1 - 2 * k / 16) for k in range(17)]]
    put(c['dark'], FK.fuse('plastic', c['dark'], [_zplate(outer + inner, cz0 - 0.45 * s, cz1 + 0.45 * s)], bevel=0.1 * s, segs=2, emit=False))
    # the front: the buffer beam, two round buffers, the V plough under it (one dark piece, clear of the track)
    zt, zb_ = ez1 - 0.2 * s, ez1 - 0.2 * s
    bmv = bmesh.new()
    lo = [bmv.verts.new(v) for v in ((-hw * 0.8, 0.45 * s, zb_), (hw * 0.8, 0.45 * s, zb_), (0.0, 0.45 * s, ez1 + 1.45 * s))]
    hi = [bmv.verts.new(v) for v in ((-hw * 0.8, ch0 + 0.1 * s, zb_), (hw * 0.8, ch0 + 0.1 * s, zb_), (0.0, ch0 + 0.1 * s, ez1 + 0.45 * s))]
    bmv.faces.new(lo[::-1]); bmv.faces.new(hi)
    for k in range(3):
        j = (k + 1) % 3
        bmv.faces.new((lo[k], lo[j], hi[j], hi[k]))
    front = [fb(-hw * 0.95, ch0 - 0.25 * s, ez1 - 0.7 * s, hw * 0.95, ch1 - 0.05 * s, ez1 + 0.1 * s), FK.bm_solid(bmv)]
    for sx in (-1, 1):
        front.append(FK.cyl(0.38 * s, ez1, ez1 + 0.5 * s, x=sx * hw * 0.68, y=(ch0 + ch1) / 2 - 0.1 * s, segs=16))
        front.append(FK.cyl(0.58 * s, ez1 + 0.42 * s, ez1 + 0.68 * s, x=sx * hw * 0.68, y=(ch0 + ch1) / 2 - 0.1 * s, segs=20))
    put(c['dark'], FK.fuse('plastic', c['dark'], front, bevel=0.1 * s, segs=2, emit=False))
    # big drive wheels with bright rims and a coupling rod
    for sx in (-1, 1):
        zs = [ez0 + Le * 0.22, ez0 + Le * 0.5, ez0 + Le * 0.78]
        for z in zs:
            Mw = M @ Tr(sx * (hw + 0.1 * s), R_, z) @ Rz(D(-90 if sx > 0 else 90))
            K.cyl(model, c['dark'], 0, -0.4 * s, 0, R_, 0.8 * s, segs=16, bev=0.25 * s, M=Mw)
            _ring_x(model, c['rim'], R_ * 0.72, 0.16 * s, Mw @ Tr(0, 0.42 * s, 0), seg=16, rseg=6)
            K.cyl(model, c['rim'], 0, 0.4 * s, 0, 0.35 * s, 0.25 * s, segs=8, bev=0.08 * s, M=Mw)
        K.B(model, c['trim'], sx * (hw + 0.5 * s) - 0.15 * s, R_ - 0.2 * s, zs[0], sx * (hw + 0.5 * s) + 0.15 * s, R_ + 0.2 * s, zs[-1], bev=0.08 * s, segs=1, flat=True, M=M)
    # the wagon: ONE open box (the hollow rounded with it) on a dark frame, a band let round it, the blocks packed in it
    wt = H * 0.62
    wcz, whz = (wz0 + wz1) / 2, (wz1 - wz0) / 2
    put(c['dark'], FK.fuse('plastic', c['dark'], [fb(-hw * 0.9, R_ * 0.9, wz0 + 0.3 * s, hw * 0.9, R_ * 0.9 + 0.6 * s, wz1 - 0.3 * s)], bevel=0.15 * s, segs=2, emit=False))
    put(c['body'], _carve(c['body'], [fb(-hw, R_ * 0.9 + 0.5 * s, wz0, hw, wt, wz1)], [],
                          bevel=0.2 * s, segs=3, cuts1=[fb(-hw + 0.5 * s, wt - 1.4 * s, wz0 + 0.5 * s, hw - 0.5 * s, wt + 1.0 * s, wz1 - 0.5 * s)]))
    put(c['trim'], FK.fuse('plastic', c['trim'], [_rring_y(hw, whz, 0.2 * s, 0.1 * s, 0.15 * s, wt - 0.95 * s, wt - 0.4 * s, cz=wcz)], bevel=0.05 * s, segs=1, emit=False))
    for sx in (-1, 1):
        for z in (wz0 + (wz1 - wz0) * 0.28, wz0 + (wz1 - wz0) * 0.7):
            Mw = M @ Tr(sx * (hw + 0.1 * s), R_ * 0.95, z) @ Rz(D(-90 if sx > 0 else 90))
            K.cyl(model, c['dark'], 0, -0.4 * s, 0, R_ * 0.95, 0.8 * s, segs=16, bev=0.25 * s, M=Mw)
            _ring_x(model, c['rim'], R_ * 0.68, 0.16 * s, Mw @ Tr(0, 0.42 * s, 0), seg=16, rseg=6)
    bs, gap, fl = 2.0 * s, 0.2 * s, wt - 1.4 * s
    bcol = [c['trim'], c['rim'], c['rim'], c['trim']]
    for k, (dx, dz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        x, z = dx * (bs + gap) / 2, wcz + dz * (bs + gap) / 2
        put(bcol[k], FK.fuse('plastic', bcol[k], [fb(x - bs / 2, fl + 0.02 * s, z - bs / 2, x + bs / 2, fl + bs, z + bs / 2)], bevel=0.22 * s, segs=2, emit=False))
    tb = 1.8 * s
    put(c.get('accent', c['trim']), FK.fuse('plastic', c.get('accent', c['trim']), [fb(-tb / 2, fl + bs + 0.02 * s, wcz - tb / 2, tb / 2, fl + bs + tb, wcz + tb / 2)], bevel=0.22 * s, segs=2, emit=False))
    # the coupling: the engine's rear beam, the wagon's front beam, a drawbar, two round couplers just touching
    mid = (ez0 + wz1) / 2
    yc = (ch0 + ch1) / 2 - 0.1 * s
    cp = [fb(-hw * 0.9, ch0 - 0.2 * s, ez0 - 0.35 * s, hw * 0.9, ch1 - 0.05 * s, ez0 + 0.3 * s),
          fb(-hw * 0.9, R_ * 0.9 - 0.1 * s, wz1 - 0.3 * s, hw * 0.9, R_ * 0.9 + 1.0 * s, wz1 + 0.35 * s),
          FK.cyl(0.3 * s, wz1 + 0.2 * s, ez0 - 0.2 * s, y=yc, segs=16),
          FK.cyl(0.6 * s, mid + 0.03 * s, mid + 0.27 * s, y=yc, segs=20),
          FK.cyl(0.6 * s, mid - 0.27 * s, mid - 0.03 * s, y=yc, segs=20)]
    put(c['dark'], FK.fuse('plastic', c['dark'], cp, bevel=0.08 * s, segs=2, emit=False))
