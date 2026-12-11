# Deep Space finisher ship, WARSHIP FINAL ("F"). Round 6: both critics GO (player Q2 8, art director Q2 ring + Q3 tower 8.5).
# Last fixes: blunt chisel jaw tips (~45% of root), 2 rails on the lower jaw, 5 even sponsons per flank with casemates
# between, ring section scaled with the ring, wider bridge brow + deeper glacis, tower 1.25, ring (12.8, 17.2).
# (was:) round 6 ("Q", production pass). Round 5: art director GO 8/10 on P2's body + P3's
# ring; player 7.5. Merged fixes: deck line unbroken to a pointed, down-raked tip + an armoured shoulder collar at the
# bow root; solid jaws + fixed cheek plates (a muzzle), the core further forward, longer prongs; P3's ring with clear air;
# front turret moved back; 7 secondary sponson turrets per flank + 2 big casemates instead of the gun bays; tier fronts
# sloped back (glacis); the V keel carried into the engine block.
# (was:) WARSHIP round 5 ("P"). Round 4 critics: N3 = 7 and 7.5/10 (both picks); shared fixes:
#  1 bow: short (~0.22L before the ring), massive, straight facets to a BLUNT chisel tip (no needle); the chine and the
#    gold strake run to the tip; each jaw ~half the hull height at the root
#  2 top view a true arrowhead: straight leading edges tip -> hard shoulder ~70% back (beam ~0.26L), then parallel to a
#    full-width stern (block + corner pods on the arrowhead's rear corners)
#  3 reveal: jaws open ~30 deg each, inner faces = deep U-channels with gold rib rails; the core big (~0.6x root height)
#    slid forward on a cradle with four short prongs pointing at it (retracted inside when closed)
#  4 ring: ~2.25x hull height across, section ~0.13 of the diameter, NO spokes: four short heavy tapered pylons from the
#    hull shoulders, big clamps
#  5 tower: sharp faceted tiers (sloped armour walls, hard edges), set back, raked visor overhangs, windows only on the
#    bridge front (+ one band low); a tall tapered blade mast with a crossbar
#  6 belly: one continuous V keel (deepest mid-ship, fading into bow and stern) with hangar mouths in its flanks
#   P1 spec | P2 broader beam | P3 bigger ring | P4 = P1 open (the reveal)
#   blender -b --factory-startup -P warship5.py -- <out dir> [samples]
import os, sys
_here = os.path.dirname(os.path.abspath(__file__))
os.environ['WAR4_NORENDER'] = '1'
exec(open(os.path.join(_here, 'warship4.py'), encoding='utf-8').read())       # kit + chine helpers + round-4 parts

TIP = 46.0; SHOULDER = -22.0


def p_rows(beam=13.0):
    """(x, hw, zb, zt, zc, ridge, keel, deck, low): straight-edged arrowhead plan, a rising-wedge deck, a V keel that is
    deepest mid-ship"""
    def hw(x): return beam if x <= SHOULDER else 1.3 + (beam - 1.3) * (TIP - x) / (TIP - SHOULDER)
    rows = []
    for x, zb, zt, zc, ridge, keel in ((-46, -6.0, 6.0, -1.4, .4, 3.0), (-34, -6.4, 6.3, -1.4, .5, 3.8), (SHOULDER, -6.6, 6.4, -1.4, .5, 4.4),
                                        (-8, -6.4, 6.3, -1.4, .5, 4.6), (8, -5.9, 6.0, -1.3, .45, 3.6), (24, -5.1, 5.6, -1.2, .45, 1.8),
                                        (34, -4.0, 4.0, -1.0, .35, 0.9), (TIP, -2.9, 0.5, -1.1, .1, 0.2)):
        rows.append((x, hw(x), zb, zt, zc, ridge, keel, .64, .55))
    return rows


def p_jaws(t, M, R, x0, open_, g=0.12):
    """the bow from x0, split at the chine into two jaws; each jaw's inner face is a U-channel with three gold rails"""
    xs = [x0, x0 + 2, x0 + 5, x0 + 8, x0 + 11, x0 + 14, x0 + 17, TIP - 2, TIP]
    U, L_, rails = [], [], []
    for x in xs:
        _, hw, zb, zt, zc, ridge, keel, deck, low = cat(R, x)
        u = (x - x0) / (TIP - x0)
        chU = (zt - zc) * (0.55 - 0.45 * u); chL = (zc - zb) * (0.55 - 0.45 * u); wc = hw * 0.62
        U.append((x, [(hw, zc + g), (hw * deck, zt), (0, zt + ridge), (-hw * deck, zt), (-hw, zc + g), (-wc, zc + g), (-wc, zc + g + chU), (wc, zc + g + chU), (wc, zc + g)]))
        L_.append((x, [(hw, zc - g), (wc, zc - g), (wc, zc - g - chL), (-wc, zc - g - chL), (-wc, zc - g), (-hw, zc - g), (-hw * low, zb), (0, zb - keel), (hw * low, zb)]))
        rails.append((x, zc + g + chU, zc - g - chL, wc))
    hz = cat(R, x0)[4]
    MU = M @ T(x0, 0, hz) @ Ry(-open_) @ T(-x0, 0, -hz); ML = M @ T(x0, 0, hz) @ Ry(open_) @ T(-x0, 0, -hz)
    loft(t, U, MU, 'jawU', 0.12); loft(t, L_, ML, 'jawL', 0.12)
    for f in (-0.55, 0.0, 0.55):
        loft(t, [(x, sec(0.2, zu - 0.45, zu + 0.05, 0, 0, .3, 1.0, f * wc)) for x, zu, zl, wc in rails[:-1]], MU, 'trim', 0.03)
    for f in (-0.45, 0.45):
        loft(t, [(x, sec(0.26, zl - 0.05, zl + 0.5, 0, 0, .3, 1.0, f * wc)) for x, zu, zl, wc in rails[:-1]], ML, 'trim', 0.03)
    # the chine strake carried to the tip, on both jaws' edges
    for s in (1, -1):
        loft(t, [(x, csec(0.45, cat(R, x)[4] + g, cat(R, x)[4] + 0.75, cat(R, x)[4] + 0.4, 0, 0, 0.5, 0.5, s * (cat(R, x)[1] + 0.02))) for x in xs[:-1]], MU, 'trim', 0.05)
        loft(t, [(x, csec(0.45, cat(R, x)[4] - 0.75, cat(R, x)[4] - g, cat(R, x)[4] - 0.4, 0, 0, 0.5, 0.5, s * (cat(R, x)[1] + 0.02))) for x in xs[:-1]], ML, 'trim', 0.05)


def cradle(t, M, x0, zc, open_):
    """the core's cradle: a spine out of the hull front, a cup, four short prongs; the core rides forward when open"""
    k = min(1.0, open_ / 30.0)
    xc = x0 + 0.5 + 8.3 * k; rc = 2.3 + 1.3 * k
    cyl(t, 1.3, max(0.8, xc - rc - x0 + 0.6), M @ T(x0 - 1.0, 0, zc), 'hull', 12, 0.05)
    lathe(t, [(-rc * 0.55, 0.01), (-rc * 0.55, rc * 0.5), (-rc * 0.1, rc * 0.95), (0.0, rc * 1.02), (-rc * 0.25, rc * 0.92), (-rc * 0.6, rc * 0.5), (-rc * 0.6, 0.01)],
          M @ T(xc - rc * 0.35, 0, zc), 24, 'hull', 0.04)
    for a in (45, 135, 225, 315):
        Mp = M @ T(xc - rc * 0.75, 0, zc) @ Rx(a) @ T(0, 0, rc * 1.3) @ Ry(22)
        lathe(t, [(0, 0.01), (0, 0.7), (rc * 1.0, 0.14), (rc * 1.0, 0.01)], Mp, 8, 'trim', 0.02)
    core(t, M @ T(xc, 0, zc), rc)


def faceted_tier(rows, k, z0, h, overhang=1.6):
    """a sharp tier: trapezoid sections (sloped armour walls, hard edges); the front row becomes a raked visor
    overhanging forward"""
    out = []
    for x, hw in rows:
        out.append((x, csec(hw, z0, z0 + h * k, z0 + 0.15, 0.15, 0.0, 0.74, 1.0)))
    xf, hwf = rows[-1]
    out.append((xf + h * k * 0.75, csec(hwf * 0.95, z0, z0 + 0.35, z0 + 0.15, 0.05, 0.0, 0.8, 1.0)))
    return out


def casemate(t, M, R, x, z, s):
    """a big recessed broadside casemate on the upper belt: a dark port laid on the slope, an armoured frame, two
    thick barrels out along the face normal"""
    r = cat(R, x); hw, zt, zc, deck = r[1], r[3], r[4], r[7]
    nrm = Vector((0, s * (zt - zc), hw * (1 - deck))).normalized()
    q = Vector((0, 1, 0)).rotation_difference(nrm).to_matrix().to_4x4()
    B = M @ T(x, s * cflank(R, x, z), z) @ q
    box(t, (6.0, 0.7, 3.0), B, 'dark', 0)
    for (cx, cz, sx, sz) in ((0, 1.8, 7.0, 0.6), (0, -1.8, 7.0, 0.6), (-3.4, 0, 0.6, 3.0), (3.4, 0, 0.6, 3.0)):
        box(t, (sx, 1.1, sz), B @ T(cx, 0.35, cz), 'hull', 0.08)
    for dx in (-1.4, 1.4):
        cyl(t, 0.45, 4.2, B @ T(dx, 0.1, 0) @ Rz(90), 'hull', 12, 0.03)
        cyl(t, 0.62, 0.9, B @ T(dx, 4.0, 0) @ Rz(90), 'hull', 12, 0.04)


def sponson_turret(t, M, R, x, s, sc_=0.95):
    zt = cat(R, x)[3]; zp = zt - 1.8; y = cflank(R, x, zp)
    box(t, (4.6, 2.8, 1.1), M @ T(x, s * (y + 0.9), zp - 0.55), 'hull', 0.1)
    box(t, (3.4, 1.6, 1.4), M @ T(x, s * (y + 0.2), zp - 1.5), 'hull', 0.1)
    turret(t, M @ T(x, s * (y + 1.0), zp) @ Rz(s * 75), sc_)


def collar(t, M, R, xs):
    rows = []
    for x in xs:
        r = list(cat(R, x)); r[1] = r[1] * 1.07 + 0.55; r[3] += 1.0; r[2] -= 0.6
        rows.append(tuple(r))
    loft(t, crows(rows), M, sub=0, panel=None, bev=0.18)


def cheeks(t, M, R, x0, x1):
    for s in (1, -1):
        rows = []
        for k in range(6):
            x = x0 + (x1 - x0) * k / 5.0; r = cat(R, x); h = 3.4 - 1.6 * k / 5.0
            rows.append((x, sec(0.36, r[4] - h, r[4] + h, 0, 0, 0.3, 1.0, s * (r[1] + 0.3))))
        loft(t, rows, M, 'hull', 0.1)


def p_ship(t, M, op, beam=14.6, tower=1.25, ringR=(12.8, 17.2), ring_x=21.0):
    R = p_rows(beam)
    loft(t, crows([r for r in R if r[0] <= 24] + [(26.0,) + cat(R, 26.0)[1:]]), M, sub=2, panel=(0.38, 0.24))
    p_jaws(t, M, R, 24.0, op)
    cradle(t, M, 24.0, cat(R, 24.0)[4], op)
    cbelt(t, M, [r for r in R if r[0] <= 24])
    collar(t, M, R, (21.6, 22.6, 24.9, 25.8))
    cheeks(t, M, R, 23.6, 33.0)
    # ring: thick square section, four short heavy pylons from the hull shoulders, big clamps
    R0, R1 = ringR
    ring(t, R0, R1, 0.2 * R1, M @ T(ring_x, 0, 0))
    for a in (45, 135, 225, 315):
        plate(t, [(-2.6, 3.6), (2.6, 3.6), (1.7, R0 + 0.8), (-1.7, R0 + 0.8)], 0.17 * R1, M @ T(ring_x, 0, 0) @ Rx(a) @ Rx(-90), 'hull', 0.16, taper=0.8)
        box(t, (6.4, 3.6, 1.4), M @ T(ring_x, 0, 0) @ Rx(a) @ T(0, 0, R1 + 0.45), 'hull', 0.16)
        box(t, (5.4, 2.6, 0.7), M @ T(ring_x, 0, 0) @ Rx(a) @ T(0, 0, R0 - 0.2), 'hull', 0.1)
    # forward citadel
    CD = [(-6, 7.0, 5.4, 8.2, .2, 0, .28, 1.12), (4, 5.6, 5.4, 7.9, .2, 0, .28, 1.12), (8.5, 3.4, 5.2, 7.0, .1, 0, .3, 1.1), (10.5, 1.6, 5.2, 5.9, .05, 0, .3, 1.05)]
    loft(t, hullrows(CD), M, sub=1, panel=(0.3, 0.16))
    # the tower: faceted tiers set back, raked visors, the bridge slab, a blade mast
    k = tower; z1 = 5.6
    loft(t, faceted_tier([(-36, 7.6), (-26, 9.6), (-12, 9.0), (-7, 6.4)], k, z1, 5.0), M, panel=(0.3, 0.14))
    z2 = z1 + 5.0 * k
    loft(t, faceted_tier([(-31, 5.4), (-24, 6.8), (-15, 6.3), (-11.5, 4.6)], k, z2 - 0.2, 4.4), M, panel=(0.28, 0.14))
    z3 = z2 + 4.2 * k
    loft(t, faceted_tier([(-28, 4.0), (-22, 4.8), (-17, 4.4), (-14.5, 3.4)], k, z3 - 0.2, 3.8, 1.3), M, panel=(0.26, 0.12))
    zb_ = z3 + 3.6 * k
    loft(t, [(-25, csec(5.6, zb_, zb_ + 2.0, zb_ + 0.6, 0.2, 0, .8, .9)), (-16, csec(8.6, zb_ - 0.2, zb_ + 2.4, zb_ + 0.6, 0.3, 0, .8, .88)),
             (-10.2, csec(8.2, zb_ + 0.9, zb_ + 2.6, zb_ + 1.0, 0.1, 0, .82, .85))], M, 'hull', 0.08)
    box(t, (0.3, 12.0, 0.7), M @ T(-10.05, 0, zb_ + 1.75), 'window', 0)
    fin(t, [(-25.5, zb_ + 2.2), (-15.5, zb_ + 2.4), (-19.6, zb_ + 10.5), (-21.2, zb_ + 10.8)], 1.1, 0, 0, M)
    box(t, (1.6, 8.0, 0.7), M @ T(-20.6, 0, zb_ + 7.6), 'hull', 0.1)
    fin(t, [(-40, 5.8), (-28, z1 + 5.0 * k), (-28, z3 + 3.2 * k), (-34, z2 + 3.0 * k)], 3.0, 0, 0, M)
    fk = 1 - 0.26 * 1.45 / (5.0 * k - 0.15)
    win_groups_sec(t, M, [(x, hw * fk - 0.08, z1, z1 + 5 * k, 0.15, 0, 0.0, 1.0) for x, hw in ((-36, 7.6), (-26, 9.6), (-12, 9.0), (-7, 6.4))], -30, -10, z1 + 1.6, group=5, gap=2)
    # main battery stepped up toward the tower; one aft
    s_ = 1.35
    barbette(t, M, 13.5, 0, 5.4, 6.8, 3.3); main_turret(t, M @ T(13.5, 0, 6.8), s_)
    barbette(t, M, 4.5, 0, 7.4, 9.6, 3.3); main_turret(t, M @ T(4.5, 0, 9.6), s_)
    barbette(t, M, -4.5, 0, 8.0, 12.4, 3.3); main_turret(t, M @ T(-4.5, 0, 12.4), s_)
    # full-width stern: central block + corner pods on the arrowhead's rear corners, armour blades
    EB = [(-54, 7.6, -6.0, 7.0, 0.5, .5, 2.0, .7, .6), (-46, 8.4, -6.6, 7.6, 0.4, .6, 3.0, .7, .6), (-40, 8.0, -6.4, 7.0, 0.2, .5, 3.4, .7, .6)]
    loft(t, crows(EB), M, sub=1, panel=(0.3, 0.16))
    for (y, z, r) in ((0, 3.0, 3.0), (-3.9, -2.4, 2.5), (3.9, -2.4, 2.5)): nozzle(t, r, r * 1.22, r * 1.5, M @ T(-54, y, z))
    barbette(t, M, -47, 0, 7.4, 8.8, 3.0); main_turret(t, M @ T(-47, 0, 8.8) @ Rz(180), 1.2)
    for s in (1, -1):
        yp = s * (beam - 0.4)
        PD = [(-54, 3.2, -3.8, 3.2, -0.4, .3, .6, .65, .6), (-46, 3.8, -4.4, 3.8, -0.6, .4, .8, .65, .6), (-38, 3.0, -3.8, 3.4, -0.8, .3, .6, .65, .6)]
        loft(t, crows(PD, yp), M, sub=1, panel=(0.26, 0.14))
        nozzle(t, 2.4, 2.9, 3.4, M @ T(-54, yp, -0.4))
        plate(t, [(-52.5, s * (beam + 3.0)), (-39, s * (beam + 2.6)), (-43, s * (beam + 8.0)), (-51.5, s * (beam + 8.5))], 1.2, M @ T(0, 0, -0.6), 'hull', 0.14, taper=0.9)
        main_turret(t, M @ T(-44, yp, 4.0) @ Rz(s * 20), 0.75)
        for x in (2, -22): casemate(t, M, R, x, 1.4, s)
        for x in (-40, -28, -16, -4, 8): sponson_turret(t, M, R, x, s)
        cwin_groups(t, M, R, -40, 18, -2.8, sides=(s,)); cwin_groups(t, M, R, -38, 12, -4.4, sides=(s,), group=5)
        # hangar mouths in the keel's flanks
        for xh in (-20, -6):
            r = cat(R, xh); hw, zb, keel, low = r[1], r[2], r[6], r[8]
            y0 = hw * low; ang = math.degrees(math.atan2(keel, y0))
            ym, zm = y0 * 0.5, zb - keel * 0.5
            nrm = Vector((0, s * keel, -y0)).normalized()
            q = Vector((0, 1, 0)).rotation_difference(nrm).to_matrix().to_4x4()
            box(t, (9.0, 0.5, min(3.0, math.hypot(keel, y0) * 0.55)), M @ T(xh, s * ym, zm) @ q @ T(0, 0.1, 0), 'dark', 0)
            box(t, (10.2, 0.9, 0.5), M @ T(xh, s * ym, zm) @ q @ T(0, 0.25, min(3.0, math.hypot(keel, y0) * 0.55) / 2 + 0.25), 'hull', 0.06)
        main_turret(t, M @ T(-30, s * 5.2, cat(R, -30)[2] - cat(R, -30)[6] * (1 - 5.2 / (cat(R, -30)[1] * .55)) + 0.2) @ Rx(180), 0.8)
    greebles(t, (-36, -32, -4, 4), 5.6, 4, 601, M, hmax=0.6)


def f1(t, M, op): p_ship(t, M, op)
def f2(t, M, op): p_ship(t, M, op, tower=1.18)
def f3(t, M, op): p_ship(t, M, op, tower=1.32)
def f4(t, M, op): p_ship(t, M, 30.0)


if os.environ.get('WAR7_NORENDER') != '1':
    render_takes([('F1', f1), ('F2', f2), ('F3', f3), ('F4', f4)], 175)
