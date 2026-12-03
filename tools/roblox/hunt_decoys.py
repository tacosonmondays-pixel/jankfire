# HOUSE HUNT's decoys (3 Dec 2026, hunt-mode). The owner: "Make sure those props can be found on the map so it's not so
# obvious because I'm sure people can memorize maps!" Every prop the PROP GUN can turn a hider into (hpg_box, hpg_plant,
# hpg_bin, hpg_stool, hpg_basket, hpg_floorlamp: the vehicles session's hunt_propgun) also stands round the house as real
# decor, the same model at the same size; and which copies stand where changes every round (server/HuntDecoys picks a
# random part of each prop's pool of spots), so a hunter can't learn "there's never a box there".
#
# A layout calls spots(...) for its pool: each spot stands on its room's floor with its back to a wall (facing into the
# room, the same rule a disguise snaps to), clear of every solid and piece of furniture, out of every door's approach and
# swing, under every window's sill, away from spawns and hide spots, and clear of every other spot (so ANY subset a round
# picks is valid). check(...) is the gate; seeds(...) draws rounds' subsets with several seeds and checks them too.
import math, random

# the disguises: (model, width x, depth z, height): their real sizes (the vehicles session's sheet)
PROPS = {
    'box': ('hpg_box', 3.5, 3.5, 3.0),
    'plant': ('hpg_plant', 3.6, 3.6, 5.9),
    'bin': ('hpg_bin', 2.3, 2.6, 3.6),
    'stool': ('hpg_stool', 1.9, 1.9, 3.4),
    'basket': ('hpg_basket', 3.2, 2.4, 1.8),
    'lamp': ('hpg_floorlamp', 2.5, 2.5, 6.5),
}
WALLISH = ('plaster', 'brick', 'siding', 'block', 'boards', 'tile', 'glass', 'stair', 'rail', 'counter')
FLOORISH = ('slab', 'floor', 'garagefloor', 'pavers', 'concrete', 'grass', 'lawn', 'porch', 'balcony', 'stone')
GAP = 0.6           # between two spots' footprints
BACK = 0.15         # a spot's back from its wall

def _foot(kind, x, z, turn):
    _, w, d, h = PROPS[kind]
    if turn % 2: w, d = d, w
    return (x - w / 2, z - d / 2, x + w / 2, z + d / 2, h)

def _hits(r, b, y, h):
    return b[0] < r[2] and b[3] > r[0] and b[2] < r[3] and b[5] > r[1] and b[1] < y + h and b[4] > y + 0.06

def _floor_ok(solid, r, y):
    """every corner and the middle over a floor whose top is y"""
    pts = [(r[0] + 0.15, r[1] + 0.15), (r[2] - 0.15, r[1] + 0.15), (r[0] + 0.15, r[3] - 0.15), (r[2] - 0.15, r[3] - 0.15), ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)]
    for (x, z) in pts:
        if not any(b[0] <= x <= b[3] and b[2] <= z <= b[5] and abs(b[4] - y) <= 0.06 for b in solid): return False
    return True

def _door_zones(doors):
    """each door's no-go: its opening 5 deep either side, and its leaf's swing (a square of the leaf's width round the
    hinge, both sides)"""
    out = []
    for d in doors:
        a0, a1, line, y = d['a0'], d['a1'], d['line'], d['y0']
        w = a1 - a0
        if d['axis'] == 'x': out.append((a0 - 0.8, line - 5.0, a1 + 0.8, line + 5.0, y))
        else: out.append((line - 5.0, a0 - 0.8, line + 5.0, a1 + 0.8, y))
        hx = a0 if d.get('hinge', 'a0') == 'a0' else a1
        if d['axis'] == 'x': out.append((hx - w, line - w, hx + w, line + w, y))
        else: out.append((line - w, hx - w, line + w, hx + w, y))
    return out

def _win_zones(windows):
    """(x0, z0, x1, z1, sill y) in front of each window, 2.5 deep either side of its glass"""
    out = []
    for (ax, c0, c1, a0, a1, y0, y1) in windows:
        if ax == 'x': out.append((a0 - 0.3, c0 - 2.5, a1 + 0.3, c1 + 2.5, y0))
        else: out.append((c0 - 2.5, a0 - 0.3, c1 + 2.5, a1 + 0.3, y0))
    return out

DOORISH = ('door', 'arch', 'open', 'front', 'back', 'slide', 'balc', 'rollup', 'gate', 'hatch')
def _open_zones(opens):
    """every door-ish opening (arches and open ones too, which have no leaf): 5 deep either side"""
    out = []
    for (x0, y0, z0, x1, y1, z1, kind) in opens:
        if kind not in DOORISH: continue
        if (x1 - x0) >= (z1 - z0): out.append((x0 - 0.8, (z0 + z1) / 2 - 5.0, x1 + 0.8, (z0 + z1) / 2 + 5.0, y0))
        else: out.append(((x0 + x1) / 2 - 5.0, z0 - 0.8, (x0 + x1) / 2 + 5.0, z1 + 0.8, y0))
    return out

def _wall_behind(solid, x, y, z, fr, turn):
    bx, bz = {0: (0, -1), 1: (-1, 0), 2: (0, 1), 3: (1, 0)}[turn % 4]
    px, pz = x + bx * ((fr[2] - fr[0]) / 2 + 0.4), z + bz * ((fr[3] - fr[1]) / 2 + 0.4)
    return any(b[0] <= px <= b[3] and b[2] <= pz <= b[5] and b[1] < y + 2 and b[4] > y + 1 and b[6] in WALLISH for b in solid)

def _overlap2(a, b, gap=0.0):
    return a[0] < b[2] + gap and a[2] > b[0] - gap and a[1] < b[3] + gap and a[3] > b[1] - gap

def spots(rooms, lvy, solid, doors, windows, kinds_by_room, furn_boxes=(), avoid=(), step=4.5, per_room=6, opens=()):
    """the pool: rooms (dicts with id, lv, r), lvy (level -> floor y), solid (x0, y0, z0, x1, y1, z1, mat), doors (dicts),
    windows (axis, c0, c1, a0, a1, y0, y1), kinds_by_room (room id -> [kinds]), furn_boxes: extra obstacles
    (x0, y0, z0, x1, y1, z1) for furniture without hit boxes, avoid: points (x, y, z, r) to keep clear (spawns, hides).
    -> [(kind, model, x, y, z, turn, room)]"""
    dz, wz = _door_zones(doors) + _open_zones(opens), _win_zones(windows)
    taken = []
    out = []
    rng = random.Random(7)
    for r in rooms:
        kinds = kinds_by_room.get(r['id'])
        if not kinds: continue
        y = lvy[r['lv']] if callable(getattr(lvy, 'get', None)) else lvy(r)
        x0, z0, x1, z1 = r['r']
        cands = []
        # along each wall, backs to it: north (z1) faces -z (turn 2), south (z0) +z (0), west (x0) +x (1), east (x1) -x (3)
        for (side, turn) in (('s', 0), ('n', 2), ('w', 1), ('e', 3)):
            a0, a1 = (x0, x1) if side in ('s', 'n') else (z0, z1)
            n = int((a1 - a0) / step)
            for i in range(n + 1):
                a = a0 + 2.2 + i * step
                if a > a1 - 2.2: break
                cands.append((side, turn, a))
        rng.shuffle(cands)
        got = 0
        for (side, turn, a) in cands:
            if got >= per_room: break
            for kind in rng.sample(kinds, len(kinds)):
                _, w, d, h = PROPS[kind]
                dd = d                                   # (its depth from the wall: the turned footprint's depth)
                if side == 's': x, z = a, z0 + BACK + dd / 2
                elif side == 'n': x, z = a, z1 - BACK - dd / 2
                elif side == 'w': x, z = x0 + BACK + dd / 2, a
                else: x, z = x1 - BACK - dd / 2, a
                x, z = round(x, 3), round(z, 3)          # (the gate reads the rounded spot: test that one)
                f = _foot(kind, x, z, turn)
                fr = f[:4]
                if fr[0] < x0 or fr[2] > x1 or fr[1] < z0 or fr[3] > z1: continue
                if any(_hits(fr, b, y, h) for b in solid if b[6] not in FLOORISH and b[6] != 'invis'): continue
                if any(_hits(fr, b, y, h) for b in furn_boxes): continue
                if any(abs(zone[4] - y) < 1 and _overlap2(fr, zone) for zone in dz): continue
                if any(abs(zone[4] - y) < 13 and zone[4] - 0.1 < y + h and zone[4] > y - 0.5 and _overlap2(fr, zone) for zone in wz): continue
                if any(abs(p[1] - y) < 3 and _overlap2(fr, (p[0] - p[3], p[2] - p[3], p[0] + p[3], p[2] + p[3])) for p in avoid): continue
                if any(_overlap2(fr, t, GAP) for t in taken): continue
                if not _floor_ok(solid, fr, y): continue
                if not _wall_behind(solid, x, y, z, fr, turn): continue
                taken.append(fr)
                out.append((kind, PROPS[kind][0], x, y, z, turn, r['id']))
                got += 1
                break
    return out

def check(pool, solid, doors, windows, furn_boxes=(), avoid=(), opens=()):
    """the gate, per spot: resting on a floor, its back to a wall (facing into its room), clear of solids, furniture,
    door approaches and swings, window fronts, spawns and hides; and no two spots touching"""
    bad = []
    dz, wz = _door_zones(doors) + _open_zones(opens), _win_zones(windows)
    feet = []
    for s in pool:
        kind, model, x, y, z, turn, room = s
        f = _foot(kind, x, z, turn)
        fr, h = f[:4], f[4]
        if not _floor_ok(solid, fr, y): bad.append((s, 'not resting')); continue
        if any(_hits(fr, b, y, h) for b in solid if b[6] not in FLOORISH and b[6] != 'invis'): bad.append((s, 'in a solid')); continue
        if any(_hits(fr, b, y, h) for b in furn_boxes): bad.append((s, 'in furniture')); continue
        if any(abs(zone[4] - y) < 1 and _overlap2(fr, zone) for zone in dz): bad.append((s, 'by a door')); continue
        if any(zone[4] - 0.1 < y + h and zone[4] > y - 0.5 and _overlap2(fr, zone) for zone in wz): bad.append((s, 'over a window sill')); continue
        if any(abs(p[1] - y) < 3 and _overlap2(fr, (p[0] - p[3], p[2] - p[3], p[0] + p[3], p[2] + p[3])) for p in avoid): bad.append((s, 'on a spawn or hide')); continue
        # facing: a wall within 0.5 behind it (its back is the side its turn faces away from)
        if not _wall_behind(solid, x, y, z, fr, turn): bad.append((s, 'no wall behind it')); continue
        feet.append((fr, s))
    for i in range(len(feet)):
        for j in range(i + 1, len(feet)):
            if abs(feet[i][1][3] - feet[j][1][3]) < 1 and _overlap2(feet[i][0], feet[j][0]): bad.append((feet[i][1], 'touches another spot'))
    return bad

def pick(pool, seed, share=(0.4, 0.65)):
    """a round's decor: for each prop, a random share of its spots (what server/HuntDecoys does with its own RNG)"""
    rng = random.Random(seed)
    by = {}
    for s in pool: by.setdefault(s[0], []).append(s)
    out = []
    for kind, lst in sorted(by.items()):
        k = max(1, int(round(len(lst) * rng.uniform(*share))))
        out += rng.sample(lst, min(k, len(lst)))
    return out

def seeds(pool, solid, doors, windows, furn_boxes=(), avoid=(), n=8, opens=()):
    """several rounds' subsets, each through the gate"""
    bad = []
    for sd in range(1, n + 1):
        b = check(pick(pool, sd), solid, doors, windows, furn_boxes, avoid, opens)
        if b: bad.append((sd, len(b), b[:2]))
    return bad
