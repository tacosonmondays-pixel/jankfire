# THE BIG HOUSE's furniture (3 Dec 2026, hunt-mode; plan step 4). hunt_house2_layout.py calls furnish(L) once its walls,
# floors and stairs are built: every room gets its pieces by a small spec (what stands against which wall, what stands in
# the middle), and an auto-placer finds each one a spot that keeps the owner's rules:
#   * against a wall: its back 0.15 off it, facing into the room (a seat faces what it's for: the sofa the TV, a chair
#     its table or desk); in the middle: clear all round
#   * on its own floor (every corner), never into a wall, a stair, another piece, a door's approach or swing, nor in
#     front of a window when it stands over the sill, nor on a spawn or an architectural hide spot
#   * the vehicles session's hollow hide pieces (hunt_house_hide, HuntHideData) bring their hide spots with them: each
#     spot's inside box, peek and doors turned with the piece into HIDES (pose "auto": HuntHide picks stand or lie)
# Nothing is scaled: every piece at its own size (the owner: "smaller" never means squashed).
import math
from maplayout import SOLID, box
import hunt_decoys as DC
from hunt_house_kinds import KINDS as _K0
from hunt_house_kinds2 import KINDS2, WORKTOP
from hunt_house_props3_data import KINDS3
import hunt_house_hide_data as HD

KINDS = dict(_K0); KINDS.update(KINDS2); KINDS.update(KINDS3)
for _k, _h in HD.HIDE.items():
    if _k == 'tubCurtain': continue                # (the tub's curtain rides on props3's bathtub)
    KINDS[_k] = (tuple(_h['size']), [tuple(b) for b in _h['hit']] if _h.get('hit') else None)
KINDS.setdefault('dressForm', ((2.0, 6.0, 2.0), [(-0.6, 0, -0.6, 0.6, 6.0, 0.6)]))

FURN = []          # (kind, x, y, z, turn): what the kit draws
PIECES = []        # (kind, x, y, z, turn): the hide pieces (HuntBuild hangs their parts from HuntHideData)
FEET = []          # (x0, z0, x1, z1, y0, y1, kind): placed footprints (rugs excluded)
MISSES = []        # (room, kind, why): what found no spot
import hunt_house_props3_data as P3D
P3_HIDE = {'fridge': P3D.FRIDGE['inside'], 'freezer': P3D.FREEZER['inside'], 'toychest': P3D.TOYCHEST['inside'], 'stove': P3D.OVEN['cavity']}
_dr = P3D.LAUNDRY['drum']; _hh = _dr['radius'] * 0.7
P3_HIDE['dryer'] = (_dr['centre'][0] - _hh, _dr['centre'][1] - _hh, _dr['z0'], _dr['centre'][0] + _hh, _dr['centre'][1] + _hh, _dr['z1'])
WALLMOUNT = {'tvwall'}
SEATS = {'sofa3', 'sofa2', 'armchair', 'chair', 'officechair', 'beanbag', 'sectional', 'stool', 'bench'}
FLAT = {'rug', 'rugsmall'}

def rq(x, z, turn):
    for _ in range(turn % 4): x, z = z, -x
    return x, z

def foot(kind, cx, cz, turn):
    sx, sy, sz = KINDS[kind][0]
    hb = KINDS[kind][1]
    if hb: sy = max(sy, max(b[4] for b in hb))     # (its tallest part: a bed's headboard, not its mattress)
    if turn % 2: sx, sz = sz, sx
    return (cx - sx / 2, cz - sz / 2, cx + sx / 2, cz + sz / 2, sy)

def _hit(r, b, y, h):
    return b[0] < r[2] and b[3] > r[0] and b[2] < r[3] and b[5] > r[1] and b[1] < y + h and b[4] > y + 0.06

class Placer:
    def __init__(self, L):
        self.L = L
        # (a door's swing only where a leaf hangs: arches and open ones have only their approach, from OPENS)
        self.dz = DC._door_zones([d for d in L.DOORS if d.get('leaf', True)]) + DC._open_zones(L.OPENS)
        wins = []
        for w in L.WINDOWS:
            wr = L._win_rect(w)
            if wr: wins.append((wr[0], wr[1], wr[2], wr[3], wr[4], w[3], w[4], w[7]))
        self.wins = wins
        self.avoid = [(x, y, z, 2.2) for (x, y, z, *_r) in L.SPAWNS]
        for h in L.HIDES: self.avoid.append(((h[1] + h[4]) / 2, h[2], (h[3] + h[6]) / 2, max(h[4] - h[1], h[6] - h[3]) / 2 + 0.5))
        for (x, y, z) in L.ROUND_HIDERS: self.avoid.append((x, y, z, 2.2))
        for st in L.STAIRLIST:
            for (z, y) in ((st['zb'], st['yb']), (st['zt'], st['yt'])):
                self.avoid.append(((st['x0'] + st['x1']) / 2, y, z, 4.5))

    def ok(self, room, kind, cx, cz, turn, y, gap=0.5, over_window=False):
        x0, z0, x1, z1, h = foot(kind, cx, cz, turn)
        r = (x0, z0, x1, z1)
        R = room['r']
        if x0 < R[0] - 0.01 or x1 > R[2] + 0.01 or z0 < R[1] - 0.01 or z1 > R[3] + 0.01: return 'out of the room'
        if kind in FLAT: return None
        if any(_hit(r, b, y, h) for b in SOLID if b[6] not in DC.FLOORISH and b[6] != 'invis'): return 'a solid'
        if any(f[0] < x1 + gap and f[2] > x0 - gap and f[1] < z1 + gap and f[3] > z0 - gap and f[4] < y + h and f[5] > y + 0.05 for f in FEET): return 'furniture'
        if any(abs(z[4] - y) < 1 and DC._overlap2(r, z) for z in self.dz): return 'a doorway'
        for (ax, c0, c1, a0, a1, wy0, wy1, meant) in self.wins:
            # (a piece up to 0.15 over the sill stands under the window, not in front of it: a bed's top at 3.55 by a 3.5 sill)
            # (this storey's windows only: the floor below's sill is under this floor)
            if not (y - 0.5 <= wy0 <= y + 12) or y + h <= wy0 + 0.15 or (meant and meant == kind) or over_window: continue
            if ax == 'x': zone = (a0 - 0.3, c0 - 2.5, a1 + 0.3, c1 + 2.5)
            else: zone = (c0 - 2.5, a0 - 0.3, c1 + 2.5, a1 + 0.3)
            if DC._overlap2(r, zone): return 'a window'
        if any(abs(p[1] - y) < 3 and DC._overlap2(r, (p[0] - p[3], p[2] - p[3], p[0] + p[3], p[2] + p[3])) for p in self.avoid): return 'a spawn or hide'
        if kind not in WALLMOUNT and not DC._floor_ok(SOLID, r, y): return 'no floor'
        return None

    def mark(self):
        return (len(FURN), len(FEET), len(SOLID), len(PIECES), len(self.L.HIDES))
    def undo(self, m):
        del FURN[m[0]:]; del FEET[m[1]:]; del SOLID[m[2]:]; del PIECES[m[3]:]; del self.L.HIDES[m[4]:]

    def put(self, room, kind, cx, cz, turn, y, solid=True):
        x0, z0, x1, z1, h = foot(kind, cx, cz, turn)
        FURN.append((kind, round(cx, 3), y, round(cz, 3), turn))
        if kind not in FLAT: FEET.append((x0, z0, x1, z1, y, y + h, kind))
        hb = KINDS[kind][1]
        if solid and hb:
            for (a0, b0, c0, a1, b1, c1) in hb:
                p, q = rq(a0, c0, turn), rq(a1, c1, turn)
                box(cx + min(p[0], q[0]), y + b0, cz + min(p[1], q[1]), cx + max(p[0], q[0]), y + b1, cz + max(p[1], q[1]), 'furn_' + kind)
        if kind in HD.HIDE or kind == 'bathtub':
            PIECES.append((kind, round(cx, 3), y, round(cz, 3), turn))
            self.hides(kind, cx, y, cz, turn, room)
        elif kind in P3_HIDE:
            # (props3's hollow pieces: HuntBuild.pieces3 makes their spots in Studio; here for the gates)
            b = P3_HIDE[kind]
            p, q = rq(b[0], b[2], turn), rq(b[3], b[5], turn)
            fx, fz = rq(0, 1, turn)
            self.L.HIDES.append(('%s_%s' % (room['id'], kind), cx + min(p[0], q[0]), y + b[1], cz + min(p[1], q[1]),
                                 cx + max(p[0], q[0]), y + b[4], cz + max(p[1], q[1]), None, 'auto', 1.0, fx, fz, kind))
        return (cx, cz, turn)

    def hides(self, kind, cx, y, cz, turn, room):
        h = HD.HIDE.get('tubCurtain' if kind == 'bathtub' else kind)
        if not h: return
        for i, sp in enumerate(h.get('spots', [])):
            b = sp['inside']
            p, q = rq(b[0], b[2], turn), rq(b[3], b[5], turn)
            fx, fz = rq(0, 1, turn)
            self.L.HIDES.append(('%s_%s_%d' % (room['id'], kind, i + 1), cx + min(p[0], q[0]), y + b[1], cz + min(p[1], q[1]),
                                 cx + max(p[0], q[0]), y + b[4], cz + max(p[1], q[1]), None, 'auto', sp.get('scale', 1.0), fx, fz, kind))

    def fy(self, room):
        return self.L.PATIO if room['id'] == 'garage' else self.L.LVY[room['lv']]

    def wall(self, room, kind, sides=('n', 's', 'w', 'e'), at=None, step=1.0, y=None, over_window=False, back=0.15):
        """against a wall, back to it (back studs off it), facing in; at: the preferred spot along the wall (0..1)"""
        y = self.fy(room) if y is None else y
        x0, z0, x1, z1 = room['r']
        sx, sy, sz = KINDS[kind][0]
        best = None
        for side in sides:
            turn = {'s': 0, 'n': 2, 'w': 1, 'e': 3}[side]
            d = sz / 2 + back
            a0, a1 = (x0, x1) if side in ('s', 'n') else (z0, z1)
            n = int((a1 - a0) / step)
            pref = (a0 + a1) / 2 if at is None else a0 + (a1 - a0) * at
            cands = sorted((a0 + sx / 2 + 0.3 + i * step for i in range(n + 1) if a0 + sx / 2 + 0.3 + i * step <= a1 - sx / 2 - 0.3), key=lambda a: abs(a - pref))
            for a in cands:
                if side == 's': cx, cz = a, z0 + d
                elif side == 'n': cx, cz = a, z1 - d
                elif side == 'w': cx, cz = x0 + d, a
                else: cx, cz = x1 - d, a
                why = self.ok(room, kind, cx, cz, turn, y, over_window=over_window)
                if why is None:
                    return self.put(room, kind, cx, cz, turn, y)
                best = why
        MISSES.append((room['id'], kind, best or 'no wall long enough'))
        return None

    def centre(self, room, kind, turn=0, dx=0.0, dz=0.0, y=None):
        y = self.fy(room) if y is None else y
        x0, z0, x1, z1 = room['r']
        cx, cz = (x0 + x1) / 2 + dx, (z0 + z1) / 2 + dz
        for (ox, oz) in ((0, 0), (2, 0), (-2, 0), (0, 2), (0, -2), (4, 0), (-4, 0), (0, 4), (0, -4), (4, 4), (-4, -4), (4, -4), (-4, 4)):
            why = self.ok(room, kind, cx + ox, cz + oz, turn, y)
            if why is None: return self.put(room, kind, cx + ox, cz + oz, turn, y)
        MISSES.append((room['id'], kind, 'no clear middle'))
        return None

    def facing(self, room, kind, target, gap, turn_to, y=None):
        """a seat in front of a placed piece (target = (cx, cz, turn)), gap studs off its front, turned to face it"""
        y = self.fy(room) if y is None else y
        tx, tz, tt = target
        fx, fz = rq(0, 1, tt)
        tsz = KINDS[turn_to][0][2]
        ssz = KINDS[kind][0][2]
        d = tsz / 2 + gap + ssz / 2
        cx, cz = tx + fx * d, tz + fz * d
        turn = (tt + 2) % 4
        why = self.ok(room, kind, cx, cz, turn, y)
        if why is None: return self.put(room, kind, cx, cz, turn, y)
        MISSES.append((room['id'], kind, 'in front of its ' + turn_to + ': ' + why))
        return None

    def near(self, room, kind, cx, cz, turn, radius=10.0, step=1.0, gap=0.5, quiet=False):
        """(4 Dec) the clear spot nearest (cx, cz), searched outward in rings; for rooms whose walls are mostly doors"""
        y = self.fy(room)
        k = int(radius / step)
        cands = sorted(((i * step, j * step) for i in range(-k, k + 1) for j in range(-k, k + 1)), key=lambda o: o[0] * o[0] + o[1] * o[1])
        for (ox, oz) in cands:
            if self.ok(room, kind, cx + ox, cz + oz, turn, y, gap=gap) is None:
                return self.put(room, kind, cx + ox, cz + oz, turn, y)
        if not quiet: MISSES.append((room['id'], kind, 'nothing clear near (%.0f, %.0f)' % (cx, cz)))
        return None

    def opposite(self, room, kind, target, y_off=0.0):
        """a piece on the wall opposite a placed one, centred on it, facing it (a TV for a sofa)"""
        y = self.fy(room)
        tx, tz, tt = target
        x0, z0, x1, z1 = room['r']
        sz = KINDS[kind][0][2]
        side = {0: 'n', 2: 's', 1: 'e', 3: 'w'}[tt % 4]
        turn = {'s': 0, 'n': 2, 'w': 1, 'e': 3}[side]
        if side in ('n', 's'): cx, cz = tx, (z1 - sz / 2 - 0.15 if side == 'n' else z0 + sz / 2 + 0.15)
        else: cx, cz = (x1 - sz / 2 - 0.15 if side == 'e' else x0 + sz / 2 + 0.15), tz
        why = self.ok(room, kind, cx, cz, turn, y + y_off)
        if why is None: return self.put(room, kind, cx, cz, turn, y + y_off)
        MISSES.append((room['id'], kind, 'opposite: ' + why))
        return None

# ------------------------------------------------------------------ the rooms
def furnish(L):
    P = Placer(L)
    R = {r['id']: r for r in L.ROOMS}
    def lounge(rid, sofa='sofa3', tv=True, extra=(), coffee=True):
        done = False
        for side in ('s', 'n', 'w', 'e'):
            m = P.mark(); nm = len(MISSES)
            s = P.wall(R[rid], sofa, sides=(side,), at=0.5)
            if not s: del MISSES[nm:]; continue
            if not tv: done = True; break
            c = P.opposite(R[rid], 'console', s)
            t = c and P.opposite(R[rid], 'tvwall', s, y_off=2.8)
            if c and t:
                del MISSES[nm:]
                if coffee: P.facing(R[rid], 'coffee', s, 1.6, sofa)
                done = True; break
            P.undo(m); del MISSES[nm:]
        if not done: MISSES.append((rid, sofa + ' + TV', 'no wall pair'))
        for k in extra: P.wall(R[rid], k)
    def bedroom(rid, bed, extra=()):
        b = P.wall(R[rid], bed, sides=('w', 'e', 'n', 's'), at=0.5)
        if b:
            bx, bz, bt = b
            sx = KINDS[bed][0][0]
            rx, rz = rq(1, 0, bt)
            for s_ in (-1, 1):
                ns = KINDS['nightstand'][0]
                cx, cz = bx + rx * s_ * (sx / 2 + ns[0] / 2 + 0.4), bz + rz * s_ * (sx / 2 + ns[0] / 2 + 0.4)
                bk, bk2 = rq(0, -1, bt)
                cx += bk * (KINDS[bed][0][2] / 2 - ns[2] / 2 - 0.15); cz += bk2 * (KINDS[bed][0][2] / 2 - ns[2] / 2 - 0.15)
                if P.ok(R[rid], 'nightstand', cx, cz, bt, L.LVY[R[rid]['lv']], gap=0.0) is None: P.put(R[rid], 'nightstand', cx, cz, bt, L.LVY[R[rid]['lv']])   # (4 Dec, critic: gap 0, they sit by the bed)
        for k in extra: P.wall(R[rid], k)
    def desk(rid):
        # (a desk where its chair fits in front of it: each wall in turn)
        for side in ('n', 's', 'w', 'e'):
            m = P.mark(); nm = len(MISSES)
            d = P.wall(R[rid], 'desk', sides=(side,))
            if d and P.facing(R[rid], 'officechair', d, 0.6, 'desk'):
                del MISSES[nm:]; return
            P.undo(m); del MISSES[nm:]
        MISSES.append((rid, 'desk + chair', 'no wall'))
    # ---- the ground floor
    lounge('living', 'sofa3', extra=('bookcase', 'bookcase', 'armchair', 'plant', 'lamp', 'sideboard'))
    P.wall(R['living'], 'trunk'); P.wall(R['living'], 'windowBench', over_window=True)
    lounge('family', 'sectional', extra=('bookcase', 'beanbag', 'beanbag', 'toychest', 'wickerChest', 'plant', 'lamp'))
    t = P.centre(R['dining'], 'diningtable', turn=1)
    if t:
        tx, tz, _ = t
        for dz_ in (-4.5, 0, 4.5):
            for s_ in (-1, 1):
                cx = tx + s_ * (KINDS['diningtable'][0][2] / 2 + 1.6)
                if P.ok(R['dining'], 'chair', cx, tz + dz_, 1 if s_ < 0 else 3, 0.0, gap=0.0) is None: P.put(R['dining'], 'chair', cx, tz + dz_, 1 if s_ < 0 else 3, 0.0)   # (4 Dec, critic: "no chairs": the gap rule refused every one)
    P.wall(R['dining'], 'sideboard'); P.wall(R['dining'], 'plant'); P.wall(R['dining'], 'wardrobeHide', sides=('e',))
    P.centre(R['dining'], 'rug', turn=1)
    desk('study')
    for _ in range(7): P.wall(R['study'], 'bookcase', step=0.5)    # (4 Dec, critic: "only two small bookcases for a library")
    P.wall(R['study'], 'armchair'); P.wall(R['study'], 'armchair'); P.wall(R['study'], 'lamp'); P.centre(R['study'], 'rug')
    P.wall(R['study'], 'windowBench', over_window=True)
    # the kitchen: base units along the north wall, the fridge, the stove, the sink, an island with stools
    k = R['kitchen']
    P.wall(k, 'fridge', sides=('e',)); P.wall(k, 'stove', sides=('e',))
    for kd in ('baseSink', 'baseRun', 'baseRun', 'baseCorner', 'dishwasher', 'counter', 'counter'): P.wall(k, kd, sides=('e', 'w', 'n', 's'))
    i = P.centre(k, 'island', turn=0)
    if i:
        ix, iz, _ = i
        for dx_ in (-5, 0, 5):
            cz = iz + KINDS['island'][0][2] / 2 + 1.5
            if P.ok(k, 'stool', ix + dx_, cz, 2, 0.0) is None: P.put(k, 'stool', ix + dx_, cz, 2, 0.0)
    P.wall(k, 'freezer', sides=('w', 'n'))
    n = R['nook']
    t2 = P.centre(n, 'nooktable', turn=0)     # (4 Dec, critic: the long dining table was too big for a nook, and chairless)
    if t2:
        tx, tz, _ = t2
        nt = KINDS['nooktable'][0]
        for (ox, oz, tn) in ((0, -1, 0), (0, 1, 2), (-1, 0, 1), (1, 0, 3)):
            cx, cz = tx + ox * (nt[0] / 2 + 1.5), tz + oz * (nt[2] / 2 + 1.5)
            if P.ok(n, 'chair', cx, cz, tn, 0.0, gap=0.0) is None: P.put(n, 'chair', cx, cz, tn, 0.0)
    P.wall(n, 'plant'); P.wall(n, 'wickerChest')
    P.wall(R['gardenroom'], 'wickerChest')
    # (4 Dec, critic: "no plants in a garden room") plants in its corners and between its four openings, a small table
    gr = R['gardenroom']; gx0, gz0, gx1, gz1 = gr['r']
    for (cx, cz) in ((gx1 - 2, gz0 + 2), (gx1 - 2, gz1 - 2), (gx0 + 2, gz1 - 2), (gx1 - 2, (gz0 + gz1) / 2), ((gx0 + gx1) / 2, gz0 + 2), (gx0 + 6, gz0 + 2)):
        P.near(gr, 'plant', cx, cz, 0, radius=6.0, quiet=True)
    gt = P.near(gr, 'patiotable', (gx0 + gx1) / 2, (gz0 + gz1) / 2, 0, radius=10.0)
    if gt:
        for (ox, tn) in ((-1, 1), (1, 3)):
            P.near(gr, 'patiochair', gt[0] + ox * 4.5, gt[1], tn, radius=1.5, gap=0.0, quiet=True)
    P.wall(R['sunroom'], 'wickerChest'); P.wall(R['sunroom'], 'armchair'); P.wall(R['sunroom'], 'plant')
    # (4 Dec, critic: the machines faced each other mid-room: both on one wall, side by side)
    for side in ('n', 's', 'w', 'e'):
        m_ = P.mark(); nm_ = len(MISSES)
        if P.wall(R['laundry'], 'washer', sides=(side,), at=0.35) and P.wall(R['laundry'], 'dryer', sides=(side,), at=0.65):
            del MISSES[nm_:]; break
        P.undo(m_); del MISSES[nm_:]
    P.wall(R['laundry'], 'hamper'); P.wall(R['laundry'], 'tallcab'); P.wall(R['laundry'], 'shelving')
    P.wall(R['wc'], 'toilet', sides=('w',)); P.wall(R['wc'], 'basin', step=0.5); P.wall(R['wc'], 'vanity', step=0.5); P.wall(R['wc'], 'hamper')
    P.wall(R['backhall'], 'bench'); P.wall(R['backhall'], 'storageCrate'); P.wall(R['backhall'], 'plant')
    P.wall(R['backhall'], 'coatrack'); P.wall(R['backhall'], 'shoeisland'); P.wall(R['backhall'], 'tallcab'); P.wall(R['backhall'], 'bins')   # (4 Dec, critic: "completely empty")
    P.wall(R['hall'], 'plant'); P.wall(R['hall'], 'bench'); P.wall(R['hall'], 'plant')
    P.wall(R['foyer'], 'plant')
    g = R['garage']
    P.centre(g, 'car', turn=2, dx=-10)
    P.wall(g, 'workbench'); P.wall(g, 'shelving'); P.wall(g, 'freezer'); P.wall(g, 'boxStacks')
    # ---- the upper floor
    bedroom('mainbed', 'bedking', extra=('dresserHide', 'armchair', 'plant', 'lamp'))
    P.wall(R['walkin'], 'wardrobeHide'); P.wall(R['walkin'], 'hamper')
    P.wall(R['ensuite'], 'bathtub', sides=('n', 's')); P.wall(R['ensuite'], 'toilet'); P.wall(R['ensuite'], 'vanity')
    bedroom('teen', 'beddouble', extra=('wardrobeHide', 'lamp')); desk('teen')
    P.wall(R['teen'], 'beanbag'); P.wall(R['teen'], 'beanbag'); P.wall(R['teen'], 'guitarstand'); P.centre(R['teen'], 'rugsmall')
    bedroom('guest', 'beddouble', extra=('wardrobeHide', 'dresserHide', 'armchair', 'plant'))
    bedroom('kids', 'bunk', extra=('wardrobeHide', 'beanbag', 'lamp')); P.wall(R['kids'], 'toychest'); P.wall(R['kids'], 'trunk')
    P.centre(R['game'], 'pooltable', turn=1); P.wall(R['game'], 'arcadeHide'); P.wall(R['game'], 'arcadeHide'); P.wall(R['game'], 'beanbag'); P.wall(R['game'], 'beanbag')
    P.wall(R['bath'], 'bathtub', sides=('w', 'e')); P.wall(R['bath'], 'vanity'); P.wall(R['bath'], 'toilet'); P.wall(R['bath'], 'hamper')
    P.wall(R['linen'], 'linenTower'); P.wall(R['linen'], 'shelving')
    desk('office'); P.wall(R['office'], 'filing'); P.wall(R['office'], 'bookcase'); P.wall(R['office'], 'plant'); P.wall(R['office'], 'baseRun')
    # (4 Dec, critic: "no piano, guitars or stands")
    P.wall(R['music'], 'piano', step=0.5); P.wall(R['music'], 'drumkit', step=0.5); P.wall(R['music'], 'guitarstand'); P.wall(R['music'], 'guitarstand')
    P.wall(R['music'], 'armchair'); P.wall(R['music'], 'bookcase'); P.wall(R['music'], 'trunk'); P.centre(R['music'], 'rug')
    lounge('cinema', 'sectional', extra=('beanbag', 'beanbag', 'baseBar', 'plant'), coffee=False)
    # (4 Dec, critic: one sofa in a huge room 32 studs from its screen: a second, nearer row facing the same way)
    cs = [f for f in FURN if f[0] == 'sectional' and R['cinema']['r'][0] <= f[1] <= R['cinema']['r'][2] and R['cinema']['r'][1] <= f[3] <= R['cinema']['r'][3]]
    if cs:
        _, sx_, _, sz_, st_ = cs[-1]
        fx_, fz_ = rq(0, 1, st_)
        P.near(R['cinema'], 'sofa3', sx_ + fx_ * 21, sz_ + fz_ * 21, st_, radius=4.0)   # (past the round spawn at 50, -20)
    P.centre(R['cinema'], 'rug')
    P.wall(R['uhall'], 'windowBench', sides=('e',), over_window=True); P.wall(R['uhall'], 'sideboard'); P.wall(R['uhall'], 'plant')
    P.wall(R['landing'], 'plant')
    # ---- the attic and the basement
    a = R['attic']
    for kd in ('atticWardrobe', 'trunk', 'trunk', 'boxStacks', 'boxStacks', 'dressForm', 'storageCrate'): P.wall(a, kd, sides=('n', 's'))
    lounge('rec', 'sofa3', extra=('baseBar', 'baseBar', 'pooltable', 'arcadeHide', 'beanbag'))
    for kd in ('shelving', 'shelving', 'shelving', 'boxStacks', 'boxStacks', 'boxStacks', 'storageCrate', 'storageCrate', 'storageCrate', 'trunk', 'trunk', 'atticWardrobe'): P.wall(R['storage'], kd, step=0.5)
    # (the vehicles session: the furnace's gap spot is on its +x side, 2.4+ from a wall; the boiler's behind it, 2.3 off)
    fr = R['furnace']; fx0, fz0, fx1, fz1 = fr['r']
    if P.ok(fr, 'furnace', fx1 - 2.5 - 2.0, fz0 + 0.15 + 1.5, 0, L.B0) is None: P.put(fr, 'furnace', fx1 - 2.5 - 2.0, fz0 + 0.15 + 1.5, 0, L.B0)
    else: MISSES.append(('furnace', 'furnace', 'its corner'))
    P.wall(fr, 'boiler', sides=('s', 'w'), at=0.2, back=2.3)
    P.wall(R['chute'], 'hamper'); P.wall(R['chute'], 'hamper'); P.wall(R['chute'], 'storageCrate'); P.wall(R['chute'], 'shelving'); P.wall(R['chute'], 'washer'); P.wall(R['chute'], 'bins')
    for kd in ('winerack', 'winerack', 'winerack', 'storageCrate', 'winerack', 'barrel', 'barrel', 'barrel'): P.wall(R['wine'], kd, step=0.5)   # (4 Dec, critic: racks and barrels; the crate is its hide)
    for kd in ('pantry', 'pantry', 'tallcab', 'freezer', 'shelving', 'storageCrate'): P.wall(R['bstore'], kd, step=0.5)   # (4 Dec, critic: it copied the wine cellar)
    for kd in ('workbench', 'workbench', 'shelving', 'storageCrate', 'boxStacks'): P.wall(R['workshop'], kd)
    for kd in ('treadmill', 'treadmill', 'weightbench', 'wardrobeHide', 'dumbbellrack', 'dumbbellrack', 'plant'): P.wall(R['gym'], kd, step=0.5)   # (4 Dec, critic: "no gym equipment"; the tall locker is its hide)
    P.centre(R['gym'], 'gymmat'); P.centre(R['gym'], 'gymmat', dz=5.0)
    P.wall(R['bsouth'], 'boiler', back=2.3); P.wall(R['bsouth'], 'storageCrate')
    return P
