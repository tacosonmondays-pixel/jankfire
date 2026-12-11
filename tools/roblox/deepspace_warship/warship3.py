# Deep Space finisher ship, WARSHIP round 3. Round 2 verdict (own look): from behind, C1 Dreadnought and C3 Lance
# read as real warships; from the front all four were blimps (round chamfered sections) and the open beak read as a
# claw. Round 3 = four takes on the C1/C3 line with a hard CHINE hull (a sharp waist edge, sloped decks above, sloped
# flanks below), bigger turrets, a closed pointed prow (petals or jaws shut, the core only a dark slit until it fires),
# sponsons, a real engine bank.
#   L1 Lance        - C3 sharpened: three gold rings on the neck, four-petal prow, swept gun wings
#   L2 Dreadnought  - C1 sharpened: stepped decks, A/B/X turrets, flank sponsons, one ring, four-petal prow
#   L3 Arrow        - a broad-sterned arrowhead hull, a tall fin tower, swept blades, the big halo ring, jaw prow
#   L4 Lance+pods   - L1's hull with two long gun pods on pylons instead of wings
#   blender -b --factory-startup -P warship3.py -- <out dir> [samples]      (env WAR_OPEN=<deg> opens the prow)
import os, sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'warship_kit.py'), encoding='utf-8').read())


def csec(hw, zb, zt, zc, ridge=0.6, keel=1.0, deck=0.6, low=0.55, yc=0.0):
    """a chine section: ridge, deck edges, the sharp chine (widest, at zc), lower edges, keel"""
    P = [(0, zt + ridge), (-hw * deck, zt), (-hw, zc), (-hw * low, zb), (0, zb - keel), (hw * low, zb), (hw, zc), (hw * deck, zt)]
    return [(y + yc, z) for y, z in P]


def crows(R, yc=0.0): return [(r[0], csec(*r[1:], yc=yc)) for r in R]


def cat(R, x):
    if x <= R[0][0]: return R[0]
    for a, b in zip(R, R[1:]):
        if a[0] <= x <= b[0]:
            u = (x - a[0]) / (b[0] - a[0]); return tuple(a[i] + (b[i] - a[i]) * u for i in range(9))
    return R[-1]


def cflank(R, x, z):
    _, hw, zb, zt, zc, ridge, keel, deck, low = cat(R, x)
    if z >= zc: return hw * deck + (hw - hw * deck) * (zt - z) / max(1e-6, zt - zc)
    return hw + (hw * low - hw) * (zc - z) / max(1e-6, zc - zb)


def ctop(R, x): r = cat(R, x); return r[3] + r[5]          # the ridge line


def cwin(t, M, R, x0, x1, z, yc=0.0, step=1.5, sides=(1, -1)):
    n = int((x1 - x0) / step) + 1; items = []
    for s in sides:
        for k in range(n):
            x = x0 + k * step
            items.append(((0.75, 0.3, 0.38), M @ T(x, yc + s * (cflank(R, x, z) + 0.28), z)))
    multi_box(t, items, 'window')


def cbelt(t, M, R, yc=0.0, sides=(1, -1)):
    """a raised armour strake along the chine"""
    for s in sides:
        loft(t, [(r[0], csec(0.5, r[4] - 0.8, r[4] + 0.8, r[4], 0.0, 0.0, 0.5, 0.5, yc + s * (r[1] + 0.05))) for r in R], M, 'trim', 0.06)


def sponson(t, M, R, x0, x1, s, gun=True):
    zc = cat(R, (x0 + x1) / 2)[4]; rows = []
    for x, k in ((x0, 0.45), (x0 + 2.5, 1.0), (x1 - 2.5, 1.0), (x1, 0.45)):
        rows.append((x, csec(1.5 * k + 0.3, zc - 1.6 * k, zc + 1.4 * k, zc, 0.15, 0.3, 0.65, 0.6, yc=s * (cflank(R, x, zc) + 0.7))))
    loft(t, rows, M, 'hull', 0.1)
    if gun:
        xm = (x0 + x1) / 2
        turret(t, M @ T(xm - 2.2, s * (cflank(R, xm, zc) + 0.7), zc + 1.45) @ Rz(s * 25), 0.72)
        turret(t, M @ T(xm + 2.2, s * (cflank(R, xm, zc) + 0.7), zc + 1.45) @ Rz(s * 25), 0.72)


def engines(t, M, x, hw, zb, zt, zc, nz, L=8.0):
    loft(t, [(x, csec(hw * 0.9, zb * 0.9, zt * 0.9, zc, 0.3, 0.4, .62, .55)), (x + L, csec(hw, zb, zt, zc, 0.5, 0.9, .62, .55))], M, panel=(0.3, 0.15))
    for (y, z, r) in nz: nozzle(t, r, r * 1.22, r * 1.5, M @ T(x, y, z))
    fin(t, [(x - 1.5, zt - 0.5), (x + L + 4, zt), (x + L, zt + 5.5), (x + 0.5, zt + 6.0)], 0.8, 0, 0, M)
    fin(t, [(x - 1.5, zb + 0.5), (x + L + 4, zb), (x + L, zb - 5.0), (x + 0.5, zb - 5.5)], 0.8, 0, 0, M)


def petals(t, M, x0, hwp, open_, n=4, rot0=0.0, L=22.5, R=1.0):
    """a closed pointed muzzle of n armoured petals round the core; each hinges outward at x0"""
    def P(hw, zi, zo): return csec(hw, zi, zo, zi + (zo - zi) * 0.4, (zo - zi) * 0.25, 0.0, 0.45, 0.8)
    U = [(x0, P(hwp, 0.6 * R, 4.2 * R)), (x0 + L * 0.22, P(hwp * 1.05, 3.4 * R, 6.4 * R)), (x0 + L * 0.49, P(hwp * 0.95, 3.5 * R, 6.0 * R)),
         (x0 + L * 0.76, P(hwp * 0.6, 2.2 * R, 4.2 * R)), (x0 + L * 0.93, P(hwp * 0.25, 0.7 * R, 1.9 * R)), (x0 + L, P(0.1, 0.25, 0.7 * R))]
    hz = 0.6 * R
    for k in range(n):
        a = rot0 + 360.0 * k / n
        Mo = M @ Rx(a) @ T(x0, 0, hz) @ Ry(-open_) @ T(-x0, 0, -hz)
        loft(t, U, Mo, 'jawU', 0.12)


def ring_clamps(t, M, x, R0, R1, n=4, rot0=45):
    for k in range(n):
        box(t, (3.2, 1.2, 0.8), M @ T(x, 0, 0) @ Rx(rot0 + 360 * k / n) @ T(0, 0, R1 + 0.1), 'hull', 0.1)
        box(t, (0.8, 0.9, R0 * 0.35), M @ T(x, 0, 0) @ Rx(rot0 + 360 * k / n) @ T(0, 0, R0 - R0 * 0.12), 'hull', 0.06)


def gun_wings(t, M, s, xr, span=22.0):
    plate(t, [(xr + 30, s * 8.2), (xr + 8, s * span), (xr - 2, s * (span + 1.0)), (xr - 3, s * (span * 0.66)), (xr + 2, s * 8.2)], 1.8,
          M @ T(0, 0, -0.6), 'hull', 0.2, taper=0.92)
    plate(t, [(xr + 24, s * 9.5), (xr + 8, s * (span * 0.84)), (xr + 2, s * (span * 0.86)), (xr + 2, s * 9.5)], 0.7, M @ T(0, 0, 0.6), 'hull', 0.1)
    for (x, y) in ((xr + 16, 12.8), (xr + 6, 17.4)):
        barbette(t, M, x, s * y, 0.2, 1.4, 2.6); heavy_turret(t, M @ T(x, s * y, 1.4), 1.0)
    fin(t, [(xr - 2, -0.5), (xr + 6, -0.5), (xr + 3, -7.5), (xr - 1, -8.0)], 0.7, s * (span + 0.4), s * 12, M)


# ---------------------------------------------------------------- L1 LANCE
R1 = [(-50, 6.8, -5.4, 4.6, 0.0, .5, .5, .62, .55), (-38, 8.6, -6.6, 5.8, 0.2, .9, 1.0, .6, .55), (-16, 8.8, -6.8, 6.0, 0.2, 1.0, 1.2, .6, .55),
      (6, 7.8, -6.2, 5.4, 0.1, .9, 1.0, .6, .56), (22, 6.0, -5.0, 4.3, 0.0, .7, .8, .62, .58), (28, 4.8, -4.0, 3.6, 0.0, .4, .5, .64, .6)]
DL1 = [(-47, 3.8, 5.0, 7.8, .2, 0, .32, 1.12), (-40, 5.0, 5.0, 9.0, .3, 0, .3, 1.12), (-24, 4.6, 5.0, 8.6, .3, 0, .3, 1.12), (-17, 2.2, 5.0, 6.8, .1, 0, .35, 1.1)]


def l1(t, M, op, pods=False):
    loft(t, crows(R1), M, sub=2, panel=(0.34, 0.22))
    loft(t, hullrows(DL1), M, sub=1, panel=(0.28, 0.14))
    bridge(t, M, -27, 8.4, 2.7, 4.0)
    for x, R0 in ((11, 6.8), (17.5, 6.2), (24, 5.4)):
        ring(t, R0, R0 + 2.8, 1.5, M @ T(x, 0, 0)); ring_clamps(t, M, x, R0, R0 + 2.8)
    petals(t, M, 27, 2.7, op)
    core(t, M @ T(38, 0, 0), 3.2)
    barbette(t, M, -2, 0, 5.6, 7.0, 3.1); heavy_turret(t, M @ T(-2, 0, 7.0), 1.3)
    barbette(t, M, -11, 0, 6.0, 9.8, 3.1); heavy_turret(t, M @ T(-11, 0, 9.8), 1.3)
    barbette(t, M, -44, 0, 7.4, 9.0, 2.9); heavy_turret(t, M @ T(-44, 0, 9.0) @ Rz(180), 1.2)
    cbelt(t, M, R1)
    for s in (1, -1):
        if pods:
            P = [(-44, 2.2, -2.4, 2.2, 0, .4, .4, .6, .6), (-34, 2.8, -2.8, 2.8, 0, .6, .6, .6, .6), (14, 2.8, -2.8, 2.8, 0, .6, .6, .6, .6), (20, 2.0, -2.2, 2.2, 0, .3, .3, .62, .6)]
            loft(t, crows(P, s * 17.0), M, sub=1, panel=(0.26, 0.14))
            for yy in (-0.9, 0.9): cyl(t, 0.45, 14, M @ T(19, s * 17.0 + yy, 0), 'hull', 12, 0.03); cyl(t, 0.65, 1.2, M @ T(32.5, s * 17.0 + yy, 0), 'hull', 12, 0.04)
            for xa in (-30, -6):
                plate(t, [(xa, s * 7.5), (xa + 7, s * 7.5), (xa + 5, s * 15.0), (xa - 2, s * 15.0)], 1.4, M @ T(0, 0, 0.2), 'hull', 0.12, taper=0.9)
            nozzle(t, 2.0, 2.5, 3.0, M @ T(-44, s * 17.0, 0))
            cwin(t, M, P, -36, 12, 1.2, yc=s * 17.0)
            for x in (-26, 0): turret(t, M @ T(x, s * 17.0, 3.4), 0.7)
            sponson(t, M, R1, -36, -22, s)
        else:
            gun_wings(t, M, s, -44)
        for x in (-30, -20, 2): turret(t, M @ T(x, s * 4.0, -7.6) @ Rx(180), 0.75)
        cwin(t, M, R1, -46, 8, 2.2, sides=(s,)); cwin(t, M, R1, -40, 8, -1.8, sides=(s,), step=1.6)
    engines(t, M, -58, 7.2, -5.8, 4.8, 0.0, [(-3.3, 2.6, 2.1), (3.3, 2.6, 2.1), (-3.3, -3.0, 2.1), (3.3, -3.0, 2.1)])
    greebles(t, (-46, -41, -3, 3), 8.8, 5, 301, M)


def l4(t, M, op): l1(t, M, op, pods=True)


# ---------------------------------------------------------------- L2 DREADNOUGHT
R2 = [(-50, 9.0, -5.0, 4.4, 0.4, .5, .6, .6, .55), (-36, 11.5, -6.4, 5.4, 0.6, .9, 1.4, .6, .52), (-14, 12.0, -6.8, 5.6, 0.6, 1.0, 1.6, .6, .52),
      (6, 10.5, -6.2, 5.2, 0.5, .9, 1.4, .6, .54), (18, 7.5, -5.0, 4.4, 0.3, .7, 1.0, .62, .56), (27, 4.8, -3.8, 3.4, 0.1, .4, .6, .64, .6)]
D2a = [(-36, 5.0, 4.6, 7.0, 0.2, 0, 0.35, 1.1), (-30, 6.4, 4.6, 8.2, 0.3, 0, 0.3, 1.1), (-6, 6.2, 4.6, 8.2, 0.3, 0, 0.3, 1.1),
       (2, 4.0, 4.6, 7.4, 0.2, 0, 0.35, 1.1), (5, 2.0, 4.6, 6.0, 0.1, 0, 0.35, 1.1)]
D2b = [(-33, 3.8, 7.6, 10.2, 0.2, 0, 0.35, 1.15), (-26, 4.8, 7.6, 11.2, 0.3, 0, 0.3, 1.15), (-13, 4.4, 7.6, 11.0, 0.3, 0, 0.3, 1.15),
       (-8, 2.2, 7.6, 9.2, 0.1, 0, 0.35, 1.1)]


def l2(t, M, op):
    loft(t, crows(R2), M, sub=2, panel=(0.36, 0.22))
    loft(t, hullrows(D2a), M, sub=1, panel=(0.3, 0.15))
    loft(t, hullrows(D2b), M, sub=1, panel=(0.28, 0.12))
    bridge(t, M, -16.5, 10.8, 2.9, 4.4)
    ring(t, 6.6, 9.4, 1.6, M @ T(23, 0, 0)); ring_clamps(t, M, 23, 6.6, 9.4)
    petals(t, M, 26, 2.6, op, L=22.0)
    core(t, M @ T(37, 0, 0), 3.0)
    barbette(t, M, 10.5, 0, 4.8, 6.6, 3.1); heavy_turret(t, M @ T(10.5, 0, 6.6), 1.3)
    barbette(t, M, 2.5, 0, 5.0, 9.6, 3.1); heavy_turret(t, M @ T(2.5, 0, 9.6), 1.3)
    barbette(t, M, -41, 0, 4.4, 6.4, 3.0); heavy_turret(t, M @ T(-41, 0, 6.4) @ Rz(180), 1.25)
    cbelt(t, M, R2)
    for s in (1, -1):
        sponson(t, M, R2, -36, -22, s); sponson(t, M, R2, -14, 0, s)
        for x in (-28, -18): turret(t, M @ T(x, s * 8.0, cat(R2, x)[3] + 0.3), 0.75)
        for x in (-26, -6): turret(t, M @ T(x, s * 5.6, -8.0) @ Rx(180), 0.8)
        cwin(t, M, R2, -44, 14, 3.0, sides=(s,)); cwin(t, M, R2, -44, 8, -2.6, sides=(s,), step=1.6)
        winrow(t, M, D2a, -30, -4, 6.2, sides=(s,), step=1.4)
    fin(t, [(-38, -8.5), (-12, -9.5), (-18, -15.0), (-34, -14.5)], 1.0, 0, 0, M)
    engines(t, M, -58, 9.4, -5.4, 4.6, 0.4, [(0, -0.4, 2.7), (-6.4, -0.4, 2.2), (6.4, -0.4, 2.2)])
    greebles(t, (-35, -30, -4.5, 4.5), 8.2, 6, 201, M)


# ---------------------------------------------------------------- L3 ARROW
R3 = [(-50, 12.5, -4.8, 4.0, 0.0, .6, .8, .55, .5), (-34, 13.5, -5.8, 4.8, 0.2, 1.0, 1.6, .55, .5), (-12, 11.0, -5.6, 4.8, 0.2, 1.0, 1.6, .56, .52),
      (8, 8.0, -4.8, 4.2, 0.1, .8, 1.2, .58, .55), (20, 5.6, -3.8, 3.4, 0.0, .6, .8, .6, .58), (26, 4.2, -3.0, 2.8, 0.0, .3, .5, .62, .6)]


def l3(t, M, op):
    loft(t, crows(R3), M, sub=2, panel=(0.36, 0.22))
    fin(t, [(-44, 4.0), (-16, 5.0), (-22, 12.5), (-38, 13.5)], 3.0, 0, 0, M)
    bridge(t, M, -19, 10.6, 2.4, 3.8)
    ring(t, 8.4, 11.2, 2.0, M @ T(17, 0, 0)); ring_clamps(t, M, 17, 8.4, 11.2)
    for a in (40, 140, 220, 320):
        plate(t, [(-1.2, 4.0), (1.2, 4.0), (0.8, 8.6), (-0.8, 8.6)], 0.8, M @ T(17, 0, 0) @ Rx(a) @ Rx(-90), 'hull', 0.08)
    prow_jaws(t, M, 24, 51, 4.4, 5.0, 2.3, op, 34)
    core(t, M @ T(34, 0, 0), 2.2)
    barbette(t, M, 4, 0, 4.4, 5.8, 3.0); heavy_turret(t, M @ T(4, 0, 5.8), 1.25)
    barbette(t, M, -6, 0, 4.6, 8.4, 3.0); heavy_turret(t, M @ T(-6, 0, 8.4), 1.25)
    cbelt(t, M, R3)
    for s in (1, -1):
        plate(t, [(-48, s * 12.6), (-22, s * 12.0), (-32, s * 20.5), (-46, s * 21.5)], 1.2, M @ T(0, 0, 0.2), 'hull', 0.12, taper=0.9)
        for x in (-38, -26): barbette(t, M, x, s * 7.6, 4.2, 5.4, 2.7); heavy_turret(t, M @ T(x, s * 7.6, 5.4), 1.05)
        turret(t, M @ T(-40, s * 17.0, 1.0), 0.8)
        for x in (-30, -12): turret(t, M @ T(x, s * 6.0, -7.2) @ Rx(180), 0.8)
        cwin(t, M, R3, -46, 14, 2.4, sides=(s,)); cwin(t, M, R3, -44, 10, -1.8, sides=(s,), step=1.6)
    engines(t, M, -58, 12.0, -5.0, 4.2, 0.0, [(-2.9, 0, 2.3), (2.9, 0, 2.3), (-8.6, 0, 2.0), (8.6, 0, 2.0)])
    greebles(t, (-48, -42, -6, 6), 4.6, 8, 401, M)


if os.environ.get('WAR_NORENDER') != '1':
    render_takes([('L1', l1), ('L2', l2), ('L3', l3), ('L4', l4)], 150)
