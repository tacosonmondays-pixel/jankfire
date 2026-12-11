# Deep Space finisher ship, WARSHIP round 4: "N" = round 3's L3 Arrow (both critics' pick: 6 and 6.5/10) rebuilt to
# their shared notes:
#  - the arrowhead IS the hull: a faceted armour section (flat deck, sloped belts, a hard chine at 40% height, V keel),
#    widest ~65% back, 0.25L across, ~0.15L tall; one rising wedge in side view (bow tip low, deck climbs to the tower)
#  - no neck: the front 0.28L is the hull itself and splits into an upper and a lower armoured jaw that close to a seam;
#    the core sits in a socket at the jaw roots (tent cavities inside the jaws), hidden until they open
#  - one stepped three-tier command tower ~60% back, raked front, overhanging bridge slab with the window band, one
#    heavy mast, a thick tapered buttress fin behind
#  - three big faceted triple turrets stepped up toward the tower + one aft; recessed gun bays in the belts
#  - one halo ring at the jaw roots, square chamfered section, four chunky trapezoid clamps
#  - stern: a raised central engine block (3 big nozzles) + two corner engine pods, V-notches between, flat armour blades
#  - a belly prism keel with hangar mouths; windows in short groups per panel; no thin aerials
#   N1 the spec | N2 ring forward round the jaws, bigger | N3 broader beam + taller tower | N4 = N1 with the jaws open
#   blender -b --factory-startup -P warship4.py -- <out dir> [samples]
import os, sys
_here = os.path.dirname(os.path.abspath(__file__))
os.environ['WAR_NORENDER'] = '1'
exec(open(os.path.join(_here, 'warship3.py'), encoding='utf-8').read())       # kit + chine helpers (no render)


def cwin_groups(t, M, R, x0, x1, z, yc=0.0, step=1.25, group=4, gap=2, sides=(1, -1), size=(0.95, 0.3, 0.34)):
    items = []
    for s in sides:
        k = 0; x = x0
        while x <= x1:
            if k % (group + gap) < group:
                items.append((size, M @ T(x, yc + s * (cflank(R, x, z) + 0.26), z)))
            x += step; k += 1
    multi_box(t, items, 'window')


def win_groups_sec(t, M, H, x0, x1, z, step=1.25, group=4, gap=2):
    items = []
    for s in (1, -1):
        k = 0; x = x0
        while x <= x1:
            if k % (group + gap) < group: items.append(((0.95, 0.3, 0.34), M @ T(x, s * (flank(H, x, z) + 0.26), z)))
            x += step; k += 1
    multi_box(t, items, 'window')


def main_turret(t, M, s=1.0):
    """a big faceted triple turret: an octagonal stepped base, a chine-section housing with a raked armoured face,
    mantlets, three thick barrels with muzzle brakes"""
    lathe(t, [(0, 0.01), (0, 2.5 * s), (0.35 * s, 2.6 * s), (0.6 * s, 2.3 * s), (0.6 * s, 0.01)], M @ Ry(-90) @ Rx(22.5), 8, 'hull', 0.04)
    loft(t, [(-2.8 * s, csec(2.0 * s, 0.5 * s, 2.0 * s, 1.1 * s, 0.15 * s, 0, .7, .9)), (-1.6 * s, csec(2.5 * s, 0.5 * s, 2.5 * s, 1.2 * s, .25 * s, 0, .72, .92)),
             (1.2 * s, csec(2.5 * s, 0.5 * s, 2.5 * s, 1.2 * s, .25 * s, 0, .72, .92)), (2.6 * s, csec(2.0 * s, 0.5 * s, 1.35 * s, 0.9 * s, .1 * s, 0, .75, .95))],
         M, 'hull', 0.06)
    for yy in (-1.0 * s, 0, 1.0 * s):
        box(t, (0.9 * s, 0.7 * s, 0.8 * s), M @ T(2.6 * s, yy, 1.05 * s), 'hull', 0.05)
        cyl(t, 0.3 * s, 6.0 * s, M @ T(2.8 * s, yy, 1.05 * s), 'hull', 10, 0.02)
        cyl(t, 0.42 * s, 0.9 * s, M @ T(8.4 * s, yy, 1.05 * s), 'hull', 10, 0.03)


def gun_bay(t, M, x, y, z, s):
    box(t, (3.0, 0.6, 1.3), M @ T(x, s * y, z), 'dark', 0)
    for dx in (-0.7, 0.7):
        cyl(t, 0.26, 3.0, M @ T(x + dx, s * (y - 0.2), z) @ Rz(s * 62), 'hull', 10, 0.02)
    box(t, (3.8, 0.9, 0.35), M @ T(x, s * (y + 0.1), z + 0.85), 'hull', 0.05)


def hull_rows(beam=1.0):
    # (x, hw, zb, zt, zc, ridge, keel, deck, low)
    return [(-40, 12.0 * beam, -5.5, 5.6, -1.2, .4, 1.8, .62, .55), (-22, 13.0 * beam, -6.5, 6.2, -1.4, .5, 2.4, .64, .55),
            (-8, 12.6 * beam, -6.4, 6.2, -1.4, .5, 2.4, .64, .55), (8, 10.6 * beam, -5.8, 5.6, -1.3, .45, 2.1, .64, .56),
            (20, 8.4 * beam, -5.0, 4.9, -1.2, .4, 1.7, .65, .57), (27, 7.0 * beam, -4.5, 4.4, -1.2, .35, 1.4, .66, .58),
            (34, 5.8 * beam, -4.0, 3.8, -1.3, .3, 1.1, .67, .6), (42, 4.0 * beam, -3.2, 2.6, -1.4, .2, .8, .68, .62),
            (50, 1.8 * beam, -2.4, 1.0, -1.5, .1, .4, .7, .65), (55, 0.3, -2.0, -1.2, -1.6, 0, .05, .7, .7)]


def jaws(t, M, R, x0, xc, rc, open_, g=0.12):
    """the bow from x0 on, split at the chine into two jaws with tent cavities round the core at xc"""
    xs = [x0, x0 + 1, x0 + 2, x0 + 3, xc - 1, xc, xc + 1, xc + 2, xc + 3, xc + 4, 38, 42, 46, 50, 53, 55]
    xs = sorted(set(round(x, 2) for x in xs if x0 <= x <= 55))
    U, L_ = [], []
    for x in xs:
        _, hw, zb, zt, zc, ridge, keel, deck, low = cat(R, x)
        d = abs(x - xc); cav = math.sqrt(max(0.0, (rc + 0.5) ** 2 - d * d)) if d < rc + 0.5 else 0.0
        cav = min(cav, (zt - zc) * 0.8)
        U.append((x, [(hw, zc + g), (hw * deck, zt), (0, zt + ridge), (-hw * deck, zt), (-hw, zc + g), (-hw * 0.45, zc + g + cav * 0.8), (0, zc + g + cav), (hw * 0.45, zc + g + cav * 0.8)]))
        cavl = min(cav, (zc - zb) * 0.85)
        L_.append((x, [(hw, zc - g), (hw * 0.45, zc - g - cavl * 0.8), (0, zc - g - cavl), (-hw * 0.45, zc - g - cavl * 0.8), (-hw, zc - g), (-hw * low, zb), (0, zb - keel), (hw * low, zb)]))
    hz = cat(R, x0)[4]
    loft(t, U, M @ T(x0, 0, hz) @ Ry(-open_) @ T(-x0, 0, -hz), 'jawU', 0.12)
    loft(t, L_, M @ T(x0, 0, hz) @ Ry(open_) @ T(-x0, 0, -hz), 'jawL', 0.12)


def n_ship(t, M, op, beam=1.0, tower=1.0, ring_x=22.5, ring_R=(14.0, 17.2)):
    R = hull_rows(beam)
    loft(t, crows([r for r in R if r[0] <= 28]), M, sub=2, panel=(0.38, 0.24))
    jaws(t, M, R, 26, 30.5, 2.8, op)
    core(t, M @ T(30.5, 0, cat(R, 30.5)[4]), 2.8)
    cbelt(t, M, [r for r in R if r[0] <= 26])
    # the halo ring + four trapezoid clamps
    R0, R1 = ring_R
    ring(t, R0, R1, 1.9, M @ T(ring_x, 0, 0))
    for a in (45, 135, 225, 315):
        plate(t, [(-2.0, 5.0), (2.0, 5.0), (1.3, R0 + 0.6), (-1.3, R0 + 0.6)], 1.8, M @ T(ring_x, 0, 0) @ Rx(a) @ Rx(-90), 'hull', 0.12, taper=0.85)
        box(t, (5.0, 2.4, 1.0), M @ T(ring_x, 0, 0) @ Rx(a) @ T(0, 0, R1 + 0.3), 'hull', 0.12)
    # forward raised deck (citadel) carrying turret B
    CD = [(-6, 8.6 * beam, 5.4, 8.4, .2, 0, .28, 1.12), (6, 7.6 * beam, 5.0, 8.0, .2, 0, .28, 1.12), (12, 4.6 * beam, 4.8, 6.8, .1, 0, .3, 1.1),
          (14.5, 2.0, 4.6, 5.4, .05, 0, .3, 1.05)]
    loft(t, hullrows(CD), M, sub=1, panel=(0.3, 0.16))
    # the command tower: three tiers, raked fronts, the bridge slab, one heavy mast, the buttress fin
    k = tower
    T1 = [(-34, 7.0 * beam, 5.6, 5.6 + 4.6 * k, .2, 0, .28, 1.1), (-26, 9.2 * beam, 5.6, 5.6 + 5.4 * k, .3, 0, .26, 1.1),
          (-10, 8.8 * beam, 5.6, 5.6 + 5.2 * k, .3, 0, .26, 1.1), (-5, 5.5 * beam, 5.6, 5.6 + 3.4 * k, .2, 0, .3, 1.1)]
    z2 = 5.6 + 4.4 * k
    T2 = [(-30, 5.0 * beam, z2, z2 + 4.2 * k, .2, 0, .28, 1.12), (-24, 6.6 * beam, z2, z2 + 4.8 * k, .3, 0, .26, 1.12),
          (-14, 6.2 * beam, z2, z2 + 4.6 * k, .3, 0, .26, 1.12), (-10, 3.6 * beam, z2, z2 + 2.4 * k, .2, 0, .3, 1.1)]
    z3 = z2 + 4.0 * k
    T3 = [(-27, 3.6 * beam, z3, z3 + 3.6 * k, .2, 0, .3, 1.12), (-22, 4.6 * beam, z3, z3 + 4.4 * k, .3, 0, .28, 1.12),
          (-16, 4.2 * beam, z3, z3 + 4.2 * k, .2, 0, .3, 1.12), (-13, 2.6 * beam, z3, z3 + 2.4 * k, .1, 0, .3, 1.1)]
    for TT in (T1, T2, T3): loft(t, hullrows(TT), M, sub=1, panel=(0.28, 0.14))
    zb_ = z3 + 4.0 * k
    BS = [(-24, 5.5 * beam, zb_, zb_ + 2.0, .2, 0, .3, .9), (-15, 7.6 * beam, zb_ - 0.2, zb_ + 2.6, .3, 0, .3, .85), (-11.5, 6.6 * beam, zb_ + 0.4, zb_ + 2.0, .1, 0, .35, .8)]
    loft(t, hullrows(BS), M)
    box(t, (0.3, 9.6 * beam, 0.75), M @ T(-11.3, 0, zb_ + 1.2), 'window', 0)
    fin(t, [(-23.5, zb_ + 2.2), (-16.5, zb_ + 2.4), (-18.2, zb_ + 8.5), (-21.8, zb_ + 9.0)], 1.8, 0, 0, M)
    box(t, (1.4, 9.0, 0.9), M @ T(-20, 0, zb_ + 7.0), 'hull', 0.1)
    lathe(t, [(0, 0.01), (0, 1.8), (0.5, 1.6), (0.9, 0.6), (0.9, 0.01)], M @ T(-18.4, 0, zb_ + 8.6) @ Ry(-60), 16, 'hull', 0.04)
    fin(t, [(-38, 5.6), (-27, 5.6 + 4.6 * k), (-27, z3 + 3.4 * k), (-33, z2 + 3.0 * k)], 3.0, 0, 0, M)
    win_groups_sec(t, M, T1, -30, -8, 5.6 + 2.6 * k); win_groups_sec(t, M, T2, -27, -12, z2 + 2.3 * k, group=3, gap=1)
    win_groups_sec(t, M, BS, -22, -14, zb_ + 1.2, group=3, gap=1)
    # main battery, stepped up toward the tower; one aft
    s_ = 1.35
    barbette(t, M, 17, 0, 4.8, 6.4, 3.4); main_turret(t, M @ T(17, 0, 6.4), s_)
    barbette(t, M, 7, 0, 7.6, 8.8, 3.4); main_turret(t, M @ T(7, 0, 8.8), s_)
    barbette(t, M, -2.5, 0, 8.0, 11.6, 3.4); main_turret(t, M @ T(-2.5, 0, 11.6), s_)
    # stern: central engine block + corner pods, V-notches, armour blades
    EB = [(-52, 7.2 * beam, -6.0, 7.0, 0.5, .5, 1.0, .7, .6), (-44, 7.8 * beam, -6.6, 7.6, 0.4, .6, 1.4, .7, .6), (-36, 7.4 * beam, -6.4, 7.0, 0.2, .5, 1.6, .7, .6)]
    loft(t, crows(EB), M, sub=1, panel=(0.3, 0.16))
    for (y, z, r) in ((0, 3.0, 3.0), (-3.9, -2.4, 2.5), (3.9, -2.4, 2.5)): nozzle(t, r, r * 1.22, r * 1.5, M @ T(-52, y, z))
    barbette(t, M, -45, 0, 7.4, 8.8, 3.0); main_turret(t, M @ T(-45, 0, 8.8) @ Rz(180), 1.2)
    for s in (1, -1):
        yp = s * 14.0 * beam
        PD = [(-52, 3.0, -3.6, 3.2, -0.4, .3, .6, .65, .6), (-42, 3.6, -4.2, 3.8, -0.6, .4, .8, .65, .6), (-34, 2.6, -3.6, 3.2, -0.8, .3, .6, .65, .6)]
        loft(t, crows(PD, yp), M, sub=1, panel=(0.26, 0.14))
        nozzle(t, 2.3, 2.8, 3.3, M @ T(-52, yp, -0.4))
        plate(t, [(-50.5, s * (14.0 * beam + 3.0)), (-37, s * (14.0 * beam + 2.6)), (-41, s * (14.0 * beam + 8.5)), (-49.5, s * (14.0 * beam + 9.0))],
              1.2, M @ T(0, 0, -0.6), 'hull', 0.14, taper=0.9)
        for x in (14, 4, -6): gun_bay(t, M, x, cflank(R, x, 1.2) + 0.15, 1.2, s)
        main_turret(t, M @ T(-41, yp, 4.0) @ Rz(s * 20), 0.75)
        cwin_groups(t, M, R, -38, 24, 3.4, sides=(s,)); cwin_groups(t, M, R, -36, 20, -2.8, sides=(s,), group=5)
        # belly turrets
        main_turret(t, M @ T(-28, s * 6.8 * beam, -7.4) @ Rx(180), 0.85)
    # belly prism keel with hangar mouths
    KL = [(-34, 2.5, -9.0, -5.0, -7.0, 0, .6, .9, .5), (-24, 4.4, -12.0, -5.5, -9.0, 0, 1.0, .9, .45), (2, 4.4, -12.0, -5.5, -9.0, 0, 1.0, .9, .45),
          (14, 2.4, -8.2, -5.0, -6.6, 0, .5, .9, .5)]
    loft(t, crows(KL), M, sub=1, panel=(0.26, 0.14))
    for s in (1, -1):
        box(t, (10, 0.6, 2.2), M @ T(-11, s * (cflank(KL, -11, -9.6) + 0.12), -9.6), 'dark', 0)
        for (cx, cz, sx, sz) in ((-11, -8.1, 11.4, 0.6), (-11, -11.1, 11.4, 0.6), (-16.4, -9.6, 0.6, 2.6), (-5.6, -9.6, 0.6, 2.6)):
            box(t, (sx, 0.9, sz), M @ T(cx, s * (cflank(KL, -11, -9.6) + 0.35), cz), 'hull', 0.06)
    greebles(t, (-34, -30, -4, 4), 5.6, 5, 501, M, hmax=0.7)


def n1(t, M, op): n_ship(t, M, op)
def n2(t, M, op): n_ship(t, M, op, ring_x=31.5, ring_R=(14.6, 18.0))
def n3(t, M, op): n_ship(t, M, op, beam=1.15, tower=1.18)
def n4(t, M, op): n_ship(t, M, 24.0)


if os.environ.get('WAR4_NORENDER') != '1':
    render_takes([('N1', n1), ('N2', n2), ('N3', n3), ('N4', n4)], 160)
